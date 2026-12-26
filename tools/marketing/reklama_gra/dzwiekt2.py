#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka reklamy z nagrań gry: ten sam lektor i muzyka co w „One Hit”, efekty dopasowane do prawdziwych scen.

    python -B dzwiekt2.py            # -> <marketing>/muzyka/t2/sciezka.wav + wykres

Wersja 2 (26.12.2026, Karol: „słyszałem jakieś ryczenia”): bez ryków, pomruków i dalekich grzmotów; potwory mówią tylko kwestią Strażnika.
"""
import json
import os
import subprocess
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("BC_REPO") or os.path.abspath(os.path.join(TU, "..", "..", ".."))
for _s in (os.path.join(REPO, "swiat", "serial_film"), TU):
    sys.path.insert(0, _s)
from czasyt2 import CIECIA, CZAS, LEKTOR, T, TEMPO  # noqa: E402
from dzwiek2 import M  # noqa: E402

E1, E2, E3, ET, G, MU = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "efekty/t1/", "lektor/t1/", "muzyka/t1/"
Z1, Z2 = "efekty/zap1/", "efekty/zap2/"
GRA = os.path.join(REPO, "assets", "audio", "dzwieki") + os.sep
GLOS = {"n01c2": 1, "n02a": 2, "n03a": 5, "n03b": 6, "n03c": 4, "c01b": 3, "n04a": 5, "n05a": 5.5, "s1": 1.5, "n06a": 6.0}


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    pod = dict(sciszaj_pod="lektor")
    sub = E1 + "sub.wav"
    for n, t in LEKTOR.items():
        d(ET + "p_s1.wav" if n == "s1" else G + n + ".wav", t, GLOS[n], "lektor", wyrownaj="atak", **({} if n == "s1" else {"tempo": TEMPO.get(n, 1.0)}))
    # 1: cisza polany, Strażnik zamachuje się, cios, przegrana
    d(E3 + "p_las.wav", 0.0, -17, czas=T["uderza"], wejscie=0.05, wyjscie=0.04, o_db=2, **pod)
    d(ET + "zamach.mp3", T["uderza"] - 0.75, 1, wejscie=0.05, czas=0.8, wyjscie=0.1, wyrownaj="atak", o_db=3, **pod)
    d(Z1 + "gra_cios_krytyczny.wav", T["uderza"], 5, wyrownaj="szczyt", przed=0.04)
    d(E3 + "wystrzal.mp3", T["uderza"], 1, czas=1.3, wyjscie=0.4)
    d(E2 + "deska_pad.mp3", T["uderza"] + 0.12, -4, wyrownaj="szczyt", przed=0.05, czas=0.9, wyjscie=0.4)
    d(sub, T["uderza"], 1, wyrownaj="szczyt", przed=0.03)
    d(GRA + "sfx_porazka.wav", T["porazka"] - 0.1, -3, wyrownaj="atak", czas=0.95, wyjscie=0.3)
    # 2: pierwszy potwór i awans; muzyka pracy rusza od razu
    d(MU + "praca.mp3", 3.0, -3, "muzyka", od=0.03, czas=T["peka"] - 3.0, wejscie=0.002, wyjscie=0.02, o_db=4, **pod)
    for q in T["tnie"]:
        d("efekty/miecz_swist.mp3", q - 0.12, -5, wyrownaj="szczyt", przed=0.15, czas=0.5, wyjscie=0.2)
        d(Z1 + "gra_cios_krytyczny.wav", q, 2, wyrownaj="szczyt", przed=0.04, czas=1.0, wyjscie=0.4)
        d(Z2 + "gra_galareta.wav", q + 0.05, 0)
        d(sub, q, -6, wyrownaj="szczyt", przed=0.02, czas=0.6, wyjscie=0.3)
    d(ET + "przemiana.mp3", T["awans"], -4, wyrownaj="szczyt", przed=0.2, czas=1.0, wyjscie=0.5, o_db=6, **pod)
    d(Z2 + "gra_awans.wav", T["konfetti"], 0, wyrownaj="atak", czas=1.0, wyjscie=0.4, o_db=4, **pod)
    # 3: młot kowala, bęben losowania staje na UNIQUE, ostatni cios i czysty przedmiot
    for i, q in enumerate(T["mlot"]):
        d(ET + "kucie.mp3", q, (-3, -2, -1.5)[min(i, 2)], wyrownaj="szczyt", przed=0.03, czas=0.75, wyjscie=0.35, ton=(0, 0, 1)[min(i, 2)])
        d(sub, q, -11, wyrownaj="szczyt", przed=0.02, czas=0.5, wyjscie=0.3)
    for i, q in enumerate(T["tyk"]):
        d(E3 + "p_pik.wav", q, -8, ton=-7)
    d(E3 + "p_pik.wav", T["staje_beben"], -2, ton=5)
    d(Z1 + "blysk.mp3", T["staje_beben"], -3, wyrownaj="szczyt", przed=0.08, czas=0.6, wyjscie=0.3)
    d(E1 + "narastanie.wav", T["legenda"] - 0.03, -9, wyrownaj="szczyt", przed=0.5, czas=0.55, wejscie=0.2, wyjscie=0.03)
    d(ET + "kucie.mp3", T["legenda"], 1, wyrownaj="szczyt", przed=0.03, czas=0.9, wyjscie=0.4, ton=-2)
    d(Z1 + "rozblysk.mp3", T["legenda"], 5, wyrownaj="szczyt", przed=0.10, czas=1.3, wyjscie=0.7)
    d(sub, T["legenda"], -3, wyrownaj="szczyt", przed=0.03, czas=0.8, wyjscie=0.4)
    d(Z2 + "gra_awans.wav", T["legenda"] + 0.05, -1, wyrownaj="atak", czas=1.4, wyjscie=0.6, ton=5)
    d(E3 + "szing.mp3", T["legenda"] + 0.50, 1, wyrownaj="szczyt", przed=0.12, czas=0.9, wyjscie=0.5)
    # 4: jajko: drży coraz mocniej, pęka w blasku, a w środku słodki pet
    for i, q in enumerate(T["drzy"]):
        d(Z1 + "jajko.mp3", q, (-6, -3, 0)[min(i, 2)], wyrownaj="szczyt", przed=0.03, czas=0.30, wyjscie=0.1, ton=(0, 1, 3)[min(i, 2)])
    d(E1 + "narastanie.wav", T["peka"] - 0.03, -10, wyrownaj="szczyt", przed=0.7, czas=0.75, wejscie=0.2, wyjscie=0.03)
    d(Z1 + "jajko.mp3", T["peka"], 5, od=0.60, wyrownaj="szczyt", przed=0.02, czas=0.6, wyjscie=0.3)
    d(Z2 + "swit.mp3", T["peka"], 1, wyrownaj="atak", czas=2.0, wejscie=0.02, wyjscie=0.5, ton=3)
    d(Z1 + "rozblysk.mp3", T["legendarny"], 1, wyrownaj="szczyt", przed=0.08, czas=1.3, wyjscie=0.6)
    d(Z2 + "gra_awans.wav", T["legendarny"], -3, wyrownaj="atak", czas=1.2, wyjscie=0.5, ton=7)
    d(Z1 + "mew3.mp3", T["mew"], 13, wyrownaj="szczyt", przed=0.12, czas=0.36, wyjscie=0.1)
    # 5-8: trening w lesie, przy każdej zmianie zbroi dźwięk awansu wyżej, w połowie ujęcia cios
    d(MU + "moc.mp3", T["zmiana"][0], -1, "muzyka", od=0.02, czas=T["cisza"] - T["zmiana"][0], wejscie=0.002, wyjscie=0.012, o_db=7, **pod)
    d(sub, T["zmiana"][0], -2, wyrownaj="szczyt", przed=0.03)
    for i, q in enumerate(T["zmiana"]):
        d(ET + "przemiana.mp3", q, (0, 0, 0, 3)[i], wyrownaj="szczyt", przed=0.35, czas=1.2, wyjscie=0.5, o_db=6, **pod)
        d(Z2 + "gra_awans.wav", q + (0.45 if i < 3 else 0.95), -5 if i < 3 else -1, wyrownaj="atak", ton=(0, 2, 4, 7)[i], czas=1.2, wyjscie=0.4, o_db=6, **pod)
    for q, kryt in T["ciosy"]:
        d("efekty/miecz_swist.mp3", q - 0.12, -8, wyrownaj="szczyt", przed=0.15, czas=0.5, wyjscie=0.2, o_db=3, **pod)
        d(Z1 + ("gra_cios_krytyczny.wav" if kryt else "gra_cios.wav"), q, 2, wyrownaj="szczyt", przed=0.05, czas=1.0, wyjscie=0.4)
        d(sub, q, -5, wyrownaj="szczyt", przed=0.03, czas=0.7, wyjscie=0.3)
    a, b = T["licznik"]
    for i in range(12):
        d(E3 + "p_pik.wav", a + (b - a) * (i / 11) ** 0.8, -11 + 0.4 * i, ton=-5 + i)
    d(ET + "prad.mp3", T["zmiana"][3] + 0.15, -2, wyrownaj="atak", czas=0.8, wyjscie=0.25, o_db=3, **pod)
    d(ET + "prad.mp3", b, 0, wyrownaj="atak", czas=0.9, wyjscie=0.4, ton=3, o_db=3, **pod)
    d(E3 + "szing.mp3", b, 0, wyrownaj="szczyt", przed=0.1, czas=0.9, wyjscie=0.4)
    # 9-10: powrót do Strażnika; muzyka urywa się, świerszcz, „Remember me?”
    d(Z1 + "tupniecie.mp3", T["cisza"], 2, wyrownaj="szczyt", przed=0.05)
    d(sub, T["cisza"], -3, wyrownaj="szczyt", przed=0.03)
    d(E3 + "p_swierszcz.wav", T["swierszcz"], -3)
    # 11: Strażnik bije, a kot traci 50 punktów
    d(ET + "zamach.mp3", T["zamach_wroga"], 3, wejscie=0.05, czas=0.6, wyjscie=0.1, wyrownaj="atak")
    d(GRA + "sfx_blok_tarcza.wav", T["blok"], 2, wyrownaj="szczyt", przed=0.03)
    d(E3 + "bonk.mp3", T["blok"], -2, wyrownaj="szczyt", przed=0.03, czas=0.5, wyjscie=0.25)
    d(E3 + "p_swierszcz.wav", T["swierszcz2"], -5, czas=0.6, wyjscie=0.15)
    # 12: jeden cios i piorun z gry
    d(ET + "zamach.mp3", T["zamach"], 8, wejscie=0.05, czas=0.9, wyjscie=0.2, wyrownaj="atak")
    d(E1 + "narastanie.wav", T["cios"] - 0.02, -9, wyrownaj="szczyt", przed=0.70, czas=0.75, wejscie=0.2, wyjscie=0.03)
    d(Z1 + "gra_cios_krytyczny.wav", T["cios"], 5, wyrownaj="szczyt", przed=0.04)
    d(E3 + "szing.mp3", T["cios"] + 0.02, 3, wyrownaj="szczyt", przed=0.05, czas=0.9, wyjscie=0.5)
    d(sub, T["cios"], 1, wyrownaj="szczyt", przed=0.03)
    d(ET + "prad.mp3", T["chmura"], -1, wyrownaj="atak", czas=0.8, wejscie=0.05, wyjscie=0.2)
    d(E1 + "narastanie.wav", T["piorun"] - 0.02, -9, wyrownaj="szczyt", przed=0.6, czas=0.65, wejscie=0.2, wyjscie=0.03)
    d(E1 + "grzmot_bliski.wav", T["piorun"], 4, wyrownaj="szczyt", przed=0.05, czas=0.95, wyjscie=0.6)
    d(E3 + "wystrzal.mp3", T["piorun"], 3, czas=1.0, wyjscie=0.4)
    d(sub, T["piorun"], 2, wyrownaj="szczyt", przed=0.03)
    # 13: Strażnik rozsypuje się
    d(Z2 + "upadek.mp3", T["huk"], 4, wyrownaj="szczyt", przed=0.7, czas=1.6, wejscie=0.1, wyjscie=0.6)
    d(E2 + "deska_pad.mp3", T["huk"] - 0.25, -2, wyrownaj="szczyt", przed=0.05, czas=0.9, wyjscie=0.4)
    d(sub, T["huk"], -2, wyrownaj="szczyt", przed=0.03)
    # 14: brama i kolejni strażnicy; wielki akord dokładnie z logo
    d(ET + "klodka.mp3", T["klodka"], 0, wyrownaj="szczyt", przed=0.05, czas=0.7, wyjscie=0.3)
    d(Z2 + "wrota_dlugie.mp3", T["wrota"][0], 1, czas=1.2, wejscie=0.05, wyjscie=0.4, ton=5, o_db=5, **pod)
    d(MU + "final.mp3", 28.0, 0, "muzyka", od=3.0, czas=4.6, wejscie=0.15, wyjscie=1.3, o_db=5, **pod)
    for i, q in enumerate(T["bossowie"]):
        d(Z1 + "tupniecie.mp3", q, 3 + i, wyrownaj="szczyt", przed=0.04, czas=0.5, wyjscie=0.2, ton=-3 + i, o_db=3, **pod)
        d(sub, q, -3 + i, wyrownaj="szczyt", przed=0.03, czas=0.5, wyjscie=0.25)
    d(Z1 + "uderzenie_logo.mp3", T["logo"], 0, wyrownaj="szczyt", przed=0.05, o_db=7, **pod)
    d(sub, T["logo"], 0, wyrownaj="szczyt", przed=0.03)
    for i, k in enumerate(("out", "free", "szukaj")):
        d(Z1 + "tupniecie.mp3", T[k], (-3, -6, -8)[i], wyrownaj="szczyt", przed=0.04, czas=0.5, wyjscie=0.2, ton=(0, 2, 4)[i])
    # 15: taniec w rytm, nagła cisza, kwestia Strażnika, muzyka wraca z „Your turn!”
    d(MU + "moc.mp3", T["logo"], -3, "muzyka", od=8.02, czas=T["stop"] - T["logo"], wejscie=0.03, wyjscie=0.015, o_db=5, **pod)
    d(ET + "podskok.mp3", T["out"], -5, od=1.20, wyrownaj="atak", czas=0.40, wyjscie=0.1, o_db=2, **pod)
    d(E3 + "szing.mp3", T["out"] + 0.10, -3, wyrownaj="szczyt", przed=0.1, czas=0.8, wyjscie=0.4)
    d("efekty/miecz_swist.mp3", T["szukaj"] + 0.12, -9, wyrownaj="szczyt", przed=0.2, czas=0.5, wyjscie=0.2, ton=-3)
    d(E2 + "deska_pad.mp3", T["stop"] + 0.02, -12, wyrownaj="szczyt", przed=0.05, czas=0.5, wyjscie=0.3, ton=-3)
    d(MU + "moc.mp3", T["twoja"], -2, "muzyka", od=10.02, czas=CZAS - T["twoja"], wejscie=0.003, wyjscie=0.10, o_db=4, **pod)
    d(sub, T["twoja"], -5, wyrownaj="szczyt", przed=0.02, czas=0.6, wyjscie=0.3)
    d(ET + "podskok.mp3", T["hop"], -3, od=2.20, wyrownaj="atak", czas=0.42, wyjscie=0.12)
    d(E3 + "szing.mp3", T["hop"] + 0.08, -2, wyrownaj="szczyt", przed=0.08, czas=0.42, wyjscie=0.15)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=CIECIA, siatka=dict(od=12.0, do=20.0, krok=0.5, grupa="muzyka"), sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(os.path.join(M, "muzyka", "t2"), exist_ok=True)
    p = os.path.join(M, "scenariusze", "t2_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", "muzyka/t2/sciezka.wav",
                             "--stemy", "--wykres", os.path.join(M, "muzyka", "t2", "sciezka.png")]).returncode)
