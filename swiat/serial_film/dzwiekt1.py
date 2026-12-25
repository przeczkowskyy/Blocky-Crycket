#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa trailera na premierę „One Hit”: tempo głosu, kamienny pogłos Strażnika, plan i miks (tools/marketing/sciezka.py).

    python -B swiat/serial_film/dzwiekt1.py           # -> <marketing>/muzyka/t1/sciezka.wav + wykres
"""
import json
import os
import subprocess
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasyt1 import CZAS, LEKTOR, T, TEMPO, UJECIA  # noqa: E402
from dzwiek2 import M, REPO, ff, poglos, wczytaj, zapisz  # noqa: E402

E1, E2, E3, ET, G, MU = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "efekty/t1/", "lektor/t1/", "muzyka/t1/"
Z1, Z2 = "efekty/zap1/", "efekty/zap2/"
GLOS = {"n01a": 1, "n02a": 2, "n03a": 5, "n03b": 6, "n03c": 4, "c01b": 3, "n04a": 5, "n05a": 5.5, "s1": 1.5}


def pochodne():
    ff(G + "s1.wav", ET + "p_s1_sucho.wav", "atempo=%g" % TEMPO["s1"])              # Strażnik: ten sam krótki kamienny pogłos co w odcinku 3
    zapisz(ET + "p_s1.wav", poglos(wczytaj(ET + "p_s1_sucho.wav"), 1.5, 1500, 0.16), 0.80)


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    pod = dict(sciszaj_pod="lektor")
    for n, t in LEKTOR.items():
        if n == "s1":
            d(ET + "p_s1.wav", t, GLOS[n], "lektor", wyrownaj="atak")
        else:
            d(G + n + ".wav", t, GLOS[n], "lektor", wyrownaj="atak", tempo=TEMPO.get(n, 1.0))
    sub = E1 + "sub.wav"
    # 1: cisza polany, maleńkie „pik” i BUM jak z armaty; kot leci w kamerę
    d(E3 + "p_las.wav", 0.0, -17, czas=T["pik"], wejscie=0.05, wyjscie=0.04, o_db=2, **pod)
    d(E3 + "korzen.mp3", 0.35, -13, od=0.6, czas=1.1, wejscie=0.2, wyjscie=0.2, o_db=3, **pod)
    d(E3 + "p_pik.wav", T["pik"], -2)
    d(E3 + "wystrzal.mp3", T["wystrzal"], 4, czas=1.5, wyjscie=0.4)
    d(sub, T["wystrzal"], 0, wyrownaj="szczyt", przed=0.03)
    d(E3 + "lot.mp3", 2.62, -3, wyrownaj="szczyt", przed=0.6, czas=1.0, wyjscie=0.25)
    # 2: pranie babci, spinacz do bielizny, noc
    d(E3 + "pranie.mp3", T["plask"], 6, czas=0.7, wyjscie=0.3, wyrownaj="atak")
    d(E3 + "plask.mp3", T["plask"], 4, wyrownaj="szczyt", przed=0.05)
    d(Z2 + "gra_galareta.wav", T["plask"] + 0.14, -9)
    d(E3 + "pranie.mp3", T["klamerka"], -6, od=2.72, czas=0.7, wyjscie=0.3)
    d(E2 + "p_noc.wav", 3.0, -19, czas=2.4, wejscie=0.1, wyjscie=0.05, o_db=3, **pod)
    d(E3 + "szing.mp3", 5.42, -9, wyrownaj="szczyt", przed=0.30, czas=0.7, wyjscie=0.3)                     # oczy zwężają się, w tle rusza kuźnia
    # 3: cztery uderzenia młota na uderzeniach muzyki, za każdym razem odrobinę wyżej
    d(MU + "praca.mp3", 5.5, -3, "muzyka", od=0.03, czas=T["peka"] - 5.5, wejscie=0.002, wyjscie=0.02, o_db=4, **pod)
    for i, q in enumerate(T["mlot"]):
        d(ET + "kucie.mp3", q, (-3, -2.5, -2, -0.5)[i], wyrownaj="szczyt", przed=0.03, czas=0.75, wyjscie=0.35, ton=(0, 0, 1, 2)[i])
        d(sub, q, -11, wyrownaj="szczyt", przed=0.02, czas=0.5, wyjscie=0.3)
    # 4: tykanie losowania zwalnia, potem złoty akord
    for i, q in enumerate(T["tyk"]):
        d(E3 + "p_pik.wav", q, -8 + 0.6 * i, ton=-7 + i)
    d(Z1 + "rozblysk.mp3", T["legenda"], 6, wyrownaj="szczyt", przed=0.10, czas=1.9, wyjscie=0.7)
    d(Z2 + "gra_awans.wav", T["legenda"], -1, wyrownaj="atak", ton=5)
    d(E3 + "szing.mp3", T["legenda"] + 0.42, 2, wyrownaj="szczyt", przed=0.12, czas=1.2, wyjscie=0.6)
    # 5: jajko drży na uderzeniach, pęka, muzyka milknie; wielki ryk i malutkie „mew”
    for i, q in enumerate(T["drzy"]):
        d(Z1 + "jajko.mp3", q, (-4, 0)[i], wyrownaj="szczyt", przed=0.03, czas=0.30, wyjscie=0.1, ton=(0, 2)[i])
    d(Z1 + "jajko.mp3", T["peka"], 5, od=0.60, wyrownaj="szczyt", przed=0.02, czas=0.6, wyjscie=0.3)
    d(os.path.join(REPO, "assets", "audio", "dzwieki", "sfx_ryk_kolos.wav"), T["ryk"], 1, czas=0.56, wyjscie=0.05)
    d(Z1 + "mew3.mp3", T["mew"], 13, wyrownaj="szczyt", przed=0.12, czas=0.36, wyjscie=0.1)
    # 6-9: wejście mocy; przy każdej zmianie zbroi błysk i dźwięk awansu z gry, za każdym razem wyżej
    d(MU + "moc.mp3", T["zmiana"][0], -1, "muzyka", od=0.02, czas=T["lapie"] - T["zmiana"][0], wejscie=0.002, wyjscie=0.012, o_db=7, **pod)
    d(sub, T["zmiana"][0], -2, wyrownaj="szczyt", przed=0.03)
    for i, q in enumerate(T["zmiana"]):
        d(ET + "przemiana.mp3", q, 0, wyrownaj="szczyt", przed=0.35, czas=1.2, wyjscie=0.5, o_db=6, **pod)
        d(Z2 + "gra_awans.wav", q, -5, wyrownaj="atak", ton=(0, 2, 4, 7)[i], o_db=6, **pod)
    for i, q in enumerate(T["odbija"]):
        d(E3 + "bonk.mp3" if i == 0 else Z1 + "gra_cios.wav", q, (2, 1, 1)[i], wyrownaj="szczyt", przed=0.05, czas=0.6, wyjscie=0.3)
        d(Z2 + "gra_galareta.wav", q + 0.04, -7, ton=(0, -3, -1)[i])
    d(E1 + "grzmot_bliski.wav", T["zmiana"][3], 2, wyrownaj="szczyt", przed=0.05, czas=2.4, wyjscie=1.0)
    d(Z1 + "tupniecie.mp3", T["staje"], 1, wyrownaj="szczyt", przed=0.05)
    d(sub, T["staje"], -4, wyrownaj="szczyt", przed=0.03)
    # 10: palec zjeżdża tak samo jak w ujęciu 1; łapa go zatrzymuje, muzyka urywa się, cyka świerszcz
    d(E3 + "korzen.mp3", 19.7, -8, od=0.6, czas=1.3, wejscie=0.2, wyjscie=0.1)
    d(ET + "lapie.mp3", T["lapie"], 5, wyrownaj="szczyt", przed=0.05, czas=1.6, wyjscie=0.9)
    d(sub, T["lapie"], -3, wyrownaj="szczyt", przed=0.03)
    d(E3 + "p_swierszcz.wav", T["swierszcz"], -3)
    # 11: zamach w zwolnieniu, cios jak ten z ujęcia 1, tylko w drugą stronę; Strażnik pada jak drzewo
    d(ET + "zamach.mp3", T["zamach"], 8, wejscie=0.05, czas=1.0, wyjscie=0.2, wyrownaj="atak")
    d(E1 + "narastanie.wav", T["cios"] - 0.02, -9, wyrownaj="szczyt", przed=0.95, czas=1.0, wejscie=0.2, wyjscie=0.03)
    d(E3 + "wystrzal.mp3", T["cios"], 5, czas=1.5, wyjscie=0.4)
    d(Z1 + "gra_cios_krytyczny.wav", T["cios"], 3, wyrownaj="szczyt", przed=0.04)
    d(sub, T["cios"], 1, wyrownaj="szczyt", przed=0.03)
    d(ET + "pada.mp3", T["huk"], 6, wyrownaj="szczyt", przed=1.02, wejscie=0.1, czas=1.7, wyjscie=0.5)
    d(sub, T["huk"], 2, wyrownaj="szczyt", przed=0.03)
    # 12-13: kłódka, wrota, światło; wielki akord dokładnie z logo
    d(ET + "klodka.mp3", T["klodka"], 1, wyrownaj="szczyt", przed=0.05, czas=0.9, wyjscie=0.4)
    d(Z2 + "wrota_dlugie.mp3", T["wrota"][0], 13, czas=2.0, wejscie=0.05, wyjscie=0.4, o_db=5, **pod)
    d(MU + "final.mp3", 25.0, 0, "muzyka", od=3.5, czas=8.2, wejscie=0.15, wyjscie=1.2, o_db=5, **pod)
    d(Z1 + "uderzenie_logo.mp3", T["logo"], 0, wyrownaj="szczyt", przed=0.05, o_db=7, **pod)
    d(sub, T["logo"], 0, wyrownaj="szczyt", przed=0.03)
    for i, k in enumerate(("out", "free", "szukaj")):
        d(Z1 + "tupniecie.mp3", T[k], (-3, -6, -8)[i], wyrownaj="szczyt", przed=0.04, czas=0.5, wyjscie=0.2, ton=(0, 2, 4)[i])
    d(E3 + "p_swierszcz.wav", (T["oko"] - 0.35), -8)
    d(Z1 + "mew3.mp3", T["mew2"], 13, wyrownaj="szczyt", przed=0.12, czas=0.36, wyjscie=0.1)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], siatka=dict(od=11.5, do=21.0, krok=0.5, grupa="muzyka"), sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pochodne()
    p = os.path.join(M, "scenariusze", "t1_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", "muzyka/t1/sciezka.wav",
                             "--stemy", "--wykres", os.path.join(M, "muzyka", "t1", "sciezka.png")]).returncode)
