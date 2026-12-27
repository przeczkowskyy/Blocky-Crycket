# -*- coding: utf-8 -*-
"""Dwa nakrycia Unique ze starą formą, od nowa według ikon (Paweł 26.12.2026): Hełm Smoczego Rycerza Burzy i Kaptur
Ninja Księżycowego Cienia. Świecące i ruchome siatki (gromy nad smokiem, końce szala ninja) grają jak dotąd."""
import math

from swiat.postacie import helmy_ikony_2 as D
from swiat.postacie import zbroje_gladkie_unique as U
from swiat.postacie.helmy_ikony import S, SZ, kula, loft, stozek
from swiat.postacie.helmy_ikony import _iloczyn, _norm

OBIE = (1, -1)


def _lus(p, zn):
    return (p[0] * zn, p[1], p[2])


# =========================================================================== smok
def rog_blyskawica(P, kier, dl, zn, skala=1.0):
    """Róg w kształcie błyskawicy: złote brzegi (Helm) i świecący środek z obu stron. `P` nasada, `kier` kierunek
    czubka, płaszczyzna zygzaka zwrócona do przodu; `zn` = strona kota."""
    u = _norm(kier)
    w = _norm(_iloczyn(u, _iloczyn((0.25, 0.0, 1.0), u)))                  # normalna płaszczyzny (ku widzowi)
    v = _norm(_iloczyn(u, w))
    v = v if v[0] > 0 else tuple(-q for q in v)

    def pkt(a, b, c):
        return _lus(tuple(P[i] + (u[i] * a * dl + v[i] * b * skala + w[i] * c * skala) for i in range(3)), zn)
    prz = [((0.0, 0.20), (0.0, -0.20), 0.13), ((0.36, 0.15), (0.60, -0.17), 0.12), ((0.33, 0.42), (0.56, 0.04), 0.11),
           ((0.70, 0.36), (0.76, 0.17), 0.075), ((1.0, 0.42), (1.0, 0.415), 0.012)]

    def bryla(siatka, ton, od, do, grub, ile):
        vv, f = [], []
        for (a, b, g) in prz[:ile]:
            for q, c in ((od, 0.0), (od + 0.25 * (do - od), 1.0), (od + 0.75 * (do - od), 1.0), (do, 0.0),
                         (od + 0.75 * (do - od), -1.0), (od + 0.25 * (do - od), -1.0)):
                vv.append(pkt(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, c * g * grub))
        for i in range(ile - 1):
            for j in range(6):
                j2 = (j + 1) % 6
                f.append([i * 6 + j, i * 6 + j2, (i + 1) * 6 + j2, (i + 1) * 6 + j])
        f += [[0, 1, 2, 3], [0, 3, 4, 5], [(ile - 1) * 6 + j for j in (0, 1, 2, 3)], [(ile - 1) * 6 + j for j in (0, 3, 4, 5)]]
        return D.mesh(vv, f, ton, siatka=siatka)
    return [bryla(S, "zj", 0.0, 1.0, 1.0, 5), bryla("Swiec_Oczy", "n", 0.27, 0.73, 1.22, 4)]


def smok(o):
    pal = dict(o["paleta"], l="4A5C78", lj="6E88A8", ld="33425A", c="1C2436", z="D99A3C", zj="F4C264", zd="A06A24",
               k="F2BC5C")
    K = D.Kaptur(T=3.98, dol=1.98, czolo=3.26, otw=63, a=1.17, b=1.06, faldy=0.0)
    cz = K.czesci("l", "c", tony=[{"ny": [0.72, 1.0], "ton": "lj"}], n=36, m=9)
    cz.append(K.obrzeze("ld", r=0.085, od=207, do=333))
    # pysk: jedna gładka bryła od czoła do nozdrzy, spód nad oczami kota
    cz.append(loft(S, [(0, 3.60, 0.35), (0, 3.55, 0.95), (0, 3.43, 1.36), (0, 3.38, 1.70), (0, 3.42, 1.98)],
                   [1.02, 0.88, 0.66, 0.57, 0.50], [0.42, 0.37, 0.26, 0.215, 0.20], "l", n=2.6, segm=22, kopula=0.55,
                   ile=12, bez_decymacji=True, tony=[{"ny": [0.62, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.5], "ton": "c"}]))
    for zn in OBIE:
        cz.append(kula(S, (0.28 * zn, 3.52, 1.97), 0.17, "l", skala=(1.1, 0.85, 1.05), segm=12, n=7,         # nozdrza
                       tony=[{"ny": [0.45, 1.0], "ton": "lj"}]))
        cz.append(kula(S, (0.31 * zn, 3.51, 2.12), 0.075, "c", skala=(1.0, 0.75, 0.6), segm=8, n=5))
        # oko: ciemny oczodół, świecący migdał, ciężki łuk brwiowy
        cz.append(kula(S, (0.80 * zn, 3.53, 1.0), 0.25, "c", skala=(1.0, 0.62, 0.5), rot=(0, 42 * zn, 16 * zn), segm=12, n=7))
        cz.append(kula("Swiec_Oczy", (0.83 * zn, 3.52, 1.04), 0.20, "n", skala=(1.0, 0.55, 0.52), rot=(0, 42 * zn, 16 * zn), segm=12, n=6))
        cz.append(loft(S, [_lus(p, zn) for p in ((0.24, 3.66, 1.33), (0.60, 3.78, 1.20), (0.94, 3.83, 0.88), (1.10, 3.73, 0.46))],
                       [0.09, 0.15, 0.16, 0.08], [0.09, 0.13, 0.14, 0.08], "l", segm=10, szer=(0, 1, 0), kopula=0.8, ile=8,
                       bez_decymacji=True, tony=[{"ny": [0.35, 1.0], "ton": "lj"}]))
        # rogi-błyskawice: duże na ciemieniu, mniejsze na skroniach; tuleja ze złotą obręczą
        for a, b, r, dl, sk in (((0.55, 3.50, -0.18), (0.86, 3.96, -0.36), 0.27, 1.62, 1.12),
                                ((0.98, 2.98, -0.36), (1.34, 3.10, -0.52), 0.21, 1.05, 0.80)):
            kr = tuple(b[i] - a[i] for i in range(3))
            n_ = _norm(kr)
            cz.append(loft(S, [_lus(a, zn), _lus(b, zn)], [r * 1.12, r], [r * 1.12, r], "l", segm=12, konce=("plaski", "plaski"),
                           bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": "lj"}]))
            q = [tuple(b[i] + n_[i] * h for i in range(3)) for h in (-0.05, 0.06)]
            cz.append(loft(S, [_lus(p, zn) for p in q], [r * 1.14, r * 1.1], [r * 1.14, r * 1.1], "z", segm=12,
                           konce=("plaski", "plaski"), bez_decymacji=True))
            kier = (0.5, 1.0, -0.22) if dl > 1.3 else (1.0, 0.62, -0.42)
            cz += rog_blyskawica(b, kier, dl, zn, sk)
        for a, b, r in (((1.08, 2.42, -0.05), (1.72, 2.36, -0.42), 0.15), ((1.06, 2.14, -0.36), (1.50, 2.02, -0.72), 0.11)):
            cz.append(stozek(S, _lus(a, zn), _lus(b, zn), r, "z", segm=9, tony=[{"t": [0.5, 1.0], "ton": "zj"}]))
        # kły (złote jak na ikonie)
        for x, z, dl, r in ((0.76, 1.02, 0.15, 0.07), (0.60, 1.42, 0.12, 0.075), (0.46, 1.84, 0.17, 0.095), (0.16, 2.08, 0.08, 0.06)):
            cz.append(stozek(S, (x * zn, 3.24, z), (x * zn, 3.16 - dl, z + 0.03), r, "k", segm=7))
        for x, z, dl, r in ((0.80, 0.86, 0.16, 0.07), (0.62, 1.12, 0.28, 0.09), (0.32, 1.42, 0.16, 0.07)):
            cz.append(stozek(S, (x * zn, 2.0, z), (x * zn, 2.05 + dl, z), r, "k", segm=7))
    # żuchwa ze złotym rantem
    cz.append(loft(S, [(0, 1.985, 0.05), (0, 1.97, 0.60), (0, 1.95, 1.05), (0, 1.96, 1.38), (0, 2.0, 1.60)],
                   [1.07, 1.01, 0.84, 0.64, 0.46], [0.12, 0.12, 0.125, 0.12, 0.1], "l", n=2.8, segm=20, kopula=0.5,
                   ile=8, bez_decymacji=True, tony=[{"ny": [-0.3, 0.3], "ton": "z"}, {"ny": [0.4, 1.0], "ton": "c"}]))
    for z, y, h, r in ((1.02, 3.86, 0.24, 0.10), (0.66, 3.93, 0.33, 0.13), (0.24, 3.95, 0.38, 0.14), (-0.2, 3.95, 0.36, 0.13),
                       (-0.62, 3.82, 0.32, 0.12)):                                                 # grzebień
        cz.append(stozek(S, (0, y, z), (0, y + h, z - 0.2), r, "z", segm=7, tony=[{"t": [0.5, 1.0], "ton": "zj"}]))
    for kat in (305, 65, 185):
        cz.append(U._grom("Swiec_Gromy", kat))
    w = D.wynik(pal, cz, ukryte_uszy=True)
    u = _norm((0.5, 1.0, -0.22))
    cx = [(0.86, 3.96, -0.36)[i] + u[i] * 1.62 for i in range(3)]
    w["zaczepy"] = {"Efekt_Iskry": (0.0, 4.3, -0.3), "Efekt_Luk0": tuple(cx), "Efekt_Luk1": (-cx[0], cx[1], cx[2]),
                    "Efekt_Chmura": (0.0, 4.95, -0.2)}
    w["budzety"] = {"Swiec_Oczy": 460}
    return w


# =========================================================================== ninja
def sierp(siatka, sr, R, r, d, obrot, grub, ton="n", n=20):
    """Sierp księżyca zwrócony do przodu: łuk zewnętrzny `R`, wycięcie `r` przesunięte o `d` w stronę `obrot` (stopnie)."""
    al = math.acos((R * R + d * d - r * r) / (2 * R * d))
    be = math.acos((r * r + d * d - R * R) / (2 * r * d))                     # kąt wycięcia od strony otwarcia
    o_ = math.radians(obrot)
    v, f = [], []
    for zz, sk in ((sr[2] - grub, 1.0), (sr[2], 0.96)):
        for i in range(n + 1):
            u = i / float(n)
            a = al + (2 * math.pi - 2 * al) * u
            b = (math.pi - be) + (2 * math.pi - 2 * (math.pi - be)) * u
            for x, y in ((R * sk * math.cos(a), R * sk * math.sin(a)), (d + r * math.cos(b), r * math.sin(b))):
                v.append((sr[0] + x * math.cos(o_) - y * math.sin(o_), sr[1] + x * math.sin(o_) + y * math.cos(o_), zz))
    W = 2 * (n + 1)
    for i in range(n):
        a = 2 * i
        f += [[W + a, W + a + 2, W + a + 3, W + a + 1], [a, a + 2, W + a + 2, W + a], [a + 1, a + 3, W + a + 3, W + a + 1]]
    return D.mesh(v, f, ton, siatka=siatka)


def ninja(o):
    pal = dict(o["paleta"], a="363E68", aj="4C578A", ad="232847", c="141730")
    K = D.Kaptur(T=4.0, dol=1.96, czolo=3.36, otw=61, a=1.17, b=1.06, szpic=0.0, faldy=0.0)
    cz = K.czesci("a", "c", tony=[{"ny": [0.78, 1.0], "ton": "aj"}], n=46, m=11)
    cz.append(K.obrzeze("aj", r=0.055, od=209, do=331))
    # szew od czoła do czubka i fałdy na skroniach
    for zn in OBIE:
        cz.append(loft(S, [K.pkt(270 + zn * k, y, 0.0) for k, y in ((30, 3.42), (36, 3.1), (47, 2.7), (60, 2.3))],
                       [0.02, 0.05, 0.05, 0.02], [0.02, 0.04, 0.04, 0.02], "ad", segm=6, szer=(1, 0, 0), ile=8,
                       kopula=0.6, bez_decymacji=True))
    cz += D.uszy_male("a", "ad")
    # srebrna opaska pod brzegiem kaptura
    pts = []
    for i in range(15):
        k = 218.0 + 104.0 * i / 14
        x, z = D._obwod(k, 0.97, 0.90, 4.0, 0.0)
        pts.append((x, 3.17, z))
    cz.append(loft(S, pts, 0.135, 0.05, "m", segm=8, szer=(0, 1, 0), kopula=0.4, bez_decymacji=True,
                   tony=[{"ny": [0.45, 1.0], "ton": "mj"}, {"ny": [-1.0, -0.4], "ton": "md"}]))
    # duży świecący sierp na opasce
    cz.append(sierp("Swiec_Ksiezyc", (0.0, 3.25, 1.1), 0.30, 0.225, 0.14, 22.0, 0.13))
    # szal owinięty pod szyją; jego dwa ruchome końce za plecami zostają (Paweł 4.12)
    cz += D.szal("a", "aj", "ad", y0=1.76, y1=2.06, wask=True)
    cz += [c for c in o["czesci"] if c["siatka"].startswith("Szal_")]
    cz.append(kula(S, (-0.27, 2.03, -0.95), 0.18, "sz", skala=(1.25, 0.85, 0.7), segm=10, n=5, tony=[{"ny": [0.3, 1.0], "ton": "szj"}]))
    w = D.wynik(pal, cz, ukryte_uszy=True, zaczep=(0.0, 3.25, 1.25), okrywa=SZ.GLOWA_OKRYWA,
                neon={"Swiec_Ksiezyc": "6482BE"})                    # jaśniejszy w grze zalewał się na biało i gubił kształt
    return w


HELMY = {
    "unique_smok_helm": ("unique_smok", smok, "Hełm Smoczego Rycerza Burzy"),
    "unique_ninja_helm": ("unique_ninja", ninja, "Kaptur Ninja Księżycowego Cienia"),
}
