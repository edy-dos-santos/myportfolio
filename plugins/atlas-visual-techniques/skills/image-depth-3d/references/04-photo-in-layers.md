# 04 · Photo split into layers (CSS 3D parallax)

**Says:** the image stops being a surface and becomes a built set. Each plane moves at its own speed,
and text can live between planes: "this place has depth".
**Tier:** light · ~667–750 KB · only `transform` animates · no WebGL.

## How it works
Photo with clearly separated planes → the same photo *without* the foreground objects (a "clean
plate") → depth for both → the foreground comes from the photo and the background from the plate,
sliced by distance bands → WebP layers with alpha → CSS 3D with one distance variable per layer.

## Stack
- An image generator in edit mode for the clean plate (same framing and light), or a photographer's
  plate shot.
- **Depth Anything V2 Small** (Apache-2.0) at 16 bits. It also runs in the browser via
  transformers.js ONNX (`onnx-community/depth-anything-v2-small`), as the Layerize product does.
- OpenCV for slicing and inpainting.
- Page: six `<img>` elements and about 40 lines of JS.

## Recipe
1. Ask for a photo with named planes, clean contours and sharpness on every plane. Foreground blur
   ruins the cut.
2. Get the same photo without the front objects (edit mode) and check that framing and light held.
3. Run Depth Anything V2 Small on both images at 16 bits.
4. Cut the front from the photo by depth band with a soft edge. Take the background (sky, hills,
   forest, ground) from the plate. Inpaint what each layer hides.
5. Stack the layers in an element with `transform-style: preserve-3d`, each with `--z`. Offset and
   scale proportional to **z²**, and fan open with `translateZ((z − 0.45) × 760px)`.
6. Put the **text as a real element between two `<img>`**. It sits behind what's in front with no
   mask at all.

```css
.stack { transform-style: preserve-3d; perspective: 1200px; }
.layer { transform:
  translate3d(calc(var(--mx) * var(--z) * var(--z) * 40px),
              calc(var(--my) * var(--z) * var(--z) * 24px),
              calc((var(--z) - .45) * var(--open) * 760px)); }
```

## Pitfalls
- `mix-blend-mode` and `filter` inside the stack flatten the 3D. Add a filter only through a class,
  and only when a layer has focus.
- In backlight, sky and hills have the same depth. Separate the sky by brightness or tone, tied to
  the top of the image.
- Inpainting is blurry and shows when the stack is open. For client work, get a second clean plate
  for the back layer.
- Per-layer blur is the expensive item, so turn it off on mobile.
- Qwen-Image-Layered (Apache-2.0) would decompose directly, but needs about 54 GB of weights. SAM 3
  is gated. RMBG is non-commercial.
- If the Python environment can't `import torch`, that doesn't mean the model is missing. Find the
  interpreter that has torch before concluding it isn't installed.

## Budget (measured)
Six WebP layers with alpha at 1600×947 total 667 KB. 55 fps on mobile (measured on desktop).

## Accessibility and fallback
The stage is `aria-hidden` and the text is in cards. Without JS, the layers stay aligned and the page
is simply the photo. With reduced motion, show one still pose per chapter.

## Don't use when
The photo has no distinct planes (studio portrait, object on a plain background), or it must be read
as a document. Separating and moving planes alters the image.

## References
Alibaba Qwen-Image-Layered (photo → variable RGBA layers) · Layerize (photo → layered PSD in the
browser, with no server) · Immersity AI (formerly LeiaPix) · iOS 26 Spatial Scenes (subject and
background split, with parallax on tilt, on device).
