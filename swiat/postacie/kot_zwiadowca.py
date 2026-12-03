# -*- coding: utf-8 -*-
"""KOT-ZWIADOWCA W WALCE — aktor walki klasy Zwiadowca na szkielecie Kota-Maga (D-207, etap 2 wariant A, 1.12.2026).
Status: propozycja. Wspólne zasady i kontrola: swiat/postacie/kot_walka.py.

Broń: proca (broń startowa Zwiadowcy w proporcjach kota, jak w świecie) w prawej łapie, na zaczepie kostura. Łapy
kota są krótkie (bark → nadgarstek 0,64 studa, barki 1,72 od siebie), więc obie łapy nie spotkają się przed
pyszczkiem: do strzału kot staje bokiem (prawy bark do celu, jak łucznik), prawa łapa wyciąga procę do celu, lewa
naciąga gumę przy lewym barku. Klipy (klucz w każdej klatce; kl./s 30):
  idle              spoczynek 2 s: proca uniesiona przed prawym barkiem, lekki przysiad, oddech
  chod              chód 0,67 s: kroki Kota-Maga, proca jak w spoczynku
  atak              szybki cios 0,67 s: krótki zamach i pchnięcie procą z wypadem, TRAFIENIE kl. 8
  uderzenie_z_gory  „Uderzenie z góry” 1,2 s: przysiad, wyskok z procą nad barkiem, cios przy lądowaniu (kl. 22)
  strzal            „Zatruta strzała” 1,4 s: obrót bokiem, celowanie, naciąganie i drżenie, WYPUSZCZENIE kl. 27, powrót
  skupienie         „Skupienie” 1,2 s: skulenie z procą przy piersi, wyprost z uszami w górę (kl. 14), przytrzymanie
  wiwat, unik, trafienie, upadek — klipy Kota-Maga na tej postaci (koci unik: odskok i powrót; proca wypada w upadku)
Zwykły atak i strzał WEDŁUG RODZAJU BRONI W ŁAPIE (D-222, 2.12.2026; rodzaje: swiat/postacie/kot_bronie.py, tabela
klipów rodzaju: swiat/test_walki2/aktorzy.py „bronie”). Broń strzelana nie podchodzi do celu — strzela z miejsca,
pocisk leci z broni (odtwarzacz walki, choreografia „pocisk”):
  atak              sztylet — szybkie pchnięcie (jak wyżej)
  atak_proca        proca (broń startowa) 0,9 s: bokiem, naciągnięcie gumy, WYPUSZCZENIE kamyka kl. 16, powrót
  atak_luk          łuk 1,0 s (postawa łucznika, poprawka 3.12.2026): łuk unosi się (kl. 3), kot staje lewym barkiem
                    do celu, lewa łapa wyciąga łuk przed siebie na wysokości barku, pionowo, lico do celu, prawa łapa
                    sięga po cięciwę (kl. 8) i naciąga ją do policzka (kl. 12), przytrzymanie z drżeniem (kl. 12–17),
                    WYPUSZCZENIE strzały kl. 18: prawa łapa odskakuje do tyłu, łuk drga; powrót (kl. 22–30)
  strzal_luk        „Zatruta strzała” z łuku 1,4 s: to samo dłużej, z drżeniem naciągu, WYPUSZCZENIE kl. 27
  idle_luk, chod_luk  łuk pionowo w lewej łapie z boku ciała, na wysokości pasa i biodra, lekko przed bokiem, cięciwa
                    od strony ciała, ogon za kotem; w chodzie łuk kołysze się z krokiem (bez przechyłu w nogi i ogon)
  atak_ciecie       nóż — cięcie (klip cięcia Kota-Wojownika, kot_wojownik.atak)

    python -B swiat/postacie/kot_zwiadowca.py --kontrola [--rasy czlowiek,elf]
    python -B swiat/postacie/kot_zwiadowca.py --kontrola-luku [--rasy golas,czlowiek]   # każdy łuk gry, każda rasa
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))

from swiat.postacie import kot_walka as KW  # noqa: E402

KM = KW.KM
ID = "kot_zwiadowca"
NAZWA = "Kot-Zwiadowca (walka)"
KLASA = "zwiadowca"
CHWILE = {"atak": 8, "uderzenie_z_gory": 22, "strzal": 27, "skupienie": 14, "trafienie": 4,
          "uderzenie_z_gory_luk": 22, "skupienie_luk": 14, "trafienie_luk": 4,
          "atak_proca": 16, "atak_luk": 18, "strzal_luk": 27, "atak_ciecie": 10}
P, G, D, T = KW.PRZOD, KW.GORA, KW.DOL, KW.TYL
_z, _poza, _kostur, _lapka = KM._z, KM._poza, KM._kostur, KM._lapka

PROCA_BAZA = dict(cel=(-0.45, -0.4, 0.28), os=(-0.15, 1, 0.35))
LAPKA_LUZEM = dict(cel=(0.42, -0.45, 0.2), palce=(0.2, -1, 0.3), wnetrze=(-1, 0, 0))


def poza_bazowa(p, nogi_proste=False):
    nogi = {} if nogi_proste else dict(LeftUpperLeg=(-6, 0, 4), RightUpperLeg=(-6, 0, -4), LeftLowerLeg=(10, 0, 0),
                                       RightLowerLeg=(10, 0, 0))
    pz = _poza(p, dict(UpperTorso=(3, 0, 0), Head=(-2, 0, 0), Tail=(24, 0, 0), TailTip=(18, 0, 0), **nogi))
    _kostur(p, pz, **PROCA_BAZA)
    _lapka(p, pz, **LAPKA_LUZEM)
    return pz


# ------------------------------------------------- z łukiem: postawa łucznika (poprawka 3.12.2026, Karol: „ewidentnie
# mamy problem z postawą łucznika” — łuk wisiał nisko z tyłu przy nodze i ogonie, w ataku był przed brzuchem, a kot nie
# naciągał cięciwy). Łuk w LEWEJ łapie prowadzi środek chwytu (KW.luk_w_chwycie), nie nadgarstek: korekta chwytu
# „luk” odsuwa łuk o 0,33 studa od nadgarstka. Prawa łapa pusta (z łukiem nie ma procy).
# Spoczynek: łuk pionowo z boku ciała, środek chwytu na wysokości pasa i biodra (y 1,33; bark 1,70), lekko przed bokiem
# (z 0,3), lico na zewnątrz i do przodu, cięciwa od strony ciała; ogon odsunięty do tyłu (dawniej wznosił się przy
# lewym boku — tam, gdzie wisi łuk). Łapy kota sięgają 0,62 studa, więc chwyt nie może być niżej i dalej z przodu.
# Od 3.12.2026 (pięść na majdanie — chwyty.py „luk”: przedramię prostopadle do łuku, lico od wnętrza łapki) łapa
# trzyma łuk z przedramieniem do przodu i łokciem przy boku; łuk z boku ciała, cięciwa od strony ciała.
# (dobrane przeszukaniem 3.12.2026: cięciwa ≥ +0,10 od głowy, łuk ≥ +0,03 od przedramienia, nadgarstek zgięty ≤ 25°)
LUK_SPOCZYNEK = dict(chwyt=(1.2, 1.42, 0.47), os=(0.32, 1, 0.1), przod=(0.25, 0, -0.18), biegun=(1.35, -1, -1))
PRAWA_LUZEM = dict(cel=(-0.4, -0.43, 0.18), palce=(-0.1, -1, 0.15), wnetrze=(1, 0, 0.2))
OGON_LUK = dict(Tail=(24, 50, 0), TailTip=(-10, 0, 0))
# dawne ułożenie łuku przy boku (D-222, 2.12.2026) — zostaje w środku wariantów klipów wspólnych (_warianty_z_lukiem)
LUK_WARIANTOW = dict(cel=(0.4, -0.42, 0.24), os=(0.32, 1, 0.12), przod=(0.3, 0, 1))
LEWA_LAPA = ("LeftUpperArm", "LeftLowerArm", "LeftHand")
# oddech i kroki z łukiem: lewa łapa nie kołysze się kątem barku (łuk by się przechylał o ±25° i wchodził w biodro),
# tylko środek chwytu przesuwa się z oddechem / krokiem (_klatka_luku); ogon za kotem kołysze się słabiej
ODDECH_LUK = tuple(("Tail", "obrot", (0, 8, 3), 1, 0.0, None) if c[0] == "Tail" else
                   ("TailTip", "obrot", (0, 8, 6), 1, 0.3, None) if c[0] == "TailTip" else c
                   for c in KW.ODDECH if c[0] not in LEWA_LAPA)
KROKI_LUK = tuple(c for c in KW.KROKI if c[0] not in LEWA_LAPA + ("Tail", "TailTip")) + (
    ("Tail", "obrot", (0, 10, 3), 1, 0.2, None), ("TailTip", "obrot", (0, 12, 6), 1, 0.05, None))


def poza_bazowa_luk(p, nogi_proste=False):
    nogi = {} if nogi_proste else dict(LeftUpperLeg=(-6, 0, 4), RightUpperLeg=(-6, 0, -4), LeftLowerLeg=(10, 0, 0),
                                       RightLowerLeg=(10, 0, 0))
    pz = _poza(p, dict(UpperTorso=(3, 0, 0), Head=(-2, 0, 0), **dict(OGON_LUK, **nogi)))
    KW.prawa_lapka(p, pz, **PRAWA_LUZEM)
    KW.luk_w_chwycie(p, pz, **LUK_SPOCZYNEK)
    return pz


def _klatka_luku(p, ruch):
    """Lewa łapa w klatce pętli: środek chwytu i oś łuku z LUK_SPOCZYNEK przesunięte o ruch(t) -> (dx, dy, dz,
    pochylenie osi łuku do przodu w stopniach)."""
    def klatka(t, pf):
        dx, dy, dz, poch = ruch(t)
        G, (ox, oy, oz) = LUK_SPOCZYNEK["chwyt"], LUK_SPOCZYNEK["os"]
        c, s = math.cos(math.radians(poch)), math.sin(math.radians(poch))
        KW.luk_w_chwycie(p, pf, **dict(LUK_SPOCZYNEK, chwyt=(G[0] + dx, G[1] + dy, G[2] + dz),
                                       os=(ox, oy * c - oz * s, oy * s + oz * c)))
    return klatka


def spoczynek_i_chod_luk(p):
    """idle_luk (oddech: chwyt unosi się o 0,012) i chod_luk (łuk pionowo z boku kołysze się z krokiem: ±0,08 do
    przodu, ±6°, podskok 0–0,06 dwa razy na cykl)."""
    KW.spoczynek_i_chod(p, poza_bazowa_luk, nazwy=("idle_luk", "chod_luk"), oddech=ODDECH_LUK, kroki=KROKI_LUK,
                        klatka_idle=_klatka_luku(p, lambda t: (0.0, 0.012 * math.sin(2 * math.pi * (t + 0.25)), 0.0,
                                                               0.0)),
                        klatka_chodu=_klatka_luku(p, lambda t: (0.0, 0.03 + 0.03 * math.sin(4 * math.pi * t),
                                                                0.08 * math.sin(2 * math.pi * t),
                                                                6.0 * math.sin(2 * math.pi * t))))


def atak(p, dl=20):
    k = p.klip("atak", dl, petla=False)
    B = KM._baza(p)
    zamach = _poza(p, _z(B, LowerTorso={"obrot": (0, -10, 0)}, UpperTorso=(-4, -12, 0), Head=(-4, 10, 0),
                         Tail=(30, -8, 0), TailTip=(20, 0, 0), LeftEar=(-10, 0, -6), RightEar=(-10, 0, 6),
                         LeftUpperLeg=(-8, 0, 0), LeftLowerLeg=(14, 0, 0)))
    _kostur(p, zamach, cel=(-0.55, -0.2, -0.1), os=(-0.25, 0.85, -0.45))
    _lapka(p, zamach, cel=(0.4, -0.3, 0.4), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))
    cios = _poza(p, _z(B, LowerTorso={"obrot": (3, 12, 0), "przes": (0, 0, 0.22)}, UpperTorso=(8, 14, 0),
                       Head=(-6, -8, 0), Tail=(-6, 10, 0), TailTip=(-4, 0, 0), LeftEar=(6, 0, 4), RightEar=(6, 0, -4),
                       RightUpperLeg=(-14, 0, 0), RightLowerLeg=(18, 0, 0), LeftUpperLeg=(8, 0, 0)))
    _kostur(p, cios, cel=(-0.25, -0.18, 0.58), os=(0.08, 0.3, 1), przod=G)
    _lapka(p, cios, cel=(0.42, -0.4, -0.15), palce=(0.3, -1, -0.4), wnetrze=(-1, 0, 0))
    dobicie = _poza(p, KM._bez_stop(cios, LowerTorso={"obrot": (4, 13, 0), "przes": (0, 0, 0.25)},
                                    UpperTorso=(10, 15, 0)))
    _kostur(p, dobicie, cel=(-0.25, -0.22, 0.58), os=(0.08, 0.22, 1), przod=G)
    wraca = _poza(p, _z(B, UpperTorso=(4, 4, 0)))
    _kostur(p, wraca, cel=(-0.48, -0.38, 0.3), os=(-0.2, 1, 0.45))

    def zycie(f):
        return {"TailTip": (0, 10 * KM._fala(f, 20), 0)}
    KM._sekwencja(k, (0, 4, 8, 11, 15, dl), (KM._koniec(p, B), zamach, cios, dobicie, wraca, KM._koniec(p, B)),
                  wyg={1: "liniowo"}, zycie=zycie)
    return k


def uderzenie_z_gory(p, dl=36):
    k = p.klip("uderzenie_z_gory", dl, petla=False)
    B = KM._baza(p)
    przysiad = _poza(p, _z(B, UpperTorso=(12, -8, 0), Head=(8, 6, 0), Tail=(-6, 0, 0), TailTip=(10, 0, 0),
                           LeftEar=(-20, 0, -10), RightEar=(-20, 0, 10), LeftUpperLeg=(-20, 0, 0),
                           RightUpperLeg=(-20, 0, 0), LeftLowerLeg=(40, 0, 0), RightLowerLeg=(40, 0, 0)))
    _kostur(p, przysiad, cel=(-0.55, 0.0, -0.05), os=(-0.2, 0.85, -0.45))
    _lapka(p, przysiad, cel=(0.42, -0.4, 0.3), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))
    lot = _poza(p, _z(B, LowerTorso={"obrot": (-8, -4, 0), "przes": (0, 1.0, 0.3)}, UpperTorso=(-12, -6, 0),
                      Head=(-4, 4, 0), Tail=(55, 0, 0), TailTip=(35, 0, 0), LeftEar=(10, 0, 6), RightEar=(10, 0, -6),
                      LeftUpperLeg=(-34, 0, 6), RightUpperLeg=(-34, 0, -6), LeftLowerLeg=(56, 0, 0),
                      RightLowerLeg=(56, 0, 0), LeftFoot=(16, 0, 0), RightFoot=(16, 0, 0)), ziemia=False)
    _kostur(p, lot, cel=(-0.6, 0.15, -0.1), os=(-0.1, 0.72, -0.7))
    _lapka(p, lot, cel=(0.6, 0.08, 0.1), palce=(1, 0.4, 0.2), wnetrze=(0, 0, 1))
    nad = _poza(p, KM._bez_stop(lot, LowerTorso={"obrot": (4, 0, 0), "przes": (0, 0.6, 0.45)}, UpperTorso=(4, -2, 0)),
                ziemia=False)
    _kostur(p, nad, cel=(-0.62, 0.1, 0.18), os=(-0.3, 0.85, 0.45))
    uderza = _poza(p, _z(B, LowerTorso={"obrot": (14, 0, 0), "przes": (0, 0, 0.5)}, UpperTorso=(18, 2, 0),
                         Head=(-14, 0, 0), Tail=(30, 0, 0), TailTip=(-10, 0, 0), LeftEar=(-20, 0, -10),
                         RightEar=(-20, 0, 10), RightUpperLeg=(-28, 0, 0), RightLowerLeg=(44, 0, 0),
                         LeftUpperLeg=(-12, 0, 0), LeftLowerLeg=(30, 0, 0)))
    _kostur(p, uderza, cel=(-0.35, -0.45, 0.5), os=(0.05, -0.3, 1), przod=D)
    _lapka(p, uderza, cel=(0.42, -0.4, 0.1), palce=(0.3, -1, 0), wnetrze=(-1, 0, 0))
    trzyma = _poza(p, KM._bez_stop(uderza, LowerTorso={"obrot": (16, 0, 0), "przes": (0, 0, 0.5)},
                                   UpperTorso=(20, 2, 0)))
    wraca = _poza(p, _z(B, UpperTorso=(6, 2, 0), Tail=(14, 0, 0)))
    _kostur(p, wraca, cel=(-0.52, -0.38, 0.3), os=(-0.3, 1, 0.45))

    def zycie(f):
        return {"TailTip": (0, 14 * KM._fala(f, 20), 0)}
    KM._sekwencja(k, (0, 6, 14, 18, 22, 28, 32, dl),
                  (KM._koniec(p, B), przysiad, lot, nad, uderza, trzyma, wraca, KM._koniec(p, B)),
                  wyg={3: "liniowo"}, zycie=zycie)
    return k


# proca — POSTAWA v2 (3.12.2026, jak postawa łucznika v2; Karol: gumki mają być na wierzchu, nie w głowie). Lustro
# łuku: kot staje PRAWYM barkiem do celu (biodra +72°), pierś w bok (+X), głowa odwrócona do celu (−80°);
# prawa łapa wyciąga procę przed pierś ku celowi (widełki przechylone mocno na zewnątrz, lico do celu); lewa
# łapa łapie kieszonkę na linii strzału (czasy[2]) i odciąga ją pod głowę (czasy[3]), przytrzymanie z drżeniem,
# puszczenie (czasy[5]) — kamyk leci prosto do celu z widełek, gumka wraca z drgnięciem (CieciwaLuku). Linia strzału
# 0,96 przed środkiem ciała, z boku głowy (głowa sięga ±0,83), na wysokości 2,1 — gumki nie wchodzą w głowę.
PROCA_X, PROCA_Y = 0.96, 2.1                   # linia strzału: przed piersią, z boku głowy (głowa do ±0,83)
STAN_PROCA = dict(LowerTorso={"obrot": (0, 72, 0)}, UpperTorso=(-2, 5, 0), Head=(-10, -80, 15), Tail=(30, -20, 0),
                  TailTip=(-5, 0, 0), RightUpperLeg=(-14, 0, -10), LeftUpperLeg=(6, 0, 10), RightLowerLeg=(18, 0, 0),
                  LeftLowerLeg=(10, 0, 0))
STAN_PROCA_CHWYT = dict(STAN_PROCA, LowerTorso={"obrot": (0, 70, 0)}, UpperTorso=(-1, 4, 0), Head=(-9, -78, 14))
# proca w prawej łapie: środek widełek na linii strzału (z 1,05), oś procy przechylona na zewnątrz (widełki bokiem
# od głowy), lico do celu; liczby z przeszukania (gumki ≥ +0,07 od ciała, kamyk ≥ +0,06, kierunek strzału ≤ 7°)
WIDLY_SRODEK = (PROCA_X, PROCA_Y, 1.05)
OS_PROCY = (1.3, 1.0, 0.1)
WIDLY_OD_CHWYTU = 0.84                          # środek widełek od punktu chwytu procy (Proca z Wyrzuconego Drewna)
LEWA_SIEGA = (PROCA_X, PROCA_Y, -0.35)          # nadgarstek lewej łapy: punkt chwytu łapki na linii strzału
LEWA_NACIAGA = (PROCA_X, PROCA_Y, -0.32)


def _proca_przed(p, pz, drga=False):
    """Prawa łapa z procą przed piersią: środek widełek w WIDLY_SRODEK, oś procy OS_PROCY, lico do celu."""
    bark = KM._fk(p, pz)["RightUpperArm"][1]
    n = math.sqrt(sum(v * v for v in OS_PROCY))
    a = tuple(v / n for v in OS_PROCY)
    w = (WIDLY_SRODEK[0], WIDLY_SRODEK[1] + (0.02 if drga else 0.0), WIDLY_SRODEK[2] + (0.04 if drga else 0.0))
    g = tuple(w[i] - a[i] * WIDLY_OD_CHWYTU for i in range(3))
    _kostur(p, pz, cel=tuple(g[i] - bark[i] for i in range(3)), os=a, przod=(0, 0.12 if drga else 0.0, 1),
            biegun=(-2.75, -1, 0.3))


def _lewa_swiat(p, pz, cel, palce=(0, 0.1, 1), wnetrze=(-1, 0, 0), biegun=(-0.2, -1, -0.6)):
    """Lewa łapka z nadgarstkiem w punkcie `cel` (bezwzględnie, osie modelu)."""
    bark = KM._fk(p, pz)["LeftUpperArm"][1]
    _lapka(p, pz, cel=tuple(cel[i] - bark[i] for i in range(3)), palce=palce, wnetrze=wnetrze, biegun=biegun)


def strzal(p, dl=42, nazwa="strzal", czasy=(0, 4, 10, 16, 26, 27, 33, 37, 42)):
    """Strzał z procy, postawa v2: kot obraca się prawym barkiem do celu i wysuwa procę, staje bokiem z procą przed
    piersią, lewa łapa łapie kieszonkę na linii strzału (czasy[2]), odciąga ją pod głowę (czasy[3]), przytrzymuje
    z drżeniem, puszcza (WYPUSZCZENIE w czasy[5]) — odskok łapy, powrót. Krótsza wersja: atak_proca."""
    k = p.klip(nazwa, dl, petla=False)
    c = czasy
    B = KM._baza(p)
    pol = dict(LowerTorso={"obrot": (0, 30, 0)}, UpperTorso=(0, 8, 0), Head=(-2, -36, 0))
    wysuw = _poza(p, _z(B, **pol))
    _kostur(p, wysuw, cel=(0.15, -0.2, 0.5), os=(0.2, 0.9, 0.4), przod=(0, 0, 1))
    _lapka(p, wysuw, cel=(-0.2, -0.3, 0.35), palce=(-0.3, -0.3, 1), wnetrze=(-1, 0, 0))
    celuje = _poza(p, _z(B, LeftEar=(-6, 0, -4), RightEar=(-6, 0, 4), **STAN_PROCA_CHWYT))
    _proca_przed(p, celuje)
    _lewa_swiat(p, celuje, LEWA_SIEGA)
    naciaga = _poza(p, _z(B, LeftEar=(-22, 0, -10), RightEar=(-22, 0, 10), **STAN_PROCA))
    _proca_przed(p, naciaga)
    _lewa_swiat(p, naciaga, LEWA_NACIAGA)
    puszcza = _poza(p, _z(B, LeftEar=(8, 0, 4), RightEar=(8, 0, -4),
                          **dict(STAN_PROCA, UpperTorso=(-4, 21, 0), Tail=(40, -20, 0), TailTip=(5, 0, 0))))
    _proca_przed(p, puszcza, drga=True)
    _lewa_swiat(p, puszcza, (PROCA_X + 0.1, PROCA_Y - 0.1, -0.6), palce=(0.5, 0.6, -0.6), wnetrze=(-1, 0, 0),
                biegun=(-0.2, -0.6, -1))
    po = _poza(p, _z(B, LeftEar=(4, 0, 2), RightEar=(4, 0, -2), **STAN_PROCA))
    _proca_przed(p, po)
    _lewa_swiat(p, po, (PROCA_X - 0.1, PROCA_Y - 0.45, -0.5), palce=(0.2, -0.7, -0.6), wnetrze=(-1, 0, 0))
    cofa = _poza(p, _z(B, **pol))
    _kostur(p, cofa, cel=(0.15, -0.2, 0.5), os=(0.2, 0.9, 0.4), przod=(0, 0, 1))
    _lapka(p, cofa, **LAPKA_LUZEM)

    def zycie(f):
        w = KM._okno(f, c[3], c[4], 2)
        return {"RightHand": (2.5 * w * KM._fala(f, 3), 0, 0), "LeftHand": (0, 0, 3 * w * KM._fala(f, 3, 0.3)),
                "UpperTorso": (0, 0, 1.2 * w * KM._fala(f, 4)), "TailTip": (0, 12 * KM._fala(f, 21), 0)}
    KM._sekwencja(k, c, (KM._koniec(p, B), wysuw, celuje, naciaga, naciaga, puszcza, po, cofa, KM._koniec(p, B)),
                  wyg={4: "liniowo"}, zycie=zycie)
    return k


def atak_proca(p):
    """Zwykły atak procą (0,9 s): ten sam strzał co „Zatruta strzała”, szybciej — wypuszczenie kamyka kl. 16."""
    return strzal(p, dl=27, nazwa="atak_proca", czasy=(0, 3, 7, 11, 15, 16, 20, 24, 27))


# łuk — atak, POSTAWA ŁUCZNIKA v2 (3.12.2026, Karol po filmie cięciwy: „strzała jest za duża, a postawa strzały jest do
# zmiany. Ręka, która trzyma łuk, jest zbugowana”). Łapki kota sięgają 0,64 studa (bark → nadgarstek), barki są
# 1,72 od siebie, głowa (1,65 × 1,3 × 1,4) zaczyna się 0,14 nad barkami — strzała równoległa do celu, z cięciwą
# w prawej łapie, mieści się tylko PRZED PIERSIĄ kota stojącego bokiem, na wysokości barków, pod głową:
#   • kot staje bokiem (biodra −86°: lewy bark do celu, pierś w bok), głowa odwrócona do celu (+80°), pochylona
#     i przechylona (−14°, −18°: dolny brzeg głowy nad cięciwą);
#   • lewa łapa wyciąga łuk daleko przed pierś, ku celowi, pięść na majdanie; łuk pochylony górą do celu (23°),
#     lico do celu;
#   • linia strzały: 0,635 studa przed środkiem ciała (pierś kończy się 0,48), na wysokości 1,61 (głowa od 1,84),
#     równolegle do celu; prawa łapa łapie cięciwę na tej linii (kl. 8) i odciąga ją pod głowę (kl. 12), przytrzymuje
#     z drżeniem, puszcza w kl. 18 (bez zmian: CHWILE) — łapa odskakuje do tyłu, łuk drga;
#   • strzała leży na cięciwie wzdłuż linii (CieciwaLuku: od łapy przez punkt PociskLuk) i od razu celuje w cel.
LINIA_X, LINIA_Y = -0.635, 1.61               # linia strzały (osie modelu; cel w +Z)
STAN_LUK = dict(LowerTorso={"obrot": (0, -86, 0)}, UpperTorso=(-2, 1.25, 0), Head=(-14, 80, -18), Tail=(30, 20, 0),
                TailTip=(-5, 0, 0), LeftUpperLeg=(-14, 0, 10), RightUpperLeg=(6, 0, -10), LeftLowerLeg=(18, 0, 0),
                RightLowerLeg=(10, 0, 0))
STAN_LUK_CHWYT = dict(STAN_LUK)
# środek chwytu łuku (osie modelu, bezwzględnie): przed piersią, daleko ku celowi; łuk pochylony górą do celu (23°)
# i lekko na zewnątrz — dobrane przeszukaniem (najmniejszy odstęp cięciwy, strzały i łuku od ciała, 3.12.2026)
LUK_PRZED = dict(chwyt=(LINIA_X, LINIA_Y, 1.2), os=(0.085, 0.917, 0.389), przod=(0, 0, 1), biegun=(4.425, -1, 0.3))
LUK_DRGA = dict(LUK_PRZED, chwyt=(LINIA_X, LINIA_Y + 0.02, 1.24), os=(0.085, 0.88, 0.47))
# unoszenie (i powrót): łuk od razu w miejscu strzału (obrót z boku przed pierś trwa 3 klatki: kl. 0–3 i 26–30),
# w przejściu do naciągu i po puszczeniu cięciwa nie przechodzi przez pierś
LUK_UNOSI = dict(LUK_PRZED)
PRAWA_UNOSI = dict(cel=(-0.35, -0.25, 0.4), palce=(0.4, -0.3, 1), wnetrze=(1, 0, 0), biegun=(-1, -0.8, 0))
# łokieć na zewnątrz (−X) i w dół: przedramię jak najdalej od piersi (łapa na granicy zasięgu — dotyka jej ok. 0,12)
PRAWA_SIEGA = dict(cel=(LINIA_X, LINIA_Y, -0.65), palce=(0, 0.1, 1), wnetrze=(1, 0, 0), biegun=(-1, -0.5, -0.5),
                   swiat=True)
PRAWA_PRZY_POLICZKU = dict(cel=(LINIA_X, LINIA_Y, -0.625), palce=(0, 0.1, 1), wnetrze=(1, 0, 0),
                           biegun=(-1, -0.5, -0.5), swiat=True)
PRAWA_ODSKOK = dict(cel=(LINIA_X - 0.35, LINIA_Y - 0.1, -0.75), palce=(-0.6, 0.2, -0.7), wnetrze=(1, 0, 0),
                    biegun=(-1, -0.5, -0.5), swiat=True)
PRAWA_PO = dict(cel=(LINIA_X - 0.2, LINIA_Y - 0.35, -0.7), palce=(-0.2, -0.7, -0.6), wnetrze=(1, 0, 0),
                biegun=(-1, -0.5, -0.5), swiat=True)


def strzal_luk(p, dl=42, nazwa="strzal_luk", czasy=(0, 5, 11, 17, 26, 27, 33, 37, 42)):
    """Strzał z łuku, postawa łucznika v2 (łuk w LEWEJ łapie, pięść na majdanie, KW.luk_w_chwycie): kot obraca się
    bokiem i unosi łuk, staje bokiem z łukiem przed piersią (lico do celu), prawa łapa łapie cięciwę na linii strzały
    (czasy[2]), odciąga ją pod głowę (czasy[3]), przytrzymuje z drżeniem, puszcza (WYPUSZCZENIE w czasy[5]) — odskok
    łapy i drgnięcie łuku, powrót. Krótsza wersja (zwykły atak łukiem): atak_luk."""
    k = p.klip(nazwa, dl, petla=False)
    c = czasy
    B = KW.baza(p, "idle_luk")             # zaczyna się i kończy w spoczynku z łukiem
    # wejście: kot obraca się bokiem RAZEM z łukiem (klatka pośrednia: łuk ze spoczynku obrócony z tułowiem o −43°,
    # wciąż z boku ciała), potem łuk przed pierś przed tułowiem — łuk i cięciwa nie przecinają tułowia
    obrot = _z(B, LowerTorso={"obrot": (0, -43, 0)}, UpperTorso=(0, 0, 0), Head=(-6, 40, -8))
    wysuwa = _poza(p, obrot)
    KW.luk_w_chwycie(p, wysuwa, **_obrocone(LUK_SPOCZYNEK, -43.0))
    KW.prawa_lapka(p, wysuwa, **PRAWA_LUZEM)
    pol = dict(STAN_LUK_CHWYT, Head=(-12, 72, -14))
    unosi = _poza(p, _z(B, **pol))
    KW.luk_w_chwycie(p, unosi, **LUK_UNOSI)
    KW.prawa_lapka(p, unosi, **PRAWA_PO)
    chwyta = _poza(p, _z(B, LeftEar=(-6, 0, -4), RightEar=(-6, 0, 4), **STAN_LUK_CHWYT))
    KW.luk_w_chwycie(p, chwyta, **LUK_PRZED)
    KW.prawa_lapka(p, chwyta, **PRAWA_SIEGA)
    naciaga = _poza(p, _z(B, LeftEar=(-22, 0, -10), RightEar=(-22, 0, 10), **STAN_LUK))
    KW.luk_w_chwycie(p, naciaga, **LUK_PRZED)
    KW.prawa_lapka(p, naciaga, **PRAWA_PRZY_POLICZKU)
    puszcza = _poza(p, _z(B, LeftEar=(8, 0, 4), RightEar=(8, 0, -4),
                          **dict(STAN_LUK, UpperTorso=(-4, -21, 0), Tail=(40, 20, 0), TailTip=(5, 0, 0))))
    KW.luk_w_chwycie(p, puszcza, **LUK_DRGA)
    KW.prawa_lapka(p, puszcza, **PRAWA_ODSKOK)
    po = _poza(p, _z(B, LeftEar=(4, 0, 2), RightEar=(4, 0, -2), **STAN_LUK))
    KW.luk_w_chwycie(p, po, **LUK_PRZED)
    KW.prawa_lapka(p, po, **PRAWA_PO)
    cofa = _poza(p, _z(B, **pol))
    KW.luk_w_chwycie(p, cofa, **LUK_UNOSI)
    KW.prawa_lapka(p, cofa, **PRAWA_PO)
    wraca = _poza(p, obrot)
    KW.luk_w_chwycie(p, wraca, **_obrocone(LUK_SPOCZYNEK, -43.0))
    KW.prawa_lapka(p, wraca, **PRAWA_LUZEM)

    def zycie(f):
        w = KM._okno(f, c[3], c[4], 2)
        return {"RightHand": (2.5 * w * KM._fala(f, 3), 0, 0), "LeftHand": (0, 0, 1.5 * w * KM._fala(f, 3, 0.3)),
                "UpperTorso": (0, 0, 1.0 * w * KM._fala(f, 4)), "TailTip": (0, 10 * KM._fala(f, 21), 0)}
    m1, m2 = (c[0] + c[1]) / 2.0, (c[7] + c[8]) / 2.0
    KM._sekwencja(k, (c[0], m1) + tuple(c[1:8]) + (m2, c[8]),
                  (KM._koniec(p, B), wysuwa, unosi, chwyta, naciaga, naciaga, puszcza, po, cofa, wraca,
                   KM._koniec(p, B)), wyg={5: "liniowo"}, zycie=zycie)
    return k


def _obrocone(luk, kat):
    """Ułożenie łuku (luk_w_chwycie, bezwzględne) obrócone wokół osi pionowej modelu o `kat` stopni — tak jak tułów
    o ten kąt (ujemny: lewy bark do przodu)."""
    a = math.radians(kat)
    c, s = math.cos(a), math.sin(a)

    def r(v):
        return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)
    return dict(luk, chwyt=r(luk["chwyt"]), os=r(luk["os"]), przod=r(luk["przod"]), biegun=r(luk["biegun"]))


def atak_luk(p):
    """Zwykły atak łukiem (1,0 s): wypuszczenie strzały kl. 18."""
    return strzal_luk(p, dl=30, nazwa="atak_luk", czasy=(0, 3, 8, 12, 17, 18, 22, 26, 30))


def atak_ciecie(p):
    """Nóż: cięcie — klip cięcia Kota-Wojownika (kot_wojownik.atak) na postaci Zwiadowcy (0,67 s, trafienie kl. 10)."""
    from swiat.postacie import kot_wojownik as KWoj
    return KWoj.atak(p, dl=20, nazwa="atak_ciecie")


def skupienie(p, dl=36):
    k = p.klip("skupienie", dl, petla=False)
    B = KM._baza(p)
    skupia = _poza(p, _z(B, UpperTorso=(14, 0, 0), Head=(14, 0, 0), Tail=(-8, 0, 0), TailTip=(10, 0, 0),
                         LeftEar=(-26, 0, -12), RightEar=(-26, 0, 12), LeftUpperLeg=(-16, 0, 0),
                         RightUpperLeg=(-16, 0, 0), LeftLowerLeg=(30, 0, 0), RightLowerLeg=(30, 0, 0)))
    _kostur(p, skupia, cel=(-0.4, -0.45, 0.28), os=(-0.12, 1, 0.25))
    _lapka(p, skupia, cel=(0.36, -0.42, 0.3), palce=(-0.3, -0.2, 1), wnetrze=(-1, 0, 0))
    otwiera = _poza(p, _z(B, UpperTorso=(-6, 0, 0), Head=(-10, 0, 0), Tail=(42, 0, 0), TailTip=(24, 0, 0),
                          LeftEar=(12, 0, 6), RightEar=(12, 0, -6)))
    _kostur(p, otwiera, cel=(-0.58, 0.12, 0.12), os=(-0.12, 1, 0.15))
    _lapka(p, otwiera, cel=(0.58, 0.15, 0.1), palce=(1, 0.6, 0.2), wnetrze=(0, 0, 1))

    def zycie(f):
        w = KM._okno(f, 15, 30, 2)
        return {"TailTip": (0, 16 * KM._fala(f, 18), 0), "LeftEar": (0, 0, -4 * w * KM._fala(f, 9)),
                "RightEar": (0, 0, 4 * w * KM._fala(f, 9)), "UpperTorso": (1.2 * w * KM._fala(f, 15), 0, 0)}
    KM._sekwencja(k, (0, 8, 14, 30, dl), (KM._koniec(p, B), skupia, otwiera, otwiera, KM._koniec(p, B)),
                  wyg={1: "liniowo"}, zycie=zycie)
    return k


# klipy Zwiadowcy i wspólne z Kotem-Magiem w wersji z łukiem: te same pozy, ale zaczynają się i kończą w spoczynku
# z łukiem (idle_luk), a lewa łapa trzyma łuk pionowo, lekko na zewnątrz (KW.luk) zamiast wolnej łapki — inaczej łuk
# wchodził w tułów (koszulka do 0,45 studa). W upadku leżący kot ma łuk częściowo w ziemi (do 0,7 studa, kl. 25–40).
WARIANTY_LUKU = ("wiwat", "unik", "trafienie", "upadek", "uderzenie_z_gory", "skupienie")


def _warianty_z_lukiem(p):
    import swiat.postacie.kot_zwiadowca as ja
    stary_baza, stary_koniec, stary_lapka_km, stary_lapka = KM._baza, KM._koniec, KM._lapka, ja._lapka
    # pierwsza i ostatnia klatka = spoczynek z łukiem (idle_luk); pozy pośrednie, które nie ustawiają lewej łapy,
    # biorą ją z dawnego spoczynku z łukiem (LUK_WARIANTOW: łuk przy boku, lico do przodu), łapki wariantów (KW.luk)
    # mają to samo ułożenie łuku — środek tych klipów jak przed poprawką postawy łucznika (3.12.2026)
    B_idle = KW.baza(p, "idle_luk")
    pz = _poza(p, dict(B_idle))
    KW.luk(p, pz, **LUK_WARIANTOW)
    B_mieszana = dict(B_idle, **{n: tuple(round(v, 3) for v in pz[n]["obrot"]) for n in LEWA_LAPA})

    def baza_luku(q):
        return dict(B_mieszana)

    def koniec_luku(q, B):
        return _poza(q, dict(B_idle))

    def lapka_z_lukiem(q, pz, cel, palce=(0, -1, 0), wnetrze=KM.PRZOD, biegun=(1, -1, 0)):
        return KW.luk(q, pz, cel=cel, os=LUK_WARIANTOW["os"], przod=LUK_WARIANTOW["przod"], biegun=biegun)
    funkcje = {"wiwat": KM.wiwat, "unik": KM.unik, "trafienie": KM.trafienie, "upadek": KM.upadek,
               "uderzenie_z_gory": uderzenie_z_gory, "skupienie": skupienie}
    for nazwa in WARIANTY_LUKU:
        stary = next(k for k in p.klipy if k.nazwa == nazwa)
        stary.nazwa = nazwa + "__zwykly"
        KM._baza, KM._koniec = baza_luku, koniec_luku
        KM._lapka = ja._lapka = lapka_z_lukiem
        KW._ODCHYL[0] = KW.ODCHYL_WSPOLNYCH if nazwa in ("wiwat", "unik", "trafienie", "upadek") else (0.0, 0.0, 0.0)
        try:
            funkcje[nazwa](p)
        finally:
            KM._baza, KM._koniec, KM._lapka, ja._lapka = stary_baza, stary_koniec, stary_lapka_km, stary_lapka
            KW._ODCHYL[0] = (0.0, 0.0, 0.0)
        nowy = next(k for k in p.klipy if k.nazwa == nazwa)
        nowy.nazwa = nazwa + "_luk"
        stary.nazwa = nazwa


def klipy(p):
    KW.spoczynek_i_chod(p, poza_bazowa)
    spoczynek_i_chod_luk(p)
    KW.wspolne(p)
    atak(p)
    uderzenie_z_gory(p)
    strzal(p)
    atak_proca(p)
    strzal_luk(p)
    atak_luk(p)
    atak_ciecie(p)
    skupienie(p)
    _warianty_z_lukiem(p)
    return p


_ODN = []


def odniesienie():
    """Postać odniesienia (gołe ciało + proca) z klipami — liczona raz na proces."""
    if not _ODN:
        _ODN.append(klipy(KW.odniesienie(ID + "_odniesienie", NAZWA + " — odniesienie klipów", KLASA)))
    return _ODN[0]


def zbuduj():
    """[szablon walki: Koci Zwiadowca (strój Pawła) z procą i klipami walki]."""
    return [KW.szablon(KLASA, odniesienie(), ID, NAZWA)]


if __name__ == "__main__":
    KW.glowna(sys.modules[__name__])
