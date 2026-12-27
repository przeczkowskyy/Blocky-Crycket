# -*- coding: utf-8 -*-
"""Odcinek 4 „My Grandma Is Level 99”: osiemnaście ujęć pod gotową ścieżkę dźwiękową (czasy4.py).

    python -B swiat/serial_film/blender.py odcinek4.py <ujecie> <katalog> [--klatki 1,40,80] [--rozm 810x1440] [--probki 48] [--gest 1.0]

Ustawienia od 21 w górę to dalsze części dłuższych ujęć (tablica CZESCI); klatki trafiają do katalogu swojego ujęcia.
Kierunki jak wcześniej: plac po stronie −Y, las po stronie +Y; kier=0 patrzy w −Y, kier=180 patrzy na bramę.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import film as F  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]


def opcja(n, d):
    return A[A.index(n) + 1] if n in A else d


F.SZKIC = float(opcja("--gest", "1.0"))

import gra as G  # noqa: E402
import kot as C  # noqa: E402
import odcinek2 as O2  # noqa: E402
import odcinek3 as O3  # noqa: E402
import plan_brama as P  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty2 as K2  # noqa: E402
import rekwizyty3 as K3  # noqa: E402
import rekwizyty4 as K4  # noqa: E402
import rezyser as R  # noqa: E402
from czasy4 import LEKTOR, T, UJECIA  # noqa: E402
from film import gl, imp, klucze, odc, rad, szum, wej, wyj  # noqa: E402,F401
from odcinek2 import crycket, dlon, lok, mowa, trzymaj  # noqa: E402,F401

F.SZKIC = float(opcja("--gest", "1.0"))
KL = R.KL
SC, SB = 0.8, 0.95
NOC, CHLOD, CIEPLO, TURKUS, ZIELEN, FIOLET = "16233F", "9FBEFF", "FFB870", "46E6D6", "4CFF7A", "A24DFF"
Q = K2.Q
X, Y, O = (1, 0, 0), (0, 1, 0), (0, 0, 1)
WSK, wloczka_klatka, krzywa, zwoj = K4.WSK, K4.wloczka_klatka, K4.krzywa, K4.zwoj
FIOLETOWE = ("F0D8FF", "B45CFF", "5A12B8", "10021E")
ZDJECIE = os.path.join(O2.MEDIA, "zdjecie_mamy.png")


def babcia(gest=1.2):
    """Babcia bez zaschniętego kremu na rękawie (ślad z odcinka 2): w zbliżeniach wyglądał jak odblask, nie jak plama."""
    b = O2.babcia(gest)
    for o in bpy.data.objects:
        if "_krem" in o.name:
            o.hide_render = True
    return b


# dalsze części ujęć: numer ustawienia → (ujęcie, od, do)
CZESCI = {1: (1, 0.0, 2.04), 21: (1, 2.04, 3.65), 4: (4, 9.95, 13.21), 29: (4, 13.21, 14.05), 7: (7, 19.55, 22.35), 22: (7, 22.35, 25.35), 23: (7, 25.35, 28.75), 10: (10, 37.35, 41.45), 24: (10, 41.45, 43.65), 12: (12, 46.85, 49.90), 28: (12, 49.90, 50.95),
          13: (13, 50.95, 53.60), 25: (13, 53.60, 56.40), 26: (13, 56.40, 58.15), 14: (14, 58.15, 61.00), 27: (14, 61.00, 64.05)}
BA = (0.10, -5.30)                                 # tu stoi babcia w ujęciach z bramą w kadrze
BO = (0.10, -3.90)                                 # i tu, gdy patrzymy od strony bramy (samej bramy wtedy nie ma)
DZ = Vector((-0.933, 0.35, 0.62))                  # środek dziury w bramie


def slowa(kto, *s):
    """Sylaby kwestii: (początek, długość, siła), odczytane z obwiedni głośności gotowej ścieżki lektora."""
    return LEKTOR[kto], list(s)


def mow(t, D, kto_sylaby):
    st, sy = kto_sylaby
    return mowa(t, st - D, sy)


HOLD = slowa("babcia6a_1", (0.0, 0.22, 0.9), (0.24, 0.24, 0.8), (0.62, 0.26, 0.7), (0.88, 0.26, 1.0))
COLD = slowa("babcia6a_2", (0.0, 0.14, 0.8), (0.13, 0.18, 0.9), (0.42, 0.50, 1.0))
NOTHIM = slowa("babcia6a_3", (0.0, 0.14, 0.9), (0.13, 0.14, 0.8), (0.27, 0.22, 1.0), (0.54, 0.20, 0.5), (0.76, 0.26, 1.0), (1.02, 0.26, 0.5))
SIT = slowa("babcia7_1", (0.08, 0.24, 1.0), (0.44, 0.18, 0.6), (0.68, 0.22, 0.5))
TRAINED = slowa("babcia6a_5", (0.0, 0.26, 0.8), (0.34, 0.32, 1.0), (0.66, 0.14, 0.6), (0.78, 0.20, 0.8), (0.98, 0.16, 0.5), (1.16, 0.24, 1.0), (1.38, 0.20, 0.6), (1.68, 0.18, 0.8), (1.90, 0.16, 0.7), (2.06, 0.28, 0.9), (2.40, 0.34, 0.6))
SOMEB = slowa("babcia6a_6", (0.08, 0.22, 0.9), (0.30, 0.14, 0.6), (0.43, 0.12, 0.5), (0.57, 0.16, 0.8), (0.74, 0.14, 0.5), (0.94, 0.32, 1.0), (1.30, 0.12, 0.5), (1.42, 0.28, 0.8))
KNIT = slowa("c01c", (0.08, 0.44, 0.9), (0.92, 0.30, 1.0), (1.28, 0.20, 0.8), (1.50, 0.26, 0.6))
WHO = slowa("c02a", (0.02, 0.22, 0.9), (0.25, 0.28, 0.7), (1.02, 0.28, 1.0), (1.34, 0.32, 0.9), (1.66, 0.20, 0.6))
MILK = slowa("c03a", (0.0, 0.18, 0.7), (0.20, 0.36, 1.0), (0.58, 0.40, 1.0))
WHY = slowa("c04a", (0.06, 0.22, 0.8), (0.38, 0.18, 0.8), (0.56, 0.18, 1.0), (0.76, 0.14, 0.7), (0.92, 0.18, 0.8), (1.12, 0.22, 0.9), (1.34, 0.24, 0.7))
MOM = slowa("c05a", (0.0, 0.16, 0.5), (0.16, 0.36, 0.8), (1.06, 0.24, 0.8), (1.32, 0.30, 1.0))
TATA4 = slowa("ojciecb", (0.04, 0.24, 0.7), (0.30, 0.14, 0.6), (0.43, 0.26, 1.0), (0.69, 0.14, 0.5), (0.86, 0.12, 0.5), (1.0, 0.30, 0.9), (1.30, 0.18, 0.9), (1.50, 0.42, 1.0))
OCZY1 = slowa("s1", (0.10, 0.70, 1.0), (1.25, 0.32, 0.6), (1.60, 0.30, 0.7), (2.15, 1.10, 0.9))


# ------------------------------------------------------------------ wspólne plany i drobiazgi
DOMY_O = ((-3.9, -15.0, 194, 5.0, 5.4, 4, 2), (4.4, -16.5, 168, 5.4, 6.0, 4, 2))                     # za plecami aktorów: okna świecą w stronę kamery
DOMY_P = ((-8.6, -11.9, 120, 5.0, 5.4, 4, 2), (-11.7, -6.6, 120, 5.4, 6.0, 4, 2))                    # tło walki widzianej z boku


def odwrot(N, tyl=900, bok=420, tw=120, mgla=0.018, y=0.0, domy=DOMY_O, plac=(-19, 0.6, -7.5, 7.5)):
    """Plac od strony bramy (bramy nie ma w kadrze): księżyc za plecami aktorów, domy we mgle; `y` przesuwa światła razem z aktorami."""
    M = P.mat()
    P.plac(M, y0=plac[0], y1=plac[1], x0=plac[2], x1=plac[3])
    for d in domy:
        P.dom(M, *d)
    R.mgla((0, -9, 5), (24, 28, 12), mgla, "A9BBDD", 0.4)
    R.swiat(NOC, 0.24)
    R.swiatlo("AREA", (-3.8, -8.6 + y, 7.0), (0, -3.4 + y, 2.6), tyl, CHLOD, 1.6)
    R.swiatlo("AREA", (3.6, -8.0 + y, 5.0), (0, -3.4 + y, 2.4), bok, "8FB2FF", 1.4).visible_glossy = False   # bez białej plamy odbicia na mokrym bruku
    return R.swiatlo("AREA", (-2.2, 0.8 + y, 3.4), (0, -3.4 + y, 2.5), tw, "CFE0FF", 1.0)


def tylko(sw, *aktorzy):
    """Światło tylko dla wskazanych aktorów: rysuje brzeg futra, a nie robi smugi we mgle."""
    kol = bpy.data.collections.new("tylko_" + sw.name)
    for a in aktorzy:
        for q in a["B"]["root"].children_recursive:
            if q.type != "EMPTY":
                kol.objects.link(q)
    sw.light_linking.receiver_collection = kol
    sw.visible_camera = False
    return sw


def druty(n=2, oczka=True):
    """Druty do robótek; oczka tuż nad łapą, skrzyżowanie to goła stal."""
    dr = [K3.drut(i, oczka) for i in range(n)]
    for o in [o for d in dr for o in d.children if o.name.startswith("drutM_o")]:
        o.location.z -= 0.24
    return dr


def bez_okularow(bb):
    K4.okulary_babci_schowaj(bb)
    return bb


def okulary_na(K, O_, kl, dy=0.18, dz=-0.06, rozchyl=-7, pochyl=0.0):
    p, q = K4.na_nosie(K, dy, dz, pochyl)
    K4.okulary_klatka(O_, kl, p, q, rozchyl)


def wielkie_oczy(K, sk=1.22):
    """Oczy za szkłami powiększone jak w lupie."""
    for i, (o, pg, pd) in enumerate(K["B"]["oczy"]):
        for q in (o, pg, pd):
            q.scale = tuple(a * sk for a in q.scale)
        kr = bpy.data.objects.get("%s_kredka%s" % (K["imie"], "LP"[i]))
        if kr:
            kr.scale = tuple(a * sk for a in kr.scale)


def wilk_w(W, N, fn, a=-2):
    for kl in range(a, N + 3):
        K4.wilk_poza(W, kl, **fn((kl - 1) / KL))


def pysk_wilka(p):
    """Środek rozwartej paszczy w świecie, gdy `kor` jest w p["poz"] + (0, 0, 1.35): ok. 1,72 studa przed tułowiem."""
    k = rad(p.get("kier", 0))
    return Vector(p["poz"]) + Vector((math.sin(k), -math.cos(k), 0)) * 1.72 + Vector((0, 0, 1.62))


def trojka(N, grupa, glowy, gest=1.0):
    """Trzy wilki w jednym swetrze. grupa(t) → dict(poz, kier, kor, kor_rot); glowy(i, t) → różnice pozy i-tego wilka (−1, 0, 1; 1 = po swojej lewej)."""
    S = K4.sweter()
    W = {i: K4.wilk("w%d" % (i + 1), gest, ziarno=i + 5, w_swetrze=True) for i in (-1, 0, 1)}
    for kl in range(-2, N + 3):
        t = (kl - 1) / KL
        g = grupa(t)
        K4.sweter_poza(S, kl, **g)
        for i, w in W.items():
            d = glowy(i, t)
            baza = K4.S_SWETRZE if d.pop("siedzi", False) else K4.W_SWETRZE
            u = d.pop("u", None)
            if u is not None:
                baza = K4.polacz(K4.W_SWETRZE, K4.S_SWETRZE, u)
            oc = dict(baza["oczy"])
            oc.update(d.pop("oczy", {}))
            pz = dict(baza, **d)
            pz["oczy"] = oc
            pz.update(kor=g.get("kor", (0, 0, 0)), kor_rot=g.get("kor_rot", (0, 0, 0)))
            K4.wilk_poza(w, kl, poz=K4.miejsce(g["poz"], g["kier"], i), kier=g["kier"], **pz)
    return S, W


# ------------------------------------------------------------------ 1. paszcza na drucie
def u1(N, D):
    """Zza pleców: paszcza leci w kamerę w zwolnionym tempie i staje na drucie do robótek."""
    M = P.mat()
    W3 = O3.brama3(N, M, True, y0=-9.0, x=6.0, gora=8.0, mgla=0.020, swiat=0.24)
    for o in W3["wneka"]:
        o.location.y += 2.0
    st = T["stop"] - D
    W = K4.wilk("wilk", 1.5)
    kier = 4.0

    def lot(t):
        u = min(1.0, t / st)
        s = u - 0.12 * math.sin(math.pi * u) * (1 - u)
        return Vector((-0.30 + 0.16 * s, -1.95 - 0.95 * s, 0.12 + 0.24 * math.sin(math.pi * (0.25 + 0.55 * s))))

    def wi(t):
        p = dict(K4.SKOK)
        f = math.sin(t * 5.0)
        p["szczeka"] = klucze(t, (0, 0.72), (0.7, 0.92), (st - 0.25, 1.0), (st, 0.86))
        p["glowa"] = (13 + 3 * f * 0.4 + 5 * gl(t, st - 0.4, st), 0, 5 - 4 * t)
        p["szyja"] = (-4, 0, 2)
        p["uszy"] = (48 + 6 * f, 4)
        p["jezyk"] = 0.4 + 0.5 * math.sin(t * 3.4 + 1)
        p["lapy"] = dict(pL=(0.50, -2.45 - 0.2 * f, 0.15), pP=(-0.50, -2.55 + 0.2 * f, 0.35), tL=(0.40, 2.95, -0.75), tP=(-0.40, 3.10, -0.55))
        p["oczy"] = dict(zamk=0.0, zrenica=0.028, moc=1.9)
        p.update(poz=tuple(lot(t)), kier=kier)
        return p
    wilk_w(W, N, wi)
    bb = bez_okularow(babcia(1.2))
    dr = druty(1, False)[0]

    def gb(t):
        we = gl(t, st - 1.25, st - 0.42)                                                       # łapa z drutem wjeżdża z prawej i zastyga na długo przed paszczą
        p = dict(poz=(1.42, -4.55, 0), kier=-90, tulow=(2, 0, 0), ogon=C.OGON)
        cel = Vector((0.98, -4.72, 1.30)).lerp(Vector((0.66, -4.62, 1.86)), we)
        G.dlon_do(p, SB, "P", tuple(cel))
        p["biegunP"] = (-0.8, 0.2, -0.8)
        p["ramieL"], p["lokiecL"] = (10, 10, 0), 30
        p["oczy"] = dict(zamk=0.35, zrenica=0.08)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        drz = 0.02 * math.exp(-max(0, t - st) / 0.1) * math.sin(t * 90) if t > st else 0
        we = gl(t, st - 1.25, st - 0.42)
        trzymaj(dr, K, "P", kl, Vector((-0.55, 0.25, 0.75)).lerp(Vector((-1.0, 0.02 + drz, 0.05 + drz)), we), 0)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.2)
    # jedna pętla włóczki leci przez kadr
    wl = K4.wloczka(44, 0.026, 90)
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        q = []
        for i in range(44):
            u = i / 43
            fi = 1.2 + 5.6 * u + 0.8 * t
            rr = 0.50 + 0.22 * u + 0.10 * math.sin(3 * u + 2 * t)
            q.append((0.05 + rr * 1.15 * math.cos(fi), -4.30 + 0.9 * u - 0.25 * t, 1.95 + rr * 1.25 * math.sin(fi)))
        wloczka_klatka(wl, kl, q)
    R.swiatlo("AREA", (3.4, -3.0, 5.4), (0, -3.6, 1.7), 520, CHLOD, 1.4)
    R.swiatlo("AREA", (-3.6, -4.2, 4.2), (0, -3.8, 1.8), 300, "8FB2FF", 1.2)
    R.swiatlo("AREA", (-0.9, -5.9, 1.1), (0, -4.0, 1.9), 62, "FFDDB8", 0.8)                     # kły i język mają być widoczne
    R.swiatlo("AREA", (-1.2, 0.8, 3.0), (0, -3.0, 1.6), 260, FIOLET, 1.4)                       # fiolet zza bramy obrysowuje futro
    G.kamera(N, lambda t: dict(poz=(0.02 + 0.02 * t, -6.18 - 0.02 * t, 1.62), cel=(0.02, -3.2, 1.72 + 0.02 * t), ogn=25.5 + 1.0 * t, przysl=2.2, ostrosc=klucze(t, (0, (0, -3.55, 1.7)), (st * 0.7, (0, -4.30, 1.7)), (st, (0, -4.55, 1.8))), reka=0.16, przechyl=-4 + 1.6 * t), ((st, 0.030, 0.14),))


def spirala(t, u, ba, przod=1.32, skok=1.95, r=1.42, zw=2.3, pred=0.42):
    """Włóczka krążąca wokół babci jak wstążka. Sunie po stałej śrubie, która z przodu (+Y) przechodzi na wysokości `przod` i `przod + skok`: nigdy przez twarz."""
    ob = -0.62 + zw * u + pred * t                                                                # w obrotach; 0 = dokładnie z przodu
    fi = math.pi / 2 + 2 * math.pi * ob
    rr = r + 0.09 * math.sin(5 * u + 3 * t)
    return (ba[0] + rr * math.cos(fi), ba[1] + rr * math.sin(fi) * 0.94, przod + skok * ob + 0.03 * math.sin(3 * fi + 2 * t))


def u21(N, D):
    """Od strony bramy: spokojna twarz babci, przed nią kark wilka, dookoła krąży włóczka."""
    tw = odwrot(N, 900, 420, 150)
    bb = bez_okularow(babcia(1.6))
    dr = druty(2, False)
    KIER = -4.0
    W = K4.wilk("wilk", 1.2)
    pw = Vector((0.86, -1.36, -0.30))

    def wi(t):
        p = dict(K4.SKOK)
        f = math.sin(t * 9)
        p["glowa"] = (6 + 2 * f, 0, 4 * f)
        p["szyja"] = (8, 0, 0)
        p["uszy"] = (10 + 10 * f, 16)
        p["szczeka"] = 0.80
        p["oczy"] = dict(zamk=0.0, zrenica=0.12, moc=1.0)
        p["lapy"] = dict(pL=(0.46, -1.7 + 0.25 * f, -0.75), pP=(-0.46, -1.7 - 0.25 * f, -0.75), tL=(0.40, 2.2 + 0.3 * f, -1.35), tP=(-0.40, 2.2 - 0.3 * f, -1.35))
        p.update(poz=(pw.x, pw.y, pw.z + 0.02 * math.sin(t * 6)), kier=KIER)
        return p
    wilk_w(W, N, wi)

    def gb(t):
        p = dict(poz=(*BO, 0), kier=180, tulow=(2, 0, 0), ogon=C.OGON)
        G.dlon_do(p, SB, "P", (1.22, -3.14, 1.34))                                              # prawa łapa trzyma drut, na którym wisi paszcza
        p["biegunP"] = (-1.0, 0.1, -0.5)
        q = t * 2 * math.pi * 2.4
        p["siegL"] = (0.62, -0.72 + 0.04 * math.sin(q), 0.40 + 0.05 * math.cos(q))              # lewa dalej dzierga
        p["glowa"] = (-3, 0, klucze(t, (0, -2), (N / KL, 3)))
        p["oczy"] = dict(zamk=klucze(t, (0, 0.34), (0.45, 0.30), (0.95, 0.42)), x=0.0, z=-0.01, zrenica=0.085)
        p["brwi"] = klucze(t, (0.55, (-0.06, -0.06, 14)), (0.85, (-0.06, 0.09, 6)))              # jedna brew w górę
        p["usta"] = 0.02
        p["uchoL"] = p["uchoP"] = (8, 5)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        drz = 0.02 * math.sin(t * 37) * math.exp(-t / 0.4)
        trzymaj(dr[0], K, "P", kl, (-1.0, 0.04, 0.02 + drz), 0)
        q = t * 2 * math.pi * 2.4
        trzymaj(dr[1], K, "L", kl, (0.35 + 0.1 * math.sin(q), 0.50, 0.55 + 0.1 * math.cos(q)), 0)
    G.graj(bb, gb, N, ziarno=5, mrug=(1.18,), po=pb, zycie=0.6, wiatr=0.6)
    wl = K4.wloczka(96, 0.030, 260)
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        wloczka_klatka(wl, kl, lambda u: spirala(t, u, BO))
    G.swiatlo_klatki(tw, N, lambda t: 150 + 30 * math.sin(t * 3))
    G.kamera(N, lambda t: dict(poz=(-0.42 + 0.05 * t, 1.05 - 0.16 * t, 3.00 - 0.05 * t), cel=(0.22, -3.5, 2.14 + 0.03 * t), ogn=36 + 1.6 * t, przysl=1.4, ostrosc=(0.10, -3.0, 2.45), reka=0.14), ((0.0, 0.018, 0.12),))


# ------------------------------------------------------------------ 2. plecy w dziurze
def plecy(N, fn):
    """Ściana z głazów i mchu (plecy Strażnika) za dziurą; fn(t) → przesunięcie (x, y, z)."""
    SM = K3.materialy()
    pl = F.pusty("plecy", None, (0, 0, 0))
    q = np.random.default_rng(3)
    for i in range(26):
        v, f = K3.glaz((0.42 + q.uniform(-0.06, 0.12), 0.36, 0.34 + q.uniform(-0.05, 0.08)), 3.2, 44, 900 + i, 0.12)
        K3._gladz(F.obiekt("plecy_k", F.siatka("plecy_k", v, f, SM["kamien" if i % 4 else "ciemny"]), pl, (-1.0 + (i % 5) * 0.62 + q.uniform(-0.05, 0.05), 0.10 * (i % 2), 0.10 + (i // 5) * 0.52 + q.uniform(-0.04, 0.04)), tuple(q.uniform(-9, 9, 3))), 0.05)
    K3.mech("plecy_m", pl, (0.1, -0.25, 1.05), (0.7, 0.18, 0.13), None, 0.12, 1800)
    for kl in range(0, N + 2):
        pl.location = fn((kl - 1) / KL)
        F.nagraj(pl, kl, rot=False)
    return pl


def u2(N, D):
    M = P.mat()
    W = O3.brama3(N, M, True, y0=-12.5, x=6.5, gora=8.5, mgla=0.018, swiat=0.20)
    for o in W["wneka"]:
        o.location.y += 2.6
    plecy(N, lambda t: (-1.15, 1.02 - 0.05 * gl(math.sin(t * 2.6), -1, 1), -0.05 + 0.025 * math.sin(t * 2.6)))
    s = R.swiatlo("AREA", (-0.95, 3.2, 1.6), (-0.9, -1.5, 0.3), 0, "58FFC0", 1.4)                   # resztka zielonego blasku w szparach
    G.swiatlo_klatki(s, N, lambda t: 150 + 40 * math.sin(t * 2.6))
    R.swiatlo("AREA", (4.8, -6.4, 6.8), (-0.4, -1.4, 1.3), 520, CHLOD, 1.6)
    R.swiatlo("AREA", (-4.4, -4.4, 5.6), (0, -2.6, 1.4), 170, "8FB2FF", 1.6)
    R.swiatlo("AREA", (3.6, -0.9, 3.8), (1.0, -2.2, 1.9), 260, CHLOD, 1.2)                          # obrys babci i Crycketa
    R.swiatlo("AREA", (-2.8, -2.6, 1.6), (-0.9, 0.5, 0.6), 70, "D6E8FF", 0.8)
    BB = (1.46, -0.98)
    bb = babcia(1.2)
    K3.kapcie(bb)
    dr = druty(2)
    nit = K3.nitka_zwis()

    def gb(t):
        o = math.sin(t * 2.2)
        p = dict(poz=(*BB, 0), kier=228, tulow=(4, 0, 0), ogon=C.OGON, glowa=(-6 + o, klucze(t, (0, 0), (1.5, 0), (2.2, 6)), 0))
        p["siegL"], p["siegP"] = (0.66, -0.84, 0.62 + 0.01 * o), (-0.66, -0.80, 0.62 + 0.01 * o)
        p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
        p["oczy"] = dict(zamk=0.25, zrenica=0.09)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        kon = []
        for d, s_, zn in zip(dr, "LP", (1, -1)):
            trzymaj(d, K, s_, kl, lok(K, (-zn * 0.42, -0.42, 0.72)), 0)
            kon.append(d.matrix_basis @ Vector((0, 0, 0.20)))
        K3.nitka_zwis_klatka(nit, kl, kon[0], kon[1], 0.42, t * 2)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.6, wiatr=0.6)
    cr = crycket(1.2)

    def gra(t):
        w = gl(t, 0.55, 1.25)                                                                       # wychyla się zza sukni i zaraz się chowa
        c = gl(t, 1.95, 2.35)
        p = dict(poz=(1.12, -3.05, 0), kier=212, tulow=(6, 0, -13 * w + 9 * c), ogon=C.OGON_DOL)      # stopy stoją, wychyla się sam tułów
        p["glowa"] = (-2, 4 + 6 * w, 12 * w - 7 * c)
        p["siegL"], p["siegP"] = (0.22, -0.56, 0.30), (-0.20, -0.58, 0.36)
        p["uchoL"] = p["uchoP"] = (20 - 24 * w + 30 * c, 14 - 14 * w + 16 * c)
        p["oczy"] = dict(zrenica=0.08)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.7)
    G.pyl(N, (0.5, 1.7), (-1.8, 0.0), (0.0, 0.4), (1.2, 1.3), 14, 0.012, "8A8A80")
    G.kamera(N, lambda t: dict(poz=(-1.95 + 0.05 * t, -7.45 + 0.18 * t, 1.42), cel=(0.50 - 0.05 * t, -0.6, 1.24), ogn=30 + 0.9 * t, przysl=1.6, ostrosc=klucze(t, (0, (1.0, -2.8, 1.7)), (0.35, (1.0, -2.8, 1.7)), (0.9, (-0.9, 0.4, 0.7))), reka=0.16))


# ------------------------------------------------------------------ 3. oko gaśnie i wraca fioletowe
def u3(N, D):
    ga, mr, fi = T["gasnie"] - D, [q - D for q in T["mruga"]], T["fiolet"] - D
    K3.m_krysztal(True)
    K3._mat_oko_s("oko_s", kol2=FIOLETOWE)                                                          # przed zbudowaniem Strażnika: jego oczy dostają drugi zestaw barw
    M = P.mat()
    P.mur(M, x0=-7.5, x1=7.5, gora=8.2)
    K3.wrota3(M, True, True)
    S = K3.straznik(1.5, nogi=False)
    KS = 180

    def moc(t):
        z = 1 - gl(t, ga, ga + 0.16)
        for q in mr:
            z = max(z, 0.55 * imp(t, q, 0.16))
        return z

    def fio(t):
        return gl(t, fi - 0.02, fi + 0.04)

    def st(t):
        m = max(moc(t), fio(t) * (1.15 + 0.12 * math.sin(t * 17) + 0.5 * imp(t, fi, 0.4)))
        sz = 0.35 * math.sin(t * 47) * (gl(t, ga, ga + 0.3) * (1 - gl(t, fi, fi + 0.4)))
        wst = gl(t, fi - 0.05, fi + 0.22)
        gl_ = klucze(t, (0, (-3, 10, 0)), (ga - 0.10, (-3, 10, 0)), (ga + 0.45, (-15, 5, 5)), (fi - 0.12, (-17, 4, 6)), (fi + 0.20, (0, 0, 0)), (N / KL, (3, 0, -2)))
        return dict(poz=(0.0, 1.35, -2.25), kier=KS, tulow=(4 + 0.4 * sz, sz, 0), glowa=(gl_[0], gl_[1] + sz, gl_[2]),
                    oczy=dict(zamk=max(klucze(t, (0, 0.12), (ga, 0.10), (ga + 0.45, 0.52), (fi - 0.10, 0.58), (fi + 0.10, 0.0)), 0.9 * imp(t, 0.18, 0.20)), dol=0.06 + 0.16 * (1 - wst) * gl(t, ga, ga + 0.4),
                              x=klucze(t, (0, 0.05), (ga - 0.1, 0.05), (fi, 0.0)), z=klucze(t, (0, 0.0), (ga + 0.3, -0.04), (fi + 0.1, 0.0)), zrenica=klucze(t, (0, 0.06), (ga, 0.05), (ga + 0.3, 0.11), (fi, 0.11), (fi + 0.14, 0.022)), moc=1.25 * m),
                    brwi=(0.30 * (1 - wst) * gl(t, ga - 0.05, ga + 0.2), wst), krysztal=0.95 * m, sila=26, oddech=math.sin(t * 3.0) * (0.4 + 0.8 * wst), broda=(0, 3 * sz), palceL=0.5, palceP=0.5)
    O3.straz(S, N, st)
    for kl in range(-1, N + 2):
        f_ = fio((kl - 1) / KL)
        for o in [E["oko"] for E in S["oczy"]] + [S["krysztal"], S["klejnot"]]:
            o["fiolet"] = f_
            o.keyframe_insert('["fiolet"]', frame=kl)
        S["krysztal_sw"].data.color = tuple(a * (1 - f_) + b * f_ for a, b in zip(F.hex_(ZIELEN)[:3], F.hex_(FIOLET)[:3]))
        S["krysztal_sw"].data.keyframe_insert("color", frame=kl)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    ok = [E["oko"].matrix_world.translation.copy() for E in S["oczy"]]
    lewe = max(ok, key=lambda q: q.x)
    R.swiatlo("AREA", (-3.6, 4.6, 6.0), tuple(lewe), 260, CHLOD, 1.4)
    R.swiatlo("AREA", (3.2, 0.6, 4.6), tuple(lewe), 240, "8FB2FF", 1.0)
    pr = R.swiatlo("AREA", tuple(lewe + Vector((0.2, 1.3, -0.35))), tuple(lewe), 0, FIOLET, 0.7)
    G.swiatlo_klatki(pr, N, lambda t: 26 * fio(t) * (1 + 0.15 * math.sin(t * 17)))
    ze = R.swiatlo("AREA", tuple(lewe + Vector((0.2, 1.3, -0.35))), tuple(lewe), 0, ZIELEN, 0.7)
    G.swiatlo_klatki(ze, N, lambda t: 16 * moc(t))
    R.mgla((0, 4, 3), (12, 10, 8), 0.030, "9BB8D8", 0.35)
    R.swiat("0A1420", 0.16)
    c0 = lewe.copy()
    G.kamera(N, lambda t: dict(poz=tuple(c0 + Vector((0.55 - 0.05 * t, 3.05 - 0.17 * t, -0.10))), cel=tuple(c0 + Vector((-0.10, 0, -0.02))), ogn=52 + 2.0 * t, przysl=1.8, ostrosc=tuple(c0 + Vector((0, 0.22, 0))), reka=0.12), ((fi, 0.016, 0.20),))


# ------------------------------------------------------------------ 4. trzy pary oczu
def u4(N, D, blisko=False):
    od, oc, bo = T["odsuwa"] - D, [q - D for q in T["oczy"]], T["bonk"] - D
    M = P.mat()
    W = O3.brama3(N, M, True, y0=-9.0, x=6.0, gora=8.0, mgla=0.016, swiat=0.22)
    for o in W["wneka"]:
        o.location.y += 5.0
    F.obiekt("czern", F.siatka("czern", *F.klocek(9, 0.1, 6, 0.01, 1), F.m_gladki("czern", "010203", 1.0)), None, (-0.9, 4.6, 2.0))
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (0, -0.8, 1.5), 430, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.4, -3.4, 5.6), (0, -1.6, 1.4), 180, "8FB2FF", 1.6)
    R.swiatlo("AREA", (-2.6, -2.6, 1.5), (-0.93, 0.0, 0.5), 95, "D6E8FF", 0.7)                     # pysk, który wysuwa się na światło
    pys = R.swiatlo("AREA", (0.3, -2.9, 1.5), (-1.0, -0.4, 0.55), 0, "E4EEFF", 0.6)
    G.swiatlo_klatki(pys, N, lambda t: 115 * gl(t, bo - 0.62, bo - 0.05))
    plecy(N, lambda t: (-1.15 - 3.1 * gl(t, od, od + 1.05), 1.02, -0.05 + 0.03 * math.sin(t * 40) * imp(t, od, 1.1)))
    fio = R.swiatlo("AREA", (-0.95, 3.4, 1.9), (-0.9, -1.5, 0.3), 0, FIOLET, 1.4)
    G.swiatlo_klatki(fio, N, lambda t: 210 * gl(t, od + 0.1, od + 0.9) * (1 - 0.75 * gl(t, oc[0] - 0.4, oc[0])))
    PO = {0: (-1.02, 3.10, -0.98, 1.5, 0), 1: (-0.36, 3.95, -0.76, 0, -3), 2: (-1.74, 4.10, -0.70, 0, 5)}
    for i, (x, y, z, wys, kier) in PO.items():
        w = K4.wilk("wilk%d" % i, 1.4 if i == 0 else 0.6, ziarno=i)
        t0 = oc[i]

        def wi(t, i=i, x=x, y=y, z=z, kier=kier, t0=t0):
            p = dict(K4.WARCZY)
            wy = gl(t, bo - 0.62, bo - 0.05) if i == 0 else 0.35 * gl(t, bo - 0.4, bo + 0.3)
            o = gl(t, t0, t0 + 0.09)
            f = math.sin(t * 24) * 0.6 * wy
            p["glowa"] = (2 + f, 3 * math.sin(t * 1.3 + i), 6 * (i - 1) * 0.5)
            p["szyja"] = (16, 0, 0)
            p["szczeka"] = 0.10 + (0.30 + 0.03 * math.sin(t * 26)) * wy
            p["uszy"] = (62, 2)
            p["oczy"] = dict(zamk=1 - 0.86 * o + 0.8 * imp(t, t0 + 0.55, 0.16), dol=0.10, x=0.0, zrenica=0.030, moc=1.9 * o)
            p.update(poz=(x + 0.02 * wy, y - (1.75 if i == 0 else 0.4) * wy, z + 0.06 * wy), kier=kier)
            return p
        wilk_w(w, N, wi)
    B = K2.slime()
    zd = klucze

    def sl(t):
        m = imp(t, bo, 0.30)
        c = gl(t, oc[0] + 0.05, oc[0] + 0.35)
        return dict(poz=(0.30 - 0.10 * gl(t, bo - 0.5, bo), -4.40 - 0.10 * gl(t, oc[2], oc[2] + 0.4), -0.02), kier=zd(t, (0, 160), (oc[1], 168), (bo - 0.52, 172), (bo - 0.06, 352)), wys=zd(t, (0, 1.0), (oc[0], 1.0), (oc[0] + 0.2, 0.90), (oc[2] + 0.2, 0.78), (bo, 0.80), (bo + 0.14, 0.98), (bo + 0.4, 0.82)) + 0.012 * math.sin(t * 3),
                    blask=0.42 - 0.18 * c, moc=26, usta=(0.5 + 0.5 * m, 0.18 + 1.1 * m), mrug=imp(t, 0.6, 0.16), listek=(-30 * c + 3 * math.sin(t * 9) * c, 0), fala=0.10 * math.sin(t * 40) * c, przechyl=1.2 * math.sin(t * 38) * c)
    def buzia(t):
        """Zbliżenie: kończy obrót do kamery, „…Bonk?”, a oczy uciekają mu w bok, do tych za plecami."""
        m, z = imp(t, bo, 0.30), gl(t, bo + 0.24, bo + 0.36)
        return dict(poz=(0.20, -4.50, -0.02 + 0.10 * imp(t, bo - 0.16, 0.22)), kier=klucze(t, (bo - 0.52, 172), (bo - 0.06, 368)),
                    wys=klucze(t, (bo - 0.52, 0.78), (bo - 0.16, 1.04), (bo - 0.02, 0.84), (bo + 0.10, 0.97), (bo + 0.42, 0.79)),
                    oko=1.10, patrz=(0.035 * z, 0.020), blask=0.34, moc=26, usta=(0.55 - 0.22 * z + 0.45 * m, 0.14 + 1.15 * m), mrug=imp(t, bo - 0.03, 0.10),
                    listek=(-34 + 3 * math.sin(t * 30), 0), fala=0.12 * math.sin(t * 40), przechyl=1.6 * math.sin(t * 38))
    if blisko:
        tw = R.swiatlo("AREA", (-0.9, -7.3, 2.7), (0.2, -4.6, 0.5), 60, "CFE0FF", 0.9)
        tw.visible_camera = False
        O3.slime_w(B, N, buzia)
        G.kamera(N, lambda t: dict(poz=(0.45, -6.90 + 0.10 * t, 1.52), cel=(0.20, -4.5, 0.66), ogn=31 + 1.5 * t, przysl=2.0, ostrosc=(0.2, -4.95, 0.5), reka=0.2))
        return
    O3.slime_w(B, N, sl)
    G.kamera(N, lambda t: dict(poz=(0.10 - 0.08 * t, -7.60 + 0.24 * t, 1.36 - 0.05 * t), cel=(-0.62 - 0.05 * t, -0.2, 0.80), ogn=50 + 2.6 * t, przysl=1.4, ostrosc=klucze(t, (0, (-0.9, 0.3, 0.7)), (bo - 0.12, (-0.9, 0.3, 0.7)), (bo + 0.02, (0.6, -4.6, 0.6)), (bo + 0.45, (0.6, -4.6, 0.6)), (N / KL, (-0.9, 0.3, 0.7))), reka=0.15))


def u29(N, D):
    """To samo miejsce chwilę później, z przodu: buzia Blocky'ego, a nad nim trzy pary oczu."""
    u4(N, D, True)


# ------------------------------------------------------------------ 5–6. okulary i drut o drut
def glowa_swiat(p, sk):
    """Głowa w świecie dla pozy p, zanim zostanie zapisana (do celowania łapą)."""
    g = p.get("glowa", (0, 0, 0))
    return G.tulow_swiat(p, sk) @ Matrix.Translation((0, 0, 0.93)) @ C._q(-g[0], g[1], g[2]).to_matrix().to_4x4()


def dluzsze_lapy(K, s):
    """Trochę większe łapy na jedno ujęcie: dosięgają do okularów na szerokiej głowie."""
    for q in "LP":
        K["B"]["ramie" + q].scale = (s,) * 3
    K["dl"] = (0.48 * s, 0.56 * s - 0.10, 0.21 * s)


def para5(N, wiek=1.4):
    """Babcia i Crycket obok siebie, widziani od strony bramy."""
    bb, cr = bez_okularow(babcia(wiek)), crycket(wiek)
    return bb, cr


CP = (1.94, -3.78)                                                                                 # Crycket przy prawym boku babci
LB = Vector((0, -0.98, 0.715)) * 0.95                                                              # mostek okularów względem ich zera


def u5(N, D):
    ok, nn = T["okulary"] - D, T["na_nos"] - D
    odwrot(N, 900, 420, 130)
    sw = R.swiatlo("AREA", (0.6, -0.6, 0.4), (0.8, -3.3, 2.1), 24, "FFB052", 1.0)                   # odblask wilczych oczu
    G.swiatlo_klatki(sw, N, lambda t: 24 + 7 * szum(t, 5, 2.2))
    bb, cr = para5(N, 1.5)
    dluzsze_lapy(bb, 1.32)
    Ok = K4.okulary()
    dr = druty(2, False)
    nos = {}

    def gra(t):
        w = gl(t, ok + 0.12, ok + 0.50) * (1 - gl(t, nn - 0.62, nn - 0.28))                          # patrzy na okulary, potem prostuje głowę
        z = gl(t, nn, nn + 0.10)
        p = dict(poz=(*CP, 0), kier=205, tulow=(5, 4 * w, 0), ogon=C.OGON_DOL)
        p["glowa"] = (klucze(t, (0, -4), (ok, -4), (ok + 0.5, 8), (nn - 0.3, 3), (nn, 1), (nn + 0.10, -5), (nn + 0.4, 2)), 6 + 32 * w, 6 * w - 3 * z)
        p["siegL"], p["siegP"] = (0.24, -0.58, 0.26), (-0.22, -0.60, 0.32)
        p["oczy"] = dict(zamk=0.9 * imp(t, nn - 0.03, 0.22), x=klucze(t, (0, 0.0), (ok, 0.0), (ok + 0.3, 0.05), (nn - 0.5, 0.05), (nn - 0.2, 0.0)), z=klucze(t, (0, -0.03), (ok, -0.03), (ok + 0.3, 0.03), (nn - 0.3, 0.0)), zrenica=klucze(t, (0, 0.075), (ok + 0.3, 0.075), (ok + 0.7, 0.12), (nn + 0.05, 0.12), (nn + 0.35, 0.17)))
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -14)), (ok + 0.3, (0.12, 0.05, -6)), (nn, (0.06, 0.06, -8)), (nn + 0.3, (0.20, 0.20, -10)))
        p["usta"] = klucze(t, (0, 0.10), (nn, 0.08), (nn + 0.25, 0.26))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (28, 16)), (ok + 0.3, (28, 16)), (ok + 0.6, (4, 2)), (nn, (2, 0)), (nn + 0.12, (26, 12)), (nn + 0.4, (2, 2)))
        return p

    def poc(kl, t, K):
        bpy.context.view_layer.update()
        a, b = K4.na_nosie(K, 0.18, -0.06)
        nos[kl] = (a.copy(), b.copy())
    G.graj(cr, gra, N, ziarno=2, mrug=(0.35,), po=poc, zycie=0.5)
    for i, (o, pg, pd) in enumerate(cr["B"]["oczy"]):                                               # za szkłami oczy robią się wielkie jak w lupie
        kr = bpy.data.objects.get("crycket_kredka%s" % "LP"[i])
        for q in (o, pg, pd, kr):
            if q is None:
                continue
            s0 = q.scale.copy()
            for kl in range(0, N + 3):
                q.scale = s0 * (1 + 0.22 * F.back((kl - 1) / KL, nn + 0.02, nn + 0.26, 2.6))
                q.keyframe_insert("scale", frame=kl)

    def tor(t, A_, B_):
        """Okulary od nosa babci, przez jej łapę na wysokości piersi, do nosa Crycketa."""
        (pA, qA), (pB, qB) = A_, B_
        la, lb = pA + qA @ LB, pB + qB @ LB
        fa, fb = qA @ Vector((0, -1, 0)), qB @ Vector((0, -1, 0))
        P1, H = la + fa * 0.36 + Vector((0.03, 0, -0.10)), Vector((1.00, -2.86, 1.88 + 0.02 * math.sin(t * 3.4)))
        P2 = lb + fb * 0.38 + Vector((0, 0, -0.02))
        a, b, c, d = gl(t, ok - 0.02, ok + 0.26), gl(t, ok + 0.16, ok + 0.66), gl(t, nn - 0.70, nn - 0.24), odc(t, nn - 0.26, nn) ** 1.6
        L = la.lerp(P1, a).lerp(H, b).lerp(P2, c).lerp(lb, d)
        qH = qA @ Q(O, -16) @ Q(X, 24)
        q = qA.slerp(qH, b).slerp(qB, c)
        zdj = max(a * (1 - b * 0), 0.0) * (1 - d)
        return L - q @ LB, q, 5 + (-7 - 5) * c, 1 - 0.72 * zdj

    def chwyt(t):                                                                                     # przy babci pod zawiasem, potem pod szkłem bliżej babci: ręka nie przechodzi przez głowę Crycketa
        u = gl(t, ok + 0.04, ok + 0.40)
        k = gl(t, nn - 0.40, nn - 0.10)                                                               # przy pyszczku wnuka palce odsuwają się od policzka
        return (Vector((-0.74, -0.96, 0.60)).lerp(Vector((0.34, -1.04, 0.40)), u) + Vector((0, -0.10, -0.10)) * math.sin(math.pi * u) + Vector((0.06, -0.12, -0.05)) * k) * 0.95

    def gb(t):
        p = dict(poz=(*BO, 0), kier=180, tulow=(3, -5 * gl(t, nn - 0.7, nn - 0.2) * (1 - gl(t, nn + 0.15, nn + 0.5)), 0), ogon=C.OGON)
        mo = mow(t, D, HOLD)
        p["glowa"] = (-4 + 1.2 * mo + 2 * imp(t, ok - 0.05, 0.4), 0, klucze(t, (0, 0), (ok - 0.1, 0), (ok + 0.15, 3), (ok + 0.8, -1)))
        p["siegL"] = (0.64, -0.60, 0.44)
        p["biegunL"], p["biegunP"] = (1.0, 0.1, -0.6), (-0.40, 0.25, -1.0)                            # łokieć w dół, nie w stronę Crycketa
        p["oczy"] = dict(zamk=klucze(t, (0, 0.30), (ok, 0.26), (ok + 0.4, 0.42), (N / KL, 0.46)), dol=0.10, x=0.0, z=-0.02, zrenica=0.075)
        p["brwi"] = klucze(t, (0, (-0.05, -0.05, 12)), (ok + 0.3, (-0.08, -0.08, 18)))
        p["usta"] = 0.02 + 0.55 * mo
        p["uchoL"] = p["uchoP"] = (8, 5)
        M_ = glowa_swiat(p, SB)
        kl = max(min(int(round(t * KL)) + 1, N + 2), -15)
        r, q, _, _ = tor(t, (M_.translation, M_.to_quaternion()), nos[kl])
        w = gl(t, 0.06, ok - 0.06) * (1 - gl(t, nn + 0.08, nn + 0.55))
        return G.dlon_do(p, SB, "P", tuple(r + q @ chwyt(t)), w, (-0.62, -0.62, 0.06))

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        r, q, ro, dl = tor(t, K4.na_nosie(K), nos[kl])
        K4.okulary_klatka(Ok, kl, r, q, ro, dl)
        for d, v in zip(dr, ((-0.30, 0.30, 0.92), (-0.12, 0.42, 0.90))):
            trzymaj(d, K, "L", kl, v, 0)
    G.graj(bb, gb, N, ziarno=5, mrug=(1.75,), po=pb, zycie=0.6, wiatr=0.7)
    G.kamera(N, lambda t: dict(poz=(0.46 + 0.10 * t, 2.35 - 0.10 * t, 2.30), cel=(klucze(t, (0, 0.95), (nn - 0.35, 1.01), (nn + 0.35, 1.40)), -3.5, 2.12 - 0.03 * gl(t, nn - 0.3, nn + 0.4)), ogn=35.2 + 0.8 * t + 5.5 * gl(t, nn - 0.35, nn + 0.40), przysl=1.7,
                               ostrosc=klucze(t, (0, (0.1, -3.05, 2.4)), (nn - 0.6, (0.1, -3.05, 2.4)), (nn - 0.2, (1.35, -3.1, 2.1))), reka=0.13))


def iskry(N, chwile, punkt, ile=16, sila=1.3, r=0.011, kolor="FFC46A"):
    """Krótkie iskry spod drutów: punkt(t) → miejsce."""
    m = F.m_swiatlo("iskra" + kolor, kolor, 26)
    me = F.siatka("iskra", *F.superel((r, r, r), 2.0, 5), m)
    q = np.random.default_rng(17)
    for t0, dl in chwile:
        for _ in range(ile):
            a = t0 + float(q.uniform(0, dl))
            v = Vector((q.normal(0, 0.8), q.normal(0.3, 0.5), q.uniform(0.2, 1.5))) * sila
            zy, p0 = float(q.uniform(0.18, 0.42)), Vector(punkt(a))
            o = F.obiekt("iskra", me)
            for kl in range(max(0, int(a * KL)), min(N + 2, int((a + zy) * KL) + 3)):
                s = (kl - 1) / KL - a
                o.location = p0 + v * max(0, s) + Vector((0, 0, -4.2)) * max(0, s) ** 2
                o.scale = (max(0.0, 1 - s / zy) if s >= 0 else 0.0,) * 3
                F.nagraj(o, kl, rot=False, sk=True)
            F.schodkowo(o, "scale")


def u6(N, D):
    zg = T["zgrzyt"] - D
    odwrot(N, 1000, 460, 105)
    bb = bez_okularow(babcia(1.9))
    dr = druty(2, False)
    kL, kP = Vector((-0.74, -0.14, 0.62)).normalized(), Vector((0.74, -0.20, 0.62)).normalized()
    sl = lambda t: -0.20 + 0.44 * gl(t, zg + 0.02, zg + 1.25)

    def gb(t):
        p = dict(poz=(*BO, 0), kier=180, tulow=(5, 0, 0), ogon=C.OGON)
        zam = klucze(t, (0, 0.40), (0.50, 0.38), (1.25, 1.0))
        p["glowa"] = (klucze(t, (0, -3), (0.5, -3), (1.4, -7)), 0, 0)
        p["siegL"] = tuple(Vector((0.42, -0.95, 0.50)))
        p["siegP"] = tuple(Vector((-0.42, -0.88, 0.50)) + kP * sl(t))
        p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
        p["oczy"] = dict(zamk=zam, dol=0.10, z=-0.01, zrenica=0.075)
        p["brwi"] = klucze(t, (0, (-0.08, -0.08, 18)), (0.5, (-0.08, -0.08, 18)), (1.3, (-0.03, -0.03, 8)))
        p["usta"] = 0.02
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (8, 5)), (1.2, (4, 2)))
        return p
    styk = {}

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        drz = 0.006 * math.sin(t * 120) * imp(t, zg, 1.4)
        trzymaj(dr[0], K, "L", kl, lok(K, kL), 0)
        trzymaj(dr[1], K, "P", kl, lok(K, kP + Vector((0, 0, drz))), 0)
        styk[kl] = (dr[0].location + lok(K, kL) * (0.42 / 0.74 * SB)).copy()
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.4, wiatr=0.3)
    iskry(N, ((zg + 0.10, 1.05),), lambda t: styk[max(1, min(N, int(t * KL) + 1))], 34, 0.9, 0.008)
    bl = R.swiatlo("POINT", tuple(styk[1] + Vector((0, 0.2, 0))), moc=0, kolor="FFC46A", rozm=0.1)
    G.swiatlo_klatki(bl, N, lambda t: 5.0 * imp(t, zg, 1.45) * (0.6 + 0.4 * math.sin(t * 61)))
    G.kamera(N, lambda t: dict(poz=(-0.06, 0.62 - 0.12 * t, 2.24), cel=(0.10, -3.2, 2.20 + 0.02 * t), ogn=45 + 2.6 * t, przysl=1.3, ostrosc=(0.10, -2.98, 2.35), reka=0.08))


# ------------------------------------------------------------------ 7. walka na druty
BG = (0.30, -5.60)


def arena(N, czern=True, **k):
    """Plac z bramą w tle; za dziurą ciemno i fioletowo."""
    M = P.mat()
    W = O3.brama3(N, M, True, **{**dict(y0=-13.0, x=7.0, gora=9.0, mgla=0.018, swiat=0.24), **k})
    for o in W["wneka"]:
        o.location.y += 5.0
    if czern:
        F.obiekt("czern", F.siatka("czern", *F.klocek(9, 0.1, 6, 0.01, 1), F.m_gladki("czern", "010203", 1.0)), None, (-0.9, 4.6, 2.0))
    W["fio"] = R.swiatlo("AREA", (-0.95, 3.0, 1.9), (-0.9, -1.8, 0.2), 330, FIOLET, 1.3)
    R.swiatlo("AREA", (4.8, -4.6, 7.2), (0.2, -4.0, 1.4), 760, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.8, -3.0, 5.6), (0, -4.0, 1.6), 420, "8FB2FF", 1.6)
    R.swiatlo("AREA", (-2.6, -8.8, 3.4), (0, -4.2, 1.6), 120, "DCE8FF", 1.6)                        # wypełnienie od kamery
    return M, W


def nitka_miedzy(a, b, zwis, n=30, fala=0.0, faza=0.0):
    a, b = Vector(a), Vector(b)
    bok = Vector((0, 0, 1)).cross((b - a).normalized())
    return [a.lerp(b, i / (n - 1)) + Vector((0, 0, -zwis * 4 * (i / (n - 1)) * (1 - i / (n - 1)))) + bok * (fala * math.sin(9 * i / (n - 1) + faza) * math.sin(math.pi * i / (n - 1))) for i in range(n)]


def u7(N, D):
    """Pierwszy wilk, widziany z boku: skok, drut w poprzek paszczy, pętla na pysk i siad."""
    s0, p0 = T["skok"][0] - D, T["petla"][0] - D
    ud, sp = s0 + 0.42, p0 + 0.12
    odwrot(N, 900, 380, 150, 0.018, -1.7, DOMY_P, (-17, 2.6, -13, 8.2))
    R.swiatlo("AREA", (-1.4, 2.0, 2.6), (0.0, -3.4, 1.2), 380, FIOLET, 1.3)                           # blask z dziury, za ogonem wilka
    R.swiatlo("AREA", (5.4, -1.4, 4.6), (0.1, -3.9, 1.6), 260, "DCE8FF", 1.6)                         # od kamery: ciemne futro ma mieć kształt

    bb = bez_okularow(babcia(1.3))
    dluzsze_lapy(bb, 1.34)
    BG = (0.30, -6.04)                                                                               # odsunięta: między paszczą a jej nosem zostaje luz
    dr = druty(2, True)
    W = K4.wilk("wilk", 1.5)
    tylko(R.swiatlo("AREA", (-3.4, -1.0, 4.4), (0.2, -3.4, 1.3), 700, "BFD4FF", 1.4), W, bb)          # kontra: jasny brzeg grzbietu i kolców na ciemnym tle
    CEL = Vector((0.50, -4.66, 1.70))                                                                # tu drut staje w poprzek paszczy
    KI = 25.0
    skok = dict(K4.SKOK, glowa=(8, 0, 0), kier=KI)
    P0, P1 = Vector((-1.35, -0.75, 0)), K4.celuj(W, skok, CEL)
    P2 = Vector((P1.x, P1.y - 0.05, 0))

    def wi(t):
        g = gl(t, 0.02, s0 - 0.04) * (1 - gl(t, s0 - 0.04, s0 + 0.03))
        na_ziemi = dict(K4.WARCZY, kor=(0, 0.25 * g, -0.45 - 0.55 * g), kor_rot=(4 + 6 * g, 0, 0), szyja=(10 - 14 * g, 0, 0), glowa=(-4, 0, 0), szczeka=0.24 + 0.04 * math.sin(t * 22))
        lec = gl(t, s0 - 0.02, s0 + 0.16)
        u = odc(t, s0, ud)
        p = K4.polacz(K4.na_cialo(na_ziemi), skok, lec)
        pos = P0.lerp(P1, u ** 0.85) + Vector((0, 0, 0.60 * math.sin(math.pi * min(1, u))))
        wis = gl(t, ud + 0.03, ud + 0.35)
        if wis > 0:                                                                                   # wisi na drucie, łapy przebierają w powietrzu
            f = math.sin(t * 13)
            zw = dict(skok, szczeka=0.72, glowa=(2, 0, 7 * math.sin(t * 5)), kor_rot=(-24, 0, 0), uszy=(8, 34), brwi=-1.6, oczy=dict(zamk=0.0, zrenica=0.12, moc=1.2, dol=0.08),
                      lapy=dict(pL=(0.46, -1.5 + 0.35 * f, -1.15), pP=(-0.46, -1.5 - 0.35 * f, -1.15), tL=(0.42, 1.7 - 0.3 * f, -1.75), tP=(-0.42, 1.7 + 0.3 * f, -1.75)), stopy=dict(pL=-10, pP=-10, tL=30, tP=30))
            p = K4.polacz(p, zw, wis)
        si = gl(t, sp, sp + 0.30)
        if si > 0:
            sd = K4.na_cialo(dict(K4.SIEDZI, uszy=(26, 30), brwi=-2.2, glowa=(20, -14 * gl(t, sp + 0.35, sp + 0.6), 9 * math.sin((t - sp) * 3.0)), oczy=dict(zamk=0.9 * imp(t, sp + 0.55, 0.18), zrenica=0.13, z=-0.05, moc=0.9, dol=0.06)))
            p = K4.polacz(p, sd, si)
            pos = pos.lerp(P2, wej(t, sp, sp + 0.26) if t < sp + 0.26 else 1.0)
        p["szczeka"] = p["szczeka"] * (1 - gl(t, p0 - 0.09, p0))
        if ud <= t < ud + 0.25:
            p["szczeka"] = max(0.55, p["szczeka"] - 0.2 * imp(t, ud, 0.22))
        p.update(poz=tuple(pos + Vector((0, 0.05 * math.exp(-(t - ud) / 0.08) * math.sin((t - ud) * 70) if t > ud else 0, 0))), kier=KI)
        return p
    wilk_w(W, N, wi)
    pt = K4.petla(W["B"]["glowa"], (0, -1.46, -0.02), 0.50, 0.46, 0.34, 3, 0.055)
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        K4.petla_klatka(pt, kl, 1 + 1.5 * (1 - gl(t, p0 - 0.17, p0)), t >= p0 - 0.17)
    wl = K4.wloczka(34, 0.030, 70)
    GR = CEL + Vector((0.56, -0.03, -0.17))                                                           # łapa z drutem: od strony kamery, tuż pod pyskiem

    def gb(t):
        we = gl(t, 0.0, s0 + 0.10)
        co = gl(t, p0 - 0.05, p0 + 0.30)
        q = 2 * math.pi * 2.5 * t
        rzut = imp(t, p0 - 0.42, 0.55)
        p = dict(poz=(*BG, 0), kier=180, tulow=(3 + 6 * we * (1 - co), -6 * we + 6 * co, 0), ogon=C.OGON)
        cel = Vector((1.34, -5.44, 1.36)).lerp(GR, we).lerp(Vector((1.30, -5.36, 1.18)), co)
        G.dlon_do(p, SB, "P", tuple(cel))
        p["biegunP"], p["biegunL"] = (-1.0, 0.2, -0.6), (1.0, 0.2, -0.6)
        p["siegL"] = (0.72 + 0.10 * rzut, -0.66 - 0.24 * rzut + 0.03 * math.sin(q), 0.40 + 0.45 * rzut + 0.03 * math.cos(q))
        p["glowa"] = (-2 + 5 * we * (1 - co), -4 * we, klucze(t, (0, 0), (ud + 0.2, 0), (ud + 0.5, 5), (sp, 5), (sp + 0.4, 0)))
        p["oczy"] = dict(zamk=1.0)
        p["uchoL"] = p["uchoP"] = (6, 4)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        we, co = gl(t, 0.0, s0 + 0.10), gl(t, p0 - 0.05, p0 + 0.30)
        drz = 0.03 * math.exp(-max(0, t - ud) / 0.10) * math.sin(t * 95) if t > ud else 0
        k = Vector((-0.55, 0.35, 0.75)).lerp(Vector((-0.94, 0.04 + drz, 0.30 + drz)), we).lerp(Vector((-0.30, 0.80, 0.22)), co)
        trzymaj(dr[0], K, "P", kl, k, 0)
        q = 2 * math.pi * 2.5 * t
        trzymaj(dr[1], K, "L", kl, (0.10 + 0.12 * math.sin(q), 0.55, 0.70 + 0.1 * math.cos(q)), 0)
        a = dr[1].matrix_basis @ Vector((0, 0, 0.62))
        nos_ = W_NOS[kl]
        e = gl(t, p0 - 0.40, p0 - 0.10)
        wloczka_klatka(wl, kl, nitka_miedzy(a, a.lerp(nos_, e) + Vector((0, 0, 0.55 * math.sin(math.pi * e))), 0.10 + 0.35 * e * (1 - gl(t, p0 - 0.1, p0)), 34, 0.10 * e, t * 9), t > p0 - 0.42)
    W_NOS = {}
    for kl in range(-15, N + 3):
        if kl < -2:
            W_NOS[kl] = Vector(CEL)
            continue
        bpy.context.scene.frame_set(kl)
        W_NOS[kl] = W["B"]["glowa"].matrix_world @ Vector((-0.42, -1.42, 0.05))
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.4, wiatr=0.6)
    iskry(N, ((ud, 0.05),), lambda t: CEL, 26, 1.9, 0.012, "FFF0C8")
    G.pyl(N, (sp + 0.24,), (P2.x - 0.9, P2.x + 0.9), (P2.y - 0.4, P2.y + 0.9), (0.02, 0.25), 26, 0.014, "8A8A90")
    bl = R.swiatlo("POINT", tuple(CEL + Vector((1.1, 0.8, 0.2))), moc=0, kolor="FFF0D0", rozm=0.2)
    G.swiatlo_klatki(bl, N, lambda t: 70 * imp(t, ud - 0.02, 0.14))

    def kam(t):
        s = klucze(t, (0, 0.60), (s0 - 0.02, 0.54), (ud, -0.10), (sp, -0.08), (sp + 0.5, 0.08))          # kamera idzie za skokiem
        z = klucze(t, (0, 1.40), (s0 - 0.02, 1.46), (ud, 1.80), (sp, 1.76), (sp + 0.5, 1.46))
        return dict(poz=(7.35 - 0.16 * t, 0.30 - 0.06 * t, 1.12 + 0.05 * t), cel=(-0.51 * s, -4.30 + 0.80 * s, z - 0.12), ogn=34.5 + 1.3 * t, przysl=2.0, ostrosc=klucze(t, (0, (-0.9, -2.0, 1.2)), (s0, (-0.9, -2.0, 1.2)), (ud, tuple(CEL))), reka=0.18)
    G.kamera(N, kam, ((ud, 0.040, 0.12), (p0, 0.020, 0.10)))


def u22(N, D):
    """Dwa wilki naraz spadają z góry po obu stronach babci: obrót i dwie pętle; kamera nisko za jej plecami."""
    sk, pe = [q - D for q in T["skok"][1:]], [q - D for q in T["petla"][1:]]
    ob0, ob1 = 0.42, 2.42
    arena(N, y0=-17.0)
    R.swiatlo("AREA", (0.3, -9.4, 0.7), (0.3, -4.0, 3.0), 110, "DCE8FF", 2.0).visible_camera = False   # od dołu, na plecy i włóczkę
    for x_, z_ in ((-2.5, 3.0), (3.2, 2.6)):                                                          # na pyski i brzuchy wilków
        R.swiatlo("AREA", (x_ * 1.25, -7.2, 0.9), (x_ * 0.75, -4.0, z_), 210, "DCE8FF", 0.9).visible_camera = False
    bb = bez_okularow(babcia(1.4))
    dr = druty(2, True)
    AK = [dict(z=Vector((-2.45, -1.88, 0)), cel=(-1.50, -3.95, 3.30), kier=26.0, zn=-1), dict(z=Vector((2.80, -1.80, 0)), cel=(2.18, -3.95, 2.80), kier=-26.0, zn=1)]
    lot_ = dict(K4.SKOK, kor_rot=(14, 0, 0), szyja=(4, 0, 0), glowa=(5, 0, 0), szczeka=0.85)
    for i, a in enumerate(AK):
        W = K4.wilk("wilk%d" % i, 1.3, ziarno=i + 1)
        s0, p0 = sk[i], pe[i]
        a["do"] = K4.celuj(W, dict(lot_, kier=a["kier"]), a["cel"])

        def wi(t, a=a, s0=s0, p0=p0, i=i):
            g = gl(t, s0 - 0.36, s0 - 0.03) * (1 - gl(t, s0 - 0.03, s0 + 0.04))
            przy = dict(K4.WARCZY, kor=(0, 0.25 * g, -0.45 - 0.55 * g), kor_rot=(4 + 6 * g, 0, 0), szyja=(10 - 14 * g, 0, 0), glowa=(-4, 0, 0), szczeka=0.30)
            s = max(0.0, t - s0)
            u = 0.84 * wyj(s, 0, 0.46) + 0.16 * odc(s, 0.18, p0 - s0)                                 # skok, a potem czas zwalnia: wiszą w powietrzu, gdy babcia się obraca
            f = math.sin(t * 7 + 2 * i)
            fly = dict(lot_, glowa=(5 + 3 * f, 0, 4 * f), szczeka=0.84 + 0.14 * f)
            p = K4.polacz(K4.na_cialo(przy), fly, gl(t, s0 - 0.02, s0 + 0.16))
            pos = a["z"].lerp(a["do"], u) + Vector((0, 0, 0.35 * math.sin(math.pi * min(1, u))))
            zl = gl(t, p0 - 0.02, p0 + 0.14)
            if zl > 0:                                                                                 # złapany: zdziwiony, przebiera łapami
                h = math.sin(t * 15 + i)
                zw = dict(fly, szczeka=0.10, glowa=(16, 0, 8 * math.sin(t * 6 + i)), kor_rot=(-4 + 5 * math.sin(t * 5), 0, 6 * math.sin(t * 4 + i)), uszy=(6, 34), brwi=-2.2, oczy=dict(zamk=0.0, zrenica=0.13, moc=1.0, dol=0.06),
                          lapy=dict(pL=(0.46, -1.0 + 0.4 * h, -1.75), pP=(-0.46, -1.0 - 0.4 * h, -1.75), tL=(0.42, 1.2 - 0.4 * h, -1.85), tP=(-0.42, 1.2 + 0.4 * h, -1.85)), stopy=dict(pL=0, pP=0, tL=0, tP=0))
                p = K4.polacz(p, zw, zl)
                pos = pos + Vector((0, -0.10 * math.exp(-(t - p0) / 0.2) * math.sin((t - p0) * 24), 0.05 * math.sin(t * 5 + i) * zl - 0.30 * gl(t, p0, p0 + 1.0)))
            p.update(poz=tuple(pos), kier=a["kier"])
            return p
        wilk_w(W, N, wi)
        pt = K4.petla(W["B"]["kor"], (0, -0.12, 0.02), 0.98, 0.94, 0.62, 4, 0.055, 72)
        a["p"] = {}
        for kl in range(-1, N + 3):
            t = (kl - 1) / KL
            K4.petla_klatka(pt, kl, 1 + 1.3 * (1 - gl(t, p0 - 0.30, p0)), t >= p0 - 0.30)
        for kl in range(-15, N + 3):
            if kl >= -2:
                bpy.context.scene.frame_set(kl)
                bpy.context.view_layer.update()
            a["p"][kl] = W["B"]["kor"].matrix_world @ Vector((-a["zn"] * 0.80, -0.2, -0.55))
        a["wl"] = K4.wloczka(34, 0.030, 70)
    wst = K4.wloczka(80, 0.030, 220)

    def gb(t):
        w = gl(t, 0.05, ob0 + 0.30)
        kon = gl(t, ob1 - 0.25, ob1 + 0.20)
        u = gl(t, ob0, ob1)
        o = 180 + 720 * u
        ob = imp(t, ob0, ob1 - ob0)
        p = dict(poz=(BG[0], BG[1], 0.05 * ob), kier=o, tulow=(2, 0, 3 * math.sin(rad(o)) * ob), ogon=C.OGON)
        a = Vector((1.32, -0.30, 1.05)).lerp(Vector((1.10, -0.62, 0.62)), kon)
        b = Vector((0.74, -0.66, 0.42)).lerp(a, w)
        p["siegL"], p["siegP"] = tuple(b), (-b.x, b.y, b.z)
        p["biegunL"], p["biegunP"] = (0.6, 0.6, -0.6), (-0.6, 0.6, -0.6)
        p["glowa"] = (2, -14 * ob, 0)
        p["oczy"] = dict(zamk=1.0)
        p["brwi"] = (0.0, 0.0, 6)
        p["usta"] = 0.02
        p["uchoL"] = p["uchoP"] = (10 + 14 * ob, 8)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        kon = []
        kn = gl(t, ob1 - 0.25, ob1 + 0.20)
        for d, s_, zn in zip(dr, "LP", (1, -1)):
            trzymaj(d, K, s_, kl, lok(K, Vector((zn * 0.30, 0.05, 0.95)).lerp(Vector((zn * 0.55, -0.45, 0.70)), kn)), 0)
            kon.append(d.matrix_basis @ Vector((0, 0, 1.0)))
        ob = imp(t, ob0, ob1 - ob0 + 0.4)
        sp = 1 + 0.17 * ob
        K["B"]["spodnica"].scale = (sp, sp, 1 - 0.05 * ob)
        K["B"]["spodnica"].keyframe_insert("scale", frame=kl)
        for a, i in zip(AK, (0, 1)):
            e = gl(t, pe[i] - 0.55, pe[i] - 0.12)
            st = min(kon, key=lambda q: (q - a["p"][kl]).length)                                       # nitka idzie z drutu, który jest bliżej tego wilka
            wloczka_klatka(a["wl"], kl, nitka_miedzy(st, st.lerp(a["p"][kl], e) + Vector((0, 0, 0.7 * math.sin(math.pi * e))), 0.30 * (1 - gl(t, pe[i] - 0.1, pe[i])), 34, 0.16 * e * (1 - gl(t, pe[i] - 0.1, pe[i] + 0.1)), t * 9), t > pe[i] - 0.55)
        fz = rad(180 + 720 * gl(t, ob0, ob1))
        roz = gl(t, ob0, ob0 + 0.7) * (1 - gl(t, pe[0] - 0.35, pe[0]))
        wloczka_klatka(wst, kl, lambda u: (BG[0] + (1.0 + 0.75 * u * roz) * math.sin(fz + 2.6 * 2 * math.pi * u * (0.2 + 0.8 * roz)), BG[1] - (1.0 + 0.75 * u * roz) * math.cos(fz + 2.6 * 2 * math.pi * u * (0.2 + 0.8 * roz)), 2.75 - 2.05 * u * (0.2 + 0.8 * roz) + 0.06 * math.sin(14 * u + t * 6)), roz > 0.02)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.3)
    G.kamera(N, lambda t: dict(poz=(0.32 - 0.06 * t, -12.3 + 0.24 * t, 0.92 + 0.04 * t), cel=(0.32, -4.0, 2.62 - 0.05 * t), ogn=28.5 + 0.5 * t, przysl=2.6, ostrosc=(0.3, -4.6, 2.2), reka=0.18), ((pe[0], 0.030, 0.10), (pe[1], 0.030, 0.10)))


def u23(N, D):
    """Z góry: babcia obiega całą trójkę, spirala się zaciska; wilki wodzą za nią głowami jak na meczu tenisa."""
    s0, fin = T["spirala"] - D, T["final"] - D
    SR = Vector((0.0, -4.4, 0))
    M = P.mat()
    P.plac(M, y0=-15, y1=6, x0=-8, x1=8)
    R.mgla((0, -4, 3), (20, 24, 6), 0.010, "A9BBDD", 0.4)
    R.swiat(NOC, 0.30)
    R.swiatlo("AREA", (5.0, 1.0, 7.0), tuple(SR + Vector((0, 0, 1))), 1150, CHLOD, 1.6)
    R.swiatlo("AREA", (-5.0, -9.0, 5.0), tuple(SR + Vector((0, 0, 1))), 460, "8FB2FF", 1.6)
    R.swiatlo("AREA", (-3.0, 0.8, 3.0), tuple(SR + Vector((0, 0, 1))), 260, FIOLET, 1.4)
    R.swiatlo("AREA", (0.6, -11.6, 7.4), tuple(SR + Vector((0, 0, 1.2))), 640, "D6E2FF", 2.4)          # od kamery: pyski patrzą w górę i mają być widoczne
    sci = lambda t: gl(t, s0 + 0.2, fin)
    OBR = 3.1
    kat = lambda t: -0.943 - 2 * math.pi * OBR * (0.10 * odc(t, 0, fin) + 0.90 * gl(t, -0.5, fin + 0.15))
    prom = lambda t: 2.85 - 0.30 * sci(t) + 0.95 * gl(t, fin - 0.42, fin + 0.02)                      # na końcu odchodzi krok i szarpie: spirala się zaciska
    WL = {i: K4.wilk("wilk%d" % (i + 1), 1.2, ziarno=i + 5) for i in (-1, 0, 1)}
    for i, w in WL.items():
        def wi(t, i=i):
            z, h = sci(t), math.sin(t * 9 + 2.1 * i)
            f = 1 - 0.65 * z
            th = kat(max(-0.4, t - 0.07))
            sm = gl(t, s0 - 0.1, s0 + 1.0)
            p = dict(K4.WARCZY, kor=(0.05 * h * f, 0, -0.28 - 0.10 * z), kor_rot=(-4, 4 * h * f, 3 * math.sin(t * 7 + i) * f), szyja=(-34, 14 * math.cos(th) * f, 0), glowa=(-14 + 8 * z, 36 * math.cos(th) * f - 6 * i * z, 7 * h * f),
                     szczeka=(0.20 + 0.16 * h) * (1 - z), uszy=(20 + 8 * sm, 10 + 22 * sm), brwi=0.6 - 3.0 * sm, oczy=dict(zamk=0.10 * z, dol=0.06, zrenica=0.04 + 0.08 * sm, moc=1.5))
            p.update(poz=tuple(SR + Vector((i * (1.42 - 0.42 * z), 0.10 * math.sin(t * 6 + i) * f, 0))), kier=0)
            return p
        wilk_w(w, N, wi)
    bb = bez_okularow(babcia(1.3))
    dr = druty(2, True)

    def gb(t):
        th = kat(t)
        v = (kat(t + 0.02) - kat(t - 0.02)) / 0.04
        pos = SR + Vector((prom(t) * math.cos(th), prom(t) * math.sin(th), 0.04 * abs(math.sin(t * 19))))
        d = Vector((math.sin(th), -math.cos(th), 0))                                                 # biega zawsze w tę samą stronę; znak prędkości przy v = 0 obracał ją o 180° w jednej klatce
        sz = min(1.0, abs(v) / 6.0)
        fi = gl(t, fin - 0.10, fin + 0.10)
        q = 2 * math.pi * 4.2 * t
        p = dict(poz=tuple(pos), kier=math.degrees(math.atan2(d.x, -d.y)), tulow=(6 + 10 * sz - 14 * fi, 14 * sz, -6 * sz), ogon=C.OGON)
        p["siegL"], p["siegP"] = (0.42 + 0.10 * fi, -0.86, 0.46 + 0.07 * math.sin(q)), (-0.42, -0.86, 0.46 + 0.07 * math.sin(q + 2))
        p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
        p["glowa"] = (-6, 10 * sz, 0)
        p["oczy"] = dict(zamk=1.0)
        return p
    pocz = {}

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        q = 2 * math.pi * 4.2 * t
        for d, s_, zn in zip(dr, "LP", (1, -1)):
            trzymaj(d, K, s_, kl, lok(K, (-zn * (0.42 + 0.12 * math.sin(q)), -0.55, 0.62)), 0)
        pocz[kl] = dr[0].matrix_basis @ Vector((0, 0, 0.35))
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.3)
    wl = K4.wloczka(190, 0.042, 560)

    def obrys(fi, lz):
        """Promień owalu wokół trzech tułowi w kierunku fi."""
        a, b, n = 1.42 - 0.42 * lz + 0.62 + 0.40 * (1 - lz), 1.22 + 0.60 * (1 - lz), 3.0
        c, s = abs(math.cos(fi)), abs(math.sin(fi))
        return ((c / a) ** n + (s / b) ** n) ** (-1 / n)
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        th, lz = kat(t), sci(t)
        ile = min(OBR, (kat(-0.6) - th) / (2 * math.pi))
        zan = 0.62 - 0.26 * lz                                                                       # ile obrotu potrzebuje nitka, żeby dojść od babci do wilków: widać spiralę, nie obręcz
        kr = []
        for i in range(190):
            zw_ = ile * i / 189
            fi = th + 2 * math.pi * zw_                                                              # od łapy babci wstecz, po śladzie jej biegu
            r0 = obrys(fi, min(1.0, lz + 0.25 * zw_ / OBR)) - 0.02 * zw_
            r = r0 + max(0.0, prom(t) - 0.45 - r0) * math.exp(-(zw_ / zan) ** 1.7)
            q = SR + Vector((r * math.cos(fi), r * math.sin(fi), 1.02 + 0.13 * zw_ + 0.05 * math.sin(3 * fi)))
            kr.append(q.lerp(pocz[kl], math.exp(-(zw_ / 0.07) ** 2)))
        wloczka_klatka(wl, kl, kr)
    G.pyl(N, (fin,), (-1.7, 1.7), (SR.y - 1.3, SR.y + 1.3), (0.05, 0.5), 40, 0.018, "8A8A90")
    G.kamera(N, lambda t: dict(poz=(0.0, SR.y - 4.5 + 0.10 * t, 10.3 - 0.30 * t), cel=(0, SR.y - 0.05, 0.9), ogn=34 + 1.2 * t, przysl=3.2, ostrosc=(0, SR.y - 0.6, 1.6), reka=0.12, przechyl=-6 + 4.0 * t), ((fin, 0.05, 0.12),))


# ------------------------------------------------------------------ 8. jeden sweter
def u8(N, D):
    """Kurz opada: trzy głowy w jednym swetrze. Patrzą po sobie, skomlą, środkowy kicha."""
    pl, sk, ki = T["plus99"] - D, T["skomle"] - D, T["kicha"] - D
    arena(N, y0=-13.0)
    R.swiatlo("AREA", (2.6, -8.6, 3.2), (0, -4.2, 1.5), 260, "FFE9D2", 1.5)                            # cieplejsze światło: czerwień swetra ma grać
    MI = (-0.05, -3.60, 0)

    def grupa(t):
        dr_ = 1 - gl(t, 0.40, 0.70)
        b = imp(t, pl - 0.02, 0.34)
        a = klucze(t, (ki - 0.34, 0.0), (ki - 0.05, 1.0), (ki + 0.05, -1.0), (ki + 0.35, 0.0))          # całe wspólne ciało idzie za kichnięciem
        return dict(poz=MI, kier=0, kor=(0.03 * math.sin(t * 52) * dr_, 0.10 * a, 0.03 * math.sin(t * 2.4) + 0.10 * b + 0.05 * a), kor_rot=(-3 * a, 0, 0), puls=(1 + 0.018 * b, 1 + 0.02 * b, 1 + 0.04 * b))

    def glowy(i, t):
        ot = 0.42 + 0.11 * (1, 0, 2)[i + 1]                                                           # środkowy otwiera oczy pierwszy
        zam = 1 - gl(t, ot, ot + 0.14)
        pa = gl(t, 0.72, 0.98) * (1 - gl(t, pl - 0.12, pl + 0.04))
        sm = gl(t, sk - 0.05, sk + 0.30)
        b = imp(t, pl - 0.02, 0.40)
        fl = gl(t, ki, ki + 0.06) * (1 - gl(t, ki + 0.45, ki + 0.80))
        w = dict(szyja=(-40, 0, 0), szczeka=0.0, uszy=(16 + 14 * zam, 26 + 10 * sm), brwi=-1.2 * (1 - sm) * (1 - zam) - 2.7 * sm + 0.3 * zam)
        if i == 0:
            nos = klucze(t, (ki - 0.34, 0.0), (ki - 0.05, -27.0), (ki + 0.05, 25.0), (ki + 0.35, 4.0), (ki + 0.6, 0.0))
            w["glowa"] = (37 + 30 * pa - 9 * b + 5 * sm + nos, 0, 8 * sm * (1 - gl(t, ki - 0.4, ki - 0.2)))
            w["szczeka"] = klucze(t, (ki - 0.34, 0.0), (ki - 0.06, 0.34), (ki + 0.03, 0.50), (ki + 0.16, 0.0))
            zk = klucze(t, (ki - 0.36, 0.0), (ki - 0.12, 0.8), (ki + 0.03, 1.0), (ki + 0.30, 1.0), (ki + 0.44, 0.0))
            w["uszy"] = (w["uszy"][0] + 26 * fl, w["uszy"][1])
        else:
            kt = 0.10 if i > 0 else 0.0                                                               # prawy spóźnia się o mgnienie
            pa_ = gl(t, 0.72 + kt, 1.00 + kt) * (1 - gl(t, pl - 0.12, pl + 0.04))
            w["glowa"] = (37 + 8 * pa_ - 7 * b + 4 * sm - 8 * fl, -i * 42 * pa_ + i * 24 * fl - i * 10 * gl(t, ki + 0.7, ki + 1.0), -i * 9 * sm)
            w["uszy"] = (w["uszy"][0] + 34 * fl, w["uszy"][1])
            zk = fl
        w["oczy"] = dict(zamk=max(zam, zk), zrenica=klucze(t, (0, 0.05), (ot + 0.2, 0.10), (pl, 0.09), (sk + 0.3, 0.135)), dol=0.06 + 0.10 * sm, x=-i * 0.02 * pa, z=0.02 * sm)
        return w
    trojka(N, grupa, glowy, 1.5)
    wl = K4.wloczka(46, 0.032, 110)                                                                 # nitka od ściągacza za kadr: tam stoi babcia
    kr = K4.krzywa([(1.18, -4.42, 0.92), (1.42, -4.72, 0.40), (1.62, -5.00, 0.05), (1.95, -5.55, 0.035), (2.05, -6.4, 0.035), (2.6, -8.2, 0.035)], 46)
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        wloczka_klatka(wl, kl, [(q[0] + 0.03 * math.sin(t * 2 + 4 * j / 46) * (j < 16), q[1], q[2]) for j, q in enumerate(kr)])
    G.pyl(N, (0.0, 0.12), (-1.9, 1.9), (-5.2, -3.0), (0.6, 2.8), 40, 0.013, "9A98A0")
    G.pyl(N, (ki + 0.02,), (-0.4, 0.3), (-5.2, -4.9), (1.2, 1.6), 12, 0.010, "C8CCD6")
    G.kamera(N, lambda t: dict(poz=(0.16 - 0.02 * t, -11.0 + 0.22 * t, 1.45), cel=(-0.04, -4.0, 1.50 + 0.02 * t), ogn=41 + 0.9 * t, przysl=2.0, ostrosc=(0, -4.9, 1.7), reka=0.15), ((ki + 0.03, 0.020, 0.10),))


# ------------------------------------------------------------------ 9. „They looked cold.”
def u9(N, D):
    ni, sy, bs = T["nitka"] - D, KNIT[0] - D, COLD[0] - D
    odwrot(N, 900, 420, 150)
    R.swiatlo("AREA", (0.6, -0.5, 0.4), (0.9, -3.4, 2.0), 34, "FF9A80", 1.2)                           # odblask czerwonego swetra
    bb, cr = para5(N, 1.5)
    dluzsze_lapy(bb, 1.32)
    wielkie_oczy(cr)
    Ok = K4.okulary()
    dr = druty(2, True)
    na, nb = K4.wloczka(30, 0.024, 60), K4.wloczka(40, 0.024, 90)

    def gra(t):
        mo = mow(t, D, KNIT)
        w = gl(t, sy + 0.40, sy + 0.78) * (1 - gl(t, bs + 1.05, bs + 1.45))                             # „knitted them” mówi do babci, na końcu patrzy prosto w widza
        p = dict(poz=(CP[0] + 0.08, CP[1], 0), kier=194, tulow=(4, 5 * w, 0), ogon=C.OGON_DOL)
        p["glowa"] = (klucze(t, (0, -11), (sy + 0.3, -11), (sy + 0.8, 4), (bs + 1.05, 4), (bs + 1.45, -3)) + 1.6 * mo, -4 + 29 * w, -3 + 6 * w)
        p["siegL"], p["siegP"] = (0.24, -0.58, 0.26), (-0.22, -0.60, 0.32)
        p["oczy"] = dict(zamk=0.0, x=0.045 * w, z=klucze(t, (0, -0.045), (sy + 0.4, -0.045), (sy + 0.8, 0.02), (bs + 1.1, 0.02), (bs + 1.4, 0.0)), zrenica=0.17)
        p["brwi"] = klucze(t, (0, (0.17, 0.17, -8)), (sy + 0.5, (0.17, 0.17, -8)), (sy + 0.9, (0.20, 0.09, -4)), (bs + 1.1, (0.20, 0.09, -4)), (bs + 1.4, (0.16, 0.16, -6)))
        p["usta"] = 0.12 + 0.70 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (20, 12)), (sy + 0.4, (12, 8)), (sy + 0.8, (0, 0)), (bs + 1.1, (0, 0)), (bs + 1.4, (16, 12)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.10, sy + 1.9, bs + 1.62), po=lambda kl, t, K: (bpy.context.view_layer.update(), okulary_na(K, Ok, kl)), zycie=0.5)

    def gb(t):
        mo = mow(t, D, COLD)
        gr = gl(t, bs + 1.04, ni - 0.05)                                                            # nitka idzie do pyszczka dopiero po zdaniu
        ug = imp(t, ni - 0.06, 0.22)
        op = gl(t, ni + 0.10, ni + 0.42)
        q = 2 * math.pi * 2.4 * t
        p = dict(poz=(*BO, 0), kier=180, tulow=(3, 0, 0), ogon=C.OGON)
        p["glowa"] = (klucze(t, (0, -9), (bs - 0.5, -9), (bs - 0.1, -3)) + 1.5 * mo - 4 * gr * (1 - op) + 7 * ug, klucze(t, (0, 0), (bs - 0.5, 0), (bs - 0.12, -15), (bs + 1.0, -15), (bs + 1.3, 0)), klucze(t, (0, 0), (bs - 0.1, 3), (bs + 1.3, 0)))
        dz = 1 - gl(t, bs - 0.6, bs - 0.3)                                                           # do pytania dalej dzierga
        p["siegL"] = (0.40, -0.88 + 0.03 * math.sin(q) * dz, 0.42 + 0.04 * math.cos(q) * dz)
        p["siegP"] = tuple(Vector((-0.42, -0.86 + 0.03 * math.sin(q + 2) * dz, 0.42 + 0.04 * math.cos(q + 2) * dz)).lerp(Vector((-0.36, -1.02, 1.05)), gr * (1 - op)))
        p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
        p["oczy"] = dict(zamk=max(klucze(t, (0, 0.44), (bs - 0.5, 0.44), (bs - 0.2, 0.30)), 0.95 * ug), dol=0.10, x=klucze(t, (0, 0.0), (bs - 0.3, 0.0), (bs - 0.1, -0.04), (bs + 1.0, -0.04), (bs + 1.2, 0.0)), z=-0.02, zrenica=0.09)
        p["brwi"] = (0.02, 0.02, 2)
        p["usta"] = 0.02 + 0.60 * mo + 0.30 * gl(t, ni - 0.22, ni - 0.10) * (1 - gl(t, ni - 0.05, ni)) + 0.0
        p["uchoL"] = p["uchoP"] = (6, 4)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        q = 2 * math.pi * 2.4 * t
        dz = 1 - gl(t, bs - 0.6, bs - 0.3)
        gr, op = gl(t, bs + 1.04, ni - 0.05), gl(t, ni + 0.10, ni + 0.42)
        trzymaj(dr[0], K, "L", kl, lok(K, (-0.66 + 0.10 * math.sin(q) * dz, -0.66, 0.30)), 0)          # nisko: czubki nie mogą wchodzić na twarz
        trzymaj(dr[1], K, "P", kl, lok(K, Vector((0.66 + 0.10 * math.sin(q + 2) * dz, -0.66, 0.30)).lerp(Vector((-0.30, -0.55, -0.75)), gl(t, bs + 0.90, bs + 1.16))), 0)
        a = dr[0].matrix_basis @ Vector((0, 0, 0.44))
        pap = dlon(K, "P", (0.0, -0.16, -0.24))
        us = K["B"]["glowa"].matrix_world @ Vector((0.02, -0.86, 0.30))
        m1 = pap.lerp(us, gr * (1 - gl(t, ni + 0.02, ni + 0.16)))
        wloczka_klatka(na, kl, nitka_miedzy(a, m1, 0.16 * (1 - 0.7 * gr), 30, 0.02, t * 3))
        spad = max(0.0, t - ni)
        b0 = m1 + Vector((0.0, 0.10 * min(1, spad * 4), -4.5 * spad * spad))
        kon = Vector((-0.55, -1.15, 0.25))
        wloczka_klatka(nb, kl, nitka_miedzy(b0, kon, 0.10 + 0.5 * min(0.6, spad), 40, 0.03, t * 3), b0.z > 0.3)
    G.graj(bb, gb, N, ziarno=5, mrug=(1.5,), po=pb, zycie=0.6, wiatr=0.7)
    G.kamera(N, lambda t: dict(poz=(0.90 + 0.03 * t, 2.95 - 0.16 * t, 2.12), cel=(0.97, -3.5, 2.02 + 0.02 * t), ogn=33.6 + 0.4 * t, przysl=1.8, ostrosc=klucze(t, (0, (1.5, -3.1, 2.1)), (bs - 0.4, (1.5, -3.1, 2.1)), (bs - 0.1, (0.1, -3.05, 2.4)), (bs + 1.2, (0.1, -3.05, 2.4)), (bs + 1.5, (1.5, -3.1, 2.1))), reka=0.13))


# ------------------------------------------------------------------ 10. fioletowe oko
def u10(N, D):
    """Oko wypełnia całą dziurę; na pierwszym planie ciemne plecy babci i mały Crycket."""
    ok = T["oko"] - D
    M = P.mat()
    W = O3.brama3(N, M, True, y0=-9.5, x=6.0, gora=8.0, mgla=0.018, swiat=0.20)
    for o in W["wneka"]:
        o.location.y += 1.4
    R.swiatlo("AREA", (4.8, -5.4, 6.4), (0, -0.8, 1.5), 330, CHLOD, 1.8)
    R.swiatlo("AREA", (-4.4, -3.4, 5.6), (0, -1.6, 1.4), 170, "8FB2FF", 1.6)
    R.swiatlo("AREA", (-2.9, -2.1, 1.5), (-0.93, 0.6, 0.6), 34, "E2D6FF", 0.7)
    E = K3.oko_w_dziurze(mat=K3._mat_oko_s("oko_s4", kol2=FIOLETOWE))
    E["oko"]["fiolet"] = 1.0
    E["sw"].data.color = F.hex_(FIOLET)[:3]
    st = OCZY1[0] - D

    def oko(t):
        o = gl(t, ok, ok + 0.15)
        m = O3._brew_mowy(t, D, OCZY1)
        dr_ = 1 + 0.10 * math.sin(t * 17) + 0.06 * szum(t, 3, 6)
        return dict(zamk=max(1 - 0.94 * o, 0.92 * imp(t, st + 1.42, 0.20)) + 0.05 * m, dol=0.05 + 0.05 * m, x=klucze(t, (0, 0.0), (st - 0.2, 0.0), (st + 0.05, -0.055), (st + 0.8, -0.055), (st + 1.0, 0.0), (st + 1.55, 0.0), (st + 1.8, 0.055)), z=-0.02,
                    zrenica=klucze(t, (ok, 0.12), (ok + 0.35, 0.030), (st + 1.5, 0.032), (st + 2.0, 0.020)) + 0.010 * m, moc=1.25 * o * dr_, brew=0.35 * m, gniew=0.75, przes=(0, 0.30 * (1 - o), 0.012 * math.sin(t * 40) * m), sila=70)
    for kl in range(-2, N + 3):
        K3.oko_d_klatka(E, kl, **oko((kl - 1) / KL))
    bb, cr = bez_okularow(babcia(0.9)), crycket(1.2)
    Ok = K4.okulary()
    dr = druty(2, True)
    bo = st + 2.10                                                                                   # „boy”

    def gra(t):
        c = gl(t, bo, bo + 0.40)
        p = dict(poz=(0.40 + 0.06 * c, -3.70 - 0.12 * c, 0), kier=196, tulow=(6 - 12 * c, 0, -3 * c), ogon=[(a + 12 * c, b) for a, b in C.OGON_DOL])
        p["glowa"] = (4 - 6 * c, 4, klucze(t, (0, 0), (st, 0), (st + 0.6, 7), (bo, 7), (bo + 0.4, -3)))
        p["siegL"], p["siegP"] = (0.24, -0.58, 0.26), (-0.22, -0.60, 0.32)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (4, 2)), (ok + 0.05, (4, 2)), (ok + 0.25, (26, 16)), (bo, (18, 10)), (bo + 0.25, (52, 24)))
        return p
    G.graj(cr, gra, N, ziarno=2, po=lambda kl, t, K: (bpy.context.view_layer.update(), okulary_na(K, Ok, kl)), zycie=0.6)

    def gb(t):
        p = dict(poz=(-2.12, -5.05, 0), kier=196, tulow=(4, 0, 0), ogon=C.OGON)
        p["glowa"] = (-4, klucze(t, (0, 0), (bo, 0), (bo + 0.5, -14)), 0)
        p["siegL"], p["siegP"] = (0.52, -0.72, 0.10), (-0.52, -0.72, 0.10)
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (ok, (6, 4)), (ok + 0.3, (22, 6)))
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        for d, s_, zn in zip(dr, "LP", (1, -1)):
            trzymaj(d, K, s_, kl, lok(K, (-zn * 0.30, -0.70, -0.45)), 0)                              # druty opuszczone: nie grozi mu
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.5, wiatr=0.6)
    G.kamera(N, lambda t: dict(poz=(-0.72, -8.8 + 0.26 * t, 1.36 - 0.02 * t), cel=(-0.72, 0.0, 0.84 - 0.02 * t), ogn=47 + 1.5 * t, przysl=1.6, ostrosc=(-0.93, 0.3, 0.6), reka=0.12), ((ok + 0.02, 0.020, 0.14),))


def u24(N, D):
    """Od strony dziury: babcia zasłania Crycketa łapą, a druty zostają na dole. „That is not him talking.”"""
    odwrot(N, 720, 330, 55)
    fi = R.swiatlo("AREA", (-0.7, -0.4, 0.6), (0.8, -3.6, 1.9), 0, FIOLET, 1.2)
    G.swiatlo_klatki(fi, N, lambda t: 165 * (1 + 0.12 * math.sin(t * 17) + 0.10 * szum(t, 4, 5)))
    bb, cr = para5(N, 1.6)
    wielkie_oczy(cr)
    Ok = K4.okulary()
    dr = druty(2, True)
    CR = (1.96, -4.02)
    st = NOTHIM[0] - D

    def gra(t):
        w = gl(t, 0.10, 0.45)
        p = dict(poz=(CR[0], CR[1] - 0.05 * w, 0), kier=196, tulow=(-2, 0, 4), ogon=C.OGON_DOL)
        p["glowa"] = (-5, klucze(t, (0, 4), (st + 0.4, 4), (st + 0.8, 26), (N / KL, 26)), -4)
        p["siegL"], p["siegP"] = (0.30, -0.66, 0.42), (-0.24, -0.60, 0.34)
        p["oczy"] = dict(zamk=0.0, x=klucze(t, (0, 0.03), (st + 0.4, 0.03), (st + 0.8, 0.045)), z=klucze(t, (0, -0.05), (st + 0.4, -0.05), (st + 0.8, 0.02)), zrenica=0.155)
        p["brwi"] = (0.13, 0.13, -16)
        p["usta"] = 0.14
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (48, 24)), (st + 0.6, (40, 20)), (st + 1.2, (20, 12)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(st + 0.62,), po=lambda kl, t, K: (bpy.context.view_layer.update(), okulary_na(K, Ok, kl)), zycie=0.6)

    def gb(t):
        mo = mow(t, D, NOTHIM)
        w = gl(t, 0.0, 0.34)
        p = dict(poz=(*BO, 0), kier=180, tulow=(4, -6 * w, 0), ogon=C.OGON)
        p["glowa"] = (-5 + 1.5 * mo, 6 * w, klucze(t, (0, 0), (st + 0.6, 0), (st + 1.0, -3)))
        G.dlon_do(p, SB, "P", (1.48, -3.16, 1.32), w, (-0.60, -0.66, 0.20))
        p["biegunP"] = (-0.8, 0.3, -0.7)
        p["siegL"] = (0.56, -0.66, 0.06)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.20), (st, 0.24), (st + 1.2, 0.34)), dol=0.12, x=0.0, z=-0.035, zrenica=0.065)
        p["brwi"] = (-0.07, -0.07, 17)
        p["usta"] = 0.02 + 0.58 * mo
        p["uchoL"] = p["uchoP"] = (20, 6)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        for d, v in zip(dr, ((-0.20, -0.75, -0.50), (0.05, -0.72, -0.55))):
            trzymaj(d, K, "L", kl, lok(K, v), 0)
    G.graj(bb, gb, N, ziarno=5, mrug=(st + 1.65,), po=pb, zycie=0.6, wiatr=0.6)
    G.kamera(N, lambda t: dict(poz=(0.62 + 0.02 * t, 1.55 - 0.16 * t, 1.12), cel=(0.95 - 0.04 * t, -3.6, 1.90 + 0.02 * t), ogn=30.6 + 1.2 * t, przysl=1.4, ostrosc=(0.12, -3.05, 2.35), reka=0.14))


# ------------------------------------------------------------------ 11. „Sit, Mittens.”
def u11(N, D):
    """Babcia pstryka; sweter w trzech podskokach cofa się i siada w samej dziurze jak korek. Merdają ogony."""
    ps, ko, og = T["pstryk"] - D, T["korek"] - D, [q - D for q in T["ogon"]]
    M, W = arena(N)
    G.swiatlo_klatki(W["fio"], N, lambda t: 330 * (1 - gl(t, ko - 0.09, ko + 0.03)))
    R.swiatlo("AREA", (2.8, -7.2, 3.6), (-0.8, -2.0, 1.2), 240, "FFE9D2", 1.4)
    A0, A1 = Vector((-0.32, -3.05, 0)), Vector((-0.93, -1.42, 0))
    HO = (ps + 0.80, ps + 1.08, ps + 1.36)                                                          # ruszają dopiero, gdy padnie imię

    def grupa(t):
        k = sum(gl(t, h, h + 0.24) for h in HO) / 3
        z = sum(0.17 * math.sin(math.pi * odc(t, h, h + 0.24)) for h in HO)
        si = gl(t, ko - 0.17, ko)
        o = math.exp(-max(0, t - ko) / 0.12) * math.sin((t - ko) * 38) * 0.05 if t > ko else 0
        return dict(poz=tuple(A0.lerp(A1, k) + Vector((0, 0, z))), kier=0, kor=(0, 0.35 * si, -0.60 * si + o), kor_rot=(-33 * si, 0, 0), puls=(1 + 0.6 * o, 1, 1 - o))

    IM = SIT[0] + SIT[1][1][0] - D                                                                  # „Mittens”: środkowy wilk przekrzywia głowę

    def glowy(i, t):
        cz = gl(t, ps + 0.02 + 0.05 * abs(i), ps + 0.14 + 0.05 * abs(i))                              # na pstryknięcie uszy w górę; środkowy pierwszy
        si = gl(t, ko - 0.17, ko)
        ra = gl(t, ko + 0.12, ko + 0.45)
        hop = sum(imp(t, h, 0.30) for h in HO)
        w = dict(u=si, uszy=(16 - 22 * cz + 20 * hop, 26 - 24 * cz + 6 * ra), brwi=-2.7 + 2.0 * cz * (1 - ra), szczeka=0.24 * ra, jezyk=0.5 * ra)
        sch = 37 + 7 * si                                                                            # głowa zostaje w poziomie, gdy tułów siada
        w["glowa"] = (sch - 8 * cz + 6 * hop, klucze(t, (0, -i * 26), (ps, -i * 26), (ps + 0.14, i * 4)), (klucze(t, (IM, 0), (IM + 0.13, 13), (HO[0] + 0.05, 13), (HO[1], 4)) if i == 0 else 0) + i * 4 * ra)
        w["szyja"] = (-40 + 26 * si, 0, 0)
        w["oczy"] = dict(zamk=0.22 * ra, zrenica=0.12, dol=0.06 + 0.46 * ra, z=0.02)
        mer = sum(imp(t, h - 0.12, 0.24) for h in og)
        b = -i * (84 - 26 * mer) * si                                                                # boczne ogony leżą na zewnątrz swetra, środkowy idzie w dziurę
        w["ogon"] = [(-46 + 78 * si, b if i else 0), (10 - 6 * si, -i * 8 * mer), (10 - 8 * si, -i * 10 * mer), (10 - 8 * si, -i * 10 * mer)]
        return w
    trojka(N, grupa, glowy, 1.2)
    bb = bez_okularow(babcia(1.3))
    BB = (-1.42, -6.95)                                                                              # od początku widać trzy pyski

    def gb(t):
        r = gl(t, 0.0, ps - 0.10)
        cy = gl(t, ps, ps + 0.05)
        op = gl(t, ko + 0.35, ko + 0.95)
        p = dict(poz=(*BB, 0), kier=183, tulow=(2, -5 * r, 0), ogon=C.OGON)
        G.dlon_do(p, SB, "P", tuple(Vector((-0.56, -6.20, 1.30)).lerp(Vector((-0.38, -6.38, 2.54 - 0.05 * cy)), r).lerp(Vector((-0.52, -6.25, 1.40)), op)))
        p["biegunP"] = (-0.9, 0.2, -0.6)
        p["dlonP"] = (-26 * r + 46 * cy * (1 - op), 0, 0)
        p["siegL"] = (0.60, -0.62, 0.20)
        p["glowa"] = (klucze(t, (0, -4), (ps, -4), (ps + 0.1, 0), (ko, -6)), 4, klucze(t, (0, 0), (ko, 0), (ko + 0.4, -5)))
        p["uchoL"] = p["uchoP"] = (6, 4)
        return p
    G.graj(bb, gb, N, ziarno=5, zycie=0.5, wiatr=0.6)
    G.pyl(N, (ko,), (-2.2, 0.4), (-2.3, -0.6), (0.02, 0.35), 40, 0.015, "8A8A90")
    G.pyl(N, og, (-2.6, 0.7), (-0.9, -0.5), (0.02, 0.10), 8, 0.012, "8A8A90")
    G.kamera(N, lambda t: dict(poz=(1.95 - 0.05 * t, -11.2 + 0.26 * t, 1.95 - 0.03 * t), cel=(-1.72 + 0.08 * gl(t, ko - 0.2, ko + 0.8), -2.2, 1.46 - 0.10 * gl(t, ko - 0.3, ko + 0.3)), ogn=33 + 1.2 * t, przysl=2.0, ostrosc=klucze(t, (0, (-0.6, -4.2, 1.6)), (ps + 0.4, (-0.6, -4.2, 1.6)), (ko, (-0.93, -2.4, 1.4))), reka=0.16), ((ko, 0.030, 0.12),))


# ------------------------------------------------------------------ 12–18. izba babci
SKR = Vector((-0.42, 0.45, 0))                                                                      # skrzynia wyciągnięta na środek izby
SKR0 = Vector((-2.78, 0.45, 0))                                                                     # i pod łóżkiem
KLUCZ = SKR + Vector((0, -0.572, 0.39))                                                             # dziurka od klucza
PC, PB = (-0.95, -1.75), (0.75, -1.75)                                                              # Crycket i babcia przed skrzynią


def izba4(N, ogien=330, chlod=190, cieplo=190, twarze=70, swiat=0.32, x=0.0, portret=True, lozko=True):
    """Izba babci nocą: łóżko po lewej (na klockach, pod nim mieszka skrzynia), kominek po prawej, między nimi portret taty."""
    M = Z.mat()
    Z.izba(M, x=4.8, y0=-9.6, h=5.4)
    pl, sw = Z.kominek(M, 2.75)
    for m_ in bpy.data.materials:                                                                    # płomień w tle ma być złoty, nie biała plama
        if m_.name.startswith("plomien"):
            for w_ in m_.node_tree.nodes:
                if w_.type == "EMISSION":
                    w_.inputs["Strength"].default_value *= 0.35
    Z.migotaj(pl, sw, 0, N, ogien, 1.0)
    if portret:
        Z.portret(M, (-0.75, 3.30, 4.02), (0, 0, 0), 1.0, os.path.join(O2.MEDIA, "portret_taty.png"))
    if lozko:
        Z.lozko(M, (-2.95, 1.35, 0.42), 0)
        for o in list(bpy.data.objects):                                                            # nikt w nim teraz nie leży: kołdra bez garbu
            if o.name.startswith("koldra"):
                for v in o.data.vertices:
                    if v.co.z > 1.05:
                        v.co.z = 1.05 + (v.co.z - 1.05) * 0.14
            elif o.name.startswith("rabek"):
                for v in o.data.vertices:
                    v.co.z -= 0.38 * math.exp(-(v.co.x / 0.55) ** 4)
        for a in (-4.17, -1.73):
            for b in (-0.40, 3.32):
                F.obiekt("klocL", F.siatka("klocL", *F.klocek(0.32, 0.32, 0.42, 0.02, 2), M["mebel"]), None, (a, b, 0.21))
    R.swiat("101728", swiat)
    sws = [R.swiatlo("AREA", (-3.9 + x, -4.8, 4.0), (-0.6 + x, -1.4, 1.7), chlod, CHLOD, 1.6), R.swiatlo("AREA", (3.9 + x, -4.0, 2.6), (0.2 + x, -1.5, 1.9), cieplo, "FFB878", 1.3),
           R.swiatlo("AREA", (0.1 + x, -6.6, 1.4), (-0.1 + x, -1.6, 1.9), twarze, "FFC088", 0.9), R.swiatlo("AREA", (2.3, 2.3, 3.6), (0.5 + x, -1.4, 2.4), 95, "FF9A50", 0.8),
           R.swiatlo("AREA", (-2.4, 1.7, 4.3), (-0.9 + x, -1.6, 1.9), 60, CHLOD, 0.9)]
    for s in sws:
        s.visible_camera = False
    R.mgla((0, -2.5, 2.7), (9.4, 12, 5.3), 0.009, "FFD8B0", 0.3)
    return M


def ucho_skrzyni(kl_poz):
    return Vector(kl_poz) + Vector((1.03, 0, 0.24))


def u12(N, D):
    """Jedno pociągnięcie za włóczkę i ciężka skrzynia sama wyjeżdża spod łóżka. „Grandma… who ARE you?”"""
    s0, wh = T["skrzynia"] - D, WHO[0] - D
    M = izba4(N)
    S = K4.skrzynia4(M)
    bb, cr = babcia(1.3), crycket(1.3)
    dr = druty(2, True)
    wl = K4.wloczka(44, 0.032, 110)
    pe = F.pusty("petla_ucha")
    vv, ff = F.rura([(0.11 * math.cos(a), 0.075 * math.sin(a), 0.05 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40)], 0.032, 8)
    F.obiekt("petla_u", F.siatka("petla_u", vv, ff, K4.m_wloczka()), pe)
    jazda = lambda t: wyj(t, s0 + 0.02, s0 + 1.12)                                                  # szarpnięcie, potem trze o deski i staje
    ruch = lambda t: gl(t, s0, s0 + 0.10) * (1 - gl(t, s0 + 0.75, s0 + 1.12))

    def sk(t):
        r = ruch(t)
        return SKR0.lerp(SKR, jazda(t)) + Vector((0, 0.012 * math.sin(t * 31) * r, 0.010 * abs(math.sin(t * 43)) * r))
    for kl in range(-15, N + 3):
        t = (kl - 1) / KL
        S["root"].location = sk(t)
        S["root"].rotation_quaternion = Q(O, 1.6 * math.sin(t * 19) * ruch(t))
        F.nagraj(S["root"], kl)
        K4.wieko_klatka(S, kl, 1.4 * abs(math.sin(t * 37)) * ruch(t))
        pe.location = ucho_skrzyni(sk(t))
        F.nagraj(pe, kl, rot=False)
    GB, GC = (1.75, -0.15), (-0.95, -1.12)

    def gb(t):
        sz = gl(t, s0 - 0.05, s0 + 0.13)                                                             # szarpie prawą łapą
        op = gl(t, s0 + 1.15, s0 + 1.75)
        ku = gl(t, s0 + 0.75, s0 + 1.20)
        p = dict(poz=(*GB, 0), kier=-75 + 14 * ku, tulow=(6 - 13 * sz * (1 - op) + 3 * op, 14 * sz * (1 - op) - 6 * (1 - sz), 0), ogon=C.OGON)
        a, b = Vector((0.80, -0.02, 1.12)), Vector((1.20, -0.24, 1.60))
        cel = a.lerp(b, sz)
        G.dlon_do(p, SB, "P", tuple(cel), 1 - 0.8 * op, (-0.62, -0.60, 0.24))
        p["biegunP"] = (-0.8, 0.7, -0.4)
        p["siegL"] = (0.62, -0.62, 0.24)
        p["biegunL"] = (1.0, 0.1, -0.6)
        g = klucze(t, (0, (-6, -24, 0)), (s0 + 0.55, (-9, -20, 0)), (s0 + 1.10, (-6, -4, 0)), (wh + 0.9, (-5, -4, 0)), (wh + 1.5, (-3, 2, 5)))
        p["glowa"] = g
        p["oczy"] = dict(zamk=0.24, dol=0.08, x=klucze(t, (0, -0.05), (s0 + 0.9, -0.03), (s0 + 1.3, 0.0)), z=-0.03, zrenica=0.09)
        p["brwi"] = klucze(t, (0, (-0.02, -0.02, 8)), (wh + 1.1, (-0.02, -0.02, 8)), (wh + 1.5, (0.03, 0.03, 2)))
        p["usta"] = 0.02
        p["uchoL"] = p["uchoP"] = (8, 5)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        for d, v in zip(dr, ((-0.18, -0.72, -0.35), (0.06, -0.70, -0.42))):                           # oba druty w lewej łapie, opuszczone
            trzymaj(d, K, "L", kl, lok(K, v), 0)
        u = ucho_skrzyni(sk(t))
        pa = dlon(K, "P", (0.0, -0.05, -0.22))
        lu = gl(t, s0 + 0.10, s0 + 0.55)                                                             # po szarpnięciu włóczka luźna
        pk = nitka_miedzy(pa, u, 0.02 + 0.55 * lu, 44, 0.10 * lu * (1 - gl(t, s0 + 0.9, s0 + 1.6)), t * 8)
        wloczka_klatka(wl, kl, [Vector((q.x, q.y, max(q.z, 0.035))) for q in map(Vector, pk)])
    G.graj(bb, gb, N, ziarno=5, mrug=(1.05, 2.55), po=pb, zycie=0.6)

    def gra(t):
        mo = mow(t, D, WHO)
        st = gl(t, s0 + 0.10, s0 + 0.28) * (1 - gl(t, s0 + 0.95, s0 + 1.25))                          # odskakuje, gdy skrzynia przelatuje obok
        ba = gl(t, wh - 0.20, wh + 0.12)
        p = dict(poz=(GC[0] - 0.10 * st, GC[1] - 0.10 * st, 0.05 * imp(t, s0 + 0.10, 0.26) + 0.035 * imp(t, s0 + 0.97, 0.28)), kier=60 + 14 * ba, tulow=(3 - 11 * st + 4 * ba, 0, 3 * st), ogon=C.OGON_DOL)
        p["glowa"] = klucze(t, (0, (-8, 52, 0)), (s0 + 0.20, (-6, 44, 0)), (s0 + 0.95, (-15, 52, 0)), (wh - 0.22, (-15, 50, 0)), (wh + 0.12, (9, 14, 0)), (wh + 1.0, (9, 14, 0)), (wh + 1.35, (11, 14, 8)))
        p["glowa"] = (p["glowa"][0] + 1.5 * mo, p["glowa"][1], p["glowa"][2])
        p["siegL"], p["siegP"] = (0.36 + 0.14 * st, -0.58, 0.26 + 0.34 * st), (-0.36 - 0.14 * st, -0.56, 0.26 + 0.34 * st)
        p["oczy"] = dict(zamk=0.0, x=klucze(t, (0, 0.03), (wh - 0.2, 0.03), (wh + 0.1, 0.0)), z=0.0, zrenica=klucze(t, (s0, 0.13), (s0 + 0.2, 0.07), (wh, 0.10), (wh + 0.9, 0.15)))
        p["brwi"] = klucze(t, (s0, (0.05, 0.05, -4)), (s0 + 0.2, (0.18, 0.18, -10)), (wh + 0.7, (0.10, 0.10, -8)), (wh + 1.1, (0.20, 0.14, -14)))
        p["usta"] = max(0.72 * mo, 0.30 * st)
        p["uchoL"] = p["uchoP"] = klucze(t, (s0, (4, 2)), (s0 + 0.2, (40, 20)), (wh - 0.1, (10, 6)), (wh + 0.4, (0, 0)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.30, 2.75), zycie=0.5)
    for i in range(5):
        G.pyl(N, (s0 + 0.10 + 0.16 * i,), (-2.6 + 0.42 * i, -1.7 + 0.42 * i), (-0.1, 0.95), (0.03, 0.12), 12, 0.012, "B09A80")
    G.pyl(N, (s0 + 0.04,), (-2.0, -1.5), (0.0, 0.9), (0.2, 0.7), 16, 0.012, "A89A88")
    def kam(t):                                                                                      # zza boku babci: widać dziurę pod łóżkiem i twarz Crycketa
        w = gl(t, s0 + 0.75, wh + 0.35)
        return dict(poz=(3.20 - 0.07 * t, -3.60 + 0.04 * t, 1.45 + 0.05 * w), cel=tuple(Vector((-0.95, 0.65, 1.08)).lerp(Vector((-1.15, -0.60, 1.52)), w)), ogn=27.5 + 6.5 * w + 0.3 * t, przysl=1.6,
                    ostrosc=klucze(t, (0, (-1.4, 0.2, 0.7)), (s0 + 0.7, (-0.6, 0.2, 0.6)), (wh - 0.05, (-0.75, -1.45, 1.7))), reka=0.16)
    G.kamera(N, kam, ((s0 + 0.03, 0.020, 0.16), (s0 + 1.10, 0.014, 0.10)))


def u28(N, D):
    """Wstawka: drut wchodzi w dziurkę od klucza, obrót, klik."""
    za = T["zamek"] - D
    M = izba4(N, x=0.3, portret=False, lozko=False)
    S = K4.skrzynia4(M)
    S["root"].location = SKR
    bb = babcia(1.5)
    dr = druty(1, False)[0]
    kr = Vector((0.55, -0.45, 0.70)).normalized()
    R.swiatlo("AREA", (0.9, -2.6, 1.7), tuple(KLUCZ), 26, "FFD9A8", 0.6)
    R.swiatlo("AREA", (-1.9, -1.9, 1.2), tuple(KLUCZ), 9, CHLOD, 0.6)

    def dl(t):
        return 1.17 + 0.17 * (1 - gl(t, 0.02, 0.24)) - 0.11 * gl(t, 0.20, 0.34) + 0.012 * imp(t, za - 0.02, 0.10)

    def kier(t):
        a = 0.05 * math.sin((t - 0.34) * 21) * gl(t, 0.30, 0.38) * (1 - gl(t, za - 0.10, za - 0.04)) + 0.16 * gl(t, za - 0.11, za + 0.05)      # szuka zapadki, potem przekręca
        return (kr + Vector((0.6 * a, 0.2 * a, -0.7 * a))).normalized()

    def gb(t):
        p = dict(poz=(0.98, -1.12, 0), kier=-84, tulow=(12, 0, 0), ogon=C.OGON)
        G.dlon_do(p, SB, "P", tuple(KLUCZ + kier(t) * dl(t) + Vector((0, 0, 0.19))))
        p["biegunP"] = (-0.9, 0.3, 0.1)
        p["dlonP"] = (22 * gl(t, za - 0.11, za + 0.05), 0, 0)
        p["glowa"] = (-14, 0, 0)
        p["siegL"] = (0.6, -0.4, 0.1)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        g = dlon(K, "P")
        c = KLUCZ + kier(t) * (dl(t) - 1.17)
        dr.location = c + (g - c).normalized() * 1.17                                                # czubek dokładnie tam, gdzie ma być; chwyt w łapie
        dr.rotation_quaternion = Vector(O).rotation_difference((c - g).normalized())
        F.nagraj(dr, kl)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.1)
    s0 = S["skobel"].location.copy()
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        u = F.back(t, za, za + 0.14, 3.0) if t >= za else 0.0
        S["skobel"].location = s0 + Vector((0, -0.045 * u, 0.055 * u))
        S["skobel"].rotation_quaternion = Q(X, -34 * u)
        F.nagraj(S["skobel"], kl)
        K4.wieko_klatka(S, kl, 2.2 * F.back(t, za + 0.02, za + 0.20, 2.0) if t > za + 0.02 else 0)
    G.pyl(N, (za + 0.01,), (KLUCZ.x - 0.3, KLUCZ.x + 0.3), (KLUCZ.y - 0.02, KLUCZ.y + 0.02), (0.50, 0.56), 18, 0.007, "B8A48C")
    G.kamera(N, lambda t: dict(poz=(-0.74 + 0.05 * t, -2.62 + 0.16 * t, 1.00), cel=(KLUCZ.x + 0.13, KLUCZ.y, 0.56), ogn=45 + 3 * t, przysl=1.8, ostrosc=tuple(KLUCZ + Vector((0.02, -0.03, 0.03))), reka=0.10), ((za, 0.010, 0.07),))


def blysk(N, t0, poz, sk=0.20, dl=0.55, kolor="FFF2C8"):
    """Czteroramienna gwiazdka odblasku, zawsze twarzą do kamery."""
    k = F.pusty("blysk", None, tuple(poz))
    m = F.m_swiatlo("blysk" + kolor, kolor, 30)
    for w, h in ((1.0, 0.028), (0.028, 1.0), (0.42, 0.020), (0.020, 0.42)):
        o = F.obiekt("blysk", F.siatka("blysk", *F.superel((w * sk, 0.002, h * sk), 1.2, 10), m), k, (0, 0, 0), (0, 45 if max(w, h) < 0.5 else 0, 0))
        o.visible_shadow = False
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        bpy.context.scene.frame_set(max(1, min(N, kl)))
        bpy.context.view_layer.update()
        ka = bpy.context.scene.camera
        k.rotation_quaternion = (ka.matrix_world.to_quaternion() @ Q(X, 90) @ Q(Y, 60 * (t - t0))) if ka else Q(X, 0)
        k.scale = (max(0.0001, imp(t, t0 - 0.10, dl)),) * 3
        F.nagraj(k, kl, loc=False, sk=True)
    return k


def otwarta(M, N, kat=104, **k):
    S = K4.skrzynia4(M, **k)
    S["root"].location = SKR
    K4.wieko_klatka(S, 0, kat)
    S["skobel"].rotation_quaternion = Q(X, -34)
    return S


def u13(N, D):
    """Wieko w górę: łatki z kołdry Crycketa, dwa puste miejsca po drutach i medal LV. 99."""
    wi, me = T["wieko"] - D, T["medal"] - D
    M = izba4(N, x=0.3, twarze=40, portret=False)
    S = K4.skrzynia4(M)
    S["root"].location = SKR
    bb = bez_okularow(babcia(1.2))
    for o in [bb["B"]["glowa"]] + list(bb["B"]["glowa"].children_recursive):                          # wkładka: w kadrze sama łapa
        o.hide_render = True
    dluzsze_lapy(bb, 1.25)
    zl = R.swiatlo("AREA", (0.9, -1.9, 2.4), tuple(SKR + Vector((-0.2, 0, 0.4))), 0, "FFD59A", 0.8)
    zl.visible_camera = False
    G.swiatlo_klatki(zl, N, lambda t: 22 + 58 * gl(t, wi + 0.25, wi + 1.0))
    zm = R.swiatlo("AREA", tuple(SKR + Vector((-0.30, 0.10, 2.35))), tuple(SKR + Vector((-0.22, 0, 0.5))), 0, "FFE2B0", 1.3)    # odbija się w złocie medalu
    zm.visible_camera = False
    G.swiatlo_klatki(zm, N, lambda t: 13 * gl(t, wi + 0.45, wi + 1.0))
    kat = lambda t: 2.2 + 101.8 * (0.60 * gl(t, wi - 0.02, wi + 0.62) + 0.40 * odc(t, wi + 0.50, wi + 0.90) ** 2) - 7.0 * abs(math.sin(max(0, t - wi - 0.90) * 13)) * math.exp(-max(0, t - wi - 0.90) / 0.10) * (t > wi + 0.90)
    for kl in range(-15, N + 3):
        K4.wieko_klatka(S, kl, max(2.2, kat((kl - 1) / KL)))
    s0 = S["skobel"].location.copy()
    S["skobel"].location, S["skobel"].rotation_quaternion = s0 + Vector((0, -0.045, 0.055)), Q(X, -34)

    def krawedz(t):
        a = rad(min(62.0, max(2.2, kat(t))))
        z = SKR + Vector((0.55, 0.525, 0.53))                                                        # zawias
        return z + Vector((0, -1.10 * math.cos(a) + 0.05 * math.sin(a), 1.10 * math.sin(a) + 0.02))

    def gb(t):
        od = gl(t, wi + 0.56, wi + 1.05)
        p = dict(poz=(1.18, -0.50, 0), kier=-88, tulow=(22 - 14 * od, 0, 0), ogon=C.OGON, glowa=(-16, 0, 0))
        G.dlon_do(p, SB, "P", tuple(krawedz(t) + Vector((0.06, -0.06, 0.14)) * (1 - od) + Vector((0.55, -0.25, 0.10)) * od))
        p["biegunP"] = (-0.8, 0.5, 0.3)
        p["siegL"] = (0.6, -0.4, 0.1)
        return p
    G.graj(bb, gb, N, ziarno=5, zycie=0.2)
    G.pyl(N, (wi + 0.10,), (SKR.x - 0.9, SKR.x + 0.9), (-0.15, 0.1), (0.6, 0.9), 30, 0.008, "C8B49A", 5.0)
    G.kamera(N, lambda t: dict(poz=(-0.30 - 0.05 * t, -1.98 + 0.10 * t, 2.62 - 0.10 * t), cel=(-0.44 - 0.03 * t - 0.15 * gl(t, wi + 0.6, wi + 1.7), 0.44, 0.60 - 0.03 * t), ogn=35 + 2.0 * t + 11 * gl(t, wi + 0.6, wi + 1.8), przysl=2.4, ostrosc=tuple(SKR + Vector((-0.22, -0.05, 0.50))), reka=0.12), ((wi + 0.90, 0.014, 0.10),))
    blysk(N, me, SKR + Vector((-0.04, 0.05, 0.68)), 0.17)


def u25(N, D):
    """„I trained the greatest hero in the kingdom.” — powolny najazd na portret, światło rośnie jak w hymnie."""
    ak = T["akord"] - D
    M = izba4(N, twarze=0, x=0.3, lozko=False)
    s = R.swiatlo("AREA", (0.3, 0.4, 5.0), (-0.75, 3.3, 4.0), 0, "FFE2A8", 0.7)
    s.visible_camera = False
    G.swiatlo_klatki(s, N, lambda t: (10 + 95 * gl(t, 0.2, ak)) * (1 - 0.75 * gl(t, ak + 0.62, ak + 0.80)))    # przy potknięciu muzyki światło też siada
    zl = R.swiatlo("AREA", (-2.6, 1.2, 3.2), (-0.75, 3.3, 4.0), 22, "FFB870", 0.8)
    zl.visible_camera = False
    G.pyl(N, (-1.5, -0.6, 0.3), (-1.8, 0.4), (1.2, 2.6), (4.2, 5.6), 26, 0.007, "FFE6B0", 0.25)
    G.kamera(N, lambda t: dict(poz=(-0.52 - 0.04 * t, -1.30 + 0.42 * gl(t, -0.4, N / KL + 0.4) * 2.0, 2.55 + 0.16 * t), cel=(-0.75, 3.3, 3.98 + 0.02 * t), ogn=44 + 2.0 * t, przysl=1.8, ostrosc=(-0.75, 3.2, 4.0), reka=0.10))


def u26(N, D):
    """Widziani od portretu: oboje patrzą w górę. „The MILKMAN?!”"""
    mi = T["milkman"] - D
    M = izba4(N, twarze=0, portret=False, lozko=False, cieplo=120)
    otwarta(M, N)
    F.obiekt("sc_p", F.siatka("sc_p", *F.klocek(10, 0.3, 5.6, 0.02, 1), M["sciana"]), None, (0, -7.6, 2.7))
    for x in (-3.0, 0.4, 3.6):
        F.obiekt("slup", F.siatka("slupP", *F.klocek(0.30, 0.22, 5.4, 0.04, 2), M["belka"]), None, (x, -7.42, 2.7))
    Z.okno(M, (-1.35, -7.36, 2.75), 180, 1.7, 2.0, False)
    F.obiekt("noc_o", F.siatka("noc_o", *F.klocek(1.7, 0.02, 2.0, 0.005, 1), F.m_swiatlo("noc_o", "2C4F9C", 0.7)), None, (-1.35, -7.42, 2.75))
    k = R.swiatlo("AREA", (0.4, 2.7, 4.4), (-0.4, -1.0, 1.9), 210, "FFCB94", 1.2)
    k.visible_camera = False
    ks = R.swiatlo("AREA", (-2.2, -5.0, 4.6), (-0.4, -1.0, 2.0), 260, CHLOD, 1.4)
    ks.visible_camera = False
    bb, cr = babcia(1.4), crycket(1.5)
    dr = druty(2, True)

    def gra(t):
        mo = mow(t, D, MILK)
        w = gl(t, mi + 0.62, mi + 0.98)                                                             # odwraca się do babci: „naprawdę?”
        sk_ = gl(t, mi - 0.12, mi + 0.10)
        p = dict(poz=(-1.42, -1.05 + 0.10 * sk_, 0), kier=172, tulow=(-4 + 6 * sk_, 0, 0), ogon=C.OGON)
        p["glowa"] = (klucze(t, (0, 22), (mi - 0.12, 22), (mi + 0.10, 13), (mi + 0.8, 14), (mi + 1.18, 4)) + 2 * mo, 4 - 34 * w, 3 * w)
        p["siegL"], p["siegP"] = (0.40, -0.56, 0.12 + 0.20 * sk_), (-0.40, -0.56, 0.12 + 0.20 * sk_)
        p["oczy"] = dict(zamk=0.0, x=-0.03 * w, z=klucze(t, (0, 0.03), (mi + 0.8, 0.03), (mi + 1.1, 0.02)), zrenica=klucze(t, (0, 0.13), (mi - 0.1, 0.13), (mi + 0.08, 0.055), (mi + 1.2, 0.07)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -4)), (mi - 0.12, (0.05, 0.05, -4)), (mi + 0.06, (0.24, 0.24, -8)), (mi + 0.9, (0.24, 0.24, -8)), (mi + 1.2, (0.22, 0.04, -2)))
        p["usta"] = max(0.95 * mo, 0.30 * gl(t, mi + 0.8, mi + 1.0))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (4, 2)), (mi - 0.1, (4, 2)), (mi + 0.1, (-12, -6)), (mi + 0.9, (-8, -4)), (mi + 1.2, (24, 14)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(mi + 0.72,), zycie=0.4)

    def gb(t):
        q = 2 * math.pi * 2.4 * t
        n = imp(t, mi + 1.00, 0.55)                                                                  # poważnie potakuje
        p = dict(poz=(0.42, -1.12, 0), kier=184, tulow=(2, 0, 0), ogon=C.OGON)
        p["glowa"] = (15 - 9 * n, 3, 4)
        p["siegL"], p["siegP"] = (0.40, -0.86 + 0.03 * math.sin(q), 0.44 + 0.04 * math.cos(q)), (-0.40, -0.86 + 0.03 * math.sin(q + 2), 0.44 + 0.04 * math.cos(q + 2))
        p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
        p["oczy"] = dict(zamk=0.34 + 0.55 * n, dol=0.22, z=0.02, zrenica=0.13)                          # dumna
        p["brwi"] = (0.07, 0.07, -4)
        p["usta"] = 0.02
        p["uchoL"] = p["uchoP"] = (2, 0)
        return p

    def pb(kl, t, K):
        bpy.context.view_layer.update()
        q = 2 * math.pi * 2.4 * t
        for d, s_, zn in zip(dr, "LP", (1, -1)):
            trzymaj(d, K, s_, kl, lok(K, (-zn * (0.50 + 0.10 * math.sin(q)), -0.30, 0.72)), 0)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.5)
    G.kamera(N, lambda t: dict(poz=(-0.46, 2.78 - 0.10 * t, 3.42), cel=(-0.44 - 0.03 * gl(t, mi - 0.2, mi + 0.2), -1.05, 1.96), ogn=20.0 + 0.3 * t + 0.5 * gl(t, mi - 0.10, mi + 0.14), przysl=2.0, ostrosc=(-0.9, -0.4, 2.0), reka=0.12))


def schowaj(*obiekty):
    for d in obiekty:
        for x in [d] + list(d.children_recursive):
            x.hide_render = True


def para4(N, wiek=1.5):
    """Dwoje przed otwartą skrzynią, nad nimi portret taty."""
    M = izba4(N)
    otwarta(M, N)
    return M, babcia(wiek), crycket(wiek)


def dzierga(p, t, dz=1.0, tempo=2.2, nisko=0.0):
    """Łapy przy robótce; nisko=1: na wysokości pasa, żeby druty nie wchodziły na niczyją twarz."""
    q = 2 * math.pi * tempo * t
    z = 0.42 - 0.36 * nisko
    p["siegL"] = (0.40, -0.86 + 0.03 * math.sin(q) * dz, z + 0.045 * math.cos(q) * dz)
    p["siegP"] = (-0.40, -0.86 + 0.03 * math.sin(q + 2) * dz, z + 0.045 * math.cos(q + 2) * dz)
    p["biegunL"], p["biegunP"] = (1.0, 0.0, -0.5), (-1.0, 0.0, -0.5)
    return p


def druty_dziergaja(dr, K, kl, t, dz=1.0, tempo=2.2, nisko=0.0):
    """nisko=1: robótka odłożona, czubki w dół przed spódnicą."""
    q = 2 * math.pi * tempo * t
    for d, s_, zn in zip(dr, "LP", (1, -1)):
        trzymaj(d, K, s_, kl, lok(K, (-zn * (0.50 + 0.12 * nisko + 0.12 * math.sin(q + (s_ == "P") * 2) * dz), -0.30 + 0.22 * nisko, 0.72 - 1.27 * nisko)), 0)


def u14(N, D):
    """„Then why don't you go get him?” — znad ramienia babci: Crycket pod portretem taty; przy ostatnim słowie druty stają."""
    st, wy = T["druty_stop"] - D, WHY[0] - D
    C14, B14 = (-1.04, -0.95), (1.27, -2.70)
    M, bb, cr = para4(N)
    dr = druty(2, True)
    l_ = R.swiatlo("AREA", (-2.2, -4.6, 2.9), (C14[0], C14[1] - 0.3, 1.6), 62, "FFD0A0", 1.0)
    l_.visible_camera = False

    def gra(t):
        mo = mow(t, D, WHY)
        k = gl(t, 0.10, 0.55)                                                                        # pół kroku bliżej
        p = dict(poz=(C14[0] - 0.18 * (1 - k), C14[1] + 0.18 * (1 - k), 0.035 * math.sin(math.pi * k)), kier=36, tulow=(3 + 3 * k, 0, 0), ogon=C.OGON)
        p["glowa"] = (klucze(t, (0, 4), (0.5, 9), (wy + 1.2, 11), (N / KL, 11)) + 1.5 * mo, 8 - 4 * k, klucze(t, (0, 0), (wy + 0.8, 0), (wy + 1.4, 6)))
        p["siegL"], p["siegP"] = (0.42, -0.44, 0.02), (-0.42, -0.44, 0.02)
        p["oczy"] = dict(zamk=0.0, x=0.012, z=0.02, zrenica=klucze(t, (0, 0.12), (wy + 1.3, 0.12), (wy + 1.8, 0.165)))
        p["brwi"] = klucze(t, (0, (0.03, 0.03, 4)), (wy + 0.9, (0.05, 0.05, 2)), (wy + 1.5, (0.12, 0.12, -18)))
        p["usta"] = 0.75 * mo + 0.04
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (wy + 1.4, (4, 2)), (wy + 2.0, (18, 12)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(0.42, wy + 1.75), zycie=0.5)

    def gb(t):
        dz = 1.7 * (1 - gl(t, st - 0.04, st + 0.03))
        p = dzierga(dict(poz=(*B14, 0), kier=-128, tulow=(4, 0, 0), ogon=C.OGON), min(t, st), dz, nisko=1.0)
        p["glowa"] = klucze(t, (0, (-9, -4, 0)), (wy + 0.7, (-9, -4, 0)), (wy + 1.2, (-11, 0, 0)), (st, (-12, 0, 0)), (st + 0.2, (-4, 3, 0)))
        p["oczy"] = dict(zamk=0.3, dol=0.08, z=-0.03, zrenica=0.10)
        p["brwi"], p["usta"] = (0.0, 0.0, 4), 0.02
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (6, 4)), (wy + 0.9, (6, 4)), (st, (24, 14)))
        return p
    def pb(kl, t, K):                                                                                # czubki wystają w lewo, w prześwit między nimi: widać, jak stają
        bpy.context.view_layer.update()
        q = 2 * math.pi * 2.2 * min(t, st)
        for d, s_, kr, f in ((dr[0], "L", (-0.86, 0.24, 0.10), 0.0), (dr[1], "P", (-0.95, -0.16, 0.02), 2.0)):
            trzymaj(d, K, s_, kl, Vector(kr) + Vector((0, 0.10 * math.cos(q + f), 0.17 * math.sin(q + f))), 0)
    G.graj(bb, gb, N, ziarno=5, po=pb, zycie=0.45)
    G.kamera(N, lambda t: dict(poz=(0.33 - 0.02 * t, -8.1 + 0.13 * t, 2.12), cel=(0.06, -2.0, 1.36), ogn=35.5 + 0.6 * t, przysl=1.4, ostrosc=klucze(t, (0, (-0.9, -1.5, 1.6)), (wy + 1.25, (-0.9, -1.5, 1.6)), (st - 0.02, (0.0, -2.35, 1.1))), reka=0.13))


def u27(N, D):
    """„…Somebody had to stay with you.” — babcia odwraca wzrok; w szkłach tańczy ogień."""
    so = SOMEB[0] - D
    M, bb, cr = para4(N, 1.3)
    dr = druty(2, True)
    l_ = R.swiatlo("AREA", (1.0, -4.6, 2.7), (0.55, -2.0, 2.4), 34, "FFC896", 0.8)
    l_.visible_camera = False

    def gb(t):
        mo = mow(t, D, SOMEB)
        od = gl(t, 0.28, 0.86)                                                                       # odwraca głowę od niego
        wr = gl(t, so + 1.36, so + 1.66)                                                             # przy „you” wraca na niego samymi oczami
        p = dzierga(dict(poz=(*PB, 0), kier=-60 + 10 * od, tulow=(4 + 2 * od, 6 * od, 0), ogon=C.OGON_DOL), 0.0, 1.0, nisko=1.0)
        p["glowa"] = (klucze(t, (0, -8), (0.3, -8), (0.9, -15), (so + 1.4, -13), (so + 1.9, -8)) + 1.4 * mo, 4 + 30 * od - 10 * wr, 5 * od + 2 * wr)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.22), (0.35, 0.60), (0.9, 0.50), (so + 1.4, 0.46), (so + 1.75, 0.24)), dol=0.14, x=klucze(t, (0, 0.0), (0.8, 0.02), (so + 1.45, 0.0), (so + 1.75, -0.075)), z=klucze(t, (0, -0.03), (0.9, -0.05), (so + 1.7, -0.01)), zrenica=0.13)
        p["brwi"] = klucze(t, (0, (0.07, 0.07, -12)), (0.9, (0.11, 0.11, -20)))
        p["usta"] = 0.02 + 0.52 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (22, 14)), (0.9, (34, 20)), (so + 1.9, (24, 14)))
        return p
    G.graj(bb, gb, N, ziarno=5, mrug=(0.62, so + 1.15), po=lambda kl, t, K: (bpy.context.view_layer.update(), druty_dziergaja(dr, K, kl, 0.0, nisko=1.0)), zycie=0.5)

    def gra(t):
        p = dict(poz=(PC[0] - 0.12, PC[1], 0), kier=62, tulow=(6, 0, 0), ogon=C.OGON_DOL, glowa=(12, 4, 6), siegL=(0.42, -0.44, 0.02), siegP=(-0.42, -0.44, 0.02))
        p["oczy"], p["brwi"], p["usta"] = dict(zamk=0.0, z=0.02, zrenica=0.165), (0.12, 0.12, -18), 0.05
        p["uchoL"] = p["uchoP"] = (20, 12)
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.1,), zycie=0.5)
    G.kamera(N, lambda t: dict(poz=(-0.60 + 0.03 * t, -5.85 + 0.14 * t, 2.12), cel=(0.84, -1.9, 2.14), ogn=41.5 + 1.6 * t, przysl=1.2, ostrosc=(0.55, -2.55, 2.3), reka=0.12))


# ------------------------------------------------------------------ 15–16. zdjęcie
def u15(N, D):
    """Blocky nurkuje w skrzyni: lecą drobiazgi; odwraca się z wypchanymi policzkami i — plop — zdjęcie, tyłem do nas."""
    pp, gr = T["plop"] - D, T["grzebie"] - D
    M = izba4(N, x=0.0, twarze=60)
    otwarta(M, N, zawartosc=False)
    F.obiekt("sukno4", F.siatka("sukno4", *F.superel((0.86, 0.44, 0.10), 6, 20), F.m_gladki("sukno4", "20131F", 0.95, puch=0.4)), None, tuple(SKR + Vector((0, 0, 0.12))))
    k_ = R.swiatlo("AREA", (0.9, -3.2, 2.6), tuple(SKR + Vector((0, 0, 0.8))), 95, "FFD9A8", 0.9)
    k_.visible_camera = False
    ob = 1.30                                                                                        # obraca się przodem
    B = K2.slime()

    def sl(t):
        g = gl(t, gr - 0.02, gr + 0.10) * (1 - gl(t, ob - 0.08, ob + 0.05))
        w = math.sin((t - gr) * 2 * math.pi * 3.3)
        u = gl(t, ob, ob + 0.32)
        pel = gl(t, ob - 0.05, ob + 0.15) * (1 - gl(t, pp - 0.02, pp + 0.05))
        br = math.sin((t - ob) * 9) * pel
        pl_ = imp(t, pp - 0.04, 0.26)
        sc = gl(t, pp - 0.34, pp - 0.06) * (1 - gl(t, pp - 0.05, pp + 0.02))
        return dict(poz=(SKR.x + 0.03 * w * g, SKR.y + 0.02 - 0.03 * g, 0.20 + 0.03 * abs(w) * g + 0.40 * imp(t, ob - 0.06, 0.44) + 0.11 * u), dl=0.80 - 0.12 * g, kier=178 - 184 * u + 9 * w * g, wys=(0.86 + 0.07 * w * g + 0.03 * br - 0.14 * sc + 0.20 * pl_) * (1 - 0.0 * u), sz=1.06 + 0.17 * pel + 0.03 * br + 0.05 * sc,
                    pochyl=8 * g, przechyl=7 * w * g, usta=(0.34 + 0.66 * pl_, 0.10 + 1.15 * pl_), mrug=max(0.95 * sc, 0.8 * imp(t, ob + 0.42, 0.18)), oko=1 + 0.10 * pel, patrz=(0, 0.004), fala=0.12 * w * g, listek=(-20 * g * w + 14 * br, 10 * w * g), blask=0.22, moc=20)
    O3.slime_w(B, N, sl)
    # drobiazgi lecą ze skrzyni: kłębek, drewniana łyżka, zwinięty szalik, dzwoneczek
    kb = Z.klebek((0, 0, 0), 0.13)
    ly = F.pusty("lyzka")
    vv, ff = F.rura([(0, 0, -0.30), (0, 0, 0.20)], 0.022, 10)
    F.obiekt("lyzka", F.siatka("lyzka", vv, ff, M["mebel"]), ly)
    F.obiekt("lyzka", F.siatka("lyzkaM", *F.superel((0.085, 0.030, 0.11), 2.2, 12), M["mebel"]), ly, (0, 0, 0.28))
    dz = F.pusty("dzwoneczek")
    F.obiekt("dzwon4", F.siatka("dzwon4", *F.superel((0.075,) * 3, 2, 14), F.m_gladki("zloto", "D9A441", 0.25, 1.0)), dz)
    sza = F.pusty("skarpeta")
    F.obiekt("skarp4", F.siatka("skarp4", *F.superel((0.10, 0.07, 0.20), 3, 14), F.m_gladki("skarpeta4", "EFE3C0", 0.92, puch=1.0)), sza)
    F.obiekt("skarp4", F.siatka("skarp4b", *F.superel((0.095, 0.16, 0.08), 3, 14), F.m_gladki("skarpeta4b", "D2452F", 0.92, puch=1.0)), sza, (0, -0.10, -0.17))
    for o, t0, v, obr, zi in ((kb, gr + 0.16, (-0.95, -1.15, 3.3), (300, 500, 0), 0.13), (ly, gr + 0.46, (0.85, -0.95, 3.7), (700, 120, 200), 0.05), (sza, gr + 0.76, (-0.35, -1.25, 3.5), (260, 500, 90), 0.09), (dz, gr + 1.02, (0.62, -1.20, 3.1), (400, 0, 300), 0.08)):
        fn = O2.upadek(t0, SKR + Vector((v[0] * 0.25, -0.18, 0.40)), v, zi, 0.35, obr)
        for kl in range(-1, N + 3):
            t = (kl - 1) / KL
            q, r = fn(t)
            o.location = q
            o.rotation_quaternion = Q(X, r[0]) @ Q(Y, r[1]) @ Q(O, r[2])
            o.scale = (1.0 if t >= t0 else 0.0001,) * 3
            F.nagraj(o, kl, sk=True)
        F.schodkowo(o, "scale")
    zd = K4.zdjecie(ZDJECIE, 1.0)                                                                     # wyskakuje z pyszczka odwrócone: widać czysty papier
    for kl in range(-1, N + 3):
        t = (kl - 1) / KL
        u = F.back(t, pp - 0.01, pp + 0.17, 1.6) if t > pp - 0.01 else 0.0
        zd.location = SKR + Vector((0.0, -0.42 - 0.20 * u, 0.58 - 0.19 * u))                          # trzyma je w pyszczku za górny brzeg: oboje oczu widać
        zd.rotation_quaternion = Q(O, 180) @ Q(X, 20 + 26 * (1 - u) + 5 * math.sin((t - pp) * 16) * math.exp(-max(0, t - pp) / 0.18)) @ Q(Y, 5)
        zd.scale = (max(0.0001, 0.56 * u),) * 3
        F.nagraj(zd, kl, sk=True)
    G.pyl(N, (gr + 0.1, gr + 0.6), (SKR.x - 0.8, SKR.x + 0.8), (SKR.y - 0.5, SKR.y + 0.2), (0.7, 1.1), 16, 0.008, "C8B49A", 4.0)
    G.kamera(N, lambda t: dict(poz=(-0.62 + 0.03 * t, -4.30 + 0.22 * t, 1.42 - 0.03 * t), cel=(-0.42, 0.45, 0.86 - 0.05 * gl(t, ob, ob + 0.5)), ogn=41 + 1.6 * t + 5.0 * gl(t, ob - 0.1, ob + 0.5), przysl=1.8, ostrosc=(SKR.x, SKR.y - 0.5, 0.6), reka=0.14), ((pp, 0.012, 0.10),))


def u16(N, D):
    """Zdjęcie w łapach Crycketa, jego oczami: najpierw tata, potem biała kotka, na końcu oderwany brzeg i czarna łapa."""
    R.swiat("0E1220", 0.30)
    M = Z.mat()
    Z.izba(M, x=4.8, y0=-9.6, h=5.4)
    pl, sw = Z.kominek(M, 3.1)                                                                        # ogień poza kadrem: przy oderwanym brzegu wyglądał, jakby zdjęcie płonęło
    Z.migotaj(pl, sw, 0, N, 330, 1.0)
    zd = K4.zdjecie(ZDJECIE, 1.0)
    ZS = Vector((0.0, 0.70, 1.34))
    cr = crycket(1.6)
    for o in [cr["B"]["glowa"]] + list(cr["B"]["glowa"].children_recursive) + list(cr["B"]["biodra"].children_recursive):
        n = o.name
        if any(q in n for q in ("_ram", "_prz", "_dlon", "_palec", "_kciuk", "_rekaw", "_lapa")):
            continue
        o.hide_render = True
    qz = Q(X, -31)                                                                                    # odchylone, żeby leżało prosto do oczu

    def pz(t):
        return ZS + Vector((0.004 * math.sin(t * 1.9), 0, 0.007 * math.sin(t * 2.3))), qz @ Q(Y, 0.8 * math.sin(t * 1.3))
    for kl in range(-15, N + 3):
        zd.location, zd.rotation_quaternion = pz((kl - 1) / KL)
        F.nagraj(zd, kl)

    def gra(t):
        c, q = pz(t)
        p = dict(poz=(0, 0, 0), kier=180, tulow=(4, 0, 0), ogon=C.OGON_DOL)
        G.dlon_do(p, SC, "L", tuple(c + q @ Vector((-0.50, -0.02, -0.46))))
        G.dlon_do(p, SC, "P", tuple(c + q @ Vector((0.50, -0.02, -0.52))))
        p["biegunL"], p["biegunP"] = (0.9, 0.2, -0.6), (-0.9, 0.2, -0.6)
        return p
    G.graj(cr, gra, N, ziarno=2, zycie=0.0)
    ng = qz @ Vector((0, -1, 0))                                                                     # dokąd patrzy obraz
    lw = R.swiatlo("AREA", tuple(ZS + ng * 1.7 + Vector((1.5, 0, 0.5))), tuple(ZS), 0, "FFD2A2", 0.9)
    lw.visible_camera = False
    lp = R.swiatlo("AREA", tuple(ZS + ng * 1.3 + Vector((-0.9, 0, -0.5))), tuple(ZS + Vector((0.5, 0, -0.5))), 7, "FFC890", 0.5)    # prawa łapa też ma być ruda
    lp.visible_camera = False
    G.swiatlo_klatki(lw, N, lambda t: 34 * (1 + 0.22 * szum(t, 31, 3.3) + 0.08 * szum(t, 57, 7.9)))
    lc = R.swiatlo("AREA", tuple(ZS + ng * 1.9 + Vector((-1.7, 0, 0.9))), tuple(ZS), 13, CHLOD, 1.1)
    lc.visible_camera = False
    ob = N / KL

    def kam(t):
        u = klucze(t, (0, (0.085, 0.055)), (1.95, (0.070, 0.045)), (3.05, (-0.105, -0.140)), (4.55, (-0.115, -0.150)), (5.75, (0.035, -0.020)), (ob, (0.045, -0.025)))
        w = klucze(t, (0, 0.47), (1.95, 0.42), (3.05, 0.45), (4.55, 0.40), (5.75, 0.90), (ob, 0.94))      # ile zdjęcia mieści się na szerokość kadru
        c, q = pz(t)
        cel = c + q @ Vector((u[0], 0, u[1]))
        od = 1.35
        return dict(poz=tuple(cel + ng * od + Vector((0.02 * math.sin(t * 0.8), 0, 0))), cel=tuple(cel), ogn=od * 20.25 / w, przysl=4.0, ostrosc=tuple(cel), reka=0.05)
    G.kamera(N, kam)


# ------------------------------------------------------------------ 17–18. „Is that… my mom?”
SL17 = (0.12, -3.35)


def u17(N, D):
    """Crycket unosi zdjęcie do babci; ona milczy. Między nimi Blocky zaczyna świecić."""
    mm, sw = MOM[0] - D, T["swiatlo"] - D
    C17, B17 = (-1.24, -1.75), (1.10, -1.75)
    M, bb, cr = para4(N, 1.6)
    dluzsze_lapy(cr, 1.30)
    zd = K4.zdjecie(ZDJECIE, 0.76)
    dr = druty(2, True)
    schowaj(*dr)                                                                                     # robótka odłożona: nic nie celuje w zdjęcie ani w Blocky'ego
    CZ = Vector((-0.46, -2.42, 1.06))
    ku = Vector((0.42, -0.80, 0.42)).normalized()                                                    # obraz patrzy na babcię, trochę ku nam

    def pz(t):
        u = gl(t, 0.02, 0.62)
        c = CZ + Vector((-0.08, 0.10, -0.22)) * (1 - u) + Vector((0, 0, 0.006 * math.sin(t * 2.4)))
        return c, Vector((0, -1, 0)).rotation_difference(ku) @ Q(X, 14 * (1 - u))
    for kl in range(-15, N + 3):
        zd.location, zd.rotation_quaternion = pz((kl - 1) / KL)
        F.nagraj(zd, kl)

    def gra(t):
        mo = mow(t, D, MOM)
        c, q = pz(t)
        w = gl(t, mm + 0.10, mm + 0.45)
        bl = gl(t, sw + 0.12, sw + 0.45)
        p = dict(poz=(*C17, 0), kier=38, tulow=(5, 0, 0), ogon=C.OGON_DOL)
        p["glowa"] = (klucze(t, (0, -13), (mm, -11), (mm + 0.45, 9), (sw + 0.12, 9), (sw + 0.5, -8)) + 1.5 * mo, klucze(t, (0, -2), (mm + 0.4, 24), (sw + 0.12, 24), (sw + 0.5, -4)), 5 * w * (1 - bl))
        for s_, x in (("P", -0.36), ("L", 0.36)):                                                    # łapy tylko za brzegi: obraz ma być widoczny
            G.dlon_do(p, SC, s_, tuple(c + q @ Vector((x, 0.02, -0.30))))
        p["biegunL"], p["biegunP"] = (0.8, 0.4, -0.6), (-0.8, 0.4, -0.6)
        p["oczy"] = dict(zamk=0.0, x=klucze(t, (0, 0.0), (mm + 0.4, 0.03), (sw, 0.03), (sw + 0.35, 0.0)), z=klucze(t, (0, -0.04), (mm, -0.04), (mm + 0.4, 0.03), (sw + 0.1, 0.03), (sw + 0.4, -0.04)), zrenica=klucze(t, (0, 0.13), (mm + 0.5, 0.17), (sw + 0.2, 0.17), (sw + 0.5, 0.10)))
        p["brwi"] = klucze(t, (0, (0.06, 0.06, -8)), (mm + 0.4, (0.13, 0.13, -20)))
        p["usta"] = 0.05 + 0.62 * mo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (14, 8)), (mm + 0.5, (20, 12)), (sw + 0.1, (20, 12)), (sw + 0.35, (0, 0)))
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(mm + 1.55,), zycie=0.4)

    def gb(t):
        zo = gl(t, mm + 0.55, mm + 0.95)                                                             # zobaczyła
        bl = gl(t, sw + 0.20, sw + 0.55)
        p = dzierga(dict(poz=(*B17, 0), kier=-38, tulow=(4 - 5 * zo, 0, 0), ogon=C.OGON_DOL), 0.0, 1.0, nisko=1.0)
        p["glowa"] = (klucze(t, (0, -9), (mm + 0.55, -13), (mm + 0.95, -6), (sw + 0.2, -8), (sw + 0.55, -19)), klucze(t, (0, -6), (mm + 0.55, -20), (sw + 0.2, -20), (sw + 0.55, 6)), 0)
        p["oczy"] = dict(zamk=klucze(t, (0, 0.34), (mm + 0.55, 0.30), (mm + 0.72, 0.02), (sw + 0.2, 0.12), (sw + 0.6, 0.0)), dol=0.06, z=-0.04, zrenica=klucze(t, (0, 0.12), (mm + 0.55, 0.12), (mm + 0.8, 0.06)))
        p["brwi"] = klucze(t, (0, (0.05, 0.05, -10)), (mm + 0.55, (0.05, 0.05, -10)), (mm + 0.8, (0.15, 0.15, -20)))
        p["usta"] = 0.02 + 0.10 * zo
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (24, 14)), (mm + 0.6, (24, 14)), (mm + 0.85, (44, 22)), (sw + 0.3, (30, 16)))
        return p
    G.graj(bb, gb, N, ziarno=5, mrug=(mm + 1.25,), po=lambda kl, t, K: (bpy.context.view_layer.update(), druty_dziergaja(dr, K, kl, 0.0, nisko=1.0)), zycie=0.4)
    B = K2.slime()

    def sl(t):
        z = O2.zapal(t, sw) if t > sw - 0.1 else 0.0
        return dict(poz=(*SL17, 0), kier=klucze(t, (0, 44), (mm + 0.3, 44), (mm + 0.7, 54), (sw - 0.10, 54), (sw + 0.26, 6)), wys=1 + 0.014 * math.sin(t * 2.4) - 0.05 * imp(t, sw - 0.05, 0.3), blask=0.10 + 1.0 * z, moc=60, usta=(0.5, 0.18 + 0.10 * z), mrug=max(imp(t, 0.7, 0.18), 0.30 * z), patrz=(0, 0.012), listek=(4 * math.sin(t * 2.2) + 12 * imp(t, sw, 0.5), 0))
    O3.slime_w(B, N, sl)
    G.kamera(N, lambda t: dict(poz=(0.08 - 0.02 * t, -8.25 + 0.20 * t, 1.75), cel=(-0.07, -1.9, 1.24), ogn=31.6 + 0.7 * t, przysl=1.4, ostrosc=klucze(t, (0, (-0.7, -2.3, 1.8)), (mm + 0.7, (-0.7, -2.3, 1.8)), (mm + 1.0, (0.7, -2.4, 2.2)), (sw + 0.1, (0.7, -2.4, 2.2)), (sw + 0.45, (0.10, -3.8, 0.6))), reka=0.13))


def u18(N, D):
    """Blocky otwiera pyszczek i mówi głosem taty; nad nim babcia zamyka oczy."""
    m = TATA4[0] - D
    ko = m + 2.02
    M, bb, cr = para4(N, 1.4)
    B = K2.slime()

    def sl(t):
        mo = mow(t, D, TATA4)
        z = O2.zapal(t, -1.0) * (1 - 0.55 * gl(t, ko + 0.05, ko + 1.1))
        oj = gl(t, ko + 0.10, ko + 0.35)                                                             # „ups”: oczy na boki
        return dict(poz=(0.06, -2.95, 0), kier=6, wys=1 - 0.04 * mo + 0.012 * math.sin(t * 2.2) - 0.05 * oj, blask=0.30 + 0.75 * z + 0.25 * mo, moc=60, usta=(0.72 + 0.34 * mo - 0.24 * oj, 0.20 + 1.42 * mo - 0.06 * oj), mrug=max(klucze(t, (0, 0.30), (m - 0.12, 0.10), (m, 0.0)), 0.9 * imp(t, ko + 0.05, 0.18)),
                    oko=1.0 + 0.06 * gl(t, m - 0.2, m) + 0.05 * oj, patrz=(0.012 * oj * math.sin((t - ko) * 5), 0.012 * oj), listek=(3 * math.sin(t * 2) - 26 * oj, 0), fala=0.18 * math.sin(t * 21) * mo)
    O3.slime_w(B, N, sl)
    dr = druty(2, True)
    schowaj(*dr)

    def gb(t):
        zam = klucze(t, (0, 0.04), (m + 0.2, 0.0), (ko + 0.15, 0.06), (ko + 0.75, 1.0))
        p = dzierga(dict(poz=(0.70, -1.60, 0), kier=-30, tulow=(10, 0, 0), ogon=C.OGON_DOL), 0.0, 1.0, nisko=1.0)
        p["glowa"] = (klucze(t, (0, -20), (m, -20), (m + 0.35, -16), (ko, -16), (ko + 0.85, -27)), klucze(t, (0, 2), (ko, 2), (ko + 0.85, 9)), klucze(t, (0, 0), (ko, 0), (ko + 0.85, 5)))
        p["oczy"] = dict(zamk=zam, dol=0.10, z=-0.045, x=-0.02, zrenica=klucze(t, (0, 0.10), (m, 0.10), (m + 0.3, 0.05)))
        p["brwi"] = klucze(t, (0, (0.10, 0.10, -14)), (m + 0.3, (0.17, 0.17, -22)), (ko + 0.6, (0.06, 0.06, -20)))
        p["usta"] = klucze(t, (0, 0.04), (m + 0.3, 0.14), (ko, 0.12), (ko + 0.6, 0.02))
        p["uchoL"] = p["uchoP"] = klucze(t, (0, (30, 16)), (m, (30, 16)), (m + 0.3, (46, 22)), (ko + 0.8, (62, 28)))
        return p
    G.graj(bb, gb, N, ziarno=5, po=lambda kl, t, K: (bpy.context.view_layer.update(), druty_dziergaja(dr, K, kl, 0.0, nisko=1.0)), zycie=0.5)

    def gra(t):
        p = dict(poz=(-2.60, -1.75, 0), kier=40, tulow=(8, 0, 0), ogon=C.OGON_DOL, glowa=(-16, 4, 0), siegL=(0.30, -0.60, 0.20), siegP=(-0.26, -0.60, 0.20))
        p["oczy"], p["brwi"], p["usta"] = dict(zamk=0.0, z=-0.04, zrenica=0.07), (0.16, 0.16, -14), 0.20
        p["uchoL"] = p["uchoP"] = (0, 0)
        return p
    G.graj(cr, gra, N, ziarno=2, mrug=(1.6,), zycie=0.4)
    G.kamera(N, lambda t: dict(poz=(0.36 - 0.02 * t, -6.10 + 0.10 * t, 0.95), cel=(0.25 + 0.01 * t, -2.2, 0.82 + 0.02 * t + 0.06 * gl(t, ko, ko + 0.8)), ogn=31 + 0.7 * t, przysl=1.3, ostrosc=klucze(t, (0, (-0.02, -3.25, 0.5)), (ko - 0.05, (-0.02, -3.25, 0.5)), (ko + 0.40, (0.60, -2.35, 2.2))), reka=0.12))


# ------------------------------------------------------------------ uruchomienie
def zakres(nr):
    """(nazwa, początek w filmie, liczba klatek, przesunięcie numerów, katalog ujęcia)."""
    if nr in CZESCI:
        kn, od, do = CZESCI[nr]
        uj = UJECIA[kn - 1]
        a, b = int(round(od * KL)), int(round(do * KL))
        return "%s (%d)" % (uj[3], nr), od, b - a, a - int(round(uj[1] * KL)), kn
    _, od, do, nazwa = UJECIA[nr - 1]
    return nazwa, od, int(round(do * KL)) - int(round(od * KL)), 0, nr


KOLEJNOSC = [1, 21, 2, 3, 4, 29, 5, 6, 7, 22, 23, 8, 9, 10, 24, 11, 12, 28, 13, 25, 26, 14, 27, 15, 16, 17, 18]


def main():
    nr, kat = int(A[0]), A[1]
    nazwa, od, N, przes, kn = zakres(nr)
    sz, wy = [int(q) for q in opcja("--rozm", "810x1440").split("x")]
    kl = [int(q) for q in opcja("--klatki", "").split(",") if q]
    t0 = time.time()
    R.nowa_scena()
    globals()["u%d" % nr](N, od)
    R.ustaw(sz, wy, int(opcja("--probki", "48")), ruch="--bez-rozmycia" not in A)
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
