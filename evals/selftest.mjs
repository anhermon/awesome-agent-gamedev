#!/usr/bin/env node
// Proves the grader: the fixture passes every hard check, and each planted defect fails the check it should.
import { execFile } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const AT_ONCE = 3, MAX_ROUND_S = '30';
// check that must fail: [text in the fixture, its broken replacement]
const DEFECTS = {
  loads_clean: ["let phase = 'title'", "console.error('boom'); let phase = 'title'"],
  title_to_play: ["let phase = 'title', s", "let phase = 'menu', s"],
  bot_can_win: ['s.got++; beep();', 'beep();'],
  bot_can_lose: ['else s.missed++;', ''],
  restart: ["if (e.key === 'Enter') {", "if (e.key === 'Enter' && phase === 'title') {"],
  same_seed_same_result: ['rng = seed;', 'rng = 1 + Math.floor(Math.random() * 1e9);'],
  sound: ['o.connect(audio.destination);', ''],
  keyboard: ['else keys[e.key] = true;', ''],
  touch: ['else s.x = e.touches[0].clientX;', ''],
  licences: null,
  tests: null,
};
const work = mkdtempSync(join(tmpdir(), 'grade-selftest-'));
let bad = 0;

function grade(name, dir) {
  const out = join(work, name + '.json');
  return new Promise((ok) => execFile('node', [join(here, 'grade.mjs'), dir, '--out', out, '--max-round', MAX_ROUND_S], (err, stdout) => {
    try { ok(JSON.parse(readFileSync(out)).checks); } catch { ok({ crashed: { pass: false, note: String(err) + stdout } }); }
  }));
}
async function one(name) {
  const dir = join(work, name);
  cpSync(join(here, 'fixture'), dir, { recursive: true });
  const page = join(dir, 'index.html');
  if (DEFECTS[name]) {
    const [find, put] = DEFECTS[name], html = readFileSync(page, 'utf8');
    if (!html.includes(find)) throw new Error(`fixture changed, defect "${name}" no longer applies`);
    writeFileSync(page, html.replace(find, put));
  }
  if (name === 'licences') writeFileSync(join(dir, 'theme.mp3'), 'x');
  if (name === 'tests') writeFileSync(join(dir, 'tests/fixture.test.mjs'), "import test from 'node:test'; test('t', () => { throw new Error('no'); });");
  const checks = await grade(name, dir);
  const failed = Object.keys(checks).filter((c) => !checks[c].pass);
  const good = name === 'good' ? !failed.length : failed.includes(name);
  if (!good) bad++;
  console.log(`${good ? 'ok ' : 'BAD'} ${name}: failed [${failed.join(', ')}]${good ? '' : ' ' + JSON.stringify(checks)}`);
}
const names = ['good', ...Object.keys(DEFECTS)];
await Promise.all(Array.from({ length: AT_ONCE }, async () => { while (names.length) await one(names.shift()); }));
rmSync(work, { recursive: true, force: true });
process.exit(bad ? 1 : 0);
