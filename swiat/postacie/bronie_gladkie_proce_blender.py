# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla bronie_gladkie_proce.py: proca = siatka drewna (bryła główna, jak w bronie_gladkie_blender.py) +
OSOBNA SIATKA koszyczka `Guma_Kieszonka` w tym samym GLB; na renderach plansz dochodzi gumka (dwa walce od końców
ramion) — w ataku naciągnięta do lewej łapy kota (zaczep LeftGripAttachment, tak jak Beam do Guma_Naciag w
CieciwaLuku.luau), z koszyczkiem obróconym tak, że jego −Z patrzy od widełek. Gumka i koszyczek NIE są w siatce drewna.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_proce_blender.py -- --opis <opis.json>

Opis jak w bronie_gladkie_blender.py; broń ma dodatkowo "guma" (dane z bronie_gladkie.guma_osobno), kot: "guma", "naciag",
"lapa": {kosc, t} (punkt chwytu wolnej łapy w układzie modelu kota w spoczynku).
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
import bronie_gladkie_blender as GB  # noqa: E402

C3, C3T = BP.C3, BP.C3T
log = GB.log
POUCH = "Guma_Kieszonka"


def liniowy(h):
    return tuple(c ** 2.2 for c in BP.srgb(h))


def walec(nazwa, a, b, r, hexkolor):
    """Gładki walec od punktu a do b (współrzędne świata Blendera) — gumka procy na renderach."""
    v = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=r, radius2=r,
                          depth=max(v.length, 1e-4))
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation((a + b) / 2) @ Vector((0, 0, 1)).rotation_difference(v).to_matrix().to_4x4()
    for p in me.polygons:
        p.use_smooth = True
    mat = BP.nowy_material(nazwa + "_Mat")
    bsdf = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*liniowy(hexkolor), 1.0)
    bsdf.inputs["Roughness"].default_value = 0.5
    me.materials.append(mat)
    return ob


# =========================================================================== siatka broni: drewno + koszyczek
def bron(d, wyj, tmp):
    """Bryła główna (części bez „siatka”) i osobne siatki z pola „siatka” (koszyczek Guma_Kieszonka) — każda z własną
    paletą; obie wchodzą do jednego GLB."""
    dod = {}
    for cz in d["czesci"]:
        if cz.get("siatka"):
            dod.setdefault(cz["siatka"], []).append(cz)
    glowne = [cz for cz in d["czesci"] if not cz.get("siatka")]
    ob = GB.bron(dict(d, czesci=glowne), wyj)
    pomoc = []
    for nazwa, lst in dod.items():
        o2 = GB.bron({"id": d["id"] + "__" + nazwa, "paleta": d["paleta"], "budzet": 4000, "czesci": lst,
                      "zaczep": d.get("zaczep")}, tmp)
        o2.name = o2.data.name = nazwa
        pomoc.append(o2)
    return ob, pomoc


def eksport(obs, sciezka):
    BP.zaznacz(obs)
    bpy.ops.export_scene.gltf(filepath=sciezka, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_animations=False, export_materials="EXPORT",
                              export_normals=True)


def gumy_w_ukladzie_broni(d):
    """Gumka na renderach samej broni: dwa walce od końców ramion do środka koszyczka (układ danych → Blender)."""
    g = d.get("guma")
    if not g:
        return []
    r = max(0.025, float(g.get("promien") or 0.0))
    s = C3 @ Vector(g["srodek"])
    return [walec(d["id"] + "_guma_" + n, C3 @ Vector(g[n]), s, r, g["kolor"]) for n in ("gora", "dol")]


def ujecia(d, ob, extra, wyj, rozmiar=900):
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    mw0 = ob.matrix_world.copy()
    for e in extra:                                   # koszyczek i gumka obracają się z bronią
        e.parent = ob
        e.matrix_parent_inverse = ob.matrix_world.inverted()
    pliki = []
    for u in d["ujecia"]:
        ob.matrix_world = (C3 @ BP.obrot_dane(u["obrot"]) @ C3T).to_4x4() @ mw0
        bpy.context.view_layer.update()
        BP.kamera(sc, u.get("kamera", (0.0, 0.08, 1.0)), BP.punkty([ob] + extra), u.get("orto", False), margines=1.08,
                  ogniskowa=85.0)
        p = os.path.join(wyj, "%s_%s.png" % (d["id"], u["nazwa"]))
        BP.renderuj(sc, p, u.get("rozmiar", rozmiar), przezroczyste=True, fmt="PNG")
        pliki.append(p)
    ob.matrix_world = mw0
    bpy.context.view_layer.update()
    return pliki


# =========================================================================== kot z procą
def skin(arm, kosc):
    """Macierz świata, którą kość `kosc` w tej pozie przesuwa punkt z pozy spoczynkowej (to samo robi modyfikator
    Armature dla siatki przypiętej do kości)."""
    pb = arm.pose.bones[kosc]
    return arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted()


def kot(k, glb):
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
    bpy.ops.import_scene.gltf(filepath=glb)
    nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
    kosz = next((o for o in nowe if o.name.startswith(POUCH)), None)
    w = next(o for o in nowe if o is not kosz)
    for o in bpy.data.objects:
        if o not in przed and o is not w and o is not kosz:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    mw, mw_k = w.matrix_world.copy(), (kosz.matrix_world.copy() if kosz else None)
    w.parent = None
    M = (C3 @ Matrix(k["R0"]) @ C3T).to_4x4()
    Tw = Matrix.Translation(C3 @ Vector(k["t0"])) @ M            # układ danych broni (przez C3) → świat w spoczynku
    w.matrix_world = Tw @ mw
    BP.przypnij(w, m["arm"], k["kosc"])
    w.matrix_parent_inverse = Matrix.Identity(4)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    bpy.context.view_layer.update()
    arm = m["arm"]
    S_bron = skin(arm, k["kosc"])
    ekstra = []
    g = k.get("guma")
    if g:
        tl = S_bron @ (Tw @ (C3 @ Vector(g["gora"])))
        tp = S_bron @ (Tw @ (C3 @ Vector(g["dol"])))
        s_poz = S_bron @ (Tw @ (C3 @ Vector(g["srodek"])))
        koniec = s_poz
        if k.get("naciag"):
            koniec = skin(arm, k["lapa"]["kosc"]) @ (C3 @ Vector(k["lapa"]["t"]))
        if kosz:
            if k.get("naciag"):
                widly = (tl + tp) / 2
                kier = (koniec - widly).normalized()
                przod = S_bron.to_3x3() @ (Tw.to_3x3() @ (C3.to_3x3() @ Vector((0, 0, -1))))
                Rq = przod.normalized().rotation_difference(kier).to_matrix().to_4x4()
                kosz.matrix_world = (Matrix.Translation(koniec) @ Rq @ Matrix.Translation(-s_poz) @ S_bron @
                                     (Tw @ mw_k))
            else:
                kosz.matrix_world = S_bron @ (Tw @ mw_k)
            ekstra.append(kosz)
        r = max(0.025, float(g.get("promien") or 0.0))
        ekstra += [walec("guma_l", tl, koniec, r, g["kolor"]), walec("guma_p", tp, koniec, r, g["kolor"])]
    elif kosz:
        kosz.matrix_world = S_bron @ (Tw @ mw_k)
        ekstra.append(kosz)
    bpy.context.view_layer.update()
    model = m["render"] + [w] + ekstra
    sk = BP.skrzynka(model)
    roz = max(BP.wymiary(sk))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.1, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
    log("KOT", k["wyj"])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(argv)
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    wyj = opis["wyj"]
    tmp = opis.get("tmp", wyj)
    os.makedirs(wyj, exist_ok=True)
    wynik = {}
    for d in opis.get("bronie", []):
        BP.nowa_scena(30)
        ob, pomoc = bron(d, wyj, tmp)
        glb = os.path.join(wyj, d["id"] + ".glb")
        eksport([ob] + pomoc, glb)
        extra = pomoc + gumy_w_ukladzie_broni(d)
        wynik[d["id"]] = {"glb": glb, "trojkaty": GB.trojkaty(ob), "punkty": GB.punkty_danych(ob),
                          "trojkaty_kosz": sum(GB.trojkaty(o) for o in pomoc), "ujecia": ujecia(d, ob, extra, tmp)}
        log("GLB", glb, "siatki:", [ob.name] + [o.name for o in pomoc])
    if opis.get("bronie"):
        with open(os.path.join(tmp, "bronie_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        kot(k, k["glb"])


if __name__ == "__main__":
    main()
