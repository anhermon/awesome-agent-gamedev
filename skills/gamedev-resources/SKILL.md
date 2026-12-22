---
name: gamedev-resources
description: Build a small finished game from an idea, and find commercially licensed tools, MCP servers, agent skills, assets, services, and design references for building a game. Use when starting or developing a game and choosing an engine, an engine MCP server, art or audio assets, an animation or mocap tool, an AI generator, a physics/networking/AI library, a test framework, a balancing or combat-design reference, or a build and distribution path; and whenever you need to know whether an asset or tool can be used in a commercial game.
---

# Game development resources

Asked to make a small game from an idea? Read `${CLAUDE_PLUGIN_ROOT}/FACTORY.md`
first and follow its steps and gates; come back here to look things up.

The plugin ships a curated, licence-checked list. Every entry can be used in a
commercial game; anything with non-commercial, territorial, or mixed terms
was excluded and is listed in `DECLINED.md` with the reason.

## How to use

The data lives at `${CLAUDE_PLUGIN_ROOT}/data/entries.json`. Do not read the whole file; query it:

```bash
cd "${CLAUDE_PLUGIN_ROOT}"
python3 scripts/query.py --sections                    # section ids and counts
python3 scripts/query.py --section mcp-engines         # one section
python3 scripts/query.py --kind mcp --search godot     # by kind and keyword
python3 scripts/query.py --group "3D art" --tier free  # by domain and tier
python3 scripts/query.py --search "pixel" --format json
```

## Choosing

- Pick the engine first; filter later choices (MCP server, testing,
  networking) by it.
- Each result has `license` (what you ship under) and `commercial` (the
  conditions: royalty thresholds, minimum paid plan, attribution). Tell the
  user about any attribution or revenue-threshold condition before relying on
  the entry.
- `tier: paid` with a note like "free tier is non-commercial" means do not use
  the free tier for shipped content.
- `evidence.url` is the primary source; re-read it before release, terms
  change.
- If nothing fits, say so rather than suggesting an unlisted asset source
  whose licence you have not checked.
