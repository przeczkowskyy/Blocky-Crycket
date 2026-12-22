#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SETY PUSTYNI (D-299, Karol 17.12.2026: przedmioty Pustyni w kuźni Lv 31–40) — ikony gry, katalogi przedmiotów
i wgranie broni. Status: propozycja; LICZBY ROBOCZE. Wzór: sety_las_sklep.py (sety Lasu, D-285).

Osobne pliki (jak Las), czyta je kuźnia (swiat/kuznia/dane.py), przymierzalnia, walka, Index i premie setów:
    swiat/postacie/zbroje_gladkie_pustynia_sklep.json  — części zbroi (format zbroje_gladkie_sklep.json)
    swiat/postacie/bronie_pustynia_sklep.json          — bronie i tarcze setów (format bronie_klas_sklep.json)
    swiat/postacie/sety_pustynia_ikony.json            — rejestr ikon wgranych do Roblox (tools/wgraj_obrazy.py)

JAK DOPISAĆ KOLEJNY SET PUSTYNI (np. epicki Lv 38, rzadki, zwykły) — jedna zmiana w tym pliku:
    1. id zestawu z zbroje_gladkie.py (moduł serii zarejestrowany w _dolacz) dopisz do ZESTAWY;
    2. jego rzadkość i poziom są w RZADKOSC (prefiks id → rzadkość, poziom); liczby zbroi w LICZBY_ZBROI ×
       mnożnik rzadkości (legenda × 1, epik × 0,9, rzadki × 0,8, zwykły × 0,7 — robocze);
    3. broń setu (jeśli jest, GLB i <id>_efekty.json w wynik/bronie_gladkie, chwyt w legendy_wdrozenie.json) — wpis
       w BRONIE; tarcza (wpis w wynik/bronie_gladkie/tarcze_wdrozenie.json) — wpis w TARCZE;
    potem: `ikony` → `wgraj` ikon (tools/wgraj_obrazy.py, polecenie wypisuje `pliki`) → `zapisz` → wgranie modeli
    (zbroje_gladkie_roblox.py wgraj|wstaw <zestaw>, `roblox wgraj|wstaw` tego pliku dla broni) →
    `python -B swiat/kuznia/dane.py` (kuźnia sama bierze przedmioty stopnia „pustynia” do puli klasa × slot) →
    `luau` (linie do src/shared/IkonyPrzedmiotow.luau) → tools/indeks_dane.py, stroje_proba, test_walki2 (--skrypty).

    python -B swiat/postacie/sety_pustynia_sklep.py ikony              # PNG 512 → assets/processed/…/<id>.png
    python -B swiat/postacie/sety_pustynia_sklep.py pliki              # PNG bez numeru w rejestrze (do wgrania)
    python -B swiat/postacie/sety_pustynia_sklep.py zapisz             # oba katalogi JSON
    python -B swiat/postacie/sety_pustynia_sklep.py luau               # linie do src/shared/IkonyPrzedmiotow.luau
    python -B swiat/postacie/sety_pustynia_sklep.py roblox plan|wgraj|wstaw   # bronie i tarcze → BronieKlas

Nie zmienia zbroje_gladkie_pustynia.py ani bronie_gladkie_pustynia.py (modele — inna praca); sekcja „gra” broni powstaje
tylko w pamięci procesu (jak sety Lasu), tarcza Pustyni dochodzi do tarcze_gra.py też tylko w pamięci procesu.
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

KRAINA, NR_STOPNIA, PULA = "pustynia", 4, "Pustynia, Lv 31-40"
# napisy krainy w katalogach — nadpisuje je sety_gory_sklep.py, który używa kodu tego pliku (Karol 21.12, zadanie: Góry)
KRAINY_DOP, DECYZJA, PLIK = "Pustyni", "D-299", "sety_pustynia_sklep.py"
ZRODLO = "D-299 (Karol 17.12.2026): przedmioty Pustyni w kuźni Lv 31-40"
IKONA_BRONI = "swiat/postacie/wynik/bronie_gladkie/%s_ikona.png"
ZESTAWY = ("pustynia_legenda_klepsydra", "pustynia_legenda_sfinks", "pustynia_legenda_faraon")   # legendy (17.12)
ZESTAWY += ("pustynia_epik_skarabeusz", "pustynia_epik_cierniogon", "pustynia_epik_piaskowir")     # epiki Lv 38 (18.12)
ZESTAWY += ("pustynia_rzadki_karawana", "pustynia_rzadki_wydmy", "pustynia_rzadki_astronom")      # rzadkie Lv 35 (18.12)
# Karol 18.12 (zadanie: zwykłe Pustyni): zwykłe Lv 31 (rząd 1 arkuszy) i Lv 33 (rząd 2)
ZESTAWY += ("pustynia_zwykly_piaskownica", "pustynia_zwykly_kaktus", "pustynia_zwykly_latawiec",
            "pustynia_zwykly_daktyle", "pustynia_zwykly_plazowicz", "pustynia_zwykly_zaklinacz")
# prefiks id zestawu → (rzadkość katalogu, mnożnik liczb zbroi, poziom) — D-299: 31 / 33 / 35 / 38 / 40
RZADKOSC = {"pustynia_legenda": ("legendary", 1.0, 40), "pustynia_epik": ("epic", 0.9, 38),
            "pustynia_rzadki": ("rare", 0.8, 35), "pustynia_zwykly": ("common", 0.7, 33)}
# poziom zwykłych per zestaw (rząd 1 = Lv 31, rząd 2 = Lv 33; D-299) — nadpisuje poziom z RZADKOSC
POZIOM_SETU = {"pustynia_zwykly_piaskownica": 31, "pustynia_zwykly_latawiec": 31, "pustynia_zwykly_plazowicz": 31,
               "pustynia_zwykly_kaktus": 33, "pustynia_zwykly_daktyle": 33, "pustynia_zwykly_zaklinacz": 33}
# Karol 18.12 (zadanie: osobne liczby zwykłych 31 i 33): rząd Lv 31 słabszy — mnożnik zbroi 0,6 zamiast 0,7
# (krok ok. 0,05 na poziom jak między 38 a 40); bronie i tarcze Lv 31 niżej mają liczby legendy × 0,6 — robocze
MNOZNIK_SETU = {"pustynia_zwykly_piaskownica": 0.6, "pustynia_zwykly_latawiec": 0.6, "pustynia_zwykly_plazowicz": 0.6}
OPIS_RZADKOSCI = {"legendary": "legenda", "epic": "epicka", "rare": "rzadka", "common": "zwykła"}
SLOT = {"helm": "Helmet", "klata": "Chest", "rekawice": "Gloves", "pas": "Belt", "buty": "Boots"}
WAGA = {"wojownik": 1, "zwiadowca": 1, "mag": 1.75}
SETY_EN = {"pustynia_legenda_klepsydra": "Hourglass Warden", "pustynia_legenda_sfinks": "Sphinx Gaze",
           "pustynia_legenda_faraon": "Cat Pharaoh"}
SETY_EN.update({"pustynia_epik_skarabeusz": "Scarab Plate", "pustynia_epik_cierniogon": "Thorntail Garb",
                "pustynia_epik_piaskowir": "Sandwhirl Robes"})
SETY_EN.update({"pustynia_rzadki_karawana": "Caravan Guard", "pustynia_rzadki_wydmy": "Dune Runner",
                "pustynia_rzadki_astronom": "Star Astronomer"})
SETY_EN.update({"pustynia_zwykly_piaskownica": "Sandbox Knight", "pustynia_zwykly_kaktus": "Cactus Brawler",
                "pustynia_zwykly_latawiec": "Kite Flyer", "pustynia_zwykly_daktyle": "Date Picker",
                "pustynia_zwykly_plazowicz": "Sunbather Mage", "pustynia_zwykly_zaklinacz": "Snake Charmer"})
# LICZBY ROBOCZE zbroi legendy Lv 40: legenda Dżungli (Lv 30) + przyrost Bagno → Dżungla (zbroje_gladkie_sklep.json)
# (klasa, slot) → (baza, krok, cena)
LICZBY_ZBROI = {
    ("wojownik", "Helmet"): ({"pancerz": 11, "Constitution": 11}, {"Constitution": 4}, 2350),
    ("wojownik", "Chest"): ({"pancerz": 20}, {"pancerz": 6}, 3950),
    ("wojownik", "Gloves"): ({"Strength": 14}, {"Strength": 4}, 1200),
    ("wojownik", "Belt"): ({"Constitution": 11}, {"Constitution": 4}, 1200),
    ("wojownik", "Boots"): ({"Dexterity": 14}, {"Dexterity": 4}, 1200),
    ("zwiadowca", "Helmet"): ({"pancerz": 11, "Dexterity": 14}, {"Luck": 4}, 2350),
    ("zwiadowca", "Chest"): ({"pancerz": 20}, {"pancerz": 6}, 3950),
    ("zwiadowca", "Gloves"): ({"Strength": 14}, {"Strength": 4}, 1200),
    ("zwiadowca", "Belt"): ({"Constitution": 11}, {"Constitution": 4}, 1200),
    ("zwiadowca", "Boots"): ({"Dexterity": 14}, {"Dexterity": 4}, 1200),
    ("mag", "Helmet"): ({"Constitution": 11, "Intelligence": 14}, {"Constitution": 4, "Intelligence": 4}, 3300),
    ("mag", "Chest"): ({"pancerz": 26, "Constitution": 11}, {"pancerz": 6, "Constitution": 4}, 4800),
    ("mag", "Gloves"): ({"Intelligence": 14}, {"Intelligence": 4}, 1200),
    ("mag", "Belt"): ({"Constitution": 11, "Strength": 11}, {"Constitution": 4, "Strength": 4}, 2650),
    ("mag", "Boots"): ({"Dexterity": 14}, {"Dexterity": 4}, 1200),
}
# broń setu: (nazwa PL, nazwa EN, poziom, cena, baza, krok) — DMG Las 20 / Bagno 35 / Dżungla 50 → Pustynia 65
BRONIE = {
    "pustynia_legenda_klepsydra": ("Młot Strażnika Klepsydry", "Hourglass Warden Hammer", 40, 5000,
                                   {"bron": 65, "Strength": 9}, {"bron": 5, "Strength": 1}),
    "pustynia_legenda_sfinks": ("Łuk Spojrzenia Sfinksa", "Sphinx Gaze Bow", 40, 4900, {"bron": 65, "Luck": 9},
                                {"bron": 5, "Luck": 1}),
    "pustynia_legenda_faraon": ("Berło Kociego Faraona", "Cat Pharaoh Scepter", 40, 5800,
                                {"bron": 65, "Intelligence": 10}, {"bron": 5, "Intelligence": 1}),
}
# epiki Pustyni (Lv 38): liczby legendy × 0,9 (zaokrąglone od połowy w górę), kroki jak u legend — robocze
BRONIE.update({
    "pustynia_epik_skarabeusz": ("Piaskowy Korbacz", "Sand Flail", 38, 4500, {"bron": 59, "Strength": 8},
                                 {"bron": 5, "Strength": 1}),
    "pustynia_epik_cierniogon": ("Łuk z Kaktusowych Kulek", "Cactus Bead Bow", 38, 4400, {"bron": 59, "Luck": 8},
                                 {"bron": 5, "Luck": 1}),
    "pustynia_epik_piaskowir": ("Kostur z Piaskową Planetą", "Sand Planet Staff", 38, 5200,
                                {"bron": 59, "Intelligence": 9}, {"bron": 5, "Intelligence": 1}),
})
# rzadkie Pustyni (Lv 35): liczby legendy × 0,8 (zaokrąglone od połowy w górę), kroki jak u legend — robocze
BRONIE.update({
    "pustynia_rzadki_karawana": ("Szabla Strażnika Karawany", "Caravan Guard Scimitar", 35, 4000,
                                 {"bron": 52, "Strength": 7}, {"bron": 5, "Strength": 1}),
    "pustynia_rzadki_wydmy": ("Łuk Biegacza Wydm", "Dune Runner Bow", 35, 3900, {"bron": 52, "Luck": 7},
                              {"bron": 5, "Luck": 1}),
    "pustynia_rzadki_astronom": ("Kostur Astronoma Gwiazd", "Star Astronomer Staff", 35, 4650,
                                 {"bron": 52, "Intelligence": 8}, {"bron": 5, "Intelligence": 1}),
})
# zwykłe Pustyni: Lv 33 liczby legendy × 0,7, Lv 31 × 0,6 (Karol 18.12; zaokrąglone od połowy w górę), kroki jak u legend — robocze
BRONIE.update({
    "pustynia_zwykly_piaskownica": ("Łopata Rycerza Piaskownicy", "Sandbox Knight Shovel", 31, 3000,
                                    {"bron": 39, "Strength": 5}, {"bron": 5, "Strength": 1}),
    "pustynia_zwykly_kaktus": ("Kaktusowa Maczuga", "Cactus Club", 33, 3500,
                               {"bron": 46, "Strength": 6}, {"bron": 5, "Strength": 1}),
    "pustynia_zwykly_latawiec": ("Łuk Puszczacza Latawców", "Kite Flyer Bow", 31, 2950,
                                 {"bron": 39, "Luck": 5}, {"bron": 5, "Luck": 1}),
    "pustynia_zwykly_daktyle": ("Łuk Zbieracza Daktyli", "Date Picker Bow", 33, 3450,
                                {"bron": 46, "Luck": 6}, {"bron": 5, "Luck": 1}),
    "pustynia_zwykly_plazowicz": ("Parasol Plażowicza", "Sunbather Parasol", 31, 3500,
                                  {"bron": 39, "Intelligence": 6}, {"bron": 5, "Intelligence": 1}),
    "pustynia_zwykly_zaklinacz": ("Kostur Zaklinacza Węży", "Snake Charmer Staff", 33, 4050,
                                  {"bron": 46, "Intelligence": 7}, {"bron": 5, "Intelligence": 1}),
})
# tarcza setu: klucz w tarcze_wdrozenie.json → (nazwa EN, zestaw, poziom, cena, baza, krok) — Bagno 20 / Dżungla 30 → 40
TARCZE = {"zegar_sloneczny": ("Sundial Shield", "pustynia_legenda_klepsydra", 40, 4300,
                              {"Constitution": 11, "tarcza": 0.1}, {"Constitution": 1, "tarcza": 0.01})}
TARCZE["zwiniety_skarabeusz"] = ("Curled Scarab Shield", "pustynia_epik_skarabeusz", 38, 3900,
                                 {"Constitution": 10, "tarcza": 0.09}, {"Constitution": 1, "tarcza": 0.01})
TARCZE["straznik_karawany"] = ("Caravan Guard Shield", "pustynia_rzadki_karawana", 35, 3450,
                               {"Constitution": 9, "tarcza": 0.08}, {"Constitution": 1, "tarcza": 0.01})
TARCZE["sito"] = ("Sieve Shield", "pustynia_zwykly_piaskownica", 31, 2600,
                  {"Constitution": 7, "tarcza": 0.06}, {"Constitution": 1, "tarcza": 0.01})
TARCZE["lisc_opuncji"] = ("Prickly Pear Pad Shield", "pustynia_zwykly_kaktus", 33, 3000,
                          {"Constitution": 8, "tarcza": 0.07}, {"Constitution": 1, "tarcza": 0.01})
REJESTR = os.path.join(TU, "sety_pustynia_ikony.json")
IKONY_ZBROI = os.path.join(REPO, "assets", "processed", "ZbrojeIkony")
IKONY_BRONI = os.path.join(REPO, "assets", "processed", "BronieEfektyIkony")
WYNIK_BRONI = os.path.join(TU, "wynik", "bronie_gladkie")
KATALOG_ZBROI = os.path.join(TU, "zbroje_gladkie_pustynia_sklep.json")
KATALOG_BRONI = os.path.join(TU, "bronie_pustynia_sklep.json")


def _rzadkosc(zid):
    return RZADKOSC[next(k for k in RZADKOSC if zid.startswith(k))]


def _w_gore(x):
    return int(x + 0.5)


def _tarcza_id(klucz):
    return "tarcza_" + klucz


def rejestr():
    if not os.path.isfile(REJESTR):
        return {}
    with open(REJESTR, encoding="utf-8") as f:
        return json.load(f).get("obrazy", {})


def _roblox(klucz):
    o = rejestr().get(klucz) or {}
    return "rbxassetid://%s" % o["obraz"] if o.get("obraz") else None


def przedmioty_zbroi():
    from swiat.postacie import zbroje_gladkie as ZG
    w = []
    for zid in ZESTAWY:
        z = ZG.opis_zestawu(zid)
        for p in z["przedmioty"]:
            w.append((zid, z, p))
    return w


def _ikona_wycinek(zrodlo, cel):
    """Wycinek bez tła (PNG modelu z Blendera) → 512 × 512 na środku, jak sety_las_sklep.ikony."""
    import cv2
    import numpy as np
    from PIL import Image
    im = np.array(Image.open(zrodlo).convert("RGBA"))
    biel = ((im[..., :3].min(2) > 238) & (im[..., 3] > 0)).astype(np.uint8)
    n, lab, st, _c = cv2.connectedComponentsWithStats(biel, 8)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] > 0.02 * im.shape[0] * im.shape[1]:
            im[lab == k, 3] = 0
    ys, xs = np.nonzero(im[..., 3] > 128)
    im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = 512 * 0.88 / max(im.shape[:2])
    im = cv2.resize(im, (max(1, int(im.shape[1] * k)), max(1, int(im.shape[0] * k))), interpolation=cv2.INTER_AREA)
    out = np.zeros((512, 512, 4), np.uint8)
    oy, ox = (512 - im.shape[0]) // 2, (512 - im.shape[1]) // 2
    out[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
    Image.fromarray(out).save(cel, optimize=True)
    print("ikona:", os.path.relpath(cel, REPO))


def ikony():
    from PIL import Image
    from swiat.postacie import zbroje_gladkie as ZG
    from swiat.postacie import zbroje_gladkie_ikony as IK
    os.makedirs(IKONY_ZBROI, exist_ok=True)
    for _zid, z, p in przedmioty_zbroi():
        im = Image.fromarray(IK.ikona512(os.path.join(ZG.PACZKA, z["arkusz"]), tuple(p["ikona"])))
        im.save(os.path.join(IKONY_ZBROI, p["id"] + ".png"))
        print("ikona:", os.path.relpath(os.path.join(IKONY_ZBROI, p["id"] + ".png"), REPO))
    for bid in BRONIE:
        _ikona_wycinek(os.path.join(WYNIK_BRONI, bid + "_ikona.png"), os.path.join(IKONY_BRONI, bid + ".png"))
    for klucz in TARCZE:
        t = _tarcza_id(klucz)
        _ikona_wycinek(os.path.join(WYNIK_BRONI, t + "_ikona.png"), os.path.join(IKONY_BRONI, t + ".png"))


def pliki():
    rej = rejestr()
    w = [os.path.join(IKONY_ZBROI, p["id"] + ".png") for _z, _o, p in przedmioty_zbroi() if not (rej.get(p["id"]) or {}).get("obraz")]
    w += [os.path.join(IKONY_BRONI, b + ".png") for b in BRONIE if not (rej.get(b) or {}).get("obraz")]
    w += [os.path.join(IKONY_BRONI, _tarcza_id(k) + ".png") for k in TARCZE if not (rej.get(_tarcza_id(k)) or {}).get("obraz")]
    return [os.path.relpath(x, REPO).replace(os.sep, "/") for x in w]


def wpisy_zbroi():
    w = []
    for zid, z, p in przedmioty_zbroi():
        gra, mn, poziom = _rzadkosc(zid)
        poziom = POZIOM_SETU.get(zid, poziom)   # Karol 18.12 (zadanie: zwykłe Pustyni)
        mn = MNOZNIK_SETU.get(zid, mn)          # Karol 18.12 (zadanie: osobne liczby zwykłych 31 i 33)
        klasa, slot = z["klasa"], SLOT[p["rzecz"]]
        baza, krok, cena = LICZBY_ZBROI[(klasa, slot)]
        nazwa_setu = z["nazwa"].split(" — ")[0]
        e = collections.OrderedDict([
            ("id", p["id"]), ("nazwa", p["nazwa"]),
            ("opis", "zbroja gładka %s (%s %s, %s): model z ikony arkusza, na kocie rysuje ją "
                     "src/shared/StrojeKotaSiatki.luau" % (nazwa_setu, OPIS_RZADKOSCI[gra], KRAINY_DOP, DECYZJA)),
            ("klasa", klasa), ("stopien", KRAINA), ("nr_stopnia", NR_STOPNIA), ("slot", slot), ("sprzedawany", True),
            ("cena", int(round(cena * mn / 50.0)) * 50), ("poziom", poziom), ("podstawowy", False),
            ("waga", WAGA[klasa]), ("baza", {k: max(1, _w_gore(v * mn)) for k, v in baza.items()}), ("krok", dict(krok)),
            ("kategoria", "Armor"), ("cialo", "kot"), ("klasy", [klasa]), ("czesc_od", None), ("ukrywa", []),
            ("zestaw", zid), ("czesci", []), ("ikona", "assets/processed/ZbrojeIkony/%s.png" % p["id"]),
            ("pula", PULA), ("stroj_kota", p["id"]), ("nazwa_en", p.get("nazwa_en")), ("rzadkosc", gra),
            ("set", nazwa_setu), ("set_en", SETY_EN.get(zid)), ("kraina", KRAINA)])
        r = _roblox(p["id"])
        if r:
            e["ikona_roblox"] = r
        w.append(e)
    return w


def wpisy_broni():
    with open(os.path.join(WYNIK_BRONI, "legendy_wdrozenie.json"), encoding="utf-8") as f:
        wd = json.load(f)
    from swiat.postacie import zbroje_gladkie as ZG
    w = []
    for bid, (nazwa, nazwa_en, poziom, cena, baza, krok) in BRONIE.items():
        gra = _rzadkosc(bid)[0]
        z = ZG.opis_zestawu(bid)
        c = wd[bid]["chwyt"]
        with open(os.path.join(WYNIK_BRONI, bid + "_efekty.json"), encoding="utf-8") as f:
            ef = json.load(f)
        lewa = c["rodzaj"] == "luk"
        e = collections.OrderedDict([
            ("id", bid), ("nazwa", nazwa), ("nazwa_en", nazwa_en),
            ("opis", "broń setu %s (%s %s, %s): model z ikony arkusza, efekty według swiat/efekty_broni"
                     % (z["nazwa"].split(" — ")[0], OPIS_RZADKOSCI[gra], KRAINY_DOP, DECYZJA)),
            ("klasa", z["klasa"]), ("stopien", KRAINA), ("nr_stopnia", NR_STOPNIA), ("slot", "Weapon"),
            ("sprzedawany", True), ("cena", cena), ("poziom", poziom), ("podstawowy", False), ("waga", WAGA[z["klasa"]]),
            ("baza", baza), ("krok", krok), ("kategoria", "Weapons"), ("cialo", "dowolne"), ("klasy", [z["klasa"]]),
            ("czesc_od", None), ("ukrywa", []), ("zestaw", None), ("czesci", []),
            ("ikona", IKONA_BRONI % bid), ("pula", PULA), ("akcesorium", bid),
            ("chwyt", c["rodzaj"]), ("lapa", "lewa" if lewa else "prawa"),
            ("zaczep", "LeftGripAttachment" if lewa else "RightGripAttachment"),
            ("ikona_roblox", _roblox(bid)), ("rodzaj", wd[bid]["rodzaj"]),
            ("kot", {"zaczep": c["zaczep"], "pos": list(c["pos"]), "rot": list(c["obrot"])}),
            ("rzadkosc", gra), ("set", z["nazwa"].split(" — ")[0]), ("set_en", SETY_EN.get(bid)), ("kraina", KRAINA),
            ("efekty", ef)])
        w.append(e)
    from swiat.postacie import tarcze_gra as TG
    with open(TG.WDROZENIE, encoding="utf-8") as f:
        td = json.load(f)
    for klucz, (nazwa_en, zid, poziom, cena, baza, krok) in TARCZE.items():
        t = td[klucz]
        c = t["chwyt"]
        ef = None
        if t.get("efekty_json"):
            with open(os.path.join(REPO, t["efekty_json"]), encoding="utf-8") as f:
                ef = json.load(f)
        kpos, krot = TG.kot_tarczy(c["pos"], c["rot"], klucz)      # przesunięcie i pochylenie w łapie jak w grze
        e = collections.OrderedDict([
            ("id", t["id"]), ("nazwa", t["nazwa"]), ("nazwa_en", nazwa_en),
            ("opis", "tarcza setu %s (%s %s, %s): model z ikony arkusza, w lewej łapie kota"
                     % (t["zestaw"], OPIS_RZADKOSCI[_rzadkosc(zid)[0]], KRAINY_DOP, DECYZJA)),
            ("klasa", t["klasa"]), ("stopien", KRAINA), ("nr_stopnia", NR_STOPNIA), ("slot", "OffHand"),
            ("sprzedawany", True), ("cena", cena), ("poziom", poziom), ("podstawowy", False), ("waga", WAGA[t["klasa"]]),
            ("baza", baza), ("krok", krok), ("kategoria", "Weapons"), ("cialo", "dowolne"), ("klasy", [t["klasa"]]),
            ("czesc_od", None), ("ukrywa", []), ("zestaw", None), ("czesci", []), ("ikona", t["ikona"]), ("pula", PULA),
            ("akcesorium", t["id"]), ("chwyt", "tarcza"), ("lapa", "lewa"), ("zaczep", "LeftGripAttachment"),
            ("ikona_roblox", _roblox(t["id"])), ("rodzaj", "tarcza"),
            ("kot", {"zaczep": c["zaczep"], "pos": kpos, "rot": krot}),
            ("rzadkosc", _rzadkosc(zid)[0]), ("set", t["zestaw"]), ("set_en", SETY_EN.get(zid)), ("kraina", KRAINA),
            ("efekty", ef)])
        w.append(e)
    return w


def zapisz():
    glowa = {"status": "propozycja", "wersja": 1, "zrodlo": ZRODLO,
             "uwaga": "WYGENEROWANE przez swiat/postacie/%s — nie edytować ręcznie. Pula kuźni "
                      "%s (swiat/kuznia/dane.py). LICZBY ROBOCZE." % (PLIK, KRAINY_DOP)}
    zb = dict(glowa, opis="Zbroje gładkie setów %s jako przedmioty gry (format zbroje_gladkie_sklep.json)." % KRAINY_DOP,
              modul_strojow="src/shared/StrojeKotaSiatki.luau", kontener="ReplicatedStorage/ZbrojeKota",
              przedmioty=wpisy_zbroi())
    br = dict(glowa, opis="Bronie i tarcze setów %s (format bronie_klas_sklep.json)." % KRAINY_DOP,
              kontener="ReplicatedStorage/BronieKlas", przedmioty=wpisy_broni())
    for sciezka, dane in ((KATALOG_ZBROI, zb), (KATALOG_BRONI, br)):
        with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dane, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("zapisano:", os.path.relpath(sciezka, REPO), len(dane["przedmioty"]), "przedmiotów")


def luau():
    rej = rejestr()
    for k in sorted(rej):
        if rej[k].get("obraz"):
            print('\t%s = "rbxassetid://%s",' % (k, rej[k]["obraz"]))


def roblox(co, *dodatki):
    """Bronie i tarcze Pustyni → ReplicatedStorage/BronieKlas narzędziem bronie_klas_roblox.py (wzór
    bronie_gladkie_las_legendy.roblox): sekcja „gra” broni i wpis LICZBY tarczy tylko w pamięci procesu."""
    from swiat.postacie import bronie_gladkie_unique as BGU
    from swiat.postacie import bronie_klas_roblox as BKR
    from swiat.postacie import tarcze_gra as TG
    kat = {b["id"]: b for b in wpisy_broni()}
    stara = BGU.bronie_do_gry

    def bronie_do_gry(tylko=None):
        w = stara(tylko)
        for i in BRONIE:
            if tylko and i not in tylko:
                continue
            sc = os.path.join(WYNIK_BRONI, i + "_efekty.json")
            with open(sc, encoding="utf-8") as f:
                d = json.load(f)
            b = kat[i]
            d["gra"] = {"w_grze": True, "klasa": b["klasa"], "chwyt": b["chwyt"], "rodzaj": b["rodzaj"], "glowna": i,
                        "kot": b["kot"], "kraina": KRAINA, "ikona_roblox": (b["ikona_roblox"] or "").replace(
                            "rbxassetid://", "")}
            w.append({"id": i, "nazwa": b["nazwa"], "glb": os.path.join(WYNIK_BRONI, i + ".glb"), "efekty": sc, "dane": d})
        return w
    BGU.bronie_do_gry = bronie_do_gry
    for klucz, (_en, _z, poziom, cena, baza, krok) in TARCZE.items():
        TG.LICZBY[klucz] = (poziom, cena, baza, krok)
    TG.PULE[KRAINA] = PULA
    tylko = list(BRONIE) + [_tarcza_id(k) for k in TARCZE]
    sys.argv = ["bronie_klas_roblox.py", co, "--tylko", ",".join(tylko)] + list(dodatki)
    BKR.main()


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "zapisz"
    if co == "ikony":
        ikony()
    elif co == "pliki":
        print(" ".join(pliki()))
    elif co == "zapisz":
        zapisz()
    elif co == "luau":
        luau()
    elif co == "roblox":
        roblox(argv[1] if len(argv) > 1 else "plan")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
