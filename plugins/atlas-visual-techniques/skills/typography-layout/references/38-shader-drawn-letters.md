# 38 · Letters drawn by shader, with no geometry or font

**Says:** the letter is not a font, texture or mesh. It is a formula in the fragment shader, so it can
be animated, recolored and exported at any size without loss.
**Tier:** strong · ~180 KB (page 30 KB, the rest Google Fonts) · one fullscreen pass at **up to
30 fps while the word is visible**, nothing off screen · WebGL2.

## How it works
Describe the shape as parameters (sheets, slits, folds) in a tiny data texture. In the shader, find
for each pixel the sheet and the thread by algebra, and only then compute the light. Because each
thread's offset is linear in its coordinate, every pixel traces back to the exact thread it lies on.

## Recipe ("letters in threads")
1. Describe each letter as up to **4 sheets of vertical threads**. Each sheet has columns (left or
   right half of a slit, whole or a fraction of the cell), top, bottom, and a type for each end: corner,
   arch over the slit, point, wedge or foot.
2. Convert each end into how far each sheet edge moves and at what height the fold happens. Pack 3
   texels per sheet into an RGBA32F texture, one row per letter (12×8 texels for A–Z), and read with
   `texelFetch`.
3. In the fragment shader, find the pixel's cell (letter). Across its sheets and the neighbors', find
   the thread: `psi = left + (x − left − offset) / scale`, with a fold curve that starts straight and
   ends lying down.
4. Coverage from the derivative of `psi` gives a one-pixel edge at any scale. Brightness by thread
   number, averaged over 4 samples per pixel, with light falling off from the sheet's top and bands
   over time.
5. Draw at **most 30 fps, only while visible**. Export a large PNG from the same shader into a
   renderbuffer (4096 px in one frame). Palettes come from CSS variables, and the word changes as you
   type.

## Pitfalls
- Fullscreen on a weak GPU or phone: measure. The original limits the word to 10 letters and offers
  light presets.
- High-density screens make thin threads shimmer. The original exports in tiles to go beyond 4× without
  exceeding canvas limits.
- It's not a font: no selectable text and no screen reader. Give the text in HTML beside it
  (`aria-live` when it changes).
- A palette set via an attribute selector (`[data-palette=x]`) also matches the button with that
  attribute, which loses contrast. Scope it to `:root[data-palette=x]`.
- A top sheet covering the bottom one erases the arch over the slit. Blend in proportion to what was
  already covered.
- Threads per letter that scale with resolution change the weave in the big PNG. Fix the count to the
  screen and let resolution give only sharpness.

## Accessibility and fallback
The canvas is `aria-hidden`, and the drawn word stays in HTML. Reduced motion shows one still frame.
Without WebGL2, show the word as text with CSS stripes.

## Don't use when
Text must be read at a glance or at small size (it's a blocky display letter, and M, N, O and U look
alike), for more than one short word, or on a page that already has another fullscreen effect.

## References
kubai087 "PRO Threads" (MIT): one fullscreen WebGL2 fragment shader with letters as sheets of
threads, nine palettes, PNG export up to 16384 px by tiles, 3D hero scenes (ring, Möbius, tunnel) and a
`<pro-threads>` web component.
