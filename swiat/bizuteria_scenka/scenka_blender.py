# -*- coding: utf-8 -*-
"""Scenka otwierania szkatułki / woreczka z biżuterią (D-271) — uruchamiane W BLENDERZE przez scenka.py.

    blender -b --factory-startup --python scenka_blender.py -- --wersja szkatulka|worek --wyj <folder> [--kolor FFC23D]

Wzór ruchu (rytm z gier z otwieraniem skrzynek: najpierw napięcie, potem wybuch światła, kula w kolorze rzadkości):
  szkatułka: spada na stół (zgniecenie), kluczyk przekręca się 3 razy (szkatułka podskakuje przy każdym), trzęsie się
             coraz mocniej, przez szparę pod wiekiem bije światło w kolorze rzadkości, wieko odskakuje, wylatuje kula;
  woreczek:  spada na stół, kokarda ze sznurka się rozwiązuje (pętle maleją, sznurek się luzuje i zsuwa), woreczek
             nadyma się i śmiesznie flaczeje (opada na bok), z otwartej szyjki bije światło i wylatuje kula.
Klatki PNG 960×540, 30 kl./s; poświatę (bloom) dokłada scenka.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(nazwa, dom):
    return argv[argv.index(nazwa) + 1] if nazwa in argv else dom


WERSJA = arg("--wersja", "szkatulka")
WYJ = arg("--wyj", os.path.abspath("klatki"))
KOLOR = arg("--kolor", "FFC23D")
KLATEK = int(arg("--klatek", "105"))
os.makedirs(WYJ, exist_ok=True)


def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ------------------------------------------------------------------------------------------- scena
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
for atr, w in (("taa_render_samples", 24), ("use_shadows", True), ("use_gtao", True), ("use_raytracing", False)):
    if hasattr(sc.eevee, atr):
        try:
            setattr(sc.eevee, atr, w)
        except Exception:
            pass
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, KLATEK
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(WYJ, "k_")

swiat = bpy.data.worlds.new("Swiat")
swiat.use_nodes = True
nt = swiat.node_tree
tlo = nt.nodes.get("Background")
tc, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
mr, ramp = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeValToRGB")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1.0, 1.0
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
el = ramp.color_ramp.elements
el[0].position, el[0].color = 0.35, (*lin("6E4FA8"), 1.0)
el[1].position, el[1].color = 0.75, (*lin("B9A2F0"), 1.0)
nt.links.new(ramp.outputs["Color"], tlo.inputs["Color"])
tlo.inputs[1].default_value = 0.7
sc.world = swiat


def material(nazwa, hexs, szorst=0.35, emisja=None, sila=0.0, alfa=1.0):
    m = bpy.data.materials.new(nazwa)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*lin(hexs), 1.0)
    b.inputs["Roughness"].default_value = szorst
    if emisja:
        b.inputs["Emission Color"].default_value = (*lin(emisja), 1.0)
        b.inputs["Emission Strength"].default_value = sila
    if alfa < 1.0:
        b.inputs["Alpha"].default_value = alfa
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def swiecacy(nazwa, hexs, sila=6.0, alfa=1.0):
    m = bpy.data.materials.new(nazwa)
    m.use_nodes = True
    n = m.node_tree
    for x in list(n.nodes):
        n.nodes.remove(x)
    out = n.nodes.new("ShaderNodeOutputMaterial")
    em = n.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin(hexs), 1.0)
    em.inputs["Strength"].default_value = sila
    if alfa < 1.0:
        tr = n.nodes.new("ShaderNodeBsdfTransparent")
        mix = n.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alfa
        n.links.new(tr.outputs[0], mix.inputs[1])
        n.links.new(em.outputs[0], mix.inputs[2])
        n.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    else:
        n.links.new(em.outputs[0], out.inputs["Surface"])
    return m


OBRYS = bpy.data.materials.new("_Obrys")
OBRYS.use_nodes = True
_n = OBRYS.node_tree
for _x in list(_n.nodes):
    _n.nodes.remove(_x)
_o, _e = _n.nodes.new("ShaderNodeOutputMaterial"), _n.nodes.new("ShaderNodeEmission")
_e.inputs["Color"].default_value = (*lin("1B1430"), 1.0)
_n.links.new(_e.outputs[0], _o.inputs["Surface"])
OBRYS.use_backface_culling = True


def wykoncz(ob, mat, bevel=0.0, subsurf=0, obrys=0.018, gladko=True):
    ob.data.materials.append(mat)
    if bevel > 0:
        m = ob.modifiers.new("Bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, 3, "ANGLE"
    if subsurf:
        m = ob.modifiers.new("Sub", "SUBSURF")
        m.levels = m.render_levels = subsurf
    if gladko:
        for p in ob.data.polygons:
            p.use_smooth = True
    if obrys > 0:
        ob.data.materials.append(OBRYS)
        m = ob.modifiers.new("_Obrys", "SOLIDIFY")
        m.thickness, m.offset, m.use_even_offset, m.use_flip_normals = obrys, 1.0, True, True
        m.material_offset = len(ob.data.materials) - 1
    return ob


def kostka(nazwa, poz, skala, mat, rodzic=None, **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=poz)
    ob = bpy.context.object
    ob.name = nazwa
    ob.scale = skala
    bpy.ops.object.transform_apply(scale=True)
    if rodzic:
        przypnij(ob, rodzic)
    return wykoncz(ob, mat, **kw)


def walec(nazwa, poz, r, h, mat, rot=(0, 0, 0), rodzic=None, wierz=32, r2=None, **kw):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=wierz, radius=r, depth=h, location=poz, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=wierz, radius1=r, radius2=r2, depth=h, location=poz, rotation=rot)
    ob = bpy.context.object
    ob.name = nazwa
    if rodzic:
        przypnij(ob, rodzic)
    return wykoncz(ob, mat, **kw)


def kula(nazwa, poz, r, mat, skala=(1, 1, 1), rodzic=None, **kw):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=poz)
    ob = bpy.context.object
    ob.name = nazwa
    ob.scale = skala
    bpy.ops.object.transform_apply(scale=True)
    if rodzic:
        przypnij(ob, rodzic)
    return wykoncz(ob, mat, **kw)


def torus(nazwa, poz, R, r, mat, rot=(0, 0, 0), skala=(1, 1, 1), rodzic=None, **kw):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=12,
                                     location=poz, rotation=rot)
    ob = bpy.context.object
    ob.name = nazwa
    ob.scale = skala
    bpy.ops.object.transform_apply(scale=True)
    if rodzic:
        przypnij(ob, rodzic)
    return wykoncz(ob, mat, **kw)


def pusty(nazwa, poz, rodzic=None):
    ob = bpy.data.objects.new(nazwa, None)
    sc.collection.objects.link(ob)
    ob.location = poz
    if rodzic:
        przypnij(ob, rodzic)
    return ob


def przypnij(ob, rodzic):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = rodzic
    ob.matrix_parent_inverse = rodzic.matrix_world.inverted()
    ob.matrix_world = mw


def klucz(ob, kl, **wart):
    for atr, w in wart.items():
        setattr(ob, atr, w)
        ob.keyframe_insert(atr, frame=kl)


# ------------------------------------------------------------------------------------------- stół i światło
stol = walec("Stol", (0, 0, -0.09), 2.0, 0.18, material("Obrus", "5B3A9A", 0.9), obrys=0.0)
walec("ObrusLamowka", (0, 0, -0.01), 2.02, 0.03, material("Zloto", "FFC23D", 0.25), obrys=0.0)
for nazwa, rot, en, kol in (("Klucz", (math.radians(50), 0, math.radians(-35)), 1.9, "FFF3DE"),
                            ("Kontra", (math.radians(60), 0, math.radians(150)), 0.9, "C9B8FF")):
    sw = bpy.data.lights.new(nazwa, "SUN")
    sw.energy, sw.color = en, lin(kol)
    o = bpy.data.objects.new(nazwa, sw)
    sc.collection.objects.link(o)
    o.rotation_euler = rot

cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
sc.collection.objects.link(cam)
cam.location = (0.0, -4.3, 2.15)
cam.data.lens = 42
kier = Vector((0, 0, 0.95)) - cam.location
cam.rotation_euler = kier.to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

KOL = KOLOR
SW = swiecacy("Swiatlo", KOL, 2.6)
SW_MIEKKIE = swiecacy("Poswiata", KOL, 1.6, alfa=0.16)
BIALE = swiecacy("BialeSwiatlo", "FFFBEA", 3.5)

# ------------------------------------------------------------------------------------------- kula i promienie
korzen_kuli = pusty("KulaKorzen", (0, 0, 0.5))
orb = kula("Kula", (0, 0, 0.5), 0.2, SW, rodzic=korzen_kuli, obrys=0.0)
orb_rdzen = kula("KulaRdzen", (0, 0, 0.5), 0.12, BIALE, rodzic=korzen_kuli, obrys=0.0)
halo = kula("KulaHalo", (0, 0, 0.5), 0.42, SW_MIEKKIE, rodzic=korzen_kuli, obrys=0.0)
promienie = pusty("Promienie", (0, 0, 0.5), korzen_kuli)
for i in range(10):
    a = 2 * math.pi * i / 10
    p = walec("Promien%d" % i, (0, 0, 0.5), 0.035, 0.9, swiecacy("Prom%d" % i, KOL, 2.2, alfa=0.3),
              rot=(0, math.pi / 2, 0), wierz=6, r2=0.0, obrys=0.0)
    p.location = (0.62 * math.cos(a), 0.0, 0.5 + 0.62 * math.sin(a))
    p.rotation_euler = (0, -a + math.pi / 2 + math.pi, 0)
    przypnij(p, promienie)
iskry = []
for i in range(14):
    a = 2 * math.pi * i / 14
    s = kula("Iskra%d" % i, (0, 0, 0.5), 0.045, BIALE if i % 2 else SW, rodzic=korzen_kuli, obrys=0.0)
    iskry.append((s, a))
for ob in [orb, orb_rdzen, halo, promienie] + [s for s, _ in iskry]:
    klucz(ob, 1, scale=(0.001, 0.001, 0.001))


def wylot(t0, start_z):
    """Kula wylatuje z wnętrza: pop skali, lot w górę ku kamerze, promienie obracają się, iskry rozbiegają."""
    klucz(korzen_kuli, t0, location=(0, 0, start_z - 0.5))
    klucz(korzen_kuli, t0 + 10, location=(0, -0.35, start_z + 0.55))
    klucz(korzen_kuli, KLATEK, location=(0, -0.55, start_z + 0.75))
    for ob, s1 in ((orb, 1.0), (orb_rdzen, 1.0), (halo, 1.0)):
        klucz(ob, t0, scale=(0.001, 0.001, 0.001))
        klucz(ob, t0 + 6, scale=(s1 * 1.35,) * 3)
        klucz(ob, t0 + 12, scale=(s1,) * 3)
        for k in range(t0 + 16, KLATEK + 1, 8):
            f = s1 * (1.0 + 0.06 * (1 if (k // 8) % 2 else -1))
            klucz(ob, k, scale=(f,) * 3)
    klucz(promienie, t0 + 2, scale=(0.001,) * 3, rotation_euler=(0, 0, 0))
    klucz(promienie, t0 + 9, scale=(1.1,) * 3)
    klucz(promienie, KLATEK, scale=(1.0,) * 3, rotation_euler=(0, math.radians(-120), 0))
    for s, a in iskry:
        klucz(s, t0, scale=(0.001,) * 3, location=(0, 0, 0.5))
        klucz(s, t0 + 2, scale=(1.0,) * 3)
        d = 1.15 + 0.25 * ((hash(s.name) % 7) / 7)
        klucz(s, t0 + 16, scale=(0.6,) * 3, location=(d * math.cos(a), -0.2, 0.5 + d * math.sin(a)))
        klucz(s, t0 + 26, scale=(0.001,) * 3, location=(1.3 * d * math.cos(a), -0.3, 0.5 + 1.3 * d * math.sin(a) - 0.2))


def wpad(ob, t0, wys, z0=0.0, skala=1.0):
    """Spadek na stół ze zgnieceniem i odbiciem."""
    klucz(ob, t0, location=(0, 0, z0 + wys), scale=(skala * 0.85, skala * 0.85, skala * 1.2))
    klucz(ob, t0 + 7, location=(0, 0, z0), scale=(skala * 0.85, skala * 0.85, skala * 1.2))
    klucz(ob, t0 + 10, scale=(skala * 1.2, skala * 1.2, skala * 0.75))
    klucz(ob, t0 + 15, scale=(skala * 0.95, skala * 0.95, skala * 1.08))
    klucz(ob, t0 + 19, scale=(skala,) * 3)


# ------------------------------------------------------------------------------------------- SZKATUŁKA
def szkatulka():
    drewno = material("Drewno", "D9954F", 0.55)
    drewno_c = material("DrewnoCiemne", "8A5326", 0.6)
    zielen = material("Okucia", "7DB53A", 0.3)
    zloto = material("ZlotoKlucz", "FFC23D", 0.2)
    wnetrze = material("Wnetrze", "5A2E7A", 0.8)
    kor = pusty("Szkatulka", (0, 0, 0))
    kostka("Spod", (0, 0, 0.36), (1.3, 0.85, 0.72), drewno, kor, bevel=0.06)
    kostka("Srodek", (0, 0, 0.7), (1.18, 0.73, 0.04), wnetrze, kor, obrys=0.0)
    for x in (-0.66, 0.66):
        kostka("OkucieBok", (x, 0, 0.36), (0.1, 0.9, 0.76), zielen, kor, bevel=0.03)
    kostka("OkucieGora", (0, 0, 0.69), (1.36, 0.9, 0.08), zielen, kor, bevel=0.025)
    kostka("OkucieDol", (0, 0, 0.04), (1.36, 0.9, 0.08), zielen, kor, bevel=0.025)
    for x in (-0.22, 0.22):
        kostka("Deska", (x, -0.43, 0.36), (0.03, 0.02, 0.6), drewno_c, kor, obrys=0.0)
    # wieko na zawiasie (tył-góra)
    zaw = pusty("Zawias", (0, 0.43, 0.72), kor)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.43, depth=1.3, location=(0, 0, 0.72),
                                        rotation=(0, math.pi / 2, 0))
    wieko = bpy.context.object
    wieko.name = "Wieko"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.bisect(plane_co=(0, 0, 0.72), plane_no=(0, 0, 1), clear_inner=True, use_fill=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    wieko.scale = (1, 1, 0.8)
    bpy.ops.object.transform_apply(scale=True)
    przypnij(wieko, zaw)
    wykoncz(wieko, drewno, bevel=0.04)
    for x in (-0.66, 0.66):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.45, depth=0.1, location=(x, 0, 0.72),
                                            rotation=(0, math.pi / 2, 0))
        o = bpy.context.object
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.bisect(plane_co=(0, 0, 0.72), plane_no=(0, 0, 1), clear_inner=True, use_fill=True)
        bpy.ops.object.mode_set(mode="OBJECT")
        o.scale = (1, 1, 0.82)
        bpy.ops.object.transform_apply(scale=True)
        przypnij(o, zaw)
        wykoncz(o, zielen, bevel=0.02)
    for x in (-0.42, 0.42):  # kocie uszy na wieku
        u = walec("Ucho", (x, 0.05, 1.08), 0.16, 0.3, zielen, rot=(0, 0, 0), wierz=4, r2=0.0, rodzic=zaw,
                  bevel=0.03)
        u.rotation_euler = (0, math.radians(18 if x > 0 else -18), math.radians(45))
    # zamek i kluczyk
    kostka("Zamek", (0, -0.45, 0.66), (0.32, 0.08, 0.36), zielen, kor, bevel=0.05)
    walec("Dziurka", (0, -0.5, 0.66), 0.045, 0.02, material("Czern", "1B1430"), rot=(math.pi / 2, 0, 0),
          rodzic=kor, obrys=0.0)
    piwot = pusty("Kluczyk", (0, -0.5, 0.66), kor)
    walec("KluczTrzon", (0, -0.62, 0.66), 0.035, 0.26, zloto, rot=(math.pi / 2, 0, 0), rodzic=piwot)
    torus("KluczUcho", (0, -0.8, 0.66), 0.1, 0.035, zloto, rot=(math.pi / 2, 0, 0), rodzic=piwot)
    # światło w szparze (kolor rzadkości) i w środku
    szpara = kostka("Szpara", (0, -0.02, 0.73), (1.2, 0.76, 0.02), swiecacy("SzparaSw", KOL, 0.0), kor, obrys=0.0)
    lp = bpy.data.lights.new("Wnetrze", "POINT")
    lp.color, lp.energy = lin(KOL), 0.0
    lob = bpy.data.objects.new("WnetrzeSw", lp)
    sc.collection.objects.link(lob)
    lob.location = (0, 0, 1.0)
    przypnij(lob, kor)

    wpad(kor, 1, 2.2)
    # trzy obroty kluczyka (każdy z podskokiem szkatułki)
    for i, t in enumerate((22, 34, 46)):
        klucz(piwot, t, rotation_euler=(0, math.radians(-120 * i), 0))
        klucz(piwot, t + 7, rotation_euler=(0, math.radians(-120 * (i + 1)), 0))
        klucz(kor, t + 7, location=(0, 0, 0.0), scale=(1, 1, 1))
        klucz(kor, t + 9, location=(0, 0, 0.12 + 0.03 * i), scale=(0.96, 0.96, 1.06))
        klucz(kor, t + 12, location=(0, 0, 0.0), scale=(1.04, 1.04, 0.95))
    # trzęsienie coraz mocniej, światło w szparze rośnie
    mat_sz = szpara.data.materials[0].node_tree.nodes["Emission"].inputs["Strength"]
    mat_sz.default_value = 0.0
    mat_sz.keyframe_insert("default_value", frame=50)
    for k in range(58, 76, 2):
        amp = 3 + (k - 58) * 0.7
        klucz(kor, k, rotation_euler=(0, math.radians(amp if (k // 2) % 2 else -amp), math.radians(amp * 0.5)),
              location=(0, 0, 0.03 * ((k // 2) % 2)))
    mat_sz.default_value = 5.0
    mat_sz.keyframe_insert("default_value", frame=74)
    lp.energy = 0.0
    lp.keyframe_insert("energy", frame=58)
    lp.energy = 25.0
    lp.keyframe_insert("energy", frame=76)
    klucz(kor, 76, rotation_euler=(0, 0, 0), location=(0, 0, 0), scale=(1.08, 1.08, 0.9))
    klucz(kor, 80, scale=(0.95, 0.95, 1.1))
    klucz(kor, 86, scale=(1, 1, 1))
    # wieko odskakuje z nadmiarem
    klucz(zaw, 76, rotation_euler=(0, 0, 0))
    klucz(zaw, 80, rotation_euler=(math.radians(-125), 0, 0))
    klucz(zaw, 85, rotation_euler=(math.radians(-100), 0, 0))
    klucz(zaw, 90, rotation_euler=(math.radians(-110), 0, 0))
    klucz(piwot, 76, location=piwot.location.copy())
    wylot(77, 0.75)


# ------------------------------------------------------------------------------------------- WOREK
def worek():
    plotno = material("Plotno", "6FAE3E", 0.75)
    plotno_j = material("PlotnoJasne", "96D25A", 0.75)
    sznur = material("Sznur", "D6B074", 0.7)
    zloto = material("Moneta", "FFC23D", 0.2)
    kor = pusty("Worek", (0, 0, 0))
    cialo = pusty("Cialo", (0, 0, 0), kor)
    kula("Brzuch", (0, 0, 0.52), 0.56, plotno, skala=(1.0, 0.92, 0.95), rodzic=cialo)
    szyja = pusty("Szyja", (0, 0, 1.0), cialo)
    walec("Szyjka", (0, 0, 1.02), 0.3, 0.24, plotno, rodzic=szyja, r2=0.18)
    walec("Falbana", (0, 0, 1.2), 0.19, 0.2, plotno_j, rodzic=szyja, wierz=10, r2=0.36, bevel=0.03)
    kostka("Lata", (0.22, -0.47, 0.5), (0.26, 0.05, 0.24), material("Lata", "A6E06B", 0.8), cialo, bevel=0.04)
    walec("MonetaWStroju", (-0.06, 0.02, 1.16), 0.11, 0.03, zloto, rot=(math.radians(70), 0, 0), rodzic=szyja)
    # sznurek: pętla wokół szyjki i kokarda z przodu
    petla = torus("Sznurek", (0, 0, 0.98), 0.235, 0.04, sznur, rodzic=szyja)
    kokarda = pusty("Kokarda", (0, -0.25, 0.98), szyja)
    torus("PetlaL", (-0.14, -0.27, 0.98), 0.11, 0.035, sznur, rot=(math.pi / 2, 0, math.radians(15)),
          skala=(1.4, 1, 0.8), rodzic=kokarda)
    torus("PetlaP", (0.14, -0.27, 0.98), 0.11, 0.035, sznur, rot=(math.pi / 2, 0, math.radians(-15)),
          skala=(1.4, 1, 0.8), rodzic=kokarda)
    kula("Wezel", (0, -0.27, 0.98), 0.06, sznur, rodzic=kokarda)
    konce = []
    for x in (-0.06, 0.06):
        k = pusty("KoniecPiwot", (x, -0.28, 0.96), kokarda)
        walec("Koniec", (x, -0.29, 0.8), 0.03, 0.32, sznur, rodzic=k)
        konce.append(k)
    lp = bpy.data.lights.new("Szyjka", "POINT")
    lp.color, lp.energy = lin(KOL), 0.0
    lob = bpy.data.objects.new("SzyjkaSw", lp)
    sc.collection.objects.link(lob)
    lob.location = (0, -0.1, 1.35)
    przypnij(lob, szyja)
    blask = kula("Blask", (0, 0, 1.12), 0.24, swiecacy("BlaskSw", KOL, 0.0), skala=(1, 1, 0.25), rodzic=szyja,
                 obrys=0.0)

    wpad(kor, 1, 2.2)
    # kokarda się rozwiązuje: końce się kołyszą, pętle maleją i znikają, sznurek luzuje się i zsuwa
    for i, k in enumerate(konce):
        zn = -1 if i == 0 else 1
        for j, t in enumerate(range(22, 46, 6)):
            klucz(k, t, rotation_euler=(0, math.radians(zn * (18 if j % 2 else -10)), 0))
    klucz(kokarda, 30, scale=(1, 1, 1), rotation_euler=(0, 0, 0))
    klucz(kokarda, 38, scale=(1.15, 1.15, 1.15), rotation_euler=(0, math.radians(25), 0))
    klucz(kokarda, 48, scale=(0.001, 0.001, 0.001), rotation_euler=(0, math.radians(-200), 0))
    klucz(petla, 40, scale=(1, 1, 1), location=(0, 0, 0))
    klucz(petla, 52, scale=(1.35, 1.35, 1.0), location=(0, 0, -0.08))
    klucz(petla, 62, scale=(1.6, 1.6, 0.9), location=(0, 0, -0.42))
    # wahanie przed: woreczek drży z niecierpliwości
    for k in range(24, 46, 3):
        klucz(cialo, k, rotation_euler=(0, math.radians(4 if (k // 3) % 2 else -4), 0))
    # nadyma się... i śmiesznie flaczeje na bok
    klucz(cialo, 50, rotation_euler=(0, 0, 0), scale=(1, 1, 1))
    klucz(cialo, 60, scale=(1.18, 1.18, 1.12))
    klucz(cialo, 64, scale=(1.22, 1.22, 1.16))
    klucz(cialo, 70, scale=(1.3, 1.2, 0.6), rotation_euler=(0, math.radians(24), 0))
    klucz(cialo, 74, scale=(1.2, 1.15, 0.7), rotation_euler=(0, math.radians(18), 0))
    klucz(cialo, 78, scale=(1.25, 1.18, 0.64), rotation_euler=(0, math.radians(21), 0))
    klucz(szyja, 64, scale=(1, 1, 1), rotation_euler=(0, 0, 0))
    klucz(szyja, 70, scale=(1.2, 1.2, 0.75), rotation_euler=(0, math.radians(-30), 0))
    klucz(szyja, 76, scale=(1.15, 1.15, 0.8), rotation_euler=(0, math.radians(-24), 0))
    m = blask.data.materials[0].node_tree.nodes["Emission"].inputs["Strength"]
    m.default_value = 0.0
    m.keyframe_insert("default_value", frame=62)
    m.default_value = 5.0
    m.keyframe_insert("default_value", frame=72)
    lp.energy = 0.0
    lp.keyframe_insert("energy", frame=62)
    lp.energy = 25.0
    lp.keyframe_insert("energy", frame=74)
    wylot(72, 0.95)


if WERSJA == "worek":
    worek()
else:
    szkatulka()

sc.frame_step = int(arg("--co", "1"))
if "--tylko" in argv:  # próbne klatki, np. --tylko 1,40,80
    for k in [int(x) for x in arg("--tylko", "1").split(",")]:
        sc.frame_set(k)
        sc.render.filepath = os.path.join(WYJ, "k_%04d" % k)
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("GOTOWE", WERSJA, KLATEK)
