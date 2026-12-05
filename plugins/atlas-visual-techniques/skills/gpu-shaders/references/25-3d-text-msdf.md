# 25 · 3D text and MSDF

**Says:** the word enters the same space as the object: it turns, dissolves, passes behind. It stays
sharp at any size and can remain readable to screen readers.
**Tier:** spectacular · ≈360 KB (troika and dependencies 48 KB gzip, three subset fonts 64 KB, HTML
19 KB gzip, no images) · WebGL.

## How it works
MSDF (multi-channel signed distance field): a pre-generated glyph atlas stores distance to the edge
in RGB, and the shader rebuilds a sharp outline at any scale. troika-three-text generates the atlas
in the browser. It is a **single-channel SDF per glyph, packed four glyphs per RGBA pixel**, not true
MSDF.

## Stack
troika-three-text 0.52 (MIT, 32 KB gzip) · msdf-atlas-gen for offline atlases · avoid three-bmfont-text
(unmaintained since 2020).

## Recipe
1. `new Text()` from troika with the brand font as a **local file**.
2. Put real text in the DOM, visually hidden, with the same content.
3. Dissolve: a threshold over noise applied to the glyph distance.
4. **Lay WebGL text exactly over the `<h1>`:** use the same font files in `@font-face` and troika, and
   read `fontSize`, `lineHeight`, `letterSpacing` and width from `getComputedStyle`. Put the camera at
   `(H/2)/tan(fov/2)` so 1 unit = 1 px. The HTML title is redrawn on top and dissolves by noise.
5. Curved text: a negative `curveRadius` bends outward (convex) with the cylinder axis behind, and
   `glyphGeometryDetail: 6` keeps the curve unbroken.
6. Custom shader hooks: `createDerivedMaterial` with `chained` runs your code before troika's, with
   access to `troikaGetFragDistValue` and `vTroikaGlyphUV`. Dust can read the same `sdfTexture` in the
   vertex shader (channel = glyph index mod 4).

## Pitfalls
- Check that the atlas includes accented glyphs (Portuguese needs 12 accents).
- Text only in canvas is neither read by screen readers nor indexed.
- **troika's worker stays open forever**, so tests never reach `networkidle`.
  `configureTextBuilder({ useWorker: false })` fixes it for a few thousand characters.
- At extreme zoom (×20 with `sdfGlyphSize: 128`) edges ripple and sharp corners round. That's the
  single-channel limit.
- troika reads WOFF but **not WOFF2**. Instance the variable font (fontTools instancer) and subset it
  to Latin-1, which gives ~20 KB per style with all accents.
- GLSL concatenated before three's shader must end in a newline, or the next `#define` glues on and the
  program won't compile.
- On mobile with the card pinned at the bottom, compute the 3D stage from each card's real height and
  start scene changes earlier (0.6 of the chapter), or the 3D text crosses the rising card.

## Budget (measured)
136 glyphs in a 2048×128 atlas. 60 fps at 1440×900 (min 59) and at 390×844 DPR 2, with up to 70k dust
points.

## Accessibility
Always mirror the text in the DOM.

## References
Codrops "Responsive and Accessible WebGL Text With Three.js and Troika", "Clair Obscur WebGPU Gommage
Effect" (MSDF text dissolving into dust and petals), "3D Text Animation on Scroll" · Blacklead Studio
threejs.paris (names turned into generative 3D typography).
