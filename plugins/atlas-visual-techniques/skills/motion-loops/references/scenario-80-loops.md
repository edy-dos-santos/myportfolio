# The 80 Scenario loops: catalog

Index of the reference loops in `../reference-loops/`, built from their source and from measuring them
frame by frame. Credit: *Motion Loops*, a Scenario exploration (scenario.com). The code was written by
Claude agents for Scenario. It is kept here as reference material and isn't ours to republish (see
`../reference-loops/SOURCE.md`).

Run any of them unchanged, from the skill folder:

```bash
node scripts/render-loop.mjs scripts/tile-player.html --root . --check --all      # 80/80 PASS
node scripts/render-loop.mjs scripts/tile-player.html --root . --loop sh.bounce-drop --tone dark --accent '#FF5A1F' --out bounce.mp4
node scripts/render-loop.mjs scripts/tile-player.html --root . --stills look --all --at 2.6 --width 320 --height 180
```

Each one is also a standalone page in `../reference-loops/source/`: open it and edit `P`, `W` and `H`.

Columns:
- **Cycle:** the shortest period after which the picture repeats exactly, measured by comparing frames
  `t` and `t + T` at five moments. It is 12 when the loop only repeats as a whole.
- **Hold:** the share of 96 evenly spaced steps where almost nothing changes. Shape loops that read as
  "pose, hold, act" score high.
- **Uses:** what the code relies on, found by searching it. Windows means `win(p, a, b)` beats.

## What the 80 show

- **Backgrounds** repeat on: 1.5 s × 2, 2 s × 2, 3 s × 3, 4 s × 3, 6 s × 6, 12 s × 24. Only 7 of 40 hold still for 10% of the loop or more, because the rule is that a
  background is never fully still for a whole second.
- **Shape animations** repeat on: 1 s × 1, 1.5 s × 4, 2 s × 1, 3 s × 8, 4 s × 6, 6 s × 7, 12 s × 13. 19 of 40 hold for 10% or more: the beat is pose, act,
  settle, hold.
- **Tools:** shapes lean on timing windows (30 of 40), springs (10), overshoot (7),
  anticipation (9) and squash and stretch (11). Backgrounds lean on
  per-element randomness (10 of 40), 3D projection (5) and cycle counters
  (16).
- **Reference implementations:** the `Depth` page (backgrounds 01–08) is marked in its source as
  setting the bar for the rest, so read it first.
- **Surge without breaking the loop:** loops whose speed swells (for example 09 Speed Lines) use
  warped time `tw = t + A·(SP/TAU)·sin(TAU·t/SP)`, the pattern in `loop-craft.md`.
- **Colour:** every loop is written against `P` alone and ships in one of three tones. Accent colours
  rotate per page (`#5CC8FF`, `#FF5A1F`, `#FF6FA8`, `#A99BFF`, `#FFB800`, `#D4FF3A`, `#33E0A1`).


## Backgrounds · Depth

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 01 | Perspective Floor (`bg.perspective-floor`) | An endless grid floor and ceiling streaming toward the camera. | 1.5 s | 0% | 3D projection |
| 02 | Grid Tunnel (`bg.grid-tunnel`) | Rectangular frames rushing past, walls ruled with depth lines. | 2 s | 0% | 3D projection, gradient glow |
| 03 | Wave Ridges (`bg.wave-mesh`) | Hidden-line ridgelines (the "Unknown Pleasures" plot), swells rolling forward. | 6 s | 0% | n/a |
| 04 | Dot Tunnel (`bg.dot-tunnel`) | Rings of dots spiralling toward the camera. | 3 s | 0% | 3D projection |
| 05 | Infinite Zoom (`bg.infinite-zoom`) | Nested rotating squares, an endless dive. | 4 s | 0% | cycle counter |
| 06 | Warp Stars (`bg.warp-stars`) | Hyperspace streaks from a single vanishing point. | 6 s | 0% | 3D projection, per-element random |
| 07 | Isometric Cubes (`bg.iso-cubes`) | The tumbling-blocks tiling, cubes lifting in a diagonal wave. | 4 s | 0% | cycle counter |
| 08 | Gyro Rings (`bg.tilted-rings`) | An armillary sphere of rings turning on different axes. | 12 s | 0% | 3D projection |

## Backgrounds · Lines

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 09 | Speed Lines (`bg.speed-lines`) | Tapered streaks racing past in three depths; the whole field surges twice a loop. | 12 s | 0% | per-element random, time warp |
| 10 | Sine Stack (`bg.sine-stack`) | Stacked sine lines, each a little out of phase, so the stack folds and rolls like cloth. | 12 s | 0% | n/a |
| 11 | Line Burst (`bg.line-burst`) | A sunburst of long and short rays; breaks ripple outward through it in eased waves. | 1.5 s | 0% | n/a |
| 12 | Flow Lines (`bg.flow-lines`) | One silk ribbon of fine parallel lines flowing across the frame, pinching and opening. | 12 s | 0% | n/a |
| 13 | Stripe Twist (`bg.stripe-twist`) | Vertical ribbons twisting about their axis; the twist travels down the frame. Two flat tones: the face side of each ribbon and its darker reverse. | 6 s | 0% | n/a |
| 14 | Moiré (`bg.moire`) | Two families of concentric rings drifting against each other. | 12 s | 0% | n/a |
| 15 | Scan Bars (`bg.scan-bars`) | A stack of thick bars cut by a scan line that sweeps back and forth; the bars recolour on either side of the cut, and the cut opens as it speeds up. | 6 s | 0% | windows |
| 16 | Contours (`bg.contours`) | Topographic lines of a slowly morphing terrain; contours rise out of the peaks. | 12 s | 0% | cycle counter |

## Backgrounds · Dots

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 17 | Halftone Wave (`bg.halftone-wave`) | A 45-degree halftone screen; a travelling wave of tone swells the dots until they merge. | 12 s | 0% | n/a |
| 18 | Halftone Bloom (`bg.halftone-bloom`) | A halftone glow at the centre that flares and sends rings of light outward. | 2 s | 0% | windows, cycle counter |
| 19 | Dot Ripple (`bg.dot-ripple`) | Drops land on a still dot grid and send damped ripples through it. | 12 s | 0% | per-element random, cycle counter |
| 20 | Phyllotaxis (`bg.phyllotaxis`) | A sunflower spiral turning slowly; it breathes, and its divergence angle drifts so the arms swirl. | 12 s | 0% | n/a |
| 21 | Polka Drift (`bg.polka-drift`) | Two staggered polka layers drifting on the diagonal at different depths. | 12 s | 0% | time warp, cycle counter |
| 22 | Dot Sweep (`bg.dot-sweep`) | A radar arm sweeps a dot grid; dots flare white at the arm, then cool to ink and shrink. | 3 s | 0% | cycle counter |
| 23 | Pixel Rain (`bg.pixel-rain`) | Columns of square pixels falling at different speeds, each trail shrinking away. | 12 s | 0% | per-element random |
| 24 | Orbit Dots (`bg.orbit-dots`) | Concentric rings of dots; each turn ripples outward ring by ring, bending twelve bright spokes into a spiral and straightening them again. | 4 s | 22% | windows, cycle counter |

## Backgrounds · Shapes

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 25 | Bauhaus Grid (`bg.bauhaus-grid`) | Cells of quarter discs, half discs, leaves and triangles turning in a diagonal wave. | 12 s | 9% | windows, per-element random |
| 26 | Truchet Flow (`bg.truchet-flow`) | Smith tiles flipping in waves, so the connected paths keep re-routing. | 12 s | 23% | per-element random |
| 27 | Circle Pop (`bg.circle-pop`) | A grid of discs popping out and springing back, a wave travelling across. | 12 s | 0% | anticipation, spring, per-element random, cycle counter |
| 28 | Floating Shapes (`bg.floating-shapes`) | A composed field of flat primitives at three depths. A slow orbiting camera gives true parallax (near shapes travel further); each shape bobs and turns on its own. | 12 s | 0% | per-element random |
| 29 | Kaleidoscope (`bg.kaleidoscope`) | A true three-mirror kaleidoscope. One disc wanders through the mirror triangle; the reflections tile the frame with six-fold rosettes. | 12 s | 0% | windows, cycle counter |
| 30 | Shape Tunnel (`bg.shape-tunnel`) | Nested hexagons in thick strokes, each one smaller and turned a little further, sliding inward forever. | 12 s | 0% | cycle counter |
| 31 | Confetti Fall (`bg.confetti-fall`) | Flat paper pieces tumbling down, each flipping in 3D (scaleX by cosine). | 12 s | 0% | per-element random, cycle counter |
| 32 | Pinwheels (`bg.pinwheels`) | A field of four-blade pinwheels; gusts sweep through and turn each one by quarters. | 12 s | 4% | per-element random, cycle counter |

## Backgrounds · Minimal

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 33 | Breathing Circle (`bg.breathing-circle`) | One large disc inhales and exhales; three soft echoes follow a beat behind. | 6 s | 0% | n/a |
| 34 | Split Panels (`bg.split-panels`) | A Swiss poster of three flat blocks that slide apart one by one and lock back together. | 12 s | 25% | windows, cycle counter |
| 35 | Arc Rotation (`bg.arc-rotation`) | Concentric thick arcs spin at different whole-turn speeds and lock back into line. | 6 s | 13% | windows |
| 36 | Sliding Stripes (`bg.sliding-stripes`) | Thick diagonal bands that shift one place at a time, each a beat after the last. | 12 s | 43% | cycle counter |
| 37 | Nested Squares (`bg.nested-squares`) | Squares inscribed in squares (each 1/sqrt2 of the last, so they touch but never cross). A quarter turn ripples from the outside in, one square after another: a spiral cascade. | 3 s | 17% | n/a |
| 38 | Soft Orbs (`bg.soft-orbs`) | Three large colour fields drifting on slow Lissajous paths (the one soft-gradient tile). | 12 s | 0% | gradient glow |
| 39 | Single Wave (`bg.single-wave`) | One thick line flowing across the frame; a small float rides it. | 12 s | 0% | line draw |
| 40 | Quarter Turns (`bg.quarter-turns`) | Large quarter discs in a two-row grid, turning one after another. | 12 s | 13% | cycle counter |

## Shape animations · Morph

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 01 | Circle to Square (`sh.circle-to-square`) | Wind-up, a turning morph that overshoots into a pinched square, and back. | 4 s | 19% | windows, spring, squash & stretch |
| 02 | Shape Cycle (`sh.shape-cycle`) | Circle, triangle, square. Each change melts the corners round and re-sharpens them while the shape winds back, turns and overshoots. | 6 s | 25% | windows, anticipation |
| 03 | Blob Morph (`sh.blob-morph`) | An organic body easing between four poses, with slow currents running round its edge. | 12 s | 0% | windows, spring, cycle counter |
| 04 | Split & Merge (`sh.split-merge`) | One cell divides into two, then four, turns, and is pulled back into one. | 6 s | 8% | windows, anticipation, spring, squash & stretch |
| 05 | Paper Fold (`sh.paper-fold`) | A sheet seen at an angle folds right over left, then top over bottom, shows its other side, then opens. | 6 s | 4% | windows |
| 06 | Star Morph (`sh.star-morph`) | A pentagon pushes out its points one after another, spins, and pulls them back in. | 12 s | 0% | windows, spring, cycle counter |
| 07 | Corner Twist (`sh.corner-twist`) | Nested squares turn a quarter at a time, each ring lagging the one outside it, rounding to a circle mid-turn, so the stack wrings like a twisted cloth. | 1.5 s | 25% | windows, anticipation, cycle counter |
| 08 | Flip Tiles (`sh.flip-tiles`) | A 3x3 grid flips tile by tile through six patterns, each wave taking a new route. | 12 s | 42% | spring |

## Shape animations · Bounce

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 09 | Bounce Drop (`sh.bounce-drop`) | The ball winds up, leaps out of frame, drops back in and bounces down to rest. | 3 s | 25% | windows, squash & stretch |
| 10 | Squash & Stretch (`sh.squash-stretch`) | Hop, hop, then a big jump with a front flip. Every take-off and landing is acted. | 6 s | 23% | windows, squash & stretch |
| 11 | Elastic Pop (`sh.elastic-pop`) | A seed dot springs in, the shape blooms around it with a jelly wobble, holds, and they pop out in turn. Four shapes, one per beat. | 12 s | 20% | windows, anticipation, spring, cycle counter |
| 12 | Newton's Cradle (`sh.pendulum`) | Five balls; the outer two trade a pendulum swing and the middle three pass the knock. | 2 s | 0% | n/a |
| 13 | Jelly Wobble (`sh.jelly-wobble`) | A ball smacks the jelly from one side, then the other; it dents, sways and settles. | 4 s | 0% | cycle counter |
| 14 | Spin Snap (`sh.spin-snap`) | A leaf shape winds back, snaps a quarter turn, overshoots and settles. Two beats, then a rest. | 1.5 s | 25% | windows, spring, squash & stretch, cycle counter |
| 15 | Slide Through (`sh.slide-through`) | A capsule shoots in, brakes past its mark and settles back, waits, winds back and shoots out as the next one arrives. Stretch comes from speed, squash from braking. | 4 s | 19% | windows, squash & stretch, cycle counter |
| 16 | Heartbeat (`sh.heartbeat`) | Lub-dub. A sharp beat and a softer echo, each sending out a ripple of the heart. | 1.5 s | 17% | windows |

## Shape animations · Burst

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 17 | Confetti Burst (`sh.confetti-burst`) | A core swells, squeezes and pops; confetti flies out, slows on drag, flutters (flip = scaleX by cosine, back face darker), drifts down and fades before the next pop. | 12 s | 0% | windows, overshoot, per-element random, cycle counter |
| 18 | Shape Explosion (`sh.shape-explosion`) | A shape spins in, winds up and trembles, flashes, then blows into primitives that spin out on drag, drift, and wink out one by one. Circle, square, triangle in turn. | 12 s | 4% | windows, anticipation, overshoot, per-element random, cycle counter |
| 19 | Firework (`sh.firework`) | A shell climbs and stalls, bursts into drag-slowed streaks around a slower inner ring; gravity bends them into a droop as they burn out. Four shells, colours swap shell to shell. | 12 s | 11% | cycle counter |
| 20 | Bubble Pop (`sh.bubble-pop`) | Bubbles rise, wobble and sway, swell for a beat, then the skin shatters into arcs and droplets. | 12 s | 0% | windows, overshoot, per-element random, cycle counter |
| 21 | Shockwave (`sh.shockwave`) | A ring implodes onto a point (the wind-up), the point slams, three rings blast out, thick at the core and thinning as they spread; a halo of dots is shoved outward and springs back. | 3 s | 4% | windows, anticipation, spring, cycle counter |
| 22 | Radial Fan (`sh.radial-fan`) | Twelve leaves, each longer than the last, flick open into a nautilus rosette with spring overshoot, then sweep shut onto the longest leaf. The fan creeps round one leaf per cycle. | 4 s | 0% | windows, spring, cycle counter |
| 23 | Particle Orbit (`sh.particle-orbit`) | An orrery. Particles on three tilted orbits (inner ones faster) pass in front of and behind the core; nearer means bigger and stronger. Tapered tails follow the paths. | 6 s | 0% | 3D projection |
| 24 | Spiral Out (`sh.spiral-out`) | Three arms of dots stream from the centre, curling as they travel, growing, then dissolving. | 4 s | 0% | windows, cycle counter |

## Shape animations · Rhythm

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 25 | Domino Fall (`sh.domino-fall`) | Ten dominoes: the first rocks back, the row topples in a cascade and the last one bounces flat, then it all rewinds. One cycle every 6 s. | 6 s | 31% | windows, cycle counter |
| 26 | Wave Dots (`sh.wave-dots`) | A pulse runs along a row of dots, each answering like a damped spring: a small dip (anticipation), a rise with scale, an undershoot and a settle (follow-through). Pulses alternate direction every 2 s. | 4 s | 0% | cycle counter |
| 27 | Grid Cascade (`sh.grid-cascade`) | A 5 x 5 grid; a diagonal wave turns each square a quarter turn, dips its scale and flips its colour at the smallest point. Each wave ends in the corner where the next one starts, so it ping-pongs (8 waves per loop). | 3 s | 4% | anticipation, cycle counter |
| 28 | Equalizer (`sh.equalizer`) | 120 BPM: one 2 s bar = 16 sixteenths; the 12 s loop is six bars with a fill at the end. Kick drives the low bands, snare the mids, hats the highs, an offbeat lead walks across the middle. Fast attack, slow release, and peak caps that hold, then fall with gravity. | 12 s | 0% | squash & stretch |
| 29 | Shape Parade (`sh.shape-parade`) | Circle, square, triangle, hexagon march left to right. Every hop: crouch, stretch on take-off, tumble by the shape's own symmetry in the air, squash on landing. The hops ripple back from the leader like a conga. | 12 s | 0% | windows, overshoot, squash & stretch, cycle counter |
| 30 | Stack Up (`sh.stack-up`) | Five blocks drop under gravity and stack; each impact squashes the block and ripples down the stack. Then the stack is dealt off, top first, alternating sides, and the next drop is already falling. | 12 s | 19% | windows, anticipation, per-element random, squash & stretch, cycle counter |
| 31 | Stair Hop (`sh.stair-hop`) | A ball climbs a floating staircase: crouch, arc, squash on each tread. The camera eases after it one step per hop; new steps pop in at the top, old ones pop out at the bottom. | 1 s | 13% | windows, overshoot, squash & stretch |
| 32 | Loader Dots (`sh.loader-dots`) | Three dots jump in sequence: crouch, stretch, round at the apex, stretch, squash, a little wobble to settle. Each takes off while the previous is still rising. | 1.5 s | 33% | windows, cycle counter |

## Shape animations · Draw

| # | Loop (`id`) | What it shows | Cycle | Hold | Uses |
|---|---|---|---|---|---|
| 33 | Squiggle Draw (`sh.squiggle-draw`) | A four-wave sine. The line travels through it, then the next pass comes back the other way. | 6 s | 0% | windows, cycle counter |
| 34 | Circle Draw (`sh.circle-draw`) | A ring drawn by a dot pen; it clicks shut, then the pen erases it. The whole turn rotates once per loop. | 12 s | 0% | windows |
| 35 | Check Draw (`sh.check-draw`) | Ring draws, a disc blooms inside, the check snaps in with a pop, everything trims out. | 3 s | 13% | windows, anticipation, overshoot |
| 36 | Underline Swipe (`sh.underline-swipe`) | The stroke swipes in at page weight, swells into a bold bar on a spring, holds, thins (anticipation) and whips off to the right. | 3 s | 29% | windows, spring |
| 37 | Arrow Draw (`sh.arrow-draw`) | A clean circular arc; the folded head rides the tip and springs open when it lands. | 3 s | 25% | windows, overshoot |
| 38 | Spirograph (`sh.spirograph`) | A nine-petal hypotrochoid. The whole figure sits as a faint hairline; the pen inks it at full weight and the ink fades back to the hairline behind it. One full trace per loop. | 12 s | 0% | squash & stretch, cycle counter |
| 39 | Path Follow (`sh.path-follow`) | A dot runs a rounded-square track in four eased legs; its comet tail stretches with speed. | 3 s | 0% | cycle counter |
| 40 | Infinity Draw (`sh.infinity-draw`) | A lemniscate in two colours: a paper stroke leads the draw-on and trails the trim-off of the mint one. | 3 s | 13% | windows |
