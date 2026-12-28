# -*- coding: utf-8 -*-
"""Koty serialu w wersji filmowej: Crycket, Babcia, Tata (strój Mleczarza), osobna łapa zza bramy.

Proporcje i kolory z naszego kota (swiat/postacie/koty_wg_rzutow.py, rasa Human), ale futro z włosów, ruchome powieki,
źrenice, brwi, szczęka i pięcioczłonowy ogon. Szkielet = puste obiekty; poza to słownik kątów w stopniach:
  glowa=(góra, obrót ku lewej stronie postaci, przechył), tulow=(pochylenie w przód, obrót, przechył),
  ramieL/P=(w przód, w bok, skręt), lokiecL/P=zgięcie, dlonL/P=(w przód, w bok, skręt), uchoL/P=(w tył, w bok),
  oczy=dict(zamk, x, z, zrenica, dol), brwi=(wys L, wys P, kąt), usta=0..1, ogon=[(góra, bok) × 5]
"""
import math

import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

import film as F
from film import gl, hex_, obiekt, pusty, rad, siatka, superel

lin = lambda h: np.array(hex_(h))

PALETY = {
    "crycket": dict(futro="EE7A1C", ciemny="A33E08", jasny="FFD9A6", brzuch="F7B269", ucho="E8877C", nos="E9707E",
                    oko="C9781E", oko2="6B2E08"),
    "tata": dict(futro="E56F18", ciemny="8F3406", jasny="FBD09A", brzuch="F0A55C", ucho="D97B70", nos="D9626F",
                 oko="C9781E", oko2="6B2E08"),
    "babcia": dict(futro="A7A3AD", ciemny="6C6876", jasny="ECE7E6", brzuch="CFCBD0", ucho="C98F92", nos="C97680",
                   oko="6FA0B8", oko2="25465C"),
    # kociak i jego tata z filmu o dwóch Ziemiach (odcinekk2.py): kremowe futro, ciemna maska, uszy, łapy i ogon, bez pręg
    "syjam": dict(futro="F6E4C4", ciemny="5E3F2E", jasny="4B3025", brzuch="F9EDD6", ucho="CF8F86", nos="E08F90", oko="4FB0F5", oko2="123F80", maska=True,
                  ubranie=dict(koszulka=(0.26, 0.56, 0.88), spodenki=(0.10, 0.15, 0.36), szalik=(2.0, 1.15, 0.12))),
    "syjam_tata": dict(futro="EFD9B4", ciemny="553828", jasny="432A20", brzuch="F4E4C8", ucho="C58780", nos="CF8182", oko="4AA6E8", oko2="123F80", maska=True, brew=0.12,
                       ubranie=dict(koszulka=(0.80, 0.24, 0.16), spodenki=(0.22, 0.24, 0.30), szalik=(2.0, 1.15, 0.12))),
    # para z filmu o laserze (odcinekk3.py): szaroniebieski superbohater z jasnym pyszczkiem i biała kotka z drugiej planety
    "bohater": dict(powieka="6E84B0", futro="7F96C2", ciemny="3E4A68", jasny="F1F4FA", brzuch="B4C2DC", ucho="EBA0A6", nos="F08A9C", oko="FFB62A", oko2="8A4306", maska=True, brew=0.10,
                    ubranie=dict(koszulka=(0.06, 0.40, 0.46), spodenki=(0.85, 0.07, 0.06), szalik=(0.95, 0.035, 0.04))),
    "ona": dict(futro="FBF5F1", ciemny="B99FAE", jasny="FFFFFF", brzuch="FFFFFF", ucho="F7A6B8", nos="F2839A", oko="62B8F6", oko2="1B4C9C", maska=True, brew=0.05,
                ubranie=dict(koszulka=(1.35, 0.40, 0.56))),
    # sąsiedzi z jej planety
    "czarny": dict(futro="34323E", ciemny="17161C", jasny="F6F2EC", brzuch="F6F2EC", ucho="D08890", nos="EE8E9C", oko="8FD14F", oko2="2F6A1C", maska=True, brew=0.05,
                   ubranie=dict(koszulka=(0.30, 0.52, 1.15), spodenki=(0.30, 0.26, 0.42), szalik=(0.9, 0.9, 0.9))),
    "bura": dict(futro="B98C5E", ciemny="6A4528", jasny="F6E7CC", brzuch="EBD5AE", ucho="DB9C8E", nos="DC828C", oko="7FBF5A", oko2="2C5A1E",
                 ubranie=dict(koszulka=(0.42, 0.98, 0.88))),
}


def _maska(p, fu, ja):
    """Ciemna maska syjama: miękka plama od czoła między oczami po brodę."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.clip(1.62 - np.sqrt((x / 0.62) ** 2 + ((z + 0.22) / 0.50) ** 2), 0, 1)
    m = (m * m * (3 - 2 * m) * np.clip((-y - 0.30) / 0.2, 0, 1))[:, None]
    return fu * (1 - m) + ja * m


def pasy(p, os_, okres, szer, faza=0.0, zaburz=0.05):
    """Pręgi: 0..1 (1 = ciemna) wzdłuż osi `os_`, z nierówną krawędzią jak u prawdziwego kota."""
    z = p[:, os_] + zaburz * np.sin(p[:, (os_ + 1) % 3] * 9 + 1) + zaburz * 0.7 * np.sin(p[:, (os_ + 2) % 3] * 13)
    u = np.abs(((z + faza) / okres) % 1 - 0.5) * 2
    return np.clip((szer - u) / 0.12 + 0.5, 0, 1)[:, None]


# ------------------------------------------------------------------ głowa
GW, GD, GH = 0.88, 0.76, 0.76               # półwymiary głowy
OKO = dict(x=0.40, z=0.10, a=0.235, b=0.27, gl=0.17)


def _mat_oko(nazwa, k, blask=0.06):
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    ko = w("TexCoord")
    sx = w("SeparateXYZ")
    l(ko, sx, "Object")

    def atr(n):
        a = w("Attribute", attribute_type="OBJECT", attribute_name=n)
        return a
    dx, dz = w("Math", operation="SUBTRACT"), w("Math", operation="SUBTRACT")
    l(sx, dx, 0, 0), l(atr("ox"), dx, "Fac", 1)
    l(sx, dz, 2, 0), l(atr("oz"), dz, "Fac", 1)
    v = w("CombineXYZ")
    l(dx, v, 0, 0), l(dz, v, 0, 1)
    d = w("VectorMath", operation="LENGTH")
    l(v, d)
    zr = atr("zrenica")
    pr = w("Math", operation="SUBTRACT")
    l(d, pr, 1, 0), l(zr, pr, "Fac", 1)
    kr = w("MapRange", interpolation_type="SMOOTHSTEP", in_1=-0.006, in_2=0.008)
    l(pr, kr)
    # tęczówka: promieniste włókna, ciemniejsza ku brzegowi, jaśniejsza u dołu (odbite światło w oku)
    ka = w("Math", operation="ARCTAN2")
    l(dx, ka, 0, 0), l(dz, ka, 0, 1)
    wv = w("CombineXYZ")
    kk = w("Math", operation="MULTIPLY", in_1=5.0)
    l(ka, kk), l(kk, wv, 0, 0)
    dd = w("Math", operation="MULTIPLY", in_1=3.0)
    l(d, dd, 1, 0), l(dd, wv, 0, 1)
    n = w("TexNoise", in_Scale=2.2, in_Detail=4.0)
    l(wv, n, 0, "Vector")
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.3, tuple(lin(k["oko2"])) + (1,)
    e[1].position, e[1].color = 0.72, tuple(lin(k["oko"]) * 1.25) + (1,)
    l(n, ra)
    br = w("MapRange", interpolation_type="SMOOTHSTEP", in_1=0.16, in_2=0.25, in_3=1.0, in_4=0.12)
    l(d, br, 1, 0)
    mx = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = 1
    l(ra, mx, 0, 6), l(br, mx, 0, 7)
    m2 = w("Mix", data_type="RGBA", blend_type="MIX")
    m2.inputs[6].default_value = (0.002, 0.002, 0.003, 1)
    l(kr, m2, 0, 0), l(mx, m2, 2, 7)
    p = w("BsdfPrincipled", in_Roughness=0.35, in_Coat_Weight=1.0, in_Coat_Roughness=0.0)
    l(m2, p, 2, "Base Color")
    l(m2, p, 2, "Emission Color")
    p.inputs["Emission Strength"].default_value = blask
    l(p, out)
    F._mat[nazwa] = m
    return m


def _mat_powieki(kol):
    """Powieka porośnięta krótkim włosem: pionowe smużki jasne i ciemne, miękki połysk."""
    n = "powieka_" + kol
    if n in F._mat:
        return F._mat[n]
    m, w, l, out = F._wezly(n)
    ko, ma = w("TexCoord"), w("Mapping", in_Scale=(75, 20, 11))
    sz = w("TexNoise", in_Scale=1.0, in_Detail=3.0)
    l(ko, ma, "Object"), l(ma, sz)
    ra = w("ValToRGB")
    c = lin(kol)
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.32, tuple(c * 0.45) + (1,)
    e[1].position, e[1].color = 0.70, tuple(np.minimum(c * 1.35, 1)) + (1,)
    l(sz, ra)
    p = w("BsdfPrincipled", in_Roughness=0.8)
    p.inputs["Sheen Weight"].default_value = 0.5
    l(ra, p, 0, "Base Color")
    b = w("Bump", in_Strength=0.6, in_Distance=0.012)
    l(sz, b, 0, "Height"), l(b, p, 0, "Normal"), l(p, out)
    F._mat[n] = m
    return m


def _powieka(nazwa, rodzic, poz, kol, dol=False):
    """Powieka = płat elipsoidy tuż nad gałką; klucze kształtu 0, 1/4 … 1 (domknięta)."""
    a, b, g = OKO["a"] * 1.09, OKO["b"] * 1.09, OKO["gl"] * 1.16
    nu, nv = 18, 10

    def plat(c):
        # górna: od czubka do poziomu zk; krawędź lekko łukowata
        v = []
        zk = 1 - 1.72 * c if not dol else -1 + 0.95 * c
        for i in range(nu + 1):
            x = -1 + 2 * i / nu
            for j in range(nv + 1):
                s = j / nv
                kr = zk + (0.10 * (1 - x * x) if not dol else -0.10 * (1 - x * x))
                kon = 1.0 if not dol else -1.0
                h = math.sqrt(max(0, 1 - x * x * 0.985))
                z = kon * h + (max(-h, min(h, kr * 1.0)) - kon * h) * s
                y = math.sqrt(max(0.0, 1 - x * x * 0.985 - z * z * 0.985))
                v.append((x * a, -y * g, z * b))
        return v
    fc = []
    for i in range(nu):
        for j in range(nv):
            q = i * (nv + 1) + j
            fc.append((q, q + nv + 1, q + nv + 2, q + 1))
    me = siatka(nazwa, plat(0.02), fc, _mat_powieki(kol))
    me.materials.append(F.m_gladki("kredka", "1A0D08", 0.5))
    me.polygons.foreach_set("material_index", [1 if i % nv >= nv - 1 else 0 for i in range(len(fc))])
    o = obiekt(nazwa, me, rodzic, poz)
    o.shape_key_add(name="b")
    for i in range(1, 5):
        k = o.shape_key_add(name="k%d" % i)
        co = np.array(plat(i / 4), np.float32)
        k.data.foreach_set("co", co.ravel())
    so = o.modifiers.new("gr", "SOLIDIFY")
    so.thickness = 0.03
    so.offset = 0
    return o


def ustaw_powieke(o, c):
    c = min(1.0, max(0.0, c)) * 4
    for i in range(1, 5):
        o.data.shape_keys.key_blocks["k%d" % i].value = max(0.0, 1 - abs(c - i))


def _ksztalt_glowy(v):
    v = v.copy()
    z = v[:, 2] / GH
    v[:, 0] *= 1 + 0.055 * np.clip(-z, 0, 1) - 0.045 * np.clip(z, 0, 1)      # pełniejsze policzki, węższe czoło
    v[:, 1] *= 1 - 0.05 * np.clip(z, 0, 1)
    return v


def zbuduj(imie, paleta, skala=1.0, stroj="crycket", zageszcz=1.0):
    k = PALETY[paleta]
    fu, ci, ja, br = lin(k["futro"]), lin(k["ciemny"]), lin(k["jasny"]), lin(k["brzuch"])
    G = 5200 * zageszcz
    K = {"imie": imie, "skala": skala, "k": k, "czesci": {}}
    root = pusty(imie, None)
    root.scale = (skala,) * 3
    B = {"root": root}
    B["biodra"] = pusty(imie + "_biodra", root, (0, 0, 0.86))
    B["tulow"] = pusty(imie + "_tulow", B["biodra"], (0, 0, 0.12))
    B["glowa"] = pusty(imie + "_glowa", B["tulow"], (0, 0, 0.93))
    H = B["glowa"]
    sr = 0.72                                                                  # środek głowy nad szyją

    # --- głowa
    v, f = superel((GW, GD, GH), 4.6, 26, _ksztalt_glowy)

    mas = bool(k.get("maska"))

    def kol_glowy(p):
        if mas:
            return _maska(p, fu, ja)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        c = np.tile(fu, (len(p), 1))
        # pręgi: czoło i czubek (trzy smugi od brwi do karku), boki poziome
        gora = np.clip((z - 0.36) / 0.08, 0, 1)
        sm = np.zeros(len(p))
        for x0, sz in ((0.0, 0.085), (-0.25, 0.07), (0.25, 0.07), (-0.5, 0.05), (0.5, 0.05)):
            sm = np.maximum(sm, np.clip((sz * (0.6 + 0.4 * gora) - np.abs(x - x0 * (1 + 0.12 * y) + 0.02 * np.sin(z * 14 + y * 8))) / 0.03, 0, 1))
        sm = sm * np.where(np.abs(x0) > 0, gora, gora)
        bok = np.clip((np.abs(x) - 0.72) / 0.06, 0, 1) * np.clip((y + 0.42) / 0.12, 0, 1)
        sb = pasy(p, 2, 0.34, 0.44, 0.1)[:, 0] * bok
        tyl = np.clip((y - 0.55) / 0.08, 0, 1) * pasy(p, 2, 0.36, 0.42, 0.0)[:, 0] * (np.abs(x) < 0.55)
        s = np.clip(np.maximum(np.maximum(sm, sb), tyl), 0, 1)[:, None]
        c = c * (1 - s) + ci * s
        # jasny pyszczek i broda, jaśniejsze „okulary”
        m = np.clip(1.25 - np.sqrt((x / 0.56) ** 2 + ((z + 0.52) / 0.34) ** 2), 0, 1) * (y < -0.3)
        m = np.clip(m * 3.5, 0, 1)[:, None]
        c = c * (1 - m) + ja * m
        o = np.zeros(len(p))
        for zn in (1, -1):
            o = np.maximum(o, np.clip(1.5 - np.sqrt(((x - zn * OKO["x"]) / 0.29) ** 2 + ((z - OKO["z"]) / 0.33) ** 2), 0, 1))
        o = (np.clip(o * 2.2, 0, 1) * (y < -0.4) * 0.45)[:, None]
        return c * (1 - o) + (fu * 0.45 + ja * 0.55) * o

    def bez_oczu(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        ok = np.ones(len(p), bool)
        for zn in (1, -1):
            ok &= ~((y < -0.4) & (((x - zn * OKO["x"]) / (OKO["a"] * 1.03)) ** 2 + ((z - OKO["z"]) / (OKO["b"] * 1.03)) ** 2 < 1))
        return ok

    def czes_glowy(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        przod = np.clip((-y - 0.35) / 0.2, 0, 1)[:, None]
        a = np.stack([np.zeros_like(x), np.full_like(x, 0.8), -0.5 * np.ones_like(x)], 1)
        b = np.stack([x * 1.6, np.zeros_like(x), np.interp(z, (-0.04, 0.24), (-0.7, 0.9))], 1)   # od nosa na boki i w górę; łagodnie, bo ostra granica robi łysy przedziałek między oczami
        return a * (1 - przod) + b * przod

    g = F.futro(imie + "_glowa_f", v, f, H, kol_glowy, 0.105, G, czes_glowy, bez_oczu, (0, 0, sr),
                dl_fn=lambda p: np.where((p[:, 1] < -0.5) & (np.abs(p[:, 0]) < 0.72), 0.6, 1.0) + 0.7 * np.clip((np.abs(p[:, 0]) - 0.78) / 0.1, 0, 1) * (p[:, 2] < -0.1))
    K["czesci"]["glowa"] = g

    # --- oczy z powiekami
    if mas:
        for kl_ in (_miesz(k["futro"], k["jasny"], 0.80), _miesz(k["futro"], k["jasny"], 0.84)):
            wz = _mat_powieki(kl_).node_tree.nodes
            wz["Mapping"].inputs["Scale"].default_value = (60, 60, 34)
            wz["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.10
            e = wz["Color Ramp"].color_ramp.elements
            for q, m_ in ((0, 0.72), (1, 1.18)):
                e[q].color = tuple(np.minimum(lin(kl_) * m_, 1)) + (1,)
    matk = _mat_oko("oko_" + paleta, k)
    B["oczy"] = []
    for zn, s in ((1, "L"), (-1, "P")):
        ve, fe = superel((OKO["a"], OKO["gl"], OKO["b"]), 2.0, 14)
        poz = (zn * OKO["x"], -GD + 0.075, sr + OKO["z"])
        o = obiekt(imie + "_oko" + s, siatka(imie + "_oko" + s, ve, fe, matk), H, poz)
        o["ox"], o["oz"], o["zrenica"] = 0.0, 0.0, 0.13
        pg = _powieka(imie + "_powG" + s, H, poz, k.get("powieka") or (_miesz(k["futro"], k["jasny"], 0.80) if mas else _miesz(k["futro"], k["ciemny"], 0.35)))
        pd = _powieka(imie + "_powD" + s, H, poz, k.get("powieka") or _miesz(k["futro"], k["jasny"], 0.84 if mas else 0.3), True)
        # ciemna obwódka (kocia „kredka”) z rurki po obwodzie oka
        fi = np.linspace(0, 2 * math.pi, 40)
        ob = np.stack([np.cos(fi) * OKO["a"] * 1.02, -np.ones_like(fi) * 0.03, np.sin(fi) * OKO["b"] * 1.02], 1)
        vv, ff = F.rura(ob, 0.021, 8)
        obiekt(imie + "_kredka" + s, siatka("kredka", vv, ff, F.m_gladki("kredka", "1A0D08", 0.5)), H, poz)
        B["oczy"].append((o, pg, pd))
    # --- pysk: dwa puchate policzki, broda (szczęka), nos, wnętrze ust
    kj = lambda p: np.tile(ja, (len(p), 1))
    for zn in (1, -1):
        vm, fm = superel((0.2, 0.13, 0.145), 2.4, 10)
        F.futro(imie + "_policzek", vm, fm, H, kj, 0.055, G * 1.4, lambda p, zn=zn: np.tile((zn * 0.8, 0.3, -0.5), (len(p), 1)),
                None, (zn * 0.165, -GD - 0.02, sr - 0.36))
    vm, fm = superel((0.2, 0.12, 0.10), 2.4, 10)
    B["szczeka"] = pusty(imie + "_szczeka", H, (0, -GD + 0.22, sr - 0.42))
    F.futro(imie + "_broda", vm, fm, B["szczeka"], kj, 0.055, G * 1.3, (0, 0.3, -1), None, (0, -0.215, -0.085))
    vm, fm = superel((0.15, 0.08, 0.10), 2.2, 10)
    obiekt(imie + "_paszcza", siatka("paszcza", vm, fm, F.m_gladki("paszcza", "2A0508", 0.5)), H, (0, -GD - 0.015, sr - 0.45))
    vm, fm = superel((0.1, 0.06, 0.065), 2.6, 10, lambda v: np.stack([v[:, 0] * (1 + 0.45 * v[:, 2] / 0.065), v[:, 1], v[:, 2]], 1))
    obiekt(imie + "_nos", siatka("nos", vm, fm, F.m_gladki("nos_" + paleta, k["nos"], 0.35, polysk=0.6, sss=0.2)), H,
           (0, -GD - 0.12, sr - 0.215))
    # --- wąsy
    ww = F.m_gladki("wasy", "F3EDE2", 0.4)
    for zn in (1, -1):
        for i, (dz, kat) in enumerate(((0.05, 12), (0.0, 0), (-0.05, -13))):
            s = np.linspace(0, 1, 8)
            L = 0.72
            pt = np.stack([zn * (0.24 + s * L * math.cos(rad(kat))), -0.06 + 0.22 * s ** 2, dz + s * L * math.sin(rad(kat)) - 0.10 * s ** 2], 1)
            vv, ff = F.rura(pt, 0.007 * (1 - 0.85 * s), 6)
            obiekt(imie + "_was", siatka("was", vv, ff, ww), H, (0, -GD - 0.06, sr - 0.36))
    # --- brwi: ruchome kępki ciemniejszego futra
    B["brwi"] = []
    kc = lambda p: np.tile(ci if paleta != "babcia" else lin("F4F1F0"), (len(p), 1))
    for zn in (1, -1):
        vm, fm = superel((0.17, 0.035, 0.045), 2.6, 8)
        b = pusty(imie + "_brew", H, (zn * 0.40, -GD - 0.03, sr + 0.42))
        F.futro(imie + "_brew_f", vm, fm, b, kc, k.get("brew", 0.06) if paleta != "babcia" else 0.13, G * 2.2,
                lambda p, zn=zn: np.tile((zn * 1.0, -0.1, 0.25), (len(p), 1)),
                dl_fn=lambda p, zn=zn: np.interp(zn * p[:, 0], (-0.17, -0.05), (0.30, 1.0)))      # krótszy włos u nasady, inaczej robi się tam gwiazda
        B["brwi"].append(b)
    # --- uszy
    for zn, s in ((1, "L"), (-1, "P")):
        u = pusty(imie + "_ucho" + s, H, (zn * 0.56, 0.02, sr + GH - 0.12))
        n = 12
        vv, ff = [], []

        def ucho(sk, gl_, zz=0.0):
            v2, f2 = superel((1, 1, 1), 2.6, 14)
            t = (v2[:, 2] + 1) / 2                                           # 0 podstawa, 1 czubek
            sz = (0.40 * (1 - t ** 1.25) + 0.045) * sk
            gr_ = (0.17 * (1 - t) + 0.035) * gl_
            q = np.stack([v2[:, 0] * sz / np.maximum(0.25, 1), v2[:, 1] * gr_, t * 0.80 * sk + zz], 1)
            q[:, 1] += 0.10 * t ** 2
            q[:, 0] += zn * 0.14 * t
            return q, f2
        q, f2 = ucho(1.0, 1.0)

        def kol_ucha(p):
            wn = ((p[:, 1] < -0.02) & (np.abs(p[:, 0] - zn * 0.09) < 0.26 * (1 - p[:, 2] / 0.85) + 0.02) & (p[:, 2] > 0.06))[:, None]
            cz = np.clip((p[:, 2] - 0.62) / 0.12, 0, 1)[:, None]
            c = np.where(wn, lin(k["ucho"]) * 0.9, ja if mas else fu)
            return c * (1 - cz) + ci * cz
        F.futro(imie + "_ucho_f" + s, q, f2, u, kol_ucha, 0.075, G, (zn * 0.2, 0.2, 1.0),
                dl_fn=lambda p: np.where((p[:, 1] < -0.02) & (np.abs(p[:, 0] - zn * 0.09) < 0.2), 0.7, 1.0))
        B["ucho" + s] = u

    # --- tułów i biodra
    vt, ft = superel((0.62, 0.44, 0.50), 3.2, 18, lambda v: np.stack([v[:, 0] * (1 - 0.10 * v[:, 2]), v[:, 1] * (1 - 0.05 * v[:, 2]), v[:, 2]], 1))
    vb, fb = superel((0.60, 0.45, 0.34), 3.0, 14)
    kt = lambda p: np.where((p[:, 1] < -0.1)[:, None], br, fu)
    # szyja
    vs, fs = superel((0.42, 0.36, 0.20), 2.4, 10)
    F.futro(imie + "_szyja", vs, fs, B["tulow"], kt, 0.10, G, (0, 0, -1), None, (0, 0, 0.90))
    # --- kończyny
    dlR, dlP, dlD = 0.48, 0.46, 0.21
    if stroj == "tata":
        pass
    kon = (lambda p: np.tile(fu, (len(p), 1))) if mas else (lambda p: _paski_konczyny(p, fu, ci))
    kon2 = (lambda p: fu + (ja - fu) * np.clip((0.16 - p[:, 2]) / 0.26, 0, 1)[:, None]) if mas else kon      # przedramiona i łydki syjama ciemnieją ku łapom
    for zn, s in ((1, "L"), (-1, "P")):
        r = pusty(imie + "_ramie" + s, B["tulow"], (zn * 0.62, 0, 0.72))
        pr = pusty(imie + "_przed" + s, r, (0, 0, -dlR))
        d = pusty(imie + "_dlon" + s, pr, (0, 0, -dlP))
        B["ramie" + s], B["przed" + s], B["dlon" + s] = r, pr, d
        vr, fr = superel((0.195, 0.195, dlR / 2 + 0.13), 3.0, 12)
        F.futro(imie + "_ram_f", vr, fr, r, kon, 0.075, G, (0, 0.1, -1), (lambda p: p[:, 2] < -0.05) if mas else None, (0, 0, -dlR / 2))    # pod rękawem bez włosa
        vr, fr = superel((0.185, 0.185, dlP / 2 + 0.13), 3.0, 12)
        # pod rękawem babci nie ma włosa, a ręka jest szczuplejsza: przy zgiętym łokciu nic nie przebija przez materiał
        if stroj == "babcia":
            vr = np.where(vr[:, 2:3] > -0.12, vr * np.array([0.62, 0.62, 0.55]), vr)
        F.futro(imie + "_prz_f", vr, fr, pr, kon2, 0.075, G, (0, 0.1, -1), (lambda p: p[:, 2] < -0.09) if stroj == "babcia" else None, (0, 0, -dlP / 2))
        lapa(imie, d, zn, dict(k, futro=k["jasny"]) if mas else k, G, tylko=(stroj == "tata"))
    for zn, s in ((1, "L"), (-1, "P")):
        u = pusty(imie + "_udo" + s, B["biodra"], (zn * 0.31, 0, -0.08))
        ly = pusty(imie + "_lydka" + s, u, (0, 0, -0.36))
        st = pusty(imie + "_stopa" + s, ly, (0, 0, -0.30))
        B["udo" + s], B["lydka" + s], B["stopa" + s] = u, ly, st
        vr, fr = superel((0.225, 0.235, 0.30), 3.0, 12)
        F.futro(imie + "_udo_f", vr, fr, u, kon, 0.075, G, (0, 0.1, -1), (lambda p: p[:, 2] < -0.13) if mas else None, (0, 0, -0.18))
        if stroj != "tata":
            vr, fr = superel((0.20, 0.20, 0.25), 3.0, 12)
            F.futro(imie + "_lyd_f", vr, fr, ly, kon2, 0.075, G, (0, 0.1, -1), None, (0, 0, -0.15))
            vr, fr = superel((0.225, 0.33, 0.13), 2.8, 12)
            F.futro(imie + "_sto_f", vr, fr, st, lambda p: np.where((p[:, 1] < -0.12)[:, None], ja, ja if mas else fu), 0.06, G, (0, 0.6, -0.4), None, (0, -0.11, 0.01))
    # --- ogon: pięć członów, końcówka jasna albo ciemna
    rodz, B["ogon"] = B["biodra"], []
    for i in range(5):
        o = pusty(imie + "_ogon%d" % i, rodz, (0, 0.40, 0.0) if i == 0 else (0, 0.34, 0))
        r1 = 0.135 + 0.012 * i
        vo, fo = superel((r1, 0.24, r1), 2.6, 10)
        ko = (lambda p, i=i: np.where(((p[:, 1] > -0.02) & (p[:, 1] < 0.12))[:, None], ci, fu if i < 4 else ja))
        if mas:
            ko = lambda p, i=i: np.tile(fu + (ja - fu) * min(1.0, 0.45 + 0.3 * i), (len(p), 1))
        F.futro(imie + "_ogon_f%d" % i, vo, fo, o, ko, 0.10 + 0.015 * i, G, (0, 1, 0), None, (0, 0.17, 0))
        B["ogon"].append(o)
        rodz = o
    K["B"] = B
    K["dl"] = (dlR, dlP, dlD)
    K["tulow_siatki"] = ((vt, ft), (vb, fb))
    {"crycket": _stroj_crycket, "babcia": _stroj_babcia, "tata": _stroj_tata, "sukienka": _stroj_sukienka}[stroj](K, G)
    return K


def _miesz(a, b, u):
    x = [int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u for i in (0, 2, 4)]
    return "%02X%02X%02X" % tuple(int(round(q)) for q in x)


def _paski_konczyny(p, fu, ci):
    s = pasy(p, 2, 0.27, 0.47, 0.07, 0.03)
    s = s * np.clip((np.abs(np.arctan2(p[:, 0], -p[:, 1])) - 0.5) / 0.3 + 0.35, 0, 1)[:, None]    # spód jaśniejszy
    return fu * (1 - s) + ci * 0.42 * s                                        # kończyny: pręgi mocniejsze, bo to znak rozpoznawczy rodziny


def lapa(imie, d, zn, k, G, tylko=False, sk=1.0):
    """Dłoń z trzema palcami i kciukiem; zwraca palce (puste obiekty do zginania)."""
    fu, ci, ja = lin(k["futro"]), lin(k["ciemny"]), lin(k["jasny"])
    kj = lambda p: np.tile(ja, (len(p), 1))
    vr, fr = superel((0.215 * sk, 0.20 * sk, 0.20 * sk), 2.8, 12)
    F.futro(imie + "_dlon_f", vr, fr, d, lambda p: np.where((p[:, 2] > 0.02 * sk)[:, None], fu, ja), 0.055 * sk, G * 1.2, (0, 0.1, -1), None, (0, 0, -0.10 * sk))
    pal = []
    for i, x in enumerate((-0.13, 0.0, 0.13)):
        o = pusty(imie + "_palec%d" % i, d, (x * sk, -0.03 * sk, -0.23 * sk))
        vp, fp = superel((0.078 * sk, 0.095 * sk, 0.105 * sk), 2.4, 8)
        F.futro(imie + "_palec_f", vp, fp, o, kj, 0.035 * sk, G * 1.6, (0, 0.1, -1), None, (0, 0, -0.045 * sk))
        pal.append(o)
    o = pusty(imie + "_kciuk", d, (-zn * 0.19 * sk, -0.05 * sk, -0.10 * sk))
    vp, fp = superel((0.07 * sk, 0.085 * sk, 0.10 * sk), 2.4, 8)
    F.futro(imie + "_kciuk_f", vp, fp, o, kj, 0.035 * sk, G * 1.6, (0, 0.1, -1), None, (0, 0, -0.03 * sk))
    pal.append(o)
    return pal


# ------------------------------------------------------------------ stroje
def _powieksz(v, d):
    n = v / np.linalg.norm(v, axis=1, keepdims=True)
    return v + n * d


def _stroj_crycket(K, G):
    B, im = K["B"], K["imie"]
    (vt, ft), (vb, fb) = K["tulow_siatki"]
    ub = K["k"].get("ubranie", {})                                             # inne kolory ubrania = osobne materiały
    n = "_" + im if ub else ""
    wel = F.m_tekstura("koszulka" + n, "len", 1.6, ub.get("koszulka", (0.95, 0.86, 0.68)), 1.25, (0.6, 1), 0.7, 0.02, roznica=0.0, nasyc=0.25)
    dzi = F.m_tekstura("spodenki" + n, "len", 2.2, ub.get("spodenki", (0.16, 0.30, 0.66)), 1.3, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.2)
    obiekt(im + "_koszulka", siatka("koszulka", _powieksz(vt, 0.03), ft, wel), B["tulow"], (0, 0, 0.44))
    obiekt(im + "_spodenki", siatka("spodenki", _powieksz(vb, 0.02), fb, dzi), B["biodra"], (0, 0, 0.0))
    for s in "LP":
        v, f = superel((0.245, 0.245, 0.21), 3.0, 12)
        obiekt(im + "_rekaw", siatka("rekaw", v, f, wel), B["ramie" + s], (0, 0, -0.10))
        v, f = superel((0.265, 0.275, 0.20), 3.0, 12)
        obiekt(im + "_nogawka", siatka("nogawka", v, f, dzi), B["udo" + s], (0, 0, -0.14))
    # czerwony szalik z babcinej włóczki: zwój na szyi i luźny koniec z członów (ruch z opóźnieniem)
    cz = F.m_tekstura("szalik" + n, "welna", 1.5, ub.get("szalik", (0.80, 0.045, 0.035)), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
    for dz, r, kat in ((0.0, 0.52, 5), (0.13, 0.48, -6)):
        v, f = F.torus(r, 0.115, 40, 12, (1.0, 0.86))
        v = v[:, [0, 2, 1]]
        obiekt(im + "_szalik", siatka("szalik", v, f, cz), B["tulow"], (0, 0, 0.88 + dz), (kat, kat * 0.6, 0))
    rodz, B["szalik"] = B["tulow"], []
    for i in range(6):
        o = pusty(im + "_szal%d" % i, rodz, (0.26, -0.44, 0.86) if i == 0 else (0, 0, -0.20))
        v, f = superel((0.13, 0.045, 0.125), 2.8, 8)
        obiekt(im + "_szal_f", siatka("szal", v, f, cz), o, (0, 0, -0.10))
        if i == 5:
            for x in (-0.09, -0.045, 0, 0.045, 0.09):
                vv, ff = F.rura([(x, 0, -0.18), (x * 1.1, 0.01, -0.27), (x * 1.15, 0.0, -0.36)], 0.014, 6)
                obiekt(im + "_fredzel", siatka("fredzel", vv, ff, cz), o)
        B["szalik"].append(o)
        rodz = o


def _stroj_sukienka(K, G):
    """Krótka sukienka z fałdami, biały kołnierzyk i kwiatek przy uchu."""
    B, im = K["B"], K["imie"]
    (vt, ft), _ = K["tulow_siatki"]
    suk = F.m_tekstura("sukienka_" + im, "len", 1.6, K["k"].get("ubranie", {}).get("koszulka", (1.2, 0.7, 0.15)), 1.25, (0.6, 1), 0.7, 0.02, roznica=0.0, nasyc=0.25)
    obiekt(im + "_gora", siatka("sukienka_g", _powieksz(vt, 0.03), ft, suk), B["tulow"], (0, 0, 0.44))
    prof = [(0.50, 0.30), (0.625, 0.20), (0.66, 0.08), (0.74, -0.08), (0.86, -0.24), (0.96, -0.38), (0.95, -0.41), (0.84, -0.36), (0.66, -0.10)]
    v, f = F.obrotowa(prof, 84, lambda fi, r, z: 1 + 0.11 * max(0, 0.12 - z) * math.sin(fi * 12) + 0.012 * math.sin(fi * 5 + 1))
    v[:, 1] *= 0.84
    obiekt(im + "_spod", siatka("sukienka_s", v, f, suk), B["biodra"])
    for s in "LP":
        v, f = superel((0.25, 0.25, 0.16), 2.6, 12)
        obiekt(im + "_rekaw", siatka("rekawS", v, f, suk), B["ramie" + s], (0, 0, -0.06))
    bi = F.m_tekstura("kolnierzyk", "len", 2.0, (1.0, 0.97, 0.94), 1.4, (0.6, 1), 0.5, 0.02, roznica=0.0, nasyc=0.1)
    v, f = F.torus(0.50, 0.10, 44, 12, (1.0, 0.86))
    obiekt(im + "_kolnierz", siatka("kolnierzyk", v[:, [0, 2, 1]] * np.array((1, 1, 0.8)), f, bi), B["tulow"], (0, 0, 0.90))
    kw = pusty(im + "_kwiatek", B["glowa"], (0.47, -0.10, 0.72 + GH + 0.05))
    kw.rotation_quaternion = Quaternion((0, 1, 0), rad(24)) @ Quaternion((1, 0, 0), rad(24))
    pl, sr_ = F.m_gladki("platek", "FF5E92", 0.55, sss=0.3), F.m_gladki("srodek_kw", "FFC531", 0.6)
    for i in range(5):
        a = i * 1.2566
        v, f = superel((0.155, 0.125, 0.045), 2.2, 10)
        obiekt(im + "_platek", siatka("platek", v, f, pl), kw, (0.16 * math.cos(a), 0.16 * math.sin(a), 0.02), Quaternion((0, 0, 1), a) @ Quaternion((0, 1, 0), rad(-22)))
    v, f = superel((0.085, 0.085, 0.06), 2.0, 10)
    obiekt(im + "_srodek", siatka("srodek_kw", v, f, sr_), kw, (0, 0, 0.055))


def _stroj_babcia(K, G):
    B, im = K["B"], K["imie"]
    for s in "LP":                                                             # nogi zawsze pod suknią
        for o in B["udo" + s].children_recursive:
            o.hide_render = True
    (vt, ft), (vb, fb) = K["tulow_siatki"]
    suk = F.m_tekstura("suknia", "len", 1.3, (0.20, 0.16, 0.34), 1.3, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.2)
    obiekt(im + "_gora", siatka("suknia_g", _powieksz(vt, 0.04), ft, suk), B["tulow"], (0, 0, 0.44))
    prof = [(0.46, 0.34), (0.60, 0.22), (0.66, 0.05), (0.74, -0.22), (0.83, -0.52), (0.90, -0.80), (0.88, -0.82), (0.7, -0.78)]
    v, f = F.obrotowa(prof, 72, lambda fi, r, z: 1 + 0.055 * max(0, 0.3 - z) * math.sin(fi * 11) + 0.02 * math.sin(fi * 5 + 1))
    v[:, 1] *= 0.86
    B["spodnica"] = pusty(im + "_spodnica", B["biodra"])
    obiekt(im + "_spod", siatka("spodnica", v, f, suk), B["spodnica"])
    for s in "LP":
        v, f = superel((0.25, 0.25, 0.34), 3.0, 12)
        for o in B["ramie" + s].children_recursive:
            if o.name.startswith(im + "_ram_f"):
                o.hide_render = True
        obiekt(im + "_rekaw", siatka("rekawB", v, f, suk), B["ramie" + s], (0, 0, -0.18))
        v, f = superel((0.225, 0.225, 0.24), 3.0, 12)
        obiekt(im + "_rekaw2", siatka("rekawB2", v, f, suk), B["przed" + s], (0, 0, -0.12))
    # chusta z grubej wełny, z frędzlami
    ch = F.m_tekstura("chusta", "welna", 1.15, (0.46, 0.20, 0.33), 1.7, (0.7, 1), 1.0, 0.05, roznica=0.0, nasyc=0.1)
    prof = [(0.36, 0.98), (0.50, 0.95), (0.70, 0.80), (0.82, 0.60), (0.86, 0.40), (0.88, 0.22), (0.84, 0.20), (0.8, 0.4)]
    v, f = F.obrotowa(prof, 64, lambda fi, r, z: 1 + 0.03 * math.sin(fi * 9 + z * 3) + 0.02 * math.sin(fi * 4))
    v[:, 1] *= 0.80
    obiekt(im + "_chusta", siatka("chusta", v, f, ch), B["tulow"])
    for i in range(46):
        a = 2 * math.pi * i / 46
        x, y = 0.86 * math.cos(a), 0.86 * 0.80 * math.sin(a)
        vv, ff = F.rura([(x, y, 0.22), (x * 1.02, y * 1.02, 0.12), (x * 1.01, y * 1.01, 0.03)], 0.017, 5)
        obiekt(im + "_fredzel", siatka("fredzelB", vv, ff, ch), B["tulow"])
    # kok z drutem, okulary
    H = B["glowa"]
    ws = lin("E9E5E6")
    v, f = superel((0.34, 0.32, 0.27), 2.2, 14)
    F.futro(im + "_kok", v, f, H, lambda p: np.where((np.sin(np.arctan2(p[:, 1], p[:, 0]) * 3 + p[:, 2] * 16) > 0.55)[:, None], ws * 0.55, ws),
            0.09, G * 1.2, lambda p: np.stack([-p[:, 1], p[:, 0], 0.5 * np.ones(len(p))], 1) * 2, None, (0, 0.12, 0.72 + 0.90), kladz=0.85)
    zl = F.m_gladki("zloto", "D9A441", 0.25, 1.0)
    dr = F.m_gladki("drut_kok", "B9C0CC", 0.25, 1.0)
    vv, ff = F.rura([(-0.62, 0.10, 1.45), (0.58, 0.14, 1.86)], 0.022, 8)
    obiekt(im + "_drutkok", siatka("drutkok", vv, ff, dr), H)
    for zn in (1, -1):
        v, f = F.torus(0.265, 0.022, 40, 8, (1.0, 0.92))
        obiekt(im + "_oprawka", siatka("oprawka", v, f, zl), H, (zn * 0.385, -0.98, 0.72 - 0.005), (6, 0, 0))
        vv, ff = F.rura([(zn * 0.64, -0.96, 0.74), (zn * 0.90, -0.80, 0.78), (zn * 0.95, 0.0, 0.86)], 0.015, 6)
        obiekt(im + "_zausznik", siatka("zausznik", vv, ff, zl), H)
    vv, ff = F.rura([(-0.12, -0.99, 0.75), (0, -1.02, 0.79), (0.12, -0.99, 0.75)], 0.018, 6)
    obiekt(im + "_mostek", siatka("mostek", vv, ff, zl), H)


def _stroj_tata(K, G):
    """Komplet Mleczarza z gry w materiałach filmowych: bańka na mleko, przeszywanica z łatek, pas z patelnią, białe buty."""
    B, im = K["B"], K["imie"]
    (vt, ft), (vb, fb) = K["tulow_siatki"]
    la = F.m_latki("latki_tata", 0.34)
    sk = F.m_tekstura("skora", "skora", 1.2, (0.50, 0.26, 0.13), 1.0, (0.3, 0.9), 0.6, 0.02, roznica=0.0)
    bl = F.m_tekstura("blacha", "metal", 0.55, (0.62, 0.68, 0.78), 1.35, (0.12, 0.62), 0.25, 0.01, metal=1.0, roznica=0.0, nasyc=0.35)
    ci = F.m_gladki("zelazo", "24262E", 0.45, 0.9, szum_sk=9)
    bia = F.m_tekstura("but", "skora", 1.5, (0.80, 0.80, 0.84), 2.2, (0.3, 0.8), 0.5, 0.02, roznica=0.0, nasyc=0.1)
    nie = F.m_gladki("podeszwa", "2A4C9C", 0.6)
    obiekt(im + "_przeszyw", siatka("przeszyw", _powieksz(vt, 0.075), ft, la), B["tulow"], (0, 0, 0.42))
    v, f = superel((0.70, 0.54, 0.30), 3.0, 14)
    obiekt(im + "_przeszyw2", siatka("przeszyw2", v, f, la), B["biodra"], (0, 0, -0.02))
    v, f = F.obrotowa([(0.66, -0.06), (0.70, -0.05), (0.70, 0.07), (0.66, 0.08)], 48)
    v = np.stack([np.sign(v[:, 0]) * np.abs(v[:, 0]) ** 0.75 * 1.08, np.sign(v[:, 1]) * np.abs(v[:, 1]) ** 0.75 * 0.84, v[:, 2]], 1)
    obiekt(im + "_pas", siatka("pas", v, f, sk), B["biodra"], (0, 0, 0.14))
    v, f = F.obrotowa([(0.0, -0.03), (0.20, -0.03), (0.23, 0.03), (0.20, 0.035), (0.18, 0.0), (0.0, -0.005)], 32)
    obiekt(im + "_patelnia", siatka("patelnia", v, f, ci), B["biodra"], (0, -0.66, 0.14), (90, 0, 0))
    vv, ff = F.rura([(0.18, -0.66, 0.08), (0.42, -0.62, -0.06)], 0.035, 8)
    obiekt(im + "_trzonek", siatka("trzonek", vv, ff, ci), B["biodra"])
    for s in "LP":
        v, f = superel((0.255, 0.255, 0.24), 3.0, 12)
        obiekt(im + "_rekaw", siatka("rekawT", v, f, la), B["ramie" + s], (0, 0, -0.10))
        v, f = superel((0.24, 0.25, 0.27), 3.0, 12)
        obiekt(im + "_cholewa", siatka("cholewa", v, f, bia), B["lydka" + s], (0, 0, -0.13))
        v, f = superel((0.25, 0.36, 0.16), 3.0, 12)
        obiekt(im + "_but", siatka("but", v, f, bia), B["stopa" + s], (0, -0.12, 0.03))
        v, f = superel((0.265, 0.375, 0.045), 4.0, 10)
        obiekt(im + "_podeszwa", siatka("podeszwa", v, f, nie), B["stopa" + s], (0, -0.12, -0.10))
    # hełm: bańka na mleko z uszami z blachy
    H = B["glowa"]
    he = pusty(im + "_helm", H, (0, 0, 0.72 + 0.30))
    B["helm"] = he
    prof = [(0.94, 0.0), (1.02, 0.0), (1.04, 0.04), (1.04, 0.30), (1.01, 0.34), (0.99, 0.36), (0.97, 0.46), (0.86, 0.60),
            (0.66, 0.71), (0.50, 0.76), (0.46, 0.80), (0.45, 0.94), (0.52, 0.96), (0.56, 1.00), (0.55, 1.05), (0.46, 1.09),
            (0.24, 1.13), (0.0, 1.14)]
    v, f = F.obrotowa(prof, 64)
    v[:, 0] = np.sign(v[:, 0]) * np.abs(v[:, 0]) ** 0.86
    v[:, 1] = np.sign(v[:, 1]) * np.abs(v[:, 1]) ** 0.86 * 0.93
    obiekt(im + "_banka", siatka("banka", v, f, bl), he)
    vv, ff = F.rura([(-0.16, 0, 1.13), (-0.16, 0, 1.24), (-0.10, 0, 1.28), (0.10, 0, 1.28), (0.16, 0, 1.24), (0.16, 0, 1.13)], 0.035, 8)
    obiekt(im + "_uchwyt", siatka("uchwyt", vv, ff, ci), he)
    for zn in (1, -1):
        vv, ff = F.rura([(zn * 1.0, -0.05, 0.10), (zn * 1.16, -0.08, 0.12), (zn * 1.16, 0.08, 0.24), (zn * 1.0, 0.05, 0.24)], 0.035, 8)
        obiekt(im + "_ucho_b", siatka("ucho_b", vv, ff, ci), he)
        v2, f2 = superel((1, 1, 1), 3.0, 12)
        t = (v2[:, 2] + 1) / 2
        q = np.stack([v2[:, 0] * (0.26 * (1 - t) + 0.02) + zn * 0.12 * t, v2[:, 1] * (0.12 * (1 - t) + 0.015), t * 0.95], 1)
        obiekt(im + "_szpic", siatka("szpic", q, f2, bl), he, (zn * 0.68, 0.0, 0.36), (0, zn * 14, 0))
    for x in np.linspace(-0.75, 0.75, 7):
        v, f = superel((0.035, 0.03, 0.035), 2, 6)
        obiekt(im + "_nit", siatka("nit", v, f, ci), he, (x, -math.sqrt(max(0, 1 - (abs(x) / 1.04) ** 2.3)) * 0.955, 0.17))


# ------------------------------------------------------------------ poza
def _q(a, b, c):
    return (Quaternion((0, 0, 1), rad(b)) @ Quaternion((1, 0, 0), rad(a)) @ Quaternion((0, 1, 0), rad(c)))


def poza(K, kl, p, t=0.0):
    """Ustawia i zapisuje pozę w klatce kl. Położenie: p['poz']=(x, y, z), p['kier']=kąt (0 = patrzy w −Y; + = w swoją lewą)."""
    B = K["B"]
    if K.get("klatka") is None:
        K["klatka"] = kl
    pz = p.get("poz", (0, 0, 0))
    B["root"].location = pz
    rq = Quaternion((0, 0, 1), rad(p.get("kier", 0)))
    if "lezy" in p:
        rq = rq @ Quaternion((1, 0, 0), rad(p["lezy"]))
    B["root"].rotation_quaternion = rq
    F.nagraj(B["root"], kl)
    bx, by, bz = p.get("biodra", (0, 0, 0))
    B["biodra"].location = (bx, by, 0.86 + bz)
    B["biodra"].rotation_quaternion = _q(*_pol(p.get("biodra_rot", (0, 0, 0))))
    F.nagraj(B["biodra"], kl)
    tu = p.get("tulow", (0, 0, 0))
    B["tulow"].rotation_quaternion = _q(tu[0], tu[1], tu[2])
    F.nagraj(B["tulow"], kl, loc=False)
    od = p.get("oddech", 0.0)
    B["tulow"].scale = (1 + 0.012 * od, 1 + 0.03 * od, 1 + 0.012 * od)
    F.nagraj(B["tulow"], kl, loc=False, rot=False, sk=True)
    g = p.get("glowa", (0, 0, 0))
    B["glowa"].rotation_quaternion = _q(-g[0], g[1], g[2])
    F.nagraj(B["glowa"], kl, loc=False)
    for s, zn in (("L", 1), ("P", -1)):
        u = p.get("ucho" + s, (0, 0))
        B["ucho" + s].rotation_quaternion = Quaternion((1, 0, 0), rad(-u[0])) @ Quaternion((0, 1, 0), rad(zn * (10 + u[1])))
        F.nagraj(B["ucho" + s], kl, loc=False)
        if "siegL" in p and s == "L" or "siegP" in p and s == "P":
            _siegnij(K, s, p["sieg" + s], p.get("biegun" + s, (zn * 0.8, 0.6, -0.6)))
        else:
            r = p.get("ramie" + s, (0, 6, 0))
            B["ramie" + s].rotation_quaternion = Quaternion((0, 1, 0), rad(-zn * r[1])) @ Quaternion((1, 0, 0), rad(-r[0])) @ Quaternion((0, 0, 1), rad(zn * r[2]))
            B["przed" + s].rotation_quaternion = Quaternion((1, 0, 0), rad(-p.get("lokiec" + s, 12)))
        d = p.get("dlon" + s, (0, 0, 0))
        B["dlon" + s].rotation_quaternion = Quaternion((0, 1, 0), rad(-zn * d[1])) @ Quaternion((1, 0, 0), rad(-d[0])) @ Quaternion((0, 0, 1), rad(zn * d[2]))
        for n in ("ramie", "przed", "dlon"):
            F.nagraj(B[n + s], kl, loc=False)
        # noga: stopa zostaje w podanym miejscu (układ postaci), kolano do przodu
        st = p.get("stopa" + s, (zn * 0.31, 0.0, 0.0))
        pk = p.get("palce" + s, 0.0)
        Sb = Vector((bx + zn * 0.31, by, 0.86 + bz - 0.08))
        kos = Vector((st[0], st[1], st[2] + 0.12))
        kol, kon = F.ik2(Sb, kos, 0.36, 0.30, (0, -1, 0.1))
        q1 = Vector((0, 0, -1)).rotation_difference(kol - Sb)
        q2 = Vector((0, 0, -1)).rotation_difference(q1.inverted() @ (kon - kol))
        bq = B["biodra"].rotation_quaternion.inverted()
        B["udo" + s].rotation_quaternion = bq @ q1
        B["lydka" + s].rotation_quaternion = q2
        B["stopa" + s].rotation_quaternion = (q1 @ q2).inverted() @ Quaternion((1, 0, 0), rad(-pk)) @ Quaternion((0, 0, 1), rad(p.get("skret" + s, zn * 6)))
        for n in ("udo", "lydka", "stopa"):
            F.nagraj(B[n + s], kl, loc=False)
    oc = p.get("oczy", {})
    for i, (o, pg, pd) in enumerate(B["oczy"]):
        o["ox"], o["oz"], o["zrenica"] = float(oc.get("x", 0)), float(oc.get("z", 0)), float(oc.get("zrenica", 0.13))
        for n in ("ox", "oz", "zrenica"):
            o.keyframe_insert('["%s"]' % n, frame=kl)
        ustaw_powieke(pg, 0.10 + 0.90 * oc.get("zamk", 0.0))
        ustaw_powieke(pd, oc.get("dol", 0.08) + 0.35 * oc.get("zamk", 0.0))
        for q in (pg, pd):
            for j in range(1, 5):
                q.data.shape_keys.key_blocks["k%d" % j].keyframe_insert("value", frame=kl)
    bw = p.get("brwi", (0, 0, 0))
    for i, (b, zn) in enumerate(zip(B["brwi"], (1, -1))):
        b.location = (zn * 0.40, -GD - 0.03, 0.72 + 0.42 + bw[i])
        b.rotation_quaternion = Quaternion((0, 1, 0), rad(-zn * bw[2]))
        F.nagraj(b, kl)
    B["szczeka"].rotation_quaternion = Quaternion((1, 0, 0), rad(26 * p.get("usta", 0.0)))
    F.nagraj(B["szczeka"], kl, loc=False)
    og = p.get("ogon") or [(20 + 14 * i, 0) for i in range(5)]
    for o, (a, b) in zip(B["ogon"], og):
        o.rotation_quaternion = Quaternion((0, 0, 1), rad(b)) @ Quaternion((1, 0, 0), rad(a))
        F.nagraj(o, kl, loc=False)
    if "szalik" in B:
        sz = p.get("szalik") or [(0, 0)] * 6
        for o, (a, b) in zip(B["szalik"], sz):
            o.rotation_quaternion = Quaternion((1, 0, 0), rad(-a)) @ Quaternion((0, 1, 0), rad(b))
            F.nagraj(o, kl, loc=False)


def _pol(r):
    return r[0], r[1], r[2]


def _siegnij(K, s, cel, biegun):
    """Dłoń do punktu `cel` w układzie tułowia (jednostki postaci)."""
    B = K["B"]
    S = Vector(B["ramie" + s].location)
    lk, kn = F.ik2(S, cel, K["dl"][0], K["dl"][1] + 0.10, biegun)
    q1 = Vector((0, 0, -1)).rotation_difference(lk - S)
    B["ramie" + s].rotation_quaternion = q1
    B["przed" + s].rotation_quaternion = Vector((0, 0, -1)).rotation_difference(q1.inverted() @ (kn - lk))


# ------------------------------------------------------------------ warstwy ruchu
def zycie(t, sila=1.0, ziarno=0):
    """Oddech, drobny ruch głowy, uszy i ogon — nakładane na każdą pozę."""
    o = math.sin(t * 2.3 + ziarno)
    ul = F.imp((t + 0.4 + ziarno) % 2.7, 0.3, 0.22) * 22
    up = F.imp((t + 1.5 + ziarno) % 3.4, 0.3, 0.22) * 22
    return dict(oddech=o * sila, glowa=(o * 0.8 * sila, F.szum(t, ziarno, 0.5) * 1.6 * sila, F.szum(t, ziarno + 3, 0.4) * 1.0 * sila),
                uchoL=(ul * sila, 0), uchoP=(up * sila, 0),
                ogon=[(0, math.sin(t * 1.7 - i * 0.7 + ziarno) * (8 + 3 * i) * sila) for i in range(5)])


def dodaj(a, *resz):
    w = dict(a)
    for b in resz:
        for k, v in b.items():
            if k not in w:
                w[k] = v
            elif isinstance(v, dict):
                w[k] = {**w[k], **v}
            elif isinstance(v, list):
                w[k] = [tuple(x + y for x, y in zip(p, q)) for p, q in zip(w[k], v)]
            elif isinstance(v, tuple):
                w[k] = tuple(x + y for x, y in zip(w[k], v))
            else:
                w[k] = w[k] + v
    return w


OGON = [(28, 0), (18, 0), (20, 0), (16, 0), (10, 0)]            # spokojny łuk w górę
OGON_DOL = [(-52, 0), (12, 0), (22, 0), (26, 0), (18, 0)]       # opuszczony (smutek, strach)


def chod(t, krok, tempo, faza=0.0, sila=1.0, unies=0.16, szer=0.24):
    """Marsz bez ślizgania: długość cyklu = 2·krok, stopa na ziemi cofa się dokładnie z prędkością ciała.
    Zwraca (droga, poza); prędkość = 2·krok·tempo (jednostki postaci na sekundę), stopy w układzie postaci."""
    f = (t * tempo + faza) % 1.0
    wy = dict()
    for s, zn, prz in (("L", 1, 0.0), ("P", -1, 0.5)):
        u = (f + prz) % 1.0
        podp = 0.60                                            # część cyklu na ziemi
        if u < podp:
            x = u / podp
            y, z, pk = -krok * podp + 2 * krok * podp * x, 0.0, (14 * (1 - x / 0.15) if x < 0.15 else (-(x - 0.75) / 0.25 * 26 if x > 0.75 else 0.0))
            z = 0.05 * max(0, (x - 0.75) / 0.25)
        else:
            x = (u - podp) / (1 - podp)
            y = krok * podp - 2 * krok * podp * gl(x)
            z = unies * math.sin(math.pi * x) ** 0.9 + 0.05 * (1 - x) * (x < 0.3)
            pk = -26 * (1 - x) + 14 * x
        wy["stopa" + s] = (zn * szer, y, z)
        wy["palce" + s] = pk
        wy["_y" + s] = y
    w = 2 * math.pi * f
    wy.update(biodra=(0.045 * math.sin(w + 0.4) * sila, 0, (-0.045 - 0.05 * math.cos(2 * w - 0.5)) * sila),
              biodra_rot=(0, 7 * math.cos(w) * sila, 3 * math.sin(w) * sila),
              tulow=(6 * sila, -11 * math.cos(w) * sila, -3 * math.sin(w) * sila),
              glowa=(5 * sila - 2.2 * math.cos(2 * w - 1.1) * sila, 4 * math.cos(w) * sila, 0),
              ramieL=(26 * math.cos(w + math.pi) * sila + 4, 9, 0), ramieP=(26 * math.cos(w) * sila + 4, 9, 0),
              lokiecL=24 + 12 * math.cos(w + math.pi), lokiecP=24 + 12 * math.cos(w),
              ogon=[(0, 12 * math.sin(w - 0.6 * i)) for i in range(5)])
    for s in "LP":
        wy.pop("_y" + s)
    return wy
