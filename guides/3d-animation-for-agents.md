# Getting 3D character animation right with coding agents

A field guide for agent-built 3D action games, written for a stylized isometric
horde ARPG in Godot 4.7 and usable for any Godot 4.6+ project. It answers one
question: how do you get weighty, readable attacks (deep anticipation, a held
pose, an explosive strike, planted feet, trailing cloth, effects on the impact
frame) out of agents that cannot draw keyframes and cannot watch video?

Everything here was checked on 2026-12-09. The two scripts next to this file,
[`anim_probe.gd`](3d-animation/anim_probe.gd) and
[`anim_retime.gd`](3d-animation/anim_retime.gd), were run on Godot 4.7.2 on a
Linux box with no GPU. Tools and assets named here are licence-checked in the
main list; anything a strict project should avoid is flagged in
[Licence fit](#7-licence-fit).

**Contents**

1. [What we found](#1-what-we-found)
2. [The recommended pipeline](#2-the-recommended-pipeline)
3. [Ready-to-paste skill: animation work](#3-ready-to-paste-skill-animation-work)
4. [Verification: let the agent watch with claude-video](#4-verification-let-the-agent-watch-with-claude-video)
5. [Where the motion comes from, and how good it can get](#5-where-the-motion-comes-from-and-how-good-it-can-get)
6. [Adding the principles in Godot](#6-adding-the-principles-in-godot)
7. [Licence fit](#7-licence-fit)
8. [Prompting and steering: what works](#8-prompting-and-steering-what-works)

## 1. What we found

1. **Agents should not author attack keyframes from scratch.** Nothing on the
   market produces hand-keyed, exaggerated game attacks from a prompt. Text-to-motion
   models are trained on motion capture, so they produce realistic human motion:
   plausible for idles and locomotion, but without cartoon hang time, smears or
   held poses, and weak at weapon contact. Agents keyframing in Blender through
   MCP produce stiff, linear poses; reviewers list animation as a consistent weak
   point of Blender MCP ([MindStudio, 2026](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance)).
   The claim that the leverage is the pipeline holds up.
2. **What agents do well is everything after the poses.** Timing is just numbers:
   pose holds, faster strikes, hit-stop, root-motion distance, spring-bone
   stiffness, the frame an effect fires on. A clip from a CC0 library becomes far
   heavier after an agent inserts a 6 to 10 frame hold before the strike, doubles
   the strike speed, and fires VFX, sound, shake and hit-stop from a method track
   on the contact frame. [`anim_retime.gd`](3d-animation/anim_retime.gd) does the
   retiming in code; we inserted a 0.3 s hold into a sample walk and the probe
   detected it at exactly the expected frames.
3. **Realistic ceiling.** Library clips plus agent retiming, procedural layers
   (Godot 4.6+ IK, `SpringBoneSimulator3D`, `LookAtModifier3D`) and frame-synced
   effects reach a solid, readable "commercial indie" bar at an isometric camera
   distance. The reference reels' signature poses (an exaggerated silhouette,
   a smear frame, squash and stretch, a bespoke leap arc) still need a human-made
   key pose: either a paid animator, a cheap pose pass in Cascadeur, or Angel
   acting the move for video capture and an agent retiming it. Budget one such
   pass per hero attack and let agents do the rest.
   **Measured on a demo build** (four moves built with this pipeline: overhead
   smash, spin slash, leap slam, death): CC0 KayKit clips plus the pipeline reach
   indie level, with clear anticipation, holds, locked feet and effects on the
   contact frame. The hero poses still need a human pass. Verification took 2
   rounds for the smash, 2 for the spin, 3 for the leap slam and 5 for the
   death. The death rounds were mostly engine gotchas, listed in
   [section 6](#6-adding-the-principles-in-godot). The demo's notes and a numbered
   review sheet are in [`3d-animation/demo/`](3d-animation/demo/README.md).
4. **Agents can now watch the result.** [claude-video](https://github.com/bradautomates/claude-video)
   (`/watch`, MIT) turns a clip into timestamped frames the agent reads. We ran it
   on the first reference reel: at its defaults it sees the key poses but not the
   timing; after the clip is cropped and slowed 8x it clearly shows anticipation,
   a 9-sample overhead hold, leap hang time, the smear frame and the dust burst.
   Two settings matter: slow the clip down (the local engine samples at most
   2 fps) and pass `--no-dedup` (its duplicate filter deleted 10 of 64 frames in
   our test, and those were the holds).
5. **Numbers catch what eyes miss.** Foot sliding, hold lengths and the peak
   speed frame are measured headlessly by [`anim_probe.gd`](3d-animation/anim_probe.gd),
   with no rendering at all. Use claude-video for the look and the probe for the
   facts.
6. **The box can render 3D after all.** Godot's Compatibility renderer runs on
   Mesa llvmpipe under Xvfb. `--rendering-method gl_compatibility` plus Movie
   Maker (`--write-movie`) recorded a 3D test scene on our GPU-less Linux box at
   real-time speed. Forward+ needs Vulkan, so final-look checks (Forward+ shaders,
   SDFGI, volumetrics) still belong on Angel's Mac; motion and timing checks do not.
7. **Licence traps.** Mixamo is royalty-free but not CC0/MIT/OFL/CC-BY and forbids
   redistributing raw files, so it is out for projects with that rule (and a problem
   in any public repository). Newer Quaternius packs use the Quaternius Asset
   License (QAL), not CC0. KayKit, Kenney and the Quaternius Universal Animation
   Library (CC0 per its pack page) are safe. For emberswarm, Angel decided on
   2026-12-09 that animation output we generate and own from paid tools (Meshy
   paid, Cascadeur, Rokoko, DeepMotion, Move, Plask, Uthana, Kimodo and similar)
   is allowed too, provided that tool's own terms grant us ownership. Most free
   tiers do not grant it.

## 2. The recommended pipeline

For a Godot 4.7 project whose assets must be CC0, MIT, OFL or CC-BY.

| Step | What happens | Who | Tool |
| --- | --- | --- | --- |
| 1. Rig | One humanoid rig for every character, with a root bone at foot level and extra chains for scarf, cape or hair. | Agent (Blender, bpy) | [KayKit](https://kaylousberg.itch.io/kaykit-character-animations) or [Quaternius UAL](https://quaternius.com/packs/universalanimationlibrary.html) rigs; [Godot retargeting](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html) with `SkeletonProfileHumanoid` |
| 2. Source | Pull the nearest library clip for each move (heavy attack, slam, spin, lunge). For hero attacks, add one key-pose pass: Angel acts the move on video, or a cheap Cascadeur pose pass. Allowed: CC0 packs and generated output we own (section 7). | Agent; human for hero poses | CC0 packs; [Move One](https://move.ai) / [Rokoko Vision](https://www.rokoko.com/pricing) / Cascadeur (licence caveats below) |
| 3. Spec | Write a timing sheet per move as data: anticipation, hold, strike, contact frame, recovery, root distance, hit-stop, shake. | Agent, reviewed by human once | `data/anim_timing.json` (example below) |
| 4. Retime | Apply the sheet to the clip: insert the hold, compress the strike, extend the recovery settle. Bake to a new resource; never edit the import. | Agent | [`anim_retime.gd`](3d-animation/anim_retime.gd) |
| 5. Root motion | Root bone carries the step into the attack; the `AnimationTree` root-motion track drives `CharacterBody3D`. | Agent | [Using AnimationTree: root motion](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) |
| 6. Procedural layers | `TwoBoneIK3D` foot lock while planted, `SpringBoneSimulator3D` on the scarf, `LookAtModifier3D` for head aim at the target. | Agent | [IK in Godot 4.6](https://godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/), [SpringBoneSimulator3D](https://docs.godotengine.org/en/stable/classes/class_springbonesimulator3d.html), [LookAtModifier3D](https://docs.godotengine.org/en/stable/classes/class_lookatmodifier3d.html) |
| 7. Events | A Call Method track key on the contact frame calls `_on_impact(move_id)`, which spawns VFX, plays audio, starts hit-stop and camera shake. One source of truth for the impact frame. | Agent | [Animation track types](https://docs.godotengine.org/en/stable/tutorials/animation/animation_track_types.html) |
| 8. Measure | Headless probe: foot slide while planted, hold lengths, peak-speed frame versus the sheet's contact frame. Fails the check when out of band. | Agent, CI | [`anim_probe.gd`](3d-animation/anim_probe.gd) |
| 9. Watch | Record the move on a fixed test stage, slow it down, and review it with claude-video against the checklist. Iterate until the critique passes. | Agent; human signs off hero moves | [claude-video](https://github.com/bradautomates/claude-video), Godot [Movie Maker](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html) |

Example timing sheet (frames at 30 fps; numbers live in data, not code):

```json
{
  "hammer_leap_slam": {
    "source_clip": "Melee_2H_Attack_Jump",
    "anticipation": [0, 14],
    "hold": {"at_frame": 14, "frames": 8},
    "strike": {"frames": [14, 20], "speed": 2.0},
    "contact_frame": 20,
    "recovery_settle_frames": 18,
    "root_distance_m": 2.5,
    "hitstop_frames": 4,
    "shake": {"trauma": 0.6},
    "vfx": "dust_shockwave",
    "planted_feet": {"left": [[0, 9], [20, 48]], "right": [[0, 11], [21, 48]]}
  }
}
```

## 3. Ready-to-paste skill: animation work

Save as `.claude/skills/animation-work/SKILL.md` (Claude Code) or
`.agents/skills/animation-work/SKILL.md`, and add one line to `AGENTS.md` /
`CLAUDE.md`: "Any change to character animation follows the animation-work skill."

````markdown
---
name: animation-work
description: Use for any 3D character animation change in this Godot project - new attacks, retiming, root motion, IK, spring bones, animation-driven VFX/audio/shake, or "it looks floaty/slidey". Not for UI tweens or 2D sprites.
---

# Animation work

You do not invent keyframes. You source a clip, retime it from a timing sheet,
add procedural layers, sync events, then measure and watch the result.

## Workflow
1. Read the move's entry in `data/anim_timing.json`. If none exists, write it
   first (anticipation, hold, strike, contact_frame, recovery, root_distance_m,
   hitstop_frames, shake, vfx, planted_feet) and show it before animating.
2. Source: use an existing library clip on our rig. Allowed sources are CC0,
   MIT, OFL or CC-BY, plus animation output we generated and own from a paid tool
   whose terms grant ownership (not Mixamo, QAL packs, CMU/Truebones, research models); record every file in the credits manifest. Never
   use Mixamo or a Quaternius QAL pack. Never commit raw third-party files whose
   terms forbid redistribution.
3. Retime with `anim_retime.gd` into a new resource. Never edit the imported clip.
4. Root motion: the root bone at foot level carries travel; set the
   AnimationTree root_motion_track; move the body with
   get_root_motion_position(). No code-driven lunges on top of root motion.
   Use the ABSOLUTE root-motion value (get_*_rotation/position_accumulator and
   its start) rather than adding per-frame deltas: delta-adding drifts when the
   root rotates. Do not read it on the clip's last frame; it wraps to zero there
   and pops the body.
5. Layers: TwoBoneIK3D foot lock during planted ranges. If the stock clip pivots
   a foot further than the leg can reach, re-plant with a small step instead of
   stretching; SpringBoneSimulator3D on
   scarf/cape/hair chains; LookAtModifier3D for head aim. Tunables in data.
6. Events: one Call Method key on contact_frame -> _on_impact(move_id). VFX,
   sound, hit-stop and shake all start there; never from timers. Put the key
   AFTER the blend-in window (for example 0.12 s): keys inside it can be
   skipped. Otherwise fire the event from code.
7. Recordings: drive VFX from script. CPUParticles3D did not advance under
   Movie Maker headless on software GL.
8. Verify: run the probe, the runtime IK foot-slide check and the watch review
   (section "Done means").

## Timing rules (the 12 principles, as numbers)
- Anticipation is at least 1.5x the strike duration for heavy attacks; the body
  moves opposite to the strike first (wind-up), then holds.
- Hold the wind-up pose 4-10 frames at 30 fps before the strike. Never zero.
- Strike: 2-6 frames from hold to contact. Fast in, no ease-in on the strike.
- Contact: hit-stop 3-6 frames on attacker and victim (pause their
  AnimationTree, not Engine.time_scale), camera shake starts the same frame.
- Recovery: 2-3x the strike length, ease-out, overshoot then settle.
- Leaps: ease into the apex and hang 3-6 frames; fall faster than the rise.
- Arcs: hands and weapon tips travel on arcs, never straight lines.
- Overlap: scarf/cape lag the body by several frames and settle after the body stops.
- Feet: a planted foot does not move. Slide while planted must be < 2 cm total
  per plant. Steps into an attack come from root motion, not foot sliding.
- Linear interpolation between key poses is a bug for character motion.

## Done means
- `anim_probe.gd` on the move: planted-foot slide_total_m < 0.02 per foot,
  a hold of the sheet's length starting at hold.at_frame (+-1), and the
  effector peak_frame within 1 frame of contact_frame. Paste the JSON.
  `anim_probe.gd` does not see IK, so also paste runtime foot-slide numbers
  logged from the running scene after IK.
- The last frame has no position pop, and the contact event fires (log it).
- A watch review (skill `anim-review`) that answers every checklist item with
  PASS and cites the frame. Paste the critique.
- Hero attacks: a human approves the clip before merge.
````

## 4. Verification: let the agent watch with claude-video

### How claude-video works

[bradautomates/claude-video](https://github.com/bradautomates/claude-video)
(MIT, about 23k stars, last commit 2026-09-25) is an agent skill and Claude Code /
Codex plugin called **watch**. It is plain Python (standard library only) plus
FFmpeg. It has two engines:

| | Local engine (`--engine local`) | Gemini engine (`--engine gemini`) |
| --- | --- | --- |
| Who watches | The host agent itself: watch extracts JPEG frames and the agent reads them with its image tool. | Google's Gemini model (default `gemini-3.7-flash`, set `WATCH_GEMINI_MODEL`) answers a question about the uploaded video; watch relays the answer. |
| Frames | Scene-change detection first, uniform sampling as fallback; **hard cap 2 fps** (`MAX_FPS = 2.0` in `frames.py`, applied even to `--fps`); default caps 50/100 frames; 512 px wide (`--resolution 1024` for detail). | Agentic processing for whole files, static mode (1 fps by default) when you pass `--start/--end`; watch does not expose Gemini's own `fps` setting. |
| Duplicates | Removes near-duplicate frames by default (16x16 thumbnail difference). **Use `--no-dedup` for animation**, or holds disappear. | n/a |
| Audio | Native captions first; optional transcription via local WhisperX (3 GB, CPU), Groq or OpenAI keys. Not needed for animation review. | Gemini hears the audio track. |
| Needs | Python 3.10+, ffmpeg/ffprobe. yt-dlp only for URLs. | `GEMINI_API_KEY` (Google AI Studio). Local files are uploaded to Google's Files API and deleted after the answer. |
| Cost | No API cost beyond the host model's image tokens. For Claude, an image costs about width x height / 750 tokens: a 512x512 frame is about 350 tokens, so a 64-frame review is about 22k input tokens. | Gemini tokens: about 258 per sampled frame plus 32 per second of audio at default resolution, billed at the Gemini plan's rate. |
| Runs headless on Linux | Yes (tested on our box, no GPU, no yt-dlp). | Yes, with a key. Not tested: no key on the box. |
| Runs on a Mac | Yes; `brew install python ffmpeg`. Apple Silicon is the author's verified platform. | Yes. |

Install for Claude Code: `/plugin marketplace add bradautomates/claude-video`
then `/plugin install watch@claude-video`. For Codex or other skill hosts:
`npx skills add bradautomates/claude-video -g --skill watch`. Without a plugin
host, a shallow clone works: run `python3 skills/watch/scripts/watch.py <clip> --engine local ...`.

### What it saw on the reference reel

We ran the local engine on Angel's first reference reel (a 32 s, 60 fps phone
screen recording of an Instagram reel; the character is small in a portrait frame).

| Run | Frames the agent saw | Anticipation | Pose hold | Hang time | Impact timing | Foot planting | Scarf overlap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Defaults, whole reel | 39 frames, about 1.2 per second | Key poses only | No | No | No | No | No |
| `--start 0:02 --end 0:06` | 8 frames (2 fps cap) | Wind-up visible | No: one frame lands in it | Apex visible | Smear seen, timing unknown | No | No |
| Cropped to the stage, slowed 8x, `--fps 2 --max-frames 64 --no-dedup` | 64 frames, 16 per source second | Yes: opposite wind-up, weapon raised over the head | Yes: about 9 consecutive samples (about 0.55 s) of the overhead hold | Yes: handstand vault over the hammer, 6 to 8 samples at the apex | Yes, to one sample (62 ms): smear trail appears on the contact sample, dust burst one sample later | Stance and wide base readable; centimetre-level sliding not measurable | Not readable at this size |
| Same, without `--no-dedup` | 54 of 64 frames | | **Lost**: the dropped duplicates were the hold frames | | | | |

Conclusions:

- **Can it see 2 to 3 frame holds?** Not at its defaults. At 2 fps the gap between
  samples is 500 ms; a 3-frame hold at 30 fps lasts 100 ms. Slow the clip by
  `source_fps / 2` (15x for a 30 fps render) and every rendered frame becomes a
  sample. Keep each review clip to one move (1 to 3 s source) so the frame count
  stays under about 90.
- **Timestamps** in the report are in slowed time; divide by the slowdown factor.
- **It judges the look, not the numbers.** Use it for silhouette, arcs, anticipation,
  holds, smears, overlap and effect sync. Use `anim_probe.gd` for foot slide and
  exact frame counts.
- **Make the subject big.** Render the test stage at 1024x1024 with the character
  filling half the frame, or pass `--resolution 1024`. Thin cloth needs it.
- **Gemini engine for a second opinion.** It is useful when the host model is weak
  at images, but it samples at 1 fps in static mode, so slow the clip 30x before
  sending it, and keep the key out of the repository (`~/.config/watch/.env`).

### Recording the clip

Build one test stage scene in the project (for example `tools/anim_stage.tscn`):
the game's own isometric camera angle, a neutral grid floor, the character,
and a script that plays one named move once and quits. Then:

```bash
# Angel's Mac (GPU, final look, Forward+)
godot --path . --write-movie /tmp/anim/hammer_leap_slam.avi --fixed-fps 30 \
  --resolution 1024x1024 res://tools/anim_stage.tscn -- --move=hammer_leap_slam

# Linux box without a GPU (motion and timing only; Compatibility renderer)
xvfb-run -a -s "-screen 0 1280x1024x24" godot --path . \
  --rendering-method gl_compatibility --rendering-driver opengl3 \
  --write-movie /tmp/anim/hammer_leap_slam.avi --fixed-fps 30 \
  --resolution 1024x1024 res://tools/anim_stage.tscn -- --move=hammer_leap_slam
```

Movie Maker renders every frame regardless of speed, so timing is exact. Record a
second camera from the side for leaps; isometric views hide height.
`CPUParticles3D` did not advance under Movie Maker headless on software GL, so
drive effects for recordings from script (timed meshes, decals or scripted
particles). After claude-video, tile its extracted frames into numbered contact
sheets; a hold shows as identical neighbours, a pop as a sudden jump.

### Ready-to-paste skill: the review loop

Save as `.claude/skills/anim-review/SKILL.md`. It assumes the watch skill is installed.

````markdown
---
name: anim-review
description: Watch and critique a rendered 3D animation clip against the animation checklist, then fix and re-render until it passes. Use after any animation change, or when asked whether an attack looks right.
---

# Animation review loop

## 1. Record
Render the move on the test stage with Movie Maker at 30 fps, 1024x1024, one
move per clip, plus a side view for leaps (see guide). On a machine without a
GPU, add --rendering-method gl_compatibility --rendering-driver opengl3 under
xvfb-run.

## 2. Prepare (never skip)
SLOW=15   # = render fps / 2, so every rendered frame is sampled
ffmpeg -y -i clip.avi -an -vf "setpts=${SLOW}*PTS" -r 30 -c:v libx264 -crf 18 clip_slow.mp4

## 3. Watch
python3 <watch-skill>/scripts/watch.py clip_slow.mp4 --engine local \
  --no-whisper --fps 2 --max-frames 120 --no-dedup --resolution 768 --out-dir /tmp/anim-review
Read every frame it lists, in order. Frame N corresponds to rendered frame N
(timestamps are slowed by $SLOW). Then tile the extracted frames into numbered
contact sheets (label each tile with its rendered frame number) and read the
sheets side by side; holds and pops are easier to see across a row than in
single frames.

## 4. Critique
Answer each item with PASS or FAIL, the frame numbers, and one sentence:
1. Anticipation: the body and weapon move opposite to the strike first; the
   wind-up lasts at least 1.5x the strike.
2. Hold: the wind-up pose holds for the sheet's hold frames (count them).
3. Strike: 2-6 frames from hold to contact; a smear or motion trail on the
   fast frames; the weapon tip follows an arc.
4. Contact: VFX, shake and the victim's hit reaction begin on the contact frame
   (name the frame); a short freeze (hit-stop) is visible.
5. Weight: hips drop on contact; the body overshoots and settles in recovery;
   nothing moves at constant speed.
6. Feet: planted feet stay put. Paste the RUNTIME foot-slide numbers measured
   after IK; anim_probe.gd does not see IK. The frames only confirm stance.
7. Leaps: ease into the apex, hang 3-6 frames, faster fall, squash on landing.
8. Overlap: scarf/cape lags and settles after the body stops.
9. Silhouette: the key poses read clearly from the game camera.
10. End of clip: no body pop on the last frame (root motion resets to zero
    when a clip ends).
11. Compared with the reference (if given): what is the single biggest gap?

## 5. Fix and repeat
Change the timing sheet or layer settings, never hand-edit poses, re-render,
re-run steps 2-4. Budget 2-5 rounds per move (demo build: smash 2, spin 2,
leap slam 3, death 5). Stop when all items pass or after 5 rounds; then post the
critique, probe JSON and a contact sheet
(ffmpeg -i clip.avi -vf "fps=30,scale=200:-1,tile=8x6" -frames:v 1 sheet.png)
for a human to judge.
````

### Limits, honestly

- **Frame rate.** Local engine: 2 fps cap, so slowing the clip is mandatory for
  timing. Gemini engine: 1 fps static sampling unless you slow the clip.
- **The model's eye.** The critique is only as good as the host model's frame
  reading. It reliably names poses, arcs, smears and effect timing; it guesses at
  subtle weight shifts and cannot measure centimetres. Pair it with the probe.
- **Cost.** Local reviews are host-model image tokens (about 20 to 40k tokens per
  move per round at 512 to 768 px). Three rounds on ten moves is roughly 1M tokens.
- **Keys.** The local engine needs none. The Gemini engine needs `GEMINI_API_KEY`;
  never commit it.
- **Licence.** MIT for the tool. It ships nothing into the game.
- **Not for real-time capture.** Movie Maker renders offline; use it, not screen
  recording, so frames are exact.

### Measuring without rendering: anim_probe.gd

```bash
godot --headless --script anim_probe.gd -- res://characters/hero.tscn hammer_leap_slam 30 \
  feet=foot.L,foot.R effector=hand.R contact_eps=0.02
```

It steps the clip at a fixed rate with no renderer and prints JSON: per-foot
planted frames and total slide, root travel, the effector's speed curve as a
text sparkline, low-speed runs (holds) and the peak-speed frame. On the Khronos
CesiumMan walk (an in-place cycle) it reports 0.6 to 0.9 m of foot slide, which is
correct: an in-place cycle slides unless playback speed matches body speed.
It reads bone poses directly, so IK and spring-bone modifiers are not included.
To verify a foot lock, measure foot slide at runtime, after IK, by logging
planted-foot world positions from the running stage scene.

## 5. Where the motion comes from, and how good it can get

Quality tiers relative to the reference reels: **A** = hand-keyed reference quality;
**B** = commercial indie, weighty and readable; **C** = serviceable, generic or floaty;
**D** = not shippable for hero moves.

| Source | What it is | Ceiling alone | Ceiling after this pipeline | Agent-drivable | Licence for emberswarm (CC0/MIT/OFL/CC-BY + owned generated output) |
| --- | --- | --- | --- | --- | --- |
| [KayKit Character Animations](https://kaylousberg.itch.io/kaykit-character-animations) | 161 humanoid clips incl. 1H/2H melee, dodges, spellcasting; Rig_Medium/Rig_Large; FBX/glTF | C | B for regular attacks | Yes (files) | CC0, OK |
| [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) | 250+ clips on one rig (locomotion, combat, parkour) | C | B | Yes | CC0 on the pack page, OK; check newer packs, which may be QAL |
| [Kenney Animated Characters](https://kenney.nl/assets/animated-characters-protagonists) | 10 characters, 10 animations, 4 body types, GLB | C- | C+ | Yes | CC0, OK |
| [Mixamo](https://www.mixamo.com) | Large mocap library plus auto-rigger | C (realistic, floaty for stylized) | B- | Web only, no API | Adobe terms: not one of the four licences; no raw-file redistribution. **Not OK** |
| Text-to-motion: [Meshy](https://www.meshy.ai) Text to Motion and animation presets, DeepMotion SayMotion, [Uthana](https://uthana.com), [NVIDIA Kimodo](https://github.com/nv-tlabs/kimodo) | Prompt to humanoid motion, trained on mocap | C- for attacks (no weapon contact, realistic timing, foot skate) | C+; useful for blocking idles and reactions | Yes (APIs; Kimodo self-hosted) | Meshy free output CC BY 4.0, OK with credit; owned paid-plan outputs OK (emberswarm, 2026-12-09). Tencent HY-Motion and HumanML3D-trained models (MoMask, MDM) are declined in this list: territorial ban or non-commercial training data |
| Video-to-motion: [Move One](https://move.ai), [Rokoko Vision](https://www.rokoko.com/pricing), [DeepMotion Animate 3D](https://www.deepmotion.com/animate-3d), [Plask](https://plask.ai) | Phone video of a person acting the move to FBX/BVH | C (jitter, contact errors) | B, A- for timing if the actor exaggerates and an agent retimes | Partly (APIs for DeepMotion, Move, Plask) | Owned output allowed (emberswarm, 2026-12-09); per-tool free-tier answer in section 7 |
| [Cascadeur](https://cascadeur.com) | Physics-assisted keyframing with AutoPosing, AutoPhysics, inbetweening | Human-dependent | A- to B+ with a person posing | No (desktop tool) | Free plan non-commercial; Indie ($19/month) under $100k revenue; paid-plan output yours: OK (2026-12-09) |
| Blender by agent ([blender-mcp](https://github.com/ahujasid/blender-mcp), bpy, NLA) | Agent writes keyframes and edits clips | D for poses from scratch | Excellent for retargeting, retiming, NLA assembly, adding cloth bones, baking and export | Yes | Tool is GPL; output is yours |

How to read this: **use libraries for 80% of moves, put human key poses into the
few hero attacks, and let agents do timing, layering, events and verification.**
Motion matching ([godot-motion-matching](https://github.com/GuilhermeGSousa/godot-motion-matching))
improves locomotion with large clip sets, but attacks are authored moves and do
not benefit.

## 6. Adding the principles in Godot

**Retiming (anticipation, holds, fast strikes).** [`anim_retime.gd`](3d-animation/anim_retime.gd)
remaps key times on a duplicate clip: `AnimRetime.insert_hold(anim, at, seconds)`
freezes the pose and shifts later keys, `AnimRetime.scale_segment(anim, t0, t1, 0.5)`
doubles the strike speed. Save the result with `ResourceSaver`. Retime in the
asset, not at runtime with `speed_scale`, so the probe and the method-track
frames see the final timing.

**Hit-stop.** Pause the attacker's and victim's `AnimationTree` (or set
`AnimationPlayer.speed_scale = 0`) for 3 to 6 frames, with a timer that ignores
time scale: `get_tree().create_timer(frames / 30.0, true, false, true)`. Avoid
`Engine.time_scale = 0`, which freezes the camera shake and UI too.

**Camera shake.** Trauma-based shake (Squirrel Eiserloh's GDC talk, in the main
list under game feel) started from the impact handler; decay over 0.2 to 0.4 s.

**Events.** Put one Call Method key on the contact frame
([track types](https://docs.godotengine.org/en/stable/tutorials/animation/animation_track_types.html)).
In an `AnimationTree`, a method key can fire from more than one clip during a
cross-fade, or be skipped by a seek, so guard the handler with a per-swing flag
and check it in a test. Keys inside the blend-in window (for example 0.12 s)
can be skipped, as the demo's death move showed for its start-of-clip key. Put
the contact event after the blend, or fire it from code.

**Root motion.** Set `root_motion_track` on the `AnimationTree` to the root
bone, then each physics frame:
`velocity = (global_basis * tree.get_root_motion_position()) / delta; move_and_slide()`.
The root bone must sit at foot level, which KayKit and Quaternius rigs allow
after retargeting.

Two root-motion traps from the demo:

- **End-of-clip reset.** The root-motion accumulator wraps to zero when a clip
  finishes, which pops the body by 0.3 to 1.4 m on the last frame. Skip the
  end frame, or hold the last position until the next clip takes over.
- **Drifting turns.** If you add per-frame `get_root_motion_position()` deltas
  while the root also rotates, the position drifts. Set position from the
  absolute accumulator instead.

**Procedural layers (Godot 4.6+), all `SkeletonModifier3D` children of the `Skeleton3D`:**

- `TwoBoneIK3D` per leg, with a pole node for the knee, enabled during the
  sheet's planted ranges to pin the foot. Stock clips can pivot a foot further
  than a leg reaches (42 cm in the demo's spin slash). Detect it by comparing
  the foot's distance from the hip with the leg length, and re-plant with a
  small step instead of letting the leg stretch. Deterministic. See
  [IK returns to Godot 4.6](https://godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/)
  and GodotPrompter's IK recipes (in the main list).
- `SpringBoneSimulator3D` on scarf, cape, hair and tails: one setting per chain
  (`root_bone`, `end_bone`), stiffness, drag and gravity, collision spheres for the
  body. The rig needs bones in the scarf; add them in Blender if the source rig
  has none. Do not scale the skeleton.
- `LookAtModifier3D` for head and chest aim at the target; `BoneTwistDisperser3D`
  and `LimitAngularVelocityModifier3D` to tidy twists and snaps.

**Procedural animation as a technique.** David Rosen's GDC 2014 talk
*An Indie Approach to Procedural Animation* shows how few keyframes plus
interpolation, physics and IK give fluid, responsive motion. It is the closest
match to what agents can do well.

## 7. Licence fit

emberswarm may ship CC0, MIT, OFL or CC-BY assets **plus** animation output we
generate and own from paid tools. Angel decided this on 2026-12-09. Two limits
apply to the second group:

- **The tool's terms must actually grant ownership.** Some only give a licence to
  use the output, or restrict it to compiled builds. Check the tool's terms for
  the plan you use before shipping, and record service, plan, date and prompt for
  each file in the credits manifest.
- **Free tiers often do not grant ownership.** Use a plan that does.

| Source | Status for emberswarm | Free tier grants ownership? |
| --- | --- | --- |
| KayKit (free tiers), Kenney, Quaternius packs marked CC0 (including UAL and Universal Base Characters) | OK (CC0). CC0 needs no credit; record source anyway. | n/a (the free packs are the product) |
| Khronos sample models (CesiumMan) | OK (CC-BY 4.0); fine for tests, credit if shipped. | n/a |
| [Meshy](https://www.meshy.ai) | OK. Paid plans: user-owned. Free plan: CC BY 4.0, so OK with credit ("Model created with Meshy - CC BY 4.0"). | Free plan output is **licensed** CC BY 4.0, not owned; still allowed under CC BY. |
| [Cascadeur](https://cascadeur.com) | OK for output made on Indie (up to US$100k/yr revenue) or Pro. Free-plan output is non-commercial: not OK. | **No**: free plan is non-commercial and exports CASC only. |
| [Rokoko](https://www.rokoko.com/pricing) Studio and Vision | OK: Rokoko's pricing page says exports can be used "in any of your projects, including commercial ones". We did not see an explicit ownership sentence; confirm before shipping a hero move. | Free Starter exists and the quoted wording is plan-neutral, but the free Vision allowance is 30 s/month. Treat as **unconfirmed** until the terms are read. |
| [DeepMotion](https://www.deepmotion.com/animate-3d) | Paid plans only: commercial use granted while subscribed to Starter and up. Output may be shipped inside a compiled build, not as raw files. | **No**: freemium is personal use only. |
| [Move One (Move AI)](https://move.ai) | **Question**: Move AI owns the output and grants you a royalty-free, sublicensable licence. That fits "commercial use" but not "we own it". The EULA also licences uploaded video to Move AI for training. | Unclear: public pricing page missing. Ask Angel whether "we hold a licence" counts. |
| [Plask](https://plask.ai) | OK for subscribers: "animations created by subscribers in Plask belong to the users themselves". | **No**: the Freemium tier (15 s/day) is not clearly covered; use Standard (USD 18/month, annual) or higher. |
| [Uthana](https://uthana.com) | OK for paid usage: "paid usage includes commercial use of generated outputs". | **No**: free-tier commercial rights are not granted. |
| [NVIDIA Kimodo](https://github.com/nv-tlabs/kimodo) | OK for the Kimodo-SOMA and G1 weights (NVIDIA Open Model License, commercial). Not a paid tool; we run it ourselves. | Yes, for SOMA/G1. **No** for the SMPLX variant (R&D only, research licence). |
| Mixamo | **Not OK**: Adobe terms, not a listed licence and not output we generated; no free redistribution of raw files (a public repo counts). | n/a |
| Quaternius packs under QAL | **Not OK**: QAL is a custom licence (commercial use fine, no redistribution as assets). | n/a |
| CMU mocap, Truebones | **Not OK**: custom terms. | n/a |
| HY-Motion, MoMask, MDM, T2M-GPT, Kimodo-SMPLX | **Not OK**: territorial ban, non-commercial training data or R&D-only weights (see DECLINED.md). | n/a |
| Tools (Godot, Blender, blender-mcp, claude-video, Cascadeur app) | Not shipped; their licences do not reach the game. | n/a |

The awesome-agent-gamedev list itself keeps its stricter commercial-use rules
for entries; this section is emberswarm's project rule.

## 8. Prompting and steering: what works

Patterns from people shipping agent-made games, and from the failures we saw:

- **Name a reference and the principle, not an adjective.** "Heavier" produces
  random changes. "Hold the overhead pose 8 frames at frame 14, strike in 4
  frames, hit-stop 4" produces the change you want.
- **Put timing in data.** A timing sheet per move turns taste into numbers an
  agent can change, a probe can check and a reviewer can diff.
- **Forbid the failure modes by name.** Linear interpolation on character
  bones, constant-speed motion, zero-frame holds, code-driven lunges on top of
  root motion, and VFX on timers instead of method tracks.
- **Give the agent eyes, then demand evidence.** "Done" means a pasted probe
  JSON and a frame-cited critique, not "should look better now".
- **Separate taste from mechanics.** A human approves hero key poses once;
  agents own everything measurable.
- **Use existing skills for the API layer.** GodotPrompter's `animation-system`
  skill (IK recipes for 4.6+) and the `godot-animation` skill in
  gamedev-skills/awesome-gamedev-agent-skills (headless AnimationTree state
  test) cover the node wiring, so your project skill can focus on feel. Both
  are in the main list.
- **Learn the vocabulary.** Jonathan Cooper's [Game Anim](https://www.gameanim.com/)
  (author of *Game Anim: Video Game Animation Explained*) explains game-specific
  animation (anticipation versus responsiveness, cancel windows, root motion)
  in terms you can paste into a skill.
