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
from swiat.postacie import zbroje_gladkie_szablony as SZ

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


def _okrag(P, nach, r, kat):
    """Punkt na okręgu o środku P i promieniu r, pochylonym o `nach`° (przód niżej, tył wyżej): kąt 0 = lewa strona
    kota, 90 = tył. Zwraca (punkt, styczna, promień, oś okręgu) — oś podaje się jako oś krążenia (ZG.ruch)."""
    a, f = math.radians(nach), math.radians(kat)
    n = (0.0, math.cos(a), math.sin(a))
    e1, e2 = (1.0, 0.0, 0.0), (0.0, math.sin(a), -math.cos(a))
    rad = tuple(math.cos(f) * e1[i] + math.sin(f) * e2[i] for i in range(3))
    st = tuple(-math.sin(f) * e1[i] + math.cos(f) * e2[i] for i in range(3))
    return tuple(P[i] + r * rad[i] for i in range(3)), st, rad, n


# gromy krążące pod chmurką burzową nad hełmem (część ruchoma hełmu): środek okręgu, pochylenie, promień
GROMY = ((0.0, 4.93, -0.2), 8.0, 0.80)


def _grom(siatka, kat, wys=0.58):
    """Zygzak pioruna stojący na okręgu GROMY pod kątem `kat` (świeci; płaszczyzna zygzaka styczna do okręgu)."""
    c, st, _rad, n = _okrag(GROMY[0], GROMY[1], GROMY[2], kat)
    pts = [tuple(c[i] + u * st[i] + v * wys * n[i] for i in range(3))
           for u, v in ((0.06, 0.5), (-0.13, 0.1), (0.08, 0.02), (-0.04, -0.5))]
    return loft(siatka, pts, [0.062, 0.08, 0.066, 0.014], [0.05, 0.062, 0.05, 0.014], "n", segm=6, szer=st,
                konce=("kopula", "szpic"), kopula=0.5, bez_decymacji=True)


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
    N = 2.8          # zaokrąglony przekrój (wersja 2, Paweł 3.12: „ulepszmy go jak najbardziej”): pudełko głowy mieści
    cz = []          # się w nim dzięki większym półosiom (róg głowy 0,87 × 0,77)
    # tylna skorupa czaszki: kark i boki głowy z trzech zachodzących płyt (każda lekko rozchylona u dołu, jasny rant);
    # przód chowa się w głowie (z do +0,74 < 0,77) — twarz odsłonięta, z boku widać tylko wąski pasek policzka
    plyty = [(2.00, 1.175, 0.865), (2.03, 1.19, 0.875), (2.10, 1.185, 0.872), (2.36, 1.16, 0.855),
             (2.365, 1.19, 0.875), (2.42, 1.185, 0.872), (2.68, 1.16, 0.855),
             (2.685, 1.19, 0.875), (2.74, 1.185, 0.872), (3.00, 1.16, 0.855),
             (3.005, 1.185, 0.872), (3.06, 1.18, 0.87), (3.22, 1.165, 0.86)]
    cz.append(loft(S, [(0, y, -0.135) for y, _a, _b in plyty], [a for _y, a, _b in plyty],
                   [b for _y, _a, b in plyty], "l", n=N, segm=32, kopula=0.06, bez_decymacji=True,
                   tony=[{"y": [2.365, 2.42], "ton": "lj"}, {"y": [2.685, 2.74], "ton": "lj"},
                         {"y": [3.005, 3.06], "ton": "lj"}, {"ny": [-1.0, -0.5], "ton": "c"},
                         {"y": [1.9, 2.1], "ton": "z"}, {"kat": [198, 219], "ton": "z"},
                         {"kat": [321, 342], "ton": "z"}]))
    # sklepienie czaszki: okrywa wierzch głowy, okap tuż nad oczami kota, łagodna kopuła zamiast płaskiego wieka
    ky = [3.06, 3.20, 3.37, 3.52, 3.64, 3.72]
    ka = [1.15, 1.175, 1.17, 1.09, 0.96, 0.76]
    kb = [1.03, 1.055, 1.05, 0.97, 0.85, 0.66]
    cz.append(loft(S, [(0, y, -0.02) for y in ky], ka, kb, "l", n=N, segm=32, konce=("plaski", "kopula"),
                   kopula=0.45, ile=12, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.0], "ton": "lj"}, {"y": [2.9, 3.115], "kat": [205, 335], "ton": "z"}]))
    # pysk (górna szczęka): masywny, zwęża się ku nozdrzom; spód tuż nad oczami kota
    cz.append(loft(S, [(0, 3.38, 0.45), (0, 3.36, 0.95), (0, 3.32, 1.30), (0, 3.29, 1.60), (0, 3.28, 1.82)],
                   [0.95, 0.80, 0.62, 0.50, 0.40], [0.33, 0.31, 0.26, 0.22, 0.17], "l", n=2.6, segm=24, kopula=0.6,
                   ile=10, tony=[{"ny": [0.5, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.45], "ton": "c"}]))
    cz.append(kula(S, (0, 3.39, 1.76), 0.2, "l", skala=(1.75, 0.82, 1.0), segm=12, n=6,          # nos
                   tony=[{"ny": [0.4, 1.0], "ton": "lj"}]))
    for zn in (1, -1):
        cz.append(kula(S, (0.2 * zn, 3.47, 1.86), 0.07, "c", skala=(1.0, 0.8, 1.1), segm=8, n=5))        # nozdrza
    # łuki brwiowe: ciężkie, opadają ku nosowi (gniewne spojrzenie)
    cz += obie(loft(S, [(0.30, 3.50, 1.16), (0.66, 3.59, 1.10), (0.98, 3.58, 0.86), (1.13, 3.47, 0.45)],
                    [0.085, 0.10, 0.095, 0.07], [0.07, 0.085, 0.08, 0.06], "lj", segm=8, szer=(0, 1, 0), kopula=0.8,
                    ile=8))
    # oczy smoka: świecące migdały na narożniku pyska, widoczne z przodu i z boku
    cz += obie(kula(SO, (0.80, 3.36, 1.01), 0.185, "n", skala=(1.0, 0.5, 0.42), rot=(0, 40, 14), segm=12, n=6))
    # dolna szczęka pod pyszczkiem kota, ze złotym rantem
    cz.append(loft(S, [(0, 1.99, 0.05), (0, 1.985, 0.60), (0, 1.975, 1.05), (0, 1.98, 1.36), (0, 2.0, 1.54)],
                   [1.03, 0.97, 0.76, 0.56, 0.38], [0.10, 0.10, 0.10, 0.09, 0.075], "l", n=2.6, segm=24, kopula=0.5,
                   ile=9, tony=[{"ny": [-0.4, 0.4], "ton": "z"}, {"ny": [0.4, 1.0], "ton": "c"}]))
    # kły: górne zwisają spod pyska (krótkie nad oczami kota, kieł na przedzie), dolne stoją na szczęce
    for x, z, dl, r in ((0.60, 0.98, 0.09, 0.05), (0.50, 1.22, 0.10, 0.05), (0.39, 1.50, 0.20, 0.064),
                        (0.26, 1.72, 0.11, 0.046), (0.09, 1.86, 0.09, 0.04)):
        cz += obie(stozek(S, (x, 3.12, z), (x, 3.06 - dl, z + 0.02), r, "k"))
    for x, z, dl, r in ((0.72, 0.86, 0.14, 0.05), (0.55, 1.04, 0.26, 0.068), (0.37, 1.26, 0.16, 0.05),
                        (0.22, 1.42, 0.13, 0.046), (0.08, 1.50, 0.10, 0.04)):
        cz += obie(stozek(S, (x, 2.02, z), (x * 0.97, 2.05 + dl, z - 0.01), r, "k"))
    # rogi: duże z tyłu głowy (za uszami), mniejsze na skroniach; złota nasada i jasna końcówka
    rog = [{"t": [0.0, 0.13], "ton": "z"}, {"t": [0.13, 0.19], "ton": "zd"}, {"t": [0.74, 1.0], "ton": "zj"}]
    cz += obie(loft(S, [(0.46, 3.44, -0.56), (0.64, 3.80, -0.92), (0.81, 4.09, -1.36), (0.93, 4.26, -1.82)],
                    [0.195, 0.16, 0.10, 0.02], [0.195, 0.16, 0.10, 0.02], "k", segm=10, konce=("kopula", "szpic"),
                    kopula=0.5, ile=12, tony=rog, bez_decymacji=True))
    cz += obie(loft(S, [(1.07, 2.80, -0.42), (1.25, 2.93, -0.82), (1.34, 3.10, -1.24)],
                    [0.115, 0.08, 0.015], [0.115, 0.08, 0.015], "k", segm=8, konce=("kopula", "szpic"), kopula=0.5,
                    ile=9, tony=rog, bez_decymacji=True))
    cz += obie(stozek(S, (1.10, 2.34, -0.24), (1.35, 2.29, -0.62), 0.07, "k"))
    cz += obie(stozek(S, (1.11, 2.16, 0.04), (1.33, 2.09, -0.26), 0.058, "k"))
    # grzebień: po pysku, przez czaszkę i w dół karku
    for z, y, h, r in ((1.28, 3.52, 0.10, 0.06), (0.92, 3.62, 0.14, 0.075)):
        cz.append(stozek(S, (0, y, z), (0, y + h, z - 0.10), r, "ld", segm=8, tony=[{"t": [0.55, 1.0], "ton": "lj"}]))
    for z, y, h in ((0.34, 3.70, 0.26), (-0.02, 3.76, 0.36), (-0.40, 3.71, 0.38), (-0.76, 3.56, 0.34)):
        cz.append(stozek(S, (0, y, z), (0, y + h, z - 0.18), 0.12, "ld", segm=8,
                         tony=[{"t": [0.55, 1.0], "ton": "lj"}]))
    for y, h in ((3.18, 0.30), (2.86, 0.28), (2.54, 0.25), (2.24, 0.21)):                # grzbiet po karku
        cz.append(stozek(S, (0, y, -0.95), (0, y + h * 0.75, -0.97 - h), 0.11, "ld", segm=8,
                         tony=[{"t": [0.55, 1.0], "ton": "lj"}]))
    # trzy gromy krążą pod chmurką burzową (część ruchoma — animacja Unique; w spoczynku stoją jak w modelu)
    SGR = "Swiec_Gromy"
    for kat in (305, 65, 185):
        cz.append(_grom(SGR, kat))
    os_gromow = _okrag(GROMY[0], GROMY[1], GROMY[2], 0)[3]
    efekty = _efekty("unique_smok_helm", "Hełm Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [0.0, 4.05, -1.35], "opis": "między rogami: iskry"},
        "Efekt_Luk0": {"pos": [0.93, 4.26, -1.82], "opis": "szpic lewego rogu"},
        "Efekt_Luk1": {"pos": [-0.93, 4.26, -1.82], "opis": "szpic prawego rogu"},
        "Efekt_Chmura": {"pos": [0.0, 4.95, -0.2], "opis": "chmurka burzowa nad głową"}},
        {SO: {"neon": NEON, "puls": 0.8},
         SGR: {"neon": NEON, "puls": 0.9, "migotanie": True, "ruch": "trzy gromy krążą pod chmurką, 80°/s"}},
        "luki,puls,chmura,pryzmat")
    return {"id": "unique_smok_helm", "rzecz": "helm", "nazwa": "Hełm Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Helm", "paleta": PALETA, "ikona": _ikona(30, 292),
            "siatki": {S: {"kosc": "Head", "budzet": 6200}, SO: {"kosc": "Head", "budzet": 300, "neon": NEON},
                       SGR: {"kosc": "Head", "budzet": 300, "neon": NEON,
                             "ruch": ZG.ruch(GROMY[0], os_gromow, predkosc=80.0)}},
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


# skrzydła smoka na plecach (części ruchome kirysu; dodatek do ikony — Paweł 4.12: „skrzydełka zostają”, „machanie
# zależne od ruchu”). Wyłącza je SKRZYDLA.
SKRZYDLA = True
SKRZ_ZAWIAS = (0.14, 1.50, -0.76)                   # nasada lewego skrzydła na plecach kirysu
SKRZ_OS = (0.0, -0.30, -1.0)                        # oś machania lewego skrzydła (prawe: odbicie); kąt dodatni =
#                                                     koniec w dół i lekko w przód, ujemny = w górę i w tył (od głowy)
# machanie: kot stoi — lekkie ±6° co 2,2 s; biegnie — ±13° co 0,55 s wokół skrzydła uniesionego o 8° (zakres
# −21°…+5°: w dół prawie wcale, bo pod skrzydłem jest ogon i łapa w zamachu)
SKRZ_RUCH = {"kat": 6.0, "okres": 2.2, "bieg_kat": 13.0, "bieg_okres": 0.55, "odchyl": -8.0}


def _skrzydlo(S, SN):
    """Lewe skrzydło smoka (nietoperzowe): ramię wychodzi ze środka pleców pod głową, idzie w tył i w górę za
    kark, potem w bok do nadgarstka; trzy palce z lodowymi szpicami, błona w trzech panelach między nimi i między
    ostatnim palcem a ramieniem (końce palców wystają za błonę — ząbki), pazur na nadgarstku; SN = świecące żyły
    na błonie (jak pęknięcia kirysu). Punkty (x, y) leżą na powierzchni skrzydła odchylonej w tył (zb).
    Droga ramienia wynika z pomiarów na 7 rasach: klocek głowy sięga do y 1,85 (w ataku cofa się do z −1,01),
    czubek ogona elfa zawija w lewo do y 1,62 przy x od 0,37 — ramię mija oba, bo przy plecach trzyma się x < 0,3,
    a wyżej idzie już za karkiem (z < −1,2). Pod skrzydłem przy plecach nie ma błony (ogon, łapa w zamachu)."""
    def zb(x):                                       # głębokość powierzchni skrzydła
        xs, zs = [0.14, 0.22, 0.40, 1.12], [-0.70, -1.10, -1.32, -1.42]
        if x >= xs[-1]:
            return zs[-1] - 0.20 * (x - xs[-1])
        for i in range(len(xs) - 1):
            if x <= xs[i + 1]:
                return zs[i] + (zs[i + 1] - zs[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])

    def P(q):
        return (q[0], q[1], zb(q[0]))

    def sr(q0, q1, f=0.5):
        return (q0[0] + (q1[0] - q0[0]) * f, q0[1] + (q1[1] - q0[1]) * f)

    def panel(k0, k1, d0, d1, do=0.86):
        """Błona między odcinkami k0–d0 i k1–d1 (k = przy nadgarstku, d = przy końcach palców), ucięta w `do`."""
        s0, s1 = sr(k0, k1), sr(d0, d1)
        a0 = max(0.03, 0.53 * math.dist(k0, k1))
        a1 = 0.53 * math.dist(d0, d1)          # 6% zakładki pod palce — bez szpar
        pts = [P(sr(s0, s1, f * do)) for f in (0.0, 0.34, 0.67, 1.0)]
        aa = [a0 + (a1 - a0) * f * do for f in (0.0, 0.34, 0.67, 1.0)]
        kier = (d0[0] - d1[0], d0[1] - d1[1], zb(d0[0]) - zb(d1[0]))
        return loft(S, pts, aa, [0.022] * 4, "ld", n=3.0, segm=6, szer=kier, kopula=0.5, bez_decymacji=True)

    H, A1, A2, E, W = (0.14, 1.50), (0.22, 1.62), (0.40, 1.90), (1.12, 2.12), (1.74, 2.46)
    T1, T2, T3, T4 = (2.82, 2.64), (2.62, 1.88), (2.14, 1.58), (1.62, 1.72)
    EW = sr(E, W, 0.45)                               # nasada ostatniego palca na ramieniu
    cz = [loft(S, [P(H), P(A1), P(A2), P(E), P(W)], [0.085, 0.085, 0.085, 0.085, 0.07],
               [0.085, 0.085, 0.085, 0.085, 0.07], "l", segm=8, kopula=0.6, ile=9,
               tony=[{"ny": [0.4, 1.0], "ton": "lj"}], bez_decymacji=True)]
    szpic = [{"t": [0.78, 1.0], "ton": "pz"}]
    cz.append(loft(S, [P(W), P((2.28, 2.74)), P(T1)], [0.06, 0.045, 0.014], [0.06, 0.045, 0.014], "l", segm=6,
                   konce=("kopula", "szpic"), kopula=0.5, ile=6, tony=szpic, bez_decymacji=True))
    for p0, p1, r0 in ((W, T2, 0.052), (W, T3, 0.05), (EW, T4, 0.046)):
        cz.append(stozek(S, P(p0), P(p1), r0, "l", segm=6, tony=szpic))
    cz.append(stozek(S, P(W), P((1.88, 2.72)), 0.055, "pz", segm=6, tony=[{"t": [0.6, 1.0], "ton": "pzj"}]))  # pazur
    cz.append(panel(W, W, T1, T2))
    cz.append(panel(W, W, T2, T3))
    cz.append(panel(W, EW, T3, T4, do=0.9))
    zyly = []
    for linia in (((2.06, 2.48), (2.26, 2.38), (2.21, 2.26), (2.47, 2.20)),
                  ((1.96, 2.24), (2.09, 2.06), (2.01, 1.98), (2.19, 1.82)),
                  ((1.70, 2.16), (1.78, 2.00), (1.70, 1.92), (1.80, 1.80))):
        zyly.append(loft(SN, [P(q) for q in linia], [0.028, 0.03, 0.028, 0.012], [0.04, 0.042, 0.04, 0.032],
                         "n", segm=4, szer=(1, 0, 0), kopula=0.5, bez_decymacji=True))
    return cz, zyly


def _odbij(czesci, siatka):
    """Części odbite w X na prawą stronę kota, w siatce `siatka` (kierunek szerokości loftu też odbity)."""
    wyn = []
    for c in czesci:
        k = lustro(c)
        k["siatka"] = siatka
        if "szer" in k:
            k["szer"] = [-k["szer"][0], k["szer"][1], k["szer"][2]]
        wyn.append(k)
    return wyn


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
    cz.append(loft(SN, [(0.58, 1.72, 0), (0.84, 1.80, 0), (1.08, 1.815, 0), (1.32, 1.76, 0), (1.50, 1.68, 0)],
                   [0.36, 0.47, 0.47, 0.40, 0.21], [0.21, 0.25, 0.265, 0.22, 0.125], "l", n=2.6, segm=20,
                   szer=(0, 0, 1), kopula=0.6, ile=9,
                   tony=[{"ny": [0.5, 1.0], "ton": "lj"}, {"ny": [-0.8, -0.12], "ton": "z"},
                         {"ny": [-1.0, -0.8], "ton": "c"}]))
    rog = [{"t": [0.0, 0.2], "ton": "z"}, {"t": [0.75, 1.0], "ton": "zj"}]
    for zn in (1, -1):
        cz.append(kula(SNO, (1.24, 2.0, 0.25 * zn), 0.078, "n", skala=(1.3, 0.6, 0.85), segm=8, n=5))
        cz.append(loft(SN, [(1.02, 2.0, 0.29 * zn), (1.10, 2.19, 0.36 * zn), (1.20, 2.33, 0.44 * zn)],
                       [0.08, 0.055, 0.012], [0.08, 0.055, 0.012], "k", segm=8, konce=("kopula", "szpic"),
                       kopula=0.5, ile=7, tony=rog, bez_decymacji=True))
        cz.append(kula(SN, (1.47, 1.775, 0.08 * zn), 0.04, "c", segm=6, n=4))                         # nozdrza
        cz.append(stozek(SN, (1.38, 1.66, 0.13 * zn), (1.41, 1.56, 0.14 * zn), 0.036, "k", segm=6))     # kły
    skrz_siatki, skrz_opis = {}, {}
    if SKRZYDLA:
        lewe, zyly = _skrzydlo("Skrzydlo_L", "Swiec_Zyly_L")
        cz += lewe + zyly + _odbij(lewe, "Skrzydlo_P") + _odbij(zyly, "Swiec_Zyly_P")
        for lit, zn in (("L", 1.0), ("P", -1.0)):
            r = ZG.ruch((SKRZ_ZAWIAS[0] * zn, SKRZ_ZAWIAS[1], SKRZ_ZAWIAS[2]),
                        (SKRZ_OS[0], SKRZ_OS[1] * zn, SKRZ_OS[2] * zn), kat=SKRZ_RUCH["kat"],
                        okres=SKRZ_RUCH["okres"], bieg_kat=SKRZ_RUCH["bieg_kat"],
                        bieg_okres=SKRZ_RUCH["bieg_okres"], odchyl=SKRZ_RUCH["odchyl"])
            skrz_siatki["Skrzydlo_" + lit] = {"kosc": "UpperTorso", "budzet": 900, "ruch": r}
            skrz_siatki["Swiec_Zyly_" + lit] = {"kosc": "UpperTorso", "budzet": 160, "neon": NEON, "ruch": dict(r)}
            skrz_opis["Skrzydlo_" + lit] = {"ruch": "skrzydło macha zależnie od ruchu kota: stoi ±6° co 2,2 s, "
                                                     "biegnie ±13° co 0,55 s, uniesione o 8°"}
            skrz_opis["Swiec_Zyly_" + lit] = {"neon": NEON, "puls": 0.9, "migotanie": True,
                                              "ruch": "żyły idą ze skrzydłem"}
    efekty = _efekty("unique_smok_klata", "Zbroja Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [0.0, 1.45, 0.76], "opis": "środek napierśnika: iskry z pęknięć"},
        "Efekt_Luk0": {"pos": [0.60, 1.70, 0.55], "opis": "łuk 1: lewy górny koniec pęknięcia"},
        "Efekt_Luk1": {"pos": [-0.64, 1.36, 0.50], "opis": "łuk 1: prawy środek"},
        "Efekt_Luk2": {"pos": [0.64, 1.68, -0.52], "opis": "łuk 2 (plecy): lewa góra"},
        "Efekt_Luk3": {"pos": [-0.64, 1.50, -0.52], "opis": "łuk 2 (plecy): prawa strona"}},
        dict({SP: {"neon": NEON, "puls": 0.9, "migotanie": True}, SNO: {"neon": NEON, "puls": 0.8}}, **skrz_opis),
        "aura,luki,puls,krytyk,pryzmat")
    return {"id": "unique_smok_klata", "rzecz": "klata", "nazwa": "Zbroja Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Plate", "paleta": PALETA, "ikona": _ikona(305, 580),
            "siatki": dict({S: {"kosc": "UpperTorso", "budzet": 2400},
                            SP: {"kosc": "UpperTorso", "budzet": 2600, "neon": NEON},
                            SN: {"kosc": "LeftUpperArm", "budzet": 1300, "para": "y180"},
                            SNO: {"kosc": "LeftUpperArm", "budzet": 200, "neon": NEON, "para": "y180"}},
                           **skrz_siatki),
            "czesci": cz, "zakrywa": ["UpperTorso"], "efekty": efekty,
            "okrywa": [("LeftUpperArm", (-0.31, 0.12, -0.31), (0.31, 0.24, 0.31))],   # bark pod naramiennikiem
            "przechodzi": ["^Futro ramie", "^Rekaw"],                                # ramię wychodzi spod naramiennika
            "ujecia": [{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}]}


# =========================================================================== rękawice: łapy z pazurami, złoty mankiet
def rekawice():
    S = "Rekawica"
    X = 0.86
    cz = []
    cz.append(loft(S, [(X, 1.09, 0), (X, 0.98, 0), (X, 0.86, 0), (X, 0.74, 0), (X, 0.67, 0)],
                   [0.345, 0.29, 0.295, 0.29, 0.245], [0.345, 0.29, 0.305, 0.30, 0.245], "l", n=3.0, segm=20,
                   kopula=0.3, ile=11,
                   tony=[{"y": [0.60, 0.72], "ton": "ld"}, {"y": [0.79, 0.825], "ton": "ld"},
                         {"y": [0.95, 0.985], "ton": "zd"}, {"y": [0.985, 1.3], "ton": "z"}]))
    for dx in (-0.17, 0.0, 0.17):
        cz.append(kula(S, (X + dx, 0.775, 0.275), 0.082, "lj", skala=(1.0, 1.15, 0.8), segm=8, n=5))     # kłykcie
        cz.append(stozek(S, (X + dx, 0.70, 0.21), (X + dx, 0.53, 0.40), 0.068, "pz", srodek=(X + dx, 0.63, 0.33),
                         tony=[{"t": [0.6, 1.0], "ton": "pzj"}]))
    for dx, dz in ((0.0, 0.30), (0.0, -0.30), (0.30, 0.0), (-0.30, 0.0)):       # złote szpice mankietu (jak na ikonie)
        cz.append(stozek(S, (X + dx, 1.05, dz), (X + dx * 1.12, 1.23, dz * 1.12), 0.075, "z", segm=6,
                         tony=[{"t": [0.6, 1.0], "ton": "zj"}]))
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
    cz.append(kula(S, (0, 0.77, CZ + B + 0.005), 0.25, "s", skala=(1.0, 1.14, 0.26), segm=6, n=4,
                   tony=[{"ny": [-1.0, -0.2], "ton": "sd"}], bez_decymacji=True))
    # kryształ burzy unosi się przed oprawą, wiruje i lekko faluje (część ruchoma — animacja Unique); spłaszczony,
    # żeby obrót było widać także w świeceniu bez cieni
    SS, ZC = "Swiec_Serce", CZ + B + 0.235
    cz.append(klejnot(SS, (0, 0.77, ZC), 0.14, 0.225, "nk", segm=4, skala=(1.0, 1.0, 0.5)))
    for x in (0.34, -0.34):                                                   # klamry obok kryształu
        p = na_pasie(x, wys=0.012)
        cz.append(loft(S, [(p[0], 0.685, p[2]), (p[0], 0.855, p[2])], 0.07, 0.045, "s", n=4.0, segm=8,
                       kopula=0.3, tony=[{"ny": [-1.0, -0.3], "ton": "sd"}]))
    for x, tyl in ((0.60, False), (-0.60, False), (0.30, True), (-0.30, True), (0.62, True), (-0.62, True)):
        cz.append(klejnot(SK, na_pasie(x, tyl, wys=0.0), 0.05, 0.075, "nk", segm=4, skala=(1.0, 1.0, 1.0)))
    for x in (0.845, -0.845):
        cz.append(klejnot(SK, (x, 0.77, CZ), 0.05, 0.075, "nk", segm=4, rot=(0, 90, 0)))
    efekty = _efekty("unique_smok_pas", "Pas Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": [0.0, 0.77, round(ZC, 3)], "opis": "kryształ: iskry"}},
        {SK: {"neon": NEON_K, "puls": 0.7},
         SS: {"neon": NEON_K, "puls": 0.8, "ruch": "kryształ wiruje (75°/s) i unosi się ±0,03"}}, "puls,pryzmat")
    return {"id": "unique_smok_pas", "rzecz": "pas", "nazwa": "Pas Smoczego Rycerza Burzy",
            "nazwa_en": "Storm Dragon Belt", "paleta": PALETA, "ikona": _ikona(835, 1075),
            "siatki": {S: {"kosc": "LowerTorso", "budzet": 1500}, SK: {"kosc": "LowerTorso", "budzet": 400,
                                                                       "neon": NEON_K},
                       SS: {"kosc": "LowerTorso", "budzet": 60, "neon": NEON_K,
                            "ruch": ZG.ruch((0, 0.77, ZC), (0, 1, 0), predkosc=75.0, unos=(0, 0.03, 0),
                                            unos_okres=2.2)}},
            "czesci": cz, "efekty": efekty, "okrywa": [("LowerTorso", (-0.75, -0.18, -0.67), (0.75, -0.03, 0.62))],
            "przechodzi": ["^Ogon u nasady"],                                        # ogon wychodzi spod pasa
            "ujecia": [{"nazwa": "czesc", "kamera": (0.3, 0.15, 1.0)}]}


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


# =========================================================================== NINJA KSIĘŻYCOWEGO CIENIA (Zwiadowca)
# Arkusz unique_3_sety.jpg, rząd 2. Broń zestawu: Łuk Nowiu (bronie_gladkie_unique.ninja) — to samo blade światło
# księżyca. Kaptur z uszami kota (osłony robi gra), twarz odsłonięta, srebrne naramienniki, owijki.
PN = {"a": "2F3550", "ad": "1F2337", "aj": "4C5680", "c": "14172A",          # tkanina
      "m": "B9C2D0", "md": "7E8798", "mj": "E6ECF4",                          # srebro
      "w": "9A97B4", "wd": "6C6988",                                          # owijki
      "u": "F0A6B4", "n": "DCEBFF",
      "sz": "5665A2", "szj": "8493CC"}
NEON_NINJA = "DCEBFF"


def _ef_ninja(id_, nazwa, zaczepy, czesci, slowa):
    return SZ.efekty(id_, nazwa, "Ninja Księżycowego Cienia", "zwiadowca", "unique", "CFE4FF", "FFFFFF", zaczepy,
                     czesci, slowa)


def _ik_ninja(x0, y0, x1, y1):
    return SZ.ikona(ARKUSZ, (x0, y0, x1, y1))


def ninja_helm():
    S, SO = "Helm", "Swiec_Ksiezyc"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.6)
    # srebrna opaska na czole z sierpem księżyca
    pts = []
    for i in range(9):
        x = -0.92 + 1.84 * i / 8.0
        px, pz = SZ.czolo(x, wys=0.035)
        pts.append((px, 3.2, pz))
    cz.append(loft(S, pts, 0.03, 0.075, "m", segm=6, szer=(0, 0, 1), kopula=0.5, ile=17,
                   tony=[{"ny": [0.4, 1.0], "ton": "mj"}, {"ny": [-1.0, -0.4], "ton": "md"}]))
    zf = SZ.czolo(0.0, wys=0.075)[1]
    cz.append(kula(S, (0, 3.21, zf - 0.02), 0.2, "m", skala=(1.0, 1.0, 0.28), segm=14, n=6,
                   tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(SZ.luk_plaski(SO, (0.03, 3.21, zf + 0.045), 0.105, 55, 305, 0.085, "n", grub=0.03))
    # szal: węzeł na karku i dwa szerokie końce za plecami (części ruchome — animacja Unique). Paweł 4.12: „niech ninja
    # ma bardziej ten szal widoczny i niech też falują zgodnie z ruchem” — końce są jaśniejsze od kaptura (księżycowy
    # granat ze srebrną opaską i jasnym czubkiem), szerokie i odstają w bok poza sylwetkę; kot stoi — lekko się
    # kołyszą, biegnie — unoszą się za nim i trzepoczą. Każdy koniec to dwa człony: górny rusza się u węzła, dolny idzie
    # za nim z opóźnieniem (fala). Po prawej stronie kota, bo ogon zawija w lewo.
    cz.append(kula(S, (-0.27, 2.03, -0.91), 0.17, "sz", skala=(1.25, 0.85, 0.7), segm=10, n=5,
                   tony=[{"ny": [0.3, 1.0], "ton": "szj"}]))
    siatki_szala, opis_szala = {}, {}
    for lit, pkt, sz, okres, faza, kat, bieg, os_ in (
            ("A", [(-0.42, 2.00, -0.93), (-0.60, 1.79, -1.11), (-0.80, 1.56, -1.26), (-0.99, 1.31, -1.38),
                   (-1.15, 1.04, -1.46)], ([0.20, 0.27, 0.29], [0.29, 0.28, 0.17]), 2.8, 0.0, (9.0, 14.0),
             (0.52, (15.0, 24.0), (30.0, 16.0)), (1, 0, -0.35)),
            ("B", [(-0.12, 2.00, -0.94), (-0.14, 1.80, -1.09), (-0.18, 1.60, -1.22), (-0.23, 1.39, -1.32),
                   (-0.27, 1.20, -1.38)], ([0.17, 0.22, 0.23], [0.23, 0.22, 0.14]), 3.3, 0.4, (10.0, 15.0),
             (0.61, (14.0, 22.0), (26.0, 14.0)), (1, 0, -0.08))):
        g, d = "Szal_%s1" % lit, "Szal_%s2" % lit
        cz.append(loft(g, pkt[:3], sz[0], [0.05, 0.048, 0.045], "sz", n=2.4, segm=10, szer=(1, 0, 0),
                       kopula=0.5, ile=5, tony=[{"kat": [20, 160], "ton": "szj"}]))
        cz.append(loft(d, pkt[2:], sz[1], [0.045, 0.04, 0.028], "sz", n=2.4, segm=10,
                       szer=(1, 0, 0), kopula=0.5, ile=5,
                       tony=[{"kat": [20, 160], "ton": "szj"}, {"t": [0.52, 0.66], "ton": "m"},
                             {"t": [0.84, 1.0], "ton": "mj"}]))
        siatki_szala[g] = {"kosc": "Head", "budzet": 220,
                           "ruch": ZG.ruch(pkt[0], os_, kat=kat[0], okres=okres, faza=faza, bieg_kat=bieg[1][0],
                                           bieg_okres=bieg[0], odchyl=bieg[2][0])}
        siatki_szala[d] = {"kosc": "Head", "budzet": 220,
                           "ruch": ZG.ruch(pkt[2], os_, kat=kat[1], okres=okres, faza=faza - 0.2, rodzic=g,
                                           bieg_kat=bieg[1][1], bieg_okres=bieg[0], odchyl=bieg[2][1])}
        opis_szala[g] = {"ruch": "górny człon końca szala: stoi ±%d°, w biegu unosi się o %d° i trzepocze ±%d°"
                                 % (kat[0], bieg[2][0], bieg[1][0])}
        opis_szala[d] = {"ruch": "dolny człon: idzie za górnym z opóźnieniem, stoi ±%d°, w biegu +%d° i ±%d°"
                                 % (kat[1], bieg[2][1], bieg[1][1])}
    ef = _ef_ninja("unique_ninja_helm", "Kaptur Ninja Księżycowego Cienia",
                   {"Efekt_Iskry": (0.0, 3.22, zf + 0.15)}, dict({SO: {"neon": NEON_NINJA, "puls": 0.8}}, **opis_szala),
                   "puls,aura,pryzmat")
    return SZ.przedmiot("unique_ninja_helm", "helm", "Kaptur Ninja Księżycowego Cienia", "Moonshadow Hood", PN,
                        _ik_ninja(40, 300, 250, 590),
                        dict({S: {"kosc": "Head", "budzet": 4200}, SO: {"kosc": "Head", "budzet": 200,
                                                                        "neon": NEON_NINJA}}, **siatki_szala),
                        cz, uszy={"kolor": PN["a"], "srodek": PN["u"]}, ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",),
                        przechodzi=SZ.TWARZ_PRZECHODZI, okrywa=SZ.GLOWA_OKRYWA, efekty=ef,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.7, 0.22, 1.0)}])


def ninja_klata():
    S, SO, SN = "Klata", "Swiec_Ksiezyc", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="m", kolnierz="ad", n=3.4,
                 tony=[{"y": [1.03, 1.2], "ton": "wd"}, {"y": [1.2, 1.225], "ton": "ad"}])
    cz = [K.bryla()]
    # skrzyżowane poły gi
    cz.append(K.zyla(S, [(-0.5, 1.83), (-0.3, 1.62), (-0.08, 1.42), (0.1, 1.24)], "w", s0=0.055, grub=0.03))
    cz.append(K.zyla(S, [(0.5, 1.83), (0.32, 1.66), (0.14, 1.5), (0.02, 1.4)], "w", s0=0.055, grub=0.03))
    # węzeł szarfy z sierpem
    cz.append(K.guz(S, 0.0, 1.115, 0.15, "m", plaski=0.3, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    p = K.punkt(0.0, 1.115, 0.05)
    cz.append(SZ.luk_plaski(SO, (0.02, p[1], p[2] + 0.02), 0.075, 55, 305, 0.065, "n", grub=0.026))
    # dolne płyty (fartuch): trzy srebrne klapy
    for x in (-0.42, 0.0, 0.42):
        q = K.punkt(x, 0.97, 0.02)
        cz.append(kula(S, q, 0.2, "m", skala=(0.95, 0.5, 0.26), segm=10, n=5,
                       tony=[{"ny": [-1.0, -0.2], "ton": "md"}]))
    cz += SZ.naramiennik(SN, "m", "mj", rant="md", spod="ad", skala=0.9, plyty=True)
    ef = _ef_ninja("unique_ninja_klata", "Strój Ninja Księżycowego Cienia", {"Efekt_Iskry": (0.0, 1.12, 0.8)},
                   {SO: {"neon": NEON_NINJA, "puls": 0.8}}, "puls,pryzmat")
    return SZ.przedmiot("unique_ninja_klata", "klata", "Strój Ninja Księżycowego Cienia", "Moonshadow Garb", PN,
                        _ik_ninja(300, 305, 560, 590),
                        {S: {"kosc": "UpperTorso", "budzet": 2600},
                         SO: {"kosc": "UpperTorso", "budzet": 200, "neon": NEON_NINJA},
                         SN: {"kosc": "LeftUpperArm", "budzet": 900, "para": "y180"}},
                        cz, zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI,
                        efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}])


def ninja_rekawice():
    S, SO = "Rekawica", "Swiec_Ksiezyc"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet=None, rozchyl=0.32)
    cz[0]["tony"] += [{"y": [0.895, 0.93], "ton": "w"}, {"y": [0.975, 1.01], "ton": "w"},
                      {"y": [1.045, 1.3], "ton": "w"}]
    cz.append(kula(S, SZ.na_dloni(0, 0.0, 0.0), 0.15, "m", skala=(1.0, 1.0, 0.3), segm=12, n=5,
                   tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    q = SZ.na_dloni(0.015, 0.0, 0.05)
    cz.append(SZ.luk_plaski(SO, q, 0.07, 55, 305, 0.06, "n", grub=0.024))
    ef = _ef_ninja("unique_ninja_rekawice", "Rękawice Ninja Księżycowego Cienia", {"Efekt_Iskry": (SZ.RX, 0.86, 0.4)},
                   {SO: {"neon": NEON_NINJA, "puls": 0.7}}, "puls,pryzmat")
    return SZ.przedmiot("unique_ninja_rekawice", "rekawice", "Rękawice Ninja Księżycowego Cienia",
                        "Moonshadow Wraps", PN, _ik_ninja(595, 335, 815, 540),
                        {S: {"kosc": "LeftHand", "budzet": 1100, "para": "x"},
                         SO: {"kosc": "LeftHand", "budzet": 120, "neon": NEON_NINJA, "para": "x"}},
                        cz, zakrywa=SZ.DLONIE_ZAKRYWA, efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": (0.5, 0.3, 1.0)}])


def ninja_pas():
    S, SO = "Pas", "Swiec_Ksiezyc"
    P = SZ.Pas(S, "ad", brzeg="c")
    cz = [P.bryla()]
    # węzeł z sierpem i dwa końce szarfy
    cz.append(kula(S, P.przod(0.0), 0.17, "ad", skala=(1.1, 0.9, 0.4), segm=10, n=5, tony=[{"ny": [0.3, 1.0], "ton": "a"}]))
    q = P.przod(0.085)
    cz.append(SZ.luk_plaski(SO, (0.02, q[1], q[2]), 0.085, 55, 305, 0.07, "n", grub=0.026))
    # końce szarfy kołyszą się na boki pod węzłem (części ruchome — animacja Unique)
    ruchome, opis_r = {}, {}
    for lit, x, dl, okres, faza in (("A", -0.16, 0.34, 2.4, 0.0), ("B", 0.1, 0.27, 2.9, 0.35)):
        z = P.przod(0.03)[2]
        n = "Szarfa_" + lit
        cz.append(loft(n, [(x, 0.72, z), (x * 1.2, 0.72 - dl * 0.5, z + 0.03), (x * 1.35, 0.72 - dl, z + 0.01)],
                       [0.085, 0.08, 0.06], [0.03, 0.028, 0.02], "ad", n=2.4, segm=8, szer=(1, 0, 0), kopula=0.5,
                       ile=6, tony=[{"kat": [250, 290], "ton": "a"}]))
        ruchome[n] = {"kosc": "LowerTorso", "budzet": 120,
                      "ruch": ZG.ruch((x, 0.74, z), (0.2, 0, 1), kat=8.0, okres=okres, faza=faza,
                                      bieg_kat=17.0, bieg_okres=0.5)}
        opis_r[n] = {"ruch": "koniec szarfy: kołysanie na boki ±8°, w biegu ±17° i szybciej"}
    # shuriken z lewej strony: wiruje w miejscu (część ruchoma)
    px = P.punkt(0.56, wys=0.03)
    for kat in (0, 90, 45, 135):
        k = math.radians(kat)
        dx, dy = math.cos(k) * (0.15 if kat % 90 == 0 else 0.07), math.sin(k) * (0.15 if kat % 90 == 0 else 0.07)
        cz.append(loft("Shuriken", [(px[0] - dx, px[1] - dy, px[2]), (px[0], px[1], px[2] + 0.01),
                                    (px[0] + dx, px[1] + dy, px[2])],
                       [0.02, 0.022, 0.02], [0.012, 0.05, 0.012], "m", segm=6, szer=(0, 0, 1), kopula=0.4,
                       bez_decymacji=True))
    ruchome["Shuriken"] = {"kosc": "LowerTorso", "budzet": 200,
                           "ruch": ZG.ruch((px[0], px[1], px[2] + 0.005), (0, 0, 1), predkosc=-150.0)}
    opis_r["Shuriken"] = {"ruch": "shuriken wiruje w miejscu, 150°/s"}
    ef = _ef_ninja("unique_ninja_pas", "Pas Ninja Księżycowego Cienia", {"Efekt_Iskry": (0.0, 0.77, 0.85)},
                   dict({SO: {"neon": NEON_NINJA, "puls": 0.7}}, **opis_r), "puls,pryzmat")
    return SZ.przedmiot("unique_ninja_pas", "pas", "Pas Ninja Księżycowego Cienia", "Moonshadow Sash", PN,
                        _ik_ninja(840, 355, 1060, 555),
                        dict({S: {"kosc": "LowerTorso", "budzet": 1500},
                              SO: {"kosc": "LowerTorso", "budzet": 120, "neon": NEON_NINJA}}, **ruchome),
                        cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI, efekty=ef,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.3, 0.15, 1.0)}])


def ninja_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c")
    cz[0]["tony"] += [{"y": [0.27, 0.305], "ton": "w"}, {"y": [0.345, 0.38], "ton": "w"},
                      {"y": [0.42, 0.455], "ton": "w"}]
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but")
    cz.append(loft(SS, [(SZ.BX - 0.3, 0.2, 0.2), (SZ.BX, 0.255, 0.2), (SZ.BX + 0.3, 0.2, 0.2)], 0.035, 0.06, "w",
                   segm=6, szer=(0, 0, 1), kopula=0.5, ile=7))
    ef = _ef_ninja("unique_ninja_buty", "Buty Ninja Księżycowego Cienia",
                   {"Efekt_Smuga0": (SZ.BX, 0.02, -0.2), "Efekt_Smuga1": (SZ.BX, 0.02, 0.6)}, {}, "pyl,pryzmat")
    return SZ.przedmiot("unique_ninja_buty", "buty", "Buty Ninja Księżycowego Cienia", "Moonshadow Tabi", PN,
                        _ik_ninja(1075, 335, 1320, 545),
                        {SG: {"kosc": "LeftLowerLeg", "budzet": 900, "para": "x"},
                         SS: {"kosc": "LeftFoot", "budzet": 900, "para": "x"}},
                        cz, zakrywa=SZ.BUTY_ZAKRYWA, efekty=ef, glowna=SS,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.6, 0.35, 1.0)}])


def ninja_ksiezycowego_cienia():
    return {"id": "unique_ninja", "nazwa": "Ninja Księżycowego Cienia — zbroja Unique (Zwiadowca)", "arkusz": ARKUSZ,
            "podpis": "Zbroja gładka: ikony z arkusza Pawła | model | kot w całej zbroi (3 rasy + demon)",
            "klasa": "zwiadowca", "rzadkosc": "unique", "bron": "unique_ninja", "tarcza": None,
            "przedmioty": [ninja_helm(), ninja_klata(), ninja_rekawice(), ninja_pas(), ninja_buty()]}


# =========================================================================== KOSMICZNY ARCYKOT (Mag)
# Arkusz unique_3_sety.jpg, rząd 3. Broń zestawu: Kostur Czarnej Dziury (bronie_gladkie_unique.arcykot). Kapelusz
# z uszami kota (osłony), spirala galaktyki i gwiazdy świecą; planety krążą nad kapeluszem, a spirala się obraca
# (części ruchome: pole „ruch” siatki, gra je StrojeKotaSiatki — własny ruch zbroi, bez zmian w kliencie efektów broni).
PA = {"a": "4A3396", "ad": "30226C", "aj": "6C52C4", "c": "221748",          # tkanina nocnego nieba
      "r": "C65BD6", "rj": "E59AF0",                                          # mgławica, poduszki łap
      "z": "E8B84A", "zj": "F6D27A", "zd": "B07F2A",                          # złoto
      "p": "F0A247", "pj": "F8C987",                                          # planeta
      "u": "F2A07A", "n": "FFE08A", "g": "E7C7FF"}
NEON_GW, NEON_GAL = "FFE08A", "E7C7FF"
PLANETA = ((0.0, 4.90, -0.15), 10.0, 1.20)          # okrąg dużej planety: środek, pochylenie (przód niżej), promień
KSIEZYC = ((0.0, 4.96, -0.15), 0.6)                 # okrąg małej planety: środek, promień (oś w arcykot_helm)


def _ef_arcykot(id_, nazwa, zaczepy, czesci, slowa):
    return SZ.efekty(id_, nazwa, "Kosmiczny Arcykot", "mag", "unique", "C9A2FF", "FFE08A", zaczepy, czesci, slowa)


def _ik_arcykot(x0, y0, x1, y1):
    return SZ.ikona(ARKUSZ, (x0, y0, x1, y1))


def arcykot_helm():
    S, SG, SW = "Helm", "Swiec_Galaktyka", "Swiec_Gwiazdy"
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.72, -0.08, 0.68), (-0.1, 4.16, -0.2, 0.42), (-0.36, 4.46, -0.3, 0.21),
              (-0.7, 4.5, -0.34, 0.035))
    cz = SZ.kapelusz(S, "a", "aj", "c", wstega="ad", czubek=czubek)
    # spirala galaktyki na przodzie stożka (płaszczyzna pochylona jak ściana kapelusza)
    pts, sz = [], []
    for i in range(26):
        u = i / 25.0
        k = math.radians(40 + 560 * u)
        r = 0.035 + 0.215 * u
        y = 3.74 + math.sin(k) * r
        pts.append((0.0 + math.cos(k) * r, y, 0.62 - (y - 3.74) * 0.55))
        sz.append(0.05 * (1.0 - 0.6 * u))
    cz.append(loft(SG, pts, [0.03] * len(pts), sz, "g", segm=6, szer=(0, 0, 1), kopula=0.6, bez_decymacji=True))
    for x, y, r in ((-0.42, 3.55, 0.045), (0.46, 3.62, 0.04), (0.3, 3.98, 0.035), (-0.36, 3.95, 0.03),
                    (0.05, 4.2, 0.03)):
        rr = 0.93 + (0.68 - 0.93) * (y - 3.2) / 0.52 if y < 3.72 else 0.68 + (0.42 - 0.68) * (y - 3.72) / 0.44
        zz = -0.08 + math.sqrt(max(0.01, (rr * 0.94) ** 2 - x * x)) * 0.97
        cz.append(klejnot(SW, (x, y, zz), r, r * 1.6, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    # planety krążą nad kapeluszem (części ruchome — animacja Unique): duża z pierścieniem wolno po szerokim,
    # pochylonym okręgu (przód niżej), mała szybciej i w przeciwną stronę po ciaśniejszym. Okręgi leżą nad czubkiem
    # kapelusza i nad uszami najwyższej rasy (elf: do y 4,45).
    SPL, SKS = "Orbita_Planeta", "Orbita_Ksiezyc"
    c1, _st, _rad, os1 = _okrag(PLANETA[0], PLANETA[1], PLANETA[2], 300)
    cz.append(kula(SPL, c1, 0.19, "p", segm=12, n=6, tony=[{"ny": [0.3, 1.0], "ton": "pj"}]))
    cz.append(kula(SPL, c1, 0.19, "zj", skala=(1.9, 0.11, 1.9), rot=(18, 0, 24), segm=16, n=4))
    os2 = (0.19, 0.975, -0.10)
    d2 = math.sqrt(sum(v * v for v in os2))
    os2 = tuple(v / d2 for v in os2)
    # punkt startu małej planety: na okręgu prostopadłym do os2 (rzut kierunku „prawa strona, przód”)
    kier = (-0.7, 0.0, 0.7)
    s = sum(kier[i] * os2[i] for i in range(3))
    kier = tuple(kier[i] - s * os2[i] for i in range(3))
    dk = math.sqrt(sum(v * v for v in kier))
    c2 = tuple(KSIEZYC[0][i] + KSIEZYC[1] * kier[i] / dk for i in range(3))
    cz.append(kula(SKS, c2, 0.12, "r", segm=10, n=5, tony=[{"ny": [0.3, 1.0], "ton": "rj"}]))
    ef = _ef_arcykot("unique_arcykot_helm", "Kapelusz Kosmicznego Arcykota",
                     {"Efekt_Iskry": (0.0, 3.74, 0.7), "Efekt_Chmura": (0.0, 4.9, -0.2)},
                     {SG: {"neon": NEON_GAL, "puls": 0.8, "ruch": "spirala galaktyki obraca się w miejscu, 35°/s"},
                      SW: {"neon": NEON_GW, "puls": 0.9, "migotanie": True},
                      SPL: {"ruch": "planeta z pierścieniem krąży nad kapeluszem, 45°/s"},
                      SKS: {"ruch": "mała planeta krąży w przeciwną stronę, 110°/s"}},
                     "puls,aura,pryzmat")
    return SZ.przedmiot("unique_arcykot_helm", "helm", "Kapelusz Kosmicznego Arcykota", "Cosmic Archcat Hat", PA,
                        _ik_arcykot(30, 605, 315, 830),
                        {S: {"kosc": "Head", "budzet": 3600},
                         SG: {"kosc": "Head", "budzet": 400, "neon": NEON_GAL,
                              "ruch": ZG.ruch((0.0, 3.74, 0.62), (0.0, 0.55, 1.0), predkosc=35.0)},
                         SW: {"kosc": "Head", "budzet": 200, "neon": NEON_GW},
                         SPL: {"kosc": "Head", "budzet": 420, "ruch": ZG.ruch(PLANETA[0], os1, predkosc=45.0)},
                         SKS: {"kosc": "Head", "budzet": 120, "ruch": ZG.ruch(KSIEZYC[0], os2, predkosc=-110.0)}},
                        cz, uszy={"kolor": PA["a"], "srodek": PA["u"]}, ukrywa=ZG.WLOSY_HELMU + ("^Warkocz",),
                        przechodzi=SZ.TWARZ_PRZECHODZI, okrywa=SZ.GLOWA_WIERZCH, efekty=ef,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.5, 0.2, 1.0)}])


def arcykot_klata():
    S, SD, SR, SRG, SW = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora", "Swiec_Gwiazdy"
    K = SZ.Kirys(S, "a", "aj", rabek="z", kolnierz="z", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # złote lamówki rozcięcia szaty
        cz.append(K.zyla(S, [(0.34 * zn, 1.84), (0.2 * zn, 1.55), (0.1 * zn, 1.25), (0.07 * zn, 1.0)], "z",
                         s0=0.045, grub=0.03))
    # gwiazdozbiór kota: gwiazdy i linie
    gw = [(-0.56, 1.52), (-0.4, 1.7), (-0.24, 1.5), (-0.42, 1.34), (-0.56, 1.52)]
    cz.append(K.zyla(SW, gw, "n", s0=0.012, grub=0.012, wys=0.008))
    cz.append(K.zyla(SW, [(-0.42, 1.34), (-0.36, 1.14), (-0.5, 1.06)], "n", s0=0.012, grub=0.012, wys=0.008))
    for x, y, r in ((-0.56, 1.52, 0.035), (-0.4, 1.7, 0.045), (-0.24, 1.5, 0.035), (-0.42, 1.34, 0.04),
                    (-0.36, 1.14, 0.03), (-0.5, 1.06, 0.035), (0.44, 1.62, 0.04), (0.56, 1.3, 0.03),
                    (0.36, 1.16, 0.035)):
        q = K.punkt(x, y, 0.012)
        cz.append(klejnot(SW, q, r, r * 1.5, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    for x, y, r in ((0.3, 1.6, 0.035), (-0.4, 1.3, 0.04), (0.1, 1.2, 0.03)):                # plecy
        q = K.punkt(x, y, 0.012, tyl=True)
        cz.append(klejnot(SW, q, r, r * 1.5, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    cz += SZ.dol_szaty(SD, "a", "aj", rant="z", spod="c", pas_przod="ad")
    cz += SZ.rekaw(SR, "a", "aj", rant="z", spod="c")
    cz += SZ.rekaw_gora(SRG, "a", "aj", "c")
    ef = _ef_arcykot("unique_arcykot_klata", "Szata Kosmicznego Arcykota", {"Efekt_Iskry": (0.0, 1.45, 0.78)},
                     {SW: {"neon": NEON_GW, "puls": 0.9, "migotanie": True}}, "puls,aura,pryzmat")
    return SZ.przedmiot("unique_arcykot_klata", "klata", "Szata Kosmicznego Arcykota", "Cosmic Archcat Robe", PA,
                        _ik_arcykot(320, 610, 575, 855),
                        {S: {"kosc": "UpperTorso", "budzet": 2400},
                         SW: {"kosc": "UpperTorso", "budzet": 500, "neon": NEON_GW},
                         SD: {"kosc": "LowerTorso", "budzet": 900},
                         SR: {"kosc": "LeftLowerArm", "budzet": 700, "para": "x"},
                         SRG: {"kosc": "LeftUpperArm", "budzet": 600, "para": "x"}},
                        cz, zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA,
                        przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"],
                        efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}])


def arcykot_rekawice():
    S, SW = "Rekawica", "Swiec_Gwiazdy"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="z", mankiet_cien="zd", pasy=False)
    cz.append(kula(S, SZ.na_dloni(0, -0.06, -0.01), 0.115, "r", skala=(1.15, 0.9, 0.35), segm=10, n=5))  # poduszka
    for dx in (-0.14, 0.0, 0.14):
        cz.append(kula(S, SZ.na_dloni(dx, 0.075, -0.012), 0.052, "r", skala=(1.0, 1.1, 0.4), segm=8, n=4))
    cz += SZ.pazury(S, "zj", "zj", ile=3, dl=0.55)
    cz.append(klejnot(SW, (SZ.RX, 1.035, 0.355), 0.05, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    ef = _ef_arcykot("unique_arcykot_rekawice", "Rękawice Kosmicznego Arcykota", {"Efekt_Iskry": (SZ.RX, 0.86, 0.4)},
                     {SW: {"neon": NEON_GW, "puls": 0.8}}, "puls,pryzmat")
    return SZ.przedmiot("unique_arcykot_rekawice", "rekawice", "Rękawice Kosmicznego Arcykota", "Cosmic Archcat Paws",
                        PA, _ik_arcykot(585, 630, 830, 830),
                        {S: {"kosc": "LeftHand", "budzet": 1200, "para": "x"},
                         SW: {"kosc": "LeftHand", "budzet": 60, "neon": NEON_GW, "para": "x"}},
                        cz, zakrywa=SZ.DLONIE_ZAKRYWA, efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": (0.5, 0.3, 1.0)}])


def arcykot_pas():
    S, SP = "Pas", "Swiec_Pierscien"
    P = SZ.Pas(S, "ad", brzeg="z")
    cz = [P.bryla()]
    q = P.przod(0.1)
    cz.append(kula(S, q, 0.165, "p", segm=14, n=7, tony=[{"ny": [0.3, 1.0], "ton": "pj"}, {"ny": [-0.25, 0.05], "ton": "z"}]))
    cz.append(kula(SP, q, 0.165, "n", skala=(1.95, 0.1, 1.5), rot=(12, 0, 14), segm=18, n=4))
    for x in (0.42, -0.42, 0.68, -0.68):
        cz.append(kula(S, P.punkt(x, wys=0.0), 0.04, "zj", segm=6, n=4))
    for x in (0.3, -0.3, 0.6, -0.6):
        cz.append(kula(S, P.punkt(x, tyl=True), 0.04, "zj", segm=6, n=4))
    ef = _ef_arcykot("unique_arcykot_pas", "Pas Kosmicznego Arcykota", {"Efekt_Iskry": (0.0, 0.77, 0.9)},
                     {SP: {"neon": NEON_GW, "puls": 0.7}}, "puls,pryzmat")
    return SZ.przedmiot("unique_arcykot_pas", "pas", "Pas Kosmicznego Arcykota", "Cosmic Archcat Belt", PA,
                        _ik_arcykot(840, 660, 1060, 800),
                        {S: {"kosc": "LowerTorso", "budzet": 1500},
                         SP: {"kosc": "LowerTorso", "budzet": 200, "neon": NEON_GW}},
                        cz, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI, efekty=ef,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.3, 0.15, 1.0)}])


def arcykot_buty():
    SG, SS, SK = "But_Golen", "But_Stopa", "Swiec_Kometa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="ad")
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", nosek="aj")
    # kometa na cholewie: głowa i warkocz
    cz.append(kula(SK, (SZ.BX - 0.06, 0.29, 0.283), 0.045, "n", skala=(1.0, 1.0, 0.5), segm=8, n=4))
    cz.append(stozek(SK, (SZ.BX - 0.04, 0.305, 0.28), (SZ.BX + 0.14, 0.43, 0.24), 0.034, "n", segm=6))
    ef = _ef_arcykot("unique_arcykot_buty", "Buty Kosmicznego Arcykota",
                     {"Efekt_Smuga0": (SZ.BX, 0.02, -0.2), "Efekt_Smuga1": (SZ.BX, 0.02, 0.6)},
                     {SK: {"neon": NEON_GW, "puls": 0.7}}, "pyl,puls,pryzmat")
    return SZ.przedmiot("unique_arcykot_buty", "buty", "Buty Kosmicznego Arcykota", "Cosmic Archcat Boots", PA,
                        _ik_arcykot(1065, 615, 1340, 825),
                        {SG: {"kosc": "LeftLowerLeg", "budzet": 900, "para": "x"},
                         SK: {"kosc": "LeftLowerLeg", "budzet": 80, "neon": NEON_GW, "para": "x"},
                         SS: {"kosc": "LeftFoot", "budzet": 900, "para": "x"}},
                        cz, zakrywa=SZ.BUTY_ZAKRYWA, efekty=ef, glowna=SS,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.6, 0.35, 1.0)}])


def kosmiczny_arcykot():
    return {"id": "unique_arcykot", "nazwa": "Kosmiczny Arcykot — zbroja Unique (Mag)", "arkusz": ARKUSZ,
            "podpis": "Zbroja gładka: ikony z arkusza Pawła | model | kot w całej zbroi (3 rasy + demon)",
            "klasa": "mag", "rzadkosc": "unique", "bron": "unique_arcykot", "tarcza": None,
            "przedmioty": [arcykot_helm(), arcykot_klata(), arcykot_rekawice(), arcykot_pas(), arcykot_buty()]}


def zarejestruj(zg=None):
    zg = zg or ZG
    zg.ZESTAWY["unique_smok"] = smoczy_rycerz_burzy
    zg.ZESTAWY["unique_ninja"] = ninja_ksiezycowego_cienia
    zg.ZESTAWY["unique_arcykot"] = kosmiczny_arcykot
