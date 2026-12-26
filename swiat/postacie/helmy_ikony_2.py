# -*- coding: utf-8 -*-
"""NAKRYCIA GŁOWY WEDŁUG IKON, seria druga (Paweł 26.12.2026: „przerób te 26 kapeluszy na nowe”).
Budowa, kontrola i plansze przez helmy_ikony.py (wpisy z HELMY dopinają się tam same). Nic nie wgrywa.

Układ świata kota: +X w prawo na kadrze z przodu, +Y góra, +Z przód. Klocek głowy x ±0,85, y 1,85–3,15, z ±0,75;
oczy sięgają y 2,94. Kąt obwodu: 0 = +X, 90 = tył, 270 = przód.
"""
import math
import os

from swiat.postacie import helmy_ikony as H
from swiat.postacie.helmy_ikony import S, SZ, ZG, kula, loft, stozek, linia, petla, lisc_bl, _obwod, uszka
from swiat.postacie.helmy_ikony import _minus, _iloczyn, _norm, _miedzy

# builder z dodatkowym typem "siatka" (nadzbiór oryginału)
ZG.SKRYPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "helmy_ikony_2_blender.py")

USZY = ["LeftEar", "RightEar"]


# =========================================================================== siatki
def mesh(v, f, ton, tony=None, siatka=S):
    return {"typ": "siatka", "siatka": siatka, "v": [[round(c, 4) for c in p] for p in v], "f": f, "ton": ton,
            "tony": tony or [], "bez_decymacji": True}


def rondo(ton, spod, r_in=(0.98, 0.88), r_out=(1.75, 1.6), y_in=3.2, y_out=lambda k: 3.2, grub=0.09,
          promien=lambda k: 1.0, n=56, m=4, cz=-0.02, tony=None, brzeg=None, gr_brzeg=0.05):
    """Rondo kapelusza o zmiennej wysokości (`y_out(kąt)`) i zmiennym wysięgu (`promien(kąt)`, np. wyszczerbienia).
    `brzeg` = ton wałka po zewnętrznej krawędzi."""
    def pkt(i, j, dol):
        k = 360.0 * i / n
        t = j / float(m)
        xa, za = _obwod(k, r_in[0], r_in[1], 4.0, cz)
        p = promien(k)
        xb, zb = _obwod(k, r_out[0] * p, r_out[1] * p, 2.1, cz)
        y = y_in + (y_out(k) - y_in) * t ** 1.6
        g = grub * (1.0 - 0.45 * t)
        return (xa + (xb - xa) * t, y - (g if dol else 0.0), za + (zb - za) * t)
    v, f = [], []
    for dol in (False, True):
        for j in range(m + 1):
            v += [pkt(i, j, dol) for i in range(n)]
    W = (m + 1) * n

    def nr(i, j, dol):
        return (W if dol else 0) + j * n + i % n
    for i in range(n):
        for j in range(m):
            for dol in (False, True):
                f.append([nr(i, j, dol), nr(i + 1, j, dol), nr(i + 1, j + 1, dol), nr(i, j + 1, dol)])
        for j in (0, m):
            f.append([nr(i, j, False), nr(i + 1, j, False), nr(i + 1, j, True), nr(i, j, True)])
    cz_ = [mesh(v, f, ton, [{"ny": [-1.0, -0.5], "ton": spod}] + (tony or []))]
    if brzeg:
        pts = []
        for i in range(n + 1):
            a, b = pkt(i % n, m, False), pkt(i % n, m, True)
            pts.append(_miedzy(a, b, 0.5))
        cz_.append(loft(S, pts, gr_brzeg, gr_brzeg, brzeg, segm=6, szer=(0, 1, 0), konce=("otwarty", "otwarty"),
                        bez_decymacji=True))

    def na(k, t, wys=0.03):
        p = pkt_t(k, t, pkt, n, m)
        return (p[0], p[1] + wys, p[2])
    return cz_, na


def pkt_t(k, t, pkt, n, m):
    """Punkt wierzchu ronda pod kątem k (stopnie) i w ułamku t od głowy do brzegu."""
    i = (k % 360.0) / 360.0 * n
    j = max(0.0, min(1.0, t)) * m
    i0, j0 = int(i), min(m - 1, int(j))
    u, w = i - i0, j - j0
    a = _miedzy(pkt(i0 % n, j0, False), pkt((i0 + 1) % n, j0, False), u)
    b = _miedzy(pkt(i0 % n, j0 + 1, False), pkt((i0 + 1) % n, j0 + 1, False), u)
    return _miedzy(a, b, w)


def stozkowy(os_pts, promienie, ton, tony=None, segm=26, ile=20, splasz=0.92, konce=("plaski", "kopula")):
    """Czubek kapelusza po osi `os_pts`; pierwszy przekrój prawie kwadratowy jak głowa. Promienie z przewężeniami
    i zgrubieniami dają fałdy."""
    return loft(S, os_pts, promienie, [r * splasz for r in promienie], ton, n=2.4, segm=segm, konce=konce, kopula=0.6,
                ile=ile, bez_decymacji=True, tony=tony or [])


# --------------------------------------------------------------------------- kaptur / miękki hełm
class Kaptur:
    """Gładka czasza wokół głowy z otworem na twarz: szczyt `T`, dolny brzeg `dol`, nad twarzą `czolo`, połówka
    otworu `otw` stopni; `szpic` = obniżenie środka brzegu nad czołem (V); `faldy` = falowanie dołu."""

    def __init__(self, T=4.02, dol=1.98, czolo=3.22, otw=56.0, a=1.17, b=1.05, szpic=0.0, faldy=0.02, cz=-0.03, kopula=(3.2, 2.4)):
        self.y_k, self.p_k = kopula
        self.T, self.dol, self.czolo, self.otw, self.a, self.b, self.szpic, self.faldy, self.cz = \
            T, dol, czolo, otw, a, b, szpic, faldy, cz

    def brzeg(self, k):
        d = abs(((k - 270.0 + 180.0) % 360.0) - 180.0)
        if d >= self.otw:
            return self.dol
        u = d / self.otw
        y = self.czolo - (self.czolo - self.dol) * u ** 5
        return y - self.szpic * max(0.0, 1.0 - u / 0.28)

    def pkt(self, k, y, wys=0.0):
        if y <= self.y_k:
            s = 1.0 + self.faldy * max(0.0, (2.6 - y) / 0.6) * (1.0 + math.cos(math.radians(9 * k)))
        else:
            q = min(1.0, (y - self.y_k) / (self.T - self.y_k))
            s = max(0.0, 1.0 - q ** self.p_k) ** (1.0 / self.p_k)
        x, z = _obwod(k, self.a * s + wys * (s > 0.05), self.b * s + wys * (s > 0.05), 2.7 if y < 3.3 else 2.4, self.cz)
        return (x, y, z)

    def czesci(self, ton, spod, tony=None, n=48, m=12, grub=0.07):
        v, f = [], []
        for wew in (0, 1):
            for i in range(n):
                k = 360.0 * i / n
                lo = self.brzeg(k)
                for j in range(m):                                            # od brzegu do podbiegunowego pierścienia
                    u = j / float(m)
                    y = lo + (self.T - 0.04 - lo) * (1.0 - (1.0 - u) ** 1.25)
                    p = self.pkt(k, y)
                    if wew:
                        p = (p[0] * (1 - grub), min(p[1], self.T - 0.1), p[2] * (1 - grub))
                    v.append(p)
        W = n * m
        for wew in (0, 1):
            szczyt = len(v)
            v.append((0.0, self.T - (0.1 if wew else 0.0), self.cz))
            for i in range(n):
                a, b = i * m + wew * W, ((i + 1) % n) * m + wew * W
                for j in range(m - 1):
                    f.append([a + j, b + j, b + j + 1, a + j + 1])
                f.append([a + m - 1, b + m - 1, szczyt])
        for i in range(n):
            a, b = i * m, ((i + 1) % n) * m
            f.append([a, b, b + W, a + W])
        return [mesh(v, f, ton, tony)]

    def obrzeze(self, ton, r=0.07, od=212.0, do=328.0, segm=8):
        """Zawinięty brzeg otworu na twarz (od skroni przez czoło do skroni)."""
        pts = []
        for i in range(29):
            k = od + (do - od) * i / 28.0
            pts.append(self.pkt(k, self.brzeg(k), 0.0))
        return loft(S, pts, r, r, ton, segm=segm, szer=(0, 0, 1), kopula=0.7, bez_decymacji=True)

    def pas(self, ton, y, pol, grub, wys=0.03, skos=0.0, faza=0.0, od=0.0, do=360.0, n=30, tony=None):
        """Zawój (turban): taśma po czaszy na wysokości y, pochylona o `skos` w stronę kąta `faza`."""
        pts = []
        for i in range(n + 1):
            k = od + (do - od) * i / float(n)
            yy = y + skos * math.cos(math.radians(k - faza))
            pts.append(self.pkt(k, min(yy, self.T - 0.05), wys))
        return loft(S, pts, pol, grub, ton, segm=7, szer=(0, 1, 0),
                    konce=("otwarty", "otwarty") if do - od >= 360 else ("kopula", "kopula"), kopula=0.6,
                    bez_decymacji=True, tony=tony or [])


def szal(ton, jasny, ciemny, y0=1.7, y1=2.04, n=40, wask=False):
    """Chusta opadająca z kaptura na ramiona: luźny stożek z falami i szpicem z przodu (pyszczek wolny)."""
    def pkt(i, t, wew):
        k = 360.0 * i / n
        d = abs(((k - 270.0 + 180.0) % 360.0) - 180.0)
        dol = y0 - 0.38 * max(0.0, 1.0 - d / 55.0) + 0.06 * math.sin(math.radians(7 * k))
        if wask:                                                          # nie sterczy poza łokcie
            a_ = 1.07 + 0.11 * t + 0.03 * math.sin(math.radians(9 * k)) * t + 0.05 * math.sin(math.pi * min(1.0, t * 2.2))
        else:
            a_ = 1.08 + 0.34 * t + 0.05 * math.sin(math.radians(9 * k)) * t + 0.07 * math.sin(math.pi * min(1.0, t * 2.2))
        x, z = _obwod(k, a_, a_ * 0.82, 2.5, -0.06)
        s_ = 0.93 if wew else 1.0
        gora = y1 - 0.2 * max(0.0, 1.0 - d / 65.0)                         # z przodu niżej: broda i pyszczek wolne
        return (x * s_, gora + (dol - gora) * t, z * s_)
    m = 5
    v = [pkt(i, j / float(m), w) for w in (0, 1) for j in range(m + 1) for i in range(n)]
    W = (m + 1) * n
    f = []
    for i in range(n):
        k = (i + 1) % n
        for w in (0, 1):
            for j in range(m):
                f.append([w * W + j * n + i, w * W + j * n + k, w * W + (j + 1) * n + k, w * W + (j + 1) * n + i])
        for j in (0, m):
            f.append([j * n + i, j * n + k, W + j * n + k, W + j * n + i])
    cz = [mesh(v, f, ton, [{"ny": [0.45, 1.0], "ton": jasny}])]
    for t, ton_, faz, r in ((0.12, jasny, 0.6, 0.075), (0.56, ciemny, 2.4, 0.04)):      # dwie fałdy
        pts = []
        for i in range(n + 1):
            p = pkt(i % n, min(1.0, t + 0.1 * math.sin(math.radians(2 * 360.0 * i / n) + faz)), 0)
            pts.append((p[0] * 1.015, p[1], p[2] * 1.015))
        cz.append(loft(S, pts, r, r, ton_, segm=6, szer=(0, 1, 0), konce=("otwarty", "otwarty"), bez_decymacji=True))
    return cz


def uszy_male(ton, srodek, dz=-0.04, s=0.75):
    """Uszy z ikony o 25% krótsze niż w serii pierwszej."""
    def m(p):
        return (p[0] * (0.95), 3.66 + (p[1] - 3.68) * s, p[2])
    cz = uszka(ton, srodek, dz=dz)
    for c in cz:
        c["punkty"] = [list(m(p)) for p in c["punkty"]]
        c["a"] = [v * 0.88 for v in c["a"]] if isinstance(c["a"], list) else c["a"] * 0.88
    return cz


def zwis(ton, ciemny, pkt, szer):
    """Miękko zwisająca końcówka chusty (lekka fala, zwęża się, ciemny brzeg)."""
    return loft(S, pkt, szer, [0.055] * (len(szer) - 1) + [0.02], ton, n=2.4, segm=10, szer=(1, 0, 0.3),
                konce=("kopula", "kopula"), kopula=0.5, ile=17, bez_decymacji=True,
                tony=[{"t": [0.88, 1.0], "ton": ciemny}])


def ogon_szala(ton, ciemny, x=-1.0, z=0.5, y0=2.05, y1=1.05):
    return loft(S, [(x, y0, z), (x * 1.16, (y0 + y1) / 2, z + 0.22), (x * 1.12, y1, z + 0.16)], [0.16, 0.2, 0.15],
                [0.07, 0.05, 0.035], ton, n=3.0, segm=10, szer=(1, 0, 0.3), konce=("kopula", "plaski"), ile=9,
                bez_decymacji=True, tony=[{"t": [0.86, 1.0], "ton": ciemny}])


def opaska_czapki(ton, y, a, b, pol=0.13, tony=None, n=2.4):
    return petla(y, a, b, pol, 0.06, ton, n=n, tony=tony)


def kopulka(y0, y1, a, b, ton, p=2.5, cz=-0.03, n=48, m=12, wgniec=0.0, od=0.0, do=360.0, tony=None, zwez=0.1):
    """Gładka główka kapelusza z jednej bryły (bez tarasów). `wgniec` = podłużne wgniecenie szczytu.
    Zwraca (część, punkt(kąt, q, wys)); q=0 dół, q=1 szczyt."""
    def pkt(k, q, wys=0.0):
        ph = min(1.0, max(0.0, q)) * math.pi / 2
        s = max(0.0, math.cos(ph)) ** (2.0 / p) * (1.0 - zwez * math.sin(ph))
        h = math.sin(ph) ** (2.0 / p)
        x, z_ = _obwod(k, a * s + (wys if s > 0.05 else 0.0), b * s + (wys if s > 0.05 else 0.0), 2.4, cz)
        y = y0 + (y1 - y0) * h - wgniec * math.exp(-(x / 0.3) ** 2) * max(0.0, (h - 0.6) / 0.4) ** 1.5
        return (x, y + (wys if q > 0.9 else 0.0), z_)
    peln = do - od >= 360.0
    seg = n if peln else max(4, int(round(n * (do - od) / 360.0)))
    ile = seg if peln else seg + 1
    v, f = [], []
    for j in range(m):
        v += [pkt(od + (do - od) * i / float(seg), j / float(m)) for i in range(ile)]
    g = len(v)
    v.append(pkt(od, 1.0))
    for i in range(seg):
        i2 = (i + 1) % ile
        for j in range(m - 1):
            f.append([j * ile + i, j * ile + i2, (j + 1) * ile + i2, (j + 1) * ile + i])
        f.append([(m - 1) * ile + i, (m - 1) * ile + i2, g])
    return mesh(v, f, ton, tony), pkt


def grzyb(q, r, pochyl=(0.0, 1.0, 0.0), czapka="r", trzon="k"):
    u = _norm(pochyl)
    g = tuple(q[i] + u[i] * r * 1.5 for i in range(3))
    cz = [stozek(S, q, g, r * 0.42, trzon, r1=r * 0.36, segm=8)]
    cz.append(loft(S, [g, tuple(g[i] + u[i] * r * 0.35 for i in range(3)), tuple(g[i] + u[i] * r * 0.95 for i in range(3))],
                   [r * 1.15, r * 0.9, 0.02], [r * 1.15, r * 0.9, 0.02], czapka, n=2.0, segm=12,
                   konce=("plaski", "kopula"), ile=7, bez_decymacji=True))
    for kat, h in ((250, 0.42), (320, 0.55), (180, 0.55), (40, 0.45)):
        k = math.radians(kat)
        rr = r * (1.02 - h * 0.7)
        p = (g[0] + rr * math.cos(k), g[1] + r * h, g[2] - rr * math.sin(k))
        cz.append(kula(S, p, r * 0.17, "k", segm=6, n=4))
    return cz


def swiatlo(siatka, p, r, ton="n"):
    return kula(siatka, p, r, ton, segm=8, n=6)


def krysztal(siatka, p, r, h, ton, pochyl=0.0):
    return ZG.klejnot(siatka, p, r, h, ton, segm=5, rot=(0, 0, pochyl))


def wynik(pal, cz, uszy_kolor=None, srodek="F0A6B4", zaczep=None, okrywa=None, ukryte_uszy=False, lzej=1.0, neon=None):
    d = {"paleta": pal, "czesci": cz, "budzet": 7600, "okrywa": okrywa or SZ.GLOWA_WIERZCH, "swiec_nowe": True,
         "lzej": lzej}
    if ukryte_uszy:
        d["uszy"], d["zakrywa"] = None, USZY
    elif uszy_kolor:
        d["uszy"] = {"kolor": uszy_kolor, "srodek": srodek}
    if neon:
        d["neon"] = neon
    if zaczep:
        d["zaczepy"] = {"Efekt_Iskry": zaczep}
    return d


# =========================================================================== partia A
def arcydruid(o):
    pal = dict(o["paleta"], a="56732C", ad="39501C", aj="789A3C", b="6E4A28", bd="4A2F18", bj="93693E", r="C9402C",
               k="F1E8D2", l="8CB840", n="E8FF7E")

    def y_out(k):
        return 3.2 + 0.17 * math.sin(math.radians(3 * k + 40)) + 0.1 * math.sin(math.radians(k)) - 0.04

    def szczerby(k):
        p = 1.0 + 0.05 * math.sin(math.radians(5 * k))
        for kat, gl in ((205, 0.2), (335, 0.17), (20, 0.12), (150, 0.14), (283, 0.1)):
            d = abs(((k - kat + 180) % 360) - 180)
            p -= gl * max(0.0, 1.0 - d / 11.0)
        return p
    cz, na = rondo("a", "ad", r_out=(1.84, 1.6), y_in=3.24, y_out=y_out, grub=0.12, promien=szczerby, n=64, brzeg="ad")
    os_ = [(0, 3.14, -0.02), (0, 3.55, -0.05), (-0.06, 3.98, -0.12), (0.0, 4.34, -0.2), (0.3, 4.62, -0.26),
           (0.72, 4.64, -0.28), (1.06, 4.42, -0.28), (1.46, 4.44, -0.28)]
    cz.append(stozkowy(os_, [1.15, 0.9, 0.66, 0.5, 0.34, 0.21, 0.13, 0.05], "a", segm=28, ile=26,
                       tony=[{"ny": [0.75, 1.0], "ton": "aj"}]))
    cz.append(petla(3.38, 1.05, 0.98, 0.15, 0.06, "b", n=2.6, faluj=0.02,
                    tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    cz.append(petla(3.44, 1.085, 1.01, 0.025, 0.025, "bd", n=2.6, faluj=0.03, faz=1.0, segm=5))
    for x, y, z, r in ((0.45, 4.05, 0.45, 0.19), (-0.5, 3.74, 0.6, 0.23), (-0.12, 4.36, 0.18, 0.13),
                       (0.78, 3.62, 0.5, 0.15), (0.45, 4.66, -0.12, 0.13)):               # kępy mchu
        cz.append(kula(S, (x, y, z - 0.12), r, "aj", skala=(1.25, 0.75, 0.8), segm=9, n=6))
    for k, t, r, u in ((228, 0.42, 0.27, (-0.35, 1.0, 0.2)), (260, 0.3, 0.21, (-0.1, 1.0, 0.25)),
                       (338, 0.38, 0.25, (0.45, 1.0, 0.1))):
        cz += grzyb(na(k, t, -0.04), r, u)
    cz += grzyb((1.28, 4.48, -0.26), 0.15, (0.1, 1.0, 0.0))
    for zn in (1, -1):                                                                # listki z przodu czubka
        cz += lisc_bl((0.14, 3.66, 0.87), (0.14 + 0.34 * zn, 3.96, 0.8), 0.13, "l", "k", (0.7, -0.7 * zn, 0))
    cz.append(kula(S, (0.14, 3.68, 0.89), 0.075, "k", segm=8, n=5))
    for p in ((-1.45, 3.95, 0.5), (1.5, 3.75, 0.7), (0.5, 4.95, 0.1)):
        cz.append(swiatlo("Swiec_Swietliki", p, 0.07))
    return wynik(pal, cz, uszy_kolor="56732C", zaczep=(0.0, 4.0, 0.9))


def szlam(o):
    pal = dict(o["paleta"], g="7ECB22", gj="C4F05A", gd="4C8E12", p="7A34A8", pj="9C50CC", pd="531E78", z="D9A63C",
               zj="F6D272", zd="9A701E", n="C27BFF")

    def y_out(k):
        return 3.2 + 0.14 * math.sin(math.radians(2 * k + 90)) + 0.12 * math.sin(math.radians(3 * k)) * 0.6
    cz, na = rondo("g", "gd", r_out=(1.78, 1.55), y_in=3.24, y_out=y_out, grub=0.14, n=64, brzeg="g", gr_brzeg=0.1,
                   tony=[{"ny": [0.93, 1.0], "ton": "gj"}])
    for k, dl, r in ((200, 0.55, 0.13), (222, 0.3, 0.1), (318, 0.42, 0.12), (345, 0.24, 0.09), (160, 0.35, 0.1),
                     (28, 0.3, 0.1), (100, 0.3, 0.1)):                                      # krople z brzegu
        p = na(k, 0.99, -0.07)
        cz.append(loft(S, [p, (p[0], p[1] - dl * 0.6, p[2]), (p[0], p[1] - dl, p[2])], [r, r * 0.5, r * 0.85],
                       [r, r * 0.5, r * 0.85], "g", segm=10, konce=("kopula", "kopula"), ile=9, bez_decymacji=True))
    os_ = [(0, 3.14, -0.02), (0, 3.55, -0.05), (-0.05, 4.0, -0.1), (0.12, 4.42, -0.14), (0.55, 4.66, -0.14),
           (1.0, 4.52, -0.12), (1.18, 4.14, -0.1), (1.18, 3.84, -0.08)]
    cz.append(stozkowy(os_, [1.08, 0.9, 0.7, 0.54, 0.38, 0.24, 0.13, 0.09], "g", segm=28, ile=26,
                       tony=[{"ny": [0.72, 1.0], "ton": "gj"}]))
    cz.append(kula(S, (1.18, 3.78, -0.08), 0.15, "g", segm=10, n=8, tony=[{"ny": [0.6, 1.0], "ton": "gj"}]))
    cz.append(petla(3.45, 1.03, 0.97, 0.17, 0.07, "p", n=2.6, tony=[{"ny": [0.35, 1.0], "ton": "pj"}]))
    cz.append(petla(3.34, 1.075, 1.01, 0.03, 0.03, "pd", n=2.6, faluj=0.03, segm=5))
    zf = 1.02                                                                        # klejnot w złotym rombie
    cz.append(loft(S, [(0, 3.47, zf - 0.08), (0, 3.47, zf + 0.06)], [0.33, 0.31], [0.33, 0.31], "z", n=1.15, segm=16,
                   konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.3, 1.0], "ton": "zj"}]))
    cz.append(ZG.klejnot("Swiec_Ametyst", (0, 3.47, zf + 0.14), 0.17, 0.22, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    for x, y, z, r in ((-0.3, 4.05, 0.66, 0.14), (-0.45, 3.74, 0.78, 0.085), (0.18, 4.32, 0.38, 0.1),
                       (0.5, 3.86, 0.7, 0.11)):                                            # bąble
        cz.append(kula(S, (x, y, z - 0.03), r, "gj", skala=(1.0, 1.0, 0.5), segm=12, n=6))
        cz.append(kula(S, (x - r * 0.3, y + r * 0.35, z + r * 0.45 - 0.03), r * 0.22, "zj", segm=6, n=4))
    cz.append(kula(S, na(245, 0.55, 0.0), 0.15, "gj", skala=(1.3, 0.4, 1.0), segm=12, n=6))
    return wynik(pal, cz, uszy_kolor="7ECB22", zaczep=(0.0, 3.47, 1.25), neon={"Swiec_Ametyst": "5A14A0"})


def piaskowir(o):
    pal = dict(o["paleta"], d="BC7E3E", dj="DCA45E", dd="7E5026", e="D2A766", ej="E4C084", ed="9C7240", p="7E3CB4",
               pj="A25CD8", r="EC5C9E", rj="FF9CC8", q="3CCFD0", qj="A8F6F0", n="C27BFF")

    def y_out(k):
        return 3.24 + 0.13 * math.sin(math.radians(2 * k)) + 0.1 * math.sin(math.radians(k))
    cz, na = rondo("d", "dd", r_out=(1.82, 1.58), y_in=3.24, y_out=y_out, grub=0.1, n=64, brzeg="dj", gr_brzeg=0.065,
                   tony=[{"ny": [0.93, 1.0], "ton": "dj"}])
    cz.append(loft(S, [(0, 3.14, -0.02), (0, 3.6, -0.03)], [1.07, 0.92], [0.98, 0.84], "ed", n=2.6, segm=28,
                   konce=("plaski", "kopula"), kopula=0.3, ile=6, bez_decymacji=True))
    # zawinięty „wir”: spiralny wałek coraz węższy, zakończony loczkiem
    pts, rr = [], []
    N = 66
    for i in range(N + 1):
        u = i / float(N)
        kat = math.radians(250 + 360 * 3.1 * u)
        R = 0.72 * (1.0 - u) ** 0.85 + 0.03
        pts.append((R * math.cos(kat), 3.6 + 1.12 * u, -0.04 - R * math.sin(kat) * 0.9))
        rr.append(0.29 * (1.0 - u) ** 0.55 + 0.05)
    cz.append(loft(S, pts, rr, [r * 0.82 for r in rr], "e", n=2.0, segm=14, szer=(0, 1, 0), kopula=0.6,
                   bez_decymacji=True, tony=[{"ny": [0.55, 1.0], "ton": "ej"}, {"ny": [-1.0, -0.45], "ton": "ed"}]))
    rowek = []                                                  # ciemniejszy tor w rowkach spirali
    for i in range(0, 57):
        u = i / float(N)
        kat = math.radians(250 + 360 * 3.1 * u)
        R = 0.72 * (1.0 - u) ** 0.85 + 0.03 + 0.12 * (1.0 - u)
        rowek.append((R * math.cos(kat), 3.6 + 1.12 * u + 0.17 * (1.0 - u) + 0.02, -0.04 - R * math.sin(kat) * 0.9))
    cz.append(loft(S, rowek, 0.075, 0.075, "ed", segm=6, szer=(0, 1, 0), kopula=0.6, bez_decymacji=True))
    x0, _y, z0 = pts[-1]
    cz.append(loft(S, [(x0, 4.7, z0), (x0 + 0.02, 4.98, z0), (x0 + 0.24, 5.1, z0), (x0 + 0.42, 4.96, z0),
                       (x0 + 0.34, 4.82, z0)], [0.16, 0.12, 0.085, 0.055, 0.02], [0.14, 0.11, 0.08, 0.05, 0.02], "e",
                   segm=10, szer=(0, 0, 1), konce=("kopula", "szpic"), ile=13, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.0], "ton": "ej"}]))
    cz.append(petla(3.45, 1.02, 0.95, 0.16, 0.08, "p", n=2.6, tony=[{"ny": [0.35, 1.0], "ton": "pj"}]))
    for p, r, h, ton, poch in (((0.62, 4.02, 0.56), 0.14, 0.38, "q", -24), ((0.36, 3.84, 0.8), 0.11, 0.24, "r", -6),
                               ((0.86, 3.86, 0.42), 0.09, 0.22, "qj", -46), ((-0.66, 4.02, 0.4), 0.09, 0.2, "r", 30),
                               ((-0.82, 3.82, 0.45), 0.08, 0.18, "q", 52)):
        cz.append(krysztal(S, p, r, h, ton, poch))
    for k, t in ((235, 0.6), (300, 0.72), (205, 0.45)):
        cz.append(kula(S, na(k, t, -0.01), 0.085, "r", skala=(1.3, 0.55, 1.0), segm=8, n=5))
    cz.append(ZG.klejnot("Swiec_Ametyst", (0.0, 3.47, 1.03), 0.1, 0.13, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    return wynik(pal, cz, uszy_kolor="BC7E3E", zaczep=(0.0, 3.47, 1.2))


def cierniogon(o):
    pal = dict(o["paleta"], g="3E5A46", gj="587C62", gd="26392C", t="7ACBA8", tj="B4EFD2", td="459074", r="D8428A",
               rj="FF82BC", p="6E4CC0", pj="9A7CE4", s="F4F1E4", n="C27BFF")
    K = Kaptur(T=4.0, czolo=3.24, otw=62, szpic=0.2)
    cz = K.czesci("g", "gd", tony=[{"ny": [0.75, 1.0], "ton": "gj"}], n=40, m=10)
    cz.append(K.obrzeze("gj", r=0.085))
    cz += szal("g", "gj", "gd", y0=1.7, y1=2.04)
    cz += uszka("g", "u", dz=-0.04, h=-0.06)
    pal["u"] = "D98C94"
    # ogon z kulek kaktusa: od karku prawym bokiem w górę i łukiem nad głowę
    tor = [(0.55, 2.35, -1.05), (1.45, 2.55, -0.85), (1.86, 3.25, -0.6), (1.9, 4.05, -0.45), (1.62, 4.72, -0.3),
           (1.02, 5.12, -0.18), (0.34, 5.16, -0.08)]
    dl, _a, _b = ZG.gesto(tor, [0.3] * len(tor), [0.3] * len(tor), 61)
    for nr, i in enumerate((0, 7, 14, 21, 27, 33, 39, 44, 49, 54, 59)):
        p = dl[i]
        r = 0.38 - 0.013 * nr
        cz.append(kula(S, tuple(p), r, "t", segm=11, n=8, tony=[{"ny": [0.55, 1.0], "ton": "tj"},
                                                               {"ny": [-1.0, -0.5], "ton": "td"}]))
        for dx, dy, dz in ((0.35, 0.6, 0.72), (-0.45, -0.05, 0.89), (0.75, -0.4, 0.52)):
            cz.append(kula(S, (p[0] + dx * r, p[1] + dy * r, p[2] + dz * r), 0.042, "s", segm=4, n=3))
    q = (-0.12, 5.1, -0.06)                                                          # kwiat i żądło na końcu
    for kat in (30, 85, 140, 195, 250, 310):
        k = math.radians(kat)
        cz.append(SZ.lisc(S, q, (q[0] + 0.45 * math.cos(k), q[1] + 0.45 * math.sin(k), q[2] + 0.12), 0.15,
                          "r" if kat % 2 == 0 and kat not in (140, 310) else "rj", szer=(-math.sin(k), math.cos(k), 0),
                          grub=0.04))
    cz.append(loft(S, [(q[0] - 0.05, q[1], q[2]), (-0.62, 4.98, 0.0), (-0.98, 4.66, 0.02), (-1.02, 4.3, 0.04)],
                   [0.2, 0.16, 0.09, 0.012], [0.18, 0.14, 0.08, 0.012], "p", segm=10, konce=("kopula", "szpic"), ile=11,
                   bez_decymacji=True, tony=[{"ny": [0.55, 1.0], "ton": "pj"}]))
    cz.append(swiatlo("Swiec_Ametyst", (q[0], q[1], q[2] + 0.17), 0.11))
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA, zaczep=(q[0], q[1], q[2] + 0.3))


def skarabeusz(o):
    pal = dict(o["paleta"], a="C4762E", aj="E8A452", ad="8A4C1C", b="F0B866", u="DE8E86", t="6FD0BF", n="C27BFF")
    K = Kaptur(T=3.98, dol=2.02, czolo=3.2, otw=61, faldy=0.0)

    def brzeg(k, stary=K.brzeg):
        d = abs(((k - 270.0 + 180.0) % 360.0) - 180.0)
        y = stary(k)
        if d < 57:                                                  # nosal w V i policzki wcięte do przodu
            y -= 0.27 * max(0.0, 1.0 - d / 13.0)
            y -= 0.2 * max(0.0, 1.0 - abs(d - 41.0) / 14.0) if d > 27 else 0.0
        return y
    K.brzeg = brzeg
    cz = K.czesci("a", "ad", tony=[{"ny": [0.72, 1.0], "ton": "aj"}], n=60)
    cz.append(K.obrzeze("aj", r=0.085, segm=8))
    cz.append(K.pas("aj", 2.02, 0.055, 0.05, wys=0.01, od=-38, do=218, n=30))
    cz.append(loft(S, [K.pkt(270, y, 0.02) for y in (3.45, 3.62, 3.78, 3.9, 3.97)], 0.06, 0.04, "aj", segm=6,
                   szer=(1, 0, 0), ile=9, bez_decymacji=True))
    cz += uszka("a", "u", dz=-0.03, h=-0.08)
    for zn in (1, -1):                                                                # czułki z kulkami
        cz.append(loft(S, [(0.3 * zn, 3.86, 0.3), (0.42 * zn, 4.34, 0.32), (0.42 * zn, 4.7, 0.3), (0.62 * zn, 4.94, 0.28)],
                       0.055, 0.055, "a", segm=8, ile=11, bez_decymacji=True))
        cz.append(kula(S, (0.66 * zn, 4.98, 0.28), 0.17, "a", segm=14, n=9, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
    zf = K.pkt(270, 3.46)[2]
    cz.append(loft(S, [(0, 3.45, zf - 0.08), (0, 3.45, zf + 0.06)], [0.3, 0.28], [0.34, 0.32], "b", n=1.2, segm=16,
                   konce=("plaski", "plaski"), bez_decymacji=True))
    cz.append(ZG.klejnot("Swiec_Ametyst", (0, 3.45, zf + 0.14), 0.16, 0.23, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA, zaczep=(0.0, 3.45, zf + 0.25),
                 neon={"Swiec_Ametyst": "5A14A0"})


def astronom(o):
    pal = dict(o["paleta"], n="24506E", nj="3A7A92", nd="17354E", y="D9A238", yj="F6CE66", yd="96701C", q="8FD0F0",
               qj="E4F8FF", w="7FE8E0")

    def y_out(k):
        return 3.24 + 0.1 * math.sin(math.radians(k)) + 0.06 * math.cos(math.radians(2 * k))
    cz, na = rondo("n", "nd", r_out=(1.86, 1.62), y_in=3.24, y_out=y_out, grub=0.1, n=56, brzeg="y", gr_brzeg=0.07)
    os_ = [(0, 3.14, -0.02), (0, 3.6, -0.05), (-0.05, 4.18, -0.1), (-0.1, 4.8, -0.16), (-0.16, 5.36, -0.22)]
    cz.append(stozkowy(os_, [1.15, 0.86, 0.55, 0.28, 0.05], "n", segm=28, ile=16,
                       tony=[{"kat": [300, 345], "ton": "nj"}]))
    cz.append(petla(3.46, 1.02, 0.95, 0.14, 0.06, "y", n=2.6, tony=[{"ny": [0.4, 1.0], "ton": "yj"}]))
    cz.append(petla(3.57, 0.99, 0.92, 0.022, 0.022, "yd", n=2.6, segm=5))
    # luneta na opasce, skierowana w górę w bok
    p0, p1 = (0.3, 3.5, 1.02), (1.42, 4.16, 0.86)
    for u, v, r, ton in ((0.0, 0.36, 0.13, "yd"), (0.3, 0.72, 0.17, "y"), (0.66, 1.0, 0.22, "yj")):
        cz.append(loft(S, [_miedzy(p0, p1, u), _miedzy(p0, p1, v)], [r, r], [r, r], ton, segm=14,
                       konce=("plaski", "plaski"), bez_decymacji=True))
    for u, r in ((0.02, 0.15), (0.34, 0.185), (0.7, 0.24), (1.0, 0.25)):
        cz.append(loft(S, [_miedzy(p0, p1, u - 0.03), _miedzy(p0, p1, u + 0.03)], [r, r], [r, r], "yd", segm=14,
                       konce=("plaski", "plaski"), bez_decymacji=True))
    d = _norm(_minus(p1, p0))
    cz.append(loft(S, [tuple(p1[i] + d[i] * 0.03 for i in range(3)), tuple(p1[i] + d[i] * 0.09 for i in range(3))],
                   [0.19, 0.12], [0.19, 0.12], "q", segm=14, konce=("plaski", "kopula"), bez_decymacji=True))
    cz.append(kula(S, (p1[0] + d[0] * 0.14 - 0.06, p1[1] + d[1] * 0.14 + 0.07, p1[2] + 0.06), 0.045, "qj", segm=6, n=4))
    for x, y, z, r in ((-0.42, 3.92, 0.55, 0.075), (-0.18, 4.3, 0.35, 0.05), (0.22, 4.02, 0.55, 0.05)):   # gwiazdki
        for dx, dy in ((r * 1.8, 0), (0, r * 1.8)):
            cz.append(loft(S, [(x - dx, y - dy, z), (x, y, z), (x + dx, y + dy, z)], [0.008, r * 0.45, 0.008],
                           [0.008, 0.035, 0.008], "w", segm=6, szer=(dy and 1, dx and 1, 0), konce=("szpic", "szpic"),
                           bez_decymacji=True))
    return wynik(pal, cz, uszy_kolor="24506E")


def karawana(o):
    pal = dict(o["paleta"], a="EC9C76", aj="FFC4A0", ad="C06A4A", r="E2664E", rj="F88C70", rd="A8402E", e="8A5636",
               g="DCA838", gj="FAD468", gd="9C7220", u="E89C9A")
    K = Kaptur(T=4.04, dol=1.98, czolo=3.2, otw=64, a=1.11, b=1.02, faldy=0.035, kopula=(2.85, 1.85))
    cz = K.czesci("a", "ad", n=34, m=10)
    cz.append(K.obrzeze("aj", r=0.075, segm=6))
    # trzy szerokie, obłe zwoje: dwa krzyżują się na czole pod klejnotem, trzeci owija górę
    cz.append(K.pas("aj", 3.46, 0.17, 0.13, wys=0.015, skos=0.25, faza=0, n=28, tony=[{"ny": [-1.0, -0.35], "ton": "a"}]))
    cz.append(K.pas("a", 3.46, 0.17, 0.13, wys=0.03, skos=-0.25, faza=0, n=28, tony=[{"ny": [0.45, 1.0], "ton": "aj"}]))
    cz.append(K.pas("aj", 3.76, 0.14, 0.12, wys=0.0, skos=0.09, faza=105, n=28, tony=[{"ny": [-1.0, -0.35], "ton": "a"}]))
    for skos, faza, y in ((0.25, 0.0, 3.27), (-0.25, 0.0, 3.27), (0.09, 105.0, 3.6)):           # cień pod zwojami
        cz.append(K.pas("ad", y, 0.028, 0.028, wys=0.09, skos=skos, faza=faza, n=28))
    cz += uszy_male("e", "u")
    zf = K.pkt(270, 3.46)[2] + 0.17
    cz.append(loft(S, [(0, 3.48, zf - 0.08), (0, 3.48, zf + 0.04)], [0.2, 0.18], [0.27, 0.25], "g", segm=18,
                   konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.3, 1.0], "ton": "gj"}]))
    cz.append(kula(S, (0, 3.48, zf + 0.05), 0.13, "gj", skala=(0.9, 1.25, 0.45), segm=12, n=7))
    cz.append(loft(S, [(0, 3.3, zf), (0, 3.13, zf - 0.02), (0, 2.96, zf - 0.06)], [0.31, 0.15, 0.08],
                   [0.04, 0.04, 0.03], "g", n=4.0, segm=8, szer=(1, 0, 0), konce=("plaski", "plaski"), ile=7,
                   bez_decymacji=True, tony=[{"ny": [0.3, 1.0], "ton": "gj"}]))
    cz += szal("r", "rj", "rd", y0=1.7, y1=2.02, wask=True)
    cz.append(zwis("rj", "r", [(-0.92, 2.3, 0.62), (-1.1, 1.9, 0.82), (-0.98, 1.5, 0.84), (-1.06, 1.08, 0.76)],
                   [0.14, 0.2, 0.18, 0.12]))
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


def wydmy(o):
    pal = dict(o["paleta"], a="EFD9AE", aj="FFF0D0", ad="C4A474", b="8A5A34", bj="B07E4C", g="A87428", gj="CC9A44",
               gd="66431A", q="C4E6EE", qj="F6FFFF", u="E89C9A")
    K = Kaptur(T=4.04, dol=1.98, czolo=3.2, otw=61, a=1.11, b=1.02, faldy=0.03, szpic=0.13, kopula=(2.85, 1.85))
    cz = K.czesci("a", "ad", tony=[{"ny": [0.75, 1.0], "ton": "aj"}])
    cz.append(K.obrzeze("aj", r=0.085))
    cz += uszy_male("a", "u")
    cz.append(K.pas("b", 3.47, 0.085, 0.05, wys=0.04, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    zf = K.pkt(270, 3.45)[2] + 0.1
    for zn in (1, -1):                                                                # gogle na czole
        x = 0.42 * zn
        cz.append(loft(S, [(x, 3.47, zf - 0.12), (x, 3.47, zf + 0.05), (x, 3.47, zf + 0.11)], [0.36, 0.38, 0.32],
                       [0.27, 0.29, 0.23], "g", n=2.5, segm=24, szer=(1, 0, 0), konce=("plaski", "plaski"),
                       bez_decymacji=True, tony=[{"ny": [0.35, 1.0], "ton": "gj"}]))
        cz.append(kula(S, (x, 3.47, zf + 0.15), 0.26, "q", skala=(1.05, 0.72, 0.3), segm=18, n=8))
        cz.append(linia([(x - 0.13, 3.46, zf + 0.23), (x + 0.02, 3.57, zf + 0.23)], 0.028, "qj", segm=4))
    cz.append(linia([(-0.09, 3.47, zf + 0.04), (0.0, 3.52, zf + 0.06), (0.09, 3.47, zf + 0.04)], 0.05, "gd", ile=7))
    cz += szal("a", "aj", "ad", y0=1.68, y1=2.03, wask=True)
    cz.append(zwis("aj", "ad", [(-0.62, 1.82, 0.84), (-0.82, 1.52, 1.0), (-0.66, 1.2, 0.98), (-0.8, 0.9, 0.9)],
                   [0.15, 0.17, 0.14, 0.07]))
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_OKRYWA)


# =========================================================================== partia B
def pow_czapy(ton, spod, y_e, T, re=(1.75, 1.6), p=2.0, q=0.62, n=48, m=8, fala=0.03, cz=-0.02):
    """Pełny, wypukły kapelusz grzyba: wierzch od czubka do brzegu i spód wracający nad głowę. Zwraca (części,
    punkt(kąt, f) → (punkt, normalna) na wierzchu)."""
    def gora(k, f):
        x, zz = _obwod(k, re[0] * f, re[1] * f, 2.1, cz)
        y = y_e + (T - y_e) * max(0.0, 1.0 - f ** p) ** q
        y += fala * math.sin(math.radians(4 * k)) * f ** 4
        return (x, y, zz)
    v, f_ = [(0.0, T, cz)], []
    for j in range(1, m + 1):
        v += [gora(360.0 * i / n, j / float(m)) for i in range(n)]
    dol = len(v)
    for fr, dy in ((0.985, -0.11), (0.8, -0.07), (0.64, -0.11)):
        for i in range(n):
            x, zz = _obwod(360.0 * i / n, re[0] * fr, re[1] * fr, 2.1 if fr > 0.7 else 4.0, cz)
            v.append((x, y_e + dy + fala * math.sin(math.radians(4 * 360.0 * i / n)) * fr ** 4, zz))
    srodek = len(v)
    v.append((0.0, 3.2, cz))

    def r(j, i):
        return 1 + j * n + i % n
    for i in range(n):
        f_.append([0, r(0, i), r(0, i + 1)])
        for j in range(m - 1):
            f_.append([r(j, i), r(j + 1, i), r(j + 1, i + 1), r(j, i + 1)])
        a = [r(m - 1, i), dol + i, dol + n + i, dol + 2 * n + i]
        b = [r(m - 1, i + 1), dol + (i + 1) % n, dol + n + (i + 1) % n, dol + 2 * n + (i + 1) % n]
        for t in range(3):
            f_.append([a[t], a[t + 1], b[t + 1], b[t]])
        f_.append([a[3], srodek, b[3]])
    # ściany spodu w barwie blaszek
    czesc = mesh(v, f_, ton, [{"ny": [-1.0, -0.35], "ton": spod}])

    def punkt(k, f):
        a = gora(k, f)
        t1 = _minus(gora(k + 3.0, f), gora(k - 3.0, f))
        t2 = _minus(gora(k, min(1.0, f + 0.03)), gora(k, max(0.02, f - 0.03)))
        nr = _norm(_iloczyn(t1, t2))
        if nr[1] < 0:
            nr = tuple(-c for c in nr)
        return a, nr
    blaszki = []
    for i in range(30):
        k = 12.0 * i + 4
        pts = []
        for fr, dy in ((0.97, -0.105), (0.8, -0.045), (0.62, -0.02)):
            x, zz = _obwod(k, re[0] * fr, re[1] * fr, 2.1, cz)
            pts.append((x, y_e + dy, zz))
        blaszki.append(linia(pts, 0.02, "bd", segm=3))
    return [czesc] + blaszki, punkt


def plamy(punkt, lista, ton="k"):
    cz = []
    for k, f, r in lista:
        a, n_ = punkt(k, f)
        cz.append(loft(S, [tuple(a[i] - n_[i] * 0.05 for i in range(3)), tuple(a[i] + n_[i] * 0.035 for i in range(3))],
                       [r, r * 0.86], [r, r * 0.86], ton, n=2.0, segm=14, szer=(1, 0, 0), konce=("plaski", "plaski"),
                       bez_decymacji=True))
    return cz


def muchomor(o):
    pal = dict(o["paleta"], a="AE1C1E", aj="CC3230", ad="7E1014", k="F6E6C4", s="E8D4A8", bd="A98C5C", u="E89C9A",
               e="D8743A")
    cz, pt = pow_czapy("a", "s", 3.24, 4.42, re=(1.74, 1.6), p=2.2, q=0.6)
    cz[0]["tony"].append({"ny": [0.82, 1.0], "ton": "aj"})
    cz += plamy(pt, ((270, 0.5, 0.2), (232, 0.78, 0.17), (312, 0.72, 0.21), (200, 0.45, 0.15), (345, 0.42, 0.13),
                     (262, 0.88, 0.1), (330, 0.93, 0.11), (210, 0.9, 0.12), (20, 0.75, 0.18), (90, 0.55, 0.2),
                     (150, 0.75, 0.17), (60, 0.9, 0.11), (120, 0.3, 0.13), (290, 0.16, 0.14)))
    uszy = uszka("e", "u", dz=-0.02, h=-0.04)
    for c_ in uszy:
        c_["punkty"] = [[q[0] * 1.06, q[1] + 0.24, q[2]] for q in c_["punkty"]]
        for klucz in ("a", "b"):
            if isinstance(c_.get(klucz), list):
                c_[klucz] = [v_ * 1.12 for v_ in c_[klucz]]
    cz += uszy
    return wynik(pal, cz, ukryte_uszy=True, okrywa=SZ.GLOWA_WIERZCH)


def zarodnikarz(o):
    pal = dict(o["paleta"], a="3E8E42", aj="5CB054", ad="2A6A30", k="EEF0C4", s="D8D6AE", bd="8A8A62", u="F0A6B4")
    cz, pt = pow_czapy("a", "s", 3.22, 4.18, re=(1.9, 1.72), p=1.7, q=0.78, fala=0.05)
    cz[0]["tony"].append({"ny": [0.86, 1.0], "ton": "aj"})
    cz += plamy(pt, ((268, 0.55, 0.28), (318, 0.7, 0.21), (222, 0.66, 0.15), (200, 0.88, 0.14), (345, 0.9, 0.13),
                     (282, 0.22, 0.13), (30, 0.55, 0.19), (100, 0.65, 0.22), (160, 0.55, 0.2), (240, 0.9, 0.08)))
    cz += uszka("a", "u", dz=-0.02, h=-0.04)
    return wynik(pal, cz, ukryte_uszy=True)


def lejek(o):
    pal = dict(o["paleta"], a="969CA8", aj="C6CCD6", ad="646A78", y="F2B62C", yj="FFD866", w="F4F6FA", c="33363E")
    cz = [loft(S, [(0, y, -0.02) for y in (3.14, 3.34, 3.75, 4.15, 4.45)], [1.4, 1.22, 0.86, 0.52, 0.3],
               [1.3, 1.13, 0.8, 0.49, 0.28], "a", n=2.1, segm=40, konce=("plaski", "plaski"), bez_decymacji=True,
               tony=[{"kat": [296, 330], "ton": "aj"}])]
    cz.append(petla(3.17, 1.43, 1.33, 0.07, 0.07, "a", n=2.1, segm=8, tony=[{"ny": [0.45, 1.0], "ton": "aj"},
                                                                         {"ny": [-1.0, -0.3], "ton": "ad"}]))
    cz.append(petla(4.45, 0.315, 0.295, 0.035, 0.035, "ad", n=2.0, segm=6))
    cz.append(loft(S, [(0, 4.42, -0.02), (0.03, 4.85, -0.02), (0.07, 5.28, -0.02)], [0.25, 0.2, 0.165],
                   [0.25, 0.2, 0.165], "a", segm=20, konce=("plaski", "plaski"), ile=6, bez_decymacji=True,
                   tony=[{"kat": [296, 340], "ton": "aj"}]))
    cz.append(petla(5.28, 0.18, 0.18, 0.03, 0.03, "aj", n=2.0, segm=6))
    cz.append(kula(S, (0.07, 5.285, -0.02), 0.13, "c", skala=(1.0, 0.12, 1.0), segm=12, n=6))
    cz.append(loft(S, [(-1.02, 3.95, 0.06), (-1.55, 4.02, 0.08), (-1.82, 3.66, 0.08), (-1.66, 3.3, 0.08), (-1.22, 3.3, 0.06)],
                   0.1, 0.075, "a", segm=10, szer=(0, 0, 1), ile=17, bez_decymacji=True,
                   tony=[{"ny": [0.45, 1.0], "ton": "aj"}]))                         # ucho lejka
    # gwiazdka na przodzie (płaski pięcioramienny kształt z białą obwódką)
    def gwiazda(sx, sy, r, z0, ton, gr):
        v = []
        for d in (0.0, gr):
            for i in range(10):
                k = math.radians(90 + 36 * i - 8)
                rr = r if i % 2 == 0 else r * 0.5
                y = sy + rr * math.sin(k)
                x = sx + rr * math.cos(k)
                t = (y - 3.34) / 0.41
                ax, bz = 1.22 - 0.36 * t + 0.0, 1.13 - 0.33 * t
                zz = bz * math.sqrt(max(0.05, 1.0 - (x / ax) ** 2)) - 0.02
                v.append((x, y, zz + z0 + d))
        v += [(sx, sy, v[0][2] * 0 + 0), (sx, sy, 0)]
        t = (sy - 3.34) / 0.41
        zz = (1.13 - 0.33 * t) * math.sqrt(1.0 - (sx / (1.22 - 0.36 * t)) ** 2) - 0.02
        v[20], v[21] = (sx, sy, zz + z0), (sx, sy, zz + z0 + gr)
        f = []
        for i in range(10):
            j = (i + 1) % 10
            f += [[20, j, i], [21, 10 + i, 10 + j], [i, j, 10 + j, 10 + i]]
        return mesh(v, f, ton)
    cz.append(gwiazda(0.42, 3.74, 0.36, 0.005, "w", 0.035))
    cz.append(gwiazda(0.42, 3.74, 0.28, 0.02, "y", 0.05))
    return wynik(pal, cz, uszy_kolor="969CA8")


def szlafmyca(o):
    pal = dict(o["paleta"], a="7A3CA0", aj="9A5CC0", ad="56247A", l="B48CD8", lj="D8BCF0", ld="8A62B4", w="D8D6E6")
    os_ = [(0, 3.3, -0.02), (0, 3.75, -0.06), (-0.18, 4.25, -0.12), (-0.72, 4.45, -0.14), (-1.36, 4.2, -0.12),
           (-1.7, 3.6, -0.08), (-1.74, 3.02, -0.02), (-1.7, 2.6, 0.04)]
    rr = [1.1, 0.94, 0.72, 0.52, 0.36, 0.23, 0.15, 0.1]
    cz = [stozkowy(os_, rr, "a", segm=28, ile=26, tony=[{"ny": [0.75, 1.0], "ton": "aj"}], konce=("plaski", "kopula"))]
    cz.append(petla(3.32, 1.13, 1.05, 0.2, 0.1, "l", n=2.6, segm=10, tony=[{"ny": [0.45, 1.0], "ton": "lj"},
                                                                           {"ny": [-1.0, -0.45], "ton": "ld"}]))
    cz.append(petla(3.36, 1.205, 1.125, 0.025, 0.025, "lj", n=2.6, segm=5))
    cz.append(linia([(-0.3, 3.62, 0.83), (-0.5, 4.02, 0.56), (-1.0, 4.34, 0.28)], 0.035, "ad", segm=5, ile=9))    # fałda
    for x, y, zz, r, obr in ((0.42, 3.8, 0.79, 0.2, 20), (-0.12, 3.95, 0.74, 0.15, -30), (0.12, 4.22, 0.52, 0.13, 40),
                             (-0.82, 4.38, 0.38, 0.14, -10), (-1.5, 3.9, 0.22, 0.12, 30), (-1.73, 3.25, 0.15, 0.085, 0)):
        cz.append(SZ.luk_plaski(S, (x, y, zz), r, 60 + obr, 300 + obr, r * 0.42, "w", grub=0.035))
    q = (-1.7, 2.44, 0.05)
    cz.append(kula(S, q, 0.24, "l", segm=12, n=8))
    for i in range(12):                                                        # puszysty pompon
        yy = 1.0 - 2.0 * (i + 0.5) / 12
        rad = math.sqrt(1.0 - yy * yy)
        a = i * 2.39996
        cz.append(kula(S, (q[0] + 0.19 * rad * math.cos(a), q[1] + 0.19 * yy, q[2] + 0.19 * rad * math.sin(a)), 0.13,
                       "lj" if i % 3 == 0 else "l", segm=7, n=5))
    return wynik(pal, cz, uszy_kolor="7A3CA0")


def grzybiarz(o):
    pal = dict(o["paleta"], a="746E3A", aj="928C50", ad="524C26", b="5E4224", bj="7C5C34", bd="3E2A16", r="C8382A",
               k="F4EAD2", s="8A88A0")

    def y_out(k):
        return 3.25 + 0.09 * math.sin(math.radians(2 * k + 30))

    def brzeg(k):
        d = abs(((k - 222 + 180) % 360) - 180)
        return 1.0 - 0.16 * max(0.0, 1.0 - d / 9.0)
    cz, na = rondo("a", "ad", r_out=(1.8, 1.62), y_in=3.24, y_out=y_out, grub=0.11, promien=brzeg, n=64, brzeg="ad",
                   tony=[{"ny": [0.94, 1.0], "ton": "aj"}])
    czesc, _c = kopulka(3.14, 4.34, 1.1, 1.02, "a", p=2.4, wgniec=0.13, m=14, tony=[{"ny": [0.82, 1.0], "ton": "aj"}])
    cz.append(czesc)
    cz.append(petla(3.46, 1.08, 1.0, 0.16, 0.06, "b", n=2.6, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    cz.append(petla(3.4, 1.12, 1.045, 0.022, 0.022, "bd", n=2.6, faluj=0.02, segm=5))
    cz += grzyb((0.84, 3.44, 0.86), 0.24, (0.3, 1.0, 0.25))
    cz.append(linia([(0.52, 3.34, 1.02), (0.46, 3.72, 1.0)], 0.025, "s", segm=5))
    cz.append(kula(S, (0.455, 3.76, 1.0), 0.075, "s", segm=10, n=6))
    return wynik(pal, cz, uszy_kolor="746E3A")


def flisak(o):
    pal = dict(o["paleta"], a="D2A046", aj="EEC470", ad="A2722A", b="7A5026", bj="9A6C38", bd="4E3016", r="CC3A2C",
               k="F4F0E4", c="3A2414")

    def y_out(k):
        return 3.24 + 0.09 * math.sin(math.radians(2 * k + 30)) - 0.04

    def brzeg(k):
        p = 1.0
        for kat, gl in ((215, 0.11), (330, 0.14), (25, 0.09), (155, 0.1)):
            d = abs(((k - kat + 180) % 360) - 180)
            p -= gl * max(0.0, 1.0 - d / 8.0)
        return p
    cz, na = rondo("a", "ad", r_out=(1.92, 1.74), y_in=3.24, y_out=y_out, grub=0.1, promien=brzeg, n=72, brzeg="ad",
                   gr_brzeg=0.04, tony=[{"ny": [0.95, 1.0], "ton": "aj"}])
    cz.append(loft(S, [(0, y, -0.02) for y in (3.14, 3.6, 3.92, 4.06)], [1.08, 1.0, 0.92, 0.72], [1.0, 0.92, 0.85, 0.66],
                   "a", n=2.5, segm=30, konce=("plaski", "kopula"), kopula=0.3, ile=10, bez_decymacji=True,
                   tony=[{"ny": [0.8, 1.0], "ton": "aj"}]))
    cz.append(petla(3.46, 1.07, 0.99, 0.15, 0.055, "b", n=2.5, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    for k in (250, 292, 210, 332, 160, 20):                                    # splot: kratki na rondzie
        for d in (-5.0, 5.0):
            cz.append(linia([na(k + d, 0.52, 0.0), na(k + d, 0.86, 0.0)], 0.016, "bd", segm=3))
        for t in (0.6, 0.76):
            cz.append(linia([na(k - 9, t, 0.0), na(k, t, 0.0), na(k + 9, t, 0.0)], 0.016, "bd", segm=3))
    for x in (-0.55, -0.4, 0.42, 0.57):                                        # splot na główce
        cz.append(linia([(x, 3.72, 0.9 - 0.18 * abs(x)), (x, 3.96, 0.82 - 0.2 * abs(x))], 0.016, "bd", segm=3))
    for y in (3.8, 3.9):
        for x0, x1 in ((-0.62, -0.33), (0.35, 0.64)):
            cz.append(linia([(x0, y, 0.9 - 0.2 * abs(x0) - 0.15 * (y - 3.8)), (x1, y, 0.9 - 0.2 * abs(x1) - 0.15 * (y - 3.8))],
                            0.016, "bd", segm=3))
    q = na(212, 0.97, -0.02)                                                   # spławik na lince
    cz.append(linia([q, (q[0] - 0.05, q[1] - 0.45, q[2] + 0.02)], 0.028, "c", segm=4))
    f = (q[0] - 0.05, q[1] - 0.66, q[2] + 0.02)
    cz.append(kula(S, f, 0.19, "r", skala=(1.0, 1.25, 1.0), segm=14, n=10, tony=[{"ny": [-1.0, -0.05], "ton": "k"}]))
    cz.append(stozek(S, (f[0], f[1] - 0.2, f[2]), (f[0], f[1] - 0.46, f[2]), 0.04, "c", segm=5))
    return wynik(pal, cz, uszy_kolor="D2A046")


def _rybka(p, ton, jasny, pochyl):
    x, y, zz = p
    g = 1.35                                                                    # przynęty czytelne z kamery gry
    dx = math.sin(math.radians(pochyl))
    cz = [linia([(x, y + 0.14, zz - 0.02), (x, y, zz)], 0.026, "s", segm=4)]
    cz.append(loft(S, [(x, y, zz), (x + dx * 0.3, y - 0.3, zz + 0.07), (x + dx * 0.66, y - 0.66, zz + 0.05)],
                   [0.06, 0.19, 0.045], [0.045, 0.11, 0.03], ton, segm=10, szer=(1, 0, 0), ile=9, bez_decymacji=True,
                   tony=[{"t": [0.0, 0.34], "ton": jasny}]))
    e = (x + dx * 0.68, y - 0.68, zz + 0.05)
    cz.append(kula(S, (x + dx * 0.15, y - 0.15, zz + 0.16), 0.045, "c", segm=6, n=4))
    cz.append(linia([e, (e[0] + 0.01, e[1] - 0.17, e[2]), (e[0] + 0.12, e[1] - 0.21, e[2]), (e[0] + 0.17, e[1] - 0.07, e[2])],
                    0.028, "s", segm=4, ile=9))
    return cz


def wedkarz(o):
    pal = dict(o["paleta"], a="6E5060", aj="8E6C62", ad="483242", b="B4782E", bj="D49A48", g="5EA03A", gj="A4D062",
               t="3E90C0", tj="9CD4E8", r="C8402E", rj="F08060", s="C8CED6", c="24180E")

    def y_out(k):
        return 3.22 + 0.13 * math.sin(math.radians(k)) + 0.07 * math.sin(math.radians(3 * k))

    def brzeg(k):
        d = abs(((k - 238 + 180) % 360) - 180)
        return 1.0 - 0.17 * max(0.0, 1.0 - d / 8.0)
    cz, na = rondo("a", "ad", r_out=(1.82, 1.62), y_in=3.24, y_out=y_out, grub=0.11, promien=brzeg, n=64, brzeg="ad",
                   tony=[{"ny": [0.95, 1.0], "ton": "aj"}])
    os_ = [(0, 3.14, -0.02), (0, 3.62, -0.04), (0.03, 4.14, -0.1), (0.02, 4.56, -0.16), (-0.24, 4.7, -0.18),
           (-0.62, 4.5, -0.16), (-0.98, 4.34, -0.14)]
    cz.append(stozkowy(os_, [1.09, 0.92, 0.66, 0.42, 0.29, 0.17, 0.04], "a", segm=28, ile=24,
                       tony=[{"kat": [295, 345], "ton": "aj"}]))
    cz.append(petla(3.42, 1.09, 1.01, 0.16, 0.06, "b", n=2.5, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    cz.append(petla(3.97, 0.86, 0.8, 0.03, 0.03, "s", n=2.3, segm=5, faluj=0.03))        # linka na przynęty
    for x, zz, ton, jasny, poch in ((-0.98, 0.58, "r", "rj", -14), (-0.36, 0.98, "g", "gj", -4), (0.36, 0.99, "t", "tj", 5),
                                   (0.99, 0.56, "t", "r", 16)):
        cz += _rybka((x, 3.92, zz), ton, jasny, poch)
    return wynik(pal, cz, uszy_kolor="6E5060")


def swietlikarz(o):
    pal = dict(o["paleta"], a="34488A", aj="5068AE", ad="202E60", g="8A6A30", gd="4E3A18", y="FFD860", yj="FFF4B0",
               c="1A1A22")

    def y_out(k):
        return 3.2 + 0.15 * math.cos(math.radians(k)) + 0.05 * math.sin(math.radians(2 * k))
    cz, na = rondo("a", "ad", r_out=(1.78, 1.6), y_in=3.24, y_out=y_out, grub=0.12, n=56, brzeg="a", gr_brzeg=0.08,
                   tony=[{"ny": [0.95, 1.0], "ton": "aj"}])
    os_ = [(0, 3.14, -0.02), (0, 3.66, -0.05), (-0.02, 4.3, -0.1), (0.12, 4.92, -0.14), (0.52, 5.3, -0.14),
           (1.08, 5.24, -0.1), (1.44, 4.86, -0.04), (1.52, 4.44, 0.02)]
    cz.append(stozkowy(os_, [1.09, 0.84, 0.58, 0.42, 0.3, 0.2, 0.13, 0.08], "a", segm=26, ile=26,
                       tony=[{"kat": [295, 345], "ton": "aj"}]))
    for y, a, b, faz in ((3.44, 1.04, 0.97, 0.3), (3.68, 0.9, 0.84, 2.4)):     # fałdy u nasady
        cz.append(petla(y, a, b, 0.07, 0.05, "a", n=2.4, faluj=0.06, faz=faz, segm=7,
                        tony=[{"ny": [0.4, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.35], "ton": "ad"}]))
    x, y, zz = 1.52, 4.44, 0.02
    cz.append(SZ.luk_plaski(S, (x, y - 0.14, zz), 0.11, 0, 360, 0.028, "gd", grub=0.028, ostre=False))
    cz.append(loft(S, [(x, 4.18, zz), (x, 4.04, zz), (x, 3.98, zz)], [0.06, 0.2, 0.3], [0.06, 0.2, 0.3], "g", n=4.0,
                   segm=8, konce=("plaski", "plaski"), bez_decymacji=True))
    cz.append(loft(S, [(x, 3.98, zz), (x, 3.52, zz)], [0.21, 0.21], [0.21, 0.21], "y", n=4.0, segm=8,
                   konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"kat": [250, 290], "ton": "yj"}]))
    for dx, dz in ((-0.22, 0.22), (0.22, 0.22), (-0.22, -0.22), (0.22, -0.22), (0.0, 0.24)):
        cz.append(linia([(x + dx, 3.98, zz + dz), (x + dx, 3.52, zz + dz)], 0.03, "gd", segm=4))
    cz.append(loft(S, [(x, 3.52, zz), (x, 3.43, zz)], [0.29, 0.25], [0.29, 0.25], "g", n=4.0, segm=8,
                   konce=("plaski", "plaski"), bez_decymacji=True))
    return wynik(pal, cz, uszy_kolor="34488A")


def bulgotnik(o):
    pal = dict(o["paleta"], a="3E7078", aj="62A0A4", ad="284C54", m="54685A", b="746434", bj="B0A066", bd="4C4020",
               w="D8F4F4")

    def y_out(k):
        return 3.2 + 0.11 * math.sin(math.radians(3 * k + 20)) - 0.05 * math.cos(math.radians(k))
    cz, na = rondo("a", "ad", r_out=(1.82, 1.62), y_in=3.26, y_out=y_out, grub=0.15, n=56, brzeg="a", gr_brzeg=0.1,
                   tony=[{"ny": [0.95, 1.0], "ton": "aj"}])
    os_ = [(0, 3.04, -0.02), (0, 3.5, -0.04), (-0.05, 3.9, -0.08), (-0.02, 4.34, -0.1), (0.22, 4.62, -0.1),
           (0.68, 4.66, -0.08), (0.98, 4.46, -0.06), (1.02, 4.08, -0.04)]
    cz.append(stozkowy(os_, [1.24, 0.96, 0.76, 0.46, 0.34, 0.22, 0.13, 0.09], "a", segm=26, ile=26,
                       tony=[{"y": [3.0, 3.62], "ton": "m"}, {"kat": [296, 345], "ton": "aj"}]))
    cz.append(kula(S, (1.02, 4.02, -0.04), 0.13, "aj", segm=10, n=8))

    def babel(p, r):
        cz.append(kula(S, p, r, "b", segm=14, n=9, tony=[{"ny": [0.55, 1.0], "ton": "bj"}, {"ny": [-1.0, -0.5], "ton": "bd"}]))
        cz.append(kula(S, (p[0] - r * 0.35, p[1] + r * 0.45, p[2] + r * 0.82), r * 0.2, "w", segm=6, n=4))
    for p, r in (((-0.48, 3.72, 0.73), 0.31), ((0.52, 3.82, 0.62), 0.24), ((0.05, 4.14, 0.56), 0.17),
                 ((-0.42, 4.38, 0.24), 0.21), ((0.14, 4.82, 0.02), 0.15), ((0.34, 4.42, 0.28), 0.08),
                 ((0.95, 3.4, 0.5), 0.14)):
        babel(p, r)
    for k, t, r in ((225, 0.72, 0.19), (318, 0.62, 0.15), (262, 0.8, 0.09), (345, 0.85, 0.11), (192, 0.55, 0.12),
                    (40, 0.7, 0.16), (130, 0.7, 0.18)):
        p = na(k, t, r * 0.2)
        cz.append(kula(S, p, r, "b", skala=(1.0, 0.62, 1.0), segm=12, n=7, tony=[{"ny": [0.55, 1.0], "ton": "bj"}]))
    return wynik(pal, cz, uszy_kolor="3E7078")


HELMY = {
    "legenda_arcydruid_helm": ("legenda_arcydruid", arcydruid, "Kapelusz Arcydruida Pradawnej Ropuchy"),
    "las_epik_szlam_helm": ("las_epik_szlam", szlam, "Kapelusz Leśnego Szlamu"),
    "pustynia_epik_piaskowir_helm": ("pustynia_epik_piaskowir", piaskowir, "Kapelusz Piaskowira"),
    "pustynia_epik_cierniogon_helm": ("pustynia_epik_cierniogon", cierniogon, "Kaptur Cierniogona"),
    "pustynia_epik_skarabeusz_helm": ("pustynia_epik_skarabeusz", skarabeusz, "Hełm Skarabeusza"),
    "pustynia_rzadki_astronom_helm": ("pustynia_rzadki_astronom", astronom, "Kapelusz Astronoma Gwiazd"),
    "pustynia_rzadki_karawana_helm": ("pustynia_rzadki_karawana", karawana, "Turban Strażnika Karawany"),
    "pustynia_rzadki_wydmy_helm": ("pustynia_rzadki_wydmy", wydmy, "Kaptur Biegacza Wydm"),
    "mag_szpiczasty_lejek": ("las_mag1", lejek, "Szpiczasty Lejek"),
    "mag_szlafmyca_medrca": ("las_mag3", szlafmyca, "Szlafmyca Mędrca"),
    "zwiad_czapka_grzybiarza": ("las_zwiad2", grzybiarz, "Czapka Grzybiarza"),
    "bagno_flisak_helm": ("bagno_flisak", flisak, "Słomkowy Kapelusz Flisaka"),
    "bagno_muchomor_helm": ("bagno_muchomor", muchomor, "Hełm z Kapelusza Muchomora"),
    "bagno_wedkarz_helm": ("bagno_wedkarz", wedkarz, "Kapelusz z Przynętami"),
    "bagno_zarodnikarz_helm": ("bagno_zarodnikarz", zarodnikarz, "Kapelusz Kania"),
    "bagno_swietlikarz_helm": ("bagno_swietlikarz", swietlikarz, "Szlafmyca z Latarenką"),
    "bagno_bulgotnik_helm": ("bagno_bulgotnik", bulgotnik, "Kapelusz z Bąblami"),
}


def _partia_c():
    from swiat.postacie import helmy_ikony_2_c as C
    from swiat.postacie import helmy_ikony_2_unique as Q
    HELMY.update(C.HELMY)
    HELMY.update(Q.HELMY)


_partia_c()
