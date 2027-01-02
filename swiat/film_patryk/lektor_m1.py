# -*- coding: utf-8 -*-
"""Głosy odcinka 1 serii „Marek ginie codziennie”: lektor jak w poprzednich filmach, głos Marka i okrzyk tłumu.

    python -B swiat/film_patryk/lektor_m1.py <opowiesc.mp3> <okrzyki.mp3> <folder wav>

Nagrania z 2.01.2027: Higgsfield, elevenlabs_v4_turbo, głos „Mark”, stability 0.6. Marek to ten sam głos z mniejszą zmianą barwy,
tłum to jeden okrzyk nałożony na siebie w pięciu wysokościach.
"""
import os
import subprocess
import sys

import numpy as np

SR = 48000
OPOW = {"a1": (.14, 2.84), "a2": (3.23, 4.47), "a3": (4.88, 6.09), "a4": (6.37, 7.43), "a5": (7.71, 8.73), "a6": (9.18, 11.36), "a7": (11.62, 12.61), "a8": (13.11, 13.57),
        "a9": (14.11, 15.57), "a10": (16.03, 17.67), "a11": (18.05, 19.62), "a12": (20.01, 22.27)}
OKRZ = {"m1": (.08, .69), "m2": (1.06, 2.03), "m3": (4.47, 5.09)}
TLUM = ((1.0, 0.0, 1.0), (1.18, .03, .8), (.84, .05, .9), (1.36, .07, .6), (1.55, .02, .45))   # wysokość, spóźnienie, głośność
K1 = (2.38, 4.05)


def wytnij(plik, a, b, barwa, tempo):
    f = ("aresample=%d,asetrate=%d,aresample=%d,atempo=%.3f,highpass=f=90,equalizer=f=3500:t=q:w=1:g=3,treble=g=3:f=6000,acompressor=threshold=-20dB:ratio=4:attack=3:release=50:makeup=4dB"
         % (SR, int(SR * barwa), SR, tempo))
    c = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % max(0, a - .03), "-t", "%.3f" % (b - a + .07), "-i", plik, "-af", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     stdout=subprocess.PIPE, check=True).stdout, np.float32).copy()
    n = min(300, len(c) // 4)
    c[:n] *= np.linspace(0, 1, n)
    c[-n:] *= np.linspace(1, 0, n)
    return c


def main():
    opow, okrz, wy = sys.argv[1:4]
    os.makedirs(wy, exist_ok=True)
    G = {k: wytnij(opow, a, b, 1.32, 1.16) for k, (a, b) in OPOW.items()}
    G.update({k: wytnij(okrz, a, b, 1.12, 1.1) for k, (a, b) in OKRZ.items()})
    G["k1"] = np.zeros(int(1.75 * SR), np.float32)
    for q, sp, g in TLUM:
        x = wytnij(okrz, *K1, q, max(.5, 1.12 / q)) * g                         # każda wysokość trwa tyle samo
        i = int(sp * SR)
        x = x[:len(G["k1"]) - i]
        G["k1"][i:i + len(x)] += x
    for k, c in G.items():
        c = c / max(1.0, np.abs(c).max() * 1.05)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(wy, k + ".wav")], input=c.astype(np.float32).tobytes(), check=True)
        print(k, round(len(c) / SR, 2), end=" s | ")
    print()


if __name__ == "__main__":
    main()
