#!/usr/bin/env python3
"""Weekly mechanical health check of every entry in data/entries.yaml.

GitHub repositories are checked through the GitHub API: gone, archived,
renamed, or with no push in 12 months (9 months puts it on the watch list).
Other links get an HTTP check: dead, erroring, or permanently redirected.
Archived repositories that are marked as frozen knowledge references
(`frozen: true` on a `knowledge` entry whose agent_notes say it is frozen;
see the Q1 exception in CONTRIBUTING.md) are listed as "note", not "remove".

Entries whose commercial-use evidence is older than EVIDENCE_MAX_AGE_DAYS are
flagged for a re-read, because pricing pages and terms change.

It cannot tell whether a licence changed; that is the evidence re-read.

Usage: GITHUB_TOKEN=... python3 scripts/audit.py [--status-file PATH]
Prints a Markdown report; with --status-file writes "actionable" or "clean".
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request

from lib import FROZEN_NOTE, GITHUB_REPO, load

STALE_DAYS = 365
WARN_DAYS = 270
EVIDENCE_MAX_AGE_DAYS = 180
TIMEOUT = 20
UA = "awesome-agent-gamedev-audit"
TODAY = dt.date.today()


def http_status(url: str) -> tuple[int | None, str | None]:
    """Return (status, location) without following redirects; HEAD then GET."""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with opener.open(req, timeout=TIMEOUT) as r:
                return r.status, None
        except urllib.error.HTTPError as err:
            if 300 <= err.code < 400:
                return err.code, err.headers.get("Location")
            if method == "GET":
                return err.code, None
        except (urllib.error.URLError, TimeoutError, OSError):
            if method == "GET":
                return None, None
    return None, None


def github(owner: str, repo: str):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{owner}/{repo}",
        headers={"User-Agent": UA, "Accept": "application/vnd.github+json",
                 **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
                    if os.environ.get("GITHUB_TOKEN") else {})})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as err:
        return err.code, None
    except (urllib.error.URLError, TimeoutError, OSError):
        return None, None


SEVERITY_ORDER = ["remove", "fix", "recheck", "check", "watch", "note"]
ACTIONABLE = ("remove", "fix", "recheck")


def is_frozen_knowledge(e) -> bool:
    """Q1 exception: a knowledge entry marked frozen: true and saying so in agent_notes."""
    return (e.get("frozen") is True and e.get("kind") == "knowledge"
            and FROZEN_NOTE.search(str(e.get("agent_notes", ""))) is not None)


def check(e) -> list[tuple[str, str]]:
    findings = []
    m = GITHUB_REPO.match(e["url"])
    if m:
        status, data = github(m.group(1), m.group(2))
        if status == 404:
            findings.append(("remove", "repository not found"))
        elif data:
            if data.get("archived"):
                if is_frozen_knowledge(e):
                    findings.append(("note", "repository is archived; kept as a frozen knowledge reference (Q1)"))
                else:
                    findings.append(("remove", "repository is archived"))
            full = data.get("full_name", "")
            if full.lower() != f"{m.group(1)}/{m.group(2)}".lower():
                findings.append(("fix", f"moved to https://github.com/{full}"))
            pushed = dt.date.fromisoformat(data["pushed_at"][:10])
            age = (TODAY - pushed).days
            if age > STALE_DAYS and e["kind"] not in ("standard", "knowledge", "model", "asset"):
                findings.append(("remove", f"no push in {age} days"))
            elif age > WARN_DAYS:
                findings.append(("watch", f"no push in {age} days"))
        elif status is None:
            findings.append(("check", "GitHub API unreachable"))
        else:
            # Any other API answer (403 rate limit, 410, 451, 5xx) or a 200
            # without a body: the entry was not checked, so say so.
            findings.append(("check", f"GitHub API HTTP {status}; not checked"))
    else:
        status, location = http_status(e["url"])
        if status in (404, 410):
            findings.append(("remove", f"HTTP {status}"))
        elif status in (301, 308):
            findings.append(("fix", f"permanent redirect to {location}"))
        elif status is None or status >= 500:
            findings.append(("check", f"HTTP {status or 'no response'}"))
    checked = dt.date.fromisoformat(str(e["evidence"]["checked"]))
    if (TODAY - checked).days > EVIDENCE_MAX_AGE_DAYS:
        findings.append(("recheck", f"commercial-use evidence read {checked}; re-read the terms"))
    return findings


def main(argv) -> int:
    status_file = argv[argv.index("--status-file") + 1] if "--status-file" in argv else None
    _, entries, _ = load()
    rows = []
    for e in entries:
        for severity, msg in check(e):
            rows.append((severity, e["name"], e["url"], msg))
    order = SEVERITY_ORDER
    rows.sort(key=lambda r: (order.index(r[0]), r[1].lower()))
    print(f"# Entry audit {TODAY}\n")
    print(f"Checked {len(entries)} entries.\n")
    if rows:
        print("| Action | Entry | Finding |\n| --- | --- | --- |")
        for severity, name, url, msg in rows:
            print(f"| {severity} | [{name}]({url}) | {msg} |")
    else:
        print("Nothing to act on.")
    actionable = any(r[0] in ACTIONABLE for r in rows)
    if status_file:
        with open(status_file, "w") as fh:
            fh.write("actionable" if actionable else "clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
