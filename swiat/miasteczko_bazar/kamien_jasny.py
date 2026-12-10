#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Wywołanie: python -B swiat/miasteczko_bazar/kamien_jasny.py [wyjście.png] [bok=1024] [ziarno=5]
# Kamienie murów, cokołów i kominów w stylu jasnej sali (zlecenie Pawła 9.12.2026; jego makieta rysuje kamienie z klocków
# — tu ten sam rysunek jednym kaflem, bez setek części). Obraz jest W SZAROŚCIACH (kamienie 0,90–1,0 bieli, fuga ok. 0,62,
# jasny rant u góry, cień u dołu): Roblox mnoży mapę przez kolor części, więc jeden kafel daje szary kamień murów (C2BCB4)
# i niebieski kamień cokołów (A5C5E1, 7BA4CB) z fugą w ciemniejszym odcieniu tego samego koloru — jak w specyfikacji
# („kreski w ciemniejszym odcieniu tego samego materiału, nigdy czarne”). Kamienie zaokrąglone, rzędy przesunięte,
# liczone z zawinięciem → kafel bez szwów (w tekstury.json studs 6 → rząd ok. 1,5 st).
import os
import random
import sys
from PIL import Image, ImageDraw

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "assets", "processed", "LowPolyTextures", "LpM04_KamienJasny.png")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 5)

RZEDY = 4
FUGA = 158                      # ok. 0,62 bieli
F = max(4, N // 90)             # fuga (px): 1024 → 11 px ≈ 0,065 st przy kaflu 6 st (z bliska cienka kreska)
R = max(6, N // 40)             # promień zaokrąglenia kamienia
RANT = max(3, N // 140)


def szary(v):
    v = max(0, min(255, int(round(v))))
    return (v, v, v)


im = Image.new("RGB", (N, N), szary(FUGA))
d = ImageDraw.Draw(im)
h = N / RZEDY
for r in range(RZEDY):
    y0 = r * h
    n = rnd.choice((3, 3, 4))
    w = [rnd.uniform(0.75, 1.25) for _ in range(n)]
    s = sum(w)
    w = [x / s * N for x in w]
    x = rnd.uniform(0, N / n)
    for i in range(n):
        jas = rnd.choice((242, 248, 255, 236))
        for dx in (-N, 0, N):
            a, b = x + dx + F / 2, x + w[i] + dx - F / 2
            if b < 0 or a > N:
                continue
            t, u = y0 + F / 2, y0 + h - F / 2
            d.rounded_rectangle([a, t, b, u], radius=R, fill=szary(jas * 0.86))             # cień (spód kamienia)
            d.rounded_rectangle([a, t, b, u - RANT], radius=R, fill=szary(jas))               # lico
            d.rectangle([a + R, t + 1, b - R, t + RANT * 2], fill=szary(min(255, jas * 1.04)))   # jasny rant u góry
        x += w[i]
os.makedirs(os.path.dirname(out), exist_ok=True)
im.save(out, optimize=True)
print("zapisano", out)
