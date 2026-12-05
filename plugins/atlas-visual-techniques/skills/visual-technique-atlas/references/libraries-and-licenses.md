# Libraries, tools and license traps (as of 09–11/2026)

The Atlas read each license in its primary file, took prices from the official page, and measured
weight as gzip of the jsDelivr build. Re-check anything time-sensitive before shipping.

## Free in practice

| Library | License | Weight (gzip) | Notes |
|---|---|---|---|
| three.js r186 (WebGPURenderer + TSL) | MIT | ~90 KB core; ~180–195 KB WebGL build as loaded; ~310–320 KB with WebGPU | Pin the version and read the official example from the same tag |
| OGL | Unlicense | 38.9 KB | Minimal WebGL |
| Paper Shaders (`@paper-design/shaders`) | Apache-2.0 | ~8 KB per effect | Ready-made fragment effects (metaballs, gradients) |
| Curtains.js | MIT | 26 KB | DOM-synced planes |
| regl / TWGL | MIT | 28–29 KB | Thin WebGL helpers |
| Babylon.js | Apache-2.0 | 1.85 MB full | Heavy |
| PlayCanvas engine | MIT | 631 KB | Free editor publishes without branding |
| react-three-fiber + drei | MIT | 78 KB | |
| pmndrs/postprocessing | Zlib | 115 KB | Classic WebGL post |
| three-custom-shader-material | MIT | 4.3 KB | |
| troika-three-text | MIT | 32.5 KB | SDF text in three.js; reads WOFF, not WOFF2 |
| TypeGPU | MIT | 88 KB | Software Mansion |
| use.gpu | MIT | 41 KB | |
| @chenglou/pretext | MIT | 16 KB | Text layout around shapes |
| opentype.js 2.0 | MIT | 67 KB | No default ESM export; WOFF/TTF, not WOFF2 |
| matter.js 0.20 | MIT | small | 2D physics |
| Rapier (`@dimforge/rapier3d-compat`) | Apache-2.0 | ~1.5 MB brotli (WASM in base64) | 3D physics |
| Spark 2.2 (`@sparkjsdev/spark`) | MIT | 834 KB | Gaussian splat viewer with LOD/streaming |
| GaussianSplats3D 0.4.7 | MIT | | Alternative splat viewer |
| Lenis 1.3 | MIT | 5 KB | Smooth scroll |
| Motion 13 | MIT | | |
| Howler.js | MIT | | Audio sprites |
| hls.js 1.7 | Apache-2.0 | | Adaptive video |
| Mediabunny 1.60 | MPL-2.0 | | Exact-frame decode via WebCodecs |
| @lottiefiles/dotlottie-web | MIT | 475 KB WASM (ThorVG) | lottie-web is unmaintained since 05/2025 but still plays the same JSON (62 KB gzip) |
| ImageTracer 1.2.6 | Public domain | 46 KB | Raster to SVG in a Worker |
| vtracer 0.6 | MIT | (CLI) | Use the cargo binary; the Python module segfaulted on 3.14 |
| webgl-noise | MIT | | Noise GLSL |
| Íñigo Quilez SDF functions | Free with credit | | iquilezles.org |
| Swup | MIT | | Maintained page-transition fallback (Barba is stalled) |

## License traps

- **lygia** (the most-cited GLSL function library): Prosperity Public License 3.0. Commercial use is
  allowed only for a 30-day trial, then it needs a sponsor license. Do not copy it into client work.
- **GSAP 3.13–3.15**: free, but under Webflow's own non-OSI license with a clause against competing
  visual tools.
- **Hydra** (`hydra-synth`) and **OpenSplat**: AGPL-3.0. Running the binary to *generate* assets is
  fine. Embedding the code in a network service triggers copyleft.
- **Theatre.js**: stalled since 08/2024, and the editor is AGPL.
- **Unicorn Studio**: the runtime is on GitHub but proprietary. The free tier has a visible badge.
- **Spline**: free exports carry a watermark until the Hobby plan.
- **Rive**: the runtime is MIT, but creating or exporting `.riv` needs a paid editor seat.
- **Needle Engine**: the free Hobby plan is non-commercial and branded.
- **Jitter**: the free plan exports 720p/30 fps.
- **ShaderGradient**: MIT, but pulls in three, R3F and drei as peer dependencies.

## Models (image to 3D, depth, splats, segmentation)

| Model | License | Use |
|---|---|---|
| TripoSR | MIT | Image to mesh. 3.4 s inference on Apple MPS, 4.1 GB peak. The only chain measured end to end |
| TripoSG | MIT | Runs on MPS after replacing `diso` and the hard-coded `device='cuda'`. Gives no color, so project the photo |
| PartCrafter | MIT | Generates already separated parts, good for family 02 |
| TRELLIS.2-4B | MIT weights | The Mac port depends on gated DINOv3 and RMBG-2.0. Needs 24 GB |
| SF3D | | Wants a CPU below 32 GB |
| Hunyuan3D 2 / 2.1, HunyuanWorld | Tencent license | **Excludes the EU, UK and South Korea**, and accepted per use |
| SAM 3D Objects, SAM 3 | SAM license, gated | Manual acceptance |
| Depth Anything V2 **Small** | Apache-2.0 | Runs in Python or in the browser (ONNX via transformers.js) |
| Depth Anything V2 Base/Large, DA3 Large/Giant | **CC-BY-NC-4.0** | Non-commercial only |
| Depth Anything 3 Small/Base | Apache-2.0 | Untested |
| MoGe-2 ViT-S | MIT | Metric scale, untested |
| Depth Pro, SHARP (Apple) | Research only | |
| DepthFlow | AGPL-3.0 | 2.5D video |
| Marigold | | Precise but slow (diffusion) |
| Qwen-Image-Layered | Apache-2.0 | Photo to RGBA layers, but 20 B params and 54 GB of weights |
| RMBG-1.4 / 2.0 | **Non-commercial** | Background removal |
| Apple Vision (macOS) | System API | Background removal with no download (`VNGenerateForegroundInstanceMaskRequest`) |
| OpenSplat | AGPL-3.0 | Splat training on Metal |
| Brush | Apache-2.0 | Splat training in Rust/WebGPU |
| Marble (World Labs) | Paid | Free plan generates but doesn't export. Commercial use from US$35/month |
| Lyra (NVIDIA) | | Needs CUDA |

## Fonts

- Re-read every font license inside the font file, not just the repository README. Repositories that
  claim to be free sometimes contain copied commercial fonts (Proxima Nova, Arial, Calibri, Myriad,
  SF Pro, Futura, Pangram Pangram).
- Apple system fonts such as Menlo cannot be redistributed outside macOS. Swap in an OFL monospace for
  ASCII renderers.

## Open data used in the demos

- **USDA**: public domain. **FAOSTAT**: CC BY 4.0, but it forbids use alongside commercial promotion,
  and its API now returns 401 (the bulk download still works).
- **World Bank WDI**: CC BY 4.0. Some indicators return an XML error page for year ranges, so fetch
  year by year. Responses carry a UTF-8 BOM.
- **NOAA** relief and **USGS** earthquakes (live): public. Credit each layer on the page.
