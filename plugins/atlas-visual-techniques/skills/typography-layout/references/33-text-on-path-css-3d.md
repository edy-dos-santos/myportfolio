# 33 · Text on a path and CSS 3D letters

**Says:** the phrase circles the object it talks about, the steps walk a route, the word gains
thickness. Path and volume express order and matter without illustration.
**Tier:** strong · ~440 KB · no canvas, no library · ~60 lines of JS to generate the outline and the
layers.

## How it works
SVG `textPath` with `startOffset` driven by scroll; CSS `offset-path` + `offset-distance`; copies of
the text at increasing `translateZ` inside `preserve-3d`; letters at `rotateY + translateZ` for a
cylinder.

## Recipe
1. **Phrase hugs the fruit:** get the outline from the cutout's alpha (extremes per row), smooth it
   with a moving average, and turn it into a `path` with Catmull-Rom. Enlarge it ~8% so text doesn't
   touch the object.
2. `startOffset = −p × length` (from `getTotalLength()`).
3. **Steps on a route:** `offset-path: path()` in pixels, rewritten on resize; `offset-rotate: auto`;
   `offset-distance = p × 150% − i × 19%`.
4. **Extrusion:** N copies with `translateZ(k × depth)`, color by `color-mix`, and the face with
   `background-clip: text`.
5. **Cylinder:** `rotateY(i × 360°/n) translateZ(radius)`. Detect back letters by angle and lighten
   them.

```css
.step { offset-path: var(--route); offset-rotate: auto;
        offset-distance: calc(var(--p) * 150% - var(--i) * 19%); }
.extrude > span { position:absolute; transform: translateZ(calc(var(--k) * -1.2px));
        color: color-mix(in oklab, var(--ink) calc(100% - var(--k) * 3%), black); }
.cyl > span { transform: rotateY(calc(var(--i) * 360deg / var(--n))) translateZ(var(--r)); }
```

## Pitfalls
- A short phrase on a long outline leaves an empty arc. Repeat the phrase or shorten the path.
- Long step labels on a route overlap, so space them by the longest word's length.
- 24 layers of large text are heavy on mobile, and 12 are enough.

## Accessibility
Put the path text in a visually hidden paragraph too. Extrusion copies are `aria-hidden`, and the
steps are an ordered list.

## Don't use when
Text must be read in one go (curved text reads slowly), or the brand's letters can't take distortion.

## References
Codrops "3D Text Animation on Scroll (Cylinder)" (preserve-3d + GSAP ScrollTrigger) · Displaay Type
Foundry (releases as 3D boxes covered in text, 71 `@property`) · Explora Journal (textPath created in
JS for curved titles).
