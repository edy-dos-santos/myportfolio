# Catalog of the 58 families (+1 added)

Columns: **message**, meaning what the technique does for the content; **tier** (light, strong or
spectacular), weight measured in the Atlas demo, run mode, and what it needs. "On interaction" means
it draws only while the visitor scrolls or moves. "Continuous" means it drains battery while the
page is open.

Reference files live in the group skill named in each heading:
`skills/<group>/references/NN-<slug>.md`.

## Pick by message

| If the page must say… | Look at |
|---|---|
| "This exists and has a body" (product) | 01, 02, 07, 19, 40 |
| "Come in, look around" (place) | 04, 05, 06, 39, 44 |
| "It's all the same matter, transformed" | 09, 23, 37 |
| "This was made, not generated" (craft, texture) | 11, 22, 49, 50, 55, 57 |
| "It's alive and reacts to you" | 15, 18, 24, 26, 41, 46 |
| "Look here" (focus, hierarchy) | 10, 16, 21 |
| "What's inside, what it's made of" | 02, 07 |
| "Quantity is the argument" | 17, 23, 42 |
| "Joining, affinity, liquid" | 14 |
| "The change between two states matters" | 08, 35, 48 |
| "Text and image are one material" | 28, 31, 37, 38 |
| "The word undergoes what it names" | 29, 32, 36 |
| "Order, path, sequence" | 33, 39 |
| "Layout is an editorial decision" | 34 |
| "Data is a place, the number moves" | 42, 44, 27 |
| "Presence, memory" (sound) | 43 |
| "Digital, unstable, experimental" | 50, 51 |
| "Era and craft of print" | 49, 55, 56 |
| "Who is doing what" (agents, status) | 47 |
| "Physical gesture" (phone in hand) | 46 |
| "Designed, calm motion behind a title or between AI shots" | 59 |

## 1 · Image, volume and depth (`image-depth-3d`)

| # | Family | Message | Tier · weight · mode · needs |
|---|---|---|---|
| 01 | Image that becomes a 3D object | Product seen from every side: "it exists and has a body" | strong · ~1.0 MB · on interaction · WebGL |
| 02 | 3D object that comes apart on scroll | Scroll becomes the gesture of opening; shows what's inside | spectacular · ~320 KB · continuous · WebGL |
| 03 | Gaussian splatting | Captured with photo fidelity, navigable: "seen, not drawn" | spectacular · ~5.6 MB · continuous · WebGL |
| 04 | Photo split into layers | The photo becomes a stage set; text lives between planes | light · ~750 KB · continuous (CSS 3D) · none |
| 05 | Estimated depth: camera enters, light and fog by distance | "Come here": a photo you walk into | spectacular · ~1.2 MB · continuous · WebGL2 |
| 06 | A photo becomes a navigable scene | "Enter, look around": a whole space from one image | spectacular · ~2.6 MB · continuous · WebGL |
| 07 | 3D object written as a program (sand3d) | Object with real measures and joints; change a number, everything adapts | strong · ~1.8 MB · on scroll · WebGL |

## 2 · GPU in the browser (`gpu-shaders`)

| # | Family | Message | Tier · weight · mode · needs |
|---|---|---|---|
| 08 | Shader transition | The passage between images tells what changed (burns, flows, pixelates) | strong · ~750 KB · on interaction · WebGL |
| 09 | Particles that form image and text | Same matter takes different shapes | spectacular · ~850 KB · continuous · WebGL (2D canvas variant: light) |
| 10 | Transparency layers and glass | Hierarchy without hiding context | spectacular · ~920 KB · CSS/SVG or WebGL |
| 11 | Grain, dithering and texture in shader | Matter on a flat surface: "made, not generated" | spectacular · ~820 KB · WebGL |
| 12 | WebGPU and node materials (TSL) | The base: one material for WebGPU and WebGL2 | spectacular · ~630 KB · WebGPU w/ WebGL2 fallback |
| 13 | Raymarching and SDF | Form is a formula: merges, opens, repeats, made to measure | spectacular · ~310 KB · WebGL2 |
| 14 | Gooey and metaballs | Shapes that touch become one: liquid, affinity, joining | light (SVG) · ~230 KB · Firefox static |
| 15 | Fluid and smoke simulation | Page responds like matter: "alive and reacts to you" | spectacular · ~640 KB · continuous · WebGL2 float FBO |
| 16 | Post-processing: bloom, DOF, chromatic, grain | Makes a render look photographed: "look here", in small doses | spectacular · ~640 KB · WebGPU |
| 17 | Instancing thousands of objects | Quantity as argument: field, crowd, swarm | spectacular · ~630 KB · WebGPU (TF fallback) |
| 18 | Mesh that deforms under the cursor | Surface yields: physical weight on a screen | spectacular · ~510 KB · WebGL |
| 19 | Physically correct reflection and refraction | Presence of something real and expensive | spectacular · ~530 KB · WebGL |
| 20 | Waves and water | Calm, depth, place | spectacular · ~540 KB · WebGL |
| 21 | Volumetric light and god rays | Light gets a body; directs the eye without text | spectacular · ~750 KB · WebGL2 |
| 22 | Hand-painted and non-photoreal materials | Takes 3D out of "generic engine" into the brand's language | spectacular · ~510 KB · WebGL |
| 23 | GPGPU and compute particles with behavior | Movement carries an idea: collective, attraction, dispersion | spectacular · ~510 KB · WebGPU |
| 24 | Flow fields and noise | Organic movement that isn't random | spectacular · ~390 KB · WebGL2 |
| 25 | 3D text and MSDF | The word enters the object's space, stays sharp and readable | spectacular · ~390 KB · WebGL |
| 26 | Cursor trail via memory texture | The cursor paints, not pushes | spectacular · ~400 KB · WebGL2 |
| 27 | Real numerical simulation via compute | The page becomes an instrument, not a showcase | spectacular · ~170 KB · WebGPU (CPU fallback) |

## 3 · Type, page and transparency (`typography-layout`)

| # | Family | Message | Tier · weight · mode · needs |
|---|---|---|---|
| 28 | Text and image fusion | The word becomes part of the image | strong · ~840 KB · on scroll · CSS (Firefox static) |
| 29 | Variable and kinetic type | The letter's design carries the process the text describes | light · ~310 KB · on interaction · CSS |
| 30 | Text that reflows around an object | Object occupies the same place as the text | strong · ~120 KB · on interaction · JS (Pretext) |
| 31 | Editorial page: text and image in one layer | Unclear where image ends and text begins | light · ~690 KB · on scroll · CSS |
| 32 | SVG filters on text | The letter undergoes what the word names | light · ~540 KB · on scroll · SVG |
| 33 | Text on path and CSS 3D letters | Path and volume say order and matter | strong · ~440 KB · on scroll · CSS/SVG |
| 34 | Swiss, broken grid and collage with modern CSS | Layout is an editorial decision separate from content | light · ~360 KB · CSS |
| 35 | View Transitions between pages | Navigation becomes continuity | light · ~210 KB · CSS only |
| 36 | Custom axes and color fonts | The font becomes a reactive material | light · ~180 KB · CSS |
| 37 | Letters that come apart; type as image | Text and image become the same material | strong · ~340 KB · on scroll · canvas 2D |
| 38 | Letters drawn by shader, no geometry or font | Display letter that animates, recolors, exports at any size | strong · ~180 KB · ≤30 fps while visible · WebGL2 |

## 4 · Time, scroll and narrative (`scroll-narrative-interaction`)

| # | Family | Message | Tier · weight · mode · needs |
|---|---|---|---|
| 39 | Narrative scroll with pin and scrub | The reader controls time, and can go back | light · ~740 KB · on scroll · CSS (GSAP fallback) |
| 40 | Frame sequences and triggered video | Product as a film the visitor drives | strong · ~1.4 MB · on scroll |
| 41 | Cursor, physics and direct interaction | Swaps "look" for "grab" | strong · 250 KB (matter.js) to 1.7 MB (Rapier) |
| 42 | Live data and data spaces | Position is the information | strong · ~590 KB · WebGL |
| 43 | Sound tied to interaction | Weight and presence, with consent | strong · ~350 KB · Web Audio |
| 44 | Real 3D terrain with live public data | A real place, with what is happening in it now | strong · ~1.0 MB · WebGL |
| 45 | Vector animation written by the agent (Lottie) | Studio motion for a brand pictogram in a few KB | strong · 3.7 KB file + 475 KB player · 0 fps idle |
| 46 | Device tilt (gyroscope), cursor on desktop | A physical gesture nearly no site uses | light · ~366 KB · CSS 3D |
| 47 | Living world and characters | Who is idle, walking, carrying weight, without reading numbers | strong · ~290 KB · canvas 2D |

## 5 · Art with what we have (`generative-print-art`)

| # | Family | Message | Tier · weight · mode · needs |
|---|---|---|---|
| 48 | Animated collage and living grids | Repertoire without becoming a catalog | light · ~560 KB · DOM + SVG filters |
| 49 | Simulated print and engraving from a photo | Era, craft and tone with no new image | strong · ~1.3 MB · offline Python or live shader |
| 50 | Pixel, ASCII and dithering by code | Technical, retro, screen; a fraction of the weight | spectacular (live) · ~120 KB |
| 51 | Glitch: pixel sorting and databending | The medium itself failing: digital, unstable | spectacular (live) · ~2.6 MB |
| 52 | Color vectorization | Flat illustration from a photo, any size | strong · ~280 KB · Worker |
| 53 | Relighting via depth and normal maps | Another time of day in the same scene | spectacular · ~3.1 MB · WebGL2 |
| 54 | Motion from a still photo (parallax, datamosh) | The still photo breathes | spectacular · ~1.4 MB · WebGL2 |
| 55 | Simulated paper cut-out collage | Feels handmade though composed by code | strong · ~510 KB · canvas 2D |
| 56 | Poster mockup on a wall | The piece in context before it exists | spectacular · ~360 KB · WebGL2 |
| 57 | Procedural textures (paper, concrete, wood) | Surfaces without photographing anything | strong · ~80 KB · WebGL2 |
| 58 | Art direction when commissioning images | The difference between a one-line ask and a direction | light · n/a (process) |

## 6 · Motion for video (`motion-loops`, added, not part of the Atlas)

From Scenario's *Motion Loops* exploration (80 code-drawn loops). The method is restated in the skill
with an original template and a check/render script.

| # | Family | Message | Tier · weight · mode · needs |
|---|---|---|---|
| 59 | Seamless motion loops in code (backgrounds and shape animations) | Designed motion that never warps, loops with no seam and rebrands with one colour | light–strong · one HTML file, no library · canvas 2D, pure function of time · MP4 via headless Chromium + ffmpeg |
