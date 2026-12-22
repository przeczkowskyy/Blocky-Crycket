# -*- coding: utf-8 -*-
"""Blender: Frozen Egg (jajko Lodowca) — ujęcia do planszy oceny i rząd obok jajek, które już są w grze. PROPOZYCJA
(Paweł 22.12.2026). Bryła skorupy, obrys, liście i gniazda pozostałych krain z scena.py / gniazdo_pustynia.py;
gniazdo i kostka lodu z gniazdo_lodowiec.py, tekstura z tekstura_lodowiec.py. Wzór: jajko_gory_blender.py.

    blender -b --factory-startup --python swiat/jajka_candy/jajko_lodowiec_blender.py -- <folder wyjściowy>
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
WYJ = sys.argv[sys.argv.index("--") + 1]
sys.argv = [sys.argv[0], "--", "las_x1_common", WYJ]
sys.path.insert(0, TU)

import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import scena as S  # noqa: E402
import gniazdo_pustynia  # noqa: E402,F401
import gniazdo_gory as GG  # noqa: E402
import gniazdo_lodowiec as G  # noqa: E402

K = S.K


def skorupa(n, biom):
    m = S.nowy_mat(n + "Skorupa")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = 0.22
    folder = os.path.join(TU, "tekstury")
    tk, tb = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    tk.image = bpy.data.images.load(os.path.join(folder, biom + "_kolor.png"))
    tb.image = bpy.data.images.load(os.path.join(folder, biom + "_blask.png"))
    tb.image.colorspace_settings.name = "Non-Color"
    nt.links.new(tk.outputs["Color"], b.inputs["Base Color"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = S.hexc(S.BIOM[biom]["energia"])
    nt.links.new(tb.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.12 if biom in ("pustynia", "gory") else 0.35 if biom == "lodowiec" else 0.3
    return m


def jajko(biom, x):
    """Całe jajko z gniazdem (Góry: czapa śniegu, Lodowiec: kostka lodu); zwraca rodzica (obrót wokół własnej osi)."""
    przed = set(bpy.data.objects)
    n = "%s_" % biom
    S.BM = S.BIOM[biom]
    S.R.seed(7)
    GG.R.seed(2112)
    G.R.seed(2212)
    S.GNIAZDA[biom](n, 0.0)
    pod, m = K.Podzial(S.ZIARNO), skorupa(n, biom)
    for i, rz in enumerate((pod.rzedy_dol(), pod.rzedy_gora(True), pod.rzedy_gora(False))):
        ob, _ = S.kawalek(n + "Egg%d" % i, rz)
        ob.data.materials.append(m)
        S.obrys(ob, 0.045)
        ob.location = (0, 0, S.BM["baza"] - K.DOL)
    if biom == "gory":
        GG.czapa_sniegu(n, S.BM["baza"])
    if biom == "lodowiec":
        G.kostka(n, S.BM["baza"])
    rodzic = S.podlacz(bpy.data.objects.new(n + "Rodzic", None))
    for ob in set(bpy.data.objects) - przed - {rodzic}:
        if ob.parent is None:
            ob.parent = rodzic
    rodzic.location.x = x
    return rodzic


def main():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "Standard"
    S.KONTUR = S.mat_prosty("Kontur", "0E2422", rough=1.0)
    S.KONTUR.use_backface_culling = True
    sw = bpy.data.worlds.new("Niebo")
    sc.world = sw
    if sw.node_tree is None:
        sw.use_nodes = True
    sw.node_tree.nodes["Background"].inputs["Color"].default_value = S.hexc("F4F2EE")
    sw.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.75
    nt = sw.node_tree
    niebo, mx, lp = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeLightPath")
    niebo.inputs["Color"].default_value = S.hexc("BFE3FA")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(nt.nodes["Background"].outputs[0], mx.inputs[1])
    nt.links.new(niebo.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs["Surface"])
    sl = S.podlacz(bpy.data.objects.new("Slonce", bpy.data.lights.new("Slonce", "SUN")))
    sl.data.energy, sl.data.angle = 2.6, math.radians(8)
    w = S.podlacz(bpy.data.objects.new("Wypelnienie", bpy.data.lights.new("Wypelnienie", "SUN")))
    w.data.energy, w.data.angle, w.data.color = 1.5, math.radians(40), (1.0, 0.96, 0.9)
    w.rotation_euler = Euler((math.radians(62), 0, math.radians(-30)))
    sl.rotation_euler = Euler((math.radians(42), math.radians(18), math.radians(28)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=200.0, depth=0.1, location=(0, 0, -0.05))
    ziemia = bpy.context.active_object
    ziemia.data.materials.append(S.mat_prosty("Ziemia", "9ED486", 0.9))
    J = {b: jajko(b, 60.0 * (i + 1)) for i, b in enumerate(("las", "bagno", "dzungla", "pustynia", "gory", "lodowiec"))}
    kam = S.podlacz(bpy.data.objects.new("Kam", bpy.data.cameras.new("Kam")))
    sc.camera = kam
    sc.render.image_settings.file_format = "PNG"

    def zdjecie(plik, cel, poz, ogn, W, H):
        kam.location, kam.data.lens = poz, ogn
        kam.rotation_euler = (Vector(cel) - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.filepath = os.path.join(WYJ, plik)
        bpy.ops.render.render(write_still=True)
    if os.environ.get("JAJKO_IKONA"):
        for b in J:
            J[b].location.x = 300
        J["lodowiec"].location.x, J["lodowiec"].rotation_euler.z = 0.0, math.radians(-20)
        ziemia.hide_render = True            # ikona do Index: samo jajko z gniazdem, bez podłoża
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        zdjecie("ikona_jajko_lodowca.png", (0, 0, 1.5), (0, -10.5, 3.0), 80, 700, 700)
        return
    b = "lodowiec"
    for k, kat in (("przod", 0), ("34", -34), ("tyl", 180)):
        J[b].location.x, J[b].rotation_euler.z = 0.0, math.radians(kat)
        zdjecie("j_lodowiec_%s.png" % k, (0, 0, 1.65), (0, -10.5, 3.2), 78, 780, 760)
    J[b].rotation_euler.z = math.radians(-20)
    zdjecie("j_lodowiec_z_gory.png", (0, 0, 1.3), (0, -7.4, 9.6), 64, 780, 760)
    J[b].location.x, J[b].rotation_euler.z = 300, 0
    for i, b in enumerate(J):
        J[b].location.x = (i - 2.5) * 4.25
    zdjecie("j_rzad.png", (0, 0, 1.45), (0, -41, 7.4), 58.5, 1560, 420)
    print("R | jajka gotowe")


main()
