# Loop recipes

Starting points, each with the line that makes it close. The first five are implemented in
`scripts/loop.html` (ids in brackets). The rest are sketches to write the same way. Periods are
for a 12 s loop.

## Backgrounds (full bleed, always moving)

| Loop | How | What closes it |
|---|---|---|
| Surge stripes `[surge-stripes]` | Rotated bands, every 4th in `fg2`, scrolling with warped time | moves one whole 4-stripe pattern per 3 s, and `tw = t + a·sin(TAU·t/6)` |
| Dot wave `[dot-wave]` | Grid of dots, radius and alpha from a travelling sine, crest in `fg2` | `sin(TAU·t/4 − x/w·5 − y/h·3)`, period 4 |
| Ridgelines `[ridgelines]` | Hidden-line terrain rows streaming toward the camera | one row per 0.5 s, rows seeded `mod(row, 24)`, fade by depth 21 |
| Perspective floor | Floor and ceiling grids to a vanishing point, horizon band | `z = k + 1 − phase(t, 1.5)`; columns in depth segments that fade |
| Tunnel rings | Concentric polygons scaling out from the centre, fading at the edge | ring `i` radius from `fract(i/N + phase(t, 3))`, N rings ↔ whole step |
| Marquee type | Repeated word in rows scrolling alternately left and right | each row moves a whole word-width per period, measured once after `fonts.load` |
| Orbit field | Points orbiting the centre at different radii | each ring turns a whole number of turns per loop: `TAU·k·t/12` |
| Flow ribbons | Bezier strands whose control points wander | control points from `loopNoise(t, i, 6)` |
| Halftone breathing | Dot screen whose size follows a slow radial wave | `phase(t, 6)` with radius as an offset |
| Checker flip | Checkerboard cells flip like cards in a diagonal wave | cell phase `phase(t, 4, (i + j) * 0.05)`; flip by `scaleX = cos(PI·k)` |
| Gradient drift | Two to three radial gradients in palette colours drifting | centres from `loopNoise` with period 12 (no `ctx.filter`) |
| Isometric blocks | Iso grid of prisms rising and falling | height `0.5 + 0.5·sin(TAU·t/4 − d)`, faces shaded by `M.mix` |

## Shape animations (one subject, holds allowed)

| Loop | How | What closes it |
|---|---|---|
| Bounce `[bounce]` | Anticipation squash, jump, stretch, landing spring, contact shadow | period 3, phase offset 2.85 so the seam is in the rest; spring pinned to 1 |
| Hex beat `[hex-beat]` | Hexagon kicks 1/6 turn per beat with overshoot, rings follow late, spark burst | 8 beats × 1/6 turn; each ring also lands on a 1/6 turn; sparks gone before the beat ends |
| Morph | Circle ↔ square ↔ triangle via shared point lists | `win` windows per morph; the last morph returns to the first shape |
| Line draw | A logo-like path draws on, holds, then erases from the start | `M.polyline`-style partial length; draw 0→1, hold, then trim the start 0→1 |
| Stacking | Blocks drop, stack with squash, then the stack slides off | each block's drop is a window; the exit leaves the frame empty = the start |
| Pendulum chain | Pendulums with periods 12/n (n = 20…32), a wave pattern that reassembles | every period divides 12, so all phases realign at 12 |
| Loader dots | Three to five dots with staggered scale and lift | `phase(t, 1.5, i·0.12)` with `outBack` |
| Folding paper | A square folding along diagonals (2D, shaded by face angle) | each fold opens again; `scaleY = cos` for the folding face |
| Heartbeat | A shape pulses twice (lub-dub), then rests | two windows per 1.5 s beat, with rest at the seam |
| Badge spin | Badge flips 180° on Y with a glint sweep, holds, flips back | two half turns per period; the glint is a moving linear gradient |

## Writing a new one

1. Pick its periods first and write them in a comment. They must divide 12.
2. Write `draw` from `t` with `phase`, `win`, easing and `rand(i, salt)` only.
3. Run `--check`, then take stills at the beats and around the seam.
4. Try all three tones and 9:16 before calling it done.
