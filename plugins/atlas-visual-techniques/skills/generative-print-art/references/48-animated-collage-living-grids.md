# 48 · Animated collage and living grids

**Says:** many images organized as one object that reorganizes itself. It shows repertoire without
becoming a catalog.
**Tier:** light · ~560 KB (HTML 16 KB gzip, 449 KB WebP, ~80 KB fonts) · no library, no WebGL ·
60 fps with the animation at 12 fps.

## How it works
A CSS grid (or textured planes in WebGL when there's deformation), with positions animated by FLIP or
View Transitions.

## Recipe: stop-motion fair poster (DOM + SVG filters)
1. Eight cutouts get a **white border, a tear and a shadow** from an SVG filter (`feMorphology` dilate
   for the border, `feTurbulence` + `feDisplacementMap` for the tear, offset blur for the shadow).
2. **Stop-motion at 12 fps:** the scroll sets a *target*, but each piece advances **one pose per frame**
   toward it. Swap the filter's noise `seed` every frame so the pieces "boil" like hand animation.
3. Compare interpolated motion with posed motion, using **onion skinning**.
4. The same 25 pieces reorganize into poster, newsstand and cordel clothesline. Mark each item with a
   unique `view-transition-name` and swap the layout inside `document.startViewTransition()`.
5. WebGL grid variant: one compressed texture (KTX2) per thumbnail, one draw per instance.

```js
let pose = 0, target = 0, acc = 0;                    // stop-motion: one pose per 1/12 s
function tick(dt){ acc += dt; if (acc < 1/12) return; acc = 0;
  if (pose !== target) pose += Math.sign(target - pose);
  turb.setAttribute('seed', (seed = (seed + 1) % 7));  // boil
  pieces.forEach(p => p.style.transform = p.poses[pose]); }
```

## Pitfalls
- Dozens of simultaneous `view-transition-name`s are heavy on mobile.
- **Applying scroll directly to the pose** makes fast scrolls skip poses and slow ones look
  interpolated, and the stop-motion disappears. Scroll sets the target, and the piece steps one pose
  per frame.
- Displacing a colored block with `feDisplacementMap` warps the text inside it. The filtered paper must
  be the text's **sibling**, not its parent.
- The default filter region (−10%) clips the border and shadow of small pieces. Give the piece padding
  equal to the negative margin and a filter with `x=0 width=1`.
- A halftone portrait with dots only in alpha makes the dilation outline each dot, so the white paper
  must be inside the mask.
- `height:100%` with `aspect-ratio` and `max-width:100%` overflows on mobile. Use
  `container-type:size` on the parent and `width:min(100cqw, 80cqh)` on the child.
- `stroke-dashoffset` with `pathLength` didn't draw with `vector-effect: non-scaling-stroke`. Use
  stepped `clip-path: inset()` to draw the string.
- Paper grain limited to the square stage shows the square's border, so the grain must cover the whole
  chapter.
- There is a one-time 84–134 ms hitch on the filters' first rasterization.

## Accessibility
DOM reading order must follow the final visual order.

## References
Gil Huybrecht (portfolio grid rendered in WebGL, a KTX2 per thumbnail, grid ↔ gallery as physical
objects) · Grail (chapters stacked like cards, five canvases composed by CSS) · Codrops "Infinite
Layers Grid", "Unwoven" (infinite loom of images) · Cuberto (colored grid with blend and View
Transitions, no canvas).
