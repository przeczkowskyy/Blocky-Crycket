# -*- coding: utf-8 -*-
"""Rozsuwa płaskie płaszczyzny gruntu, żeby nie migotały (z-fighting). Paweł, 16.12.2026: „tekstury gliczują”.

Bierze wszystkie części z poziomym wierzchem do Y_MAX (plamy, ścieżka, krążki, kafle) od najniższej i — tam, gdzie leżą na
części INNEGO koloru bliżej niż ODSTEP — podnosi wierzch do „dolna + ODSTEP”. Dół zostaje na miejscu (część grubieje),
więc nic nie zawisa nad ziemią. Kolejność warstw się nie zmienia. Wołane przez przycinarkę dla krain ze `styl_wlasny`.
Kontrola wyniku: swiat/biomy/migotanie.py."""
import numpy as np

from swiat.biomy.migotanie import wierzch
from swiat.las_pas.zasady import macierz

ODSTEP, Y_MAX, KROK = 0.05, 0.62, 0.2


def rozwarstw(d, odstep=ODSTEP, y_max=Y_MAX, krok=KROK):
    """Zmienia d["czesci"] w miejscu. Zwraca (ile części podniesionych, największe podniesienie)."""
    cz = d["czesci"]
    pl = []
    for i, c in enumerate(cz):
        if c[13] >= 0.98:
            continue
        R = np.array(macierz(c[5], c[6], c[7]))
        t = wierzch(c, R)
        if t and -0.6 < t[0] <= y_max:
            pl.append((t[0], i, t, 0 if c[0] == 2 else int(np.argmax(np.abs(R[1])))))
    if not pl:
        return 0, 0.0
    x0, z0 = min(p[2][1][0] for p in pl), min(p[2][1][2] for p in pl)
    nx = int((max(p[2][1][1] for p in pl) - x0) / krok) + 2
    nz = int((max(p[2][1][3] for p in pl) - z0) / krok) + 2
    H = np.full((nx, nz), -9.0, np.float32)
    Kl = np.full((nx, nz), -1, np.int32)
    kol = {}
    n, maks = 0, 0.0
    for y, i, (_, (a, b, e, f), w), os_ in sorted(pl, key=lambda p: (p[0], p[1])):
        c = cz[i]
        k = kol.setdefault((c[11], c[12]), len(kol))
        ia, ib = max(0, int((a - x0) / krok)), int((b - x0) / krok) + 2
        ja, jb = max(0, int((e - z0) / krok)), int((f - z0) / krok) + 2
        h, kk = H[ia:ib, ja:jb], Kl[ia:ib, ja:jb]
        m = w((x0 + np.arange(ia, ia + h.shape[0]) * krok)[:, None], (z0 + np.arange(ja, ja + h.shape[1]) * krok)[None, :])
        if not m.any():
            continue
        inne = m & (kk != k) & (kk >= 0)
        nowy = y
        if inne.any():
            nowy = max(y, round(float(h[inne].max()) + odstep, 3))
        if nowy > y + 1e-4:
            dy = nowy - y
            c[3] = round(c[3] + dy / 2.0, 3)
            c[8 + os_] = round(c[8 + os_] + dy, 3)
            n += 1
            maks = max(maks, dy)
        wyzej = m & (h <= nowy)
        h[wyzej], kk[wyzej] = nowy, k
    return n, maks
