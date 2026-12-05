# 34 · Swiss grid, broken grid and collage with modern CSS

**Says:** the same story changes voice with the grid: Swiss rigor, rupture, collage. It shows that
layout is an editorial decision, separate from content.
**Tier:** light · ~360–369 KB (page 20 KB, fonts, one photo and three cutouts) · pure CSS + ~10 lines
of JS · each swap animates 12 groups once.

## How it works
One CSS block per grid, chosen by an attribute (`[data-g]`). `document.startViewTransition()` runs on
swap, with a unique `view-transition-name` per element. Components use `@container`, and `subgrid`
aligns inner rows.

## Recipe
1. **DOM order = reading order.** The grids only change position.
2. Each element gets its own `view-transition-name`, and `::view-transition-group(*)` sets duration
   and easing.
3. Use a plain form (radios) plus `:has(input:checked)` for the button's visual state.
4. Blocks get `container-type: inline-size` with sizes in `cqi`, and `@container (min-width: 440px)`
   changes their internal composition. A control that **shrinks the container** lets the reader watch
   each voice recompose.
5. **Swiss:** `grid-template-rows: subgrid` so number, title and text align across blocks.
6. **Broken:** `writing-mode: vertical-rl` on the title, `multiply` on the photo, hollow numbers with
   `-webkit-text-stroke`.
7. **Collage:** use `background-blend-mode: multiply` so an opaque texture doesn't erase the color.

```css
form label:has(input:checked) { background: var(--ink); color: var(--paper); }   /* button state, no JS */
article[data-g="swiss"] { display:grid; grid-template-columns: repeat(12, minmax(0,1fr)); }
article[data-g="swiss"] .fact { display:grid; grid-row: span 3; grid-template-rows: subgrid; }
.fact { container-type: inline-size; } .fact h3 { font-size: clamp(1rem, 6cqi, 2.4rem); }
@container (min-width: 440px) { .fact { grid-template-columns: auto 1fr; } }
```
```js
radios.forEach(r => r.addEventListener('change', () => {
  const swap = () => article.dataset.g = r.value;
  document.startViewTransition ? document.startViewTransition(swap) : swap();
}));
```

## Pitfalls
- An element with `rotate` or negative margin can overflow by 1 px on mobile, so use `overflow-x: clip`
  on the container.
- **Repeated transition names cancel the whole transition.**
- Under reduced motion, disable the groups' animation, not the swap itself.
- Red `#cf3a1f` at 13 px on `#f6f4ef` fails axe, and `#b02f18` passes.
- In a narrow container, a figure on its own grid row opens a void. Position it absolutely in the
  corner at that size only.
- A vertical-mode title in column 1 covers the label on the same row, so start the label at column 3.
- A screenshot right after the click catches the View Transition mid-way. On mobile, wait more than
  2 s.

## Accessibility
Same reading order in all three grids, radios with visible focus. Without View Transitions support,
the swap is instant.

## Don't use when
The reader needs stable reading (swapping the grid disorients), or for collage in long text.

## References
Obys "FORMAT" (full-screen type as grid) · superhuge (9 `@container` with `cqi`, 71 `@property`, 164
`font-variation-settings`) · Nouvelle Noire (Swiss specimens with `:has()`) · The Verge (116
`container-type` elements; the home page is built from components that respond to their own space).
