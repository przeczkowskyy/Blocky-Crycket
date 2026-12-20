#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Symulacja ukrytej litości na Legendary w kuźni (D-309, Karol 20.12.2026) — na logice gry (logika_kuzni.py: plan
i wykonaj, te same funkcje co serwer), od nowego gracza do pierwszego Legendary.

    python -B swiat/kuznia/symulacja_d309.py                  # 40 000 graczy, dziś (litość) i dawniej (2,5% bez litości)
    python -B swiat/kuznia/symulacja_d309.py --gracze 5000 --ziarno 7

Każdy gracz kuje od nowa (zapis bez licznika), wsad 4 sztuki pierwszego składnika Lasu, losowy slot swojej klasy.
Dwie miary: numer wykucia z pierwszym Legendary albo Unique (to, co zeruje licznik litości — miara modelu D-309)
oraz z pierwszym Legendary (Unique po drodze zeruje licznik, więc ten ogon jest dłuższy, ale gracz ma wtedy Unique).
Ochrona (pierwsze wykucie Rare, Epic po 10 bez Epica) działa jak w grze. Premia drzewka = 0.
Karol 20.12 (zadanie: D-309 litość Legendary).
"""
import argparse
import copy
import os
import random
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import dane as DN  # noqa: E402
import logika_kuzni as LK  # noqa: E402

KLASA = "wojownik"
GRANICA = 1000   # bez litości seria może być bardzo długa — przerwij po tylu wykuciach (liczy się jako GRANICA)


def dane_dawne(D):
    """Dane sprzed D-309: Legendary 2,5%, Common 63,5%, bez litości (do porównania)."""
    S = copy.deepcopy(D)
    S["szanse"]["stale"] = dict(S["szanse"]["stale"], common=63.5, legendary=2.5)
    S["ochrona"] = {k: v for k, v in S["ochrona"].items() if k != "litosc"}
    return S


def do_legendy(D, rnd, sloty, sid):
    """Numer wykucia nowego gracza z pierwszym Legendary albo Unique i z pierwszym Legendary."""
    tok = {k: 99 for k in D["kolejnoscKrain"]}
    wsad = {sid: 4}
    d = LK.dodaj_skladniki(D, LK.nowe(D), wsad)
    n_stat = len(D["statystyki"])
    pierwsza = None
    for i in range(1, GRANICA + 1):
        ok, pl = LK.plan(D, d, KLASA, "las", rnd.choice(sloty), wsad, tok, 10)
        if not ok:
            raise RuntimeError(pl)
        d, e, _n = LK.wykonaj(D, d, pl, wsad, [rnd.random() for _ in range(6 + 2 * n_stat)], 0)
        if pierwsza is None and LK.ranga(D, e["rzadkosc"]) >= LK.ranga(D, "legendary"):
            pierwsza = i
        if e["rzadkosc"] == "legendary":
            return pierwsza, i
        d["egzemplarze"] = []                          # sprzedane — limit egzemplarzy nie przeszkadza
        d = LK.dodaj_skladniki(D, d, wsad)
    return pierwsza or GRANICA, GRANICA


def centyl(v, q):
    s = sorted(v)
    return s[min(len(s) - 1, int(q * len(s)))]


def licz(D, gracze, ziarno):
    rnd = random.Random(ziarno)
    sloty = [s for s in D["sloty"] if LK.pula(D, KLASA, s, "las")]
    sid = D["skladniki"][0]["id"]
    pary = [do_legendy(D, rnd, sloty, sid) for _ in range(gracze)]
    return {m: miary([p[i] for p in pary]) for i, m in enumerate(("legendaLubUnique", "legenda"))}


def miary(w):
    return {"gracze": len(w), "srednia": sum(w) / len(w), "mediana": centyl(w, 0.5), "p90": centyl(w, 0.9),
            "p99": centyl(w, 0.99), "maks": max(w), "ponad100": sum(1 for x in w if x > 100) / len(w)}


def opis(nazwa, r):
    return ("%-28s średnio %5.1f · mediana %3d · 90%% graczy do %3d · 99%% do %3d · najdłużej %4d · ponad 100: %.2f%%"
            % (nazwa, r["srednia"], r["mediana"], r["p90"], r["p99"], r["maks"], 100 * r["ponad100"]))


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gracze", type=int, default=40000)
    ap.add_argument("--ziarno", type=int, default=309)
    ap.add_argument("--bez-dawnych", action="store_true", help="tylko dzisiejsze dane (z litością)")
    a = ap.parse_args(argv)
    D = DN.podstawa()
    print("Wykucia do pierwszego Legendary, %d graczy (logika gry, ziarno %d):" % (a.gracze, a.ziarno))
    teraz = licz(D, a.gracze, a.ziarno)
    dawniej = None if a.bez_dawnych else licz(dane_dawne(D), a.gracze, a.ziarno)
    for m, tytul in (("legendaLubUnique", "do Legendary albo Unique"), ("legenda", "do samego Legendary")):
        print(tytul + ":")
        print("  " + opis("D-309 (2% + litość od 61.)", teraz[m]))
        if dawniej:
            print("  " + opis("dawniej (2,5%, bez litości)", dawniej[m]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
