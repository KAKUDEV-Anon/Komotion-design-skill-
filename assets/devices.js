/* Kaku Devices — fill a device screen with the topic, and drive <video> from the timeline.
 *
 *   <div class="k-device k-device-phone"><div class="k-screen" id="phone"></div></div>
 *
 *   Devices.html('#phone', '<h1 style="font-size:64px">Launch</h1>');
 *   Devices.image('#tablet', './screenshot.png');
 *   Devices.video('#laptop', './clip.mp4', { start: 2.0, speed: 1 });
 *   Devices.attach(tl);          // every seek sets video.currentTime = start + t * speed
 *
 * The screen element is the first `.k-screen` inside the selector (or the selector itself).
 */
(function (global) {
  'use strict';

  function screenOf(sel) {
    const root = typeof sel === 'string' ? document.querySelector(sel) : sel;
    if (!root) throw new Error('[devices] no element for ' + sel);
    return root.classList && root.classList.contains('k-screen') ? root : root.querySelector('.k-screen') || root;
  }

  const Devices = {
    _videos: [],

    /** Put HTML (or a node) inside a device screen. Returns the screen element. */
    html(sel, content) {
      const el = screenOf(sel);
      if (typeof content === 'string') el.innerHTML = content;
      else { el.innerHTML = ''; el.appendChild(content); }
      return el;
    },

    /** Put an image inside a device screen. */
    image(sel, src, opts = {}) {
      const el = screenOf(sel);
      const img = document.createElement('img');
      img.src = src;
      img.alt = opts.alt || '';
      img.style.objectFit = opts.fit || 'cover';
      img.style.objectPosition = opts.position || 'center';
      el.innerHTML = '';
      el.appendChild(img);
      return img;
    },

    /** Put a video inside a device screen; it is seeked by the timeline, never played. */
    video(sel, src, opts = {}) {
      const el = screenOf(sel);
      const v = document.createElement('video');
      v.src = src;
      v.muted = opts.muted !== false;
      v.playsInline = true;
      v.preload = 'auto';
      v.style.objectFit = opts.fit || 'cover';
      el.innerHTML = '';
      el.appendChild(v);
      this._videos.push({ v, start: opts.start || 0, speed: opts.speed ?? 1, loop: opts.loop !== false });
      return v;
    },

    /** Drive every mounted video from the timeline. Call once, after the Timeline exists. */
    attach(tl) {
      tl.onSeek((t) => {
        for (const item of this._videos) {
          const v = item.v;
          if (!v.duration || !isFinite(v.duration)) continue;
          let want = item.start + t * item.speed;
          if (item.loop) want = want % v.duration;
          if (Math.abs(v.currentTime - want) > 0.02) {
            try { v.currentTime = want; } catch (e) { /* not seekable yet */ }
          }
        }
      });
      return this;
    },
  };

  global.Devices = Devices;
})(typeof window !== 'undefined' ? window : globalThis);
