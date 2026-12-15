# -*- coding: utf-8 -*-
"""Pety z gry jako modele 3D w Blenderze — do filmów wyklucia jajek Candy (scena.py).

Źródło brył: swiat/postacie/przebudowa_dane/<id>.json (te same dane, z których powstały modele petów w grze): część =
kula / walec / blok / klin, środek p, obrót r (stopnie, kolejność Robloxa YXZ), rozmiar s, kolor c, materiał m, kość.
Bryły jednej kości łączą się w jedną siatkę (kolor w atrybucie wierzchołków), kości dostają prosty ruch (głowa, skrzydła,
ręce, ogon). Cały pet ma wspólną „odsłonę”: 0 = jednolita świecąca sylwetka, 1 = normalny wygląd.
"""
import json
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
DANE = os.path.join(REPO, "swiat", "postacie", "przebudowa_dane")

GLOWY = ("Glowa", "Kolba")
DZIECI_GLOWY = ("UchoP", "UchoL", "Poroze", "Kwiat", "CzulekP", "CzulekL", "Pioropusz", "Dziob", "PiorkoP", "PiorkoL", "Szpic")
SKRZYDLA = ("Skrzydlo",)
RECE = ("Reka", "Raczka")
OGONY = ("Ogon", "Ogonek", "Ogon2", "OgonKoniec", "OgonLisc", "Odwlok", "Smuga", "Smuga2")
LATA = ("Swietlik", "Iskra", "Plomyk")


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def b3(p):
    """Układ petów (Y w górę, przód +Z) → Blender (Z w górę, przód −Y)."""
    return Vector((p[0], -p[2], p[1]))


C3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def obrot(r):
    rx, ry, rz = (math.radians(a) for a in r)
    m = Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X") @ Matrix.Rotation(rz, 3, "Z")
    return C3 @ m @ C3.transposed()


def material(nazwa, kolor_sylwetki, gniazda, kontur=False):
    m = bpy.data.materials.new(nazwa)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    wy = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    if kontur:
        b.inputs["Base Color"].default_value = lin("0E1422") + (1,)
        b.inputs["Roughness"].default_value = 1.0
        m.use_backface_culling = True
    else:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "Kol"
        nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
        mn = nt.nodes.new("ShaderNodeMath")
        mn.operation = "MULTIPLY"
        mn.inputs[1].default_value = 1.0
        nt.links.new(at.outputs["Alpha"], mn.inputs[0])
        nt.links.new(mn.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Roughness"].default_value = 0.5
        try:
            b.inputs["Specular IOR Level"].default_value = 0.25
        except Exception:
            pass
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin(kolor_sylwetki) + (1,)
    em.inputs["Strength"].default_value = 1.0 if not kontur else 1.5
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.0
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], wy.inputs["Surface"])
    gniazda.append(mx.inputs[0])
    return m


def bryla(bm, kol, cz, skala, sr):
    """Dokłada jedną część do siatki (już w układzie Blendera, przeskalowaną i przesuniętą)."""
    s = [max(0.02, x) for x in cz["s"]]
    wym = Vector((s[0], s[2], s[1]))
    t = bmesh.new()
    if cz["k"] == "kula":
        bmesh.ops.create_uvsphere(t, u_segments=24, v_segments=14, radius=0.5)
    elif cz["k"] == "walec":
        bmesh.ops.create_cone(t, cap_ends=True, segments=28, radius1=0.5, radius2=0.5, depth=1.0)
    else:
        bmesh.ops.create_cube(t, size=1.0)
        if cz["k"] == "klin":
            gora = [v for v in t.verts if v.co.z > 0 and v.co.y < 0]
            for v in gora:
                v.co.z = -0.5
            bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-4)
    for v in t.verts:
        v.co = Vector((v.co.x * wym.x, v.co.y * wym.y, v.co.z * wym.z))
    faza = min(0.16, min(wym) * 0.28)
    if cz["k"] == "blok" and min(wym) > 0.12:
        bmesh.ops.bevel(t, geom=t.edges[:], offset=faza, segments=3, profile=0.5, affect="EDGES")
    elif cz["k"] == "walec" and min(wym) > 0.12:
        kr = [e for e in t.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)]
        bmesh.ops.bevel(t, geom=kr, offset=faza * 0.8, segments=2, profile=0.5, affect="EDGES")
    R, p = obrot(cz["r"]), b3(cz["p"])
    barwa = lin(cz["c"]) + ({"swiecacy": 1.0, "poswiata": 0.35}.get(cz["m"], 0.0),)
    mapa = {}
    for v in t.verts:
        mapa[v] = bm.verts.new(((R @ v.co) + p - sr) * skala)
    for f in t.faces:
        try:
            n = bm.faces.new([mapa[v] for v in f.verts])
        except ValueError:
            continue
        n.smooth = cz["k"] in ("kula", "walec") or len(f.verts) != 4 or f.calc_area() < 0.6 * faza * max(wym)
        for lo in n.loops:
            lo[kol] = barwa
    t.free()


def skrzynka(czesci):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for c in czesci:
        R, p = obrot(c["r"]), b3(c["p"])
        w = Vector((c["s"][0], c["s"][2], c["s"][1])) / 2
        for i in range(3):
            if c["k"] == "kula":
                r = math.sqrt(sum((R[i][j] * w[j]) ** 2 for j in range(3)))
            else:
                r = sum(abs(R[i][j]) * w[j] for j in range(3))
            lo[i], hi[i] = min(lo[i], p[i] - r), max(hi[i], p[i] + r)
    return lo, hi


def zbuduj(nazwa, pet, kolor_sylwetki, wysokosc=1.8, szerokosc=1.95):
    """Zwraca (korzeń — środek peta, kości {nazwa: obiekt}, gniazda odsłony)."""
    with open(os.path.join(DANE, pet + ".json"), encoding="utf-8") as f:
        czesci = json.load(f)["czesci"]
    lo, hi = skrzynka(czesci)
    skala = min(wysokosc / (hi.z - lo.z), szerokosc / (hi.x - lo.x))
    sr = (lo + hi) / 2
    gniazda = []
    mat = material(nazwa + "Mat", kolor_sylwetki, gniazda)
    kont = material(nazwa + "Kontur", kolor_sylwetki, gniazda, True)
    korzen = bpy.data.objects.new(nazwa, None)
    bpy.context.scene.collection.objects.link(korzen)
    grupy = {}
    for c in czesci:
        grupy.setdefault(c["kosc"], []).append(c)
    glowa = next((g for g in GLOWY if g in grupy), None)
    kosci, staw = {}, {}
    for k, cz in grupy.items():
        a, b = skrzynka(cz)
        m = (a + b) / 2
        if k == glowa:
            st = Vector((m.x, m.y, a.z + 0.12 * (b.z - a.z)))
        elif k.startswith(SKRZYDLA + RECE):
            st = Vector((a.x if abs(a.x - sr.x) < abs(b.x - sr.x) else b.x, m.y, a.z + 0.75 * (b.z - a.z)))
        elif k in OGONY:
            st = Vector((m.x, a.y if abs(a.y - sr.y) < abs(b.y - sr.y) else b.y, a.z + 0.3 * (b.z - a.z)))
        else:
            st = m
        staw[k] = (st - sr) * skala
        ob = bpy.data.objects.new(nazwa + k, None)
        bpy.context.scene.collection.objects.link(ob)
        kosci[k] = ob
        for nr, (lista, grub) in enumerate((
                ([c for c in cz if min(c["s"]) >= 0.5 and max(c["s"]) >= 0.9], True),
                ([c for c in cz if not (min(c["s"]) >= 0.5 and max(c["s"]) >= 0.9)], False))):
            if not lista:
                continue
            me = bpy.data.meshes.new(nazwa + k + str(nr))
            bm = bmesh.new()
            kol = bm.loops.layers.float_color.new("Kol")
            for c in lista:
                bryla(bm, kol, c, skala, sr + (st - sr))
            bm.normal_update()
            bm.to_mesh(me)
            bm.free()
            s = bpy.data.objects.new(nazwa + k + str(nr), me)
            bpy.context.scene.collection.objects.link(s)
            s.data.materials.append(mat)
            s.parent = ob
            if grub:
                s.data.materials.append(kont)
                mo = s.modifiers.new("Obrys", "SOLIDIFY")
                mo.thickness, mo.offset = 0.02, 1.0
                mo.use_flip_normals, mo.use_rim, mo.material_offset = True, False, 1
    for k, ob in kosci.items():
        if glowa and k in DZIECI_GLOWY:
            ob.parent = kosci[glowa]
            ob.location = staw[k] - staw[glowa]
        else:
            ob.parent = korzen
            ob.location = staw[k]
        ob["loc0"] = list(ob.location)
    return korzen, kosci, gniazda, glowa


def poza(kosci, glowa, f, t, w_locie):
    """Ruch kości w klatce f: kiwanie głową, machanie skrzydłami i rękami, merdanie ogonem (mocniej w powietrzu)."""
    for k, ob in kosci.items():
        zn = -1 if k.endswith("P") else 1
        e = None
        if k == glowa:
            e = Euler((math.radians(5) * math.sin(t * 0.32), math.radians(4) * math.sin(t * 0.21 + 1), math.radians(6) * math.sin(t * 0.16)))
        elif k.startswith(SKRZYDLA):
            e = Euler((0, math.radians((34 if w_locie else 9) * math.sin(t * (1.5 if w_locie else 0.5))) * -zn, 0))
        elif k.startswith(RECE):
            e = Euler((0, math.radians((18 * math.sin(t * 0.7) - 14) if w_locie else 6 * math.sin(t * 0.4)) * zn, 0))
        elif k in OGONY:
            e = Euler((0, 0, math.radians((16 if w_locie else 11) * math.sin(t * 0.55))))
        elif k.startswith(("Ucho", "Czulek")):
            e = Euler((0, math.radians(7 * math.sin(t * 0.45 + zn)), 0))
        elif k.startswith(LATA):
            l0 = Vector(ob["loc0"])
            n = sum(map(ord, k))
            ob.location = l0 + Vector((0.07 * math.sin(t * 0.22 + n), 0.05 * math.cos(t * 0.26 + n), 0.07 * math.sin(t * 0.31 + 2 * n)))
            ob.keyframe_insert("location", frame=f)
        if e is not None:
            ob.rotation_euler = e
            ob.keyframe_insert("rotation_euler", frame=f)
