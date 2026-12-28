# -*- coding: utf-8 -*-
"""Krótki film „They waved back” (czasyk3.py): dwa światy spadają na siebie, jeden strzela pierwszy, a koci superbohater nie umie wyłączyć lasera
(laser3.py, planety.py). Macha do tamtych, żeby uciekali; myślą, że ich pozdrawia, i odmachują.

    ODC=k3 python -B swiat/serial_film/blender.py odcinekk3.py <ujecie> <katalog> [--klatki 1,20] [--rozm 540x960] [--probki 20] [--gest 1.0]

Planety są ogromne (260 jednostek), koty małe (2,7). Ujęcia 3 i 9 mają ten sam kadr: najpierw krzyczy i macha z całych sił, na końcu macha powoli do pustego nieba."""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import film as F  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]


def opcja(n, d):
    return A[A.index(n) + 1] if n in A else d


F.SZKIC = float(opcja("--gest", "1.0"))

import gra as G  # noqa: E402
import kot as C  # noqa: E402
import laser3 as Z  # noqa: E402
import planety as L  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rezyser as R  # noqa: E402
from czasyk3 import T, UJECIA  # noqa: E402
from film import gl, imp, klucze, odc, rad, szum, wyj  # noqa: E402

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
L.BEZ = Z.bez_drzew()                              # w miejscu trafienia nie rosną drzewa
SH, SO = 0.80, 0.78                               # skala bohatera i kotki w sukience
ZAR, ZAR2, ZLOTO = Z.ZAR, Z.ZAR2, Z.ZLOTO         # ogień między światami; laser jest zimny (Z.LAS), żeby się od niego odcinał
JEGO, ICH = ("jego", 11), ("ich", 4)              # nazwa i ziarno obu planet, wszędzie te same
CIEP = "FFB070"                                   # blask trafienia na kotach


def kadr(wys, srodek, D, kier=(0, -1, 0), **k):
    """Kamera w odległości D od punktu `srodek`, w kierunku `kier` od niego; `wys` = wysokość kadru na tej głębokości."""
    s = Vector(srodek)
    return dict(poz=tuple(s + Vector(kier).normalized() * D), cel=tuple(s), ogn=36 * D / wys, **k)


def lot(s, cel0, cel1, d0, d1, el, az):
    """Zoom z kosmosu: odległość maleje wykładniczo (stałe wrażenie prędkości), cel przesuwa się razem z nią."""
    d = d0 * (d1 / d0) ** s
    c = Vector(cel1).lerp(Vector(cel0), (d - d1) / (d0 - d1))
    e, a = rad(el(s)), rad(az(s))
    return c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d, c, d


def daleka_kamera(blisko=0.5):
    d = R.kamera().data
    d.clip_start, d.clip_end = blisko, 9000


def niebo(moc=0.5):
    L.niebo(moc, mgl="8A2F74", mgl2="2A58A8"), L.gwiazdy()


def slonca(sila=1.0, kontra=1.6):
    """Chłodne światło całych planet: z przodu z góry i z dołu (dla planety, która wisi)."""
    for poz, moc, kol in (((-60, -100, 62), 1.25, "B9CCFF"), ((-50, -100, -62), 1.45, "C4C8FF"), ((22, 100, 30), kontra, "FFC6A4")):
        R.swiatlo("SUN", poz, (0, 0, 0), moc * sila, kol, 0.02)


def bez_chmur(Pl, klatki, okno):
    """Usuwa chmury planety, które w podanych klatkach wchodzą w okno kadru (x0, y0, x1, y1; ułamki od lewej i od góry): za łapą wyglądają jak trzymany przedmiot."""
    import bmesh
    o = next(c for c in Pl["chmury"].children if "chmury" in c.name)
    me = o.data = o.data.copy()
    v = np.ones((len(me.vertices), 4))
    k = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", k)
    v[:, :3] = k.reshape(-1, 3)
    sc, kam, zly = bpy.context.scene, R.kamera(), np.zeros(len(v), bool)
    for kl in klatki:
        sc.frame_set(kl)
        P = np.array(kam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=1080, y=1920) @ kam.matrix_world.inverted() @ o.matrix_world)
        q = v @ P.T
        x, y = 0.5 + 0.5 * q[:, 0] / q[:, 3], 0.5 - 0.5 * q[:, 1] / q[:, 3]
        zly |= (q[:, 3] > 0) & (x > okno[0]) & (x < okno[2]) & (y > okno[1]) & (y < okno[3])
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    do, stos = set(), [bm.verts[int(i)] for i in np.nonzero(zly)[0]]
    while stos:                                                                        # cała bryła chmury, nie tylko jej kawałek w oknie
        w = stos.pop()
        if w not in do:
            do.add(w)
            stos.extend(e.other_vert(w) for e in w.link_edges)
    print("usunięte chmury: %d z %d wierzchołków" % (len(do), len(v)))
    bmesh.ops.delete(bm, geom=list(do), context="VERTS")
    bm.to_mesh(me)
    bm.free()


def kwiaty(Pl, bez, ile=30, ziarno=5):
    L.kwiatki(Pl["pow"], ile, ziarno, bez)


def iskierki(N, t0, poz, ile=26, zasieg=1.7, kolor="FFE0A8", ziarno=3, moc=14.0, r=(0.008, 0.026), dl=1.2):
    """Jasne drobinki rozchodzące się wolno z jednego punktu."""
    q = np.random.default_rng(ziarno)
    v, f = F.superel((1, 1, 1), 2, 6)
    me = F.siatka("iskierka", v, f, F.m_swiatlo("iskierka" + kolor, kolor, moc))
    for i in range(ile):
        o = F.obiekt("iskierka", me)
        k = Vector(q.normal(0, 1, 3)).normalized() * q.uniform(0.35, 1.0) * zasieg
        k.y *= 0.5
        r0 = q.uniform(*r)
        for kl in range(0, N + 2):
            t = (kl - 1) / KL - t0
            u = 1 - math.exp(-max(0, t) / 0.40)
            o.location = Vector(poz) + k * (0.12 + 0.88 * u) + Vector((0, 0, 0.10 * max(0, t)))
            o.scale = (max(1e-4, r0 * gl(t, 0.0, 0.12) * (1 - odc(t, 0.35 * dl, dl)) if t >= 0 else 1e-4),) * 3
            F.nagraj(o, kl, rot=False, sk=True)
        o.visible_shadow = False


def drobinki(N, x, y, z, ile=60, ziarno=8, predk=(0.0, 0.0, 0.25), r=(0.008, 0.022), kolor="FFB45E", moc=6.0, bez=None):
    """Żarzący się pył w powietrzu: głębia i ruch, gdy kamera stoi. bez(p) = gdzie go nie ma (jasna kropka stojąca na głowie wygląda jak uszkodzony piksel)."""
    q = np.random.default_rng(ziarno)
    v, f = F.superel((1, 1, 1), 2, 4)
    me = F.siatka("drobinka", v, f, F.m_swiatlo("drobinka" + kolor, kolor, moc))
    for i in range(ile):
        o = F.obiekt("drobinka", me, None, (0, 0, 0), None, float(q.uniform(*r)))
        p, w = np.array([q.uniform(*x), q.uniform(*y), q.uniform(*z)]), np.array(predk) * q.uniform(0.4, 1.6)
        if bez and any(bez(p + w * u * N / KL) for u in (0, 0.2, 0.4, 0.6, 0.8, 1.0)):
            o.hide_render = True
        for kl in range(-6, N + 9, 6):
            t = (kl - 1) / KL
            o.location = p + w * t + 0.06 * np.array([math.sin(t * 0.9 + i), 0, math.cos(t * 0.7 + 2 * i)])
            F.nagraj(o, kl, rot=False)
        o.visible_shadow = False


def przed(kam, koty):
    """Warunek dla `drobinki`: punkt między kamerą a kotem. koty = [(x, y, skala)]: głowa i tułów jako dwie kule."""
    k = np.array(kam, float)
    kule = [(np.array((x, y, h * sk)) - k, r * sk) for x, y, sk in koty for h, r in ((2.40, 1.42), (0.95, 1.12))]

    def w(p):
        d = np.array(p) - k
        for c, r in kule:
            u = d @ c / (c @ c)
            if 0 < u < 1.02 and np.linalg.norm(d / u - c) < r:
                return True
        return False
    return w


def bryly_w_gore(N, miejsca, ziarno=6, predk=1.1):
    """Klocki trawy z ziemią, które odrywają się od planety i powoli lecą w niebo. miejsca = [(x, y, z, bok, chwila)]."""
    q = np.random.default_rng(ziarno)
    wz, fz = F.superel((1, 1, 1), 9.0, 4)
    for x, y, z, b, t0 in miejsca:
        v = wz * b / 2
        zb = L.Zbior()
        zb.dodaj(v, fz, np.where((v[:, 2] > b * 0.24)[:, None], L.lin("57A839") * q.uniform(0.85, 1.12), L.lin("7A4A26") * (0.8 + 0.35 * (0.5 + 0.5 * np.sin(v[:, 2:3] * 6 + x)))))
        o = zb.obiekt("bryla", None, L.m_kolor("ziemia"))
        os_, w = Vector(q.normal(0, 1, 3)).normalized(), q.uniform(12, 30) * q.choice((-1, 1))
        for kl in range(-3, N + 6, 3):
            t = (kl - 1) / KL - t0
            u = max(0.0, t)
            o.location = (x, y, z + predk * (u * u * 0.5 if u < 1 else u - 0.5) * (1.4 - 0.3 * b))
            o.rotation_quaternion = Quaternion(os_, rad(w * u * u / (1 + u)))
            F.nagraj(o, kl)


def dzwignia_klatka(Ms, kl, kat, ramie=True):
    """Kikut i całe ramię na osi; po złamaniu ramię prowadzi `ramie_klatka`."""
    p, q = Z.dzwignia_poz(Ms, kat)
    Ms["dzw"].rotation_quaternion = L.Q(L.X, kat)
    F.nagraj(Ms["dzw"], kl, loc=False)
    if ramie:
        Ms["ramie"].location, Ms["ramie"].rotation_quaternion = p, q
        F.nagraj(Ms["ramie"], kl)


def macha(p, st, t, sila=1.0, tempo=2.0, f=0.0, amp=1.0, srodek=48.0, dl=1.10):
    """Machanie jedną łapą obok głowy, po łuku wokół barku. sila 0 = łapa zwisa, 1 = wysoko; amp = szerokość machnięcia."""
    zn = 1 if st == "L" else -1
    a = rad(srodek + 13 * amp * math.sin(2 * math.pi * tempo * t + f))
    p["sieg" + st] = tuple(Vector((zn * 0.72, -0.12, -0.18)).lerp(Vector((zn * (0.62 + dl * math.sin(a)), -0.16, 0.70 + dl * math.cos(a))), sila))
    p["biegun" + st] = (zn * 0.9, 0.3, -0.7)


def sasiedzi(gest=1.0, kto=("tata", "maly", "on", "ta")):
    """Mieszkańcy drugiej planety: tata z małym i para starszych kotów."""
    jak = dict(tata=("tata", "syjam_tata", ST, "crycket"), maly=("maly", "syjam", SM, "crycket"), on=("czarny", "czarny", S1, "crycket"), ta=("bura", "bura", S2, "sukienka"))
    r = {k: C.zbuduj(*jak[k], gest) for k in kto}
    for K in r.values():
        K2.usmiech(K, smutek=True)
        if "szalik" in K["B"]:
            for o in K["B"]["szalik"][0].children_recursive:
                o.hide_render = True
    if "ta" in r:
        for o in r["ta"]["B"]["glowa"].children_recursive:                               # kwiatek ma tylko biała kotka
            if o.parent and o.parent.name.startswith("bura_kwiatek"):
                o.hide_render = True
    return r


ST, SM, S1, S2 = 0.80, 0.46, 0.74, 0.70           # skale: tata, mały, para


# ------------------------------------------------------------------ 0. dwa światy spadają na siebie
CP, HP = L.WZG + L.P * L.SKALA, (L.P + 0.25) * L.SKALA                                   # od podwórka i od lądu do środka planety


def szew(poz, do, moc=0.75, skala=(300, 88)):
    """Ogień na horyzoncie, tam gdzie światy są najbliżej siebie: ten sam kolor łączy ujęcia na planetach z początkiem filmu."""
    o, _ = Z.poswiata(tuple(poz), 1.0, ZAR, moc, ZAR2, 2.6, tuple(do))
    o.scale = (*skala, 1)


def planeta_srodek(Pl, kl, srodek, q):
    """Planeta ustawiona środkiem w punkcie: obraca się wokół własnego środka."""
    Pl["pow"].rotation_quaternion = q
    Pl["pow"].location = Vector(srodek) + q @ Vector((0, 0, CP))
    F.nagraj(Pl["pow"], kl)


def odlamki(N, szczelina, ile=150, ziarno=4):
    """Klocki ziemi, wody i dachów oderwane od obu planet: lecą w szczelinę między nimi."""
    q = np.random.default_rng(ziarno)
    v, f = F.superel((1, 1, 1), 9.0, 4)
    for i in range(ile):
        g, d = Z.KOL_ZIEMI[int(q.choice(5, p=(0.36, 0.26, 0.14, 0.14, 0.10)))]
        zb = L.Zbior()
        zb.dodaj(v * float(0.75 + 3.0 * q.random() ** 2.4), f, np.where((v[:, 2] > 0.42)[:, None], L.lin(g), L.lin(d)))
        o = zb.obiekt("odlamek", None, L.m_kolor("ziemia"))
        zn, t0 = (1 if i % 2 else -1), float(q.uniform(-3.2, N / KL - 0.1))
        x, y, dx, dy, w = q.uniform(-104, 104), q.uniform(-112, 84), q.uniform(-5, 5), q.uniform(-6, 2), q.uniform(9, 26)
        os_, ob = Vector(q.normal(0, 1, 3)).normalized(), q.uniform(-70, 70)
        for kl in range(-3, N + 6, 3):
            t = (kl - 1) / KL
            u = max(0.0, t - t0)
            h = szczelina(t) / 2 - 0.19 * y + 1.5                                      # ląd planet jest pochylony do kamery
            o.location = (x + dx * u, y + dy * u, zn * (h - w * u * u / (0.6 + u)))
            o.rotation_quaternion = Quaternion(os_, rad(37 * i + ob * u))
            o.scale = (gl(u, 0.0, 0.25) + 1e-4,) * 3
            F.nagraj(o, kl, sk=True)


def u0(N, D):
    kon = N / KL
    a, b = L.planeta(*JEGO, 0.0), L.planeta(*ICH, 0.0)
    for k in (a, b):
        L.atmosfera(k, "8FB4FF", 1.15, 0.015)
        Z.plonaca_atmosfera(k)
    szc = lambda t: 156 - 102 * odc(t, -0.4, kon + 0.15) ** 1.6                           # coraz szybciej ku sobie
    P1, P2 = Z.pekniecia(a, (10, -60), 13, 95.0, 5, 1.7), Z.pekniecia(b, (-14, -56), 13, 95.0, 8, 1.7)
    zar = lambda t: gl(t, -0.6, kon + 0.1)
    luny = []
    for y, sx, sy, k1, k2, po, m0, m1 in ((170, 460, 175, "FF3A10", "FF8A2E", 2.2, 0.55, 0.60), (150, 330, 62, "FF7A1E", "FFE9B8", 3.0, 1.2, 1.9), (30, 430, 9, "FFB45A", "FFFFFF", 3.4, 0.7, 2.6)):
        o, si = Z.poswiata((0, y, 0), 1.0, k1, m0, k2, po, (0, -900, 0))                 # szeroki żar, gorący środek i cienka smuga na soczewce
        o.scale = (sx, sy, 1)
        luny.append((si, m0, m1))
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        h = szc(t) / 2 + HP
        planeta_srodek(a, kl, (-6, 0, -h), L.Q(L.X, 11) @ L.Q(L.Y, -5 + 0.8 * t) @ L.Q(L.Z, 27 + 2.4 * t))
        planeta_srodek(b, kl, (8, 0, h), L.Q(L.X, -11) @ L.Q(L.Y, 180 - 5 + 0.8 * t) @ L.Q(L.Z, 24 + 2.4 * t))
        L.chmury_klatka(a, kl, 6 + 3 * t), L.chmury_klatka(b, kl, 9 + 3 * t)
        for p in (P1, P2):
            Z.slad_klatka(p, kl, 0.25 + 0.45 * zar(t), 0.75 + 0.35 * zar(t))
        for si, m0, m1 in luny:
            Z.wartosc(si, kl, m0 + m1 * zar(t))
    odlamki(N, szc, 230)
    drobinki(N, (-150, 150), (-130, 90), (-46, 46), 120, 5, (3.0, -4.0, 5.0), (0.30, 0.95), "FF8A32", 6.0)
    niebo()
    slonca(0.50, 0.8)
    for y, m in ((-70, 0.7e6), (60, 1.1e6)):                                              # żar między planetami oświetla ich ściany od środka
        q = R.swiatlo("POINT", (0, y, 0), (0, 0, 0), m, "FF4408", 14.0)
        G.swiatlo_klatki(q, N, lambda t, m=m: m * (0.65 + 0.75 * zar(t)))

    def kam(t):
        o = gl(t, -0.6, kon + 0.6)
        az, d = rad(-7 + 9 * o), 1010 - 150 * o
        return dict(poz=(math.sin(az) * d, -math.cos(az) * d, 6), cel=(0, 0, 0), ogn=60, przysl=5.6, ostrosc=d, przechyl=-3 + 2.5 * o, reka=0.10)
    G.kamera(N, kam)
    daleka_kamera(5.0)


# ------------------------------------------------------------------ 1. jego świat strzela pierwszy
def wyrzut(N, t0, Pl, poz, ile=90, ziarno=3, predk=(24, 92), bok=(0.9, 4.4), rozrzut=0.62):
    """Klocki wyrwane z planety w miejscu trafienia (układ podwórka): szybki początek, potem dryf; co trzeci się żarzy."""
    q = np.random.default_rng(ziarno)
    v, f = F.superel((1, 1, 1), 9.0, 4)
    for i in range(ile):
        g, d = Z.KOL_ZIEMI[int(q.choice(5, p=(0.36, 0.26, 0.14, 0.14, 0.10)))]
        zb, zarzy = L.Zbior(), q.random() < 0.34
        zb.dodaj(v * float(bok[0] + (bok[1] - bok[0]) * q.random() ** 2.2) / 2, f, np.where((v[:, 2] > 0.42)[:, None], L.lin(g), L.lin(d)))
        o = zb.obiekt("wyrzut", Pl["pow"], F.m_swiatlo("zar_kl", "FFAE58", 3.4) if zarzy else L.m_kolor("ziemia"))
        k = (Vector((0, 0, 1)) + Vector(q.normal(0, rozrzut, 3))).normalized()
        w, os_, ob = q.uniform(*predk), Vector(q.normal(0, 1, 3)).normalized(), q.uniform(-160, 160)
        for kl in range(max(0, int(t0 * KL) - 2), N + 5, 3):
            u = max(0.0, (kl - 1) / KL - t0)
            o.location = Vector(poz) + k * w * 1.15 * (1 - math.exp(-u / 0.95))
            o.rotation_quaternion = Quaternion(os_, rad(ob * u))
            o.scale = (gl(u, 0.0, 0.10) + 1e-4,) * 3
            F.nagraj(o, kl, sk=True)


def u1(N, D):
    st, tr, dl_ = (T[k] - D for k in ("strzal", "trafia", "dlonie"))
    kon = N / KL
    kam0, od_, wys = Vector((0.1, -8.95, 1.0)), 400.0, 25.0
    blizej = lambda t: 36.0 * odc(t, -0.2, kon + 0.2) ** 1.25                               # tamten świat spada na jego świat: rośnie na niebie
    a, b = L.planeta(*JEGO, 1.0), L.planeta(*ICH, 0.0)
    L.domek(b["pow"], True)
    PH, PM = Vector((1.15, 3.20, 0)), Vector((-1.75, 4.60, 0))
    kwiaty(a, [(PH.x, PH.y, 0.9), (PM.x, PM.y, 2.2)], 34)
    kier = Vector((0, math.cos(rad(wys)), math.sin(rad(wys))))
    M = Z.ustaw_twarza(b, kam0 + kier * od_, kam0, unies=14)
    L.atmosfera(b, "A9B8FF", 1.5, 0.02)
    c0 = Vector(Z.na_planecie([Z.TR], 0.05, 0)[0])
    P, Ms, W = Z.pekniecia(b, Z.TR, 17, 128.0, r=1.9), Z.maszyna(tuple(PM), 16), Z.wiazka(0.12, 2.5)
    fa, sf = Z.fala(b, Z.TR)
    wy, sw = Z.poswiata(tuple(PM + Vector((0, 0, 3.6))), 2.3, Z.LAS, 0.0, "FFFFFF", 3.2, tuple(kam0))          # błysk u wylotu lufy
    ud = R.swiatlo("POINT", (0, 0, 0), (0, 0, 0), 0, CIEP, 4.0)
    nor, M0 = M.to_3x3() @ Vector((0, 0, 1)), M.to_translation()
    lad = lambda t: gl(t, -0.2, st) ** 2                                                  # działo się ładuje
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        L.ustaw_planete(a, kl, 0.0, chm=5 + 1.2 * t)
        L.chmury_klatka(b, kl, 12 + 1.5 * t)
        b["pow"].location = M0 - kier * blizej(t)
        F.nagraj(b["pow"], kl, rot=False)
        cel = M @ c0 - kier * blizej(t)
        g = Z.lufa_klatka(Ms, kl, cel)
        drga = 1 + 0.05 * math.sin(t * 21) + 0.03 * math.sin(t * 34) + 0.6 * imp(t, st, 0.5)
        po = wyj(t, tr, tr + 0.55)
        Z.wiazka_klatka(W, kl, g, cel, drga, odc(t, st, tr), 0.0 if t < tr else (30 - 9 * gl(t, tr + 0.3, tr + 1.6)) * (0.30 + 0.70 * po) + 0.8 * math.sin(t * 17))
        Z.wartosc(W["s2"], kl, 4.6 - 1.5 * gl(t, tr + 0.2, tr + 1.4))
        Z.slad_klatka(P, kl, -0.05 if t < tr else 0.03 + 0.80 * odc(t, tr, kon + 0.4) ** 0.72, 1.0 + 1.2 * imp(t, tr, 1.4))
        fa.scale = (6 + 112 * wyj(t, tr, tr + 1.25),) * 3
        F.nagraj(fa, kl, loc=False, rot=False, sk=True)
        Z.wartosc(sf, kl, 0.0 if t < tr else 1.5 * (1 - gl(t, tr + 0.15, tr + 1.25)))
        Z.moc_klatka(Ms["pierscienie"], kl, 1.2 + 9.0 * lad(t)), Z.moc_klatka(Ms["wylot"], kl, 0.5 + 18.0 * lad(t))
        wy.location = g + (kam0 - g).normalized() * 0.4
        F.nagraj(wy, kl, rot=False)
        Z.wartosc(sw, kl, 0.55 * lad(t) + 1.7 * imp(t, st - 0.03, 0.55) + 0.25 * gl(t, st, st + 0.2))
        dzwignia_klatka(Ms, kl, 58)
        ud.location = cel + nor * 16
        F.nagraj(ud, kl, rot=False)
    G.swiatlo_klatki(ud, N, lambda t: 0.0 if t < tr else 62000 + 60000 * imp(t, tr, 1.1))
    wyrzut(N, tr, b, c0)
    K = Z.bohater(gest=1.25)
    pel = Z.Peleryna(K, wiatr=lambda t: (4.2 + 1.6 * szum(t, 3, 0.9), -2.6 + 1.0 * szum(t, 5, 0.8) - 8.5 * imp(t, st, 0.8), 0.8))

    def gra(t):                                                                       # patrzy w górę; wystrzał go odrzuca, potem łapie się za głowę
        w, r = imp(t, st + 0.01, 0.62), gl(t, dl_, dl_ + 0.45)
        kr = 0.42 * gl(t, st + 0.05, st + 0.45)                                          # pół kroku w tył
        nie = r * math.sin((t - dl_ - 0.5) * 5.2) * gl(t, dl_ + 0.5, dl_ + 0.8)              # kręci głową
        p = dict(poz=(PH.x, PH.y - kr, 0), kier=176, tulow=(-3 - 11 * w + 3 * r, 0, 0), biodra=(0, 0, -0.01 - 0.10 * w - 0.03 * r), stopaL=(0.38, 0, 0.12 * imp(t, st + 0.05, 0.40)), stopaP=(-0.38, 0.10 * r, 0.10 * imp(t, st + 0.20, 0.36)), skretL=16, skretP=-16,
                 glowa=(19 - 7 * w + 1 * r, 2 + 9 * nie, 1.5 - 1.5 * r), uchoL=(-4 + 30 * w + 34 * r, 2 + 20 * r), uchoP=(-4 + 30 * w + 34 * r, 2 + 20 * r), usmiech=0.0,
                 ogon=[(-52 + 14 * r, 34 - 16 * r), (6, 30 - 14 * r), (24, 24 - 12 * r), (28, 16 - 8 * r), (24, 8 - 4 * r)])
        p["siegL"], p["siegP"] = (tuple(Vector((zn * (0.76 + 0.22 * w), -0.14, -0.06 + 0.12 * w)).lerp(Vector((zn * 1.03, -0.36, 1.20)), r)) for zn in (1, -1))
        p["biegunL"], p["biegunP"] = (1.0, 0.6 - 0.4 * r, 0.1 - 0.5 * r), (-1.0, 0.6 - 0.4 * r, 0.1 - 0.5 * r)
        return p
    G.graj(K, gra, N, ziarno=1, po=lambda kl, t, K_: pel.krok(kl, t))
    pel.zapisz(N)
    niebo()
    slonca()
    ko = R.swiatlo("AREA", (1.5, 12.8, 10.5), (0.5, 3.2, 1.2), 0, CIEP, 4.0)                # kontra od tamtej planety: rozbłyska po trafieniu
    G.swiatlo_klatki(ko, N, lambda t: 700 + 2300 * gl(t, tr, tr + 0.25) + 2200 * imp(t, tr, 1.0))
    lu = R.swiatlo("POINT", (-1.0, 3.9, 4.3), (0, 0, 0), 0, "8FD6FF", 0.5)                    # błękit od lufy
    G.swiatlo_klatki(lu, N, lambda t: 260 * lad(t) + 900 * imp(t, st, 0.5) + 160 * gl(t, st, st + 0.2))
    R.swiatlo("AREA", (-6.0, -7.2, 5.5), (0.4, 3.4, 1.3), 1500, "BFD0FF", 3.5)
    R.swiatlo("AREA", (6.5, -4.2, 2.5), (0.8, 3.4, 1.3), 520, "FFC9A0", 2.5)
    drobinki(N, (-3.5, 3.5), (-3.5, 5.5), (0.2, 5.5), 60, bez=przed(kam0, [(PH.x, PH.y, SH), (PH.x, PH.y - 0.4, SH)]))
    szew((0, 330, 16), kam0)
    bryly_w_gore(N, [(-6.6, 13.0, -0.6, 1.0, 0.2), (5.9, 11.0, -0.6, 0.8, 0.9), (8.4, 17.0, -1.2, 1.3, 0.0), (-9.6, 20.0, -1.6, 1.5, 0.7), (3.4, 21.0, -1.6, 1.2, 1.5), (-3.2, 25.0, -2.0, 1.4, 0.3)], predk=1.5)

    def kam(t):
        o = gl(t, -0.4, kon + 0.4)
        p = kam0 + Vector((-0.10 * o, 0.95 * o, 0.05 * o))
        return dict(poz=tuple(p), cel=tuple(p + Vector((0, math.cos(rad(19.5)), math.sin(rad(19.5)))) * 10), ogn=27, przysl=2.8, ostrosc=(PH.x, PH.y, 1.5), reka=0.10)
    G.kamera(N, kam, [(st, 0.05, 0.20), (tr + 0.10, 0.06, 0.45)])
    daleka_kamera()


# ------------------------------------------------------------------ 2. dźwignia zostaje w łapach
def u2(N, D):
    ci, tr, la, pa = (T[k] - D for k in ("ciagnie", "trzask", "laduje", "patrzy"))
    a = L.planeta(*JEGO, 1.0)
    kwiaty(a, [(0, 0, 2.3), (0, -2.8, 0.9), (0, -3.8, 1.0)], 34)
    Ms, W = Z.maszyna((0, 0, 0)), Z.wiazka(0.17, 0.6)
    kat = lambda t: klucze(t, (0, 58), (ci, 58), (ci + 0.36, 69), (ci + 0.60, 63), (tr, 86))
    P0 = Z.dzwignia_poz(Ms, 0)[0]
    dr = lambda k: Vector((0, -math.sin(rad(k)), math.cos(rad(k))))                     # kierunek ramienia dźwigni
    ry = lambda t: klucze(t, (0, -2.69), (ci, -2.71), (ci + 0.36, -2.84), (ci + 0.60, -2.75), (tr, -2.98)) - 0.78 * wyj(t, tr, la + 0.04) + 0.04 * imp(t, la, 0.30)

    def chwyt(t):
        """(środek chwytu, kierunek pręta): na dźwigni, a po trzasku w łapach."""
        k = kat(min(t, tr))
        g0, d0 = P0 + dr(k) * 0.66, dr(k)
        if t <= tr:
            return g0, d0
        u, w = gl(t, tr, la + 0.10), gl(t, pa, pa + 0.50)
        g1 = Vector((0.06, ry(t) + 0.76, 0.72 - 0.08 * w + 0.03 * math.sin((t - la) * 9) * math.exp(-max(0, t - la) * 4)))
        d1 = Vector((0.10, 0.62 - 0.20 * w, 0.78)).normalized()
        return g0.lerp(g1, u) + Vector((0, 0, 0.30 * math.sin(math.pi * u))), (d0 * (1 - u) + d1 * u).normalized()
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        L.ustaw_planete(a, kl, 0.0, chm=5 + 1.2 * t)
        kd = kat(min(t, tr)) + (26 * math.exp(-max(0, t - tr) * 7) * math.sin((t - tr) * 38) if t > tr else 0)            # kikut drży po trzasku
        dzwignia_klatka(Ms, kl, kd, t <= tr)
        if t > tr:
            g, d = chwyt(t)
            q = Vector((0, 0, 1)).rotation_difference(d) @ L.Q(L.Z, 60 * gl(t, la, la + 0.8))
            Ms["ramie"].location, Ms["ramie"].rotation_quaternion = g - d * 0.66, q
            F.nagraj(Ms["ramie"], kl)
        w = Z.lufa_klatka(Ms, kl, (-6, 70, 400))
        Z.wiazka_klatka(W, kl, w, (-6 + 0.4 * math.sin(t * 5), 70, 400), 1 + 0.07 * math.sin(t * 21) + 0.04 * math.sin(t * 34))
    K = Z.bohater(gest=1.5)
    pel = Z.Peleryna(K, wiatr=lambda t: (-1.2 + 1.0 * szum(t, 3, 0.9), -1.8 + 0.9 * szum(t, 5, 0.8), 0.5), podloga=0.02)

    def gra(t):
        sp, si, w = gl(t, tr, la), gl(t, la - 0.06, la + 0.05), gl(t, pa, pa + 0.55)
        ciag = gl(t, ci, ci + 0.25) * (1 - gl(t, tr, tr + 0.10))                             # wysiłek
        wd = gl(t, la + 0.20, la + 0.45) * (1 - w)                                         # patrzy na urwaną dźwignię
        zx = klucze(t, (0, -0.02), (ci, -0.03), (ci + 0.36, -0.15), (ci + 0.60, -0.06), (tr, -0.20))
        bz = zx + (-0.50 - zx) * odc(t, tr, la) ** 1.7 - 0.05 * imp(t, la, 0.22)
        p = dict(poz=(0, ry(t), 0), kier=160, biodra=(0, 0, bz))
        p["tulow"] = (klucze(t, (0, -1), (ci, 0), (ci + 0.36, -13), (ci + 0.60, -3), (tr, -22), (tr + 0.16, -30), (la, -12), (la + 0.25, 5), (pa, 5), (pa + 0.6, -7)), 0, 0)
        cof = (ry(0) - ry(min(t, tr))) / SH                                                # cofa się, a stopy zostają w miejscu: przy ciągnięciu zapiera się nimi z przodu
        yf = (0.02 - 0.94 * cof) * (1 - sp) - 0.64 * sp
        for st, zn, op in (("L", 1, 0.0), ("P", -1, 0.05)):
            p["stopa" + st] = (zn * (0.36 - 0.03 * sp) + 0.342 * cof * (1 - sp), yf, 0.25 * imp(t, tr + 0.02 + op, la - tr + 0.12))
            p["palce" + st] = 14 * ciag * (1 - sp) + 26 * imp(t, tr, la - tr + 0.3) + 8 * si
            p["skret" + st] = zn * 14
        p["glowa"] = (klucze(t, (0, 9), (ci, 8), (ci + 0.36, 12), (ci + 0.60, 5), (tr, 18), (la, 6), (la + 0.30, -13), (pa, -13), (pa + 0.55, 27)), -26 + 4 * ciag * math.sin(t * 30) + 12 * w, 5 * ciag)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.18), (ci, 0.22), (ci + 0.20, 1.0), (tr, 1.0), (tr + 0.09, 0.0), (la, 0.02), (la + 0.35, 0.16), (pa, 0.16), (pa + 0.35, -0.02)), dol=0.10 + 0.10 * ciag, x=-0.015 * (1 - w),
                         z=klucze(t, (0, 0.03), (ci, 0.0), (la + 0.1, 0.0), (la + 0.40, -0.055), (pa, -0.055), (pa + 0.45, 0.055)), zrenica=0.135 - 0.050 * gl(t, tr, tr + 0.10) * (1 - w) + 0.015 * w)
        p["brwi"] = klucze(t, (0, (0, 0, 6)), (ci + 0.2, (-0.07, -0.07, 20)), (tr, (-0.08, -0.08, 22)), (tr + 0.12, (0.10, 0.10, -8)), (la + 0.4, (0.04, 0.04, -14)), (pa, (0.04, 0.04, -14)), (pa + 0.5, (0.11, 0.11, -20)))
        p["usta"] = 0.05 + 0.20 * ciag + 0.75 * imp(t, tr, 0.55) + 0.34 * w
        p["usmiech"] = klucze(t, (0, -0.35), (ci + 0.2, -0.7), (tr, -0.7), (tr + 0.1, 0.0), (la + 0.4, -0.5), (pa, -0.5), (pa + 0.5, -1.0))
        for st, op in (("L", 0.0), ("P", 0.06)):
            p["ucho" + st] = (klucze(t, (0, 4), (ci, 4), (ci + 0.3, 30), (tr, 34), (tr + 0.14, -10), (la + 0.4, 8), (pa + op, 8), (pa + 0.45 + op, 40)), klucze(t, (0, 2), (tr, 14), (tr + 0.14, 0), (pa, 4), (pa + 0.5, 30)))
        p["ogon"] = [(-32 + 6 * (1 - sp), 24 * sp), (10 + 12 * (1 - sp), 30 * sp), (24, 26 * sp), (24, 18 * sp), (18, 8 * sp)]
        g, d = chwyt(t)
        b = Vector((1, 0, 0))
        G.dlon_do(p, SH, "L", g + b * -0.155 + d * 0.07)                                     # przodem do +Y: jego lewa strona to −X
        G.dlon_do(p, SH, "P", g + b * 0.155 - d * 0.09)
        p["biegunL"], p["biegunP"] = (0.9, 0.3, -0.8), (-0.9, 0.3, -0.8)
        return p
    G.graj(K, gra, N, ziarno=2, mrug=(la + 0.62,), po=lambda kl, t, K_: pel.krok(kl, t))
    pel.zapisz(N)
    iskierki(N, tr, tuple(P0 + dr(85) * 0.36), 24, 0.9, "FFD98A", 4, 18.0, (0.010, 0.024), 0.8)
    G.pyl(N, (la,), (-0.7, 0.7), (ry(la) - 0.6, ry(la) + 0.4), (0.02, 0.18), 16, 0.028, "7CA05A")
    niebo()
    slonca(0.8)
    R.swiatlo("AREA", (2.6, 2.4, 5.8), (0, -2.9, 1.2), 1150, "8CD4FF", 2.4)                # blask wiązki
    R.swiatlo("AREA", (7.0, -5.0, 4.2), (0, -2.8, 1.2), 430, "D5DEFF", 3.0)
    R.swiatlo("AREA", (-6.0, -6.5, 4.5), (0, -2.8, 1.4), 900, "8FA6FF", 3.0)
    drobinki(N, (-4, 3), (-6, 1), (0.2, 5.5), 60, bez=przed((9.2, 0.6, 2.7), [(0, -2.75, SH), (0, -3.15, SH), (0, -3.70, 0.62 * SH)]))
    kr = Vector((0.955, 0.235, 0.045))
    szew(kr * -330 + Vector((0, 0, 20)), kr * 10, 0.62, (300, 78))
    bryly_w_gore(N, [(-13.0, -9.0, -0.8, 0.9, 0.0), (-17.0, 2.0, -1.4, 1.2, 0.8), (-22.0, -4.6, -1.8, 1.4, 1.7), (-15.0, -13.0, -1.2, 1.0, 2.0)], 4, 1.3)

    def kam(t):
        o, w = gl(t, tr - 0.35, la - 0.04), gl(t, pa - 0.15, N / KL + 0.1)
        return kadr(7.6 + 0.85 * o + 1.15 * w, (0, -1.66 - 0.94 * o + 0.18 * w, 2.30 + 0.16 * o + 0.52 * w), 9.6, kr, przysl=1.6, ostrosc=(0.3, ry(t) + 0.35, 1.5), reka=0.16)
    G.kamera(N, kam, [(tr, 0.05, 0.16), (la, 0.07, 0.18)])
    daleka_kamera()


# ------------------------------------------------------------------ 3. krzyczy i macha, żeby uciekali
KRZ = Vector((0.30, -0.75, 0))                    # tu stoi w ujęciu 3 i w ostatnim: ten sam kadr, inna chwila
PMY = Vector((-2.15, 2.55, 0))                    # działo za nim
CELU = Vector((-30, -330, 200))                   # tamten świat wisi nad kamerą, za jej plecami
ODLOT = dict(cel1=(0.10, -0.70, 1.95), d1=8.8, el=lambda s: 74 - 65 * gl(s, 0.12, 0.97), az=lambda s: 4 - s)


def jego_podworko(N):
    """Podwórko bohatera od przodu: działo za nim, urwana dźwignia w trawie."""
    a = L.planeta(*JEGO, 1.0)
    kwiaty(a, [(KRZ.x, KRZ.y, 0.9), (PMY.x, PMY.y, 2.3), (1.2, -1.55, 0.7)], 40, 7)
    Ms = Z.maszyna(tuple(PMY), 14)
    for kl in range(0, N + 2):
        L.ustaw_planete(a, kl, 0.0, chm=8 + 1.2 * (kl - 1) / KL)
        dzwignia_klatka(Ms, kl, 88, False)
    Ms["ramie"].location, Ms["ramie"].rotation_quaternion = (1.62, -1.22, 0.13), L.Q(L.Z, -49) @ L.Q(L.X, 86)
    return a, Ms


def dlugie_lapy(H, wy):
    """Wyciągnięte łapy (w locie i przy machaniu): głowa jest tak duża, że zwykłe ledwo wystają obok niej."""
    H["dl"] = tuple(q * wy for q in H["dl"])
    for q in "LP":
        H["B"]["ramie" + q].scale = (wy,) * 3


def u3(N, D):
    od, kon = T["odlot"] - D, N / KL
    a, Ms = jego_podworko(N)
    W = Z.wiazka(0.17, 0.6)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        g = Z.lufa_klatka(Ms, kl, CELU)
        Z.wiazka_klatka(W, kl, g, CELU + Vector((0.4 * math.sin(t * 5), 0, 0)), 1 + 0.07 * math.sin(t * 21) + 0.04 * math.sin(t * 34), 1.0, 0.0)
    H = Z.bohater(gest=1.35)
    dlugie_lapy(H, 1.18)
    pel = Z.Peleryna(H, wiatr=lambda t: (2.4 + 1.5 * szum(t, 3, 0.9), 2.2 + 1.2 * szum(t, 5, 0.8), 0.8), podloga=0.02)

    def gra(t):                                                                       # skacze, macha obiema łapami z całych sił i krzyczy przy każdym skoku
        h = abs(math.sin(math.pi * 2.1 * t + 0.6))
        p = dict(poz=(KRZ.x, KRZ.y, 0.36 * h ** 1.2), kier=3 * math.sin(t * 3.1), tulow=(-7 + 3 * h, 0, 2 * math.sin(t * 6.6)), biodra=(0, 0, -0.10 * (1 - h) ** 2), stopaL=(0.34, 0.02 + 0.10 * h, 0), stopaP=(-0.34, 0.02 - 0.04 * h, 0),
                 palceL=-24 * h, palceP=-24 * h, glowa=(22 + 3 * h, 4 * math.sin(t * 5.3), 3 * math.sin(t * 6.6 + 1)), oczy=dict(zamk=-0.04, dol=0.02, z=0.050, zrenica=0.112), brwi=(0.13, 0.13, -26), usta=0.42 + 0.58 * h, usmiech=-1.0,
                 uchoL=(16, 14), uchoP=(16, 14), ogon=[(-20 + 12 * h, 10), (16, 16), (28, 14), (28, 8), (22, 4)])
        for st, zn in (("L", 1), ("P", -1)):
            fi = rad(88 - 38 * h + 4 * math.sin(t * 9 + zn))
            p["sieg" + st] = (zn * (0.62 + 1.26 * math.sin(fi)), -0.22, 0.70 + 1.26 * math.cos(fi))
            p["biegun" + st] = (zn * 0.9, 0.3, -0.7)
        return p
    G.graj(H, gra, N, ziarno=1, po=lambda kl, t, K_: pel.krok(kl, t))
    pel.zapisz(N)
    niebo()
    slonca(0.9)
    R.swiatlo("AREA", (3.5, -11.0, 8.0), (0.3, -0.7, 1.6), 2300, "FFD9B0", 3.0)               # blask płonącego świata, do którego krzyczy
    R.swiatlo("AREA", (-6.0, -8.0, 3.0), (0.3, -0.7, 1.5), 760, "BFD0FF", 3.2)
    R.swiatlo("AREA", (-2.4, 3.6, 5.6), (0.3, -0.7, 1.6), 1250, "8CD4FF", 2.0)                # laser za plecami
    R.swiatlo("AREA", (5.0, 6.5, 4.0), (0.3, -0.7, 1.4), 1100, "FF9A5C", 3.0)
    drobinki(N, (-3.5, 3.8), (-6, 5), (0.2, 6.0), 70, 9, (0, 0, 0.5), bez=przed((0.1, -9.4, 3.3), [(KRZ.x, KRZ.y, SH), (KRZ.x, KRZ.y, 1.12 * SH)]))
    szew((0, 330, 16), (0, -9.0, 3.3))
    bryly_w_gore(N, [(-6.6, 13.0, -0.6, 1.0, 0.2), (6.4, 12.0, -0.6, 0.9, 0.7), (9.4, 19.0, -1.6, 1.4, 0.1), (-11.0, 22.0, -2.0, 1.6, 0.5), (3.0, 24.0, -2.6, 1.6, 1.0), (-14.0, -30.0, -8.0, 2.8, 0.3), (17.0, -44.0, -9.0, 3.4, 0.0),
                     (22.0, 30.0, -6.0, 3.0, 0.4), (-26.0, 18.0, -6.0, 3.0, 0.8)], 5, 1.5)

    def kam(t):
        u = odc(t, od, kon + 0.03)
        poz, cel, d = lot(1 - u ** 1.75, cel0=(0, 0, -60), d0=690.0, **ODLOT)                 # odlot coraz szybszy: w następnym ujęciu z tą samą prędkością spadamy do nich
        return dict(poz=tuple(poz), cel=tuple(cel), ogn=52, przysl=2.4, ostrosc=d - 0.3 * min(1, 20 / d), reka=0.24 * (1 - u) ** 2 + 0.04)
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ 4. myślą, że ich pozdrawia
PO = Vector((0.74, -1.25, 0))
LOT4 = dict(cel0=(-2, -14, -40), cel1=(0.80, -1.0, 2.95), d0=690.0, d1=14.2, el=lambda s: 74 * (1 - gl(s, 0.12, 0.97)) + 4.2, az=lambda s: 5 * (1 - s) - 2 * s)


def u4(N, D):
    pr, ma, kon = T["przylot"] - D, T["macha"] - D, N / KL
    b = L.planeta(*ICH, 1.0)
    L.domek(b["pow"], True)
    kwiaty(b, [(PO.x, PO.y, 0.8), (-1.34, -1.1, 0.9), (-0.58, -2.24, 0.6)], 40, 6)
    at = L.atmosfera(b, "A9B8FF", 1.5, 0.02)
    wc = Vector(Z.na_planecie([Z.TR], 0.05, 0)[0])
    P, W = Z.pekniecia(b, Z.TR, 17, 128.0, r=1.9), Z.wiazka(0.8, 2.4, 5.0)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        bl = gl(t, pr - 1.15, pr - 0.45)                                                 # z bliska łuna planety i blask trafienia ustępują twarzom
        L.ustaw_planete(b, kl, 0.0, chm=12 + 1.5 * (t + 10))
        L.atmosfera_klatka(at, kl, 1 - gl(t, pr - 1.1, pr - 0.2))
        Z.slad_klatka(P, kl, 0.66 + 0.08 * odc(t, 0.0, kon), 1.0)
        Z.wiazka_klatka(W, kl, (-30, -380, 230), wc, 1 + 0.05 * math.sin(t * 21) + 0.03 * math.sin(t * 34), 1.0, 22 - 14 * bl + 0.6 * math.sin(t * 17))
        Z.wartosc(W["si"], kl, 2.4 - 1.7 * bl), Z.wartosc(W["s2"], kl, 3.4 - 2.2 * bl)
    O, S_ = Z.ona(gest=1.3), sasiedzi(1.0)
    for K, wy in ((O, 1.16), (S_["tata"], 1.12), (S_["maly"], 1.16)):                          # łapy machających mają być widać obok głów
        dlugie_lapy(K, wy)
    gora = lambda t, f=0.0: 14 + 7 * gl(t, pr - 0.6 + f, pr + 0.4)

    def stoi(x, y, kier, sk, f, kiedy=None, st="L", tempo=2.0, skok=0.0, rece=None, luk=(), **d):
        def g(t):
            w = gl(t, kiedy, kiedy + 0.34) if kiedy is not None else 0.0
            zn = 1 if st == "L" else -1
            p = dict(poz=(x, y, skok * w * abs(math.sin(math.pi * 1.9 * (t - (kiedy or 0))))), kier=kier + 2 * math.sin(t * 0.8 + f), tulow=(-3, 0, 1.5 * math.sin(t * 1.2 + f) + 3.0 * zn * w), biodra=(0.015 * math.sin(t * 1.2 + f), 0, -0.01),
                     glowa=(gora(t, 0.1 * f), 8 * math.sin(f * 3) + 3 * math.sin(t * 0.9 + f), 5 * math.sin(f * 5)), oczy=dict(zamk=0.0, dol=0.14, z=0.045, zrenica=0.165), brwi=(0.09, 0.09, -10), usta=0.12 + 0.12 * w, usmiech=0.85,
                     uchoL=(-4, 3), uchoP=(-4, 3), ogon=[(26, 4 + 8 * math.sin(t * 5 + f)), (26, 8 + 8 * math.sin(t * 5 + f - 0.6)), (28, 12), (26, 14), (22, 14)])
            p.update(d)
            if kiedy is not None:
                macha(p, st, t, w, tempo, f, *luk)
            if rece:
                rece(p, t)
            return p
        return g

    def drobne(p, t):                                                                  # nieśmiałe machnięcie przy piersi
        w = gl(t, ma + 0.75, ma + 1.10)
        p["siegP"] = tuple(Vector((-0.70, -0.14, -0.14)).lerp(Vector((-0.52 + 0.13 * math.sin(t * 13), -0.80, 0.92)), w))
        p["biegunP"] = (-0.9, 0.2, -0.8)
    G.graj(S_["maly"], stoi(-0.58, -2.24, 6, SM, 2, ma, tempo=2.5, skok=0.16, luk=(1.0, 48.0, 1.26)), N, ziarno=6, wiatr=0.4)                         # pierwszy zobaczył mały
    G.graj(S_["tata"], stoi(-1.34, -1.10, 8, ST, 1, ma + 0.40, tempo=1.9, luk=(0.8, 40.0, 1.20)), N, ziarno=5, mrug=(pr + 1.5,), wiatr=0.4)
    G.graj(O, stoi(PO.x, PO.y, 4, SO, 5, ma + 0.62, tempo=2.1, luk=(1.0, 46.0, 1.26)), N, ziarno=4, mrug=(pr + 0.35,), wiatr=0.4)
    G.graj(S_["on"], stoi(2.30, 1.35, -8, S1, 3), N, ziarno=7, mrug=(pr + 0.9,), wiatr=0.4)
    G.graj(S_["ta"], stoi(3.56, 1.10, -14, S2, 4, rece=drobne), N, ziarno=8, mrug=(pr + 0.4,), wiatr=0.4)
    kam1 = (0.2, -15.3, 4.1)
    wolno = przed(kam1, [(-1.34, -1.10, ST), (PO.x, PO.y, SO), (-0.58, -2.24, SM), (2.30, 1.35, S1), (3.56, 1.10, S2)])
    L.okruchy_lotu(N, (-3.4, 4.4), (-4.2, 1.6), (2.8, 6.0), 14, 5, 0.55, bez=wolno)
    bryly_w_gore(N, [(5.6, 8.0, -0.6, 1.3, 1.6), (7.0, 12.5, -1.0, 1.7, 0.6), (3.4, 17.0, -3.0, 1.9, 1.1), (8.5, 20.0, -5.0, 2.6, 0.4), (-6.5, 12.0, -1.0, 1.7, 1.3), (12.0, 32.0, -8.0, 3.6, 0.2),
                     (-1.0, 26.0, -6.0, 3.0, 0.8), (16.0, 44.0, -9.0, 4.4, 0.0), (7.6, 9.0, -0.8, 0.9, 2.2)])
    lu, sl = Z.poswiata((40, 1500, -60), 1100, "FF6A2A", 0.0, "FFD9A8", 2.4)
    for kl in range(0, N + 2):
        Z.wartosc(sl, kl, 0.42 * gl((kl - 1) / KL, 0.7, pr))
    niebo()
    slonca(1.0, 1.0)
    R.swiatlo("AREA", (6.5, 13.0, 8.0), (0.4, -0.8, 1.4), 2300, "FFB98A", 4.5)
    R.swiatlo("AREA", (4.2, -9.5, 7.5), (0.4, -0.6, 1.5), 2100, "FFE8D0", 3.0)               # blask z nieba, na który patrzą: twarze mają być jasne
    R.swiatlo("AREA", (-6.5, -8.5, 3.6), (-0.4, -0.8, 1.4), 620, "C2CEFF", 3.2)
    R.swiatlo("POINT", tuple(wc + Vector((0, 0, 16))), (0, 0, 0), 34000, "FF9A55", 4.0)
    drobinki(N, (-3.5, 4.5), (-5, 6), (0.2, 6.0), 80, 9, (0, 0, 0.5), bez=wolno)

    def kam(t):
        s_ = 1 - (1 - odc(t, -0.03, pr + 0.25)) ** 2.1
        poz, cel, d = lot(s_, **LOT4)
        return dict(poz=tuple(poz), cel=tuple(cel), ogn=52, przysl=2.4, ostrosc=d - 0.4 * min(1, 20 / d), reka=0.08)
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ 5. mały odmachuje i przestaje
MA5, TA5 = Vector((0.14, -2.50, 0)), Vector((-1.10, -1.85, 0))


def u5(N, D):
    lu, mi, ta = (T[k] - D for k in ("luna", "milknie", "tata"))
    kon = N / KL
    b = L.planeta(*ICH, 1.35)
    L.domek(b["pow"], True)
    kwiaty(b, [(MA5.x, MA5.y, 0.7), (TA5.x, TA5.y, 0.9)], 40, 6)
    for kl in range(0, N + 2):
        L.ustaw_planete(b, kl, 0.0, chm=18 + 1.5 * (kl - 1) / KL)
    S_ = sasiedzi(1.45, ("tata", "maly"))
    ja = lambda t: gl(t, lu, mi + 0.65)                                                  # blask na twarzach rośnie
    drz = lambda t, f: 0.7 * gl(t, lu, mi) * math.sin(t * 27 + f)

    def gra_m(t):                                                                     # macha, łapa zwalnia i opada, szuka wzrokiem taty
        w, o, k = 1 - gl(t, mi + 0.05, mi + 0.80), gl(t, lu + 0.10, mi + 0.30), gl(t, ta + 0.05, ta + 0.62)
        h = 0.10 * abs(math.sin(math.pi * 1.9 * t)) * (1 - gl(t, lu - 0.2, lu + 0.15))
        p = dict(poz=(MA5.x, MA5.y, h), kier=5 - 9 * k, tulow=(-4 + 3 * k, 0, 3 * w - 3 * k + drz(t, 1)), biodra=(0, 0, -0.01 - 0.03 * k), glowa=(20 + 2 * k, 3 - 36 * k, 4 * (1 - o) - 3 * k),
                 oczy=dict(zamk=-0.05 * o, dol=0.14 * (1 - o), x=-0.018 * k, z=0.045 + 0.010 * o, zrenica=0.172 - 0.052 * o), brwi=tuple(np.array((0.09, 0.09, -10)) * (1 - o) + np.array((0.13, 0.13, -26)) * o),
                 usta=0.16 + 0.16 * imp(t, lu + 0.15, 1.5), usmiech=0.95 * (1 - o) - 0.9 * gl(t, mi, mi + 0.5), uchoL=(-4 + 38 * o, 3 + 20 * o), uchoP=(-4 + 38 * o, 3 + 20 * o),
                 ogon=[(26 - 50 * o, 6), (26, 10), (28, 14), (26, 14), (22, 12)])
        macha(p, "L", t, w, 2.5 - 0.0 * o, 2, 1 - 0.85 * gl(t, lu, mi + 0.1))
        return p

    def gra_t(t):                                                                     # rozumie pierwszy: łapa opada na ramię małego
        o, k = gl(t, lu, lu + 0.55), gl(t, ta - 0.25, ta + 0.50)
        w = 1 - gl(t, lu + 0.15, lu + 0.85)
        p = dict(poz=tuple(TA5), kier=8 + 12 * k, tulow=(-3 + 7 * k, 0, 3 * w + 3 * k + drz(t, 2)), biodra=(0, 0, -0.01 - 0.04 * k), glowa=(18 - 31 * k, 4 + 20 * k, 5 * k), oczy=dict(zamk=0.0 + 0.16 * k, dol=0.12, x=0.02 * k, z=0.045 - 0.075 * k, zrenica=0.160 - 0.035 * o * (1 - k)),
                 brwi=tuple(np.array((0.09, 0.09, -10)) * (1 - o) + np.array((0.10, 0.10, -24)) * o), usta=0.12 - 0.06 * k, usmiech=0.8 * (1 - o) - 0.8 * gl(t, lu + 0.3, lu + 0.8), uchoL=(-4 + 34 * o, 3 + 18 * o), uchoP=(-4 + 34 * o, 3 + 18 * o), ogon=[(26 - 40 * o, 4), (26, 8), (28, 12), (26, 14), (22, 14)])
        macha(p, "L", t, w, 1.9, 1, 1 - 0.8 * o)
        if k > 0:
            c = Vector(p["siegL"])
            G.dlon_do(p, ST, "L", MA5 + Vector((-0.47, 0.00, 0.66)))
            p["siegL"] = tuple(c.lerp(Vector(p["siegL"]), k))
            p["biegunL"] = tuple(Vector(p["biegunL"]).lerp(Vector((0.8, 0.5, -0.5)), k))
        return p
    G.graj(S_["maly"], gra_m, N, ziarno=6, mrug=(0.75,), wiatr=lambda t: 0.4 + 2.0 * gl(t, lu, lu + 0.8))
    G.graj(S_["tata"], gra_t, N, ziarno=5, mrug=(ta + 0.55,), wiatr=lambda t: 0.4 + 2.0 * gl(t, lu, lu + 0.8))
    kam1 = Vector((-0.30, -9.1, 1.9))
    wolno = przed(kam1, [(MA5.x, MA5.y, SM), (TA5.x, TA5.y, ST)])
    L.okruchy_lotu(N, (-2.6, 2.4), (-3.6, 2.5), (0.5, 4.6), 14, 5, 0.8, bez=lambda p: wolno(p) or (abs(p[0] + 0.4) < 1.5 and p[2] < 3.2))
    bryly_w_gore(N, [(4.6, 9.0, -0.6, 1.1, 0.4), (6.4, 14.5, -1.0, 1.5, 1.1), (2.0, 19.0, -3.0, 1.8, 0.0), (-6.5, 12.0, -1.0, 1.6, 1.6), (9.0, 22.0, -4.0, 2.4, 0.8)], 6, 1.4)
    niebo()
    slonca(0.9, 1.0)
    kl_ = R.swiatlo("AREA", (1.6, -10.5, 6.8), (-0.4, -2.2, 1.2), 0, "FFE2C2", 3.0)             # blask, na który patrzą: najpierw ładny, potem coraz mocniejszy
    G.swiatlo_klatki(kl_, N, lambda t: 1500 + 2500 * ja(t))
    z1 = R.swiatlo("AREA", (-3.5, -9.0, 0.6), (-0.4, -2.2, 1.0), 0, "FF9348", 3.0)             # żar zza horyzontu, od dołu
    G.swiatlo_klatki(z1, N, lambda t: 260 + 1700 * ja(t))
    R.swiatlo("AREA", (-6.5, -6.5, 4.0), (-0.6, -2.2, 1.2), 480, "C2CEFF", 3.0)
    R.swiatlo("AREA", (4.5, 5.0, 6.0), (-0.4, -2.0, 1.4), 1500, "FFBE92", 3.0)
    drobinki(N, (-3.0, 3.0), (-5, 6), (0.2, 5.0), 70, 9, (0.1, 0, 0.6), bez=wolno)
    szew((0, 330, 16), kam1, 0.62)

    def kam(t):
        o = gl(t, lu - 0.15, kon + 0.25)
        d, e, z = 6.9 - 1.75 * o, rad(2.0), rad(-1.0 + 2.5 * o)
        c = Vector((-0.38 + 0.22 * o, -2.25, 1.60 - 0.24 * o))
        return dict(poz=tuple(c + Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))) * d), cel=tuple(c), ogn=50, przysl=2.0, ostrosc=(MA5.x, MA5.y - 0.30, 1.2), reka=0.10 + 0.35 * gl(t, lu, mi + 0.4))
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ 6. rozumieją: tulą się i rozsypują w klocki
def u6(N, D):
    tu, fa, pu = (T[k] - D for k in ("tula", "fala", "pusto"))
    kon = N / KL
    a, b = L.planeta(*ICH, 1.0), L.planeta(*JEGO, 0.0)
    kwiaty(a, [(-1.2, -2.4, 1.0), (0.8, -2.8, 0.8), (3.0, -2.5, 1.3)], 34)
    kam0, wys = Vector((1.05, 7.85, 1.15)), 27.0
    kier = Vector((0, -math.cos(rad(wys)), math.sin(rad(wys))))
    M = Z.ustaw_twarza(b, kam0 + kier * 395, kam0, unies=13)
    L.atmosfera(b, "A9B8FF", 1.5, 0.02)
    cel, zr0, M0 = Vector((Z.TR[0], Z.TR[1], -11.5)), M @ Vector((-22, -30, 4)), M.to_translation()
    blizej = lambda t: 38.0 * odc(t, -0.2, kon + 0.2) ** 1.2
    W, P = Z.wiazka(2.4, 0.8, 4.0), Z.pekniecia(a, Z.TR, 13, 80.0, r=0.8)
    fala = lambda t: (t - fa) / 0.95                                                    # fala rozpadu: kolejno para, tata z małym, na końcu biała kotka
    KOL = dict(para=0.0, tata=0.16, ona=0.42)
    blask = lambda t: gl(t, fa - 0.6, pu) * (1 - 0.64 * gl(t, pu - 0.12, kon + 0.06))        # fala przechodzi i opada: zostaje pusty trawnik
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        L.ustaw_planete(a, kl, 0.0, chm=16 + 1.5 * t)
        L.chmury_klatka(b, kl, 5 + 1.5 * t)
        b["pow"].location = M0 - kier * blizej(t)
        F.nagraj(b["pow"], kl, rot=False)
        g = blask(t)
        Z.wiazka_klatka(W, kl, zr0 - kier * blizej(t), cel, 1 + 0.9 * g + 0.05 * math.sin(t * 21), 1.0, 11 + 23 * g + 0.6 * math.sin(t * 17))      # kula światła rośnie za horyzontem podwórka
        Z.wartosc(W["s2"], kl, 4.0 - 2.7 * g)                                            # im większa, tym łagodniejsza na brzegu
        Z.slad_klatka(P, kl, 0.30 + 0.75 * odc(t, 0.1, pu), 1.0 + 0.8 * g)
    O, S_ = Z.ona(gest=1.3), sasiedzi(1.0)
    drz = lambda t, f: 0.9 * gl(t, tu - 0.5, tu + 0.3) * math.sin(t * 27 + f)              # ziemia drży pod nogami
    XM = lambda t: -0.20 - 0.15 * gl(t, tu, tu + 0.45)

    def gra_o(t):                                                                     # składa łapki przy piersi i patrzy na drugą planetę do końca
        w, s = 0.0, gl(t, -0.35, 0.60)
        x, y = 0.80, -2.80
        p = dict(poz=(x, y, 0), kier=2, tulow=(-4 + 2 * s, 0, -3 * w + drz(t, 1)), biodra=(0, 0, -0.01), glowa=(21 + 2 * s, 2, 3 * w), uchoL=(4 + 26 * s, 4 + 14 * s), uchoP=(4 + 26 * s, 4 + 14 * s),
                 stopaL=(0.27, 0, 0), stopaP=(-0.27, 0, 0), ogon=[(-4 - 26 * s, -10), (30 - 8 * s, -14), (36, -10), (30, -6), (22, 0)])
        macha(p, "P", t, w, 2.0, 0, 0.6)
        c = Vector(p["siegP"])
        G.dlon_do(p, SO, "P", (x - 0.12, y - 0.62, 1.14))
        p["siegP"] = tuple(c.lerp(Vector(p["siegP"]), s))
        G.dlon_do(p, SO, "L", Vector((x + 0.56, y - 0.12, 0.70)).lerp(Vector((x + 0.12, y - 0.60, 1.10)), s))
        p["biegunP"], p["biegunL"] = (-0.9, 0.3, -0.8), (0.9, 0.3, -0.8)
        return p

    def gra_t(t):                                                                     # łapa już na ramieniu małego, teraz bierze go w objęcia
        h = gl(t, tu, tu + 0.55)
        x, y = -1.58 + 0.12 * (1 - h), -2.50
        p = dict(poz=(x, y, 0), kier=10 + 10 * h, tulow=(-1 + 4 * h, 0, 2 + h + drz(t, 2)), biodra=(0, 0, -0.01 - 0.03 * h), glowa=(10 - 15 * h, 12 + 4 * h, 4), uchoL=(20 + 6 * h, 12 + 4 * h), uchoP=(20 + 6 * h, 12 + 4 * h),
                 ogon=[(-24 - 6 * h, -10), (24 - 4 * h, -14), (34, -12), (28, -8), (22, -4)])
        m = Vector((XM(t), -2.22, 0))
        G.dlon_do(p, ST, "L", (m + Vector((-0.47, 0.24, 0.68))).lerp(m + Vector((-0.54, 0.34, 0.74)), h))
        G.dlon_do(p, ST, "P", Vector((x - 0.56, y - 0.12, 0.70)).lerp(m + Vector((-0.10, -0.42, 0.62)), h))
        p["biegunL"], p["biegunP"] = (0.5, 1.0, -0.2), (-0.7, -0.4, -0.6)
        return p

    def gra_m(t):                                                                     # tuli się do taty
        h = gl(t, tu + 0.02, tu + 0.50)
        x, y = XM(t), -2.22
        kr = abs(math.sin((t - tu) * 13)) * gl(t, tu, tu + 0.1) * (1 - gl(t, tu + 0.35, tu + 0.5))
        p = dict(poz=(x, y, 0.04 * kr), kier=-20 * h, tulow=(2 * h, 0, -5 * h + drz(t, 3)), glowa=(22 - 18 * h, -10 + 2 * h, -6 * h), uchoL=(28 + 4 * h, 16 + 4 * h), uchoP=(28 + 4 * h, 16 + 4 * h),
                 ogon=[(-20 - 6 * h, 12), (24, 14), (34, 12), (28, 8), (22, 4)])
        G.dlon_do(p, SM, "P", Vector((x - 0.34, y - 0.10, 0.42)).lerp(Vector((x - 0.42, y - 0.34, 0.66)), h))
        G.dlon_do(p, SM, "L", Vector((x + 0.34, y - 0.10, 0.42)).lerp(Vector((x - 0.05, y - 0.46, 0.64)), h))
        return p

    def para(zn, x0, x1, sk, f):                                                       # dwoje starszych: łapa w łapę, głowa przy głowie
        def g(t):
            h = gl(t, tu - 0.25 + 0.05 * f, tu + 0.5)
            x, y = x0 + (x1 - x0) * h, -2.52
            p = dict(poz=(x, y, 0), kier=zn * 5 * h, tulow=(-3 + 3 * h, 0, zn * 2.5 * h + drz(t, 3 + f)), biodra=(0, 0, -0.01), glowa=(20 - 12 * h, zn * 5 * h, zn * 5 * h), uchoL=(8 + 18 * h, 6 + 10 * h), uchoP=(8 + 18 * h, 6 + 10 * h),
                     ogon=[(-6 - 22 * h, zn * 10), (30 - 8 * h, zn * 18), (34, zn * 16), (28, zn * 10), (22, 0)])
            s1, s2 = ("L", "P") if zn > 0 else ("P", "L")
            c = Vector((3.00, y - 0.10, 0.66))
            G.dlon_do(p, sk, s1, Vector((x + zn * 0.52, y - 0.10, 0.62)).lerp(c + Vector((-zn * 0.17, 0.0, 0.0)), h))
            G.dlon_do(p, sk, s2, (x - zn * 0.52, y - 0.12, 0.62))
            return p
        return g
    G.graj(O, gra_o, N, ziarno=4, wiatr=lambda t: 0.6 + 1.2 * gl(t, tu, fa))
    G.graj(S_["tata"], gra_t, N, ziarno=5, wiatr=0.6)
    G.graj(S_["maly"], gra_m, N, ziarno=6, wiatr=0.6)
    G.graj(S_["on"], para(1, 2.18, 2.20, S1, 1), N, ziarno=7, wiatr=0.6)
    G.graj(S_["ta"], para(-1, 3.86, 3.82, S2, 2), N, ziarno=8, wiatr=0.6)
    koty = [(S_["on"], KOL["para"]), (S_["ta"], KOL["para"] + 0.06), (S_["tata"], KOL["tata"] + 0.06), (S_["maly"], KOL["tata"]), (O, KOL["ona"])]
    fr = Z.rozpad(koty)
    for kl in range(0, N + 2):
        Z.wartosc(fr, kl, fala((kl - 1) / KL))
    print("klocki z kotów:", Z.klocki_z_kotow(N, koty, fala, int((fa + 0.3) * KL)))
    for K, od in koty:                                                                 # po rozpadzie nic nie zostaje: bryły i futro znikają z obliczeń
        k0 = int((fa + 0.95 * (od + 0.97)) * KL) + 2
        for o in K["B"]["root"].children_recursive:
            if o.type in ("MESH", "CURVES") and not o.hide_render:
                for kl, h in ((k0 - 1, False), (k0, True)):
                    o.hide_render = h
                    o.keyframe_insert("hide_render", frame=kl)
    bryly_w_gore(N, [(-9.0, -18.0, -7.0, 2.6, 0.0), (11.0, -24.0, -9.0, 3.2, 0.1), (-1.0, -30.0, -10.0, 3.0, 0.6), (5.0, -16.0, -6.0, 2.0, 1.6), (-5.5, -13.0, -4.0, 1.6, 2.2)], predk=1.5)
    niebo()
    slonca(0.9, 0.0)
    R.swiatlo("SUN", (-30, 100, -42), (0, 0, 0), 3.0, "DCE6FF", 0.02)                         # spod horyzontu: oświetla tylko tamtą planetę
    pr = R.swiatlo("AREA", (-3.0, -14.0, 5.0), (0.6, -2.6, 1.3), 0, "FFA45C", 5.0)            # blask od miejsca, w które bije wiązka: kontury kotów
    G.swiatlo_klatki(pr, N, lambda t: 3000 + 11000 * blask(t))
    pk = R.swiatlo("POINT", tuple(cel + Vector((0, 0, 7))), (0, 0, 0), 0, "FF9A50", 5.0)
    G.swiatlo_klatki(pk, N, lambda t: 34000 + 110000 * blask(t))
    R.swiatlo("AREA", (-4.5, 6.5, 5.5), (0.8, -2.6, 1.3), 1500, "BFD0FF", 3.5)
    R.swiatlo("AREA", (6.5, 4.0, 3.0), (1.2, -2.6, 1.3), 330, "FFC9A0", 3.0)
    drobinki(N, (-3.0, 5.0), (-7, 4), (0.2, 6.5), 80, 9, (0, 0.2, 0.7), bez=przed((1.0, 7.4, 1.2), [(-1.58, -2.5, ST), (-0.2, -2.22, SM), (0.8, -2.8, SO), (2.1, -2.52, S1), (3.68, -2.52, S2)]))
    szew((0, -330, 18), kam0, 0.62)

    def kam(t):
        o = gl(t, -0.4, kon + 0.4)
        p = kam0 + Vector((-0.06 * o, -0.95 * o, 0.05 * o))
        e = rad(20.5 + 2.5 * gl(t, fa, kon + 0.3))
        return dict(poz=tuple(p), cel=tuple(p + Vector((0, -math.cos(e), math.sin(e))) * 10), ogn=27, przysl=2.8, ostrosc=(0.8, -2.6, 1.4), reka=0.10 + 0.5 * gl(t, tu - 0.6, fa))
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ 7. leci po nich, o sekundę za późno
def u7(N, D):
    bl = T["blysk"] - D
    kon = N / KL
    kam0 = Vector((0, -13.0, 0.3))
    b = L.planeta(*ICH, 0.0)
    L.domek(b["pow"], True)
    M = Z.ustaw_twarza(b, Vector((26, 545, 66)), kam0, unies=11, przech=-5)
    c0 = Vector(Z.na_planecie([Z.TR], 0.05, 0)[0])
    P, W = Z.pekniecia(b, Z.TR, 19, 150.0, r=2.4), Z.wiazka(1.6, 3.4)
    L.atmosfera(b, "A9B8FF", 1.6, 0.02)
    lu, sl = Z.poswiata(tuple(M @ c0 + Vector((0, -30, -10))), 520, "FF6A22", 0.0, "FFF4E0", 2.6, tuple(kam0))
    rs, sr = b["pow"].rotation_quaternion.copy(), M @ Vector((0, 0, -CP))
    zap = lambda t: 1 - 0.30 * gl(t, bl - 0.10, kon + 0.10) ** 1.3                          # zapada się w siebie
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        g = gl(t, bl - 0.45, kon + 0.1)
        b["pow"].scale = (zap(t),) * 3
        b["pow"].location = sr + rs @ Vector((0, 0, CP * zap(t)))
        F.nagraj(b["pow"], kl, rot=False, sk=True)
        wc = sr + (M @ c0 - sr) * zap(t)
        L.chmury_klatka(b, kl, 20 + 1.5 * t)
        Z.slad_klatka(P, kl, 0.52 + 0.55 * odc(t, 0.0, bl + 0.2), 1.0 + 1.6 * g)
        Z.wiazka_klatka(W, kl, (-260, -200, -420), wc, 1 + 0.05 * math.sin(t * 21) + g, 1.0, 34 + 34 * g + 0.8 * math.sin(t * 17))
        Z.wartosc(W["s2"], kl, 3.2 + 2.0 * g)
        Z.wartosc(sl, kl, 0.10 + 2.6 * g * g)
    H = Z.bohater(gest=1.4)
    dlugie_lapy(H, 1.22)
    pel = Z.Peleryna(H, dl=1.75, dol=2.3, graw=0.4, wiatr=lambda t: (-10.5 + 3.0 * szum(t, 3, 1.6), -2.0 + 3.4 * szum(t, 5, 1.4), -5.5 + 5.0 * gl(t, bl - 0.2, bl + 0.5) + 3.0 * szum(t, 7, 1.8)), opor=2.8)
    zbl = lambda t: 1 - 0.90 * min(1.0, (t + 0.35) / (bl + 0.35)) - 0.10 * wyj(t, bl, bl + 0.55)         # 1 = daleko; leci równo aż do błysku, 0 = zatrzymuje go blask
    dryf = lambda t: Vector((0.05 * math.sin(t * 1.1), 0, 0.06 * math.sin(t * 0.9 + 1)))
    PH0 = Vector((-1.25, 0.20, -2.42))

    def gra_h(t):
        z, h = zbl(t), gl(t, bl - 0.02, bl + 0.50)
        w = math.sin(t * 2.2)
        p = dict(poz=tuple(PH0 + Vector((-1.75, 0.1, -2.9)) * z + dryf(t) + Vector((-0.34, 0, -0.26)) * h), kier=66 - 8 * h, lezy=16 + 12 * z - 12 * h)
        p.update(tulow=(-5 - 7 * h, 0, 0), glowa=(33 + 3 * z - 5 * h, -6 + 4 * h, 0), oczy=dict(zamk=-0.02, dol=0.10, x=0.0, z=0.045, zrenica=0.150 - 0.060 * h), brwi=klucze(t, (0, (-0.02, -0.02, 12)), (bl - 0.1, (-0.02, -0.02, 10)), (bl + 0.25, (0.12, 0.12, -20))),
                 usta=0.16 + 0.50 * h, usmiech=-0.4 - 0.6 * h, uchoL=(26 * z + 14 + 16 * h, 10 + 12 * h), uchoP=(26 * z + 14 + 16 * h, 10 + 12 * h), ogon=[(-50, 4 * w), (-8, 8 * w), (4, 12 * w), (10, 14 * w), (12, 16 * w)],
                 stopaL=(0.30, 0.50, 0.16 + 0.03 * w), stopaP=(-0.28, 0.62, 0.34 - 0.03 * w), palceL=-50, palceP=-58)
        p["siegP"], p["siegL"] = (-0.46, -1.14, 1.16 - 0.20 * h), (0.30, -1.10, 0.98 - 0.06 * h)        # w układzie tułowia: przed siebie i w górę, pod brodą
        p["biegunP"], p["biegunL"] = (-0.9, 0.2, -0.6), (0.9, 0.2, -0.6)
        return p
    G.graj(H, gra_h, N, ziarno=1, po=lambda kl, t, K_: pel.krok(kl, t), wiatr=0.5)
    pel.zapisz(N, znak=0.60)
    q = np.random.default_rng(12)
    v, f = F.superel((1, 1, 1), 9.0, 4)
    for i in range(18):                                                                # klocki ich planety płyną obok w stronę kamery; przed planetą i przy nim pusto
        x, z_ = [(q.uniform(-3.2, -2.5), q.uniform(-0.4, 5.6)), (q.uniform(0.9, 3.0), q.uniform(-5.4, -3.0)), (q.uniform(-3.4, 3.4), q.uniform(5.9, 7.4)), (q.uniform(-3.4, -1.0), q.uniform(-7.4, -5.6))][i % 4]
        y = q.uniform(4, 30)
        bryly = L.Zbior()
        s = q.uniform(0.10, 0.34) * (1 + y / 22)
        bryly.dodaj(v * s, f, np.where((v[:, 2] > 0.45)[:, None], L.lin("57A839"), L.lin("7A4A26")))
        o = bryly.obiekt("bryla4", None, L.m_kolor("ziemia"))
        os_, ob = Vector(q.normal(0, 1, 3)).normalized(), q.uniform(-50, 50)
        for kl in range(-6, N + 9, 6):
            t = (kl - 1) / KL
            o.location = (x * (1 + y / 14) + 0.10 * t * math.copysign(1, x), y - 1.2 * t, z_ * (1 + y / 14) - 0.5 * t)
            o.rotation_quaternion = Quaternion(os_, rad(40 * i + ob * t))
            F.nagraj(o, kl)
    niebo()
    slonca(1.0, 1.2)
    tl = R.swiatlo("AREA", (2.5, 11.0, 5.0), (-0.6, 0, -0.8), 0, CIEP, 5.0)
    G.swiatlo_klatki(tl, N, lambda t: 2600 + 9000 * gl(t, bl - 0.4, kon))
    R.swiatlo("AREA", (-6.0, -9.0, 4.5), (-0.8, 0, -0.8), 900, "DCE4FF", 3.5)
    fr = R.swiatlo("AREA", (5.5, -6.0, 5.0), (-0.8, 0, -0.5), 0, "FFD6AC", 3.0)               # blask planety na twarzy
    G.swiatlo_klatki(fr, N, lambda t: 460 + 2200 * gl(t, bl - 0.4, kon))
    drobinki(N, (-4.5, 4.5), (-5, 6), (-7, 6), 80, 9, (-0.6, 0, -2.4))

    def kam(t):
        o = gl(t, -0.3, kon + 0.3)
        return kadr(11.6 - 1.7 * o, (0.05, 0, 0.35 - 0.10 * o), 13.0, (0.02 - 0.08 * o, -1, 0.02), przysl=1.8, ostrosc=(-0.8, 0.0, -0.5), reka=0.16)
    G.kamera(N, kam, [(bl, 0.05, 0.5)])
    daleka_kamera()
    bez_chmur(b, range(30, N + 1, 6), (0.34, 0.585, 0.74, 0.72))                            # krawędź planety za łapami


# ------------------------------------------------------------------ 8. zostaje pustka
def u8(N, D):
    pe, kon = -0.25, N / KL                                                            # pierwsza klatka: planeta już się otwiera
    kam0 = Vector((0, -10.2, 1.95))
    kier = Vector((0, math.cos(rad(14.2)), math.sin(rad(14.2))))
    kl_, M, rot = Z.planeta_klocki(tuple(kam0 + kier * 500), tuple(kam0), unies=12)
    print("klocki planety:", Z.klocki_w_proznie(kl_, N, M, rot, pe))
    # jądro: jasna kula, która świeci przez szczeliny i gaśnie; po niej w środku nie ma już nic
    cp = M @ Vector((0, 0, -CP))
    v, f = F.superel((1, 1, 1), 2, 20)
    ja = F.obiekt("jadro", F.siatka("jadro", v, f, F.m_swiatlo("jadro", "FFE6BE", 9.0)), None, cp)
    lu, sl = Z.poswiata(tuple(cp - kier * 70), 380, "FF6A22", 0.0, "FFF0D6", 3.0, tuple(kam0))
    pk = R.swiatlo("POINT", tuple(cp), (0, 0, 0), 0, "FF8436", 30.0)
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        ja.scale = (max(0.01, 88 * (0.80 + 0.22 * wyj(t, pe, pe + 0.9)) * (1 - gl(t, 0.25, 2.5))),) * 3
        F.nagraj(ja, kl, loc=False, rot=False, sk=True)
        Z.wartosc(sl, kl, 1.7 * gl(t, pe, pe + 0.5) * (1 - 0.92 * gl(t, 0.5, 3.5)))
    G.swiatlo_klatki(pk, N, lambda t: 5.0e6 * (1 - 0.95 * gl(t, 0.3, 2.6)))
    H = Z.bohater(gest=1.3)
    pel = Z.Peleryna(H, dl=1.50, dol=2.0, graw=0.9, wiatr=lambda t: (0.7 + 0.8 * szum(t, 3, 0.5), -7.0 * (1 - gl(t, 0.1, 1.7)) - 0.6 + 0.7 * szum(t, 5, 0.5), 1.4 * (1 - gl(t, 0.1, 1.7)) + 0.2), opor=2.4)

    def gra_h(t):                                                                     # fala odpycha go i mija; wisi w pustce i powoli spuszcza głowę
        o, f0, w = gl(t, 2.0, 3.5), 1 - gl(t, 0.1, 1.5), math.sin(t * 1.3)
        p = dict(poz=(0.05 * math.sin(t * 0.8), 0.55 - 0.55 * wyj(t, 0.0, 2.2), -0.45 + 0.09 * math.sin(t * 0.9 + 1)), kier=178 + 2 * w, lezy=-13 * f0 + 3 * o)
        p.update(tulow=(-4 * f0 + 5 * o, 0, 1.5 * w), glowa=(15 - 5 * f0 - 25 * o, 2, 3 * o), uchoL=(10 + 22 * f0 + 24 * o, 4 + 10 * f0 + 16 * o), uchoP=(10 + 22 * f0 + 24 * o, 4 + 10 * f0 + 16 * o),
                 stopaL=(0.27, 0.16 + 0.03 * w, -0.03), stopaP=(-0.25, 0.30, 0.09 - 0.03 * w), palceL=-42, palceP=-48, ogon=[(-52, 6 * w), (4, 10 * w), (14, 12 * w), (18, 14 * w), (16, 14 * w)])
        p["siegL"], p["siegP"] = (tuple(Vector((zn * (0.98 - 0.18 * o), -0.12, 0.10 - 0.22 * o + 0.03 * zn * w)).lerp(Vector((zn * 1.18, -0.30, 0.72)), f0)) for zn in (1, -1))
        p["biegunL"], p["biegunP"] = (0.8, 0.6, -0.4), (-0.8, 0.6, -0.4)
        return p
    G.graj(H, gra_h, N, ziarno=1, po=lambda kl, t, K_: pel.krok(kl, t), wiatr=0.3)
    pel.zapisz(N, znak=0.60)
    niebo()
    slonca(0.8, 0.0)
    ko = R.swiatlo("AREA", (0, 9.5, 6.0), (0, 0, 0.9), 0, CIEP, 5.0)
    G.swiatlo_klatki(ko, N, lambda t: 1100 + 5200 * (1 - gl(t, 0.2, 2.8)))
    R.swiatlo("AREA", (-5.5, -9.0, 5.0), (0, 0, 0.9), 900, "BFD0FF", 3.5)
    R.swiatlo("AREA", (5.5, -8.0, 2.0), (0, 0, 0.9), 240, "FFC6A6", 3.0)
    drobinki(N, (-3.5, 3.5), (-6, 5), (-2.0, 7.0), 80, 9, (0.05, -0.55, 0.12), bez=przed((0, -10.8, 2.0), [(0, 0.2, SH), (0, 0.0, 0.8 * SH)]))

    def kam(t):
        o = wyj(t, -0.6, kon + 0.4)
        p = kam0 + Vector((0.0, -1.6 * o, 0.10 * o))
        e = rad(9.8 + 0.6 * o)
        return dict(poz=tuple(p), cel=tuple(p + Vector((0, math.cos(e), math.sin(e))) * 10), ogn=35, przysl=2.2, ostrosc=(0.0, 0.0, 1.2), reka=0.08)
    G.kamera(N, kam, [(0.0, 0.05, 0.45)])
    daleka_kamera()


# ------------------------------------------------------------------ 9. dalej macha
def u9(N, D):
    un, od, kon = T["unosi"] - D, T["odjazd"] - D, N / KL
    a, Ms = jego_podworko(N)
    for kl in range(0, N + 2):
        Z.lufa_klatka(Ms, kl, CELU)
    for m, moc in (("pierscienie", 0.0), ("wylot", 0.02), ("on", 0.0)):                     # działo zgasło
        Z.moc_klatka(Ms[m], 1, moc)
    # pierścień z klocków tamtego świata: z podwórka go nie widać, dopiero gdy kamera odleci
    e, prawo = rad(74), Vector((1, 0, 0))
    patrz, gora = Vector((math.sin(rad(4)) * math.cos(e), -math.cos(rad(4)) * math.cos(e), math.sin(e))), Vector((0, math.sin(e), math.cos(e)))
    pi = Z.pierscien_klockow((0, 0, -CP), patrz * math.cos(rad(74)) + (gora * math.cos(rad(20)) + prawo * math.sin(rad(20))) * math.sin(rad(74)))
    q0 = pi.rotation_quaternion.copy()
    for kl in range(-6, N + 9, 6):
        pi.rotation_quaternion = q0 @ L.Q(L.Z, 1.6 * (kl - 1) / KL)
        F.nagraj(pi, kl, loc=False)
    H = Z.bohater(gest=1.35)
    dlugie_lapy(H, 1.10)
    pel = Z.Peleryna(H, wiatr=lambda t: (1.3 + 0.8 * szum(t, 3, 0.5), 1.0 + 0.7 * szum(t, 5, 0.5), 0.3), podloga=0.02)

    def gra(t):                                                                       # ta sama łapa, ten sam gest, tylko powoli
        w = gl(t, un, un + 0.95)
        p = dict(poz=tuple(KRZ), kier=0, tulow=(-2 + 2 * (1 - w), 0, -2.5 * w), biodra=(0, 0, -0.015), stopaL=(0.32, 0, 0), stopaP=(-0.32, 0, 0), skretL=10, skretP=-10, glowa=(8 + 13 * gl(t, 0.0, un + 0.25), 0, 4 * w),
                 oczy=dict(zamk=0.16, dol=0.14, z=0.030, zrenica=0.158), brwi=(0.10, 0.10, -24), usta=0.05, usmiech=-0.85, uchoL=(26, 18), uchoP=(26, 18), ogon=[(-50, 10), (10, 16), (24, 14), (26, 10), (20, 6)])
        macha(p, "P", t - un, w, 0.85, 0.0, 1.1, 54.0, 1.18)
        p["siegL"], p["biegunL"] = (0.74, -0.10, -0.16), (0.9, 0.3, -0.2)
        return p
    G.graj(H, gra, N, ziarno=1, mrug=(1.9,), po=lambda kl, t, K_: pel.krok(kl, t))
    pel.zapisz(N)
    niebo()
    slonca(0.8, 0.6)
    R.swiatlo("AREA", (3.5, -11.0, 8.0), (0.3, -0.7, 1.6), 1500, "CFDAFF", 3.0)               # księżycowe światło, bez ognia
    R.swiatlo("AREA", (-6.0, -8.0, 2.4), (0.3, -0.7, 1.4), 420, "FFC08A", 3.0)                # opadający żar
    R.swiatlo("AREA", (-4.0, 6.0, 6.5), (0.3, -0.7, 1.6), 1500, "9FB8FF", 3.0)
    drobinki(N, (-4.0, 4.2), (-7, 6), (0.2, 8.0), 95, 9, (0.10, 0.0, -0.40), (0.010, 0.030), bez=przed((0.1, -9.4, 3.3), [(KRZ.x, KRZ.y, SH)]))

    def kam(t):
        u = gl(t, od, kon + 0.20)
        poz, cel, d = lot(1 - u, cel0=(0, 58, -124), d0=1400.0, **ODLOT)
        return dict(poz=tuple(poz), cel=tuple(cel), ogn=52, przysl=2.4, ostrosc=d - 0.3 * min(1, 20 / d), reka=0.08)
    G.kamera(N, kam)
    daleka_kamera()


# ------------------------------------------------------------------ uruchomienie
def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    _, od, do, nazwa = UJECIA[nr]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


CZESCI = {}
KOLEJNOSC = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]


def main():
    nr, kat = int(A[0]), A[1]
    nazwa, od, N, przes, kn = zakres(nr)
    sz, wy = [int(q) for q in opcja("--rozm", "810x1440").split("x")]
    kl = [int(q) for q in opcja("--klatki", "").split(",") if q]
    t0 = time.time()
    R.nowa_scena()
    globals()["u%d" % nr](N, od)
    R.ustaw(sz, wy, int(opcja("--probki", "48")), ruch="--bez-rozmycia" not in A)
    bpy.context.scene.cycles.transparent_max_bounces = 256 if nr == 6 else 96                # nieodsłonięte pęknięcia i zniknięte włosy: przy limicie 8 zostają czarne odłamki
    print("ujęcie %d „%s”: %d klatek, scena %.1f s, obiektów %d" % (nr, nazwa, N, time.time() - t0, len(bpy.data.objects)))
    kd = os.path.join(kat, "u%02d" % kn)
    os.makedirs(kd, exist_ok=True)
    sc = bpy.context.scene
    t0, ile, co = time.time(), 0, int(opcja("--co", "1"))
    for k in kl or sorted({*range(1, N + 1, co), N}):
        plik = os.path.join(kd, "%04d.png" % (k + przes))
        if not kl and os.path.exists(plik) and os.path.getsize(plik) > 5000:
            continue
        sc.frame_set(k)
        sc.render.filepath = plik
        bpy.ops.render.render(write_still=True)
        ile += 1
    if ile:
        print("ujęcie %d: %d klatek w %.0f s (%.1f s na klatkę)" % (nr, ile, time.time() - t0, (time.time() - t0) / ile))


if __name__ == "__main__":
    main()
