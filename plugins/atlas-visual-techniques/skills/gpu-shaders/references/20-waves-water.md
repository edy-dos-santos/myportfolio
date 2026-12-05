# 20 · Waves and water

**Says:** water is the most recognizable material and the hardest. Done well, it gives calm, depth
and a sense of place.
**Tier:** spectacular · ~215 KB (page 18 KB gzip + three.js, no images) · WebGL.

## How it works
Displace vertices with a sum of waves (Gerstner) or noise in `positionNode`. Color by depth and
Fresnel, reflect the sky, and add foam on crests.

## Recipe (lake at dawn demo)
1. A large plane with more subdivision near the camera: a **polar mesh that follows the camera** (108k
   vertices, 58k on mobile).
2. Sixteen Gerstner waves: eight displace the mesh and eight act only on the normal. Use four or more
   different directions.
3. Fresnel (Schlick) between the reflected procedural sky and the sand seen through the refracted
   ray, with **per-channel absorption** by depth.
4. Drop rings from a 256² height simulation in a ping-pong texture (1–3 passes per frame).
5. Three times of dawn, chosen by scroll.

```glsl
vec3 gerstner(vec2 p, vec2 dir, float steep, float wl, float t, inout vec3 T, inout vec3 B){
  float k = 6.28318/wl, c = sqrt(9.8/k), f = k*(dot(dir,p) - c*t), a = steep/k;
  T += vec3(-dir.x*dir.x*steep*sin(f), dir.x*steep*cos(f), -dir.x*dir.y*steep*sin(f));
  B += vec3(-dir.x*dir.y*steep*sin(f), dir.y*steep*cos(f), -dir.y*dir.y*steep*sin(f));
  return vec3(dir.x*a*cos(f), a*sin(f), dir.y*a*cos(f));
}
float fresnel = 0.02 + 0.98*pow(1.0 - max(dot(N, V), 0.0), 5.0);
// fade sub-pixel waves near the horizon: amp *= 1.0 - smoothstep(0.25, 1.0, fwidth(restPos.x)/wl)
```

## Pitfalls
- Waves in the same direction reveal the pattern.
- A horizon without fog cuts off sharply.
- **Waves smaller than a pixel shimmer at the horizon.** Fade each wave by the ratio of
  `fwidth(rest position)` to its wavelength.
- Drop rings vanish under ordinary waves because their slope is smaller. Lower the overall amplitude
  (a calm lake) and strengthen the ring. Check the simulation texture before touching the shader.
- One smooth pulse in the discrete wave equation gives a single ring. **Four pulses of alternating
  sign 0.12 s apart** give a drop's ring train.
- A single-layer procedural caustic reads as a swimming pool. Use two layers at different scale and
  rotation, with the domain warped by noise.
- A sun at fixed azimuth falls behind the text card. Each framing with text on the right must look
  left of the sun.
- The morning sky brightens and kills cream text contrast, so add a veil behind the card proportional
  to the time of day.
- A procedural hill of 2–3° hides a low sun. Measure the profile against the sun's elevation before
  adjusting color.

## Budget (measured)
60 fps in every chapter at 1440×900 (density 1.5) and 390×844 (1.5).

## Accessibility
Continuous motion, so stop it under reduced motion.

## References
three.js "TSL Raging Sea" (`mx_noise_float` on `positionLocal`), "Ocean" (`WaterMesh` + `SkyMesh`),
"Water" (MRT, separate emissive, bloom + FXAA) · BL/S Studio "Dissecting a Wavy Shader" (faceted
wavy glass with Glass, Chromatic and Breath controls).
