#!/usr/bin/env python3
"""
Bildgenerator fuer die Website "Vintage Clothing Store".

Rendert prozedurale Material-Nahaufnahmen (Textilien, Leder, Acetat) mit
Beleuchtungsmodell, Duotone-Grading und Filmkorn. Die Ergebnisse sind als
gestaltete Platzhalter gedacht und koennen 1:1 durch echte Ladenfotografie
ersetzt werden - siehe README.md ("Bilder austauschen").

Aufruf:  python3 tools/generate_images.py
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "img")

# --------------------------------------------------------------------------
# Rauschen
# --------------------------------------------------------------------------


def value_noise(h: int, w: int, cx: int, cy: int, seed: int) -> np.ndarray:
    """Glattes Value-Noise ueber ein Gitter von cx x cy Zellen."""
    g = np.random.default_rng(seed).random((cy + 2, cx + 2)).astype(np.float32)
    ys = np.linspace(0.0, cy, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0.0, cx, w, endpoint=False, dtype=np.float32)
    y0 = np.floor(ys).astype(np.int32)
    x0 = np.floor(xs).astype(np.int32)
    fy = ys - y0
    fx = xs - x0
    fy = fy * fy * (3.0 - 2.0 * fy)          # smoothstep
    fx = fx * fx * (3.0 - 2.0 * fx)
    g00 = g[np.ix_(y0, x0)]
    g01 = g[np.ix_(y0, x0 + 1)]
    g10 = g[np.ix_(y0 + 1, x0)]
    g11 = g[np.ix_(y0 + 1, x0 + 1)]
    top = g00 + (g01 - g00) * fx[None, :]
    bot = g10 + (g11 - g10) * fx[None, :]
    return top + (bot - top) * fy[:, None]


def fbm(h, w, cells, seed, octaves=5, persistence=0.5, lacunarity=2.0, ratio=1.0):
    """Fractal Brownian Motion. ratio<1 staucht die Zellen vertikal (anisotrop)."""
    total = np.zeros((h, w), np.float32)
    amp = 1.0
    norm = 0.0
    c = float(cells)
    for o in range(octaves):
        cx = max(1, int(round(c)))
        cy = max(1, int(round(c * (h / w) * ratio)))
        total += amp * value_noise(h, w, cx, cy, seed + o * 977)
        norm += amp
        amp *= persistence
        c *= lacunarity
    return total / norm


def ridged(h, w, cells, seed, octaves=5, ratio=1.0):
    """Ridged Multifractal - erzeugt aderartige Strukturen (Leder, Risse)."""
    total = np.zeros((h, w), np.float32)
    amp = 1.0
    norm = 0.0
    c = float(cells)
    for o in range(octaves):
        cx = max(1, int(round(c)))
        cy = max(1, int(round(c * (h / w) * ratio)))
        n = value_noise(h, w, cx, cy, seed + o * 613)
        total += amp * (1.0 - np.abs(n * 2.0 - 1.0))
        norm += amp
        amp *= 0.55
        c *= 2.0
    return total / norm


def warp(field_fn, h, w, seed, strength=0.04):
    """Domain-Warping: verzerrt Koordinaten mit Rauschen fuer organische Formen."""
    dx = (fbm(h, w, 3, seed + 11, octaves=3) - 0.5) * strength * w
    dy = (fbm(h, w, 3, seed + 29, octaves=3) - 0.5) * strength * h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sy = np.clip(yy + dy, 0, h - 1).astype(np.int32)
    sx = np.clip(xx + dx, 0, w - 1).astype(np.int32)
    return field_fn[sy, sx]


# --------------------------------------------------------------------------
# Beleuchtung
# --------------------------------------------------------------------------


def shade(height, light=(-0.55, -0.62, 0.56), relief=1.0, ambient=0.30,
          diffuse=0.78, spec=0.0, shininess=28.0):
    """Lambert + Blinn-Phong auf einem Hoehenfeld."""
    gy, gx = np.gradient(height.astype(np.float32))
    nx = -gx * relief
    ny = -gy * relief
    nz = np.ones_like(height, np.float32)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx * inv, ny * inv, nz * inv

    lx, ly, lz = light
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    lam = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    out = ambient + diffuse * lam

    if spec > 0.0:
        # Halbvektor zwischen Licht und Betrachter (0,0,1)
        hx, hy, hz = lx, ly, lz + 1.0
        hl = math.sqrt(hx * hx + hy * hy + hz * hz)
        hx, hy, hz = hx / hl, hy / hl, hz / hl
        sp = np.clip(nx * hx + ny * hy + nz * hz, 0.0, 1.0) ** shininess
        out = out + spec * sp
    return out


# --------------------------------------------------------------------------
# Materialien -> (luminanz, albedo-modulation)
# --------------------------------------------------------------------------


def mat_satin(h, w, seed, fold=0.55, relief=20.0):
    """Weicher Seidenfall - lange vertikale Falten, sanfter Glanz. -> Kleider."""
    drape = fbm(h, w, 1.3, seed + 61, octaves=2, persistence=0.45, ratio=0.55)
    folds = fbm(h, w, 7.8, seed, octaves=3, persistence=0.45, ratio=0.11)
    fine = fbm(h, w, 23.4, seed + 5, octaves=3, persistence=0.42, ratio=0.16)
    height = drape * 1.0 + folds * fold + fine * 0.16
    lum = shade(height, relief=relief, ambient=0.34, diffuse=0.56,
                spec=0.40, shininess=26.0, light=(-0.46, -0.60, 0.66))
    sheen = fbm(h, w, 1.1, seed + 3, octaves=2, ratio=0.7)
    return lum * (0.90 + 0.18 * sheen)


def mat_satin_hero(h, w, seed):
    """Satin mit streifendem Licht - helle obere linke Ecke. -> Hero."""
    base = mat_satin(h, w, seed, fold=0.85, relief=28.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.clip((xx / w) * 0.66 + (yy / h) * 0.60, 0.0, 1.0) ** 1.15
    return base * (1.0 - 0.46 * t)


def mat_wool_herringbone(h, w, seed):
    """Fischgrat-Tweed mit Wollflausch. -> Jacken & Maentel."""
    scale = max(3.0, w / 150.0)          # Threadbreite in px
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    band = 8.0 * scale                    # Breite eines Fischgrat-Bandes
    col = np.floor(xx / band)
    direction = np.where(col % 2 == 0, 1.0, -1.0)
    # Twill-Diagonale, Richtung pro Band gespiegelt
    diag = np.floor((yy + direction * xx) / scale)
    weave = ((diag % 4) < 2).astype(np.float32)
    thread = np.sin(xx / scale * math.pi) * 0.5 + 0.5
    weft = np.sin(yy / scale * math.pi) * 0.5 + 0.5
    fuzz = fbm(h, w, 90, seed + 2, octaves=4)
    heather = fbm(h, w, 34, seed + 9, octaves=3)
    height = weave * 0.55 + thread * 0.18 + weft * 0.14 + fuzz * 0.30
    lum = shade(height, relief=52.0, ambient=0.40, diffuse=0.72, spec=0.05,
                shininess=40.0)
    albedo = 0.62 + 0.30 * weave + 0.24 * heather
    out = lum * albedo
    out *= 0.90 + 0.20 * fuzz                       # Wollflausch
    drape = fbm(h, w, 1.8, seed + 41, octaves=3, ratio=0.6)
    return out * (0.74 + 0.46 * drape)              # weicher Faltenwurf


def mat_denim(h, w, seed):
    """3/1-Koeper (Denim) mit klarer Diagonale, Slubs und Waschung. -> Streetwear."""
    scale = max(3.4, w / 105.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (yy + xx) / scale
    step = np.floor(u)
    frac = u - step
    warp_face = ((step % 4) < 3).astype(np.float32)   # 3/1 -> Kette dominiert
    groove = np.abs(frac - 0.5) * 2.0                 # Rille zwischen den Graten
    thread_y = np.sin(yy / (scale * 0.62) * math.pi) ** 2
    slub = fbm(h, w, 6, seed + 4, octaves=3, ratio=0.05)
    micro = fbm(h, w, 90, seed + 6, octaves=2)
    height = warp_face * 0.75 + (1.0 - groove) * 0.30 + thread_y * 0.18 + micro * 0.14
    lum = shade(height, relief=34.0, ambient=0.40, diffuse=0.72, spec=0.10)
    albedo = np.where(warp_face > 0.5, 0.40 + 0.26 * slub, 0.92)  # Indigo vs. ecru
    out = lum * albedo
    wear = fbm(h, w, 2.0, seed + 8, octaves=4, ratio=0.30)
    return out * (0.74 + 0.62 * wear)                 # Waschung / Whiskers


def mat_sequin(h, w, seed):
    """Ueberlappende Pailletten mit starken Zufallsreflexen. -> Partywear."""
    cell = max(14.0, w / 18.0)
    rowh = cell * 0.60
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    row = np.floor(yy / rowh)
    off = (row % 2) * cell * 0.5
    cid = np.floor((xx + off) / cell)
    fx = ((xx + off) / cell) - cid
    fy = (yy / rowh) - row
    # Scheiben ueberlappen die Reihe darunter -> Schuppenoptik
    d = np.sqrt((fx - 0.5) ** 2 + ((fy - 0.34) * 0.62) ** 2) * 1.70
    disc = np.clip((1.0 - d) * 4.0, 0.0, 1.0)
    dome = np.sqrt(np.clip(1.0 - np.clip(d, 0.0, 1.0) ** 2, 0.0, 1.0))
    ids = cid * 127.1 + row * 311.7
    r1 = np.modf(np.sin(ids) * 43758.5453)[0]          # pseudo-random je Paillette
    r2 = np.modf(np.sin(ids * 1.7 + 4.1) * 21324.113)[0]
    height = dome * 0.9 + (r1 - 0.5) * 0.12
    lum = shade(height, relief=30.0, ambient=0.20, diffuse=0.45, spec=1.5,
                shininess=7.0)
    flash = np.clip((r1 - 0.62) / 0.38, 0.0, 1.0) ** 1.3
    lum = lum * (0.40 + 1.05 * r2) + flash * 0.95
    edge = np.clip((d - 0.72) * 5.0, 0.0, 1.0) * disc
    lum = lum * (1.0 - 0.45 * edge)
    gap = 0.10 + 0.10 * fbm(h, w, 4, seed + 12, octaves=3)
    return disc * lum + (1.0 - disc) * gap


def mat_tortoise(h, w, seed):
    """Havanna-Acetat: dunkle Schollen auf Bernsteingrund, hochglaenzend. -> Brillen."""
    def patches(cells, sd, ratio, thr, sharp):
        f = warp(fbm(h, w, cells, sd, octaves=4, ratio=ratio), h, w, sd + 3,
                 strength=0.045)
        return np.clip((f - thr) * sharp, 0.0, 1.0)

    big = patches(4.0, seed, 0.55, 0.52, 6.0)
    mid = patches(8.0, seed + 7, 0.60, 0.56, 7.0)
    small = patches(17.0, seed + 17, 0.70, 0.60, 8.0)
    pattern = np.clip(big * 0.85 + mid * 0.55 + small * 0.35, 0.0, 1.0)
    height = fbm(h, w, 2.0, seed + 33, octaves=3)
    lum = shade(height, relief=14.0, ambient=0.62, diffuse=0.30, spec=0.55,
                shininess=34.0, light=(-0.40, -0.60, 0.69))
    albedo = 0.86 - 0.66 * pattern       # Bernstein -> dunkles Schildpatt-Braun
    return np.clip(lum * albedo, 0.0, 1.4)


def mat_leather(h, w, seed):
    """Genarbtes Leder mit Zellstruktur und Falten. -> Accessoires."""
    cells = ridged(h, w, 16, seed, octaves=4)
    pores = fbm(h, w, 150, seed + 5, octaves=3)
    creases = ridged(h, w, 3, seed + 17, octaves=3, ratio=0.7)
    height = (1.0 - cells) * 0.55 + pores * 0.16 + (1.0 - creases) * 0.42
    lum = shade(height, relief=68.0, ambient=0.30, diffuse=0.70, spec=0.42,
                shininess=14.0)
    patina = fbm(h, w, 2.6, seed + 23, octaves=4)
    return lum * (0.78 + 0.40 * patina)


def mat_corduroy(h, w, seed):
    """Cordsamt mit vertikalen Rippen. -> Ueber uns / Editorial."""
    wale = max(7.0, w / 34.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bend = (fbm(h, w, 2.0, seed + 31, octaves=3) - 0.5) * wale * 1.2
    rib = np.cos(((xx + bend) / wale) * 2.0 * math.pi) * 0.5 + 0.5
    pile = fbm(h, w, 130, seed + 3, octaves=3)
    height = rib ** 0.8 * 0.8 + pile * 0.20
    lum = shade(height, relief=42.0, ambient=0.32, diffuse=0.72, spec=0.30,
                shininess=18.0)
    drape = fbm(h, w, 1.7, seed + 9, octaves=3, ratio=0.55)
    return lum * (0.72 + 0.48 * drape) * (0.92 + 0.16 * pile)


def mat_corduroy_breit(h, w, seed):
    """Breitcord — ruhigeres Rippenbild für großformatige Flächen. -> Über uns."""
    wale = max(7.0, w / 14.0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bend = (fbm(h, w, 2.0, seed + 31, octaves=3) - 0.5) * wale * 1.2
    rib = np.cos(((xx + bend) / wale) * 2.0 * math.pi) * 0.5 + 0.5
    pile = fbm(h, w, 130, seed + 3, octaves=3)
    height = rib * 0.8 + pile * 0.20
    lum = shade(height, relief=28.0, ambient=0.32, diffuse=0.72, spec=0.30,
                shininess=18.0)
    drape = fbm(h, w, 1.7, seed + 9, octaves=3, ratio=0.55)
    return lum * (0.72 + 0.48 * drape) * (0.92 + 0.16 * pile)


def mat_knit(h, w, seed):
    """Rippstrick mit Maschenstruktur. -> Strick / Detailflaeche."""
    sx = max(9.0, w / 30.0)
    sy = sx * 0.78
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    row = np.floor(yy / sy)
    off = (row % 2) * sx * 0.5
    u = ((xx + off) / sx) % 1.0
    v = (yy / sy) % 1.0
    # V-foermige Masche
    leg = np.minimum(np.abs(u - 0.5) * 2.0, 1.0)
    stitch = np.clip(1.0 - np.abs(v - leg * 0.85) * 2.6, 0.0, 1.0)
    fuzz = fbm(h, w, 110, seed + 2, octaves=3)
    height = stitch * 0.85 + fuzz * 0.22
    lum = shade(height, relief=40.0, ambient=0.38, diffuse=0.74, spec=0.08)
    drape = fbm(h, w, 1.9, seed + 19, octaves=3, ratio=0.6)
    return lum * (0.76 + 0.44 * drape) * (0.90 + 0.18 * fuzz)


MATERIALS = {
    "satin": mat_satin,
    "satin_hero": mat_satin_hero,
    "herringbone": mat_wool_herringbone,
    "denim": mat_denim,
    "sequin": mat_sequin,
    "tortoise": mat_tortoise,
    "leather": mat_leather,
    "corduroy": mat_corduroy,
    "corduroy_breit": mat_corduroy_breit,
    "knit": mat_knit,
}


# --------------------------------------------------------------------------
# Grading, Korn, Ausgabe
# --------------------------------------------------------------------------

# Duotone-Rampen: (Tiefen, Mitten, Lichter, Position der Mitten)
# Alle Rampen bleiben in der warmen Markenfamilie, damit das Bildraster ruhig wirkt.
GRADES = {
    "terracotta": ((0x2A, 0x1B, 0x16), (0xA8, 0x52, 0x30), (0xF7, 0xF0, 0xE4), 0.55),
    "bordeaux":   ((0x21, 0x11, 0x17), (0x7B, 0x28, 0x3A), (0xF4, 0xE9, 0xDC), 0.55),
    "sepia":      ((0x24, 0x1D, 0x18), (0x8C, 0x6C, 0x50), (0xF7, 0xF1, 0xE6), 0.52),
    "umber":      ((0x1F, 0x18, 0x14), (0x6E, 0x4E, 0x38), (0xF2, 0xE9, 0xDA), 0.50),
    "amber":      ((0x2B, 0x18, 0x0E), (0xB0, 0x71, 0x2C), (0xF8, 0xF1, 0xE2), 0.55),
    "ash":        ((0x20, 0x1E, 0x1D), (0x77, 0x6E, 0x67), (0xF4, 0xEF, 0xE6), 0.52),
    "bordeaux2":  ((0x1C, 0x0C, 0x12), (0x6B, 0x1F, 0x33), (0xD8, 0xA8, 0x8E), 0.62),
    "indigo":     ((0x22, 0x25, 0x2E), (0x58, 0x62, 0x74), (0xEC, 0xE4, 0xD6), 0.52),
    "amber2":     ((0x2A, 0x15, 0x0B), (0x9C, 0x5E, 0x24), (0xE8, 0xB4, 0x62), 0.58),
}


def duotone(lum: np.ndarray, grade: str) -> np.ndarray:
    """Bildet Luminanz auf eine 3-Stopp-Farbrampe ab."""
    lo, mid, hi, pos = GRADES[grade]
    x = np.clip(lum, 0.0, 1.0)
    lo = np.array(lo, np.float32) / 255.0
    mid = np.array(mid, np.float32) / 255.0
    hi = np.array(hi, np.float32) / 255.0

    t1 = np.clip(x / pos, 0.0, 1.0)[..., None]
    t2 = np.clip((x - pos) / (1.0 - pos), 0.0, 1.0)[..., None]
    t1 = t1 * t1 * (3.0 - 2.0 * t1)
    t2 = t2 * t2 * (3.0 - 2.0 * t2)
    low = lo + (mid - lo) * t1
    high = mid + (hi - mid) * t2
    m = (x >= pos)[..., None]
    return np.where(m, high, low)


def levels(lum, black=0.0, white=1.0, gamma=1.0, contrast=1.0, pivot=0.5):
    x = (lum - black) / max(1e-6, (white - black))
    x = np.clip(x, 0.0, 1.0)
    if gamma != 1.0:
        x = x ** gamma
    if contrast != 1.0:
        x = np.clip((x - pivot) * contrast + pivot, 0.0, 1.0)
    return x


def bloom(rgb: np.ndarray, amount=0.14, threshold=0.72, radius=None) -> np.ndarray:
    """Sanftes Halation-Leuchten in den Lichtern - analoge Note."""
    if amount <= 0:
        return rgb
    h, w = rgb.shape[:2]
    radius = radius or max(2, int(w * 0.012))
    lum = rgb.mean(axis=2)
    mask = np.clip((lum - threshold) / max(1e-6, 1.0 - threshold), 0.0, 1.0)
    src = (rgb * mask[..., None] * 255.0).clip(0, 255).astype(np.uint8)
    blurred = Image.fromarray(src, "RGB").filter(
        __import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(radius)
    )
    b = np.asarray(blurred, np.float32) / 255.0
    return np.clip(rgb + b * amount, 0.0, 1.0)


def vignette(rgb: np.ndarray, strength=0.20, softness=1.35) -> np.ndarray:
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    r = np.sqrt(nx * nx + ny * ny) / math.sqrt(2.0)
    v = 1.0 - strength * np.clip(r, 0.0, 1.0) ** softness
    return rgb * v[..., None]


def film_grain(rgb: np.ndarray, amount=0.030, seed=1) -> np.ndarray:
    """Luminanzabhaengiges Korn - in den Mitten am staerksten, wie echter Film."""
    h, w = rgb.shape[:2]
    g = np.random.default_rng(seed)
    noise = g.normal(0.0, 1.0, (h, w, 3)).astype(np.float32)
    # Kanaele leicht entkoppeln (echtes Korn ist nicht rein monochrom)
    mono = noise.mean(axis=2, keepdims=True)
    noise = mono * 0.72 + noise * 0.28
    lum = rgb.mean(axis=2, keepdims=True)
    weight = 1.0 - np.abs(lum - 0.5) * 1.55        # Mitten am koernigsten
    return np.clip(rgb + noise * amount * np.clip(weight, 0.12, 1.0), 0.0, 1.0)


def render(spec) -> np.ndarray:
    """Rendert eine Materialaufnahme in voller Aufloesung (ohne Korn)."""
    w = spec["render_w"]
    h = int(round(w * spec["ratio_h"] / spec["ratio_w"]))
    lum = MATERIALS[spec["material"]](h, w, spec["seed"])
    lum = levels(lum, **spec.get("levels", {}))
    rgb = duotone(lum, spec["grade"])
    rgb = bloom(rgb, amount=spec.get("bloom", 0.13))
    rgb = vignette(rgb, strength=spec.get("vignette", 0.20))
    return rgb


def write_variants(rgb: np.ndarray, name: str, widths, seed=1, grain=0.030):
    """Skaliert, koernt und schreibt AVIF/WebP/JPEG fuer jede Zielbreite."""
    h0, w0 = rgb.shape[:2]
    base = Image.fromarray((rgb * 255.0).round().clip(0, 255).astype(np.uint8), "RGB")
    written = []
    for tw in widths:
        th = int(round(tw * h0 / w0))
        im = base.resize((tw, th), Image.LANCZOS)
        arr = np.asarray(im, np.float32) / 255.0
        arr = film_grain(arr, amount=grain, seed=seed + tw)
        im = Image.fromarray((arr * 255.0).round().clip(0, 255).astype(np.uint8), "RGB")
        stem = os.path.join(OUT, f"{name}-{tw}")
        im.save(stem + ".avif", quality=58, speed=5)
        im.save(stem + ".webp", quality=76, method=6)
        im.save(stem + ".jpg", quality=80, optimize=True, progressive=True)
        written.append((tw, th))
    return written


# --------------------------------------------------------------------------
# Asset-Definitionen
# --------------------------------------------------------------------------

CAT_W = [420, 640, 900]
DETAIL_W = [360, 540, 720]

ASSETS = [
    # Hero - fliessender Satin im Streiflicht, quer (Desktop)
    dict(name="hero", material="satin_hero", grade="terracotta", ratio_w=3, ratio_h=2,
         render_w=2560, widths=[1200, 1600, 2000, 2560], seed=1021,
         levels=dict(black=0.04, white=0.92, gamma=1.02, contrast=1.14),
         vignette=0.26, bloom=0.15, grain=0.028),
    # Hero - hochkant (Mobile)
    dict(name="hero-portrait", material="satin_hero", grade="terracotta", ratio_w=4, ratio_h=5,
         render_w=1200, widths=[640, 900, 1200], seed=1187,
         levels=dict(black=0.04, white=0.92, gamma=1.02, contrast=1.14),
         vignette=0.24, bloom=0.15, grain=0.030),
    # Editorial-Bild "Ueber uns"
    dict(name="about", material="corduroy_breit", grade="umber", ratio_w=4, ratio_h=5,
         render_w=1680, widths=[560, 840, 1120], seed=2203,
         levels=dict(black=0.00, white=1.00, gamma=0.94, contrast=0.90),
         vignette=0.20, grain=0.030),
    # Kategorien
    dict(name="cat-kleider", material="satin_hero", grade="bordeaux2", ratio_w=4, ratio_h=5,
         render_w=1800, widths=CAT_W, seed=3301,
         levels=dict(black=0.04, white=0.86, gamma=1.06, contrast=1.12),
         bloom=0.12, grain=0.032),
    dict(name="cat-jacken", material="herringbone", grade="sepia", ratio_w=4, ratio_h=5,
         render_w=1800, widths=CAT_W, seed=3407,
         levels=dict(black=0.10, white=0.95, gamma=1.00, contrast=1.16), grain=0.032),
    dict(name="cat-streetwear", material="denim", grade="indigo", ratio_w=4, ratio_h=5,
         render_w=1800, widths=CAT_W, seed=3511,
         levels=dict(black=0.06, white=0.96, gamma=0.98, contrast=1.12), grain=0.032),
    dict(name="cat-partywear", material="sequin", grade="amber", ratio_w=4, ratio_h=5,
         render_w=1800, widths=CAT_W, seed=3617,
         levels=dict(black=0.02, white=0.99, gamma=1.02, contrast=1.04),
         bloom=0.22, grain=0.030),
    dict(name="cat-brillen", material="tortoise", grade="amber2", ratio_w=4, ratio_h=5,
         render_w=1800, widths=CAT_W, seed=3719,
         levels=dict(black=0.08, white=0.95, gamma=1.02, contrast=1.12),
         bloom=0.10, grain=0.030),
    dict(name="cat-accessoires", material="leather", grade="umber", ratio_w=4, ratio_h=5,
         render_w=1800, widths=CAT_W, seed=3823,
         levels=dict(black=0.07, white=0.96, gamma=0.98, contrast=1.14), grain=0.034),
    # Detailstreifen (quadratisch)
    dict(name="detail-strick", material="knit", grade="sepia", ratio_w=1, ratio_h=1,
         render_w=1440, widths=DETAIL_W, seed=4409,
         levels=dict(black=0.08, white=0.96, contrast=1.12), grain=0.032),
    dict(name="detail-cord", material="corduroy", grade="bordeaux2", ratio_w=1, ratio_h=1,
         render_w=1440, widths=DETAIL_W, seed=4513,
         levels=dict(black=0.05, white=0.88, gamma=1.04, contrast=1.12), grain=0.032),
    dict(name="detail-seide", material="satin", grade="amber2", ratio_w=1, ratio_h=1,
         render_w=1440, widths=DETAIL_W, seed=4621,
         levels=dict(black=0.05, white=0.92, gamma=1.02, contrast=1.10),
         bloom=0.16, grain=0.030),
]


# --------------------------------------------------------------------------
# Schrift (fuer OG-Bild und Icons)
# --------------------------------------------------------------------------


def static_font(axes: dict, out_name: str) -> str:
    """Instanziiert eine statische TTF aus der variablen Fraunces fuer PIL."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    src = os.path.join(ROOT, "assets", "fonts", "fraunces-latin-var.woff2")
    tmp = os.path.join("/tmp", out_name)
    if os.path.exists(tmp):
        return tmp
    f = TTFont(src)
    inst = instancer.instantiateVariableFont(f, axes, inplace=False)
    inst.flavor = None
    inst.save(tmp)
    return tmp


def draw_star(d, cx, cy, r, fill, points=5):
    """Zeichnet einen Stern - die Schrift-Subsets enthalten kein U+2605."""
    pts = []
    for i in range(points * 2):
        rad = r if i % 2 == 0 else r * 0.42
        a = -math.pi / 2 + i * math.pi / points
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=fill)


def make_og_image():
    """Open-Graph-Bild 1200x630 mit Wortmarke."""
    from PIL import ImageDraw, ImageFont
    spec = dict(name="og", material="satin_hero", grade="terracotta", ratio_w=1200,
                ratio_h=630, render_w=1200, seed=5501,
                levels=dict(black=0.04, white=0.92, gamma=1.02, contrast=1.14),
                vignette=0.30, bloom=0.16)
    rgb = render(spec)
    h, w = rgb.shape[:2]

    # Abdunkelnder Verlauf von unten fuer Textkontrast
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    scrim = np.clip((yy - 0.10) / 0.90, 0.0, 1.0) ** 1.25
    ink = np.array([0x22, 0x1D, 0x1A], np.float32) / 255.0
    rgb = rgb * (1.0 - scrim * 0.90) + ink * (scrim * 0.90)
    rgb = film_grain(rgb, amount=0.026, seed=77)

    im = Image.fromarray((rgb * 255).round().clip(0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    display = ImageFont.truetype(static_font({"wght": 600, "opsz": 120}, "fraunces-og.ttf"), 96)
    small = ImageFont.truetype(static_font({"wght": 400, "opsz": 20}, "fraunces-sm.ttf"), 31)

    cream = (0xF7, 0xF1, 0xE7)
    terra = (0xD8, 0x8A, 0x63)
    d.text((78, 300), "Vintage", font=display, fill=cream)
    d.text((78, 400), "Clothing Store", font=display, fill=cream)
    d.text((82, 246), "BERLIN · MITTE", font=small, fill=terra)
    tail = "Weinbergsweg 22  ·  5,0"
    d.text((82, 528), tail, font=small, fill=(0xD9, 0xCD, 0xBD))
    star_x = 82 + d.textlength(tail, font=small) + 18
    draw_star(d, star_x, 545, 13, (0xD8, 0x9A, 0x3E))
    d.text((star_x + 24, 528), "bei 133 Google-Bewertungen", font=small,
           fill=(0xD9, 0xCD, 0xBD))
    # feine Linie als redaktionelles Detail
    d.line([(82, 292), (1118, 292)], fill=(0x7A, 0x4B, 0x38), width=1)
    im.save(os.path.join(OUT, "og-image.jpg"), quality=86, optimize=True, progressive=True)
    return im.size


def make_icons():
    """Favicon-/App-Icons: Wortmarke V auf Bordeaux."""
    from PIL import ImageDraw, ImageFont
    font_path = static_font({"wght": 600, "opsz": 72}, "fraunces-icon.ttf")
    bg = (0x5E, 0x21, 0x30)
    fg = (0xF7, 0xF1, 0xE7)

    def draw_icon(size, radius_ratio, pad_ratio, name, bleed=False):
        ss = 4
        s = size * ss
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if bleed:
            d.rectangle([0, 0, s, s], fill=bg + (255,))
        else:
            r = int(s * radius_ratio)
            d.rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=bg + (255,))
        fs = int(s * (1.0 - 2 * pad_ratio))
        f = ImageFont.truetype(font_path, fs)
        bb = d.textbbox((0, 0), "V", font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text(((s - tw) / 2 - bb[0], (s - th) / 2 - bb[1]), "V", font=f, fill=fg + (255,))
        im = im.resize((size, size), Image.LANCZOS)
        im.save(os.path.join(ROOT, name))
        return name

    out = [
        draw_icon(180, 0.0, 0.20, "apple-touch-icon.png", bleed=True),
        draw_icon(192, 0.22, 0.22, "assets/img/icon-192.png"),
        draw_icon(512, 0.22, 0.22, "assets/img/icon-512.png"),
        draw_icon(512, 0.0, 0.30, "assets/img/icon-maskable-512.png", bleed=True),
    ]
    # klassisches .ico mit mehreren Groessen
    ico = Image.open(os.path.join(ROOT, "assets/img/icon-512.png"))
    ico.save(os.path.join(ROOT, "favicon.ico"),
             sizes=[(16, 16), (32, 32), (48, 48)])
    return out


def make_grain_tile():
    """Kachelbares Korn fuer den globalen CSS-Overlay.

    Graustufen statt RGBA: Mittelgrau ist unter mix-blend-mode:overlay neutral,
    Abweichungen erzeugen das Korn. Ein Kanal statt vier spart rund 75 % Gewicht.
    """
    n = 160
    g = np.random.default_rng(9).normal(128.0, 30.0, (n, n))
    # Auf wenige Stufen quantisieren - komprimiert deutlich besser, sichtbar identisch
    g = np.round(np.clip(g, 60, 196) / 4.0) * 4.0
    Image.fromarray(g.astype(np.uint8), "L").save(
        os.path.join(OUT, "grain.png"), optimize=True, compress_level=9)


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = {}
    for spec in ASSETS:
        rgb = render(spec)
        sizes = write_variants(rgb, spec["name"], spec["widths"],
                               seed=spec["seed"], grain=spec.get("grain", 0.030))
        manifest[spec["name"]] = {
            "material": spec["material"], "grade": spec["grade"],
            "ratio": f'{spec["ratio_w"]}:{spec["ratio_h"]}',
            "sizes": [{"w": w, "h": h} for w, h in sizes],
        }
        print(f'  {spec["name"]:<20} {spec["material"]:<12} {sizes[-1][0]}x{sizes[-1][1]}')
    print("  og-image             satin       %dx%d" % make_og_image())
    make_icons()
    make_grain_tile()
    with open(os.path.join(ROOT, "tools", "bild-manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
    print("fertig.")


if __name__ == "__main__":
    main()
