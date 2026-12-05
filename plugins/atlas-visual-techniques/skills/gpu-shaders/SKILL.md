---
name: gpu-shaders
description: Build GPU effects in the browser with WebGL2, WebGPU and three.js TSL. Covers shader image transitions, particles forming image or text, liquid glass and refraction, grain and dithering, TSL node materials with compute, raymarching and SDFs, gooey metaballs, Stable Fluids, post-processing (bloom, DOF, chromatic aberration), instancing tens of thousands of objects, cursor-deformed meshes, physical refraction and caustics, Gerstner water, god rays, toon and painterly NPR, GPGPU flocking, curl-noise flow fields, MSDF and troika text, cursor-trail memory textures, and real simulations in compute (Lattice-Boltzmann).
---

# GPU in the browser (Atlas group 2: families 08–27)

The GPU should work for the message: quantity, matter, light or behavior. Every family here was
measured at 60 fps on desktop and mobile layouts with zero idle frames where possible, and each file
gives the numbers.

| # | File | Message |
|---|---|---|
| 08 | `references/08-shader-transition.md` | The passage between images tells what changed |
| 09 | `references/09-particles-image-text.md` | The same matter, transformed |
| 10 | `references/10-glass-transparency.md` | Hierarchy without hiding context |
| 11 | `references/11-grain-dithering.md` | "Made, not generated" |
| 12 | `references/12-webgpu-tsl.md` | The base layer: one material, two backends, compute |
| 13 | `references/13-raymarching-sdf.md` | Form is a formula |
| 14 | `references/14-gooey-metaballs.md` | Joining, liquid, affinity |
| 15 | `references/15-fluid-smoke.md` | Alive, reacts to you |
| 16 | `references/16-post-processing.md` | "Look here", in small doses |
| 17 | `references/17-instancing.md` | Quantity is the argument |
| 18 | `references/18-mesh-deform-cursor.md` | The surface yields under the finger |
| 19 | `references/19-reflection-refraction.md` | Presence of something real and expensive |
| 20 | `references/20-waves-water.md` | Calm, depth, place |
| 21 | `references/21-volumetric-light.md` | Light with a body; directs the eye |
| 22 | `references/22-non-photoreal.md` | 3D in the brand's own hand |
| 23 | `references/23-gpgpu-compute-particles.md` | Collective behavior |
| 24 | `references/24-flow-fields-noise.md` | Organic, not random |
| 25 | `references/25-3d-text-msdf.md` | The word in the object's space |
| 26 | `references/26-cursor-trail-memory-texture.md` | The cursor paints |
| 27 | `references/27-real-simulation-compute.md` | The page as an instrument |

## Choosing a base

- **One fullscreen fragment pass** (transition, grain, SDF, flow field, volumetric light over a
  photo): use plain WebGL2 with no library. It is 20–50 KB per page, the lightest option.
- **Scenes with lights, glTF, shadows:** use three.js r186 `WebGLRenderer`, about 195 KB.
- **Compute, thousands of instances, node post-processing:** use three.js `WebGPURenderer` + TSL
  (family 12), about 310–320 KB, with an automatic WebGL2 fallback.
- **One ready-made effect:** Paper Shaders (Apache-2.0) is about 8 KB per effect.
- Avoid copying from **lygia**. Its Prosperity license is not free for commercial use. Íñigo
  Quilez's SDF functions are free with credit.

## Common shader rules from the demos

- Compute cover-fit in the shader with a focal point per image, or photos stretch on portrait screens.
- Redraw only when progress changes, and keep `render(p)` pure. The final state of each slide is
  still DOM; canvas and SVG exist only during the passage.
- Measure fwidth-based antialiasing at the real screen scale. Line, hatch and grain passes run at
  full resolution, after a reduced-resolution main pass.
- NaN anywhere blanks the whole screen, and `mix(a, NaN, 0.0)` still propagates it.
- Don't declare a shader variable called `exp` (it shadows `exp()`). Accented identifiers break GLSL
  compilation.
- Store large uniform arrays read in loops (planes, letters) in a `DataTexture` and read them with
  `texelFetch`. Indexed uniform arrays in loops are slow on ANGLE/Metal.

Apply `visual-technique-atlas/references/shared-patterns.md` (fallback ladder, DPR cap 1.5, adaptive
resolution, reduced motion, measuring).
