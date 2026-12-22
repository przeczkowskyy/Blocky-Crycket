# -*- coding: utf-8 -*-
"""Gniazdo i kostka lodu jajka Lodowca (Frozen Egg) — PROPOZYCJA (Paweł 22.12.2026; B&C/Gra/Lodowiec — plan krainy
(propozycja).md, §5). Rejestruje się w scena.py jako biom „lodowiec”, tak jak gniazdo_gory.py.

- gniazdo: kry ze słojami lodu ułożone w krąg, poduszki mchu z kwiatkami, chorągiewka wyprawy;
- kostka: dolna połowa jaja siedzi w bloku lodu z czterech kawałów (ćwiartek). W środku zamarzły zguby: rękawica,
  kompas i rybka; na kawale z przodu po prawej wisi pomarańczowa plakietka „LOST & FROZEN”.
  W scence wyklucia każde z pierwszych trzech kliknięć odłupuje jeden kawał, ostatni pęka przy wybuchu.
"""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scena as S

K = S.K
LODOWIEC = dict(energia="6FF2C0", wnetrze="EAF6FF", odlamek="9BE4FF", drzazga="2F4A9C", skorupka="DCEBFF", ziemia="86BAD9",
                polana="6AA5CC", baza=0.3, moc=0.4)
POM, POM_C = "F5821F", "A84A10"
BOK, WYS_KOSTKI = 1.13, 1.16          # pół boku kostki i jej wysokość nad gniazdem
# ćwiartki: (znak x, znak y w Blenderze: −1 = przód); kolejność odpadania, ostatnia trzyma plakietkę
CWIARTKI = ((-1, -1), (-1, 1), (1, 1), (1, -1))
R = random.Random(2212)


# ------------------------------------------------------------------ lód
def mat_lodu(nazwa, kolor="8CD8F4", alfa=0.4):
    """Przezroczysty lód; w Roblox: SmoothPlastic, Transparency ok. 0,45 (bez Glass, bo drogi na telefonie)."""
    m = S.mat_prosty(nazwa, kolor, 0.08, emis=kolor, emis_moc=0.12)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alfa
    S.przezroczysty(m)
    return m


def _bryla(nazwa, dol, gora, mat, faza=0.045):
    """Graniastosłup z obrysu (x, y) i wysokości wierzchołków góry; środek obiektu = środek ciężkości."""
    n = len(dol)
    sr = Vector((sum(p[0] for p in dol) / n, sum(p[1] for p in dol) / n, 0))
    me = bpy.data.meshes.new(nazwa)
    bm = bmesh.new()
    a = [bm.verts.new((x - sr.x, y - sr.y, 0)) for x, y in dol]
    b = [bm.verts.new((x - sr.x, y - sr.y, z)) for (x, y), z in zip(dol, gora)]
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if faza:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=faza, segments=1, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    ob = S.podlacz(bpy.data.objects.new(nazwa, me))
    ob.data.materials.append(mat)
    ob.location = sr
    return ob


def kostka(n, baza, zguby=True):
    """Cztery kawały lodu wokół dolnej połowy jaja. Zwraca listę [pusty obiekt kawału, …] w kolejności odpadania;
    części kawału (lód, szronowe krawędzie, zguba, plakietka) są jego dziećmi. Układ świata, jajko w (0, 0)."""
    r = random.Random(41)
    m_l, m_sz = mat_lodu(n + "Lod"), S.mat_prosty(n + "Szron", "F2FCFF", 0.5, emis="DDF6FF", emis_moc=0.35)
    kawaly = []
    for i, (zx, zy) in enumerate(CWIARTKI):
        sz = 0.02                                          # szczelina między kawałami
        bx, by = BOK * r.uniform(0.97, 1.05), BOK * r.uniform(0.97, 1.05)
        ob_ = [(zx * sz, zy * sz), (zx * bx, zy * sz), (zx * bx * 0.99, zy * by * 0.8), (zx * bx * 0.8, zy * by * 0.99), (zx * sz, zy * by)]
        if zx * zy < 0:
            ob_.reverse()
        wys = WYS_KOSTKI * (1.0, 0.92, 1.12, 0.96)[i]
        gora = [wys * r.uniform(0.9, 1.08) for _ in ob_]
        lod = _bryla(n + "Kawal%d" % i, ob_, gora, m_l)
        pusty = S.podlacz(bpy.data.objects.new(n + "KawalOs%d" % i, None))
        pusty.location = lod.location + Vector((0, 0, baza - 0.12 + wys * 0.45))
        dzieci = [lod]
        lod.location = Vector((0, 0, -wys * 0.45))
        kr = _bryla(n + "Krawedz%d" % i, ob_, gora, m_sz, 0)
        kr.location = Vector((0, 0, -wys * 0.45))
        ra = kr.modifiers.new("Rama", "WIREFRAME")
        ra.thickness, ra.use_replace, ra.use_even_offset = 0.05, True, False
        dzieci.append(kr)
        # pęknięcie w lodzie: biała łamana kreska na ścianie zewnętrznej
        x0, y0 = zx * bx * 0.45, zy * by * 1.0
        pk = [Vector((x0 + dx * zx, y0, z)) - Vector((pusty.location.x, pusty.location.y, 0)) + Vector((0, 0, -wys * 0.45))
              for dx, z in ((0.0, wys * 0.95), (0.12, wys * 0.7), (-0.04, wys * 0.52), (0.1, wys * 0.3))]
        if i != 3:
            dzieci.append(S.rura(n + "Rysa%d" % i, pk, 0.014, m_sz))
        if zguby:
            z = (rekawica, kompas, rybka)[i](n) if i < 3 else plakietka(n)
            if i < 3:
                z.location = Vector((zx * 0.2, zy * 0.2, (-0.02, 0.1, 0.05)[i]))
            else:
                z.location = Vector((0.0, -(by - abs(pusty.location.y)) - 0.05, 0.1))
                z.rotation_euler = Euler((math.radians(90), math.radians(5), 0))
            dzieci.append(z)
        for d in dzieci:
            d.parent = pusty
        kawaly.append(pusty)
    return kawaly


# ------------------------------------------------------------------ zguby
def _grupa(nazwa, *obiekty):
    g = S.podlacz(bpy.data.objects.new(nazwa, None))
    for o in obiekty:
        o.parent = g
    return g


def rekawica(n):
    m, mk = S.mat_prosty(n + "Rekawica", "F0463C", 0.8), S.mat_prosty(n + "Mankiet", "FFF1D8", 0.8)
    cz = [S.kula(n + "Dlon", 0.2, m, (0, 0, 0.12), 18, (1, 0.62, 1.2)), S.kula(n + "Kciuk", 0.085, m, (0.2, 0, 0.1), 14, (1, 0.8, 1.5)),
          S.kula(n + "Mankiet", 0.17, mk, (0, 0, -0.14), 18, (1.05, 0.75, 0.55))]
    for c in cz:
        S.obrys(c, 0.014)
    g = _grupa(n + "ZgubaRekawica", *cz)
    g.rotation_euler = Euler((0.2, -0.35, 0.5))
    return g


def kompas(n):
    zl, bi, cz, gr = (S.mat_prosty(n + k, v, ro) for k, v, ro in (("Zloto", "F2B230", 0.35), ("Tarcza", "FFFBEF", 0.6), ("Igla", "E8303C", 0.5), ("Igla2", "2B3A78", 0.5)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.23, depth=0.1)
    a = bpy.context.active_object
    a.data.materials.append(zl)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.18, depth=0.02, location=(0, 0, 0.055))
    b = bpy.context.active_object
    b.data.materials.append(bi)
    i1 = S.ksztalt_2d(n + "Igla", [(0.035, 0), (0, 0.15), (-0.035, 0)], 0.02, cz)
    i2 = S.ksztalt_2d(n + "Igla2", [(-0.035, 0), (0, -0.15), (0.035, 0)], 0.02, gr)
    i1.location = i2.location = (0, 0, 0.075)
    S.obrys(a, 0.014)
    g = _grupa(n + "ZgubaKompas", a, b, i1, i2)
    g.rotation_euler = Euler((math.radians(70), 0, math.radians(-50)))
    return g


def rybka(n):
    m, mp = S.mat_prosty(n + "Rybka", "FF9A3C", 0.5), S.mat_prosty(n + "Pletwa", "FF6B6B", 0.5)
    oko = S.mat_prosty(n + "OkoRybki", "1E1830", 0.3)
    c = S.kula(n + "Cialo", 0.2, m, (0, 0, 0), 18, (1.35, 0.6, 0.95))
    og = S.ksztalt_2d(n + "Ogon", [(0, 0), (-0.2, 0.17), (-0.13, 0), (-0.2, -0.17)], 0.05, mp)
    og.location, og.rotation_euler = (-0.22, 0, 0), Euler((math.radians(90), 0, 0))
    S.obrys(c, 0.014)
    g = _grupa(n + "ZgubaRybka", c, og, S.kula(n + "Oko1", 0.035, oko, (0.16, -0.1, 0.04), 10), S.kula(n + "Oko2", 0.035, oko, (0.16, 0.1, 0.04), 10))
    g.rotation_euler = Euler((0, -0.3, -0.5))
    return g


def plakietka(n):
    """Pomarańczowa tabliczka z napisem; leży w XY, przód +Z (obracana przodem do −Y)."""
    m, mc, mb = S.mat_prosty(n + "Plakietka", POM, 0.55), S.mat_prosty(n + "PlakietkaBrzeg", POM_C, 0.6), S.mat_prosty(n + "PlakietkaNapis", "FFF7E6", 0.6, emis="FFF7E6", emis_moc=0.25)

    def tab(nazwa, w, h, g, z, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z))
        o = bpy.context.active_object
        o.name, o.scale = nazwa, (w, h, g)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        f = o.modifiers.new("Faza", "BEVEL")
        f.width, f.segments = min(0.05, g * 0.45), 3
        o.data.materials.append(mat)
        return o
    a, b = tab(n + "PlBrzeg", 1.0, 0.56, 0.07, 0, mc), tab(n + "PlTlo", 0.9, 0.46, 0.05, 0.03, m)
    S.obrys(a, 0.018)
    cu = bpy.data.curves.new(n + "Napis", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size, cu.extrude, cu.offset = "LOST &\nFROZEN", "CENTER", "CENTER", 0.21, 0.008, 0.006
    cu.space_line = 0.85
    t = S.podlacz(bpy.data.objects.new(n + "Napis", cu))
    t.data.materials.append(mb)
    t.location = (0, 0, 0.062)
    sr = [S.kula(n + "Nit%d" % i, 0.03, mb, (x, y, 0.06), 8) for i, (x, y) in enumerate(((-0.4, 0.18), (0.4, 0.18), (-0.4, -0.18), (0.4, -0.18)))]
    return _grupa(n + "Plakietka", a, b, t, *sr)


# ------------------------------------------------------------------ gniazdo
def kra(nazwa, r, gr, mat, mat_c, loc, ziarno, m_sl=None):
    """Płaska tafla o nierównym obrysie, jaśniejszy wierzch i pierścień słojów."""
    rr = random.Random(ziarno)
    boki = 7
    pts = [((r * rr.uniform(0.85, 1.12)) * math.cos(2 * math.pi * i / boki + rr.uniform(-0.15, 0.15)), (r * rr.uniform(0.85, 1.12)) * math.sin(2 * math.pi * i / boki + rr.uniform(-0.15, 0.15)))
           for i in range(boki)]
    a = _bryla(nazwa, pts, [gr] * boki, mat, 0.03)
    b = _bryla(nazwa + "Wierzch", [(x * 0.9, y * 0.9) for x, y in pts], [gr * 0.25] * boki, mat_c, 0.02)
    S.obrys(a, 0.02)
    b.location = (0, 0, gr * 0.86)
    b.parent = a
    if m_sl:
        for k in (0.62, 0.36):
            bpy.ops.mesh.primitive_torus_add(major_radius=r * k, minor_radius=0.018, major_segments=20, minor_segments=5, location=(0, 0, gr * 1.12))
            t = bpy.context.active_object
            t.data.materials.append(m_sl)
            t.parent = a
    a.location = loc
    a.rotation_euler = Euler((rr.uniform(-0.09, 0.09), rr.uniform(-0.09, 0.09), rr.uniform(0, 6)))
    return a


def mech(n, x, y, r, m1, m2):
    S.obrys(S.kula(n + "Mech", r, m1, (x, y, r * 0.35), 20, (1, 1, 0.72)), 0.018)
    for i in range(5):
        a = R.uniform(0, 6.28)
        S.kula(n + "MechK", r * R.uniform(0.3, 0.42), m2 if i % 2 else m1, (x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a), r * R.uniform(0.5, 0.8)), 12)


def gniazdo_lodowiec(n, x):
    m = lambda k, kol, r=0.6, **e: S.mat_prosty(n + k, kol, r, **e)
    m_l1, m_l2, m_cz, m_sl = m("Kra", "4FA9DA", 0.3), m("Kra2", "3A86C4", 0.3), m("KraWierzch", "D6F1FC"), m("Sloj", "7CC6E8")
    S.obrys(S.kula(n + "Podstawa", 1.12, m("Snieg", "F3FAFF", 0.7), (x, 0, 0.06), 32, (1, 1, 0.24)), 0.02)
    for i in range(11):                                        # krąg kier: dolny szeroki, na nim kilka mniejszych z tyłu
        a = 2 * math.pi * i / 11 + R.uniform(-0.08, 0.08)
        r = R.uniform(0.36, 0.46)
        kra(n + "Kra%d" % i, r, 0.2, m_l1 if i % 2 else m_l2, m_cz, (x + 1.32 * math.cos(a), 1.32 * math.sin(a), 0.02), i, m_sl if i % 3 == 0 else None)
    for i, az in enumerate((22, 60, 118, 158, 196)):
        a = math.radians(az)
        kra(n + "KraG%d" % i, 0.3, 0.17, m_l2 if i % 2 else m_l1, m_cz, (x + 1.42 * math.cos(a), 1.42 * math.sin(a), 0.23), 30 + i)
    m1, m2 = m("Mech", "5E9440", 0.9), m("Mech2", "93C254", 0.9)
    for az, odl, r in ((206, 1.62, 0.26), (236, 1.72, 0.17), (318, 1.66, 0.24), (345, 1.6, 0.15), (78, 1.6, 0.25)):
        a = math.radians(az)
        mech(n, x + odl * math.cos(a), odl * math.sin(a), r, m1, m2)
    m_pl, m_sr = m("Kwiatek", "FFFFFF"), m("KwiatekSr", "FFC83A")
    for az, odl, z in ((203, 1.7, 0.25), (320, 1.72, 0.23), (232, 1.76, 0.17)):
        a = math.radians(az)
        px, py = x + odl * math.cos(a), odl * math.sin(a)
        for i in range(5):
            b = 2 * math.pi * i / 5
            S.kula(n + "Platek", 0.045, m_pl, (px + 0.06 * math.cos(b), py - 0.03, z + 0.06 * math.sin(b)), 10)
        S.kula(n + "SrKwiatka", 0.036, m_sr, (px, py - 0.06, z), 10)
    # chorągiewka wyprawy z tyłu po lewej
    m_kij, m_fl, m_fl2 = m("Kij", "8A5F3E", 0.8), m("Flaga", POM), m("Flaga2", "FFF1D8")
    fx, fy, h = x - 1.35, 0.62, 1.95
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.035, depth=h, location=(fx, fy, h / 2))
    kij = bpy.context.active_object
    kij.data.materials.append(m_kij)
    S.obrys(kij, 0.014)
    S.obrys(S.kula(n + "Galka", 0.06, m_fl2, (fx, fy, h + 0.03), 12), 0.012)
    for i, (sk, mm) in enumerate(((1.0, m_fl), (0.55, m_fl2))):
        t = S.ksztalt_2d(n + "Flaga%d" % i, [(0, 0.24 * sk), (0.66 * sk, 0.0), (0, -0.24 * sk)], 0.025, mm)
        t.location = (fx - 0.03, fy - 0.004 * i, h - 0.27)
        t.rotation_euler = Euler((math.pi / 2, math.radians(8), math.radians(12) + math.pi))
        S.obrys(t, 0.012)
    return []


S.BIOM["lodowiec"] = LODOWIEC
S.GNIAZDA["lodowiec"] = gniazdo_lodowiec
