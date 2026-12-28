#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż odcinka 5 „My Sword Is Made of the Gate”: korekcja barw i napisy jak w odcinkach 1–4 (montaz1.py, montaz2.py).

    python -B swiat/serial_film/montaz5.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--gra] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png. Czasy słów: <marketing>/scenariusze/s1e5_slowa.json (gdy głosu jeszcze nie ma, czasy są szacowane). Dźwięk: <marketing>/muzyka/s1e5/sciezka.wav.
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
from czasy5 import CZAS, KONIEC, LEKTOR, NAPISY, T, UJECIA  # noqa: E402
from montaz1 import A, BABCI, BIALY, CZERW, KL, M, SZ, WY, ZOLTY, napis, opcja, wklej  # noqa: E402
from montaz2 import tabliczka  # noqa: E402

TURKUS, GAJ, FIOL, KOWAL, SZARY = (150, 245, 228), (178, 240, 150), (214, 168, 255), (255, 178, 104), (206, 214, 224)   # tata przez Blocky'ego · Strażnik · ktoś w środku · kowal · COMMON
KAWALKI = [
    ("n01a", 0, 4, "THE GATE TOOK MY DAD.", BIALY, 1), ("n01a", 5, 9, "SO I MADE A SWORD\u2026", BIALY, 1.1), ("n01a", 10, 13, "OUT OF THE GATE.", ZOLTY, 1.2),
    ("c01a", 0, 2, "\u201cWHERE ARE THEY?\u201d", BIALY, 1.1),
    ("babcia_1", 0, 4, "\u201cI PROMISED NOT TO TELL.", BABCI, 1.05), ("babcia_2", 0, 3, "BUT I CAN MEASURE.", BABCI, 1.1),
    ("babcia_3", 0, 1, "TEN STEPS.", BABCI, 1.3), ("babcia_4", 0, 1, "NOT ELEVEN.\u201d", BABCI, 1.3),
    ("n02a", 0, 2, "FIRST, I NEEDED", BIALY, 1), ("n02a", 3, 5, "A REAL WEAPON.", ZOLTY, 1.15),
    ("c02a", 0, 2, "\u201cIT'S A PLANK.\u201d", BIALY, 1.15),
    ("kowal", 0, 1, "\u201cIT'S A", KOWAL, 1.25), ("kowal", 2, 2, "SWORD.\u201d", KOWAL, 1.7),
    ("n03a", 0, 2, "THE GUARDIAN WAS", BIALY, 1), ("n03a", 3, 5, "MY DAD'S FRIEND.", BIALY, 1.05), ("n03a", 6, 8, "SOMEBODY ELSE WAS", FIOL, 1), ("n03a", 9, 11, "IN THERE NOW.", FIOL, 1.15),
    ("n04a", 0, 3, "BUT I'D BEEN WATCHING", BIALY, 1), ("n04a", 4, 4, "GRANDMA.", ZOLTY, 1.3),
    ("n05a", 0, 2, "TWICE AS STRONG", BIALY, 1.05), ("n05a", 3, 5, "AS LAST TIME.", BIALY, 1.05),
    ("ojcieca", 0, 1, "\u201cBE GENTLE.\u201d", TURKUS, 1.35),
    ("n06a", 0, 3, "HE'D MADE A PROMISE.", BIALY, 1), ("n06a", 4, 6, "SOMEWHERE IN THERE\u2026", BIALY, 1), ("n06a", 7, 8, "HE REMEMBERED.", ZOLTY, 1.15),
    ("s2", 0, 2, "\u201c\u2026THAT WAS GENTLE.\u201d", GAJ, 1.1),
    ("n07a", 0, 2, "HE WAS NEVER", BIALY, 1), ("n07a", 3, 5, "GUARDING THE GATE.", BIALY, 1), ("n07a", 6, 8, "HE WAS GUARDING", BIALY, 1.05), ("n07a", 9, 10, "A DOOR.", ZOLTY, 1.5),
    ("c03a", 0, 2, "\u201c\u2026ONE STEP LEFT.\u201d", BIALY, 1.15),
]
NAP_Y = 1420
NAP_NIZEJ = {"ojcieca": 1560, "kowal": 872}                                             # pod pyszczkiem Blocky'ego; między twarzą kowala i małego kota
# od, do, tekst, kolor, skala, x, y, rodzaj
OSOBNE = [
    (T["oko2"] + 0.10, 37.40, "ROUND TWO", FIOL, 1.75, 540, 1300, ("huk", -4)),
    (T["garsc"] + 0.28, 50.88, "DAD'S VOICE", TURKUS, 0.52, 540, 1478, "napis"),
]
DLUZEJ = {"ojcieca": 50.88}                                                            # „Be gentle.” zostaje przez cały bezruch, aż do cięcia (50,90)


def slowa():
    """Czasy słów z nagrań; zanim głos powstanie, słowa rozkładają się równo po ok. 0,3 s, żeby dało się obejrzeć napisy."""
    wy = {q: [[w, 0.30 * i, 0.30 * i + 0.27] for i, w in enumerate(v.split())] for q, v in NAPISY.items()}
    for n, tylko in (("s1e3", ("ojcieca", "s2")), ("s1e5", None)):                       # „Be gentle.” i „That was gentle.” są z odcinka 3
        p = os.path.join(M, "scenariusze", n + "_slowa.json")
        if os.path.exists(p):
            wy.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if k in wy and (tylko is None or k in tylko)})
    return wy


def plan_napisow():
    sl = slowa()
    wy = []
    for q, a, b, txt, kol, r in KAWALKI:
        wy.append([LEKTOR[q] + sl[q][a][1], LEKTOR[q] + sl[q][b][2] + 0.10, txt, kol, r, 540, NAP_NIZEJ.get(q, NAP_Y), "napis"])
    for x, y in zip(wy, wy[1:]):                                                          # napis trzyma się do następnego, jeśli przerwa jest krótka
        x[1] = y[0] if y[0] - x[1] < 0.35 else min(x[1] + 0.22, y[0])
    for x, (q, *_) in zip(wy, KAWALKI):
        x[1] = DLUZEJ.get(q, x[1])
    for od, _, _, _, _, _, cy, _ in TABLICE:                                              # napis ustępuje tabliczce, która wchodzi w to samo miejsce
        for x in wy:
            if x[0] < od < x[1] and abs(x[6] - cy) < 120:
                x[1] = od
    return wy + [list(q) for q in OSOBNE]


# ujęcie → (ekspozycja, gamma): do wyrównania po obejrzeniu tablicy klatek z pełnego renderu
m.KOREKTA = {n: (1.10, 0.91) for n, *_ in UJECIA}
m.KOREKTA[7] = (1.30, 0.86)                                                                 # ciemny las przed otwarciem oka, a film ogląda się na telefonie
m.KOREKTA[8] = m.KOREKTA[9] = m.KOREKTA[10] = (0.97, 0.97)                                  # jasne kamienie Strażnika: przy 1,10 robiła się z nich biała plama
m.KOREKTA[132] = (0.86, 1.02)                                                               # zbliżenie „That was gentle” (druga połowa ujęcia 11)
# (od, do, nazwa, poziom, kolor, x, y, skala)
TABLICE = [(T["tabliczka"], 29.46, "PICKET FENCE SWORD", "COMMON \u00b7 LV. 1", SZARY, 540, 868, 1.12),
           (59.95, 61.60, "CRYCKET", "LEVEL UP \u00b7 LV. 11", ZOLTY, 540, 1190, 1.1)]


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
        fio = min(1.0, max(0.0, (t - T["oko"]) / 0.12)) if uj == 7 else 0.0
        im = m.gradacja(im, 132 if uj == 11 and t >= ZIELONE else uj, f)
        if fio:
            im = fiolet(im, 0.75 * fio)
    else:
        im = np.zeros((WY, SZ, 3), np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    if uj:
        if t >= 3.30:                                                                      # mały nagłówek dopiero po zniknięciu tytułu
            wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80)
            wklej(k, napis("EP. 5", ZOLTY, 34, kontur=0.09), 540, 282, 1, 0.85)
        if t <= 3.30:                                                                      # hak od pierwszej klatki
            a = max(0, 1 - max(0.0, (t - 3.0) / 0.3))
            e = min(1.0, max(0.0, (t - 1.12) / 0.30))
            e = e * e * (3 - 2 * e)                                                         # po trzecim uderzeniu młota tytuł maleje i odsłania miecz
            wklej(k, napis("MY SWORD IS MADE", BIALY, 104, 960), 540, 340 - 40 * e, (1 + 0.02 * t) * (1 - 0.44 * e), a)
            wklej(k, napis("OF THE GATE", ZOLTY, 132, 960), 540, 466 - 104 * e, (1 + 0.02 * t) * (1 - 0.44 * e), a)
            wklej(k, napis("THE GATE TOOK MY DAD \u00b7 EP. 5", ZOLTY, 42), 540, 232, 1, a)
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
        for w, y in (("WHAT'S BEHIND", 790), ("THE DOOR?", 930)):
            wklej(k, napis(w, BIALY, 128, 900), 540, y, {0: 0.9, 1: 1.05}.get(int(q * KL), 1.0), 1)
        if q > 0.42:
            wklej(k, napis("EP. 6 SOON", ZOLTY, 66), 540, 1110, 1, min(1, (q - 0.42) / 0.12))
            if GRA:                                                                        # tylko gdy gra jest otwarta dla wszystkich
                wklej(k, napis("CATCRAFTIA \u00b7 ON ROBLOX", BIALY, 40), 540, 1230, 1, min(1, (q - 0.42) / 0.12) * 0.9)
    return np.asarray(k.convert("RGB"))


PLAN = plan_napisow()
ZIELONE = T["skorupa"] - 0.16                                                                # cięcie na twarz Strażnika tuż przed pęknięciem skorupy (część 32)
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
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "s1e5", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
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
