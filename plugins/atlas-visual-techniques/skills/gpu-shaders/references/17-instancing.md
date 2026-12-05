# 17 · Instancing thousands of objects

**Says:** quantity becomes the argument: a field of seeds, a crowd, a swarm. The GPU draws everything
in one call, and each piece can still react on its own.
**Tier:** spectacular · ~333 KB (page 23 KB + three.js WebGPU) · WebGPU, with compute falling back to
transform feedback on WebGL2.

## How it works
`InstancedMesh(geo, mat, n)` draws one geometry as n copies in a single draw call. Per-instance
variation comes from nodes (`instanceIndex`, `hash`) or a buffer, and cursor reaction runs in compute.
Use `BatchedMesh` when pieces are *different* geometries.

## Recipe (pin board demo: 42,008 steel pins, 15,080 on mobile)
1. Use low-poly geometry: quantity hides detail (a 112-triangle capsule).
2. Compute the per-instance transform **in `positionNode` from the index**, with no JS loop and no
   per-instance matrix. Grid position = f(`instanceIndex`), and `mesh.count = N`.
3. A compute shader keeps depth and velocity per pin and presses pins under the finger, in a wave, in
   a rain of ten drops, or in a word read from a 2D canvas into a buffer.
4. Each pin returns with **spring and damping drawn from `hash(instanceIndex)`**, so the word dissolves
   in its own order instead of as one block.
5. Use fewer instances on mobile, with its own grid (116×130 instead of 236 columns), a smaller font
   and a higher camera.

```js
const depth = instancedArray(N, 'float'), vel = instancedArray(N, 'float');
const wordMask = instancedArray(canvasPixelsFloat32, 'float');   // accepts a prefilled Float32Array
const press = Fn(() => {
  const i = instanceIndex, d = depth.element(i), v = vel.element(i);
  const k = mix(20, 60, hash(i)), c = mix(4, 9, hash(i.add(7)));
  v.addAssign(k.mul(target(i).sub(d)).sub(c.mul(v)).mul(dt));
  d.addAssign(v.mul(dt));
})().compute(N);
material.positionNode = positionLocal.add(vec3(gridXY(instanceIndex), depth.element(instanceIndex)));
```

## Pitfalls
- Updating matrices in JS every frame kills the gain.
- Transparency with thousands of instances needs sorting, so prefer opaque.
- One slow return model serves touch but ruins the wave: pins don't return between rings, and the wave
  becomes a sunken disc. Use a return multiplier per mode (30× wave, 6× rain).
- Light pins under a text card kill contrast. Use dark steel (`#6a7079`–`#9aa1aa`), grazing light and
  low ambient.
- Draw the word into a canvas the size of the grid (one pixel per pin) and read it once. Don't sample
  a texture in compute.
- `renderer.info.render.drawCalls` counts every call (4 in the scene). Report the 1 call for the pins,
  which is what matters.

## Budget (measured)
A 70-triangle seed × 42k instances (14k on mobile) runs at 60 fps, and the bottleneck becomes
vertices × instances. Pin board: 4.7M triangles at 1440 (1.7M mobile), 60 fps with vsync, 136–151 fps
uncapped at 1440 and ~500 at 390. WebGL2 (`?gl`) runs the same compute via transform feedback at
55 fps.

## Accessibility
The set is decorative, and the information lives in text.

## References
three.js "Instance Mesh" (TSL per-instance color), "Batch Mesh" (different meshes, one draw, GPU
radix sort), "Skinning Instancing" (thousands of skinned characters).
