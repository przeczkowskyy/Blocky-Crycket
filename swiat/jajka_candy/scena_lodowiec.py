# -*- coding: utf-8 -*-
"""Blender (bez okna): scenka wyklucia jajka Lodowca (Frozen Egg) — PROPOZYCJA (Paweł 22.12.2026). Te same etapy co
scena.py (jajka Lasu, Bagna, Dżungli) i scena_gory.py, a do nich akcenty z B&C/Gra/Lodowiec — plan krainy
(propozycja).md, §5:

1. kliknięcia 1–3: każde odłupuje jeden kawał kostki lodu, razem ze zgubą, która w nim zamarzła (rękawica, rybka, kompas);
2. pod lodem zorza na skorupie świeci coraz mocniej i przybiera kolor rzadkości peta;
3. mocny blask: znad czubka unoszą się cienkie wstęgi zorzy, na ostatnim kawale rosną pęknięcia;
4. zorza zawija się ciaśniej wokół jaja;
5. wybuch: ostatni kawał rozpada się na kostki, plakietka koziołkuje, a zorza wystrzeliwuje w górę jako trzy kurtyny;
6. kto to? — sylwetka peta siedzi w stosie kostek lodu, kostki rozsypują się przy odsłonie.

    blender -b --factory-startup --python swiat/jajka_candy/scena_lodowiec.py -- lodowiec_x1_legendary swiat/jajka_candy/klatki/lodowiec_x1_legendary
    python swiat/jajka_candy/film.py lodowiec_x1_legendary
Układy: lodowiec_x1_<common … legendary>, lodowiec_x2, lodowiec_x3 (jak w scena.py).
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import pety3d  # noqa: E402
import scena as S  # noqa: E402
import gniazdo_lodowiec as G  # noqa: E402

K = S.K
pety3d.DZIECI_GLOWY = tuple(pety3d.DZIECI_GLOWY) + ("Gogle", "Rog", "Kly", "Traba", "Traba2")       # ruszają się razem z głową
PETY = ("mszysta_myszka", "pingwin_slizgacz", "maly_mors", "maly_narwal", "mamucik")
S.PULA["lodowiec"] = PETY
for _i, _n in enumerate(("common", "uncommon", "rare", "epic", "legendary")):
    S.UKLADY["lodowiec_x1_" + _n] = dict(biom="lodowiec", jajka=[(0.0, list(S.RANGA)[_i], PETY[_i])], kamera=S.KAM1)
S.UKLADY["lodowiec_x2"] = dict(biom="lodowiec", jajka=[(-1.75, "pospolity", PETY[0]), (1.75, "rzadki", PETY[2])], kamera=S.KAM2)
S.UKLADY["lodowiec_x3"] = dict(biom="lodowiec", jajka=[(-3.3, "zwykly", PETY[1]), (0.0, "legendarny", PETY[4]), (3.3, "epicki", PETY[3])], kamera=S.KAM3)
_jajko = S.jajko


def kostka_lodu(n, bok, mat):
    """Mała kryta kostka lodu z fazą i obrysem."""
    bpy.ops.mesh.primitive_cube_add(size=bok)
    ob = bpy.context.active_object
    ob.name = n
    f = ob.modifiers.new("Faza", "BEVEL")
    f.width, f.segments = bok * 0.14, 2
    ob.data.materials.append(mat)
    S.obrys(ob, 0.014)
    return ob


def rozrzut(n, ile, sr, f0, v, maty, rozm, podloga, graw=13.0, zycie=(22, 34), stoz=1.0):
    """Kostki lodu wylatują z miejsca, odbijają się raz od ziemi, kręcą i znikają."""
    for i in range(ile):
        a = 2 * math.pi * (i + S.R.uniform(-0.3, 0.3)) / ile
        ob = kostka_lodu(n + str(i), S.R.uniform(*rozm), maty[i % len(maty)])
        vv = Vector((math.cos(a) * stoz, math.sin(a) * stoz, S.R.uniform(0.7, 1.5))).normalized() * S.R.uniform(*v)
        zy, os_o = S.R.randint(*zycie), Vector((S.R.uniform(-8, 8), S.R.uniform(-8, 8), S.R.uniform(-8, 8)))
        S.klucz(ob, "scale", f0 - 1, (0, 0, 0))
        S.klucz(ob, "scale", f0 + 1, (1, 1, 1))
        S.klucz(ob, "scale", f0 + int(zy * 0.7), (1, 1, 1))
        S.klucz(ob, "scale", f0 + zy, (0, 0, 0))
        p, w = Vector(sr), Vector(vv)
        for f in range(f0, f0 + zy + 1):
            if (f - f0) % 2 == 0:
                S.klucz(ob, "location", f, p)
                S.klucz(ob, "rotation_euler", f, Euler(os_o * ((f - f0) / S.FPS)))
            w.z -= graw / S.FPS
            p = p + w / S.FPS
            if p.z < podloga:
                p.z, w.z, w.x, w.y = podloga, abs(w.z) * 0.4, w.x * 0.6, w.y * 0.6


def kurtyna(n, dl, wys, mat, faza, luk=0.0):
    """Falująca kurtyna zorzy: stoi na z = 0, u dołu jasna, ku górze gaśnie (UV Y)."""
    me = bpy.data.meshes.new(n)
    bm = bmesh.new()
    uvw = bm.loops.layers.uv.new("UV")
    NX, NZ = 40, 8
    v = []
    for i in range(NX + 1):
        s = i / NX - 0.5
        y = 0.24 * math.sin(s * 11 + faza) + 0.1 * math.sin(s * 23 + 2 * faza) + luk * (2 * s) ** 2
        brzeg = 0.16 * math.sin(s * 9 + faza * 1.7)
        h = wys * (0.75 + 0.25 * math.sin(s * 31 + faza)) * max(0.0, 1 - (2 * abs(s)) ** 2.6)
        v.append([bm.verts.new((s * dl, y, brzeg + h * j / NZ)) for j in range(NZ + 1)])
    for i in range(NX):
        for j in range(NZ):
            f = bm.faces.new((v[i][j], v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]))
            for lo, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                kon = max(0.0, abs(2 * a / NX - 1) - 0.35) / 0.65      # ku bocznym końcom kurtyna gaśnie tak samo jak ku górze
                kon = kon * kon * (3 - 2 * kon)
                lo[uvw].uv = (a / NX, b / NZ + (1 - b / NZ) * kon)
    bm.to_mesh(me)
    bm.free()
    ob = S.podlacz(bpy.data.objects.new(n, me))
    ob.data.materials.append(mat)
    return ob


def wstega(n, promien, wys, mat, obroty=0.8):
    """Wąska wstęga zorzy owinięta spiralą wokół jaja."""
    me = bpy.data.meshes.new(n)
    bm = bmesh.new()
    uvw = bm.loops.layers.uv.new("UV")
    NX = 36
    v = []
    for i in range(NX + 1):
        t = i / NX
        a = 2 * math.pi * obroty * t
        z, w = 0.35 * t + 0.07 * math.sin(t * 14), wys * math.sin(math.pi * t) ** 0.6
        v.append([bm.verts.new((promien * math.cos(a), promien * math.sin(a), z + h)) for h in (0, w)])
    for i in range(NX):
        f = bm.faces.new((v[i][0], v[i + 1][0], v[i + 1][1], v[i][1]))
        for lo, uv in zip(f.loops, ((i / NX, 0), ((i + 1) / NX, 0), ((i + 1) / NX, 1), (i / NX, 1))):
            lo[uvw].uv = uv
    bm.to_mesh(me)
    bm.free()
    ob = S.podlacz(bpy.data.objects.new(n, me))
    ob.data.materials.append(mat)
    return ob


def jajko_lodowiec(nr, x, rzadkosc, pet, wybuch, kliki, kam, koniec, LOT):
    wynik = _jajko(nr, x, rzadkosc, pet, wybuch, kliki, kam, koniec, LOT)
    n, B = "J%d" % nr, wybuch
    ef, S2, S3, S4, ODS = S.EFEKT[rzadkosc], S.S2, S.S3, S.S4, S.ODSLONA
    kol = ef["kolor"] if S.RANGA[rzadkosc] else S.BM["energia"]
    jajo = bpy.data.objects[n + "Jajo"]
    baza = Vector((x, 0.0, S.BAZA_Z))
    m_k1, m_k2, m_k3 = (S.mat_prosty(n + "Kostka%d" % i, k, 0.18, emis=k, emis_moc=0.25) for i, k in enumerate(("7FD3F2", "B9ECFC", "4FA9DA")))
    m_py = S.mat_prosty(n + "PylLodu", "FFFFFF", 0.5, emis="DDF6FF", emis_moc=0.8)

    # ---- kostka lodu: kawały 1–3 odpadają przy kliknięciach 1–3, czwarty (z plakietką) przy wybuchu
    kawaly = G.kostka(n + "K", S.BAZA_Z)
    for i, kw in enumerate(kawaly):
        p0 = kw.location - Vector((0, 0, S.BAZA_Z))
        kw.parent = jajo
        f0 = kliki[i] + 2 if i < 3 else B
        zx, zy = G.CWIARTKI[i]
        S.klucz(kw, "location", 1, p0)
        S.klucz(kw, "rotation_euler", 1, Euler((0, 0, 0)))
        for j, p in enumerate(kliki[:-1]):                       # wcześniejsze kliknięcia: kawał podskakuje i siada z powrotem
            if p + 2 < f0:
                for f, s in ((p, 0.0), (p + 2, 0.05 + 0.015 * j), (p + 6, 0.012 * (j + 1))):
                    S.klucz(kw, "location", f, p0 + Vector((zx, zy, 0.3)) * s)
        S.klucz(kw, "location", f0, p0 + Vector((zx, zy, 0.0)) * 0.03)
        S.klucz(kw, "rotation_euler", f0, Euler((0, 0, 0)))
        S.klucz(kw, "scale", f0 + (12 if i < 3 else 0), (1, 1, 1))
        if i < 3:                                                # przewraca się na zewnątrz i rozpada przy ziemi
            for f, u in ((f0 + 4, 0.3), (f0 + 8, 0.68), (f0 + 12, 1.0)):
                S.klucz(kw, "location", f, p0 + Vector((zx * 1.0 * u, zy * 0.9 * u, 0.28 * math.sin(math.pi * u) - 0.22 * u * u)))
                S.klucz(kw, "rotation_euler", f, Euler((-zy * 0.95 * u * u, zx * 0.95 * u * u, 0)))
            S.klucz(kw, "scale", f0 + 14, (0, 0, 0))
            m = baza + p0 + Vector((zx, zy * 0.9, -0.15))
            rozrzut(n + "Kaw%d_" % i, 8, m, f0 + 12, (2.2, 4.2), (m_k1, m_k2, m_k3), (0.12, 0.24), 0.12)
        else:
            S.klucz(kw, "scale", f0 + 1, (0, 0, 0))
        S.iskry(n + "PylL%d" % i, 7, baza + p0, kliki[i] if i < 3 else B, (kliki[i] if i < 3 else B) + 2, (0.8, 1.8), m_py, (12, 20), 4.0, (0.03, 0.06))
    # na ostatnim kawale rosną białe pęknięcia (etapy 2–4)
    m_ry = S.mat_prosty(n + "RysaBiel", "FFFFFF", 0.4, emis="FFFFFF", emis_moc=1.2)
    ost = kawaly[3]
    for j, (dx, pk) in enumerate(((-0.34, ((0, 0.5), (0.1, 0.3), (-0.02, 0.1), (0.12, -0.12))), (0.3, ((0, 0.5), (-0.12, 0.34), (0.0, 0.2), (-0.1, 0.05))),
                                  (0.0, ((-0.3, -0.18), (-0.05, -0.3), (0.12, -0.22), (0.34, -0.36))))):
        pu = [Vector((dx + a, -0.63, b)) for a, b in pk]
        ry = S.rura(n + "Rysa%d" % j, pu, 0.02, m_ry)
        ry.parent = ost
        f0 = (S2, S3, S4)[j] + 4
        S.klucz(ry, "scale", f0 - 1, (0, 0, 0))
        S.klucz(ry, "scale", f0 + 3, (1, 1, 1))

    # ---- 3–4: dwie wstęgi zorzy krążą wokół jaja, z mięty przechodzą w kolor rzadkości, coraz ciaśniej i szybciej
    for j, (c0, r0, z0) in enumerate((("6FF2C0", 1.42, 1.05), ("FF7CC4", 1.62, 0.55))):
        m_w, a_w = S.mat_miekki(n + "Wstega%d" % j, c0, 1.6, "uv", 1.1)
        em = [q for q in m_w.node_tree.nodes if q.type == "EMISSION"][0].inputs["Color"]
        S.kk(em, S3, c0)
        S.kk(em, S4 + (B - S4) // 2, kol if j == 0 else S.jasniej(kol, 0.4))
        w = wstega(n + "Wstega%d" % j, 1.0, 0.55, m_w)
        for f, u in ((S3 - 1, 0.0), (S3 + 10, 0.75), (S4, 0.75), (B - 3, 1.0), (B + 1, 0.0)):
            S.wk(a_w, f, u)
        for f in range(S3 - 1, B + 2, 2):
            u = max(0.0, (f - S4) / float(max(1, B - S4)))
            rr = r0 * (1 - 0.3 * u)
            S.klucz(w, "location", f, baza + Vector((0, 0, z0 + 0.5 * u)))
            S.klucz(w, "scale", f, (rr, rr, 1 + 0.4 * u))
            S.klucz(w, "rotation_euler", f, Euler((0.16 * math.sin(f * 0.13), 0.12, (0.13 + 0.12 * u) * (f - S3) * (1 if j == 0 else -1))))

    # ---- 5: wybuch — kostki na wszystkie strony, plakietka koziołkuje, zorza strzela w górę (trzy kurtyny)
    rozrzut(n + "Wyb", 20, baza + Vector((0, -0.2, 0.7)), B, (4.0, 7.5), (m_k1, m_k2, m_k3), (0.14, 0.3), 0.12, zycie=(26, 40))
    pl = G.plakietka(n + "Lot")
    S.pojaw(pl, B, B + 34)
    for f in range(B, B + 36, 2):
        t = (f - B) / S.FPS
        S.klucz(pl, "location", f, baza + Vector((0.55 + 2.4 * t, -0.9 - 1.6 * t, 0.7 + 6.4 * t - 7.0 * t * t)))
        S.klucz(pl, "rotation_euler", f, Euler((math.radians(90) + 7 * t, 3 * t, -4 * t)))
    moc = 0.55 + 0.11 * S.RANGA[rzadkosc]
    for j, (c, dl, wys, y, faza) in enumerate(((kol, 4.6, 4.4, 1.5, 0.4), ("6FF2C0", 5.6, 3.6, 2.1, 2.2), ("FF7CC4", 6.4, 5.0, 2.7, 4.1))):
        m_z, a_z = S.mat_miekki(n + "Zorza%d" % j, c, 1.35, "uv", 1.25)
        k = kurtyna(n + "Zorza%d" % j, dl, wys * (0.8 + 0.08 * S.RANGA[rzadkosc]), m_z, faza, 0.5)
        f0 = B + 2 + 3 * j
        for f, u in ((f0 - 1, 0.0), (f0 + 3, moc), (B + ODS + 20, moc * 0.85), (B + S.OPADANIE, 0.0)):
            S.wk(a_z, f, u)
        for f, sz in ((f0 - 1, 0.02), (f0 + 5, 1.18), (f0 + 10, 1.0), (B + S.OPADANIE, 1.1)):
            S.klucz(k, "scale", f, (0.5 + 0.5 * min(1, sz), 1, sz))
        for f in range(f0 - 1, B + S.OPADANIE + 1, 6):
            S.klucz(k, "location", f, baza + Vector((0.25 * math.sin(f * 0.05 + faza), y, 0.25)))
            S.klucz(k, "rotation_euler", f, Euler((0, 0, 0.09 * math.sin(f * 0.06 + faza))))

    # ---- 6: kto to? — stos kostek lodu wokół sylwetki; rozsypuje się przy odsłonie
    for i in range(11):
        a = 2 * math.pi * i / 11 + 0.2
        r = 0.82 + 0.12 * (i % 2)
        bok = S.R.uniform(0.34, 0.48)
        ko = kostka_lodu(n + "Stos%d" % i, bok, (m_k1, m_k2, m_k3)[i % 3])
        ko.rotation_euler = Euler((S.R.uniform(-0.3, 0.3), S.R.uniform(-0.3, 0.3), a))
        p = baza + Vector((r * math.cos(a), r * math.sin(a), 0.1 + bok * 0.4))
        f0 = B + 2 + i % 3
        for f, s in ((f0, 0.0), (f0 + 4, 1.2), (f0 + 7, 1.0), (B + ODS + 8, 1.0), (B + ODS + 12, 0.0)):
            S.klucz(ko, "scale", f, (s, s, s))
        S.klucz(ko, "location", B + ODS - 1, p)
        for q in (3, 6, 9, 12):
            u = q / 12.0
            S.klucz(ko, "location", B + ODS - 1 + q, p + Vector((1.5 * u * math.cos(a), 1.5 * u * math.sin(a), 0.7 * math.sin(math.pi * u) - 0.15 * u)))
    return wynik


def iskra(nazwa, r, mat):
    """Okrągła iskra zamiast kolczastej gwiazdki ze scena.py (Paweł: bez gwiazdek-rozbłysków)."""
    return S.kula(nazwa, r * 0.3, mat, seg=12)


S.gwiazdka = iskra
S.jajko = jajko_lodowiec
S.main()
