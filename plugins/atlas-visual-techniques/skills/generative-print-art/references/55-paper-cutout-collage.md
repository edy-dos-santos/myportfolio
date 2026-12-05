# 55 · Collage of cutouts on simulated paper

**Says:** many layers of treatment, cut and pasted like physical paper. The graphics look handmade
even though code composed them.
**Tier:** strong · ~408–510 KB (HTML 26 KB, two cutouts 55 and 68 KB, three photos, paper texture) ·
canvas 2D, no library · building eight pieces takes ~0.87 s once.

Torn-edge pieces are implemented in `scripts/treatments.py` (`torn`).

## How it works
Each cutout (a silhouette with alpha) gets a **torn paper edge**: the mask is eroded by high-frequency
noise, with a light fiber fringe. It also gets a **thickness shadow** (the same mask, offset and
blurred) before being multiplied onto the canvas.

## Recipe
1. Cut out the subject (Apple Vision on macOS, compiled once with `swiftc`, then a fraction of a
   second per image, or any commercial-safe segmenter).
2. For each cutout, compute the **signed distance** to the mask edge (outside minus inside, with
   `scipy.ndimage.distance_transform_edt` on both), and compare it with high-frequency noise. What
   survives is the torn body. A thin band beyond it becomes light fiber.
3. Shadow = the mask itself, blurred and offset. Direction and distance define the paper's thickness.
4. Compose layer by layer over a textured paper background: **shadow first (multiply), then the fiber
   fringe, then the colored body**.

```python
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
inside = mask > .5
sdf = edt(~inside) - edt(inside)                         # signed: >0 outside, <0 inside
noise = gaussian_filter(rng.standard_normal(mask.shape), 1.2) * 6 + gaussian_filter(rng.standard_normal(mask.shape), 6) * 10
body = sdf + noise < 0                                    # can tear INTO the photo, not only outside
fiber = (sdf + noise < 3 + 2*gaussian_filter(rng.random(mask.shape), 2)) & ~body
shadow = np.roll(gaussian_filter((body|fiber).astype(float), 6), (8, 6), (0, 1))
```

## Browser demo (canvas 2D)
Eight pieces: a forest strip in cyanotype, a portrait in black halftone torn all round, a cocoa pod cut
with scissors, hands in one pink ink, an orange disc, a typed strip and masking tape. The edge comes
from the signed distance to the silhouette compared with noise, the white fringe is the tear's fiber,
and the shadow is the shape itself, growing when the paper is lifted. The visitor drags, rotates,
shuffles, re-tears, adjusts roughness and saves a PNG.

## Pitfalls
- Without the distance transform (erosion by noise), the paper edge is too straight. The light fiber
  fringe and the offset shadow are what sell the tear as physical.
- Distance only from outside the silhouette can't tear *into* the photo, so use the **signed**
  distance.
- A torn edge without the white fiber fringe looks like a digital cutout. The fringe needs
  noise-modulated width and loose fibers.
- An automatic cutout can cut the wrong thing (the hands' cut lost the pod and kept the shirt). Then
  use the whole photo torn as a strip.
- For pieces with alpha, clicks on transparent areas must pass to the piece below, or the visitor grabs
  the wrong one (hit-test against the alpha).
- Orange `#97471a` on table `#d9cdb8` fails contrast, and `#763310` passes.

## Budget (measured)
The offline 4-layer collage at 2000×1600 takes 37.9 s.

## Accessibility
Static composed image, with alt text describing the layers.
