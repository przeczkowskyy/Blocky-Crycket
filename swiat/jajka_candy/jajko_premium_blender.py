# -*- coding: utf-8 -*-
"""Blender (bez okna): Starcandy Egg — eksport GLB i ujęcia. PROPOZYCJA (Paweł 24.12.2026). Woła plansza_premium.py jajko:

    blender -b --factory-startup --python jajko_premium_blender.py -- <opis.json>
opis: {siatki: npz (nazwa → V, N, F, U), png, blask, glb, stat, widoki: [...], skala, odchyl}
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
OPIS = sys.argv[sys.argv.index("--") + 1]
sys.argv = [sys.argv[0], "--", "nic"]
sys.path[:0] = [TU, os.path.join(os.path.dirname(TU), "postacie", "biblioteka")]

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blender_postac as BP  # noqa: E402
import pety_premium_blender as PB  # noqa: E402


def main():
    with open(OPIS, encoding="utf-8") as f:
        o = json.load(f)
    sc = BP.nowa_scena(30)
    PB.czysto()
    s = np.load(o["siatki"])
    mat = PB.material(o["png"], "Jajo_premium")
    obs, stat = {}, {}
    for n in ("Egg", "ShellBottom", "ShellTopLeft", "ShellTopRight", "Cap"):
        ob = PB.siatka_kosci(n, [(s[n + "_V"], s[n + "_N"], s[n + "_F"], s[n + "_U"])], mat)
        ob.name = ob.data.name = n
        del ob["roblox_czesc"]
        obs[n] = ob
    BP.zaznacz(list(obs.values()))
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    for n, ob in obs.items():
        r, c = ob.dimensions, ob.location
        stat[n] = {"trojkaty": len(ob.data.polygons), "rozmiar": [round(x, 3) for x in (r.x, r.z, r.y)], "srodek": [round(x, 3) for x in (c.x, c.z, -c.y)]}
        if stat[n]["trojkaty"] > 20000:
            raise SystemExit("%s: ponad 20 000 trójkątów" % n)
    stat["_spoczynek"] = stat["Egg"]["trojkaty"] + stat["Cap"]["trojkaty"]
    if o.get("glb"):
        bpy.ops.export_scene.gltf(filepath=o["glb"], export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                                  export_animations=False, export_materials="EXPORT", export_image_format="AUTO")
        with open(o["stat"], "w", encoding="utf-8") as f:
            json.dump(stat, f, ensure_ascii=False, indent=1)
    print("PREMIUM | jajko", json.dumps(stat), flush=True)
    zi, kam = PB.scena_swiatla(sc, **o.get("scena", {}))
    if o.get("blask"):                                       # maska blasku jak SurfaceAppearance.EmissiveMask (siła 0,55)
        nt = mat.node_tree
        b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(o["blask"])
        t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.35
    od = {n: ob.location.copy() for n, ob in obs.items()}
    for w in o["widoki"]:
        otw = w.get("otwarte")
        for n, ob in obs.items():
            ob.hide_render = n.startswith("Shell") if not otw else n == "Egg"
            ob.location = od[n]
        if otw:
            obs["ShellTopRight"].location.x += 0.75
            obs["ShellTopRight"].location.z += 0.35
            obs["ShellTopLeft"].location.x -= 0.75
            obs["ShellTopLeft"].location.z += 0.35
            obs["Cap"].location.z += 1.35
        zi.hide_render = bool(w.get("przez"))
        PB.widok(sc, kam, w)


main()
