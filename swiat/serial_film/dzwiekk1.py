#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa krótkiego filmu „NOT Mittens”: okrzyki Blocky'ego z jednego nagrania, głos z dziury jak w odcinku 2, miks.

    python -B swiat/serial_film/dzwiekk1.py           # -> <marketing>/muzyka/k1/sciezka.wav + wykres
"""
import json
import os
import subprocess
import sys

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasyk1 import CZAS, LEKTOR, T, UJECIA  # noqa: E402
from dzwiek2 import M, REPO, SR, ff, poglos, wczytaj, zapisz  # noqa: E402

E1, E2, E3, G, EK = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "lektor/k1/", "efekty/k1/"
GLOS = {"n1a": 0, "m1": -0.5, "n2a": 4, "m2": -0.5, "n3a": 2.5, "m3": 1, "g1": 3.5, "n4b": 2.5}


def brzegi(x, a=0.006, b=0.05):
    m, n = int(a * SR), int(b * SR)
    x = x.copy()
    x[:m] *= np.linspace(0, 1, m)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def pochodne():
    # Blocky: dwa okrzyki z jednego nagrania; trzeci to drugi okrzyk wolniej i z tonem uciekającym w górę (pytanie)
    ff(G + "malyb_surowy.mp3", G + "maly_oba.wav", "aresample=44100,asetrate=44100*1.18,aresample=48000,atempo=0.90,highpass=f=180,equalizer=f=3500:t=q:w=1.2:g=4,loudnorm=I=-16:TP=-1.5")
    x = wczytaj(G + "maly_oba.wav")
    a, b = brzegi(x[int(0.05 * SR):int(1.00 * SR)]), brzegi(x[int(1.02 * SR):int(1.92 * SR)])
    zapisz(G + "m1.wav", a, 0.7)
    zapisz(G + "m2.wav", b, 0.75)
    u = np.arange(int(1.3 * SR)) / SR
    poz = np.cumsum(np.interp(u, (0, 0.38, 0.78, 1.3), (0.90, 0.92, 1.30, 1.34)))
    y = np.interp(poz[poz < len(b) - 1], np.arange(len(b)), b)
    zapisz(G + "m3.wav", brzegi(y), 0.55)
    # głos z głębi: ta sama obróbka co „A son?” (dzwiek2.py)
    ff(G + "g1.wav", EK + "p_a.wav", "asetrate=48000*0.80,aresample=48000,atempo=0.92")
    ff(G + "g1.wav", EK + "p_b.wav", "asetrate=48000*0.56,aresample=48000,atempo=1.314,lowpass=f=900")
    a, b = wczytaj(EK + "p_a.wav"), wczytaj(EK + "p_b.wav")
    n = max(len(a), len(b))
    zapisz(EK + "p_glab.wav", poglos(np.pad(a, (0, n - len(a))) + 0.55 * np.pad(b, (0, n - len(b))), 3.2, 1300, 0.30), 0.85)


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    pod = dict(sciszaj_pod="lektor")
    for n, t in LEKTOR.items():
        if n == "g1":
            d(EK + "p_glab.wav", t, GLOS[n], "lektor", wyrownaj="atak", czas=4.2, wyjscie=1.6)
        else:
            d(G + n + ".wav", t, GLOS[n], "lektor", wyrownaj="atak")
    # noc i skradanie; świerszcz odpowiada na „My name is NOT Mittens”
    d(E2 + "p_noc.wav", 0.0, -18, czas=T["cisza"], wejscie=0.02, wyjscie=0.03, o_db=2, **pod)
    d("muzyka/s1e2/skradanie.mp3", 0.0, 0, "muzyka", od=18.60, czas=T["cisza"], wejscie=0.004, wyjscie=0.02, o_db=3.5, **pod)
    d(E3 + "p_swierszcz.wav", T["swierszcz"], 0)
    for i, q in enumerate(T["hop"]):
        d("efekty/zap2/gra_galareta.wav", q, (-5, -5)[i], ton=(3, 5)[i], wyjscie=0.1)
    d("efekty/zap2/gra_galareta.wav", T["przechyl"], -9, ton=8, wyjscie=0.1)
    # głos z dziury: wszystko milknie, zostaje chłodny powiew i niskie uderzenie
    d(E2 + "p_podmuch.wav", T["cisza"] + 0.05, -11, czas=2.6, wejscie=0.25, wyjscie=0.9)
    d(E1 + "sub.wav", T["glab"], -3, wyrownaj="szczyt", przed=0.05, czas=1.8, wyjscie=1.2)
    d(E1 + "serce.wav", T["serce"], -1, czas=CZAS - T["serce"] - 0.05, wejscie=0.05, wyjscie=0.1, o_db=3, **pod)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pochodne()
    p = os.path.join(M, "scenariusze", "k1_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", "muzyka/k1/sciezka.wav",
                             "--stemy", "--wykres", os.path.join(M, "muzyka", "k1", "sciezka.png")]).returncode)
