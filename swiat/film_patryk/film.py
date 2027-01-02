# -*- coding: utf-8 -*-
"""Krótki film „Patryk i ziemniak” (TikTok, pion, 30 kl./s) — Blender EEVEE, wszystko z kodu, bez generatorów.

    blender -b --factory-startup --python swiat/film_patryk/film.py -- <repo> <folder klatek> [--kl 0:570:1] [--rozm 1080x1920] [--probki 16]

Plac i portal: swiat/miasteczko_bazar (to samo miasteczko co w grze); koty i miecz: modele z gry (GLB).
Patryk (królik), ziemniak, kapustka i slime'y to nasze własne bryły. Napisy i dźwięk dokłada montaz.py.
Układ sceny: kamera patrzy w +Y (na portal), postacie w spoczynku patrzą w −Y (do kamery), 1 jednostka = 1 stud.
"""
import importlib.util
import math
import os
import random
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, noise

A = sys.argv[sys.argv.index("--") + 1:]
REPO, OUT = A[0], A[1]


def arg(k, d):
    return A[A.index(k) + 1] if k in A else d


FPS = 30
O = Vector((1000.0, 702.0, 0.3))
sys.argv = [sys.argv[0]]
_s = importlib.util.spec_from_file_location("klocki", REPO + "/tools/blender/klocki.py")
klocki = importlib.util.module_from_spec(_s)
_s.loader.exec_module(klocki)
klocki.z_json(REPO + "/swiat/miasteczko_bazar/czesci.json")
sc = bpy.context.scene


# ------------------------------------------------------------------ krzywe
def od(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def gl(t, a, b):
    u = od(t, a, b)
    return u * u * (3 - 2 * u)


def back(t, a, b, s=1.9):
    u = od(t, a, b) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def lin(a, b, u):
    return a + (b - a) * u


# ------------------------------------------------------------------ materiały i bryły
def hexl(h):
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)


_M = {}


def mat(kolor, szor=0.6, swieci=0.0):
    k = (kolor, szor, swieci)
    if k not in _M:
        m = bpy.data.materials.new("F_" + kolor)
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = hexl(kolor)
        p.inputs["Roughness"].default_value = szor
        if swieci:
            p.inputs["Emission Color"].default_value = hexl(kolor)
            p.inputs["Emission Strength"].default_value = swieci
        _M[k] = m
    return _M[k]


def pusty(nazwa, rodzic=None, poz=(0, 0, 0)):
    e = bpy.data.objects.new(nazwa, None)
    sc.collection.objects.link(e)
    e.parent = rodzic
    e.location = poz
    return e


def _ob(nazwa, me, rodzic, poz, rot=(0, 0, 0)):
    o = bpy.data.objects.new(nazwa, me)
    sc.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = rodzic, poz, rot
    for p in me.polygons:
        p.use_smooth = True
    return o


def klocek(nazwa, wym, kolor, rodzic, poz, faza=0.12, rot=(0, 0, 0), **kw):
    x, y, z = (w / 2 for w in wym)
    me = bpy.data.meshes.new(nazwa)
    me.from_pydata([(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat(kolor, **kw))
    o = _ob(nazwa, me, rodzic, poz, rot)
    if faza:
        b = o.modifiers.new("f", "BEVEL")
        b.width, b.segments, b.limit_method = min(faza, min(wym) * 0.49), 4, "NONE"
    return o


def kula(nazwa, r, kolor, rodzic, poz, sk=(1, 1, 1), szum=0.0, podz=4, rot=(0, 0, 0), **kw):
    bm = bmesh.new()                                   # bez bpy.ops: przy 10 tys. obiektów każde wywołanie trwa pół sekundy
    bmesh.ops.create_icosphere(bm, subdivisions=podz, radius=1)
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    for v in me.vertices:
        d = 1 + (szum * noise.noise(v.co * 1.3 + Vector((r, 3, 1))) if szum else 0)
        v.co = Vector((v.co.x * sk[0], v.co.y * sk[1], v.co.z * sk[2])) * r * d
    me.materials.append(mat(kolor, **kw))
    return _ob(nazwa, me, rodzic, poz, rot)


def ukryj(o, ile):
    for x in [o] + list(o.children_recursive):
        x.hide_render = ile


# ------------------------------------------------------------------ plan: bruk jak w grze, światło
def bruk():
    m = bpy.data.materials.new("BrukFilm")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = 0.85
    g = n.new("ShaderNodeNewGeometry")
    b = n.new("ShaderNodeTexBrick")
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value = hexl("A3CDF5"), hexl("8EBEEE")
    b.inputs["Mortar"].default_value = hexl("6A9FD8")
    b.inputs["Scale"].default_value = 1.0
    b.inputs["Mortar Size"].default_value = 0.05
    b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = 3.0, 1.7
    l.new(g.outputs["Position"], b.inputs["Vector"])
    l.new(b.outputs["Color"], p.inputs["Base Color"])
    return m


_br = bruk()
_precz = []
for o in list(bpy.data.objects):
    if o.type != "MESH":
        continue
    if o.name.startswith("Bruk") and o.get("rbx_kolor") == "FFFFFF":
        o.material_slots[0].material = _br
    elif o.matrix_world.translation.y < O.y - 32 and max(o.scale) < 60:      # za plecami kamery
        _precz.append(o)
bpy.data.batch_remove(_precz)


def scal_plan():
    """Całe miasteczko → jedna siatka na materiał. 10 tys. obiektów kosztowało ponad sekundę na klatkę samego przeliczania."""
    grupy, baza = {}, {}
    obs = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in obs:
        grupy.setdefault(o.material_slots[0].material, []).append(o)
        me = o.data
        if me.name not in baza:
            v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
            l = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", l)
            st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st)
            sm = np.empty(len(me.polygons), bool); me.polygons.foreach_get("use_smooth", sm)
            baza[me.name] = (v.reshape(-1, 3), l, st, sm)
    for m, lista in grupy.items():
        V, L_, S, G, nv, nl = [], [], [], [], 0, 0
        for o in lista:
            v, l, st, sm = baza[o.data.name]
            M = np.array(o.matrix_world)
            V.append(v @ M[:3, :3].T + M[:3, 3]); L_.append(l + nv); S.append(st + nl); G.append(sm)
            nv += len(v); nl += len(l)
        V, L_, S, G = (np.concatenate(x) for x in (V, L_, S, G))
        me = bpy.data.meshes.new("plan")
        me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        me.loops.add(len(L_)); me.loops.foreach_set("vertex_index", L_)
        me.polygons.add(len(S)); me.polygons.foreach_set("loop_start", S); me.polygons.foreach_set("use_smooth", G)
        me.materials.append(m)
        me.update(calc_edges=True)
        sc.collection.objects.link(bpy.data.objects.new("plan", me))
    bpy.data.batch_remove(obs)


bpy.context.view_layer.update()
scal_plan()

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
_bg = w.node_tree.nodes.get("Background")
_bg.inputs[0].default_value, _bg.inputs[1].default_value = hexl("BFDDFF"), 0.95
_L = bpy.data.lights.new("slonce", "SUN")
_L.energy, _L.angle, _L.color = 3.1, 0.04, (1, 0.93, 0.80)
slonce = bpy.data.objects.new("slonce", _L)
sc.collection.objects.link(slonce)
slonce.rotation_euler = (math.radians(42), 0, math.radians(-16))


# ------------------------------------------------------------------ koty z gry
def kot(rasa, miecz=True):
    K = pusty("Kot_" + rasa)
    bpy.ops.import_scene.gltf(filepath=REPO + "/swiat/postacie/wynik/koty_ras_v3/%s.glb" % rasa)
    cz = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    K_ = {"korzen": K}
    K_["tulow"] = pusty("tulow", K, (0, 0, 0.8))
    K_["glowa"] = pusty("glowa", K_["tulow"], (0, 0, 1.06))
    for s, x in (("L", 1), ("P", -1)):
        K_["reka" + s] = pusty("reka", K_["tulow"], (0.86 * x, 0, 0.9))
        K_["noga" + s] = pusty("noga", K, (0.3 * x, 0, 0.8))
    poc = {"tulow": (0, 0, .8), "glowa": (0, 0, 1.86), "rekaL": (.86, 0, 1.7), "rekaP": (-.86, 0, 1.7), "nogaL": (.3, 0, .8), "nogaP": (-.3, 0, .8)}
    for o in cz:
        b = [o.matrix_world @ Vector(c) for c in o.bound_box]
        m = sum(b, Vector()) / 8
        n = o.name
        if n.startswith(("Lapka", "Przedramie", "Rekaw", "Pregi reki")):
            k = "rekaL" if m.x > 0 else "rekaP"
        elif n.startswith(("Lapa", "Lydka", "Nogawka")):
            k = "nogaL" if m.x > 0 else "nogaP"
        elif m.z > 1.95:
            k = "glowa"
        else:
            k = "tulow"
        mw = o.matrix_world.copy()
        o.parent = K_[k]
        o.matrix_parent_inverse = Matrix()
        o.matrix_local = Matrix.Translation(-Vector(poc[k])) @ mw
    if miecz:
        bpy.ops.import_scene.gltf(filepath=REPO + "/swiat/postacie/wynik/bronie_gladkie/rycerz_miecz.glb")
        M = bpy.context.selected_objects[0]
        M.rotation_mode = "XYZ"
        M.parent, M.location, M.rotation_euler = K_["rekaP"], (0, -0.1, -0.85), (math.radians(90), 0, 0)
        K_["miecz"] = M
    return K_


def ustaw(P, poz, obr=0.0, pochyl=0.0, przech=0.0, sk=1.0):
    K = P["korzen"]
    K.location = O + Vector(poz)
    K.rotation_euler = (math.radians(pochyl), math.radians(przech), math.radians(obr))
    K.scale = (sk, sk, sk) if not isinstance(sk, tuple) else sk


def rot(P, k, x=0, y=0, z=0):
    P[k].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


# ------------------------------------------------------------------ Patryk
def patryk():
    """Zając z mema w stylu naszych kotów: klocki, ale barwy i znaki prawdziwego Petryka (szarak: złotobrązowy grzbiet
    w cętki, rudawa pierś, kremowe plamy przy oczach, biały pyszczek, długie uszy z czarnymi końcówkami, jasne wąsy)."""
    P = {"korzen": pusty("Patryk")}
    R = P["korzen"]
    F, D, RU, J, CZ = "C8964F", "82592B", "DE9458", "FBEBCB", "2A1D14"
    P["tulow"] = T = pusty("t", R, (0, 0, 0.3))
    klocek("cialo", (1.3, 1.15, 1.75), F, T, (0, 0.1, 0.78), 0.4)
    klocek("piers", (1.02, 0.34, 1.05), RU, T, (0, -0.42, 1.0), 0.15)
    klocek("brzuch", (0.86, 0.3, 0.6), J, T, (0, -0.42, 0.34), 0.14)
    kula("ogon", 0.3, J, T, (0, 0.78, 0.15))
    klocek("ogon_c", (0.34, 0.3, 0.3), CZ, T, (0, 0.82, 0.38), 0.12)
    for x in (-1, 1):
        klocek("udo", (0.5, 0.95, 0.85), F, T, (0.6 * x, 0.05, 0.25), 0.22)
        for i, (yy, zz) in enumerate(((0.1, .45), (.3, .2), (-.15, .2))):
            klocek("cetka", (0.04, 0.16, 0.1), D, T, (0.85 * x, yy, zz), 0.015)
        klocek("stopa", (0.48, 1.25, 0.3), F, R, (0.48 * x, -0.5, 0.16), 0.14)
        klocek("palce", (0.44, 0.4, 0.26), J, R, (0.48 * x, -0.97, 0.15), 0.12)
        P["reka" + ("L" if x > 0 else "P")] = r = pusty("r", T, (0.55 * x, -0.3, 1.42))
        klocek("lapa", (0.32, 0.32, 1.05), F, r, (0, 0, -0.45), 0.14)
        klocek("dlon", (0.38, 0.4, 0.36), J, r, (0, 0, -1.0), 0.15)
    P["glowa"] = G = pusty("g", T, (0, -0.05, 1.62))
    klocek("glowa", (1.5, 1.35, 1.4), F, G, (0, 0, 0.62), 0.34)
    for i, (xx, zz, sz) in enumerate(((0, 1.22, .34), (-.24, 1.08, .2), (.24, 1.08, .2))):      # cętki na czole jak pręgi u kota
        klocek("cetka", (0.13, 0.05, sz), D, G, (xx, -0.665, zz - .06), 0.02)
    klocek("grzbiet_nosa", (0.42, 0.34, 0.5), D, G, (0, -0.62, 0.66), 0.12)
    klocek("pysk", (0.86, 0.44, 0.52), J, G, (0, -0.72, 0.28), 0.17)
    klocek("nos", (0.26, 0.12, 0.15), CZ, G, (0, -0.96, 0.47), 0.05)
    klocek("kreska", (0.05, 0.04, 0.16), CZ, G, (0, -0.945, 0.34), 0.01)
    klocek("zab", (0.24, 0.08, 0.17), "FFFFFF", G, (0, -0.86, 0.0), 0.03)
    P["powieki"] = []
    for x in (-1, 1):
        klocek("policzek", (0.14, 0.5, 0.5), J, G, (0.72 * x, -0.3, 0.3), 0.06)
        klocek("plama", (0.3, 0.1, 0.34), J, G, (0.36 * x, -0.655, 0.48), 0.05, (0, math.radians(14 * x), 0))
        kula("obwodka", 0.31, J, G, (0.5 * x, -0.6, 0.8), (1, 0.42, 1.12), podz=3)
        kula("tecz", 0.255, "B9671C", G, (0.5 * x, -0.66, 0.8), (1, 0.42, 1.12), szor=0.25, podz=3)
        kula("zren", 0.205, "120D0A", G, (0.5 * x, -0.7, 0.8), (1, 0.42, 1.12), szor=0.12, podz=3)
        klocek("blysk", (0.1, 0.04, 0.1), "FFFFFF", G, (0.44 * x + 0.05, -0.79, 0.89), 0.02, swieci=0.6)
        po = pusty("pow", G, (0.5 * x, -0.72, 1.1))
        klocek("powieka", (0.58, 0.2, 0.28), F, po, (0, 0, 0), 0.06)
        klocek("rzesa", (0.56, 0.06, 0.06), D, po, (0, -0.085, -0.12), 0.02)
        P["powieki"].append((po, x))
        for k in range(3):                                                    # wąsy jak u kota, tylko jasne
            klocek("was", (0.95, 0.03, 0.03), "FFFDF5", G, (0.78 * x, -0.84, 0.2 + 0.11 * k), 0, (0, math.radians((k - 1) * -13 * x), math.radians(10 * x)))
        u = pusty("ucho", G, (0.4 * x, 0.1, 1.2))
        klocek("ucho", (0.46, 0.24, 1.55), F, u, (0, 0, 0.72), 0.11)
        klocek("czubek", (0.44, 0.245, 0.55), CZ, u, (0, 0, 1.62), 0.11)
        klocek("ucho_w", (0.28, 0.08, 1.3), J, u, (0, -0.1, 0.78), 0.03)
        klocek("ucho_c", (0.17, 0.05, 0.7), "4A3422", u, (0.03 * x, -0.135, 0.62), 0.02)
        P["ucho" + ("L" if x > 0 else "P")] = u
    P["zar"] = [kula("zar", 0.2, "FF3020", G, (0.5 * x, -0.725, 0.8), (1, 0.42, 1.0), swieci=9) for x in (-1, 1)]
    return P


def miny(P, zmruz=0.0, zlosc=0.0, zar=False):
    """zmruz 0..1: powieki w dół; zlosc 0..1: skos brwi."""
    for po, x in P["powieki"]:
        po.location.z = lin(1.14, 0.9, zmruz)
        po.rotation_euler = (0, math.radians(24 * zlosc * x * -1), 0)
    for z in P["zar"]:
        z.hide_render = not zar


def myje(P, t, tempo=2.2):
    """Patryk myje pyszczek: obie łapy krążą po policzkach, głowa kiwa się w rytm."""
    f = t * tempo * 2 * math.pi
    for s, x in (("L", 1), ("P", -1)):
        rot(P, "reka" + s, -117 + 12 * math.sin(f), 0, -13 * x + 6 * math.cos(f) * x)
        rot(P, "ucho" + s, 8 + 5 * math.sin(f + 1), 9 * x + 3 * math.sin(f), 0)
    rot(P, "glowa", 9 + 5 * math.sin(f), 5 * math.sin(f / 2), 0)
    rot(P, "tulow", 2 * math.sin(f), 0, 0)
    miny(P, 0.45)


# ------------------------------------------------------------------ ziemniak
def ziemniak():
    P = {"korzen": pusty("Ziemniak")}
    P["tulow"] = T = pusty("t", P["korzen"], (0, 0, 1.3))
    kula("bulwa", 2.6, "EDB95E", T, (0, 0, 2.9), (0.92, 0.72, 1.22), 0.16, 5)
    R = random.Random(4)
    for i in range(16):
        a, h = R.uniform(-1.3, 1.3), R.uniform(-0.75, 0.9)
        if abs(a) < 0.62 and -0.35 < h < 0.65:
            continue
        r = math.sqrt(1 - h * h)
        kula("plamka", R.uniform(0.1, 0.2), "A87430", T, (2.42 * r * math.sin(a), -1.9 * r * math.cos(a), 2.9 + 3.15 * h), (1, 0.5, 0.8), podz=2)
    for x in (-1, 1):
        kula("bialko", 0.62, "FFFFFF", T, (0.72 * x, -1.62, 3.75), (1, 0.55, 1.1), szor=0.3)
        kula("zren", 0.27, "15100C", T, (0.66 * x, -1.95, 3.7), (1, 0.45, 1.1), szor=0.2)
        klocek("brew", (1.0, 0.25, 0.24), "7A4E1C", T, (0.75 * x, -1.95, 4.55), 0.08, (0, math.radians(-16 * x), 0))
        P["noga" + ("L" if x > 0 else "P")] = n = pusty("n", P["korzen"], (0.95 * x, 0, 1.5))
        klocek("noga", (0.55, 0.55, 1.5), "B98238", n, (0, 0, -0.6), 0.2)
        klocek("but", (1.05, 1.5, 0.55), "D94A3A", n, (0, -0.3, -1.22), 0.2)
        P["reka" + ("L" if x > 0 else "P")] = r = pusty("r", T, (2.3 * x, 0, 3.0))
        klocek("reka", (0.5, 0.5, 1.9), "B98238", r, (0, 0, -0.85), 0.2)
        kula("piesc", 0.55, "D9A651", r, (0, 0, -1.9))
    P["usta"] = kula("usta", 0.75, "5A1620", T, (0, -1.83, 2.35), (1, 0.35, 0.8), szor=0.5)
    klocek("jezyk", (0.7, 0.2, 0.3), "E86A6A", P["usta"], (0, -0.2, -0.28), 0.1)
    # korona z frytek
    for i in range(7):
        a = (i - 3) * 0.33
        klocek("fryta", (0.28, 0.28, 1.15), "FFD23F", T, (1.25 * math.sin(a), 0.1, 6.15 + 0.3 * math.cos(a * 2)), 0.05, (0, a * 0.8, 0))
    klocek("pudelko", (2.3, 0.9, 0.8), "E23B33", T, (0, 0.1, 5.85), 0.15)
    return P


def kapusta():
    k = pusty("Kapusta")
    kula("k", 0.5, "A6DB6A", k, (0, 0, 0.5))
    for i in range(7):
        a = i * 2 * math.pi / 7
        kula("lisc", 0.44, "6FBF45" if i % 2 else "82CC55", k, (0.3 * math.cos(a), 0.3 * math.sin(a), 0.42), (1, 0.28, 1.05), 0.3, 3, (math.radians(-22), 0, a - math.pi / 2))
    return k


def slime(kolor):
    s = pusty("slime")
    klocek("s", (1.3, 1.3, 1.1), kolor, s, (0, 0, 0.55), 0.3, szor=0.2)
    for x in (-1, 1):
        kula("o", 0.13, "111111", s, (0.27 * x, -0.64, 0.66), (1, 0.5, 1.3), podz=2)
    return s


RUDY, ELF, DEMON = kot("czlowiek"), kot("elf"), kot("demon")
PAT, ZIEM, KAP = patryk(), ziemniak(), kapusta()
SL = [slime("58C94F"), slime("B16BE8"), slime("FF8A3C")]
_P = random.Random(11)
DROB = []                                                                     # drobiny: slime'y, liście, pył
for i in range(54):
    DROB.append(klocek("d", (1, 1, 1), ("58C94F", "B16BE8", "FF8A3C")[i % 3], None, (0, 0, -50), 0.1))
LISC = [klocek("l", (0.34, 0.26, 0.05), ("6FBF45", "A6DB6A")[i % 2], None, (0, 0, -50), 0.02) for i in range(26)]
PYL = [kula("p", 1, "DDE9F8", None, (0, 0, -50), podz=2) for i in range(26)]
FRY = [klocek("f", (0.3, 0.3, _P.uniform(1.3, 2.3)), ("FFD23F", "FFC02B", "FFE070")[i % 3], None, (0, 0, -50), 0.05) for i in range(190)]
FRD = [(Vector((_P.gauss(0, 5.0), _P.gauss(0, 3.4) - 1, _P.uniform(10, 21))), _P.uniform(0, 6.28), _P.uniform(-9, 9), _P.uniform(-9, 9), _P.uniform(0, .5)) for _ in FRY]
BLYSK = klocek("ciecie", (16, 0.05, 0.32), "FFFFFF", None, (0, 0, -50), 0, swieci=14)


def gwiazda():
    me = bpy.data.meshes.new("gw")
    me.from_pydata([((.3 if i % 2 == 0 else .07) * math.sin(i * math.pi / 4), 0, (.3 if i % 2 == 0 else .07) * math.cos(i * math.pi / 4)) for i in range(8)], [], [tuple(range(8))])
    me.materials.append(mat("FFF6B8", swieci=6))
    return _ob("gw", me, None, (0, 0, -50))


GWIAZDY = [gwiazda() for _ in range(12)]

cam = bpy.data.objects.new("kamera", bpy.data.cameras.new("kamera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end, cam.data.sensor_width = 1500, 36


def kamera(poz, cel, ogn=30, wstrzas=0.0, t=0.0, przech=0.0):
    dr = Vector((noise.noise(Vector((t * 19, 0, 1))), noise.noise(Vector((t * 19, 5, 2))), noise.noise(Vector((t * 19, 9, 3))))) * wstrzas
    cam.location = O + Vector(poz) + dr
    q = (O + Vector(cel) + dr * 0.5 - cam.location).to_track_quat("-Z", "Y")
    cam.rotation_euler = (q.to_matrix() @ Matrix.Rotation(math.radians(przech), 3, "Z")).to_euler()
    cam.data.lens = ogn


def wybuch(zb, t, poz, sila=5.0, r=0.22, czas=0.7, ziarno=0, gora=5.0):
    u = t / czas
    for i, o in enumerate(zb):
        R = random.Random(ziarno * 991 + i)
        if not 0 <= u < 1:
            continue
        a, v = R.uniform(0, 6.28), R.uniform(0.35, 1) * sila
        o.hide_render = False
        o.location = O + Vector(poz) + Vector((math.cos(a) * v * t, math.sin(a) * v * t, max(0.06, R.uniform(.4, 1) * gora * t - 9 * t * t)))
        s = r * R.uniform(.6, 1.3) * (1 - u) ** 0.6
        o.scale = (s, s, s) if zb is not LISC else (.75, .75, .75)
        o.rotation_euler = (t * R.uniform(-9, 9), t * 7, t * R.uniform(-9, 9))


def bieg(P, t, tempo=3.2, faza=0.0, rece=None):
    f = (t * tempo + faza) * 2 * math.pi
    rot(P, "nogaL", 48 * math.sin(f)); rot(P, "nogaP", -48 * math.sin(f))
    if rece == "panika":
        rot(P, "rekaL", -165 + 16 * math.sin(f * 1.7), 0, 14); rot(P, "rekaP", -165 - 16 * math.sin(f * 1.7), 0, -14)
    else:
        rot(P, "rekaL", -45 * math.sin(f)); rot(P, "rekaP", 45 * math.sin(f))
    rot(P, "glowa", 4 * math.sin(2 * f), 0, 0)
    return abs(math.sin(f)) * 0.28


def stoi(P, t, faza=0.0):
    f = t * 5 + faza
    for k in ("nogaL", "nogaP"):
        rot(P, k)
    rot(P, "rekaL", 3 * math.sin(f)); rot(P, "rekaP", -3 * math.sin(f))
    rot(P, "glowa", 2 * math.sin(f), 0, 0); rot(P, "tulow")


def ciach(P, t, okres, faza):
    """Cięcie mieczem w pętli; zwraca 0..1 fazy cyklu (cios w 0.5)."""
    u = (t / okres + faza) % 1
    k = -170 * gl(u, 0, 0.34) + 130 * gl(u, 0.4, 0.52) + 40 * gl(u, 0.7, 1.0)
    rot(P, "rekaP", k, 0, 0); rot(P, "rekaL", -25 * math.sin(u * 6.28))
    rot(P, "tulow", -10 * gl(u, 0, .34) + 24 * gl(u, .4, .52) - 14 * gl(u, .7, 1), 0, 0)
    rot(P, "nogaL", 22 * math.sin(u * 6.28)); rot(P, "nogaP", -22 * math.sin(u * 6.28)); rot(P, "glowa", 0, 0, 0)
    return u


# granice ujęć w sekundach (czyta je też montaz.py)
C = [0.0, 2.7, 4.7, 7.5, 9.9, 12.2, 13.4, 15.3, 16.7, 20.0]
WSZ = [RUDY["korzen"], ELF["korzen"], DEMON["korzen"], PAT["korzen"], ZIEM["korzen"], KAP] + SL


def klatka(t):
    n = max(i for i, c in enumerate(C[:-1]) if t >= c - 1e-6)
    u = t - C[n]
    for o in WSZ:
        ukryj(o, True)
    for z in (DROB, LISC, PYL, FRY, GWIAZDY, [BLYSK]):
        for o in z:
            o.hide_render = True
    _L.energy = 3.1
    RUDY["miecz"].scale, RUDY["miecz"].rotation_euler = (1,) * 3, (math.radians(90), 0, 0)
    sc.view_settings.exposure = 0.0

    def pokaz(*P):
        for p in P:
            ukryj(p["korzen"] if isinstance(p, dict) else p, False)

    if n in (0,):                                                             # każdy walczy
        pokaz(RUDY, ELF, DEMON, *SL)
        for i, (P, x, y, fz) in enumerate(((RUDY, 0, 0, 0.1), (ELF, -2.9, 3.4, 0.45), (DEMON, 2.9, 2.9, 0.78))):
            q = ciach(P, t, 0.9, fz)
            ustaw(P, (x, y, 0.55 * math.sin(math.pi * od(q, .2, .52))), 18 if i != 1 else -14)
            s = SL[i]
            s.location = O + Vector((x - 0.35, y - 2.0, 0.35 * abs(math.sin(t * 9 + i))))
            zyje = q < 0.5 or q > 0.86
            sk = back(q, 0.86, 1.0) if q > .86 else 1.0
            s.scale = (sk, sk, sk * (1 + .12 * math.sin(t * 18)))
            s.rotation_euler = (0, 0, math.pi)
            if not zyje:
                ukryj(s, True)
                wybuch(DROB[i::3], (q - 0.5) * 0.9, (x - 0.35, y - 2.0, 0.5), 5.5, 0.34, 0.5, i)
        kamera((lin(-1.0, 0.9, gl(u, 0, 2.7)), -9.6 + u * 0.4, 3.0), (0, 1.2, 2.9), 29, 0.10, t)

    elif n == 1:                                                              # oprócz Patryka
        pokaz(PAT, ELF, DEMON)
        myje(PAT, t); ustaw(PAT, (0, 0, 0))
        for P, x0, kier, fz in ((ELF, -7, 1, 0), (DEMON, 9, -1, .4)):
            h = bieg(P, t, 3.4, fz)
            ustaw(P, (x0 + kier * 6.4 * u, 6.2 + fz * 5, h), 90 * kier)
        kamera((0, lin(-8.6, -6.6, gl(u, 0, 2)), 2.3), (0, 0, 2.0), 32)

    elif n == 2:                                                              # kapustka?
        pokaz(PAT, RUDY, KAP)
        ukryj(RUDY["miecz"], True)
        myje(PAT, t); ustaw(PAT, (1.05, 0, 0), 14)
        wjazd = back(u, 0.0, 0.45, 1.2)
        ustaw(RUDY, (lin(-6.5, -1.75, wjazd), -0.1, 0.12 * abs(math.sin(u * 7))), 52, 0, 5 * math.sin(u * 7))
        stoi(RUDY, u)
        rot(RUDY, "rekaL", -84 + 7 * math.sin(u * 13), 0, 8); rot(RUDY, "rekaP", -84 + 7 * math.sin(u * 13), 0, -8)
        rot(RUDY, "glowa", 0, 12 * math.sin(u * 3.5), -10)
        bpy.context.view_layer.update()
        KAP.location = (RUDY["korzen"].matrix_world @ Vector((0, -1.15, 1.22)))
        KAP.scale, KAP.rotation_euler = (1.15,) * 3, (0, 0.2 * math.sin(u * 13), 0.4)
        gz = gl(u, 1.35, 1.75)
        ustaw(PAT, (1.05, 0, 0.18 * math.sin(math.pi * od(u, 1.35, 1.75))), 14 + 62 * gz)      # odwraca się od kapustki
        kamera((0.05, -9.9, 2.9), (0.05, 0, 2.25), 31)                  # prawy brzeg wolny: ikony TikToka

    elif n == 3:                                                              # legendarny miecz?
        pokaz(PAT, RUDY, KAP)
        myje(PAT, t, 2.4); ustaw(PAT, (1.05, 0, 0), 76)
        ustaw(RUDY, (-1.75, -0.1, 0.35 * math.sin(math.pi * od(u, 0, .35))), 40)
        stoi(RUDY, u)
        rot(RUDY, "rekaP", -178 * back(u, 0, .35, 1.2), 0, 0)
        RUDY["rekaP"].rotation_euler.y = math.radians(-15 + 5 * math.sin(u * 14)); rot(RUDY, "rekaL", -35)
        RUDY["miecz"].rotation_euler = (math.radians(180), 0, 0)
        RUDY["miecz"].scale = (1.55,) * 3
        KAP.location, KAP.scale, KAP.rotation_euler = O + Vector((-0.2, -1.5, 0)), (1.15,) * 3, (0, 0, .4)
        for i, g in enumerate(GWIAZDY):
            f = (u * 1.3 + i / 12) % 1
            a = i * 2.4
            g.hide_render = False
            g.location = O + Vector((-2.95 + math.cos(a) * (0.35 + f * 1.1), -0.9, 4.6 + math.sin(a) * (0.5 + f * 1.3)))
            s = 1.6 * math.sin(math.pi * f)
            g.scale, g.rotation_euler = (s, s, s), (0, f * 1.5, 0)
        kamera((-0.3, lin(-11.4, -10.7, od(u, 0, 2.4)), 3.0), (-0.3, 0, 2.95), 29)

    elif n == 4:                                                              # ziemniak z portalu
        pokaz(PAT, ZIEM, ELF, DEMON, RUDY, KAP)
        KAP.location, KAP.scale = O + Vector((0.35, -2.6, 0)), (1.15,) * 3
        ladow = 0.75
        s = gl(u, 0.05, ladow)
        y = lin(13.0, 5.2, s)
        h = 4.2 * math.sin(math.pi * od(u, 0.05, ladow)) * (1 if u < ladow else 0) + lin(3.0, 0, s)
        gn = math.exp(-7 * max(0, u - ladow)) * math.cos(22 * max(0, u - ladow)) * 0.2 if u > ladow else -0.08
        ustaw(ZIEM, (-0.75, y, h), 0, 0, 7 * math.sin(max(0, u - 1) * 8.4), (1 + gn, 1 + gn, 1 - gn))
        m = max(0, u - 1.0)
        for s_, x in (("L", 1), ("P", -1)):
            rot(ZIEM, "reka" + s_, 0, -x * (30 + 85 * gl(u, .8, 1.05) + 14 * math.sin(m * 16.8 + x)), 0)
            rot(ZIEM, "noga" + s_, 14 * math.sin(m * 16.8) * x)
        ZIEM["usta"].scale = (1, 1, 0.55 + 0.6 * abs(math.sin(u * 11)))
        myje(PAT, t); ustaw(PAT, (1.75, -1.6, 0), 10)
        for P, x, yy, kier, fz in ((RUDY, -1.6, -1.2, -1, 0), (ELF, -3.0, 1.6, -1, .3), (DEMON, 3.0, 1.5, 1, .6)):
            r = max(0, u - 0.95 - fz * .25)
            hh = bieg(P, t, 4.2, fz, "panika") if r else 0
            if not r:
                stoi(P, u, fz)
            ustaw(P, (x + kier * 8.5 * r, yy - r * 1.5, hh), 180 if not r else 90 * kier)
        if u > ladow:
            wybuch(PYL, u - ladow, (0, 4.6, 0.2), 9, 0.75, 0.8, 3, 3)
        kamera((0.3, -11.5, 2.2), (0.1, 3, lin(4.2, 3.9, s)), 27, 0.9 * math.exp(-4 * (u - ladow)) if u > ladow else 0, t)

    elif n == 5:                                                              # rozdeptana kapustka
        pokaz(ZIEM, KAP)
        KAP.location = O + Vector((0, -2.6, 0))
        tr = 0.42
        zg = gl(u, tr - .03, tr + .04)
        KAP.scale = (1.15 * (1 + .75 * zg), 1.15 * (1 + .75 * zg), 1.15 * (1 - .9 * zg))
        ustaw(ZIEM, (-0.95, -2.3, 3.4 * (1 - gl(u, .1, tr) ** 2)))                # spada cały, nie sama noga
        rot(ZIEM, "nogaL", 0)
        ZIEM["nogaL"].location.z = 1.5 + 0.12 * zg
        if u > tr:
            wybuch(LISC, u - tr, (0, -2.9, 0.25), 4.5, 1, 1.1, 5, 6)
        kamera((0.5, -6.6, 1.1), (0.15, -2.4, 0.95), 34, 0.5 * math.exp(-6 * (u - tr)) if u > tr else 0, t)

    elif n == 6:                                                              # odwraca głowę
        pokaz(PAT)
        ZIEM["nogaL"].location.z = 1.5
        myje(PAT, C[6] + min(u, 0.25) if u < .25 else C[6] + .25)
        op = gl(u, 0.3, 0.6)
        for s_, x in (("L", 1), ("P", -1)):
            a = PAT["reka" + s_].rotation_euler
            rot(PAT, "reka" + s_, lin(math.degrees(a.x), -8, op), 0, lin(math.degrees(a.z), 0, op))
            rot(PAT, "ucho" + s_, lin(8, -16, gl(u, .5, .8)), 9 * x, 0)
        ob = gl(u, 0.7, 1.15)
        rot(PAT, "glowa", lin(9, -3, ob), 0, 0)
        miny(PAT, lin(.45, .95, ob), ob, u > 1.2)
        ustaw(PAT, (0, 0, 0), 72 * (1 - ob))
        sc.view_settings.exposure = -1.05 * gl(u, .9, 1.3)
        kamera((0, lin(-6.6, -4.3, gl(u, .25, 1.6)), 2.35), (0, 0, 2.3), 34, 0.07 * gl(u, 1.1, 1.3), t)

    elif n == 7:                                                              # jeden cios
        pokaz(PAT, ZIEM)
        sk = gl(u, 0.0, 0.16)
        ladn = gl(u, .2, .34)
        ZIEM["nogaL"].location.z = 1.5
        ustaw(ZIEM, (0, 5.2, 0), 0, 0, 2 * math.sin(u * 40) * gl(u, .55, .9))
        for s_, x in (("L", 1), ("P", -1)):
            rot(ZIEM, "reka" + s_, 0, -x * 30, 0); rot(ZIEM, "noga" + s_)
        ZIEM["usta"].scale = (.45, 1, .5)
        ustaw(PAT, (lin(-4.6, 2.1, ladn), lin(3.2, -2.2, ladn), 2.6 * math.sin(math.pi * od(u, 0, .34))), lin(200, 12, ladn), 0, 0)
        for s_ in "LP":
            rot(PAT, "reka" + s_, -95 if s_ == "P" else 20)
            rot(PAT, "ucho" + s_, -50 * (1 - gl(u, .3, .5)))
        rot(PAT, "glowa", 0, 0, 0); rot(PAT, "tulow", 0); miny(PAT, .9, 1, True)
        if .1 < u < .42:
            BLYSK.hide_render = False
            BLYSK.location = O + Vector((0, 2.6, 4.6))
            BLYSK.rotation_euler, BLYSK.scale = (0, math.radians(-32), 0), (gl(u, .1, .2), 1, 1 - od(u, .2, .42))
        sc.view_settings.exposure = -.55 * (1 - gl(u, .5, 1))
        kamera((0.2, -11.0, 2.4), (0.2, 3, 4.0), 27, .35 * math.exp(-7 * u), t)
        if u > 1.0:                                                           # rozpada się na frytki
            ukryj(ZIEM["korzen"], True)
            frytki(u - 1.0)
            wybuch(PYL, u - 1.0, (0, 5, 3.5), 12, 1.3, .6, 8, 7)

    else:                                                                     # deszcz frytek, Patryk znowu myje pyszczek
        pokaz(PAT, RUDY)
        ukryj(RUDY["miecz"], True)
        frytki(u + 0.4)
        myje(PAT, t); ustaw(PAT, (1.0, -1.6, 0), 12)
        we = gl(u, .5, 1.0)
        ustaw(RUDY, (lin(-5.5, -1.6, we), -1.0, 0.2 * abs(math.sin(u * 11)) * (1 - od(u, .95, 1.0))), lin(88, 30, gl(u, .95, 1.25)))
        bieg(RUDY, t, 2.5) if u < 1.0 else stoi(RUDY, u)
        rot(RUDY, "glowa", 0, 0, lin(0, 34, gl(u, 1.3, 1.5)) - 50 * gl(u, 2.0, 2.3))
        kamera((-.2, lin(-9.6, -8.7, od(u, 0, 3.3)), 2.7), (-.2, 0, 2.6), 29)


def frytki(t):
    for o, (v, a, wx, wz, d) in zip(FRY, FRD):
        o.hide_render = False
        p0 = Vector((v.x * .22, 5 + v.y * .2, 2.0 + 4.6 * (v.z - 10) / 11))
        z = p0.z + v.z * .75 * t - 13 * t * t
        tk = (v.z * .75 + math.sqrt((v.z * .75) ** 2 + 52 * p0.z)) / 26          # chwila upadku
        tt = min(t, tk)
        o.location = O + p0 + Vector((v.x * 1.15 * tt, max(v.y * 1.1 - 2.2, -8.3 / tk) * tt, 0))
        o.location.z = O.z + max(0.16, z) if t < tk else O.z + 0.16 + .12 * d
        o.rotation_euler = (a + wx * tt, wz * tt, a) if t < tk else (math.pi / 2, .15 * d, a + wz)
        o.scale = (1, 1, 1)


if __name__ == "__main__":
    a, b, k = (int(x) for x in arg("--kl", "0:600:1").split(":"))
    X, Y = (int(x) for x in arg("--rozm", "1080x1920").split("x"))
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = X, Y
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 20
    sc.render.use_persistent_data = True
    sc.eevee.taa_render_samples = int(arg("--probki", "16"))
    sc.view_settings.view_transform = "Standard"
    os.makedirs(OUT, exist_ok=True)
    wyb = [int(float(x) * FPS) for x in arg("--chwile", "").split(",") if x] or range(a, b, k)
    t0 = time.time()
    for f in wyb:
        p = "%s/k%04d.png" % (OUT, f)
        if os.path.exists(p):
            continue
        klatka(f / FPS)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
    print("GOTOWE", len(list(wyb)), "klatek", round(time.time() - t0, 1), "s", flush=True)
