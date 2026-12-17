#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próbne walki z potworami Pustyni: wpisy aktorów i przeciwników dla PRAWDZIWEGO silnika i odtwarzacza walki.

    python -B swiat/pustynia_potwory/do_gry/walka.py [--ziaren 300]     # tabela wygranych klas wzorcowych
    python -B swiat/pustynia_potwory/do_gry/wdroz.py walka              # do Studio (tylko Edit)

Nic nie zmienia w TestWalki2, src/ ani tools/walka: skrypty WalkaSerwer i WalkaKlient dopisują aktorów i przeciwników
w trakcie Play, tylko w Studio. Walki są bez łupu i bez zapisu, bohater jest wzorcowy na poziomie potwora. Pełna kraina
(swiat/pustynia_pas_gra, jak Dżungla) przejmie tę tabelę po akceptacji potworów.
"""
import copy
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (REPO, os.path.join(REPO, "tools", "walka"), os.path.join(REPO, "swiat", "test_walki2")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
SIATKI = os.path.join(REPO, "swiat", "postacie", "wynik", "pustynia_potwory", "siatki.json")
K_KRAINY = 1.22                                                 # robocze k z planu krainy (propozycja)

# baza = potwór Lasu × k; um = umiejętność silnika -> (klip, własny wygląd w odtwarzaczu)
POTWORY = {
    "skarabeusz_kulacz": {
        "baza": "lesny_troll", "ranga": "zwykly", "klasa": "wojownik", "poziom": 48,
        "mod": {"pancerz": 0.35, "zycie": -0.15, "unik": -0.03, "odpornosc": -0.1, "cios": 0.05},
        "punkty": {"Bron": "RogAttachment", "Pocisk": "KulaAttachment", "Piers": "GlowaAttachment"}, "radosc": "wiwat",
        "um": {"miazdzacy_cios": ("umiejetnosc", {"nazwa": "Rolling Boulder", "smuga": "#E8B878", "fala": "#D9A35E", "wybuch": "glaz"}),
               "kamienna_skora": ("kamienna_skora", {"aura": "piaskowiec", "wyglady": {"kamienna_skora": "piaskowe_plyty"}})}},
    "piaskowir": {
        "baza": "muchomornik", "ranga": "zwykly", "klasa": "mag", "poziom": 54,
        "mod": {"odpornosc": 0.35, "zycie": -0.3, "unik": 0.03},
        "punkty": {"Bron": "SzponyAttachment", "Pocisk": "PociskAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat",
        "um": {"kula_ognia": ("umiejetnosc", {"nazwa": "Molten Glass", "pocisk": "szklo", "wybuch": "szklo", "grot": 0.6}),
               "bariera": ("bariera", {"nazwa": "Sand Wall", "aura": "wir_piasku", "wyglady": {"bariera": "wir_piasku"}})}},
    "skorpion_cierniogon": {
        "baza": "cierniowy_wilk", "ranga": "zwykly", "klasa": "zwiadowca", "poziom": 60,
        "mod": {"unik": 0.07, "zycie": -0.4, "stosy_trucizny": 1},
        "punkty": {"Bron": "PiescLAttachment", "Pocisk": "ZadloAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat",
        "um": {"zatruta_strzala": ("umiejetnosc", {"nazwa": "Cactus Sting", "pocisk": "kolec", "wybuch": "kolce", "grot": 1.1}),
               "ogluszajace_uderzenie": ("ogluszajace_uderzenie", {"nazwa": "Claw Slam", "pazury": "#FF8A3D", "pazuryKrzyz": True,
                                                                    "fala": "#D9A35E", "wybuch": "piasek"})}},
    "kamienny_sfinks": {
        "baza": "lesny_troll", "ranga": "rzadki", "klasa": "wojownik", "poziom": 64,
        "mod": {"zycie": 0.45, "cios": 0.15, "pancerz": 0.25, "krytyk": 0.05},
        "punkty": {"Bron": "CiosAttachment", "Pocisk": "OczyAttachment", "Piers": "GlowaAttachment"}, "radosc": "wiwat",
        "um": {"uderzenie_z_gory": ("umiejetnosc", {"nazwa": "Stone Pounce", "smuga": "#7FE8E0", "fala": "#D9A35E", "wybuch": "krater"}),
               "skupienie": ("skupienie", {"nazwa": "Crystal Gaze", "aura": "oko_krysztalu", "wyglady": {"skupienie": "oczy_krysztalu"}})}},
    "straznik_klepsydry": {
        "baza": "straznik_lasu", "ranga": "straznik", "klasa": "straznik", "poziom": 65,
        "mod": {"zycie": 0.15, "pancerz": 0.3, "odpornosc": 0.15, "zysk_many": 0.25},
        "punkty": {"Bron": "CiosAttachment", "Pocisk": "KoronaAttachment", "Piers": "GlowaAttachment"}, "radosc": "ryk",
        "um": {"miazdzacy_cios": ("miazdzacy_cios", {"nazwa": "Sand Quake", "smuga": "#FFC94A", "fala": "#E0B070", "wybuch": "trzesienie"}),
               "kula_ognia": ("kula_ognia", {"nazwa": "Sun Beam", "pocisk": "promien_slonca", "wybuch": "slonce", "grot": 0.2}),
               "kamienna_skora": ("kamienna_skora", {"aura": "piaskowiec", "wyglady": {"kamienna_skora": "piaskowe_plyty"}})}},
}


def przeciwnik(i, dane):
    """17.12.2026 (agent Karola): liczby walki z warstwy gry krainy (swiat/pustynia_pas_gra/przeciwnicy.py — przepis
    z „mod” niżej i strojenie), żeby próbne walki i gra walczyły tak samo. Stary przepis zostaje w przeciwnik_pokazu."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("przeciwnicy_pustyni_dla_walki",
                                                  os.path.join(REPO, "swiat", "pustynia_pas_gra", "przeciwnicy.py"))
    prz = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prz)
    return prz.przeciwnik(i, dane)


def przeciwnik_pokazu(i, dane):
    w = POTWORY[i]
    b = copy.deepcopy({p["id"]: p for p in dane["przeciwnicy"]}[w["baza"]])
    k, m = K_KRAINY, b["modyfikatory"]
    b.update(id=i, nazwa=w["nazwa"], ranga=w["ranga"], kraina="pustynia", klasa=w["klasa"], umiejetnosci=list(w["um"]))
    b["bron"] = [round(x * k, 4) for x in b["bron"]]
    b["statystyki"]["sila"] = [round(x * k, 4) for x in b["statystyki"]["sila"]]
    m["zycie"] = round((1 + m.get("zycie", 0)) * k - 1, 4)
    m.update(w["mod"])
    gr = {x["id"]: x for x in dane["modyfikatory"]}
    for n, v in m.items():
        assert gr[n]["min"] <= v <= gr[n]["max"], (i, n, v)
    for u in w["um"]:
        assert u in dane["umiejetnosci"], (i, u)
    return b


def wpis(i):
    """Wiersz tabeli aktorów (jak test_walki2/zbuduj.py → TabelaAktorow), liczony z pudeł siatek zamiast brył."""
    import wdroz
    from swiat.test_walki2 import zbuduj as Z
    from geometria import Rig, narozniki, obwiednia
    import math
    p, w = wdroz.model(i), POTWORY[i]
    k = json.load(open(os.path.join(TU, "dane", i + ".json"), encoding="utf-8"))
    d = dict(wdroz.rig(p), klipy=k["klipy"])
    assert [x[:8] for x in d["kosci"]] == [x[:8] for x in k["kosci"]], i + ": klipy policzone dla innego szkieletu — wdroz.py klipy"
    nr = {x[0]: n + 1 for n, x in enumerate(d["kosci"])}
    d["czesci"] = []
    for s in json.load(open(SIATKI, encoding="utf-8"))[i]:      # układ rigu = dane obrócone o 180° wokół pionu
        a, b = s["mn"], s["mx"]
        d["czesci"].append([nr[s["kosc"]], 0, s["n"], -(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -(a[2] + b[2]) / 2, 0, 0, 0]
                           + [b[n] - a[n] for n in range(3)])
    zacz = {z[0]: z for z in d["zaczepy"]}
    for n, z in w["punkty"].items():
        assert z in zacz, "%s: brak zaczepu %s (są: %s)" % (i, z, ", ".join(zacz))
    d["punkty"] = [[n, zacz[z][1]] + list(zacz[z][2:5]) for n, z in w["punkty"].items()]
    klip = {x["n"]: x for x in d["klipy"]}
    d["chwile"] = {n: round(f / float(klip[n]["fps"]), 3) for n, f in k["chwile"].items() if n in klip}
    r = Rig(d)
    mn, mx = obwiednia(r)
    prom = max(math.hypot(q[0], q[2]) for c in d["czesci"] for q in narozniki(r.czesc_cf(c, r.pozy()), c[9:12]))
    akcje = {"spoczynek": "postawa" if "postawa" in klip else "idle", "ruch": "ruch", "atak": "atak", "krytyk": "atak",
             "blok": False, "unik": "unik", "trafienie": "trafienie", "upadek": "upadek", "radosc": w["radosc"]}
    um = {u: x[0] for u, x in w["um"].items()}
    for x in [x for x in list(akcje.values()) + list(um.values()) if x]:
        assert x in klip, (i, x)
    t = {"klucz": i, "rola": "przeciwnik", "nazwa": p.nazwa, "model": i, "zastepczy": False, "klipy": akcje, "umiejetnosci": um,
         "chwile": d["chwile"], "dlugosci": {n: round(x["dl"] / float(x["fps"]), 3) for n, x in klip.items()},
         "proceduralne": ["blok"], "zastepczeKlipy": [], "ruchWKlipie": {}, "wysokosc": round(mx[1], 3), "promien": round(prom, 3),
         "przod": round(-mn[2], 3), "szerokosc": round(mx[0] - mn[0], 3), "glebokosc": round(mx[2] - mn[2], 3),
         "pasek": round(mx[1] + 0.9, 2), "hrp": d["hrp"], "punkty": [x[0] for x in d["punkty"]], "liczbaCzesci": len(d["czesci"]),
         "lezy": Z.obwiednia_lezenia(d) or False, "klipyBroni": {}, "punktyBroni": {}, "obrotCiosu": {}}
    t.update(Z.geometria_ciosu(d))
    return t


def dane_silnika():
    return json.load(open(os.path.join(REPO, "tools", "walka", "dane_walki.json"), encoding="utf-8"))


def _nazwy(ids):
    import importlib
    for i in ids:
        POTWORY[i]["nazwa"] = importlib.import_module("swiat.pustynia_potwory." + i).zbuduj().nazwa


def modul(ids, strefy):
    """Dane dla skryptów WalkaSerwer i WalkaKlient."""
    _nazwy(ids)
    ds = dane_silnika()
    areny = {s["klucz"]: s for s in strefy}
    return {"aktorzy": {i: wpis(i) for i in ids}, "przeciwnicy": [przeciwnik(i, ds) for i in ids],
            "punkty": {i: POTWORY[i]["punkty"] for i in ids}, "poziomy": {i: POTWORY[i]["poziom"] for i in ids},
            "nazwy": {i: areny[i]["nazwa"].upper() for i in ids}, "sceny": {i: areny[i]["scena"] for i in ids},
            "wyglad": {i: {u: x[1] for u, x in POTWORY[i]["um"].items() if x[1]} for i in ids}}


def silnik():
    import silnik as S
    _nazwy(POTWORY)
    for i in POTWORY:
        S.PRZECIWNICY[i] = przeciwnik(i, dane_silnika())
    return S


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    import wzorcowe as WZ
    S, n = silnik(), int(sys.argv[2]) if len(sys.argv) > 2 else 300
    print("%-22s %-4s %s" % ("potwór", "poz.", "wygrane klas wzorcowych (%d ziaren) · średni czas walki" % n))
    for i, w in POTWORY.items():
        o = []
        for kl in WZ.KLASY:
            r = [S.symuluj(WZ.postac(kl, w["poziom"]), {"potwor": i, "poziom": w["poziom"]}, z) for z in range(1, n + 1)]
            o.append("%s %3.0f%% %4.1f s" % (kl, 100.0 * sum(x["wynik"] == "wygrana" for x in r) / n, sum(x["czas"] for x in r) / n))
        print("%-22s %-4d %s" % (i, w["poziom"], " · ".join(o)))


if __name__ == "__main__":
    main()
