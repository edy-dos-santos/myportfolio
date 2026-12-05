---
name: motion-loops
description: Make seamless looping motion graphics in code, such as backgrounds behind titles, filler for the dead seconds between AI video shots, bumpers, lower-third beds and shape animations, in brand colours and at any aspect ratio. Each loop is a Canvas 2D pure function of time whose periods all divide the loop length, so it closes with no seam and never warps or flickers. Includes a one-file template with easing, deterministic noise, palette tones and a motion-blurred, antialiased renderer. A Node script checks determinism and the loop seam, renders stills, and encodes a 12-second 24 fps H.264 BT.709 MP4, or ProRes 4444 with alpha, with QA. Builds a DaVinci Resolve / Premiere / Final Cut clip library from 80 reference loops (any tones and sizes, searchable metadata), and uses that library as reference when building videos. Also covers compositing a generated cut-out or alpha video subject over the loop. Use for "seamless loop", "looping background", "motion background", "shape animation", "loop for video", "animated backdrop" or "bumper".
---

# Seamless motion loops in code

A loop is `draw(ctx, w, h, t, P)`: it paints the frame at `t` seconds and depends on nothing else.
Every motion in it repeats on a period that divides the loop length (12 s), so the frame at 12 s is
the frame at 0 s and the clip loops with no seam. Nothing is generated. Changing one colour rebrands
the loop, and the same code renders at 16:9, 9:16 or 1:1.

**Says:** "designed motion". It gives a clean, controllable bed for titles and AI shots. Video
models can't give you that: a generated clip's last frame almost never meets its first, and fine lines
shimmer.
**Tier:** light to strong. A loop is a few dozen lines, one HTML file with no library. On the web it
runs as a live `<canvas>` (or ships as the MP4) at 0 fps under reduced motion. Rendering 12 s at
1920×1080 with 8 jittered blur samples takes about 30 s to 1.5 min per clip in headless Chromium.
A busy background's CRF 16 master is 8–14 MB; a transparent ProRes 4444 shape is 25–100 MB.

Method credit: the Scenario "Motion Loops" exploration (80 loops written by agents against one shared
spec, see scenario.com/explorations/motion-loops). Scenario's own skill is MIT-licensed in
github.com/scenario-labs/skills (`skills/scenario-motion-loops`). This skill restates the method; the
template, example loops and script here are original.

## Quick reference

```bash
cp scripts/loop.html my-loop.html          # helpers, palette, 5 example loops, renderer
# open it in a browser: live preview, ?loop=<id> ?tone=dark|accent|light ?t=3 (freeze) ?w=1080&h=1920
node scripts/render-loop.mjs my-loop.html --check                     # determinism + seam -> PASS
node scripts/render-loop.mjs my-loop.html --stills look --at 0,0.75,1.5,2.25,11.95
node scripts/render-loop.mjs my-loop.html --out loop.mp4              # 12 s, 1920x1080, 24 fps
node scripts/render-loop.mjs my-loop.html --loop bounce --width 1080 --height 1920 --out v.mp4
node scripts/render-loop.mjs --qa loop.mp4 composite.mp4              # any MP4: format + seam
node scripts/render-loop.mjs my-loop.html --check --all               # every loop in the file
```

Requirements:
- Node 18+, Playwright with a Chromium, and ffmpeg/ffprobe.
- The renderer refuses to encode a loop that doesn't print `PASS`. `--ignore-seam` is only for a
  cut designed to sit at the loop point.
- Existing files are never overwritten without `--force`.

## The 80 reference loops

`reference-loops/` holds all 80 loops from the Scenario exploration: 40 backgrounds and 40 shape
animations. Each comes in two forms, as a standalone HTML page and as the site's own `tile()` source
with its `lib.js`. They are reference material, with credit to Scenario. `scripts/tile-player.html`
plays the `tile()` source unchanged, with this skill's motion blur and render hooks:

```bash
node scripts/render-loop.mjs scripts/tile-player.html --root . --check --all        # 80/80 PASS
node scripts/render-loop.mjs scripts/tile-player.html --root . --loop bg.dot-tunnel --accent '#FF5A1F' --out dots.mp4
```

[references/scenario-80-loops.md](references/scenario-80-loops.md) catalogs them: what each shows, its
measured cycle, how much of it holds still, and the techniques it uses. Before writing a new loop,
find the nearest one there and read its source. Write your own rather than shipping theirs.

## Video-editor library

`scripts/build-library.mjs` turns the 80 reference loops into a clip library for an editor:
every loop × tone × size. It renders through `render-loop.mjs`, so every clip is seam-checked and
motion-blurred.

```bash
node scripts/build-library.mjs "D:/Video/Motion Loops Library"             # 80 × 3 tones × 16:9 + 9:16
node scripts/build-library.mjs out --sizes 16x9,9x16,1x1 --tones dark --jobs 4
node scripts/build-library.mjs out --only bg.moire,sh.bounce-drop          # a few loops
```

- **Backgrounds:** H.264 MP4 (BT.709).
- **Shape animations:** ProRes 4444 `.mov` with alpha, so they sit over footage (`--opaque-shapes`
  gives MP4 instead). The builder compares stills first and skips a shape's Light transparent version
  when it would match Accent exactly; that happened for 2 of 3 shapes in a sample.
- **Layout:** `<size>/<Backgrounds | Shapes (transparent)>/<page>/<code> <name> - <tone> - <size>`.
  Dragged into DaVinci Resolve's Media Pool, the folders become bins.
- **Extras:**
  - `library.csv`, a row per clip with description and keywords, which imports as Resolve clip
    metadata (Media Pool > Metadata > Import Metadata from CSV, matched by File Name)
  - `index.html`, a poster wall
  - `README.txt`
- **Resuming:** re-running skips existing clips, so an interrupted build resumes.
- **Cost:** about 30 s to 1.5 min per clip, with parallel jobs. The full library is about 450 clips
  and 12–15 GB, a few hours on a desktop. Build it on the machine that runs the editor, not
  somewhere that then has to transfer gigabytes.

## Using the library when building a video

When asked for a video, a bumper or a title card, pick motion from the library before writing new
motion:
1. Find candidates by what they show in `references/scenario-80-loops.md`, or by keyword in the
   library's `library.csv`: page, tone, size, alpha.
2. Use **backgrounds** full frame under titles or between shots, and **transparent shapes** over
   footage or a background. Match the size to the delivery (16:9 or 9:16). Clips are 12 s and loop
   seamlessly, so lay them end to end for longer beds.
3. Keep one accent colour per video. Choose the tone for contrast with the text on top: Dark
   under light type, Light under dark type.
4. If nothing fits, or the brand colour must change, write a new loop from the nearest reference
   (copy its `tile()` into a page, change `P` or `BRAND`). Run `--check`, then render it with the same
   settings so it matches the library.

## The six rules

| Rule | Why |
|---|---|
| Every period divides the loop: 1, 1.5, 2, 3, 4, 6 or 12 s. Use `M.phase(t, period, offset)` | the frame at 12 s equals the frame at 0 s |
| Scrolls move a **whole pattern repeat** per period (the full colour pattern, not one stripe) | a fractional repeat jumps at the seam |
| Variety only from `M.rand(i, salt)`: no `Math.random`, `Date`, `performance.now` or state between frames | motion blur and the checks render frames out of order |
| Sizes from `u = h / 100`, counts from `w` | holds at 16:9, 9:16, 1:1 and as a thumbnail |
| Colours only from `P` (`bg fg fg2 mid accent paper ink`), three tones per brand colour | rebrand with one value, and fix contrast by switching tone |
| Ease everything with anticipation, overshoot and holds; constant speed only for scrolls and streams | designed, not mechanical, motion |

## Workflow

1. **Brief:** what the loop sits behind (a title, a lower third, a gap between shots), the aspect
   ratios, the brand colour, and background (full bleed, never fully still) or shape (one subject
   at 30–45% of the height, room around it, may hold).
2. **Pick a pattern** from [references/loop-recipes.md](references/loop-recipes.md) and write one
   `loop(id, name, kind, draw)` in a copy of the template. Close the loop with the patterns in
   [references/loop-craft.md](references/loop-craft.md): whole-repeat scrolls, streams, warped time,
   periodic noise, windows and springs that end where they began.
3. **Check:** `--check` must say `PASS`. A `SEAM JUMP` means a period doesn't divide 12, a scroll is
   fractional, or a cycle ends somewhere other than where it began. `NOT DETERMINISTIC` means
   randomness or state.
4. **Review like footage:** take stills inside one cycle and on both sides of the loop point
   (`--at 11.9,11.95,0,0.05`), check each tone and aspect ratio, and look at the thumbnail size.
5. **Render** with `--out`. The script re-checks the encoded file (seam step against the steps
   around it, plus single-frame jumps). Settings and their reasons are in
   [references/render-and-qa.md](references/render-and-qa.md).
6. **Subject (optional):** a cut-out PNG drawn on the loop's clock (`--params "overlay=subject.png"`)
   keeps the motion blur and the composite still loops. An AI video shot of the subject goes on top
   with ffmpeg. See [references/subject-compositing.md](references/subject-compositing.md).
7. **Hand over** the HTML (still editable), the MP4, the stills and any composite.

## Common mistakes

- Crossfading the ends to hide a seam. Fix the period instead.
- Scrolling one stripe per period when every fourth stripe is coloured. The pattern repeats every
  four stripes, so move four.
- A streaming field (rows toward the camera) with per-row randomness. Only (rows moved per loop)
  distinct rows exist, so seed rows with `mod(row, rowsPerLoop)` and fade out before that depth.
- A symmetric shape turned by a fraction that isn't a multiple of its symmetry. A hexagon closes
  after any multiple of 1/6 turn, and each follow-through ring must also land on one.
- A spring or shake still moving at the cycle end. It must reach exactly 0. Put the loop point inside
  a hold (offset the phase).
- A wireframe mesh reads as clutter. Hidden-line ridgelines (fill under each row, draw far to near)
  read as terrain.
- Dividing by depth twice: project once with `M.proj`.
- Strobing on fast moves: 8 blur samples aren't enough for a whole-frame push. Raise `--samples`.
- `ctx.filter` blur: it's slow and differs between browsers. Use radial gradients for glows.
- Thin saturated lines smear under 4:2:0 chroma. Thicken them rather than raising the bitrate.
- Canvas text drawn before the web font loads. Await `document.fonts.load(...)` first.
- An overlay image opened from `file://` taints the canvas when pixels are read back. The script
  serves the folder over local HTTP.
- VP9 alpha lost in compositing: put `-c:v libvpx-vp9` **before** `-i shot.webm`.
- Using a video model to make the loop itself. Keep the loop in code, and use generation only for
  the subject.

## Accessibility and web use

Live on a page, the canvas is decorative (`aria-hidden`, or `role="img"` with a label when it
carries meaning). Pause it off-screen with `IntersectionObserver`. Under `prefers-reduced-motion`,
show the frame at `t = 0`; the template's preview already does this. Shipped as video, use
`muted playsinline loop` with a poster, and don't autoplay under reduced motion. The
`visual-technique-atlas` shared patterns apply.
