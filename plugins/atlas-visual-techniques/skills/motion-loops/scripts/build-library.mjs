#!/usr/bin/env node
// Build a video-editor library from the reference loops: every loop x tone x size, rendered with
// render-loop.mjs (seam-checked, motion-blurred), filed in folders that become bins when the top
// folder is dragged into DaVinci Resolve's Media Pool (or imported into Premiere / Final Cut).
//
//   node build-library.mjs <out-dir>                         all 80 loops x 3 tones x 16:9 + 9:16
//   node build-library.mjs <out-dir> --tones dark --sizes 16x9 --only bg.moire,sh.bounce-drop
//   node build-library.mjs <out-dir> --jobs 4                parallel renders (default: CPUs / 2)
//   node build-library.mjs <out-dir> --opaque-shapes         shapes as MP4 on their background
//
// Backgrounds -> H.264 MP4 (BT.709). Shape animations -> ProRes 4444 .mov with alpha, so they sit
// over footage. Re-running skips clips that already exist, so an interrupted build resumes.
// Writes README.txt, library.csv (one row per clip, importable as Resolve clip metadata) and
// index.html (a browsable poster wall). Needs what render-loop.mjs needs: Node 18+, Playwright
// with Chromium, ffmpeg and ffprobe.

import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const skill = path.resolve(here, '..');
const args = process.argv.slice(2);
const opt = { _: [] };
for (let i = 0; i < args.length; i++) {
  if (!args[i].startsWith('--')) opt._.push(args[i]);
  else if (['opaque-shapes', 'posters-only', 'help'].includes(args[i].slice(2))) opt[args[i].slice(2)] = true;
  else opt[args[i].slice(2)] = args[++i];
}
if (opt.help || !opt._[0]) { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 17).map(l => l.replace(/^\/\/ ?/, '')).join('\n')); process.exit(opt.help ? 0 : 2); }

const OUT = path.resolve(opt._[0]);
const TONES = (opt.tones || 'dark,accent,light').split(',');
const SIZES = { '16x9': [1920, 1080], '9x16': [1080, 1920], '1x1': [1080, 1080], '4k': [3840, 2160] };
const sizes = (opt.sizes || '16x9,9x16').split(',');
for (const s of sizes) if (!SIZES[s]) { console.error(`unknown size ${s}; use ${Object.keys(SIZES).join(', ')}`); process.exit(2); }
const JOBS = Math.max(1, Number(opt.jobs) || Math.floor(os.cpus().length / 2) || 1);
const index = JSON.parse(fs.readFileSync(path.join(skill, 'reference-loops', 'index.json'), 'utf8')).loops;
const only = opt.only ? new Set(opt.only.split(',')) : null;
const loops = index.filter(l => !only || only.has(l.id));
const safe = s => s.replace(/[<>:"/\\|?*]+/g, '-').replace(/\s+/g, ' ').trim();
const toneWord = { dark: 'Dark', accent: 'Accent', light: 'Light' };

const jobs = [];
for (const size of sizes) for (const l of loops) for (const tone of TONES) {
  const shape = l.kind === 'shape', alpha = shape && !opt['opaque-shapes'];
  const pack = shape ? (alpha ? 'Shapes (transparent)' : 'Shapes') : 'Backgrounds';
  const code = `${shape ? 'SH' : 'BG'}${String(l.position.number).padStart(2, '0')}`;
  const file = `${code} ${safe(l.name)} - ${toneWord[tone]} - ${size}.${alpha ? 'mov' : 'mp4'}`;
  jobs.push({ l, tone, size, alpha, rel: path.join(size, pack, safe(l.position.page), file) });
}
fs.mkdirSync(OUT, { recursive: true });
const log = fs.createWriteStream(path.join(OUT, '_build.log'), { flags: 'a' });
const say = m => { console.log(m); log.write(m + '\n'); };

const run = (argv) => new Promise(res => {
  const p = spawn(process.execPath, [path.join(here, 'render-loop.mjs'), ...argv], { cwd: skill });
  let tail = ''; const keep = d => { tail = (tail + d).slice(-600); };
  p.stdout.on('data', keep); p.stderr.on('data', keep);
  p.on('close', code => res({ code, tail }));
});
const common = j => ['scripts/tile-player.html', '--root', '.', '--loop', j.l.id, '--tone', j.tone, '--accent', j.l.accent];

async function pool(items, worker) {
  let next = 0, done = 0; const t0 = Date.now();
  await Promise.all(Array.from({ length: Math.min(JOBS, items.length) }, async () => {
    while (next < items.length) {
      const i = next++; await worker(items[i]); done++;
      const el = (Date.now() - t0) / 1000, eta = el / done * (items.length - done);
      process.stdout.write(`\r${done}/${items.length} · ${Math.round(el / 60)} min elapsed · ~${Math.round(eta / 60)} min left   `);
    }
  }));
  process.stdout.write('\n');
}

// 0 · transparent shapes: with no background, Accent and Light differ only in the second colour,
//     which many shapes never use. Compare small stills and skip Light when it would be identical.
const dupes = new Set();
if (TONES.includes('accent') && TONES.includes('light') && !opt['opaque-shapes']) {
  const probe = path.join(OUT, '_probe');
  const shapes = loops.filter(l => l.kind === 'shape');
  const cacheFile = path.join(OUT, '_probe', 'same.json');
  const cache = fs.existsSync(cacheFile) ? JSON.parse(fs.readFileSync(cacheFile, 'utf8')) : {};
  await pool(shapes.filter(l => !(l.id in cache)), async l => {
    const shot = async tone => {
      const dir = path.join(probe, tone);
      await run([...common({ l, tone }), '--alpha', '--samples', '1', '--width', '384', '--height', '216', '--stills', dir, '--at', '1.3,4.7,8.9', '--force']);
      return ['01.30', '04.70', '08.90'].map(t => { const f = path.join(dir, `${l.id}-t${t}.png`); return fs.existsSync(f) ? fs.readFileSync(f) : Buffer.from(String(Math.random())); });
    };
    const [a, b] = [await shot('accent'), await shot('light')];
    cache[l.id] = a.every((x, i) => x.equals(b[i]));
  });
  fs.mkdirSync(probe, { recursive: true }); fs.writeFileSync(cacheFile, JSON.stringify(cache));
  for (const [id, same] of Object.entries(cache)) if (same) dupes.add(id);
  for (let i = jobs.length - 1; i >= 0; i--) if (jobs[i].alpha && jobs[i].tone === 'light' && dupes.has(jobs[i].l.id)) jobs.splice(i, 1);
  say(`transparent shapes where Light = Accent (Light skipped): ${dupes.size} of ${shapes.length}`);
}

// 1 · clips
const todo = opt['posters-only'] ? [] : jobs.filter(j => !fs.existsSync(path.join(OUT, j.rel)));
const have = () => jobs.filter(j => fs.existsSync(path.join(OUT, j.rel))).length;
say(`${new Date().toISOString()} · ${jobs.length} clips (${have()} already there, ${todo.length} to render) · ${JOBS} at a time · ${OUT}`);
const failed = [];
await pool(todo, async j => {
  const dest = path.join(OUT, j.rel), tmp = dest + '.part' + path.extname(dest);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  const [w, h] = SIZES[j.size];
  const r = await run([...common(j), '--width', String(w), '--height', String(h), ...(j.alpha ? ['--alpha', '--qscale', '11'] : []), '--out', tmp, '--force']);
  if (r.code === 0 && fs.existsSync(tmp)) fs.renameSync(tmp, dest);
  else { failed.push(j.rel); fs.rmSync(tmp, { force: true }); say(`\nFAILED ${j.rel}\n${r.tail}`); }
});

// 2 · posters for index.html (first tone and size, small)
const posterDir = path.join(OUT, '_posters');
await pool(loops.filter(l => !fs.existsSync(path.join(posterDir, `${l.id}-t02.60.png`))), async l =>
  run(['scripts/tile-player.html', '--root', '.', '--loop', l.id, '--tone', l.tone, '--accent', l.accent,
    '--width', '480', '--height', '270', '--stills', posterDir, '--at', '2.6', '--force']));

// 3 · README, CSV, index
const csvq = s => `"${String(s).replace(/"/g, '""')}"`;
const rows = [['File Name', 'Clip Directory', 'Description', 'Keywords', 'Comments'].join(',')];
for (const j of jobs) {
  if (!fs.existsSync(path.join(OUT, j.rel))) continue;
  const kw = [j.l.kind === 'shape' ? 'shape animation' : 'background', j.l.position.page, j.tone, j.size, j.alpha ? 'alpha' : 'opaque', 'seamless loop', '12s'];
  const note = j.alpha && j.tone === 'accent' && dupes.has(j.l.id) ? ' · also stands in for the Light tone (identical when transparent)' : '';
  rows.push([path.basename(j.rel), path.dirname(j.rel), j.l.description, kw.join(', '), `${j.l.id} · Motion Loops by Scenario (scenario.com)${note}`].map(csvq).join(','));
}
fs.writeFileSync(path.join(OUT, 'library.csv'), rows.join('\r\n') + '\r\n');
const cards = loops.map(l => `<figure><img loading="lazy" src="_posters/${l.id}-t02.60.png" alt=""><figcaption><b>${l.kind === 'shape' ? 'SH' : 'BG'}${String(l.position.number).padStart(2, '0')} ${l.name}</b><br>${l.position.page} · ${l.description}</figcaption></figure>`).join('\n');
fs.writeFileSync(path.join(OUT, 'index.html'), `<!doctype html><meta charset="utf-8"><title>Motion Loops Library</title>
<style>body{font:14px system-ui;margin:24px;background:#111;color:#ddd}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}figure{margin:0}img{width:100%;aspect-ratio:16/9;display:block;border-radius:4px;background:#222}figcaption{margin-top:6px;line-height:1.35}</style>
<h1>Motion Loops Library</h1><p>${loops.length} seamless 12-second loops · ${TONES.join(', ')} · ${sizes.join(', ')}. Loops by Scenario (scenario.com/explorations/motion-loops), rendered with the atlas-visual-techniques motion-loops skill.</p>
<main>${cards}</main>`);
fs.writeFileSync(path.join(OUT, 'README.txt'), `Motion Loops Library
====================

${loops.length} seamless loops x ${TONES.length} tones x ${sizes.length} sizes. Every clip is 12 s at 24 fps and loops with no
seam: put it on the timeline end to end, or loop it, and the cut is invisible.

Folders: <size>/<Backgrounds | Shapes (transparent)>/<page>/<code> <name> - <tone> - <size>
  Backgrounds            H.264 MP4, BT.709, full frame.
  Shapes (transparent)   ProRes 4444 .mov with alpha: lay them over your footage.
  Tones: Dark (accent colour on near-black), Accent (black on the accent colour),
         Light (black on paper white). On transparent shapes the tone sets the shape colours;
         where Light would be identical to Accent it is left out (see library.csv comments).

DaVinci Resolve
  1. Drag this whole folder into the Media Pool. Resolve asks to keep the folder structure: yes,
     each folder becomes a bin.
  2. Optional, for search: in the Media Pool, right-click > Metadata > Import Metadata from CSV,
     choose library.csv and match by File Name. Every clip gets a description and keywords
     (page, tone, size, alpha), so you can filter by keyword.
  3. If a transparent shape shows a dark fringe, select it > Clip Attributes > Alpha Mode:
     Straight.

index.html shows a poster of every loop with its description.

Credit: the loop designs and code are "Motion Loops", a Scenario exploration
(https://www.scenario.com/explorations/motion-loops/), written by Claude agents for Scenario.
Use them in your videos; do not resell or republish the pack.
`);
say(`${new Date().toISOString()} · done · ${have()}/${jobs.length} clips present${failed.length ? ' · failed: ' + failed.length + ' (see above; re-run to retry)' : ''}`);
process.exit(failed.length ? 1 : 0);
