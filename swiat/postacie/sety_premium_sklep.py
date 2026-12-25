#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SETY PREMIUM ZA ROBUXY (D-333, Paweł 24.12.2026) — katalogi przedmiotów trzech legendarnych setów klas: Lionheart
(Wojownik), Kitsune (Zwiadowca), Prism Archmage (Mag). Nazwy części i układ statystyk: przyjęte arkusze
assets/makiety/candy-sky/48j, 48k, 48l; LICZBY z balansu (niżej). Wzór formatu: sety_pustynia_sklep.py.

    python -B swiat/postacie/sety_premium_sklep.py zapisz    # oba katalogi JSON (domyślnie)
    python -B swiat/postacie/sety_premium_sklep.py luau      # dopisuje brakujące ikony do src/shared/IkonyPrzedmiotow.luau

Wynik (nie edytować ręcznie):
    swiat/postacie/zbroje_gladkie_premium_sklep.json  — części zbroi
    swiat/postacie/bronie_premium_sklep.json          — bronie i tarcza
Pole `sklep` = id pozycji w src/shared/SklepRobuxDane.luau (Dane.Sety). Przedmiot z tym polem działa jak zwykły
egzemplarz (EQ, UPGRADE, enchanter, premia kompletu, Index), ale NIE wchodzi do puli kuźni ani do łupu: swiat/kuznia/
dane.py daje go tylko do `przedmioty` i `setySklepu`, a przyznaje go serwer po zakupie karnetu.
Po zmianie: ten plik → swiat/postacie/zbroje_gladkie_sklep.py (Index) → premie_setow.py → tools/indeks_dane.py
--bez-ikon → swiat/kuznia/dane.py.

SIŁA (kryterium D-305: set oszczędza najwyżej ok. 2,4 h gry). Symulacja przejścia gry z ulepszaniem części setu do oceny
S (cztery krainy, mediana; razem 420 przejść bez setu i 240 z setem): siła legendy Lv 20 = 2,37 h (typowy gracz) i
2,50 h (szybki), Lv 17 = 2,21 h i 2,36 h. Dlatego części mają siłę legendy Lv 17 (ok. 0,85 legend Bagna z Lv 20) i ocenę startową F: legenda Bagna (Lv 20) z tą samą oceną jest lepsza,
a legenda Dżungli (Lv 30) na F dorównuje setowi podniesionemu do S. Punkty niżej są w dawnej skali katalogów
(w grze × 10 × 2 za Legendary, czyli 4 = 80 na karcie).
"""
import collections
import json
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
KATALOG_ZBROI = os.path.join(TU, "zbroje_gladkie_premium_sklep.json")
KATALOG_BRONI = os.path.join(TU, "bronie_premium_sklep.json")
MANIFEST = os.path.join(REPO, "assets", "manifest.json")
IKONY = os.path.join(REPO, "src", "shared", "IkonyPrzedmiotow.luau")

KRAINA, NR_STOPNIA, POZIOM = "bagno", 2, 17   # kraina = koszt rolki UPGRADE i zaklęcia; poziom = siła
WAGA = {"wojownik": 1, "zwiadowca": 1, "mag": 1.75}
KONCOWKI = {"Weapon": "bron", "OffHand": "tarcza", "Helmet": "helm", "Chest": "zbroja", "Gloves": "rekawice",
            "Belt": "pas", "Boots": "buty"}
STR, CON, INT, DEX, LUCK = "Strength", "Constitution", "Intelligence", "Dexterity", "Luck"
# set → (klasa, przedrostek id, przedrostek ikon w manifeście, nazwa PL, nazwa EN, {slot: (nazwa PL, nazwa EN, punkty)})
SETY = collections.OrderedDict([
    ("set_lionheart", ("wojownik", "lionheart", "Lionheart", "Lwie Serce", "Lionheart", collections.OrderedDict([
        ("Weapon", ("Ostrze Lwiego Serca", "Lionheart Blade", {"bron": 30, STR: 4, CON: 3.5})),
        ("OffHand", ("Rycząca Tarcza", "Roaring Shield", {"tarcza": 0.08, CON: 4, STR: 3.5})),
        ("Helmet", ("Hełm z Lwią Grzywą", "Lion Mane Helm", {"pancerz": 4, CON: 4, STR: 3.5})),
        ("Chest", ("Królewska Lwia Zbroja", "Royal Lion Plate", {"pancerz": 8.5, CON: 3.5})),
        ("Gloves", ("Rękawice Złotych Pazurów", "Golden Claw Gauntlets", {STR: 7, CON: 3.5})),
        ("Belt", ("Pas Lwiego Stada", "Pride Belt", {CON: 4, STR: 3.5})),
        ("Boots", ("Nagolenniki Lwich Łap", "Lion Paw Greaves", {DEX: 7, STR: 3.5})),
    ]))),
    ("set_kitsune", ("zwiadowca", "kitsune", "Kitsune", "Kitsune", "Kitsune", collections.OrderedDict([
        ("Weapon", ("Łuk Lisiego Ognia", "Foxfire Bow", {"bron": 30, LUCK: 4, DEX: 3.5})),
        ("Helmet", ("Kaptur z Lisią Maską", "Fox Mask Hood", {"pancerz": 4, DEX: 7, CON: 3.5})),
        ("Chest", ("Płaszcz Dziewięciu Ogonów", "Nine-Tail Cloak", {"pancerz": 8.5, DEX: 3.5})),
        ("Gloves", ("Rękawiczki Lisich Łap", "Foxpaw Gloves", {STR: 7, DEX: 3.5})),
        ("Belt", ("Szarfa z Dzwonkiem Duchów", "Spirit Bell Sash", {CON: 4, DEX: 3.5})),
        ("Boots", ("Buty Księżycowego Kroku", "Moonstep Boots", {DEX: 7, CON: 3.5})),
    ]))),
    ("set_prism", ("mag", "prism", "Prism", "Pryzmatyczny Arcymag", "Prism Archmage", collections.OrderedDict([
        ("Weapon", ("Pryzmatyczny Kostur", "Prism Staff", {"bron": 30, INT: 5, LUCK: 3.5})),
        ("Helmet", ("Kapelusz z Koroną Pryzmatu", "Prism Crown Hat", {INT: 7, CON: 4, LUCK: 3.5})),
        ("Chest", ("Szata z Pryzmatycznej Przędzy", "Prismweave Robe", {"pancerz": 10, CON: 4, INT: 3.5})),
        ("Gloves", ("Rękawiczki z Odłamków Światła", "Shardlight Gloves", {INT: 7, CON: 3.5})),
        ("Belt", ("Pas z Tęczowym Rdzeniem", "Rainbow Core Belt", {CON: 4, STR: 4, INT: 3.5})),
        ("Boots", ("Kryształowe Buty", "Crystal Boots", {DEX: 7, INT: 3.5})),
    ]))),
])


def _ikony():
    with open(MANIFEST, encoding="utf-8") as f:
        m = json.load(f)["assets"]
    w = {}
    for zid, (_kl, przed, ikona, _pl, _en, czesci) in SETY.items():
        for slot in czesci:
            klucz = "SklepPremium%s%s" % (ikona, slot)
            numer = (m.get(klucz) or {}).get("roblox_image")
            if not numer:
                raise SystemExit("brak ikony %s w assets/manifest.json (set %s)" % (klucz, zid))
            w["%s_%s" % (przed, KONCOWKI[slot])] = "rbxassetid://%s" % numer
    return w


def modele():
    """id przedmiotu → pola modelu 3D części, które mają już model w Roblox (numer w bronie_klas_zasoby.json albo
    zbroje_gladkie_zasoby.json). Chwyt broni i tarczy: <set>/modele/*_wdrozenie.json zapisane przy budowie."""
    from swiat.postacie import tarcze_gra as TG

    def czytaj(*sciezka):
        with open(os.path.join(TU, *sciezka), encoding="utf-8") as f:
            return json.load(f)
    wgrane = {k for plik in ("bronie_klas_zasoby.json", "zbroje_gladkie_zasoby.json")
              for k, v in czytaj(plik).items() if isinstance(v, dict) and v.get("asset")}
    w = {}
    for zid, (_kl, przed, _ik, _pl, _en, czesci) in SETY.items():
        folder = os.path.join(TU, "wynik", zid, "modele")
        for slot in czesci:
            pid = "%s_%s" % (przed, KONCOWKI[slot])
            if not os.path.isdir(folder):
                continue
            if slot not in ("Weapon", "OffHand"):
                w[pid] = collections.OrderedDict([("stroj_kota", pid)])
                continue
            tarcza = slot == "OffHand"
            wdr = czytaj("wynik", zid, "modele", "tarcze_wdrozenie.json" if tarcza else "legendy_wdrozenie.json")[pid]
            c = wdr["chwyt"]
            if tarcza:
                pos, rot = TG.kot_tarczy(c["pos"], c["rot"], pid)
            else:
                pos, rot = c["pos"], c["obrot"]
            lewa = tarcza or c["rodzaj"] == "luk"
            w[pid] = collections.OrderedDict([
                ("akcesorium", pid), ("chwyt", c["rodzaj"]), ("lapa", "lewa" if lewa else "prawa"),
                ("zaczep", "LeftGripAttachment" if lewa else "RightGripAttachment"), ("rodzaj", c["rodzaj"] if tarcza else wdr["rodzaj"]),   # kostur: chwyt „drzewce”
                ("kot", {"zaczep": c["zaczep"], "pos": list(pos), "rot": list(rot)}),
                ("efekty", czytaj("wynik", zid, "modele", pid + "_efekty.json")["efekty"])])
    return w, wgrane


def wpisy():
    """(części zbroi, bronie i tarcze) — wpisy katalogów w kolejności slotów."""
    ikony = _ikony()
    pola_modelu, wgrane = modele()
    zbroja, bron = [], []
    for zid, (klasa, przed, _ik, set_pl, set_en, czesci) in SETY.items():
        for slot, (nazwa, nazwa_en, punkty) in czesci.items():
            pid = "%s_%s" % (przed, KONCOWKI[slot])
            w_rece = slot in ("Weapon", "OffHand")
            e = collections.OrderedDict([
                ("id", pid), ("nazwa", nazwa), ("nazwa_en", nazwa_en),
                ("opis", "część setu %s za Robuxy (D-333): tylko z zakupu karnetu, bez kucia i łupu" % set_en),
                ("klasa", klasa), ("stopien", KRAINA), ("nr_stopnia", NR_STOPNIA), ("slot", slot), ("sprzedawany", False),
                ("cena", 0), ("poziom", POZIOM), ("podstawowy", False), ("waga", WAGA[klasa]), ("baza", dict(punkty)),
                ("krok", {}), ("kategoria", "Weapons" if w_rece else "Armor"), ("cialo", "dowolne" if w_rece else "kot"),
                ("klasy", [klasa]), ("czesc_od", None), ("ukrywa", []), ("zestaw", None if w_rece else zid),
                ("czesci", []), ("pula", ""), ("ikona_roblox", ikony[pid]), ("rzadkosc", "legendary"),
                ("set", set_pl), ("set_en", set_en), ("kraina", KRAINA), ("sklep", zid)])
            e.update(pola_modelu.get(pid) or {})
            e["model"] = pid in wgrane      # false: karta i liczby działają, ale na kocie nic nie widać
            (bron if w_rece else zbroja).append(e)
    return zbroja, bron


def zapisz():
    glowa = {"status": "propozycja", "wersja": 1, "zrodlo": "D-333 (Paweł 24.12.2026): legendarne sety klas za Robuxy",
             "uwaga": "WYGENEROWANE przez swiat/postacie/sety_premium_sklep.py — nie edytować ręcznie. Przedmioty tylko "
                      "z zakupu (pole sklep); nie wchodzą do puli kuźni ani do łupu."}
    zbroja, bron = wpisy()
    for sciezka, opis, lista in ((KATALOG_ZBROI, "Części zbroi setów za Robuxy (format zbroje_gladkie_sklep.json).", zbroja),
                                 (KATALOG_BRONI, "Bronie i tarcza setów za Robuxy (format bronie_klas_sklep.json).", bron)):
        with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dict(glowa, opis=opis, przedmioty=lista), f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("zapisano:", os.path.relpath(sciezka, REPO), len(lista), "przedmiotów")


def luau():
    """Ikony setów do src/shared/IkonyPrzedmiotow.luau: dopisuje brakujące, poprawia zmienione, reszty nie rusza."""
    with open(IKONY, encoding="utf-8", newline="") as f:
        t = f.read()
    nl = "\r\n" if "\r\n" in t else "\n"
    zmian = 0
    for pid, adres in _ikony().items():
        linia = '\t%s = "%s",' % (pid, adres)
        wzor = re.compile(r'^\t%s = "[^"]*",' % pid, re.M)
        if wzor.search(t):
            nowy = wzor.sub(linia, t)
        else:
            i = t.rindex("}")
            nowy = t[:i] + linia + nl + t[i:]
        zmian += nowy != t
        t = nowy
    if zmian:
        with open(IKONY, "w", encoding="utf-8", newline="") as f:
            f.write(t)
    print("IkonyPrzedmiotow.luau: zmienionych wpisów", zmian)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "zapisz"
    if co == "zapisz":
        zapisz()
    elif co == "luau":
        luau()
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
