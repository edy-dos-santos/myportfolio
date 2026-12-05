# 41 · Cursor, physics and direct interaction

**Says:** the visitor handles the thing and it responds with weight. "Look" becomes "grab".
**Tier:** strong · ~250 KB with matter.js; ≈1.72 MB with Rapier (compat build 1.50 MB brotli with the
WASM in base64) · works on interaction.

## How it works
The cursor position, smoothed (lerp), is sent as a uniform to a shader, or physical bodies (Rapier or
matter.js) are synced with the scene.

## Recipe: weighted toys (Rapier 3D)
1. Up to 370 toy pieces (studded blocks, balls, cylinders, rings, arches) as rigid bodies, drawn in 7
   **instanced meshes**.
2. **Fixed 60 Hz step decoupled from the frame**, with interpolation for rendering.
3. Grab and throw any piece with cursor or finger via a **damped spring**.
4. The word "AÇÃO" (with tilde and cedilla) collapses and rebuilds by **switching bodies between
   dynamic and kinematic**.

```js
let acc = 0, last = performance.now(); const dt = 1/60;
function frame(t){ acc += Math.min(0.1, (t - last)/1000); last = t;
  while (acc >= dt) { world.step(); acc -= dt; }
  const alpha = acc/dt; bodies.forEach(b => b.lerpTransform(alpha)); /* your mix(prev, curr, alpha) per body */ render(); }
// spring grab: clamp stiffness to the step, or light pieces explode when dt grows
const kMax = mass * (0.9/dt) ** 2; const k = Math.min(kWanted, kMax);
```

## Recipe: headline that falls (matter.js 2D)
Each word of a headline is a rigid body tied to a **real `<span>`**. It falls, stacks, can be grabbed
and thrown, and recomposes. A second physics world turns a quantity defined by scroll into fruit
filling a basket.

## Pitfalls
- Without a touch equivalent, half the audience never sees the effect. On mobile, swap cursor for
  touch, tilt or scroll.
- Physics gates before content block people who only want to read.
- With `touch-action: pan-y`, a touch `pointerdown` doesn't hold the scroll. Decide in a non-passive
  `touchstart` and call `preventDefault()` only when the raycast hits a piece. Elsewhere the page
  scrolls.
- **A fixed-stiffness grab spring explodes light pieces when the step falls to 15 Hz.** Limit `k` to
  `m·(0.9/dt)²`.
- A tower that, by center-of-mass math, would tip at 19° falls at ~10° in simulation because joints
  give. Measure the real angle before writing the caption.
- Stations side by side in the same world: a tower that falls sideways carries pieces into the next
  station. Tilt toward the back and space the stations out.
- A `ShadowMaterial` floor is transparent and drawn after opaques, so fixed geometry below y=0 shows
  through it.
- `mergeGeometries` refuses to mix indexed (`CylinderGeometry`) and non-indexed (`RoundedBoxGeometry`)
  geometry. Call `toNonIndexed()` first.
- `PCFSoftShadowMap` was removed in r186. Use `PCFShadowMap` with `shadow.radius`.

## Budget (measured)
Rapier: physics 0.2–0.5 ms with 200 bodies and 1.9 ms with 370 (210 awake). 60 fps at 1440 and 390,
DPR 1.5.

## Accessibility
Never put content only behind physical interaction, and offer a keyboard shortcut.

## References
Bruno Simon (a drivable car portfolio, Rapier WASM, every scenery object is a physics body) · "Don't
Board Me" (bounce a ball to enter: physics as an attention filter) · Codrops "Cursor Shader Trail",
"Pointer Square Lens Distortion with RGB Shift", "Balloon Button" · matter.js.
