# -*- coding: utf-8 -*-
"""Blender (bez okna): jajka Lasu, Bagna i Dżungli w stylu Candy Sky i scenka wyklucia — pojedyncza oraz ×2 i ×3 — PODGLĄD
(Paweł 15.12.2026: „zrobisz jedno jajko z modelem i animacjami oraz to, jak by wyglądało otwieranie 2x 3x, a potem po
akceptacji resztę”; uwagi #8, #26, #27, #29, #32 z playtestu). Gra tego jeszcze nie używa.

Kształt jaja i podział skorupy z swiat/jajka_biomow/ksztalt.py (te same kawałki co w grze: dół, górny prawy, górny
lewy), tekstura z tekstura_las.py. Efekty miękkie, stopniowane rzadkością (bez kolczastych gwiazd): błysk, fala po
ziemi, żar, słup światła, promienie i konfetti od Epic. Pety to modele 3D z gry (pety3d.py).

    blender -b --factory-startup --python scena.py -- <uklad> <folder_klatek> [lista klatek, np. 20,80,104]
Układy: słownik UKLADY (np. las_x1_legendary, bagno_x1_legendary, dzungla_x3). Obok klatek zapisuje rzuty.json (położenia petów na ekranie
dla nakładki 2D z film.py).
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
sys.path.insert(0, TU)
from swiat.jajka_biomow import ksztalt as K  # noqa: E402
import pety3d  # noqa: E402

ZIARNO = 1512                     # to samo co w tekstura_las.py (linie podziału skorupy)
ARG = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
UKLAD = ARG[0] if ARG else "las_x1_legendary"
WYJ = os.path.abspath(ARG[1]) if len(ARG) > 1 else os.path.join(TU, "klatki", UKLAD)
KLATKI = [int(x) for x in ARG[2].split(",")] if len(ARG) > 2 and ARG[2] else None

FPS = 24
# Etapy przed wybuchem (klatki). Każde „kliknięcie” gracza (w grze jest ich 5) przesuwa jajko o etap:
KLIK1, S2, S3, S4 = 14, 30, 54, 78   # 1: drży · 2: pęknięcia i trzęsienie · 3: mocny blask, promienie · 4: wyładowania
ODSTEP_WYBUCHOW = 22                 # przy ×2 / ×3 jajka pękają po kolei, najrzadszy na końcu
# Etapy po wybuchu (klatki od wybuchu): sylwetka w skorupie → odsłona i wyskok → opadanie → siedzi → leci do gracza
ODSLONA, OPADANIE, LADOWANIE, LOT = 30, 86, 100, 128
BAZA_Z = 0.16
# im zwyklejszy pet, tym krótsza scenka (ranga najrzadszego peta w układzie → mnożnik długości etapów)
TEMPO = {0: 0.6, 1: 0.65, 2: 0.8, 3: 0.92, 4: 1.0}
BIOM = {   # tekstura, barwa energii przed zapowiedzią rzadkości, wnętrze skorupy, odłamki, ziemia, wysokość podstawy jaja
    "las":     dict(energia="46F0E2", wnetrze="ECFAF0", odlamek="6FF2E6", drzazga="2F7A52", skorupka="DDF3E4",
                    ziemia="94D27C", polana="7CC067", baza=0.16, moc=0.42),
    "bagno":   dict(energia="9BFF2E", wnetrze="F0F8DC", odlamek="A6FF5A", drzazga="4C4A92", skorupka="E6EFCF",
                    ziemia="7FC49E", polana="62AC86", baza=0.2, moc=0.36),
    "dzungla": dict(energia="FF6FBE", wnetrze="FCF0D8", odlamek="FF9A3C", drzazga="58B43A", skorupka="F6E8C8",
                    ziemia="98D06A", polana="DCC585", baza=0.36, moc=0.4),
}
BM = BIOM["las"]
R = random.Random(7)

RANGA = {"pospolity": 0, "zwykly": 1, "rzadki": 2, "epicki": 3, "legendarny": 4}
EFEKT = {   # kolor energii (rzadkość z ustawienia.json; Common — jasny turkus jajka), długość etapu 4, liczby efektów
    "pospolity":  dict(kolor="BFE9F5", etap4=20, pioruny=5,  gwiazdki=8,  konfetti=10, promienie=1.9, slup=0.0, blysk=1.0, drzazgi=14),
    "zwykly":     dict(kolor="6BD66B", etap4=20, pioruny=6,  gwiazdki=10, konfetti=12, promienie=2.2, slup=0.0, blysk=1.1, drzazgi=16),
    "rzadki":     dict(kolor="4FB3FF", etap4=24, pioruny=9,  gwiazdki=13, konfetti=18, promienie=2.7, slup=0.0, blysk=1.2, drzazgi=18),
    "epicki":     dict(kolor="C27BFF", etap4=28, pioruny=13, gwiazdki=18, konfetti=34, promienie=3.3, slup=5.5, blysk=1.4, drzazgi=22),
    "legendarny": dict(kolor="FFC23D", etap4=36, pioruny=18, gwiazdki=26, konfetti=60, promienie=4.0, slup=9.0, blysk=1.7, drzazgi=26),
}
KAM1 = ((0, -10.2, 3.4), (0, 0, 2.15))
KAM2 = ((0, -11.6, 3.6), (0, 0, 2.1))
KAM3 = ((0, -14.4, 3.9), (0, 0, 2.15))
PULA = {   # pety jajka od najczęstszego (kolejność rzadkości jak w RANGA; swiat/pety_proba/ustawienia.json)
    "las": ("zoledziak", "mchowy_slimak", "lisciolis", "swietlikowka", "jelonek_gaju"),
    "bagno": ("palkus", "nenufarek", "wazeczka", "ognik", "perlowa_wydra"),
    "dzungla": ("ananasik", "leniwczyk", "tukanik", "posazek", "jaguarek"),
}
UKLADY = {}
for _b, _p in PULA.items():
    for _i, _n in enumerate(("common", "uncommon", "rare", "epic", "legendary")):
        UKLADY["%s_x1_%s" % (_b, _n)] = dict(biom=_b, jajka=[(0.0, list(RANGA)[_i], _p[_i])], kamera=KAM1)
    UKLADY[_b + "_x2"] = dict(biom=_b, jajka=[(-1.75, "pospolity", _p[0]), (1.75, "rzadki", _p[2])], kamera=KAM2)
    UKLADY[_b + "_x3"] = dict(biom=_b, jajka=[(-3.3, "zwykly", _p[1]), (0.0, "legendarny", _p[4]), (3.3, "epicki", _p[3])], kamera=KAM3)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def jasniej(h, ile):
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join("%02X" % int(x + (255 - x) * ile) for x in c)


# ------------------------------------------------------------------ materiały
def nowy_mat(nazwa):
    m = bpy.data.materials.new(nazwa)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m


def przezroczysty(m):
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"


def mat_prosty(nazwa, kolor, rough=0.55, emis=None, emis_moc=0.0):
    m = nowy_mat(nazwa)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(kolor)
    b.inputs["Roughness"].default_value = rough
    if emis:
        b.inputs["Emission Color"].default_value = hexc(emis)
        b.inputs["Emission Strength"].default_value = emis_moc
    return m


def mat_miekki(nazwa, kolor, moc, tryb="fresnel", pot=1.5):
    """Miękkie światło: Mix(Transparent, Emission), czynnik = wartość (animowana) × zanik.
    tryb: fresnel (brzegi bryły gasną), pion (fresnel + zanik ku górze), uv (zanik wzdłuż V), plaski."""
    m = nowy_mat(nazwa)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    wy = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc(kolor)
    em.inputs["Strength"].default_value = moc
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    val = nt.nodes.new("ShaderNodeValue")
    val.outputs[0].default_value = 0.0
    cz = val.outputs[0]

    def dzialanie(op, a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]
    if tryb in ("fresnel", "pion"):
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        cz = dzialanie("MULTIPLY", cz, dzialanie("POWER", dzialanie("SUBTRACT", 1.0, lw.outputs["Facing"]), pot))
    if tryb in ("pion", "uv"):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated" if tryb == "pion" else "UV"], sep.inputs[0])
        os_ = sep.outputs["Z" if tryb == "pion" else "Y"]
        cz = dzialanie("MULTIPLY", cz, dzialanie("POWER", dzialanie("SUBTRACT", 1.0, os_), 1.0 if tryb == "pion" else pot))
    if tryb == "uvx":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sep.inputs[0])
        cz = dzialanie("MULTIPLY", cz, dzialanie("POWER", sep.outputs["X"], pot))
    nt.links.new(cz, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], wy.inputs["Surface"])
    przezroczysty(m)
    return m, val.outputs[0]


def mat_skorupy(nazwa):
    m = nowy_mat(nazwa)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    try:
        b.inputs["Specular IOR Level"].default_value = 0.22
    except Exception:
        pass
    tk = nt.nodes.new("ShaderNodeTexImage")
    tk.image = bpy.data.images.load(os.path.join(TU, "tekstury", UKLADY[UKLAD]["biom"] + "_kolor.png"), check_existing=True)
    tb = nt.nodes.new("ShaderNodeTexImage")
    tb.image = bpy.data.images.load(os.path.join(TU, "tekstury", UKLADY[UKLAD]["biom"] + "_blask.png"), check_existing=True)
    tb.image.colorspace_settings.name = "Non-Color"
    nt.links.new(tk.outputs["Color"], b.inputs["Base Color"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = hexc(BM["energia"])
    nt.links.new(tb.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.3
    return m, b, mix.inputs[6]


KONTUR = None


def obrys(ob, grubosc=0.022):
    """Kreskówkowy obrys: odwrócona powłoka (Solidify z odwróconymi normalnymi, ciemny materiał z cullingiem)."""
    ob.data.materials.append(KONTUR)
    s = ob.modifiers.new("Obrys", "SOLIDIFY")
    s.thickness = grubosc
    s.offset = 1.0
    s.use_flip_normals = True
    s.use_rim = False
    s.material_offset = len(ob.data.materials) - 1


# ------------------------------------------------------------------ siatki
def b3(p):
    """Układ ksztalt.py (Y w górę, przód +Z) → Blender (Z w górę, przód −Y)."""
    return (p[0], -p[2], p[1])


def podlacz(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def kawalek(nazwa, rzedy, wysrodkuj=False):
    """Kawałek skorupy z rzędów [(theta, alfa, U)] (ksztalt.Podzial). Zwraca (obiekt, środek); z `wysrodkuj`
    początek obiektu leży w środku kawałka (obrót w locie wokół własnego środka)."""
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    uvw = bm.loops.layers.uv.new("UV")
    siatka = [[bm.verts.new(b3(K.punkt(t, a))) for t, a, _ in rz] for rz in rzedy]
    for k in range(len(rzedy) - 1):
        for j in range(len(rzedy[k]) - 1):
            rogi = [(k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j)]
            try:
                f = bm.faces.new([siatka[a][b] for a, b in rogi])
            except ValueError:
                continue
            for loop, (a, b) in zip(f.loops, rogi):
                t, _, U = rzedy[a][b]
                loop[uvw].uv = (U, 1.0 - t / math.pi * K.V_MAX)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    sr = Vector(b3(K.srodek()))
    zle = [f for f in bm.faces if (f.calc_center_median() - sr).dot(f.normal) < 0]
    if zle:
        bmesh.ops.reverse_faces(bm, faces=zle)
    for f in bm.faces:
        f.smooth = True
    c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    if wysrodkuj:
        bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
    bm.to_mesh(me)
    bm.free()
    return podlacz(bpy.data.objects.new(nazwa, me)), c


def ksztalt_2d(nazwa, punkty, grubosc, mat):
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in punkty])
    bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    s = ob.modifiers.new("Grubosc", "SOLIDIFY")
    s.thickness = grubosc
    s.offset = 0.0
    return ob


KROKI_LISCIA = 24                    # eksport.py bierze mniej (telefony)


def lisc(nazwa, dl, szer, mat, zgiecie=-30):
    n = KROKI_LISCIA
    pr = [(szer * (math.sin(math.pi * i / n) ** 0.85) * (1.0 - 0.3 * i / n), dl * i / n) for i in range(1, n)]
    pkt = [(0.0, 0.0)] + pr + [(0.0, dl)] + [(-x, y) for x, y in reversed(pr)]
    ob = ksztalt_2d(nazwa, pkt, 0.045, mat)
    zg = ob.modifiers.new("Zgiecie", "SIMPLE_DEFORM")
    zg.deform_method = "BEND"
    zg.deform_axis = "X"
    zg.angle = math.radians(zgiecie)
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    obrys(ob, 0.016)
    return ob


def kula(nazwa, r, mat, loc=(0, 0, 0), seg=24, skala=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), radius=r, location=loc)
    ob = bpy.context.active_object
    ob.name = nazwa
    ob.scale = skala
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def walec_od_dolu(nazwa, r, mat, wierz=32):
    """Walec o wysokości 1 stojący na z = 0 (skala Z = wysokość)."""
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=wierz, radius1=r, radius2=r * 0.82, depth=1.0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    return ob


def krysztal(nazwa, h, r, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=r, radius2=r * 0.75, depth=h, location=(0, 0, h / 2))
    ob = bpy.context.active_object
    ob.name = nazwa
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gora = [v for v in bm.verts if v.co.z > h / 2 - 1e-4]
    czub = bm.verts.new((0, 0, h * 0.9))
    for f in [f for f in bm.faces if all(v in gora for v in f.verts)]:
        bm.faces.remove(f)
    for e in [e for e in bm.edges if all(v in gora for v in e.verts)]:
        bm.faces.new((e.verts[0], e.verts[1], czub))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.materials.append(mat)
    obrys(ob, 0.014)
    return ob


def grzyb(nazwa, h, r, m_trzon, m_kap, m_kropka):
    """Świecący grzybek z ikony: jasny trzon, błękitny kapelusz z białymi kropkami. Zwraca pusty obiekt-rodzica."""
    rodzic = podlacz(bpy.data.objects.new(nazwa, None))
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r * 0.42, radius2=r * 0.3, depth=h, location=(0, 0, h / 2))
    t = bpy.context.active_object
    t.data.materials.append(m_trzon)
    for p in t.data.polygons:
        p.use_smooth = True
    obrys(t, 0.014)
    me = bpy.data.meshes.new(nazwa + "Kap")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    wyn = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -r * 0.12),
                                 plane_no=(0, 0, -1), clear_outer=True)
    brzeg = [e for e in wyn["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if brzeg:
        bmesh.ops.edgeloop_fill(bm, edges=brzeg)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.98 or f.normal.z > 0
    bm.to_mesh(me)
    bm.free()
    k = podlacz(bpy.data.objects.new(nazwa + "Kap", me))
    k.data.materials.append(m_kap)
    k.scale = (1.0, 1.0, 0.8)
    k.location = (0, 0, h + r * 0.02)
    obrys(k, 0.016)
    czesci = [t, k]
    for az, wz, rr in ((250, 52, 0.27), (302, 26, 0.21), (206, 28, 0.2), (338, 60, 0.17), (268, 14, 0.16), (90, 40, 0.22)):
        a, w = math.radians(az), math.radians(wz)
        p = Vector((r * math.cos(w) * math.cos(a), r * math.cos(w) * math.sin(a), r * 0.8 * math.sin(w)))
        d = kula(nazwa + "Kropka", r * rr, m_kropka, (p.x, p.y, h + r * 0.02 + p.z), 10, (1, 1, 0.55))
        d.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector((p.x, p.y, p.z / 0.8)).normalized()).to_euler()
        czesci.append(d)
    for ob in czesci:
        ob.parent = rodzic
    return rodzic


def plaszczyzna(nazwa, bok, mat):
    """Kwadrat w płaszczyźnie XY (normalna +Z) — z ograniczeniem „kopiuj obrót kamery” patrzy w kamerę."""
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    uvw = bm.loops.layers.uv.new("UV")
    h = bok / 2
    f = bm.faces.new([bm.verts.new(p) for p in ((-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0))])
    for loop, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uvw].uv = uv
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    return ob


def promienie(nazwa, ile, dlug, mat, waskie=1.0):
    """Miękkie promienie za petem: wachlarz wąskich trójkątów w płaszczyźnie XY (V = odległość od środka)."""
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    uvw = bm.loops.layers.uv.new("UV")
    for i in range(ile):
        a = 2 * math.pi * i / ile
        pol = math.pi / ile * (0.62 if i % 2 else 0.42) * waskie
        d = dlug * (1.0 if i % 2 else 0.78)
        pts = [(0.0, 0.0, 0.0), (d * math.cos(a - pol), d * math.sin(a - pol), 0.0), (d * math.cos(a + pol), d * math.sin(a + pol), 0.0)]
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        for loop, uv in zip(f.loops, ((0.5, 0.0), (0.0, 1.0), (1.0, 1.0))):
            loop[uvw].uv = uv
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    return ob


# ------------------------------------------------------------------ animacja
def klucz(ob, co, f, wart=None):
    if wart is not None:
        setattr(ob, co, wart)
    ob.keyframe_insert(co, frame=f)


def wk(gniazdo, f, wart):
    gniazdo.default_value = wart
    gniazdo.keyframe_insert("default_value", frame=f)


def kk(gniazdo, f, hexk):
    gniazdo.default_value = hexc(hexk)
    gniazdo.keyframe_insert("default_value", frame=f)


def pojaw(ob, f0, f1, skala=(1, 1, 1)):
    """Obiekt widać tylko w klatkach f0..f1 (skala 0 poza nimi)."""
    klucz(ob, "scale", f0 - 1, (0, 0, 0))
    klucz(ob, "scale", f0, skala)
    klucz(ob, "scale", f1, skala)
    klucz(ob, "scale", f1 + 1, (0, 0, 0))


def stan_jaja(f, wybuch, kliki):
    """Jajko przed wybuchem: obrót (x, y w stopniach), skala (bok, pion), blask pęknięć, rozchylenie czubka [m]."""
    if f < S2:
        amp, cz, bl = 1.3, 1.2, 0.35
    elif f < S3:
        amp, cz, bl = 3.2, 2.3, 2.4
    elif f < S4:
        amp, cz, bl = 5.5, 2.9, 6.5
    else:
        t = (f - S4) / float(wybuch - S4)
        amp, cz, bl = 7.5 + 4.0 * t, 3.3, 10.0 + 8.0 * t
    rx, ry = amp * math.sin(f * cz), amp * 0.8 * math.sin(f * cz * 1.23 + 1)
    sz = 1.0
    for p in kliki:
        if p <= f < p + 8:
            t = (f - p) / 8.0
            sz = 1 - 0.1 * math.sin(math.pi * t)
            bl += 4.5 * math.sin(math.pi * t)
    if f >= wybuch - 7:
        sz = 1 - 0.17 * ((f - (wybuch - 7)) / 7.0)
    roz = 0.0
    if f >= S3:
        roz = 0.035 * min(1.0, (f - S3) / float(S4 - S3))
    if f >= S4:
        roz = 0.035 + 0.12 * ((f - S4) / float(wybuch - S4))
    hop = 0.0
    for nr, p in enumerate(kliki):                    # po każdym kliknięciu jajko podskakuje (za każdym razem wyżej)
        if p + 3 <= f <= p + 10 and f < wybuch - 7:
            t = (f - p - 3) / 7.0
            hop = (0.1 + 0.055 * nr) * math.sin(math.pi * t)
            sz += 0.07 * math.sin(math.pi * t)
    return rx, ry, 1 + (1 - sz) * 0.6, sz, bl * (0.88 + 0.12 * math.sin(f * 1.7)), roz, hop


def stan_peta(t, LOT):
    """Pet względem podstawy jajka w klatce t po wybuchu: (y, z, skala bok, skala pion)."""
    if t < ODSLONA:                                   # świecąca sylwetka w skorupie
        s = 0.85 * sprezyna((t - 6) / 8.0)
        return 0.0, 1.6 + 0.45 * min(1.0, max(0.0, (t - 6) / 10.0)) + 0.04 * math.sin(t * 0.5), s, s
    if t < OPADANIE:                                  # wyskok i triumf w powietrzu
        u = min(1.0, (t - ODSLONA) / 12.0)
        wzn = 1 - (1 - u) ** 3
        s = 0.85 + 0.15 * wzn
        if t < ODSLONA + 8:
            s *= 1 + 0.25 * math.sin(math.pi * (t - ODSLONA) / 8.0)
        return 0.0, 2.05 + 1.0 * wzn + 0.08 * math.sin((t - ODSLONA) * 0.26), s, s
    if t < LADOWANIE:                                 # opada na gniazdo
        u = (t - OPADANIE) / float(LADOWANIE - OPADANIE)
        u = u * u * (3 - 2 * u)
        return -0.2 * u, 3.05 - 1.9 * u, 1.0, 1.0
    if t < LOT:                                       # siedzi: lądowanie z przysiadem, potem wesoło podskakuje
        k = t - LADOWANIE
        if k < 6:
            g = math.sin(math.pi * k / 6.0)
            return -0.2, 1.15 - 0.06 * g, 1 + 0.12 * g, 1 - 0.14 * g
        if t >= LOT - 4:
            g = (t - (LOT - 4)) / 4.0
            return -0.2, 1.15 - 0.07 * g, 1 + 0.1 * g, 1 - 0.14 * g
        return -0.2, 1.15 + 0.1 * abs(math.sin((k - 6) * 0.42)), 1.0, 1.0
    u = min(1.0, (t - LOT) / 16.0)                    # leci do gracza (w stronę kamery, w prawo)
    return -0.2 - 6.5 * u * u, 1.15 + 2.45 * u, 1 + 0.9 * u, 1 + 0.9 * u


def sprezyna(t):
    if t <= 0:
        return 0.0
    if t >= 1:
        return 1.0
    return 1 - (1 - t) ** 3 * (1 - 3.2 * t)


def drobina(nazwa, r, mat, skala=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = nazwa
    ob.scale = skala
    ob.data.materials.append(mat)
    return ob


def iskry(nazwa, ile, srodek, f_od, f_do, v, mat, zycie=(14, 26), graw=0.0, rozm=(0.025, 0.06), skala=(1, 1, 1), obrot=False):
    """Drobiny wylatujące promieniście z powierzchni jajka (iskry, odłamki skorupy)."""
    for _ in range(ile):
        a = R.uniform(0, 2 * math.pi)
        kier = Vector((math.cos(a), R.uniform(-0.45, 0.25), math.sin(a) + 0.15)).normalized()
        p0 = srodek + Vector((kier.x * 0.85, kier.y * 0.6, kier.z * 1.2))
        ob = drobina(nazwa, R.uniform(*rozm), mat, skala)
        sk = tuple(ob.scale)
        f0, zy, vv = R.randint(f_od, f_do), R.randint(*zycie), R.uniform(*v)
        os_o = Vector((R.uniform(-9, 9), R.uniform(-9, 9), R.uniform(-9, 9)))
        klucz(ob, "scale", f0 - 1, (0, 0, 0))
        klucz(ob, "scale", f0 + 2, sk)
        klucz(ob, "scale", f0 + int(zy * 0.7), sk)
        klucz(ob, "scale", f0 + zy, (0, 0, 0))
        for f in range(f0, f0 + zy + 1, 3):
            t = (f - f0) / FPS
            p = p0 + kier * vv * t + Vector((0, 0, -graw * t * t))
            p.z = max(p.z, 0.1)
            klucz(ob, "location", f, p)
            if obrot:
                klucz(ob, "rotation_euler", f, Euler(os_o * t))


def wstazka(nazwa, punkty, szer0, mat):
    """Płaska wstążka w płaszczyźnie XZ przez punkty (zwęża się ku końcowi)."""
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    n = len(punkty) - 1
    brzegi = []
    for i, p in enumerate(punkty):
        a, b = punkty[max(0, i - 1)], punkty[min(n, i + 1)]
        st = (b - a).normalized()
        pr = Vector((-st.z, 0, st.x))
        w = szer0 * (1 - 0.85 * i / n)
        brzegi.append((bm.verts.new(p + pr * w), bm.verts.new(p - pr * w)))
    for i in range(n):
        bm.faces.new((brzegi[i][0], brzegi[i + 1][0], brzegi[i + 1][1], brzegi[i][1]))
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    return ob


def piorun(nazwa, kat, dlug, mat_rdzen, mat_poswiata):
    """Wyładowanie od skorupy na zewnątrz: łamana z odgałęzieniem, jasny rdzeń i szersza poświata."""
    kier, pr = Vector((math.cos(kat), 0, math.sin(kat))), Vector((-math.sin(kat), 0, math.cos(kat)))
    p0 = Vector((0.86 * math.cos(kat), 0, 1.22 * math.sin(kat)))
    pts = [p0 + kier * dlug * i / 8.0 + pr * (0 if i == 0 else R.uniform(-1, 1) * 0.13 * dlug) for i in range(9)]
    k2 = kat + R.choice((-0.75, 0.75))
    kier2 = Vector((math.cos(k2), 0, math.sin(k2)))
    gal = [pts[3] + kier2 * dlug * 0.45 * i / 4.0 + pr * (0 if i == 0 else R.uniform(-1, 1) * 0.07 * dlug) for i in range(5)]
    rodzic = podlacz(bpy.data.objects.new(nazwa, None))
    for p, gr in ((pts, 1.0), (gal, 0.7)):
        for mat, szer in ((mat_poswiata, 0.12 * gr), (mat_rdzen, 0.04 * gr)):
            w = wstazka(nazwa + "W", p, szer, mat)
            w.parent = rodzic
            if mat is mat_rdzen:
                w.location = (0, -0.02, 0)
    return rodzic


def gwiazdka(nazwa, r, mat):
    """Czteroramienna iskierka (sparkle) w płaszczyźnie XY."""
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    pts = []
    for i in range(8):
        a = math.pi / 4 * i
        d = r if i % 2 == 0 else r * 0.2
        pts.append(bm.verts.new((d * math.cos(a + math.pi / 2), d * math.sin(a + math.pi / 2), 0)))
    f = bm.faces.new(pts)
    bmesh.ops.triangulate(bm, faces=[f])
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    return ob


def do_kamery(ob, kam):
    og = ob.constraints.new("COPY_ROTATION")
    og.target = kam
    return ob


def na_okregu(ob, x, az, odl, z=0.1, rot=None):
    a = math.radians(az)
    ob.location = (x + odl * math.cos(a), odl * math.sin(a), z)
    ob.rotation_euler = rot or Euler((math.radians(R.uniform(-8, 8)), math.radians(R.uniform(-8, 8)), R.uniform(0, 6.28)))
    return ob


def wieniec(n, x, ile, mat1, mat2, dl1=(0.85, 1.1), dl2=(0.62, 0.8), z=0.12):
    """Wieniec liści wokół jaja: dłuższe na zewnątrz, krótsze i bardziej stojące wewnątrz."""
    liscie = []
    for i in range(ile):
        wewn = i % 2
        az = 360.0 * i / ile + R.uniform(-5, 5)
        dl = R.uniform(*dl2) if wewn else R.uniform(*dl1)
        l = lisc(n + "Lisc%d" % i, dl, dl * 0.36, mat2 if wewn else mat1, -42 if wewn else -28)
        a = math.radians(az)
        odl = 0.66 if wewn else 0.86
        l.location = (x + odl * math.cos(a), odl * math.sin(a), z + 0.08 if wewn else z)
        l.rotation_euler = Euler((math.radians(R.uniform(34, 46) if wewn else R.uniform(10, 22)), 0, a - math.pi / 2), "ZXY")
        liscie.append(l)
    return liscie


def gniazdo_las(n, x):
    m_mech = mat_prosty(n + "Mech", "5FBF52", 0.9)
    m_trzon = mat_prosty(n + "Trzon", "CFF7FF", 0.4, emis="7FEBFF", emis_moc=1.1)
    m_kap = mat_prosty(n + "Kap", "49B4F2", 0.35, emis="3FA8F0", emis_moc=0.5)
    m_kropka = mat_prosty(n + "Kropka", "FFFFFF", 0.4, emis="E8FBFF", emis_moc=0.9)
    m_kr = mat_prosty(n + "Krysztal", BM["odlamek"], 0.25, emis="58EDE0", emis_moc=1.4)
    obrys(kula(n + "MchoweGniazdo", 1.22, m_mech, (x, 0, 0.04), 32, (1, 1, 0.2)), 0.02)
    liscie = wieniec(n, x, 22, mat_prosty(n + "Lisc", "1F7A45", 0.6), mat_prosty(n + "Lisc2", "37A04E", 0.6))
    for az, odl, h, r in ((224, 1.18, 0.5, 0.4), (250, 1.42, 0.26, 0.25), (318, 1.22, 0.4, 0.34)):
        na_okregu(grzyb(n + "Grzyb", h, r, m_trzon, m_kap, m_kropka), x, az, odl)
    for az, odl, h in ((200, 1.55, 0.2), (282, 1.6, 0.26), (338, 1.5, 0.18), (268, 1.25, 0.16)):
        na_okregu(krysztal(n + "Odlamek", h, h * 0.42, m_kr), x, az, odl, 0.04,
                  Euler((math.radians(R.uniform(-25, 25)), math.radians(R.uniform(-25, 25)), R.uniform(0, 6.28))))
    return liscie


def rura(nazwa, punkty, grubosc, mat):
    """Gładka rura przez punkty (zwęża się ku końcom) — korzenie i łodygi."""
    cu = bpy.data.curves.new(nazwa, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = grubosc, 4, 8
    sp = cu.splines.new("NURBS")
    sp.points.add(len(punkty) - 1)
    m = len(punkty) - 1
    for i, p in enumerate(punkty):
        sp.points[i].co = (p[0], p[1], p[2], 1)
        sp.points[i].radius = 0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.12 + i / float(m) * 0.88)) ** 0.7 if m > 2 else 1.0
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(punkty))
    ob = podlacz(bpy.data.objects.new(nazwa, cu))
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    ob.data.materials.append(mat)
    for f in ob.data.polygons:
        f.use_smooth = True
    obrys(ob, 0.02)
    return ob


def palka(n, h, m_lodyga, m_kolba, m_szpic):
    """Pałka wodna z ikony: łodyga, brązowa kolba, szpic. Zwraca pusty obiekt-rodzica (stoi na z = 0)."""
    rodzic = podlacz(bpy.data.objects.new(n + "Palka", None))
    czesci = [rura(n + "Lodyga", [(0, 0, 0), (0.02, 0, h * 0.3), (0, 0, h * 0.7)], 0.035, m_lodyga)]
    k = kula(n + "Kolba", 0.15, m_kolba, (0, 0, h * 0.83), 24, (1, 1, 1.75))
    obrys(k, 0.022)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.035, radius2=0.004, depth=0.24, location=(0, 0, h * 0.83 + 0.34))
    s = bpy.context.active_object
    s.data.materials.append(m_szpic)
    obrys(s, 0.012)
    pol = kula(n + "KolbaPolysk", 0.035, mat_prosty(n + "Polysk", "F0B080", 0.3), (-0.07, -0.12, h * 0.83 + 0.1), 10, (0.7, 0.5, 2.0))
    for ob in czesci + [k, s, pol]:
        ob.parent = rodzic
    return rodzic


def gniazdo_bagno(n, x):
    obrys(kula(n + "Bloto", 1.25, mat_prosty(n + "Bloto", "3E5A58", 0.5), (x, 0, 0.02), 32, (1, 1, 0.17)), 0.02)
    m_kor, m_kor2 = mat_prosty(n + "Korzen", "2F3F63", 0.6), mat_prosty(n + "Korzen2", "3D5078", 0.6)
    ile = 13
    for i in range(ile):                              # korzenie oplatają dół jaja i wychodzą na boki
        a0 = 2 * math.pi * i / ile + R.uniform(-0.12, 0.12)
        zn = 1 if i % 2 else -1
        pts = []
        for k, (odl, z, skret) in enumerate(((0.82, 0.34, -0.5), (0.95, 0.4, -0.2), (1.12, 0.22, 0.1), (1.34, 0.12, 0.32),
                                             (1.55 + R.uniform(0, 0.25), 0.1, 0.5), (1.75 + R.uniform(0, 0.2), 0.16, 0.56))):
            a = a0 + zn * skret
            pts.append((x + odl * math.cos(a), odl * math.sin(a), z))
        rura(n + "Korzen%d" % i, pts, R.uniform(0.075, 0.115), m_kor2 if i % 3 == 0 else m_kor)
    m_tr, m_ko, m_sz = mat_prosty(n + "Lodyga", "4F8F3C", 0.6), mat_prosty(n + "KolbaB", "9A5326", 0.5), mat_prosty(n + "Szpic", "C98A4A", 0.6)
    for az, odl, h in ((197, 1.4, 1.75), (222, 1.3, 1.5), (343, 1.42, 1.85)):
        p = na_okregu(palka(n, h, m_tr, m_ko, m_sz), x, az, odl, 0.05)
        p.rotation_euler = Euler((math.radians(-3), math.radians(-7 if az < 270 else 8), 0))
    m_t1, m_t2 = mat_prosty(n + "Trawa", "3F8A38", 0.6), mat_prosty(n + "Trawa2", "67B545", 0.6)
    liscie = []
    for az, ile in ((204, 6), (338, 5), (20, 4), (160, 4)):
        for i in range(ile):
            dl = R.uniform(0.7, 1.25)
            l = lisc(n + "Zdzblo", dl, 0.085, m_t2 if i % 2 else m_t1, -38)
            a = math.radians(az + (i - ile / 2.0) * 7)
            l.location = (x + 1.42 * math.cos(a), 1.42 * math.sin(a), 0.06)
            l.rotation_euler = Euler((math.radians(R.uniform(48, 76)), 0, a - math.pi / 2 + R.uniform(-0.8, 0.8)), "ZXY")
            liscie.append(l)
    m_trz = mat_prosty(n + "Trzon", "EAD9B8", 0.5)
    m_kap = mat_prosty(n + "Kap", "8E3FC4", 0.35, emis="7A2FB8", emis_moc=0.35)
    m_kr = mat_prosty(n + "Kropka", "FFFFFF", 0.4, emis="F4E8FF", emis_moc=0.6)
    for az, odl, h, r in ((312, 1.34, 0.46, 0.37), (291, 1.55, 0.26, 0.24), (240, 1.62, 0.2, 0.19)):
        na_okregu(grzyb(n + "Grzyb", h, r, m_trz, m_kap, m_kr), x, az, odl, 0.06)
    m_b = mat_prosty(n + "Babel", "B8FF6A", 0.15, emis="9BFF2E", emis_moc=0.9)
    for az, odl, r in ((262, 1.72, 0.1), (270, 1.86, 0.06), (256, 1.9, 0.045), (325, 1.85, 0.07)):
        a = math.radians(az)
        obrys(kula(n + "Babel", r, m_b, (x + odl * math.cos(a), odl * math.sin(a), 0.06), 14), 0.012)
    return liscie


def monstera(nazwa, dl, szer, mat):
    """Liść monstery: serce z głębokimi wcięciami po obu stronach, wzdłuż osi +Y."""
    wc = ((0.26, 0.34), (0.44, 0.26), (0.61, 0.26), (0.77, 0.3))       # położenie i głębokość wcięć
    prawa = []
    m = 120
    for i in range(1, m):
        t = i / float(m)
        w = szer * (math.sin(math.pi * t ** 0.72) ** 0.75) * (1.0 - 0.15 * t)
        y = dl * t - 0.14 * dl * (w / szer) * (1 - t)          # nasada w kształcie serca; liczone przed wcięciami
        for p, g in wc:
            w *= 1 - (1 - g) * max(0.0, 1 - abs(t - p) / 0.03) ** 0.7
        prawa.append((max(w, 0.012), y))
    # pasy od nerwu do brzegu (wielokąt z wcięciami triangulował się przez szczeliny)
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    nerw = [bm.verts.new((0, dl * i / float(m), 0)) for i in range(m + 1)]
    for zn in (1, -1):
        br = [nerw[0]] + [bm.verts.new((zn * x, y, 0)) for x, y in prawa] + [nerw[m]]
        for i in range(m):
            w = [v for k, v in enumerate((nerw[i], br[i], br[i + 1], nerw[i + 1])) if v not in (nerw[i], br[i], br[i + 1], nerw[i + 1])[:k]]
            if len(w) > 2:
                bm.faces.new(w if zn > 0 else w[::-1])
    bm.to_mesh(me)
    bm.free()
    ob = podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    gr = ob.modifiers.new("Grubosc", "SOLIDIFY")
    gr.thickness, gr.offset = 0.045, 0.0
    zg = ob.modifiers.new("Zgiecie", "SIMPLE_DEFORM")
    zg.deform_method, zg.deform_axis, zg.angle = "BEND", "X", math.radians(-30)
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    obrys(ob, 0.016)
    return ob


def kwiat(n, r, m_pl, m_sr):
    """Różowy kwiat z ikony: pięć szerokich płatków i żółty słupek; leży w płaszczyźnie XY, przodem do +Z."""
    rodzic = podlacz(bpy.data.objects.new(n + "Kwiat", None))
    for i in range(5):
        p = lisc(n + "Platek", r, r * 0.42, m_pl, 26)
        p.rotation_euler = Euler((math.radians(12), 0, 2 * math.pi * i / 5), "ZXY")
        p.parent = rodzic
    k = kula(n + "Slupek", r * 0.13, m_sr, (0, 0, r * 0.16), 14, (1, 1, 2.0))
    obrys(k, 0.012)
    k.parent = rodzic
    return rodzic


def walec(nazwa, r, h, z, mat, wierz=48, faza=0.04):
    bpy.ops.mesh.primitive_cylinder_add(vertices=wierz, radius=r, depth=h, location=(0, 0, z + h / 2))
    ob = bpy.context.active_object
    ob.name = nazwa
    ob.data.materials.append(mat)
    for f in ob.data.polygons:
        f.use_smooth = len(f.vertices) == 4
    b = ob.modifiers.new("Faza", "BEVEL")
    b.width, b.segments = faza, 2
    obrys(ob, 0.022)
    return ob


def gniazdo_dzungla(n, x):
    m_k, m_k2 = mat_prosty(n + "Kamien", "B9AE93", 0.8), mat_prosty(n + "Kamien2", "8E8A78", 0.8)
    m_tu, m_tj = mat_prosty(n + "Fryz", "2E9C9A", 0.6), mat_prosty(n + "FryzJ", "8FE3D4", 0.5)
    for ob in (walec(n + "Cokol", 1.16, 0.3, 0.0, m_k2), walec(n + "CokolPas", 1.2, 0.17, 0.07, m_tu, faza=0.015),
               walec(n + "CokolBlat", 1.22, 0.13, 0.27, m_k)):
        ob.location.x = x
    for i in range(22):                               # fryz z trójkątów
        a = 2 * math.pi * i / 22
        t = ksztalt_2d(n + "Trojkat", [(-0.12, -0.065), (0.12, -0.065), (0, 0.07)], 0.02, m_tj)
        t.location = (x + 1.205 * math.cos(a), 1.205 * math.sin(a), 0.155)
        t.rotation_euler = Euler((math.pi / 2, 0, a + math.pi / 2))
    obrys(kula(n + "Mech", 0.8, mat_prosty(n + "Mech", "5DB548", 0.9), (x, 0, 0.38), 28, (1, 1, 0.14)), 0.016)
    m1, m2 = mat_prosty(n + "Monstera", "1E8A4E", 0.5), mat_prosty(n + "Monstera2", "35A85A", 0.5)
    liscie = []
    # liście przodem do widza, jak na ikonie: (x, głębokość, wysokość nasady, długość, odchylenie w bok, pochylenie)
    for i, (dx, y, z, dl, bok, poch) in enumerate(((-1.0, -0.45, 0.2, 1.5, -42, 78), (1.0, -0.45, 0.2, 1.55, 40, 78), (-1.1, 0.1, 0.1, 1.35, -74, 70),
                                                   (1.1, 0.1, 0.1, 1.35, 76, 70), (-0.75, 0.75, 0.3, 1.5, -20, 84), (0.75, 0.75, 0.3, 1.5, 20, 84),
                                                   (-0.95, -1.1, 0.06, 0.95, -112, 40), (0.95, -1.15, 0.06, 0.9, 116, 40))):
        l = monstera(n + "Monstera%d" % i, dl, dl * 0.42, m2 if i in (1, 2, 5, 6) else m1)
        l.location = (x + dx, y, z)
        l.rotation_euler = Euler((math.radians(poch), math.radians(bok), 0))
        liscie.append(l)
    m_kr, m_kr2 = mat_prosty(n + "Krysztal", "FF9A2E", 0.25, emis="FF8A1E", emis_moc=0.7), mat_prosty(n + "Krysztal2", "F2683A", 0.25, emis="E8501E", emis_moc=0.6)
    for az, odl, h, ry, m in ((226, 1.42, 0.85, -4, m_kr), (214, 1.6, 0.58, -20, m_kr2), (238, 1.58, 0.55, 12, m_kr),
                              (250, 1.5, 0.3, 18, m_kr2), (352, 1.75, 0.3, 10, m_kr)):
        na_okregu(krysztal(n + "Krysztal", h, h * 0.23, m), x, az, odl, 0.02, Euler((math.radians(6), math.radians(ry), R.uniform(0, 1))))
    m_pl, m_sr = mat_prosty(n + "Platki", "F2619A", 0.5, emis="F2619A", emis_moc=0.12), mat_prosty(n + "Slupek", "FFC23D", 0.5)
    for az, odl, r, z, pochyl in ((312, 1.48, 0.5, 0.36, 62), (334, 1.78, 0.26, 0.2, 52), (262, 1.66, 0.22, 0.14, 48)):
        a = math.radians(az)
        k = kwiat(n, r, m_pl, m_sr)
        k.location = (x + odl * math.cos(a), odl * math.sin(a), z)
        k.rotation_euler = Euler((math.radians(pochyl), 0, math.radians((az - 270) * 0.5)))
    return liscie


GNIAZDA = {"las": gniazdo_las, "bagno": gniazdo_bagno, "dzungla": gniazdo_dzungla}


def jajko(nr, x, rzadkosc, pet, wybuch, kliki, kam, koniec, LOT):
    """Jedno jajko z ozdobami, animacją wyklucia w 9 etapach i efektami swojej rzadkości. Zwraca pusty obiekt peta."""
    ef = EFEKT[rzadkosc]
    ranga = RANGA[rzadkosc]
    kol, kol_j, kol_jj = ef["kolor"], jasniej(ef["kolor"], 0.5), jasniej(ef["kolor"], 0.8)
    n = "J%d" % nr
    B = wybuch
    m_sk, b_sk, barwa_pekniec = mat_skorupy(n + "Skorupa")
    m_wn = mat_prosty(n + "Wnetrze", BM["wnetrze"], 0.6, emis=jasniej(BM["energia"], 0.45), emis_moc=0.0)
    b_wn = m_wn.node_tree.nodes["Principled BSDF"]
    m_odl = mat_prosty(n + "Odlamek", BM["odlamek"], 0.25, emis=BM["odlamek"], emis_moc=1.0)
    m_drzazga = mat_prosty(n + "Drzazga", BM["drzazga"], 0.6)
    m_skorupka = mat_prosty(n + "Skorupka", BM["skorupka"], 0.6)
    m_iskra_c = mat_prosty(n + "IskraC", jasniej(BM["energia"], 0.8), 0.4, emis=jasniej(BM["energia"], 0.4), emis_moc=3.0)
    m_iskra = mat_prosty(n + "Iskra", kol_jj, 0.4, emis=kol_j, emis_moc=3.0)
    baza = Vector((x, 0.0, BAZA_Z))
    srodek = baza + Vector((0, 0, 1.35))

    liscie = GNIAZDA[UKLADY[UKLAD]["biom"]](n, x)

    # ---- jajo: dół skorupy i sześć kawałków czubka; pusty obiekt w podstawie (drżenie, przysiad)
    jajo = podlacz(bpy.data.objects.new(n + "Jajo", None))
    jajo.location = baza
    pod = K.Podzial(ZIARNO)
    dol, _ = kawalek(n + "ShellBottom", pod.rzedy_dol())
    gora = []
    for prawa in (True, False):
        rz = pod.rzedy_gora(prawa)
        m = len(rz[0]) // 2
        for k, czesc in enumerate(([w[:m + 1] for w in rz[:6]], [w[m:] for w in rz[:6]], rz[5:])):
            ob, c = kawalek(n + "ShellTop%s%d" % ("R" if prawa else "L", k), czesc, True)
            d = Vector((c.x, c.y, 0))
            d = d.normalized() if d.length > 0.05 else Vector((R.uniform(-1, 1), R.uniform(-1, 1), 0)).normalized()
            gora.append((ob, c, (d + Vector((0, 0, 0.55 if k < 2 else 1.3))).normalized(), d))
    for ob in [dol] + [g[0] for g in gora]:
        ob.data.materials.append(m_sk)
        ob.data.materials.append(m_wn)
        s = ob.modifiers.new("Grubosc", "SOLIDIFY")
        s.thickness = K.GRUBOSC
        s.offset = -1.0
        s.material_offset = 1
        s.material_offset_rim = 1
        obrys(ob, 0.045)
        ob.parent = jajo
    dol.location = (0, 0, -K.DOL)
    m_rdzen = mat_prosty(n + "Rdzen", "FFFFFF", 0.4, emis=jasniej(BM["energia"], 0.8), emis_moc=5.0)
    rdzen = kula(n + "Rdzen", 0.62, m_rdzen, (0, 0, 0), 20, (1, 1, 1.25))
    rdzen.parent = jajo
    rdzen.location = (0, 0, 1.25)
    for f, s in ((S3 - 1, 0.0), (S4, 0.55), (B, 0.8), (B + 3, 1.3), (B + 8, 0.0)):
        klucz(rdzen, "scale", f, (s, s, s * 1.25))
    bpy.ops.object.light_add(type="POINT", location=(x, -0.2, BAZA_Z + 1.25))
    swiatlo = bpy.context.active_object
    swiatlo.data.shadow_soft_size = 0.4
    bpy.ops.object.light_add(type="AREA", location=(x - 1.4, -4.2, 3.6))      # własne światło jajka: widać je, gdy świat przygasa
    lampa = bpy.context.active_object
    lampa.data.energy, lampa.data.size = 240, 2.2
    lampa.rotation_euler = (Vector((x, 0, 1.3)) - lampa.location).to_track_quat("-Z", "Y").to_euler()

    # energia: turkus do etapu 3, potem barwa rzadkości (zapowiedź tego, co się wykluje)
    for f, k in ((1, BM["energia"]), (S3, BM["energia"]), (S4, kol if ranga else BM["energia"])):
        kk(barwa_pekniec, f, k)
        c = hexc(jasniej(k, 0.3))
        swiatlo.data.color = (c[0], c[1], c[2])
        swiatlo.data.keyframe_insert("color", frame=f)
    for f in range(1, B + 1):
        rx, ry, sb, sz, bl, _, hop = stan_jaja(f, B, kliki)
        jajo.location = baza + Vector((0, 0, hop))
        jajo.keyframe_insert("location", frame=f)
        jajo.rotation_euler = Euler((math.radians(rx), math.radians(ry), 0))
        jajo.scale = (sb, sb, sz)
        for co in ("rotation_euler", "scale"):
            jajo.keyframe_insert(co, frame=f)
        wk(b_sk.inputs["Emission Strength"], f, bl * BM["moc"])
        swiatlo.data.energy = 30 * bl
        swiatlo.data.keyframe_insert("energy", frame=f)
    for f, s in ((B + 1, (1.12, 1.12, 0.9)), (B + 5, (0.96, 0.96, 1.06)), (B + 9, (1, 1, 1)), (B + OPADANIE - 4, (1, 1, 1)),
                 (B + OPADANIE, (1.2, 1.2, 0.45)), (B + OPADANIE + 5, (0, 0, 0))):      # dół skorupy na końcu się rozsypuje
        jajo.rotation_euler, jajo.scale = Euler((0, 0, 0)), s
        for co in ("rotation_euler", "scale"):
            jajo.keyframe_insert(co, frame=f)
    wk(b_sk.inputs["Emission Strength"], B + 1, 8.0)
    wk(b_sk.inputs["Emission Strength"], B + 34, 1.8)
    wk(b_wn.inputs["Emission Strength"], B, 0.0)
    wk(b_wn.inputs["Emission Strength"], B + 4, 0.7)
    wk(b_wn.inputs["Emission Strength"], koniec, 0.5)
    for f, e in ((B + 2, 1400), (B + 40, 420), (B + LADOWANIE, 160), (B + LOT + 14, 0)):
        swiatlo.data.energy = e
        swiatlo.data.keyframe_insert("energy", frame=f)

    # czubek: w etapach 3–4 kawałki się rozchylają, przy wybuchu lecą na boki, spadają i znikają
    for ob, c, kier, dh in gora:
        start = Vector((0, 0, -K.DOL)) + c
        faza = R.uniform(0, 6.28)
        klucz(ob, "location", S3 - 1, start)
        for f in range(S3, B + 1, 2):
            roz = stan_jaja(f, B, kliki)[5]
            klucz(ob, "location", f, start + kier * roz * (1 + 0.3 * math.sin(f * 1.9 + faza)))
        klucz(ob, "rotation_euler", B, Euler((0, 0, 0)))
        v, vz = dh * R.uniform(2.4, 4.4), R.uniform(2.6, 5.2)
        os_o = Vector((R.uniform(-6, 6), R.uniform(-6, 6), R.uniform(-4, 4)))
        p0 = start + kier * 0.155
        dno = 0.37 - c.z
        for f in range(B + 1, B + 36, 2):
            t = (f - B) / FPS
            p = p0 + Vector((v.x * t, v.y * t, vz * t - 7.0 * t * t))
            lezy = p.z < dno
            p.z = max(p.z, dno)
            klucz(ob, "location", f, p)
            klucz(ob, "rotation_euler", f, Euler(os_o * t))
            if lezy:
                break
        klucz(ob, "scale", B + 24, (1, 1, 1))
        klucz(ob, "scale", B + 36, (0, 0, 0))
    for l in liscie:
        r0 = l.rotation_euler.copy()
        for f, d in ((1, 0.0), (B - 2, 0.05), (B + 4, -0.34), (B + 14, 0.08), (B + 24, 0.0)):
            klucz(l, "rotation_euler", f, Euler((r0.x + d, r0.y, r0.z), "ZXY"))

    # ---- etap 2–4: odłamki przy skorupie, iskry, promienie zza jajka, wyładowania
    iskry(n + "Drobina", 7, srodek, S2, S3 + 10, (0.25, 0.6), m_drzazga, (22, 34), 0.5, (0.035, 0.06), (1, 0.4, 0.8), True)
    iskry(n + "Iskra", 12 + 4 * ranga, srodek, S3, B - 2, (0.5, 1.3), m_iskra_c if not ranga else m_iskra, (12, 22))
    m_fl, a_fl = mat_miekki(n + "Flara", kol_j, 1.15, "uv", 1.3)
    os_fl = do_kamery(podlacz(bpy.data.objects.new(n + "OsFlary", None)), kam)
    os_fl.location = srodek + Vector((0, 0.8, 0))
    flara = promienie(n + "Flara", 22, 3.0 + 0.25 * ranga, m_fl)
    flara.parent = os_fl
    for f, a, s in ((S3 - 1, 0.0, 0.5), (S3 + 10, 0.32, 0.9), (S4, 0.42, 1.0), (S4 + 5, 0.55, 1.12), (B - 1, 0.7, 1.2), (B + 8, 0.0, 1.5)):
        wk(a_fl, f, a)
        klucz(flara, "scale", f, (s, s, s))
    for f in range(S3, B + 9, 6):
        klucz(flara, "rotation_euler", f, Euler((0, 0, (f - S3) * 0.02)))
    m_pr = mat_prosty(n + "Piorun", kol_jj, 0.4, emis=kol_jj, emis_moc=7.0)
    m_pp, a_pp = mat_miekki(n + "PiorunPoswiata", kol_j, 1.3, "plaski")
    a_pp.default_value = 0.45
    terminy = [(f, 2) for f in range(S4, B, 2) for _ in range(1 + (ranga + 1) // 2 + (1 if f > B - 10 else 0))]
    terminy += [(R.randint(B + 3, B + ODSLONA - 4), R.randint(1, 2)) for _ in range(ef["pioruny"] // 3)]
    if ranga >= 3:
        terminy += [(R.randint(S3 + 6, S4), 2) for _ in range(4)]
    for f0, ile in terminy:
        p = piorun(n + "Piorun", R.uniform(0, 2 * math.pi), R.uniform(0.9, 1.9) * (1 + 0.08 * ranga), m_pr, m_pp)
        p.location = srodek + Vector((0, -1.05, 0))
        pojaw(p, f0, f0 + ile - 1)

    # ---- etap 5: wybuch — błysk, smugi, fala po ziemi, iskry, odłamki skorupy i kryształu, kurz
    m_bl, a_bl = mat_miekki(n + "Blysk", "FFFFFF", 1.8, "fresnel", 1.2)
    blysk = kula(n + "Blysk", 1.0, m_bl, srodek)
    klucz(blysk, "scale", B - 1, (0, 0, 0))
    klucz(blysk, "scale", B + 3, tuple([1.0 * ef["blysk"]] * 3))
    klucz(blysk, "scale", B + 12, tuple([1.45 * ef["blysk"]] * 3))
    wk(a_bl, B - 1, 0.0)
    wk(a_bl, B + 1, 0.9)
    wk(a_bl, B + 12, 0.0)
    m_sm, a_sm = mat_miekki(n + "Smugi", jasniej(kol, 0.85), 1.6, "uv", 0.8)
    os_sm = do_kamery(podlacz(bpy.data.objects.new(n + "OsSmug", None)), kam)
    os_sm.location = srodek + Vector((0, -0.5, 0))
    smugi = promienie(n + "Smugi", 34, 4.2 * ef["blysk"], m_sm, 0.45)
    smugi.parent = os_sm
    klucz(smugi, "scale", B - 1, (0.1, 0.1, 0.1))
    klucz(smugi, "scale", B + 5, (1, 1, 1))
    klucz(smugi, "scale", B + 13, (1.25, 1.25, 1.25))
    wk(a_sm, B - 1, 0.0)
    wk(a_sm, B + 1, 0.95)
    wk(a_sm, B + 13, 0.0)
    for i in range(2 if ranga >= 3 else 1):
        m_f, a_f = mat_miekki(n + "Fala%d" % i, kol_j, 1.5, "plaski")
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.07, major_segments=64, minor_segments=8, location=(x, 0, 0.1))
        fala = bpy.context.active_object
        fala.name = n + "Fala%d" % i
        fala.data.materials.append(m_f)
        f0 = B + 1 + i * 8
        zas = 2.0 + 0.5 * ranga + 0.6 * i
        klucz(fala, "scale", f0 - 1, (0.3, 0.3, 0.6))
        klucz(fala, "scale", f0 + 22, (zas, zas, 0.25))
        wk(a_f, f0 - 1, 0.0)
        wk(a_f, f0 + 1, 0.85)
        wk(a_f, f0 + 22, 0.0)
    iskry(n + "IskraW", 22 + 6 * ranga, srodek, B, B + 3, (2.2, 5.0), m_iskra, (14, 24), 1.5)
    iskry(n + "Drzazga", ef["drzazgi"], srodek, B, B + 2, (2.0, 4.6), m_drzazga, (22, 34), 7.0, (0.07, 0.13), (1, 0.35, 0.8), True)
    iskry(n + "Krysztalek", 7, srodek, B, B + 2, (2.4, 4.4), m_odl, (20, 30), 6.0, (0.05, 0.09), (0.6, 0.6, 1.3), True)
    for f0, ile, zas in ((B + 3, 9, 1.0), (B + OPADANIE + 1, 7, 0.8)):
        for i in range(ile):
            m_k, a_k = mat_miekki(n + "Kurz", "E8F6F2", 0.85, "fresnel", 1.4)
            a = 2 * math.pi * i / ile + R.uniform(-0.3, 0.3)
            kz = kula(n + "Kurz", 1.0, m_k, (0, 0, 0), 12)
            p0 = baza + Vector((0.7 * math.cos(a), 0.7 * math.sin(a) * 0.7, R.uniform(0.1, 0.4)))
            p1 = p0 + Vector((zas * 1.5 * math.cos(a), zas * math.sin(a) * 0.7, R.uniform(0.3, 0.8)))
            r0, r1 = R.uniform(0.2, 0.3), R.uniform(0.55, 0.85) * zas
            klucz(kz, "location", f0, p0)
            klucz(kz, "location", f0 + 30, p1)
            klucz(kz, "scale", f0 - 1, (0, 0, 0))
            klucz(kz, "scale", f0 + 2, (r0, r0, r0))
            klucz(kz, "scale", f0 + 30, (r1, r1, r1))
            wk(a_k, f0 - 1, 0.0)
            wk(a_k, f0 + 3, 0.55)
            wk(a_k, f0 + 30, 0.0)
    for i in range(5):                                   # resztki skorupy na gnieździe po rozsypaniu dołu
        sk = drobina(n + "Skorupka", 1.0, m_skorupka)
        a = R.uniform(0, 6.28)
        sk.location = baza + Vector((R.uniform(0.5, 1.0) * math.cos(a), R.uniform(0.4, 0.9) * math.sin(a), 0.16))
        sk.rotation_euler = Euler((R.uniform(-0.4, 0.4), R.uniform(-0.4, 0.4), R.uniform(0, 6.28)))
        s = (R.uniform(0.16, 0.26), R.uniform(0.12, 0.2), 0.05)
        klucz(sk, "scale", B + OPADANIE + 1, (0, 0, 0))
        klucz(sk, "scale", B + OPADANIE + 6, s)

    # ---- etapy 6–9: pet — świecąca sylwetka w skorupie, odsłona z wyskokiem, triumf, lądowanie, odlot do gracza
    poz = podlacz(bpy.data.objects.new(n + "PetPoz", None))
    pet_ob, kosci, odslony, glowa = pety3d.zbuduj(n + "Pet", pet, jasniej(kol, 0.15), 2.1, 2.25)
    pet_ob.parent = poz
    for g in odslony:
        wk(g, B + ODSLONA, 0.0)
        wk(g, B + ODSLONA + 5, 1.0)
    for f in range(B + 5, koniec + 1):
        y, z, sb, sz = stan_peta(f - B, LOT)
        dx = 8.5 * min(1.0, max(0.0, (f - B - LOT) / 16.0)) ** 2
        klucz(poz, "location", f, baza + Vector((dx, y, z)))
        klucz(pet_ob, "scale", f, (sb, sb, sz))
        # obrót: w skorupie przodem, przy odsłonie jeden pełny obrót, potem lekko bokiem; w locie w stronę gracza
        tt = f - B
        u = min(1.0, max(0.0, (tt - ODSLONA) / 20.0))
        yaw = math.radians(18) + 2 * math.pi * (1 - (1 - u) ** 3)
        if OPADANIE > tt > ODSLONA + 20:
            yaw += math.radians(14) * math.sin((tt - ODSLONA - 20) * 0.13)
        yaw += math.radians(30) * min(1.0, max(0.0, (tt - LOT + 4) / 10.0))
        klucz(pet_ob, "rotation_euler", f, Euler((0, 0, yaw)))
        pety3d.poza(kosci, glowa, f, tt, ODSLONA - 4 < tt < LADOWANIE or tt >= LOT)
    bpy.ops.object.light_add(type="AREA", location=(-1.0, -2.6, 1.3))         # światło na peta: w odsłonie świat jest ciemny
    lp = bpy.context.active_object
    lp.data.size = 1.6
    lp.data.use_shadow = False
    lp.parent = poz
    lp.rotation_euler = (Vector((0, 0, 0)) - lp.location).to_track_quat("-Z", "Y").to_euler()
    for f, e in ((B + ODSLONA, 0), (B + ODSLONA + 5, 150), (B + OPADANIE, 130), (B + LADOWANIE + 8, 0)):
        lp.data.energy = e
        lp.data.keyframe_insert("energy", frame=f)
    os_kam = do_kamery(podlacz(bpy.data.objects.new(n + "OsKamery", None)), kam)
    os_kam.parent = poz
    os_pet = podlacz(bpy.data.objects.new(n + "OsPeta", None))
    os_pet.parent = os_kam
    os_pet.location = (0, 0, -1.1)
    m_au, a_au = mat_miekki(n + "Aura", kol_j, 1.15, "fresnel", 1.6)
    aura = kula(n + "Aura", 1.3, m_au, (0, 0, 0))
    aura.parent = os_pet
    aura.location = (0, 0, -0.9)
    for f, a in ((B + 6, 0.0), (B + 14, 0.5), (B + ODSLONA + 10, 0.3 + 0.05 * ranga), (B + LADOWANIE, 0.16), (B + LOT, 0.0)):
        wk(a_au, f, a)
    m_p, a_p = mat_miekki(n + "Promienie", kol_j, 1.2, "uv", 1.4)
    pr = promienie(n + "Promienie", 20 + 2 * ranga, ef["promienie"], m_p)
    pr.parent = os_pet
    pr.location = (0, 0, -0.2)
    for f, s in ((B + 7, 0.1), (B + 16, 0.8), (B + ODSLONA, 0.85), (B + ODSLONA + 5, 1.3), (B + ODSLONA + 12, 1.0)):
        klucz(pr, "scale", f, (s, s, s))
    for f in range(B + 7, B + LADOWANIE + 1, 6):
        klucz(pr, "rotation_euler", f, Euler((0, 0, (f - B) * 0.012)))
    for f, a in ((B + 6, 0.0), (B + 16, 0.42), (B + ODSLONA + 4, 0.6), (B + OPADANIE, 0.3), (B + LADOWANIE, 0.0)):
        wk(a_p, f, a)
    if ef["slup"] > 0:
        m_s, a_s = mat_miekki(n + "Slup", kol_j, 1.25, "pion", 1.3)
        slup = walec_od_dolu(n + "Slup", 0.75, m_s)
        slup.location = baza + Vector((0, 1.5, 0.3))
        klucz(slup, "scale", B + ODSLONA - 1, (0.5, 0.5, 0.05))
        klucz(slup, "scale", B + ODSLONA + 9, (1.0, 1.0, ef["slup"]))
        klucz(slup, "scale", B + OPADANIE, (0.8, 0.8, ef["slup"] * 1.05))
        for f, a in ((B + ODSLONA - 1, 0.0), (B + ODSLONA + 6, 0.7), (B + OPADANIE - 10, 0.5), (B + OPADANIE + 8, 0.0)):
            wk(a_s, f, a)
    # wirujące wstęgi energii wokół peta (etapy 7–8)
    for i, (nach, kier_obr, r) in enumerate(((16, 1, 1.3), (-12, -1, 1.55))):
        m_w, a_w = mat_miekki(n + "Wstega%d" % i, jasniej(BM["energia"], 0.65) if not ranga else kol_jj, 1.7, "uvx", 2.2)
        os_w = podlacz(bpy.data.objects.new(n + "OsWstegi%d" % i, None))
        os_w.parent = poz
        os_w.location = (0, 0, -0.35)
        os_w.rotation_euler = Euler((math.radians(nach), math.radians(14 * kier_obr), 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.035, major_segments=72, minor_segments=6, generate_uvs=True)
        ws = bpy.context.active_object
        ws.name = n + "Wstega%d" % i
        ws.data.materials.append(m_w)
        ws.parent = os_w
        f0 = B + ODSLONA + 4 * i
        klucz(ws, "scale", f0 - 1, (0.2, 0.2, 1.7))
        klucz(ws, "scale", f0 + 8, (1, 1, 1.7))
        for f in range(f0 - 1, B + OPADANIE + 6, 3):
            klucz(ws, "rotation_euler", f, Euler((0, 0, kier_obr * (f - f0) * 0.4)))
        for f, a in ((f0 - 1, 0.0), (f0 + 5, 0.8), (B + OPADANIE - 6, 0.65), (B + OPADANIE + 5, 0.0)):
            wk(a_w, f, a)
    # iskierki: wokół peta w powietrzu, potem spokojniej przy gnieździe i na trasie odlotu
    m_gw = mat_prosty(n + "Gwiazdka", "FFFFFF", 0.4, emis=jasniej(kol, 0.75), emis_moc=3.2)
    plan = [(B + R.randint(ODSLONA, OPADANIE - 12), Vector((R.uniform(-2.3, 2.3), R.uniform(-0.4, 0.5), 3.0 + R.uniform(-1.5, 1.6))))
            for _ in range(ef["gwiazdki"])]
    plan += [(B + R.randint(LADOWANIE - 4, LOT - 10), Vector((R.uniform(-1.9, 1.9), R.uniform(-0.5, 0.3), R.uniform(0.6, 2.6))))
             for _ in range(5 + ranga)]
    plan += [(B + LOT + 2 + 2 * i, Vector((8.5 * (i / 7.0) ** 2, -0.2 - 6.5 * (i / 7.0) ** 2, 1.0 + 2.6 * i / 7.0 + R.uniform(-0.2, 0.2))))
             for i in range(1, 7)]
    for f0, p in plan:
        if abs(p.x) < 0.8 and abs(p.z - 3.0) < 0.8 and f0 < B + OPADANIE:
            p.x = 1.2 if p.x >= 0 else -1.2
        g = do_kamery(gwiazdka(n + "Gwiazdka", R.uniform(0.12, 0.3), m_gw), kam)
        g.location = baza + p
        zy = R.randint(16, 28)
        for f, s in ((f0 - 1, 0.0), (f0 + 4, 1.0), (f0 + zy // 2, 0.45), (f0 + zy - 4, 0.9), (f0 + zy, 0.0)):
            klucz(g, "scale", f, (s, s, s))
    # konfetti: wyrzut przy odsłonie (od Epic) i spokojne opadanie po lądowaniu (każda rzadkość)
    barwy = [mat_prosty(n + "Konf%d" % i, k, 0.5, emis=k, emis_moc=0.6)
             for i, k in enumerate(("FF6FA8", "5AD8FF", "FFD84A", "8CE86B", kol))]
    wyrzut = ef["konfetti"] // 2 if ranga >= 3 else 0
    for i in range(ef["konfetti"]):
        kf = plaszczyzna(n + "Konfetti", 1.0, barwy[i % len(barwy)])
        sk = (R.uniform(0.07, 0.11), R.uniform(0.11, 0.17), 1)
        ob0, os_o = Euler((R.uniform(0, 6), R.uniform(0, 6), 0)), Vector((R.uniform(-9, 9), R.uniform(-9, 9), R.uniform(-9, 9)))
        if i < wyrzut:
            v = Vector((R.uniform(-2.8, 2.8), R.uniform(-0.9, 0.9), R.uniform(3.2, 6.4)))
            f0, zy = B + ODSLONA + R.randint(0, 4), 60
            tor = lambda t, v=v: baza + Vector((0, 0, 2.6)) + Vector((v.x * t, v.y * t, v.z * t)) / (1.0 + 0.9 * t) + Vector((0, 0, -1.7 * t * t))
        else:
            p0 = baza + Vector((R.uniform(-2.6, 2.6), R.uniform(-0.8, 0.6), R.uniform(3.2, 5.0)))
            f0, zy = B + R.randint(OPADANIE, LOT - 12), R.randint(44, 62)
            fz, vv = R.uniform(0, 6.28), R.uniform(0.9, 1.5)
            tor = lambda t, p0=p0, fz=fz, vv=vv: p0 + Vector((0.3 * math.sin(t * 2.4 + fz), 0, -vv * t))
        klucz(kf, "scale", f0 - 1, (0, 0, 0))
        klucz(kf, "scale", f0 + 2, sk)
        for f in range(f0, f0 + zy + 1, 3):
            t = (f - f0) / FPS
            p = tor(t)
            p.z = max(p.z, 0.08)
            klucz(kf, "location", f, p)
            klucz(kf, "rotation_euler", f, Euler((ob0.x + os_o.x * t, ob0.y + os_o.y * t, os_o.z * t)))
        klucz(kf, "scale", f0 + zy - 8, sk)
        klucz(kf, "scale", f0 + zy, (0, 0, 0))
    return poz, pet_ob


def main():
    global KONTUR, BM, BAZA_Z, KLIK1, S2, S3, S4, ODSLONA, OPADANIE, LADOWANIE, LOT
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    uk = UKLADY[UKLAD]
    BM = BIOM[uk["biom"]]
    BAZA_Z = BM["baza"]
    tp = TEMPO[max(RANGA[j[1]] for j in uk["jajka"])]
    KLIK1, S2, S3, S4 = (int(round(v * tp)) for v in (KLIK1, S2, S3, S4))
    ODSLONA, OPADANIE = max(22, int(ODSLONA * tp)), int(round(OPADANIE * max(tp, 0.72)))
    LADOWANIE = OPADANIE + 14
    LOT = LADOWANIE + int(round(28 * max(tp, 0.8)))
    kolej = sorted(range(len(uk["jajka"])), key=lambda i: RANGA[uk["jajka"][i][1]])
    wybuchy = {}
    f = S4
    for nr, i in enumerate(kolej):
        f += int(round(EFEKT[uk["jajka"][i][1]]["etap4"] * max(tp, 0.75))) if nr == 0 else max(ODSTEP_WYBUCHOW, EFEKT[uk["jajka"][i][1]]["etap4"] - 8)
        wybuchy[i] = f
    pierwszy, ostatni = min(wybuchy.values()), max(wybuchy.values())
    kliki = [KLIK1, S2, S3, S4, max(S4 + 6, pierwszy - 9)]
    koniec = ostatni + LOT + 22 + 5 * (len(kolej) - 1)

    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, koniec
    for silnik in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = silnik
            break
        except TypeError:
            pass
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"

    KONTUR = mat_prosty("Kontur", "0E2422", rough=1.0)
    KONTUR.use_backface_culling = True
    sw = bpy.data.worlds.new("Niebo")
    sc.world = sw
    try:
        sw.use_nodes = True
    except Exception:
        pass
    tlo = sw.node_tree.nodes["Background"]
    tlo.inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 8))
    slonce = bpy.context.active_object
    slonce.data.angle = math.radians(8)
    slonce.rotation_euler = Euler((math.radians(42), math.radians(18), math.radians(28)))
    bpy.ops.object.light_add(type="AREA", location=(-4, -3, 4))
    wyp = bpy.context.active_object
    wyp.data.size = 5
    wyp.rotation_euler = Euler((math.radians(55), 0, math.radians(-50)))
    # świat przygasa, gdy jajko zaczyna świecić (w grze: lokalne przyciemnienie obrazu), i jaśnieje po lądowaniu peta
    for f, niebo, s, w in ((1, "BDE7FF", 3.1, 320), (S2, "BDE7FF", 3.1, 320), (S4, "3A5488", 1.1, 120),
                           (pierwszy - 4, "22346A", 0.7, 70), (ostatni + OPADANIE, "22346A", 0.7, 70),
                           (ostatni + LADOWANIE + 10, "BDE7FF", 3.1, 320)):
        kk(tlo.inputs["Color"], f, niebo)
        slonce.data.energy, wyp.data.energy = s, w
        slonce.data.keyframe_insert("energy", frame=f)
        wyp.data.keyframe_insert("energy", frame=f)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=40.0, depth=0.1, location=(0, 0, -0.05))
    bpy.context.active_object.data.materials.append(mat_prosty("Ziemia", BM["ziemia"], 0.9))
    szer = max(abs(j[0]) for j in uk["jajka"]) + 2.9
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=0.06, location=(0, 0, 0.0))
    polana = bpy.context.active_object
    polana.scale = (szer, 2.9, 1)
    polana.data.materials.append(mat_prosty("Polana", BM["polana"], 0.9))

    bpy.ops.object.camera_add()
    kam = bpy.context.active_object
    sc.camera = kam
    kam.data.lens = 40
    poz, cel = Vector(uk["kamera"][0]), Vector(uk["kamera"][1])

    def ustaw_kam(f, p, drg=0.0, wyzej=0.0):
        p = Vector(p) + Vector((R.uniform(-drg, drg), 0, R.uniform(-drg, drg)))
        kam.location = p
        kam.rotation_euler = (cel + Vector((0, 0, wyzej)) - p).to_track_quat("-Z", "Y").to_euler()
        kam.keyframe_insert("location", frame=f)
        kam.keyframe_insert("rotation_euler", frame=f)
    def najazd(f):                                            # najazd w napięciu
        if f <= S4:
            return 1.08 - 0.06 * (f - 1) / float(S4 - 1)
        return 1.02 - 0.06 * (f - S4) / float(max(1, pierwszy - 2 - S4))
    for k in sorted({1, S4, pierwszy - 2} | {p + d for p in kliki for d in (0, 2, 7) if p + d < pierwszy - 2}):
        ustaw_kam(k, poz * (najazd(k) - (0.022 if any(k == p + 2 for p in kliki) else 0.0)))      # dobicie po kliknięciu
    for i in sorted(wybuchy, key=lambda k: wybuchy[k]):       # wstrząs i „uderzenie” kamery przy każdym wybuchu
        moc = 0.05 + 0.025 * RANGA[uk["jajka"][i][1]]
        ustaw_kam(wybuchy[i], poz * 0.93, moc)
        for k, f in enumerate(range(wybuchy[i] + 2, wybuchy[i] + 12, 2)):
            ustaw_kam(f, poz * (0.95 + 0.01 * k), moc * (1 - k / 5))
        ustaw_kam(wybuchy[i] + 13, poz)
    # odsłona: kamera odjeżdża i podnosi wzrok, żeby nad petem zmieścił się napis rzadkości, potem wraca do gniazda
    od, wys = (1.1, 0.62) if len(wybuchy) == 1 else (1.04, 0.35)
    ustaw_kam(ostatni + ODSLONA - 4, poz)
    ustaw_kam(ostatni + ODSLONA + 8, poz * od, 0.0, wys)
    ustaw_kam(ostatni + OPADANIE, poz * od, 0.0, wys)
    ustaw_kam(ostatni + LADOWANIE + 6, poz)
    ustaw_kam(koniec, poz * 1.02)

    pety = []
    loty = {i: ostatni - wybuchy[i] + LOT + 5 * nr for nr, i in enumerate(kolej)}   # odlatują po kolei, po ostatnim lądowaniu
    for i, (x, rz, pet) in enumerate(uk["jajka"]):
        pety.append(jajko(i, x, rz, pet, wybuchy[i], kliki, kam, koniec, loty[i]))

    os.makedirs(WYJ, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    lista = KLATKI or list(range(1, koniec + 1))
    if not KLATKI:
        for p in os.listdir(WYJ):
            if p.endswith(".png"):
                os.remove(os.path.join(WYJ, p))
    rzuty = {"uklad": UKLAD, "biom": uk["biom"], "fps": FPS, "koniec": koniec, "etapy": {"S2": S2, "S3": S3, "S4": S4, "kliki": kliki,
             "odslona": ODSLONA, "opadanie": OPADANIE, "ladowanie": LADOWANIE, "lot": LOT},
             "jajka": [{"rzadkosc": rz, "pet": pet, "wybuch": wybuchy[i], "lot": wybuchy[i] + loty[i]}
                       for i, (x, rz, pet) in enumerate(uk["jajka"])],
             "klatki": {}}
    for f in lista:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        w_pety, w_jajka = [], []
        for i, (pz, pet_ob) in enumerate(pety):
            mw = pz.evaluated_get(dg).matrix_world
            a = world_to_camera_view(sc, kam, mw.translation)
            b = world_to_camera_view(sc, kam, mw.translation + Vector((0, 0, 1.0)))
            w_pety.append([round(a.x, 4), round(1 - a.y, 4), round(abs(a.y - b.y), 4),
                           round(pet_ob.evaluated_get(dg).matrix_world.to_scale().x, 3)])
            c = Vector((uk["jajka"][i][0], 0, BAZA_Z + 1.31))
            a = world_to_camera_view(sc, kam, c)
            b = world_to_camera_view(sc, kam, c + Vector((0, 0, 1.0)))
            w_jajka.append([round(a.x, 4), round(1 - a.y, 4), round(abs(a.y - b.y), 4)])
        rzuty["klatki"][str(f)] = {"pety": w_pety, "jajka": w_jajka}
        sc.render.filepath = os.path.join(WYJ, "%04d.png" % f)
        bpy.ops.render.render(write_still=True)
    with open(os.path.join(WYJ, "rzuty.json"), "w", encoding="utf-8") as plik:
        json.dump(rzuty, plik)
    print("ok klatek:", len(lista), "wybuchy:", wybuchy, "koniec:", koniec)


if __name__ == "__main__":
    main()
