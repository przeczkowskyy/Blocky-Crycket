# -*- coding: utf-8 -*-
"""Blender (w tle) dla swiat/postacie/koty_ras_v3.py: gładki kot rasy na kościach Kota-Maga, cień w zagłębieniach,
GLB i rendery — goły i w zbrojach. Status: propozycja.

Opis: {"cialo": json {siatka: {kosc, V, F, T (jasność), U (kolumna koloru)}}, "tekstura": png, "glb": plik,
       "koty": [{nowy, plik_pakietu, id_modelu, zbroje, ukrywa, zakrywa, uszy, klip, klatka, kierunek, wyj, …}]}
Zasady chowania pod zbroją takie jak w grze: „zakrywa” = całe kości, „ukrywa” = wzorce nazw na głowie, „uszy” =
osłony z kopii uszu ×1,16 w kolorze nakrycia.
"""
import argparse
import json
import math
import os
import re
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as BP  # noqa: E402
import bronie_gladkie_unique_blender as U  # noqa: E402
import zbroje_gladkie_blender as G  # noqa: E402

C3 = BP.C3


def log(*a):
    print("GLADKIE |", *a, flush=True)


def cien(dane, probki=28, zasieg=0.5, sila=0.24):
    """Zasłonięcie wierzchołków przez całe ciało (promienie po półkuli) → odejmowane od jasności T."""
    Vs, Fs, o = [], [], 0
    for s in dane.values():
        Vs += [Vector(v) for v in s["V"]]
        Fs += [[i + o for i in f] for f in s["F"]]
        o += len(s["V"])
    drzewo = BVHTree.FromPolygons(Vs, Fs)
    kier = []
    for i in range(probki):
        z = 1 - (i + 0.5) / probki
        r, f = math.sqrt(1 - z * z), i * 2.399963
        kier.append(Vector((r * math.cos(f), r * math.sin(f), z)))
    for s in dane.values():
        V = [Vector(v) for v in s["V"]]
        N = [Vector((0, 0, 0)) for _ in V]
        for a, b, c in s["F"]:
            n = (V[b] - V[a]).cross(V[c] - V[a])
            N[a] += n
            N[b] += n
            N[c] += n
        T = []
        for v, n, t in zip(V, N, s["T"]):
            if n.length < 1e-9:
                T.append(0.0)
                continue
            n = n.normalized()
            q = n.to_track_quat("Z", "Y")
            zas = 0.0
            for k in kier:
                _p, _n, _i, d = drzewo.ray_cast(v + n * 0.012, q @ k, zasieg)
                if d is not None:
                    zas += (1.0 - d / zasieg) * k.z
            T.append(sila * zas / (probki * 0.5) * 1.5)
        for _ in range(3):                                  # wygładzenie cienia po sąsiadach (bez plam na policzkach)
            sm, ile = [0.0] * len(V), [0] * len(V)
            for f in s["F"]:
                for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                    sm[a] += T[b]
                    sm[b] += T[a]
                    ile[a] += 1
                    ile[b] += 1
            T = [0.4 * c + 0.6 * x / n if n else c for c, x, n in zip(T, sm, ile)]
        s["T"] = [max(0.0, min(1.0, t - c)) for t, c in zip(s["T"], T)]


def material(png):
    img = bpy.data.images.load(png, check_existing=True)
    mat = BP.nowy_material("KotV3")
    nt = mat.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image, tx.interpolation = img, "Linear"
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    mat.use_backface_culling = True                         # jak w Roblox: tył ściany niewidoczny, więc dziurę widać w renderze
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    return mat


def siatka(nazwa, s, mat):
    me = bpy.data.meshes.new(nazwa)
    me.from_pydata([C3 @ Vector(v) for v in s["V"]], [], s["F"])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    uv = me.uv_layers.new(name="UVMap").data
    for lp in me.loops:
        uv[lp.index].uv = (s["U"][lp.vertex_index], 0.004 + 0.992 * s["T"][lp.vertex_index])
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name="obrys")                 # kontur tylko na bryłach, nie na płatkach oczu i pyszczka
    for i, o in enumerate(s["O"]):
        if o:
            vg.add([i], float(o), "REPLACE")
    return ob


def _mat_koloru(hexk):
    m = BP.material_prosty("Oslona_" + hexk, hexk, 0.78)
    m.use_backface_culling = True
    return m


def nowe_cialo(m, k, dane, png):
    mat = material(png)
    wyn = []
    for klucz, s in dane.items():
        nazwa, kosc = klucz.split("|")[0], s["kosc"]
        if kosc in k.get("zakrywa", ()) or (kosc == "Head" and any(re.match(w, nazwa) for w in k.get("ukrywa", ()))):
            continue
        ucho = kosc in ("LeftEar", "RightEar") and k.get("uszy")
        if ucho and "kepka" in nazwa.lower():
            continue
        ob = siatka(klucz, s, mat)
        if ucho:
            wsz = [v for kl, q in dane.items() if q["kosc"] == kosc and "kepka" not in kl.lower() for v in q["V"]]
            sr = C3 @ Vector([(min(v[i] for v in wsz) + max(v[i] for v in wsz)) / 2 for i in range(3)])
            for v in ob.data.vertices:
                v.co = sr + (v.co - sr) * 1.16
            u = k["uszy"]
            ob.data.materials[0] = _mat_koloru(u.get("srodek", u["kolor"]) if "srodek" in nazwa else u["kolor"])
        bpy.context.view_layer.update()
        BP.przypnij(ob, m["arm"], kosc)
        wyn.append(ob)
    return wyn


def _scena(k, dane, png):
    m, zbroja = G._zloz_kota(k)
    if k["nowy"]:
        for o in list(m["render"]):
            bpy.data.objects.remove(o)
        m["render"] = nowe_cialo(m, k, dane, png)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, int(k.get("probki", 48)))
    sc.view_settings.exposure = 0.0                       # jasno jak w grze — tak samo stary i nowy kot
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    sc.frame_set(int(k["klatka"]))
    bpy.context.view_layer.update()
    # ten sam kadr dla starego i nowego kota: stałe punkty obwiedni zamiast obrysu modelu
    if k.get("blisko"):
        pts = [Vector(C3 @ Vector((x, y, z))) for x in (-0.92, 0.92) for y in (1.95, 3.5) for z in (-0.2, 0.8)]
    else:
        pts = [Vector(C3 @ Vector((x, y, z))) for x in (-1.45, 1.45) for y in (0.0, 4.45) for z in (-1.1, 0.8)]
    BP.dodaj_obrys(m["render"], 0.026 if not k.get("blisko") else 0.018)
    for mt in bpy.data.materials:                           # otoczka konturu nie zasłania słońca (w grze kontur to Highlight)
        if mt.name.startswith("_Obrys"):
            mt.use_backface_culling_shadow = True
    for ob in m["render"] + zbroja:
        for mod in ob.modifiers:
            if mod.type == "SOLIDIFY" and (k["nowy"] or ob in zbroja):
                mod.use_even_offset = False
                if "obrys" in ob.vertex_groups:
                    mod.vertex_group, mod.thickness_vertex_group = "obrys", 0.0
    BP.podloze(24).location.z = k.get("podloga", 0.0)
    BP.kamera(sc, k["kierunek"], pts, False, margines=k.get("margines", 1.04), ogniskowa=BP.OGNISKOWA)
    return sc


def kot(k, dane, png):
    sc = _scena(k, dane, png)
    if k.get("klatki"):                                     # film: kolejne klatki klipu do katalogu k["wyj"]
        r = sc.render
        r.resolution_x = r.resolution_y = int(k["rozmiar"])
        r.image_settings.file_format, r.filepath = "JPEG", os.path.join(k["wyj"], "k_####")
        sc.frame_start, sc.frame_end = 0, int(k["klatki"]) - 1
        bpy.ops.render.render(animation=True)
    else:
        BP.renderuj(sc, k["wyj"], k["rozmiar"], fmt="PNG")
    log("KOT", os.path.basename(k["wyj"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    with open(opis["cialo"], encoding="utf-8") as f:
        dane = json.load(f)
    BP.nowa_scena(30)
    cien(dane)
    mat = material(opis["tekstura"])
    obs = [siatka(kl.replace("|", "_"), s, mat) for kl, s in dane.items()]
    U.eksport(obs, opis["glb"])
    log("GLB", opis["glb"], sum(len(s["F"]) for s in dane.values()), "trójkątów")
    for k in opis["koty"]:
        kot(k, dane, opis["tekstura"])


if __name__ == "__main__":
    main()
