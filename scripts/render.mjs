#!/usr/bin/env node
/**
 * kaku-motion-design renderer
 *
 * Drives an HTML composition frame by frame in headless Chromium and pipes PNG frames
 * into FFmpeg (H.264 / yuv420p / faststart, optional AAC audio).
 *
 *   node render.mjs composition.html -o out.mp4
 *   node render.mjs composition.html -o out.mp4 --fps 30 --width 1080 --height 1920 --duration 8 --audio track.mp3
 *   node render.mjs composition.html -o out.mp4 --stills 0.4,1.5,3.0,5.5 --stills-dir qa/
 *   node render.mjs composition.html -o out.mp4 --frames-dir frames/     # keep PNGs, no encode
 *
 * Requirements: Node 18+, ffmpeg on PATH, puppeteer-core + a Chromium binary.
 * Chromium is found at CHROME_PATH or the usual system locations.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

// ---------------------------------------------------------------- args
function usage(code = 0) {
  console.error(`
Usage: node render.mjs <composition.html> -o <out.mp4> [options]

  -o, --out <file>        output mp4 (default: out.mp4)
      --fps <n>           frames per second (default: stage data-fps, else 30)
      --width <px>        frame width   (default: stage data-width, else 1080)
      --height <px>       frame height  (default: stage data-height, else 1920)
      --duration <sec>    duration      (default: stage data-duration, else 10)
      --from <sec>        start time (default 0)
      --audio <file>      audio track to mux
      --crf <n>           x264 quality, lower = better (default 16)
      --preset <name>     x264 preset (default medium)
      --stills <t,t,t>    also write PNG stills at these times
      --stills-dir <dir>  where stills go (default: ./qa)
      --stills-only       write the stills and exit (no encode)
      --frames-dir <dir>  write the PNG sequence here and skip encoding
      --chrome <path>     Chromium binary (default: CHROME_PATH or system)
      --quiet             no progress output
`);
  process.exit(code);
}

function parseArgs(argv) {
  const a = { _: [] };
  const need = new Set(['-o', '--out', '--fps', '--width', '--height', '--duration', '--from', '--audio', '--crf', '--preset', '--stills', '--stills-dir', '--frames-dir', '--chrome']);
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === '-h' || k === '--help') usage(0);
    if (need.has(k)) { a[k] = argv[++i]; continue; }
    if (k === '--quiet') { a.quiet = true; continue; }
    if (k === '--stills-only') { a['--stills-only'] = true; continue; }
    if (k.startsWith('-')) { console.error(`Unknown option: ${k}`); usage(2); }
    a._.push(k);
  }
  return a;
}

const args = parseArgs(process.argv.slice(2));
if (!args._.length) usage(2);

const compPath = path.resolve(args._[0]);
if (!fs.existsSync(compPath)) { console.error(`No such composition: ${compPath}`); process.exit(2); }

const outPath = path.resolve(args['-o'] || args['--out'] || 'out.mp4');
const framesDir = args['--frames-dir'] ? path.resolve(args['--frames-dir']) : null;
const stillsDir = path.resolve(args['--stills-dir'] || 'qa');
const stillsAt = args['--stills'] ? args['--stills'].split(',').map((s) => parseFloat(s.trim())).filter((n) => !isNaN(n)) : [];
const audioPath = args['--audio'] ? path.resolve(args['--audio']) : null;
if (audioPath && !fs.existsSync(audioPath)) { console.error(`No such audio: ${audioPath}`); process.exit(2); }

const log = (...m) => { if (!args.quiet) console.error(...m); };

// ---------------------------------------------------------------- environment
function loadPuppeteer() {
  const candidates = [
    'puppeteer-core',
    '/usr/lib/node_modules/puppeteer-core',
    '/usr/local/lib/node_modules/puppeteer-core',
    path.resolve('node_modules/puppeteer-core'),
  ];
  for (const c of candidates) { try { return require(c); } catch { /* keep looking */ } }
  console.error('puppeteer-core not found. Install it with:  npm install puppeteer-core');
  process.exit(1);
}

function findChrome() {
  const candidates = [
    args['--chrome'],
    process.env.CHROME_PATH,
    '/usr/local/bin/chromium',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/local/bin/google-chrome',
  ].filter(Boolean);
  for (const c of candidates) if (fs.existsSync(c)) return c;
  console.error('No Chromium found. Pass --chrome <path> or set CHROME_PATH.');
  process.exit(1);
}

// ---------------------------------------------------------------- main
const puppeteer = loadPuppeteer();
const chrome = findChrome();

const browser = await puppeteer.launch({
  executablePath: chrome,
  headless: true,
  args: [
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-gpu',
    '--disable-dev-shm-usage',
    '--hide-scrollbars',
    '--force-device-scale-factor=1',
    '--force-color-profile=srgb',
    '--autoplay-policy=no-user-gesture-required',
    '--font-render-hinting=none',
    // ES modules (e.g. three.module.min.js) cannot import from file:// without this
    '--allow-file-access-from-files',
  ],
});

try {
  const page = await browser.newPage();

  // ---- read the composition contract ------------------------------------
  await page.goto('file://' + compPath, { waitUntil: 'load' });
  const meta = await page.evaluate(() => {
    const s = document.querySelector('#stage');
    const d = s ? s.dataset : {};
    return {
      width: Number(d.width) || null,
      height: Number(d.height) || null,
      fps: Number(d.fps) || null,
      duration: Number(d.duration) || null,
    };
  });

  const width = Number(args['--width']) || meta.width || 1080;
  const height = Number(args['--height']) || meta.height || 1920;
  const fps = Number(args['--fps']) || meta.fps || 30;
  const duration = Number(args['--duration']) || meta.duration || 10;
  const from = Number(args['--from']) || 0;
  const crf = args['--crf'] || 16;
  const preset = args['--preset'] || 'medium';

  await page.setViewport({ width, height, deviceScaleFactor: 1 });
  // viewport change can reflow: reload so layout matches the frame size exactly
  await page.goto('file://' + compPath, { waitUntil: 'load' });

  // ---- draft scaling -----------------------------------------------------
  // When --width/--height differ from the stage size, scale the whole stage to fit.
  // This is how a 1080x1920 composition renders as a 540x960 draft without touching CSS.
  if (meta.width && meta.height) {
    const k = Math.min(width / meta.width, height / meta.height);
    const arAsked = width / height, arStage = meta.width / meta.height;
    if (Math.abs(arAsked - arStage) > 0.01) {
      log(`note: ${width}x${height} has a different aspect ratio than the stage (${meta.width}x${meta.height}) — scaling to fit`);
    }
    if (Math.abs(k - 1) > 1e-3) {
      await page.evaluate((kk) => { document.documentElement.style.zoom = String(kk); }, k);
    }
  }

  // ---- wait for readiness -----------------------------------------------
  await page.evaluate(async () => {
    if (window.__ready) { try { await window.__ready; } catch (e) { /* keep going */ } }
    if (document.fonts && document.fonts.ready) { try { await document.fonts.ready; } catch (e) {} }
    await Promise.all([...document.images].map((img) => img.complete ? 0 : new Promise((r) => { img.onload = img.onerror = r; })));
  });

  const hasSeek = await page.evaluate(() => typeof window.__seek === 'function');
  if (!hasSeek) {
    console.error('Composition has no window.__seek(t). Include engine.js and create a Timeline.');
    process.exit(1);
  }

  const totalFrames = Math.max(1, Math.round((duration - from) * fps));
  log(`render ${width}x${height} @ ${fps}fps · ${duration}s · ${totalFrames} frames · crf ${crf}`);

  // ---- <video> handling --------------------------------------------------
  // A video element seeks asynchronously: wait for its 'seeked' event (and one paint)
  // before the screenshot, or every frame shows the previous frame's video.
  const hasVideo = await page.evaluate(() => document.querySelectorAll('video').length > 0);
  const settle = async () => {
    if (!hasVideo) return;
    await page.evaluate(async () => {
      const vids = Array.from(document.querySelectorAll('video'));
      await Promise.all(vids.map((v) => (v.seeking
        ? new Promise((r) => v.addEventListener('seeked', r, { once: true }))
        : Promise.resolve())));
      await new Promise((r) => requestAnimationFrame(() => r(null)));
    });
  };

  // ---- stills ------------------------------------------------------------
  if (stillsAt.length) {
    fs.mkdirSync(stillsDir, { recursive: true });
    for (const t of stillsAt) {
      await page.evaluate((tt) => window.__seek(tt), t);
      await settle();
      const file = path.join(stillsDir, `still_${t.toFixed(2).replace('.', '_')}s.png`);
      await page.screenshot({ path: file, type: 'png', optimizeForSpeed: true });
      log(`  still ${file}`);
    }
  }

  // ---- frames-only mode --------------------------------------------------
  if (args['--stills-only']) {
    if (!stillsAt.length) { console.error('--stills-only needs --stills t,t,t'); process.exit(2); }
    log(`stills written to ${stillsDir}`);
  } else if (framesDir) {
    fs.mkdirSync(framesDir, { recursive: true });
    for (let i = 0; i < totalFrames; i++) {
      const t = from + i / fps;
      await page.evaluate((tt) => window.__seek(tt), t);
      await settle();
      const buf = await page.screenshot({ type: 'png', optimizeForSpeed: true });
      fs.writeFileSync(path.join(framesDir, `f_${String(i).padStart(5, '0')}.png`), buf);
      if (i % Math.max(1, Math.round(totalFrames / 10)) === 0) log(`  frame ${i}/${totalFrames}`);
    }
    log(`frames written to ${framesDir}`);
  } else {
    // ---- ffmpeg pipe -----------------------------------------------------
    const ffArgs = ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-'];
    if (audioPath) ffArgs.push('-i', audioPath);
    ffArgs.push(
      '-c:v', 'libx264',
      '-preset', String(preset),
      '-crf', String(crf),
      '-pix_fmt', 'yuv420p',
      '-movflags', '+faststart',
    );
    if (audioPath) ffArgs.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
    ffArgs.push(outPath);

    fs.mkdirSync(path.dirname(outPath), { recursive: true });
    const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
    let ffErr = null;
    ff.on('error', (e) => { ffErr = e; });
    ff.stdin.on('error', (e) => { ffErr = ffErr || e; });

    const step = Math.max(1, Math.round(totalFrames / 10));
    for (let i = 0; i < totalFrames; i++) {
      const t = from + i / fps;
      await page.evaluate((tt) => window.__seek(tt), t);
      await settle();
      const buf = await page.screenshot({ type: 'png', optimizeForSpeed: true });
      if (ffErr) break;
      if (!ff.stdin.write(buf)) await once(ff.stdin, 'drain');
      if (i % step === 0) log(`  frame ${i}/${totalFrames}`);
    }
    ff.stdin.end();
    const [code] = await once(ff, 'close');
    if (ffErr) throw ffErr;
    if (code !== 0) { console.error(`ffmpeg exited with code ${code}`); process.exit(1); }
    log(`done → ${outPath} (${(fs.statSync(outPath).size / 1048576).toFixed(1)} MB)`);
  }
} finally {
  await browser.close().catch(() => {});
}
