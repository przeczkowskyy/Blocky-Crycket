#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Wywołanie: python -B swiat/miasteczko_bazar/bruk_jasny.py [wyjście.png] [bok=1024] [ziarno=9]
# Bruk placu w stylu jasnej sali (zlecenie Pawła 9.12.2026, D-262 propozycja): płyty kamienne w trzech odcieniach
# z palety sali (A3B9D2, 90A9C6, B5C8DC), cienka fuga 5C7CAB, jaśniejszy rant u góry i z lewej, ciemniejszy u dołu —
# rysunek kreskówkowy, bez szumu i bez zdjęć. Układ w cegiełkę z przesunięciem rzędów, liczony z zawinięciem,
# więc kafel łączy się bez szwów. Kafel = 4 × 4 płyty (w tekstury.json studs 16 → płyta ok. 4 st, fuga ok. 0,12 st).
import os
import random
import sys
from PIL import Image, ImageDraw

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "assets", "processed", "LowPolyTextures", "LpM03_BrukJasny.png")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 9)

KOLORY = [(0xA3, 0xB9, 0xD2), (0x90, 0xA9, 0xC6), (0xB5, 0xC8, 0xDC)]
FUGA = (0x5C, 0x7C, 0xAB)
RZEDY, NA_RZAD = 4, 4
F = max(3, N // 128)             # grubość fugi (px): 1024 → 8 px ≈ 0,12 st przy kaflu 16 st
R = max(2, N // 200)             # rant (px)


def mieszaj(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


im = Image.new("RGB", (N, N), FUGA)
d = ImageDraw.Draw(im)
h = N / RZEDY
for r in range(RZEDY):
    y0 = r * h
    przes = (0.5 if r % 2 else 0.0) * (N / NA_RZAD) + rnd.uniform(-0.08, 0.08) * N / NA_RZAD
    # szerokości płyt w rzędzie: nierówne, suma = N
    w = [rnd.uniform(0.7, 1.3) for _ in range(NA_RZAD)]
    s = sum(w)
    w = [x / s * N for x in w]
    x = przes
    for i in range(NA_RZAD):
        kol = KOLORY[(r * 3 + i * 2 + rnd.randint(0, 2)) % 3]
        for dx in (-N, 0, N):                       # zawinięcie w poziomie
            a, b = x + dx + F / 2, x + w[i] + dx - F / 2
            if b < 0 or a > N:
                continue
            t, u = y0 + F / 2, y0 + h - F / 2
            d.rectangle([a, t, b, u], fill=kol)
            d.rectangle([a, t, b, t + R], fill=mieszaj(kol, 1.08))          # jasny rant u góry
            d.rectangle([a, t, a + R, u], fill=mieszaj(kol, 1.05))          # i z lewej
            d.rectangle([a, u - R, b, u], fill=mieszaj(kol, 0.9))           # cień u dołu
            # rzadka rysa na płycie (kreska detalu w kolorze fugi, cienka)
            if rnd.random() < 0.18:
                cx, cy = rnd.uniform(a + 0.2 * (b - a), b - 0.2 * (b - a)), rnd.uniform(t + 0.25 * h, u - 0.25 * h)
                dl = rnd.uniform(0.08, 0.16) * N / NA_RZAD
                d.line([cx, cy, cx + dl, cy + rnd.uniform(-0.3, 0.3) * dl], fill=mieszaj(kol, 0.82), width=max(2, F // 3))
        x += w[i]
os.makedirs(os.path.dirname(out), exist_ok=True)
im.save(out, optimize=True)
print("zapisano", out)
