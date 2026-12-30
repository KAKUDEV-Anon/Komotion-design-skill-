/* Kaku Wires — connector lines between boxes, popups, 3D boxes and 3D popups.
 *
 *   const wires = new WireLayer();                       // creates <svg class="k-wires"> in #stage
 *   wires.link('#cardA', '#cardB', { style: 'elbow', draw: [0.9, 0.4], arrow: true });
 *   wires.attach(tl);                                    // re-routes after every seek
 *
 * Endpoints can be:
 *   - a CSS selector or an element          → anchored to its live bounding box
 *   - { x: 520, y: 900 }                    → a fixed point
 *   - { x: () => ..., y: () => ... }        → a point computed per frame (e.g. a projected 3D point)
 *
 * Options per link:
 *   style     'elbow' (default) | 'elbow-v' | 'straight' | 'curve'
 *   fromSide  'top' | 'right' | 'bottom' | 'left'   (auto when omitted)
 *   toSide    same
 *   draw      [startSeconds, durationSeconds] — the line draws on; omit for always-on
 *   ease      easing name from engine.js (default 'outCubic')
 *   arrow     true → arrowhead at the end
 *   arrowSize px (default 16)
 *   dots      true → a dot at each endpoint
 *   gap       px to push both endpoints away from the box edge (default 0)
 *   bend      curve bend factor (default 0.25, style 'curve' only)
 *   color     stroke colour (default: CSS var(--accent))
 *   width     stroke width (default 4)
 *   dash      e.g. '10 10' for a dashed wire
 *   className extra class on the path
 */
(function (global) {
  'use strict';

  const NS = 'http://www.w3.org/2000/svg';
  const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
  const E = global.Eases || { linear: (t) => t, outCubic: (t) => 1 - Math.pow(1 - t, 3) };
  const easeOf = (n) => (typeof n === 'function' ? n : E[n] || E.outCubic);

  function node(tag, attrs) {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    return n;
  }

  class WireLayer {
    constructor(opts = {}) {
      this.stage = document.querySelector(opts.stage || '#stage') || document.body;
      let svg = opts.svg
        ? typeof opts.svg === 'string' ? document.querySelector(opts.svg) : opts.svg
        : document.querySelector('svg.k-wires');
      if (!svg) {
        svg = node('svg', { class: 'k-wires' });
        this.stage.appendChild(svg);
      }
      this.svg = svg;
      this.w = this.stage.clientWidth || 1080;
      this.h = this.stage.clientHeight || 1920;
      svg.setAttribute('viewBox', `0 0 ${this.w} ${this.h}`);
      svg.setAttribute('width', this.w);
      svg.setAttribute('height', this.h);
      this.links = [];
      this._o = { x: 0, y: 0, sx: 1, sy: 1 };
    }

    _origin() {
      const r = this.stage.getBoundingClientRect();
      const ow = this.stage.offsetWidth || this.w;
      const oh = this.stage.offsetHeight || this.h;
      return { x: r.left, y: r.top, sx: r.width / ow || 1, sy: r.height / oh || 1 };
    }

    _point(spec, side) {
      if (typeof spec === 'string') spec = document.querySelector(spec);
      if (spec && spec.nodeType === 1) {
        const r = spec.getBoundingClientRect();
        const o = this._o;
        const x = (r.left - o.x) / o.sx;
        const y = (r.top - o.y) / o.sy;
        const w = r.width / o.sx;
        const h = r.height / o.sy;
        const cx = x + w / 2;
        const cy = y + h / 2;
        switch (side) {
          case 'top': return { x: cx, y };
          case 'bottom': return { x: cx, y: y + h };
          case 'left': return { x, y: cy };
          case 'right': return { x: x + w, y: cy };
          default: return { x: cx, y: cy };
        }
      }
      if (spec && typeof spec === 'object') {
        return {
          x: typeof spec.x === 'function' ? spec.x() : spec.x,
          y: typeof spec.y === 'function' ? spec.y() : spec.y,
        };
      }
      return { x: 0, y: 0 };
    }

    /** Add a connector. Returns the link object. */
    link(from, to, opts = {}) {
      const path = node('path', { class: 'k-wire' + (opts.className ? ' ' + opts.className : '') });
      if (opts.color) path.style.stroke = opts.color;
      if (opts.width) path.setAttribute('stroke-width', String(opts.width));
      if (opts.dash) path.setAttribute('stroke-dasharray', opts.dash);
      path.style.opacity = '0';
      this.svg.appendChild(path);

      const link = { from, to, opts, path, head: null, dots: null };
      if (opts.arrow) {
        link.head = node('path', { class: 'k-wire-head' });
        if (opts.color) link.head.style.fill = opts.color;
        this.svg.appendChild(link.head);
      }
      if (opts.dots) {
        link.dots = [node('circle', { class: 'k-wire-dot', r: '7' }), node('circle', { class: 'k-wire-dot', r: '7' })];
        for (const c of link.dots) { if (opts.color) c.style.fill = opts.color; this.svg.appendChild(c); }
      }
      this.links.push(link);
      return link;
    }

    /** Re-route every link for the current layout. Call once per frame. */
    update(t = 0) {
      this._o = this._origin();
      for (const L of this.links) {
        const o = L.opts;
        const cA = this._point(L.from, 'center');
        const cB = this._point(L.to, 'center');

        let fs = o.fromSide;
        let ts = o.toSide;
        if (!fs || !ts) {
          const dx = cB.x - cA.x;
          const dy = cB.y - cA.y;
          const auto = Math.abs(dx) >= Math.abs(dy)
            ? (dx > 0 ? ['right', 'left'] : ['left', 'right'])
            : (dy > 0 ? ['bottom', 'top'] : ['top', 'bottom']);
          fs = fs || auto[0];
          ts = ts || auto[1];
        }

        const a = this._point(L.from, fs);
        const b = this._point(L.to, ts);
        const gap = o.gap ?? 0;
        const N = { right: [1, 0], left: [-1, 0], bottom: [0, 1], top: [0, -1] };
        const na = N[fs] || [0, 0];
        const nb = N[ts] || [0, 0];
        a.x += na[0] * gap; a.y += na[1] * gap;
        b.x += nb[0] * gap; b.y += nb[1] * gap;

        const style = o.style || 'elbow';
        let d = '';
        let dir = { x: b.x - a.x, y: b.y - a.y };

        if (style === 'straight') {
          d = `M${a.x} ${a.y}L${b.x} ${b.y}`;
        } else if (style === 'curve') {
          const mx = (a.x + b.x) / 2;
          const my = (a.y + b.y) / 2;
          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const len = Math.hypot(dx, dy) || 1;
          const bend = (o.bend ?? 0.25) * len;
          const cx = mx + (-dy / len) * bend;
          const cy = my + (dx / len) * bend;
          const c1 = { x: a.x + ((cx - a.x) * 2) / 3, y: a.y + ((cy - a.y) * 2) / 3 };
          const c2 = { x: b.x + ((cx - b.x) * 2) / 3, y: b.y + ((cy - b.y) * 2) / 3 };
          d = `M${a.x} ${a.y}C${c1.x} ${c1.y} ${c2.x} ${c2.y} ${b.x} ${b.y}`;
          dir = { x: b.x - c2.x, y: b.y - c2.y };
        } else {
          let pts;
          if (style === 'elbow-v') {
            const my = (a.y + b.y) / 2;
            pts = [a, { x: a.x, y: my }, { x: b.x, y: my }, b];
          } else {
            const mx = (a.x + b.x) / 2;
            pts = [a, { x: mx, y: a.y }, { x: mx, y: b.y }, b];
          }
          // drop duplicated points
          pts = pts.filter((p, i) => i === 0 || Math.hypot(p.x - pts[i - 1].x, p.y - pts[i - 1].y) > 0.5);
          d = this._rounded(pts, o.radius ?? 22);
          const last = pts[pts.length - 1];
          const prev = pts[pts.length - 2] || a;
          dir = { x: last.x - prev.x, y: last.y - prev.y };
        }

        L.path.setAttribute('d', d);
        const len = L.path.getTotalLength();
        const p = o.draw && !o.dash ? easeOf(o.ease)(clamp01((t - o.draw[0]) / o.draw[1])) : 1;

        L.path.style.opacity = p > 0 ? '1' : '0';
        if (!o.dash) {
          L.path.style.strokeDasharray = `${len}`;
          L.path.style.strokeDashoffset = String(len * (1 - p));
        }

        if (L.head) {
          const show = p > 0.97;
          L.head.style.opacity = show ? '1' : '0';
          if (show) {
            const ang = Math.atan2(dir.y, dir.x);
            const ux = Math.cos(ang);
            const uy = Math.sin(ang);
            const px = -uy;
            const py = ux;
            const s = o.arrowSize ?? 16;
            const bx = b.x - ux * s;
            const by = b.y - uy * s;
            L.head.setAttribute('d',
              `M${b.x} ${b.y}L${bx + px * s * 0.5} ${by + py * s * 0.5}L${bx - px * s * 0.5} ${by - py * s * 0.5}Z`);
          }
        }

        if (L.dots) {
          const show = p > 0.02;
          L.dots[0].style.opacity = show ? '1' : '0';
          L.dots[1].style.opacity = p > 0.97 ? '1' : '0';
          L.dots[0].setAttribute('cx', a.x); L.dots[0].setAttribute('cy', a.y);
          L.dots[1].setAttribute('cx', b.x); L.dots[1].setAttribute('cy', b.y);
        }
      }
      return this;
    }

    _rounded(pts, radius) {
      if (pts.length < 3) return `M${pts[0].x} ${pts[0].y}L${pts[pts.length - 1].x} ${pts[pts.length - 1].y}`;
      let d = `M${pts[0].x} ${pts[0].y}`;
      for (let i = 1; i < pts.length - 1; i++) {
        const p = pts[i];
        const prev = pts[i - 1];
        const next = pts[i + 1];
        const v1 = { x: p.x - prev.x, y: p.y - prev.y };
        const v2 = { x: next.x - p.x, y: next.y - p.y };
        const l1 = Math.hypot(v1.x, v1.y) || 1;
        const l2 = Math.hypot(v2.x, v2.y) || 1;
        const r = Math.min(radius, l1 / 2, l2 / 2);
        const a = { x: p.x - (v1.x / l1) * r, y: p.y - (v1.y / l1) * r };
        const b = { x: p.x + (v2.x / l2) * r, y: p.y + (v2.y / l2) * r };
        d += `L${a.x} ${a.y}Q${p.x} ${p.y} ${b.x} ${b.y}`;
      }
      const last = pts[pts.length - 1];
      return d + `L${last.x} ${last.y}`;
    }

    /** Hook into the timeline: re-route after every seek. */
    attach(tl) {
      tl.onSeek((t) => this.update(t));
      this.update(0);
      return this;
    }
  }

  global.WireLayer = WireLayer;
})(typeof window !== 'undefined' ? window : globalThis);
