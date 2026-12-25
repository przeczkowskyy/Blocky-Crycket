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

loft, stozek, kula, obie, klejnot = ZG.loft, ZG.stozek, ZG.kula, ZG.obie, ZG.klejnot

KAMERA = {"helm": (0.7, 0.22, 1.0), "klata": (0.45, 0.25, 1.0), "rekawice": (0.5, 0.3, 1.0),
          "pas": (0.3, 0.15, 1.0), "buty": (0.6, 0.35, 1.0)}
HELM_KW = dict(ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",), przechodzi=SZ.TWARZ_PRZECHODZI)
# opaska dookoła głowy: wierzch głowy, kucyk, kok i irokez zostają; same włosy na czaszce chowamy, bo bujna fryzura
# elfów v3 zakrywała całą opaskę (Paweł 25.12.2026: „nie widać kapelusza”)
OPASKA_KW = dict(ukrywa=("^Wlosy", "^Grzywka", "^Kosmyk", "^Pasmo"), przechodzi=list(SZ.TWARZ_PRZECHODZI) + list(ZG.WLOSY_HELMU) + ["^Warkocz"])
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
                "nazwa_en": NAZWY_EN.get(self.id), "przedmioty": przedmioty}


# angielskie nazwy zestawów (okno Index w grze)
NAZWY_EN = {"bagno_flisak": "Raftsman", "bagno_muchomor": "Toadstool Knight", "bagno_komarnik": "Mosquito Hunter",
            "bagno_klodoklap": "Logjaw Armor", "bagno_szperacz": "Scavenger", "bagno_trzcinowy": "Reed Wanderer",
            "bagno_lowca_wazek": "Dragonfly Hunter", "bagno_rechotek": "Croaker Suit", "bagno_wedkarz": "Wizard Angler",
            "bagno_zarodnikarz": "Sporecaster", "bagno_swietlikarz": "Firefly Keeper",
            "bagno_bulgotnik": "Bubbler's Robes"}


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
    return [kula(S, (p[0], p[1] - 0.045, p[2]), r * 1.05, "hk", skala=(1.0, 0.24, gl), segm=14, n=5),
            kula(S, p, r, "h", skala=(1.0, 0.26, gl), segm=14, n=6,
                 tony=[{"ny": [0.93, 1.0], "ton": "hj"}, {"ny": [-1.0, -0.2], "ton": "hd"}])]


def muchomor_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="hd", n=3.6)
    cz = [K.bryla()]
    for x, y, r in ((0.0, 1.7, 0.74), (-0.14, 1.49, 0.64), (0.13, 1.29, 0.58), (-0.08, 1.1, 0.5)):
        cz += _polka(S, K, x, y, r)
    for x, y, r in ((0.3, 1.52, 0.34), (-0.34, 1.3, 0.32), (0.18, 1.1, 0.28)):                     # małe huby na plecach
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
    for dx, d0, d1 in ((-0.19, -0.13, 0.12), (-0.02, -0.17, 0.17), (0.17, -0.14, 0.13)):      # grzbiety kory
        a, m, b = SZ.na_dloni(dx, d0, 0.0), SZ.na_dloni(dx + 0.025, (d0 + d1) / 2, 0.02), SZ.na_dloni(dx, d1, 0.0)
        cz.append(loft(S, [a, m, b], 0.034, [0.04, 0.062, 0.04], "bj", segm=6, szer=(1, 0, 0), kopula=0.5,
                       bez_decymacji=True))
    for dx, d0, d1 in ((-0.105, -0.15, 0.14), (0.08, -0.16, 0.15)):                               # bruzdy
        a, b = SZ.na_dloni(dx, d0, 0.0), SZ.na_dloni(dx - 0.01, d1, 0.0)
        cz.append(loft(S, [a, b], 0.016, 0.02, "c", segm=4, szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, SZ.na_dloni(-0.02, 0.02, 0.03), 0.045, "c", skala=(0.8, 1.2, 0.35), segm=8, n=4))   # sęk
    return RM.rzecz("rekawice", "Rękawice z Kory", "Bark Gloves", (612, 305, 852, 552),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def muchomor_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"y": [0.715, 0.74], "ton": "sj"}, {"y": [0.775, 0.8], "ton": "sj"}])]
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


# =========================================================================== wspólne bryły zestawów krain
def kapelusz_plaski(S, ton, jasny, spod, wstega, rondo=1.6, a=0.96, wys=3.74, przechyl=5.0):
    """Kapelusz z niskim denkiem (słomkowy, trzcinowy): rondo, denko z zaokrąglonym wierzchem, czepiec pod spodem."""
    r = [kula(S, (0, 3.20, -0.04), 1.0, ton, skala=(rondo, 0.1, rondo * 0.94), rot=(przechyl, 0, 0), segm=28, n=8,
              tony=[{"ny": [-1.0, -0.2], "ton": spod}, {"ny": [0.75, 1.0], "ton": jasny}])]
    r.append(loft(S, [(0, 3.2, -0.02), (0, 3.45, -0.03), (0, wys - 0.08, -0.05), (0, wys, -0.06)],
                  [a, a * 0.97, a * 0.9, a * 0.62], [a * 0.94, a * 0.91, a * 0.85, a * 0.58], ton, n=2.4, segm=22,
                  konce=("plaski", "kopula"), kopula=0.35, ile=10,
                  tony=[{"ny": [0.6, 1.0], "ton": jasny}] + ([{"y": [3.24, 3.44], "ton": wstega}] if wstega else [])))
    r.append(loft(S, [(0, 3.07, -0.02), (0, 3.27, -0.02)], [1.04, 1.04], [0.94, 0.94], ton, n=4.5, segm=24,
                  konce=("plaski", "plaski"), tony=[{"ny": [-1.0, -0.5], "ton": spod}]))
    return r


def walec(S, p, r, h, ton, tony=None, segm=10):
    """Mały pionowy walec (korek, słoik, fiolka): p = środek spodu."""
    return loft(S, [(p[0], p[1], p[2]), (p[0], p[1] + h, p[2])], r, r, ton, n=2.6, segm=segm,
                konce=("plaski", "plaski"), tony=tony or [], bez_decymacji=True)


def zeby(S, punkty, dl, r, ton, kier=(0, -1, 0)):
    """Rząd zębów albo kolców: stożki z punktów w kierunku `kier`."""
    return [stozek(S, q, (q[0] + kier[0] * dl, q[1] + kier[1] * dl, q[2] + kier[2] * dl), r, ton, segm=6)
            for q in punkty]


HAT_KW = dict(ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",), przechodzi=SZ.TWARZ_PRZECHODZI, okrywa=SZ.GLOWA_WIERZCH)
ARK_W = "bagno_1_wojownik.jpg"

# =========================================================================== FLISAK (Wojownik, Bagno)
# Słomkowy kapelusz ze spławikiem na sznurku, pomarańczowa kamizelka ratunkowa z korkami, rękawice z dętki, lina
# cumownicza, zielone kalosze z kotwiczką. Broń: Miecz z Wiosła.
PF = {"a": "D9B36A", "ad": "A8823F", "aj": "F0D595", "c": "3A2A16", "z": "6E7442",                # słoma, wstęga
      "o": "E8762C", "od": "B4521A", "oj": "FF9A4E", "k": "C99A5E", "kd": "96683A", "kj": "E4BC84",   # kamizelka, korek
      "g": "3C4648", "gd": "262E30", "gj": "58666A", "l": "7C8A6E",                                 # dętka, łata
      "s": "A9834F", "sd": "775A30", "sj": "CBA670",                                                # lina
      "w": "4E6B3A", "wd": "34492A", "wj": "6C8C52", "m": "B9C2C6",                                 # kalosze, kotwiczka
      "r": "D8392E", "b": "F4F1E8", "u": "F0A6B4"}
FL = Zestaw("bagno_flisak", "Flisak", "wojownik", ARK_W, PF, bron="bagno_miecz_z_wiosla",
            tarcza="tarcza_kolo_ratunkowe")


def flisak_helm():
    S = "Helm"
    cz = kapelusz_plaski(S, "a", "aj", "ad", "z", rondo=1.66)
    for k in range(0, 360, 45):                                               # postrzępione rondo: wystające źdźbła
        kr = math.radians(k + 12)
        cz.append(stozek(S, (1.5 * math.cos(kr), 3.2, -0.04 + 1.4 * math.sin(kr)),
                         (1.8 * math.cos(kr), 3.17, -0.04 + 1.68 * math.sin(kr)), 0.07, "ad", segm=5))
    # spławik na sznurku z lewego brzegu ronda
    cz.append(loft(S, [(1.42, 3.18, 0.5), (1.45, 2.95, 0.52), (1.44, 2.72, 0.5)], 0.016, 0.016, "c", segm=5,
                   kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, (1.44, 2.62, 0.5), 0.1, "r", skala=(1.0, 1.25, 1.0), segm=8, n=5,
                   tony=[{"ny": [-1.0, -0.1], "ton": "b"}]))
    return FL.rzecz("helm", "Słomkowy Kapelusz Flisaka", "Raftsman's Straw Hat", (25, 35, 320, 285),
                    {S: _s("Head", 3600)}, cz, uszy=FL.uszy, **HAT_KW)


def flisak_klata():
    S = "Klata"
    K = SZ.Kirys(S, "o", "oj", rabek="od", kolnierz="od", n=3.6)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.5), (0.0, 1.16)], "c", s0=0.04, grub=0.02))               # rozcięcie
    for zn in (1, -1):                                                        # poduszki kamizelki: szwy
        cz.append(K.zyla(S, [(0.42 * zn, 1.8), (0.44 * zn, 1.5), (0.42 * zn, 1.2)], "od", s0=0.022, grub=0.016))
        cz.append(K.zyla(S, [(0.42 * zn, 1.78), (0.4 * zn, 1.5), (0.42 * zn, 1.22)], "od", s0=0.022, grub=0.016,
                         tyl=True))
    for y in (1.62, 1.36):                                                    # paski z klamrami
        cz.append(K.zyla(S, [(-0.3, y), (0.0, y), (0.3, y)], "c", s0=0.035, grub=0.018, wys=0.012))
        cz.append(K.guz(S, 0.0, y, 0.055, "m", plaski=0.5, segm=6, n=6, wys=0.02))
    for tyl in (False, True):                                                 # pas z korków
        for x in (-0.66, -0.4, -0.13, 0.13, 0.4, 0.66):
            q = K.punkt(x, 0.96, 0.05, tyl)
            cz.append(walec(S, q, 0.105, 0.2, "k", tony=[{"ny": [0.6, 1.0], "ton": "kj"}, {"y": [1.03, 1.07], "ton": "kd"}]))
    return FL.rzecz("klata", "Kamizelka Ratunkowa z Korków", "Cork Life Vest", (335, 30, 590, 290),
                    {S: _s("UpperTorso", 3400)}, cz, zakrywa=["UpperTorso"])


def flisak_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="gd", mankiet_cien="c")
    cz.append(kula(S, SZ.na_dloni(0.02, -0.02, 0.0), 0.11, "l", skala=(1.0, 0.9, 0.3), segm=8, n=8))      # łata
    for dx in (-0.09, 0.13):
        cz.append(loft(S, [SZ.na_dloni(dx, -0.1, 0.03), SZ.na_dloni(dx, 0.06, 0.03)], 0.012, 0.014, "c", segm=4,
                       szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    return FL.rzecz("rekawice", "Rękawice z Dętki", "Inner Tube Gloves", (612, 40, 850, 285),
                    {S: _s("LeftHand", 1100, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def flisak_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"y": [0.7, 0.725], "ton": "sj"}, {"y": [0.76, 0.785], "ton": "sj"},
                        {"y": [0.82, 0.845], "ton": "sj"}])]
    q = P.przod(0.04)
    cz.append(kula(S, q, 0.13, "s", skala=(1.3, 1.0, 0.5), segm=10, n=5, tony=[{"ny": [0.3, 1.0], "ton": "sj"}]))
    for x0, x1, y1 in ((-0.07, -0.24, 0.42), (0.07, 0.2, 0.47)):              # końce liny
        cz.append(loft(S, [(x0, q[1] - 0.05, q[2] + 0.02), ((x0 + x1) / 2, (q[1] + y1) / 2, q[2] + 0.05),
                           (x1, y1, q[2] + 0.03)], 0.045, 0.045, "s", segm=6, kopula=0.5, ile=5,
                       tony=[{"t": [0.8, 1.0], "ton": "sd"}], bez_decymacji=True))
    return FL.rzecz("pas", "Pas z Liny Cumowniczej", "Mooring Rope Belt", (862, 70, 1112, 250),
                    {S: _s("LowerTorso", 1500)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def flisak_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "w", "wj", "c")
    cz[0]["tony"][0:0] = [{"y": [0.46, 0.52], "ton": "wd"}]                    # rant kalosza
    cz.append(kula(SG, (BX + 0.3, 0.36, 0.04), 0.05, "m", segm=6, n=5))        # kotwiczka z boku
    cz.append(SZ.luk_plaski(SG, (BX + 0.3, 0.3, 0.04), 0.06, 200, 340, 0.03, "m", grub=0.03, os="x"))
    cz += SZ.stopa(SS, "w", "wj", "c", rodzaj="but", podeszwa="wd")
    return FL.rzecz("buty", "Kalosze z Kotwiczką", "Anchor Wellies", (1122, 45, 1360, 285),
                    {SG: _s("LeftLowerLeg", 900, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def flisak():
    return FL.zestaw("Wojownik, Bagno", [flisak_helm(), flisak_klata(), flisak_rekawice(), flisak_pas(), flisak_buty()])


# =========================================================================== KOMARNIK (Wojownik, Bagno)
# Stalowy kapalin z komarem na czubku i moskitierą z tyłu i po bokach, pikowany napierśnik z packą na muchy na
# plecach, rękawice z siatki, skórzany pas ze słoikiem świetlików, brązowe buty ze skrzydełkami ważki.
PKO = {"a": "9AA4AA", "ad": "6C767C", "aj": "C4CDD2", "c": "2B2E30", "n": "B9BDB4", "nd": "8E9289",   # stal, siatka
       "k": "D8C9A0", "kd": "AB9A70", "kj": "EDE2C2", "b": "8A5630", "bd": "5E3A1F", "bj": "AC7444",   # pikowanie, skóra
       "z": "6E8052", "zd": "4E5C3A", "m": "A9B0B4", "y": "F3E06A", "yj": "FFF6A8",                     # packa, słoik
       "g": "5E6658", "gd": "42483E", "gj": "7C8674", "w": "BFE3EE", "wj": "E6CFF0", "u": "F0A6B4"}
KO = Zestaw("bagno_komarnik", "Komarnik", "wojownik", ARK_W, PKO, bron="bagno_komarza_szpada",
            tarcza="tarcza_packa_na_muchy")


def komarnik_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "n", "n", "c", rant="nd", policzki=None, plyty=0)       # moskitiera: tył i boki
    cz[0].setdefault("tony", []).extend([{"kat": [k, k + 4], "ton": "nd"} for k in range(20, 170, 15)])
    cz += SZ.sklepienie(S, "a", "aj", rant="ad")
    cz.append(kula(S, (0, 3.1, -0.03), 1.0, "a", skala=(1.5, 0.07, 1.36), rot=(4, 0, 0), segm=28, n=8,
                   tony=[{"ny": [-1.0, -0.2], "ton": "ad"}, {"ny": [0.75, 1.0], "ton": "aj"}]))          # rondo kapalina
    for kat in (240, 300, 0, 180, 60, 120):                                   # nity
        cz.append(kula(S, SZ.kopula_pkt(kat, 0.12, 0.0), 0.045, "ad", segm=6, n=5))
    # komar na czubku
    cz.append(kula(S, (0, 3.83, -0.02), 0.09, "c", skala=(1.0, 1.0, 1.9), segm=8, n=5))
    for zn in (1, -1):
        cz.append(kula(S, (0.2 * zn, 3.95, -0.1), 0.2, "w", skala=(1.0, 0.1, 0.45), rot=(0, 0, -28 * zn), segm=8, n=5))
    return KO.rzecz("helm", "Hełm z Moskitierą", "Mosquito Net Helm", (50, 560, 290, 838),
                    {S: _s("Head", 4600)}, cz, uszy=KO.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def komarnik_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "k", "kj", rabek="b", kolnierz="b", n=3.6)
    cz = [K.bryla()]
    for x in (-0.44, 0.44):                                                   # pikowanie
        cz.append(K.zyla(S, [(x, 1.8), (x, 1.45), (x, 1.05)], "kd", s0=0.016, grub=0.012))
    cz.append(K.zyla(S, [(-0.62, 1.82), (-0.2, 1.5), (0.25, 1.2), (0.6, 1.02)], "b", s0=0.075, grub=0.022, wys=0.012))
    cz.append(K.zyla(S, [(0.62, 1.82), (0.2, 1.5), (-0.25, 1.2), (-0.6, 1.02)], "b", s0=0.075, grub=0.022, wys=0.012))
    cz.append(K.guz(S, 0.0, 1.36, 0.085, "m", plaski=0.5, segm=6, n=7, wys=0.02))                       # klamra
    # packa na muchy na plecach: trzonek po skosie i siatkowa łopatka nad prawym ramieniem
    cz.append(loft(S, [K.punkt(0.34, 1.0, 0.06, True), K.punkt(0.0, 1.4, 0.07, True), K.punkt(-0.34, 1.8, 0.08, True),
                       (-0.5, 2.0, -0.8)], 0.035, 0.035, "z", segm=6, kopula=0.5, ile=6, bez_decymacji=True))
    cz.append(kula(S, (-0.62, 2.2, -0.82), 0.26, "m", skala=(0.95, 1.1, 0.12), rot=(0, 0, 38), segm=10, n=9,
                   tony=[{"ny": [-0.25, 0.25], "ton": "ad"}]))
    cz += SZ.naramiennik(SN, "b", "bj", rant="bd", spod="c", skala=0.92)
    return KO.rzecz("klata", "Napierśnik z Packą na Muchy", "Flyswatter Breastplate", (350, 585, 600, 830),
                    {S: _s("UpperTorso", 3300), SN: _s("LeftUpperArm", 800, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def komarnik_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="b", mankiet_cien="bd")
    for dx in (-0.14, 0.0, 0.14):                                             # oczka siatki
        cz.append(loft(S, [SZ.na_dloni(dx, -0.15, 0.0), SZ.na_dloni(dx, 0.14, 0.0)], 0.012, 0.014, "gd", segm=4,
                       szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    for dy in (-0.08, 0.05):
        cz.append(loft(S, [SZ.na_dloni(-0.22, dy, -0.02), SZ.na_dloni(0.0, dy, 0.012), SZ.na_dloni(0.22, dy, -0.02)],
                       0.012, 0.014, "gd", segm=4, szer=(0, 1, 0), kopula=0.5, bez_decymacji=True))
    return KO.rzecz("rekawice", "Rękawice z Siatki", "Mesh Gloves", (615, 590, 850, 825),
                    {S: _s("LeftHand", 1100, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def komarnik_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()] + P.klamra("m", "ad")
    q = P.przod(0.03)
    cz.append(kula(S, q, 0.12, "m", skala=(1.15, 1.0, 0.3), segm=6, n=8, tony=[{"ny": [-1.0, -0.3], "ton": "ad"}]))
    # słoik świetlików z lewego boku, przed udem
    p = P.punkt(0.5, wys=0.0)
    X, Z = p[0], p[2] + 0.14
    cz.append(loft(S, [(X, 0.7, Z - 0.1), (X, 0.64, Z - 0.02), (X, 0.6, Z)], 0.018, 0.018, "bd", segm=5,
                   kopula=0.5, bez_decymacji=True))
    cz.append(walec(S, (X, 0.36, Z), 0.115, 0.2, "y", tony=[{"ny": [0.3, 1.0], "ton": "yj"}], segm=12))
    cz.append(walec(S, (X, 0.555, Z), 0.095, 0.05, "m", segm=12))
    return KO.rzecz("pas", "Pas ze Słoikiem Świetlików", "Firefly Jar Belt", (865, 605, 1110, 815),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def komarnik_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="bd")
    for zn, y, dl in ((1, 0.4, 0.42), (1, 0.27, 0.34)):                        # skrzydełka ważki na zewnątrz cholewy
        cz.append(kula(SG, (BX + 0.3 + dl * 0.45, y + 0.06, -0.12), dl * 0.55, "w", skala=(1.0, 0.36, 0.07),
                       rot=(0, 20, 14 if y > 0.3 else -10), segm=8, n=5, tony=[{"ny": [0.2, 1.0], "ton": "wj"}]))
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", podeszwa="bd")
    return KO.rzecz("buty", "Buty z Ważkami", "Dragonfly Boots", (1120, 595, 1392, 825),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def komarnik():
    return KO.zestaw("Wojownik, Bagno", [komarnik_helm(), komarnik_klata(), komarnik_rekawice(), komarnik_pas(),
                                         komarnik_buty()])


# =========================================================================== PANCERZ KŁODOKŁAPA (Wojownik, Bagno, epicki)
# Łeb krokodyla z kory na głowie (górna szczęka nad czołem, zęby wokół), zbroja z kory i zielonych łusek, pas
# z zębów, buty-łapy z pazurami. Broń: Szabla Węgorza.
PKL = {"a": "7A6A3C", "ad": "544826", "aj": "9C8A54", "c": "2A2212",                                # skóra kłody
       "b": "6B4A2E", "bd": "4A311D", "bj": "8C6842",                                              # kora
       "z": "6F8F3E", "zd": "4C6A2A", "zj": "93B25A",                                              # łuski
       "k": "F1E8CC", "kd": "CDBF98", "y": "E8C13A", "m": "A9B0B4", "p": "5A3A22", "u": "F0A6B4"}
KL = Zestaw("bagno_klodoklap", "Pancerz Kłodokłapa", "wojownik", ARK_W, PKL, rzadkosc="epicki",
            bron="bagno_szabla_wegorza", tarcza="tarcza_pancerz_klodoklapa")


def klodoklap_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki="a", plyty=0)
    cz += SZ.sklepienie(S, "a", "aj", rant="ad")
    # górna szczęka: pysk nad czołem, uniesiony, żeby nie zasłaniać oczu kota
    cz.append(loft(S, [(0, 3.3, 0.7), (0, 3.38, 1.05), (0, 3.44, 1.36), (0, 3.47, 1.58)], [0.86, 0.74, 0.62, 0.46],
                   [0.24, 0.21, 0.18, 0.13], "a", n=2.6, segm=18, szer=(1, 0, 0), kopula=0.6, ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.4], "ton": "kd"}]))
    for zn in (1, -1):
        cz.append(kula(S, (0.2 * zn, 3.6, 1.5), 0.075, "ad", segm=6, n=5))                              # nozdrza
        cz.append(kula(S, (0.5 * zn, 3.74, 0.52), 0.2, "a", skala=(1.0, 0.9, 1.1), segm=10, n=5,
                       tony=[{"ny": [0.4, 1.0], "ton": "aj"}]))                                          # wał oka
        cz.append(kula(S, (0.52 * zn, 3.76, 0.69), 0.09, "y", segm=8, n=5))
        cz.append(kula(S, (0.52 * zn, 3.76, 0.765), 0.04, "c", skala=(0.5, 1.2, 0.6), segm=6, n=5))
        # zęby wzdłuż boków pyska i policzków
        cz += zeby(S, [(x * zn, y, z) for x, y, z in ((0.76, 3.2, 0.82), (0.68, 3.26, 1.06), (0.58, 3.3, 1.28),
                                                      (0.42, 3.34, 1.5))], 0.17, 0.062, "k")
        cz += zeby(S, [(1.02 * zn, 2.5, 0.42), (1.04 * zn, 2.24, 0.38)], 0.16, 0.06, "k", kier=(0, -0.3, 1))
    cz += zeby(S, [(-0.16, 3.36, 1.64), (0.16, 3.36, 1.64)], 0.15, 0.055, "k")
    # dolna szczęka pod brodą: pyszczek kota widać między szczękami (ikona: cała paszcza)
    cz.append(loft(S, [(0, 1.985, 0.6), (0, 1.96, 0.92), (0, 1.945, 1.18), (0, 1.935, 1.36)],
                   [0.84, 0.72, 0.56, 0.38], [0.115, 0.105, 0.09, 0.07], "a", n=2.6, segm=18, szer=(1, 0, 0),
                   kopula=0.6, ile=8, tony=[{"ny": [0.5, 1.0], "ton": "kd"}, {"ny": [-1.0, -0.4], "ton": "ad"}]))
    for zn in (1, -1):
        cz += zeby(S, [(x * zn, y, z) for x, y, z in ((0.7, 2.05, 0.86), (0.6, 2.03, 1.06), (0.46, 2.01, 1.24))],
                   0.15, 0.055, "k", kier=(0, 1, 0))
    cz += zeby(S, [(-0.15, 1.99, 1.4), (0.15, 1.99, 1.4)], 0.14, 0.05, "k", kier=(0, 1, 0))
    for z in (0.3, -0.05, -0.4, -0.72):                                       # grzebień z kory przez środek
        cz.append(stozek(S, (0, 3.68, z), (0, 3.95, z - 0.08), 0.13, "b", segm=6, tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    return KL.rzecz("helm", "Hełm z Czaszki Kłodokłapa", "Logjaw Skull Helm", (25, 870, 310, 1105),
                    {S: _s("Head", 5200)}, cz, uszy=KL.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def klodoklap_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="zd", n=3.6)
    cz = [K.bryla()]
    for i, y in enumerate((1.5, 1.36, 1.22, 1.08)):                           # zielone łuski na brzuchu
        xs = (-0.39, -0.13, 0.13, 0.39) if i % 2 == 0 else (-0.26, 0.0, 0.26)
        for x in xs:
            cz.append(K.guz(S, x, y, 0.14, "z", plaski=0.3, segm=8, n=4, tony=[{"ny": [0.25, 1.0], "ton": "zj"}]))
    for zn in (1, -1):                                                        # płaty kory na piersi
        cz.append(K.guz(S, 0.42 * zn, 1.7, 0.27, "b", plaski=0.3, skala=(1.0, 0.75), segm=8, n=6,
                        tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
        cz.append(K.zyla(S, [(0.3 * zn, 1.78), (0.44 * zn, 1.7), (0.54 * zn, 1.6)], "bd", s0=0.014, grub=0.012, wys=0.06))
    for x, y in ((0.3, 1.55), (-0.3, 1.3), (0.2, 1.08)):                      # kora na plecach
        cz.append(K.guz(S, x, y, 0.25, "b", tyl=True, plaski=0.3, skala=(1.0, 0.8), segm=8, n=6,
                        tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    nar = SZ.naramiennik(SN, "b", "bj", rant="bd", spod="c", skala=1.06)
    cz += nar
    for x, z in ((0.9, 0.2), (1.12, -0.12), (1.3, 0.14)):                     # kolce z kory
        cz.append(stozek(SN, (x, 1.86, z), (x + 0.08, 2.14, z), 0.1, "b", segm=6, tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    return KL.rzecz("klata", "Zbroja z Kory i Łusek", "Bark and Scale Armor", (325, 850, 600, 1105),
                    {S: _s("UpperTorso", 3600), SN: _s("LeftUpperArm", 1100, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def klodoklap_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="z", mankiet_cien="zd")
    for dx, dy in ((-0.12, 0.06), (0.12, 0.06), (0.0, -0.04), (-0.12, -0.14), (0.12, -0.14)):       # łuski na grzbiecie
        cz.append(kula(S, SZ.na_dloni(dx, dy, -0.02), 0.1, "z", skala=(1.0, 1.0, 0.35), segm=8, n=4,
                       tony=[{"ny": [0.25, 1.0], "ton": "zj"}]))
    return KL.rzecz("rekawice", "Rękawice-Paszcze", "Jaw Gauntlets", (612, 860, 850, 1105),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def klodoklap_pas():
    S = "Pas"
    P = SZ.Pas(S, "p", brzeg="bd")
    cz = [P.bryla()]
    q = P.przod(0.03)
    cz.append(kula(S, q, 0.12, "m", skala=(1.15, 1.0, 0.3), segm=6, n=8, tony=[{"ny": [-1.0, -0.3], "ton": "ad"}]))
    for x, dl in ((-0.6, 0.2), (-0.42, 0.26), (-0.24, 0.2), (0.24, 0.2), (0.42, 0.26), (0.6, 0.2)):   # zęby
        p = P.punkt(x, wys=0.03, y=0.69)
        cz.append(stozek(S, p, (p[0] * 1.02, p[1] - dl, p[2] + 0.03), 0.06, "k", segm=6, tony=[{"t": [0.0, 0.2], "ton": "kd"}]))
    for x in (-0.66, 0.66):
        cz.append(kula(S, P.punkt(x, wys=0.02), 0.06, "z", segm=6, n=5))
    return KL.rzecz("pas", "Pas z Zębów", "Tooth Belt", (865, 895, 1112, 1065),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def klodoklap_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "z", "zj", "c", mankiet="b")
    cz[0]["tony"][0:0] = [{"y": [y, y + 0.03], "ton": "zd"} for y in (0.2, 0.29, 0.38)]              # rzędy łusek
    cz += zeby(SG, [(BX + 0.29, 0.42, -0.05), (BX + 0.29, 0.3, -0.05)], 0.13, 0.05, "k", kier=(1, 0.3, 0))
    cz += SZ.stopa(SS, "z", "zj", "c", rodzaj="lapa")
    cz += SZ.pazury_stopy(SS, "k", "kd")
    return KL.rzecz("buty", "Buty z Pazurami", "Clawed Boots", (1118, 865, 1372, 1105),
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1300, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def klodoklap():
    return KL.zestaw("Wojownik, Bagno", [klodoklap_helm(), klodoklap_klata(), klodoklap_rekawice(), klodoklap_pas(),
                                         klodoklap_buty()])


ARK_Z = "bagno_2_zwiadowca.jpg"
STOPY_ZAKRYWA = ["LeftFoot", "RightFoot"]


def fredzle(S, K, y, ton, dl=0.16, r=0.075, xs=(-0.62, -0.37, -0.12, 0.12, 0.37, 0.62), jasny=None):
    """Postrzępiony dół kamizelki: stożki w dół z przodu i z tyłu kirysu."""
    wyn = []
    for tyl in (False, True):
        for x in xs:
            q = K.punkt(x, y, 0.0, tyl)
            wyn.append(stozek(S, q, (q[0] * 1.04, y - dl, q[2] * 1.04), r, ton, segm=5,
                              tony=[{"t": [0.6, 1.0], "ton": jasny}] if jasny else []))
    return wyn


# =========================================================================== SZPERACZ (Zwiadowca, Bagno)
# Kaptur z sieci rybackiej, kurtka z worka jutowego z łatami, rękawice bez palców, pas z pływakami, łatane kalosze.
PSZ = {"a": "6F7F5C", "ad": "4C5A40", "aj": "8C9C76", "c": "23291E",                                # sieć
       "j": "B79566", "jd": "8A6C42", "jj": "D2B284", "t": "5E9486", "td": "40695E",                 # juta, łaty
       "g": "6B7A5E", "gd": "4A5642", "gj": "879778", "s": "A9834F", "sd": "775A30", "sj": "CBA670",
       "w": "5E8A66", "wd": "3F6247", "wj": "7BA883", "r": "D8392E", "b": "F4F1E8", "n": "6E9CC0", "u": "F0A6B4"}
SP = Zestaw("bagno_szperacz", "Szperacz", "zwiadowca", ARK_Z, PSZ)


def szperacz_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.35)
    cz[0]["tony"][0:0] = ([{"kat": [k, k + 3], "ton": "ad"} for k in range(15, 170, 14)] +
                          [{"y": [y, y + 0.03], "ton": "ad"} for y in (2.25, 2.5, 2.75, 3.0)])           # oczka sieci
    for kat in (40, 75, 105, 140):                                            # zwisające sznurki sieci
        kr = math.radians(kat)
        q = (1.14 * math.cos(kr), 1.95, -0.08 - 0.9 * math.sin(kr))
        cz.append(stozek(S, q, (q[0] * 1.06, 1.66, q[2] * 1.06), 0.05, "ad", segm=5))
    return SP.rzecz("helm", "Kaptur z Sieci Rybackiej", "Fishing Net Hood", (40, 30, 290, 285),
                    {S: _s("Head", 4200)}, cz, uszy=SP.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def szperacz_klata():
    S = "Klata"
    K = SZ.Kirys(S, "j", "jj", rabek="jd", kolnierz="jd", n=3.6)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.5), (0.0, 1.0)], "jd", s0=0.03, grub=0.016))
    for y in (1.62, 1.4):                                                     # kołki zapięcia
        cz.append(loft(S, [K.punkt(-0.1, y, 0.03), K.punkt(0.1, y, 0.03)], 0.03, 0.03, "sd", segm=5, kopula=0.6,
                       bez_decymacji=True))
    for x, y, tyl, ton in ((-0.42, 1.58, False, "t"), (0.38, 1.22, False, "t"), (0.3, 1.5, True, "t"),
                           (-0.36, 1.2, True, "td")):                        # łaty
        cz.append(K.guz(S, x, y, 0.15, ton, tyl=tyl, plaski=0.2, segm=8, n=9))
    cz += fredzle(S, K, 0.98, "jd", dl=0.15)
    return SP.rzecz("klata", "Kurtka z Worka Jutowego", "Burlap Sack Jacket", (310, 35, 580, 285),
                    {S: _s("UpperTorso", 3300)}, cz, zakrywa=["UpperTorso"])


def szperacz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="j", mankiet_cien="jd")
    cz.append(kula(S, SZ.na_dloni(-0.03, 0.02, 0.0), 0.1, "jd", skala=(1.0, 0.9, 0.3), segm=8, n=8))
    return SP.rzecz("rekawice", "Rękawice Wędkarskie bez Palców", "Fingerless Fishing Gloves", (595, 60, 850, 250),
                    {S: _s("LeftHand", 1000, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def szperacz_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"y": [0.715, 0.74], "ton": "sj"}, {"y": [0.79, 0.815], "ton": "sj"}])]
    for x, dl, ton in ((-0.5, 0.2, "r"), (-0.17, 0.27, "r"), (0.2, 0.22, "n"), (0.52, 0.18, "r")):      # pływaki
        q = P.punkt(x, wys=0.05, y=0.68)
        cz.append(stozek(S, q, (q[0], q[1] - dl, q[2]), 0.02, "sd", segm=4))
        cz.append(kula(S, (q[0], q[1] - dl - 0.06, q[2]), 0.085, ton, skala=(1.0, 1.2, 1.0), segm=8, n=5,
                       tony=[{"ny": [-1.0, -0.1], "ton": "b"}]))
    return SP.rzecz("pas", "Pas z Pływakami", "Bobber Belt", (870, 80, 1110, 240),
                    {S: _s("LowerTorso", 1500)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def szperacz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "w", "wj", "c")
    cz[0]["tony"][0:0] = [{"y": [0.46, 0.52], "ton": "wd"}]
    cz.append(kula(SG, (BX + 0.02, 0.33, 0.285), 0.09, "jd", skala=(1.0, 1.0, 0.25), segm=8, n=8))        # łata
    cz += SZ.stopa(SS, "w", "wj", "c", rodzaj="but", podeszwa="wd")
    cz.append(kula(SS, (BX + 0.12, 0.2, 0.62), 0.06, "c", skala=(1.0, 0.6, 0.6), segm=8, n=5))             # dziura
    return SP.rzecz("buty", "Kalosze z Dziurą", "Leaky Wellies", (1130, 50, 1365, 265),
                    {SG: _s("LeftLowerLeg", 900, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def szperacz():
    return SP.zestaw("Zwiadowca, Bagno", [szperacz_helm(), szperacz_klata(), szperacz_rekawice(), szperacz_pas(),
                                          szperacz_buty()])


# =========================================================================== TRZCINOWY WŁÓCZĘGA (Zwiadowca, Bagno)
# Stożkowy kapelusz z trzciny z kiełkiem, kamizelka z liści pałki wodnej, rękawice z sitowia, pleciony pas z pałkami,
# łapcie z sitowia.
PT = {"a": "C9A75A", "ad": "9A7A36", "aj": "E4C988", "c": "3A2E14",                                  # trzcina
      "z": "5E9A3C", "zd": "3F6E28", "zj": "86BE58", "p": "7A4A26", "pj": "9C6638",                    # liście, pałki
      "s": "A9834F", "sd": "775A30", "sj": "CBA670", "u": "F0A6B4"}
TW = Zestaw("bagno_trzcinowy", "Trzcinowy Włóczęga", "zwiadowca", ARK_Z, PT)


def _palka(S, p0, p1, r=0.07):
    """Pałka wodna: łodyga p0→p1 i brązowa kolba na końcu."""
    k = tuple(p0[i] + (p1[i] - p0[i]) * 0.55 for i in range(3))
    return [loft(S, [p0, p1], 0.02, 0.02, "zd", segm=5, kopula=0.5, bez_decymacji=True),
            loft(S, [k, tuple(p0[i] + (p1[i] - p0[i]) * 0.95 for i in range(3))], r, r, "p", segm=8, kopula=0.9,
                 tony=[{"ny": [0.3, 1.0], "ton": "pj"}], bez_decymacji=True)]


def trzcinowy_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "a", "aj", "ad", wstega=None, rondo=1.62,
                     czubek=((0.0, 3.2, 0.0, 1.0), (0.0, 3.5, -0.03, 0.66), (0.0, 3.82, -0.05, 0.3), (0.0, 4.0, -0.06, 0.04)))
    cz[1]["tony"][0:0] = [{"y": [y, y + 0.035], "ton": "ad"} for y in (3.3, 3.45, 3.6, 3.75)]          # plecionka
    for dx, dz, h in ((0.0, 0.0, 0.34), (0.12, 0.03, 0.24), (-0.11, -0.02, 0.22)):                      # kiełek
        cz.append(SZ.lisc(S, (0, 3.95, -0.06), (dx * 1.6, 3.98 + h, -0.06 + dz), 0.11, "zj", grub=0.03))
    return TW.rzecz("helm", "Kapelusz z Trzciny", "Reed Hat", (40, 300, 310, 520),
                    {S: _s("Head", 3600)}, cz, uszy=TW.uszy, **HAT_KW)


def trzcinowy_klata():
    S = "Klata"
    K = SZ.Kirys(S, "z", "zj", rabek="s", kolnierz="zd", n=3.6, tony=[{"y": [1.0, 1.1], "ton": "s"}])
    cz = [K.bryla()]
    for tyl in (False, True):                                                 # liście: pionowe żyłki
        for x in (-0.55, -0.28, 0.28, 0.55):
            cz.append(K.zyla(S, [(x, 1.82), (x * 0.92, 1.5), (x, 1.14)], "zd", s0=0.02, grub=0.014, tyl=tyl))
    for zn in (1, -1):                                                        # pałki wodne na piersi
        cz += _palka(S, K.punkt(0.22 * zn, 1.2, 0.03), K.punkt(0.3 * zn, 1.86, 0.06), 0.065)
    cz += fredzle(S, K, 0.97, "z", dl=0.2, r=0.1, jasny="zj")
    return TW.rzecz("klata", "Kamizelka z Pałki Wodnej", "Cattail Vest", (345, 320, 545, 530),
                    {S: _s("UpperTorso", 3500)}, cz, zakrywa=["UpperTorso"])


def trzcinowy_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="s", mankiet_cien="sd")
    for dx in (-0.15, 0.0, 0.15):
        cz.append(loft(S, [SZ.na_dloni(dx, -0.16, 0.0), SZ.na_dloni(dx, 0.14, 0.0)], 0.014, 0.03, "z", segm=4,
                       szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    cz.append(loft(S, [SZ.na_dloni(-0.24, -0.02, -0.03), SZ.na_dloni(0.0, -0.02, 0.02), SZ.na_dloni(0.24, -0.02, -0.03)],
                   0.02, 0.03, "sd", segm=4, szer=(0, 1, 0), kopula=0.5, bez_decymacji=True))
    return TW.rzecz("rekawice", "Rękawice z Sitowia", "Bulrush Gloves", (598, 330, 850, 520),
                    {S: _s("LeftHand", 1100, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def trzcinowy_pas():
    S = "Pas"
    P = SZ.Pas(S, "a", brzeg="ad")
    cz = [P.bryla(tony=[{"kat": [k, k + 9], "ton": "ad"} for k in range(0, 360, 20)])]                 # warkocz
    q = P.punkt(0.52, wys=0.06)
    for dx, h in ((-0.05, 0.42), (0.07, 0.34)):
        cz += _palka(S, (q[0] + dx, 0.7, q[2]), (q[0] + dx * 1.8, 0.7 + h, q[2] + 0.06), 0.055)
    for dx in (-0.14, 0.15):
        cz.append(stozek(S, (q[0], 0.72, q[2]), (q[0] + dx, 1.0, q[2] + 0.05), 0.04, "z", segm=5))
    return TW.rzecz("pas", "Pas z Pałek", "Cattail Belt", (875, 330, 1110, 500),
                    {S: _s("LowerTorso", 1600)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def trzcinowy_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "a", "aj", "c", rodzaj="but", podeszwa="ad")
    cz[0]["tony"][0:0] = [{"kat": [k, k + 10], "ton": "ad"} for k in range(0, 360, 30)]                 # plecionka
    return TW.rzecz("buty", "Łapcie z Sitowia", "Bulrush Slippers", (1135, 345, 1365, 510),
                    {SS: _s("LeftFoot", 1000, para="x")}, cz, zakrywa=STOPY_ZAKRYWA, glowna=SS)


def trzcinowy():
    return TW.zestaw("Zwiadowca, Bagno", [trzcinowy_helm(), trzcinowy_klata(), trzcinowy_rekawice(), trzcinowy_pas(),
                                          trzcinowy_buty()])


# =========================================================================== ŁOWCA WAŻEK (Zwiadowca, Bagno)
# Skórzana pilotka z goglami na czole, oliwkowa pikowana kurtka ze skrzydełkami ważki, rękawice łapacza, pas
# z siateczką, turkusowe buty skoczka.
PW = {"b": "8A5630", "bd": "5E3A1F", "bj": "AC7444", "c": "2A1B10", "m": "A9B0B4", "md": "767E82",   # skóra, stal
      "t": "5CC4C4", "td": "3A8E90", "tj": "A2E6E2",                                                # szkła, buty
      "o": "8A8A3A", "od": "646426", "oj": "A8A856",                                                # kurtka
      "g": "5E8A66", "gd": "3F6247", "gj": "7BA883", "k": "D9B36A", "w": "CFE9F2", "wj": "E9D6F2",
      "n": "E8E8DE", "u": "F0A6B4"}
LW = Zestaw("bagno_lowca_wazek", "Łowca Ważek", "zwiadowca", ARK_Z, PW, uszy="b")


def lowca_wazek_helm():
    # ikona: same gogle na skórzanym pasku (bez czapki) — pasek dookoła głowy, gogle na czole
    S = "Helm"
    cz = [SZ.obrecz(S, "b", y0=3.0, y1=3.27, jasny="bj",
                    tony=[{"y": [3.0, 3.045], "ton": "bd"}, {"y": [3.225, 3.27], "ton": "bd"}])]
    for zn in (1, -1):                                                        # gogle na czole
        q = SZ.czolo_pkt(0.37 * zn, 3.2, 0.07)
        cz.append(kula(S, q, 0.25, "m", skala=(1.0, 1.0, 0.5), segm=12, n=6, tony=[{"ny": [-1.0, -0.2], "ton": "md"}]))
        cz.append(kula(S, (q[0], q[1], q[2] + 0.08), 0.18, "t", skala=(1.0, 1.0, 0.45), segm=10, n=6,
                       tony=[{"ny": [0.2, 1.0], "ton": "tj"}]))
        cz.append(kula(S, (q[0] - 0.06 * zn, q[1] + 0.07, q[2] + 0.155), 0.045, "tj", skala=(1.0, 1.0, 0.4), segm=6, n=4))
    cz.append(kula(S, SZ.czolo_pkt(0.0, 3.2, 0.07), 0.085, "md", segm=6, n=5))                           # mostek
    for zn in (1, -1):                                                        # sprzączki paska po bokach
        q = SZ.kopula_pkt(90 - 90 * zn, 0.0, 0.05, a=1.21, b=1.09)
        cz.append(kula(S, (q[0], 3.135, q[2]), 0.075, "m", skala=(0.5, 1.2, 1.0), segm=6, n=4))
    return LW.rzecz("helm", "Gogle Ważki", "Dragonfly Goggles", (60, 590, 280, 810),
                    {S: _s("Head", 3000)}, cz, uszy=LW.uszy, **OPASKA_KW)


def lowca_wazek_klata():
    S = "Klata"
    K = SZ.Kirys(S, "o", "oj", rabek="od", kolnierz="od", n=3.2,
                 tony=[{"y": [y, y + 0.025], "ton": "od"} for y in (1.2, 1.4, 1.6)])                   # pikowanie
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.86), (0.0, 1.5), (0.0, 1.0)], "m", s0=0.022, grub=0.016))               # zamek
    for zn in (1, -1):                                                        # skrzydełka ważki na plecach
        cz.append(kula(S, (0.95 * zn, 2.02, -1.02), 0.5, "w", skala=(1.0, 0.3, 0.05), rot=(0, 0, 24 * zn), segm=10,
                       n=5, tony=[{"ny": [0.2, 1.0], "ton": "wj"}]))
        cz.append(kula(S, (0.9 * zn, 1.82, -1.04), 0.4, "w", skala=(1.0, 0.28, 0.05), rot=(0, 0, 2 * zn), segm=10,
                       n=5))
        cz.append(loft(S, [(0.2 * zn, 1.78, -0.74), (0.42 * zn, 1.88, -0.98)], 0.035, 0.035, "od", segm=5, kopula=0.5,
                       bez_decymacji=True))
    return LW.rzecz("klata", "Kurtka ze Skrzydełkami", "Winged Jacket", (310, 585, 580, 815),
                    {S: _s("UpperTorso", 3400)}, cz, zakrywa=["UpperTorso"])


def lowca_wazek_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="b", mankiet_cien="bd")
    cz.append(kula(S, SZ.na_dloni(0.0, 0.03, 0.0), 0.13, "gd", skala=(1.0, 0.8, 0.3), segm=8, n=8))
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, SZ.na_dloni(dx, -0.19, -0.03), 0.07, "k", segm=6, n=5))                       # palce
    return LW.rzecz("rekawice", "Rękawice Łapacza", "Catcher's Gloves", (600, 610, 850, 800),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def lowca_wazek_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()] + P.klamra("m", "md")
    cz.append(kula(S, P.przod(0.03), 0.12, "m", skala=(1.15, 1.0, 0.3), segm=6, n=8, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    q = P.punkt(0.52, wys=0.1)                                                # siateczka z lewego boku
    cz.append(SZ.luk_plaski(S, (q[0], 0.55, q[2]), 0.14, 0, 359, 0.03, "bd", grub=0.03, ostre=False))
    cz.append(stozek(S, (q[0], 0.55, q[2]), (q[0] + 0.03, 0.22, q[2] + 0.02), 0.13, "n", segm=8))
    return LW.rzecz("pas", "Pas z Siateczką", "Bug Net Belt", (865, 625, 1100, 810),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def lowca_wazek_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "t", "tj", "c", mankiet="td")
    cz[0]["tony"][0:0] = [{"y": [0.2, 0.26], "ton": "k"}]                      # pasek z klamrą
    cz += SZ.stopa(SS, "t", "tj", "c", rodzaj="but", podeszwa="bd")
    cz.append(loft(SS, [(BX - 0.2, 0.24, 0.42), (BX, 0.3, 0.46), (BX + 0.2, 0.24, 0.42)], 0.03, 0.045, "k", segm=5,
                   szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    return LW.rzecz("buty", "Buty Skoczka", "Hopper Boots", (1140, 595, 1365, 810),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def lowca_wazek():
    return LW.zestaw("Zwiadowca, Bagno", [lowca_wazek_helm(), lowca_wazek_klata(), lowca_wazek_rekawice(),
                                          lowca_wazek_pas(), lowca_wazek_buty()])


# =========================================================================== STRÓJ RECHOTKA (Zwiadowca, Bagno, epicki)
# Żabi kaptur z wyłupiastymi oczami, kamizelka z liści grzybieni z kwiatem, płetwiaste rękawice z przyssawkami, pas
# z muszelek z sakiewką, płetwiaste buty.
PR = {"z": "5FAF4A", "zd": "3E7E34", "zj": "8DD468", "c": "1E3A1C", "j": "C8E69A",                    # żaba
      "y": "F2C83A", "k": "1A1A14", "f": "FFFFFF", "fj": "F6D95A",                                    # oczy, kwiat
      "b": "8A5630", "bd": "5E3A1F", "bj": "AC7444", "m": "F1E3D2", "md": "D9BFA8", "u": "F0A6B4"}
RE = Zestaw("bagno_rechotek", "Strój Rechotka", "zwiadowca", ARK_Z, PR, rzadkosc="epicki", uszy="z")


def rechotek_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "z", "zj", "c", rant="j", szpic=0.0)
    for zn in (1, -1):                                                        # wyłupiaste oczy na czubku
        cz.append(kula(S, (0.5 * zn, 3.78, 0.3), 0.3, "z", segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
        cz.append(kula(S, (0.52 * zn, 3.82, 0.5), 0.19, "y", skala=(1.0, 1.0, 0.6), segm=10, n=6))
        cz.append(kula(S, (0.53 * zn, 3.83, 0.6), 0.1, "k", skala=(1.0, 1.0, 0.5), segm=8, n=5))
        cz.append(kula(S, (0.22 * zn, 3.45, 1.02), 0.04, "zd", segm=6, n=5))                             # nozdrza
    return RE.rzecz("helm", "Żabi Kaptur z Oczkami", "Froggy Hood", (55, 855, 285, 1100),
                    {S: _s("Head", 4600)}, cz, uszy=RE.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def rechotek_klata():
    S = "Klata"
    K = SZ.Kirys(S, "zd", "z", rabek="c", kolnierz="z", n=3.6)
    cz = [K.bryla()]
    for x, y, r, tyl in ((-0.36, 1.66, 0.34, False), (0.34, 1.5, 0.36, False), (-0.2, 1.24, 0.34, False),
                         (0.36, 1.1, 0.28, False), (0.3, 1.62, 0.36, True), (-0.32, 1.38, 0.36, True),
                         (0.18, 1.12, 0.3, True)):                            # liście grzybieni
        cz.append(K.guz(S, x, y, r, "z", tyl=tyl, plaski=0.22, segm=12, n=5, tony=[{"ny": [0.3, 1.0], "ton": "zj"}]))
    q = K.punkt(0.34, 1.52, 0.09)                                             # kwiat
    for k in range(0, 360, 60):
        kr = math.radians(k)
        cz.append(kula(S, (q[0] + 0.1 * math.cos(kr), q[1] + 0.1 * math.sin(kr), q[2]), 0.075, "f",
                       skala=(1.0, 1.0, 0.5), segm=6, n=5))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.03), 0.06, "fj", segm=6, n=5))
    cz += fredzle(S, K, 0.98, "z", dl=0.2, r=0.12, jasny="zj")
    return RE.rzecz("klata", "Kamizelka z Liści Grzybieni", "Lily Pad Vest", (335, 860, 560, 1105),
                    {S: _s("UpperTorso", 3700)}, cz, zakrywa=["UpperTorso"])


def rechotek_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "z", "zj", "zd", mankiet="zd", mankiet_cien="c", pasy=False)
    for dx in (-0.2, 0.0, 0.2):                                               # przyssawki na palcach
        cz.append(kula(S, SZ.na_dloni(dx, -0.2, -0.02), 0.085, "zj", segm=8, n=5))
    for dx in (-0.1, 0.1):                                                    # błona
        cz.append(kula(S, SZ.na_dloni(dx, -0.14, -0.05), 0.09, "zd", skala=(1.0, 0.9, 0.3), segm=6, n=5))
    return RE.rzecz("rekawice", "Płetwiaste Rękawice z Przyssawkami", "Webbed Sucker Gloves", (590, 880, 855, 1085),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def rechotek_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    for x in (-0.6, -0.36, -0.12, 0.12, 0.36):                                # muszelki
        q = P.punkt(x, wys=0.03)
        cz.append(kula(S, q, 0.095, "m", skala=(1.0, 1.0, 0.45), segm=8, n=5, tony=[{"ny": [-1.0, -0.2], "ton": "md"}]))
    q = P.punkt(0.62, wys=0.1)                                                # sakiewka
    cz.append(kula(S, (q[0], 0.7, q[2]), 0.15, "b", skala=(0.9, 1.1, 0.7), segm=10, n=7, tony=[{"ny": [0.3, 1.0], "ton": "bj"}]))
    cz.append(kula(S, (q[0], 0.72, q[2] + 0.1), 0.035, "md", segm=6, n=5))
    return RE.rzecz("pas", "Pas z Muszelek", "Seashell Belt", (870, 895, 1110, 1060),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def rechotek_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "z", "zj", "c")
    cz += SZ.stopa(SS, "z", "zj", "c", rodzaj="lapa", podeszwa="zd")
    cz.append(kula(SS, (BX, 0.06, 0.8), 0.4, "zj", skala=(1.0, 0.1, 0.75), segm=12, n=4,
                   tony=[{"ny": [-1.0, -0.2], "ton": "zd"}]))                  # płetwa
    return RE.rzecz("buty", "Płetwiaste Buty", "Flipper Boots", (1120, 865, 1372, 1100),
                    {SG: _s("LeftLowerLeg", 900, para="x"), SS: _s("LeftFoot", 1200, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def rechotek():
    return RE.zestaw("Zwiadowca, Bagno", [rechotek_helm(), rechotek_klata(), rechotek_rekawice(), rechotek_pas(),
                                          rechotek_buty()])


ARK_M = "bagno_3_mag.jpg"
SZATA_PRZECHODZI = ["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"]
SZATA_KW = dict(zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)
CZUBEK = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.75, -0.08, 0.66), (0.08, 4.22, -0.26, 0.4), (0.26, 4.58, -0.56, 0.2),
          (0.5, 4.74, -0.9, 0.03))


def na_kapeluszu(czubek, y, kat, wys=0.0):
    """Punkt na stożku kapelusza na wysokości y (do najwyższego punktu czubka): kat 0° = +X, 90° = tył, 270° = przód."""
    import numpy as np
    ys = [q[1] for q in czubek]
    n = ys.index(max(ys)) + 1
    x0, z0, r = (float(np.interp(y, ys[:n], [q[i] for q in czubek[:n]])) for i in (0, 2, 3))
    k = math.radians(kat)
    return (x0 + (r + wys) * math.cos(k), y, z0 - (r * 0.94 + wys) * math.sin(k))


def szata_dodatki(ton, jasny, rant, spod, pas_przod=None):
    """Dół szaty i rękawy do kirysu „Szata” (siatki: `szata_siatki`)."""
    return (SZ.dol_szaty("Szata_Dol", ton, jasny, rant=rant, spod=spod, pas_przod=pas_przod) +
            SZ.rekaw("Rekaw", ton, jasny, rant=rant, spod=spod) + SZ.rekaw_gora("Rekaw_Gora", ton, jasny, spod))


def szata_siatki(budzet=3000):
    return {"Szata": _s("UpperTorso", budzet), "Szata_Dol": _s("LowerTorso", 900),
            "Rekaw": _s("LeftLowerArm", 700, para="x"), "Rekaw_Gora": _s("LeftUpperArm", 600, para="x")}


def sloik(S, P, x, ton, jasny, wieczko, sznur, dz=0.2, r=0.115, h=0.2):
    """Słoik na sznurku z boku pasa, przed udem. Zwraca (części, środek słoika)."""
    p = P.punkt(x, wys=0.0)
    X, Z = p[0], p[2] + dz
    cz = [loft(S, [(X, 0.7, p[2] + 0.04), (X, 0.64, Z - 0.02), (X, 0.6, Z)], 0.018, 0.018, sznur, segm=5,
               kopula=0.5, bez_decymacji=True),
          walec(S, (X, 0.36, Z), r, h, ton, tony=[{"ny": [0.3, 1.0], "ton": jasny}], segm=12),
          walec(S, (X, 0.36 + h - 0.005, Z), r * 0.83, 0.05, wieczko, segm=12)]
    return cz, (X, 0.36 + h / 2.0, Z)


# =========================================================================== CZARODZIEJ WĘDKARZ (Mag, Bagno)
# Fioletowy kapelusz z przynętami na wstędze, kamizelka wędkarska z kieszeniami, rękawice-łapki z haczykami, pas
# z pudełkiem na haczyki, kalosze w gwiazdki.
PWE = {"a": "7B5EA8", "ad": "574083", "aj": "9D82C6", "c": "2A1F3A", "b": "B4763A", "bd": "865224",
       "r": "D8452E", "g": "7CC04A", "n": "4E9AD0", "m": "A9B0B4", "md": "767E82", "y": "F2D45A",
       "k": "E0C29A", "kd": "B89868", "kj": "F2DDB8", "p": "F08C8C",
       "s": "9A5E34", "sd": "6C3E1E", "sj": "BC7E4C", "x": "C8683A", "u": "F0A6B4"}
WE = Zestaw("bagno_wedkarz", "Czarodziej Wędkarz", "mag", ARK_M, PWE)


def wedkarz_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "a", "aj", "ad", wstega="b")
    for kat, ton in ((226, "r"), (255, "g"), (285, "n"), (314, "r")):         # przynęty na wstędze
        q = na_kapeluszu(CZUBEK, 3.5, kat, 0.05)
        cz.append(kula(S, q, 0.1, ton, skala=(0.6, 1.25, 0.5), segm=8, n=5, tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
        cz.append(stozek(S, (q[0], q[1] - 0.1, q[2]), (q[0], q[1] - 0.2, q[2] + 0.03), 0.025, "m", segm=4))
    return WE.rzecz("helm", "Kapelusz z Przynętami", "Lure Hat", (20, 35, 275, 270),
                    {S: _s("Head", 3800)}, cz, uszy=WE.uszy, **HAT_KW)


def wedkarz_klata():
    S = "Klata"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="ad", n=3.4)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.86), (0.0, 1.5), (0.0, 1.0)], "m", s0=0.022, grub=0.016))               # zamek
    for x, y, r in ((-0.38, 1.62, 0.15), (0.38, 1.62, 0.15), (-0.38, 1.22, 0.19), (0.38, 1.22, 0.19)):   # kieszenie
        cz.append(K.guz(S, x, y, r, "ad", plaski=0.3, segm=8, n=6))
        cz.append(K.guz(S, x, y + r * 0.5, r * 0.75, "aj", plaski=0.3, segm=8, n=6, wys=0.02))
        cz.append(kula(S, K.punkt(x, y + r * 0.2, 0.06), 0.03, "m", segm=6, n=4))
    for x, y in ((-0.4, 1.66), (0.1, 1.5), (0.42, 1.3), (-0.22, 1.2), (0.3, 1.74)):                        # gwiazdki
        cz.append(K.guz(S, x, y, 0.055, "y", tyl=True, plaski=0.35, segm=5, n=4))
    return WE.rzecz("klata", "Kamizelka Wędkarska w Gwiazdki", "Starry Fishing Vest", (320, 30, 530, 250),
                    {S: _s("UpperTorso", 3500)}, cz, zakrywa=["UpperTorso"])


def wedkarz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet="kd", mankiet_cien="c", pasy=False)
    cz.append(kula(S, SZ.na_dloni(0.0, 0.02, 0.0), 0.12, "p", skala=(1.0, 0.85, 0.3), segm=8, n=6))       # poduszki
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, SZ.na_dloni(dx, -0.17, -0.02), 0.06, "p", skala=(1.0, 1.0, 0.4), segm=6, n=5))
    for dz in (-0.12, 0.12):                                                  # haczyki przy mankiecie
        cz.append(stozek(S, (RX + 0.33, 1.0, dz), (RX + 0.37, 0.84, dz), 0.03, "m", segm=4))
    return WE.rzecz("rekawice", "Rękawice z Haczykami", "Hooked Paw Gloves", (600, 50, 805, 240),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def wedkarz_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla()] + P.klamra("m", "md")
    q = P.punkt(0.55, wys=0.1)                                                # pudełko na haczyki
    cz.append(kula(S, (q[0], 0.64, q[2]), 0.16, "x", skala=(1.1, 0.75, 0.75), segm=8, n=7,
                   tony=[{"ny": [-1.0, -0.05], "ton": "m"}]))
    cz.append(loft(S, [(q[0] - 0.07, 0.75, q[2]), (q[0], 0.8, q[2]), (q[0] + 0.07, 0.75, q[2])], 0.018, 0.018, "md",
                   segm=5, kopula=0.5, bez_decymacji=True))
    return WE.rzecz("pas", "Pas z Pudełkiem Haczyków", "Tackle Box Belt", (860, 65, 1110, 215),
                    {S: _s("LowerTorso", 1600)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def wedkarz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="ad")
    for dx, y in ((-0.1, 0.4), (0.1, 0.3), (-0.05, 0.2)):                     # gwiazdki
        cz.append(kula(SG, (BX + dx, y, 0.285), 0.05, "y", skala=(1.0, 1.0, 0.3), segm=5, n=4))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", podeszwa="ad")
    cz.append(kula(SS, (BX - 0.08, 0.21, 0.6), 0.05, "y", skala=(1.0, 0.5, 1.0), segm=5, n=4))
    return WE.rzecz("buty", "Kalosze w Gwiazdki", "Starry Wellies", (1150, 35, 1370, 255),
                    {SG: _s("LeftLowerLeg", 900, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def wedkarz():
    return WE.zestaw("Mag, Bagno", [wedkarz_helm(), wedkarz_klata(), wedkarz_rekawice(), wedkarz_pas(),
                                    wedkarz_buty()])


# =========================================================================== ZARODNIKARZ (Mag, Bagno)
# Płaski zielony kapelusz kani w jasne kropki, szata z mchu, rękawiczki owinięte grzybnią, drewniany pas z fiolkami
# zarodników, pantofle z purchawką.
PZA = {"g": "4E9A4A", "gd": "2F6E34", "gj": "78C266", "k": "E8EDCB", "b": "E9E2C4", "c": "1F2E18",
       "a": "7FA35A", "ad": "577A38", "aj": "A2C478", "m": "5E8A2E", "mj": "8CB848",
       "w": "EFE9DA", "wd": "CBC2AC", "wj": "FFFFFF",
       "s": "B59A6A", "sd": "86703F", "f": "6FDC8A", "fj": "B4F2C0", "o": "B98A52", "l": "5E9A3C", "ld": "3F6E28",
       "p": "8A6238", "pd": "5E4022", "pj": "A87C4C", "q": "D9BC8C", "qj": "EED8AE", "u": "F0A6B4"}
ZA = Zestaw("bagno_zarodnikarz", "Zarodnikarz", "mag", ARK_M, PZA, uszy="g")
KANIA = ((0.0, 3.2, 0.0, 1.08), (0.0, 3.42, -0.02, 1.0), (0.0, 3.6, -0.03, 0.74), (0.0, 3.71, -0.04, 0.34),
         (0.0, 3.74, -0.04, 0.04))


def zarodnikarz_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "g", "gj", "b", wstega=None, rondo=1.62, czubek=KANIA, przechyl=5.0)
    for y, kat, r in ((3.4, 270, 0.14), (3.38, 315, 0.12), (3.38, 225, 0.12), (3.4, 0, 0.13), (3.4, 180, 0.13),
                      (3.4, 90, 0.14), (3.6, 290, 0.1), (3.6, 250, 0.1), (3.6, 40, 0.1), (3.6, 140, 0.1)):
        cz.append(kula(S, na_kapeluszu(KANIA, y, kat, -0.02), r, "k", skala=(1.0, 0.8, 1.0), segm=8, n=5))
    for kat in (245, 295, 340, 200, 20, 160, 65, 115):                        # kropki na rondzie
        k = math.radians(kat)
        cz.append(kula(S, (1.3 * math.cos(k), 3.255, -0.04 - 1.22 * math.sin(k)), 0.12, "k", skala=(1.0, 0.4, 1.0),
                       segm=8, n=4))
    return ZA.rzecz("helm", "Kapelusz Kania", "Parasol Mushroom Hat", (15, 335, 280, 500),
                    {S: _s("Head", 4000)}, cz, uszy=ZA.uszy, **HAT_KW)


def zarodnikarz_klata():
    S = "Szata"
    K = SZ.Kirys(S, "a", "aj", rabek="m", kolnierz="m", n=3.2)
    cz = [K.bryla()]
    for i in range(10):                                                       # kołnierz z mchu
        k = 2.0 * math.pi * i / 10.0
        cz.append(kula(S, (math.cos(k) * 0.72, 1.85, math.sin(k) * 0.6), 0.15, "mj", skala=(1.0, 0.78, 1.0), segm=8,
                       n=4, tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    for x, y, r, tyl in ((-0.4, 1.5, 0.17, False), (0.42, 1.3, 0.16, False), (-0.3, 1.12, 0.14, False),
                         (0.36, 1.62, 0.13, False), (0.3, 1.5, 0.18, True), (-0.36, 1.24, 0.17, True)):   # kępy mchu
        cz.append(K.guz(S, x, y, r, "m", tyl=tyl, plaski=0.45, segm=8, n=5))
    cz.append(K.zyla(S, [(0.0, 1.8), (0.0, 1.4), (0.0, 1.0)], "ad", s0=0.03, grub=0.016))
    cz += szata_dodatki("a", "aj", rant="m", spod="c", pas_przod="ad")
    return ZA.rzecz("klata", "Szata z Mchu", "Moss Robe", (305, 295, 550, 550), szata_siatki(), cz, **SZATA_KW)


def zarodnikarz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "wj", "wd", mankiet="wd", mankiet_cien="c")
    cz[0]["tony"][0:0] = [{"y": [y, y + 0.02], "ton": "wd"} for y in (0.9, 0.84)]                        # owijka
    cz.append(stozek(S, (RX + 0.3, 1.0, 0.1), (RX + 0.36, 0.86, 0.14), 0.03, "wd", segm=4))
    return ZA.rzecz("rekawice", "Rękawiczki z Grzybni", "Mycelium Gloves", (585, 330, 830, 490),
                    {S: _s("LeftHand", 1000, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def zarodnikarz_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla(tony=[{"kat": [k, k + 6], "ton": "sd"} for k in range(0, 360, 36)])] + P.klamra("l", "ld")
    for x in (0.3, 0.46, 0.62):                                               # fiolki zarodników
        q = P.punkt(x, wys=0.13)
        cz.append(walec(S, (q[0], 0.44, q[2]), 0.05, 0.2, "f", tony=[{"ny": [0.3, 1.0], "ton": "fj"}], segm=8))
        cz.append(walec(S, (q[0], 0.635, q[2]), 0.04, 0.05, "o", segm=8))
    q = P.punkt(-0.55, wys=0.05)
    for dx, dy in ((-0.1, -0.2), (0.03, -0.26), (0.13, -0.18)):               # listki
        cz.append(SZ.lisc(S, (q[0], 0.7, q[2]), (q[0] + dx, 0.7 + dy, q[2] + 0.04), 0.1, "l", grub=0.028))
    return ZA.rzecz("pas", "Pas z Fiolkami Zarodników", "Spore Vial Belt", (855, 335, 1105, 505),
                    {S: _s("LowerTorso", 1800)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zarodnikarz_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "p", "pj", "c", rodzaj="but", podeszwa="pd")
    cz.append(kula(SS, (BX, 0.3, 0.5), 0.15, "q", segm=10, n=6, tony=[{"ny": [0.3, 1.0], "ton": "qj"}]))   # purchawka
    return ZA.rzecz("buty", "Pantofle z Purchawek", "Puffball Slippers", (1135, 340, 1385, 500),
                    {SS: _s("LeftFoot", 1100, para="x")}, cz, zakrywa=STOPY_ZAKRYWA, glowna=SS)


def zarodnikarz():
    return ZA.zestaw("Mag, Bagno", [zarodnikarz_helm(), zarodnikarz_klata(), zarodnikarz_rekawice(),
                                    zarodnikarz_pas(), zarodnikarz_buty()])


# =========================================================================== ŚWIETLIKARZ (Mag, Bagno)
# Granatowa szlafmyca z latarenką na czubku, peleryna w złote gwiazdki, czarne mitenki z siatki, pas ze słoikiem
# świetlików, filcowe buty z dzwoneczkami.
PSW = {"a": "3F4E8C", "ad": "2B3766", "aj": "5A6BB0", "c": "151A30", "y": "F2CE5A", "yj": "FFE9A0",
       "m": "3A3A44", "md": "22222A", "k": "2A2A30", "kd": "17171C", "kj": "4A4A56",
       "s": "2E2E38", "sd": "1C1C24", "st": "9AA2A8", "std": "6A7278", "f": "CFE8A0", "fj": "F6F7B0", "o": "B98A52",
       "g": "D8A93A", "gj": "F2CE6A", "u": "F0A6B4"}
SW = Zestaw("bagno_swietlikarz", "Świetlikarz", "mag", ARK_M, PSW)
SZLAFMYCA = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.7, -0.06, 0.7), (0.08, 4.12, -0.14, 0.46), (0.36, 4.48, -0.2, 0.27),
             (0.76, 4.66, -0.22, 0.14), (1.12, 4.56, -0.22, 0.04))


def swietlikarz_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "a", "aj", "ad", wstega=None, czubek=SZLAFMYCA)
    X, Z = 1.14, -0.22                                                        # latarenka na czubku
    cz.append(loft(S, [(1.12, 4.56, Z), (X, 4.44, Z)], 0.015, 0.015, "md", segm=5, kopula=0.5, bez_decymacji=True))
    cz.append(stozek(S, (X, 4.34, Z), (X, 4.46, Z), 0.12, "m", segm=8))
    cz.append(walec(S, (X, 4.12, Z), 0.09, 0.22, "y", tony=[{"kat": [k, k + 14], "ton": "m"} for k in range(0, 360, 90)],
                    segm=12))
    cz.append(walec(S, (X, 4.09, Z), 0.105, 0.035, "m", segm=12))
    return SW.rzecz("helm", "Szlafmyca z Latarenką", "Lantern Nightcap", (15, 580, 275, 815),
                    {S: _s("Head", 3900)}, cz, uszy=SW.uszy, **HAT_KW)


def swietlikarz_klata():
    S = "Klata"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="ad", n=3.2)
    cz = [K.bryla()]
    for x, y in ((-0.42, 1.62), (0.4, 1.7), (-0.2, 1.32), (0.3, 1.24), (0.5, 1.46), (-0.5, 1.16)):       # gwiazdki
        cz.append(K.guz(S, x, y, 0.055, "y", plaski=0.35, segm=5, n=4))
    cz.append(K.zyla(S, [(-0.4, 1.82), (-0.2, 1.77), (0.0, 1.75), (0.2, 1.77), (0.4, 1.82)], "y", s0=0.028, grub=0.02))
    cz.append(kula(S, K.punkt(0.0, 1.75, 0.03), 0.075, "y", segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "yj"}]))
    P = SZ.Plaszcz(ton="a", jasny="aj", rant="ad")                            # peleryna z fałdami, kołysze się
    cz += P.czesci()
    cz.append(SZ.zwoj_kaptura(S, "a", "aj"))                                  # opuszczony kaptur na karku
    for i, t in ((0, 0.34), (1, 0.66), (1, 0.16), (2, 0.42), (3, 0.24), (3, 0.72), (4, 0.4), (5, 0.18), (5, 0.62),
                 (6, 0.36), (2, 0.86), (4, 0.88)):                            # gwiazdki na pelerynie
        cz.append(kula(P.siatka(t), P.punkt(i, t, -0.012), 0.05, "y", segm=5, n=4))
    siatki = {S: _s("UpperTorso", 3000)}
    siatki.update(P.siatki())
    return SW.rzecz("klata", "Peleryna Nocnego Łowcy", "Night Hunter's Cape", (310, 580, 550, 825),
                    siatki, cz, zakrywa=["UpperTorso"])


def swietlikarz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet="kd", mankiet_cien="c", pasy=False)
    cz[0]["tony"][0:0] = ([{"kat": [k, k + 5], "ton": "kj"} for k in range(0, 360, 30)] +
                          [{"y": [y, y + 0.015], "ton": "kj"} for y in (0.74, 0.8, 0.86, 0.92)])         # siatka
    for dx in (-0.16, 0.0, 0.16):                                             # odkryte palce
        cz.append(kula(S, SZ.na_dloni(dx, -0.2, -0.03), 0.07, "u", segm=6, n=5))
    return SW.rzecz("rekawice", "Mitenki z Siatki", "Mesh Mitts", (590, 615, 830, 775),
                    {S: _s("LeftHand", 1200, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def swietlikarz_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla()] + P.klamra("st", "std")
    sl, (X, Y, Z) = sloik(S, P, 0.5, "f", "fj", "o", "sd", dz=0.16)
    cz += sl
    for dx, dy, dz in ((0.06, 0.04, 0.1), (-0.07, -0.03, 0.09), (0.0, -0.06, 0.115), (-0.02, 0.06, 0.112)):   # świetliki
        cz.append(kula(S, (X + dx, Y + dy, Z + dz), 0.022, "y", segm=6, n=4))
    return SW.rzecz("pas", "Pas ze Słoikiem Świetlików", "Glowworm Jar Belt", (865, 615, 1105, 790),
                    {S: _s("LowerTorso", 1700)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def swietlikarz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="ad")
    for dx, dz in ((0.3, 0.02), (0.22, 0.21), (0.0, 0.3)):                    # dzwoneczki
        cz.append(kula(SG, (BX + dx, 0.41, dz), 0.055, "g", segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "gj"}]))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", podeszwa="ad")
    return SW.rzecz("buty", "Filcowe Buty z Dzwoneczkiem", "Felt Boots with Bells", (1140, 590, 1375, 805),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def swietlikarz():
    return SW.zestaw("Mag, Bagno", [swietlikarz_helm(), swietlikarz_klata(), swietlikarz_rekawice(),
                                    swietlikarz_pas(), swietlikarz_buty()])


# =========================================================================== SZATY BULGOTNIKA (Mag, Bagno, epicki)
# Opadający kapelusz w bąblach, turkusowa szata w bąble ze złotą lamówką, rękawice ze szlamu, pas z bulgoczącym
# słojem, buty z błota.
PBU = {"t": "4F8E9C", "td": "2F6672", "tj": "86C6CC", "c": "16302E", "b": "BDF0EC",
       "a": "2FA58A", "ad": "1F7A66", "aj": "5CD0A8", "z": "D9A93A", "zd": "A87A1E", "zj": "F2CE6A",
       "g": "5ECFC0", "gd": "3A9A90", "gj": "9EEADC",
       "s": "6A6A3A", "sd": "484824", "st": "A89A5A", "std": "7A6E3A", "f": "8ADC7A", "fj": "C8F2A8", "o": "B98A52",
       "m": "6A5A2E", "md": "463A1A", "mj": "8C7A42", "u": "F0A6B4"}
BU = Zestaw("bagno_bulgotnik", "Szaty Bulgotnika", "mag", ARK_M, PBU, rzadkosc="epicki", uszy="t")
BULGOT = ((0.0, 3.2, 0.0, 0.95), (0.0, 3.68, -0.05, 0.72), (0.04, 4.08, -0.1, 0.5), (0.2, 4.4, -0.14, 0.3),
          (0.5, 4.52, -0.16, 0.16), (0.74, 4.36, -0.16, 0.05))


def _babel(S, p, r, ton="tj", blik="b"):
    return kula(S, p, r, ton, segm=10, n=6, tony=[{"ny": [0.45, 1.0], "ton": blik}])


def bulgotnik_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "t", "tj", "td", wstega=None, czubek=BULGOT)
    for y, kat, r in ((3.5, 252, 0.2), (3.46, 302, 0.14), (3.88, 276, 0.15), (3.6, 200, 0.16), (3.62, 344, 0.15),
                      (4.15, 262, 0.11), (3.5, 100, 0.18), (3.9, 60, 0.13), (3.95, 150, 0.12)):
        cz.append(_babel(S, na_kapeluszu(BULGOT, y, kat, -0.03), r))
    for x, z, r in ((-1.1, 0.62, 0.12), (1.16, 0.5, 0.1), (0.5, 1.16, 0.09), (-0.6, -1.1, 0.12)):         # na rondzie
        cz.append(_babel(S, (x, 3.3, z), r))
    for kat in (8, 172, 60, 120):                                             # zacieki z ronda (boki i tył)
        k = math.radians(kat)
        q = (1.5 * math.cos(k), 3.2, -0.04 - 1.4 * math.sin(k))
        cz.append(stozek(S, q, (q[0], 2.94, q[2]), 0.08, "td", segm=6))
    return BU.rzecz("helm", "Kapelusz z Bąblami", "Bubbling Hat", (15, 870, 285, 1090),
                    {S: _s("Head", 4600)}, cz, uszy=BU.uszy, **HAT_KW)


def bulgotnik_klata():
    S = "Szata"
    K = SZ.Kirys(S, "a", "aj", rabek="z", kolnierz="z", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # złote wyłogi
        cz.append(K.zyla(S, [(0.2 * zn, 1.84), (0.18 * zn, 1.55), (0.16 * zn, 1.25), (0.15 * zn, 1.0)], "z",
                         s0=0.07, grub=0.028))
    for x, y, r, tyl in ((-0.5, 1.6, 0.12, False), (0.48, 1.36, 0.14, False), (-0.44, 1.18, 0.1, False),
                         (0.5, 1.7, 0.09, False), (0.3, 1.62, 0.15, True), (-0.36, 1.3, 0.13, True),
                         (0.1, 1.14, 0.1, True), (-0.1, 1.7, 0.09, True)):    # bąble
        cz.append(K.guz(S, x, y, r, "aj", tyl=tyl, plaski=0.55, segm=10, n=5))
    cz.append(klejnot(S, K.punkt(0.0, 1.78, 0.03), 0.07, 0.09, "zj", segm=4, skala=(1.0, 1.0, 0.5)))
    cz += szata_dodatki("a", "aj", rant="z", spod="c", pas_przod="z")
    return BU.rzecz("klata", "Szata w Bąble", "Bubble Robe", (300, 855, 560, 1110), szata_siatki(3200), cz,
                    **SZATA_KW)


def bulgotnik_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="gd", mankiet_cien="c", pasy=False)
    cz.append(_babel(S, SZ.na_dloni(-0.06, 0.04, -0.03), 0.09, "gj", "b"))
    cz.append(_babel(S, SZ.na_dloni(0.12, -0.08, -0.03), 0.06, "gj", "b"))
    for dx, dz, dl in ((0.12, 0.14, 0.12), (-0.1, 0.06, 0.09), (0.02, -0.14, 0.1)):                        # zacieki
        cz.append(stozek(S, (RX + dx, 0.69, dz), (RX + dx, 0.69 - dl - 0.06, dz), 0.055, "g", segm=6))
    return BU.rzecz("rekawice", "Rękawice Bulgotnika", "Bubbler's Gloves", (585, 880, 835, 1090),
                    {S: _s("LeftHand", 1300, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def bulgotnik_pas():
    S = "Pas"
    P = SZ.Pas(S, "s", brzeg="sd")
    cz = [P.bryla()] + P.klamra("st", "std")
    p = P.punkt(0.5, wys=0.0)                                                 # bulgoczący słój
    X, Z = p[0], p[2] + 0.2
    cz.append(loft(S, [(X, 0.7, p[2] + 0.04), (X, 0.66, Z - 0.03), (X, 0.63, Z)], 0.018, 0.018, "sd", segm=5,
                   kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, (X, 0.44, Z), 0.16, "f", segm=12, n=7, tony=[{"ny": [0.35, 1.0], "ton": "fj"}]))
    cz.append(walec(S, (X, 0.57, Z), 0.085, 0.05, "st", segm=10))
    cz.append(walec(S, (X, 0.615, Z), 0.07, 0.04, "o", segm=10))
    for dx, dy in ((0.06, 0.02), (-0.05, -0.05), (0.0, 0.08)):
        cz.append(kula(S, (X + dx, 0.44 + dy, Z + 0.15), 0.028, "fj", segm=6, n=4))
    return BU.rzecz("pas", "Pas z Bulgoczącym Słojem", "Bubbling Jar Belt", (865, 895, 1105, 1075),
                    {S: _s("LowerTorso", 1800)}, cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def bulgotnik_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "m", "mj", "c")
    cz[0]["tony"][0:0] = [{"y": [0.43, 0.52], "ton": "md"}]
    for kat in range(20, 360, 60):                                            # zacieki błota
        k = math.radians(kat)
        q = (BX + 0.285 * math.cos(k), 0.44, 0.285 * math.sin(k))
        cz.append(stozek(SG, q, (q[0], 0.44 - 0.12 - 0.05 * (kat % 120 == 20), q[2]), 0.055, "md", segm=5))
    cz += SZ.stopa(SS, "m", "mj", "c", rodzaj="but", podeszwa="md")
    return BU.rzecz("buty", "Buty z Błota", "Mud Boots", (1145, 870, 1380, 1105),
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def bulgotnik():
    return BU.zestaw("Mag, Bagno", [bulgotnik_helm(), bulgotnik_klata(), bulgotnik_rekawice(), bulgotnik_pas(),
                                    bulgotnik_buty()])


BAGNO = {"bagno_flisak": flisak, "bagno_muchomor": rycerz_muchomor, "bagno_komarnik": komarnik,
         "bagno_klodoklap": klodoklap, "bagno_szperacz": szperacz, "bagno_trzcinowy": trzcinowy,
         "bagno_lowca_wazek": lowca_wazek, "bagno_rechotek": rechotek, "bagno_wedkarz": wedkarz,
         "bagno_zarodnikarz": zarodnikarz, "bagno_swietlikarz": swietlikarz, "bagno_bulgotnik": bulgotnik}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in BAGNO.items():
        zg.ZESTAWY[id_] = fn
