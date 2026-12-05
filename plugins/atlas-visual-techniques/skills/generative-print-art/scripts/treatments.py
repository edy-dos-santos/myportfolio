#!/usr/bin/env python3
"""Offline photo treatments from the Atlas "Art with what we have" group.

Simulated print (family 49), pixel/ASCII/dithering (50), glitch (51), torn paper (55) and
seamless procedural textures (57). Uses numpy, scipy and Pillow only, with no effect library.
Every treatment uses a fixed seed so before/after comparisons are reproducible.

    python3 treatments.py photo.jpg out/ --all
    python3 treatments.py photo.jpg out/ cmyk riso atkinson pixelsort
    python3 treatments.py --textures out/
    python3 treatments.py --list
"""
from __future__ import annotations

import argparse
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree

SEED = 12
PAPER = np.array([245, 240, 230], np.float32) / 255


# ----------------------------------------------------------------------------- helpers
def load(path: Path, max_side: int) -> np.ndarray:
    im = Image.open(path)
    im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
    s = max_side / max(im.size)
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def rgb(a: np.ndarray) -> np.ndarray:
    return a[..., :3]


def lum(a: np.ndarray) -> np.ndarray:
    return rgb(a) @ np.array([0.299, 0.587, 0.114], np.float32)


def save(a: np.ndarray, path: Path, **kw) -> Path:
    a = np.clip(a, 0, 1)
    mode = "RGBA" if a.ndim == 3 and a.shape[2] == 4 else ("L" if a.ndim == 2 else "RGB")
    Image.fromarray((a * 255 + 0.5).astype(np.uint8), mode).save(path, **kw)
    return path


def fbm(shape, base=8, octaves=4, seed=SEED, wrap=False) -> np.ndarray:
    """Fractal value noise: random grids upscaled bicubically. With wrap=True it tiles seamlessly."""
    rng = np.random.default_rng(seed)
    h, w = shape
    out = np.zeros(shape, np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        per = base * 2 ** o
        gh, gw = max(2, round(per * h / max(h, w))), max(2, round(per * w / max(h, w)))
        g = rng.random((gh, gw)).astype(np.float32)
        if wrap:
            z = ndi.zoom(g, (h / gh, w / gw), order=3, mode="grid-wrap", grid_mode=True)
        else:
            z = ndi.zoom(g, (h / gh, w / gw), order=3, mode="reflect")
        out += amp * z[:h, :w]
        total += amp
        amp *= 0.5
    out /= total
    return (out - out.min()) / (np.ptp(out) + 1e-6)


def am_screen(density: np.ndarray, cell: float, angle_deg: float, ss: int = 3) -> np.ndarray:
    """Amplitude-modulated halftone: rotated grid, dot area proportional to density (0..1).
    Supersampled ss× so dot edges don't alias. Returns ink coverage 0..1."""
    h, w = density.shape
    big = ndi.zoom(density, ss, order=1)
    yy, xx = np.mgrid[0:h * ss, 0:w * ss].astype(np.float32) / ss
    a = math.radians(angle_deg)
    u = (xx * math.cos(a) + yy * math.sin(a)) / cell
    v = (-xx * math.sin(a) + yy * math.cos(a)) / cell
    du, dv = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    d = np.sqrt(du * du + dv * dv)
    r = np.sqrt(np.clip(big, 0, 1) / math.pi)          # area-true radius in cell units
    dots = (d < r).astype(np.float32)
    dots *= np.clip(big / 0.03, 0, 1)                   # no half-dot at zero density
    return dots.reshape(h, ss, w, ss).mean(axis=(1, 3))


def ink_over(base: np.ndarray, coverage: np.ndarray, ink_rgb) -> np.ndarray:
    ink = np.asarray(ink_rgb, np.float32) / 255
    return base * (1 - coverage[..., None] * (1 - ink))   # multiply like real ink


def shift(a: np.ndarray, dy: int, dx: int) -> np.ndarray:
    return np.roll(np.roll(a, dy, 0), dx, 1)


# ----------------------------------------------------------------------------- 49 · print
def t_cmyk(img, cell=6.0):
    c = 1 - rgb(img)
    kraw = c.min(axis=2)
    t = float(np.percentile(kraw, 12))                  # K only after the 12th percentile
    k = np.clip((kraw - t) / (1 - t + 1e-6), 0, 1)
    cmy = np.clip((c - k[..., None]) / (1 - k[..., None] + 1e-6), 0, 1)
    out = np.broadcast_to(PAPER, img.shape[:2] + (3,)).copy()
    plates = [(cmy[..., 0], 15, (0, 174, 239)), (cmy[..., 1], 75, (236, 0, 140)),
              (cmy[..., 2], 0, (255, 242, 0)), (k, 45, (35, 31, 32))]
    for dens, ang, ink in plates:
        out = ink_over(out, am_screen(dens, cell, ang), ink)
    return out


def t_riso(img, cell=5.0):
    r, g, b = rgb(img)[..., 0], rgb(img)[..., 1], rgb(img)[..., 2]
    L = lum(img)
    mx, mn = rgb(img).max(2), rgb(img).min(2)
    sat = (mx - mn) / (mx + 1e-6)
    blue = np.clip((1 - L) ** 1.35 * 1.1, 0, 1)                    # shadows
    mid = 1 - np.abs(2 * L - 1)
    pink = np.clip(0.9 * (r - 0.5 * (g + b)) + 0.45 * sat + 0.35 * mid - 0.1, 0, 1)  # midtones
    drum = 0.8 + 0.4 * fbm(L.shape, base=3, octaves=3, seed=SEED)  # uneven roller
    drum2 = 0.8 + 0.4 * fbm(L.shape, base=3, octaves=3, seed=SEED + 1)
    out = np.broadcast_to(PAPER, img.shape[:2] + (3,)).copy()
    out = ink_over(out, am_screen(np.clip(blue * drum, 0, 1), cell, 15), (0, 112, 186))
    pink_cov = shift(am_screen(np.clip(pink * drum2, 0, 1), cell, 75), 2, 3)  # misregistration
    return ink_over(out, pink_cov, (255, 72, 176))


def t_screenprint(img, inks=5):
    a = rgb(img)
    small = a[::2, ::2].reshape(-1, 3)
    cent, _ = kmeans2(small.astype(np.float64), inks, seed=SEED, minit="++")
    hsv = np.asarray(Image.fromarray((cent[None] * 255).astype(np.uint8)).convert("HSV"), np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)             # +25% saturation
    cent2 = np.asarray(Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB"), np.float32)[0] / 255
    labels = cKDTree(cent).query(a.reshape(-1, 3))[1].reshape(a.shape[:2])
    order = np.argsort(cent @ np.array([0.299, 0.587, 0.114]))[::-1]  # lightest first
    paper_idx = order[0]
    out = np.broadcast_to(cent2[paper_idx] * 0.4 + PAPER * 0.6, a.shape).copy()
    rng = np.random.default_rng(SEED)
    hf = fbm(a.shape[:2], base=90, octaves=2, seed=SEED + 2)
    for i in order[1:]:
        m = ndi.gaussian_filter((labels == i).astype(np.float32), 1.0)
        m = (m + (hf - 0.5) * 0.35 > 0.5).astype(np.float32)       # screen-mesh edge erosion
        m = shift(m, int(rng.integers(-2, 3)), int(rng.integers(-2, 3)))
        out = out * (1 - m[..., None]) + cent2[i] * m[..., None]
    return out


def t_stipple(img, out_dir: Path, name: str, n=6000, iters=40):
    L = lum(img)
    h, w = L.shape
    s = 420 / max(h, w)
    Ls = ndi.zoom(L, s, order=1) if s < 1 else L
    low_key = Ls.mean() < 0.42
    dens = (Ls if low_key else 1 - Ls) ** 1.6 + 1e-4             # low key: stipple the lights
    rng = np.random.default_rng(SEED)
    ys, xs = np.mgrid[0:Ls.shape[0], 0:Ls.shape[1]]
    pix = np.c_[xs.ravel() + 0.5, ys.ravel() + 0.5]
    wgt = dens.ravel()
    pts = pix[rng.choice(len(pix), n, replace=False, p=wgt / wgt.sum())] + rng.random((n, 2)) - 0.5
    for _ in range(iters):                                        # weighted Lloyd (Secord 2002)
        idx = cKDTree(pts).query(pix)[1]
        m = np.bincount(idx, wgt, n)
        ok = m > 0
        pts[ok, 0] = np.bincount(idx, wgt * pix[:, 0], n)[ok] / m[ok]
        pts[ok, 1] = np.bincount(idx, wgt * pix[:, 1], n)[ok] / m[ok]
    m = np.bincount(cKDTree(pts).query(pix)[1], wgt, n)
    rad = 0.35 + 1.1 * np.sqrt(m / m.max())
    W, H = Ls.shape[1], Ls.shape[0]
    bg, fg = ("#1b1410", "#f3e9dc") if low_key else ("#f5f0e6", "#1b1410")
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{bg}"/><g fill="{fg}">']
    svg += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>' for (x, y), r in zip(pts, rad)]
    svg.append("</g></svg>")
    p = out_dir / f"{name}-stipple.svg"
    p.write_text("\n".join(svg))
    return p


def t_engraving(img, pitch=6.0):
    L = ndi.gaussian_filter(lum(img), 1.0)
    S = ndi.gaussian_filter(L, 12)                                # slow undulation
    h, w = L.shape
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    amp = pitch * 1.6
    yo = yy - amp * (S - 0.5)
    d = np.abs(yo - np.round(yo / pitch) * pitch)
    half = 0.5 * pitch * np.clip(1 - L, 0, 1) ** 0.9              # thicker in the dark
    ink = np.clip((half - d) + 0.5, 0, 1)                         # 1 px antialias
    return ink_over(np.broadcast_to(PAPER, (h, w, 3)).copy(), ink, (20, 18, 30))


def t_linocut(img, spacing=7.0):
    L = ndi.gaussian_filter(lum(img), 2.5)                        # carve shapes, not pores
    local = np.clip(0.55 * L + 0.45 * (L - ndi.gaussian_filter(L, 25) + 0.5), 0, 1)  # contrast BEFORE direction
    Ls = ndi.gaussian_filter(L, 6)
    gy, gx = np.gradient(Ls)
    theta = np.arctan2(gy, gx) + math.pi / 2                     # cut along the contours
    theta = ndi.gaussian_filter(np.cos(2 * theta), 8), ndi.gaussian_filter(np.sin(2 * theta), 8)
    theta = 0.5 * np.arctan2(theta[1], theta[0])
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx * np.cos(theta) + yy * np.sin(theta)) / spacing
    width = np.clip((local - 0.25) / 0.45, 0, 1)                  # gouge width by midtone
    white = (np.abs(u - np.round(u)) < 0.5 * width) | (local > 0.72)
    white &= local > 0.22
    white = ndi.binary_opening(white, iterations=1)               # no hair-thin cuts
    white = ndi.binary_closing(white, iterations=1)               # no isolated chips of ink
    out = np.where(white[..., None], PAPER, np.array([0.07, 0.06, 0.06], np.float32))
    return out


def t_photocopy(img):
    rng = np.random.default_rng(SEED)
    L = np.clip((lum(img) - 0.30) / (0.66 - 0.30), 0, 1)          # stretched to clipping
    h, w = L.shape
    grain = ndi.gaussian_filter(rng.random((h, w)).astype(np.float32), 0.7)
    toner = (L + (grain - 0.5) * 0.5) < 0.5
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    vign = np.clip((r - 0.75) * 1.6, 0, 1) * (rng.random((h, w)) < 0.55)
    streaks = np.zeros(w, bool)
    streaks[rng.choice(w, max(2, w // 180), replace=False)] = True
    st = np.broadcast_to(streaks, (h, w)) & (rng.random((h, w)) < 0.7)
    ink = np.clip(toner + vign + st * 0.6, 0, 1).astype(np.float32)
    base = np.array([0.94, 0.93, 0.9], np.float32)
    return ink_over(np.broadcast_to(base, (h, w, 3)).copy(), ink, (25, 25, 25))


def t_cyanotype(img):
    rng = np.random.default_rng(SEED)
    L = lum(img)
    h, w = L.shape
    t = np.clip(L + (fbm((h, w), base=6, octaves=5, seed=SEED) - 0.5) * 0.18, 0, 1)
    prussian, light = np.array([16, 52, 98], np.float32) / 255, np.array([232, 236, 232], np.float32) / 255
    col = prussian + (light - prussian) * t[..., None] ** 1.6     # deep blue mids, paper-white highlights
    mask = np.zeros((h, w), np.float32)                           # hand-brushed bands
    edge = fbm((h, w), base=40, octaves=3, seed=SEED + 3)
    nb = 9
    for i in range(nb):
        y0, y1 = int(i * h / nb), int((i + 1.15) * h / nb)
        x0 = rng.uniform(0.0, 0.06) * w
        x1 = w - rng.uniform(0.0, 0.07) * w
        xx = np.arange(w)
        row = ((xx > x0 + (edge[y0, :] - 0.5) * 30) & (xx < x1 + (edge[min(y1, h - 1), :] - 0.5) * 30))
        mask[y0:y1] = np.maximum(mask[y0:y1], row[None].astype(np.float32))
    mask = ndi.gaussian_filter(mask, 1.2)
    halo = np.clip(ndi.gaussian_filter(mask, 14) - mask, 0, 1) * 0.35  # chemical halo
    paper = np.array([0.93, 0.92, 0.87], np.float32)
    out = paper * (1 - mask[..., None]) + col * mask[..., None]
    return out * (1 - halo[..., None] * (1 - prussian))


# ----------------------------------------------------------------------------- 50 · dithering
BAYER8 = (lambda: (lambda b: b)(np.array(
    [[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
     [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
     [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]], np.float32) / 64 + 1 / 128))()

try:  # numba makes error diffusion dozens of times faster; optional
    from numba import njit
except Exception:  # pragma: no cover
    def njit(*a, **k):
        return (lambda f: f) if not a or not callable(a[0]) else a[0]


@njit(cache=True)
def _atkinson(g):
    h, w = g.shape
    for y in range(h):
        for x in range(w):
            old = g[y, x]
            new = 1.0 if old >= 0.5 else 0.0
            g[y, x] = new
            e = (old - new) / 8.0                                 # 6 × 1/8 = only 3/4 spread
            for dy, dx in ((0, 1), (0, 2), (1, -1), (1, 0), (1, 1), (2, 0)):
                yy, xx = y + dy, x + dx
                if yy < h and 0 <= xx < w:
                    g[yy, xx] += e
    return g


@njit(cache=True)
def _fs_palette(a, pal):
    h, w, _ = a.shape
    out = np.zeros((h, w), np.int64)
    for y in range(h):
        for x in range(w):
            best, bd = 0, 1e9
            for i in range(pal.shape[0]):
                d = 0.0
                for c in range(3):
                    t = a[y, x, c] - pal[i, c]
                    d += t * t
                if d < bd:
                    bd, best = d, i
            out[y, x] = best
            for c in range(3):
                err = a[y, x, c] - pal[best, c]
                if x + 1 < w: a[y, x + 1, c] += err * 7 / 16
                if y + 1 < h:
                    if x > 0: a[y + 1, x - 1, c] += err * 3 / 16
                    a[y + 1, x, c] += err * 5 / 16
                    if x + 1 < w: a[y + 1, x + 1, c] += err * 1 / 16
    return out


def _small(img, max_side=640):
    h, w = img.shape[:2]
    s = min(1.0, max_side / max(h, w))
    return ndi.zoom(img, (s, s, 1), order=1) if s < 1 else img


def t_atkinson(img):
    g = lum(_small(img)).astype(np.float64).copy()
    return _atkinson(g).astype(np.float32)


def t_bayer(img, dark=(27, 23, 20), light=(243, 233, 220)):
    L = lum(_small(img))
    h, w = L.shape
    thr = np.tile(BAYER8, (h // 8 + 1, w // 8 + 1))[:h, :w]
    on = (L > thr)[..., None]
    return np.where(on, np.array(light, np.float32) / 255, np.array(dark, np.float32) / 255)


def t_fs(img, palette=("1b1410", "f3e9dc", "b8571a", "4f6b3a")):
    pal = np.array([[int(p[i:i + 2], 16) / 255 for i in (0, 2, 4)] for p in palette])
    a = rgb(_small(img)).astype(np.float64).copy()
    idx = _fs_palette(a, pal)
    return pal[idx].astype(np.float32)


RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def t_ascii(img, out_dir: Path, name: str, cols=120):
    a = rgb(img)
    h, w = a.shape[:2]
    cw = w / cols
    ch = cw * 2.0                                                 # monospace cells are ~2:1
    rows = int(h / ch)
    cells = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((cols, rows), Image.BOX),
                       np.float32) / 255
    L = cells @ np.array([0.299, 0.587, 0.114], np.float32)
    L = np.clip((L - np.percentile(L, 2)) / (np.ptp(L) + 1e-6), 0, 1) ** 0.7
    # RAMP runs sparse -> dense. Light-on-dark: bright cells get dense glyphs (in .txt and .png alike)
    idx = np.clip((L * (len(RAMP) - 1)).round().astype(int), 0, len(RAMP) - 1)
    text = "\n".join("".join(RAMP[i] for i in row) for row in idx)
    (out_dir / f"{name}-ascii.txt").write_text(text + "\n")       # real text, not a picture of text
    try:
        font = ImageFont.truetype("DejaVuSansMono.ttf", 12)
    except OSError:
        font = ImageFont.load_default()
    gw, gh = 7, 14
    im = Image.new("RGB", (cols * gw, rows * gh), (16, 12, 10))
    d = ImageDraw.Draw(im)
    for y in range(rows):
        for x in range(cols):
            c = tuple(int(v * 255) for v in np.clip(cells[y, x] * 1.25, 0, 1))
            d.text((x * gw, y * gh), RAMP[idx[y, x]], fill=c, font=font)
    p = out_dir / f"{name}-ascii.png"
    im.save(p)
    return p


# ----------------------------------------------------------------------------- 51 · glitch
def t_pixelsort(img, lo=0.28, hi=0.86):
    a = rgb(img).copy()
    L = lum(img)
    band = (L > lo) & (L < hi)                                    # only the light band
    for x in range(a.shape[1]):
        col = band[:, x]
        if not col.any():
            continue
        edges = np.flatnonzero(np.diff(np.r_[0, col.astype(np.int8), 0]))
        for s, e in zip(edges[::2], edges[1::2]):
            if e - s > 2:
                order = np.argsort(L[s:e, x], kind="stable")
                a[s:e, x] = a[s:e, x][order]
    return a


def t_databend(img, tries=40, lo=0.02, hi=0.09):
    rng = np.random.default_rng(SEED)
    src = Image.fromarray((rgb(img) * 255).astype(np.uint8))
    buf = io.BytesIO()
    src.save(buf, "JPEG", quality=85)
    data = bytearray(buf.getvalue())
    sos = data.find(b"\xff\xda")
    start = sos + 2 + int.from_bytes(data[sos + 2:sos + 4], "big")
    end = len(data) - 2
    ref = np.asarray(src, np.float32) / 255
    best = None
    for attempt in range(tries):
        d = bytearray(data)
        for _ in range(int(rng.integers(4, 14))):
            i = int(rng.integers(start, end))
            if d[i] == 0xFF or d[i - 1] == 0xFF:
                continue                                         # never touch markers
            v = int(rng.integers(0, 255))
            d[i] = v if v != 0xFF else 0xFE
        try:
            out = np.asarray(Image.open(io.BytesIO(bytes(d))).convert("RGB"), np.float32) / 255
        except Exception:
            continue
        if out.shape != ref.shape:
            continue
        diff = float(np.abs(out - ref).mean())
        if lo <= diff <= hi:
            return out, bytes(d)
        best = best or (out, bytes(d))
    return best if best else (ref, bytes(data))


# ----------------------------------------------------------------------------- 55 · torn paper
def t_torn(img, out_dir: Path, name: str):
    rng = np.random.default_rng(SEED)
    a = img
    h, w = a.shape[:2]
    if a.shape[2] == 4:
        mask = a[..., 3] > 0.5
    else:                                                         # no alpha: tear a strip
        yy, xx = np.mgrid[0:h, 0:w]
        mask = (xx > w * 0.06) & (xx < w * 0.94) & (yy > h * 0.12) & (yy < h * 0.88)
    sdf = ndi.distance_transform_edt(~mask) - ndi.distance_transform_edt(mask)
    n = ndi.gaussian_filter(rng.standard_normal((h, w)), 1.2) * 6 + ndi.gaussian_filter(rng.standard_normal((h, w)), 6) * 10
    body = (sdf + n) < -2                                         # tears INTO the photo too
    fiber_w = 3 + 3 * ndi.gaussian_filter(rng.random((h, w)), 2)
    fiber = ((sdf + n) < fiber_w) & ~body
    fiber &= rng.random((h, w)) > 0.15                           # loose fibres
    piece = (body | fiber).astype(np.float32)
    pad = 40
    H, W = h + 2 * pad, w + 2 * pad
    canvas = np.ones((H, W, 3), np.float32) * PAPER
    canvas *= (0.94 + 0.06 * fbm((H, W), base=40, octaves=3, seed=SEED))[..., None]
    shadow = np.zeros((H, W), np.float32)
    shadow[pad + 8:pad + 8 + h, pad + 6:pad + 6 + w] = ndi.gaussian_filter(piece, 6)
    canvas *= (1 - 0.35 * shadow)[..., None]                      # shadow first (multiply)
    sl = (slice(pad, pad + h), slice(pad, pad + w))
    fib = np.array([0.97, 0.96, 0.93], np.float32)
    canvas[sl] = np.where(fiber[..., None], fib, canvas[sl])       # then the fibre fringe
    canvas[sl] = np.where(body[..., None], rgb(a), canvas[sl])     # body last
    return save(canvas, out_dir / f"{name}-torn.png")


# ----------------------------------------------------------------------------- 57 · textures
def textures(out_dir: Path, size=900):
    s = (size, size)
    paper_n = 0.6 * fbm(s, base=size // 6 // 8 or 8, octaves=2, seed=1, wrap=True) + \
              0.4 * fbm(s, base=max(2, size // 40 // 4), octaves=2, seed=2, wrap=True)
    paper = PAPER * (0.93 + 0.07 * paper_n)[..., None]
    save(paper, out_dir / "texture-paper.png")

    c = fbm(s, base=4, octaves=4, seed=3, wrap=True)
    fine = fbm(s, base=64, octaves=1, seed=4, wrap=True)
    stains = fbm(s, base=2, octaves=2, seed=5, wrap=True)
    pores = np.clip((0.22 - fine) / 0.06, 0, 1)                    # smooth threshold, not step()
    g = 0.55 + 0.25 * c - 0.18 * pores - 0.12 * np.clip((stains - 0.6) / 0.2, 0, 1)
    save(np.repeat(g[..., None], 3, 2) * np.array([1.0, 0.98, 0.95], np.float32), out_dir / "texture-concrete.png")

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    # slow warp, stronger along x (high-frequency y warp reads as water ripples); ring width varies
    warp = fbm(s, base=2, octaves=2, seed=6, wrap=True)
    width_var = fbm(s, base=2, octaves=1, seed=8, wrap=True)
    phase = 9 * yy + 0.45 * warp + 0.08 * np.sin(2 * math.pi * xx) + 0.6 * width_var
    rings = np.abs(2 * (phase - np.floor(phase)) - 1) ** 2.2   # sharp late-wood line, wide early wood
    fiber = ndi.gaussian_filter(fbm(s, base=128, octaves=1, seed=7, wrap=True), (0.5, 12), mode="wrap")
    wood = 0.55 * rings ** 1.5 + 0.45 * fiber
    light, dark = np.array([0.78, 0.6, 0.4], np.float32), np.array([0.45, 0.29, 0.16], np.float32)
    save(dark + (light - dark) * wood[..., None], out_dir / "texture-wood.png")
    return ["texture-paper.png", "texture-concrete.png", "texture-wood.png"]


# ----------------------------------------------------------------------------- CLI
SIMPLE = {
    "cmyk": (t_cmyk, "CMYK halftone, C15 M75 Y0 K45, gray removal from the 12th percentile"),
    "riso": (t_riso, "two-ink risograph with drum grain and misregistration"),
    "screenprint": (t_screenprint, "five flat inks by k-means, +25% saturation, mesh-eroded edges"),
    "engraving": (t_engraving, "line engraving: thickness by darkness, lines undulate with luminance"),
    "linocut": (t_linocut, "black block with gouges following the luminance gradient"),
    "photocopy": (t_photocopy, "worn photocopy: clipped contrast, toner grain, vignette, streaks"),
    "cyanotype": (t_cyanotype, "Prussian blue print with hand-brushed emulsion bands and halo"),
    "atkinson": (t_atkinson, "1-bit Atkinson error diffusion (3/4 of the error)"),
    "bayer": (t_bayer, "ordered Bayer 8x8 two-color dither"),
    "fs": (t_fs, "Floyd-Steinberg onto a fixed 4-color brand palette"),
    "pixelsort": (t_pixelsort, "column pixel sort inside the 0.28-0.86 luminance band"),
}
SPECIAL = {
    "stipple": "weighted Voronoi stippling (Secord 2002), SVG output",
    "ascii": "colored ASCII: real .txt plus a rendered PNG",
    "databend": "JPEG with bytes swapped in the entropy stream, retried to a visible range",
    "torn": "torn-paper cutout with fibre fringe and thickness shadow (uses alpha if present)",
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--textures", metavar="OUT_DIR")
    ap.add_argument("--max-side", type=int, default=1200)
    ap.add_argument("--palette", help="comma-separated hex colors for fs, e.g. 1b1410,f3e9dc,b8571a,4f6b3a")
    a = ap.parse_args(argv)

    if a.list:
        for k, (_, d) in SIMPLE.items():
            print(f"{k:12s} {d}")
        for k, d in SPECIAL.items():
            print(f"{k:12s} {d}")
        print(f"{'--textures':12s} seamless paper, concrete and wood PNGs")
        return 0
    if a.textures:
        out = Path(a.textures)
        out.mkdir(parents=True, exist_ok=True)
        for f in textures(out):
            print(out / f)
        return 0
    if not (a.image and a.out):
        ap.print_help()
        return 2

    names = list(SIMPLE) + list(SPECIAL) if a.all else a.names
    unknown = [n for n in names if n not in SIMPLE and n not in SPECIAL]
    if unknown or not names:
        print(f"unknown or missing treatment(s): {unknown or '(none given)'}; see --list", file=sys.stderr)
        return 2
    img = load(Path(a.image), a.max_side)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = Path(a.image).stem
    for n in names:
        if n == "fs" and a.palette:
            res = t_fs(img, tuple(a.palette.split(",")))
            p = save(res, out / f"{stem}-fs.png")
        elif n in SIMPLE:
            res = SIMPLE[n][0](img)
            ext = "png" if n in ("atkinson", "bayer", "fs") else "webp"
            p = save(res, out / f"{stem}-{n}.{ext}", **({"quality": 88} if ext == "webp" else {}))
        elif n == "stipple":
            p = t_stipple(img, out, stem)
        elif n == "ascii":
            p = t_ascii(img, out, stem)
        elif n == "databend":
            res, raw = t_databend(img)
            p = out / f"{stem}-databend.jpg"
            p.write_bytes(raw)  # keep the corrupted bytes: re-saving would recompress the glitch away
        elif n == "torn":
            p = t_torn(img, out, stem)
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
