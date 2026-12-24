# -*- coding: utf-8 -*-
"""BRONIE V4 — siedem broni Maga od nowa według ikon (D-342, D-345), metodą pilota z bronie_ikony_v4.py.
Status: propozycja, nic w grze. Kostur Pradawnej Ropuchy, Berło Zaćmienia, Berło-Piorunochron, Berło Złotego Żołędzia,
Berło Kociego Faraona, Kostur Czarnej Dziury (Unique), Chochla Mistrza (Unique).

    python -B swiat/postacie/bronie_ikony_v4_mag.py buduj [id …]     # GLB i _efekty.json do wynik/bronie_v4/
    python -B swiat/postacie/bronie_ikony_v4_mag.py podglad [id …]   # sama broń z kamery spoczynku i walki, bez Blendera
    python -B swiat/postacie/bronie_ikony_v4_mag.py wmapie [id …]    # test w mapie wolnego miejsca, z obrotem części krążących
    python -B swiat/postacie/bronie_ikony_v4_mag.py szybko [id …]    # przybliżone piksele z kamery walki, bez Blendera
    python -B swiat/postacie/bronie_ikony_v4_mag.py kontrola [id …]  # same bramki (trzy rasy, wszystkie klipy Maga)
    python -B swiat/postacie/bronie_ikony_v4_mag.py pomiar [id …]    # bramki + piksele (Blender) → pomiar_mag.json
    python -B swiat/postacie/bronie_ikony_v4_mag.py plansza [id …]   # mag.jpg

Mapy (`mapa`) liczy pilot, katalog tymczasowy: BRONIE_V4_TMP. Chwyt gry się nie zmienia. Kamera spoczynku i kamera
walki patrzą na kostur z azymutów różnych o ok. 120°, dlatego płaskie głowice mają lico z obu stron i stoją w połowie
tego kąta (OBROT, obrót wokół osi drzewca): z obu kamer widać je pod kątem ok. 30°. Kadry walki: KLATKI_KOSTURA.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from swiat.postacie import bronie_ikony_v4 as J  # noqa: E402
from swiat.postacie import bronie_ikony_v4_luki_kostury as LK  # noqa: E402
from swiat.postacie import bronie_ikony_v4_wojownik as W  # noqa: E402
from swiat.postacie.bronie_ikony_v4 import Model, _norm, bron, bryla, loft, obrot, obrot_y, petla, rura, soczewka, ustaw  # noqa: E402
from swiat.postacie.bronie_ikony_v4_wojownik import plyta, tony, wstega  # noqa: E402

IDS = ("legenda_arcydruid", "legenda_kaplan_zacmienia", "gory_legenda_burza", "las_legenda_zoladz", "pustynia_legenda_faraon",
       "unique_arcykot", "unique_szef")
OBROT = {"legenda_arcydruid": 20.0, "legenda_kaplan_zacmienia": 22.0, "gory_legenda_burza": 73.0, "las_legenda_zoladz": 20.0,
         "pustynia_legenda_faraon": 24.0, "unique_arcykot": 46.0, "unique_szef": 30.0}
ZACZEPY = {}                                    # id → {zaczep: (punkt przed obrotem, kąty zaczepu już w układzie broni albo None)}
PROMIENIE = {}                                  # id → {część krążąca: nowy promień orbity}
POMIAR = os.path.join(J.WYNIK, "pomiar_mag.json")
Z = np.array([0, 0, 1.0])


# =========================================================================== kształty dodatkowe
def elips(r, segm=10, pas=7, kolor="FFFFFF"):
    """Ciosana elipsoida o półosiach r wokół (0, 0, 0)."""
    V, F, K = obrot([(np.sin(a), -np.cos(a)) for a in np.linspace(0.16, np.pi - 0.16, pas)], kolor, segm=segm)
    return V * np.broadcast_to(np.asarray(r, float), (3,)), F, K


def w_miejscu(czesc, M=None, t=(0, 0, 0)):
    V, F, K = czesc
    V = np.asarray(V, float)
    return (V @ np.asarray(M, float).T if M is not None else V) + np.asarray(t, float), F, K


def barwij(czesc, paleta, sw=(-0.45, 0.62, 0.62), g=0.50, d=-0.42):
    """Trzy tony od kierunku ściany (jasny od góry i lica, ciemny od spodu). paleta: (jasny, środek, ciemny) albo słownik
    kolor roboczy → trójka; czworokąt dostaje jeden ton."""
    V, F, K = czesc
    V, F, K = np.asarray(V, float), np.asarray(F, int), list(K)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if np.einsum("ij,ij->i", V[F[:, 0]] - V.mean(0), n).sum() < 0:
        n = -n
    i = 0
    while i < len(F):
        para = i + 1 < len(F) and F[i][0] == F[i + 1][0] and F[i][2] == F[i + 1][1]
        ile = 2 if para else 1
        p = paleta.get(K[i]) if isinstance(paleta, dict) else paleta
        if p:
            nn = n[i:i + ile].sum(0)
            if np.linalg.norm(nn) > 1e-12:
                k = tony(*p, sw=sw, g=g, d=d)(_norm(nn))
                K[i:i + ile] = [k] * ile
        i += ile
    return V, F, K


def traf(czesc, O, d):
    """Pierwsze trafienie promienia z O w kierunku d w siatkę: (punkt, normalna na zewnątrz)."""
    V, F = np.asarray(czesc[0], float), np.asarray(czesc[1], int)
    O, d = np.asarray(O, float), _norm(d)
    a, e1, e2 = V[F[:, 0]], V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
    h = np.cross(d, e2)
    w = np.einsum("ij,ij->i", e1, h)
    w = np.where(np.abs(w) < 1e-12, 1e-12, w)
    s = O - a
    u = np.einsum("ij,ij->i", s, h) / w
    q = np.cross(s, e1)
    v = q @ d / w
    t = np.einsum("ij,ij->i", e2, q) / w
    ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6)
    if not ok.any():
        raise ValueError("promień mija bryłę: %s %s" % (O, d))
    f = np.nonzero(ok)[0][np.argmin(t[ok])]
    n = _norm(np.cross(e1[f], e2[f]))
    return O + d * t[f], (n if n @ d < 0 else -n)


def tasma(czesc, pkt, kier, szer, kolor, nad=0.018, pod=0.03):
    """Taśma narysowana na bryle: punkty rzucone na powierzchnię wzdłuż −kier (rysa, usta, żyłka, błysk)."""
    kier = _norm(kier)
    T = [traf(czesc, np.asarray(p, float) + kier * 4, -kier) for p in pkt]
    N = np.array([n for _p, n in T])
    if len(N) > 2:                                                      # łagodniejsze przejście przez krawędzie
        N = np.array([_norm(N[max(i - 1, 0)] + 2 * N[i] + N[min(i + 1, len(N) - 1)]) for i in range(len(N))])
    return wstega([p for p, _n in T], szer, N, kolor, nad, pod)


def naklej(czesc, p, kier, zanurz=0.0):
    """(M, t) dla płaskiego znaku (oś Z = normalna, +Y = góra) przyłożonego do bryły w punkcie p widzianym z `kier`."""
    kier = _norm(kier)
    q, n = traf(czesc, np.asarray(p, float) + kier * 4, -kier)
    n = _norm(n + kier * 0.6)
    return ustaw(np.array([0, 1.0, 0]) - n * n[1], n), q - n * zanurz


def ccw(O):
    """Obrys przeciwnie do zegara (wymaga tego `plyta`)."""
    O = np.asarray(O, float)
    return O if sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(len(O))) > 0 else O[::-1]


def lisc_debu(dl, szer, kolory, grub=0.06, wygiecie=0.12):
    """Liść dębu wzdłuż +Y: klapy z szerokości falującej wzdłuż nerwu, dwie jasności po bokach nerwu."""
    ringi = []
    for t, w in ((0.0, 0.14), (0.12, 0.18), (0.18, 0.62), (0.29, 0.72), (0.34, 0.38), (0.42, 0.92), (0.57, 1.0), (0.62, 0.50), (0.70, 0.78), (0.82, 0.74), (0.86, 0.42), (0.95, 0.36), (1.0, 0.10)):
        z, x, g = wygiecie * dl * t * t, szer / 2 * w, grub * (0.45 + 0.55 * w)
        dy = -0.05 * dl * w                                              # klapy lekko w górę
        ringi.append([[-x, t * dl - dy, z - 0.02], [0, t * dl, z + g], [x, t * dl - dy, z - 0.02], [0, t * dl, z - g]])
    return loft(ringi, lambda i, j: kolory[0] if j in (0, 3) else kolory[1])


def rysy(m, kij, linie, kolor, R, nad=0.010):
    """Ciemne rysy kory po obu szerokich stronach kija."""
    for pk, s in linie:
        for bok in (1, -1):
            m.dodaj(tasma(kij, [(x, y, 0) for x, y in pk], Z * bok, [0.006] + [s] * (len(pk) - 2) + [0.006], kolor, nad), kat=20, M=R)


def na_orbicie(srodek, promien, kat, wys=0.0, M=None):
    """Położenie części krążącej jak w dzisiejszych plikach: kąt liczony od +Z zaczepu w stronę −X."""
    a = math.radians(-kat)
    p = np.array([promien * math.sin(a), wys, promien * math.cos(a)])
    return np.asarray(srodek, float) + (p if M is None else np.asarray(M) @ p)


# =========================================================================== KOSTUR PRADAWNEJ ROPUCHY
@bron("legenda_arcydruid")
def kostur_ropuchy():
    """Ikona: powyginany ciemny kij rozchodzi się w korzenie, które obejmują zieloną kulę; na kuli siedzi wielka
    ochrowa ropucha, łapa z palcami leży na kuli, udo z boku, szeroki pysk i wypukłe oczy. Przód ropuchy = −X
    (od głowy kota), więc z obu kamer widać ją w trzech czwartych, jak na ikonie."""
    m = Model("legenda_arcydruid")
    m.neon.update({"Swiec_Kula": "5DE08B", "Orbita_1": "E8FF7E", "Orbita_2": "E8FF7E", "Orbita_3": "E8FF7E"})
    R = obrot_y(OBROT[m.id])
    DR, RYSA = ("8A6650", "644639", "3F2B29"), "33211F"
    P = [(0.05, -1.01, 0), (0.02, -0.88, 0), (-0.05, -0.66, 0), (0.04, -0.38, 0), (0, -0.12, 0), (0, 0.12, 0), (0.02, 0.32, 0), (0.10, 0.52, 0), (0.07, 0.72, 0), (-0.04, 0.88, 0), (-0.07, 1.04, 0)]
    kij = barwij(rura(P, (0.09, 0.125, 0.14, 0.15, 0.142, 0.14, 0.155, 0.175, 0.18, 0.21, 0.25), "x", boki=9, os=Z), DR)
    m.dodaj(kij, kat=26, M=R)
    rysy(m, kij, [([(0.03, -0.90), (-0.02, -0.70), (0.03, -0.45)], 0.022), ([(-0.03, 0.34), (0.05, 0.55), (0.0, 0.78), (-0.10, 0.95)], 0.024), ([(0.12, 0.42), (0.15, 0.60), (0.10, 0.80)], 0.020)], RYSA, R)
    C, rk = np.array([-0.17, 1.41, 0]), 0.36
    kula = w_miejscu(elips(rk, 12, 8, "5DE08B"), t=C)
    m.dodaj(kula, "Swiec_Kula", kat=60, M=R)
    for bok in (1, -1):                                                 # odblask i ciemny zawijas w kuli
        m.dodaj(tasma(kula, [(-0.37, 1.55, 0), (-0.41, 1.45, 0), (-0.39, 1.33, 0)], Z * bok, (0.012, 0.050, 0.012), "E9FFEF", 0.012), kat=30, M=R)
        m.dodaj(tasma(kula, [(-0.31, 1.24, 0), (-0.18, 1.19, 0), (-0.04, 1.25, 0), (0.02, 1.37, 0)], Z * bok, (0.010, 0.034, 0.034, 0.010), "2FA866", 0.012), kat=30, M=R)
    # korzenie obejmujące kulę
    for pk, r in (([(-0.03, 0.86, 0), (-0.27, 0.91, 0), (-0.50, 1.04, 0), (-0.62, 1.23, 0), (-0.60, 1.42, 0)], (0.18, 0.155, 0.115, 0.075, 0.02)),
                  ([(0.0, 0.86, 0.05), (-0.10, 0.95, 0.27), (-0.18, 1.09, 0.40), (-0.27, 1.27, 0.42)], (0.17, 0.135, 0.09, 0.02)),
                  ([(0.0, 0.86, -0.05), (-0.10, 0.95, -0.27), (-0.18, 1.09, -0.40), (-0.27, 1.27, -0.42)], (0.17, 0.135, 0.09, 0.02)),
                  ([(0.0, 0.84, 0), (0.22, 0.95, 0), (0.40, 1.12, 0), (0.46, 1.32, 0)], (0.18, 0.17, 0.14, 0.09))):
        m.dodaj(barwij(rura(pk, r, "x", boki=7), DR), kat=35, M=R)
    # ropucha
    O, OB, RY = ("E8AF4C", "C08230", "875420"), ("F7D896", "E3B45F", "B07A36"), "6A4220"
    T = [(0.47, 1.34, 0.12), (0.45, 1.56, 0.30), (0.32, 1.80, 0.42), (0.10, 1.99, 0.44), (-0.14, 2.08, 0.46), (-0.38, 2.09, 0.41), (-0.55, 2.05, 0.27), (-0.62, 2.02, 0.10)]
    cialo = rura([(x, y, 0) for x, y, _ in T], [r for *_, r in T], lambda i, j: "b" if j in (3, 4, 5, 6) else "g", boki=10, os=Z, plaska=0.74)
    V = np.asarray(cialo[0])
    dol = lambda f: V[f].mean(0)                                                                                     # noqa: E731
    cialo = (cialo[0], cialo[1], ["b" if (dol(f)[1] < np.interp(-dol(f)[0], [-t[0] for t in T], [t[1] for t in T]) - 0.13 and dol(f)[0] < 0.05) else "g" for f in cialo[1]])
    cialo = barwij(cialo, {"g": O, "b": OB})
    m.dodaj(cialo, kat=24, M=R)
    for s in (1, -1):
        L = np.diag([1.0, 1.0, s])
        cz = lambda c, kat=30, M=R @ L: m.dodaj(c, kat=kat, M=M)                                                      # noqa: E731,B023
        m.dodaj(tasma(cialo, [(-0.55, 2.0, 0), (-0.42, 1.965, 0), (-0.26, 1.955, 0), (-0.11, 1.98, 0), (-0.02, 2.06, 0)], Z * s, (0.020, 0.024, 0.024, 0.022, 0.006), RY, 0.014), kat=30, M=R)   # szeroki pysk
        m.dodaj(tasma(cialo, [(-1.0, 2.0, s * z) for z in (-0.02, 0.10, 0.20)], (-1, 0, 0), 0.020, RY, 0.014), kat=30, M=R)
        # oko: guz z powieką, jasna gałka, pozioma źrenica
        cz(barwij(w_miejscu(elips((0.17, 0.165, 0.15), 8, 6), t=(-0.25, 2.34, 0.25)), O))
        cz(w_miejscu(elips((0.115, 0.10, 0.06), 8, 4, "FFE27A"), t=(-0.28, 2.34, 0.365)), 50)
        cz(w_miejscu(elips((0.080, 0.054, 0.035), 6, 4, "2B1A14"), t=(-0.29, 2.335, 0.405)), 50)
        # łapa na kuli z trzema palcami
        cz(barwij(rura([(-0.02, 1.90, 0.34), (-0.08, 1.70, 0.47), (-0.21, 1.58, 0.44), (-0.29, 1.52, 0.35)], (0.15, 0.125, 0.10, 0.085), "x", boki=7), O))
        for d in ((-0.95, 0.10, 0.48), (-0.72, -0.22, 0.80), (-0.25, -0.30, 1.0)):
            k = C + _norm(d) * (rk + 0.030)
            cz(barwij(rura([(-0.28, 1.53, 0.36), (np.array([-0.28, 1.53, 0.36]) + k) / 2 + _norm(d) * 0.05, k, k + (0, -0.05, 0)], (0.055, 0.050, 0.052, 0.072), "x", boki=4), O), 40)
        # udo i stopa na gałęzi
        cz(barwij(w_miejscu(elips((0.20, 0.27, 0.15), 8, 6), M=[[0.85, 0.53, 0], [-0.53, 0.85, 0], [0, 0, 1.0]], t=(0.33, 1.53, 0.36)), O))
        cz(barwij(rura([(0.44, 1.38, 0.38), (0.38, 1.20, 0.42), (0.24, 1.10, 0.38)], (0.115, 0.085, 0.075), "x", boki=6), O))
        for k in ((0.05, 1.05, 0.40), (0.10, 0.96, 0.33)):
            cz(barwij(rura([(0.27, 1.12, 0.38), k, (k[0] - 0.03, k[1] - 0.05, k[2])], (0.058, 0.054, 0.066), "x", boki=4), O), 40)
        for x, y, q in ((0.24, 1.92, 0.040), (0.10, 2.06, 0.034), (0.36, 1.76, 0.032)):                               # brodawki
            M, t = naklej(cialo, (x, y - 0.02, 0), (0.15, 0.35, s))
            m.dodaj(soczewka([(q * np.cos(a), q * np.sin(a)) for a in np.arange(6) * np.pi / 3], 0.020, RY, h2=0.03), kat=10, M=R @ M, t=R @ t)
    os_ = np.array([-0.14, 1.45, 0])
    for n, k, h in ((1, 10, 0.10), (2, 130, -0.12), (3, 250, 0.22)):
        m.dodaj(elips(0.062, 7, 5, "E8FF7E"), "Orbita_%d" % n, kat=60, t=na_orbicie(R @ os_, 0.66, k, h))
    PROMIENIE[m.id] = {"Orbita_%d" % n: 0.66 for n in (1, 2, 3)}
    ZACZEPY[m.id] = {"Efekt_Orbita": (os_, None), "Efekt_Iskry": (C, None), "Efekt_Smuga0": ((-0.04, 0.85, 0), None), "Efekt_Smuga1": ((-0.16, 2.44, 0), None)}
    return m


# =========================================================================== BERŁO ZAĆMIENIA
@bron("legenda_kaplan_zacmienia")
def berlo_zacmienia():
    """Ikona: czarna tarcza zaćmienia w żółto-pomarańczowym wieńcu płomieni, mosiężny półksiężyc z kolcami trzyma ją od
    dołu, fioletowe drzewce, na dole pierścień i mosiężny grot. Tarcza jest kulą (okrągła z każdej kamery), płomienie mają
    pomarańczowy obrys i świecący środek, grubszy od obrysu."""
    m = Model("legenda_kaplan_zacmienia")
    m.neon["Swiec_Korona"] = "FFC23A"
    R = obrot_y(OBROT[m.id])
    MO, FI = ("F3BE6A", "C98640", "87502F"), ("7F6098", "573D70", "38264C")
    cz = lambda c, kat=24, **k: m.dodaj(c, kat=kat, M=R, **k)                                                        # noqa: E731
    cz(barwij(obrot([(0.108, -0.66), (0.108, 0.0), (0.112, 0.58)], "x", segm=8), FI), 12)
    for prof in ([(0.12, -0.64), (0.175, -0.61), (0.175, -0.53), (0.12, -0.50)], [(0.02, -1.08), (0.145, -0.85), (0.140, -0.80), (0.115, -0.76), (0.115, -0.60)],
                 [(0.12, 0.44), (0.185, 0.475), (0.185, 0.565), (0.13, 0.60)], [(0.125, 0.56), (0.145, 0.74), (0.20, 0.90)], [(0.19, 0.85), (0.265, 0.89), (0.27, 0.98), (0.19, 1.05)]):
        cz(barwij(obrot(prof, "x", segm=9), MO))
    C = np.array([-0.07, 1.66, 0])
    fi = np.radians(np.linspace(0, 74, 7))
    for s in (1, -1):                                                   # półksiężyc w płaszczyźnie tarczy i kolce z obu lic
        cz(barwij(rura([C + (s * 0.63 * np.sin(a), -0.63 * np.cos(a), 0) for a in fi], (0.135, 0.13, 0.12, 0.10, 0.075, 0.045, 0.01), "x", boki=7, os=Z), MO), 35)
        cz(barwij(rura([(-0.02, 0.98, s * 0.08), (-0.03, 1.03, s * 0.28), (-0.05, 1.17, s * 0.42), (-0.07, 1.33, s * 0.46)], (0.125, 0.115, 0.080, 0.010), "x", boki=6), MO), 35)
    cz(barwij(w_miejscu(elips(0.455, 14, 9), t=C), ("261722", "1A0F17", "0F080D"), g=0.86, d=-0.2), 14)
    k = np.linspace(0, 2 * np.pi, 26, endpoint=False)
    cz(petla([C + (0.525 * np.cos(q), 0.525 * np.sin(q), 0) for q in k], 0.105, ("FFC23A",), 6, C), 50, siatka="Swiec_Korona")
    # języki ognia: kąt podstawy, długość, zawinięcie
    J_ = [(-28, 0.26, 0.30), (0, 0.40, 0.42), (28, 0.30, 0.36), (55, 0.58, 0.46), (84, 0.40, 0.40), (112, 0.66, 0.46), (141, 0.44, 0.40), (168, 0.60, 0.46), (196, 0.36, 0.36), (217, 0.34, 0.30)]
    for kt, dl, zw in J_:
        for siatka, d2, rr in ((None, 1.0, ((0.058, 0.056, 0.042, 0.024, 0.003), 3.0)), ("Swiec_Korona", 0.62, ((0.098, 0.088, 0.054, 0.004), 1.15))):
            t = np.linspace(0, 1, len(rr[0]))
            a = np.radians(kt) + zw * (np.sin(t * 2.9) * 0.80 - 0.10 * t) * dl / 0.42
            ra = 0.555 + dl * d2 * t
            if ra[-1] * np.cos(a[-1]) > 0.86:
                ra = 0.555 + (ra - 0.555) * 0.8
            pk = [C + (q * np.cos(b), q * np.sin(b), 0) for q, b in zip(ra, a)]
            c = rura(pk, rr[0], "FFC23A" if siatka else "F07A1E", boki=6, os=Z, plaska=rr[1])
            cz(c if siatka else barwij(c, ("FF8A1E", "F26C14", "D24A12")), 30, siatka=siatka)
    ZACZEPY[m.id] = {"Efekt_Orbita": (C, None), "Efekt_Iskry": (C, None), "Efekt_Smuga0": ((-0.03, 1.0, 0), None), "Efekt_Smuga1": ((-0.10, 2.60, 0), None)}
    return m


# =========================================================================== BERŁO-PIORUNOCHRON
@bron("gory_legenda_burza")
def berlo_piorunochron():
    """Ikona: fioletowe drzewce oplecione złotym drutem, złota lira, na niej pękata granatowofioletowa chmura, z której
    wystają dwa ostrza-pioruny, a z przodu wielka złota błyskawica zwisa w prześwit liry."""
    m = Model("gory_legenda_burza")
    m.neon["Swiec_Pioruny"] = "FFDC3C"
    R = obrot_y(OBROT[m.id])
    ZL, FI, CH, OB = ("FFD978", "E5A238", "A8692A"), ("7656BE", "4B3089", "311E60"), ("8580E2", "544FB6", "343080"), "B4661C"
    cz = lambda c, kat=24, **k: m.dodaj(c, kat=kat, M=R, **k)                                                        # noqa: E731
    cz(barwij(obrot([(0.060, -0.85), (0.090, -0.81), (0.112, -0.2), (0.112, 0.86)], "x", segm=8), FI), 12)
    for y0, y1, k0, ob in ((-0.68, -0.27, 0.4, 1.1), (0.28, 0.82, 1.2, 1.25)):                                       # drut nad i pod łapą
        t = np.linspace(0, 1, 13)
        q = k0 + 2 * np.pi * ob * t
        ro = 0.178 - 0.07 * (np.abs(2 * t - 1) ** 6)
        cz(barwij(rura(np.stack([ro * np.cos(q), y0 + (y1 - y0) * t, ro * np.sin(q)], 1), np.interp(t, [0, 0.08, 0.92, 1], [0.022, 0.050, 0.050, 0.022]), "x", boki=5), ZL), 50)
    cz(barwij(obrot([(0.13, 0.80), (0.20, 0.83), (0.205, 0.93), (0.15, 0.98)], "x", segm=9), ZL))
    for s in (1, -1):
        cz(barwij(rura([(0, 0.95, 0), (s * 0.20, 1.00, 0), (s * 0.41, 1.13, 0), (s * 0.52, 1.35, 0), (s * 0.50, 1.59, 0), (s * 0.40, 1.80, 0)], (0.155, 0.15, 0.14, 0.13, 0.12, 0.10), "x", boki=8, os=Z), ZL), 30)
    chmura = [(-0.52, 1.92, 0.0, 0.30), (-0.22, 2.12, 0.04, 0.34), (0.20, 2.10, -0.04, 0.35), (0.52, 1.88, 0.0, 0.29), (-0.74, 1.76, 0.03, 0.20), (0.74, 1.72, -0.03, 0.20),
              (0.0, 1.82, 0.0, 0.36), (0.30, 1.72, 0.06, 0.25), (-0.30, 1.74, -0.06, 0.25)]
    for x, y, z, r in chmura:
        cz(barwij(w_miejscu(elips((r, r * 0.94, r * 0.98), 9, 6), t=(x, y, z)), CH, g=0.62, d=-0.30), 28)
    # wielka błyskawica z obu lic: pomarańczowy obrys i świecący środek
    B = np.array([(0.06, 0.52), (-0.30, -0.08), (-0.06, -0.05), (-0.20, -0.56), (0.32, 0.11), (0.09, 0.10), (0.34, 0.52)])
    B = ccw(B)
    sr = B.mean(0)
    n = len(B)
    ZW = []                                                             # obrys odsunięty równolegle o 0,05
    for i in range(n):
        a, b = _norm(B[i] - B[i - 1]), _norm(B[(i + 1) % n] - B[i])
        na, nb = np.array([a[1], -a[0]]), np.array([b[1], -b[0]])
        w = _norm(na + nb)
        ZW.append(B[i] + w * min(0.055 / max(0.35, w @ na), 0.12))
    for bok in (1, -1):
        L = np.eye(3) if bok == 1 else np.diag([-1.0, 1.0, -1.0])
        t = np.array([0, 1.66, 0])
        c = w_miejscu(plyta(np.array(ZW) - (sr[0], 0), 0.075, 0.020, OB, OB, z0=0.350), L, t)
        cz(c, 12)
        cz(w_miejscu(plyta(B - (sr[0], 0), 0.060, 0.030, "FFDC3C", "FFDC3C", z0=0.405), L, t), 12, siatka="Swiec_Pioruny")
    for x, y, a, sk in ((-0.30, 2.28, 9, 1.0), (0.24, 2.30, -9, 0.9)):   # ostrza-pioruny nad chmurą
        S = np.array([(-0.075, 0.0), (0.075, 0.0), (0.085, 0.20), (0.035, 0.20), (0.055, 0.50), (-0.085, 0.16), (-0.035, 0.16)]) * sk
        a = math.radians(a)
        M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
        cz(w_miejscu(plyta(ccw(S), 0.075, 0.022, "FFDC3C", "FFDC3C"), M, (x, y + 0.06, 0)), 12, siatka="Swiec_Pioruny")
        cz(barwij(w_miejscu(obrot([(0.05, 0.0), (0.13, 0.04), (0.13, 0.13), (0.06, 0.18)], "x", segm=7), M, (x, y - 0.02, 0)), ZL))
    kr = lambda x, y, z=0.0: ((x, y, z), None)                                                                        # noqa: E731
    ZACZEPY[m.id] = {"Efekt_Orbita": kr(0, 1.92), "Efekt_Iskry": kr(0, 1.50), "Efekt_Luk0": kr(-0.38, 2.80), "Efekt_Luk1": kr(0.32, 2.74), "Efekt_Luk2": kr(-0.13, 1.18, 0.385),
                     "Efekt_Luk3": kr(0, 1.13, 0.05), "Efekt_Smuga0": kr(0, 0.90), "Efekt_Smuga1": kr(0, 2.80)}
    return m


# =========================================================================== BERŁO ZŁOTEGO ŻOŁĘDZIA
@bron("las_legenda_zoladz")
def berlo_zoledzia():
    """Ikona: powyginana gałąź z odrostem, dwa wielkie liście dębu obejmują świecący żołądź, brązowa czapeczka w kratkę
    z zakrzywionym ogonkiem. Żołądź stoi czubkiem w dół w widełkach gałęzi."""
    m = Model("las_legenda_zoladz")
    m.neon.update({"Swiec_Zoladz": "FFC63A", "Orbita_1": "FFE68A", "Orbita_2": "FFE68A", "Orbita_3": "FFE68A"})
    R = obrot_y(OBROT[m.id])
    DR, CZ, LI = ("A07A54", "74543A", "492F23"), ("DDAE58", "B48439", "7C5526"), ("9C9A36", "626A28")
    cz = lambda c, kat=28, **k: m.dodaj(c, kat=kat, M=R, **k)                                                        # noqa: E731
    P = [(0.03, -1.02, 0), (0.03, -0.88, 0), (0.0, -0.64, 0), (0.04, -0.38, 0), (0, -0.12, 0), (0, 0.12, 0), (-0.03, 0.36, 0), (0.02, 0.58, 0), (0.0, 0.80, 0), (-0.06, 1.0, 0)]
    kij = barwij(rura(P, (0.105, 0.140, 0.140, 0.15, 0.14, 0.14, 0.155, 0.165, 0.19, 0.20), "x", boki=9, os=Z), DR)
    cz(kij, 26)
    rysy(m, kij, [([(0.02, -0.90), (0.02, -0.70), (0.0, -0.45)], 0.022), ([(-0.05, 0.32), (0.05, 0.54), (-0.02, 0.76), (-0.07, 0.94)], 0.024), ([(0.10, 0.50), (0.09, 0.68), (0.11, 0.84)], 0.018)], "3A241C", R)
    for pk, r in (([(-0.02, 0.76, 0), (-0.27, 0.92, 0), (-0.50, 1.08, 0), (-0.58, 1.24, 0)], (0.16, 0.135, 0.10, 0.06)),
                  ([(0.02, 0.76, 0), (0.24, 0.90, 0), (0.42, 1.04, 0), (0.48, 1.14, 0)], (0.16, 0.13, 0.10, 0.06)),
                  ([(-0.02, 0.86, 0.06), (-0.05, 0.95, 0.24), (-0.06, 1.07, 0.32)], (0.14, 0.10, 0.03)), ([(-0.02, 0.86, -0.06), (-0.05, 0.95, -0.24), (-0.06, 1.07, -0.32)], (0.14, 0.10, 0.03))):
        cz(barwij(rura(pk, r, "x", boki=7, os=Z if pk[1][2] == 0 else None), DR), 35)
    cz(barwij(rura([(0.04, 0.50, 0), (0.24, 0.58, 0.02), (0.38, 0.72, 0.03)], (0.12, 0.09, 0.065), lambda i, j: "c" if i == 2 else "x", boki=7), {"x": DR, "c": ("D8AE78",) * 3}), 35)     # odrost ze ściętym końcem
    # żołądź
    C = np.array([-0.06, 1.42, 0])
    zol = w_miejscu(obrot([(0.02, -0.52), (0.12, -0.47), (0.31, -0.32), (0.44, -0.10), (0.485, 0.12), (0.47, 0.32), (0.38, 0.42)], "FFC63A", segm=14), t=C)
    cz(zol, 45, siatka="Swiec_Zoladz")
    for bok in (1, -1):                                                 # bursztynowy cień z prawej, jak na ikonie (błysk nie świeci i na neonie robił szary odłamek)
        cz(tasma(zol, [(0.25, 1.68, 0), (0.26, 1.54, 0), (0.24, 1.40, 0), (0.18, 1.27, 0), (0.09, 1.16, 0), (-0.02, 1.08, 0)], Z * bok, (0.020, 0.055, 0.066, 0.066, 0.055, 0.012), "EE9420", 0.026, 0.05), 30)
    czapka = w_miejscu(obrot([(0.44, 0.33), (0.535, 0.35), (0.545, 0.44), (0.47, 0.60), (0.32, 0.73), (0.12, 0.79)], "x", segm=14), t=C)
    cz(barwij(czapka, CZ), 14)
    cz(barwij(petla([C + (0.515 * np.cos(q), 0.360, 0.515 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 14, endpoint=False)], 0.050, ("x",), 5, C + (0, 0.360, 0)), ("C08E45", "8E6330", "5E3F20")), 40)
    for n in range(9):                                                  # kratka: ukośne rowki w obie strony
        for s in (1, -1):
            pk = []
            for h, a in ((0.46, 0.0), (0.60, 0.33), (0.72, 0.66)):
                q = 2 * np.pi * n / 9 + s * a
                pk.append(traf(czapka, C + (3 * np.cos(q), h, 3 * np.sin(q)), (-np.cos(q), 0, -np.sin(q))))
            cz(wstega([p for p, _ in pk], (0.018, 0.017, 0.010), [k for _, k in pk], "6A4520", 0.010, 0.025), 30)
    cz(barwij(rura([C + (0, 0.76, 0), C + (0.02, 0.89, 0), C + (0.10, 0.99, 0), C + (0.17, 1.01, 0)], (0.10, 0.085, 0.080, 0.085), lambda i, j: "c" if i == 3 else "x", boki=7, os=Z), {"x": CZ, "c": ("E9C68A",) * 3}), 35)
    # liście: jeden wysoki po stronie −X, drugi niżej po +X, trzeci mały pod żołędziem
    for p, kier, dl, sz in (((-0.50, 1.02, 0.0), (-0.44, 1.0, 0.0), 1.12, 0.76), ((0.28, 0.92, 0.0), (0.25, 0.92, 0.0), 0.74, 0.58), ((-0.36, 0.96, 0.02), (-1.0, 0.10, 0.0), 0.58, 0.46)):
        M = ustaw(kier, (0, 0, 1))
        cz(w_miejscu(lisc_debu(dl, sz, LI, 0.065, 0.0), M, p), 14)
        for bok in (1, -1):
            l = w_miejscu(lisc_debu(dl, sz, LI, 0.065, 0.0), M, p)                                                    # noqa: E741
            y = _norm(kier)
            cz(tasma(l, [np.asarray(p) + y * dl * u for u in (0.08, 0.45, 0.90)], Z * bok, (0.022, 0.020, 0.006), "D2CC74", 0.012), 30)
    for n, k, h in ((1, 10, 0.02), (2, 130, -0.06), (3, 250, 0.10)):
        m.dodaj(elips((0.055, 0.075, 0.055), 7, 5, "FFE68A"), "Orbita_%d" % n, kat=60, t=na_orbicie(R @ C, 0.60, k, h))
    PROMIENIE[m.id] = {"Orbita_%d" % n: 0.60 for n in (1, 2, 3)}
    ZACZEPY[m.id] = {"Efekt_Orbita": (C, None), "Efekt_Iskry": (C, None), "Efekt_Smuga0": ((-0.02, 0.80, 0), None), "Efekt_Smuga1": ((0.0, 2.36, 0), None)}
    return m


# =========================================================================== BERŁO KOCIEGO FARAONA
@bron("pustynia_legenda_faraon")
def berlo_faraona():
    """Ikona: ciosana złota głowa kota z maski faraona na tle wielkiej tarczy słońca, brązowe migdałowe oczy, nos i pysk,
    uszy z ciemnym wnętrzem; złote pierścienie, miedziane drzewce, złota stopka. Twarz jest po obu stronach tarczy, żeby
    widać ją było i w spoczynku, i w walce."""
    m = Model("pustynia_legenda_faraon")
    m.neon["Swiec_Slonce"] = "FFD54A"
    R = obrot_y(OBROT[m.id])
    ZL, MI, BR = ("FFE07A", "E39F22", "9E5F17"), ("E3A184", "BE7C60", "8A5141"), "5E2F14"
    cz = lambda c, kat=24, **k: m.dodaj(c, kat=kat, M=R, **k)                                                        # noqa: E731
    cz(barwij(obrot([(0.085, -0.56), (0.125, -0.1), (0.13, 0.46)], "x", segm=8), MI), 12)
    for prof in ([(0.02, -0.80), (0.060, -0.77), (0.088, -0.70), (0.080, -0.63), (0.06, -0.58)], [(0.08, -0.60), (0.115, -0.57), (0.120, -0.50), (0.10, -0.46)], [(0.14, 0.38), (0.225, 0.415), (0.225, 0.52), (0.15, 0.555)],
                 [(0.16, 0.52), (0.165, 0.70)], [(0.18, 0.66), (0.265, 0.70), (0.27, 0.80), (0.20, 0.84)], [(0.20, 0.82), (0.31, 0.87), (0.32, 0.96), (0.24, 1.02)]):
        cz(barwij(obrot(prof, "x", segm=10), ZL))
    C = np.array([-0.03, 1.50, 0])
    X = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]])                # oś toczenia Y → Z
    # tarcza słońca: świecące koło i pomarańczowy brzeg
    cz(w_miejscu(obrot([(0.70, -0.055), (0.775, -0.03), (0.775, 0.03), (0.70, 0.055)], "FFD54A", segm=24), X, C + (0, 0.05, 0)), 40, siatka="Swiec_Slonce")
    cz(petla([C + (0.80 * np.cos(q), 0.05 + 0.80 * np.sin(q), 0) for q in np.linspace(0, 2 * np.pi, 24, endpoint=False)], 0.052, ("F29A2A",), 5, C + (0, 0.05, 0)), 50)
    # głowa: ta sama maska po obu licach
    M_ = np.array([(0.0, -0.50), (0.17, -0.47), (0.36, -0.32), (0.49, -0.08), (0.47, 0.16), (0.33, 0.35), (0.13, 0.42), (-0.13, 0.42), (-0.33, 0.35), (-0.47, 0.16), (-0.49, -0.08), (-0.36, -0.32), (-0.17, -0.47)])
    ringi = [[(x * q, y * q - dy, z) for x, y in M_] for q, dy, z in ((0.40, 0.05, 0.445), (0.74, 0.03, 0.385), (0.94, 0.0, 0.25), (1.0, 0.0, 0.10))]
    ringi = ringi + [[(x, y, -z) for x, y, z in r] for r in ringi[::-1]]
    GL = ("F9CD55", "E6A528", "A8681C")                                 # spokojniejsze złoto niż na pierścieniach
    glowa = barwij(w_miejscu(loft(ringi, "x"), t=C), GL, g=0.66, d=-0.30)
    cz(glowa, 24)
    for bok in (1, -1):                                                 # pysk
        cz(barwij(w_miejscu(elips((0.185, 0.135, 0.10), 9, 6), t=C + (0, -0.235, bok * 0.42)), ("FFDF82", "F3BC45", "C07F24"), g=0.66, d=-0.30), 40)
    # ciemny kontur między głową a słońcem
    K = [(0.0, -0.53), (0.18, -0.52), (0.41, -0.40), (0.555, -0.06), (0.47, 0.28), (0.19, 0.46), (-0.19, 0.46), (-0.47, 0.28), (-0.555, -0.06), (-0.41, -0.40), (-0.18, -0.52)]
    cz(w_miejscu(plyta(ccw(K), 0.085, 0.02, "9A5A1E", "9A5A1E"), t=C), 12)
    for s in (1, -1):
        U = [(0.09, 0.35), (0.46, 0.14), (0.54, 0.80)]
        U = ccw([(s * x, y) for x, y in U])
        cz(w_miejscu(plyta(U, 0.150, 0.045, "F6C549", lambda j: "FFE58C", "C98A28"), t=C), 12)
        W_ = [(0.215, 0.370), (0.420, 0.255), (0.470, 0.620)]
        W_ = ccw([(s * x, y) for x, y in W_])
        for bok in (1, -1):
            cz(w_miejscu(plyta(W_, 0.022, 0.012, BR, BR, z0=bok * 0.150), t=C), 12)
    for bok in (1, -1):
        for s in (1, -1):
            M, t = naklej(glowa, C + (s * 0.225, 0.055, 0), (0, 0.0, bok), 0.0)
            a = math.radians(24) * s * bok
            O = [(-0.200, 0.0), (-0.09, -0.100), (0.07, -0.104), (0.200, 0.0), (0.07, 0.104), (-0.09, 0.100)]
            Q = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
            cz(w_miejscu(soczewka(O, 0.030, BR, h2=0.06), M @ Q, t), 10)
            cz(w_miejscu(soczewka([(x * 0.50, y * 0.46) for x, y in O], 0.026, "FFD968", z0=0.022, h2=0.03), M @ Q, t), 10)
        pysk = w_miejscu(elips((0.185, 0.135, 0.10), 9, 6), t=C + (0, -0.235, bok * 0.42))
        N, t = naklej(pysk, C + (0, -0.150, 0), (0, 0, bok))
        cz(w_miejscu(soczewka([(0.0, -0.070), (0.090, 0.040), (-0.090, 0.040)], 0.040, BR, h2=0.05), N, t), 10)
        for s in (1, -1):
            cz(tasma(pysk, [C + (0, -0.20, 0), C + (0.004 * s, -0.245, 0), C + (s * 0.070, -0.290, 0), C + (s * 0.140, -0.255, 0)], Z * bok, (0.018, 0.022, 0.022, 0.008), BR, 0.014), 30)
    ZACZEPY[m.id] = {"Efekt_Orbita": (C + (0, 0.05, 0), None), "Efekt_Iskry": (C + (0, 0.05, 0), None), "Efekt_Smuga0": ((0, 0.62, 0), None), "Efekt_Smuga1": ((-0.03, 2.40, 0), None)}
    return m


# =========================================================================== KOSTUR CZARNEJ DZIURY (Unique)
WZNIOS_GALAKTYKI = 15.0


@bron("unique_arcykot")
def kostur_czarnej_dziury():
    """Ikona: galaktyka spiralna z fioletowymi ramionami, w środku czarna kula w brzoskwiniowym blasku, pod nią drzewce
    splecione z dwóch fioletowych pędów. Galaktyka stoi licem do kamer i kręci się (Wir) między dwoma pędami, które
    trzymają czarną kulę od przodu i od tyłu; trzy planety krążą na zewnątrz ramion."""
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    m = Model("unique_arcykot")
    m.neon.update({"Swiec_Ramiona": "5B32D6", "Swiec_Pierscien": "FF9468", "Swiec_Gwiazdy": "FFE9A8"})
    R = obrot_y(OBROT[m.id])                                            # pędy: przód i tył galaktyki to ±Z tej ramki
    katy = (90.0 - WZNIOS_GALAKTYKI, OBROT[m.id], 0.0)
    G = np.array(macierz_obrotu(*katy), float)                          # galaktyka: oś Y = lico, ramiona w płaszczyźnie XZ
    C0 = np.array([-0.15, 1.76, 0])
    C = R @ C0
    FI, PE = ("8E5CC8", "58359A", "341F63"), ("C98AD6", "8451B4", "4B2C80")
    m.dodaj(barwij(rura([(-0.02, -1.04, 0), (0, -0.80, 0), (0, -0.35, 0), (0, 0.12, 0), (0, 0.42, 0), (0, 0.60, 0)], (0.065, 0.100, 0.130, 0.145, 0.155, 0.17), "x", boki=8, os=Z), FI), kat=20, M=R)
    # dwa pędy: oplatają drzewce, a u góry rozchodzą się przed i za galaktykę i zaciskają na czarnej kuli
    for s, pal in ((1, FI), (-1, PE)):
        t = np.linspace(0, 1, 9)
        q = np.pi / 2 * s + 2 * np.pi * 0.75 * (t - 1)
        pk = [(0.135 * np.cos(a), 0.02 + 0.56 * u, 0.135 * np.sin(a)) for a, u in zip(q, t)]
        pk = [p for p in pk if p[1] > 0.16] + [(0.0, 0.70, s * 0.24), (-0.03, 0.84, s * 0.38), (-0.08, 1.05, s * 0.46), (-0.12, 1.27, s * 0.43), (-0.14, 1.45, s * 0.30)]
        r = np.interp(np.linspace(0, 1, len(pk)), [0, 0.15, 0.55, 0.75, 0.92, 1], [0.03, 0.095, 0.115, 0.115, 0.08, 0.03])
        m.dodaj(barwij(rura(pk, r, "x", boki=7), pal), kat=40, M=R)
    # czarna kula, brzoskwiniowy pierścień i spokojny dysk pod ramionami (obrotowo symetryczny, więc nie musi się kręcić)
    m.dodaj(barwij(w_miejscu(elips(0.335, 14, 9), t=C), ("1E1230", "120A1E", "0A0612"), g=0.86, d=-0.2), kat=14)
    m.dodaj(obrot([(0.32, -0.060), (0.46, -0.058), (0.57, -0.050), (0.67, -0.022), (0.67, 0.022), (0.57, 0.050), (0.46, 0.058), (0.32, 0.060)],
                  lambda i, j: {0: "FFA48C", 1: "D58FE0", 2: "8C5CE0", 3: "6A45C8", 4: "8C5CE0", 5: "D58FE0", 6: "FFA48C"}.get(i, "D58FE0"), segm=24), kat=60, M=G, t=C)
    k = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    m.dodaj(petla([(0.415 * np.cos(q), 0, 0.415 * np.sin(q)) for q in k], 0.105, ("FF9468",), 5), "Swiec_Pierscien", kat=50, M=G, t=C)
    # ramiona: cztery grube sierpy, każdy zawinięty o ok. 200°
    for n in range(4):
        dl = 1.0 if n % 2 == 0 else 0.90
        t = np.linspace(0, 1, 11)
        tor_ = lambda t, d=0.0: (np.pi / 2 * n + np.radians(168) * dl * t, 0.46 + 0.53 * dl * t ** 1.15 + d)          # noqa: E731,B023
        a, ro = tor_(t)
        pk = np.stack([ro * np.cos(a), 0 * t, ro * np.sin(a)], 1)
        m.dodaj(rura(pk, np.interp(t, [0, 0.2, 0.5, 0.8, 1], [0.07, 0.140, 0.155, 0.095, 0.008]), "5B32D6", boki=6, os=(0, 1, 0), plaska=1.0), "Swiec_Ramiona", kat=50, M=G @ np.diag([1, 0.80, 1.0]), t=C)
        t = np.linspace(0.18, 0.72, 4)                                  # smuga gwiezdnego pyłu na grzbiecie ramienia, z obu lic
        a, ro = tor_(t, 0.012)
        gr = np.interp(t, [0, 0.2, 0.5, 0.8, 1], [0.07, 0.140, 0.155, 0.095, 0.008]) * 0.80
        for s in (1, -1):
            m.dodaj(wstega(np.stack([ro * np.cos(a), s * gr, ro * np.sin(a)], 1), (0.004, 0.024, 0.022, 0.004), (0, s, 0), "FFE9A8", 0.012, 0.03), "Swiec_Gwiazdy", kat=30, M=G, t=C)
    for ro, a, q in ((0.90, 34, 0.120), (0.88, 126, 0.095), (0.92, 210, 0.120), (0.88, 302, 0.095)):
        gw = [((q if i % 2 == 0 else q * 0.42) * np.cos(np.pi * i / 4), (q if i % 2 == 0 else q * 0.42) * np.sin(np.pi * i / 4)) for i in range(8)]
        p = np.array([ro * np.cos(np.radians(a)), 0, ro * np.sin(np.radians(a))])
        for s in (1, -1):
            X = np.array([[1.0, 0, 0], [0, 0, s], [0, 1.0, 0]])
            m.dodaj(w_miejscu(soczewka(gw, 0.040, "FFE9A8", h2=0.05), X, p + (0, s * 0.085, 0)), "Swiec_Gwiazdy", kat=8, M=G, t=C)
    # planety na zewnątrz ramion, w płaszczyźnie galaktyki
    PR = {"Orbita_1": (1.04, 35, 0.135), "Orbita_2": (1.04, 160, 0.110), "Orbita_3": (1.04, 275, 0.095)}
    BA = {"Orbita_1": ("FFC58E", "F08A5A", "B8543E"), "Orbita_2": ("A6F0F2", "4FC3D8", "2C7FA6"), "Orbita_3": ("FFB8DC", "EE78B4", "A8437E")}
    for n, (ro, kt, r) in PR.items():
        t = na_orbicie(C, ro, kt, 0.0, G)
        m.dodaj(barwij(elips(r, 8, 6), BA[n]), n, kat=30, t=t)
        if n == "Orbita_1":
            m.dodaj(petla([(0.200 * np.cos(q), 0.05 * np.cos(q), 0.200 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 14, endpoint=False)], 0.026, ("FFF0D2",), 4), n, kat=50, t=t, M=obrot_y(OBROT[m.id]) @ np.array(macierz_obrotu(28, 0, 14), float))
    PROMIENIE[m.id] = {n: v[0] for n, v in PR.items()}
    ZACZEPY[m.id] = {"Efekt_Orbita": (C0, katy), "Efekt_Iskry": (C0, katy), "Efekt_Smuga0": ((0, 0.70, 0), None), "Efekt_Smuga1": (C0 + (0, 0.95, 0), None)}
    return m


# =========================================================================== CHOCHLA MISTRZA (Unique)
WZNIOS_CZARKI = 10.0


@bron("unique_szef")
def chochla_mistrza():
    """Ikona: wielka złota chochla z grubym jasnym brzegiem, w niej świecąca złota zupa z zawijasem, złota szyjka z
    pierścieniem, miętowa kokarda z dwiema pętlami i wstążkami, brązowy trzonek. Czarka patrzy w połowę kąta między kamerą
    spoczynku a kamerą walki."""
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    m = Model("unique_szef")
    m.neon.update({"Swiec_Zupa": "FFC23C", "Swiec_Blik": "FFF6CC"})
    R = obrot_y(OBROT[m.id])
    katy = (90.0 - WZNIOS_CZARKI, OBROT[m.id], 0.0)
    G = np.array(macierz_obrotu(*katy), float)                          # czarka: oś Y = otwarcie
    ZL, WN, BR, MT = ("FFD774", "E89C26", "A9651A"), ("A85F1C", "8A4A16", "6A3610"), ("B9805F", "8E5C45", "613A30"), ("B9F7D6", "7FDDB2", "4CA98A")
    C0 = np.array([-0.06, 1.66, 0.10])
    C = R @ C0
    kij = barwij(obrot([(0.085, -0.96), (0.108, -0.92), (0.138, -0.15), (0.142, 0.72)], lambda i, j: "c" if i == -1 else "x", segm=8), {"x": BR, "c": ("D9A67E",) * 3})
    m.dodaj(kij, kat=12, M=R)
    # czarka
    prof = [(0.08, -0.60), (0.32, -0.545), (0.54, -0.40), (0.68, -0.20), (0.745, 0.03), (0.785, 0.06), (0.785, 0.165), (0.74, 0.20), (0.655, 0.175), (0.615, 0.03), (0.52, -0.10), (0.20, -0.16)]
    czarka = obrot(prof, lambda i, j: "k" if i in (4, 5, 6, 7) else "w" if i >= 8 else "z", segm=22)
    m.dodaj(barwij(w_miejscu(czarka, G, C), {"z": ZL, "k": ("FFE9A0", "FFCB4E", "CF8A24"), "w": WN}), kat=24)
    zupa = w_miejscu(obrot([(0.35, -0.08), (0.500, 0.00), (0.500, 0.055), (0.40, 0.095), (0.20, 0.125), (0.03, 0.13)], "FFC23C", segm=20), G, C)
    m.dodaj(zupa, "Swiec_Zupa", kat=40)
    m.dodaj(petla([C + G @ np.array([0.545 * np.cos(q), 0.0, 0.545 * np.sin(q)]) for q in np.linspace(0, 2 * np.pi, 22, endpoint=False)], 0.066, ("EE8418",), 5, C), kat=50)          # pomarańczowy brzeg zupy
    g = lambda x, z: C + G @ np.array([x, 0, z])                                                                    # noqa: E731
    for a0, a1, r0, r1, s in ((20, 215, 0.40, 0.13, 0.060), (200, 395, 0.40, 0.13, 0.060)):                          # zawijas z dwóch smug
        pk = [g(ro * np.cos(np.radians(a)), ro * np.sin(np.radians(a))) for a, ro in zip(np.linspace(a0, a1, 8), np.linspace(r0, r1, 8))]
        m.dodaj(tasma(zupa, pk, G[:, 1], (0.008, 0.045, s, s, s, 0.045, 0.030, 0.008), "FFF6CC", 0.016), "Swiec_Blik", kat=30)
    for a, q in ((75, 0.150), (250, 0.125)):                             # dwie gwiazdki blasku na brzegu, krążą z zupą
        gw = [((q if i % 2 == 0 else q * 0.36) * np.cos(np.pi * i / 4), (q if i % 2 == 0 else q * 0.36) * np.sin(np.pi * i / 4)) for i in range(8)]
        X = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]])
        m.dodaj(w_miejscu(soczewka(gw, 0.05, "FFF6CC", h2=0.05), X, (0.75 * np.cos(np.radians(a)), 0.235, 0.75 * np.sin(np.radians(a)))), "Swiec_Blik", kat=8, M=G, t=C)
    # szyjka i pierścień
    m.dodaj(barwij(rura([(0, 0.78, 0), (0, 0.92, -0.01), (-0.03, 1.06, -0.05), (-0.06, 1.24, -0.10)], (0.15, 0.17, 0.26, 0.38), "x", boki=10, os=Z), ZL), kat=30, M=R)
    m.dodaj(barwij(obrot([(0.16, 0.80), (0.235, 0.835), (0.24, 0.93), (0.17, 0.97)], "x", segm=10), ZL), kat=24, M=R)
    # kokarda: węzeł, dwie pękate pętle z ciemnym wnętrzem, dwie wstążki z wcięciem
    m.dodaj(barwij(w_miejscu(elips((0.215, 0.15, 0.215), 10, 6), t=(0, 0.69, 0)), MT), kat=30)
    PE = np.array([(0.10, -0.05), (0.32, -0.20), (0.60, -0.22), (0.74, -0.05), (0.72, 0.17), (0.54, 0.29), (0.30, 0.18), (0.10, 0.06)])
    WP = np.array([(0.30, -0.055), (0.55, -0.105), (0.63, -0.02), (0.61, 0.10), (0.51, 0.165), (0.32, 0.075)])
    for az, sk, dy in ((55.0, 1.1, 0.02), (-85.0, 1.1, 0.02)):           # azymut pętli w układzie broni
        M = obrot_y(az - 90.0)                                          # +X pętli → azymut
        t = (0, 0.69 + dy, 0)
        m.dodaj(barwij(w_miejscu(plyta(ccw(PE * sk), 0.135, 0.075, "x", "x", brzeg=0.05), M, t), MT, g=0.55), kat=42)
        for bok in (1, -1):
            m.dodaj(w_miejscu(plyta(ccw(WP * sk), 0.018, 0.012, "4CA98A", "5DBB99", z0=bok * 0.136), M, t), kat=12)
    WS = [(0.03, 0.03), (0.02, -0.10), (0.20, -0.34), (0.26, -0.62), (0.40, -0.50), (0.52, -0.58), (0.46, -0.28), (0.22, 0.02)]
    for az, sk in ((20.0, 0.95), (-55.0, 1.05)):
        m.dodaj(barwij(w_miejscu(plyta(ccw(np.array(WS) * sk), 0.045, 0.022, "x", "x"), obrot_y(az - 90.0), (0, 0.66, 0)), MT, g=0.55), kat=14)
    kr = lambda p: (p, None)                                                                                         # noqa: E731
    ZACZEPY[m.id] = {"Efekt_Orbita": (C0, katy), "Efekt_Iskry": kr(C0 + (0, 0.05, 0.16)), "Efekt_Smuga0": kr((0, 0.90, 0)), "Efekt_Smuga1": kr((0, 2.32, 0.08))}
    return m


# =========================================================================== zapis
def buduj(ids, wyj=None):
    """GLB + dzisiejszy _efekty.json z zaczepami i promieniami orbit przeniesionymi na nowy kształt (nazwy, lista efektów i
    reszta pól bez zmian)."""
    wyj = wyj or J.WYNIK
    os.makedirs(wyj, exist_ok=True)
    for i in ids:
        n = J.BRONIE[i]().zapisz(os.path.join(wyj, i + ".glb"))
        with open(os.path.join(J.GLADKIE, i + "_efekty.json"), encoding="utf-8") as f:
            e = json.load(f)
        if set(ZACZEPY[i]) != set(e["zaczepy"]) or set(n) - {i} != set(e["czesci"]):
            raise ValueError("%s: zaczepy albo części inne niż dziś" % i)
        for z, (p, rot) in ZACZEPY[i].items():
            e["zaczepy"][z]["pos"] = [round(float(v), 4) + 0.0 for v in obrot_y(OBROT[i]) @ np.array(p, float)]
            if rot:
                e["zaczepy"][z]["rot"] = [round(float(v), 2) for v in rot]
            if "(promień 0,4" in e["zaczepy"][z].get("opis", ""):
                e["zaczepy"][z]["opis"] = e["zaczepy"][z]["opis"].split("(promień")[0] + "(promień %s)" % ("%.2f" % PROMIENIE[i]["Orbita_1"]).replace(".", ",")
        for c, r in PROMIENIE.get(i, {}).items():
            e["czesci"][c]["promien"] = r
        with open(os.path.join(wyj, i + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(e, f, ensure_ascii=False, indent=1)
        print("%-28s %d trójkątów %s" % (i, sum(n.values()), n), flush=True)


# =========================================================================== części krążące: cały tor
def _czesci_glb(glb):
    from swiat.postacie import bronie_v3 as V3
    g, dane = V3.czytaj_glb(glb)
    for x in g["nodes"]:
        if "mesh" in x:
            for q in g["meshes"][x["mesh"]]["primitives"]:
                yield x["name"], np.array(V3._tablica(g, dane, q["attributes"]["POSITION"], 3), float), V3._indeksy(g, dane, q["indices"])


def tor(i, nowa, ile=16):
    """GLB z samymi częściami ruchomymi (Orbita, Wir) obróconymi o cały krąg wokół osi Y zaczepu Efekt_Orbita, tak jak
    robi to klient gry; None, gdy broń nie ma takich części."""
    from swiat.postacie import bronie_v3 as V3
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    glb = (J.nowa_glb if nowa else J.dzis_glb)(i)
    with open(os.path.join(J.WYNIK if nowa else J.GLADKIE, i + "_efekty.json"), encoding="utf-8") as f:
        e = json.load(f)
    ruch = {n for n, c in e["czesci"].items() if c.get("orbita") or c.get("wir")}
    if not ruch:
        return None
    o = e["zaczepy"]["Efekt_Orbita"]
    M, t = np.array(macierz_obrotu(*o["rot"]), float), np.array(o["pos"], float)
    Vs, Fs, off = [], [], 0
    for n, V, F in _czesci_glb(glb):
        if n in ruch:
            for k in range(ile):
                Vs.append((V - t) @ M @ obrot_y(360.0 * k / ile).T @ M.T + t)
                Fs.append(F + off)
                off += len(V)
    V, F = np.concatenate(Vs).astype("<f4"), np.concatenate(Fs).astype("<u4")
    d = bytearray(V.tobytes() + F.tobytes())
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "tor"}], "buffers": [{"byteLength": 0}],
         "meshes": [{"name": "tor", "primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(V), "type": "VEC3", "min": V.min(0).tolist(), "max": V.max(0).tolist()},
                       {"bufferView": 1, "componentType": 5125, "count": F.size, "type": "SCALAR"}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": V.nbytes}, {"buffer": 0, "byteOffset": V.nbytes, "byteLength": F.nbytes}]}
    p = os.path.join(J.TMP, "tory", "%s_%s.glb" % (i, "nowa" if nowa else "dzis"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    V3.zapisz_glb(p, g, d)
    return p


def wmapie(ids):
    """Bez klipów: punkty powierzchni (i torów części krążących) w policzonej mapie wolnego miejsca; najgorsze miejsca."""
    from scipy.ndimage import map_coordinates
    from swiat.postacie import bronie_v3_kontrola as K
    for i in ids:
        m = np.load(os.path.join(J.TMP, "mapa_%s.npz" % i))
        P = [np.concatenate([K._punkty(g, 20000)] + ([K._punkty(tr, 20000)] if tr else [])) for g, tr in ((J.dzis_glb(i), tor(i, False)), (J.nowa_glb(i), tor(i, True)))]
        opis = ["zasięg |x| %.2f |z| %.2f y %.2f…%.2f" % (*np.abs(P[1][:, [0, 2]]).max(0), P[1][:, 1].min(), P[1][:, 1].max())]
        for g in ("glowa", "tulow", "zbroja", "ziemia"):
            w = [map_coordinates(m[g], [(q[:, 0] - m["X"][0]) / 0.08, (q[:, 1] - m["Y"][0]) / 0.1, (q[:, 2] - m["Z"][0]) / 0.08], order=1, mode="nearest") for q in P]
            zn = -1 if g == "ziemia" else 1
            n = np.argmax(zn * w[1])
            opis.append("%s %.3f→%.3f @(%.2f %.2f %.2f)" % (g, zn * (zn * w[0]).max(), w[1][n], *(obrot_y(-OBROT[i]) @ P[1][n])))
        print("%-26s" % i, "  ".join(opis), flush=True)


# =========================================================================== przybliżone piksele i podgląd z kamery walki
def _rzut(kam, N):
    poz, cel, fov = np.array(kam[0], float), np.array(kam[1], float), math.radians(kam[2])
    d = _norm(poz - cel)
    prawo = _norm(np.cross(-d, (0, 1.0, 0)))
    gora, tg = np.cross(prawo, -d), math.tan(fov / 2)

    def f(P):
        q = P - poz
        g = -(q @ d)
        return (0.5 + q @ prawo / g / tg / 2) * N, (0.5 - q @ gora / g / tg / 2) * N, g
    return f, np.stack([prawo, gora, d])


def _klatki(rasa, w):
    """[(nazwa, funkcja ruch(X, kość), kamera)] dla klatek walki kostura."""
    S, p, _b, W0, kosc, Rb, tb, aktor, _n = J._scena(rasa, w)
    kl = {k.nazwa: k for k in aktor.klipy}
    wyn = []
    for nz, klip, f, kam in LK._ujecia_kostura():
        P = S.KM._fk(p, S.KM._poza_klatki(p, kl[klip], f))
        wyn.append((nz, lambda X, b, P=P: (X - np.array(W0[b][1], float)) @ np.array(W0[b][0], float) @ np.array(P[b][0], float).T + np.array(P[b][1], float), kam(None, None)))
    return wyn, kosc, Rb, tb


def _szybkie(arg):
    """Na GLB: piksele widocznej broni w 5 klatkach (kadr 420 px) i % zasłoniętej twarzy w spoczynku."""
    rasa, w, glby = arg
    from swiat.postacie import koty_ras_v3 as B, bronie_gladkie_tarcze as TT
    N = 210
    kl, kosc, Rb, tb = _klatki(rasa, w)
    siatki = B.siatki(rasa).values()
    cialo = [(s["kosc"], J._probki(s["V"], np.asarray(s["F"], int), 0.022)) for s in siatki]
    tw = [J._probki(s["V"], np.asarray(s["F"], int), 0.022) for s in siatki if s["nazwa"] == "Twarz"][0]
    pkt = [J._probki(*TT.trojkaty_glb(g), 0.018) @ Rb.T + tb for g in glby]
    wyn = [[] for _ in glby]
    for nz, ruch, kam in kl:
        rzut, _ = _rzut(kam, N)

        def bufor(P):
            x, y, g = rzut(P)
            i = np.clip(y.astype(int), 0, N - 1) * N + np.clip(x.astype(int), 0, N - 1)
            z = np.full(N * N, 1e9)
            np.minimum.at(z, i, g)
            return z
        zc = bufor(np.concatenate([ruch(P, b) for b, P in cialo]))
        zt = bufor(ruch(tw, "Head")) if nz == "spoczynek" else None
        for n, X in enumerate(pkt):
            zb = bufor(ruch(X, kosc))
            wyn[n].append(int(((zb < 1e8) & (zb < zc + 0.01)).sum() * 4))
            if zt is not None:
                twarz = (zt < 1e8) & (zt < zc + 0.01)
                osl = round(100.0 * float((twarz & (zb < zt)).sum()) / max(1, int(twarz.sum())), 1)
                wyn[n].append(osl)
    return [[x[0]] + x[2:] + [x[1]] for x in wyn]


def szybko(ids, ex):
    from swiat.postacie import bronie_ikony_v4_mag as Ja
    zad = [(r, J.wpis(i), [J.dzis_glb(i), J.nowa_glb(i)]) for i in ids for r in J.RASY]
    for (r, w, _g), (d, n) in zip(zad, ex.map(Ja._szybkie, zad)):
        print("%-26s %-12s spoczynek %5d→%5d (%+.0f%%)  atak %s→%s śr. %+.0f%%  twarz %.1f→%.1f%%" % (
            w["id"], r, d[0], n[0], 100 * (n[0] / d[0] - 1), d[1:5], n[1:5], 100 * (np.mean(n[1:5]) / np.mean(d[1:5]) - 1), d[5], n[5]), flush=True)


def podglad(ids, bok=400):
    """Sama broń bez Blendera: ikona | lico | kamera spoczynku | zamach | uderzenie | powrót → TMP/podglad_mag.png."""
    im = Image.new("RGB", (bok * 6, bok * len(ids)), "white")
    sw = _norm((-0.4, 0.7, 0.7))
    for wiersz, i in enumerate(ids):
        o = Image.open(os.path.join(REPO, J.wpis(i)["ikona"])).convert("RGBA")
        o.thumbnail((bok - 10, bok - 10), Image.LANCZOS)
        im.paste(o, ((bok - o.width) // 2, wiersz * bok + (bok - o.height) // 2), o)
        kl, kosc, Rb, tb = _klatki("czlowiek", J.wpis(i))
        ujecia = [(obrot_y(OBROT[i]).T, None)]
        for nz, ruch, kam in kl:
            if nz != "atak":
                _r, K = _rzut(kam, bok)
                t0 = ruch(tb[None], kosc)[0]
                ujecia.append((K @ (ruch(tb + Rb.T, kosc) - t0).T, nz))
        m = J.BRONIE[i]()
        czesci = [(m.neon.get(n), *m.zlozone(n)) for n in sorted(m.cz)]
        V = np.concatenate([c[1] for c in czesci])
        gl = V[V[:, 1] > 0.3]                                           # kadr na głowicę
        sr, sk = np.array([*(gl.min(0) + gl.max(0)) / 2]), bok * 0.94 / 2.75
        for kol, (R, nz) in enumerate(ujecia):
            a, zb = np.full((bok, bok, 3), 238.0), np.full((bok, bok), -1e9)
            for neon, V, N, F, kolory, nr in czesci:
                P, M = (V - sr) @ R.T * sk + (bok / 2, bok / 2, 0), N @ R.T
                pal = np.array([[int(k[q:q + 2], 16) for q in (0, 2, 4)] for k in kolory], float)
                T = P[F]
                pole = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
                for f in np.nonzero(pole > 1e-6)[0]:
                    A, B_, C_ = T[f]
                    x0, x1 = int(max(0, T[f, :, 0].min())), int(min(bok - 1, T[f, :, 0].max() + 1))
                    y0, y1 = int(max(0, T[f, :, 1].min())), int(min(bok - 1, T[f, :, 1].max() + 1))
                    if x1 < x0 or y1 < y0:
                        continue
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                    u = ((X - A[0]) * (C_[1] - A[1]) - (Y - A[1]) * (C_[0] - A[0])) / pole[f]
                    v = ((B_[0] - A[0]) * (Y - A[1]) - (B_[1] - A[1]) * (X - A[0])) / pole[f]
                    z = A[2] + u * (B_[2] - A[2]) + v * (C_[2] - A[2])
                    ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > zb[y0:y1 + 1, x0:x1 + 1])
                    n = M[F[f, 0]] + u[..., None] * (M[F[f, 1]] - M[F[f, 0]]) + v[..., None] * (M[F[f, 2]] - M[F[f, 0]])
                    s_ = 1.0 if neon else np.clip(0.66 + 0.40 * (n @ sw), 0.5, 1.05)[..., None]
                    zb[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]
                    a[y0:y1 + 1, x0:x1 + 1][ok] = (np.ones(X.shape + (1,)) * s_ * pal[nr[F[f, 0]]])[ok]
            im.paste(Image.fromarray(np.clip(a[::-1], 0, 255).astype(np.uint8)), ((kol + 1) * bok, wiersz * bok))
    p = os.path.join(J.TMP, "podglad_mag.png")
    im.save(p)
    print(p)


# =========================================================================== bramki, pomiar, plansza
def kontrola(ids, ex):
    """bronie_v3_kontrola dla dzisiejszej i nowej; część krążąca liczona na całym torze (16 położeń)."""
    from swiat.postacie import bronie_v3_kontrola as K
    x = K.mierz([(J.wpis(i), g) for i in ids for g in (J.dzis_glb(i), J.nowa_glb(i))], ex)
    tory = [(n, r, J.wpis(i), t) for n, (i, nowa) in enumerate((i, q) for i in ids for q in (False, True)) for t in (tor(i, nowa),) if t for r in J.RASY]
    for (n, r, _w, _t), y in zip(tory, ex.map(K._ciezkie, [(r, w, t, K.ZBROJA) for _n, r, w, t in tory])):
        q = x[n]["rasy"][r]
        for p in ("glowa", "tulow", "reszta", "zbroja"):
            q[p] = max(q[p], y[p])
        q["ziemia"] = min(q["ziemia"], y["ziemia"])
    wyn = {}
    for n, i in enumerate(ids):
        d, q = x[2 * n], x[2 * n + 1]
        for c in (d, q):
            c.update({p: (min if p == "ziemia" else max)(c["rasy"][r][p] for r in J.RASY) for p in K.POLA})
        zle = []
        for r in J.RASY:
            a, b = d["rasy"][r], q["rasy"][r]
            zle += ["%s/%s %.3f→%.3f" % (p, r, a[p], b[p]) for p in ("glowa", "tulow", "zbroja") if b[p] > a[p] + 0.03 + 1e-9]
            if b["ziemia"] < min(0.0, a["ziemia"]) - 1e-9:
                zle.append("ziemia/%s %.3f→%.3f" % (r, a["ziemia"], b["ziemia"]))
            if b["luz"] > max(K.LUZ_ZERO, a["luz"]):
                zle.append("luz/%s %.3f" % (r, b["luz"]))
        if not 1500 <= q["trojkaty"] <= 2600:
            zle.append("trójkąty %d" % q["trojkaty"])
        if q["otwarte"]:
            zle.append("otwarte krawędzie %d" % q["otwarte"])
        wyn[i] = {"dzis": d, "nowa": q, "niezdane": zle}
        print("%-26s %s  trójkąty %d→%d  otwarte %d→%d  reszta ciała %.2f→%.2f | %s" % (
            i, "  ".join("%s %.3f→%.3f" % (p, d[p], q[p]) for p in K.POLA), d["trojkaty"], q["trojkaty"], d["otwarte"], q["otwarte"],
            max(d["rasy"][r]["reszta"] for r in J.RASY), max(q["rasy"][r]["reszta"] for r in J.RASY), "; ".join(zle) or "OK"), flush=True)
    return wyn


def pomiar(ids, ex):
    """Bramki + piksele z masek Blendera z kamery walki (trzy rasy, spoczynek i cztery klatki ataku) → pomiar_mag.json."""
    from swiat.postacie import bronie_ikony_v4_mag as Ja
    c = json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}
    k = kontrola(ids, ex)
    twarz = {i: [[d[5], n[5]] for d, n in ex.map(Ja._szybkie, [(r, J.wpis(i), [J.dzis_glb(i), J.nowa_glb(i)]) for r in J.RASY])] for i in ids}
    uj = LK._ujecia_kostura()
    maski = {i: {w: J.maska_glb(g, os.path.join(J.TMP, "maski", w, i + ".glb")) for w, g in (("dzis", J.dzis_glb(i)), ("nowa", J.nowa_glb(i)))} for i in ids}
    px = {}
    for r in J.RASY:
        pl = LK.renderuj(r, [dict(klucz="m%s_%s" % (w, i), id=i, glb=maski[i][w], kot=J.wpis(i)["kot"], klasa="mag", ujecia=uj, maska=True) for i in ids for w in maski[i]], 420, 8)
        for i in ids:
            px[i, r] = {w: [J._magenta(pl["m%s_%s" % (w, i), u[0]]) for u in uj] for w in maski[i]}
    for i in ids:
        zle = list(k[i]["niezdane"])
        for n, r in enumerate(J.RASY):
            d, q = px[i, r]["dzis"], px[i, r]["nowa"]
            if np.mean(q[1:]) < 1.25 * np.mean(d[1:]):
                zle.append("atak/%s %+.0f%%" % (r, 100 * (np.mean(q[1:]) / np.mean(d[1:]) - 1)))
            if twarz[i][n][1] > twarz[i][n][0] + 1.0:
                zle.append("twarz/%s %.1f→%.1f%%" % (r, *twarz[i][n]))
        sr = lambda w, a, b: round(float(np.mean([px[i, r][w][a:b] for r in J.RASY])))                              # noqa: E731,B023
        c[i] = {"klatki": [u[0] for u in uj], "piksele_rasy": {r: px[i, r] for r in J.RASY}, "spoczynek": [sr("dzis", 0, 1), sr("nowa", 0, 1)], "atak": [sr("dzis", 1, 5), sr("nowa", 1, 5)],
                "twarz_zaslonieta_proc": {r: t for r, t in zip(J.RASY, twarz[i])}, "kontrola": {w: {q: v for q, v in k[i][w].items() if q != "rasy"} for w in ("dzis", "nowa")},
                "kontrola_rasy": {w: k[i][w]["rasy"] for w in ("dzis", "nowa")}, "niezdane": zle}
        print("%-26s spoczynek %d→%d  atak %d→%d (%+.0f%%)  twarz %s | %s" % (i, *c[i]["spoczynek"], *c[i]["atak"], 100 * (c[i]["atak"][1] / c[i]["atak"][0] - 1), twarz[i], "; ".join(zle) or "WARUNEK SPEŁNIONY"), flush=True)
    with open(POMIAR, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


def plansza(ids, rasa="czlowiek", S=380, probki=32, nazwa="mag.jpg"):
    """Układ kostur_proba.jpg: ikona | dziś spoczynek | NOWA spoczynek | dziś atak | NOWA atak (kamera walki) | telefon."""
    from PIL import ImageDraw
    uj = [u for u in LK._ujecia_kostura() if u[0] in ("spoczynek", "uderzenie", "zamach")]
    r = LK.renderuj(rasa, [dict(klucz=w + "_" + i, id=i, glb=g, kot=J.wpis(i)["kot"], klasa="mag", ujecia=uj) for i in ids for w, g in (("d", J.dzis_glb(i)), ("n", J.nowa_glb(i)))], 760, probki)
    c = json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}
    TEL = {"spoczynek": 116, "uderzenie": 128, "zamach": 128}
    im = Image.new("RGB", (5 * S + 2 * 140, 34 + (S + 30) * len(ids)), "white")
    d = ImageDraw.Draw(im)
    for x, n in enumerate(("ikona", "dziś: spoczynek", "NOWA: spoczynek", "dziś: atak, kamera walki", "NOWA: atak, kamera walki")):
        LK._podpis(d, (x * S + 8, 4), n, 21, (40, 20, 90))
    for x, n in enumerate(("telefon: dziś", "telefon: NOWA")):
        LK._podpis(d, (5 * S + 6 + 140 * x, 6), n, 18, (40, 20, 90))
    for y, i in enumerate(ids):
        g, m = 34 + y * (S + 30), c.get(i)
        op = "%s (%s)" % (J.wpis(i)["nazwa"], i)
        if m:
            op += "   piksele: spoczynek %d → %d, atak %d → %d (%+.0f%%)   %s" % (*m["spoczynek"], *m["atak"], 100 * (m["atak"][1] / m["atak"][0] - 1), "warunek spełniony" if not m["niezdane"] else "NIE: " + "; ".join(m["niezdane"])[:120])
        LK._podpis(d, (6, g), op)
        o = Image.open(os.path.join(REPO, J.wpis(i)["ikona"])).convert("RGBA")
        o = o.crop(o.getbbox())
        o.thumbnail((S - 16, S - 16), Image.LANCZOS)
        im.paste(o, ((S - o.width) // 2, g + 28 + (S - o.height) // 2), o)
        for x, k in enumerate((("d", "spoczynek"), ("n", "spoczynek"), ("d", "uderzenie"), ("n", "uderzenie"))):
            im.paste(Image.open(r[k[0] + "_" + i, k[1]]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), ((x + 1) * S, g + 28))
        for x, w in enumerate("dn"):
            yy = g + 28
            for q in ("spoczynek", "uderzenie", "zamach"):
                im.paste(Image.open(r[w + "_" + i, q]).convert("RGB").resize((TEL[q], TEL[q]), Image.LANCZOS), (5 * S + 6 + 140 * x, yy))
                yy += TEL[q] + 2
    im.save(os.path.join(J.WYNIK, nazwa), quality=90)
    print(os.path.join(J.WYNIK, nazwa), flush=True)


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    co = argv[0] if argv else "buduj"
    ids = [a for a in argv[1:] if not a.startswith("--")] or list(IDS)
    os.makedirs(J.TMP, exist_ok=True)
    if co in ("buduj", "wmapie", "podglad", "plansza"):
        {"buduj": buduj, "wmapie": wmapie, "podglad": podglad, "plansza": plansza}[co](ids)
    else:
        with R.Kolejka(), R._Pula() as ex:
            {"mapa": J.mapa, "szybko": szybko, "kontrola": kontrola, "gdzie": J.gdzie, "pomiar": pomiar}[co](ids, ex)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
