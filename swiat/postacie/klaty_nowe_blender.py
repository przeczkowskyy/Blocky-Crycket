# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla swiat/postacie/klaty_nowe.py — klatki piersiowe zbroi od nowa (D-251, pilot 7.12.2026).
Status: propozycja.

To ten sam przebieg co zbroje_gladkie_blender.py (GLB siatek przypiętych do kości, rendery części i kota w zbroi),
z jednym dodatkiem: typ części „siatka” — gotowa siatka z wierzchołków i ścian policzona w Pythonie (płaty ubrania
z grubością, paski, lamówki), z tonem palety na każdej ścianie:

    {"typ": "siatka", "siatka": <nazwa siatki w GLB>, "v": [[x, y, z], …], "f": [[i, j, k(, l)], …],
     "t": [ton ściany, …], "subsurf": 0–2}

Współrzędne jak w zbroje_gladkie.py (świat kota w spoczynku, studa, +X lewa strona kota, +Y góra, +Z przód).
Wspólnych plików Pawła nie zmieniamy: nowy typ dopisujemy do słownika BUDOWA w pamięci tego procesu.

    blender -b --factory-startup --python-exit-code 1 --python klaty_nowe_blender.py -- --opis <opis.json>
"""
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import bmesh  # noqa: E402
import bronie_gladkie_blender as B  # noqa: E402
import zbroje_gladkie_blender as ZGB  # noqa: E402


def siatka(cz, pal):
    """Gotowa siatka (bmesh w układzie danych) z atrybutem tonu ścian; normalne ujednolicone na zewnątrz."""
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    vs = [bm.verts.new(p) for p in cz["v"]]
    bm.verts.ensure_lookup_table()
    for f, t in zip(cz["f"], cz["t"]):
        try:
            sc = bm.faces.new([vs[i] for i in f])
        except ValueError:                       # ściana zdublowana (styk zszytych brzegów)
            continue
        sc[lt] = pal.nr(t)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


B.BUDOWA["siatka"] = siatka

if __name__ == "__main__":
    ZGB.main()
