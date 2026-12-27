#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż odcinka 4 „My Grandma Is Level 99”: korekcja barw i napisy jak w odcinkach 1–3 (montaz1.py, montaz2.py).

    python -B swiat/serial_film/montaz4.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--gra] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png. Czasy słów: <marketing>/scenariusze/s1e4_slowa.json. Dźwięk: <marketing>/muzyka/s1e4/sciezka.wav.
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
from czasy4 import CZAS, KONIEC, LEKTOR, T, UJECIA  # noqa: E402
from montaz1 import A, BABCI, BIALY, CZERW, KL, M, SZ, WY, ZOLTY, napis, opcja, wklej  # noqa: E402
from montaz2 import tabliczka  # noqa: E402

TURKUS, ZIELEN, FIOL = (150, 245, 228), (150, 240, 120), (214, 168, 255)              # tata przez Blocky'ego · Blocky · głos z dziury
SZARY, ROZ = (206, 214, 224), (255, 170, 190)
KAWALKI = [
    ("n01b", 0, 2, "MY GRANDMA KNITTED", BIALY, 1), ("n01b", 3, 4, "THREE WOLVES\u2026", BIALY, 1.15), ("n01b", 5, 7, "INTO ONE SWEATER", ZOLTY, 1.1),
    ("n02b", 0, 5, "THE GUARDIAN WAS BLOCKING THE HOLE", BIALY, 1),
    ("n03a", 0, 2, "THEN HIS EYE\u2026", BIALY, 1.05), ("n03a", 3, 4, "TURNED PURPLE", FIOL, 1.2),
    ("babcia6a_1", 0, 2, "\u201cHOLD THESE, SWEETIE.\u201d", BABCI, 1.05),
    ("n04a", 0, 2, "AND SHE NEVER", BIALY, 1), ("n04a", 3, 4, "STOPPED KNITTING", ZOLTY, 1.05),
    ("c01c", 0, 0, "\u201cYOU\u2026", BIALY, 1.1), ("c01c", 1, 2, "KNITTED THEM.\u201d", BIALY, 1.1),
    ("babcia6a_2", 0, 2, "\u201cTHEY LOOKED COLD.\u201d", BABCI, 1.1),
    ("s1", 0, 0, "\u201cWHERE\u2026", FIOL, 1.1), ("s1", 1, 1, "IS\u2026", FIOL, 1.1), ("s1", 2, 3, "THE BOY?\u201d", FIOL, 1.35),
    ("babcia6a_3", 0, 4, "\u201cTHAT IS NOT HIM TALKING.\u201d", BABCI, 1.05),
    ("babcia7_1", 0, 0, "\u201cSIT,", BABCI, 1.6), ("babcia7_1", 1, 1, "MITTENS.\u201d", BABCI, 1.45),
    ("c02a", 0, 0, "\u201cGRANDMA\u2026", BIALY, 1.05), ("c02a", 1, 3, "WHO ARE YOU?\u201d", BIALY, 1.2),
    ("babcia6a_5", 0, 1, "\u201cI TRAINED", BABCI, 1.05), ("babcia6a_5", 2, 4, "THE GREATEST HERO", BABCI, 1.1), ("babcia6a_5", 5, 7, "IN THE KINGDOM.\u201d", BABCI, 1.05),
    ("c03a", 0, 1, "\u201cTHE MILKMAN?!\u201d", BIALY, 1.3),
    ("c04a", 0, 3, "\u201cTHEN WHY DON'T YOU", BIALY, 1), ("c04a", 4, 6, "GO GET HIM?\u201d", BIALY, 1.15),
    ("babcia6a_6", 0, 2, "\u201c\u2026SOMEBODY HAD TO", BABCI, 1), ("babcia6a_6", 3, 5, "STAY WITH YOU.\u201d", BABCI, 1.1),
    ("n05a", 0, 6, "THERE WAS ONE MORE THING IN THERE", BIALY, 1),
    ("n06b", 0, 4, "EVERYBODY ASKS ABOUT MY DAD", BIALY, 1), ("n06b", 5, 10, "NOBODY EVER ASKED ABOUT MY MOM", BIALY, 1), ("n06b", 11, 13, "NOT EVEN ME.", ZOLTY, 1.15),
    ("c05a", 0, 1, "\u201cIS THAT\u2026", BIALY, 1.05), ("c05a", 2, 3, "MY MOM?\u201d", BIALY, 1.3),
    ("ojciecb", 0, 2, "\u201cNEVER TELL HIM", TURKUS, 1.05), ("ojciecb", 3, 5, "ABOUT HIS MOM.\u201d", TURKUS, 1.15),
]
NAP_Y = 1420
NAP_NIZEJ = {"ojciecb": 1560, "c05a": 1560}                                            # tu pod pyszczkiem Blocky'ego
# od, do, tekst, kolor, skala, x, y, rodzaj
OSOBNE = [
    (T["bonk"], T["bonk"] + 0.60, "\u201c\u2026BONK?\u201d", ZIELEN, 1.15, 540, 1500, "napis"),
    (T["plus99"], T["plus99"] + 1.05, "+99 COZY", ZOLTY, 1.45, 540, 1240, "liczba"),
    (T["kicha"], T["kicha"] + 0.62, "ACHOO!", BIALY, 1.35, 540, 1300, ("huk", -5)),
    (T["pstryk"], T["pstryk"] + 0.40, "SNAP", ZOLTY, 1.0, 640, 560, ("huk", 6)),
    (T["korek"], T["korek"] + 0.55, "PLOP.", BIALY, 1.7, 540, 1330, ("huk", -4)),
    (T["zamek"], T["zamek"] + 0.45, "CLICK", ZOLTY, 1.0, 560, 640, ("huk", 5)),
    (T["plop"], T["plop"] + 0.60, "PLOP", ZIELEN, 1.6, 760, 640, ("huk", 7)),
    (T["glos_taty"], T["glos_taty"] + 2.0, "DAD'S VOICE", TURKUS, 0.52, 540, 1478, "napis"),
]


def plan_napisow():
    sl = json.load(open(os.path.join(M, "scenariusze", "s1e4_slowa.json"), encoding="utf-8"))
    wy = []
    for q, a, b, txt, kol, r in KAWALKI:
        wy.append([LEKTOR[q] + sl[q][a][1], LEKTOR[q] + sl[q][b][2] + 0.10, txt, kol, r, 540, NAP_NIZEJ.get(q, NAP_Y), "napis"])
    for x, y in zip(wy, wy[1:]):                                                          # napis trzyma się do następnego, jeśli przerwa jest krótka
        x[1] = y[0] if y[0] - x[1] < 0.35 else min(x[1] + 0.22, y[0])
    return wy + [list(q) for q in OSOBNE]


# ujęcie → (ekspozycja, gamma): wyrównane po obejrzeniu tablicy klatek
m.KOREKTA = {n: (1.10, 0.91) for n, *_ in UJECIA}
m.KOREKTA[2] = (1.45, 0.85)                                                                 # noc pod bramą: ciemniej niż reszta, a film ogląda się na telefonie
m.KOREKTA[15] = (0.94, 0.90)                                                                # odwrót zdjęcia: jaśniej wypala się na białą plamę
# (od, do, nazwa, poziom, kolor, x, y, skala)
TABLICE = [(T["oczy"][0] + 0.02, 13.20, "THORN WOLF", "LV. 8", CZERW, 500, 936, 0.62),
           (T["oczy"][1] + 0.02, 13.20, "THORN WOLF", "LV. 8", CZERW, 736, 850, 0.62),
           (T["oczy"][2] + 0.02, 13.20, "THORN WOLF", "LV. 8", CZERW, 282, 850, 0.62)]


def ujecie(f):
    for n, a, b, _ in UJECIA:
        if int(round(a * KL)) <= f < int(round(b * KL)):
            return n, f - int(round(a * KL)) + 1
    return None, 0


def fiolet(im, sila):
    """Oko Strażnika świeci mocniej niż zakres obrazu i wychodzi białe; w korekcie barw wypalona biel wraca do fioletu."""
    x = im.astype(np.float32) / 255.0
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    w = np.clip((lum - 0.36) / 0.44, 0, 1) * sila * (1 - 0.35 * np.clip((lum - 0.72) / 0.25, 0, 1))      # sam środek zostaje jaśniejszy, inaczej oko jest płaskie
    return (np.clip(x * (1 - w) + lum * np.array([0.84, 0.47, 1.16], np.float32) * w, 0, 1) * 255 + 0.5).astype(np.uint8)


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
        od_oka = T["fiolet"] if uj == 3 else T["oko"] if uj == 10 and t < 41.45 else None      # 41,45: cięcie na zbliżenie babci i Crycketa
        fio = min(1.0, max(0.0, (t - od_oka) / 0.12)) if od_oka else 0.0
        if uj == 3:
            m.KOREKTA[3] = (1.10 - 0.26 * fio, 0.91 + 0.09 * fio)
        im = m.gradacja(im, uj, f)
        if fio:
            im = fiolet(im, 0.75 * fio)
        if T["final"] <= t < T["final"] + 0.13:                                          # błysk, gdy spirala się zaciska
            im = np.clip(im.astype(np.float32) + 120 * (1 - (t - T["final"]) / 0.13), 0, 255).astype(np.uint8)
    else:
        im = np.zeros((WY, SZ, 3), np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    if uj:
        if t >= 3.30 and uj != 18:                                                         # mały nagłówek dopiero po zniknięciu tytułu; w finale zasłaniał oko babci
            wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80)
            wklej(k, napis("EP. 4", ZOLTY, 34, kontur=0.09), 540, 282, 1, 0.85)
        if t <= 3.30:                                                                      # hak od pierwszej klatki
            a = max(0, 1 - max(0.0, (t - 3.0) / 0.3))
            e = min(1.0, max(0.0, (t - 1.12) / 0.30))
            e = e * e * (3 - 2 * e)                                                         # po sekundzie tytuł maleje i odsłania oczy
            wklej(k, napis("MY GRANDMA IS LEVEL 99", BIALY, 114, 930), 540, 382 - 58 * e, (1 + 0.02 * t) * (1 - 0.44 * e), a)
            wklej(k, napis("THE GATE TOOK MY DAD \u00b7 EP. 4", ZOLTY, 42), 540, 232, 1, a)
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
        wklej(k, napis("WHERE IS MY MOM?", BIALY, 128, 900), 540, 860, {0: 0.9, 1: 1.05}.get(int(q * KL), 1.0), 1)
        if q > 0.42:
            wklej(k, napis("EP. 5 SOON", ZOLTY, 66), 540, 1110, 1, min(1, (q - 0.42) / 0.12))
            if GRA:                                                                        # tylko gdy gra jest otwarta dla wszystkich
                wklej(k, napis("CATCRAFTIA \u00b7 ON ROBLOX", BIALY, 40), 540, 1230, 1, min(1, (q - 0.42) / 0.12) * 0.9)
    return np.asarray(k.convert("RGB"))


PLAN = plan_napisow()
GRA = "--gra" in A or os.environ.get("BC_GRA_OTWARTA") == "1"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if os.environ.get("BC_NISKI") == "1":                                                  # obok renderu: niższy priorytet, dziedziczą go też procesy i ffmpeg
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    if "--klatka" in A:
        i = A.index("--klatka")
        for s, p in zip(A[i + 1::2], A[i + 2::2]):
            Image.fromarray(klatka(int(round(float(s) * KL)))).save(p, quality=92)
        return
    f0, f1 = int(round(float(opcja("--od", "0")) * KL)), int(round(float(opcja("--do", str(CZAS))) * KL))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "s1e4", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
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
