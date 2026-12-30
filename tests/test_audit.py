import contextlib
import copy
import http.client
import http.server
import io
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import audit  # noqa: E402
from lib import load, validate  # noqa: E402

ARCHIVED = (200, {"archived": True, "full_name": "owner/repo", "pushed_at": "2021-08-05T00:00:00Z"})
ALIVE = (200, {"archived": False, "full_name": "owner/repo", "pushed_at": "2021-08-05T00:00:00Z"})
BASE = {
    "name": "Reference",
    "url": "https://github.com/owner/repo",
    "section": "s",
    "tier": "free",
    "kind": "knowledge",
    "description": "Released source used as a reference.",
    "license": "MIT",
    "commercial": "MIT.",
    "evidence": {"url": "https://example.com", "quote": "q", "checked": "2026-12-06"},
    "agent_notes": "Frozen knowledge reference; the repository is archived.",
}


def e(**kw):
    d = copy.deepcopy(BASE)
    d.update(kw)
    return d


def severities(entry, repo):
    with mock.patch.object(audit, "github", return_value=repo):
        return [s for s, _ in audit.check(entry)]


def findings(entry, repo):
    with mock.patch.object(audit, "github", return_value=repo):
        return audit.check(entry)


class FrozenKnowledgeAuditTest(unittest.TestCase):
    def test_frozen_knowledge_archived_is_note_not_remove(self):
        sev = severities(e(frozen=True), ARCHIVED)
        self.assertIn("note", sev)
        self.assertNotIn("remove", sev)

    def test_unmarked_knowledge_archived_is_remove(self):
        self.assertIn("remove", severities(e(), ARCHIVED))

    def test_frozen_on_non_knowledge_does_not_skip(self):
        self.assertIn("remove", severities(e(frozen=True, kind="library"), ARCHIVED))

    def test_frozen_without_note_does_not_skip(self):
        self.assertIn("remove", severities(e(frozen=True, agent_notes="Nice source."), ARCHIVED))

    def test_frozen_string_is_not_true(self):
        self.assertIn("remove", severities(e(frozen="true"), ARCHIVED))

    def test_frozen_does_not_hide_missing_repo(self):
        self.assertIn("remove", severities(e(frozen=True), (404, None)))

    def test_note_is_not_actionable(self):
        # "note" must stay out of the severities that mark the audit status file actionable.
        self.assertNotIn("note", audit.ACTIONABLE)
        self.assertIn("note", audit.SEVERITY_ORDER)

    def test_negated_frozen_note_does_not_skip(self):
        for note in ("Not frozen; still updated.", "The repo is unfrozen.", "This is not frozen.",
                     "No longer frozen.", "Never frozen.", "non-frozen", "The repo isn't frozen.",
                     "The repo isn’t frozen.", "Not  frozen", "not, frozen", "Not yet frozen",
                     "un-frozen", "semi-frozen", "not, as some claim, frozen", "Barely frozen",
                     "Nothing frozen", "not—frozen", "Frozen? No.", "Not refrozen", "never refrozen",
                     "non-refrozen", "Refrozen? No.",
                     "not so very frozen", "It is not so much frozen as dormant", "not so much a frozen repo",
                     "It is not really, truly frozen", "isn't really, truly frozen",
                     "not truly, really, completely frozen", "not so, truly frozen"):
            with self.subTest(note=note):
                self.assertIn("remove", severities(e(frozen=True, agent_notes=note), ARCHIVED))

    def test_frozen_word_variants_skip(self):
        for note in ("Frozen knowledge reference.", "A FROZEN reference (archived).", "Stable, frozen.",
                     "Archived, but it cannot be unfrozen.", "It can't be un-frozen.",
                     "The repo isn't frozen, but the book is frozen.", "Refrozen for the 2024 edition.",
                     "No new commits; frozen.", "Not maintained, but frozen by design.",
                     "No new commits and frozen by design", "no activity for years, frozen",
                     "not maintained, and it is frozen as a reference",
                     "The repo has no issues open and no PRs, and is frozen",
                     "No longer maintained, so frozen", "The project is not dead, frozen"):
            with self.subTest(note=note):
                sev = severities(e(frozen=True, agent_notes=note), ARCHIVED)
                self.assertIn("note", sev)
                self.assertNotIn("remove", sev)


class GithubApiErrorTest(unittest.TestCase):
    def test_other_api_errors_are_reported(self):
        for status in (403, 410, 451, 500, 502, 200):
            with self.subTest(status=status):
                self.assertEqual(findings(e(), (status, None)),
                                 [("check", f"GitHub API HTTP {status}; not checked")])

    def test_unreachable_still_reported(self):
        self.assertEqual(findings(e(), (None, None)), [("check", "GitHub API unreachable")])


WEB = {**BASE, "url": "https://example.com/page"}


class HttpAuditTest(unittest.TestCase):
    def test_every_redirect_is_fix(self):
        for status in (301, 302, 307, 308):
            with self.subTest(status=status), \
                    mock.patch.object(audit, "http_status", return_value=(status, "https://example.com/new")):
                self.assertIn(("fix", f"HTTP {status} redirect to https://example.com/new"),
                              audit.check(copy.deepcopy(WEB)))

    def test_deadline_stops_a_hung_call(self):
        hang = threading.Event()
        start = time.monotonic()
        with self.assertRaises(TimeoutError):
            audit.with_deadline(hang.wait, 60, deadline=0.2)
        self.assertLess(time.monotonic() - start, 5)
        hang.set()

    def test_hung_request_reports_no_response(self):
        def hang(*args, **kwargs):
            raise TimeoutError("deadline")
        with mock.patch.object(audit, "with_deadline", side_effect=hang):
            self.assertEqual(audit.http_status("https://example.com/"), (None, None))

    def test_unparsable_reply_does_not_stop_the_audit(self):
        # Python refuses a reply with more than 100 headers with an
        # HTTPException, which is not an OSError.
        class ManyHeaders(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                for i in range(150):
                    self.send_header(f"X-Extra-{i}", "1")
                self.end_headers()
            do_HEAD = do_GET

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), ManyHeaders)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        entry = {**copy.deepcopy(WEB), "url": url,
                 "evidence": {**WEB["evidence"], "url": url, "checked": str(audit.TODAY)}}
        with contextlib.redirect_stderr(io.StringIO()) as log:
            self.assertEqual(audit.check(entry), [("check", "HTTP no response")])
        self.assertIn(url, log.getvalue())
        self.assertIn("more than 100 headers", log.getvalue())

    def test_unparsable_github_reply_is_unreachable(self):
        with mock.patch.object(audit, "with_deadline",
                               side_effect=http.client.IncompleteRead(b"")):
            self.assertEqual(audit.github("owner", "repo"), (None, None))

    def test_help_exits_cleanly(self):
        with self.assertRaises(SystemExit) as cm, mock.patch("sys.stdout"):
            audit.parse_args(["--help"])
        self.assertEqual(cm.exception.code, 0)

    def test_evidence_url_move_is_non_actionable_evidence(self):
        entry = {**copy.deepcopy(WEB), "evidence": {"url": "https://example.com/terms", "quote": "q",
                                                     "checked": "2026-12-06"}}
        with mock.patch.object(audit, "http_status",
                               side_effect=lambda u: (308, "/legal/terms-of-service")
                               if u.endswith("/terms") else (200, None)):
            found = audit.check(entry)
        self.assertEqual(found, [("evidence",
                                  "evidence URL https://example.com/terms: HTTP 308 redirect to /legal/terms-of-service")])
        self.assertNotIn("evidence", audit.ACTIONABLE)

    def test_cosmetic_evidence_redirects_are_not_reported(self):
        cases = [("https://example.com/pricing", "/pricing/"),
                 ("https://example.com/pricing", "https://www.example.com/pricing"),
                 ("https://www.example.com/pricing/", "https://example.com/pricing"),
                 ("http://example.com/terms", "https://example.com/terms"),
                 ("https://unity.com/en/pages/license-compliance", "/pages/license-compliance"),
                 ("https://plask.ai/", "/en-US")]
        for src, loc in cases:
            with self.subTest(src=src, loc=loc):
                entry = {**copy.deepcopy(WEB), "evidence": {"url": src, "quote": "q", "checked": "2026-12-06"}}
                with mock.patch.object(audit, "http_status",
                                       side_effect=lambda u, src=src, loc=loc: (301, loc) if u == src else (200, None)):
                    self.assertEqual(audit.check(entry), [])

    def test_real_evidence_moves_are_not_cosmetic(self):
        for src, target in [("https://www.blenderkit.com/docs/licenses/", "https://www.blendkit.com/docs/licenses/"),
                            ("https://github.com/redblobgames/mapgen4/blob/master/LICENSE",
                             "https://github.com/redblobgames/mapgen4/blob/main/LICENSE"),
                            ("https://developers.meta.com/horizon/licenses/oculussdk/",
                             "https://developers.meta.com/vr/licenses/oculussdk/")]:
            with self.subTest(src=src):
                self.assertFalse(audit.same_page(src, target))

    def test_locale_switch_and_downgrade_are_not_cosmetic(self):
        # Review follow-ups: a different language, a two-letter section that is
        # not a language, and an https to http downgrade must still be reported.
        for src, target in [("https://example.com/en/pricing", "https://example.com/de/pricing"),
                            ("https://example.com/en-us/terms", "https://example.com/ja-jp/terms"),
                            ("https://example.com/pc/pricing", "https://example.com/pricing"),
                            ("https://example.com/ui/docs", "https://example.com/docs"),
                            ("https://example.com/xr/docs", "https://example.com/docs"),
                            ("https://example.com/js/lib", "https://example.com/lib"),
                            ("https://example.com/pricing", "http://example.com/pricing")]:
            with self.subTest(src=src, target=target):
                self.assertFalse(audit.same_page(src, target))

    def test_added_or_removed_locale_is_cosmetic(self):
        for src, target in [("https://example.com/pricing", "https://example.com/en/pricing"),
                            ("https://example.com/en-US/", "https://example.com/"),
                            ("https://example.com/en-us/terms", "https://example.com/en/terms"),
                            ("http://example.com/terms", "https://example.com/terms")]:
            with self.subTest(src=src, target=target):
                self.assertTrue(audit.same_page(src, target))

    def test_jobs_must_be_positive(self):
        with self.assertRaises(SystemExit), mock.patch("sys.stderr"):
            audit.parse_args(["--jobs", "0"])
        self.assertEqual(audit.parse_args(["--jobs", "3"]).jobs, 3)
        self.assertEqual(audit.parse_args([]).jobs, audit.JOBS)


class FrozenFieldValidationTest(unittest.TestCase):
    sections = [{"id": "s", "group": "g", "title": "t", "intro": "i"}]

    def test_valid_frozen_knowledge_passes(self):
        self.assertEqual(validate(self.sections, [e(frozen=True)], []), [])

    def test_frozen_requires_knowledge(self):
        problems = validate(self.sections, [e(frozen=True, kind="library", last_commit=None)], [])
        self.assertTrue(any("only allowed on kind: knowledge" in p for p in problems))

    def test_frozen_requires_note(self):
        problems = validate(self.sections, [e(frozen=True, agent_notes="Plain note.")], [])
        self.assertTrue(any("agent_notes saying it is frozen" in p for p in problems))

    def test_negated_frozen_note_rejected(self):
        for note in ("Not frozen.", "unfrozen reference", "non-frozen", "isn't frozen", "Not yet frozen",
                     "un-frozen", "Not  frozen", "not, as some claim, frozen", "Barely frozen",
                     "Nothing frozen", "not—frozen", "Frozen? No."):
            with self.subTest(note=note):
                problems = validate(self.sections, [e(frozen=True, agent_notes=note)], [])
                self.assertTrue(any("agent_notes saying it is frozen" in p for p in problems))

    def test_frozen_false_rejected(self):
        problems = validate(self.sections, [e(frozen=False)], [])
        self.assertTrue(any("frozen must be true" in p for p in problems))

    def test_real_data_validates(self):
        sections, entries, declined = load()
        self.assertEqual(validate(sections, entries, declined), [])
        frozen = [x["name"] for x in entries if x.get("frozen") is True]
        self.assertEqual(frozen, ["Celeste Player.cs (Maddy Thorson / Noel Berry)"])


if __name__ == "__main__":
    unittest.main()
