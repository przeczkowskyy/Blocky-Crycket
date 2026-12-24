# -*- coding: utf-8 -*-
"""SET LIONHEART — zbroja (hełm, klata, rękawice, pas, buty) Wojownika za Robuxy (D-333). Status: propozycja, nic w grze.
Wierne ikonom assets/processed/SklepPremium/Lionheart*.png. Klata metodą D-251 (płaty klaty_nowe), reszta szablonami
zbroje_gladkie_szablony. Budowa i kontrole: set_lionheart.py."""
import math
import random

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import klaty_nowe as KN
from swiat.postacie import set_lionheart_wspolne as W
from swiat.postacie import set_lionheart_ksztalty as KS

loft, stozek, kula, lustro = ZG.loft, ZG.stozek, ZG.kula, ZG.lustro
RX, BX = SZ.RX, SZ.BX
PAL = W.P
ZESTAW_ID = "set_lionheart"


def _s(kosc, budzet, neon=None, para=None):
    d = {"kosc": kosc, "budzet": budzet}
    if neon:
        d["neon"] = neon
    if para:
        d["para"] = para
    return d


def _rzecz(id_, rzecz, nazwa, nazwa_en, siatki, czesci, **kw):
    return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, PAL, (0, 0, 1, 1), siatki, czesci,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.55, 0.28, 1.0)},
                                {"nazwa": "tyl", "kamera": (-0.6, 0.3, -1.0)}], **kw)


def _ef(id_, nazwa, zaczepy, czesci=None, slowa="aura"):
    return SZ.efekty(id_, nazwa, "Lwie Serce", "wojownik", "legendary", "FFB036", "FF2E63", zaczepy, czesci or {}, slowa)


# =========================================================================== HEŁM
GRZYWA_S = (0.0, 2.72)                       # środek pierścienia grzywy (x, y)
G_PRZOD = ("od", "o", "oj")                  # tony kępek: nasada, środek, światło
G_TYL = ("oc", "od", "o")
G_JASNY = ("od", "o", "ojj")


def _pierscien_grzywy(S, katy, r0, r1, z0, z1, w, g, tony, rnd, skret=16.0, przod=0.8, wypuk=0.12, ile=6):
    """Kępki promieniście od krawędzi hełmu na zewnątrz i do tyłu, końce opadają (kąt cofnięty ku dołowi).
    r0, r1 = (rx, ry) nasad i końców; z0(k), z1(k) = głębokość w zależności od kąta."""
    cz = []
    for i, k in enumerate(katy):
        f = (1.06 if i % 2 else 0.95) * rnd.uniform(0.96, 1.04)
        c, s = math.cos(math.radians(k)), math.sin(math.radians(k))
        zn = 1.0 if c > 0.02 else (-1.0 if c < -0.02 else (1.0 if i % 2 else -1.0))
        k1 = math.radians(k - zn * skret * (0.45 + 0.55 * abs(c)) * rnd.uniform(0.8, 1.2))
        k05 = math.radians(k + zn * 5.0)
        rm = (r0[0] + (r1[0] - r0[0]) * 0.55 + wypuk, r0[1] + (r1[1] - r0[1]) * 0.55 + wypuk)
        a, b = z0(k), z1(k)
        p0 = (r0[0] * c, GRZYWA_S[1] + r0[1] * s, a)
        pc = (rm[0] * math.cos(k05), GRZYWA_S[1] + rm[1] * math.sin(k05), a + (b - a) * 0.4 + 0.08)
        p1 = (r1[0] * f * math.cos(k1), max(1.66, GRZYWA_S[1] + r1[1] * f * math.sin(k1)), b)
        cz.append(KS.kosmyk(S, p0, pc, p1, (0.6 * c, 0.6 * s, przod), w * rnd.uniform(0.92, 1.08), g, tony[i % len(tony)], ile=ile))
    return cz


def helm():
    S = "Helm"
    rnd = random.Random(7)
    cz = []
    # --- skorupa (boki; tył chowa się w grzywie) i niska kopuła jak na ikonie: uszy wystają nad nią
    cz.append(loft(S, [(0, y, -0.135) for y in (2.0, 2.05, 2.5, 3.16)], [1.19, 1.21, 1.21, 1.20], [0.85, 0.865, 0.865, 0.855],
                   "z", n=3.2, segm=20, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [-1.0, -0.5], "ton": "zc"}, {"y": [1.9, 2.06], "ton": "zd"},
                         {"kat": [225, 315], "ton": "brd"}]))         # przód chowa się w głowie; na ikonie brązowe wnętrze
    ky = [3.08, 3.30, 3.50, 3.65, 3.76, 3.83]
    kf = [0.995, 1.0, 0.945, 0.84, 0.68, 0.46]
    cz.append(loft(S, [(0, y, -0.03) for y in ky], [1.22 * f for f in kf], [0.95 * f for f in kf], "z", n=4.0, segm=26,
                   konce=("plaski", "kopula"), kopula=0.10, bez_decymacji=True, tony=[{"ny": [0.55, 1.0], "ton": "zj"}]))

    def kop(x, y, h=0.0):                                        # punkt na przodzie kopuły
        f = float(np.interp(y, ky, kf))
        return (x, y, -0.03 + 0.95 * f * (1 - min(0.999, abs(x) / (1.22 * f)) ** 4.0) ** 0.25 + h)
    # --- twarz hełmu: dziób nad nosem, łuk brwi, policzki zawinięte do środka (kontur z ikony)
    otwor = [(0.0, 2.57), (0.055, 2.585), (0.095, 2.68), (0.108, 2.82), (0.125, 2.94), (0.18, 3.01), (0.29, 3.055), (0.43, 3.085),
             (0.58, 3.085), (0.715, 3.035), (0.80, 2.93), (0.825, 2.79), (0.825, 2.62), (0.81, 2.47), (0.775, 2.36), (0.70, 2.275),
             (0.62, 2.205), (0.58, 2.10), (0.575, 2.0), (0.59, 1.93)]
    brzeg = [(0.0, 3.30), (0.03, 3.30), (0.06, 3.30), (0.09, 3.30), (0.14, 3.30), (0.22, 3.30), (0.34, 3.30), (0.50, 3.30),
             (0.67, 3.29), (0.85, 3.275), (1.03, 3.23), (1.17, 3.10), (1.235, 2.92), (1.252, 2.72), (1.254, 2.54), (1.254, 2.38),
             (1.254, 2.24), (1.25, 2.10), (1.22, 1.97), (1.10, 1.90)]
    cz.append(KS.maska(S, KS.Czolo(n=9.0, b_dol=0.86, b_gora=0.885), otwor, brzeg, gesto=1))
    # --- pas przez środek kopuły (rozszerza się ku górze) i serce
    gr = [kop(0, y, 0.012) for y in (3.24, 3.36, 3.50, 3.65, 3.76)] + [(0, 3.86, 0.30), (0, 3.90, 0.0)]
    cz.append(loft(S, gr, [0.16, 0.18, 0.21, 0.23, 0.25, 0.25, 0.22], 0.05, "zj", n=3.0, segm=10, szer=(1, 0, 0),
                   kopula=0.5, bez_decymacji=True, tony=[{"kat": [315, 45], "ton": "zd"}, {"kat": [135, 225], "ton": "zd"}]))
    zs = kop(0, 3.38, 0.075)[2]
    cz += W.serce(S, (0.0, 3.39, zs), 0.165, ramka="zc", ramka_jasny="zd")
    cz += W.blysk_serca(S, (0.0, 3.39, zs), 0.165)
    # --- GRZYWA: pełna bryła za hełmem (zamyka prześwity) i nachodzące na siebie warstwy kępek
    cz.append(KS.bryla_obla(S, (0.0, 2.80, -0.66), (1.36, 1.17, 0.60), "od", n=2.4, segm=14, pier=7, spod="oc"))

    def za_uszami(k):                                            # nasady nad hełmem wychodzą zza uszu, boczne sprzed skorupy
        s = math.sin(math.radians(k))
        return 0.14 if s < 0.25 else 0.14 - 0.74 * min(1.0, (s - 0.25) / 0.3)
    cz += _pierscien_grzywy(S, [-58 + 296.0 * (i + 0.5) / 11 for i in range(11)], (1.20, 1.04), (1.62, 1.44), lambda k: -0.74,
                            lambda k: -1.30, 0.38, 0.17, (G_TYL,), rnd, przod=-0.25, wypuk=0.26, ile=5)
    cz += _pierscien_grzywy(S, [-55 + 290.0 * (i + 0.5) / 14 for i in range(14)], (1.14, 0.98), (1.84, 1.68),
                            lambda k: za_uszami(k) - 0.30, lambda k: -0.86, 0.33, 0.17, (G_TYL, ("oc", "od", "oj")), rnd,
                            przod=0.35, wypuk=0.16)
    cz += _pierscien_grzywy(S, [-46 + 272.0 * (i + 0.5) / 14 for i in range(14)], (1.10, 0.96), (1.66, 1.50), za_uszami,
                            lambda k: za_uszami(k) - 0.34, 0.31, 0.17, (G_PRZOD, G_JASNY), rnd)
    # czub między uszami: trzy fale do góry i w tył
    for x0, xc, x1, y1, z1, w, t in ((0.27, 0.32, 0.76, 4.26, -0.72, 0.29, G_PRZOD), (-0.24, -0.36, -0.62, 4.32, -0.74, 0.30, G_JASNY),
                                     (0.04, -0.04, 0.28, 4.46, -0.68, 0.30, G_PRZOD)):
        cz.append(KS.kosmyk(S, (x0, 3.62, -0.24), (xc, 4.24, -0.10), (x1, y1, z1), (0.0, 0.45, 1.0), w, 0.20, t))

    # tył: długie kępki spływają od czubka po plecach, końce rozchodzą się na boki, każda innej długości
    def zt(x, y):
        q = 1 - abs(x / 1.40) ** 2.4 - abs((y - 2.80) / 1.22) ** 2.4
        return -0.66 - 0.60 * max(0.05, q) ** (1 / 2.4)
    def z_tylu(p0, p1, wyg, w, g, t, uniesienie=0.24):
        x0, y0, x1, y1 = *p0, *p1
        xm, ym = (x0 + x1) / 2 + wyg, (y0 + y1) / 2 + 0.05
        cz.append(KS.kosmyk(S, (x0, y0, zt(x0, y0) + 0.07), (xm, ym, zt(xm, ym) - uniesienie), (x1, y1, zt(x1, max(2.1, y1)) - 0.10),
                            (0.45 * xm, 0.30, -1.0), w, g, t))
    for i, x in enumerate((-1.00, -0.62, -0.22, 0.22, 0.62, 1.00)):      # dół: szerokie kępki do nasady peleryny
        z_tylu((x * 0.82, 2.85), (x * 1.26 + (0.10 if i % 2 else -0.08), (1.72, 1.86)[i % 2] + 0.10 * abs(x)), 0.08 * x, 0.36, 0.17,
               (G_TYL, ("oc", "od", "oj"))[i % 2])
    for i, a in enumerate((-78, -50, -27, -4, 20, 45, 74)):               # góra: wachlarz z czubka głowy
        k = math.radians(a)
        dl = (1.42 if i % 2 else 1.26) - 0.12 * abs(math.sin(k))
        x0, y0 = 0.34 * math.sin(k), 3.92 - 0.14 * (1 - math.cos(k)) - 0.10 * math.cos(k)
        z_tylu((x0, y0), (x0 + dl * math.sin(k) * 1.02, y0 - dl * math.cos(k) * 1.05 - 0.10), 0.16 * math.sin(k), 0.35, 0.17,
               (G_PRZOD, G_TYL)[i % 2])
    # --- broda: ciągły wałek pod pyszczkiem, z którego wychodzą dwie warstwy szerokich kępek schodzące w szpic
    wal = [(-1.17, 2.10, 0.12), (-1.12, 1.99, 0.40), (-0.94, 1.88, 0.68), (-0.48, 1.80, 0.82), (0.0, 1.775, 0.86), (0.48, 1.80, 0.82), (0.94, 1.88, 0.68),
           (1.12, 1.99, 0.40), (1.17, 2.10, 0.12)]
    cz.append(loft(S, wal, [0.12, 0.15, 0.16, 0.145, 0.14, 0.145, 0.16, 0.15, 0.12], [0.11, 0.13, 0.145, 0.145, 0.14, 0.145, 0.145, 0.13, 0.11], "o", segm=8,
                   szer=(0, 1, 0), kopula=0.5, ile=11, bez_decymacji=True, tony=[{"ny": [-1.0, -0.4], "ton": "od"}]))
    for xs, y0, z0, z1, dol, w, tony in (((-0.98, -0.60, -0.20, 0.20, 0.60, 0.98), 1.80, 0.72, 0.86, 1.64, 0.30, (G_TYL, G_TYL)),
                                         ((-0.82, -0.40, 0.0, 0.40, 0.82), 1.84, 0.80, 0.98, 1.59, 0.29, (G_PRZOD, G_JASNY))):
        for i, x in enumerate(xs):
            u = abs(x)
            luk = 0.24 * u * u
            y1 = dol + 0.08 * u + (0.03 if i % 2 else -0.02)
            cz.append(KS.kosmyk(S, (x * 0.94, y0 + luk * 0.35, z0 - luk), (x * 0.99, (y0 + y1) / 2 + 0.02, z1 + 0.05 - luk),
                                (x * 1.10, y1, z1 - 0.05 - luk), (0.4 * x, -0.1, 1.0), w, 0.11, tony[i % 2], ile=5, nasada=0.10))
    for zn in (1, -1):                                           # boki brody: dwie kępki domykają przejście wałka w grzywę
        for (z_, y_, dl), tony in (((0.36, 2.02, 0.27), G_TYL), ((0.13, 2.13, 0.33), G_PRZOD)):
            cz.append(KS.kosmyk(S, (zn * 1.13, y_ + 0.05, z_ + 0.05), (zn * 1.31, y_ - dl * 0.45, z_), (zn * 1.25, y_ - dl, z_ - 0.09),
                                (zn, -0.1, 0.25), 0.235, 0.09, tony, ile=5, nasada=0.10))
    return _rzecz("lionheart_helm", "helm", "Hełm z Lwią Grzywą", "Lion Mane Helm", {S: _s("Head", 9000)}, cz,
                  uszy={"kolor": PAL["z"], "srodek": PAL["u"]}, okrywa=SZ.GLOWA_OKRYWA,
                  ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",), przechodzi=SZ.TWARZ_PRZECHODZI,
                  efekty=_ef("lionheart_helm", "Hełm z Lwią Grzywą", {"Efekt_Iskry": (0.0, 3.9, 0.0)}))


# =========================================================================== KLATA
def _grub_przod(s, y, u, v):
    return 0.080 - 0.022 * np.clip((np.abs(s) - 0.3) / 0.2, 0.0, 1.0)


def _grzywa_lwa(S, r, ile, rx, ry_g, ry_d, w, g, tony, z0=0.10, faza=0.0, rnd=None, dol=True):
    """Kępki grzywy wokół głowy lwa na klacie i klamrze: `p` z glowa_zwierza; elipsa dłuższa ku dołowi (jak na ikonie)."""
    def zrob(p):
        cz = []
        for i in range(ile):
            k = 2 * math.pi * (i + 0.5 + faza) / ile + math.pi / 2
            c, s = math.cos(k), math.sin(k)
            if not dol and s < -0.75:
                continue
            f = (1.05 if i % 2 else 0.94) * (rnd.uniform(0.96, 1.04) if rnd else 1.0)
            ry = ry_g if s > 0 else ry_d
            zn = 1.0 if c > 0.05 else (-1.0 if c < -0.05 else 0.0)
            k1 = k - zn * 0.26
            p0, p1 = p(c * 0.62, s * 0.60, z0), p(rx * f * math.cos(k1), ry * f * math.sin(k1), 0.03)
            pc = p(c * (0.70 + 0.42 * rx), s * (0.62 + 0.42 * ry), z0 + 0.22)
            cz.append(KS.kosmyk(S, p0, pc, p1, (0.25 * c, 0.25 * s, 1.0), r * w, r * g, tony[i % len(tony)], ile=5, drobny=True,
                                nasada=0.10))
        return cz
    return zrob


def klata():
    S, SN, SP, SD = "Klata", "Naramiennik", "Peleryna", "Peleryna_Dol"
    T = KN.T_FL
    rnd = random.Random(8)
    cz = []
    ys = [0.96, 1.1, 1.5, 1.78]
    cz.append(loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys],
                   [T.przekroj(y)[1] - 0.012 for y in ys], "br", n=3.4, segm=20, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.6, 1.0], "ton": "brd"}]))
    # kremowa biel: przód (dwie połówki) i plecy — krój sprawdzony na kamizelce D-251 (pacha do y 1,37, barki ≤ 1,825)
    s0, sV, sR, yg, ypa = 0.004, 0.115, 0.335, 1.825, KN.FL_PACHA_Y
    dol = [(s0, 0.95), (0.2, 0.945), (0.36, 0.945), (0.5, 0.97)]
    lewa = [(s0, 0.95), (s0, 1.62), (0.05, 1.73), (sV, yg)]
    gora = [(sV, yg), (0.2, yg - 0.005), (0.28, yg - 0.035), (sR, yg - 0.085)]
    prawa = [(0.5, 0.97), (0.5, 1.2)] + KN.elipsa_sy((0.5, ypa + 0.18), 0.165, 0.18, 270, 180, 7) + [(sR, yg - 0.085)]

    def ton_krem(s, y, u, v, rola):
        if rola == "wew":
            return "bc"
        if rola == "rant":
            return "bd"
        a = abs(((s + 1.0) % 2.0) - 1.0)
        return "b" if 0.36 < a < 0.64 or y < 1.06 else "bj"      # boki i sam dół w cieniu (dwa tony z ikony)
    lp = KN.plat(S, T, dol, gora, lewa, prawa, 0.0, _grub_przod, ton_krem, nu=12, nv=10, subsurf=0, bez_decymacji=True)
    cz += [lp, KN.lustro_siatki(lp)]
    sP = 0.665
    dol = [(0.5, 0.97), (0.7, 0.945), (1.0, 0.935), (1.3, 0.945), (1.5, 0.97)]
    gora = [(sP, 1.8), (0.85, 1.765), (1.0, 1.75), (1.15, 1.765), (2 - sP, 1.8)]
    lewa = [(0.5, 0.97), (0.5, 1.2)] + KN.elipsa_sy((0.5, ypa + 0.18), 0.165, 0.18, 270, 360, 7) + [(sP, 1.8)]
    prawa = [(1.5, 0.97), (1.5, 1.2)] + KN.elipsa_sy((1.5, ypa + 0.18), 0.165, 0.18, 270, 180, 7) + [(2 - sP, 1.8)]
    cz.append(KN.plat(S, T, dol, gora, lewa, prawa, 0.0, 0.06, ton_krem, nu=17, nv=7, subsurf=0, bez_decymacji=True))
    # ZŁOTE OBRAMOWANIE: szeroki pas dołem ze szpicem pośrodku, dekolt, wycięcia pach i dwie linie schodzące do lwa
    G = 0.080
    zl = [{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.35], "ton": "zd"}]
    for tyl in (False, True):
        pk = [(-0.50, 1.055), (-0.36, 1.045), (-0.18, 1.01), (0.0, 0.965), (0.18, 1.01), (0.36, 1.045), (0.50, 1.055)]
        if tyl:
            pk = [(s + 1.0, y) for s, y in pk]
        cz.append(KN.sciezka(S, T, pk, G + 0.004, 0.070, "z", segm=8, ile=13, konce=("szpic", "szpic"), plaska=0.72, szer=(0, 1, 0), tony=zl))
    wal = KN.sciezka(S, T, [(0.012, 1.60), (0.045, 1.68), (0.085, 1.745), (0.14, 1.78), (0.22, 1.775), (0.30, 1.735)],
                     G, 0.055, "z", segm=7, ile=9, konce=("szpic", "szpic"), tony=zl)
    cz += [wal, lustro(wal)]
    pacha = KN.sciezka(S, T, [(0.325, 1.70)] + [(a, b) for a, b in KN.elipsa_sy((0.5, ypa + 0.18), 0.185, 0.20, 180, 255, 5)],
                       0.060, 0.040, "z", segm=6, ile=8, konce=("szpic", "szpic"), tony=zl)
    cz += [pacha, lustro(pacha)]
    linia = KN.sciezka(S, T, [(0.455, 1.36), (0.34, 1.27), (0.22, 1.22), (0.12, 1.21)], G, 0.033, "z", segm=6, ile=7, konce=("szpic", "szpic"), tony=zl)
    cz += [linia, lustro(linia)]
    # MEDALION: duża głowa lwa z grzywą w dwóch warstwach i serce w pysku
    R, Y = 0.262, 1.385
    zm = float(T.punkt(0.0, Y, 0.070)[2])
    tyl_g = _grzywa_lwa(S, R, 13, 1.78, 1.55, 1.72, 0.40, 0.20, (("zc", "zc", "zd"), ("zc", "zd", "z")), z0=0.06, rnd=rnd)
    prz_g = _grzywa_lwa(S, R, 12, 1.50, 1.36, 1.48, 0.36, 0.22, (("zc", "zo", "zj"), ("zc", "z", "zj")), z0=0.20, faza=0.5, rnd=rnd)
    cz += W.glowa_zwierza(S, (0.0, Y, zm), R, grzywa=lambda p: tyl_g(p) + prz_g(p), kly=True, drobny=True)
    ys_, zs = Y - 0.96 * R, zm + 0.86 * R
    cz += W.serce("Swiec_Serce", (0.0, ys_, zs), 0.142, ramka=None)
    cz += W.odchudz(W.serce(S, (0.0, ys_ - 0.003, zs - 0.045), 0.166, ton="rc", ramka=None, gl=0.42), 0.8)
    # NARAMIENNIKI: złote lwie łapy — pięć palców dookoła (przód, bok, tył; siatka obrócona o 180° pasuje na prawą stronę),
    # ciemne bruzdy między nimi, złoty mankiet od spodu i kołnierz z białego futra przy szyi
    lp_ = [(0.545, 1.715, 0), (0.80, 1.805, 0), (1.02, 1.815, 0), (1.20, 1.76, 0), (1.31, 1.68, 0)]
    cz.append(loft(SN, lp_, [0.39, 0.46, 0.46, 0.39, 0.20], [0.250, 0.268, 0.278, 0.225, 0.11], "z", n=2.5, segm=16, szer=(0, 0, 1),
                   konce=("szpic", "kopula"), kopula=0.6, ile=7, bez_decymacji=True,
                   tony=[{"ny": [0.45, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.6], "ton": "zc"}]))
    for a in (74, 37, 0, -37, -74):
        k = math.radians(a)
        cz.append(kula(SN, (1.03 + 0.345 * math.cos(k), 1.735, 0.385 * math.sin(k)), 0.158, "z", skala=(1.0, 1.25, 1.0), segm=9, n=6,
                       bez_decymacji=True, tony=[{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.6], "ton": "zd"}]))
    for a in (55, 18.5, -18.5, -55):
        k = math.radians(a)
        c, s = math.cos(k), math.sin(k)
        cz.append(loft(SN, [(1.03 + q * c, y, q * 1.12 * s) for q, y in ((0.20, 1.965), (0.34, 1.905), (0.428, 1.825), (0.454, 1.72), (0.42, 1.58))],
                       [0.014, 0.026, 0.030, 0.030, 0.026], [0.014, 0.026, 0.030, 0.030, 0.026], "zc", segm=5, konce=("szpic", "szpic"),
                       bez_decymacji=True))
    ob = [(0.96 + 0.42 * math.cos(2 * math.pi * i / 14), 1.565, 0.42 * math.sin(2 * math.pi * i / 14)) for i in range(15)]
    cz.append(loft(SN, ob, 0.055, 0.050, "z", segm=6, szer=(0, 1, 0), konce=("otwarty", "otwarty"), bez_decymacji=True, tony=zl))
    cz.append(KS.futro(SN, (0.70, 1.775, 0.0), "x", 0.235, 0.385, 0.140, lob=0.46, ile=8, segm=28, prz=7, rnd=rnd))
    # PELERYNA karmin, dwa człony, skrajne fałdy jaśniejsze (brzegi z ikony)
    PL = SZ.Plaszcz(SP, SD, ton="r", jasny="rj", rant=None, dol=0.47, ile=7, kat=50.0, gora=(0.82, 0.69),
                    spod=(1.14, 0.96), fala=0.05, grub=(0.052, 0.095),
                    naprzemian=("rj", "r", "rd", "r", "rd", "r", "rj"))
    cz += PL.czesci()
    zw = SZ.zwoj_kaptura(S, "rd", "r", y=1.78, z=-0.70, pol=0.56, r=(0.11, 0.10))
    zw.update(bez_decymacji=True, segm=8, konce=["szpic", "szpic"])
    cz.append(zw)
    for x in (-0.62, 0.62):                                     # złote guzy spinające pelerynę na plecach
        cz.append(kula(S, (x, 1.75, -0.79), 0.10, "z", skala=(1.0, 1.0, 0.7), segm=9, n=5, bez_decymacji=True,
                       tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    siatki = {S: _s("UpperTorso", 9000), "Swiec_Serce": _s("UpperTorso", 300, neon=PAL["sr"]),
              SN: _s("LeftUpperArm", 3000, para="y180")}
    siatki.update(PL.siatki(budzet=(520, 700), bieg=(2.5, 4.0), odchyl=(6.0, 8.0)))
    return _rzecz("lionheart_zbroja", "klata", "Królewska Lwia Zbroja", "Royal Lion Plate", siatki, cz,
                  zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA,
                  przechodzi=list(SZ.RAMIE_PRZECHODZI) + ["^Ogon"],
                  efekty=_ef("lionheart_zbroja", "Królewska Lwia Zbroja", {"Efekt_Iskry": (0.0, 1.18, 1.0)},
                             {"Swiec_Serce": {"neon": PAL["sr"], "puls": 0.7}}, "aura,puls"))


# =========================================================================== RĘKAWICE
def rekawice():
    """Duża złota łapa: dłoń szersza od łapy kota, cztery palce z ciemnymi bruzdami, serce na wierzchu i pełny futrzany mankiet.
    Obie dłonie dostają tę samą siatkę (para „x”), dlatego łapa jest symetryczna — bez kciuka po jednej stronie."""
    S = "Rekawica"
    rnd = random.Random(3)
    X = RX + 0.02
    zt = [{"ny": [0.40, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.5], "ton": "zd"}]
    cz = [loft(S, [(X, 1.12, 0), (X, 1.00, 0), (X, 0.86, 0.01), (X, 0.73, 0.01), (X, 0.62, 0.0)],
               [0.26, 0.295, 0.335, 0.335, 0.27], [0.26, 0.29, 0.325, 0.320, 0.25], "z", n=2.7, segm=20, konce=("szpic", "kopula"),
               kopula=0.45, ile=8, bez_decymacji=True, tony=zt)]
    for dx, y, z, r, sy in ((-0.118, 0.655, 0.215, 0.134, 1.28), (0.118, 0.655, 0.215, 0.134, 1.28), (-0.300, 0.720, 0.120, 0.122, 1.28),
                            (0.300, 0.720, 0.120, 0.122, 1.28)):
        cz.append(kula(S, (X + dx, y, z), r, "z", skala=(0.98, sy, 1.05), segm=10, n=7, bez_decymacji=True,
                       tony=[{"ny": [0.25, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.6], "ton": "zd"}]))
    for pts in ([(0.0, 0.79, 0.335), (0.0, 0.70, 0.328), (0.0, 0.60, 0.300), (0.0, 0.52, 0.20)],
                [(0.222, 0.86, 0.290), (0.226, 0.75, 0.275), (0.226, 0.65, 0.240), (0.222, 0.57, 0.15)],
                [(-0.222, 0.86, 0.290), (-0.226, 0.75, 0.275), (-0.226, 0.65, 0.240), (-0.222, 0.57, 0.15)]):     # bruzdy między palcami
        cz.append(loft(S, [(X + a, b, c) for a, b, c in pts], [0.012, 0.024, 0.024, 0.016], [0.014, 0.028, 0.028, 0.016], "zc", segm=5,
                       konce=("szpic", "szpic"), ile=6, bez_decymacji=True))
    cz += W.serce(S, (X, 0.895, 0.328), 0.112, ramka="zc", ramka_jasny="zc")
    cz += W.blysk_serca(S, (X, 0.895, 0.328), 0.112)
    cz.append(KS.futro(S, (X, 1.135, 0.0), "y", 0.262, 0.262, 0.130, lob=0.46, ile=8, segm=32, prz=8, rnd=rnd))
    return _rzecz("lionheart_rekawice", "rekawice", "Rękawice Złotych Pazurów", "Golden Claw Gauntlets",
                  {S: _s("LeftHand", 5000, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA,
                  efekty=_ef("lionheart_rekawice", "Rękawice Złotych Pazurów", {}))


# =========================================================================== PAS
def pas():
    S = "Pas"
    P_ = SZ.Pas(S, "r", "rd")
    A, B, N, CZ, y0, y1 = P_.A + 0.012, P_.B + 0.012, 4.6, P_.CZ, 0.650, 0.905
    # pas z rantem u góry i dołu; wierzch wpuszczony i ciemny (z góry widać obręcz, nie pudełko)
    cz = [KS.obrecz_pasa(S, A, B, CZ, N, [(0.16, y0 + 0.035, "rc"), (0.10, y0 + 0.035, "rd"), (0.075, y0, "rd"), (0.012, y0 + 0.004, "rd"),
                                          (-0.010, y0 + 0.045, "rc"), (0.010, y0 + 0.055, "r"),
                                          (0.004, (y0 + y1) / 2, "r"), (0.012, y1 - 0.066, "rc"), (-0.006, y1 - 0.056, "rj"),
                                          (-0.012, y1 - 0.024, "rj"), (0.014, y1, "rj"), (0.085, y1, "rd"), (0.115, y1 - 0.055, "rd"),
                                          (0.30, y1 - 0.060, "rd")], segm=32)]
    zf, yk = CZ + B, 0.752
    # KLAMRA: duży złoty medalion z rantem, ciemne pole i lew w dwóch warstwach grzywy
    cz.append(kula(S, (0.0, yk, zf - 0.01), 0.228, "zd", skala=(1.0, 1.0, 0.34), segm=16, n=5, bez_decymacji=True))
    pts = [(0.214 * math.cos(2 * math.pi * i / 18), yk + 0.214 * math.sin(2 * math.pi * i / 18), zf + 0.040) for i in range(19)]
    cz.append(loft(S, pts, 0.036, 0.040, "z", segm=6, szer=(0, 0, 1), konce=("otwarty", "otwarty"), bez_decymacji=True,
                   tony=[{"ny": [0.25, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.5], "ton": "zd"}]))
    R = 0.118
    gr = _grzywa_lwa(S, R, 11, 1.50, 1.42, 1.50, 0.42, 0.22, (("zc", "z", "zj"), ("zc", "zo", "z")), z0=0.12)
    cz += W.glowa_zwierza(S, (0.0, yk + 0.012, zf + 0.062), R, siersc=("z", "zj", "zd"), pysk=("zj", "zj"), oczy=None, nos="zc",
                          grzywa=gr, plaskosc=0.95, drobny=True)
    for sx in (-1, 1):                                          # oczy lwa na klamrze: same ciemne kreski
        p = lambda u, v, w: (u * R, yk + 0.012 + v * R, zf + 0.062 + w * R * 0.95)                                          # noqa: E731
        cz.append(loft(S, [p(sx * 0.18, 0.02, 0.74), p(sx * 0.40, 0.10, 0.71), p(sx * 0.64, 0.22, 0.58)], [R * 0.05, R * 0.10, R * 0.03],
                       R * 0.06, "zc", segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True))
    for zn in (1, -1):                                          # chwosty: pętla przez pas, złoty węzeł, karminowy dzwon
        x = zn * 0.50
        z = P_.punkt(x, wys=0.0)[2] + 0.012
        cz.append(loft(S, [(x, 0.925, z - 0.05), (x, 0.90, z + 0.035), (x, 0.78, z + 0.045), (x, 0.655, z + 0.05)], 0.050, 0.038, "r", segm=7,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [20, 160], "ton": "rj"}]))
        cz.append(kula(S, (x, 0.622, z + 0.055), 0.078, "z", skala=(1.0, 0.72, 1.0), segm=9, n=5, bez_decymacji=True,
                       tony=[{"ny": [0.2, 1.0], "ton": "zj"}]))
        for dx, dl, t, w in ((-0.062, 0.0, "rd", 0.055), (0.062, 0.0, "rd", 0.055), (0.0, 0.015, "r", 0.066)):        # trzy fałdy dzwonu
            cz.append(loft(S, [(x + dx * 0.25, 0.600, z + 0.055), (x + dx * 0.85, 0.50, z + 0.070), (x + dx * 1.35, 0.385 - dl, z + 0.080)],
                           [w * 0.6, w, w * 1.12], [0.040, 0.058, 0.064], t, segm=7, konce=("szpic", "plaski"), bez_decymacji=True,
                           tony=[{"kat": [60, 120], "ton": "rj" if t == "r" else "r"}]))
    return _rzecz("lionheart_pas", "pas", "Pas Lwiego Stada", "Pride Belt", {S: _s("LowerTorso", 5000)}, cz,
                  okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI,
                  efekty=_ef("lionheart_pas", "Pas Lwiego Stada", {}))


# =========================================================================== BUTY
def buty():
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(4)
    cz = SZ.cholewa(SG, "z", "zj", "zc", gora=0.48)
    cz += W.puch(SG, lambda u: (BX + 0.268 * math.cos(2 * math.pi * u), 0.485, 0.268 * math.sin(2 * math.pi * u)),
                 11, 0.105, rnd)
    cz += SZ.stopa(SS, "z", "zj", "zd", rodzaj="but", podeszwa="zc")
    for dx in (-0.185, 0.0, 0.185):                             # kremowe palce łapy z białymi pazurami
        cz.append(kula(SS, (BX + dx, 0.095, 0.70), 0.115, "k", skala=(0.95, 0.90, 1.15), segm=10, n=6,
                       tony=[{"ny": [0.35, 1.0], "ton": "kj"}, {"ny": [-1.0, -0.5], "ton": "kd"}]))
        cz.append(stozek(SS, (BX + dx, 0.10, 0.79), (BX + dx, 0.015, 0.95), 0.05, "wj", srodek=(BX + dx, 0.085, 0.90),
                         segm=6))
    return _rzecz("lionheart_buty", "buty", "Nagolenniki Lwich Łap", "Lion Paw Greaves",
                  {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 1300, para="x")}, cz,
                  zakrywa=SZ.BUTY_ZAKRYWA, efekty=_ef("lionheart_buty", "Nagolenniki Lwich Łap", {}))


def zestaw():
    return {"id": ZESTAW_ID, "nazwa": "Lwie Serce (Lionheart) — legenda Wojownika za Robuxy", "klasa": "wojownik",
            "rzadkosc": "legendary", "bron": "lionheart_bron", "tarcza": "lionheart_tarcza", "arkusz": None,
            "przedmioty": [helm(), klata(), rekawice(), pas(), buty()]}
