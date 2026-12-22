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


def _macierz_ruchu(r, t, bieg=0.0, fi=None):
    """Ruch części w chwili t w układzie danych (świat kota w spoczynku) — wzór jak zbroje_gladkie.macierz_ruchu.
    bieg = prędkość kota 0–1 (ruch zależny od biegu); fi = narastająca faza kołysania (film), None = t / okres."""
    kat = math.radians(r.get("predkosc", 0.0)) * t
    amp0, okres0 = r.get("kat", 0.0), r.get("okres", 2.5)
    amp = amp0 + (r.get("bieg_kat", amp0) - amp0) * bieg
    okres = okres0 + (r.get("bieg_okres", okres0) - okres0) * bieg
    if amp:
        kat += math.radians(amp) * math.sin(2 * math.pi * ((t / okres if fi is None else fi) + r.get("faza", 0.0)))
    kat += math.radians(r.get("odchyl", 0.0)) * bieg
    p = Vector(r["punkt"])
    M = Matrix.Translation(p) @ Matrix.Rotation(kat, 4, Vector(r["os"]).normalized()) @ Matrix.Translation(-p)
    if r.get("unos"):
        M = Matrix.Translation(Vector(r["unos"]) * math.sin(2 * math.pi * t / r.get("unos_okres", 2.5))) @ M
    return M


def _rusz_czesci(ruchome, t, bieg=0.0, stan=None, dt=0.0):
    """Części ruchome w chwili t: obrót w pozie spoczynku (macierz obiektu działa przed modyfikatorem Armature,
    więc część idzie dalej za swoją kością)."""
    C4 = C3.to_4x4()
    C4T = C3T.to_4x4()
    opisy = {(z, n): r for _o, _b, r, z, n in ruchome}
    fazy = {}
    if stan is not None:                 # film: faza narasta z okresem zależnym od biegu (bez skoków przy zmianie)
        for klucz, r in opisy.items():
            o0 = r.get("okres", 2.5)
            stan[klucz] = stan.get(klucz, 0.0) + dt / (o0 + (r.get("bieg_okres", o0) - o0) * bieg)
        fazy = stan
    for o, baza, r, z, n in ruchome:
        M, ile = _macierz_ruchu(r, t, bieg, fazy.get((z, n))), 0
        while r.get("rodzic") and (z, r["rodzic"]) in opisy and ile < 5:
            klucz = (z, r["rodzic"])
            r = opisy[klucz]
            M = _macierz_ruchu(r, t, bieg, fazy.get(klucz)) @ M
            ile += 1
        o.matrix_world = C4 @ M @ C4T @ baza


def _zloz_kota(k):
    """Kot rasy w zbroi (wszystkie GLB): siatki przypięte do kości w pozie spoczynku. Zwraca (model, siatki zbroi);
    części ruchome (pole „ruch” siatki) zapisuje w k["_ruchome"] jako (obiekt, macierz wyjściowa, ruch, nr, nazwa)."""
    k["_ruchome"] = []
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    m = BP.zbuduj_postac(d, k["tmp"])
    zbroja = []
    for nr, z in enumerate(k["zbroje"]):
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
                    # kopia dziedziczy przypięcie pierwowzoru do kości Left… (grupa wierzchołków i modyfikator):
                    # bez czyszczenia siatka szła za średnią obu kości i prawa strona „wisiała” w ruchu
                    o.vertex_groups.clear()
                    for mod in list(o.modifiers):
                        o.modifiers.remove(mod)
                o.matrix_world = Matrix.Translation(C3 @ t) @ M @ mw
                bpy.context.view_layer.update()
                BP.przypnij(o, m["arm"], kosc)
                o.matrix_parent_inverse = Matrix.Identity(4)
                zbroja.append(o)
                if i == 0 and opis.get("ruch"):
                    bpy.context.view_layer.update()
                    k["_ruchome"].append((o, o.matrix_world.copy(), opis["ruch"], nr, nazwa))
    for z in k.get("przedmioty", ()):                 # broń i tarcza w łapach (kot_w_komplecie.py, Karol 22.12.2026)
        zbroja += _w_lapie(m, z)
    return m, zbroja


def _w_lapie(m, z):
    """Broń albo tarcza z GLB w ramce chwytu (R0, t0 — układ modelu kota w spoczynku) na kości `kosc`; łuk dostaje
    cięciwę (walec gora–dol) z pola „cieciwa”, bo w grze rysują ją Beamy, a w GLB jej nie ma."""
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=z["glb"])
    nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
    for o in list(bpy.data.objects):
        if o not in przed and o not in nowe:
            for d in o.children:
                mw = d.matrix_world.copy()
                d.parent = None
                d.matrix_world = mw
            bpy.data.objects.remove(o)
    c = z.get("cieciwa")
    if c:
        a, b = C3 @ Vector(c["gora"]), C3 @ Vector(c["dol"])
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=max(0.008, c.get("promien", 0.01)), depth=(b - a).length,
                                            location=(a + b) / 2, rotation=(b - a).to_track_quat("Z", "Y").to_euler())
        o = bpy.context.object
        mat = bpy.data.materials.new("Cieciwa")
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        rgb = [int(c.get("kolor", "E8E0CC")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
        bsdf.inputs["Base Color"].default_value = [v ** 2.2 for v in rgb] + [1.0]
        o.data.materials.append(mat)
        nowe.append(o)
    bpy.context.view_layer.update()
    M = Matrix.Translation(C3 @ Vector(z["t0"])) @ (C3 @ Matrix(z["R0"]) @ C3.transposed()).to_4x4()
    for w in nowe:
        mw = w.matrix_world.copy()
        w.parent = None
        w.matrix_world = M @ mw
        bpy.context.view_layer.update()
        BP.przypnij(w, m["arm"], z["kosc"])
        w.matrix_parent_inverse = Matrix.Identity(4)
    return nowe


def kot(k):
    """Kot rasy w zbroi w jednej klatce klipu."""
    m, zbroja = _zloz_kota(k)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    if k.get("chwila_ruchu") is not None:
        _rusz_czesci(k["_ruchome"], float(k["chwila_ruchu"]))
    bpy.context.view_layer.update()
    model = m["render"] + zbroja
    roz = max(BP.wymiary(BP.skrzynka(model)))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.08, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
    log("KOT", k["wyj"])


def _gniazda_swiecenia():
    """[(gniazdo siły świecenia, wartość wyjściowa)] materiałów części Swiec_* (po imporcie GLB)."""
    wynik = []
    for mat in bpy.data.materials:
        if "_Neon" not in mat.name or not mat.use_nodes:
            continue
        for n in mat.node_tree.nodes:
            g = None
            if n.type == "BSDF_PRINCIPLED":
                g = n.inputs.get("Emission Strength")
            elif n.type == "EMISSION":
                g = n.inputs.get("Strength")
            if g is not None:
                wynik.append((g, float(g.default_value) or 1.0))
    return wynik


def _luk(nazwa, arm, kosc, kolor):
    """Łuk elektryczny do podglądu (w grze: Beam klienta efektów): cienka rurka z siatki (8 pierścieni po 4
    wierzchołki) przypięta do kości; położenia wierzchołków w pozie spoczynku zmienia co klatkę `_ustaw_luk`."""
    me = bpy.data.meshes.new(nazwa)
    sciany = [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i)
              for j in range(7) for i in range(4)]
    me.from_pydata([(0.0, 0.0, 0.001 * i) for i in range(32)], [], sciany)
    me.materials.append(U.material_neon(nazwa + "_mat", kolor, sila=7.0))
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    BP.przypnij(ob, arm, kosc)
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return ob


def _ustaw_luk(ob, a, b, rozrzut, rnd, r=0.028):
    os_ = (b - a).normalized()
    u = os_.cross(Vector((0.3, 0.5, 0.8))).normalized()
    v = os_.cross(u)
    for j in range(8):
        t = j / 7.0
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * rozrzut * math.sin(math.pi * t)
        q = a.lerp(b, t) + d
        for i, w in enumerate((u, v, -u, -v)):
            ob.data.vertices[j * 4 + i].co = q + w * r
    ob.data.update()


def film(k):
    """Klatki filmu: kot w zbroi w kolejnych klipach, stała kamera. Podgląd efektów Unique: puls części świecących
    (jak klient efektów) i migające łuki między zaczepami Efekt_Luk*. Cząsteczki i obwódkę gra dopiero Roblox."""
    import random
    m, zbroja = _zloz_kota(k)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, int(k.get("probki", 16)))
    BP.ustaw_akcje(m["arm"], m["akcje"][k["sekwencja"][0][0]])
    sc.frame_set(0)
    bpy.context.view_layer.update()
    model = m["render"] + zbroja
    roz = max(BP.wymiary(BP.skrzynka(model)))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=k.get("margines", 1.3),
              ogniskowa=BP.OGNISKOWA)
    gniazda = _gniazda_swiecenia()
    luki = []
    for i, l in enumerate(k.get("luki", [])):
        ob = _luk("Luk%d" % i, m["arm"], l["kosc"], l.get("kolor", "DDF7FF"))
        luki.append((ob, C3 @ Vector(l["p0"]), C3 @ Vector(l["p1"]), float(l.get("rozrzut", 0.14))))
    fps, nr = float(k.get("fps", 15)), 0
    bieg, stan_ruchu = 0.0, {}
    for klip, f0, f1, krok in k["sekwencja"]:
        BP.ustaw_akcje(m["arm"], m["akcje"][klip])
        f = float(f0)
        while f <= f1 + 1e-6:
            sc.frame_set(int(f), subframe=f - int(f))
            t = nr / fps
            cel = 1.0 if klip in ("chod", "bieg") else 0.0     # jak w grze: prędkość kota wygładzona
            bieg += (cel - bieg) * min(1.0, 6.0 / fps)
            _rusz_czesci(k["_ruchome"], t, bieg, stan_ruchu, 1.0 / fps)
            for g, baza in gniazda:
                g.default_value = baza * (1.0 + 0.75 * math.sin(2 * math.pi * t / 1.1))
            rnd = random.Random(1000 + nr)
            for ob, a, b, roz_l in luki:
                ob.hide_render = rnd.random() > 0.62
                _ustaw_luk(ob, a, b, roz_l, rnd)
            bpy.context.view_layer.update()
            BP.renderuj(sc, os.path.join(k["wyj"], "klatka_%04d.jpg" % nr), k.get("rozmiar", 540))
            nr += 1
            f += krok
    log("FILM", k["wyj"], nr, "klatek")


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
    for k in opis.get("filmy", []):
        film(k)


if __name__ == "__main__":
    main()
