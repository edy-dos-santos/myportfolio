---
name: scroll-narrative-interaction
description: Time-based, scroll-driven and interactive web storytelling. Covers pinned scrollytelling with CSS view-timeline and animation-range (GSAP ScrollTrigger fallback driving the same keyframes), scroll-driven data journalism, camera rails, frame sequences versus scroll-scrubbed or triggered video (alpha video, WebCodecs exact frame, HLS), cursor and physics interaction (Rapier, matter.js), live 3D data spaces, sound with Web Audio or Howler, real 3D terrain with live public data, Lottie written by code with dotLottie state machines, gyroscope tilt with permission handling, and isometric living worlds with characters as state machines.
---

# Time, scroll and narrative (Atlas group 4: families 39–47)

The reader controls time. These families decide **what scroll, cursor, tilt and sound drive**, and
how to keep it reversible, honest and accessible.

| # | File | Message |
|---|---|---|
| 39 | `references/39-pin-and-scrub.md` | The reader controls time and can go back |
| 40 | `references/40-frame-sequence-video.md` | The product as a film the visitor drives |
| 41 | `references/41-cursor-physics.md` | "Look" becomes "grab" |
| 42 | `references/42-live-data-spaces.md` | Position is the information |
| 43 | `references/43-sound.md` | Presence and memory, with consent |
| 44 | `references/44-real-terrain-live-data.md` | A real place with what's happening now |
| 45 | `references/45-lottie-by-agent.md` | Studio motion for a brand pictogram in a few KB |
| 46 | `references/46-device-tilt-gyroscope.md` | A physical gesture almost no site uses |
| 47 | `references/47-living-world-characters.md` | Who's idle, walking or carrying weight, without numbers |

## Ground rules for this group

- **One choreography.** Write the animation once, in CSS `@keyframes` on a view-timeline, and let the
  fallback (GSAP) drive *those same* animations. Never keep two versions.
- **Pin with `position: sticky`.** Apple's current pages pin with sticky (9–12 rules per page) and
  play one video per section on viewport entry, with no canvas frame sequences.
- **Never put content behind physics, sound or a game.** Six award sites put a gate before content.
  If the brief wants one, offer a skip.
- **Every input has an equivalent.** Cursor ↔ touch ↔ tilt ↔ keyboard ↔ scroll. Sensors are never the
  only way to reach information.
- **Live data needs a "no data right now" state per layer** and a visible source credit. Without it
  the visitor asks "is this real or decorative?", which kills credibility.
- **Audio is silent by default**, with a visible mute control and nothing conveyed only by sound.

Apply `visual-technique-atlas/references/shared-patterns.md`.
