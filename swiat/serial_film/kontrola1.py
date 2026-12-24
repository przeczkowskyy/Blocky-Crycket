#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kontrola klatek odcinka przed montażem (numer odcinka w ODC, domyślnie 1).

    python -B swiat/serial_film/kontrola1.py <katalog klatek> [--plansze <folder>] [ujęcia…]

Sprawdza: komplet klatek, rozmiar pliku, czarne klatki, skoki jasności (piorun i cięcie światła są na liście oczekiwanych)
i pojedyncze klatki odstające od sąsiadów. Z --plansze zapisuje arkusz 24 klatek na ujęcie do przejrzenia okiem.
"""
import glob
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib  # noqa: E402

UJECIA = importlib.import_module("czasy" + os.environ.get("ODC", "1")).UJECIA

KL = 24
SPODZIEWANE = {1: (1, 8), 2: (76, 84), 3: (1, 103), 4: (98, 113), 6: (24, 34), 12: (27, 60), 13: (1, 81), 16: (58, 67)}   # tu jasność ma skakać
if os.environ.get("ODC") == "2":
    SPODZIEWANE = {12: (58, 61), 16: (1, 40), 18: (80, 113)}
if os.environ.get("ODC") == "3":
    SPODZIEWANE = {2: (1, 40), 11: (40, 75), 15: (15, 55), 19: (1, 127), 20: (20, 40)}


def mala(p):
    return np.asarray(Image.open(p).convert("RGB").resize((90, 160), Image.BOX), np.float32)


def ujecie(q):
    kat, nr, od, do, plansze = q
    N = int(round(do * KL)) - int(round(od * KL))
    pl = [os.path.join(kat, "u%02d" % nr, "%04d.png" % (i + 1)) for i in range(N)]
    jest = [p for p in pl if os.path.exists(p) and os.path.getsize(p) > 5000]
    w = ["ujęcie %2d: %d/%d klatek" % (nr, len(jest), N)]
    if len(jest) > 4:
        m = [mala(p) for p in jest]
        j = np.array([x.mean() for x in m])
        n = [int(os.path.basename(p)[:4]) for p in jest]
        a, b = SPODZIEWANE.get(nr, (0, 0))
        cz = [k for k, v in zip(n, j) if v < 3]
        sk = [n[i] for i in range(1, len(j)) if abs(j[i] - j[i - 1]) > 7 and not a <= n[i] <= b]
        # klatka odstaje, gdy różni się od obu sąsiadów dużo mocniej niż sąsiedzi od siebie (migotanie, brak obiektu)
        od_ = []
        for i in range(1, len(m) - 1):
            d1, d2, d3 = np.abs(m[i] - m[i - 1]).mean(), np.abs(m[i + 1] - m[i]).mean(), np.abs(m[i + 1] - m[i - 1]).mean()
            if min(d1, d2) > 2.2 * d3 + 1.5 and not a <= n[i] <= b:
                od_.append(n[i])
        w.append("jasność %.0f–%.0f" % (j.min(), j.max()))
        for nazwa, l in (("CZARNE", cz), ("SKOKI", sk), ("ODSTAJĄ", od_)):
            if l:
                w.append("%s: %s" % (nazwa, l[:12]))
        if plansze:
            sz, kol = 200, 8
            idx = np.linspace(0, len(jest) - 1, min(24, len(jest))).round().astype(int)
            W = Image.new("RGB", (sz * kol, 356 * ((len(idx) + kol - 1) // kol)))
            d = ImageDraw.Draw(W)
            for k, i in enumerate(idx):
                x, y = (k % kol) * sz, (k // kol) * 356
                W.paste(Image.open(jest[i]).convert("RGB").resize((sz, 356), Image.LANCZOS).point(lambda v: int(255 * (v / 255) ** 0.8)), (x, y))
                d.text((x + 4, y + 3), str(n[i]), fill=(255, 255, 0))
            W.save(os.path.join(plansze, "p%02d.jpg" % nr), quality=88)
    return " · ".join(w), len(jest) == N


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    A = sys.argv[1:]
    pls = A[A.index("--plansze") + 1] if "--plansze" in A else None
    if pls:
        os.makedirs(pls, exist_ok=True)
    wyb = {int(q) for q in A[1:] if q.isdigit()}
    Q = [(A[0], nr, od, do, pls) for nr, od, do, _ in UJECIA if not wyb or nr in wyb]
    with Pool(3) as pula:
        wy = pula.map(ujecie, Q, chunksize=1)
    print("\n".join(q for q, _ in wy))
    sys.exit(0 if all(ok for _, ok in wy) else 2)
