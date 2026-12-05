# A subject over the loop (mascot, product, character)

Code draws the loop; an image or video model makes the one thing code can't draw, the user's
subject. Any generator that can return a transparent cut-out works. The Scenario exploration used
the Scenario MCP for this, and the `generative-print-art` skill covers art-directing an image
generator (family 58).

## 1 · A still cut-out on the loop's clock (stays seamless)

1. Get a **cut-out PNG with alpha**:
   - Generate it directly with a transparent background, or use background removal.
   - Upload the user's own art as a reference instead of describing it.
   - The prompt should say: full body, three-quarter view, light floating pose, clean edges, no
     shadow, no text.
2. Check it at 100% over the loop's background in each tone. Halos at the outline show on dark
   tones, so regenerate rather than hide them.
3. Put it next to the loop HTML and render with it:

   ```bash
   node scripts/render-loop.mjs loop.html --params "overlay=subject.png" --stills look --at 0,0.75,1.5,2.25
   node scripts/render-loop.mjs loop.html --params "overlay=subject.png" --out comp.mp4
   ```

   `drawOverlay()` floats it on a 3 s bob and a 6 s sway with a contact shadow. Every period divides
   12, and it shares the motion blur, so the composite is still a seamless loop.

## 2 · A moving shot laid over the loop (one-shot, not seamless)

1. Generate an image-to-video shot from the cut-out. Prompt: "the mascot waves and turns its head,
   plain flat background, locked-off camera, no cuts".
2. Remove the background from the clip and keep alpha: WebM VP9 with alpha, or ProRes 4444.
3. Render the loop without the overlay, then composite:

   ```bash
   ffmpeg -i loop.mp4 -c:v libvpx-vp9 -i shot.webm \
     -filter_complex "[1:v]fps=24,format=yuva420p[s];[0:v][s]overlay=(W-w)/2:(H-h)/2:format=auto:shortest=1,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" \
     -c:v libx264 -crf 16 -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
     -color_range tv -movflags +faststart -an composite.mp4
   ```

Pitfalls:
- **`-c:v libvpx-vp9` must come before `-i shot.webm`.** ffmpeg's built-in VP9 decoder drops alpha,
  and the shot lands in a solid box. This was verified while writing the skill. ffprobe shows such
  a file as `yuv420p` with `alpha_mode=1`; it still has alpha. ProRes 4444 needs no flag.
- The result lasts as long as the shot and is not a loop, unless the shot itself loops. If a model
  offers a loop option, still run `render-loop.mjs --qa composite.mp4`.
- Match the shot to 24 fps (`fps=24` in the filter), and keep the subject in the space the loop
  leaves for it.

## Working with a generation service

- Choose the model through the service's own recommendation or search, read its input schema, and
  **price the run (a dry run if offered) before running**. Don't quote model ids or prices from
  memory.
- Upload local files first. A local path in a run request doesn't reach the service.
- If the account has several teams or projects, ask which one to use.
- Check the model's licence for commercial use (see `visual-technique-atlas` →
  `libraries-and-licenses.md`).
