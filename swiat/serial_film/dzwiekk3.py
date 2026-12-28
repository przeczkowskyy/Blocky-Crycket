#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka krótkiego filmu „They waved back” (czasyk3.py): same efekty bez melodii i bez strojonych dźwięków, bo piosenkę z trendu dodaje człowiek w aplikacji.

    python -B swiat/serial_film/dzwiekk3.py                       # -> <marketing>/muzyka/k3/sciezka.wav + wykres
    python -B swiat/serial_film/dzwiekk3.py --muzyka <plik> --od 117.9   # -> sciezka_muz.wav: wersja do odsłuchu z piosenką od podanej sekundy utworu

Laser i jego wystrzał, lot kamery, łopot peleryny, rozsypywanie się mieszkańców, rozpad planety i stukanie klocków są liczone tutaj; reszta z biblioteki efektów serialu."""
import json
import os
import subprocess
import sys

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasyk3 import CZAS, T, UJECIA  # noqa: E402
from dzwiek2 import M, REPO, SR, zapisz  # noqa: E402

E1, E2, E4, E5, EK, K1, Z2 = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e4/", "efekty/s1e5/", "efekty/k3/", "efekty/kot1/", "efekty/zap2/"
MUZ = sys.argv[sys.argv.index("--muzyka") + 1] if "--muzyka" in sys.argv else None
OD = float(sys.argv[sys.argv.index("--od") + 1]) if "--od" in sys.argv else 0.0
CICHO = -7 if MUZ else 0                                                               # pod piosenką efekty są tłem
P = [u[1] for u in UJECIA] + [CZAS]                                                    # początki ujęć 0..9 i koniec


def _dolny(s, f):
    """Dwa filtry dolnoprzepustowe o zmiennej częstotliwości f [Hz] (tablica)."""
    k = np.minimum(1.0, f / SR * 2 * np.pi)
    z = a = 0.0
    o = np.empty(len(s))
    for i in range(len(s)):
        z += k[i] * (s[i] - z)
        a += k[i] * (z - a)
        o[i] = a
    return o


def _szum(n, z):
    return np.random.default_rng(z).normal(0, 1, n)


def pochodne():
    os.makedirs(os.path.join(M, EK), exist_ok=True)
    # laser: niski prąd z dudnieniem dwóch bliskich tonów, na wierzchu skwierczenie
    n = int(8.0 * SR)
    t = np.arange(n) / SR
    y = []
    for kan in (0, 1):
        x = sum(a * np.sign(np.sin(2 * np.pi * f * t + kan * 0.4)) for f, a in ((55.0, 0.30), (55.7, 0.26), (110.6, 0.10)))
        x = _dolny(x, np.full(n, 420.0) * (1 + 0.25 * np.sin(2 * np.pi * 3.1 * t)))
        s = _szum(n, 3 + kan)
        s = s - _dolny(s, np.full(n, 2600.0))
        isk = _dolny(np.abs(_szum(n, 9 + kan)) ** 6, np.full(n, 26.0))
        x = x + 0.055 * s * (0.35 + 0.9 * isk / isk.max())
        y.append(x)
    zapisz(EK + "p_laser.wav", np.stack(y, 1), 0.6)
    # lot kamery: szum, którego pasmo rośnie i opada razem z prędkością (odlot i zoom do nich jednym ruchem; na końcu spokojny odjazd)
    for nazwa, ile, gora in (("p_lot", T["przylot"] - T["odlot"] + 0.5, 14), ("p_odjazd", CZAS - T["odjazd"], 5)):
        n = int(ile * SR)
        v = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
        f = np.exp(np.log(90) + v * np.log(gora))
        zapisz(EK + nazwa + ".wav", np.stack([_dolny(_szum(n, 20 + k), f) / np.sqrt(f) * (0.10 + 0.90 * v) for k in (0, 1)], 1), 0.7)
    # działo się ładuje (buczenie rośnie i się otwiera), potem strzela: trzask, opadający ton, głęboki dół
    n = int((T["strzal"] - P[1]) * SR)
    v = np.linspace(0, 1, n)
    fi = 2 * np.pi * np.cumsum(62 * np.exp(v ** 1.5 * np.log(5.2))) / SR
    x = sum(a_ * np.sign(np.sin(fi * k)) for k, a_ in ((1.0, 0.5), (1.012, 0.4), (2.01, 0.2)))
    zapisz(EK + "p_ladowanie.wav", _dolny(x, 160 * np.exp(v * np.log(18))) * v ** 1.6 * np.clip((1 - v) / 0.02, 0, 1), 0.6)
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    ton = np.sin(2 * np.pi * np.cumsum(150 + 1500 * np.exp(-t / 0.055)) / SR) * np.exp(-t / 0.14)
    dol = np.sin(2 * np.pi * np.cumsum(36 + 95 * np.exp(-t / 0.09)) / SR) * np.exp(-t / 0.55)
    zapisz(EK + "p_wystrzal.wav", np.stack([(0.35 * ton + 1.0 * dol + 1.6 * _dolny(_szum(n, 80 + k), 160 + 5200 * np.exp(-t / 0.10)) * np.exp(-t / 0.28)) * np.clip(t / 0.002, 0, 1) for k in (0, 1)], 1), 0.85)
    # głosy kotów z jednego nagrania: osobne pliki, równa głośność
    for nazwa, plik, cz in (("krzyk", "krzyk.mp3", ((1.20, 2.12), (4.60, 5.52), (6.10, 7.12), (7.80, 8.88))), ("czesc", "czesc.mp3", ((0, 0), (0, 0), (0, 0), (2.75, 3.36), (3.50, 4.06)))):
        w = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(M, EK, plik), "-af", "highpass=f=260,afftdn=nr=14:nf=-50", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        w = np.frombuffer(w, np.float32)
        for i, (od, do) in enumerate(cz):
            if do <= od:                                                               # za wysokie piski, zostają w nagraniu
                continue
            x = w[int(od * SR):int(do * SR)].astype(float)
            g = np.minimum(1, np.minimum(np.arange(len(x)) / (0.012 * SR), np.arange(len(x))[::-1] / (0.08 * SR)))
            zapisz(EK + "p_%s%d.wav" % (nazwa, i), x * g, 0.7)
    # łopot peleryny: krótkie miękkie uderzenia materiału o zmiennym odstępie
    n = int(2.9 * SR)
    t = np.arange(n) / SR
    o, q, c = np.zeros(n), np.random.default_rng(5), 0.05
    while c < 2.8:
        o += np.exp(-np.maximum(0, t - c) / 0.045) * np.clip((t - c) / 0.012, 0, 1) * q.uniform(0.5, 1.0)
        c += q.uniform(0.10, 0.17)
    zapisz(EK + "p_lopot.wav", np.stack([_dolny(_szum(n, 30 + k), np.full(n, 900.0)) * o for k in (0, 1)], 1), 0.6)
    # mieszkańcy rozsypują się: tysiące lekkich ziarenek jak suchy śnieg, unoszą się i cichną
    n = int(2.3 * SR)
    y, q = np.zeros((n, 2)), np.random.default_rng(11)
    m = int(0.03 * SR)
    tt = np.arange(m) / SR
    for _ in range(900):
        u = np.clip(q.beta(1.9, 2.8), 0, 0.98)
        x = q.normal(0, 1, m)
        x = (x - _dolny(x, np.full(m, 2400.0 + 2600 * u))) * np.exp(-tt / q.uniform(0.002, 0.007))
        pan = q.uniform(0.2, 0.8)
        c = int(u * (n - m))
        y[c:c + m] += (x / (np.abs(x).max() + 1e-9) * q.uniform(0.2, 1.0) * (1 - 0.6 * u))[:, None] * np.array([1 - pan, pan])
    v = np.sin(np.pi * np.linspace(0, 1, n) ** 0.75) ** 1.3
    pow_ = np.stack([_szum(n, 60 + k) for k in (0, 1)], 1)
    pow_ = np.stack([_dolny(pow_[:, k], 700 + 2600 * np.linspace(0, 1, n)) for k in (0, 1)], 1) * v[:, None]
    zapisz(EK + "p_rozpad.wav", y / (np.abs(y).max() + 1e-9) + 0.9 * pow_ / (np.abs(pow_).max() + 1e-9), 0.6)
    # łuna rośnie: głęboki szum, którego pasmo otwiera się aż do błysku
    n = int((T["bialo"] - P[7] + 0.25) * SR)
    v = np.linspace(0, 1, n) ** 2.2
    f = 90 * np.exp(v * np.log(26))
    zapisz(EK + "p_luna.wav", np.stack([_dolny(_szum(n, 70 + k), f) / np.sqrt(f) * (0.05 + 0.95 * v) for k in (0, 1)], 1), 0.7)
    # planeta pęka: wdech, potem miękkie głębokie „wuum” z długim ogonem
    n = int(3.4 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(34 + 40 * np.exp(-t / 0.28)) / SR) * np.exp(-t / 0.85) * np.clip(t / 0.02, 0, 1)
    f = 120 + 1500 * np.exp(-t / 0.30)
    zapisz(EK + "p_wuum.wav", np.stack([0.9 * x + 2.4 * _dolny(_szum(n, 40 + k), f) * np.exp(-t / 0.75) * np.clip(t / 0.03, 0, 1) for k in (0, 1)], 1), 0.8)
    # klocki trącają się nawzajem: setki cichych stuknięć, gęstnieją i milkną
    n = int(2.95 * SR)
    y, q = np.zeros((n, 2)), np.random.default_rng(7)
    m = int(0.05 * SR)
    tt = np.arange(m) / SR
    for _ in range(420):
        c = np.clip(q.beta(3.2, 2.2), 0, 0.985) * (n - m)
        s = q.normal(0, 1, m)
        s = _dolny(s, np.full(m, q.uniform(1800, 5200)))
        s = (s - _dolny(s, np.full(m, 900.0))) * np.exp(-tt / q.uniform(0.004, 0.011))
        pan = q.uniform(0.25, 0.75)
        y[int(c):int(c) + m] += (s / (np.abs(s).max() + 1e-9) * q.uniform(0.25, 1.0))[:, None] * np.array([1 - pan, pan])
    zapisz(EK + "p_klocki.wav", y, 0.6)


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl + (CICHO if grupa == "efekty" else 0), **k))
    # 0. dwa światy: głęboki pomruk, który narasta, i trzaskająca ziemia
    d(E1 + "grzmot_daleki.wav", 0.0, -1, od=1.2, czas=P[1] + 0.35, wejscie=0.03, wyjscie=0.45)
    d(EK + "p_wuum.wav", 0.0, -9, ton=-3, wyjscie=1.0)
    d(EK + "p_klocki.wav", 0.1, -13, ton=-5, czas=P[1], wejscie=0.3, wyjscie=0.3)
    d(E2 + "p_podmuch.wav", 0.2, -12, czas=P[1], wejscie=0.6, wyjscie=0.3)
    # 1. działo się ładuje, strzela, po chwili głuchy huk z tamtej planety
    d(EK + "p_ladowanie.wav", P[1], -5)
    d(EK + "p_wystrzal.wav", T["strzal"], 0)
    d(EK + "strzal.mp3", T["strzal"], -10, od=4.55, czas=2.7, wejscie=0.02, wyjscie=1.2)
    d(EK + "p_laser.wav", T["strzal"], -9, czas=P[2] - T["strzal"] + 0.05, wejscie=0.05, wyjscie=0.08)
    d(EK + "p_wuum.wav", T["trafia"] + 0.22, -3, ton=-4, czas=2.6, wyjscie=1.2)
    d(E1 + "grzmot_daleki.wav", T["trafia"] + 0.25, -6, od=1.2, czas=2.7, wejscie=0.10, wyjscie=1.0)
    d(K1 + "p_mew3.wav", T["dlonie"] + 0.12, -12, ton=2)
    # 2. dźwignia: laser tuż obok, wysiłek, trzask, siada na trawie
    d(EK + "p_laser.wav", P[2], -5, od=3.6, czas=P[3] - P[2] + 0.05, wejscie=0.05, wyjscie=0.10)
    d(E4 + "p_zgrzyt.wav", T["ciagnie"] + 0.05, -13, czas=1.0, wejscie=0.05, wyjscie=0.15)
    d(E5 + "p_tok.wav", T["trzask"], -1, ton=2)
    d(E2 + "bron_spada.mp3", T["trzask"], -9, wyrownaj="atak", czas=0.6, wyjscie=0.3)
    d(E5 + "p_dlon.wav", T["laduje"], -5, ton=-3)
    d(K1 + "p_mew3.wav", T["patrzy"] + 0.10, -10, ton=1)
    # 3. krzyczy przy co drugim skoku (szczyty skoków: 0,147 + k * 0,476 s), kamera go zostawia, głos cichnie
    d(EK + "p_laser.wav", P[3], -10, od=1.0, czas=T["odlot"] - P[3] + 1.0, wejscie=0.05, wyjscie=1.1)
    for i, (k, gl_) in enumerate(((0, -3), (2, -2), (4, -8), (6, -17))):
        d(EK + "p_krzyk%d.wav" % i, P[3] + 0.147 + k * 0.476 - 0.10, gl_, ton=-1)
    d(EK + "p_lot.wav", T["odlot"] - 0.25, -8)
    # 4. nad raną w ich planecie dudni, potem cisza podwórka: mały wita się pierwszy, reszta odpowiada
    d(E1 + "grzmot_daleki.wav", P[4] - 0.1, -8, od=1.2, czas=1.7, wejscie=0.25, wyjscie=1.0)
    d(EK + "p_laser.wav", P[4], -21, od=1.0, czas=P[5] - P[4], wejscie=0.05, wyjscie=0.3)
    for plik, t, gl_, ton in ((K1 + "p_mew2.wav", 0.18, -6, 5), (K1 + "p_mew2.wav", 0.78, -8, 7), (EK + "p_czesc3.wav", 1.08, -10, 0), (EK + "p_czesc4.wav", 1.72, -12, -3)):
        d(plik, T["macha"] + t, gl_, ton=ton)
    # 5. mały macha dalej, a ziemia zaczyna dudnić; jedno ciche, pytające miauknięcie do taty
    d(K1 + "p_mew2.wav", P[5] + 0.22, -7, ton=6)
    d(EK + "p_laser.wav", P[5], -19, od=2.0, czas=P[6] - P[5], wejscie=0.05, wyjscie=0.2)
    d(E1 + "grzmot_daleki.wav", T["luna"] - 0.45, -5, od=0.6, czas=P[6] - T["luna"] + 0.55, wejscie=1.1, wyjscie=0.2)
    d(K1 + "p_mew2.wav", T["tata"] + 0.34, -9, ton=6)
    # 6. tulą się, rozsypują, cisza
    d(EK + "p_laser.wav", P[6], -15, od=2.0, czas=P[7] - P[6], wejscie=0.05, wyjscie=0.3)
    d(E1 + "grzmot_daleki.wav", P[6], -5, od=1.2, czas=3.4, wejscie=0.10, wyjscie=1.3)
    d(E2 + "p_podmuch.wav", T["tula"] - 0.2, -11, czas=2.6, wejscie=0.4, wyjscie=1.0)
    d(EK + "p_rozpad.wav", T["fala"] - 0.05, -5, wejscie=0.03, wyjscie=0.6)
    # 7. leci po nich: peleryna i rosnący szum łuny
    d(EK + "p_lopot.wav", P[7], -8, czas=P[8] - P[7], wejscie=0.05, wyjscie=0.6)
    d(E2 + "p_podmuch.wav", P[7] - 0.1, -10, czas=2.2, wejscie=0.15, wyjscie=0.7)
    d(EK + "p_luna.wav", P[7], -4, wyjscie=0.12)
    # 8. planeta pęka i zostaje pustka: jedno głębokie uderzenie z długim ogonem, resztki trącają się coraz ciszej
    d(EK + "p_wuum.wav", T["bialo"] - 0.10, 0, wyjscie=1.2)
    d(EK + "p_wuum.wav", T["bialo"] + 0.05, -6, ton=-7, wyjscie=2.0)
    d(EK + "p_klocki.wav", T["bialo"] + 0.35, -14, ton=-6, wejscie=0.2, wyjscie=1.6)
    # 9. podwórko po wszystkim: tylko wiatr, na końcu kamera cicho odjeżdża
    d(E2 + "p_podmuch.wav", P[9] - 0.2, -13, czas=4.0, wejscie=1.2, wyjscie=1.4)
    d(EK + "p_odjazd.wav", T["odjazd"], -13, wyjscie=0.4)
    if MUZ:
        d(MUZ, 0.0, 0, "muzyka", od=OD, czas=CZAS, wejscie=0.03, wyjscie=0.35)
    return dict(czas=CZAS, glosnosc_lufs=-14 if MUZ else -18, ciecia=P[:-1], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(os.path.join(M, "muzyka", "k3"), exist_ok=True)
    if not MUZ or not os.path.exists(os.path.join(M, EK, "p_odjazd.wav")):
        pochodne()
    p, wy = os.path.join(M, "scenariusze", "k3_sciezka%s.json" % ("_muz" if MUZ else "")), "muzyka/k3/sciezka%s" % ("_muz" if MUZ else "")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", wy + ".wav", "--wykres", os.path.join(M, wy + ".png")]).returncode)
