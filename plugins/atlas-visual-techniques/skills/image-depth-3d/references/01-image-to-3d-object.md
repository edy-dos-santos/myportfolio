# 01 · Image that becomes a 3D object

**Says:** the product stops being a photo and becomes an object seen from every side: "this exists
and has a body".
**Tier:** strong · ~0.7–1.0 MB · draws only during drag, inertia and transitions · WebGL.

## How it works
Isolated image → alpha cutout → single-image reconstruction model → cleanup and compression →
three.js with the camera matched to the photo, so the photo dissolves into the canvas at the
identical framing.

## Stack
- Image: any generator or a real photo of the *whole* object on a plain background, with no cast
  shadow, three-quarter view slightly from above.
- Cutout: Apple Vision on macOS (`VNGenerateForegroundInstanceMaskRequest`), or another
  commercial-safe segmenter. RMBG is non-commercial.
- Reconstruction: **TripoSR** (MIT, `--res 256`, 3.4 s on Apple MPS, 4.1 GB peak) exporting GLB with
  vertex colors. TripoSG (MIT) works on MPS once the CUDA-only `diso` and `device='cuda'` are
  replaced. It has no color, so project the photo onto the mesh. PartCrafter (MIT) outputs separate
  parts.
- Compression: `npx gltfpack -si 0.32 -cc`, loaded with `MeshoptDecoder`.
- Page: three.js r186, GLTFLoader, RoomEnvironment.

## Recipe
1. Generate or shoot the object whole, on a flat background, with no shadow.
2. Cut it out to a PNG with alpha.
3. Run TripoSR and export GLB with vertex colors.
4. Keep the largest connected component, reorient the long axis, normalize scale, and save the
   axis and scale to a JSON file.
5. Run `gltfpack -si 0.32 -cc` and load with `MeshoptDecoder`.
6. Convert vertex color from sRGB to linear on load.
7. Compute the FOV so the model fills exactly the photo's square, then crossfade the `<img>` into the
   canvas.
8. Drag rotates with inertia: horizontal is free, vertical is capped at 60°. Arrow keys also rotate.
   A "photo / object" toggle returns to the photo pose and lays the image back on top.

## Pitfalls
- Vertex color without the sRGB-to-linear conversion makes the object look almost white.
- ACES tone mapping darkens and desaturates vertex color, so the photo-to-object handoff looks like a
  different fruit. Use `NeutralToneMapping`, environment intensity 0.9 and a frontal fill light.
- The **back is invented** by the model and is poorer and blotchy. Don't park the camera there. Say
  so on screen once rotation passes about 125°: "this side was reconstructed".
- Text and logos on the surface smear. Thin or transparent objects fail.
- Return to the photo pose by the shortest path: rotate to the *nearest* multiple of 360°, or the
  object spins all the way back.
- Contact shadow: if the depth camera's far plane is too deep, the whole silhouette becomes the shadow
  far from the floor. Limit far to about 1.25× the radius, and hide the shadow plane while rendering
  its own depth pass.
- `touch-action: none` on a stage covering 64% of the screen traps mobile scroll. Use `pan-y`, so
  vertical drag scrolls the page and horizontal drag rotates.
- Import three addons by full CDN URL and keep only `three` in the import map.

## Budget (measured)
About 690 KB transferred: three.js 195 KB, addons ~30 KB, model 344 KB at 50k faces with meshopt,
photo 110 KB, HTML 7 KB. 60 fps dragging at 1440×900 and during the transition at 390×844 DPR 2
(Apple M4). Zero frames when idle.

## Accessibility and fallback
The canvas is `aria-hidden`, and the real text stays in the DOM. Without WebGL, the photo remains.
With reduced motion, show still poses per chapter.

## Don't use when
The product has no interesting volume, or the page must open light on a poor network.

## References
basement.studio (an office rebuilt in 3D with per-object baked lightmaps in KTX2) · Cartier "Le Chœur
des Pierres" (gouache-finished gems) · Locomotive "L.I.S.A." (one GLB with an EXR environment and
recorded audio clips) · Codrops "Scanning effect with depth map" · A24 filmography discs by Ravi
Klaassens (the image becomes the label of a usable object, not a reconstructed one).
