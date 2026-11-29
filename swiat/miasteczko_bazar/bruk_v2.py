#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Wywołanie: python -B swiat/miasteczko_bazar/bruk_v2.py [wyjście.png] [bok_liczenia=2048] [kamieni_na_bok=10] [ziarno=21] [bok_wyjścia=1024]
# Bruk v2 (Karol 29.11: „trawy pomiędzy, pęknięcia, żeby nie wyglądało plain, repeating”): kolorowa, bezszwowa mapa
# kocich łbów — 10 × 10 kamieni w kilku odcieniach, pęknięcia na części kamieni, trawa w fugach (kępami), mech.
# Wszystko liczone na torusie (szum okresowy, rysunek na płótnie 3 × 3 i środek), więc szwów nie ma.
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "assets", "processed", "LowPolyTextures", "LpM02_BrukZTrawa.png")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
k = int(sys.argv[3]) if len(sys.argv) > 3 else 10
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 21
DOCEL = int(sys.argv[5]) if len(sys.argv) > 5 else 1024
rng = np.random.default_rng(SEED)
SK = 4.0 / k

# --- punkty i relaksacja Lloyda na torusie (siatka pomocnicza 256)
pts = np.array([((i + 0.5) / k, (j + 0.5) / k) for i in range(k) for j in range(k)]) + rng.uniform(-0.38, 0.38, (k * k, 2)) / k
pts %= 1.0
M = 256
yy, xx = (np.mgrid[0:M, 0:M] + 0.5) / M
for _ in range(2):
    d = np.full((M, M), 9.0); idx = np.zeros((M, M), int)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xx - px); dx = np.minimum(dx, 1 - dx)
        dy = np.abs(yy - py); dy = np.minimum(dy, 1 - dy)
        dd = dx * dx + dy * dy
        m = dd < d; d[m] = dd[m]; idx[m] = i
    for i in range(len(pts)):
        m = idx == i
        if m.any():
            ax = 2 * np.pi * xx[m]; ay = 2 * np.pi * yy[m]
            pts[i, 0] = (np.arctan2(np.sin(ax).mean(), np.cos(ax).mean()) / (2 * np.pi)) % 1.0
            pts[i, 1] = (np.arctan2(np.sin(ay).mean(), np.cos(ay).mean()) / (2 * np.pi)) % 1.0

# --- pełna rozdzielczość
yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N
d1 = np.full((N, N), 9.0, np.float32); d2 = np.full((N, N), 9.0, np.float32); idx = np.zeros((N, N), np.int32)
for i, (px, py) in enumerate(pts):
    dx = np.abs(xx - px); dx = np.minimum(dx, 1 - dx)
    dy = np.abs(yy - py); dy = np.minimum(dy, 1 - dy)
    dd = np.sqrt(dx * dx + dy * dy).astype(np.float32)
    m1 = dd < d1
    d2 = np.where(m1, d1, np.minimum(d2, dd)); idx = np.where(m1, i, idx); d1 = np.where(m1, dd, d1)
brzeg = (d2 - d1) / 2 * N
FUGA = N * 0.012 * SK
R = int(N * 0.09 * SK)
yk, xk = np.mgrid[-R:R + 1, -R:R + 1]
dysk = xk * xk + yk * yk <= R * R
kamien = brzeg > FUGA
kamien = ndimage.binary_opening(np.pad(kamien, R, mode="wrap"), structure=dysk)[R:-R, R:-R]
lab, n = ndimage.label(np.tile(kamien, (3, 3)))
rozm = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
male = [i + 1 for i, s in enumerate(rozm) if s < 0.15 * np.median(rozm)]
kamien = ~np.isin(lab, male)[N:2 * N, N:2 * N] & kamien
kamien = ndimage.binary_opening(np.pad(kamien, R, mode="wrap"), structure=dysk)[R:-R, R:-R]
wew = ndimage.distance_transform_edt(np.tile(kamien, (3, 3)))[N:2 * N, N:2 * N]
KRESKA = N * 0.009 * SK
FAZA = N * 0.03 * SK
gy, gx = np.gradient(np.clip(np.tile(wew, (3, 3)), 0, FAZA))
gx = gx[N:2 * N, N:2 * N]; gy = gy[N:2 * N, N:2 * N]
swiatlo = np.clip(-gx * 0.7 - gy * 0.7, -1, 1)


def szum(skala, ziarno):
    """Okresowy gładki szum 0..1 (losowe pole + rozmycie Gaussa z zawijaniem)."""
    r = np.random.default_rng(ziarno).random((N // 8, N // 8))
    s = ndimage.gaussian_filter(r, skala / 8, mode="wrap")
    s = (s - s.min()) / (s.max() - s.min())
    return np.asarray(Image.fromarray((s * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)) / 255.0


# --- kolory kamieni: kilka odcieni (ciepła szarość, chłodna szarość, beż, ciemniejszy, rdzawy)
PALETA = np.array([[201, 193, 180], [186, 186, 182], [206, 192, 166], [166, 158, 146], [196, 168, 146], [214, 208, 198]]) / 255.0
WAGI = np.array([0.30, 0.22, 0.18, 0.14, 0.06, 0.10])
kol = PALETA[rng.choice(len(PALETA), len(pts), p=WAGI)] * rng.uniform(0.94, 1.04, (len(pts), 1))
baza = kol[idx]
jasn = 1.0 + 0.16 * swiatlo * (wew < FAZA) + 0.06 * ((wew > KRESKA) & (wew < KRESKA + N * 0.012 * SK) & (swiatlo > 0.3))
rgb = baza * jasn[..., None]
# lekka faktura kamienia (drobny szum)
rgb *= (0.97 + 0.06 * szum(6, SEED + 1))[..., None]

# --- trawa w fugach i mech: kępami (szum dużej skali)
kepy = szum(90, SEED + 2)
trawa_strefa = kepy > 0.65
fuga = ~kamien
FUGA_KOL = np.array([126, 116, 104]) / 255.0
TRAWA = np.array([104, 160, 72]) / 255.0
TRAWA_C = np.array([70, 120, 52]) / 255.0
plam = szum(4, SEED + 3)
trawa_kol = TRAWA * (0.85 + 0.3 * plam)[..., None] * (1 - 0.0) + 0
g = np.where((fuga & trawa_strefa)[..., None], np.where((plam > 0.55)[..., None], trawa_kol, TRAWA_C), FUGA_KOL)
rgb = np.where(fuga[..., None], g, rgb)
# mech na kamieniach w kępach: przy brzegu kamienia, od dołu-prawej (w cieniu)
mech = kamien & trawa_strefa & (wew < FAZA * 1.6) & (swiatlo < 0.05) & (szum(10, SEED + 4) > 0.45)
rgb = np.where(mech[..., None], rgb * 0.55 + np.array([96, 140, 70]) / 255.0 * 0.45, rgb)

# --- rysunek na płótnie 3 × 3 (pęknięcia, źdźbła), potem środek → bezszwowo
W3 = 3 * N
peka = Image.new("L", (W3, W3), 0)
dp = ImageDraw.Draw(peka)
zdz_c = Image.new("L", (W3, W3), 0)   # kontur źdźbeł
zdz = Image.new("L", (W3, W3), 0)     # wypełnienie źdźbeł
dzc = ImageDraw.Draw(zdz_c); dz = ImageDraw.Draw(zdz)
srodki = ndimage.center_of_mass(np.ones((N, N)), idx, range(len(pts)))
promien = N / k * 0.42
lw = max(2, int(KRESKA * 0.55))
for i, (px, py) in enumerate(pts):
    cx, cy = px * N, py * N
    if rng.random() < 0.12:       # pęknięcie: łamana przez kamień + odnoga
        a = rng.uniform(0, np.pi)
        L = promien * rng.uniform(0.7, 1.1)
        p0 = np.array([cx - np.cos(a) * L, cy - np.sin(a) * L])
        kroki = [p0]
        for s in range(1, 5):
            t = s / 4
            q = np.array([cx + np.cos(a) * L * (2 * t - 1), cy + np.sin(a) * L * (2 * t - 1)]) + rng.normal(0, promien * 0.12, 2)
            kroki.append(q)
        gal = [kroki[2], kroki[2] + np.array([np.cos(a + 1.1), np.sin(a + 1.1)]) * promien * 0.45]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                off = np.array([ox + N, oy + N])
                dp.line([tuple(p + off) for p in kroki], fill=255, width=lw, joint="curve")
                dp.line([tuple(p + off) for p in gal], fill=255, width=max(1, lw - 1))
# źdźbła trawy w strefach kęp, przy fugach
fy, fx = np.nonzero(fuga & trawa_strefa)
if len(fx):
    wyb = rng.choice(len(fx), size=min(len(fx), int(k * k * 2.2)), replace=False)
    h = N / k * 0.16
    for j in wyb:
        x0, y0 = fx[j], fy[j]
        for b in range(3):
            a = -np.pi / 2 + rng.uniform(-0.7, 0.7)
            L = h * rng.uniform(0.6, 1.1)
            x1, y1 = x0 + np.cos(a) * L, y0 + np.sin(a) * L
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    X0, Y0, X1, Y1 = x0 + ox + N, y0 + oy + N, x1 + ox + N, y1 + oy + N
                    dzc.line([(X0, Y0), (X1, Y1)], fill=255, width=lw + 3)
                    dz.line([(X0, Y0), (X1, Y1)], fill=255, width=max(2, lw))
peka = np.asarray(peka)[N:2 * N, N:2 * N] > 0
peka &= kamien & (wew > KRESKA * 1.2)
zc = np.asarray(zdz_c)[N:2 * N, N:2 * N] > 0
zw = np.asarray(zdz)[N:2 * N, N:2 * N] > 0
INK = np.array([58, 51, 48]) / 255.0
rgb = np.where(peka[..., None], rgb * 0.35 + INK * 0.65, rgb)
# kreska kamieni
rgb = np.where((kamien & (wew <= KRESKA))[..., None], INK, rgb)
# źdźbła na wierzchu (kontur + wypełnienie)
rgb = np.where(zc[..., None], INK * 0.8 + TRAWA_C * 0.2, rgb)
rgb = np.where(zw[..., None], TRAWA * 1.08, rgb)
rgb = np.clip(rgb, 0, 1)
im = Image.fromarray((rgb * 255).round().astype(np.uint8), "RGB")
if DOCEL != N:
    im = im.resize((DOCEL, DOCEL), Image.LANCZOS)
im.save(out, optimize=True)
print("zapisano", out, DOCEL, "kamieni", len(pts))
