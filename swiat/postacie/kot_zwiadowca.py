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
  idle_luk, chod_luk  poza gotowości (25.12.2026): kot stoi bokiem, głowa do celu, lewa łapa trzyma łuk pionowo przed sobą na
                    wysokości piersi, po stronie kamery walki, cięciwa od strony ciała; w chodzie łuk lekko kołysze się z krokiem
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
# Spoczynek i chód od 25.12.2026 = POZA GOTOWOŚCI: łuk z boku ciała (3.12 i 24.12.2026) zasłaniał kot, bo kamera walki stoi
# za nim po jego prawej stronie. Teraz kot stoi bokiem jak w naciągu (LUK_GOTOWOSC: biodra i tułów razem −100°, głowa z powrotem
# do celu), a lewa łapa trzyma łuk pionowo przed sobą na wysokości piersi: z obu kamer walki widać co najmniej 60% tego, co
# przy pełnym naciągu. Mniejszy obrót nie wystarcza: łapa sięga 0,62 studa, więc przy −65° łuk wystaje przed głowę i zbroję
# w ok. 1/3, a z przodu zasłania pysk. Tułów w spoczynku nie jest pochylony (pochyl 0), bo przy obróconych biodrach pochylenie
# przesuwa głowę w stronę łuku. `os` i `przod` opisują chwyt RODZAJU (z niego liczą się klipy), a model łuku jest względem niego
# obrócony (chwyty.LUK_W_LAPIE, D-345), dlatego liczby wyglądają na skos: łuk w łapie stoi 14° od pionu w spoczynku i 15° w chodzie.
# Przeszukanie, bramki (głowa, tułów, zbroja, ziemia, widoczność; wszystkie łuki, 3 rasy) i dawne pozy: luki_trzymanie.py.
LUK_SPOCZYNEK = dict(chwyt=(-0.816, 1.539, 1.069), os=(0.065, 0.944, 0.322), przod=(0.366, -0.323, 0.873), biegun=(0.364, -1.907, 0.674))
# obrót ciała w pozie gotowości (stopnie wokół pionu; pochyl = pochylenie tułowia do przodu); dodawany też do póz wariantów
# (_z_ogon_luku), a w upadku wygaszany (UPADEK_LUK_OBROT)
LUK_GOTOWOSC = dict(biodra=-43.0, tulow=-57.0, pochyl=0.0)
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
KROKI_LUK = tuple(c for c in KW.KROKI if c[0] not in LEWA_LAPA + ("Tail", "TailTip") and c[:4] != ("UpperTorso", "obrot", (4, 0, 0), 2)) + (
    ("Tail", "obrot", (0, 10, 3), 1, 0.2, None), ("TailTip", "obrot", (0, 12, 6), 1, 0.05, None))


def _z_gotowoscia(zmiany, ile=1.0):
    """Zmiany pozy (KM._z) z obrotem gotowości LUK_GOTOWOSC (razy `ile`) dodanym do bioder, tułowia i (z powrotem) głowy."""
    g, d = LUK_GOTOWOSC, dict(zmiany)
    for n, kat in (("LowerTorso", g["biodra"]), ("UpperTorso", g["tulow"]), ("Head", -g["biodra"] - g["tulow"])):
        if n in d:
            v = d[n]
            o = v.get("obrot", (0, 0, 0)) if isinstance(v, dict) else v
            o = (o[0], o[1] + ile * kat, o[2])
            d[n] = dict(v, obrot=o) if isinstance(v, dict) else o
    return d


def _prawa_luzem(**zmiany):
    """PRAWA_LUZEM (osie kota patrzącego prosto) obrócona z tułowiem gotowości."""
    a = math.radians(LUK_GOTOWOSC["biodra"] + LUK_GOTOWOSC["tulow"])
    return {k: (v[0] * math.cos(a) + v[2] * math.sin(a), v[1], v[2] * math.cos(a) - v[0] * math.sin(a)) for k, v in dict(PRAWA_LUZEM, **zmiany).items()}


KROK_TULOW = (2.0, 1.0)                 # pochylenie tułowia w chodzie z łukiem: kołysanie i stałe (stopnie)
KROK_LUKU = (0.04, 4.0)                 # kołysanie łuku w chodzie: do przodu (studa) i pochylenie (stopnie)


def poza_bazowa_luk(p, nogi_proste=False):
    nogi = {} if nogi_proste else dict(LeftUpperLeg=(-6, 0, 4), RightUpperLeg=(-6, 0, -4), LeftLowerLeg=(10, 0, 0),
                                       RightLowerLeg=(10, 0, 0))
    pz = _poza(p, _z_gotowoscia(dict(LowerTorso=(0, 0, 0), UpperTorso=(LUK_GOTOWOSC["pochyl"], 0, 0), Head=(-2, 0, 0), **dict(OGON_LUK, **nogi))))
    KW.prawa_lapka(p, pz, **_prawa_luzem())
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
    """idle_luk (oddech: chwyt unosi się o 0,012) i chod_luk (łuk pionowo przed kotem kołysze się z krokiem:
    KROK_LUKU, podskok 0–0,06 dwa razy na cykl)."""
    KW.spoczynek_i_chod(p, poza_bazowa_luk, nazwy=("idle_luk", "chod_luk"), oddech=ODDECH_LUK,
                        kroki=KROKI_LUK + (("UpperTorso", "obrot", (KROK_TULOW[0], 0, 0), 2, 0.1, (KROK_TULOW[1], 0, 0)),),
                        klatka_idle=_klatka_luku(p, lambda t: (0.0, 0.012 * math.sin(2 * math.pi * (t + 0.25)), 0.0,
                                                               0.0)),
                        klatka_chodu=_klatka_luku(p, lambda t: (0.0, 0.03 + 0.03 * math.sin(4 * math.pi * t),
                                                                KROK_LUKU[0] * math.sin(2 * math.pi * t),
                                                                KROK_LUKU[1] * math.sin(2 * math.pi * t))))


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


# proca — POSTAWA v3 (runda 2, 3.12.2026; lustro łucznika: kot PRAWYM barkiem do celu, pierś w bok). Karol: „proca
# ma być skierowana do przeciwnika”. W v2 lewa łapa w wysunięciu przechodziła przez pierś (do −0,44 w koszulce),
# lewe przedramię leżało przed piersią (−0,18), gumka procy startowej wchodziła w głowę (−0,11), a kieszonka
# procy startowej celowała 13° obok celu. Wymóg jak dla łuku: ≥ 0,05 studa w każdej klatce, gołe ciało i koszulka,
# trzy proce (startowa, Proca z Gałęzi, Proca z Wyrzuconego Drewna — gumki poza siatką, CieciwaLuku). Liczby
# z przeszukania pozy naciągu (oba ciała, trzy proce: łapy, gumka, kieszonka z kamykiem, siatki proc, kierunek
# kieszonka → środek widełek ≤ 7–9° od celu dla każdej procy):
#   • kot bokiem (biodra PROCA_V3["th"]), głowa do celu;
#   • prawa łapa: środek widełek (średnio 0,97 od chwytu) w W, oś procy wzdłuż „os” (az, el), lico do celu
#     obrócone wokół osi o „lic”, łokieć „biegun_p”;
#   • lewa łapa: punkt chwytu łapki (kieszonka) w N, palce, wnętrze, łokieć — za lewym bokiem tułowia.
PROCA_V3 = dict(th=83.288, ut=(-13.169, -14.754, 13.769), glowa=(0.33, -83.346, 23.289), W=(0.652, 2.436, 1.331), os=(96.24, 42.517),
                lic=59.431, biegun_p=(60.102, -33.168), N=(0.6, 2.453, -0.809), palce=(106.945, 21.357), wnetrze=-178.365,
                biegun_l=(-136.593, -73.011),
                nogi=dict(Tail=(30, -20, 0), TailTip=(-5, 0, 0), RightUpperLeg=(-14, 0, -10), LeftUpperLeg=(6, 0, 10),
                          RightLowerLeg=(18, 0, 0), LeftLowerLeg=(10, 0, 0)))
WIDLY_OD_CHWYTU = 0.97                          # środek widełek od chwytu (średnio z trzech proc gry)
PROCA_V3_SIEGA = 0.111
PROCA_V3_ODSKOK = (0.344, 0.05, -0.12)
PROCA_V3_PO = dict(cel=(0.575, 1.8, -1.0), palce=(0.0, -1.0, 0.1), wnetrze=(-1.019, 0.0, 0.0), biegun=(-0.282, 0.291,
                   -0.86))
PROCA_V3_DRGA = dict(lic=6.0, W=(0.051, -0.058, 0.04))
# wysunięcie (i cofnięcie) procy: kot w pół obrotu, proca uniesiona przed prawym barkiem, lewa łapka przy boku
PROCA_V3_WYSUW = dict(th=26.183, ut=(0.0, 9.73, 0.044), glowa=(-2.013, -89.917, 0.087), cel=(0.15, -0.2, 0.599),
                      os=(0.25, 0.607, 0.441), lapka=(0.55, -0.413, 0.215), ogon=(-6.47, 41.723, 0.0))
# dawne nazwy (testy): linia strzału z procy = środek widełek
PROCA_X, PROCA_Y = PROCA_V3["W"][0], PROCA_V3["W"][1]
WIDLY_SRODEK = PROCA_V3["W"]


PROCA_V3_OGON = (25.988, -20.0, 0.016)


def _stan_procy_v3(B, **zmiany):
    v = PROCA_V3
    d = dict(LowerTorso={"obrot": (0, v["th"], 0)}, UpperTorso=v["ut"], Head=v["glowa"],
             **dict(v["nogi"], Tail=PROCA_V3_OGON))
    d.update(zmiany)
    return _z(B, **d)


def _proca_przed(p, pz, drga=False):
    """Prawa łapa z procą przed piersią (postawa v3): środek widełek w W, oś procy „os”, lico do celu."""
    v = PROCA_V3
    a = KM._n(_kier(*v["os"]))
    F0 = KM._n(tuple((0.0, 0.0, 1.0)[i] - a[2] * a[i] for i in range(3)))
    Bv = KM._kr(a, F0)
    l = math.radians(v["lic"] + (PROCA_V3_DRGA["lic"] if drga else 0.0))
    F = tuple(F0[i] * math.cos(l) + Bv[i] * math.sin(l) for i in range(3))
    dw = PROCA_V3_DRGA["W"] if drga else (0.0, 0.0, 0.0)
    w = (v["W"][0] + dw[0], v["W"][1] + dw[1], v["W"][2] + dw[2])
    bark = KM._fk(p, pz)["RightUpperArm"][1]
    g = tuple(w[i] - a[i] * WIDLY_OD_CHWYTU - bark[i] for i in range(3))
    _kostur(p, pz, cel=g, os=a, przod=F, biegun=_kier(*v["biegun_p"]))


def _lewa_swiat(p, pz, cel, palce=(0, 0.1, 1), wnetrze=(-1, 0, 0), biegun=(-0.2, -1, -0.6)):
    """Lewa łapka z nadgarstkiem w punkcie `cel` (bezwzględnie, osie modelu)."""
    bark = KM._fk(p, pz)["LeftUpperArm"][1]
    _lapka(p, pz, cel=tuple(cel[i] - bark[i] for i in range(3)), palce=palce, wnetrze=wnetrze, biegun=biegun)


def lewa_na_kieszonce(p, pz, dz=0.0, przes=(0.0, 0.0, 0.0)):
    """Lewa łapka z punktem chwytu (kieszonka procy) w N (+ dz wzdłuż strzału, + przes)."""
    v = PROCA_V3
    palce = KM._n(_kier(*v["palce"]))
    n = (v["N"][0] + przes[0], v["N"][1] + przes[1], v["N"][2] + dz + przes[2])
    _lewa_swiat(p, pz, tuple(n[i] - 0.11 * palce[i] for i in range(3)), palce=palce, wnetrze=_kier(v["wnetrze"], 0.0),
                biegun=_kier(*v["biegun_l"]))


def strzal(p, dl=42, nazwa="strzal", czasy=(0, 4, 7, 16, 26, 27, 33, 37, 42)):
    """Strzał z procy, postawa v3: kot obraca się prawym barkiem do celu i wysuwa procę (lewa łapka przy boku), staje
    bokiem z procą przed piersią, lewa łapa łapie kieszonkę (czasy[2]), odciąga ją za lewy bok (czasy[3]),
    przytrzymuje z drżeniem, puszcza (WYPUSZCZENIE w czasy[5]) — odskok łapki, łapka opada, powrót. Krótsza wersja:
    atak_proca. Runda 2: proca stoi w miejscu strzału (czasy[2]) 2–3 klatki PRZED sięgnięciem gumki (cieciwa.KLATKI
    „siega”), więc gumka idzie do łapki, gdy proca już nie rusza się przy głowie."""
    k = p.klip(nazwa, dl, petla=False)
    c = czasy
    B = KM._baza(p)
    ws = PROCA_V3_WYSUW
    pol = dict(LowerTorso={"obrot": (0, ws["th"], 0)}, UpperTorso=ws["ut"], Head=ws["glowa"], Tail=ws["ogon"])
    lapka = dict(LAPKA_LUZEM, cel=ws["lapka"])
    wysuw = _poza(p, _z(B, **pol))
    _kostur(p, wysuw, cel=ws["cel"], os=ws["os"], przod=(0, 0, 1))
    _lapka(p, wysuw, **lapka)
    celuje = _poza(p, _stan_procy_v3(B, LeftEar=(-6, 0, -4), RightEar=(-6, 0, 4)))
    _proca_przed(p, celuje)
    lewa_na_kieszonce(p, celuje, dz=PROCA_V3_SIEGA)
    naciaga = _poza(p, _stan_procy_v3(B, LeftEar=(-22, 0, -10), RightEar=(-22, 0, 10)))
    _proca_przed(p, naciaga)
    lewa_na_kieszonce(p, naciaga)
    puszcza = _poza(p, _stan_procy_v3(B, LeftEar=(8, 0, 4), RightEar=(8, 0, -4), TailTip=(5, 0, 0)))
    _proca_przed(p, puszcza, drga=True)
    lewa_na_kieszonce(p, puszcza, przes=PROCA_V3_ODSKOK)
    po = _poza(p, _stan_procy_v3(B, LeftEar=(4, 0, 2), RightEar=(4, 0, -2)))
    _proca_przed(p, po)
    _lewa_swiat(p, po, **PROCA_V3_PO)
    cofa = _poza(p, _z(B, **pol))
    _kostur(p, cofa, cel=ws["cel"], os=ws["os"], przod=(0, 0, 1))
    _lapka(p, cofa, **lapka)

    def zycie(f):
        w = KM._okno(f, c[3], c[4], 2)
        return {"RightHand": (2.5 * w * KM._fala(f, 3), 0, 0), "LeftHand": (0, 0, 3 * w * KM._fala(f, 3, 0.3)),
                "UpperTorso": (0, 0, 1.2 * w * KM._fala(f, 4)), "TailTip": (0, 12 * KM._fala(f, 21), 0)}
    KM._sekwencja(k, c, (KM._koniec(p, B), wysuw, celuje, naciaga, naciaga, puszcza, po, cofa, KM._koniec(p, B)),
                  wyg={4: "liniowo"}, zycie=zycie)
    return k


def atak_proca(p):
    """Zwykły atak procą (0,9 s): ten sam strzał co „Zatruta strzała”, szybciej — wypuszczenie kamyka kl. 16."""
    return strzal(p, dl=27, nazwa="atak_proca", czasy=(0, 3, 5, 11, 15, 16, 20, 24, 27))


# łuk — atak, POSTAWA ŁUCZNIKA v3 (runda 2, 3.12.2026; v2 z rana: kot bokiem, łuk przed piersią). Karol: „łuk może
# być za blisko ciała i jak będzie, to będzie bug”. Wymóg: odstęp POWIERZCHNI ≥ 0,05 studa w każdej klatce, na gołym
# ciele i na kocie rasy w koszulce, dla 9 łuków gry (swiat/test_walki2/cieciwa.py --kontrola). W v2 prawe przedramię
# leżało przed piersią (−0,17, w koszulce −0,23), cięciwa ocierała dolny brzeg głowy, a przy obrocie łuk dotykał
# koszulki. Łapki kota sięgają 0,62 studa, przedramię i łapka mają 0,42 grubości, koszulka sięga 0,545 przed środek
# tułowia — strzała mieści się tylko przed piersią kota stojącego bokiem, a łapa na cięciwie tylko ZA prawym bokiem:
#   • kot bokiem (biodra LUK_V3["th"], lewy bark do celu), głowa do celu, przechylona od cięciwy;
#   • linia strzały x = AX, y = AY (cel w +Z), równoległa do celu; nock (punkt chwytu prawej łapki) w z = NZ — za
#     prawym bokiem tułowia, łapka palcami od piersi (palce), łokieć na zewnątrz (biegun_p) — dłuższy naciąg niż w v2;
#   • łuk w lewej łapie (pięść na tyle majdanu): punkt PociskLuk (środek chwytu + 0,5 wzdłuż lica) leży na linii
#     strzały, oś łuku pochylona górą do celu o alfa i odchylona górą na zewnątrz o beta;
#   • liczby z przeszukania pozy naciągu (oba ciała, 9 łuków: łapy, cięciwa w naciągu i w spoczynku z przeskokiem,
#     strzała z lotkami, siatki łuków), pozy pośrednie (unoszenie, puszczenie, po strzale) sprawdzone kontrolą klatek.
LUK_V3 = dict(th=-87.5, ut=(3.567, 0.518, 0.541), glowa=(-21.061, 96.311, -28.13), AX=-0.789, AY=1.541, GZ=1.12,
              alfa=27.827, beta=-12.415, NZ=-1.074, palce=(-102.463, -25.321), wnetrze=-112.725, biegun_p=(-94.631,
              70.749), biegun_l=(180, -73.356), nogi=dict(Tail=(30, 20, 0), TailTip=(-5, 0, 0), LeftUpperLeg=(-14, 0,
              10), RightUpperLeg=(6, 0, -10), LeftLowerLeg=(18, 0, 0), RightLowerLeg=(10, 0, 0)))
# zmiany w pozach pośrednich: łapka przed sięgnięciem i po strzale (nadgarstek bezwzględnie, palce, łokieć),
# odskok łapki przy puszczeniu (przesunięcie nocka), drgnięcie łuku (przesunięcie chwytu, pochylenie)
LUK_V3_PO = dict(cel=(-0.15, 1.35, -1.08), palce=(0.0, -1.0, 0.1), wnetrze=(1.0, 0.0, 0.0), biegun=(0.2, 0.3, -1.0))
LUK_V3_ODSKOK = (-0.12, 0.06, -0.12)
LUK_V3_DRGA = dict(chwyt=(0.0, 0.02, 0.04), alfa=5.0)
LUK_V3_SIEGA = 0.05                 # przy sięgnięciu nock 0,05 bliżej łuku (cięciwa dochodzi do łapy, potem naciąg)
# klatka pośrednia (wejście i powrót), w połowie drogi z pozy gotowości do naciągu: biodra th, tułów ut, łuk zmieszany
# z obu ułożeń (mieszaj); `prawa` w osiach kota patrzącego prosto, jak PRAWA_LUZEM
LUK_V3_OBROT = dict(th=-65.0, ut=(3.0, -28.0, 0.0), glowa=(-11.0, 96.0, -14.0), prawa=(-0.4, -0.4, 0.1), mieszaj=0.5, luk_przes=(0.0, 0.0, 0.0))
# dawne nazwy (testy, plansze): linia strzały
LINIA_X, LINIA_Y = LUK_V3["AX"], LUK_V3["AY"]


def _kier(az, el):
    a, e = math.radians(az), math.radians(el)
    return (math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a))


def _os_luku_v3(alfa, beta):
    """Oś łuku: pionowo, pochylona górą do celu (+Z) o alfa i odchylona górą na zewnątrz (−X) o beta (stopnie)."""
    a, b = math.radians(alfa), math.radians(beta)
    return (-math.cos(a) * math.sin(b), math.cos(a) * math.cos(b), math.sin(a))


def _lico_v3(os_):
    A = KM._n(os_)
    return KM._n(tuple((0.0, 0.0, 1.0)[i] - A[2] * A[i] for i in range(3)))


def _stan_luk_v3(B, **zmiany):
    v = LUK_V3
    d = dict(LowerTorso={"obrot": (0, v["th"], 0)}, UpperTorso=v["ut"], Head=v["glowa"], **v["nogi"])
    d.update(zmiany)
    return _z(B, **d)


def luk_v3(p, pz, drga=False):
    """Lewa łapa z łukiem w postawie v3: PociskLuk na linii strzały (AX, AY)."""
    v = LUK_V3
    alfa = v["alfa"] + (LUK_V3_DRGA["alfa"] if drga else 0.0)
    o = _os_luku_v3(alfa, v["beta"])
    F = _lico_v3(o)
    d = LUK_V3_DRGA["chwyt"] if drga else (0.0, 0.0, 0.0)
    chwyt = (v["AX"] - 0.5 * F[0] + d[0], v["AY"] - 0.5 * F[1] + d[1], v["GZ"] + d[2])
    return KW.luk_w_chwycie(p, pz, chwyt=chwyt, os=o, przod=(0, 0, 1), biegun=_kier(*v["biegun_l"]))


def prawa_na_cieciwie(p, pz, dz=0.0, przes=(0.0, 0.0, 0.0)):
    """Prawa łapka z nockiem (punkt chwytu łapki) na linii strzały w z = NZ + dz (+ przes)."""
    v = LUK_V3
    palce = KM._n(_kier(*v["palce"]))
    nock = (v["AX"] + przes[0], v["AY"] + przes[1], v["NZ"] + dz + przes[2])
    cel = tuple(nock[i] - 0.11 * palce[i] for i in range(3))
    return KW.prawa_lapka(p, pz, cel=cel, palce=palce, wnetrze=_kier(v["wnetrze"], 0.0), biegun=_kier(*v["biegun_p"]),
                          swiat=True)


def luk_obrot(p, pz):
    """Łuk w klatce pośredniej: ułożenie z pozy gotowości obrócone z tułowiem, zmieszane z ułożeniem v3 (mieszaj)
    i przesunięte (luk_przes)."""
    wo, v = LUK_V3_OBROT, LUK_V3
    r = _obrocone(LUK_SPOCZYNEK, wo["th"] + wo["ut"][1] - LUK_GOTOWOSC["biodra"] - LUK_GOTOWOSC["tulow"])
    o3 = _os_luku_v3(v["alfa"], v["beta"])
    F = _lico_v3(o3)
    c3 = (v["AX"] - 0.5 * F[0], v["AY"] - 0.5 * F[1], v["GZ"])
    a = min(1.0, max(0.0, wo["mieszaj"]))
    chwyt = tuple(r["chwyt"][i] * (1 - a) + c3[i] * a + wo["luk_przes"][i] for i in range(3))
    o = KM._n(tuple(KM._n(r["os"])[i] * (1 - a) + o3[i] * a for i in range(3)))
    pr = KM._n(tuple(KM._n(r["przod"])[i] * (1 - a) + (0.0, 0.0, 1.0)[i] * a for i in range(3)))
    return KW.luk_w_chwycie(p, pz, chwyt=chwyt, os=o, przod=pr,
                            biegun=r["biegun"] if a < 0.5 else _kier(*v["biegun_l"]))


def strzal_luk(p, dl=42, nazwa="strzal_luk", czasy=(0, 5, 11, 17, 26, 27, 33, 37, 42)):
    """Strzał z łuku, postawa łucznika v3 (łuk w LEWEJ łapie, KW.luk_w_chwycie): kot obraca się bokiem z łukiem
    (klatka pośrednia), unosi łuk przed pierś (lico do celu), prawa łapa łapie cięciwę za prawym bokiem (czasy[2]),
    naciąga (czasy[3]), przytrzymuje z drżeniem, puszcza (WYPUSZCZENIE w czasy[5]) — odskok łapki i drgnięcie łuku,
    łapka opada, powrót. Krótsza wersja (zwykły atak łukiem): atak_luk."""
    k = p.klip(nazwa, dl, petla=False)
    c = czasy
    B = KW.baza(p, "idle_luk")             # zaczyna się i kończy w spoczynku z łukiem
    # wejście z pozy gotowości: biodra dochodzą do postawy v3, łuk przechodzi do linii strzału (klatka pośrednia:
    # luk_obrot) cały czas przed ciałem — łuk i cięciwa nie przecinają tułowia
    wo = LUK_V3_OBROT
    obrot = _z(B, LowerTorso={"obrot": (0, wo["th"], 0)}, UpperTorso=wo["ut"], Head=wo["glowa"])
    prawa_obrot = _prawa_luzem(cel=wo["prawa"])
    wysuwa = _poza(p, obrot)
    luk_obrot(p, wysuwa)
    KW.prawa_lapka(p, wysuwa, **prawa_obrot)
    unosi = _poza(p, _stan_luk_v3(B))
    luk_v3(p, unosi)
    KW.prawa_lapka(p, unosi, swiat=True, **LUK_V3_PO)
    chwyta = _poza(p, _stan_luk_v3(B, LeftEar=(-6, 0, -4), RightEar=(-6, 0, 4)))
    luk_v3(p, chwyta)
    prawa_na_cieciwie(p, chwyta, dz=LUK_V3_SIEGA)
    naciaga = _poza(p, _stan_luk_v3(B, LeftEar=(-22, 0, -10), RightEar=(-22, 0, 10)))
    luk_v3(p, naciaga)
    prawa_na_cieciwie(p, naciaga)
    puszcza = _poza(p, _stan_luk_v3(B, LeftEar=(8, 0, 4), RightEar=(8, 0, -4), Tail=(40, 20, 0), TailTip=(5, 0, 0)))
    luk_v3(p, puszcza, drga=True)
    prawa_na_cieciwie(p, puszcza, przes=LUK_V3_ODSKOK)
    po = _poza(p, _stan_luk_v3(B, LeftEar=(4, 0, 2), RightEar=(4, 0, -2)))
    luk_v3(p, po)
    KW.prawa_lapka(p, po, swiat=True, **LUK_V3_PO)
    cofa = _poza(p, _stan_luk_v3(B))
    luk_v3(p, cofa)
    KW.prawa_lapka(p, cofa, swiat=True, **LUK_V3_PO)
    wraca = _poza(p, obrot)
    luk_obrot(p, wraca)
    KW.prawa_lapka(p, wraca, **prawa_obrot)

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
# wchodził w tułów (koszulka do 0,45 studa). Upadek z łukiem: własna droga lewej łapy (_luk_w_upadku).
WARIANTY_LUKU = ("wiwat", "unik", "trafienie", "upadek", "uderzenie_z_gory", "skupienie")
# Karol 19.12.2026 (poprawki modeli starych broni, kontrola klatek 18.12): w radości, uniku i trafieniu z łukiem lewa
# łapa trzyma łuk CAŁY CZAS jak w spoczynku z łukiem (idle_luk) — dawniej w 2–4 klatki przechodziła do ułożenia
# LUK_WARIANTOW i po drodze łuk wchodził w tułów (trafienie_luk do −0,22 studa, unik_luk −0,17), a ogon (pozy Kota-Maga
# bez odchylenia z OGON_LUK) wchodził w łuk i w lewe przedramię (golas −0,13, goblin −0,08). W tych klipach ogon
# dostaje odchylenie spoczynku z łukiem (OGON_LUK, obrót „ry” kości Tail) dodane do każdej pozy.
# Karol 22.12.2026 (zadanie: drobne poprawki Gór): to samo w umiejętnościach uderzenie_z_gory i skupienie — łuk wchodził
# w nich w zbroję do 0,36 i w tułów do 0,17 (bron_w_zbroi.py, każdy łuk), teraz tak czysto jak w spoczynku (ciało co najmniej 0,10 od łuku).
WARIANTY_LUK_JAK_SPOCZYNEK = ("wiwat", "unik", "trafienie", "uderzenie_z_gory", "skupienie")
OGON_WARIANTOW_RY = OGON_LUK["Tail"][1]


# Upadek z łukiem (25.12.2026, D-345): leżący kot miał łuk do 0,6 studa w ziemi i do 0,3 w tułowiu. Teraz łapa trzyma łuk
# jak w spoczynku (z lekkim odsunięciem, gdy głowa kiwa się na bok), a gdy kot przewraca się na lewy bok, wynosi go
# przed pierś i łuk leży na ziemi przed kotem. Ułożenia w układzie tułowia (UpperTorso): środek chwytu łuku, oś, lico
# (chwyt RODZAJU, jak LUK_SPOCZYNEK); 0 = spoczynek z łukiem, 1 — łuk odsunięty od głowy, 2 — w połowie przewrotu, 3 — leży;
# UPADEK_LUK_DROGA = (klatka, ułożenie), między klatkami liniowo. Dobrane przeszukaniem (głowa, tułów, zbroja, ziemia,
# prosty nadgarstek) i sprawdzone na 30 łukach: luki_trzymanie.py, klip upadek_luk.
UPADEK_LUK = (dict(chwyt=(1.33, 0.559, 0.52), os=(0.568, 0.758, -0.322), przod=(0.701, -0.65, -0.293), biegun=(1.2, -0.8, -1.3)),
              dict(chwyt=(1.018, 0.623, 0.618), os=(0.289, 0.802, -0.522), przod=(0.301, -0.594, -0.746), biegun=(0.0, -1.0, -0.5)),
              dict(chwyt=(0.64, 0.69, 0.77), os=(0.14, 0.964, -0.219), przod=(0.965, -0.132, -0.226), biegun=(0.0, -1.0, -0.5)))
UPADEK_LUK_OBROT = (2, 17)             # klatki, między którymi tułów wraca z obrotu gotowości (LUK_GOTOWOSC) do pozy upadku
UPADEK_LUK_DROGA = ((0, 0.0), (2, 0.0), (10, 1.0), (24, 1.0), (26, 1.32), (27, 1.4), (30, 2.0), (31, 2.4), (32, 3.0), (60, 3.0))


def _luk_w_upadku(p, k):
    """Lewa łapa z łukiem w każdej klatce klipu upadku k: ułożenie łuku względem tułowia z UPADEK_LUK (UPADEK_LUK_DROGA)."""
    W = KM._fk(p, KM._poza_klatki(p, next(q for q in p.klipy if q.nazwa == "idle_luk"), 0))
    (R, t), L = W["UpperTorso"], LUK_SPOCZYNEK
    do_tulowia = lambda v: KM.razy_wektor(KM._tr(R), v)                                                      # noqa: E731
    ulozenia = (dict(chwyt=do_tulowia(tuple(L["chwyt"][i] - t[i] for i in range(3))), os=KM._n(do_tulowia(L["os"])),
                     przod=KM._n(do_tulowia(L["przod"])), biegun=do_tulowia(L["biegun"])),) + UPADEK_LUK
    poprz, obrot = {}, {}
    for f in range(k.dlugosc + 1):
        (f0, s0), (f1, s1) = next((a, b) for a, b in zip(UPADEK_LUK_DROGA, UPADEK_LUK_DROGA[1:]) if f <= b[0])
        s = s0 + (s1 - s0) * (f - f0) / float(f1 - f0)
        i = min(int(s), len(ulozenia) - 2)
        pz = KM._poza_klatki(p, k, f)
        u = min(1.0, max(0.0, (f - UPADEK_LUK_OBROT[0]) / float(UPADEK_LUK_OBROT[1] - UPADEK_LUK_OBROT[0])))
        pz = _z_gotowoscia(pz, 1.0 - u * u * (3 - 2 * u))
        for n in ("LowerTorso", "UpperTorso", "Head"):
            obrot[f, n] = tuple(round(v, 3) for v in pz[n]["obrot"])
        R, t = KM._fk(p, pz)["UpperTorso"]
        m = {q: KM.razy_wektor(R, tuple(a + (b - a) * (s - i) for a, b in zip(ulozenia[i][q], ulozenia[i + 1][q])))
             for q in ("chwyt", "os", "przod", "biegun")}
        KW.luk_w_chwycie(p, pz, **dict(m, chwyt=tuple(m["chwyt"][j] + t[j] for j in range(3))))
        for n in LEWA_LAPA:
            poprz[n] = KM._ciaglosc(pz[n]["obrot"], poprz.get(n))
            k.klucz(f, n, obrot=tuple(round(v, 3) for v in poprz[n]), wyg="liniowo")
    for (f, n), v in obrot.items():
        k.klucz(f, n, obrot=v, wyg="liniowo")


# Uderzenie z góry z łukiem (25.12.2026): w pozie gotowości lewy bark jest z przodu, więc przy pochyleniu tułowia łapa sztywno
# niesiona przez tułów wbijała dół długich łuków w ziemię (do 0,18). Łuk przechyla się o połowę tego, co tułów, a chwyt nie
# schodzi poniżej LUK_NAJNIZEJ (połowa najdłuższego łuku): łapa unosi się w barku, wyprostowana tak samo.
LUK_NAJNIZEJ = 1.27


def _luk_nad_ziemia(p, k):
    """Lewa łapa w każdej klatce klipu k: chwyt łuku tam, gdzie niesie go tułów (nie niżej niż LUK_NAJNIZEJ), oś i lico w połowie
    między spoczynkiem a tym, co daje tułów."""
    poprz, g = {}, KW.chwyt_luku_w_dloni(p)
    pol = lambda a, b: KM._n(tuple(u + v for u, v in zip(KM._n(a), KM._n(b))))                               # noqa: E731
    for f in range(k.dlugosc + 1):
        pz = KM._poza_klatki(p, k, f)
        W = KM._fk(p, pz)
        (R, t), bark = W["LeftHand"], W["LeftUpperArm"][1]
        x, y, z = (t[i] + KM.razy_wektor(R, g)[i] - bark[i] for i in range(3))
        os_, lico, _nadgarstek = KW.os_luku(p, k, f)
        d = y + bark[1] - LUK_NAJNIZEJ
        wys = LUK_NAJNIZEJ + 0.5 * (d + math.sqrt(d * d + 0.003))
        s = math.sqrt(max(0.0, x * x + y * y + z * z - (wys - bark[1]) ** 2) / (x * x + z * z))
        KW.luk_w_chwycie(p, pz, **dict(LUK_SPOCZYNEK, os=pol(os_, LUK_SPOCZYNEK["os"]), przod=pol(lico, LUK_SPOCZYNEK["przod"]),
                                       chwyt=(bark[0] + s * x, wys, bark[2] + s * z)))
        for n in LEWA_LAPA:
            poprz[n] = KM._ciaglosc(pz[n]["obrot"], poprz.get(n))
            k.klucz(f, n, obrot=tuple(round(v, 3) for v in poprz[n]), wyg="liniowo")


def _z_ogon_luku(baza, **zmiany):
    """KM._z w wariantach WARIANTY_LUK_JAK_SPOCZYNEK: ogon z odchyleniem spoczynku z łukiem (OGON_WARIANTOW_RY)."""
    d = dict(baza)
    if "Tail" in zmiany:
        t = zmiany["Tail"]
        zmiany = dict(zmiany, Tail=(t[0], t[1] + OGON_WARIANTOW_RY, t[2]))
    d.update(_z_gotowoscia(zmiany))
    return d


def _warianty_z_lukiem(p):
    # podmieniamy nazwy w TEJ kopii modułu (globals), nie w swiat.postacie.kot_zwiadowca: aktorzy.py wczytuje moduł pod inną
    # nazwą i do 22.12.2026 uderzenie_z_gory_luk i skupienie_luk szły do gry z łapką bez łuku (Karol 22.12, zadanie: poprawki Gór)
    ja = globals()
    stary_baza, stary_koniec, stary_lapka_km, stary_lapka = KM._baza, KM._koniec, KM._lapka, ja["_lapka"]
    stary_z, stary_z_ja = KM._z, ja["_z"]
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

    def baza_upadku(q):
        return _z_gotowoscia(B_mieszana, -1.0)        # tułów prosto; obrót gotowości dodaje i wygasza _luk_w_upadku

    def koniec_upadku(q, B):
        return _poza(q, _z_gotowoscia(B_idle, -1.0))

    def baza_spoczynku(q):
        return dict(B_idle)

    def lapka_jak_w_spoczynku(q, pz, *a, **kw):
        return None                                   # lewa łapa z łukiem zostaje jak w idle_luk (B_idle)
    funkcje = {"wiwat": KM.wiwat, "unik": KM.unik, "trafienie": KM.trafienie, "upadek": KM.upadek,
               "uderzenie_z_gory": uderzenie_z_gory, "skupienie": skupienie}
    for nazwa in WARIANTY_LUKU:
        stary = next(k for k in p.klipy if k.nazwa == nazwa)
        stary.nazwa = nazwa + "__zwykly"
        jak_spoczynek = nazwa in WARIANTY_LUK_JAK_SPOCZYNEK
        KM._baza, KM._koniec = (baza_spoczynku if jak_spoczynek else baza_luku), koniec_luku
        KM._lapka = ja["_lapka"] = lapka_jak_w_spoczynku if jak_spoczynek else lapka_z_lukiem
        if jak_spoczynek:
            KM._z = ja["_z"] = _z_ogon_luku
        elif nazwa == "upadek":
            KM._baza, KM._koniec = baza_upadku, koniec_upadku
        KW._ODCHYL[0] = KW.ODCHYL_WSPOLNYCH if nazwa in ("wiwat", "unik", "trafienie", "upadek") else (0.0, 0.0, 0.0)
        try:
            funkcje[nazwa](p)
        finally:
            KM._baza, KM._koniec, KM._lapka, ja["_lapka"] = stary_baza, stary_koniec, stary_lapka_km, stary_lapka
            KM._z, ja["_z"] = stary_z, stary_z_ja
            KW._ODCHYL[0] = (0.0, 0.0, 0.0)
        nowy = next(k for k in p.klipy if k.nazwa == nazwa)
        if nazwa == "upadek":
            _luk_w_upadku(p, nowy)
        elif nazwa == "uderzenie_z_gory":
            _luk_nad_ziemia(p, nowy)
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
