# -*- coding: utf-8 -*-
"""Rozsuwa płaskie płaszczyzny gruntu, żeby nie migotały (z-fighting). Paweł, 16.12.2026: „tekstury gliczują”.

Bierze wszystkie części z poziomym wierzchem do Y_MAX (plamy, ścieżka, krążki, kafle) od najniższej i — tam, gdzie leżą na
części INNEGO koloru bliżej niż ODSTEP — podnosi wierzch do „dolna + ODSTEP”. Dół zostaje na miejscu (część grubieje),
więc nic nie zawisa nad ziemią. Kolejność warstw się nie zmienia. Wołane przez przycinarkę dla krain ze `styl_wlasny`.
Kontrola wyniku: swiat/biomy/migotanie.py."""
import numpy as np

from swiat.biomy.migotanie import wierzch
from swiat.las_pas.zasady import macierz
from tools.zfighting import znajdz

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


def _trojkat(c, R):
    """Jak `wierzch`, dla klina leżącego płasko (oś X pionowo) — z takich trójkątów są polanki."""
    if c[0] != 3 or abs(R[1][0]) < 0.9999:
        return None
    (x, y, z), (sx, sy, sz) = c[2:5], c[8:11]
    a, b = R[:, 1], R[:, 2]
    ex, ez = abs(a[0]) * sy / 2 + abs(b[0]) * sz / 2, abs(a[2]) * sy / 2 + abs(b[2]) * sz / 2

    def w(X, Z):
        ly, lz = (X - x) * a[0] + (Z - z) * a[2], (X - x) * b[0] + (Z - z) * b[2]
        return (np.abs(ly) <= sy / 2) & (np.abs(lz) <= sz / 2) & (ly / sy <= lz / sz)

    return y + sx / 2.0, (x - ex, x + ex, z - ez, z + ez), w


def rozwarstw_warstwami(d, pod=(), odstep=ODSTEP, y_max=Y_MAX, krok=KROK):
    """Jak `rozwarstw`, ale bez łańcuchów (24.12.2026, Dżungla: posadzka ruin — płyty zachodzące na sąsiadów — rosła
    płyta po płycie do 0,74 st): części z TEJ SAMEJ wysokości dostają pierwszy wolny poziom wśród sąsiadów (kilka
    poziomów, nie schody), a kolejność różnych wysokości zostaje. `pod` = części sąsiedniej krainy, które nachodzą na tę
    (liczą się, ale się nie ruszają). Zwraca (ile części podniesionych, największe podniesienie)."""
    cz = list(pod) + d["czesci"]
    stale = len(cz) - len(d["czesci"])
    pl = []
    for i, c in enumerate(cz):
        if c[13] >= 0.98:
            continue
        R = np.array(macierz(c[5], c[6], c[7]))
        t = wierzch(c, R) or _trojkat(c, R)
        if t and -0.6 < t[0] <= y_max:
            os_ = 0 if c[0] in (2, 3) else int(np.argmax(np.abs(R[1])))
            pl.append((round(t[0], 3), i >= stale, i, t, os_))
    pl.sort(key=lambda p: p[:3])
    gotowe = []                                             # (wys. przed, wys. po, kolor, skrzynka, maska)
    n, maks = 0, 0.0
    for y, rusz, i, (_, (a, b, e, f), w), os_ in pl:
        c = cz[i]
        k = (c[11], c[12])
        X = np.arange(a + krok / 2.0, b, krok)[:, None]
        Z = np.arange(e + krok / 2.0, f, krok)[None, :]
        m = w(X, Z)
        sasiedzi = [(y0, h) for y0, h, kk, (a2, b2, e2, f2), w2 in gotowe
                    if kk != k and a2 < b and a < b2 and e2 < f and e < f2 and (m & w2(X, Z)).any()]
        nowy = y
        if rusz:
            nowy = max([y] + [round(h + odstep, 3) for y0, h in sasiedzi if y0 < y - 0.004])
            while True:
                kolizja = [h for _, h in sasiedzi if abs(h - nowy) < odstep - 0.002]
                if not kolizja:
                    break
                nowy = round(max(kolizja) + odstep, 3)
        gotowe.append((y, nowy, k, (a, b, e, f), w))
        if nowy > y + 1e-4:
            dy = nowy - y
            c[3] = round(c[3] + dy / 2.0, 3)
            c[8 + os_] = round(c[8 + os_] + dy, 3)
            n += 1
            maks = max(maks, dy)
    return n, maks


def odsun_sciany(d, tol=0.012, eps=0.03, y_max=Y_MAX):
    """Ściany (nie płaszczyzny gruntu) dwóch kolorów w jednej płaszczyźnie, bliżej niż `tol`: część o mniejszej ścianie
    idzie o `eps` wzdłuż normalnej (na wierzch). Liczy bloki i denka walców (tools/zfighting.py). Zwraca liczbę części."""
    cz = d["czesci"]
    ruszone = set()
    for _ in range(4):
        ruch = {}
        for _, (_, n, m) in znajdz(cz, tol, 0.05).items():
            if abs(n[1]) > 0.99 and cz[m][3] <= y_max:
                continue                                    # grunt: to robi rozwarstw
            if n[1] < -0.5:
                continue                                    # spody: kamera gracza ich nie widzi
            ruch[m] = n
        if not ruch:
            break
        for m, n in ruch.items():
            for q in range(3):
                cz[m][2 + q] = round(cz[m][2 + q] + n[q] * eps, 4)
        ruszone |= set(ruch)
    return len(ruszone)
