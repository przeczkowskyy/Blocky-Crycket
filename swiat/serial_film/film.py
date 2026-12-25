# -*- coding: utf-8 -*-
"""Cegiełki filmowe serialu (Blender 5.0, Cycles): siatki, materiały, futro, ruch. Uruchamiane wewnątrz Blendera.

Układ: Z w górę, 1 jednostka = 1 stud gry. Postać w spoczynku patrzy w −Y, jej lewa strona = +X.
Futro to prawdziwe włosy (Hair Curves) liczone w numpy i przypięte sztywno do bryły — włosy zakrywają stawy,
więc kończyny mogą być osobnymi bryłami, a w klatce zmieniają się tylko położenia obiektów (szybki render).
"""
import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

TEX = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", "film", "serial", "tekstury")
RNG = np.random.default_rng(7)
GRUBOSC = 0.72        # mnożnik grubości włosa
SZKIC = 1.0            # mnożnik gęstości futra (szkic < 1)


def hex_(h, a=None):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return tuple(c) + ((a,) if a is not None else ())


def rad(x):
    return math.radians(x)


# ------------------------------------------------------------------ krzywe czasu
def odc(x, a=0.0, b=1.0):
    return min(1.0, max(0.0, (x - a) / (b - a))) if b != a else float(x >= a)


def gl(x, a=0.0, b=1.0):                     # łagodnie z obu stron
    u = odc(x, a, b)
    return u * u * u * (u * (6 * u - 15) + 10)


def wyj(x, a=0.0, b=1.0):                    # szybki start, miękki koniec
    return 1 - (1 - odc(x, a, b)) ** 3


def wej(x, a=0.0, b=1.0):
    return odc(x, a, b) ** 3


def back(x, a=0.0, b=1.0, s=1.7):            # dojście z przestrzeleniem
    u = odc(x, a, b)
    return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2


def imp(x, a, dl):                           # 0→1→0
    u = (x - a) / dl
    return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0


def klucze(t, *k):                           # [(t, v), …] z miękkim przejściem; v liczba albo krotka
    if t <= k[0][0]:
        return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b:
            u = gl(t, a, b)
            if isinstance(va, (tuple, list)):
                return tuple(x + (y - x) * u for x, y in zip(va, vb))
            return va + (vb - va) * u
    return k[-1][1]


def szum(t, ziarno=0, cz=1.0):               # gładki szum −1..1 (suma sinusów o niewspółmiernych okresach)
    t = t * cz + ziarno * 17.31
    return (math.sin(t * 2.1) + 0.6 * math.sin(t * 3.73 + 1.3) + 0.35 * math.sin(t * 7.17 + 4.1)) / 1.95


# ------------------------------------------------------------------ obiekty
def pusty(nazwa, rodzic=None, poz=(0, 0, 0)):
    o = bpy.data.objects.new(nazwa, None)
    o.empty_display_size = 0.1
    o.rotation_mode = "QUATERNION"
    o.location = poz
    bpy.context.scene.collection.objects.link(o)
    if rodzic:
        o.parent = rodzic
    return o


def obiekt(nazwa, dane, rodzic=None, poz=(0, 0, 0), rot=None, skala=None):
    o = bpy.data.objects.new(nazwa, dane)
    o.rotation_mode = "QUATERNION"
    o.location = poz
    if rot is not None:
        o.rotation_quaternion = Euler([rad(x) for x in rot]).to_quaternion() if len(rot) == 3 else rot
    if skala is not None:
        o.scale = (skala,) * 3 if isinstance(skala, (int, float)) else skala
    bpy.context.scene.collection.objects.link(o)
    if rodzic:
        o.parent = rodzic
    return o


def siatka(nazwa, v, f, mat=None, gladko=True):
    me = bpy.data.meshes.new(nazwa)
    me.from_pydata([tuple(x) for x in np.asarray(v, float)], [], [tuple(int(i) for i in x) for x in f])
    me.polygons.foreach_set("use_smooth", [gladko] * len(me.polygons))
    if mat:
        me.materials.append(mat)
    me.update()
    return me


def superel(r, n=4.0, g=20, ksztalt=None):
    """Miękki sześcian: siatka sześcianu rzucona na superelipsoidę o półosiach r i wykładniku n."""
    s = np.linspace(-1, 1, g + 1)
    a, b = np.meshgrid(s, s, indexing="ij")
    j = np.ones_like(a)
    sciany = [(j, a, b), (-j, b, a), (b, j, a), (a, -j, b), (a, b, j), (b, a, -j)]
    v, f = [], []
    for x, y, z in sciany:
        baza = len(v) * (g + 1) ** 2
        v.append(np.stack([x, y, z], -1).reshape(-1, 3))
        i = np.arange((g + 1) ** 2).reshape(g + 1, g + 1) + baza
        f.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4))
    v, f = np.concatenate(v), np.concatenate(f)
    _, pierw, odw = np.unique(np.round(v * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    v, f = v[pierw], odw.reshape(-1)[f]
    v = v / (np.abs(v) ** n).sum(1, keepdims=True) ** (1 / n) * np.asarray(r)
    if ksztalt:
        v = ksztalt(v)
    return v, f


def klocek(w, h, d, faza=0.06, seg=3):
    """Prostopadłościan (x, y, z) o zaokrąglonych krawędziach — kamień, deska."""
    g = seg * 2 + 2
    m = np.array([w, h, d]) / 2
    faza = min(faza, m.min() * 0.95)
    v, f = superel((1, 1, 1), 2.0, g)
    s, _ = superel((1, 1, 1), 60, g)
    v = np.sign(s) * (m - faza) * (np.abs(s) > 0.5) + v * faza + s * (m - faza) * (np.abs(s) <= 0.5)
    return v, f


def obrotowa(prof, seg=40, faldy=None, kat=(0, 360)):
    """Bryła obrotowa z profilu [(r, z), …]; faldy(fi, r, z) -> mnożnik promienia."""
    pelna = abs(kat[1] - kat[0]) >= 359.9
    fi = np.radians(np.linspace(kat[0], kat[1], seg + (0 if pelna else 1), endpoint=not pelna))
    v, f = [], []
    for r, z in prof:
        k = np.array([faldy(x, r, z) for x in fi]) if faldy else 1.0
        v.append(np.stack([r * k * np.cos(fi), r * k * np.sin(fi), np.full_like(fi, z)], -1))
    n = len(fi)
    for i in range(len(prof) - 1):
        for j in range(n if pelna else n - 1):
            a, b = i * n + j, i * n + (j + 1) % n
            f.append((a, b, b + n, a + n))
    return np.concatenate(v), f


def rura(p, r, seg=10):
    """Rura wzdłuż łamanej p (punkty), promień r (liczba albo lista)."""
    p = np.asarray(p, float)
    r = np.full(len(p), r) if np.isscalar(r) else np.asarray(r)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.cross(t[0], (0, 0, 1))
    if np.linalg.norm(n) < 1e-3:
        n = np.cross(t[0], (1, 0, 0))
    v, f = [], []
    fi = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for i in range(len(p)):
        n = n - t[i] * n.dot(t[i])
        n /= np.linalg.norm(n) + 1e-9
        b = np.cross(t[i], n)
        v.append(p[i] + r[i] * (np.cos(fi)[:, None] * n + np.sin(fi)[:, None] * b))
        if i:
            for j in range(seg):
                a, c = (i - 1) * seg + j, (i - 1) * seg + (j + 1) % seg
                f.append((a, c, c + seg, a + seg))
    v.append(p[[0, -1]])
    m = len(p) * seg
    f += [(m, (j + 1) % seg, j) for j in range(seg)] + [(m + 1, m - seg + j, m - seg + (j + 1) % seg) for j in range(seg)]
    return np.concatenate(v), f


def torus(R, r, seg=36, s2=12, sk=(1, 1)):
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(s2):
            b = 2 * math.pi * j / s2
            q = R + r * math.cos(b)
            v.append((q * math.cos(a) * sk[0], r * math.sin(b), q * math.sin(a) * sk[1]))
            f.append((i * s2 + j, i * s2 + (j + 1) % s2, ((i + 1) % seg) * s2 + (j + 1) % s2, ((i + 1) % seg) * s2 + j))
    return np.array(v), f


# ------------------------------------------------------------------ materiały
_mat = {}


def _wezly(nazwa):
    m = bpy.data.materials.new(nazwa)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    def w(typ, **k):
        x = nt.nodes.new("ShaderNode" + typ)
        for a, b in k.items():
            if a.startswith("in_"):
                kl = a[3:]
                x.inputs[int(kl) if kl.isdigit() else kl.replace("_", " ")].default_value = b
            else:
                setattr(x, a, b)
        return x

    def l(a, b, wy=0, we=0):
        s = a.outputs[wy]
        nt.links.new(s, b.inputs[we.replace("_", " ") if isinstance(we, str) else we])
    return m, w, l, out


def _obraz(plik, kolor):
    for r in (".jpg", ".png"):
        p = os.path.join(TEX, plik + r)
        if os.path.exists(p):
            im = bpy.data.images.load(p, check_existing=True)
            im.colorspace_settings.name = "sRGB" if kolor else "Non-Color"
            return im
    raise FileNotFoundError(plik)


def m_tekstura(nazwa, tex, sk=0.5, barwa=(1, 1, 1), moc=1.0, szor=(0.0, 1.0), wyp=0.6, dl=0.05, mokro=0.0, metal=0.0,
               roznica=0.25, nasyc=1.0):
    """Materiał z tekstury rzutowanej z trzech stron w układzie obiektu; każdy obiekt ma inne przesunięcie i odcień."""
    if nazwa in _mat:
        return _mat[nazwa]
    m, w, l, out = _wezly(nazwa)
    ko = w("TexCoord")
    info = w("ObjectInfo")
    ma = w("Mapping", in_Scale=(sk, sk, sk))
    l(ko, ma, "Object")
    los = w("CombineXYZ")
    for i, k in enumerate((7.3, 13.1, 3.7)):
        x = w("Math", operation="MULTIPLY", in_1=k)
        l(info, x, "Random")
        l(x, los, 0, i)
    l(los, ma, 0, "Location")
    obr = {}
    for k, kol in (("kolor", True), ("szorstkosc", False), ("wys", False)):
        try:
            t = w("TexImage", projection="BOX", projection_blend=0.25)
            t.image = _obraz(tex + "_" + k, kol)
            l(ma, t)
            obr[k] = t
        except FileNotFoundError:
            pass
    p = w("BsdfPrincipled", in_Metallic=metal)
    hs = w("HueSaturation", in_Saturation=nasyc)
    l(obr["kolor"], hs, 0, "Color")
    mr = w("MapRange", in_3=moc * (1 - roznica), in_4=moc * (1 + roznica))
    l(info, mr, "Random")
    l(mr, hs, 0, "Value")
    mx = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = 1
    mx.inputs[7].default_value = tuple(barwa) + (1,)
    l(hs, mx, 0, 6)
    l(mx, p, 2, "Base Color")
    if "szorstkosc" in obr:
        r = w("MapRange", in_3=szor[0], in_4=szor[1])
        l(obr["szorstkosc"], r)
        if mokro:
            sz = w("TexNoise", in_Scale=0.7, in_Detail=3.0)
            geo = w("NewGeometry")
            l(geo, sz, "Position", "Vector")
            kr = w("MapRange", in_1=0.5 - mokro * 0.22, in_2=0.62 - mokro * 0.1, in_3=0.04, in_4=1.0)
            l(sz, kr, 0)
            mn = w("Math", operation="MULTIPLY")
            l(r, mn)
            l(kr, mn, 0, 1)
            ad = w("Math", operation="ADD", in_1=0.05)
            l(mn, ad)
            r = ad
        l(r, p, 0, "Roughness")
    if "wys" in obr and wyp:
        b = w("Bump", in_Strength=wyp, in_Distance=dl)
        l(obr["wys"], b, 0, "Height")
        l(b, p, 0, "Normal")
    if mokro:
        p.inputs["Coat Weight"].default_value = 0.6 * mokro
        p.inputs["Coat Roughness"].default_value = 0.08
    l(p, out)
    _mat[nazwa] = m
    return m


def m_gladki(nazwa, kolor, szor=0.5, metal=0.0, polysk=0.0, swieci=0.0, przezr=0.0, puch=0.0, szum_sk=0.0, sss=0.0):
    if nazwa in _mat:
        return _mat[nazwa]
    m, w, l, out = _wezly(nazwa)
    k = hex_(kolor) if isinstance(kolor, str) else kolor
    p = w("BsdfPrincipled", in_Base_Color=tuple(k) + (1,), in_Roughness=szor, in_Metallic=metal)
    if polysk:
        p.inputs["Coat Weight"].default_value = polysk
        p.inputs["Coat Roughness"].default_value = 0.03
    if swieci:
        p.inputs["Emission Color"].default_value = tuple(k) + (1,)
        p.inputs["Emission Strength"].default_value = swieci
    if przezr:
        p.inputs["Transmission Weight"].default_value = przezr
    if puch:
        p.inputs["Sheen Weight"].default_value = puch
        p.inputs["Sheen Roughness"].default_value = 0.4
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.12, 0.06)
        p.inputs["Subsurface Scale"].default_value = 0.3
    if szum_sk:
        n = w("TexNoise", in_Scale=szum_sk, in_Detail=6.0)
        ko = w("TexCoord")
        l(ko, n, "Object", "Vector")
        b = w("Bump", in_Strength=0.35, in_Distance=0.03)
        l(n, b, 0, "Height")
        l(b, p, 0, "Normal")
    l(p, out)
    _mat[nazwa] = m
    return m


def m_swiatlo(nazwa, kolor, moc):
    if nazwa in _mat:
        return _mat[nazwa]
    m, w, l, out = _wezly(nazwa)
    e = w("Emission", in_Color=hex_(kolor, 1), in_Strength=moc)
    l(e, out)
    _mat[nazwa] = m
    return m


def m_latki(nazwa="latki", bok=0.42, puch=0.4, moc=1.0):
    """Pikowana kołdra z kolorowych łatek (przeszywanica z kompletu Mleczarza i kołdra w pokoju)."""
    if nazwa in _mat:
        return _mat[nazwa]
    m, w, l, out = _wezly(nazwa)
    ko = w("TexCoord")
    sk = w("VectorMath", operation="SCALE")
    sk.inputs[3].default_value = 1 / bok
    pr = w("VectorMath", operation="ADD", in_1=(0.5, 0.5, 0.5))
    l(ko, sk, "Object")
    l(sk, pr)
    fl = w("VectorMath", operation="FLOOR")
    l(pr, fl)
    wn = w("TexWhiteNoise", noise_dimensions="3D")
    l(fl, wn)
    ra = w("ValToRGB")
    ra.color_ramp.interpolation = "CONSTANT"
    paleta = ("EBD9B4", "C9594F", "5F86C4", "E0B04A", "6E9A5B", "9672B0", "D98AA5")
    e = ra.color_ramp.elements
    while len(e) < len(paleta):
        e.new(0.5)
    for i, h in enumerate(paleta):
        e[i].position = i / len(paleta)
        e[i].color = tuple(x * moc for x in hex_(h)) + (1,)
    l(wn, ra, 0)
    fr = w("VectorMath", operation="FRACTION")
    l(pr, fr)
    od = w("VectorMath", operation="SUBTRACT", in_1=(0.5, 0.5, 0.5))
    l(fr, od)
    ab = w("VectorMath", operation="ABSOLUTE")
    l(od, ab)
    sx = w("SeparateXYZ")
    l(ab, sx)
    mx = w("Math", operation="MAXIMUM")
    l(sx, mx, 0, 0)
    l(sx, mx, 2, 1)
    wy = w("MapRange", interpolation_type="SMOOTHSTEP", in_1=0.5, in_2=0.3, in_3=0.0, in_4=1.0)
    l(mx, wy)
    we = w("TexImage", projection="BOX", projection_blend=0.3)
    we.image = _obraz("welna_wys", False)
    ma = w("Mapping", in_Scale=(1.2, 1.2, 1.2))
    l(ko, ma, "Object")
    l(ma, we)
    su = w("Math", operation="MULTIPLY_ADD", in_1=0.12)
    l(we, su, 0, 0)
    l(wy, su, 0, 2)
    b = w("Bump", in_Strength=0.8, in_Distance=0.06)
    l(su, b, 0, "Height")
    ci = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    ci.inputs[0].default_value = 1
    cr = w("MapRange", in_3=0.35, in_4=1.0)
    l(wy, cr)
    l(ra, ci, 0, 6)
    l(cr, ci, 0, 7)
    p = w("BsdfPrincipled", in_Roughness=0.9, in_Sheen_Weight=puch)
    l(ci, p, 2, "Base Color")
    l(b, p, 0, "Normal")
    l(p, out)
    _mat[nazwa] = m
    return m


def m_futro():
    if "futro" in _mat:
        return _mat["futro"]
    m, w, l, out = _wezly("futro")
    at = w("Attribute", attribute_name="kolor")
    hi = w("HairInfo")
    cr = w("MapRange", in_3=0.42, in_4=1.12)
    l(hi, cr, "Intercept")
    mx = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = 1
    l(at, mx, "Color", 6)
    l(cr, mx, 0, 7)
    p = w("BsdfPrincipled", in_Roughness=0.62, in_Specular_IOR_Level=0.35, in_Sheen_Weight=0.25)
    t = w("BsdfTranslucent")
    l(mx, p, 2, "Base Color")
    l(mx, t, 2, "Color")
    s = w("MixShader", in_0=0.3)
    l(p, s, 0, 1)
    l(t, s, 0, 2)
    l(s, out)
    _mat["futro"] = m
    return m


def m_skora():
    """Skóra pod futrem: ten sam kolor co włos (atrybut wierzchołków), ciemniejsza — żeby prześwity nie świeciły."""
    if "skora_kota" in _mat:
        return _mat["skora_kota"]
    m, w, l, out = _wezly("skora_kota")
    at = w("Attribute", attribute_name="kolor")
    mx = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = 1
    mx.inputs[7].default_value = (0.4, 0.38, 0.36, 1)
    l(at, mx, "Color", 6)
    p = w("BsdfPrincipled", in_Roughness=0.95)
    l(mx, p, 2, "Base Color")
    l(p, out)
    _mat["skora_kota"] = m
    return m


# ------------------------------------------------------------------ futro
def futro(nazwa, v, f, rodzic, kolor, dl=0.1, gest=3000, czes=(0, 0.35, -0.6), maska=None, poz=(0, 0, 0), gr=0.0065,
          kladz=0.55, rozrzut=0.22, pkt=5, dl_fn=None, rot=None):
    """Bryła + włosy. kolor(p) -> (N, 3) liniowo, maska(p) -> bool (False = bez włosa), czes = kierunek czesania."""
    v = np.asarray(v, float)
    me = siatka(nazwa, v, f, m_skora())
    at = me.attributes.new("kolor", "FLOAT_COLOR", "POINT")
    kv = np.concatenate([kolor(v), np.ones((len(v), 1))], 1)
    at.data.foreach_set("color", kv.astype(np.float32).ravel())
    o = obiekt(nazwa, me, rodzic, poz, rot)
    tri = []
    for q in f:
        tri += [(q[0], q[1], q[2])] + ([(q[0], q[2], q[3])] if len(q) == 4 else [])
    tri = np.asarray(tri)
    nr = np.zeros(len(v) * 3, np.float32)
    me.vertex_normals.foreach_get("vector", nr)
    nr = nr.reshape(-1, 3)
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
    pole = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    ile = int(pole.sum() * gest * SZKIC)
    kt = RNG.choice(len(tri), ile, p=pole / pole.sum())
    r1, r2 = np.sqrt(RNG.random(ile)), RNG.random(ile)
    w0, w1, w2 = (1 - r1)[:, None], (r1 * (1 - r2))[:, None], (r1 * r2)[:, None]
    p = a[kt] * w0 + b[kt] * w1 + c[kt] * w2
    n = nr[tri[kt, 0]] * w0 + nr[tri[kt, 1]] * w1 + nr[tri[kt, 2]] * w2
    if maska is not None:
        ok = maska(p)
        p, n = p[ok], n[ok]
    ile = len(p)
    if not ile:                                                                # rozrzedzona próba albo maska bez reszty: pusta lista krzywych wywraca Blendera
        return o
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    cz = czes(p) if callable(czes) else np.tile(np.asarray(czes, float), (ile, 1))
    cz = cz - n * (cz * n).sum(1, keepdims=True)
    # kępki: sąsiednie włosy dostają wspólne odchylenie
    k = 9.0
    kep = np.stack([np.sin(p @ np.array([k, 3.1, 5.7]) + i * 2.1) * np.sin(p @ np.array([4.3, k, -3.9]) + i) for i in range(3)], 1)
    kier = n * (1 - kladz) + cz * kladz + kep * 0.16 + RNG.normal(0, rozrzut, (ile, 3)) * 0.6
    kier /= np.linalg.norm(kier, axis=1, keepdims=True) + 1e-9
    L = dl * RNG.uniform(0.65, 1.2, ile) * (dl_fn(p) if dl_fn else 1.0)
    s = np.linspace(0, 1, pkt)
    pk = p[:, None, :] - n[:, None, :] * 0.012 + kier[:, None, :] * (L[:, None] * s[None, :])[..., None] \
        + cz[:, None, :] * (L[:, None] * 0.4 * s[None, :] ** 2)[..., None]
    cu = bpy.data.hair_curves.new(nazwa + "_wlos")
    cu.add_curves([pkt] * ile)
    cu.position_data.foreach_set("vector", pk.astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", np.tile(gr * GRUBOSC * np.array([1, 0.95, 0.8, 0.55, 0.12][:pkt]), ile).astype(np.float32))
    kc = kolor(p) * RNG.uniform(0.82, 1.16, (ile, 1))
    ka = cu.attributes.new("kolor", "FLOAT_COLOR", "CURVE")
    ka.data.foreach_set("color", np.concatenate([kc, np.ones((ile, 1))], 1).astype(np.float32).ravel())
    cu.materials.append(m_futro())
    obiekt(nazwa + "_wlos", cu, o)
    return o


# ------------------------------------------------------------------ zapis ruchu
_ostatni = {}


def nagraj(ob, kl, loc=True, rot=True, sk=False):
    if loc:
        ob.keyframe_insert("location", frame=kl)
    if rot and ob.rotation_mode == "QUATERNION":            # ten sam znak co klatkę wcześniej — inaczej rozmycie ruchu „przekręca” obiekt
        q = ob.rotation_quaternion
        q0 = _ostatni.get(ob.name)
        if q0 is not None and q0.dot(q) < 0:
            q = -q
            ob.rotation_quaternion = q
        _ostatni[ob.name] = q.copy()
        ob.keyframe_insert("rotation_quaternion", frame=kl)
    elif rot:
        ob.keyframe_insert("rotation_euler", frame=kl)
    if sk:
        ob.keyframe_insert("scale", frame=kl)


def ik2(S, T, l1, l2, biegun):
    """Dwie kości od S do T; zwraca punkt zgięcia (łokieć albo kolano) i osiągnięty koniec."""
    S, T, biegun = Vector(S), Vector(T), Vector(biegun)
    d = T - S
    D = max(abs(l1 - l2) + 1e-3, min(d.length, (l1 + l2) * 0.999))
    u = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    b = biegun - u * biegun.dot(u)
    b = b.normalized() if b.length > 1e-6 else Vector((0, 1, 0))
    return S + u * a + b * h, S + u * D


def _krzywe(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        cb = action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except (ImportError, AttributeError):
        return list(act.fcurves)


def _interp(ob, typ, kanal=None):
    for fc in _krzywe(ob):
        if kanal and fc.data_path != kanal:
            continue
        for k in fc.keyframe_points:
            k.interpolation = typ


def liniowo(ob, kanal=None):
    _interp(ob, "LINEAR", kanal)


def schodkowo(ob, kanal=None):
    _interp(ob, "CONSTANT", kanal)
