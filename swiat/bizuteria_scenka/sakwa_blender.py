# -*- coding: utf-8 -*-
"""Sakwa z biżuterią (D-271, wybór Pawła 11.12: woreczek) — model, szkielet, animacja otwarcia, render. Uruchamia sakwa.py.

    blender -b --factory-startup --python sakwa_blender.py -- --kraina Las --kolor FFC23D --wyj <folder>
        [--tylko 1,50,90]  [--fbx <plik.fbx>]  [--szer 1280 --wys 720]  [--gra <folder>]

--gra: zamiast renderu eksport do gry (Paweł 11.12: „tak, wgraj”): sakwa_<kraina>.glb (ciało ze szkieletem i obrysem
wtopionym w siatkę + sztywne części: sznur, węzeł, pętla, końce, moneta, kryształ; jedna tekstura-atlas) i
sakwa_ruch_<kraina>.json (pozycja, obrót i skala każdej części oraz obrót kości w każdej klatce, osie Roblox: x, z, -y).

Wzór wyglądu: ikony BizWorekLas / Bagno / Dzungla (gruszkowa sakwa z płatami na dole, ściągnięta szyjka z falbaną,
moneta i kryształ w otworze, skręcony sznur owinięty dwa razy z węzłem, pętlą i postrzępionymi końcami, emblemat krainy).

Ruch tylko przez przesunięcie/obrót kości (Cialo → Szyja → Falbana) i skalę całości — tak samo da się go odtworzyć
w grze (Bone.Transform + rozmiar MeshParta). Klucze ruchu są w ANIM; scenka.luau w grze czyta ten sam plik JSON.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(n, d):
    return argv[argv.index(n) + 1] if n in argv else d


KRAINA = arg("--kraina", "Las")
KOLOR = arg("--kolor", "FFC23D")
WYJ = arg("--wyj", os.path.abspath("klatki"))
SZER, WYS = int(arg("--szer", "1280")), int(arg("--wys", "720"))
KONIEC = 140
os.makedirs(WYJ, exist_ok=True)
TAU = 2 * math.pi


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------ paleta krain
PALETY = {
    "Las": dict(glowny="5BA539", falbana="86C957", wnetrze="2B1838", linia="241638", e1="B5D96A", e2="4C7A27",
                lata="", szew="", gem="F2A93B", gem2="FFE08A"),
    "Bagno": dict(glowny="2E9E96", falbana="4CC2B5", wnetrze="2B1838", linia="241638", e1="A464D8", e2="F2E3C6",
                  e3="F7EEFF", lata="8E5BC8", szew="2A1A3A", gem="8FE3C0", gem2="E2FFF3"),
    "Dzungla": dict(glowny="EE8E24", falbana="FFB547", wnetrze="3A1A12", linia="2A1410", e1="FFC23D", e2="33CFC2",
                    e3="C4FFF8", lata="", szew="", gem="3FD6C9", gem2="C4FFF8"),
}
PAL = PALETY[KRAINA]
# komórki 0–8: ciało; 9–15: atlas gry (sznur, złoto, kryształ, obrys) — w grze cały model ma jedną teksturę
KOMORKI = ["glowny", "falbana", "wnetrze", "linia", "e1", "e2", "e3", "lata", "szew",
           "linaA", "linaB", "zloto", "zlotoC", "gem", "gem2", "obrys"]
for _p in PALETY.values():
    _p.update(linaA="D9AE6E", linaB="A8763E", zloto="FFC83D", zlotoC="E39A1E", obrys=_p["linia"])


def uv_komorki(nazwa):
    i = KOMORKI.index(nazwa)
    return ((i % 4) + 0.5) / 4, 1 - ((i // 4) + 0.5) / 4


def obraz_palety():
    im = bpy.data.images.new("Paleta_" + KRAINA, 64, 64, alpha=False)
    px = [0.0] * (64 * 64 * 4)
    for i, n in enumerate(KOMORKI):
        kol = PAL.get(n) or "FF00FF"
        r, g, b = [int(kol[j:j + 2], 16) / 255 for j in (0, 2, 4)]
        cx, cy = i % 4, 3 - i // 4
        for y in range(cy * 16, cy * 16 + 16):
            for x in range(cx * 16, cx * 16 + 16):
                k = (y * 64 + x) * 4
                px[k:k + 4] = [r, g, b, 1.0]
    im.pixels = px
    im.filepath_raw = os.path.join(WYJ, "..", "sakwa_paleta_%s.png" % KRAINA)
    im.file_format = "PNG"
    try:
        im.save()
    except Exception:
        pass
    return im


# ------------------------------------------------------------------------------------------------ scena i materiały
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
for a, w in (("taa_render_samples", 32), ("use_shadows", True), ("use_raytracing", False), ("shadow_ray_count", 2)):
    try:
        setattr(sc.eevee, a, w)
    except Exception:
        pass
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = SZER, WYS, 100
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, KONIEC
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
el[0].position, el[0].color = 0.4, (*lin("4A3384"), 1.0)
el[1].position, el[1].color = 0.78, (*lin("9C86DE"), 1.0)
nt.links.new(ramp.outputs["Color"], tlo.inputs["Color"])
tlo.inputs[1].default_value = 0.55
sc.world = swiat


def _wezly(m):
    m.use_nodes = True
    n = m.node_tree
    for x in list(n.nodes):
        n.nodes.remove(x)
    return n, n.nodes.new("ShaderNodeOutputMaterial")


def toon(nazwa, kolor=None, obraz=None, rant=0.35, plaski=False):
    """Cieniowanie w 3 tonach jak na ikonach + jasny rant od tyłu. Światło kuli (kolor rzadkości) lekko barwi."""
    m = bpy.data.materials.new(nazwa)
    n, out = _wezly(m)
    L = n.links
    dif = n.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = n.nodes.new("ShaderNodeShaderToRGB")
    L.new(dif.outputs[0], s2r.inputs[0])
    bw = n.nodes.new("ShaderNodeRGBToBW")
    L.new(s2r.outputs["Color"], bw.inputs[0])
    pol = n.nodes.new("ShaderNodeMath")
    pol.operation, pol.inputs[1].default_value = "MULTIPLY", 0.5
    L.new(bw.outputs[0], pol.inputs[0])
    rp = n.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.16, (0.58, 0.55, 0.72, 1)
    e[1].position, e[1].color = 0.2, (0.86, 0.84, 0.92, 1)
    e.new(0.46).color = (0.86, 0.84, 0.92, 1)
    e.new(0.5).color = (1.0, 1.0, 1.0, 1)
    e.new(0.86).color = (1.0, 1.0, 1.0, 1)
    e.new(0.9).color = (1.12, 1.1, 1.05, 1)
    L.new(pol.outputs[0], rp.inputs["Fac"])
    if obraz is not None:
        tex = n.nodes.new("ShaderNodeTexImage")
        tex.image, tex.interpolation = obraz, "Closest"
        baza = tex.outputs["Color"]
    else:
        rgb = n.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*lin(kolor), 1)
        baza = rgb.outputs[0]
    mul = n.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L.new(baza, mul.inputs[6])
    L.new(rp.outputs["Color"], mul.inputs[7])
    lit = n.nodes.new("ShaderNodeMix")  # barwa światła (kula) dokładana w 25%
    lit.data_type, lit.blend_type = "RGBA", "MULTIPLY"
    lit.inputs["Factor"].default_value = 1.0
    L.new(baza, lit.inputs[6])
    L.new(s2r.outputs["Color"], lit.inputs[7])
    mix = n.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.22
    L.new(mul.outputs[2], mix.inputs[6])
    L.new(lit.outputs[2], mix.inputs[7])
    wynik = mix.outputs[2]
    if rant > 0:
        lw = n.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.25
        st = n.nodes.new("ShaderNodeMath")
        st.operation = "GREATER_THAN"
        st.inputs[1].default_value = 0.62
        L.new(lw.outputs["Facing"], st.inputs[0])
        sila = n.nodes.new("ShaderNodeMath")
        sila.operation, sila.inputs[1].default_value = "MULTIPLY", rant
        L.new(st.outputs[0], sila.inputs[0])
        add = n.nodes.new("ShaderNodeMix")
        add.data_type, add.blend_type = "RGBA", "SCREEN"
        L.new(sila.outputs[0], add.inputs["Factor"])
        L.new(wynik, add.inputs[6])
        add.inputs[7].default_value = (*lin("FFE9FF"), 1)
        wynik = add.outputs[2]
    em = n.nodes.new("ShaderNodeEmission")
    L.new(wynik, em.inputs["Color"])
    L.new(em.outputs[0], out.inputs["Surface"])
    return m


def swiecacy(nazwa, kolor, sila=3.0, alfa=1.0):
    m = bpy.data.materials.new(nazwa)
    n, out = _wezly(m)
    em = n.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin(kolor), 1)
    em.inputs["Strength"].default_value = sila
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
    return m


def klucz_mat(m, kl, sila=None, alfa=None):
    n = m.node_tree.nodes
    if sila is not None:
        s = n["Emission"].inputs["Strength"]
        s.default_value = sila
        s.keyframe_insert("default_value", frame=kl)
    if alfa is not None:
        s = n["Mix Shader"].inputs[0]
        s.default_value = alfa
        s.keyframe_insert("default_value", frame=kl)


OBRYS = bpy.data.materials.new("_Obrys")
_n, _o = _wezly(OBRYS)
_e = _n.nodes.new("ShaderNodeEmission")
_e.inputs["Color"].default_value = (*lin(PAL["linia"]), 1)
_n.links.new(_e.outputs[0], _o.inputs["Surface"])
OBRYS.use_backface_culling = True


def obrys(ob, grubosc=0.02, grupa=None, rowno=False):
    ob.data.materials.append(OBRYS)
    m = ob.modifiers.new("_Obrys", "SOLIDIFY")
    m.thickness, m.offset, m.use_even_offset, m.use_flip_normals = grubosc, 1.0, rowno, True
    m.material_offset = len(ob.data.materials) - 1
    if grupa:
        m.vertex_group, m.thickness_vertex_group = grupa, 0.0


def nowy_obiekt(nazwa, bm):
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nazwa, me)
    sc.collection.objects.link(ob)
    return ob


def gladko(ob, kat=None):
    for p in ob.data.polygons:
        p.use_smooth = True


# ------------------------------------------------------------------------------------------------ kształt sakwy
PROFIL = [(0.0, 0.40), (0.04, 0.54), (0.12, 0.635), (0.28, 0.68), (0.46, 0.645), (0.64, 0.54), (0.8, 0.38),
          (0.92, 0.27), (1.0, 0.235), (1.07, 0.27), (1.15, 0.35), (1.22, 0.42), (1.27, 0.455)]
Z_OTW = 1.27


def r_profil(z):
    p = PROFIL
    z = max(p[0][0], min(p[-1][0], z))
    for i in range(len(p) - 1):
        if p[i][0] <= z <= p[i + 1][0]:
            break
    p0, p1, p2, p3 = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
    t = (z - p1[0]) / (p2[0] - p1[0])
    m1 = (p2[1] - p0[1]) / max(p2[0] - p0[0], 1e-6) * (p2[0] - p1[0])
    m2 = (p3[1] - p1[1]) / max(p3[0] - p1[0], 1e-6) * (p2[0] - p1[0])
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * p1[1] + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2[1] + (t3 - t2) * m2


def mnoznik(th, z):
    """Płaty na dole, zmarszczki pod sznurkiem, falbana na górze."""
    plat = 0.045 * math.cos(5 * th + 0.3) * (math.sin(math.pi * min(1, max(0, (z - 0.02) / 0.78))))
    marsz = 0.075 * math.cos(12 * th) * (math.sin(math.pi * min(1, max(0, (z - 0.84) / 0.26))))
    falb = 0.11 * math.cos(7 * th + 0.5) * smooth(1.06, 1.24, z)
    return 1 + plat + marsz + falb


def fala(th, z):
    return 0.045 * math.sin(7 * th + 0.5) * smooth(1.12, 1.27, z)


def punkt(th, z, r=None, odsuniecie=0.0):
    rr = (r_profil(z) if r is None else r) * mnoznik(th, z) + odsuniecie
    return Vector((rr * math.cos(th), rr * math.sin(th), z + fala(th, z)))


def zbuduj_cialo():
    N = 56
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UV")
    wiersze = []  # (z, r, region)
    for r in (0.0, 0.12, 0.24, 0.33):
        wiersze.append((0.0, r, "glowny"))
    zs = [0.0]
    while zs[-1] < Z_OTW - 1e-6:
        zs.append(min(Z_OTW, zs[-1] + (0.035 if zs[-1] < 0.8 else 0.022)))
    for z in zs:
        wiersze.append((z, None, "falbana" if z > 1.09 else "glowny"))
    for z in (Z_OTW, 1.24, 1.2, 1.15, 1.1, 1.05):  # wnętrze: od rantu w dół
        wiersze.append((z, r_profil(z) - 0.04, "falbana" if z > 1.23 else "wnetrze"))
    for r in (0.15, 0.0):
        wiersze.append((1.03, r, "wnetrze"))
    pierscienie = []
    for (z, r, reg) in wiersze:
        if r == 0.0:
            pierscienie.append(([bm.verts.new((0, 0, z))], reg))
            continue
        ring = []
        for i in range(N):
            th = TAU * i / N - math.pi / 2
            if r is None:
                v = punkt(th, z)
            elif z == 0.0:
                v = Vector((r * math.cos(th), r * math.sin(th), 0.0))
            else:
                v = punkt(th, z, r=r)
            ring.append(bm.verts.new(v))
        pierscienie.append((ring, reg))
    for (a, _), (b, reg) in zip(pierscienie, pierscienie[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(N):
            j = (i + 1) % N
            if len(a) == 1:
                vs = (a[0], b[j], b[i]) if reg != "wnetrze" else (a[0], b[i], b[j])
                vs = (a[0], b[i], b[j]) if b[0].co.z < 0.01 else vs
            elif len(b) == 1:
                vs = (a[i], a[j], b[0])
            else:
                vs = (a[i], a[j], b[j], b[i])
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            u, v = uv_komorki(reg)
            for lp in f.loops:
                lp[uv].uv = (u, v)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def naklejka(bm_cel, kontur, srodek_uv, region, uniesienie, kat_obrotu=0.0, skala=1.0, pierscieni=4):
    """Płaski kształt (u, z) położony na powierzchni sakwy od przodu (u = odległość po obwodzie)."""
    uv = bm_cel.loops.layers.uv["UV"]
    cu, cz = srodek_uv
    c, s = math.cos(kat_obrotu), math.sin(kat_obrotu)
    pts = [(cu + skala * (x * c - y * s), cz + skala * (x * s + y * c)) for x, y in kontur]
    su = sum(p[0] for p in pts) / len(pts)
    sz = sum(p[1] for p in pts) / len(pts)

    def na_pow(u, z):
        th = -math.pi / 2 + u / max(r_profil(z), 0.05)
        return punkt(th, z, odsuniecie=uniesienie)
    srodek = bm_cel.verts.new(na_pow(su, sz))
    pop = None
    for k in range(1, pierscieni + 1):
        f = k / pierscieni
        ring = [bm_cel.verts.new(na_pow(su + (u - su) * f, sz + (z - sz) * f)) for u, z in pts]
        n = len(ring)
        for i in range(n):
            j = (i + 1) % n
            vs = (srodek, ring[i], ring[j]) if pop is None else (pop[i], ring[i], ring[j], pop[j])
            try:
                fc = bm_cel.faces.new(vs)
            except ValueError:
                continue
            uu, vv = uv_komorki(region)
            for lp in fc.loops:
                lp[uv].uv = (uu, vv)
        pop = ring


def kontur_owal(rx, rz, n=24, ksztalt=None):
    out = []
    for i in range(n):
        a = TAU * i / n
        x, z = rx * math.cos(a), rz * math.sin(a)
        if ksztalt:
            x, z = ksztalt(a, x, z)
        out.append((x, z))
    return out


def poszerz(kontur, d):
    cx = sum(p[0] for p in kontur) / len(kontur)
    cz = sum(p[1] for p in kontur) / len(kontur)
    out = []
    for x, z in kontur:
        dx, dz = x - cx, z - cz
        L = math.hypot(dx, dz) or 1
        out.append((x + dx / L * d, z + dz / L * d))
    return out


def emblemat(bm):
    if KRAINA == "Las":  # liść z żyłką
        liść = [(0.17 * math.cos(a), 0.095 * math.sin(a) * (1 - 0.35 * math.cos(a))) for a in
                [TAU * i / 28 for i in range(28)]]
        liść = [(x * (1 + (0.25 if abs(x) > 0.16 else 0)), z) for x, z in liść]
        naklejka(bm, poszerz(liść, 0.018), (0.2, 0.36), "linia", 0.006, 0.75)
        naklejka(bm, liść, (0.2, 0.36), "e1", 0.012, 0.75)
        naklejka(bm, [(-0.15, -0.008), (0.15, -0.004), (0.15, 0.004), (-0.15, 0.008)], (0.2, 0.36), "e2", 0.017,
                 0.75, pierscieni=2)
        for d in (-0.06, 0.02, 0.09):
            naklejka(bm, [(0, -0.005), (0.06, 0.04), (0.055, 0.048), (-0.005, 0.005)], (0.2 + d * 0.73, 0.36 + d * 0.68),
                     "e2", 0.017, 0.75 + 0.6, pierscieni=1)
    elif KRAINA == "Bagno":  # grzyb + łata ze ściegami
        kap = [(0.13 * math.cos(a), 0.09 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]]
        kap = [(x, z + 0.02) for x, z in kap]
        noga = [(-0.045, -0.13), (0.045, -0.13), (0.05, 0.02), (-0.05, 0.02)]
        for kont, reg, h in ((poszerz(noga, 0.016), "linia", 0.006), (noga, "e2", 0.012),
                             (poszerz(kap, 0.016), "linia", 0.014), (kap, "e1", 0.019)):
            naklejka(bm, kont, (0.21, 0.4), reg, h, 0.1)
        for (du, dz, rr) in ((-0.05, 0.06, 0.022), (0.04, 0.075, 0.018), (0.0, 0.035, 0.014)):
            naklejka(bm, kontur_owal(rr, rr, 10), (0.21 + du, 0.4 + dz), "e3", 0.023, pierscieni=1)
        lata = [(-0.13, -0.12), (0.12, -0.13), (0.14, 0.12), (-0.12, 0.13)]
        naklejka(bm, poszerz(lata, 0.014), (-0.36, 0.3), "linia", 0.005, -0.12)
        naklejka(bm, lata, (-0.36, 0.3), "lata", 0.01, -0.12)
        for i in range(5):
            t = -0.1 + i * 0.05
            naklejka(bm, [(-0.006, -0.02), (0.006, -0.02), (0.006, 0.02), (-0.006, 0.02)], (-0.36 + 0.13, 0.3 + t),
                     "szew", 0.014, 0.9, pierscieni=1)
    else:  # Dżungla — oprawiony kryształ
        hexa = [(0.1 * math.cos(TAU * i / 6 + math.pi / 2) * 0.8, 0.13 * math.sin(TAU * i / 6 + math.pi / 2)) for i in
                range(6)]
        naklejka(bm, poszerz(hexa, 0.045), (0.22, 0.36), "linia", 0.006, 0.08)
        naklejka(bm, poszerz(hexa, 0.03), (0.22, 0.36), "e1", 0.011, 0.08)
        naklejka(bm, hexa, (0.22, 0.36), "e2", 0.017, 0.08)
        naklejka(bm, [(x * 0.45 - 0.02, z * 0.45 + 0.03) for x, z in hexa], (0.22, 0.36), "e3", 0.021, 0.08,
                 pierscieni=1)


# ------------------------------------------------------------------------------------------------ sznur
def lina(nazwa, sciezka, mat_a, mat_b, grubosc=0.022, skret=0.02, zwojow_na_m=26, zamknieta=False, obrys_g=0.006):
    """Skręcony sznur: dwa splecione włókna wokół ścieżki (lista punktów)."""
    pts = [Vector(p) for p in sciezka]
    if zamknieta:
        pts.append(pts[0])
    gest = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int((b - a).length / 0.008))
        for i in range(n):
            gest.append(a.lerp(b, i / n))
    gest.append(pts[-1])
    L = 0.0
    obiekty = []
    for faza, mat in ((0.0, mat_a), (math.pi, mat_b)):
        cu = bpy.data.curves.new(nazwa + "_c", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", grubosc, 3
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(gest) - 1)
        L = 0.0
        for i, p in enumerate(gest):
            if i:
                L += (gest[i] - gest[i - 1]).length
            t = (gest[min(i + 1, len(gest) - 1)] - gest[max(i - 1, 0)]).normalized()
            pom = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            n1 = t.cross(pom).normalized()
            n2 = t.cross(n1).normalized()
            a = L * zwojow_na_m * TAU + faza
            q = p + (n1 * math.cos(a) + n2 * math.sin(a)) * skret
            sp.points[i].co = (q.x, q.y, q.z, 1)
        ob = bpy.data.objects.new(nazwa, cu)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        bpy.context.view_layer.objects.active = ob
        for o in sc.objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
        obiekty.append(bpy.context.object)
    for o in sc.objects:
        o.select_set(False)
    for o in obiekty:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obiekty[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = nazwa
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0015)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    gladko(ob)
    obrys(ob, obrys_g)
    return ob


def ustaw_pivot(ob, punkt_swiata):
    """Przesuwa początek obiektu do punktu (geometria zostaje na miejscu)."""
    d = Vector(punkt_swiata) - ob.location
    ob.data.transform(Matrix.Translation(-d))
    ob.location = Vector(punkt_swiata)


def przypnij(ob, rodzic, kosc=None):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = rodzic
    if kosc:
        ob.parent_type, ob.parent_bone = "BONE", kosc
    bpy.context.view_layer.update()
    ob.matrix_world = mw


def pusty(nazwa, poz, rodzic=None, kosc=None):
    ob = bpy.data.objects.new(nazwa, None)
    sc.collection.objects.link(ob)
    ob.location = poz
    if rodzic:
        przypnij(ob, rodzic, kosc)
    return ob


# ------------------------------------------------------------------------------------------------ budowa
PALETA = obraz_palety()
M_CIALO = toon("Sakwa", obraz=PALETA)
M_LINA_A, M_LINA_B = toon("LinaA", "D9AE6E", rant=0.2), toon("LinaB", "A8763E", rant=0.2)
M_ZLOTO, M_ZLOTO_C = toon("Moneta", "FFC83D", rant=0.5), toon("MonetaC", "E39A1E", rant=0.3)
M_GEM, M_GEM2 = toon("Gem", PAL["gem"], rant=0.6), toon("Gem2", PAL["gem2"], rant=0.6)

bm = zbuduj_cialo()
n_cialo = len(bm.verts)
emblemat(bm)
cialo = nowy_obiekt("SakwaCialo", bm)
cialo.data.materials.append(M_CIALO)
gladko(cialo)
vg = cialo.vertex_groups.new(name="Obrys")
vg.add(list(range(n_cialo)), 1.0, "REPLACE")

# szkielet: Cialo -> Szyja -> Falbana
arm_d = bpy.data.armatures.new("SakwaKosci")
arm = bpy.data.objects.new("Sakwa", arm_d)
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
KOSCI = (("Cialo", 0.04, 0.74, None), ("Szyja", 0.74, 1.1, "Cialo"), ("Falbana", 1.1, 1.34, "Szyja"))
for nazwa, z0, z1, rodz in KOSCI:
    b = arm_d.edit_bones.new(nazwa)
    b.head, b.tail, b.roll = (0, 0, z0), (0, 0, z1), 0.0
    if rodz:
        b.parent, b.use_connect = arm_d.edit_bones[rodz], True
bpy.ops.object.mode_set(mode="OBJECT")
for pb in arm.pose.bones:
    pb.rotation_mode = "XYZ"
grupy = {n: cialo.vertex_groups.new(name=n) for n, *_ in KOSCI}
for v in cialo.data.vertices:
    z = v.co.z
    ws = 1 - smooth(0.55, 0.9, z)
    wf = smooth(1.08, 1.2, z)
    wsz = max(0.0, 1 - ws - wf)
    for n, w in (("Cialo", ws), ("Szyja", wsz), ("Falbana", wf)):
        if w > 0.001:
            grupy[n].add([v.index], w, "REPLACE")
cialo.parent = arm
mod = cialo.modifiers.new("Kosci", "ARMATURE")
mod.object = arm
obrys(cialo, 0.024, "Obrys")

# moneta i kryształ w otworze
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.13, depth=0.04, location=(0, 0, 0))
moneta = bpy.context.object
moneta.name = "Moneta"
moneta.data.materials.append(M_ZLOTO)
moneta.data.materials.append(M_ZLOTO_C)
for p in moneta.data.polygons:  # ciemniejszy środek jak tłoczenie
    if abs(p.normal.z) > 0.9:
        p.material_index = 0
gladko(moneta)
bv = moneta.modifiers.new("B", "BEVEL")
bv.width, bv.segments = 0.012, 3
bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.012, location=(0, 0, 0.02))
t = bpy.context.object
t.data.materials.append(M_ZLOTO_C)
bpy.ops.object.select_all(action="DESELECT")
t.select_set(True)
moneta.select_set(True)
bpy.context.view_layer.objects.active = moneta
bpy.ops.object.join()
obrys(moneta, 0.01)
moneta.location, moneta.rotation_euler = (-0.1, 0.02, 1.2), (math.radians(68), math.radians(-18), 0)

bmg = bmesh.new()
gora = [bmg.verts.new((0.1 * math.cos(TAU * i / 6), 0.1 * math.sin(TAU * i / 6), 0.05)) for i in range(6)]
srod = [bmg.verts.new((0.13 * math.cos(TAU * i / 6 + 0.52), 0.13 * math.sin(TAU * i / 6 + 0.52), 0.0)) for i in range(6)]
szczyt, dol = bmg.verts.new((0, 0, 0.07)), bmg.verts.new((0, 0, -0.16))
for i in range(6):
    j = (i + 1) % 6
    bmg.faces.new((szczyt, gora[i], gora[j]))
    bmg.faces.new((gora[i], srod[i], gora[j]))
    bmg.faces.new((gora[j], srod[i], srod[j]))
    bmg.faces.new((srod[i], dol, srod[j]))
bmesh.ops.recalc_face_normals(bmg, faces=bmg.faces[:])
gem = nowy_obiekt("Krysztal", bmg)
gem.data.materials.append(M_GEM)
gem.data.materials.append(M_GEM2)
for p in gem.data.polygons:
    p.material_index = 1 if p.center.z > 0.03 else 0
obrys(gem, 0.01)
gem.location, gem.rotation_euler = (0.11, 0.06, 1.22), (math.radians(-15), math.radians(22), 0.3)

# sznur: dwa zwoje wokół szyjki, węzeł z przodu, pętla w prawo, dwa zwisające końce z frędzlami
R_LINY = 0.3
zwoje = []
for i in range(97):
    a = -math.pi / 2 + TAU * 2 * i / 96 + 0.35
    zwoje.append((R_LINY * math.cos(a) * (1 + 0.04 * (i / 96)), R_LINY * math.sin(a) * (1 + 0.04 * (i / 96)),
                  0.975 + 0.075 * i / 96 + 0.012 * math.sin(a)))
lina_zw = lina("LinaZwoje", zwoje, M_LINA_A, M_LINA_B)
WEZEL = Vector((0.13, -0.29, 1.0))
lina_zw.location = (0, 0, 0)
wezel_ob = lina("Wezel", [WEZEL + Vector((0.05 * math.cos(a), -0.03 * math.sin(a) - 0.02, 0.045 * math.sin(a * 2)))
                          for a in [TAU * i / 30 for i in range(31)]] + [WEZEL + Vector((0.0, -0.03, -0.02))],
                M_LINA_A, M_LINA_B, grubosc=0.024)
petla_pts = []
for i in range(41):
    a = TAU * i / 40
    petla_pts.append(WEZEL + Vector((0.17 + 0.17 * math.cos(a + math.pi), -0.08 - 0.03 * math.sin(a),
                                     0.11 * math.sin(a + math.pi) + 0.04 * (1 - math.cos(a)))))
petla = lina("Petla", petla_pts, M_LINA_A, M_LINA_B)


def koniec_liny(nazwa, dx, dl):
    pts = [WEZEL + Vector((dx + 0.012 * math.sin(i * 0.9), -0.05 - 0.02 * i / 12, -dl * i / 12)) for i in range(13)]
    ob = lina(nazwa, pts, M_LINA_A, M_LINA_B)
    dol_p = pts[-1]
    fr = []
    for k in range(5):
        a = TAU * k / 5
        fr.append(lina(nazwa + "Fr%d" % k, [dol_p, dol_p + Vector((0.025 * math.cos(a), 0.02 * math.sin(a), -0.07))],
                       M_LINA_A, M_LINA_A, grubosc=0.009, skret=0.0, obrys_g=0.004))
    bpy.ops.object.select_all(action="DESELECT")
    for o in fr:
        o.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = nazwa
    return ob


koniec1, koniec2 = koniec_liny("Koniec1", -0.03, 0.3), koniec_liny("Koniec2", 0.06, 0.22)
for ob, p in ((petla, WEZEL), (koniec1, WEZEL), (koniec2, WEZEL), (wezel_ob, WEZEL), (lina_zw, (0, 0, 1.01))):
    ustaw_pivot(ob, p)
for ob in (petla, koniec1, koniec2):
    przypnij(ob, wezel_ob)
przypnij(wezel_ob, lina_zw)
nosnik_liny = pusty("NosnikLiny", (0, 0, 1.01), arm, "Szyja")
nosnik_monety = pusty("NosnikMonety", moneta.location.copy(), arm, "Falbana")
nosnik_gemu = pusty("NosnikGemu", gem.location.copy(), arm, "Falbana")
for n, o in (("m", moneta), ("g", gem)):
    pass

# położenie sznura, monety i kryształu względem kości — liczone w spoczynku, zanim powstaną klucze ruchu
bpy.context.view_layer.update()
LOKAL = {ob.name: n.matrix_world.inverted() @ ob.matrix_world
         for ob, n in ((lina_zw, nosnik_liny), (moneta, nosnik_monety), (gem, nosnik_gemu))}

# ------------------------------------------------------------------------------------------------ eksport do gry
GRA = arg("--gra", "")
C_RBX = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # Blender (x, y, z) → Roblox (x, z, -y)
SZTYWNE = [("LinaZwoje", lina_zw), ("Wezel", wezel_ob), ("Petla", petla), ("Koniec1", koniec1), ("Koniec2", koniec2),
           ("Moneta", moneta), ("Krysztal", gem)]
KOMORKA_MAT = {"LinaA": "linaA", "LinaB": "linaB", "Moneta": "zloto", "MonetaC": "zlotoC", "Gem": "gem", "Gem2": "gem2",
               "_Obrys": "obrys"}


def do_rbx(m):
    return C_RBX @ m @ C_RBX.inverted()


def rozloz(m):
    loc, q, sk = do_rbx(m).decompose()
    return [round(loc.x, 4), round(loc.y, 4), round(loc.z, 4)], [round(q.w, 5), round(q.x, 5), round(q.y, 5), round(q.z, 5)], \
        [round(sk.x, 4), round(sk.y, 4), round(sk.z, 4)]


# budżet trójkątów na część (cały model ok. 20 tys.; sznur z dwóch skręconych włókien jest najcięższy)
BUDZET = {"SakwaCialo": 12000, "LinaZwoje": 9000, "Petla": 3500, "Wezel": 2500, "Koniec1": 2000, "Koniec2": 1800,
          "Moneta": 2000, "Krysztal": 200}


def kopia_do_gry(ob, nazwa, mat_gry):
    """Siatka po modyfikatorach (obrys z Solidify wtopiony), UV z komórek atlasu według materiału ściany."""
    mods = [m for m in ob.modifiers if m.type == "ARMATURE"]
    for m in mods:
        m.show_viewport = False
    # upraszczanie PRZED obrysem (Solidify), żeby obrys szedł za uproszczoną powierzchnią
    dg = bpy.context.evaluated_depsgraph_get()
    _m = ob.evaluated_get(dg).to_mesh()
    pelne = sum(len(p.vertices) - 2 for p in _m.polygons)
    ob.evaluated_get(dg).to_mesh_clear()
    cel = BUDZET.get(nazwa, 2000)
    d = None
    if pelne > cel:
        d = ob.modifiers.new("Budzet", "DECIMATE")
        d.ratio = cel / pelne
        i_obr = next((i for i, m in enumerate(ob.modifiers) if m.name == "_Obrys"), len(ob.modifiers) - 1)
        ob.modifiers.move(len(ob.modifiers) - 1, i_obr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    if d is not None:
        ob.modifiers.remove(d)
    for m in mods:
        m.show_viewport = True
    nazwy = [ms.name if ms else "" for ms in me.materials]
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active
    for p in me.polygons:
        nm = nazwy[p.material_index] if p.material_index < len(nazwy) else ""
        if nm in KOMORKA_MAT:
            u, v = uv_komorki(KOMORKA_MAT[nm])
            for li in p.loop_indices:
                uvl.data[li].uv = (u, v)
    for lay in [l for l in me.uv_layers if l != uvl]:
        me.uv_layers.remove(lay)
    me.materials.clear()
    me.materials.append(mat_gry)
    for p in me.polygons:
        p.material_index = 0
    me.name = "Gra" + nazwa
    nowy = bpy.data.objects.new("Gra" + nazwa, me)
    sc.collection.objects.link(nowy)
    nowy.matrix_world = ob.matrix_world.copy()
    return nowy


SPOCZYNEK = {}
DO_GLB = []
if GRA:
    os.makedirs(GRA, exist_ok=True)
    MAT_GRY = bpy.data.materials.new("Sakwa%s" % KRAINA)
    MAT_GRY.use_nodes = True
    MAT_GRY.use_backface_culling = True  # glTF doubleSided = false: obrys (odwrócone ściany) widać tylko od tyłu
    _bs = next(x for x in MAT_GRY.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    _tx = MAT_GRY.node_tree.nodes.new("ShaderNodeTexImage")
    _tx.image, _tx.interpolation = PALETA, "Closest"
    MAT_GRY.node_tree.links.new(_tx.outputs["Color"], _bs.inputs["Base Color"])
    _bs.inputs["Roughness"].default_value = 0.7
    bpy.context.view_layer.update()
    # szkielet bez ruchu (kopia) i ciało w spoczynku z wagami kości
    arm_g = bpy.data.objects.new("GraSakwa", arm.data.copy())
    sc.collection.objects.link(arm_g)
    cialo_g = kopia_do_gry(cialo, "SakwaCialo", MAT_GRY)
    for g in cialo.vertex_groups:
        if g.name not in cialo_g.vertex_groups:
            cialo_g.vertex_groups.new(name=g.name)
    cialo_g.parent = arm_g
    mg = cialo_g.modifiers.new("Kosci", "ARMATURE")
    mg.object = arm_g
    DO_GLB += [arm_g, cialo_g]
    SPOCZYNEK["Sakwa"] = rozloz(arm.matrix_world)
    for nazwa, ob in SZTYWNE:
        k = kopia_do_gry(ob, nazwa, MAT_GRY)
        DO_GLB.append(k)
        SPOCZYNEK[nazwa] = rozloz(ob.matrix_world)
    # środki skrzynek w spoczynku (osie Roblox) — w Studio dopasowanie obrotu i skali importera
    SRODKI = {}
    for o in DO_GLB:
        if o.type != "MESH":
            continue
        pts = [C_RBX @ (o.matrix_world @ v.co) for v in o.data.vertices]
        mn = [min(p[i] for p in pts) for i in range(3)]
        mx = [max(p[i] for p in pts) for i in range(3)]
        SRODKI[o.name] = {"srodek": [round((mn[i] + mx[i]) / 2, 4) for i in range(3)],
                          "rozmiar": [round(mx[i] - mn[i], 4) for i in range(3)]}
    KOSCI_SPOCZ = {b.name: rozloz(b.matrix_local) for b in arm.data.bones}
    bpy.ops.object.select_all(action="DESELECT")
    for o in DO_GLB:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm_g
    bpy.ops.export_scene.gltf(filepath=os.path.join(GRA, "sakwa_%s.glb" % KRAINA), export_format="GLB",
                              use_selection=True, export_yup=True, export_apply=True, export_animations=False,
                              export_materials="EXPORT", export_normals=True, export_skins=True)
    for o in DO_GLB:
        o.hide_render = True

# stół, światła, kamera
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.3, depth=0.2, location=(0, 0, -0.1))
stol = bpy.context.object
stol.data.materials.append(toon("Obrus", "5E3C9E", rant=0.0))
gladko(stol)
bpy.ops.mesh.primitive_torus_add(major_radius=2.3, minor_radius=0.035, location=(0, 0, -0.005))
bpy.context.object.data.materials.append(toon("Lamowka", "FFC23D", rant=0.0))
for nazwa, rot, en, kol, kat in (("Klucz", (50, 0, -38), 1.7, "FFF1DC", 4), ("Kontra", (-62, 0, 20), 2.4, "D9C8FF", 2),
                                 ("Wypel", (70, 0, 160), 0.5, "B9A6FF", 10)):
    s = bpy.data.lights.new(nazwa, "SUN")
    s.energy, s.color, s.angle = en, lin(kol), math.radians(kat)
    o = bpy.data.objects.new(nazwa, s)
    sc.collection.objects.link(o)
    o.rotation_euler = [math.radians(x) for x in rot]

cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
sc.collection.objects.link(cam)
sc.camera = cam
cel = pusty("CelKamery", (0, 0, 0.75))
tr = cam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = cel, "TRACK_NEGATIVE_Z", "UP_Y"

# ------------------------------------------------------------------------------------------------ efekty
SW = swiecacy("Kula", KOLOR, 2.4)
SW_RDZEN = swiecacy("KulaRdzen", "FFFBEA", 3.2)
_jas = "".join("%02X" % ((int(KOLOR[i:i + 2], 16) + 255) // 2) for i in (0, 2, 4))
SW_HALO = swiecacy("KulaHalo", _jas, 2.2, 0.08)
korzen_kuli = pusty("KulaKorzen", (0, 0, 1.15))


def kula_ob(nazwa, r, mat, poz=(0, 0, 0), rodz=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=poz)
    o = bpy.context.object
    o.name = nazwa
    o.data.materials.append(mat)
    gladko(o)
    if rodz:
        przypnij(o, rodz)
    return o


orb = kula_ob("Kula", 0.21, SW, (0, 0, 1.15), korzen_kuli)
rdzen = kula_ob("KulaRdzen", 0.13, SW_RDZEN, (0, 0, 1.15), korzen_kuli)
halo = kula_ob("KulaHalo", 0.4, SW_HALO, (0, 0, 1.15), korzen_kuli)
promienie = pusty("Promienie", (0, 0, 1.15), korzen_kuli)
for i in range(12):
    a = TAU * i / 12
    dl = 0.75 if i % 2 else 0.5
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.045, radius2=0.0, depth=dl)
    p = bpy.context.object
    p.data.materials.append(swiecacy("Prom%d" % i, KOLOR if i % 2 else "FFF6D8", 2.0, 0.5))
    p.rotation_euler = (0, a, 0)
    p.location = Vector((0, 0, 1.15)) + Vector((math.sin(a), 0, math.cos(a))) * (0.3 + dl / 2)
    przypnij(p, promienie)


def gwiazdka(nazwa, mat, r=0.06):
    bm = bmesh.new()
    vs = []
    for i in range(8):
        a = TAU * i / 8
        rr = r if i % 2 == 0 else r * 0.3
        vs.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    c = bm.verts.new((0, 0, 0))
    for i in range(8):
        bm.faces.new((c, vs[i], vs[(i + 1) % 8]))
    o = nowy_obiekt(nazwa, bm)
    o.data.materials.append(mat)
    return o


gwiazdy = []
for i in range(12):
    g = gwiazdka("Gwiazda%d" % i, swiecacy("Gw%d" % i, "FFFFFF" if i % 3 else KOLOR, 4.0), 0.05 + 0.03 * (i % 3))
    gwiazdy.append(g)

bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.2, radius2=0.65, depth=2.6, end_fill_type="NOTHING")
filar = bpy.context.object
filar.name = "Filar"
M_FILAR = swiecacy("Filar", KOLOR, 2.0, 0.0)
filar.data.materials.append(M_FILAR)
ustaw_pivot(filar, (0, 0, filar.location.z - 1.3))
filar.location = (0, -0.05, 1.05)
bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.025, location=(0, 0, 0.02))
fala_ob = bpy.context.object
M_FALA = swiecacy("Fala", "FFF3D0", 3.0, 0.0)
fala_ob.data.materials.append(M_FALA)
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.2, fill_type="NGON", location=(0, 0, 1.06))
rant_sw = bpy.context.object
M_RANT = swiecacy("Rant", KOLOR, 0.0, 1.0)
rant_sw.data.materials.append(M_RANT)
przypnij(rant_sw, arm, "Falbana")
lp = bpy.data.lights.new("Otwor", "POINT")
lp.color, lp.energy, lp.shadow_soft_size = lin(KOLOR), 0.0, 0.3
lob = bpy.data.objects.new("OtworSw", lp)
sc.collection.objects.link(lob)
lob.location = (0, -0.25, 1.45)
przypnij(lob, arm, "Falbana")
lk = bpy.data.lights.new("KulaSw", "POINT")
lk.color, lk.energy, lk.shadow_soft_size = lin(KOLOR), 0.0, 0.4
lko = bpy.data.objects.new("KulaSw", lk)
sc.collection.objects.link(lko)
lko.location = (0, -0.1, 1.15)
przypnij(lko, korzen_kuli)
kurz = []
for i in range(7):
    a = TAU * i / 7
    k = kula_ob("Kurz%d" % i, 0.09, toon("KurzM%d" % i, "F3ECFF", rant=0.0), (0.62 * math.cos(a), 0.62 * math.sin(a) * 0.6, 0.06), seg=16)
    kurz.append((k, a))
puch = []
for i in range(5):
    a = TAU * i / 5
    k = kula_ob("Puch%d" % i, 0.05, toon("PuchM%d" % i, "FFF6E5", rant=0.0), WEZEL, seg=12)
    puch.append((k, a))

# ------------------------------------------------------------------------------------------------ animacja (klucze → też JSON dla gry)
ANIM = {}


def kl(nazwa, ob, f, **wart):
    for atr, w in wart.items():
        if atr == "rot":
            ob.rotation_euler = [math.radians(x) for x in w]
            ob.keyframe_insert("rotation_euler", frame=f)
        elif atr == "loc":
            ob.location = w
            ob.keyframe_insert("location", frame=f)
        elif atr == "skala":
            ob.scale = (w, w, w) if isinstance(w, (int, float)) else w
            ob.keyframe_insert("scale", frame=f)
        ANIM.setdefault(nazwa, []).append({"f": f, atr: list(w) if not isinstance(w, (int, float)) else w})


def klk(kosc, f, loc=None, rot=None):
    pb = arm.pose.bones[kosc]
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert("location", frame=f)
    if rot is not None:
        pb.rotation_euler = [math.radians(x) for x in rot]
        pb.keyframe_insert("rotation_euler", frame=f)
    e = {"f": f}
    if loc is not None:
        e["loc"] = list(loc)
    if rot is not None:
        e["rot"] = list(rot)
    ANIM.setdefault("Kosc_" + kosc, []).append(e)


S = arm
# 1) wpada na stół: rozciągnięta w locie, zgniecenie, odbicie
kl("Sakwa", S, 1, loc=(0, 0, 2.6), skala=(0.88, 0.88, 1.16), rot=(0, 0, -8))
kl("Sakwa", S, 9, loc=(0, 0, 0), skala=(0.88, 0.88, 1.16), rot=(0, 0, 0))
kl("Sakwa", S, 12, skala=(1.2, 1.2, 0.78))
kl("Sakwa", S, 17, skala=(0.95, 0.95, 1.08), loc=(0, 0, 0.05))
kl("Sakwa", S, 22, skala=(1.03, 1.03, 0.97), loc=(0, 0, 0))
kl("Sakwa", S, 27, skala=1.0)
for kosc in ("Cialo", "Szyja", "Falbana"):
    klk(kosc, 1, loc=(0, 0, 0), rot=(0, 0, 0))
klk("Szyja", 9, rot=(0, 0, 0))
klk("Szyja", 13, rot=(-6, 0, 0))
klk("Falbana", 13, rot=(-8, 0, 0))
klk("Szyja", 18, rot=(4, 0, 0))
klk("Falbana", 18, rot=(6, 0, 0))
klk("Szyja", 24, rot=(0, 0, 0))
klk("Falbana", 24, rot=(0, 0, 0))
for i, (k, a) in enumerate(kurz):  # kurz przy lądowaniu
    kl("Kurz%d" % i, k, 9, skala=0.01, loc=(0.55 * math.cos(a), 0.55 * math.sin(a) * 0.7, 0.05))
    kl("Kurz%d" % i, k, 11, skala=1.0)
    kl("Kurz%d" % i, k, 22, skala=0.01, loc=(0.95 * math.cos(a), 0.95 * math.sin(a) * 0.7, 0.2))

# 2) węzeł się rozwiązuje: końce szarpią, pętla się kurczy i znika, puf, sznur luzuje się i spada
for ob, n in ((koniec1, "Koniec1"), (koniec2, "Koniec2"), (petla, "Petla"), (wezel_ob, "Wezel")):
    kl(n, ob, 1, rot=(0, 0, 0), skala=1.0)
for i, f in enumerate(range(28, 46, 4)):
    kl("Koniec1", koniec1, f, rot=(0, 18 if i % 2 else -14, 0))
    kl("Koniec2", koniec2, f + 1, rot=(0, -16 if i % 2 else 12, 0))
    kl("Wezel", wezel_ob, f, rot=(0, 0, 6 if i % 2 else -6))
kl("Petla", petla, 32, skala=1.0, rot=(0, 0, 0))
kl("Petla", petla, 40, skala=(1.15, 1.15, 1.15), rot=(0, 25, 0))
kl("Petla", petla, 47, skala=0.01, rot=(0, -160, 0))
kl("Wezel", wezel_ob, 46, skala=1.0)
kl("Wezel", wezel_ob, 49, skala=1.35)
kl("Wezel", wezel_ob, 52, skala=0.5)
for i, (k, a) in enumerate(puch):
    kl("Puch%d" % i, k, 47, skala=0.01, loc=tuple(WEZEL))
    kl("Puch%d" % i, k, 49, skala=1.0)
    kl("Puch%d" % i, k, 58, skala=0.01, loc=tuple(WEZEL + Vector((0.22 * math.cos(a), -0.08, 0.22 * math.sin(a)))))
kl("Koniec1", koniec1, 50, rot=(0, -30, 0))
kl("Koniec2", koniec2, 50, rot=(0, 34, 0))
# sznur jedzie z szyjką (z nośnika) do klatki 50, potem luzuje się i zsuwa na stół
ZWOLNIJ_LINE = 50

# 3) napięcie: drży, kolor rzadkości przebłyskuje spod falbany, nadyma się (oddechy), unosi na palcach
for f in range(52, 78, 2):
    amp = 1.5 + (f - 52) * 0.22
    s = 1 if (f // 2) % 2 else -1
    kl("Sakwa", S, f, rot=(amp * 0.5 * s, amp * s, 0))
kl("Sakwa", S, 52, skala=1.0)
kl("Sakwa", S, 60, skala=(1.07, 1.07, 1.04))
kl("Sakwa", S, 64, skala=(1.04, 1.04, 1.02))
kl("Sakwa", S, 70, skala=(1.12, 1.12, 1.08))
kl("Sakwa", S, 73, skala=(1.09, 1.09, 1.06))
kl("Sakwa", S, 78, skala=(0.94, 0.94, 1.2), rot=(0, 0, 0))  # wyczekanie przed wybuchem
klk("Szyja", 52, rot=(0, 0, 0))
klk("Falbana", 52, rot=(0, 0, 0))
klk("Szyja", 78, rot=(0, 0, 0), loc=(0, 0.04, 0))
for f, s in ((54, 0.6), (58, 1.4), (61, 0.5), (65, 2.0), (68, 0.8), (72, 3.0), (75, 1.5), (78, 4.0)):
    klucz_mat(M_RANT, f, sila=s)
lp.energy = 0.0
lp.keyframe_insert("energy", frame=52)
lp.energy = 25.0
lp.keyframe_insert("energy", frame=78)

# 4) WYBUCH (80): sakwa flaczeje na bok, szyjka opada, kula wylatuje słupem światła, fala po stole
B = 80
kl("Sakwa", S, B, skala=(1.0, 1.0, 1.0), rot=(0, 0, 0))
kl("Sakwa", S, B + 4, skala=(1.3, 1.24, 0.7), rot=(0, -6, 0))
kl("Sakwa", S, B + 10, skala=(1.18, 1.14, 0.8), rot=(0, -2, 0))
kl("Sakwa", S, B + 16, skala=(1.26, 1.2, 0.72), rot=(0, -5, 0))
kl("Sakwa", S, B + 24, skala=(1.22, 1.18, 0.75), rot=(0, -4, 0))
kl("Sakwa", S, KONIEC, skala=(1.22, 1.18, 0.75), rot=(0, -4, 0))
klk("Szyja", B, rot=(0, 0, 0), loc=(0, 0, 0))
klk("Falbana", B, rot=(0, 0, 0))
klk("Szyja", B + 5, rot=(0, 0, -40), loc=(0, -0.12, 0))
klk("Falbana", B + 5, rot=(0, 0, -30))
klk("Szyja", B + 11, rot=(0, 0, -28), loc=(0, -0.08, 0))
klk("Falbana", B + 11, rot=(0, 0, -18))
klk("Szyja", B + 17, rot=(0, 0, -36), loc=(0, -0.11, 0))
klk("Falbana", B + 17, rot=(0, 0, -26))
klk("Szyja", B + 26, rot=(0, 0, -33), loc=(0, -0.1, 0))
klk("Falbana", B + 26, rot=(0, 0, -23))
klucz_mat(M_RANT, B, sila=6.0)
klucz_mat(M_RANT, B + 14, sila=1.2)
lp.energy = 60.0
lp.keyframe_insert("energy", frame=B + 1)
lp.energy = 6.0
lp.keyframe_insert("energy", frame=B + 20)
klucz_mat(M_FILAR, B - 1, alfa=0.0)
kl("Filar", filar, B - 1, skala=(0.3, 0.3, 0.2))
klucz_mat(M_FILAR, B + 1, alfa=0.55)
kl("Filar", filar, B + 3, skala=(1.0, 1.0, 1.0))
klucz_mat(M_FILAR, B + 18, alfa=0.0)
kl("Filar", filar, B + 18, skala=(1.4, 1.4, 1.1))
klucz_mat(M_FALA, B, alfa=0.0)
kl("Fala", fala_ob, B, skala=0.6)
klucz_mat(M_FALA, B + 2, alfa=0.8)
klucz_mat(M_FALA, B + 16, alfa=0.0)
kl("Fala", fala_ob, B + 16, skala=(5.0, 5.0, 1.0))
# kula
kl("KulaKorzen", korzen_kuli, 1, loc=(0, 0, 0))
for o, n in ((orb, "Kula"), (rdzen, "KulaRdzen"), (halo, "KulaHalo"), (promienie, "Promienie")):
    kl(n, o, B, skala=0.001)
kl("KulaKorzen", korzen_kuli, B, loc=(0, 0, 0.0))
kl("KulaKorzen", korzen_kuli, B + 7, loc=(0, -0.3, 1.35))
kl("KulaKorzen", korzen_kuli, B + 12, loc=(0, -0.35, 1.18))
for f in range(B + 16, KONIEC + 1, 10):
    kl("KulaKorzen", korzen_kuli, f, loc=(0, -0.38, 1.22 + (0.05 if (f // 10) % 2 else -0.02)))
for o, n, s1 in ((orb, "Kula", 1.0), (rdzen, "KulaRdzen", 1.0), (halo, "KulaHalo", 1.0)):
    kl(n, o, B + 5, skala=1.45 * s1)
    kl(n, o, B + 11, skala=0.9 * s1)
    kl(n, o, B + 16, skala=1.05 * s1)
    for f in range(B + 22, KONIEC + 1, 8):
        kl(n, o, f, skala=s1 * (1.04 if (f // 8) % 2 else 0.97))
kl("Promienie", promienie, B + 3, skala=0.01, rot=(0, 0, 0))
kl("Promienie", promienie, B + 10, skala=1.15, rot=(0, -25, 0))
kl("Promienie", promienie, KONIEC, skala=1.0, rot=(0, -150, 0))
lk.energy = 0.0
lk.keyframe_insert("energy", frame=B)
lk.energy = 40.0
lk.keyframe_insert("energy", frame=B + 5)
lk.energy = 14.0
lk.keyframe_insert("energy", frame=B + 20)
for i, g in enumerate(gwiazdy):
    a = TAU * i / len(gwiazdy) + 0.2
    d = 0.55 + 0.35 * ((i * 7) % 5) / 5
    start = B + 6 + (i % 4) * 3
    c = Vector((0, -0.38, 2.37))
    kl("Gwiazda%d" % i, g, 1, skala=0.001)
    kl("Gwiazda%d" % i, g, start, skala=0.001, loc=tuple(c), rot=(0, 0, 0))
    kl("Gwiazda%d" % i, g, start + 4, skala=1.3, loc=tuple(c + Vector((d * math.cos(a), -0.1, d * math.sin(a)))))
    kl("Gwiazda%d" % i, g, start + 12, skala=0.6, rot=(0, 90, 0))
    kl("Gwiazda%d" % i, g, start + 20, skala=1.1)
    kl("Gwiazda%d" % i, g, min(KONIEC, start + 34), skala=0.001, rot=(0, 200, 0),
       loc=tuple(c + Vector((1.25 * d * math.cos(a), -0.15, 1.25 * d * math.sin(a) - 0.25))))

# moneta i kryształ wyskakują i lądują na stole
ZWOLNIJ = B


def lot(ob, nazwa, f0, cel, szczyt, obrot, odbicie):
    p0 = ob.location.copy()
    for i in range(1, 7):
        t = i / 6
        p = p0.lerp(Vector(cel), t) + Vector((0, 0, 4 * szczyt * t * (1 - t)))
        kl(nazwa, ob, f0 + round(14 * t), loc=tuple(p), rot=tuple(x * t for x in obrot))
    kl(nazwa, ob, f0 + 18, loc=tuple(Vector(cel) + Vector((odbicie[0] * 0.5, 0, odbicie[1]))))
    kl(nazwa, ob, f0 + 22, loc=tuple(Vector(cel) + Vector((odbicie[0], 0, 0))))


# ------------------------------------------------------------------------------------------------ kamera
for f, poz, ogn, celz in ((1, (0, -5.0, 1.95), 40, 0.72), (50, (0, -4.9, 1.9), 41, 0.72), (78, (0, -4.6, 1.75), 48, 0.78),
                          (B + 8, (0, -5.5, 2.2), 35, 1.3), (KONIEC, (0, -5.4, 2.15), 36, 1.28)):
    cam.location = poz
    cam.keyframe_insert("location", frame=f)
    cam.data.lens = ogn
    cam.data.keyframe_insert("lens", frame=f)
    cel.location = (0, 0, celz)
    cel.keyframe_insert("location", frame=f)
for i, f in enumerate(range(B, B + 8)):  # wstrząs
    d = 0.06 * (1 - i / 8)
    cam.location = (d * (1 if i % 2 else -1), -4.75 - i * 0.05, 1.8 + d * (1 if i % 3 else -1))
    cam.keyframe_insert("location", frame=f)


def wypiecz_podazanie(ob, nosnik, do_klatki, nazwa):
    """Obiekt jedzie razem z kością (przez nośnik) aż do klatki zwolnienia — klucze co klatkę w przestrzeni świata."""
    sc.frame_set(1)
    bpy.context.view_layer.update()
    lokal = LOKAL[ob.name]
    mats = []
    for f in range(1, do_klatki + 1):
        sc.frame_set(f)
        mats.append((f, nosnik.matrix_world @ lokal))
    for f, m in mats:
        ob.matrix_world = m
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)
        ob.keyframe_insert("scale", frame=f)
    sc.frame_set(1)
    return mats[-1][1]


bpy.context.view_layer.update()
m_lina = wypiecz_podazanie(lina_zw, nosnik_liny, ZWOLNIJ_LINE, "LinaZwoje")
m_mon = wypiecz_podazanie(moneta, nosnik_monety, ZWOLNIJ, "Moneta")
m_gem = wypiecz_podazanie(gem, nosnik_gemu, ZWOLNIJ, "Krysztal")
# sznur: luzuje się (rośnie w poziomie) i zsuwa na stół
pl = m_lina.to_translation()
for f, dz, s, rx in ((ZWOLNIJ_LINE + 4, 0.02, 1.3, 4), (ZWOLNIJ_LINE + 10, -0.45, 1.45, -6), (ZWOLNIJ_LINE + 15, -0.92, 1.6, 2),
                     (ZWOLNIJ_LINE + 18, -0.86, 1.6, 0), (ZWOLNIJ_LINE + 21, -0.94, 1.62, 0)):
    lina_zw.location = pl + Vector((0, 0, dz))
    lina_zw.scale = (s, s, 0.8)
    lina_zw.rotation_euler = (math.radians(rx), 0, 0)
    for a in ("location", "scale", "rotation_euler"):
        lina_zw.keyframe_insert(a, frame=f)
for nazwa in ("Koniec1", "Koniec2"):
    ob = koniec1 if nazwa == "Koniec1" else koniec2
    kl(nazwa, ob, ZWOLNIJ_LINE + 12, rot=(70, 0, 0))
    kl(nazwa, ob, ZWOLNIJ_LINE + 16, rot=(85, 0, 0))
moneta.matrix_world = m_mon
lot(moneta, "Moneta", ZWOLNIJ + 1, (-0.95, -0.35, 0.03), 1.1, (520, 0, 160), (-0.15, 0.06))
moneta.rotation_euler = (0, 0, 0)
gem.matrix_world = m_gem
lot(gem, "Krysztal", ZWOLNIJ + 2, (0.9, -0.3, 0.12), 0.9, (0, 400, 120), (0.1, 0.05))

if GRA:
    # ruch klatka po klatce: obiekt (pozycja, obrót, skala w osiach Roblox) i kości (macierz względem spoczynku kości,
    # w układzie szkieletu) — gra składa z tego CFrame części i Bone.Transform
    klatki = []
    for f in range(1, KONIEC + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        k = {"Sakwa": rozloz(arm.matrix_world)}
        for nazwa, ob in SZTYWNE:
            k[nazwa] = rozloz(ob.matrix_world)
        for pb in arm.pose.bones:
            k["Kosc_" + pb.name] = rozloz(pb.matrix @ pb.bone.matrix_local.inverted())[:2]
        klatki.append(k)
    with open(os.path.join(GRA, "sakwa_ruch_%s.json" % KRAINA), "w", encoding="utf-8") as f:
        json.dump({"fps": 30, "koniec": KONIEC, "wybuch": B, "rozwiazanie": 47, "spoczynek": SPOCZYNEK,
                   "srodki": SRODKI, "kosci": KOSCI_SPOCZ, "klatki": klatki}, f, ensure_ascii=False, separators=(",", ":"))
    print("GOTOWE gra", KRAINA)
    sys.exit(0)

if "--fbx" in argv:
    for o in sc.objects:
        o.select_set(o in (arm, cialo))
    bpy.ops.export_scene.fbx(filepath=arg("--fbx", "sakwa.fbx"), use_selection=True, add_leaf_bones=False,
                             bake_anim=False, apply_scale_options="FBX_SCALE_ALL")

with open(os.path.join(WYJ, "..", "sakwa_anim.json"), "w", encoding="utf-8") as f:
    json.dump({"fps": 30, "koniec": KONIEC, "wybuch": B, "sciezki": ANIM}, f, ensure_ascii=False, indent=0)

if "--tylko" in argv:
    for k in [int(x) for x in arg("--tylko", "1").split(",")]:
        sc.frame_set(k)
        sc.render.filepath = os.path.join(WYJ, "k_%04d" % k)
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("GOTOWE sakwa", KRAINA)
