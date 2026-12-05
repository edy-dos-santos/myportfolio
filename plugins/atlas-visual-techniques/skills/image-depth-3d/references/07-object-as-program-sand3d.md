# 07 · 3D object written as a program (sand3d)

**Says:** the object is neither photo nor sculpture. It is a program stating the parts, the measures
and how each part moves. Change a number and the whole object adjusts, and the page moves the object
by the joints shipped inside the file.
**Tier:** strong · 40–257 KB per GLB (17–74 KB gzip) plus three.js · 60 fps while scrolling, nothing
drawn when idle.

## How it works
A language model writes the object in **sand3d** (one function per part, measures as named arguments,
joints declared in the top function). Python with `bpy` builds and exports a GLB with the joints in
the node extras. The page loads the GLB in three.js and moves each part by its joint node.

## Stack
sand3d 1.6.3 (Apache-2.0, build time only) · `bpy` 5.2 (GPL, Blender as a module, 734 MB, build time
only) · three.js r186 (MIT), GLTFLoader, RoomEnvironment. The whole sand3d API (`docs/api.md`) fits
in about 3,600 tokens, so put it plus the eight assembly rules (`docs/guidelines.md`) in context.

## Recipe
1. Load `docs/api.md` and `docs/guidelines.md` into the model's context.
2. Ask for the object by what it is and what moves. The top function only calls the parts, positions
   them and declares the joints. Write one function per part, name each measure once and derive the
   rest.
3. Build in a fresh process: `python build.py <object> [arg=value]`. Building takes 0.03–0.12 s and
   export 0.05–0.4 s, plus 0.3–1.6 s to load Blender.
4. **Look before moving on:** open the GLB with joints at several positions and screenshot it. Fix the
   *program*, not the mesh.
5. On the page, each joint is an empty node with
   `userData.s3d_joint = {name, type, axis, lower, upper}`. Rotate the node about `axis` (revolute or
   continuous) or slide it along `axis` (prismatic).
6. Variants by argument (`table(chairs=8)`) come from the same program: build one GLB per value and
   swap it on the page. Joint controls take their label, type and limits from the extras.

```js
const j = node.userData.s3d_joint;               // {type, axis:[x,y,z], lower, upper}
const axis = new THREE.Vector3(...j.axis);       // already Y-up, in the node's LOCAL frame
if (j.type === 'prismatic') {
  const s = node.parent.getWorldScale(new THREE.Vector3()).x; // root is 0.001 (mm)
  node.position.copy(rest.pos).addScaledVector(axis, value / s);
} else {
  node.quaternion.copy(rest.quat).multiply(new THREE.Quaternion().setFromAxisAngle(axis, value));
}
```

## Pitfalls
- The GLB root has scale 0.001 (the program is in mm), and joint limits are in metres. For prismatic
  joints, divide by the parent's world scale, or the part moves a thousandth and the joint seems
  broken.
- The joint axis in the extras is already Y-up **in the node's frame**. Apply it as a local rotation
  (node quaternion × turn), not in world space. A drawer opening along −Y in the program appears as
  +Z in the file.
- Derive radii and table size from the number of chairs (sand3d rule 3). A fixed radius makes ten
  chairs collide.
- `face()` of a group doesn't exist as it does on a solid. To stack groups, pass a derived height or
  use the bbox. A `ring` without `on=` belongs to no part, and the joint refuses it.
- A figure made of a cone and a head reads as a chess pawn under smooth shading. Use flat faces on the
  page (`toNonIndexed` + `computeVertexNormals`), and cut two legs at the base with `s3d.cut`.
- Measure on-screen size in screenshot pixels, not by projecting the nominal height (76 px computed
  versus 44 px drawn).
- Glass with `KHR_materials_transmission` costs an extra pass. On mobile, use plain transparency.
- Eight stages with eight WebGL contexts exceed the browser limit. Use one shared context and
  `drawImage` into 2D canvases only on change.
- A coplanar top causes z-fighting, so offset the clipping plane 0.3 mm.
- Any opacity ramp to make an object appear shows one frame of the block through the tabletop. Raise
  it through a **clipping plane, opaque from the first frame to the last**. Don't tie the rise to
  scroll: a scrubbed window leaves a stop point with half a table. Crossing a threshold triggers a
  0.3 s rise on the clock instead.
- If the scene is pinned to scroll from the top, the model sits unchanged for 1.5 screens. Only the
  opening card stays still, and from there scroll maps to the rest. Verify with screenshot diffs every
  0.01 of progress.

## Budget (measured)
The full demo (eight GLB plus three.js) is 1.84 MB. 60 fps scrolling at 1440 (DPR capped 1.5) and 59
fps on mobile, 0 draws idle. Outside scroll, only the lighthouse lamp draws, and only while visible.

## Accessibility and fallback
The program is selectable text beside the model, and each function name highlights the part it
builds. Joint controls are labelled range inputs. With reduced motion, show the object assembled and
still. Without WebGL2, show fallback images (11–32 KB each), downloaded only in that case.

## Don't use when
The form is organic or photographic (face, fruit, crumpled fabric, rock): use family 01. Also avoid it
when the object must look like a textured product photo, because the material is flat-color PBR.

## References
Sandflow sand3d gallery (each object is a few dozen lines, e.g. a washing machine in 54 lines and
1,038 tokens, with meshes embedded as 16-bit quantized data and a slider per joint) · Articraft-10K ·
MCP for Blender (a socket into a live Blender. The result is scene state, not a re-buildable program,
and costs about 4× the tokens).
