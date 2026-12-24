#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa odcinka 2: przygotowuje pochodne efekty, pisze plan i woła tools/marketing/sciezka.py.

    python -B swiat/serial_film/dzwiek2.py            # -> <marketing>/muzyka/s1e2/sciezka.wav + wykres
Media (lektor, efekty, muzyka) leżą poza repozytorium: %LOCALAPPDATA%/BlockyCrycket/marketing.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, TU)
from czasy2 import CZAS, LEKTOR, T, UJECIA  # noqa: E402

M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
E1, E2, G1, G2 = "efekty/s1e1/", "efekty/s1e2/", "lektor/s1e1/", "lektor/s1e2/"
SR = 48000


def ff(we, wy, af, *przed):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *przed, "-i", os.path.join(M, we), "-af", af, "-ac", "2", "-ar", str(SR),
                    os.path.join(M, wy)], check=True)


def wczytaj(p):
    x = wavfile.read(os.path.join(M, p))[1] / 32768.0
    return x.mean(1) if x.ndim == 2 else x


def zapisz(p, x, szczyt=0.7):
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    wavfile.write(os.path.join(M, p), SR, (x / np.abs(x).max() * szczyt * 32767).astype("int16"))


def poglos(x, sek, tlumienie, mokry, ziarno=5):
    rng = np.random.default_rng(ziarno)
    n = int(sek * SR)
    t = np.arange(n) / SR
    y = []
    b, a = signal.butter(2, tlumienie / (SR / 2))
    for _ in range(2):
        ir = signal.lfilter(b, a, rng.normal(0, 1, n) * np.exp(-t * 6.9 / sek))
        y.append(signal.fftconvolve(x, ir / np.sqrt((ir ** 2).sum())))
    y = np.stack(y, 1) * mokry
    y[:len(x)] += x[:, None] * (1 - mokry * 0.5)
    return y


def pochodne():
    s = json.load(open(os.path.join(M, "scenariusze", "s1e2_slowa.json"), encoding="utf-8"))
    # czwarte puknięcie: to samo drewno co w odpowiedzi, niżej i ciężej
    ff(E1 + "p_odpuk.wav", E2 + "p_odpuk4.wav", "asetrate=48000*0.84,aresample=48000,equalizer=f=70:t=q:w=0.9:g=6,volume=2dB")
    # „Daddy?” z odcinka 1 wraca zza deski: niżej, stłumione, z kamiennym pogłosem
    ff(G1 + "l13a.wav", E2 + "p_daddy_sucho.wav", "asetrate=48000*0.80,aresample=48000,highpass=f=90,lowpass=f=2600,volume=4dB")
    zapisz(E2 + "p_daddy.wav", poglos(wczytaj(E2 + "p_daddy_sucho.wav"), 2.2, 2200, 0.42))
    # slime powtarza końcówkę zdania lektora
    od = next(w[1] for w in s["n10c"] if w[0].lower().startswith("everything"))
    ff(G2 + "n10c.wav", E2 + "p_powtarza.wav", "atrim=start=%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,asetrate=48000*1.42,aresample=48000,"
       "atempo=0.80,vibrato=f=8:d=0.45,highpass=f=220,volume=1dB" % max(0, od - 0.03))
    ff(G2 + "maly_c.wav", E2 + "p_knock.wav", "volume=1dB")
    # głos z głębi: ta sama kwestia dwa razy — wyraźna i oktawę niżej pod spodem; pogłos dopiero po słowach
    ff(G2 + "glab_e.wav", E2 + "p_glab_a.wav", "asetrate=48000*0.80,aresample=48000,atempo=0.92")
    ff(G2 + "glab_e.wav", E2 + "p_glab_b.wav", "asetrate=48000*0.56,aresample=48000,atempo=1.314,lowpass=f=900")
    a, b = wczytaj(E2 + "p_glab_a.wav"), wczytaj(E2 + "p_glab_b.wav")
    n = max(len(a), len(b))
    zapisz(E2 + "p_glab.wav", poglos(np.pad(a, (0, n - len(a))) + 0.55 * np.pad(b, (0, n - len(b))), 3.2, 1300, 0.30), 0.85)
    # ciche kroki łapek na deskach podłogi (synteza: krótki, głuchy stuk)
    t = np.arange(int(0.16 * SR)) / SR
    rng = np.random.default_rng(3)
    b, a = signal.butter(2, 700 / (SR / 2))
    zapisz(E2 + "p_lapka.wav", np.sin(2 * np.pi * (95 - 180 * t) * t) * np.exp(-t * 38) + signal.lfilter(b, a, rng.normal(0, 1, len(t))) * np.exp(-t * 60) * 0.9, 0.5)
    ff(E1 + "drzwi.wav", E2 + "p_podloga.wav", "asetrate=48000*1.25,aresample=48000,highpass=f=250")
    ff(E2 + "ranek.mp3", E2 + "p_ranek.wav", "volume=16dB")
    ff(E2 + "noc2.mp3", E2 + "p_noc.wav", "dynaudnorm=f=400:g=9:m=6,highpass=f=90")
    ff(E2 + "podmuch.mp3", E2 + "p_podmuch.wav", "atrim=2.6:6.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,asetrate=48000*0.85,aresample=48000")


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    for n, t in LEKTOR.items():
        d(G2 + n + ".wav", t, {"n01a": 1.0, "n03c": 1.5, "n06a": 1.0, "n07b": -1.0, "n08a": 1.5, "n09a": 1.5, "ojciec_b": 1.0}.get(n, 0), "lektor", wyrownaj="atak")
    m1, m2 = "muzyka/s1e1/smutek.mp3", "muzyka/s1e1/groza.mp3"
    skr = "muzyka/s1e2/skradanie.mp3"
    # 1-2: trzy uderzenia młotka otwierają film (ta sama liczba co puknięcia taty), czwarte dopiero przy cięciu na babcię
    d(E2 + "mlotek.mp3", list(T["mlot"]), 0, od=1.0, czas=0.60, wyrownaj="szczyt", przed=0.03, wyjscie=0.25)
    d(E1 + "sub.wav", T["mlot"][0], -8, wyrownaj="szczyt", przed=0.03, czas=1.2, wyjscie=0.8)
    d(E2 + "mlotek.mp3", T["mlot_koniec"], -3, od=1.72, czas=0.65, wyrownaj="szczyt", przed=0.03, wyjscie=0.3)
    d(E2 + "p_ranek.wav", 0.0, -5, czas=11.9, wejscie=0.05, wyjscie=0.8, sciszaj_pod="lektor", o_db=3)
    d(E2 + "p_ranek.wav", 11.2, -7, od=2.0, czas=6.1, wejscie=0.8, wyjscie=0.4, sciszaj_pod="lektor", o_db=3)
    d(m1, 0.9, -7, "muzyka", czas=12.6, wejscie=1.0, wyjscie=0.5, sciszaj_pod="lektor", o_db=3)
    d(E2 + "skrzyp_bramy.mp3", 5.0, 3, czas=2.4, wejscie=0.1, wyjscie=0.7, sciszaj_pod="lektor", o_db=6)
    # 5: talerz obraca się do światła, pazur drapie w pamięci, potem cisza na przeczytanie
    d(E1 + "talerz.wav", 13.35, -11, od=0.30, czas=0.9, wyjscie=0.4)
    d(E1 + "pazury.wav", T["drapanie"], 5, czas=1.6, wejscie=0.05, wyjscie=0.4)
    d(E1 + "sub.wav", 15.75, -9, wyrownaj="szczyt", przed=0.1, czas=1.4, wyjscie=0.9)
    # 6-7: skradanie; muzyka milknie razem ze skrzypnięciem podłogi i drutami
    d(skr, 17.35, -6, "muzyka", od=0.0, czas=T["skrzyp"] + 0.05 - 17.35, wejscie=0.05, wyjscie=0.03, sciszaj_pod="lektor", o_db=4)
    d(E2 + "wiazanie.mp3", 17.55, 1, czas=2.0, wejscie=0.05, wyjscie=0.2, sciszaj_pod="lektor", o_db=6)
    d("efekty/zap2/gra_awans.wav", T["bron_gotowa"], -9, czas=1.3, wyjscie=0.6)
    d(E1 + "ogien.wav", 21.25, 7, czas=4.3, wejscie=0.12, wyjscie=0.2)
    d(E1 + "druty.wav", 21.25, 7, czas=T["druty_stop"] - 21.25, wejscie=0.05, wyjscie=0.02)
    d(E1 + "druty.wav", T["druty_znow"], 7, od=0.6, czas=25.55 - T["druty_znow"], wejscie=0.02, wyjscie=0.1)
    d(E2 + "p_lapka.wav", list(T["krok"]), -4, wyrownaj="atak")
    d(E2 + "p_podloga.wav", T["skrzyp"] + 0.1, 3, wyrownaj="szczyt", przed=0.12, czas=0.8, wyjscie=0.35)
    d(E1 + "serce.wav", 23.5, 2, czas=1.3, wejscie=0.15, wyjscie=0.2)
    d(skr, 24.65, -9, "muzyka", od=8.6, czas=1.1, wejscie=0.02, wyjscie=0.3)
    # 8-11: noc pod bramą; napięcie rośnie i urywa się na czwartym puknięciu
    d(E2 + "p_noc.wav", 25.45, -17, czas=11.2, wejscie=0.3, wyjscie=1.0, sciszaj_pod="lektor", o_db=3)
    d("efekty/zap1/wiatr.mp3", 25.45, 1, czas=5.8, wejscie=0.4, wyjscie=1.0, sciszaj_pod="lektor", o_db=4)
    d(m2, 25.6, -11, "muzyka", od=2.0, czas=33.75 - 25.6, wejscie=1.2, wyjscie=0.5, sciszaj_pod="lektor", o_db=6)
    # po trzeciej odpowiedzi groza gaśnie i wraca pozytywka z odcinka 1: przez dwie sekundy to naprawdę tata
    d(E1 + "pozytywka.wav", 33.95, -11, "muzyka", czas=T["odpuk4"] - 33.95, wejscie=0.05, wyjscie=0.01, sciszaj_pod="lektor", o_db=2)
    d(E1 + "p_puk.wav", list(T["puk"]), 4, wyrownaj="szczyt", przed=0.05)
    d(E1 + "p_odpuk.wav", list(T["odpuk"]), 1, wyrownaj="szczyt", przed=0.05)
    d(E2 + "p_odpuk4.wav", T["odpuk4"], 4, wyrownaj="szczyt", przed=0.05)
    d(E1 + "sub.wav", T["odpuk4"], 0, wyrownaj="szczyt", przed=0.05, czas=1.5, wyjscie=1.0)
    d(E1 + "serce.wav", 37.2, -4, czas=4.8, wejscie=0.6, wyjscie=0.4, sciszaj_pod="lektor", o_db=3)
    # 12: własny głos zza deski
    d(E2 + "p_daddy.wav", T["glos_zza"], 2, "glosy", wyrownaj="atak", czas=1.9, wyjscie=0.8)
    d(E1 + "p_oddech.wav", 39.4, -12, czas=4.2, wejscie=0.6, wyjscie=0.8)
    d(m2, 42.4, -12, "muzyka", od=14.0, czas=T["deska_pada"] - 42.4, wejscie=0.8, wyjscie=0.03, sciszaj_pod="lektor", o_db=4)
    # 13: trzy poranne gwoździe, deska, oczy w czerni
    for i, q in enumerate(T["gwozdzie"]):
        d(E2 + "gwozdz.mp3", q, 1 + i, od=0.05, czas=0.5, wyrownaj="szczyt", przed=0.02, ton=-1.5 * i, wyjscie=0.25)
        d(E2 + "gwozdz.mp3", q + 0.42, -1, od=1.10, czas=0.8, wyjscie=0.3, ton=-1.0 * i)
    d(E1 + "narastanie.wav", 44.4, -14, czas=1.88, wejscie=0.5, wyjscie=0.02)
    d(E2 + "deska_pad.mp3", T["deska_pada"], 4, wyrownaj="szczyt", przed=0.04)
    d(E1 + "sub.wav", T["deska_pada"], -4, wyrownaj="szczyt", przed=0.05)
    d(E1 + "p_oddech.wav", T["oczy"] - 0.1, 3, od=1.2, czas=1.4, wejscie=0.2, wyjscie=0.6)
    # 14-15: strach zamienia się w śmiech
    d(E2 + "p_noc.wav", 47.2, -19, czas=11.5, wejscie=0.8, wyjscie=1.0, sciszaj_pod="lektor", o_db=3)
    d(E2 + "przeciska.mp3", T["plop"], 12, wyrownaj="szczyt", przed=1.45)
    d("efekty/zap2/gra_galareta.wav", [T["plop"] + 0.12, 55.72], -7)
    d(E2 + "p_knock.wav", 50.35, 1, "glosy", wyrownaj="atak")
    d(skr, 51.15, -9, "muzyka", od=17.1, czas=4.75, wejscie=0.03, wyjscie=0.25, sciszaj_pod="lektor", o_db=4)
    d(E2 + "p_powtarza.wav", 54.72, 0, "glosy", wyrownaj="atak")
    # 16-17: kołysanka taty, a potem jego głos z małego ciała; pod spodem nic
    d(E2 + "swiecenie.wav", T["swiatlo"], -20, czas=6.6, wyjscie=1.5, sciszaj_pod="lektor", o_db=4)
    d(E2 + "gwizd_slime.wav", T["gwizd"], -6, czas=3.6, wejscie=0.03, wyjscie=0.9)
    # 18: broń wypada, odpowiada ktoś z głębi, podmuch gasi latarnię
    d(E2 + "bron_spada.mp3", T["bron_spada"], 3, wyrownaj="szczyt", przed=0.03, czas=1.5, wyjscie=0.5)
    d(E1 + "p_oddech.wav", 64.0, -8, czas=3.6, wejscie=0.8, wyjscie=0.4)
    d(E2 + "p_glab.wav", 64.95, 3, "glosy", wyrownaj="atak", czas=4.2, wyjscie=1.6)
    d(E1 + "sub.wav", 65.0, -7, wyrownaj="szczyt", przed=0.1)
    d(E2 + "p_podmuch.wav", T["podmuch"] - 0.75, -4, czas=1.9, wejscie=0.6, wyjscie=0.25)
    d(E1 + "sub.wav", T["ciemnosc"] + 0.15, -3, wyrownaj="szczyt", przed=0.05, czas=1.45, wyjscie=0.8)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pochodne()
    p = os.path.join(M, "scenariusze", "s1e2_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie",
                             "muzyka/s1e2/sciezka.wav", "--stemy", "--wykres", os.path.join(M, "muzyka", "s1e2", "sciezka.png")]).returncode)
