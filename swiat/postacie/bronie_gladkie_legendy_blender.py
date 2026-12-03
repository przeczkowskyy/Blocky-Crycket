# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla bronie_gladkie_legendy.py: jak bronie_gladkie_unique_blender.py (wiele siatek w jednym GLB,
siatki Swiec_* z Neonem, rendery ujęć, kot z bronią), plus PUSTE PUNKTY (empty) zapisane w GLB jako węzły — dla łuków
`Cieciwa_Gora`, `Cieciwa_Dol`, `Cieciwa_Srodek` (zaczepienie cięciwy na końcach łęczyska i środek cięciwy w spoczynku;
sama cięciwa jest osobną siatką `Cieciwa`). Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_legendy_blender.py -- --opis <opis.json>

Opis jak w bronie_gladkie_unique_blender.py, broń może mieć dodatkowo "empties": {nazwa: [x, y, z]} (układ danych: studa,
chwyt = (0, 0, 0), oś +Y, przód +Z).
"""
import argparse
import json
import os
import sys

import bpy
from mathutils import Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as BP  # noqa: E402
import bronie_gladkie_unique_blender as UB  # noqa: E402

log = UB.log


def puste_punkty(d):
    """Empty o podanych nazwach i położeniach (układ danych → Blender przez C3, jak wierzchołki siatek)."""
    wynik = []
    for nazwa, pos in (d.get("empties") or {}).items():
        e = bpy.data.objects.new(nazwa, None)
        e.empty_display_type = "PLAIN_AXES"
        e.empty_display_size = 0.04
        e.location = UB.C3 @ Vector(pos)
        bpy.context.scene.collection.objects.link(e)
        wynik.append(e)
    return wynik


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(argv)
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    wyj = opis["wyj"]
    os.makedirs(wyj, exist_ok=True)
    wynik = {}
    for d in opis.get("bronie", []):
        BP.nowa_scena(30)
        obs = UB.bron(d, wyj)
        pp = puste_punkty(d)
        glb = os.path.join(wyj, d["id"] + ".glb")
        UB.eksport(list(obs.values()) + pp, glb)
        wynik[d["id"]] = {"glb": glb, "trojkaty": {n: UB.B.trojkaty(o) for n, o in obs.items()},
                          "punkty": {n: UB.punkty_danych(o) for n, o in obs.items()},
                          "empties": {e.name: [round(v, 4) for v in (UB.C3T @ e.location)] for e in pp},
                          "ujecia": UB.ujecia(d, list(obs.values()), opis.get("tmp", wyj))}
        log("GLB", glb)
    if opis.get("bronie"):
        with open(os.path.join(opis.get("tmp", wyj), "bronie_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        UB.kot(k)


if __name__ == "__main__":
    main()
