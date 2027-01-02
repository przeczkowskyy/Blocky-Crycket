# -*- coding: utf-8 -*-
"""Lektor filmu 2: cięcie nagrania ElevenLabs na kwestie i przyspieszenie jak w trendzie „In this town”.

    python -B swiat/film_patryk/lektor2.py <opowiesc.mp3> <okrzyki.mp3> <folder wav> [--barwa 1.32] [--tempo 1.16]

--barwa przyspiesza nagranie razem z wysokością (głos robi się młodszy), --tempo przyspiesza jeszcze samą mowę. Razem ok. 1,5 raza, czyli 7 sylab na sekundę.
Nagrania z 2.01.2027: Higgsfield, elevenlabs_v4_turbo, głos „Mark”. Opowieść: stability 0.6, dwie długie wypowiedzi (brzmi płynniej niż osobne zdania).
Okrzyki kotów i „Kapustka!”: starsze nagranie, stability 0.75, każdy jako osobna wypowiedź. Darmowy zamiennik bez internetu: glos_lokalny.py.
"""
import os
import subprocess
import sys

import numpy as np

SR = 44100
# kwestia: (od, do) w sekundach nagrania
CIECIA = {"a1": (0.10, 3.29), "a2": (3.72, 5.99), "a3": (6.46, 10.07), "a4": (10.56, 15.15), "a5": (15.44, 17.90), "a6": (18.37, 20.53), "a7": (20.77, 23.40), "a8": (23.40, 24.87),
          "a9": (25.30, 27.62), "a10": (27.99, 31.09), "a14": (31.37, 33.59), "a15": (33.59, 35.17), "a16": (35.55, 37.02), "a11": (37.11, 38.73), "a12": (39.12, 42.11), "a13": (42.50, 46.36)}
OKRZYKI = {"k1": (4.46, 5.85), "d1": (15.85, 16.79), "d2": (20.19, 20.92), "k3": (24.75, 26.24), "k2": (32.97, 34.36)}


def opcja(n, d):
    return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


def main():
    opow, okrz, wy = sys.argv[1:4]
    q, tempo = opcja("--barwa", 1.32), opcja("--tempo", 1.16)
    os.makedirs(wy, exist_ok=True)
    for we, k, (a, b) in [(opow, *x) for x in CIECIA.items()] + [(okrz, *x) for x in OKRZYKI.items()]:
        t = 1.0 if k == "k2" else tempo                                        # okrzyk ma wybrzmieć
        f = ("aresample=%d,asetrate=%d,aresample=%d,atempo=%.3f,highpass=f=90,equalizer=f=3500:t=q:w=1:g=3,treble=g=3:f=6000,acompressor=threshold=-20dB:ratio=4:attack=3:release=50:makeup=4dB"
             % (SR, int(SR * q), SR, t))
        c = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % max(0, a - .03), "-t", "%.3f" % (b - a + (.03 if k in ("a7", "a14") else .09)), "-i", we, "-af", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                         stdout=subprocess.PIPE, check=True).stdout, np.float32).copy()
        n = min(300, len(c) // 4)
        c[:n] *= np.linspace(0, 1, n)
        c[-n:] *= np.linspace(1, 0, n)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(wy, k + ".wav")], input=c.tobytes(), check=True)
        print(k, round(len(c) / SR, 2), end=" s | ")
    print()


if __name__ == "__main__":
    main()
