import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build  # noqa: E402
from lib import load, validate  # noqa: E402

SECTIONS = [{"id": "engines", "group": "Engines", "title": "Game engines", "intro": "x"}]
GOOD = {
    "name": "Godot Engine",
    "url": "https://github.com/godotengine/godot",
    "section": "engines",
    "tier": "free",
    "kind": "engine",
    "description": "Open-source engine.",
    "license": "MIT",
    "commercial": "No royalties.",
    "evidence": {"url": "https://godotengine.org/license/", "quote": "q", "checked": "2026-12-06"},
    "last_commit": "2026-12-01",
}


def entry(**overrides):
    e = copy.deepcopy(GOOD)
    e.update(overrides)
    return e


class ValidateTest(unittest.TestCase):
    def test_good_entry_passes(self):
        self.assertEqual(validate(SECTIONS, [entry()], []), [])

    def test_non_commercial_licence_rejected(self):
        for lic in ("CC BY-NC 4.0", "CC-BY-NC-SA-4.0", "Non-commercial", "Personal use only"):
            problems = validate(SECTIONS, [entry(license=lic)], [])
            self.assertTrue(any("non-commercial" in p for p in problems), lic)

    def test_commercial_field_may_name_a_restricted_free_tier(self):
        e = entry(tier="paid", commercial="Free tier is non-commercial; Pro and up allow it.")
        self.assertEqual(validate(SECTIONS, [e], []), [])

    def test_missing_evidence_rejected(self):
        e = entry()
        del e["evidence"]
        self.assertTrue(validate(SECTIONS, [e], []))

    def test_duplicate_url_rejected(self):
        problems = validate(SECTIONS, [entry(), entry(name="Other", url=GOOD["url"] + "/")], [])
        self.assertTrue(any("duplicates" in p for p in problems))

    def test_unknown_section_and_tier_rejected(self):
        problems = validate(SECTIONS, [entry(section="nope", tier="freemium")], [])
        self.assertTrue(any("unknown section" in p for p in problems))
        self.assertTrue(any("tier" in p for p in problems))

    def test_stale_repo_rejected_but_knowledge_exempt(self):
        old = entry(last_commit="2024-01-01")
        self.assertTrue(validate(SECTIONS, [old], []))
        self.assertEqual(validate(SECTIONS, [entry(last_commit="2020-01-01", kind="knowledge")], []), [])

    def test_declined_entry_cannot_also_be_listed(self):
        declined = [{"name": "Godot", "url": GOOD["url"], "reason": "r", "date": "2026-12-06"}]
        self.assertTrue(any("also listed" in p for p in validate(SECTIONS, [entry()], declined)))


class RenderTest(unittest.TestCase):
    def test_free_and_paid_are_split(self):
        entries = [entry(), entry(name="Unity", url="https://unity.com", tier="paid",
                                  license="Proprietary", commercial="Pro required over cap.")]
        sections = SECTIONS
        groups, by_section = build.grouped(sections, entries)
        self.assertEqual(len(by_section["engines"]), 2)
        line = build.entry_line(entries[1])
        self.assertIn("[Unity](https://unity.com)", line)
        self.assertIn("_Proprietary · Pro required over cap._", line)


class RepositoryDataTest(unittest.TestCase):
    def test_repository_data_validates(self):
        sections, entries, declined = load()
        self.assertEqual(validate(sections, entries, declined), [])

    def test_every_section_has_free_or_paid_entries(self):
        sections, entries, _ = load()
        used = {e["section"] for e in entries}
        empty = [s["id"] for s in sections if s["id"] not in used]
        self.assertEqual(empty, [], "sections without entries render nothing")


if __name__ == "__main__":
    unittest.main()
