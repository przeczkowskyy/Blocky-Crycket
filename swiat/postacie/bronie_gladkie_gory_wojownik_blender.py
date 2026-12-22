# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla bronie_gladkie_gory_wojownik.py: nakładka na wspólne skrypty broni (bez zmian w nich) —
dokłada typ części „siatka” i woła main() legend (broń) albo tarcz (kot z listą „przedmioty”). Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_gory_wojownik_blender.py -- --opis <opis.json>

siatka — gotowa siatka policzona w Pythonie (układ danych: studa, Y w górę, przód +Z):
    wierzch  [[x, y, z], …]
    sciany   [[i, j, k(, l)], …] — kolejność przeciwna do zegara, patrząc z zewnątrz (Roblox nie rysuje tyłu ściany)
    tony     [klucz palety na ścianę]
    ostre    kąt w stopniach: krawędzie ostrzejsze zostają twarde (brak = całość gładka)
    przelicz True: Blender sam obraca ściany na zewnątrz (tylko bryły zamknięte); domyślnie zostaje kolejność z opisu
"""
import json
import math
import os
import sys

import bmesh

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import bronie_gladkie_blender as B  # noqa: E402
import bronie_gladkie_legendy_blender as LB  # noqa: E402
import bronie_gladkie_tarcze_blender as TB  # noqa: E402


def siatka(cz, pal):
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    vs = [bm.verts.new(p) for p in cz["wierzch"]]
    for s, ton in zip(cz["sciany"], cz["tony"]):
        u = []
        for i in s:
            if vs[i] not in u:
                u.append(vs[i])
        if len(u) < 3:
            continue
        try:
            f = bm.faces.new(u)
        except ValueError:                       # ta sama ściana drugi raz
            continue
        f[lt] = pal.nr(ton)
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bm.normal_update()
    if cz.get("przelicz"):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if cz.get("ostre"):
        prog = math.radians(float(cz["ostre"]))
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > prog:
                e.smooth = False
    return bm


B.BUDOWA["siatka"] = siatka

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[argv.index("--opis") + 1], encoding="utf-8") as f:
        koty = json.load(f).get("koty", [])
    (TB if any("przedmioty" in k for k in koty) else LB).main()
