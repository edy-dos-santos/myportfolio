# 26 · Cursor trail via memory texture (feedback buffer)

**Says:** the cursor stops moving an object and starts painting. A small texture remembers, cell by
cell, where the cursor passed and how fast, and a shader reads that map to decide the stroke's shape,
from a round smudge to a word or a straight scratch. Changing the mark's shape means changing a
ten-line function; the rest of the system stays the same.
**Tier:** spectacular · ~400 KB · WebGL2 · cheaper than any full fluid simulation.

## How it works
A small `DataTexture` holds the trail state. Each frame it decays uniformly and receives a new deposit
in the cells near the cursor. A second material reads the texture like any map: UV warp, mask, or
color by velocity.

## Recipe
```js
const G = 200, data = new Float32Array(4*G*G);
const tex = new THREE.DataTexture(data, G, G, THREE.RGBAFormat, THREE.FloatType);
tex.magFilter = tex.minFilter = THREE.NearestFilter;      // keep the grid, no interpolation

function brush(dist, r){ return Math.max(0, 1 - dist/r); } // the ONLY place the stroke shape lives

function update(dt, cx, cy, vx, vy){
  const k = decay ** (dt*60);                              // frame-rate independent
  for (let i = 0; i < data.length; i++) data[i] *= k;
  const r = radiusPx / Math.max(innerWidth, innerHeight) * G;   // largest side, works in portrait
  const y0 = Math.max(0, Math.floor(cy-r)), y1 = Math.min(G-1, Math.ceil(cy+r));
  const x0 = Math.max(0, Math.floor(cx-r)), x1 = Math.min(G-1, Math.ceil(cx+r));
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {        // only cells inside the brush
    const f = brush(Math.hypot(x-cx, y-cy), r); if (!f) continue;
    const i = 4*(y*G + x);
    data[i] -= vx*f; data[i+1] -= vy*f;                    // negated direction in R,G
    data[i+2] = Math.min(1, data[i+2] + Math.hypot(vx,vy)*f); // clamp or it blows to white
  }
  tex.needsUpdate = true;
}
```
Three readers of the same memory in the demo: **flat-nib calligraphy** (width by angle against the
stroke direction), a **window onto a photo**, and **engraving hatching**. The loop stops when the ink
dries.

## Pitfalls
- Without `Math.min` on the accumulation, resting on one cell saturates to white.
- Decay by a fixed multiply (not `** (dt*60)`) fades faster on 120 Hz than on 60 Hz.
- Handle `pointerleave` separately, or leaving one side of the canvas and entering the other reads as a
  huge velocity jump.
- A brush radius based on screen width vanishes in mobile portrait, so use the largest side.
- The draw loop runs only while there is fresh ink. When still, the page doesn't draw.

## Accessibility
Decorative. Under reduced motion, draw no trail and leave only the system cursor.

## Don't use when
The effect needs real fluid (advection, pressure). That is family 15.

## References
Bautista Berto, "Beyond the Circle: Building a Custom-Shaped Cursor Trail" (Codrops): a 200×200
float `DataTexture` with negated direction in RG, velocity in B and `decay ** (delta*60)`, read as a
word mask.
