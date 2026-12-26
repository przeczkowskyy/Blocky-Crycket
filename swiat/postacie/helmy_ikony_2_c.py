# -*- coding: utf-8 -*-
"""Partia C nakryć głowy (dopinana przez helmy_ikony_2.HELMY). Układ świata jak w helmy_ikony_2."""
import math

from swiat.postacie.helmy_ikony import S, SZ, kula, loft, stozek, linia, petla, _obwod, uszka
from swiat.postacie.helmy_ikony_2 import (mesh, rondo, stozkowy, Kaptur, szal, uszy_male, zwis, wynik, kopulka)


def kol(c, a, b, od=0.0, do=360.0, n=32, r=0.03, ton="ad", segm=5):
    """Wałek/szew po obwodzie czaszy `c` (funkcja punkt(kąt, q)) od q=a do q=b."""
    return linia([c(od + (do - od) * i / float(n), a + (b - a) * i / float(n)) for i in range(n + 1)], r, ton, segm=segm)


def szew(c, k, q0=0.05, q1=0.97, r=0.025, ton="ad"):
    return linia([c(k, q0 + (q1 - q0) * i / 8.0, 0.012) for i in range(9)], r, ton, segm=5, ile=9)


def pierscien(p, r, gr, ton, sx=1.0, n=20):
    """Pionowy pierścień w płaszczyźnie XY (rama szkieł, lupa)."""
    pts = [(p[0] + r * sx * math.cos(2 * math.pi * i / n), p[1] + r * math.sin(2 * math.pi * i / n), p[2])
           for i in range(n + 1)]
    return linia(pts, gr, ton, segm=8)


def uszy_w(ton, srodek="u", dy=0.1, dx=0.04, s=1.05, dz=0.0):
    """Uszy z ikony wystające przez główkę kapelusza (prawdziwe uszy kota są wtedy ukryte)."""
    cz = uszka(ton, srodek, dz=dz, h=-0.04)
    for c in cz:
        zn = 1.0 if c["punkty"][0][0] > 0 else -1.0
        c["punkty"] = [[q[0] + dx * zn, q[1] + dy, q[2]] for q in c["punkty"]]
        for klucz in ("a", "b"):
            if isinstance(c.get(klucz), list):
                c[klucz] = [v * s for v in c[klucz]]
    return cz


def krata(c, k, q, ton="ad"):
    cz = []
    for d in (-1, 1):
        cz.append(linia([c(k - 9, q + d * 0.05 - 0.04, 0.02), c(k + 9, q + d * 0.05 + 0.04, 0.02)], 0.018, ton, segm=4))
        cz.append(linia([c(k + d * 4 + 3, q - 0.1, 0.02), c(k + d * 4 - 3, q + 0.1, 0.02)], 0.018, ton, segm=4))
    return cz


# --------------------------------------------------------------------------- trzcinowy
def warstwa(y_g, r_g, y_d, r_d, ton, spod, zab=0.07, n=46, cz=-0.02, tony=None):
    """Warstwa słomianego stożka z postrzępionym dolnym brzegiem."""
    v, f = [], []
    for j, (y, r, z_) in enumerate(((y_g, r_g, 0.0), ((y_g + y_d) / 2 + 0.03, (r_g + r_d) / 2 + 0.03, 0.0),
                                    (y_d, r_d, 1.0), (y_d - 0.03, r_d - 0.12, 0.6), (y_g - 0.14, r_g * 0.9, 0.0))):
        for i in range(n):
            s = (1.0 if i % 2 else -1.0) * (1.0 + 0.5 * math.sin(i * 2.3)) * z_
            x, z = _obwod(360.0 * i / n, r * (1 + 0.025 * s), r * 0.92 * (1 + 0.025 * s), 2.2, cz)
            v.append((x, y + zab * s, z))
    for j in range(4):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append([a, b, b + n, a + n])
    g = len(v)
    v.append((0.0, y_g + 0.02, cz))
    for i in range(n):
        f.append([g, (i + 1) % n, i])
    return mesh(v, f, ton, [{"ny": [-1.0, -0.4], "ton": spod}] + (tony or []))


def trzcinowy(o):
    pal = dict(o["paleta"], a="D2AE58", aj="EBCB80", ad="9A7A36")
    cz = []
    for y_g, r_g, y_d, r_d, ton in ((3.58, 1.12, 3.14, 1.86, "a"), (3.98, 0.68, 3.5, 1.28, "aj"),
                                    (4.3, 0.24, 3.9, 0.84, "a")):
        cz.append(warstwa(y_g, r_g, y_d, r_d, ton, "ad"))
        for i in range(14):                                                      # źdźbła plecionki
            k = 25.7 * i + (7 if ton == "aj" else 0)
            pts = []
            for t in (0.12, 0.5, 0.86):
                r = r_g + (r_d - r_g) * t + 0.045
                kk = k + (7 if i % 2 else -7) * (t - 0.5) * 2
                x, z = _obwod(kk, r, r * 0.92, 2.2, -0.02)
                pts.append((x, y_g + (y_d - y_g) * t + 0.035, z))
            cz.append(linia(pts, 0.022, "ad", segm=4, ile=5))
    cz.append(petla(3.6, 1.16, 1.07, 0.06, 0.05, "s", n=2.2, segm=8, faluj=0.012))
    cz.append(loft(S, [(0, 4.24, -0.02), (0, 4.42, -0.02), (0, 4.5, -0.02)], [0.24, 0.14, 0.17], [0.22, 0.13, 0.16],
                   "a", segm=14, konce=("plaski", "plaski"), bez_decymacji=True))       # chochoł
    cz.append(petla(4.42, 0.16, 0.15, 0.06, 0.04, "p", n=2.0, segm=7))
    for dx, dz, h in ((0, 0, 0.55), (-0.3, 0.05, 0.36), (0.3, 0.02, 0.4), (0.06, 0.22, 0.3), (-0.08, -0.22, 0.34)):
        cz.append(loft(S, [(0, 4.46, -0.02), (dx * 0.5, 4.5 + h * 0.6, dz * 0.6), (dx, 4.5 + h, dz)],
                       [0.1, 0.095, 0.012], [0.08, 0.07, 0.012], "aj", segm=8, konce=("plaski", "szpic"), ile=7,
                       bez_decymacji=True))
    cz += uszy_w("a", dy=0.02, dx=0.12, dz=0.12)
    return wynik(pal, cz, ukryte_uszy=True)


# --------------------------------------------------------------------------- poszukiwacz
def poszukiwacz(o):
    pal = dict(o["paleta"], a="C4A266", aj="DEC088", ad="94763F", b="80683A", bj="9C8450", bd="56421E", n="BEE6F6",
               m="B8C0C4", md="6E767A", mj="E4EAEC", s="8A4A28")

    def y_out(k):
        return 3.22 + 0.08 * math.cos(math.radians(2 * k))
    cz, _na = rondo("a", "ad", r_out=(1.8, 1.68), y_in=3.36, y_out=y_out, grub=0.1, n=56, brzeg="aj", gr_brzeg=0.07)
    czesc, c = kopulka(3.14, 4.34, 1.12, 1.04, "a", p=2.3, tony=[{"ny": [0.8, 1.0], "ton": "aj"}])
    cz.append(czesc)
    for k in (270, 325, 215, 25, 90, 155):
        cz.append(szew(c, k, 0.3, 0.98))
    cz.append(kula(S, (0, 4.36, -0.03), 0.14, "aj", skala=(1.0, 0.65, 1.0), segm=12, n=7))
    cz.append(petla(3.55, 1.13, 1.05, 0.15, 0.05, "b", n=2.3, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    cz.append(petla(3.41, 1.17, 1.09, 0.022, 0.022, "bd", n=2.3, segm=5))
    p = c(236, 0.5, 0.03)
    cz.append(kula(S, p, 0.085, "md", segm=8, n=6))
    cz.append(kula(S, (p[0] - 0.02, p[1], p[2] + 0.06), 0.045, "mj", segm=6, n=4))
    # duża lupa na kółku pod rondem, z boku (nie przy pyszczku)
    x, z = -1.66, 0.62
    cz.append(pierscien((x, 3.06, z), 0.13, 0.035, "md"))
    cz.append(stozek(S, (x, 2.95, z), (x, 2.62, z), 0.075, "s", r1=0.09, segm=10))
    cz.append(pierscien((x, 2.24, z), 0.36, 0.085, "m"))
    cz.append(kula(S, (x, 2.24, z), 0.34, "n", skala=(1.0, 1.0, 0.22), segm=18, n=10))
    cz.append(kula(S, (x - 0.12, 2.38, z + 0.08), 0.075, "mj", segm=8, n=5))
    cz += uszy_w("a", dy=0.08, dx=0.08)
    return wynik(pal, cz, ukryte_uszy=True)


# --------------------------------------------------------------------------- influencer
def influencer(o):
    pal = dict(o["paleta"], a="B8946A", aj="D4B48C", ad="86643E", b="5C3A28", bj="7C5238", bd="3A2216", k="2E3A52",
               kj="6E86AE", w="F4F8FF", p="6E4E36")

    def y_out(k):
        d = math.sin(math.radians(k - 270))
        return 3.02 + 0.2 * max(0.0, math.cos(math.radians(k - 270))) ** 2 + 0.03 * d
    cz, _na = rondo("a", "p", r_out=(1.72, 1.56), y_in=3.4, y_out=y_out, grub=0.11, n=56, brzeg="ad", gr_brzeg=0.07,
                    tony=[{"ny": [0.9, 1.0], "ton": "aj"}])
    czesc, c = kopulka(3.14, 4.26, 1.13, 1.05, "a", p=2.6, tony=[{"ny": [0.82, 1.0], "ton": "aj"}])
    cz.append(czesc)
    for k in (270, 345, 195):
        cz.append(szew(c, k, 0.55, 0.98))
    cz.append(petla(3.52, 1.14, 1.06, 0.1, 0.045, "p", n=2.6))
    y, z = 3.66, 1.18
    for zn in (1, -1):                                                           # okulary na czole
        x = 0.47 * zn
        cz.append(loft(S, [(x, y, z - 0.06), (x, y, z + 0.06)], [0.36, 0.34], [0.23, 0.21], "k", n=4.0, segm=24,
                       konce=("plaski", "plaski"), bez_decymacji=True))
        ram = []
        for i in range(25):
            t = 2 * math.pi * i / 24
            co, si = math.cos(t), math.sin(t)
            ram.append((x + 0.38 * math.copysign(abs(co) ** 0.5, co), y + 0.25 * math.copysign(abs(si) ** 0.5, si), z + 0.04))
        cz.append(linia(ram, 0.065, "bd", segm=8))
        cz.append(linia([(x - 0.2, y + 0.02, z + 0.085), (x - 0.04, y + 0.13, z + 0.085)], 0.035, "w", segm=6))
        cz.append(linia([(0.84 * zn, y + 0.08, z), (1.14 * zn, y + 0.08, 0.82), (1.19 * zn, y + 0.02, 0.2),
                         (1.14 * zn, y - 0.08, -0.3)], 0.06, "bd", segm=6, ile=9))
    cz.append(linia([(-0.12, y + 0.1, z + 0.05), (0, y + 0.17, z + 0.06), (0.12, y + 0.1, z + 0.05)], 0.05, "bd", segm=6))
    cz += uszy_w("a", dy=0.02, dx=0.08, dz=-0.2)
    return wynik(pal, cz, ukryte_uszy=True)


# --------------------------------------------------------------------------- daktyle
def owoc(p, r, ton, tony=None, wys=1.5, n=7, m=5):
    """Gładki, podłużny daktyl (siatka bez decymacji, żeby nie robił się kanciasty)."""
    v, f = [(p[0], p[1] - r * wys, p[2])], []
    for j in range(1, m):
        a = math.pi * j / m
        for i in range(n):
            b = 2 * math.pi * i / n
            v.append((p[0] + r * math.sin(a) * math.cos(b), p[1] - r * wys * math.cos(a), p[2] + r * math.sin(a) * math.sin(b)))
    g = len(v)
    v.append((p[0], p[1] + r * wys, p[2]))
    for i in range(n):
        k = (i + 1) % n
        f.append([0, 1 + i, 1 + k])
        for j in range(m - 2):
            a_, b_ = 1 + j * n, 1 + (j + 1) * n
            f.append([a_ + i, b_ + i, b_ + k, a_ + k])
        f.append([1 + (m - 2) * n + i, g, 1 + (m - 2) * n + k])
    return mesh(v, f, ton, tony)


def daktyle(o):
    pal = dict(o["paleta"], a="E2B766", aj="F5D690", ad="AC8240", d="8A2E1E", dj="C05A3C", dd="54150C", s="C9A060",
               sd="8A6830", l="B08A50")

    def strzep(k):
        p = 1.0 + 0.025 * math.sin(math.radians(17 * k)) + 0.018 * math.sin(math.radians(29 * k + 40))
        for kat, gl in ((205, 0.11), (330, 0.09), (38, 0.08), (148, 0.1)):
            d = abs(((k - kat + 180) % 360) - 180)
            p -= gl * max(0.0, 1.0 - d / 8.0)
        return p

    def y_out(k):
        return 3.17 + 0.07 * math.sin(math.radians(3 * k + 60))
    cz, na = rondo("a", "ad", r_out=(1.92, 1.72), y_in=3.32, y_out=y_out, grub=0.09, promien=strzep, n=54, brzeg="l")
    czesc, c = kopulka(3.14, 4.25, 1.12, 1.04, "a", p=2.3, tony=[{"ny": [0.8, 1.0], "ton": "aj"}])
    cz.append(czesc)
    cz.append(petla(3.54, 1.13, 1.05, 0.14, 0.05, "s", n=2.3, tony=[{"ny": [0.4, 1.0], "ton": "aj"}]))
    for y in (3.41, 3.68):
        cz.append(petla(y, 1.165, 1.085, 0.022, 0.022, "sd", n=2.3, faluj=0.012, segm=5))
    cz += krata(c, 243, 0.62) + krata(c, 315, 0.42) + krata(c, 30, 0.55)
    for k in (250, 312):
        cz += [linia([na(k - 8, 0.62, 0.02), na(k + 4, 0.86, 0.02)], 0.02, "sd", segm=4),
               linia([na(k + 4, 0.62, 0.02), na(k - 8, 0.86, 0.02)], 0.02, "sd", segm=4)]
    for zn in (1, -1):                                                           # pęki daktyli z boków ronda
        x, z = 1.74 * zn, 0.3
        cz.append(linia([(x, 3.2, z), (x + 0.03 * zn, 2.85, z + 0.02), (x, 2.55, z)], 0.035, "sd", segm=6))
        for dx, dy, dz in ((-0.15, 2.68, 0.0), (0.15, 2.66, 0.04), (0.0, 2.55, 0.16), (-0.17, 2.34, 0.08),
                           (0.16, 2.32, 0.08), (0.0, 2.24, -0.04), (0.0, 2.03, 0.1)):
            cz.append(owoc((x + dx * zn, dy, z + dz), 0.125, "d",
                           tony=[{"ny": [0.45, 1.0], "ton": "dj"}, {"ny": [-1.0, -0.5], "ton": "dd"}]))
    K = Kaptur(T=3.45, dol=2.12, czolo=3.2, otw=112, a=1.05, b=0.97, faldy=0.03, kopula=(3.15, 2.4))
    cz += K.czesci("a", "ad", n=28, m=6)
    cz += uszy_w("a", dy=0.06, dx=0.08)
    return wynik(pal, cz, ukryte_uszy=True)


# --------------------------------------------------------------------------- plażowicz
def parasolka(srodek, r, h, pochyl):
    """Parasolka z 8 klinów na zmianę dwubarwnych, przechylona w bok o `pochyl` radianów."""
    cz = []
    cs, sn = math.cos(pochyl), math.sin(pochyl)

    def w(x, y, z):
        return (srodek[0] + x * cs - y * sn, srodek[1] + x * sn + y * cs, srodek[2] + z)
    for i in range(8):
        v, f = [w(0, h, 0)], []
        for fr, dy in ((0.55, h * 0.68), (1.0, 0.0)):
            for j in range(4):
                a = math.radians(45.0 * (i + j / 3.0))
                wys = dy + (0.07 if (fr == 1.0 and j in (1, 2)) else 0.0)
                v.append(w(r * fr * math.cos(a), wys, r * fr * math.sin(a)))
        v.append(w(0, h * 0.45, 0))
        for j in range(3):
            f.append([0, 2 + j, 1 + j])
            f.append([1 + j, 2 + j, 6 + j, 5 + j])
            f.append([9, 5 + j, 6 + j])
        cz.append(mesh(v, f, "t" if i % 2 else "r", [{"ny": [-1.0, -0.3], "ton": "td"}] if i % 2 else
                       [{"ny": [-1.0, -0.3], "ton": "rd"}]))
    cz.append(kula(S, w(0, h + 0.05, 0), 0.07, "c", segm=8, n=5))
    return cz


def plazowicz(o):
    pal = dict(o["paleta"], a="EE9A74", aj="FFBC98", ad="BE6E4E", t="76C8AC", tj="A8E4CC", td="4A8E76", r="E8685A",
               rd="A83C34", c="B88A50")

    def y_out(k):
        return 3.14 + 0.13 * math.sin(math.radians(2 * k + 25))
    cz, _na = rondo("a", "ad", r_out=(1.92, 1.7), y_in=3.32, y_out=y_out, grub=0.11, n=64, brzeg="ad",
                    tony=[{"ny": [0.94, 1.0], "ton": "aj"}])
    os_ = [(0, 3.14, -0.02), (0, 3.6, -0.05), (-0.03, 4.02, -0.12), (0.08, 4.44, -0.18), (0.36, 4.74, -0.2),
           (0.74, 4.8, -0.2), (1.14, 4.64, -0.2)]
    cz.append(stozkowy(os_, [1.14, 0.9, 0.68, 0.5, 0.33, 0.2, 0.06], "a", segm=28, ile=26,
                       tony=[{"ny": [0.75, 1.0], "ton": "aj"}]))
    cz.append(petla(3.54, 1.07, 0.99, 0.19, 0.07, "t", n=2.6, faluj=0.02, tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))
    cz.append(petla(3.66, 1.04, 0.96, 0.022, 0.022, "td", n=2.6, faluj=0.03, segm=5))
    cz.append(linia([(-0.86, 3.5, 0.55), (-1.34, 4.2, 0.55), (-1.7, 4.72, 0.55)], 0.04, "c", segm=8))
    cz += parasolka((-1.66, 4.54, 0.55), 0.76, 0.42, 0.55)
    K = Kaptur(T=3.45, dol=2.05, czolo=3.2, otw=110, a=1.06, b=0.98, faldy=0.05, kopula=(3.15, 2.4))
    cz += K.czesci("a", "ad", n=36, m=7)
    cz += uszy_w("a", dy=0.02, dx=0.1, dz=0.14)
    return wynik(pal, cz, ukryte_uszy=True)


# --------------------------------------------------------------------------- latawiec
def latawiec(o):
    pal = dict(o["paleta"], a="F07A62", aj="FF9C86", ad="B8503C", t="68C4A8", tj="96E0C8", td="3A8A72", y="F0C050",
               yj="FFDA80", q="62A4D8", qj="94C6EE", qd="3E72A0", c="4A3426", g="E89A70", gj="F6B894")
    cz = []
    kliny = (("t", "tj"), ("q", "qj"), ("a", "aj"), ("t", "tj"), ("a", "aj"), ("y", "yj"))
    c = None
    for i, (ton, j) in enumerate(kliny):                                         # sześć klinów czapki
        od = 240.0 + 60.0 * i
        czesc, c = kopulka(3.14, 4.3, 1.15, 1.07, ton, p=2.3, od=od, do=od + 60.0, n=42, m=11, tony=[{"ny": [0.8, 1.0], "ton": j}])
        cz.append(czesc)
    for i in range(6):
        k = 240.0 + 60.0 * i
        cz.append(szew(c, k, 0.0, 0.98, 0.022, "c"))
        for q in (0.2, 0.43, 0.66):                                        # ściegi w poprzek szwu
            cz.append(linia([c(k - 5.5, q, 0.03), c(k + 5.5, q, 0.03)], 0.02, "c", segm=4))
    cz.append(kula(S, (0, 4.32, -0.03), 0.15, "y", skala=(1.0, 0.7, 1.0), segm=12, n=7))
    cz.append(petla(3.22, 1.16, 1.08, 0.08, 0.04, "g", n=2.3, segm=8))
    # daszek
    v, f, n, m = [], [], 20, 5
    for d in (0.0, -0.09):
        for j in range(m + 1):
            t = j / float(m)
            for i in range(n + 1):
                k = 222.0 + 96.0 * i / n
                x0, z0 = _obwod(k, 1.1, 1.02, 2.3, -0.03)
                wys = math.sin(math.pi * i / n) ** 0.6
                v.append((x0 * (1 + 0.1 * t), 3.38 - 0.16 * t * t - 0.06 * (1 - wys) + d, z0 + 0.86 * t * wys))
    W, R = (m + 1) * (n + 1), n + 1
    for j in range(m):
        for i in range(n):
            a = j * R + i
            f.append([a, a + 1, a + R + 1, a + R])
            f.append([W + a, W + a + R, W + a + R + 1, W + a + 1])
    for i in range(n):
        for j in (0, m):
            a = j * R + i
            f.append([a, W + a, W + a + 1, a + 1])
    for j in range(m):
        for i in (0, n):
            a = j * R + i
            f.append([a, a + R, W + a + R, W + a])
    cz.append(mesh(v, f, "g", [{"ny": [0.5, 1.0], "ton": "gj"}, {"ny": [-1.0, -0.4], "ton": "ad"}]))
    cz.append(linia([v[m * R + i] for i in range(R)], 0.055, "a", segm=8))
    for zn in (1, -1):                                                           # miękkie nauszniki z tyłu boków
        cz.append(loft(S, [(1.02 * zn, 3.3, -0.12), (1.06 * zn, 2.8, -0.14), (1.0 * zn, 2.28, -0.1)], [0.1, 0.1, 0.07],
                       [0.56, 0.46, 0.2], "t", n=2.4, segm=18, konce=("kopula", "kopula"), kopula=0.7, ile=11,
                       bez_decymacji=True, tony=[{"ny": [-1.0, -0.4], "ton": "td"}]))
        cz.append(kula(S, (1.15 * zn, 2.66, -0.13), 0.17, "td", skala=(0.35, 1.0, 1.0), segm=14, n=8))
        cz.append(kula(S, (1.19 * zn, 2.66, -0.13), 0.09, "y", skala=(0.45, 1.0, 1.0), segm=10, n=6))
    K = Kaptur(T=3.45, dol=2.35, czolo=3.2, otw=112, a=1.05, b=0.98, faldy=0.0, kopula=(3.15, 2.4))
    cz += K.czesci("a", "ad", n=36, m=6)
    cz += uszy_w("a", dy=0.08, dx=0.1)
    return wynik(pal, cz, ukryte_uszy=True)


# --------------------------------------------------------------------------- zaklinacz
def zaklinacz(o):
    pal = dict(o["paleta"], a="E89C74", aj="FCC09C", ad="B86C4C", s="EE9C34", sj="FFC466", sd="A85A22", e="96582E",
               u="E89C9A", t="62C8AE", c="2A2230", w="F8F4EC")
    K = Kaptur(T=4.1, dol=1.98, czolo=3.2, otw=64, a=1.11, b=1.02, faldy=0.035, kopula=(2.9, 1.9))
    cz = K.czesci("a", "ad", n=28, m=9)
    cz.append(K.obrzeze("aj", r=0.08, segm=6))
    cz.append(K.pas("aj", 3.46, 0.19, 0.14, wys=0.015, skos=0.27, faza=0, n=24, tony=[{"ny": [-1.0, -0.35], "ton": "a"}]))
    cz.append(K.pas("a", 3.46, 0.19, 0.14, wys=0.035, skos=-0.27, faza=0, n=24, tony=[{"ny": [0.45, 1.0], "ton": "aj"}]))
    cz.append(K.pas("aj", 3.8, 0.16, 0.13, wys=0.0, skos=0.1, faza=105, n=24, tony=[{"ny": [-1.0, -0.35], "ton": "a"}]))
    for skos, faza, y in ((0.27, 0.0, 3.25), (-0.27, 0.0, 3.25), (0.1, 105.0, 3.62)):
        cz.append(K.pas("ad", y, 0.028, 0.028, wys=0.1, skos=skos, faza=faza, n=24))
    cz.append(loft(S, [(0, 3.34, 1.08), (0, 3.22, 1.1), (0, 3.12, 1.07)], [0.27, 0.15, 0.02], [0.035, 0.035, 0.02], "t",
                   n=4.0, segm=8, szer=(1, 0, 0), konce=("plaski", "plaski"), ile=7, bez_decymacji=True))
    cz += uszy_male("a", "u")
    # duży wąż wysuwający się z zawojów po prawej
    droga = [(0.5, 3.5, 1.1), (0.72, 3.82, 1.12), (0.9, 3.38, 1.24), (1.12, 3.22, 1.28), (1.3, 3.44, 1.3),
             (1.42, 3.74, 1.3)]
    cz.append(loft(S, droga, [0.1, 0.15, 0.17, 0.17, 0.16, 0.15], [0.1, 0.15, 0.17, 0.17, 0.16, 0.15], "s", segm=12,
                   konce=("kopula", "kopula"), ile=18, bez_decymacji=True,
                   tony=[{"t": [0.14, 0.22], "ton": "sd"}, {"t": [0.34, 0.42], "ton": "sd"},
                         {"t": [0.54, 0.62], "ton": "sd"}, {"t": [0.74, 0.82], "ton": "sd"}]))
    g = (1.56, 3.84, 1.34)
    cz.append(kula(S, g, 0.27, "s", skala=(1.2, 0.85, 0.95), segm=16, n=10, tony=[{"ny": [0.55, 1.0], "ton": "sj"}]))
    for dx in (-0.08, 0.2):
        cz.append(kula(S, (g[0] + dx, g[1] + 0.07, g[2] + 0.23), 0.07, "c", segm=8, n=6))
        cz.append(kula(S, (g[0] + dx - 0.02, g[1] + 0.1, g[2] + 0.29), 0.024, "w", segm=6, n=4))
    cz.append(linia([(g[0] - 0.05, g[1] - 0.09, g[2] + 0.24), (g[0] + 0.1, g[1] - 0.12, g[2] + 0.25),
                     (g[0] + 0.26, g[1] - 0.06, g[2] + 0.19)], 0.018, "sd", segm=4))
    cz += szal("a", "aj", "ad", y0=1.7, y1=2.02, wask=True)
    cz.append(zwis("aj", "a", [(-0.92, 2.3, 0.62), (-1.1, 1.9, 0.82), (-0.98, 1.55, 0.84)], [0.15, 0.21, 0.13]))
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


# --------------------------------------------------------------------------- Magister Cechu (bez ikony)
def gwiazdka(p, r, ton="z"):
    v, f = [(p[0], p[1], p[2] + 0.06)], []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        v.append((p[0] + rr * math.cos(a), p[1] + rr * math.sin(a), p[2]))
    v.append((p[0], p[1], p[2] - 0.04))
    for i in range(10):
        a, b = 1 + i, 1 + (i + 1) % 10
        f += [[0, a, b], [11, b, a]]
    return mesh(v, f, ton)


def sala_mag(o):
    pal = dict(o["paleta"], w="F0E6C8", wd="C8B890", wj="FCF6E0", n="4E8ED0", nd="30609A", nj="84B8EA", z="ECB62C",
               zd="A87C14", zj="FFDC70")

    def y_out(k):
        return 3.17 + 0.09 * math.sin(math.radians(2 * k + 40))
    cz, _na = rondo("w", "nd", r_out=(1.82, 1.62), y_in=3.32, y_out=y_out, grub=0.11, n=64, brzeg="z", gr_brzeg=0.065,
                    tony=[{"ny": [0.94, 1.0], "ton": "wj"}])
    os_ = [(0, 3.14, -0.02), (0, 3.62, -0.05), (0.02, 4.08, -0.1), (-0.06, 4.52, -0.16), (-0.32, 4.84, -0.18),
           (-0.7, 4.9, -0.18), (-1.04, 4.72, -0.18)]
    cz.append(stozkowy(os_, [1.14, 0.9, 0.68, 0.49, 0.32, 0.19, 0.06], "w", segm=28, ile=26,
                       tony=[{"ny": [0.75, 1.0], "ton": "wj"}]))
    cz.append(petla(3.54, 1.07, 0.99, 0.18, 0.07, "n", n=2.6, tony=[{"ny": [0.4, 1.0], "ton": "nj"}]))
    for y in (3.39, 3.71):
        cz.append(petla(y, 1.1 if y < 3.5 else 1.04, 1.02 if y < 3.5 else 0.96, 0.025, 0.025, "z", n=2.6, segm=5))
    y, z = 3.53, 1.08                                                            # odznaka: łapka
    cz.append(kula(S, (0, y, z - 0.03), 0.27, "z", skala=(1.0, 1.0, 0.35), segm=18, n=9))
    cz.append(kula(S, (0, y - 0.07, z + 0.07), 0.11, "nd", skala=(1.2, 0.95, 0.5), segm=10, n=6))
    for dx, dy in ((-0.14, 0.07), (0.0, 0.14), (0.14, 0.07)):
        cz.append(kula(S, (dx, y + dy - 0.01, z + 0.07), 0.055, "nd", skala=(1.0, 1.1, 0.6), segm=8, n=5))
    cz.append(gwiazdka((0.3, 4.08, 0.68), 0.19))
    cz.append(gwiazdka((-0.34, 3.98, 0.68), 0.11, "n"))
    cz.append(gwiazdka((-0.06, 4.42, 0.4), 0.12))
    return wynik(pal, cz, uszy_kolor="F0E6C8")


HELMY = {
    "bagno_trzcinowy_helm": ("bagno_trzcinowy", trzcinowy, "Kapelusz z Trzciny"),
    "dzungla_poszukiwacz_helm": ("dzungla_poszukiwacz", poszukiwacz, "Kapelusz z Lupą przy Rondzie"),
    "dzungla_influencer_helm": ("dzungla_influencer", influencer, "Panama z Okularami na Czole"),
    "pustynia_zwykly_daktyle_helm": ("pustynia_zwykly_daktyle", daktyle, "Słomkowy Kapelusz Zbieracza Daktyli"),
    "pustynia_zwykly_plazowicz_helm": ("pustynia_zwykly_plazowicz", plazowicz, "Kapelusz Plażowicza"),
    "pustynia_zwykly_latawiec_helm": ("pustynia_zwykly_latawiec", latawiec, "Czapka Puszczacza Latawców"),
    "pustynia_zwykly_zaklinacz_helm": ("pustynia_zwykly_zaklinacz", zaklinacz, "Turban Zaklinacza Węży"),
    "sala_mag_helm": ("sala_mag", sala_mag, "Kapelusz Magistra Cechu"),
}
