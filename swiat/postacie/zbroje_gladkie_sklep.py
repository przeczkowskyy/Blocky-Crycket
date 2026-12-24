#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE jako przedmioty gry — trzy katalogi w formacie pula_wojownika_sklep.json i dane okna Index.
Status: propozycja (4.12.2026, prośby Pawła: „zbuduj mi te modele w grze wraz z ikonami”, „każda kraina po kolei
dodawaj też do indeksu”), LICZBY ROBOCZE.

    python -B swiat/postacie/zbroje_gladkie_sklep.py            # zapisuje katalogi, dane Indexu i wypisuje podsumowanie

- zbroje_gladkie_sklep.json — 6 zestawów legendarnych (Bagno Lv 20, Dżungla Lv 30), 30 części;
- zbroje_gladkie_unique_sklep.json — 3 zestawy Unique (Lv 30, niesprzedawane), 15 części — osobny katalog jak bronie
  Unique (bronie_unique_sklep.json): czyta go przymierzalnia, kowal i kuźnia nie;
- zbroje_gladkie_krainy_sklep.json — zestawy zwykłe i epickie krain (Bagno od Lv 11, Dżungla od Lv 21);
  D-285 (Karol 16.12.2026, pytanie 234 a): zestaw ma poziom setu broni o tej samej nazwie (bronie_klas_sklep.json:
  Bagno 11 / 13 / 15, epickie 18; Dżungla 21 / 23 / 25, epickie 28); najwyższy zwykły zestaw klasy w krainie to Rare
  (rzadkie_sety.py) — rzadkosc „rare” w katalogu i w oknie Index;
- src/shared/ZbrojeGladkieIndeks.luau — zestawy w oknie Index (OknoIndeksuClient): tylko te, których wszystkie części
  mają już model w Roblox (zbroje_gladkie_zasoby.json). Statystyki do podpowiedzi bierze tools/indeks_dane.py z katalogów.

Na kocie zbroję rysuje src/shared/StrojeKotaSiatki.luau (wzory w ReplicatedStorage/ZbrojeKota) — pole stroj_kota = id.
Ikony: assets/processed/ZbrojeIkony/<id>.png, numery Roblox z rejestru zbroje_gladkie_ikony.json.

Liczby robocze (do decyzji ludzi — nie są kanonem): statystyki części = część tego samego slotu ze stopnia krainy
(sklep_przedmioty.json) × 1 dla zbroi zwykłej, × 1,15 dla epickiej, × 1,25 dla legendy i × 1,5 (stopień Dżungli) dla
Unique; cena = cena stopnia × 1 (zwykła), × 1,5 (epicka), × 2,3 (legenda).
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
KATALOG_KRAINY = os.path.join(TU, "zbroje_gladkie_krainy_sklep.json")
ZASOBY = os.path.join(TU, "zbroje_gladkie_zasoby.json")
INDEKS_LUAU = os.path.join(REPO, "src", "shared", "ZbrojeGladkieIndeks.luau")
SLOT = {"helm": "Helmet", "klata": "Chest", "rekawice": "Gloves", "pas": "Belt", "buty": "Boots"}
KRAINA = {"legenda_krol_topieli": "bagno", "legenda_lowca_ognikow": "bagno", "legenda_arcydruid": "bagno",
          "legenda_pancernik": "dzungla", "legenda_jaguar": "dzungla", "legenda_kaplan_zacmienia": "dzungla"}
PULA = {"bagno": "Bagno, Lv 11-20", "dzungla": "Dżungla, Lv 21-30"}
POZIOM = {"bagno": 20, "dzungla": 30}
POZIOM_OD = {"bagno": 11, "dzungla": 21}
NR = {"bagno": 2, "dzungla": 3}
WAGA = {"wojownik": 1, "zwiadowca": 1, "mag": 1.75}
KLASA_GRY = {"wojownik": "Warrior", "zwiadowca": "Scout", "mag": "Mage"}
# rzadkość zestawu (pole „rzadkosc” opisu) -> (nazwa w grze, mnożnik statystyk, mnożnik ceny, poziom ponad początek krainy)
RZADKOSC = {"zwykly": ("common", 1.0, 1.0, 0), "epicki": ("epic", 1.15, 1.5, 5)}
# D-285: set Rare (rzadkie_sety.py) — statystyki i cena jak zwykły; mocniejszy przez rzadkość egzemplarza w kuźni
RZADKI = ("rare", 1.0, 1.0)
KOLEJNOSC = {"common": 0, "rare": 1, "epic": 2, "legendary": 3, "unique": 4}
# angielskie nazwy zestawów legend i Unique (zestawy krain mają pole nazwa_en w opisie)
SETY_EN = {"unique_smok": "Storm Dragon", "unique_ninja": "Moonshadow", "unique_arcykot": "Cosmic Archcat",
           "unique_kapitan": "Captain Whiskerbeard", "unique_kosmokot": "Cosmo Ranger", "unique_szef": "Master Chef Mage"}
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
    w = {k: "rbxassetid://%s" % v["obraz"] for k, v in IK.rejestr().items() if v.get("obraz")}
    # D-319 (Karol 21.12.2026): ikony trzech nowych Unique leżą w rejestrze ikon Gór
    with open(os.path.join(TU, "sety_gory_ikony.json"), encoding="utf-8") as f:
        w.update({k: "rbxassetid://%s" % v["obraz"] for k, v in json.load(f)["obrazy"].items()
                  if k.startswith(IK.NOWE_UNIQUE) and v.get("obraz")})
    return w


def _wspolny_poczatek(nazwy):
    """Najdłuższy wspólny początek (całe słowa) angielskich nazw części — nazwa zestawu legendy."""
    slowa = [n.split() for n in nazwy if n]
    w = []
    for grupa in zip(*slowa):
        if len(set(grupa)) != 1:
            break
        w.append(grupa[0])
    return " ".join(w)


def poziomy_setow_broni():
    """D-285 (pytanie 234 a): (kraina, klasa, nazwa setu) → poziom broni setu z bronie_klas_sklep.json."""
    sciezka = os.path.join(TU, "bronie_klas_sklep.json")
    if not os.path.isfile(sciezka):
        return {}
    with open(sciezka, encoding="utf-8") as f:
        bronie = json.load(f)["przedmioty"]
    wyn = {(b["kraina"], b["klasa"], b["set"]): b["poziom"] for b in bronie
           if b.get("kraina") and b.get("set") and b["slot"] == "Weapon"}
    # broń zestawu po id (pole `bron` zestawu): zbroja nazwana inaczej niż set broni, np. „Strażnik Słońca” → „Słońce”
    wyn.update({b["id"]: b["poziom"] for b in bronie if b.get("kraina") and b["slot"] == "Weapon"})
    return wyn


def zestawy():
    """[(id zestawu, opis, kraina albo None, rzadkość w grze, mnożnik statystyk, mnożnik ceny, poziom, nazwa EN)]."""
    from swiat.postacie import rzadkie_sety as RS
    from swiat.postacie import zbroje_gladkie as ZG
    from swiat.postacie import zbroje_gladkie_ikony as IK
    poziom_setu = poziomy_setow_broni()
    w = []
    for zid in IK.zestawy() + IK.zestawy_nowe_unique():
        z = ZG.opis_zestawu(zid)
        rz = z["rzadkosc"]
        if rz == "unique":
            kraina, gra, ms, mc, poziom = None, "unique", 1.5, 0.0, 30
        elif rz in RZADKOSC:
            kraina = zid.split("_")[0]
            gra, ms, mc, dp = RZADKOSC[rz]
            # D-285: poziom setu broni o tej samej nazwie (dawniej wszystkie zwykłe na początku krainy, epickie +5)
            poziom = poziom_setu.get((kraina, z["klasa"], z["nazwa"].split(" — ")[0]),
                                     poziom_setu.get(z.get("bron"), POZIOM_OD[kraina] + dp))
            if RS.rzadki_zestaw(zid):
                if rz != "zwykly":
                    raise ValueError("zestaw %s: Rare tylko z zestawu zwykłego (rzadkie_sety.py)" % zid)
                gra, ms, mc = RZADKI
        else:
            kraina, gra, ms, mc = KRAINA[zid], "legendary", 1.25, 2.3
            poziom = POZIOM[kraina]
        en = (z.get("nazwa_en") or SETY_EN.get(zid) or _wspolny_poczatek([p.get("nazwa_en") for p in z["przedmioty"]])
              or z["nazwa"].split(" — ")[0])
        w.append((zid, z, kraina, gra, ms, mc, poziom, en))
    return w


def wpisy():
    ikony = _ikony_roblox()
    legendy, unique, krainy = [], [], []
    for zid, z, kraina, gra, ms, mc, poziom, _en in zestawy():
        klasa, uniq = z["klasa"], gra == "unique"
        i = 1 if (uniq or kraina == "dzungla") else 0
        nazwa_setu = z["nazwa"].split(" — ")[0]
        rodzaj = {"unique": "unique", "legendary": "legenda", "epic": "epicka", "rare": "rzadka", "common": "zwykła"}[gra]
        for p in z["przedmioty"]:
            slot = SLOT[p["rzecz"]]
            baza, krok, ceny = STOPIEN[(klasa, slot)]
            w = collections.OrderedDict([
                ("id", p["id"]), ("nazwa", p["nazwa"]),
                ("opis", "zbroja gładka %s (%s): model z ikony arkusza Pawła, na kocie rysuje ją "
                         "src/shared/StrojeKotaSiatki.luau" % (nazwa_setu, rodzaj)),
                ("klasa", klasa), ("stopien", kraina), ("nr_stopnia", None if uniq else NR[kraina]), ("slot", slot),
                ("sprzedawany", not uniq), ("cena", 0 if uniq else int(round(ceny[i] * mc / 50.0)) * 50),
                ("poziom", poziom), ("podstawowy", False), ("waga", WAGA[klasa]),
                ("baza", {k: int(round(v[i] * ms)) for k, v in baza.items()}),
                ("krok", {k: v[i] for k, v in krok.items()}),
                ("kategoria", "Armor"), ("cialo", "kot"), ("klasy", [klasa]), ("czesc_od", None), ("ukrywa", []),
                ("zestaw", zid), ("czesci", []),
                ("ikona", "assets/processed/ZbrojeIkony/%s.png" % p["id"]),
                ("pula", "Unique (wspólna dla wszystkich krain)" if uniq else PULA[kraina]),
                ("stroj_kota", p["id"]), ("nazwa_en", p.get("nazwa_en")),
                ("rzadkosc", gra), ("set", nazwa_setu), ("kraina", kraina)])
            if p["id"] in ikony:
                w["ikona_roblox"] = ikony[p["id"]]
            (unique if uniq else legendy if gra == "legendary" else krainy).append(w)
    return legendy, unique, krainy


def _lua(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def zestawy_lasu(plik="zbroje_gladkie_las_sklep.json", kraina="las"):
    """D-285 (16.12.2026, agent Karola): sety epickie i legendarne Lasu z osobnego katalogu swiat/postacie/
    sety_las_sklep.py (zbroje_gladkie_las_sklep.json) w kształcie zestawy() — tylko do okna Index (katalogów nie
    przepisujemy)."""
    # Karol 17.12.2026 (zadanie: kuźnia Pustyni): ten sam kształt dla setów Pustyni (sety_pustynia_sklep.py)
    sciezka = os.path.join(TU, plik)
    if not os.path.isfile(sciezka):
        return []
    with open(sciezka, encoding="utf-8") as f:
        przedmioty = json.load(f)["przedmioty"]
    rzecz = {v: k for k, v in SLOT.items()}
    S = collections.OrderedDict()
    for p in przedmioty:
        z = S.setdefault(p["zestaw"], {"klasa": p["klasa"], "przedmioty": [], "gra": p["rzadkosc"],
                                       "poziom": p["poziom"], "en": p.get("set_en") or p["set"]})
        z["przedmioty"].append({"id": p["id"], "nazwa": p["nazwa"], "nazwa_en": p.get("nazwa_en"),
                                "rzecz": rzecz[p["slot"]]})
    return [(zid, z, kraina, z["gra"], None, None, z["poziom"], z["en"]) for zid, z in S.items()]


def indeks_luau():
    """src/shared/ZbrojeGladkieIndeks.luau: zestawy, których wszystkie części mają model w Roblox."""
    with open(ZASOBY, encoding="utf-8") as f:
        zasoby = json.load(f)
    lista = [x for x in zestawy() + zestawy_lasu() + zestawy_lasu("zbroje_gladkie_pustynia_sklep.json", "pustynia")
             + zestawy_lasu("zbroje_gladkie_gory_sklep.json", "gory")   # Karol 21.12 (zadanie: Góry — D-319): sety_gory_sklep.py
             if all((zasoby.get(p["id"]) or {}).get("asset") for p in x[1]["przedmioty"])]
    # D-333 (Paweł 24.12.2026): legendarne sety za Robuxy (sety_premium_sklep.py) — pole sklep = true: okno Index pokazuje
    # je dopiero, gdy gracz ma choć jedną część; bez modelu 3D (bezModelu = true) nie da się ich przymierzyć
    premium = zestawy_lasu("zbroje_gladkie_premium_sklep.json", "bagno")
    bez_modelu = {x[0] for x in premium if not all((zasoby.get(p["id"]) or {}).get("asset") for p in x[1]["przedmioty"])}
    sklepowe = {x[0] for x in premium}
    lista += premium
    lista.sort(key=lambda x: ({"las": 0, "bagno": 1, "dzungla": 2, "pustynia": 3, "gory": 4}.get(x[2], 5), KOLEJNOSC[x[3]]))   # stabilne
    linie = ["-- WYGENEROWANE przez swiat/postacie/zbroje_gladkie_sklep.py — nie edytuj ręcznie.",
             "-- Zbroje gładkie (wzory w ReplicatedStorage.ZbrojeKota, ubiera je Shared.StrojeKotaSiatki) w oknie Index:",
             "-- zestaw po zestawie według krain i rzadkości; ikony w Shared.IkonyPrzedmiotow, statystyki w",
             "-- Shared.IndeksPrzedmioty. Status: propozycja (Paweł 4.12.2026: „dodawaj też do indeksu”).",
             "return {", "\tzestawy = {"]
    for zid, z, kraina, gra, _ms, _mc, poziom, en in lista:
        linie.append("\t\t{ id = %s, nazwa = %s, klasa = %s, kraina = %s, rzadkosc = %s, poziom = %d, %sprzedmioty = {"
                     % (_lua(zid), _lua(en), _lua(KLASA_GRY[z["klasa"]]), _lua(kraina or ""), _lua(gra), poziom,
                        ("sklep = true, " if zid in sklepowe else "") + ("bezModelu = true, " if zid in bez_modelu else "")))
        for p in z["przedmioty"]:
            linie.append("\t\t\t{ id = %s, nazwa = %s, slot = %s }," % (_lua(p["id"]), _lua(p.get("nazwa_en") or p["nazwa"]),
                                                                       _lua(SLOT[p["rzecz"]])))
        linie.append("\t\t} },")
    linie += ["\t},", "}", ""]
    with open(INDEKS_LUAU, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linie))
    print("%s: %d zestawów (%s)" % (os.path.basename(INDEKS_LUAU), len(lista),
                                     ", ".join("%s %d" % (k, sum(1 for x in lista if x[3] == k)) for k in KOLEJNOSC)))
    for x in lista:
        print("   %-26s %-9s %-9s %s" % (x[0], x[2] or "-", x[3], x[7]))


def zapisz():
    legendy, unique, krainy = wpisy()
    for plik, lista, opis in (
            (KATALOG, legendy, "Zbroje gładkie legendarne (Bagno Lv 20, Dżungla Lv 30; 6 zestawów z arkuszy Pawła) jako "
                               "przedmioty gry — katalog w formacie pula_wojownika_sklep.json, czytany przez przymierzalnię."),
            (KATALOG_UNIQUE, unique, "Zbroje gładkie Unique (3 zestawy z arkusza Pawła) jako przedmioty gry — osobny "
                                     "katalog jak bronie_unique_sklep.json: czyta go przymierzalnia, kowal i kuźnia nie."),
            (KATALOG_KRAINY, krainy, "Zbroje gładkie zwykłe i epickie krain (Bagno od Lv 11, Dżungla od Lv 21; zestawy "
                                     "z arkuszy Pawła) jako przedmioty gry — katalog w formacie pula_wojownika_sklep.json; "
                                     "czyta go tools/indeks_dane.py (podpowiedzi w oknie Index).")):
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
    indeks_luau()


if __name__ == "__main__":
    zapisz()
