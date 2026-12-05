---
name: visual-technique-atlas
description: Choose and plan an advanced web visual technique by what it should communicate, then hand off to the right group skill. Use when someone wants a page, landing, portfolio, editorial story, product page or art piece to feel premium, award-level, "Awwwards-style", immersive or experimental; asks "what effect should I use", "how do studios do X", or wants a WebGL, WebGPU, shader, scroll-driven, kinetic-type, 3D-from-photo or generative-print treatment, or a seamless motion loop for video. Covers 58 technique families plus seamless code-drawn motion loops, with weight tiers, fallbacks and licensing traps.
---

# Visual technique atlas (router)

This plugin turns the *Atlas de técnicas visuais* study (design.farolia.org, 11/2026) into working
knowledge. The study read 232 award-winning and studio sites in their code, cited 176 examples, and built
77 working demos for 58 technique families. Each family was measured for weight, frame rate at
1440×900 and 390×844, accessibility and fallback.

The atlas starts from the message, not the effect. Every family says **what it does for the
message** ("says *this exists and has a body*", "says *come in here*"). Pick by that first.

## Workflow

1. **Name the message.** Write one sentence about what the visitor should feel or understand. Then
   match it to a family in `references/catalog.md`, which is indexed by message and by group.
2. **Check the budget before choosing.** Each family has a tier:
   - **light**: CSS/SVG/DOM, usually < 400 KB, works only while the visitor scrolls or moves, no GPU needed.
   - **strong**: canvas or WebGL in moderate amounts, 0.3–1.5 MB, works only during interaction.
   - **spectacular**: continuous GPU work, needs WebGL or WebGPU, drains battery while open, and needs a static fallback.

   Pick the lightest tier that carries the message. Apple's current product pages use sticky pins,
   videos triggered per section and `backdrop-filter`, with no canvas frame sequences and no WebGL in
   the main document. That is often enough.
3. **Load the group skill and the family file.** Each group skill has one reference file per family:
   message, how it works, stack, recipe, pitfalls, measured budget, accessibility and fallback, when
   not to use, and references.

   | Group | Skill | Families |
   |---|---|---|
   | Image, volume and depth | `image-depth-3d` | 01–07 |
   | GPU in the browser | `gpu-shaders` | 08–27 |
   | Type, page and transparency | `typography-layout` | 28–38 |
   | Time, scroll and narrative | `scroll-narrative-interaction` | 39–47 |
   | Art with what we have (print, glitch, collage) | `generative-print-art` | 48–58 |
   | Motion for video (added from Scenario's Motion Loops) | `motion-loops` | 59 |
4. **Apply the shared engineering contract** in `references/shared-patterns.md` to every build. It
   covers drawing only on change, a pure `render(p)`, the fallback ladder, reduced motion, DPR caps,
   mobile layout, contrast, and how to measure. These rules repeat in almost every family's pitfalls,
   and they separate a demo from a shippable page.
5. **Check licenses** in `references/libraries-and-licenses.md` before adding a library or model.
   Several popular choices are not free for commercial use: lygia, Depth Anything Large, GSAP's
   own license, AGPL tools, gated or Tencent model licenses, and free tiers that add a watermark.
6. **Check browser support** in `references/browser-support.md`. Firefox has no stable
   `animation-timeline`, cross-document View Transitions are Chromium and Safari only, and WebGPU
   needs Safari 26.
7. **Measure and state the consequences** in plain words on delivery: weight, frame rate on desktop
   and mobile, whether it drains battery while idle, and what people without WebGL, WebGPU or motion
   see. Use the measurement recipe in `shared-patterns.md`.

## Ground rules

- Real text stays in the DOM. Canvas is `aria-hidden`, the photo stays as an `<img>` underneath, and
  data always has an equivalent table.
- Never apply an effect to the reading layer: no post-processing on body text, no dithering on small
  type, and no glass over paragraphs.
- No gate (sound, click or game) in front of content unless the brief explicitly wants one. Six of the
  premium sites read put a gate before content. It is a choice, not a default.
- Effects must be discoverable. If an effect needs the cursor, give it a touch, tilt or scroll
  equivalent, and a "ghost cursor" demo gesture that stops on the first real input.
- Make on-page claims match the code. If the page says "runs only on the compositor" or "every phone
  has a gyroscope", verify it against the code and the spec.
