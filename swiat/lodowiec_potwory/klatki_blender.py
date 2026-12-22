# -*- coding: utf-8 -*-
"""Blender bez okna: klatki klipów i efektów walki Lodowca. Uruchamia go podglad_klipu.py i podglad_efektu.py.

    blender -b --factory-startup --python klatki_blender.py -- <zadanie.json>

zadanie = {"wyj": folder, "modele": [{"d": model.json(), "ujecia": [ujęcie…]}]}
ujęcie  = {"klip", "klatki": [f…], "plik": "nazwa_%03d.png", "rozm": [w, h], "kier": [x, y, z], "kadr": null | [[x, y, z]…],
           "bryly": null | [[bryła…] na każdą klatkę], "cel": null | {"poz": [x, y, z], "klatki": {f: [dx, dy, dz, kąt]}}}
bryła   = [kształt, [sx, sy, sz], "RRGGBB", przezroczystość, neon 0/1, [12 liczb CFrame jak GetComponents]]
Model budowany jest RAZ, a wszystkie bryły efektów mają jeden wspólny materiał (barwa z obiektu), więc klatka trwa ok. 0,1 s.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
SWIAT = os.path.dirname(TU)
sys.path[:0] = [os.path.join(SWIAT, "pustynia_potwory"), os.path.join(SWIAT, "postacie", "biblioteka")]
import blender_gladkie as bg  # noqa: E402

bp = bg.bp
bp.PODLOZE, bp.TLO_DOL, bp.TLO, bp.TLO_GORA = "5FA8C6", "5FA8C6", "F0CFC9", "8FA6DE"
SIATKI, PULA, MAT = {}, {}, {}


def siatka_bryly(ks):
    if ks not in SIATKI:
        bm = bmesh.new()
        if ks == "Ball":
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)
        elif ks == "Cylinder":                                       # walec Roblox: oś wzdłuż X
            bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=0.5, radius2=0.5, depth=1.0)
            bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
        elif ks == "Wedge":                                          # klin Roblox: pion z tyłu (+Z), spadek ku −Z; układ danych → Blender niżej
            w = [bm.verts.new(v) for v in ((-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5), (-.5, .5, .5), (.5, .5, .5))]
            for s in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)):
                bm.faces.new([w[i] for i in s])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        else:
            bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new("_b_" + ks)
        bm.to_mesh(me)
        bm.free()
        if ks in ("Ball", "Cylinder"):
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(50))
        SIATKI[ks] = me
    return SIATKI[ks]


def material(neon, szklo):
    neon, klucz = neon, (neon, szklo)
    if klucz not in MAT:
        m = bp.nowy_material("_Efekt%d" % neon)
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        o = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(o.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(o.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.85
        b.inputs["Specular IOR Level"].default_value = 0.15
        if neon:
            nt.links.new(o.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 0.85
        for a, v in (("surface_render_method", "BLENDED" if szklo else "DITHERED"), ("use_transparency_overlap", False)):
            if hasattr(m, a):
                setattr(m, a, v)
        MAT[klucz] = m
    return MAT[klucz]


def poloz(bryly):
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
            ob = bpy.data.objects.new("_e", me)
            if not me.materials:
                me.materials.append(None)
            bpy.context.scene.collection.objects.link(ob)
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = material(neon, k[2])
            ob.visible_shadow = not k[2]
            lista.append(ob)
        ob = lista[i]
        R = Matrix((c[3:6], c[6:9], c[9:12]))
        S = Matrix.Diagonal(s)
        # siatki stoją w układzie danych (X, Y góra, Z), więc cała macierz idzie przez C3
        ob.matrix_world = Matrix.Translation(bp.C3 @ Vector(c[:3])) @ (bp.C3 @ R @ S).to_4x4()
        ob.color = (*bp.lin(kolor), 1.0 - prz)
        ob.hide_render = False
    for k, lista in PULA.items():
        for ob in lista[uzyte.get(k, 0):]:
            ob.hide_render = True


def manekin():
    """Cel na próbę: kot z brył o wysokości gracza (5,4), pomarańczowy, żeby odcinał się od lodu."""
    rodzic = bpy.data.objects.new("_Cel", None)
    bpy.context.scene.collection.objects.link(rodzic)
    for ks, s, p, kolor in (("Block", (2.0, 1.9, 1.1), (0, 2.6, 0), "3D63C9"), ("Ball", (2.7, 2.3, 2.3), (0, 4.4, 0), "F08A35"), ("Block", (0.8, 1.7, 0.9), (0.5, 0.85, 0), "2B3A70"),
                            ("Block", (0.8, 1.7, 0.9), (-0.5, 0.85, 0), "2B3A70"), ("Block", (0.6, 1.8, 0.7), (1.35, 2.6, 0), "F08A35"), ("Block", (0.6, 1.8, 0.7), (-1.35, 2.6, 0), "F08A35"),
                            ("Block", (0.7, 0.9, 0.3), (0.8, 5.5, 0), "F08A35"), ("Block", (0.7, 0.9, 0.3), (-0.8, 5.5, 0), "F08A35"),
                            ("Ball", (0.45, 0.6, 0.3), (0.5, 4.5, 1.06), "201830"), ("Ball", (0.45, 0.6, 0.3), (-0.5, 4.5, 1.06), "201830")):
        ob = bpy.data.objects.new("_c", siatka_bryly(ks).copy())
        ob.data.materials.clear()
        ob.data.materials.append(bp.material_prosty("_c" + kolor, kolor))
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rodzic
        ob.matrix_local = Matrix.Translation(bp.C3 @ Vector(p)) @ (bp.C3 @ Matrix.Diagonal(s)).to_4x4()
    return rodzic


def main():
    zad = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
    for m in zad["modele"]:
        for t in (SIATKI, PULA, MAT):
            t.clear()
        sc = bp.nowa_scena(30)
        mod = bp.zbuduj_postac(m["d"], zad["wyj"])
        bp.przygotuj_render(sc, zad.get("probki", 8))
        bp.podloze(90.0)
        for a in mod["att"]:
            a.hide_render = True
        bp.dodaj_obrys(mod["render"], 0.045)
        cel = manekin() if any(u.get("cel") for u in m["ujecia"]) else None
        for u in m["ujecia"]:
            bp.ustaw_akcje(mod["arm"], mod["akcje"].get(u["klip"]))
            if u.get("pomiar"):                                         # bez obrazu: najniższy punkt modelu (i każdej kości z listy) w klatkach
                kosci = [o for o in mod["render"] if o.name.replace("_Geo", "") in u["pomiar"]]
                w = []
                for f in u["klatki"]:
                    sc.frame_set(int(f))
                    w.append([round(min(p.z for p in bp.punkty([o])), 2) for o in kosci])
                if u.get("wymiary"):
                    pp = [bp.C3.transposed() @ p for p in bp.punkty(mod["render"])]
                    print("P |" + json.dumps({"id": m["d"]["id"], "wym": [round(max(p.y for p in pp), 1)] + [round(max(p[i] for p in pp) - min(p[i] for p in pp), 1) for i in (0, 2)]}), flush=True)
                print("P |" + json.dumps({"id": m["d"]["id"], "klip": u["klip"], "klatki": u["klatki"], "kosci": [o.name.replace("_Geo", "") for o in kosci], "y": w}), flush=True)
                continue
            pts = [bp.C3 @ Vector(p) for p in u.get("kadr") or []]
            if not pts:
                n = max(u["klatki"])
                for f in sorted({round(n * i / 10.0) for i in range(11)}):
                    sc.frame_set(f)
                    pts += bp.punkty(mod["render"])[::7]
                pts = [p for p in pts if p.z > -0.6]                    # część pod ziemią nie zmienia kadru
            w, h = u["rozm"]
            # kamera() liczy kadr kwadratowy; dla szerokiego obrazu ściskamy zapas w poziomie przez dodatkowy margines
            cam = bp.kamera(sc, u["kier"], pts, False, u.get("margines", 1.06), 50.0)
            if u.get("oko"):                                            # ta sama kamera, którą widzi kod efektów (workspace.CurrentCamera)
                cam.location = bp.C3 @ Vector(u["oko"][0])
                cam.rotation_euler = (bp.C3 @ Vector(u["oko"][1]) - cam.location).to_track_quat("-Z", "Y").to_euler()
            for i, f in enumerate(u["klatki"]):
                sc.frame_set(int(f), subframe=f - int(f))
                poloz(u["bryly"][i] if u.get("bryly") else [])
                if cel:
                    c = u.get("cel")
                    for o in cel.children:
                        o.hide_render = not c
                    if c:
                        dx, dy, dz, kat = c["ruch"][i]
                        x, y, z = c["poz"]
                        cel.matrix_world = bp.macierz_b((x + dx, y + dy, z + dz), (-kat, 180, 0))
                sc.render.resolution_x, sc.render.resolution_y = w, h
                sc.render.image_settings.file_format = "JPEG"
                sc.render.image_settings.quality = 92
                sc.render.filepath = os.path.join(zad["wyj"], u["plik"] % i)
                bpy.ops.render.render(write_still=True)
        print("K |", m["d"]["id"], sum(len(u["klatki"]) for u in m["ujecia"] if not u.get("pomiar")), "klatek", flush=True)


main()
