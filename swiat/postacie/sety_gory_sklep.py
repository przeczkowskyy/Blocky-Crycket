#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SETY GÓR (D-319, Karol 21.12.2026: ikony przyjęte, „Robimy modele 3D i budujemy”) — katalogi przedmiotów Lv 41–50
i wgranie broni do Roblox. Status: propozycja; LICZBY ROBOCZE (ten sam krok co Bagno → Dżungla → Pustynia).

Kod jest wspólny z sety_pustynia_sklep.py: ten plik wczytuje jego osobną kopię i podmienia tylko dane krainy, więc
Pustynia i Góry zawsze mają ten sam format. Lista setów, poziomy, rzadkości i nazwy setów pochodzą z
assets/refs/przedmioty_gory/komplet_v2.json (jedno źródło z ikonami).

    swiat/postacie/zbroje_gladkie_gory_sklep.json  — części zbroi
    swiat/postacie/bronie_gory_sklep.json          — bronie i tarcze setów
    swiat/postacie/sety_gory_ikony.json            — rejestr ikon wgranych do Roblox (tools/wgraj_obrazy.py)

Do katalogu wchodzi tylko set GOTOWY: zbroja zbudowana (5 plików GLB), broń z wpisem w legendy_wdrozenie.json (Wojownik
także tarcza w tarcze_wdrozenie.json) i wszystkie modele wgrane do Roblox (zbroje_gladkie_zasoby.json, bronie_klas_zasoby.json). Dzięki temu można wdrażać sety po kolei.

    python -B swiat/postacie/sety_gory_sklep.py stan                  # które sety są gotowe, czego brakuje
    python -B swiat/postacie/sety_gory_sklep.py zapisz                # oba katalogi JSON
    python -B swiat/postacie/sety_gory_sklep.py luau                  # linie do src/shared/IkonyPrzedmiotow.luau
    python -B swiat/postacie/sety_gory_sklep.py roblox plan|wgraj|wstaw [id,id] [--nowa-wersja]   # bronie i tarcze → BronieKlas
Zbroje: python -B swiat/postacie/zbroje_gladkie_roblox.py wgraj|wstaw <zestaw>.
Trzy Unique (Kapitan, Kosmokot, Szef Kuchni) nie są z krainy — idą do katalogów Unique, nie tutaj.
"""
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

_spec = importlib.util.spec_from_file_location("sety_krainy_gory", os.path.join(TU, "sety_pustynia_sklep.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

KOMPLET = os.path.join(REPO, "assets", "refs", "przedmioty_gory", "komplet_v2.json")
WYNIK_ZBROI = os.path.join(TU, "wynik", "zbroje_gladkie")
# legenda Gór Lv 50 = legenda Pustyni (Lv 40) + ten sam przyrost, który dzieli Dżunglę i Pustynię
PRZYROST_BAZY = {"pancerz": 3, "Constitution": 3, "Strength": 3, "Dexterity": 3, "Intelligence": 3}
WYJATKI_BAZY = {("wojownik", "Chest"): {"pancerz": 5}, ("zwiadowca", "Chest"): {"pancerz": 5}, ("mag", "Chest"): {"pancerz": 7}}
PRZYROST_CENY = {("wojownik", "Helmet"): 650, ("wojownik", "Chest"): 1050, ("zwiadowca", "Helmet"): 650,
                 ("zwiadowca", "Chest"): 1050, ("mag", "Helmet"): 900, ("mag", "Chest"): 1250, ("mag", "Belt"): 700}
# broń legendy Lv 50: DMG 20 / 35 / 50 / 65 → 80; statystyka klasy +2; cena jak krok Dżungla → Pustynia
BRON_LEGENDY = {"wojownik": ("Strength", 11, 6600), "zwiadowca": ("Luck", 11, 6500), "mag": ("Intelligence", 12, 7600)}
TARCZA_LEGENDY = (14, 0.11, 5600)       # Constitution, blok, cena
# mnożnik liczb według poziomu — jak w Pustyni: Lv 41 × 0,6, Lv 43 × 0,7, Lv 45 × 0,8, Lv 48 × 0,9, Lv 50 × 1
MNOZNIK = {41: 0.6, 43: 0.7, 45: 0.8, 48: 0.9, 50: 1.0}
# id zestawu → (broń PL, broń EN[, tarcza PL, tarcza EN]); nazwy z planu krainy §7
NAZWY_BRONI = {
    "gory_zwykly_narciarz": ("Miecz z Narty", "Ski Blade", "Sanki-Talerz", "Saucer Sled"),
    "gory_zwykly_baca": ("Ciupaga", "Herder's Hatchet", "Krążek Sera", "Big Cheese"),
    "gory_rzadki_ratownik": ("Czekan", "Ice Axe", "Łopata Lawinowa", "Avalanche Shovel"),
    "gory_epik_dzwonnik": ("Młot-Taran", "Battering Horn", "Zwinięty Róg", "Curled Horn"),
    "gory_legenda_pasterz": ("Bijak-Dzwon", "Tolling Maul", "Mur Kopczyków", "Cairn Wall"),
    "gory_zwykly_deskarz": ("Łuk z Deski", "Board Bow"),
    "gory_zwykly_jodlujacy": ("Łuk z Rogu Alpejskiego", "Alphorn Bow"),
    "gory_rzadki_wspinacz": ("Łuk z Karabinków", "Carabiner Bow"),
    "gory_epik_skalnik": ("Gwiżdżący Łuk", "Whistle Bow"),
    "gory_legenda_yeti": ("Łuk Lawiny", "Avalanche Bow"),
    "gory_zwykly_kakao": ("Patyk z Pianką", "Marshmallow Stick"),
    "gory_zwykly_pogodynka": ("Kostur-Wiatrowskaz", "Weathervane Staff"),
    "gory_rzadki_zielarka": ("Kostur z Szarotką", "Edelweiss Staff"),
    "gory_epik_orzel": ("Kostur Orła", "Galewing Staff"),
    "gory_legenda_burza": ("Berło-Piorunochron", "Lightning Rod"),
}


def _json(sciezka):
    if not os.path.isfile(sciezka):
        return {}
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def _50(x):
    return int(round(x / 50.0)) * 50


def komplet():
    """id zestawu → opis z komplet_v2.json (tylko sety krainy, bez Unique), w kolejności kompletu."""
    s = _json(KOMPLET)["sety"]
    return {z["id_gry"]: z for z in (s.values() if isinstance(s, dict) else s) if z["id_gry"].startswith("gory_")}


def braki(zid, zestaw, zbroja=True):
    """Czego brakuje setowi; zbroja=False: tylko broń i tarcza (wgranie broni nie czeka na zbroję)."""
    from swiat.postacie import zbroje_gladkie as ZG
    w = []
    try:
        opis = ZG.opis_zestawu(zid) if zbroja else {"przedmioty": []}
    except (KeyError, SystemExit):
        opis = {"przedmioty": []}
        w.append("zbroja: brak modułu")
    for p in opis["przedmioty"]:
        if not os.path.isfile(os.path.join(WYNIK_ZBROI, p["id"] + ".glb")):
            w.append("zbroja: brak " + p["id"] + ".glb")
    if zid not in _json(os.path.join(S.WYNIK_BRONI, "legendy_wdrozenie.json")):
        w.append("broń: brak wpisu w legendy_wdrozenie.json")
    elif not os.path.isfile(os.path.join(S.WYNIK_BRONI, zid + ".glb")):
        w.append("broń: brak GLB")
    if zestaw.get("tarcza_gry") and zestaw["tarcza_gry"] not in _json(os.path.join(S.WYNIK_BRONI, "tarcze_wdrozenie.json")):
        w.append("tarcza: brak wpisu w tarcze_wdrozenie.json")
    if zbroja and not w:                        # do katalogów gry tylko modele, które są już w Roblox
        zb, br = _json(os.path.join(TU, "zbroje_gladkie_zasoby.json")), _json(os.path.join(TU, "bronie_klas_zasoby.json"))
        if not all((zb.get(p["id"]) or {}).get("asset") for p in opis["przedmioty"]):
            w.append("zbroja: niewgrana do Roblox")
        if not all((br.get(i) or {}).get("asset") for i in [zid] + (["tarcza_" + zestaw["tarcza_gry"]]
                                                                    if zestaw.get("tarcza_gry") else [])):
            w.append("broń: niewgrana do Roblox")
    return w


def ustaw(zbroja=True):
    """Dane Gór w prywatnej kopii kodu Pustyni."""
    sety = komplet()
    gotowe = [zid for zid, z in sety.items() if not braki(zid, z, zbroja)]
    if not zbroja:                              # broń przed zbroją: nazwa setu i klasa z wpisu broni i kompletu
        from swiat.postacie import zbroje_gladkie as ZG
        wd = _json(os.path.join(S.WYNIK_BRONI, "legendy_wdrozenie.json"))
        for zid in gotowe:
            try:
                ZG.opis_zestawu(zid)
            except (KeyError, SystemExit):
                ZG.ZESTAWY[zid] = lambda n=wd[zid].get("zestaw") or sety[zid]["nazwa"], k=sety[zid]["klasa"].lower(): {
                    "nazwa": n, "klasa": k, "przedmioty": []}
    S.KRAINA, S.NR_STOPNIA, S.PULA = "gory", 5, "Góry, Lv 41-50"
    S.KRAINY_DOP, S.DECYZJA, S.PLIK = "Gór", "D-319", "sety_gory_sklep.py"
    S.ZRODLO = "D-319 (Karol 21.12.2026): przedmioty Gór w kuźni Lv 41-50"
    S.IKONA_BRONI = "assets/processed/BronieEfektyIkony/%s.png"
    S.ZESTAWY = tuple(gotowe)
    rz = {"Common": "common", "Rare": "rare", "Epic": "epic", "Legendary": "legendary"}
    S.RZADKOSC = {zid: (rz[z["rzadkosc"]], MNOZNIK[z["lv"]], z["lv"]) for zid, z in sety.items()}
    S.POZIOM_SETU, S.MNOZNIK_SETU = {}, {}
    S.SETY_EN = {zid: z["nazwa"] for zid, z in sety.items()}
    pustynia = dict(S.LICZBY_ZBROI)
    S.LICZBY_ZBROI = {}
    for k, (baza, krok, cena) in pustynia.items():
        dod = dict(PRZYROST_BAZY, **WYJATKI_BAZY.get(k, {}))
        S.LICZBY_ZBROI[k] = ({s: v + dod[s] for s, v in baza.items()}, {s: v + 1 for s, v in krok.items()},
                             cena + PRZYROST_CENY.get(k, 300))
    S.BRONIE, S.TARCZE = {}, {}
    for zid in gotowe:
        z, n = sety[zid], NAZWY_BRONI[zid]
        klasa, mn = z["klasa"].lower(), MNOZNIK[z["lv"]]
        stat, ile, cena = BRON_LEGENDY[klasa]
        S.BRONIE[zid] = (n[0], n[1], z["lv"], _50(cena * mn), {"bron": S._w_gore(80 * mn), stat: S._w_gore(ile * mn)},
                         {"bron": 5, stat: 1})
        if z.get("tarcza_gry"):
            con, blok, tcena = TARCZA_LEGENDY
            S.TARCZE[z["tarcza_gry"]] = (n[3], zid, z["lv"], _50(tcena * mn),
                                         {"Constitution": S._w_gore(con * mn), "tarcza": round(blok * mn + 1e-9, 2)},
                                         {"Constitution": 1, "tarcza": 0.01})
    S.REJESTR = os.path.join(TU, "sety_gory_ikony.json")
    S.KATALOG_ZBROI = os.path.join(TU, "zbroje_gladkie_gory_sklep.json")
    S.KATALOG_BRONI = os.path.join(TU, "bronie_gory_sklep.json")
    return sety


def stan(sety):
    for zid, z in sety.items():
        b = braki(zid, z)
        print("%-24s Lv %d  %s" % (zid, z["lv"], "GOTOWY" if not b else "; ".join(b[:3])))
    print("gotowe: %d z %d" % (len(S.ZESTAWY), len(sety)))


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "stan"
    sety = ustaw(zbroja=co != "roblox")
    if co == "stan":
        stan(sety)
    elif co == "roblox":
        if len(argv) > 2:                       # tylko wskazane zestawy (broń i jej tarcza)
            tylko = argv[2].split(",")
            S.BRONIE = {k: v for k, v in S.BRONIE.items() if k in tylko}
            S.TARCZE = {k: v for k, v in S.TARCZE.items() if v[1] in tylko}
        if not S.BRONIE:                        # pusty wybór = „wszystko” w bronie_klas_roblox.py — nigdy tak nie wołać
            print("żaden ze wskazanych setów nie ma gotowej broni")
            return 1
        S.roblox(argv[1] if len(argv) > 1 else "plan", *argv[3:])
    elif co in ("zapisz", "luau"):
        getattr(S, co)()
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
