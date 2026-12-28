#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż krótkiego filmu o dwóch światach (czasyk3.py): korekcja barw z miękką ciepłą poświatą, spokojne napisy, dźwięk; reszta jak w montaz1.py.

    python -B swiat/serial_film/montazk3.py <katalog klatek> <wyjscie.mp4> [--szer 1080] [--od s] [--do s] [--procesy 3] [--klatka s plik.jpg]
                                            [--sciezka muzyka/k3/sciezka.wav] [--podglad] [--crf 18]
Klatki: <katalog>/uNN/0001.png. --podglad dopisuje w rogu PODGLĄD (małe klatki próbne nigdy nie udają gotowego filmu).
"""
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaz1 as m  # noqa: E402
from czasyk3 import CZAS, NAPISY, UJECIA, biel  # noqa: E402
from montaz1 import A, BIALY, KL, M, SZ, WY, ZOLTY, czc, napis, opcja, wklej  # noqa: E402

KROJ = r"C:\Windows\Fonts\ARLRDBD.TTF"                                                  # okrągły, spokojny krój: historia, nie reklama gry
PX, NAP_Y, WIERSZ = 76, 300, 92
KOREKTA = {0: (1.12, 0.92), 1: (1.12, 0.92), 2: (1.16, 0.92), 3: (1.12, 0.93), 4: (1.10, 0.94), 5: (1.10, 0.94), 6: (1.16, 0.90), 7: (1.08, 0.95), 8: (1.10, 0.94), 9: (1.14, 0.92)}       # (ekspozycja, gamma) ujęcia
POSWIATA = {5: ((1.8, 0.75), (3.3, 0.40)), 6: ((2.1, 1.0), (3.1, 0.42)), 8: ((0.0, 0.55), (1.2, 0.55))}      # siła poświaty w czasie ujęcia: (sekunda, siła) od i do; reszta ujęć 1
PRZYGAS = {6: ((2.1, 1.0), (3.1, 0.92)), 5: ((1.8, 1.0), (3.3, 0.92))}                     # ekspozycja razy tyle: jasna łuna nie może wypalić pustego trawnika
BLASK = np.array([255, 243, 224], np.float32)                                            # kolor łuny, która na chwilę zakrywa kadr między ujęciem 7 i 8
_pam = {}


def wczasie(tab, uj, lk):
    """Wartość z tabeli (sekunda, siła) → (sekunda, siła) w klatce lk ujęcia, miękko."""
    if uj not in tab:
        return 1.0
    (t0, a), (t1, b) = tab[uj]
    p = min(1.0, max(0.0, ((lk - 1) / KL - t0) / max(t1 - t0, 1e-6)))
    return a + (b - a) * p * p * (3 - 2 * p)


def barwy(im, eks, gam, f, posw=1.0):
    """Korekcja filmu: miękka ciepła poświata, chłodne cienie, ciepłe światła, winieta, ziarno."""
    x = np.power(np.clip(im.astype(np.float32) / 255.0 * eks, 0, 1.5), gam)
    w = np.array([0.2126, 0.7152, 0.0722], np.float32)
    s = cv2.resize(x, (SZ // 6, WY // 6), interpolation=cv2.INTER_AREA)
    j = np.clip(0.45 * (s @ w)[..., None] + 0.55 * s.max(2, keepdims=True) - 0.80, 0, 1) * s * 2.2
    b = cv2.GaussianBlur(j, (0, 0), 4 * m.S) * 0.45 + cv2.GaussianBlur(j, (0, 0), 20 * m.S) * 0.75
    x = x + cv2.resize(b, (SZ, WY), interpolation=cv2.INTER_LINEAR) * np.array([1.0, 0.84, 0.74], np.float32) * posw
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


def ujecie(f):
    for n, a, b, _ in UJECIA:
        if int(round(a * KL)) <= f < int(round(b * KL)):
            return n, f - int(round(a * KL)) + 1
    return None, 0


def klatka(f):
    t = f / KL
    uj, lk = ujecie(f)
    im = cv2.imread(os.path.join(A[0], "u%02d" % uj, "%04d.png" % lk)) if uj is not None else None
    if im is None:
        im = np.zeros((WY, SZ, 3), np.uint8)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    if im.shape[1] != SZ:
        im = cv2.resize(im, (SZ, WY), interpolation=cv2.INTER_LANCZOS4)
    eks, gam = KOREKTA.get(uj, (1, 1))
    im = barwy(im, eks * wczasie(PRZYGAS, uj, lk), gam, f, wczasie(POSWIATA, uj, lk))
    b = biel(t)
    if b > 0.002:                                                                          # jedyny rozbłysk w filmie: narasta 1 s i opada 1 s, bez migania
        im = (255 - (255 - im.astype(np.float32)) * (1 - 0.55 * b)) * (1 - b) + BLASK * b
        im = (np.clip(im, 0, 255) + 0.5).astype(np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    for od, do, wiersze in NAPISY:
        if not (od <= t < do):
            continue
        a = min(1.0, 1.0 if od <= 0 else (t - od + 0.5 / KL) / 0.22, (do - t) / 0.22)              # wchodzi i gaśnie miękko; pierwszy stoi od pierwszej klatki
        for i, w in enumerate(wiersze):
            zolty = w.startswith("*")
            wklej(k, napis(w.lstrip("*"), ZOLTY if zolty else BIALY, PX, 1000, plik=KROJ, kontur=0.085, cien=0.75), 540, NAP_Y + i * WIERSZ + 10 * (1 - a), 1, a)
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
           "-ss", "%.4f" % (f0 / KL), "-i", os.path.join(M, opcja("--sciezka", "muzyka/k3/sciezka.wav")), "-t", "%.4f" % ((f1 - f0) / KL),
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
