# -*- coding: utf-8 -*-
"""Blender (bez okna): scenka wyklucia jajka Gór (Peak Egg) — PROPOZYCJA (Paweł 21.12.2026: „coś na wzór poprzednich
animacji, ale też coś dodać, żeby się wyróżniała dla danej strefy”). Te same etapy co scena.py (jajka Lasu, Bagna,
Dżungli), a do nich górskie akcenty z B&C/Gra/Góry — plan krainy (propozycja).md, §5:

1. drży — przy każdym kliknięciu z czapy sypie się śnieg;
2. pęknięcia — wzdłuż szczelin rosną kryształki szronu, z wełnianego pasa wyłażą nitki („pruje się”);
3. mocny blask — z czubka bucha zimna para, śnieg wokół gniazda unosi się w górę;
4. zamieć — wokół skorupy krążą płatki śniegu, z bieli przechodzą w kolor rzadkości, krąg się zacieśnia;
5. wybuch — czapa śniegu wylatuje wysoko w górę i koziołkuje;
6. kto to? — świecąca sylwetka peta w zaspie śniegu; zaspa rozsypuje się przy odsłonie.

    blender -b --factory-startup --python swiat/jajka_candy/scena_gory.py -- gory_x1_legendary swiat/jajka_candy/klatki/gory_x1_legendary
    python swiat/jajka_candy/film.py gory_x1_legendary
Układy: gory_x1_<common … legendary>, gory_x2, gory_x3 (jak w scena.py).
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)

import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import scena as S  # noqa: E402
import gniazdo_gory as G  # noqa: E402

K = S.K
PETY_GOR = ("swistaczek", "owieczka_chmurka", "pandka", "irbis", "yeti_maluch")
S.PULA["gory"] = PETY_GOR
for _i, _n in enumerate(("common", "uncommon", "rare", "epic", "legendary")):
    S.UKLADY["gory_x1_" + _n] = dict(biom="gory", jajka=[(0.0, list(S.RANGA)[_i], PETY_GOR[_i])], kamera=S.KAM1)
S.UKLADY["gory_x2"] = dict(biom="gory", jajka=[(-1.75, "pospolity", PETY_GOR[0]), (1.75, "rzadki", PETY_GOR[2])], kamera=S.KAM2)
S.UKLADY["gory_x3"] = dict(biom="gory", jajka=[(-3.3, "zwykly", PETY_GOR[1]), (0.0, "legendarny", PETY_GOR[4]), (3.3, "epicki", PETY_GOR[3])],
                           kamera=S.KAM3)
_jajko = S.jajko


def plat(n, r, mat):
    """Płatek śniegu jako płaski sześciokąt (tani, czytelny z daleka; bez kolczastych gwiazdek)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=r * 0.25)
    ob = bpy.context.active_object
    ob.name = n
    ob.data.materials.append(mat)
    return ob


def jajko_gory(nr, x, rzadkosc, pet, wybuch, kliki, kam, koniec, LOT):
    wynik = _jajko(nr, x, rzadkosc, pet, wybuch, kliki, kam, koniec, LOT)
    n, B = "J%d" % nr, wybuch
    ef = S.EFEKT[rzadkosc]
    S2, S3, S4, ODS = S.S2, S.S3, S.S4, S.ODSLONA
    jajo = bpy.data.objects[n + "Jajo"]
    srodek = Vector((x, 0.0, S.BAZA_Z + 1.35))
    czubek = Vector((x, 0.0, S.BAZA_Z + K.WYS + 0.15))
    m_sn = S.mat_prosty(n + "SniegFx", "FFFFFF", 0.5, emis="EAF6FF", emis_moc=0.6)

    # ---- czapa śniegu: siedzi na czubku, drży z jajem, w etapach 3–4 lekko się unosi, przy wybuchu wylatuje w górę
    czapa = G.czapa_sniegu(n, S.BAZA_Z)
    czapa.parent = jajo
    p0 = Vector((0, 0, -K.DOL))
    S.klucz(czapa, "location", 1, p0)
    for f in range(S3, B + 1, 2):
        roz = S.stan_jaja(f, B, kliki)[5]
        S.klucz(czapa, "location", f, p0 + Vector((0, 0, roz * 0.6)))
    S.klucz(czapa, "rotation_euler", B, Euler((0, 0, 0)))
    for f in range(B + 1, B + 34, 2):
        t = (f - B) / S.FPS
        S.klucz(czapa, "location", f, p0 + Vector((0.9 * t, 3.2 * t, 9.5 * t - 4.0 * t * t)))
        S.klucz(czapa, "rotation_euler", f, Euler((2.6 * t, -4.2 * t, 1.5 * t)))
    S.klucz(czapa, "scale", B + 8, (1, 1, 1))
    S.klucz(czapa, "scale", B + 26, (0, 0, 0))

    # ---- 1: przy każdym kliknięciu z czapy sypie się śnieg (więcej przy każdym kolejnym)
    for i, p in enumerate(kliki):
        S.iskry(n + "SniegKlik%d" % i, 6 + 2 * i, czubek + Vector((0, 0, -0.35)), p, p + 2, (0.5, 1.1), m_sn, (16, 24), 5.0, (0.05, 0.09))

    # ---- 2: kryształki szronu rosną na skorupie, wełniany pas się pruje (nitki)
    m_sz = S.mat_prosty(n + "Szron", "BFEFFF", 0.2, emis="9FE6FF", emis_moc=1.2)
    for i in range(10):
        a = 2 * math.pi * i / 10 + S.R.uniform(-0.2, 0.2)
        th = S.R.uniform(1.15, 2.2)
        pt = Vector(S.b3(K.punkt(th, a + math.pi)))
        kr = S.krysztal(n + "Szron%d" % i, S.R.uniform(0.18, 0.3), 0.06, m_sz)
        kr.parent = jajo
        kr.location = pt + Vector((0, 0, -K.DOL))
        kr.rotation_euler = (pt - Vector(S.b3(K.srodek()))).to_track_quat("Z", "Y").to_euler()
        f0 = S2 + i * max(1, (S3 - S2) // 12)
        S.klucz(kr, "scale", f0 - 1, (0, 0, 0))
        S.klucz(kr, "scale", f0 + 4, (1.25, 1.25, 1.25))
        S.klucz(kr, "scale", f0 + 7, (1, 1, 1))
        S.klucz(kr, "scale", B, (1, 1, 1))
        S.klucz(kr, "scale", B + 2, (0, 0, 0))
    m_ni = S.mat_prosty(n + "Nitka", "D62C3E", 0.7)
    for i, (az, dl) in enumerate(((-0.35, 0.55), (0.25, 0.42), (2.7, 0.5))):
        pt = Vector(S.b3(K.punkt(1.92, az + math.pi))) + Vector((0, 0, -K.DOL))
        na = (pt - Vector((0, 0, pt.z))).normalized()
        pk = [pt, pt + na * 0.12 + Vector((0, 0, -dl * 0.35)), pt + na * 0.22 + Vector((0.05, 0, -dl * 0.7)), pt + na * 0.26 + Vector((-0.03, 0, -dl))]
        ni = S.rura(n + "Nitka%d" % i, pk, 0.022, m_ni)
        ni.parent = jajo
        f0 = S2 + 4 + i * 5
        S.klucz(ni, "scale", f0 - 1, (0, 0, 0))
        S.klucz(ni, "scale", f0 + 5, (1, 1, 1))
        S.klucz(ni, "scale", B, (1, 1, 1))
        S.klucz(ni, "scale", B + 2, (0, 0, 0))

    # ---- 3: zimna para z czubka, śnieg wokół gniazda unosi się
    for i in range(6):
        m_p, a_p = S.mat_miekki(n + "Para%d" % i, "F4FBFF", 1.1, "fresnel", 1.2)
        pu = S.kula(n + "Para%d" % i, 0.32, m_p, czubek, 16)
        f0 = S3 + i * max(2, (B - S3) // 7)
        dx = S.R.uniform(-0.35, 0.35)
        S.klucz(pu, "location", f0, czubek + Vector((dx * 0.3, 0, -0.1)))
        S.klucz(pu, "location", f0 + 26, czubek + Vector((dx, 0, 1.3)))
        S.klucz(pu, "scale", f0, (0.4, 0.4, 0.4))
        S.klucz(pu, "scale", f0 + 26, (1.6, 1.6, 1.3))
        S.wk(a_p, f0 - 1, 0.0)
        S.wk(a_p, f0 + 3, 0.55)
        S.wk(a_p, f0 + 26, 0.0)
    for _ in range(18):
        a = S.R.uniform(0, 2 * math.pi)
        r0 = S.R.uniform(1.0, 1.9)
        d = S.drobina(n + "SniegW", S.R.uniform(0.035, 0.06), m_sn)
        f0 = S.R.randint(S3, max(S3 + 1, S4))
        zy = S.R.randint(30, 46)
        S.klucz(d, "scale", f0 - 1, (0, 0, 0))
        S.klucz(d, "scale", f0 + 3, (1, 1, 1))
        S.klucz(d, "scale", f0 + zy - 6, (1, 1, 1))
        S.klucz(d, "scale", f0 + zy, (0, 0, 0))
        for f in range(f0, f0 + zy + 1, 3):
            t = (f - f0) / float(zy)
            S.klucz(d, "location", f, Vector((x + r0 * math.cos(a + t), r0 * math.sin(a + t), 0.15 + 1.6 * t)))

    # ---- 4: zamieć — płatki krążą wokół skorupy, krąg się zacieśnia, barwa z bieli przechodzi w kolor rzadkości
    m_pl = S.mat_prosty(n + "Platek", "FFFFFF", 0.4, emis="FFFFFF", emis_moc=1.4)
    bp = m_pl.node_tree.nodes["Principled BSDF"]
    kol = ef["kolor"] if S.RANGA[rzadkosc] else "DFF4FF"
    for f, k in ((S4 - 1, "FFFFFF"), (S4 + (B - S4) // 2, kol), (B, kol)):
        S.kk(bp.inputs["Base Color"], f, k)
        S.kk(bp.inputs["Emission Color"], f, k)
    ile = 18 + 4 * S.RANGA[rzadkosc]
    for i in range(ile):
        pl = plat(n + "Zamiec%d" % i, S.R.uniform(0.06, 0.1), m_pl)
        a0, h0 = 2 * math.pi * i / ile, S.R.uniform(0.25, 2.6)
        r_start, w = S.R.uniform(1.45, 1.85), S.R.uniform(0.16, 0.24)
        f0 = S4 - 2 + (i % 6)
        S.klucz(pl, "scale", f0 - 1, (0, 0, 0))
        S.klucz(pl, "scale", f0 + 3, (1, 1, 1))
        S.klucz(pl, "scale", B - 1, (1, 1, 1))
        S.klucz(pl, "scale", B + 1, (0, 0, 0))
        for f in range(f0, B + 1, 2):
            u = (f - S4) / float(max(1, B - S4))
            r = r_start - 0.45 * max(0.0, u)
            a = a0 + w * (f - S4) * (1 + 0.6 * max(0.0, u))
            S.klucz(pl, "location", f, Vector((x + r * math.cos(a), r * math.sin(a), S.BAZA_Z + h0 + 0.25 * math.sin(a * 2))))
            S.klucz(pl, "rotation_euler", f, Euler((0.9, 0.3, a * 2)))

    # ---- 6: kto to? — zaspa śniegu wokół sylwetki peta; rozsypuje się przy odsłonie
    m_za = S.mat_prosty(n + "Zaspa", "F7FAFF", 0.6, emis="DCEBFF", emis_moc=0.45)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        r = 0.78 + 0.1 * (i % 2)
        za = S.kula(n + "Zaspa%d" % i, S.R.uniform(0.3, 0.4), m_za, (x + r * math.cos(a), r * math.sin(a), S.BAZA_Z + 0.08), 16)
        S.obrys(za, 0.02)
        f0 = B + 1 + (i % 3)
        for f, s in ((f0, (0, 0, 0)), (f0 + 4, (1.25, 1.25, 0.95)), (f0 + 7, (1.1, 1.1, 0.8)), (B + ODS - 3, (1.1, 1.1, 0.8)),
                     (B + ODS + 2, (1.3, 1.3, 0.3)), (B + ODS + 6, (0, 0, 0))):
            S.klucz(za, "scale", f, s)
    S.iskry(n + "ZaspaPyl", 16, Vector((x, 0, S.BAZA_Z + 0.4)), B + ODS, B + ODS + 3, (1.4, 2.6), m_sn, (16, 26), 4.0, (0.04, 0.08))
    return wynik


S.jajko = jajko_gory
S.main()
