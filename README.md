# Awesome Agent Game Dev [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Tools, MCP servers, agent skills, assets, services, and design references for building a game with an AI agent, every one of them checked to be usable in a **commercial** game.

For coding agents (and the people steering them) that are about to start a game or are in the middle of one. It covers the whole pipeline: engines and the MCP servers that let an agent drive them, game design (balancing, combat, game feel, level design), systems (physics, AI, procedural generation, networking), 2D and 3D art, animation and motion capture, generative AI, audio, narrative, localisation, accessibility, testing, profiling, and shipping.

**The commercial-use rule.** Every entry was checked against its primary source (licence file, EULA, terms of service, or the vendor's licensing page) for the right to ship a commercial game. Non-commercial licences, territorial bans, and free tiers that forbid commercial use are excluded: a service whose free plan is non-commercial is listed only under **Paid**, with the minimum plan named. Royalties, revenue caps, attribution, and share-alike obligations are allowed and stated on each line. Every exclusion and its reason is in [DECLINED.md](DECLINED.md); every source, quote, and read date is in [evidence/licenses.md](evidence/licenses.md). Terms change, so re-read the source of anything you depend on before release. This is not legal advice.

**455 entries** (362 free, 93 paid) · **87 researched and declined** · terms last read 2026-12-06 · re-audited weekly ([rules](CONTRIBUTING.md#rules)).

Each line reads: `name - what it does. licence · commercial conditions.`

## For agents

- One file with everything: [`llms.txt`](llms.txt). Structured: [`data/entries.json`](data/entries.json).
- Filter from a clone: `python3 scripts/query.py --kind mcp --search godot`, `--group audio --tier free`, `--sections`.
- As a Claude Code plugin: `/plugin marketplace add anhermon/awesome-agent-gamedev`, then `/plugin install gamedev-resources@awesome-agent-gamedev`. Its skill queries the data on demand.
- How to choose, in order: [AGENTS.md](AGENTS.md).

## Where to start

| You want to | Start with |
| --- | --- |
| Pick an engine an agent can drive end to end | [Game engines](#game-engines) (Godot, Unity, Unreal) or a [code-first framework](#code-first-frameworks-and-web-engines) for an all-text build |
| Let the agent edit scenes, run the game, and read logs | [MCP servers for engines and editors](#mcp-servers-for-engines-and-editors) for your engine, plus [LLM-ready documentation](#llm-ready-documentation) |
| Give the agent game-dev workflows | [Agent skills, plugins, and rules](#agent-skills-plugins-and-rules) |
| Get placeholder art that can ship | CC0 packs under [2D assets](#2d-assets-icons-and-fonts) and [3D models, materials, and HDRIs](#3d-models-materials-and-hdris) |
| Generate art, models, or sound for a commercial game | [Generative AI](#generative-ai): read each entry's minimum plan, then Steam's AI disclosure in [Distribution](#build-cicd-and-distribution) |
| Animate a character | [3D animation, rigging, and motion capture](#3d-animation-rigging-and-motion-capture) or [2D animation](#2d-animation) |
| Balance numbers, drop rates, or an economy | [Balancing and economy](#balancing-and-economy) and the simulation recipe below |
| Make combat and movement feel good | [Combat, movement, and game feel](#combat-movement-and-game-feel), [Physics](#physics) |
| Write NPC behaviour | [Game AI and pathfinding](#game-ai-and-pathfinding) |
| Add sound and music | [Audio tools and middleware](#audio-tools-and-middleware), [Sound effects and music libraries](#sound-effects-and-music-libraries) |
| Test and play-test automatically | [Testing and automation](#testing-and-automation) |
| Build in CI and ship to stores | [Build, CI/CD, and distribution](#build-cicd-and-distribution) |

## Recipes

Patterns from a production game built by several coding agents in Godot, using tools on this list. They suit agents because each turns a judgement call into a command with an exit code.

**Balance by simulation, not by feel.** Keep every balance number in data files, write bot policies that play the game headlessly (an aggressive kiter, a defensive turtle, a random floor), and run thousands of seeded games per variant with JSON patches over the data. Write the targets before the sweep (win-rate bands per bot, a ceiling on deaths per wave), compare each candidate against an empty-patch baseline on the same seeds, include one deliberately broken patch as a positive control, and confirm the winner on fresh seeds.

**Make the simulation deterministic and replay it in CI.** Run the game logic on a fixed tick with a seeded RNG and no engine time or input calls, hash the state at the end of each run, and record inputs. A replay test that prints OK or MISMATCH catches desyncs, makes bugs reproducible from a seed, and is what makes lockstep or rollback multiplayer possible later.

**Gate every imported model against a contract.** Run Blender headless (`blender -b -P audit.py`) over each `.glb` to check scale, normals, ground contact, floating parts, UVs, triangle budget, and named sockets against a small JSON contract, then generate LODs with gltfpack and render a turntable still for review. Generated meshes (from an image-to-3D service) and hand-made ones go through the same gate.

**Keep a credits manifest and test it.** One `CREDITS.json` per asset folder records each shipped file's source, author, licence, and edit. A test fails the build when a file has no entry or a licence outside the allowed set (for example CC0, MIT, CC BY with credit), and the credits screen is generated from the same file. For AI-generated files, record the service, plan, prompt, and date.

**Check the look with numbers.** Capture frames from a fixed seed and camera, measure the art-direction targets that matter (share of deep-dark pixels, warm light around the action, contrast in key areas), and fail the check when a change drifts out of the bands. It catches lighting regressions that unit tests cannot.

**Build sound effects by layering, then match loudness.** Layer a transient, a body, and a tail from CC0 recordings, pitch for weight, normalise each category to a target loudness (EBU R128 / LUFS via ffmpeg's `loudnorm` or pyloudnorm) with a peak limit, and record each layer's source in the credits manifest.

**Profile against a fixed scenario and diff refs.** Profile the same seeded late-game scenario on two git refs and produce differential flamegraphs (what grew, what shrank) before claiming a performance win.

## Contents

- [Agent tooling](#agent-tooling)
  - [MCP servers for engines and editors](#mcp-servers-for-engines-and-editors)
  - [MCP servers for assets and content](#mcp-servers-for-assets-and-content)
  - [Agent skills, plugins, and rules](#agent-skills-plugins-and-rules)
  - [LLM-ready documentation](#llm-ready-documentation)
- [Engines and frameworks](#engines-and-frameworks)
  - [Game engines](#game-engines)
  - [Code-first frameworks and web engines](#code-first-frameworks-and-web-engines)
- [Game design](#game-design)
  - [Design fundamentals](#design-fundamentals)
  - [Balancing and economy](#balancing-and-economy)
  - [Combat, movement, and game feel](#combat-movement-and-game-feel)
  - [Level design](#level-design)
- [Systems](#systems)
  - [Physics](#physics)
  - [Game AI and pathfinding](#game-ai-and-pathfinding)
  - [Procedural generation](#procedural-generation)
  - [Networking and multiplayer](#networking-and-multiplayer)
  - [Backend, LiveOps, and analytics](#backend-liveops-and-analytics)
- [2D art](#2d-art)
  - [Pixel art and 2D tools](#pixel-art-and-2d-tools)
  - [2D animation](#2d-animation)
  - [Tilemaps, level editors, and sprite packing](#tilemaps-level-editors-and-sprite-packing)
  - [2D assets, icons, and fonts](#2d-assets-icons-and-fonts)
  - [Game UI and UX](#game-ui-and-ux)
  - [VFX, particles, and shaders](#vfx-particles-and-shaders)
- [3D art](#3d-art)
  - [3D modeling, sculpting, and texturing](#3d-modeling-sculpting-and-texturing)
  - [3D models, materials, and HDRIs](#3d-models-materials-and-hdris)
  - [3D animation, rigging, and motion capture](#3d-animation-rigging-and-motion-capture)
  - [Characters and avatars](#characters-and-avatars)
  - [Terrain and environments](#terrain-and-environments)
- [Generative AI](#generative-ai)
  - [Image and sprite generation](#image-and-sprite-generation)
  - [3D model and texture generation](#3d-model-and-texture-generation)
  - [Open models to self-host](#open-models-to-self-host)
  - [Voice, sound effect, and music generation](#voice-sound-effect-and-music-generation)
  - [Motion generation](#motion-generation)
  - [In-game LLMs and conversational NPCs](#in-game-llms-and-conversational-npcs)
- [Audio](#audio)
  - [Audio tools and middleware](#audio-tools-and-middleware)
  - [Sound effects and music libraries](#sound-effects-and-music-libraries)
- [Narrative, localisation, and accessibility](#narrative-localisation-and-accessibility)
  - [Narrative and dialogue](#narrative-and-dialogue)
  - [Localisation](#localisation)
  - [Accessibility](#accessibility)
- [Testing and quality](#testing-and-quality)
  - [Testing and automation](#testing-and-automation)
  - [Crash reporting and playtesting](#crash-reporting-and-playtesting)
  - [Performance and profiling](#performance-and-profiling)
- [Build and ship](#build-and-ship)
  - [Build, CI/CD, and distribution](#build-cicd-and-distribution)
  - [Version control and production](#version-control-and-production)
- [Related lists](#related-lists)

## Agent tooling

### MCP servers for engines and editors

Let an agent drive a running editor: create scenes and nodes, edit scripts, run the game, and read the console. Most need an editor plugin plus a local MCP server; check the transport and the editor version each one supports before you wire it into a harness.

**Free**

- [MCP for Unity (CoplayDev)](https://github.com/CoplayDev/unity-mcp) - Unity Editor bridge that lets any MCP client manage scenes, GameObjects, assets, C# scripts, tests, profiling and builds through about 50 tool entrypoints. _MIT · Dev tool; it does not license your game._
- [AI Game Developer / Unity-MCP (IvanMurzak)](https://github.com/IvanMurzak/Unity-MCP) - Unity plugin plus MCP server and CLI that let agents query and mutate scenes, prefabs and assets via a query language, run C# with Roslyn, run EditMode/PlayMode tests and take screenshots. _Apache-2.0 · Dev tool; it does not license your game. Optional cloud relay is free._
- [MCP Unity (CoderGamester)](https://github.com/CoderGamester/mcp-unity) - Unity Editor package with a Node.js MCP server exposing GameObject, component, scene, prefab, material, package, test-runner and play-mode tools. _MIT · Dev tool; it does not license your game._
- [Unity CLI MCP mode (official)](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli) - Unity's official command-line interface, whose `unity mcp` mode exposes an MCP server that drives a running Editor through the Unity Pipeline package. _Proprietary (Unity Terms of Service) · Free to use; it automates the Unity Editor, so normal Unity plan terms apply to the game (Unity Personal revenue/funding cap - see engines cluster)._
- [Unreal MCP (Epic, experimental, UE 5.8)](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor) - Experimental engine plugin that embeds an MCP server in the Unreal Editor process so agents can drive the editor through registered toolsets (Editor, PCG, Semantic Search and others). _Unreal Engine EULA · Ships with Unreal Engine; standard UE terms (5% royalty on gross revenue above USD 1M per product)._
- [Unreal-MCP / AI Game Developer for Unreal (IvanMurzak)](https://github.com/IvanMurzak/Unreal-MCP) - Unreal Editor plugin with a bundled .NET sidecar that lets agents author and compile C++ and Blueprints, query/mutate actors and assets, run editor Python, search Fab and take viewport screenshots. _Apache-2.0 · Dev tool; it does not license your game._
- [UE-MCP (db-lyon)](https://github.com/db-lyon/ue-mcp) - Node.js MCP server and bridge plugin for Unreal Engine 5.4-5.9 that wraps Epic's native editor tools plus its own actions, with chained flows and rollback. _MIT · Dev tool; it does not license your game._
- [EngineWire / Unreal_mcp (ChiR24)](https://github.com/ChiR24/Unreal_mcp) - Native C++ Unreal Editor plugin that serves MCP itself and exposes 450+ editor capabilities (levels, Blueprints, UI, materials, effects) behind one searchable `unreal` tool. _MIT · Dev tool; it does not license your game._
- [unreal-engine-mcp local server (flopperam)](https://github.com/flopperam/unreal-engine-mcp) - Local Python MCP server plus bundled UnrealMCP C++ plugin for basic Unreal scene building, actor management and Blueprint operations. _MIT (stated in README) · Dev tool; it does not license your game._
- [Godot AI (hi-godot)](https://github.com/hi-godot/godot-ai) - Godot editor plugin plus Python server that gives MCP clients 46 tools / 120+ operations to build scenes, edit scripts and resources and inspect a live Godot editor. _MIT · Dev tool; it does not license your game._
- [Godot MCP (Coding-Solo)](https://github.com/Coding-Solo/godot-mcp) - Node MCP server that launches the Godot editor, runs projects in debug mode, captures debug output and performs scene and UID operations, mostly through Godot's CLI without an editor plugin. _MIT · Dev tool; it does not license your game._
- [Godlink MCP / godot-mcp (tomyud1)](https://github.com/tomyud1/godot-mcp) - Godot editor addon plus Node MCP server with 69 tools across 7 categories, an mcp_undo tool and a browser project visualizer. _MIT · Dev tool; it does not license your game._
- [Roblox Studio built-in MCP server](https://create.roblox.com/docs/studio/mcp) - MCP server built into Roblox Studio exposing script read/edit/search, Luau execution, data-model inspection, asset generation/insertion, playtest control, input simulation and screen capture. _Proprietary (Roblox Terms of Use) · Free part of Roblox Studio; games are monetized on-platform under Roblox terms (Developer Exchange). Platform-locked._
- [bevy_brp_mcp](https://github.com/natepiano/bevy_brp) - Rust MCP server that launches, inspects and mutates running Bevy apps over the Bevy Remote Protocol, with an optional extras plugin for screenshots and key input. _MIT OR Apache-2.0 · Dev tool; it does not license your game._
- [mcp-defold (haksanlulz)](https://github.com/haksanlulz/mcp-defold) - MCP server that builds and launches a Defold game with an in-game debug bridge so an agent can press inputs, read screen text, state JSON and logs, take screenshots and run headless tests. _MIT · Dev tool; it does not license your game._
- [PlayCanvas Editor MCP Server](https://github.com/playcanvas/editor-mcp-server) - Official PlayCanvas MCP server with 130 tools for entities, scripts, assets, materials, Store/asset import and builds in the PlayCanvas web Editor. _MIT · Dev tool; it does not license your game._
- [Blender MCP (Blender Lab, official)](https://projects.blender.org/lab/blender_mcp) - Blender Foundation's lightweight MCP server and add-on that lets agents inspect and edit Blender scenes. _GPL-3.0-or-later · Dev tool; it does not license your game. Assets you author in Blender are yours._
- [blender-mcp / MCP for Blender (ahujasid)](https://github.com/ahujasid/blender-mcp) - Socket-based Blender add-on plus Python MCP server for scene inspection/editing, Python execution, viewport screenshots and asset import/generation. _GPL-3.0 · Dev tool; it does not license your game._
- [Aseprite MCP Tools (diivi)](https://github.com/diivi/aseprite-mcp) - Python MCP server with 123 tools driving Aseprite via Lua for canvas, drawing, layers, animation, palettes, tilemaps, effects, exports and visual-feedback analysis. _MIT · Dev tool; it does not license your game. Aseprite itself is a paid commercial-OK app._
- [Figma MCP server (official)](https://developers.figma.com/docs/figma-mcp-server/) - Figma's official MCP server that gives agents design context (frames, variables, components) and can write to the canvas, useful for game UI mockups. _Proprietary (Figma terms) · Remote server available on all plans; heavier use needs a Full/Dev seat on a paid plan (View/Collab seats: 20 calls/month)._
- [Framelink Figma MCP (GLips/Figma-Context-MCP)](https://github.com/GLips/Figma-Context-MCP) - MCP server that fetches simplified Figma layout/style data and downloads images so coding agents can implement designs. _MIT · Dev tool; it does not license your game. Needs a Figma API token._

**Paid**

- [GDAI MCP](https://gdaimcp.com) - Paid Godot 4.1+ editor plugin with a built-in MCP server that lets clients create scenes, nodes, resources and scripts and read open-script errors. _Proprietary plugin license (USD 19 one-time) · Paid one-time license explicitly covers commercial game development with Godot._
- [Godot MCP Pro (youichi-uda)](https://github.com/youichi-uda/godot-mcp-pro) - Paid MCP server plus open-source editor plugin that gives AI agents about 190 tools to drive the Godot 4 editor (scenes, nodes, physics, animation, playtesting). _Editor plugin MIT; MCP server proprietary (one-time USD 15) · Licence explicitly allows use in unlimited personal and commercial projects; you may not redistribute the server source. Nothing of it ships in your game._

### MCP servers for assets and content

MCP servers that create or fetch art, models, and audio. The server's licence is not the output's licence: the commercial terms below are for what it produces, and several are only commercial on a paid plan.

**Free**

- [Meshy MCP Server](https://github.com/meshy-dev/meshy-mcp-server) - Official MCP server for Meshy's 3D generation API: text/image to 3D, texturing, remeshing, rigging/animation and model download. _MIT (server); Meshy output: CC BY 4.0 on Free plan, owned outright on paid plans · Free plan output is CC BY 4.0 (commercial OK with 'Model created with Meshy' attribution); paid plans own output with no attribution. Downloads in some formats need Pro._

**Paid**

- [ElevenLabs hosted MCP](https://elevenlabs.io/docs/agents-platform/operate/hosted-mcp) - ElevenLabs' hosted MCP server for text-to-speech, voice design, sound effects, music and transcription. _Proprietary service (ElevenLabs Terms) · Free plan is non-commercial and requires attribution; commercial license from Starter (USD 6/month) upward._

### Agent skills, plugins, and rules

Skills, Claude Code plugins, subagent packs, and editor rules that give a coding agent game-specific knowledge or workflows.

**Free**

- [Claude Code Game Studios (Donchitos)](https://github.com/Donchitos/Claude-Code-Game-Studios) - Claude Code project template with 49 subagents, 78 skills, hooks and rules that turns a one-line idea into a brief and a playable browser prototype, then iterates on it. _MIT · MIT template; generated game code is yours._
- [Awesome GameDev Agent Skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) - Collection of ~80 version-pinned SKILL.md skills with a router covering Godot, Unity, Unreal, Phaser/Three.js/PixiJS, Bevy, Roblox, genres, disciplines (game feel, physics tuning, save systems, procedural gen) and publishing workflows (Steam, itch). _Apache-2.0 · Dev tool; it does not license your game._
- [game-development plugin (wshobson/agents)](https://github.com/wshobson/agents/tree/main/plugins/game-development) - Claude Code plugin with unity-developer and minecraft-bukkit-pro subagents plus godot-gdscript-patterns and unity-ecs-patterns skills. _MIT · Dev tool; it does not license your game._
- [Anthropic skills: web-artifacts-builder](https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder) - Anthropic skill that scaffolds and bundles multi-file React/Tailwind web apps into a single HTML file, usable for small browser games. _Apache-2.0 · Dev tool; it does not license your game._
- [Anthropic skills: algorithmic-art](https://github.com/anthropics/skills/tree/main/skills/algorithmic-art) - Anthropic skill for seeded generative art with p5.js, useful for procedural backgrounds, particles and title screens. _Apache-2.0 · Dev tool; it does not license your game._
- [Anthropic skills: skill-creator and mcp-builder](https://github.com/anthropics/skills/tree/main/skills/skill-creator) - Anthropic skills for authoring and evaluating new skills (skill-creator) and building MCP servers (mcp-builder), for wrapping a game's own tools or engine. _Apache-2.0 · Dev tool; it does not license your game._
- [Unity official agent plugin (unity-agent-plugin)](https://github.com/Unity-Technologies/unity-agent-plugin) - First-party Unity plugin for Claude Code, Codex, Grok and Antigravity that bundles Unity-authored engineering skills with the Unity CLI and its MCP server. _Unity Companion License v1.4 · Free, royalty-free licence for use with Unity; your game's normal Unity plan terms apply. Unity's FAQ: plugin, CLI and MCP server are free with no concurrency limits._
- [Godot-MCP / AI Game Developer for Godot (IvanMurzak)](https://github.com/IvanMurzak/Godot-MCP) - C# Godot editor addon plus MCP server that exposes Godot editor and scene operations as AI tools, the Godot counterpart of IvanMurzak's Unity-MCP. _Apache-2.0 · OSI licence; it is an editor tool, so nothing has to ship in your game._

**Paid**

- [GameDriver](https://www2.gamedriver.io/en-us/pricing) - Commercial automated-testing framework for Unity and Unreal (plus XR, mobile, console) with an SDK, HierarchyPath object queries and a standalone Test Assistant. _Proprietary subscription · Commercial QA product licensed per project (unlimited team members); no runtime component ships in your game. Pricing from USD 200/node/month with a 5-node minimum, billed annually; free trial._

### LLM-ready documentation

Engine and API documentation published in a form an agent can load directly (llms.txt, Markdown exports, docs MCP servers), so it codes against the version you use rather than its training data.

**Free**

- [Context7](https://github.com/upstash/context7) - MCP server and CLI that fetch current, version-specific library documentation and code examples into the agent's context. _MIT (client/MCP server) · MIT server; hosted docs API is free with rate limits (free API key raises limits). Only retrieves docs, nothing shipped._
- [Defold llms.txt](https://defold.com/llms.txt) - Official llms.txt index of Defold manuals and API reference as per-page Markdown plus single-file full bundles for LLM context. _Defold docs (Defold Foundation) · Documentation for reading; Defold engine itself is free for commercial use (see engines cluster)._

## Engines and frameworks

### Game engines

Full engines with an editor. Royalties and revenue caps are listed with each entry; none of them stops you shipping a commercial game.

**Free**

- [Godot Engine](https://github.com/godotengine/godot) - Open-source 2D/3D engine with GDScript and C#, editor, and exporters for desktop, mobile and web. _MIT · MIT: no royalties or fees; keep the copyright notice._
- [Defold](https://github.com/defold/defold) - Lightweight 2D/3D engine with Lua scripting, editor and one-click builds for desktop, mobile, web and consoles. _Defold License 1.0 (Apache-2.0-derived) · Free with no royalties; the only extra restriction is you may not sell the engine itself as a game-engine product._
- [Open 3D Engine (O3DE)](https://github.com/o3de/o3de) - Linux Foundation-hosted modular AAA-oriented 3D engine (successor of Amazon Lumberyard). _Apache-2.0 OR MIT · Apache-2.0 by default, MIT at your option; no royalties._
- [Stride](https://github.com/stride3d/stride) - C#/.NET 3D engine with editor, forward+ renderer and VR support. _MIT · MIT; no royalties._
- [Cocos (cocos-engine / Cocos Creator)](https://github.com/cocos/cocos-engine) - TypeScript 2D/3D engine behind Cocos Creator, strong on mobile and mini-game platforms. _MIT (engine); Cocos Creator editor proprietary freeware · Engine is MIT; official FAQ says Creator is free with no royalty fees._
- [Roblox (Studio + DevEx)](https://create.roblox.com/docs/production/monetization/developer-exchange) - Free engine and platform where experiences run only inside Roblox and earn Robux convertible to cash via DevEx. _Roblox Terms of Use + DevEx Terms · Free to build and monetize on-platform; cash-out via DevEx needs ≥30,000 Earned Robux at US$0.0038/Robux (higher U.S. 18+ rate); games cannot ship outside Roblox._
- [godot-rust (gdext)](https://github.com/godot-rust/gdext) - Rust bindings for Godot 4 via GDExtension, letting Rust and GDScript code call each other type-safely. _MPL-2.0 · MPL-2.0 file-level copyleft only; commercial closed-source games are explicitly fine._
- [Godot Asset Library](https://godotengine.org/asset-library/asset) - Official catalogue of Godot addons, demos and templates, filterable by Godot version and licence, installable from the editor. _Per asset (open licences only) · Licence filter lists only open licences (MIT, MPL, Apache, BSD, GPL/LGPL/AGPL, CC0, CC-BY, CC-BY-SA); prefer MIT/CC0 and note copyleft ones._

**Paid**

- [Unity](https://unity.com/products) - Widely used commercial 2D/3D engine with C# scripting and broad platform support. _Proprietary (Unity Terms of Service) · Personal is free if total revenue+funding < US$200,000 in last 12 months; above that Unity Pro (~US$2,310/seat/yr from Jan 2026); Runtime Fee cancelled Sept 2024._
- [Unreal Engine](https://www.unrealengine.com/en-US/license) - AAA 3D engine with C++ and Blueprints, full source access via GitHub after account linking. _Unreal Engine EULA (source-available) · Free to use; 5% royalty on lifetime gross revenue above US$1M per product; Epic Games Store sales are royalty-free._
- [Flax Engine](https://github.com/FlaxEngine/FlaxEngine) - C++/C# 3D engine with editor and full source on GitHub. _Flax Engine EULA (source-available) · Free for non-commercial use; commercial products pay 4% royalty on earnings above US$250,000 per calendar quarter._
- [GameMaker](https://gamemaker.io/en/get) - 2D engine with GML scripting and visual editor, popular for indie 2D games. _Proprietary EULA · Free plan is non-commercial only; commercial release (non-console) needs the one-time Professional license (~US$99.99); consoles need Enterprise. GMRT announced free for commercial use from 1 Jan 2027 (not yet in effect)._
- [Construct 3](https://www.construct.net/en/make-games/faq/monetising) - Browser-based no-code 2D game editor exporting HTML5, desktop and mobile builds. _Proprietary subscription · Free edition forbids making money; any paid Construct 3 licence (Personal or Business) allows commercial sale._

### Code-first frameworks and web engines

Libraries and engines you drive from code, often the easiest for an agent because everything is text and the build is a single command.

**Free**

- [Bevy](https://github.com/bevyengine/bevy) - Data-driven ECS game engine written in Rust, configured entirely in code. _MIT OR Apache-2.0 · Dual MIT/Apache-2.0 at your option; no royalties._
- [MonoGame](https://github.com/MonoGame/MonoGame) - C# framework (XNA successor) for 2D/3D games on desktop, mobile and consoles. _Ms-PL · Microsoft Public License grants royalty-free rights to distribute; console back-ends require platform NDAs._
- [raylib](https://github.com/raysan5/raylib) - Simple C library for games and graphics with bindings for 60+ languages. _zlib · zlib: free for any purpose including commercial; do not misrepresent origin._
- [LÖVE](https://github.com/love2d/love) - Lua framework for 2D games. _zlib (bundles LGPL OpenAL Soft) · LÖVE itself is zlib; the bundled OpenAL Soft is LGPL, so ship it as a dynamically linked library as LÖVE does._
- [Phaser](https://github.com/phaserjs/phaser) - HTML5 2D game framework for browsers (Canvas/WebGL). _MIT · MIT; no royalties._
- [three.js](https://github.com/mrdoob/three.js) - JavaScript 3D rendering library (WebGL/WebGPU) commonly used as the base of web games. _MIT · MIT; no royalties._
- [Babylon.js](https://github.com/BabylonJS/Babylon.js) - Full-featured JavaScript/TypeScript 3D engine for the web with physics, audio, GUI and inspector. _Apache-2.0 · Apache-2.0; no royalties._
- [PlayCanvas Engine](https://github.com/playcanvas/engine) - Open-source WebGL/WebGPU 3D engine behind the PlayCanvas editor. _MIT · Engine is MIT; the hosted PlayCanvas Editor is a separate service with its own plans._
- [libGDX](https://github.com/libgdx/libgdx) - Java/Kotlin cross-platform game framework for desktop, Android, iOS and web. _Apache-2.0 · Apache-2.0; no royalties._
- [Excalibur](https://github.com/excaliburjs/Excalibur) - TypeScript 2D game engine for the web. _BSD-2-Clause · BSD-2-Clause; keep the copyright notice._
- [Heaps](https://github.com/HeapsIO/heaps) - Haxe 2D/3D game framework used by Shiro Games (Northgard, Dune: Spice Wars). _MIT · MIT; no royalties._
- [Phaser AE](https://phaser.io/pricing) - Phaser Studio's source-available 2D/3D WebGPU-first engine built for LLM use, powering the Phaser Game Agent, with free and Pro expansion packs. _PolyForm Shield 1.0.0 + additional permission for games · Free to make, publish and sell games, with or without Pro (USD 20/month for Pro packs + credits); you may not build a competing engine or game-making service on it._

## Game design

### Design fundamentals

Books, essays, and talks on why games work. Free-to-read sources first.

**Free**

- [Game Programming Patterns (Robert Nystrom)](https://gameprogrammingpatterns.com/) - Free online book on architecture patterns for games (game loop, update method, component, event queue, object pool, spatial partition). _Free to read; code samples MIT · Reuse the MIT code samples with notice; the prose is CC BY-NC-ND, so do not republish the text._
- [MDA: A Formal Approach to Game Design and Game Research (Hunicke, LeBlanc, Zubek)](https://users.cs.northwestern.edu/~hunicke/MDA.pdf) - Short 2004 paper defining the Mechanics-Dynamics-Aesthetics framework for reasoning from rules to player experience. _All rights reserved (free PDF) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Game Design Concepts (Ian Schreiber, 2009 course)](https://gamedesignconcepts.wordpress.com/) - Free 20-lesson online game design course (iteration, prototyping, decision-making, flow, probability) with exercises. _CC BY 3.0 US · CC BY 3.0: text may be reused, even commercially, with attribution._
- [Raph Koster's website](https://www.raphkoster.com/) - Long-running blog by a veteran designer (Ultima Online, Star Wars Galaxies) on game design theory, online worlds and the industry. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Lostgarden (Daniel Cook)](https://lostgarden.com/) - Essays by Spry Fox's co-founder on game design practice, loops and arcs, economies and social systems. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Sid Meier's Interesting Decisions (GDC 2012)](https://www.youtube.com/watch?v=WggIdtrqgKg) - GDC talk breaking down which kinds of player decision are interesting and why. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [GDC talks on YouTube (GDC Festival of Gaming channel)](https://www.youtube.com/@GDCFestivalofGaming) - Official GDC channel with free recordings of selected talks, including a 'Game Design 101' playlist. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [GDC Vault free content](https://gdcvault.com/free) - Free section of the GDC Vault archive of talk videos and slides; free accounts also see part of recent content. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Game Maker's Toolkit (Mark Brown, YouTube)](https://www.youtube.com/@GMTK) - Video essays analysing the design of specific games and mechanics (platformer feel, boss design, level design, accessibility). _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Game Developer (formerly Gamasutra): design articles](https://www.gamedeveloper.com/design) - Trade site with decades of free postmortems, design articles and developer blogs. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Celia Hodent: Brains, UX and Games](https://celiahodent.com/) - Blog and talk index by the former Epic Games UX director on applying cognitive science and UX to game design. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [The Gamer's Brain: How Neuroscience and UX Can Impact Design (GDC 2015)](https://www.youtube.com/watch?v=XIpDLa585ao) - Free GDC talk version of Hodent's framework (perception, attention, memory) with practical UX implications. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [RogueBasin](https://www.roguebasin.com/index.php/Main_Page) - Community wiki for traditional roguelike development: algorithms (FOV, map generation, pathfinding), articles and a game database. _Wiki content (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Berlin Interpretation (RogueBasin)](https://www.roguebasin.com/index.php/Berlin_Interpretation) - 2008 community definition of 'roguelike' as high- and low-value factors (permadeath, procedural generation, turn-based, grid). _Wiki content (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Roguelike Celebration (talks archive)](https://www.roguelike.club/) - Yearly community conference on roguelikes and procedural generation; full talk recordings for every year since 2016. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Josh Ge: How to Make a Roguelike (Roguelike Celebration 2018)](https://www.youtube.com/watch?v=jviNpRGuCIU) - Talk by the Cogmind developer on the core architecture and design decisions of a roguelike, from map to content. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Grid Sage Games blog (Josh Ge, Cogmind)](https://www.gridsagegames.com/blog/) - Long-form dev blog on roguelike design: map generation, UI, item and enemy design, and balancing in a long-running commercial roguelike. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Rooms and Mazes (Bob Nystrom)](https://journal.stuffwithstuff.com/2014/12/21/rooms-and-mazes/) - Illustrated walkthrough of a dungeon generator: place rooms, flood-fill mazes, connect regions, remove dead ends. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Darren Grey: What Is A Rogue Like? (Roguelike Celebration 2020)](https://www.youtube.com/watch?v=C2sm-z7Ag4U) - Talk on what defines the genre and which elements matter for design. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Apple App Store Review Guidelines 3.1.1 (loot box odds)](https://developer.apple.com/app-store/review/guidelines/) - Apple's binding store rules, including in-app purchase rules and mandatory odds disclosure for randomised paid items. _Apple developer terms · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted. Compliance is required to ship on iOS._
- [Google Play Payments policy (loot box odds)](https://support.google.com/googleplay/android-developer/answer/9858738) - Google Play's payments policy, including the requirement to disclose odds for randomised virtual items bought with money. _Google Play developer policy · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted. Compliance is required to ship on Google Play._
- [CPC Network Key Principles on In-Game Virtual Currencies (EU, 2025)](https://commission.europa.eu/news-and-media/news/european-commission-hosts-stakeholders-talks-application-cpc-networks-key-principles-games-virtual-2025-06-03_en) - Position of EU consumer authorities on virtual currencies: transparent pricing, no hidden costs, withdrawal rights, protecting children. _EU publication (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted. Not legally binding, but shows how EU enforcers read consumer law._
- [Insert Coin: How the gaming industry exploits consumers using loot boxes (Norwegian Consumer Council, 2022)](https://storage02.forbrukerradet.no/media/2022/05/2022-05-31-insert-coin-publish.pdf) - Consumer-advocate report cataloguing manipulative loot box and premium-currency design, with a FIFA 22 case study and legal analysis. _Free PDF (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [PEGI: in-game purchases descriptor](https://pegi.info/page/pegi-age-ratings) - PEGI rating and content-descriptor reference, including the in-game purchases (and paid random items) descriptor. _Free to read · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [DarkPattern.games](https://www.darkpattern.games/) - Catalogue of named dark patterns in games (temporal, monetary, social, psychological), with game reviews tagged by pattern. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._

**Paid**

- [The Art of Game Design: A Book of Lenses, 3rd ed. (Jesse Schell)](https://www.routledge.com/The-Art-of-Game-Design-A-Book-of-Lenses-Third-Edition/Schell/p/book/9781138632059) - Design textbook organised as 100+ question 'lenses' for examining a game from experience, mechanics, story and business angles. _Commercial book (all rights reserved) · Paid book; ideas are free to apply in commercial games._
- [Game Design Workshop, 5th ed. (Tracy Fullerton)](https://www.routledge.com/Game-Design-Workshop-A-Playcentric-Approach-to-Creating-Innovative-Games/Fullerton/p/book/9781032607009) - Exercise-driven, playtest-centric design textbook covering formal/dramatic elements, prototyping and playtesting. _Commercial book (all rights reserved) · Paid book; ideas are free to apply in commercial games._
- [A Theory of Fun for Game Design (Raph Koster)](https://www.theoryoffun.com/) - Short illustrated book arguing that fun is the brain learning patterns; the book's site has excerpts and resources. _Commercial book (all rights reserved) · Paid book; ideas are free to apply in commercial games._
- [The Gamer's Brain, 2nd ed. (Celia Hodent)](https://www.routledge.com/The-Gamers-Brain-How-Neuroscience-and-UX-Can-Impact-Video-Game-Design/Hodent/p/book/9780367638184) - Book on perception, memory, attention, motivation and emotion as they apply to game UX, onboarding and engagement. _Commercial book (all rights reserved) · Paid book; ideas are free to apply in commercial games._

### Balancing and economy

Tuning numbers, curves, drop rates, economies, and matchmaking, and the tools for simulating them before players do.

**Free**

- [SimPy](https://gitlab.com/team-simpy/simpy) - Python discrete-event simulation framework usable for simulating game economies, queues, crafting timers and player flows. _MIT · MIT; simulation code is a dev tool, nothing shipped._
- [Mesa](https://github.com/projectmesa/mesa) - Python agent-based modelling framework for simulating populations of player agents (economies, markets, social systems) with batch runs and data collection. _Apache-2.0 · Apache-2.0; dev-time tool._
- [openskill.py](https://github.com/vivekjoshy/openskill.py) - Python implementation of Weng-Lin Bayesian rating (OpenSkill) for multiplayer matchmaking, a patent-free TrueSkill alternative. _MIT · MIT; may be embedded in commercial game servers._
- [openskill.js](https://github.com/philihp/openskill.js) - JavaScript/TypeScript Weng-Lin (OpenSkill) rating library for team and free-for-all matchmaking. _MIT · MIT; may be embedded in commercial game servers._
- [Game Balance Concepts (Ian Schreiber)](https://gamebalanceconcepts.wordpress.com/) - Free 10-week course on balance: transitive/intransitive mechanics, cost curves, probability, spreadsheets, economies, metagame. _CC BY 3.0 US · CC BY 3.0: text may be reused, even commercially, with attribution._
- [Machinations](https://machinations.io/) - Browser tool for modelling game economies and loops as node diagrams, then running Monte Carlo 'Play' simulations and forecasts; has an AI agent and MCP connector. _Proprietary SaaS (Machinations Terms of Service) · Free Community plan allows commercial use only if you or your organisation had under US$100,000 revenue/funding in the last 12 months, and all its diagrams are public (dedicated for any use). Above that, or for private diagrams: Starter from US$15/mo (annual)._
- [Value chains: creating and balancing faucet-and-drain economies (Daniel Cook)](https://lostgarden.com/2021/12/12/value-chains/) - Essay giving a concrete method for designing resource economies as chains from player motivation to sources and sinks. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Probability and Games: Damage Rolls (Red Blob Games)](https://www.redblobgames.com/articles/probability/damage-rolls.html) - Interactive article on shaping random distributions for damage and drops: summing dice, dropping rolls, criticals, custom curves. _Prose all rights reserved; Red Blob code MIT or Apache-2.0 · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted. Accompanying code is MIT/Apache._
- [AnyDice](https://anydice.com/) - Web dice-probability calculator with a small scripting language for computing outcome distributions (drops, crits, rerolls). _Free web tool (proprietary) · Calculator only; results are math, so there is no restriction on using them._
- [Flow in Games (Jenova Chen, MFA thesis)](https://www.jenovachen.com/flowingames/Flow_in_games_final.pdf) - Short thesis applying Csikszentmihalyi's flow to difficulty, with dynamic difficulty adjustment by player choice (flOw). _Free PDF (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Slay the Spire: Metrics Driven Design and Balance (GDC 2019)](https://www.youtube.com/watch?v=7rqfbvnO_H0) - Mega Crit on balancing hundreds of cards and relics with telemetry (pick and win rates) through Early Access. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._

**Paid**

- [Game Balance (Ian Schreiber & Brenda Romero, 2021)](https://www.routledge.com/Game-Balance/Schreiber-Romero/p/book/9781498799577) - 806-page textbook on balancing: numeric relationships, progression curves, economies, probability, spreadsheets and analytics. _Commercial book (all rights reserved) · Paid book; ideas are free to apply in commercial games._

### Combat, movement, and game feel

Hitboxes, frame data, hit-stop, coyote time, camera, and the other small systems that decide whether an action feels good.

**Free**

- [Celeste Player.cs (Maddy Thorson / Noel Berry)](https://github.com/NoelFB/Celeste) - Released source of Celeste's player controller showing coyote time (JumpGraceTime), variable jump height, dash and state machine constants. _MIT (code in repo only; not the game or its assets) · Code may be studied or reused commercially with MIT notice; the Celeste game and assets are excluded._
- [Juice it or lose it (Martin Jonasson & Petri Purho)](https://www.youtube.com/watch?v=Fy0aCDmgnxg) - 15-minute talk that adds tweening, particles, screen shake and sound to a plain Breakout clone, step by step. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [The art of screenshake (Jan Willem Nijman, Vlambeer)](https://www.youtube.com/watch?v=AJdEqssNZ-U) - Talk demonstrating about 30 small feedback tweaks (recoil, hit-stop, shake, impact frames) that turn a flat shooter into a punchy one. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Masahiro Sakurai on Creating Games (YouTube)](https://www.youtube.com/@sora_sakurai_en) - Hundreds of short videos by the Smash Bros. director on game design specifics: hit-stop, telegraphing, risk/reward, readability, menus. _Free to watch (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [The Fighting Game Glossary (Infil)](https://glossary.infil.net/) - Searchable glossary of fighting-game terms with clips: hitbox/hurtbox, startup/active/recovery frames, frame advantage, hitstop, cancels. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Enemy Attacks and Telegraphing (Mike Stout, Game Developer)](https://www.gamedeveloper.com/design/enemy-attacks-and-telegraphing) - Article by an Insomniac/Ratchet & Clank designer on enemies as questions to the player, attack tells, and avoidance windows. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Enemy design and enemy AI for melee combat systems (Bart Vossen, Game Developer)](https://www.gamedeveloper.com/design/enemy-design-and-enemy-ai-for-melee-combat-systems) - Part of a melee-combat series on enemy roles, tells, attack timing and how AI should coordinate attacks for fair, readable fights. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Anatomy of an Enemy Attack in Dark Souls 3 (Game Developer)](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3) - Frame-by-frame breakdown of anticipation, attack and recovery phases in Dark Souls 3 enemy attacks. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Embracing Push Forward Combat in DOOM (GDC 2018)](https://www.youtube.com/watch?v=2KQNpQD8Ayo) - id Software on DOOM (2016)'s combat pillars: glory kills, resource drops to push aggression, enemy roles and arena flow. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Evolving Combat in 'God of War' for a New Perspective (GDC 2019)](https://www.youtube.com/watch?v=hE5tWF-Ou2k) - Santa Monica Studio on rebuilding melee combat for an over-the-shoulder camera: hit reactions, enemy awareness, off-screen attack indicators. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Master of the Katana: Melee Combat in 'Ghost of Tsushima' (GDC 2021)](https://www.youtube.com/watch?v=1ih5BxnJu2I) - Sucker Punch on melee design and tech, including timing windows, enemy coordination and what human reaction times allow. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Math for Game Programmers: Building a Better Jump (Kyle Pittman, GDC 2016)](https://www.youtube.com/watch?v=hG9SzQxaCm8) - Derives jump gravity and velocity from designer inputs (height, distance), then covers variable-height jumps, fast fall and integration error. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Phantom Camera](https://github.com/ramokz/phantom-camera) - Godot 4 addon for Cinemachine-style 2D/3D cameras: follow modes, framing, priority switching and tweened transitions. _MIT · MIT; free for commercial use._

**Paid**

- [Game Feel (Steve Swink)](https://www.routledge.com/Game-Feel-A-Game-Designers-Guide-to-Virtual-Sensation/Swink/p/book/9780123743282) - Book defining game feel (real-time control, simulated space, polish) with metrics for analysing input response and movement. _Commercial book (all rights reserved) · Paid book; ideas are free to apply in commercial games._

### Level design

References and editors for laying out spaces, encounters, and pacing.

**Free**

- [The Level Design Book](https://book.leveldesignbook.com/) - Free online book on 3D level design process (blockout, layout, flow, metrics, lighting, scripting) with case studies. _Free to read · Apply its methods freely; the prose is CC BY-NC-SA, so do not republish or sell the text._
- [Ten Principles for Good Level Design (Dan Taylor, GDC 2013)](https://www.youtube.com/watch?v=iNEe3KhMvXM) - Ten principles for level design (fun to navigate, no reliance on words, tells what not where, constant teaching, surprise, empowerment...). _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._

## Systems

### Physics

Physics engines and the articles on using them well (fixed timesteps, character controllers, determinism).

**Free**

- [Godot Docs: 2D and 3D physics interpolation](https://docs.godotengine.org/en/stable/tutorials/physics/interpolation/index.html) - Official guide to fixed physics ticks plus render interpolation, explaining jitter and how to decouple simulation rate from frame rate. _CC BY 3.0 (docs); MIT (class reference) · Free to read; text reusable commercially with attribution to Juan Linietsky, Ariel Manzur and the Godot community._
- [Gaffer On Games: Fix Your Timestep! (Glenn Fiedler)](https://gafferongames.com/post/fix_your_timestep/) - Canonical article on fixed-timestep simulation with an accumulator and state interpolation; the site also covers integration basics and networked physics. _All rights reserved (free to read) · Reference reading only; the techniques are freely implementable, no code is licensed for copying._
- [Jolt Physics](https://github.com/jrouwe/JoltPhysics) - Multi-core C++ rigid-body physics engine used in Horizon Forbidden West and Godot 4.4+ default 3D physics. _MIT · MIT; no royalties._
- [Box2D (v3)](https://github.com/erincatto/box2d) - Industry-standard 2D rigid-body physics library in C, rewritten for v3 with SIMD and multithreading. _MIT · MIT; no royalties._
- [Rapier](https://github.com/dimforge/rapier) - 2D/3D physics engine in Rust with WASM/JS builds (rapier.js) and Bevy integration. _Apache-2.0 · Apache-2.0; no royalties._
- [Bullet Physics](https://github.com/bulletphysics/bullet3) - Mature C++ real-time collision detection and multi-physics library with PyBullet bindings. _zlib · zlib for the core (Extras and third-party libs carry their own licenses)._
- [NVIDIA PhysX](https://github.com/NVIDIA-Omniverse/PhysX) - NVIDIA's C++ physics SDK (PhysX 5, Flow, Blast) used inside Unity and older Unreal versions. _BSD-3-Clause · BSD-3-Clause; keep notices._
- [Chipmunk2D](https://github.com/slembcke/Chipmunk2D) - Fast portable 2D rigid-body physics library in C. _MIT · MIT; no royalties._
- [Matter.js](https://github.com/liabru/matter-js) - 2D rigid-body physics engine for the web in JavaScript. _MIT · MIT; no royalties._
- [Planck.js](https://github.com/piqnt/planck.js) - JavaScript/TypeScript rewrite of Box2D for web and Node. _MIT · MIT; no royalties._
- [Box2D blog (Erin Catto)](https://box2d.org/posts/) - Posts by Box2D's author on solvers, determinism, SIMD, continuous collision, ghost collisions and the Box3D announcement. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Godot docs: Using Jolt Physics](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html) - Godot manual page on the built-in Jolt 3D physics backend (since 4.4): how to enable it and how it differs from Godot Physics. _CC-BY-3.0 docs; engine MIT · Jolt ships inside MIT-licensed Godot; no separate extension needed._

**Paid**

- [Havok Physics for Unity](https://docs.unity3d.com/Packages/com.havok.physics@1.3/manual/licensing.html) - Havok's physics backend for Unity DOTS/Entities projects. _Proprietary (Microsoft/Havok) · Runtime use limited to Unity Pro, Enterprise and Industrial Collection subscribers; standalone Havok SDK is custom-licensed._
- [Havok SDK (Physics, Navigation, Cloth)](https://www.havok.com/pricing/) - Microsoft's commercial middleware for rigid-body physics, navigation and cloth, as a C++ SDK for custom engines and as Havok for Unreal plugins. _Proprietary commercial licence · Published price: USD 50,000 per Havok product for projects with budgets up to USD 20M, valid for development and release, no royalty; custom quote above USD 20M._

### Game AI and pathfinding

Behaviour trees, state machines, utility AI, GOAP, navigation meshes, and steering for non-player characters.

**Free**

- [BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP) - C++17 behaviour tree library with XML tree definitions, async actions, blackboard and logging, editable in the Groot2 GUI. _MIT · MIT; link freely in commercial builds._
- [Beehave](https://github.com/bitbrain/beehave) - Godot 4 addon for building behaviour trees from nodes, with a debugger view and blackboard. _MIT · MIT; ship in commercial Godot games with notice._
- [LimboAI](https://github.com/limbonaut/limboai) - Godot 4 C++ module/GDExtension combining behaviour trees and hierarchical state machines with a visual editor and debugger. _MIT · MIT; ship in commercial Godot games with notice._
- [py_trees](https://github.com/splintered-reality/py_trees) - Python behaviour tree library (from robotics) useful for prototyping and unit-testing AI logic outside the engine. _BSD-3-Clause · BSD; permissive._
- [GOAP (crashkonijn)](https://github.com/crashkonijn/GOAP) - Goal Oriented Action Planning framework for Unity with multithreaded planner and node-graph visual debugger. _Apache-2.0 · Apache-2.0; permissive._
- [Recast & Detour](https://github.com/recastnavigation/recastnavigation) - Industry-standard navmesh generation (Recast) and pathfinding/crowd steering (Detour) C++ library used by Unity, Godot and Unreal. _zlib · zlib; permissive, no attribution required in binaries._
- [NavMeshPlus](https://github.com/h8man/NavMeshPlus) - Unity package that adds 2D/tilemap NavMesh baking on top of Unity's built-in navigation components. _MIT · MIT._
- [Unity ML-Agents Toolkit](https://github.com/Unity-Technologies/ml-agents) - Trains game agents with reinforcement and imitation learning via a Python API connected to Unity scenes; also usable for automated playtesting. _Apache-2.0 · Apache-2.0._
- [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) - Standard Python API for reinforcement-learning environments; wrap a game loop as an env to train or evaluate playtesting bots. _MIT · MIT._
- [Unity Behavior package](https://docs.unity3d.com/Packages/com.unity.behavior@1.0/manual/index.html) - Unity's official graph-based behaviour tree authoring package (nodes, blackboard, debugging) for Unity 6. _Unity Terms of Service · Free package for Unity projects under the Unity ToS (Unity Personal free below Unity's revenue threshold)._
- [Craig Reynolds: Steering Behaviors For Autonomous Characters](https://www.red3d.com/cwr/steer/) - Classic paper and page on seek, flee, arrive, pursuit, wander, obstacle avoidance and flocking for game agents. _All rights reserved (free to read) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Game AI Pro (free chapters)](https://www.gameaipro.com/) - All chapters of the four Game AI Pro volumes as free PDFs, written by shipped-game AI programmers (BTs, utility AI, planners, navigation). _Authors retain copyright (free download) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted. Do not rehost the PDFs._
- [Red Blob Games (Amit Patel)](https://www.redblobgames.com/) - Interactive explanations of A*, hex grids, map generation, probability and other game algorithms. _Prose all rights reserved; code MIT or Apache-2.0 · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted. Accompanying code is MIT/Apache._

**Paid**

- [A* Pathfinding Project Pro](https://assetstore.unity.com/packages/tools/behavior-ai/a-pathfinding-project-pro-87744) - Unity pathfinding package: grid, navmesh and recast graphs, local avoidance (RVO) and ECS-based movement agents. _Standard Unity Asset Store EULA (Extension Asset) · Royalty-free use in your game under the Asset Store EULA; per-seat licence. The free version (4.2.17, Nov 2021) is stale, so use Pro._
- [NodeCanvas](https://assetstore.unity.com/packages/tools/visual-scripting/nodecanvas-14914) - Unity visual editor for behaviour trees, FSMs and dialogue trees with a blackboard system. _Standard Unity Asset Store EULA (Extension Asset) · Royalty-free use in your game under the Asset Store EULA; per-seat licence._

### Procedural generation

Noise, wave function collapse, dungeon and terrain generation, and the theory behind them.

**Free**

- [WaveFunctionCollapse](https://github.com/mxgmn/WaveFunctionCollapse) - Reference C# implementation of the WFC algorithm generating bitmaps/tilemaps locally similar to an input sample. _MIT · MIT._
- [MarkovJunior](https://github.com/mxgmn/MarkovJunior) - Probabilistic programming language of rewrite rules (with constraint propagation) for generating levels, mazes and structures in 2D/3D. _MIT · MIT._
- [DeBroglie](https://github.com/BorisTheBrave/DeBroglie) - C# WFC-style constraint-based tile generation library with paths, symmetry and backtracking, usable in Unity or standalone. _MIT · MIT._
- [Sylves](https://github.com/BorisTheBrave/sylves) - C# library for grid geometry (square, hex, triangle, irregular and 3D grids) with cell/neighbour/pathfinding utilities. _MIT · MIT._
- [FastNoiseLite](https://github.com/Auburn/FastNoiseLite) - Single-file noise library (OpenSimplex2, Perlin, cellular, value, domain warp) ported to C, C++, C#, Java, JS, Rust, GLSL, HLSL, GDScript and more. _MIT · MIT._
- [mapgen4 (Red Blob Games)](https://github.com/redblobgames/mapgen4) - Amitp's interactive polygon-map generator (elevation, rivers, rainfall, biomes) in JavaScript, companion to the Red Blob Games articles. _Apache-2.0 · Apache-2.0._
- [Procedural Content Generation in Games (Shaker, Togelius, Nelson)](https://www.pcgbook.com/) - Textbook on PCG (search-based, constructive dungeons, noise, grammars, ASP, mixed-initiative, evaluation) with free author-version PDFs. _Authors' versions free online; published by Springer · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._

### Networking and multiplayer

Transport libraries, high-level netcode, rollback, and dedicated game servers.

**Free**

- [Nakama](https://github.com/heroiclabs/nakama) - Open-source game server providing accounts, realtime multiplayer, matchmaking, leaderboards, chat, storage and server scripting (Go/TS/Lua). _Apache-2.0 · Self-host free under Apache-2.0; managed Heroic Cloud is a paid option._
- [Colyseus](https://github.com/colyseus/colyseus) - Authoritative Node.js multiplayer framework with room-based state sync and clients for Unity, Godot, Defold, JS, Haxe. _MIT · MIT; Colyseus Cloud hosting is optional and paid._
- [Mirror](https://github.com/MirrorNetworking/Mirror) - High-level networking library for Unity (UNET successor) with swappable transports. _MIT · MIT; no royalties._
- [FishNet](https://github.com/FirstGearGames/FishNet) - Feature-rich Unity networking solution with client-side prediction and lag compensation. _FishNet custom license (royalty-free) · Free and royalty-free for games; only competing networking products may not reuse it._
- [Netcode for GameObjects](https://github.com/Unity-Technologies/com.unity.netcode.gameobjects) - Unity's first-party high-level networking package for GameObject-based games. _Unity Companion License · Free for Unity-dependent projects under the Unity Companion License._
- [Photon (Fusion / Quantum / PUN)](https://doc.photonengine.com/photon/current/pricing) - Hosted relay/room multiplayer cloud with Unity-focused SDKs (Fusion, Quantum deterministic rollback, PUN). _Proprietary SaaS · Free 100 CCU plan is licensed for commercial launch but only for Fusion/Quantum (one app); the 20 CCU free plan is non-commercial; paid plans 500/1,000/2,000 CCU._
- [ENet](https://github.com/lsalzman/enet) - Thin reliable UDP networking library in C (used by Godot and LÖVE). _MIT · MIT; no royalties._
- [GameNetworkingSockets](https://github.com/ValveSoftware/GameNetworkingSockets) - Valve's open-source reliable/unreliable UDP messaging library (the standalone version of Steam networking) with encryption and P2P/ICE. _BSD-3-Clause · BSD-3-Clause; keep notices._
- [GGRS](https://github.com/gschup/ggrs) - Rust reimplementation of GGPO rollback netcode with a safe API (bevy_ggrs integration available). _MIT OR Apache-2.0 · Dual MIT/Apache-2.0; no royalties._
- [Steamworks.NET](https://github.com/rlabrecque/Steamworks.NET) - C# wrapper for the Steamworks SDK for Unity/.NET (networking, achievements, lobbies, workshop). _MIT · Wrapper is MIT; using Steamworks itself requires a Steamworks partner account and app._
- [Godot high-level multiplayer (docs)](https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html) - Official guide to Godot's built-in RPCs, MultiplayerSpawner/Synchronizer and ENet/WebSocket/WebRTC peers. _MIT (engine); docs CC-BY 3.0 · Part of Godot (MIT); no extra terms._
- [GodotSteam](https://codeberg.org/godotsteam/godotsteam) - Steamworks SDK bindings for Godot (module, GDExtension and C# variants) covering achievements, lobbies, P2P networking, leaderboards and a Steam MultiplayerPeer. _MIT (Steamworks SDK under Valve's own terms) · MIT bindings; shipping on Steam also needs you to accept the Steamworks SDK Access Agreement._
- [Deterministic Lockstep (Gaffer On Games)](https://gafferongames.com/post/deterministic_lockstep/) - Glenn Fiedler's article on sending only inputs and relying on a deterministic simulation, the basis of replay and desync testing. _Free article · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._
- [Determinism in League of Legends (Riot Games, 4-part series)](https://technology.riotgames.com/news/determinism-league-legends-introduction) - Riot engineering series on retrofitting determinism into LoL's server for exact replays: implementation, unified clock and fixing divergences. _Free article · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._
- [1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond) - Classic postmortem of Age of Empires' simultaneous-simulation lockstep model and how out-of-sync bugs were hunted. _Free article · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._

**Paid**

- [Edgegap](https://edgegap.com/resources/pricing) - Edge-orchestrated dedicated game server hosting and matchmaking with Unity/Unreal/Godot plugins. _Proprietary SaaS · Pay-as-you-go at USD 0.00115 per vCPU-minute after a free trial (1.5 vCPU, 1 app & 2 versions, usage caps, no card)._

### Backend, LiveOps, and analytics

Accounts, leaderboards, cloud saves, remote config, and player analytics.

**Free**

- [GameAnalytics](https://www.gameanalytics.com/pricing) - Game-specific analytics (funnels, cohorts, realtime, error reporting) with MIT-licensed SDKs for Unity, Unreal, Godot, Defold, and JavaScript. _Proprietary SaaS; SDKs MIT · Core tier is free at no cost for everyone; paid AnalyticsIQ tiers add data warehouse/export._
- [Unity Gaming Services](https://docs.unity.com/services/pricing-and-billing) - Unity's pay-as-you-go backend suite (Relay, Lobby, Cloud Save, Cloud Code, Remote Config, Analytics, Economy). _Proprietary SaaS · Free tier per service, then pay-as-you-go; exceeding a free limit without billing details blocks services._
- [Supabase (self-hosted)](https://github.com/supabase/supabase) - Open-source Postgres backend with auth, realtime, storage and edge functions, usable as a lightweight game backend. _Apache-2.0 · Self-hosting is Apache-2.0; the hosted cloud has free and paid plans (free projects pause after 1 week of inactivity)._
- [PostHog](https://github.com/PostHog/posthog) - Open-source product analytics (events, funnels, feature flags, session replay) that can serve as game telemetry. _MIT Expat (except ee/ directory) · Code outside ee/ is MIT; hosted cloud has a free tier and usage pricing._
- [Supabase (hosted cloud)](https://supabase.com/pricing) - Hosted Postgres backend with auth, storage, realtime, edge functions and auto-generated REST/GraphQL APIs. _Proprietary ToS (open-source stack under Apache-2.0) · ToS has no non-commercial limit on the Free plan, but Free projects pause after 1 week of inactivity (2 active projects max), so ship on Pro (from USD 25/month)._

**Paid**

- [PlayFab](https://learn.microsoft.com/en-us/gaming/playfab/) - Microsoft's game backend (accounts, economy, leaderboards, CloudScript, matchmaking, analytics). _Proprietary SaaS (Azure) · Free 'Evaluation Mode' is capped at 1,000 lifetime player accounts; production needs usage-based billing. Xbox-linked titles get foundational services free via Xbox Partner benefits._

## 2D art

### Pixel art and 2D tools

Sprite editors, painting and vector tools, and palettes. The tool's licence never limits the art you make with it unless noted.

**Free**

- [LibreSprite](https://github.com/LibreSprite/LibreSprite) - Free fork of the last GPL version of Aseprite: an animated sprite and pixel-art editor. _GPL-2.0 · GPL applies to the editor only; the art you create is yours to ship._
- [Pixelorama](https://github.com/Orama-Interactive/Pixelorama) - Open-source pixel-art and animation editor built with Godot, with layers, tilemaps, and sprite-sheet and GIF export. _MIT · MIT editor; you own your output._
- [Piskel](https://github.com/piskelapp/piskel) - Browser-based editor for animated sprites and pixel art, with sprite-sheet and GIF export. _Apache-2.0 · Apache-2.0 editor; you own your output._
- [Pixel Composer](https://github.com/Ttanasart-pt/Pixel-Composer) - Node-based procedural tool for generating and animating pixel art, VFX and textures. _MIT · MIT source (prebuilt binaries are also sold on Steam/itch); you own your output._
- [GrafX2](https://gitlab.com/GrafX2/grafX2) - Bitmap paint program inspired by Deluxe Paint, focused on indexed-palette pixel art. _GPL-2.0 · GPL applies to the editor only; your images are yours._
- [Krita](https://github.com/KDE/krita) - Professional open-source digital painting application with an animation timeline, brush engines and Python scripting. _GPL-3.0 · GPL applies to the app only; artwork made with it is yours._
- [GIMP](https://github.com/GNOME/gimp) - Open-source raster image editor with Script-Fu/Python plug-ins and batch mode. _GPL-3.0-or-later · GPL applies to the app only; your images are yours._
- [Inkscape](https://gitlab.com/inkscape/inkscape) - Open-source SVG vector editor, useful for UI, icons and vector sprites. _GPL-3.0-or-later (binaries) · GPL applies to the app only; your SVG/PNG output is yours._
- [Laigter](https://github.com/azagaya/laigter) - Generates normal, specular, parallax and occlusion maps from 2D sprites for dynamic 2D lighting. _GPL-3.0 · GPL tool; the maps it generates are yours._
- [Lospec Palette List](https://lospec.com/palette-list) - Searchable database of thousands of pixel-art colour palettes, downloadable as PNG, GPL, ASE or hex lists. _Palettes are colour lists (no licence stated); site terms impose no use restriction · Colour lists are facts, not copyrightable artwork. Lospec terms only forbid unlawful use. Crediting the palette author is customary._

**Paid**

- [Aseprite](https://github.com/aseprite/aseprite) - Animated sprite and pixel-art editor with layers/frames, tilemaps, sprite-sheet export, Lua scripting and a CLI. _Proprietary EULA (source-available) · Paid binary; art you make may be sold/used in any commercial product. EULA bars redistributing binaries; self-compiled source only for personal use._
- [Pyxel Edit](https://pyxel-labs.itch.io/pyxel-edit) - Pixel art editor built around tilesets: instanced tiles, tilemap export (XML/JSON/text), animation with onion skinning. _Proprietary (one-time purchase) · Paid licence; the terms restrict only redistribution of the app and key, not use of what you make. Output is yours._
- [Adobe Photoshop](https://www.adobe.com/products/photoshop.html) - Industry-standard raster editor, scriptable via UXP/ExtendScript, used for game textures, concept art and UI. _Proprietary subscription (Adobe General Terms) · Subscription; you retain all rights in content you create._

### 2D animation

Skeletal and frame-by-frame animation tools and their runtimes. Check the runtime licence, not only the editor licence, before you ship.

**Free**

- [Rive (editor + runtimes)](https://github.com/rive-app/rive-runtime) - Interactive vector animation tool with state machines and data binding; open-source runtimes play .riv files in web, mobile and game engines. _Runtimes MIT; editor under Rive Terms of Service · Free plan may ship (exports show a Rive splash screen); Cadet US$9/mo removes the splash; orgs > US$10M annual revenue must use Enterprise. Runtimes MIT._
- [Live2D Cubism (Editor + SDK)](https://github.com/Live2D/CubismNativeFramework) - 2D deformation-based character animation (Live2D models), with SDKs for Native, Web, Unity and Java. _Live2D Open Software License + Cubism SDK Release License · Cubism Editor FREE may be used commercially by individuals and small enterprises (< JPY 10M annual sales); larger entities need PRO. SDK: entities >= JPY 10M revenue must sign SDK Release License before publishing; individuals/small exempt (except Expandable Applications)._
- [OpenToonz](https://github.com/opentoonz/opentoonz) - Open-source 2D animation production suite (the Toonz/Studio Ghibli lineage) for frame-by-frame and cut-out animation. _BSD-3-Clause · BSD tool; your output is yours._
- [Synfig Studio](https://github.com/synfig/synfig) - Open-source 2D vector and cut-out animation software with bones and tweening. _GPL-3.0 · GPL tool; rendered animations are yours._
- [Godot docs: 2D skeletons, cut-out and sprite animation](https://docs.godotengine.org/en/stable/tutorials/animation/2d_skeletons.html) - Official Godot guides to Skeleton2D/Polygon2D rigging, cut-out animation and AnimatedSprite2D sprite-sheet animation. _CC BY 3.0 (docs); MIT (class reference) · Docs content is CC BY 3.0; reuse needs attribution to the Godot community._
- [Unity 2D Animation package](https://docs.unity3d.com/Packages/com.unity.2d.animation@18.0/manual/index.html) - Unity package for 2D skeletal animation: bone rigging, sprite skinning, sprite swap and IK. _Unity Companion License · Usable in projects made under a valid Unity licence (Unity Personal free below Unity's revenue threshold)._

**Paid**

- [Spine (editor + runtimes)](https://github.com/EsotericSoftware/spine-runtimes) - Commercial 2D skeletal animation editor, with official runtimes for Unity, Godot, Unreal, web, C/C++ and more. _Spine Editor License + Spine Runtimes License Agreement · Editor Essential/Professional only while you have < US$500k gross revenue/financing in last 12 months; above that Spine Enterprise. Runtimes shippable in commercial games; Education licence non-commercial._
- [Moho Pro](https://moho.lostmarble.com/) - 2D animation software with bone rigging, smart bones, physics and export options for game engines. _Proprietary (perpetual licence) · Paid perpetual licence for professional production; output is yours._
- [Toon Boom Harmony](https://www.toonboom.com/products/harmony) - Professional 2D animation suite (cut-out rigs, frame-by-frame, effects) used in TV and game cinematics. _Proprietary subscription · Subscription aimed at studios and freelancers; output is yours._

### Tilemaps, level editors, and sprite packing

Editors that output level data your engine imports, and atlas packers.

**Free**

- [Tiled](https://github.com/mapeditor/tiled) - General-purpose tile map editor (orthogonal, isometric, hex) with object layers, custom properties and a JavaScript extension API. _GPL-2.0 (editor); BSD-2-Clause (libtiled, tmxrasterizer) · Editor is GPL but your maps are yours. The loader library libtiled is BSD._
- [LDtk](https://github.com/deepnight/ldtk) - 2D level editor from the Dead Cells director, with auto-tiling rules, entities, and a documented JSON format. _MIT · MIT editor; level files are yours._
- [Godot docs: TileMaps and TileSets](https://docs.godotengine.org/en/stable/tutorials/2d/using_tilemaps.html) - Official guides to Godot TileSet setup (terrains, physics and navigation layers) and TileMapLayer painting. _CC BY 3.0 · CC BY 3.0 docs; attribute the Godot community if you reuse them._
- [Free Texture Packer (+ CLI)](https://github.com/odrick/free-tex-packer) - Sprite-sheet packer with trimming, rotation, multipack and exporters for Phaser, Pixi, Godot, cocos2d and custom mustache templates. _MIT · MIT tool; generated atlases are yours._
- [msdf-atlas-gen](https://github.com/Chlumsky/msdf-atlas-gen) - CLI that builds multi-channel signed-distance-field font and glyph atlases (plus JSON metrics) for crisp scalable game UI text. _MIT · MIT tool; generated atlases are yours. The font's own licence still applies._
- [Sprite Fusion](https://www.spritefusion.com/) - Free browser tilemap editor with exports for Unity, Godot, Defold, GameMaker and JSON, plus an MCP/API. _Proprietary (free web edition) · Explicitly free for commercial projects; optional paid desktop edition._

**Paid**

- [TexturePacker (CodeAndWeb)](https://www.codeandweb.com/texturepacker) - Sprite sheet packer with GUI and CLI, engine-specific exporters, and a CI/Docker licence. _Proprietary (perpetual single-user licence) · Indie licence at 50% off for up to 5 people and US$100,000 yearly revenue; Commercial licence above that._

### 2D assets, icons, and fonts

Sprites, tilesets, icons, UI kits, and fonts whose licence covers commercial games. Marketplaces whose items carry mixed licences (including non-commercial ones) are in DECLINED.md.

**Free**

- [Kenney assets (2D, UI packs, fonts)](https://kenney.nl/assets) - Large library of public-domain game assets: 2D sprites, tilesets, UI packs, icons, fonts and audio. _CC0 · Public domain (CC0), so no attribution is required._
- [game-icons.net](https://github.com/game-icons/icons) - 4,000+ SVG game icons (weapons, skills, items, status) that can be recoloured. _CC BY 3.0 (a few authors CC0) · Commercial OK with attribution: credit 'Icons made by {author}'._
- [Universal LPC Spritesheet Character Generator](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator) - Web generator that composes layered Liberated Pixel Cup character sprite sheets (walk/slash/cast etc.) and exports credits. _Per asset: CC0 / CC-BY / CC-BY-SA / OGA-BY / GPL · All licences allow commercial use, but you must credit the authors, and CC-BY-SA/GPL parts are share-alike. CC-BY/CC-BY-SA anti-DRM clauses are a risk on Steam/iOS; the README suggests CC0/OGA-BY only._
- [Google Fonts](https://github.com/google/fonts) - Repository of every font family served by Google Fonts, each with its licence file and metadata. _SIL OFL 1.1 (most), Apache-2.0, Ubuntu Font License · Fonts can be embedded and shipped in games. You may not sell a font on its own, and Reserved Font Names apply if you modify one._
- [Fontsource](https://github.com/fontsource/fontsource) - Open-source fonts (Google Fonts and others) packaged as versioned npm packages for self-hosting in web and HTML5 games. _MIT (tooling); fonts per package (mostly OFL/Apache) · Fonts are open licences that allow commercial use; check each package README._
- [Lucide](https://github.com/lucide-icons/lucide) - Consistent stroke-based SVG UI icon set (settings, menus, HUD glyphs) with npm/React/Svelte packages. _ISC · ISC: permissive, commercial use allowed, keep the notice._
- [Tabler Icons](https://github.com/tabler/tabler-icons) - 5,000+ MIT-licensed SVG interface icons, outline and filled. _MIT · MIT: commercial use allowed._
- [Phosphor Icons](https://github.com/phosphor-icons/core) - Flexible SVG icon family in six weights (thin to duotone) for interface design. _MIT · MIT: commercial use allowed._
- [CraftPix](https://craftpix.net/) - Large catalogue of 2D game asset packs (characters, tilesets, GUI, backgrounds, icons): freebies and paid/subscription packs. _CraftPix file licence (royalty-free) · Both freebies and premium packs may be used in unlimited free and commercial games without royalty; redistributing source files is forbidden._
- [0x72 DungeonTileset II](https://0x72.itch.io/dungeontileset-ii) - Popular 16x16 pixel-art dungeon tileset with animated characters, enemies and items. _CC0 1.0 (assets); MIT (code) · Public domain dedication: use commercially, no attribution required._
- [itch.io game assets](https://itch.io/game-assets/assets-cc0) - itch.io asset marketplace browsed through its asset-licence filter: CC0 or CC-BY packs only. _Mixed per pack; filter to CC0 / CC-BY 4.0 · Use the licence filter pages (/game-assets/assets-cc0, /assets-cc4-by) or the tag-cc0 tag, then confirm the Asset license field on each pack; skip packs marked personal use or with no licence._
- [OpenGameArt](https://opengameart.org/art-search-advanced) - Community library of 2D art, 3D models, music, and sound effects for games, with an advanced search that filters by licence. _Per item: CC0, CC-BY 3.0/4.0, OGA-BY 3.0/4.0, CC-BY-SA 3.0/4.0, GPL 2.0/3.0 · OGA does not offer NC licences. Use Advanced Search with License(s) = CC0, CC-BY or OGA-BY. Avoid CC-BY-SA and GPL unless you accept share-alike. Read each item's licence box and credit the authors. Per the OGA FAQ, CC-BY/BY-SA/GPL art may conflict with Apple App Store terms._
- [Screaming Brain Studios](https://screamingbrainstudios.itch.io) - Large catalogue of pre-rendered isometric tiles, textures, sprites and procedurally generated images. _CC0 · Creator states every asset is CC0._
- [Pixel Frog assets (Pixel Adventure, Tiny Swords)](https://pixelfrog-assets.itch.io) - Popular pixel-art platformer (Pixel Adventure) and top-down strategy (Tiny Swords) packs with animations. _CC0 (Pixel Adventure); custom royalty-free (Tiny Swords) · Pixel Adventure is CC0; Tiny Swords allows personal and commercial use but no redistribution of the files._
- [Ansimuz (Sunny Land, Gothicvania packs)](https://ansimuz.itch.io) - Pixel-art platformer, RPG and background packs (Sunny Land, Gothicvania, battle backgrounds), many with sample projects. _CC0 (Sunny Land and others); creator-granted commercial use on paid packs · Check each pack's 'Asset license' field; Sunny Land is CC0, paid collections state free for commercial projects._

### Game UI and UX

UI frameworks, kits, and reference galleries for menus and HUDs.

**Free**

- [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) - Community-sourced database of SDL2/SDL3 game controller mappings for hundreds of pads. _zlib · zlib; free for commercial use._
- [Godot docs: Controllers, gamepads, and joysticks](https://docs.godotengine.org/en/stable/tutorials/inputs/controllers_gamepads_joysticks.html) - Godot manual page on gamepad input, deadzones, vibration and the SDL3-based controller backend since 4.5. _CC-BY-3.0 docs; engine MIT · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._
- [Steamworks: Steam Input](https://partner.steamgames.com/doc/features/steam_controller) - Steamworks handbook for Steam Input: action manifests, action sets, glyphs and gamepad emulation best practices across controllers. _Steamworks documentation · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._

### VFX, particles, and shaders

Particle editors, shader libraries, and shader learning resources.

**Free**

- [Effekseer](https://github.com/effekseer/Effekseer) - Particle effect editor and runtime, with plugins for Unity, Unreal, Godot and others, and sprite-sheet rendering output. _MIT · MIT editor and runtime._
- [Godot docs: 2D particles and shaders](https://docs.godotengine.org/en/stable/tutorials/2d/particle_systems_2d.html) - Official Godot guides to GPUParticles2D/CPUParticles2D and the Godot shading language (canvas_item shaders). _CC BY 3.0 · CC BY 3.0 docs; attribute the Godot community if you reuse them._
- [GDQuest Godot Shaders](https://github.com/gdquest-demos/godot-shaders) - Collection of Godot 2D/3D shader demos (outline, dissolve, water and more) with tutorials. _MIT (shader code only) · Ship the shader code under MIT; the repo's demo art is CC BY-NC-SA, so do not ship those textures or models._
- [The Book of Shaders](https://thebookofshaders.com/) - Step-by-step guide to fragment shaders (shaping functions, noise, patterns). _All rights reserved (educational reading only) · Read it to learn only. The text and code may not be used in any product, so write your own shaders._
- [Godot Shaders (godotshaders.com)](https://godotshaders.com/) - Community library of Godot shaders and snippets, each labelled CC0, MIT, GPL v3 or 'Shadertoy port'. _Per shader: CC0 / MIT / GPL-3.0 / Shadertoy port (original licence) · No licence filter, but a reliable per-shader licence label. Use only CC0 or MIT shaders (GPL-3.0 makes your shader code GPL). Never use 'Shadertoy port' items (Shadertoy default is CC BY-NC-SA 3.0). Preview images and videos are not covered._
- [Kenney Particle Pack (GitHub mirror by Calinou)](https://github.com/Calinou/kenney-particle-pack) - Git mirror of Kenney's 80+ CC0 particle textures (smoke, fire, sparks, magic), fetchable without kenney.nl. _CC0-1.0 · CC0; credit optional._

## 3D art

### 3D modeling, sculpting, and texturing

Modeling, voxel, sculpting, texturing, and mesh-optimisation tools.

**Free**

- [Blender](https://www.blender.org) - Open-source 3D suite for modeling, sculpting, UV/texturing, rigging, animation and glTF/FBX export. _GPL-2.0-or-later (application); output owned by user · GPL covers only the application; artwork/output you create is yours to use commercially._
- [Blockbench](https://www.blockbench.net) - Low-poly/voxel-style box modeler with built-in texture painting and keyframe animation, exporting glTF, OBJ and Minecraft formats. _GPL-3.0 · Everything made with Blockbench is yours, including for commercial use; tool is GPL-3.0._
- [Goxel](https://github.com/guillaumechereau/goxel) - Open-source voxel editor with layers, procedural scripting and export to glTF, OBJ, PLY, MagicaVoxel .vox and more. _GPL-3.0 · GPL editor; exported voxel models are your own output. Free from source; paid builds on some app stores._
- [Material Maker](https://github.com/RodZill4/material-maker) - Node-based procedural PBR material and texture authoring tool built on Godot, with 3D model painting. _MIT · MIT: unrestricted commercial use of the tool and its output._
- [meshoptimizer / gltfpack](https://github.com/zeux/meshoptimizer) - Mesh optimization library (vertex cache, overdraw, simplification, quantization) plus the gltfpack CLI that optimizes and compresses glTF files. _MIT · MIT: link into your game or use the CLI freely, commercial included._
- [glTF Transform](https://github.com/donmccurdy/glTF-Transform) - JavaScript SDK and CLI for reading, editing and optimizing glTF (Draco/Meshopt compression, texture resize/KTX2, dedupe, prune). _MIT · MIT: commercial use permitted._
- [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) - Official validator that checks glTF/GLB files against the spec and reports errors and warnings. _Apache-2.0 · Apache-2.0: free for commercial use._
- [Assimp (Open Asset Import Library)](https://github.com/assimp/assimp) - C/C++ library that imports and exports 40+ 3D formats (FBX, OBJ, glTF, COLLADA...) into a common scene structure. _BSD-3-Clause · BSD: commercial use allowed with notice._
- [ufbx](https://github.com/ufbx/ufbx) - Single-file C library for loading FBX (and OBJ) files, used by Godot's FBX importer. _MIT or Public Domain (Unlicense), your choice · Dual MIT/public-domain: unrestricted commercial use._
- [TrenchBroom](https://github.com/TrenchBroom/TrenchBroom) - Brush-based level editor for Quake-format maps, usable for any engine via .map importers (e.g. func_godot). _GPL-3.0 · GPL editor; maps you create are your output and not covered by the GPL._
- [func_godot](https://github.com/func-godot/func_godot_plugin) - Godot plugin that imports TrenchBroom/Quake .map files as Godot scenes with meshes, collision and entities. _MIT · MIT: commercial use permitted._
- [Cyclops Level Builder](https://github.com/blackears/cyclopsLevelBuilder) - Godot editor plugin for blocking out levels with convex brush geometry directly inside the editor. _MIT · MIT: commercial use permitted._
- [ProBuilder](https://github.com/Unity-Technologies/com.unity.probuilder) - Unity package for in-editor 3D modeling and level greyboxing. _Unity Companion License · Free Unity package licensed for use in Unity-dependent projects, including commercial games._
- [Blender as a Python module (bpy on PyPI)](https://docs.blender.org/api/current/info_advanced_blender_as_bpy.html) - Pre-compiled Blender build importable as `import bpy` from any Python script, plus the full Blender Python API reference. _GPL-3.0 (tool) · GPL covers Blender itself, not the meshes, renders and glTFs you produce with it._

**Paid**

- [ArmorPaint](https://armorpaint.org) - Node-based 3D PBR texture painting app (Substance Painter alternative) with GPU baking. _zlib (source); prebuilt binaries paid ($19) · zlib source (any purpose incl. commercial); prebuilt binaries US$19 (Gumroad/itch/Polar) with free updates._
- [Adobe Substance 3D Painter / Designer (Texturing plan)](https://www.adobe.com/products/substance3d.html) - Industry-standard 3D texture painting (Painter) and procedural material authoring (Designer), sold in the Substance 3D Texturing subscription. _Proprietary subscription · Paid Adobe subscription (Texturing US$24.99/mo or US$249.88/yr prepaid, from Mar 2025) grants commercial use; education plans non-commercial._
- [ZBrush](https://www.maxon.net/en/zbrush) - Digital sculpting application for high-poly characters and props, used to bake normal maps for game meshes. _Proprietary subscription (Maxon) · Paid Maxon subscription is a standard commercial licence; only Educational/Classroom and Trial licences are restricted to non-commercial use._
- [Autodesk Maya Indie / 3ds Max Indie](https://www.autodesk.com/campaigns/me-indie/maya-indie) - Discounted indie licenses of Maya and 3ds Max for modeling, rigging and animation. _Proprietary subscription · Maya Indie / 3ds Max Indie allowed for commercial work when annual gross revenue from creative work < US$100k (country-specific thresholds), project value < US$100k._
- [Houdini Indie](https://www.sidefx.com/products/houdini-indie/) - Procedural 3D/VFX package for procedural modeling, terrain, destruction and tool generation (Houdini Engine for Unity/Unreal). _Proprietary (SideFX Indie license) · Houdini Indie: commercial use if annual gross revenue <= US$100K and < US$1M funding; individuals earning < US$100K/yr from the software also qualify; Indie subscription contains 3 licences._
- [Plasticity](https://www.plasticity.xyz) - NURBS/CAD-style hard-surface modeling tool aimed at artists, with mesh export for games. _Proprietary EULA · Both Indie (US$175) and Studio (US$299) one-time licences include commercial use._
- [Marmoset Toolbag](https://marmoset.co) - Real-time renderer, texture baker and texturing tool for game-asset baking and portfolio presentation. _Proprietary (Individual / Studio licenses) · Individual (hobbyist/freelancer) licence US$18.99/mo or US$399 perpetual; Studio commercial per-seat US$49.99/mo or US$1,299 perpetual; Academic is non-commercial._

### 3D models, materials, and HDRIs

Models, PBR materials, and environment maps with commercial-safe licences, and marketplaces with a single standard commercial licence.

**Free**

- [Quaternius](https://quaternius.com) - Free low-poly 3D model and animation packs (characters, nature, sci-fi, Universal Animation Library). _CC0 or Quaternius Asset License (QAL) per pack · Each kit is CC0 or QAL; both allow commercial use without attribution; QAL forbids direct reselling._
- [KayKit (Kay Lousberg)](https://kaylousberg.itch.io) - Stylized low-poly 3D asset packs (dungeon, city, medieval hex, characters, prototype bits) with free CC0 base versions and paid extras. _CC0 1.0 · Free versions are CC0: commercial use, no attribution; author asks not to resell unmodified copies._
- [Poly Haven](https://polyhaven.com) - CC0 library of high-quality HDRIs, PBR textures and 3D models with a public JSON API. _CC0 1.0 · All assets CC0, usable for any purpose including commercial; no attribution._
- [ambientCG](https://ambientcg.com) - CC0 library of PBR materials, HDRIs, decals and some 3D models, with a download API. _CC0 1.0 · CC0 1.0; commercial use, no attribution._
- [Poly Pizza](https://poly.pizza) - Searchable library of free low-poly models (incl. ex-Google Poly, Quaternius, Kenney) in glTF/FBX. _Per model: CC0 or CC-BY (3.0/4.0) · Per-model CC0 or CC-BY; both commercial-OK, CC-BY requires crediting the author._
- [Smithsonian Open Access 3D](https://3d.si.edu) - 3D scans of museum objects; items marked CC0 under Smithsonian Open Access. _CC0 (Open Access subset only) · Only items marked CC0 Open Access are free for commercial use without permission; other items are not covered._
- [Mixamo characters & animations](https://www.mixamo.com) - Adobe's free library of rigged humanoid characters and mocap animations plus a web auto-rigger. _Adobe Mixamo terms (royalty-free) · Royalty-free for personal, commercial and non-profit projects incl. games; raw character/animation files may not be redistributed (no asset packs, no free distribution of raw files)._
- [Mesh2Motion](https://github.com/scottpetrovic/mesh2motion-app) - Open-source web app that auto-rigs humanoid/animal meshes and applies a bundled CC0 animation library, exporting GLB. _MIT (code) + CC0 (models, rigs, animations) · MIT code and CC0 animation content: commercial use OK._
- [Sketchfab](https://sketchfab.com/search?features=downloadable&type=models) - Large community library of downloadable 3D models; each model carries one licence (Standard, CC0, CC BY, CC BY-SA, CC BY-ND, NC variants or Editorial). _Mixed per model: use only CC0, CC BY, CC BY-SA or (Free) Standard · Filter: Downloadable + licence = CC0 or CC Attribution (BY-SA only if you accept share-alike). Never use NC, ND or Editorial models. CC BY needs credit. The licence shown when you download is the one that applies._
- [Blendkit (formerly BlenderKit)](https://www.blenderkit.com) - Online library of 3D models, materials, HDRIs and brushes browsable and downloadable from inside Blender via an add-on, with a free library and a paid Full Plan. _Royalty Free (Blendkit) or CC0, per asset · Every asset is commercially usable; Royalty Free assets may be used without credit but not resold as assets (incl. in asset packs or marketplace levels), while a shipped game is fine. Full Plan subscription unlocks the whole database._

**Paid**

- [Fab (Epic Games)](https://www.fab.com) - Epic's unified marketplace (replacing UE Marketplace, Sketchfab Store, Quixel, ArtStation) for 3D models, materials, audio and code. _Fab Standard License (Personal/Professional price tiers) or CC BY 4.0 for free listings · Fab Standard License: commercial use in your projects, any engine; Personal and Professional tiers give the same rights; no credit required; free CC-BY listings need attribution._
- [Unity Asset Store](https://assetstore.unity.com) - Unity's marketplace for 2D and 3D art, animations, audio, tools, and templates sold under a standard EULA. _Unity Asset Store Standard EULA (per-asset exceptions possible) · Commercial use fine when embedded in a Licensed Product; per-seat for Extension assets; SDK assets not at runtime without permission; no user-generated-game platforms._
- [Synty Studios (Synty Store / SyntyPass)](https://syntystore.com/pages/licences-overview) - Large catalog of stylized low-poly 3D asset packs and animations, sold per pack or via SyntyPass subscription. _Synty One-Time Purchase / Subscription Licence & EULA · Royalty-free licence to incorporate assets into products under your control; source files may not be shared outside your team._
- [TurboSquid](https://www.turbosquid.com) - Large 3D model marketplace (Shutterstock) with a single royalty-free license for most items. _TurboSquid Royalty Free License · Royalty Free licence covers games when the 3D file is part of a larger creation and not in an open format; giving away model files is not allowed; 'Editorial Use' items cannot be used in games._
- [CGTrader](https://www.cgtrader.com) - 3D model marketplace with a default royalty-free license and subscription downloads. _CGTrader Royalty Free License (subscription: Royalty Free, No AI) · Default Royalty Free licence permits use in games if end users cannot access the product files; subscriptions get 'Royalty Free, No AI'; editorial items editorial-only; custom seller licences possible._

### 3D animation, rigging, and motion capture

Auto-rigging, keyframe and physics-assisted animation, video and suit motion capture, and mocap libraries.

**Free**

- [Rigify](https://docs.blender.org/manual/en/5.0/addons/rigging/rigify/index.html) - Blender's bundled modular auto-rigging system that generates game-ready humanoid and creature rigs from metarigs. _GPL (Blender add-on); rigs/output are user's · Same as Blender: rigs and output are yours; Rigify ships with Blender under GPL._
- [Rokoko Studio & Rokoko Vision](https://www.rokoko.com/pricing) - Free mocap recording/cleanup software plus AI video-to-motion (Vision) and text-to-motion, exporting FBX/BVH. _Proprietary (Rokoko Terms of Use) · Free Starter tier; Motion Library exports usable in commercial projects; Studio terms place no plan-based commercial restriction on User Content (Vision free = 30 s/mo)._
- [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu) - 2,500+ free motion capture clips (BVH/ASF-AMC/C3D conversions available) across many actions. _CMU custom terms · Free for all uses incl. commercial products; data may not be resold directly, even converted._
- [Truebones free mocap](https://truebones.gumroad.com) - Free (and paid) FBX/BVH mocap libraries including a 75-animal Zoo pack. _Truebones Terms of Service · Royalty-free for any purpose including commercial (games listed)._
- [Quaternius Universal Animation Library (UAL1 + UAL2)](https://quaternius.com/packs/universalanimationlibrary.html) - 250+ humanoid animations (locomotion, combat, parkour, emotes) on one universal rig, in FBX/GLB/Blend. _CC0 (as listed on pack page) · Pack pages list CC0; newer Quaternius releases use the QAL (commercial OK, no asset redistribution), not retroactive._

**Paid**

- [Auto-Rig Pro](https://superhivemarket.com/products/auto-rig-pro) - Paid Blender add-on for auto-rigging, retargeting and game-engine (Unity/Unreal/Godot) FBX/glTF export. _GPL code / royalty-free (Superhive listing) · One-time US$50 purchase; GPL code; exported rigs/animations are your output._
- [Cascadeur](https://cascadeur.com) - Physics-assisted keyframe animation tool with AI auto-posing and secondary motion. _Proprietary EULA · Free plan non-commercial; Indie allows commercial use up to US$100,000/yr gross revenue; Pro unrestricted._
- [DeepMotion (Animate 3D and SayMotion)](https://www.deepmotion.com/animate-3d) - Cloud AI motion capture from video and text-to-motion (SayMotion) with FBX/BVH/GLB export and API. _Proprietary (DeepMotion Terms of Use) · Freemium is personal use only; commercial licence from Starter (USD 15/mo, or 9/mo billed yearly) up; ship output only inside a compiled build, not as raw files._
- [Move One (Move AI)](https://move.ai) - Markerless motion-capture app and API (Move One) that turns phone or multi-camera video into FBX/BVH animation; Move Pro covers multi-camera studio systems. _Proprietary EULA (Move One App EULA) · Move AI owns Output but grants you a worldwide, royalty-free, sublicensable licence to it; you may not use it to build a competing product. Subscription tiers with usage allowance; public pricing page currently missing, so check the app._
- [Plask Motion](https://plask.ai) - Browser-based AI motion capture from video with an animation editor, FBX/BVH/GLB export, Plask Live links for Blender and Unreal, and a credit-based API. _Proprietary terms · Plask's FAQ says animations created by subscribers belong to them; list from Standard (USD 18/month annual) to be safe, as the Freemium tier (15 s/day) is not clearly covered._
- [ActorCore (Reallusion)](https://actorcore.reallusion.com) - Reallusion's store of mocap animations, rigged 3D people and AccuRIG auto-rigging, exportable to FBX/USD for Unity, Unreal and Blender. _Reallusion Content EULA (Standard License), updated 2026-11-01 · Standard License allows use in commercial games if the content is compiled/packaged so players can't extract it as standalone assets; no reselling of raw motions. Enterprise License for other uses. See the EULA's game-developer FAQ appendix._

### Characters and avatars

Character creators and base meshes. Several restrict export or engine use; the terms are spelled out per entry.

**Free**

- [MPFB (MakeHuman for Blender)](https://github.com/makehumancommunity/mpfb2) - Blender add-on (MakeHuman successor) for generating parametric human characters with rigs, clothes and expressions. _GPL-3.0 (code); CC0 (assets and output) · Assets are CC0 and the MakeHuman team claims nothing in the output: unrestricted commercial use._
- [VRoid Studio](https://vroid.com/en/studio) - Free anime-style character creator exporting VRM (glTF-based) humanoid models. _pixiv VRoid Studio Terms of Use · Models exported from VRoid Studio and its preset items may be sold/used commercially by individuals or corporations unless an item has special clauses._
- [MetaHuman](https://www.metahuman.com) - Epic's high-fidelity digital human creator (created in Unreal Engine) with rigs and facial animation. _Unreal Engine EULA (MetaHuman as Non-Engine Product) · Free under Unreal licence for < US$1M revenue (UE standard terms above); usable in any engine/DCC; no AI-training use._
- [Quaternius Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) - Game-ready base humanoid characters with hairstyles on the same rig as the Universal Animation Library, in FBX/OBJ/Blend/glTF. _CC0 (as listed on pack page) · Pack page lists CC0; Source tier is a paid Patreon extra._

**Paid**

- [Character Creator (Reallusion)](https://www.reallusion.com/character-creator/game-pipeline.html) - Commercial character creation tool exporting rigged, game-ready characters to Unity, Unreal, Blender. _Reallusion EULA / Content License (Standard License) · Standard License covers export to games but only one character per CC Component in commercial games; mass character output needs Extended License; iContent licence (30% price) is internal-workflow only._

### Terrain and environments

Terrain generators, heightmap tools, and engine terrain plugins.

**Free**

- [Terrain3D](https://github.com/TokisanGames/Terrain3D) - High-performance clipmap terrain system for Godot 4 (GDExtension) with sculpting, texturing, holes and foliage instancing. _MIT · MIT: commercial use permitted._
- [HTerrain (Godot heightmap plugin)](https://github.com/Zylann/godot_heightmap_plugin) - Heightmap terrain plugin for Godot with sculpting, splat texturing, detail grass and generator. _MIT · MIT: commercial use permitted._

**Paid**

- [World Machine](https://www.world-machine.com) - Node-based procedural terrain generator exporting heightmaps and splat maps. _Proprietary · Free Basic edition non-commercial; buy Indie/Professional to sell or profit from output._
- [Gaea (QuadSpinner)](https://quadspinner.com) - Node-based terrain design tool with erosion simulation and heightmap/mask export. _Proprietary EULA · Community Edition non-commercial; Indie for revenue/capital <= US$100k; Professional <= US$1M; Enterprise above; selling Gaea-made assets capped at US$50k/yr without custom licence._

## Generative AI

### Image and sprite generation

Hosted image and sprite generators. Commercial rights often depend on the plan; the minimum plan is named per entry. Steam requires you to disclose AI-generated content (see Distribution).

**Free**

- [Leonardo.ai](https://leonardo.ai) - Hosted image and video generator with game-asset models, fine-tuning, a canvas editor and a REST API. _Proprietary ToS · Free plan outputs may be used commercially, but they are public and Leonardo owns them. Paid plans make outputs private and give you full ownership; use paid for assets you need to own._
- [Ludo.ai](https://ludo.ai) - Game-ideation platform: market research, concept generation, plus sprite, sprite-sheet, 3D, audio and video asset generation. _Proprietary ToS (Jet Play ToS & EULA) · Ludo's FAQ and comparison page say you own your generated assets and may use them commercially on every plan, including the free trial. On the free plan, sprite-sheet downloads are watermarked._
- [OpenAI Terms of Use / Services Agreement: output ownership](https://openai.com/policies/terms-of-use/) - OpenAI's consumer Terms (ChatGPT/Codex plans) and API Services Agreement both assign ownership of Output to the user. _Terms of service · Output is assigned to you, subject to usage policies and the caveat that similar output may be generated for others._

**Paid**

- [Midjourney](https://www.midjourney.com) - Hosted text-to-image and image-to-video generator, used for concept art, key art and texture or sprite references. _Proprietary ToS · No free tier. Paid subscribers own their outputs. A company (or its employee) with more than USD 1M gross annual revenue must be on the Pro or Mega plan._
- [PixelLab](https://www.pixellab.ai) - Pixel-art generator for characters, directional sprites, animations, tilesets and map objects, with an API and a hosted MCP server. _Proprietary ToS · The ToS says creators own the copyright in their outputs and may use them commercially. You may not use outputs to train models. Sources disagree on which paid tier includes the commercial licence, so check the pricing page._
- [Layer.ai](https://www.layer.ai) - Game-art generation workspace with style training, sprite and UI asset workflows, and team tooling. It also powers Unity's Sprite generators. _Proprietary ToS · Outputs belong to the customer for personal and commercial use, including shipping them in a game. Exceptions: near-duplicate outputs, and you may not train competing models. The terms of the model you pick also apply._
- [Recraft](https://www.recraft.ai) - Image and vector (SVG) generator with style controls, suited to icons, UI art and illustrations, with an API. _Proprietary ToS · Free-plan images are public, owned by Recraft and may not be used commercially. Images made on any paid plan are yours to own and use commercially. Outputs may not be used to train AI models._
- [OpenAI Image API (gpt-image)](https://platform.openai.com/docs/guides/images) - Paid image generation and editing API (gpt-image models) that supports transparent backgrounds and inpainting. _OpenAI Services Agreement (effective 2026-01-01) · OpenAI assigns to you whatever rights it has in the outputs. API use is governed by the Business Terms; there are no tier restrictions beyond usage policies._
- [Google Gemini / Imagen image API](https://ai.google.dev/gemini-api/docs/image-generation) - Google's image generation and editing through the Gemini API (Gemini image models and Imagen). _Gemini API Additional Terms · Google claims no ownership of generated content but may generate similar content for others. On the paid tier your data is not used to improve Google's models; the free tier has different data terms._
- [Adobe Firefly](https://firefly.adobe.com) - Adobe's image, vector and video generation models, trained on licensed and public-domain content and available in Photoshop, Illustrator and an API. _Adobe Generative AI terms · Outputs from non-beta features may be used commercially. Beta features may be marked personal-use only. Free-plan commercial rights are not stated clearly, so use a paid plan._
- [Rosebud AI](https://rosebud.ai) - Browser-based AI game maker that generates playable web games (code plus assets) from prompts. _Proprietary ToS · Commercial rights start at 10x Dev (USD 30/mo); Free and Indie Dev (USD 15) do not include them; code download/Windows export from Pro (USD 50)._
- [Retro Diffusion](https://www.retrodiffusion.ai) - Pixel-art generation service (sprites, animations, tilesets, low-poly 3D) on a true pixel grid, with a hosted MCP server and REST API. _Proprietary ToS · FAQ: you own outputs and may use them commercially. Pay-as-you-go from about USD 0.05/image; new accounts get USD 0.50 free credit._

### 3D model and texture generation

Text- and image-to-3D services and texture generators, with the plan that grants commercial rights.

**Free**

- [Meshy](https://www.meshy.ai) - Text-to-3D, image-to-3D, texturing, remeshing and auto-rigging service with a REST API and an MCP server. _Free: CC BY 4.0 / Paid: user-owned · Free-plan models are CC BY 4.0, so commercial use is allowed with attribution (credit 'Model created with Meshy – CC BY 4.0'). Paid plans give you ownership with no attribution. Free downloads are limited (Meshy 6 Lite only)._
- [StableGen](https://github.com/sakalond/StableGen) - Blender add-on that textures 3D scenes with diffusion models (and TRELLIS.2 meshes) through a ComfyUI backend. _GPL-3.0 · The add-on is GPL-3.0 and its outputs are not GPL. Some model choices are non-commercial: Qwen Image 2.1 and Bria FIBO 2.0. Use SDXL or Qwen Image Edit instead._

**Paid**

- [Tripo AI](https://www.tripo3d.ai) - Text- and image-to-3D generator with texturing, rigging and stylisation, plus an API and DCC plugins. _Proprietary ToS · The pricing page marks the Free plan 'Public Models · Non-Commercial Use' (Tripo's own blog contradicts this). Commercial use and private models start at Pro._
- [Kaedim](https://www.kaedim3d.com) - Production-oriented image-to-3D service where artists refine the generated models, exporting OBJ, FBX, GLB and USD. _Proprietary ToS · Generated models are the user's IP while on a paid subscription (ToS section 3.2)._
- [Sloyd](https://www.sloyd.ai) - Parametric and AI 3D model generator producing game-ready, low-poly, UV-mapped props, with an API and SDK. _Proprietary ToS · Commercial use needs a paid plan (Plus or Pro); on Free, commercial-license benefits do not apply. ToS grants a perpetual, worldwide right to use models in your creations; commercial 3D printing needs a custom licence._
- [Polycam AI Texture Generator](https://poly.cam/material-generator) - Text-to-PBR seamless texture generator that exports albedo, normal, roughness and other maps. _Polycam terms (royalty-free) · Free plan can only preview AI textures; downloads need Basic (USD 12.50/mo, annual) or higher. Textures are described as royalty-free commercial with no attribution._
- [Adobe Substance 3D Sampler (Text to Texture)](https://www.adobe.com/products/substance3d/apps/sampler.html) - Material authoring app whose Firefly-powered Text to Texture creates tileable material sources from prompts. _Adobe EULA + Generative AI terms · Paid Substance subscription. Firefly outputs may be used commercially unless a feature is a beta marked personal-use only._
- [Hyper3D Rodin](https://hyper3d.ai) - Image/text-to-3D generator (Rodin Gen-2.5) with PBR textures, smart low-poly, quad remesh, DCC plugins (Blender, Unity, Unreal, Godot) and an API. _Proprietary ToS · ToS says Rodin output use is not limited; pricing gives 'Unlimited export and any use' from Creator (USD 30/month); the API needs Business (USD 120/month). Free tier is preview/legacy-export only. ChatAvatar output is separate (CC non-commercial unless licensed)._
- [Spline AI 3D Generation](https://spline.design/ai-generate) - Image/text-to-3D inside Spline that lets you pick a backend model (Hunyuan3D, Trellis 2, Meshy) and download a textured PBR GLB. _Proprietary ToS (updated 2026-09-29) · ToS: you retain ownership of User Content; AI generation needs a paid plan (Hobby USD 12/seat/month). Prefer the Meshy or Trellis 2 backend: the default Hunyuan3D model licence excludes the EU, UK and South Korea._

### Open models to self-host

Image, 3D, and speech models whose weights you may use commercially. Revenue caps and acceptable-use policies are noted; models with non-commercial or territorial restrictions are in DECLINED.md.

**Free**

- [Stable Diffusion 1.5](https://github.com/CompVis/stable-diffusion) - Open-weight text-to-image model (512px) with the largest ecosystem of LoRAs and ControlNets. _CreativeML Open RAIL-M · Commercial use of the model and outputs is allowed, subject to the licence's use-based restrictions, which you must pass on to anyone you redistribute the weights to. Fine-tunes may carry their own licences._
- [Stable Diffusion XL 1.0](https://github.com/Stability-AI/generative-models) - Open-weight 1024px text-to-image model (base plus refiner), widely fine-tuned for game art and pixel art. _CreativeML Open RAIL++-M (weights), MIT (code) · Commercial use allowed, subject to the RAIL use restrictions. Stability claims no rights in outputs._
- [Stable Diffusion 3.5 (Large / Medium)](https://github.com/Stability-AI/sd3.5) - Stability's MMDiT text-to-image models, with better prompt following and typography than SDXL. _Stability AI Community License · Free for commercial use if you (with affiliates) make no more than USD 1M a year in total revenue; registration is required. Above that you need an Enterprise licence. You own the outputs._
- [FLUX.1 [schnell]](https://github.com/black-forest-labs/flux) - Fast (1-4 step) 12B open-weight text-to-image model from Black Forest Labs. _Apache-2.0 · Apache-2.0 weights, so commercial use is unrestricted. Only schnell is Apache; FLUX.1 [dev], Kontext [dev] and Krea [dev] are non-commercial._
- [Qwen-Image / Qwen-Image-Edit](https://github.com/QwenLM/Qwen-Image) - 20B MMDiT image generation and editing model that is strong at text rendering. _Apache-2.0 · The Apache-2.0 weights allow commercial use. Warning: newer Qwen Image 2.1 / 2.1 Turbo are under the non-commercial Qwen Research License, so check each checkpoint._
- [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) - Microsoft's 4B image-to-3D model that outputs PBR-textured meshes. _MIT (code and weights) · MIT for code and weights. Caveats: the DINOv3 image encoder is under Meta's own licence (allows commercial use, with conditions), and the repo's optional nvdiffrast/nvdiffrec texture path is NVIDIA non-commercial. ComfyUI's native TRELLIS.2 nodes avoid nvdiffrast._
- [TRELLIS](https://github.com/microsoft/TRELLIS) - Microsoft's earlier structured-latent text/image-to-3D model that outputs meshes, Gaussians or radiance fields. _MIT · Models and most code are MIT. Optional submodules (diffoctreerast, the modified FlexiCubes, and nvdiffrast used for GLB baking) have their own licences; nvdiffrast is NVIDIA non-commercial._
- [TripoSR](https://github.com/VAST-AI-Research/TripoSR) - Fast feed-forward single-image-to-3D reconstruction model from Tripo and Stability AI. _MIT (code and weights) · MIT covers the source code and the pretrained model._
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) - Node-graph runtime for diffusion, 3D and audio models, with a headless HTTP/WebSocket API for running workflows. _GPL-3.0 · GPL covers the tool only. Images and meshes you generate are not GPL, but the licence of each model you load still applies._
- [Llama 3.1 (text models)](https://www.llama.com/llama3_1/license/) - Meta's open-weight text LLMs (8B/70B/405B), commonly quantised to GGUF for in-game NPC dialogue. _Llama 3.1 Community License · Commercial use is allowed. You must show 'Built with Llama' and follow the AUP. Products with more than 700M monthly active users (as of the release date) need a separate licence from Meta. Llama 3.2 vision and Llama 4 multimodal models exclude EU-based licensees, so they are excluded here._
- [Qwen3 (open-weight LLMs)](https://github.com/QwenLM/Qwen3) - Alibaba's Apache-2.0 LLM family (0.6B-235B), with small sizes suited to on-device NPCs. _Apache-2.0 · Apache-2.0 open weights, so commercial use is unrestricted._
- [Gemma 4](https://ai.google.dev/gemma) - Google's open-weight LLM family, the first Gemma release under Apache-2.0. _Apache-2.0 · Apache-2.0 weights, so commercial use is unrestricted. Gemma 3 and earlier use Google's custom Gemma Terms with a prohibited-use policy._

### Voice, sound effect, and music generation

Text-to-speech, voice design, SFX, and music generators, with the plan that grants commercial rights.

**Free**

- [Stable Audio (stableaudio.com)](https://stableaudio.com) - Stability's hosted text-to-music and SFX generator. _Proprietary ToS · Every plan, including Free, now includes a commercial license; companies over USD 1M/yr revenue should contact Stability for an Enterprise licence._
- [Stable Audio Open (via stable-audio-tools)](https://github.com/Stability-AI/stable-audio-tools) - Self-hostable text-to-audio model for SFX, ambiences and short loops, plus Stability's training and inference toolkit. _Stability AI Community License (weights), MIT (code) · Free commercial use if you make no more than USD 1M a year in revenue (registration required); above that you need an Enterprise licence._
- [Kokoro TTS](https://github.com/hexgrad/kokoro) - 82M-parameter open-weight TTS model that is fast enough for CPU and on-device voice lines. _Apache-2.0 (code and weights) · Apache-licensed weights, so commercial use is allowed._
- [Piper (piper1-gpl)](https://github.com/OHF-Voice/piper1-gpl) - Fast local neural TTS engine (ONNX voices); the maintained successor of rhasspy/piper. _GPL-3.0 (engine); per-voice licences · The engine is GPL-3.0, so linking it into a closed game triggers copyleft; running it as a separate process or tool does not. Voices have their own licences: use only those on the project's COMMERCIAL_USE list and ship their MODEL_CARD._

**Paid**

- [ElevenLabs](https://elevenlabs.io) - TTS, voice design and cloning, sound-effect generation, music and dubbing APIs. _Proprietary ToS + Service-Specific Terms · The free plan is non-commercial and requires attribution. Content made on any paid plan (Starter and up) may be used commercially indefinitely. Sound Effects and Music have extra service-specific terms; Music on the free plan is personal use only._
- [Suno](https://suno.com) - Text-to-song music generator (vocals or instrumental). _Proprietary ToS (effective 2026-09-03) · Free-plan songs are owned by Suno and non-commercial, and later upgrading does not license them. Songs made on Pro or Premier carry commercial rights. Since September 2026, downloads are capped at 20/month on Pro and 60/month on Premier._
- [Mubert Render](https://mubert.com/render) - Generative royalty-free music tracks by mood, genre and duration, with an API. _Mubert Render Subscription License · Free/Ambassador is non-commercial with attribution; Creator and Pro do not cover games; Ultra is the minimum tier for music embedded in games._
- [SOUNDRAW](https://soundraw.io) - Customisable royalty-free AI music generator, with an API. _SOUNDRAW License · Creator plan (USD 16.99/mo, 11.04 annual) and up include commercial use for background music in games._
- [Beatoven.ai](https://www.beatoven.ai) - AI background-music and sound-effect generator (Maestro model, Fairly Trained certified) with per-track purchase or subscription and an API. _Proprietary ToS · Royalty-free perpetual sync licence for downloaded tracks that names games; credit Beatoven 'wherever practicable'; no standalone distribution on Spotify etc. Downloads are paid (per track or subscription)._
- [AIVA](https://www.aiva.ai) - AI music composition assistant with 250+ styles, custom style models, MIDI/audio influences and editing, exporting MIDI, MP3 and WAV. _Proprietary ToS · Only Pro (EUR 33/month annual) transfers copyright to you with full monetization; Free is non-commercial with credit, Standard is limited to YouTube/Twitch/TikTok/Instagram monetization._

### Motion generation

Text- or video-to-motion services producing animation clips for rigs.

**Paid**

- [Uthana](https://uthana.com) - Text- and video-to-motion generation and retargeting for humanoid characters, with an API. _Proprietary ToS · Paid usage includes commercial use of outputs. Free-tier commercial rights are not granted._

### In-game LLMs and conversational NPCs

Runtimes for running language models inside a game, and hosted NPC platforms. The model's licence applies on top of the runtime's.

**Free**

- [llama.cpp](https://github.com/ggml-org/llama.cpp) - C/C++ LLM inference engine (GGUF) for CPU, GPU and mobile; the base most in-game local-LLM plugins build on. _MIT · MIT. The licence of the model you run applies separately._
- [Ollama](https://github.com/ollama/ollama) - Local LLM runner with a model registry and an HTTP API, convenient for development and tools. _MIT · MIT. Model licences apply separately._
- [LLM for Unity (LLMUnity)](https://github.com/undreamai/LLMUnity) - Unity package that runs local LLMs (llama.cpp) and RAG inside Unity games on desktop, mobile and VR. _Apache-2.0 · Apache-2.0, free for commercial use. Check the licence of each model you bundle._
- [NobodyWho](https://github.com/nobodywho-ooo/nobodywho) - Godot (and Unity) plugin for running local LLMs in-game, with tool calling and structured output. _EUPL-1.2 · EUPL-1.2. The README states you may use it in proprietary and commercial games. The optional espeak-ng TTS dependency is GPL-3.0._

**Paid**

- [Inworld (Runtime, TTS, Realtime API)](https://inworld.ai) - Former NPC character-engine vendor, now selling voice and runtime infrastructure: TTS, STT, a realtime API and an LLM orchestration runtime, with Unreal and Unity access. _Proprietary ToS · Usage-based billing. Inworld's pricing says its On-Demand tier includes a commercial licence (plus some free TTS minutes). You may not use outputs to train competing AI._

## Audio

### Audio tools and middleware

Editors, DAWs, retro SFX synthesizers, trackers, middleware, and audio libraries.

**Free**

- [Audacity](https://github.com/audacity/audacity) - Cross-platform multitrack audio editor and recorder for trimming, cleaning and batch-processing game audio. _GPL-3.0 (parts GPL-2.0+) · GPL covers the editor, not audio you export; exported files are yours to ship._
- [LMMS](https://github.com/LMMS/lmms) - Free pattern/piano-roll DAW with built-in synths and VST support for composing game music. _GPL-2.0 · GPL tool; rendered music is the author's own work and can ship commercially._
- [Ardour](https://github.com/Ardour/ardour) - Professional open-source DAW for recording, editing and mixing music, VO and SFX. _GPL-2.0 · GPL tool; output audio unencumbered. Source is free; official prebuilt binaries are pay-what-you-want._
- [jsfxr](https://github.com/chr15m/jsfxr) - JavaScript port of sfxr that generates retro game sound effects in the browser or from Node. _Unlicense (public domain) · Public-domain code; generated sounds carry no licence restrictions._
- [rFXGen](https://github.com/raysan5/rfxgen) - Simple sfxr-style sound effect generator by the raylib author, with GUI and command-line modes. _Zlib · Zlib licence; generated WAVs are yours._
- [Furnace](https://github.com/tildearrow/furnace) - Multi-system chiptune tracker emulating dozens of retro sound chips, exporting WAV/VGM. _GPL-2.0-or-later (ASIO builds GPL-3.0) · GPL covers the tracker; exported songs are the composer's own._
- [MilkyTracker](https://github.com/milkytracker/MilkyTracker) - FastTracker II-style module tracker for composing XM/MOD music. _GPL-3.0 (MilkyPlay player library BSD-3) · GPL tool; MilkyPlay replayer is New-BSD so it can be embedded in a game to play modules._
- [BeepBox](https://github.com/johnnesky/beepbox) - Browser-based chiptune sketching tool that exports WAV/MP3/MIDI, with an embeddable synth. _MIT · Songs belong to their authors; MIT code can be embedded._
- [FMOD Studio](https://www.fmod.com/licensing) - Adaptive audio middleware (authoring tool + runtime) with Unity, Unreal and Godot integrations. _Proprietary FMOD EULA · Free Indie licence: dev budget < US$600k and developer revenue/funding < US$200k/yr; attribution required; Indie US$2,000/title if revenue higher; Basic/Premium above._
- [Wwise](https://www.audiokinetic.com/en/wwise/pricing/) - Audiokinetic's interactive audio middleware with authoring app, runtime SDK and engine integrations. _Proprietary Audiokinetic licence · Free Indie plan, unlimited sounds, royalty-free, for production budgets < US$250K; Pro US$250K-2M from US$8,000._
- [Godot audio documentation](https://github.com/godotengine/godot-docs/tree/master/tutorials/audio) - Official Godot docs on audio buses, effects, streams, sync and text-to-speech. _CC-BY-3.0 (docs); engine MIT · Engine is MIT; docs are a reference._
- [MetaSounds (Unreal Engine)](https://dev.epicgames.com/documentation/unreal-engine/metasounds-in-unreal-engine) - Unreal's node-based procedural audio DSP graph system, with a Builder API for authoring from Blueprint/code. _Unreal Engine EULA · Part of Unreal Engine: free, 5% royalty above US$1M gross per product under the UE EULA._
- [Steam Audio](https://github.com/ValveSoftware/steam-audio) - Valve's spatial audio SDK (HRTF, occlusion, reflections, pathing) with Unity, Unreal, FMOD and Wwise plugins. _Apache-2.0 · Apache-2.0; free for commercial use._
- [miniaudio](https://github.com/mackron/miniaudio) - Single-file C audio playback/capture library with decoding, mixing and a high-level engine. _Unlicense OR MIT-0 · Public domain or MIT No Attribution, your choice; no attribution needed._
- [OpenAL Soft](https://github.com/kcat/openal-soft) - Software implementation of the OpenAL 3D audio API with HRTF support. _LGPL-2.0 (library) · LGPL: commercial use OK if dynamically linked (or relinkable) and LGPL notices shipped; static linking has obligations._
- [FFmpeg loudnorm / ebur128 filters](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) - FFmpeg audio filters that measure (ebur128) and normalise (loudnorm, single- or two-pass) loudness to EBU R128 targets with true-peak limiting. _LGPL-2.1+ (GPL with optional parts) · Free software tool; LGPL/GPL obligations apply only if you ship or link FFmpeg itself, not to processed audio._
- [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) - Python implementation of ITU-R BS.1770-4 integrated loudness measurement and loudness normalisation for numpy audio arrays. _MIT · MIT; use freely in commercial pipelines._
- [EBU R 128 (loudness normalisation recommendation)](https://tech.ebu.ch/docs/r/r128.pdf) - European Broadcasting Union recommendation defining -23 LUFS programme loudness, loudness range and maximum true-peak level. _Free public standard · Free to read and apply; a measurement standard, no licence needed to follow it._
- [ITU-R BS.1770-5 (loudness and true-peak algorithms)](https://www.itu.int/rec/R-REC-BS.1770) - ITU recommendation specifying the K-weighted loudness (LKFS/LUFS) and true-peak measurement algorithms used by R128, pyloudnorm and ffmpeg. _Free public standard · Free ITU-R publication; applying the algorithm needs no licence._
- [FMOD GDExtension for Godot (utopia-rise)](https://github.com/utopia-rise/fmod-gdextension) - Godot 4 GDExtension integrating the FMOD Studio API: banks, events, parameters and 3D emitters for adaptive music and SFX. _MIT (integration); FMOD EULA · Integration is MIT; FMOD itself is free for indies under its budget threshold (see FMOD Studio entry)._
- [Wwise Godot Integration](https://github.com/alessandrofama/wwise-godot-integration) - Godot 4 integration of Audiokinetic Wwise: events, RTPCs, states, switches and spatial audio nodes. _MIT (integration); Wwise licence · Integration is MIT (part copyright Audiokinetic); Wwise itself has free indie budget tiers (see Wwise entry)._

**Paid**

- [REAPER](https://www.reaper.fm/) - Lightweight, highly scriptable commercial DAW widely used by game audio teams. _Proprietary (Cockos licence) · US$60 discounted licence for commercial users with < US$20,000/yr gross revenue; US$225 commercial licence above._

### Sound effects and music libraries

Libraries whose licence covers use in a commercial game.

**Free**

- [Sonniss #GameAudioGDC Bundle](https://gdc.sonniss.com/) - Annual free multi-GB bundle of professional sound effects released for GDC (archive of past years available). _Sonniss GDC Bundle License v2.0 · Royalty-free, commercial, no attribution; no reselling sounds as-is; AI training reportedly forbidden (2024+)._
- [Kenney audio packs](https://kenney.nl/assets/category:Audio) - CC0 UI, impact, sci-fi, RPG, casino, voiceover and music-jingle sound packs. _CC0-1.0 · CC0; commercial, no attribution._
- [Pixabay sound effects & music](https://pixabay.com/sound-effects/) - Large library of free sound effects and music tracks under the Pixabay Content License. _Pixabay Content License · Pixabay Content License: commercial use, no attribution; no standalone redistribution/sale of unaltered content._
- [Mixkit sound effects](https://mixkit.co/free-sound-effects/game/) - Free curated sound effects including game/arcade categories. _Mixkit Sound Effects Free License · Mixkit SFX Free License: commercial and non-commercial projects, no attribution; no redistribution of items on their own or with source files._
- [Freesound](https://freesound.org/) - Huge community sound database with per-sound CC0, CC-BY or CC-BY-NC licences and a search/API licence filter. _Per sound: CC0 or CC BY 4.0 (with the licence filter) · Filter to CC0 and Attribution only and check each sound's licence; CC BY needs credit; never use Attribution NonCommercial sounds._
- [Incompetech (Kevin MacLeod)](https://incompetech.com/music/royalty-free/music.html) - Large catalogue of royalty-free music by Kevin MacLeod. _CC-BY-4.0 (paid no-attribution licence available) · CC-BY 4.0: commercial use with credit; paid licence removes attribution._
- [ZapSplat](https://www.zapsplat.com/) - Large library of free sound effects and music, with a premium subscription. _ZapSplat Standard License (some CC0 / CC-BY-4.0) · Free Standard License allows games with credit to ZapSplat; paid membership removes attribution; no standalone redistribution; no AI training._
- [Soundly](https://getsoundly.com/) - Sound effects library manager with cloud Pro SFX library and local library search. _Soundly SFX License Agreement · Soundly Free and Pro libraries are cleared for commercial use incl. games; titles made during Pro stay cleared; Freesound add-on must be set to CC0-only._
- [Free Music Archive](https://freemusicarchive.org/search?adv=1) - Catalogue of about 176,000 independent tracks, each under a Creative Commons or legacy FMA licence, with a search licence filter. _Mixed per track: use only CC0/Public Domain, CC BY, CC BY-SA · Use the License filter (Usage: Commercial Use; licences CC BY / CC BY-SA / Public Domain) and re-check the licence on each track page. Never NC; avoid ND (a game soundtrack edit counts as an adaptation) and the retired FMA-Limited licence. CC BY needs credit._

**Paid**

- [A Sound Effect](https://www.asoundeffect.com/) - Marketplace of independent sound effects libraries, including many game-focused packs. _A Sound Effect EULA (single-user default) · Royalty-free perpetual licence for sync into media incl. video games; 1 user; no standalone distribution or repackaging._
- [BOOM Library](https://www.boomlibrary.com/) - Premium sound effects libraries (weapons, magic, UI, ambiences) and BOOM ONE subscription. _BOOM Library EULA · Royalty-free perpetual licence; reuse in any future project._
- [Epidemic Sound](https://www.epidemicsound.com/game-development/) - Subscription music and SFX catalogue with game-development plans. _Epidemic Sound licence agreements · Free tier prototyping only (no commercial licence); commercial game release from paid Scale or Enterprise API plan._
- [Artlist](https://artlist.io/) - Subscription music and SFX catalogue for media production. _Artlist License · Games require an Enterprise plan (creator plans do not cover games); no standalone redistribution._
- [Soundsnap](https://www.soundsnap.com) - Subscription library of professionally recorded sound effects and royalty-free music with web search and downloads. _Soundsnap Sound Effects License · Worldwide royalty-free perpetual licence that explicitly covers video games; the Pro plan covers games with budgets up to USD 500k, Pro+ above that._

## Narrative, localisation, and accessibility

### Narrative and dialogue

Branching-dialogue languages, editors, and engine plugins.

**Free**

- [ink](https://github.com/inkle/ink) - inkle's narrative scripting language and C# runtime for branching dialogue and interactive fiction. _MIT · MIT; free for commercial games._
- [Inky](https://github.com/inkle/inky) - Desktop editor for ink with live preview and error checking. _MIT · MIT._
- [inkjs](https://github.com/y-lohse/inkjs) - JavaScript port of the ink runtime (and compiler) for web and Node games. _MIT · MIT._
- [Yarn Spinner](https://github.com/YarnSpinnerTool/YarnSpinner) - Dialogue scripting language and runtime with Unity, Godot and Unreal integrations. _MIT · Core and engine integrations are MIT; optional paid add-ons (Yarn Spinner+, Speech Bubbles) have separate terms._
- [Twine](https://github.com/klembot/twinejs) - Open-source tool for authoring interactive nonlinear stories published as HTML. _GPL-3.0 (tool); story formats e.g. SugarCube BSD-2-Clause · Tool GPL-3.0; anything created with it free to use incl. commercially._
- [Dialogic](https://github.com/dialogic-godot/dialogic) - Godot plugin for dialogue, visual-novel style timelines, characters and choices. _MIT · MIT._
- [Dialogue Manager](https://github.com/nathanhoad/godot_dialogue_manager) - Godot plugin with a text-based branching dialogue scripting language and runtime. _MIT · MIT._
- [articy:draft X](https://www.articy.com/en/articydraft/free/) - Visual narrative design and game-data tool with Unity/Unreal exporters. _Proprietary · FREE edition includes commercial rights; 700 objects per project; paid removes cap._
- [Ren'Py](https://github.com/renpy/renpy) - Python-based visual novel engine. _MIT (some components LGPL) · MIT; games can be sold, LGPL parts are distributed as dynamic libs._

**Paid**

- [Arcweave](https://arcweave.com/) - Browser-based collaborative tool for branching narrative and game design with Unity/Unreal/Godot exports. _Proprietary SaaS · Basic (free) non-commercial; commercial from Pro (US$15/member/mo annual, US$18 monthly)._
- [Naninovel](https://naninovel.com/) - Commercial visual novel engine extension for Unity with its own scripting language. _Naninovel EULA (per-seat) · Proprietary EULA: permanent personal+commercial licence per seat (2 computers)._
- [Chat Mapper (cloud)](https://www.chatmapper.com/) - Branching-dialogue and scenario authoring tool with Lua conditions, validation, and export to JSON, Unity, Yarn, HTML player and screenplay. _Proprietary subscription · Use the paid Creator plan (USD 19/month annual) or above for commercial work: the site markets the free tier as 'Ship commercially', but the published EULA says the Free version must not be used for any commercial purpose._
- [Yarn Spinner+ and add-ons (Speech Bubbles, Dialogue Wheel)](https://yarnspinner.itch.io/) - Paid packages for Yarn Spinner: Yarn Spinner+ for Unity/Godot (with Classic RPG and Snaaake presenters) and Unity add-ons for speech bubbles and an RPG dialogue wheel. _MIT (code licence on itch.io), or the Unity Asset Store EULA when bought there · MIT code licence, so you can ship in commercial games; same packages also sold on the Unity Asset Store under its standard EULA. Core Yarn Spinner stays free/MIT._

### Localisation

Translation platforms, engine localisation systems, and font coverage.

**Free**

- [Weblate](https://github.com/WeblateOrg/weblate) - Web-based continuous localization platform with VCS integration and PO/JSON/CSV/XLIFF support. _GPL-3.0-or-later · Self-hosting free (GPL-3.0-or-later); hosted plans paid; gratis hosting for public libre projects._
- [POEditor](https://poeditor.com/) - Hosted translation management system with REST API and many file formats. _Proprietary SaaS · Free plan up to 1,000 strings, unlimited projects, 5 contributors; no commercial restriction stated._
- [Godot localization (gettext/PO, pseudolocalization)](https://github.com/godotengine/godot-docs/tree/master/tutorials/i18n) - Official Godot docs for gettext PO workflows, CSV translations, locales and built-in pseudolocalization. _CC-BY-3.0 (docs); engine MIT · Reference docs; engine MIT._
- [Unity Localization package](https://docs.unity3d.com/Packages/com.unity.localization@1.5/manual/index.html) - Unity package for string tables, asset tables, Smart Strings and pseudo-localization. _Unity Companion License (Unity package) · Unity Companion License for Unity-dependent projects: free for commercial Unity games._
- [Unreal Localization Dashboard](https://dev.epicgames.com/documentation/en-us/unreal-engine/localization-tools-in-unreal-engine) - Unreal's Gather/Export/Import/Compile localization pipeline producing PO files. _Unreal Engine EULA · Part of Unreal Engine (5% royalty above US$1M)._
- [Noto fonts](https://github.com/notofonts/notofonts.github.io) - Google's font family covering most Unicode scripts, for localized UI text. _OFL-1.1 (fonts); Apache-2.0 (tooling) · OFL allows embedding and bundling in commercial games; fonts cannot be sold standalone._
- [pseudo-localization (npm)](https://github.com/tryggvigy/pseudo-localization) - JS library/CLI that transforms strings into accented, expanded pseudo-locale text to catch i18n bugs. _MIT · MIT._

**Paid**

- [Crowdin](https://crowdin.com/) - Localization management platform with game-engine and VCS integrations and translator marketplace. _Proprietary SaaS · Free plan = public projects only; Pro (US$75/mo) is the minimum for private projects; OSS licence requires no related commercial products._
- [Lokalise](https://lokalise.com/) - Localization/TMS platform with API, CLI and machine translation. _Proprietary SaaS · No free tier for commercial teams (14-day trial); free only for open-source non-profits._

### Accessibility

Guidelines and references for making a game playable by more people.

**Free**

- [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/) - Developer-written checklist of accessibility guidelines tiered Basic/Intermediate/Advanced by reach, impact and cost. _Free reference · Free public guidelines._
- [Xbox Accessibility Guidelines (XAG)](https://learn.microsoft.com/en-us/xbox/accessibility/guidelines) - Microsoft's 23 numbered accessibility guidelines (text, contrast, subtitles, input, difficulty, photosensitivity...). _Free reference · Free public reference._
- [AbleGamers Accessible Player Experiences (APX)](https://ablegamers.org/apx) - 22 accessibility design patterns (Access and Challenge) for finding and fixing player barriers. _Free reference · Free public reference._
- [Can I Play That? reference guides](https://caniplaythat.com/category/accessibility-reference-guides/) - Disabled-led site with accessibility reviews and developer reference guides (motor, cognitive, Deaf/HoH, blind/low-vision, colour-blindness). _Free reference · Free public reference articles._
- [AccessKit (Godot 4.5+ screen reader support)](https://github.com/AccessKit/accesskit) - Cross-platform accessibility tree library that Godot 4.5+ uses to expose Control nodes to screen readers. _MIT OR Apache-2.0 · Dual MIT/Apache; built into MIT-licensed Godot._

## Testing and quality

### Testing and automation

Unit and integration test frameworks per engine, UI automation that an agent can drive, and automated playtesting.

**Free**

- [Playwright MCP](https://github.com/microsoft/playwright-mcp) - Microsoft's MCP server for browser automation via accessibility snapshots, clicks, keyboard input, screenshots and console reading, for driving and testing web games. _Apache-2.0 · Dev tool; it does not license your game._
- [Anthropic skills: webapp-testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) - Anthropic skill that has the agent write and run Playwright scripts against a local web app, including server startup, screenshots and log capture. _Apache-2.0 · Dev tool; it does not license your game._
- [GUT (Godot Unit Test)](https://github.com/bitwes/Gut) - Unit testing framework for GDScript with doubles, stubs, parameterised tests and a command-line runner. _MIT · MIT; dev-only addon._
- [GdUnit4](https://github.com/MikeSchulze/gdUnit4) - Godot 4 test framework for GDScript and C# with scene runner (input simulation), mocks, fuzzing and CI GitHub Action. _MIT · MIT; dev-only addon._
- [Bevy test examples (how_to_test_systems / how_to_test_apps)](https://github.com/bevyengine/bevy/blob/main/tests/how_to_test_systems.rs) - Official Bevy examples showing how to unit-test ECS systems and whole Apps without a window. _MIT OR Apache-2.0 · Dual permissive; snippets reusable commercially._
- [Playwright](https://github.com/microsoft/playwright) - Browser automation and e2e test runner for Chromium, Firefox and WebKit, suitable for testing web/HTML5 games (screenshots, input, canvas checks). _Apache-2.0 · Apache-2.0._
- [A Practical Guide for Doing Ethical Player Testing (Mia Consalvo, GDC 2017)](https://www.youtube.com/watch?v=7Q6MkcrpXYI) - Consent, data handling and participant care for running player tests ethically. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Unity Test Framework](https://docs.unity3d.com/Packages/com.unity.test-framework@1.9/manual/index.html) - Unity's NUnit-based edit-mode and play-mode test runner, scriptable from the command line for CI. _Unity Companion License / Unity terms · Usable in any project made under a valid Unity licence (Unity Personal is free below Unity's revenue threshold)._
- [Unreal Automation System (and Gauntlet)](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-system-in-unreal-engine) - Unreal's built-in unit, functional and screenshot test framework, with the Gauntlet runner for driving packaged builds in CI. _Unreal Engine EULA · Part of Unreal Engine: free, with 5% royalty on gross revenue above US$1M per product._
- [odiff](https://github.com/dmtrKovalenko/odiff) - Fast pixel-by-pixel image diff CLI and Node binding with anti-aliasing tolerance and diff-image output. _MIT · MIT; free for commercial use._
- [pixelmatch](https://github.com/mapbox/pixelmatch) - Small JavaScript pixel-level image comparison library built for screenshot tests, with anti-aliasing detection. _ISC · ISC (permissive); free for commercial use._
- [Factorio Friday Facts #366: The only way to go fast, is to go well](https://www.factorio.com/blog/post/fff-366) - Wube's write-up of Factorio's large automated test suite, including headless GUI tests, and why it speeds up development. _Free article · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._
- [Automated Playtesting with Procedural Personas through MCTS with Evolved Heuristics (Holmgård et al.)](https://arxiv.org/abs/1802.06881) - Paper on archetypal bot 'personas' (MCTS with evolved utility functions) that playtest levels and reveal how different player types experience content. _Free paper (arXiv) · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._
- [Augmenting Automated Game Testing with Deep Reinforcement Learning (EA SEED)](https://arxiv.org/abs/2103.15819) - EA SEED paper using deep RL agents with designer-defined rewards to explore game mechanics and find bugs and exploits. _Free paper (arXiv) · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._

**Paid**

- [AltTester Unity SDK + AltTester Desktop MCP/CLI](https://github.com/alttester/AltTester-Unity-SDK) - Test-automation framework that instruments Unity (and Unreal) builds so scripts or agents can find objects, read properties and simulate input; AltTester Desktop adds an MCP server, CLI and AI skills. _GPL-3.0 (SDK); Proprietary (AltTester Desktop) · MCP server and CLI are in AltTester Pro (EUR 75 +VAT/seat/month); free Lite (studios under EUR 500k revenue) is GUI-only, 1 connection. Unity SDK is GPL-3.0: keep it out of shipped builds._

### Crash reporting and playtesting

Crash and error capture, and services for running playtests.

**Free**

- [Crashpad](https://chromium.googlesource.com/crashpad/crashpad) - Chromium's out-of-process crash reporter that captures minidumps on Windows, macOS, Linux and Android. _Apache-2.0 · Apache-2.0._
- [Sentry SDKs for games (sentry-unity, sentry-godot, sentry-native)](https://github.com/getsentry/sentry-unity) - Client SDKs that send exceptions, native crashes (minidumps) and performance data to a Sentry server. _MIT · SDKs MIT; backend either Sentry SaaS (plan terms not verified here) or self-hosted Sentry (FSL-1.1, see next entry)._
- [Sentry self-hosted](https://github.com/getsentry/self-hosted) - Docker Compose distribution of the Sentry server for running your own crash/error backend. _FSL-1.1-Apache-2.0 · Source-available: internal use for your own game is a Permitted Purpose; only offering a competing hosted service is barred; each release becomes Apache-2.0 after two years._
- [Playtesting: Avoiding Evil Data (Adriaan de Jongh, GDC 2017)](https://www.youtube.com/watch?v=6EUeYu0aPn4) - Indie developer's lessons from six years of playtests on how sessions produce misleading data and how to run cheaper, more reliable ones. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Making Your Games Better with Psychology and Playtesting, the Uncharted Way (GDC 2012)](https://www.youtube.com/watch?v=TW7T9s1nYiU) - Richard Lemarchand on Naughty Dog's playtesting process and the psychology of attention and learning behind it. _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Playtesting 'God of War' (GDC 2019)](https://www.youtube.com/watch?v=Zr4u5Kf_CT4) - How Santa Monica Studio's user research playtests shaped God of War (2018). _Free on GDC's YouTube channel (all rights reserved) · Free-to-read knowledge; nothing ships in your game, so commercial use of the ideas is unrestricted._
- [Steam Playtest](https://partner.steamgames.com/doc/features/playtest) - Steamworks feature giving a game a separate free 'Playtest' app that players request access to from the store page. _Steamworks Distribution Agreement · Free feature for Steamworks partners (the normal Steam Direct fee applies to the game); playtest access must not be sold._
- [BugSplat](https://www.bugsplat.com/) - Crash and error reporting for games and native apps (minidumps, Unreal and Unity, consoles) with an API and MCP. _Proprietary SaaS · Free plan for one developer (10,000 crashes/month, 60-day retention); team plans from US$24/mo._
- [Sentry (SaaS)](https://sentry.io/pricing/) - Hosted error, crash and performance monitoring; pairs with the Sentry Unity/Godot/native SDKs already listed. _Proprietary SaaS · Free Developer plan limited to one user; Team plan from US$26/mo._

**Paid**

- [PlaytestCloud](https://www.playtestcloud.com/) - Remote playtesting service that recruits target players, records sessions with think-aloud, and runs surveys with AI analysis. _Proprietary SaaS · Paid service for commercial studios; separate indie pricing._

### Performance and profiling

CPU, GPU, and memory profilers and frame debuggers.

**Free**

- [Tracy](https://github.com/wolfpld/tracy) - Real-time nanosecond-resolution frame profiler for CPU, GPU, memory, locks and context switches. _BSD-3-Clause · BSD-3-Clause; client instrumentation can ship in builds._
- [RenderDoc](https://github.com/baldurk/renderdoc) - Frame-capture graphics debugger for Vulkan, D3D11/12, OpenGL and GLES. _MIT · MIT._
- [PIX on Windows](https://devblogs.microsoft.com/pix/) - Microsoft's free DirectX 12 GPU capture and timing profiler for Windows (and Xbox via GDK). _Proprietary freeware · Free to download and use for developing Windows games; nothing from PIX ships in your game except optional WinPixEventRuntime markers._
- [inferno](https://github.com/jonhoo/inferno) - Rust port of the flamegraph toolkit: stack collapsers (perf, dtrace...), flame graph SVG renderer and differential flame graphs. _CDDL-1.0 · OSI-approved licence on the tool; generated SVGs are yours._
- [speedscope](https://github.com/jlfwong/speedscope) - Interactive web-based profile viewer importing Chrome traces, perf, collapsed stacks and its own JSON format. _MIT · MIT; free for commercial use._

**Paid**

- [Superluminal](https://superluminal.eu/pricing/) - Sampling + instrumentation CPU profiler for Windows/Xbox/PlayStation with C++, C# and Rust support. _Proprietary EULA · Personal licence is non-commercial; commercial work needs a Business (or Enterprise) licence; 14-day trial._
- [Unreal Insights (docs)](https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-in-unreal-engine) - Unreal's built-in trace-based profiler (timing, memory, networking, Slate insights). _Unreal Engine EULA · Ships with Unreal Engine (royalty terms above)._

## Build and ship

### Build, CI/CD, and distribution

Headless builds in CI, store uploads, and the platform documentation you need to release.

**Free**

- [GameCI unity-builder](https://github.com/game-ci/unity-builder) - GitHub Action (and docs) for building Unity projects in Docker for all platforms; sibling actions run tests and request activation. _MIT · MIT; you still need a valid Unity licence (Personal works) for CI activation._
- [godot-ci](https://github.com/abarichello/godot-ci) - Docker image and GitHub/GitLab CI templates for exporting Godot projects headlessly. _MIT · MIT._
- [setup-godot (Chickensoft)](https://github.com/chickensoft-games/setup-godot) - GitHub Action that installs a given Godot version (incl. .NET) and export templates on runners. _MIT · MIT._
- [butler (itch.io)](https://github.com/itchio/butler) - itch.io's CLI for uploading and patching game builds with delta compression. _MIT · MIT; itch.io lets developers set their own revenue share._
- [Steam Deck Compatibility Review (docs)](https://partner.steamgames.com/doc/steamdeck/compat) - Valve's checklist and process for Verified/Playable/Unsupported ratings on Steam Deck (and Steam Machine). _Steamworks documentation · Informational; review is requested from the Steamworks app landing page._
- [ID@Xbox](https://developer.microsoft.com/en-us/games/publish) - Microsoft's independent developer program for publishing on Xbox and PC Game Pass with dev kit access. _Program agreement (NDA) · Free to apply, certify and publish; small one-time Partner Center fee may apply._
- [Steam AI content disclosure (Content Survey)](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) - Steamworks requires developers to disclose AI-generated content in the Content Survey: pre-generated (made during development) and live-generated (made at runtime, which also requires describing your guardrails). _Valve Steamworks policy · Not a licence. You must answer the survey before store or build review; live-generated content must describe its guardrails against illegal output._
- [Facepunch.Steamworks](https://github.com/Facepunch/Facepunch.Steamworks) - Idiomatic C# Steamworks wrapper (used by Rust and s&box) for Unity, Godot C# and other .NET engines. _MIT · MIT; Steamworks SDK terms apply separately._
- [Steamworks: Graphical Assets (store page capsules)](https://partner.steamgames.com/doc/store/assets) - Steamworks reference listing every required store/library image (header, small, main, vertical capsules, library hero/logo) with exact sizes and templates. _Steamworks documentation · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._
- [presskit.html](https://github.com/pixelnest/presskit.html) - Static site generator that rebuilds Rami Ismail's presskit() press-kit format from XML/data files (npm `presskit`). _MIT · MIT; free for commercial use._
- [OBS Studio](https://obsproject.com) - Open-source screen and game capture/streaming app with scenes, audio mixing and a WebSocket remote-control API. _GPL-2.0 (tool) · GPL covers the app; footage you record is yours._
- [itch.io: generative AI disclosure guideline](https://itch.io/docs/creators/quality-guidelines) - itch.io creator quality guidelines requiring projects with generative-AI material to use the AI Disclosure section of the edit page. _Platform policy · Free-to-read knowledge; ideas and techniques carry no licence restriction on your game._

**Paid**

- [Steamworks: Uploading to Steam (SteamPipe + steamcmd)](https://partner.steamgames.com/doc/sdk/uploading) - Official guide to building depots with app_build VDF scripts and uploading via steamcmd run_app_build. _Steamworks SDK Access Agreement · Requires a Steamworks partner account and the US$100 Steam Direct fee per app._
- [Epic Games Store self-publishing](https://store.epicgames.com/en-US/distribution) - Self-service publishing on the Epic Games Store via the Epic Developer Portal. _Epic Games Store Distribution Agreement · Developers keep 100% of the first US$1M net revenue per product per year, then 88/12; US$100 recoupable submission fee._
- [Unreal Horde (docs)](https://dev.epicgames.com/documentation/unreal-engine/horde-build-automation-for-unreal-engine) - Epic's build automation/remote execution server for Unreal using BuildGraph, with agents, AutoSDK and UBA. _Unreal Engine EULA · Included with Unreal Engine under the UE EULA (royalty terms above)._

### Version control and production

Version control that copes with large binary assets, planning tools, and design-document templates.

**Free**

- [github/gitignore](https://github.com/github/gitignore) - GitHub's collection of .gitignore templates including Unity, Godot, UnrealEngine, Unity-adjacent and language templates. _CC0-1.0 · Public domain dedication._
- [Git LFS](https://github.com/git-lfs/git-lfs) - Git extension that stores large binary assets (textures, audio, models) as pointers with content on an LFS server. _MIT · MIT._
- [Codecks](https://www.codecks.io/) - Card-based project management built for game teams, with Discord bot, decks/milestones and MCP tool access. _Proprietary SaaS · Free plan up to 5 users and 3 projects; Pro from EUR 9/user/month (annual)._
- [HacknPlan](https://hacknplan.com/) - Agile project management for game dev with kanban boards and an integrated game design model (living GDD). _Proprietary SaaS · Free Personal tier; Studio from EUR 7.5/seat/month (annual)._
- [Perforce P4 (Helix Core) free tier](https://www.perforce.com/products/p4/free-version-control) - Centralised version control used across AAA for large binary assets, with exclusive file locking. _Proprietary EULA · Free for up to 5 users and 20 workspaces; paid beyond._
- [Unity Version Control (formerly Plastic SCM)](https://docs.unity.com/en-us/unity-version-control) - Cloud or on-prem version control for large binary game projects, with Unity and Unreal integrations and branch/locking workflows. _Proprietary (Unity DevOps terms) · Since 2026-03-01 cloud seats are unlimited and free; first 25 GB storage and 100 GB egress per org per month free, then pay-as-you-go (US$0.14/GB/month). On-prem is per-seat._
- [REUSE Specification](https://reuse.software/spec-3.3/) - FSFE specification for declaring copyright and licence of every file via SPDX headers, LICENSES/ folder and REUSE.toml annotations. _Free specification · Open specification; adopting it imposes no terms on your game._
- [reuse (REUSE helper tool)](https://github.com/fsfe/reuse-tool) - CLI that lints a repo for REUSE compliance, adds SPDX headers, downloads licence texts and emits an SPDX bill of materials. _GPL-3.0-or-later (tool) · GPL applies to the tool only; running it on a commercial repo places no terms on your files._
- [SPDX License List](https://spdx.org/licenses/) - Canonical list of short licence identifiers (CC0-1.0, CC-BY-4.0, MIT...) used by REUSE, package managers and scanners. _Free reference (CC0 list data) · Reference data; use identifiers freely._
- [ScanCode Toolkit](https://github.com/aboutcode-org/scancode-toolkit) - Scanner that detects licences, copyright notices and package manifests in source and vendored files, outputting JSON/SPDX. _Apache-2.0 (datasets CC-BY-4.0) · Apache-2.0 tool; scanning your game imposes nothing._

**Paid**

- [Diversion](https://www.diversion.dev/) - Cloud-native version control for game projects (UE/Unity integrations, GitHub mirroring, Claude Code plugin). _Proprietary SaaS · Pro US$25/user/month; Indie tier free for the first 5 users (up to 20) subject to eligibility; Education free up to 10 users._

## Related lists

- [Awesome Agent Observability](https://github.com/anhermon/awesome-agent-observability) - Tracing and evaluating the agents themselves.
- [Magic Tools](https://github.com/ellisonleao/magictools) - The broad, long-running list of game development resources (not licence-filtered).
- [Awesome Godot](https://github.com/godotengine/awesome-godot) - Godot plugins, scripts, and projects.
- [Awesome Gamedev](https://github.com/Calinou/awesome-gamedev) - Free and open-source software and assets for making games.

## Contributing

Contributions are welcome from people and agents alike; the rules and the data format are in [CONTRIBUTING.md](CONTRIBUTING.md). Edit `data/entries.yaml`, run `python3 scripts/build.py`, and include the verbatim licence quote you read.

## Licence

[MIT](LICENSE). The projects the list links keep their own licences.
