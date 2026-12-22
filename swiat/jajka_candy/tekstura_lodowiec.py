# -*- coding: utf-8 -*-
"""Tekstura jajka Lodowca (Frozen Egg) w stylu Candy Sky — PROPOZYCJA (Paweł 22.12.2026: „zróbmy jajo lodowca”;
wygląd z B&C/Gra/Lodowiec — plan krainy (propozycja).md, §5).

- skorupa jak nocne niebo: granat, ku dołowi głębszy, okrągłe gwiazdki;
- trzy kurtyny zorzy dookoła jaja: jasny, ostry dolny brzeg i miękkie promienie w górę; świecą w masce blasku, więc
  w scence wyklucia przybierają kolor rzadkości peta;
- czubek ze szronem: jasna czapa o brzegu z zaokrąglonych języków.
Dolną połowę jaja zasłania kostka lodu (osobna bryła: gniazdo_lodowiec.kostka).

UV jak w swiat/jajka_biomow/ksztalt.py: U = α / 2π (przód α = π), V = θ / π · V_MAX.

    python -B swiat/jajka_candy/tekstura_lodowiec.py   → tekstury/lodowiec_{kolor,blask}.png (+ _lodowiec_podglad.jpg)
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from tekstury_biomow import K, W, H, promien, wykoncz  # noqa: E402

GORA, DOL = (40, 52, 140), (16, 22, 74)
KONTUR = (14, 16, 48)
SZRON, SZRON_C = (236, 249, 255), (140, 208, 240)
# zorza: (θ środka, amplituda, ile fal, faza, wysokość kurtyny w θ, kolor dołu, kolor góry)
ZORZE = ((1.62, 0.13, 3, 0.4, 0.7, (64, 255, 176), (48, 132, 255)),
         (1.18, 0.11, 2, 2.1, 0.56, (255, 78, 176), (150, 70, 255)),
         (2.12, 0.1, 4, 1.2, 0.5, (120, 236, 255), (110, 96, 255)))


def szum(n, r, okres):
    """Gładki szum okresowy wzdłuż U: suma kilku sinusów o całkowitej liczbie okresów."""
    u = np.arange(n) / n * 2 * math.pi
    s = sum(math.pow(0.8, i) * np.sin(u * r.randint(okres // 2, okres * 2) + r.uniform(0, 6.28)) for i in range(7))
    return (s - s.min()) / (s.max() - s.min())


def lodowiec():
    r = random.Random(2212)
    ss = 2
    w, h = W * ss, H * ss
    th = np.arange(h) / h / K.V_MAX * math.pi                      # θ każdego wiersza
    t = np.clip(th / math.pi, 0, 1)[:, None, None]
    kol = np.array(GORA)[None, None, :] * (1 - t) + np.array(DOL)[None, None, :] * t
    kol = np.repeat(kol, w, axis=1).astype(np.float32)
    bl = np.zeros((h, w), np.float32)
    u = np.arange(w) / w * 2 * math.pi
    for sr, amp, fal, faza, wys, dol, gora in ZORZE:
        brzeg = sr + amp * np.sin(fal * u + faza) + 0.045 * np.sin((fal * 2 + 1) * u + faza * 2)
        prom = 0.35 + 0.65 * szum(w, r, 60) ** 1.3                 # promienie: jedne długie, inne krótkie
        d = (brzeg[None, :] - th[:, None]) / (wys * (0.55 + 0.45 * prom))[None, :]      # 0 = dolny brzeg, 1 = góra promienia
        moc = np.where(d >= 0, np.clip(1 - d, 0, 1) ** 0.95, np.clip(1 + d * 9, 0, 1) ** 2) * (0.72 + 0.28 * prom)[None, :]
        c = np.array(dol)[None, None, :] + (np.array(gora) - np.array(dol))[None, None, :] * np.clip(d, 0, 1)[:, :, None]
        rdzen = np.clip(1 - np.abs(d - 0.03) * 16, 0, 1)            # jasna linia na dolnym brzegu
        kol = kol * (1 - 0.92 * moc[:, :, None]) + c * 0.92 * moc[:, :, None]
        kol = kol * (1 - 0.6 * rdzen[:, :, None]) + np.array((240, 255, 252)) * 0.6 * rdzen[:, :, None]
        bl = np.maximum(bl, 150 * moc + 90 * rdzen)
    kolor = Image.fromarray(np.clip(kol, 0, 255).astype(np.uint8))
    blask = Image.fromarray(np.clip(bl, 0, 255).astype(np.uint8))
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    # gwiazdki: okrągłe, trzy wielkości, rzadziej przy czubku (piksel U jest tam ściśnięty)
    for _ in range(95):
        te = r.uniform(0.5, 2.7)
        x, y = r.uniform(0, w), te / math.pi * K.V_MAX * h
        g = r.choice((3.5, 3.5, 5, 7.5)) * ss
        gx = g * 1.45 * promien(math.pi / 2) / max(0.25, promien(te))
        for dx in (-w, 0, w):
            dk.ellipse((x + dx - gx * 1.8, y - g * 1.8, x + dx + gx * 1.8, y + g * 1.8), fill=(74, 92, 188))
            dk.ellipse((x + dx - gx, y - g, x + dx + gx, y + g), fill=(248, 252, 255))
            db.ellipse((x + dx - gx, y - g, x + dx + gx, y + g), fill=150)
    # szronowa czapa z zaokrąglonymi językami (kontur → cień → biel)
    ile = 13
    jez = [r.uniform(0.02, 0.24) for _ in range(ile)]
    for kolor_c, dy in ((KONTUR, 0.045), (SZRON_C, 0.028), (SZRON, 0.0)):
        pts = []
        for i in range(0, w + 1, 8):
            a = i / w * ile
            j = int(a) % ile
            f = a - int(a)
            pts.append((i, (0.42 + jez[j] * math.sin(math.pi * f) ** 0.7 + dy) / math.pi * K.V_MAX * h))
        dk.polygon([(0, 0)] + pts + [(w, 0)], fill=kolor_c)
        db.polygon([(0, 0)] + pts + [(w, 0)], fill=0)
    wykoncz("lodowiec", kolor, blask.filter(ImageFilter.GaussianBlur(2 * ss)), ss, (30, 38, 104), (226, 242, 255), (150, 236, 255), KONTUR)


if __name__ == "__main__":
    lodowiec()
