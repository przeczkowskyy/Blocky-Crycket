#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próbne walki z potworami Gór: wpisy aktorów i przeciwników dla PRAWDZIWEGO silnika i odtwarzacza walki.

    python -B swiat/gory_potwory/do_gry/walka.py [--ziaren 300]     # tabela wygranych klas wzorcowych
    python -B swiat/gory_potwory/do_gry/wdroz.py walka              # do Studio (tylko Edit)

Nic nie zmienia w TestWalki2, src/ ani tools/walka: skrypty WalkaSerwer i WalkaKlient dopisują aktorów i przeciwników
w trakcie Play, tylko w Studio. Walki są bez łupu i bez zapisu, bohater jest wzorcowy na poziomie potwora.
Liczby są ROBOCZE (przepis z planu krainy: potwór Lasu × K_KRAINY + modyfikatory); warstwa gry Gór ustali je później.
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
SIATKI = os.path.join(REPO, "swiat", "postacie", "wynik", "gory_potwory", "siatki.json")
K_KRAINY = 1.3                                                  # robocze: Pustynia ma 1,22; do ustalenia w warstwie gry

# baza = potwór Lasu × k; um = umiejętność silnika -> (klip, własny wygląd w odtwarzaczu; nazwy efektów z EfektyGor.luau)
POTWORY = {
    "baran_dzwonnik": {
        "baza": "lesny_troll", "ranga": "zwykly", "klasa": "wojownik", "poziom": 68,
        "mod": {"zycie": 0.2, "cios": 0.1, "unik": -0.03},
        "punkty": {"Bron": "GlowaAttachment", "Pocisk": "DzwonAttachment", "Piers": "GlowaAttachment"}, "radosc": "wiwat",
        "um": {"miazdzacy_cios": ("umiejetnosc", {"nazwa": "Bell Charge", "smuga": "#A8E4FF", "fala": "#C9CCE0", "wybuch": "granit"}),
               "ogluszajace_uderzenie": ("ogluszajace_uderzenie", {"nazwa": "Bell Slam", "fala": "#C8862E", "wybuch": "dzwon"})}},
    "swistak_skalnik": {
        "baza": "cierniowy_wilk", "ranga": "zwykly", "klasa": "zwiadowca", "poziom": 74,
        "mod": {"unik": 0.08, "zycie": -0.35, "krytyk": 0.05},
        "punkty": {"Bron": "PazuryAttachment", "Pocisk": "ZebyAttachment", "Piers": "GlowaAttachment"}, "radosc": "wiwat",
        "um": {"rozszarpanie": ("umiejetnosc", {"nazwa": "Pickaxe Flurry", "pazury": "#7FD8FF", "pazuryKrzyz": True, "wybuch": "krysztal"}),
               "skupienie": ("skupienie", {"nazwa": "Piercing Whistle", "aura": "gwizd"})}},
    "kopczyk_wichrow": {
        "baza": "muchomornik", "ranga": "zwykly", "klasa": "mag", "poziom": 80,
        "mod": {"odpornosc": 0.3, "zycie": -0.3, "moc": 0.1},
        "punkty": {"Bron": "GlowaAttachment", "Pocisk": "PociskAttachment", "Piers": "GlowaAttachment"}, "radosc": "wiwat",
        "um": {"lodowy_pocisk": ("umiejetnosc", {"nazwa": "Ice Shard", "pocisk": "sopel", "wybuch": "lod_gor", "grot": 1.0}),
               "uscisk_korzeni": ("uscisk_korzeni", {"nazwa": "Snowdrift", "wybuch": "zaspa"})}},
    "orzel_wichroskrzydly": {                                # propozycja zastępcy kopczyka (D-316): te same liczby i umiejętności silnika
        "baza": "muchomornik", "ranga": "zwykly", "klasa": "mag", "poziom": 80,
        "mod": {"odpornosc": 0.3, "zycie": -0.3, "moc": 0.1},
        "punkty": {"Bron": "SkrzydloAttachment", "Pocisk": "PociskAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat", "odstep": 2.0,
        "um": {"lodowy_pocisk": ("umiejetnosc", {"nazwa": "Icicle Feathers", "pocisk": "piora", "wybuch": "lod_gor", "grot": 0.4, "predkosc": 13}),
               "uscisk_korzeni": ("uscisk_korzeni", {"nazwa": "Feather Cage", "styl": "pocisk", "pocisk": "klatka_pior", "wybuch": "klatka_trafienie",
                                                     "predkosc": 13, "grot": 0.0, "kamera": False})}},
    "yeti_szronobrody": {
        "baza": "lesny_troll", "ranga": "rzadki", "klasa": "wojownik", "poziom": 84,
        "mod": {"zycie": 0.45, "cios": 0.15, "odpornosc": 0.2, "unik": -0.05},
        "punkty": {"Bron": "PiescAttachment", "Pocisk": "PaszczaAttachment", "Piers": "PiersAttachment"}, "radosc": "wiwat", "odstep": 3.0,
        "um": {"lodowy_pocisk": ("umiejetnosc", {"nazwa": "Frost Breath", "pocisk": "oddech", "wybuch": "szron", "grot": 0.4, "predkosc": 12}),
               "miazdzacy_cios": ("miazdzacy_cios", {"nazwa": "Snow Boulder", "smuga": "#EAF4FF", "fala": "#A8E4FF", "wybuch": "sniezny_glaz"})}},
    "kamienny_pasterz": {
        "baza": "straznik_lasu", "ranga": "straznik", "klasa": "straznik", "poziom": 85,
        "mod": {"zycie": 0.2, "pancerz": 0.2, "odpornosc": 0.2},
        "punkty": {"Bron": "KosturAttachment", "Pocisk": "LatarniaAttachment", "Piers": "GlowaAttachment"}, "radosc": "wiwat", "odstep": 4.0,
        "um": {"ogluszajace_uderzenie": ("ogluszajace_uderzenie", {"nazwa": "Bell Toll", "styl": "pocisk", "pocisk": "fala_dzwonu", "wybuch": "dzwon_wielki", "predkosc": 16, "grot": 0.0, "kamera": False}),
               "miazdzacy_cios": ("miazdzacy_cios", {"nazwa": "Stone Sheep", "styl": "pocisk", "pocisk": "owca_bieg", "wybuch": "owca", "predkosc": 15, "grot": 0.0, "kamera": False}),
               "lodowy_pocisk": ("lodowy_pocisk", {"nazwa": "Summit Wind", "pocisk": "wiatr", "wybuch": "lod_gor", "grot": 0.3, "predkosc": 16})}},
}


def przeciwnik(i, dane):
    w = POTWORY[i]
    b = copy.deepcopy({p["id"]: p for p in dane["przeciwnicy"]}[w["baza"]])
    k, m = K_KRAINY, b["modyfikatory"]
    b.update(id=i, nazwa=w["nazwa"], ranga=w["ranga"], kraina="gory", klasa=w["klasa"], umiejetnosci=list(w["um"]))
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
    t["przod"] = round(t["przod"] + w.get("odstep", 0.0), 3)       # odstep: potwór, który czaruje z miejsca, staje dalej od gracza
    return t


def dane_silnika():
    return json.load(open(os.path.join(REPO, "tools", "walka", "dane_walki.json"), encoding="utf-8"))


def _nazwy(ids):
    import importlib
    for i in ids:
        POTWORY[i]["nazwa"] = importlib.import_module("swiat.gory_potwory." + i).zbuduj().nazwa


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
