# 21 · Volumetric light and god rays

**Says:** light gets a body: a beam in a room, sun between leaves. It adds atmosphere and directs the
eye without any text.
**Tier:** spectacular · ~750 KB (HTML 49 KB, photo 264 KB, depth 136 KB, blue noise 4 KB) · WebGL2.
Expensive at full resolution, acceptable at ½ or ¼.

## Two routes
- **Raymarch inside a volume**, accumulating light and density (a 3D noise texture or a photo plus
  depth), with dithering to hide banding.
- **God rays as a radial post-process** from the light source (three.js `GodraysNode`, with a
  depth-aware bilateral blur).

## Recipe (sunbeams through a forest canopy, raymarched over a photo plus depth)
1. Turn the photo into a volume: depth gives each pixel's distance. Project a **canopy ceiling** in
   the sun's direction, so a point is lit if its ray to the sun passes a gap.
2. Raymarch at **half resolution**, using **blue noise averaged over time** against stepping.
3. 3D fog, plus dust that glows only inside the beam.
4. The sun follows scroll or cursor, across 12 chapters.
5. Upsample with a depth-aware bilateral blur, and blend additively over the scene.

## Pitfalls
- Without dithering, bands are visible.
- A full-resolution volume is expensive.
- Sun spots on surfaces above the ceiling height draw a ring (a contour line). Limit spots to nearby
  surfaces.
- Lit fog in the first meters washes out the foreground and marks depth edges. **Zero the density near
  the eye.**
- A sun behind the scene center puts the beams facing the camera, which becomes a white blotch. As
  the sun passes the center, it must rise.
- A photo that already has painted rays fights the computed ones. Subtracting rays estimated by a
  directional blur only partly fixes it.
- The dark-channel prior errs on dark objects. Give the background distance a floor and draw near
  planes explicitly.

## Budget (measured)
60 fps at 1440 at DPR 1 and 2 (volume up to 1080×675) and at 390 DPR 3, including with 64 steps
(58–60 fps).

## Accessibility
Decorative. Still under reduced motion.

## References
three.js "Volumetric Lighting" (Bayer-dithered beams over a 3D noise texture), "Postprocessing —
Godrays" · Maxime Heckel "Shaping Light" · Luminhands (hands of emissive meshline tubes into a
blown-out bloom core).
