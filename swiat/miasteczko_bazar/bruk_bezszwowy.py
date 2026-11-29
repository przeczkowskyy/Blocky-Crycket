#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bezszwowa mapa kocich łbów dla bruku placu (29.11.2026, Karol: „Bloki drogi, tekstury się nie łączą w całość”).

Obraz Lp/CsTex bruku nie łączy się na brzegach (kamienie ucięte prostą linią co kafel). Ta mapa jest rysowana
skryptem: komórki Voronoi na torusie (wzór zawija się przez krawędź, więc szwów nie ma z założenia), zaokrąglone
kamienie, ciemna kreska, delikatne fazowanie (światło z lewej góry). Szara — kolor daje część (generuj.KOLOR_BRUKU).

    python -B swiat/miasteczko_bazar/bruk_bezszwowy.py [wyjście.png] [bok_liczenia] [kamieni] [ziarno] [bok_wyjścia]
    domyślnie: assets/processed/LowPolyTextures/LpM01_BrukBezSzwu.png 1024 36 11 512
Wgrana do Roblox po zgodzie Karola (rejestr assets/processed/LowPolyTextures/obrazy.json, klucz LpM01_BrukBezSzwu);
wariant BrukPlac w tekstury.json (pole obraz_lp).
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "assets", "processed", "LowPolyTextures", "LpM01_BrukBezSzwu.png")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
LICZBA = int(sys.argv[3]) if len(sys.argv) > 3 else 36
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 11
rng = np.random.default_rng(SEED)

# punkty: siatka z rozrzutem + relaksacja Lloyda na torusie (równe, ale nieregularne kamienie)
k = int(round(np.sqrt(LICZBA)))
pts = np.array([((i + 0.5) / k, (j + 0.5) / k) for i in range(k) for j in range(k)]) + rng.uniform(-0.35, 0.35, (k * k, 2)) / k
pts %= 1.0
M = 256
yy, xx = np.mgrid[0:M, 0:M] / M
for _ in range(3):
    d = np.full((M, M), 9.0); idx = np.zeros((M, M), int)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xx - px); dx = np.minimum(dx, 1 - dx)
        dy = np.abs(yy - py); dy = np.minimum(dy, 1 - dy)
        dd = dx * dx + dy * dy
        m = dd < d; d[m] = dd[m]; idx[m] = i
    for i in range(len(pts)):
        m = idx == i
        if not m.any():
            continue
        # średnia kołowa (torus)
        ang_x = 2 * np.pi * xx[m]; ang_y = 2 * np.pi * yy[m]
        pts[i, 0] = (np.arctan2(np.sin(ang_x).mean(), np.cos(ang_x).mean()) / (2 * np.pi)) % 1.0
        pts[i, 1] = (np.arctan2(np.sin(ang_y).mean(), np.cos(ang_y).mean()) / (2 * np.pi)) % 1.0

# pełna rozdzielczość: d1, d2 (najbliższy i drugi) i numer komórki
yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N
d1 = np.full((N, N), 9.0); d2 = np.full((N, N), 9.0); idx = np.zeros((N, N), int)
for i, (px, py) in enumerate(pts):
    dx = np.abs(xx - px); dx = np.minimum(dx, 1 - dx)
    dy = np.abs(yy - py); dy = np.minimum(dy, 1 - dy)
    dd = np.sqrt(dx * dx + dy * dy)
    m1 = dd < d1
    d2 = np.where(m1, d1, np.minimum(d2, dd))
    idx = np.where(m1, i, idx)
    d1 = np.where(m1, dd, d1)
brzeg = (d2 - d1) / 2 * N                       # odległość (px) od granicy komórek
SK = 4.0 / k                                    # skala detali względem kamienia (wzór: 4 × 4 kamienie)
FUGA = N * 0.012 * SK
kamien = brzeg > FUGA
# zaokrąglenie rogów: otwarcie dyskiem na torusie
R = int(N * 0.09 * SK)
yk, xk = np.mgrid[-R:R + 1, -R:R + 1]
dysk = xk * xk + yk * yk <= R * R
kamien = ndimage.binary_opening(np.pad(kamien, R, mode="wrap"), structure=dysk)[R:-R, R:-R]
# usuń zadziory: składowe mniejsze niż 15% mediany kamienia (liczone na kafelku 3x3 — zawijanie)
lab, n = ndimage.label(np.tile(kamien, (3, 3)))
rozm = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
male = [i + 1 for i, s in enumerate(rozm) if s < 0.15 * np.median(rozm)]
kamien = ~np.isin(lab, male)[N:2 * N, N:2 * N] & kamien
# zaokrąglij jeszcze raz po usunięciu
kamien = ndimage.binary_opening(np.pad(kamien, R, mode="wrap"), structure=dysk)[R:-R, R:-R]
# odległość od brzegu kamienia (wewnątrz), liczona na kafelku 3x3, żeby zawijała się przez krawędź
duzy = np.tile(kamien, (3, 3))
wew = ndimage.distance_transform_edt(duzy)[N:2 * N, N:2 * N]
KRESKA = N * 0.009 * SK
FAZA = N * 0.03 * SK
# normalne z gradientu odległości (fazowanie przy brzegu)
gy, gx = np.gradient(np.clip(np.tile(wew, (3, 3)), 0, FAZA))
gx = gx[N:2 * N, N:2 * N]; gy = gy[N:2 * N, N:2 * N]
swiatlo = (-gx * 0.7 - gy * 0.7)                # światło z lewej góry: gradient w stronę środka kamienia
odcien = rng.uniform(0.86, 0.97, len(pts))
baza = odcien[idx]
jasn = baza + 0.10 * np.clip(swiatlo, -1, 1) * (wew < FAZA)
# lekki połysk: jaśniejszy łuk przy lewej górnej krawędzi wewnątrz kamienia
jasn += 0.05 * ((wew > KRESKA) & (wew < KRESKA + N * 0.012 * SK) & (swiatlo > 0.3))
img = np.where(kamien, jasn, 0.74)              # fuga
img = np.where(kamien & (wew <= KRESKA), 0.20, img)   # kreska
img = np.clip(img, 0, 1)
# kreska lekko fioletowo-ciemna jak reszta map (2E2022 po przemnożeniu kolorem części)
rgb = np.dstack([img, img * 0.985, img * 1.0])
im = Image.fromarray((rgb * 255).round().astype(np.uint8), "RGB")
DOCEL = int(sys.argv[5]) if len(sys.argv) > 5 else 512
if DOCEL != N:
    im = im.resize((DOCEL, DOCEL), Image.LANCZOS)
im.save(out, optimize=True)
print("zapisano", os.path.relpath(out, REPO), DOCEL, "px, kamieni", len(pts))
