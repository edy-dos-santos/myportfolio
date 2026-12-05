# 42 · Live data and data spaces

**Says:** the data stops being a table and becomes a place. The visitor walks among the categories,
and each thing's position is already the information.
**Tier:** strong · ≈470 KB compressed (three.js 419 KB, data 28 KB, HTML 20 KB), no images · 4 draw
calls · WebGL.

## How it works
Each record becomes an object positioned by its dimensions. Labels are DOM elements anchored to the
positions, and scroll or drag changes the point of view.

## Recipe (208 countries, internet access 1990–2024)
1. The **same 208 instances** of one `InstancedMesh` (one per country, World Bank WDI, CC BY 4.0)
   morph between layouts: map → ranked row → cubes of the crossover year → income × access plane →
   blocks by region. Scroll or controls drive it.
2. Normalize dimensions onto **labelled axes with arrows**.
3. Color by category, with HTML labels.
4. Provide an equivalent sortable table in the DOM and an SVG fallback.
5. Use d3 for scales.

## Pitfalls
- **Without labelled axes, a 3D space is decoration.**
- The World Bank API returns an XML error page for year ranges on some indicators. Fetch year by year
  and retry. Responses carry a UTF-8 BOM.
- Carrying the last published value forward without limit invents positions (North Korea's last data
  is from 2004, so it would become the 2024 laggard). A country more than 2 years without data goes
  gray and out of the ranking.
- With the canvas over the text, chapter backgrounds must be painted *in the canvas* (scissor), and
  instances must swap palette at the same line (`gl_FragCoord.y`), or they vanish in the chapter of
  their own color.
- With `setViewOffset` and perspective, fit the camera into the safe rectangle by binary search over
  the projected corners of the view box.
- For 3D blocks seen from above, sort smallest in front to largest at the back so all tops are visible.
- The handoff from the last chapter to the table leaves half a screen empty under the pinned stage.
  Make the next section rise like a sheet over it (negative `margin-top`, higher `z-index`).

## Budget (measured)
60 fps at 1440×900 and 390×844 DPR 2 scrolling the whole page in 8 s (p95 18 ms). Light up to ~10k
instances.

## Accessibility
Always offer the table. The 3D space is a complement.

## References
Iwao Yoshihide "3DCC" (cocktails as spheres in a 3D flavor space: dry/sweet, light/full) · Ausdata
"Austensor" (generative art as a four-act exhibition driven by 80 `@property`) · Codrops "Scroll-Driven
SVG Map Animation".
