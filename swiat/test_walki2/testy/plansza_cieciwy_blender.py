# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla testy/plansza_cieciwy.py: kot z łukiem (GLB bez cięciwy) w klatce klipu i cięciwa jako
dwa odcinki do punktu naciągu, strzała na cięciwie albo w locie. Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python plansza_cieciwy_blender.py -- --opis <opis.json>

Opis: {"koty": [{… jak bronie_gladkie_blender.kot …, "dodatki": [bryła, …], "kierunki": [[x, y, z], …],
       "wyjscia": [plik, …]}]}
Bryła (układ danych modelu: studa, Y w górę, przód +Z): {"typ": "blok" | "walec" | "stozek" | "kula", "c": środek,
"osie": [X, Y, Z] (wektory jednostkowe), "s": [sx, sy, sz] (walec i stożek: oś = Y, sx = średnica podstawy),
"kolor": RRGGBB, "swieci": bool}.
"""
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

TU = os.path.dirname(os.path.abspath(__file__))
POSTACIE = os.path.join(os.path.dirname(os.path.dirname(TU)), "postacie")
sys.path.insert(0, POSTACIE)
import bronie_gladkie_blender as BGB  # noqa: E402

BP = BGB.BP
C3, C3T = BP.C3, BP.C3T


def log(*a):
    print("CIECIWA |", *a, flush=True)


_materialy = {}


def material(kolor, swieci):
    k = (kolor, swieci)
    if k not in _materialy:
        m = BP.material_prosty("Cieciwa_%s_%d" % k, kolor, 0.5)
        if swieci:
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Emission Color"].default_value = (*BP.lin(kolor), 1.0)
            bsdf.inputs["Emission Strength"].default_value = 2.0
        _materialy[k] = m
    return _materialy[k]


def bryla(d):
    """Prymityw w układzie danych → obiekt Blendera."""
    if d["typ"] == "blok":
        bpy.ops.mesh.primitive_cube_add(size=1.0)
    elif d["typ"] == "walec":
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.5, depth=1.0)
    elif d["typ"] == "kula":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.5)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.5, radius2=0.0, depth=1.0)
    ob = bpy.context.view_layer.objects.active
    X, Y, Z = (Vector(v) for v in d["osie"])
    sx, sy, sz = d["s"]
    if d["typ"] in ("blok", "kula"):
        R = Matrix((X * sx, Y * sy, Z * sz)).transposed()          # kolumny = osie lokalne × rozmiar
    else:                                                         # prymityw Blendera ma oś w lokalnym Z
        R = Matrix((X * sx, Z * sz, Y * sy)).transposed()
    Rb = C3 @ R
    ob.matrix_world = Matrix.Translation(C3 @ Vector(d["c"])) @ Rb.to_4x4()
    ob.data.materials.append(material(d.get("kolor", "FFFFFF"), bool(d.get("swieci"))))
    for p in ob.data.polygons:
        p.use_smooth = d["typ"] != "blok"
    return ob


def kot(k):
    """Jak bronie_gladkie_blender.kot, z dodatkami (cięciwa, strzała) i kilkoma kierunkami kamery."""
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    _materialy.clear()
    m = BP.zbuduj_postac(d, k["tmp"])
    for o in list(m["akc"]):
        if o.name.startswith(k["akcesorium"]):
            m["render"].remove(o)
            bpy.data.objects.remove(o)
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=k["glb"])
    nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
    w = nowe[0]
    for o in bpy.data.objects:
        if o not in przed and o is not w:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    mw = w.matrix_world.copy()
    w.parent = None
    M = (C3 @ Matrix(k["R0"]) @ C3T).to_4x4()
    # ugięcie łuku przy naciągu: skala siatki w układzie broni wokół środka jej skrzynki (jak MeshPart.Size w grze)
    sk = k.get("skala") or (1.0, 1.0, 1.0)
    c = C3 @ Vector(k.get("srodek_skali") or (0.0, 0.0, 0.0))
    S = (C3 @ Matrix.Diagonal(Vector(sk)) @ C3T).to_4x4()
    E = Matrix.Translation(c) @ S @ Matrix.Translation(-c)
    w.matrix_world = Matrix.Translation(C3 @ Vector(k["t0"])) @ M @ E @ mw
    BP.przypnij(w, m["arm"], k["kosc"])
    w.matrix_parent_inverse = Matrix.Identity(4)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    bpy.context.view_layer.update()
    dodatki = [bryla(b) for b in k.get("dodatki", [])]
    bpy.context.view_layer.update()
    model = m["render"] + [w]
    sk = BP.skrzynka(model)
    roz = max(BP.wymiary(sk))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    kadr = [C3 @ Vector(p) for p in k["kadr"]] if k.get("kadr") else None   # zbliżenie: punkty kadru (dane)
    for kier, wyj in zip(k["kierunki"], k["wyjscia"]):
        BP.kamera(sc, kier, kadr or BP.punkty(model + dodatki), False, margines=1.08, ogniskowa=BP.OGNISKOWA)
        BP.renderuj(sc, wyj, k.get("rozmiar", 640))
        log("KOT", wyj)


def film(k):
    """Klatki filmu: scena budowana raz (kot, łuk z GLB), dla każdej klatki klipu poza, ugięcie łuku i bryły cięciwy
    oraz strzały; kamera stała dla każdego kierunku (kadr z punktów k["kadr"] w układzie danych)."""
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    _materialy.clear()
    m = BP.zbuduj_postac(d, k["tmp"])
    for o in list(m["akc"]):
        if o.name.startswith(k["akcesorium"]):
            m["render"].remove(o)
            bpy.data.objects.remove(o)
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=k["glb"])
    nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
    w = nowe[0]
    for o in bpy.data.objects:
        if o not in przed and o is not w:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    mw = w.matrix_world.copy()
    w.parent = None
    M = (C3 @ Matrix(k["R0"]) @ C3T).to_4x4()
    c = C3 @ Vector(k.get("srodek_skali") or (0.0, 0.0, 0.0))
    t0 = Matrix.Translation(C3 @ Vector(k["t0"]))
    w.matrix_world = t0 @ M @ mw
    BP.przypnij(w, m["arm"], k["kosc"])
    w.matrix_parent_inverse = Matrix.Identity(4)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, k.get("probki", 24))
    akcje = m["akcje"]
    sk = BP.skrzynka(m["render"] + [w])
    roz = max(BP.wymiary(sk))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    kadr = [C3 @ Vector(p) for p in k["kadr"]]
    kadry = [([C3 @ Vector(p) for p in kd] if kd else kadr) for kd in (k.get("kadry") or [None] * len(k["kierunki"]))]
    kamery = []
    for kier, kd in zip(k["kierunki"], kadry):     # położenie i obrót (matrix_world liczy się dopiero po update)
        cam = BP.kamera(sc, kier, kd, False, margines=1.05, ogniskowa=BP.OGNISKOWA)
        kamery.append((cam.location.copy(), cam.rotation_euler.copy()))
    dodane = []
    for kl in k["klatki"]:
        for o in dodane:
            bpy.data.objects.remove(o)
        BP.ustaw_akcje(m["arm"], akcje[kl["klip"]])
        f = float(kl["klatka"])
        sc.frame_set(int(f), subframe=f - int(f))
        S = (C3 @ Matrix.Diagonal(Vector(kl.get("skala") or (1.0, 1.0, 1.0))) @ C3T).to_4x4()
        # rodzic = szkielet bez odwrotności: macierz w układzie spoczynku kości (jak przy przypięciu)
        w.matrix_basis = t0 @ M @ Matrix.Translation(c) @ S @ Matrix.Translation(-c) @ mw
        bpy.context.view_layer.update()
        dodane = [bryla(b) for b in kl.get("dodatki", [])]
        bpy.context.view_layer.update()
        cam = sc.camera
        for (loc, rot), wyj in zip(kamery, kl["wyjscia"]):
            cam.location, cam.rotation_euler = loc, rot
            bpy.context.view_layer.update()
            BP.renderuj(sc, wyj, k.get("rozmiar", 540))
        log("KLATKA", kl["klatka"])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    with open(argv[argv.index("--opis") + 1], encoding="utf-8") as f:
        opis = json.load(f)
    for k in opis.get("koty", []):
        kot(k)
    for k in opis.get("filmy", []):
        film(k)


if __name__ == "__main__":
    main()
