# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla bronie_gladkie_tarcze.py: jak bronie_gladkie_legendy_blender.py (wiele siatek w jednym GLB,
siatki Swiec_* z Neonem, rendery ujęć), a kot Wojownik jest renderowany z DWOMA przedmiotami: tarczą w lewej łapie
i mieczem zestawu w prawej (lista "przedmioty": [{glb, kosc, R0, t0}]). Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_tarcze_blender.py -- --opis <opis.json>

Opis jak w bronie_gladkie_unique_blender.py: {"wyj", "tmp", "bronie": [...], "koty": [{plik_pakietu, id_modelu, akcesorium,
przedmioty, klip, klatka, kierunek, tmp, wyj, rozmiar}]}.
"""
import argparse
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as BP  # noqa: E402
import bronie_gladkie_unique_blender as UB  # noqa: E402

log = UB.log
C3, C3T = BP.C3, BP.C3T


def kot(k):
    """Kot z przedmiotami (tarcza, miecz) w klatce klipu: jak bronie_gladkie_unique_blender.kot, ale z listą GLB —
    każdy przedmiot w swojej ramce (R0, t0) na swojej kości."""
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    m = BP.zbuduj_postac(d, k["tmp"])
    for o in list(m["akc"]):
        if o.name.startswith(k["akcesorium"]):
            m["render"].remove(o)
            bpy.data.objects.remove(o)
    wszystkie = []
    for it in k["przedmioty"]:
        przed = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=it["glb"])
        nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
        for o in bpy.data.objects:
            if o not in przed and o not in nowe:
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        M = (C3 @ Matrix(it["R0"]) @ C3T).to_4x4()
        for w in nowe:
            mw = w.matrix_world.copy()
            w.parent = None
            w.matrix_world = Matrix.Translation(C3 @ Vector(it["t0"])) @ M @ mw
            BP.przypnij(w, m["arm"], it["kosc"])
            w.matrix_parent_inverse = Matrix.Identity(4)
        wszystkie += nowe
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    bpy.context.view_layer.update()
    model = m["render"] + wszystkie
    roz = max(BP.wymiary(BP.skrzynka(model)))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))     # obrys tylko na kocie: przedmioty gładkie, jak w grze
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.1, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
    log("KOT", k["wyj"])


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
        glb = os.path.join(wyj, d["id"] + ".glb")
        UB.eksport(list(obs.values()), glb)
        wynik[d["id"]] = {"glb": glb, "trojkaty": {n: UB.B.trojkaty(o) for n, o in obs.items()},
                          "punkty": {n: UB.punkty_danych(o) for n, o in obs.items()},
                          "ujecia": UB.ujecia(d, list(obs.values()), opis.get("tmp", wyj))}
        log("GLB", glb)
    if opis.get("bronie"):
        with open(os.path.join(opis.get("tmp", wyj), "bronie_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        kot(k)


if __name__ == "__main__":
    main()
