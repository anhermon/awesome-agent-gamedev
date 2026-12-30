#!/usr/bin/env python3
"""Weekly mechanical health check of every entry in data/entries.yaml.

GitHub repositories are checked through the GitHub API: gone, archived,
renamed, or with no push in 12 months (9 months puts it on the watch list).
Other links get an HTTP check: dead, erroring, or redirected (301, 302, 307
or 308; the list links the final page).
Archived repositories that are marked as frozen knowledge references
(`frozen: true` on a `knowledge` entry whose agent_notes say it is frozen;
see the Q1 exception in CONTRIBUTING.md) are listed as "note", not "remove".

Entries whose commercial-use evidence is older than EVIDENCE_MAX_AGE_DAYS are
flagged for a re-read, because pricing pages and terms change.

It cannot tell whether a licence changed; that is the evidence re-read.

Every request has a total deadline (DEADLINE seconds), not just a socket
timeout, so a server that holds a connection open or trickles bytes cannot
stall the run.

The evidence URL of each entry is checked too (when it differs from the entry
URL), because quoted terms live there. Evidence-URL findings use the
"evidence" severity and are listed in their own section, so they never make
the audit actionable on their own. A redirect that changes only "www.", a
trailing slash, upgrades http to https, or adds or removes a leading locale
segment (for example /en-us/) points at the same page and is not reported.
An https to http downgrade or a switch to a different locale is reported.

Entries are checked in parallel by a thread pool (--jobs, default 8). The
report is sorted by severity, entry name and URL, so it does not depend on
which check finishes first.

Usage: GITHUB_TOKEN=... python3 scripts/audit.py [--status-file PATH] [--only TEXT] [--jobs N]
Prints a Markdown report; with --status-file writes "actionable" or "clean".
Run with --help for the options.
"""
from __future__ import annotations

import argparse
import datetime as dt
import http.client
import json
import re
import os
import sys
import threading
import urllib.parse
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.error
import urllib.request

from lib import GITHUB_REPO, load, norm_url, says_frozen

STALE_DAYS = 365
WARN_DAYS = 270
EVIDENCE_MAX_AGE_DAYS = 180
TIMEOUT = 20  # per socket operation
DEADLINE = 30  # whole URL check, HEAD and GET together, connect to last byte
JOBS = 8  # entries checked in parallel
REDIRECTS = (301, 302, 307, 308)
UA = "awesome-agent-gamedev-audit"
TODAY = dt.date.today()


def with_deadline(fn, *args, deadline=None):
    """Run fn(*args) and return its result, or raise TimeoutError after deadline seconds.

    The worker is a daemon thread, so one left hanging cannot keep the process alive.
    """
    if deadline is None:
        deadline = DEADLINE
    result = {}

    def run():
        try:
            result["value"] = fn(*args)
        except BaseException as err:  # re-raised in the caller's thread
            result["error"] = err

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(deadline)
    if worker.is_alive():
        raise TimeoutError(f"no complete answer within {deadline} s")
    if "error" in result:
        raise result["error"]
    return result["value"]


def _open(opener, req):
    with opener.open(req, timeout=TIMEOUT) as r:
        return r.status


def _remaining(deadline_at: float) -> float:
    return deadline_at - time.monotonic()


def http_status(url: str) -> tuple[int | None, str | None]:
    """Return (status, location) without following redirects; HEAD then GET.

    HEAD and GET share one DEADLINE budget, so a URL takes at most DEADLINE
    seconds even when a connect timeout comes back as URLError.
    """
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    deadline_at = time.monotonic() + DEADLINE
    for method in ("HEAD", "GET"):
        remaining = _remaining(deadline_at)
        if remaining <= 0:
            return None, None
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            return with_deadline(_open, opener, req, deadline=remaining), None
        except urllib.error.HTTPError as err:
            if 300 <= err.code < 400:
                return err.code, err.headers.get("Location")
            if method == "GET":
                return err.code, None
        except TimeoutError:
            # The total deadline passed; a GET would only wait again.
            return None, None
        except (urllib.error.URLError, OSError, http.client.HTTPException) as err:
            # HTTPException is a reply Python cannot parse, such as one with
            # more than 100 headers; it is not an OSError. One odd server must
            # not stop the audit of every other entry.
            if isinstance(err, http.client.HTTPException):
                print(f"{method} {url}: {type(err).__name__}: {err}", file=sys.stderr)
            reason = getattr(err, "reason", err)
            if isinstance(reason, TimeoutError) or "timed out" in str(reason):
                # A connect timeout: the server is not answering, GET would not either.
                return None, None
            if method == "GET":
                return None, None
    return None, None


def github(owner: str, repo: str):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{owner}/{repo}",
        headers={"User-Agent": UA, "Accept": "application/vnd.github+json",
                 **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
                    if os.environ.get("GITHUB_TOKEN") else {})})

    def fetch():
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, json.load(r)
    try:
        return with_deadline(fetch)
    except urllib.error.HTTPError as err:
        return err.code, None
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException):
        return None, None


SEVERITY_ORDER = ["remove", "fix", "recheck", "check", "watch", "note", "evidence"]
ACTIONABLE = ("remove", "fix", "recheck")


# ISO 639-1 language codes, used to recognise a leading locale path segment
# such as /en/, /de/ or /pt-br/. Two-letter sections that are not languages
# (pc, ui, xr, js, vr, ...) are therefore never treated as locales.
ISO_639_1 = frozenset("""
aa ab ae af ak am an ar as av ay az ba be bg bh bi bm bn bo br bs ca ce ch co cr cs cu cv cy
da de dv dz ee el en eo es et eu fa ff fi fj fo fr fy ga gd gl gn gu gv ha he hi ho hr ht hu
hy hz ia id ie ig ii ik io is it iu ja jv ka kg ki kj kk kl km kn ko kr ks ku kv kw ky la lb
lg li ln lo lt lu lv mg mh mi mk ml mn mr ms mt my na nb nd ne ng nl nn no nr nv ny oc oj om
or os pa pi pl ps pt qu rm rn ro ru rw sa sc sd se sg si sk sl sm sn so sq sr ss st su sv sw
ta te tg th ti tk tl tn to tr ts tt tw ty ug uk ur uz ve vi vo wa wo xh yi yo za zh zu
""".split())
LOCALE_SEGMENT = re.compile(r"^([a-z]{2})(?:-[a-z]{2})?$")


def split_page(url: str) -> tuple[str, str, str, str | None]:
    """(scheme, host without www, path, leading locale or None).

    The path has the trailing slash removed and keeps the query. A leading
    segment counts as a locale only when its language part is an ISO 639-1
    code.
    """
    parts = urllib.parse.urlsplit(url)
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    segments = [seg for seg in parts.path.split("/") if seg]
    locale = None
    if segments:
        match = LOCALE_SEGMENT.match(segments[0].lower())
        if match and match.group(1) in ISO_639_1:
            locale = segments.pop(0).lower()
    path = "/".join(segments)
    if parts.query:
        path += "?" + parts.query
    return parts.scheme.lower(), host, path, locale


def same_page(url: str, target: str) -> bool:
    """True when target differs from url only cosmetically.

    Cosmetic means: http upgraded to https, "www." added or removed, a
    trailing slash added or removed, or a leading locale prefix added or
    removed. An https to http downgrade, a switch to a different locale
    (/en/pricing to /de/pricing) and any host, path or query change are not
    cosmetic.
    """
    scheme, host, path, locale = split_page(url)
    t_scheme, t_host, t_path, t_locale = split_page(target)
    if scheme == "https" and t_scheme == "http":
        return False
    if (host, path) != (t_host, t_path):
        return False
    # Compare the language part only, so /en-us/ and /en/ are the same locale.
    return locale is None or t_locale is None or locale[:2] == t_locale[:2]


def is_frozen_knowledge(e) -> bool:
    """Q1 exception: a knowledge entry marked frozen: true and saying so in agent_notes."""
    return (e.get("frozen") is True and e.get("kind") == "knowledge"
            and says_frozen(e.get("agent_notes", "")))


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
        elif status in REDIRECTS:
            findings.append(("fix", f"HTTP {status} redirect to {location}"))
        elif status is None or status >= 500:
            findings.append(("check", f"HTTP {status or 'no response'}"))
    ev_url = (e.get("evidence") or {}).get("url")
    if ev_url and norm_url(ev_url) != norm_url(e["url"]):
        status, location = http_status(ev_url)
        if status in (404, 410):
            findings.append(("evidence", f"evidence URL {ev_url} returns HTTP {status}"))
        elif status in REDIRECTS:
            target = urllib.parse.urljoin(ev_url, location) if location else None
            if not (target and same_page(ev_url, target)):
                findings.append(("evidence", f"evidence URL {ev_url}: HTTP {status} redirect to {location}"))
        elif status is None or status >= 500:
            findings.append(("evidence", f"evidence URL {ev_url}: HTTP {status or 'no response'}"))
    checked = dt.date.fromisoformat(str(e["evidence"]["checked"]))
    if (TODAY - checked).days > EVIDENCE_MAX_AGE_DAYS:
        findings.append(("recheck", f"commercial-use evidence read {checked}; re-read the terms"))
    return findings


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Audit every entry in data/entries.yaml and print a Markdown report.",
        epilog="Set GITHUB_TOKEN to raise the GitHub API rate limit.")
    parser.add_argument("--status-file", metavar="PATH",
                        help='write "actionable" or "clean" to PATH')
    parser.add_argument("--only", metavar="TEXT", action="append", default=[],
                        help="check only entries whose name or URL contains TEXT "
                             "(case-insensitive; repeatable)")
    parser.add_argument("--jobs", type=int, default=JOBS, metavar="N",
                        help=f"entries checked in parallel (default {JOBS}; 1 = serial)")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    return args


def main(argv) -> int:
    args = parse_args(argv)
    status_file = args.status_file
    _, entries, _ = load()
    if args.only:
        wanted = [t.lower() for t in args.only]
        entries = [e for e in entries
                   if any(t in e["name"].lower() or t in e["url"].lower() for t in wanted)]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(check, entries))  # map keeps the input order
    rows = []
    for e, found in zip(entries, results):
        for severity, msg in found:
            rows.append((severity, e["name"], e["url"], msg))
    order = SEVERITY_ORDER
    rows.sort(key=lambda r: (order.index(r[0]), r[1].lower(), r[2].lower()))
    print(f"# Entry audit {TODAY}\n")
    print(f"Checked {len(entries)} entries.\n")
    main_rows = [r for r in rows if r[0] != "evidence"]
    evidence_rows = [r for r in rows if r[0] == "evidence"]
    if main_rows:
        print("| Action | Entry | Finding |\n| --- | --- | --- |")
        for severity, name, url, msg in main_rows:
            print(f"| {severity} | [{name}]({url}) | {msg} |")
    else:
        print("Nothing to act on.")
    if evidence_rows:
        print("\n## Evidence URLs (not actionable)\n")
        print("Dead or moved evidence (licence or pricing) pages. Redirects that change only "
              "`www.` or a trailing slash, upgrade http to https, or add or remove a leading locale "
              "segment are not listed. "
              "These rows never make the audit actionable on their own.\n")
        print("| Entry | Finding |\n| --- | --- |")
        for _, name, url, msg in evidence_rows:
            print(f"| [{name}]({url}) | {msg} |")
    actionable = any(r[0] in ACTIONABLE for r in rows)
    if status_file:
        with open(status_file, "w") as fh:
            fh.write("actionable" if actionable else "clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
