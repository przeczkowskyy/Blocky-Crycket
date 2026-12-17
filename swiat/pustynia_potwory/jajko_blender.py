# -*- coding: utf-8 -*-
"""Blender: Desert Egg (warianty A i B) obok jajek Lasu, Bagna i Dżungli. Bryła skorupy, obrys, liście, kule, walce
i gniazda starych krain pochodzą z swiat/jajka_candy/scena.py (tylko odczyt); tu dochodzi `gniazdo_pustynia`.

    blender -b --factory-startup --python jajko_blender.py -- <folder wyjściowy>
"""
import math
import os
import random
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
CANDY = os.path.join(os.path.dirname(TU), "jajka_candy")
WYJ = sys.argv[sys.argv.index("--") + 1]
sys.argv = [sys.argv[0], "--", "las_x1_common", WYJ]
sys.path.insert(0, CANDY)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import scena as S  # noqa: E402

K = S.K
BIOM = dict(S.BIOM)
PUST = dict(energia="FF8A2A", wnetrze="FFF0D6", odlamek="FFB43C", drzazga="E8703F", skorupka="FFE3B3", ziemia="F2C98C",
            polana="FFE9C0", baza=0.36, moc=0.4)
BIOM["pustynia_a"], BIOM["pustynia_b"] = PUST, dict(PUST, energia="46ECD6")


def kulka_kaktusa(n, r, h, m, loc):
    """Pękata kulka kaktusa z żebrami (bryła obrotowa o falującym promieniu)."""
    bm = bmesh.new()
    ile, rz = 9, 8
    pier = []
    for j in range(1, rz):
        f = math.pi * j / rz
        pier.append([bm.verts.new((r * math.sin(f) * (1 - 0.15 * (i % 2)) * math.cos(math.pi * i / ile), r * math.sin(f) * (1 - 0.15 * (i % 2)) * math.sin(math.pi * i / ile), h / 2 * math.cos(f)))
                     for i in range(2 * ile)])
    g, d = bm.verts.new((0, 0, h / 2)), bm.verts.new((0, 0, -h / 2))
    for i in range(2 * ile):
        k = (i + 1) % (2 * ile)
        bm.faces.new((g, pier[0][i], pier[0][k]))
        bm.faces.new((d, pier[-1][k], pier[-1][i]))
        for a, b in zip(pier, pier[1:]):
            bm.faces.new((a[i], b[i], b[k], a[k]))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    ob = S.podlacz(bpy.data.objects.new(n, me))
    ob.data.materials.append(m)
    ob.location = loc
    S.obrys(ob, 0.016)
    return ob


def gniazdo_pustynia(n, x):
    """Cokół z warstw piaskowca z fryzem, kopczyk piasku, agawa z tyłu, kaktusy z różowymi kwiatami, słoneczne kryształy."""
    m = lambda k, kol, r=0.7, **e: S.mat_prosty(n + k, kol, r, **e)
    for ob in (S.walec(n + "Cokol", 1.16, 0.3, 0.0, m("Cokol", "E2703F", 0.8)), S.walec(n + "CokolPas", 1.2, 0.17, 0.07, m("Pas", "F5B53A", 0.6), faza=0.015),
               S.walec(n + "CokolBlat", 1.22, 0.13, 0.27, m("Blat", "FFDDA0", 0.8))):
        ob.location.x = x
    m_t = m("Trojkat", "12A79B", 0.6)
    for i in range(22):
        a = 2 * math.pi * i / 22
        t = S.ksztalt_2d(n + "Trojkat", [(-0.12, -0.065), (0.12, -0.065), (0, 0.07)], 0.02, m_t)
        t.location = (x + 1.205 * math.cos(a), 1.205 * math.sin(a), 0.155)
        t.rotation_euler = Euler((math.pi / 2, 0, a + math.pi / 2))
    S.obrys(S.kula(n + "Piasek", 0.86, m("Piasek", "F7C268", 0.9), (x, 0, 0.38), 28, (1, 1, 0.17)), 0.016)
    m1, m2 = m("Agawa", "1FA377", 0.5), m("Agawa2", "5CCB8E", 0.5)
    for i, (dx, y, z, dl, bok, poch) in enumerate(((-0.95, 0.35, 0.2, 1.75, -30, 82), (0.95, 0.35, 0.2, 1.75, 30, 82), (-1.05, 0.1, 0.12, 1.5, -56, 76), (1.05, 0.1, 0.12, 1.5, 56, 76),
                                                   (-1.1, -0.35, 0.08, 1.15, -80, 62), (1.1, -0.35, 0.08, 1.15, 80, 62), (-0.6, 0.6, 0.3, 1.9, -13, 86), (0.6, 0.6, 0.3, 1.9, 13, 86))):
        l = S.lisc(n + "Lisc%d" % i, dl, dl * 0.17, m2 if i % 4 in (1, 2) else m1, -26)
        l.location = (x + dx, y, z)
        l.rotation_euler = Euler((math.radians(poch), math.radians(bok), 0))
    m_k, m_kj = m("Kaktus", "2DBB83", 0.6), m("Kaktus2", "6FE0AC", 0.6)
    m_pl = m("Platki", "F2457E", 0.5, emis="F2457E", emis_moc=0.12)
    m_sr = m("Slupek", "FFC61E", 0.5)
    for az, odl, r, pietra in ((222, 1.5, 0.36, 3), (318, 1.52, 0.4, 1), (338, 1.72, 0.25, 2), (246, 1.62, 0.2, 1)):
        a = math.radians(az)
        px, py, z = x + odl * math.cos(a), odl * math.sin(a), 0.0
        for k in range(pietra):
            q = r * (1 - 0.16 * k)
            z += q * 0.78
            kulka_kaktusa(n + "Kaktus", q, q * 1.9, m_kj if k % 2 else m_k, (px + 0.04 * k, py, z))
            z += q * 0.68
        kw = S.kwiat(n, r * 0.85, m_pl, m_sr)
        kw.location = (px + 0.04 * pietra - 0.02, py - 0.05, z + (0.3 if pietra == 1 else 0.14) * r)
        kw.rotation_euler = Euler((math.radians(34), 0, 0))
    m_kr, m_kr2 = m("Krysztal", "FF9A2E", 0.25, emis="FF8A1E", emis_moc=0.7), m("Krysztal2", "FFC93C", 0.25, emis="FFB01E", emis_moc=0.6)
    for az, odl, h, ry, mm in ((262, 1.6, 0.46, -10, m_kr), (272, 1.72, 0.3, 12, m_kr2), (293, 1.62, 0.36, 10, m_kr), (203, 1.75, 0.34, -16, m_kr2)):
        S.na_okregu(S.krysztal(n + "Krysztal", h, h * 0.25, mm), x, az, odl, 0.02, Euler((math.radians(6), math.radians(ry), 0.4)))


def skorupa(n, biom):
    m = S.nowy_mat(n + "Skorupa")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = 0.22
    folder = os.path.join(TU if biom.startswith("pustynia") else CANDY, "tekstury")
    tk, tb = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    tk.image = bpy.data.images.load(os.path.join(folder, biom + "_kolor.png"))
    tb.image = bpy.data.images.load(os.path.join(folder, biom + "_blask.png"))
    tb.image.colorspace_settings.name = "Non-Color"
    nt.links.new(tk.outputs["Color"], b.inputs["Base Color"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = S.hexc(BIOM[biom]["energia"])
    nt.links.new(tb.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.12 if biom.startswith("pustynia") else 0.3
    return m


def jajko(biom, x):
    """Całe jajko z gniazdem; zwraca rodzica (obrót wokół własnej osi)."""
    przed = set(bpy.data.objects)
    n = "%s_" % biom
    S.BM = BIOM[biom]
    S.R.seed(7)
    S.GNIAZDA.get(biom, gniazdo_pustynia)(n, 0.0)
    pod, m = K.Podzial(S.ZIARNO), skorupa(n, biom)
    for i, rz in enumerate((pod.rzedy_dol(), pod.rzedy_gora(True), pod.rzedy_gora(False))):
        ob, _ = S.kawalek(n + "Egg%d" % i, rz)
        ob.data.materials.append(m)
        S.obrys(ob, 0.045)
        ob.location = (0, 0, S.BM["baza"] - K.DOL)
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
    nt = sw.node_tree                                            # kamera widzi błękit, światło otoczenia zostaje neutralne
    niebo, mx, lp = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeLightPath")
    niebo.inputs["Color"].default_value = S.hexc("AEE0F7")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(nt.nodes["Background"].outputs[0], mx.inputs[1])
    nt.links.new(niebo.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs["Surface"])
    sl = S.podlacz(bpy.data.objects.new("Slonce", bpy.data.lights.new("Slonce", "SUN")))
    sl.data.energy, sl.data.angle = 2.6, math.radians(8)
    w = S.podlacz(bpy.data.objects.new("Wypelnienie", bpy.data.lights.new("Wypelnienie", "SUN")))          # miękkie światło z przodu
    w.data.energy, w.data.angle, w.data.color = 1.5, math.radians(40), (1.0, 0.96, 0.9)
    w.rotation_euler = Euler((math.radians(62), 0, math.radians(-30)))
    sl.rotation_euler = Euler((math.radians(42), math.radians(18), math.radians(28)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=200.0, depth=0.1, location=(0, 0, -0.05))
    bpy.context.active_object.data.materials.append(S.mat_prosty("Ziemia", "EBC48C", 0.9))
    ziemia = bpy.context.active_object
    J = {b: jajko(b, 60.0 * (i + 1)) for i, b in enumerate(("las", "bagno", "dzungla", "pustynia_a", "pustynia_b"))}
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
        # 18.12.2026 (Index, zakładka PETS: ikona 2D jajka Pustyni): wariant B z gniazdem, przezroczyste tło, bez podłoża
        for b in J:
            J[b].location.x = 300
        J["pustynia_b"].location.x, J["pustynia_b"].rotation_euler.z = 0.0, math.radians(-20)
        ziemia.hide_render = sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        zdjecie("ikona_jajko_pustyni.png", (0, 0, 1.35), (0, -10.5, 3.0), 85, 700, 700)
        print("R | ikona gotowa")
        return
    for b in ("pustynia_a", "pustynia_b"):
        for k, kat in (("przod", 0), ("34", -34)):
            J[b].location.x, J[b].rotation_euler.z = 0.0, math.radians(kat)
            zdjecie("j_%s_%s.png" % (b, k), (0, 0, 1.5), (0, -10.5, 3.0), 85, 780, 700)
        J[b].location.x, J[b].rotation_euler.z = 300, 0
    for i, b in enumerate(J):
        J[b].location.x = (i - 2) * 4.25
    zdjecie("j_rzad.png", (0, 0, 1.35), (0, -34, 6.5), 58.5, 1560, 400)
    print("R | jajka gotowe")


main()
