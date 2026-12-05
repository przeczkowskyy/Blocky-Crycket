# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — sześć legend Bagna i Dżungli (4.12.2026). Status: propozycja.

Polecenie Karola z 3.12 (B&C/Produkcja/Prompt dla agenta Pawła — zbroje 3D z ikon): po trzech Unique sześć zbroi
legendarnych. Ikony: assets/refs/paczka_karol_sety_2026-12-02/bagno_4_legendy.jpg i dzungla_4_legendy.jpg. Każda
zbroja pasuje kolorem świecenia do swojej broni (bronie_gladkie_legendy.py). Bryły z szablonów
(zbroje_gladkie_szablony.py); tu tylko palety, parametry i ozdoby z ikon.

Zasady kota (swiat/postacie/EKWIPUNEK.md): twarz zawsze odsłonięta, uszy w osłonach, rękawice tylko na dłoń, buty
do kolana. Stąd: hełm Króla Topieli bez przyłbicy, hełm Pancernika otwarty, maska Jaguara tylko na czole, Kapłan
Zaćmienia nosi samą koronę. Iskry, dym i płomienie z ikon to efekty (słowa w `<id>_efekty.json`), nie geometria.
Peleryny zwężają się ku dołowi, bo ogon kota wygina się w lewo i w górę (do y 1,4–1,6 przy x 0,55–1,3).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko <zestaw>
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ

loft, stozek, kula, klejnot, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie

BAGNO, DZUNGLA = "bagno_4_legendy.jpg", "dzungla_4_legendy.jpg"
KAMERA = {"helm": (0.7, 0.22, 1.0), "klata": (0.45, 0.25, 1.0), "rekawice": (0.5, 0.3, 1.0),
          "pas": (0.3, 0.15, 1.0), "buty": (0.6, 0.35, 1.0)}
HELM_KW = dict(ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",), przechodzi=SZ.TWARZ_PRZECHODZI)
SZATA_PRZECHODZI = ["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"]
RX, BX = SZ.RX, SZ.BX


def _s(kosc, budzet, neon=None, para=None):
    d = {"kosc": kosc, "budzet": budzet}
    if neon:
        d["neon"] = neon
    if para:
        d["para"] = para
    return d


class Zestaw:
    def __init__(self, id_, nazwa, klasa, arkusz, paleta, kolor, kolor2, uszy="a"):
        self.id, self.nazwa, self.klasa, self.arkusz, self.paleta = id_, nazwa, klasa, arkusz, paleta
        self.kolor, self.kolor2 = kolor, kolor2
        self.uszy = {"kolor": paleta[uszy], "srodek": paleta["u"]}

    def rzecz(self, rzecz, nazwa, nazwa_en, pole, siatki, czesci, zaczepy, swiec, slowa, **kw):
        id_ = self.id + "_" + rzecz
        ef = SZ.efekty(id_, nazwa, self.nazwa, self.klasa, "legendary", self.kolor, self.kolor2, zaczepy, swiec,
                       slowa)
        return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, self.paleta, SZ.ikona(self.arkusz, pole), siatki, czesci,
                            efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": KAMERA[rzecz]}], **kw)

    def zestaw(self, opis, przedmioty):
        return {"id": self.id, "nazwa": "%s — zbroja legendarna (%s)" % (self.nazwa, opis), "arkusz": self.arkusz,
                "podpis": "Zbroja gładka: ikony z arkusza | model | kot w całej zbroi (3 rasy + demon)",
                "klasa": self.klasa, "rzadkosc": "legendary", "bron": self.id, "tarcza": None,
                "przedmioty": przedmioty}


def _pierscien(S, srodek, r, grub, ton, przechyl=0.0, ile=13, **kw):
    """Poziomy pierścień wokół osi Y (pnącze na nadgarstku, obręcz): `przechyl` = wychylenie w Y po obwodzie."""
    pts = []
    for i in range(ile):
        k = 2.0 * math.pi * i / (ile - 1.0)
        pts.append((srodek[0] + math.cos(k) * r, srodek[1] + math.sin(k) * przechyl, srodek[2] + math.sin(k) * r))
    return loft(S, pts, grub, grub, ton, segm=6, szer=(0, 1, 0), kopula=0.5, bez_decymacji=True, **kw)


def _pioro(S, nasada, czubek, ton, jasny, szer=0.15, grub=0.028):
    sr = tuple(nasada[i] + (czubek[i] - nasada[i]) * 0.55 for i in range(3))
    return loft(S, [nasada, sr, czubek], grub, [szer * 0.45, szer, szer * 0.2], ton, n=2.2, segm=8, szer=(0, 0, 1),
                konce=("kopula", "szpic"), kopula=0.4, ile=7, tony=[{"t": [0.68, 1.0], "ton": jasny}])


def _peleryna(SP, ton, jasny, rant, dol=0.56, tony=None):
    """Peleryna zwężona ku dołowi (jaskółczy ogon): mija ogon kota wygięty w lewo."""
    return SZ.peleryna(SP, ton, jasny, rant=rant, dol=dol, szer=(0.80, 0.64, 0.46), tony=tony)


def _plecy_peleryny(y, dol=0.56):
    """z tylnej ściany peleryny (do znaków na plecach)."""
    ys = [1.84, 1.60, 1.2, 0.8, dol]
    zs = [-0.64, -0.71, -0.78, -0.86, -0.92]
    for i in range(len(ys) - 1):
        if ys[i] >= y >= ys[i + 1]:
            u = (ys[i] - y) / (ys[i] - ys[i + 1])
            return zs[i] + (zs[i + 1] - zs[i]) * u - 0.085
    return zs[-1] - 0.085


# =========================================================================== KRÓL TOPIELI (Wojownik, Bagno)
# Brąz i turkusowa łuska, perły, płetwy. Broń: Szabla Króla Topieli (woda 7AD2F2, perły 86F5E4).
PK = {"a": "7A4E33", "ad": "523220", "aj": "A8744A", "c": "2E1C0E", "z": "DDB06C",
      "t": "55BDB6", "td": "2F8A89", "tj": "9FE9DF",
      "p": "E8EEF0", "s": "E4D3B4", "b": "6E4A30", "bd": "4A2F1C",
      "u": "F0A6B4", "n": "86F5E4", "w": "7AD2F2"}
KT = Zestaw("legenda_krol_topieli", "Król Topieli", "wojownik", BAGNO, PK, "7AD2F2", "86F5E4")


def krol_helm():
    S, SP = "Helm", "Swiec_Perla"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="aj", policzki="aj")
    cz += SZ.sklepienie(S, "a", "aj", rant="aj")
    cz.append(SZ.opaska(S, "ad", y=3.17, pol=0.09, tony=[{"ny": [0.4, 1.0], "ton": "a"}]))
    for kat, h, r in ((270, 0.58, 0.17), (238, 0.46, 0.15), (302, 0.46, 0.15), (205, 0.36, 0.13), (335, 0.36, 0.13)):
        p0 = SZ.kopula_pkt(kat, 0.2, -0.02)
        p1 = SZ.kopula_pkt(kat, 0.2, 0.06)
        cz.append(stozek(S, p0, (p1[0], p0[1] + h, p1[2]), r, "z", tony=[{"t": [0.0, 0.22], "ton": "aj"}]))
    zf = SZ.czolo_pkt(0.0, 3.17, 0.07)[2]
    cz.append(kula(SP, (0, 3.17, zf), 0.105, "n", segm=10, n=6))
    # płetwy na skroniach: trzy promienie i błona
    for tip, r in (((1.66, 3.1, -0.33), 0.05), ((1.8, 2.74, -0.35), 0.055), ((1.64, 2.38, -0.31), 0.05)):
        cz += obie(stozek(S, (1.1, 2.72, -0.16), tip, r, "a", tony=[{"t": [0.7, 1.0], "ton": "aj"}]))
    cz += obie(kula(S, (1.46, 2.74, -0.27), 1.0, "t", skala=(0.37, 0.47, 0.034), segm=14, n=6,
                    tony=[{"y": [2.9, 3.3], "ton": "tj"}]))
    # grzebień: płetwa przez środek czaszki
    cz.append(loft(S, [(0, 3.72, 0.66), (0, 4.1, 0.3), (0, 4.26, -0.2), (0, 4.12, -0.66), (0, 3.66, -1.02)], 0.05,
                   [0.07, 0.25, 0.32, 0.27, 0.07], "t", n=2.4, segm=10, szer=(1, 0, 0), kopula=0.4, ile=11,
                   tony=[{"t": [0.2, 0.25], "ton": "td"}, {"t": [0.4, 0.45], "ton": "td"},
                         {"t": [0.6, 0.65], "ton": "td"}, {"t": [0.8, 0.85], "ton": "td"},
                         {"y": [4.36, 5.0], "ton": "tj"}]))
    return KT.rzecz("helm", "Hełm Króla Topieli", "Drowned King Helm", (30, 30, 240, 280),
                    {S: _s("Head", 5200), SP: _s("Head", 150, "86F5E4")}, cz,
                    {"Efekt_Iskry": (0.0, 3.2, zf + 0.15)}, {SP: {"neon": "86F5E4", "puls": 0.8}}, "puls,aura",
                    uszy=KT.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def krol_klata():
    S, SO, SN = "Klata", "Swiec_Woda", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="aj", kolnierz="aj", n=3.6, tony=[{"y": [1.0, 1.44], "ton": "td"}])
    cz = [K.bryla()]
    for i, y in enumerate((1.31, 1.185, 1.06)):                              # łuska na brzuchu
        xs = (-0.52, -0.26, 0.0, 0.26, 0.52) if i % 2 == 0 else (-0.39, -0.13, 0.13, 0.39)
        for x in xs:
            cz.append(K.guz(S, x, y, 0.135, "t", plaski=0.28, segm=8, n=4, tony=[{"ny": [0.25, 1.0], "ton": "tj"}]))
    for zn in (1, -1):                                                        # pasy napierśnika z perłami
        cz.append(K.zyla(S, [(0.62 * zn, 1.84), (0.4 * zn, 1.66), (0.18 * zn, 1.53), (0.0, 1.48)], "aj", s0=0.06,
                         grub=0.035))
        cz.append(K.guz(S, 0.4 * zn, 1.66, 0.07, "p", plaski=0.6, segm=8, n=4, wys=0.02))
    cz.append(K.guz(S, 0.0, 1.5, 0.08, "p", plaski=0.6, segm=8, n=4, wys=0.02))
    cz.append(K.zyla(SO, [(-0.62, 1.455), (-0.3, 1.435), (0.0, 1.41), (0.3, 1.435), (0.62, 1.455)], "n", s0=0.02,
                     grub=0.016, wys=0.012))
    nar = SZ.naramiennik(SN, "t", "tj", rant="a", spod="ad", skala=1.06)
    nar[0]["tony"][1:1] = [{"kat": [k, k + 9], "ton": "td"} for k in range(8, 360, 30)]     # żebra muszli
    cz += nar
    cz.append(kula(SN, (0.66, 1.9, 0.22), 0.1, "p", segm=8, n=5))
    return KT.rzecz("klata", "Kirys Króla Topieli", "Drowned King Cuirass", (268, 40, 505, 275),
                    {S: _s("UpperTorso", 3200), SO: _s("UpperTorso", 200, "7AD2F2"),
                     SN: _s("LeftUpperArm", 1000, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.45, 0.78)}, {SO: {"neon": "7AD2F2", "puls": 0.6}}, "puls,aura",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def krol_rekawice():
    S, SP = "Rekawica", "Swiec_Perla"
    cz = SZ.rekawica(S, "t", "tj", "td", mankiet="a", mankiet_cien="ad")
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, (RX + dx, 0.775, 0.27), 0.075, "tj", skala=(1.0, 1.1, 0.8), segm=8, n=5))
    for dx, dy in ((-0.1, 0.04), (0.1, 0.04), (0.0, -0.06)):
        cz.append(kula(S, SZ.na_dloni(dx, dy, -0.02), 0.09, "t", skala=(1.0, 1.0, 0.35), segm=8, n=4,
                       tony=[{"ny": [0.25, 1.0], "ton": "tj"}]))
    cz.append(kula(SP, (RX, 1.04, 0.335), 0.05, "n", segm=8, n=5))
    return KT.rzecz("rekawice", "Rękawice Króla Topieli", "Drowned King Gauntlets", (525, 60, 705, 275),
                    {S: _s("LeftHand", 1200, para="x"), SP: _s("LeftHand", 80, "86F5E4", "x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.4)}, {SP: {"neon": "86F5E4", "puls": 0.7}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def krol_pas():
    S, SP = "Pas", "Swiec_Perla"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    q = P.przod(0.04)
    cz.append(kula(S, (0, q[1] - 0.01, q[2]), 0.21, "s", skala=(1.15, 0.95, 0.32), segm=14, n=6,
                   tony=[{"ny": [-1.0, -0.25], "ton": "aj"}]))
    for k in (-56, -28, 0, 28, 56):                                           # żebra muszli
        kr = math.radians(k)
        cz.append(loft(S, [(0.03 * math.sin(kr), q[1] - 0.17, q[2] + 0.045),
                           (0.12 * math.sin(kr), q[1] - 0.17 + 0.17 * math.cos(kr), q[2] + 0.068),
                           (0.21 * math.sin(kr), q[1] - 0.17 + 0.33 * math.cos(kr), q[2] + 0.04)], 0.018, 0.022,
                       "aj", segm=5, szer=(0, 0, 1), kopula=0.6, bez_decymacji=True))
    for x in (0.47, -0.47):
        cz.append(kula(S, P.punkt(x, wys=0.02), 0.09, "aj", skala=(1.0, 1.0, 0.4), segm=8, n=4))
    cz.append(kula(SP, (0, q[1] - 0.15, q[2] + 0.07), 0.05, "n", segm=8, n=5))
    return KT.rzecz("pas", "Pas Króla Topieli", "Drowned King Belt", (728, 90, 942, 235),
                    {S: _s("LowerTorso", 1500), SP: _s("LowerTorso", 80, "86F5E4")}, cz,
                    {"Efekt_Iskry": (0.0, 0.77, 0.9)}, {SP: {"neon": "86F5E4", "puls": 0.7}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def krol_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "t", "tj", "c", mankiet="a")
    cz[0]["tony"][0:0] = [{"kat": [35, 145], "ton": "a"}]                     # tył cholewy z brązu
    cz.append(stozek(SG, (BX, 0.47, 0.22), (BX, 0.65, 0.3), 0.14, "a", tony=[{"t": [0.6, 1.0], "ton": "aj"}]))
    cz.append(SZ.luk_plaski(SG, (BX, 0.31, 0.287), 0.065, 30, 330, 0.035, "td", grub=0.016))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", nosek="t")
    return KT.rzecz("buty", "Buty Króla Topieli", "Drowned King Greaves", (945, 45, 1140, 285),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def krol_topieli():
    return KT.zestaw("Wojownik, Bagno", [krol_helm(), krol_klata(), krol_rekawice(), krol_pas(), krol_buty()])


# =========================================================================== ŁOWCA BŁĘDNYCH OGNIKÓW (Zwiadowca, Bagno)
# Zielony kaptur z uszami, peleryna, czarne skóry, latarnia z ognikiem przy pasie. Broń: Łuk Łowcy (6DF3D8).
PL = {"a": "3E5A3A", "ad": "2A3F2A", "aj": "587A50", "c": "172016",
      "k": "34393B", "kd": "24282A", "kj": "4C5458",
      "m": "9AA3A8", "md": "6B7378",
      "b": "7A5232", "bd": "55371F",
      "g": "6E8F4A", "gj": "93B062",
      "u": "F0A6B4", "n": "6DF3D8"}
LO = Zestaw("legenda_lowca_ognikow", "Łowca Błędnych Ogników", "zwiadowca", BAGNO, PL, "6DF3D8", "B8FFF0")


def lowca_helm():
    S, SO = "Helm", "Swiec_Ognik"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.5)
    cz.append(klejnot(SO, (0.0, 1.95, 0.94), 0.06, 0.085, "n", segm=4, skala=(1.0, 1.0, 0.6)))      # zapinka
    return LO.rzecz("helm", "Kaptur Łowcy Błędnych Ogników", "Wisp Hunter Hood", (40, 345, 240, 575),
                    {S: _s("Head", 3800), SO: _s("Head", 60, "6DF3D8")}, cz,
                    {"Efekt_Iskry": (0.0, 1.95, 1.05)}, {SO: {"neon": "6DF3D8", "puls": 0.8}}, "puls,aura",
                    uszy=LO.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def lowca_klata():
    S, SP, SN, SO = "Klata", "Peleryna", "Naramiennik", "Swiec_Ognik"
    K = SZ.Kirys(S, "k", "kj", rabek="m", kolnierz="ad", n=3.4,
                 tony=[{"y": [1.03, 1.2], "ton": "kd"}, {"y": [1.2, 1.225], "ton": "m"},
                       {"y": [1.005, 1.03], "ton": "m"}])
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(-0.5, 1.83), (-0.3, 1.62), (-0.08, 1.42), (0.1, 1.24)], "m", s0=0.045, grub=0.03))
    cz.append(K.zyla(S, [(0.5, 1.83), (0.32, 1.66), (0.14, 1.5), (0.02, 1.4)], "m", s0=0.045, grub=0.03))
    cz.append(K.guz(S, 0.0, 1.115, 0.1, "m", plaski=0.3, skala=(1.3, 1.0), n=4, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(klejnot(SO, K.punkt(0.0, 1.115, 0.04), 0.045, 0.06, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    P = SZ.Plaszcz(ton="ad", jasny="a", rant="m")                             # peleryna z fałdami (5.12), kołysze się
    cz += P.czesci()
    for i in (2, 3, 4):                                                       # zawijasy na dole peleryny
        cz.append(SZ.luk_plaski(P.SD, P.punkt(i, 0.8, 0.0), 0.06, 0, 290, 0.03, "m", grub=0.018))
    cz += SZ.naramiennik(SN, "ad", "a", rant=None, spod="c", skala=0.92)
    return LO.rzecz("klata", "Strój Łowcy Błędnych Ogników", "Wisp Hunter Garb", (268, 340, 500, 605),
                    {S: _s("UpperTorso", 2400), SO: _s("UpperTorso", 60, "6DF3D8"),
                     **P.siatki(), SN: _s("LeftUpperArm", 700, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.12, 0.8)}, {SO: {"neon": "6DF3D8", "puls": 0.7}}, "puls",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def lowca_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet="kd", mankiet_cien="m")
    cz[0]["tony"] += [{"y": [0.895, 0.92], "ton": "m"}]
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, (RX + dx, 1.04, 0.325 - abs(dx) * 0.12), 0.034, "m", segm=6, n=4))
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, (RX + dx, 0.775, 0.27), 0.07, "kj", skala=(1.0, 1.1, 0.8), segm=8, n=5))
    return LO.rzecz("rekawice", "Rękawice Łowcy Błędnych Ogników", "Wisp Hunter Gloves", (540, 370, 700, 560),
                    {S: _s("LeftHand", 1100, para="x")}, cz, {"Efekt_Iskry": (RX, 0.86, 0.4)}, {}, "aura",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def lowca_pas():
    S, SL = "Pas", "Swiec_Latarnia"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    cz.append(kula(S, P.przod(0.03), 0.12, "m", skala=(1.1, 1.15, 0.35), segm=10, n=6,
                   tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(kula(S, P.przod(0.055), 0.07, "bd", skala=(1.0, 1.1, 0.3), segm=8, n=4))
    # latarnia z ognikiem: z lewego boku, przed udem
    p = P.punkt(0.5, wys=0.0)
    X, Z = p[0], p[2] + 0.13
    cz.append(loft(S, [(X, 0.71, Z - 0.09), (X, 0.64, Z - 0.01), (X, 0.585, Z)], 0.022, 0.022, "m", segm=5,
                   kopula=0.5, ile=5, bez_decymacji=True))
    cz.append(stozek(S, (X, 0.53, Z), (X, 0.61, Z), 0.092, "kd", segm=4))
    cz.append(loft(S, [(X, 0.352, Z), (X, 0.384, Z)], 0.082, 0.082, "kd", n=5.0, segm=12, konce=("plaski", "plaski")))
    for dx, dz in ((0.056, 0.056), (-0.056, 0.056), (0.056, -0.056), (-0.056, -0.056)):
        cz.append(loft(S, [(X + dx, 0.38, Z + dz), (X + dx, 0.54, Z + dz)], 0.013, 0.013, "kd", segm=5, kopula=0.3,
                       bez_decymacji=True))
    cz.append(loft(SL, [(X, 0.384, Z), (X, 0.535, Z)], 0.062, 0.062, "n", n=5.0, segm=12, konce=("plaski", "plaski")))
    return LO.rzecz("pas", "Pas Łowcy Błędnych Ogników", "Wisp Hunter Belt", (740, 385, 925, 560),
                    {S: _s("LowerTorso", 1700), SL: _s("LowerTorso", 120, "6DF3D8")}, cz,
                    {"Efekt_Iskry": (X, 0.46, Z)}, {SL: {"neon": "6DF3D8", "puls": 0.9, "migotanie": True}},
                    "puls,swiatlo,aura", okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def lowca_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "ad", "a", "c", mankiet="a")
    cz[0]["tony"] += [{"y": [0.395, 0.42], "ton": "m"}]
    for dx, y, dz, r in ((0.2, 0.33, 0.17, 0.085), (-0.17, 0.27, 0.2, 0.07), (0.05, 0.25, -0.27, 0.08)):
        cz.append(kula(SG, (BX + dx, y, dz), r, "g", skala=(0.75, 1.0, 0.75), segm=8, n=4,
                       tony=[{"ny": [0.2, 1.0], "ton": "gj"}]))
    cz += SZ.stopa(SS, "ad", "a", "c", rodzaj="but", nosek="md")
    cz.append(kula(SS, (BX - 0.05, 0.225, 0.3), 0.13, "g", skala=(1.2, 0.35, 1.0), segm=8, n=4,
                   tony=[{"ny": [0.2, 1.0], "ton": "gj"}]))
    return LO.rzecz("buty", "Buty Łowcy Błędnych Ogników", "Wisp Hunter Boots", (945, 365, 1140, 580),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def lowca_ognikow():
    return LO.zestaw("Zwiadowca, Bagno", [lowca_helm(), lowca_klata(), lowca_rekawice(), lowca_pas(), lowca_buty()])


# =========================================================================== ARCYDRUID PRADAWNEJ ROPUCHY (Mag, Bagno)
# Kapelusz z mchu z grzybami, szata z mchu ze złotymi runami, kora, sznur ze złotą ropuchą. Broń: Kostur (5DE08B).
PD = {"a": "4F7434", "ad": "385428", "aj": "76A04A", "c": "1E3016",
      "z": "D9A93A", "zj": "F2CF6A", "zd": "A37A22",
      "b": "7A5638", "bd": "553A24", "bj": "9B7650",
      "r": "C9412F", "k": "F3EDE0", "l": "4F9A3A",
      "s": "B89A62", "sd": "8A7040",
      "u": "F0A6B4", "n": "E8FF7E", "g": "5DE08B"}
AD = Zestaw("legenda_arcydruid", "Arcydruid Pradawnej Ropuchy", "mag", BAGNO, PD, "5DE08B", "E8FF7E")


def _grzyb(S, p, h, r):
    x, y, z = p
    cz = [loft(S, [(x, y, z), (x, y + h, z)], [r * 0.42, r * 0.34], [r * 0.42, r * 0.34], "k", segm=8, kopula=0.3),
          kula(S, (x, y + h + r * 0.12, z), r, "r", skala=(1.0, 0.62, 1.0), segm=10, n=6,
               tony=[{"ny": [-1.0, -0.45], "ton": "k"}])]
    for k in (20, 140, 260):
        kr = math.radians(k)
        cz.append(kula(S, (x + math.cos(kr) * r * 0.52, y + h + r * 0.55, z + math.sin(kr) * r * 0.52), r * 0.17, "k",
                       segm=6, n=4))
    return cz


def druid_helm():
    S, SW = "Helm", "Swiec_Swietliki"
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.7, -0.06, 0.7), (0.06, 4.1, -0.14, 0.46), (0.3, 4.42, -0.2, 0.27),
              (0.64, 4.54, -0.22, 0.13), (0.92, 4.42, -0.22, 0.035))
    cz = SZ.kapelusz(S, "a", "aj", "c", wstega="b", czubek=czubek)
    cz += _grzyb(S, (-0.98, 3.27, 0.78), 0.17, 0.17)
    cz += _grzyb(S, (-1.26, 3.27, 0.34), 0.11, 0.12)
    cz += _grzyb(S, (0.98, 3.27, 0.8), 0.13, 0.14)
    cz += _grzyb(S, (0.6, 4.56, -0.22), 0.09, 0.1)
    for x, y, z in ((-0.42, 3.52, 0.86), (0.3, 3.5, 0.9)):                    # listki przy wstędze
        cz.append(kula(S, (x, y, z), 0.11, "l", skala=(0.5, 1.0, 0.3), segm=8, n=4))
    for x, y, z in ((-1.2, 3.98, 0.5), (1.3, 3.86, 0.45), (-0.5, 4.5, 0.2)):   # świetliki
        cz.append(kula(SW, (x, y, z), 0.05, "n", segm=8, n=4))
    return AD.rzecz("helm", "Kapelusz Arcydruida Pradawnej Ropuchy", "Ancient Toad Archdruid Hat",
                    (15, 675, 260, 885), {S: _s("Head", 4200), SW: _s("Head", 150, "E8FF7E")}, cz,
                    {"Efekt_Iskry": (0.0, 4.0, 0.5)}, {SW: {"neon": "E8FF7E", "puls": 0.9, "migotanie": True}},
                    "puls,aura", uszy=AD.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def druid_klata():
    S, SD, SR, SRG, SO = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora", "Swiec_Runy"
    K = SZ.Kirys(S, "a", "aj", rabek="z", kolnierz="aj", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # złote pasy z runami
        cz.append(K.zyla(S, [(0.23 * zn, 1.84), (0.21 * zn, 1.55), (0.19 * zn, 1.25), (0.18 * zn, 1.0)], "z",
                         s0=0.085, grub=0.03))
        for i, (znak, y) in enumerate((("R", 1.7), ("F", 1.5), ("K", 1.3), ("T", 1.1))):
            x = (0.225 - 0.012 * i) * zn
            cz += SZ.runa(SO, lambda px, py: K.punkt(px, py, 0.04), znak if zn > 0 else "ZSXV"[i], x, y, 0.055, "n",
                          szer=0.018, grub=0.014)
    cz.append(klejnot(S, K.punkt(0.0, 1.74, 0.03), 0.075, 0.1, "zj", segm=4, skala=(1.0, 1.0, 0.5)))
    for i in range(10):                                                       # kołnierz z mchu
        k = 2.0 * math.pi * i / 10.0
        cz.append(kula(S, (math.cos(k) * 0.72, 1.85, math.sin(k) * 0.6), 0.15, "aj", skala=(1.0, 0.78, 1.0), segm=8,
                       n=4, tony=[{"ny": [-1.0, -0.2], "ton": "a"}]))
    cz += SZ.dol_szaty(SD, "a", "aj", rant="z", spod="c", pas_przod="ad")
    cz += SZ.rekaw(SR, "a", "aj", rant="z", spod="c")
    cz += SZ.rekaw_gora(SRG, "a", "aj", "c")
    return AD.rzecz("klata", "Szata Arcydruida Pradawnej Ropuchy", "Ancient Toad Archdruid Robe",
                    (262, 650, 500, 910),
                    {S: _s("UpperTorso", 3000), SO: _s("UpperTorso", 500, "E8FF7E"), SD: _s("LowerTorso", 900),
                     SR: _s("LeftLowerArm", 700, para="x"), SRG: _s("LeftUpperArm", 600, para="x")}, cz,
                    {"Efekt_Iskry": (0.0, 1.45, 0.78)}, {SO: {"neon": "E8FF7E", "puls": 0.8}}, "puls,aura",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def druid_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet=None)
    cz[0]["tony"] += [{"kat": [k, k + 7], "ton": "bd"} for k in range(12, 360, 45)]         # słoje kory
    cz.append(_pierscien(S, (RX, 0.99, 0.0), 0.325, 0.03, "l", przechyl=0.05))
    cz.append(_pierscien(S, (RX, 0.9, 0.0), 0.31, 0.026, "l", przechyl=-0.06))
    cz.append(kula(S, (RX + 0.2, 1.02, 0.27), 0.085, "l", skala=(0.55, 1.0, 0.3), segm=8, n=4))
    cz.append(kula(S, (RX - 0.22, 0.93, 0.24), 0.075, "l", skala=(0.55, 1.0, 0.3), segm=8, n=4))
    cz += SZ.pazury(S, "bd", "bj", ile=3, dl=0.55)
    return AD.rzecz("rekawice", "Rękawice Arcydruida Pradawnej Ropuchy", "Ancient Toad Archdruid Gloves",
                    (515, 680, 715, 880), {S: _s("LeftHand", 1300, para="x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.4)}, {}, "aura", zakrywa=SZ.DLONIE_ZAKRYWA)


def druid_pas():
    S, SO = "Pas", "Swiec_Oczy"
    P = SZ.Pas(S, "s", brzeg=None)
    cz = [P.bryla(tony=[{"kat": [k, k + 8], "ton": "sd"} for k in range(0, 360, 20)])]
    zf = P.przod(0.0)[2]
    # złota ropucha na węźle
    cz.append(kula(S, (0, 0.765, zf + 0.1), 0.17, "z", skala=(1.25, 0.86, 0.9), segm=12, n=6,
                   tony=[{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.35], "ton": "zd"}]))
    for zn in (1, -1):
        cz.append(kula(S, (0.105 * zn, 0.885, zf + 0.16), 0.062, "zj", segm=8, n=5))
        cz.append(kula(SO, (0.105 * zn, 0.892, zf + 0.208), 0.028, "n", segm=6, n=4))
        cz.append(kula(S, (0.19 * zn, 0.66, zf + 0.17), 0.07, "zd", skala=(0.85, 0.8, 1.1), segm=8, n=4))
        cz.append(loft(S, [(0.1 * zn, 0.67, zf + 0.06), (0.13 * zn, 0.55, zf + 0.1), (0.16 * zn, 0.44, zf + 0.09)],
                       0.042, 0.042, "s", segm=6, kopula=0.6, ile=5,
                       tony=[{"t": [0.8, 1.0], "ton": "sd"}]))
    return AD.rzecz("pas", "Pas Arcydruida Pradawnej Ropuchy", "Ancient Toad Archdruid Belt", (742, 725, 925, 870),
                    {S: _s("LowerTorso", 1600), SO: _s("LowerTorso", 60, "E8FF7E")}, cz,
                    {"Efekt_Iskry": (0.0, 0.77, zf + 0.3)}, {SO: {"neon": "E8FF7E", "puls": 0.8}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def druid_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="bd")
    cz[0]["tony"][0:0] = [{"y": [0.19, 0.42], "kat": [k, k + 7], "ton": "bd"} for k in range(10, 360, 40)]
    for i in range(6):                                                        # liście u góry cholewy
        k = math.radians(30 + 60 * i)
        cz.append(stozek(SG, (BX + math.cos(k) * 0.27, 0.5, math.sin(k) * 0.26),
                         (BX + math.cos(k) * 0.36, 0.34, math.sin(k) * 0.35), 0.085, "l",
                         tony=[{"t": [0.65, 1.0], "ton": "a"}]))
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", nosek="bd")
    cz.append(kula(SS, (BX, 0.235, 0.32), 0.13, "a", skala=(1.25, 0.32, 1.0), segm=8, n=4,
                   tony=[{"ny": [0.2, 1.0], "ton": "aj"}]))
    return AD.rzecz("buty", "Buty Arcydruida Pradawnej Ropuchy", "Ancient Toad Archdruid Boots",
                    (955, 680, 1170, 895),
                    {SG: _s("LeftLowerLeg", 1200, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def arcydruid():
    return AD.zestaw("Mag, Bagno", [druid_helm(), druid_klata(), druid_rekawice(), druid_pas(), druid_buty()])


# =========================================================================== ZBROJA PANCERNIKA RUIN (Wojownik, Dżungla)
# Kamienne bloki ze świecącymi runami. Broń: Kamienny Młot Pancernika Ruin (runy 3DF0E4).
PP = {"a": "7C8582", "ad": "555D5B", "aj": "A2ABA6", "c": "303634",
      "b": "6E5038", "bd": "4A3424",
      "u": "F0A6B4", "n": "3DF0E4"}
PR = Zestaw("legenda_pancernik", "Pancernik Ruin", "wojownik", DZUNGLA, PP, "3DF0E4", "B8FFF8")


def pancernik_helm():
    S, SO = "Helm", "Swiec_Runy"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki="aj")
    cz += SZ.sklepienie(S, "a", "aj", rant="ad",
                        tony=[{"y": [3.4, 3.425], "ton": "ad"}, {"y": [3.3, 3.75], "kat": [268, 272], "ton": "ad"},
                              {"y": [3.3, 3.75], "kat": [88, 92], "ton": "ad"}])
    cz.append(SZ.opaska(S, "aj", y=3.13, grub=0.05, pol=0.1, tony=[{"ny": [-1.0, -0.4], "ton": "ad"}]))
    cz.append(SZ.opaska(SO, "n", y=3.13, x0=-0.86, x1=0.86, grub=0.02, pol=0.028, wys=0.075))
    cz += SZ.runa(SO, lambda x, y: SZ.czolo_pkt(x, y, 0.014), "R", 0.0, 3.44, 0.12, "n", szer=0.03, grub=0.02)
    for zn, znak in ((1, "F"), (-1, "K")):
        cz += SZ.runa(SO, lambda x, y: SZ.czolo_pkt(x, y, 0.014), znak, 0.56 * zn, 3.38, 0.075, "n", szer=0.024,
                      grub=0.018)
    return PR.rzecz("helm", "Hełm Pancernika Ruin", "Ruin Armadillo Helm", (45, 45, 255, 265),
                    {S: _s("Head", 4600), SO: _s("Head", 500, "3DF0E4")}, cz,
                    {"Efekt_Iskry": (0.0, 3.44, 1.15)}, {SO: {"neon": "3DF0E4", "puls": 0.9}}, "puls,aura",
                    uszy=PR.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def pancernik_klata():
    S, SO, SN, SON = "Klata", "Swiec_Runy", "Naramiennik", "Swiec_RunyNaramiennika"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="ad", n=4.2,
                 tony=[{"y": [1.255, 1.28], "ton": "ad"}, {"y": [1.535, 1.56], "ton": "ad"},
                       {"y": [1.0, 1.82], "kat": [268.5, 271.5], "ton": "ad"},
                       {"y": [1.0, 1.82], "kat": [88.5, 91.5], "ton": "ad"}])
    cz = [K.bryla()]

    def pk(x, y):
        return K.punkt(x, y, 0.014)
    for znak, x, y, s in (("R", -0.36, 1.69, 0.085), ("Z", 0.36, 1.69, 0.085), ("F", -0.36, 1.41, 0.08),
                          ("S", 0.36, 1.41, 0.08), ("T", -0.3, 1.14, 0.07), ("V", 0.3, 1.14, 0.07)):
        cz += SZ.runa(SO, pk, znak, x, y, s, "n", szer=0.026, grub=0.018)
    cz += SZ.runa(SO, lambda x, y: K.punkt(x, y, 0.014, tyl=True), "X", 0.0, 1.45, 0.12, "n", szer=0.03, grub=0.018)
    cz += SZ.naramiennik(SN, "a", "aj", rant="ad", spod="c", skala=1.12, plyty=True)
    for pts in ([(0.98, 2.115, 0.17), (1.12, 2.13, -0.17)], [(1.12, 2.13, -0.17), (1.26, 2.105, 0.17)]):
        cz.append(loft(SON, pts, 0.02, 0.03, "n", segm=5, szer=(0, 1, 0), kopula=0.6, bez_decymacji=True))
    return PR.rzecz("klata", "Kirys Pancernika Ruin", "Ruin Armadillo Cuirass", (290, 40, 560, 265),
                    {S: _s("UpperTorso", 2600), SO: _s("UpperTorso", 700, "3DF0E4"),
                     SN: _s("LeftUpperArm", 1000, para="y180"), SON: _s("LeftUpperArm", 80, "3DF0E4", "y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.45, 0.8)},
                    {SO: {"neon": "3DF0E4", "puls": 0.9}, SON: {"neon": "3DF0E4", "puls": 0.9}}, "puls,aura",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def pancernik_rekawice():
    S, SO = "Rekawica", "Swiec_Runy"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="aj", mankiet_cien="ad")
    for dx in (-0.16, 0.0, 0.16):
        cz.append(kula(S, (RX + dx, 0.775, 0.27), 0.078, "aj", skala=(1.0, 1.1, 0.8), segm=8, n=5))
    cz += SZ.kreski(SO, lambda x, y: SZ.na_dloni(x, y, 0.012 - abs(x) * 0.06),
                    [[(-0.12, 0.11), (0.0, -0.03), (0.12, 0.11)], [(0.0, -0.03), (0.0, -0.12)]], "n", szer=0.024,
                    grub=0.018)
    return PR.rzecz("rekawice", "Rękawice Pancernika Ruin", "Ruin Armadillo Gauntlets", (600, 50, 830, 260),
                    {S: _s("LeftHand", 1200, para="x"), SO: _s("LeftHand", 120, "3DF0E4", "x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.4)}, {SO: {"neon": "3DF0E4", "puls": 0.9}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def pancernik_pas():
    S, SO = "Pas", "Swiec_Runy"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    q = P.przod(0.03)
    cz.append(loft(S, [(0, q[1] - 0.14, q[2]), (0, q[1] + 0.14, q[2])], 0.17, 0.06, "a", n=5.0, segm=14, kopula=0.2,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.5], "ton": "ad"}]))
    cz += SZ.runa(SO, lambda x, y: (x, y, q[2] + 0.068), "R", 0.0, q[1], 0.085, "n", szer=0.026, grub=0.018)
    for x in (0.4, -0.4, 0.62, -0.62):
        cz.append(kula(SO, P.punkt(x, wys=0.012), 0.03, "n", segm=6, n=4))
    return PR.rzecz("pas", "Pas Pancernika Ruin", "Ruin Armadillo Belt", (850, 95, 1060, 210),
                    {S: _s("LowerTorso", 1300), SO: _s("LowerTorso", 200, "3DF0E4")}, cz,
                    {"Efekt_Iskry": (0.0, 0.77, 0.9)}, {SO: {"neon": "3DF0E4", "puls": 0.9}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def pancernik_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="aj")
    cz[0]["tony"][0:0] = [{"y": [0.2, 0.42], "kat": [k, k + 9], "ton": "ad"} for k in range(4, 360, 30)]   # kanelury
    cz.append(loft(SG, [(BX, 0.455, 0), (BX, 0.515, 0)], [0.315, 0.335], [0.305, 0.325], "aj", n=3.4, segm=24,
                   kopula=0.12, tony=[{"ny": [-1.0, -0.4], "ton": "ad"}]))
    cz += SZ.stopa(SS, "ad", "a", "c", rodzaj="but", nosek="a")
    return PR.rzecz("buty", "Buty Pancernika Ruin", "Ruin Armadillo Greaves", (1080, 60, 1315, 255),
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def pancernik_ruin():
    return PR.zestaw("Wojownik, Dżungla", [pancernik_helm(), pancernik_klata(), pancernik_rekawice(),
                                           pancernik_pas(), pancernik_buty()])


# =========================================================================== PIÓRA JAGUARA CIENIA (Zwiadowca, Dżungla)
# Czarny jaguar w złote cętki, fioletowe pióra. Maska tylko na czole. Broń: Łuk Jaguara Cienia (FFC83D / 9A5CF0).
PJ = {"a": "3A3640", "ad": "26232B", "aj": "57525F", "c": "141217",
      "z": "E2A93B", "zj": "F6CF6A", "zd": "A87A22",
      "f": "7B4FC2", "fj": "A47BE6",
      "k": "E9E2CF",
      "u": "F0A6B4", "n": "FFC83D"}
JA = Zestaw("legenda_jaguar", "Pióra Jaguara Cienia", "zwiadowca", DZUNGLA, PJ, "FFC83D", "9A5CF0")


def jaguar_helm():
    S, SO = "Helm", "Swiec_Cetki"
    cz = SZ.skorupa(S, "a", "aj", "c", rant=None, policzki=None, plyty=0)
    cz += SZ.sklepienie(S, "a", "aj", rant="z")
    # pysk jaguara na czole (nad oczami kota), nos i dwa kły
    cz.append(loft(S, [(0, 3.3, 0.8), (0, 3.27, 1.15), (0, 3.25, 1.36)], [0.4, 0.34, 0.24], [0.19, 0.17, 0.12], "aj",
                   n=2.6, segm=18, szer=(1, 0, 0), kopula=0.6, ile=7, tony=[{"ny": [-1.0, -0.45], "ton": "ad"}]))
    cz.append(kula(S, (0, 3.33, 1.4), 0.1, "c", skala=(1.3, 0.8, 0.8), segm=10, n=5))
    cz += obie(stozek(S, (0.2, 3.14, 1.2), (0.2, 2.985, 1.24), 0.052, "k"))
    # oczy maski: ciemna oprawa i złote, świecące źrenice
    p = SZ.czolo_pkt(0.5, 3.5, 0.0)
    cz += obie(kula(S, p, 0.21, "c", skala=(1.0, 0.5, 0.2), rot=(0, 18, 16), segm=12, n=6))
    cz += obie(kula(SO, SZ.czolo_pkt(0.5, 3.5, 0.02), 0.16, "n", skala=(1.0, 0.42, 0.26), rot=(0, 18, 16), segm=12,
                    n=6))
    for kat, t in ((216, 0.42), (324, 0.42), (250, 0.8), (290, 0.8), (140, 0.36), (40, 0.36), (118, 0.72),
                   (62, 0.72), (90, 0.4)):                                    # cętki
        cz.append(kula(SO, SZ.kopula_pkt(kat, t, -0.01), 0.062, "n", segm=6, n=4))
    for czub, ton, jas in (((-0.74, 4.46, -0.62), "f", "fj"), ((-0.38, 4.7, -0.68), "z", "zj"),
                           ((0.0, 4.8, -0.7), "f", "fj"), ((0.38, 4.7, -0.68), "z", "zj"),
                           ((0.74, 4.46, -0.62), "f", "fj")):                 # pióropusz
        cz.append(_pioro(S, (czub[0] * 0.14, 3.88, -0.3), czub, ton, jas))
    return JA.rzecz("helm", "Maska Jaguara Cienia", "Shadow Jaguar Mask", (55, 280, 250, 570),
                    {S: _s("Head", 4600), SO: _s("Head", 500, "FFC83D")}, cz,
                    {"Efekt_Iskry": (0.0, 3.5, 1.15)}, {SO: {"neon": "FFC83D", "puls": 0.6}}, "puls,aura",
                    uszy=JA.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def jaguar_klata():
    S, SP, SN, SO = "Klata", "Peleryna", "Naramiennik", "Swiec_Cetki"
    K = SZ.Kirys(S, "ad", "a", rabek="z", kolnierz="z", n=3.4)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(-0.5, 1.8), (-0.25, 1.7), (0.0, 1.66), (0.25, 1.7), (0.5, 1.8)], "z", s0=0.04, grub=0.03))
    cz.append(K.guz(S, 0.0, 1.66, 0.085, "zj", plaski=0.5, n=4, wys=0.02))
    for x, y in ((-0.38, 1.42), (0.34, 1.36), (-0.1, 1.2), (0.42, 1.12), (-0.44, 1.1)):
        q = K.punkt(x, y, 0.016)
        cz.append(SZ.luk_plaski(SO, q, 0.06, 40, 320, 0.032, "n", grub=0.016))
    P = SZ.Plaszcz(ton="ad", jasny="a", rant="z", tony=[{"y": [1.7, 1.95], "ton": "z"}])   # peleryna z fałdami (5.12)
    cz += P.czesci()
    for i, t in ((1, 0.3), (2, 0.16), (3, 0.36), (4, 0.2), (5, 0.34), (2, 0.62), (3, 0.8), (4, 0.64), (1, 0.74),
                 (5, 0.76)):                                                  # złote cętki — w siatce fałd, ruszają się z nią
        cz.append(SZ.luk_plaski(P.siatka(t), P.punkt(i, t, 0.0), 0.07, 40, 320, 0.04, "z", grub=0.02))
    cz += SZ.naramiennik(SN, "a", "aj", rant="z", spod="c", skala=1.0)
    for x, z in ((0.9, 0.18), (1.12, -0.12), (1.2, 0.2)):
        cz.append(kula(SN, (x, 2.045 - abs(z) * 0.12, z), 0.045, "z", segm=6, n=4))
    return JA.rzecz("klata", "Peleryna Jaguara Cienia", "Shadow Jaguar Cape", (300, 285, 570, 580),
                    {S: _s("UpperTorso", 2400), SO: _s("UpperTorso", 900, "FFC83D"), **P.siatki(),
                     SN: _s("LeftUpperArm", 900, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.45, 0.78)}, {SO: {"neon": "FFC83D", "puls": 0.6}}, "puls,aura",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def jaguar_rekawice():
    S, SO = "Rekawica", "Swiec_Cetki"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="z", mankiet_cien="zd", pasy=False)
    cz += SZ.pazury(S, "k", "k", ile=4, dl=0.68, klykcie="aj")
    cz.append(klejnot(S, SZ.na_dloni(0, 0.03, -0.01), 0.105, 0.14, "z", segm=4, skala=(1.0, 1.0, 0.3)))
    cz.append(klejnot(SO, SZ.na_dloni(0, 0.03, 0.025), 0.055, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    return JA.rzecz("rekawice", "Pazury Jaguara Cienia", "Shadow Jaguar Claws", (595, 335, 825, 555),
                    {S: _s("LeftHand", 1400, para="x"), SO: _s("LeftHand", 60, "FFC83D", "x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.4)}, {SO: {"neon": "FFC83D", "puls": 0.6}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def jaguar_pas():
    S, SO = "Pas", "Swiec_Cetki"
    P = SZ.Pas(S, "ad", brzeg="c")
    cz = [P.bryla()]
    q = P.przod(0.03)
    cz.append(kula(S, q, 0.125, "z", skala=(1.15, 1.1, 0.34), segm=10, n=6, tony=[{"ny": [-1.0, -0.3], "ton": "zd"}]))
    cz.append(kula(S, P.przod(0.055), 0.075, "ad", skala=(1.1, 1.05, 0.3), segm=8, n=4))
    for x, dl in ((-0.6, 0.16), (-0.36, 0.2), (0.36, 0.2), (0.6, 0.16)):      # kły
        a = P.punkt(x, wys=0.03, y=0.685)
        cz.append(stozek(S, a, (a[0] * 1.02, 0.685 - dl, a[2] + 0.02), 0.058, "k"))
    for x in (-0.48, -0.22, 0.22, 0.48):
        cz.append(kula(SO, P.punkt(x, wys=0.012), 0.032, "n", segm=6, n=4))
    return JA.rzecz("pas", "Pas Jaguara Cienia", "Shadow Jaguar Belt", (850, 385, 1060, 520),
                    {S: _s("LowerTorso", 1500), SO: _s("LowerTorso", 100, "FFC83D")}, cz,
                    {"Efekt_Iskry": (0.0, 0.77, 0.9)}, {SO: {"neon": "FFC83D", "puls": 0.6}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def jaguar_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="z")
    for zn in (1, -1):                                                        # złote V na przedzie cholewy
        cz.append(loft(SG, [(BX + 0.21 * zn, 0.43, 0.19), (BX + 0.11 * zn, 0.375, 0.262), (BX, 0.31, 0.287)], 0.02,
                       0.03, "z", segm=5, szer=(0, 0, 1), kopula=0.6, ile=5, bez_decymacji=True))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="lapa")
    cz += SZ.pazury_stopy(SS, "k", "k")
    cz.append(loft(SS, [(BX - 0.3, 0.19, 0.2), (BX, 0.245, 0.2), (BX + 0.3, 0.19, 0.2)], 0.03, 0.055, "z", segm=6,
                   szer=(0, 0, 1), kopula=0.5, ile=7))
    return JA.rzecz("buty", "Łapy Jaguara Cienia", "Shadow Jaguar Paws", (1075, 355, 1320, 555),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1200, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def jaguar_cienia():
    return JA.zestaw("Zwiadowca, Dżungla", [jaguar_helm(), jaguar_klata(), jaguar_rekawice(), jaguar_pas(),
                                            jaguar_buty()])


# =========================================================================== INSYGNIA KAPŁANA ZAĆMIENIA (Mag, Dżungla)
# Ciemny fiolet i złoto, czarna tarcza zaćmienia w złotej koronie. Sama korona (bez hełmu). Broń: Berło (FFC23A).
PZ = {"a": "30244A", "ad": "211833", "aj": "4A3870", "c": "120D1B",
      "z": "E0A83A", "zj": "F8D36A", "zd": "A27420",
      "f": "9A5CF0", "o": "0E0B14",
      "u": "F0A6B4", "n": "FFC23A"}
KZ = Zestaw("legenda_kaplan_zacmienia", "Kapłan Zaćmienia", "mag", DZUNGLA, PZ, "FFC23A", "FF8A1E")


def _zacmienie(S, SO, srodek, r, grub=0.3):
    """Czarna tarcza w złotym pierścieniu ze świecącą koroną (płaszczyzna XY, przodem do +Z)."""
    x, y, z = srodek
    return [kula(S, (x, y, z), r * 1.27, "z", skala=(1.0, 1.0, 0.16), segm=16, n=6,
                 tony=[{"ny": [-1.0, -0.3], "ton": "zd"}]),
            kula(S, (x, y, z + r * 0.1), r, "o", skala=(1.0, 1.0, grub), segm=14, n=6),
            SZ.luk_plaski(SO, (x, y, z + r * 0.27), r * 1.13, 0, 360, r * 0.2, "n", grub=0.02, ostre=False, ile=17)]


def kaplan_helm():
    S, SO = "Helm", "Swiec_Korona"
    cz = SZ.sklepienie(S, "a", "aj", rant=None, tony=[{"y": [2.9, 3.31], "ton": "z"}, {"y": [3.31, 3.34], "ton": "zd"}])
    for kat, szczyt, r in ((270, 4.22, 0.17), (238, 3.96, 0.14), (302, 3.96, 0.14), (205, 3.8, 0.125),
                           (335, 3.8, 0.125), (150, 3.72, 0.115), (30, 3.72, 0.115), (90, 3.76, 0.12)):
        p0 = SZ.kopula_pkt(kat, 0.15, -0.03)
        p1 = SZ.kopula_pkt(kat, 0.15, 0.09)
        cz.append(stozek(S, p0, (p1[0], szczyt, p1[2]), r, "z", tony=[{"t": [0.62, 1.0], "ton": "zj"}]))
    cz += _zacmienie(S, SO, (0.0, 3.38, 1.13), 0.2)
    for i in range(8):                                                        # promienie korony
        k = math.radians(22.5 + 45 * i)
        cz.append(stozek(SO, (math.cos(k) * 0.25, 3.38 + math.sin(k) * 0.25, 1.17),
                         (math.cos(k) * 0.37, 3.38 + math.sin(k) * 0.37, 1.16), 0.034, "n", segm=5))
    for kat in (221, 319):
        cz.append(klejnot(S, SZ.kopula_pkt(kat, 0.13, 0.02), 0.075, 0.11, "f", segm=4, skala=(1.0, 1.0, 0.7)))
    return KZ.rzecz("helm", "Korona Kapłana Zaćmienia", "Eclipse Priest Crown", (55, 595, 255, 870),
                    {S: _s("Head", 3800), SO: _s("Head", 400, "FFC23A")}, cz,
                    {"Efekt_Iskry": (0.0, 3.38, 1.35)}, {SO: {"neon": "FFC23A", "puls": 0.7, "migotanie": True}},
                    "puls,aura", uszy=KZ.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def kaplan_klata():
    S, SD, SR, SRG, SN, SO = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora", "Naramiennik", "Swiec_Korona"
    K = SZ.Kirys(S, "a", "aj", rabek="z", kolnierz="z", n=3.2, tony=[{"y": [1.0, 1.84], "kat": [252, 288], "ton": "ad"}])
    cz = [K.bryla()]
    for zn in (1, -1):
        cz.append(K.zyla(S, [(0.36 * zn, 1.84), (0.26 * zn, 1.55), (0.21 * zn, 1.25), (0.19 * zn, 1.0)], "z",
                         s0=0.04, grub=0.03))
        q = K.punkt(0.47 * zn, 1.66, 0.016)
        cz.append(SZ.luk_plaski(S, q, 0.065, 70 if zn > 0 else -110, 290 if zn > 0 else 110, 0.045, "z", grub=0.018))
    p = K.punkt(0.0, 1.46, 0.0)
    cz += _zacmienie(S, SO, (0.0, 1.46, p[2] + 0.01), 0.125)
    cz += SZ.naramiennik(SN, "ad", "a", rant="z", spod="c", skala=1.08)
    cz += SZ.dol_szaty(SD, "a", "aj", rant="z", spod="c", pas_przod="ad")
    cz += SZ.rekaw(SR, "a", "aj", rant="z", spod="c")
    cz += SZ.rekaw_gora(SRG, "a", "aj", "c")
    return KZ.rzecz("klata", "Szata Kapłana Zaćmienia", "Eclipse Priest Robe", (295, 600, 575, 885),
                    {S: _s("UpperTorso", 2600), SO: _s("UpperTorso", 300, "FFC23A"), SD: _s("LowerTorso", 900),
                     SR: _s("LeftLowerArm", 700, para="x"), SRG: _s("LeftUpperArm", 600, para="x"),
                     SN: _s("LeftUpperArm", 900, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.46, 0.85)}, {SO: {"neon": "FFC23A", "puls": 0.7, "migotanie": True}},
                    "puls,aura", zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def kaplan_rekawice():
    S, SO = "Rekawica", "Swiec_Korona"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="ad", mankiet_cien="z", pasy=False)
    cz[0]["tony"] += [{"y": [1.06, 1.3], "ton": "z"}]
    cz.append(klejnot(S, SZ.na_dloni(0, 0.02, -0.015), 0.13, 0.17, "z", segm=4, skala=(1.0, 1.0, 0.3)))
    cz.append(klejnot(S, SZ.na_dloni(0, 0.02, 0.0), 0.09, 0.12, "ad", segm=4, skala=(1.0, 1.0, 0.4)))
    cz.append(kula(SO, SZ.na_dloni(0, 0.02, 0.035), 0.034, "n", segm=6, n=4))
    return KZ.rzecz("rekawice", "Rękawice Kapłana Zaćmienia", "Eclipse Priest Gloves", (605, 625, 830, 860),
                    {S: _s("LeftHand", 1100, para="x"), SO: _s("LeftHand", 60, "FFC23A", "x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.4)}, {SO: {"neon": "FFC23A", "puls": 0.7}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def kaplan_pas():
    S, SO = "Pas", "Swiec_Korona"
    P = SZ.Pas(S, "ad", brzeg="z")
    cz = [P.bryla()]
    q = P.przod(0.045)
    cz += _zacmienie(S, SO, (0.0, q[1], q[2]), 0.15)
    zf = q[2] + 0.05
    cz.append(loft(S, [(0, 0.66, zf - 0.04), (0, 0.5, zf + 0.03), (0, 0.4, zf + 0.04), (0, 0.33, zf + 0.04)],
                   [0.16, 0.16, 0.14, 0.02], 0.03, "ad", n=3.0, segm=10, szer=(1, 0, 0), konce=("kopula", "szpic"),
                   kopula=0.3, ile=8, tony=[{"y": [0.2, 0.42], "ton": "z"}]))
    return KZ.rzecz("pas", "Pas Kapłana Zaćmienia", "Eclipse Priest Belt", (850, 655, 1060, 845),
                    {S: _s("LowerTorso", 1500), SO: _s("LowerTorso", 200, "FFC23A")}, cz,
                    {"Efekt_Iskry": (0.0, 0.77, 0.95)}, {SO: {"neon": "FFC23A", "puls": 0.7, "migotanie": True}},
                    "puls", okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def kaplan_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="z")
    cz.append(SZ.luk_plaski(SG, (BX, 0.31, 0.287), 0.065, 200, 520, 0.035, "z", grub=0.016))
    cz.append(loft(SG, [(BX, 0.24, 0.286), (BX, 0.19, 0.29)], 0.02, 0.03, "z", segm=5, szer=(0, 0, 1), kopula=0.6,
                   bez_decymacji=True))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="szpic", nosek="z")
    return KZ.rzecz("buty", "Buty Kapłana Zaćmienia", "Eclipse Priest Boots", (1070, 650, 1335, 875),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kaplan_zacmienia():
    return KZ.zestaw("Mag, Dżungla", [kaplan_helm(), kaplan_klata(), kaplan_rekawice(), kaplan_pas(), kaplan_buty()])


LEGENDY = {"legenda_krol_topieli": krol_topieli, "legenda_lowca_ognikow": lowca_ognikow,
           "legenda_arcydruid": arcydruid, "legenda_pancernik": pancernik_ruin, "legenda_jaguar": jaguar_cienia,
           "legenda_kaplan_zacmienia": kaplan_zacmienia}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LEGENDY.items():
        zg.ZESTAWY[id_] = fn
