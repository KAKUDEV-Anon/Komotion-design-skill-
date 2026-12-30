/* Kaku Type3D — pre-built 3D text that cannot go wrong.
 *
 *   <link rel="stylesheet" href="./type3d.css">
 *   <script src="./type3d.js"></script>
 *
 *   Type3D.mount('#title', { text: 'MOTION', size: 160, depth: 14, look: 'accent' });
 *   Type3D.attach(tl);        // hover / orbit / float, driven by the timeline
 *
 * The outer .k-t3d-wrap takes the entrance animation (x, y, scale, opacity);
 * the inner .k-t3d takes the 3D hover. Keeping them on separate elements is what
 * stops the two transforms from fighting.
 *
 * Looks:  solid | accent | neon | warm | chrome | dark | outline | glass
 * Options: text, size, depth, look, hover (true|false), hoverAmp, tiltX, tiltY, float, glow, phase, className
 */
(function (global) {
  'use strict';

  const LOOKS = {
    solid:   { front: '#f6f4ff', side: '#2a1f6b' },
    accent:  { front: 'var(--accent)', side: '#1b1140' },
    neon:    { front: '#ffffff', side: 'var(--accent)' },
    warm:    { front: '#ffd166', side: '#5c2a12' },
    chrome:  { front: '#ffffff', side: '#8a93b5' },
    dark:    { front: '#0b0b0f', side: '#3a3a4a' },
    outline: { front: 'transparent', side: 'var(--accent)' },
    glass:   { front: 'rgba(255,255,255,.22)', side: 'rgba(255,255,255,.08)' },
  };

  function hexToRgb(hex) {
    const h = hex.replace('#', '');
    const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  function shade(color, k) {
    if (color.indexOf('#') !== 0) return color;
    const [r, g, b] = hexToRgb(color);
    const f = (v) => Math.max(0, Math.min(255, Math.round(v * k)));
    return `rgb(${f(r)}, ${f(g)}, ${f(b)})`;
  }

  const items = [];
  let attached = false;

  const Type3D = {
    /** Build 3D text inside `target`. Returns the wrapper element. */
    mount(target, opts = {}) {
      const host = typeof target === 'string' ? document.querySelector(target) : target;
      if (!host) throw new Error('[Type3D] no element for ' + target);

      const look = LOOKS[opts.look || 'solid'] || LOOKS.solid;
      const depth = Math.max(0, opts.depth ?? 20);
      const size = opts.size ?? 160;

      const wrap = document.createElement('div');
      wrap.className = 'k-t3d-wrap' + (opts.className ? ' ' + opts.className : '');
      const box = document.createElement('div');
      box.className = 'k-t3d k-t3d-' + (opts.look || 'solid');

      const face = document.createElement('div');
      face.className = 'k-t3d-face k-t3d-front';
      face.textContent = opts.text || '';
      face.style.fontSize = typeof size === 'number' ? size + 'px' : size;
      face.style.color = look.front;
      box.appendChild(face);

      for (let i = 1; i <= depth; i++) {
        const s = document.createElement('div');
        s.className = 'k-t3d-face k-t3d-side';
        s.textContent = opts.text || '';
        s.style.fontSize = face.style.fontSize;
        s.style.color = shade(look.side, 1 - i * 0.028);
        s.style.transform = `translateZ(${-i}px)`;
        box.appendChild(s);
      }

      if (opts.glow) box.classList.add('k-t3d-glow');

      wrap.appendChild(box);
      host.innerHTML = '';
      host.appendChild(wrap);

      if (opts.hover !== false || opts.float) {
        items.push({
          box, wrap,
          hover: opts.hover !== false,
          amp: opts.hoverAmp ?? 14,
          tiltX: opts.tiltX ?? 12,
          tiltY: opts.tiltY ?? -14,
          float: !!opts.float,
          phase: opts.phase ?? 0,
        });
      }
      return wrap;
    },

    /** Drive hover / float for every mounted 3D text. Call once, after the Timeline. */
    attach(tl) {
      if (attached) return this;
      attached = true;
      tl.onSeek((t) => {
        for (const it of items) {
          const rx = it.tiltX + (it.hover ? Math.sin(t * 1.2 + it.phase) * 5 : 0);
          const ry = it.tiltY + (it.hover ? Math.cos(t * 0.9 + it.phase) * 6 : 0);
          const ty = it.hover ? Math.sin(t * 1.6 + it.phase) * it.amp : 0;
          it.box.style.transform =
            `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateY(${ty.toFixed(2)}px)`;
        }
      });
      return this;
    },
  };

  global.Type3D = Type3D;
})(typeof window !== 'undefined' ? window : globalThis);
