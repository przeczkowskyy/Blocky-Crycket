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

    python -B swiat/postacie/kot_zwiadowca.py --kontrola [--rasy czlowiek,elf]
"""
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
CHWILE = {"atak": 8, "uderzenie_z_gory": 22, "strzal": 27, "skupienie": 14, "trafienie": 4}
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


def strzal(p, dl=42):
    """Strzał z procy: kot staje bokiem (biodra +34°, tułów +8°, głowa z powrotem do celu), proca przed prawym barkiem
    wyciągnięta do celu i pochylona ku niemu (widełki przed pyszczkiem, bokiem — obrót widełek koło policzka wchodził
    w głowę), lewa łapa naciąga przy lewym barku."""
    k = p.klip("strzal", dl, petla=False)
    B = KM._baza(p)
    bokiem = dict(LowerTorso={"obrot": (0, 34, 0)}, UpperTorso=(0, 8, 0), Head=(-4, -40, 0), Tail=(30, -20, 0),
                  TailTip=(20, 0, 0), LeftUpperLeg=(-10, 0, 8), RightUpperLeg=(-10, 0, -8), LeftLowerLeg=(16, 0, 0),
                  RightLowerLeg=(16, 0, 0))
    celuje = _poza(p, _z(B, LeftEar=(-6, 0, -4), RightEar=(-6, 0, 4), **bokiem))
    _kostur(p, celuje, cel=(0.0, -0.15, 0.6), os=(0, 1, 0.55))
    _lapka(p, celuje, cel=(-0.2, -0.28, 0.5), palce=(-0.3, 0, 1), wnetrze=(-1, 0, 0))
    naciaga = _poza(p, _z(B, LeftEar=(-22, 0, -10), RightEar=(-22, 0, 10),
                          **dict(bokiem, UpperTorso=(-4, 12, 0), Tail=(40, -20, 0))))
    _kostur(p, naciaga, cel=(0.0, -0.15, 0.6), os=(0, 1, 0.58))
    _lapka(p, naciaga, cel=(0.1, -0.25, 0.15), palce=(-0.3, 0, 1), wnetrze=(-1, 0, 0))
    puszcza = _poza(p, _z(B, LeftEar=(8, 0, 4), RightEar=(8, 0, -4),
                          **dict(bokiem, UpperTorso=(-6, 12, 0), Tail=(50, -20, 0), TailTip=(30, 0, 0))))
    _kostur(p, puszcza, cel=(0.0, -0.1, 0.58), os=(0, 1, 0.4))
    _lapka(p, puszcza, cel=(0.42, -0.15, -0.1), palce=(1, 0.3, -0.3), wnetrze=(0, 0, -1))
    po = _poza(p, _z(B, LeftEar=(4, 0, 2), RightEar=(4, 0, -2), **dict(bokiem, UpperTorso=(-2, 10, 0))))
    _kostur(p, po, cel=(-0.05, -0.15, 0.6), os=(0, 1, 0.5))
    _lapka(p, po, cel=(0.35, -0.3, 0.0), palce=(0.6, -0.6, 0), wnetrze=(0, 0, -1))

    def zycie(f):
        w = KM._okno(f, 16, 26, 2)
        return {"RightHand": (2.5 * w * KM._fala(f, 3), 0, 0), "LeftHand": (0, 0, 3 * w * KM._fala(f, 3, 0.3)),
                "UpperTorso": (0, 0, 1.2 * w * KM._fala(f, 4)), "TailTip": (0, 12 * KM._fala(f, 21), 0)}
    # wejście i wyjście: proca najpierw wysunięta przed prawy bark (nie przechodzi koło policzka)
    wysuw = _poza(p, _z(B, UpperTorso=(2, 4, 0)))
    _kostur(p, wysuw, cel=(-0.35, -0.28, 0.52), os=(-0.1, 0.8, 0.6))
    cofa = _poza(p, _z(B, UpperTorso=(2, 4, 0)))
    _kostur(p, cofa, cel=(-0.35, -0.28, 0.52), os=(-0.1, 0.8, 0.6))
    KM._sekwencja(k, (0, 4, 10, 16, 26, 27, 33, 37, dl),
                  (KM._koniec(p, B), wysuw, celuje, naciaga, naciaga, puszcza, po, cofa, KM._koniec(p, B)),
                  wyg={4: "liniowo"}, zycie=zycie)
    return k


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


def klipy(p):
    KW.spoczynek_i_chod(p, poza_bazowa)
    KW.wspolne(p)
    atak(p)
    uderzenie_z_gory(p)
    strzal(p)
    skupienie(p)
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
