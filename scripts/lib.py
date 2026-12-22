"""Shared loading and validation for the list's data files.

data/sections.yaml  - ordered sections, grouped by domain
data/entries.yaml   - every listed entry, with its commercial-use evidence
data/declined.yaml  - entries that were proposed or researched and left out

Everything a reader sees (README.md, DECLINED.md, evidence/licenses.md,
llms.txt, data/entries.json) is generated from these three files by
scripts/build.py, so they are the only files a pull request should edit.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

TIERS = ("free", "paid")
KINDS = (
    "engine", "library", "tool", "asset", "service", "mcp", "skill",
    "plugin", "model", "knowledge", "standard",
)
# A licence or terms line that matches this is a non-commercial or otherwise
# restricted grant, which the list does not accept (CONTRIBUTING, rule C1).
FORBIDDEN_LICENCE = re.compile(
    r"\bNC\b|-NC\b|non[- ]?commercial|personal use only|evaluation only|"
    r"research only|non-production",
    re.IGNORECASE,
)
# agent_notes for a frozen knowledge entry (Q1 exception) must say the entry is
# frozen. A "frozen" or "refrozen" with a negation before it, within the same
# clause, does not count: "not frozen", "not yet frozen", "Not  frozen",
# "isn't frozen", "non-frozen", "unfrozen", "un-frozen", "no longer frozen",
# "never frozen", "barely frozen", "nothing frozen", "not refrozen",
# "non-refrozen", "not so very frozen", "not so much frozen as dormant",
# "not really, truly frozen", "not, as some claim, frozen" and "not—frozen".
# Nor does a question answered no: "Frozen? No.", "Refrozen? No.". Clause
# breaks (";", "."), contrast words ("but", "however"), conjunctions ("and",
# "or") and a comma after the words the negation reaches over end its reach,
# so "no activity for years, frozen" and "No new commits and frozen" count as
# frozen. "so" is not a stopper: it is usually a degree word ("not so very
# frozen"), and a conjunction "so" almost always follows a comma (", so
# frozen"), which ends the reach. A comma between adverbs keeps the reach
# ("not really, truly frozen"). A comma straight after the negation opens an
# aside, which keeps the reach ("not, as some claim, frozen"). The double
# negative "cannot be unfrozen" also counts.
_SEP = r"[\s,\-–—]+"
_NO_COMMA = r"[\s\-–—]+"
_OPT = r"[\s\-–—]*"
_NEG = r"(?:not|never|no|nothing|none|nobody|non|un|semi|hardly|barely|scarcely)"
_FROZEN = r"(?:re)?frozen\b"
_SKIP = r"(?!(?:but|however|though|although|and|or)\b)"
_ADV = (r"(?:really|truly|actually|very|quite|completely|entirely|totally|fully|particularly|"
        r"especially|strictly|exactly|necessarily|wholly|purely|simply|genuinely|literally|"
        r"utterly|much|even|just|only|so)")
_ADV_COMMA_ADV = rf"{_ADV}(?:{_OPT},{_OPT}{_ADV}){{1,4}}{_NO_COMMA}"
_FROZEN_WORD = re.compile(rf"\b{_FROZEN}", re.IGNORECASE)
_NEGATED_FROZEN = re.compile(
    rf"\b{_NEG}{_SEP}{_FROZEN}"
    rf"|\b{_NEG}(?:{_NO_COMMA}{_SKIP}\w+){{1,4}}?{_NO_COMMA}{_FROZEN}"
    rf"|\b{_NEG}\s*,\s*(?:{_SKIP}\w+{_SEP}){{1,4}}?{_FROZEN}"
    rf"|n['’]t(?:\s+{_SKIP}\w+){{0,4}}\s+{_FROZEN}"
    rf"|\b{_NEG}(?:{_NO_COMMA}{_SKIP}\w+){{0,3}}?{_NO_COMMA}{_ADV_COMMA_ADV}{_FROZEN}"
    rf"|n['’]t(?:\s+{_SKIP}\w+){{0,2}}\s+{_ADV_COMMA_ADV}{_FROZEN}"
    rf"|\bno\s+longer\s+{_FROZEN}",
    re.IGNORECASE,
)
_FROZEN_ASKED_NO = re.compile(
    rf"\b{_FROZEN}\s*\?\s*(?:no|nope|not\s+really)\b(?!\s+longer)", re.IGNORECASE
)
_CANNOT_UNFREEZE = re.compile(
    r"\b(?:cannot|can['’]t|could\s+not|couldn['’]t|won['’]t|will\s+not)\s+be\s+(?:un-?frozen|thawed)\b",
    re.IGNORECASE,
)


def says_frozen(notes) -> bool:
    text = str(notes or "")
    unnegated = _FROZEN_ASKED_NO.sub(" ", _NEGATED_FROZEN.sub(" ", text))
    return bool(_FROZEN_WORD.search(unnegated) or _CANNOT_UNFREEZE.search(text))


GITHUB_REPO = re.compile(r"^https://github\.com/([^/\s]+)/([^/\s#?]+)/?$")
REQUIRED = ("name", "url", "section", "tier", "kind", "description",
            "license", "commercial", "evidence")
MAX_DESCRIPTION = 260
STALE_DAYS = 365


def load_yaml(name: str):
    import yaml  # here, so query.py works without PyYAML
    with open(DATA / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or []


def load():
    return load_yaml("sections.yaml"), load_yaml("entries.yaml"), load_yaml("declined.yaml")


def norm_url(url: str) -> str:
    return url.rstrip("/").lower()


def _date(value) -> dt.date | None:
    if value is None:
        return None
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def validate(sections, entries, declined) -> list[str]:
    """Return a list of human-readable problems; empty means valid."""
    problems: list[str] = []
    section_ids = set()
    for s in sections:
        for key in ("id", "group", "title", "intro"):
            if not s.get(key):
                problems.append(f"section {s!r}: missing {key}")
        if s.get("id") in section_ids:
            problems.append(f"section {s['id']}: duplicate id")
        section_ids.add(s.get("id"))

    seen_urls: dict[str, str] = {}
    seen_names: dict[str, str] = {}
    for i, e in enumerate(entries):
        where = f"entry #{i} ({e.get('name', '?')})"
        for key in REQUIRED:
            if not e.get(key):
                problems.append(f"{where}: missing {key}")
        if problems and problems[-1].startswith(where):
            continue
        if e["section"] not in section_ids:
            problems.append(f"{where}: unknown section {e['section']!r}")
        if e["tier"] not in TIERS:
            problems.append(f"{where}: tier must be one of {TIERS}")
        if e["kind"] not in KINDS:
            problems.append(f"{where}: kind must be one of {KINDS}")
        # Q1 exception: only a knowledge entry whose agent_notes say it is
        # frozen may be marked frozen: true (scripts/audit.py relies on this).
        if "frozen" in e:
            if e["frozen"] is not True:
                problems.append(f"{where}: frozen must be true, or omitted")
            if e["kind"] != "knowledge":
                problems.append(f"{where}: frozen is only allowed on kind: knowledge")
            if not says_frozen(e.get("agent_notes", "")):
                problems.append(f"{where}: frozen: true needs agent_notes saying it is frozen")
        if not str(e["url"]).startswith(("https://", "http://")):
            problems.append(f"{where}: url must be http(s)")
        desc = str(e["description"]).strip()
        if not desc.endswith("."):
            problems.append(f"{where}: description must end with a period")
        if len(desc) > MAX_DESCRIPTION:
            problems.append(f"{where}: description over {MAX_DESCRIPTION} chars")
        # The licence field names the grant you ship under, so it may never be
        # a restricted one. The commercial field may mention a restricted tier
        # (for example "free tier is non-commercial; Pro and up allow it").
        if FORBIDDEN_LICENCE.search(str(e["license"])):
            problems.append(f"{where}: license looks non-commercial: {e['license']!r}")
        ev = e["evidence"]
        if not isinstance(ev, dict) or not ev.get("url") or not ev.get("checked"):
            problems.append(f"{where}: evidence needs url and checked date")
        else:
            try:
                _date(ev["checked"])
            except ValueError:
                problems.append(f"{where}: evidence.checked is not YYYY-MM-DD")
        key = norm_url(e["url"])
        if key in seen_urls:
            problems.append(f"{where}: url duplicates {seen_urls[key]}")
        seen_urls[key] = e["name"]
        nkey = (e["name"].lower(), e["section"])
        if nkey in seen_names:
            problems.append(f"{where}: name duplicated in section {e['section']}")
        seen_names[nkey] = e["name"]
        if e.get("last_commit") and ev.get("checked"):
            try:
                age = (_date(ev["checked"]) - _date(e["last_commit"])).days
                if age > STALE_DAYS and e["kind"] not in ("standard", "knowledge", "model", "asset"):
                    problems.append(f"{where}: last commit {age} days before check")
            except ValueError:
                problems.append(f"{where}: last_commit is not YYYY-MM-DD")

    for i, d in enumerate(declined):
        where = f"declined #{i} ({d.get('name', '?')})"
        for key in ("name", "reason", "date"):
            if not d.get(key):
                problems.append(f"{where}: missing {key}")
        if d.get("url") and norm_url(d["url"]) in seen_urls:
            problems.append(f"{where}: also listed as an entry")
    return problems
