# 37 · Letters that come apart, and type as image

**Says:** the letter's outline turns into points that fall, gather and form something else, and the
photo is redrawn with the letters of its own word. Text and image become the same material.
**Tier:** strong · ~340–345 KB (opentype.js 67 KB gzip, WOFF 22 KB) · canvas 2D · draws only when
scroll changes.

## How it works
Read the font outline with opentype.js and sample it by length and by an interior grid, then animate
each point to a target. For type as image, sample the photo in cells and draw one letter per cell.

## Recipe: the word falls and returns as the fruit
1. `fetch` the WOFF → `parse` → `font.getPath(text, x, y, size).toPathData()`.
2. Split subpaths (on `M`) and sample each with `getPointAtLength` for the contour.
3. Interior: a jittered grid tested with `isPointInPath` on a `Path2D` of the same outline, with the
   **identity transform**.
4. Each point gets a target (a triangular heap on the floor, then the fruit silhouette from the
   cutout's alpha, colored from the photo) and a delay by x position. Interpolate with ease along an
   arc.
5. **Type as image:** reduce the photo to the grid (one pixel per cell). Letter size and weight come
   from luminance and color from the photo. Draw once per width. Finish with a lens under the finger.

```js
import { parse } from 'https://cdn.jsdelivr.net/npm/opentype.js@2.0.0/+esm'; // no default export
const font = parse(await (await fetch('YoungSerif.woff')).arrayBuffer());   // WOFF/TTF, not WOFF2
const d = font.getPath('semente', 0, 200, 220).toPathData(2);
const sub = d.split(/(?=M)/).map(s => { const p = document.createElementNS(SVGNS,'path'); p.setAttribute('d', s); return p; });
const contour = sub.flatMap(p => { const L = p.getTotalLength(); return Array.from({length: L/step}, (_,i) => p.getPointAtLength(i*step)); });
ctx.setTransform(1,0,0,1,0,0);                       // isPointInPath uses the CURRENT transform
const shape = new Path2D(d);
for (let y=0;y<H;y+=g) for (let x=0;x<W;x+=g){ const jx=x+rand()*g, jy=y+rand()*g; if (ctx.isPointInPath(shape,jx,jy)) inner.push({x:jx,y:jy}); }
```

## Pitfalls
- opentype.js 2.0 has no default ESM export, so use `import { parse }`.
- WOFF2 needs a decompressor, so use WOFF or TTF.
- `isPointInPath` uses the context's current transform. Reset it before testing.
- A dark mosaic disappears. Raise luminance (gamma ~0.7) before deciding size and color, use a
  high-contrast photo and stretch luminance by percentiles.
- Word and fruit in the center cover the text card. Put the word in the top third and the fruit on
  the right on desktop.
- Colors sampled from a shadowed fruit are dark on dark. Lighten targets 30% and grow the dot at the
  end.
- The same sampling gives 1,400 points on mobile and the fruit looks sparse. Use a 2.3 px step at 390.
- A visually hidden title at the top was read as a brand mark covered by the bar. Mark the *visible*
  title instead.

## Budget (measured)
~2k seeds in canvas 2D: 1–5 ms per frame. 5,400 points: 3–7 ms at 1440, and 2,400 points at 1.3–3 ms
at 390. Type as image with 10–11k letters takes 26–400 ms, once per screen width.

## Accessibility
The canvas is `aria-hidden`, the word exists as a visually hidden heading, and the photo has `alt`.

## Don't use when
The word must be read all the time, or on weak devices with many points (reduce sampling).

## References
Codrops "ASCII Logo (shape-aware)" (character chosen by shape, not only light), "WebGPU Gommage" (MSDF
text dissolving into dust and petals), "On-Scroll Blur Reveal" (SplitType + opentype.js + GSAP with
variable wdth) · Pretext "Variable Typographic ASCII".
