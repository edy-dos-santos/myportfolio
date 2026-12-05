# 51 · Glitch: pixel sorting and databending

**Says:** the image shows its own medium failing: digital, unstable, experimental.
**Tier:** spectacular live (355 KB initial load, 2.3 MB with the datamosh atlases loaded from chapter
2) · offline 54–188 KB WebP · 60 fps live, zero cost when still.

Implemented offline in `scripts/treatments.py` (`pixelsort`, `databend`).

## Treatments
- **Pixel sorting** (Kim Asendorf, 2010): in each column, contiguous runs of pixels whose luminance
  falls within a **light band (0.28–0.86)** are reordered by luminance. *Without that ceiling, shadows
  and blown highlights become noise instead of drips.*
- **Databending:** random bytes (outside `0xFF` markers) are swapped **inside the compressed stream** of
  a saved JPEG, after the SOS marker. The decoder keeps reading, but DCT blocks come out misaligned.
  **Retry up to 40 times** until the mean pixel difference falls in 0.02–0.09: outside that range the
  JPEG won't open or nothing visible changes. *Reopening the result in another editor recompresses it
  and erases the effect.*

## Live on the GPU (WebGL2, no library, tied to scroll)
Three failures: the light band entering the queue and the sorting passes; the 8×8 block and the
swapped byte; datamosh with motion vectors estimated per block, a deleted keyframe, a repeated frame,
and the **intra refresh that heals**.
- **Odd-even transposition sort** between neighbors that are both in the band never changes the set of
  in-band positions. Runs are stable, so checkpoints every 48 passes let scroll go back without
  recomputing from zero. 64 passes per frame still run at 60 fps.
- When writing vectors for several frames into one texture while changing the viewport,
  `gl_FragCoord` counts from the *target*, not the viewport. Subtract the offset, or every frame
  fetches the wrong block.
- Motion search by minimum difference alone gives random vectors on flat sky. **Add `λ·|v|` to the
  cost**, as an encoder pays bits per vector, so the zero vector wins where there's no texture.
- Datamosh with the residual measured against the original (open loop) drifts before the cut. Until
  the cut the reconstructed frame *is* the original, and error only starts without the keyframe.
- Interpolating the P-frame by half (vector × fraction) creates double edges. Video is discrete, so
  scroll picks the nearest whole frame.
- For intra refresh, a clean new column alone isn't enough, because vectors carry dirt back. Everything
  left of the column must be clean, as in real intra-refresh where vectors in the refreshed area don't
  point into the dirty area.
- Switching the sort rule restarts from the clean photo. Show the last result frozen until the new
  sort catches up, so no clean frame flashes.

## Accessibility
The offline version is a static image, without motion.
