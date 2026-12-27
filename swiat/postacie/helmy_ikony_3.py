# -*- coding: utf-8 -*-
"""NAKRYCIA GŁOWY WEDŁUG IKON, seria trzecia: hełmy ze starą formą „wiadra” (Paweł 26.12.2026: „i tak,
przebudowuj też stare hełmy”). Partia A: 12 legend i epików. Dopinane przez helmy_ikony._dopnij(). Nic nie wgrywa.

Układ świata jak w helmy_ikony_2: +X w prawo na kadrze z przodu, +Y góra, +Z przód; klocek głowy x ±0,85,
y 1,85–3,15, z ±0,75; oczy sięgają y 2,94. Kąt obwodu: 270 = przód.
"""
import colorsys
import math

from swiat.postacie.helmy_ikony import S, SZ, ZG, kula, loft, linia, petla, _obwod
from swiat.postacie.helmy_ikony_2 import mesh, Kaptur, szal, wynik as _wynik2
from swiat.postacie.helmy_ikony_2_c import uszy_w, pierscien


# =========================================================================== pomocniki
class Obla(Kaptur):
    """Czasza o miękkich bokach: przekrój bardziej owalny i lekko wybrzuszony, bez płaskich ścian „wiadra”."""

    def pkt(self, k, y, wys=0.0):
        if y <= self.y_k:
            h = max(0.0, min(1.0, (y - self.dol) / (self.y_k - self.dol)))
            s = 0.965 + 0.085 * math.sin(math.pi * min(1.0, h * 0.85))
            s = max(s, 1.0) if y > 2.6 else s
        else:
            q = min(1.0, (y - self.y_k) / (self.T - self.y_k))
            s0 = 0.965 + 0.085 * math.sin(math.pi * 0.85)
            s = max(s0, 1.0) * max(0.0, 1.0 - q ** self.p_k) ** (1.0 / self.p_k)
        x, z = _obwod(k, self.a * s + wys * (s > 0.05), self.b * s + wys * (s > 0.05), 2.35, self.cz)
        return (x, y, z)


def czasza(ton, spod, rant=None, r=0.075, T=4.04, dol=1.98, czolo=3.2, otw=60, a=1.15, b=1.06, faldy=0.0,
           szpic=0.0, kopula=(3.05, 2.0), n=30, m=9):
    """Gładka czasza hełmu / kaptura z otworem na twarz i brzegiem w barwie `rant`."""
    K = Obla(T=T, dol=dol, czolo=czolo, otw=otw, a=a, b=b, szpic=szpic, faldy=faldy, kopula=kopula)
    cz = K.czesci(ton, spod, n=n, m=m)
    if rant:
        cz.append(K.obrzeze(rant, r=r, segm=6, od=270.0 - otw - 12, do=270.0 + otw + 12))
    return K, cz


def plat(K, ton, k0, k1, y0, y1, wys=0.02, nk=4, ny=6, tony=None):
    """Płat leżący na czaszy między kątami k0..k1 i wysokościami y0..y1 (pasy, klapy barwne). `y0=None` = od brzegu."""
    v = []
    for d in (wys, -0.04):
        for j in range(ny + 1):
            for i in range(nk + 1):
                k = k0 + (k1 - k0) * i / float(nk)
                lo = K.brzeg(k) if y0 is None else max(y0, K.brzeg(k))
                hi = max(lo, min(y1, K.T - 0.03))
                v.append(K.pkt(k, lo + (hi - lo) * j / float(ny), d))
    R, W = nk + 1, (nk + 1) * (ny + 1)
    f = []
    for j in range(ny):
        for i in range(nk):
            a = j * R + i
            f += [[a, a + 1, a + R + 1, a + R], [W + a, W + a + R, W + a + R + 1, W + a + 1]]
    for i in range(nk):
        for j in (0, ny):
            a = j * R + i
            f.append([a, W + a, W + a + 1, a + 1])
    for j in range(ny):
        for i in (0, nk):
            a = j * R + i
            f.append([a, a + R, W + a + R, W + a])
    return mesh(v, f, ton, tony)


def syc(pal, f=1.12):
    """Jasne, ciepłe tony (piasek, brzoskwinia, złoto) o 12% mocniej nasycone — w świetle miasta w grze szarzeją."""
    w = {}
    for k, v in pal.items():
        r, g, b = (int(v[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
        h, s_, val = colorsys.rgb_to_hsv(r, g, b)
        if 0.03 <= h <= 0.16 and val > 0.6 and s_ > 0.2:
            s_ = min(1.0, s_ * f)
        w[k] = "%02X%02X%02X" % tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h, s_, val))
    return w


def wynik(pal, cz, **kw):
    return _wynik2(syc(pal) if kw.pop("nasyc", True) else pal, cz, **kw)


def plaszczyk(ton, jasny, ciemny, y0=1.3, y1=1.9, a1=1.36, dip=0.18, n=44, rant=None, pasek=True, wciecie=0.0):
    """Spokojna chusta / pelerynka na ramiona: gładki stożek, brzeg opadający na barki, z przodu niżej."""
    def pkt(k, t, sk=1.0):
        d = abs(((k - 270.0 + 180.0) % 360.0) - 180.0)
        przod = max(0.0, 1.0 - d / 60.0)
        a = 1.06 + (a1 - 1.06) * math.sin(t * math.pi / 2)
        x, zz = _obwod(k, a * sk, a * 0.8 * sk, 2.5, -0.05)
        gora = y1 - 0.14 * przod - wciecie * max(0.0, 1.0 - d / 38.0)
        dol = y0 - dip * przod + 0.02 * math.sin(math.radians(5 * k))
        return (x, gora + (dol - gora) * t, zz)
    m, v, f = 6, [], []
    for sk in (1.0, 0.94):
        for j in range(m + 1):
            v += [pkt(360.0 * i / n, j / float(m), sk) for i in range(n)]
    W = (m + 1) * n
    for i in range(n):
        k = (i + 1) % n
        for w in (0, W):
            for j in range(m):
                f.append([w + j * n + i, w + j * n + k, w + (j + 1) * n + k, w + (j + 1) * n + i])
        for j in (0, m):
            f.append([j * n + i, j * n + k, W + j * n + k, W + j * n + i])
    cz = [mesh(v, f, ton, [{"ny": [0.5, 1.0], "ton": jasny}])]
    if pasek:
        cz.append(linia([pkt(10.0 * i, 0.42 + 0.14 * math.sin(math.radians(10.0 * i * 2 + 40)), 1.02) for i in range(37)],
                    0.05, jasny, segm=5))
    else:                                                                        # dwie duże fałdy ku dołowi
        for k0 in (232.0, 300.0)[:1 if wciecie else 2]:
            cz.append(linia([pkt(k0 + 26.0 * i / 6.0, 0.08 + 0.92 * i / 6.0, 1.03) for i in range(7)], 0.04, ciemny, segm=5))
    cz.append(linia([pkt(10.0 * i, 1.0, 1.0) for i in range(37)], 0.055 if rant else 0.035, rant or ciemny, segm=6))
    return cz


def ucho(zn, ton, srodek="u", p=(0.72, 3.7, -0.02), s=1.0):
    """Stożkowe ucho (okrągły przekrój u nasady)."""
    x, y, zz = p
    return [loft(S, [(x * zn, y, zz), ((x + 0.17) * zn, y + 0.45 * s, zz), ((x + 0.34) * zn, y + 0.9 * s, zz)],
                 [0.36 * s, 0.22 * s, 0.015], [0.27 * s, 0.16 * s, 0.015], ton, n=2.0, segm=14, konce=("plaski", "szpic"),
                 ile=9, bez_decymacji=True),
            loft(S, [((x + 0.04) * zn, y + 0.16 * s, zz + 0.22 * s), ((x + 0.17) * zn, y + 0.45 * s, zz + 0.15 * s),
                     ((x + 0.29) * zn, y + 0.76 * s, zz + 0.06 * s)], [0.17 * s, 0.11 * s, 0.01],
                 [0.04, 0.03, 0.008], srodek, n=2.0, segm=8, ile=7, bez_decymacji=True)]


def swiec_linia(siatka, pts, r, ton="n", segm=6):
    c = linia(pts, r, ton, segm=segm)
    c["siatka"] = siatka
    return c


def kolec(p, kier, dl, r, ton, plask=0.45, segm=8, siatka=S, tony=None):
    """Duży, gładki promień / róg prosty: od `p` w stronę `kier`, spłaszczony wzdłuż Z."""
    n = math.sqrt(sum(c * c for c in kier))
    u = tuple(c / n for c in kier)
    sz = (u[1], -u[0], 0.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
    pts = [p, tuple(p[i] + u[i] * dl * 0.45 for i in range(3)), tuple(p[i] + u[i] * dl for i in range(3))]
    return loft(siatka, pts, [r, r * 0.66, 0.012], [r * plask, r * plask * 0.7, 0.012], ton, n=2.0, segm=segm, szer=sz,
                konce=("plaski", "szpic"), ile=7, bez_decymacji=True, tony=tony or [])


def rura(pts, r, ton, siatka=S, segm=10, ile=None, tony=None, konce=("kopula", "kopula")):
    """Gładka rura o zmiennej grubości (rogi, żuchwy, poroża)."""
    return loft(siatka, pts, r, r, ton, segm=segm, konce=konce, ile=ile or 3 * len(pts), bez_decymacji=True,
                tony=tony or [])


def pioro(p, q, szer, ton, koniec, zyla="z", wygiecie=(0.0, 0.0, -0.18)):
    """Płaskie, szerokie pióro od `p` do `q` z barwną końcówką i stosiną."""
    s = tuple((p[i] + q[i]) / 2 + wygiecie[i] for i in range(3))
    d = (q[0] - p[0], q[1] - p[1], q[2] - p[2])
    sz = (d[1], -d[0], 0.0) if abs(d[0]) + abs(d[1]) > 0.1 else (1.0, 0.0, 0.0)
    cz = [loft(S, [p, s, q], [0.07, szer, 0.02], [0.05, 0.05, 0.015], ton, n=2.0, segm=10, szer=sz,
               konce=("kopula", "szpic"), ile=11, bez_decymacji=True, tony=[{"t": [0.62, 1.0], "ton": koniec}])]
    if zyla:
        cz.append(linia([(p[0], p[1], p[2] + 0.07), (s[0], s[1], s[2] + 0.07), (q[0] * 0.92 + s[0] * 0.08,
                  q[1] * 0.92 + s[1] * 0.08, q[2] + 0.04)], 0.022, zyla, segm=4))
    return cz


def zab(p, dl, r, ton="k"):
    return loft(S, [p, (p[0], p[1] - dl * 0.5, p[2] + 0.02), (p[0], p[1] - dl, p[2])], [r, r * 0.7, 0.01],
                [r, r * 0.7, 0.01], ton, n=2.0, segm=7, konce=("plaski", "szpic"), ile=6, bez_decymacji=True)


def klej(p, r, ton="n", siatka=S, sx=0.8, sy=1.15):
    return ZG.klejnot(siatka, p, r, r * 0.9, ton, segm=4, skala=(sx, sy, 0.6))


def kocia_glowka(p, s, ton, jasny, ciemny, oko="c", ucho="k"):
    """Mała rzeźbiona głowa kota (posążek na czole)."""
    x, y, z = p
    cz = [kula(S, p, s, ton, skala=(1.05, 0.92, 0.85), segm=14, n=9, tony=[{"ny": [0.55, 1.0], "ton": jasny}])]
    for zn in (1, -1):
        cz.append(kolec((x + 0.6 * s * zn, y + 0.6 * s, z), (0.35 * zn, 1.0, 0.0), s * 0.95, s * 0.42, ton))
        cz.append(kula(S, (x + 0.38 * s * zn, y + 0.1 * s, z + 0.8 * s), s * 0.17, oko, skala=(1.3, 0.6, 0.6), segm=8, n=5))
    cz.append(kula(S, (x, y - 0.3 * s, z + 0.72 * s), s * 0.4, jasny, skala=(1.25, 0.8, 0.75), segm=10, n=6))
    cz.append(kula(S, (x, y - 0.18 * s, z + 1.05 * s), s * 0.11, ciemny, segm=6, n=4))
    return cz


def glow_budzet(w, *nazwy):
    w["budzety"] = {n: 900 for n in nazwy}
    return w


OKR = SZ.GLOWA_OKRYWA


# =========================================================================== 1. Jaguar Cienia
def pysk_jaguara(ton, jasny, ciemny, pysk, nos, y=3.52):
    """Głowa drapieżnika nad czołem: kufa, nos, brwi; kły zwisają z brzegu."""
    cz = [kula(S, (0, y + 0.12, 0.92), 0.5, ton, skala=(1.45, 0.85, 0.72), segm=20, n=11,
               tony=[{"ny": [0.55, 1.0], "ton": jasny}])]
    for zn in (1, -1):
        cz.append(kula(S, (0.19 * zn, y - 0.06, 1.27), 0.23, pysk, skala=(1.1, 0.85, 0.85), segm=14, n=8))
        cz.append(linia([(0.14 * zn, y + 0.5, 1.2), (0.42 * zn, y + 0.55, 1.24), (0.72 * zn, y + 0.44, 1.06)], 0.085,
                        ton, segm=8))
        cz.append(zab((0.36 * zn, y - 0.17, 1.26), 0.3, 0.085))
    cz.append(kula(S, (0, y + 0.1, 1.45), 0.13, nos, skala=(1.35, 0.85, 0.8), segm=10, n=6))
    cz.append(linia([(0, y + 0.03, 1.5), (0, y - 0.14, 1.46)], 0.022, ciemny, segm=4))
    return cz


def jaguar(o):
    pal = dict(o["paleta"], a="453C50", aj="62566E", ad="2A2430", p="5A4E66", e="17121C")
    K, cz = czasza("a", "ad", rant="p", otw=60, T=4.04, dol=2.0, czolo=3.24)
    cz += pysk_jaguara("a", "aj", "c", "p", "c")
    for zn in (1, -1):                                                    # oczodoły w złotej obwódce
        q = (0.44 * zn, 3.82, 1.25)
        cz.append(kula(S, q, 0.17, "e", skala=(1.35, 0.72, 0.45), rot=(0, 0, 20 * zn), segm=14, n=8))
        cz.append(swiec_linia("Swiec_Cetki", [(q[0] - 0.24 * zn, q[1] - 0.05, q[2] + 0.02),
                                              (q[0] - 0.02 * zn, q[1] + 0.12, q[2] + 0.07),
                                              (q[0] + 0.24 * zn, q[1] + 0.14, q[2] - 0.02)], 0.035, segm=5))
        for x, y, zz, r in ((0.13, 4.02, 1.22, 0.075), (0.34, 4.12, 1.13, 0.065), (0.6, 4.05, 1.09, 0.07),
                            (0.76, 3.86, 1.1, 0.06), (0.14, 3.86, 1.3, 0.055), (0.45, 4.3, 0.9, 0.065)):
            cz.append(kula("Swiec_Cetki", (x * zn, y, zz), r, "n", skala=(0.75, 1.35, 0.7), rot=(0, 0, 25 * zn), segm=8, n=5))
    cz.append(kula("Swiec_Cetki", (0, 4.14, 1.14), 0.085, "n", skala=(0.75, 1.45, 0.7), segm=8, n=5))
    for k, y, r in ((228, 3.5, 0.07), (312, 3.5, 0.07)):
        cz.append(kula("Swiec_Cetki", K.pkt(k, y, 0.02), r, "n", skala=(0.8, 1.15, 0.8), segm=8, n=5))
    for k, y, r in ((210, 3.35, 0.085), (330, 3.35, 0.085), (205, 2.85, 0.075), (335, 2.85, 0.075), (195, 2.4, 0.07),
                    (345, 2.4, 0.07), (175, 3.5, 0.09), (5, 3.5, 0.09), (120, 3.3, 0.09)):
        cz.append(kula(S, K.pkt(k, y, 0.01), r, "zd", skala=(0.8, 1.15, 0.8), segm=8, n=5))
    cz += uszy_w("a", "u", dy=0.02, dx=0.1, s=1.1)
    for q, sz, t, k_ in (((-0.55, 5.55, -0.2), 0.19, "f", "fj"), ((-1.1, 5.2, -0.28), 0.18, "f", "fj"),
                         ((-0.05, 5.42, -0.32), 0.15, "z", "zj"), ((-1.55, 4.65, -0.36), 0.16, "f", "fj"),
                         ((0.45, 5.05, -0.28), 0.15, "f", "fj"), ((-0.82, 4.72, -0.12), 0.11, "z", "zj"),
                         ((-1.72, 4.05, -0.45), 0.13, "f", "fj")):
        cz += pioro((-0.04, 4.02, q[2] * 0.3 + 0.1), q, sz, t, k_, "z", wygiecie=(0.1, 0.16, -0.05))
    cz.append(kula(S, (0, 4.04, 0.2), 0.17, "z", segm=12, n=8, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    w = wynik(pal, cz, lzej=0.8, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 3.5, 1.55))
    return glow_budzet(w, "Swiec_Cetki")


# =========================================================================== 2. Kapłan Zaćmienia
def policzki(K, ton, rant, y0=2.0, y1=2.95, k=(208, 332)):
    """Złote policzki hełmu: płaty po bokach otworu z obrzeżem; twarz zostaje odsłonięta."""
    cz = []
    for k0, k1 in ((k[0] - 4, k[0] + 17), (k[1] - 17, k[1] + 4)):
        cz.append(plat(K, ton, k0, k1, y0, y1, wys=0.085, nk=4, ny=5))
        kk = k1 if k0 < 270 else k0
        cz.append(linia([K.pkt(kk, y0 + (y1 - y0) * i / 4.0, 0.11) for i in range(5)], 0.05, rant, segm=6))
    return cz


def kaplan_zacmienia(o):
    pal = dict(o["paleta"], a="453468", aj="5E4890", ad="2A1E42")
    K, cz = czasza("a", "ad", rant="z", r=0.085, otw=63, T=3.98, dol=2.0, czolo=3.18, kopula=(3.15, 2.2))
    for y in (2.04,):
        for k0, k1 in ((118, 222), (318, 422)):
            cz.append(plat(K, "z", k0, k1, y - 0.06, y + 0.12, wys=0.04, nk=8, ny=1))
    for zn in (1, -1):                                                    # złote zygzaki na policzkach
        cz.append(linia([K.pkt(270 + 76 * zn, 2.75, 0.04), K.pkt(270 + 80 * zn, 2.4, 0.04),
                         K.pkt(270 + 71 * zn, 2.08, 0.04)], 0.055, "z", segm=6))
    for y, gr in ((3.42, 0.14), (3.72, 0.055)):                           # obręcz korony
        cz.append(K.pas("z", y, gr, 0.07, wys=0.03, n=28, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    for k, h, r in ((270, 1.3, 0.3), (225, 0.82, 0.22), (315, 0.82, 0.22), (180, 0.9, 0.22), (360, 0.9, 0.22),
                    (135, 0.7, 0.2), (45, 0.7, 0.2), (90, 0.8, 0.2)):
        p = K.pkt(k, 3.7, 0.03)
        cz.append(kolec(p, (p[0] * 0.2, 1.0, p[2] * 0.06), h, r, "z", tony=[{"t": [0.7, 1.0], "ton": "zj"}]))
    c = (0.0, 3.64, 1.2)                                                  # zaćmienie: czarna tarcza w pierścieniu
    cz.append(kula(S, c, 0.31, "o", skala=(1.0, 1.0, 0.35), segm=22, n=10))
    cz.append(pierscien((c[0], c[1], c[2] + 0.05), 0.36, 0.085, "z", n=24))
    cz.append(swiec_linia("Swiec_Korona", [(c[0] + 0.45 * math.cos(t), c[1] + 0.45 * math.sin(t), c[2] + 0.02)
                                           for t in [i * math.pi / 12 for i in range(25)]], 0.035))
    for i in range(8):
        t = i * math.pi / 4 + math.pi / 8
        cz.append(kolec((c[0] + 0.42 * math.cos(t), c[1] + 0.42 * math.sin(t), c[2]),
                        (math.cos(t), math.sin(t), 0), 0.27, 0.09, "n", siatka="Swiec_Korona"))
    cz.append(kolec((0, 3.22, 1.18), (0, -1, 0.0), 0.3, 0.17, "z"))
    for k, y in ((222, 3.5), (318, 3.5), (182, 3.5), (358, 3.5)):
        p = K.pkt(k, y, 0.13)
        cz.append(kula(S, p, 0.13, "f", skala=(0.75, 1.35, 0.75), segm=8, n=6))
    cz += uszy_w("a", "u", dy=-0.04, dx=0.12, s=0.9, dz=-0.3)
    w = wynik(pal, cz, lzej=0.78, ukryte_uszy=True, okrywa=OKR, zaczep=(c[0], c[1], c[2] + 0.15), nasyc=False)
    return glow_budzet(w, "Swiec_Korona")


# =========================================================================== 3. Świetlisty Jeleń
def jelen(o):
    pal = dict(o["paleta"], a="EDE0BE", aj="FFF4DA", ad="C4B288")
    K, cz = czasza("a", "ad", rant="aj", r=0.1, otw=65, T=4.08, dol=1.98, czolo=3.3, szpic=0.16, faldy=0.035,
                   kopula=(2.95, 1.9), n=38)
    for zn in (1, -1):                                                    # fałdy kaptura
        cz.append(linia([K.pkt(270 + 16 * zn, 3.55, 0.01), K.pkt(270 + 48 * zn, 3.8, 0.012),
                         K.pkt(270 + 88 * zn, 3.82, 0.01)], 0.04, "ad", segm=5, ile=9))
        pien = [(0.42 * zn, 3.9, 0.3), (0.6 * zn, 4.35, 0.3), (0.82 * zn, 4.68, 0.26), (0.84 * zn, 5.06, 0.22)]
        cz.append(rura(pien, [0.15, 0.12, 0.1, 0.045], "g", ile=14, tony=[{"ny": [0.35, 1.0], "ton": "gj"}]))
        cz.append(rura([(0.62 * zn, 4.38, 0.3), (0.5 * zn, 4.62, 0.36), (0.42 * zn, 4.84, 0.36)], [0.085, 0.07, 0.035], "g"))
        cz.append(rura([(0.8 * zn, 4.64, 0.26), (1.08 * zn, 4.76, 0.26), (1.22 * zn, 4.98, 0.24)], [0.085, 0.07, 0.035], "g"))
        for p in ((0.84 * zn, 5.11, 0.22), (0.42 * zn, 4.88, 0.36), (1.23 * zn, 5.02, 0.24)):
            cz.append(kula("Swiec_Duch", p, 0.065, "n", segm=8, n=6))
    cz += uszy_w("a", "u", dy=-0.04, dx=0.14, s=1.05, dz=-0.2)
    cz += plaszczyk("a", "aj", "ad", y0=1.5, y1=1.92, a1=1.44, dip=0.1, pasek=False, wciecie=0.2)
    w = wynik(pal, cz, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 4.5, 0.4))
    return glow_budzet(w, "Swiec_Duch")


# =========================================================================== 4. Korona Promieni
def klepsydra(o):
    pal = dict(o["paleta"], a="F0C468", aj="FFDC92", ad="B88428", g="F4AC10", gj="FFE062")
    K, cz = czasza("a", "ad", rant="g", r=0.095, otw=62, T=4.28, dol=2.0, czolo=3.16, szpic=-0.0, kopula=(3.05, 2.0))
    cz += policzki(K, "g", "gj", y0=2.0, y1=2.9, k=(196, 344))
    for t, h in ((8, 0.72), (28, 0.86), (49, 1.0), (70, 1.1), (90, 1.34), (110, 1.1), (131, 1.0), (152, 0.86),
                 (172, 0.72)):                                                       # pełny wachlarz promieni za głową
        c, sn = math.cos(math.radians(t)), math.sin(math.radians(t))
        cz.append(kolec((1.08 * c, 3.2 + 1.0 * sn, -0.34), (c, sn, 0), h, 0.24, "g", plask=0.4,
                        tony=[{"t": [0.55, 1.0], "ton": "gj"}]))
    cz.append(linia([(1.16 * math.cos(math.radians(t)), 3.2 + 1.06 * math.sin(math.radians(t)), -0.34)
                     for t in range(0, 181, 15)], 0.14, "g", segm=8))
    cz.append(linia([K.pkt(270, y, 0.05) for y in (3.28, 3.55, 3.8, 3.98)] + [(0, 4.11, 0.1), (0, 4.06, -0.4)], 0.1,
                    "gj", segm=8, ile=17))                                  # grzebień środkiem
    for zn in (1, -1):                                                      # złote skrzydło nad czołem (M)
        cz.append(linia([K.pkt(270 + 74 * zn, 3.3, 0.06), K.pkt(270 + 44 * zn, 3.56, 0.07),
                         K.pkt(270 + 16 * zn, 3.34, 0.07), K.pkt(270, 3.26, 0.08)], 0.11, "g", segm=8, ile=13))
    p = K.pkt(270, 3.58, 0.08)
    cz.append(kolec((p[0], p[1] - 0.05, p[2]), (0, 1, -0.3), 0.42, 0.2, "gj"))
    cz.append(klej((0, 3.46, p[2] + 0.08), 0.11, siatka="Swiec_Piasek"))
    cz.append(linia([(-0.34, 3.46, 1.18), (-0.16, 3.22, 1.24), (0.0, 3.02, 1.22), (0.16, 3.22, 1.24),
                     (0.34, 3.46, 1.18)], 0.085, "gj", segm=8, ile=13))             # nosal w V nad czołem
    cz += uszy_w("a", "u", dy=0.0, dx=0.1, s=1.0, dz=0.14)
    w = wynik(pal, cz, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 3.46, p[2] + 0.2))
    return glow_budzet(w, "Swiec_Piasek")


# =========================================================================== 5 i 6. Sfinks i Faraon
def klapy(ton, pas, rant, x=1.12, y0=3.0, y1=1.62, z=0.36, szer=(0.2, 0.32, 0.27), pasy=(0.25, 0.5, 0.75)):
    """Pasiaste klapy nemesu opadające przed ramiona (obok twarzy, nie przed nią)."""
    cz = []
    for zn in (1, -1):
        pts = [(x * zn, y0, z - 0.1), ((x + 0.14) * zn, (y0 + y1) / 2, z + 0.12), ((x + 0.12) * zn, y1, z + 0.22)]
        cz.append(loft(S, pts, list(szer), [0.09, 0.075, 0.065], ton, n=3.6, segm=16, szer=(1, 0, 0),
                       konce=("kopula", "kopula"), kopula=0.35, ile=33, bez_decymacji=True,
                       tony=[{"t": [t - 0.06, t + 0.06], "ton": pas} for t in pasy]))
        cz.append(linia([(pts[i][0] - zn * w_ * 0.95, pts[i][1], pts[i][2] + 0.07) for i, w_ in enumerate(szer)], 0.045,
                        rant, segm=6))
    return cz


def sfinks(o):
    pal = dict(o["paleta"], a="EAB452", aj="FFD47E", ad="B8842E", g="F0A814", gj="FFD85A")
    K, cz = czasza("a", "ad", rant="g", r=0.085, otw=63, T=3.96, dol=1.98, czolo=3.2)
    cz += klapy("g", "t", "gj", x=1.12, y1=1.66, szer=(0.17, 0.28, 0.36), pasy=(0.2, 0.42, 0.64, 0.86))
    cz.append(kula(S, (0, 3.66, 0.86), 0.62, "a", skala=(1.36, 0.9, 0.7), segm=22, n=12,
                   tony=[{"ny": [0.55, 1.0], "ton": "aj"}]))                  # wielka twarz sfinksa
    for zn in (1, -1):
        q = (0.37 * zn, 3.74, 1.3)
        cz.append(kula("Swiec_Turkus", q, 0.15, "n", skala=(1.5, 0.72, 0.5), rot=(0, 0, 15 * zn), segm=14, n=8))
        cz.append(linia([(q[0] - 0.25 * zn, q[1] + 0.02, q[2]), (q[0], q[1] + 0.15, q[2] + 0.04),
                         (q[0] + 0.3 * zn, q[1] + 0.14, q[2] - 0.05)], 0.05, "b", segm=6))
        cz.append(kula(S, (0.17 * zn, 3.39, 1.28), 0.2, "aj", skala=(1.1, 0.82, 0.8), segm=12, n=8))
        cz.append(zab((0.3 * zn, 3.3, 1.28), 0.22, 0.065, "w"))
    cz.append(kula(S, (0, 3.54, 1.44), 0.1, "k", skala=(1.4, 0.85, 0.8), segm=10, n=6))
    cz += kocia_glowka((0, 4.5, 0.6), 0.46, "g", "gj", "gd")
    cz.append(loft(S, [(0, 4.0, 0.5), (0, 4.16, 0.54)], [0.3, 0.24], [0.24, 0.2], "g", segm=16, konce=("plaski", "plaski"),
                   bez_decymacji=True))
    cz.append(klej((0, 3.98, 1.16), 0.14, siatka="Swiec_Turkus"))
    cz.append(klej((0, 4.84, 0.96), 0.12, siatka="Swiec_Turkus"))
    for zn in (1, -1):
        cz += ucho(zn, "a", p=(0.66, 3.72, -0.12), s=1.05)
    w = wynik(pal, cz, lzej=0.9, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 3.98, 1.35))
    return glow_budzet(w, "Swiec_Turkus")


def faraon(o):
    pal = dict(o["paleta"], g="F4AC10", gj="FFE062", t="28B4AC", tj="6CE4D8")
    K, cz = czasza("g", "gd", rant="gj", r=0.085, otw=66, T=4.26, dol=2.0, czolo=3.22, kopula=(3.1, 2.1), n=30)
    for i in range(6):                                                      # pasy zbiegające na czubku
        for zn in (1, -1):
            k = 270 + zn * (14 + 28 * i)
            y0 = 3.34 if abs(14 + 28 * i) < 62 else 3.3
            cz.append(plat(K, "t", k - 7, k + 7, y0, 4.1, wys=0.028, nk=2, ny=6))
    for y in (2.2, 2.56, 2.92):                                              # poziome pasy po bokach i z tyłu
        cz.append(plat(K, "t", 270 + 64, 270 + 296, y, y + 0.17, wys=0.03, nk=16, ny=1))
    for zn in (1, -1):                                                       # rozchylone skrzydła chusty
        sk = [(1.02 * zn, 3.42, -0.05), (1.32 * zn, 2.8, -0.02), (1.5 * zn, 2.15, 0.0)]
        cz.append(loft(S, sk, [0.08, 0.3, 0.34], [0.14, 0.14, 0.1], "g", n=3.0, segm=14, szer=(1, 0.4, 0),
                       konce=("kopula", "kopula"), kopula=0.5, ile=12, bez_decymacji=True,
                       tony=[{"t": [0.3, 0.46], "ton": "t"}, {"t": [0.66, 0.82], "ton": "t"}]))
    cz += klapy("g", "t", "gj", x=1.1, y1=1.64, szer=(0.18, 0.28, 0.24))
    cz.append(K.pas("gj", 3.3, 0.11, 0.055, wys=0.06, od=196, do=344, n=24, tony=[{"ny": [-1.0, -0.3], "ton": "gd"}]))
    cz.append(kolec((0, 3.3, 1.14), (0, -1, 0), 0.24, 0.16, "gj"))
    cz += kocia_glowka((0, 3.7, 1.08), 0.27, "g", "gj", "gd")
    cz.append(klej((0, 3.34, 1.26), 0.085, siatka="Swiec_Turkus"))
    w = wynik(pal, cz, lzej=0.82, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 3.34, 1.4), nasyc=False)
    return glow_budzet(w, "Swiec_Turkus")


# =========================================================================== 7. Leśny Troll
def troll(o):
    pal = dict(o["paleta"], k="E6DCBE", kj="F8F2E0", kd="A89A7A", c="1C120C")
    K, cz = czasza("m", "md", rant=None, otw=64, T=4.0, dol=2.55, czolo=3.2, kopula=(3.05, 2.0))
    for k, y, r in ((250, 3.85, 0.22), (300, 3.9, 0.18), (200, 3.7, 0.24), (340, 3.65, 0.22), (90, 3.8, 0.28),
                    (140, 3.5, 0.2), (40, 3.5, 0.2)):                         # mech
        cz.append(kula(S, K.pkt(k, y, -0.06), r, "mj", skala=(1.1, 0.65, 1.1), segm=10, n=6))
    cz.append(K.pas("md", 3.22, 0.13, 0.09, wys=0.04, n=34, tony=[{"ny": [0.4, 1.0], "ton": "m"}]))
    # czaszka na czole: czoło, łuki brwiowe, oczodoły, dziób nosowy i zęby
    cz.append(kula(S, (0, 3.66, 0.84), 0.55, "k", skala=(1.25, 0.95, 0.68), segm=20, n=11,
                   tony=[{"ny": [0.55, 1.0], "ton": "kj"}, {"ny": [-1.0, -0.6], "ton": "kd"}]))
    for zn in (1, -1):
        cz.append(kula(S, (0.3 * zn, 3.68, 1.17), 0.19, "c", skala=(1.15, 0.95, 0.45), rot=(0, 0, 18 * zn), segm=14, n=8))
        cz.append(linia([(0.08 * zn, 3.8, 1.25), (0.33 * zn, 3.9, 1.24), (0.62 * zn, 3.82, 1.08)], 0.075, "k", segm=8))
        rg = [(1.0 * zn, 3.28, 0.3), (1.55 * zn, 3.14, 0.42), (1.92 * zn, 3.42, 0.46), (1.98 * zn, 3.96, 0.42)]
        cz.append(rura(rg, [0.27, 0.22, 0.14, 0.03], "k", ile=14, segm=12, tony=[{"t": [0.75, 1.0], "ton": "kj"}]))
        cz.append(pierscien_x((1.22 * zn, 3.22, 0.35), 0.27, 0.07, "md", zn))
        cz.append(klej((0.66 * zn, 3.27, 1.06), 0.13, siatka="Swiec_Ametyst", sx=1.0, sy=1.0))
    cz.append(loft(S, [(0, 3.5, 1.18), (0, 3.28, 1.24), (0, 3.02, 1.14)], [0.2, 0.14, 0.02], [0.12, 0.09, 0.02], "k",
                   segm=10, konce=("kopula", "szpic"), ile=9, bez_decymacji=True))
    cz.append(klej((0, 3.33, 1.36), 0.15, siatka="Swiec_Ametyst"))
    cz.append(klej((0, 3.99, 1.1), 0.14, siatka="Swiec_Ametyst"))
    for zn in (1, -1):                                                       # futrzane nauszniki
        pts = [(1.08 * zn, 3.05, 0.12), (1.18 * zn, 2.5, 0.14), (1.1 * zn, 1.86, 0.2)]
        cz.append(loft(S, pts, [0.42, 0.34, 0.14], [0.17, 0.15, 0.08], "f", n=2.4, segm=14, szer=(0, 0, 1),
                       konce=("kopula", "kopula"), ile=11, bez_decymacji=True, tony=[{"t": [0.7, 1.0], "ton": "fd"}]))
        for dy, dz in ((2.75, 0.45), (2.35, 0.42), (2.0, 0.32), (2.6, -0.2), (2.1, -0.05)):
            cz.append(kolec((1.16 * zn, dy, dz), (0.25 * zn, -1.0, dz * 0.4), 0.34, 0.13, "k" if dz > 0.3 else "fj"))
    cz += uszy_w("m", "u", dy=0.0, dx=0.1, s=1.05, dz=-0.1)
    w = wynik(pal, cz, lzej=0.82, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 3.35, 1.5), nasyc=False)
    return glow_budzet(w, "Swiec_Ametyst")


def pierscien_x(p, r, gr, ton, zn):
    """Obręcz wokół nasady rogu (płaszczyzna pionowa w poprzek osi X)."""
    return linia([(p[0], p[1] + r * math.sin(2 * math.pi * i / 16), p[2] + r * math.cos(2 * math.pi * i / 16))
                  for i in range(17)], gr, ton, segm=8)


# =========================================================================== 8. Cierniowy Wilk
def wilk(o):
    pal = dict(o["paleta"], w="50545E", wj="747B88", wd="2E313A")
    K, cz = czasza("w", "wd", rant="g", r=0.1, otw=58, T=4.02, dol=1.98, czolo=3.24, faldy=0.02)
    cz.append(kula(S, (0, 3.74, 0.74), 0.6, "w", skala=(1.3, 0.85, 0.9), segm=20, n=11,
                   tony=[{"ny": [0.55, 1.0], "ton": "wj"}]))                  # czoło wilka
    cz.append(loft(S, [(0, 3.66, 1.05), (0, 3.55, 1.45), (0, 3.5, 1.82)], [0.42, 0.29, 0.2], [0.28, 0.21, 0.16], "g",
                   n=2.3, segm=18, szer=(1, 0, 0), konce=("plaski", "kopula"), ile=10, bez_decymacji=True,
                   tony=[{"ny": [0.6, 1.0], "ton": "gj"}]))                    # kufa
    cz.append(kula(S, (0, 3.6, 2.0), 0.13, "c", skala=(1.3, 0.95, 0.9), segm=12, n=8))
    for zn in (1, -1):
        cz.append(kula("Swiec_Ametyst", (0.38 * zn, 3.85, 1.24), 0.13, "n", skala=(1.55, 0.68, 0.6), rot=(0, 0, 22 * zn),
                       segm=12, n=7))
        cz.append(linia([(0.08 * zn, 3.9, 1.34), (0.36 * zn, 4.03, 1.3), (0.72 * zn, 4.04, 1.02)], 0.085, "wd", segm=8))
        cz.append(zab((0.2 * zn, 3.36, 1.66), 0.27, 0.07))
        cz.append(zab((0.42 * zn, 3.3, 1.14), 0.2, 0.06))
        cz.append(kolec((0.72 * zn, 3.8, 0.1), (0.45 * zn, 1.0, 0.0), 0.98, 0.4, "w", plask=0.5))
        cz.append(kolec((0.75 * zn, 3.92, 0.26), (0.45 * zn, 1.0, 0.0), 0.62, 0.22, "g", plask=0.3))
        cz.append(rura([(0.22 * zn, 4.0, 0.5), (0.34 * zn, 4.38, 0.46), (0.3 * zn, 4.66, 0.42)], [0.075, 0.055, 0.02], "t"))
        cz.append(rura([(0.33 * zn, 4.3, 0.47), (0.56 * zn, 4.46, 0.44)], [0.045, 0.015], "tj"))
        for k, y, dl in ((270 + 70 * zn, 3.35, 0.62), (270 + 84 * zn, 3.0, 0.45), (270 + 68 * zn, 2.75, 0.55),
                         (270 + 86 * zn, 2.45, 0.66), (270 + 70 * zn, 2.3, 0.36), (270 + 112 * zn, 3.5, 0.5),
                         (270 + 108 * zn, 2.95, 0.68), (270 + 128 * zn, 2.55, 0.5), (270 + 140 * zn, 3.3, 0.6),
                         (270 + 165 * zn, 2.85, 0.48)):                          # kępy sierści w dół i do tyłu
            p = K.pkt(k, y, -0.06)
            cz.append(kolec(p, (zn * 0.2, -1.0, -0.45), dl, 0.21, "w", plask=0.45, tony=[{"t": [0.6, 1.0], "ton": "wj"}]))
    cz += szal("wd", "w", "c", y0=1.56, y1=1.9, wask=True)
    rant = []
    for i in range(37):                                                          # fioletowy rant chusty
        k = 10.0 * i
        d = abs(((k - 270.0 + 180.0) % 360.0) - 180.0)
        x, zz = _obwod(k, 1.2, 1.2 * 0.82, 2.5, -0.06)
        rant.append((x, 1.56 - 0.38 * max(0.0, 1.0 - d / 55.0) + 0.06 * math.sin(math.radians(7 * k)), zz))
    cz.append(linia(rant, 0.055, "p", segm=6))
    cz.append(kula(S, (0, 1.49, 1.1), 0.16, "p", skala=(1.0, 1.0, 0.6), segm=12, n=8,
                   tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    cz.append(klej((0, 1.5, 1.21), 0.08, siatka="Swiec_Ametyst"))
    w = wynik(pal, cz, lzej=0.66, ukryte_uszy=True, okrywa=OKR, zaczep=(0.0, 3.85, 1.5))
    return glow_budzet(w, "Swiec_Ametyst")


# =========================================================================== 9. Kłodokłap
def klodoklap(o):
    pal = dict(o["paleta"], a="7C6A34", aj="A28C4C", ad="514020", k="F4ECD0", bj="BC9460", b="7A5630", e="171008", y="F6D030")
    K, cz = czasza("a", "ad", rant="b", r=0.1, otw=75, T=4.27, dol=2.0, czolo=3.3, kopula=(3.05, 2.1))
    cz.append(loft(S, [(0, 3.66, 0.25), (0, 3.62, 1.1), (0, 3.52, 1.75), (0, 3.52, 2.25)], [1.08, 0.66, 0.46, 0.45],
                   [0.46, 0.36, 0.26, 0.24], "a", n=2.6, segm=24, szer=(1, 0, 0), konce=("plaski", "kopula"), kopula=0.6,
                   ile=18, bez_decymacji=True, tony=[{"ny": [0.7, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.45], "ton": "bj"}]))
    for zn in (1, -1):
        cz.append(kula(S, (0.22 * zn, 3.77, 2.24), 0.17, "a", skala=(1.0, 0.75, 1.0), segm=10, n=7))     # nozdrza
        cz.append(kula(S, (0.23 * zn, 3.87, 2.3), 0.065, "e", segm=8, n=5))
        cz.append(kula(S, (0.55 * zn, 4.0, 0.9), 0.3, "a", skala=(1.0, 0.9, 1.0), segm=14, n=9,
                       tony=[{"ny": [0.55, 1.0], "ton": "aj"}]))                  # garby oczne
        cz.append(kula(S, (0.57 * zn, 4.04, 1.17), 0.11, "ad", skala=(1.15, 0.9, 0.6), segm=10, n=7))
        cz.append(kula(S, (0.57 * zn, 4.04, 1.24), 0.07, "y", skala=(1.2, 0.3, 0.5), rot=(0, 0, 14 * zn), segm=10, n=5))
        cz.append(linia([(0.3 * zn, 4.18, 1.08), (0.62 * zn, 4.26, 1.02), (0.86 * zn, 4.1, 0.82)], 0.08, "ad", segm=8))
        for x, y, z in ((0.93, 3.4, 0.7), (0.72, 3.38, 1.05), (0.52, 3.35, 1.5), (0.41, 3.33, 2.0)):
            cz.append(zab((x * zn, y, z), 0.27, 0.085))
        cz.append(zab((0.14 * zn, 3.33, 2.34), 0.22, 0.07))
        for x, z, h in ((0.92, 0.5, 0.2), (0.82, 0.92, 0.27), (0.62, 1.28, 0.2), (0.42, 1.55, 0.24), (0.14, 1.68, 0.16)):
            cz.append(kolec((x * zn, 2.02, z), (0, 1, 0), h, 0.08, "k", plask=1.0))
        cz.append(rura([(1.08 * zn, 2.75, -0.1), (1.12 * zn, 2.3, -0.02), (1.02 * zn, 2.0, 0.22)], [0.17, 0.17, 0.14],
                       "bj", segm=10))                                             # zawias żuchwy przy czaszce
    # żuchwa: jedna bryła w kształcie U pod pyszczkiem
    cz.append(loft(S, [(0, 1.95, 0.02), (0, 1.93, 0.6), (0, 1.91, 1.08), (0, 1.92, 1.45), (0, 1.97, 1.75)],
                   [1.08, 1.02, 0.84, 0.62, 0.4], [0.13, 0.13, 0.13, 0.12, 0.1], "bj", n=2.8, segm=22, kopula=0.55,
                   ile=10, bez_decymacji=True, tony=[{"ny": [-1.0, -0.35], "ton": "b"}]))
    for x in (-0.55, -0.18, 0.2, 0.56):                                          # rowki kory na wierzchu
        cz.append(linia([(x, 4.13 - abs(x) * 0.35, -0.3), (x * 1.04, 4.14 - abs(x) * 0.3, 0.2),
                         (x * 0.9, 4.02 - abs(x) * 0.22, 0.6)], 0.045, "ad", segm=5, ile=9))
    for x in (-0.22, 0.22):
        cz.append(linia([(x * 1.6, 4.0, 0.75), (x, 3.92, 1.3), (x * 0.9, 3.77, 1.85), (x * 0.8, 3.75, 2.2)], 0.035, "ad",
                        segm=5, ile=11))
    for z, y, w in ((0.35, 4.08, 0.3), (0.02, 4.0, 0.34), (-0.35, 3.88, 0.3), (1.35, 3.88, 0.17), (1.7, 3.76, 0.15)):
        for x in ((-0.24, 0.24) if z < 1 else (0.0,)):
            cz.append(kula(S, (x, y, z), w * 0.55, "ad", skala=(0.8, 0.65, 1.3), segm=8, n=5))
    for zn in (1, -1):                                                              # słoje kłody
        cz.append(linia([K.pkt(270 + 100 * zn, 3.35, 0.02), K.pkt(270 + 130 * zn, 2.9, 0.02),
                         K.pkt(270 + 115 * zn, 2.35, 0.02)], 0.045, "ad", segm=5, ile=9))
    cz += uszy_w("a", "u", dy=-0.12, dx=0.16, s=0.85, dz=-0.35)
    return wynik(pal, cz, lzej=0.62, ukryte_uszy=True, okrywa=OKR)


# =========================================================================== 10. Złoty Jaguar
def grzebien(piora, stopa, zyla="y"):
    cz = []
    for q, sz, ton, koniec in piora:
        cz += pioro((stopa[0] + q[0] * 0.12, stopa[1], stopa[2] + q[2] * 0.12), q, sz, ton, koniec, zyla)
    return cz


def zloty_jaguar(o):
    pal = dict(o["paleta"], a="3FA878", aj="6CD09E", ad="2A7656")
    K, cz = czasza("a", "ad", rant="m", r=0.095, otw=58, T=4.26, dol=1.98, czolo=3.24)
    cz += pysk_jaguara("a", "aj", "c", "k", "c")
    for zn in (1, -1):
        cz.append(kula(S, (0.4 * zn, 3.82, 1.26), 0.14, "c", skala=(1.0, 1.1, 0.55), segm=12, n=8))
        cz.append(kula(S, (0.36 * zn, 3.86, 1.34), 0.04, "w", segm=6, n=4))
        for x, y, z in ((0.14, 3.47, 1.46), (0.27, 3.4, 1.45), (0.29, 3.53, 1.45)):
            cz.append(kula(S, (x * zn, y, z), 0.028, "kd", segm=6, n=4))
    for k, y, r in ((228, 3.7, 0.11), (312, 3.7, 0.11), (210, 3.25, 0.12), (330, 3.25, 0.12), (203, 2.75, 0.1),
                    (337, 2.75, 0.1), (194, 2.3, 0.095), (346, 2.3, 0.095), (172, 3.4, 0.13), (8, 3.4, 0.13),
                    (125, 3.0, 0.12), (55, 3.0, 0.12), (90, 3.6, 0.13)):
        cz.append(kula(S, K.pkt(k, y, -0.01), r, "p", skala=(0.85, 1.1, 0.85), segm=10, n=6))
    cz.append(K.pas("z", 4.0, 0.075, 0.055, wys=0.06, od=215, do=325, n=14, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz += grzebien((((0.0, 5.45, -0.2), 0.24, "r", "g"), ((-0.45, 5.25, -0.25), 0.22, "y", "n"),
                    ((0.45, 5.25, -0.25), 0.22, "n", "nj"), ((-0.85, 4.92, -0.3), 0.18, "g", "n"),
                    ((0.83, 4.92, -0.3), 0.18, "r", "y")), (0.0, 4.06, 0.25))
    cz.append(kula(S, (0, 4.12, 0.55), 0.17, "z", segm=12, n=8, tony=[{"ny": [0.35, 1.0], "ton": "zj"}]))
    cz += uszy_w("a", "u", dy=0.02, dx=0.14, s=1.1)
    return wynik(pal, cz, lzej=0.85, ukryte_uszy=True, okrywa=OKR, nasyc=False)


# =========================================================================== 11. Strażnik Słońca
def straznik_slonca(o):
    pal = dict(o["paleta"], z="DC9A14", zj="F8C63C", zd="96640C")
    K, cz = czasza("z", "zd", rant="zj", r=0.095, otw=62, T=4.02, dol=2.0, czolo=3.18, kopula=(3.05, 2.0))
    cz += policzki(K, "z", "zj", y0=2.0, y1=2.85, k=(196, 344))
    cz.append(K.pas("zj", 3.4, 0.13, 0.06, wys=0.04, n=36, tony=[{"ny": [-1.0, -0.3], "ton": "zd"}]))
    for y in (3.25, 3.56):
        cz.append(K.pas("zd", y, 0.03, 0.03, wys=0.07, n=36))
    for k, s in ((270, 1.0), (232, 0.62), (308, 0.62), (190, 0.55), (350, 0.55)):
        p = K.pkt(k, 3.4, 0.1)
        cz.append(kula(S, p, 0.17 * s + 0.03, "zd", skala=(0.85, 1.15, 0.6), segm=12, n=8))
        cz.append(kula(S, (p[0] * 1.03, p[1], p[2] * 1.06), 0.14 * s + 0.01, "j", skala=(0.85, 1.2, 0.6), segm=10, n=7,
                       tony=[{"ny": [0.35, 1.0], "ton": "jj"}]))
    # wachlarz piór jak pióropusz: od czoła przez czubek do tyłu
    for q, sz, t, k_ in (((0.3, 5.95, 0.0), 0.33, "r", "o"), ((-0.5, 6.05, -0.3), 0.36, "o", "n"),
                         ((-1.35, 5.75, -0.5), 0.36, "r", "n"), ((-1.95, 5.05, -0.6), 0.34, "o", "r"),
                         ((-2.2, 4.15, -0.7), 0.3, "n", "nj"), ((0.95, 5.6, -0.45), 0.31, "o", "n"),
                         ((-0.3, 5.3, -1.5), 0.35, "r", "n"), ((-1.3, 4.55, -1.45), 0.31, "n", "nj"),
                         ((0.6, 4.75, -1.4), 0.29, "n", "nj")):
        cz += pioro((0.0, 3.98, -0.1), q, sz, t, k_, "zj", wygiecie=(0.12, 0.4, -0.1))
    cz.append(loft(S, [(0, 3.9, 0.45), (0, 4.24, 0.34)], [0.24, 0.17], [0.16, 0.12], "zj", n=3.5, segm=14,
                   konce=("plaski", "kopula"), bez_decymacji=True))
    cz.append(linia([(0, 4.12, 0.22), (0, 4.14, -0.3), (0, 3.9, -0.8)], 0.11, "z", segm=8))
    cz += uszy_w("z", "u", dy=0.0, dx=0.12, s=1.05, dz=0.12)
    return wynik(pal, cz, lzej=0.82, ukryte_uszy=True, okrywa=OKR)


# =========================================================================== 12. Tiara Słońca
def kaplan_slonca(o):
    pal = dict(o["paleta"], z="EAB834", zj="FFE274", zd="A87C18", s="7A4E28", sd="553214", y="FFC820", yj="FFF09A")
    K, cz = czasza("zd", "s", rant=None, otw=68, T=4.02, dol=2.3, czolo=3.2, a=1.12, b=1.02, kopula=(3.4, 2.6))
    for y, pol, t in ((3.3, 0.16, "z"), (3.14, 0.04, "zd"), (3.49, 0.045, "zj")):   # obręcz tiary
        cz.append(K.pas(t, y, pol, 0.075 if t == "z" else 0.05, wys=0.07 if t == "z" else 0.1, n=36,
                        tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    for k, t in ((270, 1.0), (243, 0.8), (297, 0.8), (215, 0.6), (325, 0.6), (180, 0.6), (0, 0.6)):
        p = K.pkt(k, 3.31, 0.15)
        cz.append(kula(S, p, 0.15 * t + 0.02, "j", skala=(0.85, 1.15, 0.6), segm=12, n=8,
                       tony=[{"ny": [0.35, 1.0], "ton": "jj"}]))
    for k in (205, 250, 290, 335, 90, 135, 45):                              # zęby korony
        p = K.pkt(k, 3.5, 0.08)
        cz.append(kolec(p, (p[0] * 0.25, 1.0, 0.0), 0.34, 0.16, "z"))
    c = (0.0, 4.16, 1.0)                                                     # słońce nad czołem
    cz.append(loft(S, [(0, 3.45, 1.02), (0, 3.8, 1.0)], [0.22, 0.14], [0.08, 0.08], "z", segm=12, konce=("plaski", "plaski"),
                   bez_decymacji=True))
    cz.append(kula(S, c, 0.44, "z", skala=(1.0, 1.0, 0.36), segm=24, n=10))
    cz.append(kula(S, (c[0], c[1], c[2] + 0.1), 0.31, "y", skala=(1.0, 1.0, 0.5), segm=20, n=10,
                   tony=[{"ny": [0.4, 1.0], "ton": "yj"}]))
    cz.append(kula(S, (c[0] - 0.11, c[1] + 0.12, c[2] + 0.25), 0.065, "yj", segm=8, n=5))
    for t, h in ((90, 0.55), (45, 0.36), (135, 0.36), (0, 0.45), (180, 0.45), (-35, 0.28), (215, 0.28)):
        co, si = math.cos(math.radians(t)), math.sin(math.radians(t))
        cz.append(kolec((c[0] + 0.37 * co, c[1] + 0.37 * si, c[2] - 0.03), (co, si, 0), h, 0.15, "z",
                        tony=[{"t": [0.55, 1.0], "ton": "zj"}]))
    for zn in (1, -1):                                                        # złote haki po bokach twarzy
        pts = [(1.1 * zn, 3.2, 0.42), (1.2 * zn, 2.6, 0.55), (1.16 * zn, 2.15, 0.68), (0.96 * zn, 1.92, 0.82)]
        cz.append(rura(pts, [0.15, 0.13, 0.1, 0.03], "z", ile=14, tony=[{"ny": [0.35, 1.0], "ton": "zj"}]))
    cz += uszy_w("z", "u", dy=-0.04, dx=0.1, s=1.05, dz=0.05)
    return wynik(pal, cz, ukryte_uszy=True, okrywa=OKR, nasyc=False)


HELMY = {
    "legenda_jaguar_helm": ("legenda_jaguar", jaguar, "Maska Jaguara Cienia"),
    "legenda_kaplan_zacmienia_helm": ("legenda_kaplan_zacmienia", kaplan_zacmienia, "Korona Kapłana Zaćmienia"),
    "las_legenda_jelen_helm": ("las_legenda_jelen", jelen, "Kaptur Świetlistego Jelenia"),
    "pustynia_legenda_klepsydra_helm": ("pustynia_legenda_klepsydra", klepsydra, "Hełm z Koroną Promieni"),
    "pustynia_legenda_sfinks_helm": ("pustynia_legenda_sfinks", sfinks, "Kaptur z Głową Sfinksa"),
    "pustynia_legenda_faraon_helm": ("pustynia_legenda_faraon", faraon, "Nakrycie Faraona w Pasy"),
    "las_epik_troll_helm": ("las_epik_troll", troll, "Czaszka Leśnego Trolla"),
    "las_epik_wilk_helm": ("las_epik_wilk", wilk, "Kaptur Cierniowego Wilka"),
    "bagno_klodoklap_helm": ("bagno_klodoklap", klodoklap, "Hełm z Czaszki Kłodokłapa"),
    "dzungla_zloty_jaguar_helm": ("dzungla_zloty_jaguar", zloty_jaguar, "Kaptur Złotego Jaguara"),
    "dzungla_straznik_slonca_helm": ("dzungla_straznik_slonca", straznik_slonca, "Hełm Strażnika Słońca"),
    "dzungla_kaplan_slonca_helm": ("dzungla_kaplan_slonca", kaplan_slonca, "Tiara Słońca"),
}
PARTIA_A = list(HELMY)


def _unique():
    from swiat.postacie import helmy_ikony_3_unique as U3
    HELMY.update(U3.HELMY)


def _partia_b():
    from swiat.postacie import helmy_ikony_3_b as B3
    HELMY.update(B3.HELMY)


def _partia_c():
    from swiat.postacie import helmy_ikony_3_c as C3
    HELMY.update(C3.HELMY)


_partia_b()
_partia_c()
_unique()
