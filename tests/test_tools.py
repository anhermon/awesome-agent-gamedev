import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 800
CODE = (".py", ".mjs", ".js")
WAIT_S = 10


class ToolsTest(unittest.TestCase):
    def test_query_runs_without_pyyaml(self):
        blocked = ("import sys, runpy; sys.modules['yaml'] = None; sys.path.insert(0, 'scripts');"
                   "sys.argv = ['query.py', '--section', 'engines'];"
                   "runpy.run_path('scripts/query.py', run_name='__main__')")
        r = subprocess.run([sys.executable, "-c", blocked], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Godot", r.stdout)

    def test_code_files_stay_short(self):
        names = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
        for name in names:
            if name.endswith(CODE):
                with self.subTest(name):
                    lines = len((ROOT / name).read_text(encoding="utf-8").splitlines())
                    self.assertLessEqual(lines, MAX_LINES)

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_interrupted_grader_closes_its_browser(self):
        def wait_for(condition):
            end = time.time() + WAIT_S
            while not condition() and time.time() < end:
                time.sleep(0.05)
            return condition()

        def alive(pid):
            try:
                os.kill(pid, 0)
                return True
            except ProcessLookupError:
                return False

        with tempfile.TemporaryDirectory() as tmp:
            pid_file, browser = Path(tmp) / "pid", Path(tmp) / "chrome"
            browser.write_text(f'#!/bin/sh\necho $$ > "{pid_file}.new"; mv "{pid_file}.new" "{pid_file}"; exec sleep 60\n')
            browser.chmod(0o755)
            grader = subprocess.Popen(["node", "--input-type=module", "-e", "import('./evals/cdp.mjs').then((m) => m.launch())"],
                                      cwd=ROOT, env={**os.environ, "CHROME": str(browser), "TMPDIR": tmp})
            self.assertTrue(wait_for(pid_file.exists))
            pid = int(pid_file.read_text())
            grader.terminate()
            grader.wait(WAIT_S)
            closed = wait_for(lambda: not alive(pid))
            if not closed:
                os.kill(pid, signal.SIGKILL)
            self.assertTrue(closed, "the browser outlived the grader")
            self.assertEqual(list(Path(tmp).glob("game-grade-*")), [])


if __name__ == "__main__":
    unittest.main()
