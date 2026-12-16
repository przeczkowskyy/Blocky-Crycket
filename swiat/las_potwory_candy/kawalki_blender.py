# -*- coding: utf-8 -*-
"""Blender (bez okna): z gotowego `<id>.blend` (eksport.py) robi GLB z samymi siatkami w spoczynku — jedna siatka na
kość (`<Kosc>_Geo`, akcesoria `<id>_Akc`) — bez szkieletu i klipów, plus JSON z kośćmi i skrzynkami siatek.

    blender -b <id>.blend --python kawalki_blender.py -- <wyj.glb> <wyj.json>

Po co: walka w grze gra klipy na rigu z części (Motor6D na kość, moduł Klipy), więc nowy wygląd wchodzi jako siatki
przyspawane do kości szablonu, a nie jako model skórowany z animacjami. Wdrożenie: wdroz.py.
"""
import json
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, JS = argv[0], argv[1]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
kosci = {b.name: list(arm.matrix_world @ b.head_local) for b in arm.data.bones}
kawalki = []
bpy.ops.object.select_all(action="DESELECT")
for ob in list(bpy.data.objects):
    if ob.type != "MESH" or not ("roblox_czesc" in ob or ob.name.endswith("_Akc")):
        continue
    grupy = {g.index: g.name for g in ob.vertex_groups}
    wagi = {}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.weight > 1e-4:
                wagi[grupy[g.group]] = wagi.get(grupy[g.group], 0) + 1
    kosc = ob.get("roblox_czesc") or max(wagi, key=wagi.get)
    mw = ob.matrix_world.copy()
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    ob.parent = None
    ob.matrix_world = mw
    ob.vertex_groups.clear()
    pkt = [mw @ v.co for v in ob.data.vertices]
    mn = [min(p[i] for p in pkt) for i in range(3)]
    mx = [max(p[i] for p in pkt) for i in range(3)]
    kawalki.append({"n": ob.name, "kosc": kosc, "skora": len(wagi) > 1, "kosci_wag": sorted(wagi),
                    "srodek": [(mn[i] + mx[i]) / 2 for i in range(3)], "wymiar": [mx[i] - mn[i] for i in range(3)],
                    "trojkaty": sum(len(p.vertices) - 2 for p in ob.data.polygons)})
    ob.select_set(True)
bpy.context.view_layer.objects.active = next(o for o in bpy.context.selected_objects)
bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True, export_animations=False,
                          export_skins=False, export_yup=True, export_apply=True)
with open(JS, "w", encoding="utf-8", newline="\n") as f:
    json.dump({"kosci": kosci, "kawalki": kawalki}, f, ensure_ascii=False, indent=1)
print("KAWALKI | %d siatek, %d trójkątów -> %s" % (len(kawalki), sum(k["trojkaty"] for k in kawalki), GLB))
