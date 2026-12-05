# 52 · Color vectorization

**Says:** a flat illustration made from the photo, usable at any size.
**Tier:** strong · ~154–280 KB (HTML 26 KB, WebP 81 KB, ImageTracer 46 KB) · tracing runs in a Worker,
0.27–0.34 s per photo at 10 colors.

## How it works
Photo → flat color areas in SVG. First **quantize by k-means (≈10–11 colors) with a fixed seed and apply
a mode filter** so regions don't fragment, then trace.

## Offline (CLI)
1. Downscale, median filter, k-means to 11 colors. Without this step vtracer's own hierarchical
   clustering merges shadows into the background on low-key photos.
2. Mode filter (`PIL.ImageFilter.ModeFilter`, 1–5 passes) to smooth region edges.
3. `vtracer --input q.png --output out.svg --colormode color --hierarchical stacked --mode spline`.
   Use the cargo binary: the Python module 0.6.15 segfaulted on Python 3.14.
Result: 0.7–4.3 s, SVG 108–237 KB raw and 37–77 KB gzip.

## Live in the browser (ImageTracer 1.2.6, public domain, in a Worker)
- A divider separates photo (pixels) from drawing (curves). Zoom to 24× and the photo falls apart into
  squares while the vector edge stays clean.
- Colors (2–20) and edge smoothness are adjustable. Each color is a separate plate the visitor can
  remove with a tap, and the SVG is downloadable.

```js
// worker.js
importScripts('https://cdn.jsdelivr.net/npm/imagetracerjs@1.2.6/imagetracer_v1.2.6.js');
onmessage = ({ data: { imgd, n } }) => postMessage(ImageTracer.imagedataToSVG(imgd,
  { numberofcolors: n, colorsampling: 2, ltres: 0.5, qtres: 1, pathomit: 8, strokewidth: 0.6, linefilter: true }));
```

## Pitfalls
- Tracing without quantizing and mode-filtering first fragments dark areas into dozens of islands.
- In ImageTracer a high `ltres` turns everything into straight lines. For curves use a low `ltres`
  (0.15–1.35) and a moderate `qtres` (0.4–3).
- Sequential layers leave hairline gaps between neighboring colors. Add a 0.6 stroke in each path's
  own color plus a background rectangle in the color closest to the mean.
- Zooming the SVG with a CSS `transform` can rasterize and blur. Change the `viewBox` instead, and
  redraw the photo in a canvas with `imageSmoothingEnabled = false` to show the real pixels.
- Tracing at 420 px made faces look camouflaged when zoomed. At 640 px a face holds up to 7×.
- Using `OffscreenCanvas` as a boolean (`new OffscreenCanvas ? …`) throws, so test with `typeof`.

## Accessibility
Static SVG that scales without loss.
