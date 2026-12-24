# -*- coding: utf-8 -*-
"""BRONIE V4 — sześć broni Wojownika od nowa według ikon (D-342), metodą pilota z bronie_ikony_v4.py.
Status: propozycja, nic w grze. Szabla Króla Topieli, Kamienny Młot Pancernika Ruin, Młot Strażnika Klepsydry,
Bijak-Dzwon, Kordelas Złotej Ryby, Miecz Gromu.

    python -B swiat/postacie/bronie_ikony_v4_wojownik.py buduj [id …]     # GLB i _efekty.json do wynik/bronie_v4/
    python -B swiat/postacie/bronie_ikony_v4_wojownik.py wmapie [id …]    # szybki test w mapie wolnego miejsca (sekundy)
    python -B swiat/postacie/bronie_ikony_v4_wojownik.py szybko [id …]    # przybliżone piksele bez Blendera
    python -B swiat/postacie/bronie_ikony_v4_wojownik.py pomiar [id …]    # bramki + piksele → pomiar_wojownik.json
    python -B swiat/postacie/bronie_ikony_v4_wojownik.py plansza [id …]   # wojownik.jpg

Mapy (`mapa`) liczy pilot, katalog tymczasowy: BRONIE_V4_TMP. Chwyt gry się nie zmienia; głowice i klingi są obrócone
wokół osi trzonka (OBROT), żeby lico z ikony było widać z kamery spoczynku i ataku. Zaczepy efektów przesuwa ZACZEPY.
"""
import json
import os
import shutil
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402
from swiat.postacie import bronie_ikony_v4 as J  # noqa: E402
from swiat.postacie.bronie_ikony_v4 import (Model, _norm, bron, bryla, loft, na_bryle, obrot, obrot_y, petla, rura,  # noqa: E402
                                            soczewka)

IDS = ("legenda_krol_topieli", "legenda_pancernik", "pustynia_legenda_klepsydra", "gory_legenda_pasterz", "unique_kapitan", "unique_smok")
OBROT = {"legenda_krol_topieli": -32.0, "legenda_pancernik": 45.0, "pustynia_legenda_klepsydra": 25.0, "gory_legenda_pasterz": 45.0,
         "unique_kapitan": -40.0, "unique_smok": -34.0}
KLEPSYDRA = (1.32, 0.90)                                                  # wysokość środka głowicy i skala
ZACZEPY = {}                                                              # id → {zaczep: (punkt przed obrotem, rot albo None)}


# =========================================================================== kształty dodatkowe
def _uszy(P):
    """Triangulacja prostego wielokąta (przeciwnie do zegara) metodą obcinania uszu."""
    P, nr, F = np.asarray(P, float), list(range(len(P))), []
    pole = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])                               # noqa: E731
    while len(nr) > 3:
        naj = None
        for k in range(len(nr)):
            a, b, c = nr[k - 1], nr[k], nr[(k + 1) % len(nr)]
            s = pole(P[a], P[b], P[c])
            if s <= 1e-10 or any(min(pole(P[a], P[b], P[q]), pole(P[b], P[c], P[q]), pole(P[c], P[a], P[q])) >= -1e-10 for q in nr if q not in (a, b, c)):
                continue
            boki = [np.linalg.norm(P[x] - P[y]) for x, y in ((a, b), (b, c), (c, a))]
            j = s / max(boki) ** 2                                       # najpierw uszy najmniej szpilkowate
            if naj is None or j > naj[0]:
                naj = (j, k, (a, b, c))
        if naj is None:
            naj = (0, 0, (nr[-1], nr[0], nr[1]))
        F.append(naj[2])
        nr.pop(naj[1])
    return F + [tuple(nr)]


def plyta(obrys, grub, faza, lico, skos, bok=None, brzeg=None, z0=0.0):
    """Ciosana płyta z obrysu XY (może być wklęsły): lico w z0 ± grub, ścięte brzegi do z0 ± brzeg.
    faza, brzeg: liczba albo lista na wierzchołek; skos, bok: kolor albo funkcja(nr boku) → RRGGBB."""
    O = np.asarray(obrys, float)
    n = len(O)
    if sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(n)) < 0:
        raise ValueError("obrys ma iść przeciwnie do zegara")
    fz = np.broadcast_to(np.asarray(faza, float), (n,))
    br = np.broadcast_to(np.asarray(grub * 0.5 if brzeg is None else brzeg, float), (n,))
    I = np.zeros_like(O)
    for i in range(n):
        a, b = _norm(O[i] - O[i - 1]), _norm(O[(i + 1) % n] - O[i])
        na, nb = np.array([-a[1], a[0]]), np.array([-b[1], b[0]])
        m = _norm(na + nb)
        I[i] = O[i] + m * fz[i] / max(0.45, m @ na)
    ring = lambda Q, z: [[x, y, w] for (x, y), w in zip(Q, np.broadcast_to(z, (n,)))]                                  # noqa: E731
    V = np.array(ring(I, z0 - grub) + ring(O, z0 - br) + ring(O, z0 + br) + ring(I, z0 + grub))
    sk = skos if callable(skos) else (lambda j: skos)
    bk = (bok if callable(bok) else (lambda j: bok)) if bok is not None else sk
    F, K = [], []
    for w, barwa in ((0, sk), (1, bk), (2, sk)):
        for j in range(n):
            a, b = w * n + j, w * n + (j + 1) % n
            F += [[a, b, b + n], [a, b + n, a + n]]
            K += [barwa(j)] * 2
    for a, b, c in _uszy(I):
        F += [[c, b, a], [a + 3 * n, b + 3 * n, c + 3 * n]]
        K += [lico] * 2
    return V, F, K


def wstega(punkty, szer, normalne, kolor, nad=0.02, pod=0.03, ostre=False):
    """Taśma po powierzchni (błyskawica, pęknięcie, runa, szarfa): szer to połowa szerokości, `nad`/`pod` wzdłuż normalnej."""
    P = np.asarray(punkty, float)
    n = len(P)
    S = np.broadcast_to(np.asarray(szer, float), (n,))
    N = np.broadcast_to(np.asarray(normalne, float), (n, 3))
    ringi = []
    for i in range(n):
        a = _norm(P[i] - P[i - 1]) if i else _norm(P[1] - P[0])
        b = _norm(P[i + 1] - P[i]) if i < n - 1 else a
        nn = _norm(N[i])
        w = _norm(np.cross(nn, _norm(a + b)))
        s = S[i] / max(0.5, abs(w @ _norm(np.cross(nn, a))))
        c = 0.0 if ostre else 0.3 * s
        ringi.append([P[i] + w * (s - c) + nn * nad, P[i] - w * (s - c) + nn * nad, P[i] - w * s - nn * pod, P[i] + w * s - nn * pod])
    return loft(ringi, kolor)


def kula(r, segm=10, pas=7, kolor="FFFFFF", sy=1.0):
    return obrot([(r * np.sin(a), -r * np.cos(a) * sy) for a in np.linspace(0.14, np.pi - 0.14, pas)], kolor, segm=segm)


def tony(j, s, c, sw=(-0.45, 0.62, 0.62), g=0.50, d=-0.42):
    """Funkcja normalna → jeden z trzech tonów (jasny od góry i lica, ciemny od spodu); lico −Z liczy się jak +Z."""
    sw = _norm(sw)

    def f(n):
        q = np.array([n[0], n[1], abs(n[2])]) @ sw
        return j if q > g else s if q > d else c
    return f


def pudlo(x, y, z, faza, kolor, krawedz, scal=None):
    """Fazowana bryła z zakresów (x0, x1), (y0, y1), (z0, z1); scal: funkcja punkt → punkt (zwężenia)."""
    P = np.array([(a, b, c) for a in x for b in y for c in z], float)
    if scal:
        P = np.array([scal(p) for p in P])
    return bryla(P, faza, kolor, krawedz)


def klinga(ST, pol, barwa):
    """Klinga ze stacji (y, x0, x1, grubość, skos); pol: [(u, z/grubość)] od x0 do x1 dla lica, druga strona lustrzana."""
    ringi = []
    for y, x0, x1, t, sk in ST:
        g = [(x0 + (x1 - x0) * u, t * h) for u, h in pol]
        ringi.append([(x, y + sk * x, z) for x, z in g + [(x, -z) for x, z in g[::-1]]])
    m = len(pol)
    return loft(ringi, lambda i, j: barwa(max(i, 0), j if j < m else 2 * m - 2 - j if j < 2 * m - 1 else m))         # bok m: grzbiet przy x0


def _na_klindze(ST, pol, x, y):
    """Wysokość lica klingi w punkcie (x, y) — do kładzenia błysków."""
    T = np.array([s[:4] for s in ST], float)
    x0, x1, t = (np.interp(y, T[:, 0], T[:, k]) for k in (1, 2, 3))
    return float(np.interp((x - x0) / (x1 - x0), [p[0] for p in pol], [p[1] for p in pol]) * t)


# =========================================================================== SZABLA KRÓLA TOPIELI
@bron("legenda_krol_topieli")
def szabla_topieli():
    """Ikona: szeroki brązowy tasak z jasnym ostrzem, fala wody wyrasta z grzbietu i zawija się na zewnątrz, jelec z
    perłami na końcach, wielka perła w głowicy. Grzbiet z falą po stronie −X, ostrze po stronie +X."""
    m = Model("legenda_krol_topieli")
    m.neon.update({"Swiec_Perly": "86F5E4", "Swiec_Woda": "7AD2F2"})
    R = obrot_y(OBROT[m.id])
    B, BJ, BC = "8A634A", "BF9574", "5B4238"
    ST = [(0.40, -0.21, 0.21, 0.15, 0), (0.62, -0.25, 0.26, 0.19, 0), (1.00, -0.27, 0.33, 0.21, 0.4), (1.18, -0.275, 0.36, 0.215, 0.4), (1.50, -0.28, 0.42, 0.215, 0.3),
          (1.74, -0.275, 0.445, 0.205, 0.1), (1.99, -0.255, 0.39, 0.175, 0), (2.21, -0.225, 0.22, 0.11, 0), (2.41, -0.195, -0.165, 0.016, 0)]
    pol = [(0.0, 0.60), (0.42, 1.0), (0.76, 0.66), (0.90, 0.40), (1.0, 0.12)]
    m.dodaj(klinga(ST, pol, lambda i, j: (("A97E5F" if i in (2, 4) else B), ("AF8463" if i in (2, 4) else "9B7355"), "D5B699", "F7E5CD", "FBEBD3", BC)[j]), kat=14, M=R)
    # fala: gruba, zawinięta na zewnątrz; trzy tony wody, a świecący grzebień i krople w Swiec_Woda
    W, WJ, WC = "66ADCD", "BDE8F7", "4B8FB0"
    woda = lambda i, j: WJ if j in (5, 6) else WC if j in (1, 2, 3) else W                                             # noqa: E731
    P = [(-0.19, 0.50), (-0.235, 0.72), (-0.265, 0.96), (-0.295, 1.20), (-0.345, 1.42), (-0.44, 1.60), (-0.57, 1.675), (-0.685, 1.62), (-0.75, 1.50), (-0.74, 1.38), (-0.675, 1.32), (-0.62, 1.36)]
    r = (0.05, 0.10, 0.125, 0.13, 0.135, 0.135, 0.125, 0.105, 0.085, 0.06, 0.04, 0.012)
    P3 = np.array([(x, y, 0) for x, y in P])
    m.dodaj(rura(P3, np.array(r) * 1.25, woda, boki=8, os=(0, 0, 1), plaska=0.80), kat=34, M=R)
    for pk, rr in (([(-0.24, 0.66), (-0.39, 0.74), (-0.48, 0.89)], (0.085, 0.058, 0.012)), ([(-0.28, 0.96), (-0.45, 1.04), (-0.56, 1.19)], (0.10, 0.068, 0.012)),
                   ([(-0.45, 1.60), (-0.46, 1.83), (-0.38, 1.99)], (0.11, 0.068, 0.012)), ([(-0.60, 1.66), (-0.67, 1.79), (-0.66, 1.89)], (0.09, 0.05, 0.012))):
        m.dodaj(rura([(x, y, 0) for x, y in pk], rr, woda, boki=7, os=(0, 0, 1)), kat=40, M=R)
    kier = np.gradient(P3, axis=0)
    zew = np.stack([-kier[:, 1], kier[:, 0], 0 * kier[:, 0]], 1) / np.linalg.norm(kier, axis=1)[:, None]
    G = (P3 + zew * (np.array(r) * 0.95)[:, None])[1:10]
    m.dodaj(rura(G, (0.012, 0.04, 0.046, 0.05, 0.055, 0.055, 0.05, 0.04, 0.012), "7AD2F2", boki=6, os=(0, 0, 1), plaska=0.8), "Swiec_Woda", kat=50, M=R)
    for bok in (1, -1):                                                 # świecąca struga na licu fali, widoczna z przodu
        m.dodaj(wstega([(x, y, bok * q * 1.24) for (x, y), q in zip(P[1:10], r[1:10])], (0.012, 0.028, 0.036, 0.042, 0.045, 0.045, 0.042, 0.03, 0.01), (0, 0, bok), "7AD2F2", 0.018, 0.05), "Swiec_Woda", kat=30, M=R)
    for x, y, q in ((-0.575, 1.47, 0.05), (-0.60, 1.03, 0.042), (-0.50, 0.70, 0.034)):
        m.dodaj(kula(q, 8, 5, "7AD2F2", 1.2), "Swiec_Woda", kat=60, M=R, t=R @ np.array([x, y, 0]))
    # jelec z perłami
    kora = lambda i, j: BJ if j in (0, 5) else BC if j == 3 else B                                                    # noqa: E731
    m.dodaj(rura([(-0.365, 0.46, 0), (-0.355, 0.36, 0), (-0.26, 0.29, 0), (0, 0.28, 0), (0.22, 0.28, 0), (0.30, 0.335, 0), (0.31, 0.41, 0)],
                 (0.075, 0.085, 0.10, 0.12, 0.10, 0.08, 0.07), kora, boki=6, os=(0, 1, 0.01)), kat=30, M=R)
    oprawa, _ = pudlo((-0.17, 0.17), (0.20, 0.45), (-0.17, 0.17), 0.035, tony(BJ, B, BC), lambda n: BJ, lambda p: p * (1 - 0.25 * (p[1] > 0.4), 1, 1))
    m.dodaj(oprawa, kat=12, M=R)
    for x, y, q in ((-0.365, 0.53, 0.088), (0.31, 0.475, 0.08)):
        m.dodaj(kula(q, 9, 7, "86F5E4"), "Swiec_Perly", kat=60, M=R, t=R @ np.array([x, y, 0]))
    m.dodaj(obrot([(0.075, -0.24)] + [(q, y) for s in np.arange(-0.20, 0.17, 0.09) for q, y in ((0.090, s), (0.076, s + 0.045))] + [(0.10, 0.24)],
                  lambda i, j: "433F3D" if i % 2 else "6C5549", segm=8), kat=25)
    k = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    m.dodaj(petla([(0.112 * np.cos(q), -0.32 + 0.112 * np.sin(q), 0) for q in k], 0.043, (B, BC), 6, (0, -0.32, 0)), kat=40, M=R)
    m.dodaj(kula(0.096, 9, 7, "86F5E4"), "Swiec_Perly", kat=60, t=(0, -0.32, 0))
    ZACZEPY[m.id] = {"Efekt_Smuga0": ((0.0, 0.46, 0), None), "Efekt_Smuga1": ((-0.18, 2.40, 0), None), "Efekt_Orbita": ((0.04, 1.30, 0), None), "Efekt_Iskry": ((-0.57, 1.50, 0), None)}
    return m


# =========================================================================== KAMIENNY MŁOT PANCERNIKA RUIN
@bron("legenda_pancernik")
def mlot_pancernika():
    """Ikona: kamienny młoto-topór: słup z czapą, szeroka płyta topora z wyszczerbionym jasnym ostrzem i trzema runami,
    z drugiej strony kamienny obuch, rzemienie na krzyż, obręcz z runami, drewniany trzonek i kamienna stopka."""
    m = Model("legenda_pancernik")
    m.neon["Swiec_Runy"] = "3DF0E4"
    R = obrot_y(OBROT[m.id])
    K, KJ, KC, KK, RY = "778885", "A7B3AB", "565C63", "D3DED6", "3F464C"
    ton, faz = tony(KJ, K, KC), lambda n: KK if n[1] > -0.2 else K
    m.dodaj(rura([(0, -0.34, 0), (0, -0.12, 0), (0, 0.15, 0), (0, 0.45, 0)], (0.105, 0.09, 0.092, 0.12),
                 lambda i, j: "A08C72" if j in (2, 3) else "594B42" if j in (6, 8) else "7D6A57", boki=10, os=(1, 0, 0)), kat=20)
    odc = lambda jas: (lambda i, j: KK if i in jas else (KJ, K, K, KJ, KJ, K, KC, K, K)[j])                            # noqa: E731
    m.dodaj(obrot([(0.13, -0.50), (0.185, -0.455), (0.19, -0.31), (0.12, -0.25)], odc((2,)), segm=9), kat=12)
    m.dodaj(obrot([(0.16, 0.36), (0.225, 0.40), (0.235, 0.60), (0.18, 0.65)], odc((0, 2)), segm=8), kat=12, M=obrot_y(22.5))
    slup, row = pudlo((-0.24, 0.24), (0.58, 1.56), (-0.26, 0.26), 0.05, ton, faz, lambda p: p * (0.92 if p[1] > 1 else 1.0, 1, 0.92 if p[1] > 1 else 1.0))
    m.dodaj(slup, kat=12, M=R)
    m.dodaj(obrot([(0.20, 1.50), (0.20, 1.575), (0.285, 1.60), (0.30, 1.66), (0.295, 1.74), (0.225, 1.82), (0.10, 1.835)], odc((1, 4)), segm=9), kat=12, M=obrot_y(10))
    # płyta topora: szeroka jasna krawędź z dwiema szczerbami, przy słupie grubsza
    O = [(0.14, 0.80), (0.40, 0.80), (0.57, 0.70), (0.68, 0.73), (0.87, 0.88), (0.99, 1.00), (0.90, 1.07), (1.03, 1.16), (1.045, 1.36), (0.95, 1.43), (1.02, 1.54), (0.96, 1.72), (0.84, 1.82), (0.68, 1.68), (0.42, 1.52), (0.14, 1.46)]
    ostrze, szczerby = set(range(2, 13)), (5, 6, 8, 9)
    fz = [0.03 if n in (0, 15) else 0.045 if n in (1, 14) else 0.07 if n in (2, 13) else 0.085 if n in (6, 9) else 0.125 for n in range(len(O))]
    br = [0.13 if n in (0, 15) else 0.09 if n in (1, 14) else 0.05 if n in (2, 13) else 0.02 for n in range(len(O))]
    m.dodaj(plyta(O, 0.15, fz, "68747A", lambda j: ("B3C0B8" if j in szczerby else "E4ECE3") if j in ostrze else KJ, lambda j: "F1F6EE" if j in ostrze else K, br), kat=33, M=R)
    # obuch: ciosany kamień
    ob, _ = pudlo((-0.62, -0.16), (0.98, 1.52), (-0.27, 0.22), 0.055, ton, faz, lambda p: p * (1, 1, 0.72 if p[0] < -0.4 else 0.92) + (0, (0.13 if p[1] < 1.2 else -0.07) if p[0] < -0.4 else 0, 0))
    m.dodaj(ob, kat=12, M=R)
    kl, _ = pudlo((-0.52, -0.34), (1.14, 1.56), (-0.21, 0.15), 0.045, ton, faz)
    m.dodaj(kl, kat=12, M=R)
    # rzemienie na krzyż wokół słupa
    c, k = np.array((0, 1.09, 0)), np.linspace(0, 2 * np.pi, 24, endpoint=False)
    for s in (1, -1):
        u = _norm((0.24 * s, 0.33, 0))
        m.dodaj(petla(na_bryle(row, c, [u * np.cos(q) + np.array((0, 0, 1.0)) * np.sin(q) for q in k], 0.02), 0.052, ("7A5D45", "6B5040"), 6, c), kat=50, M=R)
    # runy: duże na płycie, po jednej na słupie, trzy na obręczy; do tego ciemne pęknięcia kamienia
    L = [[(-0.09, 0.12), (-0.09, -0.10), (0.09, -0.08)], [(-0.10, 0.11), (0.0, -0.11), (0.10, 0.12)], [(-0.085, -0.12), (-0.085, 0.12), (0.085, -0.02), (0.085, 0.12), (0.085, -0.12)]]
    for bok in (1, -1):
        for z, (x, y), sk in zip(L, ((0.48, 0.90), (0.61, 1.16), (0.64, 1.45)), (0.95, 1.2, 1.05)):
            m.dodaj(wstega([(x + a * sk, y + b * sk, bok * 0.150) for a, b in z], 0.032, (0, 0, bok), "3DF0E4", 0.016, 0.03), "Swiec_Runy", kat=20, M=R)
        for z, y in (([(-0.075, -0.05), (0.0, 0.065), (0.075, -0.05)], 0.72), ([(-0.065, 0.0), (0.0, 0.09), (0.065, 0.0), (0.0, -0.09), (-0.065, 0.0)], 1.46)):
            m.dodaj(wstega([(a, y + b, bok * (0.26 - 0.021 * (y + b - 0.58))) for a, b in z], 0.026, (0, 0, bok), "3DF0E4", 0.016, 0.04), "Swiec_Runy", kat=20, M=R)
        for pk, z in (([(0.80, 1.38), (0.74, 1.30), (0.78, 1.22), (0.73, 1.12)], 0.150), ([(0.72, 0.95), (0.66, 0.89), (0.64, 0.82)], 0.146), ([(0.50, 1.44), (0.44, 1.36), (0.46, 1.28)], 0.150)):
            m.dodaj(wstega([(x, y, bok * z) for x, y in pk], [0.016] + [0.012] * (len(pk) - 2) + [0.003], (0, 0, bok), RY, 0.006, 0.03), kat=20, M=R)
        m.dodaj(wstega([(-0.24, 1.40, bok * 0.262), (-0.30, 1.30, bok * 0.255), (-0.27, 1.22, bok * 0.255), (-0.34, 1.12, bok * 0.24)], (0.016, 0.013, 0.012, 0.003), (0, 0, bok), RY, 0.012, 0.05), kat=20, M=R)
    for q in range(0, 8, 2):                                            # obręcz: runa na co drugiej ścianie
        Rq, r0 = obrot_y(45 * q), 0.231 * np.cos(np.pi / 8)
        m.dodaj(wstega([(-0.05, 0.445, r0), (0.0, 0.555, r0 + 0.004), (0.05, 0.445, r0)], 0.021, (0, 0, 1), "3DF0E4", 0.014, 0.03), "Swiec_Runy", kat=20, M=Rq)
    ZACZEPY[m.id] = {"Efekt_Smuga0": ((0.96, 1.72, 0), None), "Efekt_Smuga1": ((0.62, 0.70, 0), None), "Efekt_Orbita": ((0.62, 1.16, 0), None), "Efekt_Iskry": ((0.60, 1.16, 0), None)}
    return m


# =========================================================================== MŁOT STRAŻNIKA KLEPSYDRY
@bron("pustynia_legenda_klepsydra")
def mlot_klepsydry():
    """Ikona: wielki obuch z piaskowca: jasny środek z klepsydrą i dwa cięższe bloki ze ściętymi rogami, złota czapka,
    kołnierz i stopka, brązowy trzonek z owijką. Klepsydra to pełna bryła wystająca z obu lic."""
    m = Model("pustynia_legenda_klepsydra")
    m.neon["Swiec_Piasek"] = "FFC94A"
    R, (HY, sk) = obrot_y(OBROT[m.id]), KLEPSYDRA                       # głowica rysowana wokół środka (0, 0, 0)
    G, t0 = R * sk, np.array([0, HY, 0])
    ZL, ZJ, ZC = "F0B93F", "FFE98A", "C27F2C"
    zloto = lambda i, j: ZJ if j in (2, 3) else ZC if j in (6, 7) else ZL                                             # noqa: E731
    dol = HY - 0.42 * sk
    m.dodaj(obrot([(0.09, -0.36)] + [(q, y) for s in np.linspace(-0.32, dol - 0.2, 8) for q, y in ((0.102, s), (0.088, s + 0.06))] + [(0.10, dol)],
                  lambda i, j: "6C4C34" if i % 2 == 0 else ("C98A66" if j in (2, 3) else "AF7356"), segm=8), kat=25)
    m.dodaj(obrot([(0.12, -0.50), (0.17, -0.455), (0.175, -0.36), (0.12, -0.31)], zloto, segm=10), kat=25)
    m.dodaj(obrot([(0.13, dol - 0.20), (0.195, dol - 0.16), (0.21, dol - 0.05), (0.24, dol + 0.02)], zloto, segm=10), kat=25)
    J1, S1, C1 = "F3D29A", "DFAF7A", "BE8A5A"
    sr, _ = pudlo((-0.40, 0.40), (-0.42, 0.42), (-0.31, 0.31), 0.045, tony(J1, S1, C1), lambda n: J1)
    m.dodaj(sr, kat=12, M=G, t=t0)
    J2, S2, C2 = "E3A877", "CB8F64", "9C6249"
    for zn in (1, -1):
        O = [(0.33, -0.50), (0.58, -0.50), (0.78, -0.28), (0.78, 0.28), (0.58, 0.50), (0.33, 0.50)]
        pk = [(x * zn, y * s, z) for x, y in O for z, s in ((0.30, 1), (-0.30, 1), (0.375, 0.86), (-0.375, 0.86))]
        blok, _ = bryla(pk, 0.045, tony(J2, S2, C2), lambda n: "F3C79C" if n[1] > -0.2 else S2)
        m.dodaj(blok, kat=12, M=G, t=t0)
        for bok in (1, -1):                                             # pęknięcie jak na ikonie
            m.dodaj(wstega([(zn * 0.51, 0.31, bok * 0.375), (zn * 0.58, 0.16, bok * 0.375), (zn * 0.52, 0.05, bok * 0.375), (zn * 0.60, -0.10, bok * 0.375)], (0.022, 0.018, 0.016, 0.004), (0, 0, bok), "7A4A36", 0.008, 0.02), kat=20, M=G, t=t0)
    m.dodaj(obrot([(0.21, 0.38), (0.22, 0.48), (0.17, 0.57), (0.09, 0.59)], zloto, segm=10), kat=25, M=G, t=t0)
    # klepsydra: ciemna oprawa (kontur), drewniane denka, szkło i świecący piasek
    DR, DJ, SZ, SJ = "8A5236", "C98A5E", "DDEBE2", "F7FCF6"
    for bok in (1, -1):
        L = G @ (np.eye(3) if bok == 1 else np.diag([-1.0, 1.0, -1.0]))
        t = t0 + L @ np.array([0, 0, 0.335])
        T = [(-0.32, -0.375), (0.32, -0.375), (0.32, -0.23), (0.12, 0.0), (0.32, 0.23), (0.32, 0.375), (-0.32, 0.375), (-0.32, 0.23), (-0.12, 0.0), (-0.32, -0.23)]
        m.dodaj(plyta(T, 0.02, 0.012, "7A4A30", "7A4A30"), kat=10, M=L, t=t - L @ np.array([0, 0, 0.02]))
        for y in (-0.315, 0.315):
            m.dodaj(obrot([(0.24, y - 0.045), (0.275, y - 0.03), (0.275, y + 0.03), (0.24, y + 0.045)], lambda i, j: DJ if i in (0, 2, 3) or j in (2, 3) else DR, segm=12, sz=0.85), kat=25, M=L, t=t)
        szklo = lambda i, j: SJ if j in (4, 5) else SZ                                                               # noqa: E731
        m.dodaj(obrot([(0.18, 0.275), (0.205, 0.22), (0.20, 0.17), (0.185, 0.135)], szklo, segm=12, sx=1.15, sz=1.05), kat=40, M=L, t=t)
        m.dodaj(obrot([(0.194, 0.145), (0.160, 0.09), (0.09, 0.035), (0.032, 0.005), (0.032, -0.12)], "FFC94A", segm=12, sx=1.15, sz=1.05), "Swiec_Piasek", kat=40, M=L, t=t)
        m.dodaj(obrot([(0.044, -0.005), (0.09, -0.035), (0.145, -0.075), (0.18, -0.115), (0.10, -0.13)], szklo, segm=12, sx=1.15, sz=1.05), kat=40, M=L, t=t)
        m.dodaj(obrot([(0.06, -0.085), (0.182, -0.125), (0.21, -0.19), (0.20, -0.275)], "FFC94A", segm=12, sx=1.15, sz=1.07), "Swiec_Piasek", kat=40, M=L, t=t)
    g = lambda x, y: ((x * sk, HY + y * sk, 0), None)                                                                 # noqa: E731
    ZACZEPY[m.id] = {"Efekt_Smuga0": g(-0.78, 0), "Efekt_Smuga1": g(0.78, 0), "Efekt_Orbita": g(0, 0), "Efekt_Iskry": g(0, -0.21)}
    return m


# =========================================================================== BIJAK-DZWON
DZWON = [(-0.52, 0.12), (-0.48, 0.27), (-0.35, 0.35), (-0.11, 0.385), (0.13, 0.415), (0.30, 0.49), (0.40, 0.58), (0.465, 0.605), (0.53, 0.585)]  # (wzdłuż osi do kielicha, promień)
DZWON_Y = 1.38


@bron("gory_legenda_pasterz")
def bijak_dzwon():
    """Ikona: spiżowy dzwon osadzony w poprzek trzonka: kielich z sercem po −X, śniegowa czapa i gałka na koronie,
    świecące pęknięcie z boku, ośnieżony koniec trzonka, czerwona szarfa, spiżowa stopka."""
    m = Model("gory_legenda_pasterz")
    m.neon.update({"Swiec_Pekniecie": "2FE3EE", "Swiec_Zar": "D9FFFF"})
    R = obrot_y(OBROT[m.id])
    BR, BJ, BC, BL, WN = "C88D4F", "E3B06B", "A0603F", "F7DDA0", "6E4038"
    D, DJ, DC = "5C3939", "7B5048", "452A2C"
    drew = lambda i, j: DJ if j in (2, 3) else DC if j in (6, 7) else D                                               # noqa: E731
    spiz = lambda i, j: BJ if j in (2, 3) else BC if j in (6, 7) else BR                                              # noqa: E731
    m.dodaj(rura([(0, -0.36, 0), (0, 0.10, 0), (0, 0.78, 0)], (0.098, 0.099, 0.105), drew, boki=8, os=(1, 0, 0)), kat=20)
    m.dodaj(obrot([(0.11, -0.455), (0.15, -0.425), (0.155, -0.33), (0.12, -0.29)], spiz, segm=9), kat=25)
    m.dodaj(obrot([(0.13, 0.64), (0.19, 0.67), (0.20, 0.77), (0.16, 0.82), (0.17, 1.05)], spiz, segm=9), kat=25)
    # dzwon: oś Y toczenia → −X modelu
    A = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
    t = R @ np.array([0, DZWON_Y, 0])
    prof = [(r, u) for u, r in DZWON] + [(0.50, 0.53), (0.42, 0.42), (0.33, 0.15), (0.27, -0.15), (0.05, -0.17)]
    n = 20                                                              # bok 0 toczenia = +Y broni, dalej ku ±Z

    def barwa(i, j):
        if i >= 8:
            return BL if i == 8 else BR if i == 9 else WN if i == 10 else "57302E"
        if i in (6, 7):
            return BL if i == 7 else BJ
        q = min(j, n - 1 - j)                                           # 0 = góra, 9 = dół; symetrycznie na oba boki
        return BL if q == 2 else BJ if q in (0, 1, 3) else BR if q < 7 else BC
    m.dodaj(obrot(prof, barwa, segm=n), kat=30, M=R @ A, t=t)
    m.dodaj(kula(0.165, 10, 7, lambda i, j: BL if i in (4, 5) else BJ), kat=50, M=R @ A, t=t + R @ np.array([-0.38, 0, 0]))
    m.dodaj(kula(0.10, 9, 6, spiz), kat=50, M=R, t=t + R @ np.array([0.63, 0, 0]))
    # śnieg: czapa z falującym brzegiem na koronie i kopczyk na końcu trzonka
    SN, SC = "F8FCFF", "B9D7E6"
    k = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    fala = 0.075 * np.cos(5 * k + 0.6) + 0.035 * np.cos(3 * k)
    promien = lambda u: np.interp(u, *zip(*DZWON))                                                                    # noqa: E731
    krok = [(-0.605, 0.06, None), (-0.585, 0.19, None), (-0.53, 0.31, None), (-0.42, None, 0.065), (-0.29, None, 0.07), (-0.23, None, 0.045), (-0.23, None, -0.03)]
    ringi = []
    for n_, (u, r, nad) in enumerate(krok):
        w = u + fala * (0 if r else (0.35, 0.9, 1.0, 1.0)[n_ - 3])
        r_ = np.full(20, r) if r else promien(w) + nad
        ringi.append(np.stack([r_ * np.cos(k), w, r_ * np.sin(k)], 1))
    m.dodaj(loft(ringi, lambda i, j: SC if i >= 4 else SN), kat=45, M=R @ A, t=t)
    m.dodaj(rura([(0, DZWON_Y + 0.30, 0), (0, DZWON_Y + 0.52, 0)], (0.135, 0.145), drew, boki=8, os=(1, 0, 0)), kat=20, M=R)
    m.dodaj(obrot([(0.14, 0.44), (0.185, 0.47), (0.19, 0.53), (0.13, 0.60), (0.04, 0.625)], lambda i, j: SC if i == 0 else SN, segm=9), kat=45, M=R, t=t)
    # pęknięcie po obu bokach: ciemna krawędź, błękit i jasny rdzeń
    PK = [(-0.20, 60), (-0.09, 35), (-0.02, 8), (0.10, 14), (0.06, -14), (0.24, -30), (0.30, -52)]           # (u, kąt nad bokiem)
    for bok in (1, -1):
        def pas(pk, sz, kolor, nad, siatka):
            P, N = [], []
            for u, kt in pk:
                a = np.radians(kt)
                nn = np.array([0, np.sin(a), bok * np.cos(a)])
                P.append(np.array([-u, 0, 0]) + nn * promien(u))
                N.append(nn)
            m.dodaj(wstega(P, sz, N, kolor, nad, 0.06), siatka, kat=30, M=R, t=t)
        pas(PK, (0.03, 0.075, 0.085, 0.085, 0.085, 0.075, 0.03), "4A2A28", 0.012, None)
        pas(PK, (0.012, 0.05, 0.058, 0.058, 0.058, 0.05, 0.012), "2FE3EE", 0.026, "Swiec_Pekniecie")
        pas(PK[1:6], (0.006, 0.026, 0.028, 0.026, 0.006), "D9FFFF", 0.038, "Swiec_Zar")
    # szarfa
    CZ, CJ, CC = "D0403C", "E8645A", "9E2A2E"
    k = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for y in (0.36, 0.44, 0.52):
        m.dodaj(petla([(0.125 * np.cos(q), y + 0.018 * np.cos(q), 0.125 * np.sin(q)) for q in k], 0.045, (CZ, CJ), 5, (0, y, 0)), kat=50)
    m.dodaj(wstega([(-0.13, 0.42, -0.04), (-0.23, 0.35, -0.06), (-0.27, 0.21, -0.05), (-0.33, 0.09, -0.07)], (0.05, 0.075, 0.085, 0.10), (-0.5, 0.35, -0.8), lambda i, j: CZ if j == 0 else CC, 0.018, 0.018), kat=20)
    m.dodaj(wstega([(-0.12, 0.42, -0.08), (-0.17, 0.30, -0.14), (-0.18, 0.15, -0.15)], (0.045, 0.065, 0.075), (-0.5, 0.35, -0.8), lambda i, j: CJ if j == 0 else CC, 0.018, 0.018), kat=20)
    ZACZEPY[m.id] = {"Efekt_Smuga0": ((0.68, DZWON_Y, 0), None), "Efekt_Smuga1": ((-0.53, DZWON_Y, 0), None),
                     "Efekt_Orbita": ((-0.48, DZWON_Y, 0), (0.0, OBROT[m.id], 90.0)), "Efekt_Iskry": ((-0.04, DZWON_Y + 0.06, -0.38), None)}
    return m


# =========================================================================== KORDELAS ZŁOTEJ RYBY
@bron("unique_kapitan")
def kordelas_ryby():
    """Ikona (lustro): srebrna, zakrzywiona klinga z jasnym ostrzem i zadartym sztychem, złota ryba jako osłona dłoni:
    głowa z okiem przy klindze, ogon przy głowicy, płetwa grzbietowa na zewnątrz, zawijas na drugim końcu jelca."""
    m = Model("unique_kapitan")
    m.neon.update({"Swiec_Blask": "E9FCFF", "Swiec_Oko": "FFE27A"})
    R = obrot_y(OBROT[m.id])
    ST = [(0.50, -0.19, 0.17, 0.15, 0), (0.74, -0.23, 0.19, 0.19, 0), (1.05, -0.25, 0.23, 0.205, 0), (1.35, -0.235, 0.31, 0.21, 0), (1.62, -0.17, 0.43, 0.205, 0), (1.78, -0.105, 0.37, 0.18, 0),
          (1.98, 0.01, 0.355, 0.135, 0), (2.17, 0.17, 0.40, 0.08, 0), (2.33, 0.39, 0.43, 0.016, 0)]
    pol = [(0.0, 0.14), (0.34, 0.80), (0.60, 1.0), (1.0, 0.45)]
    m.dodaj(klinga(ST, pol, lambda i, j: ("DDE9EE", "95A4AD", "6F7C87", "AFBFC7", "F6FCFC")[j]), kat=14, M=R)
    for y0, h in ((0.95, 0.075), (1.15, 0.032), (1.56, 0.042)):          # ukośne błyski na licu
        for bok in (1, -1):
            x0, x1 = (np.interp(y0, [s[0] for s in ST], [s[k] for s in ST]) for k in (1, 2))
            uu, ringi = np.linspace(0.08, 0.90 if y0 < 1.4 else 0.78, 8), []
            for u in np.sort(np.append(uu, (0.34, 0.60))):
                x = x0 + (x1 - x0) * u
                gd = [(y0 + 0.55 * (x - x0) + s * h) for s in (1, -1)]
                z = [_na_klindze(ST, pol, x, y) for y in gd]
                ringi.append([(x, gd[0], bok * (z[0] + 0.02)), (x, gd[1], bok * (z[1] + 0.02)), (x, gd[1], bok * (z[1] - 0.03)), (x, gd[0], bok * (z[0] - 0.03))])
            m.dodaj(loft(ringi, "E9FCFF"), "Swiec_Blask", kat=20, M=R)
    # ryba: gruby tułów po łuku od jelca do głowicy, jasny grzbiet, ciemniejszy brzuch przy dłoni
    Z, ZJ, ZC, KR = "EFBC4D", "FBE08A", "B5802F", "5E4423"
    ryba = [(0.33, 0.50, 0.08), (0.18, 0.455, 0.11), (0.02, 0.45, 0.155), (-0.14, 0.425, 0.21), (-0.28, 0.34, 0.245), (-0.39, 0.20, 0.25), (-0.435, 0.04, 0.225), (-0.42, -0.11, 0.175), (-0.34, -0.24, 0.12),
            (-0.22, -0.32, 0.085), (-0.10, -0.355, 0.075), (0.0, -0.36, 0.075)]
    PB = np.array([(x, y, 0) for x, y, _ in ryba])
    rb = np.array([q for *_, q in ryba])
    zloto = lambda i, j: (Z, Z, ZC, ZC, ZC, Z, Z, ZJ, ZJ, ZJ)[j]                                                      # noqa: E731
    m.dodaj(rura(PB, rb, zloto, boki=10, os=(0, 0, 1), faza=np.pi / 10), kat=32, M=R)
    m.dodaj(rura([(0.28, 0.49, 0), (0.41, 0.53, 0), (0.475, 0.63, 0), (0.44, 0.74, 0), (0.33, 0.755, 0), (0.29, 0.67, 0)], (0.075, 0.08, 0.075, 0.068, 0.06, 0.05), lambda i, j: ZJ if j in (4, 5) else Z, boki=7, os=(0, 0, 1)), kat=40, M=R)
    ob, _ = pudlo((-0.24, 0.23), (0.42, 0.67), (-0.205, 0.205), 0.04, tony(ZJ, Z, ZC), lambda n: ZJ, lambda p: p * (0.86 if p[1] > 0.5 else 1, 1, 0.8 if p[1] > 0.5 else 1))
    m.dodaj(ob, kat=12, M=R)
    for O, g in (([(-0.40, 0.40), (-0.50, 0.38), (-0.70, 0.22), (-0.66, 0.10), (-0.72, 0.02), (-0.60, -0.06), (-0.52, 0.02)], 0.06),                       # płetwa grzbietowa
                 ([(-0.24, -0.24), (-0.34, -0.17), (-0.62, -0.26), (-0.48, -0.36), (-0.50, -0.56), (-0.30, -0.44), (-0.20, -0.36)], 0.065)):              # ogon
        m.dodaj(plyta(O, g, 0.03, "E0A63C", ZJ), kat=12, M=R)
    for bok in (1, -1):
        X = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]]) @ np.diag([1, bok, 1.0])                        # oś toczenia Y → ±Z
        e = np.array([-0.245, 0.385, bok * 0.212])
        m.dodaj(obrot([(0.128, -0.06), (0.128, 0.018), (0.10, 0.034)], KR, segm=14), kat=30, M=R @ X, t=R @ e)
        m.dodaj(obrot([(0.100, 0.0), (0.100, 0.04), (0.062, 0.058)], "FFE27A", segm=14), "Swiec_Oko", kat=40, M=R @ X, t=R @ e)
        m.dodaj(obrot([(0.050, 0.02), (0.050, 0.066), (0.024, 0.075)], "3A2A18", segm=10), kat=40, M=R @ X, t=R @ (e + (-0.01, 0.0, 0)))

        def na_rybie(px, py, wsp=0.97):
            """Wysokość boku ryby w punkcie (px, py)."""
            s = np.linalg.norm(PB[:, :2] - (px, py), axis=1)
            nr = np.argsort(s)[:2]
            rr = np.average(rb[nr], weights=1 / (s[nr] + 1e-3))
            return bok * rr * np.sqrt(max(0.10, 1 - (_odl_lamana(PB[:, :2], (px, py)) / rr) ** 2)) * wsp
        # pysk, skrzela, łuski: ciemne łuki na boku
        luki = [([(-0.04, 0.345), (-0.10, 0.27), (-0.19, 0.225), (-0.265, 0.235)], 0.020)]
        for x, y, q, kt in ((-0.40, 0.215, 0.165, 38), (-0.45, 0.05, 0.12, 12), (-0.445, -0.06, 0.10, -8), (-0.40, -0.16, 0.08, -30)):
            fi = np.radians(np.linspace(-62, 62, 6) + 90 + kt)
            luki.append(([(x + q * np.cos(a), y - q * 0.55 + q * np.sin(a)) for a in fi], 0.022 if q > 0.15 else 0.017))
        for pk, s in luki:
            m.dodaj(wstega([(x, y, na_rybie(x, y)) for x, y in pk], [0.006] + [s] * (len(pk) - 2) + [0.006], (0, 0, bok), "8A5F26", 0.014, 0.05), kat=30, M=R)
        # płetwa boczna
        pl = plyta([(-0.33, 0.10), (-0.36, 0.0), (-0.47, -0.10), (-0.50, 0.0), (-0.43, 0.12)][::-1], 0.022, 0.018, ZJ, Z)
        m.dodaj(pl, kat=12, M=R, t=R @ np.array([0, 0, bok * 0.245]))
    m.dodaj(obrot([(0.082, -0.30)] + [(q, y) for s in np.arange(-0.26, 0.30, 0.10) for q, y in ((0.092, s), (0.078, s + 0.05))] + [(0.10, 0.38)],
                  lambda i, j: "3F2E27" if i % 2 else "6A4F42", segm=8), kat=25)
    m.dodaj(obrot([(0.09, -0.29), (0.135, -0.33), (0.13, -0.40), (0.145, -0.44), (0.09, -0.53)], lambda i, j: ZJ if i in (0, 2) else Z, segm=8), kat=20)
    ZACZEPY[m.id] = {"Efekt_Smuga0": ((-0.02, 0.62, 0), None), "Efekt_Smuga1": ((0.41, 2.31, 0), None), "Efekt_Iskry": ((0.03, 1.36, 0), None), "Efekt_Orbita": ((-0.245, 0.385, 0), None)}
    return m


def _odl_lamana(P, q):
    """Odległość punktu q od łamanej P (2D)."""
    q, naj = np.asarray(q, float), 9.0
    for a, b in zip(P[:-1], P[1:]):
        t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        naj = min(naj, np.linalg.norm(q - a - t * (b - a)))
    return naj


# =========================================================================== MIECZ GROMU
@bron("unique_smok")
def miecz_gromu():
    """Ikona: szeroka niebieska klinga z jasnymi fazami i dwoma tonami środka, spiczasty sztych, trójkątna złota oprawa z
    błękitnym kryształem, masywny złoty jelec, ciemna rękojeść, stalowa głowica. Błyskawica: gruby zygzak na licu."""
    m = Model("unique_smok")
    m.neon.update({"Swiec_Krysztal": "2EC8FF", "Swiec_Piorun": "5FD3FF"})
    R = obrot_y(OBROT[m.id])
    ST = [(0.50, -0.35, 0.35, 0.16, 0), (0.70, -0.37, 0.37, 0.20, 0), (1.00, -0.38, 0.38, 0.215, 0), (1.45, -0.39, 0.39, 0.22, 0), (1.92, -0.395, 0.395, 0.215, 0), (2.42, -0.012, 0.012, 0.016, 0)]
    pol = [(0.0, 0.14), (0.05, 0.30), (0.18, 0.60), (0.5, 1.0), (0.82, 0.60), (0.95, 0.30), (1.0, 0.14)]
    m.dodaj(klinga(ST, pol, lambda i, j: ("FFFFFF", "D4EFFA", "8FACD6", "56669A", "A9CBE8", "F4FCFB", "F4FCFB", "F4FCFB")[j]), kat=10, M=R)
    P = [(0.05, 2.14), (-0.145, 1.77), (0.14, 1.65), (-0.145, 1.35), (0.12, 1.23), (-0.02, 0.99)]
    for bok in (1, -1):
        for sz, kol, nad, siatka in ((0.034, "2B4C94", 0.012, None), (0.0, "5FD3FF", 0.042, "Swiec_Piorun")):            # ciemny kontur i świecący środek
            m.dodaj(wstega([(x, y, bok * (_na_klindze(ST, pol, x * 0.5, y) + 0.005)) for x, y in P], np.array((0.012, 0.075, 0.09, 0.09, 0.075, 0.012)) + sz, (0, 0, bok), kol, nad, 0.07), siatka, kat=20, M=R)
        for y0, h in ((1.86, 0.05), (1.02, 0.045)):       # ukośne refleksy klingi z ikony
            for x0, x1 in ((-0.24, -0.05), (0.05, 0.24)):
                ringi = []
                for x in np.linspace(x0, x1, 4):
                    y = y0 + 0.5 * x
                    z = [_na_klindze(ST, pol, x, y + s * h) for s in (1, -1)]
                    ringi.append([(x, y + h, bok * (z[0] + 0.007)), (x, y - h, bok * (z[1] + 0.007)), (x, y - h, bok * (z[1] - 0.03)), (x, y + h, bok * (z[0] - 0.03))])
                m.dodaj(loft(ringi, "BFD9F0" if x0 < 0 else "7F93C4"), kat=20, M=R)
    ZL, ZJ, ZC = "CFA253", "F0DDA0", "8F6E42"
    ton = tony(ZJ, ZL, ZC)
    for bok in (1, -1):
        m.dodaj(plyta([(-0.26, 0.46), (0.26, 0.46), (0.0, 1.05)], 0.05, 0.03, ZL, ZJ, z0=bok * 0.215), kat=10, M=R)
        m.dodaj(plyta([(-0.185, 0.515), (0.185, 0.515), (0.0, 0.93)], 0.02, 0.012, "7A5A34", "7A5A34", z0=bok * 0.258), kat=10, M=R)
        m.dodaj(soczewka([(-0.16, 0.53), (0.0, 0.53), (0.16, 0.53), (0.08, 0.71), (0.0, 0.89), (-0.08, 0.71)], 0.08, "2EC8FF", z0=bok * 0.272, h2=0.03 if bok == 1 else 0.08), "Swiec_Krysztal", kat=10, M=R)
    jelec, _ = pudlo((-0.37, 0.37), (0.34, 0.56), (-0.145, 0.145), 0.035, ton, lambda n: ZJ)
    m.dodaj(jelec, kat=12, M=R)
    for zn in (1, -1):
        kon, _ = pudlo((zn * 0.28, zn * 0.375), (0.34, 0.59), (-0.155, 0.155), 0.04, ton, lambda n: ZJ)
        m.dodaj(kon, kat=12, M=R)
        for bok in (1, -1):                                             # nity i zagłębienie na jelcu
            X = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]]) @ np.diag([1, bok, 1.0])
            m.dodaj(obrot([(0.055, -0.03), (0.055, 0.012), (0.03, 0.03)], ZJ, segm=8), kat=30, M=R @ X, t=R @ np.array([zn * 0.328, 0.465, bok * 0.155]))
            O = [(0.07, 0.405), (0.26, 0.405), (0.26, 0.505), (0.07, 0.505)]
            m.dodaj(plyta(O if zn == 1 else [(-x, y) for x, y in O[::-1]], 0.012, 0.012, ZC, ZC, z0=bok * 0.143), kat=12, M=R)
    m.dodaj(obrot([(0.08, -0.32)] + [(q, y) for s in np.arange(-0.29, 0.24, 0.085) for q, y in ((0.094, s), (0.078, s + 0.045))] + [(0.10, 0.31)],
                  lambda i, j: "2E333D" if i % 2 else "4D5564", segm=10), kat=25)
    m.dodaj(obrot([(0.10, -0.345), (0.128, -0.325), (0.128, -0.285), (0.09, -0.265)], lambda i, j: ZJ if j in (2, 3) else ZL, segm=10), kat=20)
    m.dodaj(obrot([(0.08, -0.335), (0.145, -0.385), (0.15, -0.44), (0.09, -0.52), (0.02, -0.545)], lambda i, j: "C9DDF2" if j in (2, 3) else "566490" if j in (6, 7) else "8FA9CE", segm=8), kat=12)
    kr = lambda x, y: ((x, y, 0), None)                                                                               # noqa: E731
    ZACZEPY[m.id] = {"Efekt_Smuga0": kr(0, 0.62), "Efekt_Smuga1": kr(0, 2.40), "Efekt_Iskry": kr(0, 1.45), "Efekt_Orbita": kr(0, 0.68),
                     "Efekt_Luk0": kr(-0.375, 0.80), "Efekt_Luk1": kr(-0.39, 1.70), "Efekt_Luk2": kr(0.38, 1.05), "Efekt_Luk3": kr(0.37, 1.94)}
    return m


# =========================================================================== zapis, sprawdzenie w mapie, pomiar, plansza
def buduj(ids, wyj=None):
    """GLB + dzisiejszy _efekty.json z zaczepami przesuniętymi na nowy kształt (nazwy i reszta pól bez zmian)."""
    wyj = wyj or J.WYNIK
    os.makedirs(wyj, exist_ok=True)
    for i in ids:
        n = J.BRONIE[i]().zapisz(os.path.join(wyj, i + ".glb"))
        with open(os.path.join(J.GLADKIE, i + "_efekty.json"), encoding="utf-8") as f:
            e = json.load(f)
        obrot_ = obrot_y(OBROT[i])
        for z, (p, rot) in ZACZEPY[i].items():
            e["zaczepy"][z]["pos"] = [round(float(v), 4) + 0.0 for v in obrot_ @ np.array(p, float)]
            if rot:
                e["zaczepy"][z]["rot"] = list(rot)
        with open(os.path.join(wyj, i + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(e, f, ensure_ascii=False, indent=1)
        print("%-28s %d trójkątów %s" % (i, sum(n.values()), n), flush=True)


def wmapie(ids):
    """Bez klipów: punkty powierzchni nowej broni w policzonej mapie wolnego miejsca; pokazuje najgorsze miejsca."""
    from scipy.ndimage import map_coordinates
    from swiat.postacie import bronie_v3_kontrola as K
    for i in ids:
        m = np.load(os.path.join(J.TMP, "mapa_%s.npz" % i))
        opis = []
        Q, D = K._punkty(J.nowa_glb(i), 20000), K._punkty(J.dzis_glb(i), 20000)
        for g in ("glowa", "tulow", "zbroja", "ziemia"):
            w = []
            for P in (D, Q):
                k = [(P[:, 0] - m["X"][0]) / 0.08, (P[:, 1] - m["Y"][0]) / 0.1, (P[:, 2] - m["Z"][0]) / 0.08]
                w.append(map_coordinates(m[g], k, order=1, mode="nearest"))
            zn = -1 if g == "ziemia" else 1
            n = np.argmax(zn * w[1])
            opis.append("%s %.3f→%.3f @(%.2f %.2f %.2f)" % (g, zn * (zn * w[0]).max(), w[1][n], *(obrot_y(-OBROT[i]) @ Q[n])))
        print("%-28s" % i, "  ".join(opis), flush=True)


def _przekieruj(f, *a):
    """pomiar i plansza pilota piszą do J.WYNIK/pomiar.json; tu dostają osobny katalog, żeby nie ruszyć plików pilota."""
    stary, kat = J.WYNIK, os.path.join(J.TMP, "wynik")
    os.makedirs(kat, exist_ok=True)
    for i in IDS:
        for k in (".glb", "_efekty.json"):
            if os.path.isfile(os.path.join(stary, i + k)):
                shutil.copyfile(os.path.join(stary, i + k), os.path.join(kat, i + k))
    p = os.path.join(stary, "pomiar_wojownik.json")
    if os.path.isfile(p):
        shutil.copyfile(p, os.path.join(kat, "pomiar.json"))
    J.WYNIK = kat
    try:
        return f(*a)
    finally:
        J.WYNIK = stary
        if os.path.isfile(os.path.join(kat, "pomiar.json")):
            shutil.copyfile(os.path.join(kat, "pomiar.json"), p)
        if os.path.isfile(os.path.join(kat, "wojownik.jpg")):
            shutil.copyfile(os.path.join(kat, "wojownik.jpg"), os.path.join(stary, "wojownik.jpg"))


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    co = argv[0] if argv else "buduj"
    ids = [a for a in argv[1:] if not a.startswith("--")] or list(IDS)
    os.makedirs(J.TMP, exist_ok=True)
    if co == "buduj":
        buduj(ids)
    elif co == "wmapie":
        wmapie(ids)
    elif co == "plansza":
        _przekieruj(J.plansza, ids, "wojownik.jpg")
    else:
        with R.Kolejka(), R._Pula() as ex:
            if co == "pomiar":
                _przekieruj(J.pomiar, ids, ex)
            else:
                {"mapa": J.mapa, "szybko": J.szybko, "kontrola": J.kontrola, "gdzie": J.gdzie}[co](ids, ex)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
