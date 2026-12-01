# -*- coding: utf-8 -*-
"""KOT-WOJOWNIK W WALCE — aktor walki klasy Wojownik na szkielecie Kota-Maga (D-207, etap 2 wariant A, 1.12.2026).
Status: propozycja. Wspólne zasady i kontrola: swiat/postacie/kot_walka.py.

Broń: kij z kamieniem (broń startowa Wojownika w proporcjach kota, jak w świecie) w prawej łapie, na zaczepie
kostura. Tarczy nie ma (kot w świecie jej nie nosi) — blok to parada kijem (odtwarzacz bez punktu Tarcza pokazuje
paradę bronią). Klipy (klucz w każdej klatce; kl./s 30):
  idle            spoczynek 2 s: lekki przysiad, kij uniesiony skosem przed sobą, lewa łapa w gardzie, oddech
  chod            chód 0,67 s: kroki Kota-Maga, kij jak w spoczynku
  atak            cięcie 0,8 s: zamach za prawy bark, skośne cięcie z wypadem, TRAFIENIE kl. 10
  ciecie          umiejętność „Cięcie” 1 s: skręt i zamach w bok, poziome cięcie przed sobą z krokiem, TRAFIENIE kl. 15
  miazdzacy_cios  „Miażdżący cios” 1,47 s: przysiad, wyskok z kijem nad barkiem, uderzenie z góry przy lądowaniu
                  (TRAFIENIE kl. 24), przytrzymanie
  kamienna_skora  „Kamienna skóra” 1,2 s: uniesienie łapy i kija, TUPNIĘCIE w kl. 14, okrzyk z kijem w górze
  blok            parada 0,8 s: kij poziomo przed głową, CIOS W KIJ kl. 9 z odepchnięciem w tył
  wiwat, unik, trafienie, upadek — klipy Kota-Maga na tej postaci (kij wypada z łapy w upadku)

    python -B swiat/postacie/kot_wojownik.py --kontrola
"""
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))

from swiat.postacie import kot_walka as KW  # noqa: E402

KM = KW.KM
ID = "kot_wojownik"
NAZWA = "Kot-Wojownik (walka)"
KLASA = "wojownik"
# chwile trafienia (klatki): cios w cel, tupnięcie, cios w kij przy bloku, szarpnięcie przy trafieniu
CHWILE = {"atak": 10, "ciecie": 15, "miazdzacy_cios": 24, "kamienna_skora": 14, "blok": 9, "trafienie": 4}
P, G, D = KW.PRZOD, KW.GORA, KW.DOL
_z, _poza, _kostur, _lapka = KM._z, KM._poza, KM._kostur, KM._lapka

# kij w spoczynku: nadgarstek przed prawym biodrem, kij skosem w górę, do przodu i na zewnątrz
KIJ_BAZA = dict(cel=(-0.48, -0.4, 0.26), os=(-0.25, 1, 0.55))
LAPKA_GARDA = dict(cel=(0.4, -0.36, 0.36), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))


def poza_bazowa(p, nogi_proste=False):
    nogi = {} if nogi_proste else dict(LeftUpperLeg=(-8, 0, 4), RightUpperLeg=(-8, 0, -4), LeftLowerLeg=(14, 0, 0),
                                       RightLowerLeg=(14, 0, 0))
    pz = _poza(p, dict(UpperTorso=(4, 0, 0), Head=(-3, 0, 0), Tail=(20, 0, 0), TailTip=(15, 0, 0), **nogi))
    _kostur(p, pz, **KIJ_BAZA)
    _lapka(p, pz, **LAPKA_GARDA)
    return pz


def atak(p, dl=24):
    k = p.klip("atak", dl, petla=False)
    B = KM._baza(p)
    zamach = _poza(p, _z(B, LowerTorso={"obrot": (0, -14, 0)}, UpperTorso=(-6, -16, 0), Head=(-4, 12, 0),
                         Tail=(30, -10, 0), TailTip=(20, 0, 0), LeftEar=(-10, 0, -8), RightEar=(-10, 0, 8),
                         LeftUpperLeg=(-10, 0, 0), LeftLowerLeg=(16, 0, 0)))
    _kostur(p, zamach, cel=(-0.6, 0.12, -0.12), os=(-0.3, 0.75, -0.6))
    _lapka(p, zamach, cel=(0.4, -0.3, 0.4), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))
    cios = _poza(p, _z(B, LowerTorso={"obrot": (3, 14, 0), "przes": (0, 0, 0.2)}, UpperTorso=(8, 16, 0),
                       Head=(-6, -10, 0), Tail=(-6, 10, 0), TailTip=(-4, 0, 0), LeftEar=(6, 0, 4), RightEar=(6, 0, -4),
                       RightUpperLeg=(-14, 0, 0), RightLowerLeg=(18, 0, 0), LeftUpperLeg=(8, 0, 0)))
    _kostur(p, cios, cel=(-0.3, -0.2, 0.55), os=(0.15, 0.2, 1), przod=D)
    _lapka(p, cios, cel=(0.42, -0.4, -0.15), palce=(0.3, -1, -0.4), wnetrze=(-1, 0, 0))
    dobicie = _poza(p, KM._bez_stop(cios, LowerTorso={"obrot": (4, 16, 0), "przes": (0, 0, 0.22)},
                                    UpperTorso=(10, 18, 0)))
    _kostur(p, dobicie, cel=(-0.22, -0.35, 0.5), os=(0.4, -0.25, 1), przod=D)
    wraca = _poza(p, _z(B, UpperTorso=(5, 4, 0)))
    _kostur(p, wraca, cel=(-0.5, -0.38, 0.3), os=(-0.3, 1, 0.5))

    def zycie(f):
        return {"TailTip": (0, 10 * KM._fala(f, 24), 0)}
    KM._sekwencja(k, (0, 6, 10, 14, 19, dl), (KM._koniec(p, B), zamach, cios, dobicie, wraca, KM._koniec(p, B)),
                  wyg={1: "liniowo"}, zycie=zycie)
    return k


def ciecie(p, dl=30):
    k = p.klip("ciecie", dl, petla=False)
    B = KM._baza(p)
    zamach = _poza(p, _z(B, LowerTorso={"obrot": (0, -20, 0)}, UpperTorso=(2, -22, 0), Head=(-2, 18, 0),
                         Tail=(24, -14, 0), TailTip=(16, 0, 0), LeftEar=(-12, 0, -8), RightEar=(-12, 0, 8),
                         LeftUpperLeg=(-12, 0, 4), RightUpperLeg=(-12, 0, -4), LeftLowerLeg=(22, 0, 0),
                         RightLowerLeg=(22, 0, 0)))
    _kostur(p, zamach, cel=(-0.6, -0.12, -0.18), os=(-0.6, 0.35, -0.75), przod=G)
    _lapka(p, zamach, cel=(0.45, -0.3, 0.35), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))
    # kij przechodzi łukiem z prawej strony (z tyłu → w bok → przed siebie), nie nad głową
    bok = _poza(p, _z(B, LowerTorso={"obrot": (0, -4, 0), "przes": (0, 0, 0.1)}, UpperTorso=(4, -2, 0),
                      Head=(-4, 2, 0), Tail=(10, 0, 0), TailTip=(6, 0, 0), RightUpperLeg=(-10, 0, 0),
                      RightLowerLeg=(14, 0, 0)))
    _kostur(p, bok, cel=(-0.55, -0.25, 0.3), os=(-0.75, 0.15, 0.65), przod=G)
    cios =_poza(p, _z(B, LowerTorso={"obrot": (2, 18, 0), "przes": (0, 0, 0.25)}, UpperTorso=(6, 20, 0),
                       Head=(-4, -14, 0), Tail=(-8, 14, 0), TailTip=(-4, 0, 0), LeftEar=(4, 0, 4), RightEar=(4, 0, -4),
                       RightUpperLeg=(-16, 0, 0), RightLowerLeg=(20, 0, 0), LeftUpperLeg=(10, 0, 0)))
    _kostur(p, cios, cel=(-0.15, -0.32, 0.58), os=(0.85, 0.0, 0.55), przod=G)
    _lapka(p, cios, cel=(0.45, -0.35, -0.2), palce=(0.3, -1, -0.3), wnetrze=(-1, 0, 0))
    dobicie = _poza(p, KM._bez_stop(cios, LowerTorso={"obrot": (2, 24, 0), "przes": (0, 0, 0.28)},
                                    UpperTorso=(8, 26, 0)))
    _kostur(p, dobicie, cel=(-0.05, -0.42, 0.5), os=(0.95, -0.12, 0.25), przod=G)
    # powrót dołem: kij opada przed kotem i wraca z prawej strony (nie przez głowę)
    opada = _poza(p, _z(B, LowerTorso={"obrot": (2, 10, 0), "przes": (0, 0, 0.2)}, UpperTorso=(8, 10, 0),
                        Head=(-4, -6, 0), RightUpperLeg=(-10, 0, 0), RightLowerLeg=(14, 0, 0)))
    _kostur(p, opada, cel=(-0.3, -0.35, 0.5), os=(0.2, -0.35, 1), przod=G)
    wraca = _poza(p, _z(B, UpperTorso=(5, 6, 0)))
    _kostur(p, wraca, cel=(-0.5, -0.38, 0.3), os=(-0.3, 1, 0.5))

    def zycie(f):
        return {"TailTip": (0, 12 * KM._fala(f, 30), 0)}
    KM._sekwencja(k, (0, 8, 12, 15, 19, 22, 26, dl),
                  (KM._koniec(p, B), zamach, bok, cios, dobicie, opada, wraca, KM._koniec(p, B)),
                  wyg={1: "liniowo", 2: "liniowo"}, zycie=zycie)
    return k


def miazdzacy_cios(p, dl=44):
    k = p.klip("miazdzacy_cios", dl, petla=False)
    B = KM._baza(p)
    przysiad = _poza(p, _z(B, UpperTorso=(10, -10, 0), Head=(6, 8, 0), Tail=(-6, 0, 0), TailTip=(8, 0, 0),
                           LeftEar=(-16, 0, -8), RightEar=(-16, 0, 8), LeftUpperLeg=(-18, 0, 0),
                           RightUpperLeg=(-18, 0, 0), LeftLowerLeg=(36, 0, 0), RightLowerLeg=(36, 0, 0)))
    _kostur(p, przysiad, cel=(-0.6, 0.15, -0.05), os=(-0.15, 0.9, -0.45))
    _lapka(p, przysiad, cel=(0.42, -0.35, 0.3), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))
    wyskok = _poza(p, _z(B, LowerTorso={"obrot": (-6, -6, 0), "przes": (0, 0.65, 0.25)}, UpperTorso=(-10, -8, 0),
                         Head=(-6, 6, 0), Tail=(50, 0, 0), TailTip=(30, 0, 0), LeftEar=(8, 0, 6), RightEar=(8, 0, -6),
                         LeftUpperLeg=(-30, 0, 6), RightUpperLeg=(-30, 0, -6), LeftLowerLeg=(50, 0, 0),
                         RightLowerLeg=(50, 0, 0), LeftFoot=(14, 0, 0), RightFoot=(14, 0, 0)), ziemia=False)
    _kostur(p, wyskok, cel=(-0.62, 0.15, -0.12), os=(-0.1, 0.72, -0.75))
    _lapka(p, wyskok, cel=(0.6, 0.05, 0.1), palce=(1, 0.3, 0.2), wnetrze=(0, 0, 1))
    # kij przechodzi nad prawym barkiem, łapa daleko na zewnątrz (nie nad głową)
    nad_barkiem = _poza(p, KM._bez_stop(wyskok, LowerTorso={"obrot": (4, 0, 0), "przes": (0, 0.45, 0.3)},
                                        UpperTorso=(4, -4, 0)), ziemia=False)
    _kostur(p, nad_barkiem, cel=(-0.62, 0.1, 0.18), os=(-0.3, 0.85, 0.45))
    uderza = _poza(p, _z(B, LowerTorso={"obrot": (14, 4, 0), "przes": (0, 0, 0.35)}, UpperTorso=(20, 6, 0),
                         Head=(-16, 0, 0), Tail=(30, 0, 0), TailTip=(-10, 0, 0), LeftEar=(-20, 0, -10),
                         RightEar=(-20, 0, 10), RightUpperLeg=(-28, 0, 0), RightLowerLeg=(44, 0, 0),
                         LeftUpperLeg=(-12, 0, 0), LeftLowerLeg=(30, 0, 0)))
    _kostur(p, uderza, cel=(-0.35, -0.45, 0.5), os=(0.05, -0.25, 1), przod=D)
    _lapka(p, uderza, cel=(0.42, -0.4, 0.1), palce=(0.3, -1, 0), wnetrze=(-1, 0, 0))
    trzyma = _poza(p, KM._bez_stop(uderza, LowerTorso={"obrot": (16, 4, 0), "przes": (0, 0, 0.36)},
                                   UpperTorso=(22, 6, 0)))
    wraca = _poza(p, _z(B, UpperTorso=(6, 2, 0), Tail=(14, 0, 0)))
    _kostur(p, wraca, cel=(-0.52, -0.38, 0.3), os=(-0.32, 1, 0.5))

    def zycie(f):
        w = KM._okno(f, 24, 32, 2)
        return {"TailTip": (0, 14 * KM._fala(f, 22), 0), "UpperTorso": (2.0 * w * KM._fala(f, 4), 0, 0)}
    KM._sekwencja(k, (0, 8, 16, 20, 24, 30, 38, dl),
                  (KM._koniec(p, B), przysiad, wyskok, nad_barkiem, uderza, trzyma, wraca, KM._koniec(p, B)),
                  wyg={3: "liniowo"}, zycie=zycie)
    return k


def kamienna_skora(p, dl=36):
    k = p.klip("kamienna_skora", dl, petla=False)
    B = KM._baza(p)
    unosi = _poza(p, _z(B, UpperTorso=(-8, 0, 0), Head=(-10, 0, 0), Tail=(40, 0, 0), TailTip=(20, 0, 0),
                        LeftEar=(10, 0, 4), RightEar=(10, 0, -4), RightUpperLeg=(-35, 0, -4),
                        RightLowerLeg=(50, 0, 0)))
    _kostur(p, unosi, cel=(-0.58, 0.15, 0.1), os=(-0.12, 1, 0.15))
    _lapka(p, unosi, cel=(0.58, 0.15, 0.1), palce=(1, 0.6, 0.2), wnetrze=(0, 0, 1))
    tupie = _poza(p, _z(B, UpperTorso=(12, 0, 0), Head=(2, 0, 0), Tail=(10, 0, 0), TailTip=(30, 0, 0),
                        LeftEar=(-14, 0, -6), RightEar=(-14, 0, 6), LeftUpperLeg=(-16, 0, 8),
                        RightUpperLeg=(-16, 0, -8), LeftLowerLeg=(30, 0, 0), RightLowerLeg=(30, 0, 0)))
    _kostur(p, tupie, cel=(-0.58, 0.1, 0.12), os=(-0.15, 1, 0.2))
    _lapka(p, tupie, cel=(0.55, -0.25, 0.25), palce=(0.3, -1, 0.3), wnetrze=(-1, 0, 0))
    okrzyk = _poza(p, KM._bez_stop(tupie, UpperTorso=(-6, 0, 0), Head=(-14, 0, 0), Tail=(36, 0, 0),
                                   LeftEar=(12, 0, 4), RightEar=(12, 0, -4)))
    _kostur(p, okrzyk, cel=(-0.58, 0.18, 0.1), os=(-0.12, 1, 0.12))
    _lapka(p, okrzyk, cel=(0.58, 0.15, 0.1), palce=(1, 0.6, 0.2), wnetrze=(0, 0, 1))

    def zycie(f):
        w = KM._okno(f, 15, 30, 2)
        return {"TailTip": (0, 16 * KM._fala(f, 18), 0), "RightHand": (3 * w * KM._fala(f, 4), 0, 0),
                "UpperTorso": (0, 0, 1.5 * w * KM._fala(f, 3))}
    KM._sekwencja(k, (0, 8, 14, 20, 30, dl), (KM._koniec(p, B), unosi, tupie, okrzyk, okrzyk, KM._koniec(p, B)),
                  wyg={1: "liniowo"}, zycie=zycie)
    return k


def blok(p, dl=24):
    k = p.klip("blok", dl, petla=False)
    B = KM._baza(p)
    # kij skosem w górę i w lewo, daleko przed pyszczkiem (kamień ma 0,9 studa grubości)
    garda = _poza(p, _z(B, UpperTorso=(-4, 0, 0), Head=(-4, 0, 0), Tail=(10, 0, 0), LeftEar=(-24, 0, -10),
                        RightEar=(-24, 0, 10), LeftUpperLeg=(-12, 0, 4), RightUpperLeg=(-12, 0, -4),
                        LeftLowerLeg=(22, 0, 0), RightLowerLeg=(22, 0, 0)))
    _kostur(p, garda, cel=(-0.3, -0.05, 0.56), os=(0.6, 0.35, 0.72), przod=P)
    _lapka(p, garda, cel=(0.42, -0.35, 0.3), palce=(0, -0.3, 1), wnetrze=(-0.5, 1, 0))
    cios = _poza(p, KM._bez_stop(garda, LowerTorso={"obrot": (-4, 0, 0), "przes": (0, 0, -0.28)},
                                 UpperTorso=(-12, 0, 0), Head=(-8, 0, 0), Tail=(30, 0, 0)))
    _kostur(p, cios, cel=(-0.32, 0.0, 0.5), os=(0.6, 0.4, 0.7), przod=P)
    trzyma = _poza(p, KM._bez_stop(garda, LowerTorso={"obrot": (0, 0, 0), "przes": (0, 0, -0.22)}))
    _kostur(p, trzyma, cel=(-0.3, -0.05, 0.55), os=(0.6, 0.35, 0.72), przod=P)
    # wejście i wyjście z gardy kijem skierowanym przed siebie (obrót kija przed kotem, nie przez głowę)
    wysuw = _poza(p, _z(B, UpperTorso=(0, 0, 0), Head=(-4, 0, 0)))
    _kostur(p, wysuw, cel=(-0.35, -0.25, 0.55), os=(0.15, 0.4, 1), przod=G)
    powrot = _poza(p, _z(B, LowerTorso={"obrot": (0, 0, 0), "przes": (0, 0, -0.1)}, UpperTorso=(2, 0, 0)))
    _kostur(p, powrot, cel=(-0.4, -0.32, 0.5), os=(0.0, 0.2, 1), przod=G)

    def zycie(f):
        w = KM._okno(f, 9, 15, 2)
        return {"RightHand": (4 * w * KM._fala(f, 3), 0, 0), "TailTip": (0, 10 * KM._fala(f, 24), 0)}
    KM._sekwencja(k, (0, 3, 6, 9, 15, 19, dl),
                  (KM._koniec(p, B), wysuw, garda, cios, trzyma, powrot, KM._koniec(p, B)),
                  wyg={1: "liniowo", 2: "liniowo"}, zycie=zycie)
    return k


def klipy(p):
    KW.spoczynek_i_chod(p, poza_bazowa)
    KW.wspolne(p)
    atak(p)
    ciecie(p)
    miazdzacy_cios(p)
    kamienna_skora(p)
    blok(p)
    return p


_ODN = []


def odniesienie():
    """Postać odniesienia (gołe ciało + kij) z klipami — liczona raz na proces."""
    if not _ODN:
        _ODN.append(klipy(KW.odniesienie(ID + "_odniesienie", NAZWA + " — odniesienie klipów", KLASA)))
    return _ODN[0]


def zbuduj():
    """[szablon walki: Koci Rycerz (strój Pawła) z kijem i klipami walki]."""
    return [KW.szablon(KLASA, odniesienie(), ID, NAZWA)]


if __name__ == "__main__":
    KW.glowna(sys.modules[__name__])
