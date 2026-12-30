/* Kaku Captions — word-timed captions that appear when the voice does.
 *
 *   const caps = new Captions({ style: 'bottom' });      // or 'hero' | 'word'
 *   caps.load('./captions.json');                        // fetch (needs file access) …
 *   caps.set(json);                                      // … or pass the JSON inline
 *   caps.attach(tl);                                     // shows the line for the current t
 *
 * styles
 *   bottom  lower-third captions (pill background, 44 px) — the normal kind, but good
 *   hero    big centred captions in the middle of the frame (90–140 px) — the "read it" kind
 *   word    one word at a time, centred, huge — karaoke style
 *
 * Any extra classes go on every caption block, so 3D text / gradients work:
 *   new Captions({ style: 'hero', className: 'k-text-3d' })
 *   new Captions({ style: 'bottom', className: 'k-text-grad' })
 *
 * Timing is exact: each block is visible only between its line's start and end (seconds,
 * from captions.py). The active word gets `.is-on` when `highlight` is true (default).
 */
(function (global) {
  'use strict';
  const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);

  class Captions {
    constructor(opts = {}) {
      this.style = opts.style || 'bottom';
      this.highlight = opts.highlight !== false;
      this.stage = document.querySelector(opts.stage || '#stage') || document.body;
      this.root = document.createElement('div');
      this.root.className = 'k-caps k-caps-' + this.style;
      if (opts.className) this.root.classList.add(...String(opts.className).split(/\s+/).filter(Boolean));
      this.stage.appendChild(this.root);
      this.lines = [];
      this._last = -1;
    }

    /** Build the caption blocks from {lines:[{start,end,text,words:[{w,start,end}]}]}. */
    set(json) {
      const lines = Array.isArray(json) ? json : json.lines || [];
      this.root.innerHTML = '';
      this.lines = lines.map((ln) => {
        const el = document.createElement('div');
        el.className = 'k-cap k-cap-' + this.style;
        el.style.opacity = '0';
        const words = ln.words && ln.words.length
          ? ln.words
          : [{ w: ln.text, start: ln.start, end: ln.end }];
        const spans = words.map((w) => {
          const s = document.createElement('span');
          s.className = 'k-cap-w';
          s.textContent = w.w;
          s.dataset.s = String(w.start);
          s.dataset.e = String(w.end);
          return s;
        });
        spans.forEach((s, i) => {
          el.appendChild(s);
          if (i < spans.length - 1) el.appendChild(document.createTextNode(' '));
        });
        this.root.appendChild(el);
        return { el, start: ln.start, end: ln.end, words, spans };
      });
      this._last = -1;
      return this;
    }

    /** Fetch a captions.json (works with the renderer's --allow-file-access-from-files). */
    load(url) {
      return fetch(url).then((r) => r.json()).then((j) => this.set(j));
    }

    /** Show exactly the line for time t. Pure function of t. */
    seek(t) {
      let active = -1;
      for (let i = 0; i < this.lines.length; i++) {
        const ln = this.lines[i];
        if (t >= ln.start && t < ln.end) { active = i; break; }
      }
      if (active === this._last) {
        if (active >= 0) this._word(active, t);
        return this;
      }
      for (let i = 0; i < this.lines.length; i++) {
        const ln = this.lines[i];
        if (i === active) {
          const p = clamp01((t - ln.start) / 0.14);
          const ease = 1 - Math.pow(1 - p, 3);
          ln.el.style.opacity = '1';
          ln.el.style.transform = `scale(${0.92 + 0.08 * ease})`;
        } else {
          ln.el.style.opacity = '0';
        }
      }
      this._last = active;
      if (active >= 0) this._word(active, t);
      return this;
    }

    _word(i, t) {
      const ln = this.lines[i];
      if (this.style === 'word') {
        // one word at a time
        for (const s of ln.spans) {
          const on = t >= Number(s.dataset.s) && t < Number(s.dataset.e) + 0.02;
          s.style.display = on ? 'inline-block' : 'none';
          s.classList.toggle('is-on', on);
        }
        return;
      }
      if (!this.highlight) return;
      for (let k = 0; k < ln.spans.length; k++) {
        const s = ln.spans[k];
        const on = t >= Number(s.dataset.s) && t < Number(s.dataset.e) + 0.05;
        s.classList.toggle('is-on', on);
      }
    }

    /** Re-run on every seek. */
    attach(tl) {
      tl.onSeek((t) => this.seek(t));
      this.seek(0);
      return this;
    }
  }

  global.Captions = Captions;
})(typeof window !== 'undefined' ? window : globalThis);
