# 56 · Poster mockup on a wall

**Says:** the piece gets wrinkles, a torn corner and the wall's texture showing through the ink. It
shows the poster existing in the world before it's actually printed.
**Tier:** spectacular live (274–360 KB: HTML 22 KB, poster WebP 253 KB) · WebGL2, no library · when
still and without tree shadow, it doesn't redraw · offline mockup takes 7.3 s at 2100×1500.

## Offline (numpy, scipy, ImageMagick)
1. Generate the concrete wall: fractal noise in 4 octaves, pores by threshold, low-frequency stains,
   and a slight raking-light gradient.
2. Apply wrinkles to the poster: low-frequency shading from the gradient of smoothed noise, **before
   any distortion**. Applying it after the perspective loses the light direction relative to the wall.
3. Cut a corner (an alpha mask with a diagonal threshold plus noise), then apply ImageMagick's 4-point
   perspective: `magick poster.png -distort Perspective '0,0 x1,y1  W,0 x2,y2  W,H x3,y3  0,H x4,y4' out.png`.
4. **Multiply** the distorted poster onto the wall, so the concrete texture shows through the ink, and
   add a short offset shadow.

## Live (WebGL2, one ray per pixel)
The poster is pasted on a noise-generated wall (plaster, whitewashed brick or concrete), with wrinkles
and glue bubbles, a torn corner with white fiber, wall relief showing through the ink, rain streaks, a
thin edge shadow and the sun changing with the time of day. **Time on the street** fades, yellows and
tears it further. Optional tree shadow casts sun discs between leaves. Drag rotates the wall, and the
PNG can be downloaded.

## Pitfalls
- The edge shadow falls on the wrong side if the offset is subtracted. The coverage sample walks
  **toward the light** so the shadow falls opposite.
- Leaf shadow by fbm becomes cloud. **Worley discs elongated along the light direction** read as sun
  between leaves, but uniform ones look like snow, so vary density and radius per cell. Start with the
  effect off.
- Pores by `step()` on value noise have hard edges and form worms. Use `smoothstep` with a wide band and
  fine grain.
- On narrow screens the poster crops, so camera distance grows with `0.78/aspect`.
- The original 2.1 MB JPEG poster at 960 px WebP q80 is 253 KB, with no visible loss on the wall.

## Accessibility
Static image, with alt text describing the piece and the wall.
