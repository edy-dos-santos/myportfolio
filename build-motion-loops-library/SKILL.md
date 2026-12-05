---
name: build-motion-loops-library
description: Build the Motion Loops Library for DaVinci Resolve on this computer. It renders all 80 seamless 12-second motion loops in 3 tones (dark, accent, light) at 16:9 and 9:16, with backgrounds as H.264 MP4 and shapes as ProRes 4444 .mov with alpha, then verifies them and explains the Resolve import. Use it when asked to build, resume, repair or verify the motion loops library, or to render the motion loops for Resolve.
---

# Build the Motion Loops Library

This skill renders the library on the machine where DaVinci Resolve runs, so the 12–15 GB of video
never has to be transferred. The renderer already exists and is tested. Your job is to run it,
watch it and verify the output.

## Rules

- **Don't change the scripts.** If something fails because of a bug in `build-library.mjs` or
  `render-loop.mjs`, stop and report the exact error and the log tail, so it can be fixed in the
  repository.
- **Don't commit or push** rendered video, `node_modules`, `package.json` or `package-lock.json`.
- **Ask before installing anything system-wide**, such as ffmpeg, Node.js or Git. Project-local
  installs (`npm install` in the skill folder) are fine.
- Paths can contain spaces (`Motion Loops Library`), so always quote them.

## Where things are

- Repository: `https://github.com/edy-dos-santos/myportfolio`, branch `ccr-44e65f51-gqw3cj`.
- Skill folder (called `SKILL_DIR` below):
  `<repo>/plugins/atlas-visual-techniques/skills/motion-loops/`
  - `scripts/build-library.mjs`: the library builder (`--help` lists its options).
  - `scripts/render-loop.mjs`: renders and checks one clip. The builder calls it, and
    `--qa <file>` checks a finished clip.
  - `scripts/tile-player.html` and `reference-loops/`: the 80 loops and their player.
  - `SKILL.md`: its "Video-editor library" section describes the output.

## Step 0: get the code

1. Look for an existing local clone of `myportfolio`, starting with the current folder and its
   parents, then the usual places (`~/myportfolio`, `~/source/repos`, `~/Documents/GitHub`).
2. If there is one: `git fetch origin ccr-44e65f51-gqw3cj`, then
   `git checkout ccr-44e65f51-gqw3cj` and `git pull`. If the working tree has uncommitted changes
   that would block the checkout, stop and ask the user. Don't stash or discard their work.
3. If there isn't one, clone it into `~/myportfolio` (ask first if that folder already exists):
   `git clone -b ccr-44e65f51-gqw3cj https://github.com/edy-dos-santos/myportfolio.git`.
4. Make sure `SKILL_DIR/scripts/build-library.mjs` exists.

## Step 1: prerequisites

Check each one and report what's missing. Ask before installing anything system-wide.

| Need | Check | If missing |
|---|---|---|
| Node.js 18+ | `node -v` | Windows: `winget install OpenJS.NodeJS.LTS`. macOS: `brew install node`. |
| ffmpeg + ffprobe on PATH, with `prores_ks` and `libx264` | `ffprobe -version`, then `ffmpeg -hide_banner -encoders` filtered for `prores_ks` and `libx264` (`findstr` on Windows, `grep` elsewhere) | Windows: `winget install Gyan.FFmpeg` (a full build with both). macOS: `brew install ffmpeg`. |
| Playwright + Chromium | in `SKILL_DIR`: `node -e "require('playwright')"` | See below. |

- After a `winget` install, PATH only updates in a new shell. If `ffmpeg` still isn't found, find
  it under `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin`, prepend that `bin`
  folder to PATH for this session's commands, or ask the user to restart the session.
- An "essentials" ffmpeg build may lack an encoder. Both encoders must be listed.

**Playwright** is a local install in the skill folder, run from `SKILL_DIR`:

```bash
npm init -y          # only if there is no package.json
npm install playwright
npx playwright install chromium
```

Keep these files out of Git without editing the repository's `.gitignore`: append these lines to
`<repo>/.git/info/exclude`, unless they're already there:

```
plugins/atlas-visual-techniques/skills/motion-loops/node_modules/
plugins/atlas-visual-techniques/skills/motion-loops/package.json
plugins/atlas-visual-techniques/skills/motion-loops/package-lock.json
```

Confirm `git status` shows none of them.

## Step 2: choose the output folder

Ask the user where the library goes. Suggest `<Videos folder>\Motion Loops Library`:

- Windows: `[Environment]::GetFolderPath('MyVideos')` in PowerShell, usually `C:\Users\<you>\Videos`.
- macOS: `~/Movies`. Linux: `~/Videos`.

Check that the drive has **at least 20 GB free**:

- Windows PowerShell: `Get-PSDrive C | Select-Object Free` (use the right drive letter;
  `Free` is in bytes).
- macOS/Linux: `df -h "<folder's parent>"`.

If there's less, say how much there is and ask for another folder. Call the chosen folder `OUT`.

## Step 3: smoke test

From `SKILL_DIR`:

```bash
node scripts/build-library.mjs "<OUT>/_test" --only bg.halftone-wave,sh.heartbeat --sizes 16x9 --jobs 2
```

Expect:
- **5 clips:** 3 for the halftone-wave background, plus Dark and Accent for heartbeat. Light is
  skipped for the heartbeat because it would be identical to Accent. Count the `.mp4` and `.mov`
  files under `_test`, ignoring `_probe` and `_posters`.
- A final line like `… · done · 5/5 clips present`, with exit code 0.

If it fails, read `<OUT>/_test/_build.log` and the output. Fix setup problems such as a missing
ffmpeg encoder or Playwright and run it again. If the cause is in the scripts, stop and report it
(see Rules). When it passes, delete `<OUT>/_test`.

## Step 4: full build

`JOBS` = half the CPU cores, at least 1 (`$env:NUMBER_OF_PROCESSORS` on Windows, `nproc` on Linux,
`sysctl -n hw.ncpu` on macOS). About 450 clips take a few hours.

Start the build **detached**, so it isn't killed by a command timeout, and send its console
progress to a file **outside** the library folder (everything inside `OUT` ends up in Resolve).

Windows (PowerShell), run from `SKILL_DIR`:

```powershell
$p = Join-Path $env:TEMP 'motion-loops-progress.txt'
Start-Process node -ArgumentList 'scripts/build-library.mjs', '"<OUT>"', '--jobs', '<JOBS>' `
  -WorkingDirectory (Get-Location) -WindowStyle Hidden `
  -RedirectStandardOutput $p -RedirectStandardError "$p.err" -PassThru | Select-Object Id
```

macOS/Linux:

```bash
nohup node scripts/build-library.mjs "<OUT>" --jobs <JOBS> > /tmp/motion-loops-progress.txt 2>&1 &
```

**Report progress every so often**, for example every 15–30 minutes, or when the user asks. The
progress line is rewritten with carriage returns, so read the last piece of it:

- PowerShell: `((Get-Content $p -Raw) -split "`r")[-1]`
- bash: `tail -c 300 /tmp/motion-loops-progress.txt | tr '\r' '\n' | tail -n 2`

It reads `done/total · N min elapsed · ~M min left`. There are three passes: a quick probe of the
shapes, then the clips (the long one), then the posters. `<OUT>/_build.log` holds the start line,
any `FAILED` entries with their output, and the final `done` line. Check it for `FAILED`.

You can tell the build has finished when the node process is gone (`Get-Process -Id <Id>` errors,
or `ps`) and `_build.log` ends with a `done` line.

**If it stops** for any reason (reboot, sleep, crash), run the same command again. It skips
finished clips and resumes. Unfinished `.part` files are replaced.

**If clips fail**, the last line says `failed: N`. Re-run once. If they still fail, stop and report
the failing clip names with the log tail for each.

## Step 5: verify

1. The last line of `<OUT>/_build.log` says `done · N/N clips present`, with both numbers equal
   and no `failed`.
2. `README.txt`, `library.csv` and `index.html` exist in `OUT`.
3. Spot-check two clips from `SKILL_DIR`, one background `.mp4` and one transparent shape `.mov`:

   ```bash
   node scripts/render-loop.mjs --qa "<OUT>/16x9/Backgrounds/<page>/<a clip>.mp4"
   node scripts/render-loop.mjs --qa "<OUT>/16x9/Shapes (transparent)/<page>/<a clip>.mov"
   ```

   Each line should end in `ok`. Anything else (`CHECK SEAM`, `CHECK JUMPS`, `UNTAGGED COLOR`)
   means you should report it with the full line.
4. Report the clip count, the folder's total size, and the folder path.

## Step 6: tell the user how to import it into DaVinci Resolve

1. Drag the whole `Motion Loops Library` folder into the **Media Pool**. When Resolve asks whether
   to keep the folder structure, say **yes**, and the folders become bins
   (`<size> / Backgrounds | Shapes (transparent) / <page>`).
2. Optional, for search: right-click in the Media Pool and choose **Metadata > Import Metadata
   from CSV**. Select `library.csv` and match by **File Name**. Clips can then be found by keyword
   (page, tone, size, alpha).
3. If a transparent shape shows a dark edge, select it and set **Clip Attributes > Alpha Mode** to
   **Straight**.

`index.html` in the folder is a poster wall of every loop with its description.

## Done when

The full library is in `OUT`, it passed every check in Step 5, and the user has the Resolve
import steps.
