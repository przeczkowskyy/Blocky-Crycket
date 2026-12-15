#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Symulacja kuźni wg D-283 (Karol 15.12.2026): stałe szanse rzadkości, najlepszy składnik wskazuje szczebel puli
krainy, więcej sztuk = szansa na następny szczebel, poziom gracza jako górna granica.

    python -B swiat/kuznia/symulacja_d283.py                 # liczby z ustawienia.json, wynik na ekran
    python -B swiat/kuznia/symulacja_d283.py --json plik     # + zapis wyników (plansza: plansza_d283.py)
    python -B swiat/kuznia/symulacja_d283.py --tabele        # porównanie kilku tabel szans

Założenia (te same co w symulacji agenta Pawła z 14.12, pytanie 224 — NIE pełna ekonomia, D-280 wstrzymana):
- każda kraina ok. 250 wygranych walk (D-280: ok. 2 h na krainę), mieszanka 85/12/3 zwykłe / rzadki / Strażnik;
  zwykłe potwory po kolei stref (pierwsza trzecia walk — pierwszy gatunek, itd.), poziom gracza rośnie liniowo
  w przedziale poziomów potworów krainy (Las 1→10, Bagno 10→25, Dżungla 26→45);
- łup składników z ustawienia.json (lup), tokenów i Rybek nie brakuje (nie liczymy ekonomii);
- gracz kuje, gdy ma ≥ 8 sztuk (ok. raz na 4 walki, jak w symulacji z 14.12), losowy slot ze swojej klasy;
  sposoby wsadu: „cały zapas” (do 16 sztuk, najlepsze najpierw), „po jednej najlepszej” (1 sztuka najlepszego
  składnika + 7 najsłabszych), „minimum” (4 sztuki, kuje od 4).
Logika: logika_kuzni.py (te same funkcje co serwer): szanse_stale, gwarancja, losuj_rzadkosc, cel_w_puli.
"""
import json
import math
import os
import random
import statistics
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import dane as DN  # noqa: E402
import logika_kuzni as LK  # noqa: E402

KRAINY = [("las", 250, 1, 10), ("bagno", 250, 10, 25), ("dzungla", 250, 26, 45)]
MIESZANKA = (0.85, 0.12, 0.03)
KLASA = "wojownik"
POLITYKI = ("caly", "po_jednej", "minimum")
NAZWY_POLITYK = {"caly": "cały zapas (8–16)", "po_jednej": "po 1 najlepszej + 7", "minimum": "minimum 4"}


def skladniki_krainy(D, k):
    return [s for s in D["skladniki"] if s["kraina"] == k]


def wsad_z_zapasu(D, zapas, polityka):
    """Zapas {id: n} → wsad według sposobu gracza (najwyżej 4 rodzaje, stos 16, razem 16)."""
    def sila(s):
        return (D["krainy"][s["kraina"]]["nr"], s["pozycja"])
    jest = sorted([s for s in D["skladniki"] if zapas.get(s["id"], 0) > 0], key=sila, reverse=True)
    if not jest:
        return None
    G = D["granice"]
    w, razem = {}, 0
    if polityka == "po_jednej":
        best = jest[0]
        w[best["id"]] = 1
        razem = 1
        for s in reversed(jest):          # najsłabsze jako wypełniacz
            if len(w) >= G["sloty"] and s["id"] not in w:
                continue
            n = min(zapas[s["id"]] - w.get(s["id"], 0), G["stos"] - w.get(s["id"], 0), 8 - razem)
            if n > 0:
                w[s["id"]] = w.get(s["id"], 0) + n
                razem += n
            if razem >= 8:
                break
        return w if razem >= G["min"] else None
    cel = 4 if polityka == "minimum" else G["max"]
    for s in jest:
        if len(w) >= G["sloty"]:
            break
        n = min(zapas[s["id"]], G["stos"], cel - razem)
        if n > 0:
            w[s["id"]] = n
            razem += n
        if razem >= cel:
            break
    return w if razem >= G["min"] else None


def przejscie(D, polityka, rnd, szanse=None):
    """Jedno przejście trzech krain → lista wykuć {walka, kraina, rzadkosc, szczebel, szczebli, slot, poziom}."""
    dane = LK.nowe(D)
    zapas = {}
    wykucia = []
    walka = 0
    progi = {"minimum": 4}.get(polityka, 8)
    sloty = [s for s in D["sloty"] if D["pule"][KLASA].get(s)]
    for k, n_walk, p0, p1 in KRAINY:
        zw = [s for s in skladniki_krainy(D, k) if s["ranga"] == "zwykly"]
        rz = [s for s in skladniki_krainy(D, k) if s["ranga"] == "rzadki"][0]
        st = [s for s in skladniki_krainy(D, k) if s["ranga"] == "straznik"][0]
        for i in range(n_walk):
            walka += 1
            x = rnd.random()
            if x < MIESZANKA[0]:
                S = zw[min(len(zw) - 1, i * len(zw) // n_walk)]
            elif x < MIESZANKA[0] + MIESZANKA[1]:
                S = rz
            else:
                S = st
            sid, ile = LK.lup_skladnikow(D, S["gatunek"], "wygrana", rnd.random())
            zapas[sid] = zapas.get(sid, 0) + ile
            poziom = p0 + (p1 - p0) * i / max(1, n_walk - 1)
            while sum(zapas.values()) >= progi:
                w = wsad_z_zapasu(D, zapas, polityka)
                if w is None:
                    break
                ok, o = LK.ocena(D, dane, None, w)
                if not ok:
                    raise RuntimeError(o)
                if szanse is not None:
                    o["szanse"] = LK.szanse_z_gwarancja(D, dict(szanse), LK.gwarancja(D, dane))
                slot = rnd.choice(sloty)
                p = LK.pula(D, KLASA, slot, o["kraina"])
                r = LK.losuj_rzadkosc(D, o["szanse"], rnd.random())
                c = LK.cel_w_puli(D, p, r, o["pozycja"], o["razem"], poziom)
                s = c["szczebel"]
                if c.get("nastepny") is not None and rnd.random() * 100 < c["szansaWyzej"]:
                    s = c["nastepny"]
                for sid2, n in w.items():
                    zapas[sid2] -= n
                    if zapas[sid2] <= 0:
                        del zapas[sid2]
                dane["wykuc"] += 1
                dane["bezEpika"] = 0 if LK.ranga(D, r) >= LK.ranga(D, D["ochrona"]["gwarancjaPoLimicie"]) else dane["bezEpika"] + 1
                pid = c["drabina"][s - 1][0]
                wykucia.append({"walka": walka, "kraina": o["kraina"], "rzadkosc": r, "szczebel": s,
                                "szczebli": len(c["drabina"]), "slot": slot, "poziom": poziom,
                                "stopien": D["przedmioty"][pid]["stopien"], "pozycja": o["pozycja"]})
    return wykucia, walka


def pierwsze(wykucia, rzadkosci, D):
    """Numer wykucia i walki, przy których po raz pierwszy wypadła rzadkość z listy (albo wyższa)."""
    w = {}
    for cel in rzadkosci:
        rc = LK.ranga(D, cel)
        for i, x in enumerate(wykucia):
            if LK.ranga(D, x["rzadkosc"]) >= rc:
                w[cel] = (i + 1, x["walka"])
                break
    return w


def mediana_p90(v):
    if not v:
        return None, None
    v = sorted(v)
    return statistics.median(v), v[min(len(v) - 1, int(0.9 * len(v)))]


def licz(D, polityka, n=2000, ziarno=283, szanse=None):
    rnd = random.Random(ziarno)
    pierw = {r: [] for r in ("rare", "epic", "legendary", "unique")}
    brak = {r: 0 for r in pierw}
    leg, uni, wyk = [], [], []
    szczeble = {}          # (kraina, slot-typ) → [licznik szczebla 1..n] przy rzucie Common/Rare
    gorny = {k: [0, 0] for k, *_ in KRAINY}  # najwyższy szczebel drabiny Common/Rare (≥ 2 szczeble): [trafień, wykuć]
    trafione = {"legendary": [0, 0], "unique": [0, 0]}  # rzut Legendary / Unique dał przedmiot swojego stopnia
    prawdziwy_unique = 0
    for _ in range(n):
        wk, walk = przejscie(D, polityka, rnd, szanse)
        wyk.append(len(wk))
        f = pierwsze(wk, list(pierw), D)
        for r in pierw:
            if r in f:
                pierw[r].append(f[r])
            else:
                brak[r] += 1
        leg.append(sum(1 for x in wk if x["rzadkosc"] == "legendary"))
        uni.append(sum(1 for x in wk if x["rzadkosc"] == "unique"))
        if any(x["rzadkosc"] == "unique" and x["stopien"] == "unique" for x in wk):
            prawdziwy_unique += 1
        for x in wk:
            if x["rzadkosc"] in ("common", "rare"):
                typ = "bron" if x["slot"] == "Weapon" else ("tarcza" if x["slot"] == "OffHand" else "zbroja")
                key = "%s/%s" % (x["kraina"], typ)
                t = szczeble.setdefault(key, [0] * x["szczebli"])
                if len(t) < x["szczebli"]:
                    t += [0] * (x["szczebli"] - len(t))
                t[x["szczebel"] - 1] += 1
                if x["szczebli"] > 1:
                    gorny[x["kraina"]][1] += 1
                    if x["szczebel"] == x["szczebli"]:
                        gorny[x["kraina"]][0] += 1
            elif x["rzadkosc"] in ("legendary", "unique"):
                trafione[x["rzadkosc"]][1] += 1
                if x["stopien"] == x["rzadkosc"]:
                    trafione[x["rzadkosc"]][0] += 1
    wynik = {"polityka": polityka, "przejsc": n, "walk": sum(k[1] for k in KRAINY),
             "wykuc_srednio": round(statistics.mean(wyk), 1), "pierwsze": {}, "legendary_srednio": round(statistics.mean(leg), 2),
             "unique_choc_raz": round(sum(1 for u in uni if u > 0) / n * 100, 1), "szczeble": {}, "gorny": {}}
    for r, v in pierw.items():
        mw, pw = mediana_p90([a for a, _ in v])
        mf, pf = mediana_p90([b for _, b in v])
        wynik["pierwsze"][r] = {"wykucie_mediana": mw, "wykucie_p90": pw, "walka_mediana": mf, "walka_p90": pf,
                                "bez_w_calej_grze_proc": round(brak[r] / n * 100, 1)}
    for key, t in sorted(szczeble.items()):
        s = sum(t)
        wynik["szczeble"][key] = [round(c / s * 100, 1) for c in t]
    for k, (a, b) in gorny.items():
        wynik["gorny"][k] = round(a / b * 100, 1) if b else 0
    wynik["przedmiot_stopnia"] = {r: round(a / b * 100, 1) if b else 0 for r, (a, b) in trafione.items()}
    wynik["prawdziwy_unique_choc_raz"] = round(prawdziwy_unique / n * 100, 1)
    return wynik


TABELE = {
    "dzis_wg_ustawien": None,
    "A 68/22/7/2.5/0.5": {"common": 68, "rare": 22, "epic": 7, "legendary": 2.5, "unique": 0.5},
    "B 63.5/25/8.5/2.5/0.5": {"common": 63.5, "rare": 25, "epic": 8.5, "legendary": 2.5, "unique": 0.5},
    "C 60/25/11/3.5/0.5": {"common": 60, "rare": 25, "epic": 11, "legendary": 3.5, "unique": 0.5},
    "D 70/20/7/2.5/0.5": {"common": 70, "rare": 20, "epic": 7, "legendary": 2.5, "unique": 0.5},
}


def main(argv):
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    D = DN.podstawa()
    wyniki = {"stale": D["szanse"]["stale"], "drabina": D["drabina"], "polityki": {}, "tabele": {}}
    n = 2000
    for pol in POLITYKI:
        w = licz(D, pol, n)
        wyniki["polityki"][pol] = w
        print("== %s: wykuć %.1f na grę (%d walk)" % (NAZWY_POLITYK[pol], w["wykuc_srednio"], w["walk"]))
        for r, v in w["pierwsze"].items():
            print("  pierwszy %-9s wykucie med %s p90 %s · walka med %s p90 %s · bez w całej grze %s%%"
                  % (r, v["wykucie_mediana"], v["wykucie_p90"], v["walka_mediana"], v["walka_p90"], v["bez_w_calej_grze_proc"]))
        print("  Legendary średnio na grę %.2f, Unique choć raz %.1f%%" % (w["legendary_srednio"], w["unique_choc_raz"]))
        for key, t in w["szczeble"].items():
            print("  szczeble %-16s %s" % (key, " / ".join("%.0f%%" % x for x in t)))
        print("  najwyższy szczebel (Common/Rare, drabiny ≥ 2):", w["gorny"])
        print("  rzut dał przedmiot swojego stopnia (legenda / Unique):", w["przedmiot_stopnia"],
              "· przedmiot Unique choć raz na grę %.1f%%" % w["prawdziwy_unique_choc_raz"])
    if "--tabele" in argv:
        for nazwa, sz in TABELE.items():
            if sz is None:
                continue
            S = {r: v * 100 / sum(sz.values()) for r, v in sz.items()}
            w = licz(D, "caly", 1000, 284, S)
            wyniki["tabele"][nazwa] = {r: w["pierwsze"][r] for r in w["pierwsze"]}
            wyniki["tabele"][nazwa]["legendary_srednio"] = w["legendary_srednio"]
            wyniki["tabele"][nazwa]["unique_choc_raz"] = w["unique_choc_raz"]
            v = w["pierwsze"]["legendary"]
            print("tabela %-24s pierwszy Legendary: walka med %s p90 %s, Legendary na grę %.2f, Unique choć raz %.1f%%"
                  % (nazwa, v["walka_mediana"], v["walka_p90"], w["legendary_srednio"], w["unique_choc_raz"]))
    if "--json" in argv:
        sciezka = argv[argv.index("--json") + 1]
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wyniki, f, ensure_ascii=False, indent=1)
        print("zapisano", sciezka)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
