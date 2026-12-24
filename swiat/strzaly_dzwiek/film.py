# -*- coding: utf-8 -*-
"""Podkłada ścieżki z `miks.py` pod nagrania szkiców: osobny film na strzał i jeden wspólny (wszystko lokalnie).

    python swiat/strzaly_dzwiek/film.py

Obraz z `tools/szkic_vfx.py film` zaczyna się blisko t = 0; przesunięcie mierzę po klatce, w której rozsypuje się tablica.
"""
import pathlib
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import kiedy

TU = pathlib.Path(__file__).resolve().parent
# strzał: (nagranie, chwila pęknięcia tablicy)
FILMY = {"sonic": ("atak_dzwieku/podglad/sonic_fracture.mp4", 3.0), "nine": ("atak_dziewieciu_zyc/podglad/nine_lives.mp4", 3.6),
         "tusz": ("atak_tuszu/podglad/inkborn_dragon.mp4", 3.7), "czas": ("atak_czasu/podglad/zero_hour.mp4", 3.7)}


def ff(*a, **k):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, **k)


def przesuniecie(plik, t):
    """O ile sekund obraz wyprzedza czas animacji: klatka, w której na tablicy skokiem przybywa krawędzi (pęknięć)."""
    od = t - 0.2
    r = ff("-ss", od, "-t", 0.36, "-i", plik, "-vf", "crop=iw/2:ih:iw/2:0,scale=344:320,format=gray", "-f", "rawvideo", "-", capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 320, 344).astype(float)
    k = np.abs(np.diff(a, axis=1)).mean((1, 2)) + np.abs(np.diff(a, axis=2)).mean((1, 2))
    d = np.diff(k)
    i = int(np.argmax(d > 0.5 * d.max())) + 1  # pierwsza klatka z pęknięciami
    return t - (od + i / 60)


def jeden(nazwa):
    sciezka, t = FILMY[nazwa]
    D, plik = kiedy.STRZALY[nazwa][0], TU.parent / sciezka
    p = przesuniecie(plik, t)
    wynik = plik.with_name(plik.stem + "_dzwiek.mp4")
    # dźwięk rusza o p wcześniej, czyli od chwili p swojej pętli; dwa przebiegi w normalnym tempie
    ff("-t", 2 * D, "-i", plik, "-stream_loop", 3, "-ss", max(0, p), "-i", TU / "podglad" / f"{nazwa}.wav", "-map", "0:v", "-map", "1:a",
       "-t", 2 * D, "-c:v", "copy", "-c:a", "libmp3lame", "-b:a", "256k", "-movflags", "+faststart", wynik)
    krotki = TU / "podglad" / f"_{nazwa}.mp4"
    ff("-t", D, "-i", wynik, "-c", "copy", krotki)
    return f"{nazwa}: obraz wyprzedza o {p * 1000:.0f} ms, {wynik.relative_to(TU.parent)}"


def main():
    with ThreadPoolExecutor(4) as pula:
        print(*pula.map(jeden, FILMY), sep="\n")
    lista = TU / "podglad" / "_lista.txt"
    lista.write_text("".join(f"file _{n}.mp4\n" for n in FILMY), encoding="utf-8")
    ff("-f", "concat", "-i", lista, "-c", "copy", "-movflags", "+faststart", TU / "podglad" / "wszystkie_strzaly.mp4")
    for n in FILMY:
        (TU / "podglad" / f"_{n}.mp4").unlink()
    lista.unlink()


if __name__ == "__main__":
    main()
