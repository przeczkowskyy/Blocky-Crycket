#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Symulacja szczęścia w kuźni (D-323, Paweł 22.12.2026): ile Legendary wypada przed zmianą i po niej — na logice gry
(logika_kuzni.py: ocena, litość, losowanie), z łupem z walk jak w symulacja_d283.py (3 krainy × 250 walk).

    python -B swiat/kuznia/symulacja_d323.py [--gracze 300] [--ziarno 323] [--polityka minimum|pelny]

Cztery warianty: dawniej (bez premii), składniki (rzadkie i Strażnik, D-323), to samo z premią za liczbę sztuk (D-327,
Paweł 23.12.2026) i wszystko razem z heksem LUCKY FORGE 5/5 (+2 punkty od początku, czyli górna granica). Gracz „minimum” kuje po 4 sztuki, „pelny” zbiera do 16 i wrzuca najlepsze składniki.
"""
import argparse
import copy
import os
import random
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import dane as DN  # noqa: E402
import logika_kuzni as LK  # noqa: E402
import symulacja_d283 as S3  # noqa: E402


def wsad(D, zapas, cel):
    """Najlepsze składniki najdalszej krainy z zapasu, do `cel` sztuk; None = za mało."""
    G = D["granice"]
    jest = [s for s in D["skladniki"] if zapas.get(s["id"], 0) > 0]
    jest.sort(key=lambda s: (D["krainy"][s["kraina"]]["nr"], s["pozycja"]), reverse=True)
    w, razem = {}, 0
    for s in jest[:G["sloty"]]:
        n = min(zapas[s["id"]], G["stos"], cel - razem)
        if n > 0:
            w[s["id"]] = n
            razem += n
    return w if razem >= G["min"] else None


def gracz(D, cel, premia, rnd):
    dane, zapas, legend, walka, pierwsza, wykuc = LK.nowe(D), {}, 0, 0, None, 0
    for k, n_walk, _p0, _p1 in S3.KRAINY:
        sk = S3.skladniki_krainy(D, k)
        zw = [s for s in sk if s["ranga"] == "zwykly"]
        rz = next(s for s in sk if s["ranga"] == "rzadki")
        st = next(s for s in sk if s["ranga"] == "straznik")
        for i in range(n_walk):
            walka += 1
            x = rnd.random()
            s = zw[min(len(zw) - 1, i * len(zw) // n_walk)] if x < S3.MIESZANKA[0] else (
                rz if x < S3.MIESZANKA[0] + S3.MIESZANKA[1] else st)
            sid, ile = LK.lup_skladnikow(D, s["gatunek"], "wygrana", rnd.random())
            zapas[sid] = zapas.get(sid, 0) + ile
            while sum(zapas.values()) >= cel:
                w = wsad(D, zapas, cel)
                if w is None:
                    break
                ok, o = LK.ocena(D, dane, None, w)
                assert ok, o
                sz = LK.szanse_stale(D, LK.premia_razem(D, premia, o["kraina"], w))
                sz = LK.szanse_z_gwarancja(D, LK.szanse_z_litoscia(D, sz, LK.litosc(D, dane)), LK.gwarancja(D, dane))
                r = LK.losuj_rzadkosc(D, sz, rnd.random())
                for a, n in w.items():
                    zapas[a] -= n
                wykuc += 1
                dane["wykuc"] += 1
                dane["bezEpika"] = 0 if LK.ranga(D, r) >= LK.ranga(D, "epic") else dane["bezEpika"] + 1
                dane["bezLegendy"] = 0 if LK.ranga(D, r) >= LK.ranga(D, "legendary") else dane.get("bezLegendy", 0) + 1
                if r == "legendary":
                    legend += 1
                    pierwsza = pierwsza or walka
    return legend, pierwsza or walka, wykuc


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gracze", type=int, default=300)
    ap.add_argument("--ziarno", type=int, default=323)
    ap.add_argument("--polityka", choices=["minimum", "pelny"], default="pelny")
    a = ap.parse_args()
    D = DN.podstawa()
    dawne = copy.deepcopy(D)
    dawne["szanse"]["skladniki"].update(naSztuke={}, maks=0)
    dawne["szanse"].pop("ilosc", None)
    d323 = copy.deepcopy(D)
    d323["szanse"].pop("ilosc", None)
    cel = D["granice"]["min"] if a.polityka == "minimum" else D["granice"]["max"]
    print("Wsad %d sztuk, %d graczy, %d walk w 3 krainach:" % (cel, a.gracze, sum(k[1] for k in S3.KRAINY)))
    for nazwa, dd, pr in (("dawniej", dawne, None), ("składniki", d323, None), ("+ liczba sztuk", D, None), ("+ heks 5/5", D, {"legendary": 2})):
        rnd = random.Random(a.ziarno)
        w = [gracz(dd, cel, pr, rnd) for _ in range(a.gracze)]
        pierw = sorted(x[1] for x in w)
        print("  %-22s Legendary na gracza %5.2f · wykuć %5.1f · bez żadnej %4.1f%% · pierwsza: mediana po %d walkach" % (
            nazwa, sum(x[0] for x in w) / len(w), sum(x[2] for x in w) / len(w),
            100 * sum(1 for x in w if x[0] == 0) / len(w), pierw[len(pierw) // 2]))


if __name__ == "__main__":
    main()
