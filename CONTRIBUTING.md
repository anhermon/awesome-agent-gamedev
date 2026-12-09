# Contributing

Thanks for helping keep this list accurate. The list exists so that an agent
or a person building a game can pick a tool, asset, or service and ship a
**commercial** game with it without a licensing surprise. That one promise
drives every rule below.

## How the repository works

`data/entries.yaml` is the source of truth. `README.md`, `DECLINED.md`,
`evidence/licenses.md`, `llms.txt`, and `data/entries.json` are generated from
it by `python3 scripts/build.py`; CI fails if they are out of date. A pull
request edits the YAML and commits the regenerated files.

```yaml
- name: Godot Engine
  url: https://github.com/godotengine/godot
  section: engines            # an id from data/sections.yaml
  tier: free                  # free | paid (see C4)
  kind: engine                # engine library tool asset service mcp skill plugin model knowledge standard
  description: Open-source 2D and 3D engine with its own editor, GDScript and C# scripting, and exporters for desktop, mobile, web, and consoles via third parties.
  license: MIT
  commercial: No royalties, fees, or revenue caps; keep the licence notice.
  evidence:
    url: https://godotengine.org/license/
    quote: "You are free to use Godot Engine, free of charge, for any purpose including commercial."
    checked: 2026-12-06
  last_commit: 2026-12-05     # GitHub projects only
  agent_notes: Headless export with `godot --headless --export-release`.
  frozen: true                # optional; knowledge entries only, see the Q1 exception
```

`python3 scripts/query.py` filters the data from the command line.

## Rules

### Commercial use (C)

| # | Rule | Applies when | Outcome |
|---|------|--------------|---------|
| C1 | **No non-commercial grants.** CC BY-NC (any variant), "personal use only", "evaluation only", "research only", or any licence or terms that forbid selling a game made with it. | Always. | Decline; record in `data/declined.yaml`. |
| C2 | **No territorial or field-of-use bans.** Licences that exclude regions (for example the EU, UK, or South Korea) or require written permission to ship. | Model licences especially. | Decline. |
| C3 | **No mixed-licence sources without a filter.** A marketplace or site whose items carry different licences, some of them non-commercial, is listed only if it has a reliable commercial-only filter, and the entry says how to use it. | Asset sites, sound libraries, shader galleries. | Include with the filter instruction, or decline. |
| C4 | **Free vs paid.** `free` means you can ship commercially without paying. `paid` means commercial use needs a purchase or subscription. A service whose free tier forbids commercial use is listed only as `paid`, and the entry names the minimum plan. | Freemium tools and services. | Classify accordingly. |
| C5 | **Pricing conditions are disclosed, not disqualifying.** Royalties above a threshold, revenue or funding caps on a free or indie tier, and attribution requirements are allowed, and must be stated in `commercial`. | Unreal's royalty, Unity's revenue cap, FMOD and Wwise budget limits, CC BY attribution. | State the threshold. |
| C6 | **Copyleft is named.** GPL or LGPL tools whose output you ship (an editor) are fine. A GPL or LGPL *library* you link into the game is listed with the licence named so you can decide. CC BY-SA assets are listed with the share-alike obligation named. | Libraries and assets. | Name the obligation. |
| C7 | **The output's licence is what counts.** For a generator or an MCP server, `license` is the licence of what you ship (the output), and `commercial` says who owns it on which plan. | Generative AI, asset MCP servers. | Describe the output terms. |
| C8 | **Primary sources only.** The evidence URL is the licence file, EULA, terms of service, or the vendor's own licensing or pricing page, quoted. Blog posts and memory are not evidence. | Always. | Decline as unverified. |

This list is not legal advice. Terms change: the weekly audit flags evidence
older than 180 days for a re-read, and you should re-read the terms of
anything you depend on before release.

### Quality (Q)

| # | Rule | Test | Action when it fails |
|---|------|------|----------------------|
| Q1 | Alive | The link resolves and the repository is not archived. *Exception:* a `knowledge` entry that points at an intentionally frozen reference (for example a released game's source, a paper or a talk) may stay if its link still resolves. Mark it `frozen: true`, and its `agent_notes` must say it is frozen. The weekly audit does not flag such entries as archived. | Fix the link or remove. |
| Q2 | Maintained | Last commit within 12 months (watch list at 9). Knowledge entries and stable standards are exempt. | Remove. |
| Q3 | Not end-of-life | No sunset, shutdown, or maintenance-only notice. | Remove, citing the notice. |
| Q4 | Old enough to judge | At least 8 weeks since creation or first public release. | Decline; resubmit later. |
| Q5 | Real docs | Install or usage steps exist. Hosted products need public docs or terms that back the description. | Decline or remove. |
| Q6 | In scope | It helps someone design, build, test, or ship a game. | Decline or recategorise. |
| Q7 | Exercised | For tools, libraries, and MCP servers: you installed or ran it, or read its source enough to confirm the description, and the PR says which. | Decline. |
| Q8 | One entry, one place | Each project appears once, in the section it fits best. | Merge or move. |
| Q9 | Format | One plain sentence describing behaviour, ending with a period, no marketing words. | Reword. |

## Adding an entry

1. Check `DECLINED.md`.
2. Add the entry to `data/entries.yaml` with real evidence.
3. Run `pip install pyyaml && python3 scripts/build.py && python3 -m unittest discover -s tests`.
4. Open a pull request and fill in the template.

Agents opening pull requests: the same rules apply, and the PR must include
the evidence quote you read, not a paraphrase.
