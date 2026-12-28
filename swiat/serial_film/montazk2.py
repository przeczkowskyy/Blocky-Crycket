#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż krótkiego filmu „Two Earths” (czasyk2.py): korekcja barw, spokojne napisy, dźwięk; reszta jak w montaz1.py.

    python -B swiat/serial_film/montazk2.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--klatka s plik.jpg]
                                            [--sciezka muzyka/k2/sciezka.wav] [--podglad] [--crf 18]
Klatki: <katalog>/uNN/0001.png. --podglad dopisuje w rogu PODGLĄD (małe klatki próbne nigdy nie udają gotowego filmu).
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
from czasyk2 import CZAS, NAPISY, T, UJECIA  # noqa: E402
from montaz1 import A, BIALY, KL, M, SZ, WY, ZOLTY, czc, napis, opcja, wklej  # noqa: E402

KROJ = r"C:\Windows\Fonts\ARLRDBD.TTF"                                                  # okrągły, spokojny krój: historia, nie reklama gry
PX, NAP_Y, WIERSZ = 76, 372, 92
KOSMOS = (1.02, 0.97)
DOM = {1: (1.16, 0.90), 2: (1.24, 0.90), 3: (1.04, 0.95), 4: (1.10, 0.92), 5: (1.10, 0.92)}
_pam = {}


def barwy(im, eks, gam, f):
    """Korekcja filmu: planety są nasycone i jasne, więc poświata tylko z naprawdę białych miejsc (słońce, okna), chłodne cienie, ciepłe światła, winieta, ziarno."""
    x = np.power(np.clip(im.astype(np.float32) / 255.0 * eks, 0, 1.5), gam)
    w = np.array([0.2126, 0.7152, 0.0722], np.float32)
    s = cv2.resize(x, (SZ // 6, WY // 6), interpolation=cv2.INTER_AREA)
    j = np.clip((s @ w)[..., None] - 0.80, 0, 1) * s * 2.2
    b = cv2.GaussianBlur(j, (0, 0), 4 * m.S) * 0.45 + cv2.GaussianBlur(j, (0, 0), 20 * m.S) * 0.75
    x = x + cv2.resize(b, (SZ, WY), interpolation=cv2.INTER_LINEAR) * np.array([1.0, 0.86, 0.70], np.float32)
    lum = (x @ w)[..., None]
    x = x + np.clip(0.42 - lum, 0, 1) * np.array([-0.030, 0.002, 0.045], np.float32) * np.clip(lum * 9, 0, 1) + np.clip(lum - 0.5, 0, 1) * np.array([0.05, 0.012, -0.05], np.float32)
    x = np.clip(x, 0, 1.4)
    x = np.clip(x / (1 + np.maximum(0, x - 0.80) * 0.60), 0, 1)
    x = x * 0.72 + (x * x * (3 - 2 * x)) * 0.28
    lum = (x @ w)[..., None]
    x = lum + (x - lum) * 1.06
    if not _pam:
        yy, xx = np.mgrid[0:WY, 0:SZ].astype(np.float32)
        r = np.sqrt(((xx / SZ - 0.5) / 0.80) ** 2 + ((yy / WY - 0.50) / 0.82) ** 2)
        _pam["win"] = (1 - 0.36 * np.clip((r - 0.42) / 0.55, 0, 1) ** 1.8)[..., None]
        _pam["ziarno"] = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (WY + 64, SZ + 64)).astype(np.float32), (0, 0), 0.8) * 1.6
    oy, ox = np.random.default_rng(f).integers(0, 64, 2)
    x = x * _pam["win"] + _pam["ziarno"][oy:oy + WY, ox:ox + SZ, None] * 0.010 * (1.2 - lum)
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def gl(x, a, b):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def korekta(uj, t):
    """(ekspozycja, gamma): w kosmosie ta sama w ujęciu 1 i 5, żeby film się zapętlał bez skoku jasności; przy domu jaśniej."""
    w = 1.0
    if uj == 1:
        w = gl(t, T["ladowanie"] - 1.6, T["ladowanie"] - 0.3)
    elif uj == 5:
        w = 1 - gl(t, T["odlot"] + 0.5, T["odlot"] + 1.9)
    return tuple(a + (b - a) * w for a, b in zip(KOSMOS, DOM[uj]))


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
    k = Image.fromarray(barwy(im, *(korekta(uj, t) if uj else (1, 1)), f)).convert("RGBA")
    for od, do, wiersze in NAPISY:
        if not (od <= t < do):
            continue
        a = min(1.0, 1.0 if od <= 0 else (t - od + 0.5 / KL) / 0.22, (do - t) / 0.22)              # wchodzi i gaśnie miękko; pierwszy stoi od pierwszej klatki
        for i, w in enumerate(wiersze):
            zolty = w.startswith("*")
            wklej(k, napis(w.lstrip("*"), ZOLTY if zolty else BIALY, PX, 1000, plik=KROJ, kontur=0.085, cien=0.75), 540, NAP_Y + i * WIERSZ + 10 * (1 - a), 1, a)
    q = t - T["boop"]
    if 0 <= q < 0.80:                                                                            # jedyny żart w kadrze: ciche „boop”
        sk = {0: 0.80, 1: 1.10, 2: 1.04}.get(int(q * KL), 1.0)
        wklej(k, napis("boop.", BIALY, 104, 700, plik=KROJ, kontur=0.085, cien=0.75), 540, NAP_Y + 40, sk, min(1.0, (0.80 - q) / 0.22), -4)
    if "--podglad" in A:
        wklej(k, napis("PODGLĄD", ZOLTY, 44, 500, plik=r"C:\Windows\Fonts\segoeuib.ttf"), 900, 1840, 1, 0.9)
    return np.asarray(k.convert("RGB"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--klatka" in A:
        i = A.index("--klatka")
        for s, p in zip(A[i + 1::2], A[i + 2::2]):
            if s.startswith("--"):
                break
            Image.fromarray(klatka(int(round(float(s) * KL)))).save(p, quality=92)
        return
    f0, f1 = int(round(float(opcja("--od", "0")) * KL)), int(round(float(opcja("--do", str(CZAS))) * KL))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, opcja("--sciezka", "muzyka/k2/sciezka.wav")), "-t", "%.4f" % ((f1 - f0) / KL),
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
