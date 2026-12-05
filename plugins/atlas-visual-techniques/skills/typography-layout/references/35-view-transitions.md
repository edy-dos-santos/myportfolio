# 35 · View Transitions between pages

**Says:** moving from one page to another, the element that exists on both transforms instead of
vanishing and reappearing. Navigation becomes continuity.
**Tier:** light · index 229 KB, detail 107 KB (pages 9 KB) · **zero JS for the transition** · one
capture of the old page per navigation, a 0.62 s animation.

## How it works
Declare `@view-transition { navigation: auto; }` on the source and destination pages (same origin),
and give the shared element the same `view-transition-name` on both. Supported in Chrome 126 and
Safari 18.2; other browsers navigate normally.

## Recipe (herbarium: the object leaves the card and becomes the next page)
```css
@view-transition { navigation: auto; }
::view-transition-old(root), ::view-transition-new(root) { animation-duration: .25s; }
.title { view-transition-class: title; }
::view-transition-old(.title) { animation-duration: .18s; }   /* very different sizes: shorten the old copy */
@media (prefers-reduced-motion: reduce) { ::view-transition-group(*) { animation: none; } }
```
```html
<!-- destination page: a SYNC script at the end of body, so names exist before first paint -->
<script>
  const id = new URLSearchParams(location.search).get('id');
  document.querySelector('.hero-img').style.viewTransitionName = 'obj-' + id;
  document.querySelector('h1').style.viewTransitionName = 'name-' + id;
</script>
<!-- source page: name ONLY the clicked item, at pageswap -->
<script>
addEventListener('pageswap', e => {
  const id = e.activation?.entry && new URL(e.activation.entry.url).searchParams.get('id');
  const card = document.querySelector(`[data-id="${id}"]`); if (!card) return;
  card.querySelector('img').style.viewTransitionName = 'obj-' + id;
  card.querySelector('.name').style.viewTransitionName = 'name-' + id;
});
addEventListener('pagereveal', () => { /* on return: scroll the origin card into view first */ });
</script>
```

## Pitfalls
- A name must be **unique per page**. A title in two copies needs the name on only one.
- It only works on the same origin with normal navigation (not reload).
- **The new page's names must exist before first paint.** Use a synchronous script at the end of body,
  not a deferred module.
- A title at very different sizes crosses its two copies and looks duplicated. Use
  `view-transition-class` and shorten the old copy to 0.18 s.
- On return, an origin card that is off screen makes the object fly in from outside. Scroll to it in
  `pagereveal`.
- Named objects that exist on only one page become groups that fade. With many items, name only the
  clicked one, in `pageswap`.
- Test runners that don't navigate can't verify it. Record frames with CDP
  `Animation.setPlaybackRate(0.1)`.
- Same-document swaps (`document.startViewTransition`) have wider support (Chrome 111, Safari 18,
  Firefox 144).

## Accessibility
Respect `prefers-reduced-motion` by shortening or disabling the animation. Show a notice where there's
no support.

## Don't use when
The pages have no element in common, in which case the transition is just a fade.

## References
Works in Progress (`@view-transition` across a static magazine) · NYT Graphics · Una Kravets (8
view-transition names plus scroll-state queries) · Bramus' View Transitions demos.
