# -*- coding: utf-8 -*-
"""Strona Blendera dla wgraj.py: jeden GLB na potwora, w nim jedna siatka na kość (i osobna na każdy świecący kolor).

Nazwy siatek: `B_<kość>` (kolory z małej palety), `N_<kość>_<HEX>` (Neon), `P_<kość>_<HEX>` (półprzezroczysta poświata).
Położenia w układzie danych potwora (y w górę, przód +Z, 1 jednostka = 1 stud), bez szkieletu: stawy buduje stroj.luau.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TU))
import blender_gladkie as bg  # noqa: E402
import bpy  # noqa: E402

bp = bg.bp


def material_palety(id_, obraz):
    m = bp.nowy_material(id_ + "_Mat")
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image, t.interpolation = obraz, "Closest"
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value, bsdf.inputs["Roughness"].default_value = 0.0, 1.0
    return m


def srodki_uv(ob, kolory, G, komorki, czesci):
    """Cała ściana bierze kolor ze środka komórki palety — z daleka barwy się nie mieszają (stały punkt UV)."""
    uv = ob.data.uv_layers["UVMap"].data
    wsp = [0.0] * (2 * len(uv))
    uv.foreach_get("uv", wsp)
    wsp = [(int(v * G) + 0.5) / G for v in wsp]
    uv.foreach_set("uv", wsp)


def main():
    pj, wyj = sys.argv[sys.argv.index("--") + 1:][:2]
    opis = {}
    for d in json.load(open(pj, encoding="utf-8")):
        bp.nowa_scena(30)
        bg.GLADKI[0] = bool(d.get("gladki"))
        zwykle = [c for c in d["czesci"] if c["m"] not in ("swiecacy", "poswiata")]
        komorki, G = bp.paleta(zwykle)
        obrazy = bp.obrazy_palety(d["id"], komorki, G, d["materialy"], os.path.join(wyj, d["id"] + "_tekstury"))
        mat = material_palety(d["id"], obrazy["kolor"])
        proste, siatki = {}, []
        for kosc in [k["n"] for k in d["kosci"]]:
            grupy = {}
            for c in d["czesci"]:
                if c["kosc"] == kosc:
                    typ = {"swiecacy": "N", "poswiata": "P"}.get(c["m"], "B")
                    grupy.setdefault("%s_%s%s" % (typ, kosc, "" if typ == "B" else "_" + c["c"]), []).append(c)
            for nazwa, cz in grupy.items():
                if nazwa[0] == "B":
                    ob = bp.siatka(nazwa, cz, komorki, G, mat)
                    srodki_uv(ob, None, G, komorki, cz)
                else:
                    h = cz[0]["c"]
                    proste[h] = proste.get(h) or bp.material_prosty("S_" + h, h)
                    k2, g2 = bp.paleta(cz)
                    ob = bp.siatka(nazwa, cz, k2, g2, proste[h])
                    ob.data.uv_layers.remove(ob.data.uv_layers["UVMap"])
                ob.data.color_attributes.remove(ob.data.color_attributes["Col"])
                siatki.append(ob)
                mn, mx = bp.skrzynka([ob])
                opis.setdefault(d["id"], []).append({"n": nazwa, "kosc": kosc, "mn": mn, "mx": mx, "tri": bp.trojkaty(ob),
                                                     "kolor": None if nazwa[0] == "B" else cz[0]["c"]})
        bg.GLADKI[0] = False
        bp.eksport_glb(os.path.join(wyj, d["id"] + ".glb"), siatki, anim=False)
        print("E |", d["id"], len(siatki), "siatek,", sum(x["tri"] for x in opis[d["id"]]), "trójkątów")
    plik = os.path.join(wyj, "siatki.json")                     # eksport jednego potwora zostawia opis pozostałych
    if os.path.isfile(plik):
        opis = dict(json.load(open(plik, encoding="utf-8")), **opis)
    json.dump(opis, open(plik, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


main()
