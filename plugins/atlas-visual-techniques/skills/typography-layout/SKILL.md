---
name: typography-layout
description: Advanced web typography and editorial layout. Covers text fused with images (text behind subjects, background-clip, video in letters, blend modes), variable and kinetic type driven by scroll or cursor (font-variation-settings with @property), text reflowing around moving objects (Pretext, shape-outside), editorial pages with text and image in one layer (masks, exclusion), SVG filters on headlines, textPath, offset-path and CSS 3D letters, Swiss, broken and collage grids with container queries and subgrid, View Transitions between pages, custom axes and COLRv1 color fonts, letters that turn into particles or images (opentype.js), and letters drawn by shader.
---

# Type, page and transparency (Atlas group 3: families 28–38)

Almost everything here is **CSS, SVG and DOM with little or no library**. These are the lightest ways
to look premium. The constant rule is that the **real text stays in the DOM**. Copies, canvases and
decorative layers are `aria-hidden`, and the source text is visually hidden with a clip, never
`display:none`.

| # | File | Message |
|---|---|---|
| 28 | `references/28-text-image-fusion.md` | The word becomes part of the image |
| 29 | `references/29-variable-kinetic-type.md` | The letter carries the process the text describes |
| 30 | `references/30-text-reflow-around-object.md` | The object occupies the same place as the text |
| 31 | `references/31-editorial-single-layer.md` | Unclear where image ends and text begins |
| 32 | `references/32-svg-filters-on-text.md` | The letter undergoes what the word names |
| 33 | `references/33-text-on-path-css-3d.md` | Path and volume say order and matter |
| 34 | `references/34-grids-container-queries.md` | Layout is an editorial decision |
| 35 | `references/35-view-transitions.md` | Navigation becomes continuity |
| 36 | `references/36-custom-axes-color-fonts.md` | The font as a reactive material |
| 37 | `references/37-letters-dismantle-type-as-image.md` | Text and image as the same material |
| 38 | `references/38-shader-drawn-letters.md` | A display letter as a formula |

## Cross-cutting type rules from the demos

- **Wait for fonts.** Use `await document.fonts.load('900 100px "Family"')` before measuring,
  sampling, laying out or putting text in canvas. Otherwise you measure the fallback, which has no
  axes.
- **Weight changes width.** Reserve space, or lock each word's measured width before animating `wdth`
  or `wght`. Otherwise the line reflows mid-animation.
- **`font-variation-settings` doesn't interpolate between computed values on its own.** Animate
  registered `@property` numbers and compute the declaration from them.
- **Request only the axes you use** from Google Fonts, and pass `opsz` explicitly. Without it, Roboto
  Flex is pinned at opsz 14, where `wdth` barely changes width. `&text=` subsets a variable font
  without losing axes (243 KB → 60 KB), but any character outside the list falls back.
- **Mind stacking contexts.** `transform`, `translate`, `opacity` and `z-index` on a container create a
  stacking context. That stops an object interleaving with title copies and stops `mix-blend-mode`
  from seeing the photo.
- **Check contrast with axe** on every scene. Several accents needed darker variants (e.g. `#cf3a1f` →
  `#b02f18` at 13 px).
- **Firefox:** CSS scroll-driven motion doesn't run, so the page must be complete and still there.

Apply `visual-technique-atlas/references/shared-patterns.md`.
