# 13 · Raymarching and signed distance fields (SDF)

**Says:** the form is a formula, not a file. So it can merge, open, repeat to the horizon and change
finish with nothing to download: "this was made to measure, not assembled from parts".
**Tier:** spectacular · ~20 KB page, 0 KB model · WebGL2, no library.

## How it works
A fullscreen triangle. For each pixel, a ray advances by the distance the SDF returns until it
touches the surface. The normal comes from finite differences, and light, occlusion and soft shadow
are computed from the same field.

## Recipe
1. Write the scene as `float map(vec3 p)`, combining primitives with `min`, `max(-a,b)` and `smin`.
2. March up to 100–170 steps. Stop when `d < 0.001*t`, with a distance limit.
3. Normal from 4 samples (tetrahedron), occlusion from 5, soft shadow from up to 40 (Íñigo Quilez
   soft shadow).
4. Render at 0.5–0.85 of the resolution and upscale. Adjust the scale from the FPS measured in the
   first seconds.
5. Draw lines, hatching and grain in a **second pass at full resolution** so they don't blur.
6. Uniforms interpolated by scroll change the scene with no recompile.
7. Show the formula with its current numbers under the controls, as real text.

```glsl
float smin(float a, float b, float k){ float h = max(k-abs(a-b),0.0)/k; return min(a,b) - h*h*k*0.25; }
float sdRoundBox(vec3 p, vec3 b, float r){ vec3 q = abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float map(vec3 p){
  // repeat: fold space, rotate per cell
  vec2 id = round(p.xz/uCell); p.xz -= id*uCell; p.xz *= rot(hash(id)*uSpin);
  float d = smin(sdRoundBox(p, vec3(.5), .08), length(p-vec3(0,.3,0))-.45, uMerge); // merge
  d = abs(d) - uShell;                         // shell
  return max(d, dot(p, uCutN) - uCutD);        // open: cut by a plane
}
vec3 normal(vec3 p){ const vec2 k = vec2(1,-1)*.5773*.0005;
  return normalize(k.xyy*map(p+k.xyy)+k.yyx*map(p+k.yyx)+k.yxy*map(p+k.yxy)+k.xxx*map(p+k.xxx)); }
```

## Pitfalls
- The cost is per pixel. Doubling resolution quadruples the time, and a mid-range phone is several
  times slower than an Apple M4.
- Resizing textures attached to a framebuffer froze the GPU on ANGLE/Metal. Create new textures on
  each scale change.
- Blending two fields at a chapter change can give frames with no object, so shorten the transition.
- **Repetition with per-cell rotation or scale makes the ray jump into the neighboring piece** (holes
  and stripes). Limit the step to `min(d × 0.85, 0.35)`, only when repeating, with up to 220 steps.
  Thin stripes up close remain. Evaluating neighbor cells fixes them but doubles the shader.
- Don't name a variable `exp`, because it shadows `exp()`.
- Light pages: check accent contrast. Terracotta `#a8482a` on `#d4ccc0` fails axe, and `#8a361d`
  passes. Body-text formulas in monospace need 15 px on mobile, with wrapping.
- Uncapped frame rate plus canvas rescaling caused one-second gaps with no frames in headless runs.
  With vsync it doesn't happen.

## Budget (measured)
1.4–4.5 ms per frame at 1440×900 at 0.85 scale. 60 fps with vsync at 1440 and 390, rendering at
75–85%. About 410–430 fps uncapped with one piece.

## Accessibility and fallback
Still poses per chapter under reduced motion. Without WebGL, images from the shader's own render.

## Don't use when
Objects need organic detail that a scan or model already gives, or large screens on weak devices.

## References
Vercel "From Rays to Meshes" (prism: literal raymarching with 16 samples per pixel splitting RGB,
later migrated to a precomputed mesh for cost) · Maxime Heckel "Painting with Math" and "Real-time
Cloudscapes" (volumetric raymarching accumulating noise density) · three.js `RaymarchingBox`
(official volume raymarching).
