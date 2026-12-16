# -*- coding: utf-8 -*-
"""Strona Blendera dla render.py: rzędy i portrety na trawie, pozy z klipów, kontrola przenikania."""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pustynia_potwory"))
import blender_gladkie as bg  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

bp = bg.bp
TRAWA = "4A9C39"                                               # w tym świetle wychodzi jak płyta trawy 5FBE49 z swiat/las_pas/krotki/czesci.json
SCHOWANE = ("Zarod", "K1", "K2", "K3", "K4", "K5", "Zgasly", "Blask", "Krysztal", "Powieki", "Ocz", "Usta", "Policzki", "Kula", "Plusk", "Lisc", "Grzybek",
            "Bok", "Przod", "Tyl", "Kropla")


def skrz(pts):
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def poza(m, klip, klatka):
    sc = bpy.context.scene
    if klip and klip in m["akcje"]:
        bp.ustaw_akcje(m["arm"], m["akcje"][klip])
        sc.frame_set(int(klatka))
        m["arm"].animation_data.action = None                  # poza zostaje, następne ujęcia jej nie ruszą
    elif m["arm"].animation_data:
        bp.ustaw_akcje(m["arm"], None)


def kam(sc, kier, pts, W, H, margines, skala=None):
    d = (bp.C3 @ Vector(kier)).normalized()
    pr = (-d).cross(Vector((0, 0, 1))).normalized()
    g = pr.cross(-d).normalized()
    X, Y, Z = [p.dot(pr) for p in pts], [p.dot(g) for p in pts], [p.dot(d) for p in pts]
    c = bpy.data.objects.get("Kam")
    if c is None:
        c = bpy.data.objects.new("Kam", bpy.data.cameras.new("Kam"))
        sc.collection.objects.link(c)
    c.data.type, c.data.sensor_fit, c.data.clip_end = "ORTHO", "HORIZONTAL", 2000
    c.data.ortho_scale = skala or max(max(X) - min(X), (max(Y) - min(Y)) * W / H) * margines
    c.location = pr * (min(X) + max(X)) / 2 + g * (min(Y) + max(Y)) / 2 + d * (max(Z) + 60)
    c.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    return c, pr, g


def kontrola(n, stary, nowy, dane):
    """Które kości (nie sąsiednie) wchodzą w siebie w klipach nowego modelu częściej niż w obecnym i co schodzi pod ziemię."""
    rodzic = {k["n"]: k["rodzic"] for k in dane["kosci"]}
    wyn = []
    for m in (stary, nowy):
        s = {}
        for ob in m["cialo"]:
            k = ob["roblox_czesc"]
            if not k.startswith(SCHOWANE):
                s[k] = ([v.co.copy() for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
        drz = {k: BVHTree.FromPolygons(v, f) for k, (v, f) in s.items()}
        pary = [(a, b) for i, a in enumerate(s) for b in list(s)[i + 1:] if rodzic[a] != b and rodzic[b] != a and rodzic[a] != rodzic[b]]
        licz, dno = {}, {}
        for kl in dane["klipy"]:
            bp.ustaw_akcje(m["arm"], m["akcje"][kl["n"]])
            for f in range(0, kl["dlugosc"] + 1, 2):
                bpy.context.scene.frame_set(f)
                M = {k: m["arm"].pose.bones[k].matrix @ m["arm"].data.bones[k].matrix_local.inverted() for k in s}
                for k, (v, _) in s.items():
                    z = min((M[k] @ q).z for q in v)
                    if z < dno.get(kl["n"], (0, ""))[0]:
                        dno[kl["n"]] = (round(z, 2), k, f)
                for a, b in pary:
                    T = M[b].inverted() @ M[a]
                    t = BVHTree.FromPolygons([T @ q for q in s[a][0]], s[a][1])
                    if t.overlap(drz[b]):
                        licz.setdefault((a, b), {}).setdefault(kl["n"], []).append(f)
        bp.ustaw_akcje(m["arm"], None)
        wyn.append((licz, dno))
    (ls, ds), (ln, dn) = wyn
    print("R | KONTROLA", n, "dno stary", ds)
    print("R |   dno nowy", dn)
    for pa, kl in sorted(ln.items()):
        roz = {k: "%d/%d" % (len(v), len(ls.get(pa, {}).get(k, []))) for k, v in kl.items() if len(v) > len(ls.get(pa, {}).get(k, [])) + 1}
        if roz:
            print("R |   ", "–".join(pa), "klatki nowy/stary:", roz)


def main():
    pj, tmp = sys.argv[sys.argv.index("--") + 1:][:2]
    zad = json.load(open(pj, encoding="utf-8"))
    sc = bp.nowa_scena(30)
    M, tri, obrysy = {}, {}, []
    for n, d in zad["modele"].items():
        m = bp.zbuduj_postac(d, os.path.join(tmp, "tex"))
        poza(m, *(d.get("poza_renderu") or (None, 0)))
        bpy.context.view_layer.update()
        a, b = skrz(bp.punkty(m["render"]))
        tri[n] = {"trojkaty": sum(bp.trojkaty(o) for o in m["render"]), "kosci": len(d["kosci"]), "wys": round(b.z, 2), "szer": round(b.x - a.x, 2), "dl": round(b.y - a.y, 2)}
        print("R |", n, tri[n])
        if d.get("gladki"):
            print("R |    ", sorted(bg.LICZNIK.items(), key=lambda x: -x[1])[:int(zad.get("ile", 8))])
        bg.LICZNIK.clear()
        m["dane"] = d
        M[n] = m
    for n in zad.get("kontrola", []):
        kontrola(n, M["stary:" + n], M[n], zad["modele"][n])
    json.dump(tri, open(os.path.join(tmp, "liczby.json"), "w"))
    bp.TLO, bp.TLO_GORA, bp.TLO_DOL, bp.PODLOZE = "CFE6F2", "9CCFF0", "8FC46A", TRAWA
    bp.przygotuj_render(sc, 24)
    for o in sc.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.8
    ziemia = bp.podloze(600.0)
    uj = list(zad["ujecia"])
    for n in zad.get("kontrast", []):                          # bez obrysu: obraz na trawie i sama maska
        for k in ("stary:" + n, n):
            for t in ("obraz", "maska"):
                uj.append({"t": "portret", "ids": [k], "plik": "k_%s_%s.png" % (k.replace(":", "_"), t), "kier": [0.3, 0.45, 1.0], "wym": [420, 420], "maska": t == "maska", "bez_obrysu": True})
    if not zad.get("kontrast"):
        for m in M.values():
            wys = skrz(bp.punkty(m["render"]))[1].z
            bp.dodaj_obrys(m["render"], 0.035 if wys < 8 else 0.045)
    skale = {}
    for u in uj:
        for n, m in M.items():
            for o in m["render"]:
                o.hide_render = n not in u["ids"]
            m["arm"].location, m["arm"].rotation_euler = (0, 0, 0), (0, 0, 0)
            if n in u["ids"]:
                if u.get("klip"):
                    poza(m, u["klip"], u["klatki"][n.split(":")[-1]])
                else:
                    poza(m, *(m["dane"].get("poza_renderu") or (None, 0)))
        W, H = u["wym"]
        ziemia.hide_render = bool(u.get("maska"))
        sc.render.film_transparent = bool(u.get("maska"))
        bpy.context.view_layer.update()
        if u["t"] == "portret":
            kam(sc, u["kier"], bp.punkty(M[u["ids"][0]]["render"]), W, H, u.get("margines", 1.12))
        else:
            x, opis, wsz = 0.0, {}, []
            for n in u["ids"]:
                m = M[n]
                m["arm"].rotation_euler = (0, 0, math.radians(u.get("obrot", -27)))
                bpy.context.view_layer.update()
                a, b = skrz(bp.punkty(m["render"]))
                m["arm"].location = (x - a.x, -a.y - (b.y - a.y) * 0.5, 0)
                x += b.x - a.x + u.get("odstep", 0.8)
                bpy.context.view_layer.update()
                wsz += bp.punkty(m["render"])
            c, pr, g = kam(sc, u.get("kier", (0, 0.14, 1)), wsz, W, H, u.get("margines", 1.06), skale.get(u.get("skala_z")))
            sk = skale[u["plik"]] = c.data.ortho_scale
            for n in u["ids"]:
                P = bp.punkty(M[n]["render"])
                X = [(p - c.location).dot(pr) / sk * W + W / 2 for p in P]
                Y = [H / 2 - (p - c.location).dot(g) / sk * W for p in P]
                opis[n] = [min(X), min(Y), max(X), max(Y)]
            json.dump(opis, open(os.path.join(tmp, u["plik"] + ".json"), "w"))
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA" if u.get("maska") else "RGB"
        sc.render.filepath = os.path.join(tmp, u["plik"])
        bpy.ops.render.render(write_still=True)
    print("R | gotowe", len(uj))


main()
