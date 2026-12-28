#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa odcinka 5: efekty policzone na miejscu (bez kredytów), plan i miks (tools/marketing/sciezka.py). Media poza repozytorium.

    python -B swiat/serial_film/dzwiek5.py            # -> <marketing>/muzyka/s1e5/sciezka.wav + wykres
Nowe w tym odcinku: kuźnia, bęben rzadkości ze złotym chórem, kamienna dłoń, upadek olbrzyma, pękająca skorupa, muchomory.
Reszta wraca z odcinków 1–4 (świerszcz, „pik”, maszyna do szycia, fioletowe buczenie, pozytywka, „Be gentle.”).
Brakujące głosy są pomijane i wypisane na końcu, więc ścieżkę można sprawdzać przed ich nagraniem.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy import signal

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasy5 import CZAS, KONIEC, LEKTOR, STAPNIECIA, T, UJECIA, beben_pole, tykniecia  # noqa: E402
from dzwiek2 import M, REPO, SR, poglos, zapisz  # noqa: E402

E1, E2, E3, E4, E5 = ("efekty/s1e%d/" % n for n in (1, 2, 3, 4, 5))
G3, G5 = "lektor/s1e3/", "lektor/s1e5/"
GLOS = {"n01a": 0, "c01a": 2.5, "babcia_1": -0.5, "babcia_2": 0, "babcia_3": 0, "babcia_4": 0.5, "n02a": 0, "c02a": 1, "kowal": 1, "n03a": 1.5, "n04a": 0,
        "n05a": 0, "ojcieca": 5, "n06a": 2, "s2": 5.5, "n07a": 1, "c03a": 3}
PI2 = 2 * np.pi


def os_t(s):
    return np.arange(int(s * SR)) / SR


def pasmo(x, lo, hi, rzad=2):
    if lo <= 0:
        b = signal.butter(rzad, hi, "lowpass", fs=SR, output="sos")
    else:
        b = signal.butter(rzad, [lo, min(hi, SR * 0.49)], "bandpass", fs=SR, output="sos")
    return signal.sosfilt(b, x)


def slizg(t, f0, f1, dl):
    return np.sin(PI2 * np.cumsum(f0 * (f1 / f0) ** np.clip(t / dl, 0, 1)) / SR)


def wloz(y, x, kiedy, sila=1.0):
    i = int(kiedy * SR)
    if 0 <= i < len(y):
        x = x[:len(y) - i]
        y[i:i + len(x)] += x * sila


def metal(t, rng, skladowe, ton=1.0):
    """Suma nieharmonicznych tonów (częstotliwość, siła, zanik)."""
    y = np.zeros(len(t))
    for f, w, tau in skladowe:
        y += w * np.sin(PI2 * f * ton * t + rng.uniform(0, 6.28)) * np.exp(-t / tau)
    return y


# ------------------------------------------------------------------ kuźnia
def kowadlo(nr):
    """Młot w kowadło z rozżarzoną deską: ciężki stuk, krótki dzwon i strzelające iskry."""
    t, rng = os_t(1.3), np.random.default_rng(50 + nr)
    y = 0.42 * metal(t, rng, ((1240, 1.0, 0.30), (2010, 0.55, 0.24), (3130, 0.8, 0.20), (4480, 0.5, 0.13), (6150, 0.35, 0.09), (8020, 0.2, 0.06)), (1.0, 1.035, 0.965)[nr])
    y += 1.6 * slizg(t, 175, 58, 0.10) * np.exp(-t / 0.075) * np.minimum(1, t / 0.002)
    y += 1.2 * pasmo(rng.normal(0, 1, len(t)), 900, 5200) * np.exp(-t / 0.011)
    for k in rng.exponential(0.16, 46) + 0.012:                                    # iskry
        if k < 0.9:
            u = os_t(0.012)
            wloz(y, np.sin(PI2 * rng.uniform(4500, 11000) * u) * np.exp(-u / 0.0022), k, rng.uniform(0.04, 0.22) * np.exp(-k / 0.45))
    return poglos(y, 1.1, 3600, 0.20, 5 + nr)


def zar():
    """Deska wyjęta z ognia: podmuch i skwierczenie."""
    t, rng = os_t(1.6), np.random.default_rng(54)
    sz = rng.normal(0, 1, len(t))
    y = 0.9 * pasmo(sz, 180, 900) * np.exp(-((t - 0.16) / 0.13) ** 2)
    y += 0.34 * pasmo(sz, 3200, 9500) * np.minimum(1, t / 0.08) * np.exp(-t / 0.55) * (0.6 + 0.4 * pasmo(rng.normal(0, 1, len(t)), 0, 22) * 14).clip(0.1, 1.6)
    for k in rng.uniform(0.05, 1.3, 40):
        u = os_t(0.02)
        wloz(y, pasmo(rng.normal(0, 1, len(u)), 1500, 7000) * np.exp(-u / 0.004), k, rng.uniform(0.1, 0.6) * np.exp(-k / 0.7))
    return y


def gwozdz(nr):
    """Mały gwóźdź spada na stal: trzy coraz cichsze brzęknięcia; czwarty (po przerwie) jest niższy i pojedynczy."""
    t, rng = os_t(0.7), np.random.default_rng(60 + nr)
    ton = (1.0, 1.09, 0.95, 0.74)[nr]
    x = metal(t, rng, ((2900, 1.0, 0.15), (4720, 0.8, 0.10), (6910, 0.55, 0.06), (9300, 0.3, 0.04)), ton)
    y = np.zeros(len(t))
    for k, g in ((0, 1.0),) if nr == 3 else ((0, 1.0), (0.105 + 0.01 * nr, 0.42), (0.175 + 0.012 * nr, 0.2)):
        wloz(y, x, k, g)
    return poglos(y, 0.9, 6000, 0.12)


def zegar(s=9.0):
    """Zegar w izbie: tik, tak; cicho, bo druty babci milczą."""
    y, rng = np.zeros(int(s * SR)), np.random.default_rng(66)
    u = os_t(0.12)
    for i in range(int(s / 0.5)):
        f = (640, 505)[i % 2]
        wloz(y, 0.8 * pasmo(rng.normal(0, 1, len(u)), 1900, 5200) * np.exp(-u / 0.0035) + np.sin(PI2 * f * u) * np.exp(-u / 0.016) * 0.55
             + np.sin(PI2 * f * 2.7 * u) * np.exp(-u / 0.008) * 0.3, 0.24 + 0.5 * i, 1.0 - 0.12 * (i % 2))
    return poglos(y, 0.6, 3200, 0.16)


# ------------------------------------------------------------------ bęben rzadkości
B0 = T["beben"]


def beben():
    """Skórzany język przeskakuje po kołkach: przy szybkim obrocie terkot, przy wolnym pojedyncze, coraz cięższe tyknięcia."""
    y, rng = np.zeros(int((T["tik"] + 0.75 - B0) * SR)), np.random.default_rng(70)
    t = os_t(len(y) / SR)
    pole = np.interp(t, t[::240], [beben_pole(B0 + q) for q in t[::240]])
    v = np.clip(np.gradient(pole) * SR, 0, None)                                   # pola na sekundę
    y += pasmo(rng.normal(0, 1, len(t)), 0, 210) * np.clip(v / 22, 0, 1) ** 0.8 * 1.5
    y += pasmo(rng.normal(0, 1, len(t)), 320, 1000) * np.clip(v / 26, 0, 1) ** 1.3 * 0.35
    pop = B0 - 0.05
    for q in [x for x in tykniecia() if x >= B0]:
        d = min(0.45, q - pop)
        pop = q
        ost = q > T["tik"]
        u = os_t(0.30)
        s = min(1.0, 0.30 + 1.9 * d)
        x = 0.9 * pasmo(rng.normal(0, 1, len(u)), 1000, 5600) * np.exp(-u / 0.0045)
        x += np.sin(PI2 * rng.uniform(1080, 1160) * u) * np.exp(-u / 0.010) * 0.7
        x += np.sin(PI2 * 418 * u) * np.exp(-u / (0.012 + 0.05 * d)) * (0.4 + 1.1 * d)
        x += slizg(u, 230, 120, 0.05) * np.exp(-u / 0.05) * (2.6 * d)
        if ost:                                                                    # jedno za dużo: suche, niskie „klak”
            x = 1.1 * x + 1.4 * slizg(u, 190, 74, 0.07) * np.exp(-u / 0.06) + 0.8 * pasmo(rng.normal(0, 1, len(u)), 500, 2200) * np.exp(-u / 0.013)
            s = 1.5
        wloz(y, x, q - B0, s)
    # oś skrzypi, gdy bęben ledwo pełznie po LEGENDARY
    a, b = T["chwieje"] - B0, T["tik"] - B0
    u = np.clip((t - a) / (b - a), 0, 1)
    f = 300 + 190 * u + 26 * np.sin(PI2 * 3.1 * t)
    pil = (np.diff(np.floor(np.cumsum(f / 7.0) / SR), prepend=0) > 0).astype(float)
    y += (pasmo(pil, 700, 1500) + 0.6 * pasmo(pil, 2100, 3400)) * 7.0 * np.sin(np.pi * u) ** 0.7 * (0.3 + 0.7 * u)
    return poglos(y, 0.7, 4200, 0.13)


Z0 = T["zloto"] - 0.15


def zloto():
    """Złoty chór rośnie razem ze światłem na twarzy kota, a po ostatnim tyknięciu schodzi z niego powietrze."""
    dl, koniec = T["tik"] - Z0, 0.42
    n = int((dl + 0.1) * SR)
    t, rng = np.arange(n) / SR, np.random.default_rng(74)
    u = np.clip(t / dl, 0, 1)
    y = np.zeros((n, 2))
    for f0, od in ((116.54, 0), (233.08, 0), (293.66, 0), (349.23, 0), (466.16, 0.25), (587.33, 0.45), (698.46, 0.6), (932.33, 0.8)):
        for g in range(3):
            c = f0 * 2 ** (rng.uniform(-7, 7) / 1200)
            fi = PI2 * np.cumsum(c * (1 + 0.0055 * np.sin(PI2 * rng.uniform(4.8, 5.8) * t + rng.uniform(0, 6)))) / SR + rng.uniform(0, 6)
            x = np.zeros(n)
            for h in range(1, 19):
                f = h * c
                if f > 6500:
                    break
                x += np.sin(h * fi) / h * sum(w / (1 + ((f - fo) / bw) ** 2) for fo, bw, w in ((720, 110, 1.0), (1120, 130, 0.8), (2500, 220, 0.42), (3400, 300, 0.22)))
            x *= np.clip((u - od) / 0.25, 0, 1) if od else 1
            p = rng.uniform(0.2, 0.8)
            y += x[:, None] * np.array([1 - p, p])
    y /= np.abs(y).max()
    dz = os_t(0.7)                                                                 # dzwonki: iskierki złota, coraz gęściej
    k = 0.15
    while k < dl - 0.05:
        f = rng.choice((932.33, 1174.66, 1396.91, 1864.66, 2349.32, 2793.83))
        p, x = rng.uniform(0.1, 0.9), (np.sin(PI2 * f * dz) + 0.4 * np.sin(PI2 * f * 2.76 * dz)) * np.exp(-dz / 0.17) * 0.16
        i = int(k * SR)
        m = min(len(x), n - i)
        y[i:i + m] += x[:m, None] * np.array([1 - p, p])
        k += 0.17 - 0.10 * k / dl
    y *= (0.10 + 0.90 * u ** 1.6)[:, None]
    # przebity balon: taśma zwalnia do zera, na wierzchu syk uciekającego powietrza
    m = int(koniec * SR)
    predk = np.linspace(1, 0.12, m) ** 1.5
    poz = np.minimum(int((dl - 0.30) * SR) + np.cumsum(predk), n - 1)              # czyta jeszcze raz ostatnie trzy dziesiąte sekundy
    og = np.stack([np.interp(poz, np.arange(n), y[:, c]) for c in (0, 1)], 1) * np.linspace(1, 0, m)[:, None] ** 1.3 * 0.8
    og += (pasmo(rng.normal(0, 1, m), 1200, 5200) * np.exp(-np.arange(m) / SR / 0.12) * 0.10)[:, None]
    y = y[:int(dl * SR)]
    y[-96:] *= np.linspace(1, 0.8, 96)[:, None]
    return np.concatenate([y, og])


# ------------------------------------------------------------------ plac: walka i upadek
def beb_daleki():
    t, rng = os_t(0.9), np.random.default_rng(80)
    return poglos(slizg(t, 96, 52, 0.16) * np.exp(-t / 0.24) + 0.25 * pasmo(rng.normal(0, 1, len(t)), 120, 500) * np.exp(-t / 0.03), 2.6, 620, 0.55)


def gong():
    """Dzwonek rundy: dwa szybkie uderzenia."""
    t, rng = os_t(1.7), np.random.default_rng(82)
    x = metal(t, rng, ((985, 1.0, 0.55), (992, 0.8, 0.5), (2010, 0.7, 0.36), (2655, 0.5, 0.24), (3890, 0.42, 0.15), (5230, 0.3, 0.09)))
    x += 0.7 * pasmo(rng.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t / 0.004)
    y = np.zeros(len(t))
    wloz(y, x, 0, 0.85)
    wloz(y, x, 0.19, 1.0)
    return poglos(y, 1.3, 5000, 0.16)


def kamien(s, sila, ziarno, lo=110, hi=950):
    """Kamień trze o kamień; `sila` = przebieg głośności (0–1)."""
    t, rng = os_t(s), np.random.default_rng(ziarno)
    sz = rng.normal(0, 1, len(t))
    ziarna = np.clip(pasmo(rng.normal(0, 1, len(t)), 6, 34) * 9, 0, 2.2)
    return (pasmo(sz, lo, hi) * (0.3 + ziarna) + 0.25 * pasmo(sz, 1800, 4200) * ziarna ** 2) * sila(t / s)


def dlon():
    """Wielka dłoń zamyka się na powietrzu: ciężki powiew, zgrzyt palców i głuche klapnięcie."""
    t, rng = os_t(1.1), np.random.default_rng(84)
    y = 1.3 * pasmo(rng.normal(0, 1, len(t)), 90, 620) * np.exp(-((t - 0.30) / 0.16) ** 2)
    y += 0.9 * kamien(1.1, lambda u: np.clip((u - 0.25) / 0.15, 0, 1) * np.clip((0.48 - u) / 0.05, 0, 1), 85)
    j = int(0.50 * SR)
    tt = t[:len(t) - j]
    y[j:] += 1.5 * slizg(tt, 130, 48, 0.09) * np.exp(-tt / 0.09) + 0.8 * pasmo(rng.normal(0, 1, len(tt)), 300, 1700) * np.exp(-tt / 0.02)
    return poglos(y, 1.2, 1700, 0.16)


def spada():
    """Ścięte drzewo: skrzypienie coraz gęstsze i niższe, wiatr rośnie i urywa się tuż przed uderzeniem."""
    dl = T["bum"] - T["pada"]
    t, rng = os_t(dl), np.random.default_rng(86)
    u = t / dl
    f = 9 + 40 * u ** 1.6 + 5 * np.sin(PI2 * 2.3 * t)
    pil = (np.diff(np.floor(np.cumsum(f) / SR), prepend=0) > 0).astype(float) * rng.uniform(0.6, 1.2, len(t))
    y = (pasmo(pil, 260, 620) * 16 + pasmo(pil, 900, 1700) * 8) * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 0.5
    w = rng.normal(0, 1, len(t))
    y += (pasmo(w, 120, 420) * (1 - u) + pasmo(w, 300, 1300) * u) * 1.5 * u ** 2.2
    return poglos(y, 0.8, 2600, 0.12)[:int((dl - 0.02) * SR)]


def bum():
    """Olbrzym ląduje na plecach: ziemia, echo, spadające kamyki i liście."""
    t, rng = os_t(2.6), np.random.default_rng(88)
    y = 2.2 * slizg(t, 78, 26, 0.42) * np.exp(-t / 0.42) * np.minimum(1, t / 0.004)
    y += 3.2 * pasmo(rng.normal(0, 1, len(t)), 0, 260) * np.exp(-t / 0.26)
    y += 1.0 * pasmo(rng.normal(0, 1, len(t)), 500, 2600) * np.exp(-t / 0.05)
    y += 0.22 * pasmo(rng.normal(0, 1, len(t)), 2500, 8000) * np.clip(t / 0.35, 0, 1) * np.exp(-t / 0.7)
    for k in rng.uniform(0.18, 1.6, 34):
        z = os_t(0.05)
        wloz(y, np.sin(PI2 * rng.uniform(500, 1900) * z) * np.exp(-z / 0.008), k, rng.uniform(0.05, 0.3) * np.exp(-k / 0.9))
    return poglos(np.tanh(1.2 * y), 1.9, 1300, 0.22)


def tok():
    """Deska w kamień: suche, malutkie „tok”."""
    t, rng = os_t(0.35), np.random.default_rng(90)
    return poglos(np.sin(PI2 * 335 * t) * np.exp(-t / 0.028) + 0.6 * np.sin(PI2 * 840 * t) * np.exp(-t / 0.014)
                  + 0.4 * pasmo(rng.normal(0, 1, len(t)), 700, 3000) * np.exp(-t / 0.004), 0.8, 3000, 0.10)


def kawalek():
    """Koniec deski odpada i stuka trzy razy o kamień."""
    t, rng = os_t(0.8), np.random.default_rng(91)
    y = 0.6 * pasmo(rng.normal(0, 1, len(t)), 900, 4200) * np.exp(-t / 0.018)       # trzask włókien
    for k, f, g in ((0.26, 520, 1.0), (0.40, 610, 0.55), (0.49, 660, 0.3)):
        z = os_t(0.12)
        wloz(y, np.sin(PI2 * f * z) * np.exp(-z / 0.02) + 0.4 * np.sin(PI2 * f * 2.4 * z) * np.exp(-z / 0.009), k, g)
    return poglos(y, 0.7, 3600, 0.10)


# ------------------------------------------------------------------ czar pęka
def skorupa():
    """Fioletowa skorupa: kilka coraz szybszych trzasków i drobne szkło, które spada i gaśnie."""
    t, rng = os_t(1.9), np.random.default_rng(92)
    y = np.zeros(len(t))
    for k, g in ((0.0, 0.5), (0.13, 0.45), (0.22, 0.6), (0.28, 0.7), (0.33, 1.0)):
        z = os_t(0.06)
        wloz(y, pasmo(rng.normal(0, 1, len(z)), 1400, 7500) * np.exp(-z / 0.007) + np.sin(PI2 * rng.uniform(1500, 2600) * z) * np.exp(-z / 0.010) * 0.6, k, g)
    for k in 0.33 + rng.exponential(0.30, 60):
        if k < 1.6:
            z = os_t(0.35)
            f = rng.uniform(2300, 8200) * (1 - 0.25 * (k - 0.33))
            wloz(y, np.sin(PI2 * f * z) * np.exp(-z / rng.uniform(0.02, 0.09)), k, rng.uniform(0.04, 0.24) * np.exp(-(k - 0.33) / 0.6))
    return poglos(y, 1.6, 7000, 0.24)


def zielony():
    """Zieleń wraca do oka: ciepły, cichy akord."""
    t = os_t(3.0)
    y = np.zeros((len(t), 2))
    for i, f in enumerate((233.08, 349.23, 466.16, 523.25, 587.33)):
        x = (np.sin(PI2 * f * t) + 0.3 * np.sin(PI2 * 2 * f * t + 1)) * np.clip((t - 0.12 * i) / 0.7, 0, 1) * np.clip((3.0 - t) / 1.2, 0, 1)
        x *= 1 + 0.12 * np.sin(PI2 * (0.7 + 0.13 * i) * t + i)
        y += x[:, None] * np.array([0.5 + 0.12 * (i - 2), 0.5 - 0.12 * (i - 2)])
    return y


def grzyb(i):
    """Muchomor zapala się: miękka pałeczka; siedem kolejnych nut prowadzi do drzwiczek (tonacja muzyki „zachwyt”)."""
    f = (466.16, 523.25, 587.33, 698.46, 783.99, 932.33, 1174.66)[i]
    t = os_t(1.5)
    y = (np.sin(PI2 * f * t) * np.exp(-t / 0.42) + 0.35 * np.sin(PI2 * 3.98 * f * t) * np.exp(-t / 0.06) + 0.25 * np.sin(PI2 * 2 * f * t) * np.exp(-t / 0.3)) * np.minimum(1, t / 0.004)
    return poglos(y, 1.8, 6000, 0.30, 7 + i)


def krok_olbrzyma(i):
    """Kamienna stopa siada w mchu: głuche uderzenie z głębi, krótki zgrzyt i szelest."""
    t, rng = os_t(1.0), np.random.default_rng(120 + i)
    y = 1.6 * slizg(t, (64, 58, 67, 55)[i], 30, 0.22) * np.exp(-t / 0.20) * np.minimum(1, t / 0.006)
    y += 1.5 * pasmo(rng.normal(0, 1, len(t)), 40, 240) * np.exp(-t / 0.10)
    y += 0.30 * kamien(1.0, lambda u: np.exp(-u / 0.10), 124 + i, 160, 900)
    y += 0.10 * pasmo(rng.normal(0, 1, len(t)), 2200, 7000) * np.clip(t / 0.05, 0, 1) * np.exp(-t / 0.22)
    return poglos(np.tanh(1.2 * y), 1.2, 1100, 0.16)


def drzwiczki():
    """Klamka puszcza i małe drzwiczki skrzypią same: skrzypienie rośnie, przystaje i rusza jeszcze raz, prosto w czerń."""
    dl = KONIEC - T["drzwi"]
    t, rng = os_t(dl), np.random.default_rng(97)
    u = t / dl
    sila = np.clip((u - 0.10) / 0.12, 0, 1) * (1 - 0.92 * np.exp(-((u - 0.56) / 0.045) ** 2)) * (0.55 + 0.45 * u)
    f = 34 + 52 * u ** 1.4 + 9 * np.sin(PI2 * 1.7 * t) + 14 * np.exp(-((u - 0.70) / 0.10) ** 2)
    pil = (np.diff(np.floor(np.cumsum(f * (0.25 + 0.75 * sila)) / SR), prepend=0) > 0).astype(float) * rng.uniform(0.55, 1.25, len(t))
    y = np.zeros(len(t))
    for fo, q, w in ((410, 9, 1.0), (735, 12, 0.9), (1280, 14, 0.75), (2150, 16, 0.4), (3300, 14, 0.18)):   # drewno i zawias
        b, a = signal.iirpeak(fo, q, fs=SR)
        y += w * signal.lfilter(b, a, pil) * fo ** 0.35
    y = y * sila * 3.0
    for k, fo, g in ((0.0, 1750, 0.9), (0.055, 1240, 1.0)):                        # zapadka
        z = os_t(0.05)
        wloz(y, (np.sin(PI2 * fo * z) * np.exp(-z / 0.006) + 0.7 * pasmo(rng.normal(0, 1, len(z)), 900, 5000) * np.exp(-z / 0.003)) * 0.16, k, g)
    return poglos(y, 1.1, 3400, 0.22)[:int((dl + 0.02) * SR)]


def pochodne():
    os.makedirs(os.path.join(M, "efekty", "s1e5"), exist_ok=True)
    os.makedirs(os.path.join(M, "muzyka", "s1e5"), exist_ok=True)
    for i in range(3):
        zapisz(E5 + "p_mlot%d.wav" % i, kowadlo(i), 0.85)
    for i in range(4):
        zapisz(E5 + "p_gwozdz%d.wav" % i, gwozdz(i), 0.5)
    for i in range(7):
        zapisz(E5 + "p_grzyb%d.wav" % i, grzyb(i), 0.5)
    for i in range(len(STAPNIECIA)):
        zapisz(E5 + "p_krok%d.wav" % i, krok_olbrzyma(i), 0.8)
    for f, g in ((zar, 0.6), (zegar, 0.4), (beben, 0.85), (zloto, 0.8), (beb_daleki, 0.7), (gong, 0.7), (dlon, 0.8), (spada, 0.8), (bum, 0.95), (tok, 0.6),
                 (kawalek, 0.6), (skorupa, 0.75), (zielony, 0.5), (drzwiczki, 0.6)):
        zapisz(E5 + "p_%s.wav" % f.__name__, f(), g)
    # kamienne palce zamykają się wokół kota i stają w pół ruchu na „gentle”
    dl = T["stop"] - T["garsc"]
    zapisz(E5 + "p_garsc.wav", poglos(kamien(dl, lambda u: (0.35 + 0.65 * u) * np.minimum(1, u / 0.06), 95), 0.8, 1500, 0.12)[:int(dl * SR)], 0.85)
    zapisz(E5 + "p_odklada.wav", poglos(np.concatenate([tok().mean(1)[:int(0.10 * SR)], tok().mean(1) * 0.5]), 0.6, 2400, 0.12), 0.4)


def plan():
    s, brak = [], []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        if not os.path.exists(os.path.join(M, *plik.split("/"))):
            brak.append(plik)
            return
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    pod = dict(sciszaj_pod="lektor")
    for n, t in LEKTOR.items():
        p = {"ojcieca": G3 + "ojcieca.wav", "s2": E3 + "p_s2.wav"}.get(n, G5 + n + ".wav")
        d(p, t, GLOS.get(n, 0), "lektor", wyrownaj="atak")
    smutek, groza, skr, zach, boss = "muzyka/s1e1/smutek.mp3", "muzyka/s1e1/groza.mp3", "muzyka/s1e2/skradanie.mp3", "muzyka/s1e3/zachwyt.mp3", "muzyka/s1e3/boss.mp3"
    druty, duma = "muzyka/s1e4/druty.mp3", "muzyka/s1e4/duma.mp3"
    sub, serce, ogien, wiatr, las = E1 + "sub.wav", E1 + "serce.wav", E1 + "ogien.wav", "efekty/zap1/wiatr.mp3", E3 + "p_las.wav"
    # 1: trzy uderzenia młota w pierwszej sekundzie, miecz z ognia, bohaterski akord dokładnie na uniesieniu
    for i, q in enumerate(T["mlot"]):
        d(E5 + "p_mlot%d.wav" % i, q, (-3, -2, 0)[i], o_db=5, **pod)
    d(sub, T["mlot"][2], -7, wyrownaj="szczyt", przed=0.03, czas=1.0, wyjscie=0.7, o_db=4, **pod)
    d(ogien, 0.0, 9, czas=6.0, wejscie=0.02, wyjscie=0.03, o_db=4, **pod)
    d(E5 + "p_zar.wav", T["wyciaga"] - 0.12, 0, o_db=5, **pod)
    d(duma, 1.15, -5, "muzyka", od=7.72 - (T["gora"] - 1.15), czas=5.97 - 1.15, wejscie=0.5, wyjscie=0.04, o_db=6, **pod)
    d(E3 + "szing.mp3", T["gora"], 3, wyrownaj="szczyt", przed=0.05, czas=1.4, wyjscie=0.9, o_db=6, **pod)
    # 2: świt w izbie; tyka zegar, włóczka szura przy każdym odmierzonym kroku
    d(E5 + "p_zegar.wav", 6.0, -4, czas=9.0, wejscie=0.02, wyjscie=0.25, o_db=2, **pod)
    d(ogien, 6.0, 2, czas=7.8, wejscie=0.3, wyjscie=0.8, o_db=2, **pod)
    d(ogien, 13.2, 2, czas=1.8, wejscie=0.6, wyjscie=0.05, o_db=2, **pod)
    d(E2 + "wiazanie.mp3", T["szarp"], -3, czas=1.3, wejscie=0.05, wyjscie=0.4, o_db=6, **pod)
    d(smutek, 9.9, -13, "muzyka", od=5.6, czas=5.0, wejscie=1.2, wyjscie=0.8, o_db=3, **pod)
    d(E4 + "p_zip.wav", list(T["mierz"]), -5, czas=0.40, wyjscie=0.12, o_db=4, **pod)
    d(E4 + "p_scieg.wav", T["supel"], -4, wyrownaj="szczyt", przed=0.02, o_db=4, **pod)
    # 3: kuźnia; pół deski ląduje na kowadle, potem gwoździe: trzy szybko, czwarty po namyśle
    d(ogien, 15.0, 9, czas=7.8, wejscie=0.03, wyjscie=0.8, o_db=3, **pod)
    d(skr, 15.0, -9, "muzyka", od=17.1, czas=4.0, wejscie=0.03, wyjscie=0.06, o_db=4, **pod)
    d(E3 + "plask.mp3", T["plask"], 3, wyrownaj="szczyt", przed=0.05)
    d(E2 + "deska_pad.mp3", T["plask"] + 0.05, -7, wyrownaj="szczyt", przed=0.04, czas=0.6, wyjscie=0.3)
    for i, q in enumerate(T["gwozdzie"]):
        d(E5 + "p_gwozdz%d.wav" % i, q, (-3, -3, -3, -1)[i])
    # 4: bęben rzadkości — najważniejszy dźwięk odcinka: terkot, tyknięcia, złoty chór i jedno tyknięcie za dużo
    d(E5 + "p_beben.wav", B0, 3)
    d(E5 + "p_zloto.wav", Z0, -2, "muzyka")
    d(sub, T["wraca"], -9, wyrownaj="szczyt", przed=0.03, czas=0.8, wyjscie=0.5)
    d(ogien, 22.4, 3, czas=7.1, wejscie=0.6, wyjscie=0.3, o_db=2, **pod)
    d(E3 + "p_swierszcz.wav", T["tik"] + 1.05, -13)
    # 5: sama kuźnia; żart niosą dwa zdania
    d(E1 + "p_oddech.wav", T["westchnal"] - 0.15, -6, od=1.2, czas=0.55, ton=6, wejscie=0.08, wyjscie=0.25)
    d(E3 + "p_krok.wav", T["rekawica"], 1, wyrownaj="szczyt", przed=0.03, czas=0.6, wyjscie=0.3)
    d(E5 + "p_beben.wav", T["tabliczka"], 4, od=T["tik"] - B0 - 0.02, czas=0.40, wyjscie=0.2)      # to samo tyknięcie, które przed chwilą zepsuło LEGENDARY
    # 6: plac o świcie, wiatr i daleki bęben
    d(wiatr, 29.45, 2, czas=8.8, wejscie=0.2, wyjscie=0.6, o_db=3, **pod)
    d(groza, 29.6, -12, "muzyka", od=14.0, czas=T["oko"] - 29.65, wejscie=0.6, wyjscie=0.04, o_db=4, **pod)
    d(E5 + "p_beb_daleki.wav", [29.75, 31.10, 32.45, 33.80], -7, o_db=3, **pod)
    # 7: fioletowe oko i dzwonek drugiej rundy
    d(sub, T["oko"], -1, wyrownaj="szczyt", przed=0.05)
    d(E4 + "p_fiolet.wav", T["oko"] - 0.05, -9, "muzyka", czas=2.75, wejscie=0.05, wyjscie=0.5)
    d(E3 + "pomruk.mp3", T["oko"], 1, od=0.9, czas=2.2, wejscie=0.1, wyjscie=0.8)
    d(E5 + "p_gong.wav", T["oko2"] + 0.10, -4)
    # 8: pętla z włóczki w rytmie maszyny do szycia, potem cisza, skrzypienie i BUM
    w0 = T["chwyt5"]
    d(E5 + "p_dlon.wav", w0 - 0.30, -1, o_db=3, **pod)
    d(druty, w0, -2, "muzyka", bpm=150, uderzenie=6, czas=T["szarp5"] - w0, wejscie=0.004, wyjscie=0.02, o_db=6, **pod)
    d(E4 + "p_maszyna.wav", w0 + 0.8, -8, czas=T["szarp5"] - w0 - 0.8, wejscie=0.05, wyjscie=0.01, o_db=4, **pod)
    d(E3 + "p_lapka.wav", [round(w0 + 0.75 + 0.15 * i, 3) for i in range(16)], -13)
    d(E4 + "zaciska.mp3", T["szarp5"], 3, wyrownaj="szczyt", przed=0.5, czas=0.7, wejscie=0.2, wyjscie=0.25)
    d(E5 + "p_spada.wav", T["pada"], -3, wejscie=0.05)
    d(E5 + "p_bum.wav", T["bum"], 1)
    d(sub, T["bum"], 0, wyrownaj="szczyt", przed=0.03)
    # 9: minus dwa; cisza i ten sam świerszcz co w odcinku 3
    d(las, 44.2, -17, czas=4.4, wejscie=0.5, wyjscie=0.4, o_db=2, **pod)
    d(E5 + "p_tok.wav", T["cios"], -1)
    d(E3 + "p_swierszcz.wav", list(T["swierszcz"]), -3)
    d(E5 + "p_kawalek.wav", T["odpada"] - 0.02, -5)
    # 10: kamienne palce i głos taty; na „gentle” wszystko staje, zostaje pozytywka
    d(sub, 48.42, -5, wyrownaj="szczyt", przed=0.03, czas=1.0, wyjscie=0.6)
    d(E3 + "pomruk.mp3", 48.4, 1, od=0.9, czas=T["stop"] - 48.4, wejscie=0.05, wyjscie=0.03, o_db=5, **pod)
    d(E5 + "p_garsc.wav", T["garsc"], -3, wyjscie=0.01, o_db=5, **pod)
    d(E2 + "swiecenie.wav", T["garsc"] + 0.15, -15, czas=3.6, wejscie=0.2, wyjscie=1.2, o_db=3, **pod)
    d(E1 + "pozytywka.wav", 50.95, -11, "muzyka", czas=3.5, wejscie=0.3, wyjscie=0.5, o_db=3, **pod)
    # 11: jeden palec. Buczy sam czar; pęka na krysztale i robi się naprawdę cicho
    d(E4 + "p_fiolet.wav", 54.35, -15, "muzyka", czas=T["skorupa"] + 0.33 - 54.35, wejscie=0.4, wyjscie=0.02)
    d(serce, 54.5, -4, czas=T["pik"] - 54.6, wejscie=0.2, wyjscie=0.1)
    d(E5 + "p_odklada.wav", T["odklada"], -6)
    d(E3 + "p_pik.wav", T["pik"], -6)
    d(E5 + "p_skorupa.wav", T["skorupa"], -3, wyjscie=1.2, o_db=8, **pod)                 # ustępuje głosowi Strażnika
    d(E5 + "p_zielony.wav", T["skorupa"] + 0.30, -15, "muzyka", czas=2.3, wyjscie=0.4, o_db=2, **pod)
    d("efekty/zap2/gra_awans.wav", 59.92, -8, czas=1.3, wyjscie=0.7, o_db=4, **pod)
    # 12: olbrzym wstaje, muzyka otwiera się szeroko, muchomory zapalają się po kolei aż do drzwiczek
    d(E3 + "korzen.mp3", T["wstaje"], -7, od=0.1, czas=2.2, ton=-2, wejscie=0.1, wyjscie=0.8, o_db=5, **pod)
    d(las, 57.9, -13, czas=12.1, wejscie=0.8, wyjscie=0.5, o_db=3, **pod)
    d(zach, 59.95, -4, "muzyka", od=0.45, czas=5.6, wejscie=0.05, wyjscie=0.3, o_db=5, **pod)
    for i, q in enumerate(STAPNIECIA):                                                   # dwa ciężkie kroki w bok, w tych samych chwilach co w obrazie
        d(E5 + "p_krok%d.wav" % i, q - 0.01, (-5, -9, -5, -8)[i], o_db=4, **pod)
    for i, q in enumerate(T["grzyby"]):
        d(E5 + "p_grzyb%d.wav" % i, q, -8 + 0.5 * i, o_db=3, **pod)
    # 13: jeden luźny krok; drzwiczki skrzypią same, zanim zapadnie czerń
    d(zach, 65.3, -11, "muzyka", od=5.80, czas=T["drzwi"] - 65.25, wejscie=0.25, wyjscie=0.5, o_db=3, **pod)
    d(E4 + "p_zip.wav", T["liczy"], -9, czas=0.40, ton=2, wyjscie=0.15)
    d(serce, 67.2, -6, czas=T["drzwi"] - 67.2, wejscie=0.2, wyjscie=0.05, o_db=3, **pod)
    d(E5 + "p_drzwiczki.wav", T["drzwi"], -3, wyjscie=0.02)
    d(sub, KONIEC + 0.05, -3, wyrownaj="szczyt", przed=0.05, czas=1.3, wyjscie=0.9)
    if brak:
        print("BRAK (pominięte):", ", ".join(sorted(set(brak))))
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], siatka=dict(od=w0, do=T["szarp5"], krok=0.4, grupa="muzyka"), sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--bez-efektow" not in sys.argv:
        pochodne()
    p = os.path.join(M, "scenariusze", "s1e5_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie",
                             "muzyka/s1e5/sciezka.wav", "--stemy", "--wykres", os.path.join(M, "muzyka", "s1e5", "sciezka.png")]).returncode)
