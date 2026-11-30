#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ramki obrysu klocków (cienka kreska) — obrazy do src/client/ObrysKlockowClient.client.luau.

Decal rozciąga się na całą ścianę klocka, więc grubość kreski w studach = ułamek boku obrazu × bok ściany. Skrypt robi
6 × 6 ramek: poziom u (lewa i prawa krawędź) i poziom v (górna i dolna) mają osobny ułamek z listy FR, a klient wybiera
ramkę, która daje ok. KRESKA studów na danej ścianie. Obrazy są prostokątne: bok w danej osi tak mały, jak się da, ale
tak, żeby kreska miała co najmniej ok. 1,5 piksela (mniej pamięci niż 36 obrazów 1024 × 1024). Krawędź kreski
wygładzona (pokrycie piksela), kolor tuszu 2E2022.

30.11.2026: Paweł (Telegram) — „znacznie cieńsze obrysy takie jak np na modelu gracza”; poprzedni zestaw
assets/processed/Obrys (4 × 4, najcieńszy ułamek 0,01 boku) nie dawał cienkiej kreski na dużych ścianach.

    python -B tools/ramki_obrysu.py            # zapisuje assets/processed/ObrysCienki/Cienka_u<i>_v<j>.png
    python -B tools/ramki_obrysu.py --sprawdz  # kod 1, gdy pliki różnią się od wyniku generatora
"""
import argparse
import io
import os
import sys

import numpy as np
from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
WYJ = os.path.join(REPO, "assets", "processed", "ObrysCienki")
# ułamek boku obrazu na kreskę (ten sam w ObrysKlockowClient.client.luau — FR); co ok. × 2,3
FR = [0.0015, 0.0035, 0.008, 0.019, 0.044, 0.1]
MIN_PIKS = 1.5          # kreska co najmniej tyle pikseli
TUSZ = (0x2E, 0x20, 0x22)
KRYCIE = 245


def bok(f):
    """Najmniejsza potęga dwójki (32…1024), przy której kreska ma ≥ MIN_PIKS pikseli."""
    n = 32
    while n < 1024 and f * n < MIN_PIKS:
        n *= 2
    return n


def pokrycie(n, f):
    """Pokrycie pikseli 0…1 wzdłuż osi o n pikselach: pasy szerokości f·n przy obu brzegach (wygładzona krawędź)."""
    w = f * n
    x = np.arange(n, dtype=np.float64)
    lewy = np.clip(w - x, 0.0, 1.0)
    prawy = np.clip(w - (n - 1 - x), 0.0, 1.0)
    return np.maximum(lewy, prawy)


def ramka(fu, fv):
    W, H = bok(fu), bok(fv)
    cu = pokrycie(W, fu)[None, :]
    cv = pokrycie(H, fv)[:, None]
    a = np.maximum(cu, cv) * KRYCIE
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 2] = TUSZ
    rgba[:, :, 3] = np.round(a).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def png(img):
    b = io.BytesIO()
    img.save(b, "PNG", optimize=True)
    return b.getvalue()


def wszystkie():
    return {"Cienka_u%d_v%d.png" % (i, j): png(ramka(fu, fv)) for i, fu in enumerate(FR) for j, fv in enumerate(FR)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sprawdz", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pliki = wszystkie()
    if a.sprawdz:
        zle = [n for n, b in pliki.items() if not os.path.isfile(os.path.join(WYJ, n)) or open(os.path.join(WYJ, n), "rb").read() != b]
        if zle:
            print("NIEAKTUALNE:", ", ".join(sorted(zle)))
            sys.exit(1)
        print("ramki aktualne (%d)" % len(pliki))
        return
    os.makedirs(WYJ, exist_ok=True)
    for n, b in pliki.items():
        with open(os.path.join(WYJ, n), "wb") as f:
            f.write(b)
    print("zapisano %d ramek w %s; boki: %s" % (len(pliki), os.path.relpath(WYJ, REPO),
                                               ", ".join("%.4f→%d px" % (f, bok(f)) for f in FR)))


if __name__ == "__main__":
    main()
