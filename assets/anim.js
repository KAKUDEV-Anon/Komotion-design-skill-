/* Kaku Anim — makes CSS keyframe animations seekable.
 *
 *   <script src="./anim.js"></script>
 *   KakuAnim.attach(tl);     // after the Timeline exists
 *
 * Every k-anim-* / k-loader* element is paused by this file (not by the CSS — the CSS may not
 * say so), and its animation-delay is set to -t on every seek, so the animation is a pure
 * function of t. Per-child stagger (e.g. .k-loader-dots i:nth-child(2)) is preserved: the base
 * delay is read once and then offset by -t.
 *
 * ONE TRANSFORM OWNER PER ELEMENT. A CSS animation's transform overrides the inline transform
 * the timeline writes, so an element that is animated by the timeline must not also carry a
 * transform-based .k-anim-* class — put that class on a wrapper. KakuAnim.conflicts() lists any
 * element that breaks this, and scripts/lint_runtime.mjs fails the render on it.
 */
(function (global) {
  'use strict';
  const SEL = '[class*="k-anim-"], [class*="k-loader"], [class*="k-loader"] *, .k-liquid';

  function baseDelay(el) {
    if (el.dataset.animBase === undefined) {
      const d = getComputedStyle(el).animationDelay || '0s';
      el.dataset.animBase = String(parseFloat(d) || 0);
    }
    return parseFloat(el.dataset.animBase) || 0;
  }

  /** Freeze every animated element so a frame is only ever what seek(t) says it is. */
  function pauseAll() {
    for (const el of document.querySelectorAll(SEL)) {
      el.style.animationPlayState = 'paused';
      if (!el.style.animationFillMode) el.style.animationFillMode = 'both';
    }
  }

  function seek(t) {
    const els = document.querySelectorAll(SEL);
    for (const el of els) {
      el.style.animationPlayState = 'paused';
      el.style.animationDelay = (-(t - baseDelay(el))) + 's';
      if (el.classList && el.classList.contains('k-liquid')) el.style.setProperty('--t', String(t));
    }
  }

  /** true when the named @keyframes rule animates transform (or translate/rotate/scale). */
  function keyframesTouchTransform(name) {
    const KEY = /transform|translate|rotate|scale/i;
    for (const sheet of Array.from(document.styleSheets)) {
      let rules;
      try { rules = sheet.cssRules; } catch (e) { continue; }
      if (!rules) continue;
      for (const rule of Array.from(rules)) {
        if (rule.type === 7 /* CSSRule.KEYFRAMES_RULE */ && rule.name === name) {
          for (const kf of Array.from(rule.cssRules || [])) {
            const st = kf.style;
            if (!st) continue;
            if (st.transform || st.translate || st.rotate || st.scale) return true;
            for (let i = 0; i < st.length; i++) {
              if (KEY.test(st[i])) return true;
            }
          }
          return false;
        }
      }
    }
    return false;
  }

  /** Elements where a CSS animation and the timeline both drive transform — the glitch. */
  function conflicts() {
    const out = [];
    for (const el of document.querySelectorAll(SEL)) {
      const name = getComputedStyle(el).animationName;
      if (!name || name === 'none') continue;
      const inline = el.style.transform && el.style.transform !== 'none';
      if (inline && keyframesTouchTransform(name)) out.push(el);
    }
    return out;
  }

  global.KakuAnim = {
    seek,
    pauseAll,
    conflicts,
    attach(tl) {
      pauseAll();
      tl.onSeek((tt) => seek(tt));
      seek(0);
      const c = conflicts();
      if (c.length) {
        console.warn('[KakuAnim] ' + c.length + ' element(s) have both a CSS transform animation and a ' +
          'timeline transform — move the .k-anim-* class to a wrapper:', c);
      }
      return this;
    },
  };

  // even without attach(), nothing is allowed to run in real time
  pauseAll();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', pauseAll);
  }
})(typeof window !== 'undefined' ? window : globalThis);
