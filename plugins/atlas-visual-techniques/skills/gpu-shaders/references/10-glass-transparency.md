# 10 · Transparency layers and glass ("liquid glass")

**Says:** one layer over another without hiding the one below. It gives hierarchy while keeping
context, because the content behind stays present.
**Tier:** spectacular as a full kit (~560–920 KB, mostly photos, 0 KB library). A single CSS plate is
cheap.

## Two routes
- **CSS/SVG:** `backdrop-filter: blur() saturate()`, plus an SVG `feDisplacementMap` for refraction.
  Supported in Chrome 76, Safari 18 unprefixed and Firefox 103. **The SVG map only applies in
  Chromium.**
- **WebGL:** offset the background texture by the normal of a rounded shape (SDF), with chromatic
  offset and a specular rim. For 3D, use three's `MeshPhysicalMaterial` with `transmission`.

## Recipe: CSS liquid glass UI kit
1. Plate: `backdrop-filter`, a light 1 px border, a soft inner shadow.
2. Refraction: generate a **displacement map per element at its own size** (a radial or rounded-rect
   gradient encoding x/y offset in R/G), and apply it through `backdrop-filter: url(#f)` with
   `feDisplacementMap`.
3. Generate each map only when an `IntersectionObserver` first sees the piece. `ResizeObserver` fires
   on first observe and would compute all maps at load. 35 pieces took 110–280 ms of CPU in total.
4. Cursor drives the highlight on desktop, scroll on mobile.
5. Components: bar, tabs with a sliding lens, spring buttons, a switch and slider that become a lens
   on touch, selector, toasts, a player.

```html
<svg width="0" height="0" style="position:absolute"><filter id="glass" x="0" y="0" width="100%" height="100%">
  <feImage href="data:…map-for-this-size…" result="map"/>
  <feDisplacementMap in="SourceGraphic" in2="map" scale="24" xChannelSelector="R" yChannelSelector="G"/>
</filter></svg>
<style>
.glass{backdrop-filter:blur(8px) saturate(1.6);border:1px solid rgb(255 255 255/.35);
       box-shadow:inset 0 1px 0 rgb(255 255 255/.4),0 8px 24px rgb(0 0 0/.18)}
.glass::before{content:"";position:absolute;inset:0;background:rgb(255 255 255/.12);border-radius:inherit} /* tint */
</style>
<script>if (navigator.userAgentData) el.style.backdropFilter = 'url(#glass) blur(8px) saturate(1.6)';</script>
```

## Pitfalls
- `backdrop-filter: url(#svg)` only works in Chromium, and Safari shows blur alone. Apply the SVG
  filter by script only where `navigator.userAgentData` exists. The CSS base (blur, rim, shadow) is
  the fallback for everyone else.
- Many large `backdrop-filter` layers drop mobile fps.
- `all: unset` on a button with the glass class wipes the glass (background, box-shadow, position,
  backdrop-filter). Reset properties by hand.
- **Glass inside glass doesn't see the page**, because an element with `backdrop-filter` becomes the
  backdrop root for its children. Make the plate and lens of tabs and selectors *siblings* in an
  unfiltered container.
- A tinted lens over a label erases it, and strong offset deforms small type. Keep the navigation lens
  under the labels, with ~12 px offset.
- Offset above ~20% of the plate's short side compresses the rim until the background becomes
  bubbles.
- In WebKit the element's own background goes into the backdrop layer, so put the glass tint on a
  `::before`.
- Playwright WebKit and `WKWebView.takeSnapshot` don't paint `backdrop-filter`. Their screenshots
  show the worst case and only prove layout and console output.
- A background mural with paragraphs and giant words becomes noise cut by the plates. What passes
  under glass should be photo, color, grid or stripes.
- A chapter card inside a pinned stage crosses the fixed bottom bar on entry. Show it only once the
  stage reaches the top.

## Budget (measured)
≈560 KB (HTML 21 KB gzip, five WebP 488 KB, no library). 60 fps continuous scroll at 1440×900 and
390×844 DPR 2.

## Accessibility
Ensure text contrast on glass with a semi-opaque base. Honor `prefers-reduced-transparency` where
available.

## References
Apple Vision Pro page (`backdrop-filter` is Apple's most used technique, 47–88 rules per page) ·
Frans Hals Museum (frosted glass over paintings) · Codrops "Fluid Glass" (OGL refraction by the
shape's normal), "Infinite Liquid (Jelly) Glass", "Transmission Material".
