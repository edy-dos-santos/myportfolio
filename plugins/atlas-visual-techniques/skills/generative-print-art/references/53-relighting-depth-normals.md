# 53 · Relighting by depth and normal maps

**Says:** another time of day in the same scene. The light follows the cursor, or scroll on the page.
**Tier:** spectacular · 658 KB initial (HTML 43 KB + four maps 615 KB), 3.0 MB with the trail and
portrait loaded later · WebGL2, no three.js · zero cost when still.

## How it works
Depth Anything V2 **Small** (Apache-2.0, 25M params) estimates depth for each photo. The gradient of
smoothed depth (plus fine relief from the photo's own luminance) becomes a normal map. An **albedo as
a ratio image** (photo divided by a heavily smoothed estimate of the original lighting) lets a shader
recompute light from any direction.

## Recipe
1. Estimate depth and normalize from 0 (far) to 1 (near). Inference takes 1.0–3.1 s per image.
2. Smooth depth (large form) and **add the fine relief of luminance** (pore, fiber, husk) before
   taking the gradient. Without it the normal is too smooth.
3. **Clip the gradient to ±0.9.** Without a cap, the depth jump at the contour becomes a dark halo in
   the normal, which is the technique's most visible defect.
4. Albedo = photo / blur(photo, large), so new light doesn't inherit the capture's light.
5. In the shader, read photo, normals, depth and albedo, and recompute Lambert lighting (plus specular,
   ray-marched shadow and fill) from the cursor or scroll position.

The demo shows seven steps: photo → depth → normals → diffuse → specular → shadow by ray marching →
fill. The trail then crosses the day with scroll, and the portrait switches window, candle, late
afternoon and moonlight.

```glsl
vec3 N = normalize(texture(uNormal, uv).xyz * 2.0 - 1.0);
vec3 L = normalize(vec3(uLight.xy - uv, uLightZ));
float diff = max(dot(N, L), 0.0);
float spec = pow(max(dot(reflect(-L, N), vec3(0,0,1)), 0.0), uShine) * uSpec;
// cone-marched shadow: sample a higher mip of height as distance grows → soft penumbra for free
float sh = 1.0; float t = 0.01;
for (int i = 0; i < 24; i++) { vec2 p = uv + L.xy * t; float lod = log2(1.0 + t * uRes);
  float h = textureLod(uHeight, p, lod).r; float rayH = height + L.z * t;
  sh = min(sh, clamp((rayH - h) * uK / t, 0.0, 1.0)); t += 0.01 + t * 0.15; }
vec3 col = albedo * (uAmbient + uLightColor * diff * sh) + spec * sh;
```

## Pitfalls
- 8-bit depth gives contour lines in the normal on flat areas. Blur heavily **only away from
  contours**, using a dilated contour mask, or the wide blur halos the background near the edge.
- **Eroding height before smoothing** pushes the contour ramp inside the object, so the background
  near the edge stays flat and the halo disappears.
- A fixed-step shadow march is hard and grainy. Sample a higher mip of the height as distance grows
  (**cone marching**) for soft penumbra without more steps.
- **A NaN blanks the whole screen**, including the background outside the photo, and
  `mix(bg, scene, 0.0)` still propagates NaN.
- In a perspective scene, depth isn't height, so the cast shadow isn't physical. There, the reading
  comes from the normal, the sun's color and fog by depth.
- If Python can't `import torch`, find the environment that has it before concluding the model isn't
  installed. Depth Anything V2 Base and Large are non-commercial.

## Accessibility and fallback
With WebGL, the canvas is `aria-hidden` and the original `<img>` stays behind it. Without WebGL or
under reduced motion, show a static, already relit version with no interaction.
