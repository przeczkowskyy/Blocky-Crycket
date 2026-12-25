#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Świąteczne wersje muzyki z gry: ta sama pętla + janczary, dzwonki i dzwon w rytmie i harmonii utworu (Karol 25.12.2026).

    python -B tools/audio_swieta.py analiza [<pętla> …]              # tempo, takt, akordy; nic nie zapisuje
    python -B tools/audio_swieta.py zrob [<pętla> …] [--raport <plik.json>] [--sila 1.0]

<pętla> = nazwa z assets/audio/muzyka bez rozszerzenia (domyślnie: wszystkie, które grają w grze — lista GRA). Wynik:
assets/audio/muzyka/<pętla>_swieta.ogg (Vorbis q6) i bezstratnie oryginaly/<pętla>_swieta.flac (poza gitem).

Jak to działa:
  1. pętle mają stałe tempo (tak je zamówiono), więc długość pętli = całkowita liczba uderzeń; program sprawdza to na
     obwiedni uderzeń, wyznacza przesunięcie siatki i mierzy je osobno w ośmiu kawałkach pętli (czy tempo nie ucieka);
  2. początek taktu: najmocniejszy bas i zmiany harmonii; akord co pół taktu z chromy (trójdźwięki dur / moll, Viterbi);
  3. janczary: próbki prawdziwych uderzeń (assets/audio/dzwieki/swieta_janczary.wav) na każde uderzenie, cicho także
     między nimi; dzwonki (synteza: drgania pręta) grają rytm „kolędowy” na dźwiękach bieżącego akordu; miękki dzwon
     na początku co czwartego taktu;
  4. wszystko dodawane jest „po okręgu” (ogon z końca pętli wchodzi na jej początek), więc szew zostaje płynny,
     a długość pliku co do próbki taka sama jak w zwykłej wersji;
  5. głośność jak w zwykłej wersji (-16 LUFS, szczyt najwyżej -1,3 dBTP).
Niczego nie wgrywa. Wymaga ffmpeg, numpy, scipy.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_petla as AP  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MUZYKA = ROOT / "assets" / "audio" / "muzyka"
PROBKA = ROOT / "assets" / "audio" / "dzwieki" / "swieta_janczary.wav"
FS = AP.FS
# nazwa → (tempo z zamówienia, uderzeń w takcie)
GRA = {
    "muzyka_16_bazar_targ_kotow_petla": (110, 4), "muzyka_17_bazar_psotny_petla": (100, 4),
    "muzyka_05_las_a_petla": (92, 4), "muzyka_05_las_b_petla": (98, 4),
    "muzyka_06_bagno_petla": (84, 4), "muzyka_06_bagno_b_petla": (88, 4),
    "muzyka_07_dzungla_petla": (120, 4), "muzyka_07_dzungla_b_petla": (104, 4),
    "muzyka_08_pustynia_petla": (100, 4), "muzyka_09_gory_tundra_petla": (90, 4),
    "muzyka_13_walka_petla": (138, 4), "muzyka_14_walka_straznik_petla": (126, 4),
}
NUTY = "C Cis D Dis E F Fis G Gis A B H".split()
HOP = 256


def wczytaj(nazwa: str) -> np.ndarray:
    f = MUZYKA / "oryginaly" / (nazwa + ".flac")
    o = MUZYKA / (nazwa + ".ogg")
    x = AP.dekoduj(o)
    if f.exists():
        y = AP.dekoduj(f)
        if abs(len(y) - len(x)) <= 2:
            return y
    return x


# ------------------------------------------------------------------ rytm
def widmo(mono: np.ndarray, n: int, hop: int) -> np.ndarray:
    """|STFT| pętli liczone po okręgu: klatka k ma środek w próbce k·hop."""
    m = int(round(len(mono) / hop))
    c = (np.arange(m) * len(mono) / m).astype(int)
    idx = (c[:, None] + np.arange(n)[None, :] - n // 2) % len(mono)
    out = np.empty((m, n // 2 + 1), np.float32)
    w = np.hanning(n).astype(np.float32)
    for i in range(0, m, 512):
        out[i:i + 512] = np.abs(np.fft.rfft(mono[idx[i:i + 512]] * w, axis=1))
    return out


def obwiednia(mono: np.ndarray, od=0.0, do=1e9) -> np.ndarray:
    s = widmo(mono, 1024, HOP)
    f = np.fft.rfftfreq(1024, 1 / FS)
    s = np.log1p(50 * s[:, (f >= od) & (f < do)] / (s.max() + 1e-9) * 20)
    d = np.maximum(s - np.roll(s, 1, axis=0), 0).sum(axis=1)
    k = np.ones(87) / 87                                     # odejmij tło z ok. 0,5 s
    tlo = np.convolve(np.concatenate([d[-43:], d, d[:43]]), k, "valid")
    d = np.maximum(d - tlo, 0)
    return d / (d.std() + 1e-9)


def na_siatce(env: np.ndarray, poz: np.ndarray) -> np.ndarray:
    """Obwiednia w pozycjach ułamkowych (klatki, po okręgu)."""
    a = np.floor(poz).astype(int)
    u = poz - a
    n = len(env)
    return env[a % n] * (1 - u) + env[(a + 1) % n] * u


def rytm(mono: np.ndarray, bpm: float) -> dict:
    env = obwiednia(mono)
    m = len(env)
    t = len(mono) / FS
    b0 = t * bpm / 60
    wyn = []
    for b in range(max(8, int(b0 * 0.97)), int(b0 * 1.03) + 2):
        krok = m / b
        faz = np.arange(0, krok, 0.5)
        p = np.array([na_siatce(env, np.arange(b) * krok + f).mean() for f in faz])
        o = np.array([na_siatce(env, (np.arange(b) + 0.5) * krok + f).mean() for f in faz])
        j = int(np.argmax(p + 0.35 * o))
        wyn.append((float(p[j] + 0.35 * o[j]), b, float(faz[j])))
    wyn.sort(reverse=True)
    sila, b, faza = wyn[0]
    krok = m / b
    # ucieczka tempa: przesunięcie siatki w ośmiu kawałkach pętli (w ms)
    ucieczka = []
    for k in range(8):
        i = np.arange(b * k // 8, b * (k + 1) // 8)
        d = np.arange(-6, 6.01, 0.5)
        v = [na_siatce(env, i * krok + faza + q).mean() for q in d]
        ucieczka.append(round(float(d[int(np.argmax(v))] * HOP / FS * 1000), 1))
    return {"uderzen": b, "bpm": round(b * 60 / t, 3), "faza_s": faza * len(mono) / m / FS, "sila": round(sila, 2),
            "sila_drugiej": round(wyn[1][0], 2), "uderzen_drugiej": wyn[1][1], "zamowione": round(b0, 2),
            "tlo": round(float(env.mean()), 2), "ucieczka_ms": ucieczka}


# ------------------------------------------------------------------ harmonia
def chroma(mono: np.ndarray, granice: np.ndarray) -> np.ndarray:
    """Chroma odcinków [granice[i], granice[i+1]) (próbki, po okręgu); 110–2100 Hz, log-kompresja."""
    n, hop = 8192, 2048
    s = widmo(mono, n, hop)
    f = np.fft.rfftfreq(n, 1 / FS)
    ok = (f >= 110) & (f <= 2100)
    midi = 69 + 12 * np.log2(f[ok] / 440)
    pc = np.round(midi).astype(int) % 12
    wl = np.exp(-0.5 * ((midi - np.round(midi)) / 0.22) ** 2) * np.sqrt(440 / f[ok])
    e = np.log1p(200 * s[:, ok] / (s.max() + 1e-9)) * wl
    c = np.stack([e[:, pc == k].sum(axis=1) for k in range(12)], axis=1)
    m = len(c)
    out = []
    for a, b in zip(granice[:-1], granice[1:]):
        i = np.arange(int(a * m / len(mono)), max(int(b * m / len(mono)), int(a * m / len(mono)) + 1)) % m
        v = c[i].mean(axis=0)
        out.append(v / (np.linalg.norm(v) + 1e-9))
    return np.array(out)


def akordy(c: np.ndarray, glowny: int, minor: bool, takt_na_akord: int) -> list[tuple[int, bool]]:
    """Viterbi po okręgu: 24 trójdźwięki; nagroda za zostanie i za akord z tonacji."""
    wz, nazwy = [], []
    skala = [0, 2, 3, 5, 7, 8, 10] if minor else [0, 2, 4, 5, 7, 9, 11]
    gama = {(glowny + s) % 12 for s in skala}
    for r in range(12):
        for m in (False, True):
            t = np.zeros(12)
            t[[r, (r + (3 if m else 4)) % 12, (r + 7) % 12]] = (1.0, 0.8, 0.9)
            t -= t.mean()
            wz.append(t / np.linalg.norm(t))
            nazwy.append((r, m, all(q in gama for q in (r, (r + (3 if m else 4)) % 12, (r + 7) % 12))))
    wz = np.array(wz)
    cc = c - c.mean(axis=1, keepdims=True)
    e = cc @ wz.T + np.array([0.12 if k[2] else 0 for k in nazwy])
    e = np.concatenate([e, e, e])
    n = len(e)
    d, skad = e[0].copy(), np.zeros((n, 24), int)
    for i in range(1, n):
        zmiana = d.max() - 0.10
        nowe = np.where(d >= zmiana, d, zmiana)
        skad[i] = np.where(d >= zmiana, np.arange(24), int(np.argmax(d)))
        d = nowe + e[i]
    s = [int(np.argmax(d))]
    for i in range(n - 1, 0, -1):
        s.append(int(skad[i][s[-1]]))
    s = s[::-1][len(c):2 * len(c)]
    return [(nazwy[k][0], nazwy[k][1]) for k in s]


def tonacja(c: np.ndarray) -> tuple[int, bool]:
    dur = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    mol = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    v = c.mean(axis=0)
    w = [(np.corrcoef(np.roll(p, k), v)[0, 1], k, m) for m, p in ((False, dur), (True, mol)) for k in range(12)]
    w.sort(reverse=True)
    return w[0][1], w[0][2]


def analiza(x: np.ndarray, bpm: float, metrum: int) -> dict:
    mono = x.mean(axis=1)
    r = rytm(mono, bpm)
    b = r["uderzen"]
    n = len(mono)
    ud = (r["faza_s"] * FS + np.arange(b) * n / b)              # próbki uderzeń
    bas = obwiednia(sosfiltfilt(butter(4, 180, "low", fs=FS, output="sos"), np.concatenate([mono[-FS:], mono, mono[:FS]]))[FS:-FS])
    eb = na_siatce(bas, ud / n * len(bas))
    cb = chroma(mono, np.append(ud, ud[0] + n))
    zm = 1 - (cb * np.roll(cb, 1, axis=0)).sum(axis=1)
    if b % metrum == 0:
        w = [float(eb[k::metrum].mean() / (eb.mean() + 1e-9) + 2.0 * zm[k::metrum].mean() / (zm.mean() + 1e-9)) for k in range(metrum)]
    else:                                                        # pętla nie ma pełnych taktów: licz od szwu
        w = [float(eb[k::metrum].mean() / (eb.mean() + 1e-9) + 2.0 * zm[k::metrum].mean() / (zm.mean() + 1e-9)) for k in range(metrum)]
    takt = int(np.argmax(w))
    ton = tonacja(cb)
    # akord co pół taktu (przy metrum nieparzystym — co takt), od początku taktu
    krok = metrum // 2 if metrum % 2 == 0 else metrum
    st = np.arange(takt, takt + b, krok)
    gr = np.append(ud[0] + st * n / b, ud[0] + (takt + b) * n / b)
    if len(st) * krok != b:
        gr[-1] = ud[0] + (takt + b) * n / b
    ca = chroma(mono, gr)
    ak = akordy(ca, ton[0], ton[1], krok)
    r.update({"takt": takt, "waga_taktu": [round(q, 2) for q in w], "tonacja": NUTY[ton[0]] + ("-moll" if ton[1] else "-dur"),
              "krok_akordu": krok, "akordy": ak, "_ton": ton, "_ud0": ud[0],
              "_slychac": ca})                                   # co naprawdę brzmi w każdym odcinku akordu
    # jak dobrze dźwięki akordów zgadzają się z tym, co słychać (i ile dałby losowy akord)
    traf = np.mean([ca[i][[a, (a + (3 if m else 4)) % 12, (a + 7) % 12]].sum() / ca[i].sum() for i, (a, m) in enumerate(ak)])
    r["zgodnosc_akordow"] = round(float(traf), 3)
    return r


# ------------------------------------------------------------------ instrumenty
def probki_janczar() -> list[np.ndarray]:
    """Pojedyncze uderzenia wycięte z nagrania (mono, szczyt 1, początek = 30 ms przed szczytem)."""
    x = AP.dekoduj(PROBKA).mean(axis=1)
    x = sosfiltfilt(butter(4, 2200, "high", fs=FS, output="sos"), x)
    h = 441
    e = np.array([np.sqrt(np.mean(x[i:i + h * 2] ** 2)) for i in range(0, len(x) - 2 * h, h)])
    wyn = []
    kand = [i for i in range(8, len(e) - 25) if e[i] == e[max(0, i - 18):i + 19].max() and e[i] > 0.35 * e.max()]
    for i in kand:
        a = max(0, i * h - int(0.030 * FS))
        s = x[a:a + int(0.34 * FS)].copy()
        s[:int(0.012 * FS)] *= np.linspace(0, 1, int(0.012 * FS)) ** 2
        s *= np.exp(-np.maximum(np.arange(len(s)) / FS - 0.05, 0) / 0.075)
        s[-441:] *= np.linspace(1, 0, 441)
        wyn.append(s / np.sqrt(np.mean(s[:int(0.12 * FS)] ** 2)) * 0.2)
    return wyn


def dzwonek(hz: float, dl: float = 2.2, twardosc: float = 1.0) -> np.ndarray:
    """Dzwonki (glockenspiel): drgania pręta 1 : 2,756 : 5,404, krótki stuk na początku."""
    t = np.arange(int(dl * FS)) / FS
    s = np.zeros_like(t)
    for k, a, z in ((1.0, 1.0, 0.75), (2.0, 0.10, 0.45), (2.756, 0.28 * twardosc, 0.22), (5.404, 0.10 * twardosc, 0.07)):
        if hz * k < 19000:
            s += a * np.sin(2 * np.pi * hz * k * t) * np.exp(-t / z * (hz / 1500) ** 0.4)
    s[:44] *= np.linspace(0, 1, 44)
    return s * np.minimum(1, (t[-1] - t) / 0.05)


def dzwon(hz: float, dl: float = 4.5) -> np.ndarray:
    """Miękki dzwon rurowy: składowe rury, wolne wybrzmienie."""
    t = np.arange(int(dl * FS)) / FS
    s = np.zeros_like(t)
    for k, a, z in ((0.5, 0.25, 1.8), (1.0, 1.0, 1.5), (1.5, 0.35, 1.0), (2.0, 0.55, 0.9), (2.74, 0.22, 0.5), (3.76, 0.12, 0.3)):
        s += a * np.sin(2 * np.pi * hz * k * t) * np.exp(-t / z)
    s[:220] *= np.linspace(0, 1, 220)
    return s * np.minimum(1, (t[-1] - t) / 0.1)


def dodaj(buf: np.ndarray, s: np.ndarray, od: float, glos: float, pan: float) -> None:
    """Dodaj dźwięk po okręgu; pan -1…1 (stała moc)."""
    i = (int(round(od)) + np.arange(len(s))) % len(buf)
    k = (pan + 1) * np.pi / 4
    np.add.at(buf, (i, 0), s * glos * np.cos(k) * 1.414)
    np.add.at(buf, (i, 1), s * glos * np.sin(k) * 1.414)


def poglos(x: np.ndarray, los: np.random.Generator, dl: float = 1.4) -> np.ndarray:
    """Krótki pogłos sali po okręgu (szum gasnący wykładniczo, osobny dla L i P, bez basu)."""
    n = len(x)
    m = int(dl * FS)
    t = np.arange(m) / FS
    out = np.empty_like(x)
    for c in range(2):
        h = los.standard_normal(m) * np.exp(-t / (dl / 5)) * (t > 0.012)
        h = sosfiltfilt(butter(2, [500, 7500], "band", fs=FS, output="sos"), h)
        h /= np.sqrt((h ** 2).sum())
        out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c]) * np.fft.rfft(h, n), n)
    return out


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def najblizszy(pc: int, cel: float) -> int:
    """Dźwięk o danej klasie najbliżej wysokości cel (MIDI)."""
    k = int(round((cel - pc) / 12))
    return pc + 12 * k


def warstwa(n: int, a: dict, metrum: int, ziarno: int) -> tuple[np.ndarray, np.ndarray, list]:
    """Janczary i dzwonki całej pętli. Zwraca (janczary, dzwonki, lista zagranych nut)."""
    los = np.random.default_rng(ziarno)
    b = a["uderzen"]
    u = n / b
    start = a["_ud0"] + a["takt"] * u
    jan = np.zeros((n, 2))
    dz = np.zeros((n, 2))
    pr = probki_janczar()
    wyprzedz = int(0.019 * FS)                              # próbka narasta ok. 20 ms (zmierzone: tak trafia w uderzenie)
    # janczary: każde uderzenie, mocniej na 1 i 3, cicho w połowie
    poprz = -1
    for i in range(b):
        for pol, waga in ((0.0, (1.0, 0.72, 0.9, 0.72)[i % 4] if metrum == 4 else (1.0, 0.65, 0.65)[i % metrum]), (0.5, 0.36)):
            k = int(los.integers(len(pr)))
            k = (k + 1) % len(pr) if k == poprz else k
            poprz = k
            od = start + (i + pol) * u - wyprzedz + los.normal(0, 0.003) * FS
            dodaj(jan, pr[k], od, waga * los.uniform(0.9, 1.08), 0.25 + los.uniform(-0.12, 0.12))
    # dzwonki: zdanie z czterech taktów, co drugie zdanie lżejsze
    akord = a["akordy"]
    ka = a["krok_akordu"]
    gl, minor = a["_ton"]
    skala = [(gl + s) % 12 for s in ([0, 2, 3, 5, 7, 8, 10] if minor else [0, 2, 4, 5, 7, 9, 11])]
    nuty = []

    slychac = a["_slychac"]

    def klasa(p: float, stopien: int) -> int:
        """Klasa dźwięku: życzony składnik akordu, a gdy go w tym takcie prawie nie słychać — najmocniejszy składnik."""
        i = int(p // ka) % len(akord)
        r, m = akord[i]
        c = slychac[i]
        skladniki = [r, (r + (3 if m else 4)) % 12, (r + 7) % 12]
        if stopien == -1:                                    # przejście: sąsiad prymy, ale tylko słyszalny
            sas = [q for q in ((r + 2) % 12, (r + 1) % 12) if q in skala]
            q = max(sas, key=lambda k: c[k]) if sas else r
            return q if c[q] >= 0.5 * c[r] else r
        q = skladniki[stopien % 3]
        naj = max(skladniki, key=lambda k: c[k])
        return q if c[q] >= 0.6 * c[naj] else naj

    def graj(p: float, stopien: int, glos: float, cel: float = 88.0, pan: float = -0.3):
        """stopien: 0 pryma, 1 tercja, 2 kwinta, 3 pryma oktawę wyżej, -1 dźwięk gamy tuż nad prymą."""
        if p >= b:
            return
        pc = klasa(p, stopien)
        w = najblizszy(pc, cel + (12 if stopien == 3 else 0))
        nuty.append((round(p, 2), w, float(slychac[int(p // ka) % len(akord)][pc])))
        dodaj(dz, dzwonek(midi_hz(w)), start + p * u + los.normal(0, 0.002) * FS, glos * los.uniform(0.92, 1.05), pan)

    taktow = int(np.ceil(b / metrum))
    for t in range(taktow):
        p = t * metrum
        zdanie, w4 = (t // 4) % 2, t % 4
        if metrum != 4:
            for q, s in enumerate((0, 1, 2)):
                graj(p + q, s, 0.8 if q == 0 else 0.55)
            continue
        if zdanie == 0:                                      # rytm „kolędowy”: ta-ta-taa, ta-ta-taa, ta-ta-ta—ta, taa
            if w4 in (0, 1):
                for q in (0, 1, 2):
                    graj(p + q, 1, (0.95, 0.8, 1.0)[q])
            elif w4 == 2:
                for q, s in ((0, 1), (1, 2), (2, 0), (3.5, -1)):
                    graj(p + q, s, 0.9 if q != 3.5 else 0.6)
            else:
                graj(p, 1, 1.0)
                for q, s in ((2, 0), (2.5, 1), (3, 2), (3.5, 3)):
                    graj(p + q, s, 0.5, pan=0.35)
        else:                                                # lżej: rozłożony akord, odpowiedź wyżej
            for q, s in ((0, 0), (1, 2), (2, 1), (3, 2)):
                graj(p + q, s, 0.55 if q else 0.75, cel=91.0, pan=0.35)
            if w4 == 3:
                graj(p + 3.5, 3, 0.45, pan=-0.35)
        if w4 == 0:                                          # miękki dzwon na początku zdania
            dodaj(dz, dzwon(midi_hz(najblizszy(klasa(p, 0), 65))), start + p * u, 0.55, 0.0)
    return jan, dz, nuty


def lufs(x: np.ndarray) -> dict:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "p.flac"
        AP.koduj(np.clip(x, -1, 1).astype(np.float32), p, "flac")
        return AP.ebur128(p)


def zrob(nazwa: str, sila: float) -> dict:
    bpm, metrum = GRA.get(nazwa, (100, 4))
    x = wczytaj(nazwa).astype(np.float64)
    a = analiza(x, bpm, metrum)
    jan, dz, nuty = warstwa(len(x), a, metrum, 20261225 + sum(map(ord, nazwa)))
    los = np.random.default_rng(7)
    jan = jan + 0.22 * poglos(jan, los, 0.9)
    dz = dz + 0.45 * poglos(dz, los, 1.8)
    baza = lufs(x)["lufs_zintegrowana"]
    # głośność warstw względem muzyki (LUFS mierzone osobno): janczary -16 LU, dzwonki -10 LU
    pom = {}
    mix = x.copy()
    for klucz, w, cel in (("janczary", jan, -16.0), ("dzwonki", dz, -10.0)):
        w = w / (np.abs(w).max() + 1e-9) * 0.5
        g = 10 ** ((baza + cel - lufs(w)["lufs_zintegrowana"]) / 20) * sila
        mix += w * g
        pom[klucz] = {"wzgledem_muzyki_lu": cel, "szczyt": round(float(np.abs(w * g).max()), 3)}
    p = lufs(mix / max(1.0, np.abs(mix).max()))
    g = min(10 ** ((AP.CEL_LUFS - p["lufs_zintegrowana"]) / 20), 10 ** ((AP.SZCZYT_MAX_DBTP - 0.2 - p["true_peak_dbtp"]) / 20))
    mix = mix / max(1.0, np.abs(mix).max()) * g
    ogg = MUZYKA / (nazwa + "_swieta.ogg")
    AP.koduj(mix.astype(np.float32), ogg, "ogg")
    (MUZYKA / "oryginaly").mkdir(exist_ok=True)
    AP.koduj(mix.astype(np.float32), MUZYKA / "oryginaly" / (nazwa + "_swieta.flac"), "flac")
    got = AP.dekoduj(ogg)
    k = AP.ebur128(ogg)
    # szew: skok między ostatnią a pierwszą próbką wobec zwykłej różnicy sąsiednich próbek
    skok = float(np.abs(mix[0] - mix[-1]).max())
    zwykly = float(np.percentile(np.abs(np.diff(mix[:FS], axis=0)), 95))
    # czy dzwonki trafiają w rytm utworu: przesunięcie najlepszego dopasowania obwiedni warstwy i muzyki
    em, ew = obwiednia(x.mean(axis=1)), obwiednia((jan / np.abs(jan).max()).mean(axis=1))
    kor = np.fft.irfft(np.fft.rfft(em) * np.conj(np.fft.rfft(ew)), len(em))
    q = np.concatenate([kor[-9:], kor[:10]])
    a2 = {k2: v for k2, v in a.items() if not k2.startswith("_")}
    a2["akordy"] = " ".join(NUTY[r] + ("m" if m else "") for r, m in a["akordy"])
    return {"nazwa": nazwa, "dlugosc_s": round(len(x) / FS, 4), "roznica_dlugosci_probek": len(got) - len(x), "analiza": a2,
            "warstwy": pom, "nut": len(nuty),
            # jak mocno brzmi w utworze dźwięk, który gra dzwonek (1 = tak jak przeciętny dźwięk z dwunastu)
            "nuty_w_harmonii": round(float(np.mean([q[2] for q in nuty]) / a["_slychac"].mean()), 2),
            "nuty_poza_harmonia_proc": round(100 * float(np.mean([q[2] < a["_slychac"].mean() for q in nuty])), 1), "gotowy": k, "zwykly_lufs": baza, "skok_na_szwie": round(skok, 4),
            "zwykla_roznica_probek": round(zwykly, 4), "przesuniecie_rytmu_ms": round((int(np.argmax(q)) - 9) * HOP / FS * 1000, 1)}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("co", choices=["analiza", "zrob"])
    p.add_argument("petle", nargs="*")
    p.add_argument("--raport")
    p.add_argument("--sila", type=float, default=1.0)
    o = p.parse_args()
    wyn = []
    for nazwa in o.petle or list(GRA):
        if o.co == "analiza":
            bpm, m = GRA.get(nazwa, (100, 4))
            a = analiza(wczytaj(nazwa).astype(np.float64), bpm, m)
            a["akordy"] = " ".join(NUTY[r] + ("m" if mm else "") for r, mm in a["akordy"])
            w = {"nazwa": nazwa, **{k: v for k, v in a.items() if not k.startswith("_")}}
        else:
            w = zrob(nazwa, o.sila)
        wyn.append(w)
        print(json.dumps(w, ensure_ascii=False), flush=True)
    if o.raport:
        Path(o.raport).write_text(json.dumps(wyn, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
