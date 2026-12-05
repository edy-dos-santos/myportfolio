# Browser support (minimum stable versions, @mdn/browser-compat-data 8.1.3, 09/2026)

| Feature | Chrome | Safari | Firefox | Note |
|---|---|---|---|---|
| `animation-timeline` / `scroll()` / `view()` | 115 | 26 | preview only | Ship with the GSAP fallback (family 39) |
| `view-timeline` | 115 | 26 | preview only | Named timelines for pins |
| `timeline-scope` | 116 | 26 | preview only | Lets a chart read a step's view-timeline |
| View Transitions, same document (`startViewTransition`) | 111 | 18 | 144 | ~92% global, adoptable without a heavy fallback |
| View Transitions, cross-document (`@view-transition`) | 126 | 18.2 | no | Firefox navigates normally, or use Swup |
| `@property` | 85 | 16.4 | 128 | Typed, animatable custom properties |
| `backdrop-filter` | 76 | 18 (unprefixed) | 103 | Apple uses it 47–88 times per page |
| `backdrop-filter: url(#svg)` | Chromium only | blur only | blur only | Apply the SVG map only where `navigator.userAgentData` exists |
| `mask-image` | 120 | 15.4 | 53 | |
| `font-variation-settings` | 62 | 11 | 62 | Universal |
| `@font-palette-values` (COLRv1) | yes | yes | yes | `override-colors` by index |
| WebGPU (`navigator.gpu`) | 144 | 26 | 141 | All three engines in 2026, but test the WebGL2 fallback |
| `interpolate-size` | 129 | no | no | Do not depend on it |
| Anchor positioning | 125 | 26 | 147 | Viable for popovers and tooltips |
| `shape-outside: url()` | yes | yes | yes | Same origin (CORS) or it becomes a rectangle. Ignores `rotate` |
| `DeviceOrientationEvent.requestPermission` | n/a | iOS, inside a gesture, HTTPS | n/a | Denial is stored per origin and per tab |

Consequence wording the Atlas uses on each page:

- "In Firefox the motion doesn't appear and the page stays still, complete." This applies to the
  CSS-only scroll families.
- "Needs WebGPU: in Safari only from version 26 (others see the fallback)."
- "Needs a GPU with WebGL. Without it, the person sees the still version."
