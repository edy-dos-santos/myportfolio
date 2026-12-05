# 32 · SVG filters on text

**Says:** the letter undergoes the process the word names: it bubbles, cracks, melts, turns to dust,
tears. The text stays text; only the painting changes.
**Tier:** light · ~540 KB demo · no library · attribute writes < 0.5 ms per frame.

## How it works
Declare the filter in a zero-size `<svg>`, apply `filter: url(#id)` to the HTML heading, and change
one or two primitive attributes with scroll. CSS can't animate primitive attributes, so this needs
script (or SMIL).

## Recipe: five filters
- One `<filter>` per effect, with a **tight region** (`x y width height`) and
  `color-interpolation-filters="sRGB"`.
- **Bubbles:** `feTurbulence` → `feDisplacementMap` (scale 0–70).
- **Dries and cracks:** `feMorphology` erode + `feTurbulence` thresholded by `feColorMatrix` as a mask
  (`feComposite in`).
- **Melts:** `feGaussianBlur` + `feColorMatrix` on alpha (×22 − 9), with letters in spans each
  offset differently.
- **Turns to dust:** two turbulences summed (`arithmetic`) → moving threshold → mask → displacement.
- **Tears:** clip an **inner** element with `clip-path` and apply the displacement filter on the
  **outer** one.

```html
<svg width="0" height="0" style="position:absolute">
  <filter id="boil" x="-5%" y="-20%" width="110%" height="140%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="0" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</svg>
<h2 style="filter:url(#boil)">ferve</h2>
<script>
const d = document.querySelector('#boil feDisplacementMap'); let last = -1;
function onProgress(p){ const s = Math.round(p * 70); if (s !== last) { d.setAttribute('scale', s); last = s; } }
</script>
```

## Pitfalls
- CSS doesn't animate primitive attributes. Use script and write only when the value changes.
- `clip-path` on the *same* element as the filter clips after the filter, so the edge stays straight.
  Put the clip on an inner element.
- `feTurbulence` over a fullscreen area is the most expensive primitive. Keep the region small and stop
  computing off scene.
- Find values first in Yoksel's SVG Filters Playground, then wire them to scroll.

## Accessibility
Text stays real and selectable. Under reduced motion, stop each filter at a readable intermediate
state.

## Don't use when
Body or small text (displacement destroys legibility), or many filtered scenes visible at once on
mobile.

## References
Codrops "On-Scroll SVG Filter Animations on Text" (6 turbulence and displacement pairs via GSAP
ScrollTrigger) · project://cult (red condensed type with turbulence and displacement, 20 `filter:
url()`) · Better Off "The Lookback" (SplitText + feTurbulence + textPath, difference on title) · Yoksel
SVG Filters Playground.
