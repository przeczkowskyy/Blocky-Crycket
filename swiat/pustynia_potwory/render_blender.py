# -*- coding: utf-8 -*-
"""Strona Blendera dla render.py: portrety i rzędy w jednej skali (modele nowe gładkie, stare jak w bibliotece)."""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_gladkie as bg  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

bp = bg.bp
PIASEK, NIEBO_D, NIEBO_G = "E3B277", "CFE6F2", "9CCFF0"


def skrz(pts):
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def kam(sc, kier, pts, W, H, orto=True, margines=1.08):
    d = (bp.C3 @ Vector(kier)).normalized()
    pr = (-d).cross(Vector((0, 0, 1))).normalized()
    g = pr.cross(-d).normalized()
    X, Y, Z = [p.dot(pr) for p in pts], [p.dot(g) for p in pts], [p.dot(d) for p in pts]
    c = bpy.data.objects.get("Kam") or bpy.data.objects.new("Kam", bpy.data.cameras.new("Kam"))
    if c.name not in sc.collection.objects:
        sc.collection.objects.link(c)
    c.data.type, c.data.sensor_fit = "ORTHO", "HORIZONTAL"
    c.data.ortho_scale = max(max(X) - min(X), (max(Y) - min(Y)) * W / H) * margines
    c.location = pr * (min(X) + max(X)) / 2 + g * (min(Y) + max(Y)) / 2 + d * (max(Z) + 60)
    c.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    c.data.clip_end = 2000
    sc.camera = c
    return c, pr, g


def main():
    pj, tmp = sys.argv[sys.argv.index("--") + 1:][:2]
    zad = json.load(open(pj, encoding="utf-8"))
    sc = bp.nowa_scena(30)
    M, tri = {}, {}
    for n, d in zad["modele"].items():
        m = bp.zbuduj_postac(d, os.path.join(tmp, "tex"))
        pr = d.get("poza_renderu")
        if pr and pr[0] in m["akcje"]:
            bp.ustaw_akcje(m["arm"], m["akcje"][pr[0]])
            sc.frame_set(int(pr[1]))
            m["arm"].animation_data.action = None
        bpy.context.view_layer.update()
        a, b = skrz(bp.punkty(m["render"]))
        tri[n] = {"trojkaty": sum(bp.trojkaty(o) for o in m["render"]), "kosci": len(d["kosci"]), "wys": round(b.z, 2),
                  "szer": round(b.x - a.x, 2), "dl": round(b.y - a.y, 2)}
        print("R |", n, tri[n])
        if d.get("gladki"):
            print("R |    ", sorted(bg.LICZNIK.items(), key=lambda x: -x[1])[:9])
        bg.LICZNIK.clear()
        if not zad.get("kontrast"):
            bp.dodaj_obrys(m["render"], 0.035 if b.z < 8 else 0.045)
        M[n] = m
    json.dump(tri, open(os.path.join(tmp, "liczby.json"), "w"))
    bp.TLO, bp.TLO_GORA, bp.TLO_DOL, bp.PODLOZE = NIEBO_D, NIEBO_G, "C98F5A", PIASEK
    bp.przygotuj_render(sc, 24)
    for o in sc.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.8
    ziemia = bp.podloze(600.0)
    for n in zad.get("kontrast", []):                          # bez obrysu: obraz na piasku i sama maska
        for t in ("obraz", "maska"):
            zad["ujecia"].append({"t": "portret", "ids": [n], "plik": "k_%s_%s.png" % (n.replace(":", "_"), t), "kier": [0.3, 0.45, 1.0], "wym": [420, 420], "maska": t == "maska"})
    skale = {}
    for u in zad["ujecia"]:
        wsz = []
        for n, m in M.items():
            uk = n not in u["ids"]
            for o in m["render"]:
                o.hide_render = uk
            m["arm"].location, m["arm"].rotation_euler = (0, 0, 0), (0, 0, 0)
        W, H = u["wym"]
        ziemia.hide_render = sc.render.film_transparent = bool(u.get("maska"))
        if u["t"] == "portret":
            bpy.context.view_layer.update()
            pts = bp.punkty(M[u["ids"][0]]["render"])
            if u.get("gora"):                                          # popiersie: kadr tylko na górnej części (portret w walce)
                lo, hi = min(p.z for p in pts), max(p.z for p in pts)
                pts = [p for p in pts if p.z >= hi - (hi - lo) * u["gora"]]
            kam(sc, u["kier"], pts, W, H, margines=u.get("margines", 1.12))
        else:
            x, opis, kol = 0.0, {}, []
            for n in u["ids"]:
                m = M[n]
                m["arm"].rotation_euler = (0, 0, math.radians(u.get("obrot", -27)))
                bpy.context.view_layer.update()
                a, b = skrz(bp.punkty(m["render"]))
                m["arm"].location = (x - a.x, -a.y - (b.y - a.y) * 0.5, 0)
                x += b.x - a.x + u.get("odstep", 0.8)
                bpy.context.view_layer.update()
                wsz += bp.punkty(m["render"])
            c, pr, g = kam(sc, (0, 0.14, 1), wsz, W, H, margines=u.get("margines", 1.04))
            if u.get("skala_z"):                               # ta sama skala co wcześniejsze ujęcie
                c.data.ortho_scale = skale[u["skala_z"]]
            skale[u["plik"]] = c.data.ortho_scale
            sk = c.data.ortho_scale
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
    print("R | gotowe", len(zad["ujecia"]))


main()
