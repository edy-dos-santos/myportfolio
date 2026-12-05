# Render and QA

## What `render-loop.mjs` does

1. Serves the loop's folder over `127.0.0.1` (so overlay images don't taint the canvas) and opens it
   in headless Chromium with `?render&w&h&ss`.
2. **Check** (always first, on 320-px sharp frames):
   - **Determinism:** the same `t` rendered twice must be identical (difference exactly 0).
   - **Closure:** the frame at exactly `LOOP` (no wrapping) against the frame at 0. The mean
     difference must be < 0.5 / 255. Antialiasing noise is allowed; a shifted pattern isn't.
   - **Seam step:** the change from the last frame (`LOOP − 1/fps`) to frame 0, compared with the
     steps beside it and at 12 moments spread through the loop. It passes under 2×. This
     compares the seam with the loop's own motion, so a fast loop isn't flagged just for moving
     fast, and a seam that falls inside a hold reads as 0.
3. **Frames:** `frame(t)` renders `samples` sub-frames across the shutter, centred on `t`, and shifts
   each by a different sub-pixel offset (Halton 2,3). The average is motion blur **and** 8× antialiasing
   in one pass: the accumulation-buffer technique. It looks the same as 2× supersampling at about a
   quarter of the cost. `--ss 2` adds real supersampling on top. Sums are integers, and with
   `--alpha` they are premultiplied by alpha, so blurred edges over transparency have no dark fringe.
   Time wraps with `mod`, so the shutter of frame 0 includes the end of the loop: the blur is
   continuous across the seam.
4. **Encode:** the PNG frames are piped to ffmpeg, then the file is re-checked (`--qa`).

## Settings and why

| Setting | Default | Why |
|---|---|---|
| Length | 12 s, 288 frames | many periods divide it (1, 1.5, 2, 3, 4, 6, 12) |
| Frame rate | 24 fps | film cadence; every period above is a whole number of frames |
| Motion blur | 8 sub-frames, 180° shutter (`--shutter 0.5`) | removes the stepped look of 24 fps without smearing |
| Antialiasing | 8 jittered sub-pixel samples (shared with the blur); `--ss` 1 | edges match 2× supersampling; 2–4× faster than rendering at 2× |
| Transparency | `--alpha`: ProRes 4444 `.mov`, `-qscale:v 11`, 8-bit alpha (`build-library` default) | sits over footage in Resolve, Premiere and Final Cut; PSNR 59 dB against q6 at 22% less size |
| Codec | H.264 High, `-preset slow -crf 16 -tune animation` | plays everywhere; flat colour costs very few bits |
| Colour | `scale=out_color_matrix=bt709:out_range=tv`, then `setparams` (primaries, transfer, matrix = bt709, range = tv), `yuv420p` | editors and players read the colours correctly; untagged files shift. Output flags alone leave primaries and transfer `unknown` on ffmpeg 7.1 (found by Scenario), so `--qa` reports `UNTAGGED COLOR` |
| Container | `-movflags +faststart`, no audio | starts streaming at once |

CRF 16 is a master for editing. The busiest example (`dot-wave`, a full-frame grid that changes
every frame) rendered in 3 min 40 s at 1920×1080 with 8 samples at 2× (before the jittered sampler)
and came to 8.4 MB. For the web,
re-encode it: CRF 23 came to 3.5 MB, CRF 26 to 2.5 MB, and VP9 CRF 34 to 2.6 MB. Sparse loops are
much smaller. The visible loss on flat graphics is 4:2:0 chroma on thin saturated lines, not
bitrate, so thicken those lines. Deliver ProRes 4444 or PNG frames when the editor needs full chroma.
Compare an encoded frame with a `--stills` PNG of the same `t` using ffmpeg's `psnr` filter.

## Reading `--qa`

```
loop.mp4: 1920x1080 24/1 fps, 288 frames, 12.00 s, yuv420p bt709 tv, 1.2 Mbps ·
seam step 0.26 vs 3.11 around it · 0 single-frame jump(s) inside -> ok
```

- `CHECK SEAM`: the last→first step is over 2× the steps near it.
- `CHECK JUMPS`: a frame differs from its neighbours more than 4× the local median. It is a glitch,
  or a designed snap (a pop, a burst, a cut).

Look at the frames before calling either a bug. A designed snap is fine; put it inside the loop,
not on the seam, when you can.

## Review checklist

- Stills inside one cycle (a 3 s cycle needs stills every 0.25–0.5 s, not every 1.5 s).
- Stills on both sides of the seam: `--at 11.9,11.95,0,0.05`.
- Each tone (`--tone dark|accent|light`) and each delivered aspect ratio.
- Thumbnail size: moiré, hairlines disappearing, the subject still reading.
- Play the MP4 on loop in a player for at least three cycles and watch the seam.

## Web delivery

- **Live canvas:** the template's `draw` runs as is in any page. Drive it from
  `requestAnimationFrame`, pause it with `IntersectionObserver`, and cap DPR at 1.5. Reduced motion
  shows `t = 0`.
- **Video:** `<video muted playsinline loop autoplay poster="…">` with a web encode (CRF 23–26, or
  VP9) of the master. Remove `autoplay` under reduced motion.
