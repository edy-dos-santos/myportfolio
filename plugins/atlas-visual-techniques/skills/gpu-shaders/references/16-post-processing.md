# 16 · Post-processing: bloom, depth of field, chromatic aberration, grain

**Says:** it makes a render look photographed: light that leaks, focus that chooses, lens fringe,
grain. It says "look here", but only in small doses.
**Tier:** spectacular · ~347 KB (page 28 KB + three.js WebGPU with post nodes ~320 KB) · WebGPU (40 fps
on mobile layout).

## How it works
Render the scene to a texture (`pass(scene, camera)`), then run it through a node chain: `bloom()`,
DOF, `chromaticAberration()`, grain. The result goes to the screen through `RenderPipeline` (r186).

```js
import { pass, uniform, vec2 } from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { chromaticAberration } from 'three/addons/tsl/display/ChromaticAberrationNode.js';
const scenePass = pass(scene, camera);
const color = scenePass.getTextureNode();
const withBloom = color.add(bloom(color, 1.0 /*strength*/, 0.4 /*radius*/, 0.22 /*threshold*/));
const ca = chromaticAberration(withBloom, uniform(0.3), uniform(new THREE.Vector2(.5,.5)) /*center*/, uniform(1));
const pipeline = new THREE.RenderPipeline(renderer);   // r186 name (was PostProcessing)
pipeline.outputNode = ca;   // to really save GPU time, swap outputNode — don't multiply by 0
renderer.setAnimationLoop(() => pipeline.render());
```

## Recipe
1. `const sc = pass(scene, camera); out = sc.add(bloom(sc, strength, radius, threshold))`.
2. DOF reads depth from the same pass (`sc.getViewZNode()`), and the focus can be animated. Raycast a
   tap to move the focus.
3. Chromatic aberration and grain go last, and stay subtle.
4. **Measure each effect alone.** Bloom and DOF are the expensive ones.
5. Expose doses as uniforms (none, a little, too much) with no recompile.

## Pitfalls
- Bloom without a threshold washes out the whole image. Even "too much" should stay readable: strength
  1.5 with threshold 0.22, not 2.4 with 0.12, which erases the scene.
- Strong chromatic aberration looks like a defect, not a lens. Around the example's 1.2 it makes halos
  in dark scenes, and 0.3 is enough.
- `chromaticAberration(node, strength, null, scale)` breaks TSL compilation in r186 ("Cannot read
  properties of null (reading build)"). Pass the center as `uniform(new Vector2(.5,.5))`.
- r186 `dof()` spreads blur in a dense field. The demo instead used **two `gaussianBlur` passes at
  half resolution, mixed by circle of confusion**.
- `film()` uses global time, which doesn't stop under reduced motion. Write grain in its own node.
- Each pass is a fullscreen read and write. On mobile, cut to half resolution.
- Multiplying an effect by a zero uniform doesn't give GPU time back. Change `outputNode`.
- Transmission glass in a dark scene becomes invisible (just a rim). Wood grain stretched in the wrong
  direction reads as rippled water: stretch along the view direction (z).

## Budget (measured)
Uncapped: the raw scene takes 0.9 ms and the full chain 1.9 ms per frame at 1440, versus 0.4 and
1.3 ms at 390.

## Accessibility
Stop animated grain and oscillating chromatic aberration under reduced motion. **Never post-process
the reading layer** (text and UI).

## References
three.js examples "Bloom (Primary Ion Drive)", "Depth of Field", "Chromatic Aberration", "Retro/CRT"
(CRT.js: scanlines, vignette, bleed, barrel) · pmndrs/postprocessing 6.39 for classic WebGL (Zlib) ·
Maxime Heckel "Post-Processing Shaders as a Creative Medium" (ASCII renderer) · guillaumezhu.com
(grain as brand texture over flat gradients).
