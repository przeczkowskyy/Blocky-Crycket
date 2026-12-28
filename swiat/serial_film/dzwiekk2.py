#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka krótkiego filmu „Two Earths”: same efekty bez melodii, bo piosenkę z trendu dodaje człowiek w aplikacji (cudzego utworu nie ma w pliku).

    python -B swiat/serial_film/dzwiekk2.py                       # -> <marketing>/muzyka/k2/sciezka.wav + wykres
    python -B swiat/serial_film/dzwiekk2.py --muzyka <plik>       # -> sciezka_muz.wav: wersja z własnym utworem (Instagram, gdy piosenki nie ma w bibliotece)
"""
import json
import os
import subprocess
import sys

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasyk2 import CZAS, T, UJECIA  # noqa: E402
from dzwiek2 import M, REPO, SR, ff, wczytaj, zapisz  # noqa: E402

E1, E2, EK, K1 = "efekty/s1e1/", "efekty/s1e2/", "efekty/k2/", "efekty/kot1/"
MUZ = sys.argv[sys.argv.index("--muzyka") + 1] if "--muzyka" in sys.argv else None


def pochodne():
    # lane mleko było nagrane bardzo cicho: poziom w górę, bez dudnienia
    ff(EK + "lej.mp3", EK + "p_lej.wav", "highpass=f=170,acompressor=threshold=0.02:ratio=4:attack=4:release=90:makeup=4,loudnorm=I=-20:TP=-3")
    # kropla: krótki ton idący w górę
    t = np.arange(int(0.32 * SR)) / SR
    x = np.sin(2 * np.pi * np.cumsum(780 + 900 * np.minimum(1, t / 0.055)) / SR) * np.exp(-t / 0.045) * np.minimum(1, t / 0.002)
    zapisz(EK + "p_kropla.wav", x, 0.6)
    # huk lotu: szum, którego pasmo rośnie i opada razem z prędkością kamery (długość = czas zoomu); odlot = ten sam w tył
    for n, ile in (("lot1", T["ladowanie"] - T["zoom"] + 0.5), ("lot3", T["przylot"] - T["lot"] + 0.5), ("lot5", T["koniec"] - T["odlot"] + 0.1)):
        m = int(ile * SR)
        u = np.linspace(0, 1, m)
        v = np.sin(np.pi * u) ** 1.6                                              # prędkość zoomu
        g = np.random.default_rng(len(n) + int(ile * 10))
        y = []
        for _ in range(2):
            s, z, a = g.normal(0, 1, m), 0.0, 0.0
            f = np.exp(np.log(90) + v * np.log(14)) / SR * 2 * np.pi              # 90 Hz … 1,3 kHz
            o = np.empty(m)
            for i in range(m):                                                    # dwa filtry dolnoprzepustowe o zmiennej częstotliwości
                z += f[i] * (s[i] - z)
                a += f[i] * (z - a)
                o[i] = a
            y.append(o / np.sqrt(f) * (0.10 + 0.90 * v))
        zapisz(EK + "p_%s.wav" % n, np.stack(y, 1), 0.7)


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    # kosmos: niski pomruk na początku i na końcu (pętla), noc ze świerszczami na podwórku
    d(E1 + "grzmot_daleki.wav", 0.0, -9, od=1.6, czas=4.3, wejscie=0.05, wyjscie=1.5)
    d(EK + "p_lot1.wav", T["zoom"] - 0.25, -10)
    d(E2 + "p_noc.wav", 3.2, -9, od=4.0, czas=7.6, wejscie=0.9, wyjscie=0.8)
    d(E2 + "p_noc.wav", 10.0, -12, od=4.0, czas=7.9, wejscie=0.8, wyjscie=0.9)
    # pusta szklanka, ostatnia kropla, ciepłe światło
    d(EK + "p_kropla.wav", T["kropla"] + 0.30, -7)
    d(E2 + "swiecenie.wav", T["blask"] - 0.35, -17, czas=3.6, wejscie=0.6, wyjscie=1.4)
    d(K1 + "p_mew2.wav", T["patrzy"] + 0.25, -13, ton=3)
    # druga Ziemia nad domem: ziemia drży, potem lot
    d(E1 + "grzmot_daleki.wav", UJECIA[2][1] - 0.2, -5, od=1.8, czas=3.0, wejscie=0.5, wyjscie=1.2)
    d(EK + "p_lot3.wav", T["lot"] - 0.25, -9)
    d(K1 + "p_mew3.wav", T["macha"] + 0.05, -13, ton=2)
    # mleko
    d(EK + "p_lej.wav", T["leje"] + 0.05, -3, od=0.25, czas=T["pelna"] - T["leje"] - 0.10, wejscie=0.10, wyjscie=0.35)
    d(K1 + "glup.wav", [UJECIA[4][1] - 0.20, UJECIA[4][1] + 0.14], -8, ton=3)
    # nos w nos
    d(EK + "boop.mp3", T["boop"], 3, wyrownaj="atak", czas=0.5, ton=2, wyjscie=0.1)
    d(K1 + "pop.wav", T["boop"], -9, ton=5)
    d(E2 + "swiecenie.wav", T["boop"] - 0.10, -20, ton=5, od=0.8, czas=1.8, wejscie=0.2, wyjscie=1.0)
    d(EK + "p_lot5.wav", T["odlot"] - 0.02, -10)
    d(E1 + "grzmot_daleki.wav", CZAS - 1.9, -10, od=2.4, czas=1.9, wejscie=1.2, wyjscie=0.04)
    if MUZ:
        d(MUZ, 0.0, -3, "muzyka", czas=CZAS, wejscie=0.02, wyjscie=0.25)
    return dict(czas=CZAS, glosnosc_lufs=-14 if MUZ else -18, ciecia=[u[1] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(os.path.join(M, "muzyka", "k2"), exist_ok=True)
    if not MUZ or not os.path.exists(os.path.join(M, EK, "p_lot5.wav")):
        pochodne()
    p, wy = os.path.join(M, "scenariusze", "k2_sciezka%s.json" % ("_muz" if MUZ else "")), "muzyka/k2/sciezka%s" % ("_muz" if MUZ else "")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", wy + ".wav", "--wykres", os.path.join(M, wy + ".png")]).returncode)
