# atlas-visual-techniques

A Claude Code plugin that turns the study
[**Atlas de técnicas visuais**](https://design.farolia.org/estudos/atlas-tecnicas) into skills. The atlas
covers 58 families of advanced web visual techniques, built as 77 working demos and drawn from 232
reference sites.

Each technique is written up the way the atlas tested it:
- what it **says** (the message it carries) and its **tier and weight** (light, strong or
  spectacular, in KB)
- a step-by-step **recipe** with snippets checked against the demo sources
- the **pitfalls** found while building it
- **accessibility** and fallbacks
- **license traps** in the libraries and models it uses

## Install

```text
/plugin marketplace add edy-dos-santos/myportfolio
/plugin install atlas-visual-techniques@myportfolio-plugins
```

## Skills

| Skill | Use it for | Families |
|---|---|---|
| `visual-technique-atlas` | **Start here.** Pick a technique by what it should communicate, set a weight budget, then load the group skill. Includes the full catalog, shared engineering patterns (draw-on-change, fallback ladder, reduced motion, DPR caps), library licenses and browser support. | all 58 |
| `image-depth-3d` | Photos into volume: image-to-3D, exploded objects on scroll, Gaussian splats, CSS depth layers, walking into a photo, articulated objects as code | 1–7 |
| `gpu-shaders` | WebGL2, WebGPU and three.js TSL: transitions, particles, glass, raymarching, fluids, post-processing, instancing, water, NPR, GPGPU, MSDF text, simulations | 8–27 |
| `typography-layout` | Text fused with images, variable and kinetic type, text reflow (Pretext), editorial single-layer pages, SVG filters, grids with container queries, View Transitions, COLRv1 fonts | 28–38 |
| `scroll-narrative-interaction` | Pin-and-scrub with CSS scroll timelines and a GSAP fallback, frame sequences and video, physics, live data, sound, terrain, Lottie by code, gyroscope, living worlds | 39–47 |
| `generative-print-art` | Collage, simulated print, dithering and ASCII, glitch, vectorization, relighting, still-photo motion, torn paper, poster mockups, procedural textures, art-directing image generators | 48–58 |
| `motion-loops` | Seamless looping backgrounds and shape animations drawn in code for video (behind titles, between AI shots), with a template, a seam/determinism checker and a motion-blurred H.264 renderer; optional generated subject composited on top | 59 (added) |

Each group skill keeps one reference file per family (`references/NN-*.md`), so only the technique
in use is loaded into context.

## Offline treatments script

`skills/generative-print-art/scripts/treatments.py` runs fifteen photo treatments and three seamless
textures with numpy, scipy and Pillow:
- **Print:** CMYK halftone, risograph, screen print, stippling (SVG), engraving, linocut, photocopy,
  cyanotype.
- **Dithering and ASCII:** Atkinson, Bayer, Floyd–Steinberg, ASCII.
- **Glitch:** pixel sort, databending.
- **Other:** torn paper. `--textures` generates paper, concrete and wood.

```bash
pip install numpy scipy pillow            # numba optional, speeds up error diffusion
python3 treatments.py photo.jpg out/ --all
python3 treatments.py --list
```

## Motion loops renderer

`skills/motion-loops/scripts/loop.html` is a one-file template: helpers, three palette tones, five
example loops and a supersampled, motion-blurred frame engine. `render-loop.mjs` checks it and encodes
it. It needs Node 18+, Playwright and ffmpeg.

```bash
node render-loop.mjs loop.html --check                 # determinism + seam -> PASS
node render-loop.mjs loop.html --out loop.mp4          # 12 s, 1920x1080, 24 fps, BT.709
node render-loop.mjs --qa loop.mp4                     # seam and format check of any MP4
node build-library.mjs "Motion Loops Library"          # 80 loops x 3 tones x 16:9 + 9:16 for Resolve
```

`skills/motion-loops/reference-loops/` holds all 80 loops of Scenario's exploration as reference
material, with credit. `scripts/tile-player.html` runs them unchanged, and they all pass the seam check.
`references/scenario-80-loops.md` catalogs them with their measured cycles and techniques.

## Credit

The techniques, measurements and findings come from the *Atlas de técnicas visuais* study at
design.farolia.org. This plugin restates them in English as instructions for an agent. Machine-specific
tooling from the original was replaced with portable equivalents.

The `motion-loops` skill restates the method of Scenario's
[Motion Loops](https://www.scenario.com/explorations/motion-loops/) exploration. Its template, example
loops and render script are original code written for this plugin. Scenario's own version of the skill is
MIT-licensed at [scenario-labs/skills](https://github.com/scenario-labs/skills/tree/main/skills/scenario-motion-loops).
