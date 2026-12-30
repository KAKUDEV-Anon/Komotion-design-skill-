/* Kaku Fit — pick the largest font size that still fits its box.
 *
 *   <link rel="stylesheet" href="./kit.css">   (optional)
 *   <script src="./fit.js"></script>
 *   Fit.run();                      // every [data-fit] element gets sized
 *   Fit.check();                    // returns the ones that could not fit at the minimum
 *
 * Mark an element with data-fit and, optionally, data-max-lines / data-min / data-max:
 *   <h1 data-fit data-max-lines="2" style="width:900px">Your headline here</h1>
 *
 * A headline that has to be shrunk below data-min is too long for one screen — Fit marks it
 * data-fits="false" so the QA pass can fail it instead of shipping a 28 px title.
 */
(function (global) {
  'use strict';

  function lineCount(el) {
    const cs = getComputedStyle(el);
    const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.15;
    return Math.round(el.scrollHeight / lh);
  }

  function fit(el, opts = {}) {
    const lines = Number(el.dataset.maxLines || opts.maxLines || 3);
    const min = Number(el.dataset.min || opts.min || 56);
    const max = Number(el.dataset.max || opts.max || 240);
    const box = el.clientWidth || el.parentElement.clientWidth;
    let lo = min, hi = max, best = 0;
    for (let i = 0; i < 12; i++) {
      const mid = (lo + hi) / 2;
      el.style.fontSize = mid + 'px';
      const ok = lineCount(el) <= lines && el.scrollWidth <= box + 1;
      if (ok) { best = mid; lo = mid; } else hi = mid;
    }
    el.style.fontSize = (best || min) + 'px';
    el.dataset.fits = best >= min ? 'true' : 'false';
    return best || min;
  }

  global.Fit = {
    fit,
    run(opts = {}) {
      document.querySelectorAll('[data-fit]').forEach((el) => fit(el, opts));
      return this;
    },
    /** Elements that could not fit at their minimum size. */
    check() {
      return [...document.querySelectorAll('[data-fit]')]
        .filter((el) => el.dataset.fits === 'false')
        .map((el) => el.textContent.trim().slice(0, 48));
    },
  };
})(typeof window !== 'undefined' ? window : globalThis);
