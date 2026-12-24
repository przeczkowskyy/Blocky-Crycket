# -*- coding: utf-8 -*-
"""Pobiera z Higgsfield oryginały dźwięków z listy `dzwieki.json` do `oryginaly/` (poza repo).

Adresy są w `oryginaly/adresy.json` ({id: adres}) i zostają lokalnie, bo zawierają numer konta.

    python swiat/strzaly_dzwiek/pobierz.py            # tylko brakujące
"""
import json
import pathlib
import subprocess
import sys
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor

TU = pathlib.Path(__file__).resolve().parent
CEL = TU / "oryginaly"


def jeden(d, adresy):
    plik = CEL / f"{d['id']}.wav"
    if plik.exists() and plik.stat().st_size > 1000:
        return f"{d['id']}: jest"
    prosba = urllib.request.Request(adresy[d["id"]], headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(prosba, timeout=40) as odp:
        dane = odp.read()
    if dane[:4] != b"RIFF":
        return f"{d['id']}: BŁĄD, to nie jest WAV"
    plik.write_bytes(dane)
    with wave.open(str(plik)) as w:
        inne = w.getframerate() != 48000
    if inne:  # głosy z Seed Audio przychodzą czasem w 24 kHz, a miks liczy w 48 kHz
        tym = plik.with_suffix(".tmp.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(plik), "-ar", "48000", "-c:a", "pcm_s16le", str(tym)], check=True)
        tym.replace(plik)
    return f"{d['id']}: {len(dane) // 1024} KB"


def main():
    lista = json.loads((TU / "dzwieki.json").read_text(encoding="utf-8"))["dzwieki"]
    adresy = json.loads((CEL / "adresy.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(8) as pula:
        wyniki = list(pula.map(lambda d: jeden(d, adresy), lista))
    zle = [w for w in wyniki if "BŁĄD" in w]
    print(f"{len(wyniki)} dźwięków, błędów {len(zle)}", *zle, sep="\n")
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
