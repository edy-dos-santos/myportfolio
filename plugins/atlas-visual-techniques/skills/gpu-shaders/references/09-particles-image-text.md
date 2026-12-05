# 09 · Particles that form image and text

**Says:** the same matter takes different shapes. The photo becomes a word, and the word becomes
another photo: "it's all the same thing, transformed".
**Tier:** spectacular in WebGL (80k points, ~850 KB with three.js). Light in canvas 2D (9k points,
~32 KB HTML, no library, 0 KB images).

## How it works
Sample pixels of the images and of the word (drawn in a 2D canvas) as target positions. Store every
target as attributes of *one* geometry and blend between them in the vertex shader.

## Recipe (WebGL)
1. Draw each image into a small canvas and read it with `getImageData`. Sample points weighted by
   color difference from the background.
2. Write the word with the font already loaded (`await document.fonts.ready`) and sample it the same
   way.
3. **Sort targets by x** so the transition sweeps left to right. Pairing by reading order crosses the
   word top to bottom.
4. In the shader, `mix` between targets and colors, plus curl noise with its **maximum amplitude
   mid-passage**.
5. Use three.js `Points` + `ShaderMaterial`. Sampling takes about 180 ms at load.

## Recipe (canvas 2D, Swiss type poster)
- Sample each word from the font glyph. Points flee the cursor or finger by spring plus repulsion and
  move word to word with scroll.
- Grid step = `√(inked area ÷ N)`, increased until it fits. All words use the **same N**, and extras
  repeat targets instead of floating loose.
- Isolate accents by diffing the word against its unaccented version (with a thick stroke on top) to
  give them their own color.
- **Color by distance to target** in four buckets, with one draw path per bucket. It makes the
  physics visible and keeps the cost low (0.7 ms of JS per frame at 1440 with 9,000 points).

## Pitfalls
- `three.module.min.js` from jsDelivr imports an unminified `three.core.js` (1.4 MB). Remap it to
  `three.core.min.js` in the import map.
- Wait for the font before sampling the word.
- `strokeText` on a variable font shows overlapping inner contours. Stroke on a separate canvas and
  clip with `destination-out` + `fillText`, leaving only the outer stroke.
- Apply the same `ctx.letterSpacing` to the sampling canvas and the outline canvas.
- Without a ghost cursor, nobody who doesn't move the mouse discovers the effect. It must disappear on
  the first real movement.

## Budget (measured)
80k points (32k on mobile) at 60 fps; ~1.46 MB uncompressed with three.js (~194 KB brotli). The
canvas 2D version runs 9,000 points at 60 fps at 1440 and 3,200 at 390 DPR 2 (0.3 ms), and draws
nothing when still.

## Accessibility and fallback
The word also exists in the DOM. Without WebGL, show static images. With reduced motion, show the
shapes still.

## References
Codrops "3d-app-template" (logo of particles dispersing on cursor) · Active Theory (particles and a
dark-glass logo before any word) · Abeto "Messenger", Awwwards Site of the Year 2025 (a whole 3D world
with zero characters of DOM text) · Codrops "Volatile Nexus".
