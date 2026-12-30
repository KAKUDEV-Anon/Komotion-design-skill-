/* Kaku Motion Engine — test copy (same as skill asset). */
(function (global) {
  'use strict';
  const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
  const E = {
    linear: (t) => t,
    inQuad: (t) => t * t,
    outQuad: (t) => 1 - (1 - t) * (1 - t),
    inOutQuad: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
    inCubic: (t) => t * t * t,
    outCubic: (t) => 1 - Math.pow(1 - t, 3),
    inOutCubic: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    inQuart: (t) => t * t * t * t,
    outQuart: (t) => 1 - Math.pow(1 - t, 4),
    inOutQuart: (t) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2),
    inQuint: (t) => Math.pow(t, 5),
    outQuint: (t) => 1 - Math.pow(1 - t, 5),
    inExpo: (t) => (t === 0 ? 0 : Math.pow(2, 10 * t - 10)),
    outExpo: (t) => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t)),
    inOutExpo: (t) =>
      t === 0 ? 0 : t === 1 ? 1 : t < 0.5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2,
    inBack: (t) => 2.70158 * t * t * t - 1.70158 * t * t,
    outBack: (t) => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2),
    outElastic: (t) =>
      t === 0 ? 0 : t === 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1,
    outBounce: (t) => {
      const n = 7.5625, d = 2.75;
      if (t < 1 / d) return n * t * t;
      if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75;
      if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375;
      return n * (t -= 2.625 / d) * t + 0.984375;
    },
  };
  function cubicBezier(x1, y1, x2, y2) {
    const A = (a, b) => 1 - 3 * b + 3 * a;
    const B = (a, b) => 3 * b - 6 * a;
    const C = (a) => 3 * a;
    const calc = (t, a, b) => ((A(a, b) * t + B(a, b)) * t + C(a)) * t;
    const slope = (t, a, b) => 3 * A(a, b) * t * t + 2 * B(a, b) * t + C(a);
    return (t) => {
      if (t <= 0) return 0;
      if (t >= 1) return 1;
      let u = t;
      for (let i = 0; i < 8; i++) {
        const x = calc(u, x1, x2) - t;
        if (Math.abs(x) < 1e-5) break;
        const d = slope(u, x1, x2);
        if (Math.abs(d) < 1e-6) break;
        u -= x / d;
      }
      return calc(u, y1, y2);
    };
  }
  const GRAPHS = { snappy: [0.2,0.9,0.25,1], swift: [0.16,1,0.3,1], smooth: [0.4,0,0.2,1], heavy: [0.7,0,0.84,0], settle: [0.22,1.2,0.36,1], spring: [0.34,1.56,0.64,1] };
  for (const k in GRAPHS) E[k] = cubicBezier(...GRAPHS[k]);
  const easeOf = (name) => (typeof name === 'function' ? name : E[name] || E.outCubic);
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hexToRgb(hex) {
    let h = hex.replace('#', '');
    if (h.length === 3) h = h.split('').map((c) => c + c).join('');
    const n = parseInt(h, 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255, 1];
  }
  function parseColor(v) {
    if (typeof v !== 'string') return null;
    const s = v.trim();
    if (/^#[0-9a-f]{3}([0-9a-f]{3})?$/i.test(s)) return hexToRgb(s);
    const m = s.match(/^rgba?\(([^)]+)\)$/i);
    if (m) {
      const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
      if (p.length >= 3 && p.slice(0, 3).every((x) => !isNaN(x))) return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
    }
    return null;
  }
  const NUM = /-?\d*\.?\d+/g;
  function interpolate(a, b, p) {
    if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * p;
    if (typeof a === 'string' && typeof b === 'string') {
      const ca = parseColor(a), cb = parseColor(b);
      if (ca && cb) {
        const c = ca.map((v, i) => v + (cb[i] - v) * p);
        return `rgba(${Math.round(c[0])}, ${Math.round(c[1])}, ${Math.round(c[2])}, ${Math.round(c[3] * 1000) / 1000})`;
      }
      const na = a.match(NUM), nb = b.match(NUM);
      if (na && nb && na.length === nb.length && na.length > 0) {
        let i = 0;
        return a.replace(NUM, () => {
          const v = Number(na[i]) + (Number(nb[i]) - Number(na[i])) * p;
          i++;
          return String(Math.round(v * 1000) / 1000);
        });
      }
    }
    return p < 1 ? a : b;
  }
  const TRANSFORM_KEYS = new Set(['x','y','z','scale','scaleX','scaleY','rotate','rotateX','rotateY','rotateZ','skewX','skewY']);
  const BASE_DEFAULTS = { x:0,y:0,z:0,scale:1,scaleX:1,scaleY:1,rotate:0,rotateX:0,rotateY:0,rotateZ:0,skewX:0,skewY:0,opacity:1,blur:0 };
  class Timeline {
    constructor(opts = {}) {
      this.duration = opts.duration ?? 10;
      this.fps = opts.fps ?? 30;
      this.tracks = [];
      this._base = new WeakMap();
      this._els = new Map();
      this._hooks = [];
      global.__timeline = this;
      global.__seek = (t) => this.seek(t);
    }
    onSeek(fn) { this._hooks.push(fn); return this; }

    _el(target) {
      if (typeof target !== 'string') return target;
      let el = this._els.get(target);
      if (!el) {
        el = document.querySelector(target);
        if (!el) throw new Error(`[timeline] no element matches "${target}"`);
        this._els.set(target, el);
      }
      return el;
    }
    _baseOf(el, prop) {
      let b = this._base.get(el);
      if (!b) { b = {}; this._base.set(el, b); }
      if (!(prop in b)) {
        if (prop in BASE_DEFAULTS) b[prop] = BASE_DEFAULTS[prop];
        else {
          const cs = getComputedStyle(el);
          b[prop] = cs[prop] !== undefined && cs[prop] !== '' ? cs[prop] : '';
        }
      }
      return b[prop];
    }
    _add(el, from, to, start, dur, ease) {
      this.tracks.push({ el, from, to, start, dur: dur ?? 0, ease: easeOf(ease) });
      return this;
    }
    fromTo(target, from, to, opts = {}) {
      const el = this._el(target);
      const f = {}, t = {};
      for (const k in to) {
        t[k] = to[k];
        f[k] = k in from ? from[k] : this._baseOf(el, k);
      }
      return this._add(el, f, t, opts.start ?? 0, opts.dur ?? 0.6, opts.ease ?? 'outCubic');
    }
    to(target, to, opts = {}) {
      const el = this._el(target);
      const from = {};
      for (const k in to) from[k] = this._baseOf(el, k);
      return this.fromTo(el, from, to, opts);
    }
    at(target, props, time = 0) {
      return this._add(this._el(target), props, props, time, 0, 'linear');
    }
    keyframes(target, keys) {
      const el = this._el(target);
      for (let i = 1; i < keys.length; i++) {
        const a = keys[i - 1], b = keys[i];
        const from = {}, to = {};
        for (const k in b) {
          if (k === 't' || k === 'ease') continue;
          to[k] = b[k];
          from[k] = k in a ? a[k] : this._baseOf(el, k);
        }
        this._add(el, from, to, a.t, Math.max(0, b.t - a.t), b.ease ?? 'inOutCubic');
      }
      return this;
    }
    seek(t) {
      // per element, per property: the LATEST track that has already started wins.
      // (a plain "last track in the array wins" made an element snap back to the `from`
      //  of a later track — the classic glitch when one element is animated twice.)
      const per = new Map();
      for (const tr of this.tracks) {
        const started = t >= tr.start;
        const p = tr.dur <= 0 ? (started ? 1 : 0) : tr.ease(clamp01((t - tr.start) / tr.dur));
        let m = per.get(tr.el);
        if (!m) { m = {}; per.set(tr.el, m); }
        for (const k in tr.to) {
          const v = interpolate(tr.from[k], tr.to[k], p);
          const cur = m[k];
          if (!cur) m[k] = { v, start: tr.start, started };
          else if (started) {
            if (!cur.started || tr.start >= cur.start) m[k] = { v, start: tr.start, started: true };
          } else if (!cur.started && tr.start < cur.start) {
            m[k] = { v, start: tr.start, started: false };
          }
        }
      }
      for (const [el, raw] of per) {
        const m = {};
        for (const k in raw) m[k] = raw[k].v;
        if (Object.keys(m).some((k) => TRANSFORM_KEYS.has(k))) {
          el.style.transform =
            `translate3d(${m.x ?? 0}px, ${m.y ?? 0}px, ${m.z ?? 0}px) ` +
            `rotate(${m.rotate ?? 0}deg) rotateX(${m.rotateX ?? 0}deg) rotateY(${m.rotateY ?? 0}deg) rotateZ(${m.rotateZ ?? 0}deg) ` +
            `scale(${m.scale ?? 1}) scaleX(${m.scaleX ?? 1}) scaleY(${m.scaleY ?? 1}) ` +
            `skew(${m.skewX ?? 0}deg, ${m.skewY ?? 0}deg)`;
        }
        if ('opacity' in m) el.style.opacity = String(m.opacity);
        if ('blur' in m) {
          // keep whatever filter the element already had (drop-shadow, brightness…)
          if (!this._fb) this._fb = new WeakMap();
          if (!this._fb.has(el)) this._fb.set(el, getComputedStyle(el).filter);
          const base = this._fb.get(el);
          el.style.filter = (base && base !== 'none') ? `blur(${m.blur}px) ${base}` : `blur(${m.blur}px)`;
        }
        for (const k in m) {
          if (TRANSFORM_KEYS.has(k) || k === 'opacity' || k === 'blur') continue;
          if (k.startsWith('--')) el.style.setProperty(k, String(m[k]));
          else el.style[k] = m[k];
        }
      }
      for (const fn of this._hooks) fn(t, this);
      return this;
    }
  }
  global.Timeline = Timeline;
  global.Eases = E;
  global.cubicBezier = cubicBezier;
  global.mulberry32 = mulberry32;
  global.KakuMotion = { Timeline, Eases: E, cubicBezier, mulberry32 };
})(typeof window !== 'undefined' ? window : globalThis);
