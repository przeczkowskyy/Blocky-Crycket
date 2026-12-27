#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ścieżka dźwiękowa odcinka 4: pochodne efekty, plan i miks (tools/marketing/sciezka.py). Media poza repozytorium, jak w dzwiek2.py.

    python -B swiat/serial_film/dzwiek4.py            # -> <marketing>/muzyka/s1e4/sciezka.wav + wykres
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy import signal

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasy4 import CZAS, KONIEC, LEKTOR, T, TAKT, UJECIA  # noqa: E402
from dzwiek2 import M, REPO, SR, ff, poglos, wczytaj, zapisz  # noqa: E402

E1, E2, E3, E4, G4 = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "efekty/s1e4/", "lektor/s1e4/"
# wyrównanie głosów do ok. -18,5 dB (zmierzone w miksie): szepty w górę, babcia w dół, okrzyk „MILKMAN” trochę głośniej
GLOS = {"n01b": 0, "n02b": 2.5, "n03a": 3.5, "babcia6a_1": -1.5, "n04a": 1, "babcia6a_2": -0.5, "s1": 3, "babcia6a_3": 1, "babcia7_1": 0.5, "c02a": 0.5,
        "babcia6a_5": -0.5, "c03a": 1, "c04a": 4, "babcia6a_6": -0.5, "c05a": 1.5, "ojciecb": 4.5}


def pochodne():
    # „Where… is… the boy?”: kamień Strażnika, a pod każdym słowem miękki głos z odcinka 2, spóźniony o jedną klatkę
    a, b = wczytaj(G4 + "s1.wav"), wczytaj(G4 + "g1.wav")
    x = np.zeros((int(3.6 * SR), 2))
    x[:int(3.3 * SR), :] += (a[:int(3.3 * SR)] * np.minimum(1, np.arange(int(3.3 * SR))[::-1] / (0.05 * SR)))[:, None]
    g = np.zeros(len(x))
    for (s0, _), (g0, g1) in zip([(0.0, 1.2), (1.24, 2.08), (2.12, 2.46), (2.48, 3.3)], [(0.0, 1.0), (1.06, 1.9), (2.08, 2.3), (2.36, 3.09)]):
        w = b[int(g0 * SR):int(g1 * SR)].copy()
        m = int(0.012 * SR)
        w[:m] *= np.linspace(0, 1, m)
        w[-m:] *= np.linspace(1, 0, m)
        k = int((s0 + 0.045) * SR)
        g[k:k + len(w)] += w[:len(g) - k]
    kamien, syk = poglos(x[:, 0], 1.5, 1500, 0.16), poglos(g, 2.8, 2600, 0.42)
    n = max(len(kamien), len(syk))
    y = np.zeros((n, 2))
    y[:len(kamien)] += kamien
    y[:len(syk)] += 0.62 * syk
    zapisz(E4 + "p_s1.wav", y[:int(5.2 * SR)], 0.85)
    # trzy warknięcia w ciemności: początek jednego nagrania, za każdym razem inny wilk
    for i, p in enumerate((0.72, 0.84, 0.62)):
        ff(E4 + "warkot.mp3", E4 + "p_wark%d.wav" % i, "atrim=0.33:0.80,asetpts=PTS-STARTPTS,asetrate=48000*%.2f,aresample=48000,afade=t=in:d=0.08,"
           "areverse,afade=t=in:d=0.25,areverse,lowpass=f=2600,volume=5dB" % p)
    # drut powoli po drucie: szum pobudza cztery metalowe rezonanse, ruch „przyklej i puść”
    rng = np.random.default_rng(4)
    t = np.arange(int(1.45 * SR)) / SR
    sz = rng.normal(0, 1, len(t)) * (0.35 + 0.65 * (np.sin(2 * np.pi * np.cumsum(34 + 22 * t + 6 * np.sin(9 * t)) / SR) > 0.2))
    z = np.zeros(len(t))
    for f, w in ((2150, 1.0), (3630, 0.8), (5480, 0.5), (7900, 0.25)):
        ph = 2 * np.pi * np.cumsum(f * 2 ** (1.6 * t / t[-1] / 12)) / SR
        ob = signal.lfilter(*signal.butter(2, 60 / (SR / 2)), sz)
        z += w * ob * np.sin(ph)
    zapisz(E4 + "p_zgrzyt.wav", poglos(z * np.clip(t / 0.25, 0, 1) * np.clip((t[-1] - t) / 0.12, 0, 1), 0.9, 7000, 0.12), 0.5)
    # duma: rośnie do akordu i potyka się na „milkman” jak zatrzymana taśma
    d = wczytaj_mp3("muzyka/s1e4/duma.mp3")
    start = 7.72 - (T["akord"] - 50.75)                                          # akord z nagrania (7,72 s) ma wypaść w T["akord"]
    dl, st = T["milkman"] - 0.16 - 50.75, 0.62
    n1, n2 = int(dl * SR), int(st * SR)
    predk = np.r_[np.ones(n1), np.linspace(1, 0, n2) ** 1.4]
    poz = start * SR + np.cumsum(predk)
    idx = np.arange(len(d))
    zapisz(E4 + "p_duma.wav", np.stack([np.interp(poz, idx, d[:, k]) for k in (0, 1)], 1) * np.r_[np.ones(n1), np.linspace(1, 0.25, n2)][:, None], 0.8)
    ff(E4 + "pstryk.mp3", E4 + "p_pstryk.wav", "volume=20dB,alimiter=limit=0.8")
    ff(E4 + "skomlenie.mp3", E4 + "p_skomlenie.wav", "atrim=0.47:0.80,asetpts=PTS-STARTPTS,asetrate=48000*0.86,aresample=48000,volume=20dB,alimiter=limit=0.8")
    ff(E4 + "scieg.mp3", E4 + "p_zip.wav", "atrim=0.66:1.08,asetpts=PTS-STARTPTS,volume=13dB,alimiter=limit=0.8")
    ff(E4 + "skrzynia.mp3", E4 + "p_ciagnie.wav", "atrim=0.0:1.45,asetpts=PTS-STARTPTS,highpass=f=60,volume=27dB,alimiter=limit=0.7")
    ff(E4 + "skrzynia.mp3", E4 + "p_wieko.wav", "atrim=2.60:3.95,asetpts=PTS-STARTPTS,volume=11dB,alimiter=limit=0.8")
    ff(E4 + "skrzynia.mp3", E4 + "p_zamek.wav", "atrim=4.40:4.75,asetpts=PTS-STARTPTS,asetrate=48000*0.85,aresample=48000,volume=15dB,alimiter=limit=0.8")
    # kichnięcie środkowego wilka: jedno „a-psik” z trzech, bez podnoszenia tonu (Blocky brzmi wyżej)
    ff(G4 + "kichb_surowy.mp3", E4 + "p_kich.wav", "atrim=0.60:1.14,asetpts=PTS-STARTPTS,aresample=48000,asetrate=48000*1.08,aresample=48000,highpass=f=150,volume=2dB")
    # Blocky szpera w skrzyni: papier i wełna (krótkie szelesty) i trzy miękkie stuknięcia o drewno
    y = np.zeros(int(1.9 * SR))
    for k in np.sort(rng.uniform(0.02, 1.6, 17)):
        u = np.arange(int(rng.uniform(0.05, 0.16) * SR)) / SR
        lo = rng.uniform(900, 2600)
        h = signal.lfilter(*signal.butter(2, [lo / (SR / 2), min(9500, lo * 3.2) / (SR / 2)], "band"), rng.normal(0, 1, len(u)))
        i = int(k * SR)
        y[i:i + len(u)] += h * np.sin(np.pi * u / u[-1]) ** 1.5 * rng.uniform(0.25, 1.0)
    for k in (0.22, 0.85, 1.38):
        u = np.arange(int(0.12 * SR)) / SR
        y[int(k * SR):int(k * SR) + len(u)] += np.sin(2 * np.pi * (170 - 300 * u) * u) * np.exp(-u * 42) * 0.8
    zapisz(E4 + "p_grzebie.wav", poglos(y, 0.4, 3000, 0.12), 0.45)
    ff(E1 + "druty.wav", E4 + "p_druty.wav", "volume=12dB,alimiter=limit=0.8")


def wczytaj_mp3(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", os.path.join(M, p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).astype(float)


def plan():
    s = []

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    for n, t in LEKTOR.items():
        if n == "s1":
            d(E4 + "p_s1.wav", t, GLOS[n], "lektor", wyrownaj="atak", czas=4.6, wyjscie=1.2)
        else:
            d(G4 + n + ".wav", t, GLOS.get(n, 0),
              "lektor", wyrownaj="atak")
    smutek, groza, druty = "muzyka/s1e1/smutek.mp3", "muzyka/s1e1/groza.mp3", "muzyka/s1e4/druty.mp3"
    sub, serce, noc = E1 + "sub.wav", E1 + "serce.wav", E2 + "p_noc.wav"
    pod = dict(sciszaj_pod="lektor")
    # 1: paszcza leci w zwolnionym tempie; wszystko staje na drucie i w tej ciszy pada „into ONE sweater”
    d(E4 + "warkot.mp3", 0.0, -2, od=0.15, czas=T["stop"], ton=-5, wejscie=0.02, wyjscie=0.03, o_db=8, **pod)
    d(druty, 0.0, -8, "muzyka", bpm=150, uderzenie=32, czas=T["stop"] - 0.02, wejscie=0.01, wyjscie=0.02, o_db=4, **pod)
    d(E3 + "szing.mp3", T["stop"], 4, wyrownaj="szczyt", przed=0.02, czas=1.5, wyjscie=1.0, o_db=8, **pod)
    d(sub, T["stop"], -8, wyrownaj="szczyt", przed=0.03, czas=0.9, wyjscie=0.6)
    # 2-4: noc przy dziurze; groza rośnie i urywa się tuż przed „Bonk?”
    d(noc, 3.65, -19, czas=11.5, wejscie=0.3, wyjscie=1.0, o_db=3, **pod)
    d(groza, 3.65, -12, "muzyka", od=2.0, czas=T["bonk"] - 0.15 - 3.65, wejscie=0.2, wyjscie=0.03, o_db=4, **pod)
    d(E3 + "korzen.mp3", 3.65, -12, od=0.1, czas=2.4, ton=-2, wejscie=0.1, wyjscie=0.8, o_db=4, **pod)
    d(serce, 3.8, -2, czas=2.6, wejscie=0.1, wyjscie=0.3, o_db=3, **pod)
    d(E3 + "gasna.mp3", T["gasnie"], -4, od=3.0, czas=0.9, wyrownaj="szczyt", przed=0.12, wyjscie=0.5, ton=-3, o_db=3, **pod)
    d(E2 + "swiecenie.wav", list(T["mruga"]), -13, od=1.2, czas=0.12, wejscie=0.01, wyjscie=0.05)
    d(E4 + "p_chor.wav", T["fiolet"] - 1.25, -9, czas=5.0, wejscie=0.3, wyjscie=1.5, o_db=3, **pod)
    d(sub, T["fiolet"], -5, wyrownaj="szczyt", przed=0.05)
    d(E3 + "korzen.mp3", T["odsuwa"], -4, od=0.1, czas=1.4, ton=-1, wejscie=0.05, wyjscie=0.4)
    d(E3 + "pomruk.mp3", T["odsuwa"], 0, od=0.9, czas=1.6, wejscie=0.2, wyjscie=0.7)
    for i, q in enumerate(T["oczy"]):
        d(E4 + "p_wark%d.wav" % i, q, (0, 1, 2)[i], wejscie=0.03)
        d(E4 + "p_scieg.wav", q, -16, ton=(-7, -5, -9)[i], czas=0.3, wyjscie=0.2)
    d(G4 + "malya.wav", T["bonk"] - 1.52, 0, "glosy", wyrownaj="atak")
    # 5-6: okulary, gwizd pojedynku (początek kołysanki taty), drut o drut… i zupełna cisza
    d("efekty/zap1/wiatr.mp3", 14.05, 2, czas=T["cisza"] - 14.05, wejscie=0.6, wyjscie=0.35, o_db=3, **pod)
    d(E4 + "p_okulary.wav", [T["okulary"], T["na_nos"]], 2)
    d(E4 + "p_pojedynek.wav", 16.30, -9, czas=T["cisza"] - 16.30, wejscie=0.02, wyjscie=0.5)
    d(E4 + "p_zgrzyt.wav", T["zgrzyt"], -8, czas=1.6, wyjscie=0.2)
    # 7: trzy uderzenia; rytm wybija maszyna do szycia, ostatni akord zaciska włóczkę
    w0, fin = T["walka"], T["final"]
    d(druty, w0, -1, "muzyka", bpm=150, uderzenie=6, czas=fin - w0 + 0.32, wejscie=0.004, wyjscie=0.22, o_db=8, **pod)
    d(E4 + "p_maszyna.wav", w0, -10, czas=T["petla"][0] - w0, wejscie=0.05, wyjscie=0.01)
    d(E4 + "p_maszyna.wav", T["petla"][0], -5, czas=T["skok"][1] - T["petla"][0], wejscie=0.004, wyjscie=0.01)
    d(E4 + "p_maszyna.wav", T["petla"][1], -4, czas=fin - T["petla"][1] - 0.1, wejscie=0.004, wyjscie=0.01, o_db=9, **pod)
    for i, q in enumerate(T["skok"]):
        d(E4 + "skok.mp3", q, (1, 0, 0)[i], od=0.12, czas=0.75, ton=(-2, 1, -4)[i], wejscie=0.02, wyjscie=0.2)
    for i, q in enumerate(T["petla"]):
        d(E4 + "p_zip.wav", q - 0.14, 3, czas=0.42, ton=(0, 2, 4)[i], wyjscie=0.1)
        d(E4 + "p_scieg.wav", q, 0, wyrownaj="szczyt", przed=0.01)
        d(sub, q, -10, wyrownaj="szczyt", przed=0.02, czas=0.5, wyjscie=0.3)
    d(E4 + "p_skomlenie.wav", T["petla"][0] + 0.16, -7, ton=4, wejscie=0.01)                     # zdziwione „hm?” pierwszego wilka: nic go nie boli
    d(E4 + "zaciska.mp3", fin, 4, wyrownaj="szczyt", przed=1.9, czas=0.5, wejscie=0.5, wyjscie=0.25, o_db=9, **pod)
    d(sub, fin, -3, wyrownaj="szczyt", przed=0.03, czas=1.1, wyjscie=0.7)
    # 8-9: kurz opada; cisza robi z „They looked cold.” puentę
    d(E3 + "pranie.mp3", T["kurz"], 4, czas=0.7, wyjscie=0.4, wyrownaj="atak", ton=-4)
    d(noc, 28.9, -13, od=3.0, czas=8.6, wejscie=0.6, wyjscie=0.1, o_db=2, **pod)
    d(E4 + "p_plus99.wav", T["plus99"], -4, czas=2.2, wyjscie=0.8)
    d(E4 + "p_skomlenie.wav", T["skomle"], -3, wejscie=0.02)
    d(E4 + "p_kich.wav", T["kicha"], 1, "glosy", wyrownaj="atak")
    d(E3 + "chrup.mp3", T["nitka"], -9, od=0.50, czas=0.11, ton=9, wyjscie=0.05)
    # 10: to nie on mówi
    d(sub, T["oko"], -2, wyrownaj="szczyt", przed=0.05)
    d(E4 + "p_fiolet.wav", 37.35, -9, "muzyka", czas=6.3, wejscie=0.05, wyjscie=0.06, o_db=3, **pod)
    d(E3 + "pomruk.mp3", 37.4, -1, od=0.9, czas=3.0, wejscie=0.1, wyjscie=1.2, o_db=6, **pod)
    d(serce, 41.3, -2, czas=2.3, wejscie=0.2, wyjscie=0.1, o_db=3, **pod)
    # 11: korek z wilków
    d(noc, 43.65, -13, od=3.0, czas=3.2, wejscie=0.02, wyjscie=0.1)
    d(E4 + "p_pstryk.wav", T["pstryk"], 1, wyrownaj="szczyt", przed=0.03)
    d(E3 + "korek.mp3", T["korek"], 1, wyrownaj="szczyt", przed=0.72, czas=0.3, ton=-4, wejscie=0.05, wyjscie=0.15)
    d(E3 + "bonk.mp3", T["korek"] + 0.02, -5, wyrownaj="szczyt", przed=0.03, czas=0.4, ton=-5, wyjscie=0.2)
    d(E4 + "ogon.mp3", list(T["ogon"]), 1, od=0.44, czas=0.22, wejscie=0.01, wyjscie=0.1)
    # 12-13: izba, skrzynia, duma i potknięcie na „milkman”
    d(E1 + "ogien.wav", 46.85, 8, czas=7.8, wejscie=0.1, wyjscie=0.8)
    d(E1 + "ogien.wav", 54.0, 8, czas=7.8, wejscie=0.8, wyjscie=0.8)
    d(E1 + "ogien.wav", 61.0, 8, czas=6.6, wejscie=0.8, wyjscie=1.0)
    d(E4 + "p_ciagnie.wav", T["skrzynia"], -6, czas=1.3, wejscie=0.05, wyjscie=0.2)
    d(E4 + "p_zamek.wav", T["zamek"], 2, wyrownaj="szczyt", przed=0.05)
    d(E4 + "p_wieko.wav", T["wieko"], -7, czas=1.2, wejscie=0.05, wyjscie=0.3, o_db=4, **pod)
    d(E4 + "p_duma.wav", 50.75, -4, "muzyka", wejscie=0.4, wyjscie=0.05, o_db=5, **pod)
    d("efekty/zap2/gra_awans.wav", T["medal"], -13, czas=1.3, wyjscie=0.7, o_db=4, **pod)
    # 14: druty stukają i milkną, gdy pada pytanie o tatę (ten sam znak co w odcinkach 1 i 2)
    d(E4 + "p_druty.wav", 58.2, -6, czas=T["druty_stop"] - 58.2, wejscie=0.05, wyjscie=0.02, o_db=3, **pod)
    d(smutek, T["druty_stop"] + 0.15, -8, "muzyka", od=5.6, czas=67.0 - T["druty_stop"], wejscie=1.2, wyjscie=1.2, o_db=3, **pod)
    # 15: Blocky w skrzyni
    d(E4 + "p_grzebie.wav", T["grzebie"], -7, czas=1.9, wejscie=0.05, wyjscie=0.3, o_db=4, **pod)
    d(E2 + "przeciska.mp3", T["plop"], 10, wyrownaj="szczyt", przed=0.35, czas=0.4, wyjscie=0.2)
    # 16-17: zdjęcie i kołysanka; ostatnia nuta zostaje pytaniem
    d(E1 + "pozytywka.wav", T["zdjecie"], -11, "muzyka", czas=T["glos_taty"] - 0.25 - T["zdjecie"], wejscie=0.05, wyjscie=1.2, o_db=5, **pod)
    d(E1 + "ogien.wav", 67.0, 3, czas=7.8, wejscie=0.6, wyjscie=0.8)
    d(E2 + "swiecenie.wav", T["swiatlo"], -18, czas=4.0, wejscie=0.3, wyjscie=1.4, o_db=5, **pod)
    # 18: głos taty z małego ciała; pod spodem nic
    d(serce, 79.3, -5, czas=1.5, wejscie=0.2, wyjscie=0.05)
    d(sub, KONIEC + 0.05, -3, wyrownaj="szczyt", przed=0.05, czas=1.4, wyjscie=0.9)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[u[1] for u in UJECIA], siatka=dict(od=w0, do=fin, krok=TAKT, grupa="muzyka"), sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pochodne()
    p = os.path.join(M, "scenariusze", "s1e4_sciezka.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(), f, ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie",
                             "muzyka/s1e4/sciezka.wav", "--stemy", "--wykres", os.path.join(M, "muzyka", "s1e4", "sciezka.png")]).returncode)
