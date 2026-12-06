#!/usr/bin/env python3
"""Filter the list from the command line; built for agents as much as people.

Examples:
  python3 scripts/query.py --sections                     list section ids
  python3 scripts/query.py --section mcp-engines
  python3 scripts/query.py --group "Audio" --tier free
  python3 scripts/query.py --kind mcp --search godot
  python3 scripts/query.py --search "pixel art" --format json

Reads data/entries.yaml directly, so it works in a fresh clone with only
PyYAML installed. --search matches name, description, licence, and agent notes.
"""
from __future__ import annotations

import argparse
import json
import sys

from lib import KINDS, TIERS, load


def main(argv) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sections", action="store_true", help="list sections and exit")
    p.add_argument("--section", help="section id (see --sections)")
    p.add_argument("--group", help="domain group title, case-insensitive substring")
    p.add_argument("--tier", choices=TIERS)
    p.add_argument("--kind", choices=KINDS)
    p.add_argument("--search", help="case-insensitive substring")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)

    sections, entries, _ = load()
    by_id = {s["id"]: s for s in sections}
    if a.sections:
        counts: dict[str, int] = {}
        for e in entries:
            counts[e["section"]] = counts.get(e["section"], 0) + 1
        for s in sections:
            print(f"{s['id']:<28} {counts.get(s['id'], 0):>3}  {s['group']} / {s['title']}")
        return 0

    def keep(e) -> bool:
        s = by_id.get(e["section"], {})
        if a.section and e["section"] != a.section:
            return False
        if a.group and a.group.lower() not in s.get("group", "").lower():
            return False
        if a.tier and e["tier"] != a.tier:
            return False
        if a.kind and e["kind"] != a.kind:
            return False
        if a.search:
            hay = " ".join(str(e.get(k, "")) for k in
                           ("name", "description", "license", "commercial", "agent_notes")).lower()
            if a.search.lower() not in hay:
                return False
        return True

    hits = [e for e in entries if keep(e)]
    if a.format == "json":
        json.dump(hits, sys.stdout, indent=1, default=str, ensure_ascii=False)
        print()
    else:
        for e in hits:
            print(f"[{e['tier']}/{e['kind']}] {e['name']} <{e['url']}>")
            print(f"    {e['description']}")
            print(f"    licence: {e['license']} | commercial: {e['commercial']}")
            if e.get("agent_notes"):
                print(f"    agent: {e['agent_notes']}")
        print(f"\n{len(hits)} match(es)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
