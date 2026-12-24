# -*- coding: utf-8 -*-
"""Gra aktorska i zjawiska: aktor z bezwładnością szalika, ogona i uszu; kamera z ręki; pył, dym, łapa zza bramy."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

import film as F
import kot as C
import rezyser as R
from film import gl, imp, odc, pusty, rad, siatka, superel, szum

KL = R.KL
RNG = np.random.default_rng(11)


# ------------------------------------------------------------------ układy współrzędnych
def tulow_swiat(p, sk):
    """Macierz tułowia w świecie dla pozy p (do celowania dłońmi w punkty świata)."""
    b, rb, tu = p.get("biodra", (0, 0, 0)), p.get("biodra_rot", (0, 0, 0)), p.get("tulow", (0, 0, 0))
    m = Matrix.Translation(p.get("poz", (0, 0, 0))) @ Quaternion((0, 0, 1), rad(p.get("kier", 0))).to_matrix().to_4x4()
    if "lezy" in p:
        m = m @ Quaternion((1, 0, 0), rad(p["lezy"])).to_matrix().to_4x4()
    m = m @ Matrix.Diagonal((sk, sk, sk, 1)) @ Matrix.Translation((b[0], b[1], 0.86 + b[2])) @ C._q(*rb).to_matrix().to_4x4()
    return m @ Matrix.Translation((0, 0, 0.12)) @ C._q(*tu).to_matrix().to_4x4()


def dlon_do(p, sk, strona, xyz, ile=1.0, z=None):
    """Dłoń do punktu świata; `ile` < 1 miesza z pozycją spoczynkową `z` (układ tułowia)."""
    c = tulow_swiat(p, sk).inverted() @ Vector(xyz)
    if ile < 1:
        zn = 1 if strona == "L" else -1
        c = Vector(z or (zn * 0.72, -0.12, -0.18)).lerp(c, ile)
    p["sieg" + strona] = tuple(c)
    return p


# ------------------------------------------------------------------ aktor
def graj(K, fn, N, zycie=1.0, ziarno=0, wiatr=0.0, mrug=(), po=None, rozbieg=16):
    """fn(t) -> poza. Szalik, ogon i uszy dogania ciało na sprężynach; `mrug` = chwile mrugnięć; po(kl, t, K) po zapisie klatki."""
    sz, szv = np.zeros((6, 2)), np.zeros((6, 2))
    og, ogv = np.zeros(5), np.zeros(5)
    uc, ucv = 0.0, 0.0
    pop = None
    dt = 1.0 / KL
    for kl in range(1 - rozbieg, N + 3):
        t = (kl - 1) / KL
        p = fn(t)
        w = C.zycie(t, zycie, ziarno)
        p = C.dodaj(p, w) if "ogon" in p else C.dodaj({**p, "ogon": C.OGON}, w)
        oc = dict(p.get("oczy", {}))
        for m in mrug:
            oc["zamk"] = max(oc.get("zamk", 0.0), imp(t, m, 0.20))
        oc["x"] = oc.get("x", 0) + 0.004 * szum(t, 71 + ziarno, 2.6)              # drobne ruchy gałek
        p["oczy"] = oc
        poz, kier = np.array(p.get("poz", (0, 0, 0)), float), p.get("kier", 0.0)
        tu, br, g = p.get("tulow", (0, 0, 0)), p.get("biodra_rot", (0, 0, 0)), p.get("glowa", (0, 0, 0))
        if pop is None:
            pop = dict(poz=poz, v=np.zeros(3), kier=kier, g=g)
        v = (poz - pop["poz"]) / dt
        a = np.clip((v - pop["v"]) / dt, -30, 30)
        obr = (kier + tu[1] + br[1] - pop["kier"]) / dt
        c, s = math.cos(rad(-kier)), math.sin(rad(-kier))
        a_przod, a_bok = -(s * a[0] + c * a[1]), c * a[0] - s * a[1]
        pochyl = tu[0] + br[0]
        wi = wiatr(t) if callable(wiatr) else wiatr                                # stały wiatr albo podmuch w czasie
        for _ in range(3):
            h = dt / 3
            for i in range(6):
                ca = (max(0.0, pochyl) * 0.9 + 5 if i == 0 else -0.10 * max(0.0, pochyl)) + wi * (6 if i else 9) * (0.6 + szum(t - 0.08 * i, 50, 1.7))
                cb = (-tu[2] - br[2] if i == 0 else 0) + wi * 7 * szum(t - 0.09 * i, 60, 1.4)
                fa = 90 * (ca - sz[i, 0]) - 9 * szv[i, 0] - a_przod * (22 if i == 0 else 9) - (szv[i - 1, 0] * 3.0 if i else 0)
                fb = 80 * (cb - sz[i, 1]) - 8 * szv[i, 1] - a_bok * (20 if i == 0 else 8) - obr * (1.6 if i == 0 else 0.6) - (szv[i - 1, 1] * 3.0 if i else 0)
                szv[i] += h * np.array([fa, fb])
                sz[i] += h * szv[i]
            suma = 0.0                                                             # koniec szalika nie wchodzi w brzuch
            for i in range(6):
                if suma + sz[i, 0] < 2.0:
                    sz[i, 0] = 2.0 - suma
                    szv[i, 0] = max(0.0, szv[i, 0])
                suma += sz[i, 0]
            for i in range(5):
                fo = 55 * (0 - og[i]) - 7 * ogv[i] - obr * (1.4 + 0.5 * i) - a_bok * 6
                ogv[i] += h * fo
                og[i] += h * ogv[i]
            dg = (g[0] - pop["g"][0]) / dt
            ucv += h * (160 * (0 - uc) - 14 * ucv + 2.2 * dg)
            uc += h * ucv
        p["szalik"] = [tuple(np.clip(q, -45, 70)) for q in sz]
        p["ogon"] = [(x, y + float(np.clip(o, -28, 28))) for (x, y), o in zip(p["ogon"], og)]
        u = float(np.clip(uc, -16, 16))
        p["uchoL"] = (p["uchoL"][0] + u, p["uchoL"][1])
        p["uchoP"] = (p["uchoP"][0] + u, p["uchoP"][1])
        pop = dict(poz=poz, v=v, kier=kier + tu[1] + br[1], g=g)
        C.poza(K, kl, p, t)
        if "pysk" in K:                                                          # nowa buzia: uśmiech i mówienie naraz
            K["pysk"](kl, p.get("usmiech", 0.0))
        if po:
            po(kl, t, K)


def marsz(p0, kier, krok, tempo, sk, t, t0=0.0, t1=99.0, faza=0.0, sila=1.0):
    """Marsz od t0 do t1 z wygaszeniem kroku; zwraca pozę z położeniem w świecie (stopa nie ślizga się)."""
    u = max(0.0, min(t, t1) - t0)
    ruch = gl(t, t0 - 0.12, t0 + 0.12) * (1 - gl(t, t1 - 0.05, t1 + 0.25))
    w = C.chod(min(max(t, t0), t1) - t0, krok, tempo, faza, sila)
    st = dict(stopaL=(0.29, 0, 0), stopaP=(-0.29, 0, 0), palceL=0.0, palceP=0.0, biodra=(0, 0, 0), biodra_rot=(0, 0, 0), tulow=(0, 0, 0), glowa=(0, 0, 0),
              ramieL=(4, 8, 0), ramieP=(4, 8, 0), lokiecL=14, lokiecP=14, ogon=[(0, 0)] * 5)
    q = {}
    for k in st:
        a, b = st[k], w[k]
        if k == "ogon":
            q[k] = [(x1 + (x2 - x1) * ruch, y1 + (y2 - y1) * ruch) for (x1, y1), (x2, y2) in zip(a, b)]
        elif isinstance(a, tuple):
            q[k] = tuple(x + (y - x) * ruch for x, y in zip(a, b))
        else:
            q[k] = a + (b - a) * ruch
    d = 2 * krok * tempo * sk * u
    q["poz"] = (p0[0] + d * math.sin(rad(kier)), p0[1] - d * math.cos(rad(kier)), p0[2] if len(p0) > 2 else 0.0)
    q["kier"] = kier
    return q


# ------------------------------------------------------------------ kamera
def kamera(N, fn, wstrzasy=()):
    """fn(t) -> dict(poz, cel, ogn, przysl, ostrosc, przechyl, reka); wstrzasy = [(chwila, siła, czas gaśnięcia)]."""
    for kl in range(0, N + 2):
        t = (kl - 1) / KL
        k = dict(ogn=45, przysl=1.4, ostrosc=None, przechyl=0.0, reka=0.25)
        k.update(fn(t))
        poz, cel = Vector(k["poz"]), Vector(k["cel"])
        for t0, s, g in wstrzasy:
            if t >= t0:
                e = s * math.exp(-(t - t0) / g)
                cel = cel + Vector((math.sin(t * 71) * e, 0, math.sin(t * 93 + 1) * e))
                poz = poz + Vector((math.sin(t * 83 + 2) * e * 0.4, 0, math.sin(t * 61) * e * 0.5))
        o = k["ostrosc"]
        o = (cel - poz).length if o is None else ((Vector(o) - poz).length if isinstance(o, (tuple, list, Vector)) else o)
        R.kamera_klatka(kl, poz, cel, k["ogn"], k["przysl"], o, k["przechyl"], k["reka"], t)


# ------------------------------------------------------------------ zjawiska
def swiatlo_klatki(sw, N, fn):
    for kl in range(0, N + 2):
        sw.data.energy = fn((kl - 1) / KL)
        sw.data.keyframe_insert("energy", frame=kl)


def pyl(N, chwile, x, y, z, ile=36, r=0.022, kolor="8A7A66", g=9.0, ziemia=0.03):
    """Okruchy i kurz sypiące się z góry po każdym uderzeniu."""
    m = F.m_gladki("pyl" + kolor, kolor, 0.9)
    me = [siatka("pyl", *superel((r * a, r * b, r * c), 2.6, 4), m) for a, b, c in ((1, 0.7, 0.8), (0.6, 0.6, 1.1), (1.5, 0.5, 0.7))]
    for t0 in chwile:
        for i in range(ile):
            o = F.obiekt("pyl", me[i % 3])
            p = np.array([RNG.uniform(*x), RNG.uniform(*y), RNG.uniform(*z)])
            v = np.array([RNG.normal(0, 0.25), RNG.normal(-0.25, 0.25), RNG.uniform(-0.3, 0.2)])
            s0, op, ob = float(RNG.uniform(0.3, 1.5)) * (0.5 if i % 3 else 1), float(RNG.uniform(0, 0.16)), RNG.normal(0, 500, 3)
            for kl in range(0, N + 2):
                t = (kl - 1) / KL - t0 - op
                if t < -1.5 / KL and kl > 1:
                    continue
                tt = max(0.0, t)
                q = p + v * tt * min(1, 1.2 - tt * 0.3) + np.array([0, 0, -0.5 * g * tt * tt])
                leci = q[2] > ziemia
                o.location = (q[0], q[1], max(q[2], ziemia))
                o.scale = (s0,) * 3 if t >= 0 else (0.0,) * 3
                if leci:
                    o.rotation_quaternion = Euler([rad(w * tt) for w in ob]).to_quaternion()
                F.nagraj(o, kl, sk=True)
                if t >= 0 and not leci:
                    break
            F.schodkowo(o, "scale")


def dym(N, poz, t0, ile=30, r=0.018, wys=1.3, moc=0.5, kolor="C9D2E0", koniec=99.0, predk=0.55, rozrzut=0.0):
    """Smużka dymu: obłoczki unoszące się jeden za drugim, rosną i bledną."""
    m, w, l, out = F._wezly("dym" + kolor)
    lw = w("LayerWeight", in_Blend=0.5)
    ko = w("Math", operation="SUBTRACT", in_0=1.0)
    l(lw, ko, "Facing", 1)
    po = w("Math", operation="POWER", in_1=2.2)
    l(ko, po)
    at = w("Attribute", attribute_type="OBJECT", attribute_name="alfa")
    mn = w("Math", operation="MULTIPLY")
    l(po, mn), l(at, mn, "Fac", 1)
    df = w("BsdfDiffuse", in_Color=F.hex_(kolor, 1))
    em = w("Emission", in_Color=F.hex_(kolor, 1), in_Strength=0.12)
    ad = w("AddShader")
    l(df, ad), l(em, ad, 0, 1)
    tr, mx = w("BsdfTransparent"), w("MixShader")
    l(mn, mx, 0, 0), l(tr, mx, 0, 1), l(ad, mx, 0, 2), l(mx, out)
    me = siatka("dym", *superel((1, 1, 1), 2, 8), m)
    for i in range(ile):
        o = F.obiekt("dym", me)
        o.visible_shadow = False
        op = i * 0.035
        roz = RNG.normal(0, 1, 3) * rozrzut
        for kl in range(0, N + 2):
            t = (kl - 1) / KL - t0 - op
            u = max(0.0, t) * predk / wys
            z = u * wys
            f = z * 5 - (kl / KL) * 1.2
            o.location = (poz[0] + 0.10 * z * math.sin(f) + 0.05 * z * math.sin(f * 2.3 + 1) + roz[0] * (0.3 + u), poz[1] + 0.08 * z * math.cos(f * 0.8) + roz[1] * 0.5, poz[2] + z + roz[2] * 0.4)
            o.scale = (r * (0.7 + 3.4 * u),) * 2 + (r * (1.6 + 3.0 * u),)
            o["alfa"] = float(moc * (1 - gl(u, 0.25, 1.0)) * (0 if t < 0 or op > koniec - t0 else 1) * odc(t, 0, 0.1))
            F.nagraj(o, kl, rot=False, sk=True)
            o.keyframe_insert('["alfa"]', frame=kl)


# ------------------------------------------------------------------ łapa zza bramy
def lapa_zza_bramy(gest=1.0, sk=1.22):
    """Przedramię taty wychodzące z ciemności: futro w pręgi, trzy palce z pazurami, mankiet z łatek (te same co na kołdrze)."""
    k = C.PALETY["tata"]
    G = 5200 * gest
    fu, ci = C.lin(k["futro"]), C.lin(k["ciemny"])
    r = pusty("lapa")
    r.scale = (sk,) * 3
    prz = pusty("lapa_prz", r)
    prz.rotation_quaternion = Quaternion((1, 0, 0), rad(-90))                    # palce ku −Y, wierzch dłoni ku górze
    vr, fr = superel((0.19, 0.18, 0.62), 3.0, 18)
    def pregi(p):                                                                # wierzch łapy patrzy w kamerę: pręgi pełne dookoła, bez jaśniejszego spodu
        w = C.pasy(p, 2, 0.25, 0.50, 0.07, 0.03)
        return fu * (1 - w) + ci * 0.30 * w
    F.futro("lapa_f", vr, fr, prz, pregi, 0.085, G, (0, 0.1, -1), None, (0, 0, 0.52))
    d = pusty("lapa_dlon", prz)
    pal = C.lapa("lapa", d, 1, k, G)
    pz = F.m_gladki("pazur", "D8CDB8", 0.25, polysk=0.8)
    for o in pal[:3]:
        v, f = F.rura([(0, -0.045, -0.11), (0, -0.075, -0.165), (0, -0.06, -0.225), (0, -0.015, -0.265)], [0.026, 0.022, 0.014, 0.002], 8)
        F.obiekt("pazur", siatka("pazur", v, f, pz), o)
    v, f = superel((0.245, 0.235, 0.24), 3.4, 16)
    F.obiekt("mankiet", siatka("mankiet", v, f, F.m_latki("latki_tata", 0.34)), prz, (0, 0, 0.86))
    return dict(root=r, prz=prz, dlon=d, palce=pal)


def lapa_klatka(L, kl, poz, kier=0.0, pochyl=0.0, przechyl=0.0, palce=0.0, dlon=0.0, rozstaw=0.0):
    """poz = nadgarstek w świecie; palce 0..1 = zgięcie; dlon = zgięcie nadgarstka (stopnie, + w dół)."""
    L["root"].location = poz
    L["root"].rotation_quaternion = Quaternion((0, 0, 1), rad(kier)) @ Quaternion((1, 0, 0), rad(pochyl)) @ Quaternion((0, 1, 0), rad(przechyl))
    F.nagraj(L["root"], kl)
    L["dlon"].rotation_quaternion = Quaternion((1, 0, 0), rad(dlon))
    F.nagraj(L["dlon"], kl, loc=False)
    for i, o in enumerate(L["palce"]):
        op = palce if not isinstance(palce, (list, tuple)) else palce[i]
        o.rotation_quaternion = Quaternion((0, 1, 0), rad((i - 1) * rozstaw if i < 3 else 0)) @ Quaternion((1, 0, 0), rad(op * (62 if i < 3 else 30)))
        F.nagraj(o, kl, loc=False)


def oczy_w_ciemnosci(poz, sk=1.22, kolor="tata"):
    """Dwoje oczu w czerni: gałki i powieki bez reszty głowy. Zwraca listę (oko, powieka górna, powieka dolna)."""
    k = C.PALETY[kolor]
    r = pusty("oczy_cz", None, poz)
    r.scale = (sk,) * 3
    mat = C._mat_oko("oko_cz_" + kolor, k, 0.55)
    wy = []
    for zn in (1, -1):
        v, f = superel((C.OKO["a"], C.OKO["gl"], C.OKO["b"]), 2.0, 14)
        o = F.obiekt("oko_cz", siatka("oko_cz", v, f, mat), r, (zn * C.OKO["x"], 0, 0))
        o["ox"], o["oz"], o["zrenica"] = 0.0, 0.0, 0.15
        a = C._powieka("powG_cz", r, (zn * C.OKO["x"], 0, 0), "070302")
        b = C._powieka("powD_cz", r, (zn * C.OKO["x"], 0, 0), "070302", True)
        wy.append((o, a, b))
    return r, wy


def oczy_klatka(wy, kl, zamk, x=0.0, z=0.0, zrenica=0.15):
    for o, a, b in wy:
        o["ox"], o["oz"], o["zrenica"] = float(x), float(z), float(zrenica)
        for n in ("ox", "oz", "zrenica"):
            o.keyframe_insert('["%s"]' % n, frame=kl)
        C.ustaw_powieke(a, 0.10 + 0.90 * zamk)
        C.ustaw_powieke(b, 0.10 + 0.40 * zamk)
        for q in (a, b):
            for j in range(1, 5):
                q.data.shape_keys.key_blocks["k%d" % j].keyframe_insert("value", frame=kl)
