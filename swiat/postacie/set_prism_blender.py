# -*- coding: utf-8 -*-
"""Blender dla setu PRISM ARCHMAGE (set_prism.py): ten sam przebieg co klaty_nowe_blender.py (zbroja) i
bronie_gladkie_legendy_blender.py (kostur), z dwoma dodatkami w pamięci tego procesu — wspólne pliki bez zmian:

  „siatka” z polem "ostre": [[i, j], …]  — ostre krawędzie (fasety kryształów zostają płaskie mimo gładkiego cieniowania);
  "rampa": {nr ściany: [wiersz, [t w rogach]]} — ściana pokazuje przejście barw z wiersza palety (klucze R<litera>0…7,
           osiem kolejnych komórek palety 8 × 8 = jeden płynny gradient w teksturze). Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python set_prism_blender.py -- --opis <opis.json>
"""
import json
import os
import re
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import klaty_nowe_blender  # noqa: E402,F401
import bronie_gladkie_blender as B  # noqa: E402
import bronie_gladkie_unique_blender as U  # noqa: E402

RAMPA = "rampa"


def siatka(cz, pal):
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    lr = bm.loops.layers.uv.new(RAMPA)
    vs = [bm.verts.new(p) for p in cz["v"]]
    bm.verts.ensure_lookup_table()
    rampa = cz.get("rampa") or {}
    for nr, (f, t) in enumerate(zip(cz["f"], cz["t"])):
        try:
            sc = bm.faces.new([vs[i] for i in f])
        except ValueError:
            continue
        r = rampa.get(str(nr)) or rampa.get(nr)
        if r:
            sc[lt] = pal.nr(r[0] + "0")
            for lp, tt in zip(sc.loops, r[1]):
                lp[lr].uv = (1.0 + tt, 1.0)
        else:
            sc[lt] = pal.nr(t)
    for i, j in cz.get("ostre") or ():
        e = bm.edges.get((vs[i], vs[j]))
        if e:
            e.smooth = False
    if cz.get("ostre_wszystkie"):
        for e in bm.edges:
            e.smooth = False
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


_grupa = U.siatka_grupy
_obraz = B.Paleta.obraz


def siatka_grupy(nazwa, czesci, pal, budzet):
    """Jak wspólna funkcja, potem UV ścian z rampą rozciągnięte po wierszu palety."""
    ob = _grupa(nazwa, czesci, pal, budzet)
    me = ob.data
    if RAMPA in me.uv_layers:
        n = len(me.loops)
        r, uv = [0.0] * (2 * n), [0.0] * (2 * n)
        me.uv_layers[RAMPA].data.foreach_get("uv", r)
        me.uv_layers["UVMap"].data.foreach_get("uv", uv)
        for li in range(n):
            if r[2 * li + 1] > 0.5:
                t = min(1.0, max(0.0, r[2 * li] - 1.0))
                uv[2 * li] = (0.5 + 7.0 * t) / 8.0
        me.uv_layers["UVMap"].data.foreach_set("uv", uv)
        me.uv_layers.remove(me.uv_layers[RAMPA])
        me.uv_layers["UVMap"].active = True
        me.uv_layers["UVMap"].active_render = True
    return ob


def obraz(self, nazwa, folder, cs=8):
    img = _obraz(self, nazwa, folder, cs)
    if self.G != 8:
        return img
    import numpy as np
    W = self.G * cs
    a = np.empty(W * W * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(W, W, 4)
    x = (np.arange(W) + 0.5) / cs - 0.5
    for i, k in enumerate(self.klucze):
        if i % 8 == 0 and re.match(r"^R[a-z]0$", k):
            barwy = np.array([B.BP.srgb(self.hex[q])[:3] for q in self.klucze[i:i + 8]], float)
            for c in range(3):
                a[(i // 8) * cs:(i // 8 + 1) * cs, :, c] = np.interp(x, np.arange(8), barwy[:, c])
    img.pixels.foreach_set(a.ravel())
    img.save()
    return img


B.BUDOWA["siatka"] = siatka
U.siatka_grupy = siatka_grupy
B.Paleta.obraz = obraz

if __name__ == "__main__":
    with open(sys.argv[sys.argv.index("--opis") + 1], encoding="utf-8") as f:
        o = json.load(f)
    if o.get("bronie") or any("akcesorium" in k for k in o.get("koty", ())):
        import bronie_gladkie_legendy_blender as M  # noqa: E402
    else:
        import zbroje_gladkie_blender as M  # noqa: E402
    M.main()
    _ = bpy
