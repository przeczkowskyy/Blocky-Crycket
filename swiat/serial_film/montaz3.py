#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż odcinka 3 „My First Boss Fight”: korekcja barw i napisy jak w odcinkach 1–2 (montaz1.py, montaz2.py).

    python -B swiat/serial_film/montaz3.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png. Czasy słów: <marketing>/scenariusze/s1e3_slowa.json. Dźwięk: <marketing>/muzyka/s1e3/sciezka.wav.
Długi film składa się szybciej w kawałkach (--od, --do), a potem skleja: patrz sklej.sh.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaz1 as m  # noqa: E402
from czasy3 import CZAS, KONIEC, LEKTOR, T, TEMPO, UJECIA  # noqa: E402
from montaz1 import A, BABCI, BIALY, CZERW, KL, M, SZ, WY, ZOLTY, napis, opcja, wklej  # noqa: E402
from montaz2 import tabliczka  # noqa: E402

TURKUS, ZIELEN, GAJ = (150, 245, 228), (150, 240, 120), (206, 255, 160)               # tata przez Blocky'ego · Blocky · Strażnik
SZARY = (206, 214, 224)
KAWALKI = [
    ("n01b", 4, 6, "LASTED ONE SECOND", ZOLTY, 1.05),
    ("n02a", 0, 3, "SOMETHING IN THE DARK", BIALY, 1), ("n02a", 4, 8, "JUST LEARNED MY DAD'S SECRET", BIALY, 1), ("n02a", 9, 9, "ME.", ZOLTY, 1.7),
    ("n03a", 0, 5, "I HAD TO FIND HIM FIRST", BIALY, 1),
    ("n04c", 0, 5, "THE HOLE WAS WAY TOO SMALL", BIALY, 1), ("n04c", 6, 8, "FOR MY HEAD", ZOLTY, 1.1),
    ("n04e", 0, 2, "LUCKILY, SLIMES COPY", BIALY, 1), ("n04e", 3, 5, "EVERYTHING YOU DO", ZOLTY, 1.05),
    ("n05a", 0, 3, "I NAMED HIM BLOCKY", BIALY, 1.05), ("n05a", 4, 7, "BECAUSE\u2026 LOOK AT HIM", ZOLTY, 1.05),
    ("n06a", 0, 4, "NOBODY COMES BACK FROM HERE", BIALY, 1), ("n06a", 5, 9, "NOBODY SAID IT WAS BEAUTIFUL", ZOLTY, 1),
    ("n07a", 0, 4, "THEN I SAW THE CANDLES", BIALY, 1), ("n07a", 5, 5, "SEVEN", ZOLTY, 1.5), ("n07a", 6, 9, "ONE FOR EVERY BIRTHDAY", BIALY, 1),
    ("n08b", 0, 5, "I'D BEEN LIGHTING THEM FOR HIM", BIALY, 1), ("n08b", 6, 9, "HE'D BEEN LIGHTING THEM", BIALY, 1), ("n08b", 10, 11, "FOR ME", ZOLTY, 1.35),
    ("n09a", 0, 3, "I HAD A ROCK", BIALY, 1.05), ("n09a", 4, 6, "ON A STICK", ZOLTY, 1.1),
    ("s1", 0, 1, "\u201cYOUR FATHER\u2026", GAJ, 1.1), ("s1", 2, 7, "ASKED ME TO KEEP YOU OUT.\u201d", GAJ, 1.05),
    ("ojcieca", 0, 1, "\u201cBE GENTLE.\u201d", TURKUS, 1.35),
    ("s2", 0, 2, "\u201c\u2026THAT WAS GENTLE.\u201d", GAJ, 1.05),
    ("n10b", 0, 3, "\u201cTHEN WHY IS HE", BIALY, 1), ("n10b", 4, 6, "HIDING FROM ME?\u201d", BIALY, 1.1),
    ("s3", 0, 5, "\u201cHE IS NOT HIDING FROM YOU.", GAJ, 1), ("s3", 6, 8, "HE IS HIDING\u2026", GAJ, 1.1), ("s3", 9, 9, "YOU.\u201d", ZOLTY, 1.8),
    ("s7", 0, 1, "\u201cHE KNOWS.", CZERW, 1.45), ("s7", 2, 4, "RUN, LITTLE ONE.\u201d", GAJ, 1.15),
    ("babciab", 0, 2, "\u201cGET BEHIND ME.\u201d", BABCI, 1.15),
]
NAP_Y = 1420
NAP_NIZEJ = {"ojcieca": 1505}                                                          # tu pod pyszczkiem Blocky'ego
B = T["bonk"]
# od, do, tekst, kolor, skala, x, y, rodzaj
OSOBNE = [
    (T["slime_son"], T["slime_son"] + 0.58, "\u201c\u2026A SON?\u201d", ZIELEN, 1.25, 540, 1505, "napis"),
    (T["chrup"][0], T["chrup"][0] + 0.52, "CHOMP", ZIELEN, 2.1, 640, 620, ("huk", -7)),
    (T["chrup"][1], T["chrup"][1] + 0.58, "CHOMP", ZIELEN, 2.5, 470, 560, ("huk", 6)),
    (T["bek"], T["bek"] + 0.45, "BURP", ZIELEN, 0.85, 400, 640, ("huk", -5)),
    (T["korek"], T["korek"] + 0.42, "POP!", BIALY, 2.2, 540, 620, ("huk", -5)),
    (B, B + 0.58, "BONK.", BIALY, 1.15, 345, 1440, ("huk", 5)),
    (B + 0.06, B + 0.58, "-1", ZOLTY, 2.1, 235, 1120, "liczba"),                           # tuż nad kamieniem, nie na głowie kota
    (T["swierszcz"][0], T["swierszcz"][0] + 0.62, "*CRICKET*", SZARY, 0.62, 300, 1500, ("szept", -3)),
    (T["swierszcz"][1], T["swierszcz"][1] + 0.70, "*CRICKET*", SZARY, 0.62, 790, 1420, ("szept", 3)),
    (T["slime_bonk"], T["slime_bonk"] + 0.75, "\u201cBONK.\u201d", ZIELEN, 1.1, 540, 1420, "napis"),
    (T["wystrzal"], T["wystrzal"] + 1.20, "ONE HIT", CZERW, 2.6, 540, 520, ("huk", -4)),
]


def plan_napisow():
    sl = json.load(open(os.path.join(M, "scenariusze", "s1e3_slowa.json"), encoding="utf-8"))
    wy = []
    for q, a, b, txt, kol, r in KAWALKI:
        te = TEMPO.get(q, 1.0)
        wy.append([LEKTOR[q] + sl[q][a][1] / te, LEKTOR[q] + sl[q][b][2] / te + 0.10, txt, kol, r, 540, NAP_NIZEJ.get(q, NAP_Y), "napis"])
    for x, y in zip(wy, wy[1:]):                                                          # napis trzyma się do następnego, jeśli przerwa jest krótka
        x[1] = y[0] if y[0] - x[1] < 0.35 else min(x[1] + 0.22, y[0])
    return wy + [list(q) for q in OSOBNE]


# ujęcie → (ekspozycja, gamma): wyrównane po obejrzeniu tablicy klatek
m.KOREKTA = {n: (1.10, 0.91) for n, *_ in UJECIA}
m.KOREKTA.update({1: (0.98, 0.98), 4: (1.22, 0.85), 6: (1.20, 0.87), 9: (1.15, 0.88), 10: (1.22, 0.85), 14: (0.94, 1.02), 16: (1.18, 0.88), 17: (1.16, 0.88)})
# (od, do, nazwa, poziom, kolor, x, y, skala)
TABLICE = [(T["tabl_boss"], 42.95, "GROVE GUARDIAN", "BOSS \u00b7 LV. 10", CZERW, 540, 1330, 1.15),
           (T["tabl_kot"], 45.28, "CRYCKET", "LV. 1", ZOLTY, 540, 1560, 0.95),
           (T["tabl_babcia"], KONIEC, "GRANDMA", "LV. 99", CZERW, 540, 1590, 1.10)]


def ujecie(f):
    for n, a, b, _ in UJECIA:
        if int(round(a * KL)) <= f < int(round(b * KL)):
            return n, f - int(round(a * KL)) + 1
    return None, 0


def klatka(f):
    t = f / KL
    uj, lk = ujecie(f)
    if uj:
        im = cv2.imread(os.path.join(A[0], "u%02d" % uj, "%04d.png" % lk))
        if im is None:
            im = np.zeros((WY, SZ, 3), np.uint8)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        if im.shape[1] != SZ:
            im = cv2.resize(im, (SZ, WY), interpolation=cv2.INTER_LANCZOS4)
            if SZ >= 1000:
                im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.3), -0.35, 0)
        im = m.gradacja(im, uj, f)
        if T["wystrzal"] <= t < T["wystrzal"] + 0.13:                                     # błysk w chwili wystrzału
            im = np.clip(im.astype(np.float32) + 150 * (1 - (t - T["wystrzal"]) / 0.13), 0, 255).astype(np.uint8)
    else:
        im = np.zeros((WY, SZ, 3), np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    if uj:
        if t >= 2.95:                                                                      # mały nagłówek dopiero po zniknięciu tytułu
            wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80)
            wklej(k, napis("EP. 3", ZOLTY, 34, kontur=0.09), 540, 282, 1, 0.85)
        if t <= 2.95:                                                                      # hak od pierwszej klatki
            a = max(0, 1 - max(0.0, (t - 2.65) / 0.3))
            wklej(k, napis("MY FIRST BOSS FIGHT", BIALY, 114, 930), 540, 382, 1 + 0.02 * t, a)          # nad oczami Strażnika
            wklej(k, napis("THE GATE TOOK MY DAD \u00b7 EP. 3", ZOLTY, 42), 540, 232, 1, a)
    for od, do, txt, kol, r, cx, y, typ in PLAN:
        if not (od <= t < do):
            continue
        u = (t - od) * KL
        sk, ob, a = {0: 0.82, 1: 1.07, 2: 1.03}.get(int(u), 1.0), 0.0, 1.0
        if typ == "liczba":                                                                # liczba obrażeń: podskakuje i odpływa
            q = (t - od) / (do - od)
            sk, a, y = {0: 0.6, 1: 1.25, 2: 1.1}.get(int(u), 1.0), min(1, (1 - q) / 0.3), y - 120 * (1 - (1 - q) ** 2)
        elif typ != "napis":
            rodz, ob = typ
            a = min(1.0, (do - t) / 0.12)
            if rodz == "huk":
                e = math.exp(-(t - od) / 0.10)
                sk = 1 + 0.45 * e
                cx, y = cx + 16 * e * math.sin(t * 90), y + 14 * e * math.cos(t * 77)
            elif rodz == "szept":
                sk, a = 0.92 + 0.10 * (t - od), min(a, (t - od) / 0.08 + 0.3)
        wklej(k, napis(txt, kol, int(84 * r), 940), cx, y, sk, min(1.0, a), ob)
    for od, do, gora, dol, kol, cx, cy, sk in TABLICE:
        if od <= t < do:
            q = int((t - od) * KL)
            tabliczka(k, t, gora, dol, kol, cx, cy, sk * {0: 0.80, 1: 1.08, 2: 1.03}.get(q, 1.0), 0.95)
    if t >= KONIEC:
        q = t - KONIEC
        wklej(k, napis("WHO IS GRANDMA?", BIALY, 128, 900), 540, 860, {0: 0.9, 1: 1.05}.get(int(q * KL), 1.0), 1)
        if q > 0.42:
            wklej(k, napis("EP. 4 SOON", ZOLTY, 66), 540, 1110, 1, min(1, (q - 0.42) / 0.12))
    return np.asarray(k.convert("RGB"))


PLAN = plan_napisow()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--klatka" in A:
        i = A.index("--klatka")
        for s, p in zip(A[i + 1::2], A[i + 2::2]):
            Image.fromarray(klatka(int(round(float(s) * KL)))).save(p, quality=92)
        return
    f0, f1 = int(round(float(opcja("--od", "0")) * KL)), int(round(float(opcja("--do", str(CZAS))) * KL))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "s1e3", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
           "-c:v", "libx264", "-preset", "medium", "-crf", opcja("--crf", "17"), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", A[1]]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=0x08000000 if os.name == "nt" else 0)
    with Pool(int(opcja("--procesy", "3"))) as pula:
        for im in pula.imap(klatka, range(f0, f1), chunksize=4):
            p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg: błąd zapisu")
    print("gotowe:", A[1], "%.2f s" % ((f1 - f0) / KL))


if __name__ == "__main__":
    main()
