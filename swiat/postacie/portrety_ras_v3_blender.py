# -*- coding: utf-8 -*-
"""Blender: głowy nowych kotów ras (v3) na przezroczystym tle. Uruchamia portrety_ras_v3.py."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import koty_ras_v3_blender as W  # noqa: E402

BP, bpy, C3, Vector = W.BP, W.bpy, W.C3, W.Vector


def main():
    with open(sys.argv[sys.argv.index("--opis") + 1], encoding="utf-8") as f:
        opis = json.load(f)
    for r in opis["rasy"]:
        with open(r["cialo"], encoding="utf-8") as f:
            dane = json.load(f)
        BP.nowa_scena(30)
        W.cien(dane)
        sc = W._scena(r["kot"], dane, r["tekstura"])
        for ob in list(bpy.data.objects):
            if ob.name.startswith("_Podloze"):
                bpy.data.objects.remove(ob)
        q = r["zasieg"]
        pts = [Vector(C3 @ Vector((x, y, z))) for x in (-q, q) for y in (2.9 - q, 2.9 + q) for z in (-0.2, 0.2)]
        BP.kamera(sc, r["kot"]["kierunek"], pts, False, margines=1.02, ogniskowa=BP.OGNISKOWA)
        BP.renderuj(sc, r["kot"]["wyj"], r["kot"]["rozmiar"], przezroczyste=True, fmt="PNG")
        W.log("PORTRET", r["kot"]["wyj"])


main()
