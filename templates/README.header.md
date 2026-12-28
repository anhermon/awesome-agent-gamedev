# Awesome Agent Game Dev [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Tools, MCP servers, agent skills, assets, services, and design references for building a game with an AI agent, every one of them checked to be usable in a **commercial** game.

For coding agents (and the people steering them) that are about to start a game or are in the middle of one. It covers the whole pipeline: engines and the MCP servers that let an agent drive them, game design (balancing, combat, game feel, level design), systems (physics, AI, procedural generation, networking), 2D and 3D art, animation and motion capture, generative AI, audio, narrative, localisation, accessibility, testing, profiling, and shipping.

**The commercial-use rule.** Every entry was checked against its primary source (licence file, EULA, terms of service, or the vendor's licensing page) for the right to ship a commercial game. Non-commercial licences, territorial bans, and free tiers that forbid commercial use are excluded: a service whose free plan is non-commercial is listed only under **Paid**, with the minimum plan named. Royalties, revenue caps, attribution, and share-alike obligations are allowed and stated on each line. Every exclusion and its reason is in [DECLINED.md](DECLINED.md); every source, quote, and read date is in [evidence/licenses.md](evidence/licenses.md). Terms change, so re-read the source of anything you depend on before release. This is not legal advice.

**{{TOTAL}} entries** ({{FREE}} free, {{PAID}} paid) · **{{DECLINED}} researched and declined** · terms last read {{CHECKED}} · re-audited weekly ([rules](CONTRIBUTING.md#rules)).

Each line reads: `name - what it does. licence · commercial conditions.`

## For agents

- **First, how big is your game?** Six questions in [SCOPES.md](SCOPES.md), from Flappy Bird to GTA 6, with the tokens, tools and months each size takes.
- **Making a small game from an idea:** follow [FACTORY.md](FACTORY.md), from a one-page design to a game that passes [`evals/grade.mjs`](evals/grade.mjs).
- One file with everything: [`llms.txt`](llms.txt). Structured: [`data/entries.json`](data/entries.json).
- Filter from a clone: `python3 scripts/query.py --kind mcp --search godot`, `--group audio --tier free`, `--sections`.
- As a Claude Code plugin: `/plugin marketplace add anhermon/awesome-agent-gamedev`, then `/plugin install gamedev-resources@awesome-agent-gamedev`. Its skill queries the data on demand.
- How to choose, in order: [AGENTS.md](AGENTS.md).

## Where to start

| You want to | Start with |
| --- | --- |
| Plan the game before building it | [Planning, design documents, and prototyping](#planning-design-documents-and-prototyping) |
| Start from a working project instead of a blank one | [Starter templates and example games](#starter-templates-and-example-games) |
| Pick an engine an agent can drive end to end | [Game engines](#game-engines) (Godot, Unity, Unreal) or a [code-first framework](#code-first-frameworks-and-web-engines) for an all-text build |
| Let the agent edit scenes, run the game, and read logs | [MCP servers for engines and editors](#mcp-servers-for-engines-and-editors) for your engine, plus [LLM-ready documentation](#llm-ready-documentation) |
| Give the agent game-dev workflows | [Agent skills, plugins, and rules](#agent-skills-plugins-and-rules) |
| Get placeholder art that can ship | CC0 packs under [2D assets](#2d-assets-icons-and-fonts) and [3D models, materials, and HDRIs](#3d-models-materials-and-hdris) |
| Generate art, models, or sound for a commercial game | [Generative AI](#generative-ai): read each entry's minimum plan, then Steam's AI disclosure in [Distribution](#build-cicd-and-distribution) |
| Animate a character | [3D animation, rigging, and motion capture](#3d-animation-rigging-and-motion-capture) or [2D animation](#2d-animation); for agent-made 3D attacks, the [3D animation guide](guides/3d-animation-for-agents.md) |
| Balance numbers, drop rates, or an economy | [Balancing and economy](#balancing-and-economy) and the simulation recipe below |
| Make combat and movement feel good | [Combat, movement, and game feel](#combat-movement-and-game-feel), [Physics](#physics) |
| Reuse inventory, dialogue, save, quest, or state-machine code | [Reusable gameplay systems and addons](#reusable-gameplay-systems-and-addons) |
| Write NPC behaviour | [Game AI and pathfinding](#game-ai-and-pathfinding) |
| Add sound and music | [Audio tools and middleware](#audio-tools-and-middleware), [Sound effects and music libraries](#sound-effects-and-music-libraries) |
| Test and play-test automatically | [Testing and automation](#testing-and-automation) |
| Build in CI and ship to stores | [Build, CI/CD, and distribution](#build-cicd-and-distribution), then [Platforms, porting, and storefronts](#platforms-porting-and-storefronts) |
| Make a trailer, store page, and press kit | [Marketing, trailers, and store pages](#marketing-trailers-and-store-pages), [Video generation](#video-generation-for-trailers-and-cutscenes), [Community, press, and influencers](#community-press-and-influencers) |
| Earn money from the game | [Monetization, ads, and in-app purchases](#monetization-ads-and-in-app-purchases), then [Legal, ratings, funding, and business](#legal-ratings-funding-and-business) |

## Recipes

Patterns from a production game built by several coding agents in Godot, using tools on this list. They suit agents because each turns a judgement call into a command with an exit code.

**Balance by simulation, not by feel.** Keep every balance number in data files, write bot policies that play the game headlessly (an aggressive kiter, a defensive turtle, a random floor), and run thousands of seeded games per variant with JSON patches over the data. Write the targets before the sweep (win-rate bands per bot, a ceiling on deaths per wave), compare each candidate against an empty-patch baseline on the same seeds, include one deliberately broken patch as a positive control, and confirm the winner on fresh seeds.

**Make the simulation deterministic and replay it in CI.** Run the game logic on a fixed tick with a seeded RNG and no engine time or input calls, hash the state at the end of each run, and record inputs. A replay test that prints OK or MISMATCH catches desyncs, makes bugs reproducible from a seed, and is what makes lockstep or rollback multiplayer possible later.

**Record repeatable gameplay clips.** Run a seeded input sequence to an explicit result in the ordinary game scene. Use Godot’s [Movie Maker](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html) with a rendering display: `godot --path . --write-movie playthrough.avi --fixed-fps 30 --quit-after 450` records 15 seconds. Use FFmpeg to convert the AVI to H.264/AAC MP4, then use FFprobe to check frame count and the audio track. Sample decoded frames at several timestamps, since a file can have the expected duration and still repeat one frame if an off-screen window stops updating. Keep the same input sequence for headless smoke tests, where the graphics renderer is unnecessary.

**Gate every imported model against a contract.** Run Blender headless (`blender -b -P audit.py`) over each `.glb` to check scale, normals, ground contact, floating parts, UVs, triangle budget, and named sockets against a small JSON contract, then generate LODs with gltfpack and render a turntable still for review. Generated meshes (from an image-to-3D service) and hand-made ones go through the same gate.

**Keep a credits manifest and test it.** One `CREDITS.json` per asset folder records each shipped file's source, author, licence, and edit. A test fails the build when a file has no entry or a licence outside the allowed set (for example CC0, MIT, CC BY with credit), and the credits screen is generated from the same file. For AI-generated files, record the service, plan, prompt, and date.

**Check the look with numbers.** Capture frames from a fixed seed and camera, measure the art-direction targets that matter (share of deep-dark pixels, warm light around the action, contrast in key areas), and fail the check when a change drifts out of the bands. It catches lighting regressions that unit tests cannot.

**Build sound effects by layering, then match loudness.** Layer a transient, a body, and a tail from CC0 recordings, pitch for weight, normalise each category to a target loudness (EBU R128 / LUFS via ffmpeg's `loudnorm` or pyloudnorm) with a peak limit, and record each layer's source in the credits manifest.

**Retime library clips, then let the agent watch.** Agents should not invent attack keyframes. Start from a CC0 clip, write the move's timing as data (anticipation, pose hold, strike frames, contact frame, hit-stop), retime the clip in code, fire effects, sound, and shake from one method-track key on the contact frame, and add IK foot locks and spring bones. Then measure foot slide and hold lengths headlessly, record the move with Godot's Movie Maker, slow it down, and have the agent review the frames with a watch skill against a checklist. The full pipeline, two ready-to-paste skills, and the scripts are in the [3D animation guide](guides/3d-animation-for-agents.md).

**Profile against a fixed scenario and diff refs.** Profile the same seeded late-game scenario on two git refs and produce differential flamegraphs (what grew, what shrank) before claiming a performance win.
