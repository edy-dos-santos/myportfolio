# 31 · Editorial page with text and image in the same layer

**Says:** in a long feature, headline, photo and column share the same space. The fruit pierces the
word, the photo dissolves into paper, the letter changes color with what's below. You can't tell where
the image ends and the text begins.
**Tier:** light · ~690–708 KB (page 15 KB; masks 27–40 KB each; photos are most of it) · nothing per
frame besides `animation-timeline` progress · Firefox static.

## Stack
Cutouts with alpha. Native CSS: `mask-image`, `mask-composite`, `shape-outside`, `mix-blend-mode`,
`background-clip`, `box-decoration-break`, `clip-path`. Pretext only for a reflow scene (family 30).

## Recipe
1. **Object through the word:** use two overlaid copies of the title with the object between them. The
   front copy gets `mask-image: linear-gradient(<axis angle>, #000 c, transparent c+0.35%)`, with `c`
   from scroll. Alternatively give letters alternating `z-index` with the object between them.
2. The copies **must not be inside an element with `transform`, `translate` or `opacity`**. That
   creates a stacking context, and the object's `z-index` won't interleave.
3. **Photo dissolving into paper:** a fixed grainy edge plus a moving ramp, composed with
   `mask-composite`. An **empty float with `shape-outside` using the same gradient** and
   `shape-image-threshold: .5` makes the text margin follow the dissolving edge.
4. **Phrase that changes color mid-letter:** use `mix-blend-mode: exclusion` with the paper color, so
   it's dark on paper and light on the photo. Remove `z-index` from the column container, or the blend
   can't see the photo. Alternative without blend: two fixed copies, one per section, each cut by its
   section's `clip-path: inset(0)`. They swap color exactly at the boundary.
5. **Text over a photo:** a translucent background per line (`box-decoration-break: clone`).

```css
.title-front { mask-image: linear-gradient(var(--axis), #000 calc(var(--c) * 1%), transparent calc(var(--c) * 1% + .35%)); }
.photo { mask-image: url(grain-edge.png), linear-gradient(to bottom, #000 var(--ramp), transparent);
         mask-composite: intersect; }
.margin-float { float: left; width: 40%; height: 100%;
                shape-outside: linear-gradient(to bottom, #000 var(--ramp), transparent);
                shape-image-threshold: .5; }
```

## Pitfalls
- A wide block beside a float gets pushed under the float, so position the big title absolutely.
- `shape-outside` ignores `rotate`. Don't rotate the image that shapes the text.
- `exclusion` over mid-tones gives gray. It works when the background is light on one side and dark on
  the other.
- An object too large covers the letters and the word vanishes. Size it in `em` (1.62) so it crosses
  only three letters, anchored by script to the center of the "h" after `document.fonts.ready`.
- `right` on an absolute element is measured from the parent's *padding box*. Adding the gutter again
  overshot the window by 40 px.
- A noise edge with a short transition reads as torn paper. Use a wide transition and two-scale noise
  for a dissolve.
- `clip-path: inset(0)` on a section also clips its `position: fixed` child. Use that deliberately for
  the two-copy color switch.
- `<code>` inside a paragraph with `display:flex` becomes its own column, so wrap the text in a span.

## Accessibility
The real title is in the DOM, and the front copy is `aria-hidden`. Check contrast per scene. Reduced
motion shows still scenes in a readable state.

## Don't use when
In reference or skim-reading text, or when there are no good cutouts of the object.

## References
Óscar Pérez "Money in Check" (a chess piece through the title, 7 elements in multiply, Splitting +
GSAP + Lenis) · Explora Journeys "The Explora Journal" (14 masks, textPath, text-stroke) · Works in
Progress (`@view-transition`, 10 subgrids, anchor positioning, multiply illustration) · Are.na Editorial
(screen collage covers, custom-axis font).
