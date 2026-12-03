# -*- coding: utf-8 -*-
"""Rendery do arkusza wszystkiego — skrypt uruchamiany W BLENDERZE przez arkusz_wszystkiego.py (nie wprost).

    blender -b --factory-startup --python swiat/postacie/arkusz_wszystkiego_blender.py -- <zadania.json>

zadania.json:
  {"probki": 24,
   "przedmioty": [{"id", "glb", "kierunek": [x, y, z], "wyj": <png>, "rozmiar": px,
                   "cieciwa": {"gora", "dol", "srodek", "promien", "kolor", "rodzaj"} | null}, …],
   "koty": {"pakiet": <json pakietu postaci>, "rozmiar": px, "wys": [y0, y1], "kierunek": [x, y, z],
            "modele": {<id>: <png>}}}

Przedmioty: GLB (wszystkie siatki: bryła główna, Swiec_*, Orbita_*, Cieciwa), jedno światło i jeden kąt dla
wszystkich, przezroczyste tło, kadr dopasowany do przedmiotu (arkusz docina go do ramki obrazu).
Koty: ortogonalnie, stała skala i wspólna linia stóp (sześcian o boku y1 − y0 wokół osi postaci), poza spoczynkowa,
komiksowy obrys, przezroczyste tło — wszystkie zestawy w tej samej skali (jak rasy_plansze_blender.py).
Siatki, światło, obrys i kamera: biblioteka/blender_postac.py.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as B  # noqa: E402


def walec(nazwa, p0, p1, promien, kolor, swieci=False):
    """Cienki walec między dwoma punktami (układ danych modelu: Y w górę) — cięciwa łuku, której nie ma w siatce GLB."""
    a, b = B.do_blendera(p0), B.do_blendera(p1)
    d = b - a
    dl = d.length
    if dl < 1e-6:
        return None
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=promien, radius2=promien, depth=dl)
    bm.to_mesh(me)
    bm.free()
    m = B.nowy_material(nazwa)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    wyj = nt.nodes.new("ShaderNodeOutputMaterial")
    if swieci:
        sh = nt.nodes.new("ShaderNodeEmission")
        sh.inputs["Color"].default_value = (*B.lin(kolor), 1.0)
        sh.inputs["Strength"].default_value = 3.0
        nt.links.new(sh.outputs["Emission"], wyj.inputs["Surface"])
    else:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled")
        sh.inputs["Base Color"].default_value = (*B.lin(kolor), 1.0)
        sh.inputs["Roughness"].default_value = 0.7
        nt.links.new(sh.outputs["BSDF"], wyj.inputs["Surface"])
    me.materials.append(m)
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (a + b) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0.0, 0.0, 1.0)).rotation_difference(d.normalized())
    return ob


def przedmiot(z, probki):
    sc = B.nowa_scena(30)
    B.przygotuj_render(sc, probki)
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=z["glb"])
    nowe = [o for o in bpy.data.objects if o not in przed]
    siatki = [o for o in nowe if o.type == "MESH"]
    for o in nowe:
        if o.type != "MESH":
            o.hide_render = True
    bpy.context.view_layer.update()
    c = z.get("cieciwa")
    if c:
        r = max(0.011, float(c.get("promien") or 0.012))
        kol = c.get("kolor") or "E8E0CC"
        sw = bool(c.get("swieci"))
        g, d, s = c.get("gora"), c.get("dol"), c.get("srodek")
        if g and d:
            odc = [(g, s), (s, d)] if (s and c.get("rodzaj") == "proca") else [(g, d)]
            for i, (p0, p1) in enumerate(odc):
                ob = walec("Cieciwa_%d" % i, p0, p1, r, kol, sw)
                if ob:
                    siatki.append(ob)
    bpy.context.view_layer.update()
    B.kamera(sc, tuple(z["kierunek"]), B.punkty(siatki), False, margines=1.04, ogniskowa=85.0)
    B.renderuj(sc, z["wyj"], int(z["rozmiar"]), przezroczyste=True, fmt="PNG")
    B.log("PRZEDMIOT", z["id"], z["wyj"])


def koty(k, probki):
    with open(k["pakiet"], encoding="utf-8") as f:
        pak = json.load(f)
    y0, y1 = (float(v) for v in k["wys"])
    a = (y1 - y0) / 2.0
    for d in pak["modele"]:
        wyj = k["modele"].get(d["id"])
        if not wyj or d["rodzaj"] != "postac":
            continue
        sc = B.nowa_scena(30)
        m = B.zbuduj_postac(d, os.path.dirname(wyj))
        B.przygotuj_render(sc, probki)
        B.ustaw_akcje(m["arm"], None)                              # poza spoczynkowa, bez klipu
        bpy.context.view_layer.update()
        B.dodaj_obrys(m["render"], float(k.get("obrys", 0.035)))
        for mat in bpy.data.materials:                             # jak w rasy_plansze_blender: obrys nie ciemni kolorów
            if mat.name.startswith("_Obrys") and hasattr(mat, "use_backface_culling_shadow"):
                mat.use_backface_culling_shadow = True
        pts = [Vector((sx * a, sz * a, y)) for sx in (-1, 1) for sz in (-1, 1) for y in (y0, y1)]
        cam = B.kamera(sc, tuple(k["kierunek"]), pts, True, margines=1.0)
        cam.data.ortho_scale = y1 - y0
        B.renderuj(sc, wyj, int(k["rozmiar"]), przezroczyste=True, fmt="PNG")
        B.log("KOT", d["id"], wyj)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    with open(argv[0], encoding="utf-8") as f:
        zad = json.load(f)
    probki = int(zad.get("probki", 24))
    for z in zad.get("przedmioty") or []:
        try:
            przedmiot(z, probki)
        except Exception as e:                                       # jeden zły model nie zatrzymuje reszty
            B.log("BLAD", z["id"], repr(e))
    if zad.get("koty"):
        koty(zad["koty"], probki)


if __name__ == "__main__":
    main()
