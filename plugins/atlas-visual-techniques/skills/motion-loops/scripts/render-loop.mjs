#!/usr/bin/env node
// Check, still-frame and render a seamless loop page (loop.html or a copy) to H.264 MP4.
//
//   node render-loop.mjs loop.html --check                       determinism + loop seam, no video
//   node render-loop.mjs loop.html --stills look --at 0,3,6,9    PNG stills (with motion blur)
//   node render-loop.mjs loop.html --out loop.mp4                LOOP seconds, 1920x1080, 24 fps
//   node render-loop.mjs loop.html --loop bounce --tone light --width 1080 --height 1920 --out v.mp4
//   node render-loop.mjs loop.html --params "overlay=subject.png" --out comp.mp4
//   node render-loop.mjs --qa a.mp4 [b.mp4 ...]                  format + seam check of any MP4
//
// Options: --fps 24  --samples 8 (motion-blur sub-frames)  --shutter 0.5 (180°)  --ss 1 (extra supersampling; the 8 jittered samples already antialias)
//          --crf 16  --loop <id>  --tone dark|accent|light  --accent '#FF5A1F'  --params "k=v&k2=v2"
//          --alpha (transparent background -> ProRes 4444 .mov with alpha, for shape loops)
//          --root <dir> (serve a parent folder, e.g. for tile-player.html)  --all (with --check or
//          --stills: every loop the page registers)  --force  --ignore-seam
// Needs Node 18+, Playwright (with a Chromium) and ffmpeg/ffprobe on PATH.

import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const die = msg => { console.error(`render-loop: ${msg}`); process.exit(1); };

function parseArgs(argv) {
  const o = { _: [] }, flags = new Set(['check', 'force', 'qa', 'ignore-seam', 'help', 'all', 'alpha']);
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) { o._.push(a); continue; }
    const k = a.slice(2);
    if (flags.has(k)) o[k] = true; else o[k] = argv[++i];
  }
  return o;
}
const opt = parseArgs(process.argv.slice(2));
if (opt.help || !opt._.length) { console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 16).map(l => l.replace(/^\/\/ ?/, '')).join('\n')); process.exit(opt.help ? 0 : 2); }

const num = (v, d) => (v === undefined ? d : Number(v));
const FPS = num(opt.fps, 24), SAMPLES = Math.max(1, num(opt.samples, 8)), SHUTTER = num(opt.shutter, 0.5);
const SS = Math.max(1, num(opt.ss, 1)), W = num(opt.width, 1920), H = num(opt.height, 1080), CRF = String(num(opt.crf, 16));
for (const tool of ['ffmpeg', 'ffprobe']) if (spawnSync(tool, ['-version']).status !== 0) die(`${tool} not found on PATH`);

// ---------------------------------------------------------------- MP4 QA (no browser needed)
function probe(file) {
  const r = spawnSync('ffprobe', ['-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
    'stream=width,height,r_frame_rate,nb_read_frames,pix_fmt,color_range,color_space,color_primaries,color_transfer:format=duration,bit_rate', '-of', 'json', file], { encoding: 'utf8' });
  if (r.status !== 0) die(`ffprobe failed on ${file}: ${r.stderr}`);
  const j = JSON.parse(r.stdout); return { s: j.streams[0], f: j.format };
}
function greyFrames(file, w = 160) {               // every frame, small and grey, as Uint8Arrays
  const { s } = probe(file), h = Math.max(2, Math.round(w * s.height / s.width / 2) * 2);
  const r = spawnSync('ffmpeg', ['-v', 'error', '-i', file, '-vf', `scale=${w}:${h},format=gray`, '-f', 'rawvideo', '-'], { maxBuffer: 1 << 30 });
  if (r.status !== 0) die(`ffmpeg could not decode ${file}`);
  const n = w * h, out = [];
  for (let i = 0; i + n <= r.stdout.length; i += n) out.push(r.stdout.subarray(i, i + n));
  return out;
}
const meanDiff = (a, b) => { let d = 0; for (let i = 0; i < a.length; i++) d += Math.abs(a[i] - b[i]); return d / a.length; };
const median = xs => { const s = [...xs].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };

function qa(file) {
  const { s, f } = probe(file), fr = greyFrames(file);
  if (fr.length < 4) die(`${file}: too few frames`);
  const steps = fr.map((x, i) => meanDiff(x, fr[(i + 1) % fr.length]));   // last entry = last -> first (the seam)
  const seam = steps[steps.length - 1], inner = steps.slice(0, -1);
  const near = [...inner.slice(0, 3), ...inner.slice(-3)];
  const ref = Math.max(...near, median(inner), 0.3);
  const jumps = inner.map((v, i) => [v, i]).filter(([v, i]) => v > 4 * Math.max(0.3, median(inner.slice(Math.max(0, i - 6), i + 7)))).length;
  const ok = seam / ref < 2;
  const tagged = [s.color_space, s.color_primaries, s.color_transfer].every(v => v && v !== 'unknown');
  console.log(`${path.basename(file)}: ${s.width}x${s.height} ${s.r_frame_rate} fps, ${s.nb_read_frames} frames, ` +
    `${Number(f.duration).toFixed(2)} s, ${s.pix_fmt} ${s.color_space || '?'} ${s.color_range || '?'}, ` +
    `${(Number(f.bit_rate) / 1e6).toFixed(1)} Mbps · seam step ${seam.toFixed(2)} vs ${ref.toFixed(2)} around it · ` +
    `${jumps} single-frame jump(s) inside -> ${!ok ? 'CHECK SEAM' : jumps ? 'CHECK JUMPS' : !tagged ? 'UNTAGGED COLOR' : 'ok'}`);
  return ok && !jumps && tagged;
}
if (opt.qa) { let all = true; for (const f of opt._) all = qa(path.resolve(f)) && all; process.exit(all ? 0 : 1); }

// ---------------------------------------------------------------- page
const input = path.resolve(opt._[0]);
if (!fs.existsSync(input)) die(`no such file ${input}`);
function loadPlaywright() {                         // from the script's folder, then the working folder
  for (const base of [import.meta.url, path.join(process.cwd(), 'x.js')]) {
    try { return createRequire(base)('playwright'); } catch {}
  }
  die('Playwright not found. Run `npm install playwright` (and `npx playwright install chromium`) here.');
}
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json' };
function serve(root) {                              // local http, so overlay images don't taint the canvas
  const server = http.createServer((req, res) => {
    const file = path.resolve(root, '.' + decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}
const { chromium } = loadPlaywright();
const root = path.resolve(opt.root || path.dirname(input));
if (!input.startsWith(root + path.sep)) die(`${input} is not inside --root ${root}`);
const server = await serve(root);
const base = `http://127.0.0.1:${server.address().port}/` + path.relative(root, input).split(path.sep).map(encodeURIComponent).join('/');
const q = new URLSearchParams(opt.params ? opt.params.replace(/^[?&]/, '') : '');
if (opt.loop) q.set('loop', opt.loop);
if (opt.tone) q.set('tone', opt.tone);
if (opt.accent) q.set('accent', opt.accent);
if (opt.alpha) q.set('alpha', '');
let browser;
try { browser = await chromium.launch(); } catch { browser = await chromium.launch({ channel: 'chrome' }); }
const done = code => { browser.close(); server.close(); process.exit(code); };

async function open(w, h, ss) {
  const page = await browser.newPage({ viewport: { width: Math.min(w, 1920), height: Math.min(h, 1920) } });
  const errors = []; page.on('pageerror', e => errors.push(e.message));
  const qq = new URLSearchParams(q); qq.set('render', ''); qq.set('w', w); qq.set('h', h); qq.set('ss', ss);
  await page.goto(`${base}?${qq}`);
  await page.waitForFunction(() => window.__ready || window.__error, null, { timeout: 30000 }).catch(() => {});
  const err = await page.evaluate(() => window.__error);
  if (err || errors.length) { console.error(err || errors.join('\n')); done(1); }
  return page;
}
const infoPage = await open(64, 36, 1);
const info = await infoPage.evaluate(() => window.__loop);
await infoPage.close();
const LOOP = info.loop;
console.log(`${info.name} (${info.id}, ${info.kind}) · loop ${LOOP} s${info.overlay ? ' · with overlay' : ''}`);

// ---------------------------------------------------------------- determinism and seam (small, sharp frames)
async function checkPage() {
  const w = 320, h = Math.max(2, Math.round(w * H / W));
  const page = await open(w, h, 1);
  const r = await page.evaluate(({ fps, loop }) => {
    const c = document.getElementById('out'), x = c.getContext('2d', { willReadFrequently: true });
    const grab = (t, wrap = true) => { window.__frame(t, fps, 1, 0.5, wrap); return x.getImageData(0, 0, c.width, c.height).data.slice(); };
    const diff = (a, b) => { let d = 0; for (let i = 0; i < a.length; i += 4) d += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]); return d / (a.length / 4) / 3; };
    const t1 = loop * 0.2873;
    const determinism = diff(grab(t1), grab(t1));
    const closes = diff(grab(loop, false), grab(0, false));      // the frame AT 12 s vs at 0 s, no wrap
    const dt = 1 / fps;
    const seam = diff(grab(loop - dt), grab(0));
    const around = [diff(grab(loop - 2 * dt), grab(loop - dt)), diff(grab(0), grab(dt))];
    const elsewhere = [];                                          // steps at 12 spread moments: typical motion
    for (let i = 0; i < 12; i++) { const t = loop * (i + 0.5) / 12; elsewhere.push(diff(grab(t), grab(t + dt))); }
    return { determinism, closes, seam, around, elsewhere };
  }, { fps: FPS, loop: LOOP });
  await page.close();
  const ref = Math.max(...r.around, Math.max(...r.elsewhere), 0.5);
  const closesOk = r.closes < 0.5, stepOk = r.seam / ref < 2;
  const verdict = r.determinism !== 0 ? 'NOT DETERMINISTIC' : closesOk && stepOk ? 'PASS' : 'SEAM JUMP';
  console.log(`check: same t twice differs by ${r.determinism.toFixed(3)} · frame at ${LOOP} s vs 0 s: ${r.closes.toFixed(3)} · ` +
    `seam step ${r.seam.toFixed(2)} vs ${r.around.map(v => v.toFixed(2)).join('/')} beside it, up to ${Math.max(...r.elsewhere).toFixed(2)} elsewhere -> ${verdict}`);
  if (verdict === 'SEAM JUMP') console.log('  a period does not divide the loop, a scroll is not a whole repeat, or a cycle does not end where it starts');
  if (verdict === 'NOT DETERMINISTIC') console.log('  Math.random, Date/performance.now or state carried between frames');
  return verdict === 'PASS' || (r.determinism === 0 && opt['ignore-seam']);
}

if (opt.all && opt.check) {                       // every registered loop, one browser
  const failed = [];
  for (const id of info.ids || [info.id]) {
    q.set('loop', id); process.stdout.write(`${id}: `);
    if (!(await checkPage())) failed.push(id);
  }
  console.log(`${(info.ids || [info.id]).length - failed.length}/${(info.ids || [info.id]).length} PASS${failed.length ? ' · failed: ' + failed.join(', ') : ''}`);
  done(failed.length ? 1 : 0);
}
const pass = opt.all ? true : await checkPage();
if (opt.check) done(pass ? 0 : 1);

// ---------------------------------------------------------------- stills
const grabPNG = (page, t) => page.evaluate(({ t, fps, samples, shutter }) => {
  window.__frame(t, fps, samples, shutter); return document.getElementById('out').toDataURL('image/png').split(',')[1];
}, { t, fps: FPS, samples: SAMPLES, shutter: SHUTTER });

if (opt.stills) {
  const dir = path.resolve(opt.stills); fs.mkdirSync(dir, { recursive: true });
  const at = (opt.at || '0,3,6,9').split(',').map(Number);
  for (const id of opt.all ? info.ids || [info.id] : [info.id]) {
    if (opt.all) q.set('loop', id);
    const page = await open(W, H, SS);
    for (const t of at) {
      const f = path.join(dir, `${id}-t${t.toFixed(2).padStart(5, '0')}.png`);
      if (fs.existsSync(f) && !opt.force) die(`${f} exists (use --force)`);
      fs.writeFileSync(f, Buffer.from(await grabPNG(page, t), 'base64')); console.log(f);
    }
    await page.close();
  }
  if (!opt.out || opt.all) done(0);
}

// ---------------------------------------------------------------- video
if (!opt.out) die('nothing to do: pass --check, --stills <dir> or --out <file.mp4>');
if (!pass) { console.error('render-loop: refusing to encode a loop that does not PASS (see --ignore-seam)'); done(1); }
const outFile = path.resolve(opt.out);
if (fs.existsSync(outFile) && !opt.force) die(`${outFile} exists (use --force)`);
const seconds = num(opt.seconds, LOOP), n = Math.round(seconds * FPS);
const page = await open(W, H, SS);
const TAGS = 'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv';
const enc = opt.alpha
  ? ['-vf', `scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le,${TAGS}`,
     '-c:v', 'prores_ks', '-profile:v', '4444', '-alpha_bits', '16', '-vendor', 'apl0', '-qscale:v', String(num(opt.qscale, 6))]
  : ['-vf', `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,${TAGS}`,
     '-c:v', 'libx264', '-preset', 'slow', '-crf', CRF, '-profile:v', 'high', '-tune', 'animation', '-movflags', '+faststart'];
if (opt.alpha && !/\.mov$/i.test(outFile)) die('--alpha writes ProRes 4444: use a .mov output name');
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
  ...enc, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
  '-an', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let i = 0; i < n; i++) {
  const buf = Buffer.from(await grabPNG(page, i / FPS), 'base64');
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (i % FPS === 0) process.stdout.write(`\r${i}/${n} frames · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
ff.stdin.end();
const code = await new Promise(r => ff.on('close', r));
process.stdout.write(`\r${n}/${n} frames · ${((Date.now() - t0) / 1000).toFixed(0)} s\n`);
if (code !== 0) die('ffmpeg failed');
console.log(outFile);
const ok = seconds === LOOP ? qa(outFile) : true;
done(ok ? 0 : 1);
