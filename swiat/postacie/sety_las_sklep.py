#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SETY EPICKIE I LEGENDARNE LASU (D-285, Karol 16.12.2026) — ikony gry i katalogi przedmiotów. Status: propozycja.

Osobne pliki, żeby nie mieszać się z katalogami kuźni, które zmienia praca nad D-285 (poziomy, Rare, sakwa):
    swiat/postacie/zbroje_gladkie_las_sklep.json     — części zbroi (format zbroje_gladkie_sklep.json)
    swiat/postacie/bronie_las_legendy_sklep.json     — bronie setów (format bronie_klas_sklep.json)
    swiat/postacie/sety_las_ikony.json               — rejestr ikon wgranych do Roblox (tools/wgraj_obrazy.py)
Do puli kuźni trafiają dopiero, gdy kuźnia dostanie stopień Lasu: dopisanie plików do KATALOGI_ZBROI_KUZNI
i KATALOGI_BRONI_KUZNI w swiat/kuznia/dane.py.

Reguła liczb (notatka „Sety epickie i legendarne Lasu oraz epickie Dżungli (propozycja)”): zbroja = części stopnia
Lasu z sklep_przedmioty.json × 1,15 (epicka) / × 1,25 (legenda), zaokrąglenie od połowy w górę; cena × 1,5 / × 2,3
(do 50); broń — liczby w BRONIE niżej (wyżej niż Rare „Giermek” Lv 10, niżej niż legenda Bagna Lv 20).

    python -B swiat/postacie/sety_las_sklep.py ikony     # PNG 512 → assets/processed/ZbrojeIkony/<id>.png
    python -B swiat/postacie/sety_las_sklep.py pliki     # PNG bez numeru w rejestrze (do wgrania)
    python -B swiat/postacie/sety_las_sklep.py zapisz    # oba katalogi JSON
    python -B swiat/postacie/sety_las_sklep.py luau      # linie do src/shared/IkonyPrzedmiotow.luau
"""
import collections
import json
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

ZESTAWY = ("las_legenda_straznik", "las_legenda_jelen", "las_legenda_zoladz")   # legendy (seria po pilocie, 16.12)
ZESTAWY += ("las_epik_troll", "las_epik_wilk", "las_epik_szlam")             # epiki Lasu (16.12)
RZADKOSC = {"las_legenda": ("legendary", 1.25, 2.3, 10), "las_epik": ("epic", 1.15, 1.5, 8)}
SLOT = {"helm": "Helmet", "klata": "Chest", "rekawice": "Gloves", "pas": "Belt", "buty": "Boots"}
WAGA = {"wojownik": 1, "zwiadowca": 1, "mag": 1.75}
SETY_EN = {"las_legenda_straznik": "Grove Guardian", "las_legenda_jelen": "Spirit Stag",
           "las_legenda_zoladz": "Golden Acorn"}
SETY_EN.update({"las_epik_troll": "Forest Troll", "las_epik_wilk": "Thorn Wolf", "las_epik_szlam": "Slime Sorcerer"})
# broń setu: (nazwa PL, nazwa EN, poziom, cena, baza, krok) — „bron” w jednostkach katalogu (DMG)
# Zwiadowca i Mag tą samą proporcją co Wojownik (Rare Lasu Lv 10 + DMG 5 i +1 cecha, cena × 850/650, do 50)
BRONIE = {"las_legenda_straznik": ("Ostrze Serca Gaju", "Heartwood Blade", 10, 850, {"bron": 20, "Strength": 3},
                                   {"bron": 5, "Strength": 1}),
          "las_legenda_jelen": ("Łuk Świetlistego Jelenia", "Spirit Stag Bow", 10, 700, {"bron": 20, "Luck": 3},
                                {"bron": 5, "Luck": 1}),
          "las_legenda_zoladz": ("Berło Złotego Żołędzia", "Golden Acorn Scepter", 10, 950,
                                 {"bron": 20, "Intelligence": 4}, {"bron": 5, "Intelligence": 1})}
# epiki Lasu (Lv 8): broń = Rare klasy (DMG 15 i cecha), cena × 600/650 (do 50) — notatka o setach, reguła liczb
BRONIE.update({
    "las_epik_troll": ("Kamienny Tasak Trolla", "Troll Stone Cleaver", 8, 600, {"bron": 15, "Strength": 2},
                       {"bron": 5, "Strength": 1}),
    "las_epik_wilk": ("Cierniowy Łuk", "Thornbow", 8, 500, {"bron": 15, "Luck": 2}, {"bron": 5, "Luck": 1}),
    "las_epik_szlam": ("Kostur Szlamu", "Slime Staff", 8, 650, {"bron": 15, "Intelligence": 3},
                       {"bron": 5, "Intelligence": 1})})
PULA = "Las, Lv 1-10"
REJESTR = os.path.join(TU, "sety_las_ikony.json")
IKONY_ZBROI = os.path.join(REPO, "assets", "processed", "ZbrojeIkony")
IKONY_BRONI = os.path.join(REPO, "assets", "processed", "BronieEfektyIkony")
WYNIK_BRONI = os.path.join(TU, "wynik", "bronie_gladkie")
KATALOG_ZBROI = os.path.join(TU, "zbroje_gladkie_las_sklep.json")
KATALOG_BRONI = os.path.join(TU, "bronie_las_legendy_sklep.json")


def _rzadkosc(zid):
    return RZADKOSC[next(k for k in RZADKOSC if zid.startswith(k))]


def _w_gore(x):
    return int(math.floor(x + 0.5))


def stopien_lasu():
    """(klasa, slot) → (baza, krok, cena) części stopnia Lasu z sklep_przedmioty.json (pierwsza część slotu)."""
    with open(os.path.join(TU, "sklep_przedmioty.json"), encoding="utf-8") as f:
        d = json.load(f)
    w = {}
    for p in d["przedmioty"]:
        if p.get("stopien") == "las" and p.get("kategoria") == "Armor" and p.get("cena") is not None:
            w.setdefault((p["klasa"], p["slot"]), (p["baza"], p["krok"], p["cena"]))
    # Mag nie ma w stopniu Lasu rękawic i butów — jak w zbroje_gladkie_sklep.py: jak klasy zbrojne, rękawice z Inteligencją
    zamiana = lambda d: {("Intelligence" if k == "Strength" else k): v for k, v in d.items()}  # noqa: E731
    if ("mag", "Gloves") not in w and ("zwiadowca", "Gloves") in w:
        b, k, c = w[("zwiadowca", "Gloves")]
        w[("mag", "Gloves")] = (zamiana(b), zamiana(k), c)
    if ("mag", "Boots") not in w and ("zwiadowca", "Boots") in w:
        w[("mag", "Boots")] = w[("zwiadowca", "Boots")]
    return w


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


def ikony():
    from PIL import Image
    from swiat.postacie import zbroje_gladkie as ZG
    from swiat.postacie import zbroje_gladkie_ikony as IK
    os.makedirs(IKONY_ZBROI, exist_ok=True)
    for _zid, z, p in przedmioty_zbroi():
        im = Image.fromarray(IK.ikona512(os.path.join(ZG.PACZKA, z["arkusz"]), tuple(p["ikona"])))
        im.save(os.path.join(IKONY_ZBROI, p["id"] + ".png"))
        print("ikona:", os.path.relpath(os.path.join(IKONY_ZBROI, p["id"] + ".png"), REPO))
    import cv2
    import numpy as np
    for bid in BRONIE:                       # wycinek bez tła z bronie_gladkie_las_legendy.py → 512 jak bronie_efekty_ikony
        im = np.array(Image.open(os.path.join(WYNIK_BRONI, bid + "_ikona.png")).convert("RGBA"))
        # tło arkusza zamknięte między cięciwą a łęczyskiem (łuk) zostaje białą plamą — duże plamy czystej bieli → przezroczyste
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
        Image.fromarray(out).save(os.path.join(IKONY_BRONI, bid + ".png"), optimize=True)
        print("ikona:", os.path.relpath(os.path.join(IKONY_BRONI, bid + ".png"), REPO))


def pliki():
    rej = rejestr()
    w = [os.path.join(IKONY_ZBROI, p["id"] + ".png") for _z, _o, p in przedmioty_zbroi() if not (rej.get(p["id"]) or {}).get("obraz")]
    w += [os.path.join(IKONY_BRONI, b + ".png") for b in BRONIE if not (rej.get(b) or {}).get("obraz")]
    return [os.path.relpath(x, REPO).replace(os.sep, "/") for x in w]


def wpisy_zbroi():
    st = stopien_lasu()
    w = []
    for zid, z, p in przedmioty_zbroi():
        gra, ms, mc, poziom = _rzadkosc(zid)
        klasa, slot = z["klasa"], SLOT[p["rzecz"]]
        baza, krok, cena = st[(klasa, slot)]
        nazwa_setu = z["nazwa"].split(" — ")[0]
        e = collections.OrderedDict([
            ("id", p["id"]), ("nazwa", p["nazwa"]),
            ("opis", "zbroja gładka %s (%s Lasu, D-285): model z ikony arkusza, na kocie rysuje ją "
                     "src/shared/StrojeKotaSiatki.luau" % (nazwa_setu, "legenda" if gra == "legendary" else "epicka")),
            ("klasa", klasa), ("stopien", "las"), ("nr_stopnia", 1), ("slot", slot), ("sprzedawany", True),
            ("cena", int(round(cena * mc / 50.0)) * 50), ("poziom", poziom), ("podstawowy", False),
            ("waga", WAGA[klasa]), ("baza", {k: _w_gore(v * ms) for k, v in baza.items()}), ("krok", dict(krok)),
            ("kategoria", "Armor"), ("cialo", "kot"), ("klasy", [klasa]), ("czesc_od", None), ("ukrywa", []),
            ("zestaw", zid), ("czesci", []), ("ikona", "assets/processed/ZbrojeIkony/%s.png" % p["id"]),
            ("pula", PULA), ("stroj_kota", p["id"]), ("nazwa_en", p.get("nazwa_en")), ("rzadkosc", gra),
            ("set", nazwa_setu), ("set_en", SETY_EN.get(zid)), ("kraina", "las")])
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
            ("opis", "broń setu %s (%s Lasu, D-285): model z ikony arkusza, efekty według swiat/efekty_broni"
                     % (z["nazwa"].split(" — ")[0], "legenda" if gra == "legendary" else "epicka")),
            ("klasa", z["klasa"]), ("stopien", "las"), ("nr_stopnia", 1), ("slot", "Weapon"), ("sprzedawany", True),
            ("cena", cena), ("poziom", poziom), ("podstawowy", False), ("waga", WAGA[z["klasa"]]), ("baza", baza),
            ("krok", krok), ("kategoria", "Weapons"), ("cialo", "dowolne"), ("klasy", [z["klasa"]]), ("czesc_od", None),
            ("ukrywa", []), ("zestaw", None), ("czesci", []),
            ("ikona", "swiat/postacie/wynik/bronie_gladkie/%s_ikona.png" % bid), ("pula", PULA), ("akcesorium", bid),
            ("chwyt", c["rodzaj"]), ("lapa", "lewa" if lewa else "prawa"),
            ("zaczep", "LeftGripAttachment" if lewa else "RightGripAttachment"),
            ("ikona_roblox", _roblox(bid)), ("rodzaj", wd[bid]["rodzaj"]),
            ("kot", {"zaczep": c["zaczep"], "pos": list(c["pos"]), "rot": list(c["obrot"])}),
            ("rzadkosc", gra), ("set", z["nazwa"].split(" — ")[0]), ("set_en", SETY_EN.get(bid)), ("kraina", "las"),
            ("efekty", ef)])
        w.append(e)
    return w


def zapisz():
    glowa = {"status": "propozycja", "wersja": 1, "zrodlo": "D-285 (Karol 16.12.2026)",
             "uwaga": "WYGENEROWANE przez swiat/postacie/sety_las_sklep.py — nie edytować ręcznie. Poza pulą kuźni, "
                      "dopóki kuźnia nie dostanie stopnia Lasu (swiat/kuznia/dane.py). LICZBY ROBOCZE."}
    zb = dict(glowa, opis="Zbroje gładkie setów epickich i legendarnych Lasu jako przedmioty gry (format "
                          "zbroje_gladkie_sklep.json).", modul_strojow="src/shared/StrojeKotaSiatki.luau",
              kontener="ReplicatedStorage/ZbrojeKota", przedmioty=wpisy_zbroi())
    br = dict(glowa, opis="Bronie setów epickich i legendarnych Lasu (format bronie_klas_sklep.json).",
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
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
