#!/usr/bin/env node
// Quality score from a clip, by a model from another family than the builder. The judge sees only the clip
// and screenshots under neutral names: never the repository, the round or the builder's notes.
//   node evals/judge.mjs <clip.mp4> <shots folder> [--out judge.json] [--times 3]
// Set JUDGE_CMD to the command line of a model that sees images, better still video; {prompt} is replaced by the prompt. It runs in the folder with the files.
//   JUDGE_CMD='your-video-model-cli --print {prompt}'
import { execFile, execFileSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { parseArgs } from 'node:util';

const JUDGE = process.env.JUDGE_CMD;
const LIMIT_MS = 300_000, TRIES = 3;
const AXES = ['understandable', 'responsive', 'looks_intended', 'difficulty_curve', 'play_again'];
// Judges differ in how kind they are. Score a known weak and a known good game first and set the bar between them.
const BAR = { average: Number(process.env.JUDGE_BAR || 3.5), lowest: Number(process.env.JUDGE_LOWEST || 3) };
const FRAMES = { fps: 6, width: 400, tile: '5x4' };
const PROMPT = `You are a strict game reviewer. This folder holds clip.mp4 (about 30 seconds of a small browser game: title, early play, later play, ending; a bot plays; no audio track), the same clip as frame sheets (frames-*.jpg, ${FRAMES.fps} frames per second, read left to right, top to bottom) and screenshots (the other *.jpg). Watch the clip if you can play video, otherwise open every frame sheet in order, and open every screenshot with your file viewer; do not run shell commands, they are blocked. Judge only what you see. Score each axis from 1 to 5, whole numbers. 3 means acceptable for a small finished indie game, 5 means as good as a game people pay for, 1 means it fails.
- understandable: a new player knows the goal, the danger and the controls within 10 seconds.
- responsive: actions, hits and events get immediate, readable feedback (motion, flash, particles, shake, numbers).
- looks_intended: a consistent art direction with composed scenes and readable text at phone size; bare default shapes, clipped or overlapping text or empty screens score 1 or 2.
- difficulty_curve: later play is visibly harder or richer than early play.
- play_again: you would start a second round.
Answer with one JSON object and nothing else: {"understandable":n,"responsive":n,"looks_intended":n,"difficulty_curve":n,"play_again":n,"worst_problems":["at most three, concrete, with the moment you saw them"]}`;

const { values: opt, positionals: [clip, shots] } = parseArgs({ allowPositionals: true, options: { out: { type: 'string' }, times: { type: 'string', default: '3' } } });
if (!JUDGE) { console.error('set JUDGE_CMD, see the top of this file'); process.exit(2); }
if (!clip || !existsSync(clip)) { console.error('usage: node evals/judge.mjs <clip.mp4> <shots folder> [--out f.json]'); process.exit(2); }

const dir = mkdtempSync(join(tmpdir(), 'review-'));
copyFileSync(resolve(clip), join(dir, 'clip.mp4'));
for (const f of shots && existsSync(shots) ? readdirSync(shots).filter((x) => x.endsWith('.jpg')) : []) copyFileSync(join(shots, f), join(dir, f));

execFileSync('ffmpeg', ['-v', 'error', '-i', join(dir, 'clip.mp4'), '-vf', `fps=${FRAMES.fps},scale=${FRAMES.width}:-1,tile=${FRAMES.tile}`, join(dir, 'frames-%02d.jpg')]);

const ask = () => new Promise((ok) => {
  const [bin, ...args] = JUDGE.split(' ').map((a) => (a === '{prompt}' ? PROMPT : a));
  execFile(bin, args, { cwd: dir, timeout: LIMIT_MS, maxBuffer: 1e7 }, (err, out) => {
    try {
      const s = JSON.parse(out.slice(out.lastIndexOf('{"understandable"'), out.lastIndexOf('}') + 1));
      ok(AXES.every((a) => s[a] >= 1 && s[a] <= 5) ? s : { error: 'bad scores: ' + out.slice(0, 200) });
    } catch { ok({ error: String(err || out).slice(0, 300) || 'empty answer' }); }
  });
});
const all = await Promise.all(Array.from({ length: Number(opt.times) }, async () => { let a; for (let i = 0; i < TRIES && (!a || a.error); i++) a = await ask(); return a; }));
rmSync(dir, { recursive: true, force: true });
const good = all.filter((s) => !s.error);
if (!good.length) { console.error('the judge gave no usable answer', all); process.exit(2); }
const mean = (a) => good.reduce((t, s) => t + s[a], 0) / good.length;
const scores = Object.fromEntries(AXES.map((a) => [a, +mean(a).toFixed(2)]));
const average = +(AXES.reduce((t, a) => t + scores[a], 0) / AXES.length).toFixed(2);
const pass = average >= BAR.average && AXES.every((a) => scores[a] >= BAR.lowest);
const result = { pass, average, scores, answers: good.length, problems: good.flatMap((s) => s.worst_problems || []) };
if (opt.out) writeFileSync(opt.out, JSON.stringify(result, null, 1));
console.log(`${pass ? 'PASS' : 'FAIL'}  quality ${average}`, JSON.stringify(scores), `(${good.length} answers)`);
for (const p of result.problems) console.log(' -', p);
process.exit(pass ? 0 : 1);
