# -*- coding: utf-8 -*-
"""Nowe rzeczy odcinka 3: Strażnik Gaju jako aktor, jego wielkie oko w dziurze, las za bramą, wygryziona dziura,
siedem świeczek, pranie babci, druty, kapcie i wstęga szalika na czas lotu.

Strażnik ma bryły z modelu gry (swiat/las_potwory_candy/straznik_gaju.py: te same miejsca, proporcje i kolory),
a powierzchnię filmową: ociosany kamień z mchem, żłobione drewno, świecący kryształ. Jednostki gry (Y w górę, przód +Z)
zamienia w3(); cały model stoi pod pustym obiektem w skali GS.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import film as F
import kot as C
import plan_brama as P
import plan_pokoj as Zp
import rekwizyty2 as K2
import rezyser as R
from film import gl, klocek, obiekt, pusty, rad, siatka, superel

RNG = np.random.default_rng(33)
Q = K2.Q
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
GS = 0.56                                       # skala Strażnika: w filmie ok. 2,5 raza wyższy od Crycketa
TURKUS, ZIELEN = "46E6D6", "1CFF55"


def w3(p):
    return Vector((p[0], -p[2], p[1]))


# ------------------------------------------------------------------ materiały
def omszaly(m, kolor="4C7D22", od=0.30, do=0.80, sk=1.3, ile=1.0):
    """Dokłada mech na ścianach patrzących w górę: kolor, matowość i puch zamiast gołego kamienia czy kory."""
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    N = lambda t, **k: _wezel(nt, t, **k)
    geo = N("NewGeometry")
    sx = N("SeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sx.inputs[0])
    sz = N("TexNoise", in_Scale=sk, in_Detail=5.0, in_Roughness=0.65)
    nt.links.new(geo.outputs["Position"], sz.inputs["Vector"])
    su = N("Math", operation="ADD")
    nt.links.new(sx.outputs[2], su.inputs[0])
    ms = N("MapRange", in_3=-0.55, in_4=0.55)
    nt.links.new(sz.outputs[0], ms.inputs[0])
    nt.links.new(ms.outputs[0], su.inputs[1])
    mk = N("MapRange", interpolation_type="SMOOTHSTEP", in_1=od, in_2=do, in_3=0.0, in_4=ile)
    nt.links.new(su.outputs[0], mk.inputs[0])
    dr = N("TexNoise", in_Scale=38.0, in_Detail=3.0)
    nt.links.new(geo.outputs["Position"], dr.inputs["Vector"])
    ra = N("ValToRGB")
    c = np.array(F.hex_(kolor))
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.32, tuple(c * 0.30) + (1,)
    e[1].position, e[1].color = 0.72, tuple(np.minimum(c * 1.5, 1)) + (1,)
    nt.links.new(dr.outputs[0], ra.inputs[0])
    bc = p.inputs["Base Color"]
    mx = N("Mix", data_type="RGBA")
    if bc.is_linked:
        nt.links.new(bc.links[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = bc.default_value
    nt.links.new(ra.outputs[0], mx.inputs[7])
    nt.links.new(mk.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], bc)
    b = N("Bump", in_Strength=0.9, in_Distance=0.05)
    nt.links.new(dr.outputs[0], b.inputs["Height"])
    wa = N("Math", operation="MULTIPLY", in_1=0.9)
    nt.links.new(mk.outputs[0], wa.inputs[0])
    nt.links.new(wa.outputs[0], b.inputs["Strength"])
    no = p.inputs["Normal"]
    if no.is_linked:
        nt.links.new(no.links[0].from_socket, b.inputs["Normal"])
    nt.links.new(b.outputs[0], no)
    return m


def _wezel(nt, typ, **k):
    x = nt.nodes.new("ShaderNode" + typ)
    for a, b in k.items():
        if a.startswith("in_"):
            kl = a[3:]
            x.inputs[int(kl) if kl.isdigit() else kl.replace("_", " ")].default_value = b
        else:
            setattr(x, a, b)
    return x


def m_kora(nazwa, ciemna="1B120D", jasna="6B4630", sk=1.0, mech=0.0, dl=0.08, kolor_mchu="3F6F22"):
    """Kora i żłobione drewno: spękania ciągną się wzdłuż gałęzi (atrybut „uw” = rozwinięty walec)."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    at = w("Attribute", attribute_name="uw")
    info = w("ObjectInfo")
    ma = w("Mapping", in_Scale=(2.6 * sk, 2.6 * sk, 0.55 * sk))
    l(at, ma, "Vector")
    n = w("TexNoise", in_Scale=1.5, in_Detail=9.0, in_Roughness=0.68, in_Distortion=0.9)
    l(ma, n, 0, "Vector")
    vo = w("TexVoronoi", feature="DISTANCE_TO_EDGE", in_Scale=1.9)
    ad = w("VectorMath", operation="ADD")
    zn = w("VectorMath", operation="SCALE")
    zn.inputs[3].default_value = 0.55
    l(n, zn, 1, 0), l(ma, ad, 0, 0), l(zn, ad, 0, 1), l(ad, vo, 0, "Vector")
    pe = w("MapRange", interpolation_type="SMOOTHSTEP", in_1=0.0, in_2=0.20)
    l(vo, pe, 0)
    su = w("Math", operation="MULTIPLY_ADD", in_1=0.55)
    l(n, su, 0, 0), l(pe, su, 0, 2)
    ra = w("ValToRGB")
    a, b = np.array(F.hex_(ciemna)), np.array(F.hex_(jasna))
    e = ra.color_ramp.elements
    e.new(0.5)
    for i, (po, c) in enumerate(((0.25, a), (0.85, b * 0.72), (1.35 / 1.5, b))):
        e[i].position, e[i].color = po, tuple(c) + (1,)
    l(su, ra)
    hs = w("HueSaturation")
    mr = w("MapRange", in_3=0.75, in_4=1.25)
    l(info, mr, "Random"), l(mr, hs, 0, "Value"), l(ra, hs, 0, "Color")
    p = w("BsdfPrincipled", in_Roughness=0.85)
    p.inputs["Specular IOR Level"].default_value = 0.35
    l(hs, p, 0, "Base Color")
    bu = w("Bump", in_Strength=1.0, in_Distance=dl)
    l(su, bu, 0, "Height"), l(bu, p, 0, "Normal"), l(p, out)
    F._mat[nazwa] = m
    if mech:
        omszaly(m, kolor_mchu, 1.05 - mech, 1.55 - mech)
    return m


def m_swieci(nazwa, kolor, moc, baza=None, sss=0.0):
    """Świecenie sterowane z obiektu (własność „moc” 0..1): kryształ, blaszki muchomorów, kropki."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    at = w("Attribute", attribute_type="OBJECT", attribute_name="moc")
    mn = w("Math", operation="MULTIPLY", in_1=moc)
    l(at, mn, "Fac", 0)
    p = w("BsdfPrincipled", in_Base_Color=F.hex_(baza or kolor, 1), in_Roughness=0.25)
    p.inputs["Emission Color"].default_value = F.hex_(kolor, 1)
    p.inputs["Coat Weight"].default_value = 0.5
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.2, 0.3, 0.25)
        p.inputs["Subsurface Scale"].default_value = 0.3
    l(mn, p, 0, "Emission Strength"), l(p, out)
    F._mat[nazwa] = m
    return m


def m_krysztal(fiolet=False):
    """`fiolet`: druga barwa mieszana własnością obiektu „fiolet” 0..1 (odcinek 4; wywołać przed zbudowaniem Strażnika)."""
    if "krysztal" in F._mat:
        return F._mat["krysztal"]
    m, w, l, out = F._wezly("krysztal")
    at = w("Attribute", attribute_type="OBJECT", attribute_name="moc")
    ko = w("TexCoord")
    n = w("TexNoise", in_Scale=1.7, in_Detail=3.0, in_Distortion=1.5)
    l(ko, n, "Object", "Vector")
    lw = w("LayerWeight", in_Blend=0.35)
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.32, F.hex_("04581A", 1)
    e[1].position, e[1].color = 0.80, F.hex_("3CF56A", 1)
    l(n, ra)
    su = w("Math", operation="MULTIPLY_ADD", in_1=1.6, in_2=0.45)
    l(lw, su, "Facing", 0)
    mn = w("Math", operation="MULTIPLY")
    l(su, mn, 0, 0), l(at, mn, "Fac", 1)
    p = w("BsdfPrincipled", in_Base_Color=F.hex_("0E4A20", 1), in_Roughness=0.08)
    p.inputs["Coat Weight"].default_value = 1.0
    if fiolet:
        rf, af, mf = w("ValToRGB"), w("Attribute", attribute_type="OBJECT", attribute_name="fiolet"), w("Mix", data_type="RGBA")
        e = rf.color_ramp.elements
        e[0].position, e[0].color = 0.32, F.hex_("2A0458", 1)
        e[1].position, e[1].color = 0.80, F.hex_("B45CFF", 1)
        mb = w("Mix", data_type="RGBA")
        mb.inputs[6].default_value, mb.inputs[7].default_value = F.hex_("0E4A20", 1), F.hex_("30104E", 1)
        l(n, rf), l(af, mf, "Fac", 0), l(ra, mf, 0, 6), l(rf, mf, 0, 7), l(mf, p, 2, "Emission Color"), l(af, mb, "Fac", 0), l(mb, p, 2, "Base Color")
    else:
        l(ra, p, 0, "Emission Color")
    l(mn, p, 0, "Emission Strength"), l(p, out)
    F._mat["krysztal"] = m
    return m


def _mat_oko_s(nazwa="oko_s", kol=("E4FFC0", "38FF62", "0C8A34", "02180A"), kol2=None):
    """Oko Strażnika: świecąca tęczówka z włóknami, pionowa źrenica. Sterowanie: ox, oz, zrenica (pół szerokości), moc.
    `kol` = barwy od źrenicy do brzegu; `kol2` = drugi zestaw, mieszany własnością obiektu „fiolet” 0..1 (odcinek 4)."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    ko, sx = w("TexCoord"), w("SeparateXYZ")
    l(ko, sx, "Object")
    atr = lambda n: w("Attribute", attribute_type="OBJECT", attribute_name=n)
    dx, dz = w("Math", operation="SUBTRACT"), w("Math", operation="SUBTRACT")
    l(sx, dx, 0, 0), l(atr("ox"), dx, "Fac", 1), l(sx, dz, 2, 0), l(atr("oz"), dz, "Fac", 1)
    v = w("CombineXYZ")
    l(dx, v, 0, 0), l(dz, v, 0, 1)
    d = w("VectorMath", operation="LENGTH")
    l(v, d)
    ka = w("Math", operation="ARCTAN2")
    l(dx, ka, 0, 0), l(dz, ka, 0, 1)
    k7, d3 = w("Math", operation="MULTIPLY", in_1=6.0), w("Math", operation="MULTIPLY", in_1=2.6)
    wv = w("CombineXYZ")
    l(ka, k7), l(k7, wv, 0, 0), l(d, d3, 1, 0), l(d3, wv, 0, 1)
    n = w("TexNoise", in_Scale=2.4, in_Detail=6.0, in_Roughness=0.7)
    l(wv, n, 0, "Vector")
    def tecza(ko_):                                                                # od źrenicy: seledyn → zieleń → ciemny brzeg
        r_ = w("ValToRGB")
        e = r_.color_ramp.elements
        e.new(0.4), e.new(0.7)
        for i, (po, h) in enumerate(zip((0.10, 0.38, 0.70, 0.98), ko_)):
            e[i].position, e[i].color = po, F.hex_(h, 1)
        return r_
    r = tecza(kol)
    dn = w("Math", operation="DIVIDE", in_1=0.262)
    su = w("Math", operation="MULTIPLY_ADD", in_1=0.42, in_2=-0.21)
    l(d, dn, 1, 0), l(n, su, 0, 0)
    ad = w("Math", operation="ADD")
    l(dn, ad, 0, 0), l(su, ad, 0, 1), l(ad, r)
    zr = w("Math", operation="DIVIDE")
    l(dx, zr, 0, 0), l(atr("zrenica"), zr, "Fac", 1)
    zh = w("Math", operation="DIVIDE", in_1=0.185)
    l(dz, zh, 0, 0)
    a2, b2 = w("Math", operation="ABSOLUTE"), w("Math", operation="MULTIPLY")
    l(zr, a2), l(zh, b2, 0, 0), l(zh, b2, 0, 1)
    s2 = w("Math", operation="ADD")
    l(a2, s2, 0, 0), l(b2, s2, 0, 1)
    kr = w("MapRange", interpolation_type="SMOOTHSTEP", in_1=0.90, in_2=1.10)
    l(s2, kr)
    mx = w("Mix", data_type="RGBA")
    mx.inputs[6].default_value = (0.0006, 0.002, 0.001, 1)
    l(kr, mx, 0, 0)
    if kol2:
        r2, mf = tecza(kol2), w("Mix", data_type="RGBA")
        l(ad, r2), l(atr("fiolet"), mf, "Fac", 0), l(r, mf, 0, 6), l(r2, mf, 0, 7), l(mf, mx, 2, 7)
    else:
        l(r, mx, 0, 7)
    mo = w("Math", operation="MULTIPLY", in_1=2.3)
    l(atr("moc"), mo, "Fac", 0)
    p = w("BsdfPrincipled", in_Roughness=0.3, in_Coat_Weight=1.0, in_Coat_Roughness=0.0)
    l(mx, p, 2, "Base Color"), l(mx, p, 2, "Emission Color"), l(mo, p, 0, "Emission Strength"), l(p, out)
    F._mat[nazwa] = m
    return m


def materialy():
    """Kamień (trzy odcienie), drewno, mech i liście Strażnika oraz lasu."""
    M = {}
    M["kamien"] = omszaly(F.m_tekstura("s_kamien", "mur2", 0.30, (0.74, 0.76, 0.80), 1.05, (0.45, 1.0), 1.0, 0.10, roznica=0.10, nasyc=0.35), "4C7D22", 0.62, 1.05, 0.9)
    M["jasny"] = omszaly(F.m_tekstura("s_jasny", "mur2", 0.45, (0.98, 0.96, 0.88), 1.55, (0.45, 1.0), 0.9, 0.06, roznica=0.06, nasyc=0.25), "5B8E28", 0.85, 1.25, 1.2, 0.8)
    M["ciemny"] = F.m_tekstura("s_ciemny", "mur2", 0.40, (0.40, 0.40, 0.50), 0.75, (0.45, 1.0), 1.0, 0.08, roznica=0.08, nasyc=0.4)
    M["drewno"] = m_kora("s_drewno", "2A1408", "9A5A2C", 1.0, 0.0, 0.07)
    M["drewnoC"] = m_kora("s_drewnoC", "160A05", "5E331A", 1.0, 0.0, 0.07)
    M["szczelina"] = F.m_gladki("s_szczelina", "0A070E", 0.9)
    M["lisc"] = F.m_gladki("s_lisc", "4F9E26", 0.45, polysk=0.25, sss=0.25)
    M["liscC"] = F.m_gladki("s_liscC", "1F6B2C", 0.5, polysk=0.2, sss=0.2)
    M["krysztal"] = m_krysztal()
    return M


# ------------------------------------------------------------------ bryły
def _gladz(ob, faza=None, kat=35):
    """Fazka i ważone normalne: płaskie ściosy z miękką krawędzią."""
    if faza:
        b = ob.modifiers.new("faza", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = faza, 2, "ANGLE", rad(18)
    ob.modifiers.new("norm", "WEIGHTED_NORMAL")
    return ob


def glaz(r, n=3.4, ile=54, ziarno=0, sila=0.13, laczenie=10):
    """Ociosany głaz: wypukła otoczka losowych punktów miękkiego sześcianu; ściany prawie płaskie są scalone."""
    q = np.random.default_rng(5000 + ziarno)
    s = q.normal(0, 1, (ile, 3))
    s = np.concatenate([s, np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float) * q.uniform(0.86, 1.04, (8, 1))])
    s = s / (np.abs(s) ** n).sum(1, keepdims=True) ** (1 / n) * (1 - sila * q.random((len(s), 1)))
    s = s * np.asarray(r)
    bm = bmesh.new()
    for p in s:
        bm.verts.new(tuple(p))
    wy = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=list({g for g in wy["geom_interior"] + wy["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(laczenie), verts=bm.verts[:], edges=bm.edges[:])
    bm.verts.index_update()
    v = np.array([tuple(x.co) for x in bm.verts])
    f = [tuple(x.index for x in p.verts) for p in bm.faces]
    bm.free()
    return v, f


def _gesta(p, r, gest):
    """Łamana wygładzona krzywą Catmulla-Roma."""
    p = np.asarray(p, float)
    r = np.full(len(p), float(r)) if np.isscalar(r) else np.asarray(r, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    wp, wr = [], []
    for i in range(len(p) - 1):
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        for j in range(gest):
            t = j / gest
            wp.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
            wr.append(r[i] + (r[i + 1] - r[i]) * (t * t * (3 - 2 * t)))
    return np.array(wp + [p[-1]]), np.array(wr + [r[-1]])


def konar(p, r, seg=16, gest=5, zlob=0.10, ile=5, skret=0.35, guzy=0.05, ziarno=0):
    """Gałąź albo korzeń: żłobiony, skręcony przekrój i guzy. Zwraca (v, f, uw)."""
    q = np.random.default_rng(900 + ziarno)
    p, r = _gesta(p, r, gest)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.cross(t[0], (0.13, 0.2, 1.0))
    if np.linalg.norm(n) < 1e-2:
        n = np.cross(t[0], (1, 0, 0))
    fi = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    fz = q.uniform(0, 6, 4)
    dlu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    v, f, uw = [], [], []
    for i in range(len(p)):
        n = n - t[i] * n.dot(t[i])
        n /= np.linalg.norm(n) + 1e-9
        b = np.cross(t[i], n)
        s = dlu[i]
        k = 1 + zlob * np.sin(ile * fi + skret * 6 * s + fz[0]) + zlob * 0.5 * np.sin((ile * 2 + 1) * fi + fz[1] - s * 2) + guzy * np.sin(s * 5.3 + fz[2]) * np.sin(2 * fi + fz[3])
        rr = r[i] * k
        v.append(p[i] + rr[:, None] * (np.cos(fi)[:, None] * n + np.sin(fi)[:, None] * b))
        uw.append(np.stack([np.cos(fi) * r[i], np.sin(fi) * r[i], np.full(seg, s)], 1))
        if i:
            for j in range(seg):
                a, c = (i - 1) * seg + j, (i - 1) * seg + (j + 1) % seg
                f.append((a, c, c + seg, a + seg))
    m = len(p) * seg
    v.append(p[[0, -1]])
    uw.append(np.array([(0, 0, 0), (0, 0, dlu[-1])]))
    f += [(m, (j + 1) % seg, j) for j in range(seg)] + [(m + 1, m - seg + j, m - seg + (j + 1) % seg) for j in range(seg)]
    return np.concatenate(v), f, np.concatenate(uw)


def siatka_uw(nazwa, v, f, uw, mat, gladko=True):
    me = siatka(nazwa, v, f, mat, gladko)
    a = me.attributes.new("uw", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.asarray(uw, np.float32).ravel())
    return me


def toczony_uw(nazwa, prof, mat, seg=28, faldy=None, splaszcz=1.0):
    v, f = F.obrotowa(prof, seg, faldy)
    v[:, 1] *= splaszcz
    return siatka_uw(nazwa, v, f, v, mat)


def lisc(dl=0.5, sz=0.32, gr=0.02, n=7, zlam=0.10):
    """Liść z załamaniem wzdłuż nerwu: nasada w zerze, rośnie w +Z, wierzch patrzy w −Y."""
    v, f = [], []
    for i in range(n + 1):
        u = i / n
        w = sz / 2 * math.sin(math.pi * min(1, u ** 0.8)) ** 0.85 if 0 < u < 1 else 0.0
        for j in (-1, -0.5, 0, 0.5, 1):
            v.append((j * w, -zlam * dl * math.sin(u * 2.4) + abs(j) * w * 0.45, u * dl))
    for i in range(n):
        for j in range(4):
            a = i * 5 + j
            f.append((a, a + 1, a + 6, a + 5))
    return np.array(v), f


def mech(nazwa, rodzic, poz, r, rot=None, dl=0.16, gest=900, jasny="78B435", ciemny="2C6A24", n=2.6, dol=True):
    """Poducha mchu z prawdziwych źdźbeł (te same włosy co futro)."""
    v, f = superel(r, n, 14)
    v = v * (1 + 0.10 * np.sin(v @ np.array([[5, 1, 2], [1, 6, -2], [2, -1, 5]]).T / max(r) * 1.1 + 1).sum(1, keepdims=True) / 2)
    a, b = np.array(F.hex_(jasny)), np.array(F.hex_(ciemny))

    def kol(p):
        k = np.clip(0.5 + 0.55 * np.sin(p @ np.array([7.1, 3.3, 5.9]) / max(r) + 1) * np.sin(p @ np.array([-3.7, 6.1, 4.3]) / max(r)) + 0.35 * p[:, 2] / r[2], 0, 1)[:, None]
        return b + (a - b) * k
    return F.futro(nazwa, v, f, rodzic, kol, dl, gest, (0, 0, 0.25), (lambda p: p[:, 2] > -0.35 * r[2]) if dol else None, poz, gr=0.011, kladz=0.25, rozrzut=0.45, pkt=4, rot=rot)


# ------------------------------------------------------------------ oko Strażnika (to samo w głowie i w dziurze)
def oko_s(rodzic, poz, skala, mat_pow, brew=None, nazwa="oko_s", mat=None):
    """Gałka z powiekami z kamienia; skala = (x, y, z) względem oka kota. Zwraca słownik części."""
    r = pusty(nazwa, rodzic, poz)
    r.scale = skala
    a = C.OKO
    o = obiekt(nazwa + "_g", siatka(nazwa + "_g", *superel((a["a"], a["gl"], a["b"]), 2.0, 26), mat or _mat_oko_s()), r)
    o["ox"], o["oz"], o["zrenica"], o["moc"] = 0.0, 0.0, 0.05, 1.0
    pow_ = []
    for dol in (False, True):
        p = C._powieka(nazwa + ("_powD" if dol else "_powG"), r, (0, 0, 0), "4E4C5C", dol)
        p.data.materials[0] = mat_pow
        p.data.materials[1] = F.m_gladki("s_szczelina", "0A070E", 0.9)
        p.modifiers["gr"].thickness = 0.05
        pow_.append(p)
    fi = np.linspace(0, 2 * math.pi, 48)
    v, f = F.rura(np.stack([np.cos(fi) * a["a"] * 1.02, 0 * fi - 0.03, np.sin(fi) * a["b"] * 1.02], 1), 0.016, 10)
    obiekt(nazwa + "_ob", siatka(nazwa + "_ob", v, f, F.m_gladki("s_szczelina", "0A070E", 0.9)), r)
    return dict(r=r, oko=o, powG=pow_[0], powD=pow_[1], brew=brew)


def oko_klatka(O, kl, zamk=0.0, dol=0.05, x=0.0, z=0.0, zrenica=0.05, moc=1.0):
    """zamk 0..1 (0 = szeroko otwarte), dol = podniesienie dolnej powieki, zrenica = pół szerokości źrenicy."""
    o = O["oko"]
    o["ox"], o["oz"], o["zrenica"], o["moc"] = float(x), float(z), float(max(0.004, zrenica)), float(moc)
    for n in ("ox", "oz", "zrenica", "moc"):
        o.keyframe_insert('["%s"]' % n, frame=kl)
    C.ustaw_powieke(O["powG"], 0.06 + 0.94 * zamk)
    C.ustaw_powieke(O["powD"], dol + 0.45 * zamk)
    for q in (O["powG"], O["powD"]):
        for j in range(1, 5):
            q.data.shape_keys.key_blocks["k%d" % j].keyframe_insert("value", frame=kl)


# ------------------------------------------------------------------ Strażnik Gaju
PIW = {                                            # stawy w jednostkach gry (jak w szkielecie modelu)
    "biodra": ((0, 5.0, 0), None), "tulow": ((0, 6.4, 0), "biodra"), "glowa": ((0, 10.35, 0.25), "tulow"),
    "ramieL": ((3.3, 9.7, 0), "tulow"), "przedL": ((3.3, 7.2, 0), "ramieL"), "dlonL": ((3.3, 4.9, 0), "przedL"),
    "ramieP": ((-3.3, 9.7, 0), "tulow"), "przedP": ((-3.3, 7.2, 0), "ramieP"), "dlonP": ((-3.3, 4.9, 0), "przedP"),
    "stopaL": ((1.35, 0, 0), None), "stopaP": ((-1.35, 0, 0), None),
}
PROF = [(1.5, 6.15), (2.0, 6.55), (2.38, 7.4), (2.75, 8.5), (2.86, 9.4), (2.5, 10.0), (1.7, 10.4), (0.02, 10.5)]
KRYSZ = (0, 8.4)
GL_SR, GL_R = (0, 11.55, 0.46), (3.15 / 2, 2.65 / 2, 2.85 / 2)


def _lico(x, y, wysun=0.0):
    """Punkt na przedniej ścianie tułowia (jednostki gry)."""
    for (r0, y0), (r1, y1) in zip(PROF, PROF[1:]):
        if y0 <= y <= y1:
            r = r0 + (r1 - r0) * (y - y0) / (y1 - y0)
            return (x, y, 0.62 * math.sqrt(max(0.0, r * r - x * x)) + wysun)
    raise ValueError(y)


def _na_glowie(az, wzn, wysun=0.0):
    a, b = rad(az), rad(wzn)
    d = (math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b))
    s = 1 / math.sqrt(sum((d[i] / GL_R[i]) ** 2 for i in range(3)))
    return tuple(GL_SR[i] + d[i] * (s + wysun) for i in range(3))


def straznik(gest=1.0, nogi=True, korona=True):
    """Zwraca słownik: pusty obiekt każdego stawu, oczy, brwi, kryształ, broda, palce."""
    M = materialy()
    root = pusty("straznik")
    root.scale = (GS,) * 3
    B = {"root": root}
    for n, (p, rodz) in PIW.items():
        a = w3(p) - (w3(PIW[rodz][0]) if rodz else Vector((0, 0, 0)))
        B[n] = pusty("s_" + n, B[rodz] if rodz else root, a)
    S = dict(B=B, M=M, oczy=[], brwi=[], broda=[], palce=[], mech=[])
    z = [0]

    def do(staw, nazwa, me, poz=(0, 0, 0), rot=None, faza=None, gladz=True):
        o = obiekt("s_" + nazwa, me, B[staw], w3(poz) - w3(PIW[staw][0]), rot)
        return _gladz(o, faza) if gladz else o

    def kam(staw, nazwa, poz, r, mat="kamien", rot=None, n=3.4, ile=54, faza=0.07, sila=0.12):
        """r = półwymiary (x, wysokość, głębokość) jak w grze."""
        z[0] += 1
        v, f = glaz((r[0], r[2], r[1]), n, ile, z[0], sila)
        return do(staw, nazwa, siatka("s_" + nazwa, v, f, M[mat], True), poz, rot, faza)

    def kon(staw, nazwa, pkt, r, mat="drewno", **k):
        z[0] += 1
        v, f, uw = konar([tuple(w3(q) - w3(PIW[staw][0])) for q in pkt], r, ziarno=z[0], **k)
        return obiekt("s_" + nazwa, siatka_uw("s_" + nazwa, v, f, uw, M[mat]), B[staw])

    def li(staw, poz, dl, sz, rot, mat="lisc"):
        o = obiekt("s_lisc", siatka("s_lisc", *lisc(dl, sz), M[mat]), B[staw], w3(poz) - w3(PIW[staw][0]), rot)
        o.modifiers.new("gr", "SOLIDIFY").thickness = 0.03
        return o

    # --- nogi: korzenie zamiast stóp, plecione pnie, kamienne kolana i uda
    if nogi:
        for s, zn in (("L", 1), ("P", -1)):
            x, st = zn * 1.35, "stopa" + s
            v, f = F.obrotowa([(1.5, -0.05), (1.22, 0.25), (1.0, 0.7), (0.90, 1.3), (0.80, 2.1), (0.74, 3.0), (0.70, 3.3)], 44, lambda fi, r, zz: 1 + 0.10 * math.sin(6 * fi + 1.7 * zz) + 0.05 * math.sin(11 * fi - zz * 2.6))
            obiekt("s_pien", siatka_uw("s_pien", v, f, v, M["drewno"]), B[st])
            for i, (a, dl) in enumerate(((-26, 2.35), (16, 2.6), (62, 2.3), (118, 2.1), (200, 1.9), (258, 1.9))):
                k = (zn * math.sin(rad(a)), math.cos(rad(a)))
                m = (zn * math.sin(rad(a + 14)), math.cos(rad(a + 14)))
                kon(st, "korzen", [(x + 0.35 * k[0], 1.15, 0.35 * k[1]), (x + 0.85 * k[0], 0.55, 0.85 * k[1]), (x + 1.45 * k[0], 0.22, 1.45 * k[1]), (x + dl * m[0], 0.02, dl * m[1]), (x + (dl + 0.5) * m[0], -0.18, (dl + 0.5) * m[1])],
                    [0.42, 0.40, 0.31, 0.19, 0.08], "drewnoC" if i % 2 else "drewno", seg=14, gest=5, zlob=0.12, skret=0.5)
            for yy, rr in ((1.45, 0.96), (2.35, 0.84)):                          # oploty
                kon(st, "oplot", [(x + rr * math.sin(q), yy + 0.16 * math.sin(q * 2 + zn), rr * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 9)], 0.13, "drewnoC", seg=8, gest=3)
            kam(st, "kolano", (x, 3.05, 0.42), (0.74, 0.62, 0.62), "jasny", faza=0.06)
            kam(st, "udo", (x, 4.15, 0), (1.06, 1.26, 1.12))
            kam(st, "udo_pl", (x + zn * 0.10, 4.2, 0.92), (0.64, 0.70, 0.30), "jasny", faza=0.05)
            S["mech"].append(mech("s_mech_udo", B[st], w3((x + zn * 0.42, 5.02, 0.15)) - w3(PIW[st][0]), (0.62, 0.72, 0.24), (0, zn * 22, 0), 0.20, 420 * gest))
        kam("biodra", "miednica", (0, 5.65, 0), (2.0, 0.95, 1.42))
        for x, dl, m in ((-0.62, 1.7, "lisc"), (0.6, 1.6, "lisc"), (0.0, 2.2, "liscC"), (-1.15, 1.2, "liscC"), (1.15, 1.2, "liscC")):
            li("biodra", (x, 6.15, 1.46), dl, 1.0, (0, 180 + x * 12, 0), m)
        for k in (0, 1):
            kon("biodra", "pas", [(2.12 * math.sin(q), 6.28 + (0.16 if k else -0.16) * math.cos(6 * q), 1.52 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 26)], 0.24, "drewnoC" if k else "drewno", seg=12, gest=2)

    # --- tułów: odwrócony klin z głazów, płyty piersi, pnącza
    v, f = F.obrotowa(PROF, 36, lambda fi, r, zz: 1 + 0.03 * math.sin(3 * fi + zz) + 0.02 * math.sin(7 * fi - zz * 3))
    v[:, 1] *= 0.60
    v = v + 0.05 * np.sin(v @ np.array([[2.1, 0.7, 1.3], [0.4, 2.6, -1.1], [-1.2, 0.8, 2.3]]).T * 1.2)
    do("tulow", "tulow", siatka("s_tulow", v, f, M["szczelina"]), (0, 0, 0), None, None, False)
    q = np.random.default_rng(77)
    for y0, r0, n0, h in ((6.9, 2.08, 7, 0.62), (7.95, 2.42, 8, 0.64), (9.05, 2.66, 8, 0.66), (9.95, 2.35, 7, 0.55)):   # pasy głazów jak mur; przód zostawia miejsce na kryształ
        for i in range(n0):
            a = 2 * math.pi * (i + (0.5 if y0 in (7.95, 9.95) else 0.0)) / n0
            x, zz = r0 * math.sin(a), 0.60 * r0 * math.cos(a)
            if zz > 0.75 and abs(x) < 1.05 and 7.3 < y0 < 9.6:
                continue
            o = kam("tulow", "glaz", (x * 0.92, y0 + q.uniform(-0.06, 0.06), zz * 0.90), (0.98 + q.uniform(-0.08, 0.1), h, 0.66), "kamien" if i % 4 else "ciemny", (0, 0, -math.degrees(math.atan2(x, zz * 1.7))), ile=40, faza=0.06)
            o.name = "s_glaz"
    for zn in (1, -1):
        a = _lico(zn * 1.5, 9.55)
        kam("tulow", "piers", (a[0], a[1], a[2] + 0.10), (0.92, 0.62, 0.36), "jasny", (-14, zn * 10, zn * 22), faza=0.06)
        S["mech"].append(mech("s_mech_bark", B["tulow"], w3((zn * 2.45, 10.45, 0.0)) - w3(PIW["tulow"][0]), (1.02, 1.05, 0.36), (0, zn * 14, 0), 0.24, 420 * gest))
    S["mech"].append(mech("s_mech_kark", B["tulow"], w3((0, 10.5, -0.75)) - w3(PIW["tulow"][0]), (1.45, 0.75, 0.36), None, 0.24, 420 * gest))
    kon("tulow", "pnacze", [(-2.5, 10.6, 0.9), _lico(-2.05, 9.9, 0.34), _lico(-1.95, 8.9, 0.34), _lico(-1.5, 7.9, 0.36), _lico(-1.55, 6.95, 0.30)], [0.20, 0.20, 0.17, 0.15, 0.10], "drewno", seg=12)
    for (x, y), a in (((-2.0, 9.1), 60), ((-1.7, 8.3), -50), ((-1.5, 7.5), 70), ((-2.1, 9.7), -35)):
        li("tulow", _lico(x, y, 0.48), 0.72, 0.46, (-16, a, 0))
    kon("tulow", "splot", [((2.16 + 0.05 * (i % 2)) * math.sin(2 * math.pi * i / 14), 6.72 + (0.14 if i % 2 else -0.14), 1.40 * math.cos(2 * math.pi * i / 14)) for i in range(15)], 0.24, "drewno", seg=12, gest=3)
    # kryształ w plecionej oprawie
    z0 = _lico(0, KRYSZ[1])[2]
    do("tulow", "gniazdo", siatka("s_gniazdo", *superel((1.05, 0.30, 1.22), 2.2, 14), M["szczelina"]), (0, KRYSZ[1], z0 + 0.02), None, None, False)
    kon("tulow", "oprawa", [(1.02 * math.sin(q), KRYSZ[1] + 1.18 * math.cos(q), z0 + 0.26) for q in np.linspace(0, 2 * math.pi, 15)], 0.21, "drewno", seg=12, gest=3, zlob=0.16, ile=3, skret=1.2)
    for a in (0, 90, 180, 270):
        b = rad(a)
        kam("tulow", "oprawa_k", (1.05 * math.sin(b), KRYSZ[1] + 1.22 * math.cos(b), z0 + 0.30), (0.30, 0.30, 0.28), "jasny", ile=26, faza=0.04)
    v, f = F.obrotowa([(0.0, -1.02), (0.64, -0.36), (0.66, 0.30), (0.34, 0.82), (0.0, 1.02)], 6)
    kr = do("tulow", "krysztal", siatka("s_krysztal", v, f, M["krysztal"], False), (0, KRYSZ[1], z0 + 0.36), None, 0.03)
    kr["moc"] = 0.0
    S["krysztal"] = kr
    S["krysztal_sw"] = R.swiatlo("POINT", (0, 0, 0), moc=0, kolor="3CFF74", rozm=0.45, nazwa="krysztal_sw", rodzic=B["tulow"])
    S["krysztal_sw"].location = w3((0, KRYSZ[1], z0 + 2.3)) - w3(PIW["tulow"][0])
    # --- głowa
    v, f = glaz((GL_R[0], GL_R[2], GL_R[1]), 3.0, 90, 301, 0.07, 8)
    do("glowa", "glowa", siatka("s_glowa", v, f, M["kamien"]), GL_SR, None, 0.09)
    for s, zn in (("L", 1), ("P", -1)):
        a = _na_glowie(zn * 24, 3)
        kam("glowa", "oczodol", (a[0], a[1] - 0.02, a[2] - 0.24), (0.60, 0.50, 0.36), "ciemny", (0, zn * 6, zn * 20), faza=0.05)
        O = oko_s(B["glowa"], w3((a[0], a[1], a[2] + 0.02)) - w3(PIW["glowa"][0]), (2.05, 1.6, 1.42), M["ciemny"])
        O["r"].rotation_quaternion = Q(Z, zn * 13) @ Q(Y, -zn * 8)
        S["oczy"].append(O)
        b = pusty("s_brew", B["glowa"], w3((a[0] + zn * 0.03, a[1] + 0.66, a[2] + 0.10)) - w3(PIW["glowa"][0]))
        v, f = glaz((0.92, 0.42, 0.34), 3.2, 40, 320 + zn, 0.10)
        _gladz(obiekt("s_brew_k", siatka("s_brew_k", v, f, M["jasny"]), b), 0.06)
        S["brwi"].append((b, b.location.copy(), zn))
        c = _na_glowie(zn * 42, -21)
        kam("glowa", "policzek", (c[0], c[1], c[2] - 0.10), (0.46, 0.34, 0.30), "jasny", (0, 0, zn * 38), ile=30, faza=0.05)
        kon("glowa", "zylka", [_na_glowie(zn * a, b, 0.02) for a, b in ((78, 34), (70, 14), (76, -6), (66, -30))], [0.07, 0.10, 0.09, 0.05], "drewnoC", seg=8)
    kam("glowa", "nos", (0, 11.15, 1.92), (0.40, 0.50, 0.42), "jasny", (14, 0, 0), ile=34, faza=0.06)
    do("glowa", "usta", siatka("s_usta", *superel((0.98, 0.46, 0.34), 2.6, 14), M["szczelina"]), (0, 10.60, 1.40), None, None, False)
    for x in (-0.54, -0.18, 0.18, 0.54):
        kam("glowa", "zab", (x, 10.70, 1.82 - abs(x) * 0.18), (0.15, 0.17, 0.12), "jasny", ile=20, faza=0.025)
    kam("glowa", "szczeka", (0, 10.38, 1.42), (1.16, 0.32, 0.62), "kamien", ile=44, faza=0.06)
    for i, (x, dl) in enumerate(((-0.78, 0.9), (-0.40, 1.25), (0.0, 1.5), (0.40, 1.25), (0.78, 0.9))):      # broda z korzonków, każdy na własnym zawiasie
        b = pusty("s_broda%d" % i, B["glowa"], w3((x, 10.24, 1.86 - abs(x) * 0.2)) - w3(PIW["glowa"][0]))
        v, f, uw = konar([(0, 0.05, 0.12), (0.03, -0.10, -0.25 * dl), (-0.05 + x * 0.1, -0.02, -0.62 * dl), (x * 0.16, -0.12, -dl)], [0.20, 0.19, 0.12, 0.03], 12, 5, ziarno=400 + i)
        obiekt("s_broda", siatka_uw("s_broda", v, f, uw, M["drewno" if i % 2 else "drewnoC"]), b)
        S["broda"].append(b)
    # --- korona: opaska, klejnot, gałęzie z kępami liści
    if korona:
        ky, kz = 12.765, 0.48
        S["mech"].append(mech("s_mech_glowa", B["glowa"], w3((0, ky + 0.02, 0.36)) - w3(PIW["glowa"][0]), (1.30, 1.15, 0.30), None, 0.24, 460 * gest))
        for k in (0, 1):
            kon("glowa", "obrecz", [((1.50 + 0.05 * k) * math.sin(q), ky - 0.22 + (0.15 if k else -0.15) * math.cos(5 * q) + 0.1 * math.cos(q), kz + 1.42 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 22)], 0.19, "drewnoC" if k else "drewno", seg=12, gest=3)
        v, f = F.obrotowa([(0.0, -0.44), (0.27, -0.14), (0.28, 0.14), (0.14, 0.36), (0.0, 0.46)], 6)
        S["klejnot"] = do("glowa", "klejnot", siatka("s_klejnot", v, f, M["krysztal"], False), (0, ky, kz + 1.62), None, 0.015)
        S["klejnot"]["moc"] = 0.0

        def g(pkt, szer):
            kon("glowa", "galaz", [(a * 1.15, ky + b, kz + c * 1.15) for a, b, c in pkt], [v * 0.62 for v in szer], "drewno", seg=12, zlob=0.14)

        me = [siatka("s_li%d" % i, *lisc(0.52 + 0.08 * i, 0.34), M["lisc" if i else "liscC"]) for i in range(3)]

        def kepka(a, b, c, r, n=16):
            for i in range(n):
                k = q.normal(0, 1, 3)
                k /= np.linalg.norm(k)
                k[2] = abs(k[2]) * 0.8 + 0.1 * k[2]
                o = obiekt("s_li", me[i % 3], B["glowa"], w3((a * 1.15, ky + b, kz + c * 1.15)) - w3(PIW["glowa"][0]) + Vector(k) * r * 0.35, None, r * q.uniform(1.0, 1.5))
                o.rotation_quaternion = Vector(Z).rotation_difference(Vector(k)) @ Q(Z, q.uniform(0, 360))
        for zn in (1, -1):
            g([(zn * 0.8, -0.05, 0.05), (zn * 1.4, 0.75, 0.0), (zn * 1.95, 1.35, -0.08), (zn * 2.5, 1.62, -0.15)], [0.56, 0.5, 0.36, 0.14])
            g([(zn * 1.80, 1.20, -0.08), (zn * 1.85, 1.75, 0.05), (zn * 1.65, 2.25, 0.10)], [0.34, 0.24, 0.10])
            g([(zn * 0.5, -0.05, 0.72), (zn * 0.8, 0.7, 0.95), (zn * 0.95, 1.25, 1.1)], [0.4, 0.32, 0.12])
            g([(zn * 0.7, -0.05, -0.55), (zn * 1.15, 0.7, -1.0), (zn * 1.4, 1.25, -1.35)], [0.42, 0.34, 0.12])
            kepka(zn * 2.45, 1.55, -0.14, 0.78, 22)
            kepka(zn * 1.68, 2.15, 0.08, 0.58, 14)
            kepka(zn * 0.93, 1.20, 1.08, 0.55, 14)
            kepka(zn * 1.38, 1.18, -1.32, 0.55, 14)
        g([(0.0, -0.05, -0.5), (0.12, 0.9, -0.8), (-0.1, 1.5, -1.05)], [0.44, 0.34, 0.12])
        kepka(-0.08, 1.45, -1.02, 0.64, 16)
    # --- ręce
    for s, zn in (("L", 1), ("P", -1)):
        x = zn * 3.3
        kam("ramie" + s, "bark", (x, 9.7, 0), (1.27, 1.22, 1.27), ile=70, faza=0.09)
        kam("ramie" + s, "bark2", (x + zn * 0.35, 10.25, 0.25), (0.80, 0.62, 0.85), "jasny", (0, zn * 20, 0), faza=0.07)
        S["mech"].append(mech("s_mech_ramie", B["ramie" + s], w3((x + zn * 0.10, 10.78, -0.1)) - w3(PIW["ramie" + s][0]), (0.98, 1.0, 0.30), (0, zn * 12, 0), 0.24, 420 * gest))
        v, f = F.obrotowa([(0.78, -2.55), (0.68, -2.0), (0.70, -1.4), (0.80, -0.7), (0.80, -0.3)], 32, lambda fi, r, zz: 1 + 0.11 * math.sin(5 * fi + 2.4 * zz) + 0.05 * math.sin(9 * fi - zz * 3))
        obiekt("s_ramie_d", siatka_uw("s_ramie_d", v, f, v, M["drewno"]), B["ramie" + s])
        kon("ramie" + s, "oplot", [(x + 0.82 * math.sin(q), 7.95 + 0.20 * math.sin(q * 2), 0.82 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 10)], 0.14, "drewnoC", seg=8, gest=3)
        kam("przed" + s, "lokiec", (x, 7.1, -0.15), (0.78, 0.62, 0.74), "jasny", faza=0.06)
        kam("przed" + s, "przedramie", (x, 6.05, 0.05), (1.02, 1.05, 1.02), ile=60, faza=0.08)
        kon("przed" + s, "opaska", [(x + 1.06 * math.sin(q), 5.35 + 0.05 * math.sin(q * 4), 0.05 + 1.06 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 14)], 0.21, "drewno", seg=12, gest=3)
        S["mech"].append(mech("s_mech_prz", B["przed" + s], w3((x + zn * 0.86, 6.45, 0.0)) - w3(PIW["przed" + s][0]), (0.26, 0.62, 0.50), (0, zn * 60, 0), 0.20, 380 * gest))
        # dłoń: śródręcze, cztery palce po dwa człony, kciuk; w spoczynku lekko zgięte
        kam("dlon" + s, "srodrecze", (x, 4.15, 0.02), (1.04, 0.80, 0.62), "ciemny", ile=50, faza=0.08)
        pal = []
        for i, xx in enumerate((-0.76, -0.26, 0.26, 0.76)):
            a = pusty("s_palec", B["dlon" + s], w3((x + xx, 3.52, 0.10)) - w3(PIW["dlon" + s][0]))
            b = pusty("s_palec2", a, (0, 0, -0.88))
            for r, gdzie, dl, zz in ((0.29, a, 0.54, -0.42), (0.25, b, 0.50, -0.42)):
                z[0] += 1
                v, f = glaz((r, r * 0.95, dl), 3.0, 44, z[0], 0.09)
                _gladz(obiekt("s_palec_k", siatka("s_palec_k", v, f, M["kamien"]), gdzie, (0, 0, zz)), 0.05)
            pal.append((a, b))
        a = pusty("s_kciuk", B["dlon" + s], w3((x - zn * 0.98, 4.35, 0.42)) - w3(PIW["dlon" + s][0]))
        b = pusty("s_kciuk2", a, (0, 0, -0.78))
        for r, gdzie, dl, zz in ((0.31, a, 0.50, -0.36), (0.26, b, 0.44, -0.36)):
            z[0] += 1
            v, f = glaz((r, r, dl), 3.0, 40, z[0], 0.09)
            _gladz(obiekt("s_kciuk_k", siatka("s_kciuk_k", v, f, M["kamien"]), gdzie, (0, 0, zz)), 0.05)
        S["palce"].append((pal, (a, b), zn))
    return S


def straznik_poza(S, kl, poz=(0, 0, 0), kier=0.0, biodra=(0, 0, 0), tulow=(0, 0, 0), glowa=(0, 0, 0), oczy=None, brwi=(0.0, 0.0), krysztal=0.0, sila=26.0, oddech=0.0,
                  broda=(0.0, 0.0), rekaL=None, rekaP=None, palceL=0.55, palceP=0.55, stopaL=(0, 0, 0), stopaP=(0, 0, 0)):
    """Kąty jak u kota: tulow=(w przód, obrót, przechył), glowa=(w górę, ku lewej, przechył); brwi=(wysunięcie w górę, gniew 0..1).
    reka = (nadgarstek w świecie, kierunek palców w świecie, kierunek grzbietu dłoni w świecie, biegun łokcia w świecie) albo None = zwisa;
    palce = zgięcie 0..1 (liczba albo cztery liczby + kciuk). stopa = przesunięcie w jednostkach gry (x, y, z w górę)."""
    B = S["B"]
    r = B["root"]
    r.location, r.rotation_quaternion = poz, Q(Z, kier)
    F.nagraj(r, kl)
    B["biodra"].location = w3(PIW["biodra"][0]) + Vector(biodra)
    F.nagraj(B["biodra"], kl, rot=False)
    B["tulow"].rotation_quaternion = Q(Z, tulow[1]) @ Q(X, tulow[0]) @ Q(Y, tulow[2])
    B["tulow"].scale = (1 + 0.010 * oddech, 1 + 0.022 * oddech, 1 + 0.008 * oddech)
    F.nagraj(B["tulow"], kl, loc=False, sk=True)
    B["glowa"].rotation_quaternion = Q(Z, glowa[1]) @ Q(X, -glowa[0]) @ Q(Y, glowa[2])
    F.nagraj(B["glowa"], kl, loc=False)
    for s, d in (("L", stopaL), ("P", stopaP)):
        B["stopa" + s].location = w3(PIW["stopa" + s][0]) + Vector(d)
        F.nagraj(B["stopa" + s], kl, rot=False)
    oc = dict(zamk=0.0, dol=0.06, x=0.0, z=0.0, zrenica=0.05, moc=1.0)
    oc.update(oczy or {})
    for i, O in enumerate(S["oczy"]):
        d = dict(oc)
        if "zamkP" in d:
            d["zamk"] = d["zamkP"] if i else d["zamk"]
            d.pop("zamkP")
        oko_klatka(O, kl, **d)
    for b, p0, zn in S["brwi"]:
        b.location = p0 + Vector((-zn * 0.10 * brwi[1], -0.04 * brwi[1], 0.34 * brwi[0] - 0.12 * brwi[1]))
        b.rotation_quaternion = Q(Z, zn * 16) @ Q(Y, -zn * (4 + 20 * brwi[1] - 14 * max(0.0, brwi[0])))
        F.nagraj(b, kl)
    S["krysztal"]["moc"] = float(krysztal * 2.4)
    S["krysztal"].keyframe_insert('["moc"]', frame=kl)
    if "klejnot" in S:
        S["klejnot"]["moc"] = float(krysztal * 1.6)
        S["klejnot"].keyframe_insert('["moc"]', frame=kl)
    S["krysztal_sw"].data.energy = sila * krysztal
    S["krysztal_sw"].data.keyframe_insert("energy", frame=kl)
    for i, b in enumerate(S["broda"]):
        b.rotation_quaternion = Q(X, broda[0] + 2.5 * math.sin(kl * 0.09 + i * 0.8)) @ Q(Y, broda[1] + 2.0 * math.sin(kl * 0.07 + i * 1.3))
        F.nagraj(b, kl, loc=False)
    bpy.context.view_layer.update()
    for (pal, kc, zn), s, cel, zg in zip(S["palce"], "LP", (rekaL, rekaP), (palceL, palceP)):
        ra, pr, dl = B["ramie" + s], B["przed" + s], B["dlon" + s]
        if cel is None:
            ra.rotation_quaternion = Q(Y, -zn * 6) @ Q(X, -4)
            pr.rotation_quaternion = Q(X, -10)
            dl.rotation_quaternion = Q(X, -4)
        else:
            T = (B["tulow"].matrix_world @ Matrix.Translation(ra.location)).inverted()          # układ barku
            c, bi = T @ Vector(cel[0]), T.to_3x3() @ Vector(cel[3] if len(cel) > 3 else (zn, 0.6, -0.4))
            lk, kn = F.ik2((0, 0, 0), c, 2.5, 2.3, bi)
            q1 = Vector((0, 0, -1)).rotation_difference(lk)
            q2 = Vector((0, 0, -1)).rotation_difference(q1.inverted() @ (kn - lk))
            ra.rotation_quaternion, pr.rotation_quaternion = q1, q2
            A = T.to_3x3().normalized()
            k = (A @ Vector(cel[1])).normalized()                                               # kierunek palców: −Z dłoni
            g = A @ Vector(cel[2])                                                              # grzbiet dłoni: +Y dłoni (tył), przód −Y to wnętrze
            g = (g - k * g.dot(k)).normalized()
            m = Matrix((g.cross(-k), g, -k)).transposed()
            dl.rotation_quaternion = (q1 @ q2).inverted() @ m.to_quaternion()
        for o in (ra, pr, dl):
            F.nagraj(o, kl, loc=False)
        zz = list(zg) if isinstance(zg, (tuple, list)) else [zg] * 5
        for (a, b), u in zip(pal, zz):
            a.rotation_quaternion, b.rotation_quaternion = Q(X, -88 * u), Q(X, -96 * u)
            F.nagraj(a, kl, loc=False), F.nagraj(b, kl, loc=False)
        a, b = kc
        a.rotation_quaternion, b.rotation_quaternion = Q(Y, zn * (26 - 46 * zz[4])) @ Q(X, -30 - 30 * zz[4]), Q(X, -44 * zz[4])
        F.nagraj(a, kl, loc=False), F.nagraj(b, kl, loc=False)


# ------------------------------------------------------------------ wielkie oko w dziurze
def oko_w_dziurze(poz=(-0.93, 0.86, 0.60), sk=2.15, gest=1.0, mat=None):
    """Policzek Strażnika przy samej dziurze: gałka, powieki, brew, nos i mech — same zbliżenia, bez reszty ciała."""
    M = materialy()
    r = pusty("oko_d", None, poz)
    r.rotation_quaternion = Q(Y, 5)
    O = oko_s(r, (0, 0, 0), (sk, sk * 0.72, sk * 0.86), M["ciemny"], nazwa="oko_d", mat=mat)
    a, b, g = C.OKO["a"] * sk, C.OKO["b"] * sk * 0.86, C.OKO["gl"] * sk * 0.72

    def kam(p, rr, mat="kamien", rot=None, z=0, faza=0.035, ile=60):
        v, f = glaz(rr, 3.2, ile, 700 + z, 0.10)
        return _gladz(obiekt("oko_d_k", siatka("oko_d_k", v, f, M[mat]), r, p, rot), faza)
    kam((0, 0.70, 0.0), (1.75, 0.45, 1.40), "ciemny", None, 1)                                # tło: ciemny kamień za gałką
    for i in range(13):                                                                        # wieniec głazików wokół oczodołu, wysunięty przed brzeg gałki
        q = 2 * math.pi * (i + 0.5) / 13
        kam((1.24 * a * math.cos(q), -0.02 + 0.04 * math.sin(3 * q), 1.27 * b * math.sin(q)), (0.15, 0.20, 0.105), "kamien" if i % 3 else "jasny", (0, -math.degrees(q) + 90, 0), 10 + i)
    for i in range(15):                                                                        # drugi, szerszy wieniec wypełnia szpary między oczodołem a brzegiem dziury
        q = 2 * math.pi * i / 15
        kam((1.70 * a * math.cos(q), 0.16 + 0.03 * math.sin(5 * q), 1.66 * b * math.sin(q)), (0.27, 0.24, 0.19), "jasny" if i % 4 == 1 else "kamien", (0, -math.degrees(q) + 90, 0), 50 + i)
    kam((-a * 1.95, -0.02, -0.12), (0.34, 0.42, 0.50), "jasny", (0, 14, 0), 31)                 # nos
    kam((a * 2.05, 0.04, -0.02), (0.40, 0.40, 0.80), "kamien", (0, -8, 0), 32)
    kam((0.1, 0.04, -b * 1.90), (1.05, 0.36, 0.24), "kamien", (0, 4, 0), 33)
    kam((-0.1, 0.10, b * 2.0), (1.15, 0.40, 0.26), "kamien", (0, -3, 0), 34)
    br = pusty("oko_d_brew", r, (0.04, -0.12, b * 1.42))
    v, f = glaz((a * 1.55, 0.28, 0.20), 3.0, 60, 740, 0.09)
    _gladz(obiekt("oko_d_br", siatka("oko_d_br", v, f, M["jasny"]), br), 0.035)
    mech("oko_d_mech", br, (0.12, 0.08, 0.19), (a * 1.25, 0.24, 0.10), None, 0.11, 2600 * gest)
    mech("oko_d_mech2", r, (a * 1.70, -0.05, -b * 1.15), (0.22, 0.16, 0.13), None, 0.09, 2600 * gest)
    O["brew"], O["root"], O["brew0"] = br, r, br.location.copy()
    s = R.swiatlo("AREA", (0, 0, 0), moc=0, kolor="4CFF7A", rozm=1.0, nazwa="oko_d_sw", rodzic=r)   # zielony blask oka na bruku i na twarzy kota
    s.location, s.rotation_quaternion = (0, -g - 0.16, 0.0), R.patrz((0, 0, 0), (0, -1, -0.10))
    s.visible_camera = False
    O["sw"] = s
    return O


def oko_d_klatka(O, kl, zamk=0.0, dol=0.05, x=0.0, z=0.0, zrenica=0.05, moc=1.0, brew=0.0, gniew=0.0, przes=(0, 0, 0), sila=20.0):
    oko_klatka(O, kl, zamk, dol, x, z, zrenica, moc)
    O["brew"].location = O["brew0"] + Vector((0, 0, 0.16 * brew - 0.10 * gniew))
    O["brew"].rotation_quaternion = Q(Y, 10 * gniew - 6 * brew)
    F.nagraj(O["brew"], kl)
    if "p0" not in O:
        O["p0"] = O["root"].location.copy()
    O["root"].location = O["p0"] + Vector(przes)
    F.nagraj(O["root"], kl, rot=False)
    O["sw"].data.energy = sila * moc * (1 - 0.85 * zamk)
    O["sw"].data.keyframe_insert("energy", frame=kl)


# ------------------------------------------------------------------ las
def _teren(x, y):
    """Wysokość leśnego podłoża: płasko przy bramie i na środku, pagórki po bokach."""
    b = np.clip((np.abs(x) - 2.2) / 5.0, 0, 1) ** 1.3
    d = np.clip((y - 0.8) / 2.0, 0, 1)
    return d * (0.05 * np.sin(x * 1.3 + 0.5) * np.sin(y * 1.1) + b * (0.45 + 0.32 * np.sin(x * 0.7 + y * 0.5) + 0.22 * np.sin(y * 0.9 - x * 0.4)))


def podloze(x0=-15, x1=15, y0=0.4, y1=40, trawa=((-3.5, 3.5, 1.0, 7.5),), gest=260, dl=0.11, zaglab=0.0):
    """Mech z pagórkami; w prostokątach `trawa` rosną prawdziwe źdźbła. `zaglab` = o ile obniżyć mech pod trawą: obie siatki mają inną gęstość
    i bez tego mech wystaje spod trawy kanciastymi ciemnymi plamami (widać je, gdy kamera patrzy z góry)."""
    nx, ny = int((x1 - x0) * 3), int((y1 - y0) * 3)
    gx, gy = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)
    a, b = np.meshgrid(gx, gy, indexing="ij")
    z = _teren(a, b) + 0.018 * np.sin(a * 5.1 + b * 2.3) * np.sin(b * 4.7 - a)
    for ax, bx, ay, by in trawa if zaglab else ():                                       # dopiero oczko od brzegu, żeby skos schował się pod trawą
        z = z - zaglab * ((a > ax + 0.36) & (a < bx - 0.36) & (b > ay + 0.36) & (b < by - 0.36))
    v = np.stack([a, b, z], -1).reshape(-1, 3)
    i = np.arange((nx + 1) * (ny + 1)).reshape(nx + 1, ny + 1)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    m = F.m_gladki("sciolka", "14100A", 0.95, szum_sk=5)
    if not m.get("mech"):
        omszaly(m, "28451C", 0.80, 1.30, 0.55, 0.85)
        m["mech"] = 1
    obiekt("podloze", siatka("podloze", v, f, m))
    ja, ci = np.array(F.hex_("5E9A34")), np.array(F.hex_("173F20"))
    for k, (ax, bx, ay, by) in enumerate(trawa):
        mx, my = int((bx - ax) * 5), int((by - ay) * 5)
        a, b = np.meshgrid(np.linspace(ax, bx, mx + 1), np.linspace(ay, by, my + 1), indexing="ij")
        z = _teren(a, b) + 0.018 * np.sin(a * 5.1 + b * 2.3) * np.sin(b * 4.7 - a) + 0.004
        i = np.arange((mx + 1) * (my + 1)).reshape(mx + 1, my + 1)
        f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)

        def plama(p):
            return np.sin(p[:, 0] * 1.7 + 1) * np.sin(p[:, 1] * 1.3) + 0.6 * np.sin(p[:, 0] * 3.9 - p[:, 1] * 2.8)

        def kol(p):
            u = np.clip(0.5 + 0.4 * plama(p), 0, 1)[:, None]
            return ci + (ja - ci) * u
        F.futro("trawa%d" % k, np.stack([a, b, z], -1).reshape(-1, 3), f, None, kol, dl, gest, (0.1, 0.05, 0.3), lambda p: plama(p) > -0.75, gr=0.010, kladz=0.18, rozrzut=0.55, pkt=4, dl_fn=lambda p: 0.7 + 0.5 * np.clip(plama(p), -0.5, 1))


def w_scenie(p):
    return -3.0 < p.x < 3.1 and p.y < 10.5


def pien(x, y, r=1.3, h=16.0, ziarno=0, mat=None, korz=7, nagi=False, z=None):
    """Olbrzymi pień: żebra, rozchylona podstawa, korzenie pełznące po ziemi."""
    q = np.random.default_rng(1200 + ziarno)
    mat = mat or m_kora("pien", "0E0B0B", "4A3A34", 0.42, 0.42, 0.22)
    zz = float(_teren(np.array(x), np.array(y))) if z is None else z
    k = pusty("pien", None, (x, y, zz - 0.15))
    k.rotation_quaternion = Q(X, q.uniform(-3, 3)) @ Q(Y, q.uniform(-3, 3)) @ Q(Z, q.uniform(0, 360))
    a = q.uniform(0, 6, 4)
    prof = [(r * (1 + 0.85 * math.exp(-t * 2.6)), t * h * 0.30 if t < 1 else h * (0.30 + (t - 1) * 0.70)) for t in np.concatenate([np.linspace(0, 1, 9), np.linspace(1.15, 2.0, 6)])]
    prof = [(rr * (1 - 0.22 * (zz_ / h)), zz_) for rr, zz_ in prof]

    def fa(fi, rr, zz_):
        d = math.exp(-zz_ / (r * 1.6))
        return 1 + (0.07 + 0.22 * d) * math.sin(5 * fi + a[0] + 0.12 * zz_) + (0.04 + 0.08 * d) * math.sin(9 * fi + a[1] - 0.2 * zz_) + 0.03 * math.sin(17 * fi + a[2])
    v, f = F.obrotowa(prof, 64, fa)
    v[:, 0] += 0.25 * np.sin(v[:, 2] / h * 3 + a[3]) * v[:, 2] / h * r
    obiekt("pien", siatka_uw("pien", v, f, v, mat), k)
    if not nagi:
        for i in range(korz):
            b = 2 * math.pi * (i + q.uniform(-0.25, 0.25)) / korz
            d, bo = np.array([math.cos(b), math.sin(b)]), np.array([-math.sin(b), math.cos(b)])
            L, sk = r * q.uniform(1.8, 3.0), q.uniform(-0.5, 0.5)
            while L > 0.4 * r and w_scenie(k.rotation_quaternion @ Vector((*(d * (r * 1.4 + L) + bo * sk * 1.6 * r), 0)) + Vector((x, y, 0))):    # korzeń nie wchodzi tam, gdzie grają aktorzy
                L *= 0.88
            pk = [(*(d * r * 0.9), r * 0.95), (*(d * r * 1.45), r * 0.42), (*(d * r * 2.0 + bo * sk * 0.5 * r), r * 0.20), (*(d * (r * 1.6 + L * 0.6) + bo * sk * r), 0.16), (*(d * (r * 1.4 + L) + bo * sk * 1.6 * r), -0.10)]
            v, f, uw = konar(pk, [r * 0.42, r * 0.34, r * 0.24, r * 0.15, r * 0.05], 14, 5, 0.12, ziarno=int(ziarno * 31 + i))
            obiekt("pien_k", siatka_uw("pien_k", v, f, uw, mat), k)
    return k


def grzyb(poz, h=1.0, r=0.6, kolor="B3242E", swiatlo=TURKUS, przechyl=(0, 0), ziarno=0, kropki=9, moc=1.0, zarowka=0.0):
    """Świecący muchomor: lśniący kapelusz z kropkami, blaszki i pierścień świecą od spodu. Zwraca słownik do gaszenia."""
    q = np.random.default_rng(1500 + ziarno)
    k = pusty("grzyb", None, poz)
    k.rotation_quaternion = Q(X, przechyl[0]) @ Q(Y, przechyl[1]) @ Q(Z, q.uniform(0, 360))
    ka = F.m_gladki("kapelusz" + kolor, kolor, 0.28, polysk=0.6, sss=0.35, szum_sk=7)
    no = F.m_gladki("noga_g", "CFC7B4", 0.7, sss=0.35, szum_sk=9)
    bl = m_swieci("blaszki" + swiatlo, swiatlo, 3.2, sss=0.2)
    kr = m_swieci("kropki" + swiatlo, "BFFFF2", 1.0, "F4F0E0", 0.2)
    wy = q.uniform(-0.10, 0.10, 2) * h
    pr = [(r * 0.26, -0.05), (r * 0.23, h * 0.12), (r * 0.17, h * 0.45), (r * 0.16, h * 0.80), (r * 0.18, h)]
    v, f = F.obrotowa(pr, 20, lambda fi, rr, zz: 1 + 0.05 * math.sin(4 * fi + zz * 5))
    v[:, 0] += wy[0] * np.sin(v[:, 2] / h * math.pi)
    v[:, 1] += wy[1] * np.sin(v[:, 2] / h * math.pi)
    obiekt("grzyb_n", siatka("grzyb_n", v, f, no), k)
    fa = lambda fi, rr, zz: 1 + 0.035 * math.sin(3 * fi + 1) + 0.02 * math.sin(7 * fi)
    dach = [(r * math.sin(t) ** 0.85, h + r * 0.62 * (math.cos(t) ** 0.9 if t < math.pi / 2 else 0) - r * 0.06) for t in np.linspace(0.02, math.pi / 2, 12)] + [(r * 0.99, h - r * 0.13), (r * 0.93, h - r * 0.12)]
    obiekt("grzyb_k", siatka("grzyb_k", *F.obrotowa(dach, 40, fa), ka), k)
    ż = [(r * 0.95, h - r * 0.10), (r * 0.70, h - r * 0.03), (r * 0.40, h + r * 0.02), (r * 0.17, h - r * 0.02)]
    v, f = F.obrotowa(ż, 72, lambda fi, rr, zz: fa(fi, rr, zz))
    v[:, 2] += r * 0.030 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 36)
    G = [obiekt("grzyb_b", siatka("grzyb_b", v, f, bl), k)]
    G.append(obiekt("grzyb_p", siatka("grzyb_p", *F.obrotowa([(r * 0.17, h * 0.74), (r * 0.30, h * 0.66), (r * 0.34, h * 0.62), (r * 0.31, h * 0.63), (r * 0.17, h * 0.72)], 28, lambda fi, rr, zz: 1 + 0.06 * math.sin(9 * fi)), bl), k))
    for i in range(kropki):
        t, fi = (0.15 + 1.15 * ((i + 0.5) / kropki) ** 0.7), i * 2.39996 + q.uniform(-0.2, 0.2)
        x, zz = r * math.sin(t) ** 0.85, h + r * 0.62 * math.cos(t) ** 0.9 - r * 0.06
        n = Vector((math.cos(fi) * math.sin(t) * 0.62, math.sin(fi) * math.sin(t) * 0.62, math.cos(t))).normalized()
        s = r * q.uniform(0.07, 0.15)
        o = obiekt("grzyb_o", siatka("grzyb_o", *superel((s, s, s * 0.35), 2.2, 6), kr), k, (x * math.cos(fi), x * math.sin(fi), zz))
        o.rotation_quaternion = Vector(Z).rotation_difference(n)
        G.append(o)
    for o in G:
        o["moc"] = float(moc)
    s = None
    if zarowka:
        s = R.swiatlo("POINT", (0, 0, 0), moc=zarowka * moc, kolor=swiatlo, rozm=r * 0.45, nazwa="grzyb_sw", rodzic=k)
        s.location = (0, 0, h - r * 0.62)
        s.visible_camera = False
    return dict(root=k, swieci=G, sw=s, zar=zarowka, moc=moc, poz=Vector(poz))


def grzyb_klatka(g, kl, u):
    """u = 0..1 jasności."""
    for o in g["swieci"]:
        o["moc"] = float(g["moc"] * u)
        o.keyframe_insert('["moc"]', frame=kl)
    if g["sw"]:
        g["sw"].data.energy = g["zar"] * g["moc"] * u
        g["sw"].data.keyframe_insert("energy", frame=kl)


_paproc = {}


def paproc(poz, sk=1.0, kier=0.0, n=9):
    """Paproć z łuków z listkami; siatka wspólna, stawiana wiele razy."""
    if n not in _paproc:
        v, f = [], []
        lv, lf = lisc(1.0, 0.36, n=3, zlam=0.1)
        for i in range(n):
            a = 2 * math.pi * i / n + 0.3 * (i % 2)
            dl, wz = 1.25 + 0.25 * (i % 3), 0.95 + 0.2 * (i % 2)
            for j in range(15):
                u = (j + 1) / 15
                r = dl * u
                z = wz * math.sin(u * 2.35)
                p = np.array([r * math.cos(a), r * math.sin(a), z])
                tl = 0.40 * math.sin(math.pi * min(1, u * 0.9 + 0.12)) + 0.05
                for zn in (1, -1):
                    d = np.array([-math.sin(a) * zn + 0.45 * math.cos(a), math.cos(a) * zn + 0.45 * math.sin(a), -0.15 - 0.4 * u])
                    q = Vector(Z).rotation_difference(Vector(d)) @ Q(Z, 90)
                    b = sum(len(w) for w in v)
                    v.append(np.array([tuple(q @ Vector(w)) for w in lv]) * tl + p)
                    f += [tuple(b + w for w in ff) for ff in lf]
        me = siatka("paproc", np.concatenate(v), f, F.m_gladki("paproc", "2C6B34", 0.5, polysk=0.15, sss=0.2))
        _paproc[n] = me
    o = obiekt("paproc", _paproc[n], None, poz, (0, 0, kier), sk)
    return o


def pylki(N, x, y, z, ile=140, r=0.012, kolor="9CFFF0", moc=6.0, ziarno=0, dryf=0.12, bez=()):
    """Świecące zarodniki unoszące się w powietrzu; ruch wolny i ciągły. `bez` = numery pyłków, które wchodzą między kamerę a twarz (reszta zostaje na swoich miejscach)."""
    q = np.random.default_rng(60 + ziarno)
    m = F.m_swiatlo("pylek" + kolor, kolor, moc)
    me = siatka("pylek", *superel((1, 1, 1), 2, 5), m)
    for i in range(ile):
        o = obiekt("pylek", me, None, None or (0, 0, 0), None, float(r * q.uniform(0.35, 1.5) ** 1.3))
        p = np.array([q.uniform(*x), q.uniform(*y), q.uniform(*z)])
        a, w, v = q.uniform(0, 6, 3), q.uniform(0.3, 0.9, 3), np.array([q.normal(0, 0.05), q.normal(0, 0.05), q.uniform(0.02, 0.14)])
        o.visible_shadow = False
        for kl in range(0, N + 8, 6):
            t = (kl - 1) / R.KL
            o.location = p + v * t + dryf * np.sin(a + w * t * 1.6)
            o.keyframe_insert("location", frame=kl)
        if i in bez:
            bpy.data.objects.remove(o)


def ksiezyc_las(moc=900, cel=(0, 5, 1.5), kolor="8FE6F2", tyl=500):
    """Zimny snop z góry przez korony i kontra z głębi lasu."""
    R.swiatlo("AREA", (-4.6, 1.4, 9.5), cel, moc, kolor, 1.6)
    R.swiatlo("AREA", (4.8, 14.0, 8.0), cel, tyl, TURKUS, 2.4)


def las(N, trawa=((-3.5, 3.5, 1.0, 7.5),), gest=240, grzyby=True, y1=40, mgla=0.022, swiat=0.20, dal=True, paprocie=True, y0=0.4, dl=0.11, bez=(), wolne=(), zaglab=0.0):
    """Las za bramą: podłoże, pnie, muchomory (lista do gaszenia od najdalszych), paprocie, mgła. `bez` = numery pni, które zasłoniłyby kamerę,
    `wolne` = pasy (x0, y0, x1, y1, promień) bez paproci i muchomorów, żeby nic nie stało między kamerą a aktorem."""
    def w_pasie(x, y):
        for x0, y_0, x1, y_1, r in wolne:
            d = Vector((x1 - x0, y_1 - y_0))
            u = max(0.0, min(1.0, ((x - x0) * d.x + (y - y_0) * d.y) / d.length_squared))
            if (Vector((x, y)) - Vector((x0, y_0)) - d * u).length < r:
                return True
        return False
    podloze(-16, 16, y0, y1, trawa, gest, dl, zaglab)
    for i, (x, y, r, h) in enumerate(((-6.2, 6.0, 1.55, 18), (6.6, 7.4, 1.75, 19), (-3.9, 13.8, 1.35, 20), (3.9, 15.0, 1.5, 21), (-9.6, 13.0, 2.1, 22), (10.4, 15.5, 2.3, 22), (-4.6, 23.5, 1.7, 24), (-8.4, 21.0, 1.7, 23), (6.6, 23.5, 1.9, 24), (-13.0, 22.0, 2.6, 25), (13.5, 26.0, 2.6, 25), (-3.6, 31.0, 2.0, 26), (4.9, 33.0, 2.2, 26))[: 13 if dal else 5]):
        if i not in bez:
            pien(x, y, r, h, i, nagi=y > 20)
    G = []
    if grzyby:
        #        x     y     h     r    kolor     żarówka  przechył
        for i, (x, y, h, r, ko, za, pr) in enumerate((
                (-1.9, 27.0, 5.6, 3.0, "8E1E3A", 900, (3, 4)), (3.2, 24.5, 4.6, 2.4, "B3242E", 700, (0, -5)), (-6.0, 17.5, 4.2, 2.2, "B3242E", 520, (0, 6)),
                (6.4, 17.0, 3.8, 2.0, "7A2A6E", 460, (4, -4)), (-2.1, 16.2, 2.6, 1.3, "C23A2A", 240, (0, 8)), (2.7, 13.4, 2.2, 1.1, "B3242E", 190, (-4, -7)),
                (-5.5, 9.6, 1.9, 1.0, "B3242E", 150, (3, 9)), (5.4, 10.3, 1.55, 0.85, "7A2A6E", 110, (0, -9)), (-3.1, 4.9, 1.05, 0.62, "C23A2A", 46, (-6, 8)),
                (3.5, 4.4, 0.92, 0.52, "B3242E", 38, (5, -8)))):
            z = float(_teren(np.array(x), np.array(y)))
            if not w_pasie(x, y):
                G.append(grzyb((x, y, z), h, r, ko, TURKUS, pr, i, 11 if r > 0.8 else 8, 1.0, za))
        q = np.random.default_rng(91)
        for i in range(26):                                                                  # drobnica w kępach
            bx, by = ((-3.4, 5.6), (3.9, 5.2), (-2.6, 3.0), (3.6, 6.6), (-5.2, 8.2), (5.0, 11.4), (-1.6, 12.4))[i % 7]
            x, y = bx + q.normal(0, 0.42), by + q.normal(0, 0.42)
            h = q.uniform(0.14, 0.42)
            pr, sz = tuple(q.uniform(-14, 14, 2)), h * q.uniform(0.5, 0.75)
            if w_pasie(x, y):
                continue
            g = grzyb((x, y, float(_teren(np.array(x), np.array(y)))), h, sz, ("C23A2A", "B3242E", "7A2A6E")[i % 3], TURKUS, pr, 40 + i, 5, 1.0)
            g["male"] = True
            G.append(g)
    if paprocie:
        q = np.random.default_rng(17)
        for i in range(30):
            zn = 1 if i % 2 else -1
            x, y = zn * q.uniform(2.6, 6.2), q.uniform(1.6, 15)
            sk, ob = q.uniform(0.55, 1.15), q.uniform(0, 360)
            if not w_pasie(x, y):
                paproc((x, y, float(_teren(np.array(x), np.array(y))) - 0.03), sk, ob)
    if mgla:
        R.mgla((0, 18, 7), (38, 46, 18), mgla, "9BD8DC", 0.35)
    R.swiat("0B2A33", swiat)
    return G


def liany(M, x, y0, y1, z=8.5, ile=9, ziarno=0):
    """Zwisające pnącza w górze kadru."""
    q = np.random.default_rng(210 + ziarno)
    k = m_kora("liana", "0B0F0A", "33402A", 2.0)
    li = F.m_gladki("s_liscC", "1F6B2C", 0.5, polysk=0.2, sss=0.2)
    me = siatka("liana_l", *lisc(0.30, 0.17), li)
    for i in range(ile):
        a, b = q.uniform(*x), q.uniform(y0, y1)
        L = q.uniform(1.2, 4.0)
        p = [(a + 0.12 * math.sin(j * 1.1 + i), b, z - L * j / 5) for j in range(6)]
        v, f, uw = konar(p, [0.05, 0.045, 0.04, 0.035, 0.03, 0.012], 8, 4, ziarno=i)
        obiekt("liana", siatka_uw("liana", v, f, uw, k))
        for j in range(int(L * 5)):
            u = q.uniform(0.1, 1.0) * 5
            c = np.array(p[int(min(4, u))]) + (np.array(p[int(min(4, u)) + 1]) - np.array(p[int(min(4, u))])) * (u - int(min(4, u)))
            o = obiekt("liana_l", me, None, c, None, float(q.uniform(0.7, 1.3)))
            o.rotation_quaternion = Q(Z, q.uniform(0, 360)) @ Q(X, q.uniform(100, 160))


# ------------------------------------------------------------------ brama od środka i wygryziona dziura
DUZA = (-0.933, 1.867, 1.185)                       # środek x, szerokość, wysokość (nad nią zostaje żelazne okucie na z = 1,20)


def _zgryz(x):
    """Górna krawędź dziury: dwa kłapnięcia i ślady zębów."""
    y = 9.0
    for xc in (-0.467, -1.400):
        u = abs((x - xc) / 0.500)
        y = min(y, 1.185 - (0.055 * (1 - math.sqrt(max(0.0, 1 - u ** 3)))) if u < 1 else 9.0)
    return y - 0.018 * abs(math.sin(math.pi * (x + 0.02) / 0.117))


def wrota3(M, duza=False, tyl=True, dol_lan=3.6):
    """Wrota jak w odcinku 2; `duza` = po dwóch kłapnięciach Blocky'ego. `tyl` = widać je też od strony lasu."""
    st = P.DZ
    if duza:
        P.DZ = DUZA
    try:
        W = P.wrota(M, dziura=True, lancuchy=True, dol_lan=dol_lan)
    finally:
        P.DZ = st
    W["listwy"], W["wneka"] = [], []
    for o in list(bpy.data.objects):
        n = o.name.split(".")[0]
        if n == "wneka":
            W["wneka"].append(o)
        elif n == "listwa_t":
            W["listwy"].append(o)
        if duza and n == "deska" and o.parent == W["L"]:
            zs = [v.co.z for v in o.data.vertices]
            if o.location.z + min(zs) > 0.9:
                xl = o.location.x - P.PR
                gora = o.location.z + max(zs)
                o.hide_render = True
                o.location.z -= 50
                _deska_zgryz(M, W["L"], xl, gora)
    if duza:
        for o in [W["deska"]] + list(W["deska"].children_recursive):
            o.hide_render = True
            o.location.z -= 50
    if tyl:
        for o in W["listwy"] + W["wneka"]:
            o.hide_render = True
            o.location.z -= 50
        for s, nz in ((-1, "L"), (1, "P")):                                             # belki i zastrzały od strony lasu
            for z in (1.62, 3.55, 5.35):
                v, f = klocek(0.30, 0.13, P.PR - 0.12, 0.025, 2)
                obiekt("belka_t", siatka("belka_t", v, f, M["deska"]), W[nz], (-s * P.PR / 2, 0.175, z), (0, 90 + RNG.uniform(-0.6, 0.6), 0))
            L = math.hypot(P.PR - 0.5, 1.75)
            v, f = klocek(0.26, 0.11, L, 0.025, 2)
            obiekt("belka_t", siatka("belka_t", v, f, M["deska"]), W[nz], (-s * P.PR / 2, 0.165, 2.58), (0, 90 + s * math.degrees(math.atan2(1.55, P.PR - 0.5)), 0))
    return W


def _deska_zgryz(M, zaw, xs, gora, sz=P.PR / 6, g=0.20):
    """Deska z dolną krawędzią wygryzioną według _zgryz(); świeże drewno na ranie jest jaśniejsze."""
    n = 14
    x0, x1 = xs - sz / 2 + 0.011, xs + sz / 2 - 0.011
    xx = np.linspace(x0, x1, n + 1)
    zz = np.array([_zgryz(x) for x in xx])
    v, f, mi = [], [], []
    for x, z in zip(xx, zz):
        v += [(x, -g / 2, z), (x, -g / 2, gora), (x, g / 2, gora), (x, g / 2, z)]
    for i in range(n):
        a, b = i * 4, (i + 1) * 4
        f += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
        mi += [0, 0, 0, 1]
    f += [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]
    mi += [0, 0]
    v = np.array(v) - np.array([-P.PR, 0, 0])
    me = siatka("deska_zg", v, f, M["deska"], False)
    me.materials.append(F.m_tekstura("deska_swieza", "deski", 0.7, (1.0, 0.72, 0.46), 1.35, (0.6, 1.0), 0.9, 0.03, roznica=0.0, nasyc=0.8))
    me.polygons.foreach_set("material_index", mi)
    o = obiekt("deska_zg", me, zaw)
    q = np.random.default_rng(int(abs(xs) * 100))
    for i in range(5):                                                                    # drzazgi
        x = q.uniform(x0 + 0.03, x1 - 0.03)
        v, f = F.superel((1, 1, 1), 2.0, 4)
        t = (v[:, 2] + 1) / 2
        L = q.uniform(0.03, 0.09)
        w = np.stack([v[:, 0] * 0.012 * t, v[:, 1] * 0.012 * t, (t - 1) * L], 1)
        obiekt("drzazga", siatka("drzazga", w, f, me.materials[1]), zaw, (x + P.PR, q.uniform(-0.07, 0.07), _zgryz(x) + 0.01), (q.uniform(-14, 14), q.uniform(-14, 14), 0))
    return o


# ------------------------------------------------------------------ siedem świeczek
SWIECE = [(0.42 + 0.345 * i, 1.22 + 0.03 * math.sin(i * 2.1)) for i in range(7)]
SW_H = (0.25, 0.30, 0.23, 0.36, 0.31, 0.42, 0.52)       # im nowsza, tym mniej wypalona


def swieczki():
    """Siedem wypalonych świeczek w równym rzędzie pod wrotami; ostatnia najnowsza, przy niej okruchy tortu."""
    S = []
    wo = F.m_gladki("woskS", "D9CDB4", 0.4, sss=0.5, szum_sk=9)
    q = np.random.default_rng(5)
    for i, ((x, y), h) in enumerate(zip(SWIECE, SW_H)):
        k, g = Zp.swieca((x, y, 0.03), h, 0.070, True)
        for j in range(3):                                                                # zacieki wosku na ziemi
            a = q.uniform(0, 6.28)
            d = q.uniform(0.09, 0.15)
            obiekt("wosk_z", siatka("wosk_z", *superel((q.uniform(0.03, 0.07), q.uniform(0.03, 0.06), 0.012), 2.2, 6), wo), k, (d * math.cos(a), d * math.sin(a), 0.004))
        S.append(k)
    bi = F.m_gladki("biszkopt", "E2A85A", 0.85, puch=0.3, szum_sk=26, sss=0.15)
    kr = F.m_gladki("krem", "FFF1E6", 0.45, sss=0.35)
    for i in range(15):
        r = float(q.uniform(0.012, 0.036))
        obiekt("okruch", siatka("okruch", *superel((r, r * 0.8, r * 0.7), 2.6, 5), bi if i % 4 else kr), None, (SWIECE[6][0] + 0.10 + q.normal(0, 0.10), SWIECE[6][1] + 0.24 + q.normal(0, 0.08), 0.05), tuple(q.uniform(0, 180, 3)))
    return S


def latka_na_galezi(poz=(3.35, 2.0, 1.05), kier=200):
    """Strzęp kołdry zaczepiony o gałązkę: tata tędy przechodził."""
    k = pusty("latka", None, poz)
    k.rotation_quaternion = Q(Z, kier)
    ko = m_kora("pien", "0E0B0B", "4A3A34", 0.42, 0.42, 0.22)
    v, f, uw = konar([(0.9, 0.35, -1.2), (0.55, 0.15, -0.45), (0.1, 0.0, 0.05), (-0.35, -0.08, 0.22), (-0.75, -0.05, 0.55)], [0.09, 0.07, 0.05, 0.035, 0.012], 10, 6, ziarno=71)
    obiekt("latka_g", siatka_uw("latka_g", v, f, uw, ko), k)
    n = 12
    v = [((i / n - 0.5) * 0.50 + 0.03 * math.sin(j), -0.03 - 0.05 * math.sin(i * 1.1 + j * 0.7) - 0.02 * j / n, 0.10 - 0.52 * j / n + 0.05 * math.sin(i * 0.8) - 0.10 * abs(i / n - 0.45)) for i in range(n + 1) for j in range(n + 1)]
    fc = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]
    o = obiekt("latka_t", siatka("latka_t", v, fc, F.m_latki("latki_tata", 0.17)), k)
    o.modifiers.new("gr", "SOLIDIFY").thickness = 0.035
    return k


# ------------------------------------------------------------------ pranie, klamerka, kapcie, druty
def _szmata(r, ziarno, mat, fald=0.16, g=34, n=2.3):
    """Zmięta tkanina: miękka bryła z ostrymi grzbietami fałd."""
    q = np.random.default_rng(2200 + ziarno)
    v, f = superel((1, 1, 1), n, g)
    d = np.zeros(len(v))
    for i in range(5):
        k = q.normal(0, 1, 3) * (1.6 + 1.1 * i)
        d += (1 - 2 * np.abs(np.sin(v @ k + q.uniform(0, 6)))) / (1.3 + 0.75 * i)
    nr = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
    v = (v + nr * (fald * d)[:, None]) * np.asarray(r)
    v[:, 2] = np.maximum(v[:, 2], -r[2] * 0.62)
    return siatka("szmata", v, f, mat)


def m_kropki(nazwa, tlo, kropka, sk=5.0, prog=0.26):
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    ko = w("TexCoord")
    vo = w("TexVoronoi", in_Scale=sk, in_Randomness=0.12)
    l(ko, vo, "Object", "Vector")
    mr = w("MapRange", interpolation_type="SMOOTHSTEP", in_1=prog, in_2=prog + 0.05)
    l(vo, mr, 0)
    mx = w("Mix", data_type="RGBA")
    mx.inputs[6].default_value, mx.inputs[7].default_value = F.hex_(kropka, 1), F.hex_(tlo, 1)
    l(mr, mx)
    p = w("BsdfPrincipled", in_Roughness=0.85, in_Sheen_Weight=0.3)
    l(mx, p, 2, "Base Color"), l(p, out)
    F._mat[nazwa] = m
    return m


def pranie(poz=(0, 0, 0), kosz=True):
    """Sterta prania babci: prześcieradła, łatana poszewka, groszkowe pantalony, skarpety; obok kosz z wikliny.
    Zwraca części do podskoku przy lądowaniu: [(obiekt, spoczynek, siła)]."""
    k = pusty("pranie", None, poz)
    k.scale = (1.0, 1.0, 1.30)
    le = F.m_tekstura("przescieradlo", "len", 1.1, (0.93, 0.92, 0.88), 1.35, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.15)
    le2 = F.m_tekstura("przescieradlo2", "len", 1.1, (0.62, 0.72, 0.90), 1.2, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.2)
    fi = F.m_tekstura("halka", "len", 1.3, (0.62, 0.44, 0.72), 1.2, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.2)
    gr = m_kropki("groszki", "F2E8DA", "C8404E", 7.0)
    la = F.m_latki("latki_p", 0.30)
    C_ = []
    for i, (p, r, mat, ob) in enumerate((
            ((0.00, 0.10, 0.26), (1.30, 0.92, 0.46), le, 0), ((-0.62, -0.34, 0.24), (0.72, 0.56, 0.36), le2, 30), ((0.66, -0.28, 0.24), (0.74, 0.55, 0.36), la, -20),
            ((0.10, -0.52, 0.18), (0.86, 0.42, 0.28), le, 12), ((-0.25, 0.30, 0.66), (0.80, 0.62, 0.32), fi, 50), ((0.42, 0.22, 0.70), (0.66, 0.56, 0.30), gr, -35),
            ((-0.98, 0.18, 0.18), (0.50, 0.46, 0.26), gr, 70), ((1.05, 0.22, 0.17), (0.50, 0.42, 0.25), le, 15))):
        o = obiekt("szmata", _szmata(r, i, mat), k, p, (0, 0, ob))
        C_.append((o, Vector(p), 0.5 + p[2]))
    pas = (("C8404E", "F2E8DA"), ("3E6FB0", "F2E8DA"))
    for i, (p, ob, za) in enumerate((((-0.70, -0.72, 0.30), 40, 0), ((0.86, -0.66, 0.26), -60, 1), ((0.30, 0.05, 1.00), 15, 0))):   # skarpety w paski
        s = pusty("skarpeta", k, p)
        s.rotation_quaternion = Q(Z, ob)
        for j in range(9):
            u = j / 8
            a = rad(95) * gl(u, 0.45, 0.80)
            q = np.array([0.0, -0.40 * u if u < 0.55 else -0.22 - 0.20 * math.sin(a) - 0.05, 0.05 - 0.10 * u - 0.10 * (1 - math.cos(a))])
            v, f = superel((0.088, 0.040, 0.050), 2.4, 8)
            obiekt("skarpeta", siatka("skarpeta", v, f, F.m_gladki("sk" + pas[za][j % 2], pas[za][j % 2], 0.9, puch=0.4)), s, q, (-20 * u, 0, 0))
        C_.append((s, Vector(p), 1.2))
    if kosz:
        w_ = m_kora("wiklina", "3A2411", "A8763E", 3.0)
        kk = pusty("kosz", None, (poz[0] + 1.95, poz[1] + 0.35, 0.44))
        kk.rotation_quaternion = Q(Z, 28) @ Q(Y, 78)
        for j in range(9):
            h, r = j * 0.085 - 0.36, 0.40 + 0.018 * j
            v, f, uw = konar([(r * (1 + 0.05 * (-1) ** (i + j)) * math.cos(2 * math.pi * i / 18), r * (1 + 0.05 * (-1) ** (i + j)) * math.sin(2 * math.pi * i / 18), h) for i in range(19)], 0.030, 6, 2, ziarno=j)
            obiekt("kosz", siatka_uw("kosz", v, f, uw, w_), kk)
        for i in range(18):
            a = 2 * math.pi * i / 18
            v, f = F.rura([(0.40 * math.cos(a), 0.40 * math.sin(a), -0.38), (0.54 * math.cos(a), 0.54 * math.sin(a), 0.36)], 0.020, 5)
            obiekt("kosz_p", siatka_uw("kosz_p", v, f, v, w_), kk)
    return dict(root=k, czesci=C_)


def pranie_klatka(Pr, kl, t, t0, sila=1.0):
    """Uderzenie w stertę: fala uniesienia i opadania; dalsze części reagują później."""
    for i, (o, p, s) in enumerate(Pr["czesci"]):
        d = t - t0 - 0.02 * i
        e = math.exp(-d / 0.16) if d > 0 else 0.0
        z = sila * (-0.16 * s * e * math.cos(d * 20) + 0.20 * s * F.imp(t, t0 + 0.04 + 0.015 * i, 0.42)) if d > 0 else 0.0
        r = Vector((p.x, p.y, 0)).normalized() * (0.13 * sila * gl(d, 0, 0.18) * (1 if p.z < 0.6 else 1.6))
        o.location = p + r + Vector((0, 0, z))
        F.nagraj(o, kl, rot=False)


def klamerka():
    k = pusty("klamerka")
    dr = F.m_tekstura("trzonek", "stol", 1.4, (0.95, 0.72, 0.46), 1.4, (0.2, 0.6), 0.5, 0.01, roznica=0.0)
    for zn in (1, -1):
        v, f = klocek(0.030, 0.055, 0.30, 0.010, 2)
        obiekt("klam", siatka("klam", v, f, dr), k, (zn * 0.024, 0, 0), (0, zn * 5, 0))
    v, f = F.torus(0.040, 0.009, 16, 6)
    obiekt("klam_s", siatka("klam_s", v, f, F.m_gladki("drut_kok", "B9C0CC", 0.25, 1.0)), k, (0, 0, 0.04))
    return k


def sznur_z_praniem(x0=-3.4, x1=3.2, y=-3.9, z=3.05, wisi=((-2.2, 1.5, 0), (2.1, 1.3, 1))):
    """Sznur między słupkami, na nim dwa prześcieradła: stąd jest sterta."""
    dr = F.m_tekstura("trzonek", "stol", 1.4, (0.70, 0.42, 0.24), 0.8, (0.2, 0.6), 0.5, 0.01, roznica=0.0)
    for x in (x0, x1):
        obiekt("slupek", siatka("slupek", *F.rura([(x, y, -0.1), (x + 0.03, y, 1.6), (x, y, z + 0.15)], [0.075, 0.065, 0.06], 10), dr))
    lin = lambda u: Vector((x0 + (x1 - x0) * u, y, z - 0.30 * 4 * u * (1 - u)))
    obiekt("sznurek", siatka("sznurek", *F.rura([tuple(lin(i / 24)) for i in range(25)], 0.013, 6), F.m_gladki("nitki", "E8DCC4", 0.9)))
    for x, sz, i in wisi:
        mat = (F.m_tekstura("przescieradlo", "len", 1.1, (0.93, 0.92, 0.88), 1.35, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.15), F.m_latki("latki_p", 0.30))[i]
        n, m, dl = 30, 20, 1.75
        v = []
        for a in range(n + 1):
            u = (x - sz / 2 + sz * a / n - x0) / (x1 - x0)
            p = lin(u)
            for b in range(m + 1):
                q = b / m
                v.append((p.x, p.y + 0.10 * math.sin(a * 0.62 + i) * (0.25 + q) + 0.05 * math.sin(a * 1.3 + q * 3), p.z - dl * q - 0.03 * math.sin(a * 0.5) * q))
        fc = [(a * (m + 1) + b, a * (m + 1) + b + 1, (a + 1) * (m + 1) + b + 1, (a + 1) * (m + 1) + b) for a in range(n) for b in range(m)]
        o = obiekt("przescieradlo", siatka("przescieradlo", v, fc, mat))
        o.modifiers.new("gr", "SOLIDIFY").thickness = 0.02
        for a in (0.06, 0.5, 0.94):
            kk = klamerka()
            kk.location = lin((x - sz / 2 + sz * a - x0) / (x1 - x0)) + Vector((0, 0, -0.03))
    return lin


def kapcie(K, sk=1.0):
    """Puchate kapcie wystające spod sukni babci."""
    ro = np.array(F.hex_("D77A94"))
    for zn in (1, -1):
        k = pusty("kapec", K["B"]["root"], (zn * 0.30, -0.66, 0.0))
        k.rotation_quaternion = Q(Z, zn * 7)
        v, f = superel((0.20, 0.34, 0.17), 2.4, 14, lambda q: np.stack([q[:, 0] * (1 - 0.12 * q[:, 1] / 0.34), q[:, 1], np.maximum(q[:, 2], -0.10)], 1))
        F.futro("kapec_f", v, f, k, lambda p: np.tile(ro, (len(p), 1)) * (0.75 + 0.35 * np.clip(p[:, 2:3] / 0.17, 0, 1)), 0.075, 5200, (0, -0.4, 0.5), lambda p: p[:, 2] > -0.06, (0, 0, 0.12))
        v, f = superel((0.215, 0.355, 0.030), 3.5, 10)
        obiekt("kapec_p", siatka("kapec_p", v, f, F.m_gladki("podeszwa_k", "6B4A3A", 0.8)), k, (0, 0, 0.03))
        v, f = superel((0.085, 0.085, 0.085), 2, 10)
        F.futro("kapec_pom", v, f, k, lambda p: np.tile(np.array(F.hex_("F6E9EC")), (len(p), 1)), 0.075, 9000, (0, 0, 0.1), None, (0, -0.20, 0.30), kladz=0.1)


def drut(ziarno=0, wloczka=True):
    """Drut do robótek trzymany jak miecz: chwyt w (0,0,0), ostrze w +Z do 1.15, gałka na z = −0.22; z ostrza zwisa zaczęta robótka."""
    k = pusty("drutM")
    st = F.m_gladki("stal_d", "D7DEE8", 0.10, 1.0)
    v, f = F.rura([(0, 0, -0.22), (0, 0, 0.6), (0, 0, 1.02), (0, 0, 1.10), (0, 0, 1.17)], [0.024, 0.024, 0.024, 0.014, 0.002], 12)
    obiekt("drutM", siatka("drutM", v, f, st), k)
    obiekt("drutM_g", siatka("drutM_g", *superel((0.062,) * 3, 2, 12), F.m_gladki("galka", "7A1E18", 0.3, polysk=1)), k, (0, 0, -0.25))
    if wloczka:
        cz = F.m_tekstura("szalik", "welna", 1.5, (0.80, 0.045, 0.035), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
        s = np.linspace(0, 1, 60)
        v, f = F.rura(np.stack([0.042 * np.cos(s * 38), 0.042 * np.sin(s * 38), 0.34 + 0.20 * s], 1), 0.018, 6)      # oczka na drucie
        obiekt("drutM_o", siatka("drutM_o", v, f, cz), k)
    return k


def nitka_zwis(r=0.013, n=9):
    """Włóczka łącząca druty: łańcuszek odcinków; ustawia ją nitka_zwis_klatka()."""
    return [K2.nitka(r) for _ in range(n)]


def nitka_zwis_klatka(L, kl, p, q, zwis=0.35, fala=0.0):
    p, q = Vector(p), Vector(q)
    n = len(L)
    pk = [p.lerp(q, i / n) + Vector((0.03 * math.sin(i * 1.7 + fala), 0.03 * math.cos(i * 1.3 + fala), -zwis * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for o, a, b in zip(L, pk, pk[1:]):
        K2.nitka_klatka(o, kl, a, b)


# ------------------------------------------------------------------ szalik w locie
def wstega(n=13, skala=0.8):
    """Długi szalik jako osobne ogniwa ustawiane co klatkę wzdłuż krzywej (lot, Blocky na końcu)."""
    cz = F.m_tekstura("szalik", "welna", 1.5, (0.80, 0.045, 0.035), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
    me = siatka("wstega", *superel((0.135, 0.050, 0.145), 2.8, 8), cz)
    return [obiekt("wstega", me, None, (0, 0, 0), None, skala) for _ in range(n)]


def wstega_klatka(L, kl, krzywa, bok=(0, 0, 1)):
    """krzywa(u) → punkt w świecie, u = 0..1; `bok` = kierunek szerokości szalika."""
    n = len(L)
    pk = [Vector(krzywa(i / n)) for i in range(n + 1)]
    for o, a, b in zip(L, pk, pk[1:]):
        d = b - a
        dl = max(1e-4, d.length)
        d = d / dl
        s = Vector(bok) - d * Vector(bok).dot(d)
        s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
        o.location = (a + b) / 2
        o.rotation_quaternion = Matrix((s, d.cross(s) * -1, d)).transposed().to_quaternion() if s.cross(d.cross(s) * -1).dot(d) > 0 else Matrix((s, d.cross(s), d)).transposed().to_quaternion()
        o.scale = (0.8, 0.8, max(0.3, dl / 0.24))
        F.nagraj(o, kl, sk=True)


def szalik_schowaj(K):
    for o in K["B"]["szalik"]:
        for q in [o] + list(o.children_recursive):
            q.hide_render = True
