# -*- coding: utf-8 -*-
"""Rekwizyty odcinka 5 „My Sword Is Made of the Gate”: miecz z deski, bęben rzadkości nad kowadłem, iskry, kuźnia i kowal,
puste drzewo z małymi drzwiczkami.

Miecz to Picket Fence Sword z gry (pierwszy miecz Wojownika) zrobiony z deski, którą Blocky odgryzł od bramy w odcinku 3.
Kowal w grze jest człowiekiem; w serialu wszyscy są kotami, więc to wielki bury kocur w tym samym stroju: czerwona chusta, gogle, fartuch.
"""
import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import film as F
import kot as C
import plan_pokoj as Z
import rekwizyty3 as K3
import rekwizyty4 as K4
import rezyser as R
from film import gl, hex_, klocek, obiekt, pusty, siatka, superel, szum  # noqa: F401

X, Y, Zo = (1, 0, 0), (0, 1, 0), (0, 0, 1)
Q, KL, rad = K4.Q, R.KL, math.radians
RNG = np.random.default_rng(55)
RZADKOSCI = dict(COMMON="B8C2CC", RARE="4FB3FF", EPIC="C27BFF", LEGENDARY="FFC23D")          # barwy z gry (swiat/kuznia/ustawienia.json)
CZERWIEN = (0.80, 0.045, 0.035)


def wloczka_mat():
    return F.m_tekstura("szalik", "welna", 1.5, CZERWIEN, 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)


def loft(przekroj, zz):
    """Bryła z przekrojów: przekroj(z) → punkty (x, y) przeciwnie do ruchu wskazówek (patrząc z góry), tyle samo na każdej wysokości."""
    pk = [przekroj(z) for z in zz]
    n = len(pk[0])
    v = [(x, y, z) for z, p in zip(zz, pk) for x, y in p]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(zz) - 1) for j in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple((len(zz) - 1) * n + j for j in range(n))]
    return np.array(v), f


def prost(xl, xr, g, r=0.02, n=3):
    """Przekrój deski: od xl do xr, pół grubości g, zaokrąglone rogi."""
    r = max(0.002, min(r, (xr - xl) / 2 * 0.95, g * 0.95))
    wy = []
    for cx, cy, a0 in ((xr - r, r - g, -90), (xr - r, g - r, 0), (xl + r, g - r, 90), (xl + r, r - g, 180)):
        for i in range(n + 1):
            a = rad(a0 + 90 * i / n)
            wy.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return wy


# ------------------------------------------------------------------ miecz z deski
def m_zar5():
    """Żarzące się krawędzie deski prosto z ognia; siłą steruje własność obiektu „zar” 0..1."""
    if "zar5" in F._mat:
        return F._mat["zar5"]
    m, w, l, out = F._wezly("zar5")
    ko, at = w("TexCoord"), w("Attribute", attribute_type="OBJECT", attribute_name="zar")
    sz = w("TexNoise", in_Scale=9.0, in_Detail=7.0, in_Roughness=0.72)
    l(ko, sz, "Object", "Vector")
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.50, (0, 0, 0, 1)
    e[1].position, e[1].color = 0.68, (1, 1, 1, 1)
    l(sz, ra, 0, 0)
    # żar trzyma się krawędzi i kłapnięć, środek deski jest tylko okopcony
    xy, ab = w("SeparateXYZ"), w("Math", operation="ABSOLUTE")
    l(ko, xy, "Object"), l(xy, ab, 0, 0)
    br = w("MapRange", in_1=0.055, in_2=0.165, in_3=0.0, in_4=1.0)
    l(ab, br, 0, 0)
    s1 = w("Math", operation="MULTIPLY")
    l(ra, s1, 0, 0), l(br, s1, 0, 1)
    si = w("Math", operation="MULTIPLY")
    l(s1, si, 0, 0), l(at, si, "Fac", 1)
    em = w("Emission", in_Color=hex_("FF3C08", 1), in_Strength=6.0)
    tr = w("BsdfTransparent")
    mx = w("MixShader")
    l(si, mx, 0, 0), l(tr, mx, 0, 1), l(em, mx, 0, 2)
    l(mx, out)
    F._mat["zar5"] = m
    return m


def m_wegiel(nazwa, moc, prog=0.46):
    """Węgiel z żywym żarem: czarna, matowa skorupa i świecące pęknięcia (z bliska nie może wyglądać jak plastik)."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    ko = w("TexCoord")
    sz = w("TexNoise", in_Scale=13.0, in_Detail=8.0, in_Roughness=0.70)
    l(ko, sz, "Object", "Vector")
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = prog, (0.004, 0.0015, 0.001, 1)
    e[1].position, e[1].color = prog + 0.22, (1.0, 0.30, 0.045, 1)
    x = e.new(prog + 0.08)
    x.color = (0.62, 0.045, 0.004, 1)
    l(sz, ra, 0, 0)
    em = w("Emission", in_Strength=moc)
    l(ra, em, 0, 0)
    ps = w("BsdfPrincipled", in_Roughness=0.85)
    ps.inputs["Base Color"].default_value = (0.012, 0.009, 0.008, 1)
    ad = w("AddShader")
    l(ps, ad, 0, 0), l(em, ad, 0, 1)
    l(ad, out)
    F._mat[nazwa] = m
    return m


def _brzeg(z, zab=0.0):
    """Obrys ostrza: lewa krawędź prosta z ubytkami, prawa z dwoma kłapnięciami Blocky'ego, na górze czubek sztachety."""
    w = 0.185
    xl = -w - 0.006 * math.sin(z * 9) - 0.004 * math.sin(z * 31 + 1)
    xr = w + 0.006 * math.sin(z * 8 + 2) + 0.004 * math.sin(z * 27)
    for zc, r, gl_ in ((0.74, 0.155, 0.105), (1.03, 0.125, 0.085)):                      # kłapnięcia: łuk i ślady pojedynczych zębów
        u = (z - zc) / r
        if abs(u) < 1:
            luk = math.sqrt(1 - u * u)
            xr -= gl_ * luk + 0.013 * luk * abs(math.sin(u * 8.2))
    k = 1.46
    if z > k:                                                                            # czubek ścięty nożem: trochę krzywo
        u = (z - k) / 0.27
        xl = xl + (0.03 - xl) * u
        xr = xr + (0.045 - xr) * u ** 1.12
    return xl, max(xr, xl + 0.012)


def miecz(M, zar=False):
    """Chwyt w (0,0,0), ostrze w +Z do 1.73, płaz patrzy w ±Y. Dla kota 0,8 to miecz prawie jego wzrostu."""
    k = pusty("miecz")
    zz = np.concatenate([np.linspace(0.17, 0.56, 8), np.linspace(0.58, 1.17, 46), np.linspace(1.20, 1.46, 6), np.linspace(1.49, 1.73, 9)])
    gr = lambda z: 0.050 - 0.030 * max(0.0, (z - 1.46) / 0.27) ** 1.4
    v, f = loft(lambda z: prost(*_brzeg(z), gr(z), 0.016), zz)
    v[:, 1] += 0.006 * np.sin(v[:, 2] * 3.1)
    kl = obiekt("miecz_kl", siatka("miecz_kl", v, f, M["deska"]), k)
    K3._gladz(kl, None)
    ob = [kl]
    # świeże drewno w kłapnięciach i na ściętym czubku
    swieze = F.m_tekstura("swieze5", "deski", 0.9, (0.98, 0.74, 0.46), 1.35, (0.5, 1), 0.7, 0.02, roznica=0.0, nasyc=0.9)
    for z0, z1, bok in ((0.60, 0.88, 1), (0.92, 1.14, 1), (1.465, 1.725, 1), (1.465, 1.725, -1)):
        s = np.linspace(z0, z1, 26)
        kr = [(_brzeg(z)[1] if bok > 0 else _brzeg(z)[0]) for z in s]
        g = [gr(z) * 0.86 for z in s]
        n = len(s)
        v = [(x + bok * 0.0025, -a, z) for x, a, z in zip(kr, g, s)] + [(x + bok * 0.0025, a, z) for x, a, z in zip(kr, g, s)]
        f = [((i, i + n, i + n + 1, i + 1) if bok > 0 else (i, i + 1, i + n + 1, i + n)) for i in range(n - 1)]
        obiekt("miecz_sw", siatka("miecz_sw", v, f, swieze), k)
    # pęknięcia wzdłuż słojów
    for x, z0, z1, g in ((-0.07, 0.30, 0.86, 0.0045), (0.03, 0.95, 1.42, 0.0040), (-0.10, 1.10, 1.36, 0.003)):
        s = np.linspace(0, 1, 16)
        for bok in (1, -1):
            pk = [(x + 0.012 * math.sin(a * 9 + x * 40), bok * 0.0500, z0 + (z1 - z0) * a) for a in s]
            v, f = F.rura(pk, g * np.sin(np.pi * np.clip(s, 0.03, 0.97)) + 0.0008, 6)
            obiekt("miecz_pek", siatka("miecz_pek", v, f, M["czern"]), k)
    # jelec: kawałek tej samej deski na dwóch gwoździach
    v, f = klocek(0.66, 0.155, 0.135, 0.022, 4)
    v[:, 2] += 0.012 * np.sin(v[:, 0] * 7)
    je = obiekt("miecz_jelec", siatka("miecz_jelec", v, f, M["deska"]), k, (0.005, 0, 0.135), (0, -3.5, 0))
    ob.append(je)
    st = F.m_tekstura("stal", "metal", 0.9, (0.70, 0.72, 0.78), 1.5, (0.10, 0.45), 0.2, 0.004, metal=1.0, roznica=0.0, nasyc=0.2)
    leb = superel((0.030, 0.012, 0.030), 2.6, 8)
    for x, z in ((-0.12, 0.137), (0.125, 0.128)):
        for bok in (1, -1):
            obiekt("miecz_gw", siatka("miecz_gw", *leb, st), k, (x, bok * 0.080, z))
    # krzywo wbity gwóźdź sterczy z ostrza, jak na ikonie w grze
    v, f = F.rura([(0, 0, 0), (0.004, -0.06, 0.006), (0.020, -0.115, 0.016), (0.045, -0.150, 0.034)], [0.011] * 4, 8)
    obiekt("miecz_gwk", siatka("miecz_gwk", v, f, st), k, (-0.07, -0.045, 0.52))
    obiekt("miecz_gwl", siatka("miecz_gwl", *superel((0.032, 0.012, 0.032), 2.6, 8), st), k, (-0.025, -0.197, 0.556), (32, 0, -40))
    # rękojeść: zwężony koniec deski owinięty czerwoną włóczką babci
    v, f = loft(lambda z: prost(-0.050, 0.050, 0.036, 0.03, 4), np.linspace(-0.27, 0.12, 8))
    obiekt("miecz_rek", siatka("miecz_rek", v, f, M["deska"]), k)
    v, f = superel((0.078, 0.060, 0.062), 3.2, 12)
    obiekt("miecz_gal", siatka("miecz_gal", v, f, M["deska"]), k, (0, 0, -0.30), (0, 6, 0))
    cz = wloczka_mat()
    s = np.linspace(0, 1, 240)
    for z0, z1, n, r, fz in ((-0.225, 0.062, 8.6, 0.0225, 0.0), (0.050, -0.15, 3.2, 0.0205, 1.4)):         # nawój i drugi, luźniejszy na wierzchu
        a = s * n * 2 * math.pi + fz
        dod = 0.012 if r < 0.021 else 0.0
        v, f = F.rura(np.stack([(0.066 + dod) * np.cos(a), (0.052 + dod) * np.sin(a), z0 + (z1 - z0) * s], 1), r, 7)
        obiekt("miecz_owoj", siatka("miecz_owoj", v, f, cz), k)
    for x, y, dl in ((0.075, -0.045, 0.20), (0.055, -0.070, 0.14)):                      # wiszące końce włóczki
        v, f = F.rura([(x * 0.8, y * 0.8, -0.19), (x * 1.25, y * 1.2, -0.23), (x * 1.4, y * 1.3, -0.23 - dl * 0.6), (x * 1.3, y * 1.4, -0.23 - dl)], [0.015, 0.016, 0.015, 0.012], 7)
        obiekt("miecz_kon", siatka("miecz_kon", v, f, cz), k)
    if zar:                                                                              # cienka żarząca się skorupa na ostrzu
        v, f = loft(lambda z: prost(_brzeg(z)[0] - 0.004, _brzeg(z)[1] + 0.004, gr(z) + 0.004, 0.016), zz)
        v[:, 1] += 0.006 * np.sin(v[:, 2] * 3.1)
        o = obiekt("miecz_zar", siatka("miecz_zar", v, f, m_zar5()), k)
        o["zar"] = 1.0
        o.visible_shadow = False
        k["zar"] = o.name
    return k


def zar_klatka(k, kl, u):
    o = bpy.data.objects[k["zar"]]
    o["zar"] = float(max(0.0, u))
    o.keyframe_insert('["zar"]', frame=kl)


# ------------------------------------------------------------------ bęben rzadkości
KOLEJNOSC = ("COMMON", "RARE", "COMMON", "EPIC", "RARE", "COMMON", "EPIC", "LEGENDARY")     # po LEGENDARY przychodzi znowu COMMON


def m_barwa5(nazwa, kolor, moc):
    """Emaliowane pole albo litera: świeci tym mocniej, im bardziej jest na wprost (własność „moc” 0..1)."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    k = hex_(kolor)
    p = w("BsdfPrincipled", in_Base_Color=tuple(k) + (1,), in_Roughness=0.32)
    p.inputs["Coat Weight"].default_value = 0.5
    p.inputs["Emission Color"].default_value = tuple(k) + (1,)
    at = w("Attribute", attribute_type="OBJECT", attribute_name="moc")
    x = w("Math", operation="MULTIPLY", in_1=moc)
    l(at, x, "Fac", 0)
    l(x, p, 0, "Emission Strength")
    l(p, out)
    F._mat[nazwa] = m
    return m


def beben(M, szer=2.5, ra=0.66, wys=2.15):
    """Ośmiokątny bęben na poziomej osi (X), jak w automacie: przód (−Y) zjeżdża w dół. Zero = środek osi.
    beben_klatka(B, kl, kat): pole i stoi na wprost, gdy kat = 45·i. wys = wysokość osi nad podłogą (długość słupów)."""
    k = pusty("beben")
    os_ = pusty("beben_os", k)
    drewno = F.m_tekstura("beben_d", "stol", 0.8, (0.50, 0.30, 0.19), 0.85, (0.25, 0.7), 0.6, 0.02, roznica=0.15)
    bok = 2 * ra * math.tan(rad(22.5))
    pola = []
    for i, n in enumerate(KOLEJNOSC):
        s = pusty("beben_s%d" % i, os_)
        s.rotation_quaternion = Q(X, -45 * i)
        obiekt("beben_dsk", siatka("beben_dsk", *klocek(szer, 0.09, bok * 0.985, 0.02, 3), drewno), s, (0, -ra + 0.045, 0))
        kol = RZADKOSCI[n]
        tlo = obiekt("beben_pole", siatka("beben_pole", *klocek(szer - 0.16, 0.03, bok - 0.085, 0.014, 3), m_barwa5("pole_" + n, C._miesz(kol, "14101C", 0.80), 0.30)), s, (0, -ra - 0.012, 0))
        ram = F.m_gladki("mosiadz5", "C08A35", 0.28, 1.0, szum_sk=12)
        for dz in (1, -1):
            obiekt("beben_ram", siatka("beben_ram", *klocek(szer - 0.10, 0.045, 0.030, 0.010, 2), ram), s, (0, -ra - 0.016, dz * (bok / 2 - 0.028)))
        lit = K4._napis(n, 0.375 if n == "LEGENDARY" else 0.43, 0.020, m_barwa5("lit_" + n, kol, 1.5), s, (0, -ra - 0.040, -0.012), Q(X, 90))
        lit.scale = (1.0 if n != "LEGENDARY" else 0.96, 1.06, 1)
        pola.append((tlo, lit))
        for o in (tlo, lit):
            o["moc"] = 0.0
    zel = M["zelazo"]
    for zn in (1, -1):                                                                   # żelazne obręcze i kołki, o które stuka zapadka
        v, f = F.torus(ra * 1.12, 0.050, 64, 10)
        obiekt("beben_ob", siatka("beben_ob", np.stack([v[:, 1], v[:, 0], v[:, 2]], 1), [tuple(reversed(q)) for q in f], zel), os_, (zn * (szer / 2 + 0.03), 0, 0))
        obiekt("beben_tar", siatka("beben_tar", *_tarcza(ra * 1.08, 0.07), drewno), os_, (zn * (szer / 2 + 0.03), 0, 0))
        for i in range(8):
            a = rad(45 * i + 22.5)
            v, f = F.rura([(0, 0, 0), (zn * 0.10, 0, 0), (zn * 0.11, 0, 0)], [0.028, 0.028, 0.020], 10)
            obiekt("beben_kolek", siatka("beben_kolek", v, f, ram), os_, (zn * (szer / 2 + 0.06), -math.cos(a) * ra * 0.98, math.sin(a) * ra * 0.98))
        v, f = F.rura([(zn * (szer / 2 - 0.1), 0, 0), (zn * (szer / 2 + 0.42), 0, 0)], 0.055, 14)
        obiekt("beben_wal", siatka("beben_wal", v, f, zel), os_)
        # słup z zapadką (skórzany język odginany przez kołki)
        obiekt("beben_slup", siatka("beben_slup", *klocek(0.20, 0.24, wys + 0.75, 0.035, 3), M["belka"]), k, (zn * (szer / 2 + 0.36), 0.02, (0.75 - wys) / 2))
        obiekt("beben_loz", siatka("beben_loz", *superel((0.13, 0.17, 0.17), 3.0, 12), zel), k, (zn * (szer / 2 + 0.36), 0, 0))
    v, f = klocek(szer + 1.05, 0.26, 0.20, 0.035, 3)
    obiekt("beben_bel", siatka("beben_bel", v, f, M["belka"]), k, (0, 0.02, 0.82 + 0.10))
    zap = pusty("beben_zap", k, (szer / 2 + 0.115, -0.05, 0.80))
    v, f = loft(lambda z: prost(-0.045, 0.045, 0.012 + 0.010 * (-z) / 0.3 * 0, 0.008), np.linspace(-0.30, 0.04, 8))
    obiekt("beben_jez", siatka("beben_jez", v, f, F.m_tekstura("skora5", "stol", 1.8, (0.42, 0.20, 0.10), 0.8, (0.4, 0.9), 0.5, 0.01, roznica=0.0)), zap)
    # strzałki pokazujące pole na wprost
    for zn in (1, -1):
        v = np.array([(0, 0, 0.13), (0, 0, -0.13), (-0.20, 0, 0), (0, 0.05, 0.13), (0, 0.05, -0.13), (-0.20, 0.05, 0)], float)
        v[:, 0] *= zn
        f = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
        o = obiekt("beben_strz", siatka("beben_strz", v, f if zn > 0 else [tuple(reversed(q)) for q in f], ram, False), k, (zn * (szer / 2 + 0.19), -ra - 0.10, 0))
        K3._gladz(o, 0.012)
    return dict(k=k, os=os_, pola=pola, zap=zap)


def _tarcza(r, g, n=48):
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
    v = [(-g / 2, r * math.cos(a), r * math.sin(a)) for a in fi] + [(g / 2, r * math.cos(a), r * math.sin(a)) for a in fi]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return np.array(v), f


def beben_klatka(B, kl, kat, blask=1.0):
    """kat rośnie: pola przychodzą z góry na przód w kolejności KOLEJNOSC (45° na pole)."""
    B["os"].rotation_quaternion = Q(X, kat % 360 if False else kat)
    B["os"].keyframe_insert("rotation_quaternion", frame=kl)
    for i, (tlo, lit) in enumerate(B["pola"]):
        d = abs((kat - 45 * i + 180) % 360 - 180)
        u = blask * (1 - gl(d, 6, 40))
        for o in (tlo, lit):
            o["moc"] = float(u)
            o.keyframe_insert('["moc"]', frame=kl)
    f = ((kat + 22.5) % 45) / 45                                                         # język odgina się na kołku i odskakuje
    odg = 26 * max(0.0, (f - 0.55) / 0.45) ** 1.5 - 7 * math.exp(-f * 9) * math.cos(f * 40)
    B["zap"].rotation_quaternion = Q(X, -odg)
    B["zap"].keyframe_insert("rotation_quaternion", frame=kl)


# ------------------------------------------------------------------ iskry
def iskry(N, chwile, poz, ile=60, predk=4.6, kier=(0, -0.25, 1.0), stozek=0.75, r=0.011, moc=60, g=9.0, dno=None, ziarno=0, zycie=(0.25, 0.85)):
    """Snop iskier z miejsca uderzenia: świecące krople lecą po łuku, wydłużone wzdłuż lotu, gasną w locie albo odbijają się raz od podłoża `dno`."""
    q = np.random.default_rng(700 + ziarno)
    mats = [F.m_swiatlo("iskra%d" % i, c, moc * m_) for i, (c, m_) in enumerate((("FFD27A", 1.0), ("FFA030", 0.8), ("FF6A18", 0.6)))]
    me = [siatka("iskra", *superel((1, 1, 1), 2.0, 4), m) for m in mats]
    kier = Vector(kier).normalized()
    for t0 in chwile:
        for i in range(ile):
            o = obiekt("iskra", me[i % 3])
            d = (kier + Vector(q.normal(0, stozek, 3))).normalized()
            v0 = np.array(d) * predk * q.uniform(0.35, 1.35)
            zy, rr = q.uniform(*zycie), r * q.uniform(0.6, 1.5)
            p, v, zg = np.array(poz, float), v0.copy(), False
            for kl in range(0, N + 2):
                t = (kl - 1) / KL - t0
                if t < -1.5 / KL and kl > 1:
                    continue
                u = t / zy
                if t < 0 or u >= 1:
                    o.scale = (0, 0, 0)
                    o.location = poz if t < 0 else tuple(p)
                    F.nagraj(o, kl, sk=True)
                    if u >= 1:
                        break
                    continue
                if t > 0:
                    for _ in range(2):
                        dt = 0.5 / KL
                        v = v * (1 - 1.3 * dt) + np.array([0, 0, -g * dt])
                        p = p + v * dt
                        if dno is not None and p[2] < dno and not zg:
                            p[2], v, zg = dno, v * np.array([0.6, 0.6, -0.42]), True
                dl = max(1.0, min(6.0, float(np.linalg.norm(v)) * 0.9))
                s = rr * (1 - u) ** 0.5
                o.location, o.scale = tuple(p), (s, s, s * dl)
                o.rotation_quaternion = Vector(Zo).rotation_difference(Vector(v))
                F.nagraj(o, kl, sk=True)
            F.schodkowo(o, "scale")


# ------------------------------------------------------------------ kowal: wielki bury kocur
C.PALETY.setdefault("kowal", dict(futro="4B3F3C", ciemny="211A19", jasny="B9A596", brzuch="75645B", ucho="8E5E58", nos="4A2B2A", oko="E8B23A", oko2="5E3308"))


def _stroj_kowal(K, G):
    """Chusta z węzłem, gogle na czole, koszula z podwiniętymi rękawami, skórzany fartuch z kieszenią i grube rękawice."""
    B, im = K["B"], K["imie"]
    (vt, ft), (vb, fb) = K["tulow_siatki"]
    kos = F.m_tekstura("koszula_k", "len", 1.5, (0.26, 0.32, 0.46), 1.25, (0.6, 1), 0.7, 0.02, roznica=0.0, nasyc=0.2)
    spo = F.m_tekstura("spodnie_k", "len", 1.9, (0.12, 0.11, 0.15), 1.2, (0.6, 1), 0.6, 0.02, roznica=0.0, nasyc=0.2)
    sko = F.m_tekstura("fartuch", "stol", 0.55, (0.36, 0.17, 0.09), 0.95, (0.45, 0.95), 0.55, 0.02, roznica=0.0, nasyc=0.9)
    skc = F.m_tekstura("fartuch_c", "stol", 0.9, (0.17, 0.09, 0.055), 0.8, (0.45, 0.95), 0.6, 0.02, roznica=0.0, nasyc=0.8)
    mos = F.m_gladki("mosiadz5", "C08A35", 0.28, 1.0, szum_sk=12)
    obiekt(im + "_koszula", siatka("koszula_k", C._powieksz(vt, 0.045), ft, kos), B["tulow"], (0, 0, 0.44))
    obiekt(im + "_spodnie", siatka("spodnie_k", C._powieksz(vb, 0.03), fb, spo), B["biodra"])
    # fartuch: blacha na piersi, pas i dół rozchodzący się na nogach
    plat = lambda w0, w1, z0, z1, r, y, n=18, m=14: _plat(w0, w1, z0, z1, r, y, n, m)
    obiekt(im + "_fart_g", siatka("fartuch_g", *plat(0.44, 0.50, 0.90, 0.02, 0.62, -0.515), sko), B["tulow"])
    obiekt(im + "_fart_d", siatka("fartuch_d", *plat(0.60, 0.66, 0.10, -0.62, 0.72, -0.535), sko), B["biodra"])
    obiekt(im + "_kieszen", siatka("kieszen_k", *plat(0.24, 0.25, 0.44, 0.16, 0.62, -0.548, 10, 8), skc), B["tulow"])
    v, f = F.torus(0.63, 0.050, 60, 10, (1.0, 1.0))
    v = np.stack([v[:, 0], v[:, 2] * 0.80, v[:, 1] * 1.7], 1)
    obiekt(im + "_pas", siatka("pas_k", v, [tuple(reversed(q)) for q in f], skc), B["biodra"], (0, 0, 0.13))
    obiekt(im + "_klamra", siatka("klamra_k", *klocek(0.20, 0.05, 0.17, 0.02, 3), mos), B["biodra"], (0, -0.565, 0.13))
    for zn in (1, -1):                                                                   # szelki od fartucha za kark
        pk = [(zn * 0.36, -0.545, 0.84), (zn * 0.35, -0.50, 0.98), (zn * 0.30, -0.30, 1.06), (zn * 0.22, 0.05, 1.08), (zn * 0.16, 0.36, 1.00)]
        v, f = F.rura(K4.krzywa(pk, 18), 0.040, 8)
        obiekt(im + "_szelka", siatka("szelka_k", v, f, skc), B["tulow"])
        obiekt(im + "_guz", siatka("guz_k", *superel((0.045, 0.025, 0.045), 2.4, 10), mos), B["tulow"], (zn * 0.36, -0.575, 0.82))
    for s in "LP":
        v, f = superel((0.275, 0.275, 0.26), 3.0, 14)
        obiekt(im + "_rekaw", siatka("rekaw_k", v, f, kos), B["ramie" + s], (0, 0, -0.12))
        v, f = F.torus(0.235, 0.055, 36, 10)
        obiekt(im + "_podwin", siatka("podwin_k", np.stack([v[:, 0], v[:, 2], v[:, 1]], 1), f, kos), B["ramie" + s], (0, 0, -0.34))
        v, f = superel((0.262, 0.272, 0.24), 3.0, 14)
        obiekt(im + "_nogawka", siatka("nogawka_k", v, f, spo), B["udo" + s], (0, 0, -0.16))
        rekawica(B["dlon" + s], im, 1 if s == "L" else -1, sko, skc)
    # broda: gęsta kryza z długiego włosa pod pyszczkiem i po bokach głowy
    H = B["glowa"]
    ci, fu = K4.lin("1C1514"), K4.lin("3A2D29")
    kb = lambda p: ci + (fu - ci) * np.clip(np.sin(p[:, 0] * 23 + p[:, 2] * 5) * 0.5 + 0.5, 0, 1)[:, None] * 0.7
    vm, fm = superel((0.40, 0.17, 0.17), 2.4, 14)
    usta = lambda q: ~((np.abs(q[:, 0]) < 0.25) & (q[:, 1] < 0.06) & (q[:, 2] > -0.06))        # przed wargami włos nie rośnie, inaczej broda zasłania usta przy mówieniu
    F.futro(im + "_brodaK", vm, fm, B["szczeka"], kb, 0.34, G * 0.95, (0, -0.10, -1.0), usta, (0, -0.16, -0.20), gr=0.0085, kladz=0.80, rozrzut=0.20)
    for zn in (1, -1):
        vm, fm = superel((0.13, 0.30, 0.22), 2.4, 12)
        F.futro(im + "_bokobrod", vm, fm, H, kb, 0.24, G * 0.85, (zn * 0.35, -0.10, -1.0), None, (zn * (C.GW - 0.02), -0.40, 0.33), gr=0.0080, kladz=0.72, rozrzut=0.20)
    # chusta na czole i gogle
    cz = F.m_tekstura("chusta_k", "len", 1.6, (0.74, 0.055, 0.045), 1.3, (0.6, 1), 0.7, 0.02, roznica=0.0, nasyc=0.15)
    zb = C.GH + 0.72
    zz = np.linspace(-0.13, 0.13, 7)
    n = 72
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
    p = 4.6
    v, f = [], []
    for j, z in enumerate(zz):
        wyb = 0.075 + 0.035 * math.cos(z / 0.13 * math.pi / 2)
        for a in fi:
            c, s = math.cos(a), math.sin(a)
            r = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
            fa = 1 + 0.010 * math.sin(a * 13 + z * 20)
            v.append((c * r * (C.GW + wyb) * fa, s * r * (C.GD + wyb) * fa, z + 0.02 * math.sin(a * 2 + 1)))
    for j in range(len(zz) - 1):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    ob = obiekt(im + "_chusta", siatka("chusta_k", v, f, cz), H, (0, 0, zb - 0.27), (5, 0, 0))
    so = ob.modifiers.new("gr", "SOLIDIFY")
    so.thickness = 0.03
    obiekt(im + "_wezel", siatka("wezel_k", *superel((0.13, 0.10, 0.10), 2.4, 12), cz), H, (0.10, C.GD + 0.12, zb - 0.24))
    for dx, k2 in ((0.02, 16), (0.22, -20)):
        v, f = superel((0.075, 0.022, 0.24), 2.6, 10)
        obiekt(im + "_ogonch", siatka("ogon_k", v, f, cz), H, (dx + 0.02, C.GD + 0.15, zb - 0.50), (8, k2, 0))
    szk = F.m_gladki("szklo_k", "39C6D6", 0.06, polysk=1.0, swieci=0.25)
    for zn in (1, -1):
        v, f = F.torus(0.185, 0.050, 40, 12)
        obiekt(im + "_gogle", siatka("gogle_k", v, f, mos), H, (zn * 0.225, -C.GD - 0.125, zb - 0.20), (6, 0, 0))
        obiekt(im + "_szklo", siatka("szklo_k", *superel((0.175, 0.055, 0.175), 2.0, 16), szk), H, (zn * 0.225, -C.GD - 0.115, zb - 0.20), (6, 0, 0))
    obiekt(im + "_mostekG", siatka("mostek_k", *klocek(0.12, 0.05, 0.06, 0.015, 2), mos), H, (0, -C.GD - 0.135, zb - 0.20))


def _plat(w0, w1, z0, z1, r, y, n=18, m=14, gr=0.035):
    """Skórzana płachta wygięta na brzuchu: szerokość od w0 (góra) do w1 (dół), od z0 do z1, promień zakrzywienia r, przód w −Y."""
    v, f = [], []
    for w, dy in ((1, 0.0), (-1, gr)):
        for j in range(m + 1):
            u = j / m
            sz = (w0 + (w1 - w0) * u) * (0.5 + 0.5 * min(1.0, 6 * u) ** 0.5 if u < 1 / 6 else 1.0)
            for i in range(n + 1):
                x = sz * (2 * i / n - 1)
                yy = y + 0.16 * (x / r) ** 2 * abs(x / r) ** 0.6 + dy + 0.012 * math.sin(x * 9 + u * 5)
                v.append((x, yy, z0 + (z1 - z0) * u))
    k = (n + 1) * (m + 1)
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i
            f.append((a, a + n + 1, a + n + 2, a + 1))
            f.append((k + a, k + a + 1, k + a + n + 2, k + a + n + 1))
    for i in range(n):
        f.append((i, i + 1, k + i + 1, k + i))
        b = m * (n + 1) + i
        f.append((b, k + b, k + b + 1, b + 1))
    for j in range(m):
        a, b = j * (n + 1), j * (n + 1) + n
        f.append((a, k + a, k + a + n + 1, a + n + 1))
        f.append((b, b + n + 1, k + b + n + 1, k + b))
    return np.array(v), f


def rekawica(d, im, zn, sko, skc, sk=1.0):
    """Gruba rękawica na łapie: dłoń, trzy palce i kciuk jadą na tych samych kościach co futro, które chowamy."""
    for o in d.children_recursive:
        if o.type != "EMPTY":
            o.hide_render = True
    obiekt(im + "_rekw", siatka("rekw", *superel((0.255 * sk, 0.24 * sk, 0.235 * sk), 3.0, 16), sko), d, (0, 0, -0.09 * sk))
    v, f = F.torus(0.225 * sk, 0.052 * sk, 40, 10)
    obiekt(im + "_mankiet", siatka("mankiet_k", np.stack([v[:, 0], v[:, 2], v[:, 1] * 1.7], 1), f, skc), d, (0, 0, 0.12 * sk))
    for o in d.children:
        if o.type == "EMPTY":
            kc = "kciuk" in o.name
            r = (0.092, 0.108, 0.125) if kc else (0.095, 0.115, 0.135)
            obiekt(im + "_rekp", siatka("rekp", *superel(tuple(a * sk for a in r), 2.6, 12), sko), o, (0, 0, -0.045 * sk))
    return d


def kowal(gest=1.2, sk=1.32):
    return K4.kot_ze_strojem("kowal", "kowal", sk, _stroj_kowal, gest)


# ------------------------------------------------------------------ kuźnia
def mat5():
    M = Z.mat()
    M["mur"] = F.m_tekstura("mur5", "mur2", 0.36, (0.62, 0.52, 0.47), 0.80, (0.5, 1), 0.9, 0.06, roznica=0.25, nasyc=0.6)
    M["klepisko"] = F.m_tekstura("klep5", "mur2", 0.50, (0.44, 0.38, 0.35), 0.70, (0.45, 1), 0.8, 0.04, roznica=0.25, nasyc=0.5)
    M["deska"] = F.m_tekstura("deska", "deski", 0.40, (0.62, 0.48, 0.40), 0.85, (0.35, 0.9), 0.9, 0.04, mokro=0.10, roznica=0.22, nasyc=0.8)
    M["stal"] = F.m_tekstura("stal5", "metal", 0.6, (0.34, 0.35, 0.40), 1.1, (0.36, 0.78), 0.45, 0.012, metal=0.92, roznica=0.10, nasyc=0.4)
    return M


def kowadlo(M, poz=(0, 0, 0), kier=0):
    """Kowadło na pniaku; blat na z = 1.0 (nad miejscem `poz`), róg w +X."""
    k = pusty("kowadlo", None, poz)
    k.rotation_quaternion = Q(Zo, kier)
    v, f = F.obrotowa([(0.0, 0.0), (0.47, 0.0), (0.45, 0.06), (0.42, 0.30), (0.43, 0.52), (0.40, 0.555), (0.0, 0.56)], 48,
                      lambda fi, r, z: 1 + 0.035 * math.sin(fi * 7 + 1) + 0.02 * math.sin(fi * 17) if r > 0.1 else 1.0)
    obiekt("pniak", K3.siatka_uw("pniak", v, f, np.stack([np.arctan2(v[:, 1], v[:, 0]) * 0.4, v[:, 2]], 1) if False else v, K3.m_kora("kora5", "1E140E", "6A4630", 1.0, 0.0, 0.05)), k)
    for z in (0.10, 0.44):
        v, f = F.torus(0.445, 0.020, 48, 8)
        obiekt("obrecz5", siatka("obrecz5", np.stack([v[:, 0], v[:, 2], v[:, 1] * 2.0], 1), f, M["zelazo"]), k, (0, 0, z))
    st = M["stal"]
    wx = lambda z: float(np.interp(z, (0, 0.08, 0.16, 0.24, 0.31, 0.44), (0.36, 0.34, 0.20, 0.20, 0.42, 0.46)))
    wy = lambda z: float(np.interp(z, (0, 0.08, 0.16, 0.24, 0.31, 0.44), (0.24, 0.22, 0.14, 0.14, 0.185, 0.19)))
    v, f = loft(lambda z: prost(-wx(z), wx(z), wy(z), 0.035, 4), np.array([0, 0.02, 0.05, 0.09, 0.13, 0.17, 0.21, 0.25, 0.29, 0.33, 0.40, 0.43, 0.44]))
    o = obiekt("kow_cialo", siatka("kow_cialo", v, f, st), k, (0, 0, 0.56))
    K3._gladz(o, 0.012)
    s = np.linspace(0, 1, 12)
    v, f = F.rura(np.stack([0.40 + 0.56 * s, 0 * s, 0.355 + 0.05 * s ** 2 - 0.02 * s], 1), 0.125 * (1 - s ** 1.7 * 0.94), 18)
    obiekt("kow_rog", siatka("kow_rog", v, f, st), k, (0, 0, 0.56))
    return k


def palenisko(M, poz=(-2.35, 2.2, 0), zar_moc=1.0, plom=1.0):
    """Murowane palenisko z okapem: łoże żaru na z = 0.95, płomienie, światło. Zwraca (płomienie, światło, żar)."""
    k = pusty("palenisko", None, poz)
    for j, z in enumerate(np.arange(0.16, 0.95, 0.31)):
        for bok, os_x in ((-1, False), (1, False), (0, True)):
            dl = 1.95 if os_x else 1.3
            x = -dl / 2 + (0.18 if j % 2 else 0)
            while x < dl / 2 - 0.04:
                w = min(float(RNG.choice([0.36, 0.46, 0.58])), dl / 2 - x)
                v, f = klocek(w - 0.022, 0.30, 0.29, 0.05, 3)
                if os_x:
                    obiekt("pal_k", siatka("pal_k", v, f, M["mur"]), k, (x + w / 2, -0.62, z), tuple(RNG.normal(0, 0.8, 3)))
                else:
                    obiekt("pal_k", siatka("pal_k", v[:, [1, 0, 2]] * np.array([1, 1, 1]), [tuple(reversed(q)) for q in f], M["mur"]), k, (bok * 0.86, x + w / 2, z), tuple(RNG.normal(0, 0.8, 3)))
                x += w
    obiekt("pal_blat", siatka("pal_blat", *klocek(2.10, 1.60, 0.14, 0.03, 3), M["mur"]), k, (0, 0.05, 0.98))
    obiekt("pal_dol", siatka("pal_dol", *klocek(1.45, 1.05, 0.03, 0.01, 2), M["czern"]), k, (0, 0.05, 1.05))
    for x, y, w, g in ((0, -0.60, 1.75, 0.20), (0, 0.70, 1.75, 0.20), (-0.86, 0.05, 0.20, 1.35), (0.86, 0.05, 0.20, 1.35)):
        obiekt("pal_rant", siatka("pal_rant", *klocek(w, g, 0.20, 0.04, 3), M["mur"]), k, (x, y, 1.12))
    zar = [m_wegiel("zar5a", 26 * zar_moc, 0.44), m_wegiel("zar5b", 38 * zar_moc, 0.40), m_wegiel("wegiel5", 20 * zar_moc, 0.56)]
    for i in range(150):
        r = RNG.uniform(0.045, 0.10)
        v, f = K3.glaz((r, r * RNG.uniform(0.7, 1), r * RNG.uniform(0.7, 1)), 3.0, 14, i)
        obiekt("wegiel", siatka("wegiel", v, f, zar[i % 3], False), k, (RNG.uniform(-0.62, 0.62), 0.05 + RNG.uniform(-0.42, 0.42), 1.08 + RNG.uniform(0, 0.07)), tuple(RNG.uniform(0, 360, 3)))
    pl = [Z.plomien(k, (dx, 0.08 + dy, 1.09), s, 0.55 * plom, i, wy, r) for i, (dx, dy, s, wy, r) in enumerate(
        ((0.02, 0.10, 0.62, 1.15, 0.17), (-0.27, 0.16, 0.44, 1.05, 0.18), (0.29, 0.14, 0.50, 1.10, 0.16), (0.14, -0.10, 0.30, 1.0, 0.18), (-0.13, -0.08, 0.34, 1.1, 0.15), (0.47, 0.22, 0.30, 1.0, 0.17), (-0.46, 0.05, 0.26, 0.9, 0.18)))]
    # okap: ścięta piramida z blachy na dwóch wspornikach
    v, f = loft(lambda z: prost(-1.05 + 0.62 * z / 1.5, 1.05 - 0.62 * z / 1.5, 0.80 - 0.44 * z / 1.5, 0.03, 3), np.linspace(0, 1.5, 7))
    obiekt("okap", siatka("okap", v, f[:-2], M["zelazo"]), k, (0, 0.12, 2.55))
    obiekt("okap_o", siatka("okap_o", *klocek(2.2, 1.70, 0.12, 0.03, 2), M["zelazo"]), k, (0, 0.12, 2.52)).hide_render = True
    for x in (-1.0, 1.0):
        obiekt("okap_w", siatka("okap_w", *klocek(0.09, 0.09, 1.45, 0.02, 2), M["zelazo"]), k, (x, -0.60, 1.85))
    obiekt("komin5", siatka("komin5", *klocek(0.80, 0.70, 2.4, 0.05, 2), M["mur"]), k, (0, 0.14, 5.1))
    sw = R.swiatlo("POINT", (poz[0] + 0.1, poz[1] - 0.25, poz[2] + 1.75), moc=420, kolor="FF9A4A", rozm=0.40, nazwa="ogien")
    return pl, sw


def kuznia(M, x=4.4, y1=3.3, y0=-6.5, h=5.2, kow=(0.35, 0.35), swit=True, zar_moc=1.0, plom=1.0):
    """Kuźnia o świcie: mur w y = +3.3, palenisko po lewej, kowadło na środku, po prawej okno z szarym świtem, narzędzia na drągu.
    Zwraca (płomienie, światło ognia)."""
    k = pusty("kuznia")
    for j, z in enumerate(np.arange(0.24, h, 0.48)):
        xx = -x - (0.35 if j % 2 else 0)
        while xx < x:
            w = float(RNG.choice([0.62, 0.8, 1.0, 1.15]))
            if not (1.55 < xx + w / 2 < 3.35 and 1.75 < z < 3.55):                       # otwór okna
                v, f = klocek(w - 0.03, 0.42 + float(RNG.uniform(-0.03, 0.05)), 0.455, 0.07, 3)
                obiekt("mur5", siatka("mur5", v, f, M["mur"]), k, (xx + w / 2, y1 + 0.2, z), tuple(RNG.normal(0, 0.7, 3)))
            xx += w
    zap = F.m_gladki("zaprawa5", "1A1412", 0.95, szum_sk=6)
    for x0, x1, z0, z1 in ((-x - 0.6, 1.42, 0, h + 0.5), (3.46, x + 0.6, 0, h + 0.5), (1.42, 3.46, 0, 1.70), (1.42, 3.46, 3.62, h + 0.5)):
        obiekt("zaprawa5", siatka("zaprawa5", *klocek(x1 - x0, 0.26, z1 - z0, 0.01, 1), zap), k, ((x0 + x1) / 2, y1 + 0.24, (z0 + z1) / 2))
    for zn in (-1, 1):
        obiekt("sc5", siatka("sc5", *klocek(0.3, y1 - y0, h, 0.02, 1), M["mur"]), k, (zn * (x + 0.15), (y0 + y1) / 2, h / 2))
    for i, yy in enumerate(np.arange(y0, y1 + 0.3, 0.80)):                                 # klepisko z płaskich kamieni
        xx = -x - (0.4 if i % 2 else 0)
        while xx < x:
            w = float(RNG.choice([0.7, 0.9, 1.15]))
            v, f = klocek(w - 0.035, 0.765, 0.16, 0.045, 3)
            obiekt("klep", siatka("klep", v, f, M["klepisko"]), k, (xx + w / 2, yy, -0.085 + float(RNG.normal(0, 0.008))), tuple(RNG.normal(0, 0.5, 3)))
            xx += w
    for by in np.arange(y0 + 0.8, y1 + 0.2, 1.55):
        obiekt("belka5", siatka("belka5", *klocek(2 * x + 0.4, 0.34, 0.36, 0.05, 2), M["belka"]), k, (0, by, h - 0.12), (0, float(RNG.normal(0, 0.6)), 0))
    obiekt("dach5", siatka("dach5", *klocek(2 * x + 0.6, y1 - y0 + 0.4, 0.2, 0.02, 1), M["belka"]), k, (0, (y0 + y1) / 2, h + 0.16))
    for sx in (-x + 0.14, 1.32, x - 0.14):
        obiekt("slup5", siatka("slup5", *klocek(0.30, 0.26, h, 0.04, 2), M["belka"]), k, (sx, y1 - 0.08, h / 2))
    # okno: krata i świt
    for ox in (1.9, 2.45, 3.0):
        v, f = F.rura([(ox, y1 + 0.18, 1.55), (ox, y1 + 0.18, 3.65)], 0.035, 10)
        obiekt("krata", siatka("krata", v, f, M["zelazo"]), k)
    obiekt("parapet", siatka("parapet", *klocek(2.1, 0.62, 0.16, 0.04, 3), M["belka"]), k, (2.45, y1 + 0.05, 1.62))
    obiekt("nadpr", siatka("nadpr", *klocek(2.3, 0.50, 0.24, 0.04, 3), M["belka"]), k, (2.45, y1 + 0.10, 3.66))
    if swit:
        obiekt("niebo5", siatka("niebo5", [(-6, 0, -1), (12, 0, -1), (12, 0, 9), (-6, 0, 9)], [(0, 1, 2, 3)], F.m_swiatlo("swit5", "8FA9D6", 0.85)), k, (0, y1 + 3.2, 0))
        R.swiatlo("AREA", (3.3, y1 + 1.8, 4.4), (0.3, -0.6, 0.6), 520, "A9C3FF", 1.7, nazwa="swit")
    # drąg z narzędziami
    v, f = F.rura([(-0.9, y1 - 0.18, 2.95), (1.15, y1 - 0.18, 2.95)], 0.035, 10)
    obiekt("drag5", siatka("drag5", v, f, M["zelazo"]), k)
    for i, (tx, rodz) in enumerate(((-0.72, "cegi"), (-0.36, "mlot"), (0.0, "podkowa"), (0.36, "cegi"), (0.72, "podkowa"), (1.0, "mlot"))):
        _narzedzie(M, k, (tx, y1 - 0.22, 2.95), rodz, float(RNG.uniform(-4, 4)))
    miara_smoka(M, k, (1.32, y1 - 0.26, 2.75))
    # beczka z wodą do hartowania
    v, f = F.obrotowa([(0.0, 0.03), (0.40, 0.03), (0.42, 0.0), (0.50, 0.35), (0.53, 0.55), (0.50, 0.78), (0.44, 1.10), (0.40, 1.10), (0.40, 0.95), (0.0, 0.95)], 44, lambda fi, r, z: 1 + 0.012 * abs(math.sin(fi * 9)))
    b = pusty("beczka5", k, (2.55, 1.9, 0))
    obiekt("beczka5", siatka("beczka5", v, f, M["belka"]), b)
    obiekt("woda5", siatka("woda5", *_krag(0.40), F.m_gladki("woda5", "0B1218", 0.04, polysk=1.0)), b, (0, 0, 0.98))
    for z in (0.22, 0.86):
        v, f = F.torus(0.50 if z < 0.5 else 0.515, 0.020, 44, 8)
        obiekt("obr5", siatka("obr5", np.stack([v[:, 0], v[:, 2], v[:, 1] * 2.2], 1), f, M["zelazo"]), b, (0, 0, z))
    kowadlo(M, (kow[0], kow[1], 0))
    miech(M, k, (-3.75, 1.35, 0))
    pl, sw = palenisko(M, zar_moc=zar_moc, plom=plom)                                         # kamera w środku ognia: słabszy żar
    R.mgla((0, -1.5, 2.6), (9, 10, 5.2), 0.020, "C9A88A", 0.35)
    R.swiat("0C0F1A", 0.35)
    return pl, sw


def _krag(r, n=48):
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return [(r * math.cos(a), r * math.sin(a), 0) for a in fi], [tuple(range(n))]


def _narzedzie(M, rodzic, poz, rodz, kat):
    k = pusty("narz5", rodzic, poz)
    k.rotation_quaternion = Q(Y, kat)
    st, dr = M["stal"], M["mebel"]
    if rodz == "cegi":
        for zn in (1, -1):
            v, f = F.rura(K4.krzywa([(zn * 0.07, 0, 0.02), (zn * 0.075, 0, -0.40), (-zn * 0.02, 0, -0.66), (-zn * 0.10, 0, -0.80), (-zn * 0.02, 0, -0.95)], 16), 0.024, 8)
            obiekt("cegi", siatka("cegi", v, f, st), k, (0, zn * 0.014, 0))
        obiekt("cegi_n", siatka("cegi_n", *superel((0.04, 0.045, 0.04), 2.2, 8), st), k, (0, 0, -0.63))
    elif rodz == "mlot":
        v, f = F.rura([(0, 0, 0.02), (0, 0, -0.70)], 0.030, 10)
        obiekt("ml_t", siatka("ml_t", v, f, dr), k)
        obiekt("ml_o", siatka("ml_o", *klocek(0.34, 0.14, 0.16, 0.025, 3), st), k, (0, 0, -0.02))
    else:
        fi = np.linspace(-0.25 * math.pi, 1.25 * math.pi, 24)
        v, f = F.rura(np.stack([0.17 * np.cos(fi), 0 * fi, 0.20 * np.sin(fi) - 0.24], 1), 0.030, 8)
        v[:, 1] *= 0.6
        obiekt("podk", siatka("podk", v, f, st), k)


def miara_smoka(M, rodzic, poz):
    """Stara miara na zbroję: skórzany pasek z nacięciami, na końcu pazur smoka (ślad na później)."""
    k = pusty("miara5", rodzic, poz)
    sk = F.m_tekstura("fartuch_c", "stol", 0.9, (0.17, 0.09, 0.055), 0.8, (0.45, 0.95), 0.6, 0.02, roznica=0.0, nasyc=0.8)
    zz = np.linspace(-1.25, 0.05, 18)
    v, f = loft(lambda z: prost(-0.055 + 0.03 * math.sin(z * 3), 0.055 + 0.03 * math.sin(z * 3), 0.012, 0.006), zz)
    obiekt("miara_p", siatka("miara_p", v, f, sk), k)
    kr = F.m_gladki("kreska5", "E9D9B4", 0.7)
    for i in range(9):
        z = -0.10 - 0.125 * i
        obiekt("miara_k", siatka("miara_k", *klocek(0.06 if i % 3 else 0.095, 0.006, 0.010, 0.002, 1), kr), k, (0.03 * math.sin(z * 3), -0.016, z))
    v, f = K4.kolec(0.30, 0.062, 0.55, 12)
    obiekt("pazur5", siatka("pazur5", v, f, F.m_gladki("pazur5", "E8DCC0", 0.28, polysk=0.5, sss=0.2)), k, (0.03 * math.sin(-3.7), 0.0, -1.22), (180, 0, 40))
    return k


def miech(M, rodzic, poz):
    """Miech kowalski przy palenisku: dwie deski i skórzane fałdy."""
    k = pusty("miech5", rodzic, poz)
    k.rotation_quaternion = Q(Zo, 28)
    sk = F.m_tekstura("fartuch", "stol", 0.55, (0.36, 0.17, 0.09), 0.95, (0.45, 0.95), 0.55, 0.02, roznica=0.0, nasyc=0.9)
    obrys = lambda u: 0.42 * math.sin(min(1.0, u * 1.35) * math.pi / 2) ** 0.8 * (1 if u < 0.85 else 1 - (u - 0.85) * 1.2) + 0.05
    for zn, z in ((1, 1.52), (-1, 0.92)):
        s = np.linspace(0, 1, 22)
        v, f = [], []
        for g in (0.035, -0.035):
            v += [(1.0 - 1.5 * a, zn2 * obrys(a), z + g + zn * 0.05 * a) for zn2 in (1, -1) for a in s]
        n = len(s)
        for a in range(n - 1):
            f += [(a, n + a, n + a + 1, a + 1), (2 * n + a, 2 * n + a + 1, 3 * n + a + 1, 3 * n + a), (a, a + 1, 2 * n + a + 1, 2 * n + a), (n + a, 3 * n + a, 3 * n + a + 1, n + a + 1)]
        f.append((n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1))
        obiekt("miech_d", siatka("miech_d", v, f, M["belka"]), k)
    for i in range(5):
        z, w = 1.0 + 0.11 * i, 1.03 if i % 2 else 0.92
        s = np.linspace(0.04, 1, 20)
        pk = [(1.0 - 1.5 * a, obrys(a) * w, z) for a in s] + [(1.0 - 1.5 * a, -obrys(a) * w, z) for a in s[::-1]]
        v, f = F.rura(pk, 0.050, 7)
        obiekt("miech_f", siatka("miech_f", v, f, sk), k)
    v, f = F.rura([(0.98, 0, 1.22), (1.45, 0, 1.16)], [0.09, 0.045], 12)
    obiekt("miech_r", siatka("miech_r", v, f, M["zelazo"]), k)
    for x, y in ((0.55, 0.33), (0.55, -0.33), (-0.35, 0.33), (-0.35, -0.33)):
        obiekt("miech_n", siatka("miech_n", *klocek(0.11, 0.11, 0.92, 0.02, 2), M["belka"]), k, (x, y, 0.46))
    return k


# ------------------------------------------------------------------ puste drzewo z drzwiczkami
def drzewo_drzwi(poz=(0, 0, 0), kier=0, ziarno=77, r=1.55, M=None):
    """Stare drzewo z drzwiczkami dla kota (otwór 0,96 × 1,42) i okienkiem z zasłonką z kołdry Crycketa. Przód w −Y.
    Zwraca dict: drzwi (zawias; + = otwiera się na zewnątrz), swiatlo, szpara (ciepła płyta za drzwiami)."""
    M = M or mat5()
    k = pusty("drzewo5", None, poz)
    k.rotation_quaternion = Q(Zo, kier)
    p = K3.pien(0, 0, r, 15.0, ziarno, K3.m_kora("pien5", "120C0A", "5A4238", 0.42, 0.55, 0.22), 6, True, 0.0)
    p.parent = k
    yy = -r * 1.42                                                                       # lico drzwi: tuż przed korą u podstawy
    W, H = 0.98, 1.44
    # wnęka: ciepłe światło w środku, widać je w szparze i w okienku
    cie = F.m_swiatlo("cieplo5", "FFB45A", 5.0)
    fi = np.linspace(0, math.pi, 24)
    pl = obiekt("wneka5", siatka("wneka5", [(0.50, 0, 0.0)] + [(0.50 * math.cos(a), 0, 0.98 + 0.50 * math.sin(a)) for a in fi] + [(-0.50, 0, 0.0)], [tuple(range(26))], cie), k, (0, yy + 0.16, 0.04))
    # ościeżnica z powyginanych konarów i próg
    kora = K3.m_kora("oscie5", "1B120D", "7A5438", 1.0, 0.25, 0.06)
    luk = [(-W / 2 - 0.10, 0, -0.10), (-W / 2 - 0.13, 0, 0.50), (-W / 2 - 0.07, 0, 1.02), (-0.28, 0, H + 0.05), (0.05, 0, H + 0.17), (0.34, 0, H + 0.02), (W / 2 + 0.08, 0, 1.00), (W / 2 + 0.13, 0, 0.46), (W / 2 + 0.09, 0, -0.10)]
    v, f, uw = K3.konar(luk, [0.17, 0.15, 0.13, 0.12, 0.13, 0.12, 0.13, 0.15, 0.18], 14, 6, 0.10, ziarno=3)
    obiekt("oscie5", K3.siatka_uw("oscie5", v, f, uw, kora), k, (0, yy + 0.05, 0))
    # fałda kory obrasta ościeżnicę (tylny, grubszy łuk), a dwa korzenie rozchodzą się od progu
    luk2 = [(-1.12, 0, -0.15), (-1.02, 0.02, 0.55), (-0.88, 0.08, 1.15), (-0.48, 0.16, 1.72), (0.06, 0.20, 1.90), (0.56, 0.16, 1.70), (0.92, 0.08, 1.12), (1.04, 0.02, 0.50), (1.16, 0, -0.15)]
    v, f, uw = K3.konar(luk2, [0.40, 0.36, 0.34, 0.34, 0.36, 0.34, 0.34, 0.36, 0.42], 22, 7, 0.14, ziarno=9)
    obiekt("falda5", K3.siatka_uw("falda5", v, f, uw, K3.m_kora("pien5", "120C0A", "5A4238", 0.42, 0.55, 0.22)), k, (0, yy + 0.34, 0))
    for zn, zi in ((1, 5), (-1, 6)):
        v, f, uw = K3.konar([(zn * 0.98, 0.30, 0.55), (zn * 1.10, -0.10, 0.30), (zn * 1.35, -0.62, 0.14), (zn * 1.78, -1.10, 0.02), (zn * 2.1, -1.35, -0.12)], [0.30, 0.25, 0.18, 0.11, 0.05], 16, 6, 0.12, ziarno=zi)
        obiekt("korzen5", K3.siatka_uw("korzen5", v, f, uw, K3.m_kora("pien5", "120C0A", "5A4238", 0.42, 0.55, 0.22)), k, (0, yy + 0.10, 0))
    obiekt("prog5", siatka("prog5", *klocek(1.5, 0.62, 0.12, 0.04, 3), M["mur"]), k, (0, yy - 0.12, 0.0))
    # drzwiczki z trzech desek, łuk u góry, okienko
    dz = pusty("drzwi5", k, (-W / 2 + 0.02, yy, 0.07))
    gorny = lambda x: H + 0.03 - 0.40 * abs((x - W / 2) / (W / 2)) ** 2.4
    for i in range(3):
        x0, x1 = 0.01 + i * W / 3, (i + 1) * W / 3 - 0.012
        s = np.linspace(x0, x1, 10)
        ok = lambda x: abs(x - W / 2) < 0.165
        v, f = [], []
        for g in (-0.045, 0.045):
            for x in s:
                v += [(x, g, 0.0), (x, g, gorny(x))]
        n = len(s)
        for a in range(n - 1):
            b, c = 2 * a, 2 * a + 2
            f += [(b, c, c + 1, b + 1), (2 * n + b, 2 * n + b + 1, 2 * n + c + 1, 2 * n + c), (b + 1, c + 1, 2 * n + c + 1, 2 * n + b + 1), (b, 2 * n + b, 2 * n + c, c)]
        f += [(0, 1, 2 * n + 1, 2 * n), (2 * n - 2, 4 * n - 2, 4 * n - 1, 2 * n - 1)]
        o = obiekt("drzwi_d", siatka("drzwi_d", v, f, M["deska"], False), dz)
        K3._gladz(o, 0.014)
    for z in (0.26, 0.88):                                                               # zawiasy
        obiekt("zaw5", siatka("zaw5", *klocek(0.66, 0.022, 0.075, 0.010, 2), M["zelazo"]), dz, (0.34, -0.058, z))
        for x in (0.10, 0.34, 0.60):
            obiekt("zaw_n", siatka("zaw_n", *superel((0.022, 0.012, 0.022), 2.2, 8), M["zelazo"]), dz, (x, -0.072, z))
    obiekt("klamka5", siatka("klamka5", np.stack(_osie(F.torus(0.055, 0.013, 28, 8)[0]), 1), F.torus(0.055, 0.013, 28, 8)[1], M["zloto"]), dz, (0.84, -0.075, 0.60))
    # okienko: mosiężna obręcz, ciepłe światło i zasłonka z tej samej tkaniny co kołdra
    ko = pusty("okienko5", dz, (W / 2, -0.052, 1.02))
    fi = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    obiekt("ok_sw", siatka("ok_sw", [(0.150 * math.cos(a), 0, 0.150 * math.sin(a)) for a in fi], [tuple(range(40))], F.m_swiatlo("cieplo5b", "FFC070", 2.6)), ko)
    obiekt("ok_ob", siatka("ok_ob", *F.torus(0.158, 0.024, 44, 10), M["zloto"]), ko, (0, -0.012, 0))
    for zn in (1, -1):
        s = np.linspace(-1, 1, 22)
        v = [(zn * (0.012 + (0.066 + 0.066 * w) + 0.004 * math.sin(z * 9)), -0.012 - 0.010 * math.sin(w * 11 + zn), z * math.sqrt(max(0.0, 1 - (0.09 + 0.045 * w) ** 2 / 0.150 ** 2)) * 0.146)
             for z in s for w in np.linspace(-1, 1, 14)]
        f = [(j * 14 + i, j * 14 + i + 1, (j + 1) * 14 + i + 1, (j + 1) * 14 + i) for j in range(21) for i in range(13)]
        obiekt("zaslonka5", siatka("zaslonka5", v, f, F.m_latki("latki_z5", 0.075, 0.4, 1.0)), ko)
    sw = R.swiatlo("AREA", tuple(k.matrix_basis @ Vector((0, yy + 0.22, 0.85))), tuple(k.matrix_basis @ Vector((0, yy - 3, 0.7))), 90, "FFB45A", 0.8, nazwa="szpara")
    return dict(k=k, drzwi=dz, swiatlo=sw, szpara=pl, yy=yy)


def _osie(v):
    return v[:, 0], v[:, 1], v[:, 2]


def drzwi_klatka(D, kl, kat, moc=1.0):
    """kat = otwarcie na zewnątrz (stopnie); światło rośnie ze szczeliną."""
    D["drzwi"].rotation_quaternion = Q(Zo, -kat)
    D["drzwi"].keyframe_insert("rotation_quaternion", frame=kl)
    D["swiatlo"].data.energy = 260 * moc * min(1.0, abs(kat) / 40)
    D["swiatlo"].data.keyframe_insert("energy", frame=kl)
