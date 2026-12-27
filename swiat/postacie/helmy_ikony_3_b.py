# -*- coding: utf-8 -*-
"""Partia B serii trzeciej (17 nakryć). Dopinana na końcu helmy_ikony_3. Układ świata jak tam."""
import math

from swiat.postacie.helmy_ikony import S, SZ, kula, loft, linia, petla, _obwod
from swiat.postacie.helmy_ikony_2 import mesh, rondo, stozkowy, kopulka
from swiat.postacie.helmy_ikony_2 import uszy_male
from swiat.postacie.helmy_ikony_2_c import uszy_w, pierscien
from swiat.postacie.helmy_ikony_3 import (czasza, plat, kolec, rura, pioro, zab, klej, plaszczyk, wynik, ucho, policzki,
                                          OKR)


# =========================================================================== pomocniki
def naczynie(prof, ton, n=40, p=2.4, cz=-0.03, tony=None):
    """Gładka bryła obrotowa z profilu [(y, a, b)] od dołu do góry (garnek, kubeł, bańka). Zwraca (część, pkt)."""
    v, f = [], []
    for y, a, b in prof:
        for i in range(n):
            x, z = _obwod(360.0 * i / n, a, b, p, cz)
            v.append((x, y, z))
    m = len(prof)
    for j in range(m - 1):
        for i in range(n):
            k = (i + 1) % n
            f.append([j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i])
    g = len(v)
    v.append((0.0, prof[-1][0], cz))
    for i in range(n):
        f.append([(m - 1) * n + i, (m - 1) * n + (i + 1) % n, g])

    def pkt(k, y, wys=0.0):
        for (y0, a0, b0), (y1, a1, b1) in zip(prof, prof[1:]):
            if y0 <= y <= y1 and y1 > y0:
                t = (y - y0) / (y1 - y0)
                x, z = _obwod(k, a0 + (a1 - a0) * t + wys, b0 + (b1 - b0) * t + wys, p, cz)
                return (x, y, z)
        _y, a, b = prof[-1]
        x, z = _obwod(k, a + wys, b + wys, p, cz)
        return (x, y, z)
    return mesh(v, f, ton, tony), pkt


def otok(pkt, y, r, ton, wys=0.0, n=36, tony=None):
    c = linia([pkt(360.0 * i / n, y, wys) for i in range(n + 1)], r, ton, segm=7)
    if tony:
        c["tony"] = tony
    return c


def latka(pkt, k, y, rx, ry, ton, wys=0.0):
    """Płaska okrągła łatka na ścianie bryły (kropka, dziura, rdza)."""
    s = pkt(k, y, wys)
    a = pkt(k - 2.0, y)
    b = pkt(k + 2.0, y)
    obrot = math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0]))
    return kula(S, s, 1.0, ton, skala=(rx, ry, 0.035), rot=(0, obrot, 0), segm=12, n=6)


def ucha_boczne(x, y, z, r, gr, ton):
    """Dwa uchwyty na bokach naczynia."""
    return [linia([(zn * x, y + r * math.sin(t), z + r * 1.3 * math.cos(t)) if False else
                   (zn * (x + r * math.sin(t)), y + 0.02, z + r * 1.4 * math.cos(t))
                   for t in [math.pi * i / 8 for i in range(9)]], gr, ton, segm=8) for zn in (1, -1)]


def pasek(ton, x, y0, sprzaczka=None, z=0.3, gr=0.06):
    """Pasek / kabłąk spod nakrycia pod brodę (tylko tam, gdzie jest na ikonie)."""
    pts = [(-x, y0, z), (-x * 0.98, 2.4, z + 0.1), (-x * 0.78, 1.82, z + 0.5), (-x * 0.3, 1.62, z + 0.72), (0, 1.6, z + 0.76),
           (x * 0.3, 1.62, z + 0.72), (x * 0.78, 1.82, z + 0.5), (x * 0.98, 2.4, z + 0.1), (x, y0, z)]
    cz = [linia(pts, gr, ton, segm=7, ile=33)]
    if sprzaczka:
        cz.append(pierscien((x * 0.9, 2.05, z + 0.42), 0.11, 0.035, sprzaczka, n=12))
    return cz


def kopulka2(y0, y1, a, b, ton, **kw):
    c, pk = kopulka(y0, y1, a, b, ton, **kw)
    return c, pk


def skrzyzowane(pkt, ks, y0, y1, ton, r=0.022, n=8, skos=30.0):
    """Ukośna kratka (ananas)."""
    cz = []
    for k in ks:
        for zn in (1, -1):
            cz.append(linia([pkt(k + zn * skos * (i / float(n) - 0.5), y0 + (y1 - y0) * i / float(n), 0.02)
                             for i in range(n + 1)], r, ton, segm=4))
    return cz


def tasma(K, ton, y, pol, wys, skos=0.0, faza=0.0, n=36, m=3):
    """Płaska szeroka taśma leżąca na czaszy (zawój turbanu): połówka szerokości `pol`, wystaje o `wys`."""
    def pkt(i, j, d):
        k = 360.0 * i / n
        u = -1.0 + 2.0 * j / m
        yy = y + skos * math.cos(math.radians(k - faza)) + pol * u
        yy = max(K.brzeg(k) + 0.02, min(K.T - 0.06, yy))
        o = d + (0.012 * (1.0 - u * u) if d > 0 else 0.0)
        x, _y, z = K.pkt(k, yy, o)
        return (x, yy + max(0.0, o) * max(0.0, (yy - K.y_k) / (K.T - K.y_k)), z)
    W = m + 1
    v = [pkt(i, j, wys) for i in range(n) for j in range(W)] + [pkt(i, j, -0.04) for i in range(n) for j in (0, m)]
    B = n * W
    f = []
    for i in range(n):
        h = (i + 1) % n
        for j in range(m):
            f.append([i * W + j, h * W + j, h * W + j + 1, i * W + j + 1])
        f.append([B + 2 * i, B + 2 * h, h * W, i * W])
        f.append([i * W + m, h * W + m, B + 2 * h + 1, B + 2 * i + 1])
    return mesh(v, f, ton)


# =========================================================================== rycerze z podwórka
def podworkowy(o):
    pal = dict(o["paleta"], a="C8382C", aj="EA5C48", ad="982820", k="F2EEE2", b="8A5630")
    body, p = naczynie([(3.02, 1.2, 1.11), (3.5, 1.17, 1.08), (3.9, 1.14, 1.05), (4.08, 1.08, 0.99), (4.17, 0.9, 0.83),
                        (4.19, 0.55, 0.5)], "a", tony=[{"ny": [0.75, 1.0], "ton": "aj"}])
    cz = [body, otok(p, 3.04, 0.1, "k", wys=0.02), otok(p, 4.06, 0.045, "ad", wys=0.0)]
    for k, y, r in ((270, 3.55, 0.15), (236, 3.8, 0.13), (306, 3.82, 0.13), (222, 3.34, 0.12), (318, 3.32, 0.12),
                    (196, 3.66, 0.13), (344, 3.66, 0.13), (90, 3.6, 0.15), (130, 3.35, 0.13), (50, 3.35, 0.13)):
        cz.append(latka(p, k, y, r, r, "k"))
    for k, y, r in ((288, 4.0, 0.12), (255, 3.14, 0.1), (206, 3.9, 0.08)):
        cz.append(latka(p, k, y, r * 1.3, r, "b"))
    cz += ucha_boczne(1.2, 3.42, -0.03, 0.34, 0.085, "ad")
    cz.append(linia([(1.08, 3.04, 0.45), (1.26, 2.8, 0.34), (1.18, 2.55, 0.24), (1.34, 2.3, 0.2), (1.28, 2.05, 0.2)], 0.055,
                    "l", segm=7, ile=21))                                        # makaron
    return wynik(pal, cz, okrywa=SZ.GLOWA_WIERZCH)


def targowy(o):
    pal = dict(o["paleta"], a="AAB4C0", aj="D4DCE4", ad="76808C", c="262A30", b="9A5E34")
    body, p = naczynie([(3.02, 1.22, 1.13), (3.35, 1.19, 1.1), (3.7, 1.07, 0.99), (3.98, 0.86, 0.8), (4.14, 0.58, 0.54),
                        (4.2, 0.3, 0.28)], "a", tony=[{"ny": [0.7, 1.0], "ton": "aj"}])
    cz = [body, otok(p, 3.04, 0.09, "aj", wys=0.02)]
    cz.append(loft(S, [(0, 4.12, -0.03), (0, 4.34, -0.03)], [0.52, 0.55], [0.48, 0.5], "a", segm=24, konce=("plaski", "plaski"),
                   bez_decymacji=True))
    cz.append(petla(4.35, 0.55, 0.5, 0.05, 0.05, "aj", n=2.0, segm=7))
    for y, ile, faza, r in ((3.3, 14, 0, 0.065), (3.58, 12, 13, 0.065), (3.84, 9, 0, 0.06), (4.03, 6, 20, 0.05)):
        for i in range(ile):
            cz.append(latka(p, faza + 360.0 * i / ile, y, r, r, "c"))
    cz += ucha_boczne(1.2, 3.18, -0.03, 0.3, 0.07, "aj")
    cz += pasek("b", 1.14, 3.02, sprzaczka="aj", z=0.08, gr=0.065)
    return wynik(pal, cz, okrywa=SZ.GLOWA_WIERZCH)


def kuchenny(o):
    pal = dict(o["paleta"], a="9AA4B0", aj="C4CCD6", ad="6A7480", c="24262C", b="8A5A30")
    body, p = naczynie([(3.0, 1.24, 1.15), (3.5, 1.18, 1.09), (4.0, 1.11, 1.02), (4.4, 1.05, 0.96), (4.47, 0.98, 0.9),
                        (4.48, 0.6, 0.55)], "a", tony=[{"ny": [0.75, 1.0], "ton": "aj"}, {"kat": [300, 335], "ton": "aj"}])
    cz = [body, otok(p, 3.04, 0.09, "aj", wys=0.02), otok(p, 3.22, 0.045, "ad", wys=0.01), otok(p, 4.4, 0.06, "aj", wys=0.02)]
    for k in (251, 289):                                                          # dwie okrągłe dziury
        cz.append(latka(p, k, 3.72, 0.19, 0.2, "ad", wys=0.0))
        cz.append(latka(p, k, 3.72, 0.145, 0.155, "c", wys=0.015))
    cz.append(linia([p(322, 4.38, 0.02), p(316, 4.15, 0.02), p(324, 4.0, 0.02)], 0.028, "ad", segm=4))     # pęknięcie
    for zn in (1, -1):
        cz.append(kula(S, (1.2 * zn, 3.3, 0.1), 0.12, "aj", segm=10, n=7))
    cz += pasek("aj", 1.24, 3.3, z=0.12, gr=0.055)
    cz.append(loft(S, [(-0.3, 1.6, 0.89), (0.0, 1.59, 0.91), (0.3, 1.6, 0.89)], [0.1] * 3, [0.1] * 3, "b", segm=10,
                   konce=("kopula", "kopula"), bez_decymacji=True))
    return wynik(pal, cz, okrywa=SZ.GLOWA_WIERZCH)


def mleczarz(o):
    pal = dict(o["paleta"], a="A8B2BE", aj="D0D8E2", ad="727C88", c="1E2026")
    body, p = naczynie([(3.0, 1.2, 1.11), (3.55, 1.17, 1.08), (3.82, 1.13, 1.04), (4.05, 0.9, 0.83), (4.24, 0.66, 0.62),
                        (4.62, 0.6, 0.56)], "a", tony=[{"ny": [0.55, 1.0], "ton": "aj"}, {"kat": [298, 332], "ton": "aj"}])
    cz = [body, otok(p, 3.04, 0.095, "aj", wys=0.01), otok(p, 3.82, 0.04, "ad")]
    cz.append(petla(4.66, 0.66, 0.62, 0.075, 0.09, "aj", n=2.0, segm=9))
    cz.append(kula(S, (0, 4.63, -0.03), 0.52, "c", skala=(1.0, 0.12, 0.94), segm=20, n=6))
    cz.append(loft(S, [(-0.6, 3.5, 1.02), (0, 3.5, 1.11), (0.6, 3.5, 1.02)], [0.15, 0.16, 0.15], [0.05] * 3, "c", n=3.5,
                   segm=12, szer=(0, 1, 0), konce=("kopula", "kopula"), kopula=0.5, ile=9, bez_decymacji=True))  # szpara
    cz.append(linia([(-0.66, 3.32, 1.03), (0, 3.31, 1.14), (0.66, 3.32, 1.03)], 0.035, "aj", segm=5, ile=9))
    for zn in (1, -1):
        cz.append(linia([(zn * 0.93, 4.0, -0.03), (zn * 1.3, 4.12, -0.03), (zn * 1.34, 3.86, -0.03),
                         (zn * 1.14, 3.7, -0.03)], 0.075, "aj", segm=8, ile=17))
    return wynik(pal, cz, okrywa=SZ.GLOWA_WIERZCH)


def giermek(o):
    pal = dict(o["paleta"], a="98A2AE", aj="C6CED8", ad="68727E", n="2F6AC8", nd="1E468E", nj="66A0E8", z="E0A822",
               zj="F8CC48")
    K, cz = czasza("a", "ad", rant="aj", r=0.09, otw=64, T=4.29, dol=2.05, czolo=3.22, kopula=(3.1, 1.75))
    cz += policzki(K, "a", "aj", y0=2.05, y1=2.9, k=(196, 344))
    cz.append(K.pas("ad", 3.42, 0.15, 0.06, wys=0.05, n=36, tony=[{"ny": [0.4, 1.0], "ton": "a"}]))
    for k in (270, 244, 296, 218, 322, 190, 350, 130, 50, 90):
        cz.append(kula(S, K.pkt(k, 3.42, 0.12), 0.065, "z", segm=8, n=6))
    cz.append(linia([K.pkt(270, y, 0.05) for y in (3.45, 3.75, 4.0, 4.15)] + [(0, 4.31, -0.03), K.pkt(90, 4.0, 0.05),
                    K.pkt(90, 3.5, 0.05)], 0.1, "aj", segm=8, ile=21))
    for y in (3.72, 3.98):
        cz.append(kula(S, K.pkt(270, y, 0.14), 0.055, "z", segm=8, n=6))
    cz.append(kula(S, (0, 4.3, -0.03), 0.14, "z", segm=10, n=8, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz += pioro((0, 4.32, -0.03), (-1.15, 5.1, -0.3), 0.46, "n", "nj", "nd", wygiecie=(0.05, 0.75, 0.0))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA)


# =========================================================================== mag i zwiadowca
def turban(o):
    pal = dict(o["paleta"], w="F6E8CC", wd="CCB488", o="EE8C30", od="B25E14", oj="FFB45C", j="F06A10")
    K, cz = czasza("w", "wd", rant="o", r=0.1, otw=66, T=4.3, dol=2.2, czolo=3.22, a=1.18, b=1.08, kopula=(3.3, 2.0), n=32)
    # płaskie, szerokie taśmy na gładkiej kopule; dolne krzyżują się z przodu pod klejnotem
    for y, skos, faza, ton, pol, wys in ((3.42, 0.46, 0, "o", 0.2, 0.03), (3.42, -0.46, 0, "w", 0.2, 0.052),
                                         (3.45, 0.22, 0, "w", 0.18, 0.074), (3.45, -0.22, 0, "o", 0.18, 0.096),
                                         (3.8, 0.3, 30, "o", 0.19, 0.042), (3.8, -0.3, 150, "w", 0.19, 0.064),
                                         (4.06, 0.16, 100, "oj", 0.16, 0.086)):
        cz.append(tasma(K, ton, y, pol, wys, skos=skos, faza=faza))
    q = K.pkt(270, 3.62, 0.22)
    cz.append(kula(S, q, 0.22, "g", skala=(0.9, 1.15, 0.45), segm=14, n=9))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.07), 0.15, "j", skala=(0.85, 1.15, 0.6), segm=12, n=8,
                   tony=[{"ny": [0.4, 1.0], "ton": "oj"}]))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA)


def klusownik(o):
    pal = dict(o["paleta"], a="35693A", aj="52905A", ad="1F4226", b="8A5A30", bj="B07C48", f="6E646C", k="463E48")
    K, cz = czasza("a", "ad", rant="b", r=0.12, otw=63, T=4.06, dol=1.98, czolo=3.3, szpic=-0.0, faldy=0.02,
                   kopula=(3.0, 1.9))
    cz.append(linia([K.pkt(270 - 62, 3.0, 0.08), K.pkt(245, 3.45, 0.08), K.pkt(270, 3.62, 0.09), K.pkt(295, 3.45, 0.08),
                     K.pkt(270 + 62, 3.0, 0.08)], 0.075, "bj", segm=6, ile=17))
    cz.append(loft(S, [(0, 3.86, -0.25), (0.14, 4.26, -0.45), (0.56, 4.32, -0.62), (0.98, 4.02, -0.66)],
                   [0.66, 0.4, 0.2, 0.035], [0.55, 0.34, 0.18, 0.035], "a", segm=20, konce=("kopula", "szpic"), ile=17,
                   bez_decymacji=True, tony=[{"ny": [0.7, 1.0], "ton": "aj"}]))        # opadający szpic
    cz.append(linia([K.pkt(270, 3.65, 0.02), K.pkt(270, 3.95, 0.02), (0, 4.08, -0.1)], 0.03, "ad", segm=5))
    cz += pioro((1.14, 2.95, 0.3), (1.95, 4.35, -0.2), 0.27, "f", "k", "w", wygiecie=(0.14, 0.0, 0.0))
    cz.append(kula(S, (1.15, 2.98, 0.34), 0.11, "s", segm=8, n=6))
    cz += plaszczyk("a", "aj", "ad", y0=1.4, y1=1.96, a1=1.34, rant="b")
    y0, z0 = 1.66, 1.02                                                              # szyszka-spinka
    cz.append(kula(S, (0, y0, z0 - 0.04), 0.17, "bd", skala=(0.95, 1.25, 0.8), segm=10, n=8))
    for dy, ile, r in ((0.14, 4, 0.11), (0.03, 5, 0.155), (-0.09, 4, 0.13), (-0.19, 3, 0.07)):
        for i in range(ile):
            a = math.pi * (i + 0.5) / ile
            cz.append(kula(S, (r * math.cos(a), y0 + dy, z0 + r * 0.8 * math.sin(a)), 0.065, "p", segm=7, n=5,
                           tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA)


def rechotek(o):
    pal = dict(o["paleta"], z="66BC46", zd="3C8230", zj="94DC66", y="F6C62C")
    K, cz = czasza("z", "zd", rant="j", r=0.12, otw=64, T=4.27, dol=1.95, czolo=3.34, a=1.18, b=1.08, kopula=(3.05, 2.2))
    for zn in (1, -1):
        c = (0.66 * zn, 4.02, 0.64)
        cz.append(kula(S, c, 0.45, "z", segm=20, n=12, tony=[{"ny": [0.55, 1.0], "ton": "zj"}]))
        cz.append(kula(S, (c[0], c[1] + 0.02, c[2] + 0.3), 0.29, "y", skala=(1.0, 1.0, 0.62), segm=18, n=10,
                       tony=[{"ny": [0.4, 1.0], "ton": "fj"}]))
        cz.append(kula(S, (c[0], c[1] + 0.01, c[2] + 0.47), 0.15, "k", skala=(1.25, 0.55, 0.35), segm=12, n=7))
        cz.append(kula(S, (c[0] - 0.09, c[1] + 0.13, c[2] + 0.48), 0.055, "f", segm=8, n=5))
        cz.append(kula(S, (0.14 * zn, 3.7, 1.05), 0.05, "c", skala=(1.0, 0.8, 0.5), segm=8, n=5))
        for k, y, r in ((270 + 80 * zn, 3.0, 0.15), (270 + 98 * zn, 2.6, 0.11), (270 + 72 * zn, 2.45, 0.08)):
            cz.append(kula(S, K.pkt(k, y, -0.04), r, "zd", skala=(0.9, 1.1, 0.9), segm=10, n=7))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA)


# =========================================================================== dżungla
def turysta(o):
    pal = dict(o["paleta"], a="D0AC72", aj="EACB94", ad="9A7A48", b="8A6A40")

    def y_out(k):
        return 3.16 + 0.07 * math.cos(math.radians(2 * k))
    cz, _na = rondo("a", "ad", r_out=(1.82, 1.66), y_in=3.36, y_out=y_out, grub=0.11, n=52, brzeg="aj", gr_brzeg=0.07)
    czesc, c = kopulka(3.14, 4.28, 1.13, 1.05, "a", p=2.4, n=40, tony=[{"ny": [0.8, 1.0], "ton": "aj"}])
    cz.append(czesc)
    for k in (270, 325, 215, 25, 90, 155):
        cz.append(linia([c(k, 0.45 + 0.52 * i / 6.0, 0.012) for i in range(7)], 0.022, "ad", segm=4))
    cz.append(petla(3.54, 1.14, 1.06, 0.13, 0.05, "b", n=2.3, segm=8))
    cz.append(linia([c(216, 0.2, 0.05), c(250, 0.4, 0.06), c(290, 0.58, 0.05)], 0.06, "bd", segm=6, ile=9))
    cz.append(linia([(0, 4.2, 0.3), (0, 4.85, 0.46)], 0.05, "s", segm=7))           # wiatraczek
    q = (0.0, 4.92, 0.56)
    for i, ton in enumerate(("r", "y", "n", "g", "f", "o")):
        a0 = math.radians(60 * i + 15)
        a1 = a0 + math.radians(58)
        v = [(q[0], q[1], q[2]), (q[0] + 0.55 * math.cos(a0), q[1] + 0.55 * math.sin(a0), q[2] - 0.02),
             (q[0] + 0.5 * math.cos(a1), q[1] + 0.5 * math.sin(a1), q[2] + 0.13),
             (q[0], q[1], q[2] - 0.05)]
        cz.append(mesh(v, [[0, 1, 2], [3, 2, 1], [0, 3, 1], [0, 2, 3]], ton))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.1), 0.09, "w", segm=10, n=6))
    K, tyl = czasza("a", "ad", rant="aj", r=0.08, otw=104, T=3.5, dol=2.05, czolo=3.2, a=1.07, b=0.99, kopula=(3.15, 2.4),
                    n=28, m=6)
    cz += tyl
    cz += uszy_w("a", "u", dy=0.06, dx=0.1, dz=0.05)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_WIERZCH)


def pirat(o):
    pal = dict(o["paleta"], k="4A3830", kj="6E584A", kd="2A201C", z="E0A828", zj="FAD050", r="D0342A")

    def wal(k):
        u = 0.0
        for kat, sz, h in ((243, 30.0, 0.86), (297, 30.0, 0.86), (90, 55.0, 0.6)):
            d = abs(((k - kat + 180) % 360) - 180)
            u = max(u, h * max(0.0, 1.0 - (d / sz) ** 2))
        return u

    def y_out(k):
        return 3.2 + wal(k)

    def prom(k):
        p = 1.0
        for kat in (0, 180, 270):
            d = abs(((k - kat + 180) % 360) - 180)
            p = max(p, 1.0 + 0.14 * max(0.0, 1.0 - d / 30.0))
        return p * (1.0 - 0.14 * wal(k))
    cz, na = rondo("k", "kd", r_out=(1.82, 1.6), y_in=3.3, y_out=y_out, grub=0.11, promien=prom, n=72, m=5, brzeg="z",
                   gr_brzeg=0.085)
    czesc, c = kopulka(3.14, 4.28, 1.1, 1.02, "k", p=2.4, n=36, tony=[{"ny": [0.75, 1.0], "ton": "kj"}])
    cz.append(czesc)
    cz.append(petla(3.3, 1.15, 1.07, 0.14, 0.05, "r", n=2.3, segm=8))
    K, tyl = czasza("s", "sd", rant="sj", r=0.08, otw=104, T=3.45, dol=2.05, czolo=3.2, a=1.07, b=0.99, kopula=(3.15, 2.4),
                    n=28, m=6)
    cz += tyl
    # papuga na rondzie po prawej
    p0 = na(5, 0.95, 0.02)
    x, y, z = p0[0] - 0.1, p0[1], p0[2] + 0.35
    cz.append(kula(S, (x, y + 0.34, z), 0.27, "n", skala=(0.9, 1.3, 0.9), segm=14, n=10))
    cz.append(kula(S, (x - 0.05, y + 0.26, z + 0.17), 0.17, "y", skala=(0.95, 1.35, 0.7), segm=10, n=8))
    cz.append(kula(S, (x, y + 0.76, z + 0.03), 0.22, "n", segm=14, n=10, tony=[{"ny": [0.6, 1.0], "ton": "g"}]))
    cz.append(kula(S, (x - 0.07, y + 0.77, z + 0.19), 0.11, "w", skala=(0.9, 1.0, 0.6), segm=10, n=7))
    cz.append(kula(S, (x - 0.08, y + 0.8, z + 0.27), 0.04, "c", segm=8, n=5))
    cz.append(loft(S, [(x + 0.02, y + 0.76, z + 0.22), (x + 0.04, y + 0.71, z + 0.38), (x + 0.04, y + 0.58, z + 0.36)],
                   [0.1, 0.085, 0.012], [0.09, 0.07, 0.012], "c", segm=8, konce=("plaski", "szpic"), ile=7, bez_decymacji=True))
    cz.append(loft(S, [(x + 0.2, y + 0.52, z), (x + 0.27, y + 0.28, z - 0.05), (x + 0.22, y + 0.02, z - 0.1)],
                   [0.06, 0.08, 0.02], [0.17, 0.15, 0.02], "g", segm=10, konce=("kopula", "szpic"), ile=9, bez_decymacji=True))
    cz += pioro((x, y + 0.16, z - 0.12), (x + 0.42, y - 0.38, z - 0.2), 0.11, "n", "y", None)
    cz += uszy_w("k", "u", dy=0.1, dx=0.1, dz=-0.15)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_WIERZCH)


def kokos(o):
    pal = dict(o["paleta"], k="7A5030", kj="9E7048", kd="4A2E18", w="B88A58", c="261608")
    K, cz = czasza("k", "w", rant="w", r=0.09, otw=68, T=4.27, dol=2.55, czolo=3.22, a=1.2, b=1.1, kopula=(2.95, 2.1), n=36)
    for i in range(30):                                                             # włókna łupiny
        k = 12.0 * i + (i % 3) * 2
        y0 = max(K.brzeg(k) + 0.1, 2.75 + 0.35 * (i % 4) * 0.6)
        y1 = min(3.98, y0 + 0.45 + 0.12 * (i % 3))
        cz.append(linia([K.pkt(k + 3 * j, y0 + (y1 - y0) * j / 4.0, 0.012) for j in range(5)], 0.02,
                        "kj" if i % 2 else "kd", segm=4))
    for k, y in ((251, 3.85), (289, 3.85), (270, 3.55)):                             # trzy „oczka”
        q = K.pkt(k, y, 0.01)
        cz.append(kula(S, q, 0.14, "c", skala=(1.0, 0.85, 0.55), segm=12, n=8))
        cz.append(pierscien((q[0], q[1], q[2] + 0.03), 0.16, 0.035, "kd", n=14))
    for k in (225, 315, 140, 40):
        cz.append(kolec(K.pkt(k, 2.68, -0.05), (math.cos(math.radians(k)) * 0.3, -1, 0), 0.28, 0.13, "kd"))
    cz += uszy_w("k", "u", dy=0.04, dx=0.14, s=1.05)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


def wrozbita(o):
    pal = dict(o["paleta"], w="F4EEDC", wd="C8BFA4", t="E8D8A8", g="4CB84A", n="3A9ADC", f="9C7AD8", r="D8342A")
    K, cz = czasza("w", "wd", rant="wj", r=0.09, otw=66, T=4.28, dol=2.25, czolo=3.22, a=1.17, b=1.07, kopula=(3.2, 2.0), n=32)
    for y, skos, faza, ton, pol, wys in ((3.4, 0.42, 0, "w", 0.2, 0.03), (3.4, -0.42, 0, "t", 0.2, 0.052),
                                         (3.45, 0.2, 0, "t", 0.17, 0.074), (3.45, -0.2, 0, "wj", 0.17, 0.096),
                                         (3.8, 0.28, 30, "wj", 0.2, 0.042), (3.8, -0.28, 150, "w", 0.2, 0.064),
                                         (4.06, 0.15, 100, "t", 0.16, 0.086)):
        cz.append(tasma(K, ton, y, pol, wys, skos=skos, faza=faza))
    q = K.pkt(270, 3.55, 0.22)
    for p_, sz, t, k_ in (((-0.85, 5.0, 0.55), 0.24, "n", "r"), ((0.0, 5.3, 0.5), 0.27, "g", "y"),
                          ((0.78, 5.12, 0.45), 0.23, "r", "n")):
        cz += pioro((q[0], q[1] + 0.2, q[2] - 0.14), p_, sz, t, k_, "w", wygiecie=(0.0, 0.1, 0.16))
    cz.append(kula(S, q, 0.24, "z", skala=(0.9, 1.15, 0.45), segm=14, n=9, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.08), 0.15, "r", skala=(0.85, 1.15, 0.6), segm=12, n=8,
                   tony=[{"ny": [0.4, 1.0], "ton": "o"}]))
    cz += uszy_male("w", "u")
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


def ananas(o):
    pal = dict(o["paleta"], a="EAA41C", aj="FFCC48", ad="A86A0C", y="FFDC50", l="52A834", ld="34742A", lj="88D050")
    K, cz = czasza("a", "ad", rant="y", r=0.09, otw=58, T=4.14, dol=1.98, czolo=3.24, a=1.18, b=1.08, faldy=0.0,
                   kopula=(3.0, 2.1), n=34)
    cz += skrzyzowane(K.pkt, (10, 50, 90, 130, 170), 2.1, 3.95, "ad", r=0.028, skos=64.0)
    cz += skrzyzowane(K.pkt, (210, 330), 2.1, 3.95, "ad", r=0.028, skos=40.0)
    cz += skrzyzowane(K.pkt, (246, 294), 3.3, 4.0, "ad", r=0.028, skos=44.0)
    for k, y in ((250, 3.55), (290, 3.55), (270, 3.85), (226, 3.3), (314, 3.3), (207, 2.75), (333, 2.75), (207, 2.3),
                 (333, 2.3), (180, 3.2), (0, 3.2), (130, 3.0), (50, 3.0), (90, 3.5), (180, 2.5), (0, 2.5)):
        cz.append(kula(S, K.pkt(k, y, 0.0), 0.11, "y", skala=(1.0, 1.2, 0.7), segm=8, n=6))
    for q, sz, t in (((0.0, 5.55, -0.1), 0.19, "l"), ((-0.55, 5.3, 0.15), 0.18, "lj"), ((0.55, 5.3, 0.15), 0.18, "lj"),
                     ((-1.0, 4.85, -0.1), 0.17, "ld"), ((1.0, 4.85, -0.1), 0.17, "ld"), ((-0.3, 4.95, 0.7), 0.16, "l"),
                     ((0.35, 4.95, 0.7), 0.16, "ld"), ((0.0, 5.0, -0.85), 0.17, "l")):
        cz += pioro((q[0] * 0.14, 4.08, q[2] * 0.14 - 0.03), q, sz, t, "ld" if t != "ld" else "l", None,
                    wygiecie=(q[0] * 0.1, 0.16, q[2] * 0.08))
    cz += uszy_w("a", "u", dy=0.06, dx=0.14, s=1.05, dz=-0.05)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA, lzej=0.9)


# =========================================================================== pustynia
def piaskownica(o):
    pal = dict(o["paleta"], a="E8402E", aj="FF7058", ad="AE261C")
    K, cz = czasza("a", "ad", rant="aj", r=0.11, otw=63, T=4.2, dol=2.05, czolo=3.24, a=1.17, b=1.07, kopula=(3.6, 4.0))
    od, do = 270 + 63, 270 - 63 + 360                                             # kołnierz wiaderka u dołu
    cz.append(linia([K.pkt(od + (do - od) * i / 24.0, 2.1, 0.1) for i in range(25)], 0.13, "aj", segm=8))
    cz.append(otok(lambda k, y, w: K.pkt(k, y, w), 3.86, 0.05, "ad", wys=0.03))
    cz.append(kula(S, (0, 4.2, -0.03), 0.5, "s", skala=(1.2, 0.36, 1.1), segm=18, n=8, tony=[{"ny": [0.6, 1.0], "ton": "sj"}]))
    cz.append(linia([(0.12, 4.25, 0.1), (-0.12, 4.85, 0.1)], 0.085, "y", segm=8))     # łopatka
    cz.append(loft(S, [(0.2, 4.0, 0.1), (0.07, 4.34, 0.1)], [0.24, 0.28], [0.07, 0.07], "y", n=4.0, segm=14, szer=(1, 0.4, 0),
                   konce=("kopula", "plaski"), bez_decymacji=True, tony=[{"ny": [0.3, 1.0], "ton": "yj"}]))
    cz.append(linia([(-0.12, 4.85, 0.1), (-0.36, 5.14, 0.1), (-0.05, 5.26, 0.1), (-0.12, 4.85, 0.1)], 0.065, "y", segm=7,
                    ile=17))
    cz.append(linia([(-1.18, 2.75, 0.1), (-1.5, 2.35, 0.3), (-1.42, 1.85, 0.5), (-1.12, 1.9, 0.6), (-1.14, 2.5, 0.35)], 0.07,
                    "g", segm=8, ile=21))                                          # zielony kabłąk
    cz.append(kula(S, (-1.19, 2.76, 0.12), 0.11, "gd", segm=10, n=7))
    cz += uszy_w("a", "u", dy=0.06, dx=0.14, s=1.0, dz=0.1)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


def kaktus(o):
    pal = dict(o["paleta"], p="D86E2C", pj="F48E4C", pd="9E4A16", c="4C9E3A", cj="7CCA5E", cd="2E6A26", f="EC4FA8")
    K, cz = czasza("p", "pd", rant="pj", r=0.09, otw=63, T=4.2, dol=1.98, czolo=3.2, a=1.14, b=1.05, kopula=(3.3, 2.2))
    cz.append(K.pas("p", 3.36, 0.2, 0.1, wys=0.08, n=36, tony=[{"ny": [0.45, 1.0], "ton": "pj"}, {"ny": [-1.0, -0.4], "ton": "pd"}]))
    for k in (248, 292):
        q = K.pkt(k, 3.76, 0.0)
        cz.append(kula(S, q, 0.15, "pd", skala=(1.0, 1.1, 0.45), segm=12, n=8))
        cz.append(pierscien((q[0], q[1], q[2] + 0.04), 0.16, 0.035, "pj", sx=0.9, n=14))
    c = (0.0, 4.55, -0.03)
    cz.append(kula(S, c, 0.52, "c", skala=(1.0, 1.05, 0.95), segm=20, n=12, tony=[{"ny": [0.55, 1.0], "ton": "cj"}]))
    for i in range(8):
        a = math.radians(45 * i + 22)
        cz.append(linia([(c[0] + 0.53 * math.cos(a) * math.sin(t), c[1] - 0.55 * math.cos(t), c[2] + 0.5 * math.sin(a) * math.sin(t))
                         for t in [math.pi * (0.1 + 0.8 * j / 8.0) for j in range(9)]], 0.022, "cd", segm=4))
    for t, e in ((0, 0.0), (45, 0.1), (135, 0.1), (180, 0.0), (90, 0.3), (-20, -0.2), (200, -0.2), (65, -0.1), (115, -0.1)):
        a = math.radians(t)
        u = (math.cos(a) * 0.9, e + 0.1, math.sin(a) * 0.9)
        p0 = (c[0] + u[0] * 0.52, c[1] + u[1] * 0.5, c[2] + u[2] * 0.5)
        cz.append(kolec(p0, u, 0.16, 0.045, "w", plask=1.0, segm=6))
    q = (0.0, 5.12, 0.02)                                                           # kwiat
    for i in range(6):
        a = math.radians(60 * i)
        cz.append(kula(S, (q[0] + 0.15 * math.cos(a), q[1] + 0.03, q[2] + 0.15 * math.sin(a)), 0.12, "f", skala=(1.0, 0.7, 1.0),
                       segm=8, n=6, tony=[{"ny": [0.4, 1.0], "ton": "fj"}]))
    cz.append(kula(S, (q[0], q[1] + 0.09, q[2]), 0.08, "y", segm=8, n=6))
    cz += uszy_w("p", "u", dy=0.02, dx=0.14, s=1.0, dz=0.05)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


# =========================================================================== Sala Cechu (bez ikon)
def lapka(q, s, tlo="z", ton="c"):
    x, y, z = q
    cz = [kula(S, (x, y, z - 0.03), 0.27 * s, tlo, skala=(1.0, 1.0, 0.35), segm=16, n=9),
          kula(S, (x, y - 0.07 * s, z + 0.07), 0.11 * s, ton, skala=(1.2, 0.95, 0.5), segm=10, n=6)]
    for dx, dy in ((-0.14, 0.07), (0.0, 0.14), (0.14, 0.07)):
        cz.append(kula(S, (x + dx * s, y + (dy - 0.01) * s, z + 0.07), 0.055 * s, ton, skala=(1.0, 1.1, 0.6), segm=8, n=5))
    return cz


def sala_wojownik(o):
    pal = dict(o["paleta"], a="6EA0D4", aj="A4CCF0", ad="44709E", z="E4A81C", zj="FCCE48", zd="9C6E0C")
    K, cz = czasza("a", "ad", rant="z", r=0.095, otw=62, T=4.28, dol=2.0, czolo=3.22, kopula=(3.1, 1.8))
    cz += policzki(K, "a", "zj", y0=2.0, y1=2.9, k=(196, 344))
    cz.append(K.pas("z", 3.42, 0.14, 0.06, wys=0.045, n=36, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz += lapka(K.pkt(270, 3.52, 0.17), 1.15, "zj", "ad")
    cz.append(linia([K.pkt(270, y, 0.05) for y in (3.85, 4.05)] + [(0, 4.31, -0.03), K.pkt(90, 3.9, 0.05),
                    K.pkt(90, 3.45, 0.05)], 0.11, "z", segm=8, ile=19))
    for q, sz in (((-0.7, 5.3, -0.4), 0.3), ((-1.3, 4.85, -0.7), 0.27), ((0.1, 5.35, -0.75), 0.25)):
        cz += pioro((0, 4.18, -0.1), q, sz, "r", "rj", "rd", wygiecie=(0.1, 0.42, -0.1))
    cz.append(kula(S, (0, 4.24, -0.06), 0.15, "z", segm=10, n=8))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA, nasyc=False)


def sala_zwiadowca(o):
    pal = dict(o["paleta"], a="BC7E2A", aj="DEA24C", ad="80520E", n="4E8ED0", nd="30609A", nj="84B8EA", z="ECB62C")
    K, cz = czasza("a", "ad", rant="n", r=0.12, otw=64, T=4.14, dol=1.98, czolo=3.28, szpic=0.08, faldy=0.02,
                   kopula=(3.0, 1.85))
    cz.append(K.pas("n", 3.56, 0.1, 0.045, wys=0.02, n=36, tony=[{"ny": [0.4, 1.0], "ton": "nj"}]))
    for y in (3.44, 3.68):
        cz.append(K.pas("z", y, 0.025, 0.025, wys=0.045, n=36))
    cz += lapka(K.pkt(270, 3.58, 0.13), 1.0, "zj", "nd")
    cz.append(loft(S, [(0, 3.95, -0.3), (0, 4.24, -0.7), (0, 4.0, -1.15), (0, 3.5, -1.3)], [0.62, 0.38, 0.2, 0.04],
                   [0.42, 0.26, 0.15, 0.04], "a", segm=18, konce=("kopula", "szpic"), ile=15, bez_decymacji=True))
    cz += pioro((1.12, 3.45, 0.2), (1.9, 4.75, -0.35), 0.26, "n", "nj", "z", wygiecie=(0.12, 0.05, 0.0))
    cz += plaszczyk("a", "aj", "ad", y0=1.4, y1=1.96, a1=1.34, rant="n")
    cz += uszy_w("a", "u", dy=0.06, dx=0.14, s=0.95, dz=-0.05)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA, nasyc=False)


HELMY = {
    "kot_rycerz_podworkowy_helm": ("las_woj1", podworkowy, "Garnek po Zupie"),
    "kot_rycerz_targowy_helm": ("las_woj2", targowy, "Durszlak Bojowy"),
    "kot_rycerz_kuchenny_helm": ("las_woj3", kuchenny, "Kask z Kubła"),
    "kot_rycerz_mleczarz_helm": ("las_woj4", mleczarz, "Hełm z Bańki na Mleko"),
    "kot_rycerz_giermek_helm": ("las_woj5", giermek, "Hełm Giermka"),
    "mag_turban_z_recznika": ("las_mag4", turban, "Turban z Ręcznika"),
    "zwiad_kaptur_klusownika": ("las_zwiad4", klusownik, "Kaptur Kłusownika"),
    "bagno_rechotek_helm": ("bagno_rechotek", rechotek, "Żabi Kaptur z Oczkami"),
    "dzungla_turysta_helm": ("dzungla_turysta", turysta, "Kask Korkowy z Wiatraczkiem"),
    "dzungla_pirat_helm": ("dzungla_pirat", pirat, "Kapelusz Pirata z Papugą"),
    "dzungla_kokos_helm": ("dzungla_kokos", kokos, "Czapka z Połówki Kokosa"),
    "dzungla_wrozbita_helm": ("dzungla_wrozbita", wrozbita, "Turban z Piórami Papugi"),
    "dzungla_ananas_helm": ("dzungla_ananas", ananas, "Hełm z Ananasa"),
    "pustynia_zwykly_piaskownica_helm": ("pustynia_zwykly_piaskownica", piaskownica, "Wiaderko Rycerza Piaskownicy"),
    "pustynia_zwykly_kaktus_helm": ("pustynia_zwykly_kaktus", kaktus, "Doniczka Kaktusowego Zabijaki"),
    "sala_wojownik_helm": ("sala_wojownik", sala_wojownik, "Hełm Rycerza Cechu"),
    "sala_zwiadowca_helm": ("sala_zwiadowca", sala_zwiadowca, "Kaptur Tropiciela Cechu"),
}
