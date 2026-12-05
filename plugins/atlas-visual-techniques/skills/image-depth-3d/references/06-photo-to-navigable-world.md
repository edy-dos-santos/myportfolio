# 06 · A photo becomes a navigable scene or world

**Says:** from one image comes a whole space the camera walks through, with what the photo didn't
show invented by the model: "enter, look around".
**Tier:** spectacular · ~1.7–2.6 MB · WebGL.

## How it works
Two routes:
- **Generative:** photo → a model that predicts the scene's Gaussians (SHARP) or generates a world
  around it (Marble, HunyuanWorld, Lyra) → `.spz` or `.ply` → Spark over three.js, with the camera
  held to a short path.
- **Depth route (what is commercially usable today):** photo plus depth map → a displaced mesh of
  ~566k vertices cut at the jumps, with a back layer filled by diffusion. Scroll walks about 4 m into
  the scene and the cursor looks around.

## License reality (11/2026)
- SHARP (2.62 GB): `apple-amlr`, non-commercial research. Depth Pro: the same.
- Marble: the free plan doesn't export. Splat export starts at US$20/month and commercial rights at
  US$35/month.
- HunyuanWorld 1.0 and Voyager: Tencent license, which excludes the EU, UK and South Korea and is
  accepted per use.
- Lyra (NVIDIA): needs CUDA.
- So for client work, use the depth route (family 05) with a short walk, and keep Spark (MIT) ready
  for a splat you capture yourself (family 03).

## Recipe (depth route)
1. Displace the mesh by depth, as in family 05.
2. **Cut by disparity difference** (e.g. 0.035, about 8× the ground's step), not by distance ratio. A
   ratio cut slices the ground near the horizon.
3. Grow the back-layer band **outward from the edges**, with width proportional to the jump. A
   "farthest nearby" window marks the whole ground instead.
4. Fill the hole **per distance band**. Filling without bands pulls sky or the trunk itself into it.
5. Keep the back layer on even at the origin pose, or every leaf gets a light 2 px outline from the
   cut.
6. The last chapter shows where the illusion ends. It is honest and memorable.

## Pitfalls
- Past about 4 m, side rows become trails (surfaces parallel to the photo's rays). Narrowing the FOV
  while walking hides part of it.
- What lies outside the original field is invented and poorer. Keep the camera on a short path.
- Cap DPR at 1.5 with adaptive reduction.

## Budget (measured)
About 1.7 MB of images on open, plus three.js. The mesh builds in 105–125 ms (566k vertices, 1.08M
triangles) on desktop, and in 88 ms on mobile (142k). 60 fps at 1440×900 and 390×844.

## Accessibility and fallback
The canvas is `aria-hidden`. Offer the original photo and a short video of the path. With reduced
motion, show still frames.

## Don't use when
The piece is commercial and there's no license for the model, or the visitor needs to see the back.

## References
World Labs Marble (`.spz` of 150k Gaussians over three r180) · Spark (MIT, reads ply, spz, splat and
ksplat) · PlayCanvas SuperSplat · ml-sharp-web (SHARP in the browser with ONNX Runtime Web, and a
WebGPU compute port).
