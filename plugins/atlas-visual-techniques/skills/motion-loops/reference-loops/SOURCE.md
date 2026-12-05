# Source: Scenario Motion Loops

- **Source URL:** https://www.scenario.com/explorations/motion-loops/
- **Collected:** 2026-12-05
- **Credit:** Motion Loops, a Scenario exploration (scenario.com), written by Claude agents for Scenario.
- **Format reference:** https://github.com/scenario-labs/skills/blob/main/skills/scenario-motion-loops/scripts/loop-template.html (MIT)

## What is here

Two formats of the same 80 loops:

- `source/`: 80 standalone HTML pages, one per loop (40 backgrounds `bg-NN-*.html`, 40 shape animations `sh-NN-*.html`).
  Each is the exact file the page's "Copy code" / "Download .html" buttons give, with its original download name.
  Each holds a plain `function draw(ctx, w, h, t, P)` inside a small player. **They contain no `tile(` calls**:
  search them for `function draw(`.
- `tiles/`: the site's own source in the `tile('<id>', { name, draw(ctx, w, h, t, P) { … } })` form.
  `tiles/lib.js` defines the shared helpers `M.*`, the `tile()` registry and the 12 s loop length; `tiles/bg/*.js` and `tiles/sh/*.js`
  hold 8 loops each (10 files, 80 `tile()` blocks, the same ids as `index.json`). Load `lib.js` first. Copied unchanged
  from `/explorations/motion-loops/js/`.
- `index.json`: every loop's `id`, `name`, `kind`, `file` (in `source/`), description, and position on the page
  (pack, number, page name, page index, index within the page), plus its tone and accent colour.

## How it was collected

The page loads all 80 standalone files in `window.SNIPPETS` (from `js/snippets.js`). The page's own
`codeFor()` returns `SNIPPETS[id].html` for both buttons, so the files were read from that object in one
pass, in the page's own order (`window.SETS`). No modal clicking or repeated requests were needed.
Each file's inline scripts were checked to parse. The `tiles/` scripts were fetched from the page's own
`<script src>` URLs, one at a time, and each passes `node --check`.

## Note

This code is kept as reference material for studying the loop technique. It is not ours; credit goes
to Scenario. Do not republish it as original work.
