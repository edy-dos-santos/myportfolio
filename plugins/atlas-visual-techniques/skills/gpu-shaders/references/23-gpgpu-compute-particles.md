# 23 · GPGPU and compute: particles with behavior

**Says:** particles that don't just float: they flock, orbit and flee. The movement carries an idea
(the collective, attraction, dispersion).
**Tier:** spectacular · ~365 KB (HTML 18 KB gzip + three.js 312 KB; 90 KB of images only without WebGL)
· WebGPU, with a WebGL2 fallback.

## How it works
Particle state (position, velocity) lives in GPU buffers and is updated by compute (WebGPU/TSL) or by
ping-pong textures (FBO, WebGL). The vertex stage reads the state.

## Recipe
```js
const pos = instancedArray(N, 'vec3'), vel = instancedArray(N, 'vec3');
const update = Fn(() => {
  const p = pos.element(instanceIndex), v = vel.element(instanceIndex);
  // read neighbourhood density from the additive grid (see below), steer, integrate
  p.addAssign(v.mul(dt));
})().compute(N);
renderer.compute(update);                 // before render
material.positionNode = pos.toAttribute(); // mesh.frustumCulled = false
```

## Flock that writes a word, then disperses (131k birds)
- Separation, alignment and cohesion are read from an **additive density grid with mipmaps**, with no
  atomics. Draw each particle as a 1 px `Points` with `ONE/ONE` blending into a HalfFloat render
  target with mipmaps. This works the same on both backends.
- Birds orbit attractors, flee the cursor, form an accented word sampled from the font, and disperse
  on scroll.
- GPU time is shown against the same step in JS: ≈0.2 ms on the GPU versus ≈30 ms in JS.

## Pitfalls
- Reading a buffer back to the CPU stalls the frame.
- Without WebGPU, three's compute falls back to transform feedback. Check with `?gl=1`.
- A `Mesh` with `count` reading `toAttribute()` needs `frustumCulled = false`.
- A render-target texture read in compute has **v = 0 at the top** on WebGPU *and* in the
  WebGPURenderer's WebGL2 fallback. Without flipping `uv.y` (and the sign of the vertical step), the
  flock mirrors about the screen's middle with a horizontal seam.
- Make grid width and height multiples of 16. Otherwise the high mip levels cover a smaller area and
  cohesion pushes the flock into a corner.
- **Separation as an always-on density gradient becomes a uniform gas.** Repel only above a preferred
  density and attract only below it. That gives edges, folds and holes in the flock.
- `timestamp-query` is quantized (~0.065 ms) and three returns only the last frame, so show an average
  of several reads. Calling `resolveTimestampsAsync` without `trackTimestamp` warns.
- With additive blending and bloom, a CSS veil doesn't protect text. **Kill the sprites in the shader**
  inside the visible card's rectangle and the bar's strip.

## Budget (measured)
WebGPU: 60 fps at 1440 with 131,072 birds (compute ≈0.2 ms) and at 390 with 65,536 (≈0.11 ms).
WebGL2: 60 fps with 49,152 and 24,576.

## Accessibility
Decorative. Freeze under reduced motion.

## References
three.js "Compute Particles", "Compute Birds" (boids ported from GPUComputationRenderer to compute),
"TSL Compute Attractors Particles" · Maxime Heckel "The Magical World of Particles" (FBO ping-pong in
R3F, the classic WebGL way).
