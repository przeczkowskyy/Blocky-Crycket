#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Film na stronę gry w Roblox (najwyżej 30 s, 1920 × 1080, 60 kl./s): sama rozgrywka, barwy jak w grze, cięcia w takt muzyki z gry.

    python -B strona.py obraz <wyjscie.mp4> [--procesy 3] [--tylko a-b,c-d]     # sekundy filmu
    python -B strona.py klatka <s> <plik.png> …
    python -B strona.py dzwiek                                                 # -> <marketing>/muzyka/strona/sciezka.wav
Ujęcia i zdarzenia liczone w uderzeniach (126 na minutę), czas źródła w ms od pierwszego wpisu dziennika ujęcia.
"""
import json
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import montaz_gra as mg  # noqa: E402

SZ, WY, KL = 1920, 1080, 60
mg.SZ, mg.WY = SZ, WY
B = 60 / 126.0
MS = B * 1000
UD = 60                       # uderzeń razem
CZAS = UD * B
LOGO_OD = 56


def u(od, do, plik, start, kadr=None):
    """Ujęcie od–do (uderzenia), źródło od `start` (ms od pierwszego wpisu dziennika) w tempie 1:1."""
    d = mg.dziennik(plik)
    t0 = d[0][0] if d else int(mg.info(plik)[3][0])
    k = kadr or [(od, .5, .5, 1.0), (do, .5, .5, 1.03)]
    return dict(od=od * B, do=do * B, plik=plik, start=start, klucze=[(od * B, t0 + start), (do * B, t0 + start + (do - od) * MS)],
                kadr=[(q[0] * B,) + tuple(q[1:]) for q in k], kolor=None)


UJ = [
    u(0, 4, "h_boss_2", 3121 - MS, [(0, .5, .5, 1.0), (4, .48, .5, 1.05)]),                  # cios krytyczny w Strażnika
    u(4, 8, "h_bieg_2", 0),                                                                  # bieg przez most
    u(8, 11, "h_slime_1", 9249 - MS),                                                        # walka: cios krytyczny
    u(11, 14, "h_slime_1", 17983 - MS),                                                      # ostatni cios
    u(14, 16, "h_slime_1", 21188),                                                           # VICTORY!
    u(16, 20, "h_awans_1", 219, [(16, .49, .5, 1.0), (20, .49, .5, 1.0)]),                   # LEVEL UP!
    u(20, 23, "kuznia_unique_smok_3", 1905),                                                 # kuźnia: bęben staje na UNIQUE
    u(23, 28, "kuznia_unique_smok_3", 4088 - MS, [(23, .5, .5, 1.0), (28, .5, .44, 1.10)]),  # wynik
    u(28, 30, "jajko_2", 5627 - 2 * MS),                                                     # jajko pęka
    u(30, 36, "jajko_2", 6342 - MS, [(30, .52, .5, 1.0), (36, .52, .5, 1.0)]),                                                         # legendarny pet
    u(36, 39, "h_boss_3", 6867 - MS, [(36, .5, .5, 1.0), (39, .48, .5, 1.05)]),              # ostatni cios w Strażnika
    u(39, 42, "h_boss_3", 8748),                                                             # Strażnik pada
    u(42, 45, "h_boss_3", 10796),                                                            # VICTORY!
    u(45, 47, "brama_bagno_2", 7965),                                                        # klucz w bramie
    u(47, 51, "brama_bagno_2", 9690, [(47, .5, .5, 1.0), (51, .5, .46, 1.10)]),             # wrota się otwierają
    u(51, 54, "przelot_bagno_1", 600),                                                       # następna kraina
    u(54, 60, "przelot_bagno_1", 6118, [(54, .5, .5, 1.0), (60, .5, .46, 1.06)]),            # następny strażnik i logo
]


def ujecie(t):
    for i, x in enumerate(UJ):
        if x["od"] - 1e-6 <= t < x["do"] - 1e-6:
            return i, x
    return len(UJ) - 1, UJ[-1]


_logo = None


def klatka(x, z, t):
    global _logo
    im = z.chwila(mg.ms_zrodla(x, t) + mg.przesuniecie(x, z.ms, t), 26)
    im = mg.kadr(im, x, t, z.h - 14)
    d = t - LOGO_OD * B
    if d < 0:
        return im
    if _logo is None:
        g = Image.open(mg.LOGO).convert("RGBA")
        _logo = g.resize((820, int(820 * g.size[1] / g.size[0])), Image.LANCZOS)
    s = 1 + 0.45 * max(0.0, 1 - d / 0.13) ** 2 - 0.05 * np.exp(-max(0.0, d - 0.13) * 12) * (d > 0.13)
    k = Image.fromarray(im).convert("RGBA")
    mg.wklej(k, _logo, SZ / 2, 842, s, min(1.0, d / 0.07 + 0.2))
    return np.asarray(k.convert("RGB"))


def zrodlo(x, t):
    ms = mg.info(x["plik"])[3]
    return mg.Zrodlo(x["plik"], max(0, mg.indeks(ms, mg.ms_zrodla(x, t)) - 2), None)


def kawalek(arg):
    f0, f1, cel = arg
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZ, WY), "-r", str(KL), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                          "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", cel],
                         stdin=subprocess.PIPE, creationflags=mg.NW)
    z, nr = None, None
    for f in range(f0, f1):
        t = f / KL
        i, x = ujecie(t)
        if i != nr:
            if z:
                z.koniec()
            z, nr = zrodlo(x, t), i
        p.stdin.write(klatka(x, z, t).tobytes())
    if z:
        z.koniec()
    p.stdin.close()
    return p.wait()


def obraz(a):
    n = int(a[a.index("--procesy") + 1]) if "--procesy" in a else 3
    tmp = os.path.join(mg.ROB, "_kaw_s")
    os.makedirs(tmp, exist_ok=True)
    K = int(round(CZAS * KL))
    c = sorted({0, K} | {int(np.ceil(x["od"] * KL - 1e-6)) for x in UJ})
    zad = [(x, y, os.path.join(tmp, "s_%05d_%05d.mp4" % (x, y))) for x, y in zip(c, c[1:])]
    zak = [[float(v) * KL for v in q.split("-")] for q in a[a.index("--tylko") + 1].split(",")] if "--tylko" in a else None
    rob = [z for z in zad if zak is None or not os.path.isfile(z[2]) or any(z[0] < q[1] and z[1] > q[0] for q in zak)]
    with Pool(n) as pula:
        if any(pula.map(kawalek, rob, chunksize=1)):
            sys.exit("ffmpeg: błąd zapisu kawałka")
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w", encoding="utf-8") as f:
        f.write("".join("file '%s'\n" % z[2].replace("\\", "/") for z in zad))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista]
    wav = os.path.join(mg.M, "muzyka", "strona", "sciezka.wav")
    if os.path.isfile(wav):
        cmd += ["-i", wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"]
    if subprocess.run(cmd + ["-t", "%.4f" % (K / KL), "-c:v", "copy", "-movflags", "+faststart", a[0]], creationflags=mg.NW).returncode:
        sys.exit("ffmpeg: błąd łączenia")
    print("gotowe:", a[0], "%.2f s" % (K / KL))


def dzwiek():
    """Muzyka walki ze Strażnikiem z gry (od 8. taktu) i dźwięki gry; kuźnia, jajko i brama z dźwięku nagrania."""
    kat = os.path.join(mg.M, "muzyka", "strona")
    os.makedirs(kat, exist_ok=True)
    gra = os.path.join(mg.REPO, "assets", "audio", "dzwieki") + os.sep
    s = []

    def d(plik, ud, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=round(ud * B, 4), glosnosc_db=gl, **k))
    mz = os.path.join(kat, "walka.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(mg.REPO, "assets", "audio", "muzyka", "muzyka_14_walka_straznik_petla.ogg"),
                    "-ss", "%.5f" % (32 * B), "-t", "%.5f" % (CZAS + 0.05), "-ar", "48000", "-ac", "2", mz], check=True, creationflags=mg.NW)
    d(mz, 0, 0, "muzyka", czas=CZAS, wejscie=0.004, wyjscie=0.35, sciszaj_pod="efekty", o_db=3)
    # dźwięk nagrania w miejscach, których nie ma w osobnych plikach (bez basu, żeby muzyka z nagrania nie gryzła się z naszą)
    for od, do, gl in ((20, 23, 3), (23, 28, 1), (28, 30, 1), (30, 36, 0), (39, 42, 6), (45, 47, 1), (47, 51, 0)):
        x = next(q for q in UJ if abs(q["od"] - od * B) < 1e-6)
        w, h, pts, ms = mg.info(x["plik"])
        ok = ms >= 0
        ss = float(np.interp(x["klucze"][0][1], ms[ok], pts[ok]))
        p = os.path.join(kat, "g_%02d.wav" % od)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % ss, "-t", "%.4f" % ((do - od) * B + 0.12), "-i", os.path.join(mg.NAGR, x["plik"] + ".mp4"),
                        "-vn", "-af", "highpass=f=240,highpass=f=240", "-ar", "48000", "-ac", "2", p], check=True, creationflags=mg.NW)
        d(p, od, gl, czas=(do - od) * B + 0.10, wejscie=0.03, wyjscie=0.14)
    for ud, gl in ((1, 0), (9, -2), (37, 1)):
        d(gra + "sfx_cios_krytyczny.wav", ud, gl, wyrownaj="szczyt", przed=0.05, czas=1.3, wyjscie=0.5)
    d(gra + "sfx_cios_trafiony.wav", 12, 0, wyrownaj="szczyt", przed=0.05, czas=1.2, wyjscie=0.5)
    for ud in (9.05, 12.05):
        d(gra + "sfx_galareta_plusk.wav", ud, -4, wyrownaj="szczyt", przed=0.05)
    d(gra + "sfx_przejscie_chmury.wav", 4, -9, wyrownaj="szczyt", przed=0.4, czas=1.0, wyjscie=0.5)
    d(gra + "sfx_fanfara_zwyciestwa_b.wav", 14.4, -3, wyrownaj="atak", czas=1.3, wyjscie=0.5)
    d(gra + "sfx_awans_poziom.wav", 18, -2, wyrownaj="atak", czas=1.6, wyjscie=0.6)
    d(gra + "sfx_fanfara_zwyciestwa.wav", 42.4, -3, wyrownaj="atak", czas=1.7, wyjscie=0.5)
    d(gra + "sfx_przejscie_chmury.wav", 51, -6, wyrownaj="szczyt", przed=0.4, czas=1.4, wyjscie=0.6)
    d(gra + "sfx_ryk_kolos.wav", 57, -3, wyrownaj="atak", czas=1.35, wyjscie=0.4)
    p = os.path.join(mg.M, "scenariusze", "strona_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(dict(czas=round(CZAS, 4), glosnosc_lufs=-15, ciecia=[round(x["od"], 3) for x in UJ], sciezki=s), f, ensure_ascii=False, indent=1)
    return subprocess.run([sys.executable, "-B", os.path.join(mg.REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", "muzyka/strona/sciezka.wav",
                           "--wykres", os.path.join(kat, "sciezka.png")]).returncode


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    co, a = sys.argv[1], sys.argv[2:]
    if co == "obraz":
        for x in UJ:
            mg.info(x["plik"])
        obraz(a)
    elif co == "klatka":
        for s, p in zip(a[::2], a[1::2]):
            _, x = ujecie(float(s))
            z = zrodlo(x, float(s))
            Image.fromarray(klatka(x, z, float(s))).save(p)
            z.koniec()
    else:
        sys.exit(dzwiek())
