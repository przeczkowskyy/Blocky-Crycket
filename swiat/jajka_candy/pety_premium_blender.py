# -*- coding: utf-8 -*-
"""Blender (bez okna) dla petów premium (Starcandy Egg) — PROPOZYCJA (Paweł 24.12.2026). Woła go plansza_premium.py:

    blender -b --factory-startup --python pety_premium_blender.py -- siatki <wstepne.npz> <uproszczone.npz>
    blender -b --factory-startup --python pety_premium_blender.py -- model <opis.json>

siatki: gęste siatki z pól odległości → budżet trójkątów (Decimate) i wspólne UV z odstępem między wyspami.
model:  jedna siatka na kość, kości i klipy z biblioteki petów (swiat/postacie/biblioteka/blender_postac.py — te same
        osie, przypięcie i ustawienia eksportu co u petów krain), eksport FBX / FBX na klip / GLB / .blend, rendery.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [TU, os.path.join(REPO, "swiat", "postacie", "biblioteka")]

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

ARG = sys.argv[sys.argv.index("--") + 1:]


def czysto():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------------------------ 1. upraszczanie i UV
def siatki(we, wy, polowa=""):
    """polowa = „polowa”: wyspy układane pod dolną połowę tekstury (jajko: górna połowa to skorupa)."""
    czysto()
    d = np.load(we)
    n = int(d["ile"])
    obs = []
    for i in range(n):
        V, F = d["V%d" % i], d["F%d" % i]
        tri, _uv, gotowa = d["o%d" % i]
        me = bpy.data.meshes.new("b%d" % i)
        me.from_pydata([(float(x), float(-z), float(y)) for x, y, z in V], [], F.tolist())
        ob = bpy.data.objects.new("b%d" % i, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        if not gotowa:
            for p in me.polygons:
                p.use_smooth = True
            m = ob.modifiers.new("s", "SMOOTH")             # schodki siatki wstępnej znikają przed upraszczaniem
            m.factor, m.iterations = 0.5, 3
            bpy.ops.object.modifier_apply(modifier="s")
            if len(F) > tri:
                m = ob.modifiers.new("d", "DECIMATE")
                m.ratio, m.use_collapse_triangulate = float(tri) / len(F), True
                bpy.ops.object.modifier_apply(modifier="d")
        ob.data.uv_layers.new(name="UV")
        if "U%d" % i in d.files:                              # włosy i pióra: gotowe, rozwinięte paski
            ob.data.uv_layers[0].data.foreach_set("uv", d["U%d" % i].reshape(-1).astype(np.float32))
        else:
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            if not gotowa:
                bpy.ops.mesh.quads_convert_to_tris()
            bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0.0, area_weight=0.2, correct_aspect=False,
                                     scale_to_bounds=False)
            bpy.ops.object.mode_set(mode="OBJECT")
        # ta sama gęstość tekstury wszędzie, razy waga bryły (oczy i twarz gęściej)
        me = ob.data
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        li = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", li)
        T = li.reshape(-1, 3)
        a3 = np.linalg.norm(np.cross(co[T[:, 1]] - co[T[:, 0]], co[T[:, 2]] - co[T[:, 0]]), axis=1).sum()
        q = uv.reshape(-1, 3, 2)
        a2 = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])).sum()
        uv = (uv * float(_uv) * math.sqrt(a3 / max(a2, 1e-9)) * 0.1).astype(np.float32)
        if polowa:
            uv[:, 0] *= 0.5
        me.uv_layers[0].data.foreach_set("uv", uv.ravel())
        ob.select_set(False)
        obs.append(ob)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=not polowa, scale=True, margin_method="FRACTION", margin=0.0035, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    dane = {}
    for i, o in enumerate(obs):
        me = o.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        li = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", li)
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        dane["V%d" % i] = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)
        dane["F%d" % i], dane["U%d" % i] = li.reshape(-1, 3), uv.reshape(-1, 3, 2)
    np.savez(wy, **dane)
    print("PREMIUM | uproszczone:", sum(len(dane["F%d" % i]) for i in range(n)), flush=True)


# ------------------------------------------------------------------------------------ 2. model
def material(png, nazwa, obrys=False):
    import blender_postac as BP
    m = BP.nowy_material(nazwa)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(png, check_existing=True)
    m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Specular IOR Level"].default_value = 0.35
    m.use_backface_culling = True                    # jak w Roblox: tył ściany niewidoczny
    return m


def siatka_kosci(kosc, czesci, mat):
    V, N, F, U, n = [], [], [], [], 0
    for v, nn, f, u in czesci:
        V.append(v)
        N.append(nn)
        F.append(f + n)
        U.append(u)
        n += len(v)
    V, N, F, U = (np.concatenate(x) for x in (V, N, F, U))
    me = bpy.data.meshes.new(kosc + "_Geo")
    me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).tolist(), [], F.tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.reshape(-1).astype(np.float32))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    me.normals_split_custom_set_from_vertices(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).tolist())
    ob = bpy.data.objects.new(kosc + "_Geo", me)
    bpy.context.scene.collection.objects.link(ob)
    ob["roblox_czesc"] = kosc
    return ob


def scena_swiatla(sc, tlo="EEF1FA", ziemia="C9D6EC"):
    """Światło jak na planszach petów Gór i Lodowca (pety_lodowca_blender.py)."""
    import blender_postac as BP
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 24
    sc.view_settings.view_transform = "Standard"
    sw = bpy.data.worlds.new("Niebo")
    sc.world = sw
    if sw.node_tree is None:
        sw.use_nodes = True
    t = sw.node_tree.nodes["Background"]
    t.inputs["Color"].default_value = (*BP.lin(tlo), 1)
    t.inputs["Strength"].default_value = 0.8
    for nazwa, en, kat, kolor, rot in (("Slonce", 2.6, 10, (1, 1, 1), (40, 16, 26)), ("Wyp", 1.3, 40, (0.95, 0.97, 1.0), (64, 0, -34))):
        o = bpy.data.objects.new(nazwa, bpy.data.lights.new(nazwa, "SUN"))
        sc.collection.objects.link(o)
        o.data.energy, o.data.angle, o.data.color = en, math.radians(kat), kolor
        o.rotation_euler = Euler([math.radians(a) for a in rot])
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=200.0, depth=0.1, location=(0, 0, -0.052))
    zi = bpy.context.active_object
    zi.name = "_Ziemia"
    zi.data.materials.append(BP.material_prosty("Ziemia", ziemia, 0.9))
    kam = bpy.data.objects.new("Kam", bpy.data.cameras.new("Kam"))
    sc.collection.objects.link(kam)
    sc.camera = kam
    return zi, kam


def widok(sc, kam, w):
    """w: az (0 = przód, dodatni = widać lewy bok peta), wzn, cel [x, y, z], odl, ogn, rozm [W, H], plik."""
    a, e = math.radians(w.get("az", 0)), math.radians(w.get("wzn", 14))
    c = w.get("cel", [0, 1.4, 0])
    cel = Vector((c[0], -c[2], c[1]))
    poz = cel + w.get("odl", 8.0) * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    kam.location, kam.data.lens = poz, w.get("ogn", 50)
    kam.rotation_euler = (cel - poz).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w["rozm"]
    sc.render.film_transparent = bool(w.get("przez"))
    png = w["plik"].endswith(".png")
    sc.render.image_settings.file_format = "PNG" if png else "JPEG"
    sc.render.image_settings.color_mode = "RGBA" if png and w.get("przez") else "RGB"
    sc.render.image_settings.quality = 92
    sc.render.filepath = w["plik"]
    bpy.ops.render.render(write_still=True)


def model(plik):
    import blender_postac as BP
    with open(plik, encoding="utf-8") as f:
        o = json.load(f)
    d = o["d"]
    sc = BP.nowa_scena(30)
    czysto()
    s = np.load(o["siatki"])
    mat = material(o["png"], d["id"])
    arm = BP.szkielet(d)
    grupy = {}
    for i in range(int(s["ile"])):
        grupy.setdefault(str(s["k%d" % i]), []).append((s["V%d" % i], s["N%d" % i], s["F%d" % i], s["U%d" % i]))
    cialo = []
    for k in d["kosci"]:
        if k["n"] in grupy:
            ob = siatka_kosci(k["n"], grupy[k["n"]], mat)
            BP.przypnij(ob, arm, k["n"])
            cialo.append(ob)
    att = BP.znaczniki_att(d, arm)
    akcje = BP.klipy(arm, d["klipy"])
    m = {"arm": arm, "akcje": akcje, "eksport": [arm] + cialo + att}
    if o.get("eksport"):
        wyj = o["eksport"]
        os.makedirs(wyj, exist_ok=True)
        ocz = BP.eksportuj(d, m, wyj, {"fbx": True, "glb": True})
        BP.zapisz_blend(d, wyj)
        with open(o["oczekiwane"], "w", encoding="utf-8") as f:
            json.dump({"pliki": ocz}, f)
    if o.get("widoki"):
        zi, kam = scena_swiatla(sc, **o.get("scena", {}))
        if o.get("obrys"):
            BP.dodaj_obrys([c for c in cialo], o["obrys"])
        akt = None
        for w in o["widoki"]:
            if w.get("klip") != akt:
                akt = w.get("klip")
                BP.ustaw_akcje(arm, akcje[akt] if akt else None)
                if not akt:
                    BP.zeruj_poze(arm)
            sc.frame_set(int(w.get("klatka", 0)))
            zi.hide_render = bool(w.get("przez"))
            widok(sc, kam, w)
    print("PREMIUM | model gotowy", d["id"], flush=True)


def kontrola(plik):
    import blender_postac as BP
    if BP.kontrola(plik):
        raise SystemExit(4)


if ARG[0] in ("siatki", "model", "kontrola"):
    {"siatki": siatki, "model": model, "kontrola": kontrola}[ARG[0]](*ARG[1:])
