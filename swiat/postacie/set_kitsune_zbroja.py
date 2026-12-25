# -*- coding: utf-8 -*-
"""SET KITSUNE — zbroja (kaptur z maską, płaszcz dziewięciu ogonów, rękawiczki, szarfa, buty) Zwiadowcy za Robuxy
(D-333). Status: propozycja, nic w grze. Wierne ikonom assets/processed/SklepPremium/Kitsune*.png. Klata metodą D-251
(płaty klaty_nowe), reszta szablonami zbroje_gladkie_szablony. Budowa i kontrole: set_kitsune.py."""
import math
import random

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import zbroje_gladkie_lustro as ZL_
from swiat.postacie import klaty_nowe as KN
from swiat.postacie import set_lionheart_wspolne as W
from swiat.postacie import set_lionheart_ksztalty as KS
from swiat.postacie import set_kitsune_wspolne as KW
from swiat.postacie import set_kitsune_ksztalty as KK

loft, stozek, kula, lustro = ZG.loft, ZG.stozek, ZG.kula, ZG.lustro
RX, BX = SZ.RX, SZ.BX
PAL = KW.P
tasma = KW.tasma
ZESTAW_ID = "set_kitsune"

ZL = [{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.35], "ton": "zd"}]
BI = [{"ny": [0.35, 1.0], "ton": "wj"}, {"ny": [-1.0, -0.45], "ton": "wd"}]


def _s(kosc, budzet, neon=None, para=None, ruch=None):
    d = {"kosc": kosc, "budzet": budzet}
    for k, v in (("neon", neon), ("para", para), ("ruch", ruch)):
        if v:
            d[k] = v
    return d


def _rzecz(id_, rzecz, nazwa, nazwa_en, siatki, czesci, lustro_z=(), **kw):
    """`lustro_z` — siatki niesymetryczne: po prawej osobna, odbita siatka zamiast kopii lewej (zbroje_gladkie_lustro)."""
    if lustro_z:
        siatki, czesci, kw["efekty"] = ZL_.rozdziel_pary(siatki, czesci, kw.get("efekty"), list(lustro_z))
    return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, PAL, (0, 0, 1, 1), siatki, czesci,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.55, 0.28, 1.0)},
                                {"nazwa": "tyl", "kamera": (-0.6, 0.3, -1.0)}], **kw)


def _ef(id_, nazwa, zaczepy, czesci=None, slowa="aura"):
    return SZ.efekty(id_, nazwa, "Kitsune", "zwiadowca", "legendary", "24C8BC", "F46228", zaczepy, czesci or {}, slowa)


def _dzwonek(S, c, r, przod=(0.0, 0.0, 1.0)):
    """Złoty dzwonek: kula z obrączką, uszkiem i ciemną szparą od przodu / boku `przod`."""
    x, y, z = c
    f = np.array(przod, float)
    f /= np.linalg.norm(f)
    b = np.cross([0.0, 1.0, 0.0], f)
    b /= np.linalg.norm(b)

    def p(u, v, w):
        return tuple(np.round(np.array(c, float) + (b * u + np.array([0, 1.0, 0]) * v + f * w) * r, 4))
    cz = [kula(S, (x, y, z), r, "z", segm=12, n=7, tony=ZL, bez_decymacji=True),
          kula(S, (x, y + r * 0.98, z), r * 0.28, "zd", skala=(1.0, 0.8, 1.0), segm=6, n=4, bez_decymacji=True),
          tasma(S, [p(-0.99, -0.02, 0.0), p(-0.70, -0.02, 0.72), p(0, -0.02, 1.01), p(0.70, -0.02, 0.72), p(0.99, -0.02, 0.0)],
                r * 0.10, "zj", segm=5),
          tasma(S, [p(-0.50, -0.45, 0.76), p(0, -0.52, 0.86), p(0.50, -0.45, 0.76)], r * 0.11, "tc", segm=5),
          kula(S, p(0, -0.50, 0.80), r * 0.19, "tc", segm=6, n=4, bez_decymacji=True)]
    return cz


# =========================================================================== KAPTUR Z LISIĄ MASKĄ
def _ucho(S, sx):
    """Wysokie ucho lisa: biała muszla z czerwonym końcem i koralowym środkiem. Zastępuje ucho kota (gra je chowa);
    końcówka idzie na zewnątrz, żeby minąć aureolę półboga (promień 0,7, y od 4,12)."""
    os_ = [(sx * 0.69, 3.24, -0.15), (sx * 0.80, 3.76, -0.15), (sx * 0.99, 4.24, -0.16), (sx * 1.17, 4.70, -0.19)]
    cz = [loft(S, os_, [0.49, 0.45, 0.28, 0.015], [0.33, 0.33, 0.21, 0.015], "w", n=2.5, segm=12, szer=(1, 0, 0),
               konce=("szpic", "szpic"), ile=10, bez_decymacji=True,
               tony=[{"t": [0.74, 1.0], "ton": "o"}, {"kat": [55, 125], "ton": "wj"}])]
    cz.append(loft(S, [(sx * 0.70, 3.50, 0.145), (sx * 0.80, 3.82, 0.165), (sx * 0.955, 4.18, 0.055), (sx * 1.075, 4.47, -0.07)],
                   [0.20, 0.265, 0.165, 0.012], [0.055, 0.060, 0.045, 0.012], "u", n=2.0, segm=8, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), ile=8, bez_decymacji=True,
                   tony=[{"t": [0.0, 0.28], "ton": "ud"}, {"t": [0.78, 1.0], "ton": "o"}]))
    return cz


def _maska(S, c, r, kier=(0.42, 0.10, 1.0), przech=-14.0):
    """Mała maska kitsune (biała lisia twarz z czerwonymi znakami i przymkniętymi oczami) na boku kaptura."""
    N = np.array(kier, float)
    N /= np.linalg.norm(N)
    X = np.cross([0.0, 1.0, 0.0], N)
    X /= np.linalg.norm(X)
    Y = np.cross(N, X)
    k = math.radians(przech)
    X, Y = X * math.cos(k) + Y * math.sin(k), -X * math.sin(k) + Y * math.cos(k)

    def p(u, v, w):
        return tuple(np.round(np.array(c, float) + (X * u + Y * v + N * w) * r, 4))
    sz = tuple(X)
    cz = [loft(S, [p(0, -0.96, 0.22), p(0, -0.55, 0.22), p(0, -0.05, 0.10), p(0, 0.42, 0.05), p(0, 0.78, 0.0)],
               [r * 0.12, r * 0.62, r * 1.00, r * 0.92, r * 0.45], [r * 0.10, r * 0.34, r * 0.44, r * 0.38, r * 0.16],
               "w", n=2.2, segm=14, szer=sz, konce=("kopula", "szpic"), kopula=0.6, ile=8, bez_decymacji=True, tony=BI)]
    for sx in (-1, 1):
        cz.append(loft(S, [p(sx * 0.52, 0.45, 0.04), p(sx * 0.72, 0.92, 0.04), p(sx * 0.88, 1.38, 0.0)],
                       [r * 0.36, r * 0.24, r * 0.015], [r * 0.17, r * 0.13, r * 0.015], "w", segm=10, szer=sz,
                       konce=("szpic", "szpic"), ile=6, bez_decymacji=True))
        cz.append(loft(S, [p(sx * 0.57, 0.60, 0.19), p(sx * 0.71, 0.92, 0.16), p(sx * 0.82, 1.18, 0.08)],
                       [r * 0.17, r * 0.12, r * 0.012], r * 0.045, "k", segm=7, szer=sz, konce=("szpic", "szpic"),
                       ile=5, bez_decymacji=True))
        cz.append(tasma(S, [p(sx * 0.20, 0.02, 0.53), p(sx * 0.42, -0.07, 0.52), p(sx * 0.66, 0.12, 0.42)], r * 0.058,
                        "tc", segm=5))                                                  # przymknięte oko
        cz.append(tasma(S, [p(sx * 0.20, 0.20, 0.52), p(sx * 0.45, 0.30, 0.49), p(sx * 0.80, 0.38, 0.30)], r * 0.065,
                        "k", segm=5))
        cz.append(tasma(S, [p(sx * 0.50, -0.30, 0.46), p(sx * 0.82, -0.20, 0.30)], r * 0.050, "k", segm=5))
        cz.append(tasma(S, [p(sx * 0.42, -0.50, 0.44), p(sx * 0.68, -0.46, 0.28)], r * 0.042, "k", segm=5))
    cz.append(loft(S, [p(0, 0.74, 0.20), p(0, 0.48, 0.45), p(0, 0.20, 0.54)], [r * 0.02, r * 0.14, r * 0.035], r * 0.05,
                   "k", segm=8, szer=sz, konce=("szpic", "szpic"), ile=7, bez_decymacji=True))     # znak na czole
    cz.append(loft(S, [p(0, -0.25, 0.42), p(0, -0.40, 0.66), p(0, -0.52, 0.86)], [r * 0.42, r * 0.26, r * 0.10],
                   [r * 0.24, r * 0.18, r * 0.09], "w", segm=12, szer=sz, konce=("szpic", "kopula"), ile=5,
                   bez_decymacji=True, tony=BI))                                                   # pyszczek
    cz.append(kula(S, p(0, -0.47, 0.95), r * 0.11, "tc", skala=(1.2, 0.85, 1.0), segm=8, n=5, bez_decymacji=True))
    cz.append(tasma(S, [p(-0.24, -0.68, 0.66), p(0, -0.62, 0.80), p(0.24, -0.68, 0.66)], r * 0.038, "tc", segm=5))
    return cz


def helm():
    S = "Helm"
    cz = []
    # --- kaptur: jedna miękka siatka (rant, lawendowe wnętrze, fałdy, czub ku tyłowi)
    cz += KK.kaptur(S, segm=50)
    for sx in (-1, 1):
        cz += _ucho(S, sx)
    # --- maska na lewej skroni kota, czerwony sznur z kokardką i dwa dzwonki
    mc = (1.00, 3.34, 0.93)                                      # wyżej i bardziej z boku: nie zasłania oka kota
    cz += _maska(S, mc, 0.37, kier=(0.62, 0.12, 1.0))
    wz = (1.17, 2.80, 1.02)
    cz.append(tasma(S, [(1.06, 3.02, 0.99), (1.14, 2.90, 1.02), wz], 0.035, "k"))
    cz.append(kula(S, wz, 0.075, "k", segm=8, n=5, bez_decymacji=True))
    for sx in (-1, 1):
        cz.append(tasma(S, [wz, (wz[0] + sx * 0.17, wz[1] + 0.07, wz[2]), (wz[0] + sx * 0.20, wz[1] - 0.07, wz[2]), wz],
                        0.033, "k", ile=11))
    for dx, dy, dz in ((-0.07, -0.38, 0.02), (0.14, -0.22, 0.0)):
        cz.append(tasma(S, [wz, (wz[0] + dx * 0.6, wz[1] + dy * 0.6, wz[2] + 0.02), (wz[0] + dx, wz[1] + dy, wz[2] + dz)],
                        0.028, "k"))
        cz += _dzwonek(S, (wz[0] + dx, wz[1] + dy - 0.11, wz[2] + dz), 0.115, przod=(0.3, 0.0, 1.0))
    # --- kokarda ze sznura pod brodą: dwie pętle, węzeł, dwa końce z chwostami
    wb = (0.0, 1.82, 0.98)
    for sx in (-1, 1):
        cz.append(tasma(S, [(sx * 0.42, 1.83, 0.86), (sx * 0.20, 1.83, 0.95), wb], 0.045, "k"))
        cz.append(tasma(S, [wb, (sx * 0.22, 1.93, 1.02), (sx * 0.38, 1.84, 1.02), (sx * 0.25, 1.72, 1.01), wb], 0.040, "k",
                        ile=13, tony=[{"ny": [0.3, 1.0], "ton": "kj"}]))
        konc = (sx * 0.20, 1.50, 1.02)
        cz.append(tasma(S, [wb, (sx * 0.09, 1.67, 1.04), konc], 0.036, "k"))
        cz.append(kula(S, konc, 0.062, "z", segm=8, n=5, tony=ZL, bez_decymacji=True))
        cz.append(loft(S, [(konc[0], 1.46, konc[2]), (konc[0] + sx * 0.04, 1.27, konc[2])], [0.045, 0.095], [0.04, 0.07], "k",
                       segm=8, konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.0, 1.0], "ton": "kj"}]))
    cz.append(kula(S, wb, 0.085, "kj", skala=(1.0, 1.0, 0.75), segm=10, n=6, bez_decymacji=True))
    return _rzecz("kitsune_helm", "helm", "Kaptur z Lisią Maską", "Fox Mask Hood", {S: _s("Head", 8300)}, cz,
                  # uszy kota każdej rasy chowają się w lisich uszach kaptura (osłony goblina i elfów sterczały jak
                  # skrzydła), rogi demona pod materiałem (wystawały same czubki)
                  zakrywa=["LeftEar", "RightEar"], okrywa=SZ.GLOWA_OKRYWA,
                  ukrywa=ZG.WLOSY_HELMU + ("^Warkocz", "^Rog"), przechodzi=SZ.TWARZ_PRZECHODZI,
                  efekty=_ef("kitsune_helm", "Kaptur z Lisią Maską", {"Efekt_Iskry": (0.0, 3.9, 0.0)}))


# =========================================================================== PŁASZCZ DZIEWIĘCIU OGONÓW
def _grub_przod(s, y, u, v):
    return 0.080 - 0.022 * np.clip((np.abs(s) - 0.3) / 0.2, 0.0, 1.0)


def _ogony():
    """Wachlarz dziewięciu ogonów za plecami: środkowy (5 — z dwoma sąsiadami) i dwie boczne wiązki po trzy, każda
    z własnym kołysaniem. Kąt od pionu; bliżej głowy ogony odchylają się do tyłu (kaptur sięga z −1,06)."""
    cz = []
    #        kąt, długość, grubość, z_tył
    plan = ((0, 2.46, 0.33, -1.86), (27, 2.38, 0.31, -1.72), (54, 2.20, 0.31, -1.52), (82, 2.02, 0.30, -1.40),
            (110, 1.74, 0.27, -1.40))
    for i, (k, dl, gr, zt) in enumerate(plan):
        for sx in ((1,) if k == 0 else (1, -1)):
            S = "Ogony" if i < 2 else ("Ogony_L" if sx > 0 else "Ogony_P")
            a = math.radians(k)
            s, c = sx * math.sin(a), math.cos(a)
            p0 = (sx * 0.16 * math.sin(a), 1.33 + 0.12 * c, -0.74)
            # łuk: nasada wychodzi poziomiej, czubek zawija się ku górze (płomień)
            a1, a2 = math.radians(min(125.0, k * 1.18 + 6 * (k > 0))), math.radians(max(0.0, k - 12))
            pa = (p0[0] + sx * math.sin(a1) * dl * 0.42, p0[1] + math.cos(a1) * dl * 0.42, zt - 0.02)
            p1 = (sx * math.sin(a) * dl, p0[1] + math.cos(a) * dl * 0.98 + (0.16 if k > 40 else 0.0), zt - 0.04 * (i % 2))
            pb = (p1[0] - sx * math.sin(a2) * dl * 0.34, p1[1] - math.cos(a2) * dl * 0.34, zt - 0.06)
            cz.append(KW.ogon(S, p0, pa, pb, p1, gr, granica=0.64, zab=0.075, faza=i))
    return cz


def klata():
    S, SR, SB, SD = "Klata", "Rekaw", "Mankiet", "Dol"
    T = KN.T_FL
    cz = []
    ys = [0.96, 1.1, 1.5, 1.78]
    cz.append(loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys],
                   [T.przekroj(y)[1] - 0.012 for y in ys], "rd", n=3.4, segm=20, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"ny": [0.6, 1.0], "ton": "rc"}]))
    s0, sV, sR, yg, ypa = 0.004, 0.115, 0.335, 1.825, KN.FL_PACHA_Y
    dol = [(s0, 0.95), (0.2, 0.945), (0.36, 0.945), (0.5, 0.97)]
    lewa = [(s0, 0.95), (s0, 1.62), (0.05, 1.73), (sV, yg)]
    gora = [(sV, yg), (0.2, yg - 0.005), (0.28, yg - 0.035), (sR, yg - 0.085)]
    prawa = [(0.5, 0.97), (0.5, 1.2)] + KN.elipsa_sy((0.5, ypa + 0.18), 0.165, 0.18, 270, 180, 7) + [(sR, yg - 0.085)]

    def ton(s, y, u, v, rola):
        if rola == "wew":
            return "rc"
        if rola == "rant":
            return "rd"
        a = abs(((s + 1.0) % 2.0) - 1.0)
        return "rd" if 0.36 < a < 0.64 else ("rj" if y > 1.45 and (a < 0.3 or a > 0.7) else "r")
    lp = KN.plat(S, T, dol, gora, lewa, prawa, 0.0, _grub_przod, ton, nu=10, nv=8, subsurf=0, bez_decymacji=True)
    cz += [lp, KN.lustro_siatki(lp)]
    sP = 0.665
    dol = [(0.5, 0.97), (0.7, 0.945), (1.0, 0.935), (1.3, 0.945), (1.5, 0.97)]
    gora = [(sP, 1.8), (0.85, 1.765), (1.0, 1.75), (1.15, 1.765), (2 - sP, 1.8)]
    lewa = [(0.5, 0.97), (0.5, 1.2)] + KN.elipsa_sy((0.5, ypa + 0.18), 0.165, 0.18, 270, 360, 7) + [(sP, 1.8)]
    prawa = [(1.5, 0.97), (1.5, 1.2)] + KN.elipsa_sy((1.5, ypa + 0.18), 0.165, 0.18, 270, 180, 7) + [(2 - sP, 1.8)]
    cz.append(KN.plat(S, T, dol, gora, lewa, prawa, 0.0, 0.06, ton, nu=13, nv=6, subsurf=0, bez_decymacji=True))
    # KOŁNIERZ: biała wkładka, dwie zachodzące klapy (lewa na prawą) z podwójną lamówką biel + złoto
    for poly, h, r in (([(-0.19, 1.80), (-0.12, 1.66), (-0.04, 1.50), (0.02, 1.38)], 0.072, 0.075),
                       ([(0.19, 1.80), (0.12, 1.66), (0.02, 1.49), (-0.08, 1.33), (-0.19, 1.17), (-0.27, 1.02)], 0.090, 0.082)):
        cz.append(KN.sciezka(S, T, poly, h, r, "w", segm=6, ile=12, plaska=0.6, szer=(1, 0, 0), konce=("szpic", "szpic"),
                             tony=BI))
        zew = [(s + math.copysign(0.052, poly[0][0]), y - 0.012) for s, y in poly]
        cz.append(KN.sciezka(S, T, zew, h + 0.012, 0.040, "z", segm=5, ile=12, konce=("szpic", "szpic"), tony=ZL))
    for sx in (-1, 1):                                          # wycięcia pach w złocie
        pacha = KN.sciezka(S, T, [(0.325, 1.70)] + list(KN.elipsa_sy((0.5, ypa + 0.18), 0.185, 0.20, 180, 255, 5)),
                           0.062, 0.040, "z", segm=6, ile=8, konce=("szpic", "szpic"), tony=ZL)
        cz.append(pacha if sx > 0 else lustro(pacha))
    # obi (czarne z czerwonym pasem) u dołu klaty
    ao, bo = T.przekroj(1.07)[0] + 0.126, T.przekroj(1.07)[1] + 0.130
    obi = KS.obrecz_pasa(S, ao, bo, 0.0, 3.6, [(0.13, 0.940, "kd"), (0.045, 0.945, "kd"), (0.035, 1.000, "tc"),
                                               (0.0, 1.030, "t"), (0.0, 1.065, "tj"), (0.008, 1.095, "tj"),
                                               (0.0, 1.110, "t"), (0.045, 1.155, "t"), (0.13, 1.165, "t")], segm=28)
    # obręcz pusta w środku: zamiast denek ścianka od strony tułowia
    obi["f"] = obi["f"][:-2] + [[j, (j + 1) % 28, 8 * 28 + (j + 1) % 28, 8 * 28 + j] for j in range(28)]
    obi["t"] = obi["t"][:-2] + ["t"] * 28
    cz.append(obi)
    cz.append(SZ.zwoj_kaptura(S, "w", "wj", y=1.80, z=-0.66, pol=0.50, r=(0.11, 0.09)))
    cz[-1].update(segm=8, konce=["szpic", "szpic"])
    # RĘKAWY: ramię i rozszerzony mankiet na przedramieniu ze złotym brzegiem (lewy; prawy = lustro)
    cz.append(loft(SR, [(0.56, 1.80, 0), (0.74, 1.78, 0), (0.86, 1.62, 0), (0.88, 1.38, 0)], [0.24, 0.32, 0.335, 0.34],
                   [0.29, 0.33, 0.34, 0.34], "r", n=3.6, segm=20, konce=("kopula", "plaski"), kopula=0.5, ile=9,
                   bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": "rj"}, {"ny": [-1.0, -0.6], "ton": "rd"}]))
    cz.append(loft(SR, [(0.62, 1.885, 0), (0.86, 1.875, 0), (1.08, 1.77, 0)], 0.035, 0.30, "z", n=2.4, segm=12, szer=(0, 1, 0),
                   konce=("szpic", "szpic"), ile=7, bez_decymacji=True, tony=ZL))      # złota lamówka barku
    # mankiet krótszy i węższy niż w pierwszej rundzie: nie nachodzi na futro rękawiczki ani na głowę lisa przy łuku
    cz.append(loft(SB, [(0.875, 1.47, 0), (0.88, 1.36, 0), (0.885, 1.27, -0.01), (0.89, 1.175, -0.02)],
                   [0.31, 0.320, 0.342, 0.372], [0.315, 0.330, 0.352, 0.385], "r", n=3.2, segm=22, konce=("plaski", "plaski"),
                   ile=8, bez_decymacji=True,
                   tony=[{"y": [1.08, 1.245], "ton": "z"}, {"ny": [-1.0, -0.6], "ton": "rc"}, {"ny": [0.5, 1.0], "ton": "rj"}]))
    ob = [(0.89 + 0.368 * math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)), 1.188,
           -0.02 + 0.382 * math.copysign(abs(math.sin(a)) ** 0.62, math.sin(a)))
          for a in (2 * math.pi * i / 20 for i in range(21))]
    cz.append(loft(SB, ob, 0.034, 0.034, "zj", segm=5, konce=("otwarty", "otwarty"), bez_decymacji=True, tony=ZL))
    for zn in (1, -1):                                          # złoty zawijas na mankiecie
        z = -0.01 + zn * 0.350
        cz.append(tasma(SB, [(0.70, 1.27, z), (0.79, 1.38, z - zn * 0.020), (0.94, 1.39, z - zn * 0.020),
                             (0.98, 1.31, z - zn * 0.004), (0.90, 1.30, z)], 0.022, "z", segm=4))
    # DÓŁ KIMONA: poły na biodrach ze złotym brzegiem i białą listwą z przodu
    cz += SZ.dol_szaty(SD, "r", "rj", "z", "rc", dol=0.452, rozchyl=0.06, pas_przod="w")
    for sx in (-1, 1):
        x = sx * 0.19
        cz.append(tasma(SD, [(x, 0.90, 0.70), (x * 1.05, 0.70, 0.710), (x * 1.18, 0.465, 0.765)], 0.036, "z", segm=6, tony=ZL))
        cz.append(tasma(SD, [(sx * 0.66, 0.68, 0.70), (sx * 0.52, 0.60, 0.735), (sx * 0.62, 0.555, 0.750),
                             (sx * 0.70, 0.595, 0.735)], 0.024, "z", segm=4))
    # OGONY
    cz += _ogony()
    korzen = (0.0, 1.45, -0.74)
    cz.append(kula(S, (0.0, 1.38, -0.80), 0.30, "w", skala=(1.25, 1.0, 0.55), segm=12, n=7, tony=BI, bez_decymacji=True))
    siatki = {S: _s("UpperTorso", 9000), SR: _s("LeftUpperArm", 1500, para="x"), SB: _s("LeftLowerArm", 1800, para="x"),
              SD: _s("LowerTorso", 2000),
              "Ogony": _s("UpperTorso", 1800, ruch=ZG.ruch(korzen, (1, 0, 0), kat=2.0, okres=3.0, bieg_kat=4.0,
                                                           bieg_okres=0.6, odchyl=5.0)),
              "Ogony_L": _s("UpperTorso", 2200, ruch=ZG.ruch(korzen, (0, 0, 1), kat=3.0, okres=2.6, faza=0.0,
                                                             bieg_kat=5.0, bieg_okres=0.6)),
              "Ogony_P": _s("UpperTorso", 2200, ruch=ZG.ruch(korzen, (0, 0, 1), kat=3.0, okres=2.6, faza=0.5,
                                                             bieg_kat=5.0, bieg_okres=0.6))}
    return _rzecz("kitsune_zbroja", "klata", "Płaszcz Dziewięciu Ogonów", "Nine-Tail Cloak", siatki, cz,
                  zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA + ["LeftLowerArm", "RightLowerArm"],
                  okrywa=[],                                    # klocki ramion schowane (zakrywa): bark okrywa sam rękaw przechodzi=list(SZ.RAMIE_PRZECHODZI) + ["^Ogon"],
                  efekty=_ef("kitsune_zbroja", "Płaszcz Dziewięciu Ogonów", {"Efekt_Iskry": (0.0, 2.6, -1.4)}),
                  lustro_z=(SR, SB))


# =========================================================================== RĘKAWICZKI
def rekawice():
    """Pulchne białe lisie łapy (cztery palce, kciuk, ciemnoczerwone pazurki), czerwona owijka na krzyż, a nad nią
    miękkie, nieregularne kępki sierści schodzące na przedramię; dzwonek z boku."""
    S = "Rekawica"
    X = RX + 0.02
    rnd = random.Random(11)
    cz = [loft(S, [(X, 1.05, 0), (X, 0.97, 0.005), (X, 0.87, 0.02), (X, 0.75, 0.040), (X, 0.65, 0.050), (X, 0.575, 0.045)],
               [0.235, 0.250, 0.330, 0.372, 0.345, 0.250], [0.235, 0.250, 0.305, 0.322, 0.295, 0.205], "w", n=2.3, segm=18,
               konce=("szpic", "kopula"), kopula=0.45, ile=8, bez_decymacji=True, tony=BI)]
    #       dx, y, z, promień — środkowe palce dłuższe, skrajne wyżej
    for dx, y, z, r in ((-0.103, 0.575, 0.225, 0.128), (0.103, 0.575, 0.225, 0.128), (-0.290, 0.640, 0.140, 0.122),
                        (0.290, 0.640, 0.140, 0.122)):
        cz.append(kula(S, (X + dx, y, z), r, "w", skala=(0.92, 1.42, 1.06), segm=10, n=6, bez_decymacji=True, tony=BI))
        yk, zk = y - r * 1.18, z + r * 0.62
        cz.append(loft(S, [(X + dx, yk + 0.035, zk - 0.015), (X + dx * 1.02, yk - 0.022, zk + 0.045),
                           (X + dx * 1.03, yk - 0.036, zk + 0.090)], [0.038, 0.032, 0.007], [0.036, 0.030, 0.007], "rc",
                       segm=6, konce=("szpic", "szpic"), ile=4, bez_decymacji=True))
    # kciuk po wewnętrznej, wyżej
    cz.append(loft(S, [(X - 0.23, 0.90, 0.13), (X - 0.335, 0.81, 0.185), (X - 0.355, 0.715, 0.215)], [0.10, 0.108, 0.085],
                   [0.10, 0.108, 0.085], "w", segm=9, konce=("szpic", "kopula"), kopula=0.9, ile=4, bez_decymacji=True, tony=BI))
    cz.append(loft(S, [(X - 0.355, 0.665, 0.250), (X - 0.360, 0.625, 0.290), (X - 0.362, 0.615, 0.335)], [0.034, 0.028, 0.005],
                   0.028, "rc", segm=6, konce=("szpic", "szpic"), ile=4, bez_decymacji=True))
    for x_, y0_, y1_, z_ in ((0.0, 0.84, 0.60, 0.352), (0.200, 0.86, 0.64, 0.318), (-0.200, 0.86, 0.64, 0.318)):    # bruzdy między palcami
        cz.append(loft(S, [(X + x_, y0_, z_ - 0.020), (X + x_, (y0_ + y1_) / 2, z_ + 0.006), (X + x_, y1_, z_ - 0.012)],
                       [0.005, 0.017, 0.017], [0.010, 0.014, 0.014], "wc", segm=5, konce=("szpic", "szpic"), ile=4,
                       bez_decymacji=True))

    def obw(y, a, nach=0.0, przes=0.0, n=2.5, ile=16):
        e = 2.0 / n
        pts = []
        for i in range(ile + 1):
            k = 2 * math.pi * i / ile
            c, s = math.cos(k), math.sin(k)
            pts.append((X + a * math.copysign(abs(c) ** e, c), y + nach * math.cos(k - przes), a * math.copysign(abs(s) ** e, s)))
        return pts
    # owijka: płaskie wstążki, dwie proste i dwie na krzyż (węzeł krzyża z przodu)
    cz.append(loft(S, [(X, 0.90, 0), (X, 1.10, 0)], 0.268, 0.268, "rd", n=2.5, segm=14, konce=("szpic", "szpic"), bez_decymacji=True))
    for y, a, nach, t in ((0.925, 0.282, 0.022, "r"), (1.078, 0.276, -0.022, "r"), (1.0, 0.288, 0.088, "rj"),
                          (1.0, 0.297, -0.088, "r")):
        cz.append(loft(S, obw(y, a, nach), 0.050, 0.020, t, segm=6, szer=(0, 1, 0), konce=("otwarty", "otwarty"),
                       bez_decymacji=True, tony=[{"ny": [-1.0, -0.5], "ton": "rd"}, {"ny": [0.6, 1.0], "ton": "rj"}]))
    # futro: przedramię obrośnięte sierścią i dwie warstwy miękkich kępek różnej długości, które się na nim kładą
    cz.append(loft(S, [(X, 1.06, 0), (X, 1.18, 0), (X, 1.30, 0), (X, 1.38, 0)], [0.215, 0.215, 0.202, 0.178],
                   [0.215, 0.215, 0.202, 0.178], "w", n=2.2, segm=14, konce=("szpic", "kopula"), kopula=0.45,
                   bez_decymacji=True, tony=BI))
    cz.append(KK.futro_brzeg(S, X, 1.065, 1, 0.250, 0.240, 0.110, (0.190, 0.310), 5, rnd, wyb=0.040))
    cz.append(KK.futro_brzeg(S, X, 1.160, 1, 0.225, 0.208, 0.120, (0.180, 0.290), 5, rnd, faza=0.65, wyb=0.030))
    cz += _dzwonek(S, (X + 0.315, 0.945, 0.17), 0.125, przod=(0.7, 0.0, 0.7))
    return _rzecz("kitsune_rekawice", "rekawice", "Rękawiczki Lisich Łap", "Foxpaw Gloves",
                  {S: _s("LeftHand", 3500, para="x")}, cz, lustro_z=(S,), zakrywa=SZ.DLONIE_ZAKRYWA,
                  efekty=_ef("kitsune_rekawice", "Rękawiczki Lisich Łap", {}))


# =========================================================================== SZARFA Z DZWONKIEM
def pas():
    S, SP = "Pas", "Swiec_Ogien"
    P_ = SZ.Pas(S, "t", "tc")
    A, B, N, CZ, y0, y1 = P_.A + 0.012, P_.B + 0.012, 4.6, P_.CZ, 0.640, 0.915
    cz = [KS.obrecz_pasa(S, A, B, CZ, N, [(0.16, y0 + 0.035, "tc"), (0.10, y0 + 0.035, "tc"), (0.075, y0, "t"),
                                          (0.0, y0 + 0.008, "t"), (-0.012, y0 + 0.055, "tj"), (0.006, y0 + 0.07, "t"),
                                          (0.006, y1 - 0.07, "tj"), (-0.012, y1 - 0.055, "tj"), (0.0, y1 - 0.008, "tj"),
                                          (0.075, y1, "tc"), (0.11, y1 - 0.055, "tc"), (0.30, y1 - 0.060, "tc")], segm=32)]
    # czerwona szarfa opasująca pas
    cz.append(KS.obrecz_pasa(S, A + 0.028, B + 0.028, CZ, N, [(0.08, 0.715, "kd"), (0.0, 0.715, "k"), (-0.01, 0.755, "k"),
                                                              (-0.01, 0.80, "kj"), (0.004, 0.84, "kj"), (0.08, 0.84, "kd")],
                             segm=32))
    zf, ym = CZ + B + 0.03, 0.775
    for sx in (-1, 1):                                           # pętle kokardy i końce szarfy
        cz.append(loft(S, [(sx * 0.12, ym, zf + 0.02), (sx * 0.30, ym + 0.015, zf + 0.055), (sx * 0.45, ym + 0.01, zf + 0.02)],
                       [0.07, 0.165, 0.11], [0.05, 0.085, 0.045], "k", n=2.6, segm=12, szer=(0, 1, 0), kopula=0.7, ile=7,
                       bez_decymacji=True, tony=[{"ny": [0.35, 1.0], "ton": "kj"}, {"ny": [-1.0, -0.5], "ton": "kd"}]))
        cz.append(tasma(S, [(sx * 0.17, ym - 0.05, zf + 0.105), (sx * 0.30, ym + 0.01, zf + 0.135),
                            (sx * 0.40, ym + 0.02, zf + 0.085)], 0.018, "kd", segm=4))
        cz.append(loft(S, [(sx * 0.09, 0.70, zf + 0.02), (sx * 0.14, 0.53, zf + 0.07), (sx * 0.20, 0.34, zf + 0.085)],
                       [0.085, 0.10, 0.125], [0.040, 0.038, 0.034], "k", n=3.0, segm=10, szer=(1, 0, 0),
                       konce=("szpic", "plaski"), ile=7, bez_decymacji=True,
                       tony=[{"kat": [60, 120], "ton": "kj"}, {"t": [0.0, 0.2], "ton": "kd"}]))
    # MEDALION z lisim ognikiem
    cz.append(kula(S, (0.0, ym, zf + 0.06), 0.245, "z", skala=(1.0, 1.0, 0.36), segm=18, n=6, bez_decymacji=True, tony=ZL))
    pts = [(0.185 * math.cos(2 * math.pi * i / 18), ym + 0.185 * math.sin(2 * math.pi * i / 18), zf + 0.14) for i in range(19)]
    cz.append(loft(S, pts, 0.028, 0.028, "zj", segm=6, konce=("otwarty", "otwarty"), bez_decymacji=True, tony=ZL))
    cz.append(kula(S, (0.0, ym, zf + 0.10), 0.165, "zd", skala=(1.0, 1.0, 0.30), segm=16, n=5, bez_decymacji=True))
    cz += KW.plomyk(SP, (0.005, ym - 0.115, zf + 0.165), 0.265, grub=0.16)
    # TALIZMANY na złotych sznurkach po bokach
    for sx in (-1, 1):
        x = sx * 0.60
        z = P_.punkt(x, wys=0.0)[2] + 0.06
        cz.append(tasma(S, [(x, 0.93, z - 0.07), (x, 0.90, z + 0.01), (x, 0.76, z + 0.025), (x, 0.605, z + 0.03)], 0.026, "z",
                        segm=5, tony=ZL))
        cz.append(tasma(S, [(x - 0.04, 0.59, z + 0.03), (x, 0.625, z + 0.03), (x + 0.04, 0.59, z + 0.03),
                            (x, 0.56, z + 0.03), (x - 0.04, 0.59, z + 0.03)], 0.018, "z", segm=5, ile=11))
        cz.append(loft(S, [(x, 0.575, z + 0.035), (x + sx * 0.03, 0.42, z + 0.055), (x + sx * 0.065, 0.24, z + 0.07)],
                       [0.085, 0.11, 0.125], 0.020, "p", n=8.0, segm=14, szer=(1, 0, sx * 0.12), konce=("plaski", "plaski"),
                       ile=5, bez_decymacji=True, tony=[{"t": [0.0, 0.14], "ton": "pd"}]))
    return _rzecz("kitsune_pas", "pas", "Szarfa z Dzwonkiem Duchów", "Spirit Bell Sash",
                  {S: _s("LowerTorso", 5000), SP: _s("LowerTorso", 500, neon=PAL["n"])}, cz,
                  okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI,
                  efekty=_ef("kitsune_pas", "Szarfa z Dzwonkiem Duchów", {"Efekt_Iskry": (0.0, 0.8, 1.0)},
                             {"Swiec_Ogien": {"neon": PAL["n"], "puls": 0.7}}, "aura,puls"))


# =========================================================================== BUTY KSIĘŻYCOWEGO KROKU
def buty():
    """Wysoka czerwona cholewa z futrem, złota opaska nad kostką, obły nosek, podeszwa z obcasem i podcięciem, a przy
    pięcie dwa bryłowe lisie ogniki (turkus w siatce stopy, jasny rdzeń w świecącej)."""
    SG, SS, SP = "But_Golen", "But_Stopa", "Swiec_Ogien"
    rnd = random.Random(4)
    cz = [loft(SG, [(BX, 0.565, 0), (BX, 0.50, 0), (BX, 0.40, 0), (BX, 0.30, 0), (BX, 0.225, 0), (BX, 0.165, 0.01)],
               [0.272, 0.270, 0.262, 0.255, 0.262, 0.275], [0.268, 0.266, 0.258, 0.250, 0.258, 0.272], "r", n=2.5, segm=22,
               konce=("szpic", "szpic"), ile=7, bez_decymacji=True),
          loft(SG, [(BX, 0.560, 0), (BX, 0.600, 0)], 0.205, 0.205, "wd", segm=12, konce=("szpic", "szpic"), bez_decymacji=True)]
    cz.append(KS.futro(SG, (BX, 0.565, 0.0), "y", 0.235, 0.235, 0.088, ile=9, rzedy=(30.0, -42.0), segm=26, prz=7, rnd=rnd))
    # obłe fale futra zwisające na cholewę
    cz.append(KK.futro_brzeg(SG, BX, 0.575, -1, 0.270, 0.318, 0.085, (0.120, 0.165), 8, rnd, ksztalt=2.4, na=4, wyb=0.030))
    pts = []
    for i in range(21):                                          # złota opaska nad kostką
        k = 2 * math.pi * i / 20
        c, s = math.cos(k), math.sin(k)
        pts.append((BX + 0.276 * math.copysign(abs(c) ** 0.72, c), 0.248, 0.272 * math.copysign(abs(s) ** 0.72, s)))
    cz.append(loft(SG, pts, 0.034, 0.024, "z", segm=6, szer=(0, 1, 0), konce=("otwarty", "otwarty"), bez_decymacji=True,
                   tony=[{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.35], "ton": "zd"}]))
    # stopa: podbicie przechodzi w obły, zadarty nosek
    cz.append(loft(SS, [(BX, 0.130, -0.205), (BX, 0.140, -0.07), (BX, 0.148, 0.14), (BX, 0.140, 0.36), (BX, 0.135, 0.56),
                        (BX, 0.130, 0.70)], [0.200, 0.262, 0.275, 0.278, 0.262, 0.185], [0.085, 0.118, 0.140, 0.128, 0.120, 0.090],
                   "r", n=2.35, segm=16, konce=("kopula", "kopula"), kopula=0.55, ile=8, bez_decymacji=True,
                   tony=[{"t": [0.30, 0.88], "kat": [55, 125], "ton": "rj"}]))
    # podeszwa z podcięciem przed obcasem i osobny klocek obcasa
    cz.append(loft(SS, [(BX, 0.085, -0.265), (BX, 0.085, -0.02), (BX, 0.052, 0.14), (BX, 0.036, 0.36), (BX, 0.036, 0.58),
                        (BX, 0.046, 0.755)], [0.195, 0.270, 0.272, 0.292, 0.280, 0.165], [0.032, 0.034, 0.034, 0.036, 0.036, 0.034],
                   "br", n=2.8, segm=14, konce=("kopula", "kopula"), kopula=0.7, ile=8, bez_decymacji=True,
                   tony=[{"ny": [-1.0, -0.4], "ton": "brd"}]))
    cz.append(loft(SS, [(BX, 0.080, -0.125), (BX, 0.030, -0.125), (BX, 0.002, -0.125)], [0.228, 0.232, 0.226], [0.135, 0.138, 0.133],
                   "br", n=3.6, segm=14, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.0, -0.5], "ton": "brd"}]))
    # lisie ogniki przy pięcie, po zewnętrznej stronie (prawy but = lustro)
    cz += KK.ognik(SS, SP, (BX + 0.300, 0.050, -0.02), 0.42, kier=(0.10, 0.94, -0.20), bok=(0.0, 0.20, 0.98))
    cz += KK.ognik(SS, SP, (BX + 0.175, 0.090, -0.285), 0.30, kier=(0.16, 0.90, -0.30), bok=(0.75, 0.0, 0.66), wyg=0.9)
    return _rzecz("kitsune_buty", "buty", "Buty Księżycowego Kroku", "Moonstep Boots",
                  {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 1800, para="x"),
                   SP: _s("LeftFoot", 200, para="x", neon=PAL["nj"])}, cz, lustro_z=(SG, SS, SP),
                  zakrywa=SZ.BUTY_ZAKRYWA,
                  efekty=_ef("kitsune_buty", "Buty Księżycowego Kroku", {},
                             {"Swiec_Ogien": {"neon": PAL["nj"], "puls": 0.7}}, "aura,puls"))


def zestaw():
    return {"id": ZESTAW_ID, "nazwa": "Kitsune — legenda Zwiadowcy za Robuxy", "klasa": "zwiadowca",
            "rzadkosc": "legendary", "bron": "kitsune_bron", "arkusz": None,
            "przedmioty": [helm(), klata(), rekawice(), pas(), buty()]}
