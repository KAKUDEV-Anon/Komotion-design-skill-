/* Kaku Reactive — keyword → visual action, driven by the caption / voice timeline.
 *
 *   const rx = new Reactive();
 *   rx.set(keywordsJson);                 // assets/keywords.json (run scripts/gen_keywords.py)
 *   rx.on('terminal-install', (e) => { /* build the terminal scene here *\/ });
 *   rx.attach(tl, words);                 // words: [{w, start, end}] from voice.json / captions.json
 *
 * On every seek it finds the word being spoken (or the caption on screen), matches it against
 * the 1000+ rules, and fires the handler for the action. Handlers get
 *   { action, word, start, end, t, visual, build }
 * so a scene can be built at its time and shown only while the word is spoken.
 *
 * `rx.actionsAt(t)` returns the actions for the current word — use it inside your own
 * tl.onSeek if you prefer to drive the DOM yourself.
 */
(function (global) {
  'use strict';

  class Reactive {
    constructor(opts = {}) {
      this.actions = {};
      this.index = new Map();          // keyword -> action
      this.words = [];
      this.handlers = new Map();
      this.any = [];
      this._last = null;
      this.stage = document.querySelector(opts.stage || '#stage') || document.body;
    }

    /** Load the keyword map: { actions: {id: {visual, build}}, rules: [{a, k:[...]}] } */
    set(json) {
      this.actions = json.actions || {};
      this.index = new Map();
      for (const rule of json.rules || []) {
        for (const k of rule.k || []) this.index.set(String(k).toLowerCase(), rule.a);
      }
      return this;
    }

    /** Word timeline: [{w, start, end}] — from voice.json or captions.json. */
    withWords(words) { this.words = words || []; return this; }

    /** Register a handler for one action. */
    on(action, fn) {
      if (!this.handlers.has(action)) this.handlers.set(action, []);
      this.handlers.get(action).push(fn);
      return this;
    }

    /** Register a handler for every action. */
    onAny(fn) { this.any.push(fn); return this; }

    _activeWord(t) {
      for (const w of this.words) {
        if (t >= w.start && t < w.end) return w;
      }
      return null;
    }

    /** Actions matching the word being spoken at time t (plus the previous word for phrases). */
    actionsAt(t) {
      const out = [];
      const i = this.words.findIndex((w) => t >= w.start && t < w.end);
      if (i < 0) return out;
      const cur = String(this.words[i].w).toLowerCase().replace(/[^\w'-]/g, '');
      const prev = i > 0 ? String(this.words[i - 1].w).toLowerCase().replace(/[^\w'-]/g, '') : '';
      const push = (a) => { if (a && out.indexOf(a) < 0) out.push(a); };
      if (this.index.has(cur)) push(this.index.get(cur));
      if (prev && this.index.has(prev + ' ' + cur)) push(this.index.get(prev + ' ' + cur));
      return out;
    }

    /** Fire handlers for the current word. Call it from tl.onSeek. */
    seek(t) {
      const w = this._activeWord(t);
      const key = w ? w.start + '|' + w.w : null;
      if (key === this._last) return this;
      this._last = key;
      if (!w) return this;
      const acts = this.actionsAt(t);
      for (const a of acts) {
        const meta = this.actions[a] || {};
        const e = {
          action: a, word: w.w, start: w.start, end: w.end, t,
          visual: meta.visual || '', build: meta.build || '',
        };
        for (const fn of this.handlers.get(a) || []) fn(e);
        for (const fn of this.any) fn(e);
      }
      return this;
    }

    attach(tl, words) {
      if (words) this.withWords(words);
      tl.onSeek((t) => this.seek(t));
      this.seek(0);
      return this;
    }
  }

  global.Reactive = Reactive;
})(typeof window !== 'undefined' ? window : globalThis);
