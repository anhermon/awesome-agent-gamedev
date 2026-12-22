// Minimal Chrome DevTools client: no dependencies, needs Node 22+ and a Chrome or Chromium.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CHROMES = [
  process.env.CHROME,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
];
const START_TIMEOUT_MS = 30_000;
const INTERRUPTED = 130;
const CALL_TIMEOUT_MS = 120_000;
const IGNORED_ERRORS = /favicon\.ico/;
const BROWSER_ADVICE = 'intervention'; // Chrome commenting on listeners, not the game failing

export const DESKTOP = { width: 1280, height: 720, mobile: false };
export const PHONE = { width: 390, height: 844, mobile: true };
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function launch() {
  const bin = CHROMES.find((p) => p && existsSync(p));
  if (!bin) throw new Error('No Chrome found: set CHROME=/path/to/chrome');
  const profile = mkdtempSync(join(tmpdir(), 'game-grade-'));
  const proc = spawn(bin, [
    '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--mute-audio', '--no-first-run',
    '--disable-gpu', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', 'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'] });
  // An interrupted grader must not leave a browser running.
  process.on('exit', () => {
    proc.kill('SIGKILL');
    try { rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* leftovers in the temp folder are harmless */ }
  });
  for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(signal, () => process.exit(INTERRUPTED));
  const url = await new Promise((ok, bad) => {
    let err = '';
    const timer = setTimeout(() => bad(new Error('Chrome did not start: ' + err.slice(-400))), START_TIMEOUT_MS);
    proc.stderr.on('data', (d) => {
      err += d;
      const m = err.match(/ws:\/\/\S+/);
      if (m) { clearTimeout(timer); ok(m[0]); }
    });
    proc.on('exit', () => bad(new Error('Chrome exited: ' + err.slice(-400))));
  });
  const ws = new WebSocket(url);
  await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = bad; });
  const waiting = new Map(), listeners = new Map();
  let nextId = 0;
  ws.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    if (m.id) {
      const w = waiting.get(m.id);
      waiting.delete(m.id);
      if (w) m.error ? w.bad(new Error(m.error.message)) : w.ok(m.result);
    } else listeners.get(m.sessionId)?.(m.method, m.params);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, bad) => {
    const id = ++nextId;
    const timer = setTimeout(() => { waiting.delete(id); bad(new Error(`${method} timed out`)); }, CALL_TIMEOUT_MS);
    waiting.set(id, { ok: (v) => { clearTimeout(timer); ok(v); }, bad: (e) => { clearTimeout(timer); bad(e); } });
    ws.send(JSON.stringify({ id, method, params, sessionId }));
  });

  async function newPage({ view = DESKTOP, preload = [] } = {}) {
    const { browserContextId } = await send('Target.createBrowserContext');
    const { targetId } = await send('Target.createTarget', { url: 'about:blank', browserContextId, width: view.width, height: view.height });
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
    const call = (method, params) => send(method, params, sessionId);
    const page = { errors: [], requests: [], pending: 0, call };
    const fail = (text) => { if (!IGNORED_ERRORS.test(text)) page.errors.push(text.slice(0, 300)); };
    listeners.set(sessionId, (method, p) => {
      if (method === 'Runtime.exceptionThrown') fail(p.exceptionDetails.exception?.description || p.exceptionDetails.text);
      if (method === 'Runtime.consoleAPICalled' && p.type === 'error') fail(p.args.map((a) => a.value ?? a.description).join(' '));
      if (method === 'Log.entryAdded' && p.entry.level === 'error' && p.entry.source !== BROWSER_ADVICE) fail(`${p.entry.text} ${p.entry.url || ''}`);
      if (method === 'Network.requestWillBeSent') { page.requests.push(p.request.url); page.pending++; }
      if (method === 'Network.loadingFinished' || method === 'Network.loadingFailed') page.pending--;
    });
    await Promise.all(['Runtime', 'Page', 'Log', 'Network'].map((d) => call(`${d}.enable`)));
    await call('Emulation.setFocusEmulationEnabled', { enabled: true });
    await call('Emulation.setDeviceMetricsOverride', { width: view.width, height: view.height, deviceScaleFactor: 1, mobile: view.mobile });
    if (view.mobile) await call('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 2 });
    for (const source of preload) await call('Page.addScriptToEvaluateOnNewDocument', { source });
    page.eval = async (expression) => {
      const r = await call('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, userGesture: false });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
      return r.result.value;
    };
    page.goto = async (to, idleMs = 300, maxMs = 15_000) => {
      await call('Page.navigate', { url: to });
      const end = Date.now() + maxMs;
      let quiet = Date.now();
      while (Date.now() < end) {
        await sleep(50);
        const ready = await page.eval('document.readyState').catch(() => '');
        if (page.pending > 0 || ready !== 'complete') quiet = Date.now();
        else if (Date.now() - quiet > idleMs) return;
      }
    };
    page.key = async (key, type) => {
      const text = key === 'Enter' ? '\r' : key.length === 1 ? key : undefined;
      await call('Input.dispatchKeyEvent', { type, ...keyInit(key), windowsVirtualKeyCode: keyInit(key).keyCode, text: type === 'keyDown' ? text : undefined });
    };
    page.touch = (type, x, y) => call('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
    page.shot = async (quality = 80) => Buffer.from((await call('Page.captureScreenshot', { format: 'jpeg', quality })).data, 'base64');
    page.close = () => send('Target.disposeBrowserContext', { browserContextId }).catch(() => {});
    return page;
  }

  const close = async () => {
    const gone = new Promise((r) => proc.on('exit', r));
    send('Browser.close').catch(() => {});
    await Promise.race([gone, sleep(3000).then(() => proc.kill('SIGKILL'))]);
    rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  };
  return { newPage, close };
}

const NAMED = { ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, Enter: 13, Escape: 27, Shift: 16, Tab: 9 };
/** KeyboardEvent fields for a `key` value such as "a", " " or "ArrowLeft". */
export function keyInit(key) {
  if (key === ' ') return { key, code: 'Space', keyCode: 32 };
  if (NAMED[key]) return { key, code: key, keyCode: NAMED[key] };
  const upper = key.toUpperCase();
  return { key, code: /\d/.test(key) ? `Digit${key}` : `Key${upper}`, keyCode: upper.charCodeAt(0) };
}
