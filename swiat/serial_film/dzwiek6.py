#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa odcinka 6: efekty policzone na miejscu (bez kredytów), plan i miks (tools/marketing/sciezka.py). Media poza repozytorium.

    python -B swiat/serial_film/dzwiek6.py            # -> <marketing>/muzyka/s1e6/sciezka.wav + wykres
Najcichszy odcinek: papier na wietrze, pozytywka i trzy sekundy zupełnej ciszy po odwróceniu kartki.
Nowe efekty: napięta włóczka, papier (szelest, kartka, odwrócenie), luneta, licznik dni, garnek, klapka dla kota, mokre kroki.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasy6 import CZAS, KONIEC, LEKTOR, T, UJECIA, krople, tykniecia  # noqa: E402
from dzwiek2 import M, REPO, SR, poglos, wczytaj, zapisz  # noqa: E402
from dzwiek5 import PI2, kamien, metal, os_t, pasmo, slizg, wloz  # noqa: E402

E1, E2, E3, E4, E5, E6 = ("efekty/s1e%d/" % n for n in (1, 2, 3, 4, 5, 6))
G6 = "lektor/s1e6/"
GLOS = {"n01b": 1.5, "n02a": 1, "n03a": 4.5, "n04_1": 0.5, "n04_2": 1, "ojciec": 3, "n06_1": 0.5, "n06_2": 1.5, "n06_3": 1, "c07": 1, "s1_1": 1.5, "s1_2": 2,
        "n08b": 1, "n09a": 1.5, "n09b": 5, "n12_1": 0.5, "n12_2": 1.5, "babcia_k": 1.5}


# ------------------------------------------------------------------ głosy pocięte na zdania
def tnij(plik, od, do, wejscie=0.012, wyjscie=0.05):
    sr, x = wavfile.read(os.path.join(M, *(G6 + plik + ".wav").split("/")))
    x = x[int(od * sr):int(do * sr) if do else None].astype(float) / 32768
    a, b = int(wejscie * sr), int(wyjscie * sr)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def zdania():
    def pisz(n, *kaw):
        x = np.concatenate([np.concatenate([tnij(*k), np.zeros(int(p * SR))]) for k, p in kaw])
        wavfile.write(os.path.join(M, *(G6 + n + ".wav").split("/")), SR, (np.clip(x, -1, 1) * 32767).astype("int16"))
    pisz("n04_1", (("n04a", 0.0, 1.80), 0))
    pisz("n04_2", (("n04a", 2.02, None), 0))
    pisz("n06_1", (("n06a", 0.0, 1.45), 0))
    pisz("n06_2", (("n06a", 1.62, 2.74), 0))
    pisz("n06_3", (("n06a", 2.84, None), 0))
    pisz("n12_1", (("n12a", 0.0, 1.39), 0))                                      # do pełnego wybrzmienia „steps”
    pisz("n12_2", (("n12a", 1.60, None), 0))
    pisz("c07", (("c07a", 0.16, 0.50, 0.01, 0.02), 0))                             # urwane w pół głoski
    pisz("s1_1", (("s1", 0.0, 1.22), 0))
    pisz("s1_2", (("s1", 2.50, None), 0))
    # pierwsze z dwóch zdań drugiego nagrania: całe, z cichnącym „father” (nagranie „babcia” generator urwał w pół słowa)
    pisz("babcia_t", (("babciad", 0.0, 2.08, 0.012, 0.16), 0))
    p, q = (os.path.join(M, *(G6 + n + ".wav").split("/")) for n in ("babcia_t", "babcia_k"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af", "acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=2,apad=pad_dur=1,loudnorm=I=-16:TP=-1.5,atrim=0:2.08",
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", q], check=True)
    os.remove(p)


# ------------------------------------------------------------------ włóczka i papier
def struna(f0=98.0, s=2.2, ziarno=1):
    """Napięta nagle włóczka: niskie szarpnięcie struny i cichy trzask włókien."""
    n, rng = int(s * SR), np.random.default_rng(ziarno)
    d = int(SR / f0)
    b = pasmo(rng.normal(0, 1, d * 3), 60, 3800)[-d:]
    y = np.zeros(n)
    y[:d] = b
    for i in range(d, n):                                                           # Karplus-Strong
        y[i] = 0.4975 * (y[i - d] + y[i - d - 1 if i > d else 0]) * 0.9992
    t = os_t(s)
    y = y / np.abs(y).max() + 0.7 * slizg(t, 210, 92, 0.07) * np.exp(-t / 0.10)
    y += 0.5 * pasmo(rng.normal(0, 1, n), 1500, 6000) * np.exp(-t / 0.012)
    return poglos(y * np.minimum(1, t / 0.001), 1.6, 2800, 0.24)


def papier(s, chwile, sila=1.0, ziarno=3, lo=1500, hi=9000):
    """Szelest papieru: krótkie, nierówne trzaski o losowej gęstości wokół podanych chwil [(chwila, szerokość, siła)]."""
    t, rng = os_t(s), np.random.default_rng(ziarno)
    sz = pasmo(rng.normal(0, 1, len(t)), lo, hi)
    ob = np.zeros(len(t))
    for c, w, g in chwile:
        ob += g * np.exp(-((t - c) / w) ** 2)
    ziarna = np.zeros(len(t))
    for k in rng.uniform(0, s, int(170 * s)):
        i = int(k * SR)
        m = min(int(rng.uniform(0.002, 0.012) * SR), len(t) - i)
        if m > 8:
            ziarna[i:i + m] += rng.uniform(0.2, 1.0) ** 2 * np.hanning(m) * 3
    return sz * ob * (0.18 + ziarna) * sila


def sciany():
    """Setki kartek na wietrze: szelest, który faluje i nigdy się nie powtarza."""
    s = 14.0
    t, rng = os_t(s), np.random.default_rng(8)
    y = np.zeros((len(t), 2))
    for k in range(2):
        fal = 0.45 + 0.35 * np.sin(PI2 * 0.21 * t + k * 1.7) + 0.20 * np.sin(PI2 * 0.53 * t + 2 * k)
        x = papier(s, [(float(c), float(rng.uniform(0.05, 0.22)), float(rng.uniform(0.3, 1.0))) for c in rng.uniform(0, s, 95)], ziarno=20 + k)
        y[:, k] = (x + 0.05 * pasmo(rng.normal(0, 1, len(t)), 700, 5200)) * fal
    return y


def kartka_spada():
    return poglos(papier(1.6, [(0.10, 0.06, 0.9), (0.38, 0.10, 0.5), (0.72, 0.10, 0.6), (1.05, 0.08, 0.5), (1.32, 0.05, 1.0)], ziarno=31), 0.7, 5000, 0.12)


def kartka_szelest():
    """Jeden szelest za plecami: kartka ląduje na krześle."""
    return poglos(papier(0.7, [(0.08, 0.05, 1.0), (0.24, 0.07, 0.35)], ziarno=33), 1.2, 4200, 0.20)


def kartka_bierze():
    return papier(0.7, [(0.10, 0.07, 0.8), (0.34, 0.08, 0.5)], ziarno=35)


def kartka_odwraca():
    t, rng = os_t(0.9), np.random.default_rng(37)
    y = papier(0.9, [(0.12, 0.08, 0.7), (0.36, 0.07, 1.0)], ziarno=38)
    y += 0.5 * pasmo(rng.normal(0, 1, len(t)), 300, 1500) * np.exp(-((t - 0.28) / 0.09) ** 2)
    return poglos(y, 0.5, 5000, 0.08)


def wiazanie():
    """Supeł puszcza: włóczka przesuwa się po włóczce i miękko spada na mech."""
    t, rng = os_t(0.9), np.random.default_rng(41)
    y = 0.8 * pasmo(rng.normal(0, 1, len(t)), 500, 3200) * np.exp(-((t - 0.16) / 0.10) ** 2) * (0.6 + 0.4 * np.sin(PI2 * 46 * t))
    j = int(0.42 * SR)
    y[j:] += 0.9 * slizg(t[:len(t) - j], 150, 70, 0.08) * np.exp(-t[:len(t) - j] / 0.05)
    return y


# ------------------------------------------------------------------ kącik taty
def krzeslo():
    """Drewno krzesła: jedno krótkie skrzypnięcie."""
    t, rng = os_t(0.8), np.random.default_rng(44)
    f = 62 + 40 * np.sin(np.pi * np.clip(t / 0.42, 0, 1))
    pil = (np.diff(np.floor(np.cumsum(f) / SR), prepend=0) > 0).astype(float) * rng.uniform(0.6, 1.2, len(t))
    y = (pasmo(pil, 380, 900) * 9 + pasmo(pil, 1300, 2600) * 6) * np.sin(np.pi * np.clip(t / 0.42, 0, 1)) ** 0.8
    return poglos(y, 0.6, 3400, 0.14)


def koc():
    t, rng = os_t(0.6), np.random.default_rng(45)
    return pasmo(rng.normal(0, 1, len(t)), 250, 2400) * np.exp(-((t - 0.20) / 0.11) ** 2)


def luneta():
    """Mosiężne rury wysuwają się jedna z drugiej: trzy kliknięcia i cichy dzwon szkła."""
    t, rng = os_t(1.1), np.random.default_rng(46)
    y = np.zeros(len(t))
    for k, g, f in ((0.0, 0.8, 1.0), (0.13, 0.9, 1.12), (0.27, 1.0, 1.26)):
        z = os_t(0.35)
        wloz(y, metal(z, rng, ((1850, 1.0, 0.035), (3120, 0.7, 0.028), (5230, 0.5, 0.02)), f) + 0.7 * pasmo(rng.normal(0, 1, len(z)), 1200, 6000) * np.exp(-z / 0.006), k, g)
        wloz(y, 0.35 * pasmo(rng.normal(0, 1, len(z)), 2200, 7000) * np.exp(-((z - 0.05) / 0.03) ** 2), k, g)
    wloz(y, metal(os_t(0.7), rng, ((3520, 0.5, 0.22), (5280, 0.25, 0.12))), 0.30, 0.5)
    return poglos(y, 0.7, 6000, 0.14)


def tyk(i):
    """Licznik dni: papierowe pstryknięcie, z każdym rokiem o włos wyżej."""
    t, rng = os_t(0.05), np.random.default_rng(300 + i)
    return pasmo(rng.normal(0, 1, len(t)), 1400, 7000) * np.exp(-t / 0.005) + 0.5 * np.sin(PI2 * (900 + 16 * i) * t) * np.exp(-t / 0.008)


def licznik():
    a = T["licznik"][0]
    y = np.zeros(int((T["licznik"][1] - a + 0.6) * SR))
    for i, q in enumerate(tykniecia()):
        wloz(y, tyk(i), q - a, 0.55 + 0.013 * i)
    return poglos(y, 0.4, 6000, 0.10)


def garnek():
    """Głowa kota w garnku: jedno puste „bong”."""
    t, rng = os_t(1.2), np.random.default_rng(51)
    return poglos(metal(t, rng, ((412, 1.0, 0.24), (655, 0.7, 0.18), (1090, 0.5, 0.12), (1710, 0.35, 0.08), (2480, 0.2, 0.05))) + 0.6 * pasmo(rng.normal(0, 1, len(t)), 600, 3000) * np.exp(-t / 0.006), 0.6, 3600, 0.12)


# ------------------------------------------------------------------ las za progiem
def palec():
    """Kamienny palec ostrożnie dotyka futra: ciche tarcie kamienia i miękkie „puf”."""
    t, rng = os_t(0.8), np.random.default_rng(55)
    y = 0.55 * kamien(0.8, lambda u: np.clip(1 - u / 0.35, 0, 1), 56, 120, 800)
    y += 1.4 * slizg(t, 120, 55, 0.10) * np.exp(-t / 0.09) + 0.35 * pasmo(rng.normal(0, 1, len(t)), 200, 1200) * np.exp(-t / 0.03)
    return poglos(y, 0.8, 1600, 0.14)


def mokry(i):
    """Mokra łapa na mchu: „plask”, ciszej z każdym krokiem."""
    t, rng = os_t(0.22), np.random.default_rng(400 + i)
    y = pasmo(rng.normal(0, 1, len(t)), 300, 2600) * np.exp(-t / 0.020) + 0.8 * slizg(t, 190 + 14 * (i % 2), 90, 0.05) * np.exp(-t / 0.035)
    y += 0.5 * np.sin(PI2 * np.cumsum(700 + 1500 * np.clip((t - 0.05) / 0.05, 0, 1)) / SR) * np.exp(-((t - 0.075) / 0.018) ** 2)
    return poglos(y, 0.7, 2600, 0.12 + 0.06 * i)


def klapka():
    """Mała klapka dla kota kołysze się coraz krócej: skrzyp i klapnięcie, skrzyp i klapnięcie."""
    y, rng = np.zeros(int(2.1 * SR)), np.random.default_rng(61)
    k, odst, g = 0.0, 0.46, 1.0
    while k < 1.85 and g > 0.1:
        z = os_t(0.12)
        wloz(y, 1.2 * np.sin(PI2 * 300 * z) * np.exp(-z / 0.020) + 0.6 * np.sin(PI2 * 740 * z) * np.exp(-z / 0.010) + 0.7 * pasmo(rng.normal(0, 1, len(z)), 700, 3600) * np.exp(-z / 0.006), k, g)
        z = os_t(odst * 0.7)
        f = 95 + 55 * np.sin(np.pi * z / z[-1])
        pil = (np.diff(np.floor(np.cumsum(f) / SR), prepend=0) > 0).astype(float)
        wloz(y, (pasmo(pil, 900, 2100) * 5 + pasmo(pil, 2600, 4200) * 3) * np.sin(np.pi * z / z[-1]), k + odst * 0.15, 0.35 * g)
        k, odst, g = k + odst, odst * 0.86, g * 0.70
    return poglos(y, 0.9, 3800, 0.16)


def pochodne():
    for p in ("efekty", "muzyka"):
        os.makedirs(os.path.join(M, p, "s1e6"), exist_ok=True)
    zdania()
    for f, g in ((struna, 0.85), (sciany, 0.5), (kartka_spada, 0.6), (kartka_szelest, 0.7), (kartka_bierze, 0.5), (kartka_odwraca, 0.65), (wiazanie, 0.6), (krzeslo, 0.55),
                 (koc, 0.5), (luneta, 0.6), (licznik, 0.6), (garnek, 0.7), (palec, 0.8), (klapka, 0.7)):
        zapisz(E6 + "p_%s.wav" % f.__name__, f(), g)
    for i in range(6):
        zapisz(E6 + "p_mokry%d.wav" % i, mokry(i), 0.6)


def plan():
    s, brak = [], []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        if not os.path.exists(os.path.join(M, *plik.split("/"))):
            brak.append(plik)
            return
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    pod = dict(sciszaj_pod="lektor")
    for n, t in LEKTOR.items():
        d(G6 + n + ".wav", t, GLOS.get(n, 0), "lektor", wyrownaj="atak")
    smutek, groza, zach, poz = "muzyka/s1e1/smutek.mp3", "muzyka/s1e1/groza.mp3", "muzyka/s1e3/zachwyt.mp3", E1 + "pozytywka.wav"
    sub, serce, wiatr, las, wall = E1 + "sub.wav", E1 + "serce.wav", "efekty/zap1/wiatr.mp3", E3 + "p_las.wav", E6 + "p_sciany.wav"
    # 1: brzęk napiętej włóczki w pierwszej sekundzie, potem wnętrze otwiera się: papier, wiatr, szeroki akord
    d(E6 + "p_struna.wav", T["brzek"], 2)
    d(sub, T["brzek"], -5, wyrownaj="szczyt", przed=0.03, czas=1.2, wyjscie=0.8)
    d(wall, 0.05, -3, czas=8.7, wejscie=0.15, wyjscie=0.10, o_db=4, **pod)
    d(wiatr, 0.0, -7, czas=6.0, wejscie=0.2, wyjscie=1.3, o_db=3, **pod)              # nagranie wiatru ma 6 s: dalej druga porcja na zakładkę
    d(wiatr, 4.7, -7, czas=4.0, wejscie=1.3, wyjscie=0.1, o_db=3, **pod)
    d(zach, 0.35, -8, "muzyka", od=0.45, czas=3.95, wejscie=0.25, wyjscie=0.9, o_db=5, **pod)
    # 2: trzy rzeczy, trzy dźwięki
    d(E6 + "p_krzeslo.wav", T["krzeslo"] - 0.10, -4, o_db=2, **pod)
    d(E6 + "p_koc.wav", T["koc"] - 0.12, -4, o_db=2, **pod)
    d(E6 + "p_luneta.wav", T["luneta"], -2, o_db=2, **pod)
    d(smutek, 4.3, -13, "muzyka", od=5.6, czas=4.5, wejscie=0.8, wyjscie=0.6, o_db=3, **pod)
    d(E3 + "p_krok.wav", [T["zaglada"] - 0.25, T["zaglada"] + 0.05], -8, wyrownaj="szczyt", przed=0.03, czas=0.5, wyjscie=0.3)
    # 3: przez lunetę: szkło, ostrość wskakuje, pozytywka gra dwie nuty i ustępuje zdaniu
    d(sub, 8.72, -9, wyrownaj="szczyt", przed=0.02, czas=0.9, wyjscie=0.6)
    d(E1 + "p_oddech.wav", 8.75, -9, od=1.0, czas=1.2, wejscie=0.1, wyjscie=0.4)
    d(E6 + "p_luneta.wav", T["ostrosc"], -7, od=0.12, czas=0.6, wyjscie=0.3)
    d(poz, 9.30, -9, "muzyka", czas=2.75, wejscie=0.02, wyjscie=0.5, o_db=4, **pod)
    d(wiatr, 8.7, -12, czas=3.3, wejscie=0.1, wyjscie=0.2, o_db=2, **pod)
    # 4: licznik dni, papier i kołysanka, która rośnie; „nawet te wstydliwe” dostaje garnek
    d(wall, 12.0, -1, od=5.0, czas=6.6, wejscie=0.10, wyjscie=0.25, o_db=4, **pod)
    d(E6 + "p_licznik.wav", T["licznik"][0], -5, o_db=4, **pod)
    d(poz, 12.05, -8, "muzyka", od=2.0, czas=6.5, wejscie=0.10, wyjscie=0.7, o_db=3, **pod)
    d(smutek, 12.0, -10, "muzyka", od=17.2, czas=6.8, wejscie=1.6, wyjscie=0.9, o_db=4, **pod)
    d(E6 + "p_garnek.wav", T["garnek"], -3, o_db=3, **pod)
    d("efekty/zap1/mew2.mp3", T["wstyd"] + 0.12, -8, czas=0.7, wyjscie=0.25)
    # 5: kartka spada, slime zapala się i mówi głosem taty: najbliżej mikrofonu ze wszystkich odcinków
    d(E6 + "p_kartka_spada.wav", T["spada"], -4)
    d(E2 + "swiecenie.wav", T["zapala"] - 0.10, -12, czas=T["gasnie"] - T["zapala"] + 0.5, wejscie=0.25, wyjscie=0.8, o_db=4, **pod)
    d(wall, 18.6, -14, od=1.0, czas=5.3, wejscie=0.3, wyjscie=0.4, o_db=5, **pod)
    d(poz, 21.95, -13, "muzyka", od=8.55, czas=3.0, wejscie=0.3, wyjscie=0.02)
    # 6: siedem gwoździ; pozytywka urwana w pół nuty, zostaje sam papier
    d(E5 + "p_gwozdz3.wav", T["gwozdzie"], -7)
    d(wall, 23.9, -11, od=8.0, czas=5.0, wejscie=0.2, wyjscie=0.4, o_db=4, **pod)
    d(groza, 25.6, -17, "muzyka", od=2.0, czas=4.4, wejscie=2.0, wyjscie=0.05, o_db=2, **pod)
    d(E6 + "p_kartka_bierze.wav", T["tort"][0] - 0.05, -9)
    # 7: wdech, urwany krzyk, kamienny palec; ledwo słyszalny szelest tam, gdzie nikt nie patrzy
    d(E1 + "wdech.wav", T["wdech"], -3, wejscie=0.03)
    d(E6 + "p_palec.wav", T["palec"] - 0.02, -1)
    d(sub, T["palec"], -4, wyrownaj="szczyt", przed=0.03, czas=1.0, wyjscie=0.6)
    d(E3 + "pomruk.mp3", 30.5, -6, od=0.9, czas=4.6, wejscie=0.3, wyjscie=0.8, o_db=5, **pod)
    d(groza, 30.4, -15, "muzyka", od=9.0, czas=4.9, wejscie=0.8, wyjscie=0.4, o_db=3, **pod)
    d(E6 + "p_kartka_bierze.wav", T["kladzie"], -21, wyjscie=0.3)
    # 8: jeden szelest i nic więcej
    d(E6 + "p_kartka_szelest.wav", T["szelest"], 0)
    d(E1 + "p_oddech.wav", 35.9, -8, od=1.0, czas=1.0, wejscie=0.1, wyjscie=0.4)
    d(serce, 36.2, -9, czas=2.4, wejscie=0.4, wyjscie=0.1, o_db=2, **pod)
    # 9: serce; przed ostatnim zdaniem wszystko milknie
    d(E6 + "p_kartka_bierze.wav", T["bierze"], -5)
    d(serce, 38.75, -5, czas=T["rozumie"] - 0.55 - 38.75, wejscie=0.1, wyjscie=0.03, o_db=3, **pod)
    d(groza, 38.6, -16, "muzyka", od=14.0, czas=T["rozumie"] - 0.55 - 38.6, wejscie=0.8, wyjscie=0.03, o_db=2, **pod)
    d(sub, 43.75, -6, wyrownaj="szczyt", przed=0.05, czas=0.65, wyjscie=0.3)
    # 10: kartka się odwraca i trzy sekundy zupełnej ciszy
    d(E6 + "p_kartka_odwraca.wav", T["odwraca"] - 0.20, -3)
    # 11: łapki po mchu, mokre kroki gasną za bramą, gwizd kołysanki oddala się i milknie w pół nuty
    d(E3 + "p_lapka.wav", [round(T["wybiega"] - 0.12 + 0.15 * i, 3) for i in range(9)], -7)
    for i, q in enumerate(krople()):
        d(E6 + "p_mokry%d.wav" % i, q, -4 - 2.2 * i)
    d(E6 + "p_klapka.wav", T["klapka"], -2)
    d(E1 + "gwizd_zza_bramy_krotki.wav", T["gwizd"][0], -6, czas=T["gwizd"][1] - T["gwizd"][0], wejscie=0.05, wyjscie=0.03)
    d(las, 48.4, -10, czas=9.0, wejscie=0.3, wyjscie=0.3, o_db=3, **pod)
    # 12: bieg, szarpnięcie, jedenasty krok
    d(E3 + "p_lapka.wav", [round(T["bieg"] + 0.02 + 0.145 * i, 3) for i in range(6)], -5)
    d(E6 + "p_struna.wav", T["szarp"], 1, ton=2)
    d(sub, T["szarp"], -6, wyrownaj="szczyt", przed=0.03, czas=0.9, wyjscie=0.6)
    d(smutek, 53.1, -8, "muzyka", od=18.4, czas=6.3, wejscie=0.9, wyjscie=1.8, o_db=4, **pod)
    d(E6 + "p_wiazanie.wav", T["rozwiazuje"], -1)
    d(E3 + "p_lapka.wav", [round(T["puszcza"] + 0.16 + 0.12 * i, 3) for i in range(5)], -6)
    # 13: babcia zwija luźną włóczkę; kołysanka wraca i kończy się jeden dźwięk za wcześnie, ale ostatnia nuta wybrzmiewa
    d(wiatr, 57.4, -6, czas=6.0, wejscie=0.3, wyjscie=1.3, o_db=3, **pod)
    d(wiatr, 62.1, -6, czas=KONIEC - 62.1, wejscie=1.3, wyjscie=0.15, o_db=3, **pod)
    d(E4 + "p_zip.wav", [57.62, 58.05, 58.46], -8, czas=0.40, wyjscie=0.12)
    d(E6 + "p_kartka_bierze.wav", T["kartka"], -5)
    d(poz, 59.6, -8, "muzyka", czas=KONIEC - 59.6 - 0.02, wejscie=0.05, wyjscie=0.45, o_db=4, **pod)
    d(sub, KONIEC + 0.05, -3, wyrownaj="szczyt", przed=0.05, czas=1.3, wyjscie=0.9)
    if brak:
        print("BRAK (pominięte):", ", ".join(sorted(set(brak))))
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--bez-efektow" not in sys.argv:
        pochodne()
    p = os.path.join(M, "scenariusze", "s1e6_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie",
                             "muzyka/s1e6/sciezka.wav", "--stemy", "--wykres", os.path.join(M, "muzyka", "s1e6", "sciezka.png")]).returncode)
