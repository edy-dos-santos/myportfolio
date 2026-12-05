# 14 · Gooey and metaballs

**Says:** shapes that touch become one: liquid, dough, affinity. It suits food and cosmetics brands
and any idea of "joining".
**Tier:** light in the SVG route (~51 KB HTML, 16 KB gzip, no image or library) · fractions of a ms in
a shader.

## Three routes
1. **SDF with `smin`** in a fragment shader (see family 13). Animate `k` to separate and merge.
2. **Marching Cubes** (three.js `MarchingCubes.js`) when you need an actual mesh. It is CPU-heavy at
   high resolution.
3. **2D in the DOM:** HTML circles under an SVG filter, `feGaussianBlur` plus a high-contrast
   `feColorMatrix` on alpha. Paper Shaders' metaballs (Apache-2.0, ~8 KB) are a ready shader option.

```html
<svg width="0" height="0" style="position:absolute"><filter id="goo">
  <feGaussianBlur in="SourceGraphic" stdDeviation="12" result="b"/>
  <feColorMatrix in="b" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 20 -8" result="g"/>
  <feComposite in="SourceGraphic" in2="g" operator="atop"/>
</filter></svg>
<div class="blobs" style="filter:url(#goo)"> …circles… </div>
<div class="labels" aria-live="off"> …text, icons and hit areas in a SIBLING layer… </div>
```

## Gooey in a real interface (bill-splitting app demo)
The total splits into four drops, a menu opens into actions, a tab bar has liquid relief, and the
cursor merges into tags. A live chart shows the blur and the alpha cut. The three filter numbers are
exposed in a table.

## Pitfalls
- **Keep text, icons and click areas outside the filter**, in a sibling layer at the same
  coordinates. Inside it, the threshold eats everything smaller than the blur.
- Shapes in the same filter with a gap smaller than **~2.5 × the blur** merge. Compute gaps from the
  blur.
- Blur also mixes color: between white and near-black the join becomes a gray smear. Merge only
  shapes of neighboring colors, and mark state outside the filter.
- CSS px blur doesn't follow component size. Scale `stdDeviation` with the stage so the effect matches
  at 1440 and 390.
- Measure the stage with `ResizeObserver`. In WebKit the module ran before final layout, and the drops
  were born off screen.
- The filter gets expensive with many large elements, so limit the area.
- **Text that blurs and sticks into blobs before solidifying:** give each line its own filter and
  animate only `stdDeviation` (50 → 0). Opacity never changes, so the letters clump into blobs instead
  of simply blurring. One filter per line stops neighboring lines merging. Use one filter on the parent
  when you *want* them to merge.

## Budget (measured)
SVG version: 60 fps in all scenes at 1440 (887×818 stage) and at 390 DPR 2 (54 fps in the chart
chapter), and 60 fps in WebKit. Firefox shows a static, complete page.

## Accessibility
Decorative, so `aria-hidden`. Still under reduced motion.

## References
Codrops "Interactive Bubble Metaballs" (three.js with refraction) · Paper Shaders Metaballs ·
three.js Marching Cubes example · Maksym Ponomarenko (SplitText lines with a per-line goo filter).
