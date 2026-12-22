// Runs inside the game page before any game code. `cfg` is prepended by grade.mjs.
// Virtual mode: the game's clock only moves when the grader steps it, so a two-minute round takes seconds.
(() => {
  const FRAME_MS = 1000 / 60, YIELD_EVERY = 120, METER_SAMPLES = 8192, EPOCH = Date.UTC(2026, 0, 1);
  const native = { setTimeout: window.setTimeout.bind(window), raf: window.requestAnimationFrame.bind(window) };
  let now = 0, nextId = 1;
  const frames = new Map(), timers = new Map();

  if (cfg.virtual) {
    const RealDate = Date;
    window.Date = class extends RealDate { constructor(...a) { a.length ? super(...a) : super(EPOCH + now); } static now() { return EPOCH + now; } };
    performance.now = () => now;
    window.requestAnimationFrame = (cb) => { frames.set(++nextId, cb); return nextId; };
    window.cancelAnimationFrame = (id) => frames.delete(id);
    const add = (cb, ms, every, args) => {
      timers.set(++nextId, { at: now + Math.max(1, ms || 0), every, cb: typeof cb === 'function' ? cb : () => (0, eval)(cb), args });
      return nextId;
    };
    window.setTimeout = (cb, ms, ...a) => add(cb, ms, 0, a);
    window.setInterval = (cb, ms, ...a) => add(cb, ms, Math.max(1, ms || 0), a);
    window.clearTimeout = window.clearInterval = (id) => timers.delete(id);
  }
  if (cfg.random) { // only for the "does input matter" check, so that chance cannot fake a difference
    let s = cfg.random;
    Math.random = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32; };
  }
  const guard = (cb, ...a) => { try { cb(...a); } catch (e) { console.error(e?.stack || String(e)); } };
  function step(ms) {
    const target = now + ms;
    for (;;) {
      let due = null;
      for (const [id, t] of timers) if (t.at <= target && (!due || t.at < due[1].at)) due = [id, t];
      if (!due) break;
      const [id, t] = due;
      now = Math.max(now, t.at);
      if (t.every) t.at = now + t.every; else timers.delete(id);
      guard(t.cb, ...t.args);
    }
    now = target;
    const run = [...frames.values()];
    frames.clear();
    for (const cb of run) guard(cb, now);
  }

  // Rounds that nobody looks at are not painted: software drawing is most of the waiting time.
  // ponytail: a game that reads pixels back to decide its rules would see blanks; paint those rounds if one turns up.
  if (!cfg.paint) {
    const skip = (proto, names) => { for (const n of names) if (proto?.[n]) proto[n] = () => {}; };
    skip(CanvasRenderingContext2D.prototype, ['fill', 'stroke', 'fillRect', 'strokeRect', 'clearRect', 'fillText', 'strokeText', 'drawImage']);
    for (const gl of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) skip(gl?.prototype, ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'clear']);
  }

  // Sound: listen to what reaches the speakers, not to what the code claims to play.
  const meters = [];
  let mediaPlayed = false;
  const connect = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dest, ...rest) {
    if (dest instanceof AudioDestinationNode && !(this.context instanceof OfflineAudioContext)) {
      const ctx = this.context;
      if (!ctx.__meter) { ctx.__meter = ctx.createAnalyser(); ctx.__meter.fftSize = METER_SAMPLES; meters.push(ctx.__meter); }
      connect.call(this, ctx.__meter);
    }
    return connect.call(this, dest, ...rest);
  };
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    const el = this;
    el.addEventListener('timeupdate', () => { if (el.currentTime > 0 && !el.muted && el.volume > 0) mediaPlayed = true; });
    return play.call(this);
  };
  const peak = () => Math.max(mediaPlayed ? 1 : 0, ...meters.map((m) => { const b = new Float32Array(m.fftSize); m.getFloatTimeDomainData(b); return Math.max(...b.map(Math.abs)); }));

  // A page cannot capture a pointer that the grader made up; real players are not affected.
  for (const name of ['setPointerCapture', 'releasePointerCapture']) {
    const real = Element.prototype[name];
    Element.prototype[name] = function (id) { try { real.call(this, id); } catch {} };
  }

  // Input: the bot only says which keys or pointer to hold; the grader sends ordinary DOM events.
  let held = new Map(), pointer = null;
  const fireKey = (type, init) => (document.activeElement || document.body || document).dispatchEvent(new KeyboardEvent(type, { ...init, bubbles: true, cancelable: true }));
  const firePointer = (kind, p, pressed) => {
    const el = document.elementFromPoint(p.x, p.y) || document.body;
    const init = { clientX: p.x, clientY: p.y, bubbles: true, cancelable: true, pointerId: 1, isPrimary: true, pointerType: 'mouse', button: 0, buttons: pressed ? 1 : 0 };
    el.dispatchEvent(new PointerEvent('pointer' + kind, init));
    el.dispatchEvent(new MouseEvent('mouse' + kind, init));
    if (kind === 'up') el.dispatchEvent(new MouseEvent('click', init));
  };
  function act(a) {
    const want = new Set(a?.keys || []);
    for (const [k, init] of held) if (!want.has(k)) { held.delete(k); fireKey('keyup', init); }
    for (const k of want) if (!held.has(k)) { const init = cfg.keyTable[k] || { key: k }; held.set(k, init); fireKey('keydown', init); }
    const p = a?.pointer || (pointer && { ...pointer, down: false });
    if (!p) return;
    if (p.x !== pointer?.x || p.y !== pointer?.y) firePointer('move', p, pointer?.down);
    if (!!p.down !== !!pointer?.down) firePointer(p.down ? 'down' : 'up', p, p.down);
    pointer = p;
  }

  const probe = () => window.__probe || window.__game;
  const phase = () => probe()?.phase ?? null;
  const snap = () => { try { return JSON.stringify(probe().snapshot()) ?? null; } catch { return null; } };
  /** Play `policy` for up to `seconds` of game time, or until the phase is one of `until`. */
  async function run({ policy = null, seconds, until = [] }) {
    const trace = [], max = Math.round((seconds * 1000) / FRAME_MS);
    let i = 0, tampered = false;
    const startedAt = performance.now(), more = () => (cfg.virtual ? i < max : performance.now() - startedAt < seconds * 1000);
    for (; more() && !until.includes(phase()); i++) {
      let a = null;
      if (policy) {
        const before = i % 60 === 0 ? snap() : null;
        a = probe().bot(policy);
        if (before !== null && before !== snap()) tampered = true; // a bot must only answer, never change the game
      }
      act(a);
      if (cfg.virtual) { step(FRAME_MS); await null; } else await new Promise((r) => native.raf(r));
      if (i % 60 === 0) trace.push(snap());
      if (cfg.virtual && i % YIELD_EVERY === 0) await new Promise((r) => native.setTimeout(r));
    }
    act(null);
    return { phase: phase(), seconds: +((i * FRAME_MS) / 1000).toFixed(1), trace, last: snap(), tampered };
  }
  /** One video frame: advance by `ms` with the bot holding its keys (keys stay down between frames). */
  const film = (policy, ms) => { for (let left = ms; left > 1; left -= FRAME_MS) { act(policy && phase() === 'playing' ? probe().bot(policy) : null); step(FRAME_MS); } };
  window.__grade = { run, film, phase, snap, peak, step, hasBot: (p) => { try { probe().bot(p); return true; } catch { return false; } } };
})();
