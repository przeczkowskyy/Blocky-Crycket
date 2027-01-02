# -*- coding: utf-8 -*-
"""Lektor filmu 2 z jednego nagrania ElevenLabs: cięcie na kwestie i przyspieszenie jak w trendzie „In this town”.

    python -B swiat/film_patryk/lektor2.py <nagranie.mp3> <folder wav> [--barwa 1.3] [--tempo 1.08]

--barwa przyspiesza nagranie razem z wysokością (głos robi się młodszy), --tempo przyspiesza jeszcze samą mowę. Razem ok. 1,4 raza.
Nagranie z 2.01.2027: Higgsfield, elevenlabs_v4_turbo, głos „Mark”, stability 0.75, każda kwestia jako osobna wypowiedź, okrzyk na końcu.
Darmowy zamiennik bez internetu: glos_lokalny.py.
"""
import os
import subprocess
import sys

import numpy as np

SR = 44100
# kwestia: (od, do) w sekundach nagrania
CIECIA = {"a1": (0.10, 2.86), "a2": (3.15, 4.06), "k1": (4.46, 5.85), "a3": (6.10, 8.45), "a4": (8.68, 12.25), "a5": (12.48, 13.81), "a6": (14.14, 15.57),
          "d1": (15.85, 16.79), "a7": (17.08, 18.84), "a8": (19.11, 19.89), "d2": (20.19, 20.92), "a9": (21.16, 21.98), "a10": (22.45, 24.48), "k3": (24.75, 26.24),
          "a11": (26.62, 27.60), "a12": (27.91, 30.52), "a13": (30.77, 32.74), "k2": (32.97, 34.36)}


def opcja(n, d):
    return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


def main():
    we, wy = sys.argv[1:3]
    q, tempo = opcja("--barwa", 1.3), opcja("--tempo", 1.08)
    os.makedirs(wy, exist_ok=True)
    for k, (a, b) in CIECIA.items():
        t = 1.0 if k == "k2" else tempo                                        # okrzyk ma wybrzmieć
        f = ("aresample=%d,asetrate=%d,aresample=%d,atempo=%.3f,highpass=f=80,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=4:release=60:makeup=4dB"
             % (SR, int(SR * q), SR, t))
        c = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % max(0, a - .03), "-t", "%.3f" % (b - a + .09), "-i", we, "-af", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                         stdout=subprocess.PIPE, check=True).stdout, np.float32).copy()
        n = min(300, len(c) // 4)
        c[:n] *= np.linspace(0, 1, n)
        c[-n:] *= np.linspace(1, 0, n)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(wy, k + ".wav")], input=c.tobytes(), check=True)
        print(k, round(len(c) / SR, 2), end=" s | ")
    print()


if __name__ == "__main__":
    main()
