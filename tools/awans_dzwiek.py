#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dźwięk awansu na poziom w stylu starych konsol (Paweł 23.12.2026: „retro level up”), złożony kodem z prostych fal.

    python -B tools/awans_dzwiek.py <plik.wav>        # potem ffmpeg → ogg

Próba z Higgsfield (mirelo_text_to_audio, 23.12) dała jedną powtarzaną nutę bez melodii, stąd własna synteza: prostokąt
i trójkąt, jak w układach dźwiękowych z lat 80. Melodia jest nasza (rozłożone akordy C, F, G i końcowy C-dur).
Rytm trzyma się czasów z src/client/AwansEfekt.luau (T): wznoszące nuty do lądowania, akord razem z napisem LEVEL UP!,
dwa dzwonki razem z Diamentami. Po zmianie czasów w efekcie trzeba złożyć dźwięk od nowa i wgrać nowy plik.
"""
import sys
import wave

import numpy as np

SR = 44100
AKORD, DIAMENTY, KONIEC = 1.07, 1.40, 2.75  # s; AKORD = lądowanie i napis (T.napis 1,08)
NUTY = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(nazwa: str) -> float:
    return 440.0 * 2 ** ((NUTY[nazwa[:-1]] + 12 * (int(nazwa[-1]) + 1) - 69) / 12)


def fala(f: np.ndarray, rodzaj: str, wyp: float = 0.25) -> np.ndarray:
    """Fala o ograniczonym paśmie (suma harmonicznych), bez metalicznych przydźwięków."""
    faza = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros_like(faza)
    for k in range(1, int(min(40, 15000 / f.max())) + 1):
        if rodzaj == "trojkat":
            if k % 2:
                y += (8 / np.pi ** 2) * (-1) ** ((k - 1) // 2) / k ** 2 * np.sin(k * faza)
        else:
            y += (4 / (k * np.pi)) * np.sin(np.pi * k * wyp) * np.cos(k * faza)
    return y


def dodaj(mix, t0, czas, nuta, glos, rodzaj="prostokat", wyp=0.25, zanik=6.0, wibrato=0.0):
    n = int(czas * SR)
    t = np.arange(n) / SR
    f = np.full(n, hz(nuta))
    if wibrato:
        f *= 1 + wibrato * np.clip((t - 0.18) / 0.2, 0, 1) * np.sin(2 * np.pi * 6 * t)
    obw = np.minimum(t / 0.003, 1) * np.exp(-zanik * t) * np.clip((czas - t) / 0.02, 0, 1)
    i = int(t0 * SR)
    mix[i:i + n] += glos * obw * fala(f, rodzaj, wyp)


def zloz() -> np.ndarray:
    mix = np.zeros(int(KONIEC * SR) + SR // 10)
    bieg = ["C5", "E5", "G5", "C6", "F5", "A5", "C6", "F6", "G5", "B5", "D6", "G6"]
    krok = AKORD / len(bieg)
    for i, n in enumerate(bieg):
        glos = 0.30 + 0.12 * i / len(bieg)  # rośnie ku akordowi
        dodaj(mix, i * krok, krok * 1.02, n, glos, zanik=5)
        dodaj(mix, i * krok + krok * 1.5, krok * 1.02, n, glos * 0.22, wyp=0.5, zanik=7)  # ciche echo
    for i, n in enumerate(["C3", "F3", "G3"]):
        for j in range(2):
            dodaj(mix, (4 * i + 2 * j) * krok, krok * 1.8, n[:-1] + str(3 + j), 0.55, "trojkat", zanik=4)
    reszta = KONIEC - AKORD
    dodaj(mix, AKORD, reszta, "C6", 0.34, zanik=1.9, wibrato=0.006)
    dodaj(mix, AKORD, reszta, "G5", 0.22, wyp=0.5, zanik=2.1)
    dodaj(mix, AKORD, reszta, "E5", 0.22, wyp=0.5, zanik=2.1)
    dodaj(mix, AKORD, reszta, "C4", 0.55, "trojkat", zanik=2.4)
    for i in range(8):  # migoczący akord, jak na starych konsolach
        dodaj(mix, AKORD + i * 0.041, 0.041, ["C6", "E6", "G6", "C7"][i % 4], 0.16, zanik=3)
    dodaj(mix, DIAMENTY, 0.09, "G6", 0.20, zanik=5)
    dodaj(mix, DIAMENTY + 0.085, 0.55, "C7", 0.20, zanik=6)
    mix *= np.clip((len(mix) / SR - 0.1 - np.arange(len(mix)) / SR) / 0.25, 0, 1)
    return mix / np.abs(mix).max() * 10 ** (-3 / 20)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    y = (zloz() * 32767).astype(np.int16)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes(y.tobytes())
    print("%s: %.2f s" % (sys.argv[1], len(y) / SR))
