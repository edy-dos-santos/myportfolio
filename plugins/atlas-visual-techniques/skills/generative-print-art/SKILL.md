---
name: generative-print-art
description: Turn photos into crafted, printed or generative artwork with code. Covers animated stop-motion collage and living grids, simulated print processes (CMYK halftone, two-ink risograph, screen print, weighted-Voronoi stippling, line engraving, linocut, worn photocopy, cyanotype), pixel art, ASCII and dithering (Bayer, Atkinson, Floyd–Steinberg), glitch (pixel sorting, databending, datamosh), color vectorization to SVG, relighting from depth and normal maps, 2.5D parallax from a still photo, torn-paper collage, poster-on-a-wall mockups, procedural paper, concrete and wood textures, and art-directing image generators. Includes a runnable Python script for the offline treatments.
---

# Art with what we have (Atlas group 5: families 48–58)

These families take **one photo and give it era, craft and tone**: print, collage, glitch, light. No
new image is needed and no ready-made effect library is used. Each runs two ways: **offline** (a
Python script producing a static WebP, PNG or SVG, the lightest to ship) or **live** (a WebGL2 shader
with no library, interactive, redrawn only when something changes).

| # | File | Message |
|---|---|---|
| 48 | `references/48-animated-collage-living-grids.md` | Repertoire without becoming a catalog |
| 49 | `references/49-simulated-print.md` | Era, craft and tone of print |
| 50 | `references/50-pixel-ascii-dithering.md` | Technical, retro, screen |
| 51 | `references/51-glitch.md` | The medium failing: digital, unstable |
| 52 | `references/52-color-vectorization.md` | Flat illustration at any size |
| 53 | `references/53-relighting-depth-normals.md` | Another time of day in the same scene |
| 54 | `references/54-still-photo-motion.md` | The still photo breathes |
| 55 | `references/55-paper-cutout-collage.md` | Handmade, though composed by code |
| 56 | `references/56-poster-wall-mockup.md` | The piece in context before it exists |
| 57 | `references/57-procedural-textures.md` | Surfaces without photographing anything |
| 58 | `references/58-art-direction-image-gen.md` | A direction, not a one-line ask |

## Offline script

`scripts/treatments.py` uses numpy, scipy and Pillow, with no effect library. It implements the
treatments from 49, 50, 51 and 57 plus the torn-paper cutout from 55:

```bash
python3 scripts/treatments.py photo.jpg out/ --all             # every treatment
python3 scripts/treatments.py photo.jpg out/ cmyk riso atkinson pixelsort
python3 scripts/treatments.py --textures out/                  # paper, concrete, wood (seamless)
python3 scripts/treatments.py --list                           # names and one-line descriptions
```

Every treatment uses a **fixed seed**, because before/after comparisons must be reproducible.
Install with `pip install numpy scipy pillow`; `numba` is optional and speeds up error diffusion.
Run it outside your web root and copy in only the files you keep.

Output formats:
- Print, glitch and color treatments: WebP.
- `atkinson`, `bayer` and `fs`: PNG, so the dither pattern isn't smeared by lossy compression.
- `stipple`: SVG.
- `ascii`: a real `.txt` plus a rendered PNG.
- `databend`: the corrupted JPEG bytes. Re-saving would recompress the glitch away.
- `torn`: PNG on a paper ground with a thickness shadow. Photos with alpha are torn along their own
  silhouette.

`--palette 1b1410,f3e9dc,b8571a,4f6b3a` sets the brand colors for `fs`, and `--max-side` caps the
working size (default 1200 px). A 512² photo takes ~7 s for all fifteen without numba.

## Rules shared by the group

- **Deliberate imperfection is the point.** Misregistration, ink starvation, torn fibers and toner
  grain are what stop it reading as "digital filter". Without them, riso looks like a duotone and
  serigraphy like color quantization.
- **Low-key photos** (mean luminance < 0.42) need inverted density: stipple the lights on dark paper.
- **Error diffusion can't run in a fragment shader**, because each pixel depends on the previous one.
  For live video, `readPixels` the reduced grid, diffuse in JS (< 2 ms at 480×300), and upload as R8.
  Error diffusion "boils" on video, while Bayer and blue noise stay put because the threshold depends
  only on position.
- `readPixels` returns rows bottom-up, so flip when copying to a canvas. Use
  `gl.pixelStorei(UNPACK_ALIGNMENT, 1)` for R8 textures of odd width.
- Loading a new texture with `bindTexture` changes the active texture, so re-bind the current one
  after each load.
- Check accent contrast with axe. Orange `#97471a` on `#d9cdb8` failed, and `#763310` passed.

Apply `visual-technique-atlas/references/shared-patterns.md`.
