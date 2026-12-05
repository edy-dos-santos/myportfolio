# 50 · Pixel, ASCII and dithering by code

**Says:** few colors or a single bit, organized by a visible algorithm. It reads as technical, retro or
screen-like, and weighs a fraction of the photo.
**Tier:** spectacular as a live 1-bit video screen (~586 KB with a 527 KB WebM). Offline PNGs are 6–48
KB.

Implemented in `scripts/treatments.py`.

## Treatments
- **Colored ASCII** `[ascii]`: each cell of the reduced image (120 columns) picks a character from a
  **70-glyph ramp** by luminance density, painted with the region's mean color. The generated `.txt`
  is **real text**, not an image disguised as text.
- **Atkinson, 1 bit** `[atkinson]`: each pixel becomes pure black or white, and only **3/4 of the error**
  spreads to six neighbors (half of Floyd–Steinberg's). That preserves contrast and gives the original
  Macintosh texture. 15–25 KB PNG.
- **Bayer 8×8 ordered** `[bayer]`: a recursive ordered threshold matrix compared per pixel with
  normalized luminance. No randomness, so the pattern is always the same. 6–12 KB PNG, the smallest.
- **Floyd–Steinberg on a fixed palette** `[fs]`: classic error diffusion onto a fixed 4-color brand
  palette instead of the optimal one. The photo adapts to the brand, not the reverse.

## Live 1-bit screen (WebGL2)
A color cocoa video becomes, every frame, a 1-bit screen: threshold, Bayer 8×8, **real Atkinson and
Floyd–Steinberg on the CPU**, **blue noise on the GPU**, and ASCII with measured letters. A swappable
palette recolors the whole page, and a table accepts the visitor's own file.
- **Error diffusion can't run in a fragment shader** (each pixel depends on the previous one). Read
  the reduced grid with `readPixels`, diffuse in JS and upload as an R8 texture: under 2 ms at 480×300
  (0.4–1.6 ms at 360×225 to 480×300).
- Reading the grid changes the active program (`useProgram` of the read step), so every read must
  happen **before** the draw's `useProgram`, or uniforms go to the wrong program and the console fills
  with `INVALID_OPERATION`.
- On video, error diffusion **boils** (dots change place every frame). Bayer and blue noise stay still,
  because the threshold depends only on position.
- Draw the ASCII glyph atlas at the **exact cell size in device pixels** and cut at 0.5 in the shader.
  Larger, with linear filtering, letters go gray and stop being 1-bit.

## Pitfalls
- Menlo (macOS) can't be redistributed. Use an OFL monospace (e.g. JetBrains Mono, IBM Plex Mono) to
  reproduce elsewhere.
- Pure-Python pixel loops are slow. numba speeds them up by dozens of times, or vectorize what you can.
- Pillow palettes need 256 entries. Pad with the last color, or `putpalette` fails.
- `repeat(n, 1fr)` with `aspect-ratio` cells overflows on mobile, so use `minmax(0, 1fr)`.
- Doto's period at heavy weight is a five-dot cross and reads as "+", so use titles without a final
  period.

## Accessibility
ASCII is real text (a separate .txt). The image is decorative.
