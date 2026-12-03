# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — Unique. Pilot: Smoczy Rycerz Burzy (Wojownik; arkusz unique_3_sety.jpg, rząd 1), 3.12.2026.
Status: propozycja. Metoda i język części: zbroje_gladkie.py. Broń zestawu (Miecz Gromu, bronie_gladkie_unique.smok)
i tarcza (Skrzydło Smoka Burzy) są już w grze — zbroja świeci tym samym błękitem (5FD3FF pęknięcia i oczy, 2EC8FF
kryształ).

Wszystkie liczby w ŚWIECIE kota w spoczynku (studa): +X lewa strona kota, +Y góra, +Z przód. Obwiednia ciała 7 ras
(pula_wojownika_stroje.pudla): głowa x ±0,87, y 1,83–3,37, z ±0,77 (twarz na z = +0,77: oczy do y 2,94, pyszczek 2,27);
tułów górny x ±0,77, y 0,94–1,90, z ±0,60; tułów dolny x ±0,75, z −0,67…+0,62; ramię x 0,55–1,17, y 1,41–1,87;
dłoń x 0,63–1,09, y 0,69–1,07, z ±0,24; goleń x 0,07–0,55, y 0,15–0,49, z ±0,23; stopa y −0,02–0,20, z −0,21…+0,69.

Zasady z EKWIPUNEK.md i ZLECENIE.md: twarz kota w OTWARTEJ PASZCZY smoka (górna szczęka nad czołem, dolna pod
pyszczkiem), uszy w osłonach robionych przez grę z uszu rasy (pole „uszy”), rękawice tylko na dłoń, buty do kolana.
Iskry i chmurka burzowa z ikony to efekty (zaczepy Efekt_* w <id>_efekty.json), nie geometria.
"""
import math

from swiat.postacie import zbroje_gladkie as ZG

loft, stozek, kula, klejnot, obie, lustro, luski = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie, ZG.lustro, ZG.luski
_r = ZG._r

PALETA = {
    "l": "46546A", "ld": "2F3A4D", "lj": "6F829C", "c": "212938",          # łuska: baza, cień, połysk, spód
    "z": "E3AE3F", "zj": "F6D27A", "zd": "AD7A28",                          # złoto
    "k": "F3E7C3", "kd": "D6C08C",                                          # kość (rogi, kły)
    "s": "AEB9C7", "sd": "76829A",                                          # srebro oprawy
    "pz": "9FE7FF", "pzj": "DDF7FF",                                        # pazury (lód)
    "n": "5FD3FF", "nk": "2EC8FF",                                          # świecenie
}
NEON, NEON_K = "5FD3FF", "2EC8FF"
ARKUSZ = "unique_3_sety.jpg"
RZAD = (8, 292)                                     # y ikon rzędu Smoczego Rycerza na arkuszu


def _ikona(x0, x1):
    return (x0, RZAD[0], x1, RZAD[1])


def _efekty(id_, nazwa, zaczepy, czesci, efekty):
    return {"id": id_, "nazwa": nazwa, "set": "Smoczy Rycerz Burzy", "klasa": "wojownik", "rzadkosc": "unique",
            "kolor_efektu": "4FC3FF", "kolor_efektu2": "FFFFFF", "efekty": efekty, "zaczepy": zaczepy,
            "czesci": czesci,
            "slowa": "słowa jak w swiat/efekty_broni/README.md (gra je klient efektów broni): puls, luki, aura, "
                     "pyl, krytyk, pryzmat; własne zbroi: chmura (StrojeKotaSiatki)",
            "budzet_czasteczek": {"cala_zbroja_spoczynek": 13, "cala_zbroja_ruch": 19,
                                  "inni": "połowa, bez PointLight", "niska_jakosc": "same Swiec_"}}


# =========================================================================== hełm: głowa smoka, twarz w paszczy
def helm():
    S, SO = "Helm", "Swiec_Oczy"
    cz = []
    # tylna skorupa: kark i boki głowy; przód chowa się w głowie (z do +0,47 < 0,77) — twarz zostaje odsłonięta
    # (cztery zachodzące płyty karku, każda rozszerza się ku dołowi — jak łuska na szyi smoka)
    plyty = [(2.00, 1.01, 0.69), (2.02, 1.04, 0.72), (2.075, 1.033, 0.715), (2.29, 1.005, 0.695),
             (2.295, 1.04, 0.72), (2.35, 1.033, 0.715), (2.57, 1.005, 0.695),
             (2.575, 1.04, 0.72), (2.63, 1.033, 0.715), (2.85, 1.005, 0.695),
             (2.855, 1.04, 0.72), (2.91, 1.033, 0.715), (3.16, 1.02, 0.705)]
    cz.append(loft(S, [(0, y, -0.20) for y, _a, _b in plyty], [a for _y, a, _b in plyty],
                   [b for _y, _a, b in plyty], "l", n=4.5, segm=28, kopula=0.06, bez_decymacji=True,
                   tony=[{"y": [2.295, 2.35], "ton": "lj"}, {"y": [2.575, 2.63], "ton": "lj"},
                         {"y": [2.855, 2.91], "ton": "lj"}, {"ny": [-1.0, -0.5], "ton": "c"},
                         {"y": [1.9, 2.075], "ton": "z"}, {"kat": [197, 216], "ton": "z"},
                         {"kat": [324, 343], "ton": "z"}]))
    # czaszka nad czołem: okrywa wierzch głowy, dolna krawędź tuż nad oczami kota
    cz.append(loft(S, [(0, 3.10, 0.0), (0, 3.26, 0.0), (0, 3.43, 0.0), (0, 3.55, -0.02)],
                   [1.035, 1.04, 1.035, 0.91], [0.935, 0.94, 0.935, 0.81], "l", n=4.5, segm=28, kopula=0.3, ile=8,
                   bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.0], "ton": "lj"}, {"y": [2.9, 3.135], "kat": [205, 335], "ton": "z"}]))
    # górna szczęka (pysk) nad czołem, lekko uniesiona
    cz.append(loft(S, [(0, 3.27, 0.55), (0, 3.30, 0.95), (0, 3.33, 1.25), (0, 3.36, 1.45)],
                   [0.64, 0.56, 0.47, 0.36], [0.25, 0.22, 0.19, 0.15], "l", n=2.6, segm=20, kopula=0.55, ile=7,
                   tony=[{"ny": [0.5, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.5], "ton": "c"}]))
    for zn in (1, -1):
        cz.append(kula(S, (0.16 * zn, 3.505, 1.36), 0.066, "ld", skala=(1.0, 0.8, 1.2), segm=8, n=5))     # nozdrza
    # łuki brwiowe (złoto) nad oczami smoka
    cz += obie(loft(S, [(0.42, 3.445, 0.97), (0.72, 3.50, 0.955), (0.99, 3.475, 0.72), (1.055, 3.39, 0.38)],
                    0.062, 0.055, "z", segm=8, szer=(0, 1, 0), kopula=0.8, ile=7))
    # oczy smoka: świecą
    cz.append(kula(SO, (0.72, 3.255, 0.925), 0.14, "n", skala=(1.0, 0.56, 0.42), rot=(0, 0, 16), segm=12, n=6))
    cz.append(kula(SO, (-0.72, 3.255, 0.925), 0.14, "n", skala=(1.0, 0.56, 0.42), rot=(0, 0, -16), segm=12, n=6))
    # dolna szczęka pod pyszczkiem kota
    cz.append(loft(S, [(0, 2.00, 0.10), (0, 1.99, 0.60), (0, 1.975, 1.00), (0, 1.965, 1.28)],
                   [0.98, 0.92, 0.68, 0.42], [0.10, 0.10, 0.09, 0.075], "l", n=2.5, segm=20, kopula=0.5, ile=7,
                   tony=[{"ny": [-0.35, 0.35], "ton": "z"}, {"ny": [0.35, 1.0], "ton": "c"}]))
    # kły: górne zwisają z pyska, dolne stoją na szczęce
    for x, z, y, dl, r in ((0.52, 0.98, 3.07, 0.11, 0.05), (0.43, 1.14, 3.10, 0.11, 0.048),
                           (0.34, 1.30, 3.14, 0.12, 0.048), (0.24, 1.45, 3.18, 0.23, 0.06),
                           (0.08, 1.52, 3.22, 0.10, 0.042)):
        cz += obie(stozek(S, (x, y + 0.04, z), (x, y - dl, z + 0.02), r, "k"))
    for x, z, dl, r in ((0.52, 1.00, 0.25, 0.066), (0.33, 1.22, 0.16, 0.05), (0.70, 0.84, 0.15, 0.05),
                        (0.12, 1.31, 0.13, 0.044)):
        cz += obie(stozek(S, (x, 2.02, z), (x * 0.97, 2.05 + dl, z - 0.01), r, "k"))
    # rogi: duże z tyłu głowy (za uszami), małe na policzkach; złota nasada i końcówka
    rog = [{"t": [0.0, 0.13], "ton": "z"}, {"t": [0.13, 0.19], "ton": "zd"}, {"t": [0.74, 1.0], "ton": "zj"}]
    cz += obie(loft(S, [(0.42, 3.40, -0.60), (0.60, 3.74, -0.92), (0.76, 4.02, -1.32), (0.86, 4.18, -1.72)],
                    [0.17, 0.14, 0.09, 0.02], [0.17, 0.14, 0.09, 0.02], "k", segm=10, konce=("kopula", "szpic"),
                    kopula=0.5, ile=12, tony=rog, bez_decymacji=True))
    cz += obie(loft(S, [(0.99, 2.72, -0.45), (1.15, 2.84, -0.82), (1.22, 2.99, -1.18)],
                    [0.10, 0.07, 0.015], [0.10, 0.07, 0.015], "k", segm=8, konce=("kopula", "szpic"), kopula=0.5,
                    ile=9, tony=rog, bez_decymacji=True))
    cz += obie(stozek(S, (1.01, 2.30, -0.28), (1.22, 2.26, -0.60), 0.06, "k"))
    cz += obie(stozek(S, (1.01, 2.15, 0.02), (1.20, 2.09, -0.25), 0.052, "k"))
    # grzebień wzdłuż czaszki
    for z, y, h in ((0.32, 3.64, 0.20), (-0.02, 3.70, 0.28), (-0.38, 3.66, 0.30), (-0.70, 3.54, 0.26)):
        cz.append(stozek(S, (0, y, z), (0, y + h, z - 0.15), 0.095, "ld", segm=8,
                         tony=[{"t": [0.55, 1.0], "ton": "lj"}]))
    for y, h in ((3.20, 0.24), (2.92, 0.22), (2.64, 0.20), (2.36, 0.17)):                # grzbiet po karku
        cz.append(stozek(S, (0, y, -0.88), (0, y + h * 0.75, -0.90 - h), 0.085, "ld", segm=8,
                         tony=[{"t": [0.55, 1.0], "ton": "lj"}]))
    efekty = _efekty("unique_smok_helm", "Hełm Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [0.0, 4.0, -1.3], "opis": "między rogami: iskry"},
        "Efekt_Luk0": {"pos": [0.86, 4.18, -1.72], "opis": "szpic lewego rogu"},
        "Efekt_Luk1": {"pos": [-0.86, 4.18, -1.72], "opis": "szpic prawego rogu"},
        "Efekt_Chmura": {"pos": [0.0, 4.75, -0.2], "opis": "chmurka burzowa nad głową"}},
        {SO: {"neon": NEON, "puls": 0.8}}, "luki,puls,chmura,pryzmat")
    return {"id": "unique_smok_helm", "rzecz": "helm", "nazwa": "Hełm Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Helm", "paleta": PALETA, "ikona": _ikona(30, 292),
            "siatki": {S: {"kosc": "Head", "budzet": 5600}, SO: {"kosc": "Head", "budzet": 300, "neon": NEON}},
            "czesci": cz, "uszy": {"kolor": PALETA["l"], "srodek": PALETA["z"]},
            "ukrywa": ZG.WLOSY_HELMU + ("^Warkocz",),
            # brwi, powieki i blizna rasy wchodzą górą pod okap hełmu, jak pod daszek (twarz zostaje odsłonięta)
            "przechodzi": ["^Brew", "^Powieka", "^Blizna"],
            "okrywa": [("Head", (-0.87, 0.63, -0.77), (0.87, 0.87, 0.77)),            # wierzch głowy (od okapu)
                       ("Head", (-0.87, -0.35, -0.77), (0.87, 0.87, 0.15))],          # tył i boki głowy
            "efekty": efekty, "ujecia": [{"nazwa": "czesc", "kamera": (0.7, 0.22, 1.0)}]}


# =========================================================================== kirys z pęknięciami + naramienniki-smoki
KL_Y = [0.90, 0.99, 1.20, 1.45, 1.70, 1.86]
KL_A = [0.88, 0.82, 0.84, 0.87, 0.86, 0.72]
KL_B = [0.75, 0.68, 0.70, 0.73, 0.71, 0.60]
KL_N = 3.6


def _kirys_przekroj(y):
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(KL_Y, np.column_stack([KL_A, KL_B]))(y)
    return float(f[0]), float(f[1])


def _pekniecie(siatka, sciezka, szer0, szer1, tyl=False):
    """Pęknięcie na powierzchni kirysu: ścieżka (x, y) na przodzie (albo tyle), wypukła świecąca żyła."""
    pts = []
    for x, y in sciezka:
        a, b = _kirys_przekroj(y)
        z, nx, nz = ZG.superelipsa_z(x, a, b, KL_N)
        zn = -1.0 if tyl else 1.0
        pts.append((x + nx * 0.004, y, zn * (z + nz * 0.004)))
    n = len(pts)
    dx = abs(sciezka[-1][0] - sciezka[0][0])
    dy = abs(sciezka[-1][1] - sciezka[0][1])
    a = [szer0 + (szer1 - szer0) * i / (n - 1.0) for i in range(n)]
    return loft(siatka, pts, a, 0.02, "n", segm=5, szer=(1, 0, 0) if dy >= dx else (0, 1, 0), kopula=0.6,
                ile=max(5, n * 2), bez_decymacji=True)


PEKNIECIA = (
    ([(0.02, 1.80), (-0.05, 1.66), (0.06, 1.52), (-0.03, 1.38), (0.05, 1.22), (0.0, 1.05)], 0.036, 0.02),
    ([(-0.05, 1.66), (-0.25, 1.70), (-0.42, 1.62), (-0.62, 1.66)], 0.03, 0.012),
    ([(0.06, 1.52), (0.26, 1.60), (0.40, 1.72), (0.60, 1.70)], 0.03, 0.012),
    ([(-0.03, 1.38), (-0.24, 1.42), (-0.40, 1.30), (-0.64, 1.36)], 0.03, 0.012),
    ([(0.05, 1.22), (0.27, 1.30), (0.44, 1.22), (0.65, 1.28)], 0.03, 0.012),
    ([(-0.24, 1.42), (-0.30, 1.22), (-0.22, 1.06)], 0.026, 0.012),
    ([(0.26, 1.60), (0.36, 1.44), (0.27, 1.30)], 0.026, 0.02),
    ([(-0.42, 1.62), (-0.47, 1.48), (-0.40, 1.30)], 0.024, 0.02),
    ([(0.44, 1.22), (0.50, 1.07)], 0.024, 0.011),
)
PEKNIECIA_TYL = (
    ([(-0.02, 1.78), (0.05, 1.62), (-0.06, 1.46), (0.04, 1.30), (-0.02, 1.08)], 0.036, 0.02),
    ([(0.05, 1.62), (0.28, 1.70), (0.50, 1.62), (0.64, 1.68)], 0.03, 0.012),
    ([(-0.06, 1.46), (-0.28, 1.54), (-0.46, 1.44), (-0.64, 1.50)], 0.03, 0.012),
    ([(0.04, 1.30), (0.26, 1.24), (0.42, 1.32), (0.62, 1.22)], 0.03, 0.012),
    ([(-0.28, 1.54), (-0.34, 1.34), (-0.24, 1.14)], 0.026, 0.012),
    ([(0.26, 1.24), (0.32, 1.08)], 0.024, 0.011),
)


def klata():
    S, SP, SN, SNO = "Klata", "Swiec_Pekniecia", "Naramiennik", "Swiec_OczyNaramiennika"
    cz = []
    cz.append(loft(S, [(0, y, 0) for y in KL_Y], KL_A, KL_B, "l", n=KL_N, segm=32, kopula=0.12, ile=16,
                   tony=[{"ny": [0.5, 1.0], "ton": "lj"},
                         {"y": [0.78, 0.995], "ton": "z"}, {"y": [1.835, 2.1], "ton": "z"}]))
    for sciezka, s0, s1 in PEKNIECIA:
        cz.append(_pekniecie(SP, sciezka, s0, s1))
    for sciezka, s0, s1 in PEKNIECIA_TYL:
        cz.append(_pekniecie(SP, sciezka, s0, s1, tyl=True))
    # naramiennik (lewy; prawy = ta sama siatka obrócona o 180° wokół Y): łeb smoka pyskiem na zewnątrz
    cz.append(loft(SN, [(0.60, 1.72, 0), (0.84, 1.79, 0), (1.05, 1.80, 0), (1.26, 1.74, 0), (1.40, 1.66, 0)],
                   [0.34, 0.43, 0.42, 0.37, 0.18], [0.20, 0.24, 0.25, 0.20, 0.11], "l", n=2.6, segm=20,
                   szer=(0, 0, 1), kopula=0.6, ile=9,
                   tony=[{"ny": [0.5, 1.0], "ton": "lj"}, {"ny": [-0.8, -0.12], "ton": "z"},
                         {"ny": [-1.0, -0.8], "ton": "c"}]))
    rog = [{"t": [0.0, 0.2], "ton": "z"}, {"t": [0.75, 1.0], "ton": "zj"}]
    for zn in (1, -1):
        cz.append(kula(SNO, (1.16, 1.975, 0.22 * zn), 0.06, "n", skala=(1.25, 0.6, 0.85), segm=8, n=5))
        cz.append(loft(SN, [(1.00, 1.98, 0.26 * zn), (1.10, 2.15, 0.32 * zn), (1.22, 2.28, 0.38 * zn)],
                       [0.072, 0.05, 0.012], [0.072, 0.05, 0.012], "k", segm=8, konce=("kopula", "szpic"),
                       kopula=0.5, ile=7, tony=rog, bez_decymacji=True))
        cz.append(kula(SN, (1.38, 1.745, 0.07 * zn), 0.035, "ld", segm=6, n=4))                       # nozdrza
    efekty = _efekty("unique_smok_klata", "Zbroja Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [0.0, 1.45, 0.76], "opis": "środek napierśnika: iskry z pęknięć"},
        "Efekt_Luk0": {"pos": [0.60, 1.70, 0.55], "opis": "łuk 1: lewy górny koniec pęknięcia"},
        "Efekt_Luk1": {"pos": [-0.64, 1.36, 0.50], "opis": "łuk 1: prawy środek"},
        "Efekt_Luk2": {"pos": [0.64, 1.68, -0.52], "opis": "łuk 2 (plecy): lewa góra"},
        "Efekt_Luk3": {"pos": [-0.64, 1.50, -0.52], "opis": "łuk 2 (plecy): prawa strona"}},
        {SP: {"neon": NEON, "puls": 0.9, "migotanie": True}, SNO: {"neon": NEON, "puls": 0.8}},
        "aura,luki,puls,krytyk,pryzmat")
    return {"id": "unique_smok_klata", "rzecz": "klata", "nazwa": "Zbroja Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Plate", "paleta": PALETA, "ikona": _ikona(305, 580),
            "siatki": {S: {"kosc": "UpperTorso", "budzet": 2400},
                       SP: {"kosc": "UpperTorso", "budzet": 2600, "neon": NEON},
                       SN: {"kosc": "LeftUpperArm", "budzet": 1300, "para": "y180"},
                       SNO: {"kosc": "LeftUpperArm", "budzet": 200, "neon": NEON, "para": "y180"}},
            "czesci": cz, "zakrywa": ["UpperTorso"], "efekty": efekty,
            "okrywa": [("LeftUpperArm", (-0.31, 0.12, -0.31), (0.31, 0.24, 0.31))],   # bark pod naramiennikiem
            "przechodzi": ["^Futro ramie", "^Rekaw"],                                # ramię wychodzi spod naramiennika
            "ujecia": [{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}]}


# =========================================================================== rękawice: łapy z pazurami, złoty mankiet
def rekawice():
    S = "Rekawica"
    X = 0.86
    cz = []
    cz.append(loft(S, [(X, 1.07, 0), (X, 0.98, 0), (X, 0.86, 0), (X, 0.74, 0), (X, 0.67, 0)],
                   [0.315, 0.285, 0.29, 0.285, 0.24], [0.315, 0.285, 0.30, 0.295, 0.24], "l", n=3.0, segm=20,
                   kopula=0.3, ile=11,
                   tony=[{"y": [0.60, 0.72], "ton": "ld"}, {"y": [0.79, 0.825], "ton": "ld"},
                         {"y": [0.95, 0.985], "ton": "zd"}, {"y": [0.985, 1.3], "ton": "z"}]))
    for dx in (-0.17, 0.0, 0.17):
        cz.append(kula(S, (X + dx, 0.775, 0.275), 0.082, "lj", skala=(1.0, 1.15, 0.8), segm=8, n=5))     # kłykcie
        cz.append(stozek(S, (X + dx, 0.70, 0.21), (X + dx, 0.575, 0.37), 0.058, "pz", srodek=(X + dx, 0.64, 0.31),
                         tony=[{"t": [0.6, 1.0], "ton": "pzj"}]))
    efekty = _efekty("unique_smok_rekawice", "Rękawice Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [X, 0.9, 0.0], "opis": "lewa dłoń: iskry (prawa lustrzanie)"}}, {}, "pryzmat")
    return {"id": "unique_smok_rekawice", "rzecz": "rekawice", "nazwa": "Rękawice Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Gauntlets", "paleta": PALETA, "ikona": _ikona(590, 825),
            "siatki": {S: {"kosc": "LeftHand", "budzet": 1300, "para": "x"}},
            "czesci": cz, "zakrywa": ["LeftHand", "RightHand"], "efekty": efekty,
            "ujecia": [{"nazwa": "czesc", "kamera": (0.5, 0.3, 1.0)}]}


# =========================================================================== pas z kryształem
def pas():
    S, SK = "Pas", "Swiec_Krysztal"
    CZ = -0.028
    A, B, N = 0.845, 0.735, 6.0
    cz = []
    cz.append(loft(S, [(0, 0.665, CZ), (0, 0.77, CZ), (0, 0.875, CZ)], [A - 0.01, A, A - 0.01],
                   [B - 0.01, B, B - 0.01], "c", n=N, segm=32, kopula=0.05, ile=6,
                   tony=[{"y": [0.6, 0.705], "ton": "ld"}, {"y": [0.835, 0.95], "ton": "ld"}]))

    def na_pasie(x, tyl=False, wys=0.0):
        z, nx, nz = ZG.superelipsa_z(x, A, B, N)
        zn = -1.0 if tyl else 1.0
        return (x + nx * wys, 0.77, CZ + zn * (z + nz * wys))
    # oprawa i kryształ z przodu
    cz.append(kula(S, (0, 0.77, CZ + B + 0.005), 0.215, "s", skala=(1.0, 1.12, 0.26), segm=6, n=4,
                   tony=[{"ny": [-1.0, -0.2], "ton": "sd"}], bez_decymacji=True))
    cz.append(klejnot(SK, (0, 0.77, CZ + B + 0.05), 0.125, 0.185, "nk", segm=6, skala=(1.0, 1.0, 0.6)))
    for x in (0.34, -0.34):                                                   # klamry obok kryształu
        p = na_pasie(x, wys=0.012)
        cz.append(loft(S, [(p[0], 0.685, p[2]), (p[0], 0.855, p[2])], 0.07, 0.045, "s", n=4.0, segm=8,
                       kopula=0.3, tony=[{"ny": [-1.0, -0.3], "ton": "sd"}]))
    for x, tyl in ((0.60, False), (-0.60, False), (0.30, True), (-0.30, True), (0.62, True), (-0.62, True)):
        cz.append(klejnot(SK, na_pasie(x, tyl, wys=0.0), 0.05, 0.075, "nk", segm=4, skala=(1.0, 1.0, 1.0)))
    for x in (0.845, -0.845):
        cz.append(klejnot(SK, (x, 0.77, CZ), 0.05, 0.075, "nk", segm=4, rot=(0, 90, 0)))
    efekty = _efekty("unique_smok_pas", "Pas Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [0.0, 0.77, 0.80], "opis": "kryształ: iskry"}},
        {SK: {"neon": NEON_K, "puls": 0.7}}, "puls,pryzmat")
    return {"id": "unique_smok_pas", "rzecz": "pas", "nazwa": "Pas Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Belt", "paleta": PALETA, "ikona": _ikona(835, 1075),
            "siatki": {S: {"kosc": "LowerTorso", "budzet": 1500}, SK: {"kosc": "LowerTorso", "budzet": 400,
                                                                       "neon": NEON_K}},
            "czesci": cz, "efekty": efekty, "okrywa": [("LowerTorso", (-0.75, -0.18, -0.67), (0.75, -0.03, 0.62))],
            "przechodzi": ["^Ogon u nasady"],                                        # ogon wychodzi spod pasa
            "ujecia": [{"nazwa": "czesc", "kamera": (0.35, 0.45, 1.0)}]}


# =========================================================================== buty: smocze łapy z łuską i pazurami
def buty():
    SG, SS = "But_Golen", "But_Stopa"
    X = 0.3
    cz = []
    # goleń: trzy zachodzące na siebie płyty (rozszerzają się ku dołowi) i mankiet nad stopą
    gy = [0.505, 0.47, 0.44, 0.415, 0.41, 0.35, 0.325, 0.32, 0.26, 0.235, 0.23, 0.175]
    ga = [0.283, 0.281, 0.288, 0.296, 0.274, 0.288, 0.296, 0.274, 0.288, 0.296, 0.276, 0.29]
    cz.append(loft(SG, [(X, y, 0) for y in gy], ga, [v - 0.008 for v in ga], "l", n=3.4, segm=24, kopula=0.06,
                   bez_decymacji=True,
                   tony=[{"y": [0.412, 0.44], "ton": "lj"}, {"y": [0.322, 0.35], "ton": "lj"},
                         {"y": [0.232, 0.26], "ton": "lj"}, {"ny": [-1.0, -0.5], "ton": "c"},
                         {"y": [0.478, 0.6], "ton": "c"}]))
    cz.append(loft(SS, [(X, 0.10, -0.25), (X, 0.112, -0.05), (X, 0.105, 0.25), (X, 0.09, 0.50), (X, 0.075, 0.66)],
                   [0.21, 0.285, 0.30, 0.30, 0.26], [0.10, 0.128, 0.128, 0.112, 0.09], "l", n=2.8, segm=20,
                   kopula=0.5, ile=9, tony=[{"ny": [0.55, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.6], "ton": "c"}]))
    for dx in (-0.19, 0.0, 0.19):
        cz.append(kula(SS, (X + dx, 0.08, 0.70), 0.105, "l", skala=(1.0, 0.82, 1.15), segm=10, n=6,
                       tony=[{"ny": [0.4, 1.0], "ton": "lj"}]))
        cz.append(stozek(SS, (X + dx, 0.09, 0.76), (X + dx, 0.012, 1.0), 0.064, "pz",
                         srodek=(X + dx, 0.075, 0.91), tony=[{"t": [0.6, 1.0], "ton": "pzj"}]))
    cz.append(stozek(SS, (X, 0.11, -0.29), (X, 0.05, -0.47), 0.05, "pz"))                               # ostroga
    efekty = _efekty("unique_smok_buty", "Buty Smoczego Rycerza Burzy", {
        "Efekt_Smuga0": {"pos": [X, 0.02, -0.2], "opis": "lewa stopa, pięta: tlące się ślady (prawa lustrzanie)"},
        "Efekt_Smuga1": {"pos": [X, 0.02, 0.6], "opis": "lewa stopa, palce"}}, {}, "pyl,pryzmat")
    return {"id": "unique_smok_buty", "rzecz": "buty", "nazwa": "Buty Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Greaves", "paleta": PALETA, "ikona": _ikona(1075, 1315),
            "siatki": {SG: {"kosc": "LeftLowerLeg", "budzet": 1200, "para": "x"},
                       SS: {"kosc": "LeftFoot", "budzet": 1300, "para": "x"}},
            "czesci": cz, "zakrywa": ["LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot"], "efekty": efekty,
            "glowna": SS,                                  # zaczepy śladów siedzą w stopie
            "ujecia": [{"nazwa": "czesc", "kamera": (0.6, 0.35, 1.0)}]}


def smoczy_rycerz_burzy():
    return {"id": "unique_smok", "nazwa": "Smoczy Rycerz Burzy — zbroja Unique (Wojownik)", "arkusz": ARKUSZ,
            "podpis": "Pilot zbroi gładkich: ikony z arkusza Pawła | model | kot w całej zbroi (3 rasy + demon)",
            "klasa": "wojownik", "rzadkosc": "unique", "bron": "unique_smok", "tarcza": "tarcza_skrzydlo_smoka",
            "przedmioty": [helm(), klata(), rekawice(), pas(), buty()]}


def zarejestruj(zg=None):
    (zg or ZG).ZESTAWY["unique_smok"] = smoczy_rycerz_burzy
