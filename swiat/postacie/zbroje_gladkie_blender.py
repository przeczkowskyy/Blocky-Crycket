# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla swiat/postacie/zbroje_gladkie.py: zbroja kota z gładkich siatek przypiętych do kości.
Status: propozycja (pilot — Smoczy Rycerz Burzy, 3.12.2026).

    blender -b --factory-startup --python-exit-code 1 --python zbroje_gladkie_blender.py -- --opis <opis.json>

Części jak w bronie_gladkie_blender.py (loft / obrot / kule / klin) w układzie danych ŚWIATA kota w spoczynku (studa,
+X lewa strona kota, +Y góra, +Z przód). Każda część ma pole "siatka" (nazwa siatki w GLB).
Przedmiot: {id, paleta, siatki {nazwa: {kosc, srodek [x, y, z] (środek klocka kości w świecie), budzet, neon?,
            para? ("x" — ta sama siatka na kości Right…, "y180" — obrócona o 180° wokół Y)}}, czesci, ujecia}.
Wynik: <id>.glb (siatki w układzie kości: (0, 0, 0) = środek klocka kości), <id>_siatki.json (wierzchołki i trójkąty
do kontroli przenikania), rendery części i kota w zbroi.
Opis: {"wyj", "tmp", "zbroje": [przedmiot…], "koty": [{plik_pakietu, id_modelu, zbroje [{glb, siatki}], klip, klatka,
       kierunek, wyj, rozmiar}]}.
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as BP  # noqa: E402
import bronie_gladkie_blender as B  # noqa: E402
import bronie_gladkie_unique_blender as U  # noqa: E402

C3, C3T = BP.C3, BP.C3T


def log(*a):
    print("GLADKIE |", *a, flush=True)


def druga_kosc(kosc):
    return "Right" + kosc[4:] if kosc.startswith("Left") else kosc


def przedmiot(d, wyj):
    """{nazwa: obiekt} — siatki przedmiotu w układzie kości (wierzchołki względem środka klocka kości)."""
    pal = B.Paleta(d["paleta"])
    mat = U.material_palety(pal, d["id"], wyj)
    wynik = {}
    for nazwa, opis in d["siatki"].items():
        czesci = [cz for cz in d["czesci"] if cz.get("siatka") == nazwa]
        if not czesci:
            continue
        ob = U.siatka_grupy(nazwa, czesci, pal, int(opis.get("budzet", 3000)))
        ob.data.materials.append(U.material_neon(d["id"] + "_" + nazwa + "_Neon", opis["neon"], sila=0.9)
                                 if opis.get("neon") else mat)
        ob.data.transform(Matrix.Translation(-(C3 @ Vector(opis["srodek"]))))
        ob.data.update()
        ob["roblox_czesc"] = nazwa
        wynik[nazwa] = ob
    return wynik


def dane_siatki(ob):
    me = ob.data
    me.calc_loop_triangles()
    return {"v": [[round(c, 4) for c in (C3T @ v.co)] for v in me.vertices],
            "f": [list(t.vertices) for t in me.loop_triangles]}


def rozstaw(d, obs):
    """Siatki na swoich miejscach w świecie (do renderu części): zwraca listę obiektów razem z kopiami par."""
    wszystkie = []
    for nazwa, ob in obs.items():
        opis = d["siatki"][nazwa]
        s = Vector(opis["srodek"])
        ob.matrix_world = Matrix.Translation(C3 @ s)
        wszystkie.append(ob)
        if opis.get("para"):
            k = ob.copy()
            bpy.context.scene.collection.objects.link(k)
            M = Matrix.Rotation(math.pi, 4, "Z") if opis["para"] == "y180" else Matrix.Identity(4)
            k.matrix_world = Matrix.Translation(C3 @ Vector((-s.x, s.y, s.z))) @ M
            wszystkie.append(k)
    bpy.context.view_layer.update()
    return wszystkie


def ujecia(d, obiekty, wyj, rozmiar=760):
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    pliki = []
    for u in d.get("ujecia", []):
        BP.kamera(sc, u["kamera"], BP.punkty(obiekty), False, margines=1.1, ogniskowa=85.0)
        p = os.path.join(wyj, "%s_%s.png" % (d["id"], u["nazwa"]))
        BP.renderuj(sc, p, u.get("rozmiar", rozmiar), przezroczyste=True, fmt="PNG")
        pliki.append(p)
    return pliki


def kot(k):
    """Kot rasy w zbroi (wszystkie GLB) w klatce klipu: siatki przypięte do kości w pozie spoczynku."""
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    m = BP.zbuduj_postac(d, k["tmp"])
    zbroja = []
    for z in k["zbroje"]:
        przed = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=z["glb"])
        nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
        for o in bpy.data.objects:
            if o not in przed and o not in nowe:
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        for w in nowe:
            nazwa = w.name.split(".")[0]
            opis = z["siatki"][nazwa]
            mw = w.matrix_world.copy()
            w.parent = None
            s = Vector(opis["srodek"])
            miejsca = [(opis["kosc"], s, Matrix.Identity(4))]
            if opis.get("para"):
                M = Matrix.Rotation(math.pi, 4, "Z") if opis["para"] == "y180" else Matrix.Identity(4)
                miejsca.append((druga_kosc(opis["kosc"]), Vector((-s.x, s.y, s.z)), M))
            for i, (kosc, t, M) in enumerate(miejsca):
                o = w if i == 0 else w.copy()
                if i:
                    o.data = w.data.copy()
                    bpy.context.scene.collection.objects.link(o)
                o.matrix_world = Matrix.Translation(C3 @ t) @ M @ mw
                bpy.context.view_layer.update()
                BP.przypnij(o, m["arm"], kosc)
                o.matrix_parent_inverse = Matrix.Identity(4)
                zbroja.append(o)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    bpy.context.view_layer.update()
    model = m["render"] + zbroja
    roz = max(BP.wymiary(BP.skrzynka(model)))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.08, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
    log("KOT", k["wyj"])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(argv)
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    wyj, tmp = opis["wyj"], opis.get("tmp", opis["wyj"])
    os.makedirs(wyj, exist_ok=True)
    wynik = {}
    for d in opis.get("zbroje", []):
        BP.nowa_scena(30)
        obs = przedmiot(d, wyj)
        glb = os.path.join(wyj, d["id"] + ".glb")
        U.eksport(list(obs.values()), glb)
        siatki = {n: dict(dane_siatki(o), trojkaty=B.trojkaty(o)) for n, o in obs.items()}
        with open(os.path.join(wyj, d["id"] + "_siatki.json"), "w", encoding="utf-8") as f:
            json.dump(siatki, f)
        wszystkie = rozstaw(d, obs)
        wynik[d["id"]] = {"glb": glb, "trojkaty": {n: s["trojkaty"] for n, s in siatki.items()},
                          "ujecia": ujecia(d, wszystkie, tmp)}
        log("GLB", glb, sum(s["trojkaty"] for s in siatki.values()), "trójkątów")
    if opis.get("zbroje"):
        with open(os.path.join(tmp, "zbroje_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        kot(k)


if __name__ == "__main__":
    main()
