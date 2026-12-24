#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa odcinka 1: przygotowuje pochodne efekty, pisze plan i woła tools/marketing/sciezka.py.

    python -B swiat/serial_film/dzwiek1.py            # -> <marketing>/muzyka/s1e1/sciezka.wav + wykres
Media (lektor, efekty, muzyka) leżą poza repozytorium: %LOCALAPPDATA%/BlockyCrycket/marketing.
"""
import json
import os
import subprocess
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, TU)
from czasy1 import CZAS, LEKTOR, T, UJECIA  # noqa: E402
from odcinek1_lata import LATA  # noqa: E402

M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
E = "efekty/s1e1/"


def ff(we, wy, af, *przed):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *przed, "-i", os.path.join(M, we), "-af", af, "-ac", "2", "-ar", "48000",
                    os.path.join(M, wy)], check=True)


def pochodne():
    ff(E + "deszcz.wav", E + "p_deszcz_izba.wav", "lowpass=f=520,lowpass=f=900,volume=5dB")
    ff(E + "deszcz.wav", E + "p_deszcz.wav", "highpass=f=140,volume=2dB")
    # jedno puknięcie wycięte z nagrania i jego odpowiedź: niżej, z pogłosem kamiennej bramy
    ff(E + "pukanie.wav", E + "p_puk.wav", "atrim=2.40:2.80,asetpts=PTS-STARTPTS,afade=t=out:st=0.22:d=0.18,apad=pad_dur=0.6,aecho=0.8:0.35:60|140:0.22|0.12")
    ff(E + "pukanie.wav", E + "p_odpuk.wav", "atrim=2.40:2.80,asetpts=PTS-STARTPTS,afade=t=out:st=0.25:d=0.15,asetrate=48000*0.56,aresample=48000,"
       "lowpass=f=1500,equalizer=f=85:t=q:w=0.9:g=9,apad=pad_dur=2.2,aecho=0.85:0.6:90|210|380|620:0.42|0.30|0.20|0.12,volume=5dB")
    ff(E + "oddech.wav", E + "p_oddech.wav", "asetrate=48000*0.82,aresample=48000,lowpass=f=1100,aecho=0.8:0.5:120|260:0.3|0.2")
    ff(E + "gwizd_tata.wav", E + "p_gwizd_deszcz.wav", "highpass=f=350,lowpass=f=4200,aecho=0.8:0.5:180|360:0.25|0.15")
    ff(E + "deska.wav", E + "p_ciagnie.wav", "asetrate=48000*0.8,aresample=48000,lowpass=f=2600")


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    for n, t in LEKTOR.items():
        d("lektor/s1e1/%s.wav" % n, t, {"l13a": -1.0, "babcia1": 0.5, "l01": 1.5}.get(n, 0), "lektor", wyrownaj="atak")
    # deszcz: plac głośno, w izbie stłumiony, w wspomnieniu świeczek nie pada (cisza boli bardziej)
    d(E + "p_deszcz.wav", 0.0, -7, czas=7.2, wejscie=0.01, wyjscie=0.35, sciszaj_pod="lektor", o_db=6)
    d(E + "p_deszcz_izba.wav", 15.9, -9, czas=7.8, wejscie=0.5, wyjscie=0.15)
    for t0, dl, g in ((23.55, 15.0, -9), (38.3, 12.4, -9), (50.6, 8.9, -13)):
        d(E + "p_deszcz.wav", t0, g, od=2.0, czas=dl, wejscie=0.2, wyjscie=0.3 if t0 < 50 else 0.9, sciszaj_pod="lektor", o_db=3)
    d("efekty/zap1/wiatr.mp3", 7.0, -9, czas=9.0, wejscie=0.6, wyjscie=0.8)
    # wspomnienie: grzmot otwiera film, tata gwiżdże kołysankę, kroki, trzask wrót ucina melodię w pół nuty
    d(E + "grzmot_bliski.wav", 0.0, -5, czas=3.6, od=0.10, wejscie=0.002, wyjscie=1.2, sciszaj_pod="lektor", o_db=9)
    d(E + "p_gwizd_deszcz.wav", 0.55, -10, czas=T["trzask"] - 0.55, wyjscie=0.02, sciszaj_pod="lektor", o_db=4)
    d(E + "kroki.wav", [0.10, 0.62, 1.14, 1.66, 2.18, 2.70], -7, od=3.95, czas=0.40, wyjscie=0.12, ton=-5)
    d(E + "deska.wav", 5.55, -8, od=0.9, czas=1.0, ton=-9, wejscie=0.2)
    d(E + "brama_trzask.wav", T["trzask"], 3, wyrownaj="szczyt", przed=0.05)
    d(E + "sub.wav", T["trzask"], 1, wyrownaj="szczyt", przed=0.05)
    # siedem lat: pozytywka gra tę samą kołysankę
    d(E + "pozytywka.wav", 7.9, -15, "muzyka", czas=8.0, wejscie=0.3, wyjscie=0.7, sciszaj_pod="lektor", o_db=3)
    d("muzyka/s1e1/smutek.mp3", 7.6, -4, "muzyka", czas=16.2, wejscie=1.2, wyjscie=0.6, sciszaj_pod="lektor", o_db=3)
    d(E + "swieca.wav", T["zdmuch"], 7, wyrownaj="szczyt", przed=0.6)
    # każdy rok = jedna potarta zapałka, z roku na rok niżej i ciszej (zgodnie z obrazem)
    for i, q in enumerate(LATA):
        d(E + "zapalka.wav", 7.2 + q + 0.03, 1.0 - 0.7 * i, wyrownaj="atak", ton=-0.8 * i, czas=0.9, wyjscie=0.4)
    # izba: druty stukają i nagle milkną
    d(E + "ogien.wav", 16.2, 8, czas=7.4, wejscie=0.15, wyjscie=0.3)
    d(E + "druty.wav", 16.2, 7, czas=T["druty_stop"] - 16.2, wejscie=0.03, wyjscie=0.02)
    d(E + "dzwon.wav", T["dzwon"], -12, czas=3.4, wyjscie=1.4, ton=-3)
    d(E + "drzwi.wav", T["drzwi"], 2, wyrownaj="szczyt", przed=1.0, czas=1.9)
    d(E + "serce.wav", 22.0, -3, czas=1.7, wejscie=0.3, wyjscie=0.3)
    # pogoń: groza narasta aż do urwania przed „Daddy?”
    d("muzyka/s1e1/groza.mp3", 23.4, -7, "muzyka", od=4.8, czas=27.18, wejscie=0.5, wyjscie=0.03, sciszaj_pod="lektor", o_db=4)
    d(E + "grzmot_daleki.wav", 23.5, -9, czas=5.0, wyjscie=1.5)
    d(E + "kroki.wav", [23.75, 24.40, 25.05, 25.70, 26.35, 27.0], -9, od=2.80, czas=0.42, wyjscie=0.12)
    d(E + "kroki.wav", [27.95, 28.28, 28.61, 28.94, 29.27], -14, od=3.38, czas=0.28, wyjscie=0.1, ton=5)
    d(E + "deska.wav", T["deska"], 1, wyrownaj="szczyt", przed=0.7)
    d(E + "talerz.wav", T["talerz"] - 0.38, -9, od=0.30, czas=0.9, wyjscie=0.3)
    d(E + "p_puk.wav", list(T["puk"]), -1, wyrownaj="szczyt", przed=0.05)
    d(E + "p_odpuk.wav", list(T["odpuk"]), 4, wyrownaj="szczyt", przed=0.05)
    d(E + "sub.wav", T["odpuk"][0], -6, wyrownaj="szczyt", przed=0.05)
    d(E + "pazury.wav", 39.05, -3, czas=0.9, wejscie=0.05, wyjscie=0.3, ton=-3)                 # pazury wysuwają się z ciemności
    d(E + "p_oddech.wav", 39.7, -5, czas=5.0, wejscie=0.4, wyjscie=0.8)
    d(E + "pazury.wav", T["lapa"] + 0.35, 10, czas=1.7, wyjscie=0.3)
    d(E + "p_ciagnie.wav", T["ciagnie"], -4, czas=1.5, wejscie=0.08, wyjscie=0.3)
    d(E + "talerz.wav", T["ciagnie"] + 0.1, -17, od=0.30, czas=1.2, ton=-3, wyjscie=0.4)
    d(E + "grzmot_bliski.wav", T["blysk"] + 0.05, 0, od=0.10, wejscie=0.002, wyjscie=1.5, sciszaj_pod="lektor", o_db=10)
    d(E + "sub.wav", T["blysk"] + 0.05, -2, wyrownaj="szczyt", przed=0.05)
    d(E + "wdech.wav", T["blysk"] + 0.42, -7)
    d(E + "serce.wav", 46.4, 4, czas=4.15, wejscie=0.5, wyjscie=0.03)
    d(E + "narastanie.wav", 47.9, -13, czas=2.68, wejscie=0.6, wyjscie=0.02)
    # cisza, „Daddy?”, i ta sama melodia zza bramy — niedokończona
    d(E + "gwizd_zza_bramy_krotki.wav", T["gwizd"], -5, czas=CZAS - T["gwizd"], wejscie=0.05, wyjscie=0.5, sciszaj_pod="lektor", o_db=2)
    d(E + "p_oddech.wav", 52.2, -10, od=1.0, czas=2.4, wejscie=0.3, wyjscie=0.6)
    d(E + "sub.wav", 58.1, -5, wyrownaj="szczyt", przed=0.05, czas=1.4, wyjscie=0.7)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pochodne()
    p = os.path.join(M, "scenariusze", "s1e1_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie",
                             "muzyka/s1e1/sciezka.wav", "--stemy", "--wykres", os.path.join(M, "muzyka", "s1e1", "sciezka.png")]).returncode)
