# 03 · Gaussian splatting

**Says:** a real place or object captured with photographic fidelity and navigable in 3D: "this was
seen, not drawn".
**Tier:** spectacular · ~5.6–6 MB · sorts every frame · WebGL. Mobile suffers.

## How it works
Photos or video around the object → camera poses → Gaussian optimization (splat) → a WebGL or WebGPU
viewer that sorts and blends millions of anisotropic Gaussians every frame.

## Stack
- Train without CUDA or payment: **OpenSplat** (AGPL-3.0, Metal by default on macOS) or **Brush**
  (Apache-2.0, Rust/WebGPU). Camera poses come from COLMAP.
- View: **Spark 2.2** (`@sparkjsdev/spark`, MIT, the most active, with LOD and streaming since 2.0)
  or GaussianSplats3D 0.4.7 (MIT). Formats: `.spz` (compressed), `.ksplat`, `.splat`, `.ply`.
- Watch: Radix (`@sparkjsdev/radix`, 0.0.1, 10/2026) draws splats through three's WebGPURenderer
  with a WebGL2 fallback. It is unmeasured, so don't ship it yet.

## Recipe
1. Film 1–2 minutes around the object, with constant light and no reflections. Extract about 150
   frames with ffmpeg.
2. Get poses with COLMAP, then train with OpenSplat (`--num-iters 7000`) or Brush.
3. Convert to `.spz` or `.ksplat` and load with Spark over three.js.
4. Tie the camera to scroll along a recorded path (a Catmull-Rom curve).

**Single-photo splat** (what the demo did): build about 130k Gaussians from one photo plus its depth
map. It convinces only within about ±10°. At depth jumps, discs facing the original camera become
streaks from the side.

## Pitfalls
- Uncompressed files run 10–60 MB, so use LOD and progressive loading.
- OpenSplat is AGPL. Using the binary to generate assets is free; embedding its code in a service is
  not.
- Spark 2.2 imports `three/addons/postprocessing/Pass.js`, so the import map needs `"three/addons/"`.
- `objectModifier` (dyno) runs in the generator. After changing a `dynoFloat`, call `updateVersion()`.
- Estimated depth is blurry at contours. If you don't push each jump pixel firmly near or far, loose
  splats appear between object and background.
- To match the photo pixel for pixel, the camera must be the generation camera. Change framing only
  with `setViewOffset` and a rotation about a pivot that is also applied to the orientation.

## Budget (measured)
6.0 MB transferred (`.splat` 4.2 MB, Spark 834 KB). 60 fps at 1440 and 390 with DPR 1.5. Sorting
131,780 splats takes 7–12 ms median on an Apple M-series chip.

## Accessibility and fallback
Provide a still photo and a description, because the content is purely visual.

## Don't use when
A good photograph does the job, or the audience is on entry-level phones.

## References
Codrops "Reall3dViewer" · World Labs Marble gallery (150k-Gaussian `.spz` files over three r180) ·
PlayCanvas SuperSplat (editor in WebGPU).
