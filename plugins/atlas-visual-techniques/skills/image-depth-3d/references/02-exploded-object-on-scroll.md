# 02 · 3D object that comes apart on scroll

**Says:** shows what's inside, or what the thing is made of. Scroll becomes the gesture of opening.
**Tier:** spectacular · ~220–320 KB · WebGL. The deformation is all on the GPU, so the cost is the
model's.

## How it works
Per-triangle attributes (group, center, random) on a **non-indexed** geometry, plus a vertex-shader
deformation driven by one `uProgress` uniform tied to scroll. The alternative is real parts built in
code and moved as an exploded view with labels, a section cut and reassembly.

## Stack
three.js r186 with `onBeforeCompile` on `MeshStandardMaterial`, which keeps three's lights and
shadows. For recorded deformation (cloth, paper), use a vertex animation texture (VAT) exported from
Houdini (SideFX Labs ROP VAT 3.0) or Blender.

## Recipe: peel or open
1. Call `geometry.toNonIndexed()`. For each triangle, write `aCenter`, `aGroup` (segment, slice or
   part) and `aRand`.
2. In the vertex shader, rotate each group about a hinge (Rodrigues rotation), with an angle growing
   with height.
3. Stagger **only per group, never per triangle**. Once open, shrink each triangle toward its own
   center and let it fall.
4. Paint the back face (`!gl_FrontFacing`) another color so the thickness reads.
5. Tie the uniform to section progress with exponential damping. Everything stays reversible.

## Recipe: exploded technical view
- Model parts in code (lathe profiles, extrusions, teeth, knurls and threads by displacement), and use
  an orthographic "technical drawing" camera.
- Label with HTML callouts. Break ties between anchors at the same height by horizontal position so
  leader lines don't cross. On mobile, split the labels into two columns if they don't fit in one.
- Section cut: use a clipping plane plus **stencil caps, one cap per cut part**. Interleave
  `renderOrder` and call `clearStencil` after each cap, so each part keeps its own hatch direction.
- Cut only the shells (body, cup, lid, outer burr, wheel) and keep the core whole, or the interesting
  parts disappear into hatching.
- Ghost part as hidden-line drawing: the mesh writes depth with `colorWrite:false`, and an inverted
  shell draws the outline.
- SVG fallback generated from the same part list.

## Pitfalls
- Delay or angle per triangle opens cracks, and the piece turns to dust.
- A hinge at the top throws the pieces out of frame, so pull the camera back during the opening.
- Framing by the exact bounding box of a rotating part makes the object pulse in size. Frame by the
  cylinder the part sweeps as it rotates.
- On mobile, a card that leaves fast plus a card entering from the bottom leaves about 270 px of
  object-only scroll. Show the incoming card when its top passes H−150, and pin a chapter label to
  cover the rest.

## Budget (measured)
Coffee-grinder exploded view: ≈220 KB (HTML 24 KB gzip + three.js 194 KB + RoomEnvironment), no
images. 20 parts and 359k triangles ready in about 1.1 s. 60 fps in every chapter, including with the
cut open, at 1440×900 and 390×844 (DPR 1.5).

## Accessibility and fallback
With reduced motion, show still states per chapter (closed, open). Without WebGL, show an SVG drawing
generated from the parts list.

## References
Codrops "Elastic Vertex Destruction with TSL" · Codrops "Paper Crumple (VAT)" (Houdini Vellum, 3,500
points × 50 frames, with live cannon-es physics on top) · Codrops "Pixel-Voxel-Drop" · Merci Michel
"The Tie-break" (the product enters in pieces inside a game after a conscious click) · Realworth's
$100 bill anatomy (opens by swapping material and lighting to UV light, not by separating parts).
