# 18 · Mesh that deforms under the cursor

**Says:** the surface yields where the visitor touches: fabric, liquid, dough. It gives physical
weight to something that is only a screen.
**Tier:** spectacular · ~217 KB (page 24 KB + three.js WebGL) · WebGL. The cost is proportional to
subdivision.

## How it works
Displace vertices in the vertex shader by distance to the touched point (a raycast on the plane),
with decay and a wave that propagates over time. Recompute the normal so lighting follows. The robust
version is a **height simulation in a ping-pong texture**: the wave equation with the finger imposing
a maximum height.

## Recipe (silk, gel and dough demo)
1. Plane with 128–256 subdivisions (49k vertices, 26k on mobile) inside a wooden embroidery hoop.
2. Raycaster → UV point → uniform. Keep recent touches in a uniform array for simultaneous waves.
3. Height simulation: 256² texture in ping-pong, 2 steps per frame. **Three numbers** (wave speed, loss
   per step, return to rest) separate stretched silk, gel and dough.
4. Under the finger, impose a Gaussian maximum height: `h = min(h, mark)`.
5. A second shader generates a 1024² normal map with the satin weave. `MeshPhysicalMaterial` uses
   `displacementMap`, `normalMap` and `sheen`.
6. The shadow sinks too, via `customDepthMaterial` with the same `displacementMap`.

## Pitfalls
- Without recomputing normals, the deformation doesn't appear in the lighting.
- **Finger as force** (adding velocity) leaves a weak, unstable mark. **Imposing a maximum height**
  makes the fabric follow exactly, and the wave is born on release.
- A weave of 340 threads in the normal map turns to moiré at a distance. Use 150 threads with
  amplitude 0.09.
- Without `customDepthMaterial` using the same `displacementMap`, the shadow stays flat and the mark
  looks painted.
- Ping-pong swaps the texture every step. Re-point `displacementMap` (and the depth material's) at the
  current texture before every render.
- `PCFSoftShadowMap` was removed in r186. Use `PCFShadowMap` with `shadow.radius`.
- A scene that sits still after the initial gesture leaves screenshots empty. Have an invisible finger
  repeat the gesture on three paths until the person touches.
- Use `touch-action: none` only on the stage.
- "Logo that pulls" text on award sites is often video, not a mesh. Check the code before citing it.

## Budget (measured)
60 fps with vsync at 1440 (density 1.6) and 390 (1.5). Uncapped: 420–450 fps at 1440 and ~600 at 390,
with 2 simulation steps, a 1024² normal map and a 1024² shadow per frame.

## Accessibility
Still under reduced motion, which runs 160–220 steps off screen and shows only the settled state.
Touch is never required to read.

## References
three.js "Sculpt" (inflate, flatten, smooth, pinch under the cursor with adaptive subdivision) ·
dasprinzip Tinker Day #39 "Unstable Solid" (a matcap icosahedron whose vertices shift on hover) ·
Codrops "Relightning Images".
