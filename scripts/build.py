#!/usr/bin/env python3
"""Generate every reader-facing file from data/*.yaml.

Usage:
  python3 scripts/build.py           write README.md, DECLINED.md,
                                     evidence/licenses.md, llms.txt, SCOPES.md,
                                     data/entries.json
  python3 scripts/build.py --check   exit 1 if any generated file is stale
                                     or the data does not validate (CI)
"""
from __future__ import annotations

import json
import re
import sys
from collections import OrderedDict

from lib import ROOT, load, load_yaml, validate

TEMPLATES = ROOT / "templates"
REPO_URL = "https://github.com/anhermon/awesome-agent-gamedev"
RAW_URL = "https://raw.githubusercontent.com/anhermon/awesome-agent-gamedev/main"


def slug(text: str) -> str:
    """GitHub's heading anchor algorithm, close enough for our headings."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def entry_line(e) -> str:
    terms = f"{e['license']} · {e['commercial']}".strip()
    terms = terms.rstrip(".")
    return f"- [{e['name']}]({e['url']}) - {e['description'].strip()} _{terms}._"


def grouped(sections, entries):
    groups: "OrderedDict[str, list]" = OrderedDict()
    for s in sections:
        groups.setdefault(s["group"], []).append(s)
    by_section: dict[str, list] = {}
    for e in entries:
        by_section.setdefault(e["section"], []).append(e)
    return groups, by_section


def render_readme(sections, entries, declined) -> str:
    groups, by_section = grouped(sections, entries)
    free = sum(1 for e in entries if e["tier"] == "free")
    paid = len(entries) - free
    checked = max(str(e["evidence"]["checked"]) for e in entries) if entries else "n/a"

    toc = []
    body = []
    for group, secs in groups.items():
        toc.append(f"- [{group}](#{slug(group)})")
        body.append(f"## {group}\n")
        for s in secs:
            items = by_section.get(s["id"], [])
            if not items:
                continue
            toc.append(f"  - [{s['title']}](#{slug(s['title'])})")
            body.append(f"### {s['title']}\n")
            body.append(s["intro"].strip() + "\n")
            for tier, label in (("free", "Free"), ("paid", "Paid")):
                tier_items = [e for e in items if e["tier"] == tier]
                if not tier_items:
                    continue
                body.append(f"**{label}**\n")
                body.extend(entry_line(e) for e in tier_items)
                body.append("")
    header = (TEMPLATES / "README.header.md").read_text(encoding="utf-8")
    footer = (TEMPLATES / "README.footer.md").read_text(encoding="utf-8")
    header = (header.replace("{{TOTAL}}", str(len(entries)))
                    .replace("{{FREE}}", str(free))
                    .replace("{{PAID}}", str(paid))
                    .replace("{{DECLINED}}", str(len(declined)))
                    .replace("{{CHECKED}}", checked))
    out = [header.rstrip(), "", "## Contents", "", *toc,
           "- [Related lists](#related-lists)", "", *body, footer.rstrip(), ""]
    return "\n".join(out).replace("\n\n\n", "\n\n")


def render_declined(declined) -> str:
    lines = [
        "# Declined and excluded",
        "",
        "<!-- Generated from data/declined.yaml by scripts/build.py; edit the YAML. -->",
        "",
        "Projects, assets, and services that were researched and left out, with the",
        "rule from [CONTRIBUTING](CONTRIBUTING.md#rules) the decision rests on.",
        "Most exclusions are licensing: a non-commercial grant, a free tier that",
        "forbids commercial use, a territorial ban, or a marketplace whose licences",
        "are mixed with no reliable commercial-only filter. Check here before",
        "proposing an entry. A decline is not permanent: if the reason no longer",
        "holds, open a pull request and say what changed.",
        "",
        "| Name | Date | Rule | Reason |",
        "| --- | --- | --- | --- |",
    ]
    for d in sorted(declined, key=lambda d: d["name"].lower()):
        name = f"[{d['name']}]({d['url']})" if d.get("url") else d["name"]
        reason = d["reason"].replace("|", "\\|").replace("\n", " ").strip()
        if d.get("evidence_url"):
            reason += f" ([source]({d['evidence_url']}))"
        lines.append(f"| {name} | {d['date']} | {d.get('rule', '')} | {reason} |")
    return "\n".join(lines) + "\n"


def render_evidence(sections, entries) -> str:
    titles = {s["id"]: s["title"] for s in sections}
    lines = [
        "# Commercial-use evidence",
        "",
        "<!-- Generated from data/entries.yaml by scripts/build.py; edit the YAML. -->",
        "",
        "For every entry: the primary source read to confirm a commercial game can",
        "ship with it, a short quote from that source, and the date it was read.",
        "Terms change. Before you ship, re-read the source for anything you depend",
        "on; this file is a starting point, not legal advice.",
        "",
    ]
    current = None
    for s in sections:
        items = [e for e in entries if e["section"] == s["id"]]
        if not items:
            continue
        if s["id"] != current:
            lines += [f"## {titles[s['id']]}", ""]
            current = s["id"]
        for e in items:
            ev = e["evidence"]
            quote = str(ev.get("quote", "")).replace("\n", " ").strip()
            status = f" **{ev['status']}.**" if ev.get("status") else ""
            lines.append(f"- **{e['name']}** ({e['tier']}, {e['license']}) - "
                         f"[source]({ev['url']}), read {ev['checked']}"
                         + (f": \"{quote}\"" if quote else ".") + status)
        lines.append("")
    return "\n".join(lines)


def render_llms(sections, entries) -> str:
    groups, by_section = grouped(sections, entries)
    lines = [
        "# Awesome Agent Game Dev",
        "",
        "> Curated tools, MCP servers, agent skills, assets, services, and design",
        "> references for building a commercial game with an AI agent. Every entry",
        "> was checked for commercial-use rights; non-commercial options are excluded.",
        "",
        f"Machine-readable data: {RAW_URL}/data/entries.json",
        f"Query locally: python3 scripts/query.py --help",
        "",
    ]
    for group, secs in groups.items():
        lines.append(f"## {group}")
        lines.append("")
        for s in secs:
            items = by_section.get(s["id"], [])
            if not items:
                continue
            lines.append(f"### {s['title']}")
            for e in items:
                note = f" Agent: {e['agent_notes'].strip()}" if e.get("agent_notes") else ""
                lines.append(f"- [{e['name']}]({e['url']}) [{e['tier']}, {e['kind']}, "
                             f"{e['license']}]: {e['description'].strip()}{note}")
            lines.append("")
    return "\n".join(lines)


SCOPE_COUNTS = OrderedDict(mechanics="Core mechanics", content="Content pieces", play="Unique play",
                           art="Art", animations="Animations", audio="Audio and voice", platforms="Platforms",
                           saves="Saves", online="Online", store="Release")
SCOPE_ESTIMATE = OrderedDict(output="Output tokens", fresh="Fresh input", written="Written to cache", read="Read from cache",
                             models="Models", resources="Outside resources", plans="Subscriptions", human="People")
BASIS_MARK = {"measured": "**measured**", "scaled": "scaled", "sourced": "sourced", "guess": "guess"}


def table(head, rows) -> list[str]:
    return ["| " + " | ".join(map(str, r)) + " |" for r in [head, ["---"] * len(head), *rows]] + [""]


def render_scopes(scopes) -> str:
    steps, body = scopes["steps"], (TEMPLATES / "SCOPES.md").read_text(encoding="utf-8")
    names = [s["name"] for s in steps]

    def anchor(s):
        a = s["anchor"]
        return f"[{a['name']}]({a['url']}): {a['team']}, {a['time']}"

    def cells(s, keys):
        return [f"{s['estimate'][k]['value']} ({BASIS_MARK[s['estimate'][k]['basis']]})" for k in keys]

    keys = list(SCOPE_ESTIMATE)
    parts = {
        "QUESTIONS": table(["Question", *names], [[q["ask"], *(q["answers"][s["id"]] for s in steps)] for q in scopes["questions"]]),
        "COUNTS": table(["", *names], [["Known game", *map(anchor, steps)]]
                        + [[label, *(s["counts"][k] for s in steps)] for k, label in SCOPE_COUNTS.items()]),
        "TOKENS": table(["Step", *(SCOPE_ESTIMATE[k] for k in keys[:4])], [[s["name"], *cells(s, keys[:4])] for s in steps]),
        "NEEDS": table(["Step", *(SCOPE_ESTIMATE[k] for k in keys[4:])], [[s["name"], *cells(s, keys[4:])] for s in steps]),
        "PRICES": table(["Item", "Price"], [[f"[{p['item']}]({p['url']})", p["price"]] for p in scopes["prices"]]),
        "RUNS": table(["Run", "Step", "Minutes", *(SCOPE_ESTIMATE[k] for k in keys[:4]), "Checks", "Quality", "Passed"],
                      [[r[k] for k in ("name", "step", "minutes", "output", "fresh", "written", "read", "checks", "quality", "passed")]
                       for r in scopes["runs"]]),
        "GUESSES": table(["", "Micro, guess", "Micro, measured", "Tiny, guess", "Tiny, measured"],
                         [[g["what"], *g["micro"], *g["tiny"]] for g in scopes["guesses"]]),
    }
    for name, lines in parts.items():
        body = body.replace("{{" + name + "}}", "\n".join(lines).rstrip())
    return body.replace("{{CHECKED}}", str(scopes["checked"]))


def render_json(sections, entries) -> str:
    titles = {s["id"]: (s["group"], s["title"]) for s in sections}
    out = []
    for e in entries:
        group, title = titles.get(e["section"], ("", ""))
        item = {k: v for k, v in e.items()}
        item["group"] = group
        item["section_title"] = title
        item["evidence"] = {k: str(v) for k, v in e["evidence"].items()}
        if item.get("last_commit"):
            item["last_commit"] = str(item["last_commit"])
        out.append(item)
    return json.dumps({"repo": REPO_URL, "entries": out}, indent=1, ensure_ascii=False) + "\n"


def main(argv) -> int:
    check = "--check" in argv
    sections, entries, declined = load()
    problems = validate(sections, entries, declined)
    if problems:
        print("Data does not validate:", *problems, sep="\n  ", file=sys.stderr)
        return 1
    outputs = {
        ROOT / "README.md": render_readme(sections, entries, declined),
        ROOT / "DECLINED.md": render_declined(declined),
        ROOT / "evidence" / "licenses.md": render_evidence(sections, entries),
        ROOT / "llms.txt": render_llms(sections, entries),
        ROOT / "SCOPES.md": render_scopes(load_yaml("scopes.yaml")),
        ROOT / "data" / "entries.json": render_json(sections, entries),
    }
    stale = []
    for path, text in outputs.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            stale.append(path.relative_to(ROOT))
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
    if check and stale:
        print("Generated files are stale; run python3 scripts/build.py:",
              *map(str, stale), sep="\n  ", file=sys.stderr)
        return 1
    print(f"{len(entries)} entries, {len(declined)} declined; "
          f"{'checked' if check else 'wrote'} {len(outputs)} files"
          + (f" ({len(stale)} changed)" if not check else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
