# 40 · Frame sequences and triggered video

**Says:** the object rotates or assembles at render quality, with no live 3D. The page shows the
product as a film the visitor drives.
**Tier:** strong · ~1.4 MB · works on scroll. The decision is **control versus weight**: a sequence is
2–6 MB for 90 frames, and video is a fraction of that.

## Two routes
- **Sequence:** N pre-rendered images swapped in a canvas by scroll progress. Exact, reversible, heavy.
- **Video:** an MP4 or WebM played **on viewport entry** (what Apple does today, with HLS for the
  continuous product video), or with `currentTime` tied to scroll, which needs every frame to be a
  keyframe.

## Recipe
1. Render a turn of the object in ~90 WebP frames with the page background. Render offline from the
   model itself with three.js in headless Playwright.
2. **Canvas:** preload in **spaced order** (1, 45, 23, 67, …) so a coarse turn is ready early. Choose
   resolution from width and DPR, and serve half the frames below 760 px.
3. **Video for scrub:** `ffmpeg -g 1` makes every frame a keyframe. Otherwise seeks stall, especially
   in Safari.
4. **Triggered video:** `muted playsinline`, `play()` from an `IntersectionObserver`, pause on exit.

```js
const order = []; (function spread(a, b){ if (a > b) return; const m = (a+b)>>1; order.push(m); spread(a, m-1); spread(m+1, b); })(0, N-1);
order.forEach(i => { const im = new Image(); im.src = `f/${i}.webp`; frames[i] = im; });
function draw(p){ let i = Math.round(p*(N-1)); while (!frames[i].complete && i>0) i--; ctx.drawImage(frames[i],0,0,W,H); }
```

## Advanced: alpha video, exact frame, HLS per section
- A 3D object rendered **with alpha** floats over any page background. Use VP9 alpha for Chromium,
  HEVC-with-alpha for Safari, and stacked alpha (color over mask) in AV1 or H.264 as the universal
  fallback.
- Chrome may decode HEVC *without* the alpha channel when the MIME type doesn't distinguish the
  formats (`video/quicktime` versus `video/mp4`). List sources carefully and test.
- **Exact frame by scroll via WebCodecs** (Mediabunny): decode the precise frame instead of seeking a
  `<video>`.
- **HLS** (hls.js 1.7) with two qualities, attached only as the section approaches.

## Pitfalls
- Video scrub with a long GOP stalls in Safari. `-g 1` fixes it but enlarges the file.
- A large sequence blows mobile bandwidth, so serve half the frames below 760 px.
- None of the five Apple product pages read in 09/2026 uses a canvas frame sequence. They use sticky,
  triggered video and HLS.

## Accessibility
Reduced motion shows a static keyframe instead of the video or sequence. Video needs pause controls.

## References
Apple MacBook Pro and AirPods Pro (sticky + triggered video + masks, 40 clip-path rules) · Star Atlas
(pre-rendered game videos as backgrounds instead of the live engine) · Codrops "Video Projection" ·
Jake Archibald "Video with transparency" · Rotato "Transparent videos for the web" · hls.js demo ·
Mediabunny.
