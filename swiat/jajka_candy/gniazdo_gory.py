# -*- coding: utf-8 -*-
"""Gniazdo i czapa śniegu jajka Gór (Peak Egg) — PROPOZYCJA (Paweł 21.12.2026: „zbudować jajko gór, animacje oraz pety
tego jaja”; B&C/Gra/Góry — plan krainy (propozycja).md, §5). Rejestruje się w scena.py jako biom „gory”, tak jak
gniazdo_pustynia.py.

- gniazdo: kopczyk — krąg z ułożonych liliowych głazów (dwa piętra, na kilku płaty śniegu), w środku kępa hali,
  szarotki, wrzos, dwie chorągiewki na patykach (na jednej mały dzwonek z brązu);
- czapa: osobna bryła bitej śmietany na czubku jaja (spływa językami po dachówkach, na wierzchu zawijas jak gałka
  lodów). W scence wyklucia czapa wylatuje w górę przy wybuchu (osobny obiekt, nie część skorupy).
"""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scena as S

K = S.K
GORY = dict(energia="E2F4FF", wnetrze="F2F8FF", odlamek="CFEFFF", drzazga="8E86C8", skorupka="ECE9FA", ziemia="86CC72",
            polana="74BE66", baza=0.3, moc=0.45)
SNIEG, SNIEG_CIEN = "FCFBFF", "C9E2FF"
R = random.Random(2112)


# ------------------------------------------------------------------ czapa śniegu
def _jezyki(alfa):
    """Jak daleko (θ) spływa czapa w danym azymucie: równy brzeg ok. 0,5 + języki o różnej długości."""
    th = 0.5 + 0.035 * math.sin(7 * alfa + 0.4)
    for srodek, dl, szer in ((0.3, 0.3, 0.2), (1.25, 0.18, 0.16), (2.05, 0.36, 0.17), (2.95, 0.22, 0.2), (3.55, 0.27, 0.15),
                             (4.4, 0.15, 0.14), (5.15, 0.32, 0.18), (5.85, 0.2, 0.15)):
        d = (alfa - srodek + math.pi) % (2 * math.pi) - math.pi
        th += dl * math.exp(-(d / szer) ** 4)
    return th


def czapa_sniegu(n, baza):
    """Czapa z bitej śmietany na czubku jaja (Blender: Z w górę, przód −Y). baza = wysokość dna jaja."""
    m = S.mat_prosty(n + "Snieg", SNIEG, 0.55)
    me = bpy.data.meshes.new(n + "Czapa")
    bm = bmesh.new()
    NA, NT = 96, 22
    sr = Vector(S.b3(K.srodek()))
    siatka = []
    for j in range(NT + 1):
        rz = []
        for i in range(NA):
            a = 2 * math.pi * i / NA
            te = _jezyki(a)
            u = j / NT
            th = max(0.001, te * u)
            p = Vector(S.b3(K.punkt(th, a)))
            nrm = (p - sr).normalized()
            # grubość: pełna na górze, łagodnie zanika na brzegu (zaokrąglony brzeg jak spływający krem)
            g = 0.13 * math.sqrt(max(0.0, 1 - u ** 3)) + 0.012
            g *= 1 + 0.18 * math.sin(5 * a + 3 * u) * u        # nierówna, ręcznie nałożona
            rz.append(bm.verts.new(p + nrm * g))
        siatka.append(rz)
    gora = bm.verts.new(Vector(S.b3(K.punkt(0.0, 0.0))) + Vector((0, 0, 0.142)))
    for i in range(NA):
        k = (i + 1) % NA
        bm.faces.new((gora, siatka[1][i], siatka[1][k]))
        for j in range(1, NT):
            bm.faces.new((siatka[j][i], siatka[j + 1][i], siatka[j + 1][k], siatka[j][k]))
    # spód czapy (przylega do skorupy) — zamyka bryłę, żeby obrys był szczelny
    dno = [bm.verts.new(Vector(S.b3(K.punkt(_jezyki(2 * math.pi * i / NA) * 1.0, 2 * math.pi * i / NA))))
           for i in range(NA)]
    for i in range(NA):
        k = (i + 1) % NA
        bm.faces.new((siatka[NT][i], dno[i], dno[k], siatka[NT][k]))
    bm.faces.new(list(reversed(dno)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    czapa = S.podlacz(bpy.data.objects.new(n + "Czapa", me))
    czapa.data.materials.append(m)
    S.obrys(czapa, 0.035)
    czapa.location = (0, 0, baza - K.DOL)
    # zawijas na czubku: trzy coraz mniejsze zwoje bitej śmietany i ostry czubek
    top = Vector(S.b3(K.punkt(0.0, 0.0))) + Vector((0, 0, baza - K.DOL + 0.1))
    for i, (r, h, dx) in enumerate(((0.36, 0.17, 0.0), (0.27, 0.15, 0.03), (0.17, 0.13, -0.02))):
        z = sum(x[1] for x in ((0.36, 0.17), (0.27, 0.15), (0.17, 0.13))[:i]) * 0.78
        zw = S.kula(n + "Zwoj%d" % i, r, m, top + Vector((dx, 0, z)), 28, (1, 1, h / r))
        S.obrys(zw, 0.03)
        zw.parent = czapa
        zw.location = top + Vector((dx, 0, z)) - czapa.location
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.1, radius2=0.0, depth=0.2, location=top + Vector((0.0, 0, 0.42)))
    cz = bpy.context.active_object
    cz.name = n + "Czubek"
    cz.data.materials.append(m)
    for p in cz.data.polygons:
        p.use_smooth = True
    cz.rotation_euler = Euler((0, math.radians(-14), 0))
    S.obrys(cz, 0.02)
    cz.parent = czapa
    cz.location = cz.location - czapa.location
    return czapa


# ------------------------------------------------------------------ gniazdo
def glaz(nazwa, r, mat, loc, spl=(1, 1, 0.72), ziarno=0):
    """Głaz w fasetach: zniekształcona ikosfera z płaskimi ściankami i lekką fazą."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=loc)
    ob = bpy.context.active_object
    ob.name = nazwa
    rr = random.Random(ziarno)
    for v in ob.data.vertices:
        v.co *= 1 + rr.uniform(-0.13, 0.1)
    ob.scale = spl
    ob.rotation_euler = Euler((rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), rr.uniform(0, 6.28)))
    ob.data.materials.append(mat)
    b = ob.modifiers.new("Faza", "BEVEL")
    b.width, b.segments = r * 0.08, 2
    S.obrys(ob, 0.02)
    return ob


def szarotka(n, r, m_pl, m_sr, loc, rot):
    """Szarotka: osiem wąskich, puchatych płatków i żółty środek z kulek."""
    rodzic = S.podlacz(bpy.data.objects.new(n + "Szarotka", None))
    for i in range(8):
        p = S.lisc(n + "SzPlatek", r * (1.0 if i % 2 else 0.8), r * 0.3, m_pl, 20)
        p.rotation_euler = Euler((math.radians(14), 0, 2 * math.pi * i / 8), "ZXY")
        p.parent = rodzic
    for dx, dy in ((0, 0), (0.09, 0.05), (-0.08, 0.06), (0.02, -0.09)):
        k = S.kula(n + "SzSrodek", r * 0.14, m_sr, (dx * r, dy * r, r * 0.12), 12)
        k.parent = rodzic
    rodzic.location, rodzic.rotation_euler = loc, rot
    return rodzic


def wrzos(n, x, y, h, m_lod, m_kw, m_kw2):
    """Kępka wrzosu: trzy łodyżki z gronkami fioletowych kuleczek."""
    for k in range(3):
        a = R.uniform(0, 6.28)
        dx, dy = 0.07 * math.cos(a), 0.07 * math.sin(a)
        wys = h * R.uniform(0.75, 1.1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=wys, location=(x + dx, y + dy, wys / 2))
        lod = bpy.context.active_object
        lod.data.materials.append(m_lod)
        lod.rotation_euler = Euler((R.uniform(-0.25, 0.25), R.uniform(-0.25, 0.25), 0))
        for i in range(7):
            t = 0.35 + 0.65 * i / 6
            kk = S.kula(n + "Wrzos", 0.055 * (1.15 - 0.5 * t), m_kw if (i + k) % 3 else m_kw2,
                        (x + dx + R.uniform(-0.04, 0.04), y + dy + R.uniform(-0.04, 0.04), wys * t), 10)
            S.obrys(kk, 0.008)


def choragiewka(n, x, y, h, kolory, m_kij, dzwonek=None, zn=1):
    """Patyk z trójkątną chorągiewką (dwa kolory w pasy) i opcjonalnym dzwonkiem."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.035, depth=h, location=(x, y, h / 2))
    kij = bpy.context.active_object
    kij.name = n + "Kij"
    kij.data.materials.append(m_kij)
    kij.rotation_euler = Euler((math.radians(-4), math.radians(5), 0))
    S.obrys(kij, 0.014)
    S.obrys(S.kula(n + "Galka", 0.06, m_kij, (x + 0.07, y + 0.06, h + 0.02), 12), 0.012)
    for i, (kol, sk) in enumerate(zip(kolory, (1.0, 0.62))):
        t = S.ksztalt_2d(n + "Flaga%d" % i, [(0, 0.22 * sk), (0.62 * sk, 0.0), (0, -0.22 * sk)], 0.025, kol)
        t.location = (x + 0.06 * zn, y + 0.06 - 0.003 * i, h - 0.26)
        t.rotation_euler = Euler((math.pi / 2, math.radians(-8) * zn, math.radians(-12) * zn + (0 if zn > 0 else math.pi)))
        S.obrys(t, 0.012)
    if dzwonek:
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.11, radius2=0.05, depth=0.16, location=(x + 0.04, y - 0.05, h - 0.6))
        d = bpy.context.active_object
        d.name = n + "Dzwonek"
        d.data.materials.append(dzwonek)
        for p in d.data.polygons:
            p.use_smooth = True
        S.obrys(d, 0.012)
        S.kula(n + "Serce", 0.035, dzwonek, (x + 0.04, y - 0.05, h - 0.7), 10)


def gniazdo_gory(n, x):
    m = lambda k, kol, r=0.8, **e: S.mat_prosty(n + k, kol, r, **e)
    m_g1, m_g2, m_g3 = m("Glaz", "9187C6", 0.85), m("Glaz2", "7C74B4", 0.85), m("Glaz3", "A89FD6", 0.85)
    m_sn = m("SniegGn", SNIEG, 0.55)
    # kępa hali w środku (jajko na niej siedzi)
    S.obrys(S.kula(n + "Hala", 1.02, m("Hala", "5FB34E", 0.9), (x, 0, 0.12), 32, (1, 1, 0.26)), 0.02)
    for i in range(16):                                        # trawka wystająca spomiędzy głazów
        a = 2 * math.pi * i / 16 + R.uniform(-0.1, 0.1)
        l = S.lisc(n + "Trawa%d" % i, R.uniform(0.32, 0.5), 0.1, m("Trawa", "3E9C45", 0.7) if i % 2 else m("Trawa2", "6CC255", 0.7), -20)
        l.location = (x + 0.86 * math.cos(a), 0.86 * math.sin(a), 0.2)
        l.rotation_euler = Euler((math.radians(R.uniform(18, 34)), 0, a - math.pi / 2), "ZXY")
    # krąg głazów: dolne piętro gęsto, górne tylko z tyłu i po bokach (przód odsłania jajo)
    for i in range(13):
        a = 2 * math.pi * i / 13 + R.uniform(-0.06, 0.06)
        r = R.uniform(0.27, 0.34)
        g = glaz(n + "Glaz%d" % i, r, (m_g1, m_g2, m_g3)[i % 3], (x + 1.13 * math.cos(a), 1.13 * math.sin(a), r * 0.55), ziarno=i)
        if i in (2, 5, 9, 11):                                 # płat śniegu na wierzchu
            S.obrys(S.kula(n + "SniegG%d" % i, r * 0.78, m_sn, (x + 1.13 * math.cos(a), 1.13 * math.sin(a), r * 1.0), 20,
                           (1, 1, 0.38)), 0.016)
    for i, az in enumerate((28, 62, 98, 136, 168, 200)):       # górne piętro (azymut 270 = przód)
        a = math.radians(az)
        r = R.uniform(0.2, 0.25)
        glaz(n + "GlazG%d" % i, r, (m_g3, m_g1, m_g2)[i % 3], (x + 1.08 * math.cos(a), 1.08 * math.sin(a), 0.42 + r * 0.35), ziarno=40 + i)
        if i % 2 == 0:
            S.obrys(S.kula(n + "SniegGG%d" % i, r * 0.75, m_sn, (x + 1.08 * math.cos(a), 1.08 * math.sin(a), 0.42 + r * 0.85), 18,
                           (1, 1, 0.4)), 0.014)
    # mały kopczyk z trzech kamieni z przodu po lewej
    for k, (r, z) in enumerate(((0.2, 0.12), (0.15, 0.33), (0.1, 0.5))):
        glaz(n + "Kopczyk%d" % k, r, (m_g2, m_g1, m_g3)[k], (x - 1.45, -0.95, z), (1, 1, 0.62), ziarno=70 + k)
    # szarotki i wrzos przed głazami
    m_pl, m_sr = m("SzPlatki", "F4F2EC", 0.7), m("SzSrodek", "F2C230", 0.6)
    for az, odl, r, z in ((248, 1.5, 0.2, 0.08), (300, 1.55, 0.17, 0.08), (226, 1.62, 0.14, 0.06), (322, 1.45, 0.13, 0.25)):
        a = math.radians(az)
        szarotka(n, r, m_pl, m_sr, (x + odl * math.cos(a), odl * math.sin(a), z), Euler((math.radians(55), 0, math.radians((az - 270) * 0.6))))
    m_lod, m_kw, m_kw2 = m("WrzosLod", "4E8A3E", 0.7), m("Wrzos", "A764D8", 0.6), m("Wrzos2", "C98BEF", 0.6)
    for az, odl in ((212, 1.5), (284, 1.68), (334, 1.62), (258, 1.75)):
        a = math.radians(az)
        wrzos(n, x + odl * math.cos(a), odl * math.sin(a), 0.42, m_lod, m_kw, m_kw2)
    # dwie chorągiewki z tyłu po bokach; na prawej dzwonek
    m_kij = m("Kij", "8A5A3A", 0.8)
    choragiewka(n + "L", x + 1.25, 0.65, 1.75, (m("FlagaC", "E8414E", 0.6), m("FlagaZ", "FFD23D", 0.6)), m_kij)
    choragiewka(n + "P", x - 1.25, 0.6, 1.55, (m("FlagaN", "2FA8E6", 0.6), m("FlagaK", "FFF4DC", 0.6)), m_kij,
                dzwonek=m("Dzwonek", "E8B04A", 0.3), zn=-1)
    return []


S.BIOM["gory"] = GORY
S.GNIAZDA["gory"] = gniazdo_gory
