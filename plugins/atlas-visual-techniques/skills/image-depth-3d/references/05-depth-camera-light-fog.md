# 05 · Estimated depth: the camera enters, with light and fog by distance

**Says:** the photo becomes a place you enter. With every pixel's distance, the page chooses what
lights up, what blurs and where text is pinned: "come here".
**Tier:** spectacular · ~1.2 MB (nearly 1 MB before the first movement) · WebGL2.

## How it works
Photo with continuous depth → Depth Anything V2 Small → 16 bits packed into two PNG channels → a mesh
where each vertex sits at *ray direction × distance* → cut the jumps, and add a back layer with depth
pushed farther → shader with fog, a light band and a map view.

## Stack
Depth Anything V2 Small (Apache-2.0). It took 84 s on CPU at 1806×1036 and was slower on a contended
GPU. It also runs in the visitor's browser via transformers.js ONNX. Depth Anything 3 Small/Base
(Apache) and MoGe-2 ViT-S (MIT, metric) are untested alternatives. three.js r186.

## Recipe
1. Generate or shoot with a vanishing point and continuous depth, and no foreground blur.
2. Compute 16-bit depth. Store the **high byte in R and the low byte in G** of a 400 px-wide PNG,
   because the browser reads 16-bit PNG as 8 bits.
3. Inverse-depth to distance: `d = 1 / (s·(1/near − 1/far) + 1/far)`. Vertex = `rayDir(pixel) × d`,
   so the photo seen from the origin is identical.
4. Discard quads where max/min distance exceeds **1.18**. Add a back layer 3.5% farther, with a
   min-filter on depth and inpainting on color.
5. Camera: move forward at most **about 80% of the distance to the nearest object**, and much less
   sideways.
6. In the shader: fog by distance, a Gaussian light band around a target distance (a scanning line),
   and a mix with the depth map to show the relief.

```glsl
float depth = (texture(uDepth, uv).r * 255.0 * 256.0 + texture(uDepth, uv).g * 255.0) / 65535.0;
float dist  = 1.0 / (depth * (1.0/uNear - 1.0/uFar) + 1.0/uFar);
float band  = exp(-pow((dist - uScan) / uWidth, 2.0));
color = mix(color, uFogColor, 1.0 - exp(-dist * uFog)) + band * uBandColor;
```

## Pitfalls
- Walking too far turns the mesh into streaks. A row of trunks is one continuous surface, seen at a
  grazing angle from inside.
- 8-bit depth gives visible steps.
- Depth Anything V2 Base and Large and DA3 Large and Giant are CC-BY-NC (non-commercial).
- With a contended GPU, CPU was faster than Apple MPS for this small model.

## Budget (measured)
Color 409 KB, background 259 KB, depths 312 KB, three.js ~180 KB gzip. About 90k vertices on desktop
and 23k on mobile, at 60 fps.

## Accessibility and fallback
The canvas is `aria-hidden`, with the photo `<img>` underneath. Without WebGL2, show the photo and
the depth map as images. With reduced motion, show the middle pose of each chapter.

## Don't use when
The photo lacks continuous depth, the subject is stuck in the foreground, or the page must open
light.

## References
Codrops "WebGPU Scanning Effect with Depth Maps" (the closest relative of the light band) · Codrops
"WebGL for Designers" (auto depth map plus parallax) · Apple SHARP (photo → 3D Gaussians in under
1 s, research-only weights).
