# 39 · Narrative scroll with pin and scrub

**Says:** a scene stays pinned while the story advances inside it. The reader controls time and can
go back.
**Tier:** light · ~740 KB with photos (data story: 66 KB HTML with embedded data, 0 KB library) ·
60 fps · Firefox shows a still, complete page unless the fallback loads.

## How it works
A tall block (e.g. 820vh) holds a 100vh scene in `position: sticky`. The block declares a
`view-timeline`, and each piece of the scene has `@keyframes` bound to it with
`animation-range: contain`. CSS-native in Chrome 115+ and Safari 26+. Elsewhere, GSAP ScrollTrigger is
loaded **only if** `CSS.supports('animation-timeline: view()')` fails, and it drives the **same**
`@keyframes` via the Web Animations API.

## Recipe
```css
.story { position: relative; height: 820vh; view-timeline: --story block; }
.stage { position: sticky; top: 0; height: 100svh; overflow: hidden; }
.a { animation-duration: 1s; animation-fill-mode: both; animation-timing-function: cubic-bezier(.62,0,.32,1); }
@supports (animation-timeline: view()) { .a { animation-timeline: --story; animation-range: contain 0% contain 100%; } }
@supports not (animation-timeline: view()) { .a { animation-play-state: paused; } }
@property --days { syntax: '<integer>'; inherits: false; initial-value: 0; }
.counter { animation-name: days; } .counter::after { counter-reset: d var(--days); content: counter(d) " days"; }
@keyframes days { 40% { --days: 0; } 60% { --days: 5; } }
.reveal { animation-name: open; } @keyframes open { from { clip-path: circle(0% at 50% 50%); } to { clip-path: circle(75% at 50% 50%); } }
@media (prefers-reduced-motion: reduce) { .a { animation-timing-function: step-end !important; } }
```
```js
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
if (!(CSS.supports && CSS.supports('animation-timeline: view()'))) {
  const load = src => new Promise((ok, err) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = err; document.head.append(s); });
  const CDN = 'https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/';
  load(CDN + 'gsap.min.js').then(() => load(CDN + 'ScrollTrigger.min.js')).then(() => {
    gsap.registerPlugin(ScrollTrigger);
    const anims = document.getAnimations().filter(a => a.animationName);
    const apply = p => anims.forEach(a => a.currentTime = Math.min(999.9, p * 1000));
    const st = { p: 0 };
    gsap.to(st, { p: 1, ease: 'none', onUpdate: () => apply(st.p),
      scrollTrigger: { trigger: '.story', start: 'top top', end: 'bottom bottom', scrub: reduced ? true : .6 } });
    apply(0);
  }).catch(() => {/* still first scene */});
}
```
Steps: write the choreography as `@keyframes` with percentages of the block. Use integer `@property`
plus `counter()` for counters, and a radial mask with a registered percentage radius for reveals.

## Data-story variant (pinned chart per step)
- One `view-timeline` **per step**, read by the chart via `timeline-scope`. Chart state is derived from
  `@property` variables, and the scale zooms 4× then 2× continuously. A cursor walks real values.
- **Entering one step and leaving into the next while animating the same property with two timelines
  doesn't add up**: the last in the list wins with `fill: both`. Use one `@property` per step and
  derive the final state by `calc()`.
- A numeric readout from two interpolated integers shows false values between years. Put position on
  linear keyframes and the readout on another animation with `step-end` per frame.
- With the card centered in a 100vh step, `entry 50%` is the card still at the bottom edge, and the
  centered card is `entry 100%`. On mobile, with the card at the top of the step, the
  `animation-range` list must differ in a media query.
- `stroke-dasharray` with `non-scaling-stroke` and `preserveAspectRatio="none"` is unstable. Draw the
  line by clipping the layer with `clip-path: inset()`.
- An `IntersectionObserver` fallback with a central band won't fire on "card top above the reading
  line". The observer root must *end* at that line (`rootMargin: 0 0 -30% 0`).
- Provide an equivalent sortable table.

## Pitfalls
- Firefox has no stable `animation-timeline` (09/2026).
- With reduced motion (`step-end`), there are intervals where the image shows without text. Adjust
  the thresholds.
- GSAP is free but under Webflow's own non-OSI license.
- Check dataset licenses beyond the label. FAOSTAT is CC BY 4.0 but forbids use alongside commercial
  promotion, so the demo switched to USDA (public domain).

## Camera-rail variant (three.js)
Scroll doesn't move the image. It moves the **camera along a CatmullRom curve** through a photo in
three alpha layers (background, trunk, leaf), with stations, a "plateau and ramp" per chapter, and a
final three-quarter view showing the whole rail.

## Accessibility
Reduced motion switches each step at once and shows counters at their final value. Text is real.

## References
Apple iPhone 18 Pro (sticky pins, video per section), Apple Watch (the only Apple page using
view-timeline and `@view-transition`) · MONOGRID "The Tuscan Journey Begins" (hand-painted 3D carriage,
15 fps video projected on geometry) · Codrops "Scroll-Driven SVG Map Animation" · Primland (three.js +
Theatre.js + CatmullRom camera + Lenis) · The Pudding "How to implement scrollytelling" (scrollama) ·
Closeread gallery.
