import copy
import sys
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
                     "Nothing frozen", "not—frozen", "Frozen? No."):
            with self.subTest(note=note):
                self.assertIn("remove", severities(e(frozen=True, agent_notes=note), ARCHIVED))

    def test_frozen_word_variants_skip(self):
        for note in ("Frozen knowledge reference.", "A FROZEN reference (archived).", "Stable, frozen.",
                     "Archived, but it cannot be unfrozen.", "It can't be un-frozen.",
                     "The repo isn't frozen, but the book is frozen.", "Refrozen for the 2024 edition.",
                     "No new commits; frozen.", "Not maintained, but frozen by design."):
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
