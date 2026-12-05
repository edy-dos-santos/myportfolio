# 36 · Custom axes and color fonts

**Says:** beyond weight and width, the letter's own design changes: stem thickness, x-height, depth,
glow, palette. The font becomes a material that reacts.
**Tier:** light · ~180–190 KB (one variable font of 100 KB–1 MB depending on axes) · no canvas.

## How it works
Request only the axes you use from Google Fonts. Tie each axis to a `calc()` on the progress
variable. Swap a COLR font's palette with `@font-palette-values`.

## Fonts (Google Fonts, OFL)
Roboto Flex (13 axes, including XOPQ YOPQ YTLC XTRA GRAD YTUC) · Nabla (COLRv1, EDPT, EHLT) · Honk
(MORF, SHLN) · Fraunces (SOFT, WONK) · Climate Crisis (YEAR) · Kalnia Glaze (COLRv1 with wdth and
wght).

## Recipe
1. List axes with ranges in the css2 URL:
   `family=Roboto+Flex:opsz,wdth,wght,XOPQ,YOPQ,YTLC,XTRA@8..144,25..151,100..1000,…`.
2. Write `font-variation-settings` with one `calc()` per axis. Use two halves of the scroll for
   different axes.
3. `@font-palette-values --name { font-family: X; override-colors: 0 #…, 3 #…; }` and
   `font-palette: --name`. Swap palettes per state.
4. Show axis values beside the text (text or `counter()`).

Demo: a temperature control **melts "chocolate"** via Climate Crisis' YEAR axis, and states the mass
in Kalnia Glaze, which **gains shine** (palette A) if the tempering curve is respected and goes **gray**
(palette B) if not.

```css
@font-palette-values --glossy { font-family: "Kalnia Glaze"; override-colors: 0 #3b1d0e, 1 #f3c58a, 2 #fff3df; }
@font-palette-values --bloom  { font-family: "Kalnia Glaze"; override-colors: 0 #6f6259, 1 #a89c92, 2 #cfc6bd; }
.state { font-family: "Kalnia Glaze"; font-palette: --glossy; }
.state.untempered { font-palette: --bloom; }
.melt  { font-family: "Climate Crisis"; font-variation-settings: "YEAR" calc(1979 + var(--t) * 40); }
```

## Pitfalls
- Roboto Flex with all axes is over 1 MB.
- `override-colors` is **by index**, and how many indices exist depends on the font. Check them with
  Wakamai Fondue or fontTools (Kalnia Glaze has 2 palettes of 9 colors).
- A width axis changes word length, so reserve space. At `wdth 125` the word overflows: measure
  `scrollWidth` and reduce the size on each axis or word change.
- Recording the slider's *rounded* value makes the chart stair-step, so store the real temperature.
- SVG labels in viewBox units become illegible at 390. Make them larger on mobile and right-align them.
- Be honest about meaning: Climate Crisis' YEAR axis represents Arctic ice. Using it for chocolate is a
  choice the page should declare, with the font's origin.

## Accessibility
Real text. Check the color font's contrast against the background. Reduced motion fixes one state.

## Don't use when
Body text (extreme axes are for display), or when the brand font lacks the axes.

## References
It's Nice That (Labil Grotesk with a custom "stbl" stability axis in the navigation) · ABC Dinamo
(custom ROND and TRIP axes) · Laurence Penney's Axis-Praxis (Amstelvar and Decovar, read with
opentype.js) · Typotheque.
