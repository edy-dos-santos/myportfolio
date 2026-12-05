# 46 · The piece responds to phone tilt (gyroscope), with the cursor standing in on desktop

**Says:** on a phone, whoever holds the device moves the scene by tilting their hand, without touching
the screen: depth, light, an object rolling by gravity. On a computer the cursor plays the same role.
It's a physical gesture every device offers and almost no site uses.
**Tier:** light · ~366 KB (45 KB page, 168 KB of thirteen WebP, ~150 KB fonts) · **0.0 draws per
second when idle** · no WebGL, no canvas, no library.

## How it works
One **signal module** merges sensor, cursor, a draggable control point and arrow keys into one pair of
angles. The pair is clamped, filtered and zeroed, then written to CSS variables the scenes read. On iOS
the event only arrives after `requestPermission()` inside a tap. The first reading becomes zero, and a
dead band plus exponential filter silence the tremor and let the loop sleep.

## Recipe
```js
const tilt = { x: 0, y: 0, tx: 0, ty: 0, zero: null };
const DEAD = 0.35, TAU = 90, LIM = 30;                // degrees, ms, degrees
function onOrient(e){
  if (e.beta == null || e.gamma == null) return;     // desktop fires an empty event on register
  const a = (screen.orientation?.angle ?? 0);         // remap axes by screen orientation
  let [bx, by] = a === 90 ? [e.gamma, -e.beta] : a === 270 ? [-e.gamma, e.beta] : [e.beta, e.gamma];
  if (!tilt.zero) tilt.zero = [bx, by];               // first valid reading = zero
  tilt.tx = clamp(by - tilt.zero[1], -LIM, LIM); tilt.ty = clamp(bx - tilt.zero[0], -LIM, LIM); wake();
}
function step(dt){                                     // one rAF loop that STOPS when converged
  const k = 1 - Math.exp(-dt / TAU);
  for (const c of ['x','y']) { const d = tilt['t'+c] - tilt[c]; if (Math.abs(d) > DEAD) tilt[c] += d*k; }
  root.style.setProperty('--rx', tilt.y.toFixed(2)+'deg'); root.style.setProperty('--ry', tilt.x.toFixed(2)+'deg');
  return Math.abs(tilt.tx-tilt.x) > 0.02 || Math.abs(tilt.ty-tilt.y) > 0.02;   // keep running?
}
async function enable(){                               // called from a button tap on iOS
  if (typeof DeviceOrientationEvent?.requestPermission === 'function') {
    try { if (await DeviceOrientationEvent.requestPermission() !== 'granted') return explainDenied(); }
    catch { return explainDenied(); }                  // no gesture → NotAllowedError
  }
  addEventListener('deviceorientation', onOrient);
}
screen.orientation?.addEventListener('change', () => setTimeout(() => tilt.zero = null, 250));
```
1. Listen to `deviceorientation` (beta and gamma; ignore alpha). Where
   `DeviceOrientationEvent.requestPermission` exists (iOS), ask **inside a tap** on a button and handle
   denial. Where it doesn't exist, attach on load.
2. Zero on the first valid reading and offer "recalibrate". Re-zero 250 ms after a screen orientation
   change, because the axis map changes.
3. Dead band (~0.35°) and exponential filter (~90 ms) in a single rAF that stops when converged.
4. Write the angle pair to CSS variables. The scene rotates in CSS 3D (±21°), and light and shadows
   follow the same pair.
5. On desktop, the cursor over the scene drives it. With neither sensor nor cursor, use a draggable
   point and arrow keys. Reduced motion: everything still, sensor off.
6. Remove the listener when the scene is off screen or the tab is hidden.

**Scene 1:** six cut-out objects at their own heights (`translateZ` 16–180 px) on a visible tabletop.
The light is a `screen` gradient fixed to the world, and shadows are pre-rendered WebP shifted by CSS
variables: warmer, lighter and more diffuse the higher the object (radius, opacity and offset as a
function of `--z`). **Scene 2:** a drying tray (flat on desktop, upright on mobile). A bean made of
three collision circles accelerates by `g·sin θ`, loses energy to friction, bounces on slats and
falls into a bowl.

## Pitfalls
- In WebKit, **denial is stored per origin and per tab**. There's no second prompt in the same tab, so
  the UI must say so and continue via the control point.
- `requestPermission` without a gesture rejects with `NotAllowedError`. Over HTTP, WebKit resolves
  `denied` with a console warning, and Chromium doesn't even expose `DeviceOrientationEvent`. Handle
  both, and serve over HTTPS. It doesn't work in iframes without delegated permission.
- **Without a dead band the loop never sleeps**: sensor jitter keeps rAF alive and drains battery. With
  0.35° dead band and 0.02° convergence, idle is 0.0 fps.
- Don't decide whether to enable the sensor from cursor presence. `(hover: hover) and (pointer: fine)`
  varies between contexts. Attach the listener whenever the API exists without a permission prompt,
  and let hover only decide if the cursor is a source.
- Pausing isn't turning off. Hiding the tab only removes the listener; keep the zero, buttons and
  source, or the return recalibrates with the hand in another position.
- Chromium's virtual sensor returns alpha 360 (outside [0,360)). Don't compare alpha by equality.
- The DevTools virtual sensor (`Emulation.setSensorOverrideReadings`) only delivers on http(s) pages,
  not `about:blank` or `set_content`. Playwright WebKit reports `screen.orientation.angle` 90 in
  portrait, and it photographs `preserve-3d` flat, so prove tilt with `getBoundingClientRect` and
  check on a real iPhone by hand.
- A timid effect doesn't read in screenshots. Compare neutral, +30 and −30 side by side (here 0.7° of
  rotation per degree, heights up to 180 px, light 11 px per degree).
- A **panel over the scene** covered 15–33% of it. Put a strip below the stage at every size.
- A collision shape smaller than the drawing let the bean pass through slats at its tips. Use three
  circles along its axis, rotating with velocity.
- Run physics only when **half the tray is on screen** (an observer threshold of 0.5), and reset on
  first entry, or tilting the table moves the bean before the tray is visible.
- A tray designed landscape on a portrait screen got 36% of the stage. Choose a second, upright layout
  by stage shape (87%).
- A `text-shadow` tied to the angle repaints the title every frame and reads as a doubled title. Keep
  the shadow fixed and vary only transforms.
- Light fringe on cutouts: pull core color into the edge, un-premultiply, erode alpha 1 px.
- Inline styles beat the media query, so put object positions in classes.
- A QR code linking desktop visitors to the phone must be dark modules on a light plate with a 4-module
  quiet zone. Generate it by script, and prove it by decoding a screenshot of the element. Inverted
  codes fail on many Android readers.
- Check every on-page claim against code or spec ("every phone has a gyroscope" is false).

## Accessibility
No information depends on motion. The sensor is never the only input (cursor, draggable point,
keyboard). Reduced motion leaves the scene still and complete and doesn't turn the sensor on.

## Don't use when
The person reads still or lying down (tilt becomes noise), the page is in a third-party iframe, or tilt
would be the only way to reach information.
