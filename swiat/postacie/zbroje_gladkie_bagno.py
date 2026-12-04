# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zwykłe i epickie zestawy Bagna (od 4.12.2026). Status: propozycja.

Polecenie Pawła z 4.12.2026: „robimy te modele, których jeszcze nie ma w grze, a Karol ich nie robi, jeśli chodzi
o zbroje”. Ikony: assets/refs/paczka_karol_sety_2026-12-02/bagno_1_wojownik.jpg, bagno_2_zwiadowca.jpg,
bagno_3_mag.jpg (4 zestawy na klasę: trzy zwykłe i epicki). Bryły z szablonów (zbroje_gladkie_szablony.py); tu tylko
palety, parametry i ozdoby z ikon. Zwykłe zestawy nie mają efektów ani części świecących.

Pierwsza sztuka do oceny człowieka (skill modele-z-ikon: „najpierw jedna sztuka, potem seria”): Rycerz Muchomor.

Zasady kota (swiat/postacie/EKWIPUNEK.md): twarz zawsze odsłonięta, uszy w osłonach, rękawice tylko na dłoń, buty
do kolana, przy pasie małe rzeczy z boku.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko <zestaw>
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ

loft, stozek, kula, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.obie

KAMERA = {"helm": (0.7, 0.22, 1.0), "klata": (0.45, 0.25, 1.0), "rekawice": (0.5, 0.3, 1.0),
          "pas": (0.3, 0.15, 1.0), "buty": (0.6, 0.35, 1.0)}
HELM_KW = dict(ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",), przechodzi=SZ.TWARZ_PRZECHODZI)
RX, BX = SZ.RX, SZ.BX


def _s(kosc, budzet, para=None):
    d = {"kosc": kosc, "budzet": budzet}
    if para:
        d["para"] = para
    return d


class Zestaw:
    """Zestaw zwykły albo epicki: bez efektów i części świecących."""

    def __init__(self, id_, nazwa, klasa, arkusz, paleta, rzadkosc="zwykly", bron=None, tarcza=None, uszy="a"):
        self.id, self.nazwa, self.klasa, self.arkusz, self.paleta = id_, nazwa, klasa, arkusz, paleta
        self.rzadkosc, self.bron, self.tarcza = rzadkosc, bron, tarcza
        self.uszy = {"kolor": paleta[uszy], "srodek": paleta["u"]}

    def rzecz(self, rzecz, nazwa, nazwa_en, pole, siatki, czesci, **kw):
        return SZ.przedmiot(self.id + "_" + rzecz, rzecz, nazwa, nazwa_en, self.paleta, SZ.ikona(self.arkusz, pole),
                            siatki, czesci, ujecia=[{"nazwa": "czesc", "kamera": KAMERA[rzecz]}], **kw)

    def zestaw(self, opis, przedmioty):
        rodzaj = {"zwykly": "zbroja zwykła", "epicki": "zbroja epicka"}[self.rzadkosc]
        return {"id": self.id, "nazwa": "%s — %s (%s)" % (self.nazwa, rodzaj, opis), "arkusz": self.arkusz,
                "podpis": "Zbroja gładka: ikony z arkusza | model | kot w całej zbroi (3 rasy + demon)",
                "klasa": self.klasa, "rzadkosc": self.rzadkosc, "bron": self.bron, "tarcza": self.tarcza,
                "przedmioty": przedmioty}


# =========================================================================== RYCERZ MUCHOMOR (Wojownik, Bagno)
# Czerwony kapelusz w białe kropki na kremowym trzonie, kirys z półek huby, rękawice z kory, sznur z koszykiem
# kurek, oliwkowe buty z futrzanym wywinięciem i purchawkami. Broń: Miecz z Huby, tarcza: Kapelusz Muchomora.
PM = {"a": "C83A2E", "ad": "9A2A22", "aj": "E4594A",                     # kapelusz
      "k": "EFE3C8", "kd": "CBBB98", "kj": "FFF8E6",                     # trzon, kropki, blaszki
      "b": "6B4A2E", "bd": "4A311D", "bj": "8C6842", "c": "2A1B10",       # kora
      "h": "8E5A30", "hd": "6A4020", "hj": "B27C46", "hk": "EAD6A8",     # huba
      "s": "B08A58", "sd": "7E5F38", "sj": "CDA873",                     # sznur
      "w": "B9853F", "wd": "8A5E28",                                     # wiklina
      "p": "F29A2E", "pj": "FFC560",                                     # kurki
      "o": "6A7040", "od": "4B5030", "oj": "868D56", "f": "B59A6C", "fj": "D2BA8C",   # buty
      "u": "F0A6B4"}
RM = Zestaw("bagno_muchomor", "Rycerz Muchomor", "wojownik", "bagno_1_wojownik.jpg", PM,
            bron="bagno_miecz_z_huby", tarcza="tarcza_kapelusz_muchomora")

# kapelusz: bryła obrotowa przechylona do tyłu (przód ronda uniesiony — oczy kota do y 2,94 zostają odsłonięte)
KAP_S = [0.0, 0.07, 0.25, 0.48, 0.70, 0.86, 0.93]         # odległość przekroju od spodu, wzdłuż osi kapelusza
KAP_A = [1.35, 1.44, 1.41, 1.23, 0.90, 0.50, 0.19]
KAP_B = [1.19, 1.27, 1.24, 1.08, 0.79, 0.44, 0.17]
KAP_P0, KAP_KAT = (0.0, 3.06, -0.02), 12.0               # środek spodu i przechył (stopnie)


def _kap(kat, s_, wys=0.0, wzdluz=0.0):
    """Punkt na kapeluszu muchomora: kat 0° = +X, 90° = tył, 270° = przód; s_ = odległość od spodu wzdłuż osi;
    wys = odsunięcie promienia, wzdluz = przesunięcie wzdłuż osi."""
    import numpy as np
    t = math.radians(KAP_KAT)
    d, e2 = (0.0, math.cos(t), -math.sin(t)), (0.0, math.sin(t), math.cos(t))
    a = float(np.interp(s_, KAP_S, KAP_A)) + wys
    b = float(np.interp(s_, KAP_S, KAP_B)) + wys
    k = math.radians(kat)
    u, v, w = a * math.cos(k), -b * math.sin(k), s_ + wzdluz
    return (KAP_P0[0] + u, KAP_P0[1] + d[1] * w + e2[1] * v, KAP_P0[2] + d[2] * w + e2[2] * v)


def muchomor_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "k", "kj", "c", rant="kd", policzki="k", plyty=0)        # trzon: tył i boki głowy
    cz.append(loft(S, [_kap(0, s_, -KAP_A[i]) for i, s_ in enumerate(KAP_S)], KAP_A, KAP_B, "a", n=2.15, segm=32,
                   konce=("plaski", "kopula"), kopula=0.5, ile=15, tony=[{"ny": [0.62, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.45], "ton": "k"}]))
    # białe kropki: większe niżej, mniejsze przy czubku
    for kat, s_, r in ((270, 0.3, 0.17), (318, 0.2, 0.14), (222, 0.2, 0.14), (358, 0.32, 0.16), (182, 0.32, 0.16),
                       (40, 0.21, 0.14), (140, 0.21, 0.14), (90, 0.34, 0.17), (295, 0.58, 0.12), (245, 0.58, 0.12),
                       (20, 0.56, 0.115), (160, 0.56, 0.115), (65, 0.62, 0.11), (115, 0.62, 0.11), (270, 0.78, 0.1),
                       (90, 0.8, 0.09)):
        cz.append(kula(S, _kap(kat, s_, -0.03), r, "kj", skala=(1.0, 0.8, 1.0), segm=8, n=5))
    # blaszki pod kapeluszem: promienie na spodzie ronda (widać je znad twarzy)
    for kat in range(204, 340, 22):
        cz.append(loft(S, [_kap(kat, 0.0, -0.42, -0.012), _kap(kat, 0.0, -0.07, -0.012)], 0.02, 0.022, "kd", segm=4,
                       szer=(0, 1, 0), kopula=0.5, bez_decymacji=True))
    return RM.rzecz("helm", "Hełm z Kapelusza Muchomora", "Toadstool Cap Helm", (40, 300, 310, 548),
                    {S: _s("Head", 4800)}, cz, uszy=RM.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def _polka(S, K, x, y, r, gl=0.62, wys=-0.06):
    """Półka huby na napierśniku: spłaszczony dysk wtopiony w kirys, kremowy rant od spodu."""
    p = K.punkt(x, y, wys)
    return [kula(S, (p[0], p[1] - 0.035, p[2]), r * 1.03, "hk", skala=(1.0, 0.2, gl), segm=14, n=5),
            kula(S, p, r, "h", skala=(1.0, 0.26, gl), segm=14, n=6,
                 tony=[{"ny": [0.93, 1.0], "ton": "hj"}, {"ny": [-1.0, -0.2], "ton": "hd"}])]


def muchomor_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="hd", n=3.6)
    cz = [K.bryla()]
    for x, y, r in ((0.0, 1.67, 0.68), (-0.12, 1.46, 0.62), (0.1, 1.26, 0.56), (-0.05, 1.07, 0.47)):
        cz += _polka(S, K, x, y, r)
    for x, y, r in ((0.3, 1.5, 0.3), (-0.34, 1.22, 0.28)):                     # małe huby na plecach
        p = K.punkt(x, y, -0.05, tyl=True)
        cz.append(kula(S, p, r, "h", skala=(1.0, 0.26, 0.5), segm=10, n=5, tony=[{"ny": [0.5, 1.0], "ton": "hj"}]))
    # naramienniki: duże półki huby z kremowym rantem i słojami
    nar = SZ.naramiennik(SN, "h", "hj", rant="hk", spod="hd", skala=1.08)
    nar[0]["tony"][1:1] = [{"t": [t, t + 0.05], "ton": "hd"} for t in (0.3, 0.52, 0.74)]
    cz += nar
    return RM.rzecz("klata", "Kirys z Huby", "Bracket Fungus Cuirass", (315, 305, 600, 552),
                    {S: _s("UpperTorso", 3400), SN: _s("LeftUpperArm", 900, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def muchomor_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bd", mankiet_cien="c")
    for dx, d0, d1 in ((-0.17, -0.14, 0.13), (-0.055, -0.17, 0.16), (0.06, -0.16, 0.15), (0.175, -0.13, 0.12)):
        a, m, b = SZ.na_dloni(dx, d0, 0.0), SZ.na_dloni(dx + 0.02, (d0 + d1) / 2, 0.012), SZ.na_dloni(dx, d1, 0.0)
        cz.append(loft(S, [a, m, b], 0.022, 0.03, "bd", segm=5, szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.0, 0.0), 0.06, "c", skala=(0.8, 1.2, 0.35), segm=8, n=4))      # sęk
    return RM.rzecz("rekawice", "Rękawice z Kory", "Bark Gloves", (612, 305, 852, 552),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def muchomor_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"kat": [k, k + 10], "ton": "sj"} for k in range(0, 360, 30)])]
    q = P.przod(0.03)
    cz.append(kula(S, (-0.06, q[1], q[2]), 0.1, "s", skala=(1.2, 1.0, 0.5), segm=8, n=5,
                   tony=[{"ny": [0.3, 1.0], "ton": "sj"}]))                    # węzeł
    cz.append(stozek(S, (-0.12, q[1] - 0.04, q[2] + 0.02), (-0.2, q[1] - 0.26, q[2] + 0.03), 0.04, "s", segm=6))
    # koszyk kurek z lewego boku, przed udem
    p = P.punkt(0.5, wys=0.0)
    X, Z = p[0], p[2] + 0.15
    cz.append(loft(S, [(X, 0.35, Z), (X, 0.42, Z), (X, 0.5, Z), (X, 0.56, Z)], [0.12, 0.15, 0.165, 0.17],
                   [0.12, 0.15, 0.165, 0.17], "w", n=2.4, segm=12, konce=("kopula", "plaski"), kopula=0.25,
                   tony=[{"y": [0.385, 0.415], "ton": "wd"}, {"y": [0.455, 0.485], "ton": "wd"},
                         {"y": [0.53, 0.6], "ton": "wd"}]))
    cz.append(SZ.luk_plaski(S, (X, 0.55, Z), 0.15, 0, 180, 0.03, "wd", grub=0.03, ostre=False))        # pałąk
    cz.append(loft(S, [(X, 0.7, Z), (X, 0.74, Z - 0.07), (X, 0.74, Z - 0.13)], 0.02, 0.02, "sd", segm=5,
                   kopula=0.5, bez_decymacji=True))                           # sznurek do pasa
    for dx, dz, h in ((-0.07, 0.03, 0.12), (0.06, 0.05, 0.1), (0.0, -0.06, 0.14)):                      # kurki
        cz.append(stozek(S, (X + dx, 0.6 + h, Z + dz), (X + dx * 0.6, 0.54, Z + dz * 0.6), 0.075, "p", segm=7,
                         tony=[{"t": [0.0, 0.3], "ton": "pj"}]))
    return RM.rzecz("pas", "Pas z Koszyczkiem Kurek", "Chanterelle Basket Belt", (860, 322, 1112, 528),
                    {S: _s("LowerTorso", 1900)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def _purchawka(SS, p, r):
    return [stozek(SS, (p[0], p[1] - r * 1.5, p[2]), (p[0], p[1] + 0.02, p[2]), r * 0.55, "kd", segm=6),
            kula(SS, p, r, "k", skala=(1.0, 0.82, 1.0), segm=8, n=5, tony=[{"ny": [0.4, 1.0], "ton": "kj"}])]


def muchomor_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "o", "oj", "c", mankiet="f")
    cz += SZ.stopa(SS, "o", "oj", "c", rodzaj="but", nosek="od")
    cz += _purchawka(SS, (BX + 0.2, 0.3, 0.5), 0.1)
    cz += _purchawka(SS, (BX + 0.06, 0.27, 0.68), 0.075)
    cz += _purchawka(SS, (BX - 0.2, 0.26, 0.56), 0.065)
    return RM.rzecz("buty", "Buty z Purchawkami", "Puffball Boots", (1125, 305, 1372, 548),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1100, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def rycerz_muchomor():
    return RM.zestaw("Wojownik, Bagno", [muchomor_helm(), muchomor_klata(), muchomor_rekawice(), muchomor_pas(),
                                         muchomor_buty()])


BAGNO = {"bagno_muchomor": rycerz_muchomor}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in BAGNO.items():
        zg.ZESTAWY[id_] = fn
