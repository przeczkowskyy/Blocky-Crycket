# -*- coding: utf-8 -*-
"""Blender bez okna: klatki walki w kadrze z gry. Uruchamia go podglad_umiejetnosci.py (sam nic nie liczy).

    blender -b --factory-startup --python podglad_blender.py -- <zadanie.json>

zadanie = {"wyj": folder, "modele": {strona: model.json()}, "arena": kraina|null, "srodek": [x, y, z], "probki": n, "klatki": [klatka…]}
          i dla podglad_przedmiotow.py: "tlo": "RRGGBB" (puste tło zamiast ziemi i nieba), "slonce_od": [x, y, z]
klatka  = {"plik": "0.jpg", "rozm": [w, h], "granice": null|[x0, y0, x1, y1] w ułamkach kadru (y od góry),
           "kosci": {strona: {kość: 12 liczb CFrame ruchu od pozy zerowej}}, "bryly": [bryła…], "blyski": {strona: ["RRGGBB", przezroczystość]}, "kamera": [12 liczb CFrame, pionowy kąt]}
bryła   = [kształt, [sx, sy, sz], "RRGGBB", przezroczystość, neon 0/1, 12 liczb CFrame]
Modele i arena powstają RAZ na uruchomienie; klatka to tylko nowe macierze, więc trwa ok. 0,2 s.
"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
sys.path[:0] = [os.path.join(REPO, "swiat", "pustynia_potwory"), os.path.join(REPO, "swiat", "postacie", "biblioteka")]
import blender_gladkie as bg  # noqa: E402

bp = bg.bp
C3 = bp.C3
POL = Matrix(((-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, -1.0)))       # model stoi w danych tyłem do rigu gry (obrót 180°)
# niebo (góra, horyzont) i odległość mgły jak w swiat/areny_walki/podglad.py
NIEBO = {"las": ("85B8ED", "CFE3CC", 430.0), "bagno": ("8CA39E", "A3AD96", 290.0), "dzungla": ("80B8DB", "A8D1AD", 460.0), "pustynia": ("8CC2F2", "F5DEBA", 520.0),
         "gory": ("94C7FA", "DEEBFA", 520.0)}
# światło gry: kierunek słońca z Lighting (godzina 14:30), barwy dopasowane do nagrań z Play; materiał zmienia barwę części areny
SLONCE = (-0.558, 0.728, -0.399)
SWIATLO = {"slonce": (2.5, 2.45, 2.35), "otoczenie": (0.55, 0.62, 0.72), "mgla": 0.5}
MATERIALY = {"Sand": (0.9, 1.25, 1.85)}
# Neon w grze: kanał barwy (0–255) → kanał na ekranie, zmierzone na nagraniach z Play (Las, Pustynia, Góry, 23.12.2026).
# Ciemne kanały zostają, średnie skaczą do pełni: limonka robi się żółta, fiolet różowy, błękit turkusowy.
NEON = ((0, 0), (20, 17), (42, 38), (62, 68), (98, 165), (112, 205), (140, 226), (154, 242), (180, 255), (255, 255))
SIATKI, PULA, MAT = {}, {}, {}


# ------------------------------------------------------------------------------------------------ kształty Roblox
def ksztalt(ks, gesto=True):
    """bmesh kształtu o rozmiarze 1 w układzie danych (Y w górę): Block, Ball, Cylinder (oś X), Wedge, CornerWedge."""
    bm = bmesh.new()
    if ks == "Ball":
        bmesh.ops.create_icosphere(bm, subdivisions=3 if gesto else 2, radius=0.5)
    elif ks == "Cylinder":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28 if gesto else 20, radius1=0.5, radius2=0.5, depth=1.0)
        bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
    elif ks in ("Wedge", "CornerWedge"):
        g = ((-.5, .5, .5), (.5, .5, .5)) if ks == "Wedge" else ((.5, .5, -.5),)
        w = [bm.verts.new(v) for v in ((-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5)) + g]
        for s in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)) if ks == "Wedge" else ((0, 1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)):
            bm.faces.new([w[i] for i in s])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        bmesh.ops.create_cube(bm, size=1.0)
    return bm


def siatka_bryly(ks):
    if ks not in SIATKI:
        bm = ksztalt(ks)
        me = SIATKI[ks] = bpy.data.meshes.new("_b_" + ks)
        bm.to_mesh(me)
        bm.free()
        if ks in ("Ball", "Cylinder"):
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(50))
    return SIATKI[ks]


def neon_w_grze(kolor):
    """„RRGGBB” → barwa liniowa świecącej bryły, taka jak na ekranie gry."""
    k = [int(kolor[i:i + 2], 16) for i in (0, 2, 4)]
    x, y = zip(*NEON)
    return bp.lin("%02X%02X%02X" % tuple(int(round(np.interp(v, x, y))) for v in k))


def material(neon, szklo):
    """Jeden materiał na rodzaj bryły; barwa i przezroczystość z obiektu."""
    if (neon, szklo) not in MAT:
        m = MAT[(neon, szklo)] = bp.nowy_material("_Efekt%d%d" % (neon, szklo))
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        o = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(o.outputs["Color"], b.inputs["Emission Color" if neon else "Base Color"])
        nt.links.new(o.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.85
        b.inputs["Specular IOR Level"].default_value = 0.15
        if neon:                                                      # sama barwa, bez cieniowania
            b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
            b.inputs["Specular IOR Level"].default_value = 0.0
            b.inputs["Emission Strength"].default_value = 1.0
        for a, v in (("surface_render_method", "BLENDED" if szklo else "DITHERED"), ("use_transparency_overlap", False)):
            if hasattr(m, a):
                setattr(m, a, v)
    return MAT[(neon, szklo)]


def neon_modelu(m):
    """Świecące części postaci (oczy, żar) w barwie z gry."""
    b = next((n for n in (m.node_tree.nodes if m.node_tree else ()) if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.inputs["Emission Strength"].default_value <= 0 or b.inputs["Emission Color"].is_linked or m.get("bc_neon"):
        return
    m["bc_neon"] = True
    k = [1.055 * v ** (1 / 2.4) - 0.055 if v > 0.0031308 else 12.92 * v for v in b.inputs["Emission Color"].default_value[:3]]
    b.inputs["Emission Color"].default_value = (*neon_w_grze("%02X%02X%02X" % tuple(int(round(255 * min(1.0, v))) for v in k)), 1.0)
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    b.inputs["Specular IOR Level"].default_value = 0.0


def poloz(bryly):
    """Bryły efektów tej klatki: obiekty z puli dostają nową macierz i barwę, reszta znika."""
    uzyte = {}
    for ks, s, kolor, prz, neon, c in bryly:
        if prz >= 0.985 or min(s) < 0.004:
            continue
        k = (ks, neon, prz > 0.02)
        i = uzyte.get(k, 0)
        uzyte[k] = i + 1
        lista = PULA.setdefault(k, [])
        if i == len(lista):
            me = siatka_bryly(ks)
            if not me.materials:
                me.materials.append(None)
            ob = bpy.data.objects.new("_e", me)
            bpy.context.scene.collection.objects.link(ob)
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = material(neon, k[2])
            ob.visible_shadow = not k[2]
            lista.append(ob)
        ob = lista[i]
        ob.matrix_world = Matrix.Translation(C3 @ Vector(c[:3])) @ (C3 @ Matrix((c[3:6], c[6:9], c[9:12])) @ Matrix.Diagonal(s)).to_4x4()
        ob.color = (*(neon_w_grze(kolor) if neon else bp.lin(kolor)), 1.0 - prz)
        ob.hide_render = False
    for k, lista in PULA.items():
        for ob in lista[uzyte.get(k, 0):]:
            ob.hide_render = True


# ------------------------------------------------------------------------------------------------ arena krainy
def arena(kraina, srodek):
    """Prawdziwa arena (swiat/areny_walki/<kraina>/czesci.json) jako dwie siatki z barwą w wierzchołkach + mgła."""
    kat = os.path.join(REPO, "swiat", "areny_walki", kraina)
    d = json.load(open(os.path.join(kat, "czesci.json"), encoding="utf-8"))
    O = json.load(open(os.path.join(kat, "znaczniki.json"), encoding="utf-8"))["scena"]["pozycja"]
    baza = {}
    for nr, ks in enumerate(("Block", "Ball", "Cylinder", "Wedge", "CornerWedge")):
        bm = ksztalt(ks, False)
        bm.verts.index_update()
        baza[nr] = (np.array([v.co[:] for v in bm.verts]), [[v.index for v in f.verts] for f in bm.faces], ks in ("Ball", "Cylinder"))
        bm.free()
    c3 = np.array(C3)
    stosy = {}
    for c in d["czesci"]:
        nr, _g, x, y, z, rx, ry, rz, sx, sy, sz, kolor, mi, alfa = c[:14]
        if nr == 1:
            sx = sy = sz = min(sx, sy, sz)
        elif nr == 2:
            sy = sz = min(sy, sz)
        w, sc, gl = baza.get(nr, baza[0])
        R = np.array(Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X") @ Matrix.Rotation(rz, 3, "Z"))
        p = (w * (sx, sy, sz)) @ R.T + (x - O[0] + srodek[0], y - O[1] + srodek[1], z - O[2] + srodek[2])
        st = stosy.setdefault((alfa > 0.02, d["materialy"][mi] == "Neon"), [[], [], [], [], 0])
        st[0].append(p @ c3.T)
        st[1] += [[i + st[4] for i in f] for f in sc]
        m = MATERIALY.get(d["materialy"][mi], (1.0, 1.0, 1.0))
        barwa = neon_w_grze(kolor.lstrip("#")) if d["materialy"][mi] == "Neon" else [min(1.0, a * b) for a, b in zip(bp.lin(kolor), m)]
        st[2] += [(*barwa, 1.0 - alfa)] * len(w)
        st[3] += [gl] * len(sc)
        st[4] += len(w)
    gora, dol, mgla = NIEBO[kraina]
    for (szklo, neon), (w, sc, barwy, gl, _n) in stosy.items():
        me = bpy.data.meshes.new("_Arena")
        me.from_pydata(np.concatenate(w).tolist(), [], sc)
        at = me.color_attributes.new("barwa", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.array(barwy, dtype=np.float32).ravel())
        me.polygons.foreach_set("use_smooth", gl)
        me.set_sharp_from_angle(angle=math.radians(45))
        m = bp.nowy_material("_Arena%d%d" % (szklo, neon))
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        wyj = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        at = nt.nodes.new("ShaderNodeVertexColor")
        at.layer_name = "barwa"
        nt.links.new(at.outputs["Color"], b.inputs["Emission Color" if neon else "Base Color"])
        nt.links.new(at.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.9
        b.inputs["Specular IOR Level"].default_value = 0.1
        if neon:
            b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
            b.inputs["Specular IOR Level"].default_value = 0.0
            b.inputs["Emission Strength"].default_value = 1.0
        if szklo:
            m.surface_render_method = "BLENDED"
        kam, wyk, em, mix = (nt.nodes.new("ShaderNode" + n) for n in ("CameraData", "Math", "Emission", "MixShader"))
        wyk.operation = "POWER"                                       # 0,8·(1 − 0,5^(odl/mgła·k)) — dal bieleje jak w Atmosphere
        wyk.inputs[0].default_value = math.exp(-SWIATLO["mgla"] / mgla)
        nt.links.new(kam.outputs["View Distance"], wyk.inputs[1])
        em.inputs["Color"].default_value = (*bp.lin(dol), 1.0)
        nt.links.new(wyk.outputs[0], mix.inputs[0])
        nt.links.new(em.outputs[0], mix.inputs[1])
        nt.links.new(b.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], wyj.inputs["Surface"])
        me.materials.append(m)
        ob = bpy.data.objects.new("_Arena", me)
        ob.visible_shadow = False                                     # w grze drzewa nie kładą cienia na plac
        bpy.context.scene.collection.objects.link(ob)


def swiatlo(sc, niebo, od=SLONCE):
    """Jedno słońce z gry i światło nieba; tło widzi tylko kamera."""
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob, do_unlink=True)
    sw = bpy.data.lights.new("_Slonce", "SUN")
    moc = max(SWIATLO["slonce"]) or 1e-6
    sw.energy, sw.color, sw.angle = moc, [v / moc for v in SWIATLO["slonce"]], math.radians(14)
    ob = bpy.data.objects.new("_Slonce", sw)
    sc.collection.objects.link(ob)
    ob.rotation_euler = (-(C3 @ Vector(od))).to_track_quat("-Z", "Y").to_euler()
    w = sc.world = bpy.data.worlds.new("_Niebo")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    wyj, mix, lp, a, b, tc, sep, ramp = (nt.nodes.new("ShaderNode" + n) for n in ("OutputWorld", "MixShader", "LightPath", "Background", "Background", "TexCoord", "SeparateXYZ", "ValToRGB"))
    a.inputs["Color"].default_value = (*SWIATLO["otoczenie"], 1.0)
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*bp.lin(niebo[1]), 1.0)
    el[1].position, el[1].color = 0.45, (*bp.lin(niebo[0]), 1.0)
    for x, y in ((tc.outputs["Generated"], sep.inputs[0]), (sep.outputs["Z"], ramp.inputs["Fac"]), (ramp.outputs["Color"], b.inputs["Color"]), (lp.outputs["Is Camera Ray"], mix.inputs[0]),
                 (a.outputs[0], mix.inputs[1]), (b.outputs[0], mix.inputs[2]), (mix.outputs[0], wyj.inputs["Surface"])):
        nt.links.new(x, y)


# ------------------------------------------------------------------------------------------------ postacie i kamera
def ustaw_poze(arm, ruchy):
    """Kości wprost z ruchu w świecie gry: baza = (rodzic · spoczynek)⁻¹ · cel, bez klipów i bez przeliczania sceny."""
    cel = {}
    for pb in arm.pose.bones:                                         # Blender trzyma rodzica przed dzieckiem
        R, rodz = pb.bone.matrix_local, pb.parent
        baza = cel[rodz.name] @ rodz.bone.matrix_local.inverted() @ R if rodz else R
        c = ruchy.get(pb.name)
        if c:
            obrot = C3 @ Matrix((c[3:6], c[6:9], c[9:12])) @ POL @ C3.transposed()
            cel[pb.name] = Matrix.Translation(C3 @ Vector(c[:3])) @ obrot.to_4x4() @ R
        else:
            cel[pb.name] = baza
        pb.matrix_basis = baza.inverted() @ cel[pb.name]


def przygotuj_blysk(arm, strona):
    """Podświetlenie całej postaci: jedna grupa węzłów na końcu każdego jej materiału, sterowana dwiema wartościami."""
    g = bpy.data.node_groups.new("_Blysk_" + strona, "ShaderNodeTree")
    g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader")
    we, wy, em, mix = (g.nodes.new(n) for n in ("NodeGroupInput", "NodeGroupOutput", "ShaderNodeEmission", "ShaderNodeMixShader"))
    mix.inputs[0].default_value = 0.0
    for x, y in ((we.outputs[0], mix.inputs[1]), (em.outputs[0], mix.inputs[2]), (mix.outputs[0], wy.inputs[0])):
        g.links.new(x, y)
    kopie = {}
    for ob in [o for o in arm.children_recursive if o.type == "MESH"]:
        for sl in ob.material_slots:
            if sl.material and sl.material.use_nodes:
                m = kopie.get(sl.material.name)
                if m is None:
                    m = kopie[sl.material.name] = sl.material.copy()
                    nt = m.node_tree
                    wyj = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
                    gr = nt.nodes.new("ShaderNodeGroup")
                    gr.node_tree = g
                    nt.links.new(wyj.inputs["Surface"].links[0].from_socket, gr.inputs[0])
                    nt.links.new(gr.outputs[0], wyj.inputs["Surface"])
                sl.material = m
    return em, mix


def ustaw_kamere(sc, c, kat):
    cam = bpy.data.objects.get("_Kamera")
    if cam is None:
        cam = bpy.data.objects.new("_Kamera", bpy.data.cameras.new("_Kamera"))
        sc.collection.objects.link(cam)
        cam.data.clip_start, cam.data.clip_end = 0.1, 900.0
        cam.data.sensor_fit = "VERTICAL"
        sc.camera = cam
    cam.data.angle_y = math.radians(kat)                              # FieldOfView w Roblox jest pionowe; kamera też patrzy w −Z
    cam.matrix_world = Matrix.Translation(C3 @ Vector(c[:3])) @ (C3 @ Matrix((c[3:6], c[6:9], c[9:12]))).to_4x4()


def main():
    t0 = time.time()
    zad = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
    kr = zad.get("arena")
    SWIATLO.update(zad.get("swiatlo") or {})
    sc = bp.nowa_scena(30)
    bp.przygotuj_render(sc, zad.get("probki", 6))
    tlo = zad.get("tlo")
    swiatlo(sc, (tlo, tlo) if tlo else NIEBO[kr or "las"], zad.get("slonce_od") or SLONCE)
    mod = {}
    for strona, d in zad["modele"].items():
        d["klipy"] = []
        mod[strona] = bp.zbuduj_postac(d, zad["wyj"])
        for ob in mod[strona]["arm"].children_recursive:
            for m in (x.material for x in ob.material_slots if x.material):
                neon_modelu(m)
        for a in mod[strona]["att"]:
            a.hide_render = True
        mod[strona]["blysk"] = przygotuj_blysk(mod[strona]["arm"], strona)
    t1 = time.time()
    if kr:
        arena(kr, zad["srodek"])
    elif not tlo:
        bp.podloze(90.0).location = C3 @ Vector(zad["srodek"])
    t2 = time.time()
    r = sc.render
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 93
    for k in zad["klatki"]:
        for strona, m in mod.items():
            ustaw_poze(m["arm"], k["kosci"][strona])
            b = k.get("blyski", {}).get(strona)
            em, mix = m["blysk"]
            mix.inputs[0].default_value = 1 - b[1] if b else 0.0
            if b:
                em.inputs["Color"].default_value = (*bp.lin(b[0]), 1.0)
        poloz(k["bryly"])
        ustaw_kamere(sc, *k["kamera"])
        r.resolution_x, r.resolution_y = k["rozm"]
        g = k.get("granice")
        r.use_border = r.use_crop_to_border = bool(g)
        if g:
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = g[0], g[2], 1 - g[3], 1 - g[1]
        r.filepath = os.path.join(zad["wyj"], k["plik"])
        bpy.ops.render.render(write_still=True)
    print("T | modele %.1f s, arena %.1f s, %d klatek %.1f s" % (t1 - t0, t2 - t1, len(zad["klatki"]), time.time() - t2), flush=True)


main()
