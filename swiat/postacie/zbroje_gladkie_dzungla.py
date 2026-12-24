#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zestawy zwykłe i epickie DŻUNGLI (Lv 21–30) na szablonach części. Status: propozycja
(4–5.12.2026, polecenie Pawła: „robimy te modele których jeszcze nie ma w grze”, „każda kraina po kolei”).

Arkusze: assets/refs/paczka_karol_sety_2026-12-02/dzungla_1_wojownik.jpg, dzungla_2_zwiadowca.jpg, dzungla_3_mag.jpg.
Nazwy części: B&C/Gra/Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja).md.
Język części i szablony jak w zbroje_gladkie_bagno.py (klasa Zestaw i pomocnicze bryły są wspólne — stamtąd).

    python -B swiat/postacie/zbroje_gladkie.py wszystko dzungla_turysta
"""
import math
import sys

sys.dont_write_bytecode = True
from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import zbroje_gladkie_bagno as B
from swiat.postacie.zbroje_gladkie_legendy import _pierscien

loft, stozek, kula, obie, klejnot = ZG.loft, ZG.stozek, ZG.kula, ZG.obie, ZG.klejnot
Zestaw, _s, fredzle, walec, zeby, sloik = B.Zestaw, B._s, B.fredzle, B.walec, B.zeby, B.sloik
HAT_KW, HELM_KW, STOPY_ZAKRYWA, SZATA_KW, SZATA_PRZECHODZI = B.HAT_KW, B.HELM_KW, B.STOPY_ZAKRYWA, B.SZATA_KW, B.SZATA_PRZECHODZI
szata_dodatki, szata_siatki, na_kapeluszu, kapelusz_plaski = B.szata_dodatki, B.szata_siatki, B.na_kapeluszu, B.kapelusz_plaski
RX, BX = SZ.RX, SZ.BX
OPASKA_KW = B.OPASKA_KW
B.NAZWY_EN.update({"dzungla_turysta": "Machete Tourist", "dzungla_ananas": "Pineapple Knight",
                   "dzungla_pirat": "Parrot Pirate", "dzungla_poszukiwacz": "Treasure Seeker",
                   "dzungla_banan": "Banana Archer", "dzungla_papuga": "Rainbow Parrot",
                   "dzungla_influencer": "Jungle Influencer", "dzungla_kokos": "Coconut Shaman",
                   "dzungla_wrozbita": "Parrot Seer", "dzungla_kaplan_slonca": "Sun Priest"})
ARK_W = "dzungla_1_wojownik.jpg"
ARK_Z = "dzungla_2_zwiadowca.jpg"
ARK_M = "dzungla_3_mag.jpg"


def wachlarz(S, tony, y0=1.02, dl=0.17, r=0.07, katy=(-70, -35, 0, 35, 70), r0=0.3):
    """Liście albo pióra rozchylone przy mankiecie rękawicy — tylko po zewnętrznej stronie łapy (od ciała).
    Płaskie (SZ.lisc), nie stożki: stożki wyglądały jak kolce."""
    wyn = []
    for i, kat in enumerate(katy):
        k = math.radians(kat)
        c, s_ = math.cos(k), math.sin(k)
        wyn.append(SZ.lisc(S, (RX + r0 * c, y0, r0 * s_), (RX + (r0 + dl) * c, y0 + dl * 0.95, (r0 + dl) * s_),
                           r * 1.55, tony[i % len(tony)], szer=(-s_, 0.0, c), grub=0.03))
    return wyn


def piora(S, K, tony, ys=(1.75, 1.55, 1.35, 1.15), xs=(0.3, 0.47, 0.63), dl=0.24, r=0.085, tyl=False):
    """Rzędy piór albo liści po obu stronach kirysu: płaskie, wydłużone płatki zachodzące na niższy rząd (dolne rzędy
    kładzione pierwsze, żeby górne je przykrywały); ton rzędu z listy `tony`."""
    wyn = []
    for i in reversed(range(len(ys))):
        y = ys[i]
        for zn in (1, -1):
            for x in xs:
                wyn.append(K.guz(S, x * zn, y - dl * 0.45, r * 1.55, tony[i % len(tony)], tyl=tyl, plaski=0.34,
                                 skala=(0.66, 1.0 + dl * 1.6), segm=8, n=4, wys=0.012 * (len(ys) - i)))
    return wyn


def krata(cz, ton, kat0=0, krok=30, szer=5, ys=()):
    """Dopisuje do lofta wzór rombów: pionowe pasy co `krok` stopni i poziome na wysokościach `ys`."""
    cz.setdefault("tony", [])[0:0] = ([{"kat": [k, k + szer], "ton": ton} for k in range(kat0, 360, krok)] +
                                      [{"y": [y, y + 0.022], "ton": ton} for y in ys])


# =========================================================================== TURYSTA Z MACZETĄ (Wojownik, Dżungla)
# Kask korkowy z wiatraczkiem, koszula w ananasy pod kamizelką z kieszeniami, rękawice rowerowe, saszetka na biodro,
# sandały ze skarpetami. Broń: Maczeta Turysty, tarcza: Parasol Plażowy.
PTU = {"a": "C9A878", "ad": "9A7C52", "aj": "E2C89C", "c": "3A2A18",
       "r": "E8483C", "y": "F4C63A", "n": "4AA8E0", "g": "6CC24A", "f": "B06AD8",
       "t": "5CC8D4", "td": "3A9AA8", "tj": "8EE0E6", "p": "F2B83A",
       "k": "8E8A62", "kd": "6A6646", "kj": "AAA67C",
       "b": "6A5A44", "bd": "483C2C", "bj": "8A7A60", "o": "C98A52",
       "s": "8A5630", "sd": "5E3A1F", "sj": "AC7444", "m": "A9B0B4", "md": "767E82",
       "w": "F1EEE6", "wd": "CFCABD", "u": "F0A6B4"}
TU = Zestaw("dzungla_turysta", "Turysta z Maczetą", "wojownik", ARK_W, PTU, bron="dzungla_maczeta_turysty",
            tarcza="tarcza_parasol_plazowy")


def turysta_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki="a", plyty=0)
    cz += SZ.sklepienie(S, "a", "aj", rant="ad")
    cz.append(kula(S, (0, 3.1, -0.03), 1.0, "a", skala=(1.46, 0.085, 1.4), rot=(5, 0, 0), segm=28, n=8,
                   tony=[{"ny": [-1.0, -0.2], "ton": "ad"}, {"ny": [0.75, 1.0], "ton": "aj"}]))          # rondo kasku
    cz.append(SZ.opaska(S, "ad", y=3.24, pol=0.05))
    cz.append(loft(S, [(0.0, 3.7, -0.02), (0.0, 4.06, -0.02)], 0.02, 0.02, "ad", segm=5, kopula=0.5,
                   bez_decymacji=True))                                       # wiatraczek
    for i, ton in enumerate(("r", "y", "n", "g")):
        k = math.radians(45 + 90 * i)
        cz.append(kula(S, (0.13 * math.cos(k), 4.06 + 0.13 * math.sin(k), 0.02), 0.14, ton, skala=(1.0, 0.5, 0.14),
                       rot=(0, 0, 45 + 90 * i), segm=8, n=4))
    cz.append(kula(S, (0.0, 4.06, 0.05), 0.04, "f", segm=6, n=4))
    return TU.rzecz("helm", "Kask Korkowy z Wiatraczkiem", "Pinwheel Pith Helmet", (55, 10, 280, 245),
                    {S: _s("Head", 4600)}, cz, uszy=TU.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def turysta_klata():
    S, SRG = "Klata", "Rekaw_Gora"
    K = SZ.Kirys(S, "k", "kj", rabek="kd", kolnierz="t", n=3.5)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.86), (0.0, 1.5), (0.0, 1.0)], "t", s0=0.15, grub=0.014))                # koszula pod kamizelką
    for x, y in ((-0.05, 1.7), (0.05, 1.42), (-0.04, 1.14)):
        cz.append(K.guz(S, x, y, 0.06, "p", plaski=0.3, segm=6, n=4, wys=0.012))                         # ananasy
    for x, y, r in ((-0.42, 1.62, 0.14), (0.42, 1.62, 0.14), (-0.42, 1.22, 0.18), (0.42, 1.22, 0.18)):   # kieszenie
        cz.append(K.guz(S, x, y, r, "kd", plaski=0.3, segm=8, n=6))
        cz.append(K.guz(S, x, y + r * 0.5, r * 0.75, "kj", plaski=0.3, segm=8, n=6, wys=0.02))
    cz += SZ.rekaw_gora(SRG, "t", "tj", "td")                                 # krótkie rękawy koszuli
    return TU.rzecz("klata", "Koszula w Ananasy pod Kamizelką", "Pineapple Shirt and Vest", (330, 40, 570, 255),
                    {S: _s("UpperTorso", 3400), SRG: _s("LeftUpperArm", 600, para="x")}, cz, **SZATA_KW)


def turysta_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bd", mankiet_cien="c")
    cz.append(kula(S, SZ.na_dloni(0.0, 0.04, 0.0), 0.13, "o", skala=(1.0, 0.7, 0.3), segm=8, n=6))        # wstawka
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, SZ.na_dloni(dx, -0.2, -0.03), 0.065, "u", segm=6, n=5))                         # palce
    return TU.rzecz("rekawice", "Rękawice Rowerowe", "Cycling Gloves", (620, 70, 840, 205),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def turysta_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla()] + P.klamra("m", "md")
    for x in (-0.55, 0.55):                                                   # saszetki
        q = P.punkt(x, wys=0.09)
        cz.append(kula(S, (q[0], 0.7, q[2]), 0.17, "s", skala=(1.1, 0.8, 0.6), segm=10, n=7,
                       tony=[{"ny": [0.2, 1.0], "ton": "sj"}]))
        cz.append(kula(S, (q[0] * 1.06, 0.7, q[2] * 1.06 + 0.02), 0.03, "m", segm=6, n=4))
    return TU.rzecz("pas", "Saszetka na Biodro", "Fanny Pack", (885, 85, 1105, 190),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def turysta_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "w", "w", "wd")                                       # skarpeta
    cz[0].setdefault("tony", [])[0:0] = [{"y": [0.44, 0.52], "ton": "wd"}, {"y": [0.36, 0.385], "ton": "wd"}]
    cz += SZ.stopa(SS, "w", "w", "wd", rodzaj="but", podeszwa="s")
    for z in (0.22, 0.5):                                                     # paski sandała
        cz.append(loft(SS, [(BX - 0.24, 0.2, z), (BX, 0.31, z + 0.02), (BX + 0.24, 0.2, z)], 0.03, 0.06, "s", segm=5,
                       szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    cz.append(kula(SS, (BX + 0.12, 0.3, 0.5), 0.04, "m", segm=6, n=4))
    return TU.rzecz("buty", "Sandały ze Skarpetami", "Socks and Sandals", (1150, 75, 1370, 215),
                    {SG: _s("LeftLowerLeg", 800, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def turysta():
    return TU.zestaw("Wojownik, Dżungla", [turysta_helm(), turysta_klata(), turysta_rekawice(), turysta_pas(),
                                           turysta_buty()])


# =========================================================================== ANANASOWY RYCERZ (Wojownik, Dżungla)
# Hełm z ananasa z pióropuszem liści, zbroja z łusek ananasa, rękawice z liści, pas z plastrami ananasa, buty z łupin.
# Broń: Ananasowy Miecz, tarcza: Plaster Ananasa.
PAN = {"a": "E0A030", "ad": "B87818", "aj": "F6C858", "c": "4A2E0C",
       "l": "5AA83C", "ld": "3A7A28", "lj": "86CC5A", "y": "F6DC6A", "yd": "D8B040",
       "b": "8A5A2A", "bd": "5E3A18", "u": "F0A6B4"}
AN = Zestaw("dzungla_ananas", "Ananasowy Rycerz", "wojownik", ARK_W, PAN, bron="dzungla_ananasowy_miecz",
            tarcza="tarcza_plaster_ananasa")


def ananas_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki="a", plyty=0)
    krata(cz[0], "ad", 15, 22, 4, (2.2, 2.5, 2.8, 3.1))
    cz += SZ.sklepienie(S, "a", "aj", rant="ad")
    for kat, t in ((250, 0.3), (290, 0.3), (270, 0.6), (20, 0.35), (160, 0.35), (60, 0.5), (120, 0.5), (90, 0.25),
                   (330, 0.55), (210, 0.55)):                                 # łuski
        cz.append(kula(S, SZ.kopula_pkt(kat, t, -0.02), 0.13, "aj", skala=(1.0, 0.7, 1.0), segm=6, n=4))
    for dx, dz, h, ton in ((0.0, 0.0, 0.95, "l"), (0.3, 0.05, 0.72, "lj"), (-0.3, 0.05, 0.72, "lj"), (0.14, -0.26, 0.8, "ld"),
                           (-0.14, -0.26, 0.8, "ld"), (0.5, -0.05, 0.46, "l"), (-0.5, -0.05, 0.46, "l"),
                           (0.0, 0.3, 0.6, "lj")):                           # pióropusz liści
        d_ = math.hypot(dx, dz)                                              # płaskie liście, licem na zewnątrz
        cz.append(SZ.lisc(S, (dx * 0.35, 3.6, dz * 0.35 - 0.04), (dx * 1.15, 3.66 + h, dz * 1.15 - 0.04), 0.2, ton,
                          szer=(dz / d_, 0.0, -dx / d_) if d_ > 0.01 else (1, 0, 0), grub=0.045))
    return AN.rzecz("helm", "Hełm z Ananasa", "Pineapple Helm", (80, 250, 260, 495),
                    {S: _s("Head", 5000)}, cz, uszy=AN.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def ananas_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="aj", n=3.6)
    cz = [K.bryla()]
    for tyl in (False, True):                                                 # łuski
        for i, y in enumerate((1.72, 1.54, 1.36, 1.18)):
            xs = (-0.52, -0.26, 0.0, 0.26, 0.52) if i % 2 == 0 else (-0.39, -0.13, 0.13, 0.39)
            for x in xs:
                cz.append(K.guz(S, x, y, 0.14, "a", tyl=tyl, plaski=0.32, segm=6, n=4,
                                tony=[{"ny": [0.2, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.5], "ton": "ad"}]))
    cz += SZ.naramiennik(SN, "a", "aj", rant="ad", spod="c", skala=1.0)
    return AN.rzecz("klata", "Zbroja z Łusek Ananasa", "Pineapple Scale Armor", (355, 290, 545, 480),
                    {S: _s("UpperTorso", 3800), SN: _s("LeftUpperArm", 800, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def ananas_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "l", "lj", "ld", mankiet="ld", mankiet_cien="c")
    cz += wachlarz(S, ("l", "lj", "ld"))
    for dx in (-0.14, 0.0, 0.14):                                             # żyłki liści
        cz.append(loft(S, [SZ.na_dloni(dx, -0.16, 0.0), SZ.na_dloni(dx, 0.14, 0.0)], 0.012, 0.025, "ld", segm=4,
                       szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    return AN.rzecz("rekawice", "Rękawice z Liści", "Leaf Gauntlets", (615, 320, 840, 465),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def ananas_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    for x in (-0.4, 0.0, 0.4):                                                # plastry ananasa
        q = P.punkt(x, wys=0.02)
        cz.append(kula(S, q, 0.17, "a", skala=(1.0, 1.0, 0.3), segm=12, n=5))
        cz.append(kula(S, (q[0] * 1.03, q[1], q[2] + 0.035), 0.13, "y", skala=(1.0, 1.0, 0.3), segm=12, n=5))
        cz.append(kula(S, (q[0] * 1.05, q[1], q[2] + 0.06), 0.042, "yd", skala=(1.0, 1.0, 0.4), segm=8, n=4))
    return AN.rzecz("pas", "Pas z Plastrami Ananasa", "Pineapple Slice Belt", (875, 335, 1100, 455),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def ananas_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="l")
    krata(cz[0], "ad", 0, 45, 7, (0.2, 0.31))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", podeszwa="l")
    return AN.rzecz("buty", "Buty z Łupin", "Pineapple Rind Boots", (1140, 315, 1370, 470),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def ananas():
    return AN.zestaw("Wojownik, Dżungla", [ananas_helm(), ananas_klata(), ananas_rekawice(), ananas_pas(),
                                           ananas_buty()])


# =========================================================================== PAPUZI PIRAT (Wojownik, Dżungla)
# Piracki kapelusz ze złotą lamówką i papugą na rondzie, kamizelka w tęczowe pióra, rękawice z piór, pas z kompasem,
# buty z klamrami. Broń: Pierzasta Szabla, tarcza: Koło Sterowe.
PPI = {"k": "4A3A34", "kd": "2E2420", "kj": "6A5648", "z": "D9A93A", "zj": "F2CE6A", "r": "D8392E",
       "n": "3AA0DC", "y": "F4C63A", "g": "5CBF4A", "o": "F08A2E", "f": "8A5AD0",
       "b": "5A3A22", "bd": "3E2614", "bj": "7A5434", "c": "1E1612",
       "s": "7A4A28", "sd": "54301A", "sj": "9A6638", "w": "F1E8D0", "m": "A9B0B4", "u": "F0A6B4"}
PI = Zestaw("dzungla_pirat", "Papuzi Pirat", "wojownik", ARK_W, PPI, bron="dzungla_pierzasta_szabla",
            tarcza="tarcza_kolo_sterowe", uszy="b")
TECZA = ("r", "o", "y", "g", "n", "f")


def pirat_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "b", "bj", "c", rant="bd", policzki="b", plyty=0)
    cz += SZ.sklepienie(S, "k", "kj", rant="kd")
    cz.append(kula(S, (0, 3.1, -0.03), 1.0, "k", skala=(1.56, 0.08, 1.3), rot=(4, 0, 0), segm=28, n=8,
                   tony=[{"ny": [-1.0, -0.2], "ton": "kd"}, {"ny": [0.75, 1.0], "ton": "kj"}]))          # rondo
    cz.append(SZ.opaska(S, "r", y=3.22, pol=0.07))
    # zadarty przód ronda ze złotą lamówką
    cz.append(kula(S, (0, 3.5, 1.0), 1.0, "z", skala=(1.16, 0.42, 0.07), rot=(-14, 0, 0), segm=20, n=6))
    cz.append(kula(S, (0, 3.47, 1.03), 1.0, "k", skala=(1.08, 0.36, 0.07), rot=(-14, 0, 0), segm=20, n=6,
                   tony=[{"ny": [0.3, 1.0], "ton": "kj"}]))
    X, Z = 1.2, 0.2                                                           # papuga na rondzie
    cz.append(kula(S, (X, 3.42, Z), 0.17, "n", skala=(0.85, 1.25, 0.9), segm=10, n=6))
    cz.append(kula(S, (X, 3.44, Z + 0.1), 0.12, "y", skala=(0.8, 1.2, 0.6), segm=8, n=5))
    cz.append(kula(S, (X, 3.7, Z + 0.04), 0.12, "n", segm=10, n=6, tony=[{"ny": [0.3, 1.0], "ton": "g"}]))
    cz.append(stozek(S, (X, 3.7, Z + 0.13), (X, 3.63, Z + 0.26), 0.05, "c", segm=5))
    cz.append(stozek(S, (X, 3.34, Z - 0.1), (X + 0.04, 3.16, Z - 0.34), 0.07, "r", segm=5))
    return PI.rzecz("helm", "Kapelusz Pirata z Papugą na Rondzie", "Pirate Hat with Parrot", (30, 520, 290, 725),
                    {S: _s("Head", 5000)}, cz, uszy=PI.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def pirat_klata():
    S = "Klata"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="bd", n=3.5)
    cz = [K.bryla()]
    cz += piora(S, K, ("r", "y", "g", "n"))
    cz += piora(S, K, ("o", "y", "g", "f"), tyl=True)
    return PI.rzecz("klata", "Kamizelka w Pióra", "Feathered Vest", (350, 535, 560, 740),
                    {S: _s("UpperTorso", 3800)}, cz, zakrywa=["UpperTorso"])


def pirat_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bd", mankiet_cien="c")
    cz += wachlarz(S, ("r", "o", "y", "g", "n"), dl=0.2, r=0.08)
    cz += wachlarz(S, ("o", "y", "g", "n", "f"), y0=0.94, dl=0.13, r=0.07, katy=(-52, -17, 17, 52), r0=0.31)
    return PI.rzecz("rekawice", "Rękawice z Piór", "Feather Gloves", (620, 555, 835, 705),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def pirat_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla()]
    q = P.przod(0.03)                                                         # kompas
    cz.append(kula(S, q, 0.17, "z", skala=(1.0, 1.0, 0.35), segm=14, n=6, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.04), 0.125, "w", skala=(1.0, 1.0, 0.3), segm=14, n=5))
    cz.append(stozek(S, (q[0], q[1], q[2] + 0.075), (q[0] + 0.03, q[1] + 0.09, q[2] + 0.075), 0.025, "r", segm=4))
    cz.append(stozek(S, (q[0], q[1], q[2] + 0.075), (q[0] - 0.03, q[1] - 0.09, q[2] + 0.075), 0.025, "kd", segm=4))
    return PI.rzecz("pas", "Pas z Kompasem", "Compass Belt", (880, 580, 1095, 690),
                    {S: _s("LowerTorso", 1600)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def pirat_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "s", "sj", "c", mankiet="sj")
    cz[0].setdefault("tony", [])[0:0] = [{"y": [0.19, 0.26], "ton": "sd"}]
    cz.append(kula(SG, (BX, 0.225, 0.29), 0.085, "z", skala=(1.0, 1.0, 0.3), segm=4, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))                   # klamra
    cz += SZ.stopa(SS, "s", "sj", "c", rodzaj="but", podeszwa="sd")
    return PI.rzecz("buty", "Buty z Klamrami", "Buckled Boots", (1135, 550, 1385, 720),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def pirat():
    return PI.zestaw("Wojownik, Dżungla", [pirat_helm(), pirat_klata(), pirat_rekawice(), pirat_pas(), pirat_buty()])


# =========================================================================== POSZUKIWACZ SKARBÓW (Zwiadowca, Dżungla)
# Kapelusz safari z lupą przy rondzie, kamizelka z kieszeniami i zwojami map, rękawice bez palców, pas z kompasem
# i latarką, buty trekkingowe.
PPO = {"a": "C8A96E", "ad": "9C7E48", "aj": "E2C891", "b": "8A6238", "bd": "5E4022", "c": "3A2A14",
       "n": "A8D8F0", "m": "B0B6BA", "md": "7A8286", "w": "E6D2A0", "wd": "BFA872",
       "s": "9A6234", "sd": "6C4220", "sj": "BC8250",
       "g": "3A3F3A", "gd": "262A26", "gj": "565C56", "p": "7A8A62", "y": "E0B84A", "yd": "B08A28",
       "o": "9A8448", "od": "6E5C2E", "oj": "B8A266", "u": "F0A6B4"}
PO = Zestaw("dzungla_poszukiwacz", "Poszukiwacz Skarbów", "zwiadowca", ARK_Z, PPO)


def poszukiwacz_helm():
    S = "Helm"
    cz = kapelusz_plaski(S, "a", "aj", "ad", wstega="b", rondo=1.5, a=0.98, wys=3.84)
    X, Z = -1.22, 0.62                                                        # lupa na sznurku przy rondzie
    cz.append(loft(S, [(X, 3.18, Z), (X, 2.98, Z)], 0.015, 0.015, "bd", segm=5, kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, (X, 2.84, Z), 0.14, "m", skala=(1.0, 1.0, 0.3), segm=12, n=5, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(kula(S, (X, 2.84, Z + 0.02), 0.1, "n", skala=(1.0, 1.0, 0.35), segm=12, n=5))
    return PO.rzecz("helm", "Kapelusz z Lupą przy Rondzie", "Magnifier Hat", (30, 35, 315, 300),
                    {S: _s("Head", 3600)}, cz, uszy=PO.uszy, **HAT_KW)


def poszukiwacz_klata():
    S = "Klata"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="bd", n=3.5)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.86), (0.0, 1.5), (0.0, 1.0)], "bd", s0=0.03, grub=0.016))
    for x, y, r in ((-0.4, 1.62, 0.15), (0.4, 1.62, 0.15)):                   # kieszenie na piersi
        cz.append(K.guz(S, x, y, r, "ad", plaski=0.3, segm=8, n=6))
        cz.append(K.guz(S, x, y + r * 0.5, r * 0.75, "aj", plaski=0.3, segm=8, n=6, wys=0.02))
    for x in (-0.52, -0.2, 0.2, 0.52):                                        # ładownice u dołu
        cz.append(K.guz(S, x, 1.16, 0.13, "s", plaski=0.45, segm=8, n=6, tony=[{"ny": [0.2, 1.0], "ton": "sj"}]))
    for x, y, dx in ((0.44, 1.66, 0.1), (0.32, 1.66, -0.04), (-0.56, 1.2, -0.1)):   # zwoje map
        q = K.punkt(x, y, 0.07)
        cz.append(loft(S, [q, (q[0] + dx, q[1] + 0.34, q[2] + 0.03)], 0.055, 0.055, "w", segm=8,
                       konce=("plaski", "plaski"), tony=[{"t": [0.86, 1.0], "ton": "wd"}], bez_decymacji=True))
    return PO.rzecz("klata", "Kamizelka z Kieszeniami na Mapy", "Map Pocket Vest", (340, 35, 620, 300),
                    {S: _s("UpperTorso", 3600)}, cz, zakrywa=["UpperTorso"])


def poszukiwacz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="gd", mankiet_cien="c")
    cz.append(kula(S, SZ.na_dloni(0.02, 0.03, 0.0), 0.12, "p", skala=(1.0, 0.9, 0.3), segm=8, n=6))       # łata
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, SZ.na_dloni(dx, -0.2, -0.03), 0.065, "u", segm=6, n=5))                         # palce
    return PO.rzecz("rekawice", "Rękawice bez Palców", "Fingerless Gloves", (655, 80, 945, 275),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def poszukiwacz_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()] + P.klamra("m", "md")
    q = P.punkt(-0.5, wys=0.1)                                                # kompas na łańcuszku
    cz.append(loft(S, [(q[0], 0.7, q[2] - 0.04), (q[0], 0.56, q[2])], 0.015, 0.015, "md", segm=5, kopula=0.5,
                   bez_decymacji=True))
    cz.append(kula(S, (q[0], 0.44, q[2]), 0.13, "m", skala=(1.0, 1.0, 0.35), segm=12, n=5, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(kula(S, (q[0], 0.44, q[2] + 0.03), 0.095, "w", skala=(1.0, 1.0, 0.3), segm=12, n=5))
    q = P.punkt(0.52, wys=0.1)                                                # latarka
    cz.append(walec(S, (q[0], 0.4, q[2]), 0.05, 0.24, "y", tony=[{"ny": [-1.0, -0.3], "ton": "yd"}], segm=10))
    cz.append(walec(S, (q[0], 0.33, q[2]), 0.075, 0.08, "m", segm=10))
    return PO.rzecz("pas", "Pas z Kompasem i Latarką", "Compass and Flashlight Belt", (980, 70, 1260, 285),
                    {S: _s("LowerTorso", 1800)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def poszukiwacz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "o", "oj", "c", mankiet="od")
    for y in (0.22, 0.29, 0.36):                                              # sznurowadła
        cz.append(loft(SG, [(BX - 0.11, y, 0.283), (BX, y + 0.02, 0.295), (BX + 0.11, y, 0.283)], 0.014, 0.014, "aj",
                       segm=4, kopula=0.5, bez_decymacji=True))
    cz += SZ.stopa(SS, "o", "oj", "c", rodzaj="but", podeszwa="bd")
    return PO.rzecz("buty", "Buty Trekkingowe", "Hiking Boots", (1280, 55, 1565, 295),
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def poszukiwacz():
    return PO.zestaw("Zwiadowca, Dżungla", [poszukiwacz_helm(), poszukiwacz_klata(), poszukiwacz_rekawice(),
                                            poszukiwacz_pas(), poszukiwacz_buty()])


# =========================================================================== BANANOWY ŁUCZNIK (Zwiadowca, Dżungla)
# Opaska z liści banana, kurtka z liści bananowca przewiązana sznurkiem, rękawice ze skórki banana, pleciony pas
# z kiścią bananów, łapcie z łyka owinięte pnączem.
PBA = {"l": "5AA83C", "ld": "3A7A28", "lj": "86CC5A", "t": "C8B060", "td": "9A8438", "c": "1E3A14",
       "y": "F2D23A", "yd": "C8A61E", "yj": "FBE87A", "k": "6A5A2A",
       "s": "A9834F", "sd": "775A30", "sj": "CBA670", "b": "7A5A38", "bd": "54391E", "bj": "9C7A52", "v": "6E9A3C",
       "u": "F0A6B4"}
BA = Zestaw("dzungla_banan", "Bananowy Łucznik", "zwiadowca", ARK_Z, PBA, uszy="l")


def banan_helm():
    # ikona: opaska z liścia dookoła głowy (bez czapki) z postrzępionymi końcami liścia
    S = "Helm"
    cz = [SZ.obrecz(S, "l", y0=3.0, y1=3.3, jasny="lj",
                    tony=[{"y": [3.0, 3.045], "ton": "ld"}, {"y": [3.15, 3.175], "ton": "ld"}])]
    for i, kat in enumerate(range(0, 360, 30)):                               # końce liścia nad opaską
        k = math.radians(kat)
        q = SZ.kopula_pkt(kat, 0.0, 0.03)
        cz.append(SZ.lisc(S, (q[0], 3.24, q[2]), (q[0] * 0.965, 3.5 + 0.09 * (i % 2), q[2] * 0.965), 0.21,
                          ("l", "lj", "ld")[i % 3], szer=(-math.sin(k), 0.0, -math.cos(k)), grub=0.03))
    return BA.rzecz("helm", "Opaska z Liścia Banana", "Banana Leaf Headband", (55, 350, 285, 515),
                    {S: _s("Head", 2800)}, cz, uszy=BA.uszy, **OPASKA_KW)


def banan_klata():
    S = "Klata"
    K = SZ.Kirys(S, "l", "lj", rabek="ld", kolnierz="ld", n=3.5)
    cz = [K.bryla()]
    for tyl in (False, True):
        cz += piora(S, K, ("l", "t", "lj", "t"), ys=(1.78, 1.52, 1.26), xs=(0.26, 0.52), dl=0.3, r=0.13, tyl=tyl)
    cz.append(K.zyla(S, [(-0.5, 1.8), (-0.2, 1.56), (0.12, 1.3), (0.44, 1.06)], "s", s0=0.03, grub=0.022, wys=0.09))
    cz.append(K.zyla(S, [(0.5, 1.8), (0.2, 1.56), (-0.12, 1.3), (-0.44, 1.06)], "sd", s0=0.03, grub=0.022, wys=0.085))
    cz.append(kula(S, K.punkt(0.0, 1.44, 0.11), 0.06, "s", segm=6, n=5))
    cz += fredzle(S, K, 0.98, "l", dl=0.22, r=0.12, jasny="t")
    return BA.rzecz("klata", "Kurtka z Liści Bananowca", "Banana Leaf Jacket", (325, 320, 630, 590),
                    {S: _s("UpperTorso", 3800)}, cz, zakrywa=["UpperTorso"])


def banan_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "y", "yj", "yd", mankiet="yd", mankiet_cien="k", pasy=False)
    cz += wachlarz(S, ("y", "yj", "y"), dl=0.2, r=0.09, katy=(-60, -20, 20, 60))
    for dx in (-0.12, 0.12):
        cz.append(loft(S, [SZ.na_dloni(dx, -0.18, 0.0), SZ.na_dloni(dx * 0.8, 0.12, 0.0)], 0.012, 0.022, "yd", segm=4,
                       szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    return BA.rzecz("rekawice", "Rękawice ze Skórki Banana", "Banana Peel Gloves", (650, 345, 950, 580),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def banan_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"kat": [k, k + 9], "ton": "sd"} for k in range(0, 360, 20)])]
    p = P.punkt(0.5, wys=0.08)                                                # kiść bananów
    X, Z = p[0], p[2]
    cz.append(kula(S, (X, 0.7, Z), 0.06, "k", segm=6, n=5))
    for dx, dz in ((-0.14, 0.0), (-0.05, 0.07), (0.05, 0.08), (0.14, 0.02)):
        cz.append(loft(S, [(X + dx * 0.3, 0.68, Z + dz * 0.4), (X + dx * 0.9, 0.52, Z + dz + 0.05),
                           (X + dx * 1.15, 0.36, Z + dz + 0.02)], [0.04, 0.07, 0.035], [0.04, 0.07, 0.035], "y", segm=8,
                       kopula=0.7, ile=5, tony=[{"t": [0.9, 1.0], "ton": "k"}, {"ny": [0.4, 1.0], "ton": "yj"}],
                       bez_decymacji=True))
    return BA.rzecz("pas", "Pas z Kiścią Bananów", "Banana Bunch Belt", (980, 360, 1265, 555),
                    {S: _s("LowerTorso", 1800)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def banan_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c")
    cz[0].setdefault("tony", [])[0:0] = ([{"y": [y, y + 0.025], "ton": "v"} for y in (0.24, 0.33, 0.42)] +
                                         [{"kat": [k, k + 6], "ton": "bd"} for k in range(10, 360, 40)])
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", podeszwa="bd")
    for z in (0.24, 0.5):                                                     # pnącza przez stopę
        cz.append(loft(SS, [(BX - 0.24, 0.2, z), (BX, 0.31, z + 0.02), (BX + 0.24, 0.2, z)], 0.025, 0.035, "v", segm=5,
                       szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    return BA.rzecz("buty", "Łapcie z Łyka", "Bast Shoes", (1280, 340, 1565, 585),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def banan():
    return BA.zestaw("Zwiadowca, Dżungla", [banan_helm(), banan_klata(), banan_rekawice(), banan_pas(), banan_buty()])


# =========================================================================== TĘCZOWA PAPUGA (Zwiadowca, Dżungla)
# Kaptur-papuga z dziobem nad czołem i grzebieniem (twarz kota odsłonięta), pierzasta peleryna, pierzaste rękawice,
# pas z wiszącymi piórami, buty w piórach z ptasią łapą.
PPA = {"r": "E0402E", "rd": "B02A1E", "o": "F08A2E", "y": "F4C63A", "g": "4CB84A", "n": "3A9ADC", "f": "7A52C8",
       "k": "F2B63A", "kd": "C88A1E", "w": "F6F2E8", "c": "1E1612",
       "b": "7A4A28", "bd": "54301A", "m": "A9B0B4", "md": "767E82",
       "t": "B88A4A", "td": "8A6230", "tj": "D6AC6A", "p": "F1E8D0", "u": "F0A6B4"}
PA = Zestaw("dzungla_papuga", "Tęczowa Papuga", "zwiadowca", ARK_Z, PPA, uszy="r")


def papuga_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "r", "o", "c", rant="y", szpic=0.0)
    cz[0]["tony"][0:0] = [{"y": [1.9, 2.22], "ton": "n"}, {"y": [2.22, 2.5], "ton": "g"}, {"y": [2.5, 2.74], "ton": "y"}]
    cz.append(stozek(S, (0, 3.36, 0.8), (0, 3.08, 1.38), 0.27, "k", segm=10, tony=[{"t": [0.7, 1.0], "ton": "kd"}]))   # dziób
    for zn in (1, -1):                                                        # oczy
        cz.append(kula(S, (0.56 * zn, 3.5, 0.74), 0.2, "w", skala=(1.0, 1.0, 0.6), segm=12, n=6))
        cz.append(kula(S, (0.58 * zn, 3.5, 0.84), 0.09, "c", skala=(1.0, 1.0, 0.5), segm=8, n=5))
        cz.append(SZ.lisc(S, (0.5 * zn, 3.66, -0.2), (0.88 * zn, 4.08, -0.42), 0.16, "n", szer=(0, 0, 1),
                          grub=0.045))                                    # boczne pióra
    for z0, z1, h, ton in ((0.26, 0.12, 0.72, "r"), (0.02, -0.26, 0.66, "o"), (-0.24, -0.62, 0.5, "y")):   # grzebień
        cz.append(SZ.lisc(S, (0, 3.62, z0), (0, 3.66 + h, z1), 0.21, ton, szer=(1, 0, 0), grub=0.06))
    return PA.rzecz("helm", "Czapka z Grzebieniem Papugi", "Parrot Crest Cap", (45, 570, 280, 880),
                    {S: _s("Head", 5000)}, cz, uszy=PA.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def papuga_klata():
    # ikona: peleryna z piór — czerwony kołnierz i warstwy piór od czerwieni po błękit
    S = "Klata"
    K = SZ.Kirys(S, "r", "o", rabek="n", kolnierz="rd", n=3.5)
    cz = [K.bryla()]
    cz += piora(S, K, ("r", "o", "y", "g", "n"), ys=(1.8, 1.62, 1.44, 1.26, 1.08), xs=(0.14, 0.32, 0.5, 0.66),
                dl=0.24, r=0.085)
    cz += fredzle(S, K, 0.98, "n", dl=0.2, r=0.1, jasny="f")
    P = SZ.Plaszcz(ton="r", jasny=None, rant=None, ile=9, szpic=True, fala=0.12, dol=0.48,
                   tony=[{"y": [1.34, 1.58], "ton": "o"}, {"y": [1.1, 1.34], "ton": "y"},
                         {"y": [0.86, 1.1], "ton": "g"}, {"y": [0.0, 0.86], "ton": "n"}])
    cz += P.czesci()
    cz.append(SZ.zwoj_kaptura(S, "r", "o"))
    siatki = {S: _s("UpperTorso", 3400)}
    siatki.update(P.siatki(budzet=(1300, 1500)))
    return PA.rzecz("klata", "Pierzasta Peleryna", "Feathered Cape", (335, 615, 630, 870), siatki, cz,
                    zakrywa=["UpperTorso"])


def papuga_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "y", "n", mankiet="n", mankiet_cien="f", pasy=False)
    cz.append(kula(S, SZ.na_dloni(0.0, 0.0, 0.0), 0.15, "y", skala=(1.0, 1.0, 0.3), segm=8, n=6))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.0, 0.03), 0.09, "r", skala=(1.0, 1.0, 0.3), segm=8, n=6))
    cz += wachlarz(S, ("r", "o", "y", "g", "n"), dl=0.2, r=0.08)
    return PA.rzecz("rekawice", "Pierzaste Rękawice", "Feathered Gloves", (670, 635, 935, 860),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def papuga_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()] + P.klamra("m", "md")
    for i, x in enumerate((-0.64, -0.46, -0.28, 0.28, 0.46, 0.64)):           # wiszące pióra
        q = P.punkt(x, wys=0.06)
        ton = TECZA[i % len(TECZA)]
        cz.append(kula(S, (q[0], 0.66, q[2]), 0.035, "y", segm=6, n=4))
        cz.append(SZ.lisc(S, (q[0], 0.65, q[2]), (q[0] * 1.03, 0.33 + 0.04 * (i % 2), q[2] + 0.03), 0.085, ton,
                          szer=(1, 0, 0), grub=0.028))
    return PA.rzecz("pas", "Pas z Piórami", "Feather Belt", (965, 650, 1250, 860),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def papuga_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "r", "o", "c")
    cz[0].setdefault("tony", [])[0:0] = [{"y": [0.34, 0.43], "ton": "o"}, {"y": [0.26, 0.34], "ton": "y"},
                                         {"y": [0.2, 0.26], "ton": "g"}, {"y": [0.1, 0.2], "ton": "n"}]
    for i, kat in enumerate(range(0, 360, 45)):                               # końcówki piór nad stopą
        k = math.radians(kat)
        q = (BX + 0.28 * math.cos(k), 0.24, 0.28 * math.sin(k))
        cz.append(SZ.lisc(SG, q, (BX + 0.35 * math.cos(k), 0.12, 0.35 * math.sin(k)), 0.11, ("n", "f")[i % 2],
                          szer=(-math.sin(k), 0.0, math.cos(k)), grub=0.03))
    cz += SZ.stopa(SS, "t", "tj", "c", rodzaj="lapa", podeszwa="td")
    cz += SZ.pazury_stopy(SS, "p", "w")
    return PA.rzecz("buty", "Buty z Pazurkami", "Clawed Boots", (1275, 635, 1570, 880),
                    {SG: _s("LeftLowerLeg", 1200, para="x"), SS: _s("LeftFoot", 1300, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def papuga():
    return PA.zestaw("Zwiadowca, Dżungla", [papuga_helm(), papuga_klata(), papuga_rekawice(), papuga_pas(),
                                            papuga_buty()])


# =========================================================================== INFLUENCER DŻUNGLI (Mag, Dżungla)
# Panama z okularami na czole, hawajska koszula w gwiazdki, rękawiczki do ekranu, pas z powerbankiem, klapki
# w gwiazdki.
PIN = {"a": "C8A678", "ad": "9A7A4E", "aj": "E2C69C", "c": "2A1E12", "k": "22262C", "kj": "5A6470",
       "o": "F09A3A", "od": "C87420", "oj": "FFBE6A", "y": "F6DC5A",
       "t": "7CC8C8", "td": "52A0A0", "tj": "A6E4E0",
       "b": "7A4A28", "bd": "54301A", "bj": "9A6638", "m": "A9B0B4", "md": "767E82", "n": "4A7AC0", "nd": "2E5490",
       "f": "3E7AC8", "fd": "2A569A", "fj": "6AA0E4", "g": "5CC8B0", "u": "F0A6B4"}
IN = Zestaw("dzungla_influencer", "Influencer Dżungli", "mag", ARK_M, PIN)


def influencer_helm():
    S = "Helm"
    cz = kapelusz_plaski(S, "a", "aj", "ad", wstega="ad", rondo=1.42, a=0.98, wys=3.8)
    for zn in (1, -1):                                                        # okulary na czole
        cz.append(kula(S, (0.3 * zn, 3.54, 0.9), 0.21, "k", skala=(1.15, 0.78, 0.3), segm=10, n=6,
                       tony=[{"ny": [0.35, 1.0], "ton": "kj"}]))
        cz.append(loft(S, [(0.52 * zn, 3.56, 0.86), (0.9 * zn, 3.5, 0.3)], 0.022, 0.022, "k", segm=5, kopula=0.5,
                       bez_decymacji=True))
    cz.append(kula(S, (0.0, 3.56, 0.93), 0.05, "k", skala=(1.6, 0.7, 0.6), segm=6, n=4))
    return IN.rzecz("helm", "Panama z Okularami na Czole", "Panama with Sunglasses", (55, 55, 275, 180),
                    {S: _s("Head", 3600)}, cz, uszy=IN.uszy, **HAT_KW)


def influencer_klata():
    S, SRG = "Szata", "Rekaw_Gora"
    K = SZ.Kirys(S, "o", "oj", rabek="od", kolnierz="oj", n=3.4)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.5), (0.0, 1.0)], "od", s0=0.022, grub=0.014))
    for y in (1.66, 1.42, 1.18):                                              # guziki
        cz.append(kula(S, K.punkt(0.0, y, 0.035), 0.03, "oj", segm=6, n=4))
    for tyl in (False, True):                                                 # gwiazdki
        for x, y in ((-0.44, 1.68), (0.4, 1.56), (-0.3, 1.34), (0.5, 1.22), (-0.52, 1.1), (0.24, 1.76), (0.2, 1.08)):
            cz.append(K.guz(S, x, y, 0.07, "y", tyl=tyl, plaski=0.3, segm=5, n=4))
    cz += SZ.rekaw_gora(SRG, "o", "oj", "od")
    return IN.rzecz("klata", "Hawajska Koszula w Gwiazdki", "Starry Hawaiian Shirt", (325, 20, 565, 215),
                    {S: _s("UpperTorso", 3400), SRG: _s("LeftUpperArm", 600, para="x")}, cz, **SZATA_KW)


def influencer_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "t", "tj", "td", mankiet="td", mankiet_cien="c", pasy=False)
    for dx in (-0.16, 0.0, 0.16):                                             # opuszki do ekranu
        cz.append(kula(S, SZ.na_dloni(dx, -0.19, -0.03), 0.06, "tj", segm=6, n=5))
    return IN.rzecz("rekawice", "Rękawiczki do Ekranu", "Touchscreen Gloves", (615, 50, 820, 185),
                    {S: _s("LeftHand", 1100, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def influencer_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()] + P.klamra("m", "md")
    q = P.punkt(0.55, wys=0.1)                                                # powerbank na kółku
    cz.append(loft(S, [(q[0], 0.72, q[2] - 0.04), (q[0], 0.64, q[2])], 0.015, 0.015, "m", segm=5, kopula=0.5,
                   bez_decymacji=True))
    cz.append(kula(S, (q[0], 0.5, q[2]), 0.17, "n", skala=(0.72, 1.0, 0.36), segm=8, n=8, tony=[{"ny": [-1.0, -0.3], "ton": "nd"}]))
    cz.append(kula(S, (q[0], 0.5, q[2] + 0.055), 0.04, "y", skala=(0.7, 1.4, 0.4), segm=6, n=4))
    q = P.punkt(-0.55, wys=0.08)                                              # kieszonka
    cz.append(kula(S, (q[0], 0.7, q[2]), 0.14, "b", skala=(0.9, 1.0, 0.6), segm=8, n=6, tony=[{"ny": [0.2, 1.0], "ton": "bj"}]))
    return IN.rzecz("pas", "Pas z Powerbankiem", "Power Bank Belt", (870, 65, 1080, 165),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def influencer_buty():
    # ikona: klapki — podeszwa, dwa paski w „V” i goła łapa (wcześniej wyszły zakryte pantofle)
    SS = "But_Stopa"
    cz = [loft(SS, [(BX, 0.035, -0.27), (BX, 0.035, -0.05), (BX, 0.035, 0.25), (BX, 0.035, 0.52), (BX, 0.035, 0.75)],
               [0.24, 0.31, 0.325, 0.325, 0.27], [0.045, 0.047, 0.047, 0.047, 0.045], "f", n=2.8, segm=20, kopula=0.5,
               ile=9, tony=[{"ny": [0.55, 1.0], "ton": "fj"}, {"ny": [-1.0, -0.6], "ton": "fd"}])]
    for zn in (1, -1):                                                        # paski klapka
        # 24.12.2026: pasek leży na łapie nowych kotów v3 (bok łapy jest zaokrąglony; wcześniej odstawał o 0,07 studa)
        cz.append(loft(SS, [(BX, 0.195, 0.52), (BX + 0.16 * zn, 0.2, 0.32), (BX + 0.262 * zn, 0.14, 0.13),
                            (BX + 0.29 * zn, 0.06, 0.02)], 0.042, 0.03, "g", segm=6, szer=(0, 0, 1), kopula=0.5, ile=7,
                       bez_decymacji=True))
        cz.append(kula(SS, (BX + 0.16 * zn, 0.23, 0.32), 0.05, "y", skala=(1.0, 0.4, 1.0), segm=5, n=4))   # gwiazdka
    cz.append(kula(SS, (BX, 0.2, 0.52), 0.055, "g", segm=6, n=4))             # kołek między palcami
    for dx, z in ((-0.2, -0.12), (0.2, -0.16), (0.0, 0.7)):                   # gwiazdki na podeszwie
        cz.append(kula(SS, (BX + dx, 0.082, z), 0.05, "y", skala=(1.0, 0.3, 1.0), segm=5, n=4))
    return IN.rzecz("buty", "Klapki w Gwiazdki", "Starry Flip-Flops", (1130, 65, 1345, 190),
                    {SS: _s("LeftFoot", 1100, para="x")}, cz, przechodzi=["^Lapa", "^Palec"], glowna=SS)


def influencer():
    return IN.zestaw("Mag, Dżungla", [influencer_helm(), influencer_klata(), influencer_rekawice(), influencer_pas(),
                                      influencer_buty()])


# =========================================================================== KOKOSOWY SZAMAN (Mag, Dżungla)
# Czapka z połówki kokosa, szata z włókna kokosa przewiązana sznurem, rękawice z łupin, pas z kokosowymi miseczkami,
# sandały z kory.
PKS = {"k": "6E4A2A", "kd": "4A301A", "kj": "8E6840", "c": "2A1A0C",
       "w": "A87A48", "wd": "7E5A30", "wj": "C89A64", "s": "B89A62", "sd": "8A7040",
       "i": "E8DCC0", "id": "C4B490", "b": "6A4A2C", "bd": "48301A", "bj": "8A6844", "u": "F0A6B4"}
KS = Zestaw("dzungla_kokos", "Kokosowy Szaman", "mag", ARK_M, PKS, uszy="k")


def kokos_helm():
    S = "Helm"
    cz = SZ.sklepienie(S, "k", "kj", rant="kd")
    for kat, t in ((255, 0.62), (285, 0.62), (270, 0.8)):                     # trzy oczka kokosa
        cz.append(kula(S, SZ.kopula_pkt(kat, t, -0.01), 0.07, "kd", skala=(1.0, 0.6, 1.0), segm=8, n=4))
    for i, kat in enumerate(range(8, 360, 24)):                               # włókna przy brzegu — płaskie kosmyki
        k = math.radians(kat)
        p, q = SZ.kopula_pkt(kat, 0.1, 0.0), SZ.kopula_pkt(kat + 4, 0.0, 0.05)
        cz.append(SZ.lisc(S, p, (q[0], q[1] - 0.11, q[2]), 0.075, ("w", "wd")[i % 2],
                          szer=(-math.sin(k), 0.0, -math.cos(k)), grub=0.022))
    return KS.rzecz("helm", "Czapka z Połówki Kokosa", "Coconut Half Cap", (82, 203, 252, 312),
                    {S: _s("Head", 3400)}, cz, uszy=KS.uszy, **HAT_KW)


def kokos_klata():
    S = "Szata"
    K = SZ.Kirys(S, "w", "wj", rabek="wd", kolnierz="wd", n=3.2,
                 tony=[{"y": [y, y + 0.022], "ton": "wd"} for y in (1.1, 1.34, 1.52, 1.7)])
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.3, 1.86), (0.1, 1.6), (-0.16, 1.3)], "wd", s0=0.03, grub=0.018))             # zakładka szaty
    for tyl in (False, True):                                                 # sznur w pasie
        cz.append(K.zyla(S, [(-0.72, 1.2), (-0.3, 1.2), (0.3, 1.2), (0.72, 1.2)], "s", s0=0.045, grub=0.03, tyl=tyl))
    cz.append(kula(S, K.punkt(0.1, 1.2, 0.05), 0.07, "sd", segm=6, n=5))
    cz += piora(S, K, ("wj", "wd", "wj"), ys=(1.74, 1.52, 1.07), xs=(0.24, 0.45, 0.64), dl=0.2, r=0.07)   # kosmyki włókna
    cz += szata_dodatki("w", "wj", rant="wd", spod="c", pas_przod="wd")
    return KS.rzecz("klata", "Szata z Włókna Kokosa", "Coconut Fiber Robe", (350, 212, 540, 359), szata_siatki(), cz,
                    **SZATA_KW)


def kokos_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "wj", "wd", mankiet="wd", mankiet_cien="c")
    cz += wachlarz(S, ("w", "wd", "wj"), dl=0.14, r=0.08)
    cz += wachlarz(S, ("wd", "w", "wj"), y0=0.92, dl=0.1, r=0.07, katy=(-50, -15, 20, 55), r0=0.31)
    return KS.rzecz("rekawice", "Rękawice z Łupin", "Coconut Husk Gloves", (610, 205, 815, 340),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def kokos_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    for x in (-0.42, 0.0, 0.42):                                              # kokosowe miseczki
        q = P.punkt(x, wys=0.04)
        cz.append(kula(S, q, 0.18, "k", skala=(1.0, 0.82, 0.5), segm=12, n=6, tony=[{"ny": [-1.0, -0.2], "ton": "kd"}]))
        cz.append(kula(S, (q[0] * 1.04, q[1] + 0.01, q[2] + 0.06), 0.125, "i", skala=(1.0, 0.8, 0.35), segm=12, n=5,
                       tony=[{"ny": [-1.0, -0.1], "ton": "id"}]))
    return KS.rzecz("pas", "Pas z Kokosowymi Miseczkami", "Coconut Bowl Belt", (870, 215, 1080, 315),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def kokos_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "b", "bj", "c", rodzaj="but", podeszwa="bd")
    cz[0].setdefault("tony", [])[0:0] = [{"kat": [k, k + 8], "ton": "bd"} for k in range(0, 360, 36)]     # słoje kory
    for z in (0.2, 0.46):
        cz.append(loft(SS, [(BX - 0.24, 0.2, z), (BX, 0.31, z + 0.02), (BX + 0.24, 0.2, z)], 0.03, 0.07, "bd", segm=5,
                       szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    return KS.rzecz("buty", "Sandały z Kory", "Bark Sandals", (1125, 225, 1345, 325),
                    {SS: _s("LeftFoot", 1100, para="x")}, cz, zakrywa=STOPY_ZAKRYWA, glowna=SS)


def kokos():
    return KS.zestaw("Mag, Dżungla", [kokos_helm(), kokos_klata(), kokos_rekawice(), kokos_pas(), kokos_buty()])


# =========================================================================== PAPUZI WRÓŻBITA (Mag, Dżungla)
# Biały turban z czerwonym klejnotem i papuzimi piórami, pierzasta szata, rękawice z kolorowych piór, pas
# z dzwoneczkami, pantofle z piórami.
PWR = {"w": "F1ECE0", "wd": "CDC6B4", "wj": "FFFFFF", "z": "D9A93A", "zj": "F2CE6A", "zd": "A87A1E",
       "r": "D8392E", "o": "F08A2E", "y": "F4C63A", "g": "4CB84A", "n": "3A9ADC", "f": "7A52C8",
       "b": "5A3A22", "bd": "3E2614", "bj": "7A5434", "c": "1E1612", "s": "7A4A28", "sd": "54301A",
       "t": "B88A5A", "td": "8A6238", "tj": "D4AA78", "u": "F0A6B4"}
WR = Zestaw("dzungla_wrozbita", "Papuzi Wróżbita", "mag", ARK_M, PWR, uszy="w")


def wrozbita_helm():
    S = "Helm"
    cz = SZ.sklepienie(S, "w", "wj", rant="wd")
    cz.append(kula(S, (0, 3.32, -0.02), 1.0, "w", skala=(1.25, 0.25, 1.13), rot=(0, 0, 9), segm=24, n=7,
                   tony=[{"ny": [-1.0, -0.3], "ton": "wd"}, {"ny": [0.5, 1.0], "ton": "wj"}]))            # zwoje turbanu
    cz.append(kula(S, (0, 3.52, -0.02), 1.0, "w", skala=(1.12, 0.22, 1.02), rot=(0, 0, -10), segm=24, n=7,
                   tony=[{"ny": [-1.0, -0.3], "ton": "wd"}, {"ny": [0.5, 1.0], "ton": "wj"}]))
    q = (0.0, 3.4, 1.12)                                                      # klejnot w złotej oprawie
    cz.append(kula(S, q, 0.15, "z", skala=(0.85, 1.1, 0.4), segm=10, n=5, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.04), 0.09, "r", skala=(0.85, 1.1, 0.5), segm=8, n=5))
    for dx, h, ton in ((0.0, 0.95, "n"), (0.26, 0.8, "r"), (-0.26, 0.8, "y"), (0.46, 0.56, "g"), (-0.46, 0.56, "o")):   # pióra
        cz.append(SZ.lisc(S, (dx * 0.3, 3.52, 0.84), (dx, 3.6 + h, 0.66), 0.17, ton, szer=(1, 0, 0), grub=0.05))
    return WR.rzecz("helm", "Turban z Piórami Papugi", "Parrot Feather Turban", (80, 313, 250, 503),
                    {S: _s("Head", 4200)}, cz, uszy=WR.uszy, **HAT_KW)


def wrozbita_klata():
    S = "Szata"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="bd", n=3.2)
    cz = [K.bryla()]
    cz += piora(S, K, ("r", "o", "y", "g", "n"), ys=(1.8, 1.62, 1.44, 1.26, 1.08), xs=(0.3, 0.47, 0.63))
    cz += piora(S, K, ("f", "n", "g", "y", "o"), ys=(1.8, 1.62, 1.44, 1.26, 1.08), xs=(0.12, 0.3, 0.47, 0.63), tyl=True)
    cz += szata_dodatki("b", "bj", rant="f", spod="c", pas_przod="bd")
    return WR.rzecz("klata", "Pierzasta Szata", "Feathered Robe", (345, 361, 548, 527), szata_siatki(3600), cz,
                    **SZATA_KW)


def wrozbita_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bd", mankiet_cien="c")
    cz += wachlarz(S, ("y", "o", "r", "o", "y"), dl=0.2, r=0.08)
    cz += wachlarz(S, ("g", "n", "f", "n"), y0=0.94, dl=0.13, r=0.07, katy=(-52, -17, 17, 52), r0=0.31)
    return WR.rzecz("rekawice", "Rękawice z Kolorowych Piór", "Colorful Feather Gloves", (610, 370, 815, 505),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def wrozbita_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla()]
    for x in (-0.6, -0.36, -0.12, 0.12, 0.36, 0.6):                           # dzwoneczki
        q = P.punkt(x, wys=0.14)
        cz.append(loft(S, [(q[0], 0.7, q[2] - 0.08), (q[0], 0.6, q[2])], 0.014, 0.014, "zd", segm=4, kopula=0.5,
                       bez_decymacji=True))
        cz.append(kula(S, (q[0], 0.54, q[2]), 0.075, "z", segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "zj"}]))
        cz.append(kula(S, (q[0], 0.47, q[2]), 0.025, "zd", segm=5, n=4))
    return WR.rzecz("pas", "Pas z Dzwoneczkami", "Bell Belt", (855, 360, 1095, 480),
                    {S: _s("LowerTorso", 1800)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def wrozbita_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "t", "tj", "c", rodzaj="but", podeszwa="td")
    for dx, h, ton in ((0.0, 0.34, "n"), (0.12, 0.28, "r"), (-0.12, 0.28, "y")):                          # pióra
        cz.append(SZ.lisc(SS, (BX + dx * 0.4, 0.25, 0.46), (BX + dx, 0.3 + h, 0.3), 0.085, ton, szer=(1, 0, 0),
                          grub=0.03))
    return WR.rzecz("buty", "Pantofle z Piórami", "Feathered Slippers", (1125, 380, 1345, 495),
                    {SS: _s("LeftFoot", 1100, para="x")}, cz, zakrywa=STOPY_ZAKRYWA, glowna=SS)


def wrozbita():
    return WR.zestaw("Mag, Dżungla", [wrozbita_helm(), wrozbita_klata(), wrozbita_rekawice(), wrozbita_pas(),
                                      wrozbita_buty()])


# =========================================================================== KAPŁAN SŁOŃCA (Mag, Dżungla, epicki)
# Złota tiara z tarczą słońca i jadeitem, złota szata z zieloną lamówką i medalionem słońca, rękawice ze złotymi
# pierścieniami, szarfa z jadeitowym krążkiem, sandały z jadeitem.
PKP = {"z": "E0B03A", "zd": "B08420", "zj": "F8DC6E", "c": "4A3208", "j": "3CAA6A", "jd": "247A46", "jj": "7CD89A",
       "a": "D8B848", "ad": "B0922E", "aj": "F0D878", "w": "F0E6C0",
       "o": "D8703A", "od": "A84E22", "oj": "F09A5E", "u": "F0A6B4"}
KP = Zestaw("dzungla_kaplan_slonca", "Kapłan Słońca", "mag", ARK_M, PKP, rzadkosc="epicki", uszy="z")


def _slonce(S, p, r, ile=8, dl=None, ton="z", jasny="zj"):
    """Tarcza słońca w płaszczyźnie XY z promieniami (płaskie, jak na ikonie)."""
    dl = dl or r * 0.75
    wyn = [kula(S, p, r, jasny, skala=(1.0, 1.0, 0.45), segm=12, n=6, tony=[{"ny": [-1.0, -0.2], "ton": ton}])]
    for i in range(ile):
        k = 2.0 * math.pi * i / ile + 0.3
        c, s_ = math.cos(k), math.sin(k)
        wyn.append(SZ.lisc(S, (p[0] + r * 0.75 * c, p[1] + r * 0.75 * s_, p[2]),
                           (p[0] + (r + dl) * c, p[1] + (r + dl) * s_, p[2]), r * 0.36, ton, szer=(-s_, c, 0.0),
                           grub=r * 0.16))
    return wyn


def kaplan_slonca_helm():
    # ikona: złota korona — szeroka obręcz z jadeitem, zęby korony i duża tarcza słońca nad czołem
    S = "Helm"
    W = 3.52
    cz = SZ.sklepienie(S, "z", "zj", rant=None, wys=W)
    cz.append(SZ.obrecz(S, "zd", y0=3.0, y1=3.3, jasny="z", a=1.2, b=1.08,
                        tony=[{"y": [3.0, 3.045], "ton": "zj"}, {"y": [3.255, 3.3], "ton": "zj"}]))

    def na_obreczy(kat, wys=0.03):
        q = SZ.kopula_pkt(kat, 0.0, wys, a=1.221, b=1.099)
        return q[0], q[2]

    for kat, r in ((270, 0.1), (243, 0.075), (297, 0.075)):                   # jadeit z przodu
        x, z = na_obreczy(kat)
        cz.append(kula(S, (x, 3.15, z), r, "j", skala=(1.0, 1.0, 0.5), segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "jj"}]))
    for kat in (205, 335, 180, 0, 135, 45, 90):                               # jadeit z boków i z tyłu
        x, z = na_obreczy(kat, 0.0)
        cz.append(kula(S, (x, 3.15, z), 0.065, "j", segm=6, n=4))
    for i, kat in enumerate((225, 315, 190, 350, 150, 30, 110, 70)):          # zęby korony
        k = math.radians(kat)
        x, z = na_obreczy(kat, 0.0)
        cz.append(SZ.lisc(S, (x, 3.26, z), (x * 0.965, 3.56 + 0.06 * (i % 2), z * 0.965), 0.17, "z",
                          szer=(-math.sin(k), 0.0, -math.cos(k)), grub=0.04, tony=[{"t": [0.6, 1.0], "ton": "zj"}]))
    cz += _slonce(S, (0.0, 3.68, 1.03), 0.31)
    return KP.rzecz("helm", "Tiara Słońca", "Sun Tiara", (80, 515, 250, 730),
                    {S: _s("Head", 4600)}, cz, uszy=KP.uszy, **HAT_KW)


def kaplan_slonca_klata():
    S = "Szata"
    K = SZ.Kirys(S, "a", "aj", rabek="j", kolnierz="z", n=3.2)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.5), (0.0, 1.0)], "w", s0=0.16, grub=0.014))                # jasny środek
    for zn in (1, -1):                                                        # zielona lamówka
        cz.append(K.zyla(S, [(0.2 * zn, 1.84), (0.18 * zn, 1.5), (0.17 * zn, 1.0)], "j", s0=0.035, grub=0.022))
    q = K.punkt(0.0, 1.66, 0.06)                                              # medalion słońca
    cz += _slonce(S, q, 0.12, ile=8)
    for x, y in ((-0.5, 1.5), (0.5, 1.5), (-0.5, 1.16), (0.5, 1.16)):
        cz.append(K.guz(S, x, y, 0.06, "j", plaski=0.4, segm=4, n=4))
    cz += szata_dodatki("a", "aj", rant="j", spod="c", pas_przod="j")
    return KP.rzecz("klata", "Szata Kapłana Słońca", "Sun Priest Robe", (325, 529, 570, 750), szata_siatki(3200), cz,
                    **SZATA_KW)


def kaplan_slonca_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "z", "zj", "zd", mankiet="j", mankiet_cien="jd", pasy=False)
    for dx in (-0.14, 0.02, 0.17):                                            # pierścienie z jadeitem
        cz.append(kula(S, SZ.na_dloni(dx, -0.16, -0.01), 0.05, "j", skala=(1.0, 1.0, 0.5), segm=6, n=5))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.05, 0.0), 0.08, "j", skala=(1.0, 1.0, 0.4), segm=8, n=5,
                   tony=[{"ny": [0.3, 1.0], "ton": "jj"}]))
    return KP.rzecz("rekawice", "Rękawice ze Złotymi Pierścieniami", "Gold Ring Gloves", (615, 570, 820, 715),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def kaplan_slonca_pas():
    S = "Pas"
    P = SZ.Pas(S, "o", brzeg="od")
    cz = [P.bryla()]
    q = P.przod(0.04)                                                         # jadeitowy krążek
    cz.append(kula(S, q, 0.19, "j", skala=(1.0, 1.0, 0.32), segm=14, n=6, tony=[{"ny": [0.35, 1.0], "ton": "jj"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.045), 0.07, "jd", skala=(1.0, 1.0, 0.4), segm=10, n=4))
    for dx, dl, ton in ((-0.34, 0.36, "o"), (-0.24, 0.28, "od")):             # końce szarfy
        p = P.punkt(dx, wys=0.05)
        cz.append(loft(S, [(p[0], 0.72, p[2]), (p[0] - 0.02, 0.72 - dl * 0.5, p[2] + 0.04), (p[0] - 0.03, 0.72 - dl, p[2] + 0.03)],
                       [0.07, 0.085, 0.09], [0.03, 0.03, 0.03], ton, segm=6, szer=(1, 0, 0), kopula=0.4, ile=5,
                       bez_decymacji=True))
    return KP.rzecz("pas", "Szarfa z Jadeitem", "Jade Sash", (870, 590, 1075, 740),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def kaplan_slonca_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "z", "zj", "c", mankiet="zd")
    for dx, dz in ((0.0, 0.29), (0.2, 0.2), (-0.2, 0.2)):                     # jadeit na cholewie
        cz.append(kula(SG, (BX + dx, 0.45, dz), 0.05, "j", segm=6, n=4))
    cz.append(kula(SG, (BX, 0.28, 0.288), 0.07, "j", skala=(1.0, 1.0, 0.4), segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "jj"}]))
    cz += SZ.stopa(SS, "z", "zj", "c", rodzaj="but", podeszwa="zd")
    cz.append(loft(SS, [(BX - 0.24, 0.2, 0.36), (BX, 0.31, 0.38), (BX + 0.24, 0.2, 0.36)], 0.03, 0.06, "zd", segm=5,
                   szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    cz.append(kula(SS, (BX, 0.32, 0.38), 0.05, "j", segm=6, n=4))
    return KP.rzecz("buty", "Sandały z Jadeitem", "Jade Sandals", (1120, 565, 1355, 730),
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kaplan_slonca():
    return KP.zestaw("Mag, Dżungla", [kaplan_slonca_helm(), kaplan_slonca_klata(), kaplan_slonca_rekawice(),
                                      kaplan_slonca_pas(), kaplan_slonca_buty()])


# =========================================================================== D-285: EPICKIE Wojownika i Zwiadowcy
# Karol 16.12.2026 (D-285): każda kraina ma po jednym epickim secie na klasę. Arkusz:
# assets/refs/przedmioty_las/dzungla_epickie_wz.jpg (Higgsfield, 16.12; opis w CZYTAJ.md obok) — ścieżka względna
# wobec PACZKA. Poziom 28 jak bronie „Słońce” i „Jaguar” (zbroje_gladkie_sklep.py bierze poziom z pola `bron`).
# Epickie jak Kapłan Słońca: bez efektów i części świecących (B.Zestaw).
ARK_E = "../przedmioty_las/dzungla_epickie_wz.jpg"
B.NAZWY_EN.update({"dzungla_straznik_slonca": "Sun Guardian", "dzungla_zloty_jaguar": "Golden Jaguar"})


def _kryz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(v):
    d = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / d for x in v)


def _wachlarz_pior(S, baza, katy, dl, tony, w=0.19, pochyl=38.0, grub=0.03):
    """Wachlarz piór ary nad hełmem: płaszczyzna wachlarza odchylona do tyłu o `pochyl` (widać go z tyłu i z boku),
    pióra płaskie z zaokrąglonym końcem (jak na ikonie, nie kolce), koniec w jaśniejszym tonie."""
    f = math.radians(pochyl)
    nrm = (0.0, math.sin(f), math.cos(f))
    wyn = []
    for i, kat in enumerate(katy):
        k = math.radians(kat)
        d = _norm((math.sin(k), math.cos(k) * math.cos(f), -math.cos(k) * math.sin(f)))
        L = dl[i] if isinstance(dl, (list, tuple)) else dl
        ton, jas = tony[i % len(tony)]
        pts = [tuple(baza[j] + d[j] * L * t for j in range(3)) for t in (0.0, 0.42, 0.82, 1.0)]
        wyn.append(loft(S, pts, [w * 0.35, w, w * 0.82, w * 0.3], [grub * 0.8, grub, grub * 0.85, grub * 0.5], ton,
                        n=2.0, segm=8, szer=_norm(_kryz(nrm, d)), konce=("kopula", "kopula"), kopula=0.5, ile=7,
                        tony=[{"t": [0.64, 1.0], "ton": jas}]))
    return wyn


def _pas_czola(S, ton, y, W, x0=-0.95, x1=0.95, pol=0.08, grub=0.035, wys=0.035, tony=None):
    """SZ.opaska dla wyższej kopuły (szczyt W)."""
    pts = [SZ.czolo_pkt(x0 + (x1 - x0) * i / 8.0, y, wys, szczyt=W) for i in range(9)]
    return loft(S, pts, grub, pol, ton, segm=6, szer=(0, 0, 1), kopula=0.5, ile=17, tony=tony or [])


def _policzki(S, ton, rant):
    """Długie osłony policzków przy twarzy (jak boki kaptura w SZ.kaptur)."""
    return obie(loft(S, [(0.95, 2.02, 0.46), (0.97, 2.5, 0.5), (0.97, 3.1, 0.62)], [0.1, 0.115, 0.125],
                     [0.21, 0.23, 0.28], ton, n=2.4, segm=12, kopula=0.4, ile=7,
                     tony=[{"kat": [248, 292], "ton": rant}, {"y": [1.9, 2.1], "ton": rant}]))


# --------------------------------------------------------------------------- STRAŻNIK SŁOŃCA (Wojownik, Dżungla)
# Złoty hełm z osłonami policzków i kocimi uszami, opaska z jadeitem, wielki wachlarz piór ary; złoty kirys z tarczą
# słońca i jadeitowymi naramiennikami, zielony meander u dołu; złote rękawice z pierścieniami; szarfa z terakoty
# z jadeitowym krążkiem bi; złote buty z owalnymi jadeitami. Broń: Ostrze Słonecznego Kamienia (set „Słońce”).
PSS = {"z": "E0B03A", "zd": "B08420", "zj": "F8DC6E", "c": "4A3208",
       "j": "3CAA6A", "jd": "247A46", "jj": "7CD89A",
       "n": "2E8CD8", "nj": "6CC4F4", "o": "F08A2E", "oj": "F8B85A", "r": "D8392E", "rj": "F26A4A",
       "s": "C0603A", "sd": "8E4024", "sj": "DA8058", "u": "F0A6B4"}
SS_ = Zestaw("dzungla_straznik_slonca", "Strażnik Słońca", "wojownik", ARK_E, PSS, rzadkosc="epicki",
             bron="dzungla_ostrze_slonca", uszy="z")
W_SS = 3.86                      # wyższa kopuła — hełm rycerski z ikony (jak pilot Strażnika Gaju)


def straznik_slonca_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "z", "zj", "zd", rant="zd", policzki="zj", plyty=2)
    szwy = [{"kat": [k - 2.5, k + 2.5], "ton": "zd"} for k in (225, 315, 45, 135)]
    cz += SZ.sklepienie(S, "z", "zj", rant="zd", wys=W_SS, tony=szwy)
    cz += _policzki(S, "z", "zd")
    cz.append(_pas_czola(S, "zd", 3.24, W_SS, pol=0.1, tony=[{"ny": [0.4, 1.0], "ton": "z"}]))
    # owalny jadeit w oprawie na środku opaski, dwa mniejsze po bokach
    q = SZ.czolo_pkt(0.0, 3.27, 0.02, szczyt=W_SS)
    cz.append(kula(S, q, 0.2, "zd", skala=(0.85, 1.0, 0.28), segm=12, n=6))
    cz.append(kula(S, SZ.czolo_pkt(0.0, 3.27, 0.05, szczyt=W_SS), 0.15, "j", skala=(0.8, 1.0, 0.38), segm=12, n=6,
                   tony=[{"ny": [0.35, 1.0], "ton": "jj"}]))
    for x in (-0.55, 0.55):
        cz.append(kula(S, SZ.czolo_pkt(x, 3.24, 0.05, szczyt=W_SS), 0.075, "j", skala=(1.0, 1.0, 0.45), segm=8, n=5,
                       tony=[{"ny": [0.4, 1.0], "ton": "jj"}]))
    # szpic nad nosem (wcięcie przodu hełmu z ikony)
    a = SZ.czolo_pkt(0.0, 3.13, 0.02, szczyt=W_SS)
    cz.append(stozek(S, a, (0.0, 3.0, a[2] + 0.03), 0.07, "zd", r1=0.015, segm=6))
    # wielki wachlarz piór ary (na ikonie tak wysoki jak hełm): niebieskie z tyłu, pomarańczowe, czerwone z przodu;
    # wachlarz prawie pionowy — czytelny z kamery za kotem i z przodu
    cz += _wachlarz_pior(S, (0.0, 3.78, -0.36), (-42, -28, -14, 0, 14, 28, 42),
                         (1.35, 1.55, 1.7, 1.75, 1.7, 1.55, 1.35), [("n", "nj")], w=0.24, pochyl=22)
    cz += _wachlarz_pior(S, (0.0, 3.8, -0.28), (-32, -16, 0, 16, 32), (1.2, 1.35, 1.42, 1.35, 1.2), [("o", "oj")],
                         w=0.22, pochyl=18)
    cz += _wachlarz_pior(S, (0.0, 3.82, -0.2), (-20, -7, 7, 20), (0.95, 1.05, 1.05, 0.95), [("r", "rj")], w=0.2,
                         pochyl=14)
    cz.append(kula(S, (0.0, 3.8, -0.36), 0.16, "zd", skala=(1.0, 0.6, 1.2), segm=10, n=5,
                   tony=[{"ny": [0.3, 1.0], "ton": "z"}]))                   # gniazdo pióropusza
    return SS_.rzecz("helm", "Hełm Strażnika Słońca", "Sun Guardian Helm", (81, 27, 537, 699),
                     {S: _s("Head", 6400)}, cz, uszy=SS_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def straznik_slonca_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "z", "zj", rabek="j", kolnierz="j", n=3.6, tony=[{"y": [0.995, 1.04], "ton": "jd"}])
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # klapy przy szyi
        cz.append(K.zyla(S, [(0.3 * zn, 1.84), (0.2 * zn, 1.74), (0.1 * zn, 1.66)], "zd", s0=0.03, grub=0.024))
    cz += _slonce(S, K.punkt(0.0, 1.48, 0.05), 0.22, ile=10, dl=0.16)         # tarcza słońca
    # zielony meander u dołu: ząbkowana górna krawędź i ciemniejsze haczyki
    zab = [(x / 10.0, 1.12 if i % 2 == 0 else 1.06) for i, x in enumerate(range(-8, 9, 2))]
    cz.append(K.zyla(S, zab, "j", s0=0.022, grub=0.022))
    cz.append(K.zyla(S, [(-0.8, 1.04), (0.0, 1.03), (0.8, 1.04)], "jd", s0=0.018, grub=0.016, wys=0.01))
    for x in (-0.6, -0.3, 0.0, 0.3, 0.6):
        cz.append(K.guz(S, x, 1.03, 0.04, "jj", plaski=0.4, segm=4, n=3, wys=0.01))
    cz.append(K.zyla(S, zab, "j", s0=0.022, grub=0.022, tyl=True))
    nar = SZ.naramiennik(SN, "z", "zj", rant="j", spod="c", skala=1.08)
    cz += nar
    return SS_.rzecz("klata", "Kirys Strażnika Słońca", "Sun Guardian Cuirass", (617, 201, 1165, 683),
                     {S: _s("UpperTorso", 3800), SN: _s("LeftUpperArm", 900, para="y180")}, cz,
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def straznik_slonca_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "z", "zj", "zd", mankiet="j", mankiet_cien="jd", pasy=False)
    cz.append(_pierscien(S, (RX, 1.075, 0.0), 0.35, 0.028, "jj"))            # jasny brzeg mankietu
    for dx in (-0.08, 0.12):                                                  # pierścienie z jadeitem
        cz.append(kula(S, SZ.na_dloni(dx, -0.17, -0.005), 0.04, "zd", skala=(1.4, 0.6, 0.6), segm=6, n=4))
        cz.append(kula(S, SZ.na_dloni(dx, -0.17, 0.02), 0.042, "j", skala=(1.0, 1.0, 0.5), segm=6, n=4,
                       tony=[{"ny": [0.3, 1.0], "ton": "jj"}]))
    return SS_.rzecz("rekawice", "Rękawice Strażnika Słońca", "Sun Guardian Gloves", (1229, 399, 1641, 686),
                     {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def straznik_slonca_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "sj"}])]
    q = P.przod(0.04)                                                         # jadeitowy krążek bi (z otworem)
    cz.append(kula(S, q, 0.21, "j", skala=(1.0, 1.0, 0.3), segm=24, n=6, tony=[{"ny": [0.35, 1.0], "ton": "jj"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.045), 0.08, "sd", skala=(1.0, 1.0, 0.3), segm=14, n=4))
    k = P.punkt(-0.42, wys=0.04)                                              # węzeł i dwa końce szarfy
    cz.append(kula(S, k, 0.11, "s", skala=(1.1, 0.9, 0.6), segm=10, n=5, tony=[{"ny": [0.4, 1.0], "ton": "sj"}]))
    for dx, dl, ton in ((-0.05, 0.34, "s"), (0.07, 0.27, "sd")):
        cz.append(loft(S, [(k[0] + dx, 0.7, k[2]), (k[0] + dx * 1.4, 0.7 - dl * 0.5, k[2] + 0.04),
                           (k[0] + dx * 1.8, 0.7 - dl, k[2] + 0.03)], [0.06, 0.075, 0.08], [0.028, 0.028, 0.028],
                       ton, segm=6, szer=(1, 0, 0), kopula=0.4, ile=5, bez_decymacji=True))
    return SS_.rzecz("pas", "Szarfa z Krążkiem Jadeitu", "Jade Disc Sash", (1736, 337, 2159, 615),
                     {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def straznik_slonca_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "z", "zj", "c", mankiet="zd")
    cz[0]["tony"][0:0] = [{"ny": [0.55, 1.0], "ton": "zj"}]
    for y, r in ((0.4, 0.105), (0.235, 0.095)):                                  # owalne jadeity w oprawie
        cz.append(kula(SG, (BX, y, 0.282), r * 1.3, "zd", skala=(0.8, 1.05, 0.3), segm=12, n=5))
        cz.append(kula(SG, (BX, y, 0.302), r, "j", skala=(0.8, 1.05, 0.4), segm=12, n=5,
                       tony=[{"ny": [0.3, 1.0], "ton": "jj"}]))
    cz += SZ.stopa(SS, "z", "zj", "c", rodzaj="but", podeszwa="zd")
    cz.append(kula(SS, (BX, 0.24, 0.4), 0.06, "j", skala=(1.0, 0.8, 0.45), rot=(-30, 0, 0), segm=8, n=5,
                   tony=[{"ny": [0.3, 1.0], "ton": "jj"}]))
    return SS_.rzecz("buty", "Buty Strażnika Słońca", "Sun Guardian Boots", (2243, 282, 2703, 661),
                     {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def straznik_slonca():
    return SS_.zestaw("Wojownik, Dżungla", [straznik_slonca_helm(), straznik_slonca_klata(),
                                            straznik_slonca_rekawice(), straznik_slonca_pas(),
                                            straznik_slonca_buty()])


# --------------------------------------------------------------------------- ZŁOTY JAGUAR (Zwiadowca, Dżungla)
# Jadeitowy kaptur-głowa jaguara w ciemne cętki (pysk z kłami na czole, twarz odsłonięta), złota opaska z ozdobą
# i piórami; miętowa kamizelka ze złotym pektorałem i złotymi naramiennikami w cętki; oliwkowe rękawice
# z jadeitowym mankietem; skórzany pas z ćwiekami i złotą głową jaguara; złote buty w cętki z jadeitem.
# Broń: Łuk Jaguara (set „Jaguar”).
PZJ = {"a": "3E9A6E", "ad": "2A7050", "aj": "62BC8E", "p": "1F4A34",
       "k": "E6BE8E", "kd": "C0915E", "c": "2A1E1A", "w": "F6F0E2",
       "z": "E0B03A", "zd": "B08420", "zj": "F8DC6E", "e": "5A3A14",
       "m": "8ECFA8", "md": "5EA47E", "mj": "B4E6C6",
       "l": "7C7C4A", "ld": "5A5A32", "lj": "9C9C66",
       "j": "3CAA6A", "jd": "247A46", "jj": "7CD89A",
       "b": "8A5A34", "bd": "5E3A1E", "bj": "A87448",
       "n": "2E8CD8", "nj": "6CC4F4", "r": "D8392E", "rj": "F26A4A", "y": "F4C63A", "g": "5CBF4A", "gj": "9CE07A",
       "u": "E8B48E"}
ZJ = Zestaw("dzungla_zloty_jaguar", "Złoty Jaguar", "zwiadowca", ARK_E, PZJ, rzadkosc="epicki",
            bron="dzungla_luk_jaguara", uszy="a")
W_ZJ = 3.86


def _boki_kaptura(kat, y, wys=-0.012):
    """Punkt na skorupie kaptura (bok i tył głowy pod okapem)."""
    k = math.radians(kat)
    c, s_ = math.cos(k), -math.sin(k)
    a, b, n = 1.16 + 0.015 + wys, 0.855 + 0.01 + wys, 2.8
    return (a * math.copysign(abs(c) ** (2.0 / n), c), y, -0.135 + b * math.copysign(abs(s_) ** (2.0 / n), s_))


def _na_naramienniku(x, z, skala=1.0):
    """Punkt na wierzchu naramiennika SZ.naramiennik (lewe ramię)."""
    xs = [0.58, 0.84, 1.08, 1.30, 1.44]
    ys = [1.72, 1.80, 1.815, 1.76, 1.68]
    a_ = [0.36, 0.47, 0.47, 0.40, 0.22]
    b_ = [0.21, 0.25, 0.265, 0.22, 0.13]
    xs = [0.58 + (v - 0.58) * skala for v in xs]
    ys = [1.72 + (v - 1.72) * skala for v in ys]
    a_ = [a_[0]] + [v * skala for v in a_[1:]]
    b_ = [b_[0]] + [v * skala for v in b_[1:]]
    i = max(j for j in range(len(xs) - 1) if xs[j] <= x)
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    yc, a, b = (ys[i] + (ys[i + 1] - ys[i]) * t, a_[i] + (a_[i + 1] - a_[i]) * t, b_[i] + (b_[i + 1] - b_[i]) * t)
    f = max(0.0, 1.0 - (abs(z) / a) ** 2.6) ** (1.0 / 2.6)
    return (x, yc + b * f - 0.012, z)


def zloty_jaguar_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "ad", rant="k", szpic=0.0, kolnierz=False, wys=W_ZJ)
    # pysk jaguara na czole (nad oczami kota), nos, wąsik i kły — jak w Maskach Jaguara Cienia
    cz.append(loft(S, [(0, 3.3, 0.8), (0, 3.27, 1.15), (0, 3.25, 1.36)], [0.42, 0.36, 0.25], [0.19, 0.17, 0.12], "k",
                   n=2.6, segm=18, szer=(1, 0, 0), kopula=0.6, ile=7, tony=[{"ny": [-1.0, -0.45], "ton": "kd"}]))
    cz.append(kula(S, (0, 3.34, 1.4), 0.1, "c", skala=(1.3, 0.8, 0.8), segm=10, n=5))
    cz += obie(stozek(S, (0.2, 3.14, 1.2), (0.2, 2.985, 1.24), 0.052, "w"))
    # oczy i groźne brwi
    for zn in (1, -1):
        p = SZ.czolo_pkt(0.46 * zn, 3.5, 0.0, szczyt=W_ZJ)
        cz.append(kula(S, p, 0.17, "c", skala=(1.0, 0.55, 0.22), rot=(0, 18 * zn, -14 * zn), segm=12, n=6))
        cz.append(kula(S, SZ.czolo_pkt(0.5 * zn, 3.52, 0.025, szczyt=W_ZJ), 0.045, "w", segm=6, n=4))
        cz.append(loft(S, [SZ.czolo_pkt(0.66 * zn, 3.66, 0.01, szczyt=W_ZJ), SZ.czolo_pkt(0.3 * zn, 3.58, 0.01,
                                                                                            szczyt=W_ZJ)],
                       0.03, 0.04, "p", segm=5, szer=(0, 0, 1), kopula=0.6, bez_decymacji=True))
    # złota opaska z ozdobą i piórami
    cz.append(_pas_czola(S, "z", 3.72, W_ZJ, x0=-0.86, x1=0.86, pol=0.065, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    q = SZ.czolo_pkt(0.0, 3.74, 0.06, szczyt=W_ZJ)
    cz.append(kula(S, q, 0.13, "z", skala=(1.0, 1.15, 0.45), segm=10, n=5, tony=[{"ny": [0.3, 1.0], "ton": "zj"}]))
    cz.append(kula(S, (q[0], q[1] + 0.16, q[2] - 0.04), 0.07, "zd", segm=8, n=4))
    for czub, ton, jas in (((-0.62, 4.36, 0.28), "g", "gj"), ((-0.36, 4.62, 0.22), "r", "rj"),
                           ((-0.08, 4.72, 0.16), "y", "z"), ((0.22, 4.6, 0.1), "n", "nj"),
                           ((0.42, 4.38, 0.08), "r", "rj")):                 # pióra ary
        cz.append(SZ.lisc(S, (czub[0] * 0.12, 3.86, q[2] - 0.12), czub, 0.17, ton, szer=(1, 0, 0), grub=0.03,
                          nasada=0.3, tony=[{"t": [0.62, 1.0], "ton": jas}]))
    # cętki na kopule i bokach kaptura
    for i, (kat, t) in enumerate(((215, 0.45), (325, 0.45), (180, 0.3), (0, 0.3), (150, 0.62), (30, 0.62),
                                  (120, 0.4), (60, 0.4), (100, 0.8), (80, 0.8), (90, 0.5), (135, 0.15), (45, 0.15))):
        sk = (1.25, 0.8, 1.0) if i % 2 else (0.9, 1.0, 1.15)
        cz.append(kula(S, SZ.kopula_pkt(kat, t, -0.06, wys=W_ZJ), 0.125, "p", skala=sk, segm=8, n=4))
    for i, (kat, y) in enumerate(((170, 2.85), (10, 2.85), (150, 2.52), (30, 2.52), (120, 2.82), (60, 2.82),
                                  (100, 2.45), (80, 2.45), (175, 2.25), (5, 2.25), (135, 2.2), (45, 2.2))):
        sk = (1.0, 1.25, 1.0) if i % 2 else (1.0, 0.85, 1.0)
        cz.append(kula(S, _boki_kaptura(kat, y, -0.06), 0.12, "p", skala=sk, segm=8, n=4))
    return ZJ.rzecz("helm", "Kaptur Złotego Jaguara", "Golden Jaguar Hood", (147, 844, 543, 1464),
                    {S: _s("Head", 6000)}, cz, uszy=ZJ.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def zloty_jaguar_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "m", "mj", rabek="md", kolnierz="md", n=3.4)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.52), (0.02, 1.25), (0.0, 0.99)], "md", s0=0.016, grub=0.016))   # zapięcie
    for zn in (1, -1):                                                        # kieszonki
        cz.append(K.zyla(S, [(0.36 * zn, 1.17), (0.56 * zn, 1.21)], "md", s0=0.02, grub=0.016))
    # złoty pektorał na szyi (z tyłu węższy) i trapezowy wisior
    cz.append(K.zyla(S, [(-0.66, 1.8), (-0.42, 1.72), (0.0, 1.68), (0.42, 1.72), (0.66, 1.8)], "z", s0=0.11,
                     grub=0.045))
    cz.append(K.zyla(S, [(-0.62, 1.71), (-0.39, 1.62), (0.0, 1.58), (0.39, 1.62), (0.62, 1.71)], "zd", s0=0.025,
                     grub=0.05))
    cz.append(K.zyla(S, [(-0.6, 1.8), (0.0, 1.8), (0.6, 1.8)], "z", s0=0.06, grub=0.035, tyl=True))
    cz.append(klejnot(S, K.punkt(0.0, 1.45, 0.06), 0.17, 0.15, "z", segm=4, skala=(1.0, 1.0, 0.35), rot=(0, 0, 45)))
    cz.append(K.guz(S, 0.0, 1.45, 0.08, "zd", plaski=0.4, segm=4, n=3, wys=0.07))
    nar = SZ.naramiennik(SN, "z", "zj", rant="zd", spod="c", skala=1.05)
    cz += nar
    for x, z in ((0.82, 0.2), (0.86, -0.18), (1.0, 0.02), (1.12, 0.28), (1.14, -0.26), (1.26, 0.06), (0.98, -0.36),
                 (0.96, 0.38), (1.32, -0.14)):                                # cętki jaguara
        cz.append(kula(SN, _na_naramienniku(x, z, 1.05), 0.075, "e", skala=(1.0, 0.45, 1.2), segm=8, n=4))
    return ZJ.rzecz("klata", "Kamizelka Złotego Jaguara", "Golden Jaguar Vest", (626, 1003, 1158, 1469),
                    {S: _s("UpperTorso", 3400), SN: _s("LeftUpperArm", 1000, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def zloty_jaguar_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "l", "lj", "ld", mankiet="j", mankiet_cien="jd", pasy=False)
    cz.append(_pierscien(S, (RX, 0.99, 0.0), 0.33, 0.03, "jd"))
    cz.append(_pierscien(S, (RX, 1.085, 0.0), 0.355, 0.03, "jd"))
    for i in range(8):                                                        # ćwieki z jadeitu
        k = 2.0 * math.pi * (i + 0.5) / 8.0
        cz.append(kula(S, (RX + math.cos(k) * 0.35, 1.04, math.sin(k) * 0.35), 0.038, "jj", segm=6, n=4))
    for dx in (-0.12, 0.12):                                                  # szwy na grzbiecie
        cz.append(loft(S, [SZ.na_dloni(dx, 0.08, 0.0), SZ.na_dloni(dx * 0.8, -0.14, 0.0)], 0.014, 0.018, "ld",
                       szer=(1, 0, 0), kopula=0.6, bez_decymacji=True))
    return ZJ.rzecz("rekawice", "Rękawice Złotego Jaguara", "Golden Jaguar Gloves", (1231, 1151, 1640, 1425),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def zloty_jaguar_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "bj"}])]
    for x in (-0.7, -0.55, -0.4, 0.4, 0.55, 0.7):                             # ćwieki
        cz.append(kula(S, P.punkt(x, wys=0.008), 0.028, "zd", segm=6, n=4))
    cz += P.klamra("bd", "c", szer=0.05, x=0.27)                              # szlufki przy głowie
    q = P.przod(0.07)                                                         # złota głowa jaguara
    q = P.przod(0.09)
    cz.append(kula(S, q, 0.18, "z", skala=(1.0, 0.95, 0.55), segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "zj"},
                                                                                  {"ny": [-1.0, -0.4], "ton": "zd"}]))
    cz += obie(stozek(S, (0.1, q[1] + 0.1, q[2] - 0.02), (0.15, q[1] + 0.2, q[2] - 0.03), 0.05, "z", segm=5))
    cz.append(kula(S, (0.0, q[1] - 0.05, q[2] + 0.07), 0.075, "zj", skala=(1.2, 0.8, 0.7), segm=8, n=4))
    cz.append(kula(S, (0.0, q[1] - 0.02, q[2] + 0.12), 0.028, "c", skala=(1.3, 0.8, 0.8), segm=6, n=4))
    for zn in (1, -1):
        cz.append(kula(S, (0.065 * zn, q[1] + 0.04, q[2] + 0.07), 0.026, "c", skala=(1.3, 0.7, 0.6), segm=6, n=4))
        cz.append(kula(S, (0.1 * zn, q[1] + 0.09, q[2] + 0.05), 0.02, "e", segm=5, n=3))
    return ZJ.rzecz("pas", "Pas z Głową Jaguara", "Jaguar Head Belt", (1747, 1188, 2143, 1396),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zloty_jaguar_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "z", "zj", "c", mankiet="j")
    cz[0]["tony"][0:0] = [{"ny": [0.55, 1.0], "ton": "zj"}]
    for i, (y, k0) in enumerate(((0.22, 0), (0.3, 30), (0.38, 0), (0.46, 30))):   # cętki dookoła cholewy
        if y > 0.43:
            continue
        for kk in range(k0, 360, 60):
            k = math.radians(kk)
            cz.append(kula(SG, (BX + math.cos(k) * 0.262, y + 0.01 * (kk % 7 - 3) / 3.0, math.sin(k) * 0.256),
                           0.062, "e", skala=(1.0, 0.8, 1.0), segm=8, n=4))
    cz += SZ.stopa(SS, "z", "zj", "c", rodzaj="but", podeszwa="j")
    for dx, z in ((-0.1, 0.4), (0.12, 0.3), (0.0, 0.12)):
        cz.append(kula(SS, (BX + dx, 0.235 if z > 0.2 else 0.24, z), 0.06, "e", skala=(1.0, 0.5, 1.0), segm=8, n=4))
    return ZJ.rzecz("buty", "Buty Złotego Jaguara", "Golden Jaguar Boots", (2247, 1082, 2711, 1454),
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zloty_jaguar():
    return ZJ.zestaw("Zwiadowca, Dżungla", [zloty_jaguar_helm(), zloty_jaguar_klata(), zloty_jaguar_rekawice(),
                                            zloty_jaguar_pas(), zloty_jaguar_buty()])


# --- koniec zestawów ---
DZUNGLA = {"dzungla_turysta": turysta, "dzungla_ananas": ananas, "dzungla_pirat": pirat,
           "dzungla_poszukiwacz": poszukiwacz, "dzungla_banan": banan, "dzungla_papuga": papuga,
           "dzungla_influencer": influencer, "dzungla_kokos": kokos, "dzungla_wrozbita": wrozbita,
           "dzungla_kaplan_slonca": kaplan_slonca, "dzungla_straznik_slonca": straznik_slonca,
           "dzungla_zloty_jaguar": zloty_jaguar}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in DZUNGLA.items():
        zg.ZESTAWY[id_] = fn
