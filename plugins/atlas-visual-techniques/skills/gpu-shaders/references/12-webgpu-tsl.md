# 12 · WebGPU and node materials (TSL)

**Says:** this isn't an effect, it's the base. The same material, written once, runs on WebGPU and
WebGL2. It lets you ask the GPU for what used to freeze a page (tens of thousands of objects,
physics, post-processing) without writing separate code per device.
**Tier:** spectacular as a demo (~630 KB) · three.js with WebGPU is 316–319 KB, about 130 KB more than
the WebGL-only build.

## Setup
```html
<script type="importmap">{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.webgpu.min.js",
  "three/tsl": "https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.tsl.min.js"
}}</script>
<script type="module">
import * as THREE from 'three';
import { Fn, uniform, instanceIndex, instancedArray, hash, mx_noise_float,
         positionLocal, normalLocal, time } from 'three/tsl';

const adapter = navigator.gpu && await navigator.gpu.requestAdapter();
const renderer = new THREE.WebGPURenderer({ antialias: true, forceWebGL: !adapter });
await renderer.init();                       // forgetting this = black first frame, no error
console.log(renderer.backend.isWebGPUBackend ? 'WebGPU' : 'WebGL2');

const amp = uniform(0.2);                    // update with amp.value = … (no recompile)
const mat = new THREE.MeshStandardNodeMaterial();
mat.positionNode = positionLocal.add(normalLocal.mul(mx_noise_float(positionLocal.mul(3).add(time)).mul(amp)));

// compute
const N = 42000, pos = instancedArray(N, 'vec3');
const step = Fn(() => { const p = pos.element(instanceIndex); p.y.addAssign(hash(instanceIndex).mul(0.01)); })().compute(N);
renderer.setAnimationLoop(() => { renderer.compute(step); renderer.render(scene, camera); });
</script>
```

## Recipe
1. Map `three` → `three.webgpu.min.js` and `three/tsl` → `three.tsl.min.js` in the import map, at the
   same version.
2. Call `await renderer.init()`, then read `renderer.backend.isWebGPUBackend` to know which backend
   you got.
3. Replace `ShaderMaterial` with `MeshStandardNodeMaterial` or `MeshBasicNodeMaterial`, using
   `colorNode`, `positionNode` and `normalNode`.
4. Write functions with `Fn(() => {…})`. For per-instance variation, use `instanceIndex`, `hash()` and
   `mx_noise_float()`.
5. Create uniforms with `uniform(v)` and set `.value` from JS, with no recompile.
6. Compute: `instancedArray(n, 'vec3')` → `Fn(…)().compute(n)` → `renderer.compute(node)` each
   frame.

## Pitfalls
- The post-processing API was renamed between revisions (`PostProcessing` became `RenderPipeline` in
  r186). Pin the version and read the official example from the **same tag**.
- r187 (10/2026) removes code deprecated since r177. Read the 186→187 migration guide.
- Headless Chromium needs `--enable-unsafe-webgpu`. Test both backends.
- Safari has WebGPU only from version 26, so **test** the WebGL2 fallback rather than assuming it
  works.
- You can write TSL and still force WebGL2 (`forceWebGL: true`). That keeps one codebase without
  betting a client site on WebGPU maturity. Moto Finance does this in production.
- **Don't share one node tree between two renderers.** PMREM textures belong to whoever created them.
  Build the scene twice from the same function, each with its own uniforms.
- Two renderers drawing fullscreen cost double. With `setScissor` so each draws only its side of a
  split (with a 6 px margin), the demo went from 45 to 60 fps.
- `renderer.debug.getShaderAsync(scene, camera, object)` returns the generated WGSL and GLSL, 1,500–
  1,650 lines each. Show only from `fn main` or `void main`.
- Pack bump, roughness and night lights into the three channels of one texture. Sample it once with
  an explicit `uv()` stored in a variable. The production code read did this specifically on Safari
  and mobile, which looks like a workaround.
- Pause `setAnimationLoop` with an `IntersectionObserver` (`rootMargin: 400px`) when off screen.
- 3D noise on local position stretched 6× in x and z but 0.8× in y gives a seamless vertical drip
  around a lathe shape. Use `atan` only at the glaze edge, at small amplitude.

## Budget (measured)
42k instances with compute ran at 181–439 fps uncapped at 1440 on WebGPU and 192–373 fps on WebGL2,
and 60 fps with vsync. "One material, two engines" demo: ≈338 KB, 60 fps at 1440 and 390 with both
renderers live.

## Accessibility and fallback
The canvas is `aria-hidden` and text stays in the DOM. Without a GPU, show a static image. With
reduced motion, show a still scene.

## Don't use when
A simple fragment shader does the job (transition, grain). Raw WebGL or Paper Shaders weigh a
fraction.

## References
three.js examples "TSL Galaxy", "TSL Procedural Terrain" · Makio MeshLine (lit GPU tubes in TSL) ·
Maxime Heckel "Field Guide to TSL and WebGPU" · Codrops "Page Transitions with WebGPU" · Moto Finance
globe (day and night textures mixed by `dot(normal, sun)` with smoothstep, plus a BackSide Fresnel
atmosphere, with `forceWebGL:true` in production).
