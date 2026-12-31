#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż odcinka 6 „Ten Steps Away”: korekcja barw i napisy jak w odcinkach 1–5 (montaz1.py).

    python -B swiat/serial_film/montaz6.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--gra] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png. Dźwięk: <marketing>/muzyka/s1e6/sciezka.wav. Czasy napisów: sekundy od początku kwestii, odczytane z obwiedni nagrań.
Tutaj powstają też: okrągły obraz lunety (ujęcie 3) i licznik dni (ujęcie 4).
"""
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
from czasy6 import CZAS, KONIEC, LEKTOR, T, UJECIA, licznik  # noqa: E402
from montaz1 import A, BABCI, BIALY, KL, M, SZ, WY, ZOLTY, napis, opcja, wklej  # noqa: E402

TURKUS, GAJ = (150, 245, 228), (178, 240, 150)                                            # głos taty · Strażnik
# kwestia, od, do (s od początku kwestii), tekst, kolor, skala
KAWALKI = [
    ("n01b", 0.00, 0.95, "FOR SEVEN YEARS,", BIALY, 1), ("n01b", 1.38, 2.06, "MY DAD WAS", BIALY, 1.05), ("n01b", 2.08, 3.10, "TEN STEPS AWAY.", ZOLTY, 1.15),
    ("n02a", 0.00, 0.85, "HE HAD A CHAIR.", BIALY, 1.05), ("n02a", 1.24, 1.90, "A BLANKET.", BIALY, 1.1), ("n02a", 2.18, 3.35, "AND A WINDOW.", ZOLTY, 1.1),
    ("n03a", 0.00, 1.25, "IT WAS MY WINDOW.", ZOLTY, 1.1),
    ("n04_1", 0.00, 0.62, "ONE DRAWING", BIALY, 1.05), ("n04_1", 0.62, 1.70, "FOR EVERY DAY.", ZOLTY, 1.1),
    ("n04_2", 0.00, 0.40, "EVEN THE", BIALY, 1), ("n04_2", 0.42, 1.45, "EMBARRASSING ONES.", BIALY, 1.05),
    ("ojciec", 0.00, 1.00, "\u201cGOOD NIGHT, BUD.", TURKUS, 1.15), ("ojciec", 1.44, 2.02, "SAME TIME", TURKUS, 1.15), ("ojciec", 2.04, 2.62, "TOMORROW.\u201d", TURKUS, 1.25),
    ("n06_1", 0.00, 0.58, "ONLY SEVEN", BIALY, 1.05), ("n06_1", 0.58, 1.30, "WERE MISSING.", BIALY, 1.05), ("n06_2", 0.00, 1.10, "MY BIRTHDAYS.", ZOLTY, 1.2),
    ("n06_3", 0.00, 0.33, "SOMEBODY", BIALY, 1.05), ("n06_3", 0.34, 1.15, "TOOK THEM.", BIALY, 1.15),
    ("c07", 0.00, 0.40, "\u201cDA\u2014", BIALY, 1.5),
    ("s1_1", 0.05, 1.15, "\u201cSHHH.", GAJ, 1.3), ("s1_2", 0.05, 0.95, "THE DARK", GAJ, 1.1), ("s1_2", 1.26, 1.72, "HEARS", GAJ, 1.1), ("s1_2", 1.74, 2.80, "EVERY WORD.\u201d", GAJ, 1.15),
    ("n08b", 0.00, 0.76, "THAT WASN'T THERE", BIALY, 1), ("n08b", 0.76, 1.35, "BEFORE.", ZOLTY, 1.25),
    ("n09a", 0.00, 0.75, "IT WAS ME.", BIALY, 1.15), ("n09a", 1.16, 1.90, "FROM BEHIND.", ZOLTY, 1.15),
    ("n09b", 0.00, 0.62, "\u2026FROM ONE", ZOLTY, 1.1), ("n09b", 0.62, 1.50, "MINUTE AGO.", ZOLTY, 1.2),
    ("n12_1", 0.00, 0.50, "SHE GAVE ME", BIALY, 1.05), ("n12_1", 0.50, 1.25, "TEN STEPS.", BIALY, 1.15), ("n12_2", 0.00, 0.48, "I NEEDED", BIALY, 1.05), ("n12_2", 0.50, 1.20, "ELEVEN.", ZOLTY, 1.4),
    ("babcia_k", 0.00, 0.90, "\u201c\u2026JUST LIKE", BABCI, 1.1), ("babcia_k", 1.10, 2.85, "HIS FATHER.\u201d", BABCI, 1.2),
]
NAP_Y = 1420
NAP_NIZEJ = {"ojciec": 1530, "s1_1": 1500, "s1_2": 1500, "c07": 1500, "n09a": 1500, "n09b": 1500, "n12_2": 1540, "babcia_k": 1500}      # niżej od łapy z kartką, supła i pyszczków
# od, do, tekst, kolor, skala, x, y, rodzaj
OSOBNE = [(LEKTOR["ojciec"], 23.10, "DAD'S VOICE", TURKUS, 0.52, 540, 1612, "napis")]


def plan_napisow():
    wy = [[LEKTOR[q] + a, LEKTOR[q] + b, txt, kol, r, 540, NAP_NIZEJ.get(q, NAP_Y), "napis"] for q, a, b, txt, kol, r in KAWALKI]
    for x, y in zip(wy, wy[1:]):                                                          # napis trzyma się do następnego, jeśli przerwa jest krótka
        x[1] = y[0] if y[0] - x[1] < 0.35 else min(x[1] + 0.22, y[0])
        for _, _, b, _ in UJECIA:                                                         # i kończy się tuż przed cięciem
            if x[0] < b < x[1]:
                x[1] = b - 0.02
    return wy + [list(q) for q in OSOBNE]


# ujęcie → (ekspozycja, gamma): do wyrównania po obejrzeniu tablicy klatek z pełnego renderu
m.KOREKTA = {n: (1.10, 0.91) for n, *_ in UJECIA}
m.KOREKTA[4] = (0.98, 0.96)                                                                 # jasny papier z bliska; pierwsza jazda (104) ma własną, w klatka(): przy lampie bez wypaleń, test błysków OK
m.KOREKTA[5] = (0.94, 0.97)                                                                 # turkusowy blask Blocky'ego
m.KOREKTA[6] = (0.76, 1.03)                                                                 # ściana z gwoździami tuż przy lampie
m.KOREKTA[109] = m.KOREKTA[10] = (0.88, 1.0)                                                # biała kartka w łapach
m.KOREKTA[133] = (0.78, 1.05)                                                               # rysunek dziecka: kredka nie może się wypalić


def luneta(im, t):
    """Widok przez lunetę: okrąg z miękkim brzegiem, cienkim mosiężnym refleksem i ciemnym wnętrzem tubusu."""
    s = SZ / 1080.0
    q = t - UJECIA[2][1]
    x0, y0 = (540 + 9 * math.sin(q * 1.9)) * s, (880 + 11 * math.sin(q * 2.6 + 0.4)) * s
    r = 505 * s * (1 - 0.35 * math.exp(-q / 0.10))                                        # oko przysuwa się do okularu
    yy, xx = np.mgrid[0:WY, 0:SZ].astype(np.float32)
    d = np.sqrt((xx - x0) ** 2 + (yy - y0) ** 2) / r
    w = np.clip((1.0 - d) / 0.030, 0, 1) * (1 - 0.55 * np.clip((d - 0.62) / 0.38, 0, 1) ** 2)
    kr = np.exp(-((d - 1.012) / 0.0075) ** 2) * (0.30 + 0.70 * np.clip((y0 - yy) / r * 0.6 + (x0 - xx) / r * 0.5, 0, 1))
    return np.clip(im * w[..., None] + kr[..., None] * np.array((168, 116, 52), np.float32) + 5 * (1 - w[..., None]) * (d[..., None] > 1.03), 0, 255).astype(np.uint8)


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
        q = min(1.0, max(0.0, (t - 13.2) / 1.9))                                           # im dalej od lampy, tym jaśniej
        m.KOREKTA[104] = (0.80 + 0.18 * q, 1.02 - 0.06 * q)
        im = m.gradacja(im, 109 if uj == 9 and t < 42.0 else 133 if uj == 13 and 59.7 <= t < 61.5 else 104 if uj == 4 and t < CZESC24 else uj, f)
        if uj == 3:
            im = luneta(im, t)
    else:
        im = np.zeros((WY, SZ, 3), np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    if uj:
        a0, a1 = T["licznik"]
        if a0 <= t < CZESC24:                                                              # licznik dni zamiast nagłówka: podskakuje, gdy się zatrzyma
            n = licznik(t)
            u = 1.14 if a1 < t < a1 + 0.09 else 1.0 + 0.02 * (n % 2) * (t < a1)
            wklej(k, napis("DAY %d" % n, ZOLTY, 124, 960), 540, 226, u, 1)
        elif t >= 3.60:                                                                    # mały nagłówek dopiero po zniknięciu tytułu
            wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80)
            wklej(k, napis("EP. 6", ZOLTY, 34, kontur=0.09), 540, 282, 1, 0.85)
        else:                                                                              # hak od pierwszej klatki
            a = max(0, 1 - max(0.0, (t - 3.3) / 0.3))
            wklej(k, napis("THE GATE TOOK MY DAD \u00b7 EP. 6", ZOLTY, 42), 540, 232, 1, a)
            wklej(k, napis("TEN STEPS", BIALY, 132, 960), 540, 350, 1 + 0.02 * t, a)
            wklej(k, napis("AWAY", ZOLTY, 150, 960), 540, 494, 1 + 0.02 * t, a)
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
    if t >= KONIEC:
        q = t - KONIEC
        for w, y in (("DID YOU", 790), ("SEE HIM?", 930)):
            wklej(k, napis(w, BIALY, 128, 900), 540, y, {0: 0.9, 1: 1.05}.get(int(q * KL), 1.0), 1)
        if q > 0.42:
            wklej(k, napis("EP. 7 SOON", ZOLTY, 66), 540, 1110, 1, min(1, (q - 0.42) / 0.12))
            if GRA:                                                                        # tylko gdy gra jest otwarta dla wszystkich
                wklej(k, napis("CATCRAFTIA \u00b7 ON ROBLOX", BIALY, 40), 540, 1230, 1, min(1, (q - 0.42) / 0.12) * 0.9)
    return np.asarray(k.convert("RGB"))


PLAN = plan_napisow()
CZESC24 = 16.05                                                                             # cięcie na garnek na głowie: numery dni są już na samych rysunkach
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
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "s1e6", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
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
