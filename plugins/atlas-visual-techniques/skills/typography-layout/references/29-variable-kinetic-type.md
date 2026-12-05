# 29 · Variable and kinetic type

**Says:** the word itself changes state: it thickens, softens, ripens. The letter's design carries the
process the text describes.
**Tier:** light · ~310 KB (one variable font 100–200 KB; the poster demo's HTML is 13 KB gzip) · no
canvas, no library · Firefox static.

## How it works
A variable font plus registered properties (`@property`) animated by `animation-timeline: view()`.
Each letter gets `--i`, and a delay of `--i` over the progress.

## Recipe: word that ripens on scroll (Fraunces opsz, wght, SOFT, WONK)
1. Split words into `<span>` per letter with `--i`, keeping `aria-label` on the whole word.
2. Register `--w`, `--s`, `--o` with `@property` (`<number>`) and animate them on the section's
   timeline.
3. `font-variation-settings: "wght" calc(...), "SOFT" calc(...)` from those properties and `--i`.
4. Show axis values with an `<integer>` property and `counter()`.
5. Fallback: ~10 lines of JS writing the same properties.

```css
@property --w { syntax:'<number>'; inherits:true; initial-value:300; }
@property --n { syntax:'<integer>'; inherits:true; initial-value:300; }
.word { animation: ripen linear both; animation-timeline: view(); animation-range: entry 20% cover 60%; }
@keyframes ripen { to { --w: 900; --n: 900; } }
.word span { font-variation-settings: "wght" clamp(300, calc(var(--w) - var(--i) * 40), 900), "SOFT" 100; }
.readout::after { counter-reset: n var(--n); content: "wght " counter(n); }
```

## Recipe: justified concert poster (Anybody wdth/wght near the cursor)
- Letters near the cursor or finger fatten and widen, while a **binary search narrows the others** so
  every line stays exactly justified.
- Scroll *velocity* drives `wdth`, `wght` and `YTUC` of Roboto Flex in a stack with per-line delay.
- A grid of letters vibrates by the wave equation. A paragraph pair compares `wght` against `GRAD`
  (grade changes weight without changing width).
- **One layout read per frame, after all writes**, corrects the remaining error. Width is not linear in
  the axes: interpolating 5×3 samples left ~6 px of error on a 560 px line, and 9×5 still ~2.5 px.
  With the read, it is under 0.3 px.

## Pitfalls
- `font-variation-settings` doesn't interpolate between computed values. Animate the registered
  properties, not the declaration.
- Weight changes width, so reserve space so you don't push the layout.
- Measuring letter widths before `document.fonts.load` resolves measures the fallback font (no axes).
  The table comes out constant and justification hits its limit.
- A line with `display:block` measures the container, not the text. Measure from the first letter's
  left edge to the last letter's right edge.
- Without `opsz` in the Google Fonts URL, Roboto Flex is fixed at opsz 14, where `wdth` 25–151 barely
  changes width (284 → 360 px). With opsz 144 the range is 92 → 492 px.
- Google Fonts `&text=` subsets without losing axes (243 KB → 60 KB), but anything outside the list
  falls back.
- On mobile, with no cursor, scroll must guide the lens, and the stack needs a light idle wave, or the
  page looks dead.

## Budget (measured)
Poster: Anybody 57 KB, Roboto Flex 5 axes subset 60 KB, Hanken Grotesk 35 KB. 60 fps at 1440 with the
cursor moving (≈4 ms per frame including one layout read) and 390 DPR 2 (≈1.7 ms).

## Accessibility
Real text and `aria-label` on the word. Reduced motion shows the words already "ripe".

## References
Pangram Pangram Foundry (the variable weight is the product, native `animation-timeline`) · Kott
Studio (typographic list with 70 `@property`; weight hierarchy replaces thumbnails) · Codrops "Dual
Wave Text Animation", "On-Scroll Text Motion" (GSAP Flip).
