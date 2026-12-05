# 30 · Text that reflows around an object

**Says:** the paragraph reorganizes around the object, even while it moves. The object stops being an
illustration beside the text and occupies the same place.
**Tier:** strong · ~120–128 KB (Pretext 16 KB gzip) · runs only while the object moves · no canvas.

## How it works
Measure the text once (Pretext `prepareWithSegments`). Each frame, ask for one line per free slice
(`layoutNextLine`) around the object's transformed outline. Static fallback: CSS `shape-outside: url()`
reads the cutout's alpha.

## Stack
`@chenglou/pretext` 0.0.9 (MIT, 48 KB, 16 KB gzip) via jsDelivr. Lines are `<span>`s positioned with
`transform`. The real paragraph stays for screen readers.

## Recipe
1. `await document.fonts.load(...)` before `prepareWithSegments`. The canvas font string must match the
   CSS.
2. Get the outline: per alpha row, min and max x → a polygon normalized to 0–1 (96×96 is enough).
3. Each frame, transform the points (position, rotation, scale) exactly as CSS transforms the image.
4. For each line band, the blocked interval = polygon extremes at that height + padding. Slices =
   column minus blocks. Discard narrow slices.
5. Call `layoutNextLine(prep, cursor, width)` per slice, position a pooled `<span>`, then set
   `cursor = line.end`.
6. Hide the static paragraph with a **clip** (not `display:none`) so screen readers keep it.
7. Draggable variant: the visitor drags the cutout into two columns, with inertia on release and a
   toggle to show the outline and slices.

```js
import { prepareWithSegments, layoutNextLine } from 'https://cdn.jsdelivr.net/npm/@chenglou/pretext@0.0.9/+esm';
await document.fonts.load('400 18px "Hanken Grotesk"');
const prep = prepareWithSegments(text, '400 18px "Hanken Grotesk"');   // same string as the CSS font
let cursor = { segmentIndex: 0, graphemeIndex: 0 };
for (let y = top; cursor && y < bottom; y += lineH) {
  for (const [x0, x1] of freeSlices(y, y + lineH, polygonAt(t))) {
    if (x1 - x0 < minSlice) continue;                          // 70 px mobile / 80 px desktop
    const line = layoutNextLine(prep, cursor, x1 - x0);
    if (!line) break;
    if (line.end.graphemeIndex > 0 && x1 - x0 < colWidth) continue; // would split a word: skip slice
    place(pool.next(), line.text, x0, y); cursor = line.end;
  }
}
```

## Pitfalls
- An `<img>` with `width`/`height` attributes and only width in CSS keeps the attribute height, so the
  object stretches and the outline doesn't match. Always set `height:auto`.
- A variable font with automatic `opsz` measures differently in canvas. Use a static font or fix the
  axes.
- Short text ends before the scene does when the object opens more slices. Write extra text and fade
  the bottom with `mask-image`.
- `shape-outside: url()` needs a same-origin image (CORS), or it becomes a rectangle.
- A narrow slice beside the object makes Pretext break a word mid-way ("encon / tram"). If
  `end.graphemeIndex > 0` in a slice narrower than the column, skip the slice.
- A small minimum slice leaves orphan words beside the object: use 70 px on mobile and 80 px on
  desktop.
- With two columns, both consume the same cursor, and the object can sit over the gap and block both
  at once.
- An 11 px label failed the checker at 390 (12 px minimum for captions).

## Budget (measured)
~1 ms per frame for 27 lines on an Apple M4. Two-column drag: 0.4–1 ms for 48–60 lines at 1440 and
1.5–3 ms at 390 DPR 2.

## Accessibility and fallback
The real paragraph is in the accessibility tree, and the line spans are `aria-hidden`. Reduced motion
shows one still layout. Without JS, the same text uses `shape-outside` (with `initial-letter` for a
drop cap).

## Don't use when
The text is long enough to scroll inside the scene (line breaks change under the reader's eye), or
text selection matters.

## References
Pretext Dynamic Layout (`pages/demos/dynamic-layout.ts`, `wrap-geometry.ts`) · Tejas Kumar "The
Thread" (a long essay with `animation-timeline` and anchor positioning).
