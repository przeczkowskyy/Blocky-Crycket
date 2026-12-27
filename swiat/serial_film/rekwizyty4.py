# -*- coding: utf-8 -*-
"""Rekwizyty odcinka 4 „My Grandma Is Level 99”: Thorn Wolf z gry w wersji filmowej (futro, te same bryły i barwy co swiat/postacie/cierniowy_wilk.py),
czerwona włóczka, sweter na trzy głowy, okulary babci, skrzynia z medalem i zdjęcie taty z mamą.

Układ wilka: jednostki gry w środku (x, −z, y), pyskiem w −Y, `root` ma skalę WSK. Kąty jak u kotów: (przód, obrót w swoją lewą, przechył).
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import film as F
import kot as C
import rekwizyty3 as K3
import rezyser as R  # noqa: F401
from film import gl, hex_, imp, obiekt, pusty, siatka, superel, szum

X, Y, Zo = (1, 0, 0), (0, 1, 0), (0, 0, 1)
WSK = 0.55                                                                     # wilk w kłębie ok. 1,6 studa (Crycket ma 2,1)
rad = math.radians


def Q(os_, st):
    return Quaternion(os_, rad(st))


def _qk(k):
    """(przód = nosem w dół, obrót w swoją lewą, przechył)."""
    return Q(Zo, k[1]) @ Q(X, k[0]) @ Q(Y, k[2])


def lin(h):
    return np.array(hex_(h))[:3]


# ------------------------------------------------------------------ wilk
WK = {k: lin(v) for k, v in dict(futro="4A5068", ciemne="262A3B", jasne="939BB4", tusz="16141E").items()}
W_OKO = ("FFF1B8", "FFB52A", "E8620A", "2E0E02")
NOGI = dict(pL=("klatka", (0.40, -0.80, -0.20), 1.05, 0.78, (0, 1, 0), 0.42), pP=("klatka", (-0.40, -0.80, -0.20), 1.05, 0.78, (0, 1, 0), 0.42),
            tL=("zad", (0.40, 0.70, -0.10), 0.996, 1.177, (0, -1, 0), 0.30), tP=("zad", (-0.40, 0.70, -0.10), 0.996, 1.177, (0, -1, 0), 0.30))
STOI = dict(pL=(0.40, -1.02, 0), pP=(-0.40, -1.02, 0), tL=(0.40, 1.42, 0), tP=(-0.40, 1.42, 0))


def kolec(dl, r, zagiecie=0.25, seg=9):
    """Stożek zagięty do tyłu (+Y), podstawą w zerze."""
    s = np.linspace(0, 1, 9)
    p = np.stack([0 * s, zagiecie * dl * s ** 1.8, dl * s], 1)
    return F.rura(p, np.maximum(0.004, r * (1 - s ** 0.9 * 0.985)), seg)


def _ciern(rodzic, poz, dl, r, rot, mat="kolec", nazwa="ciern"):
    v, f = kolec(dl, r)
    return obiekt(nazwa, siatka(nazwa, v, f, _mw(mat)), rodzic, poz, rot)


def _mw(n):
    if n == "kolec":
        return F.m_gladki("w_kolec", "E2CB95", 0.45, polysk=0.25, sss=0.12)
    if n == "kosc":
        return F.m_gladki("w_kosc", "F4EEDC", 0.25, polysk=0.6, sss=0.15)
    if n == "pnacze":
        return F.m_gladki("w_pnacze", "46702C", 0.55, polysk=0.1, szum_sk=9.0)
    if n == "gardlo":
        return F.m_gladki("w_gardlo", "7A1F33", 0.28, polysk=0.7, sss=0.35)
    if n == "gleb":
        return F.m_gladki("w_gleb", "1A0408", 0.6)
    if n == "jezyk":
        return F.m_gladki("w_jezyk", "C94A66", 0.30, polysk=0.6, sss=0.35)
    if n == "nos":
        return F.m_gladki("w_nos", "14121B", 0.30, polysk=0.9)
    raise KeyError(n)


def pnacze(rodzic, pkt, r=0.045, kolce=7, liscie=2, ziarno=0, nazwa="pnacze"):
    """Pęd jeżyny wzdłuż krzywej (punkty w układzie rodzica) z kolcami i listkami."""
    rng = np.random.default_rng(ziarno + 40)
    p = np.asarray(pkt, float)
    s = np.linspace(0, len(p) - 1, 60)
    i = np.minimum(s.astype(int), len(p) - 2)
    u = (s - i)[:, None]
    # gładka krzywa Catmulla-Roma
    q = np.concatenate([p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]])
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    k = 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    v, f = F.rura(k, r * (1 - 0.35 * np.linspace(0, 1, 60)), 9)
    o = obiekt(nazwa, siatka(nazwa, v, f, _mw("pnacze")), rodzic)
    sr = k.mean(0)
    for j in range(kolce):
        n = int(4 + (j + 0.5) * 52 / kolce)
        kier = Vector(k[n] - sr).normalized() + Vector(rng.normal(0, 0.35, 3))
        _ciern(rodzic, tuple(k[n]), 0.15, 0.028, Vector(Zo).rotation_difference(kier))
    for j in range(liscie):
        n = int(rng.integers(8, 52))
        kier = Vector(k[n] - sr).normalized() + Vector(rng.normal(0, 0.5, 3))
        v, f = K3.lisc(0.26, 0.17)
        obiekt("lisc_w", siatka("lisc_w", v, f, F.m_gladki("w_lisc", "5C8A3A", 0.55, sss=0.2)), rodzic, tuple(k[n]), Vector(Y).rotation_difference(kier))
    return o


def wilk(imie="wilk", gest=1.0, sk=1.0, ciernie=True, ziarno=0, w_swetrze=False):
    """`w_swetrze`: bez futra, kolców i pnączy pod swetrem, a zamiast futra na udach rękawy ze ściągaczem (reszta swetra: `sweter`)."""
    B, G = {}, 2350 * gest
    root = B["root"] = pusty(imie)
    root.scale = (WSK * sk,) * 3
    kor = B["kor"] = pusty(imie + "_kor", root, (0, 0, 2.45))
    kl_ = B["klatka"] = pusty(imie + "_klatka", kor, (0, -0.2, 0))
    za = B["zad"] = pusty(imie + "_zad", kor, (0, 0.6, 0))
    sz = B["szyja"] = pusty(imie + "_szyja", kl_, (0, -1.0, 0.15))
    H = B["glowa"] = pusty(imie + "_glowa", sz, (0, -0.55, 0.30))
    fu, ci, ja = WK["futro"], WK["ciemne"], WK["jasne"]

    def kolor(gora=0.30, dol=-0.32, sila=1.0):
        def k(p):
            z = p[:, 2]
            a = np.clip((z - gora) / 0.12, 0, 1)[:, None] * sila
            b = np.clip((dol - z) / 0.14, 0, 1)[:, None]
            pl = 0.10 * np.sin(p[:, 0] * 9 + p[:, 1] * 6 + ziarno)[:, None]
            return np.clip((fu * (1 - a) + ci * a) * (1 - b) + ja * b, 0, 1) * (1 + pl)
        return k

    def fut(nz, rodz, sr, rozm, kol, dl=0.17, czes=(0, 0.9, -0.35), n=4.4, g=14, rot=None, ksz=None, maska=None, dl_fn=None, ge=1.0):
        v, f = superel(tuple(q / 2 for q in rozm), n, g, ksz)
        return F.futro(imie + nz, v, f, rodz, kol, dl, G * ge, czes, maska, sr, gr=0.0095, dl_fn=dl_fn, rot=rot)
    if not w_swetrze:
        fut("_f_klatka", kl_, (0, -0.65, 0), (1.15, 1.5, 1.1), kolor(), 0.18, dl_fn=lambda p: 1 + 0.9 * np.clip((p[:, 2] - 0.35) / 0.2, 0, 1) + 0.8 * np.clip((-p[:, 1] - 0.35) / 0.3, 0, 1) * (p[:, 2] < 0))
        fut("_f_talia", kor, (0, 0.38, 0.05), (0.86, 1.15, 0.70), kolor(0.18, -0.2), 0.17)
        fut("_f_zad", za, (0, 0.72, 0), (1.05, 0.85, 0.90), kolor(0.24, -0.3), 0.19, dl_fn=lambda p: 1 + 0.6 * np.clip((p[:, 2] - 0.25) / 0.2, 0, 1))
    fut("_f_szyja", sz, (0, -0.38, 0.20), (0.82, 1.0, 0.86), kolor(0.12, -0.18), 0.27, (0, 0.8, -0.5), 3.4, 14, _qk((-28, 0, 0)),
        dl_fn=lambda p: 1 + 0.55 * np.clip((p[:, 2] - 0.1) / 0.2, 0, 1) + 0.5 * np.clip((-p[:, 2] - 0.1) / 0.2, 0, 1))

    # --- głowa
    def bez_oczu(p):
        ok = np.ones(len(p), bool)
        for zn in (1, -1):
            ok &= ~((p[:, 1] < -0.3) & (((p[:, 0] - zn * 0.324) / 0.235) ** 2 + ((p[:, 2] - 0.18) / 0.175) ** 2 < 1))
        return ok

    def kgl(p):
        c = kolor(0.20, -0.30)(p)
        s = np.clip((0.10 - np.abs(p[:, 0])) / 0.05, 0, 1)[:, None] * (p[:, 2] > 0.1)[:, None] * 0.8     # ciemna strzałka na czole
        bo = np.clip((np.abs(p[:, 0]) - 0.46) / 0.1, 0, 1)[:, None] * (p[:, 2] < 0.05)[:, None] * 0.75     # jaśniejsze bokobrody
        c = c * (1 - s) + ci * s
        return c * (1 - bo) + ja * bo
    fut("_f_czaszka", H, (0, -0.54, 0.32), (1.26, 1.14, 1.02), kgl, 0.13, lambda p: np.stack([p[:, 0] * 1.1, np.full(len(p), 0.8), -0.45 + 0 * p[:, 0]], 1), 4.4, 20, None, None, bez_oczu,
        lambda p: 1 + 1.5 * np.clip((np.abs(p[:, 0]) - 0.5) / 0.1, 0, 1) * (p[:, 2] < 0.05) * (p[:, 1] > -0.35), 1.15)
    kku = lambda p: np.where((p[:, 2] > 0.10)[:, None], ci * 0.75 + fu * 0.25, fu * 0.45 + ja * 0.55)
    fut("_f_kufa", H, (0, -1.50, 0.14), (0.744, 0.98, 0.46), kku, 0.075, (0, 1, 0.1), 3.8, 16, None, lambda v: np.stack([v[:, 0] * (1 + 0.13 * v[:, 1] / 0.49), v[:, 1], v[:, 2] * (1 + 0.10 * v[:, 1] / 0.49)], 1),
        lambda p: p[:, 2] > -0.17, None, 1.5)
    v, f = superel((0.17, 0.12, 0.115), 2.8, 12, lambda v: np.stack([v[:, 0] * (1 + 0.35 * v[:, 2] / 0.115), v[:, 1], v[:, 2]], 1))
    obiekt(imie + "_nos", siatka("w_nos", v, f, _mw("nos")), H, (0, -2.03, 0.27))
    for zn in (1, -1):                                                         # nozdrza
        v, f = superel((0.035, 0.03, 0.028), 2.0, 8)
        obiekt(imie + "_nozdrze", siatka("w_nozdrze", v, f, _mw("gleb")), H, (zn * 0.072, -2.135, 0.25))
    # wnętrze pyska: podniebienie, gardło, zęby
    v, f = superel((0.32, 0.46, 0.055), 3.0, 12, lambda v: np.stack([v[:, 0], v[:, 1], v[:, 2] + 0.018 * np.sin(v[:, 1] * 38)], 1))
    obiekt(imie + "_podniebienie", siatka("w_podn", v, f, _mw("gardlo")), H, (0, -1.44, -0.055))
    v, f = superel((0.40, 0.30, 0.30), 2.6, 12)
    obiekt(imie + "_gardlo", siatka("w_gard", v, f, _mw("gleb")), H, (0, -0.86, -0.06))
    zab = lambda rodz, x, y, z, dl, r, dol: _ciern(rodz, (x, y, z), dl, r, Q(X, 180 if not dol else 0) @ Q(Zo, 180 if not dol else 0), "kosc", imie + "_zab")
    for zn in (1, -1):
        zab(H, zn * 0.255, -1.83, -0.03, 0.36, 0.062, False)
        for i, y in enumerate((-1.60, -1.42, -1.24, -1.06)):
            zab(H, zn * 0.305, y, -0.05, 0.13 + 0.02 * (i % 2), 0.045, False)
        for x in (0.055, 0.145):
            zab(H, zn * x, -1.93, -0.04, 0.12, 0.036, False)
    J = B["szczeka"] = pusty(imie + "_szczeka", H, (0, -0.72, -0.10))
    kzu = lambda p: np.where((p[:, 2] > 0.02)[:, None], fu, fu * 0.35 + ja * 0.65)
    fut("_f_zuchwa", J, (0, -0.64, -0.19), (0.58, 1.02, 0.22), kzu, 0.085, (0, 1, -0.3), 3.6, 14, None, lambda v: np.stack([v[:, 0] * (1 + 0.16 * v[:, 1] / 0.5), v[:, 1], v[:, 2]], 1), lambda p: p[:, 2] < 0.075, None, 1.4)
    v, f = superel((0.255, 0.45, 0.05), 3.0, 12)
    obiekt(imie + "_dziaslo", siatka("w_dzi", v, f, _mw("gardlo")), J, (0, -0.63, -0.095))
    v, f = superel((0.165, 0.46, 0.05), 2.6, 16, lambda v: np.stack([v[:, 0] * (1 - 0.18 * (v[:, 1] < -0.25)), v[:, 1], v[:, 2] + 0.06 * np.sin((v[:, 1] + 0.46) * 3.4) - 0.022 * np.exp(-(v[:, 0] / 0.03) ** 2) * (v[:, 2] > 0)], 1))
    B["jezyk"] = obiekt(imie + "_jezyk", siatka("w_jez", v, f, _mw("jezyk")), J, (0, -0.62, -0.055))
    for zn in (1, -1):
        zab(J, zn * 0.215, -1.05, -0.07, 0.26, 0.052, True)
        for i, y in enumerate((-0.86, -0.70, -0.54, -0.38)):
            zab(J, zn * 0.245, y, -0.08, 0.11 + 0.02 * (i % 2), 0.040, True)
        zab(J, zn * 0.07, -1.10, -0.07, 0.09, 0.032, True)
    # oczy bursztynowe z pionową źrenicą, ciężkie brwi w kształcie litery V
    mo = K3._mat_oko_s("oko_wilk", W_OKO)
    B["oczy"], B["brwi"] = [], []
    powm = F.m_gladki("w_powieka", "20222F", 0.7, puch=0.4)
    for zn, s in ((1, "L"), (-1, "P")):
        O = K3.oko_s(H, (zn * 0.324, -1.055, 0.50), (1.0, 0.80, 0.70), powm, None, imie + "_oko" + s, mo)
        O["r"].rotation_quaternion = Q(Y, -zn * 14)
        B["oczy"].append(O)
        b = pusty(imie + "_brew" + s, H, (zn * 0.336, -1.13, 0.71))
        fut("_f_brew", b, (0, 0, 0), (0.56, 0.17, 0.16), lambda p: np.tile(ci * 0.8, (len(p), 1)), 0.085, (zn * 1.0, 0.1, 0.3), 3.0, 9, ge=1.9)
        B["brwi"].append(b)
        u = B["ucho" + s] = pusty(imie + "_ucho" + s, H, (zn * 0.37, -0.32, 0.72))
        v2, f2 = superel((1, 1, 1), 2.6, 12)
        t = (v2[:, 2] + 1) / 2
        q = np.stack([v2[:, 0] * (0.245 * (1 - t ** 1.2) + 0.03), v2[:, 1] * (0.13 * (1 - t) + 0.03) + 0.05 * t ** 2, t * 0.80], 1)

        def kuc(p):
            wn = ((p[:, 1] < -0.01) & (np.abs(p[:, 0]) < 0.15 * (1 - p[:, 2] / 0.8)) & (p[:, 2] > 0.06))[:, None]
            cz = np.clip((p[:, 2] - 0.45) / 0.15, 0, 1)[:, None]
            return np.where(wn, lin("6A5468"), fu) * (1 - cz) + ci * cz
        F.futro(imie + "_f_ucho" + s, q, f2, u, kuc, 0.10, G * 1.2, (0, 0.2, 1.0), gr=0.0095)

    # --- nogi
    knog = lambda p: np.where((p[:, 2] < -0.25)[:, None], fu * 0.7 + ci * 0.3, fu)
    for n, (rodz, pt, l1, l2, _, wys) in NOGI.items():
        gor = B[n + "1"] = pusty(imie + n + "1", B[rodz], pt)
        dol = B[n + "2"] = pusty(imie + n + "2", gor, (0, 0, -l1))
        lap = B[n + "3"] = pusty(imie + n + "3", dol, (0, 0, -l2))
        prz = n[0] == "p"
        if w_swetrze:
            _rekaw4(gor, l1, prz)
        else:
            fut("_f_" + n + "g", gor, (0, 0, -l1 / 2), (0.42, 0.52, l1 + 0.24) if prz else (0.48, 0.74, l1 + 0.22), lambda p: np.tile(fu, (len(p), 1)), 0.14, (0, 0.5, -1), 3.4, 10)
        fut("_f_" + n + "d", dol, (0, 0, -l2 / 2), (0.33, 0.37, l2 + 0.20), knog, 0.11, (0, 0.4, -1), 3.4, 10)
        z = -wys + 0.13
        fut("_f_" + n + "l", lap, (0, -0.12, z), (0.46, 0.58, 0.26), lambda p: np.where((p[:, 1] < -0.1)[:, None], ja * 0.7 + fu * 0.3, fu), 0.075, (0, -0.3, -0.6), 3.2, 10, ge=1.2)
        for x in (-0.14, 0.0, 0.14):
            _ciern(lap, (x, -0.37, z - 0.03), 0.17, 0.042, Q(X, 100), "kosc", imie + "_pazur")

    # --- ogon: dwa cienkie człony i kłąb jeżyn na końcu
    rodz, B["ogon"] = za, []
    for i, L in enumerate((0.0, 0.42, 0.46, 0.44)):
        o = pusty(imie + "_ogon%d" % i, rodz, (0, 1.12, 0.27) if i == 0 else (0, L, 0))
        r1 = (0.30, 0.28, 0.42, 0.50)[i]
        fut("_f_ogon%d" % i, o, (0, 0.21, 0), (r1, 0.56, r1), lambda p, i=i: np.tile(fu if i < 2 else ci, (len(p), 1)), 0.17 + 0.05 * i, (0, 1, 0), 2.4, 9)
        B["ogon"].append(o)
        rodz = o
    if ciernie:
        rng = np.random.default_rng(ziarno + 5)
        for i in range(9):                                                     # kłąb: pętle jeżyn wokół dwóch ostatnich członów
            fi = np.linspace(0, 2 * math.pi, 7) + rng.uniform(0, 6)
            r1, r2 = rng.uniform(0.34, 0.50), rng.uniform(0.30, 0.46)
            os_ = Quaternion(Vector(rng.normal(0, 1, 3)).normalized(), rng.uniform(0, 3))
            pk = [tuple(os_ @ Vector((r1 * math.cos(q), r2 * math.sin(q), 0.10 * math.sin(2 * q))) + Vector((0, 0.25 + 0.14 * (i % 3), 0))) for q in fi]
            pnacze(B["ogon"][2 + i % 2], pk, 0.036, 6, 2, ziarno * 50 + i, imie + "_jezyna")
    if ciernie and not w_swetrze:                                              # kolce wzdłuż grzbietu i pnącza
        for rodz, y, z, dl, kat in ((sz, 0.12, 0.58, 0.46, 38), (kl_, -0.75, 0.52, 0.56, 34), (kl_, -0.20, 0.52, 0.60, 32), (za, 0.10, 0.38, 0.48, 34), (za, 0.72, 0.42, 0.54, 36), (za, 1.08, 0.36, 0.42, 44)):
            _ciern(rodz, (0, y, z), dl + 0.12, 0.105, Q(X, -kat), nazwa=imie + "_kolec")
            for zn in (1, -1):
                _ciern(rodz, (zn * 0.24, y + 0.16, z - 0.05), dl * 0.62, 0.075, Q(Y, zn * 20) @ Q(X, -kat - 6), nazwa=imie + "_kolec")

        def opaska(rodz, sr, a, b, pochyl, ziar, faza=0.0):
            fi = np.linspace(0, 2 * math.pi, 15) + faza
            pk = []
            for j, q in enumerate(fi):
                c, s = math.cos(q), math.sin(q)
                m = (abs(c) ** 4.4 + abs(s) ** 4.4) ** (-1 / 4.4)
                pk.append((sr[0] + a * c * m, sr[1] + pochyl * s * m + 0.05 * math.sin(3 * q), sr[2] + b * s * m))
            pnacze(rodz, pk, 0.050, 8, 3, ziar, imie + "_pnacze")
        opaska(kl_, (0, -0.95, 0), 0.63, 0.61, 0.28, ziarno * 50 + 21)
        opaska(kl_, (0, -0.35, 0), 0.63, 0.61, -0.25, ziarno * 50 + 22, 1.2)
        opaska(za, (0, 0.70, 0), 0.58, 0.51, 0.22, ziarno * 50 + 23, 2.0)
        opaska(sz, (0, -0.12, 0.10), 0.52, 0.54, 0.24, ziarno * 50 + 24, 0.6)
    return dict(B=B, imie=imie, sk=sk)


def wilk_poza(W, kl, poz=(0, 0, 0), kier=0.0, wznios=0.0, kor=(0, 0, 0), kor_rot=(0, 0, 0), klatka=(0, 0, 0), zad=(0, 0, 0), szyja=(0, 0, 0), glowa=(0, 0, 0), szczeka=0.0, uszy=(0, 0),
              ogon=None, oczy=None, brwi=0.0, lapy=None, lapy_ciala=False, stopy=None, jezyk=0.0):
    """lapy = położenia łap {pL, pP, tL, tP} w układzie wilka (jednostki gry; przy `lapy_ciala` względem środka tułowia, do skoków); stopy = pochylenie łap w stopniach;
    szczeka 0..1 (1 = rozwarta na 58°), brwi −1..1 (dodatnie = groźniej), uszy = (położone, na boki)."""
    B = W["B"]
    B["root"].location = poz
    B["root"].rotation_quaternion = Q(Zo, kier) @ Q(X, wznios)
    F.nagraj(B["root"], kl)
    B["kor"].location = (kor[0], kor[1], 2.45 + kor[2])
    B["kor"].rotation_quaternion = _qk(kor_rot)
    F.nagraj(B["kor"], kl)
    for n, k in (("klatka", klatka), ("zad", zad), ("szyja", szyja), ("glowa", glowa)):
        B[n].rotation_quaternion = _qk(k)
        F.nagraj(B[n], kl, loc=False)
    B["szczeka"].rotation_quaternion = Q(X, 58 * szczeka)
    F.nagraj(B["szczeka"], kl, loc=False)
    B["jezyk"].rotation_quaternion = Q(X, -9 * szczeka + 14 * jezyk)
    F.nagraj(B["jezyk"], kl, loc=False)
    for zn, s in ((1, "L"), (-1, "P")):
        B["ucho" + s].rotation_quaternion = Q(X, -uszy[0]) @ Q(Y, zn * (14 + uszy[1]))
        F.nagraj(B["ucho" + s], kl, loc=False)
    oc = dict(zamk=0.18, dol=0.10, zrenica=0.045, moc=1.0)
    oc.update(oczy or {})
    for O in B["oczy"]:
        K3.oko_klatka(O, kl, **oc)
    for b, zn in zip(B["brwi"], (1, -1)):
        b.location = (zn * 0.336, -1.13, 0.71 - 0.05 * brwi)
        b.rotation_quaternion = Q(Y, -zn * (20 + 12 * brwi))
        F.nagraj(b, kl)
    og = ogon or [(-8, 0), (6, 0), (10, 0), (10, 0)]
    for o, (a, b) in zip(B["ogon"], og):
        o.rotation_quaternion = Q(Zo, b) @ Q(X, a)
        F.nagraj(o, kl, loc=False)
    # nogi: dwie kości i łapa ustawiona płasko
    qk = B["kor"].rotation_quaternion
    la = dict(STOI)
    la.update(lapy or {})
    st = stopy or {}
    for n, (rodz, pt, l1, l2, bie, wys) in NOGI.items():
        qr = qk @ B[rodz].rotation_quaternion
        p0 = B["kor"].location + qk @ Vector((0, -0.2 if rodz == "klatka" else 0.6, 0))
        cel = Vector(la[n])
        if lapy_ciala:
            cel = B["kor"].location + qk @ cel
        else:
            cel = cel + Vector((0, 0, wys))
        kon, S = qr.inverted() @ (cel - p0), Vector(pt)
        kol, kn = F.ik2(S, kon, l1, l2, bie)
        q1 = Vector((0, 0, -1)).rotation_difference(kol - S)
        q2 = Vector((0, 0, -1)).rotation_difference(q1.inverted() @ (kn - kol))
        B[n + "1"].rotation_quaternion, B[n + "2"].rotation_quaternion = q1, q2
        pl = Q(X, st.get(n, 0.0))
        B[n + "3"].rotation_quaternion = (qr @ q1 @ q2).inverted() @ (qk @ pl if lapy_ciala else pl)
        for i in "123":
            F.nagraj(B[n + i], kl, loc=False)


def polacz(a, b, u):
    """Mieszanie dwóch póz wilka (słowniki o tych samych kluczach); u 0..1."""
    w = {}
    for k in set(a) | set(b):
        x, y = a.get(k), b.get(k)
        if x is None or y is None or isinstance(x, bool):
            w[k] = y if x is None or (y is not None and u >= 0.5) else x
        elif isinstance(x, dict):
            w[k] = {q: (tuple(np.asarray(x.get(q, y.get(q)), float) * (1 - u) + np.asarray(y.get(q, x.get(q)), float) * u) if np.ndim(x.get(q, y.get(q))) else x.get(q, y.get(q)) * (1 - u) + y.get(q, x.get(q)) * u)
                    for q in set(x) | set(y)}
        elif isinstance(x, list):
            w[k] = [tuple(np.asarray(p, float) * (1 - u) + np.asarray(q, float) * u) for p, q in zip(x, y)]
        elif np.ndim(x):
            w[k] = tuple(np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u)
        else:
            w[k] = x * (1 - u) + y * u
    return w


def na_cialo(p):
    """Ta sama poza, ale łapy liczone od tułowia (jak w skoku): dzięki temu stanie, skok i siad mieszają się bez przeskoku."""
    if p.get("lapy_ciala"):
        return dict(p)
    q = _qk(p.get("kor_rot", (0, 0, 0)))
    kr = Vector(p.get("kor", (0, 0, 0))) + Vector((0, 0, 2.45))
    la = dict(STOI)
    la.update(p.get("lapy") or {})
    st = p.get("stopy") or {}
    w = dict(p, lapy_ciala=True)
    w["lapy"] = {n: tuple(q.inverted() @ (Vector(v) + Vector((0, 0, NOGI[n][5])) - kr)) for n, v in la.items()}
    w["stopy"] = {n: st.get(n, 0.0) - p.get("kor_rot", (0, 0, 0))[0] for n in NOGI}
    return w


def pysk(W):
    """Środek rozwartej paszczy w świecie (po zapisaniu pozy i odświeżeniu sceny)."""
    B = W["B"]
    return (B["szczeka"].matrix_world @ Vector((0, -0.78, 0.0)) + B["glowa"].matrix_world @ Vector((0, -1.62, -0.05))) / 2


def celuj(W, p, cel):
    """Takie `poz`, przy którym w pozie p środek paszczy trafia w punkt `cel`."""
    wilk_poza(W, -40, **dict(p, poz=(0, 0, 0)))
    bpy.context.view_layer.update()
    d = Vector(cel) - pysk(W)
    return d


# pozy wzorcowe (jednostki gry)
WARCZY = dict(kor=(0, 0.1, -0.35), kor_rot=(4, 0, 0), szyja=(14, 0, 0), glowa=(-6, 0, 0), szczeka=0.22, uszy=(38, 8), brwi=1.0, oczy=dict(zamk=0.12, zrenica=0.03, moc=1.3),
              lapy=dict(pL=(0.46, -1.30, 0), pP=(-0.46, -1.05, 0), tL=(0.46, 1.35, 0), tP=(-0.46, 1.62, 0)), ogon=[(8, 0), (10, 0), (8, 0), (6, 0)])
SKOK = dict(kor=(0, 0, 0), kor_rot=(-6, 0, 0), klatka=(-8, 0, 0), zad=(10, 0, 0), szyja=(-6, 0, 0), glowa=(-10, 0, 0), szczeka=0.95, uszy=(46, 4), brwi=1.0, oczy=dict(zamk=0.0, zrenica=0.03, moc=1.5), lapy_ciala=True,
            lapy=dict(pL=(0.44, -2.55, 0.05), pP=(-0.44, -2.75, 0.25), tL=(0.40, 2.95, -0.75), tP=(-0.40, 3.10, -0.55)), stopy=dict(pL=-50, pP=-55, tL=62, tP=66), ogon=[(4, 0), (6, 0), (6, 0), (4, 0)])
SIEDZI = dict(kor=(0, 0.35, -0.62), kor_rot=(-40, 0, 0), klatka=(6, 0, 0), zad=(-14, 0, 0), szyja=(22, 0, 0), glowa=(18, 0, 0), szczeka=0.0, uszy=(4, 0), brwi=-0.4, oczy=dict(zamk=0.1, zrenica=0.09),
              lapy=dict(pL=(0.36, -0.95, 0), pP=(-0.36, -0.95, 0), tL=(0.62, 0.75, 0), tP=(-0.62, 0.75, 0)), ogon=[(44, 0), (4, 0), (0, 0), (2, 0)])

# w swetrze tułów jest sztywny (klatka i zad bez skrętu), głowy wysoko, żeby było widać golfy i serce
W_SWETRZE = dict(kor=(0, 0, 0), kor_rot=(0, 0, 0), klatka=(0, 0, 0), zad=(0, 0, 0), szyja=(-40, 0, 0), glowa=(37, 0, 0), szczeka=0.0, uszy=(16, 26), brwi=-2.7, oczy=dict(zamk=0.0, zrenica=0.11, moc=0.55, dol=0.06),
                 lapy=dict(pL=(0.40, -0.92, 0), pP=(-0.40, -0.92, 0), tL=(0.42, 1.36, 0), tP=(-0.42, 1.36, 0)), ogon=[(-46, 0), (10, 0), (10, 0), (10, 0)])
S_SWETRZE = dict(W_SWETRZE, kor=(0, 0.35, -0.60), kor_rot=(-33, 0, 0), szyja=(-14, 0, 0), glowa=(44, 0, 0), lapy=dict(pL=(0.38, -0.92, 0), pP=(-0.38, -0.92, 0), tL=(0.58, 0.72, 0), tP=(-0.58, 0.72, 0)), ogon=[(40, 0), (4, 0), (0, 0), (2, 0)])


# ------------------------------------------------------------------ czerwona włóczka
CZERWIEN = (0.80, 0.045, 0.035)


def m_wloczka():
    """Dwa skręcone pasma (z UV krzywej: U wzdłuż, V dookoła), ciemniejsze w rowku, z meszkiem."""
    n = "wloczka4"
    if n in F._mat:
        return F._mat[n]
    m, w, l, out = F._wezly(n)
    uv = w("TexCoord")
    s = w("SeparateXYZ")
    l(uv, s, "UV")
    a = w("Attribute", attribute_type="OBJECT", attribute_name="skret")
    mu = w("Math", operation="MULTIPLY")
    l(s, mu, 0, 0), l(a, mu, "Fac", 1)
    ad = w("Math", operation="ADD")
    l(mu, ad, 0, 0), l(s, ad, 1, 1)
    pi = w("Math", operation="MULTIPLY", in_1=2 * math.pi)
    l(ad, pi)
    si = w("Math", operation="SINE")
    l(pi, si)
    ab = w("Math", operation="ABSOLUTE")
    l(si, ab)
    ko = w("MapRange", in_1=0.0, in_2=0.7, in_3=0.22, in_4=1.0)
    l(ab, ko)
    ba = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    ba.inputs[0].default_value = 1.0
    ba.inputs[6].default_value = (0.70, 0.020, 0.016, 1)
    l(ko, ba, 0, 7)
    b = w("Bump", in_Strength=0.9, in_Distance=0.02)
    l(ab, b, 0, "Height")
    p = w("BsdfPrincipled", in_Roughness=0.85, in_Sheen_Weight=0.6)
    p.inputs["Sheen Roughness"].default_value = 0.35
    l(ba, p, 2, "Base Color")
    l(b, p, 0, "Normal")
    l(p, out)
    F._mat[n] = m
    return m


def wloczka(n=40, r=0.030, skret=60, nazwa="wloczka"):
    """Pęd włóczki: krzywa o n punktach, ustawiana co klatkę przez wloczka_klatka (punkty w świecie)."""
    c = bpy.data.curves.new(nazwa, "CURVE")
    c.dimensions, c.fill_mode, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", "FULL", r, 3, True
    c.resolution_u = 5
    s = c.splines.new("NURBS")
    s.points.add(n - 1)
    s.order_u, s.use_endpoint_u = 4, True
    c.materials.append(m_wloczka())
    o = bpy.data.objects.new(nazwa, c)
    bpy.context.scene.collection.objects.link(o)
    o["skret"] = float(skret)
    return o


def wloczka_klatka(o, kl, pk, widac=True):
    """pk = lista punktów albo funkcja(u) → punkt; `widac` = czy w tej klatce jest w kadrze."""
    s = o.data.splines[0]
    n = len(s.points)
    if widac:
        for i, q in enumerate(s.points):
            x = pk(i / (n - 1)) if callable(pk) else pk[i]
            q.co = (x[0], x[1], x[2], 1.0)
            q.keyframe_insert("co", frame=kl)
    o.hide_render = not widac
    o.keyframe_insert("hide_render", frame=kl)


def krzywa(pkt, n):
    """n punktów równo rozłożonych na łamanej wygładzonej Catmullem-Romem."""
    p = np.asarray(pkt, float)
    s = np.linspace(0, len(p) - 1, max(80, 12 * len(p)))
    i = np.minimum(s.astype(int), len(p) - 2)
    u = (s - i)[:, None]
    q = np.concatenate([p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]])
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    k = 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    dl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, dl[-1], n), dl, k[:, j]) for j in range(3)], 1)


def zwoj(srodek, os_, r, obroty, n=24, faza=0.0, skok=0.0, splaszcz=1.0):
    """Punkty zwoju (pętli) wokół osi `os_`: r = promień albo funkcja(u), skok = przesunięcie wzdłuż osi na cały zwój."""
    k = Vector(os_).normalized()
    a = k.orthogonal().normalized() if abs(k.z) > 0.95 else Vector(Zo).cross(k).normalized()
    b = k.cross(a)
    w = []
    for i in range(n):
        u = i / (n - 1)
        fi, rr = faza + 2 * math.pi * obroty * u, r(u) if callable(r) else r
        w.append(Vector(srodek) + a * (rr * math.cos(fi)) + b * (rr * splaszcz * math.sin(fi)) + k * (skok * (u - 0.5)))
    return w


def petla(rodzic, srodek, rx, rz, dl, zw=3, r=0.05, n=54, skret=70):
    """Gotowa pętla włóczki dookoła osi Y rodzica (jednostki rodzica): na pysk albo na brzuch wilka."""
    o = wloczka(n, r, skret, "petla")
    for i, q in enumerate(o.data.splines[0].points):
        u = i / (n - 1)
        fi = 2 * math.pi * zw * u + 0.8
        q.co = (rx * math.cos(fi), dl * (u - 0.5) + 0.02 * math.sin(fi * 2.0), rz * math.sin(fi), 1.0)
    o.parent, o.location = rodzic, srodek
    return o


def petla_klatka(o, kl, sk=1.0, widac=True):
    o.scale = (sk, 1.0, sk)
    o.keyframe_insert("scale", frame=kl)
    o.hide_render = not widac
    o.keyframe_insert("hide_render", frame=kl)


# ------------------------------------------------------------------ sweter na trzy głowy
ROZSTAW = 0.94                                                                 # odstęp między wilkami w swetrze (study)


def _welna(nazwa="sweter4", sk=1.0, kolor=CZERWIEN):
    return F.m_tekstura(nazwa, "welna", sk, kolor, 3.0, (0.7, 1), 1.0, 0.06, roznica=0.0, nasyc=0.1)


def m_dzianina(nazwa="dzianina", kolor=CZERWIEN, sila=1.0):
    """Oczka dzianiny (rzędy liter V) liczone z UV: jedna jednostka UV = jedno oczko. Rowki ciemniejsze, na wierzchu meszek."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)

    def mat(op, x, y=None, z=None):
        n = w("Math", operation=op)
        for i, q in enumerate((x, y, z)):
            if q is None:
                continue
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            else:
                l(q[0], n, q[1], i)
        return (n, 0)
    s, tc = w("SeparateXYZ"), w("TexCoord")
    l(tc, s, "UV")
    x, y = (s, 0), (s, 1)
    kr = mat("MULTIPLY", mat("ABSOLUTE", mat("SUBTRACT", mat("FRACT", x), 0.5)), 2.0)            # 0 = środek kolumny, 1 = brzeg
    b_ = mat("SUBTRACT", mat("MULTIPLY", kr, 2.0), 1.0)                                            # −1..1 w poprzek ramienia V
    wal = mat("SQRT", mat("MAXIMUM", mat("SUBTRACT", 1.0, mat("MULTIPLY", b_, b_)), 0.0))
    rz = mat("FRACT", mat("SUBTRACT", y, mat("MULTIPLY", kr, 0.85)))
    ocz = mat("POWER", mat("MAXIMUM", mat("SINE", mat("MULTIPLY", rz, math.pi)), 0.0), 0.45)
    h = mat("MULTIPLY", wal, ocz)
    sz = w("TexNoise", in_Scale=2.2, in_Detail=4.0)
    l(tc, sz, "UV")
    h2 = mat("ADD", h, mat("MULTIPLY", (sz, 0), 0.22))
    mx = w("Mix", data_type="RGBA")
    c = kolor
    mx.inputs[6].default_value = (c[0] * 0.22, c[1] * 0.16, c[2] * 0.16, 1)
    mx.inputs[7].default_value = (*c, 1)
    pw = mat("POWER", h, 0.7)
    l(pw[0], mx, pw[1], 0)
    bu = w("Bump", in_Strength=1.0 * sila, in_Distance=0.035)
    l(h2[0], bu, h2[1], "Height")
    p = w("BsdfPrincipled", in_Roughness=0.85, in_Sheen_Weight=0.55)
    p.inputs["Sheen Roughness"].default_value = 0.4
    l(mx, p, 2, "Base Color"), l(bu, p, 0, "Normal"), l(p, out)
    F._mat[nazwa] = m
    return m


def _uv(me, fn):
    """fn(środek ściany, normalna, punkt) → (u, v)."""
    lay = me.uv_layers.new(name="uv")
    for f in me.polygons:
        for li in f.loop_indices:
            lay.data[li].uv = fn(f.center, f.normal, me.vertices[me.loops[li].vertex_index].co)
    return me


OCZKO = (0.105, 0.072)                                                         # szerokość i wysokość oczka (study): grube, czytelne na telefonie


def _zebra(krzywa2, prof, ile, mat, rodzic, gleb=0.030, nazwa="sciagacz", poz=(0, 0, 0), rot=None):
    """Ściągacz: zamknięta krzywa (x, y) obciągnięta profilem [(odsunięcie na zewnątrz, z)…], z prążkami w pionie. `ile` = liczba prążków."""
    q = np.asarray(krzywa2, float)
    n = len(q)
    st = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    nr = np.stack([st[:, 1], -st[:, 0]], 1) / np.linalg.norm(st, axis=1)[:, None]
    dl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    cal = dl[-1] + np.linalg.norm(q[0] - q[-1])
    pr = np.abs(np.cos(math.pi * ile * dl / cal)) ** 0.55                       # wypukły prążek, wąski rowek
    v = []
    for d, z in prof:
        oo = d + gleb * (pr - 1)
        v.append(np.stack([q[:, 0] + nr[:, 0] * oo, q[:, 1] + nr[:, 1] * oo, np.full(n, z)], 1))
    v = np.concatenate(v)
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    me = siatka(nazwa, v, f, mat)
    lay = me.uv_layers.new(name="uv")
    dp = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])])
    for k, (fa, po) in enumerate(zip(f, me.polygons)):
        j, i = divmod(k, n)
        for li, (jj, ii) in zip(po.loop_indices, ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))):
            lay.data[li].uv = (ii / n * ile, dp[jj] / OCZKO[1])
    return obiekt(nazwa, me, rodzic, poz, rot)


def _elipsa(a, b, n=360, p=2.0):
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = np.cos(fi), np.sin(fi)
    w = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p)
    return np.stack([a * c * w, b * s * w], 1)


WALEK = [(-0.05, 0.00), (0.02, -0.02), (0.065, 0.02), (0.085, 0.07), (0.085, 0.14), (0.065, 0.19), (0.02, 0.215), (-0.03, 0.20), (-0.06, 0.15)]   # wywinięty brzeg


def _rekaw4(gor, l1, przod):
    """Rękaw swetra na górnej kości nogi wilka (jednostki gry)."""
    m = m_dzianina()
    a, b = (0.36, 0.40) if przod else (0.40, 0.48)
    v, f = superel((a, b, l1 / 2 + 0.10), 3.0, 18)
    ow = [OCZKO[0] / WSK, OCZKO[1] / WSK]
    me = _uv(siatka("rekaw4", v, f, m), lambda c, n, p: ((p.x if abs(n.y) > abs(n.x) else p.y) / ow[0], p.z / ow[1]))
    obiekt("rekaw4", me, gor, (0, 0, -l1 / 2 + 0.05))
    _zebra(_elipsa(a * 0.93, b * 0.93, 200, 2.6), [(d * 1.5, z * 1.7) for d, z in WALEK], 17, m, gor, 0.045, "mankiet4", (0, 0, -l1 - 0.14))


def _serce(sz=0.34, gr=0.075, n=64, warstw=9):
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = 16 * np.sin(fi) ** 3
    z = 13 * np.cos(fi) - 5 * np.cos(2 * fi) - 2 * np.cos(3 * fi) - np.cos(4 * fi)
    x, z = x / 17 * sz, (z + 2.5) / 17 * sz
    v, f = [], []
    for j in range(warstw):
        u = j / (warstw - 1)
        s = math.cos(u * math.pi / 2) ** 0.55 if j < warstw - 1 else 0.02
        for a, b in zip(x, z):
            v.append((a * s, -gr * math.sin(u * math.pi / 2), b * s))
    for j in range(warstw - 1):
        for i in range(n):
            k = (i + 1) % n
            f.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    f.append(tuple(range((warstw - 1) * n, warstw * n)))
    return np.array(v), f


GOLF = (0.0, -0.66, 0.24)                                                      # golf: skąd wyrasta szyja (względem środka tułowia) i o ile jest pochylony
GOLF_ST = 42


def sweter():
    """Jeden ogromny sweter na trzy wilki stojące obok siebie. Zero = środek tułowia środkowego wilka, przód w −Y, study."""
    r = pusty("sweter")
    m = m_dzianina()
    A, B_, H, P_ = ROZSTAW + 0.44, 0.93, 0.49, 3.6
    fi = np.linspace(0, 2 * math.pi, 721)
    ob = np.array([(B_ * c * (abs(c) ** P_ + abs(s) ** P_) ** (-1 / P_), H * s * (abs(c) ** P_ + abs(s) ** P_) ** (-1 / P_)) for c, s in zip(np.cos(fi), np.sin(fi))])
    lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ob, axis=0), axis=1))])
    kat = np.unwrap(np.arctan2(ob[:, 1], ob[:, 0]))
    luk = lambda y, z: float(np.interp(math.atan2(z, y) % (2 * math.pi), kat, lu))
    v, f = superel((A, B_, H), P_, 60, lambda q: np.stack([
        q[:, 0] * (1 + 0.020 * np.sin(q[:, 2] * 11 + q[:, 1] * 3)),
        q[:, 1] + 0.022 * np.sin(q[:, 0] * 9.0 + q[:, 2] * 5) * (np.abs(q[:, 1]) > 0.5),
        q[:, 2] + 0.05 * np.cos(q[:, 0] / ROZSTAW * 2 * math.pi) * (q[:, 2] > 0) + 0.014 * np.sin(q[:, 0] * 12 + q[:, 1] * 7)], 1))

    def uv(c, n, p):                                                           # kolumny oczek od dołu do karku; boki osobno, jak zszyte
        if abs(n.x) > 0.75:
            return (p.y / OCZKO[0], p.z / OCZKO[1])
        g = luk(p.y, p.z)
        if c.y > 0 and abs(luk(c.y, c.z) - g) > 1.5:                            # szew obwodu z tyłu
            g = g - lu[-1] if g > 1.5 else g + lu[-1]
        return (p.x / OCZKO[0], g / OCZKO[1])
    obiekt("sweter_t", _uv(siatka("sweter_t", v, f, m), uv), r)
    dol = [(d * 1.15, z * 1.15) for d, z in WALEK]
    _zebra(_elipsa(A * 0.965, B_ * 0.95, 900, P_), dol, 76, m, r, 0.028, "sciagacz", (0, 0, -H - 0.05))
    for x in (-ROZSTAW, 0, ROZSTAW):                                           # trzy golfy, każdy wywinięty na dwa razy
        k = pusty("golf", r, (x + GOLF[0], GOLF[1], GOLF[2]))
        k.rotation_quaternion = Q(X, GOLF_ST)
        _zebra(_elipsa(0.375, 0.375), [(d * 1.25, z * 1.5) for d, z in WALEK], 26, m, k, 0.034, "golf", (0, 0, -0.06))
        _zebra(_elipsa(0.335, 0.335), [(d * 1.15, z * 1.2) for d, z in WALEK], 26, m, k, 0.030, "golf", (0, 0, 0.17))
        k = pusty("dziura_na_ogon", r, (x, B_ * 0.985, 0.15))                  # otwór na ogon
        k.rotation_quaternion = Q(X, 90)
        _zebra(_elipsa(0.17, 0.17, 160), [(d * 0.8, z * 0.6 - 0.06) for d, z in WALEK], 13, m, k, 0.022, "golf")
    v, f = _serce(0.47, 0.095)
    me = _uv(siatka("serce", v, f, m_dzianina("dzianina_serce", (1.0, 0.80, 0.80))), lambda c, n, p: (p.x / OCZKO[0], p.z / OCZKO[1]))
    obiekt("serce", me, r, (0, -B_ - 0.005, -0.12), (-4, 0, 0))
    return r


def sweter_poza(S, kl, poz=(0, 0, 0), kier=0.0, kor=(0, 0, 0), kor_rot=(0, 0, 0), puls=(1, 1, 1)):
    """Te same `kor` i `kor_rot` co u wilków (jednostki gry)."""
    q = Q(Zo, kier)
    S.location = Vector(poz) + q @ (Vector((kor[0], kor[1], 2.45 + kor[2])) * WSK)
    S.rotation_quaternion = q @ _qk(kor_rot)
    S.scale = puls
    F.nagraj(S, kl, sk=True)


def miejsce(poz, kier, i):
    """Położenie i-tego wilka w swetrze (−1, 0, 1); 1 = po swojej lewej."""
    return tuple(Vector(poz) + Q(Zo, kier) @ Vector((i * ROZSTAW, 0, 0)))


# ------------------------------------------------------------------ okulary babci jako osobny rekwizyt
def okulary():
    """Te same okulary, które babcia nosi w odcinkach 1–3; zero = zero jej głowy, skala jak u babci."""
    r, zaw = pusty("okulary4"), {}
    r.scale = (0.95,) * 3
    zl = F.m_gladki("zloto", "D9A441", 0.25, 1.0)
    for zn in (1, -1):
        v, f = F.torus(0.265, 0.022, 40, 8, (1.0, 0.92))
        obiekt("okular_o", siatka("oprawka4", v, f, zl), r, (zn * 0.385, -0.98, 0.715), (6, 0, 0))
        za = zaw[zn] = pusty("zawias4", r, (zn * 0.645, -0.965, 0.74))
        vv, ff = F.rura(krzywa([(0, 0, 0), (zn * 0.075, 0.03, 0.005), (zn * 0.11, 0.14, 0.02), (zn * 0.145, 0.55, 0.07), (zn * 0.16, 0.92, 0.11), (zn * 0.15, 1.08, 0.04)], 40), 0.015, 8)
        obiekt("okular_z", siatka("zausznik4", vv, ff, zl), za)
        v, f = superel((0.255, 0.010, 0.235), 2.0, 14)
        obiekt("okular_s", siatka("szklo4", v, f, _szklo()), r, (zn * 0.385, -0.985, 0.715), (6, 0, 0))
    vv, ff = F.rura([(-0.12, -0.99, 0.75), (0, -1.02, 0.79), (0.12, -0.99, 0.75)], 0.018, 6)
    obiekt("okular_m", siatka("mostek4", vv, ff, zl), r)
    return dict(root=r, zaw=zaw)


def _szklo():
    """Szkło bez załamania: przezroczyste, z odbiciem na brzegach."""
    n = "szklo4"
    if n in F._mat:
        return F._mat[n]
    m, w, l, out = F._wezly(n)
    fr = w("Fresnel", in_IOR=1.35)
    tr = w("BsdfTransparent", in_Color=(0.93, 0.97, 1.0, 1))
    gl_ = w("BsdfGlossy", in_Roughness=0.02)
    mx = w("MixShader")
    l(fr, mx, 0, 0), l(tr, mx, 0, 1), l(gl_, mx, 0, 2), l(mx, out)
    F._mat[n] = m
    return m


def okulary_babci_schowaj(K, kl0=None):
    for o in K["B"]["glowa"].children_recursive:
        if any(q in o.name for q in ("_oprawka", "_zausznik", "_mostek")):
            o.hide_render = True


def na_nosie(K, dy=0.0, dz=0.0, pochyl=0.0):
    """Macierz okularów na głowie postaci K (po zapisaniu pozy i odświeżeniu sceny)."""
    M = K["B"]["glowa"].matrix_world
    q = M.to_quaternion()
    return M @ Vector((0, dy, dz)), q @ Q(X, pochyl)


def okulary_klatka(O, kl, poz, obr, rozchyl=5.0, dl=1.0):
    """rozchyl: kąt zauszników na zewnątrz (babcia 5, Crycket −7: ma węższą głowę); dl < 1 skraca zauszniki w locie (z przodu tego nie widać, a nie tną policzka)."""
    O["root"].location, O["root"].rotation_quaternion = poz, obr
    F.nagraj(O["root"], kl)
    for zn, z in O["zaw"].items():
        z.rotation_quaternion, z.scale = Q(Zo, -zn * rozchyl), (1, dl, 1)
        F.nagraj(z, kl, loc=False, sk=True)


# ------------------------------------------------------------------ skrzynia spod łóżka
def _napis(tekst, sk, gr, mat, rodzic, poz, rot=None, plik="C:/Windows/Fonts/ariblk.ttf"):
    c = bpy.data.curves.new("napis", "FONT")
    c.body, c.size, c.extrude, c.bevel_depth, c.align_x, c.align_y = tekst, sk, gr, gr * 0.35, "CENTER", "CENTER"
    try:
        c.font = bpy.data.fonts.load(plik, check_existing=True)
    except RuntimeError:
        pass
    c.materials.append(mat)
    o = bpy.data.objects.new("napis", c)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.rotation_mode = rodzic, poz, "QUATERNION"
    if rot is not None:
        o.rotation_quaternion = rot
    return o


def skrzynia4(M, W=1.9, D=1.05, H=0.52, zawartosc=True):
    """Stara skrzynia: zero = środek dna na podłodze, przód w −Y. Wieko podszyte tą samą tkaniną co kołdra Crycketa."""
    k = pusty("skrzynia4")
    zel = F.m_gladki("zel4", "4A4650", 0.42, 0.85, szum_sk=10)
    mos = F.m_gladki("mosiadz4", "C08A3A", 0.30, 1.0, szum_sk=14)
    dr = M["mebel"]
    for y, zn in ((-D / 2, -1), (D / 2, 1)):
        for j in range(2):
            obiekt("sk4", siatka("sk4", *F.klocek(W, 0.07, H / 2 - 0.012, 0.02, 3), dr), k, (0, y - zn * 0.035, H / 4 + j * H / 2 + 0.01))
    for x, zn in ((-W / 2, -1), (W / 2, 1)):
        for j in range(2):
            obiekt("sk4", siatka("sk4b", *F.klocek(0.07, D - 0.10, H / 2 - 0.012, 0.02, 3), dr), k, (x - zn * 0.035, 0, H / 4 + j * H / 2 + 0.01))
    obiekt("sk4", siatka("sk4d", *F.klocek(W - 0.06, D - 0.06, 0.05, 0.01, 2), dr), k, (0, 0, 0.035))
    for x in (-W / 2 + 0.24, W / 2 - 0.24):                                     # okucia na przodzie i po bokach
        obiekt("ok4", siatka("ok4", *F.klocek(0.13, 0.03, H + 0.01, 0.010, 2), zel), k, (x, -D / 2 - 0.008, H / 2 + 0.005))
        for z in (0.09, H - 0.09):
            obiekt("nit4", siatka("nit4", *superel((0.028, 0.02, 0.028), 2, 8), mos), k, (x, -D / 2 - 0.028, z))
    for x, zn in ((-W / 2, -1), (W / 2, 1)):
        v, f = F.rura(krzywa([(0, -0.16, 0.0), (zn * 0.06, -0.15, -0.05), (zn * 0.075, 0, -0.075), (zn * 0.06, 0.15, -0.05), (0, 0.16, 0.0)], 30), 0.022, 10)
        obiekt("uch4", siatka("uch4", v, f, mos), k, (x + zn * 0.012, 0, H * 0.62))
    zamek = obiekt("zam4", siatka("zam4", *F.klocek(0.24, 0.05, 0.22, 0.018, 3), mos), k, (0, -D / 2 - 0.02, H - 0.15))
    obiekt("dz4", siatka("dz4", *superel((0.022, 0.02, 0.022), 2, 8), F.m_gladki("czern4", "050406", 0.9)), k, (0, -D / 2 - 0.047, H - 0.13))
    obiekt("dz4", siatka("dz4b", *F.klocek(0.018, 0.02, 0.06, 0.004, 2), F.m_gladki("czern4", "050406", 0.9)), k, (0, -D / 2 - 0.044, H - 0.165))
    # wieko: deska z lekkim łukiem, zawias z tyłu; w środku łatki
    wi = pusty("wieko4", k, (0, D / 2, H + 0.01))
    luk = lambda q: np.stack([q[:, 0], q[:, 1], q[:, 2] + 0.10 * (1 - (q[:, 1] / (D / 2)) ** 2)], 1)
    v, f = superel((W / 2 + 0.03, D / 2 + 0.03, 0.055), 8, 30, luk)
    obiekt("wi4", siatka("wi4", v, f, dr), wi, (0, -D / 2, 0.05))
    v, f = superel((W / 2 - 0.09, D / 2 - 0.09, 0.022), 7, 30, lambda q: np.stack([q[:, 0], q[:, 1], q[:, 2] + 0.085 * (1 - (q[:, 1] / (D / 2)) ** 2)], 1))
    obiekt("podszewka4", siatka("podszewka4", v, f, F.m_latki("latki_koldra", 0.46, moc=0.8)), wi, (0, -D / 2, -0.022))
    for x in (-W / 2 + 0.24, W / 2 - 0.24):
        p = [(x, -D / 2 + (D / 2 + 0.035) * math.sin(a), 0.112 + 0.10 * (1 - math.sin(a) ** 2)) for a in np.linspace(-1.5, 1.5, 15)]
        for a, b in zip(p, p[1:]):
            d = Vector(b) - Vector(a)
            obiekt("ok4w", siatka("ok4w", *F.klocek(0.13, d.length + 0.012, 0.022, 0.004, 1), zel), wi, tuple((Vector(a) + Vector(b)) / 2), (math.degrees(math.atan2(d.z, d.y)), 0, 0))
    skob = obiekt("skob4", siatka("skob4", *F.klocek(0.15, 0.035, 0.20, 0.012, 2), mos), wi, (0, -D - 0.045, -0.03))
    wy = dict(root=k, wieko=wi, zamek=zamek, skobel=skob, W=W, D=D, H=H)
    if zawartosc:
        akz = F.m_gladki("aksamit4", "3A0E3E", 0.85, puch=1.0)
        aks = F.m_gladki("aksamit4b", "1A051E", 0.95, puch=0.5)
        z0 = H - 0.17
        # kaseta: poduszka z dwoma wgłębieniami po drutach i gniazdem na medal
        ka = wy["kaseta"] = pusty("kaseta4", k, (-0.22, -0.02, z0))
        obiekt("kas", siatka("kas", *superel((0.62, 0.40, 0.075), 5, 26, lambda q: np.stack([q[:, 0], q[:, 1], q[:, 2] + 0.006 * np.sin(q[:, 0] * 14) * np.sin(q[:, 1] * 12)], 1)), akz), ka)
        ram = [(0.63 * math.cos(a) * (abs(math.cos(a)) ** 6 + abs(math.sin(a)) ** 6) ** (-1 / 6), 0.41 * math.sin(a) * (abs(math.cos(a)) ** 6 + abs(math.sin(a)) ** 6) ** (-1 / 6), 0.055) for a in np.linspace(0, 2 * math.pi, 120)]
        obiekt("kas_r", siatka("kas_r", *F.rura(ram, 0.026, 8), mos), ka)
        for zn in (1, -1):                                                      # dwa puste miejsca po drutach
            g = pusty("wgl", ka, (0.0, zn * 0.255, 0.078))
            g.rotation_quaternion = Q(Zo, zn * 3)
            obiekt("wgl", siatka("wgl", *superel((0.50, 0.034, 0.010), 2.4, 16), aks), g)
            obiekt("wgl_r", siatka("wgl_r", *F.rura([(0.515 * math.cos(a) * (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** (-1 / 5), 0.050 * math.sin(a) * (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** (-1 / 5), 0.003) for a in np.linspace(0, 2 * math.pi, 60)], 0.010, 6), akz), g)
        # medal ze wstążką
        me = wy["medal"] = pusty("medal4", ka, (0.0, 0.0, 0.10))
        zl = F.m_gladki("zloto4", "F2B632", 0.16, 1.0)
        v, f = F.obrotowa([(0.0, 0.0), (0.145, 0.0), (0.165, 0.012), (0.165, 0.032), (0.150, 0.044), (0.138, 0.034), (0.0, 0.034)], 48, lambda fi, r, z: 1 + (0.028 * math.cos(16 * fi) if r > 0.14 else 0))
        obiekt("med", siatka("med", v, f, zl), me)
        em = F.m_gladki("emalia4", "2A0410", 0.55)
        _napis("LV.", 0.084, 0.006, em, me, (0, 0.072, 0.037))
        _napis("99", 0.168, 0.006, em, me, (0, -0.034, 0.037))
        me.scale = (1.45,) * 3
        obiekt("med_p", siatka("med_p", *superel((0.105, 0.075, 0.075), 3, 16), akz), me, (0, 0.045, -0.080))    # poduszeczka: medal stoi pochylony ku patrzącemu
        wst = F.m_gladki("wstega4", "2E63C8", 0.5, puch=0.6)
        for zn in (1, -1):                                                      # wstążka opada za medal
            v, f = F.klocek(0.085, 0.19, 0.012, 0.004, 2)
            obiekt("wst4", siatka("wst4", v, f, wst), me, (zn * 0.042, 0.205, -0.030 + 0.004 * zn), (-40, 0, -zn * 17))
        # pudełko na dwa maleńkie szaliki: jest tylko jeden
        pu = wy["pudelko"] = pusty("pudelko4", k, (0.66, -0.06, z0 - 0.02))
        obiekt("pud", siatka("pud", *F.klocek(0.40, 0.62, 0.03, 0.01, 2), dr), pu, (0, 0, -0.05))
        for x, y, a, b in ((-0.195, 0, 0.025, 0.62), (0.195, 0, 0.025, 0.62), (0, -0.30, 0.40, 0.025), (0, 0.30, 0.40, 0.025), (0, 0, 0.40, 0.025)):
            obiekt("pud", siatka("pudb", *F.klocek(a, b, 0.16, 0.006, 2), dr), pu, (x, y, 0.02))
        cz = _welna("szalik_m4", 3.0)
        s = np.linspace(0, 1, 70)
        for j in range(2):                                                      # zwinięty szalik wielkości łapki
            v, f = F.rura(np.stack([(0.028 + 0.085 * s) * np.cos(s * 15), -0.145 + (0.028 + 0.075 * s) * np.sin(s * 15), 0.0 * s + 0.005 + 0.045 * j], 1), 0.026, 8)
            obiekt("szalm", siatka("szalm", v, f, cz), pu)
        obiekt("papier4", siatka("papier4", *F.klocek(0.33, 0.25, 0.012, 0.004, 2), F.m_gladki("bibula4", "D9CDB2", 0.9)), pu, (0, 0.145, -0.028), (0, 0, 4))
        # pod kasetą: ciemne sukno, żeby nie było widać dna
        obiekt("sukno4", siatka("sukno4", *superel((W / 2 - 0.09, D / 2 - 0.08, 0.10), 6, 20), F.m_gladki("sukno4", "20131F", 0.95, puch=0.4)), k, (0, 0, z0 - 0.14))
    return wy


def wieko_klatka(S, kl, kat):
    """kat = otwarcie wieka w stopniach (0 = zamknięte, 105 = oparte)."""
    S["wieko"].rotation_quaternion = Q(X, -kat)
    F.nagraj(S["wieko"], kl, loc=False)
    if S.get("medal"):                                                          # leży płasko pod wiekiem; wstaje, zanim ktokolwiek go zobaczy
        g = F.gl(kat, 5, 23)
        S["medal"].location = (0, 0, 0.10 + 0.085 * g)
        S["medal"].rotation_quaternion = Q(X, 24 * g)
        F.nagraj(S["medal"], kl)


# ------------------------------------------------------------------ zdjęcie taty i mamy
def zdjecie(plik, sk=1.0):
    """Stara fotografia: zero = środek, obraz patrzy w −Y; prawy brzeg oderwany. Wymiary 0,80 × 1,00 (razy sk)."""
    k = pusty("zdjecie4")
    k.scale = (sk,) * 3
    rng = np.random.default_rng(8)
    nx, nz = 30, 60
    dar = np.cumsum(rng.normal(0, 0.011, nz + 1))
    dar = dar - np.linspace(dar[0], dar[-1], nz + 1) + 0.012 * np.sin(np.linspace(0, 19, nz + 1)) + rng.normal(0, 0.004, nz + 1)
    wyg = lambda x, z: 0.030 * (x / 0.4) ** 2 + 0.012 * math.sin(z * 4 + x * 2)

    def plat(x0, x1f, z0, z1, y, mat, nazwa, uv=True):
        v, f, u = [], [], []
        for j in range(nz + 1):
            z = z0 + (z1 - z0) * j / nz
            xx = x1f(j)
            for i in range(nx + 1):
                x = x0 + (xx - x0) * i / nx
                v.append((x, y - wyg(x, z), z))
                u.append((x, z))
        for j in range(nz):
            for i in range(nx):
                a = j * (nx + 1) + i
                f.append((a, a + 1, a + nx + 2, a + nx + 1))
        me = siatka(nazwa, v, f, mat)
        if uv:
            lay = me.uv_layers.new(name="uv")
            for lp in me.loops:
                x, z = u[lp.vertex_index]
                lay.data[lp.index].uv = ((x + 0.36) / 0.76, (z + 0.46) / 0.92)
        return obiekt(nazwa, me, k)
    pap = F.m_gladki("papier_z4", "E9DEC6", 0.75, szum_sk=30)
    wl = F.m_gladki("wlokno_z4", "FBF6EA", 0.95, szum_sk=60)
    m, w, l, out = F._wezly("obraz_z4")
    t = w("TexImage")
    t.image = bpy.data.images.load(plik, check_existing=True)
    t.extension = "EXTEND"
    p = w("BsdfPrincipled", in_Roughness=0.42)
    p.inputs["Coat Weight"].default_value = 0.25
    p.inputs["Coat Roughness"].default_value = 0.25
    l(t, p, 0, "Base Color"), l(p, out)
    plat(-0.40, lambda j: 0.385 + dar[j] * 0.8, -0.50, 0.50, 0.0, pap, "zdj_papier", False)
    plat(-0.385, lambda j: 0.408 + dar[j], -0.49, 0.49, -0.0025, wl, "zdj_wlokno", False)
    plat(-0.36, lambda j: 0.392 + dar[j] * 0.9, -0.46, 0.46, -0.005, m, "zdj_obraz")
    return k


C.PALETY.setdefault("mama", dict(futro="FFFDFA", ciemny="F1EAEC", jasny="FFFFFF", brzuch="FFFDFB", ucho="F2AFB6", nos="EE8F9E", oko="63C7EA", oko2="1D5F92"))
C.PALETY.setdefault("czarny", dict(futro="17141C", ciemny="08070B", jasny="2B2733", brzuch="201C26", ucho="4A3440", nos="2A2026", oko="E0B030", oko2="5A3A08"))


def _stroj_mama(K, G):
    """Prosta suknia w kolorze mleka z niebieską szarfą, korona i obroża z dzwoneczkiem."""
    B, im = K["B"], K["imie"]
    (vt, ft), _ = K["tulow_siatki"]
    suk = F.m_gladki("suknia_m", "F3D3DC", 0.55, polysk=0.12, puch=0.6, szum_sk=26)
    nie = F.m_gladki("szarfa_m", "5B8FD8", 0.55, puch=0.5)
    obiekt(im + "_gora", siatka("suknia_mg", C._powieksz(vt, 0.04), ft, suk), B["tulow"], (0, 0, 0.44))
    prof = [(0.46, 0.34), (0.60, 0.22), (0.66, 0.05), (0.74, -0.22), (0.83, -0.52), (0.90, -0.80), (0.88, -0.82), (0.7, -0.78)]
    v, f = F.obrotowa(prof, 72, lambda fi, r, z: 1 + 0.055 * max(0, 0.3 - z) * math.sin(fi * 11))
    v[:, 1] *= 0.86
    B["spodnica"] = pusty(im + "_spodnica", B["biodra"])
    obiekt(im + "_spod", siatka("suknia_ms", v, f, suk), B["spodnica"])
    for s in "LP":
        for o in B["udo" + s].children_recursive:
            o.hide_render = True
        for o in B["ramie" + s].children_recursive:
            if o.name.startswith(im + "_ram_f"):
                o.hide_render = True
        v, f = superel((0.26, 0.26, 0.26), 2.6, 14)
        obiekt(im + "_rekaw", siatka("rekaw_m", v, f, suk), B["ramie" + s], (0, 0, -0.13))
    H = B["glowa"]
    v, f = F.torus(0.52, 0.055, 48, 10, (1.0, 0.82))
    ob = obiekt(im + "_obroza", siatka("obroza", v, f, nie), B["tulow"], (0, -0.02, 0.97), (90, 0, 0))
    zl = F.m_gladki("zloto", "D9A441", 0.25, 1.0)
    obiekt(im + "_dzwonek", siatka("dzwonek", *superel((0.085, 0.085, 0.085), 2, 14), zl), B["tulow"], (0, -0.50, 0.89))
    rz = F.m_gladki("rzesy_m", "1C1420", 0.5)
    for zn in (1, -1):                                                          # rzęsy przy zewnętrznych kącikach
        for j, (a, dl) in enumerate(((38, 0.17), (58, 0.18), (78, 0.15))):
            ca, sa = math.cos(rad(a)), math.sin(rad(a))
            x0, z0 = 0.40 + 0.245 * ca, 0.82 + 0.275 * sa
            v, f = F.rura(krzywa([(zn * x0, -0.80, z0), (zn * (x0 + dl * 0.55 * ca), -0.86, z0 + dl * 0.45 * sa), (zn * (x0 + dl * ca), -0.87, z0 + dl * (sa + 0.35))], 14), np.linspace(0.026, 0.005, 14), 7)
            obiekt(im + "_rzesa", siatka("rzesa_m", v, f, rz), H)
    # mała korona między uszami
    n = 90
    fi = np.linspace(0, 2 * math.pi, n + 1)
    v = []
    for r_, dol in ((0.30, True), (0.335, False), (0.305, False), (0.27, True)):
        for a in fi[:-1]:
            zab = 0.17 * abs(math.cos(a * 2.5)) ** 0.8
            v.append((r_ * math.cos(a), r_ * math.sin(a) * 0.92, 0.0 if dol else 0.13 + zab))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) % 4 * n + (i + 1) % n, (j + 1) % 4 * n + i) for j in range(4) for i in range(n)]
    ko = pusty(im + "_korona", H, (0.05, -0.08, 0.72 + C.GH - 0.02))
    ko.rotation_quaternion = Q(Y, 8) @ Q(X, 6)
    obiekt(im + "_kor", siatka("korona", v, f, F.m_gladki("zloto4", "F2B632", 0.16, 1.0)), ko)
    for j in range(5):
        a = 2 * math.pi * j / 5 - math.pi / 2
        obiekt(im + "_kam", siatka("kamyk", *superel((0.04, 0.04, 0.05), 2, 10), F.m_gladki("rubin", "D01840", 0.08, polysk=1.0, przezr=0.3)), ko, (0.322 * math.cos(a), 0.322 * math.sin(a) * 0.92, 0.075))


def kot_ze_strojem(imie, paleta, skala, stroj, gest=1.2):
    """kot.zbuduj z innym strojem niż trzy znane (funkcja stroju jak w kot.py)."""
    st = C._stroj_babcia
    try:
        C._stroj_babcia = stroj
        return C.zbuduj(imie, paleta, skala, "babcia", gest)
    finally:
        C._stroj_babcia = st


def mama(gest=1.2, sk=0.92):
    return kot_ze_strojem("mama", "mama", sk, _stroj_mama, gest)
