#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IKONY BRONI Z EFEKTAMI I TARCZ (legendy Bagna i Dżungli, Unique, tarcze Wojownika) — format ikon gry i rejestr
wgranych obrazów. Status: propozycja (3.12.2026, zlecenie Karola: ikony legend, Unique i tarcz do okien gry).

Źródło: wycinki z arkuszy bez tła wynik/bronie_gladkie/<id>_ikona.png (broń) i tarcza_<id>_ikona.png (tarcza). Format gry
jak ikony zestawów (ZestawyIkony, 512 × 512 RGBA): sylwetka przycięta do niezerowego kanału alfa, wpisana w 88% kwadratu
i wyśrodkowana (ta sama receptura co bronie_gladkie_unique.ikona512). Wyniki: assets/processed/BronieEfektyIkony/<id>.png.

    python -B swiat/postacie/bronie_efekty_ikony.py buduj      # PNG 512 z wycinków (19 plików)
    python -B swiat/postacie/bronie_efekty_ikony.py lista      # id → obraz Roblox (z rejestru)
    python -B swiat/postacie/bronie_efekty_ikony.py luau       # linie `id = "rbxassetid://…",` do IkonyPrzedmiotow (Paweł)

Wgranie do Roblox: tools/wgraj_obrazy.py wgraj --rejestr swiat/postacie/bronie_efekty_ikony.json … (zgoda w rejestrze).
Rejestr czyta bronie_setow.ikony_roblox() → pole ikona_roblox katalogów (bronie_klas_sklep.py), atrybut Ikona akcesorium
w BronieKlas (bronie_klas_roblox.py).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WYNIK = os.path.join(TU, "wynik", "bronie_gladkie")
FOLDER = os.path.join(REPO, "assets", "processed", "BronieEfektyIkony")
REJESTR = os.path.join(TU, "bronie_efekty_ikony.json")
LEGENDY = ("legenda_krol_topieli", "legenda_lowca_ognikow", "legenda_arcydruid", "legenda_pancernik", "legenda_jaguar",
           "legenda_kaplan_zacmienia")
UNIQUE = ("unique_arcykot", "unique_smok", "unique_ninja")
TARCZE_ID = ("tarcza_kolo_ratunkowe", "tarcza_kapelusz_muchomora", "tarcza_packa_na_muchy", "tarcza_pancerz_klodoklapa",
             "tarcza_muszla_przyplywu", "tarcza_parasol_plazowy", "tarcza_plaster_ananasa", "tarcza_kolo_sterowe",
             "tarcza_zwiniety_pancernik", "tarcza_skrzydlo_smoka",
             # 5.12.2026: tarcze Lasu (bronie_gladkie_tarcze_las.py)
             "tarcza_wieko_beczki", "tarcza_szalka_wagi", "tarcza_pokrywka_garnka", "tarcza_dno_banki", "tarcza_giermka")
WSZYSTKIE = LEGENDY + UNIQUE + TARCZE_ID


def zrodlo(id_):
    return os.path.join(WYNIK, id_ + "_ikona.png")


def plik(id_):
    return os.path.join(FOLDER, id_ + ".png")


def buduj():
    import cv2
    import numpy as np
    from PIL import Image
    os.makedirs(FOLDER, exist_ok=True)
    for id_ in WSZYSTKIE:
        im = np.array(Image.open(zrodlo(id_)).convert("RGBA"))
        ys, xs = np.nonzero(im[..., 3] > 128)
        im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = 512 * 0.88 / max(im.shape[:2])
        im = cv2.resize(im, (max(1, int(im.shape[1] * k)), max(1, int(im.shape[0] * k))), interpolation=cv2.INTER_AREA)
        out = np.zeros((512, 512, 4), np.uint8)
        oy, ox = (512 - im.shape[0]) // 2, (512 - im.shape[1]) // 2
        out[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
        Image.fromarray(out).save(plik(id_), optimize=True)
        print("  %-30s %s" % (id_, os.path.relpath(plik(id_), REPO).replace(os.sep, "/")))


def rejestr():
    if not os.path.isfile(REJESTR):
        return {}
    with open(REJESTR, encoding="utf-8") as f:
        return (json.load(f).get("obrazy")) or {}


def ikony_roblox():
    """{id: {"obraz": "rbxassetid://…", "moderacja": …}} dla obrazów z numerem i zgodną sumą pliku (nie wgrany albo
    zmieniony po wgraniu = brak)."""
    wynik = {}
    for k, e in rejestr().items():
        if e.get("obraz") and e.get("wgrany_sha256") == e.get("sha256"):
            wynik[k] = {"obraz": "rbxassetid://" + str(e["obraz"]), "moderacja": e.get("moderacja")}
    # D-319 (Karol 21.12.2026): bronie trzech nowych Unique i tarcza Kapitana — rejestr ikon Gór
    gory = os.path.join(TU, "sety_gory_ikony.json")
    if os.path.isfile(gory):
        with open(gory, encoding="utf-8") as f:
            for k, e in json.load(f)["obrazy"].items():
                if k in ("unique_kapitan", "unique_kosmokot", "unique_szef", "tarcza_ster_okretu") and e.get("obraz"):
                    wynik.setdefault(k, {"obraz": "rbxassetid://" + str(e["obraz"]), "moderacja": e.get("moderacja")})
    return wynik


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "lista"
    if co == "buduj":
        buduj()
    elif co == "luau":
        ik = ikony_roblox()
        for i in WSZYSTKIE:
            if i in ik:
                print('\t%s = "%s",' % (i, ik[i]["obraz"]))
    else:
        ik = ikony_roblox()
        for i in WSZYSTKIE:
            print("%-30s %s" % (i, (ik.get(i) or {}).get("obraz", "— (nie wgrane)")))


if __name__ == "__main__":
    main(sys.argv[1:])
