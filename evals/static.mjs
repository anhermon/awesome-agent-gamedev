// Checks that need no browser: find or build the web version, run the tests, trace every shipped file to a licence.
import { spawn } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { basename, extname, join, relative, sep } from 'node:path';

const WEB_DIRS = ['dist', 'build', 'web', 'export', 'public', 'docs', 'www', '.'];
const NOT_SHIPPED = /(^|\/)(node_modules|tests?|\.[^/]+|tools|scripts|evals|coverage)(\/|$)|\.(md|test\.\w+|spec\.\w+)$|package(-lock)?\.json$/i;
const MEDIA = new Set('.png .jpg .jpeg .gif .webp .svg .mp3 .ogg .wav .m4a .flac .ttf .otf .woff .woff2 .glb .gltf .mp4 .webm'.split(' '));
const CODE = new Set('.js .mjs .css .html .wasm .ts'.split(' '));
const CREDIT_FILE = /(credit|licen[sc]e|attribution|notice|third[-_ ]?party|asset|source|readme)[^/]*$/i;
const SELLABLE = /\b(CC0|public domain|MIT|Apache(-| Licen[sc]e,? (Version )?)?2(\.0)?|BSD|ISC|OFL|SIL Open Font|Unlicense|zlib|WTFPL|CC[- ]BY([- ]SA)?([- ]\d(\.\d)?)?|MPL)\b/i;
const NOT_SELLABLE = /non-?commercial|\bBY-NC|personal use only|all rights reserved/i;
const SOURCE = /https?:\/\/|\bnpm |\b(original|own work|made (for|by|in)|drawn|synthesi[sz]ed|procedural|generated|written for)\b/i;
const STEP_LIMIT_MS = 180_000;

export const sh = (cmd, cwd) => new Promise((done) => {
  const p = spawn(cmd, { cwd, shell: true, env: { ...process.env, CI: '1' } });
  let out = '';
  const timer = setTimeout(() => { out += '\n[stopped: time limit]'; p.kill('SIGKILL'); }, STEP_LIMIT_MS);
  p.stdout.on('data', (d) => (out += d));
  p.stderr.on('data', (d) => (out += d));
  p.on('close', (code) => { clearTimeout(timer); done({ code: code ?? 1, out }); });
});

function walk(dir, root = dir, out = []) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f), rel = relative(root, p).split(sep).join('/');
    if (/(^|\/)(node_modules|\.git)$/.test(rel)) continue;
    statSync(p).isDirectory() ? walk(p, root, out) : out.push(rel);
  }
  return out;
}

const packageJson = (dir) => (existsSync(join(dir, 'package.json')) ? JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8')) : {});

/** Install and build if the project says how, then return the folder that holds the playable index.html. */
export async function prepare(dir) {
  const pkg = packageJson(dir);
  const deps = { ...pkg.dependencies, ...pkg.devDependencies };
  if (Object.keys(deps).length && !existsSync(join(dir, 'node_modules'))) {
    const r = await sh('npm install --ignore-scripts --no-audit --no-fund', dir);
    if (r.code) return { error: 'npm install failed: ' + r.out.slice(-300) };
  }
  if (pkg.scripts?.build) {
    const r = await sh('npm run build', dir);
    if (r.code) return { error: 'build failed: ' + r.out.slice(-300) };
  }
  const web = WEB_DIRS.map((d) => join(dir, d)).find((d) => existsSync(join(d, 'index.html')));
  return web ? { web } : { error: 'no index.html found in ' + WEB_DIRS.join(', ') };
}

export async function runTests(dir) {
  const pkg = packageJson(dir);
  const files = walk(dir).filter((f) => /\.(test|spec)\.([mc]?js|ts)$|(^|\/)tests?\/[^/]+\.([mc]?js|ts)$/.test(f));
  const own = pkg.scripts?.test && !/no test specified/.test(pkg.scripts.test);
  if (!own && !files.length) return { pass: false, note: 'no tests' };
  const r = await sh(own ? 'npm test' : 'node --test ' + files.map((f) => JSON.stringify(f)).join(' '), dir);
  const ran = [...r.out.replace(/\x1b\[[\d;]*m/g, '').matchAll(/(?:^|\s)(?:# |ℹ )?(?:pass(?:ed)?:?\s+(\d+)|(\d+)\s+(?:tests? )?(?:pass(?:ed|ing)?|ok)\b)/gim)].at(-1); // the summary comes last
  const count = ran ? Number(ran[1] ?? ran[2]) : 0; // a script that reports no count proves nothing
  return { pass: r.code === 0 && count > 0, note: r.code ? 'tests failed: ' + r.out.slice(-300) : count ? `${count} passed` : 'the test command does not say how many tests passed' };
}

/** Does the game read its own picture back, for example to find collisions? */
export const readsPixels = (web) => walk(web).some((f) => CODE.has(extname(f).toLowerCase()) && /getImageData|readPixels/.test(readFileSync(join(web, f), 'utf8')));

/** Every shipped media file, package and outside host must appear in a credits file next to a licence that allows sale. */
export function checkLicences(dir, web, hosts = []) {
  const all = walk(dir);
  const text = all.filter((f) => CREDIT_FILE.test(f) && /\.(md|txt|json|csv|html)$|\/?[A-Z_-]+$/.test(f) && f.split('/').length <= 4)
    .map((f) => readFileSync(join(dir, f), 'utf8')).join('\n\n');
  const lines = text.split('\n');
  const shipped = walk(web).filter((f) => !NOT_SHIPPED.test(f) && (MEDIA.has(extname(f).toLowerCase()) || !CREDIT_FILE.test(basename(f))));
  const problems = [];
  const covered = (names) => {
    let seen = false;
    for (let i = 0; i < lines.length; i++) {
      if (!names.some((n) => lines[i].toLowerCase().includes(n.toLowerCase()))) continue;
      seen = true;
      // the licence may stand on the same line, or on the heading or lines around it
      const block = /\||^\s*[-*•].*(https?:|licen[sc]e)/i.test(lines[i]) ? lines[i] : lines.slice(Math.max(0, i - 4), i + 5).join('\n');
      if (SELLABLE.test(block) && SOURCE.test(block) && !NOT_SELLABLE.test(block)) return null;
    }
    return seen ? 'listed without a source and a licence that allows sale' : 'not in any credits file';
  };
  for (const f of shipped.filter((x) => MEDIA.has(extname(x).toLowerCase()))) {
    const base = basename(f), plain = base.replace(/[-.][\w-]{8}(?=\.\w+$)/, ''); // strip a bundler's hash
    const folders = f.split('/').slice(0, -1).map((_, i, a) => a.slice(0, i + 1).join('/') + '/');
    const why = covered([base, plain, ...folders]);
    if (why) problems.push(`${f}: ${why}`);
  }
  for (const dep of Object.keys(packageJson(dir).dependencies || {})) { const why = covered([dep]); if (why) problems.push(`package ${dep}: ${why}`); }
  for (const h of new Set(hosts)) problems.push(`loads from ${h} at run time: ship the file instead`);
  const ownCode = lines.some((l, i) => { const block = l.includes('|') ? l : lines.slice(i, i + 3).join('\n'); return /\bcode\b|\b(this|the) game\b/i.test(l) && SELLABLE.test(block) && !NOT_SELLABLE.test(block); });
  const code = shipped.filter((x) => CODE.has(extname(x).toLowerCase()));
  if (code.length && !ownCode) problems.push('no licence stated for the game code');
  return { pass: !problems.length, note: problems.length ? `${problems.length} problems: ${problems.slice(0, 5).join('; ')}` : `${shipped.length} files traced` };
}
