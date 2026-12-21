#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Składa ujęcie 1080 × 1920 / 30 kl./s z nagrania Studio zrobionego w zwolnieniu (obrócona kamera).

    python -B swiat/zapowiedz_film/skladaj.py <nagranie.mp4> <pts.json> --czas 3.0 --skala 0.5 --wyjscie ujecie01.mp4
           [--kontakt kontakt.jpg]

Jak: znacznik Film.luau w prawym dolnym rogu ekranu jest magentą przed startem zegara i zielony od t = 0.
Pierwsza zielona klatka wyznacza początek; klatka k gotowego ujęcia (czas filmu k/30) bierze klatkę nagrania
najbliższą chwili t0 + (k/30)/skala. Obraz: obrót o 90° w prawo, wycinek 9:16 ze środka, skalowanie do 1080 × 1920.
`--kontakt` zapisuje mały arkusz 6 klatek (do szybkiego obejrzenia zamiast całego filmu).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

CNW = 0x08000000 if os.name == "nt" else 0


def ff(*a):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, creationflags=CNW)
    if r.returncode != 0:
        raise SystemExit("ffmpeg: " + r.stderr.decode("utf-8", "replace")[-400:])
    return r.stdout


def wymiary(plik):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", plik], capture_output=True, text=True, creationflags=CNW)
    w, h = r.stdout.strip().split(",")[:2]
    return int(w), int(h)


def czasy(pts_plik):
    d = json.load(open(pts_plik, encoding="utf-8"))
    return np.array([x["pts"] for x in sorted(d, key=lambda x: x["frame_index"])], dtype=np.float64) / 90000.0


def kolory_rogu(plik, w, h):
    """Średni kolor 6 × 6 px przy prawym dolnym rogu każdej klatki (RGB)."""
    raw = ff("-i", plik, "-vf", "crop=6:6:%d:%d" % (w - 9, h - 9), "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 36, 3).astype(np.float64)
    return a.mean(axis=1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("nagranie")
    ap.add_argument("pts")
    ap.add_argument("--czas", type=float, required=True)
    ap.add_argument("--skala", type=float, default=0.5)
    ap.add_argument("--wyjscie", required=True)
    ap.add_argument("--kontakt")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    w, h = wymiary(a.nagranie)
    t = czasy(a.pts)
    rog = kolory_rogu(a.nagranie, w, h)
    n = min(len(t), len(rog))
    t, rog = t[:n], rog[:n]
    # start = pierwsza zielona klatka PO magencie (na początku nagrania bywa jeszcze zieleń poprzedniego ujęcia)
    magenta = np.nonzero((rog[:, 0] > 170) & (rog[:, 1] < 90) & (rog[:, 2] > 170))[0]
    od = int(magenta[0]) if len(magenta) else 0
    zielone = np.nonzero((rog[:, 1] > 150) & (rog[:, 0] < 110) & (rog[:, 2] < 110))[0]
    zielone = zielone[zielone > od]
    if not len(zielone):
        raise SystemExit("brak zielonego znacznika w nagraniu (start zegara niewidoczny)")
    i0 = int(zielone[0])
    odstep = float(np.median(np.diff(t))) if n > 2 else 1 / 30.0
    t0 = t[i0] - odstep / 2
    k = int(round(a.czas * a.fps))
    cele = t0 + (np.arange(k) / a.fps) / a.skala
    if cele[-1] > t[-1] + odstep:
        print("UWAGA: nagranie za krótkie — brakuje %.2f s rzeczywistych" % (cele[-1] - t[-1]))
    wybor = np.clip(np.searchsorted(t, cele), 1, n - 1)
    wybor = np.where(np.abs(t[wybor - 1] - cele) < np.abs(t[wybor] - cele), wybor - 1, wybor)
    # pion: obrót w prawo, wycinek 9:16 ze środka, 1080 × 1920
    sz, wy = h, w                               # po obrocie
    cw = sz - 2 * 34                            # znacznik (28 px) przy krawędzi wypada poza kadrem
    ch = int(round(cw * 16 / 9))
    if ch > wy:
        ch = wy
        cw = int(round(ch * 9 / 16))
    filtr = "transpose=1,crop=%d:%d:%d:%d,scale=1080:1920:flags=lanczos" % (cw, ch, (sz - cw) // 2, (wy - ch) // 2)
    with tempfile.TemporaryDirectory() as tmp:
        ff("-i", a.nagranie, "-vf", filtr, "-q:v", "2", "-start_number", "0", os.path.join(tmp, "z%05d.jpg"))
        sek = os.path.join(tmp, "s")
        os.makedirs(sek)
        for j, i in enumerate(wybor):
            shutil.copyfile(os.path.join(tmp, "z%05d.jpg" % i), os.path.join(sek, "k%05d.jpg" % j))
        os.makedirs(os.path.dirname(os.path.abspath(a.wyjscie)), exist_ok=True)
        ff("-framerate", str(a.fps), "-i", os.path.join(sek, "k%05d.jpg"), "-c:v", "libx264", "-preset", "slow",
           "-crf", "14", "-pix_fmt", "yuv420p", a.wyjscie)
        if a.kontakt:
            idx = [int(x) for x in np.linspace(0, k - 1, 6)]
            wej = []
            for i in idx:
                wej += ["-i", os.path.join(sek, "k%05d.jpg" % i)]
            ff(*wej, "-filter_complex", "".join("[%d]scale=216:384[v%d];" % (j, j) for j in range(6))
               + "".join("[v%d]" % j for j in range(6)) + "hstack=inputs=6", a.kontakt)
    powt = len(wybor) - len(set(wybor.tolist()))
    print("ujęcie %.2f s: start w klatce %d (%.3f s nagrania), %d klatek, powtórzonych %d, kadr %dx%d -> 1080x1920 -> %s"
          % (a.czas, i0, t[i0], k, powt, cw, ch, a.wyjscie))
    return 0


if __name__ == "__main__":
    sys.exit(main())
