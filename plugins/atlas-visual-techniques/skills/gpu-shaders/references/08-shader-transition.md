# 08 · Shader transition

**Says:** the passage from one image to the next tells what changes between them: it burns, it
flows, it turns to grain. The transition becomes an argument.
**Tier:** strong · ~750 KB with photos (page ~24–39 KB, no library) · draws only while progress
changes · WebGL1/2.

## How it works
A fixed canvas with two textures (outgoing and incoming) and a progress value from 0 to 1. The
fragment shader decides, pixel by pixel, which one to show and what happens at the boundary.

## Recipe
1. Load the images as textures. Compute cover scale and a **focal point per image** in the shader.
2. **Dissolve:** `step(noise, progress)` plus a boundary band painted in an emissive color.
3. **Liquid:** a seamless flow texture offsets the two images' UVs in opposite directions, with a
   slight color offset.
4. **Pixel:** quantize UVs into blocks that grow until mid-passage. Each block switches on its turn,
   following a Bayer 8×8 threshold.
5. Gesture-chosen passages (fashion gallery): drag displaces along a fold map at the hand's angle,
   click opens a ripple at the touched point, scroll unravels the photo into weave threads, and arrows
   close it in pleats.
6. Redraw only when progress changes.

```glsl
vec2 coverUV(vec2 uv, vec2 imgSize, vec2 focus){
  float s = max(uRes.x/imgSize.x, uRes.y/imgSize.y);
  vec2 size = imgSize*s; vec2 off = (size-uRes)*focus;
  return (uv*uRes + off)/size;
}
float n = noise(uv*6.0); float edge = smoothstep(uP-0.04, uP, n) - step(uP, n);
vec3 col = mix(texture(uB, coverUV(uv,uSizeB,uFocusB)).rgb,
               texture(uA, coverUV(uv,uSizeA,uFocusA)).rgb, step(uP, n)) + edge*uGlow;
```

## Pitfalls
- Without cover-fit in the shader, images stretch on vertical screens.
- With reduced motion, stopping mid-passage can be too abstract. Prefer the final state.
- With `render(p)` a pure function of progress, going back is the same code from 1 to 0 and tests can
  freeze any frame. Otherwise each passage needs a reverse version.
- The final state of each slide should be still DOM, with canvas and SVG only during the passage. That
  gives reduced motion, print, PDF and a presenter's "next slide" view for free.
- Animated `wdth` reflows the line mid-passage. Lock each word's width, measured at rest, before
  animating.
- The incoming slide's image background covers the previous slide on frame 1, so keep it transparent
  during the passage.
- Chromatic offset above ~0.005 makes rainbow blotches on white-background photos.
- A narrow displacement threshold melts the photo into loose blobs, while a wide band reads as fabric
  folding.
- For a weave dissolve, equal delay in both directions looks pixelated. A large delay only on
  vertical threads gives a readable fringe.
- Two riso plates with the same gray curve give a uniform purple photo. Keep blue on shadows and pink
  on midtones.
- Swiping on touch doesn't generate `click`. Reset the "ignore next click" flag on every `pointerdown`
  or it eats the next tap.
- If a new key arrives mid-passage, finish the current one at its final state and queue the next.
  Cancelling mid-way leaves orphan canvas or SVG.
- High optical-size Didones erase the diagonal of the 4, so "04" reads as "01". Use low opsz and a
  heavier weight for numbers.
- Use `touch-action: pan-y` on the frame to separate horizontal gallery drag from page scroll.

## CSS/SVG alternative (no WebGL)
Two wavy `clip-path`s per image, one on the container and one on the `<img>`. They share the same
curve (12 points with random vertical offset joined by cubic Béziers), and the image mask starts
0.1 s after the container's. The band between the two edges reads as "the photo revealing". Each
image draws its own random offsets so two reveals never match. For page swaps, use native View
Transitions (family 35).

## Budget (measured)
Four photos: 756 KB, 60 fps, worst frame 18.7 ms. A 12-slide deck with canvas, SVG and CSS uses no
library, a 24 KB gzip HTML, ~34k particles at 1440, and draws nothing when idle. Fashion gallery
(WebGL1): 39 KB HTML plus 175 KB photos, ~54 fps uncapped, p95 33 ms.

## Accessibility and fallback
Photos exist in the DOM under the canvas. Without WebGL, use a CSS fade.

## References
Codrops "Dissolve Effect", "Shader Image Reveal", "Real-Time Datamosh with Three.js" · Darkroom
Engineering (native View Transitions at scale) · Maksym Ponomarenko (double wavy clip-path reveal).
