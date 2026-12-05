# 43 · Sound tied to interaction

**Says:** sound gives weight and presence to what happens on screen. Used with consent, it makes the
experience memorable.
**Tier:** strong · ~350 KB (short clips are tens of KB; tracks are MB) · drains battery while
running.

## How it works
An audio state machine (Howler.js or Web Audio) fired by **the same events as the animation**. Never
autoplay with sound.

## Recipe
1. An entry button: "with sound / in silence". Consent is part of the design.
2. **One audio sprite** with the short clips (hover, focus, click, break).
3. Tie volume or filter to scroll or cursor speed.
4. Generative variant (demo): 5,000 points follow a rotated noise field colored from the photo's own
   palette. On click, a Web Audio soundscape (oscillators, filtered noise, pentatonic notes) is
   **analysed in real time** (`AnalyserNode`), and its energy feeds back into the field's speed and
   rotation.

```js
const ctx = new AudioContext();                         // create/resume only inside a user gesture
const an = ctx.createAnalyser(); an.fftSize = 256; master.connect(an).connect(ctx.destination);
const bins = new Uint8Array(an.frequencyBinCount);
function energy(){ an.getByteFrequencyData(bins); return bins.reduce((a,b)=>a+b,0) / (bins.length*255); }
const penta = [0,2,4,7,9].map(s => 220 * 2 ** (s/12));  // notes that never clash
```

## Pitfalls
- Browsers block audio without a user gesture, so create or resume the `AudioContext` in the click.
- Sound without a visible mute control makes people leave.

## Accessibility
Silent by default, mute always visible, and no information carried only by sound.

## References
Byotōne (explicit entry choice: with sound or silent) · Resn (a track per work category; the cursor
becomes a playback control, Howler with more than 20 files) · Lusion (sounds per interaction state in
OGG) · Codrops "WebGL Xylophone" · Chrome Music Lab (Tone.js) · Patatap (every key fires a sound and a
shape).
