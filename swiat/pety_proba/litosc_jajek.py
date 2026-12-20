#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ukryta litość na legendarnego peta w jajkach (D-309, Karol 20.12.2026) — model przed / po na logice gry.

    python -B swiat/pety_proba/litosc_jajek.py                   # 40 000 graczy na jajko, tabela Markdown
    python -B swiat/pety_proba/litosc_jajek.py --graczy 100000 --ziarno 7 --md wynik.md

„Przed” = jajko z dzisiejszymi szansami z tools/walka/progresja.py (legendarny 2%) bez litości, „po” = jajko z danych
gry (DanePetow: szanse bazowe z ustawienia.json → litosc i wpis litości). Każdy gracz otwiera jajko, aż wypadnie
legendarny — losowanie i licznik idą przez te same funkcje, których używa serwer (logika_petow.losuj z licznikiem,
licznik_po; lustro LogikaPetow.luau). Liczy: średnią, medianę, 90. i 99. percentyl i najdłuższe czekanie (w otwarciach
jajka), do tego dokładne wartości z rozkładu (średnia, 90. percentyl, gwarancja = otwarcie, przy którym szansa
dochodzi do 100%) i udział rzadkości w długiej serii (rzadki łup zostaje tak samo rzadki). Propozycja, nie kanon
— liczby w ustawienia.json (litosc).
"""
import argparse
import copy
import os
import random
import statistics
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (TU, os.path.join(REPO, "tools", "walka")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane_petow as DP  # noqa: E402
import logika_petow as LP  # noqa: E402
import progresja  # noqa: E402


def jajko_przed(j):
    """Jajko z dzisiejszymi szansami (progresja.py) i bez litości."""
    k = copy.deepcopy(j)
    k.pop("litosc", None)
    k["szanse"] = [{"pet": p, "szansa": s} for p, s in zip(j["pula"], progresja.ZALOZENIA["szanse_jajka"])]
    return k


def legendarny(D, j):
    return j["pula"][-1]


def czekanie(D, j, los, limit=100000):
    """Otwarcia jajka do pierwszego legendarnego (licznik od zera, jak nowy gracz)."""
    cel, n = legendarny(D, j), 0
    for i in range(1, limit + 1):
        pet = LP.losuj(D, j, los.random(), n)
        n = LP.licznik_po(D, j, n, pet)
        if pet == cel:
            return i
    return limit


def kwantyl(dane, q):
    d = sorted(dane)
    return d[min(len(d) - 1, max(0, int(q * len(d) + 0.5) - 1))]


def rozklad(D, j, maks=100000):
    """Dokładnie z szans (bez losowania): średnia, 90. percentyl, gwarancja (otwarcie ze 100%) albo None."""
    cel, S, srednia, p90, gwar = legendarny(D, j), 1.0, 0.0, None, None
    for n in range(maks):
        srednia += S
        p = next(s["szansa"] for s in LP.szanse_z_litoscia(D, j, n) if s["pet"] == cel)
        S2 = S * (1.0 - p)
        if p90 is None and S2 <= 0.1:
            p90 = n + 1
        if p >= 1.0 - 1e-12:
            gwar = n + 1
            break
        S = S2
        if S < 1e-15 and LP.litosc(D, j) is None:
            break
    return srednia, p90, gwar


def udzialy(D, j, los, otwarc=400000):
    """Udział każdej rzadkości w długiej serii otwarć jednego gracza (licznik działa, legendarny go zeruje)."""
    licz, n = {p: 0 for p in j["pula"]}, 0
    for _ in range(otwarc):
        pet = LP.losuj(D, j, los.random(), n)
        n = LP.licznik_po(D, j, n, pet)
        licz[pet] += 1
    return {p: licz[p] / float(otwarc) for p in j["pula"]}


def statystyki(w):
    return {"srednia": statistics.mean(w), "mediana": statistics.median(w), "p90": kwantyl(w, 0.9),
            "p99": kwantyl(w, 0.99), "maks": max(w)}


def model(graczy, ziarno):
    D = DP.dane_z_przypadkami()
    wyniki = []
    for nr, j in enumerate(D["jajka"]):
        przed = jajko_przed(j)
        los = random.Random(ziarno * 1000 + nr)
        wp = [czekanie(D, przed, los) for _ in range(graczy)]
        wn = [czekanie(D, j, los) for _ in range(graczy)]
        wyniki.append({"jajko": j, "przed": statystyki(wp), "po": statystyki(wn),
                       "rozklad_przed": rozklad(D, przed), "rozklad_po": rozklad(D, j),
                       "udzialy_przed": udzialy(D, przed, random.Random(ziarno + 77 + nr)),
                       "udzialy_po": udzialy(D, j, random.Random(ziarno + 77 + nr))})
    return D, wyniki


def f(x, miejsc=1):
    return ("%.*f" % (miejsc, x)).replace(".", ",")


def raport(D, wyniki, graczy, ziarno, sekund):
    w = ["## Ukryta litość jajek (D-309) — model przed / po, %d graczy na jajko" % graczy, "",
         "Otwarcia jajka do pierwszego legendarnego peta (licznik od zera). Przed: dzisiejsze szanse "
         "(legendarny %s) bez litości. Po: dane gry." % LP.procent(progresja.ZALOZENIA["szanse_jajka"][-1]), "",
         "| Jajko | Litość (baza · od · krok) | Średnia przed → po | Mediana | 90. percentyl | 99. percentyl | "
         "Najdłużej (%d graczy) | Gwarancja |" % graczy,
         "|---|---|---|---|---|---|---|---|"]
    for x in wyniki:
        j, a, b = x["jajko"], x["przed"], x["po"]
        L = LP.litosc(D, j)
        baza = next(s["szansa"] for s in j["szanse"] if s["pet"] == legendarny(D, j))
        opis = ("%s · od %d. · +%s pkt %%" % (LP.procent(baza), L["od"], f(100 * L["krok"]))) if L else "brak"
        g = x["rozklad_po"][2]
        w.append("| %s | %s | %s → **%s** | %d → %d | %d → **%d** | %d → %d | %d → **%d** | %s |" % (
            j["nazwa"], opis, f(a["srednia"]), f(b["srednia"]), a["mediana"], b["mediana"], a["p90"], b["p90"],
            a["p99"], b["p99"], a["maks"], b["maks"], ("%d. otwarcie" % g) if g else "—"))
    w.append("")
    w.append("Dokładnie z szans (bez losowania): " + "; ".join(
        "%s średnia %s → %s, 90. percentyl %d → %d" % (x["jajko"]["nazwa"], f(x["rozklad_przed"][0], 2),
                                                       f(x["rozklad_po"][0], 2), x["rozklad_przed"][1],
                                                       x["rozklad_po"][1]) for x in wyniki) + ".")
    w.append("")
    w.append("Udział rzadkości w długiej serii otwarć (400 tys., licznik działa): " + "; ".join(
        "%s: %s" % (x["jajko"]["nazwa"], ", ".join(
            "%s %s → %s" % (D["rzadkosci"][i]["nazwa"], f(100 * x["udzialy_przed"][p], 2), f(100 * x["udzialy_po"][p], 2))
            for i, p in enumerate(x["jajko"]["pula"]))) for x in wyniki[:1]) +
        " (pozostałe jajka mają te same szanse i liczby).")
    w.append("")
    w.append("_python -B swiat/pety_proba/litosc_jajek.py --graczy %d --ziarno %d (%.0f s)_" % (graczy, ziarno, sekund))
    return "\n".join(w) + "\n"


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Ukryta litość jajek (D-309): model przed / po")
    ap.add_argument("--graczy", type=int, default=40000, help="graczy na jajko (przed i po)")
    ap.add_argument("--ziarno", type=int, default=1)
    ap.add_argument("--md", default=None)
    a = ap.parse_args()
    t0 = time.time()
    D, wyniki = model(a.graczy, a.ziarno)
    tekst = raport(D, wyniki, a.graczy, a.ziarno, time.time() - t0)
    print(tekst)
    if a.md:
        with open(a.md, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(tekst)


if __name__ == "__main__":
    main()
