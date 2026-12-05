# 58 · Art direction when commissioning images (from an image generator)

**Says:** the same generator that makes the photo can also make the treatment, if asked like a
designer. The difference between a one-line request and a full direction shows on the first try.
**Tier:** light (process, not runtime) · ~56–62 s per generated image in the Atlas setup.

## What the Atlas found
- **One line** ("Portrait of a cocoa farmer from Bahia") returned the category's typical portrait:
  headscarf, smile, cocoa in hand, forest behind, 2:3 format.
- **A full direction** (Rembrandt lighting, 85 mm f/4 lens, plain background, 4:5 framing, explicit
  prohibitions) returned what was asked, except that it **ignored "no fill light"**: the shadow side came
  out more open than requested. Not every lighting instruction is obeyed to the letter.
- **Illustration from a photo:** attaching the forest photo as reference and asking to redo the *same*
  composition as a two-color cordel woodcut, describing the craft rather than an artist's name (gouge
  cuts, knife hatching, misregistration of 2–3 mm), worked.

## Recipe
1. Write the direction in full: **subject; light (source, angle, hardness); lens and camera;
   background; framing and aspect ratio; color; and a list of prohibitions** (text, jewelry, frame,
   vintage filter).
2. **For a series:** pass the approved image as a reference (an "anchor"), and repeat word for word what
   must not change (light, background, color, lens, fabric). There is often no seed parameter, so
   continuity depends only on the anchor image and the repeated text block.
3. **For illustration or engraving from a photo:** attach the photo as reference and describe the
   **craft** (cut, hatching, misregistration), not an artist's name.
4. **Verify the file exists** where the tool said it saved it before accepting. Never trust what the
   model *says* it saved.
5. Compare against a scripted treatment (family 49). The scripted linocut took 4.1 s and is
   reproducible, while the generated woodcut took 62 s and isn't.

```
Subject: portrait of a cocoa farmer, 50s, hands holding an opened pod at chest height.
Light: single window light camera-left at 45°, Rembrandt triangle on the shadow cheek, hard edge, NO fill.
Camera: 85 mm, f/4, eye level, 4:5 vertical, head and hands in frame.
Background: plain warm grey wall, no forest, no props.
Color: natural, low saturation, warm highlights, neutral shadows.
Do not include: text, logos, jewellery, frames, vintage filters, smiling-at-camera pose.
```

## Pitfalls
- Tools that take image arguments may **swallow everything after the image flag** on the command line,
  so put the prompt text *before* the `-i` images.
- Respect the tool's concurrency limits (the Atlas ran at most two generations at once).
- Side-by-side portrait images at half width are 1,000 px tall and push captions off screen. Cap
  height at 74svh and pin the phrase panel beside them.
- Keep markers between 6% and 94% so the photo's overflow doesn't clip them.
- Check verdict colors for contrast (`#1c4f2c` passed on a bluish highlight).

## Demo idea (one line versus a direction)
Show three pairs of already generated images with their prompts: one-line versus full direction,
anchor versus the next in the series, and commissioned woodcut versus scripted linocut. **Each phrase
of the prompt is a button** that marks on the image where it shows up, what came without it, and
whether it was followed fully or only in part.
