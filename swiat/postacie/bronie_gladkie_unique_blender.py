# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla bronie_gladkie_unique.py: broń z WIELU siatek w jednym GLB (wzór efektów legend i Unique).
Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_unique_blender.py -- --opis <opis.json>

Części jak w bronie_gladkie_blender.py (loft / obrot / kule) + pole "siatka" (nazwa siatki w GLB; brak = bryła główna
<id>). "siatki": {nazwa: {"budzet": n, "neon": "RRGGBB" | brak}} — siatka z "neon" dostaje jednolity materiał
z emisją (w Roblox: Material Neon, Color = neon), reszta wspólną paletę (jedna tekstura dla wszystkich siatek).
Opis: {"wyj", "tmp", "bronie": [...], "koty": [...] (jak bronie_gladkie_blender, ale GLB z wieloma siatkami),
       "film": {...} (klatki filmu efektów: piękne + maska świecenia do bloomu, składa Python)}.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as BP  # noqa: E402
import bronie_gladkie_blender as B  # noqa: E402
import bronie_gladkie_dzungla_blender  # noqa: E402,F401 — części „klin” (przekrój z grzbietem, tony u / spirala)

C3, C3T = BP.C3, BP.C3T
log = B.log


def material_palety(pal, nazwa, wyj):
    img = pal.obraz(nazwa + "_kolor", os.path.join(wyj, nazwa + "_tekstury"))
    mat = BP.nowy_material(nazwa + "_Mat")
    nt = mat.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image, tx.interpolation = img, "Closest"
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.3
    return mat


def material_neon(nazwa, hexkolor, sila=2.2):
    mat = BP.nowy_material(nazwa)
    bsdf = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*BP.lin(hexkolor), 1.0)
    for wej in ("Emission Color", "Emission"):
        if wej in bsdf.inputs:
            bsdf.inputs[wej].default_value = (*BP.lin(hexkolor), 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = sila
    bsdf.inputs["Roughness"].default_value = 0.4
    mat.diffuse_color = (*BP.lin(hexkolor), 1.0)
    mat["neon"] = hexkolor
    return mat


def siatka_grupy(nazwa, czesci, pal, budzet):
    """Części jednej siatki → obiekt (Decimate do budżetu, złączenie, gładkie cieniowanie, normalne ważone, UV palety)."""
    obs = []
    for i, cz in enumerate(czesci):
        bm = B.BUDOWA[cz["typ"]](cz, pal)
        ob = B.obiekt_z_bm("%s_%02d" % (nazwa, i), bm)
        if cz.get("subsurf"):
            m = ob.modifiers.new("Sub", "SUBSURF")
            m.levels = m.render_levels = int(cz["subsurf"])
            B.zastosuj(ob, m)
        obs.append(ob)
    suma = sum(B.trojkaty(o) for o in obs)
    stale = sum(B.trojkaty(o) for o, cz in zip(obs, czesci) if cz.get("bez_decymacji"))
    if suma > budzet:
        k = max(0.1, (budzet - stale)) / float(max(1, suma - stale))
        for o, cz in zip(obs, czesci):
            if B.trojkaty(o) < 120 or cz.get("bez_decymacji"):
                continue
            m = o.modifiers.new("Dec", "DECIMATE")
            m.decimate_type, m.ratio = "COLLAPSE", max(0.12, k * cz.get("waga_budzetu", 1.0))
            m.use_collapse_triangulate = True
            B.zastosuj(o, m)
    BP.zaznacz(obs)
    if len(obs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = nazwa
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    BP.zaznacz([ob])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode="OBJECT")
    wn = ob.modifiers.new("WN", "WEIGHTED_NORMAL")
    wn.keep_sharp, wn.weight = True, 50
    B.zastosuj(ob, wn)
    G = pal.G
    tony = [0] * len(me.polygons)
    me.attributes["ton"].data.foreach_get("value", tony)
    uvs = [0.0] * (2 * len(me.loops))
    for poly in me.polygons:
        ki = tony[poly.index]
        cx, cy = ki % G, ki // G
        u0, u1, v0, v1 = (cx + 0.3) / G, (cx + 0.7) / G, (cy + 0.3) / G, (cy + 0.7) / G
        rogi = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        for j, li in enumerate(poly.loop_indices):
            uvs[2 * li], uvs[2 * li + 1] = rogi[j % 4]
    me.attributes.remove(me.attributes["ton"])
    me.uv_layers.new(name="UVMap")
    me.uv_layers["UVMap"].data.foreach_set("uv", uvs)
    log("%s: %d trójkątów (przed budżetem %d)" % (nazwa, B.trojkaty(ob), suma))
    return ob


def bron(d, wyj):
    """Wszystkie siatki broni: {nazwa: obiekt} (kolejność z d["siatki"]; bryła główna pierwsza)."""
    pal = B.Paleta(d["paleta"])
    mat = material_palety(pal, d["id"], wyj)
    wynik = {}
    for nazwa, opis in d["siatki"].items():
        czesci = [cz for cz in d["czesci"] if cz.get("siatka", d["id"]) == nazwa]
        if not czesci:
            continue
        ob = siatka_grupy(nazwa, czesci, pal, int(opis.get("budzet", 3000)))
        ob.data.materials.append(material_neon(nazwa + "_Neon", opis["neon"], sila=0.8) if opis.get("neon") else mat)
        ob["roblox_czesc"] = nazwa
        wynik[nazwa] = ob
    return wynik


def eksport(obs, sciezka):
    BP.zaznacz(list(obs))
    bpy.ops.export_scene.gltf(filepath=sciezka, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_animations=False, export_materials="EXPORT",
                              export_normals=True)


def ujecia(d, obs, wyj, rozmiar=900):
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    pliki = []
    mw0 = {o: o.matrix_world.copy() for o in obs}
    for u in d["ujecia"]:
        M = (C3 @ BP.obrot_dane(u["obrot"]) @ C3T).to_4x4()
        for o in obs:
            o.matrix_world = M @ mw0[o]
        bpy.context.view_layer.update()
        BP.kamera(sc, u.get("kamera", (0.0, 0.08, 1.0)), BP.punkty(obs), u.get("orto", False), margines=1.08,
                  ogniskowa=85.0)
        p = os.path.join(wyj, "%s_%s.png" % (d["id"], u["nazwa"]))
        BP.renderuj(sc, p, u.get("rozmiar", rozmiar), przezroczyste=True, fmt="PNG")
        pliki.append(p)
    for o in obs:
        o.matrix_world = mw0[o]
    bpy.context.view_layer.update()
    return pliki


def kot(k):
    """Kot z bronią (wszystkie siatki GLB) w klatce klipu — jak bronie_gladkie_blender.kot."""
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    m = BP.zbuduj_postac(d, k["tmp"])
    for o in list(m["akc"]):
        if o.name.startswith(k["akcesorium"]):
            m["render"].remove(o)
            bpy.data.objects.remove(o)
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=k["glb"])
    nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
    for o in bpy.data.objects:
        if o not in przed and o not in nowe:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    M = (C3 @ Matrix(k["R0"]) @ C3T).to_4x4()
    for w in nowe:
        mw = w.matrix_world.copy()
        w.parent = None
        w.matrix_world = Matrix.Translation(C3 @ Vector(k["t0"])) @ M @ mw
        BP.przypnij(w, m["arm"], k["kosc"])
        w.matrix_parent_inverse = Matrix.Identity(4)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    bpy.context.view_layer.update()
    model = m["render"] + nowe
    roz = max(BP.wymiary(BP.skrzynka(model)))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.1, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
    log("KOT", k["wyj"])


def punkty_danych(ob):
    return [list(C3T @ v.co) for v in ob.data.vertices]


# =========================================================================== film efektów
def _swiat_film(sc, gora, dol):
    sw = bpy.data.worlds.new("Kosmos")
    sw.use_nodes = True
    nt = sw.node_tree
    tlo = nt.nodes.get("Background")
    tc, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.35, (*BP.lin(dol), 1.0)
    el[1].position, el[1].color = 0.75, (*BP.lin(gora), 1.0)
    nt.links.new(ramp.outputs["Color"], tlo.inputs["Color"])
    tlo.inputs[1].default_value = 1.0
    sc.world = sw
    return sw


def _wstega(nazwa, mat):
    me = bpy.data.meshes.new(nazwa)
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def _ustaw_wstege(ob, historia, kolory):
    """Smuga (Trail) z historii par punktów (Efekt_Smuga0, Efekt_Smuga1) w świecie Blendera: pas czworokątów,
    kolor wierzchołków (atrybut „Kolor”) od jasnego przy broni do przezroczystego na końcu."""
    me = ob.data
    bm = bmesh.new()
    if len(historia) >= 2:
        warstwa = bm.loops.layers.color.new("Kolor")
        vs = [(bm.verts.new(a), bm.verts.new(b)) for a, b in historia]
        n = len(vs)
        for i in range(n - 1):
            f = bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
            for lp in f.loops:
                j = i if lp.vert in vs[i] else i + 1
                t = j / max(1, n - 1)                       # 0 = najnowszy (przy broni) → 1 = koniec smugi
                c0, c1 = kolory
                c = [c0[k] * (1 - t) + c1[k] * t for k in range(3)]
                lp[warstwa] = (*c, 0.6 * (1.0 - t) ** 1.8)
    bm.to_mesh(me)
    bm.free()
    me.update()


def film(f):
    """Klatki filmu: broń obraca się powoli przed kamerą, planety krążą wokół osi Efekt_Orbita, galaktyka wiruje,
    Swiec_ pulsują, w połowie zamach (obrót wokół chwytu) ze smugą między Efekt_Smuga0/1 i gwiezdnym pyłem,
    na końcu zamachu krótki wybuch (krytyk). Dla każdej klatki dwa obrazy: piękny (PNG) i maska świecenia (tylko
    emisja, reszta czarna) — bloom składa Python (cv2)."""
    BP.nowa_scena(f["fps"])
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 24)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name == "Kontra":
            o.data.energy = 3.5
    _swiat_film(sc, f["tlo_gora"], f["tlo_dol"])
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f["glb"])
    obs = {o.name: o for o in bpy.data.objects if o not in przed and o.type == "MESH"}
    for o in list(bpy.data.objects):
        if o not in przed and o.type != "MESH":
            bpy.data.objects.remove(o)
    # materiały neonu po imporcie: emisja animowana ręcznie (siła z pulsu w każdej klatce)
    neon = {}
    for n, o in obs.items():
        if n.startswith("Swiec_") and o.data.materials:
            mat = material_neon(n + "_FilmNeon", f["neony"][n], sila=f["sila_neonu"])
            o.data.materials[0] = mat
            neon[n] = mat
    tecza = None
    if f.get("pryzmat"):
        # pryzmatyczna obwódka Unique (D-195): emisja o barwie krążącej po tęczy, tylko na krawędziach (fresnel)
        mats = {o.data.materials[0] for n, o in obs.items() if n not in neon and o.data.materials}
        for mat in mats:
            nt = mat.node_tree
            bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
            lw, hsv, rgb, mul = (nt.nodes.new(x) for x in ("ShaderNodeLayerWeight", "ShaderNodeHueSaturation",
                                                           "ShaderNodeRGB", "ShaderNodeMath"))
            lw.inputs["Blend"].default_value = 0.35
            rgb.outputs[0].default_value = (1.0, 0.1, 0.1, 1.0)
            hsv.inputs["Saturation"].default_value = 1.0
            nt.links.new(rgb.outputs[0], hsv.inputs["Color"])
            mul.operation = "POWER"
            nt.links.new(lw.outputs["Facing"], mul.inputs[0])
            mul.inputs[1].default_value = 2.2
            for wej in ("Emission Color", "Emission"):
                if wej in bsdf.inputs:
                    nt.links.new(hsv.outputs["Color"], bsdf.inputs[wej])
                    break
            nt.links.new(mul.outputs[0], bsdf.inputs["Emission Strength"])
            tecza = tecza or []
            tecza.append(hsv)
    zrodlo = {n: o.matrix_world.copy() for n, o in obs.items()}
    orb_c = C3 @ Vector(f["orbita"]["pos"])
    orb_os = (C3 @ Vector(f["orbita"]["os"])).normalized()
    smuga = [C3 @ Vector(p) for p in f["smuga"]]
    mat_w = BP.nowy_material("_Smuga")
    nt = mat_w.node_tree
    for x in list(nt.nodes):
        if x.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(x)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
    em, tr, mix, atr = (nt.nodes.new(t) for t in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader",
                                                  "ShaderNodeAttribute"))
    atr.attribute_name = "Kolor"
    nt.links.new(atr.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.1
    nt.links.new(atr.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for atr_n, wart in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
        if hasattr(mat_w, atr_n):
            try:
                setattr(mat_w, atr_n, wart)
            except Exception:
                pass
    wstega = _wstega("_Smuga", mat_w)
    # gwiezdny pył: małe kule emisji (stała pula, położenia liczone w Pythonie i podane w f["pyl"])
    pyl_mat = material_neon("_Pyl", f["kolor_pylu"], sila=4.0)
    kula = bpy.data.meshes.new("_kula_pylu")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bm.to_mesh(kula)
    bm.free()
    kula.materials.append(pyl_mat)
    pyl = []
    for i in range(f["pyl_n"]):
        o = bpy.data.objects.new("_pyl%02d" % i, kula)
        sc.collection.objects.link(o)
        pyl.append(o)
    # wybuch krytyka: pierścień emisji (torus) skalowany w czasie
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=1.0, segments=48)
    me = bpy.data.meshes.new("_wybuch")
    bm.to_mesh(me)
    bm.free()
    wyb = bpy.data.objects.new("_wybuch", me)
    sc.collection.objects.link(wyb)
    mod = wyb.modifiers.new("Skin", "SKIN")
    wyb.data.materials.append(material_neon("_Wybuch", f["kolor_wybuchu"], sila=6.0))
    for v in wyb.data.skin_vertices[0].data:
        v.radius = (0.025, 0.025)
    del mod
    wszystkie = list(obs.values())
    BP.kamera(sc, f["kamera"], BP.punkty(wszystkie), False, margines=f.get("margines", 1.55), ogniskowa=60.0)
    cam = sc.camera
    cam_loc0, cam_rot0 = cam.location.copy(), cam.rotation_euler.copy()
    pivot = C3 @ Vector(f.get("srodek_kadru", (0, 0, 0)))
    historia = []
    klatki = f["klatki"]
    czarny = BP.nowy_material("_Czarny")
    b = next(x for x in czarny.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.0
    for i, kl in enumerate(klatki):
        # broń: obrót całości wokół chwytu (zamach) i powolny obrót kamery wokół pionu
        M = (C3 @ BP.obrot_dane(kl["bron_rot"]) @ C3T).to_4x4()
        for n, o in obs.items():
            mw = zrodlo[n]
            if n.startswith("Orbita_"):
                R = Matrix.Rotation(math.radians(kl["orbita"] * f["orbita"]["mnoznik"].get(n, 1.0)), 4, orb_os)
                mw = Matrix.Translation(orb_c) @ R @ Matrix.Translation(-orb_c) @ mw
            elif n in f["wir"]:
                R = Matrix.Rotation(math.radians(kl["wir"]), 4, orb_os)
                mw = Matrix.Translation(orb_c) @ R @ Matrix.Translation(-orb_c) @ mw
            o.matrix_world = M @ mw
        for hsv in tecza or []:
            hsv.inputs["Hue"].default_value = (kl["tecza"]) % 1.0
        for n, mat in neon.items():
            bsdf = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Emission Strength"].default_value = f["sila_neonu"] * kl["puls"].get(n, 1.0)
        a, bb = (M @ smuga[0].to_4d()).to_3d(), (M @ smuga[1].to_4d()).to_3d()
        historia.insert(0, (a, bb))
        del historia[f["smuga_dl"]:]
        if kl["smuga"]:
            _ustaw_wstege(wstega, historia, (BP.lin(f["kolor_smugi"][0]), BP.lin(f["kolor_smugi"][1])))
            wstega.hide_render = False
        else:
            wstega.hide_render = True
        for o, p in zip(pyl, kl["pyl"]):
            if p is None:
                o.hide_render = True
            else:
                o.hide_render = False
                o.location = C3 @ Vector(p[:3])                 # pył: położenie w świecie (liczy Python)
                o.scale = (p[3], p[3], p[3])
        if kl.get("wybuch"):
            wyb.hide_render = False
            wyb.location = (M @ orb_c.to_4d()).to_3d()
            wyb.rotation_euler = orb_os.to_track_quat("Z", "Y").to_euler()
            s = kl["wybuch"]
            wyb.scale = (s, s, s)
        else:
            wyb.hide_render = True
        # kamera: obrót wokół pionu przez punkt kadru
        Rk = Matrix.Rotation(math.radians(kl["kamera_kat"]), 4, "Z")
        cam.location = pivot + (Rk @ (cam_loc0 - pivot).to_4d()).to_3d()
        cam.rotation_euler = (Rk.to_3x3() @ cam_rot0.to_matrix()).to_euler()
        bpy.context.view_layer.update()
        BP.renderuj(sc, os.path.join(f["wyj"], "k%04d.png" % i), f["rozmiar"], fmt="PNG")
        # maska świecenia: wszystko, co nie świeci, na czarno; tło czarne
        zapas = {}
        for n, o in obs.items():
            if n not in neon:
                zapas[n] = o.data.materials[0]
                o.data.materials[0] = czarny
        sw = sc.world
        sc.world = None
        BP.renderuj(sc, os.path.join(f["wyj"], "g%04d.png" % i), f["rozmiar_maski"], fmt="PNG")
        sc.world = sw
        for n, m in zapas.items():
            obs[n].data.materials[0] = m
        if i % 20 == 0:
            log("FILM klatka", i, "/", len(klatki))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(argv)
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    wyj = opis["wyj"]
    os.makedirs(wyj, exist_ok=True)
    wynik = {}
    for d in opis.get("bronie", []):
        BP.nowa_scena(30)
        obs = bron(d, wyj)
        glb = os.path.join(wyj, d["id"] + ".glb")
        eksport(obs.values(), glb)
        wynik[d["id"]] = {"glb": glb, "trojkaty": {n: B.trojkaty(o) for n, o in obs.items()},
                          "punkty": {n: punkty_danych(o) for n, o in obs.items()},
                          "ujecia": ujecia(d, list(obs.values()), opis.get("tmp", wyj))}
        log("GLB", glb)
    if opis.get("bronie"):
        with open(os.path.join(opis.get("tmp", wyj), "bronie_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        kot(k)
    if opis.get("film"):
        film(opis["film"])


if __name__ == "__main__":
    main()
