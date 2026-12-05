---
name: image-depth-3d
description: Turn photos and images into volume on the web. Covers image-to-3D models (TripoSR, gltfpack, a camera matched to the photo), exploded or peeling 3D objects driven by scroll, Gaussian splatting (Spark), photos split into parallax depth layers with CSS 3D, depth-map displaced meshes where the camera walks into a photo, photo-to-navigable-world, and articulated 3D objects written as code (sand3d to GLB joints). Use for product pages, "walk into the photo" heroes, 2.5D parallax, depth maps, splats or exploded views.
---

# Image, volume and depth (Atlas group 1: families 01–07)

The shared idea is that a flat image becomes something with a body or a place you can enter. The
chain is almost always the same: **clean source image → cutout or depth → geometry → three.js with
the camera matched to the original photo → the photo dissolves into the 3D**. The first frame must
look *identical* to the photo, and the 3D is revealed afterwards.

| # | File | Use when the page must say |
|---|---|---|
| 01 | `references/01-image-to-3d-object.md` | "This product exists and has a body" |
| 02 | `references/02-exploded-object-on-scroll.md` | "Here's what's inside / what it's made of" |
| 03 | `references/03-gaussian-splatting.md` | "This was seen (captured), not drawn" |
| 04 | `references/04-photo-in-layers.md` | "This place has depth" (light, CSS 3D) |
| 05 | `references/05-depth-camera-light-fog.md` | "Come here": the camera walks in |
| 06 | `references/06-photo-to-navigable-world.md` | "Enter, look around" |
| 07 | `references/07-object-as-program-sand3d.md` | "This object has real measures and moving parts" |

## Decision notes

- **Cheapest depth illusion:** family 04 uses CSS 3D layers with no WebGL, about 750 KB. Use it before
  05 or 06.
- **Depth-map mesh (05/06):** walk at most about 80% of the distance to the nearest object, and much
  less sideways. Beyond that, the reconstruction smears into streaks.
- **Splats (03):** none of the 34 award-winning sites read used splatting. It is still a demo niche in
  2026, a single-photo splat only convinces within about ±10°, and files are multi-MB.
- **Organic versus mechanical:** use 01 for fruit, faces and rock. Use 07 for furniture, machines and
  anything with joints and measures.
- **Licenses matter most in this group.** Depth Anything V2 *Small* is Apache-2.0, while Base and
  Large are non-commercial. SHARP and Depth Pro are research only. Tencent models exclude the EU, UK
  and South Korea. See `visual-technique-atlas/references/libraries-and-licenses.md`.

Always apply `visual-technique-atlas/references/shared-patterns.md`: the photo stays as an `<img>`
underneath, the canvas is `aria-hidden`, and reduced motion shows one still pose per chapter.
