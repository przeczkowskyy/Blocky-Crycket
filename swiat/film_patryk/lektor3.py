# -*- coding: utf-8 -*-
"""Lektor odcinka 2 „Nigdy powyżej +9”: ten sam głos i to samo przyspieszenie co w filmie 2 (lektor2.py), inne cięcia.

    python -B swiat/film_patryk/lektor3.py <opowiesc.mp3> <okrzyki.mp3 z filmu 2> <folder wav> [--barwa 1.32] [--tempo 1.16]

Nagranie z 2.01.2027: Higgsfield, elevenlabs_v4_turbo, głos „Mark”, stability 0.6, dwie długie wypowiedzi. Ostatnia kwestia bierze
„W tym miasteczku” z pierwszego zdania, więc koniec brzmi jak początek i film się zapętla. Okrzyk k1 to zapas na wypadek
wyciszenia oryginalnego dźwięku.
"""
import os
import subprocess
import sys

import numpy as np

from lektor2 import SR, opcja

CIECIA = {"a1": [(.15, 5.02)], "a2": [(5.55, 6.96)], "b1": [(7.30, 8.08)], "b2": [(8.26, 9.11)], "b3": [(9.30, 10.32)], "a4": [(10.74, 12.28)], "a5": [(12.75, 14.14)],
          "a6": [(14.48, 16.06)], "a7": [(16.47, 17.29)], "a8": [(17.67, 18.75)], "a9": [(19.17, 21.73)], "a10": [(.15, 1.15), (23.84, 26.06)], "k1": [(32.97, 34.36)]}


def main():
    opow, okrz, wy = sys.argv[1:4]
    q, tempo = opcja("--barwa", 1.32), opcja("--tempo", 1.16)
    os.makedirs(wy, exist_ok=True)
    for k, czesci in CIECIA.items():
        C = []
        for i, (a, b) in enumerate(czesci):
            f = ("aresample=%d,asetrate=%d,aresample=%d,atempo=%.3f,highpass=f=90,equalizer=f=3500:t=q:w=1:g=3,treble=g=3:f=6000,acompressor=threshold=-20dB:ratio=4:attack=3:release=50:makeup=4dB"
                 % (SR, int(SR * q), SR, 1.0 if k == "k1" else tempo))
            c = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % max(0, a - .03), "-t", "%.3f" % (b - a + .07), "-i", okrz if k == "k1" else opow, "-af", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                             stdout=subprocess.PIPE, check=True).stdout, np.float32).copy()
            n = min(300, len(c) // 4)
            c[:n] *= np.linspace(0, 1, n)
            c[-n:] *= np.linspace(1, 0, n)
            C.append(c)
        c = np.concatenate(C)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(wy, k + ".wav")], input=c.tobytes(), check=True)
        print(k, round(len(c) / SR, 2), end=" s | ")
    print()


if __name__ == "__main__":
    main()
