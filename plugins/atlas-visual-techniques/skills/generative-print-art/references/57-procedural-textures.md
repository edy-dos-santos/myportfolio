# 57 · Procedural textures (paper, concrete, wood)

**Says:** backgrounds and supports for collages and mockups generated from noise, without
photographing any real surface.
**Tier:** strong · **21 KB** live demo (HTML only, no image, no library) · WebGL2 · a frame up to
1400² in < 1 ms, only when a control changes · a 2048² PNG in ~0.5 s.

Implemented offline in `scripts/treatments.py --textures` (seamless).

## How it works
Fractal **value noise** (octaves of a random grid upscaled by bicubic zoom, with no Perlin library) for
three materials:
- **Paper:** two noise scales (6 px and 40 px) mixed 60/40, applied as a subtle variation on the paper
  tone.
- **Concrete:** four octaves at decreasing scales, plus pores (threshold on fine noise) and stains
  (threshold on very smooth noise).
- **Wood:** concentric rings deformed by noise (`sin` of position plus noise), plus fiber (fine noise
  blurred along the grain).

The live version exposes every parameter (scale, grain, fiber, stains, octaves, pores, rings,
deformation, knots, relief, tone), prints the recipe with the current numbers, tiles 3×3 to prove it's
seamless, re-seeds and exports PNG.

## Pitfalls
- **To tile seamlessly**, each octave must have an integer scale and the hash grid must wrap with
  `mod(i, period)`. A wood knot needs a wrapped distance (`d − floor(d + 0.5)`).
- Pores by thresholding value noise come out square. Per-cell discs (simple Worley) come out round,
  like mold bubbles.
- Strong relief on paper looks crumpled. Paper wants low relief and cloud-like formation in **color**,
  not height.
- Wood rings with high-frequency deformation in y look like water ripples. The useful deformation is
  slow, stronger in x, and ring width must vary.
- `readPixels` returns rows bottom-up, so flip when copying to a canvas.

```glsl
float hash(vec2 i, float per){ i = mod(i, per); return fract(sin(dot(i, vec2(127.1,311.7))) * 43758.5453); }
float vnoise(vec2 p, float per){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.-2.*f);
  return mix(mix(hash(i,per), hash(i+vec2(1,0),per), u.x), mix(hash(i+vec2(0,1),per), hash(i+1.,per), u.x), u.y); }
float fbm(vec2 uv, float base, int oct){ float s = 0., a = .5, per = base;
  for (int o = 0; o < 8; o++){ if (o >= oct) break; s += a * vnoise(uv * per, per); per *= 2.; a *= .5; } return s; }
// uv in [0,1) → seamless because every octave's period is an integer multiple of the tile
```

## Accessibility
Static images, repeatable as backgrounds.
