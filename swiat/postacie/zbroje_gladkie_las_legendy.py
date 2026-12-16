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
# Złote drewno, kora, mech i liście; szmaragdowe serce i runy. Broń: Ostrze Serca Gaju (5CFFA8).
PG = {"a": "B4843C", "aj": "E0B055", "ad": "84542C", "c": "3A2618",                # złote drewno
      "b": "7A5A3E", "bj": "9C7454", "bd": "553C2C",                               # kora
      "m": "6E8E3A", "mj": "94BC52", "md": "4E6A2A",                               # mech
      "l": "7CC04A", "lj": "A6DC68", "ld": "4E8A30",                               # liście
      "e": "2E8A5A", "u": "F0A6B4", "n": "5CFFA8"}
SG_ = Zestaw("las_legenda_straznik", "Strażnik Gaju", "wojownik", ARKUSZ_A, PG, "5CFFA8", "C8FFE0")
SE = "Swiec_Szmaragd"
SLOJE = [{"y": [3.15, 3.72], "kat": [k, k + 3], "ton": "ad"} for k in (215, 245, 295, 325)]


def _lisc(S, p0, p1, w, szer, grub=0.026):
    return SZ.lisc(S, p0, p1, w, "l", szer=szer, grub=grub, tony=[{"t": [0.45, 1.0], "ton": "lj"}])


def straznik_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki="aj", plyty=0)            # gładkie drewno, bez płyt karku
    cz[0]["tony"] += [{"y": [2.1, 3.1], "kat": [k, k + 3], "ton": "ad"} for k in (25, 60, 120, 155)]
    cz += SZ.sklepienie(S, "a", "aj", rant="ad", tony=SLOJE)
    cz.append(SZ.opaska(S, "ad", y=3.17, pol=0.09, tony=[{"ny": [0.4, 1.0], "ton": "a"}]))
    # szmaragd z runą na czole (oprawa z ciemnego drewna)
    cz.append(kula(S, SZ.czolo_pkt(0.0, 3.43, -0.01), 0.215, "ad", skala=(0.78, 1.0, 0.26), segm=12, n=6))
    cz.append(kula(SE, SZ.czolo_pkt(0.0, 3.43, 0.0), 0.17, "n", skala=(0.74, 1.0, 0.34), segm=12, n=6))
    cz += SZ.runa(S, lambda x, y: SZ.czolo_pkt(x, y, 0.06), "R", 0.0, 3.43, 0.09, "e", szer=0.022, grub=0.012)
    # poroże z gałęzi za uszami: pień, dwie odnogi, liście na końcach
    pien = [(0.5, 3.5, -0.5), (0.75, 3.95, -0.62), (0.98, 4.35, -0.72), (1.08, 4.72, -0.78)]
    kora = [{"t": [0.0, 0.18], "ton": "bd"}, {"ny": [0.4, 1.0], "ton": "bj"}]
    cz += obie(loft(S, pien, [0.11, 0.09, 0.07, 0.04], [0.11, 0.09, 0.07, 0.04], "b", segm=10,
                    konce=("kopula", "kopula"), kopula=0.5, ile=10, tony=kora, bez_decymacji=True))
    cz += obie(stozek(S, (0.8, 4.02, -0.64), (1.2, 4.2, -0.56), 0.06, "b", r1=0.028,
                      srodek=(1.0, 4.16, -0.6), tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    cz += obie(stozek(S, (0.98, 4.38, -0.72), (0.84, 4.72, -0.66), 0.05, "b", r1=0.026,
                      tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    cz += obie(_lisc(S, (1.18, 4.2, -0.56), (1.5, 4.36, -0.48), 0.17, (0, 1, 0)))
    cz += obie(_lisc(S, (1.0, 4.14, -0.6), (1.1, 3.88, -0.4), 0.13, (1, 0, 0)))
    cz += obie(_lisc(S, (1.07, 4.7, -0.78), (1.22, 5.08, -0.74), 0.16, (1, 0, 0)))
    cz += obie(_lisc(S, (0.84, 4.7, -0.66), (0.66, 5.02, -0.58), 0.15, (1, 0, 0)))
    cz += obie(_lisc(S, (0.62, 3.78, -0.56), (0.4, 3.98, -0.42), 0.12, (0, 1, 0)))
    # liście-osłony policzków
    cz += obie(_lisc(S, (1.1, 2.86, 0.18), (1.5, 2.36, 0.42), 0.21, (0, 0, 1), grub=0.032))
    cz += obie(_lisc(S, (1.12, 2.7, -0.2), (1.5, 2.3, -0.3), 0.17, (0, 0, 1), grub=0.03))
    zf = SZ.czolo_pkt(0.0, 3.43, 0.0)[2]
    return SG_.rzecz("helm", "Hełm Strażnika Gaju", "Grove Guardian Helm", (34, 51, 466, 505),
                     {S: _s("Head", 5600), SE: _s("Head", 150, "5CFFA8")}, cz,
                     {"Efekt_Iskry": (0.0, 3.43, zf + 0.15)}, {SE: {"neon": "5CFFA8", "puls": 0.8}}, "puls,aura",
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
                 tony=[{"y": [1.0, 1.8], "kat": [k, k + 4], "ton": "bd"} for k in range(200, 345, 22)] +
                      [{"y": [1.12, 1.17], "ton": "m"}])
    cz = [K.bryla()]
    # serce ze szmaragdu w drewnianej oprawie, na nim runa
    for zn in (1, -1):
        cz.append(K.guz(S, 0.13 * zn, 1.57, 0.19, "ad", plaski=0.3))
        cz.append(K.guz(SE, 0.12 * zn, 1.57, 0.15, "n", plaski=0.42, wys=0.012))
    cz.append(loft(S, [K.punkt(0.0, 1.5, 0.01), K.punkt(0.0, 1.27, 0.01)], [0.26, 0.03], 0.04, "ad", n=2.4, segm=8,
                   szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5))
    cz.append(loft(SE, [K.punkt(0.0, 1.52, 0.03), K.punkt(0.0, 1.32, 0.03)], [0.215, 0.025], 0.04, "n", n=2.4,
                   segm=8, szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5))
    cz += SZ.runa(S, lambda x, y: K.punkt(x, y, 0.08), "K", 0.0, 1.5, 0.09, "e", szer=0.024, grub=0.012)
    # kępki mchu przy kołnierzu i na boku
    for x, y in ((-0.5, 1.8), (-0.2, 1.84), (0.32, 1.82), (0.6, 1.76), (-0.62, 1.2), (0.55, 1.16)):
        cz.append(K.guz(S, x, y, 0.11, "mj", plaski=0.55, skala=(1.2, 0.8), segm=8, n=4,
                        tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    # naramiennik z kory z plastrem pnia na wierzchu
    cz += SZ.naramiennik(SN, "b", "bj", rant="m", spod="c", skala=1.08)
    d = (0.7, 0.714, 0.0)
    cz += _plaster(SN, (1.24, 1.97, 0.0), d, 0.24)
    for z in (0.3, -0.3):
        cz.append(kula(SN, (0.96, 2.02, z), 0.09, "mj", skala=(1.2, 0.6, 1.0), segm=8, n=4,
                       tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    return SG_.rzecz("klata", "Pancerz Strażnika Gaju", "Grove Guardian Plate", (488, 91, 917, 510),
                     {S: _s("UpperTorso", 3200), SE: _s("UpperTorso", 300, "5CFFA8"),
                      SN: _s("LeftUpperArm", 1300, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.5, 0.82)}, {SE: {"neon": "5CFFA8", "puls": 0.6}}, "puls,aura",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def straznik_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="m", mankiet_cien="md")
    cz[0]["tony"] += [{"kat": [k, k + 7], "ton": "bd"} for k in range(12, 360, 45)]         # słoje kory
    cz.append(_pierscien(S, (RX, 0.955, 0.0), 0.318, 0.028, "mj", przechyl=0.04))
    for dx in (-0.16, 0.0, 0.16):                                                         # szmaragdy na kłykciach
        cz.append(klejnot(SE, (RX + dx, 0.775, 0.285), 0.06, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    cz.append(klejnot(SE, SZ.na_dloni(0.0, 0.07, 0.0), 0.075, 0.1, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.07, -0.02), 0.1, "ad", skala=(1.0, 1.25, 0.3), segm=8, n=4))
    return SG_.rzecz("rekawice", "Rękawice Strażnika Gaju", "Grove Guardian Gauntlets", (955, 119, 1269, 486),
                     {S: _s("LeftHand", 1300, para="x"), SE: _s("LeftHand", 120, "5CFFA8", "x")}, cz,
                     {"Efekt_Iskry": (RX, 0.86, 0.4)}, {SE: {"neon": "5CFFA8", "puls": 0.7}}, "puls",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def straznik_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    # pleciony korzeń: ukośne pasma na przemian jasne i ciemne
    cz = [P.bryla(tony=[{"kat": [k, k + 7], "ton": "bj"} for k in range(0, 360, 15)] +
                  [{"kat": [k + 7, k + 9], "ton": "c"} for k in range(0, 360, 15)])]
    q = P.przod(0.04)
    z = q[2] + 0.08
    # złoty żołądź: kapelusz z drewna, szmaragdowy owoc
    cz.append(kula(S, (0, 0.81, z), 0.18, "a", skala=(1.05, 0.55, 1.0), segm=12, n=6,
                   tony=[{"ny": [0.3, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.4], "ton": "ad"}]))
    cz.append(stozek(S, (0, 0.87, z), (0.04, 0.97, z + 0.02), 0.035, "ad"))
    cz.append(kula(SE, (0, 0.68, z), 0.15, "n", skala=(0.9, 1.05, 0.85), segm=10, n=6))
    cz.append(stozek(SE, (0, 0.58, z), (0, 0.52, z), 0.035, "n"))
    return SG_.rzecz("pas", "Pas Strażnika Gaju", "Grove Guardian Belt", (1322, 189, 1688, 402),
                     {S: _s("LowerTorso", 1600), SE: _s("LowerTorso", 120, "5CFFA8")}, cz,
                     {"Efekt_Iskry": (0.0, 0.72, z + 0.2)}, {SE: {"neon": "5CFFA8", "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def straznik_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="m")
    cz[0]["tony"][0:0] = [{"y": [0.17, 0.42], "kat": [k, k + 7], "ton": "bd"} for k in range(10, 360, 40)]
    cz.append(_pierscien(SG, (BX, 0.3, 0.0), 0.3, 0.024, "m", przechyl=0.03))
    for i in range(7):                                                                     # liście u góry cholewy
        k = math.radians(20 + 360.0 / 7 * i)
        c, s = math.cos(k), math.sin(k)
        cz.append(_lisc(SG, (BX + c * 0.27, 0.52, s * 0.26), (BX + c * 0.36, 0.33, s * 0.35), 0.075,
                        (-s, 0, c), grub=0.02))
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", nosek="bd")
    return SG_.rzecz("buty", "Buty Strażnika Gaju", "Grove Guardian Boots", (1714, 121, 2080, 509),
                     {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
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
