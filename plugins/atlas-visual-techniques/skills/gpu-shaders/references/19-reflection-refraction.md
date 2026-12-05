# 19 · Physically correct reflection and refraction

**Says:** glass that distorts what's behind it, a floor that mirrors, light dancing on the bottom. The
object gains the presence of something real and expensive.
**Tier:** spectacular · ~215 KB (HTML 16 KB gzip + three.js 194 KB + Reflector 3 KB, no images) ·
WebGL. Transmission and planar reflection each cost an extra render of the scene.

## How it works
`MeshPhysicalMaterial` with `transmission`, `ior`, `thickness` and an HDR environment. Planar
reflection uses the TSL `reflector` node or `Reflector` with blur and Fresnel. Caustics come from the
surface normals, by tracing rays in the vertex shader. A traced gem uses total internal reflection
plus per-channel dispersion in the fragment shader.

## Recipe (jewelry studio demo)
1. **An environment map (HDR or UltraHDR) is mandatory.** Glass with nothing to refract is gray.
2. Sphere: `transmission:1, roughness:.05, ior:1.5, thickness:…`. Here scroll drives IOR from 1.00 to
   2.42 (diamond).
3. A 73-facet brilliant traced in the fragment shader: store the facet planes in a `DataTexture` and
   read them with `texelFetch`. Indexed uniform arrays inside the loop were slow on ANGLE/Metal.
4. Tabletop `Reflector` with blur and Fresnel, so it doesn't look like a perfect mirror.
5. Caustics: 290k rays per frame traced in the vertex shader (151k on mobile), splatted additively.
6. Adaptive resolution: at DPR 2 the close-up gem plus caustics fell to ~48 fps, and the scaler
   dropped to DPR 1.25 to return to 60.

## Pitfalls
- Transmission re-renders the scene behind, doubling the cost.
- Chromatic dispersion (rainbow) multiplies samples, so use it sparingly.
- `Reflector` also re-renders the reflection *inside* the `MeshPhysicalMaterial` transmission pass.
  Disable its `onBeforeRender` when the target isn't the screen.
- At IOR 1.00 the sphere's caustic becomes a grainy disc: Monte Carlo noise shows when there's no
  concentration of light.
- Neighboring sticky cards are on screen together, and the 3D object invades the text during the
  handoff. Derive each card's opacity from its position, and change the camera framing only after the
  card has left.
- A big object in close-up covers the heading even with the camera offset. Use a per-chapter lateral
  `setViewOffset` and its own pull-back on mobile, checked chapter by chapter.
- Don't `throw` to abort the module when there's no WebGL. Wrap the code in `async function start()`.

## Budget (measured)
4 passes per frame. 60 fps at 1440×900 with 290k rays, and 60 fps at 390×844 DPR 1.5 with 151k.

## Accessibility and fallback
Decorative. Static image without WebGL.

## References
three.js "Materials Transmission", "Reflection (planar, node-based)" · drei `MeshTransmissionMaterial`
for R3F · Maxime Heckel "Caustics in WebGL" · Codrops "Vortex in Glass Sphere".
