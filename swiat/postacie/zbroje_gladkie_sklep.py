#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE jako przedmioty gry — dwa katalogi w formacie pula_wojownika_sklep.json. Status: propozycja
(4.12.2026, prośba Pawła: „zbuduj mi te modele w grze wraz z ikonami”), LICZBY ROBOCZE.

    python -B swiat/postacie/zbroje_gladkie_sklep.py            # zapisuje oba katalogi i wypisuje podsumowanie

- zbroje_gladkie_sklep.json — 6 zestawów legendarnych (Bagno Lv 20, Dżungla Lv 30), 30 części;
- zbroje_gladkie_unique_sklep.json — 3 zestawy Unique (Lv 30, niesprzedawane), 15 części — osobny katalog jak bronie
  Unique (bronie_unique_sklep.json): czyta go przymierzalnia, kowal i kuźnia nie.

Na kocie zbroję rysuje src/shared/StrojeKotaSiatki.luau (wzory w ReplicatedStorage/ZbrojeKota) — pole stroj_kota = id.
Ikony: assets/processed/ZbrojeIkony/<id>.png, numery Roblox z rejestru zbroje_gladkie_ikony.json.

Liczby robocze (do decyzji ludzi — nie są kanonem): statystyki części = część tego samego slotu ze stopnia krainy
(sklep_przedmioty.json) × 1,25 dla legendy i × 1,5 (stopień Dżungli) dla Unique; cena legendy = cena stopnia × 2,3.
"""
import collections
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
KATALOG = os.path.join(TU, "zbroje_gladkie_sklep.json")
KATALOG_UNIQUE = os.path.join(TU, "zbroje_gladkie_unique_sklep.json")
SLOT = {"helm": "Helmet", "klata": "Chest", "rekawice": "Gloves", "pas": "Belt", "buty": "Boots"}
KRAINA = {"legenda_krol_topieli": "bagno", "legenda_lowca_ognikow": "bagno", "legenda_arcydruid": "bagno",
          "legenda_pancernik": "dzungla", "legenda_jaguar": "dzungla", "legenda_kaplan_zacmienia": "dzungla"}
PULA = {"bagno": "Bagno, Lv 11-20", "dzungla": "Dżungla, Lv 21-30"}
POZIOM = {"bagno": 20, "dzungla": 30}
NR = {"bagno": 2, "dzungla": 3}
WAGA = {"wojownik": 1, "zwiadowca": 1, "mag": 1.75}
# statystyki części stopnia krainy: [bagno, dżungla] (sklep_przedmioty.json; Mag nie ma tam rękawic i butów — jak klasy
# zbrojne, z Inteligencją w rękawicach)
STOPIEN = {
    ("wojownik", "Helmet"): ({"pancerz": (4, 6), "Constitution": (4, 6)}, {"Constitution": (2, 3)}, (450, 750)),
    ("zwiadowca", "Helmet"): ({"pancerz": (4, 6), "Dexterity": (6, 9)}, {"Luck": (2, 3)}, (450, 750)),
    ("mag", "Helmet"): ({"Constitution": (4, 6), "Intelligence": (6, 9)}, {"Constitution": (2, 3), "Intelligence": (2, 3)}, (650, 1050)),
    ("wojownik", "Chest"): ({"pancerz": (8, 12)}, {"pancerz": (4, 5)}, (800, 1250)),
    ("zwiadowca", "Chest"): ({"pancerz": (8, 12)}, {"pancerz": (4, 5)}, (800, 1250)),
    ("mag", "Chest"): ({"pancerz": (10, 15), "Constitution": (4, 6)}, {"pancerz": (4, 5), "Constitution": (2, 3)}, (1000, 1550)),
    ("wojownik", "Belt"): ({"Constitution": (4, 6)}, {"Constitution": (2, 3)}, (250, 400)),
    ("zwiadowca", "Belt"): ({"Constitution": (4, 6)}, {"Constitution": (2, 3)}, (250, 400)),
    ("mag", "Belt"): ({"Constitution": (4, 6), "Strength": (4, 6)}, {"Constitution": (2, 3), "Strength": (2, 3)}, (550, 850)),
    ("wojownik", "Gloves"): ({"Strength": (6, 9)}, {"Strength": (2, 3)}, (250, 400)),
    ("zwiadowca", "Gloves"): ({"Strength": (6, 9)}, {"Strength": (2, 3)}, (250, 400)),
    ("mag", "Gloves"): ({"Intelligence": (6, 9)}, {"Intelligence": (2, 3)}, (250, 400)),
    ("wojownik", "Boots"): ({"Dexterity": (6, 9)}, {"Dexterity": (2, 3)}, (250, 400)),
    ("zwiadowca", "Boots"): ({"Dexterity": (6, 9)}, {"Dexterity": (2, 3)}, (250, 400)),
    ("mag", "Boots"): ({"Dexterity": (6, 9)}, {"Dexterity": (2, 3)}, (250, 400)),
}


def _ikony_roblox():
    from swiat.postacie import zbroje_gladkie_ikony as IK
    return {k: "rbxassetid://%s" % v["obraz"] for k, v in IK.rejestr().items() if v.get("obraz")}


def wpisy():
    from swiat.postacie import zbroje_gladkie as ZG
    from swiat.postacie import zbroje_gladkie_ikony as IK
    ikony = _ikony_roblox()
    legendy, unique = [], []
    for zid in IK.ZESTAWY:
        z = ZG.opis_zestawu(zid)
        klasa, uniq = z["klasa"], z["rzadkosc"] == "unique"
        kraina = None if uniq else KRAINA[zid]
        i = 1 if (uniq or kraina == "dzungla") else 0
        mnoznik = 1.5 if uniq else 1.25
        nazwa_setu = z["nazwa"].split(" — ")[0]
        for p in z["przedmioty"]:
            slot = SLOT[p["rzecz"]]
            baza, krok, ceny = STOPIEN[(klasa, slot)]
            w = collections.OrderedDict([
                ("id", p["id"]), ("nazwa", p["nazwa"]),
                ("opis", "zbroja gładka %s (%s): model z ikony arkusza Pawła, na kocie rysuje ją "
                         "src/shared/StrojeKotaSiatki.luau" % (nazwa_setu, "unique" if uniq else "legenda")),
                ("klasa", klasa), ("stopien", kraina), ("nr_stopnia", None if uniq else NR[kraina]), ("slot", slot),
                ("sprzedawany", not uniq), ("cena", 0 if uniq else int(round(ceny[i] * 2.3 / 50.0)) * 50),
                ("poziom", 30 if uniq else POZIOM[kraina]), ("podstawowy", False), ("waga", WAGA[klasa]),
                ("baza", {k: int(round(v[i] * mnoznik)) for k, v in baza.items()}),
                ("krok", {k: v[i] for k, v in krok.items()}),
                ("kategoria", "Armor"), ("cialo", "kot"), ("klasy", [klasa]), ("czesc_od", None), ("ukrywa", []),
                ("zestaw", zid), ("czesci", []),
                ("ikona", "assets/processed/ZbrojeIkony/%s.png" % p["id"]),
                ("pula", "Unique (wspólna dla wszystkich krain)" if uniq else PULA[kraina]),
                ("stroj_kota", p["id"]), ("nazwa_en", p.get("nazwa_en")),
                ("rzadkosc", "unique" if uniq else "legendary"), ("set", nazwa_setu), ("kraina", kraina)])
            if p["id"] in ikony:
                w["ikona_roblox"] = ikony[p["id"]]
            (unique if uniq else legendy).append(w)
    return legendy, unique


def zapisz():
    legendy, unique = wpisy()
    for plik, lista, opis in (
            (KATALOG, legendy, "Zbroje gładkie legendarne (Bagno Lv 20, Dżungla Lv 30; 6 zestawów z arkuszy Pawła) jako "
                               "przedmioty gry — katalog w formacie pula_wojownika_sklep.json, czytany przez przymierzalnię."),
            (KATALOG_UNIQUE, unique, "Zbroje gładkie Unique (3 zestawy z arkusza Pawła) jako przedmioty gry — osobny "
                                     "katalog jak bronie_unique_sklep.json: czyta go przymierzalnia, kowal i kuźnia nie.")):
        d = collections.OrderedDict([
            ("opis", opis + " WYGENEROWANE przez swiat/postacie/zbroje_gladkie_sklep.py — nie edytować ręcznie. "
                            "Status: propozycja (4.12.2026), LICZBY ROBOCZE."),
            ("status", "propozycja"), ("wersja", 1), ("modul_strojow", "src/shared/StrojeKotaSiatki.luau"),
            ("kontener", "ReplicatedStorage/ZbrojeKota"), ("przedmioty", lista)])
        with open(plik, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("%s: %d przedmiotów, z ikoną Roblox %d" % (os.path.basename(plik), len(lista),
                                                           sum(1 for p in lista if p.get("ikona_roblox"))))


if __name__ == "__main__":
    zapisz()
