# -*- coding: utf-8 -*-
"""Szuka migotania tekstur (z-fighting): miejsc, gdzie z góry widać dwie poziome płaszczyzny różnych kolorów leżące
prawie na tej samej wysokości. Siatka próbek co KROK studa; w każdej próbce porównuje najwyższą płaszczyznę z następną
o innym kolorze. Na telefonie (i z dystansu kamery 60+) bezpieczny odstęp to ok. 0,05 studa.

    python swiat/biomy/migotanie.py swiat/pustynia_pas/krotki/czesci.json [--prog 0.045] [--lista 20]

Kod wyjścia 1, gdy coś migocze (większe niż --min-pole studów kwadratowych).
"""
import argparse
import collections
import json
import math
import sys

import numpy as np

KROK = 0.25


def macierz(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return X, Y, Z


def wierzch(c, R):
    """(wysokość, maska punktów) dla części z poziomym wierzchem albo None."""
    ksz, (x, y, z), w = c[0], c[2:5], np.array(c[8:11], float)
    if ksz not in (0, 2):
        return None
    os_ = 0 if ksz == 2 else int(np.argmax(np.abs(R[1])))
    if abs(R[1][os_]) < 0.9999:
        return None
    y_gora = y + w[os_] / 2.0
    poz = [i for i in range(3) if i != os_]
    if ksz == 2:
        r = min(w[poz[0]], w[poz[1]]) / 2.0
        return y_gora, (x - r, x + r, z - r, z + r), lambda X, Z: (X - x) ** 2 + (Z - z) ** 2 <= r * r
    a, b = R[:, poz[0]], R[:, poz[1]]
    ha, hb = w[poz[0]] / 2.0, w[poz[1]] / 2.0
    ex, ez = abs(a[0]) * ha + abs(b[0]) * hb, abs(a[2]) * ha + abs(b[2]) * hb
    return y_gora, (x - ex, x + ex, z - ez, z + ez), \
        lambda X, Z: (np.abs((X - x) * a[0] + (Z - z) * a[2]) <= ha) & (np.abs((X - x) * b[0] + (Z - z) * b[2]) <= hb)


def szukaj(plik, prog=0.045, krok=KROK, y_max=3.0):
    from importlib import import_module
    sys.path.insert(0, ".")
    mac = import_module("swiat.las_pas.zasady").macierz
    with open(plik, encoding="utf-8") as f:
        d = json.load(f)
    plaskie = []
    for i, c in enumerate(d["czesci"]):
        if c[13] >= 0.98:
            continue
        t = wierzch(c, np.array(mac(c[5], c[6], c[7])))
        if t and -0.5 < t[0] < y_max:
            plaskie.append((i, t))
    x0 = min(t[1][0] for _, t in plaskie)
    x1 = max(t[1][1] for _, t in plaskie)
    z0 = min(t[1][2] for _, t in plaskie)
    z1 = max(t[1][3] for _, t in plaskie)
    nx, nz = int((x1 - x0) / krok) + 1, int((z1 - z0) / krok) + 1
    kol = {}
    kk = [kol.setdefault((c[11], c[12]), len(kol)) for c in d["czesci"]]
    y1 = np.full((nx, nz), -9.0, np.float32)
    i1 = np.full((nx, nz), -1, np.int32)
    plaskie.sort(key=lambda p: p[1][0])
    y2 = np.full((nx, nz), -9.0, np.float32)
    i2 = np.full((nx, nz), -1, np.int32)
    K = np.array(kk + [-1])
    for i, (yy, (a, b, e, f), w) in plaskie:
        ia, ib = max(0, int((a - x0) / krok)), min(nx, int((b - x0) / krok) + 2)
        ja, jb = max(0, int((e - z0) / krok)), min(nz, int((f - z0) / krok) + 2)
        X = (x0 + np.arange(ia, ib) * krok)[:, None]
        Z = (z0 + np.arange(ja, jb) * krok)[None, :]
        m = w(X, Z)
        s1, s2 = i1[ia:ib, ja:jb], i2[ia:ib, ja:jb]
        t1, t2 = y1[ia:ib, ja:jb], y2[ia:ib, ja:jb]
        inny = m & (K[s1] != kk[i])                  # nowy wierzch innego koloru: dotychczasowy najwyższy schodzi na drugi
        s2[inny], t2[inny] = s1[inny], t1[inny]
        s1[m], t1[m] = i, yy
    zle = (i2 >= 0) & (y1 - y2 < prog)
    pary = collections.Counter()
    gdzie = {}
    for ix, iz in zip(*np.nonzero(zle)):
        a, b = d["czesci"][i1[ix, iz]], d["czesci"][i2[ix, iz]]
        k = (a[14], b[14], round(float(y1[ix, iz] - y2[ix, iz]), 3))
        pary[k] += 1
        gdzie.setdefault(k, (round(x0 + ix * krok, 1), round(z0 + iz * krok, 1)))
    return [(n * krok * krok, k, gdzie[k]) for k, n in pary.most_common()]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("plik")
    p.add_argument("--prog", type=float, default=0.045)
    p.add_argument("--min-pole", type=float, default=1.0)
    p.add_argument("--lista", type=int, default=30)
    a = p.parse_args()
    w = [t for t in szukaj(a.plik, a.prog) if t[0] >= a.min_pole]
    print("%s: %d par płaszczyzn bliżej niż %.3f st, razem %.0f st²" % (a.plik, len(w), a.prog, sum(t[0] for t in w)))
    for pole, (g, d, dy), xz in w[:a.lista]:
        print("  %7.1f st²  %-22s nad %-22s odstęp %.3f  np. %s" % (pole, g, d, dy, xz))
    return 1 if w else 0


if __name__ == "__main__":
    sys.exit(main())
