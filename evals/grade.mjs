#!/usr/bin/env node
// Is this a finished game? Hard checks for a small browser game, pass or fail, exit code 0 only if all pass.
//   node evals/grade.mjs <game folder> [--out result.json] [--shots folder] [--clip clip.mp4 [--fps 30] [--phone]] [--adapter adapter.mjs]
// The game exposes a read-only hook (see FACTORY.md, step 3). The bot answers "which keys now?"; this script presses them.
import { createServer } from 'node:http';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { dirname, extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { DESKTOP, PHONE, keyInit, launch, sleep } from './cdp.mjs';
import { checkLicences, prepare, readsPixels, runTests } from './static.mjs';

const REAL_PLAY_S = 8, RESTART_IDLE_S = 1, RESTART_MAX_TIME_S = 4;
const WIN_SEEDS = [1, 2, 3], INPUT_RANDOM = 7;
const TITLE_SETTLE_S = 1, START_TRIES = 6, START_GAP_S = 0.5;
const AUDIBLE = 0.001;
const KEYS = [' ', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'a', 'd', 'w', 's'];
const KEY_HOLD_S = 0.3;
const CLIP = { title: 2, early: 14, middle: 8, end: 6, middleAt: 0.6 };
const OVER = ['won', 'lost'];
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.wasm': 'application/wasm', '.woff2': 'font/woff2' };
const here = dirname(fileURLToPath(import.meta.url));

const { values: opt, positionals } = parseArgs({ allowPositionals: true, options: { out: { type: 'string' }, shots: { type: 'string' }, clip: { type: 'string' }, adapter: { type: 'string' }, fps: { type: 'string', default: '30' }, phone: { type: 'boolean' }, bot: { type: 'string', default: 'win' }, 'max-round': { type: 'string', default: '420' } } });
if (!positionals[0]) { console.error('usage: node evals/grade.mjs <game folder> [--out f.json] [--shots dir] [--clip f.mp4 [--bot lose]] [--adapter f.mjs]'); process.exit(2); }
const FPS = Number(opt.fps);
const MAX_ROUND_S = Number(opt['max-round']); // game time, not waiting time
const gameDir = resolve(positionals[0]);
const adapter = opt.adapter ? (await import(pathToFileURL(resolve(opt.adapter)))).default : {};

function serve(root) {
  const server = createServer((req, res) => {
    const rel = normalize(decodeURIComponent(req.url.split('?')[0])).replace(/^(\.\.[/\\])+/, '');
    const file = join(root, rel.endsWith('/') ? rel + 'index.html' : rel);
    if (!file.startsWith(root) || !existsSync(file)) { res.writeHead(404).end(); return; }
    let body = readFileSync(file);
    for (const r of adapter.replace || []) if (file.endsWith(r.file)) body = body.toString().replaceAll(r.find, r.with);
    res.writeHead(200, { 'content-type': MIME[extname(file)] || 'application/octet-stream', 'cache-control': 'no-store' }).end(body);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok({ base: `http://127.0.0.1:${server.address().port}/`, close: () => server.close() })));
}

const checks = {}, info = {}, errors = new Set(), hosts = [];
const set = (name, pass, note = '') => { checks[name] = { pass: !!pass, note: String(note).slice(0, 600) }; };

const started = Date.now();
const built = await prepare(gameDir);
const testsDone = runTests(gameDir);
let clipSource = null, winKnown;
const winDone = new Promise((r) => { winKnown = r; });

if (built.error) {
  for (const n of ['loads_clean', 'title_to_play', 'bot_can_win', 'bot_can_lose', 'restart', 'same_seed_same_result', 'sound', 'keyboard', 'touch']) set(n, false, built.error);
  set('licences', false, built.error);
} else {
  const mustPaint = readsPixels(built.web);
  const server = await serve(built.web);
  const browser = await launch();
  const keyTable = Object.fromEntries([...'abcdefghijklmnopqrstuvwxyz0123456789 ', ...KEYS, 'Enter', 'Escape', 'Shift'].map((k) => [k, keyInit(k)]));
  const inpage = readFileSync(join(here, 'inpage.js'), 'utf8');

  async function open({ seed = 1, virtual = true, view = DESKTOP, random = 0, paint = true } = {}) {
    const cfg = JSON.stringify({ virtual, random, paint, keyTable });
    const page = await browser.newPage({ view, preload: [inpage.replace('(() => {', `(() => { const cfg = ${cfg};`), adapter.probe || ''] });
    await page.goto(server.base + (adapter.query ? adapter.query(seed) : `?seed=${seed}`));
    page.wait = (s) => (virtual ? page.eval(`__grade.run({ seconds: ${s} }).then(() => 1)`) : sleep(s * 1000));
    page.phase = () => page.eval('__grade.phase()');
    page.play = (o) => page.eval(`__grade.run(${JSON.stringify(o)})`);
    await page.wait(TITLE_SETTLE_S);
    page.first = await page.phase();
    page.done = async () => {
      page.errors.forEach((e) => errors.add(e));
      for (const r of page.requests) if (/^https?:/.test(r) && !r.startsWith(server.base)) hosts.push(new URL(r).host);
      await page.close();
    };
    return page;
  }
  /** Get from the title (or an end screen) into play with real key presses or real taps. */
  async function begin(page, how) {
    for (let i = 0; i < START_TRIES; i++) {
      if (how === 'touch') {
        const at = await page.eval(`(() => {
          const says = (e) => /start|play|begin|again|retry|restart|continue|new game|tap|touch/i.test(e.textContent + e.id) && e.getClientRects().length;
          const el = [...document.querySelectorAll('button,a,[role=button],[data-start]')].find(says) || [...document.querySelectorAll('body *')].filter((e) => !e.children.length && e.tagName !== 'SCRIPT').find(says);
          const r = el?.getBoundingClientRect(); return r ? [r.x + r.width / 2, r.y + r.height / 2] : [innerWidth / 2, innerHeight / 2]; })()`);
        await page.touch('touchStart', ...at); await page.wait(0.05); await page.touch('touchEnd');
      } else {
        const keys = adapter.startKeys || ['Enter', ' ', 'r'];
        const k = keys[i % keys.length];
        await page.key(k, 'keyDown'); await page.wait(0.05); await page.key(k, 'keyUp');
      }
      await page.wait(START_GAP_S);
      if ((await page.phase()) === 'playing') return true;
    }
    return false;
  }
  const shot = async (page, name) => { if (opt.shots) { mkdirSync(opt.shots, { recursive: true }); writeFileSync(join(opt.shots, name + '.jpg'), await page.shot()); } };

  async function winRound(seed) {
    const page = await open({ seed, paint: mustPaint });
    const ok = await begin(page, 'key');
    const r = ok ? await page.play({ policy: 'win', seconds: MAX_ROUND_S, until: OVER }) : { phase: await page.phase(), seconds: 0, trace: [] };
    await page.done();
    return { ...r, seed, ok };
  }
  async function winAndRepeat() {
    let r;
    for (const seed of WIN_SEEDS) { r = await winRound(seed); info.win_tries = seed; if (r.phase === 'won' || !r.ok) break; }
    set('bot_can_win', r.phase === 'won' && !r.tampered, r.tampered ? 'the bot changed the game state' : `${r.phase} after ${r.seconds} s of game time, seed ${r.seed}`);
    info.win_seconds = r.seconds;
    clipSource = r;
    winKnown();
    const again = await winRound(r.seed);
    const at = r.trace.findIndex((t, i) => t !== again.trace[i]);
    const same = r.ok && r.trace[0] !== null && at < 0 && r.last === again.last && r.phase === again.phase;
    set('same_seed_same_result', same, same ? `identical over ${r.trace.length} samples` : !r.ok ? 'never reached play' : r.trace[0] === null ? 'no state to compare' : `differs from second ${at}`);
  }
  async function loseAndRestart() {
    const page = await open();
    set('title_to_play', page.first === 'title' && (await begin(page, 'key')), `first phase: ${page.first}, then: ${await page.phase()}`);
    const r = await page.play({ policy: 'lose', seconds: MAX_ROUND_S, until: OVER });
    set('bot_can_lose', r.phase === 'lost' && !r.tampered, `${r.phase} after ${r.seconds} s of game time`);
    info.lose_seconds = r.seconds;
    await page.wait(1.5);
    await shot(page, 'end');
    const back = OVER.includes(r.phase) && (await begin(page, 'key'));
    if (back) await page.wait(RESTART_IDLE_S);
    const time = back ? await page.eval('(window.__probe || window.__game).snapshot().time ?? null') : null;
    set('restart', back && (await page.phase()) === 'playing' && time !== null && time < RESTART_MAX_TIME_S, back ? `playing again, round time ${time} s` : 'did not get back into play');
    await page.done();
  }
  async function inputMatters(how) {
    const view = how === 'touch' ? PHONE : DESKTOP;
    const one = async (act) => {
      const page = await open({ view, random: INPUT_RANDOM });
      if (!(await begin(page, how))) { const p = await page.phase(); await page.done(); return { fail: `could not start by ${how}, phase ${p}` }; }
      if (act) await shot(page, how === 'touch' ? 'phone' : 'desktop');
      const snaps = [];
      const { width: w, height: h } = view;
      if (how === 'key') for (const k of adapter.keys || KEYS) {
        if (act) await page.key(k, 'keyDown');
        await page.wait(KEY_HOLD_S);
        if (act) await page.key(k, 'keyUp');
        snaps.push(await page.eval("__grade.phase() === 'playing' ? __grade.snap() : null"));
      } else for (const [x, y] of [[0.15, 0.5], [0.85, 0.5], [0.5, 0.2], [0.5, 0.85], [0.2, 0.9], [0.8, 0.9]]) {
        if (act) await page.touch('touchStart', w / 2, h / 2);
        await page.wait(0.05);
        if (act) await page.touch('touchMove', w * x, h * y);
        await page.wait(KEY_HOLD_S);
        if (act) { await page.touch('touchEnd'); await page.touch('touchStart', w * x, h * y); }
        await page.wait(KEY_HOLD_S);
        if (act) await page.touch('touchEnd');
        snaps.push(await page.eval("__grade.phase() === 'playing' ? __grade.snap() : null"));
      }
      if (act && how === 'touch') await shot(page, 'phone-playing');
      await page.done();
      return { snaps };
    };
    const [a, b] = await Promise.all([one(true), one(false)]);
    const name = how === 'touch' ? 'touch' : 'keyboard';
    if (a.fail || b.fail) return set(name, false, a.fail || b.fail);
    const changed = a.snaps.filter((s, i) => s !== null && b.snaps[i] !== null && s !== b.snaps[i]).length;
    set(name, changed > 0, `input changed the game in ${changed} of ${a.snaps.length} samples`);
  }
  async function realTime() {
    const page = await open({ virtual: false });
    await shot(page, 'title');
    const ok = await begin(page, 'key');
    let loud = 0;
    const meter = (async () => { for (let i = 0; i < REAL_PLAY_S * 10; i++) { await sleep(100); loud = Math.max(loud, await page.eval('__grade.peak()')); } })();
    if (ok && (await page.eval('__grade.hasBot("win")'))) await page.play({ policy: 'win', seconds: REAL_PLAY_S, until: OVER });
    await meter;
    await shot(page, 'playing');
    set('sound', loud > AUDIBLE, `peak level ${loud.toFixed(3)} in ${REAL_PLAY_S} s of play`);
    await page.done();
  }
  /** 30 seconds: title, the first moments, a later stretch, the ending. Rendered frame by frame, so it is smooth on any machine. */
  async function clip() {
    const total = opt.bot === 'win' && clipSource?.phase ? clipSource.seconds : 0; // a losing round is short: filmed in one go
    const page = await open({ seed: clipSource?.seed || 1, view: opt.phone ? PHONE : DESKTOP });
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '23', opt.clip]);
    const ended = new Promise((r) => { ff.on('close', r); ff.on('error', () => r(-1)); });
    ff.stdin.on('error', () => {});
    let at = 0;
    const roll = async (seconds, film) => {
      const policy = (await page.phase()) === 'playing' && (await page.eval(`__grade.hasBot(${JSON.stringify(opt.bot)})`)) ? opt.bot : null;
      if (!film) { at += seconds; if (seconds > 0) await page.play({ policy, seconds, until: OVER }); return; }
      for (let i = 0; i < seconds * FPS; i++) {
        await page.eval(`__grade.film(${JSON.stringify(policy)}, ${1000 / FPS})`);
        ff.stdin.write(await page.shot(75));
      }
      at += seconds;
    };
    await roll(CLIP.title, true);
    at = 0;
    await begin(page, 'key');
    await roll(CLIP.early, true);
    const long = total > CLIP.early + CLIP.middle + CLIP.end; // a short round is filmed in one go
    if (long) {
      await roll(Math.max(0, total * CLIP.middleAt - at), false);
      await roll(Math.min(CLIP.middle, total - at), true);
      await roll(Math.max(0, total - CLIP.end / 2 - at), false);
    }
    await roll(long ? CLIP.end : CLIP.middle + CLIP.end, true);
    ff.stdin.end();
    info.clip = (await ended) === 0 ? opt.clip : 'ffmpeg failed or missing';
    await page.done();
  }

  const guarded = async (names, job) => { try { await job(); } catch (e) { for (const n of names) if (!checks[n]) set(n, false, 'check could not run: ' + e.message); } };
  const filmed = winDone.then(() => opt.clip && guarded([], clip));
  await Promise.all([
    guarded(['bot_can_win', 'same_seed_same_result'], winAndRepeat).then(winKnown),
    guarded(['title_to_play', 'bot_can_lose', 'restart'], loseAndRestart),
    guarded(['keyboard'], () => inputMatters('key')),
    guarded(['touch'], () => inputMatters('touch')),
  ]);
  await guarded(['sound'], realTime); // after the others: it runs on the real clock
  await filmed;
  set('loads_clean', !errors.size, errors.size ? [...errors].slice(0, 4).join(' | ') : 'no console errors');
  const lic = checkLicences(gameDir, built.web, hosts);
  set('licences', lic.pass, lic.note);
  await browser.close();
  server.close();
}
const t = await testsDone;
set('tests', t.pass, t.note);

info.grader_seconds = Math.round((Date.now() - started) / 1000);
const passed = Object.values(checks).filter((c) => c.pass).length;
for (const [n, c] of Object.entries(checks)) console.log(`${c.pass ? 'PASS' : 'FAIL'}  ${n.padEnd(22)} ${c.note}`);
console.log(`${passed}/${Object.keys(checks).length} hard checks passed in ${info.grader_seconds} s`, JSON.stringify(info));
if (opt.out) writeFileSync(opt.out, JSON.stringify({ passed, total: Object.keys(checks).length, checks, info }, null, 1));
process.exit(passed === Object.keys(checks).length ? 0 : 1);
