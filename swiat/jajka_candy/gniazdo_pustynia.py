# -*- coding: utf-8 -*-
"""Gniazdo jajka Pustyni (Desert Egg, wariant B „Pyramid Tiles”, D-293) dla eksportu do gry (swiat/jajka_candy/eksport.py).
Bryły gniazda (cokół z fryzem, kopczyk piasku, agawa, kaktusy z kwiatami, słoneczne kryształy) skopiowane 1:1 z
swiat/pustynia_potwory/jajko_blender.py (tam podgląd obu wariantów); tu rejestrują się w scena.py jako biom „pustynia”.
Tekstury: tekstury/pustynia_kolor.png i pustynia_blask.png = swiat/pustynia_potwory/tekstury/pustynia_b_*.png.
"""
import math

import bmesh
import bpy
from mathutils import Euler

import scena as S

PUSTYNIA = dict(energia="46ECD6", wnetrze="FFF0D6", odlamek="FFB43C", drzazga="E8703F", skorupka="FFE3B3", ziemia="F2C98C",
                polana="FFE9C0", baza=0.36, moc=0.4)


def kulka_kaktusa(n, r, h, m, loc):
    """Pękata kulka kaktusa z żebrami (bryła obrotowa o falującym promieniu)."""
    bm = bmesh.new()
    ile, rz = 9, 8
    pier = []
    for j in range(1, rz):
        f = math.pi * j / rz
        pier.append([bm.verts.new((r * math.sin(f) * (1 - 0.15 * (i % 2)) * math.cos(math.pi * i / ile), r * math.sin(f) * (1 - 0.15 * (i % 2)) * math.sin(math.pi * i / ile), h / 2 * math.cos(f)))
                     for i in range(2 * ile)])
    g, d = bm.verts.new((0, 0, h / 2)), bm.verts.new((0, 0, -h / 2))
    for i in range(2 * ile):
        k = (i + 1) % (2 * ile)
        bm.faces.new((g, pier[0][i], pier[0][k]))
        bm.faces.new((d, pier[-1][k], pier[-1][i]))
        for a, b in zip(pier, pier[1:]):
            bm.faces.new((a[i], b[i], b[k], a[k]))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    ob = S.podlacz(bpy.data.objects.new(n, me))
    ob.data.materials.append(m)
    ob.location = loc
    S.obrys(ob, 0.016)
    return ob


def gniazdo_pustynia(n, x):
    """Cokół z warstw piaskowca z fryzem, kopczyk piasku, agawa z tyłu, kaktusy z różowymi kwiatami, słoneczne kryształy."""
    m = lambda k, kol, r=0.7, **e: S.mat_prosty(n + k, kol, r, **e)
    for ob in (S.walec(n + "Cokol", 1.16, 0.3, 0.0, m("Cokol", "E2703F", 0.8)), S.walec(n + "CokolPas", 1.2, 0.17, 0.07, m("Pas", "F5B53A", 0.6), faza=0.015),
               S.walec(n + "CokolBlat", 1.22, 0.13, 0.27, m("Blat", "FFDDA0", 0.8))):
        ob.location.x = x
    m_t = m("Trojkat", "12A79B", 0.6)
    for i in range(22):
        a = 2 * math.pi * i / 22
        t = S.ksztalt_2d(n + "Trojkat", [(-0.12, -0.065), (0.12, -0.065), (0, 0.07)], 0.02, m_t)
        t.location = (x + 1.205 * math.cos(a), 1.205 * math.sin(a), 0.155)
        t.rotation_euler = Euler((math.pi / 2, 0, a + math.pi / 2))
    S.obrys(S.kula(n + "Piasek", 0.86, m("Piasek", "F7C268", 0.9), (x, 0, 0.38), 28, (1, 1, 0.17)), 0.016)
    m1, m2 = m("Agawa", "1FA377", 0.5), m("Agawa2", "5CCB8E", 0.5)
    for i, (dx, y, z, dl, bok, poch) in enumerate(((-0.95, 0.35, 0.2, 1.75, -30, 82), (0.95, 0.35, 0.2, 1.75, 30, 82), (-1.05, 0.1, 0.12, 1.5, -56, 76), (1.05, 0.1, 0.12, 1.5, 56, 76),
                                                   (-1.1, -0.35, 0.08, 1.15, -80, 62), (1.1, -0.35, 0.08, 1.15, 80, 62), (-0.6, 0.6, 0.3, 1.9, -13, 86), (0.6, 0.6, 0.3, 1.9, 13, 86))):
        l = S.lisc(n + "Lisc%d" % i, dl, dl * 0.17, m2 if i % 4 in (1, 2) else m1, -26)
        l.location = (x + dx, y, z)
        l.rotation_euler = Euler((math.radians(poch), math.radians(bok), 0))
    m_k, m_kj = m("Kaktus", "2DBB83", 0.6), m("Kaktus2", "6FE0AC", 0.6)
    m_pl = m("Platki", "F2457E", 0.5, emis="F2457E", emis_moc=0.12)
    m_sr = m("Slupek", "FFC61E", 0.5)
    for az, odl, r, pietra in ((222, 1.5, 0.36, 3), (318, 1.52, 0.4, 1), (338, 1.72, 0.25, 2), (246, 1.62, 0.2, 1)):
        a = math.radians(az)
        px, py, z = x + odl * math.cos(a), odl * math.sin(a), 0.0
        for k in range(pietra):
            q = r * (1 - 0.16 * k)
            z += q * 0.78
            kulka_kaktusa(n + "Kaktus", q, q * 1.9, m_kj if k % 2 else m_k, (px + 0.04 * k, py, z))
            z += q * 0.68
        kw = S.kwiat(n, r * 0.85, m_pl, m_sr)
        kw.location = (px + 0.04 * pietra - 0.02, py - 0.05, z + (0.3 if pietra == 1 else 0.14) * r)
        kw.rotation_euler = Euler((math.radians(34), 0, 0))
    m_kr, m_kr2 = m("Krysztal", "FF9A2E", 0.25, emis="FF8A1E", emis_moc=0.7), m("Krysztal2", "FFC93C", 0.25, emis="FFB01E", emis_moc=0.6)
    for az, odl, h, ry, mm in ((262, 1.6, 0.46, -10, m_kr), (272, 1.72, 0.3, 12, m_kr2), (293, 1.62, 0.36, 10, m_kr), (203, 1.75, 0.34, -16, m_kr2)):
        S.na_okregu(S.krysztal(n + "Krysztal", h, h * 0.25, mm), x, az, odl, 0.02, Euler((math.radians(6), math.radians(ry), 0.4)))


S.BIOM["pustynia"] = PUSTYNIA
S.GNIAZDA["pustynia"] = gniazdo_pustynia
