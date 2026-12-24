# -*- coding: utf-8 -*-
"""Podkłada ścieżki z `miks.py` pod nagrania szkiców: osobny film na strzał i jeden wspólny (wszystko lokalnie).

    python swiat/strzaly_dzwiek/film.py              # cztery strzały
    python swiat/strzaly_dzwiek/film.py pojedynek    # oba zakończenia pojedynku
    python swiat/strzaly_dzwiek/film.py pojedynek2   # oba zakończenia drugiego pojedynku (Nine Lives kontra Tidal Claw)
    python swiat/strzaly_dzwiek/film.py pojedynek3   # oba zakończenia trzeciego pojedynku (Galaxy Yarn kontra Cardboard Titan)

Obraz z `tools/szkic_vfx.py film` zaczyna się blisko t = 0; przesunięcie mierzę po klatce, w której rozsypuje się tablica.
"""
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from miks import STRZALY

TU = pathlib.Path(__file__).resolve().parent
# film zbiorczy: {strzał: (nagranie, chwila pęknięcia tablicy, z której strony pęka; None = pęka cały ekran)}
ZESTAWY = {"wszystkie_strzaly": {"sonic": ("atak_dzwieku/podglad/sonic_fracture.mp4", 3.0, "prawa"), "nine": ("atak_dziewieciu_zyc/podglad/nine_lives.mp4", 3.6, "prawa"),
         "tusz": ("atak_tuszu/podglad/inkborn_dragon.mp4", 3.7, "prawa"),
                                 "czas": ("atak_czasu/podglad/zero_hour.mp4", 3.7, "prawa")},
           "pojedynek": {"obrona": ("pojedynek_bramkarz/podglad/obrona.mp4", 10.35, None),
                         "gol": ("pojedynek_bramkarz/podglad/gol.mp4", 10.35, None)},
           "pojedynek2": {"fala_obrona": ("pojedynek_fala/podglad/obrona.mp4", 10.35, None),
                          "fala_gol": ("pojedynek_fala/podglad/gol.mp4", 10.35, None)},
           "pojedynek3": {"klebek_obrona": ("pojedynek_klebek/podglad/obrona.mp4", 10.35, None),
                          "klebek_gol": ("pojedynek_klebek/podglad/gol.mp4", 10.35, None)}}
FILMY = {n: f for z in ZESTAWY.values() for n, f in z.items()}


def ff(*a, **k):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, **k)


def przesuniecie(plik, t, strona):
    """O ile sekund obraz wyprzedza czas animacji: klatka, w której na tablicy skokiem przybywa krawędzi (pęknięć)."""
    od = t - 0.2
    r = ff("-ss", od, "-t", 0.36, "-i", plik, "-vf", ("crop=iw/2:ih:iw/2:0," if strona else "") + "scale=344:320,format=gray", "-f", "rawvideo", "-", capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 320, 344).astype(float)
    if not strona:  # w pojedynku pęknięcie i błysk zmieniają cały obraz między dwiema klatkami
        d = np.abs(np.diff(a, axis=0)).mean((1, 2))
        return t - (od + (int(np.argmax(d > 0.5 * d.max())) + 1) / 60)
    k = np.abs(np.diff(a, axis=1)).mean((1, 2)) + np.abs(np.diff(a, axis=2)).mean((1, 2))
    d = np.diff(k)
    i = int(np.argmax(d > 0.5 * d.max())) + 1  # pierwsza klatka z pęknięciami
    return t - (od + i / 60)


def jeden(nazwa):
    sciezka, t, strona = FILMY[nazwa]
    D, plik = STRZALY[nazwa][0], TU.parent / sciezka
    p = przesuniecie(plik, t, strona)
    wynik = plik.with_name(plik.stem + "_dzwiek.mp4")
    # dźwięk rusza o p wcześniej, czyli od chwili p swojej pętli; dwa przebiegi w normalnym tempie
    ff("-t", 2 * D, "-i", plik, "-stream_loop", 3, "-ss", max(0, p), "-i", TU / "podglad" / f"{nazwa}.wav", "-map", "0:v", "-map", "1:a",
       "-t", 2 * D, "-c:v", "copy", "-c:a", "libmp3lame", "-b:a", "256k", "-movflags", "+faststart", wynik)
    krotki = TU / "podglad" / f"_{nazwa}.mp4"
    ff("-t", D, "-i", wynik, "-c", "copy", krotki)
    return f"{nazwa}: obraz wyprzedza o {p * 1000:.0f} ms, {wynik.relative_to(TU.parent)}"


def main():
    zestaw = (sys.argv[1:] or ["wszystkie_strzaly"])[0]
    filmy = ZESTAWY[zestaw]
    with ThreadPoolExecutor(4) as pula:
        print(*pula.map(jeden, filmy), sep="\n")
    lista = TU / "podglad" / f"_lista_{zestaw}.txt"
    lista.write_text("".join(f"file _{n}.mp4\n" for n in filmy), encoding="utf-8")
    ff("-f", "concat", "-i", lista, "-c", "copy", "-movflags", "+faststart", TU / "podglad" / f"{zestaw}.mp4")
    for n in filmy:
        (TU / "podglad" / f"_{n}.mp4").unlink()
    lista.unlink()


if __name__ == "__main__":
    main()
