# -*- coding: utf-8 -*-
"""zbroje_gladkie_blender.py z jednym dodatkowym typem części: "siatka" (gotowe wierzchołki i ściany) — faliste
i wyszczerbione ronda oraz miękkie kaptury z otworem na twarz (helmy_ikony_2.py). Wywołanie jak oryginał."""
import os
import sys

import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zbroje_gladkie_blender as ZB  # noqa: E402


def siatka(cz, pal):
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    v = [bm.verts.new(Vector(p)) for p in cz["v"]]
    for f in cz["f"]:
        bm.faces.new([v[i] for i in f])
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        n = f.normal
        p = f.calc_center_median()
        f[lt] = pal.nr(ZB.B.ton_sciany(cz.get("tony"), cz.get("ton", "x"), t=0.0, kat=0.0, ny=n.y, koniec=False,
                                       pkt=tuple(p), nrm=tuple(n)))
    return bm


ZB.B.BUDOWA["siatka"] = siatka

if __name__ == "__main__":
    ZB.main()
