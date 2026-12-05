# 15 · Fluid and smoke simulation

**Says:** the visitor moves and the page responds like matter: ink that curls, an image that melts,
smoke that opens a path. "This is alive and reacts to you."
**Tier:** spectacular · ~508–640 KB (almost all photo) · continuous, so it drains battery while the
tab is visible · WebGL2 with float render targets.

## How it works
Stable Fluids (Jos Stam, 1999) on half-float framebuffers in ping-pong: advection, vorticity
confinement, divergence, pressure by Jacobi iteration (~20), and gradient subtraction. **The same
solver** carries dye (color), a UV field (to melt a photo) or a mask (a window in smoke).

## Stack
Plain WebGL2, structured after Pavel Dobryakov's WebGL-Fluid-Simulation (MIT, keep the notice). For
particle-based fluid, use three.js r186 compute TSL ("Compute Fluid Particles", SPH-like with atomics).

## Recipe
1. Check `EXT_color_buffer_float` and framebuffer completeness. If either fails, show still frames
   (WebP).
2. Use a small velocity grid (~128 on the short side) and a larger dye grid (768, or 448 on mobile).
3. Inject force and color on `pointermove`. With no gesture, run slow ambient emitters.
4. Lower resolution automatically if FPS stays below 38.
5. Reduced motion: simulate 240 steps without showing them, then freeze.

Per frame (~33 shader passes): `curl → vorticity → divergence → clear pressure → pressure×20 →
gradient subtract → advect velocity → advect dye/UV/mask → splat (input) → display`.

## Pitfalls
- Dye at 1024 dropped to ~42 fps on a loaded machine.
- On mobile, text passing over the bottom navigation needs an opaque strip.
- Passive touch paints while scrolling. It can't drag without scrolling, so decide whether that's
  acceptable.

## Budget (measured)
About 33 passes per frame, 60 fps at 1440 and 390 (DPR 1.5) on an Apple M4.

## Accessibility and fallback
Pause under reduced motion. Without WebGL2, show still WebP frames. Text always stays in the DOM.

## Don't use when
On long reading pages: the simulation drains battery the whole time the tab is visible.

## References
Codrops "Skeleton Fluid Reveal" (the cursor trail simulated as fluid reveals a second image) ·
three.js "Compute Fluid Particles" and "Volumetric Fire" (curl noise plus bloom is the usual
fire/smoke recipe).
