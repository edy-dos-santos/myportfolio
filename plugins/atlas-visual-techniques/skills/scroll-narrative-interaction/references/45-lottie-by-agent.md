# 45 · Vector animation written by the agent (Lottie), without a paid editor

**Says:** a brand vector drawing (icon, pictogram, logo) gains studio motion: a stroke that draws
itself, a shape that turns into another, a spring with anticipation. It lives in a file of a few
kilobytes that plays the same on web, iOS and Android and opens in After Effects. Until recently that
took After Effects with Bodymovin, or Rive's paid editor. Now the agent writes the JSON from the SVG.
**Tier:** strong · the `.lottie` is **3.65 KB** (loose JSON 23.7 KB, 2.6 KB gzip), but the dotLottie
player brings **475 KB of WASM** · 0 fps idle · no WebGL.

## How it works
The SVG is the source. Shapes that morph into each other are drawn with the **same vertex count, the
same start vertex and the same winding**. A script writes the Lottie (trim paths, shape keyframes,
layers parented to a root, named markers, color slots) and packages it as a `.lottie` v2 with a state
machine and a theme. On the page, dotLottie (ThorVG in WASM) plays it: `setFrame` tied to scroll in one
scene, and the file's own state machine in another.

## Recipe
1. Draw the pictogram in SVG. Prepare the morph shapes with **equal vertex count, start and
   direction** (pod → elongated bean → bar, 12 vertices each).
2. Write the Lottie by script:
   - **trim path** (`tm`) for the self-drawing contour.
   - **shape keyframes** (`ks` with `k:[{t, s:[path], o:{x,y}, i:{x,y}}…]`) for the morph.
   - Split each ease into two keyframes: out-tangent on the departing key, in-tangent on the arriving
     one.
   - Details that draw in sequence and retract, a root that waves by scale and rotation pose to pose,
     halves that separate with anticipation and spring, and seeds stacked on the axis in cascade.
   - **Named markers** (`markers:[{tm, cm:'open', dr}]`) per segment, and **slots** for colors.
3. Package `.lottie` v2: `manifest.json`, `a/` (animations), `s/` (state machines) and `t/` (themes).
   The state machine has five states: hover waves, tap opens, open state, second tap closes in reverse
   from the open pod, and a tap during opening lets it open and then closes.
4. Play with `@lottiefiles/dotlottie-web` (pinned version). Tie scroll to `setFrame` **only while the
   scene is on screen**. In the interactive scene, use `stateMachineId` plus a keyboard button.
5. Reduced motion: show the complete drawing, still. Add an SVG fallback if the player fails to load.

```js
let player;
try {
  const { DotLottie } = await import('https://cdn.jsdelivr.net/npm/@lottiefiles/dotlottie-web@0.82.1/+esm'); // inside try!
  player = new DotLottie({ canvas, src: 'pod.lottie', autoplay: false, stateMachineId: 'tap' });
  player.addEventListener('load', () => canvas.hidden = false);   // with a state machine, no render/frame events fire
} catch { mountSvgFallback(); }
onScroll(p => player?.setFrame(Math.round(p * (player.totalFrames - 1))));
```

## Pitfalls
- **Morph only between shapes with the same vertex count, start vertex and winding.** Everything else
  retracts by trim and redraws.
- With a state machine active, dotLottie fires no `render` or `frame` events (only the machine's).
  Reveal the canvas on `load`.
- A **static import** of the player kills the fallback: with the CDN down the module fails before
  `try`. Use `await import()` inside `try`.
- A reverse segment starts from its end, so a "closing" state reachable mid-"opening" jumps. Add an
  "open" state after "opening" that re-evaluates input on entry.
- `setFrame` to the same frame doesn't redraw. Changing theme on a still frame needs a half-frame round
  trip.
- `freezeOnOffscreen` (the default) also freezes the state machine while off screen.
- `tm` and `st` only apply to paths *before* them in the group, and the first layer in the list is on
  top.
- The drawing itself can mislead: a bean with an S-groove reads as a coffee bean, and a pod opened in a
  V with black drops reads as a lotus. Review the silhouette.
- Verify the output in a second player: lottie-web 5.13 (62 KB gzip, no state machine or theme) played
  the same JSON identically across 15 frames, or use Skottie (CanvasKit).

## Accessibility
The canvas has no DOM text. Provide still SVG shapes with `alt`, steps in real text, a button for the
tap interaction, and the complete still drawing under reduced motion.

## Don't use when
The motion fits in plain CSS or SVG animation (the player's WASM doesn't pay off for one icon), or the
text must be selectable inside the animation.

## References
Diffusion Studio "text-to-lottie" skill (MIT): Lottie format map, SVG-first recipe, player
compatibility table, and a prompt guide to anchor on the SVG, use motion-design terms (anticipation,
overshoot, trim path), and state camera, cadence and duration. Verified in Skottie.
