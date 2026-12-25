#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż krótkiego filmu „NOT Mittens” (odpowiedź na komentarz): dymek z komentarzem, napisy i dźwięk; reszta jak w montaz1.py.

    python -B swiat/serial_film/montazk1.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--klatka s plik.jpg]
Klatki: <katalog>/uNN/0001.png. Dźwięk: <marketing>/muzyka/k1/sciezka.wav (dzwiekk1.py).
"""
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
from czasyk1 import CZAS, LEKTOR as L, T, UJECIA  # noqa: E402
from montaz1 import A, BIALY, CZERW, KL, M, S, SZ, WY, ZOLTY, czc, napis, opcja, wklej  # noqa: E402

ZIELEN, SZARY = (150, 240, 120), (206, 214, 224)                                       # Blocky · świerszcz
KOMENTARZ = "\u2026is mittens doin here?"                                               # pierwszy komentarz pod odcinkiem 1, bez nazwy konta
KROJ = r"C:\Windows\Fonts\%s.ttf"
NAP_Y = 1420
# od, do, tekst, kolor, skala, x, y, rodzaj
PLAN = [
    (L["n1a"], L["n1a"] + 0.98, "MY NAME IS", BIALY, 1.05, 540, NAP_Y, "napis"), (L["n1a"] + 0.98, L["n1a"] + 1.50, "NOT", ZOLTY, 2.0, 540, NAP_Y, "napis"),
    (L["n1a"] + 1.50, T["swierszcz"], "MITTENS.", BIALY, 1.25, 540, NAP_Y, "napis"),
    (T["swierszcz"] + 0.02, UJECIA[0][2], "*CRICKET*", SZARY, 0.62, 300, 1130, ("szept", -4)),
    (L["m1"] + 0.10, UJECIA[1][2] - 0.02, "MITTENS!", ZIELEN, 1.7, 540, NAP_Y + 75, ("huk", -4)),              # niżej niż zwykle: Blocky ląduje pyszczkiem tuż nad napisem
    (L["n2a"], UJECIA[2][2] - 0.10, "CRYCKET.", BIALY, 1.35, 540, NAP_Y, "napis"),
    (L["m2"] + 0.10, UJECIA[3][2] - 0.02, "MITTENS!", ZIELEN, 2.0, 540, NAP_Y + 60, ("huk", 5)),
    (L["n3a"], L["n3a"] + 0.80, "CRYC\u2026", BIALY, 1.35, 540, NAP_Y + 90, "drzy"), (L["n3a"] + 0.80, UJECIA[4][2], "CRYC\u2026KET.", BIALY, 1.35, 540, NAP_Y + 90, "drzy"),
    (L["m3"] + 0.12, UJECIA[5][2] - 0.06, "\u2026MITTENS?", ZIELEN, 1.35, 540, NAP_Y + 60, "napis"),
    (L["g1"] + 0.05, UJECIA[6][2] - 0.10, "\u201c\u2026MITTENS?\u201d", CZERW, 1.9, 540, 470, ("glab", 0)),
    (L["n4b"], L["n4b"] + 0.86, "MITTENS IS FINE.", BIALY, 1.0, 540, NAP_Y, "drzy"), (L["n4b"] + 0.98, CZAS, "MITTENS IS FINE.", ZOLTY, 1.08, 540, NAP_Y, "drzy"),
]
# ujęcie → (ekspozycja, gamma)
m.KOREKTA = {n: (1.10, 0.91) for n, *_ in UJECIA}


def dymek():
    """Biały dymek z cytatem z komentarza; ogonek w stronę Crycketa."""
    f, f2 = czc(int(70 * S), KROJ % "segoeuib"), czc(int(34 * S), KROJ % "segoeui")                # zwykły krój: ma wyglądać jak czyjś komentarz, nie jak napis z gry
    w, h, z = f.getlength(KOMENTARZ) + 84 * S, 168 * S, 3
    im = Image.new("RGBA", (int((w + 40 * S) * z), int((h + 70 * S) * z)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = [q * z for q in (20 * S, 14 * S, 20 * S + w, 14 * S + h)]
    c = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((x0, y0 + 8 * S * z, x1, y1 + 8 * S * z), 44 * S * z, fill=(0, 0, 0, 120))
    im.alpha_composite(Image.fromarray(cv2.GaussianBlur(np.asarray(c), (0, 0), 7 * S * z), "RGBA"))
    ox = x0 + 0.60 * (x1 - x0)
    d.polygon([(ox, y1 - 6 * z), (ox + 62 * S * z, y1 - 6 * z), (ox + 52 * S * z, y1 + 44 * S * z)], fill=(255, 255, 255, 255))
    d.rounded_rectangle((x0, y0, x1, y1), 44 * S * z, fill=(255, 255, 255, 255))
    im = im.resize((im.size[0] // z, im.size[1] // z), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.text((62 * S, 24 * S), "a comment", font=f2, fill=(120, 126, 138, 255))
    d.text((62 * S, 62 * S), KOMENTARZ, font=f, fill=(22, 24, 30, 255))
    return im


DYMEK = dymek()


def ujecie(f):
    for n, a, b, _ in UJECIA:
        if int(round(a * KL)) <= f < int(round(b * KL)):
            return n, f - int(round(a * KL)) + 1
    return None, 0


def klatka(f):
    t = f / KL
    uj, lk = ujecie(f)
    im = cv2.imread(os.path.join(A[0], "u%02d" % uj, "%04d.png" % lk)) if uj else None
    if im is None:
        im = np.zeros((WY, SZ, 3), np.uint8)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    if im.shape[1] != SZ:
        im = cv2.resize(im, (SZ, WY), interpolation=cv2.INTER_LANCZOS4)
        if SZ >= 1000:
            im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.3), -0.35, 0)
    k = Image.fromarray(m.gradacja(im, uj, f)).convert("RGBA")
    if t < UJECIA[0][2]:                                                                 # hak od pierwszej klatki: cudzy komentarz, potem odpowiedź
        wklej(k, DYMEK, 540, 318, 1 + 0.012 * t, 1)
    else:
        wklej(k, napis("THE GATE TOOK MY DAD", BIALY, 38, kontur=0.09), 540, 236, 1, 0.80)
    for od, do, txt, kol, r, cx, y, typ in PLAN:
        if not (od <= t < do):
            continue
        u = (t - od) * KL
        sk, ob, a = {0: 0.82, 1: 1.07, 2: 1.03}.get(int(u), 1.0), 0.0, 1.0
        if typ == "drzy":                                                                # przez zęby i ze strachu: litery drżą
            cx, y = cx + 3.0 * math.sin(t * 97), y + 2.4 * math.cos(t * 113)
        elif typ != "napis":
            rodz, ob = typ
            if rodz == "huk":
                e = math.exp(-(t - od) / 0.10)
                sk = 1 + 0.45 * e
                cx, y = cx + 16 * e * math.sin(t * 90), y + 14 * e * math.cos(t * 77)
            elif rodz == "szept":
                sk, a = 0.92 + 0.10 * (t - od), min(1.0, (t - od) / 0.08 + 0.3)
            elif rodz == "glab":                                                         # wyłania się z ciemności i powoli rośnie
                sk, a = 0.90 + 0.10 * (t - od), min(1.0, (t - od) / 0.35, (do - t) / 0.25)
        wklej(k, napis(txt, kol, int(84 * r), 940), cx, y, sk, a, ob)
    return np.asarray(k.convert("RGB"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--klatka" in A:
        i = A.index("--klatka")
        for s, p in zip(A[i + 1::2], A[i + 2::2]):
            Image.fromarray(klatka(int(round(float(s) * KL)))).save(p, quality=92)
        return
    f0, f1 = int(round(float(opcja("--od", "0")) * KL)), int(round(float(opcja("--do", str(CZAS))) * KL))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, "muzyka", "k1", "sciezka.wav"), "-t", "%.4f" % ((f1 - f0) / KL),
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
