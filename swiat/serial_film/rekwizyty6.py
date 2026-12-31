# -*- coding: utf-8 -*-
"""Rekwizyty odcinka 6 „Ten Steps Away”: wnętrze pustego drzewa oklejone rysunkami, krzesło, koc i luneta taty, siedem gwoździ,
kartki z bliska, sznur z rysunkami, następna brama z klapką dla kota.

Drzewo stoi w zerze: oś w (0,0), drzwiczki od strony −Y (tam jest brama), ściana z gwoździami od +Y. Kot wchodzi przodem w +Y.
Rysunki (atlas i duże kartki) robi atlas6.py; leżą w ujecia/s1e6/rysunki poza repozytorium.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import film as F
import plan_pokoj as Zp
import rekwizyty3 as K3
import rekwizyty4 as K4
import rezyser as R
from film import gl, klocek, obiekt, pusty, rad, siatka, superel, szum

X, Y, Zo = (1, 0, 0), (0, 1, 0), (0, 0, 1)
Q, KL = K4.Q, R.KL
RYS = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", "ujecia", "s1e6", "rysunki")
PROM, WYS = 3.10, 15.0
DRZWI = (1.12, 1.95)                                                                    # szerokość i wysokość otworu; od środka trochę większy niż w odcinku 5, żeby było widać, kto za nim stoi
DZIURA = (-136.0, 2.02, 0.32)                                                           # (kąt, wysokość, promień): przez nią patrzyła luneta
OKNO = (180.0, 5.3, 0.78)                                                               # duża dziura w lewej ścianie: księżyc i łapa Strażnika
KW, KH = 0.50, 0.625                                                                    # kartka w scenie
GWOZDZIE = [(-0.98, 3.12), (-0.33, 3.20), (0.33, 3.10), (0.98, 3.18), (-0.66, 2.30), (0.0, 2.36), (0.66, 2.28)]      # (x, z) środka śladu na ścianie +Y
GX = 0.205                                                                              # gwóźdź siedzi w prawym górnym rogu śladu


def promien(z):
    """Wewnętrzny promień pnia na wysokości z."""
    return float(np.interp(z, (0, 0.5, 4.0, 9.0, WYS), (PROM + 0.10, PROM, PROM, 2.45, 1.65)))


def na_scianie(kat, z, odst=0.0):
    r = promien(z) - odst
    return Vector((r * math.cos(rad(kat)), r * math.sin(rad(kat)), z))


# ------------------------------------------------------------------ materiały papieru
def _obraz(plik):
    return bpy.data.images.load(plik if os.path.isabs(plik) else os.path.join(RYS, plik), check_existing=True)


def m_kartka(nazwa, plik, tyl=None, jasno=0.80, polysk=0.0, przesw=0.16):
    """Papier z rysunkiem z przodu; z tyłu goły papier albo drugi obraz (odbity, żeby napis dał się czytać). Atrybut „odc” różnicuje kartki."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    uv = w("TexCoord")
    t = w("TexImage")
    t.image, t.extension = _obraz(plik), "EXTEND"
    l(uv, t, "UV", "Vector")
    geo = w("NewGeometry")
    mx = w("Mix", data_type="RGBA")
    l(geo, mx, "Backfacing", 0)
    l(t, mx, 0, 6)
    if tyl:
        ma = w("Mapping", in_Scale=(-1, 1, 1), in_Location=(1, 0, 0))
        l(uv, ma, "UV", "Vector")
        t2 = w("TexImage")
        t2.image, t2.extension = _obraz(tyl), "EXTEND"
        l(ma, t2, 0, "Vector")
        l(t2, mx, 0, 7)
    else:
        mx.inputs[7].default_value = F.hex_("CDBB98", 1)
    at = w("Attribute", attribute_type="GEOMETRY", attribute_name="odc")
    hs = w("HueSaturation", in_Saturation=1.15)
    mr = w("MapRange", in_3=jasno * 0.62, in_4=jasno)
    l(at, mr, "Fac", 0), l(mr, hs, 0, "Value"), l(mx, hs, 2, "Color")
    p = w("BsdfPrincipled", in_Roughness=0.82 if not polysk else 0.55)
    p.inputs["Specular IOR Level"].default_value = 0.25
    l(hs, p, 0, "Base Color")
    if polysk:                                                                         # mokry tusz: błyszczą tylko kreski
        bw = w("RGBToBW")
        l(mx, bw, 2, 0)                                                               # kreski tej strony, na którą patrzymy
        inv = w("MapRange", in_1=0.20, in_2=0.50, in_3=1.0, in_4=0.0)
        l(bw, inv, 0, 0)
        wl = w("Attribute", attribute_type="OBJECT", attribute_name="mokre")
        mn = w("Math", operation="MULTIPLY")
        l(inv, mn, 0, 0), l(wl, mn, "Fac", 1)
        st = w("MapRange", in_3=1.0, in_4=0.12)                                        # napis z tyłu prawie matowy, żeby odblask nie zjadał liter
        l(geo, st, "Backfacing", 0)
        ms2 = w("Math", operation="MULTIPLY")
        l(mn, ms2, 0, 0), l(st, ms2, 0, 1)
        l(ms2, p, 0, "Coat Weight")
        p.inputs["Coat Roughness"].default_value = 0.10
    tr = w("BsdfTranslucent")
    l(hs, tr, 0, "Color")
    ms = w("MixShader")
    ms.inputs[0].default_value = przesw
    l(p, ms, 0, 1), l(tr, ms, 0, 2), l(ms, out)
    F._mat[nazwa] = m
    return m


def _platek(w, h, nx, nz, los, zgi=0.05, rog=0.05):
    """Kartka wisząca na górnym brzegu: x w prawo (patrząc na przód), z w dół od zera, przód w −Y; dół odgina się ku widzowi."""
    a, b = los.uniform(0, 6, 2)
    k = zgi * los.uniform(0.3, 1.3)
    rl, rp = los.uniform(-0.2, 1.2, 2) * rog
    v, u = [], []
    for j in range(nz + 1):
        s = j / nz
        for i in range(nx + 1):
            q = i / nx
            x = (q - 0.5) * w
            y = -k * s ** 2 - 0.012 * math.sin(q * 5 + a) * s - 0.006 * math.sin(s * 7 + b) - rl * max(0, 1 - q * 2.4) ** 2 * s ** 3 - rp * max(0, q * 2.4 - 1.4) ** 2 * s ** 3
            v.append((x, y, -s * h))
            u.append((q, 1 - s))
    f = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]
    return np.array(v), f, np.array(u)


def _siatka_uv(nazwa, v, f, uv, mat, odc=None, idx=None):
    me = siatka(nazwa, v, f, None)
    for m in mat if isinstance(mat, (list, tuple)) else [mat]:
        me.materials.append(m)
    lay = me.uv_layers.new(name="uv")
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", li)
    lay.data.foreach_set("uv", np.asarray(uv, np.float32)[li].ravel())
    a = me.attributes.new("odc", "FLOAT", "POINT")
    a.data.foreach_set("value", np.full(len(v), 1.0, np.float32) if odc is None else np.asarray(odc, np.float32))
    if idx is not None:
        me.polygons.foreach_set("material_index", np.asarray(idx, np.int32))
    return me


def kartka(plik, w=KW, h=None, tyl=None, zgi=0.05, ziarno=0, polysk=0.0, jasno=0.80, nx=14, nz=18, nazwa=None, przesw=0.16):
    """Jedna duża kartka z własnym obrazem; zero na środku górnego brzegu, przód w −Y."""
    h = h or w * 1.25
    los = np.random.default_rng(500 + ziarno)
    v, f, u = _platek(w, h, nx, nz, los, zgi)
    n = nazwa or "kartka_" + os.path.basename(plik)[:-4]
    o = obiekt(n, _siatka_uv(n, v, f, u, m_kartka("m_" + n, plik, tyl, jasno, polysk, przesw)))
    if polysk:
        o["mokre"] = float(polysk)
    return o


# ------------------------------------------------------------------ ściany z rysunków
def _wolne(kat, z, w=KW, h=KH, nad=0.0):
    """Czy w tym miejscu (środek kartki) może wisieć rysunek: nie na drzwiach, dziurach ani na miejscu po urodzinach."""
    r = promien(z)
    x, y = r * math.cos(rad(kat)), r * math.sin(rad(kat))
    if y < 0 and abs(x) < DRZWI[0] / 2 + 0.24 + w / 2 and z - h / 2 < DRZWI[1] + 0.42:
        return False
    for ko, zo, ro in (DZIURA, OKNO):
        d = math.hypot(r * rad((kat - ko + 180) % 360 - 180), z - zo)
        if d < ro + 0.16 + 0.5 * math.hypot(w, h) * 0.86:
            return False
    if y > 0:
        for gx, gz in GWOZDZIE:                                                         # puste miejsca po siedmiu rysunkach
            if abs(x - gx) < w * 0.98 and abs(z - (gz - h / 2)) < h * 0.96:
                return False
    return True


def rozklad(z0=0.55, z1=12.6, ziarno=6, gestosc=1.0):
    """[(kąt, z środka, przechył, odstęp od ściany)] — nierówne rzędy, kartki zachodzą na siebie jak dachówki."""
    los = np.random.default_rng(ziarno)
    wy, z, rz = [], z0, 0
    while z < z1:
        r = promien(z)
        n = int(2 * math.pi * r / (KW * 0.95) * gestosc)
        for i in range(n):
            kat = 360 * (i + 0.5 * (rz % 2) + los.uniform(-0.22, 0.22)) / n - 90
            zz = z + los.uniform(-0.09, 0.09)
            if zz > 0.45 and _wolne(kat, zz):
                wy.append((kat, zz, float(los.normal(0, 5.0)), 0.030 + 0.013 * ((i + rz * 2) % 4) + 0.004 * los.uniform()))
        z += KH * 0.80
        rz += 1
    return wy


def _bloto(kat, z, pr, od):
    """Macierz kartki na ścianie (zero = środek górnego brzegu)."""
    p = na_scianie(kat, z, od)
    q = Q(Zo, kat - 90) @ Q(Y, pr)
    q = Q(Zo, kat - 90) @ Quaternion((1, 0, 0), rad(np.degrees(math.atan2(promien(z) - promien(z + 1.0), 1.0)))) @ Q(Y, pr) if z > 4 else q
    return Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation((0, 0, KH / 2))


def sciany_rysunkow(N=0, zywe=0, srodek=(90, 1.6), ziarno=6, z1=12.6, bez=(), gestosc=1.0, wiatr=1.0):
    """Setki rysunków: jedna siatka na atlas; `zywe` najbliższych punktowi `srodek` (kąt, z) porusza się na przeciągu.
    `bez` = [(kąt, z, promień)] miejsca, gdzie zawiśnie coś innego. Zwraca liczbę kartek."""
    los = np.random.default_rng(ziarno + 100)
    mats = [m_kartka("atlas6_%d" % i, "atlas%d.png" % i) for i in (0, 1)]
    uk = [q for q in rozklad(z1=z1, ziarno=ziarno, gestosc=gestosc) if all(math.hypot(promien(q[1]) * rad((q[0] - k + 180) % 360 - 180), q[1] - z) > r for k, z, r in bez)]
    od = sorted(range(len(uk)), key=lambda i: math.hypot(promien(uk[i][1]) * rad((uk[i][0] - srodek[0] + 180) % 360 - 180), uk[i][1] - srodek[1]))
    ruch = set(od[:zywe])
    V, FF, U, O, I, n, T_ = [], [], [], [], [], 0, []
    kol = np.concatenate([los.permutation(96) for _ in range(len(uk) // 96 + 1)])
    for i, (kat, z, pr, ods) in enumerate(uk):
        v, f, u = _platek(KW, KH, 5, 6, los)
        k = int(kol[i])
        a, (r, c) = k // 48, divmod(k % 48, 8)
        mg = 0.004
        uu = np.stack([(c + mg + u[:, 0] * (1 - 2 * mg)) / 8, 1 - (r + mg + (1 - u[:, 1]) * (1 - 2 * mg)) / 6], 1)
        m = _bloto(kat, z, pr, ods)
        jas = float(np.clip(los.normal(0.72, 0.17), 0.2, 1.0))
        T_.append(m)
        if i in ruch:
            o = obiekt("rys_z%d" % i, _siatka_uv("rys_z", v, f, uu, mats[a], np.full(len(v), jas)))
            m2 = Matrix.Translation(m.to_translation())
            q0 = m.to_quaternion()
            o.location = m2.to_translation()
            am, w1, w2, fz = los.uniform(2.0, 7.0), los.uniform(2.2, 4.2), los.uniform(5, 8), los.uniform(0, 6)
            for kl in range(-1, N + 3, 2):
                t = (kl - 1) / KL
                g = wiatr(t) if callable(wiatr) else wiatr
                e = max(0.0, 0.55 + 0.45 * math.sin(t * 0.9 + kat * 0.03)) * g
                o.rotation_quaternion = q0 @ Q(X, -(am * (0.6 + 0.4 * math.sin(t * w1 + fz)) + 2.2 * math.sin(t * w2 + fz * 2)) * e - 0.5)
                o.keyframe_insert("rotation_quaternion", frame=kl)
            continue
        mm = np.array(m)
        V.append(v @ mm[:3, :3].T + mm[:3, 3])
        FF += [tuple(q + n for q in s) for s in f]
        U.append(uu), O.append(np.full(len(v), jas)), I.extend([a] * len(f))
        n += len(v)
    obiekt("rysunki6", _siatka_uv("rysunki6", np.concatenate(V), FF, np.concatenate(U), mats, np.concatenate(O), I))
    # łebki gwoździków
    q, g = superel((0.017, 0.012, 0.017), 2.0, 4)
    v, f, n = [], [], 0
    for m in T_:
        mm = np.array(m)
        v.append((q + np.array([0, -0.012, -0.030])) @ mm[:3, :3].T + mm[:3, 3])
        f += [tuple(int(a) + n for a in s) for s in g]
        n += len(q)
    obiekt("pinezki6", siatka("pinezki6", np.concatenate(v), f, F.m_gladki("pinezka6", "3A3230", 0.45, 0.85)))
    return len(uk)


# ------------------------------------------------------------------ pień od środka
def m_wnetrze():
    """Gołe drewno w środku pnia: pionowe włókna, ciepły brąz, ciemne spękania."""
    return K3.m_kora("wnetrze6", "150C07", "7A4C2C", 0.62, 0.0, 0.10)


def wnetrze(drzwi=True, podloga=True):
    """Ściana pnia z otworem drzwi i dwiema dziurami, próg, ościeżnica z konarów, podłoga ze słojów."""
    mat = m_wnetrze()
    nf, zz = 240, np.concatenate([np.linspace(-0.05, 4.6, 78), np.linspace(4.7, WYS, 70)])
    fi = np.linspace(0, 2 * math.pi, nf, endpoint=False)
    v, uw = [], []
    for z in zz:
        r = promien(max(0, z))
        dr = 0.07 * (0.5 + 0.5 * np.sin(11 * fi + 0.35 * z)) + 0.05 * (0.5 + 0.5 * np.sin(23 * fi - 0.6 * z + 1)) + 0.03 * np.sin(5 * fi + z * 0.8) ** 2 + 0.25 * math.exp(-max(0, z) / 0.18) * 0.4
        rr = r + dr
        v.append(np.stack([rr * np.cos(fi), rr * np.sin(fi), np.full(nf, z)], 1))
        uw.append(np.stack([r * np.cos(fi), r * np.sin(fi), np.full(nf, z)], 1))
    v = np.concatenate(v)
    f = []
    for j in range(len(zz) - 1):
        zs = (zz[j] + zz[j + 1]) / 2
        for i in range(nf):
            a = fi[i] + math.pi / nf
            x, y = PROM * math.cos(a), PROM * math.sin(a)
            if y < 0 and abs(x) < DRZWI[0] / 2 + 0.06 and zs < DRZWI[1] + 0.05 - 0.40 * abs(x / 0.5) ** 2.4 * 0.6:
                continue
            if any(math.hypot(promien(zs) * rad((math.degrees(a) - k + 180) % 360 - 180), zs - zo) < ro for k, zo, ro in (DZIURA, OKNO)):
                continue
            f.append((j * nf + i, (j + 1) * nf + i, (j + 1) * nf + (i + 1) % nf, j * nf + (i + 1) % nf))
    obiekt("pien6", K3.siatka_uw("pien6", v, f, np.concatenate(uw), mat))
    kora = K3.m_kora("oscie6", "1B120D", "6E4A30", 1.0, 0.0, 0.06)
    if drzwi:
        W, H, yy = DRZWI[0], DRZWI[1], -PROM + 0.02
        s_ = H / 1.42
        luk = [(-W / 2 - 0.10, yy, -0.10), (-W / 2 - 0.13, yy, 0.50 * s_), (-W / 2 - 0.07, yy, 1.02 * s_), (-0.28, yy, H + 0.05), (0.05, yy, H + 0.17), (0.34, yy, H + 0.02), (W / 2 + 0.08, yy, 1.00 * s_), (W / 2 + 0.13, yy, 0.46 * s_), (W / 2 + 0.09, yy, -0.10)]
        vv, ff, u = K3.konar(luk, [0.19, 0.17, 0.15, 0.14, 0.15, 0.14, 0.15, 0.17, 0.20], 16, 7, 0.10, ziarno=3)
        obiekt("oscie6", K3.siatka_uw("oscie6", vv, ff, u, kora))
        obiekt("prog6", siatka("prog6", *klocek(1.20, 0.52, 0.10, 0.035, 3), Zp.mat()["kamien"]), None, (0, yy - 0.10, 0.01))
    for k, zo, ro in (DZIURA, OKNO):                                                    # sęki wokół dziur
        c = na_scianie(k, zo, -0.02)
        q = Q(Zo, k - 90)
        pk = [tuple(c + q @ Vector((ro * 1.10 * math.cos(a), 0.0, ro * 1.10 * math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 15)]
        vv, ff, u = K3.konar(pk, [ro * (0.24 + 0.05 * math.sin(i * 2.4)) for i in range(15)], 14, 6, 0.12, ziarno=int(zo * 10))
        obiekt("sek6", K3.siatka_uw("sek6", vv, ff, u, kora))
    if podloga:
        nr, na = 90, 180
        rr = np.linspace(0.0, PROM + 0.2, nr)
        a = np.linspace(0, 2 * math.pi, na, endpoint=False)
        v = []
        for r in rr:                                                                    # słoje: pierścienie lekko nieregularne
            u = r * (1 + 0.05 * np.sin(3 * a + 0.6) + 0.03 * np.sin(5 * a)) + 0.0
            v.append(np.stack([r * np.cos(a), r * np.sin(a), 0.012 * np.sin(u * 46) - 0.012 + 0.02 * np.sin(a * 2 + r)], 1))
        v = np.concatenate(v)
        f = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr - 1) for i in range(na)]
        obiekt("podl6", siatka("podl6", v, f, m_sloje()))
        for i, (k, r0, zg) in enumerate(((62, 3.0, 0.5), (118, 3.05, -0.4), (205, 3.0, 0.4), (330, 3.0, -0.5))):       # korzenie przy ścianie
            e = Vector((math.cos(rad(k)), math.sin(rad(k)), 0))
            b = Vector((-e.y, e.x, 0))
            pk = [tuple(e * r0 + Vector((0, 0, 0.75))), tuple(e * (r0 - 0.16) + Vector((0, 0, 0.32))), tuple(e * (r0 - 0.45) + b * zg * 0.3 + Vector((0, 0, 0.10))), tuple(e * (r0 - 0.90) + b * zg * 0.8 + Vector((0, 0, -0.02))), tuple(e * (r0 - 1.15) + b * zg * 1.2 + Vector((0, 0, -0.12)))]
            vv, ff, u = K3.konar(pk, [0.20, 0.18, 0.13, 0.08, 0.03], 14, 6, 0.12, ziarno=20 + i)
            obiekt("korz6", K3.siatka_uw("korz6", vv, ff, u, kora))


def m_sloje():
    if "sloje6" in F._mat:
        return F._mat["sloje6"]
    m, w, l, out = F._wezly("sloje6")
    ko = w("TexCoord")
    dl = w("VectorMath", operation="LENGTH")
    n1 = w("TexNoise", in_Scale=0.9, in_Detail=3.0)
    l(ko, n1, "Object", "Vector")
    l(ko, dl, "Object", 0)
    ad = w("Math", operation="MULTIPLY_ADD", in_1=0.55)
    l(n1, ad, 0, 0), l(dl, ad, 1, 2)
    mu = w("Math", operation="MULTIPLY", in_1=46.0)
    l(ad, mu, 0, 0)
    si = w("Math", operation="SINE")
    l(mu, si, 0, 0)
    n2 = w("TexNoise", in_Scale=14.0, in_Detail=6.0, in_Roughness=0.7)
    l(ko, n2, "Object", "Vector")
    su = w("Math", operation="MULTIPLY_ADD", in_1=0.22)
    l(si, su, 0, 0), l(n2, su, 0, 2)
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.28, F.hex_("1E120B", 1)
    e[1].position, e[1].color = 0.78, F.hex_("6B4428", 1)
    l(su, ra, 0, 0)
    p = w("BsdfPrincipled", in_Roughness=0.72)
    l(ra, p, 0, "Base Color")
    b = w("Bump", in_Strength=0.6, in_Distance=0.02)
    l(su, b, 0, "Height"), l(b, p, 0, "Normal"), l(p, out)
    F._mat["sloje6"] = m
    return m


def na_podlodze(ziarno=1, ile=16, omin=()):
    """Kartki na podłodze i kilka zgniecionych kulek; `omin` = [(x, y, promień)] miejsca aktorów."""
    los = np.random.default_rng(700 + ziarno)
    mats = [m_kartka("atlas6_%d" % i, "atlas%d.png" % i) for i in (0, 1)]
    n = 0
    for _ in range(ile * 12):
        if n >= ile:
            break
        a, r = los.uniform(0, 360), PROM * math.sqrt(los.uniform(0.12, 0.72))
        x, y = r * math.cos(rad(a)), r * math.sin(rad(a))
        if any(math.hypot(x - ox, y - oy) < q for ox, oy, q in omin):
            continue
        v, f, u = _platek(KW, KH, 6, 7, los, 0.06, 0.12)
        v = np.stack([v[:, 0], v[:, 2] + KH / 2, np.maximum(0.0, -v[:, 1])], 1)              # przód do góry
        k = int(los.integers(96))
        r_, c = divmod(k % 48, 8)
        uu = np.stack([(c + 0.004 + u[:, 0] * 0.992) / 8, 1 - (r_ + 0.004 + (1 - u[:, 1]) * 0.992) / 6], 1)
        obiekt("rys_p", _siatka_uv("rys_p", v, f, uu, mats[k // 48], np.full(len(v), los.uniform(0.4, 0.9))), None, (x, y, 0.024 + 0.006 * n), (0, 0, los.uniform(0, 360)))
        n += 1
    for i in range(9):
        a, r = los.uniform(0, 360), PROM * los.uniform(0.62, 0.90)
        x, y = r * math.cos(rad(a)), r * math.sin(rad(a))
        if any(math.hypot(x - ox, y - oy) < q for ox, oy, q in omin):
            continue
        v, f = superel((0.10, 0.10, 0.09), 2.0, 12)
        v = v * (1 + 0.16 * np.sin(v[:, :1] * 60 + i) * np.sin(v[:, 1:2] * 52) + 0.12 * np.sin(v[:, 2:] * 70 + i * 2))
        obiekt("kulka6", siatka("kulka6", v, f, F.m_gladki("papier6", "CDBB98", 0.85), False), None, (x, y, 0.08), tuple(los.uniform(0, 360, 3)))


# ------------------------------------------------------------------ siedem gwoździ
def gwozdzie7():
    """Po rysunkach z urodzin zostały jaśniejsze prostokąty drewna, gwoździe i oderwane górne paski. Zwraca listę pustych obiektów (lewy górny → prawy dolny)."""
    import rekwizyty2 as K2
    los = np.random.default_rng(77)
    sw = F.m_tekstura("slad6", "stol", 0.8, (1.0, 0.72, 0.46), 2.3, (0.5, 0.95), 0.5, 0.01, roznica=0.06, nasyc=0.9)
    wy = []
    for n, (x, z) in enumerate(GWOZDZIE, 1):
        kat = math.degrees(math.acos(max(-1, min(1, x / promien(z)))))
        p = na_scianie(kat, z, 0.012)
        k = pusty("gw7_%d" % n, None, p)
        k.rotation_quaternion = Q(Zo, kat - 90) @ Q(Y, float(los.normal(0, 2.5)))
        g = 12                                                                         # ślad: nierówny prostokąt niespłowiałego drewna
        v, f = [], []
        for j in range(g + 1):
            for i in range(g + 1):
                a, b = i / g - 0.5, j / g
                br = 0.010 * math.sin(b * 19 + n) * (abs(a) > 0.45) + 0.010 * math.sin(a * 23 + n) * (b in (0, 1))
                xx = a * (KW * 0.98) + br
                v.append((xx, 0.004 - 0.5 * xx * xx / promien(z) + 0.0, 0.03 - b * KH * 0.98 + br))
        f = [(j * (g + 1) + i, (j + 1) * (g + 1) + i, (j + 1) * (g + 1) + i + 1, j * (g + 1) + i + 1) for j in range(g) for i in range(g)]
        obiekt("slad6", siatka("slad6", v, f, sw), k)
        # oderwany pasek z dniem i czubkami świeczek
        nx, nz = 40, 8
        dar = 0.180 + np.cumsum(los.normal(0, 0.008, nx + 1))
        dar = np.clip(dar - np.linspace(0, dar[-1] - dar[0], nx + 1) * 0.6 + 0.016 * np.sin(np.linspace(0, 11, nx + 1) + n), 0.150, 0.212)
        v, u = [], []
        for j in range(nz + 1):
            for i in range(nx + 1):
                q, s = i / nx, j / nz
                zz = -dar[i] * s
                v.append(((q - 0.5) * KW, -0.012 - 0.035 * (s * dar[i] / 0.15) ** 2 - 0.008 * math.sin(q * 7 + n) * s, 0.028 + zz))
                u.append((q, 1 + zz / (KW * 300 / 700)))
        f = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]
        zaw = pusty("zaw6", k, (GX, 0, 0))                                               # pasek wisi na jednym gwoździu w prawym rogu, więc numer dnia jest odsłonięty
        zaw.rotation_quaternion = Q(Y, -4.0 - 1.5 * (n % 3))
        obiekt("reszt6", _siatka_uv("reszt6", v, f, u, m_kartka("m_reszt%d" % n, "resztka%d.png" % n, None, 0.86)), zaw, (-GX, 0, 0))
        gw = K2.gwozdz(0.20, 1.0)
        gw.parent = k
        gw.location, gw.rotation_quaternion = (GX, -0.055, 0.0), Q(X, float(los.uniform(-14, -4))) @ Q(Zo, float(los.normal(0, 5)))
        wy.append(k)
    return wy


# ------------------------------------------------------------------ kąt taty: krzesło, koc, luneta, butelka, latarnia
KRZ, KRZ_K = Vector((-0.86, -1.98, 0)), 166.0                                         # krzesło stoi tyłem do ściany, przodem do rysunków
SIED = 0.60


def krzeslo(poz=KRZ, kier=KRZ_K, koc=True):
    """Proste krzesło zbite z gałęzi i desek, wysiedziane. Siedzisko na z = 0,60; przód w −Y. Zwraca (pusty, koc)."""
    M = Zp.mat()
    k = pusty("krzeslo6", None, poz)
    k.rotation_quaternion = Q(Zo, kier)
    gal = K3.m_kora("galaz6", "1E140D", "8A6240", 2.2, 0.0, 0.03)
    dsk = F.m_tekstura("krzeslo6", "stol", 0.9, (0.78, 0.50, 0.32), 0.95, (0.25, 0.7), 0.5, 0.02, roznica=0.1)

    def kij(p, r, zi):
        v, f, u = K3.konar(p, r, 12, 5, 0.08, 4, 0.2, 0.05, zi)
        obiekt("kij6", K3.siatka_uw("kij6", v, f, u, gal), k)
    for i, (x, y) in enumerate(((0.33, -0.30), (-0.33, -0.30))):
        kij([(x * 1.10, y * 1.12, 0), (x, y, 0.32), (x * 0.96, y * 0.96, 0.62)], [0.055, 0.050, 0.048], 40 + i)
    for i, x in enumerate((0.33, -0.33)):
        kij([(x * 1.12, 0.36, 0), (x, 0.31, 0.45), (x * 0.98, 0.33, 0.95), (x * 0.94, 0.42, 1.52)], [0.058, 0.052, 0.048, 0.034], 44 + i)
    v, f = klocek(0.80, 0.74, 0.075, 0.030, 5)
    v[:, 2] -= 0.030 * np.exp(-(v[:, 0] ** 2 + v[:, 1] ** 2) / 0.07) * (v[:, 2] > 0)                   # wysiedziane
    obiekt("siedz6", siatka("siedz6", v, f, dsk), k, (0, 0.0, SIED - 0.037))
    for z, w in ((0.92, 0.14), (1.17, 0.14), (1.40, 0.15)):
        v, f = klocek(0.76, 0.050, w, 0.022, 4)
        v[:, 1] += 0.05 * (v[:, 0] / 0.38) ** 2 * -1
        obiekt("opar6", siatka("opar6", v, f, dsk), k, (0, 0.34 + (z - 0.92) * 0.14, z), (-8, 0, 0))
    for y in (-0.30, 0.31):
        kij([(-0.33, y, 0.24), (0, y + 0.01, 0.23), (0.33, y, 0.25)], [0.030, 0.032, 0.030], 50 + int(y * 10))
    return k, (koc_zlozony(k) if koc else None)


def koc_zlozony(k):
    """Koc z tych samych łatek co kołdra Crycketa, przewieszony przez poręcz krzesła."""
    n, m = 46, 24
    v = []
    for i in range(n + 1):
        s = (i / n - 0.44) * 1.75                                                        # droga po kocu: ujemna = z przodu, dodatnia = za oparciem
        for j in range(m + 1):
            x = (j / m - 0.5) * 0.70
            fa = 0.022 * math.sin(x * 21 + s * 2.0) + 0.012 * math.sin(x * 37 - s * 5)
            if abs(s) < 0.09:
                a = s / 0.09 * math.pi / 2
                y, z = 0.415 + 0.085 * math.sin(a), 1.545 + 0.045 * math.cos(a)
            else:
                d = abs(s) - 0.09
                y = 0.415 + math.copysign(0.085, s) + (-0.10 * d if s < 0 else -0.02 * d)
                z = 1.545 - d
            v.append((x * (1 + 0.05 * abs(s)), y + fa * min(1, abs(s) * 4) * (1 if s > 0 else -1) + (0 if s > 0 else -0.02), z + 0.012 * math.sin(x * 9)))
    f = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
    o = obiekt("koc6", siatka("koc6", v, f, F.m_latki("latki_koldra6", 0.175, moc=0.85)), k)
    s = o.modifiers.new("gr", "SOLIDIFY")
    s.thickness, s.offset = 0.045, 0
    o.modifiers.new("gl", "SUBSURF").render_levels = 1
    return o


def luneta(cel=None, poz=Vector((-1.62, -1.42, 0))):
    """Luneta z puszki po mleku i mosiężnych pierścieni na trójnogu z patyków; patrzy przez dziurę w ścianie. Zwraca (pusty, okular w świecie, kierunek)."""
    dz = na_scianie(DZIURA[0], DZIURA[1])
    cel = Vector(cel) if cel else dz
    gora = Vector((poz.x, poz.y, 1.94))
    d = (cel - gora).normalized()
    k = pusty("luneta6", None, gora)
    k.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)                    # oś Z = kierunek patrzenia
    mo = F.m_gladki("mosiadz6", "A8742C", 0.30, 1.0, szum_sk=14)
    bl = F.m_tekstura("blacha6", "metal", 0.9, (0.62, 0.66, 0.72), 1.0, (0.2, 0.6), 0.4, 0.006, metal=0.95, roznica=0.0, nasyc=0.3)
    sk = F.m_tekstura("skora6", "stol", 1.8, (0.40, 0.19, 0.10), 0.8, (0.4, 0.9), 0.5, 0.01, roznica=0.0)
    for z0, z1, r, m in ((-0.52, -0.16, 0.070, sk), (-0.18, 0.16, 0.092, bl), (0.14, 0.50, 0.118, bl)):
        v, f = F.obrotowa([(r * 0.86, z0), (r, z0), (r, z1), (r * 0.86, z1), (r * 0.86, z0)], 40)
        obiekt("lun_r", siatka("lun_r", v, f, m), k)
    for z, r, g in ((-0.52, 0.080, 0.05), (-0.17, 0.104, 0.045), (0.15, 0.130, 0.045), (0.49, 0.134, 0.05), (-0.58, 0.096, 0.03)):
        v, f = F.obrotowa([(r * 0.7, z - g / 2), (r, z - g / 2), (r * 1.05, z), (r, z + g / 2), (r * 0.7, z + g / 2)], 40)
        obiekt("lun_p", siatka("lun_p", v, f, mo), k)
    sz = F.m_gladki("soczewka6", "9FC4FF", 0.02, polysk=1.0, swieci=0.5)
    for z, r in ((-0.575, 0.066), (0.47, 0.108)):
        v, f = superel((r, r, 0.018), 2.0, 16)
        obiekt("lun_s", siatka("lun_s", v, f, sz), k, (0, 0, z))
    gal = K3.m_kora("galaz6", "1E140D", "8A6240", 2.2, 0.0, 0.03)
    for i, a in enumerate((105, 225, 345)):
        e = Vector((math.cos(rad(a)), math.sin(rad(a)), 0)) * 0.46
        v, f, u = K3.konar([tuple(gora + Vector((0, 0, -0.10))), tuple(gora + e * 0.45 + Vector((0, 0, -0.95))), (gora.x + e.x, gora.y + e.y, 0.0)], [0.034, 0.032, 0.028], 10, 5, 0.08, 4, 0.2, 0.05, 60 + i)
        obiekt("lun_n", K3.siatka_uw("lun_n", v, f, u, gal))
    obiekt("lun_g", siatka("lun_g", *superel((0.075, 0.075, 0.075), 2.4, 12), mo), None, tuple(gora + Vector((0, 0, -0.12))))
    v, f = F.torus(0.10, 0.020, 30, 8)                                                   # sznurek wiążący nogi
    obiekt("lun_w", siatka("lun_w", np.stack([v[:, 0], v[:, 2], v[:, 1] * 2.2], 1), f, F.m_gladki("nitki", "E8DCC4", 0.9)), None, tuple(gora + Vector((0, 0, -0.26))))
    return k, gora - d * 0.60, d


def butelka(poz=(-0.20, -2.30, 0)):
    """Pusta butelka po mleku; na szkle wydrapane dwa koty."""
    k = pusty("butelka6", None, poz)
    sz = F.m_gladki("szklo6", "E6F0EE", 0.05, przezr=0.92, polysk=0.6)
    v, f = F.obrotowa([(0.0, 0.02), (0.115, 0.0), (0.135, 0.03), (0.135, 0.33), (0.10, 0.44), (0.058, 0.50), (0.056, 0.60), (0.072, 0.61), (0.072, 0.65), (0.050, 0.65), (0.046, 0.52), (0.085, 0.43), (0.120, 0.32), (0.120, 0.05), (0.0, 0.045)], 40)
    obiekt("but6", siatka("but6", v, f, sz), k)
    obiekt("but_m", siatka("but_m", *F.obrotowa([(0.0, 0.048), (0.115, 0.05), (0.118, 0.066), (0.0, 0.062)], 32), F.m_gladki("mleko6", "F6F1E6", 0.4, sss=0.4)), k)
    dr = F.m_gladki("rysa6", "FFFFFF", 0.9, swieci=0.10)
    for cx, h in ((-0.045, 0.10), (0.050, 0.065)):                                        # kot i kociak: głowa z uszami
        pk = [(-0.5, 0), (-0.5, 0.75), (-0.36, 1.05), (-0.18, 0.80), (0.18, 0.80), (0.36, 1.05), (0.5, 0.75), (0.5, 0), (-0.5, 0)]
        p = []
        for a, b in pk:
            x = cx + a * h * 0.8
            p.append((x, -math.sqrt(max(0.001, 0.137 ** 2 - x * x)), 0.15 + b * h))
        v, f = F.rura(K4.krzywa(p, 60), 0.0034, 5)
        obiekt("but_r", siatka("but_r", v, f, dr), k)
    return k


def kat_taty(N, moc=120, koc=True, latarnia=(1.42, -1.92, 2.72)):
    """Krzesło, koc, luneta, butelka, ołówki i latarnia na kołku; zwraca (krzesło, luneta, okular, kierunek, światło)."""
    kr, _ = krzeslo(koc=koc)
    lu, ok, d = luneta()
    butelka()
    la, pl, sw = Zp.latarnia(None, latarnia, 0.80, moc)
    Zp.migotaj([pl], sw, -1, N, moc, 0.6, None, 4)
    k = math.degrees(math.atan2(latarnia[1], latarnia[0]))
    a, b = na_scianie(k, latarnia[2] + 0.30, -0.05), Vector(latarnia)
    v, f, u = K3.konar([tuple(a), tuple(a.lerp(b, 0.5) + Vector((0, 0, 0.14))), tuple(b + Vector((0, 0, 0.02)))], [0.06, 0.045, 0.03], 10, 6, 0.1, ziarno=81)
    obiekt("kolek6", K3.siatka_uw("kolek6", v, f, u, K3.m_kora("galaz6", "1E140D", "8A6240", 2.2, 0.0, 0.03)))
    we = F.m_gladki("wegielek6", "14110F", 0.8)
    for i, (x, y, r) in enumerate(((-0.42, -1.20, 20), (-0.30, -1.32, 75), (-1.20, -1.02, 130))):                # węgielki do rysowania
        v, f = F.rura([(-0.09, 0, 0), (0.0, 0.006, 0), (0.09, 0, 0)], [0.020, 0.024, 0.014], 8)
        obiekt("weg6", siatka("weg6", v, f, we), None, (x, y, 0.035), (0, 0, r))
    return kr, lu, ok, d, sw


# ------------------------------------------------------------------ światło w drzewie
def swiatla(N, ksiezyc=1.0, gora=1.0, drzwi=1.0, mgla=0.018, pyl=70, swiat=0.10):
    """Księżyc przez dziurę i otwarty czubek pnia, turkus od drzwi, małe muchomory na ścianach. Latarnia jest w kat_taty."""
    c = na_scianie(OKNO[0], OKNO[1], -0.9)
    R.swiatlo("AREA", tuple(c + Vector((0, 0, 0.5))), (0.6, 0.3, 1.0), 620 * ksiezyc, "9FC2FF", 1.1, nazwa="ksiezyc6").visible_camera = False
    R.swiatlo("AREA", (0.3, 0.2, WYS - 0.6), (0, 0.2, 0), 1500 * gora, "7FA6E8", 2.2, nazwa="czubek6").visible_camera = False
    R.swiatlo("AREA", (0, -PROM - 0.9, 1.0), (0, 0.4, 1.0), 60 * drzwi, "46E6D6", 0.9, nazwa="drzwi6").visible_camera = False
    G = []
    for i, (k, z, h) in enumerate(((38, 3.6, 0.34), (47, 3.42, 0.22), (142, 4.5, 0.36), (152, 4.32, 0.24), (15, 6.4, 0.42), (100, 7.4, 0.40), (92, 7.2, 0.26), (-40, 3.3, 0.30), (-48, 3.1, 0.20), (222, 7.9, 0.40), (60, 9.6, 0.42))):
        p = na_scianie(k, z, 0.02)
        g = K3.grzyb(tuple(p), h, h * 0.62, ("C23A2A", "7A2A6E", "B3242E")[i % 3], "46E6D6", (0, 0), 200 + i, 6, 0.9, 13 if h > 0.28 else 0)
        g["root"].rotation_quaternion = Q(Zo, k + 180) @ Q(Y, 48)
        G.append(g)
    kr = lambda r: ([(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], [tuple(range(48))])
    obiekt("niebo6", siatka("niebo6", *kr(6.0), F.m_swiatlo("niebo6", "2C4C86", 0.55)), None, (0, 0, WYS + 3.0))      # nocne niebo i księżyc w otwartym czubku
    obiekt("ksiez6", siatka("ksiez6", *kr(0.62), F.m_swiatlo("ksiez6", "E8F0FF", 5.0)), None, (0.25, 0.75, WYS + 2.9))
    if mgla:
        R.mgla((0, 0, WYS / 2), (2 * PROM + 0.8, 2 * PROM + 0.8, WYS), mgla, "C9B79A", 0.35)
    if pyl:
        K3.pylki(N, (-2.3, 2.3), (-2.0, 2.3), (0.3, 5.5), pyl, 0.006, "FFD9A0", 1.6, 9, 0.08)
    R.swiat("0B1826", swiat)
    return G


def swiat_za_progiem(brama=False):
    """Skrawek lasu widoczny przez otwarte drzwi: mech, pnie, muchomory, mgła. Ziemia na z = −0,06, las ciągnie się w −Y."""
    stare = set(bpy.data.objects)
    K3.podloze(-7, 7, 0.4, 16, ((-1.6, 1.6, 0.5, 4.6),), 150, 0.10, 0.05)
    for i, (x, y, r) in enumerate(((-2.9, 6.6, 0.95), (3.1, 8.2, 1.1), (-1.5, 13.2, 1.0), (4.9, 14.5, 1.5), (-5.2, 12.0, 1.5))):
        K3.pien(x, y, r, 15, 30 + i, nagi=True)
    for i, (x, y, h, r, za) in enumerate(((-1.25, 3.4, 0.62, 0.36, 26), (1.45, 4.6, 0.85, 0.48, 40), (0.95, 2.1, 0.34, 0.20, 10), (-0.9, 7.8, 1.3, 0.70, 90), (1.6, 11.0, 2.0, 1.0, 160))):
        K3.grzyb((x, y, float(K3._teren(np.array(x), np.array(y)))), h, r, ("C23A2A", "B3242E", "7A2A6E")[i % 3], "46E6D6", (0, 5 * (-1) ** i), 90 + i, 7, 1.0, za)
    R.mgla((0, 9.6, 4), (14, 17.6, 9), 0.045, "8FD8DC", 0.35)
    ob = Q(Zo, 180).to_matrix().to_4x4()
    ob = Matrix.Translation((0, -PROM - 0.15, -0.06)) @ ob
    for o in set(bpy.data.objects) - stare:                                              # las rośnie w +Y: obracamy go i stawiamy za progiem
        if o.parent is None:
            o.matrix_basis = ob @ o.matrix_basis


# ------------------------------------------------------------------ sznur z rysunkami
def sznur(p0, p1, kartki, zwis=0.10, w=0.56, N=0, ziarno=0, kier=0.0):
    """Sznurek z rysunkami na klamerkach: kartki = [(u 0..1, plik)], przód w −Y obrócony o `kier`. Zwraca listę kartek."""
    p0, p1 = Vector(p0), Vector(p1)
    lin = lambda u: p0.lerp(p1, u) + Vector((0, 0, -zwis * 4 * u * (1 - u)))
    obiekt("sznur6", siatka("sznur6", *F.rura([tuple(lin(i / 40)) for i in range(41)], 0.012, 6), F.m_gladki("nitki", "E8DCC4", 0.9)))
    los = np.random.default_rng(900 + ziarno)
    wy = []
    for i, (u, plik) in enumerate(kartki):
        p = lin(u)
        k = pusty("wisi%d" % i, None, p)
        o = kartka(plik, w, zgi=0.05, ziarno=i, nazwa="wisi_%d_%s" % (i, os.path.basename(plik)[:-4]))
        o.parent, o.location = k, (0, 0, -0.030)
        for zn in (1, -1):
            kl = K3.klamerka()
            kl.parent, kl.location, kl.scale = k, (zn * w * 0.36, 0, -0.035), (0.62,) * 3
        a, b, c, f1 = los.uniform(3, 6), los.uniform(1.6, 2.6), los.uniform(0, 6), float(los.normal(0, 3))
        for kl_ in range(-1, N + 3):
            t = (kl_ - 1) / KL
            k.rotation_quaternion = Q(Zo, kier + f1 + a * math.sin(t * b + c)) @ Q(X, 2.2 * math.sin(t * b * 1.3 + c * 2))
            k.keyframe_insert("rotation_quaternion", frame=kl_)
        wy.append((k, o))
    return wy
