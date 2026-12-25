#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż odcinka 2 „My Dad Knocks Three Times”: ta sama korekcja barw i te same napisy co w odcinku 1 (montaz1.py).

    python -B swiat/serial_film/montaz2.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png. Czasy słów: <marketing>/scenariusze/s1e2_slowa.json. Dźwięk: <marketing>/muzyka/s1e2/sciezka.wav.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaz1 as m  # noqa: E402
from czasy2 import CZAS, LEKTOR, T, UJECIA  # noqa: E402
from montaz1 import A, BABCI, BIALY, CZERW, CZ_NUTY, KL, M, S, SZ, WY, ZOLTY, czc, napis, opcja, wklej  # noqa: E402

TURKUS, ZIELEN = (150, 245, 228), (150, 240, 120)                                     # tata przez slime'a · sam slime
KAWALKI = [
    ("n01a", 0, 1, "LAST NIGHT", BIALY, 1), ("n01a", 2, 5, "SOMETHING BEHIND THIS GATE", BIALY, 1), ("n01a", 6, 9, "ATE MY BIRTHDAY CAKE", ZOLTY, 1.05),
    ("n02b", 0, 1, "THIS MORNING", BIALY, 1), ("n02b", 2, 5, "GRANDMA NAILED IT SHUT", ZOLTY, 1),
    ("babcia_d", 0, 4, "\u201cYOU HAD A BAD DREAM,", BABCI, 1), ("babcia_d", 5, 5, "SWEETIE.\u201d", BABCI, 1.2),
    ("n03c", 0, 5, "BUT MY CAKE PLATE WAS BACK", BIALY, 1), ("n03c", 6, 7, "LICKED CLEAN", ZOLTY, 1.15),
    ("n04a", 0, 0, "EXCEPT\u2026", BIALY, 1.05), ("n04a", 1, 3, "FOR FOUR WORDS", ZOLTY, 1.05),
    ("n05b", 0, 2, "SO THAT NIGHT", BIALY, 1), ("n05b", 3, 5, "I WENT LOOKING", ZOLTY, 1.05),
    ("n06a", 0, 3, "I KNOCKED THREE TIMES", BIALY, 1), ("n06a", 4, 6, "LIKE SHE DID", ZOLTY, 1),
    ("n07b", 0, 0, "DAD?", BIALY, 1.5),
    ("n08a", 0, 1, "MY DAD", BIALY, 1.05), ("n08a", 2, 4, "KNOCKS THREE TIMES", CZERW, 1.1),
    ("n09a", 0, 1, "THAT WAS", BIALY, 1), ("n09a", 2, 3, "MY VOICE", CZERW, 1.25),
    ("n10c", 0, 3, "IT WAS A SLIME", BIALY, 1.05), ("n10c", 4, 6, "THEY COPY EVERYTHING", BIALY, 1), ("n10c", 7, 8, "THEY HEAR", ZOLTY, 1.1),
    ("ojciec_b", 0, 3, "\u201cHE CAN NEVER KNOW", TURKUS, 1), ("ojciec_b", 4, 7, "I HAVE A SON.\u201d", TURKUS, 1.2),
]
NAP_Y = 1420
NAPIS_Y = {"ojciec_b": 1078, "n09a": 1312}                                            # tam, gdzie podpis zasłaniałby oczy albo pysk
PUK = ((330, 1130, 6), (430, 1225, -3), (330, 1320, -7))                              # miejsca dźwięków na ekranie: x, y, przechył
ODPUK = ((360, 1180, 7), (700, 1300, -6), (520, 1420, 3))


def plan_napisow():
    sl = json.load(open(os.path.join(M, "scenariusze", "s1e2_slowa.json"), encoding="utf-8"))
    wy = []
    for q, a, b, txt, kol, r in KAWALKI:
        wy.append([LEKTOR[q] + sl[q][a][1], LEKTOR[q] + sl[q][b][2] + 0.10, txt, kol, r, 540, NAPIS_Y.get(q, NAP_Y), "napis"])
    for x, y in zip(wy, wy[1:]):
        x[1] = y[0] if y[0] - x[1] < 0.35 else min(x[1] + 0.22, y[0])
    for q in wy:                                                                           # „SWEETIE.” znika, zanim mignie tabliczka babci
        if "SWEETIE" in q[2]:
            q[1] = TABLICE[0][0]
    for t, (x, y, o) in zip(T["puk"], PUK):
        wy.append([t, t + 0.44, "KNOCK", BIALY, 1.05, x, y, ("puk", o)])
    for t, (x, y, o) in zip(T["odpuk"], ODPUK):
        wy.append([t, t + 0.56, "KNOCK", CZERW, 1.75, x, y, ("odpuk", o)])
    wy.append([T["odpuk4"], T["odpuk4"] + 0.95, "KNOCK", CZERW, 2.9, 540, 1330, ("odpuk", -4)])
    wy.append([T["glos_zza"], T["glos_zza"] + 0.95, "\u201cDAD?\u201d", TURKUS, 1.5, 540, 1240, ("szept", 0)])
    wy.append([50.35, 51.05, "\u201cKNOCK.\u201d", ZIELEN, 1.05, 330, 800, "napis"])
    wy.append([54.72, 56.05, "\u201cEVERYTHING THEY HEAR.\u201d", ZIELEN, 0.95, 540, 1535, "napis"])
    wy.append([64.95, 66.75, "\u201c\u2026A SON?\u201d", CZERW, 2.0, 540, 462, ("glab", 0)])
    return wy


# ujęcie → (ekspozycja, gamma): wyrównane po obejrzeniu tablicy klatek
m.KOREKTA = {1: (1.10, 0.94), 2: (1.08, 0.94), 3: (1.06, 0.95), 4: (1.10, 0.92), 5: (1.12, 0.92), 6: (1.12, 0.90), 7: (1.12, 0.90), 8: (1.16, 0.88), 9: (1.15, 0.87),
             10: (1.12, 0.90), 11: (1.12, 0.90), 12: (1.12, 0.90), 13: (1.22, 0.86), 14: (1.10, 0.90), 15: (1.08, 0.92), 16: (1.20, 0.87), 17: (1.06, 0.93), 18: (1.12, 0.90)}


def tabliczka(kl, t, gora, dol, kol, cx, cy, sk=1.0, alfa=1.0, rozsyp=0.0):
    """Tabliczka z gry nad postacią albo przedmiotem: nazwa i poziom."""
    k = ("tab2", gora, dol)
    if k not in m._pam:
        f1, f2 = czc(int(46 * S)), czc(int(72 * S))
        w = int(max(f1.getlength(gora), f2.getlength(dol)) / S) + 90
        im = Image.new("RGBA", (int(w * S), int(170 * S)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8 * S, 8 * S, (w - 8) * S, 162 * S), 26 * S, fill=(12, 10, 20, 205), outline=kol + (255,), width=max(1, int(6 * S)))
        d.text(((w * S - f1.getlength(gora)) / 2, 24 * S), gora, font=f1, fill=(255, 250, 240, 255))
        d.text(((w * S - f2.getlength(dol)) / 2, 76 * S), dol, font=f2, fill=kol + (255,))
        m._pam[k] = im
    im = m._pam[k]
    if rozsyp:
        a = np.asarray(im).copy()
        r = np.random.default_rng(int(t * KL))
        for _ in range(5):
            y = int(r.integers(0, a.shape[0] - 6))
            a[y:y + int(26 * S) + 2] = np.roll(a[y:y + int(26 * S) + 2], int(r.normal(0, 40 * S * rozsyp)), axis=1)
        im = Image.fromarray(a, "RGBA")
    wklej(kl, im, cx, cy, sk, alfa)


# (od, do, nazwa, poziom, kolor, x, y, skala, zakłócenia)
TABLICE = [(9.86, 10.22, "GRANDMA", "LV. 99", CZERW, 540, 1420, 1.0, True),
           (T["bron_gotowa"] + 0.10, 21.25, "ROCK ON A STICK", "LV. 1", ZOLTY, 540, 1420, 1.0, False),
           (49.98, 51.20, "FOREST SLIME", "LV. 1", ZIELEN, 350, 1500, 0.92, False)]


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
    else:
        im = np.zeros((WY, SZ, 3), np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    if uj:
        if t > 3.1:
            wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80)
            wklej(k, napis("EP. 2", ZOLTY, 34, kontur=0.09), 540, 282, 1, 0.85)
        if t <= 3.3:                                                                       # hak od pierwszej klatki
            a = max(0, 1 - max(0.0, (t - 3.0) / 0.3))
            wklej(k, napis("MY DAD KNOCKS THREE TIMES", BIALY, 116, 930), 540, 385, 1 + 0.02 * t, a)
            wklej(k, napis("THE GATE TOOK MY DAD \u00b7 EP. 2", ZOLTY, 46), 540, 572, 1, a)
    for od, do, txt, kol, r, cx, y, typ in PLAN:
        if not (od <= t < do):
            continue
        u = (t - od) * KL
        sk, ob, a = {0: 0.82, 1: 1.07, 2: 1.03}.get(int(u), 1.0), 0.0, 1.0
        if typ != "napis":
            rodz, ob = typ
            a = min(1.0, (do - t) / 0.12)
            if rodz == "odpuk":
                e = math.exp(-(t - od) / 0.10)
                sk = 1 + 0.45 * e
                cx, y = cx + 16 * e * math.sin(t * 90), y + 14 * e * math.cos(t * 77)
            elif rodz == "szept":
                sk, a = 0.92 + 0.10 * (t - od), min(a, (t - od) / 0.08 + 0.3)
            elif rodz == "glab":                                                           # głos z głębi: narasta i drży
                q = (t - od) / (do - od)
                sk, a = 0.80 + 0.35 * q, min(a, (t - od) / 0.15 + 0.2)
                cx, y = cx + 5 * math.sin(t * 71), y + 5 * math.cos(t * 83)
        wklej(k, napis(txt, kol, int(84 * r), 940), cx, y, sk, min(1.0, a), ob)
    for poc, kon, cx, cy, gest in ((T["gwizd"], 59.1, 540, 820, 0.42),):                    # kołysanka
        if poc <= t < kon + 0.8 and uj in (16,):
            for i in range(int((kon - poc) / gest)):
                q = t - poc - i * gest
                if 0 <= q < 1.5:
                    z = napis("\u266a" if i % 2 else "\u266b", TURKUS, 74, plik=CZ_NUTY, kontur=0.05)
                    wklej(k, z, cx + 150 * math.sin(i * 2.1) + 34 * math.sin(q * 3 + i), cy - 170 * q, 0.7 + 0.25 * q, 0.75 * min(1, q / 0.15) * max(0, 1 - q / 1.5), 10 * math.sin(q * 3 + i))
    for od, do, gora, dol, kol, cx, cy, sk, zakl in TABLICE:
        if od <= t < do:
            q = int((t - od) * KL)
            if zakl:
                if q not in (2, 5):
                    tabliczka(k, t, gora, dol, kol, cx, cy, sk, 0.95, 1.0 if q in (0, 1, 4, 7) else 0.0)
            else:
                tabliczka(k, t, gora, dol, kol, cx, cy, sk * {0: 0.80, 1: 1.08, 2: 1.03}.get(q, 1.0), 0.95)
    if t >= 67.80:
        q = t - 67.80
        wklej(k, napis("WHO HEARD THAT?", BIALY, 128, 900), 540, 860, {0: 0.9, 1: 1.05}.get(int(q * KL), 1.0), 1)
        if q > 0.42:
            wklej(k, napis("EP. 3 SOON", ZOLTY, 66), 540, 1110, 1, min(1, (q - 0.42) / 0.12))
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
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "s1e2", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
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
