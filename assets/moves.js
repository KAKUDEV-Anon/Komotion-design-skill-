/* Kaku Moves — one line per animation asset.
 *
 *   <script src="./moves.js"></script>            (after engine.js)
 *   Moves.add(tl, '#card', 'stamp', { at: 1.2 });
 *   Moves.add(tl, '#title', 'slide-left', { at: 0, dur: .5, dist: 240 });
 *   Moves.add(tl, '#badge', 'glitch', { at: 3.4 });
 *   Moves.exit(tl, '#card', 'blur-out', { at: 4.6 });
 *   Moves.transition(tl, 'color-zoom', { at: 2.6, color: 'var(--accent)' });
 *
 * Every move is built from timeline tracks (no CSS keyframes), so it is seekable, deterministic
 * and never fights another animation on the same element.
 *
 * Entrances : stamp · move-stamp · slide-left · slide-right · slide-up · slide-down · squeeze ·
 *             pop · rise · drop · flip · tilt · squash · zoom-in · zoom-out · blur-in · spin-in ·
 *             wipe-in · glitch
 * Exits     : blur-out · slide-out-left · slide-out-right · scale-out · drop-out
 * Transitions: color-zoom · move-left · move-right · wipe · iris
 */
(function (global) {
  'use strict';

  const EASE_IN = 'outExpo';
  const EASE_OUT = 'inCubic';

  const MOVES = {
    // ---- entrances ---------------------------------------------------------
    stamp: (o) => ({
      keys: [
        { t: 0, scale: 2.6, opacity: 0, rotate: -6 },
        { t: o.dur, scale: 1, opacity: 1, rotate: 0, ease: 'outExpo' },
        { t: o.dur + 0.08, scale: 0.94, ease: 'inQuad' },
        { t: o.dur + 0.22, scale: 1, ease: 'spring' },
      ],
    }),
    'move-stamp': (o) => {
      const d = o.dist;
      const from = o.dir === 'right' ? { x: d } : o.dir === 'up' ? { y: -d } : o.dir === 'down' ? { y: d } : { x: -d };
      return {
        keys: [
          Object.assign({ t: 0, scale: 2.2, opacity: 0 }, from),
          Object.assign({ t: o.dur, scale: 1, opacity: 1, x: 0, y: 0, ease: 'outExpo' }, {}),
          { t: o.dur + 0.08, scale: 0.95, ease: 'inQuad' },
          { t: o.dur + 0.2, scale: 1, ease: 'spring' },
        ],
      };
    },
    'slide-left': (o) => ({ keys: [{ t: 0, x: -o.dist, opacity: 0, blur: 6 }, { t: o.dur, x: 0, opacity: 1, blur: 0, ease: EASE_IN }] }),
    'slide-right': (o) => ({ keys: [{ t: 0, x: o.dist, opacity: 0, blur: 6 }, { t: o.dur, x: 0, opacity: 1, blur: 0, ease: EASE_IN }] }),
    'slide-up': (o) => ({ keys: [{ t: 0, y: o.dist, opacity: 0, blur: 6 }, { t: o.dur, y: 0, opacity: 1, blur: 0, ease: EASE_IN }] }),
    'slide-down': (o) => ({ keys: [{ t: 0, y: -o.dist, opacity: 0, blur: 6 }, { t: o.dur, y: 0, opacity: 1, blur: 0, ease: EASE_IN }] }),
    squeeze: (o) => ({
      keys: [
        { t: 0, scaleX: 1.4, scaleY: 0.72, opacity: 0 },
        { t: o.dur, scaleX: 1, scaleY: 1, opacity: 1, ease: 'outExpo' },
      ],
    }),
    pop: (o) => ({ keys: [{ t: 0, scale: 0.6, opacity: 0 }, { t: o.dur, scale: 1, opacity: 1, ease: 'outBack' }] }),
    rise: (o) => ({ keys: [{ t: 0, y: 70, opacity: 0 }, { t: o.dur, y: 0, opacity: 1, ease: EASE_IN }] }),
    drop: (o) => ({ keys: [{ t: 0, y: -110, opacity: 0 }, { t: o.dur, y: 0, opacity: 1, ease: 'outBounce' }] }),
    flip: (o) => ({ keys: [{ t: 0, rotateY: 90, opacity: 0 }, { t: o.dur, rotateY: 0, opacity: 1, ease: 'outExpo' }] }),
    tilt: (o) => ({ keys: [{ t: 0, skewY: -6, rotate: -2, opacity: 0 }, { t: o.dur, skewY: 0, rotate: 0, opacity: 1, ease: 'settle' }] }),
    squash: (o) => ({
      keys: [
        { t: 0, scaleX: 1, scaleY: 1 },
        { t: o.dur * 0.25, scaleX: 1.22, scaleY: 0.72, ease: 'inQuad' },
        { t: o.dur, scaleX: 1, scaleY: 1, ease: 'spring' },
      ],
    }),
    'zoom-in': (o) => ({ keys: [{ t: 0, scale: 0.5, opacity: 0 }, { t: o.dur, scale: 1, opacity: 1, ease: EASE_IN }] }),
    'zoom-out': (o) => ({ keys: [{ t: 0, scale: 1.6, opacity: 0 }, { t: o.dur, scale: 1, opacity: 1, ease: EASE_IN }] }),
    'blur-in': (o) => ({ keys: [{ t: 0, blur: 26, opacity: 0, scale: 1.06 }, { t: o.dur, blur: 0, opacity: 1, scale: 1, ease: EASE_IN }] }),
    'spin-in': (o) => ({ keys: [{ t: 0, rotate: -160, scale: 0.4, opacity: 0 }, { t: o.dur, rotate: 0, scale: 1, opacity: 1, ease: 'outExpo' }] }),
    'wipe-in': (o) => ({
      keys: [
        { t: 0, clipPath: 'inset(0 100% 0 0)', opacity: 1 },
        { t: o.dur, clipPath: 'inset(0 0% 0 0)', opacity: 1, ease: 'outQuart' },
      ],
    }),
    glitch: (o) => ({
      keys: [
        { t: 0, x: 0, skewX: 0, opacity: 1 },
        { t: 0.05, x: -18, skewX: -8, opacity: 0.55 },
        { t: 0.1, x: 16, skewX: 6, opacity: 1 },
        { t: 0.15, x: -10, skewX: -4, opacity: 0.7 },
        { t: 0.2, x: 0, skewX: 0, opacity: 1 },
      ],
    }),

    // ---- exits -------------------------------------------------------------
    'blur-out': (o) => ({ keys: [{ t: 0, blur: 0, opacity: 1, scale: 1 }, { t: o.dur, blur: 18, opacity: 0, scale: 0.96, ease: EASE_OUT }] }),
    'slide-out-left': (o) => ({ keys: [{ t: 0, x: 0, opacity: 1 }, { t: o.dur, x: -o.dist, opacity: 0, ease: EASE_OUT }] }),
    'slide-out-right': (o) => ({ keys: [{ t: 0, x: 0, opacity: 1 }, { t: o.dur, x: o.dist, opacity: 0, ease: EASE_OUT }] }),
    'scale-out': (o) => ({ keys: [{ t: 0, scale: 1, opacity: 1 }, { t: o.dur, scale: 0.86, opacity: 0, ease: EASE_OUT }] }),
    'drop-out': (o) => ({ keys: [{ t: 0, y: 0, opacity: 1 }, { t: o.dur, y: 120, opacity: 0, ease: 'inQuad' }] }),
  };

  const ENTRANCES = ['stamp', 'move-stamp', 'slide-left', 'slide-right', 'slide-up', 'slide-down', 'squeeze',
    'pop', 'rise', 'drop', 'flip', 'tilt', 'squash', 'zoom-in', 'zoom-out', 'blur-in', 'spin-in', 'wipe-in', 'glitch'];
  const EXITS = ['blur-out', 'slide-out-left', 'slide-out-right', 'scale-out', 'drop-out'];
  const TRANSITIONS = ['color-zoom', 'move-left', 'move-right', 'wipe', 'iris'];

  function add(tl, target, name, opts) {
    const fn = MOVES[name];
    if (!fn) throw new Error('[Moves] unknown move "' + name + '". Try: ' + ENTRANCES.concat(EXITS).join(', '));
    const o = Object.assign({ at: 0, dur: 0.5, dist: 260, dir: 'left' }, opts || {});
    const built = fn(o);
    const keys = built.keys.map((k) => Object.assign({}, k, { t: o.at + k.t }));
    tl.keyframes(target, keys);
    return tl;
  }

  function exit(tl, target, name, opts) {
    const n = name || 'blur-out';
    if (EXITS.indexOf(n) < 0) throw new Error('[Moves] unknown exit "' + n + '". Try: ' + EXITS.join(', '));
    return add(tl, target, n, opts);
  }

  function overlay(stage) {
    const d = document.createElement('div');
    d.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:50';
    stage.appendChild(d);
    return d;
  }

  /** Full-screen transitions. `at` is when the colour starts covering the frame. */
  function transition(tl, kind, opts) {
    const o = Object.assign({ at: 0, dur: 0.6, color: 'var(--accent)', from: null, to: null }, opts || {});
    const stage = document.querySelector('#stage');
    if (!stage) throw new Error('[Moves] no #stage');

    if (kind === 'color-zoom') {
      // colour zooms in as a circle, then leaves through a star that grows from the centre
      const ov = overlay(stage);
      ov.style.background = o.color;
      ov.style.clipPath = 'circle(0% at 50% 50%)';
      const star = (r) => {
        const pts = [];
        for (let i = 0; i < 16; i++) {
          const a = (Math.PI * 2 * i) / 16 - Math.PI / 2;
          const rad = i % 2 === 0 ? r : r * 0.45;
          pts.push((50 + Math.cos(a) * rad).toFixed(2) + '% ' + (50 + Math.sin(a) * rad).toFixed(2) + '%');
        }
        return 'polygon(' + pts.join(', ') + ')';
      };
      tl.keyframes(ov, [
        { t: o.at, clipPath: 'circle(0% at 50% 50%)' },
        { t: o.at + o.dur * 0.45, clipPath: 'circle(150% at 50% 50%)', ease: 'outQuart' },
        { t: o.at + o.dur * 0.6, clipPath: star(1) },
        { t: o.at + o.dur, clipPath: star(130), ease: 'inQuart' },
      ]);
      return tl;
    }

    if (kind === 'move-left' || kind === 'move-right') {
      const dir = kind === 'move-left' ? -1 : 1;
      const from = o.from, to = o.to;
      if (!from || !to) throw new Error('[Moves] move-left / move-right need { from: "#shotA", to: "#shotB" }');
      tl.keyframes(from, [
        { t: o.at, x: 0 },
        { t: o.at + o.dur, x: dir * 1080, ease: 'inOutQuart' },
      ]);
      tl.keyframes(to, [
        { t: o.at, x: -dir * 1080, opacity: 1 },
        { t: o.at + o.dur, x: 0, opacity: 1, ease: 'inOutQuart' },
      ]);
      return tl;
    }

    if (kind === 'wipe') {
      const ov = overlay(stage);
      ov.style.background = o.color;
      tl.keyframes(ov, [
        { t: o.at, clipPath: 'inset(0 100% 0 0)' },
        { t: o.at + o.dur * 0.5, clipPath: 'inset(0 0% 0 0)', ease: 'outQuart' },
        { t: o.at + o.dur * 0.55, clipPath: 'inset(0 0% 0 0)' },
        { t: o.at + o.dur, clipPath: 'inset(0 0% 0 100%)', ease: 'inQuart' },
      ]);
      return tl;
    }

    if (kind === 'iris') {
      const ov = overlay(stage);
      ov.style.background = o.color;
      tl.keyframes(ov, [
        { t: o.at, clipPath: 'circle(0% at 50% 50%)' },
        { t: o.at + o.dur * 0.5, clipPath: 'circle(150% at 50% 50%)', ease: 'outQuart' },
        { t: o.at + o.dur, clipPath: 'circle(0% at 50% 50%)', ease: 'inQuart' },
      ]);
      return tl;
    }

    throw new Error('[Moves] unknown transition "' + kind + '". Try: ' + TRANSITIONS.join(', '));
  }

  global.Moves = { add, exit, transition, ENTRANCES, EXITS, TRANSITIONS };
})(typeof window !== 'undefined' ? window : globalThis);
