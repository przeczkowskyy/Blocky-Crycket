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

loft, stozek, kula, obie, klejnot = ZG.loft, ZG.stozek, ZG.kula, ZG.obie, ZG.klejnot
Zestaw, _s, fredzle, walec, zeby, sloik = B.Zestaw, B._s, B.fredzle, B.walec, B.zeby, B.sloik
HAT_KW, HELM_KW, STOPY_ZAKRYWA, SZATA_KW, SZATA_PRZECHODZI = B.HAT_KW, B.HELM_KW, B.STOPY_ZAKRYWA, B.SZATA_KW, B.SZATA_PRZECHODZI
szata_dodatki, szata_siatki, na_kapeluszu, kapelusz_plaski = B.szata_dodatki, B.szata_siatki, B.na_kapeluszu, B.kapelusz_plaski
RX, BX = SZ.RX, SZ.BX
B.NAZWY_EN.update({"dzungla_turysta": "Machete Tourist", "dzungla_ananas": "Pineapple Knight",
                   "dzungla_pirat": "Parrot Pirate", "dzungla_poszukiwacz": "Treasure Seeker",
                   "dzungla_banan": "Banana Archer", "dzungla_papuga": "Rainbow Parrot",
                   "dzungla_influencer": "Jungle Influencer", "dzungla_kokos": "Coconut Shaman",
                   "dzungla_wrozbita": "Parrot Seer", "dzungla_kaplan_slonca": "Sun Priest"})
ARK_W = "dzungla_1_wojownik.jpg"
ARK_Z = "dzungla_2_zwiadowca.jpg"
ARK_M = "dzungla_3_mag.jpg"


def wachlarz(S, tony, y0=1.02, dl=0.17, r=0.07, katy=(-70, -35, 0, 35, 70), r0=0.3):
    """Liście albo pióra rozchylone przy mankiecie rękawicy — tylko po zewnętrznej stronie łapy (od ciała)."""
    wyn = []
    for i, kat in enumerate(katy):
        k = math.radians(kat)
        c, s_ = math.cos(k), math.sin(k)
        wyn.append(stozek(S, (RX + r0 * c, y0, r0 * s_), (RX + (r0 + dl) * c, y0 + dl * 0.75, (r0 + dl) * s_), r,
                          tony[i % len(tony)], segm=5))
    return wyn


def piora(S, K, tony, ys=(1.75, 1.55, 1.35, 1.15), xs=(0.3, 0.47, 0.63), dl=0.24, r=0.085, tyl=False):
    """Rzędy piór (stożki w dół) po obu stronach kirysu: ton rzędu z listy `tony`."""
    wyn = []
    for i, y in enumerate(ys):
        for zn in (1, -1):
            for x in xs:
                wyn.append(stozek(S, K.punkt(x * zn, y, 0.02, tyl), K.punkt(x * zn * 1.03, y - dl, 0.075, tyl), r,
                                  tony[i % len(tony)], segm=5))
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
        cz.append(stozek(S, (dx * 0.35, 3.62, dz * 0.35 - 0.04), (dx, 3.66 + h, dz - 0.04), 0.14, ton, segm=6))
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


# --- koniec zestawów ---
DZUNGLA = {"dzungla_turysta": turysta, "dzungla_ananas": ananas, "dzungla_pirat": pirat}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in DZUNGLA.items():
        zg.ZESTAWY[id_] = fn
