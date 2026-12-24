# -*- coding: utf-8 -*-
"""Blender (bez okna) dla pety_v3.py — jedno uruchomienie na cały wsad.

    ... --python pety_v3_blender.py -- siatki <lista.json>     [{a, b}] — upraszczanie i UV (kod petów premium)
    ... --python pety_v3_blender.py -- sceny <lista.json>      [{d, stary|siatki+png, glb, widoki}] — GLB i rendery
"""
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [os.path.join(REPO, "swiat", "jajka_candy"), os.path.join(TU, "biblioteka")]

import numpy as np  # noqa: E402

import blender_postac as BP  # noqa: E402
import pety_premium_blender as PB  # noqa: E402  (nie uruchamia nic: nasze polecenia są inne)


def matowy(mat, png_mat, swiecenie=0.0):
    nt = mat.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = BP.bpy.data.images.load(png_mat, check_existing=True)
    t.image.colorspace_settings.name = "Non-Color"
    nt.links.new(t.outputs["Color"], bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    if swiecenie:
        kolor = next(x for x in nt.nodes if x.type == "TEX_IMAGE" and x != t)
        nt.links.new(kolor.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = swiecenie
    return mat


def swiatelko(nazwa, srodek, brzeg):
    """Materiał podglądu dla części Neon: jasny środek przechodzący w kolor obwódki."""
    mat = BP.bpy.data.materials.new(nazwa)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    w, ramp, em, out = (nt.nodes.new(t) for t in ("ShaderNodeLayerWeight", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    w.inputs["Blend"].default_value = 0.5
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.08, (*srodek, 1)
    e[1].position, e[1].color = 0.8, (*brzeg, 1)
    nt.links.new(w.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


NEON = {"Swietlik": ((1.0, 0.98, 0.82), (1.0, 0.55, 0.06)), "Iskra": ((0.55, 1.0, 0.65), (0.01, 0.45, 0.12))}


def scena(o):
    d = o["d"]
    sc = BP.nowa_scena(30)
    PB.czysto()
    if o.get("siatki"):                                     # nowy pet: jedna siatka na kość
        s = np.load(o["siatki"])
        mat = PB.material(o["png"], d["id"])
        matowy(mat, o["mat"])
        swiecace = []
        arm = BP.szkielet(d)
        grupy = {}
        for i in range(int(s["ile"])):
            grupy.setdefault(str(s["k%d" % i]), []).append((s["V%d" % i], s["N%d" % i], s["F%d" % i], s["U%d" % i]))
        cialo = []
        for k in d["kosci"]:
            if k["n"] in grupy:
                neon = next((v for p, v in NEON.items() if k["n"].startswith(p)), None)   # dziś w grze Neon
                ob = PB.siatka_kosci(k["n"], grupy[k["n"]], swiatelko(k["n"], *neon) if neon else mat)
                if neon:
                    swiecace.append(ob)
                BP.przypnij(ob, arm, k["n"])
                cialo.append(ob)
        att = BP.znaczniki_att(d, arm)
        akcje = BP.klipy(arm, d["klipy"])
        if o.get("glb"):
            BP.eksport_glb(o["glb"], [arm] + cialo + att)
    else:                                                   # dzisiejszy pet z brył, do porównania
        m = BP.zbuduj_postac(d, tempfile.mkdtemp(prefix="pv3_"))
        arm, cialo, akcje = m["arm"], m["cialo"], m["akcje"]
    zi, kam = PB.scena_swiatla(sc, tlo="EEEAF6", ziemia="D9CCEC")
    bez = swiecace if o.get("siatki") else []
    for mod in BP.dodaj_obrys([x for x in cialo if x not in bez], 0.020):
        mod.use_even_offset = False                        # równy offset robi czarne kolce na szpicach (liście, kryształy)
    for mt in BP.bpy.data.materials:
        if mt.name.startswith("_Obrys"):
            mt.use_backface_culling_shadow = True
    akt = False
    for w in o["widoki"]:
        if w.get("klip") != akt:
            akt = w.get("klip")
            BP.ustaw_akcje(arm, akcje[akt] if akt else None)
            if not akt:
                BP.zeruj_poze(arm)
        sc.frame_set(int(w.get("klatka", 0)))
        zi.hide_render = bool(w.get("przez"))
        PB.widok(sc, kam, w)
    print("PETY_V3 | scena", d["id"], "nowa" if o.get("siatki") else "stara", flush=True)


def main():
    co, plik = sys.argv[sys.argv.index("--") + 1:][:2]
    with open(plik, encoding="utf-8") as f:
        lista = json.load(f)
    for o in lista:
        if co == "wsad_siatki":
            PB.siatki(o["a"], o["b"])
        else:
            scena(o)


main()
