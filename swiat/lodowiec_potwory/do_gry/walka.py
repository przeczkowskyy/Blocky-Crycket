#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dane walki przeciwników Lodowca: co jest czym w PRAWDZIWYM silniku walki i w odtwarzaczu (klip, scenka, pocisk, aura).

    python -B swiat/lodowiec_potwory/do_gry/walka.py [ziaren]      # tabela wygranych klas wzorcowych (domyślnie 200 ziaren)
    python -B swiat/lodowiec_potwory/do_gry/walka.py sprawdz       # tylko spójność nazw: klipy, zaczepy, efekty, umiejętności

Nic nie zmienia w grze ani w tools/walka. Liczby są ROBOCZE: potwór Lasu × K_KRAINY + modyfikatory, jak w
swiat/gory_potwory/do_gry/walka.py; prawdziwy balans ustali warstwa gry po otwarciu Gór.
Pola wyglądu (drugi element w `um`) mają te same nazwy co w Górach, więc przy budowie przechodzą wprost do WalkaKlient.
"""
import copy
import importlib
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (REPO, os.path.join(REPO, "tools", "walka")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
K_KRAINY = 1.38                                                 # robocze: Pustynia 1,22, Góry 1,30

# um = umiejętność silnika → (klip, wygląd). „scenka” = SCENKI, „pocisk” = POCISKI, „aura”/„wybuch” = WYBUCHY,
# „wyglady” = ozdoby stałe, dopóki trwa efekt silnika (nazwy z EfektyLodowca.luau).
POTWORY = {
    "omszala_zgraja": {
        "baza": "cierniowy_wilk", "ranga": "zwykly", "klasa": "zwiadowca", "poziom": 88, "mod": {"unik": 0.08, "zycie": -0.1},
        "punkty": {"Bron": "PociskAttachment", "Pocisk": "PociskAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat",
        "um": {"rozszarpanie": ("umiejetnosc", {"nazwa": "Bowling", "styl": "wrecz", "scenka": "kregle"}),
               "skupienie": ("skupienie", {"nazwa": "Totem", "aura": "totem"})}},
    "zorzoskop": {
        "baza": "muchomornik", "ranga": "zwykly", "klasa": "mag", "poziom": 94, "mod": {"pancerz": -0.2, "zycie": -0.2, "moc": 0.1},
        "punkty": {"Bron": "NogaAttachment", "Pocisk": "PociskAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat", "odstep": 2.5,
        "um": {"lodowy_pocisk": ("umiejetnosc", {"nazwa": "Cold Flash", "styl": "pocisk", "scenka": "zdjecie", "pocisk": "wizjer", "predkosc": 32}),
               "bariera": ("bariera", {"nazwa": "Aurora Veil", "aura": "zorza", "wyglady": {"bariera": "zorza"}})}},
    "glazomlot": {
        "baza": "lesny_troll", "ranga": "zwykly", "klasa": "wojownik", "poziom": 100, "mod": {"zycie": -0.1, "pancerz": 0.25, "odpornosc": -0.6, "unik": -0.05, "cios": 0.1},
        "punkty": {"Bron": "PlytaAttachment", "Pocisk": "GlowaAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat",
        "um": {"miazdzacy_cios": ("miazdzacy_cios", {"nazwa": "Topple", "styl": "wrecz", "scenka": "plyta"}),
               "kamienna_skora": ("kamienna_skora", {"nazwa": "Tuck In", "aura": "skorupa", "wyglady": {"kamienna_skora": "skorupa"}})}},
    "narwal_wiertlorog": {
        "baza": "lesny_troll", "ranga": "rzadki", "klasa": "zwiadowca", "poziom": 104, "mod": {"zycie": -0.35, "cios": 0.1, "pancerz": -0.2, "unik": -0.05},
        "punkty": {"Bron": "RogAttachment", "Pocisk": "PociskAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat", "odstep": 4.0,
        "um": {"uderzenie_z_gory": ("umiejetnosc", {"nazwa": "Breach", "styl": "wrecz", "scenka": "wynurzenie"}),
               "kwasny_plusk": ("kwasny_plusk", {"nazwa": "Brine Spout", "styl": "pocisk", "scenka": "solanka", "pocisk": "struga_solanki", "predkosc": 26})}},
    "mamut_mrozokiel": {
        "baza": "straznik_lasu", "ranga": "straznik", "klasa": "straznik", "poziom": 105, "mod": {"zycie": -0.8, "cios": -0.15, "pancerz": 0.2, "odpornosc": 0.2},
        "punkty": {"Bron": "KielAttachment", "Pocisk": "TrabaAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat", "odstep": 5.0,
        "um": {"ogluszajace_uderzenie": ("ogluszajace_uderzenie", {"nazwa": "Tusk Quake", "styl": "pocisk", "scenka": "kly", "pocisk": "rysa", "predkosc": 42}),
               "lodowy_pocisk": ("lodowy_pocisk", {"nazwa": "Deep Breath", "styl": "pocisk", "scenka": "zamiec", "pocisk": "wir", "predkosc": 30}),
               "kamienna_skora": ("kamienna_skora", {"nazwa": "Refreeze", "aura": "zamarza", "wyglady": {"kamienna_skora": "tafle"}})},
        # same klipy i efekty, bez zmian w silniku: 66% i 33% życia oraz koniec walki
        "zdarzenia": {"prog_zycia": ("pekniecie", "peka"), "po_walce": ("oddaje_klucz", None), "przed_walka": ("przebudzenie", None)}},
}


def dane_silnika():
    with open(os.path.join(REPO, "tools", "walka", "dane_walki.json"), encoding="utf-8") as f:
        return json.load(f)


def przeciwnik(i, dane):
    w = POTWORY[i]
    b = copy.deepcopy({p["id"]: p for p in dane["przeciwnicy"]}[w["baza"]])
    k, m = K_KRAINY, b["modyfikatory"]
    b.update(id=i, nazwa=importlib.import_module("swiat.lodowiec_potwory." + i).zbuduj().nazwa, ranga=w["ranga"], kraina="lodowiec", klasa=w["klasa"],
             umiejetnosci=list(w["um"]))
    b["bron"] = [round(x * k, 4) for x in b["bron"]]
    b["statystyki"]["sila"] = [round(x * k, 4) for x in b["statystyki"]["sila"]]
    m["zycie"] = round((1 + m.get("zycie", 0)) * k - 1, 4)
    m.update({n: round((m.get(n, 0) if n == "zycie" else 0) + v, 4) for n, v in w["mod"].items()})
    gr = {x["id"]: x for x in dane["modyfikatory"]}
    for n, v in m.items():
        if n not in gr or not gr[n]["min"] <= v <= gr[n]["max"]:
            raise ValueError("%s: modyfikator %s = %s poza zakresem" % (i, n, v))
    return b


def sprawdz():
    """Każda nazwa z tabeli istnieje: umiejętność w silniku, klip i zaczep w modelu, efekt w EfektyLodowca.luau."""
    dane = dane_silnika()
    with open(os.path.join(TU, "EfektyLodowca.luau"), encoding="utf-8") as f:
        luau = f.read()
    ma = {n: set(re.findall(r"(\w+) = ", re.search(r"M\.%s = \{(.*?)\}" % n, luau, re.S).group(1))) for n in ("POCISKI", "WYBUCHY", "WYGLADY")}
    ma["SCENKI"] = set(re.findall(r"^Scenki\.(\w+) = ", luau, re.M))
    uzyte = {n: set() for n in ma}
    for i, w in POTWORY.items():
        d = importlib.import_module("swiat.lodowiec_potwory." + i).zbuduj().json()
        klipy, zacz = {k["n"] for k in d["klipy"]}, {z["n"] for z in d["zaczepy"]}
        chw = importlib.import_module("swiat.lodowiec_potwory.klipy." + i).CHWILE
        for x in ["idle", "ruch", "atak", "trafienie", "upadek", w["radosc"]] + [u[0] for u in w["um"].values()] + [z[0] for z in w.get("zdarzenia", {}).values()]:
            assert x in klipy, (i, "klip", x)
        for x in w["punkty"].values():
            assert x in zacz, (i, "zaczep", x)
        for u, (klip, wy) in w["um"].items():
            assert u in dane["umiejetnosci"], (i, u)
            assert klip in chw, (i, "chwila", klip)
            for pole, gdzie in (("scenka", "SCENKI"), ("pocisk", "POCISKI"), ("aura", "WYBUCHY")):
                if pole in wy:
                    uzyte[gdzie].add(wy[pole])
            uzyte["WYGLADY"] |= set(wy.get("wyglady", {}).values())
        uzyte["WYBUCHY"] |= {z[1] for z in w.get("zdarzenia", {}).values() if z[1]}
        przeciwnik(i, dane)
    assert uzyte == ma, "efekty nieużyte albo nieznane: %s" % {n: uzyte[n] ^ ma[n] for n in ma if uzyte[n] != ma[n]}
    print("spójne: %d przeciwników, %d umiejętności, %d efektów" % (len(POTWORY), sum(len(w["um"]) for w in POTWORY.values()), sum(len(v) for v in ma.values())))


def _licz(a):
    i, kl, n, p = a
    import silnik as S
    import wzorcowe as WZ
    S.PRZECIWNICY[i] = p
    poz = POTWORY[i]["poziom"]
    r = [S.symuluj(WZ.postac(kl, poz), {"potwor": i, "poziom": poz}, z) for z in range(1, n + 1)]
    return i, kl, 100.0 * sum(x["wynik"] == "wygrana" for x in r) / n, sum(x["czas"] for x in r) / n


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sprawdz()
    if len(sys.argv) > 1 and sys.argv[1] == "sprawdz":
        return
    import wzorcowe as WZ
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    dane = dane_silnika()
    p = {i: przeciwnik(i, dane) for i in POTWORY}
    with ProcessPoolExecutor(5) as ex:
        w = {(i, kl): (a, b) for i, kl, a, b in ex.map(_licz, [(i, kl, n, p[i]) for i in POTWORY for kl in WZ.KLASY])}
    print("%-20s %-4s wygrane klas wzorcowych (%d ziaren) i średni czas walki" % ("przeciwnik", "poz.", n))
    for i, o in POTWORY.items():
        print("%-20s %-4d %s" % (i, o["poziom"], " · ".join("%s %3.0f%% %4.1f s" % ((kl,) + w[i, kl]) for kl in WZ.KLASY)))


if __name__ == "__main__":
    main()
