# 49 · Print and engraving simulated from a photo

**Says:** the same photo becomes a press proof, risograph, screen print, engraving, photocopy or
cyanotype. The print process carries era, craft and tone, from the luxury of engraving to the
informality of a photocopy, without any new image.
**Tier:** strong · ~1.3 MB page · offline treatments ship as static WebP or SVG; the live risograph is
WebGL2 (114 KB initial load) with zero cost when still.

Implemented in `scripts/treatments.py` (names in brackets).

## Treatments (recipe and the detail that sells it)
- **CMYK halftone** `[cmyk]`: CMYK separation with simple gray removal (**K only enters after the 12th
  percentile of darkness**). Four AM halftone screens at the classic offset angles **C 15°, M 75°,
  Y 0°, K 45°**, each multiplied over the paper in C, M, Y, K order. Supersample 3× so dot edges don't
  alias. *Without gray removal, black contaminates the midtones before reaching the screen.*
- **Two-ink risograph** `[riso]`: blue = inverted luminance, pink = red minus green and blue, plus
  saturation. Each is an AM screen with **drum grain** (low-frequency noise multiplying density, the
  roller inking unevenly) and a slight **registration offset**. *The misregistration and ink failure are
  deliberate: without them it reads as digital.* Blue takes the shadows and pink the midtones, because
  the same curve on both gives a uniform purple. Stack the plates with `mix-blend-mode: multiply` on the
  page, and the purple overprint appears where no one painted it.
- **Five-ink screen print** `[screenprint]`: k-means in RGB to 5 flat inks (the lightest becomes the
  paper), color pushed **+25% more saturated**, a screen edge (high-frequency noise eroding the mask)
  and a small per-layer offset. *Plain k-means gives dull ink.*
- **Weighted Voronoi stippling** `[stipple]`, Secord 2002: N points migrate over 40 Lloyd iterations
  to the density-weighted centroid of their region, with radius proportional to local mass. Output is
  SVG (730 KB–1 MB raw, 126–174 KB gzip). *Low-key photo (mean < 0.42): invert, stippling the lights on
  dark.*
- **Line engraving** `[engraving]`: parallel horizontal lines whose **thickness grows in the dark**
  and whose vertical position **undulates following smoothed luminance**, like banknote and newspaper
  portraits. *A 5 px pitch is the minimum that still reads as line in the browser.*
- **Linocut** `[linocut]`: solid black with white gouges in the midtones. **Hatch direction follows the
  gradient of smoothed luminance**, with morphological opening for irregular cuts. *Compute local
  contrast (luminance minus a heavily smoothed version) before the hatch direction, or black covers the
  midtones.*
- **Worn photocopy** `[photocopy]`: contrast stretched to clipping (luminance 0.30–0.66), toner grain
  by thresholded noise, radial vignette and thin vertical streaks, with a fixed seed.
- **Cyanotype** `[cyanotype]`: luminance mapped to Prussian blue (shadow) and near-white (light), with
  fractal tone irregularity and a **mask of horizontal brush bands, each with its own start and end**,
  plus a chemical halo. *Without per-band variation the edge is a perfect rectangle and gives away the
  computer.*

## Live risograph (WebGL2)
Scroll separates the blue and pink plates, misaligns registration and enlarges the screen. At the
end, the visitor swaps photo, ink, line screen and registration, with a **thread counter (loupe)
under the cursor**.
- `smoothstep(v − threshold)` screening paints half a dot at the cell center even at zero density, so
  the margin looks dotted. Multiply by `smoothstep(0, .03, v)`.
- An accented identifier in GLSL (e.g. `retícula`) breaks compilation.
- `toDataURL` outside the draw frame comes out black with `preserveDrawingBuffer: false`, so draw and
  read in the same task.
- With a fixed stage on mobile, the text card must be sticky right under it.

## Budget (measured, Apple M4, 960–1200 px)
CMYK 19–26 s per image, 430–630 KB WebP · riso 3–51 s · screen print 3.5–4.5 s, 84–213 KB · stipple
1.4–4.1 s · engraving 0.08–1.4 s (fastest), SVG 96–135 KB gzip · linocut 1.6–4.7 s · photocopy
0.4–2.7 s · cyanotype 1.4–14 s. A riso poster's plates at 2000 px are 650 KB + 457 KB WebP with alpha.

## Accessibility
Static image with alt text describing the treatment. No dependence on motion or script.
