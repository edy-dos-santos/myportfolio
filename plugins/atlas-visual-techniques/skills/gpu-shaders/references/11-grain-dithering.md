# 11 · Grain, dithering and texture in a shader

**Says:** gives matter to a flat digital surface, like paper, film or print: "this was made", not
"this was generated".
**Tier:** spectacular as a full demo (~820 KB); the effect itself is one cheap shader pass.

## How it works
Post-processing in the fragment shader: temporal noise (grain), ordered threshold (Bayer), stylized
diffusion, and halftone with rotated cells.

## Recipe
1. **Grain:** add `hash(uv, time)` to luminance, with intensity from a uniform.
2. **Bayer:** compare luminance against the 8×8 matrix, with a reduced palette.
3. **Halftone:** a rotated grid with dot radius proportional to darkness.
4. Freeze the grain under reduced motion.
5. Let the cursor or scroll drive the intensity, and give the typography the same treatment.

```glsl
float bayer8(vec2 p){ ivec2 i = ivec2(mod(p, 8.0)); return texelFetch(uBayer, i, 0).r; } // 0..1
float grain = (hash(gl_FragCoord.xy + floor(uTime*24.0)) - 0.5) * uGrain;
float lum = dot(col, vec3(.299,.587,.114)) + grain;
vec3 dither = mix(uDark, uLight, step(bayer8(gl_FragCoord.xy), lum));
// halftone
vec2 r = mat2(cos(a),-sin(a),sin(a),cos(a)) * gl_FragCoord.xy / uCell;
float d = length(fract(r)-.5); float dot_ = 1.0 - smoothstep(rad-fw, rad+fw, d); // rad ∝ (1-lum)
```

## Shader plus CSS layer variant
A gray 3D scan drawn with color noise mixed into each pixel. A CSS layer above it with
`mix-blend-mode: saturation` amplifies that noise into colored stippling over gray.
- A saturation blend over **pure gray** does nothing, because there is no hue to saturate. The effect
  exists only because the shader adds color noise. With grain at 0, the CSS layer stops working.
- They are two controls: shader grain sets the stipple *density*, and CSS layer opacity sets the
  *intensity*. They compound (+6 green in the shader came out +29 after the blend), so tune them
  together against the reference.

## Pitfalls
- Animated fullscreen grain is tiring. Keep it low intensity and only on large flat areas.
- Dithering destroys small text, so keep text out of it.

## Accessibility and fallback
Freeze the grain with reduced motion. Fallback: SVG `feTurbulence` overlaid with `mix-blend-mode`.

## References
Codrops "Dithering Shader", "Squares" (animated Bayer blocks), "ASCII Logo" · Pegassi "Ascension"
(VHS grain on a 3D door, deliberately dirty) · Unbelievably Crap (colored grain on a gray scan via a
shader plus CSS saturation layer).
