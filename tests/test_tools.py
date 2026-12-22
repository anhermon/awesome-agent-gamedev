import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 800
CODE = (".py", ".mjs", ".js")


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


if __name__ == "__main__":
    unittest.main()
