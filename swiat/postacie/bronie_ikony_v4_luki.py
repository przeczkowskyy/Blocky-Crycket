# -*- coding: utf-8 -*-
"""BRONIE V4: RESZTA ŁUKÓW I STARTOWA PROCA ZWIADOWCY — sześć łuków (Unique i legendy) i proca budowane od nowa według
ikon w stylu pilota (D-342, D-345, Paweł 24.12.2026). Status: propozycja, nic w grze.

Metoda, części siatki i GLB: bronie_ikony_v4.py; chwyt łuku (CHWYT_LUKU), cięciwa, kamera walki i skrypt Blendera:
bronie_ikony_v4_luki_kostury.py (oba pliki tylko importowane, bez zmian).

    python -B swiat/postacie/bronie_ikony_v4_luki.py buduj   [id …]     # GLB, _efekty.json / _cieciwa.json do wynik/bronie_v4/
    python -B swiat/postacie/bronie_ikony_v4_luki.py podglad [id …]     # sama broń bez Blendera → TMP/podglad.png
    python -B swiat/postacie/bronie_ikony_v4_luki.py bramki  [id …]     # wejścia w ciało i zbroję, 3 rasy, bez Blendera
    python -B swiat/postacie/bronie_ikony_v4_luki.py pomiar  [id …]     # bramki + piksele z kamery walki → pomiar_luki_reszta.json
    python -B swiat/postacie/bronie_ikony_v4_luki.py plansza [id …]     # wynik/bronie_v4/luki.jpg

UKŁAD: chwyt (0, 0, 0), ramiona ±Y, lico +Z (od cięciwy), cięciwa po −Z, ciało kota po +X. Stacje ramion przepisane z
ikon obróconych cięciwą do pionu; szerokość w płaszczyźnie YZ (tę widać z kamery walki) ok. 1,3 × ikona.
Proca: rękojeść +Y, widełki w ±X, gumka i koszyczek przed licem (+Z); format jak proca od kowala
(bronie_gladkie_proce.py): siatka główna, osobna siatka Guma_Kieszonka i plik _cieciwa.json; gumki nie ma w siatce.
Katalog tymczasowy: BRONIE_V4_TMP (domyślnie <temp>/bronie_v4_luki, osobny od innych modułów).
"""
import json
import math
import os
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
os.environ.setdefault("BRONIE_V4_TMP", os.path.join(tempfile.gettempdir(), "bronie_v4_luki"))

import numpy as np  # noqa: E402
from swiat.postacie import bronie_ikony_v4 as J, bronie_ikony_v4_luki_kostury as LK  # noqa: E402
from swiat.postacie.bronie_ikony_v4 import Model, bron, bryla, loft, obrot, obrot_y, petla, rura, soczewka, ustaw, _norm  # noqa: E402

LUKI = ("unique_ninja", "las_legenda_jelen", "legenda_lowca_ognikow", "legenda_jaguar", "pustynia_legenda_sfinks", "gory_legenda_yeti")
PROCA = "proca"
IDS = LUKI + (PROCA,)
POMIAR = os.path.join(J.WYNIK, "pomiar_luki_reszta.json")
CHWYT_PROCY = {"zaczep": "KosturAttachment", "pos": [-0.08, 0, 0], "rot": [-90, 0, 0]}        # = kot_walka: proca startowa
# dzisiejszy chwyt łuków w katalogu (24.12.2026), wpisany na stałe: „dziś” ma się nie zmienić, gdy ktoś poprawi katalog
CHWYT_DZIS = {i: {"zaczep": "LeftGripAttachment", "pos": [0.0, p, 0.0], "rot": [90.0, 90.0, 0.0]}
              for i, p in (("unique_ninja", 0.0), ("las_legenda_jelen", 0.08), ("legenda_lowca_ognikow", 0.0), ("legenda_jaguar", 0.0), ("pustynia_legenda_sfinks", 0.08))}
CHWYT_DZIS["gory_legenda_yeti"] = {"zaczep": "LeftGripAttachment", "pos": [0.0, 0.08, 0.0], "rot": [60.98, -178.09, 92.05]}
J.WPISY[PROCA] = {"id": PROCA, "nazwa": "Proca", "klasa": "zwiadowca", "rodzaj": "proca", "slot": "Weapon",
                  "ikona": "assets/processed/WeaponSlingshot.png", "kot": CHWYT_PROCY}

# cięciwa: y, z końców (dół = −y), grubość jak w Łuku Półksiężyca, kolor z ikony
CIECIWY = {"unique_ninja": dict(y=0.940, z=-0.425, promien=0.028, kolor="E8ECF6", swieci=True),
           "las_legenda_jelen": dict(y=0.880, z=-0.345, promien=0.028, kolor="8CFFD9", swieci=True),
           "legenda_lowca_ognikow": dict(y=0.885, z=-0.360, promien=0.028, kolor="2A2A38", swieci=False),
           "legenda_jaguar": dict(y=0.905, z=-0.390, promien=0.028, kolor="A66BE6", swieci=False),
           "pustynia_legenda_sfinks": dict(y=0.905, z=-0.400, promien=0.034, kolor="5CF2E6", swieci=True),
           "gory_legenda_yeti": dict(y=0.885, z=-0.430, promien=0.030, kolor="5CF5F0", swieci=True)}


# =========================================================================== wspólne części łuków
def pasy(boki, czolo, tyl, denko):
    """Kolor ściany pierścienia z `Plyta`: boki od lica do cięciwy (RRGGBB albo funkcja stacji), wąskie czoło i tył."""
    n = len(boki) + 1

    def ton(i, j):
        if i < 0:
            return denko
        k = czolo if j == 2 * n - 1 else tyl if j == n - 1 else boki[j if j < n - 1 else 2 * n - 2 - j]
        return k(i) if callable(k) else k
    return ton


class Plyta:
    """Ramię łuku ze stacji ((y, z) lica, (y, z) od cięciwy, połowa grubości) i profilu [(ułamek od lica, ułamek grubości)]."""

    def __init__(self, stacje, profil):
        self.st, self.pr = stacje, profil

    def siatka(self, ton):
        ringi = []
        for a, b, t in self.st:
            a, b = np.array(a, float), np.array(b, float)
            pk = [(g * t, *(a + (b - a) * u)) for u, g in self.pr]
            ringi.append(pk + [(-q[0], q[1], q[2]) for q in pk[::-1]])
        return loft(ringi, ton)

    def pkt(self, n, u, bok=1, nad=0.0):
        """Punkt na boku ramienia: n = ułamkowy numer stacji, u = od lica (0) do cięciwy (1), bok = ±1 (strona X)."""
        i = min(int(n), len(self.st) - 2)
        q = [np.array(self.st[i][k], float) * (1 - n + i) + np.array(self.st[i + 1][k], float) * (n - i) for k in range(3)]
        y, z = q[0] + (q[1] - q[0]) * u
        return np.array([bok * (float(q[2]) * float(np.interp(u, *zip(*self.pr))) + nad), y, z])


def lustro(zn):
    return np.diag([1.0, float(zn), 1.0])


def owijka(m, kolory, r=0.098, dl=0.23, zwoje=9, segm=10):
    """Majdan z owijką: karbowany walec, kolory co zwój (jasny, główny, rowek)."""
    J_, G, C = kolory
    m.dodaj(obrot([(r if n % 2 else r + 0.014, y) for n, y in enumerate(np.linspace(-dl, dl, zwoje))],
                  lambda i, j: C if i < 0 or i % 4 == 3 else (J_ if (i // 2) % 2 else G), segm=segm), kat=30)


def pierscien(m, srodek, os_, r, h, kolory, zn=1, siatka=None, segm=10, sz=1.0):
    """Gruby pierścień (oprawa) wokół osi `os_`; kolory: jasny, główny, cień."""
    J_, G, C = kolory
    p = [(r * 0.55, -h), (r * 0.92, -h), (r, -h * 0.45), (r, h * 0.45), (r * 0.92, h), (r * 0.55, h)]
    m.dodaj(obrot(p, lambda i, j: C if i in (0, 4) or i < 0 else (J_ if i == 2 and j % segm in (1, 2, 3, segm // 2 + 1, segm // 2 + 2) else G), segm=segm, sz=sz),
            siatka, kat=35, M=lustro(zn) @ ustaw(os_), t=lustro(zn) @ np.array(srodek, float))


def roznica(kolory):
    """Kolor ścian rury ośmiobocznej z os = +Z: przód (lico) jasny, boki główne, od cięciwy cień."""
    J_, G, C = kolory
    return lambda i, j: (J_, G, G, C, C, G, G, J_)[j % 8]


def tuba(m, punkty, r, kolory, zn=1, siatka=None, plaska=0.85, kat=28, w_przod=False):
    """Rura po punktach (y, z); w_przod = biegnie głównie wzdłuż +Z (przekrój prowadzony od osi X, jasny grzbiet od góry)."""
    A, B, C = kolory
    ton = (lambda i, j: (B, A, A, B, B, C, C, B)[j % 8]) if w_przod else roznica(kolory)
    m.dodaj(rura([(0.0, q[0], q[1]) for q in punkty], r, ton, boki=8, os=(1, 0, 0) if w_przod else (0, 0, 1), plaska=1.0 if w_przod else plaska), siatka, kat=kat, M=lustro(zn))


def kreska(m, punkty, r, kolor, zn=1, siatka=None):
    """Cienka, spłaszczona kreska na powierzchni (słoje, rysy, błyski)."""
    n = len(punkty)
    pr = [r * (0.25 if k in (0, n - 1) else 1.0) for k in range(n)]
    m.dodaj(rura(punkty, pr, kolor, boki=4, os=(0, 0, 1), plaska=0.6), siatka, kat=25, M=lustro(zn))


def cieciwa(m, id_):
    c = CIECIWY[id_]
    g, d = (0.0, c["y"], c["z"]), (0.0, -c["y"], c["z"])
    m.dodaj(rura([d, (0, 0, c["z"]), g], c["promien"], c["kolor"], boki=6), "Cieciwa", kat=60)
    m.puste = {"Cieciwa_Dol": d, "Cieciwa_Gora": g, "Cieciwa_Srodek": (0.0, 0.0, c["z"])}
    return m


def orbita(srodek, promien, kat, dy=0.0):
    """Położenie części krążącej jak dziś: x = r·sin, z = r·cos względem Efekt_Orbita."""
    a = math.radians(kat)
    return np.array(srodek, float) + (promien * math.sin(a), dy, promien * math.cos(a))


# =========================================================================== ŁUK NOWIU (Unique Zwiadowcy, set Ninja)
@bron("unique_ninja")
def luk_nowiu():
    """Ikona: dwa stalowe, sierpowate ostrza z ostrym czołem i haczykami na końcach, wielkie półksiężyce jelców rogami
    ku majdanowi, granatowy majdan. Świecą sierpy i grań ostrzy."""
    m = Model("unique_ninja")
    m.neon.update({"Swiec_Sierpy": "DCE6FF", "Swiec_Grzbiet": "F2F6FF"})
    R = Plyta([((0.20, 0.150), (0.20, -0.110), 0.075), ((0.32, 0.250), (0.32, -0.110), 0.100), ((0.46, 0.260), (0.45, -0.105), 0.108), ((0.60, 0.225), (0.56, -0.125), 0.108),
               ((0.745, 0.140), (0.665, -0.175), 0.102), ((0.865, 0.010), (0.760, -0.260), 0.092), ((0.940, -0.135), (0.835, -0.365), 0.080), ((0.985, -0.255), (0.925, -0.455), 0.068),
               ((1.050, -0.305), (1.030, -0.500), 0.058), ((1.140, -0.285), (1.145, -0.455), 0.044), ((1.235, -0.150), (1.245, -0.180), 0.010)],
              [(0.0, 0.06), (0.26, 0.62), (0.44, 1.0), (0.52, 0.72), (0.80, 0.78), (1.0, 0.16)])
    ton = pasy(["F4F9FF", lambda i: "D3E2FB" if i < 7 else "E6F0FF", "93A8DC", "BCCCF0", "8295CE"], "FFFFFF", "6A7EBC", "6A7EBC")
    for zn in (1, -1):
        m.dodaj(R.siatka(ton), kat=24, M=lustro(zn))
        for bok in (1, -1):                                    # świecąca grań na najgrubszym miejscu ostrza
            kreska(m, [R.pkt(n, 0.45, bok, 0.004) for n in (1.7, 2.6, 3.5, 4.4, 5.3, 6.2, 7.1, 8.2)], 0.026, "F2F6FF", zn, "Swiec_Grzbiet")
        # półksiężyc jelca: rogi ku majdanowi (przedni dalej przed łapą), ciemna obwódka po zewnętrznej stronie łuku
        for siatka, gr, dy, sx, barwa in (("Swiec_Sierpy", 0.084, 0.0, 1.0, "DCE6FF"), (None, 0.056, 0.070, 0.80, lambda i, j: "6A80C2" if j in (1, 2, 5) else "4A5C98")):
            ringi = []
            for s in np.linspace(-1, 1, 11):
                z, y = 0.105 + (0.440 if s > 0 else 0.330) * s, 0.325 - (0.245 if s > 0 else 0.110) * s * s
                nor = _norm((0, 1.0, 1.15 * s if s > 0 else 0.9 * s))
                w, x = gr * (1 - s * s) ** 0.6 + 0.004, (0.142 * (1 - abs(s) ** 2.4) + 0.010) * sx
                c = np.array([0, y, z]) + nor * dy * (1 - s * s) ** 0.5
                ringi.append([c + nor * a * w + np.array([b * x, 0, 0]) for a, b in ((1, 0.35), (0.1, 1), (-1, 0.45), (-1, -0.45), (0.1, -1), (1, -0.35))])
            m.dodaj(loft(ringi, barwa), siatka, kat=30, M=lustro(zn))
    owijka(m, ("6478B4", "465688", "2A3358"), r=0.100, dl=0.225)
    return cieciwa(m, "unique_ninja")


# =========================================================================== ŁUK ŚWIETLISTEGO JELENIA (legenda Lasu)
@bron("las_legenda_jelen")
def luk_jelenia():
    """Ikona: kremowe poroże z dwoma odrostami na każdym ramieniu, złote rogi na końcach, złote pierścienie, miętowa
    owijka. Odrosty są przerysowane i idą przed lico (+Z), tam jest wolne miejsce."""
    m = Model("las_legenda_jelen")
    KO, ZL = ("FFFBEF", "F8EED6", "D2BC96"), ("FFE07A", "F2B02E", "B06E14")
    for zn in (1, -1):
        d = 0.03 if zn < 0 else 0.0                            # dolne ramię: odrosty trochę dłuższe, jak na ikonie
        tuba(m, [(0.16, 0.0), (0.30, 0.015), (0.43, 0.035), (0.56, 0.015), (0.68, -0.055), (0.79, -0.160), (0.89, -0.275)], (0.110, 0.128, 0.140, 0.138, 0.120, 0.108, 0.098), KO, zn)
        tuba(m, [(0.48, 0.040), (0.63, 0.150), (0.79, 0.225 + d), (0.95 + d, 0.225 + d)], (0.115, 0.098, 0.072, 0.010), KO, zn)
        tuba(m, [(0.25, 0.030), (0.245, 0.185), (0.300, 0.330 + d), (0.44, 0.415 + d)], (0.108, 0.092, 0.068, 0.010), KO, zn, w_przod=True)
        for bok in (1, -1):                                    # ciemny rowek poroża
            kreska(m, [(bok * x, y, z) for x, y, z in ((0.102, 0.27, -0.035), (0.121, 0.40, -0.010), (0.119, 0.52, -0.005), (0.103, 0.64, -0.055))], 0.022, "9C8260", zn)
        tuba(m, [(0.90, -0.285), (0.995, -0.360), (1.09, -0.370), (1.20, -0.300)], (0.112, 0.098, 0.066, 0.010), ZL, zn)
        pierscien(m, (0, 0.885, -0.268), (0, 0.64, -0.77), 0.140, 0.052, ZL, zn)
        pierscien(m, (0, 0.215, 0.0), (0, 1, 0), 0.182, 0.055, ZL, zn, segm=12)
    owijka(m, ("BDF2D6", "7ED0A8", "3F8D6E"), r=0.100, dl=0.20)
    # trzy listki ducha krążące przy górnym rogu (środek Efekt_Orbita, promień i kąty bez zmian)
    lst = [(0, -0.13), (0.055, -0.045), (0.07, 0.03), (0.035, 0.10), (0, 0.15), (-0.035, 0.10), (-0.07, 0.03), (-0.055, -0.045)]
    m.neon.update({"Orbita_%d" % n: "8CFFD9" for n in (1, 2, 3)})
    for n, kat, dy in ((1, 20, 0.055), (2, 140, -0.035), (3, 260, 0.095)):
        m.dodaj(soczewka(lst, 0.035, "8CFFD9"), "Orbita_%d" % n, kat=25, M=obrot_y(kat), t=orbita(ORBITA["las_legenda_jelen"], 0.24, kat, dy))
    return cieciwa(m, "las_legenda_jelen")


ORBITA = {"las_legenda_jelen": (0.0, 1.05, -0.345), "legenda_lowca_ognikow": (0.0, 1.06, -0.355)}


# =========================================================================== ŁUK ŁOWCY BŁĘDNYCH OGNIKÓW (legenda Bagna)
@bron("legenda_lowca_ognikow")
def luk_ognikow():
    """Ikona: czarne, słojowane drewno, srebrne szpony przy majdanie (jeden w górę ramienia, drugi przed łapę), srebrne
    rogi na końcach, zielona owijka. Miętowe płomyki to części krążące."""
    m = Model("legenda_lowca_ognikow")
    DR, SR = ("6B6684", "423E56", "262334"), ("F6FAFF", "C3CEDD", "7D8AA2")
    for zn in (1, -1):
        tuba(m, [(0.15, 0.0), (0.30, 0.020), (0.44, 0.035), (0.57, 0.010), (0.69, -0.065), (0.79, -0.170), (0.89, -0.290)], (0.112, 0.132, 0.145, 0.142, 0.126, 0.112, 0.100), DR, zn, kat=20)
        for bok in (1, -1):                                    # słoje
            kreska(m, [(bok * x, y, z) for x, y, z in ((0.124, 0.33, 0.030), (0.128, 0.46, 0.045), (0.121, 0.58, 0.010), (0.104, 0.70, -0.065), (0.092, 0.79, -0.165))], 0.020, "8E89AA", zn)
            kreska(m, [(bok * x, y, z) for x, y, z in ((0.098, 0.30, -0.055), (0.106, 0.43, -0.050), (0.102, 0.55, -0.070))], 0.018, "1B1926", zn)
        tuba(m, [(0.90, -0.300), (0.995, -0.375), (1.09, -0.385), (1.20, -0.315)], (0.108, 0.096, 0.064, 0.010), SR, zn)
        for y, z in ((0.845, -0.232), (0.915, -0.310)):
            pierscien(m, (0, y, z), (0, 0.66, -0.75), 0.128, 0.030, SR, zn, segm=9)
        # szpony: obejma przy majdanie, kieł w górę po licu, kieł przed łapę
        pierscien(m, (0, 0.225, 0.015), (0, 1, 0.05), 0.178, 0.055, SR, zn, segm=12)
        tuba(m, [(0.215, 0.090), (0.330, 0.215), (0.470, 0.265), (0.640, 0.215)], (0.115, 0.108, 0.076, 0.010), SR, zn)
        tuba(m, [(0.225, 0.090), (0.225, 0.250), (0.185, 0.385), (0.080, 0.485)], (0.110, 0.100, 0.070, 0.010), SR, zn, w_przod=True)
    owijka(m, ("83B47A", "4F8558", "28492F"), r=0.102, dl=0.20)
    m.neon.update({"Orbita_%d" % n: "6DF3D8" for n in (1, 2, 3)})
    k = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    pl = [(-0.115, 0.020, 0.0), (-0.075, 0.074, 0.0), (0.0, 0.088, 0.004), (0.075, 0.060, -0.020), (0.150, 0.034, -0.006), (0.215, 0.004, 0.030)]
    for n, kat, dy in ((1, 20, 0.08), (2, 140, -0.01), (3, 260, 0.12)):
        m.dodaj(loft([np.stack([dx + r * np.cos(k), np.full(6, y), 0.8 * r * np.sin(k)], 1) for y, r, dx in pl], "6DF3D8"), "Orbita_%d" % n, kat=40,
                M=obrot_y(kat), t=orbita(ORBITA["legenda_lowca_ognikow"], 0.22, kat, dy))
    return cieciwa(m, "legenda_lowca_ognikow")


# =========================================================================== ŁUK JAGUARA CIENIA (legenda Dżungli)
def pioro(dl, szer, kolory, szewron, grub=0.045):
    """Pióro wzdłuż +Y, płaskie w Z: stosina dalej niż brzegi, więc pas koloru układa się w szewron."""
    A, B = kolory
    ringi = []
    for t, w in ((0.0, 0.16), (0.16, 0.66), (0.36, 0.96), (0.50, 1.0), (0.64, 0.92), (0.84, 0.52), (1.0, 0.03)):
        x, g, y = szer / 2 * w, grub * (0.35 + 0.65 * w), t * dl
        s = y + 0.10 * dl * w
        ringi.append([[-x, y, 0], [0, s, g], [x, y, 0], [0, s, -g]])
    return loft(ringi, lambda i, j: szewron if i == 3 else (A if j in (0, 3) else B))


@bron("legenda_jaguar")
def luk_jaguara():
    """Ikona: czarne ramiona rozszerzone przy majdanie w kołnierze ze złotymi rozetami, zawinięte końce z kulką,
    wachlarze fioletowych piór ze złotym szewronem, fioletowa owijka. Świecą cętki."""
    m = Model("legenda_jaguar")
    m.neon["Swiec_Cetki"] = "FFC83D"
    CZ, CJ, CC = "3A3048", "5E5174", "211B2C"
    R = Plyta([((0.165, 0.245), (0.165, -0.150), 0.140), ((0.225, 0.262), (0.215, -0.145), 0.170), ((0.330, 0.200), (0.315, -0.112), 0.160), ((0.460, 0.160), (0.440, -0.105), 0.138),
               ((0.595, 0.100), (0.550, -0.125), 0.126), ((0.715, 0.005), (0.645, -0.180), 0.116), ((0.825, -0.115), (0.745, -0.270), 0.106), ((0.925, -0.235), (0.850, -0.375), 0.096)],
              [(0.0, 0.45), (0.16, 0.92), (0.45, 1.0), (0.80, 0.86), (1.0, 0.42)])
    ton = pasy([CJ, CZ, CZ, CC], CJ, CC, CC)
    FI, FC, ZL, PO = "9A58E6", "6C35B0", "FFC83D", "F59A32"
    for zn in (1, -1):
        L = lustro(zn)
        m.dodaj(R.siatka(ton), kat=30, M=L)
        # zawinięty koniec z kulką i fioletowa obwiązka
        tuba(m, [(0.880, -0.300), (0.985, -0.385), (1.085, -0.405), (1.165, -0.350), (1.190, -0.255), (1.145, -0.185)], (0.098, 0.092, 0.086, 0.082, 0.076, 0.070), (CJ, CZ, CZ), zn, w_przod=True)
        m.dodaj(obrot([(0.094 * math.sin(a), -0.094 * math.cos(a)) for a in np.linspace(0.3, math.pi - 0.3, 5)], lambda i, j: CJ if i >= 2 else CZ, segm=8), kat=40, M=L, t=L @ np.array([0, 1.115, -0.185]))
        for y, z in ((0.865, -0.285), (0.930, -0.345)):
            pierscien(m, (0, y, z), (0, 0.72, -0.69), 0.122, 0.030, ("B984F5", "8A4FCF", "5B2E8C"), zn, segm=8)
        # cętki: rozeta = złota soczewka z ciemnym środkiem, dalej kropki
        for bok in (1, -1):
            for n, u, r, roz in ((0.80, 0.27, 0.066, 1), (0.85, 0.74, 0.060, 1), (2.05, 0.46, 0.082, 1), (3.05, 0.30, 0.040, 0), (3.40, 0.62, 0.058, 1), (4.30, 0.35, 0.042, 0),
                                 (4.85, 0.64, 0.040, 0), (5.45, 0.38, 0.036, 0), (6.15, 0.60, 0.030, 0)):
                p = R.pkt(n, u, bok, 0.0)
                w = np.array([[0, 0, bok], [0, 1.0, 0], [1.0 * -bok, 0, 0]]).T
                w = np.stack([(0, 0, 1.0), (0, 1.0, 0), (float(bok), 0, 0)], 1)
                kr = [(r * math.cos(a), 0.92 * r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False) + 0.3]
                m.dodaj(soczewka(kr, 0.030 if roz else 0.026, ZL, h2=0.035), "Swiec_Cetki", kat=30, M=L @ w, t=L @ p)
                if roz:
                    m.dodaj(soczewka([(0.50 * a, 0.50 * b) for a, b in kr], 0.024, CC, h2=0.01), kat=30, M=L @ w, t=L @ (p + (bok * 0.017, 0, 0)))
        # wachlarz trzech piór przed licem
        for a, dx, dl, sz, kol, sw in ((6, 0.05, 0.54, 0.185, (FI, FC), ZL), (39, -0.02, 0.56, 0.185, (FC, FI) if zn > 0 else (PO, "C96E1C"), ZL if zn > 0 else FC),
                                       (74, -0.06, 0.42, 0.165, (FI, FC), ZL)):
            q = (dx, math.cos(math.radians(a)), math.sin(math.radians(a)))
            m.dodaj(pioro(dl, sz, kol, sw), kat=18, M=L @ ustaw(q, (1, 0, 0)), t=L @ np.array([dx * 0.6, 0.360, 0.115]))
    owijka(m, ("B984F5", "8A4FCF", "4E2580"), r=0.102, dl=0.20)
    return cieciwa(m, "legenda_jaguar")


# =========================================================================== ŁUK SPOJRZENIA SFINKSA (legenda Pustyni)
@bron("pustynia_legenda_sfinks")
def luk_sfinksa():
    """Ikona: ciosany piaskowiec, przy majdanie grube bloki z wielkim kocim okiem, na końcach rozszerzone czuby z
    małym okiem, turkusowa owijka i turkusowa cięciwa. Świecą oczy i węzły cięciwy."""
    m = Model("pustynia_legenda_sfinks")
    m.neon["Swiec_Turkus"] = "5CF2E6"
    R = Plyta([((0.175, 0.120), (0.175, -0.110), 0.115), ((0.235, 0.215), (0.225, -0.160), 0.175), ((0.335, 0.260), (0.310, -0.175), 0.196), ((0.480, 0.250), (0.445, -0.135), 0.192),
               ((0.610, 0.170), (0.570, -0.110), 0.158), ((0.715, 0.060), (0.665, -0.140), 0.124), ((0.815, -0.055), (0.745, -0.230), 0.114), ((0.900, -0.145), (0.840, -0.345), 0.116),
               ((0.980, -0.130), (0.935, -0.440), 0.138), ((1.070, -0.155), (1.045, -0.455), 0.126), ((1.150, -0.240), (1.150, -0.415), 0.082), ((1.205, -0.305), (1.205, -0.350), 0.034)],
              [(0.0, 0.42), (0.24, 1.0), (0.64, 1.0), (1.0, 0.46)])
    ton = pasy(["F6C98C", lambda i: "E3A562" if i not in (4, 5) else "DA9851", "B0703A"], "FFDCA8", "8F5629", "B0703A")
    TU_, TC = "5CF2E6", "123F44"
    for zn in (1, -1):
        L = lustro(zn)
        m.dodaj(R.siatka(ton), kat=17, M=L)
        for bok in (1, -1):
            w = np.stack([(0, 0, 1.0), (0, 1.0, 0), (float(bok), 0, 0)], 1)
            for (y, z), a, b, x, poch in (((0.365, 0.045), 0.185, 0.130, 0.190, -0.05), ((1.005, -0.265), 0.105, 0.080, 0.128, 0.10)):   # oko: powieka, tęczówka, źrenica
                ob = np.array([[math.cos(poch), -math.sin(poch)], [math.sin(poch), math.cos(poch)]])
                mig = [(0, a), (b * 0.62, a * 0.48), (b, 0), (b * 0.62, -a * 0.48), (0, -a), (-b * 0.62, -a * 0.48), (-b, 0), (-b * 0.62, a * 0.48)]
                mig = [tuple(ob @ np.array(q)) for q in mig]
                p = np.array([bok * x, y, z])
                pow_ = loft([[(q[0] * s, q[1] * s, h) for q in mig] for s, h in ((1.30, -0.05), (1.26, 0.022), (1.02, 0.046), (0.96, 0.012))], lambda i, j: "FFDCA8" if i == 1 else "C98546")
                m.dodaj(pow_, kat=20, M=L @ w, t=L @ p)
                m.dodaj(soczewka([(0.98 * q[0], 0.98 * q[1]) for q in mig], 0.058, TU_, z0=0.010, h2=0.02), "Swiec_Turkus", kat=30, M=L @ w, t=L @ p)
                m.dodaj(soczewka([(b * 0.80, 0), (0, a * 0.20), (-b * 0.80, 0), (0, -a * 0.20)], 0.030, TC, z0=0.052, h2=0.03), kat=30, M=L @ w, t=L @ p)
            for pk in (((3.9, 0.30), (4.5, 0.42), (5.0, 0.34), (5.6, 0.55)), ((2.9, 0.86), (3.5, 0.80), (4.1, 0.90))):        # pęknięcia kamienia
                kreska(m, [R.pkt(n, u, bok, 0.002) for n, u in pk], 0.016, "80491F", zn)
        for s_ in (-0.036, 0.036):
            pierscien(m, (0, 0.848 + 0.72 * s_, -0.232 - 0.69 * s_), (0, 0.72, -0.69), 0.190, 0.022, (TU_, TU_, TU_), zn, "Swiec_Turkus", segm=8, sz=0.86)
    owijka(m, ("9AF5DF", "3FCBB0", "187A72"), r=0.102, dl=0.215)
    return cieciwa(m, "pustynia_legenda_sfinks")


# =========================================================================== ŁUK LAWINY (legenda Gór, set Skóra Yeti)
def futro(m, zn, y0):
    """Kołnierz futra: rdzeń i dwa rzędy ciosanych kępek; górny rząd odgięty ku ramieniu, dolny ku majdanowi."""
    L = lustro(zn)
    m.dodaj(obrot([(0.09, -0.085), (0.165, -0.050), (0.185, 0.020), (0.150, 0.085), (0.08, 0.10)], "D9CCF4", segm=9), kat=40, M=L, t=(0, zn * y0, 0))
    for ile, y, r2, y2, gr, f in ((7, 0.030, 0.310, 0.135, 0.108, 0.0), (7, -0.025, 0.290, -0.075, 0.105, 0.45)):
        for q in range(ile):
            a = f + 2 * math.pi * q / ile
            k = np.array([math.cos(a), 0, math.sin(a)])
            dl = r2 * (1.0 if q % 2 else 0.88)
            sr = [k * (0.09 + dl) / 2 + (0, y0 + y + (y2 - y) * 0.35, 0)] if y > 0 else []
            m.dodaj(rura([k * 0.09 + (0, y0 + y, 0)] + sr + [k * dl + (0, y0 + y2, 0)], [gr] + [gr * 0.86] * len(sr) + [0.006],
                         lambda i, j: ("FFFFFF", "FFFFFF", "CDBDEE", "E9E0FB")[j], boki=4, os=(0, 1, 0), faza=0.785), kat=20, M=L)


@bron("gory_legenda_yeti")
def luk_lawiny():
    """Ikona: grafitowy kamień, od lica bryły błękitnego lodu z soplami, czapa śniegu na górnym ramieniu, białe futro po
    obu stronach czerwonej owijki, turkusowe zwoje przy zaczepach cięciwy (świecą)."""
    m = Model("gory_legenda_yeti")
    m.neon["Swiec_Zwoje"] = "5CF5F0"
    KA, KJ, KC = "5F677F", "8E97B0", "3A3F54"
    R = Plyta([((0.17, 0.075), (0.17, -0.105), 0.110), ((0.30, 0.085), (0.29, -0.120), 0.136), ((0.445, 0.065), (0.42, -0.135), 0.142), ((0.575, 0.010), (0.53, -0.175), 0.138),
               ((0.690, -0.075), (0.63, -0.250), 0.132), ((0.790, -0.185), (0.725, -0.355), 0.126), ((0.880, -0.275), (0.835, -0.450), 0.122), ((0.985, -0.310), (0.960, -0.490), 0.118),
               ((1.100, -0.285), (1.090, -0.455), 0.100), ((1.205, -0.225), (1.215, -0.365), 0.062)],
              [(0.0, 0.70), (0.34, 1.0), (0.72, 0.86), (1.0, 0.42)])
    ton = pasy([lambda i: KA if i % 2 else "6B7490", lambda i: KJ if i in (1, 4, 7) else KA, KC], KA, KC, KC)
    L1, L2, L3 = "BFEBFF", "58B4F0", "2E7CC8"

    def lod(obrys, xw, xz, zn):
        """Ciosana bryła lodu: obrys (y, z, ułamek „na zewnątrz”); szersza przy kamieniu, węższa od lica."""
        pk = [(b * (xw + (xz - xw) * f), y, z) for y, z, f in obrys for b in (1, -1)]
        cz, _ = bryla(pk, 0.016, lambda n: L1 if n @ _norm((0, 0.75, 0.65)) > 0.72 else (L2 if abs(n[0]) > 0.45 or n[1] > -0.1 else L3), lambda n: "E4F8FF")
        m.dodaj(cz, kat=12, M=lustro(zn))

    def sopel(y, z, y2, z2, r, zn):
        a, b = np.array([0, y, z], float), np.array([0, y2, z2], float)
        m.dodaj(rura([a, a + (b - a) * 0.45, b], (r, r * 0.62, 0.006), lambda i, j: (L1, L2, L3, L3, L2)[j], boki=5, os=(0, 0, 1)), kat=22, M=lustro(zn))
    for zn in (1, -1):
        m.dodaj(R.siatka(ton), kat=17, M=lustro(zn))
        lod([(0.330, 0.02, 0), (0.335, 0.215, 0.7), (0.470, 0.345, 1), (0.655, 0.215, 1), (0.740, 0.020, 0.8), (0.660, -0.080, 0), (0.480, 0.02, 0)], 0.158, 0.085, zn)
        lod([(0.700, -0.10, 0), (0.725, 0.040, 1), (0.800, -0.045, 1), (0.852, -0.165, 1), (0.822, -0.245, 0), (0.770, -0.18, 0)], 0.138, 0.075, zn)
        lod([(1.000, -0.350, 0), (1.020, -0.230, 1), (1.150, -0.145, 1), (1.240, -0.180, 1), (1.225, -0.290, 0), (1.100, -0.320, 0)], 0.108, 0.060, zn)
        # zwoje przy zaczepach cięciwy
        t = _norm((0, 0.76, -0.65))
        u, v = np.array([1.0, 0, 0]), np.cross(t, (1.0, 0, 0))
        k = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        for s, sk in ((-0.054, 0.03), (0.0, -0.03), (0.054, 0.03)):
            c = np.array([0, 0.890, -0.362]) + t * s
            m.dodaj(petla([c + u * 0.152 * math.cos(q) + v * 0.126 * math.sin(q) + t * sk * 0.5 * math.sin(q) for q in k], 0.024, ("5CF5F0",), 4, c), "Swiec_Zwoje", kat=60, M=lustro(zn))
        futro(m, zn, 0.262)
    # sople: na ikonie wiszą, tu idą od lodu przed lico i w dół
    for y, z, y2, z2, r in ((0.420, 0.285, 0.150, 0.500, 0.075), (0.360, 0.190, 0.130, 0.330, 0.058), (0.520, 0.300, 0.330, 0.520, 0.056)):
        sopel(y, z, y2, z2, r, 1)
    for y, z, y2, z2, r in ((0.500, 0.290, 0.760, 0.480, 0.078), (0.620, 0.200, 0.850, 0.300, 0.060), (0.780, -0.030, 1.010, 0.080, 0.060), (0.870, -0.140, 1.080, -0.050, 0.046)):
        sopel(y, z, y2, z2, r, -1)
    # czapa śniegu na górnym ramieniu
    m.dodaj(rura([(0, 0.900, -0.150), (0, 0.835, -0.070), (0, 0.745, 0.045), (0, 0.655, 0.165), (0, 0.560, 0.265), (0, 0.500, 0.320)], (0.030, 0.092, 0.112, 0.120, 0.098, 0.030),
                 lambda i, j: ("FFFFFF", "FFFFFF", "D3E2FA", "D3E2FA", "D3E2FA", "D3E2FA", "FFFFFF", "FFFFFF")[j], boki=8, os=(0, 0, 1)), kat=50)
    owijka(m, ("FF7466", "DE3B3B", "8E1D2C"), r=0.102, dl=0.215)
    return cieciwa(m, "gory_legenda_yeti")


# =========================================================================== PROCA (startowa broń Zwiadowcy, StarterSlingshot)
GUMA = {"gora": [-0.670, 1.090, 0.185], "dol": [0.455, 1.190, 0.185], "srodek": [-0.100, 0.740, 0.400], "promien": 0.034, "kolor": "D8453C"}
KOSZYK = (0.200, 0.120, 0.115)                                          # połowy wymiarów koszyczka


@bron(PROCA)
def proca():
    """Ramię odgięte na bok jest po stronie −X (na zewnątrz kota): z kamery walki tylko tam proca wystaje zza głowy, więc
    model to ikona oglądana od tyłu.
    Ikona: grube, jasnobrązowe widły Y ze ściętymi końcami, ciemna skórzana owijka rękojeści ze ściętym końcem kija,
    czerwone obwiązki pod końcami ramion, czerwona gumka i ciemny skórzany koszyczek."""
    m = Model(PROCA)
    D, DJ, DC, CI, RY = "A9834F", "CBA66C", "7A5932", "EBCB92", "5B3F22"
    SK, SJ, SC = "7A4A2C", "9C6540", "4A2A18"
    drewno = lambda i, j: CI if i == -1 else (DJ if j in (1, 2) else DC if j in (5, 6) else D)                      # noqa: E731
    # trzon: ścięty koniec wystaje spod skóry, u góry rozwidlenie
    m.dodaj(rura([(0.01, -0.65, 0), (0.0, -0.52, 0), (0, -0.2, 0), (0, 0.2, 0), (0, 0.42, 0), (0.0, 0.58, 0), (0.01, 0.70, 0)], (0.160, 0.168, 0.150, 0.150, 0.178, 0.205, 0.170),
                 drewno, boki=8, os=(1, 0, 0), faza=0.2), kat=30)
    RA = {1: ([(0.02, 0.52, 0), (0.160, 0.76, 0), (0.335, 1.02, 0), (0.480, 1.28, 0), (0.575, 1.55, 0)], (0.170, 0.188, 0.190, 0.190, 0.202)),
          -1: ([(-0.03, 0.52, 0), (-0.240, 0.735, 0), (-0.480, 0.930, 0), (-0.710, 1.140, 0), (-0.930, 1.385, 0)], (0.168, 0.172, 0.178, 0.192, 0.210))}
    for zn, (P, r) in RA.items():
        P = np.array(P, float)
        m.dodaj(rura(P, r, lambda i, j: CI if i == len(P) - 1 else drewno(max(i, 0), j), boki=8, os=(0, 0, 1), faza=0.2), kat=30)                                                                                  # noqa: B023
        t = _norm(P[-1] - P[-2])
        # słoje na ścięciu i rysy wzdłuż ramienia
        m.dodaj(rura([P[-1] + t * 0.001, P[-1] + t * 0.012], (0.112, 0.102), "B98B52", boki=8, os=(0, 0, 1), faza=0.2), kat=20)
        for z in (1, -1):
            b = np.cross(t, (0, 0, 1.0))
            kreska(m, [P[1] + b * 0.03 + (0, 0, z * 0.178), P[2] + b * 0.05 + (0, 0, z * 0.180), (P[2] + P[3]) / 2 + b * 0.04 + (0, 0, z * 0.182)], 0.020, RY)
        for a0 in (0.5, 2.4, 4.3):                              # pęknięcia ściętego końca (jak na ikonie)
            b = np.array([math.cos(a0), 0, math.sin(a0)])
            w_ = ustaw(t)
            kreska(m, [P[-1] + t * 0.014 + w_ @ (b * q) for q in (0.06, 0.12, 0.185)], 0.018, RY)
        s_ = np.array(GUMA["gora" if zn < 0 else "dol"], float)     # supełek: tu zaczyna się gumka (w grze Beam)
        m.dodaj(bryla([s_ + np.array(q) * (0.062, 0.055, 0.045) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (0.7, 0.7, 0.5), (-0.7, -0.7, 0.5), (0.7, -0.7, 0.5), (-0.7, 0.7, 0.5))], 0.008,
                      lambda n: "F0705F" if n[1] > 0.2 else "D8453C", lambda n: "F0705F")[0], kat=20)
        # czerwone obwiązki: trzy grube zwoje
        for s in (0.30, 0.52, 0.74):
            c = P[-2] + (P[-1] - P[-2]) * (s - 0.18)
            m.dodaj(obrot([(0.14, -0.040), (0.222, -0.035), (0.238, 0.0), (0.222, 0.035), (0.14, 0.040)], lambda i, j: "F0705F" if i == 2 and j % 9 < 4 else ("A82E2A" if i in (0, 3) else "D8453C"), segm=10),
                    kat=45, M=ustaw(t), t=c)
    q = np.array([-0.17, 0.50, 0.06])                            # sęk na trzonie
    m.dodaj(rura([(0, 0.50, 0.02), q * (0.8, 1, 0.8), q * (1.25, 1.02, 1.25)], (0.095, 0.075, 0.060), lambda i, j: CI if i == 2 else (DJ if j in (1, 2) else D), boki=7), kat=30)
    # skórzana owijka: ukośne, zachodzące na siebie pasy (piła w przekroju)
    y = np.linspace(-0.47, 0.36, 6)
    prof = [(0.12, y[0] - 0.012)]
    for a, b in zip(y[:-1], y[1:]):
        prof += [(0.196, a), (0.168, b - 0.004)]
    prof += [(0.12, y[-1] + 0.006)]
    V, F, K_ = obrot(prof, lambda i, j: SC if i % 2 == 0 else (SJ if j in (2, 3) else SK), segm=9)
    V = np.array(V)
    V[:, 1] += 0.18 * V[:, 0] * (np.abs(V[:, 1]) < 0.42)
    m.dodaj((V, F, K_), kat=30)
    # koszyczek: skórzana łódka w poprzek naciągu, z nitami
    s = np.array(GUMA["srodek"], float)
    kx, ky, kz = KOSZYK
    ringi = []
    for q in (-1.0, -0.72, -0.3, 0.3, 0.72, 1.0):
        w = math.sqrt(max(0.0, 1 - (0.93 * q) ** 2))
        ringi.append([(kx * q, ky * w * math.cos(a) + 0.03 * q * q, kz * w * math.sin(a) + 0.04 * q * q) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    m.dodaj(loft(ringi, lambda i, j: "4B3A38" if i in (-1, 0, 4, 5) else ("8A7168" if j in (0, 1) else "66524C")), "Guma_Kieszonka", kat=45, t=s)
    for q in (-0.74, 0.74):
        m.dodaj(soczewka([(0.034 * math.cos(a), 0.034 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)], 0.022, "D8A25A", h2=0.03), "Guma_Kieszonka", kat=30,
                t=s + (kx * q, 0.016, kz * 0.72))
    return m


# =========================================================================== pliki
def buduj(ids):
    os.makedirs(J.WYNIK, exist_ok=True)
    J.buduj([i for i in ids])
    for i in ids:
        if i == PROCA:
            e = {"rodzaj": "proca", **{k: GUMA[k] for k in ("gora", "dol", "srodek", "promien", "kolor")}, "swieci": False,
                 "kieszonka": {"rozmiar": [2 * v for v in KOSZYK], "kolor": "66524C", "siatka": "Guma_Kieszonka"}, "kamyk": {"rozmiar": 0.17, "kolor": "8D949C"},
                 "zrodlo": "swiat/postacie/bronie_ikony_v4_luki.py: gumki (Beam) poza siatką, koszyczek jako osobna siatka"}
            p = os.path.join(J.WYNIK, i + "_cieciwa.json")
        else:
            p, c = os.path.join(J.WYNIK, i + "_efekty.json"), CIECIWY[i]
            with open(p, encoding="utf-8") as f:
                e = json.load(f)
            q = {"Cieciwa_Gora": [0.0, c["y"], c["z"]], "Cieciwa_Dol": [0.0, -c["y"], c["z"]], "Cieciwa_Srodek": [0.0, 0.0, c["z"]]}
            if "punkty" in e["cieciwa"]:
                e["cieciwa"]["punkty"] = q
            else:
                e["cieciwa"].update(gora=q["Cieciwa_Gora"], dol=q["Cieciwa_Dol"], srodek=q["Cieciwa_Srodek"])
            e["cieciwa"].update(promien=c["promien"], kolor=c["kolor"], swieci=c["swieci"])
            for n, v in dict(q, **ZACZEPY.get(i, {})).items():
                e["zaczepy"][n]["pos"] = list(v)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(e, f, ensure_ascii=False, indent=1)


# zaczepy efektów na nowych kształtach (reszta zostaje jak dziś: majdan i smuga strzału się nie ruszyły)
ZACZEPY = {"unique_ninja": {"Efekt_Smuga0": (0.0, -1.08, -0.42), "Efekt_Smuga1": (0.0, 1.08, -0.42)},
           "las_legenda_jelen": {"Efekt_Orbita": ORBITA["las_legenda_jelen"], "Efekt_Iskry": ORBITA["las_legenda_jelen"]},
           "legenda_lowca_ognikow": {"Efekt_Orbita": ORBITA["legenda_lowca_ognikow"], "Efekt_Iskry": ORBITA["legenda_lowca_ognikow"]},
           "legenda_jaguar": {"Efekt_Iskry": (0.0, 0.0, 0.12)},
           "pustynia_legenda_sfinks": {"Efekt_Orbita": (0.0, 0.365, 0.045), "Efekt_Iskry": (0.0, 0.365, 0.045)},
           "gory_legenda_yeti": {"Efekt_Iskry": (0.0, 0.47, 0.30), "Efekt_Smuga0": (0.0, 0.0, -0.40)}}


# =========================================================================== dzisiejsze modele i chwyty
def _filtr(zrodlo, wyj, skala=None, usun=(), siatki=None):
    """Kopia GLB: skala, bez spójnych kawałków, których środek leży w `usun` (gumki procy z brył), tylko wybrane siatki."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from swiat.postacie import bronie_v3 as V3
    g, dane = V3.czytaj_glb(zrodlo)
    if siatki:
        g["nodes"] = [n for n in g["nodes"] if "mesh" in n and n["name"] in siatki]
        g["meshes"] = [m for m in g["meshes"] if m["name"] in siatki]
        for k, n in enumerate(g["nodes"]):
            n["mesh"] = next(q for q, m in enumerate(g["meshes"]) if m["name"] == n["name"])
        g["scenes"][0]["nodes"] = list(range(len(g["nodes"])))
    for m in g["meshes"]:
        for q in m["primitives"]:
            V, N = V3._tablica(g, dane, q["attributes"]["POSITION"], 3), V3._tablica(g, dane, q["attributes"]["NORMAL"], 3)
            if skala is not None:
                V *= np.array(skala, "f4")
                N /= np.array(skala, "f4")
                N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            if len(usun):
                F = _indeksy(g, dane, q["indices"])
                inv = np.unique(np.round(V, 4), axis=0, return_inverse=True)[1].ravel()
                G = inv[F]
                n = inv.max() + 1
                _, et = connected_components(coo_matrix((np.ones(2 * len(G)), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), shape=(n, n)), directed=False)
                for k in range(et.max() + 1):
                    w = et[inv] == k
                    if min(np.linalg.norm((V[w].min(0) + V[w].max(0)) / 2 - np.array(u)) for u in usun) < 0.03:
                        V[w] = 0.0                              # kawałek znika w pięści (trójkąty bez pola)
            a = g["accessors"][q["attributes"]["POSITION"]]
            a["min"], a["max"] = V.min(0).tolist(), V.max(0).tolist()
    os.makedirs(os.path.dirname(wyj), exist_ok=True)
    V3.zapisz_glb(wyj, g, dane)
    return wyj


def _indeksy(g, dane, nr):
    a = g["accessors"][nr]
    b = g["bufferViews"][a["bufferView"]]
    dt = {5121: "<u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
    return np.frombuffer(bytes(dane), dt, a["count"], b.get("byteOffset", 0) + a.get("byteOffset", 0)).astype(int).reshape(-1, 3)


def glb(i, w, gumy=False):
    """Siatka do pomiaru i renderu; w = "d" (dziś) albo "n" (nowa). Proca: gumki i koszyczek ruszają się osobno."""
    if i != PROCA:
        return J.dzis_glb(i) if w == "d" else J.nowa_glb(i)
    wyj = os.path.join(J.TMP, "proca", w + ".glb")
    if w == "n":
        return J.nowa_glb(i) if gumy else _filtr(J.nowa_glb(i), wyj, siatki=(PROCA,))
    from swiat.postacie import bronie_startowe as BS, kot_walka as KW
    from swiat.test_walki2 import cieciwa as C
    usun = [c["p"] for c in KW.bron("zwiadowca").czesci if c["n"] in C.GUMA_STARTOWEJ]
    return _filtr(os.path.join(TU, "wynik", "bronie_startowe", "przedmioty", "proca.glb"), wyj, (BS.KOT_GRUBOSC, BS.KOT_DLUGOSC, BS.KOT_GRUBOSC), usun)


def chwyt(i, w):
    return CHWYT_PROCY if i == PROCA else CHWYT_DZIS[i] if w == "d" else LK.CHWYT_LUKU


def wpis(i, w):
    return dict(J.wpis(i), kot=dict(chwyt(i, w)))


def guma(i, w):
    if i != PROCA:
        return LK.cieciwa(i, w == "n")
    from swiat.test_walki2 import cieciwa as C
    if w == "d":
        return C.guma_procy_startowej()
    with open(os.path.join(J.WYNIK, PROCA + "_cieciwa.json"), encoding="utf-8") as f:
        return json.load(f)


class KotProcy(LK.Kot):
    """Kot z procą: gumka i koszyczek w klatce z test_walki2/cieciwa.stan (prawa łapa trzyma, lewa naciąga)."""

    def stan(self, kot, cc, klip, f, srodek=(0, 0, 0)):
        from swiat.test_walki2 import cieciwa as C
        rama, pam = (lambda W: self.rama(kot, W)), {}
        k = C.KLATKI.get(klip)
        if k and f >= k["puszcza"]:
            C.stan(self.p, rama, cc, klip, k["puszcza"] - 1, pam, srodek, "proca")
        st = C.stan(self.p, rama, cc, klip, f, pam, srodek, "proca")
        st["W"] = self.poza(klip, f)
        st["R"], st["t"] = rama(st["W"])
        return st


def _bryly_procy(st, cc, bez_strzaly=False):
    from swiat.test_walki2.testy import plansza_cieciwy as PC
    if "kieszonka" not in cc:
        return _BRYLY_LUKU(st, cc, bez_strzaly)
    r = max(cc["promien"], 0.03)
    wyn = [PC.odcinek(st["gora"], st["naciag"], r, cc["kolor"]), PC.odcinek(st["naciag"], st["dol"], r, cc["kolor"])]
    if st["waga"] <= 0 and st["kamyk"] and cc.get("siatka_w_glb"):
        return wyn
    d = np.asarray(st["naciag"]) - np.asarray(st["widly"])
    o = PC._osie(d) if np.linalg.norm(d) > 1e-3 else np.eye(3).tolist()
    return wyn + [{"typ": "blok", "c": list(map(float, st["naciag"])), "osie": o, "s": list(cc["kieszonka"]["rozmiar"]), "kolor": cc["kieszonka"]["kolor"]}]


_BRYLY_LUKU = LK._bryly_cieciwy


# =========================================================================== bramki
def _wejscia_procy(arg):
    """Jak LK._wejscia, dla procy w prawej łapie: siatka procy i gumka z koszyczkiem względem głowy, tułowia i zbroi."""
    rasa, w, plik, zbroja = arg
    from swiat.postacie import koty_ras_v3 as B, zbroje_gladkie as Z, bronie_v3_kontrola as KO, bron_w_zbroi as BZ
    from swiat.test_walki2 import cieciwa as C
    K, cc = KotProcy(rasa), guma(PROCA, w)
    S, W0, P = K.S, K.W0, KO._punkty(plik, 2500)
    trzyma = ("RightHand", "RightLowerArm")
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}
    glowa = [(s["kosc"], Z.Powloka("x", s["kosc"], s["V"] - sr.get(s["kosc"], sr["Head"]), s["F"]), s["V"].min(0) - 0.02, s["V"].max(0) + 0.02)
             for s in B.siatki(rasa).values() if s["nazwa"].startswith(("Glowa", "Ucho L", "Ucho P", "Kok", "Grzywka", "Pasmo", "Kucyk"))]
    tulow = [b for b in K.bryly if b["kosc"] in KO.GRUPY_CIALA["tulow"]]
    pancerz = [O for q in Z.opis_zestawu(zbroja)["przedmioty"] if q["rzecz"] != "rekawice" for O in Z.powloki(Z._uzupelnij(q)) if O.kosc not in trzyma]
    for O in pancerz:
        O.lo, O.hi = np.min([b[3] for b in O.bryly], axis=0), np.max([b[4] for b in O.bryly], axis=0)
    wyn = {(c, g): (0.0, "") for c in ("luk", "cieciwa") for g in ("glowa", "tulow", "zbroja")}
    u, ziemia = np.linspace(0, 1, 24)[:, None], (9.0, "")

    def wez(kl, g, gdzie):
        if len(g) and float(g.max()) > wyn[kl][0]:
            wyn[kl] = (round(float(g.max()), 3), gdzie)
    for klip in BZ.klipy_walki("zwiadowca", "proca"):
        if klip not in K.kl:
            continue
        for f in range(0, K.kl[klip].dlugosc + 1, 2 if klip in C.KLATKI else 3):
            st = K.stan(CHWYT_PROCY, cc, klip, f)
            W, gdzie = st["W"], "%s:%d" % (klip, f)
            kosz = C._elipsoida(st["naciag"], st["R"], [v / 2 for v in cc["kieszonka"]["rozmiar"]])
            X = {"luk": P @ st["R"].T + st["t"], "cieciwa": np.concatenate([st["gora"] + (st["naciag"] - st["gora"]) * u, st["naciag"] + (st["dol"] - st["naciag"]) * u, kosz])}
            if X["luk"][:, 1].min() < ziemia[0]:
                ziemia = (round(float(X["luk"][:, 1].min()), 3), gdzie)
            for co, Q in X.items():
                if co == "cieciwa" and st["waga"] > 0:
                    Q = Q[np.linalg.norm(Q - st["naciag"], axis=1) > 0.35]
                for b in tulow:
                    (Ra, ta), (Rc, tc) = W0[b["kosc"]], W[b["kosc"]]
                    wez((co, "tulow"), S._glebokosc(b, S._lokalnie(W0, b["kosc"], (Q - tc) @ Rc @ Ra.T + ta)), gdzie)
                for k, O, lo, hi in glowa:
                    (Ra, ta), (Rc, tc) = W0[k], W[k]
                    Y = (Q - tc) @ Rc @ Ra.T + ta
                    m = np.all((Y >= lo) & (Y <= hi), axis=1)
                    if m.any():
                        wez((co, "glowa"), O.glebokosc(Y[m] - sr.get(k, sr["Head"])), gdzie)
                for O in pancerz:
                    Rc, tc = W[O.kosc]
                    Y = (Q - tc) @ Rc - (sr[O.kosc] - W0[O.kosc][1])
                    m = np.all((Y >= O.lo) & (Y <= O.hi), axis=1)
                    if m.any():
                        wez((co, "zbroja"), O.glebokosc(Y[m], potwierdz=True), gdzie + " " + O.nazwa)
    return dict({"%s/%s" % k: v for k, v in wyn.items()}, ziemia=ziemia)


def bramki(ids, ex):
    """{id: {kontrola, wejscia, twarz, niezdane}} — trzy rasy, wszystkie klipy walki, dzisiejszy chwyt i chwyt z reguły."""
    from swiat.postacie import bronie_v3_kontrola as K, bronie_ikony_v4_luki as Ja
    pary = [(i, w) for i in ids for w in "dn"]
    zad = [(wpis(i, w), glb(i, w)) for i, w in pary]
    tw = ex.map(J._szybkie, [(r, a, [g]) for a, g in zad for r in J.RASY])
    we = [ex.submit(Ja._wejscia_procy, (r, w, glb(i, w), K.ZBROJA)) if i == PROCA else ex.submit(LK._wejscia, (r, i, glb(i, w), chwyt(i, w), guma(i, w), K.ZBROJA, 2500))
          for i, w in pary for r in J.RASY]
    kon = dict(zip(pary, K.mierz(zad, ex)))
    twarz = {p: max(next(tw)[0][4] for _ in J.RASY) for p in pary}
    it, wej = iter(we), {}
    for p in pary:
        r = [next(it).result() for _ in J.RASY]
        wej[p] = {k: list((min if k == "ziemia" else max)((q[k] for q in r), key=lambda x: x[0])) for k in r[0]}
    out = {}
    for i in ids:
        d, q, zle = kon[i, "d"], kon[i, "n"], []
        for r in J.RASY:
            a, b = d["rasy"][r], q["rasy"][r]
            zle += ["%s/%s %.3f→%.3f" % (p, r, a[p], b[p]) for p in ("glowa", "tulow", "zbroja") if b[p] > a[p] + 0.03 + 1e-9]
            if b["ziemia"] < min(0.0, a["ziemia"]) - 1e-9:
                zle.append("ziemia/%s %.3f→%.3f" % (r, a["ziemia"], b["ziemia"]))
            if b["luz"] > max(K.LUZ_ZERO, a["luz"]):
                zle.append("luz/%s %.3f" % (r, b["luz"]))
        zle += ["%s %.3f→%.3f (%s)" % (k, wej[i, "d"][k][0], v[0], v[1]) for k, v in wej[i, "n"].items() if k != "ziemia" and v[0] > wej[i, "d"][k][0] + 0.03 + 1e-9]
        otw, tr = K.otwarte(J.nowa_glb(i))
        if otw or not 1500 <= tr <= 2600:
            zle.append("otwarte %d, trójkąty %d" % (otw, tr))
        if twarz[i, "n"] > max(1.0, twarz[i, "d"]):
            zle.append("twarz zasłonięta %.1f%%" % twarz[i, "n"])
        bez = lambda x: {k: v for k, v in x.items() if k != "rasy"}                                                 # noqa: E731
        out[i] = {"kontrola": {"dzis": bez(d), "nowa": dict(bez(q), trojkaty=tr, otwarte=otw)}, "wejscia": {"dzis": wej[i, "d"], "nowa": wej[i, "n"]},
                  "twarz_zaslonieta_proc": [twarz[i, "d"], twarz[i, "n"]], "niezdane": zle}
        print("%-24s %s  trójkąty %d→%d otwarte %d  twarz %.1f→%.1f%% | %s" % (i, "  ".join("%s %.3f→%.3f" % (p, d[p], q[p]) for p in K.POLA), d["trojkaty"], tr, otw, twarz[i, "d"], twarz[i, "n"],
                                                                               "; ".join(zle) or "OK"), flush=True)
        print("    z naciągiem: " + "  ".join("%s %.3f→%.3f" % (k, wej[i, "d"][k][0], v[0]) for k, v in wej[i, "n"].items()), flush=True)
    return out


# =========================================================================== piksele z kamery walki i plansza
KL_LUK = [(nz, kl, f, kam) for nz, kl, f, kam, _k in LK.KLATKI if nz in ("sięga", "pełny naciąg", "puszczenie")]
# proca: w środku walki kamera stoi jak przy łuku (sprawdzone odtwarzaczem dla trzech walk); w PIERWSZEJ turze ujęcie
# „pocisk” zaczyna się zza pleców i głowa zasłania całą procę, dawną i nową
KL_PROCA = [(nz, "atak_proca", f, kam) for (nz, _kl, _f, kam), f in zip(KL_LUK, (7, 14, 17))]


def _ujecia(i, tylko=None):
    k = [(nz, kl, f, LK.kamera_walki(kam)) for nz, kl, f, kam in (KL_PROCA if i == PROCA else KL_LUK) if tylko is None or nz in tylko]
    return k + [("przód", "idle" if i == PROCA else "idle_luk", 0, LK._kamera_przodu(-1 if i == PROCA else 1))]


def _grupa(klucz, i, w, plik, rasa, tylko=None, **k):
    cc = dict(guma(i, w))
    g = dict(klucz=klucz, id=i, glb=plik, kot=chwyt(i, w), cc=cc, ujecia=_ujecia(i, tylko), **k)
    if i == PROCA:
        g["K"] = KotProcy(rasa)
    return g


def _render(rasa, grupy, rozmiar, probki):
    LK._bryly_cieciwy = _bryly_procy
    try:
        return LK.renderuj(rasa, grupy, rozmiar, probki)
    finally:
        LK._bryly_cieciwy = _BRYLY_LUKU


def _wczytaj():
    if os.path.isfile(POMIAR):
        with open(POMIAR, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _zapisz(c):
    with open(POMIAR, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


def piksele(ids):
    """Maski z Blendera (kot zasłania): 3 klatki ataku z kamery walki i spoczynek od przodu, trzy rasy."""
    maski = {(i, w): J.maska_glb(glb(i, w), os.path.join(J.TMP, "maski", w, i + ".glb")) for i in ids for w in "dn"}
    px = {}
    for r in J.RASY:
        pl = _render(r, [_grupa("m%s_%s" % (w, i), i, w, g, r, maska=True) for (i, w), g in maski.items()], 420, 8)
        for i, w in maski:
            px[r, i, w] = {u[0]: J._magenta(pl["m%s_%s" % (w, i), u[0]]) for u in _ujecia(i)}
    c = _wczytaj()
    for i in ids:
        at = lambda r, w: float(np.mean([v for k, v in px[r, i, w].items() if k != "przód"]))                      # noqa: E731,B023
        sr = {w: {k: round(float(np.mean([px[r, i, w][k] for r in J.RASY]))) for k in px[J.RASY[0], i, w]} for w in "dn"}
        a, b = (round(float(np.mean([at(r, w) for r in J.RASY]))) for w in "dn")
        x = c.setdefault(i, {})
        x.update(piksele={"dzis": sr["d"], "nowa": sr["n"]}, piksele_rasy={r: {"dzis": px[r, i, "d"], "nowa": px[r, i, "n"]} for r in J.RASY}, atak=[a, b], spoczynek=[sr["d"]["przód"], sr["n"]["przód"]])
        x["niezdane"] = [q for q in x.get("niezdane", []) if not q.startswith("atak/")] + ["atak/%s %+.0f%%" % (r, 100 * (at(r, "n") / at(r, "d") - 1)) for r in J.RASY if at(r, "n") < 1.25 * at(r, "d")]
        print("%-24s atak %d→%d (%+.0f%%) spoczynek %d→%d  %s | %s" % (i, a, b, 100 * (b / a - 1), *x["spoczynek"], sr, "; ".join(x["niezdane"]) or "WARUNEK SPEŁNIONY"), flush=True)
    _zapisz(c)


def plansza(ids, nazwa="luki.jpg", rasa="czlowiek", S=380, probki=32):
    """ikona | dziś spoczynek | nowy spoczynek | dziś pełny naciąg z kamery walki | nowy pełny naciąg | telefon dziś i nowy."""
    from PIL import Image, ImageDraw
    r = _render(rasa, [_grupa("p%s_%s" % (w, i), i, w, glb(i, w), rasa, ("pełny naciąg",)) for i in ids for w in "dn"], 760, probki)
    c = _wczytaj()
    TEL = {"przód": 135, "pełny naciąg": 163}
    im = Image.new("RGB", (5 * S + 2 * 175, 34 + (S + 30) * len(ids)), "white")
    d = ImageDraw.Draw(im)
    for x, n in enumerate(("ikona", "dziś: spoczynek", "NOWY: spoczynek", "dziś: pełny naciąg", "NOWY: pełny naciąg")):
        LK._podpis(d, (x * S + 8, 4), n, 21, (40, 20, 90))
    for x, n in enumerate(("telefon: dziś", "telefon: NOWY")):
        LK._podpis(d, (5 * S + 6 + 175 * x, 4), n, 21, (40, 20, 90))
    for y, i in enumerate(ids):
        g, m = 34 + y * (S + 30), c.get(i)
        op = "%s (%s)" % (J.wpis(i)["nazwa"], i)
        if m and "atak" in m:
            op += "   piksele: atak %d → %d (%+.0f%%), spoczynek %d → %d   trójkąty %d   %s" % (*m["atak"], 100 * (m["atak"][1] / m["atak"][0] - 1), *m["spoczynek"], m["kontrola"]["nowa"]["trojkaty"],
                                                                                            "warunki spełnione" if not m["niezdane"] else "NIE: " + "; ".join(m["niezdane"])[:110])
        LK._podpis(d, (6, g + 2), op)
        o = Image.open(os.path.join(REPO, J.wpis(i)["ikona"])).convert("RGBA")
        o = o.crop(o.getchannel("A").getbbox())
        o.thumbnail((S - 24, S - 24), Image.LANCZOS)
        im.paste(o, ((S - o.width) // 2, g + 28 + (S - o.height) // 2), o)
        for x, (w, u) in enumerate((("d", "przód"), ("n", "przód"), ("d", "pełny naciąg"), ("n", "pełny naciąg"))):
            im.paste(Image.open(r["p%s_%s" % (w, i), u]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), ((x + 1) * S, g + 28))
        for x, w in enumerate("dn"):
            yy = g + 34
            for u in ("przód", "pełny naciąg"):
                im.paste(Image.open(r["p%s_%s" % (w, i), u]).convert("RGB").resize((TEL[u], TEL[u]), Image.LANCZOS), (5 * S + 6 + 175 * x, yy))
                yy += TEL[u] + 8
    im.save(os.path.join(J.WYNIK, nazwa), quality=90)
    print(os.path.join(J.WYNIK, nazwa), flush=True)


def podglad(ids):
    """J.podglad z ujęciami dla łuku: przód | ukos od tyłu | bok jak na ikonie (+Z w prawo) | trzy czwarte."""
    stare, J._z_kamery = J._z_kamery, lambda i: [obrot_y(90 if i != PROCA else 60), obrot_y(125)]
    try:
        J.podglad(ids, 430)
    finally:
        J._z_kamery = stare


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    co = argv[0] if argv else "buduj"
    ids = [a for a in argv[1:] if not a.startswith("--")] or list(IDS)
    os.makedirs(J.TMP, exist_ok=True)
    if co == "buduj":
        buduj(ids)
    elif co == "podglad":
        podglad(ids)
    elif co in ("bramki", "pomiar"):
        with R.Kolejka(), R._Pula() as ex:
            w = bramki(ids, ex)
            c = _wczytaj()
            for i in ids:
                c[i] = dict(c.get(i, {}), **w[i])
            _zapisz(c)
        if co == "pomiar":
            piksele(ids)
    elif co == "piksele":
        piksele(ids)
    elif co == "plansza":
        plansza(ids)
    else:
        raise SystemExit("nieznane polecenie: " + co)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
