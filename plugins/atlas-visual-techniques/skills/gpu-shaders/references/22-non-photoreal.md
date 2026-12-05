# 22 · Hand-painted and non-photorealistic materials (NPR)

**Says:** the same 3D object can look like a photo, an illustration, gouache or ink. This takes 3D out
of "generic engine" and into the brand's language.
**Tier:** spectacular · ~217 KB (page 25 KB + three.js WebGL, no images) · WebGL. Toon and hatching are
cheap, and Kuwahara is the expensive part.

## How it works
Quantized lighting in bands (toon), outlines from edge detection on depth and normal in a separate
pass, screen-space hatching in shadows, a Kuwahara filter for brush strokes, and paper texture on
top.

## Recipe (photo, gouache, ink still life)
1. Render the scene **twice per frame**: color with MSAA, and normals with a `DepthTexture`.
2. One post shader paints three finishes:
   - **photo:** ACES plus vignette.
   - **gouache:** 4-quadrant Kuwahara with reads offset by noise, light posterization, lifted shadows,
     paper.
   - **ink:** three wash tones with a trembling edge, hatching only in deep shadow, and contour from
     normal and depth sampled at a jittered point.
3. The switch is a **brush stroke that sweeps the screen**. During the sweep both finishes compute
   per pixel; otherwise only one runs, via a uniform branch.

```glsl
float toon = floor(diffuse * 3.0) / 3.0;                     // bands → palette ramp
float edge = step(uT, fwidth(depth)*uDk + length(fwidth(normal))*uNk);
float hatch = step(fract((gl_FragCoord.x + gl_FragCoord.y) / 6.0), 1.0 - shade); // diagonal lines in shadow
```

## Pitfalls
- Lines computed at reduced resolution blur, so use a separate pass at full resolution.
- Small relief detail vanishes into the bands.
- **Kuwahara with radius 5 at screen resolution is barely visible** on a clean image. Space the samples
  (1.5 px × density), offset reads by noise and posterize lightly, and the paint blotch appears.
- A strong black contour on gouache becomes a cartoon. In gouache the edge only darkens the color
  (40%), and the black line belongs to ink.
- Dark-scene luminance used directly leaves the ink version all gray and hatched. Remap with
  `smoothstep(0.04, 0.5, l)` before quantizing the wash.
- A short wall and cloth show as blank paper when the table rotates, so enlarge them (wall 30 m, cloth
  12 m).
- Card text must switch color with the finish (a paper class in ink mode), or it vanishes on light
  paper.

## Budget (measured)
60 fps with vsync at 1440 (density 1.25) and 390 (1.5) in gouache, the most expensive finish at 196
reads per pixel. Uncapped: 100–140 fps at 1440 and ~350 at 390.

## Accessibility
Nothing changes: it's just the finish.

## References
Cartier "Le Chœur des Pierres" (gouache-finished gems) · Ming-Jyun Hung "Still, From Akira to Ink
Wash" (generative ink garden in WebGPU) · Maxime Heckel "Moebius-Style Post-Processing" and "On
Crafting Painterly Shaders" · three.js "Toon Material" with `toonOutlinePass`.
