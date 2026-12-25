#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sety za Robuxy (D-333, D-336) do gry: wgranie i wstawienie modeli prosto z wynik/<set>/modele.

    python -B swiat/postacie/set_premium_roblox.py lionheart|kitsune|prism zbroja|bron plan
    python -B swiat/postacie/set_premium_roblox.py … zbroja|bron wgraj|wstaw --studio <id> [--nowa-wersja]

Używa tych samych narzędzi co reszta przedmiotów (zbroje_gladkie_roblox, bronie_klas_roblox). Broń i tarczę podajemy im
tylko w tym procesie, dlatego set nie trafia do puli kowala, kuźni ani łupu. Po wgraniu: sety_premium_sklep.py zapisz.
"""
import importlib
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def roblox(sid, modele, argv):
    grupa, co, reszta = argv[0], argv[1], argv[2:]
    if grupa == "zbroja":
        from swiat.postacie import zbroje_gladkie_roblox as ZR
        sys.argv = ["zbroje_gladkie_roblox.py", co, sid] + reszta
        ZR.main()
        return
    from swiat.postacie import bronie_gladkie_unique as U
    from swiat.postacie import bronie_klas_roblox as BKR
    from swiat.postacie import sety_premium_sklep as SP
    from swiat.postacie import tarcze_gra as TG
    kat = {b["id"]: b for b in SP.wpisy()[1] if b["sklep"] == sid}
    tarcze = [i for i in kat if i.endswith("_tarcza")]
    bronie_ = [i for i in kat if i not in tarcze]

    def dane(i):
        with open(os.path.join(modele, i + "_efekty.json"), encoding="utf-8") as f:
            return json.load(f)

    def numer(i):
        return kat[i]["ikona_roblox"].replace("rbxassetid://", "")

    def bronie_do_gry(tylko=None):
        w = []
        for i in bronie_:
            d, b = dane(i), kat[i]
            d["gra"] = {"w_grze": True, "klasa": b["klasa"], "chwyt": b["chwyt"], "rodzaj": b["rodzaj"], "glowna": i,
                        "kot": b["kot"], "kraina": b["kraina"], "ikona_roblox": numer(i)}
            w.append({"id": i, "nazwa": b["nazwa"], "glb": os.path.join(modele, i + ".glb"), "efekty": None, "dane": d})
        return w

    def tarcze_do_gry(tylko=None):
        return [{"id": i, "nazwa": kat[i]["nazwa"], "klasa": kat[i]["klasa"], "glb": os.path.join(modele, i + ".glb"),
                 "rzadkosc": kat[i]["rzadkosc"], "kraina": kat[i]["kraina"], "zestaw": kat[i]["set"], "kot": kat[i]["kot"],
                 "efekty": dane(i)} for i in tarcze]

    stare = BKR.bronie

    def bronie(tylko=None):
        w = [x for x in stare(tylko) if x["id"] in kat]
        for x in w:
            x["ikona"], x["zrodlo"] = numer(x["id"]), "swiat/postacie/%s.py (set za Robuxy, D-333)" % sid
        return w
    U.bronie_do_gry, TG.tarcze_do_gry, BKR.bronie = bronie_do_gry, tarcze_do_gry, bronie
    sys.argv = ["bronie_klas_roblox.py", co, "--tylko", ",".join(kat)] + reszta
    BKR.main()


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 3 or argv[0] not in ("lionheart", "kitsune", "prism"):
        print(__doc__)
        return
    m = importlib.import_module("swiat.postacie.set_" + argv[0])
    m.przygotuj()
    roblox(m.SID, m.MODELE, argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
