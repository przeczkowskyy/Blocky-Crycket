#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż filmu „Patryk i ziemniak”: klatki z film.py + polskie napisy czcionką gry + dźwięki z gry → MP4 (1080 × 1920).

    python -B swiat/film_patryk/montaz.py <folder klatek> <film.mp4> [--okladka okladka.jpg] [--krok 1]

Dźwięk: tylko efekty z gry (assets/audio/dzwieki) i proste uderzenia liczone tutaj. Modny dźwięk dodaje człowiek
w aplikacji TikToka (zasada: nie wmontowujemy cudzych piosenek w plik).
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
SFX = os.path.join(REPO, "assets", "audio", "dzwieki")
CZC = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
LOGO = os.path.join(REPO, "assets", "processed", "LogoCatcraftia.png")
FPS, SR, N = 30, 48000, 600
W, H = 1080, 1920
BIALY, ZOLTY, CZERW, ZIEL = "#FFFFFF", "#FFD83A", "#FF5A45", "#9BEB5A"

# od, do, wiersze [(tekst, kolor, rozmiar)], środek y (ułamek wysokości); góra i dół omijają przyciski TikToka
NAPISY = [
    (0.00, 2.70, [("W TYM MIASTECZKU", BIALY, 96), ("KAŻDY WALCZY", ZOLTY, 118), ("Z POTWORAMI", ZOLTY, 118)], 0.185),
    (2.70, 4.70, [("OPRÓCZ", BIALY, 104), ("PATRYKA", ZOLTY, 168)], 0.70),
    (4.85, 6.20, [("PATRYK,", BIALY, 110), ("KAPUSTKA?", ZIEL, 138)], 0.70),
    (6.35, 7.50, [("PATRYYYK?", BIALY, 130)], 0.70),
    (7.60, 9.90, [("TO MOŻE LEGENDARNY", BIALY, 84), ("MIECZ?", ZOLTY, 140)], 0.73),
    (10.65, 12.20, [("PAPA FRITAS!!!", CZERW, 150)], 0.17),
    (12.66, 13.40, [("KAPUSTKA!!!", ZIEL, 140)], 0.77),
    (14.62, 15.30, [("O NIE.", BIALY, 150)], 0.77),
    (15.70, 16.28, [("JEDEN CIOS.", BIALY, 140)], 0.17),
    (17.00, 20.00, [("NIGDY NIE RUSZAJ", BIALY, 100), ("KAPUSTKI PATRYKA", ZIEL, 112)], 0.165),
]
LOGO_OD = 18.1


def czc(r):
    return ImageFont.truetype(CZC, r)


def napis(wiersze, szer=W - 130):
    """Napis z grubym tuszem i cieniem, dopasowany do szerokości kadru (margines na przyciski z prawej)."""
    czesci = []
    for t, kol, r in wiersze:
        while czc(r).getlength(t) > szer:
            r -= 2
        f = czc(r)
        o = max(8, r // 10)
        im = Image.new("RGBA", (int(f.getlength(t)) + 4 * o, int(r * 1.28) + 4 * o))
        d = ImageDraw.Draw(im)
        d.text((2 * o, 2 * o + r * 0.16 + o * 0.9), t, font=f, fill="#1B1230", stroke_width=o, stroke_fill="#1B1230")
        d.text((2 * o, 2 * o + r * 0.16), t, font=f, fill=kol, stroke_width=o, stroke_fill="#1B1230")
        czesci.append(im)
    zak = 34
    wys = sum(i.height for i in czesci) - zak * (len(czesci) - 1)
    out = Image.new("RGBA", (max(i.width for i in czesci), wys))
    y = 0
    for i in czesci:
        out.alpha_composite(i, ((out.width - i.width) // 2, y))
        y += i.height - zak
    return out


_N = [(a, b, napis(w, W - 130 if y < .4 else 780), y) for a, b, w, y in NAPISY]   # dół: wolne miejsce na ikony TikToka z prawej
_L = Image.open(LOGO).convert("RGBA")
_L = _L.resize((560, int(_L.height * 560 / _L.width)), Image.LANCZOS)


def sprez(u, s=2.2):
    u = min(1, max(0, u)) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def klatka(im, t):
    im = im.convert("RGBA")
    if 15.42 <= t < 15.52 or 16.30 <= t < 16.36:                              # dwa błyski: cios i wybuch
        im = Image.blend(im, Image.new("RGBA", im.size, "white"), 0.72 if t < 15.46 or 16.3 <= t < 16.33 else 0.35)
    for a, b, n, y in _N:
        if a <= t < b - 1e-6:
            s = 0.55 + 0.45 * sprez((t - a) / 0.2) if a > 0 else 1.0
            m = n.resize((max(1, int(n.width * s)), max(1, int(n.height * s))), Image.BICUBIC) if abs(s - 1) > .004 else n
            dx = int(9 * math.sin(t * 70)) if "FRITAS" in str([w for w in NAPISY if w[0] == a]) and t < a + .6 else 0
            x0, y0 = (W - m.width) // 2 + dx, int(H * y - m.height / 2)
            im.alpha_composite(m, (max(0, x0), max(0, y0)), (max(0, -x0), 0))
    if t >= LOGO_OD:
        s = 0.5 + 0.5 * sprez((t - LOGO_OD) / 0.25)
        l = _L.resize((max(1, int(_L.width * s)), max(1, int(_L.height * s))), Image.BICUBIC)
        y = int(H * 0.715)
        im.alpha_composite(l, ((W - l.width) // 2, y - l.height // 2))
        if t > LOGO_OD + .2:
            g = napis([("GRAJ ZA DARMO NA ROBLOX", BIALY, 54)])
            im.alpha_composite(g, ((W - g.width) // 2, y + _L.height // 2 - 26))
    return im.convert("RGB")


# ------------------------------------------------------------------ dźwięk
def wczytaj(n):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SFX, n + ".wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(r, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


def bum(f0=95, f1=34, dl=0.9):
    t = np.arange(int(dl * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 14)
    return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 4.5)


def dzwiek(plik):
    m = np.zeros(int(N / FPS * SR))
    rng = np.random.default_rng(3)

    def daj(x, t, g=0.5, dl=None, tempo=1.0):
        if tempo != 1.0:
            x = np.interp(np.arange(0, len(x) - 1, tempo), np.arange(len(x)), x)
        if dl:
            x = x[:int(dl * SR)].copy()
            k = min(len(x), int(.12 * SR))
            x[-k:] *= np.linspace(1, 0, k)
        i = int(t * SR)
        x = x[:max(0, len(m) - i)]
        m[i:i + len(x)] += x * g

    cios, plusk, klik = wczytaj("sfx_cios_trafiony"), wczytaj("sfx_galareta_plusk"), wczytaj("sfx_klik_przycisk")
    for i, fz in enumerate((0.1, 0.45, 0.78)):                                # cięcia trzech kotów (te same fazy co w film.py)
        for k in range(5):
            t = 0.9 * (k + 0.5 - fz)
            if 0 <= t < 2.55:
                daj(cios, t, 0.5 if i == 0 else 0.26, 0.45, 1 + .12 * i)
                daj(plusk, t + .03, 0.42 if i == 0 else 0.2, None, 1 + .15 * i)
    for a, *_ in NAPISY[1:]:
        daj(klik, a, 0.3)
    for t in np.arange(2.75, 9.7, 1 / 2.2):                                    # ciche „szur-szur” mycia pyszczka
        n = rng.normal(0, 1, int(.13 * SR))
        n = np.convolve(n, np.ones(9) / 9, "same") * np.hanning(len(n))
        daj(n, t, 0.07)
    daj(wczytaj("sfx_porazka"), 6.35, 0.3, 1.1)
    daj(wczytaj("sfx_awans_poziom"), 7.55, 0.5, 1.9)
    daj(wczytaj("sfx_przejscie_chmury"), 9.8, 0.45, 1.1)
    daj(bum(), 10.65, 0.5)
    daj(wczytaj("sfx_ryk_kolos"), 10.75, 0.6, 1.5)
    daj(bum(120, 40, .6), 12.62, 0.45)
    daj(plusk, 12.62, 0.9, None, 0.7)
    for t in (13.75, 14.05, 14.35, 14.62, 14.88, 15.10):                       # bicie serca w ciszy
        daj(bum(62, 38, .22), t, 0.24)
    t = np.arange(int(1.1 * SR)) / SR
    daj(np.sin(2 * np.pi * (55 * t + 30 * t ** 2)) * (t / 1.1) ** 2, 14.2, 0.14)
    daj(wczytaj("sfx_unik"), 15.3, 0.8)
    daj(wczytaj("sfx_cios_krytyczny"), 15.42, 0.85, 0.85)
    daj(bum(), 16.3, 0.55)
    daj(wczytaj("sfx_blok_tarcza"), 16.3, 0.45, 0.8)
    for k in range(70):                                                       # frytki stukają o bruk
        n = rng.normal(0, 1, int(.03 * SR)) * np.exp(-np.arange(int(.03 * SR)) / 260)
        daj(n, rng.triangular(16.9, 17.5, 18.2), rng.uniform(.04, .13))
    daj(wczytaj("sfx_monety"), 18.1, 0.4, 1.4)
    for t in np.arange(18.6, 19.9, 1 / 2.2):
        n = np.convolve(rng.normal(0, 1, int(.13 * SR)), np.ones(9) / 9, "same") * np.hanning(int(.13 * SR))
        daj(n, t, 0.07)
    m = np.tanh(m * 2.6)
    m *= 0.89 / np.abs(m).max()
    m[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", plik],
                   input=m.astype(np.float32).tobytes(), check=True)


def main():
    A = sys.argv[1:]
    kl, film = A[0], A[1]
    krok = int(A[A.index("--krok") + 1]) if "--krok" in A else 1
    wav = film[:-4] + "_dzwiek.wav"
    dzwiek(wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS / krok), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", film], stdin=subprocess.PIPE)
    for f in range(0, N, krok):
        im = Image.open("%s/k%04d.png" % (kl, f))
        if im.size != (W, H):
            im = im.resize((W, H), Image.BICUBIC)
        p.stdin.write(klatka(im, f / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg: błąd")
    os.remove(wav)
    if "--okladka" in A:
        klatka(Image.open("%s/k%04d.png" % (kl, 105)), 3.5).save(A[A.index("--okladka") + 1], quality=93)
    print("GOTOWE", film, os.path.getsize(film) // 1024, "KB")


if __name__ == "__main__":
    main()
