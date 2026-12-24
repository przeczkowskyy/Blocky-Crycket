#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa odcinka 3: pochodne efekty, plan i miks (tools/marketing/sciezka.py). Media poza repozytorium, jak w dzwiek2.py.

    python -B swiat/serial_film/dzwiek3.py            # -> <marketing>/muzyka/s1e3/sciezka.wav + wykres
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy import signal

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasy3 import CZAS, KONIEC, LEKTOR, T, TEMPO, UJECIA  # noqa: E402
from dzwiek2 import M, REPO, SR, ff, poglos, wczytaj, zapisz  # noqa: E402

E1, E2, E3, G2, G3 = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "lektor/s1e2/", "lektor/s1e3/"


def pochodne():
    # Blocky powtarza głos z głębi z odcinka 2: to samo nagranie, tylko cieniutkie
    ff(G2 + "glab_e.wav", E3 + "p_son.wav", "asetrate=48000*2.05,aresample=48000,atempo=0.78,vibrato=f=8:d=0.4,highpass=f=220,volume=1dB")
    # głos Strażnika niesie się po lesie: krótki kamienny pogłos
    for n in ("s1", "s2", "s3", "s7"):
        ff(G3 + n + ".wav", E3 + "p_%s_sucho.wav" % n, "atempo=%g" % TEMPO.get(n, 1.0))
        zapisz(E3 + "p_%s.wav" % n, poglos(wczytaj(E3 + "p_%s_sucho.wav" % n), 1.5, 1500, 0.16), 0.80)
    t = np.arange(int(0.12 * SR)) / SR                                          # puknięcie palcem: maleńkie „pik”
    zapisz(E3 + "p_pik.wav", np.sin(2 * np.pi * (880 + 2600 * t) * t) * np.exp(-t * 42) * np.minimum(1, t / 0.003), 0.5)
    s = np.zeros(int(0.42 * SR))                                                # świerszcz: trzy impulsy na jedno „cyk”
    for i in range(4):
        u = np.arange(int(0.055 * SR)) / SR
        g = np.sin(np.pi * u / 0.055) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 210 * u)) * (np.sin(2 * np.pi * 4350 * u) + 0.25 * np.sin(2 * np.pi * 8700 * u))
        k = int(i * 0.082 * SR)
        s[k:k + len(g)] += g * (0.55, 0.85, 1.0, 0.8)[i]
    zapisz(E3 + "p_swierszcz.wav", poglos(s, 0.7, 6000, 0.10), 0.35)
    ff(E3 + "las.mp3", E3 + "p_las.wav", "highpass=f=70,volume=24dB,alimiter=limit=0.8")
    ff(E3 + "bek.mp3", E3 + "p_bek.wav", "asetrate=48000*1.25,aresample=48000,volume=20dB,alimiter=limit=0.8")
    ff("efekty/zap1/tupniecie.mp3", E3 + "p_krok.wav", "asetrate=48000*0.72,aresample=48000")
    rng = np.random.default_rng(3)                                              # okrzyk idzie z biegiem łapek po ściółce
    t = np.arange(int(0.09 * SR)) / SR
    b, a = signal.butter(2, 1600 / (SR / 2))
    zapisz(E3 + "p_lapka.wav", signal.lfilter(b, a, rng.normal(0, 1, len(t))) * np.exp(-t * 55), 0.5)


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    for n, t in LEKTOR.items():
        if n[0] == "s":
            d(E3 + "p_%s.wav" % n, t, {"s1": 2.5, "s2": 3, "s3": 2.5, "s7": 3}[n], "lektor", wyrownaj="atak")
        else:
            d(G3 + n + ".wav", t, {"n01b": 1, "n10b": 1, "n08b": 1, "babciab": 6, "ojcieca": 5}.get(n, 0), "lektor", wyrownaj="atak", tempo=TEMPO.get(n, 1.0))
    smutek, groza, skr, zach, boss = "muzyka/s1e1/smutek.mp3", "muzyka/s1e1/groza.mp3", "muzyka/s1e2/skradanie.mp3", "muzyka/s1e3/zachwyt.mp3", "muzyka/s1e3/boss.mp3"
    sub, serce = E1 + "sub.wav", E1 + "serce.wav"
    # 1: lot w zwolnionym tempie; świst od pierwszej klatki, potem nagłe cięcie w ciszę
    d(E3 + "wystrzal.mp3", 0.0, -3, czas=1.5, ton=-4, wyjscie=0.6, sciszaj_pod="lektor", o_db=5)
    d(E3 + "lot.mp3", 0.1, 10, od=0.1, czas=2.8, ton=-3, wejscie=0.02, wyjscie=0.15, sciszaj_pod="lektor", o_db=4)
    d(boss, 0.0, -10, "muzyka", od=11.6, czas=2.93, wejscie=0.02, wyjscie=0.02, sciszaj_pod="lektor", o_db=4)
    # 2-3: ciemność z końca odcinka 2
    d(E2 + "p_noc.wav", 2.95, -19, czas=12.4, wejscie=0.3, wyjscie=0.8, sciszaj_pod="lektor", o_db=3)
    d(groza, 2.95, -13, "muzyka", od=2.0, czas=6.0, wejscie=0.1, wyjscie=0.4, sciszaj_pod="lektor", o_db=4)
    d(E2 + "swiecenie.wav", 4.7, -19, czas=3.2, wejscie=0.4, wyjscie=1.0, sciszaj_pod="lektor", o_db=4)
    d(E3 + "p_son.wav", T["slime_son"], 1, "glosy", wyrownaj="atak")
    d(serce, 7.15, 0, czas=1.85, wejscie=0.1, wyjscie=0.2, sciszaj_pod="lektor", o_db=3)
    # 4-5: skub, skub… CHOMP CHOMP; gwoździe wypadają trzy, a potem czwarty
    d(skr, 9.0, -9, "muzyka", od=17.1, czas=5.4, wejscie=0.03, wyjscie=0.05, sciszaj_pod="lektor", o_db=4)
    d(E3 + "chrup.mp3", list(T["skub"]), -13, od=0.50, czas=0.11, ton=9, wyjscie=0.05)
    d(E3 + "chrup.mp3", T["chrup"][0], 3, od=0.50, czas=0.62, wyjscie=0.10)
    d(E3 + "chrup.mp3", T["chrup"][1], 5, od=2.85, czas=0.95, ton=-2, wyjscie=0.15)
    d(sub, list(T["chrup"]), -13, wyrownaj="szczyt", przed=0.03, czas=0.5, wyjscie=0.3)
    for i, q in enumerate(T["gwozdzie"]):
        d(E2 + "gwozdz.mp3", q, -4, od=1.10, czas=0.55, wyjscie=0.3, ton=(2, 1, 0, 4)[i])
    d(E3 + "p_bek.wav", T["bek"], 0, od=0.15, czas=0.4, wyjscie=0.15)
    # 6-7: korek i zachwyt, muzyka otwiera się równo z wyskoczeniem głowy
    d(E3 + "korek.mp3", T["korek"], 1, wyrownaj="szczyt", przed=1.2, czas=1.5, wyjscie=0.2)
    d(zach, T["korek"] + 0.08, -4, "muzyka", od=0.45, czas=5.9, wejscie=0.05, wyjscie=1.2, sciszaj_pod="lektor", o_db=4)
    d(E3 + "p_las.wav", 21.8, -10, czas=13.2, wejscie=0.4, wyjscie=1.0, sciszaj_pod="lektor", o_db=3)
    d(E3 + "p_las.wav", 34.0, -11, od=1.0, czas=12.9, wejscie=1.0, wyjscie=0.05, sciszaj_pod="lektor", o_db=3)
    # 8-9: siedem świeczek; sama pozytywka, urwana w pół nuty
    d(E1 + "pozytywka.wav", T["pozytywka"], -9, "muzyka", czas=T["urwana"] - T["pozytywka"], wejscie=0.3, wyjscie=0.01, sciszaj_pod="lektor", o_db=3)
    d(smutek, 31.7, -15, "muzyka", czas=T["urwana"] - 31.7, wejscie=1.0, wyjscie=0.01, sciszaj_pod="lektor", o_db=3)
    # 10-11: korzeń, pomruk, oczy
    d(E3 + "korzen.mp3", T["korzen"], -5, od=0.1, czas=2.6, wejscie=0.05, wyjscie=0.8)
    d(boss, 38.6, -4, "muzyka", czas=6.7, wejscie=0.01, wyjscie=0.05, sciszaj_pod="lektor", o_db=6)
    d(E3 + "pomruk.mp3", T["oczy"] - 0.5, 8, od=0.4, czas=3.0, wejscie=0.1, wyjscie=0.8)
    d(sub, T["oczy"], -3, wyrownaj="szczyt", przed=0.05)
    # 12-13: kamień na kiju i bohaterska szarża, muzyka ginie na „bonk”
    d(serce, 43.0, -2, czas=2.3, wejscie=0.1, wyjscie=0.2, sciszaj_pod="lektor", o_db=3)
    d(boss, 45.3, -4, "muzyka", od=12.55, czas=T["bonk"] - 45.3, wejscie=0.01, wyjscie=0.01)
    d(G3 + "krzyka.wav", T["krzyk"], 3, "glosy", wyrownaj="atak")
    d(E3 + "p_lapka.wav", [45.45 + 0.16 * i for i in range(9)], -9)
    d(E3 + "bonk.mp3", T["bonk"], 1, wyrownaj="szczyt", przed=0.05, czas=0.6, wyjscie=0.3)
    # 14: nic
    d(E3 + "p_swierszcz.wav", list(T["swierszcz"]), -3)
    d(G3 + "malya.wav", T["slime_bonk"], -1, "glosy", wyrownaj="atak")
    # 15-16: pik, sekunda ciszy w głowie widza i BUM; miękkie lądowanie
    d(E3 + "korzen.mp3", 50.4, -17, od=0.6, czas=0.8, wejscie=0.2, wyjscie=0.3)
    d(E3 + "p_pik.wav", T["pik"], -5)
    d(E3 + "wystrzal.mp3", T["wystrzal"], 3, czas=1.5, wyjscie=0.3)
    d(sub, T["wystrzal"], -1, wyrownaj="szczyt", przed=0.03)
    d(E3 + "pranie.mp3", T["pranie"], 7, czas=0.7, wyjscie=0.3, wyrownaj="atak")
    d(E3 + "plask.mp3", T["plask"], 5, wyrownaj="szczyt", przed=0.05)
    d(E3 + "pranie.mp3", T["klamerka"], -4, od=2.72, czas=1.0, wyjscie=0.4)
    d("efekty/zap2/gra_galareta.wav", T["plask"] + 0.15, -9)
    d(E2 + "p_noc.wav", 52.7, -19, czas=11.6, wejscie=0.3, wyjscie=1.0, sciszaj_pod="lektor", o_db=3)
    # 17-18: oko w dziurze; po „hiding you” zostaje sama muzyka
    d(sub, 55.25, -5, wyrownaj="szczyt", przed=0.05)
    d(E3 + "pomruk.mp3", 55.2, -2, od=0.9, czas=3.8, wejscie=0.3, wyjscie=1.0, sciszaj_pod="lektor", o_db=6)
    d(E2 + "swiecenie.wav", 59.75, -21, czas=2.0, wejscie=0.1, wyjscie=0.8, sciszaj_pod="lektor", o_db=3)
    d(smutek, 63.2, -10, "muzyka", czas=8.0, wejscie=0.8, wyjscie=0.35, sciszaj_pod="lektor", o_db=4)
    # 19: światła gasną jak kroki
    for i, q in enumerate(T["gasnie"]):
        d(E3 + "gasna.mp3", q, (-9, -6, -3, -2, 2)[i], od=(0.05, 1.55, 1.55, 3.0, 3.0)[i], czas=0.9, wyrownaj="szczyt", przed=0.12, wyjscie=0.5, ton=(0, -1, -2, -3, -5)[i],
          sciszaj_pod="lektor", o_db=3)
    d(groza, 71.4, -10, "muzyka", od=14.0, czas=T["gasnie"][-1] - 71.4, wejscie=0.6, wyjscie=0.03, sciszaj_pod="lektor", o_db=5)
    # 20: kapcie, druty jak miecze, bohaterskie uderzenie
    d(E3 + "p_oddech.wav" if os.path.exists(os.path.join(M, E3 + "p_oddech.wav")) else E1 + "p_oddech.wav", 76.25, -8, czas=1.1, wejscie=0.15, wyjscie=0.3)
    d(E2 + "p_lapka.wav", T["kapcie"], 0, wyrownaj="atak")
    d(E3 + "szing.mp3", T["szing"], 9, wyrownaj="szczyt", przed=0.35, czas=2.8, wyjscie=1.2, sciszaj_pod="lektor", o_db=3)
    d(boss, T["szing"], -2, "muzyka", od=13.95, czas=KONIEC - T["szing"], wejscie=0.01, wyjscie=0.5, sciszaj_pod="lektor", o_db=5)
    d(sub, T["szing"], -4, wyrownaj="szczyt", przed=0.05)
    d(sub, KONIEC + 0.05, -3, wyrownaj="szczyt", przed=0.05, czas=1.4, wyjscie=0.9)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pochodne()
    p = os.path.join(M, "scenariusze", "s1e3_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie",
                             "muzyka/s1e3/sciezka.wav", "--stemy", "--wykres", os.path.join(M, "muzyka", "s1e3", "sciezka.png")]).returncode)
