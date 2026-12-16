# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — legendy LASU (D-285, Karol 16.12.2026: „w lesie też jest jeden set legendarny, epicki itd.”).
Status: propozycja. Pilot: Pancerz Strażnika Gaju (Wojownik) — reszta serii po akceptacji pilota.

Ikony: assets/refs/przedmioty_las/las_legendy_a.jpg, rząd 1 (Higgsfield Nano Banana 2.1, 16.12.2026; opis w
assets/refs/przedmioty_las/CZYTAJ.md). Ścieżka arkusza względna wobec PACZKA (bez ścieżek z nazwą konta w danych).
Wzór i szablony: zbroje_gladkie_legendy.py (Zestaw), zbroje_gladkie_szablony.py. Zasady kota
(swiat/postacie/EKWIPUNEK.md): twarz odsłonięta, uszy w osłonach, rękawice na dłoń, buty do kolana.
Świeci (osobna siatka Swiec_Szmaragd) zieleń 5CFFA8 jak szmaragdy Ostrza Serca Gaju (bronie_gladkie_las_legendy.py).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko las_legenda_straznik
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, Zestaw, _pierscien, _s

loft, stozek, kula, klejnot, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie
RX, BX = SZ.RX, SZ.BX
ARKUSZ_A = "../przedmioty_las/las_legendy_a.jpg"

# =========================================================================== STRAŻNIK GAJU (Wojownik, Las)
# Wersja 2 (16.12.2026, uwagi do pilota): hełm ze ZŁOTEGO METALU jak na ikonie (nie drewno), wyższa kopuła
# z grzebieniem, kark z zachodzących płyt, opaska z nitami, szmaragd z runą, poroże z liśćmi, duże liście na skroniach;
# kirys z kory z wypukłymi bruzdami i omszałym dołem; rękawice z kory z mankietem z mchu; pas z plecionych korzeni
# z dużym żołędziem; buty z kory z wywiniętym liściastym mankietem. Broń: Ostrze Serca Gaju (5CFFA8).
PG = {"a": "B4843C", "aj": "E0B055", "ad": "84542C", "c": "3A2618",                # złote drewno (oprawy)
      "g": "C48A2C", "gj": "E2AE45", "gd": "86531A",                               # złoty metal hełmu
      "b": "7A5A3E", "bj": "9C7454", "bd": "553C2C",                               # kora
      "m": "6E8E3A", "mj": "94BC52", "md": "4E6A2A",                               # mech
      "l": "7CC04A", "lj": "A6DC68", "ld": "4E8A30",                               # liście
      "e": "2E8A5A", "u": "F0A6B4", "n": "5CFFA8"}
SG_ = Zestaw("las_legenda_straznik", "Strażnik Gaju", "wojownik", ARKUSZ_A, PG, "5CFFA8", "C8FFE0", uszy="g")
SE = "Swiec_Szmaragd"
SZCZYT = 3.92                    # wyższa kopuła niż domyślne 3,72 — hełm rycerski z ikony, nie czapka


def _lisc(S, p0, p1, w, szer, grub=0.026):
    return SZ.lisc(S, p0, p1, w, "l", szer=szer, grub=grub, tony=[{"t": [0.45, 1.0], "ton": "lj"}])


def _kp(kat, t, wys_n=0.0):
    return SZ.kopula_pkt(kat, t, wys_n, wys=SZCZYT)


def _cp(x, y, wys=0.0):
    return SZ.czolo_pkt(x, y, wys, szczyt=SZCZYT)


def _grzebien(S, ton, jasny):
    """Grzebień przez środek kopuły: od czoła przez wierzch (kopuła końca loftu) do karku."""
    r = min(1.17 * 0.65, 1.05 * 0.65) * 0.45                    # wysokość zaokrąglenia końca sklepienia
    przod = [_kp(270, t, -0.015) for t in (0.3, 0.55, 0.8, 1.0)]
    wierzch = []
    for k in (1, 2, 3):
        f = k / 4.0 * math.pi / 2
        wierzch.append((0.0, SZCZYT + r * 0.86 * math.sin(f), -0.02 + 1.05 * 0.65 * 0.93 * math.cos(f)))
    gora = (0.0, SZCZYT + r * 0.86, -0.02)   # środek grzebienia lekko w kopule: bez szpary
    tyl = [(x, y, -0.04 - (z + 0.02)) for x, y, z in wierzch[::-1]] + [_kp(90, t, -0.015) for t in (1.0, 0.8, 0.55, 0.3)]
    pts = przod + wierzch + [gora] + tyl
    return loft(S, pts, 0.085, 0.075, ton, n=2.4, segm=8, szer=(1, 0, 0), kopula=0.5, ile=17, bez_decymacji=True,
                tony=[{"ny": [0.35, 1.0], "ton": jasny}])


def straznik_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "g", "gj", "gd", rant="gd", policzki="gj", plyty=3)              # kark z płyt jak w legendach
    szwy = [{"kat": [k - 2.5, k + 2.5], "ton": "gd"} for k in (225, 315, 45, 135)]       # szwy płyt kopuły
    cz += SZ.sklepienie(S, "g", "gj", rant="gd", wys=SZCZYT, tony=szwy)
    cz.append(_grzebien(S, "gd", "g"))
    cz.append(SZ.opaska(S, "gd", y=3.17, pol=0.09, tony=[{"ny": [0.4, 1.0], "ton": "g"}]))
    for x in (-0.78, -0.5, 0.5, 0.78):                                                  # nity na opasce
        cz.append(kula(S, SZ.czolo_pkt(x, 3.17, 0.06), 0.042, "gj", segm=8, n=4))
    # szmaragd z runą na czole w złotej oprawie
    cz.append(kula(S, _cp(0.0, 3.47, -0.01), 0.225, "gd", skala=(0.78, 1.0, 0.26), segm=12, n=6))
    cz.append(kula(SE, _cp(0.0, 3.47, 0.0), 0.175, "n", skala=(0.74, 1.0, 0.34), segm=12, n=6))
    cz += SZ.runa(S, lambda x, y: _cp(x, y, 0.06), "R", 0.0, 3.47, 0.09, "e", szer=0.022, grub=0.012)
    # poroże z gałęzi z boków kopuły: pień, dwie odnogi, liście na końcach
    pien = [(0.58, 3.74, -0.42), (0.82, 4.1, -0.52), (1.0, 4.46, -0.6), (1.08, 4.84, -0.64)]
    kora = [{"t": [0.0, 0.18], "ton": "bd"}, {"ny": [0.4, 1.0], "ton": "bj"}]
    cz += obie(loft(S, pien, [0.11, 0.09, 0.07, 0.04], [0.11, 0.09, 0.07, 0.04], "b", segm=10,
                    konce=("kopula", "kopula"), kopula=0.5, ile=10, tony=kora, bez_decymacji=True))
    cz += obie(stozek(S, (0.86, 4.14, -0.54), (1.26, 4.32, -0.46), 0.06, "b", r1=0.028,
                      srodek=(1.06, 4.28, -0.5), tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    cz += obie(stozek(S, (1.0, 4.5, -0.6), (0.86, 4.84, -0.54), 0.05, "b", r1=0.026,
                      tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    cz += obie(_lisc(S, (1.24, 4.32, -0.46), (1.56, 4.48, -0.38), 0.17, (0, 1, 0)))
    cz += obie(_lisc(S, (1.04, 4.26, -0.5), (1.14, 4.0, -0.3), 0.13, (1, 0, 0)))
    cz += obie(_lisc(S, (1.07, 4.82, -0.64), (1.22, 5.2, -0.6), 0.16, (1, 0, 0)))
    cz += obie(_lisc(S, (0.86, 4.82, -0.54), (0.68, 5.14, -0.46), 0.15, (1, 0, 0)))
    # duże liście na skroniach (jak na ikonie): para po każdej stronie, wychylona do tyłu i w górę
    cz += obie(_lisc(S, (1.12, 2.98, 0.1), (1.62, 3.3, 0.02), 0.26, (0, 1, 0), grub=0.032))
    cz += obie(_lisc(S, (1.12, 2.76, -0.12), (1.58, 2.86, -0.42), 0.2, (0, 1, 0), grub=0.03))
    zf = _cp(0.0, 3.47, 0.0)[2]
    return SG_.rzecz("helm", "Hełm Strażnika Gaju", "Grove Guardian Helm", (34, 51, 466, 505),
                     {S: _s("Head", 6200), SE: _s("Head", 150, "5CFFA8")}, cz,
                     {"Efekt_Iskry": (0.0, 3.47, zf + 0.15)}, {SE: {"neon": "5CFFA8", "puls": 0.8}}, "puls,aura",
                     uszy=SG_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def _plaster(SN, srodek, os_, r):
    """Plaster pnia (słoje): krótkie walce o malejącym promieniu, każdy trochę bardziej wysunięty."""
    cz = []
    for k, (rr, ton, wys) in enumerate(((r, "bd", 0.07), (r * 0.86, "aj", 0.082), (r * 0.6, "ad", 0.088),
                                       (r * 0.54, "aj", 0.094), (r * 0.26, "ad", 0.1))):
        p0 = tuple(srodek[i] - os_[i] * 0.03 for i in range(3))
        p1 = tuple(srodek[i] + os_[i] * wys for i in range(3))
        cz.append(loft(SN, [p0, p1], rr, rr, ton, n=2.0, segm=18, szer=(0, 0, 1), konce=("plaski", "plaski"),
                       bez_decymacji=True))
    return cz


def straznik_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "b", "bj", rabek="m", kolnierz="m", n=3.6,
                 tony=[{"y": [0.98, 1.06], "ton": "md"}, {"y": [1.12, 1.17], "ton": "m"}])
    cz = [K.bryla()]
    # wypukłe bruzdy kory z przodu (omijają serce) i z tyłu
    for x, dx in ((-0.7, 0.02), (-0.46, -0.02), (0.46, 0.02), (0.7, -0.02)):
        cz.append(K.zyla(S, [(x, 1.08), (x + dx, 1.32), (x - dx, 1.56), (x, 1.76)], "bd", s0=0.03, s1=0.022,
                         grub=0.024))
    for x in (-0.55, -0.2, 0.2, 0.55):
        cz.append(K.zyla(S, [(x, 1.08), (x + 0.02, 1.4), (x, 1.76)], "bd", s0=0.03, s1=0.022, grub=0.024,
                         tyl=True))
    # omszały dół: lamówka i kępki mchu
    cz.append(K.zyla(S, [(-0.8, 1.04), (-0.4, 1.03), (0.0, 1.025), (0.4, 1.03), (0.8, 1.04)], "md", s0=0.035,
                     grub=0.026))
    for x in (-0.62, -0.3, 0.05, 0.36, 0.66):
        cz.append(K.guz(S, x, 1.0, 0.095, "mj", plaski=0.55, skala=(1.3, 0.7), segm=8, n=4,
                        tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    # serce ze szmaragdu w złotej oprawie, na nim runa
    for zn in (1, -1):
        cz.append(K.guz(S, 0.13 * zn, 1.57, 0.21, "a", plaski=0.3, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
        cz.append(K.guz(SE, 0.12 * zn, 1.57, 0.15, "n", plaski=0.42, wys=0.014))
    cz.append(loft(S, [K.punkt(0.0, 1.5, 0.01), K.punkt(0.0, 1.25, 0.01)], [0.29, 0.035], 0.045, "a", n=2.4, segm=8,
                   szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
    cz.append(loft(SE, [K.punkt(0.0, 1.52, 0.035), K.punkt(0.0, 1.32, 0.035)], [0.215, 0.025], 0.04, "n", n=2.4,
                   segm=8, szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5))
    cz += SZ.runa(S, lambda x, y: K.punkt(x, y, 0.085), "K", 0.0, 1.5, 0.09, "e", szer=0.024, grub=0.012)
    # kępki mchu przy kołnierzu
    for x, y in ((-0.5, 1.8), (-0.2, 1.84), (0.32, 1.82), (0.6, 1.76)):
        cz.append(K.guz(S, x, y, 0.11, "mj", plaski=0.55, skala=(1.2, 0.8), segm=8, n=4,
                        tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    # naramiennik z kory z plastrem pnia na wierzchu, mchem i liśćmi na boku
    nar = SZ.naramiennik(SN, "b", "bj", rant="m", spod="c", skala=1.08)
    nar[0]["tony"][1:1] = [{"kat": [k, k + 7], "ton": "bd"} for k in range(5, 360, 36)]   # bruzdy kory
    cz += nar
    d = (0.7, 0.714, 0.0)
    cz += _plaster(SN, (1.24, 1.97, 0.0), d, 0.24)
    for z in (0.3, -0.3):
        cz.append(kula(SN, (0.96, 2.02, z), 0.09, "mj", skala=(1.2, 0.6, 1.0), segm=8, n=4,
                       tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    cz.append(_lisc(SN, (1.42, 1.86, 0.12), (1.66, 1.96, 0.3), 0.11, (0, 1, 0), grub=0.022))
    cz.append(_lisc(SN, (1.42, 1.86, -0.12), (1.66, 1.94, -0.3), 0.1, (0, 1, 0), grub=0.022))
    return SG_.rzecz("klata", "Pancerz Strażnika Gaju", "Grove Guardian Plate", (488, 91, 917, 510),
                     {S: _s("UpperTorso", 3600), SE: _s("UpperTorso", 300, "5CFFA8"),
                      SN: _s("LeftUpperArm", 1500, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.5, 0.82)}, {SE: {"neon": "5CFFA8", "puls": 0.6}}, "puls,aura",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def straznik_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="m", mankiet_cien="md")
    cz[0]["tony"] += [{"kat": [k, k + 7], "ton": "bd"} for k in range(12, 360, 45)]         # słoje kory
    for dx in (-0.2, 0.2):                                                                # wypukłe bruzdy na grzbiecie
        cz.append(loft(S, [SZ.na_dloni(dx, 0.1, 0.0), SZ.na_dloni(dx * 0.9, -0.13, 0.0)], 0.024, 0.02, "bd",
                       szer=(1, 0, 0), kopula=0.6, bez_decymacji=True))
    cz.append(_pierscien(S, (RX, 0.955, 0.0), 0.32, 0.03, "mj", przechyl=0.04))             # mankiet z mchu
    cz.append(_pierscien(S, (RX, 1.06, 0.0), 0.33, 0.026, "bd", przechyl=0.02))
    for dx in (-0.16, 0.0, 0.16):                                                          # szmaragdy na kłykciach
        cz.append(klejnot(SE, (RX + dx, 0.775, 0.29), 0.07, 0.085, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.07, -0.02), 0.12, "a", skala=(1.0, 1.25, 0.3), segm=10, n=4,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))                                 # złota oprawa
    cz.append(klejnot(SE, SZ.na_dloni(0.0, 0.07, 0.01), 0.085, 0.11, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    cz.append(_lisc(S, (RX + 0.3, 1.0, 0.04), (RX + 0.5, 1.14, 0.1), 0.09, (0, 0, 1), grub=0.02))
    return SG_.rzecz("rekawice", "Rękawice Strażnika Gaju", "Grove Guardian Gauntlets", (955, 119, 1269, 486),
                     {S: _s("LeftHand", 1500, para="x"), SE: _s("LeftHand", 150, "5CFFA8", "x")}, cz,
                     {"Efekt_Iskry": (RX, 0.86, 0.4)}, {SE: {"neon": "5CFFA8", "puls": 0.7}}, "puls",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def _warkocz(S, P, ton, faza, amp=0.052, ile=56, odsun=0.03, r=0.044):
    """Pasmo plecionego korzenia dookoła pasa: fala w górę i w dół po obwodzie superelipsy pasa."""
    pts = []
    for i in range(ile + 1):
        th = 2.0 * math.pi * i / ile
        c, s = math.cos(th), math.sin(th)
        x = (P.A + odsun) * math.copysign(abs(c) ** (2.0 / P.N), c)
        z = P.CZ + (P.B + odsun) * math.copysign(abs(s) ** (2.0 / P.N), s)
        pts.append((x, P.ys + amp * math.sin(7.0 * th + faza), z))
    return loft(S, pts, r, r, ton, segm=6, konce=("kopula", "kopula"), kopula=0.5, bez_decymacji=True,
                tony=[{"ny": [0.5, 1.0], "ton": "bj"}])


def straznik_pas():
    S = "Pas"
    P = SZ.Pas(S, "bd", brzeg="c")
    cz = [P.bryla()]
    cz.append(_warkocz(S, P, "b", 0.0))                                   # dwa pasma korzenia na przemian
    cz.append(_warkocz(S, P, "ad", math.pi))
    q = P.przod(0.04)
    z = q[2] + 0.1
    # duży złoty żołądź: kapelusz z łuską, szmaragdowy owoc, ogonek; po bokach liście
    cz.append(kula(S, (0, 0.84, z), 0.21, "a", skala=(1.08, 0.55, 1.0), segm=14, n=6,
                   tony=[{"ny": [0.3, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.4], "ton": "ad"}],
                   kropki=None))
    cz.append(stozek(S, (0, 0.9, z), (0.05, 1.0, z + 0.02), 0.035, "ad"))
    cz.append(kula(SE, (0, 0.69, z), 0.17, "n", skala=(0.9, 1.08, 0.85), segm=12, n=6))
    cz.append(stozek(SE, (0, 0.58, z), (0, 0.51, z), 0.04, "n"))
    for zn in (1, -1):
        cz.append(_lisc(S, (0.16 * zn, 0.8, z - 0.04), (0.44 * zn, 0.9, z - 0.06), 0.12, (0, 1, 0), grub=0.022))
    return SG_.rzecz("pas", "Pas Strażnika Gaju", "Grove Guardian Belt", (1322, 189, 1688, 402),
                     {S: _s("LowerTorso", 2400), SE: _s("LowerTorso", 150, "5CFFA8")}, cz,
                     {"Efekt_Iskry": (0.0, 0.72, z + 0.2)}, {SE: {"neon": "5CFFA8", "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def straznik_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="m")
    cz[0]["tony"][0:0] = [{"y": [0.17, 0.42], "kat": [k, k + 7], "ton": "bd"} for k in range(10, 360, 40)]
    for i in range(6):                                                                     # wypukłe bruzdy kory
        k = math.radians(30 + 60 * i)
        c, s = math.cos(k), math.sin(k)
        x = 0.296 * math.copysign(abs(c) ** (2.0 / 3.4), c)
        zz = 0.288 * math.copysign(abs(s) ** (2.0 / 3.4), s)
        cz.append(loft(SG, [(BX + x, 0.2, zz), (BX + x * 1.01, 0.42, zz * 1.01)], 0.022, 0.018, "bd",
                       szer=(-s, 0, c), kopula=0.6, bez_decymacji=True))
    cz.append(_pierscien(SG, (BX, 0.3, 0.0), 0.305, 0.026, "m", przechyl=0.03))
    cz.append(_pierscien(SG, (BX, 0.19, 0.0), 0.3, 0.022, "bd", przechyl=0.0))
    for i in range(8):                                                                     # liście u góry cholewy
        k = math.radians(10 + 360.0 / 8 * i)
        c, s = math.cos(k), math.sin(k)
        cz.append(_lisc(SG, (BX + c * 0.27, 0.53, s * 0.26), (BX + c * 0.38, 0.31, s * 0.37), 0.092,
                        (-s, 0, c), grub=0.02))
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", nosek="bd", podeszwa="c")
    return SG_.rzecz("buty", "Buty Strażnika Gaju", "Grove Guardian Boots", (1714, 121, 2080, 509),
                     {SG: _s("LeftLowerLeg", 1600, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def straznik_gaju():
    return SG_.zestaw("Wojownik, Las", [straznik_helm(), straznik_klata(), straznik_rekawice(), straznik_pas(),
                                        straznik_buty()])


LEGENDY = {"las_legenda_straznik": straznik_gaju}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LEGENDY.items():
        zg.ZESTAWY[id_] = fn
