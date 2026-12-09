# anim-demo: what the 3D animation guide's pipeline reaches

Raw stock clip and pipeline version side by side, same isometric orthographic camera, grey stage.
Godot 4.7.2, Compatibility renderer, Movie Maker at 30 fps, under Xvfb on the GPU-less box.

- Output: `out-clips/{overhead_smash,spin_slash,leap_slam,death}.mp4` (1280x720 H.264; each plays at full speed, then at 0.5x)
  and `out-clips/reel_all_moves.mp4`
- Assets: KayKit Character Pack: Adventurers 1.0 (Barbarian, Knight; the rigs, 2H axe and clips are from the same pack). CC0 1.0, `assets/kaykit/LICENSE.txt`.
  The red cape is a 5-bone chain plus a skinned ribbon added in code (`scripts/scarf.gd`). It replaces the pack's rigid cape.
- Timing sheets: `data/anim_timing.json`. Pipeline: `scripts/pipeline.gd` (uses the guide's `tools/anim_retime.gd`).
  Stage, root motion, foot IK, events: `scripts/stage.gd`. Effects: `scripts/fx.gd`.
- Re-render one move: `./render.sh MOVE raw|pipe work/x.avi [--metrics=work/x.json]`.
  Then `./verify.sh MOVE ROUND` runs the probe and claude-video, and `./compose.sh` builds the side-by-side clip.
- Verification evidence: `verify/<move>_r<N>/` holds probe.json, runtime.json (foot slide measured after IK) and the claude-video report.
  The frame sheets `review_*.jpg` show the frames claude-video extracted, numbered by rendered frame.

## Review rounds (claude-video local, 15x slowdown, --no-dedup, plus anim_probe.gd and runtime IK metrics)
| move | reviews until pass | what the review flagged and how it was fixed |
| --- | --- | --- |
| overhead_smash | 2 (+1 re-check after the end-pop fix) | R1: lean-back too subtle (chest -24 -> -32 deg); a dark blob turned out to be the character's own shadow (false alarm); FX made shadow-free. R2 pass. |
| spin_slash | 2 (+1 re-check) | R1: planted feet slid 9-11 cm. Cause 1: root motion was applied incrementally, so position drifted under root rotation; switched to the absolute accumulator. Cause 2: the stock clip pivots a foot 42 cm, more than a leg can reach, so the foot now re-plants (a small step). R2: 0 cm, pass. |
| leap_slam | 3 (+1 re-check) | R1: leap height didn't read and the dust was cut off by the frame edge (apex 1.0 -> 1.44 m, camera reframed). R2: dust still clipped (reframed again). R3 pass. |
| death | 5 | R1: no hit flash, no settle after landing (added a bounce). R2: the start-of-clip method key never fired; keys inside the 0.12 s blend-in were skipped, fixed with blend 0. R3/R4: body popped 0.3-1.4 m on the last frame because the root-motion accumulator wraps to 0 when a clip ends (this also affected every move); fixed. R5 pass. |
