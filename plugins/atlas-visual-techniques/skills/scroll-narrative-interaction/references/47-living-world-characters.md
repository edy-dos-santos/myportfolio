# 47 · Living world and characters

**Says:** the dashboard becomes a small place where every thing has a home and every agent has a body.
You can see who's idle, who's walking and who's carrying weight, without reading a single number.
**Tier:** strong · ≈220–290 KB (HTML 17 KB gzip, six character PNGs 200 KB) · no library · draws
continuously while visible, and stops off screen, with the tab hidden or on pause.

## How it works
A grid with streets, buildings with their own silhouettes and a flag per project. Each character is a
**state machine** walking the grid. Animation is **procedural on one image per character**, and a DOM
panel reads the same states.

## Recipe (isometric village 12×12, canvas 2D)
1. Draw the map as text (street, square, grass, water) and place buildings with the door on a street.
2. Isometric 2:1 projection: `sx = (x − y) × L/2`, `sy = (x + y) × L/4 − z × h`. Paint ground and island
   once into a cached layer.
3. Put buildings, trees and characters in a list **sorted by x + y every frame** (a building enters by
   its front corner).
4. Use explicit states per character: idle, en route, picking up, carrying, delivering, working. Define
   what each does on arrival and after waiting. Route by **breadth-first search** over streets.
5. Animate on the image: breathing when idle, bounce and lean by step phase, **squash and forward lean
   proportional to load**, and a load that sways with delay.
6. Flags: draw the cloth with its icon once, then slice it into strips with a sine offset growing
   toward the tip.
7. A DOM panel bound to the same states, with selection both ways and a pause button. On mobile the
   camera follows the selected character.

```js
const iso = (x, y, z = 0) => [(x - y) * L/2 + ox, (x + y) * L/4 - z * H + oy];
const STATES = { idle:{next:'toPickup'}, toPickup:{arrive:'pickup'}, pickup:{wait:800, next:'carry'},
                 carry:{arrive:'deliver'}, deliver:{wait:600, next:'work'}, work:{wait:3000, next:'idle'} };
function draw(c, t){
  const load = c.load / c.maxLoad, ph = c.phase;
  const sy = 1 - 0.12*load + (c.state === 'idle' ? 0.015*Math.sin(t/600) : 0);       // squash / breathe
  const lean = 0.18*load + (c.moving ? 0.05*Math.sin(ph*2) : 0);
  ctx.save(); ctx.translate(...iso(c.x, c.y)); ctx.rotate(lean); ctx.scale(1, sy);
  ctx.drawImage(c.img, -w/2, -h - Math.abs(Math.sin(ph))*3, w, h);
  drawLoadOnHead(c, Math.sin(t/300 - 0.6) * 0.1 * load);                               // delayed sway
  ctx.restore();
}
```

## Pitfalls
- A tall building in front of the square hides exactly the characters standing and waiting. Put the
  square in front and tall buildings at the back.
- Labels drawn inside the sorted pass get covered by objects in front. Draw all labels in a final pass,
  nudging up any that would overlap.
- Characters already holding things in their hands: put the load on the head. In the hands it fights
  the drawing.
- With 12 columns, characters are 20 px on mobile. Use a minimum tile width of 50 px, a horizontal
  camera that follows the selection, and lateral drag with `touch-action: pan-y` so scroll isn't
  trapped.
- Stacked boxes stepped by exactly their height read as floating. Overlap by ~30%.
- **Updating the panel every frame makes the screen reader talk nonstop.** Update only on state change
  and don't put the list in `aria-live`.
- Build asset URLs with `new URL('folder/', import.meta.url)` directly.

## Accessibility
The canvas has a description. Each character's state is in the text panel, with buttons that
highlight it in the world, plus a pause button. Reduced motion freezes the world at an instant where
each character is in a different state, with the state written beside it.

## Don't use when
People need to compare numbers precisely (the world complements the table, it doesn't replace it), or
there are too many agents to fit legibly (more than ~15 on screen).

## References
Bruno Simon portfolio 2025 (open source; Draco and Basis per object family, Rapier) · Abeto "Messenger"
(tiny planet, `.drc` per zone, KTX2, dedicated workers) · Pablo De Lucca "Pixel Agents" (MIT): each
Claude Code session is a pixel character in an office (TYPE/IDLE/WALK state machine, grid pathfinding,
canvas 2D sorted by row) · a16z "AI Town" (PixiJS, LLM-driven characters) · three.js skinning
blending and walk examples (`AnimationMixer.crossFadeTo` for 3D characters).
