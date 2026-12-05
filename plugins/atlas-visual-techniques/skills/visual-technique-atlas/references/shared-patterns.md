# Shared engineering contract

These rules showed up again and again in the pitfalls of the 77 Atlas demos. Apply all of them to
any technique from this plugin.

## 1. Draw only when something changes

- Write the scene as a **pure function of progress**: `render(p)` with `p ∈ [0,1]`. Going back is
  then the same code from 1 to 0. A test can freeze any frame. Reduced motion, print and PDF can show
  the final state with no extra code.
- The loop runs only during drag, inertia, transitions or while ink is still fresh. When the scene
  is idle it draws **0 frames per second**. Every demo was checked for this.
- Stop when the value converges: add a dead band (e.g. 0.35° for a sensor, or a threshold on
  velocity), otherwise sensor jitter or float noise keeps `requestAnimationFrame` alive forever.
- Pause off screen with an `IntersectionObserver` (`rootMargin: '400px'` for heavy scenes) and on
  `visibilitychange`. Pausing is not resetting: keep calibration, zero point and state.
- Multiplying an effect by a zero uniform does not save GPU time. To really save it, remove the pass
  (swap the `outputNode`, skip the draw).
- Time-based decay must be frame-rate independent: `decay ** (dt * 60)`, not a fixed multiply per
  frame. A fixed multiply fades twice as fast on 120 Hz screens.

## 2. Fallback ladder (from content down)

1. **Content first.** Put the real `<h1>`, paragraphs and `<img>` in the DOM. The canvas sits on top
   with `aria-hidden="true"`. To hide a duplicate, use a visually hidden clip, not `display:none`.
2. **No WebGPU:** use `new THREE.WebGPURenderer({ forceWebGL: true })`. Ask for the adapter first
   and pass `forceWebGL` when there is none, which avoids a console warning.
3. **No WebGL or WebGL2** (check `EXT_color_buffer_float` and framebuffer completeness for
   simulations): show a static image of the same scene, rendered from the effect itself.
4. **No `animation-timeline`:** dynamically `import()` GSAP plus ScrollTrigger and drive the *same*
   `@keyframes` through `document.getAnimations()` by setting `currentTime`. The choreography exists
   only once (see `scroll-narrative-interaction/references/39-pin-and-scrub.md`).
5. **CDN down:** `await import()` the library *inside* `try`, so `catch` can mount the fallback. A
   static import fails before the `try` runs.
6. **No WebGL at module top level:** wrap the code in `async function start()` rather than calling
   `throw`. A top-level throw shows up as a page error.

Tell the visitor which path is running, for example a small caption such as "CSS native" or "GSAP
fallback".

## 3. Reduced motion (`prefers-reduced-motion: reduce`)

- Show the **settled, complete, readable** state, never an empty or broken one.
- For simulations (fluid, cloth, physics), run 160–240 steps off screen without showing them, then
  freeze.
- For scroll stories, switch each step at once (`animation-timing-function: step-end`) and show
  counters at their final value. Check the thresholds, or images can appear without their text.
- For grain, freeze it. `film()` in three.js uses global time, which does not stop, so write grain in
  your own node.
- For video, set no `src` and keep the poster, so a paused `preload=auto` video doesn't hold a
  connection.
- Under reduced motion, never turn on a sensor.
- Declare loop handles (`let request`) at the top of the module. Calling the frame function before
  `let` is declared crashes only in reduced motion (temporal dead zone).

## 4. Resolution and load

- Cap DPR at 1.5 for GPU scenes and use **adaptive resolution**: measure FPS in the first seconds and
  lower the scale if it drops below ~38–48 fps. SDF raymarching renders at 0.5–0.85 of the screen
  and upscales.
- Use fewer instances or particles on mobile, typically 30–40% of desktop.
- Raymarching and fullscreen passes cost per pixel: doubling resolution quadruples the cost.
- When a framebuffer-bound texture changes size, create a new texture. Resizing in place froze the GPU
  on ANGLE/Metal.
- Too many WebGL contexts exceed the browser limit and stutter. Share one context, render at each
  stage's size, and `drawImage` into 2D canvases only when something changes.
- Generate expensive per-element assets (displacement maps, glyph atlases) only when an
  `IntersectionObserver` first sees the element. `ResizeObserver` fires on first observe and would
  compute everything at load.

## 5. Mobile and touch

- On a stage that drags horizontally, use `touch-action: pan-y` so vertical scroll still belongs to
  the page. With `touch-action: none` on a large stage, the page traps scrolling.
- For drag-to-grab in 3D, decide in a non-passive `touchstart`, and `preventDefault()` only when the
  raycast hits a piece.
- With a pinned stage at the top, the chapter text must be sticky right under it, measured with
  `ResizeObserver`. Otherwise blank screens appear between chapters.
- Effects that need a cursor need a replacement: touch, tilt, scroll, or an idle wave. Use a "ghost
  cursor" that repeats the gesture until the first real input.
- `img` with `width` and `height` attributes but only width set in CSS keeps the attribute height.
  Always set `height:auto`.
- Use `minmax(0,1fr)`, not `1fr`, when cells have `aspect-ratio`, and `overflow-x: clip` on containers
  with rotated items.

## 6. Contrast and layering

- Run axe on every scene. Several brand accents failed (for example terracotta `#a8482a` on
  `#d4ccc0`) and needed a darker variant (`#8a361d`). The minimum caption size checked was 12 px at
  390 px width.
- Text never sits under an effect. Add a veil behind the card that scales with background
  brightness. For additive and bloom particles, kill the sprites *in the shader* inside the visible
  card's rectangle, because a CSS veil doesn't protect text from additive blending.
- Put content panels in a strip below the stage, not over the scene.

## 7. Assets and color

- **16-bit data** (depth, elevation) becomes 8 bits when the browser reads a PNG. Store the high byte
  in R and the low byte in G, and rebuild it in the shader.
- Convert vertex colors from sRGB to linear on load, or the object looks almost white. Prefer
  `NeutralToneMapping` over ACES when the render must match a photo.
- Fonts: `await document.fonts.load(...)` before measuring, sampling or laying out text in canvas.
  Otherwise you measure the fallback font, which has no axes. The canvas font string must match the
  CSS.
- three.js from a CDN: `three.module.min.js` imports an unminified `three.core.js` (1.4 MB), so remap
  it to `three.core.min.js` in the import map. Import addons by full CDN URL, and pin versions.
- three r186: `PCFSoftShadowMap` was removed. Use `PCFShadowMap` with `shadow.radius`. r187 removes
  APIs deprecated since r177, so read the migration guide before upgrading.
- Cutouts: semi-transparent edge pixels keep the old background color, which shows as a light fringe.
  Pull the core color into the edge, un-premultiply where alpha is high, erode alpha by 1 px, and
  measure before and after.

## 8. Measuring and stating consequences

Measure every piece and report it in plain words:

- **Weight**: transferred bytes (gzip or brotli), split into library, page, images and fonts.
- **Frame rate**: 1440×900 and 390×844 at DPR 2 (or the capped DPR). Use Chromium headless with
  ANGLE/Metal or a real GPU, vsync on, plus an uncapped figure for headroom.
- **Idle draws per second**: this should be 0 unless the family is continuous by nature.
- **Tier**: light, strong or spectacular, plus "needs WebGL/WebGPU" and what the fallback looks like.
- Desktop numbers do not carry over to a mid-range phone, which is several times slower. Say so.

Testing notes:
- Headless Chromium needs `--enable-unsafe-webgpu` for WebGPU. Test both backends (for example
  `?gl=1` to force WebGL2).
- Playwright WebKit and `WKWebView.takeSnapshot` paint neither `backdrop-filter` nor
  `preserve-3d`, so their screenshots only prove layout and console output. In WebKit, check 3D
  through `getBoundingClientRect`.
- To inspect a View Transition, record frames with `Animation.setPlaybackRate(0.1)` over CDP, or wait
  more than 2 s on mobile before taking the screenshot.
- Long-lived workers, such as troika's, and paused `preload=auto` videos stop `networkidle` from
  ever firing.
- When reading a shader's output back, draw and read in the same task. With
  `preserveDrawingBuffer:false`, `toDataURL` outside the frame returns black.
