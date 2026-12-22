# Using this repository as an agent

This list is written for coding agents that are about to build, or are in
the middle of building, a game. Everything here can ship in a commercial
game; restricted options are in `DECLINED.md` with the reason.

**Making a small game from an idea? Open [`FACTORY.md`](FACTORY.md) and follow
it.** It has a default stack, so skip "How to choose" below.

## Fastest paths

- **Whole list, one file:** `llms.txt` (every entry with tier, kind, licence,
  and integration notes).
- **Structured:** `data/entries.json`, or `data/entries.yaml` in a clone.
  Fields: `name url section group tier kind description license commercial
  evidence{url,quote,checked} last_commit agent_notes`.
- **Filter:** `python3 scripts/query.py --sections`, then for example
  `python3 scripts/query.py --kind mcp --search unity` or
  `python3 scripts/query.py --group audio --tier free`.
- **As a Claude Code plugin:** `/plugin marketplace add anhermon/awesome-agent-gamedev`
  then `/plugin install gamedev-resources@awesome-agent-gamedev`; the
  `gamedev-resources` skill loads the right section on demand.

## How to choose

1. Decide the engine first (section `engines` / `frameworks`); most other
   choices (MCP server, test framework, networking) follow from it.
2. Wire the engine's MCP server (`mcp-engines`) and load its docs
   (`llm-docs`) before writing code.
3. Prefer `free` entries with `kind: asset` licensed CC0 for placeholder and
   prototype art; attribution-required licences (CC BY) need a credits
   screen, which is easy to forget.
4. For generated content, read `commercial` for the minimum plan, and record
   AI use for Steam's content survey.
5. Before release, re-read `evidence.url` for anything you depend on.

## Contributing back

If you find a tool that belongs here, open a pull request that follows
`CONTRIBUTING.md`, including the verbatim evidence quote.
