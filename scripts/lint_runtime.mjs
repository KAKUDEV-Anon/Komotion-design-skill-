#!/usr/bin/env node
/**
 * Runtime lint — the geometry checks the regex lint cannot do.
 *
 *   node lint_runtime.mjs composition.html [--samples 12]
 *
 * Loads the composition in headless Chromium, seeks it at N times across its duration and
 * asserts in the real DOM:
 *   * every visible text element sits inside the stage (nothing clipped off-frame)
 *   * every visible text element sits inside the platform safe area
 *     (top 288, bottom 672, left 96, right 192 on a 1080x1920 frame, scaled to the stage)
 *   * every [data-fit] element reports data-fits="true"
 *   * text contrast against its background is >= 3:1 (warning)
 *
 * Opt an element out with data-safe="off" (a decorative full-bleed word) or
 * data-contrast="off" (text on a gradient you control).
 *
 * Exit 1 on any error.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

function loadPuppeteer() {
  for (const c of ['puppeteer-core', '/usr/lib/node_modules/puppeteer-core', '/usr/local/lib/node_modules/puppeteer-core']) {
    try { return require(c); } catch {}
  }
  console.error('puppeteer-core not found — npm install puppeteer-core');
  process.exit(1);
}

function findChrome() {
  const cands = [process.env.CHROME_PATH, '/usr/local/bin/chromium', '/usr/bin/chromium',
    '/usr/bin/chromium-browser', '/usr/bin/google-chrome', '/usr/local/bin/google-chrome'].filter(Boolean);
  for (const c of cands) if (fs.existsSync(c)) return c;
  console.error('no Chromium found — set CHROME_PATH');
  process.exit(1);
}

const args = process.argv.slice(2);
const comp = args.find((a) => !a.startsWith('--') && isNaN(Number(a)));
const samplesArg = args.indexOf('--samples');
const samples = samplesArg >= 0 ? Number(args[samplesArg + 1]) : 12;
if (!comp) { console.error('usage: node lint_runtime.mjs composition.html [--samples 12]'); process.exit(2); }

const browser = await loadPuppeteer().launch({
  executablePath: findChrome(),
  headless: true,
  args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage', '--allow-file-access-from-files'],
});
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
await page.goto('file://' + path.resolve(comp), { waitUntil: 'load' });
await page.evaluate(async () => {
  if (window.__ready) await window.__ready;
  if (document.fonts && document.fonts.ready) await document.fonts.ready;
});

const info = await page.evaluate(() => {
  const s = document.querySelector('#stage');
  return { w: Number(s?.dataset.width || 1080), h: Number(s?.dataset.height || 1920),
           dur: Number(s?.dataset.duration || 8) };
});

const errors = [];
const warnings = [];

for (let i = 0; i < samples; i++) {
  const t = (info.dur * i) / samples + 0.01;
  const res = await page.evaluate((tt) => {
    window.__seek(tt);
    const stage = document.querySelector('#stage');
    const sr = stage.getBoundingClientRect();
    const SAFE = { top: 288 / 1920, bottom: 672 / 1920, left: 96 / 1080, right: 192 / 1080 };
    const sx0 = sr.left + sr.width * SAFE.left;
    const sx1 = sr.right - sr.width * SAFE.right;
    const sy0 = sr.top + sr.height * SAFE.top;
    const sy1 = sr.bottom - sr.height * SAFE.bottom;

    const errs = [], warns = [];
    const optedOut = (el, key) => {
      let n = el;
      while (n && n !== stage.parentElement) {
        if (n.dataset && n.dataset[key] === 'off') return true;
        n = n.parentElement;
      }
      return false;
    };
    const walker = document.createTreeWalker(stage, NodeFilter.SHOW_TEXT);
    const seen = new Set();
    const parse = (c) => {
      const m = (c || '').match(/rgba?\(([^)]+)\)/);
      if (!m) return null;
      const p = m[1].split(',').map((x) => parseFloat(x));
      return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
    };
    const lum = ({ r, g, b }) => {
      const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
      return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
    };
    const bgOf = (el) => {
      let n = el;
      while (n && n !== document.documentElement) {
        const c = parse(getComputedStyle(n).backgroundColor);
        if (c && c.a > 0.5) return c;
        n = n.parentElement;
      }
      return { r: 11, g: 11, b: 15, a: 1 };
    };

    let n;
    while ((n = walker.nextNode())) {
      const text = (n.textContent || '').trim();
      if (!text) continue;
      const el = n.parentElement;
      if (!el || seen.has(el)) continue;
      seen.add(el);
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) < 0.5) continue;
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      const label = text.slice(0, 36);

      // an element that is still flying in is allowed to be anywhere — only judge it at rest
      const atRest = (() => {
        window.__seek(tt + 0.06);
        const r2 = el.getBoundingClientRect();
        window.__seek(tt);
        return Math.abs(r2.left - r.left) < 1 && Math.abs(r2.top - r.top) < 1 && Math.abs(r2.width - r.width) < 1;
      })();
      if (atRest) {
        if (r.left < sr.left - 2 || r.top < sr.top - 2 || r.right > sr.right + 2 || r.bottom > sr.bottom + 2) {
          errs.push({ kind: 'out-of-frame', text: label });
        }
        if (!optedOut(el, 'safe')) {
          if (r.left < sx0 - 2 || r.top < sy0 - 2 || r.right > sx1 + 2 || r.bottom > sy1 + 2) {
            errs.push({ kind: 'outside-safe-area', text: label,
                        box: [Math.round(r.left - sr.left), Math.round(r.top - sr.top),
                              Math.round(r.width), Math.round(r.height)] });
          }
        }
      }
      if (!optedOut(el, 'contrast')) {
        const fg = parse(cs.color), bg = bgOf(el);
        if (fg && fg.a > 0.5) {
          const L1 = lum(fg), L2 = lum(bg);
          const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
          if (ratio < 3) warns.push({ kind: 'low-contrast', text: label, ratio: Number(ratio.toFixed(2)) });
        }
      }
    }
    for (const el of stage.querySelectorAll('[data-fit]')) {
      if (el.dataset.fits === 'false') errs.push({ kind: 'does-not-fit', text: (el.textContent || '').trim().slice(0, 40) });
    }

    // ---- CSS animations must be frozen, and must not fight the timeline ----------
    const kfTouchesTransform = (name) => {
      for (const sheet of Array.from(document.styleSheets)) {
        let rules;
        try { rules = sheet.cssRules; } catch (e) { continue; }
        if (!rules) continue;
        for (const rule of Array.from(rules)) {
          if (rule.type === 7 && rule.name === name) {
            for (const kf of Array.from(rule.cssRules || [])) {
              const st = kf.style;
              if (!st) continue;
              if (st.transform || st.translate || st.rotate || st.scale) return true;
              for (let i = 0; i < st.length; i++) {
                if (/transform|translate|rotate|scale/i.test(st[i])) return true;
              }
            }
            return false;
          }
        }
      }
      return false;
    };

    for (const el of stage.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      const name = cs.animationName;
      if (!name || name === 'none') continue;
      const tag = (el.id ? '#' + el.id : el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : el.tagName.toLowerCase());
      if (cs.animationPlayState === 'running') {
        errs.push({ kind: 'animation-running', text: tag });
      }
      const inline = el.style.transform && el.style.transform !== 'none';
      if (inline && kfTouchesTransform(name)) {
        errs.push({ kind: 'anim-transform-conflict', text: tag + ' (' + name + ')' });
      }
    }

    return { errs, warns };
  }, t);
  for (const e of res.errs) errors.push({ t: Number(t.toFixed(2)), ...e });
  for (const w of res.warns) warnings.push({ t: Number(t.toFixed(2)), ...w });
}

await browser.close();

const dedupe = (arr, keyf) => {
  const m = new Map();
  for (const x of arr) m.set(keyf(x), x);
  return [...m.values()];
};
const e2 = dedupe(errors, (x) => x.kind + x.text);
const w2 = dedupe(warnings, (x) => x.kind + x.text);

for (const e of e2) console.log(`ERROR t=${e.t}s ${e.kind}: "${e.text}" ${e.box ? JSON.stringify(e.box) : ''}`);
for (const w of w2) console.log(`warn  t=${w.t}s ${w.kind}: "${w.text}" ratio ${w.ratio}`);
console.log(`\nruntime lint — ${samples} samples · ${e2.length} errors · ${w2.length} warnings`);
process.exit(e2.length ? 1 : 0);
