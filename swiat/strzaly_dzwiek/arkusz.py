# -*- coding: utf-8 -*-
"""Jeden plik do Roblox ze wszystkimi ścieżkami strzałów (jedno wgranie z miesięcznego limitu zamiast czterech).

    python swiat/strzaly_dzwiek/arkusz.py

Wynik: assets/audio/arkusz/strzaly_kotka_glos.ogg i `arkusz.json` (gdzie w pliku zaczyna się która ścieżka).
Po każdej ścieżce jest pół sekundy jej własnego początku, żeby przeskok na początek pętli nie zostawiał dziury.
"""
import json
import pathlib
import subprocess
import wave

import numpy as np

import kiedy

TU = pathlib.Path(__file__).resolve().parent
SR, ZAPAS, PRZERWA = 48000, 0.5, 0.5
CEL = TU.parents[1] / "assets" / "audio" / "arkusz" / "strzaly_kotka_glos.ogg"


def main():
    czesci, poczatki, t = [], {}, 0.0
    for nazwa, (D, _, _) in kiedy.STRZALY.items():
        with wave.open(str(TU / "podglad" / f"{nazwa}.wav")) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
        ogon = x[:int(ZAPAS * SR)] * np.linspace(1, 0, int(ZAPAS * SR))[:, None]
        czesci += [x, ogon.astype("<i2"), np.zeros((int(PRZERWA * SR), 2), "<i2")]
        poczatki[nazwa] = {"od": round(t, 4), "dlugosc": D}
        t += len(x) / SR + ZAPAS + PRZERWA
    dane = np.concatenate(czesci).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis",
                    "-q:a", "6", str(CEL)], input=dane, check=True)
    (TU / "arkusz.json").write_text(json.dumps({"plik": "assets/audio/arkusz/strzaly_kotka_glos.ogg", "sciezki": poczatki},
                                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{t:.2f} s, {CEL.stat().st_size // 1024} KB", poczatki)


if __name__ == "__main__":
    main()
