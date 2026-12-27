# -*- coding: utf-8 -*-
"""HEŁMY WEDŁUG IKON (polecenie Pawła 26.12.2026: „poprawiaj te hełmy plus te, które bardzo odchodzą od ikon”).
Dziesięć hełmów zbudowanych od nowa pod ikonę, która jest w grze. NIC nie podmienia i nie wgrywa: GLB idą do
wynik/_zgodnosc_z_ikonami/modele, a wersje w grze (wynik/zbroje_gladkie, wynik/helmy_nowe) zostają nietknięte.

    python -B swiat/postacie/helmy_ikony.py buduj [id …]        # GLB + rendery „teraz” i „nowy” na kocie (Blender)
    python -B swiat/postacie/helmy_ikony.py kontrola [id …]     # przebicia i prześwity na 7 kotach ras (v3)
    python -B swiat/postacie/helmy_ikony.py rasy [id …]         # arkusz nowych hełmów na 7 rasach
    python -B swiat/postacie/helmy_ikony.py plansza             # porownanie.jpg: ikona | teraz | nowy przód | 3/4
    python -B swiat/postacie/helmy_ikony.py wdroz plan|wgraj|wstaw <id …|wszystkie> [--studio <id>]   # TYLKO po „tak” Pawła
"""
import copy
import json
import math
import os
import shutil
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from swiat.postacie import zbroje_gladkie as ZG  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402
from swiat.postacie.zbroje_gladkie import kula, loft, obie, stozek  # noqa: E402

WYNIK = os.path.join(TU, "wynik", "_zgodnosc_z_ikonami")
MODELE = os.path.join(WYNIK, "modele")
CACHE = os.path.join(tempfile.gettempdir(), "helmy_ikony")
GRA = os.path.join(tempfile.gettempdir(), "przymiarka_v3", "zbroje")        # siatki takie jak w grze
S = "Helm"


# =========================================================================== wspólne kształty
def _obwod(kat, a, b, n=2.8, cz=-0.02):
    """Punkt (x, z) superelipsy; kat: 0 = +X, 90 = tył, 270 = przód."""
    k = math.radians(kat)
    c, s = math.cos(k), -math.sin(k)
    return (a * math.copysign(abs(c) ** (2.0 / n), c), cz + b * math.copysign(abs(s) ** (2.0 / n), s))


def petla(y, a, b, pol, grub, ton, n=4.0, cz=-0.02, tony=None, faluj=0.0, faz=0.0, nachyl=0.0, segm=6):
    """Otwarta opaska dookoła głowy (bez dna i wieka): `pol` = połowa wysokości, `grub` = połowa grubości."""
    pts = []
    for i in range(37):
        kat = 360.0 * i / 36.0
        x, z = _obwod(kat, a, b, n, cz)
        dy = faluj * math.sin(math.radians(3 * kat) + faz) + nachyl * math.sin(math.radians(kat))
        pts.append((x, y + dy, z))
    return loft(S, pts, pol, grub, ton, segm=segm, szer=(0, 1, 0), konce=("otwarty", "otwarty"), bez_decymacji=True,
                tony=tony or [])


def linia(pts, r, ton, segm=5, ile=0, tony=None):
    """Sznurek, szew, żyłka."""
    return loft(S, pts, r, r, ton, segm=segm, szer=(1, 0, 0), kopula=0.5, ile=ile, bez_decymacji=True, tony=tony or [])


def czepa(y0, szczyt, a, b, ton, n=3.0, cz=-0.02, segm=28, tony=None):
    """Okrągła kopuła hełmu: przekrój przy okapie prawie jak klocek głowy, ku górze coraz okrąglejszy."""
    f = [(0.0, 1.0), (0.18, 1.0), (0.42, 0.95), (0.64, 0.83), (0.82, 0.62), (0.94, 0.36), (1.0, 0.1)]
    return loft(S, [(0, y0 + (szczyt - y0) * t, cz) for t, _ in f], [a * s for _, s in f], [b * s for _, s in f], ton,
                n=n * 0.88, segm=segm, konce=("plaski", "kopula"), kopula=0.5, ile=11,
                bez_decymacji=True, tony=[{"ny": [0.7, 1.0], "ton": ton + "j"}] + (tony or []) if len(ton) == 1 else tony or [])


def p_czepy(kat, t, y0, szczyt, a, b, wys=0.0, n=3.0, cz=-0.02):
    """Punkt na kopule `czepa` (t 0 = okap, 1 = czubek)."""
    f = [(0.0, 1.0), (0.18, 1.0), (0.42, 0.95), (0.64, 0.83), (0.82, 0.62), (0.94, 0.36), (1.0, 0.1)]
    t = min(1.0, max(0.0, t))
    for (t0, s0), (t1, s1) in zip(f, f[1:]):
        if t <= t1:
            s = s0 + (s1 - s0) * (t - t0) / (t1 - t0)
            break
    x, z = _obwod(kat, a * s + wys, b * s + wys, n * 0.88, cz)
    return (x, y0 + (szczyt - y0) * t, z)


def policzki(ton, rant, wstawka=None, dol=2.02, czubek=0.66):
    """Osłony policzków hełmu z T-kształtnym otworem na twarz: wąska płyta przy skroni, u dołu ostry dziób
    zawinięty ku brodzie, ale poniżej pyszczka nie ma nic (twarz odsłonięta)."""
    cz = []
    cz += obie(loft(S, [(1.0, 3.14, 0.5), (1.01, 2.7, 0.62), (0.97, 2.3, 0.7), (czubek, dol, 0.78)],
                    [0.1, 0.11, 0.1, 0.04], [0.3, 0.24, 0.2, 0.04], ton, n=2.6, segm=12, kopula=0.45, ile=11,
                    tony=[{"kat": [250, 290], "ton": wstawka or ton}], bez_decymacji=True))
    cz += obie(linia([(0.93, 3.1, 0.82), (0.92, 2.7, 0.87), (0.88, 2.32, 0.9), (czubek - 0.02, dol, 0.82)], 0.055,
                     rant, segm=6, ile=11))
    return cz


def lisc_bl(p0, p1, w, ton, jasny, szer, grub=0.03, zeby=0, ciemny=None, zylki=0):
    """Liść z nerwem; `zeby` = liczba ostrych ząbków na każdym brzegu (liść łopianu / banana)."""
    cz = [SZ.lisc(S, p0, p1, w, ton, szer=szer, grub=grub, nasada=0.35)]
    nrm = _norm(_iloczyn(_minus(p1, p0), szer))
    if nrm[2] < -0.2 or (abs(nrm[2]) <= 0.2 and nrm[0] * p0[0] < 0):
        nrm = tuple(-v for v in nrm)
    s = _norm(szer)
    m0, m1 = _miedzy(p0, p1, 0.08), _miedzy(p0, p1, 0.86)
    cz.append(linia([tuple(m0[i] + nrm[i] * grub for i in range(3)), tuple(m1[i] + nrm[i] * grub for i in range(3))],
                    0.022, jasny, segm=4))
    for i in range(zeby):                                  # zaokrąglone klapy brzegu (dąb, łopian), nie kolce
        t = 0.26 + 0.46 * i / max(1, zeby - 1)
        os_ = _miedzy(p0, p1, t)
        sz = w * (1.0 - abs(t - 0.4) * 0.9)
        for zn in (1, -1):
            a = tuple(os_[k] + s[k] * sz * 0.5 * zn for k in range(3))
            b = tuple(os_[k] + s[k] * sz * 1.08 * zn + (p1[k] - p0[k]) * 0.1 for k in range(3))
            r = w * 0.34
            cz.append(loft(S, [a, b], [r, r * 0.8], [grub * 0.8, grub * 0.6], ciemny or ton, n=2.0, segm=6,
                           szer=_norm(_iloczyn(nrm, _minus(b, a))), kopula=0.6, bez_decymacji=True))
    for i in range(zylki):                                 # skośne żyłki (liść banana)
        t = 0.2 + 0.55 * i / max(1, zylki - 1)
        os_ = _miedzy(p0, p1, t)
        sz = w * (0.9 - abs(t - 0.4) * 0.9)
        for zn in (1, -1):
            a = tuple(os_[k] + nrm[k] * grub for k in range(3))
            b = tuple(os_[k] + s[k] * sz * zn + (p1[k] - p0[k]) * 0.13 + nrm[k] * grub * 0.7 for k in range(3))
            cz.append(linia([a, b], 0.014, jasny, segm=4))
    return cz


def _minus(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _iloczyn(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    d = math.sqrt(sum(v * v for v in a)) or 1.0
    return tuple(v / d for v in a)


def _miedzy(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# =========================================================================== 1. Hełm Złotego Żołędzia
def zoladz(o):
    pal = dict(o["paleta"], a="E8A02C", ad="B87418", aj="FFD46A", z="3E8A46", zd="26602F", zj="63AE5C",
               l="6FA83A", ld="4A7E28", lj="9CCB58", b="7A4E22")
    cz = SZ.skorupa(S, "z", "zj", "zd", rant="a", policzki=None, plyty=0)          # zielony czepiec z tyłu i boków
    cz += policzki("a", "aj", wstawka="z")
    # szerokie mosiężne rondo, lekko opadające z boków
    cz.append(loft(S, [(0, 3.06, -0.02), (0, 3.13, -0.02), (0, 3.22, -0.02), (0, 3.28, -0.02)], [1.62, 1.66, 1.3, 1.06],
                   [1.4, 1.44, 1.14, 0.96], "a", n=2.3, segm=40, konce=("plaski", "plaski"), bez_decymacji=True,
                   tony=[{"ny": [-1.0, -0.2], "ton": "ad"}, {"ny": [0.6, 1.0], "ton": "aj"}]))
    # kopuła-żołądź: wysoka, gładka, z czubkiem i ogonkiem
    cz.append(loft(S, [(0, y, -0.02) for y in (3.2, 3.5, 3.9, 4.25, 4.52, 4.7, 4.8)], [1.06, 1.08, 0.97, 0.75, 0.46, 0.2, 0.05],
                   [0.97, 0.98, 0.89, 0.7, 0.44, 0.2, 0.05], "a", n=2.6, segm=36,
                   konce=("plaski", "kopula"), ile=16, bez_decymacji=True, tony=[{"kat": [285, 320], "ton": "aj"}]))
    cz.append(stozek(S, (0.0, 4.74, -0.02), (0.22, 5.08, 0.0), 0.085, "b", r1=0.055, srodek=(0.03, 4.95, -0.02)))
    cz.append(petla(3.36, 1.08, 0.99, 0.07, 0.04, "ad", n=3.0))
    # wieniec dużych liści dębu nad rondem
    for i, kat in enumerate((270, 232, 308, 196, 344, 150, 30, 110, 70)):
        q = _obwod(kat, 1.1, 1.01, 2.8)
        g = _obwod(kat, 1.0, 0.92, 2.4)
        k = math.radians(kat)
        sz = (math.sin(k), 0.0, math.cos(k))
        h = 0.72 if kat in (270, 232, 308) else 0.58
        cz += lisc_bl((q[0], 3.3, q[1]), (g[0], 3.3 + h, g[1]), 0.23, "l" if i % 2 == 0 else "ld", "lj", sz, grub=0.04,
                      zeby=2, ciemny="l" if i % 2 == 0 else "ld")
    # nosal w kształcie V i żołądź (świecący, z oryginału) nad nim
    for zn in (1, -1):
        cz.append(loft(S, [(0.42 * zn, 3.2, 1.06), (0.16 * zn, 3.1, 1.12), (0.0, 2.96, 1.1)], [0.06, 0.06, 0.035],
                       [0.06, 0.06, 0.035], "aj", segm=6, ile=7, bez_decymacji=True))
    return {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": SZ.GLOWA_OKRYWA, "lzej": 0.68}


# =========================================================================== 2. Hełm z Moskitierą
def komarnik(o):
    pal = dict(o["paleta"], a="B0A284", ad="7C6E54", aj="D8CCAE", n="D9D6C4", nd="A8A490", c="4A3A26", w="E4EEF0",
               br="8A6A40")
    cz = [czepa(3.16, 4.3, 1.07, 0.97, "a", tony=[{"ny": [0.62, 1.0], "ton": "aj"}])]
    # rondo kapalina
    cz.append(loft(S, [(0, 3.05, -0.02), (0, 3.11, -0.02), (0, 3.24, -0.02)], [1.55, 1.58, 1.05], [1.38, 1.4, 0.95], "a",
                   n=2.3, segm=40, konce=("plaski", "plaski"), bez_decymacji=True,
                   tony=[{"ny": [-1.0, -0.2], "ton": "ad"}, {"ny": [0.5, 1.0], "ton": "aj"}]))
    cz.append(petla(3.34, 1.085, 0.985, 0.075, 0.04, "ad", n=3.0))
    for kat in (250, 290, 215, 325, 165, 15):
        q = _obwod(kat, 1.125, 1.025, 3.0)
        cz.append(kula(S, (q[0], 3.34, q[1]), 0.05, "aj", segm=6, n=4))
    # moskitiera: prawdziwa siatka ze sznurków po bokach i z tyłu (twarz od -40° do 40° od przodu wolna)
    a, b, c_ = 1.2, 1.02, -0.08
    gora, dol = 3.08, 1.68

    def pkt(kat, y):
        roz = 1.0 + 0.15 * (gora - y)                                         # rozchodzi się na ramiona
        x, z = _obwod(kat, a * roz, b * (1.0 + 0.08 * (gora - y)), 3.0, c_)
        return (x, y, z)
    k0, k1 = -44.0, 224.0                                                     # przód to 270°
    ile, wiersze = 22, 8
    krok = (k1 - k0) / ile
    for i in range(-wiersze // 2, ile + wiersze // 2 + 1):
        for zn in (1, -1):
            pts = []
            for j in range(wiersze + 1):
                kat = k0 + krok * (i + zn * 0.5 * j)
                if k0 - 0.01 <= kat <= k1 + 0.01:
                    pts.append(pkt(kat, gora + (dol - gora) * j / float(wiersze)))
            if len(pts) > 1:
                cz.append(linia(pts, 0.014, "n", segm=3))
    cz.append(linia([pkt(k0 + (k1 - k0) * i / 32.0, dol) for i in range(33)], 0.055, "nd", segm=6))
    cz.append(linia([pkt(k0 + (k1 - k0) * i / 32.0, dol + 0.11) for i in range(33)], 0.026, "nd", segm=4))
    for kat in (k0, k1):
        cz.append(linia([pkt(kat, gora + (dol - gora) * j / 6.0) for j in range(7)], 0.038, "nd", segm=6))
    # komar na czubku: trzonek, odwłok i para skrzydeł w literę V
    cz.append(stozek(S, (0, 4.28, -0.02), (0, 4.52, -0.02), 0.09, "br", r1=0.06))
    cz.append(kula(S, (0, 4.56, -0.02), 0.11, "br", skala=(1.0, 1.0, 1.2), segm=10, n=6))
    for zn in (1, -1):
        cz.append(SZ.lisc(S, (0.04 * zn, 4.6, -0.02), (0.55 * zn, 4.93, -0.02), 0.15, "w", szer=(0.5 * zn, -0.86, 0), grub=0.022))
        cz.append(linia([(0.06 * zn, 4.63, 0.02), (0.4 * zn, 4.84, 0.02)], 0.014, "br", segm=4))
    return {"paleta": pal, "czesci": cz, "budzet": 7700, "okrywa": SZ.GLOWA_WIERZCH, "uszy": None,
            "zakrywa": ["LeftEar", "RightEar"], "lzej": 0.82}


# =========================================================================== 3. Gogle Łowcy Ważek
def wazek(o):
    pal = dict(o["paleta"], b="8A5A32", bd="5C3A1E", bj="B07C48", m="C2CCD0", md="78868E", t="24C4C2", tj="C8FBF6",
               g="C89A3C")
    cz = [petla(3.07, 0.9, 0.8, 0.095, 0.045, "b", n=7.0, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]),
          petla(3.155, 0.928, 0.828, 0.018, 0.018, "bj", n=7.0),
          petla(2.985, 0.928, 0.828, 0.018, 0.018, "bd", n=7.0)]
    for zn in (1, -1):                                                         # duże okrągłe gogle nad oczami
        x, y, z = 0.43 * zn, 3.27, 0.9
        cz.append(loft(S, [(x, y, z - 0.08), (x, y, z + 0.07), (x, y, z + 0.14)], [0.33, 0.36, 0.3], [0.31, 0.34, 0.28], "m",
                       n=2.0, segm=24, szer=(1, 0, 0), konce=("plaski", "plaski"), bez_decymacji=True,
                       tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
        cz.append(kula(S, (x, y, z + 0.13), 0.245, "t", skala=(1.0, 0.95, 0.42), segm=18, n=8,
                       tony=[{"ny": [0.35, 1.0], "ton": "tj"}]))
        cz.append(kula(S, (x - 0.09, y + 0.09, z + 0.235), 0.055, "tj", skala=(1.0, 0.8, 0.35), segm=8, n=4))
        cz.append(linia([(x + 0.33 * zn, y, z), (0.9 * zn, 3.1, 0.68)], 0.06, "bd", segm=6))
    cz.append(linia([(-0.12, 3.28, 1.02), (0.0, 3.34, 1.05), (0.12, 3.28, 1.02)], 0.045, "g", ile=7))     # mostek
    for zn in (1, -1):                                                         # sprzączki
        cz.append(kula(S, (0.95 * zn, 3.07, 0.3), 0.11, "g", skala=(0.35, 1.1, 1.0), segm=10, n=5))
        cz.append(kula(S, (0.985 * zn, 3.07, 0.3), 0.04, "bd", segm=6, n=4))
    return {"paleta": pal, "czesci": cz, "budzet": 3400, "uszy": None, "okrywa": (), "styka": True}


# =========================================================================== 4. Opaska z Liścia Banana
def banan(o):
    pal = dict(o["paleta"], l="4E9E2E", ld="2F6E1E", lj="8CCB48", zy="B4DC6A")
    cz = [petla(3.07, 0.93, 0.83, 0.13, 0.05, "ld", n=7.0),
          petla(3.14, 0.975, 0.875, 0.085, 0.035, "l", n=6.5, nachyl=0.05, tony=[{"ny": [0.4, 1.0], "ton": "lj"}]),
          petla(3.0, 0.98, 0.88, 0.075, 0.035, "l", n=6.5, faluj=0.035, faz=1.2)]
    for kat in (255, 292, 325, 218):                                          # żyłki na zawiniętych liściach z przodu
        x, z = _obwod(kat, 1.02, 0.92, 6.5)
        x2, z2 = _obwod(kat + 22, 1.02, 0.92, 6.5)
        cz.append(linia([(x, 2.95, z), (x2, 3.19, z2)], 0.018, "zy", segm=4))
    # szerokie, postrzępione liście: po dwa nad skroniami i mniejsze dookoła, uszy zostają odkryte
    for zn in (1, -1):
        cz += lisc_bl((0.7 * zn, 3.14, 0.82), (1.55 * zn, 3.78, 0.72), 0.33, "l", "zy", (0.6 * zn, -0.8, 0), grub=0.04, zylki=4)
        cz += lisc_bl((0.93 * zn, 3.08, 0.3), (1.68 * zn, 3.35, -0.05), 0.3, "ld", "lj", (0.3 * zn, -0.95, 0), grub=0.04, zylki=3)
        cz += lisc_bl((0.93 * zn, 3.05, -0.3), (1.45 * zn, 3.5, -0.75), 0.27, "l", "lj", (0.3 * zn, -0.9, 0.2), zylki=3)
        cz += lisc_bl((0.3 * zn, 3.1, -0.84), (0.55 * zn, 3.62, -1.08), 0.27, "ld", "lj", (1.0, 0, 0), zylki=3)
    # jeden liść położony skosem przez czoło
    cz += lisc_bl((-0.82, 2.98, 0.93), (0.55, 3.34, 0.98), 0.2, "lj", "zy", (-0.25, 0.97, 0), grub=0.035, zylki=5)
    return {"paleta": pal, "czesci": cz, "budzet": 4600, "uszy": None, "okrywa": (), "styka": True}


# =========================================================================== 5. Kaptur z Worka po Ziemniakach
def _rama_twarzy(ton, r=0.11, gora=3.2):
    """Gruby brzeg kaptura: łuk od brody przez skronie nad czołem (nic nie schodzi na oczy i pyszczek)."""
    pts = [(-1.0, 2.0, 0.58), (-1.05, 2.45, 0.72), (-1.03, 2.95, 0.82), (-0.72, gora, 0.98), (0.0, gora + 0.1, 1.04),
           (0.72, gora, 0.98), (1.03, 2.95, 0.82), (1.05, 2.45, 0.72), (1.0, 2.0, 0.58)]
    return loft(S, pts, r, r, ton, segm=8, szer=(0, 0, 1), kopula=0.7, ile=33, bez_decymacji=True)


def _czepiec(ton, jasny, spod, szczyt=4.12):
    """Gładki, zaokrąglony kaptur: tył i boki jak dotąd, wierzch wysoki i obły (nie płaskie wieko)."""
    cz = SZ.skorupa(S, ton, jasny, spod, rant=None, policzki=None, plyty=0, a=1.16, b=0.855, cz=-0.135)
    cz.append(czepa(3.18, szczyt, 1.18, 1.04, ton, n=2.8, tony=[{"ny": [0.75, 1.0], "ton": jasny}]))
    cz += obie(loft(S, [(0.96, 2.02, 0.42), (1.0, 2.6, 0.5), (0.98, 3.15, 0.62)], [0.12, 0.13, 0.13], [0.24, 0.26, 0.28],
                    ton, n=2.4, segm=12, kopula=0.4, ile=7, bez_decymacji=True))
    return cz


def worek(o):
    pal = dict(o["paleta"], a="B08050", ad="7A5230", aj="CDA06C", c="3A2414", s="E2C68E", st="5A3418", r="A8402C")
    cz = _czepiec("a", "aj", "c")
    cz.append(_rama_twarzy("ad", r=0.12))
    # krótki, miękko zagięty do tyłu czubek, wychodzący płynnie z kopuły
    cz.append(loft(S, [(0.0, 3.6, -0.22), (0.14, 4.03, -0.34), (0.42, 4.24, -0.6), (0.72, 4.12, -0.86), (0.9, 3.86, -0.98)],
                   [0.86, 0.66, 0.38, 0.19, 0.03], [0.74, 0.56, 0.3, 0.15, 0.03], "a", n=2.3, segm=20, szer=(0.8, 0.0, 0.6),
                   konce=("plaski", "szpic"), ile=15, bez_decymacji=True, tony=[{"ny": [0.75, 1.0], "ton": "aj"}]))
    # szew przez środek z poprzecznymi ściegami (jak na ikonie)
    szew = [p_czepy(270, t, 3.18, 4.12, 1.18, 1.04, 0.015, n=2.8) for t in (0.0, 0.25, 0.5, 0.7, 0.85)]
    cz.append(linia(szew, 0.022, "st", segm=4, ile=13))
    for x, y, z in szew[1:]:
        cz.append(linia([(x - 0.13, y, z + 0.0), (x + 0.13, y + 0.04, z)], 0.028, "s", segm=4))
    for zn in (1, -1):                                                        # łata z boku i ściegi
        for k in range(4):
            y = 2.45 + 0.2 * k
            cz.append(linia([(1.17 * zn, y, 0.18), (1.17 * zn, y + 0.1, -0.08)], 0.026, "r" if zn > 0 else "st", segm=4))
    # kołnierz worka na ramionach z postrzępionym brzegiem
    cz.append(loft(S, [(0, 1.78, -0.06), (0, 1.89, -0.06), (0, 2.02, -0.08)], [1.3, 1.24, 1.08], [1.05, 0.99, 0.86], "a",
                   n=2.6, segm=28, konce=("plaski", "plaski"), ile=5, bez_decymacji=True,
                   tony=[{"ny": [0.45, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.4], "ton": "ad"}]))
    for i, kat in enumerate(range(0, 360, 20)):
        x, z = _obwod(kat, 1.27, 1.02, 2.6, -0.06)
        h = 0.26 if i % 2 else 0.14
        cz.append(loft(S, [(x * 0.98, 1.84, z), (x * 1.05, 1.82 - h, z * 1.04)], [0.17, 0.012], [0.045, 0.012],
                       "a" if i % 3 else "ad", n=2.0, segm=6, szer=(-z / math.hypot(x, z), 0, x / math.hypot(x, z)),
                       konce=("plaski", "szpic"), bez_decymacji=True))
    for zn in (1, -1):                                                        # strzępy przy otworze twarzy
        for y, x in ((2.35, 1.02), (2.8, 1.03)):
            cz.append(stozek(S, (x * zn, y, 0.75), ((x - 0.17) * zn, y - 0.12, 0.86), 0.06, "ad", segm=4))
    for x in (-0.45, 0.05, 0.5):
        cz.append(stozek(S, (x, 3.3 - 0.06 * abs(x), 1.0), (x + 0.07, 3.08 - 0.06 * abs(x), 1.03), 0.075, "ad", segm=4))
    # sznurek zawiązany pod brodą: supeł pośrodku i dwa zwisające końce
    for zn in (1, -1):
        cz.append(linia([(1.04 * zn, 2.03, 0.62), (0.66 * zn, 1.9, 0.98), (0.3 * zn, 1.84, 1.08), (0.0, 1.82, 1.1)], 0.048,
                        "s", segm=6, ile=11))
        cz.append(linia([(0.0, 1.82, 1.1), (0.14 * zn, 1.6, 1.14), (0.2 * zn, 1.34, 1.12)], 0.042, "s", segm=6, ile=7))
        cz.append(kula(S, (0.2 * zn, 1.36, 1.12), 0.08, "s", segm=8, n=5))
    cz.append(kula(S, (0.0, 1.82, 1.11), 0.11, "s", skala=(1.3, 1.0, 0.8), segm=10, n=6))
    return {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": SZ.GLOWA_OKRYWA}


# =========================================================================== 6. Kaptur z Sieci Rybackiej
def siec(o):
    pal = dict(o["paleta"], a="2E5A50", ad="1E3E38", aj="3F7266", c="12201E", n="C2B074", nd="8E7E4C")
    cz = _czepiec("a", "aj", "c", szczyt=4.05)
    cz.append(_rama_twarzy("n", r=0.1))
    pal["u"] = "EFA0A8"
    for zn in (1, -1):
        dol_w, dol_z, sz = (0.42 * zn, 3.86, 0.12), (1.04 * zn, 3.62, 0.12), (0.98 * zn, 4.5, 0.05)
        cz.append(loft(S, [(0.74 * zn, 3.6, 0.02), (0.84 * zn, 4.05, 0.03), sz], [0.4, 0.24, 0.03], [0.22, 0.14, 0.03], "a",
                       n=2.0, segm=14, konce=("plaski", "szpic"), ile=8, bez_decymacji=True))
        cz.append(loft(S, [(0.75 * zn, 3.75, 0.2), (0.83 * zn, 4.02, 0.17), (0.93 * zn, 4.33, 0.09)], [0.2, 0.13, 0.015],
                       [0.04, 0.035, 0.015], "u", n=2.0, segm=10, ile=6, bez_decymacji=True))
        cz.append(linia([dol_w, sz, dol_z], 0.035, "n", segm=5))

    def bok(kat, y):
        x, z = _obwod(kat, 1.19, 0.93, 2.8, -0.12)
        return (x, y, z)
    k0, k1, ile = -12.0, 192.0, 9                                              # tył i boki (przód = 270°)
    for i in range(-2, ile + 3):
        for zn in (1, -1):
            pts = []
            for j in range(5):
                kat = k0 + (k1 - k0) * i / ile + zn * 13.0 * j
                if k0 <= kat <= k1:
                    pts.append(bok(kat, 1.98 + 1.22 * j / 4.0))
            if len(pts) > 1:
                cz.append(linia(pts, 0.03, "n", segm=3))
    # oka sieci na kopule: południki i dwa równoleżniki
    for kat in range(0, 360, 30):
        cz.append(linia([p_czepy((kat + 40 * t) % 360, t, 3.18, 4.05, 1.18, 1.04, 0.01, n=2.8) for t in (0.0, 0.3, 0.55, 0.75, 0.92)],
                        0.03, "n", segm=3, ile=9))
    for t in (0.05, 0.42, 0.74):
        cz.append(linia([p_czepy(360.0 * i / 36, t, 3.18, 4.05, 1.18, 1.04, 0.012, n=2.8) for i in range(37)], 0.03, "n", segm=3))
    # postrzępiony dół: brzegowy sznur, zwisające oka i pływaki
    cz.append(linia([bok(k0 + (k1 - k0) * i / 28.0, 1.98) for i in range(29)], 0.055, "n", segm=6))
    for i in range(10):
        kat = k0 + (k1 - k0) * (i + 0.5) / 10.0
        p, q, r = bok(kat - 8, 1.98), bok(kat, 1.66 - 0.08 * (i % 2)), bok(kat + 8, 1.98)
        q = (q[0] * 1.07, q[1], q[2] * 1.07)
        cz.append(linia([p, q, r], 0.03, "n", segm=3))
        cz.append(kula(S, q, 0.06, "nd", segm=6, n=4))
    for zn in (1, -1):                                                         # luźne końce przy brodzie
        cz.append(linia([(1.0 * zn, 2.0, 0.6), (1.1 * zn, 1.68, 0.72), (1.02 * zn, 1.42, 0.74)], 0.035, "n", segm=5, ile=7))
        cz.append(kula(S, (1.02 * zn, 1.42, 0.74), 0.065, "nd", segm=6, n=4))
    return {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": SZ.GLOWA_OKRYWA, "lzej": 0.7,
            "uszy": None, "zakrywa": ["LeftEar", "RightEar"]}


# =========================================================================== 7. Opaska z Łopianu
def lopian(o):
    pal = dict(o["paleta"], z="5C8E30", zd="3E661E", zj="96C050", s="BE9458", sd="8A6834")
    cz = [petla(3.08, 0.91, 0.81, 0.085, 0.035, "zd", n=7.0),
          petla(3.13, 0.95, 0.85, 0.032, 0.032, "s", n=6.5, faluj=0.055),
          petla(3.04, 0.95, 0.85, 0.032, 0.032, "sd", n=6.5, faluj=0.055, faz=math.pi)]
    # szerokie liście łopianu: trzy po lewej stronie czoła (nad rzepem), dwa po prawej, małe z tyłu
    for p0, p1, w, t, sz in (((0.55, 3.14, 0.86), (0.95, 4.02, 0.8), 0.33, "z", (0.9, -0.4, 0)),
                             ((0.78, 3.12, 0.8), (1.66, 3.62, 0.66), 0.3, "zd", (0.5, -0.87, 0)),
                             ((0.25, 3.14, 0.9), (0.2, 3.76, 0.94), 0.24, "zj", (1.0, 0.05, 0)),
                             ((-0.62, 3.14, 0.84), (-1.25, 3.86, 0.66), 0.3, "z", (0.75, 0.66, 0)),
                             ((-0.86, 3.1, 0.7), (-1.62, 3.3, 0.4), 0.22, "zd", (0.3, 0.95, 0)),
                             ((0.5, 3.1, -0.82), (0.8, 3.55, -1.1), 0.2, "zd", (0.9, -0.4, 0))):
        cz += lisc_bl(p0, p1, w, t, "zj" if t != "zj" else "z", sz, grub=0.04, zeby=3, ciemny=t)
    q = (0.86, 2.98, 1.02)                                                    # kolczasty rzep na prawej skroni
    cz.append(kula(S, q, 0.23, "z", segm=16, n=10, tony=[{"ny": [0.35, 1.0], "ton": "zj"}]))
    for i in range(34):                                                       # kolce równo po kuli (spirala Fibonacciego)
        yy = 1.0 - 2.0 * (i + 0.5) / 34
        rr = math.sqrt(1.0 - yy * yy)
        a = i * 2.39996
        d = (rr * math.cos(a), yy, rr * math.sin(a))
        cz.append(stozek(S, tuple(q[k] + d[k] * 0.19 for k in range(3)), tuple(q[k] + d[k] * 0.34 for k in range(3)), 0.038,
                         "zj" if i % 3 == 0 else "zd", r1=0.006, segm=4))
    for dx in (-0.06, 0.1):                                                   # końce sznurka pod rzepem
        cz.append(linia([(0.88, 2.82, 1.0), (0.9 + dx, 2.55, 0.98), (0.93 + dx * 1.6, 2.32, 0.9)], 0.028, "s", segm=5, ile=7))
    return {"paleta": pal, "czesci": cz, "budzet": 4800, "uszy": None, "okrywa": (), "styka": True}


# =========================================================================== 8. Kapelusz z Gazety
def plat(p0, p1, q0, q1, ton, grub=0.028):
    """Płaski kawałek papieru: czworokąt o dolnym brzegu p0-p1 i górnym q0-q1 (ostre krawędzie, bez wałków)."""
    d = _minus(p1, p0)
    pol = [math.sqrt(sum(v * v for v in d)) / 2, max(0.012, math.sqrt(sum(v * v for v in _minus(q1, q0))) / 2)]
    return loft(S, [_miedzy(p0, p1, 0.5), _miedzy(q0, q1, 0.5)], pol, grub, ton, n=30.0, segm=8, szer=_norm(d),
                konce=("plaski", "plaski"), bez_decymacji=True)


def gazeta(o):
    pal = dict(o["paleta"], a="C6C3B9", ad="A19D92", aj="D9D6CC", k="3C3934", n="2F66C8", nd="1E468E", f="8B877F")
    cz = []
    # łódka: sześć płaskich ścian, ostre rogi na boki
    y0, y1 = 3.0, 3.46
    dol = {"L": (-1.26, y0, 0.0), "PL": (-0.88, y0, 0.98), "PP": (0.88, y0, 0.98), "P": (1.26, y0, 0.0),
           "TP": (0.88, y0, -1.0), "TL": (-0.88, y0, -1.0)}
    gor = {"L": (-1.95, y1, 0.0), "PL": (-0.98, y1, 1.13), "PP": (0.98, y1, 1.13), "P": (1.95, y1, 0.0),
           "TP": (0.98, y1, -1.15), "TL": (-0.98, y1, -1.15)}
    for u, v, ton in (("PL", "PP", "aj"), ("L", "PL", "a"), ("PP", "P", "a"), ("P", "TP", "ad"), ("TP", "TL", "a"),
                      ("TL", "L", "ad")):
        cz.append(plat(dol[u], dol[v], gor[u], gor[v], ton))
        cz.append(linia([gor[u], gor[v]], 0.02, "f", segm=4))                        # brzeg kartki
    cz.append(loft(S, [(0, 3.07, -0.02), (0, 3.3, -0.02)], [1.0, 1.02], [0.9, 0.92], "ad", n=5.0, segm=16,
                   konce=("plaski", "plaski"), bez_decymacji=True))                  # czepiec: wierzch głowy zakryty
    # stożek: cztery płaskie trójkąty z załamaniem pośrodku przodu
    yb = 3.3
    F, P, B, L, T = (0, yb, 0.94), (1.22, yb, -0.02), (0, yb, -0.96), (-1.22, yb, -0.02), (0, 4.88, -0.02)
    for u, v, ton in ((F, P, "aj"), (L, F, "a"), (P, B, "a"), (B, L, "ad")):
        cz.append(plat(u, v, T, T, ton))
    cz.append(linia([F, T], 0.018, "f", segm=4))

    def sc(bok, u, t, wys=0.04):
        """Punkt na przedniej ścianie stożka: bok +1 prawa strona kadru / -1 lewa, u 0 = załamanie, t 0 = dół."""
        rog = P if bok > 0 else L
        n_ = _norm(_iloczyn(_minus(rog, F), _minus(T, F)))
        if n_[2] < 0:
            n_ = tuple(-q for q in n_)
        q = _miedzy(_miedzy(F, rog, u), T, t)
        return tuple(q[i] + n_[i] * wys for i in range(3))
    # linijki druku (z przerwami jak słowa)
    for bok, t, u0, u1 in ((-1, 0.62, 0.12, 0.75), (-1, 0.5, 0.1, 0.9), (-1, 0.41, 0.1, 0.55), (-1, 0.41, 0.65, 0.92),
                           (-1, 0.32, 0.1, 0.92), (1, 0.33, 0.1, 0.9), (1, 0.42, 0.1, 0.6), (1, 0.42, 0.7, 0.9),
                           (-1, 0.73, 0.15, 0.7), (1, 0.72, 0.15, 0.6)):
        cz.append(linia([sc(bok, u0, t), sc(bok, u1, t)], 0.022, "k", segm=4))
    cz.append(plat(sc(1, 0.14, 0.49), sc(1, 0.74, 0.49), sc(1, 0.14, 0.66), sc(1, 0.74, 0.66), "f", grub=0.012))   # zdjęcie

    def br(u, v, a, h, wys=0.038):
        """Punkt na ścianie łódki u-v: a 0…1 wzdłuż, h 0…1 w górę."""
        p = _miedzy(_miedzy(dol[u], dol[v], a), _miedzy(gor[u], gor[v], a), h)
        n_ = _norm(_iloczyn(_minus(dol[v], dol[u]), _minus(gor[u], dol[u])))
        if n_[0] * p[0] + n_[2] * p[2] < 0:
            n_ = tuple(-q for q in n_)
        return tuple(p[i] + n_[i] * wys for i in range(3))
    cz.append(plat(br("PL", "PP", 0.07, 0.3, 0.035), br("PL", "PP", 0.36, 0.3, 0.035), br("PL", "PP", 0.07, 0.72, 0.035),
                   br("PL", "PP", 0.36, 0.72, 0.035), "f", grub=0.012))                                             # zdjęcie
    for u, v, h, a0, a1 in (("PL", "PP", 0.68, 0.46, 0.93), ("PL", "PP", 0.45, 0.46, 0.8), ("PL", "PP", 0.24, 0.46, 0.93),
                            ("PP", "P", 0.66, 0.1, 0.8), ("PP", "P", 0.4, 0.1, 0.65), ("L", "PL", 0.66, 0.25, 0.9),
                            ("L", "PL", 0.4, 0.4, 0.9)):
        cz.append(linia([br(u, v, a0, h), br(u, v, a1, h)], 0.022, "k", segm=4))
    # niebieska gumka na styku stożka i łódki: dwie pętle skrzyżowane z przodu
    for a_, b_ in ((0.085, 0.215), (0.215, 0.085)):
        m = (a_ + b_) / 2
        pts = [sc(-1, 1.0, a_, 0.055), sc(-1, 0.02, m, 0.075), sc(1, 0.02, m, 0.075), sc(1, 1.0, b_, 0.055)]
        cz.append(linia(pts, 0.048, "n", segm=6))
        cz.append(linia([pts[0], (0.0, _miedzy(F, T, m)[1], -0.98 + 1.0 * m), pts[-1]], 0.048, "n", segm=6))
    return {"paleta": pal, "czesci": cz, "budzet": 6000, "okrywa": SZ.GLOWA_WIERZCH}


# =========================================================================== 9. Hełm Króla Topieli
def topielec(o):
    pal = dict(o["paleta"], a="6C4428", ad="442A16", aj="93663A", c="24160C", z="C49448", zj="E8C070", t="2FB8AE",
               td="1C7A76", tj="8CE8DC", n="EEF8F6")
    cz = SZ.skorupa(S, "a", "aj", "c", rant="z", policzki=None, plyty=2)
    cz.append(czepa(3.16, 4.12, 1.14, 1.03, "a", tony=[{"ny": [0.7, 1.0], "ton": "aj"}]))
    cz += policzki("a", "z", wstawka="ad")
    cz.append(petla(3.22, 1.18, 1.07, 0.13, 0.055, "z", n=3.0, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    # korona: wysokie ostre zęby dookoła, z kulkami
    for kat, h, r in ((270, 1.0, 0.21), (237, 0.74, 0.18), (303, 0.74, 0.18), (207, 0.86, 0.18), (333, 0.86, 0.18),
                      (170, 0.6, 0.16), (10, 0.6, 0.16), (125, 0.55, 0.15), (55, 0.55, 0.15)):
        p = _obwod(kat, 1.17, 1.06, 2.9)
        q = _obwod(kat, 1.27, 1.16, 2.9)
        cz.append(stozek(S, (p[0], 3.24, p[1]), (q[0], 3.24 + h, q[1]), r, "z", r1=0.02, segm=4,
                         tony=[{"t": [0.55, 1.0], "ton": "zj"}]))
        if kat != 270:
            w = _obwod(kat, 1.235, 1.125, 3.0)
            cz.append(kula(S, (w[0], 3.22, w[1]), 0.07, "n", segm=8, n=4))
    zf = SZ.czolo_pkt(0.0, 3.17, 0.07)[2]                                     # oprawa świecącej perły (jak w grze)
    cz.append(kula(S, (0, 3.22, zf + 0.0), 0.2, "ad", skala=(1.0, 1.0, 0.45), segm=14, n=6))
    cz.append(stozek(S, (0.0, 3.08, 1.12), (0.0, 2.93, 1.1), 0.09, "z", r1=0.02, segm=6))
    # duże płetwy na skroniach: trzy promienie i błona
    for tip in ((1.98, 3.55, -0.2), (2.12, 2.98, -0.25), (1.82, 2.34, -0.15)):
        cz += obie(stozek(S, (1.1, 2.72, -0.02), tip, 0.075, "td", r1=0.02, segm=6))
    for a0, a1 in (((1.98, 3.55, -0.2), (2.12, 2.98, -0.25)), ((2.12, 2.98, -0.25), (1.82, 2.34, -0.15))):
        m = _miedzy(a0, a1, 0.5)
        m = (m[0] - 0.14, m[1], m[2])
        for p1 in (_miedzy(a0, m, 0.5), m, _miedzy(a1, m, 0.5)):
            cz += obie(loft(S, [(1.08, 2.72, -0.05), _miedzy((1.08, 2.72, -0.05), p1, 0.6), p1], [0.08, 0.2, 0.09],
                            [0.03, 0.03, 0.02], "t", n=2.0, segm=8, szer=_norm(_iloczyn((0, 0, 1), _minus(p1, (1.08, 2.72, -0.05)))),
                            bez_decymacji=True, ile=7, tony=[{"t": [0.6, 1.0], "ton": "tj"}]))
    # grzebień: wachlarz płetw od czoła na kark
    for i, (baza, tip) in enumerate((((0.3, 3.9), (0.45, 4.62)), ((0.02, 4.02), (-0.02, 4.9)), ((-0.3, 3.96), (-0.55, 4.82)),
                                     ((-0.56, 3.8), (-1.02, 4.48)), ((-0.76, 3.55), (-1.3, 3.95)))):
        cz.append(stozek(S, (0, baza[0 + 1], baza[0]), (0, tip[1], tip[0]), 0.065, "td", r1=0.015, segm=6))
    fala = [(0.45, 4.62), (-0.02, 4.9), (-0.55, 4.82), (-1.02, 4.48), (-1.3, 3.95)]
    for a0, a1 in zip(fala, fala[1:]):
        m = ((a0[0] + a1[0]) / 2 * 0.9, (a0[1] + a1[1]) / 2 - 0.14)
        for p1 in (((a0[0] + m[0]) / 2, (a0[1] + m[1]) / 2), m, ((a1[0] + m[0]) / 2, (a1[1] + m[1]) / 2)):
            cz.append(loft(S, [(0, 3.7, -0.15), (0, 3.7 + (p1[1] - 3.7) * 0.6, -0.15 + (p1[0] + 0.15) * 0.6), (0, p1[1], p1[0])],
                           [0.03, 0.03, 0.02], [0.14, 0.2, 0.08], "t", n=2.0, segm=8, szer=(1, 0, 0), bez_decymacji=True,
                           ile=7, tony=[{"y": [4.3, 6.0], "ton": "tj"}]))
    return {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": SZ.GLOWA_OKRYWA, "lzej": 0.6}


# =========================================================================== 10. Hełm Strażnika Gaju
def straznik(o):
    pal = dict(o["paleta"], g="E09A2A", gd="A86812", gj="FFD266", b="8A5A2C", bd="5A3816", bj="B98548", l="55A534",
               ld="357A22", lj="8FCE4E", e="BFF7C8")
    cz = SZ.skorupa(S, "g", "gj", "gd", rant="gd", policzki=None, plyty=0)
    y0, sz, a, b = 3.14, 4.28, 1.13, 1.02
    cz.append(czepa(y0, sz, a, b, "g", tony=[{"ny": [0.7, 1.0], "ton": "gj"}]))
    for kat in (250, 290, 215, 325, 90):                                       # złote żebra kopuły
        cz.append(linia([p_czepy(kat if t < 0.5 else kat, t, y0, sz, a, b, 0.02) for t in (0.05, 0.3, 0.55, 0.75, 0.93)],
                        0.04, "gj", segm=5, ile=9))
    cz += policzki("g", "gj", wstawka="gd")
    cz.append(petla(3.2, 1.16, 1.05, 0.085, 0.05, "gd", n=3.0, tony=[{"ny": [0.4, 1.0], "ton": "g"}]))
    for zn in (1, -1):                                                         # brwi w skrzydło: od nosala w górę na skroń
        cz.append(loft(S, [(0.0, 3.0, 1.1), (0.4 * zn, 3.2, 1.11), (0.92 * zn, 3.3, 0.9), (1.24 * zn, 3.66, 0.5)],
                       [0.05, 0.085, 0.085, 0.02], [0.05, 0.06, 0.06, 0.02], "gj", segm=8, ile=11, bez_decymacji=True))
    cz.append(stozek(S, (0.0, 3.08, 1.12), (0.0, 2.93, 1.1), 0.09, "g", r1=0.02, segm=6))
    zf = SZ.czolo_pkt(0.0, 3.47, 0.0)[2]                                       # oprawa szmaragdu z runą
    cz.append(kula(S, (0, 3.47, zf - 0.03), 0.3, "gj", skala=(0.78, 1.0, 0.24), segm=4, n=4))
    # poroże: brązowe gałęzie z dwiema odnogami
    kora = [{"t": [0.0, 0.18], "ton": "bd"}, {"ny": [0.4, 1.0], "ton": "bj"}]
    cz += obie(loft(S, [(0.56, 3.9, 0.02), (0.9, 4.3, -0.02), (1.12, 4.78, -0.06), (1.16, 5.3, -0.08)],
                    [0.13, 0.1, 0.075, 0.04], [0.13, 0.1, 0.075, 0.04], "b", segm=8, ile=11, tony=kora, bez_decymacji=True))
    cz += obie(stozek(S, (0.94, 4.36, -0.02), (1.62, 4.72, 0.02), 0.075, "b", r1=0.03, srodek=(1.36, 4.42, 0.0)))
    cz += obie(stozek(S, (1.1, 4.74, -0.05), (0.72, 5.18, -0.04), 0.06, "b", r1=0.028))
    for p0, p1, w, t in (((1.6, 4.72, 0.02), (1.96, 5.0, 0.06), 0.17, "l"), ((1.14, 5.28, -0.08), (1.34, 5.68, -0.04), 0.17, "lj"),
                         ((0.73, 5.16, -0.04), (0.5, 5.48, 0.0), 0.14, "l"), ((1.3, 4.46, 0.0), (1.6, 4.2, 0.1), 0.13, "ld")):
        for znak in (1, -1):
            q0, q1 = (p0[0] * znak, p0[1], p0[2]), (p1[0] * znak, p1[1], p1[2])
            cz += lisc_bl(q0, q1, w, t, "lj" if t != "lj" else "l", (0.7, -0.7 * znak, 0))
    # pęk dużych liści na skroniach (jak skrzydła)
    for znak in (1, -1):
        for p1, w, t in (((1.98, 3.6, 0.05), 0.27, "l"), ((2.02, 3.02, -0.05), 0.25, "ld"), ((1.72, 2.5, 0.05), 0.21, "l")):
            q1 = (p1[0] * znak, p1[1], p1[2])
            os_ = _minus(q1, (1.1 * znak, 2.95, 0.15))
            cz += lisc_bl((1.1 * znak, 2.95, 0.15), q1, w, t, "lj", _norm(_iloczyn((0, 0, 1), os_)), grub=0.04)
    return {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": SZ.GLOWA_OKRYWA, "lzej": 0.8}


# =========================================================================== 11. Czapka z Grzebieniem Papugi
def papuga(o):
    pal = dict(o["paleta"], r="E0402E", rd="B02A1E", rj="F2603E", w="F6EEDC", c="1E1612")
    cz = _czepiec("r", "rj", "rd", szczyt=4.05)
    cz.append(_rama_twarzy("rd", r=0.1, gora=3.16))
    for zn in (1, -1):                                                         # jasne łaty z dużymi oczami
        x, y, z = p_czepy(270 - zn * 33, 0.34, 3.18, 4.05, 1.18, 1.04, 0.0, n=2.8)
        cz.append(kula(S, (x, y, z - 0.02), 0.3, "w", skala=(1.0, 1.05, 0.42), rot=(0, zn * 24, 0), segm=18, n=8))
        cz.append(kula(S, (x + 0.02 * zn, y + 0.01, z + 0.11), 0.115, "c", skala=(1.0, 1.1, 0.45), rot=(0, zn * 24, 0), segm=12, n=6))
        cz.append(kula(S, (x + 0.06 * zn, y + 0.07, z + 0.165), 0.035, "w", segm=6, n=4))
    # duży zakrzywiony dziób nad czołem, czubek między oczami kota
    cz.append(loft(S, [(0, 3.5, 0.9), (0, 3.52, 1.25), (0, 3.36, 1.48), (0, 3.12, 1.5), (0, 2.92, 1.33)],
                   [0.32, 0.29, 0.22, 0.13, 0.02], [0.3, 0.27, 0.21, 0.12, 0.02], "y", n=2.0, segm=16,
                   konce=("kopula", "szpic"), kopula=0.5, ile=13, bez_decymacji=True,
                   tony=[{"t": [0.0, 0.3], "ton": "k"}, {"t": [0.82, 1.0], "ton": "kd"}]))
    cz.append(loft(S, [(0, 3.26, 0.98), (0, 3.16, 1.2), (0, 3.04, 1.28)], [0.19, 0.13, 0.02], [0.1, 0.08, 0.02], "kd",
                   segm=10, konce=("kopula", "szpic"), ile=7, bez_decymacji=True))
    pal["u"] = "F0A6B4"
    cz += uszka("r", "u", dz=0.06)
    # pióropusz: od czerwieni przez żółć i zieleń po błękit i fiolet na karku
    for baza, czub, ton, w in (((0.12, 3.98, 0.2), (0.3, 4.82, 0.12), "r", 0.21), ((-0.12, 4.0, 0.02), (-0.34, 4.92, -0.18), "y", 0.23),
                               ((0.08, 4.0, -0.24), (0.1, 4.78, -0.72), "r", 0.21), ((-0.14, 3.92, -0.45), (-0.55, 4.55, -1.08), "g", 0.22),
                               ((0.1, 3.72, -0.72), (0.2, 4.1, -1.42), "n", 0.21), ((-0.1, 3.42, -0.85), (-0.3, 3.55, -1.55), "f", 0.2)):
        cz += lisc_bl(baza, czub, w, ton, "y" if ton != "y" else "o", (1.0, 0, 0), grub=0.05)
    # boczne warstwy piór od skroni w dół
    for zn in (1, -1):
        for p0, p1, w, ton in (((1.06, 3.3, -0.1), (1.62, 3.75, -0.62), 0.19, "n"), ((1.1, 3.0, -0.15), (1.55, 2.6, -0.55), 0.22, "f"),
                               ((1.14, 2.85, 0.05), (1.42, 2.15, -0.12), 0.23, "n"), ((1.14, 2.65, 0.25), (1.28, 1.82, 0.22), 0.22, "g"),
                               ((1.08, 2.45, 0.46), (1.08, 1.62, 0.55), 0.2, "y")):
            q0, q1 = (p0[0] * zn, p0[1], p0[2]), (p1[0] * zn, p1[1], p1[2])
            os_ = _minus(q1, q0)
            cz += lisc_bl(q0, q1, w, ton, "w" if ton == "n" else "y", _norm(_iloczyn((zn, 0, 0), os_)), grub=0.045)
    return {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": SZ.GLOWA_OKRYWA, "lzej": 0.8,
            "uszy": None, "zakrywa": ["LeftEar", "RightEar"]}


# =========================================================================== 12. Hełm Pancernika Ruin
def pancernik(o):
    pal = dict(o["paleta"], a="828C89", ad="555D5B", aj="AAB4AE", c="262C2A", k="D2DAD4", n="3DF0E4")
    y0, sz, a, b = 3.12, 4.2, 1.13, 1.02
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki=None, plyty=0)
    cz.append(czepa(y0, sz, a, b, "a", tony=[{"ny": [0.7, 1.0], "ton": "aj"}]))
    cz.append(petla(3.13, 1.17, 1.06, 0.15, 0.06, "aj", n=3.2, tony=[{"ny": [-1.0, -0.4], "ton": "ad"}]))     # pas z runami
    cz.append(petla(3.29, 1.185, 1.075, 0.025, 0.025, "k", n=3.2))
    cz.append(petla(2.97, 1.185, 1.075, 0.025, 0.025, "ad", n=3.2))
    # zachodzące płyty grzbietu przez środek hełmu (jak u pancernika)
    for i, t in enumerate((0.55, 0.74, 0.9)):
        for kat in (270, 90):
            if kat == 90 and t > 0.8:
                continue
            p = p_czepy(kat, t, y0, sz, a, b, 0.02)
            q = p_czepy(kat, max(0.0, t - 0.22), y0, sz, a, b, 0.07)
            cz.append(loft(S, [p, q], [0.3 - 0.03 * i, 0.38 - 0.03 * i], [0.07, 0.085], "aj" if i % 2 == 0 else "a", n=6.0,
                           segm=8, szer=(1, 0, 0), konce=("plaski", "plaski"), bez_decymacji=True,
                           tony=[{"ny": [-1.0, -0.2], "ton": "ad"}]))
            cz.append(linia([(q[0] - 0.36 + 0.03 * i, q[1], q[2]), (q[0], q[1] - 0.03, q[2] * 1.07), (q[0] + 0.36 - 0.03 * i, q[1], q[2])],
                            0.028, "k", segm=4))
    # sześciokątna płyta nad czołem z dużą runą R
    zp = 1.13
    cz.append(loft(S, [(0, 3.46, zp - 0.16), (0, 3.46, zp)], [0.45, 0.4], [0.4, 0.35], "aj", n=2.0, segm=6,
                   szer=(1, 0, 0), konce=("plaski", "plaski"), bez_decymacji=True))
    zpow = zp + 0.125                                                          # przed zaokrąglonym licem płyty
    cz += uszka("a", "c", dz=0.05)                                            # kamienne uszy pancernika
    # nosal
    cz.append(loft(S, [(0, 3.1, 1.12), (0, 2.9, 1.16), (0, 2.68, 1.1)], [0.15, 0.11, 0.025], [0.07, 0.06, 0.025], "aj",
                   n=4.0, segm=8, szer=(1, 0, 0), konce=("plaski", "szpic"), ile=7, bez_decymacji=True))
    # policzki: dwie kamienne płyty z runami, twarz i pyszczek odkryte
    cz += obie(loft(S, [(1.02, 3.05, 0.66), (1.04, 2.5, 0.76), (0.98, 1.96, 0.82)], [0.11, 0.11, 0.1], [0.27, 0.23, 0.2],
                    "a", n=5.0, segm=12, konce=("plaski", "plaski"), ile=9, bez_decymacji=True,
                    tony=[{"kat": [248, 292], "ton": "aj"}]))
    cz += obie(linia([(0.9, 3.0, 0.95), (0.9, 2.5, 1.0), (0.87, 1.98, 1.03)], 0.04, "k", segm=5, ile=7))
    cz += obie(linia([(1.14, 3.0, 0.82), (1.17, 2.5, 0.9), (1.1, 1.98, 0.95)], 0.04, "ad", segm=5, ile=7))
    for pts in (((0.62, 3.98, 0.55), (0.48, 3.8, 0.8), (0.55, 3.62, 0.9)), ((-0.8, 3.75, 0.45), (-0.62, 3.66, 0.72), (-0.7, 3.5, 0.82))):
        cz.append(linia(list(pts), 0.016, "c", segm=3))                        # pęknięcia kamienia
    SO = "Swiec_Runy"
    cz += SZ.runa(SO, lambda x, y: (x, y, zpow), "R", 0.0, 3.47, 0.2, "n", szer=0.045, grub=0.025)
    for zn, znak in ((1, "F"), (-1, "K")):
        cz += SZ.runa(SO, lambda x, y: (x, y, 1.14 - 0.16 * max(0.0, abs(x) - 0.55)), znak,
                      0.68 * zn, 3.13, 0.1, "n", szer=0.028, grub=0.022)
    for zn, znak in ((1, "T"), (-1, "Z")):
        cz += SZ.runa(SO, lambda x, y: (x, y, 0.99 + 0.06 * (3.0 - y)), znak, 1.03 * zn, 2.45, 0.19, "n", szer=0.036, grub=0.025)
    return {"paleta": pal, "czesci": cz, "budzet": 7000, "okrywa": SZ.GLOWA_OKRYWA, "swiec_nowe": True, "lzej": 0.85,
            "uszy": None, "zakrywa": ["LeftEar", "RightEar"]}


# =========================================================================== 13. Kaptur Łowcy Błędnych Ogników
def ogniki(o):
    pal = dict(o["paleta"], a="3C5A38", ad="263A26", aj="557A4C", c="070B07")
    cz = _czepiec("a", "aj", "c", szczyt=4.08)
    # głęboki brzeg otworu ze szpicem nad czołem (V jak na ikonie)
    for zn in (1, -1):
        pts = [(0.98 * zn, 2.0, 0.66), (1.06 * zn, 2.45, 0.8), (1.02 * zn, 2.98, 0.9), (0.62 * zn, 3.34, 1.03), (0.0, 3.08, 1.14)]
        cz.append(loft(S, pts, 0.13, 0.11, "a", segm=10, szer=(0, 0, 1), kopula=0.6, ile=17, bez_decymacji=True,
                       tony=[{"ny": [0.55, 1.0], "ton": "aj"}]))
        wew = [(q[0] * 0.9, q[1] - (0.02 if q[1] < 3.0 else 0.11), q[2] - 0.03) for q in pts]
        cz.append(loft(S, wew, 0.075, 0.06, "c", segm=8, szer=(0, 0, 1), kopula=0.6, ile=13, bez_decymacji=True))
    # krótki miękki czubek do tyłu
    cz.append(loft(S, [(0, 3.62, -0.3), (0, 4.0, -0.55), (0, 4.05, -0.9), (0, 3.82, -1.18)], [0.78, 0.46, 0.22, 0.03],
                   [0.62, 0.34, 0.17, 0.03], "a", n=2.2, segm=18, konce=("plaski", "szpic"), ile=11, bez_decymacji=True,
                   tony=[{"ny": [0.7, 1.0], "ton": "aj"}]))
    pal["u"] = "C98E96"
    cz += uszka("a", "u", dz=-0.05)
    # zawinięty szal na ramionach z fałdami i szpicem z przodu
    cz.append(loft(S, [(0, 1.7, -0.06), (0, 1.84, -0.06), (0, 2.02, -0.08)], [1.36, 1.3, 1.08], [1.08, 1.03, 0.86], "ad",
                   n=2.5, segm=32, konce=("plaski", "plaski"), ile=5, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.0], "ton": "a"}]))
    for y, ax, az, ton in ((1.96, 1.2, 0.99, "aj"), (1.81, 1.34, 1.08, "a")):
        cz.append(petla(y, ax, az, 0.055, 0.055, ton, n=2.6, cz=-0.06, faluj=0.04, faz=0.7))
    cz.append(loft(S, [(0, 1.8, 0.98), (0, 1.55, 1.04), (0, 1.3, 0.98)], [0.62, 0.34, 0.02], [0.07, 0.06, 0.02], "a",
                   n=2.0, segm=12, szer=(1, 0, 0), konce=("plaski", "szpic"), ile=7, bez_decymacji=True))
    # zapinka-ognik (świeci, z wersji w grze) przeniesiona z czoła na szal, żeby nie łamała szpica kaptura
    cz.append(kula(S, (0, 1.82, 1.08), 0.11, "ad", skala=(1.0, 1.0, 0.45), segm=10, n=6))
    cz.append(SZ_klejnot("Swiec_Ognik", (0, 1.82, 1.14), 0.055, 0.075, "n"))
    return {"paleta": pal, "czesci": cz, "budzet": 6000, "okrywa": SZ.GLOWA_OKRYWA, "swiec_nowe": True,
            "uszy": None, "zakrywa": ["LeftEar", "RightEar"], "zaczepy": {"Efekt_Iskry": (0.0, 1.82, 1.22)}}


def uszka(ton, srodek, dz=0.0, h=0.0):
    """Kocie uszy na wierzchu hełmu, jak na ikonie (prawdziwe uszy chowają się w kopule)."""
    cz = []
    for zn in (1, -1):
        cz.append(loft(S, [(0.72 * zn, 3.68, 0.08 + dz), (0.86 * zn, 4.14 + h, 0.1 + dz), (1.04 * zn, 4.58 + h, 0.08 + dz)],
                       [0.36, 0.23, 0.02], [0.2, 0.13, 0.02], ton, n=2.0, segm=10, konce=("plaski", "szpic"), ile=7,
                       bez_decymacji=True))
        cz.append(loft(S, [(0.74 * zn, 3.86, 0.25 + dz), (0.85 * zn, 4.12 + h, 0.22 + dz), (0.96 * zn, 4.4 + h, 0.14 + dz)],
                       [0.18, 0.12, 0.012], [0.035, 0.03, 0.012], srodek, n=2.0, segm=8, ile=6, bez_decymacji=True))
    return cz


def SZ_klejnot(siatka, srodek, r, h, ton):
    return ZG.klejnot(siatka, srodek, r, h, ton, segm=4, skala=(1.0, 1.0, 0.6))


# id przedmiotu → (zestaw, funkcja, nazwa w grze)
HELMY = {
    "las_legenda_zoladz_helm": ("las_legenda_zoladz", zoladz, "Hełm Złotego Żołędzia"),
    "bagno_komarnik_helm": ("bagno_komarnik", komarnik, "Hełm z Moskitierą"),
    "bagno_lowca_wazek_helm": ("bagno_lowca_wazek", wazek, "Gogle Ważki"),
    "dzungla_banan_helm": ("dzungla_banan", banan, "Opaska z Liścia Banana"),
    "zwiad_kaptur_z_worka": ("las_zwiad1", worek, "Kaptur z Worka po Ziemniakach"),
    "bagno_szperacz_helm": ("bagno_szperacz", siec, "Kaptur z Sieci Rybackiej"),
    "zwiad_opaska_z_lopianu": ("las_zwiad3", lopian, "Opaska z Łopianu"),
    "mag_kapelusz_z_gazety": ("las_mag2", gazeta, "Kapelusz z Gazety"),
    "legenda_krol_topieli_helm": ("legenda_krol_topieli", topielec, "Hełm Króla Topieli"),
    "las_legenda_straznik_helm": ("las_legenda_straznik", straznik, "Hełm Strażnika Gaju"),
    "dzungla_papuga_helm": ("dzungla_papuga", papuga, "Czapka z Grzebieniem Papugi"),
    "legenda_pancernik_helm": ("legenda_pancernik", pancernik, "Hełm Pancernika Ruin"),
    "legenda_lowca_ognikow_helm": ("legenda_lowca_ognikow", ogniki, "Kaptur Łowcy Błędnych Ogników"),
}


# =========================================================================== budowa
from swiat.postacie import helmy_swiatlo as HS  # noqa: E402


def _z_gry():
    from swiat.postacie import przymiarka_v3 as P
    return P._zestawy_z_gry()[0]


def _lzej(czesci, f):
    """Mniej ścianek na obwodzie brył (limit trójkątów ok. 7,8 tys. jak najcięższy hełm w grze); przy mocnym
    odchudzeniu także rzadsze pierścienie na długich, gładkich przebiegach."""
    if f >= 1.0:
        return czesci
    wyn = []
    for c in czesci:
        c = dict(c)
        g = c.get("segm", 0)
        if g >= 9:
            c["segm"] = max(7, int(round(g * f)))
        elif g >= 5 and f < 0.75:
            c["segm"] = max(4, int(round(g * f)))
        n = len(c.get("punkty", ()))
        if f < 0.75 and n >= 11:
            c["punkty"], c["a"], c["b"] = ZG.gesto(c["punkty"], c["a"], c["b"], max(9, int(round(n * 0.72))))
        wyn.append(c)
    return wyn


def przedmiot_nowy(Z, iid):
    """(stary opis z gry, nowy opis). Świecące części legend zostają takie, jak w grze."""
    zid, fn, _naz = HELMY[iid]
    stary = next(q for q in Z.opis_zestawu(zid)["przedmioty"] if q["id"] == iid)
    nowy = copy.deepcopy(stary)
    d = fn(copy.deepcopy(stary))
    nowy["paleta"] = HS.paleta(iid, d["paleta"])                 # ciepłe barwy pod światło gry
    zostaja = [] if d.get("swiec_nowe") else [c for c in nowy["czesci"] if c["siatka"] != S]
    nowy["czesci"] = _lzej(d["czesci"], d.get("lzej", 1.0)) + zostaja
    for n, kolor in d.get("neon", {}).items():                # barwa świecenia z ikony
        nowy["siatki"][n] = dict(nowy["siatki"][n], neon=kolor)
        if ((nowy.get("efekty") or {}).get("czesci") or {}).get(n):
            nowy["efekty"]["czesci"][n]["neon"] = kolor
    for n, r in d.get("ruch", {}).items():                    # części ruchome Unique na nowych miejscach
        nowy["siatki"][n] = dict(nowy["siatki"][n], ruch=r)
    for n, b in d.get("budzety", {}).items():
        nowy["siatki"][n] = dict(nowy["siatki"][n], budzet=b)
    if "zakrywa" in d:
        nowy["zakrywa"] = list(d["zakrywa"])
    if d.get("zaczepy") and nowy.get("efekty"):
        nowy["efekty"]["zaczepy"] = {k: {"pos": list(v)} for k, v in d["zaczepy"].items()}
    nowy["siatki"][S]["budzet"] = d["budzet"]
    nowy["okrywa"] = list(d["okrywa"])
    if "uszy" in d:
        nowy["uszy"] = d["uszy"]
    if d.get("styka"):                                   # opaska leży na głowie: włosy chowają się tylko na czaszce
        nowy["ukrywa"] = ("^Wlosy", "^Grzywka", "^Kosmyk", "^Pasmo")
        # kucyk, kok, irokez i warkocz wychodzą spod opaski z założenia (jak w opaskach, które są w grze)
        nowy["przechodzi"] = list(SZ.TWARZ_PRZECHODZI) + list(ZG.WLOSY_HELMU) + ["^Warkocz"]
    return Z._uzupelnij(stary), Z._uzupelnij(nowy)


def _margines(iid, pary_kat):
    """Kadr kota to stałe punkty do wysokości 4,45; wysokie hełmy dostają większy margines (ten sam dla „teraz”
    i „nowy”, żeby dało się porównać)."""
    gora = 4.45
    for katalog, prz in pary_kat:
        p = os.path.join(katalog, iid + "_siatki.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            for n, v in d.items():
                if n in prz["siatki"] and v.get("v"):
                    gora = max(gora, max(q[1] for q in v["v"]) + prz["siatki"][n]["srodek"][1])
    return max(1.06, 1.1 * (2.0 * (gora - 2.22) / 4.45))


def _koty(tmp, cialo, png, pak, pid, iid, tryb, prz, katalog, ujecia, rozmiar, margines):
    from swiat.postacie import koty_ras_v3 as B
    wyn = []
    for nazwa, kadr in ujecia:
        wyn.append({"nowy": True, "tmp": tmp, "klip": "idle", "klatka": 0, "kierunek": B.KADRY[kadr], "rozmiar": rozmiar,
                    "probki": 24, "margines": margines, "wyj": os.path.join(CACHE, "%s_%s_%s.png" % (iid, tryb, nazwa)), "blisko": False,
                    "plik_pakietu": pak, "id_modelu": pid,
                    "zbroje": [{"glb": os.path.join(katalog, prz["id"] + ".glb"), "siatki": prz["siatki"]}],
                    "ukrywa": list(prz.get("ukrywa") or ()), "zakrywa": list(prz.get("zakrywa") or ()), "uszy": prz.get("uszy")})
    return wyn


def renderuj(rasa, pary, ujecia, rozmiar=520):
    """pary: [(iid, tryb, prz, katalog)] → PNG-i w CACHE na jednym kocie rasy (jeden proces Blendera)."""
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R
    R.zaladuj(rasa)
    os.makedirs(B.CACHE, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    tmp, png, cialo = B._dane_ciala(rasa)
    p, pak = B._pakiet(rasa, tmp, nowy=True)
    koty = []
    for iid, tryb, prz, katalog in pary:
        m = _margines(iid, [(k, q) for i, _t, q, k in pary if i == iid] + [(GRA, prz)])
        koty += _koty(tmp, cialo, png, pak, p.id, iid, tryb, prz, katalog, ujecia, rozmiar, m)
    B._blender({"wyj": B.CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty, "glb": os.path.join(tmp, "x.glb")}, tmp)


def buduj(ids, stare=True, zdjecia=True):
    Z = _z_gry()
    os.makedirs(MODELE, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    pary = {i: przedmiot_nowy(Z, i) for i in ids}
    with tempfile.TemporaryDirectory(prefix="hi_") as tmp:
        Z._blender({"wyj": MODELE, "tmp": tmp,
                    "zbroje": [dict({k: v for k, v in q.items() if k != "efekty"}, ujecia=[]) for _s, q in pary.values()]}, tmp)
    for i, (_stary, q) in pary.items():
        if q.get("efekty"):
            with open(os.path.join(MODELE, i + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(q["efekty"], f, ensure_ascii=False, indent=1)
    lista = []
    if not zdjecia:                                        # sama zmiana barw: bryły te same, zdjęcia z gry
        return print("zbudowane bez zdjęć:", len(pary))
    for i, (stary, q) in pary.items():
        if stare:
            lista.append((i, "teraz", stary, GRA))
        lista.append((i, "nowy", q, MODELE))
    renderuj("czlowiek", lista, (("przod", "przod"), ("34", "34")))
    for i in ids:
        with open(os.path.join(MODELE, i + "_siatki.json"), encoding="utf-8") as f:
            d = json.load(f)
        print(i, "trójkąty:", sum(len(v["f"]) for v in d.values() if isinstance(v, dict) and "f" in v))


# =========================================================================== kontrola na kotach ras
def _sam_helm(Z, iid, nowy):
    """Zestaw z samym hełmem (kontrola nie miesza go ze zbroją); `nowy` False = wersja z gry."""
    zid = HELMY[iid][0]
    stary, n = przedmiot_nowy(Z, iid)
    prz = n if nowy else stary
    baza = Z.opis_zestawu(zid)
    nid = "hi_%s_%s" % (iid, "n" if nowy else "s")
    Z.ZESTAWY[nid] = lambda: dict(baza, id=nid, przedmioty=[copy.deepcopy(prz)])
    return nid


def kontrola(ids, tylko_nowe=False):
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R
    from swiat.postacie import pula_wojownika_stroje as PS
    Z = _z_gry()
    raport = {}
    for rasa in PS.RASY:
        R.zaladuj(rasa)
    for iid in ids:
        raport[iid] = {}
        for nowy, katalog in ((True, MODELE),) + (() if tylko_nowe else ((False, GRA),)):
            nid = _sam_helm(Z, iid, nowy)
            Z.WYNIK = katalog
            naj, poz, odsl, ru = 0.0, [], 0.0, 0.0
            for rasa in PS.RASY:
                _z, pb, r, _n, od = R._zbroja_r((rasa, nid, 5))
                for w in pb:
                    naj = max(naj, w[2])
                    poz.append((rasa,) + tuple(w[1:3]))
                for o in od:
                    odsl = max(odsl, o[2])
                for x in r:
                    ru = max(ru, x[0] if isinstance(x[0], float) else next((v for v in x if isinstance(v, float)), 0.0))
            poz.sort(key=lambda w: -w[2])
            raport[iid]["nowy" if nowy else "teraz"] = {"przebicie": round(naj, 3), "przeswit": round(odsl, 3),
                                                        "ruch": round(ru, 3), "najgorsze": poz[:4]}
        print(iid, "| nowy", raport[iid]["nowy"], "\n      teraz", {k: v for k, v in raport[iid].get("teraz", {}).items() if k != "najgorsze"}, flush=True)
    sciezka = os.path.join(WYNIK, "kontrola_7_ras.json")
    stary = json.load(open(sciezka, encoding="utf-8")) if os.path.isfile(sciezka) else {}
    for i, v in raport.items():
        stary.setdefault(i, {}).update(v)
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        json.dump(stary, f, ensure_ascii=False, indent=1)


# =========================================================================== plansze
def _czcionka(px, gruba=False):
    from PIL import ImageFont
    return ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % ("segoeuib" if gruba else "segoeui"), px)


def rasy(ids):
    from PIL import Image, ImageDraw
    from swiat.postacie import pula_wojownika_stroje as PS
    Z = _z_gry()
    pary = [(i, "r", przedmiot_nowy(Z, i)[1], MODELE) for i in ids]
    lista = list(PS.RASY)
    K = 270
    im = Image.new("RGB", (K * len(lista), (K + 26) * len(ids)), "white")
    d = ImageDraw.Draw(im)
    for c, rasa in enumerate(lista):
        renderuj(rasa, [(i, "r_" + rasa, q, k) for i, _t, q, k in pary], (("34", "34"),), K)
        for w, i in enumerate(ids):
            im.paste(Image.open(os.path.join(CACHE, "%s_r_%s_34.png" % (i, rasa))).convert("RGB").resize((K, K)), (c * K, w * (K + 26) + 26))
            d.text((c * K + 6, w * (K + 26) + 3), (HELMY[i][2] + " · " if c == 0 else "") + rasa, font=_czcionka(15), fill=(30, 30, 40))
    wyj = os.path.join(WYNIK, _plik("rasy", ids, "rasy_nowe_v2.jpg"))
    im.save(wyj, quality=90)
    print(wyj)


def plansza(ids=None):
    from PIL import Image, ImageDraw
    Z = _z_gry()
    ids = ids or list(HELMY)
    kat = {}
    for f in os.listdir(TU):
        if f.endswith("_sklep.json") or f == "sklep_przedmioty.json":
            def chodz(o):
                if isinstance(o, dict):
                    if o.get("id") and o.get("ikona"):
                        kat.setdefault(o["id"], o["ikona"])
                    for v in o.values():
                        chodz(v)
                elif isinstance(o, list):
                    for v in o:
                        chodz(v)
            chodz(json.load(open(os.path.join(TU, f), encoding="utf-8")))
    K, G = 480, 56
    W = 4 * K + 40
    tarcza = ids == list(HELMY)[:13]
    im = Image.new("RGB", (W, 120 + (len(ids) + tarcza) * (K + G)), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "Nakrycia głowy według ikon: dziś w grze i nowe modele" if _plik("p", ids, "") else "Hełmy i tarcza według ikon: teraz w grze i nowe modele", font=_czcionka(38, True), fill=(30, 30, 40))
    for c, t in enumerate(("IKONA (bez zmian)", "TERAZ W GRZE", "NOWY — przód", "NOWY — 3/4")):
        d.text((20 + c * K + 10, 76), t, font=_czcionka(26, True), fill=(120, 40, 140) if c > 1 else (90, 90, 100))
    for w, iid in enumerate(ids):
        y = 120 + w * (K + G)
        d.text((24, y + 6), "%d. %s  (%s)" % (w + 1, HELMY[iid][2], iid), font=_czcionka(28, True), fill=(30, 30, 40))
        d.rectangle((20, y + G - 8, 20 + K - 8, y + G - 8 + K - 8), fill=(214, 224, 236))
        rys = os.path.join("assets", "processed", "IkonyWojownikaLas", iid + ".png")   # malowana ikona z gry
        if os.path.isfile(os.path.join(REPO, rys)):
            kat[iid] = rys
        if iid in kat:
            ik = Image.open(os.path.join(REPO, kat[iid])).convert("RGBA")
            ik = ik.crop(ik.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox())
            r = (K - 60) / float(max(ik.size))
            ik = ik.resize((int(ik.width * r), int(ik.height * r)), Image.LANCZOS)
            im.paste(ik, (20 + (K - 8 - ik.width) // 2, y + G - 8 + (K - 8 - ik.height) // 2), ik)
        else:
            d.text((60, y + G + K // 2 - 40), "brak ikony", font=_czcionka(34, True), fill=(90, 90, 100))
        for c, n in enumerate(("teraz_34", "nowy_przod", "nowy_34"), 1):
            p = os.path.join(CACHE, "%s_%s.png" % (iid, n))
            im.paste(Image.open(p).convert("RGB").resize((K - 8, K - 8), Image.LANCZOS), (20 + c * K, y + G - 8))
    if tarcza:                                             # 14. sztuka: tarcza bez przebudowy (model w grze jest wierny)
        from swiat.postacie import bronie_ikony_v4 as J, bronie_ikony_v4_tarcze as TA
        TA.podglad(["tarcza_zwiniety_pancernik"], bok=K - 8)
        pod = Image.open(os.path.join(J.TMP, "podglad_tarcze.png")).convert("RGB")
        y, b = 120 + len(ids) * (K + G), K - 8
        d.text((24, y + 6), "14. Zwinięty Pancernik  (tarcza_zwiniety_pancernik) — BEZ PRZEBUDOWY: model w grze zgodny z ikoną",
               font=_czcionka(28, True), fill=(30, 30, 40))
        for c, (nr, t) in enumerate(((0, ""), (2, "w grze, 3/4"), (1, "w grze, lico"), (3, "w grze, bok"))):
            im.paste(pod.crop((nr * b, 0, (nr + 1) * b, b)), (20 + c * K, y + G - 8))
            d.text((28 + c * K, y + G - 4), t, font=_czcionka(20), fill=(90, 90, 100))
    wyj = os.path.join(WYNIK, _plik("porownanie", ids, "porownanie_v2.jpg"))
    im.save(wyj, quality=88)
    print(wyj, im.size)


# =========================================================================== wdrożenie (tylko po „tak” Pawła)
def wdroz(etap, ids, reszta=()):
    """Jak helmy_nowe.wdroz: skrypt wdrożenia zbroi (zbroje_gladkie_roblox.py) z katalogiem wyniku ustawionym na nowe
    modele — nowy zasób i podmiana samego hełmu; poprzedni zasób zostaje w zbroje_gladkie_zasoby.json."""
    from swiat.postacie import zbroje_gladkie_roblox as ZR
    Z = _z_gry()
    for iid in ids:
        zid = HELMY[iid][0]
        _stary, nowy = przedmiot_nowy(Z, iid)
        z = Z.opis_zestawu(zid)                            # policzony od razu: helmy_nowe też podmienia zestawy w locie
        z["przedmioty"] = [nowy if q["id"] == iid else q for q in z["przedmioty"]]
        Z.ZESTAWY[zid] = lambda z=z: copy.deepcopy(z)
    Z.WYNIK = MODELE
    stary_argv = sys.argv
    try:
        for iid in ids:
            dodatki = list(reszta)
            if etap == "wgraj" and "--nowa-wersja" not in dodatki:
                dodatki.append("--nowa-wersja")
            sys.argv = ["zbroje_gladkie_roblox.py", etap, HELMY[iid][0], "--tylko", iid] + dodatki
            ZR.main()
    finally:
        sys.argv = stary_argv


def _dopnij():
    """Seria druga (helmy_ikony_2.py): nowe wpisy do HELMY."""
    from swiat.postacie import helmy_ikony_2 as H2
    HELMY.update(getattr(H2, "HELMY", {}))
    if hasattr(H2, "HELMY"):                                # przy imporcie w kółko seria 2 bywa w połowie
        from swiat.postacie import helmy_ikony_3 as H3      # seria trzecia: stare „wiadra”
        HELMY.update(getattr(H3, "HELMY", {}))


def _plik(nazwa, ids, inaczej):
    """Nazwa planszy według serii: 3 → *_33.jpg, 2 → *_26.jpg."""
    from swiat.postacie import helmy_ikony_3 as H3
    if all(i in H3.HELMY for i in ids):
        return nazwa + "_33.jpg"
    return nazwa + "_26.jpg" if _seria(ids) else inaczej


def _seria(ids):
    from swiat.postacie import helmy_ikony_2 as H2
    return all(i in H2.HELMY for i in ids)


_dopnij()


def main(argv):
    cmd, arg = argv[0], [a for a in argv[1:] if a in HELMY]
    ids = arg or list(HELMY)
    if cmd == "buduj":
        buduj(ids, stare="--bez-starych" not in argv, zdjecia="--bez-zdjec" not in argv)
    elif cmd == "kontrola":
        kontrola(ids, "--tylko-nowe" in argv)
    elif cmd == "rasy":
        rasy(ids)
    elif cmd == "plansza":
        plansza(ids)
    elif cmd == "wdroz":
        i = argv.index("--studio") if "--studio" in argv else len(argv)
        wdroz(argv[1], arg or (list(HELMY) if "wszystkie" in argv else sys.exit("podaj id albo „wszystkie”")), argv[i:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
