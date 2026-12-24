#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa klipu ułożona co do klatki z planu JSON — studio marketingowe.

    python tools/marketing/sciezka.py <plan.json> --wyjscie muzyka/zap1_sciezka.wav [--stemy] [--wykres plik.png]
    python tools/marketing/sciezka.py --rytm muzyka/utwor.mp3          # tempo utworu i siatka uderzeń

Po co: `montaz.py` miksuje jednego lektora, efekty i jeden utwór. Zwiastun cięty w rytm potrzebuje więcej:
kilku kwestii lektora w wyznaczonych miejscach, muzyki z kawałków wyrównanych do siatki uderzeń, ciszy na puentę
i ściszania muzyki pod głosem. To narzędzie składa wszystko w jeden plik WAV (48 kHz, stereo) o dokładnej długości,
który `montaz.py` bierze potem jako `muzyka` z `"glosnosc": 1.0, "sciszanie": false, "wejscie": 0, "wyjscie": 0`.

Wymaga: numpy, scipy, Pillow (tylko do wykresu), ffmpeg w PATH. Ścieżki względne liczą się od katalogu marketingu
(jak w `montaz.py`) — media nie trafiają do repozytorium.

Plan:
{
  "czas": 20.0,                          # długość gotowej ścieżki w sekundach
  "glosnosc_lufs": -14,                  # głośność całości (domyślnie -14)
  "ciecia": [0, 3, 3.67, 5],             # tylko do wykresu: pionowe kreski cięć montażu
  "siatka": {"od": 5, "do": 12, "krok": 0.5, "grupa": "muzyka"},   # kontrola: czy uderzenia trafiają w siatkę
  "sciezki": [
    {"plik": "lektor/zap1/l1.mp3", "grupa": "lektor", "start": 0.2, "wyrownaj": "atak"},
    {"plik": "efekty/zap1/mlot.mp3", "grupa": "efekty", "start": [9.0, 9.5], "wyrownaj": "szczyt", "glosnosc_db": -3,
     "czas": 1.0, "ton": 2, "tempo": 1.0, "wejscie": 0.005, "wyjscie": 0.2, "od": 0.0},
    {"plik": "muzyka/bebny.mp3", "grupa": "muzyka", "start": 5.0, "czas": 7.0, "bpm": 120, "uderzenie": 8,
     "sciszaj_pod": "lektor", "o_db": 7}
  ]
}
Pola ścieżki: `start` — sekunda albo lista sekund (ten sam dźwięk kilka razy); `wyrownaj`: "atak" (początek dźwięku
trafia w `start`, cisza z przodu znika) albo "szczyt" (najgłośniejszy moment trafia w `start` — ciosy, uderzenia;
`przed` ogranicza, ile sekund rozbiegu zostaje przed szczytem); `od` — pomiń początek pliku (sekundy, liczone
przed wyrównaniem), `czas` — długość położonego wycinka; `ton` — półtony w górę lub w dół (zmienia też długość, jak taśma); `tempo` — szybciej
lub wolniej bez zmiany tonu; `bpm` + `uderzenie` — utwór jest rozciągany do podanego tempa i zaczyna się na uderzeniu
o tym numerze (0 = pierwsze wykryte), więc cięcia montażu na siatce 60/bpm trafiają w uderzenia; `sciszaj_pod` —
grupa, pod którą ta ścieżka cichnie o `o_db` decybeli.
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
SR_ANALIZY = 22050
SKOK = 256
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0
KOLORY = {"lektor": (255, 214, 64), "efekty": (96, 200, 255), "muzyka": (255, 110, 110)}


class BladSciezki(RuntimeError):
    pass


def katalog_marketingu():
    env = os.environ.get("BC_MARKETING")
    if env:
        return env
    if os.name == "nt":
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "BlockyCrycket", "marketing")
    return os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "blocky-crycket", "marketing")


def sciezka(p):
    p = os.path.expandvars(str(p))
    return p if os.path.isabs(p) else os.path.join(katalog_marketingu(), p)


def dekoduj(plik, filtry=None, sr=SR, kanaly=2):
    """Plik dźwiękowy -> tablica float32 (próbki × kanały)."""
    cmd = ["ffmpeg", "-v", "error", "-i", plik]
    if filtry:
        cmd += ["-af", ",".join(filtry)]
    cmd += ["-f", "f32le", "-ac", str(kanaly), "-ar", str(sr), "-"]
    r = subprocess.run(cmd, capture_output=True, creationflags=CREATE_NO_WINDOW)
    if r.returncode != 0:
        raise BladSciezki("ffmpeg nie czyta %s: %s" % (plik, r.stderr.decode("utf-8", "replace").strip()[:300]))
    return np.frombuffer(r.stdout, dtype="<f4").reshape(-1, kanaly).astype(np.float32)


def db(x):
    return 20.0 * np.log10(max(float(x), 1e-9))


def obwiednia(mono, okno):
    """Wygładzona wartość skuteczna (okno w próbkach)."""
    return np.sqrt(np.maximum(signal.fftconvolve(mono.astype(np.float64) ** 2, np.ones(okno) / okno, mode="same"), 0.0))


def granice(a, prog_db=-40.0):
    """Indeks pierwszej i ostatniej próbki głośniejszej niż próg względem szczytu."""
    obw = obwiednia(np.abs(a).max(axis=1), 240)
    szczyt = obw.max() if len(obw) else 0.0
    if szczyt <= 0:
        return 0, len(a)
    glosne = np.nonzero(obw > szczyt * 10 ** (prog_db / 20.0))[0]
    return int(glosne[0]), int(glosne[-1]) + 1


# --------------------------------------------------------------------------- rytm
def rytm(plik, zakres=(90.0, 150.0)):
    """Tempo utworu i siatka uderzeń: {"bpm", "pierwsze" (s), "okres" (s), "rozrzut_ms", "uderzen", "akcent"}."""
    x = dekoduj(plik, sr=SR_ANALIZY, kanaly=1)[:, 0]
    f, _, z = signal.stft(x, fs=SR_ANALIZY, nperseg=1024, noverlap=1024 - SKOK, boundary=None, padded=False)
    mag = np.log1p(50.0 * np.abs(z))
    przyrost = np.maximum(0.0, np.diff(mag, axis=1))
    env = przyrost.sum(axis=0)
    env = env / (env.max() or 1.0)
    niskie = przyrost[f < 200].sum(axis=0)
    kl = SR_ANALIZY / float(SKOK)                       # klatek analizy na sekundę
    os_klatek = np.arange(len(env))

    def ocena(bpm):
        okres = 60.0 / bpm * kl
        fazy = np.arange(0.0, okres, 0.5)
        k = np.arange(max(2, int((len(env) - 1 - okres) / okres)))
        poz = fazy[:, None] + k[None, :] * okres
        w = np.interp(poz.ravel(), os_klatek, env).reshape(poz.shape).mean(axis=1)
        return float(w.max()), float(fazy[w.argmax()])

    zgrubne = [(ocena(b), b) for b in np.arange(zakres[0], zakres[1], 0.1)]
    (_, _), b0 = max(zgrubne, key=lambda t: t[0][0])
    dokladne = [(ocena(b), b) for b in np.arange(b0 - 0.3, b0 + 0.3, 0.01)]
    (_, faza), bpm = max(dokladne, key=lambda t: t[0][0])
    okres = 60.0 / bpm * kl

    # dopasowanie prostej do wykrytych ataków (dokładniejsze tempo), potem poprawka fazy w dziedzinie czasu
    szczyty, _ = signal.find_peaks(env, height=0.12, distance=max(1, int(kl * 0.1)))
    for _ in range(3):
        if len(szczyty) < 8:
            break
        nr = np.round((szczyty - faza) / okres)
        blad = szczyty - (faza + nr * okres)
        ok = np.abs(blad) < 0.12 * okres
        if ok.sum() < 8:
            break
        okres, faza = np.polyfit(nr[ok], szczyty[ok], 1)
    faza = faza % okres
    t_okres = okres / kl
    drobna = obwiednia(x, 64)
    atak = np.maximum(0.0, np.diff(np.log(drobna + 1e-5)))
    przewidziane = (faza * SKOK + 768) / SR_ANALIZY + np.arange(int(len(x) / SR_ANALIZY / t_okres) + 1) * t_okres
    odchylki = []
    for t in przewidziane:
        a, b = int((t - 0.05) * SR_ANALIZY), int((t + 0.05) * SR_ANALIZY)
        if a < 0 or b >= len(atak):
            continue
        okno = atak[a:b]
        if okno.max() > 0.02:
            odchylki.append((a + int(okno.argmax())) / SR_ANALIZY - t)
    poprawka = float(np.median(odchylki)) if odchylki else 0.0
    pierwsze = (przewidziane[0] + poprawka) % t_okres
    rozrzut = float(np.std(np.array(odchylki) - poprawka) * 1000.0) if odchylki else 0.0
    # który z czterech kroków taktu jest najmocniejszy w basie (podpowiedź, nie pewnik)
    klatki = ((pierwsze + np.arange(int(len(x) / SR_ANALIZY / t_okres)) * t_okres) * SR_ANALIZY - 768) / SKOK
    sila = np.interp(klatki, np.arange(len(niskie)), niskie)
    akcent = int(np.argmax([sila[j::4].mean() if len(sila[j::4]) else 0.0 for j in range(4)]))
    return {"bpm": 60.0 / t_okres, "pierwsze": float(pierwsze), "okres": float(t_okres), "rozrzut_ms": rozrzut,
            "uderzen": int(len(x) / SR_ANALIZY / t_okres), "akcent": akcent, "czas": len(x) / float(SR_ANALIZY)}


# --------------------------------------------------------------------------- składanie
def _narost(n, dlugosc):
    k = min(n, max(1, int(dlugosc * SR)))
    return k, 0.5 - 0.5 * np.cos(np.linspace(0.0, np.pi, k))


def przygotuj(s, pamiec_rytmu):
    """Ścieżka z planu -> (próbki, przesunięcie początku względem `start` w próbkach, opis)."""
    plik = sciezka(s["plik"])
    if not os.path.isfile(plik):
        raise BladSciezki("brak pliku: %s" % s["plik"])
    filtry, opis, wyprzedzenie = [], "", 0
    ton = float(s.get("ton") or 0)
    if ton:
        filtry += ["aresample=%d" % SR, "asetrate=%d" % round(SR * 2 ** (ton / 12.0)), "aresample=%d" % SR]
    tempo = float(s.get("tempo") or 1.0)
    od = float(s.get("od") or 0.0)
    if s.get("bpm"):
        r = pamiec_rytmu.get(plik) or rytm(plik)
        pamiec_rytmu[plik] = r
        tempo = float(s["bpm"]) / r["bpm"]
        od = (r["pierwsze"] + int(s.get("uderzenie") or 0) * r["okres"]) / tempo - 0.004
        wyprzedzenie = int(0.004 * SR)
        if od < 0:
            od, wyprzedzenie = 0.0, 0
        opis = "tempo %.2f -> %s (x%.4f), rozrzut %.0f ms" % (r["bpm"], s["bpm"], tempo, r["rozrzut_ms"])
    if abs(tempo - 1.0) > 1e-4:
        filtry.append("atempo=%.6f" % tempo)
    a = dekoduj(plik, filtry)[int(od * SR):]            # `od` liczy się po zmianie tempa i tonu, przed wyrównaniem
    wyr = s.get("wyrownaj")
    if wyr == "atak" and len(a):
        a = a[max(0, granice(a)[0] - int(0.005 * SR)):]
    elif wyr == "szczyt" and len(a):
        szczyt = int(np.abs(a).max(axis=1).argmax())
        pocz = max(0, granice(a)[0] - int(0.005 * SR))
        if s.get("przed") is not None:                  # ile sekund dźwięku zostawić przed szczytem
            pocz = max(pocz, szczyt - int(float(s["przed"]) * SR))
        a, wyprzedzenie = a[pocz:], szczyt - pocz
    if s.get("czas"):
        a = a[:int(float(s["czas"]) * SR) + wyprzedzenie]
    elif wyr:
        a = a[:granice(a, -50.0)[1]]
    a = a.copy()
    if len(a):
        k, n = _narost(len(a), float(s.get("wejscie", 0.004)))
        a[:k] *= n[:, None]
        k, n = _narost(len(a), float(s.get("wyjscie", 0.02)))
        a[-k:] *= n[::-1, None]
    a *= 10 ** (float(s.get("glosnosc_db") or 0.0) / 20.0)
    return a, wyprzedzenie, opis


def zbuduj(plan):
    n = int(round(float(plan["czas"]) * SR))
    polozone, przedzialy, pamiec = [], {}, {}
    for s in plan.get("sciezki") or []:
        a, wyprz, opis = przygotuj(s, pamiec)
        starty = s["start"] if isinstance(s["start"], list) else [s["start"]]
        for st in starty:
            i0 = int(round(float(st) * SR)) - wyprz
            polozone.append((s, a, i0, opis))
            przedzialy.setdefault(s.get("grupa", "efekty"), []).append((i0, i0 + len(a)))
    grupy, wiersze = {}, []
    for s, a, i0, opis in polozone:
        buf = np.zeros((n, 2), dtype=np.float32)
        x0, x1 = max(0, i0), min(n, i0 + len(a))
        if x1 > x0:
            buf[x0:x1] = a[x0 - i0:x1 - i0]
        pod = s.get("sciszaj_pod")
        if pod and przedzialy.get(pod):
            maska = np.zeros(n)
            for p0, p1 in przedzialy[pod]:
                maska[max(0, p0 - int(0.03 * SR)):min(n, p1 + int(0.08 * SR))] = 1.0
            okno = signal.windows.hann(int(0.12 * SR))
            maska = np.clip(signal.fftconvolve(maska, okno / okno.sum(), mode="same"), 0.0, 1.0)
            buf *= (10 ** (-float(s.get("o_db", 6.0)) * maska / 20.0))[:, None].astype(np.float32)
        g = s.get("grupa", "efekty")
        grupy[g] = grupy.get(g, 0) + buf
        wiersze.append("  %-34s %-7s start %6.2f  dł. %5.2f s  szczyt %6.1f dB  %s" % (
            os.path.basename(s["plik"])[:34], g, (i0 + 0.0) / SR, len(a) / float(SR), db(np.abs(a).max() if len(a) else 0), opis))
    return grupy, wiersze, n


def lufs(plik):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", plik, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, creationflags=CREATE_NO_WINDOW)
    t = r.stderr.decode("utf-8", "replace")
    t = t[t.rfind("Summary:"):] if "Summary:" in t else t
    i = re.search(r"I:\s*(-?[0-9.]+) LUFS", t)
    p = re.search(r"Peak:\s*(-?[0-9.]+) dBFS", t)
    return (float(i.group(1)) if i else None), (float(p.group(1)) if p else None)


def kontrola_siatki(mono, od, do, krok):
    """Mediana i największe odchylenie wykrytych ataków od siatki (ms) — niezależnie od analizy tempa."""
    a, b = int(od * SR), int(do * SR)
    obw = obwiednia(mono[a:b], 96)
    atak = np.maximum(0.0, np.diff(np.log(obw + 1e-5)))
    szczyty, _ = signal.find_peaks(atak, height=max(0.01, atak.max() * 0.35), distance=int(0.2 * SR))
    if not len(szczyty):
        return None
    t = szczyty / float(SR)
    odch = (t + krok / 2.0) % krok - krok / 2.0
    blisko = odch[np.abs(odch) < krok * 0.2]
    if not len(blisko):
        return None
    return {"atakow": int(len(blisko)), "wszystkich": int(len(szczyty)), "mediana_ms": float(np.median(blisko) * 1000),
            "najwieksze_ms": float(np.abs(blisko).max() * 1000)}


def wykres(grupy, plan, n, cel):
    from PIL import Image, ImageDraw
    szer, wys_pasa, margines = 1800, 150, 40
    nazwy = [g for g in ("lektor", "efekty", "muzyka") if g in grupy] + [g for g in grupy if g not in KOLORY]
    obraz = Image.new("RGB", (szer + 2 * margines, margines * 2 + wys_pasa * len(nazwy)), (18, 20, 28))
    r = ImageDraw.Draw(obraz)
    czas = n / float(SR)
    for i, g in enumerate(nazwy):
        y0 = margines + i * wys_pasa
        mono = np.abs(grupy[g]).max(axis=1)
        kolumny = np.array_split(mono, szer)
        szczyt = max(1e-6, float(mono.max()))
        for x, k in enumerate(kolumny):
            h = int((float(k.max()) / szczyt) ** 0.6 * (wys_pasa - 30) / 2)
            r.line([(margines + x, y0 + wys_pasa // 2 - h), (margines + x, y0 + wys_pasa // 2 + h)], fill=KOLORY.get(g, (200, 200, 200)))
        r.text((margines + 4, y0 + 2), g, fill=(235, 235, 235))
    for t in plan.get("ciecia") or []:
        x = margines + int(float(t) / czas * szer)
        r.line([(x, margines - 12), (x, obraz.size[1] - margines + 4)], fill=(255, 255, 255, 90), width=1)
        r.text((x + 2, margines - 24), ("%.2f" % t).rstrip("0").rstrip("."), fill=(170, 175, 190))
    for s in range(int(czas) + 1):
        x = margines + int(s / czas * szer)
        r.text((x - 3, obraz.size[1] - margines + 8), str(s), fill=(120, 125, 140))
    obraz.save(cel)


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser(description="Ścieżka dźwiękowa klipu z planu JSON")
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--wyjscie", help="plik WAV (względny = w katalogu marketingu)")
    ap.add_argument("--stemy", action="store_true", help="zapisz też osobne pliki grup (lektor, efekty, muzyka)")
    ap.add_argument("--wykres", help="obraz PNG z przebiegiem grup i kreskami cięć")
    ap.add_argument("--rytm", help="tylko zbadaj tempo podanego pliku")
    a = ap.parse_args()
    try:
        if a.rytm:
            r = rytm(sciezka(a.rytm))
            print("tempo %.2f na minutę, pierwsze uderzenie %.3f s, co %.4f s, rozrzut %.0f ms, uderzeń %d, akcent co 4 od nr %d, długość %.1f s"
                  % (r["bpm"], r["pierwsze"], r["okres"], r["rozrzut_ms"], r["uderzen"], r["akcent"], r["czas"]))
            return 0
        if not a.plan or not a.wyjscie:
            ap.error("podaj plan i --wyjscie")
        with io.open(a.plan, encoding="utf-8") as f:
            plan = json.load(f)
        grupy, wiersze, n = zbuduj(plan)
        print("\n".join(wiersze))
        calosc = sum(grupy.values())
        wyj = os.path.abspath(sciezka(a.wyjscie))
        os.makedirs(os.path.dirname(wyj), exist_ok=True)
        cel_lufs = float(plan.get("glosnosc_lufs", -14.0))
        with tempfile.TemporaryDirectory() as tmp:
            surowy = os.path.join(tmp, "surowy.wav")
            wavfile.write(surowy, SR, calosc.astype(np.float32))
            teraz, _ = lufs(surowy)
            wzm = 0.0 if teraz is None else cel_lufs - teraz
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", surowy, "-af",
                                # ogranicznik na czterokrotnym próbkowaniu: szczyt między próbkami też mieści się pod -1 dB
                                "volume=%.2fdB,aresample=%d,alimiter=limit=0.86:level=false:attack=3:release=60,aresample=%d,atrim=0:%.4f"
                                % (wzm, 4 * SR, SR, n / float(SR)),
                                "-ar", str(SR), "-c:a", "pcm_s16le", wyj], capture_output=True, creationflags=CREATE_NO_WINDOW)
            if r.returncode != 0:
                raise BladSciezki("ffmpeg (całość): %s" % r.stderr.decode("utf-8", "replace")[:300])
            if a.stemy:
                for g, buf in grupy.items():
                    wavfile.write(os.path.splitext(wyj)[0] + "_" + g + ".wav", SR,
                                  np.clip(buf * 10 ** (wzm / 20.0) * 32767.0, -32768, 32767).astype(np.int16))
        i, p = lufs(wyj)
        print("całość: %.3f s, głośność %s LUFS (cel %.0f), szczyt %s dBFS, wzmocnienie %+.1f dB -> %s"
              % (n / float(SR), i, cel_lufs, p, wzm, wyj))
        si = plan.get("siatka")
        if si and grupy.get(si.get("grupa", "muzyka")) is not None:
            k = kontrola_siatki(grupy[si.get("grupa", "muzyka")].mean(axis=1), float(si["od"]), float(si["do"]), float(si["krok"]))
            print("siatka %.2f s w %.1f–%.1f s: %s" % (float(si["krok"]), float(si["od"]), float(si["do"]),
                  "brak wykrytych ataków" if not k else "ataków na siatce %d z %d, mediana odchylenia %+.0f ms, największe %.0f ms"
                  % (k["atakow"], k["wszystkich"], k["mediana_ms"], k["najwieksze_ms"])))
        if a.wykres:
            wykres(grupy, plan, n, os.path.abspath(sciezka(a.wykres)))
            print("wykres:", os.path.abspath(sciezka(a.wykres)))
        return 0
    except BladSciezki as e:
        print("BŁĄD:", e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
