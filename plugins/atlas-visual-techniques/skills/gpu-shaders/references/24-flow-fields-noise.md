# 24 · Flow fields and noise

**Says:** an invisible field steers everything: smoke, flame, threads, particles. It gives organic
movement without looking random.
**Tier:** spectacular · ~250 KB (HTML 36 KB + two WebP 211 KB, 0 KB library) · WebGL2, no library
(webgl-noise, MIT).

## How it works
Noise (Perlin, simplex, curl) sampled by position and time gives direction and strength, and particles
or UVs follow the field. **Curl noise** is divergence-free, so it looks like fluid. A gradient gives
flow-down behavior, and polar coordinates give a vortex.

## Recipe (paper and ink flow field)
1. 65k points (25.6k on mobile) advected by curl noise draw into an **accumulation sheet** (ink on
   paper).
2. Three acts: the field alone, then a portrait where **the photo decides the ink**, then a colored
   cocoa pod where **the photo also decides the direction**, along its edges via the image gradient.
3. The cursor opens a vortex.
4. Noise scale sets eddy size.

## Pitfalls
- Noise at the wrong scale looks like TV static.
- **A half-float accumulation sheet storing color never returns to white**: fading rounds to zero near
  1.0. Store *ink* (1 − color), which fades toward 0.
- On respawn the stroke would streak across the screen. Detect `newAge < oldAge` in the vertex shader
  and collapse the quad.
- The same point count on a smaller screen saturates the ink. Normalize opacity by points per area.
- The photo gradient at full resolution makes lines follow fine texture, giving a web of cracks. Read
  the gradient at a high mip (≈4.5) with a step of about 11 px.
- All points at the same opacity become a gray mass. Only a fraction (30%) draws in the pure-noise
  scene, with more ink each.

## Budget (measured)
4 passes per frame. ≈61 fps at 1440 with 65,536 points and at 390 DPR 1.5 with 25,600.

## Accessibility
Decorative. Still under reduced motion.

## References
three.js "VFX Flames" (billboarded sprites moved by noise), "VFX Tornado" (polar layers plus bloom),
"MaterialX Noise" (the same noise as Houdini, Blender and USD) · Ming-Jyun Hung "Drift"
(pointer-steered drifting particle field).
