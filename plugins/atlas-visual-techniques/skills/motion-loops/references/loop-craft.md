# Loop craft: patterns that close

Everything below is plain Canvas 2D on the helpers in `scripts/loop.html` (`M.*`).

## The contract

- `draw(ctx, w, h, t, P)`: `ctx` is already filled with `P.bg`, and `t` is in `[0, LOOP)` with
  `LOOP = 12`.
- The frame depends on `t` alone. Motion blur renders 8 moments around each frame (straddling the
  loop point, so it asks for `t` near 12 *and* near 0), and the check renders the same `t` twice.
  Any state carried between calls breaks both.
- `M.phase(t, period, offset)` is the 0..1 position inside a cycle, and `period` must divide 12.
  Allowed: 1, 1.5, 2, 3, 4, 6, 12 (also 0.5, 0.75 and 2.4 if you need them).
- `M.rand(i, salt)` is a fixed number per element. Use different salts for different properties
  (`rand(i, 1)` angle, `rand(i, 2)` size). Index by element, never by frame.

## Units, framing, colour

- `const u = h / 100` and every size in `u`. Counts come from `w`, so patterns fill edge to edge at
  any aspect ratio.
- Nothing thinner than ~0.2 u if it will be seen small. Regular hairline grids and dot grids alias into
  moiré.
- Backgrounds are full bleed and never fully still for a whole second. Shape loops have one subject
  (or a small group) at 30–45% of `h`, centred, with room for an editor to key or overlay.
- Three tones from one brand colour:
  - dark: card background, accent motif
  - accent: accent background, ink motif
  - light: paper background, ink motif, accent as the second colour

  When a shape loses contrast in one tone, switch tone rather than adding a colour.
- Shading for faces: `M.mix(a, b, k)` of palette colours. Branch by tone with
  `P.bg === P.paper` / `P.bg === P.accent`.
- Glows are radial gradients. Never `ctx.filter = 'blur()'`.

## Patterns that close the loop

**Scroll by whole repeats.** Spacing `p`, pattern repeat `R·p` (e.g. every 4th stripe coloured →
R = 4). Move `M.phase(t, 3) * R * p`, a whole pattern per 3 s. For layers at different speeds, give
each layer a whole number of repeats per loop: `M.fract(steps * t / LOOP)`.

**Streams toward the camera.** Row `k` at depth `z = k + 1 - M.phase(t, per)` moves exactly one row
per period, and the world row index is `floor(t / per) + k`. Only `LOOP / per` distinct rows exist
in one loop, so seed per-row variety with `M.mod(row, LOOP / per)`, and fade rows out before
that depth so the repeat is never on screen twice. Fade in near the camera too, so rows never pop.

**Surge without breaking the loop.** Warp time, not speed:
`tw = t + a * sin(TAU * t / 6)`. Because 6 divides 12, `tw(t + 12) = tw(t) + 12`, so every phase
taken from `tw` still closes. Keep `a * TAU / 6 < 1` so time never runs backwards.

**Smooth wander.** `M.loopNoise(t, seed, period)` uses sines with integer harmonics on a circle, so it
repeats every `period` seconds. Use it for drift, sway, breathing and camera float.

**Rotation.** A full turn per loop is `TAU * t / 12`. A shape with n-fold symmetry only needs to
turn a multiple of `TAU / n` per loop, and so does every part that follows it through late.

**Stagger and waves.** For staggered elements use an offset per element: `M.phase(t, 3, i * 0.12)`.
For a wave across a grid, use position as the offset: `sin(TAU * t / 4 - x / w * 5 - y / h * 3)`.

**Beats with windows.** Inside a cycle, `M.win(p, a, b)` is 0 before `a`, ramps to 1 by `b` and holds
after it. Chain windows for anticipation, action, settle and hold:

```js
const p = M.phase(t, 3);
const windUp = M.ease.inOutSine(M.win(p, 0.0, 0.15));
const go     = M.ease.outBack(M.win(p, 0.15, 0.45));   // overshoot, then settle
const leave  = M.ease.inCubic(M.win(p, 0.8, 0.95));    // exit, then hold empty
```

A cycle must end in the state it began: same position, scale and colour.

**Count by cycle.** `n = Math.floor(t / beat)` counts completed beats (e.g. rotation `(n + ease) *
TAU / 6`). Anything shown per cycle (a counter, a label, a seed) wraps with `M.mod(n, beatsPerLoop)`.
An unwrapped counter reads "09 / 08" at the loop point.

**Springs that close.** `M.ease.spring(k, zeta, freq)` is forced to exactly 1 at `k = 1`. A
hand-written after-shake must be multiplied down to 0 before the cycle ends:

```js
const shake  = (tau, f, d) => (tau <= 0 ? 0 : Math.exp(-tau / d) * Math.sin(M.TAU * f * tau));
const settle = (tau, f, d, end) => shake(tau, f, d) * (1 - M.smoothstep(end * 0.7, end, tau));
```

**Put the loop point in a hold.** The easiest seam is one where nothing moves. If a shape's cycle has
a rest, offset its phase so `t = 0` falls inside the rest. For example, `M.phase(t, 3, 2.85)` starts at
p = 0.95.

## Animation principles for shape loops

- Anticipation before every big move, overshoot after it, follow-through on secondary parts, and a
  short hold to read the pose.
- Squash and stretch keep volume: with height scaled by `sy`, width scales by about
  `1 / sy ** 0.75`. Stretch along travel, squash on contact. Scale from the contact point, not the
  centre.
- Constant speed only for scrolls and streams. Everything else eases.
- A contact shadow (a flat, low-alpha ellipse that shrinks and fades as the subject rises) grounds a
  bounce without breaking the flat look.

## Depth without a 3D engine

- `M.proj(x, y, z, f, cx, cy)` divides by `z` once. Scaling `f` by depth again shrinks the scene to
  the centre.
- Draw far to near. For long 3D lines (grids to a vanishing point, rings), draw them in depth segments
  so far parts can fade and thin instead of ending in a hard point.
- Hidden-line terrain: for each row from far to near, fill the area below its line with `P.bg`, then
  stroke it. Without the fill, it's a tangle.

## Performance

Each output frame draws the loop `samples` times on a canvas `ss`× larger in each direction (8 draws
at 2× by default). Keep one draw under a few milliseconds:
- fewer than about 2,000 primitives
- batch paths (one `beginPath` per colour, or `Path2D`)
- no per-pixel JS loops

Fast motion needs *more* blur samples: a full-frame push showed stepped copies at 8, and needed ~40.
