#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Własne efekty dźwiękowe serii „Day N of turning you into a cat” (policzone, bez kredytów i bez cudzych nagrań).

    python -B swiat/seria_kot/efekty.py [<folder>]      # domyślnie %LOCALAPPDATA%/BlockyCrycket/marketing/efekty/kot1

oblok (puf zamiany), wach (pociągnięcie nosem), glup (przełknięcie śliny), palce1–4 (pizzicato: kroki na palcach),
szsz („shhh” olbrzyma), bieg (drobne kroki czterech kotów, 2 s), krok (jeden krok kota), stopa (krok olbrzyma), hop (podskok),
blik (skok z lagiem), pop (kolor się wczytał), boing (włosy na złej głowie), swist (łapa w powietrze), skrzyp (obrót tabliczki),
chlap (ryba o ziemię), deszcz (deszcz ryb, 2,3 s — lądowania w tych samych chwilach co w scence, zob. RYBY).
WAV 48 kHz mono, szczyt −3 dB.
"""
import os
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
RNG = np.random.default_rng(20261227)


def czas(s):
    return np.arange(int(SR * s)) / SR


def szum(s):
    return RNG.standard_normal(int(SR * s))


def pasmo(x, od, do, rzad=2):
    if od <= 0:
        sos = signal.butter(rzad, do, "lowpass", fs=SR, output="sos")
    elif do >= SR / 2:
        sos = signal.butter(rzad, od, "highpass", fs=SR, output="sos")
    else:
        sos = signal.butter(rzad, [od, do], "bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def obw(t, atak, opad):
    """Narastanie liniowe i zanik wykładniczy."""
    return np.minimum(1, t / max(atak, 1e-4)) * np.exp(-np.maximum(0, t - atak) / opad)


def sweep(t, f0, f1, dl):
    f = f0 * (f1 / f0) ** np.clip(t / dl, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def struna(f, s, tlum=0.4, jasnosc=0.55, miejsce=0.13):
    """Szarpnięta struna (Karplus–Strong): `tlum` = czas zaniku, `miejsce` = gdzie szarpnięta (0–0,5 długości)."""
    n = int(SR * s)
    okres = SR / f
    N = int(okres)
    pob = pasmo(RNG.uniform(-1, 1, N * 4), 60, 1200 + 7000 * jasnosc)[-N:]
    k = max(1, int(N * miejsce))
    pob = pob - np.roll(pob, k)
    buf = np.concatenate([pob, np.zeros(2)])
    y = np.zeros(n)
    g = 10 ** (-3 * okres / SR / tlum / 2)
    a = okres - N                                  # ułamek okresu — strojenie
    poz = 0
    pop = 0.0
    for i in range(n):
        x0 = buf[poz]
        x1 = buf[(poz + 1) % N]
        y[i] = x0
        nowy = g * (0.5 * (x0 + x1))
        buf[poz] = (1 - a) * nowy + a * pop
        pop = nowy
        poz = (poz + 1) % N
    # pudło instrumentu
    return y + 0.5 * pasmo(y, 180, 420) + 0.25 * pasmo(y, 700, 1100)


def oblok():
    t = czas(1.0)
    nis = pasmo(szum(1.0), 0, 420) * obw(t, 0.006, 0.09) * 3.2
    sr_ = pasmo(szum(1.0), 380, 1900) * obw(t, 0.010, 0.13) * 1.3
    pow_ = pasmo(szum(1.0), 2200, 7800) * obw(t, 0.03, 0.22) * 0.34
    bas = sweep(t, 170, 62, 0.16) * obw(t, 0.004, 0.10) * 0.9
    y = nis + sr_ + pow_ + bas
    # drobne dzwonki magii, coraz wyżej
    for i, f in enumerate((1568, 2093, 2637, 3136, 4186)):
        t0 = 0.05 + 0.055 * i
        j = int(t0 * SR)
        tt = t[: len(t) - j]
        y[j:] += (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt / 0.16) * 0.16
    return y


def wach(sr_pasma=2300.0, dl=0.13):
    t = czas(dl + 0.05)
    x = szum(dl + 0.05)
    y = np.zeros_like(x)
    # wdech: pasmo idzie w górę
    for k in range(6):
        c = sr_pasma * (0.75 + 0.12 * k)
        w = np.exp(-((t / dl - (k + 0.5) / 6) / 0.16) ** 2)
        y += pasmo(x, c * 0.72, c * 1.35) * w
    y += 0.35 * pasmo(x, 320, 800) * np.exp(-((t / dl - 0.6) / 0.3) ** 2)
    return y * np.clip(t / 0.025, 0, 1) * np.clip((dl + 0.02 - t) / 0.03, 0, 1)


def glup():
    t = czas(0.42)
    a = sweep(t, 330, 118, 0.075) * np.exp(-((t - 0.045) / 0.034) ** 2)
    t2 = np.maximum(0, t - 0.12)
    b = sweep(t2, 128, 420, 0.085) * np.exp(-((t - 0.165) / 0.036) ** 2) * 1.15
    kl = pasmo(szum(0.42), 700, 2600) * np.exp(-((t - 0.118) / 0.008) ** 2) * 0.5
    y = a + b + kl
    return y + 0.35 * np.tanh(3 * y)


def palec(f, przed=None):
    y = struna(f, 0.7, tlum=0.34)
    y[: len(y)] += 0.35 * struna(f * 2, 0.7, tlum=0.2, jasnosc=0.4)
    if przed:                                      # krótka przednutka
        p = struna(przed, 0.5, tlum=0.16) * 0.6
        j = int(0.055 * SR)
        z = np.zeros(len(y) + j)
        z[: len(p)] += p
        z[j:] += y
        y = z
    return y


def szsz():
    t = czas(0.95)
    x = szum(0.95)
    ob = np.clip(t / 0.1, 0, 1) * np.clip((0.78 - t) / 0.22, 0, 1)
    y = pasmo(x, 1500, 5200) + 0.55 * pasmo(x, 2300, 3300) + 0.3 * pasmo(x, 300, 900)
    return y * ob * (1 + 0.12 * np.sin(2 * np.pi * 7 * t))


def bieg(s=2.0):
    """Cztery koty: kroki o różnej częstości i głośności (uciekający bliżej)."""
    y = np.zeros(int(SR * (s + 0.2)))

    def krok(gl, ton):
        t = czas(0.09)
        return (pasmo(szum(0.09), 90 * ton, 520 * ton) * np.exp(-t / 0.016) * 1.6
                + pasmo(szum(0.09), 1600, 5200) * np.exp(-t / 0.012) * 0.22) * gl
    for cz, faza, gl, ton in ((6.6, 0.0, 1.0, 1.25), (6.1, 0.05, 0.5, 1.0), (6.1, 0.12, 0.5, 0.92), (6.1, 0.02, 0.38, 1.1)):
        t0 = faza
        while t0 < s:
            k = krok(gl * RNG.uniform(0.75, 1.1), ton * RNG.uniform(0.92, 1.08))
            j = int(t0 * SR)
            y[j: j + len(k)] += k[: len(y) - j]
            t0 += 1 / cz + RNG.uniform(-0.008, 0.008)
    return y


def krok():
    """Jeden drobny krok kota po twardej ziemi."""
    t = czas(0.1)
    return (pasmo(szum(0.1), 140, 700) * np.exp(-t / 0.014) * 1.6 + pasmo(szum(0.1), 1800, 5200) * np.exp(-t / 0.010) * 0.25
            + sweep(t, 230, 120, 0.04) * np.exp(-t / 0.018) * 0.5)


def stopa():
    """Krok kamiennego olbrzyma: głuche uderzenie, drżenie ziemi, drobne kamyki."""
    t = czas(0.9)
    y = sweep(t, 118, 34, 0.17) * obw(t, 0.004, 0.17) * 1.5
    y += pasmo(szum(0.9), 0, 190) * obw(t, 0.006, 0.20) * 5.0
    y += pasmo(szum(0.9), 300, 1500) * obw(t, 0.003, 0.045) * 1.1
    for _ in range(14):                            # kamyki
        j = int(RNG.uniform(0.08, 0.6) * SR)
        tt = t[: len(t) - j]
        y[j:] += np.sin(2 * np.pi * RNG.uniform(900, 2600) * tt) * np.exp(-tt / 0.012) * RNG.uniform(0.03, 0.1)
    return np.tanh(1.3 * y)


def hop():
    """Kreskówkowy podskok: krótki gwizd w górę."""
    t = czas(0.24)
    f = 340 * (2.35 ** np.clip(t / 0.17, 0, 1))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return y * np.clip(t / 0.012, 0, 1) * np.clip((0.21 - t) / 0.06, 0, 1) + 0.12 * pasmo(szum(0.24), 900, 3000) * obw(t, 0.02, 0.05)


def blik():
    """Skok z lagiem: trzy krótkie piski o zgrubnym, cyfrowym brzmieniu."""
    y = np.zeros(int(SR * 0.15))
    for i, (f, dl) in enumerate(((2100, 0.03), (980, 0.026), (2850, 0.04))):
        t = czas(dl)
        k = np.sign(np.sin(2 * np.pi * f * t)) * 0.6 + 0.4 * RNG.uniform(-1, 1, len(t))
        k = np.repeat(k[::10], 10)[: len(t)]                    # mniej próbek i stopni = brzmienie „popsutego” dźwięku
        k = np.round(k * 3) / 3 * np.clip((dl - t) / 0.004, 0, 1) * np.clip(t / 0.001, 0, 1)
        j = int((0.0, 0.036, 0.068)[i] * SR)
        y[j: j + len(k)] += k * (0.9, 0.6, 0.75)[i]
    return pasmo(y, 250, 9000)


def pop():
    t = czas(0.16)
    y = sweep(t, 430, 1380, 0.045) * obw(t, 0.002, 0.026)
    return y + 0.3 * pasmo(szum(0.16), 1500, 6000) * obw(t, 0.001, 0.004) + 0.25 * np.sin(2 * np.pi * 2760 * t) * np.exp(-t / 0.05) * np.clip((t - 0.04) / 0.004, 0, 1)


def boing():
    """Sprężynka: ton drga coraz słabiej i powoli opada."""
    t = czas(0.62)
    f = 235 * (1 - 0.18 * t / 0.62) * (1 + 0.42 * np.exp(-t / 0.2) * np.sin(2 * np.pi * 14.5 * t + 0.6))
    fi = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(fi) + 0.55 * np.sin(2 * fi) + 0.4 * np.sin(3 * fi) + 0.2 * np.sin(5 * fi)
    return np.tanh(1.2 * y) * obw(t, 0.004, 0.17) + 0.5 * pasmo(szum(0.62), 600, 2600) * obw(t, 0.001, 0.008)


def swist(s=0.2):
    """Łapa machnęła i nie trafiła."""
    t = czas(s)
    x = szum(s)
    y = np.zeros_like(x)
    for k in range(7):
        c = 700 * 1.32 ** k
        y += pasmo(x, c * 0.8, c * 1.25) * np.exp(-((t / s - 0.16 - 0.1 * k) / 0.13) ** 2)
    return y * np.clip((s - t) / 0.03, 0, 1)


def skrzyp():
    """Drewniana tabliczka obraca się na słupku: powiew i suche skrzypnięcie, na końcu stuk."""
    t = czas(0.5)
    y = 0.5 * pasmo(szum(0.5), 350, 1500) * np.exp(-((t - 0.18) / 0.09) ** 2)
    f = 46 + 70 * np.exp(-((t - 0.2) / 0.1) ** 2)
    fi = np.cumsum(f) / SR
    imp = (np.diff(np.floor(fi), prepend=0) > 0).astype(float)
    y += 26.0 * (pasmo(imp, 620, 1250) + 0.5 * pasmo(imp, 1700, 2600)) * np.exp(-((t - 0.19) / 0.11) ** 2)
    tt = np.maximum(0, t - 0.34)
    y += (t >= 0.34) * (np.sin(2 * np.pi * 205 * tt) * np.exp(-tt / 0.03) * 0.55 + np.sin(2 * np.pi * 540 * tt) * np.exp(-tt / 0.014) * 0.3)
    return y


def chlap():
    """Mokra ryba uderza o coś twardego."""
    t = czas(0.26)
    y = pasmo(szum(0.26), 480, 2400) * obw(t, 0.002, 0.02) * 1.6
    y += sweep(t, 230, 92, 0.07) * obw(t, 0.003, 0.045) * 1.1
    tt = np.maximum(0, t - 0.075)                                # ogon klapie drugi raz, ciszej
    y += (t >= 0.075) * (pasmo(szum(0.26), 900, 3600) * np.exp(-tt / 0.014) * 0.5 + np.sin(2 * np.pi * 150 * tt) * np.exp(-tt / 0.02) * 0.25)
    return y


# chwile lądowania ryb w scence „robux beggar” (UjeciaKot2, U.p2): ile ryb, od, do (sekundy scenki), wykładnik zagęszczania
RYBY = (140, 2.4, 4.35, 0.72)


def deszcz():
    ile, od, do, w = RYBY
    y = np.zeros(int(SR * (do - od + 0.4)))
    wzory = [chlap() for _ in range(6)]
    for i in range(1, ile + 1):
        k = wzory[i % 6]
        n = RNG.uniform(0.78, 1.35)                              # inna wysokość każdej ryby
        k = np.interp(np.arange(0, len(k) - 1, n), np.arange(len(k)), k)
        u = (i - 0.5) / ile
        j = int((do - od) * u ** w * SR)
        # co czwartą rybę słychać osobno, reszta to tło (inaczej robi się z tego jednostajny szum); wyższy kopiec = miękcej
        k = k * (RNG.uniform(0.7, 1.0) if i % 4 == 1 else RNG.uniform(0.06, 0.16)) * (1 - 0.4 * u)
        y[j: j + len(k)] += k[: len(y) - j]
    return np.tanh(1.2 * y / np.max(np.abs(y)))


def zapis(folder, nazwa, y):
    y = np.asarray(y, dtype=np.float64)
    y = y / (np.max(np.abs(y)) + 1e-9) * 10 ** (-3 / 20)
    k = int(0.004 * SR)
    y[-k:] *= np.linspace(1, 0, k)
    wavfile.write(os.path.join(folder, nazwa + ".wav"), SR, (y * 32767).astype(np.int16))
    print("%-10s %.2f s" % (nazwa, len(y) / SR))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing",
                                                          "efekty", "kot1")
    os.makedirs(f, exist_ok=True)
    zapis(f, "oblok", oblok())
    for i, c in enumerate((2300, 2000, 2700)):
        zapis(f, "wach%d" % (i + 1), wach(c))
    zapis(f, "glup", glup())
    # skradanie: tercja zmniejszona w górę, każdy krok z przednutką
    for i, (n, p) in enumerate(((146.83, 138.59), (174.61, 164.81), (207.65, 196.0), (246.94, 233.08))):
        zapis(f, "palce%d" % (i + 1), palec(n, p))
    zapis(f, "szsz", szsz())
    zapis(f, "bieg", bieg())
    zapis(f, "krok", krok())
    zapis(f, "stopa", stopa())
    zapis(f, "hop", hop())
    # film 2 (dopisane na końcu, żeby losowe szczegóły poprzednich dźwięków się nie zmieniły)
    for n in (blik, pop, boing, swist, skrzyp, chlap, deszcz):
        zapis(f, n.__name__, n())
    return 0


if __name__ == "__main__":
    sys.exit(main())
