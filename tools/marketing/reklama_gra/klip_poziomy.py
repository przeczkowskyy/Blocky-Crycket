# -*- coding: utf-8 -*-
"""Krótki film z gry „LV 7 vs LV 999, same boss…”: dwa okna naraz. U góry kot LV 7 walczy ze Strażnikiem i przegrywa, na dole kot LV 999
kończy tę samą walkę jednym ciosem i tańczy obok głowy bossa. Bez lektora, bez obrazów z generatora, liczby obrażeń z gry.

    BC_EDL=klip_poziomy python -B montaz_gra.py out.mp4          # obraz; --klatka jak w reklamie
    python -B klip_poziomy.py dzwiek [--muzyka]                  # ścieżka: same efekty (pod modny dźwięk z aplikacji) albo z naszą muzyką

Górne okno jest zwykłym ujęciem montażu (plik, klucze), dolne dokłada `nakladki()` z własnego źródła. Oba koty uderzają w tej samej chwili (T["cios"]).
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

import montaz_gra as mg
import nakladki as n
from edl import TEMPO_TANCA, uj
from klip_beben import tytul

MUZ = "--muzyka" in sys.argv or os.environ.get("BC_MUZYKA") == "1"
SCIEZKA = os.path.join(mg.M, "muzyka", "k2", "sciezka_muzyka.wav" if MUZ else "sciezka.wav")
TYTUL = "LV 7 vs LV 999, same boss..."
GORA, WAL, TAN = "r2_ko_4", "r2_powrot_12", "r2_koniec_5"
_a, _k, _ko = mg.ev(GORA, "cios", 0, kto="wrog"), mg.ev(GORA, "cios", 0, kto="gracz"), mg.ev(GORA, "cios", -1, kto="wrog")
_b, _c = mg.ev(WAL, "cios", 0, kto="wrog"), mg.ev(WAL, "cios", 0, kto="gracz")
_db = [t for t, naz, _ in mg.dziennik(WAL) if naz == "dobicie"]
_t = mg.ev(TAN, "taniec")
START = _a - 550                                   # Strażnik LV 7 ma już łapę w górze
T = dict(cios=(_k - START) / 1000.0, ko=(_ko - START) / 1000.0, blok_g=(_a - START) / 1000.0)
T["blok_d"] = T["cios"] - (_c - _b) / 1000.0
T["burza"] = T["cios"] + 0.45
T["piorun"] = T["burza"] + 0.78
T["rozpad"] = T["burza"] + 1.40
T["huk"] = T["rozpad"] + 0.92
T["taniec"] = T["huk"] + 0.45
CZAS = round(11.2 * mg.KL) / mg.KL
OKNA = (208, 940)                                  # góra okna LV 7 i okna LV 999; pod spodem zostaje miejsce na opis TikToka
OS, OW = 776, 727                                  # rozmiar okna
WALKA, TANIEC = 0.187, 0.290                       # góra pasa nagrania w oknie: od rogów Strażnika do stóp kota; przy tańcu niżej
UJECIA = [uj(0.0, CZAS, GORA, [(0.0, START), (CZAS, START + CZAS * 1000)], kadr=[(0.0, .5, .5, 1.0), (CZAS, .5, .5, 1.0)], ciosy=[(T["cios"], .7), (T["ko"], 1.5)])]
DOL = [
    uj(0.0, T["burza"], WAL, [(0.0, _b - T["blok_d"] * 1000), (T["blok_d"], _b), (T["cios"], _c), (T["burza"], _c + 450)], kadr=[(0.0, .5, .5, 1.0), (T["burza"], .5, .5, 1.0)],
       ciosy=[(T["blok_d"], .3), (T["cios"], 1.5)]),
    uj(T["burza"], T["rozpad"], WAL, [(T["burza"], _db[0] + 416), (T["piorun"], _db[0] + 1521), (T["piorun"] + .14, _db[0] + 1724), (T["piorun"] + .32, _db[0] + 1816), (T["rozpad"], _db[0] + 1990)],
       kadr=[(T["burza"], .5, .5, 1.0), (T["rozpad"], .5, .5, 1.0)], ciosy=[(T["piorun"], 1.6)]),
    uj(T["rozpad"], T["taniec"], WAL, [(T["rozpad"], _db[1] + 1190), (T["huk"], _db[1] + 2110), (T["taniec"], _db[1] + 2720)], kadr=[(T["rozpad"], .5, .5, 1.0), (T["taniec"], .5, .5, 1.0)], ciosy=[(T["huk"], .9)]),
    uj(T["taniec"], CZAS, TAN, [(T["taniec"], _t + 300), (CZAS, _t + 300 + (CZAS - T["taniec"]) * 1000 / TEMPO_TANCA)], kadr=[(T["taniec"], .5, .5, 1.0), (CZAS, .5, .5, 1.0)], ciosy=[(T["taniec"], .5)], pas=TANIEC),
]
BLYSKI = []
_z = {}


def dolne(t):
    """Klatka dolnego okna w chwili t: drugie źródło, czytane po kolei tak samo jak główne."""
    i = next((j for j, u in enumerate(DOL) if u["od"] <= t < u["do"] - 1e-6), len(DOL) - 1)
    u = DOL[i]
    if _z.get("i") != i:
        if _z.get("z"):
            _z["z"].koniec()
        _z.update(i=i, z=mg.zrodlo(u, t))
    z = _z["z"]
    im = z.chwila(mg.ms_zrodla(u, t) + mg.przesuniecie(u, z.ms, t))
    return mg.poswiata(mg.kadr(im, u, t, z.h - 14)), u.get("pas", WALKA)


def okno(im, pas=WALKA):
    y = int(pas * mg.WY)
    return cv2.resize(im[y:y + int(round(mg.SZ * OW / OS))], (OS, OW), interpolation=cv2.INTER_AREA)


def nakladki(m, k, t, u):
    g = np.asarray(k.convert("RGB"))
    d, pas = dolne(t)
    s = cv2.resize(d[200:1500], (54, 96), interpolation=cv2.INTER_AREA)
    tlo = cv2.resize(cv2.GaussianBlur(s, (0, 0), 6), (m.SZ, m.WY), interpolation=cv2.INTER_CUBIC)
    tlo = (tlo.astype(np.float32) * 0.50).astype(np.uint8)
    x0 = (m.SZ - OS) // 2
    for y, im, p in zip(OKNA, (g, d), (WALKA, pas)):
        cv2.rectangle(tlo, (x0 - 5, y - 5), (x0 + OS + 4, y + OW + 4), (250, 250, 250), -1)
        tlo[y:y + OW, x0:x0 + OS] = okno(im, p)
    k.paste(Image.fromarray(tlo).convert("RGBA"))
    ti = tytul(TYTUL, 68)
    k.paste(ti, (540 - ti.size[0] // 2, 138 - ti.size[1] // 2), ti)
    m.wklej(k, m.napis("LV 7", m.BIALY, 92, .11), x0 + 92, OKNA[0] + 62)
    m.wklej(k, m.napis("LV 999", (255, 150, 250), 92, .11, gradient=(170, 90, 255)), x0 + 148, OKNA[1] + 62, 1 + .22 * math.exp(-max(0, t - T["cios"]) * 6) * (t >= T["cios"]))
    if t >= T["taniec"] + .35:                                                       # żart: dół już skończył, góra jeszcze walczy
        q = T["taniec"] + .35
        m.wklej(k, m.napis("already dancing", m.ZOLTY, 62, .12), 540, OKNA[1] + 176, .5 + .5 * n.wsk(t, q, .24))


def dzwiek():
    """Same efekty z chwil w nagraniach; muzyka tylko w drugiej wersji."""
    E1, E2, E3, ET, MU = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "efekty/t1/", "muzyka/t1/"
    Z1, Z2, sub, s = "efekty/zap1/", "efekty/zap2/", E1 + "sub.wav", []
    gra = os.path.join(mg.REPO, "assets", "audio", "dzwieki") + os.sep

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    d(gra + "sfx_blok_tarcza.wav", T["blok_g"], 0, wyrownaj="szczyt", przed=0.03)
    d(E3 + "bonk.mp3", T["blok_g"], -1, wyrownaj="szczyt", przed=0.03, czas=0.5, wyjscie=0.25)
    d(E3 + "bonk.mp3", T["blok_d"], -7, wyrownaj="szczyt", przed=0.03, czas=0.4, wyjscie=0.2, ton=7)          # LV 999 prawie tego nie czuje
    c = T["cios"]
    d(ET + "zamach.mp3", c - .75, 6, wejscie=0.05, czas=0.9, wyjscie=0.2, wyrownaj="atak")
    d(Z1 + "gra_cios_krytyczny.wav", c, 5, wyrownaj="szczyt", przed=0.04)
    d(E3 + "szing.mp3", c + 0.02, 3, wyrownaj="szczyt", przed=0.05, czas=0.9, wyjscie=0.5)
    d(sub, c, 1, wyrownaj="szczyt", przed=0.03)
    d(ET + "prad.mp3", T["burza"], -2, wyrownaj="atak", czas=0.8, wejscie=0.05, wyjscie=0.2)
    d(E1 + "narastanie.wav", T["piorun"] - 0.02, -9, wyrownaj="szczyt", przed=0.6, czas=0.65, wejscie=0.2, wyjscie=0.03)
    d(E1 + "grzmot_bliski.wav", T["piorun"], 3, wyrownaj="szczyt", przed=0.05, czas=0.95, wyjscie=0.6)
    d(sub, T["piorun"], 1, wyrownaj="szczyt", przed=0.03)
    d(Z2 + "upadek.mp3", T["huk"], 3, wyrownaj="szczyt", przed=0.6, czas=1.3, wejscie=0.1, wyjscie=0.5)
    d(E2 + "deska_pad.mp3", T["huk"] - 0.2, -3, wyrownaj="szczyt", przed=0.05, czas=0.8, wyjscie=0.4)
    d(Z2 + "gra_awans.wav", T["taniec"] + 0.02, -3, wyrownaj="atak", czas=1.2, wyjscie=0.5, ton=5)
    q = T["ko"]
    d(ET + "zamach.mp3", q - .55, 3, wejscie=0.05, czas=0.7, wyjscie=0.15, wyrownaj="atak", ton=-4)
    d(E3 + "bonk.mp3", q, 6, wyrownaj="szczyt", przed=0.03, czas=0.6, wyjscie=0.3, ton=-3)
    d(E3 + "wystrzal.mp3", q, 0, czas=0.9, wyjscie=0.4)
    d(sub, q, 1, wyrownaj="szczyt", przed=0.03)
    d(E2 + "deska_pad.mp3", q + 1.55, -5, wyrownaj="szczyt", przed=0.05, czas=0.6, wyjscie=0.3, ton=3)            # LV 7 ląduje na plecach
    if MUZ:
        d(MU + "moc.mp3", 0.0, -9, "muzyka", od=8.02 - (c % 4.0) if c < 4 else 4.0, czas=c - .02, wejscie=0.002, wyjscie=0.02)
        d(MU + "moc.mp3", c, -4, "muzyka", od=8.02, czas=8.02, wejscie=0.003, wyjscie=0.003)
        d(MU + "moc.mp3", c + 8.02, -4, "muzyka", od=8.02, czas=CZAS - c - 8.02, wejscie=0.003, wyjscie=0.05)  # utwór ma 16 s, końcówka to początek pętli
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[0.0], sciezki=s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("czas %.2f s" % CZAS, {k: round(v, 2) for k, v in T.items()})
    if "dzwiek" in sys.argv:
        os.makedirs(os.path.join(mg.M, "muzyka", "k2"), exist_ok=True)
        p = os.path.join(mg.M, "scenariusze", "k2_sciezka%s.json" % ("_muzyka" if MUZ else ""))
        with open(p, "w", encoding="utf-8") as f:
            json.dump(dzwiek(), f, ensure_ascii=False, indent=1)
        sys.exit(subprocess.run([sys.executable, "-B", os.path.join(mg.REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", os.path.relpath(SCIEZKA, mg.M).replace("\\", "/"),
                                 "--wykres", SCIEZKA[:-4] + ".png"]).returncode)
