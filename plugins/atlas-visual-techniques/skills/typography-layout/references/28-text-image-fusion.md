# 28 · Text and image fusion

**Says:** the text lives inside the scene. It passes behind the trunk, is filled by the fruit's flesh,
and changes color with what's beneath. The word stops being a caption and becomes part of the image.
**Tier:** strong · ~190 KB for three images plus CSS; video variants 1.4–2.6 MB · draws only on scroll
· no canvas. Firefox shows it still.

## How it works
Split the photo into layers (background, subject, foreground) and interleave the text between them.
Use the image as the text's fill (`background-clip: text`, `mask-image`), and `mix-blend-mode` so the
letter's color depends on what's below.

## Recipe: title enters the forest
1. Cut out the subject and foreground. Fill the background hole with push-pull, which survives about
   40 px of parallax.
2. Stack them: background → **title** → trunk → leaf, each layer at its own speed.
3. Give each section one `--p` driven by `@property` and `animation-timeline: view()`. Everything else
   is `calc()` on `--p`.
4. **Letter as window:** white text in `multiply` over a dark layer that grows by `scale`.
5. Use **`difference`** to switch letter color across a light and dark photo.

```css
@property --p { syntax: '<number>'; inherits: true; initial-value: 0; }
.scene { animation: p linear both; animation-timeline: view(); animation-range: cover 0% cover 100%; }
@keyframes p { to { --p: 1; } }
.title { transform: translateY(calc((1 - var(--p)) * 30vh)); }
.trunk { transform: translateY(calc((1 - var(--p)) * 8vh)); }   /* subject moves little, title a lot */
```

## Recipe: video in the letter (four ways, no WebGL)
- **Window:** `mix-blend-mode: multiply` over video.
- **Clip:** video clipped by a text `clipPath` over a photo that fades (`filter: grayscale()`).
- **Frame sheet:** 36 frames in `background-clip: text`, advanced by scroll. `background-clip: text`
  doesn't accept video.
- **Double exposure:** `screen`.

## Pitfalls
- `difference` over mid-brown makes the letter gray-blue.
- Push-pull survives about 40 px of parallax, so the subject moves little and the title a lot.
- Hand-cut edges work for one photo. Another photo needs another edge.
- `mix-blend-mode: saturation` with a gray layer desaturates the photo in Chromium but erases the
  clipped video's color in WebKit. `filter: grayscale()` on the photo itself works in both.
- `screen` over a light photo makes the letter vanish. Darken the photo to 50% or less, and repeat the
  word as a 1 px outline.
- `getComputedTextLength()` doesn't measure text inside a `clipPath`. Measure each prefix in a canvas
  with the same font after `document.fonts.load`.
- `clipPathUnits="userSpaceOnUse"` on an HTML element originates at the element's own corner, so the
  video must cover the stage to match the outline.
- Choose the frame sheet by **CSS media query**, not JS. A JS swap downloaded both versions on mobile.
- A paused video with `preload=auto` holds the connection and tests never reach `networkidle`. Under
  reduced motion, set no `src` and leave the poster.
- A long word sliding on mobile never shows whole, so stack syllables ("CABRU/CA").
- Decode one video at a time.

## Accessibility
Real text in the DOM, contrast checked per variant. Still layers under reduced motion.

## References
G. Colombel (poster type over 3D, MSDF in scene) · Silvia Malavasi (wireframe skull crossing the
title, `background-clip: text`) · Codrops "Telescope Zoom Animation on Scroll" (mask opening inside a
word until it becomes the photo) · Obys Agency (depth from blend and clip-path only, no WebGL).
