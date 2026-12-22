# -*- coding: utf-8 -*-
"""Blender bez okna: klatki scen krain (uruchamia podglad_scen.py). Jajko i gniazdo z modele/*.glb, pet z danych rigu."""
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
S = 1.5
SIATKI, PULA, MAT = {}, {}, {}
OBROT = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, -1)))                  # w pliku przód to +Z, w grze −Z


def siatka(ks):
    if ks in SIATKI:
        return SIATKI[ks]
    bm = bmesh.new()
    if ks == "Ball":
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)
    elif ks == "Cylinder":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=0.5, radius2=0.5, depth=1.0)
        bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
    elif ks == "Wedge":
        w = [bm.verts.new(v) for v in ((-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5), (-.5, .5, .5), (.5, .5, .5))]
        for s in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)):
            bm.faces.new([w[i] for i in s])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    elif ks == "Krag":                                               # naklejka pierścienia: płaski pasek
        n = 48
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            bm.faces.new([bm.verts.new((r * math.cos(q), 0, r * math.sin(q))) for r, q in ((.39, a), (.47, a), (.47, b), (.39, b))])
    else:
        bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new("_b_" + ks)
    bm.to_mesh(me)
    bm.free()
    if ks in ("Ball", "Cylinder"):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(50))
    SIATKI[ks] = me
    return me


def material(neon, szklo):
    if (neon, szklo) not in MAT:
        m = bp.nowy_material("_Scena%d%d" % (neon, szklo))
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        o = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(o.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(o.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.8
        if neon:
            nt.links.new(o.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 0.8
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED" if szklo else "DITHERED"
        MAT[(neon, szklo)] = m
    return MAT[(neon, szklo)]


def poloz(bryly):
    uzyte = {}
    for ks, s, kolor, prz, neon, c in bryly:
        if ks != "Krag" and min(s) < 0.004:
            continue
        k = (ks, neon, prz > 0.02)
        i = uzyte.get(k, 0)
        uzyte[k] = i + 1
        lista = PULA.setdefault(k, [])
        if i == len(lista):
            me = siatka(ks)
            if not me.materials:
                me.materials.append(None)
            ob = bpy.data.objects.new("_e", me)
            bpy.context.scene.collection.objects.link(ob)
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = material(neon, k[2])
            ob.visible_shadow = not k[2]
            lista.append(ob)
        ob = lista[i]
        R = Matrix((c[3:6], c[6:9], c[9:12]))
        ob.matrix_world = Matrix.Translation(bp.C3 @ Vector(c[:3])) @ (bp.C3 @ R @ Matrix.Diagonal(s)).to_4x4()
        ob.color = (*bp.lin(kolor), 1.0 - prz)
        ob.hide_render = False
    for k, lista in PULA.items():
        for ob in lista[uzyte.get(k, 0):]:
            ob.hide_render = True


def ustaw(ob, M, skala=(1, 1, 1)):
    """M — macierz w układzie gry [studs]; siatka z glb jest już w osiach Blendera."""
    ob.matrix_world = bp.C3.to_4x4() @ M @ Matrix.Diagonal((*skala, 1)) @ OBROT.to_4x4() @ bp.C3.transposed().to_4x4() @ Matrix.Scale(S, 4)


def grunt(z):
    for ks, s, p, kol in (("Block", (160, 1, 160), (0, z["grunt"] * S - 0.5, 0), z["ziemia"]), ("Cylinder", (0.8, 5.3 * S, 5.3 * S), (0, -0.42, 0), z["podest"])):
        ob = bpy.data.objects.new("_g", siatka(ks).copy())
        ob.data.materials.clear()
        ob.data.materials.append(bp.material_prosty("_g" + kol, kol))
        bpy.context.scene.collection.objects.link(ob)
        R = Matrix.Rotation(math.pi / 2, 3, "Z") if ks == "Cylinder" else Matrix.Identity(3)
        ob.matrix_world = Matrix.Translation(bp.C3 @ Vector(p)) @ (bp.C3 @ R @ Matrix.Diagonal(s)).to_4x4()


def main():
    zad = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
    for z in zad["sceny"]:
        for t in (SIATKI, PULA, MAT):
            t.clear()
        bp.TLO_DOL, bp.TLO, bp.TLO_GORA = z["tlo"]
        sc = bp.nowa_scena(30)
        mod = bp.zbuduj_postac(z["pet"], zad["wyj"])
        bp.przygotuj_render(sc, zad.get("probki", 2))
        sc.eevee.use_shadows = False                                 # lekko dla karty graficznej: na tym komputerze ktoś zwykle gra
        grunt(z)
        for a in mod["att"]:
            a.hide_render = True
        bp.dodaj_obrys(mod["render"], 0.03)
        bp.ustaw_akcje(mod["arm"], mod["akcje"].get("spoczynek"))
        wys = max(p.z for p in bp.punkty(mod["render"]))
        bryly_peta = [(o, o.parent) for o in [mod["arm"]]]
        korzen = bpy.data.objects.new("_Pet", None)
        sc.collection.objects.link(korzen)
        for o, r in bryly_peta:
            o.parent = korzen
        przed = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=z["glb"])
        cz = {o.name.split(".")[0]: o for o in bpy.data.objects if o not in przed}
        poz = {}
        for n, o in cz.items():
            if o.type == "MESH":
                o.parent = None
                q = bp.C3.transposed() @ o.matrix_world.translation
                poz[n] = Vector((-q.x, q.y, -q.z)) * S                   # środek części w układzie gry
                o.rotation_mode = "QUATERNION"
                for m in o.data.materials:
                    b = m and m.node_tree and next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
                    if b:
                        b.inputs["Roughness"].default_value = 0.6
                        b.inputs["Metallic"].default_value = 0.0
        cam = bp.kamera(sc, (0, 0.2, 1), [Vector((0, 0, 0)), Vector((1, 1, 1))], False, 1.0, 50.0)
        w, h = z["rozm"]
        cam.data.type, cam.data.sensor_fit, cam.data.angle = "PERSP", "VERTICAL", math.radians(70)
        sc.render.resolution_x, sc.render.resolution_y = w, h
        for i, kl in enumerate(z["klatki"]):
            poloz(kl["bryly"])
            c, bok, pion, roz, faza, u = kl["poza"]
            C = Matrix((c[3:6], c[6:9], c[9:12])).to_4x4()
            C.translation = Vector(c[:3])
            dno = kl["dno"] * S
            for n, o in cz.items():
                if n not in poz:
                    continue
                p = poz[n]
                if n in ("Egg", "ShellBottom", "ShellTopLeft", "ShellTopRight", "Cap"):
                    polowki = roz > 0.001 or faza > 0
                    o.hide_render = (n == "Egg") == polowki if n != "Cap" else False
                    if faza == 0:
                        M = C @ Matrix.Translation((p.x * bok, (p.y - dno) * pion, p.z * bok))
                        if n.startswith("ShellTop"):
                            st = 1 if p.x >= 0 else -1
                            M = C @ Matrix.Translation((st * roz * S, roz * .55 * S, 0)) @ Matrix.Translation((p.x * bok, (p.y - dno) * pion, p.z * bok)) @ Matrix.Rotation(-st * roz * .8, 4, "Z")
                        ustaw(o, M, (bok, pion, bok))
                    elif n == "ShellBottom" and faza == 1:
                        ustaw(o, Matrix.Translation(p))
                    elif n != "ShellBottom" and u < 1.1:
                        st = 0.1 if n == "Cap" else (1 if p.x >= 0 else -1)
                        ustaw(o, Matrix.Translation(p + Vector((st * 3.6 * u, (6 if n != "Cap" else 9) * u - 5.5 * u * u, 0)) * S) @ Matrix.Rotation(-st * 5 * u, 4, "Z"))
                    else:
                        o.hide_render = True
                else:
                    ustaw(o, Matrix.Translation(p))
            pt = kl["pet"]
            for o in mod["render"]:
                o.hide_render = not pt
            if pt:
                x, y, zz, sk, yaw, syl = pt
                kk = sk * z["skala_peta"]
                # rig z danych patrzy w +Z, w grze przód to −Z
                M = Matrix.Translation((x * S, y * S - (0 if kl["stoi"] else wys * kk / 2), zz * S)) @ Matrix.Rotation(yaw + math.pi, 4, "Y") @ Matrix.Scale(kk, 4)
                korzen.matrix_world = bp.C3.to_4x4() @ M @ bp.C3.transposed().to_4x4()
            oko, cel = (Vector(v) * S for v in kl["kamera"])
            cam.location = bp.C3 @ oko
            cam.rotation_euler = (bp.C3 @ cel - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.image_settings.file_format = "JPEG"
            sc.render.image_settings.quality = 90
            sc.render.filepath = os.path.join(zad["wyj"], z["plik"] % i)
            bpy.ops.render.render(write_still=True)
        print("K |", z["plik"], len(z["klatki"]), "klatek", flush=True)


main()
