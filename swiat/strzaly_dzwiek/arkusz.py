# -*- coding: utf-8 -*-
"""Jeden plik do Roblox z kilkoma ścieżkami (jedno wgranie z miesięcznego limitu zamiast kilku).

    python swiat/strzaly_dzwiek/arkusz.py kotki_komplet         # wszystko w jednym pliku (tak wgrywać kolejne wersje)
    python swiat/strzaly_dzwiek/arkusz.py strzaly_kotka_glos    # cztery strzały (pierwsze wgranie z głosem)
    python swiat/strzaly_dzwiek/arkusz.py pojedynek             # oba zakończenia pojedynku (pierwsze wgranie)

Wynik: assets/audio/arkusz/<nazwa>.ogg i wpis w `arkusz.json` (gdzie w pliku zaczyna się która ścieżka).
Zmieniony plik wymaga nowej zgody i nowego wgrania, dlatego nazwę podaję zawsze wprost.
Po każdej ścieżce jest pół sekundy jej własnego początku, żeby przeskok na początek pętli nie zostawiał dziury.
"""
import json
import pathlib
import subprocess
import sys
import wave

import numpy as np

from miks import STRZALY

TU = pathlib.Path(__file__).resolve().parent
SR, ZAPAS, PRZERWA = 48000, 0.5, 0.5
ARKUSZE = {"strzaly_kotka_glos": ("sonic", "nine", "tusz", "czas"), "pojedynek": ("obrona", "gol"),
           "kotki_komplet": ("sonic", "nine", "tusz", "czas", "obrona", "gol", "fala_obrona", "fala_gol", "klebek_obrona", "klebek_gol")}


def main():
    arkusz = sys.argv[1]
    cel = TU.parents[1] / "assets" / "audio" / "arkusz" / f"{arkusz}.ogg"
    czesci, poczatki, t = [], {}, 0.0
    for nazwa in ARKUSZE[arkusz]:
        with wave.open(str(TU / "podglad" / f"{nazwa}.wav")) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
        ogon = x[:int(ZAPAS * SR)] * np.linspace(1, 0, int(ZAPAS * SR))[:, None]
        czesci += [x, ogon.astype("<i2"), np.zeros((int(PRZERWA * SR), 2), "<i2")]
        poczatki[nazwa] = {"od": round(t, 4), "dlugosc": STRZALY[nazwa][0]}
        t += len(x) / SR + ZAPAS + PRZERWA
    dane = np.concatenate(czesci).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis",
                    "-q:a", "6", str(cel)], input=dane, check=True)
    spis = json.loads((TU / "arkusz.json").read_text(encoding="utf-8"))
    spis[arkusz] = {"plik": f"assets/audio/arkusz/{arkusz}.ogg", "sciezki": poczatki}
    (TU / "arkusz.json").write_text(json.dumps(spis, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{t:.2f} s, {cel.stat().st_size // 1024} KB", poczatki)


if __name__ == "__main__":
    main()
