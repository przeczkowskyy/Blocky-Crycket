# -*- coding: utf-8 -*-
"""BRONIE I TARCZE GŁADKIE — Wojownik, kraina GÓRY (Karol 21.12.2026: „Akcpetuje i wgrywamy. Robimy modele 3D
i budujemy”; opis zlecenia: ZLECENIE_GORY.md). Status: propozycja, przed wdrożeniem. Pilot: Bijak-Dzwon i Mur Kopczyków
(Kamienny Pasterz, legenda Lv 50).

Moduł nie zmienia wspólnych plików: dopisuje wpisy do słowników bronie_gladkie_legendy (L) i bronie_gladkie_tarcze (TT)
w pamięci procesu i woła ich main — te same wycinki ikon, kontrola chwytu w klipach, plansze i pliki wynikowe (wzór:
bronie_gladkie_pustynia.py). Nowość wobec Pustyni: części „siatka” (bronie_gladkie_gory_wojownik_blender.py) — kształt
liczony tu w Pythonie jako gotowe wierzchołki i ściany z tonem na ścianę, dlatego śnieg może mieć prawdziwe sople
i gruby brzeg, kamienie własny obrys, a pęknięcie idzie po krzywiźnie dzwonu. Każda warstwa koloru jest częścią bryły
albo wystaje z niej skośną ścianką — nic nie leży płasko na czymś innym (w grze by migotało).

    python -B swiat/postacie/bronie_gladkie_gory_wojownik.py wszystko [--tylko <id setu>]          # broń: GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_gory_wojownik.py tarcze wszystko [--tylko <klucz>]     # tarcza (kot z bronią setu)
    python -B swiat/postacie/bronie_gladkie_gory_wojownik.py pochylenie --tylko <id> [--siatka …]  # ustawienie w łapie
    python -B swiat/postacie/bronie_gladkie_gory_wojownik.py tarcze pochylenie --tylko <klucz>
    python -B swiat/postacie/bronie_gladkie_gory_wojownik.py zestaw <id setu>                      # plansza setu: ikony i modele

JAK DOPISAĆ NASTĘPNY SET (broń + tarcza):
  1. Funkcja broni z dekoratorem @bron("<id setu>") zwraca opis_broni(...); funkcja tarczy z dekoratorem
     @TT.tarcza("<klucz>") zwraca TT.opis_tarczy(...). Układ broni: chwyt (0, 0, 0) w pięści, drzewce wzdłuż +Y,
     przód +Z; kot jest po stronie +X. Układ tarczy: P(x, y, z), z = 0 to tył, lico +Z, środek nad przedramieniem.
  2. Jeden wpis w SETY: nazwy, rzadkość ("zwykly" | "rzadki" | "epicki" | "legenda"), poziom, rodzaj broni, tarcza,
     pochylenia w łapie, odstępstwa od ikony. Arkusz i pola ikon biorą się same: sety/<id>.jpg, broń 4500–5400,
     tarcza 5400–6300 (nadpisanie: "arkusz", "pole_broni", "pole_tarczy").
  3. `wszystko --tylko <id>`, potem `tarcze wszystko --tylko <klucz>` (najpierw broń: tarcza jest sprawdzana z nią
     w prawej łapie), na koniec `zestaw <id>`. Duża głowica: najpierw rozmiar i wysokość nad chwytem, potem pochylenie —
     w zamachu przeszkadzają wąsy, w spoczynku dół drzewca przy boku tułowia. Zwykłe i rzadkie: bez Swiec_* i bez pola "efekty"; epickie: jeden mały Swiec_* i "puls".
Gotowe bryły do użycia: Siatka (własne ściany), walec (profil obrotowy z tonem na ścianę), OsObrotu (punkt na bryle
obrotowej), czapa_sniegu (śnieg z soplami na bryle obrotowej), snieg_na_rancie, pekniecie (świecący zygzak z ciemnym
brzegiem), wstega, poduszka (kamień, kępka mchu), rant_elipsy.
Od setów niższych (22.12.2026): Ikona (piksele ikony → studa), tuba (przekrój wzdłuż krzywej: róg, drzewce, jelec), garb
(wałek na płaszczyźnie: zwoje, żebra), powloka (dowolne pierścienie → bryła), lico (płaska ściana z dziurami), krater,
pekniecie_pola (pęknięcie na licu tarczy), owijka (skóra i sznurowanie), metal (gładkie błyski okuć), obroc (przód ikony → −Z).
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402
from swiat.postacie import bronie_gladkie_tarcze as TT  # noqa: E402
from swiat.postacie import bronie_gladkie_unique as U  # noqa: E402

_r = L._r
P = TT.P
SKRYPT = os.path.join(TU, "bronie_gladkie_gory_wojownik_blender.py")
ARKUSZE = os.path.join("..", "przedmioty_gory", "sety")                       # względem PACZKA
ARKUSZE_ABS = os.path.join(REPO, "assets", "refs", "przedmioty_gory", "sety")
POLE_BRONI, POLE_TARCZY = (4500, 0, 5400, 900), (5400, 0, 6300, 900)

# rzadkość setu → (pole rzadkosc danych broni i efektów, rzadkość tarczy w tarcze_wdrozenie.json, słowo na planszy)
RZADKOSCI = {"zwykly": ("common", "zwykła", "zwykły"), "rzadki": ("rare", "rzadka", "rzadki"),
             "epicki": ("epic", "epicka", "epik"), "legenda": ("legendary", "legendarna", "legenda")}
# klipy kontroli broni: świat (chód, spoczynek z bronią) i walka; młot bije klipem atak_mlot (D-222)
KLIPY = {"mlot": ("idle_miecz", "chod", "atak", "atak_mlot"),
         "topor": ("idle_miecz", "chod", "atak", "atak_topor"), None: ("idle_miecz", "chod", "atak")}
CIOS = {"mlot": ("atak_mlot", 13), "topor": ("atak_topor", 14), None: ("atak", 10)}

SETY = {
    "gory_legenda_pasterz": {
        "zestaw": "Kamienny Pasterz", "zestaw_en": "Stone Shepherd", "rzadkosc": "legenda", "poziom": 50,
        "bron": "Bijak-Dzwon", "bron_en": "Tolling Maul", "rodzaj": "mlot", "pochylenie": (-9.0, 1.0, 12.0, -15.0),
        # wdrożenie tarczy: w tarcze_gra.py POCHYLENIE_W_LAPIE["mur_kopczykow"] = (-3.0, 16.0), przesunięcie domyślne —
        # wtedy każdy klip walki ≥ +0,05 na gołym kocie i 7 rasach (tarcze_chwyt.kontroluj, 22.12.2026), ziemia ≥ 0
        "tarcza": "mur_kopczykow", "tarcza_pl": "Mur Kopczyków", "tarcza_en": "Cairn Wall",
        "odchylki_tarczy": "rysy na kamieniach pominięte; medalion o 8% większy; spirala bez jaśniejszej kreski w środku",
    },
    "gory_epik_dzwonnik": {
        "zestaw": "Zbroja Dzwonnika", "zestaw_en": "Bellhorn Plate", "rzadkosc": "epicki", "poziom": 48,
        "bron": "Młot-Taran", "bron_en": "Battering Horn", "rodzaj": "mlot", "pochylenie": (0.0, 15.0, -10.0, 20.0),
        "tarcza": "zwiniety_rog", "tarcza_pl": "Zwinięty Róg", "tarcza_en": "Curled Horn",
        "odchylki_tarczy": "poświata pęknięć to efekt w grze, nie tekstura; drobne rysy na zwojach pominięte",
    },
    "gory_rzadki_ratownik": {
        "zestaw": "Ratownik Szczytów", "zestaw_en": "Summit Rescuer", "rzadkosc": "rzadki", "poziom": 45,
        "bron": "Czekan", "bron_en": "Ice Axe", "rodzaj": "topor", "pochylenie": (0.0, 10.0, 0.0, 0.0),
        "tarcza": "lopata_lawinowa", "tarcza_pl": "Łopata Lawinowa", "tarcza_en": "Avalanche Shovel",
        "odchylki_tarczy": "kropki rastra i białe smugi świstu z ikony pominięte; boki szufli mniej wygięte; otwarta miska ku wrogowi",
    },
    "gory_zwykly_baca": {
        "zestaw": "Baca z Hal", "zestaw_en": "Highland Herder", "rzadkosc": "zwykly", "poziom": 43,
        "bron": "Ciupaga", "bron_en": "Herder's Hatchet", "rodzaj": "topor", "pochylenie": (0.0, 10.0, 20.0, -15.0),
        "tarcza": "krazek_sera", "tarcza_pl": "Krążek Sera", "tarcza_en": "Big Cheese",
        "odchylki_tarczy": "dziury są wgłębione, nie na wylot; drobne rysy skórki pominięte",
    },
    "gory_zwykly_narciarz": {
        "zestaw": "Narciarz Żółtodziób", "zestaw_en": "Ski Rookie", "rzadkosc": "zwykly", "poziom": 41,
        "bron": "Miecz z Narty", "bron_en": "Ski Blade", "rodzaj": "miecz", "pochylenie": (0.0, 15.0, 0.0, -15.0), "cios": ("atak", 8),
        "tarcza": "sanki_talerz", "tarcza_pl": "Sanki-Talerz", "tarcza_en": "Saucer Sled",
        "odchylki_tarczy": "poświaty i raster ikony pominięte; połysk rantu z równych pól",
    },
}
BRONIE = {}


def bron(id_):
    def d(f):
        BRONIE[id_] = f
        return f
    return d


# =========================================================================== siatka: wierzchołki, ściany, tony
class Siatka:
    """Zbiera wierzchołki i ściany (z tonem). `na` = kierunek na zewnątrz (wektor): ściana odwróci się sama, gdy trzeba."""

    def __init__(self):
        self.V, self.F, self.T = [], [], []

    def w(self, p):
        self.V.append([float(v) for v in p])
        return len(self.V) - 1

    def s(self, idx, ton, na=None):
        idx = list(idx)
        if na is not None:
            Q = [np.array(self.V[i]) for i in idx]
            n = np.zeros(3)
            for k in range(1, len(Q) - 1):
                n += np.cross(Q[k] - Q[0], Q[k + 1] - Q[0])
            if float(np.dot(n, na)) < 0:
                idx.reverse()
        self.F.append(idx)
        self.T.append(ton)

    def czesc(self, nazwa, ostre=None, przelicz=False, siatka=None):
        d = {"typ": "siatka", "nazwa": nazwa, "wierzch": [[round(v, 5) for v in p] for p in self.V], "sciany": self.F,
             "tony": self.T, "bez_decymacji": True}
        if ostre:
            d["ostre"] = ostre
        if przelicz:
            d["przelicz"] = True
        if siatka:
            d["siatka"] = siatka
        return d


def norm(v):
    v = np.asarray(v, float)
    return v / max(1e-9, float(np.linalg.norm(v)))


class OsObrotu:
    """Bryła obrotowa w dowolnym ustawieniu: profil [(q, r), …] wzdłuż osi (q rośnie w kierunku `os_`), wygładzony;
    `skala` mnoży profil oraz q i r podawane do xyz i s_z_q (droga s i wysokość h są zawsze w studach).
    pkt(kat°, s, h) — punkt na powierzchni w odległości s (łuk profilu od początku), uniesiony o h wzdłuż normalnej."""

    def __init__(self, srodek, os_, zero, profil, gladko=3, skala=1.0):
        self.k = float(skala)
        self.c, self.D = np.asarray(srodek, float), norm(os_)
        self.Z = norm(np.asarray(zero, float) - np.dot(zero, self.D) * self.D)          # kąt 0°
        self.Y = np.cross(self.D, self.Z)                                               # kąt 90°
        Q = BG.przepr(BG.chaikin(np.asarray(profil, float) * self.k, gladko), 0.004)
        self.Q = Q
        self.S = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        t = np.gradient(Q, axis=0)
        t /= np.maximum(1e-9, np.linalg.norm(t, axis=1))[:, None]
        self.N = np.stack([-t[:, 1], t[:, 0]], 1)                                        # (dq, dr) → normalna na zewnątrz

    def qr(self, s):
        return np.array([np.interp(s, self.S, self.Q[:, i]) for i in (0, 1)])

    def n(self, s):
        return norm([np.interp(s, self.S, self.N[:, i]) for i in (0, 1)])

    def s_z_q(self, q):
        return float(np.interp(q * self.k, self.Q[:, 0], self.S))

    def kier(self, kat):
        a = math.radians(kat)
        return math.cos(a) * self.Z + math.sin(a) * self.Y

    def pkt(self, kat, s, h=0.0):
        q, r = self.qr(s) + self.n(s) * h
        return self.c + self.D * q + self.kier(kat) * max(0.0, r)

    def xyz(self, kat, q, r):
        return self.c + self.D * q * self.k + self.kier(kat) * r * self.k

    def norm3(self, kat, s):
        nq, nr = self.n(s)
        return self.D * nq + self.kier(kat) * nr


def walec(osb, kolumny, pierscienie, ton, zamknij=(False, False), odwrotnie=False):
    """Siatka obrotowa: kolumny (kąty °), pierścienie [(q, r), …], ton(i pierścienia, j kolumny) → klucz albo
    (znak, a, b): kwadrat przecięty przekątną („/” albo „\\”) na dwa trójkąty w dwóch tonach. zamknij = (początek,
    koniec): wachlarz do osi. odwrotnie = ściany patrzą do osi (wnętrze)."""
    m, nk = Siatka(), len(kolumny)
    R = [[m.w(osb.xyz(k, q, r)) for k in kolumny] for q, r in pierscienie]
    zn = -1.0 if odwrotnie else 1.0

    def kier(i, j):
        (q0, r0), (q1, r1) = pierscienie[i], pierscienie[i + 1]
        d = norm([q1 - q0, r1 - r0])
        k0, k1 = kolumny[j], kolumny[(j + 1) % nk]
        k = (k0 + (k1 if k1 > k0 else k1 + 360.0)) / 2.0
        return zn * (osb.kier(k) * d[0] - osb.D * d[1])
    for i in range(len(pierscienie) - 1):
        for j in range(nk):
            j2 = (j + 1) % nk
            a, b, c, d = R[i][j], R[i][j2], R[i + 1][j2], R[i + 1][j]
            t, na = ton(i, j), kier(i, j)
            if isinstance(t, tuple):
                if t[0] == "/":
                    m.s((a, b, c), t[1], na)
                    m.s((a, c, d), t[2], na)
                else:
                    m.s((a, b, d), t[1], na)
                    m.s((b, c, d), t[2], na)
            else:
                m.s((a, b, c, d), t, na)
    for ktory, i, z in ((0, 0, -1.0), (1, len(pierscienie) - 1, 1.0)):
        if zamknij[ktory]:
            c = m.w(osb.xyz(0.0, pierscienie[i][0], 0.0))
            for j in range(nk):
                m.s((R[i][j], R[i][(j + 1) % nk], c), ton(max(0, i - 1) if ktory else 0, j), osb.D * z * zn)
    return m


# =========================================================================== śnieg
SNIEG = {"snieg": "FFFFFF", "snieg_b": "EFF7FC", "snieg_c": "D2E6F4", "snieg_cc": "ABCEE6"}
# przekrój śniegu: wnętrze jako ułamek drogi do brzegu, brzeg jako wałek (odległość od brzegu i wysokość w grubościach)
SNIEG_WNETRZE = ((0.0, 0.96), (0.45, 1.0), (0.85, 1.04))
SNIEG_BRZEG = ((0.95, 1.06, "snieg"), (0.48, 0.96, "snieg"), (0.16, 0.70, "snieg_b"), (0.0, 0.34, "snieg_c"),
               (0.08, -0.14, "snieg_cc"))


def czapa_sniegu(osb, brzeg, grub, n=36, s0=0.0, faza=0.0, falowanie=0.05, ziarno=3, zawijas=0.2):
    """Śnieżna czapa na bryle obrotowej: od osi (albo pierścienia s0) do brzegu brzeg(kąt) → droga s; brzeg to gruby,
    zaokrąglony wałek, niebieskawy od spodu (tony jak na ikonie). Jęzory są grubsze od reszty (zawijas)."""
    m = Siatka()
    kat = [faza + 360.0 * j / n for j in range(n)]
    rng = np.random.default_rng(ziarno)
    a = rng.uniform(0, 2 * math.pi, 4)
    B_ = np.array([brzeg(k) for k in kat])
    gr = grub * (1.0 + zawijas * (B_ - B_.min()) / max(1e-6, np.ptp(B_)) * 0.6)

    def rzad(f_s, h):
        w = []
        for k, b, g in zip(kat, B_, gr):
            t = math.radians(k)
            fal = 1.0 + falowanie * (math.sin(2 * t + a[0]) * 0.6 + math.sin(3 * t + a[1]) * 0.4)
            w.append((k, max(f_s(b, g), 1e-4), g * h * (fal if h > 0.5 else 1.0)))
        return w
    R = [rzad(lambda b, g, u=u: s0 + (b - 1.05 * g - s0) * u, h) for u, h in SNIEG_WNETRZE]
    R += [rzad(lambda b, g, x=x: b - x * g, h) for x, h, _t in SNIEG_BRZEG]
    tony = ["snieg"] * len(SNIEG_WNETRZE) + [t for _x, _h, t in SNIEG_BRZEG[1:]]
    W = [[m.w(osb.pkt(*q)) for q in w] for w in R]
    for i in range(len(R) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            k, s = kat[j] + 180.0 / n, max(R[i][j][1], 0.02)
            ds = R[i + 1][j][1] - R[i][j][1]
            dh = R[i + 1][j][2] - R[i][j][2]
            styczna = norm(osb.pkt(k, s + 0.01) - osb.pkt(k, max(s - 0.01, 0.0)))
            m.s((W[i][j], W[i][j2], W[i + 1][j2], W[i + 1][j]), tony[i], osb.norm3(k, s) * ds - styczna * dh)
    return m


def zacieki(baza, lista):
    """Brzeg śniegu: baza + zaokrąglone jęzory [(kąt °, długość, półszerokość °), …] → funkcja(kąt)."""
    def f(k):
        w = baza
        for c, d, s in lista:
            x = ((k - c + 180.0) % 360.0) - 180.0
            w += d * math.exp(-abs(x / s) ** 2.2)
        return w
    return f


# =========================================================================== świecące pęknięcie po powierzchni obrotowej
def _obrys_zygzaka(U_, W_):
    """Lewy i prawy brzeg łamanej o zadanych półszerokościach (złącza ucięte na 1,7 szerokości)."""
    U_ = np.asarray(U_, float)
    n = len(U_)
    lewy, prawy = [], []
    for i in range(n):
        d0 = norm(U_[i] - U_[i - 1]) if i else norm(U_[1] - U_[0])
        d1 = norm(U_[i + 1] - U_[i]) if i < n - 1 else d0
        n0, n1 = np.array([-d0[1], d0[0]]), np.array([-d1[1], d1[0]])
        m = norm(n0 + n1)
        k = min(1.7, 1.0 / max(0.35, float(np.dot(m, n0))))
        lewy.append(U_[i] + m * W_[i] * k)
        prawy.append(U_[i] - m * W_[i] * k)
    return lewy, prawy


def pekniecie(osb, r0, linia, szer, ton_brzegu, wys=0.02, brzeg=0.02, zar=None, krok=0.09, glebia=-0.012):
    """Zygzak na bryle obrotowej: linia [(kąt °, q), …], szer = półszerokości. Zwraca (ciemny skośny brzeg, neon, żar) —
    trzy Siatki bez nakładania warstw; żar = jaśniejszy środek (ułamek szerokości na punkt)."""
    U_ = [np.array([math.radians(k) * r0, q]) for k, q in linia]
    lewy, prawy = _obrys_zygzaka(U_, szer)
    zar = zar or [0.0] * len(linia)
    lz = [c + (l_ - c) * z for c, l_, z in zip(U_, lewy, zar)]
    pz = [c + (p_ - c) * z for c, p_, z in zip(U_, prawy, zar)]
    lb, pb = _obrys_zygzaka(U_, [w + brzeg for w in szer])
    # końce brzegu wysunięte poza końce neonu
    for i, j in ((0, 1), (-1, -2)):
        d = norm(U_[i] - U_[j]) * brzeg
        lb[i], pb[i] = lb[i] + d, pb[i] + d

    def na_bryle(u, h):
        return osb.pkt(math.degrees(u[0] / r0), osb.s_z_q(u[1]), h)
    M, N, Z = Siatka(), Siatka(), Siatka()

    def rzad(t0, i):
        f = lambda A: A[i] + (A[i + 1] - A[i]) * t0
        return [f(np.array(X)) for X in (lb, lewy, lz, pz, prawy, pb)]
    for i in range(len(U_) - 1):
        n = max(1, int(math.ceil(np.linalg.norm(U_[i + 1] - U_[i]) / krok)))
        for k in range(n):
            a, b = rzad(k / n, i), rzad((k + 1) / n, i)
            sr = (a[2] + b[3]) / 2.0
            na = osb.norm3(math.degrees(sr[0] / r0), osb.s_z_q(sr[1]))
            hs = (glebia, wys, wys, wys, wys, glebia)
            pa, pb_ = [na_bryle(u, h) for u, h in zip(a, hs)], [na_bryle(u, h) for u, h in zip(b, hs)]
            for S_, p, ton in ((M, 0, ton_brzegu), (N, 1, "neon"), (Z, 2, "neon2"), (N, 3, "neon"), (M, 4, ton_brzegu)):
                q = [pa[p], pa[p + 1], pb_[p + 1], pb_[p]]
                pole = np.linalg.norm(np.cross(q[2] - q[0], q[3] - q[1]))
                if pole < 1e-7:
                    continue
                S_.s([S_.w(v) for v in q], ton, na)
    for i in (0, -1):                                                                  # zamknięcie końców brzegu
        q = [na_bryle(lb[i], glebia), na_bryle(lewy[i], wys), na_bryle(prawy[i], wys), na_bryle(pb[i], glebia)]
        na = osb.norm3(math.degrees(U_[i][0] / r0), osb.s_z_q(U_[i][1]))
        M.s([M.w(v) for v in q], ton_brzegu, na)
    return M, N, Z


# =========================================================================== wstęga, poduszka, rant
def wstega(pkt, szer, grub, bok, ton, ton_c, wciecie=0.06):
    """Płaska wstążka z grubością: środek pkt, półszerokości szer (lista), kierunek szerokości `bok`; na końcu wcięcie
    w jaskółczy ogon. Dwa tony: lico i spód."""
    m = Siatka()
    Q = [np.asarray(p, float) for p in pkt]
    b = norm(bok)
    prz = []
    for i, c in enumerate(Q):
        t = norm(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)])
        bb = norm(b - np.dot(b, t) * t)
        nn = np.cross(t, bb)
        sr = c - t * (wciecie if i == len(Q) - 1 else 0.0)
        prz.append(([m.w(c - bb * szer[i] + nn * grub), m.w(sr + nn * grub), m.w(c + bb * szer[i] + nn * grub)],
                    [m.w(c - bb * szer[i] - nn * grub), m.w(sr - nn * grub), m.w(c + bb * szer[i] - nn * grub)], bb, nn, t))
    for a, c in zip(prz[:-1], prz[1:]):
        for k in (0, 1):
            m.s((a[0][k], a[0][k + 1], c[0][k + 1], c[0][k]), ton, a[3])
            m.s((a[1][k], a[1][k + 1], c[1][k + 1], c[1][k]), ton_c, -a[3])
        m.s((a[0][0], a[1][0], c[1][0], c[0][0]), ton_c, -a[2])
        m.s((a[0][2], a[1][2], c[1][2], c[0][2]), ton_c, a[2])
    g, d, _b, _n, t = prz[-1]
    for k in (0, 1):
        m.s((g[k], g[k + 1], d[k + 1], d[k]), ton_c, t)
    return m


def poduszka(m, obrys, z0, wys, c, tony, wklesla=(0.35, 0.72), dno=0.012, sr_y=0.0, z_fn=None, szczyt=1.06):
    """Miękka bryłka na płaszczyźnie tarczy (kamień, kępka mchu) w Siatce m: obrys [(x, y), …] przeciwnie do zegara,
    faza szeroka na c, wysokość wys nad z0. tony = (jasny, baza, cień): góra fazy jasna, dół w cieniu; lico: środek
    wachlarza przesunięty o sr_y (ujemny = cień zajmuje węższy pas na dole)."""
    O = np.asarray(obrys, float)
    if float(np.sum(O[:, 0] * np.roll(O[:, 1], -1) - np.roll(O[:, 0], -1) * O[:, 1])) < 0:
        O = O[::-1]
    n = len(O)
    sr = O.mean(0)
    hx, hy = np.ptp(O[:, 0]) / 2, np.ptp(O[:, 1]) / 2
    c = min(c, hx * 0.6, hy * 0.6)
    zf = z_fn or (lambda x, y: z0)

    def pier(ile, h):
        k = np.array([(hx - ile) / hx, (hy - ile) / hy])
        Q = sr + (O - sr) * k
        return [m.w(P(x, y, zf(x, y) + h)) for x, y in Q], Q
    R = [pier(0.0, -dno), pier(c * wklesla[0], wys * wklesla[1]), pier(c, wys)]
    for (A, Qa), (B, _q) in zip(R[:-1], R[1:]):
        for i in range(n):
            j = (i + 1) % n
            e = Qa[j] - Qa[i]
            nx, ny = norm([e[1], -e[0]])
            ton = tony[0] if ny > 0.35 else (tony[2] if ny < -0.2 else tony[1])
            m.s((A[i], A[j], B[j], B[i]), ton, (nx, ny, 0.6))
    A, Qa = R[-1]
    cs = sr + np.array([0.0, sr_y * hy])
    v = m.w(P(cs[0], cs[1], zf(*cs) + wys * szczyt))
    for i in range(n):
        j = (i + 1) % n
        e = Qa[j] - Qa[i]
        ny = norm([e[1], -e[0]])[1]
        m.s((A[i], A[j], v), tony[2] if ny < -0.45 else (tony[0] if ny > 0.8 and len(tony) > 3 else tony[1]), (0, 0, 1))


def rant_elipsy(A, B, prz, ton, n=48):
    """Obręcz elipsy (półosie A, B zewnętrznej krawędzi): przekrój prz = [(d, z), …], d wzdłuż normalnej elipsy
    (ujemne = do środka); ton(i odcinka, kąt środka °)."""
    m = Siatka()
    kol = []
    for j in range(n):
        a = 2 * math.pi * j / n
        p = np.array([A * math.cos(a), B * math.sin(a)])
        nn = norm([math.cos(a) / A, math.sin(a) / B])
        kol.append(([m.w(P(*(p + nn * d), z)) for d, z in prz], nn))
    for j in range(n):
        (a, na), (b, nb) = kol[j], kol[(j + 1) % n]
        sr = norm(na + nb)
        for i in range(len(prz) - 1):
            dd, dz = prz[i + 1][0] - prz[i][0], prz[i + 1][1] - prz[i][1]
            m.s((a[i], b[i], b[i + 1], a[i + 1]), ton(i, 360.0 * (j + 0.5) / n), (sr[0] * dz, sr[1] * dz, -dd))
    return m


def snieg_na_rancie(A, B, od, do, zewn, wewn, z_rantu, n=26):
    """Gruba śnieżna czapa przewieszona przez rant tarczy (elipsa A, B) od kąta `od` do `do` (°): zewn(t), wewn(t) —
    ile wystaje nad rant i jak nisko wisi po stronie lica (t 0–1); końce zaokrąglone, dolny brzeg wywinięty."""
    m = Siatka()
    #        (d względem: + zewn, − wewn),      z,                 ton odcinka do następnego punktu
    prz = ((("w", 0.55), z_rantu * 0.62, "snieg_cc"), (("w", 0.94), z_rantu + 0.012, "snieg_cc"),
           (("w", 1.0), z_rantu + 0.042, "snieg_c"), (("w", 0.88), z_rantu + 0.072, "snieg_c"),
           (("w", 0.66), z_rantu + 0.092, "snieg_b"), (("w", 0.44), z_rantu + 0.098, "snieg"), (("w", 0.1), z_rantu + 0.094, "snieg"),
           (("z", 0.55), z_rantu + 0.06, "snieg"), (("z", 0.95), z_rantu * 0.75, "snieg"),
           (("z", 0.85), 0.0, "snieg_b"), (("z", 0.2), -0.045, "snieg_c"), (("w", 0.35), -0.035, "snieg_cc"))
    kol = []
    for j in range(n + 1):
        t = j / float(n)
        a = math.radians(od + (do - od) * t)
        p, nn = np.array([A * math.cos(a), B * math.sin(a)]), norm([math.cos(a) / A, math.sin(a) / B])
        e = (1.0 - abs(2 * t - 1) ** 5.0) ** 0.5
        zc, dc = z_rantu * 0.55, -0.055
        w = []
        for (strona, u), z, _ton in prz:
            d = zewn(t) * u if strona == "z" else -wewn(t) * u
            w.append(m.w(P(*(p + nn * (dc + (d - dc) * e)), zc + (z - zc) * e)))
        kol.append(w)
    k = len(prz)
    for a, b in zip(kol[:-1], kol[1:]):
        for i in range(k):
            m.s((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]), prz[i][2])
    return m


def przejscie(nazwa, kolory, n):
    """Paleta <nazwa>_0 … <nazwa>_n−1: łagodne przejście przez podane kolory."""
    C = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in kolory], float)
    x = np.linspace(0, len(kolory) - 1, n)
    return {"%s_%d" % (nazwa, k): "%02X%02X%02X" % tuple(int(round(np.interp(v, range(len(kolory)), C[:, i]))) for i in range(3))
            for k, v in enumerate(x)}


def widok_osi(gora, przod):
    """Obrót ujęcia (Roblox, °), po którym oś +Y broni patrzy w kierunku `gora`, a −X (kielich dzwonu) możliwie w `przod`
    (kamera stoi na +Z)."""
    from swiat.postacie.biblioteka.postac import katy_z_macierzy
    y = norm(gora)
    mx = norm(np.asarray(przod, float) - np.dot(przod, y) * y)
    x = -mx
    return tuple(round(v, 2) for v in katy_z_macierzy(np.stack([x, y, np.cross(x, y)], 1).tolist()))


def opis_broni(id_, paleta, czesci, budzet, ujecia, siatki=None, efekty=None):
    d = {"id": id_, "klucz": id_, "paleta": paleta, "budzet": budzet, "czesci": czesci, "zaczep": "RightGripAttachment",
         "skala_px": 1.0, "ujecia": ujecia, "siatki": dict({id_: {"budzet": budzet}}, **(siatki or {}))}
    s = SETY[id_]
    ef = efekty or L.efekty_wzor(id_, s["bron"], s["zestaw"], "wojownik", "FFFFFF", "FFFFFF", "", {}, {}, 0.5)
    ef["rzadkosc"] = RZADKOSCI[s["rzadkosc"]][0]
    d["efekty"] = ef
    return d


# =========================================================================== KAMIENNY PASTERZ: Bijak-Dzwon
BLEKIT, BLEKIT2 = "2FE3EE", "D9FFFF"
DZWON_Y, DZWON_F = 1.11, 0.885     # środek dzwonu nad chwytem, skala dzwonu (większy wchodzi w głowę przy zamachu)
DZWON = [(0.0, 0.0), (0.0, 0.10), (0.02, 0.19), (0.07, 0.275), (0.15, 0.33), (0.26, 0.35), (0.42, 0.355), (0.58, 0.362),
         (0.72, 0.378), (0.84, 0.408), (0.94, 0.452), (1.0, 0.488)]          # (q od korony, promień): płaszcz do rowka nad wargą


@bron("gory_legenda_pasterz")
def bijak_dzwon():
    """Bijak-Dzwon: obuch to brązowy dzwon na boku, nabity na drzewce (kielich ku −X — w spoczynku w dół, jak na szkicu
    na kocie; korona ku +X). Płaszcz z beczką i rozszerzonym kielichem, gruba warga z wałkiem, wnęka i serce na
    trzonku. Pęknięcie idzie zygzakiem dookoła (wierzchołki z ikony), śnieg wisi z korony jęzorami, na wystającym końcu
    drzewca druga mała czapa. Ciemne drewno ze słojami, tuleja i skuwka z brązu, czerwona wstążka z dwoma ogonami."""
    KQ = 0.60                                                  # w tym miejscu osi dzwonu przechodzi drzewce
    F = DZWON_F
    dz = OsObrotu((KQ * F, DZWON_Y, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), DZWON, skala=F)
    cz = []

    # --- płaszcz: 36 kolumn, smugi światła i cienia jako pasy ścian ze skośnymi końcami
    kol = [10.0 * j for j in range(36)]
    pier = [tuple(dz.qr(dz.s_z_q(q)) / F) for q in (0.12, 0.2, 0.3, 0.42, 0.55, 0.68, 0.79, 0.88, 0.95)] + [(1.0, 0.483)]
    #        kolumna: (pierwszy, ostatni rząd, ton, koniec: „/” albo „\\” = ku środkowi smugi)
    smugi = {2: (0, 7, "braz_j", "/"), 3: (0, 7, "braz_j", "\\"), 5: (0, 4, "braz_j", "/"),
             8: (1, 6, "braz_c", "/"), 9: (0, 7, "braz_c", "\\"),
             14: (0, 6, "braz_j", "/"), 15: (0, 6, "braz_j", "\\"), 19: (0, 7, "braz_c", "/"), 20: (0, 5, "braz_c", "\\"),
             23: (0, 7, "braz_j", "/"), 24: (0, 7, "braz_j", "\\"), 26: (0, 4, "braz_j", "/"),
             30: (0, 7, "braz_c", "/"), 31: (0, 6, "braz_c", "\\"), 34: (0, 5, "braz_j", "/")}

    def ton_p(i, j):
        if j in smugi:
            k0, k1, ton, kon = smugi[j]
            if i == k1:
                return (kon, ton, "braz")
            if k0 <= i < k1:
                return ton
        return "braz"
    cz.append(walec(dz, kol, pier, ton_p).czesc("plaszcz dzwonu"))
    # --- warga: rowek, wałek, gruba krawędź, wnęka z dnem
    warga = [(1.0, 0.483), (1.012, 0.478), (1.03, 0.515), (1.06, 0.54), (1.10, 0.545), (1.135, 0.527), (1.15, 0.492),
             (1.145, 0.425), (1.115, 0.40), (0.95, 0.345), (0.80, 0.29)]
    tony_w = ["braz_cc", "braz_c", "braz", "braz_jj", "braz_j", "braz", "miedz", "miedz_c", "wneka", "wneka"]

    def ton_w(i, j):
        if i in (3, 4) and j % 12 in (2, 3, 4):                  # błysk na wardze, skośnie ścięty
            return {2: ("/", "blysk", tony_w[i]), 3: "blysk", 4: ("/", tony_w[i], "blysk")}[j % 12]
        if i == 4 and j % 12 in (8, 9, 10):
            return "braz"
        return tony_w[i]
    cz.append(walec(dz, kol, warga, ton_w).czesc("warga i wneka"))
    dno = Siatka()
    c = dno.w(dz.xyz(0, 0.795, 0.0))
    R = [dno.w(dz.xyz(k, 0.80, 0.29)) for k in kol[::2]]
    for j in range(len(R)):
        dno.s((R[j], R[(j + 1) % len(R)], c), "wneka", dz.D)
    cz.append(dno.czesc("dno wneki"))
    # --- serce: trzonek i kula, zawieszone na osi
    serce = [(0.79, 0.035), (0.92, 0.032), (0.945, 0.075), (0.975, 0.118), (1.03, 0.142), (1.085, 0.13), (1.13, 0.085)]
    cz.append(walec(dz, [30.0 * j for j in range(12)], serce,
                    lambda i, j: "wneka_c" if i == 0 else ("serce_c" if i >= 4 or j in (6, 7, 8, 9) else
                                                           ("braz_jj" if i == 3 and j in (1, 2) else "serce")),
                    (False, True)).czesc("serce"))
    # --- korona: szyjka i gałka wystająca ze śniegu
    galka = [(0.05, 0.10), (-0.075, 0.085), (-0.10, 0.10), (-0.135, 0.128), (-0.18, 0.13), (-0.222, 0.102), (-0.248, 0.052)]
    cz.append(walec(dz, [30.0 * j for j in range(12)], galka,
                    lambda i, j: "braz_c" if i < 2 or j in (7, 8) else ("blysk" if i == 4 and j == 2 else
                                                                       ("braz_j" if i >= 3 else "braz")),
                    (False, True), odwrotnie=True).czesc("galka korony"))
    # --- śnieg na koronie (jęzory z ikony: dwa długie z boków, krótkie pośrodku)
    brzeg = zacieki(0.33, [(-78, 0.20, 21), (-30, 0.05, 15), (6, 0.16, 17), (44, 0.05, 14), (78, 0.14, 18),
                           (126, 0.20, 20), (168, 0.08, 15), (204, 0.17, 19), (244, 0.06, 15)])
    cz.append(czapa_sniegu(dz, lambda k: brzeg(k) * F, 0.092, n=48, s0=0.065).czesc("snieg na dzwonie"))

    # --- drzewce: ciemne drewno ze słojami, koniec wystaje nad dzwon
    dr = OsObrotu((0, 0, 0), (0, 1, 0), (0, 0, 1), [(-0.6, 0.095), (1.7, 0.095)])
    rk = [30.0 * j for j in range(12)]
    prd = [(-0.34, 0.099), (-0.27, 0.101), (-0.19, 0.10), (-0.10, 0.098), (0.0, 0.099), (0.14, 0.097), (0.28, 0.098), (0.70, 0.1)]
    #        kolumna: (pierwszy, ostatni rząd, ton) — słój ze szpicem na obu końcach
    sloje = {1: (0, 3, "drewno_c"), 2: (3, 6, "drewno_j"), 4: (0, 4, "drewno_j"), 5: (2, 5, "drewno_c"), 7: (0, 3, "drewno_c"),
             8: (1, 5, "drewno_j"), 10: (2, 6, "drewno_c"), 11: (0, 3, "drewno_j")}

    def ton_d(i, j):
        if j in sloje:
            k0, k1, ton = sloje[j]
            if i == k0:
                return ("/", "drewno", ton)
            if i == k1:
                return ("\\", ton, "drewno")
            if k0 < i < k1:
                return ton
        return "drewno"
    cz.append(walec(dr, rk, prd, ton_d).czesc("drzewce"))
    y1 = DZWON_Y + 0.25
    koniec = [(y1, 0.115), (y1 + 0.20, 0.122), (y1 + 0.235, 0.11), (y1 + 0.255, 0.075)]
    cz.append(walec(dr, rk, koniec, lambda i, j: "drewno_j" if j in (2, 3, 9) else ("drewno_c" if j in (5, 6, 11) else "drewno"),
                    (False, True)).czesc("koniec drzewca"))
    # czapa śniegu na końcu drzewca: przechylona ku koronie dzwonu, z jednym jęzorem
    kp = OsObrotu((0.04, y1 + 0.30, 0.0), (-0.45, -0.9, 0.0), (0, 0, 1),
                  [(0.0, 0.0), (0.0, 0.07), (0.03, 0.118), (0.09, 0.132), (0.35, 0.132)])
    cz.append(czapa_sniegu(kp, zacieki(0.165, [(25, 0.08, 30), (150, 0.09, 32), (270, 0.08, 34)]), 0.055,
                           n=20, s0=0.0, ziarno=8).czesc("snieg na drzewcu"))

    # --- okucia z brązu: skuwka na dole, tuleja z kołnierzem pod dzwonem
    def okucie(nazwa, prof, tony, n=16, zamk=(True, False)):
        def t(i, j):
            if tony[i] in ("braz", "braz_j") and j % 8 in (1, 2):
                return "blysk" if tony[i] == "braz_j" and j % 8 == 1 else "braz_j"
            if tony[i] == "braz" and j % 8 in (5, 6):
                return "braz_c"
            return tony[i]
        return walec(dr, [360.0 * j / n for j in range(n)], prof, t, zamk).czesc(nazwa)
    cz.append(okucie("skuwka", [(-0.485, 0.07), (-0.472, 0.102), (-0.435, 0.122), (-0.355, 0.124), (-0.335, 0.116),
                                (-0.326, 0.142), (-0.29, 0.145), (-0.268, 0.13), (-0.263, 0.09)],
                     ["braz_c", "braz", "braz", "braz_c", "braz_cc", "braz_j", "braz_j", "braz_c"]))
    cz.append(okucie("tuleja", [(0.53, 0.09), (0.535, 0.15), (0.555, 0.178), (0.59, 0.182), (0.615, 0.165), (0.63, 0.158),
                                (0.80, 0.168)],
                     ["braz_c", "braz_c", "braz_j", "braz_c", "braz_cc", "braz"], zamk=(False, False)))

    # --- czerwona wstążka: owinięcie z trzech zwojów, węzeł i dwa ogony po stronie kielicha
    ow = []
    for k in range(3):
        y = 0.29 + 0.068 * k
        ow += [(y, 0.104), (y + 0.012, 0.128), (y + 0.034, 0.136), (y + 0.056, 0.128)]
    ow.append((0.29 + 0.068 * 3, 0.104))
    m = walec(dr, rk, ow, lambda i, j: {0: "wstazka_c", 1: "wstazka", 2: "wstazka_j" if j % 6 in (1, 2) else "wstazka",
                                       3: "wstazka_c"}[i % 4])
    for v in m.V:                                              # zwoje lekko skośne, jak owinięte ręką
        v[1] += 0.24 * v[0] + 0.08 * v[2]
    cz.append(m.czesc("owiniecie wstazki"))
    for nazwa, pts, sz, bok in (
            ("ogon wstazki 1", [(-0.10, 0.38, 0.05), (-0.145, 0.355, 0.085), (-0.19, 0.32, 0.09), (-0.24, 0.29, 0.07),
                                (-0.285, 0.255, 0.07), (-0.33, 0.21, 0.10)], [0.035, 0.05, 0.058, 0.062, 0.066, 0.072], (0.15, 1, 0.25)),
            ("ogon wstazki 2", [(-0.10, 0.37, -0.03), (-0.14, 0.32, -0.075), (-0.185, 0.255, -0.09), (-0.225, 0.195, -0.07),
                                (-0.265, 0.13, -0.07)], [0.035, 0.05, 0.056, 0.06, 0.066], (0.5, 1, -0.2))):
        cz.append(wstega(pts, sz, 0.011, bok, "wstazka", "wstazka_c", 0.06).czesc(nazwa, ostre=50))
    cz.append({"typ": "obrot", "nazwa": "wezel", "profil": BB.kula(0.072, 6), "srodek": [-0.135, 0.375, 0.012], "segm": 9,
               "skala": (0.62, 1.0, 1.05), "ton": "wstazka", "tony": [{"ton": "wstazka_j", "ny": [0.5, 1.0]},
                                                                    {"ton": "wstazka_c", "ny": [-1.0, -0.4]}],
               "bez_decymacji": True})

    # --- pęknięcie dookoła: przód z ikony, tył z odmianą; pod tuleją (kąt −90°) schodzą się oba końce
    #    kąt 0° = przód (+Z), 90° = −… strona końca drzewca (+Y wypada przy znaku osi — patrz PRZÓD niżej)
    zn = 1.0 if dz.kier(90.0)[1] > 0 else -1.0                 # kąt 90° ma być po stronie końca drzewca
    glowna = [(-97, 0.70), (-70, 0.50), (-43, 0.575), (-22, 0.60), (-9, 0.45), (-3, 0.335), (26, 0.54), (56, 0.44),
              (94, 0.42), (120, 0.35), (140, 0.56), (170, 0.40), (184, 0.345), (194, 0.52), (206, 0.62), (228, 0.50),
              (246, 0.60), (263, 0.70)]
    pol = [0.022, 0.036, 0.034, 0.048, 0.048, 0.04, 0.038, 0.034, 0.034, 0.032, 0.036, 0.034, 0.038, 0.048, 0.044, 0.034,
           0.034, 0.022]
    zar = [0.0, 0.0, 0.25, 0.5, 0.5, 0.25, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.25, 0.5, 0.45, 0.0, 0.0, 0.0]
    odnogi = [([(-20, 0.60), (-16, 0.71), (-4, 0.80)], [0.036, 0.022, 0.002]),
              ([(-3, 0.36), (-7, 0.27)], [0.026, 0.002]),
              ([(26, 0.52), (35, 0.62)], [0.028, 0.002]),
              ([(140, 0.55), (149, 0.67)], [0.028, 0.002]),
              ([(204, 0.61), (209, 0.72), (221, 0.80)], [0.034, 0.02, 0.002])]
    neon, zarzy = [], []
    for k, (lin, sz, za) in enumerate([(glowna, pol, zar)] + [(a, b, None) for a, b in odnogi]):
        M, N, Z = pekniecie(dz, 0.36, [(zn * a, q) for a, q in lin], sz, "peknie", zar=za, wys=0.02 if k == 0 else 0.0185)
        cz.append(M.czesc("brzeg pekniecia %d" % k, ostre=30))
        neon.append(N.czesc("pekniecie %d" % k))
        if Z.F:
            zarzy.append(Z.czesc("zar %d" % k))
    cz += L.swiec(neon, "Swiec_Pekniecie") + L.swiec(zarzy, "Swiec_Zar")

    paleta = dict(SNIEG, **{
        "braz": "D2924A", "braz_j": "E6AE66", "braz_jj": "F2C988", "blysk": "FFEBC2", "braz_c": "B5733F", "braz_cc": "74402A",
        "miedz": "B96D48", "miedz_c": "8A4A36", "wneka": "7C443A", "wneka_c": "552C2D", "serce": "F2B06A",
        "serce_c": "C27C48", "drewno": "5E3A3C", "drewno_j": "7C5550", "drewno_c": "412529", "wstazka": "D93A3A",
        "wstazka_j": "F2645A", "wstazka_c": "96212A", "peknie": "2B4A57", "neon": BLEKIT, "neon2": BLEKIT2})
    kiel = dz.xyz(0, 1.1, 0.0)
    ef = L.efekty_wzor(
        "gory_legenda_pasterz", "Bijak-Dzwon", "Kamienny Pasterz", "wojownik", "55E6F2", "DDFBFF", "aura,puls,smuga,krytyk",
        {"Efekt_Orbita": L.zaczep(kiel, (0, 0, 90), "środek kielicha dzwonu; wybuch krytyka (śnieg i błękitne iskry, dźwięk dzwonu)"),
         "Efekt_Iskry": L.zaczep(dz.pkt(zn * -10, dz.s_z_q(0.5), 0.06), (0, 0, 0), "pęknięcie: błękitne iskry (aura)"),
         "Efekt_Smuga0": L.zaczep(dz.xyz(0, -0.2, 0.0), (0, 0, 0), "gałka korony"),
         "Efekt_Smuga1": L.zaczep(dz.xyz(0, 1.12, 0.0), (0, 0, 0), "krawędź kielicha")},
        {"Swiec_Pekniecie": {"neon": BLEKIT, "puls": 0.7}, "Swiec_Zar": {"neon": BLEKIT2, "puls": 0.4}}, 0.6)
    ujecia = [{"nazwa": "przod", "obrot": widok_osi((0.9, 0.39, 0.06), (0.40, -0.80, 0.44)), "kamera": (0.0, 0.0, 1.0)},
              {"nazwa": "bok", "obrot": widok_osi((-0.8, 0.5, -0.2), (-0.35, -0.8, 0.2)), "kamera": (0.0, 0.05, 1.0)},
              {"nazwa": "trzy_czwarte", "obrot": widok_osi((0.35, 0.92, -0.1), (-0.78, 0.05, 0.62)), "kamera": (0.0, 0.0, 1.0)}]
    return opis_broni("gory_legenda_pasterz", paleta, cz, 4400, ujecia,
                      {"Swiec_Pekniecie": {"budzet": 700, "neon": BLEKIT}, "Swiec_Zar": {"budzet": 200, "neon": BLEKIT2}}, ef)


# =========================================================================== KAMIENNY PASTERZ: Mur Kopczyków
RANT_N = 10                       # stopnie przejścia barwy rantu (złoto u góry → miedź u dołu)
KT = 0.0019                       # stud na piksel arkusza (pole tarczy 900 px)
KAMIENIE = (                      # prostokąty kamieni z ikony (x0, x1, y0, y1) w pikselach pola tarczy, rzędami od góry
    (362, 476, 160, 194), (312, 366, 191, 222), (368, 526, 188, 223), (528, 584, 197, 218), (279, 478, 225, 262),
    (480, 614, 219, 255), (258, 389, 262, 304), (391, 533, 258, 299), (536, 648, 254, 305), (240, 467, 306, 350),
    (470, 664, 301, 350), (225, 408, 354, 396), (411, 446, 352, 380), (449, 612, 352, 386), (615, 680, 353, 385),
    (222, 372, 398, 432), (540, 680, 388, 427), (218, 268, 436, 520), (271, 345, 434, 520), (563, 682, 430, 474),
    (563, 630, 477, 522), (632, 684, 475, 519), (222, 366, 522, 560), (548, 682, 523, 564), (238, 437, 564, 630),
    (440, 664, 567, 626), (252, 358, 631, 668), (360, 516, 629, 670), (519, 662, 628, 662), (274, 492, 671, 720),
    (495, 640, 665, 708), (330, 480, 723, 752), (483, 600, 711, 752), (390, 545, 755, 782))


@TT.tarcza("mur_kopczykow")
def mur_kopczykow():
    """Mur Kopczyków: wysoki owal — 34 płaskie kamienie z ikony (położenie i wielkość każdego odczytane z arkusza), każdy
    osobną zaokrągloną bryłką w jednym z trzech odcieni łupka, ciemne spoiny głębiej; gruby brązowy rant (złoty u góry,
    miedziany u dołu), pierścień z błękitną spiralą (Swiec_Spirala), gruby śnieg przewieszony przez górę rantu i mech
    na dole. Z tyłu deski i pasy na przedramię."""
    A, B = 285 * KT, 366 * KT
    CX, CY = 450.0, 480.0
    ZR = 0.165                                                   # wysokość lica rantu

    def px(x, y):
        return (x - CX) * KT, (CY - y) * KT

    def z0(x, y):                                                # zaprawa: lekko wypukła ku środkowi
        return 0.075 + 0.045 * max(0.0, 1.0 - (x / A) ** 2 - (y / B) ** 2)
    cz = []
    # --- rant: złoty u góry → miedziany u dołu, od środka ciemniejsza listwa
    prz = [(-0.125, 0.0), (-0.02, 0.0), (0.0, 0.03), (0.002, 0.095), (-0.018, 0.145), (-0.052, ZR), (-0.083, 0.15),
           (-0.098, 0.118), (-0.128, 0.06)]

    def stopien(w):                                              # 1 = góra (złoto), −1 = dół (miedź): łagodne przejście
        return "rant_%d" % min(RANT_N - 1, max(0, int((0.85 - w) / 1.7 * RANT_N)))

    def ton_r(i, k):
        if i in (0, 1):
            return "rant_tyl"
        if i in (6, 7):
            return "miedz_c" if i == 7 else "miedz"
        if i in (4, 5) and (138 < k < 169 or 7 < k < 23):
            return "rant_0"
        if i == 4 and (142 < k < 165 or 11 < k < 19):
            return "blysk"
        return stopien(math.sin(math.radians(k)) - (0.25 if i == 2 else 0.0))
    cz.append(rant_elipsy(A, B, prz, ton_r, 44).czesc("rant"))
    # --- zaprawa (spoiny) i deski z tyłu
    m = Siatka()
    k1, k2 = (A - 0.10) / A, 0.5
    kat = [2 * math.pi * j / 24 for j in range(24)]
    for ile, poprz in ((k2, None), (k1, k2)):
        zew = [m.w(P(A * ile * math.cos(a), B * ile * math.sin(a), z0(A * ile * math.cos(a), B * ile * math.sin(a)))) for a in kat]
        if poprz is None:
            c, wew = m.w(P(0, 0, z0(0, 0))), None
        for j in range(24):
            j2 = (j + 1) % 24
            m.s((zew[j], zew[j2], c) if poprz is None else (zew[j], zew[j2], wew[j2], wew[j]), "spoina", (0, 0, 1))
        wew = zew
    cz.append(m.czesc("spoiny"))
    m = Siatka()
    gr = [-0.86, -0.58, -0.29, 0.0, 0.29, 0.58, 0.86]
    for i, (u0, u1) in enumerate(zip(gr[:-1], gr[1:])):
        g = [(A * u, zn * B * 0.93 * math.sqrt(max(0.0, 1 - u ** 2))) for zn in (1, -1) for u in (u0, u1)]
        m.s([m.w(P(x, y, 0.012)) for x, y in (g[0], g[1], g[3], g[2])], ("deska", "deska_c")[i % 2], (0, 0, -1))
    cz.append(m.czesc("deski z tylu"))

    # --- kamienie: obrys = superelipsa z lekkim zniekształceniem, przycięty do wnętrza rantu
    rng = np.random.default_rng(50)
    m = Siatka()
    palety = (("kam_aj", "kam_a", "kam_ac"), ("kam_bj", "kam_b", "kam_bc"), ("kam_cj", "kam_c", "kam_cc"))
    ai, bi = A - 0.118, B - 0.118
    for nr, (x0, x1, y0, y1) in enumerate(KAMIENIE):
        cx, cy = px((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        hx, hy = (x1 - x0) / 2.0 * KT + 0.001, (y1 - y0) / 2.0 * KT + 0.0025
        r = min(0.75 * hy, 0.35 * hx)                            # zaokrąglone rogi: 10 punktów obrysu
        xs = ((hx, -0.4 * hy), (hx, 0.4 * hy), (hx - r * 0.5, 0.9 * hy), (0.32 * hx, hy), (-0.32 * hx, hy), (-hx + r * 0.5, 0.9 * hy),
              (-hx, 0.4 * hy), (-hx, -0.4 * hy), (-hx + r * 0.6, -0.95 * hy), (hx - r * 0.6, -0.95 * hy))
        sk = rng.uniform(-0.05, 0.05)
        obr = [[cx + x * rng.uniform(0.97, 1.02), cy + y * rng.uniform(0.94, 1.02) + sk * x * min(1.0, hy / hx * 2)] for x, y in xs]
        q = [math.hypot(x / ai, y / bi) for x, y in obr]
        obr = [[x / max(1.0, u), y / max(1.0, u)] for (x, y), u in zip(obr, q)]
        t = palety[(nr * 7 + nr // 3) % 3]
        poduszka(m, obr, 0.0, rng.uniform(0.048, 0.072), 0.017, t, sr_y=-0.35 if hx > hy else -0.72, z_fn=z0, wklesla=(0.12, 0.6))
    cz.append(m.czesc("kamienie"))

    # --- medalion: brązowy pierścień, ciemnoturkusowa misa, świecąca spirala
    mx, my = px(455, 478)
    F = 1.08
    zm = z0(mx, my)
    osm = OsObrotu(P(mx, my, 0.0), (0, 0, 1), (0, 1, 0), [(0, 0.1), (0.3, 0.1)])
    kol = [360.0 * j / 24 for j in range(24)]
    pr = [(zm - 0.01, 0.225 * F), (zm + 0.075, 0.226 * F), (zm + 0.112, 0.207 * F), (zm + 0.12, 0.187 * F), (zm + 0.105, 0.166 * F),
          (zm + 0.06, 0.156 * F)]

    def ton_m(i, j):
        k = (kol[j] + 7.5) % 360                                 # kąt od góry, rośnie w lewo
        if i == 4:
            return "miedz_c"
        if i == 2 and 25 < k < 62:
            return "blysk"
        return stopien(math.cos(math.radians(k)) * 0.9 - (0.35 if i == 0 else 0.0))
    cz.append(walec(osm, kol, pr, ton_m).czesc("pierscien medalionu"))
    m = Siatka()
    zd = zm + 0.062
    c = m.w(P(mx, my, zd - 0.004))
    Rz = [[m.w(P(*TT.polar(k + 90, r, z, (mx, my)))) for k in kol] for r, z in ((0.095 * F, zd), (0.158 * F, zd + 0.004))]
    for j in range(24):
        j2 = (j + 1) % 24
        m.s((Rz[0][j], Rz[0][j2], c), "tarcza_j", (0, 0, 1))
        m.s((Rz[1][j], Rz[1][j2], Rz[0][j2], Rz[0][j]), "tarcza", (0, 0, 1))
    cz.append(m.czesc("misa medalionu"))
    m, ile = Siatka(), 40
    prz_s = []
    for t in [0.0, 0.004, 0.011] + [i / float(ile) for i in range(1, ile)] + [0.99, 1.0]:
        a = math.radians(84 + 360 * 2.15 * t)                    # od góry w lewo, do środka
        r = (0.127 - 0.108 * t ** 0.93) * F
        pol = 0.0185 * F * min(1.0, 0.35 + (min(t, 1 - t) / 0.018) ** 0.5 * 0.65)
        prz_s.append([m.w(P(mx + (r + d) * math.cos(a), my + (r + d) * math.sin(a), zd + z))
                      for d, z in ((-pol, -0.002), (-pol * 0.55, 0.03), (pol * 0.55, 0.03), (pol, -0.002))])
    for a, b in zip(prz_s[:-1], prz_s[1:]):
        for k in range(3):
            m.s((a[k], a[k + 1], b[k + 1], b[k]), "neon", (0, 0, 1))
    for w in (prz_s[0], prz_s[-1]):
        m.s(w, "neon", (0, 0, 1))
    cz.append(m.czesc("spirala", siatka="Swiec_Spirala"))

    # --- mech: dwie poduchy o obrysie jak chmurka (kontur z ikony) i garby na wierzchu
    m = Siatka()
    for obr_px, garby in (
            (((272, 706), (285, 700), (300, 712), (316, 710), (330, 722), (348, 718), (364, 724), (376, 740), (392, 744), (402, 758),
              (416, 764), (426, 784), (420, 797), (400, 792), (384, 796), (364, 786), (344, 788), (326, 774), (312, 772), (300, 754),
              (288, 746), (284, 726)), ((306, 728, 20), (342, 748, 25), (384, 770, 21))),
            (((644, 690), (632, 688), (620, 698), (604, 696), (594, 708), (580, 710), (570, 724), (556, 728), (546, 744), (532, 752),
              (518, 776), (520, 790), (538, 788), (554, 782), (568, 768), (586, 762), (598, 746), (614, 740), (624, 724), (640, 714)),
             ((616, 712, 17), (584, 736, 21), (548, 766, 17)))):
        poduszka(m, [px(*q) for q in obr_px], 0.0, 0.088, 0.03, ("mech_j", "mech", "mech_c"), z_fn=z0, wklesla=(0.3, 0.75), szczyt=1.2)
        for k, (x, y, r) in enumerate(garby):
            cx, cy = px(x, y)
            obr = [[cx + r * KT * 1.1 * math.cos(2 * math.pi * (i + 0.4 * k) / 8), cy + r * KT * 0.85 * math.sin(2 * math.pi * (i + 0.4 * k) / 8)]
                   for i in range(8)]
            poduszka(m, obr, 0.0, 0.04, 0.03, ("mech_j", "mech", "mech_c", "x"), z_fn=lambda x, y: z0(x, y) + 0.082,
                     wklesla=(0.35, 0.8), sr_y=0.1, szczyt=1.35)
    cz.append(m.czesc("mech"))
    # kamyk wciśnięty w rant po prawej na dole (detal z ikony)
    m = Siatka()
    kx, ky = px(560, 781)
    poduszka(m, [[kx + 0.052 * math.cos(t), ky + 0.034 * math.sin(t)] for t in [2 * math.pi * i / 8 for i in range(8)]],
             0.0, 0.05, 0.02, ("kam_aj", "kam_c", "kam_cc"), z_fn=lambda x, y: ZR - 0.03, sr_y=-0.2)
    cz.append(m.czesc("kamyk"))

    # --- śnieg na górze rantu: dwa ogony po bokach, jęzor w prawo od środka (kontur z ikony)
    def zewn(t):                                                 # garby górnego brzegu jak na ikonie
        return (0.052 + 0.036 * math.exp(-((t - 0.5) / 0.17) ** 2) + 0.020 * math.exp(-((t - 0.17) / 0.09) ** 2)
                + 0.018 * math.exp(-((t - 0.83) / 0.09) ** 2))

    def wewn(t):                                                 # t: 0 = prawy koniec, 1 = lewy
        return (0.118 + 0.062 * math.exp(-((t - 0.33) / 0.09) ** 2) + 0.075 * math.exp(-((t - 0.07) / 0.09) ** 2)
                + 0.038 * math.exp(-((t - 0.70) / 0.08) ** 2) + 0.08 * math.exp(-((t - 0.93) / 0.11) ** 2)
                - 0.012 * math.exp(-((t - 0.52) / 0.07) ** 2))
    cz.append(snieg_na_rancie(A, B, 38, 142, zewn, wewn, ZR, 26).czesc("snieg", przelicz=True))
    pasy = TT.mocowanie()
    for q in pasy:                                               # pasy rzadziej próbkowane (połowa trójkątów)
        q["punkty"] = q["punkty"][:1] + q["punkty"][1:-1:2] + q["punkty"][-1:]
    cz += pasy
    paleta = dict(SNIEG, **przejscie("rant", ("F0BE74", "D99A4E", "B96F42", "98533A"), RANT_N))
    paleta.update({
        "blysk": "FBDDAA",
        "rant_tyl": "8A4E38", "miedz": "8E4C38", "miedz_c": "5F302C", "spoina": "463F52", "deska": "6B4538", "deska_c": "563529",
        "kam_aj": "B4BABD", "kam_a": "949A9F", "kam_ac": "6B6880", "kam_bj": "A3A6B6", "kam_b": "82849A", "kam_bc": "5C5874",
        "kam_cj": "9A9DA3", "kam_c": "787B85", "kam_cc": "534F66", "tarcza": "26596A", "tarcza_j": "3F8D99", "neon": BLEKIT,
        "mech": "718F3A", "mech_j": "8DAE4A", "mech_c": "4E7034", "pas": "5A3F28", "pas_ciemny": "3E2A1A"})
    idt = TT.idt("mur_kopczykow")
    ef = L.efekty_wzor(
        idt, "Mur Kopczyków", "Kamienny Pasterz", "wojownik", "55E6F2", "DDFBFF", "aura,puls,krytyk",
        {"Efekt_Orbita": L.zaczep(P(mx, my, zm + 0.12), (90, 0, 0), "środek spirali; rozbłysk przy bloku"),
         "Efekt_Iskry": L.zaczep(P(mx, my, zm + 0.12), (0, 0, 0), "błękitne drobinki ze spirali (aura)"),
         "Efekt_Smuga0": L.zaczep(P(0.0, -B, 0.1), (0, 0, 0), "dół tarczy (zapas)"),
         "Efekt_Smuga1": L.zaczep(P(0.0, B, 0.1), (0, 0, 0), "góra tarczy (zapas)")},
        {"Swiec_Spirala": {"neon": BLEKIT, "puls": 0.7}}, 0.6)
    ef["rodzaj"] = "tarcza"
    return TT.opis_tarczy("mur_kopczykow", paleta, cz, 4500,
                          {idt: {"budzet": 4400}, "Swiec_Spirala": {"budzet": 400, "neon": BLEKIT}}, efekty=ef)


# =========================================================================== bryły serii: powłoka, tuba, garb, lico z dziurami
class Ikona:
    """Piksele pola broni (900 × 900) → układ ikony w studach: s w prawo od drzewca (strona uderzenia), y wzdłuż drzewca.
    dol, gora = dwa piksele na osi drzewca, K = stud na piksel, y0 = odległość chwytu od `dol` w pikselach.
    ds(d, s) — to samo z odległości wzdłuż i w poprzek drzewca (w pikselach)."""

    def __init__(self, dol, gora, K, y0):
        self.o, self.K, self.y0 = np.array(dol, float), K, y0
        self.d = norm([gora[0] - dol[0], dol[1] - gora[1]])
        self.p = np.array([self.d[1], -self.d[0]])

    def __call__(self, x, y):
        v = np.array([x - self.o[0], self.o[1] - y])
        return float(v @ self.p) * self.K, (float(v @ self.d) - self.y0) * self.K

    def ds(self, d, s):
        return s * self.K, (d - self.y0) * self.K


def obroc(m):
    """Układ ikony (s, y, z ku patrzącemu) → układ broni (−s, y, −z): obrót o 180° wokół drzewca (przód ikony = −Z)."""
    for v in m.V:
        v[0], v[2] = -v[0], -v[2]
    return m


def na_tarcze(m):
    """Siatka policzona w układzie (x, y, z od tylnej płaszczyzny tarczy) → układ broni (jak TT.P)."""
    for v in m.V:
        v[1], v[2] = v[1] + TT.YC, v[2] + TT.ZB
    return m


def _ukos(m, a, b, c, d, t):
    """Kwadrat (a, b, c, d) w jednym tonie albo przecięty przekątną: („/” | „\\”, ton 1, ton 2) — jak w walec()."""
    if isinstance(t, tuple):
        if t[0] == "/":
            m.s((a, b, c), t[1])
            m.s((a, c, d), t[2])
        else:
            m.s((a, b, d), t[1])
            m.s((b, c, d), t[2])
    else:
        m.s((a, b, c, d), t)


def powloka(pier, ton, konce=(True, True), ton_konca=None, czubki=(None, None), petla=False, m=None):
    """Zamknięte pierścienie punktów (po tyle samo) → bryła; ton(i odcinka, j kolumny) → klucz albo ukośne cięcie.
    Strona ścian wychodzi ze znaku objętości, więc kolejność punktów nie ma znaczenia. petla = koniec do początku."""
    m = m or Siatka()
    f0, n, k = len(m.F), len(pier[0]), len(pier)
    W = [[m.w(p) for p in r] for r in pier]
    for i in range(k if petla else k - 1):
        A, B = W[i], W[(i + 1) % k]
        for j in range(n):
            _ukos(m, A[j], A[(j + 1) % n], B[(j + 1) % n], B[j], ton(i, j))
    if not petla:
        for nr, i, zn in ((0, 0, -1), (1, k - 1, 1)):
            if not konce[nr]:
                continue
            c = m.w(czubki[nr] if czubki[nr] is not None else np.mean(np.asarray(pier[i], float), axis=0))
            for j in range(n):
                t = ton_konca or ton(min(i, k - 2), j)
                t = t[1] if isinstance(t, tuple) else t
                a, b = W[i][j], W[i][(j + 1) % n]
                m.s((a, b, c) if zn > 0 else (b, a, c), t)
    V = np.asarray(m.V)
    if sum(float(V[f[0]] @ np.cross(V[f[q]], V[f[q + 1]])) for f in m.F[f0:] for q in range(1, len(f) - 1)) < 0:
        for f in m.F[f0:]:
            f.reverse()
    return m


def _normalne(Q, petla=False):
    """Kierunki łamanej w płaszczyźnie xy i normalne w prawo od kierunku."""
    Q = np.asarray(Q, float)
    if petla:
        T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    elif len(Q) > 2:
        T = np.vstack([Q[1] - Q[0], Q[2:] - Q[:-2], Q[-1] - Q[-2]])
    else:
        T = np.vstack([Q[1] - Q[0]] * 2)
    T = T / np.maximum(1e-9, np.linalg.norm(T, axis=1))[:, None]
    return T, np.stack([T[:, 1], -T[:, 0]], 1)


def _lista(k, *w):
    return [np.broadcast_to(np.asarray(v, float), (k,)) for v in w]


def tuba(srodki, ra, rb, katy, ton, z=0.0, skret=0.0, n=2.0, petla=False, luk=0.0, **kw):
    """Przekrój (superelipsa n) przeciągnięty wzdłuż łamanej w płaszczyźnie xy: ra = półoś w płaszczyźnie (kąt 0° = na
    prawo od kierunku), rb = półoś wzdłuż z (90° = ku patrzącemu); skret (° na pierścień) zakręca kolumny — słoje; luk = o ile boki wyprzedzają pierścień (fałdy rogu)."""
    Q = np.asarray(srodki, float)
    ra, rb, zz, luk = _lista(len(Q), ra, rb, z, luk)
    T, N = _normalne(Q, petla)
    pier = []
    for i in range(len(Q)):
        r = []
        for a in katy:
            a = math.radians(a + skret * i)
            c, s = [math.copysign(abs(v) ** (2.0 / n), v) for v in (math.cos(a), math.sin(a))]
            p = Q[i] + N[i] * ra[i] * c + T[i] * luk[i] * s * s
            r.append((p[0], p[1], zz[i] + rb[i] * s))
        pier.append(r)
    return powloka(pier, ton, petla=petla, **kw)


def garb(m, srodki, hw, h, z0, ton, K=8, P3=P, n=2.0, petla=False, spod=False, luk=0.0):
    """Wypukły wałek leżący na płaszczyźnie: łamana srodki w xy, półszerokości hw, wysokości h nad z0 (liczby albo listy),
    przekrój z K ścian od prawej strony kierunku (j = 0) do lewej; spod=False: bez spodu (leży na innej bryle);
    luk = o ile grzbiet wyprzedza brzegi (fałdy wygięte jak na rogu)."""
    Q = np.asarray(srodki, float)
    k = len(Q)
    hw, h, z0, luk = _lista(k, hw, h, z0, luk)
    T, N = _normalne(Q, petla)
    W = []
    for i in range(k):
        r = []
        for j in range(K + 1):
            a = math.pi * j / K
            c, s = math.copysign(abs(math.cos(a)) ** (2.0 / n), math.cos(a)), max(0.0, math.sin(a)) ** (2.0 / n)
            p = Q[i] + N[i] * hw[i] * c + T[i] * luk[i] * s
            r.append(m.w(P3(p[0], p[1], z0[i] + h[i] * s)))
        W.append(r)
    for i in range(k if petla else k - 1):
        A, B = W[i], W[(i + 1) % k]
        for j in range(K):
            t = ton(i, j)
            _ukos(m, A[j], B[j], B[j + 1], A[j + 1], (t[0], t[2], t[1]) if isinstance(t, tuple) else t)     # cięcie wzdłuż wałka
        if spod:
            t = ton(i, 0)
            m.s((A[0], A[K], B[K], B[0]), t[1] if isinstance(t, tuple) else t)
    if not petla:
        for i, zn in ((0, 1), (k - 1, -1)):                      # czoła wałka
            if hw[i] > 1e-3 and h[i] > 1e-3:
                t = ton(min(i, k - 2), K - 1)
                m.s(W[i][::zn], t[1] if isinstance(t, tuple) else t)
    return m


def wys_garbu(srodki, hw, h, z0, K=8, n=2.0):
    """Wysokość lica garbu w punkcie (x, y) — do kładzenia na nim pęknięć (te same ściany co w garb()); poza nim −1."""
    Q = np.asarray(srodki, float)
    k = len(Q)
    hw, h, z0 = _lista(k, hw, h, z0)
    a = np.pi * np.arange(K + 1) / K
    xs = (np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2.0 / n))[::-1]
    ys = (np.maximum(0.0, np.sin(a)) ** (2.0 / n))[::-1]

    def f(x, y):
        p, naj = np.array([x, y]), -1.0
        for i in range(k - 1):
            d = Q[i + 1] - Q[i]
            t = float(np.clip((p - Q[i]) @ d / max(1e-12, d @ d), 0, 1))
            r = p - Q[i] - d * t
            u = float(np.linalg.norm(r)) / max(hw[i] + (hw[i + 1] - hw[i]) * t, 1e-6)
            if u <= 1.0:
                u = math.copysign(u, r[0] * d[1] - r[1] * d[0])
                naj = max(naj, z0[i] + (z0[i + 1] - z0[i]) * t + (h[i] + (h[i + 1] - h[i]) * t) * float(np.interp(u, xs, ys)))
        return naj
    return f


def pekniecie_pola(pkt, linia, szer, ton_brzegu, wys=0.016, brzeg=0.016, krok=0.06, glebia=-0.012):
    """Świecący zygzak na licu tarczy: linia [(x, y), …] w studach, pkt(x, y, h) → punkt h nad powierzchnią. Zwraca
    (ciemny skośny brzeg, neon) — bez nakładania warstw, jak pekniecie() na bryle obrotowej."""
    U_ = [np.asarray(p, float) for p in linia]
    lewy, prawy = _obrys_zygzaka(U_, szer)
    lb, pb = _obrys_zygzaka(U_, [w + brzeg for w in szer])
    for i, j in ((0, 1), (-1, -2)):
        d = norm(U_[i] - U_[j]) * brzeg
        lb[i], pb[i] = lb[i] + d, pb[i] + d
    M, N = Siatka(), Siatka()
    hs = (glebia, wys, wys, glebia)
    for i in range(len(U_) - 1):
        n = max(1, int(math.ceil(np.linalg.norm(U_[i + 1] - U_[i]) / krok)))
        for k in range(n):
            a, b = [[pkt(*(X[i] + (X[i + 1] - X[i]) * t), h) for X, h in zip((lb, lewy, prawy, pb), hs)]
                    for t in (k / n, (k + 1) / n)]
            for S_, p, ton in ((M, 0, ton_brzegu), (N, 1, "neon"), (M, 2, ton_brzegu)):
                q = [np.asarray(v, float) for v in (a[p], a[p + 1], b[p + 1], b[p])]
                if np.linalg.norm(np.cross(q[2] - q[0], q[3] - q[1])) > 1e-7:
                    S_.s([S_.w(v) for v in q], ton, (0, 0, 1))
    for i in (0, -1):
        M.s([M.w(pkt(*v, h)) for v, h in ((lb[i], glebia), (lewy[i], wys), (prawy[i], wys), (pb[i], glebia))], ton_brzegu, (0, 0, 1))
    return M, N


def odsun(kontur, d):
    """Obrys przesunięty do środka o d (przeciwnie do zegara; ostre rogi ucięte na 1,8 d)."""
    Q = np.asarray(kontur, float)
    e = np.roll(Q, -1, 0) - Q
    n = np.stack([-e[:, 1], e[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(e, axis=1))[:, None]
    m = np.roll(n, 1, 0) + n
    m /= np.maximum(1e-9, np.linalg.norm(m, axis=1))[:, None]
    return Q + m * (d / np.maximum(0.55, np.sum(m * n, 1)))[:, None]


def _pole2(Q):
    Q = np.asarray(Q, float)
    return float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])) / 2.0


def lico(m, petle, ton, na):
    """Płaski wielokąt z dziurami → trójkąty w Siatce m (obcinanie uszu). petle = [obrys, dziura, …], każda to lista
    (numer wierzchołka, (x, y)); ściany patrzą w stronę `na`."""
    pt = [(v, np.asarray(p, float)) for v, p in petle[0]]
    if _pole2([p for _v, p in pt]) < 0:
        pt.reverse()

    def kr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    dz = []
    for d in petle[1:]:
        d = [(v, np.asarray(p, float)) for v, p in d]
        dz.append(d if _pole2([p for _v, p in d]) < 0 else d[::-1])

    def widac(a, b, listy):
        for L_ in listy:
            for i in range(len(L_)):
                c, e = L_[i][1], L_[(i + 1) % len(L_)][1]
                if min(np.abs(c - a).max(), np.abs(e - a).max(), np.abs(c - b).max(), np.abs(e - b).max()) < 1e-9:
                    continue
                if kr(a, b, c) * kr(a, b, e) < 0 and kr(c, e, a) * kr(c, e, b) < 0:
                    return False
        return True
    while dz:                                                    # mostek od najbliższej dziury do obrysu
        kand = sorted(((float(np.linalg.norm(p - q)), k, i, j) for k, d in enumerate(dz) for i, (_v, p) in enumerate(d)
                       for j, (_w, q) in enumerate(pt)), key=lambda t: t[0])
        k, i, j = next(t[1:] for t in kand if widac(dz[t[1]][t[2]][1], pt[t[3]][1], [pt] + dz))
        d = dz.pop(k)
        pt = pt[:j + 1] + d[i:] + d[:i + 1] + pt[j:]

    def ucho(i):                                                 # jakość ucha (pole do kwadratu boku) albo −1
        n = len(pt)
        a, b, c = pt[i - 1][1], pt[i][1], pt[(i + 1) % n][1]
        if kr(a, b, c) <= 1e-10:
            return -1.0
        for _v, q in pt:
            if min(np.abs(q - a).max(), np.abs(q - b).max(), np.abs(q - c).max()) < 1e-9:
                continue
            if kr(a, b, q) >= -1e-12 and kr(b, c, q) >= -1e-12 and kr(c, a, q) >= -1e-12:
                return -1.0
        return kr(a, b, c) / max(float((u @ u)) for u in (b - a, c - b, a - c))
    J = [ucho(i) for i in range(len(pt))]
    while len(pt) > 3:
        i = int(np.argmax(J))
        if J[i] <= 0:                                            # punkty współliniowe: utnij najmniej szkodliwy
            i = min(range(len(pt)), key=lambda q: abs(kr(pt[q - 1][1], pt[q][1], pt[(q + 1) % len(pt)][1])))
        m.s((pt[i - 1][0], pt[i][0], pt[(i + 1) % len(pt)][0]), ton, na)
        pt.pop(i)
        J.pop(i)
        for q in (i - 1, i % len(pt)):
            J[q] = ucho(q % len(pt))
    m.s([v for v, _p in pt], ton, na)


def owijka(r, y0, y1, n, tony, nachyl=0.03, naprzem=False, x_y=None, sciecie=0.007, kol=12, rowek=0.011):
    """Owinięcie rękojeści: n zwojów z ciemnymi rowkami; nachyl = skos rowka (stud na brzegu), naprzem = zygzak jak
    sznurowanie; zwój lekko stożkowy (sciecie). tony = (jasny, baza, cień, rowek); x_y(y) = wygięcie rękojeści."""
    x_y = x_y or (lambda y: 0.0)
    g = (y1 - y0) / n

    def zn(q):
        return 0.0 if q in (0, n) else nachyl * ((-1) ** q if naprzem else 1)
    rz = [(y0, 0.0, r * 0.90)]
    for k in range(n):
        a, b = y0 + g * k, y0 + g * (k + 1)
        rz += [(a + rowek, zn(k), r + sciecie), (b - rowek, zn(k + 1), r - sciecie * 0.4), (b, zn(k + 1), r * 0.90)]
    kt = [2 * math.pi * j / kol for j in range(kol)]
    pier = [[(x_y(y) + rr * math.cos(t), y + sk * math.cos(t), rr * math.sin(t)) for t in kt] for y, sk, rr in rz]

    def ton(i, j):
        if i % 3 != 1:
            return tony[3]
        k = 360.0 * (j + 0.5) / kol                              # 90° = przód, 0° = prawa strona ikony
        return tony[0] if 100 < k < 160 or 280 < k < 340 else (tony[2] if k < 45 or 180 < k < 225 else tony[1])
    return powloka(pier, ton)


def polysk(q, a, b, jasny, baza):
    """Ton połysku w jednej kolumnie na odcinkach a…b: podłużny listek ze szpicem na obu końcach."""
    if q == a:
        return ("/", baza, jasny) if b > a else ("/", jasny, baza)
    return ("/", jasny, baza) if q == b else (jasny if a < q < b else baza)


def metal(baza, jasny, cien, blysk, n, przes=0.0):
    """ton(j) okucia obrotowego: dwa błyski i dwa cienie naprzeciwko siebie (n kolumn), gładkie pasy wzdłuż osi."""
    def f(j):
        k = (360.0 * (j + 0.5) / n + przes) % 180.0
        return blysk if 22 < k < 46 else (jasny if 46 <= k < 90 else (cien if 120 < k < 175 else baza))
    return f


def rant(A, B, prz, ton, n=64):
    """Obręcz elipsy jak rant_elipsy, ale przekrój prz = [(d, z), …] jest zamknięty, a ton(i ściany przekroju, q odcinka)
    może oddać ukośny połysk (polysk) — bez schodków koloru. Odcinek q leży przy kącie 360·(q + 0,5)/n od prawej strony."""
    pier = []
    for j in range(n):
        a = 2 * math.pi * j / n
        p, nn = np.array([A * math.cos(a), B * math.sin(a)]), norm([math.cos(a) / A, math.sin(a) / B])
        pier.append([P(*(p + nn * d), z) for d, z in prz])
    return powloka(pier, lambda q, i: ton(i, q), petla=True)


def deski_tylu(A, B, tony=("deska", "deska_c"), z=0.012, ile=0.93):
    """Tył tarczy: pionowe deski w dwóch odcieniach (jedna płaszczyzna, bez warstw)."""
    m = Siatka()
    gr = [-0.86, -0.58, -0.29, 0.0, 0.29, 0.58, 0.86]
    for i, (u0, u1) in enumerate(zip(gr[:-1], gr[1:])):
        g = [(A * u, zn * B * ile * math.sqrt(max(0.0, 1 - u ** 2))) for zn in (1, -1) for u in (u0, u1)]
        m.s([m.w(P(x, y, z)) for x, y in (g[0], g[1], g[3], g[2])], tony[i % 2], (0, 0, -1))
    return m


def pasy_tarczy(**kw):
    """TT.mocowanie z rzadszym próbkowaniem (połowa trójkątów)."""
    pasy = TT.mocowanie(**kw)
    for q in pasy:
        q["punkty"] = q["punkty"][:1] + q["punkty"][1:-1:2] + q["punkty"][-1:]
    return pasy


DREWNO_C = {"drewno": "5E4147", "drewno_j": "7C5D5E", "drewno_c": "422A33"}
PASY = {"pas": "5A3F28", "pas_ciemny": "3E2A1A", "deska": "6B4538", "deska_c": "563529"}


def ton_slojow(sloje, baza):
    """ton(i, j) drewna: sloje {kolumna: (pierwszy, ostatni rząd, ton)} — słój ze szpicem na obu końcach."""
    def t(i, j):
        if j in sloje:
            k0, k1, ton = sloje[j]
            if i == k0:
                return ("/", baza, ton)
            if i == k1:
                return ("\\", ton, baza)
            if k0 < i < k1:
                return ton
        return baza
    return t


# =========================================================================== DZWONNIK (epicki): Młot-Taran
ROG = {"rog": "B9ABD4", "rog_j": "D5CBEC", "rog_jj": "F0E9FB", "rog_c": "9683AF", "rog_cc": "5F4A75"}
ZLOTO = {"zloto": "D99A4C", "zloto_j": "F0C473", "zloto_jj": "FCEBB2", "zloto_c": "AD6B3E", "zloto_cc": "7B442F"}


@bron("gory_epik_dzwonnik")
def mlot_taran():
    """Młot-Taran: obuch to barani róg — gruba, fałdowana tuba od złotej obręczy bijaka (strona uderzenia) do zwiniętego
    ślimaka po drugiej stronie; ślimak jest szerszy od tuby, więc widać go z obu boków. Na zagięciu złota nasada,
    na obręczy pęknięcie z błękitnym żarem (jedyne Swiec_*), z przodu miedziane czoło. Ciemne drewno, czerwona skóra."""
    ik = Ikona((105, 712), (745, 262), 0.0025, 166)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(obroc(m).czesc(nazwa, **kw))
    # --- róg: (d wzdłuż drzewca, s w poprzek, półgrubość w płaszczyźnie, półgrubość ku patrzącemu) w pikselach ikony
    tor = [(652, 158, 112, 106), (654, 125, 122, 112), (658, 86, 110, 104), (660, 44, 108, 102), (668, -8, 104, 100), (680, -58, 96, 96),
           (683, -104, 83, 92), (672, -147, 66, 88), (645, -176, 50, 84), (608, -186, 42, 84), (570, -174, 38, 86), (545, -145, 36, 90),
           (540, -108, 36, 94), (555, -74, 36, 98), (584, -50, 36, 100), (625, -36, 34, 98)]
    A = BG.chaikin(np.array([ik.ds(d, s) + (a * K, b * K) for d, s, a, b in tor]), 2)
    L_ = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(A[:, :2], axis=0), axis=1))]

    def gdzie(d, s):
        return float(L_[np.argmin(np.linalg.norm(A[:, :2] - np.array(ik.ds(d, s)), axis=1))])
    # fałdy (ciemny rowek): przy obręczy, w połowie, przed łukiem, na łuku, złota nasada (od–do)
    fal = [gdzie(*q) for q in ((656, 92), (668, -10), (683, -98), (628, -181), (543, -112))]
    ZL = 4                                                       # segment między fałdami, w którym róg jest złoty
    de = 0.013
    t, seg = [], []
    gr = [0.0] + fal + [L_[-1]]
    for k, (a, b) in enumerate(zip(gr[:-1], gr[1:])):
        a2, b2 = a + (de if k else 0.0), b - (de if k < len(fal) else 0.0)
        n = max(2, int(round((b2 - a2) / 0.058)))
        for q in range(n + 1):
            t.append(a2 + (b2 - a2) * q / n)
            seg.append((k, q, n, 1.0 + 0.035 * math.sin(math.pi * q / n) + (0.05 if k == ZL else 0.0)))
        if k < len(fal):
            t.append(b)
            seg.append((-1, k, 0, 0.93))
    W = np.stack([np.interp(t, L_, A[:, i]) for i in range(4)], 1)
    mn = np.array([s[3] for s in seg])
    ile = 16
    pol = {0: 2, 1: 2, 2: 2, 3: 2}                   # długość połysku (odcinków) w segmencie

    def ton(i, j):
        s, s2 = seg[i], seg[i + 1]
        if s[0] < 0 or s2[0] < 0:
            return "zloto_cc" if ZL in (s[0], s2[0]) else "rog_cc"
        k, q = s[0], s[1]
        fi = 360.0 * (j + 0.5) / ile
        prz = min(fi, 360.0 - fi)                                # 0 = na zewnątrz zwoju, 90 = bok (przód i tył), 180 = do środka
        if k == ZL:
            return "zloto_jj" if 40 < prz < 62 and q >= 1 else ("zloto_j" if 22 < prz < 62 else ("zloto_c" if prz > 100 else "zloto"))
        if 40 < prz < 62 and k in pol:
            return polysk(q, 1, pol[k], "rog_jj", "rog_j")
        return "rog_j" if 18 < prz < 62 else ("rog_c" if prz > 128 else "rog")
    dod(tuba(W[:, :2], W[:, 2] * mn, W[:, 3] * np.where(mn < 1, 0.965, mn), [360.0 * j / ile for j in range(ile)], ton, n=2.25,
             ton_konca="rog_j", luk=-0.045), "rog")
    # ślimak: bęben szerszy od tuby, na obu denkach zwój zawinięty do środka
    sd, sr_ = ik.ds(602, -98), 80 * K
    os_s = OsObrotu((sd[0], sd[1], 0.0), (0, 0, 1), (0, 1, 0), [(-0.4, 0.1), (0.4, 0.1)])
    zb = 116 * K
    kol = [22.5 * j for j in range(16)]
    dod(walec(os_s, kol, [(-zb, sr_ * 0.94), (-zb + 0.02, sr_), (zb - 0.02, sr_), (zb, sr_ * 0.94)],
              lambda i, j: "rog_c" if 5 <= j <= 12 else "rog", (True, True)), "beben slimaka")
    ile_s = 30
    kt_s = [200 - 560 * i / ile_s for i in range(ile_s + 1)]      # od dołu bębna, zgodnie z zegarem, do środka
    r_s = [sr_ * float(np.interp(i / ile_s, [0, 0.62, 1.0], [0.70, 0.30, 0.0])) for i in range(ile_s + 1)]
    hw_s = [sr_ * float(np.interp(i / ile_s, [0, 0.1, 0.62, 1.0], [0.26, 0.31, 0.24, 0.15])) for i in range(ile_s + 1)]
    hh_s = [K * float(np.interp(i / ile_s, [0, 0.1, 0.7, 1.0], [16, 26, 33, 35])) for i in range(ile_s + 1)]
    sp = [(sd[0] + r * math.cos(math.radians(a)), sd[1] + r * math.sin(math.radians(a))) for a, r in zip(kt_s, r_s)]
    for str_ in (1, -1):
        m = garb(Siatka(), sp, hw_s, hh_s, zb - 0.004, lambda i, j: ("rog_c", "rog", "rog_j", "rog_j" if i % 9 else "rog_jj", "rog", "rog_c")[j],
                 K=6, P3=lambda x, y, z: (x, y, z * str_))
        if str_ < 0:
            for f in m.F:
                f.reverse()
        dod(m, "slimak %+d" % str_)

    # --- złota obręcz bijaka i miedziane czoło
    c0 = ik.ds(655, 150)
    ob = OsObrotu((c0[0], c0[1], 0.0), (1, 0, 0), (0, 0, 1), [(-14 * K, 119 * K), (8 * K, 124 * K), (56 * K, 124 * K), (68 * K, 116 * K)], gladko=0)
    n = 24
    kol = [360.0 * j / n for j in range(n)]
    pr = [(-16 * K, 104 * K), (-14 * K, 119 * K), (-6 * K, 124 * K), (54 * K, 124 * K), (66 * K, 117 * K), (69 * K, 108 * K), (62 * K, 100 * K),
          (50 * K, 96 * K)]
    me = metal("zloto", "zloto_j", "zloto_c", "zloto_jj", n, 40)
    stale = {0: "zloto_c", 1: "zloto_j", 3: "zloto_j", 4: "zloto", 5: "zloto_cc", 6: "zloto_cc"}
    dod(walec(ob, kol, pr, lambda i, j: stale.get(i) or me(j)), "obrecz", ostre=60)
    dod(walec(ob, kol, [(50 * K, 96 * K), (51 * K, 60 * K), (52 * K, 30 * K)], lambda i, j: "miedz_c" if 1 <= j <= 9 and i == 0 else "miedz",
              (False, True)), "czolo")
    # --- pęknięcia obręczy: główne z przodu, drugie z tyłu, krótkie u dołu (kąt 0° = przód ikony, 90° = ku rękojeści)
    neon = []
    for k, (lin, sz) in enumerate((
            ([(-46, -4), (-37, 14), (-44, 30), (-33, 53)], [0.003, 0.010, 0.012, 0.019]),
            ([(-44, 30), (-54, 40)], [0.009, 0.002]),
            ([(60, 53), (52, 34), (60, 16)], [0.016, 0.010, 0.002]),
            ([(222, -4), (213, 14), (220, 30), (209, 53)], [0.003, 0.010, 0.012, 0.019]),
            ([(220, 30), (230, 40)], [0.009, 0.002]))):
        M, N, _Z = pekniecie(ob, 124 * K, [(a, q * K) for a, q in lin], sz, "peknie", wys=0.012 if k in (0, 3) else 0.0105, brzeg=0.010)
        dod(M, "brzeg pekniecia %d" % k, ostre=30)
        neon.append(obroc(N).czesc("pekniecie %d" % k))
    cz += L.swiec(neon, "Swiec_Pekniecie")

    # --- drzewce, okucia, owinięcie z czerwonej skóry
    dr = OsObrotu((0, 0, 0), (0, 1, 0), (0, 0, 1), [(-0.6, 0.09), (1.7, 0.09)])

    def y(d):
        return ik.ds(d, 0)[1]
    rk = [30.0 * j for j in range(12)]
    r = 0.084
    sl = ton_slojow({1: (0, 2, "drewno_c"), 2: (0, 1, "drewno_j"), 4: (0, 2, "drewno_j"), 7: (0, 2, "drewno_c"), 8: (0, 1, "drewno_j"),
                     10: (0, 2, "drewno_j"), 11: (0, 1, "drewno_c")}, "drewno")
    for nazwa, a, b in (("drzewce dol", 40, 125), ("drzewce gora", 372, 560)):
        dod(walec(dr, rk, [(y(a + (b - a) * u), r * (1 + 0.02 * (k % 2))) for k, u in enumerate((0, 0.3, 0.68, 1.0))], sl), nazwa)
    dod(walec(dr, rk, [(y(760), r * 1.12), (y(803), r * 1.16), (y(815), r * 1.02), (y(818), r * 0.7)],
              lambda i, j: "drewno_j" if i >= 2 or j in (2, 3, 9) else ("drewno_c" if j in (5, 6, 11) else "drewno"), (False, True)), "koniec drzewca")
    skora = ("skora_j", "skora", "skora_c", "skora_cc")
    dod(owijka(r * 1.22, y(140), y(360), 5, skora, nachyl=0.036), "skora")
    for nazwa, a, b in (("mankiet dol", 116, 146), ("mankiet gora", 354, 384)):
        dod(owijka(r * 1.36, y(a), y(b), 1, skora, sciecie=0.004), nazwa)
    n = 16
    kol = [360.0 * j / n for j in range(n)]
    me2 = metal("zloto", "zloto_j", "zloto_c", "zloto_jj", n, 40)
    for nazwa, prof, tony, zam in (
            ("skuwka", [(y(-32), 0.075), (y(-30), 0.112), (y(-20), 0.132), (y(12), 0.136), (y(18), 0.124), (y(20), 0.150), (y(38), 0.152),
                        (y(45), 0.138), (y(46), 0.09)], ["zloto_c", "zloto", None, "zloto_c", "zloto_cc", None, "zloto_j", "zloto_c"], (True, False)),
            ("tuleja", [(y(508), 0.09), (y(509), 0.132), (y(516), 0.146), (y(546), 0.148), (y(560), 0.14), (y(562), 0.08)],
             ["zloto_c", "zloto_j", None, "zloto_c", "zloto_c"], (False, False))):
        dod(walec(dr, kol, prof, lambda i, j, tony=tony: tony[i] or me2(j), zam), nazwa)

    paleta = dict(ROG, **ZLOTO)
    paleta.update(DREWNO_C)
    paleta.update({"miedz": "C07444", "miedz_c": "A25A3E", "skora": "BB3B3B", "skora_j": "DA5D50", "skora_c": "8E2C38", "skora_cc": "4F1B26",
                   "peknie": "5A3A34", "neon": BLEKIT})

    def br(p):
        return (-p[0], p[1], -p[2])
    czolo, slim = br(ob.xyz(0, 60 * K, 0.0)), ik.ds(602, -98)
    ef = L.efekty_wzor(
        "gory_epik_dzwonnik", "Młot-Taran", SETY["gory_epik_dzwonnik"]["zestaw"], "wojownik", "55E6F2", "DDFBFF", "puls,smuga",
        {"Efekt_Orbita": L.zaczep(czolo, (0, 0, 90), "czoło bijaka; błysk trafienia"),
         "Efekt_Iskry": L.zaczep(br(ob.pkt(-36, ob.s_z_q(30 * K), 0.04)), (0, 0, 0), "pęknięcie obręczy (puls)"),
         "Efekt_Smuga0": L.zaczep((-slim[0] + 0.22, slim[1], 0.0), (0, 0, 0), "grzbiet zwoju rogu"),
         "Efekt_Smuga1": L.zaczep(czolo, (0, 0, 0), "czoło bijaka")},
        {"Swiec_Pekniecie": {"neon": BLEKIT, "puls": 0.5}}, 0.5)
    uj = [{"nazwa": "przod", "obrot": widok_osi((0.8, 0.56, 0.04), (0.52, -0.74, 0.36)), "kamera": (0.0, 0.0, 1.0)},
          {"nazwa": "bok", "obrot": widok_osi((-0.78, 0.6, -0.05), (-0.52, -0.74, 0.3)), "kamera": (0.0, 0.05, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": widok_osi((0.35, 0.92, -0.1), (0.72, -0.1, 0.68)), "kamera": (0.0, 0.0, 1.0)}]
    return opis_broni("gory_epik_dzwonnik", paleta, cz, 4500, uj, {"Swiec_Pekniecie": {"budzet": 400, "neon": BLEKIT}}, ef)


# =========================================================================== DZWONNIK (epicki): Zwinięty Róg
@TT.tarcza("zwiniety_rog")
def zwiniety_rog():
    """Zwinięty Róg: barani róg zwinięty w okrągłą tarczę — złoty szpic po prawej, tuba grubieje zgodnie z zegarem
    i po pełnym obrocie chowa się pod szpicem; w środku drugi zwój i złoty guz. Fałdy jako rowki, dziesięć błękitnych
    pęknięć z ikony (Swiec_Pekniecia) położonych na krzywiźnie rogu, gładki złoty rant. Z tyłu deski i pasy."""
    K = 0.00165

    def px(x, yy):                                               # piksele złożonego podglądu broń + tarcza (1800 × 900)
        return (x - 1350) * K, (450 - yy) * K
    A = 390 * K
    ZD = 0.055                                                   # dno między zwojami
    cz = []
    # --- rant: jeden ton złota na całym obwodzie, tylko dwa połyski z ikony
    prz = [(-0.12, 0.0), (-0.02, 0.0), (0.0, 0.03), (0.0, 0.10), (-0.014, 0.142), (-0.042, 0.158), (-0.066, 0.146), (-0.082, 0.10), (-0.084, 0.05)]

    def ton_r(i, q):                                             # odcinki po 5,6°: połysk z ikony u góry z lewej, drugi u góry z prawej
        if i in (3, 4) and (16 <= q <= 23 or 10 <= q <= 13):
            return polysk(q, 16, 23, "zloto_jj", "zloto") if q > 14 else polysk(q, 10, 13, "zloto_j", "zloto")
        return {0: "zloto_cc", 1: "zloto_cc", 2: "zloto_c", 3: "zloto", 4: "zloto", 5: "zloto_j", 6: "zloto_c", 7: "zloto_cc", 8: "zloto_cc"}[i]
    cz.append(rant(A, A, prz, ton_r, 64).czesc("rant"))
    m = Siatka()
    c = m.w(P(0, 0, ZD))
    R = [m.w(P((A - 0.08) * math.cos(a), (A - 0.08) * math.sin(a), ZD)) for a in [2 * math.pi * j / 32 for j in range(32)]]
    for j in range(32):
        m.s((R[j], R[(j + 1) % 32], c), "rog_cc", (0, 0, 1))
    cz.append(m.czesc("dno"))
    cz.append(deski_tylu(A, A).czesc("deski z tylu"))

    # --- zwój zewnętrzny: krawędzie wewnętrzna i zewnętrzna (px od środka) po kącie; kąt maleje = zgodnie z zegarem
    kr = [(7, 202, 206), (2, 197, 219), (-6, 194, 238), (-18, 196, 270), (-32, 201, 305), (-48, 205, 332), (-64, 207, 341), (-90, 207, 343),
          (-135, 202, 343), (-180, 183, 343), (-225, 172, 343), (-270, 168, 343), (-315, 176, 343), (-345, 187, 343), (-356, 212, 343),
          (-368, 238, 343), (-382, 272, 343), (-396, 306, 343), (-406, 326, 343)]
    ks = np.array([-k[0] for k in kr], float)

    def kraw(k, i):
        return float(np.interp(-k, ks, [q[i] for q in kr]))
    fald = [-22, -46, -66, -107, -146, -183, -214, -237, -268, -300, -329]
    probki, stan = [], []
    gr = [7] + fald + [-406]
    for k, (a, b) in enumerate(zip(gr[:-1], gr[1:])):
        a2, b2 = a - (1.6 if k else 0), b + (1.6 if k < len(fald) else 0)
        n = max(2, int(round((a2 - b2) / 8.0)))
        for q in range(n + 1):
            probki.append(a2 + (b2 - a2) * q / n)
            stan.append((k, q, n, 1.0 + 0.045 * math.sin(math.pi * q / n)))
        if k < len(fald):
            probki.append(b)
            stan.append((-1, k, 0, 0.90))

    def h_zew(k):                                                # wysokość garbu: szpic niski, tuba pełna, drugi obieg schodzi pod szpic
        return float(np.interp(-k, [-7, 10, 40, 80, 330, 356, 380, 406], [0.03, 0.085, 0.128, 0.135, 0.135, 0.105, 0.07, 0.03]))
    rs = [(kraw(k, 1) + kraw(k, 2)) / 2 * K for k in probki]
    sr = [(r * math.cos(math.radians(k)), r * math.sin(math.radians(k))) for r, k in zip(rs, probki)]
    hw = [(kraw(k, 2) - kraw(k, 1)) / 2 * K for k in probki]
    hh = [h_zew(k) * s[3] for k, s in zip(probki, stan)]
    z0 = [ZD + 0.012 if k > -60 else ZD - 0.004 for k in probki]
    KZ = 8
    blyski = {4: (1, 3), 6: (1, 2), 8: (1, 3), 9: (1, 2), 10: (1, 2)}      # segment → odcinki z połyskiem

    def ton_z(i, j):                                             # j = 0 od środka tarczy, KZ − 1 przy rancie
        s, s2 = stan[i], stan[i + 1]
        zloty = probki[i] > -66 and probki[i + 1] >= -66
        if s[0] < 0 or s2[0] < 0:
            return "zloto_cc" if zloty else "rog_cc"
        if zloty:
            return ("zloto_c", "zloto_c", "zloto", "zloto_j", "zloto_jj" if s[1] < s[2] - 1 else "zloto_j", "zloto_j", "zloto", "zloto_c")[j]
        if s[0] in blyski and j == 5:
            return polysk(s[1], blyski[s[0]][0], blyski[s[0]][1], "rog_jj", "rog_j")
        dol = math.sin(math.radians(probki[i])) < -0.25          # na dole tarczy strona od rantu jest w cieniu (światło z góry)
        return ("rog" if dol else "rog_c", "rog", "rog", "rog", "rog_j", "rog_j", "rog", "rog_c")[j]
    cz.append(garb(Siatka(), sr, hw, hh, z0, ton_z, K=KZ, n=2.2, luk=[0.42 * w for w in hw]).czesc("zwoj zewnetrzny"))
    pole_z = wys_garbu(sr, hw, hh, z0, KZ, 2.2)

    # --- zwój wewnętrzny (lekko niżej od środka, jak na ikonie) z fałdami
    cw = px(1356, 470)
    fw = [62, 118, 172, 232, 295, 345]
    pr_w, st_w = [], []
    for k, a in enumerate(fw):
        b = fw[(k + 1) % len(fw)] + (360 if k == len(fw) - 1 else 0)
        n = max(3, int(round((b - a) / 11.0)))
        pr_w.append(a)
        st_w.append((-1, 0, 0, 0.90))
        for q in range(n + 1):
            pr_w.append(a + 2.6 + (b - a - 5.2) * q / n)
            st_w.append((k, q, n, 1.0 + 0.04 * math.sin(math.pi * q / n)))
    pr_w, st_w = pr_w[::-1], st_w[::-1]                          # zgodnie z zegarem: j = 0 od środka
    r1, r2 = 98 * K, 190 * K
    sw = [(cw[0] + (r1 + r2) / 2 * math.cos(math.radians(a)), cw[1] + (r1 + r2) / 2 * math.sin(math.radians(a))) for a in pr_w]
    hww, hhw = (r2 - r1) / 2, [0.150 * s[3] for s in st_w]
    KW = 7

    def ton_w(i, j):
        s, s2 = st_w[i], st_w[(i + 1) % len(st_w)]
        if s[0] < 0 or s2[0] < 0:
            return "rog_cc"
        if j == 4 and s[0] in (0, 1, 3):
            return polysk(s[1], 1, 3, "rog_jj", "rog_j")
        return ("rog_c", "rog", "rog", "rog_j", "rog_j", "rog", "rog_c")[j]
    cz.append(garb(Siatka(), sw, hww, hhw, ZD + 0.005, ton_w, K=KW, n=2.2, petla=True, luk=0.03).czesc("zwoj wewnetrzny"))
    pole_w = wys_garbu(sw + sw[:1], hww, hhw + hhw[:1], ZD + 0.005, KW, 2.2)

    # --- złoty guz: pierścień i kopuła
    cb = px(1372, 460)
    osg = OsObrotu(P(cb[0], cb[1], 0.0), (0, 0, 1), (0, 1, 0), [(0, 0.1), (0.3, 0.1)])
    prg = [(0.06, 108 * K), (0.185, 107 * K), (0.225, 99 * K), (0.232, 89 * K), (0.215, 80 * K), (0.175, 74 * K), (0.18, 70 * K), (0.225, 62 * K),
           (0.26, 45 * K), (0.278, 22 * K)]
    n = 28
    kol = [360.0 * j / n for j in range(n)]

    def ton_g(i, j):
        k = (kol[j] + 180.0 / n) % 360                           # kąt od góry, rośnie w lewo
        if i in (4, 5):
            return "zloto_cc"
        if i == 7 and 20 < k < 72:
            return "zloto_jj"
        if i >= 6:
            return "zloto_j" if 0 < k < 100 else ("zloto_c" if i == 6 and 150 < k < 300 else "zloto")
        if i == 2 and 10 < k < 60:
            return "zloto_jj"
        return {0: "zloto_c", 1: "zloto", 2: "zloto_j", 3: "zloto"}[i]
    cz.append(walec(osg, kol, prg, ton_g, (False, True)).czesc("guz"))

    def pole(x, yy):
        r = math.hypot(x - cb[0], yy - cb[1])
        w = [pole_z(x, yy), pole_w(x, yy), ZD]
        if r < 74 * K:
            w.append(float(np.interp(r, [22 * K, 45 * K, 62 * K, 70 * K, 74 * K], [0.278, 0.26, 0.225, 0.18, 0.175])))
        return max(w)
    # --- pęknięcia z ikony: górny zwój (z odnogą), środek i guz, prawy, lewy, dół lewy, dół, szpic
    neon = []
    for k, (lin, sz) in enumerate((
            ([(1572, 187), (1520, 193), (1474, 210), (1462, 250), (1432, 290)], [8, 8, 15, 11, 4]),
            ([(1474, 214), (1480, 262), (1474, 306)], [9, 4, 1]),
            ([(1335, 284), (1347, 312), (1361, 322), (1366, 349)], [4, 8, 8, 6]),
            ([(1369, 396), (1382, 425), (1406, 456), (1391, 492), (1380, 526)], [6, 8, 9, 8, 5]),
            ([(1500, 352), (1509, 382), (1498, 414), (1482, 434)], [3, 7, 7, 4]),
            ([(1262, 464), (1222, 466), (1207, 504), (1190, 528)], [5, 8, 7, 4]),
            ([(1318, 559), (1297, 575), (1293, 604), (1258, 629)], [5, 8, 7, 4]),
            ([(1218, 618), (1215, 660), (1184, 688), (1114, 690)], [5, 9, 9, 6]),
            ([(1410, 666), (1433, 698), (1419, 738), (1376, 790)], [6, 9, 8, 4]),
            ([(1532, 551), (1566, 551), (1598, 592)], [5, 7, 4]))):
        M, N = pekniecie_pola(lambda x, yy, h: P(x, yy, pole(x, yy) + h), [px(*q) for q in lin], [w * K for w in sz], "peknie",
                              wys=0.0165 if k != 1 else 0.0145, brzeg=0.011, krok=0.045)
        cz.append(M.czesc("brzeg pekniecia %d" % k))
        neon.append(N.czesc("pekniecie %d" % k))
    cz += L.swiec(neon, "Swiec_Pekniecia")
    cz += pasy_tarczy()
    paleta = dict(ROG, **ZLOTO)
    paleta.update(PASY)
    paleta.update({"peknie": "2C4A5C", "neon": BLEKIT})
    idt = TT.idt("zwiniety_rog")
    ef = L.efekty_wzor(idt, "Zwinięty Róg", SETY["gory_epik_dzwonnik"]["zestaw"], "wojownik", "55E6F2", "DDFBFF", "puls",
                       {"Efekt_Orbita": L.zaczep(P(cb[0], cb[1], 0.29), (90, 0, 0), "złoty guz; błysk przy bloku"),
                        "Efekt_Iskry": L.zaczep(P(cb[0], cb[1], 0.29), (0, 0, 0), "pęknięcie na guzie (puls)")},
                       {"Swiec_Pekniecia": {"neon": BLEKIT, "puls": 0.5}}, 0.5)
    ef["rodzaj"] = "tarcza"
    return TT.opis_tarczy("zwiniety_rog", paleta, cz, 4500, {idt: {"budzet": 4500}, "Swiec_Pekniecia": {"budzet": 500, "neon": BLEKIT}},
                          efekty=ef)


# =========================================================================== RATOWNIK SZCZYTÓW (rzadki): Czekan
STAL = {"stal": "A3B4C3", "stal_j": "CBD7DF", "stal_jj": "F1F6F8", "stal_c": "7D8FA8", "stal_cc": "636C90", "stal_t": "2E3550"}


@bron("gory_rzadki_ratownik")
def czekan():
    """Czekan: stalowa głowica z jednego kawałka — długi zakrzywiony dziób z zębami od spodu (strona uderzenia), po drugiej
    stronie szeroka łopatka, w środku dwa prawdziwe otwory (okrągły i trójkątny); lekko wygięte stylisko, niebieskie
    owinięcie ze sznurowaniem w zygzak i stalowy grot z uchem na dole."""
    ik = Ikona((218, 838), (470, 165), 0.00262, 238)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(obroc(m).czesc(nazwa, **kw))

    def os_x(y):                                                 # styliska lekko wygięte ku łopatce
        d = y / K + 238
        return K * float(np.interp(d, [0, 100, 240, 360, 510, 620, 700], [0, -4, -13, -18, -15, -5, 0]))
    # --- głowica: płyta środkowa z otworami i skośnym brzegiem
    T0, F0 = 0.078, 0.016
    zew = [ik(*q) for q in ((424, 198), (448, 214), (473, 231), (482, 217), (494, 210), (511, 211), (530, 222), (556, 243), (579, 214), (602, 174), (580, 152),
                            (556, 135), (530, 126), (505, 112), (478, 98), (452, 93), (425, 88), (404, 108), (424, 128), (437, 152), (434, 178))]
    if _pole2(zew) < 0:
        zew = zew[::-1]
    wew = odsun(zew, F0)
    c1, c2 = ik(481, 167), ik(556, 190)
    ot1 = [(c1[0] + 0.036 * math.cos(a), c1[1] + 0.036 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]
    ot2 = [ik(*q) for q in ((541, 180), (551, 175), (562, 182), (570, 199), (569, 208), (558, 205), (545, 196))]
    m = Siatka()
    for str_ in (1, -1):
        W0 = [m.w((x, y, str_ * (T0 - 0.022))) for x, y in zew]
        W1 = [m.w((x, y, str_ * T0)) for x, y in wew]
        petle = [[(v, tuple(p)) for v, p in zip(W1, wew)]]
        n = len(zew)
        for i in range(n):
            j = (i + 1) % n
            e = np.asarray(zew[j]) - np.asarray(zew[i])
            nn = norm([e[1], -e[0]])
            gora = 0.0 if zew[i][0] > 0.27 and zew[j][0] > 0.27 and nn[0] > 0.3 else float(nn @ np.array([-0.35, 0.94]))   # skos u góry jasny, od spodu w fiolecie
            m.s((W0[i], W0[j], W1[j], W1[i]), "stal_jj" if gora > 0.5 else ("stal_cc" if gora < -0.3 else "stal"), (nn[0], nn[1], str_))
            if str_ > 0:
                sp = [m.w((*zew[j], -(T0 - 0.022))), m.w((*zew[i], -(T0 - 0.022)))]
                m.s((W0[j], W0[i], sp[1], sp[0]), "stal_j" if gora > 0.5 else ("stal_cc" if gora < -0.3 else "stal_c"), (nn[0], nn[1], 0))
        for ot in (ot1, ot2):
            sr = np.mean(np.asarray(ot), axis=0)
            duzy = [tuple(sr + (np.asarray(q) - sr) * 1.36) for q in ot]
            A_ = [m.w((*q, str_ * T0)) for q in duzy]
            B_ = [m.w((*q, str_ * (T0 - 0.014))) for q in ot]
            C_ = [m.w((*q, 0.0)) for q in ot]
            petle.append([(v, q) for v, q in zip(A_, duzy)])
            for i in range(len(ot)):
                j = (i + 1) % len(ot)
                do = sr - (np.asarray(ot[i]) + np.asarray(ot[j])) / 2
                m.s((A_[i], A_[j], B_[j], B_[i]), "stal_t", (do[0], do[1], str_ * 0.3))
                m.s((B_[i], B_[j], C_[j], C_[i]), "stal_t", (do[0], do[1], 0))
        lico(m, petle, "stal", (0, 0, str_))
    dod(m, "glowica", ostre=38)
    # --- dziób: przekrój w romb (jaśniejsza połać u góry, ciemniejsza u dołu), od spodu pięć zębów
    gora = [ik(*q) for q in ((578, 150), (586, 158), (598, 171), (606, 184), (626, 212), (632, 221), (649, 249), (654, 259), (669, 286), (674, 297), (692, 352), (697, 392))]
    dol = [ik(*q) for q in ((547, 232), (552, 240), (553, 262), (571, 262), (592, 280), (592, 300), (607, 300), (627, 317), (628, 337), (642, 338), (659, 362), (694, 398))]
    gr = [0.070, 0.069, 0.066, 0.063, 0.054, 0.052, 0.047, 0.045, 0.039, 0.036, 0.022, 0.004]
    pier = []
    for g, d, h in zip(gora, dol, gr):
        g, d = np.asarray(g), np.asarray(d)
        s = d + (g - d) * 0.46
        g2, e = g + (d - g) * 0.16, min(0.014, h * 0.5)
        pier.append([(*g, 0.35 * h), (*g2, 0.8 * h), (*s, h), (*d, e), (*d, -e), (*s, -h), (*g2, -0.8 * h), (*g, -0.35 * h)])
    dod(powloka(pier, lambda i, j: ("stal_jj", "stal", "stal_c", "stal_cc", "stal_c", "stal", "stal_jj", "stal_j")[j]), "dziob", ostre=32)
    # --- łopatka: rozszerza się ku patrzącemu i do tyłu, boki opadają (rynienka) — spód widać z obu stron jak na ikonie
    lo = [((462, 122), 27, 0.066, 0.0), ((432, 106), 19, 0.074, 0.006), ((398, 95), 12, 0.096, 0.016), ((360, 86), 9, 0.126, 0.034), ((322, 79), 7.5, 0.152, 0.052),
          ((296, 74), 5, 0.166, 0.062), ((284, 72), 0.8, 0.168, 0.066)]
    pier = []
    for q, w, h, op in lo:
        s, y = ik(*q)
        w *= K
        fr = (1.0, 0.92, 0.5, 0.0, -0.5, -0.92, -1.0)
        pier.append([(s + 0.25 * w * (1 - 0.6 * f ** 2) - 0.3 * op * f * f, y + w * (1 - 0.6 * f ** 8) - op * f * f, h * f) for f in fr]
                    + [(s - 0.25 * w - 0.3 * op * f * f, y - w * (1 - 0.6 * f ** 8) - op * f * f, h * f) for f in fr[::-1]])
    dod(powloka(pier, lambda i, j: "stal_jj" if i >= 4 else ("stal_j" if j in (2, 3) else ("stal" if j < 6 or j == 13 else ("stal_cc" if j in (9, 10) else "stal_c")))),
        "lopatka", ostre=50)
    # --- stylisko z dwoma błyskami, tulejka pod głowicą
    dd = [352, 420, 500, 580, 640, 672]
    kat = [22.5 + 45 * j for j in range(8)]
    sr = [(os_x((d - 238) * K), (d - 238) * K) for d in dd]
    dod(tuba(sr, 0.078, 0.066, kat, lambda i, j: ("stal_cc", "stal_j", "stal_jj", "stal_j", "stal_cc", "stal_j", "stal_jj", "stal_c")[j], n=2.6), "stylisko")
    sr = [(os_x((d - 238) * K), (d - 238) * K) for d in (640, 645, 668, 678)]
    dod(tuba(sr, [0.083, 0.092, 0.092, 0.08], [0.072, 0.082, 0.082, 0.07], [30.0 * j for j in range(12)],
             lambda i, j: "stal_c" if i != 1 else metal("stal", "stal_j", "stal_c", "stal_jj", 12, 30)(j), n=2.4), "tulejka")
    # --- niebieskie owinięcie: sznurowanie w zygzak, mankiety na końcach
    def y(d):
        return (d - 238) * K
    nieb = ("nieb_j", "nieb", "nieb_c", "nieb_cc")
    dod(owijka(0.092, y(130), y(342), 6, nieb, nachyl=0.036, naprzem=True, x_y=os_x, sciecie=0.004), "owiniecie")
    dod(owijka(0.108, y(334), y(364), 1, nieb, x_y=os_x, sciecie=0.004), "mankiet gora")
    dod(owijka(0.106, y(108), y(136), 1, nieb, x_y=os_x, sciecie=0.004), "mankiet dol")
    # --- grot z uchem
    dg = [114, 104, 90, 78, 40, 8, 0]
    sr = [(os_x(y(d)), y(d)) for d in dg]
    g = tuba(sr, [0.09, 0.106, 0.112, 0.104, 0.056, 0.014, 0.002], [0.07, 0.08, 0.082, 0.076, 0.044, 0.012, 0.002], [22.5 + 45 * j for j in range(8)],
             lambda i, j: "stal_cc" if i == 0 else ("stal", "stal_j", "stal_jj", "stal_c", "stal", "stal_j", "stal_jj", "stal_c")[j], n=2.2)
    dod(g, "grot")
    for str_ in (1, -1):                                         # ucho grotu: trójkątna ramka z ciemnym dnem
        m = Siatka()
        s0, y0 = os_x(y(66)), y(66)
        troj = [(-0.034, 0.030), (0.034, 0.030), (0.040, 0.014), (0.008, -0.052), (-0.008, -0.052), (-0.040, 0.014)]

        def pow_g(yy):
            return float(np.interp(yy, [y(0), y(8), y(40), y(78), y(90)], [0.002, 0.012, 0.044, 0.076, 0.082])) * 0.97
        P_ = [[m.w((s0 + a * k, y0 + b * k, str_ * (pow_g(y0 + b * k) + h))) for a, b in troj] for k, h in ((1.45, -0.012), (1.28, 0.014), (0.92, 0.014), (0.80, 0.003))]
        for A_, B_, t in ((0, 1, "stal"), (1, 2, "stal_j"), (2, 3, "stal_t")):
            for i in range(6):
                j = (i + 1) % 6
                sr_ = np.array([troj[i][0] + troj[j][0], troj[i][1] + troj[j][1]]) / 0.08
                zn = {0: 1.0, 1: 0.0, 2: -1.0}[A_]
                m.s((P_[A_][i], P_[A_][j], P_[B_][j], P_[B_][i]), t, (sr_[0] * zn, sr_[1] * zn, str_ * (1.0 if A_ == 1 else 0.3)))
        m.s(P_[3], "stal_t", (0, 0, str_))
        dod(m, "ucho grotu %+d" % str_, ostre=40)
    paleta = dict(STAL, **{"nieb": "3F86C8", "nieb_j": "64A5DC", "nieb_c": "305E9E", "nieb_cc": "1B2A52"})
    uj = [{"nazwa": "przod", "obrot": widok_osi((0.346, 0.930, -0.10), (0.90, -0.33, 0.16)), "kamera": (0.0, 0.0, 1.0)},
          {"nazwa": "bok", "obrot": widok_osi((-0.35, 0.93, 0.05), (-0.93, -0.35, 0.1)), "kamera": (0.0, 0.05, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": widok_osi((0.2, 0.92, 0.3), (0.62, -0.3, 0.68)), "kamera": (0.0, 0.0, 1.0)}]
    return opis_broni("gory_rzadki_ratownik", paleta, cz, 4400, uj)


# =========================================================================== RATOWNIK SZCZYTÓW (rzadki): Łopata Lawinowa
@TT.tarcza("lopata_lawinowa")
def lopata_lawinowa():
    """Łopata Lawinowa: głęboka pomarańczowa szufla — grube, zaokrąglone ścianki z trzech stron, ściany rozchylone na
    zewnątrz, dno z długim środkowym grzbietem (przechodzi w tuleję i stalowy trzonek) i dwoma żebrami, stalowe ostrze
    w kształcie V na dole. Z tyłu gładka skorupa i pasy na przedramię."""
    K = 0.00186
    Y0 = 455.0                                                   # piksel środka tarczy (pion)

    def py(yy):
        return (Y0 - yy) * K
    ZP = 0.075                                                   # dno szufli
    cz = []
    # obrys (prawa połowa, od dolnego rogu przez górę): (x, y) w studach; wysokość ścianki rośnie od dołu
    XB, YB, YV = 236 * K, py(716), py(806)
    prawa = [(XB, YB, 0.105), (250 * K, py(660), 0.150), (262 * K, py(580), 0.185), (268 * K, py(490), 0.205), (266 * K, py(400), 0.215), (259 * K, py(330), 0.22),
             (252 * K, py(285), 0.22), (245 * K, py(250), 0.22), (230 * K, py(222), 0.22), (208 * K, py(204), 0.22), (178 * K, py(195), 0.22), (120 * K, py(191), 0.22),
             (40 * K, py(189), 0.22)]
    chain = prawa + [(-x, yy, h) for x, yy, h in prawa[::-1]]
    Q = np.array([c[:2] for c in chain])
    H = np.array([c[2] for c in chain])
    _T, N = _normalne(Q)                                         # idziemy przeciwnie do zegara: prawa strona = na zewnątrz
    #        (przesunięcie na zewnątrz, z jako ułamek H, stała z, ton)
    prz = [(-0.085, 0.0, 0.0), (-0.030, 0.42, 0.0), (0.0, 0.84, 0.0), (0.001, 0.94, 0.0), (-0.018, 1.0, 0.0), (-0.040, 0.99, 0.0), (-0.056, 0.90, 0.0),
           (-0.082, 0.30, 0.55 * ZP), (-0.108, 0.0, ZP)]
    m = Siatka()
    W = [[m.w(P(*(Q[i] + N[i] * d), H[i] * f + z)) for d, f, z in prz] for i in range(len(Q))]
    k = len(prz)
    for i in range(len(Q) - 1):
        lewa = i >= len(Q) // 2
        gorna = abs(N[i][1]) > 0.7 and abs(N[i + 1][1]) > 0.7
        for j in range(k - 1):
            t = ["pom_c", "pom_c", "pom", "pom_j", "pom_j", "pom_j", "pom_cc", "pom_cc"][j]
            if not lewa and j in (0, 1):
                t = "pom_cc" if j == 0 else "pom_c"
            if j in (6, 7) and not gorna:
                t = ("pom_cc" if j == 6 else "pom_c") if lewa else ("pom_c" if j == 6 else "pom")
            dd, dz = prz[j + 1][0] - prz[j][0], (H[i] * prz[j + 1][1] + prz[j + 1][2]) - (H[i] * prz[j][1] + prz[j][2])
            nn = norm(N[i] + N[i + 1])
            m.s((W[i][j], W[i + 1][j], W[i + 1][j + 1], W[i][j + 1]), t, (nn[0] * dz, nn[1] * dz, -dd))
    # dolne końce ścianek
    for i, zn in ((0, 1), (len(Q) - 1, -1)):
        m.s(W[i], "pom_c", (0, -1, 0))
    # --- dno: cień pod górną ścianką (falisty brzeg), reszta czysty pomarańcz; tył gładki
    n, i1 = len(Q), 6                                            # od punktu i1 obrysu w górę dno jest w cieniu ścianki
    wew = [(W[i][-1], tuple(Q[i] + N[i] * prz[-1][0])) for i in range(n)]
    dol = [(m.w(P(x, yy, ZP)), (x, yy)) for x, yy in ((-XB, YB - 0.004), (0.0, YV), (XB, YB - 0.004))]
    fala = [(0.33, -0.010), (0.18, -0.045), (0.05, 0.0), (-0.10, -0.035), (-0.24, -0.005)]
    yc = wew[i1][1][1]
    sr = [(m.w(P(x, yc + d, ZP)), (x, yc + d)) for x, d in fala]
    lico(m, [wew[i1:n - i1] + sr[::-1]], "pom_c", (0, 0, 1))
    lico(m, [wew[:i1 + 1] + sr + wew[n - 1 - i1:] + dol], "pom", (0, 0, 1))
    tyl = [(W[i][0], tuple(Q[i] + N[i] * prz[0][0])) for i in range(n)]
    dolt = [(m.w(P(x, yy, 0.0)), (x, yy)) for x, yy in ((-XB + 0.088, YB + (YV - YB) * 0.088 / XB), (0.0, YV), (XB - 0.088, YB + (YV - YB) * 0.088 / XB))]
    lico(m, [tyl + dolt], "pom_c", (0, 0, -1))
    cz.append(m.czesc("szufla", ostre=40))
    # --- stalowe ostrze: listwa w V z klinowym brzegiem
    m = Siatka()
    x0 = XB + 0.004
    pas = []
    for x, yy, dx, dy in ((-x0, YB, -0.012, -0.066), (-x0 * 0.5, (YB + YV) / 2, -0.004, -0.077), (0.0, YV, 0.0, -0.088), (x0 * 0.5, (YB + YV) / 2, 0.004, -0.077),
                          (x0, YB, 0.012, -0.066)):
        pas.append([(x, yy + 0.028, ZP + 0.006), (x + dx * 0.1, yy + 0.022, ZP + 0.020), (x + dx * 0.7, yy + dy * 0.62, ZP + 0.012), (x + dx, yy + dy, 0.045),
                    (x + dx, yy + dy, 0.035), (x, yy + 0.03, 0.004)])
        if abs(x) == x0:                                         # róg listwy schowany pod końcem ścianki (bez zęba z tyłu)
            pas[-1][-2:] = [(x * 0.95, yy + dy * 0.9, 0.035), (x * 0.80, yy + 0.034, 0.002)]
    powloka([[P(*q) for q in r] for r in pas], lambda i, j: ("stal_c", "stal", "stal_jj", "stal_c", "stal_cc", "stal_c")[j], m=m)
    cz.append(m.czesc("ostrze", ostre=30))
    # --- środkowy grzbiet: u góry okrągła tuleja wystająca nad ściankę, w środku najszerszy, na dole szpic
    yy = [138, 140, 150, 190, 240, 300, 365, 430, 500, 570, 640, 700, 742]
    hw = [0.062, 0.086, 0.092, 0.088, 0.080, 0.088, 0.100, 0.096, 0.080, 0.060, 0.040, 0.020, 0.001]
    hz = [0.165, 0.215, 0.232, 0.232, 0.222, 0.200, 0.170, 0.135, 0.100, 0.072, 0.048, 0.026, 0.004]
    hw, hz = np.array(hw), np.array(hz)
    m = tuba([(0.0, py(v)) for v in yy], hw, hz * 0.60, [30.0 * j for j in range(12)],
             lambda i, j: "pom_cc" if i == 0 else (polysk(i, 2, 6, "pom_jj", "pom_j") if j == 1 else ("pom_j" if j == 0 else ("pom" if j in (2, 3) else "pom_c"))),
             z=ZP + hz * 0.42, n=2.15)
    cz.append(na_tarcze(m).czesc("grzbiet"))
    osr = OsObrotu(P(0, 0, ZP + 0.097), (0, 1, 0), (0, 0, 1), [(0, 0.1), (1, 0.1)])
    kol = [360.0 * j / 14 for j in range(14)]
    me2 = metal("stal", "stal_j", "stal_cc", "stal_jj", 14, 60)
    cz.append(walec(osr, kol, [(py(150), 0.070), (py(84), 0.070), (py(74), 0.060), (py(72), 0.04)], lambda i, j: me2(j) if i == 0 else "stal_j", (False, True)).czesc("trzonek"))
    # --- dwa żebra na dnie: szpic u góry i u dołu, jasna lewa strona
    m = Siatka()
    for zn in (-1, 1):
        sr = [(zn * x * K, py(v)) for x, v in ((112, 282), (113, 296), (115, 340), (116, 420), (113, 500), (107, 580), (98, 660))]
        garb(m, sr, [0.004, 0.018, 0.024, 0.026, 0.023, 0.016, 0.0], [0.004, 0.026, 0.034, 0.036, 0.030, 0.018, 0.002], ZP - 0.003,
             lambda i, j: ("pom_jj" if 1 <= i <= 4 else "pom_j", "pom_j", "pom", "pom_c", "pom_c")[j], K=5)
    cz.append(m.czesc("zebra"))
    cz += pasy_tarczy()
    paleta = dict(STAL, **{"pom": "F6832B", "pom_j": "FBA24C", "pom_jj": "FDCB8A", "pom_c": "CF5C22", "pom_cc": "A3451F"})
    paleta.update(PASY)
    idt = TT.idt("lopata_lawinowa")
    uj = [{"nazwa": "przod", "obrot": (4, -14, -9), "kamera": (0.0, 0.06, 1.0)}, {"nazwa": "trzy_czwarte", "obrot": (-16, 40, 0), "kamera": (0.0, 0.06, 1.0)},
          {"nazwa": "tyl", "obrot": (-10, 150, 0), "kamera": (0.0, 0.06, 1.0)}]
    return TT.opis_tarczy("lopata_lawinowa", paleta, cz, 4500, {idt: {"budzet": 4500}}, ujecia=uj)


# =========================================================================== BACA Z HAL (zwykły): Ciupaga
MOSIADZ = {"mos": "D6A84E", "mos_j": "EFCB72", "mos_jj": "FCEBB4", "mos_c": "B0803C", "mos_cc": "7E5530"}


@bron("gory_zwykly_baca")
def ciupaga():
    """Ciupaga: jasny, sękaty kij ze skręconymi słojami, mosiężna głowica — tuleja, wachlarzowe ostrze z kremowym,
    wyostrzonym brzegiem (strona uderzenia) i zakrzywiony róg z tyłu; kij wystaje nad tuleję, na dole okuta stopka."""
    ik = Ikona((130, 835), (650, 72), 0.00222, 250)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(obroc(m).czesc(nazwa, **kw))
    KG, DG = 1.22, 806                                           # głowica o 22% większa niż w skali ikony (czytelna z daleka)
    gy = ik.ds(DG, 0)[1]

    def g(x, yy):                                                # punkt głowicy z pikseli ikony, powiększony wokół tulei
        s, y = ik(x, yy)
        return s * KG, gy + (y - gy) * KG

    def y(d):
        return ik.ds(d, 0)[1]
    # --- kij: lekko falujący, z dwoma sękami, słoje zakręcone wokół osi (wąskie ciemne i szersze jasne kolumny)
    def os_x(d):
        return K * (5.0 * math.sin(d / 95.0) + 4.0 * math.sin(d / 41.0 + 1.0)) * float(np.interp(d, [90, 160, 680, 760], [0, 1, 1, 0]))
    dd = [100, 140, 185, 230, 275, 320, 365, 410, 455, 500, 540, 575, 605, 632, 660, 695, 735, 770]
    rr = [31, 31, 32, 31.5, 32, 33, 33, 34, 36, 35, 36, 40, 44, 42, 36, 33, 34, 34]
    kat = [0, 34, 46, 92, 128, 139, 180, 214, 225, 270, 304, 316]   # wąskie kolumny = ciemne słoje
    sr = [(os_x(d), y(d)) for d in dd]
    n_o = len(dd)

    def ton_k(i, j):
        if j in (1, 4, 7, 10):                                   # ciemny słój z przerwami, zakończony szpicem
            f = (i + (0, 3, 1, 4)[(1, 4, 7, 10).index(j)]) % 7
            return ("/", "kij", "kij_c") if f == 0 else (("/", "kij_c", "kij") if f == 5 else ("kij" if f == 6 else "kij_c"))
        if j in (2, 8):
            return polysk((i + j) % 9, 1, 4, "kij_jj", "kij_j")
        return "kij_j" if j in (3, 9) else ("kij_cj" if j in (0, 11, 6) else "kij")
    dod(tuba(sr, [r * K * 1.12 for r in rr], [r * K * 1.12 for r in rr], kat, ton_k, skret=13.0), "kij")
    # sęk: owalna zmarszczka z ciemnym oczkiem z przodu i z tyłu
    for str_, d0 in ((1, 600), (-1, 560)):
        m = Siatka()
        s0, y0, r0 = os_x(d0), y(d0), float(np.interp(d0, dd, rr)) * K * 1.12
        W = [[m.w((s0 + 0.030 * k * math.cos(a), y0 + 0.052 * k * math.sin(a), str_ * (math.sqrt(max(0.0, r0 ** 2 - (0.030 * k * math.cos(a)) ** 2)) + h)))
              for a in [2 * math.pi * q / 10 for q in range(10)]] for k, h in ((1.25, -0.008), (1.0, 0.012), (0.62, 0.012), (0.42, 0.004))]
        for (a, b, t) in ((0, 1, "kij_cj"), (1, 2, "kij_j"), (2, 3, "kij_c")):
            for q in range(10):
                q2, u = (q + 1) % 10, 2 * math.pi * (q + 0.5) / 10
                zn = (1.0, 0.0, -1.0)[a]
                m.s((W[a][q], W[a][q2], W[b][q2], W[b][q]), t, (math.cos(u) * zn, math.sin(u) * zn, str_ * (1.0 if a == 1 else 0.4)))
        m.s(W[3], "kij_c", (0, 0, str_))
        dod(m, "sek %+d" % str_)
    # --- stopka: pierścień i rozszerzony kielich
    dr = OsObrotu((0, 0, 0), (0, 1, 0), (0, 0, 1), [(-0.7, 0.09), (1.7, 0.09)])
    n = 16
    kol = [360.0 * j / n for j in range(n)]
    me = metal("mos", "mos_j", "mos_c", "mos_jj", n, 40)
    prof = [(y(-6), 0.060), (y(-3), 0.100), (y(8), 0.122), (y(28), 0.124), (y(66), 0.106), (y(92), 0.090), (y(95), 0.112), (y(103), 0.120), (y(119), 0.120),
            (y(127), 0.110), (y(128), 0.07)]
    dod(walec(dr, kol, prof, lambda i, j: {0: "mos_c", 1: "mos", 5: "mos_cc", 6: "mos_c", 8: "mos_j", 9: "mos_c"}.get(i) or me(j), (True, False)), "stopka")
    # --- tuleja głowicy i koniec kija nad nią
    y1, y2 = gy + (y(738) - gy) * KG, gy + (y(868) - gy) * KG
    prof = [(y1 - 0.002, 0.085), (y1, 0.116), (y1 + 0.014, 0.126), (y2 - 0.014, 0.126), (y2, 0.116), (y2 + 0.002, 0.085)]
    dod(walec(dr, kol, prof, lambda i, j: {0: "mos_c", 1: "mos_c", 3: "mos_j", 4: "mos_c"}.get(i) or me(j)), "tuleja", ostre=60)
    k12 = [30.0 * j for j in range(12)]
    dod(walec(dr, k12, [(y2 - 0.02, 0.080), (y2 + 0.045, 0.086), (y2 + 0.10, 0.098), (y2 + 0.118, 0.094), (y2 + 0.122, 0.066), (y2 + 0.118, 0.052)],
              lambda i, j: "kij_c" if i == 0 and j in (2, 5, 9) else ("kij_j" if i == 3 or (i < 3 and j in (3, 4)) else ("kij_c" if i == 4 else "kij")), (False, True)),
        "koniec kija")
    # --- ostrze: wachlarz od tulei do łuku; kolumny w poprzek, ostatni pas to kremowe, wyostrzone ostrze
    gora = [g(*q) for q in ((632, 150), (672, 178), (715, 187), (763, 181), (800, 170), (808, 166))]
    dol = [g(*q) for q in ((592, 222), (626, 262), (643, 303), (646, 350), (634, 394), (629, 402))]
    wyb = [0.0, 0.010, 0.040, 0.092, 0.122, 0.130]
    gr = [0.066, 0.056, 0.044, 0.034, 0.013, 0.003]
    KO = 9
    # łuk ostrza wzdłuż kierunku od tulei
    ku = norm(np.asarray(gora[-1]) + np.asarray(dol[-1]) - np.asarray(gora[0]) - np.asarray(dol[0]))
    pier = []
    for a, b, w, h in zip(gora, dol, wyb, gr):
        a, b = np.asarray(a), np.asarray(b)
        lin = [a + (b - a) * v + ku * w * 4 * v * (1 - v) for v in np.linspace(0, 1, KO)]
        prz, tyl = [], []
        for q, p in enumerate(lin):
            hh = h * (0.45 if q in (0, KO - 1) else 1.0)
            prz.append((p[0], p[1], hh))
            tyl.append((p[0], p[1], -hh))
        pier.append(prz + tyl[::-1])

    def ton_o(i, j):
        if j in (KO - 1, 2 * KO - 1):
            return "mos_j" if j == 2 * KO - 1 else "mos_cc"
        q = j if j < KO else 2 * KO - 2 - j                      # 0 = górny róg ostrza, KO − 2 = dolny
        if i >= 3:
            return "ostrze_j" if q in (1, 5) and i == 3 else "ostrze"
        if q == 0:
            return "mos_j"
        if q == 2:
            return polysk(i, 0, 2, "mos_jj", "mos_j") if j < KO else "mos_jj"
        return "mos_j" if q in (1, 3) else ("mos_c" if q >= KO - 3 else "mos")
    dod(powloka(pier, ton_o), "ostrze", ostre=40)
    # --- róg z tyłu: gruby u nasady, zagięty ku dołowi
    lo = [((575, 122), 28), ((548, 112), 24), ((520, 107), 19.5), ((492, 107), 14.5), ((468, 113), 9), ((450, 122), 3.5), ((444, 126), 0.6)]
    sr = [g(*q) for q, _r in lo]
    ra = [r * K * KG for _q, r in lo]
    dod(tuba(sr, ra, [r * 0.86 for r in ra], [36.0 * j for j in range(10)],
             lambda i, j: polysk(i, 1, 4, "mos_jj", "mos_j") if j in (1, 3) else ("mos_j" if j in (0, 2, 4, 9) else ("mos_c" if j in (5, 8) else "mos_cc"))), "rog")
    paleta = dict(MOSIADZ, **{"kij": "DDB189", "kij_j": "EFC9A2", "kij_jj": "FADDBD", "kij_c": "9A6B4E", "kij_cj": "C6946F", "ostrze": "F3DFAE", "ostrze_j": "FFF6DC"})
    uj = [{"nazwa": "przod", "obrot": widok_osi((0.576, 0.810, 0.05), (0.80, -0.57, 0.12)), "kamera": (0.0, 0.0, 1.0)},
          {"nazwa": "bok", "obrot": widok_osi((-0.576, 0.810, 0.0), (-0.80, -0.57, 0.15)), "kamera": (0.0, 0.05, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": widok_osi((0.2, 0.95, 0.15), (0.66, -0.15, 0.72)), "kamera": (0.0, 0.0, 1.0)}]
    return opis_broni("gory_zwykly_baca", paleta, cz, 4400, uj)


# =========================================================================== BACA Z HAL (zwykły): Krążek Sera
def krater(m, c, r, z, gl, tony, n=16, warga=0.010, P3=P):
    """Dziura w płaskim licu: jasna warga, ściana (ciemna u góry z lewej, jaśniejszy sierp u dołu z prawej) i dno.
    tony = (warga, ściana, sierp, dno). Zwraca pętlę [(wierzchołek, (x, y))] do wycięcia w lico()."""
    kt = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    pr = [(1.0, 0.0), (0.93, warga), (0.84, warga * 0.4), (0.74, -gl * 0.55), (0.50, -gl * 0.92)]
    W = [[m.w(P3(c[0] + r * u * math.cos(a), c[1] + r * u * math.sin(a), z + h)) for a in kt] for u, h in pr]
    dno = m.w(P3(c[0], c[1], z - gl))
    for q in range(n):
        q2, a = (q + 1) % n, kt[q] + math.pi / n
        sierp = math.cos(a + math.pi / 4) > 0.25                 # dół i prawa strona: ściana łapie światło
        for i in range(4):
            t = tony[0] if i < 2 else (tony[2] if sierp else tony[1])
            zn = 1.0 if i == 0 else -1.0
            m.s((W[i][q], W[i][q2], W[i + 1][q2], W[i + 1][q]), t, (math.cos(a) * zn, math.sin(a) * zn, 0.7))
        m.s((W[4][q], W[4][q2], dno), tony[3], (0, 0, 1))
    return [(v, (c[0] + r * math.cos(a), c[1] + r * math.sin(a))) for v, a in zip(W[0], kt)]


@TT.tarcza("krazek_sera")
def krazek_sera():
    """Krążek Sera: gruby żółty krąg z prawdziwymi dziurami (dziewięć w licu, każda z jasną wargą i sierpem światła),
    kulistymi wygryzieniami na krawędzi i w pomarańczowym boku; w środku stalowy guz. Z tyłu pasy na przedramię."""
    K = 0.00186
    X0, Y0_ = 1298, 440

    def px(x, yy):
        return (x - X0) * K, (Y0_ - yy) * K
    R, G = 0.645, 0.25                                           # promień i grubość kręgu
    cz = []
    #    wygryzienia: (kąt, promień kuli, wysokość środka, wsunięcie środka od brzegu) — sześć na krawędzi lica (None = na wylot,
    #    widać w sylwetce), sześć w boku
    kesy = [(66, 0.066, 0.215, 0.012), (25, 0.072, 0.20, 0.010), (139, 0.082, None, 0.0), (201, 0.070, None, 0.0), (253, 0.072, 0.20, 0.010), (311, 0.080, 0.205, 0.014),
            (2, 0.050, 0.10, -0.012), (45, 0.052, 0.09, -0.012), (98, 0.050, 0.10, -0.012), (170, 0.048, 0.09, -0.012), (228, 0.050, 0.10, -0.012), (284, 0.052, 0.09, -0.012)]
    kesy.sort()
    #        z,    promień względem R (zaokrąglone krawędzie)
    poz = [(0.0, -0.030), (0.012, -0.008), (0.040, 0.0), (0.070, 0.002), (0.100, 0.003), (0.130, 0.003), (0.160, 0.002), (0.190, 0.0), (0.222, -0.004), (0.241, -0.014),
           (G, -0.024)]                                           # do lica 42°: krawędź lica twarda (ostre 35), światło równe
    KK = 7                                                       # kolumn na wygryzienie (−1 … 1)
    kol = []                                                     # kolumna: (wygryzienie albo None, u, kąt)
    for i, (k, r, zc, w) in enumerate(kesy):
        for u in np.sin(np.linspace(-math.pi / 2, math.pi / 2, KK)):
            kol.append((i, float(u), k))
        k2 = kesy[(i + 1) % len(kesy)][0] + (360 if i == len(kesy) - 1 else 0)
        sz1, sz2 = math.degrees(r / R), math.degrees(kesy[(i + 1) % len(kesy)][1] / R)
        a, b = k + sz1, k2 - sz2
        n = max(0, int(round((b - a) / 6.6)) - 1)
        for q in range(n):
            kol.append((None, 0.0, a + (b - a) * (q + 1) / (n + 1)))

    def punkt(kl, z, dr):
        i, u, k = kl
        r0 = R + dr
        if i is None:
            return k, r0
        _k, r, zc, w = kesy[i]
        h = r * r - ((z - zc) ** 2 if zc is not None else 0.0)
        if h <= 0:
            return k + math.degrees(u * r / R * 0.5), r0
        s = math.sqrt(h)
        return k + math.degrees(u * s / R), r0 - s * math.sqrt(max(0.0, 1 - u * u)) * (0.85 if zc is None else 1.0)
    pier = []
    for z, dr in poz:
        w = []
        for kl in kol:
            k, r = punkt(kl, z, dr)
            w.append((r * math.cos(math.radians(k)), r * math.sin(math.radians(k)), z))
        pier.append(w)
    m = Siatka()
    W = [[m.w(P(*p)) for p in r] for r in pier]
    n = len(kol)

    def w_kesie(i, j):
        a, b = kol[j], kol[(j + 1) % n]
        if a[0] is None or a[0] != b[0]:
            return False
        _k, r, zc, w = kesy[a[0]]
        return zc is None or abs((poz[i][0] + poz[i + 1][0]) / 2 - zc) < r
    for i in range(len(poz) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            k = math.radians(kol[j][2] + (0 if kol[j][0] is not None else 4))
            if w_kesie(i, j):
                u = (kol[j][1] + kol[j2][1]) / 2
                t = "dz_j" if u * math.cos(k) - (0.25 if math.sin(k) > 0 else -0.25) < -0.05 else "dz"
            else:
                t = "bok_c" if i < 2 else ("ser_j" if i >= 8 else "bok")
            m.s((W[i][j], W[i][j2], W[i + 1][j2], W[i + 1][j]), t)
    V = np.asarray(m.V)
    c0 = np.asarray(P(0, 0, 0))
    f = m.F[4 * n + 1]                                           # kontrola strony ścian: bok patrzy na zewnątrz
    if float(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ ((V[f[0]] - c0) * np.array([1, 1, 0]))) < 0:
        for f in m.F:
            f.reverse()
    # --- lico z dziurami i gładki tył
    dz = [((1222, 212), 43), ((1446, 285), 40), ((1106, 366), 30), ((1512, 458), 27), ((1104, 586), 38), ((1197, 615), 17), ((1399, 622), 40), ((1257, 697), 13),
          ((1316, 262), 14)]
    petle = [[(v, p[:2]) for v, p in zip(W[-1], pier[-1])]]
    for (x, yy), r in dz:
        petle.append(krater(m, px(x, yy), r * K * 1.12, G, min(0.105, r * K * 1.0), ("ser_j", "dz", "dz_j", "dz") if r > 14 else ("ser", "bok", "bok_j", "bok"),
                            n=16 if r > 30 else 10, warga=0.009 if r > 14 else 0.004))
    lico(m, petle, "ser", (0, 0, 1))
    lico(m, [[(v, p[:2]) for v, p in zip(W[0], pier[0])]], "bok_c", (0, 0, -1))
    cz.append(m.czesc("ser", ostre=35))
    # --- stalowy guz
    cb = px(1288, 437)
    osg = OsObrotu(P(cb[0], cb[1], 0.0), (0, 0, 1), (0, 1, 0), [(0, 0.1), (0.3, 0.1)])
    pr = [(G - 0.01, 0.188), (G + 0.022, 0.187), (G + 0.048, 0.174), (G + 0.052, 0.156), (G + 0.040, 0.138), (G + 0.022, 0.130), (G + 0.030, 0.122), (G + 0.068, 0.104),
          (G + 0.094, 0.074), (G + 0.106, 0.038)]
    n = 28
    kol = [360.0 * j / n for j in range(n)]

    def ton_g(i, j):
        k = (kol[j] + 180.0 / n) % 360                           # kąt od góry, rośnie w lewo
        if i in (4, 5):
            return "guz_cc"
        if i == 7 and 25 < k < 75:
            return "guz_jj"
        if i >= 6:
            return "guz_c" if i <= 7 and 160 < k < 290 else "guz_z"
        return "guz_c" if i == 0 else ("guz_jj" if i == 2 and 15 < k < 60 else ("guz_j" if i == 2 or (i == 1 and k < 110) else "guz"))
    cz.append(walec(osg, kol, pr, ton_g, (False, True)).czesc("guz"))
    cz += pasy_tarczy()
    paleta = dict(PASY, **{"ser": "FBCB52", "ser_j": "FEE490", "bok": "EFA440", "bok_j": "F7BD58", "bok_c": "D08536", "dz": "B4682B", "dz_j": "E0983C",
                           "guz": "979DB2", "guz_j": "BFC5D3", "guz_jj": "F2F6F6", "guz_c": "74748C", "guz_cc": "4D4C63", "guz_z": "B1C2BD"})
    idt = TT.idt("krazek_sera")
    uj = [{"nazwa": "przod", "obrot": (3, -20, 0), "kamera": (0.0, 0.06, 1.0)}, {"nazwa": "trzy_czwarte", "obrot": (-16, 40, 0), "kamera": (0.0, 0.06, 1.0)},
          {"nazwa": "tyl", "obrot": (-10, 150, 0), "kamera": (0.0, 0.06, 1.0)}]
    return TT.opis_tarczy("krazek_sera", paleta, cz, 4500, {idt: {"budzet": 4500}}, ujecia=uj)


# =========================================================================== NARCIARZ ŻÓŁTODZIÓB (zwykły): Miecz z Narty
CZERWIEN = {"cz": "E4483B", "cz_j": "F2705C", "cz_jj": "FBB9A6", "cz_c": "BC343C", "cz_cc": "8C2236"}


def utnij_wypukly(Q, a, b):
    """Część wypukłego wielokąta Q po lewej stronie prostej a → b (Sutherland–Hodgman)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a

    def str_(p):
        return d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])
    wyn = []
    for i in range(len(Q)):
        p, q = np.asarray(Q[i], float), np.asarray(Q[(i + 1) % len(Q)], float)
        sp, sq = str_(p), str_(q)
        if sp >= 0:
            wyn.append(p)
        if sp * sq < 0:
            wyn.append(p + (q - p) * (sp / (sp - sq)))
    return wyn


@bron("gory_zwykly_narciarz")
def miecz_z_narty():
    """Miecz z Narty: czerwona narta z zaokrąglonym dziobem i stalowymi krawędziami jako klinga (dwa białe skośne pasy to
    pola lica, nie naklejki), na niej wiązanie — stalowy przód ze śrubą i skrzydełkami, taśma i pięta; wygięty stalowy
    jelec z zawiniętymi końcami, rękojeść ze sznurowaniem i czerwona pętla na końcu."""
    ik = Ikona((243, 838), (655, 62), 0.00244, 158)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(obroc(m).czesc(nazwa, **kw))

    def y(d):
        return ik.ds(d, 0)[1]
    # --- klinga: obrys narty (półszerokość po długości), krawędź ze stali, lico pocięte skośnymi pasami
    HN, WN = 0.044, 53 * K
    dl = [(232, 0.90), (330, 0.915), (480, 0.93), (620, 0.965), (720, 0.995), (775, 1.0)]
    luk = [(775 + 97 * math.sin(a), math.cos(a) ** 0.92) for a in [math.pi / 2 * q / 9 for q in range(1, 9)]]
    pr = [(w * WN, y(d)) for d, w in dl + luk] + [(0.0, y(872))]
    zew = pr + [(-x, yy) for x, yy in pr[-2::-1]]
    # pasy z ikony: linie w (d, s) — cztery proste przecinające całą nartę pod tym samym skosem
    nach = 118.0                                                 # o ile pas schodzi ku rękojeści w poprzek narty (px na szerokość 2·WN)
    lin = [(ik.ds(d + nach / 2, -56), ik.ds(d - nach / 2, 56)) for d in (572, 592, 616, 664)]
    f = 0.016
    wew = [np.asarray(p) for p in odsun(zew, f)]
    # punkty przecięcia pasów z brzegiem lica dochodzą do obu obrysów (bez pęknięć na styku)
    z2, w2 = [], []
    for i in range(len(zew)):
        j = (i + 1) % len(zew)
        z2.append(np.asarray(zew[i]))
        w2.append(wew[i])
        cie = []
        for a, b in lin:
            a, b = np.asarray(a), np.asarray(b)
            d, e = b - a, wew[j] - wew[i]
            mian = d[0] * e[1] - d[1] * e[0]
            if abs(mian) < 1e-12:
                continue
            t = (d[0] * (a[1] - wew[i][1]) - d[1] * (a[0] - wew[i][0])) / mian
            if 1e-6 < t < 1 - 1e-6:
                cie.append(t)
        for t in sorted(cie):
            z2.append(np.asarray(zew[i]) + (np.asarray(zew[j]) - np.asarray(zew[i])) * t)
            w2.append(wew[i] + (wew[j] - wew[i]) * t)
    m = Siatka()
    n = len(z2)
    B0, B1 = [m.w((*p, 0.019)) for p in z2], [m.w((*p, -0.019)) for p in z2]
    for str_, B in ((1, B0), (-1, B1)):
        W = [m.w((*p, str_ * HN)) for p in w2]
        for i in range(n):
            j = (i + 1) % n
            e = z2[j] - z2[i]
            nn = norm([e[1], -e[0]])
            t = "cz_j" if nn[0] < -0.2 or nn[1] > 0.6 else "cz_c"
            m.s((B[i], B[j], W[j], W[i]), t if str_ > 0 else ("cz_c" if t == "cz_c" else "cz"), (nn[0], nn[1], str_ * 1.0))
        pola = []
        reszta = [np.asarray(p) for p in w2]
        for k, (a, b) in enumerate(lin):                         # od dziobu… pasy numerowane od rękojeści
            pola.append(utnij_wypukly(reszta, b, a))
            reszta = utnij_wypukly(reszta, a, b)
        pola.append(reszta)
        for q, ton in zip(pola, ("cz", "cz_jj", "cz", "cz_jj", "cz") if str_ > 0 else ("cz_c", "cz_j", "cz_c", "cz_j", "cz_c")):
            v = []
            for p in q:
                k = int(np.argmin([np.abs(p - r).max() for r in w2]))
                v.append((W[k], tuple(w2[k])))
            v = [a for a, b in zip(v, v[1:] + v[:1]) if a[0] != b[0]]
            lico(m, [v], ton, (0, 0, str_))
    for i in range(n):
        j = (i + 1) % n
        e = z2[j] - z2[i]
        nn = norm([e[1], -e[0]])
        m.s((B1[i], B1[j], B0[j], B0[i]), "stal_j" if nn[0] < 0 else "stal_c", (nn[0], nn[1], 0))
    dod(m, "narta", ostre=28)

    # --- wiązanie na licu (przód narty): płyta, przód ze śrubą i skrzydełkami, taśma, pięta
    def klocek(nazwa, prof, ton, sx=0.0, n=2.8, KK=8, **kw):     # prof: [(d, półszerokość px, wysokość studa), …]
        m = garb(Siatka(), [(sx * K, y(d)) for d, _w, _h in prof], [w * K for _d, w, _h in prof], [h for _d, _w, h in prof], HN - 0.006, ton, K=KK,
                 P3=lambda x, yy, z: (x, yy, z), n=n)
        dod(m, nazwa, **kw)
    # kierunek w górę: j = 0 po prawej, ostatnie po lewej (światło)
    klocek("plyta wiazania", [(262, 23, 0.028), (266, 25, 0.034), (480, 24, 0.034), (486, 21, 0.028)], lambda i, j: ("szary_cc", "szary_cc", "szary_c", "szary_c", "szary_c", "szary_c", "szary", "szary")[j])
    klocek("pieta", [(250, 34, 0.05), (258, 40, 0.085), (300, 39, 0.105), (326, 33, 0.108), (346, 27, 0.088), (354, 22, 0.06)],
           lambda i, j: ("szary_cc", "szary_c", "szary_c", "szary", "szary", "szary_j" if i < 4 else "szary", "szary_j", "szary_c")[j], ostre=42)
    klocek("tasma", [(350, 15, 0.052), (358, 16, 0.060), (398, 16, 0.060), (404, 15, 0.052)], lambda i, j: ("szary_cc", "szary_cc", "tasma", "tasma", "tasma", "tasma", "szary_c", "szary_c")[j])
    klocek("wiazanie dol", [(388, 24, 0.05), (394, 30, 0.078), (424, 35, 0.092), (430, 34, 0.078)], lambda i, j: ("szary_cc", "szary_c", "szary", "szary", "szary", "szary_j", "szary_j", "szary_c")[j], ostre=42)
    klocek("wiazanie srodek", [(428, 33, 0.080), (433, 36, 0.104), (450, 37, 0.108), (455, 35, 0.092)], lambda i, j: ("szary_cc", "szary_cc", "szary_c", "szary_c", "szary_c", "szary", "szary", "szary_c")[j], ostre=42)
    klocek("wiazanie przod", [(452, 33, 0.085), (457, 35, 0.108), (478, 32, 0.104), (496, 24, 0.088), (508, 14, 0.062), (514, 5, 0.030)],
           lambda i, j: ("stal_cc", "stal_c", "stal", "stal", "stal", polysk(i, 1, 3, "stal_jj", "stal_j"), "stal_j", "stal_c")[j])
    for zn in (-1, 1):
        klocek("skrzydelko %+d" % zn, [(426, 5, 0.03), (432, 10, 0.056), (456, 11, 0.060), (468, 8, 0.05), (474, 3, 0.03)],
               lambda i, j: ("szary_c", "szary", "szary_j", "szary_c")[j], sx=zn * 41, KK=4, n=2.2)
    sr0 = (0.0, y(476))
    osb = OsObrotu((sr0[0], sr0[1], 0.0), (0, 0, 1), (0, 1, 0), [(0, 0.1), (0.3, 0.1)])
    zs = HN + 0.094
    dod(walec(osb, [36.0 * j for j in range(10)], [(zs - 0.02, 0.028), (zs + 0.014, 0.026), (zs + 0.016, 0.017), (zs + 0.005, 0.013)],
              lambda i, j: ("stal_c", "stal_jj", "szary_cc")[i], (False, True)), "sruba", ostre=50)

    # --- jelec: gruby stalowy pręt wygięty ku klindze, końce zawinięte
    pk = [(300, 566), (288, 552), (275, 560), (272, 582), (285, 612), (312, 640), (349, 660), (390, 670), (425, 667), (444, 652), (446, 635), (432, 630)]
    Q = BG.przepr(BG.chaikin(np.array([ik(*q) for q in pk]), 2), 0.040)
    nq = len(Q)
    t = np.linspace(0, 1, nq)
    ra = np.interp(t, [0, 0.10, 0.25, 0.5, 0.75, 0.90, 1.0], [0.026, 0.036, 0.043, 0.050, 0.043, 0.036, 0.026])
    # idziemy od lewej do prawej: kąt 0° = strona rękojeści (prawo od kierunku), 180° = strona klingi
    dod(tuba(Q, ra, ra * 1.25, [36.0 * j for j in range(10)], lambda i, j: ("stal_c", "stal_c", "stal", "stal_j", "stal_jj", "stal_jj", "stal_j", "stal", "stal_c", "stal_cc")[j]), "jelec")
    # --- rękojeść i pętla
    dod(owijka(0.078, y(70), y(226), 5, ("owij_j", "owij", "owij_c", "owij_cc"), nachyl=0.030, naprzem=True, sciecie=0.004), "rekojesc")
    dr = OsObrotu((0, 0, 0), (0, 1, 0), (0, 0, 1), [(-0.7, 0.09), (1.7, 0.09)])
    dod(walec(dr, [30.0 * j for j in range(12)], [(y(64), 0.07), (y(65), 0.090), (y(78), 0.092), (y(82), 0.07)], lambda i, j: ("cz_cc", "cz" if j % 6 not in (1, 2) else "cz_j", "cz_c")[i]), "pierscien")
    nq = 16
    kt = [2 * math.pi * q / nq for q in range(nq)]
    Q = [(33 * K * (1.0 - 0.16 * math.sin(a)) * math.cos(a), y(27) + 33 * K * math.sin(a)) for a in kt]
    dod(tuba(Q, 0.037, 0.050, [45.0 * j + 22.5 for j in range(8)], lambda i, j: ("cz_c", "cz", "cz", "cz_j" if 4 <= i <= 9 else "cz", "cz_c", "cz", "cz", "cz_c")[j], petla=True, n=2.3), "petla")
    paleta = dict(CZERWIEN, **{"stal": "8E9DB6", "stal_j": "B4C1D2", "stal_jj": "E4EBF2", "stal_c": "687896", "stal_cc": "47536F",
                               "szary": "77757F", "szary_j": "A3A5AE", "szary_c": "565059", "szary_cc": "39333E", "tasma": "4B4148",
                               "owij": "4F7C93", "owij_j": "77A4B4", "owij_c": "3B5A74", "owij_cc": "1D2B40"})
    uj = [{"nazwa": "przod", "obrot": widok_osi((0.469, 0.883, 0.0), (0.88, -0.46, 0.14)), "kamera": (0.0, 0.0, 1.0)},
          {"nazwa": "bok", "obrot": widok_osi((-0.469, 0.883, 0.0), (-0.88, -0.46, 0.15)), "kamera": (0.0, 0.05, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": widok_osi((0.25, 0.93, 0.2), (0.62, -0.2, 0.75)), "kamera": (0.0, 0.0, 1.0)}]
    return opis_broni("gory_zwykly_narciarz", paleta, cz, 4400, uj)


# =========================================================================== NARCIARZ ŻÓŁTODZIÓB (zwykły): Sanki-Talerz
@TT.tarcza("sanki_talerz")
def sanki_talerz():
    """Sanki-Talerz: czerwone plastikowe sanki — gruby, zawinięty rant, głęboka misa w cieniu od góry, sześć wytłoczonych
    pól między żebrami, wypukły środek i prawdziwy owalny uchwyt na wylot u góry. Z tyłu dno talerza i pasy."""
    K = 0.00166

    def px(x, yy):
        return (x - 1350) * K, (450 - yy) * K
    A = 390 * K
    cz = []
    n = 72                                                       # kolumna co 5°; kolumna q = kąt 5q … 5(q + 1)
    kt = [5.0 * q for q in range(n)]
    #      promień (px), z, ton
    prof = [(0, 0.150), (60, 0.149), (112, 0.143), (138, 0.128), (150, 0.100), (158, 0.094), (166, 0.096), (232, 0.096), (262, 0.098), (274, 0.112), (306, 0.124), (330, 0.158),
            (343, 0.196), (356, 0.216), (370, 0.218), (383, 0.200), (390, 0.170), (388, 0.120), (376, 0.062), (340, 0.020), (240, 0.006), (0, 0.004)]
    IP, IK_ = 8, 11                                              # pierścienie, między którymi siedzi otwór (r 262 … 330)
    QL, QP = 22, 14                                              # kolumny otworu: 70° … 110°
    IT = 19                                                      # pierścień tyłu, w którym otwór wychodzi (r 340 … 240)
    pb, qb = 73 * K, 24 * K                                      # półosie otworu
    r_ot = 289 * K

    def smuga(q, a, b):                                          # połysk wzdłuż obwodu (kolumny a … b)
        w = polysk(q, a, b, "cz_jj", "cz_j")
        return (w[0], w[2], w[1]) if isinstance(w, tuple) else w
    WNE = {8: ("cz_cc", "cz_c"), 9: ("cz_c", "cz"), 10: ("cz_c", "cz"), 11: ("cz_cc", "cz_c")}       # rząd → (w cieniu, w świetle)

    def ton_t(i, q):
        if i in WNE:                                             # misa: cień u góry i z lewej, granica skośna przez wszystkie rzędy
            c, j = WNE[i]
            a, b = 8 + i - 8, 41 + i - 8
            if q == a:
                return ("/", c, j)
            if q == b:
                return ("/", j, c)
            if a < q < b:
                return c
            return smuga(q, 57, 67) if i == 10 and 56 <= q <= 68 else j
        if i == 1 and 22 <= q <= 27:
            return smuga(q, 22, 27)
        if i == 2 and 55 <= q <= 65:
            return smuga(q, 55, 65)
        if i == 13 and 21 <= q <= 30:
            return smuga(q, 21, 30)
        return {0: "cz_j", 1: "cz_j", 2: "cz_j", 3: "cz_j", 4: "cz_cc", 5: "cz_cc", 6: "cz", 7: "cz", 12: "cz_j", 13: "cz_j", 14: "cz_j", 15: "cz", 16: "cz_c", 17: "cz_c",
                18: "cz_c"}.get(i, "cz_cc")
    m = Siatka()
    W = []
    for r, z in prof:
        W.append(m.w(P(0, 0, z)) if r == 0 else [m.w(P(*TT.polar(k, r * K, z))) for k in kt])

    def z_lica(r):
        return float(np.interp(r / K, [p[0] for p in prof[:16]], [p[1] for p in prof[:16]]))
    for i in range(len(prof) - 1):
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        for q in range(n):
            q2 = (q + 1) % n
            if (IP <= i < IK_ or i == IT) and QP <= q < QL:      # otwór: lico i tył
                continue
            a = math.radians(kt[q] + 2.5)
            na = (-(z1 - z0) * math.cos(a), -(z1 - z0) * math.sin(a), (r1 - r0) * K)
            t = ton_t(i, q)
            if isinstance(W[i], int):
                m.s((W[i], W[i + 1][q], W[i + 1][q2]), t if not isinstance(t, tuple) else t[2], na)
            elif isinstance(W[i + 1], int):
                m.s((W[i][q], W[i][q2], W[i + 1]), t, na)
            else:
                A_, B_, C_, D_ = W[i][q], W[i][q2], W[i + 1][q2], W[i + 1][q]
                if isinstance(t, tuple):
                    m.s((A_, B_, C_), t[1], na)
                    m.s((A_, C_, D_), t[2], na)
                else:
                    m.s((A_, B_, C_, D_), t, na)
    # --- otwór uchwytu: łatka między siatką talerza a elipsą, warga i ściana na wylot
    ce = np.array([0.0, r_ot])

    def pas_kolumn(i0, i1):                                      # obwód łatki: dół z prawej na lewą, lewy bok, góra, prawy bok
        w = [W[i0][q] for q in range(QP, QL + 1)] + [W[i][QL] for i in range(i0 + 1, i1 + 1)]
        return w + [W[i1][q] for q in range(QL - 1, QP - 1, -1)] + [W[i][QP] for i in range(i1 - 1, i0, -1)]
    brzeg = pas_kolumn(IP, IK_)
    nb = len(brzeg)
    katy = [math.radians(-90 + 180.0 * (QL - QP) / nb - 360.0 * i / nb) for i in range(nb)]

    def elipsa(d, dz, dno=None):
        w = []
        for a in katy:
            p = ce + np.array([(pb + d) * math.cos(a), (qb + d) * math.sin(a)])
            w.append(m.w(P(p[0], p[1], dno if dno is not None else z_lica(float(np.hypot(*p))) + dz)))
        return w
    E1, E2, E3, E4 = elipsa(0.026, -0.002), elipsa(0.016, 0.014), elipsa(0.0, 0.008), elipsa(-0.002, 0, 0.013)
    for i in range(nb):
        j = (i + 1) % nb
        a = katy[i] - math.pi / nb
        na = np.array([math.cos(a) * qb, math.sin(a) * pb])
        na = na / np.linalg.norm(na)
        m.s((brzeg[i], brzeg[j], E1[j], E1[i]), "cz_c", (0, 0, 1))
        m.s((E1[i], E1[j], E2[j], E2[i]), "cz_j", (na[0], na[1], 1))
        m.s((E2[i], E2[j], E3[j], E3[i]), "cz_j", (-na[0], -na[1], 2))
        m.s((E3[i], E3[j], E4[j], E4[i]), "cz_cc", (-na[0], -na[1], 0))
    kol_t = W[IT + 1][QP:QL + 1] + W[IT][QP:QL + 1][::-1]        # tył: ta sama elipsa, obwód od środka (r 240) do rantu (r 340)
    lico(m, [[(v, (m.V[v][0], m.V[v][1] - TT.YC)) for v in kol_t], [(v, (m.V[v][0], m.V[v][1] - TT.YC)) for v in E4]], "cz_cc", (0, 0, -1))
    cz.append(m.czesc("talerz"))
    # --- żebra między polami i krótkie łuki domykające pola od strony rantu
    m = Siatka()
    for k in (0, 57, 123, 180, 237, 303):
        e = np.array([math.cos(math.radians(k)), math.sin(math.radians(k))])
        sr = [e * r * K for r in (140, 152, 200, 250, 266, 276)]
        gora = 40 < k < 200
        garb(m, sr, [0.026, 0.021, 0.018, 0.018, 0.021, 0.024], [0.030, 0.030, 0.026, 0.026, 0.030, 0.034], [0.090, 0.088, 0.090, 0.090, 0.090, 0.092],
             lambda i, j: ("cz_cc", "cz_j", "cz_j", "cz", "cz_cc")[j] if math.cos(math.radians(k)) > 0.1 or k in (0,) else ("cz_cc", "cz", "cz_j", "cz_j", "cz_cc")[j], K=5, n=2.6)
    cz.append(m.czesc("zebra"))
    cz += pasy_tarczy()
    paleta = dict(CZERWIEN, **PASY)
    paleta.update({"cz": "E54A3A", "cz_j": "F0654F", "cz_jj": "FBB49F", "cz_c": "BE343B", "cz_cc": "96263A"})
    idt = TT.idt("sanki_talerz")
    return TT.opis_tarczy("sanki_talerz", paleta, cz, 4500, {idt: {"budzet": 4500}})


# =========================================================================== rejestracja z tabeli SETY
def _punkty_kontroli_bez_orbity():
    """Broń bez efektów (zwykła, rzadka) nie ma osi Efekt_Orbita: kontrola bierze wtedy wszystkie punkty jako stałe."""
    if getattr(U.punkty_kontroli, "gory", False):
        return
    stara = U.punkty_kontroli

    def nowa(id_, punkty, katy=24):
        if id_ in SETY and SETY[id_]["rzadkosc"] in ("zwykly", "rzadki"):
            return [p for Q in punkty.values() for p in Q], []
        return stara(id_, punkty, katy)
    nowa.gory = True
    U.punkty_kontroli = nowa


def zarejestruj():
    """Wszystkie bronie i tarcze z SETY w katalogach L i TT (w pamięci procesu)."""
    _punkty_kontroli_bez_orbity()
    L.SKRYPT = TT.SKRYPT = SKRYPT
    for id_, s in SETY.items():
        slowo = RZADKOSCI[s["rzadkosc"]][2]
        ark = s.get("arkusz", id_ + ".jpg")
        rodz = s["rodzaj"] if s["rodzaj"] in KLIPY else None
        if id_ in BRONIE:
            L.IKONY[id_] = (os.path.join(ARKUSZE, ark), s.get("pole_broni", POLE_BRONI), 1.0)
            L.BRONIE[id_] = BRONIE[id_]
            L.NAZWY[id_] = "%s / %s (%s, %s Gór, Lv %d)" % (s["bron"], s["bron_en"], s["zestaw"], slowo, s["poziom"])
            L.KLASY[id_] = "wojownik"
            L.AKTORZY[id_] = dict(L._AK["wojownik"], klipy=s.get("klipy", KLIPY[rodz]), atak=s.get("cios", CIOS[rodz]))
            L.RODZAJE_BRONI[id_] = s["rodzaj"]
            if s.get("pochylenie"):
                L.POCHYLENIE[id_] = s["pochylenie"]
        t = s.get("tarcza")
        if t and t in TT.BRONIE:
            TT.IKONY[t] = (s.get("pole_tarczy", POLE_TARCZY), 1.0, False, os.path.join(ARKUSZE_ABS, ark))
            TT.NAZWY_PL[t] = "%s / %s (%s, %s, Góry, Lv %d)" % (s["tarcza_pl"], s["tarcza_en"], s["zestaw"], slowo, s["poziom"])
            TT.ZESTAWY[t] = (s["zestaw"], "gory", RZADKOSCI[s["rzadkosc"]][1])
            TT.ODCHYLKI[t] = s.get("odchylki_tarczy", "—")
            TT.MIECZE[t] = id_ if id_ in BRONIE and os.path.isfile(os.path.join(BG.WYNIK, id_ + ".glb")) else None
            TT.POCHYLENIE[TT.idt(t)] = s.get("pochylenie_tarczy", TT.POCHYLENIE_DOM)
            if s["rzadkosc"] in ("epicki", "legenda") and t not in TT.Z_EFEKTAMI:
                TT.Z_EFEKTAMI = tuple(TT.Z_EFEKTAMI) + (t,)
            if s["rzadkosc"] == "legenda" and t not in TT.LEGENDY:
                TT.LEGENDY = tuple(TT.LEGENDY) + (t,)


def _popraw_rzadkosc():
    """legendy_wdrozenie.json wpisuje „legendary” każdej broni katalogu — tu wraca rzadkość z SETY."""
    sc = os.path.join(L.WYNIK, "legendy_wdrozenie.json")
    if not os.path.isfile(sc):
        return
    with open(sc, encoding="utf-8") as f:
        d = json.load(f)
    zm = False
    for i, s in SETY.items():
        rz = RZADKOSCI[s["rzadkosc"]][0]
        if i in d and d[i].get("rzadkosc") != rz:
            d[i]["rzadkosc"], zm = rz, True
    if zm:
        with open(sc, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)


# =========================================================================== plansza setu
def plansza_setu(id_):
    """Ikony setu z arkusza (rząd 7 pól) i pod nimi modele: broń, tarcza, kot z bronią i tarczą, zbroja (rendery ostatnich
    budów). Wynik: wynik/bronie_gladkie/_zestaw_<id>.jpg."""
    import tempfile
    from PIL import Image, ImageDraw
    s, t = SETY[id_], SETY[id_].get("tarcza")
    fn, fb, _fs = BG._czcionki()
    W, K = 2200, 420
    ark = Image.open(os.path.join(ARKUSZE_ABS, s.get("arkusz", id_ + ".jpg"))).convert("RGB")
    ark.thumbnail((W, 420), Image.LANCZOS)
    rz = os.path.join(tempfile.gettempdir(), "zbroje_gladkie_rendery")
    r1 = [(os.path.join(L.CACHE, "%s_%s.png" % (id_, u)), "broń: " + o) for u, o in
          (("przod", "jak na ikonie"), ("trzy_czwarte", "kielich" if id_ == "gory_legenda_pasterz" else "3/4"), ("bok", "druga strona"))]
    r2 = [(os.path.join(L.CACHE, "%s_kot_%s.jpg" % (id_, u)), "broń: " + o) for u, o in (("spoczynek", "spoczynek"), ("atak", "cios"))]
    if t:
        r1 += [(os.path.join(TT.CACHE, "tarcza_%s_%s.png" % (t, u)), "tarcza: " + o) for u, o in
               (("przod", "przód"), ("trzy_czwarte", "3/4"))]
        r2 += [(os.path.join(TT.CACHE, "tarcza_%s_tyl.png" % t), "tarcza: tył"),
               (os.path.join(TT.CACHE, "tarcza_%s_kot_spoczynek.jpg" % t), "tarcza: spoczynek"),
               (os.path.join(TT.CACHE, "tarcza_%s_kot_atak.jpg" % t), "tarcza: cios")]
    r3 = [(os.path.join(rz, "%s_kot_czlowiek_%s.jpg" % (id_, u)), "zbroja: " + o) for u, o in
          (("idle_przod", "przód"), ("idle_tyl", "tył"), ("atak_bohater", "cios"))]
    rzedy = [r for r in ([x for x in rr if os.path.isfile(x[0])] for rr in (r1, r2, r3)) if r]
    im = Image.new("RGB", (W, 80 + ark.height + 20 + len(rzedy) * (K + 46) + 10), "#1d1729")
    d = ImageDraw.Draw(im)
    d.text((20, 18), "%s / %s — %s, Lv %d, Góry (Wojownik): ikony i modele 3D" % (
        s["zestaw"], s["zestaw_en"], RZADKOSCI[s["rzadkosc"]][2], s["poziom"]), font=fb, fill="#ffffff")
    im.paste(ark, ((W - ark.width) // 2, 80))
    y = 80 + ark.height + 20
    for r in rzedy:
        x = (W - len(r) * (K + 10)) // 2
        for sc, podpis in r:
            BG._wklej(im, Image.open(sc), x, y, K, K)
            d.text((x + 4, y + K + 6), podpis, font=fn, fill="#cfc6e6")
            x += K + 10
        y += K + 46
    wyj = os.path.join(L.WYNIK, "_zestaw_%s.jpg" % id_)
    im.save(wyj, quality=90)
    return wyj


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    zarejestruj()
    if argv and argv[0] == "zestaw":
        print(os.path.relpath(plansza_setu(argv[1]), REPO))
        return 0
    if argv and argv[0] == "tarcze":
        argv = argv[1:]
        if "--tylko" not in argv:
            argv = argv + ["--tylko", ",".join(s["tarcza"] for s in SETY.values() if s.get("tarcza") in TT.BRONIE)]
        return TT.main(argv)
    if "--tylko" not in argv:
        argv = argv + ["--tylko", ",".join(i for i in SETY if i in BRONIE)]
    rc = L.main(argv)
    _popraw_rzadkosc()
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
