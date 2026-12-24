# -*- coding: utf-8 -*-
"""Plan B: izba babci — kominek, fotel, robótka, portret taty, łóżko Crycketa pod kołdrą z łatek, uchylane drzwi.

Podłoga z = 0. Ściana z kominkiem stoi w y = +3.6, okno w lewej ścianie (x = −4.6), drzwi w prawej (x = +4.6).
"""
import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import film as F
import rezyser as R
from film import klocek, obiekt, pusty, rad, siatka

RNG = np.random.default_rng(5)


def mat():
    M = {}
    M["podloga"] = F.m_tekstura("podloga", "podloga", 0.30, (0.72, 0.52, 0.40), 0.95, (0.25, 0.75), 0.6, 0.03, roznica=0.18)
    M["sciana"] = F.m_tekstura("sciana_iz", "tynk", 0.28, (0.62, 0.50, 0.42), 0.62, (0.6, 1), 0.6, 0.04, roznica=0.0, nasyc=0.8)
    M["belka"] = F.m_tekstura("belka_iz", "deski", 0.42, (0.50, 0.34, 0.25), 0.85, (0.4, 0.9), 0.9, 0.04, roznica=0.18)
    M["kamien"] = F.m_tekstura("kamien_iz", "mur2", 0.45, (0.70, 0.62, 0.58), 0.8, (0.5, 1), 0.8, 0.05, roznica=0.3, nasyc=0.6)
    M["mebel"] = F.m_tekstura("mebel", "stol", 0.6, (0.62, 0.40, 0.28), 0.85, (0.2, 0.6), 0.5, 0.02, roznica=0.1)
    M["obicie"] = F.m_tekstura("obicie", "boucle", 1.0, (0.16, 0.30, 0.24), 1.6, (0.7, 1), 1.0, 0.05, roznica=0.0, nasyc=0.15)
    M["posciel"] = F.m_tekstura("posciel", "len", 1.4, (0.86, 0.82, 0.76), 1.3, (0.7, 1), 0.6, 0.02, roznica=0.0, nasyc=0.2)
    M["zelazo"] = F.m_gladki("zelazo_iz", "1E1F24", 0.5, 0.9, szum_sk=8)
    M["czern"] = F.m_gladki("sadza", "060403", 1.0)
    M["zloto"] = F.m_gladki("rama_zl", "B8863A", 0.35, 1.0, szum_sk=14)
    return M


def izba(M, x=4.6, y0=-5.5, y1=3.6, h=5.4):
    k = pusty("izba")
    yy = y0
    i = 0
    while yy < y1 + 0.3:
        v, f = klocek(2 * x + 0.4, 0.62, 0.16, 0.025, 2)
        obiekt("deska_p", siatka("deska_p%d" % i, v, f, M["podloga"]), k, (0, yy, -0.08 + RNG.normal(0, 0.004)))
        yy += 0.635
        i += 1
    obiekt("sc_t", siatka("sc_t", *klocek(2 * x + 0.6, 0.3, h, 0.02, 1), M["sciana"]), k, (0, y1 + 0.15, h / 2))
    obiekt("sc_l", siatka("sc_l", *klocek(0.3, y1 - y0, h, 0.02, 1), M["sciana"]), k, (-x - 0.15, (y0 + y1) / 2, h / 2))
    for bx in (-x + 0.12, -1.75, 1.75, x - 0.12):
        obiekt("slup", siatka("slup", *klocek(0.30, 0.22, h, 0.04, 2), M["belka"]), k, (bx, y1 - 0.06, h / 2))
    obiekt("rygiel", siatka("rygiel", *klocek(2 * x, 0.2, 0.28, 0.04, 2), M["belka"]), k, (0, y1 - 0.05, h - 0.6))
    for by in np.arange(y0 + 0.6, y1, 1.5):
        obiekt("strop", siatka("strop", *klocek(2 * x + 0.4, 0.34, 0.36, 0.05, 2), M["belka"]), k, (0, by, h + 0.05), (0, RNG.normal(0, 0.6), 0))
    obiekt("sufit", siatka("sufit", *klocek(2 * x + 0.6, y1 - y0 + 0.4, 0.2, 0.02, 1), M["belka"]), k, (0, (y0 + y1) / 2, h + 0.32))
    return k


def kominek(M, x=2.5, y=3.6):
    """Kominek z kamieni; zwraca (płomienie, światło) do migotania."""
    k = pusty("kominek", None, (x, y, 0))
    for j, z in enumerate(np.arange(0.22, 5.4, 0.44)):
        szer = 3.1 if z < 2.3 else 2.0
        xx = -szer / 2
        while xx < szer / 2 - 0.05:
            w = min(float(RNG.choice([0.45, 0.6, 0.8])), szer / 2 - xx)
            cx = xx + w / 2
            if not (z < 1.75 and abs(cx) < 0.98):
                v, f = klocek(w - 0.03, 0.9 if z < 2.3 else 0.6, 0.41, 0.07, 3)
                obiekt("kam", siatka("kam", v, f, M["kamien"]), k, (cx, -0.35 if z < 2.3 else -0.2, z), tuple(RNG.normal(0, 1.0, 3)))
            xx += w
    obiekt("nadproze", siatka("nadproze", *klocek(3.5, 1.1, 0.30, 0.06, 3), M["belka"]), k, (0, -0.42, 2.42))
    obiekt("tyl", siatka("tyl", *klocek(2.0, 0.1, 1.9, 0.01, 1), M["czern"]), k, (0, 0.02, 0.9))
    for i, (a, dx, dz) in enumerate(((12, -0.15, 0.20), (-16, 0.18, 0.22), (4, 0.0, 0.42))):
        v, f = F.rura([(-0.62, 0, 0), (0, 0.02, 0.03), (0.62, 0, 0)], [0.12, 0.13, 0.11], 12)
        obiekt("polano", siatka("polano", v, f, M["belka"]), k, (dx, -0.35 + 0.1 * (i - 1), dz), (0, 3 * i, a))
    zar = F.m_swiatlo("zar", "FF4A10", 14)
    for i in range(26):
        v, f = F.superel((RNG.uniform(0.03, 0.09),) * 3, 2.5, 4)
        obiekt("zar", siatka("zar", v, f, zar), k, (RNG.uniform(-0.6, 0.6), -0.35 + RNG.uniform(-0.25, 0.2), 0.08))
    pl = [plomien(k, (dx, -0.36 + dy, 0.25), s, 2.2, i) for i, (dx, dy, s) in enumerate(((0, 0, 1.0), (-0.32, 0.05, 0.72), (0.33, 0.03, 0.8), (0.16, -0.08, 0.55), (-0.15, -0.1, 0.5)))]
    sw = R.swiatlo("POINT", (x, y - 0.75, 0.75), moc=260, kolor="FFA257", rozm=0.28, nazwa="ogien")
    return pl, sw


def m_plomien(nazwa="plomien", moc=1.0):
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    ko = w("TexCoord")
    sx = w("SeparateXYZ")
    l(ko, sx, "Generated")
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.10, 0.01, 1)
    e[1].position, e[1].color = 1.0, (1.0, 0.16, 0.015, 1)
    a = e.new(0.35)
    a.color = (1.0, 0.62, 0.16, 1)
    l(sx, ra, 2)
    lw = w("LayerWeight", in_Blend=0.35)
    em = w("Emission", in_Strength=9.0 * moc)
    l(ra, em)
    tr = w("BsdfTransparent")
    mx = w("MixShader")
    l(lw, mx, "Facing", 0), l(em, mx, 0, 1), l(tr, mx, 0, 2)
    l(mx, out)
    F._mat[nazwa] = m
    return m


def plomien(rodzic, poz, sk=1.0, moc=1.0, ziarno=0, wys=1.05, r=0.24):
    """Język ognia: siatka-kropla; ruch = skala i pochylenie liczone szumem (patrz `migotaj`)."""
    pa, pb = [0.02, 0.45, 0.75, 1.0, 0.86, 0.55, 0.25, 0.02], [0.0, 0.03, 0.10, 0.24, 0.42, 0.64, 0.84, 1.0]
    u = np.linspace(0, 1, 26)
    a = np.interp(u, pb, pa)
    for _ in range(3):                                                    # wygładzony obrys języka ognia (końce zostają)
        a[1:-1] = (a[:-2] + 2 * a[1:-1] + a[2:]) / 4
    v, f = F.obrotowa([(x * r, y * wys) for x, y in zip(a, u)], 28)
    o = obiekt("plomien", siatka("plomien", v, f, m_plomien("plomien%.1f" % moc, moc)), rodzic, poz, skala=sk)
    o["sk"], o["z"] = sk, ziarno
    o.visible_shadow = False
    return o


def migotaj(pl, sw, kl0, kl1, baza, sila=1.0, zgas=None, ziarno=0):
    """Ruch płomieni i jasności światła; zgas = sekunda zdmuchnięcia (płomień kładzie się i gaśnie w 0,18 s)."""
    for kl in range(kl0 - 1, kl1 + 2):
        t = (kl - kl0) / R.KL
        z = 1.0
        kład = 0.0
        if zgas is not None:
            z = 1 - F.odc(t, zgas, zgas + 0.16)
            kład = 55 * F.gl(t, zgas - 0.22, zgas + 0.1)
        for o in pl:
            s, q = o["sk"], o["z"] + ziarno
            o.scale = (s * (1 + 0.16 * sila * F.szum(t, q, 3.1)) * max(z, 0.001), s * (1 + 0.16 * sila * F.szum(t, q + 4, 2.7)) * max(z, 0.001),
                       s * (1 + 0.24 * sila * F.szum(t, q + 9, 3.7)) * max(z, 0.001))
            o.rotation_quaternion = Quaternion((1, 0, 0), rad(10 * sila * F.szum(t, q + 2, 2.2) - kład)) @ Quaternion((0, 1, 0), rad(10 * sila * F.szum(t, q + 7, 2.5)))
            F.nagraj(o, kl, loc=False, sk=True)
        for s in (sw if isinstance(sw, (list, tuple)) else [sw]):
            s.data.energy = baza * z * (1 + 0.20 * sila * F.szum(t, 31 + ziarno, 3.3) + 0.08 * sila * F.szum(t, 57 + ziarno, 7.9))
            s.data.keyframe_insert("energy", frame=kl)


def fotel(M, poz=(0, 0, 0), kier=0):
    k = pusty("fotel", None, poz)
    k.rotation_quaternion = Quaternion((0, 0, 1), rad(kier))
    ob = M["obicie"]
    for r, p, n in (((0.95, 0.80, 0.24), (0, 0, 0.62), 3), ((1.05, 0.24, 1.35), (0, 0.72, 1.75), 3), ((0.24, 0.78, 0.34), (-1.0, 0.0, 1.02), 3), ((0.24, 0.78, 0.34), (1.0, 0.0, 1.02), 3),
                    ((0.20, 0.36, 0.55), (-0.98, 0.55, 2.15), 2.6), ((0.20, 0.36, 0.55), (0.98, 0.55, 2.15), 2.6)):
        v, f = F.superel(r, n, 16)
        obiekt("fot", siatka("fot", v, f, ob), k, p)
    for i in range(3):
        for j in range(3):
            v, f = F.superel((0.045, 0.03, 0.045), 2, 6)
            obiekt("guzik", siatka("guzik", v, f, M["zloto"]), k, ((i - 1) * 0.5, 0.485, 1.55 + j * 0.45))
    for x in (-0.85, 0.85):
        for y in (-0.6, 0.6):
            v, f = F.rura([(x, y, 0.42), (x * 1.05, y * 1.05, 0.0)], [0.085, 0.05], 8)
            obiekt("noga", siatka("noga", v, f, M["mebel"]), k)
    return k


def robotka(rodzic, poz=(0, 0, 0)):
    """Dwa druty i czerwony szalik (za duży na malucha) zsuwający się na kolana. Zwraca druty."""
    cz = F.m_tekstura("szalik", "welna", 1.5, (0.80, 0.045, 0.035), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
    k = pusty("robotka", rodzic, poz)
    n, m = 26, 14
    v = []
    for i in range(n + 1):
        u = i / n
        for j in range(m + 1):
            x = (j / m - 0.5) * 0.62 * (1 + 0.25 * u)
            z = -1.05 * u ** 1.1 + 0.03 * math.sin(x * 14 + u * 9)
            y = -0.30 * math.sin(math.pi * min(1, u * 1.1)) - 0.12 * u + 0.03 * math.sin(x * 9 + 2 + 7 * u)
            v.append((x, y, z))
    fc = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
    me = siatka("robotka", v, fc, cz)
    o = obiekt("robotka_m", me, k)
    s = o.modifiers.new("gr", "SOLIDIFY")
    s.thickness = 0.06
    dr = F.m_gladki("drut_kok", "B9C0CC", 0.25, 1.0)
    D = []
    for zn in (1, -1):
        d = pusty("drut", k, (zn * 0.20, 0, 0.02))
        vv, ff = F.rura([(-zn * 0.42, -0.03, 0.16), (zn * 0.55, 0.02, -0.16)], 0.018, 8)
        obiekt("drut_m", siatka("drut", vv, ff, dr), d)
        q, g = F.superel((0.05,) * 3, 2, 8)
        obiekt("drut_g", siatka("drut_g", q, g, F.m_gladki("galka", "7A1E18", 0.3, polysk=1)), d, (zn * 0.57, 0.02, -0.165))
        D.append(d)
    return D


def klebek(poz, r=0.30):
    cz = F.m_tekstura("klebek", "welna", 1.5, (0.80, 0.045, 0.035), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
    k = pusty("klebek", None, poz)
    q, g = F.superel((r * 0.93,) * 3, 2, 14)
    obiekt("kl0", siatka("kl0", q, g, cz), k)
    for i in range(16):
        v, f = F.torus(r * 0.93, 0.03, 36, 6)
        obiekt("kl", siatka("kl", v, f, cz), k, (0, 0, 0), tuple(RNG.uniform(0, 180, 3)))
    return k


def portret(M, poz, rot=(0, 0, 0), sk=1.0, zdjecie=None):
    """Rama z portretem taty (obraz wczytany z pliku renderu) i czarną wstążką na rogu."""
    k = pusty("portret", None, poz)
    k.rotation_quaternion = __import__("mathutils").Euler([rad(x) for x in rot]).to_quaternion()
    k.scale = (sk,) * 3
    for dx, dz, w, h in ((0, 0.78, 1.36, 0.16), (0, -0.78, 1.36, 0.16), (-0.60, 0, 0.16, 1.56), (0.60, 0, 0.16, 1.56)):
        obiekt("rama", siatka("ramaP", *klocek(w, 0.13, h, 0.045, 3), M["zloto"]), k, (dx, 0, dz))
    if zdjecie:
        m, w, l, out = F._wezly("obraz_taty")
        t = w("TexImage")
        t.image = bpy.data.images.load(zdjecie)
        p = w("BsdfPrincipled", in_Roughness=0.45)
        l(t, p, 0, "Base Color")
        l(p, out)
    else:
        m = F.m_gladki("obraz_pusty", "3A2A1E", 0.6)
    me = siatka("obraz", [(-0.55, 0, -0.72), (0.55, 0, -0.72), (0.55, 0, 0.72), (-0.55, 0, 0.72)], [(0, 1, 2, 3)], m, False)
    uv = me.uv_layers.new(name="uv")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    obiekt("obraz", me, k, (0, -0.01, 0))
    cz = F.m_gladki("wstazka", "050506", 0.45, puch=0.6)
    obiekt("wst", siatka("wst", *klocek(0.95, 0.02, 0.17, 0.008, 2), cz), k, (0.40, -0.085, -0.60), (0, -45, 0))
    return k


def lozko(M, poz=(0, 0, 0), kier=0):
    """Łóżko: rama, materac, poduszka i kołdra z łatek z wypukłością po śpiącym (pierś w y = −0.2 … nogi w −y)."""
    k = pusty("lozko", None, poz)
    k.rotation_quaternion = Quaternion((0, 0, 1), rad(kier))
    for y, h in ((2.02, 2.1), (-1.75, 1.15)):
        obiekt("szczyt", siatka("szczyt", *klocek(2.5, 0.14, h, 0.05, 3), M["mebel"]), k, (0, y, h / 2))
        for x in (-1.22, 1.22):
            v, f = F.obrotowa([(0, 0), (0.09, 0), (0.09, h), (0.13, h + 0.06), (0.10, h + 0.18), (0.0, h + 0.24)], 20)
            obiekt("galka", siatka("galkaL", v, f, M["mebel"]), k, (x, y, 0))
    for x in (-1.18, 1.18):
        obiekt("bok", siatka("bok", *klocek(0.12, 3.8, 0.34, 0.03, 2), M["mebel"]), k, (x, 0.14, 0.55))
    v, f = F.superel((1.12, 1.86, 0.24), 5, 16)
    obiekt("materac", siatka("materac", v, f, M["posciel"]), k, (0, 0.13, 0.72))
    v, f = F.superel((0.98, 0.62, 0.21), 2.8, 18, lambda q: np.stack([q[:, 0], q[:, 1], q[:, 2] - 0.09 * np.exp(-(q[:, 0] ** 2 + q[:, 1] ** 2) / 0.12) * (q[:, 2] > 0)], 1))
    obiekt("poduszka", siatka("poduszka", v, f, M["posciel"]), k, (0, 1.12, 1.05), (12, 0, 0))
    # kołdra: siatka z garbem ciała i zakładkami
    n, m_ = 60, 56
    v = []
    for i in range(n + 1):
        y = 0.18 - 1.85 * i / n
        for j in range(m_ + 1):
            x = -1.42 + 2.84 * j / m_
            garb = 0.44 * math.exp(-(x / 0.55) ** 4) * (0.55 + 0.45 * F.gl(y, -1.7, -0.9)) * F.gl(y, -1.75, -1.35)
            stopy = 0.20 * math.exp(-(((abs(x) - 0.22) / 0.16) ** 2)) * math.exp(-((y + 1.2) / 0.18) ** 2)
            z = 0.99 + garb + stopy + 0.018 * math.sin(x * 9 + y * 4) + 0.014 * math.sin(x * 5 - y * 11)
            if abs(x) > 1.12:
                z -= (abs(x) - 1.12) * 2.4
            v.append((max(-1.30, min(1.30, x)), y, z))
    fc = [(i * (m_ + 1) + j, i * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j) for i in range(n) for j in range(m_)]
    o = obiekt("koldra", siatka("koldra", v, fc, F.m_latki("latki_koldra", 0.46, moc=0.8)), k)
    s = o.modifiers.new("gr", "SOLIDIFY")
    s.thickness = 0.10
    s.offset = 1
    # wywinięty brzeg prześcieradła
    p = [(x, 0.17, 1.03 + 0.44 * math.exp(-(x / 0.55) ** 4) + 0.06) for x in np.linspace(-1.15, 1.15, 40)]
    v, f = F.rura(p, 0.085, 10)
    obiekt("rabek", siatka("rabek", v, f, M["posciel"]), k)
    return k


def okno(M, poz, kier=0, w=1.8, h=2.2, krople=True):
    """Rama okna z szybkami i kroplami; za nim światło błyskawic wpada osobnym źródłem."""
    k = pusty("okno", None, poz)
    k.rotation_quaternion = Quaternion((0, 0, 1), rad(kier))
    for r in ((w + 0.3, 0.16, 0, h / 2 + 0.07), (w + 0.3, 0.16, 0, -h / 2 - 0.07), (0.16, h + 0.3, w / 2 + 0.07, 0), (0.16, h + 0.3, -w / 2 - 0.07, 0), (0.075, h, 0, 0), (w, 0.075, 0, 0.18)):
        obiekt("ramaO", siatka("ramaO", *klocek(r[0], 0.16, r[1], 0.03, 2), M["belka"]), k, (r[2], 0, r[3]))
    obiekt("parapet", siatka("parapet", *klocek(w + 0.6, 0.42, 0.12, 0.03, 2), M["belka"]), k, (0, -0.16, -h / 2 - 0.18))
    if krople:
        m = F.m_gladki("krople_sz", "E8F0FF", 0.0, przezr=1.0)
        v, f = [], []
        for i in range(420):
            r = RNG.uniform(0.006, 0.022) * (1.6 if RNG.random() < 0.12 else 1)
            q, g = F.superel((r, r * 0.55, r * RNG.uniform(1.0, 1.7)), 2, 4)
            b = sum(len(z) for z in v)
            v.append(q + np.array([RNG.uniform(-w / 2, w / 2), 0.02, RNG.uniform(-h / 2, h / 2)]))
            f += [tuple(int(z) + b for z in s) for s in g]
        obiekt("krople_sz", siatka("krople_sz", np.concatenate(v), f, m), k)
    return k


def tort(M, poz, sk=1.0, swieczka=False):
    """Talerzyk z trójkątnym kawałkiem tortu urodzinowego; zwraca pusty obiekt do przenoszenia."""
    k = pusty("tort", None, poz)
    k.scale = (sk,) * 3
    pc = F.m_gladki("porcelana", "E9EEF4", 0.12, polysk=1.0)
    v, f = F.obrotowa([(0.0, 0.0), (0.24, 0.0), (0.30, 0.03), (0.46, 0.085), (0.47, 0.10), (0.44, 0.10), (0.28, 0.045), (0.0, 0.035)], 48)
    obiekt("talerz", siatka("talerz", v, f, pc), k)
    v, f = F.torus(0.435, 0.008, 48, 6)
    obiekt("obwodka", siatka("obwodka", v[:, [0, 2, 1]], f, F.m_gladki("nieb", "3A62B8", 0.3)), k, (0, 0, 0.097))
    bi = F.m_gladki("biszkopt", "E2A85A", 0.85, puch=0.3, szum_sk=26, sss=0.15)
    kr = F.m_gladki("krem", "FFF1E6", 0.45, sss=0.35)
    ma = F.m_gladki("malina", "C81E38", 0.25, polysk=0.8, sss=0.2)

    def klin(z0, z1, m, w=0.0):
        a = 0.36
        pt = []
        for z in (z0, z1):
            pt += [(-0.24 - w, 0.0, z)] + [(-0.24 + (0.52 + w) * math.cos(q), (0.52 + w) * math.sin(q), z) for q in np.linspace(-a, a, 9)]
        n = 10
        fc = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        o = obiekt("klin", siatka("klinT", pt, fc, m, False), k)
        b = o.modifiers.new("f", "BEVEL")
        b.width, b.segments = 0.012, 3
    klin(0.045, 0.17, bi), klin(0.17, 0.20, ma, 0.004), klin(0.20, 0.32, bi), klin(0.32, 0.385, kr, 0.012)
    v, f = F.superel((0.055, 0.055, 0.06), 2.2, 10)
    obiekt("wisnia", siatka("wisnia", v, f, ma), k, (0.10, 0.02, 0.43))
    for i in range(3):
        v, f = F.superel((0.035, 0.035, 0.04), 2, 8)
        obiekt("krem_k", siatka("krem_k", v, f, kr), k, (0.20, (i - 1) * 0.11, 0.40))
    return k


def swieca(poz, h=0.55, r=0.085, stara=False, rodzic=None):
    """Woskowa świeca z naciekami; zwraca (obiekt, wierzch)."""
    wo = F.m_gladki("wosk" + ("S" if stara else ""), "D9CDB4" if stara else "F6E7C8", 0.4, sss=0.5, szum_sk=9)
    k = pusty("swieca", rodzic, poz)
    r0 = np.random.default_rng(int(abs(poz[0] * 1000)) + 1)
    fz = r0.uniform(0, 6, 4)
    prof = [(0.0, 0.0), (r * 1.7, 0.0), (r * 1.6, 0.03), (r * 1.12, 0.07), (r * 1.03, h * 0.4), (r, h * 0.82), (r * 0.98, h), (r * 0.75, h - 0.012), (r * 0.35, h - 0.035), (0.0, h - 0.04)]
    v, f = F.obrotowa(prof, 32, lambda fi, rr, z: 1 + 0.10 * math.sin(fi * 3 + fz[0]) * (z < 0.1) + 0.05 * max(0, math.sin(fi * 5 + fz[1])) * (z > 0.08))
    obiekt("wosk", siatka("wosk", v, f, wo), k)
    vv, ff = F.rura([(0, 0, h - 0.05), (0.004, 0, h + 0.03), (0.016, 0.004, h + 0.065)], 0.008, 6)
    obiekt("knot", siatka("knot", vv, ff, F.m_gladki("knot", "120C08", 0.9)), k)
    return k, h + 0.05


def latarnia(rodzic=None, poz=(0, 0, 0), sk=1.0, moc=60):
    """Latarenka z uchwytem w (0,0,0) — korpus wisi pod spodem. Zwraca (obiekt, płomień, światło)."""
    k = pusty("latarnia", rodzic, poz)
    k.scale = (sk,) * 3
    ze = F.m_gladki("mosiadz", "6B4A22", 0.4, 1.0, szum_sk=12)
    fi = np.linspace(0, math.pi, 14)
    v, f = F.rura(np.stack([0.15 * np.cos(fi), 0 * fi, -0.18 + 0.18 * np.sin(fi)], 1), 0.014, 6)
    obiekt("palak", siatka("palak", v, f, ze), k)
    for prof in ([(0.0, -0.17), (0.05, -0.18), (0.08, -0.22), (0.20, -0.30), (0.21, -0.33), (0.0, -0.33)], [(0.0, -0.72), (0.19, -0.72), (0.21, -0.75), (0.21, -0.80), (0.0, -0.80)]):
        v, f = F.obrotowa(prof, 24)
        obiekt("lat", siatka("lat", v, f, ze), k)
    for i in range(6):
        a = i * math.pi / 3
        x, y = 0.18 * math.cos(a), 0.18 * math.sin(a)
        v, f = F.rura([(x, y, -0.32), (x, y, -0.74)], 0.012, 5)
        obiekt("pret", siatka("pret", v, f, ze), k)
    sz = F.m_gladki("szklo_lat", "FFF2DC", 0.02, przezr=1.0)
    v, f = F.obrotowa([(0.155, -0.33), (0.16, -0.72)], 24)
    o = obiekt("szklo", siatka("szklo", v, f, sz), k)
    o.visible_shadow = False
    p = plomien(k, (0, 0, -0.70), 0.30, 2.2, 3, 0.95, 0.22)
    s = R.swiatlo("POINT", (0, 0, 0), moc=moc, kolor="FFB262", rozm=0.10, nazwa="latarnia_sw", rodzic=k)
    s.location = (0, 0, -0.55)
    return k, p, s
