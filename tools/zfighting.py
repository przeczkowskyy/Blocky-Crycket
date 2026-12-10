#!/usr/bin/env python3
"""Szuka migotania (z-fighting) w mapie z klocków: ściany dwóch części w tej samej płaszczyźnie, zwrócone w tę samą
stronę, nachodzące na siebie, w różnych kolorach albo materiałach. Liczy tylko prostopadłościany (kształt 0) i płaskie
ściany walców (kształt 2: denka).

    python tools/zfighting.py swiat/wybor_klasy_jasna/czesci.json [--tol 0.004] [--min 0.02] [--json wynik.json]

Format części: [kształt, grupa, x, y, z, rx, ry, rz, sx, sy, sz, kolor, materiał, przezr., nazwa, ...],
obrót = CFrame.fromOrientation(rx, ry, rz) w radianach (tools/studio_buduj.py).
"""
import argparse
import json
import math
from collections import defaultdict


def mnoz(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def obrot(rx, ry, rz):
    # Roblox fromOrientation(rx, ry, rz) = Angles(0, ry, 0) * Angles(rx, 0, 0) * Angles(0, 0, rz)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Y = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Z = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return mnoz(mnoz(Y, X), Z)


def sciany(c):
    """Ściany części: (normalna, offset, środek, osie u/v, półwymiary u/v, okrągła?)."""
    ks = c[0]
    if ks not in (0, 2):
        return []
    R = obrot(c[5], c[6], c[7])
    osie = [[R[0][i], R[1][i], R[2][i]] for i in range(3)]
    p = c[2:5]
    s = c[8:11]
    wyn = []
    for i in range(3):
        if ks == 2 and i != 0:          # walec: oś X, płaskie tylko denka
            continue
        for zn in (1, -1):
            n = [zn * v for v in osie[i]]
            srodek = [p[k] + n[k] * s[i] / 2 for k in range(3)]
            j, k = [a for a in range(3) if a != i]
            off = sum(n[q] * srodek[q] for q in range(3))
            wyn.append((n, off, srodek, osie[j], osie[k], s[j] / 2, s[k] / 2, ks == 2))
    return wyn


def kwant(n):
    return tuple(round(v, 3) for v in n)


def nachodzenie(a, b):
    """Przybliżone pole wspólne dwóch prostokątów w jednej płaszczyźnie (oś u/v części a)."""
    (_, _, ca, ua, va, hua, hva, _), (_, _, cb, ub, vb, hub, hvb, _) = a, b
    d = [cb[q] - ca[q] for q in range(3)]
    du, dv = sum(d[q] * ua[q] for q in range(3)), sum(d[q] * va[q] for q in range(3))
    # rzut prostokąta b na osie a (obwiednia)
    rbu = abs(sum(ub[q] * ua[q] for q in range(3))) * hub + abs(sum(vb[q] * ua[q] for q in range(3))) * hvb
    rbv = abs(sum(ub[q] * va[q] for q in range(3))) * hub + abs(sum(vb[q] * va[q] for q in range(3))) * hvb
    ou = min(hua, du + rbu) - max(-hua, du - rbu)
    ov = min(hva, dv + rbv) - max(-hva, dv - rbv)
    return max(0.0, ou) * max(0.0, ov)


def znajdz(cz, tol=0.004, min_pole=0.02):
    """{(i, j): (pole, normalna, i_mniejsza)} dla par ścian migoczących (i < j)."""
    kosze = defaultdict(list)
    for i, c in enumerate(cz):
        if c[13] >= 0.99:
            continue
        for s in sciany(c):
            kosze[kwant(s[0])].append((i, s))
    pary = {}
    for n, lista in kosze.items():
        lista.sort(key=lambda t: t[1][1])
        for x in range(len(lista)):
            i, si = lista[x]
            for y in range(x + 1, len(lista)):
                j, sj = lista[y]
                if sj[1] - si[1] > tol:
                    break
                if i == j:
                    continue
                ci, cj = cz[i], cz[j]
                if ci[11] == cj[11] and ci[12] == cj[12]:
                    continue
                pole = nachodzenie(si, sj)
                if pole >= min_pole:
                    k = (min(i, j), max(i, j))
                    mniejsza = i if si[5] * si[6] < sj[5] * sj[6] else j
                    if k not in pary or pole > pary[k][0]:
                        pary[k] = (pole, si[0], mniejsza)
    return pary


def rozsun(cz, eps=0.012, tol=0.004, min_pole=0.02):
    """Usuwa migotanie: w każdej parze część o mniejszej ścianie idzie o eps wzdłuż normalnej tej ściany (na wierzch);
    przy kilku warstwach w jednej płaszczyźnie przesunięcia się sumują, więc mniejsze leżą wyżej. Zwraca liczbę
    przesuniętych części. Zmienia cz w miejscu (pozycje c[2:5])."""
    ruszone = set()
    for _ in range(10):                  # przesunięcie potrafi stworzyć nową parę w stosie warstw — powtarzaj
        ruch = defaultdict(lambda: [0.0, 0.0, 0.0])
        for (i, j), (pole, n, m) in znajdz(cz, tol, min_pole).items():
            for q in range(3):
                ruch[m][q] += n[q] * eps
        if not ruch:
            break
        for m, d in ruch.items():
            for q in range(3):
                cz[m][2 + q] = round(cz[m][2 + q] + d[q], 4)
        ruszone |= set(ruch)
    return len(ruszone)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plik")
    ap.add_argument("--tol", type=float, default=0.004, help="różnica płaszczyzn uznana za tę samą (studs)")
    ap.add_argument("--min", type=float, default=0.02, help="najmniejsze pole wspólne (studs²)")
    ap.add_argument("--json")
    a = ap.parse_args()
    d = json.load(open(a.plik, encoding="utf-8"))
    cz = d["czesci"] if isinstance(d, dict) else d
    pary = {k: v[0] for k, v in znajdz(cz, a.tol, a.min).items()}
    wynik = sorted(pary.items(), key=lambda t: -t[1])
    for (i, j), pole in wynik[:60]:
        print("%6.2f  %4d %-28s %s  |  %4d %-28s %s" % (pole, i, cz[i][14][:28], cz[i][11], j, cz[j][14][:28], cz[j][11]))
    print("par:", len(wynik))
    if a.json:
        json.dump([[i, j, round(p, 3)] for (i, j), p in wynik], open(a.json, "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
