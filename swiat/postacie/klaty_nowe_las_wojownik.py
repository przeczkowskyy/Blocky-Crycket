# -*- coding: utf-8 -*-
"""KLATY NOWE — Las, Wojownik (5 zestawów, D-251, 8.12.2026): klata od nowa metodą z klaty_nowe.py.
Status: propozycja (seria po pilocie przyjętym przez Karola; do przeglądu przed wdrożeniem).

Zestawy (stare klaty: zbroje_gladkie_las_wojownik.py, interfejs `Zestaw.rzecz("klata", …)` bez zmian):
  las_woj1  Napierśnik z Tary          — tara do prania w drewnianej ramie na lnianej koszuli, sznurki
  las_woj2  Kolczuga z Kapsli          — ciemna tunika z kapsli (czerwone, niebieskie, zielone, żółte) na ogniwach
  las_woj3  Napierśnik z Patelni       — dwie patelnie związane sznurem na zgrzebnej koszuli, trzecia na plecach
  las_woj4  Przeszywanica Babci        — pikowana kamizelka z łatek na guziki, brązowy szalowy kołnierz i lamówki
  las_woj5  Kirys Giermka              — stalowy kirys na niebieskiej tunice, skórzane szelki i paski, plisowany naramiennik

Wspólne: tułów jak w pilocie (KN.T_FL), pas Pawła y 0,665–0,875, dół klaty z przodu ≥ 0,935, głowa kota zasłania
wszystko nad y 1,85 (nic nad barkami), ramię wychodzi z barku na x ≈ 0,56–0,86 — sznurki i szelki nie przechodzą
przez ramię ani głowę, więc z przodu urywają się pod głową, a na plecach zaczynają pod nią.
"""
import math

import numpy as np

from swiat.postacie import klaty_nowe as KN
from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ

Tors, plat, lustro_siatki, sciezka, walec_obly = KN.Tors, KN.plat, KN.lustro_siatki, KN.sciezka, KN.walec_obly
prostokat, elipsa_sy, ramka_klamry, plaskorzezba = KN.prostokat, KN.elipsa_sy, KN.ramka_klamry, KN.plaskorzezba
loft, kula, stozek, lustro = ZG.loft, ZG.kula, ZG.stozek, ZG.lustro

T = KN.T_FL                          # tułów jak w pilocie (A ≈ 0,74, B ≈ 0,6–0,72)
PACHA_Y = 1.37                       # dół wycięcia pachy
S_BARK = 0.335                       # przód pachy (s) i początek ramienia
S_PLECY = 0.665                      # tył pachy


def _lw():
    """Stary moduł Wojownika Lasu (zestawy W1…W5 z paletami) — leniwie, jak w pilocie."""
    return __import__("swiat.postacie.zbroje_gladkie_las_wojownik", fromlist=["W1"])


# =========================================================================== wspólne części
def spod(S, ton, jasny, ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12, waga=0.5):
    """Bryła pod spodem (schowany tułów): przekrój tułowia − 0,012, płaskie dno ≥ 0,96, kopuła ≤ 0,02 u dołu."""
    return loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys],
                [T.przekroj(y)[1] - 0.012 for y in ys], ton, n=3.4, segm=28, kopula=kopula, ile=8,
                tony=[{"ny": [0.6, 1.0], "ton": jasny}], waga_budzetu=waga)


def bok_pachy(zn, y_dol, y_gora, s_pacha=S_BARK, tyl=False):
    """Krawędź boczna płata od dołu do góry: pion przy szwie bocznym (s = ±0,5), łuk pachy, dojście do ramienia.
    Przód: zn = +1 prawa krawędź (s > 0), zn = −1 lewa; tył (tyl=True): zn = +1 lewa krawędź płata pleców (s od 0,5),
    zn = −1 prawa (s do 1,5)."""
    if not tyl:
        pts = [(0.5, y_dol), (0.5, 1.2)] + elipsa_sy((0.5, PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7) + [
            (s_pacha, y_gora)]
        return [(zn * s, y) for s, y in pts]
    pts = [(0.5, y_dol), (0.5, 1.2)] + elipsa_sy((0.5, PACHA_Y + 0.18), 0.165, 0.18, 270, 360, 7) + [
        (S_PLECY, y_gora)]
    return pts if zn > 0 else [(2.0 - s, y) for s, y in pts]


def tunika_przod(S, grub, ton, szyja=((0.0, 1.70), (0.05, 1.76), (0.115, 1.825)), yg=1.825, dol=0.935, nu=14, nv=9,
                 subsurf=1, brzeg=0.05, h=0.0):
    """Cały przód tuniki bez rękawów jednym płatem (s −0,5…+0,5): dół z lekkim rozchyleniem, wycięty dekolt `szyja`
    (para (s_abs, y) od środka na zewnątrz), bark zaokrąglony ku pasze, pachy wycięte."""
    d = [(-0.5, 0.965), (-0.36, 0.94), (-0.2, dol + 0.005), (0.0, dol), (0.2, dol + 0.005), (0.36, 0.94),
         (0.5, 0.965)]
    bark = [(0.2, yg - 0.005), (0.28, yg - 0.035), (S_BARK, yg - 0.085)]
    g = [(-s, y) for s, y in reversed(bark)] + [(-s, y) for s, y in reversed(szyja[1:])] + [(szyja[0][0], szyja[0][1])] \
        + list(szyja[1:]) + bark
    return plat(S, T, d, g, bok_pachy(-1, 0.965, yg - 0.085), bok_pachy(1, 0.965, yg - 0.085), h, grub, ton, nu=nu,
                nv=nv, subsurf=subsurf, brzeg=brzeg)


def tunika_tyl(S, grub, ton, yg=1.8, dol=0.93, nu=16, nv=9, subsurf=1, brzeg=0.05, h=0.0):
    """Plecy: od szwu pod lewą pachą (s 0,5) przez środek pleców do prawej; kołnierz niżej (głowa odchyla się w tył),
    dół rozchylony nad pasem (środek nad nasadą ogona)."""
    d = [(0.5, 0.965), (0.7, 0.94), (1.0, dol), (1.3, 0.94), (1.5, 0.965)]
    g = [(S_PLECY, yg), (0.85, yg - 0.035), (1.0, yg - 0.05), (1.15, yg - 0.035), (2 - S_PLECY, yg)]
    return plat(S, T, d, g, bok_pachy(1, 0.965, yg, tyl=True), bok_pachy(-1, 0.965, yg, tyl=True), h, grub, ton,
                nu=nu, nv=nv, subsurf=subsurf, brzeg=brzeg)


def lamowka_pach(S, g, ton, r=0.022, yg=1.825, szyja=None, tony=None, dod=0.0):
    """Lamówki (wypukłe wałki) po łukach pach — przód i tył, obie strony — i, gdy podano `szyja`, wokół dekoltu."""
    cz = []
    for zn in (1, -1):
        for tyl in (False, True):
            lista = bok_pachy(zn, 0.965, yg - 0.085 if not tyl else yg - 0.0, tyl=tyl)[2:]
            cz.append(sciezka(S, T, lista, g + dod, r, ton, segm=5, ile=len(lista) + 2, stala=False,
                              tony=tony or []))
    if szyja:
        pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])
        cz.append(sciezka(S, T, pts, g + dod, r, ton, segm=5, ile=len(pts) + 2, stala=False, tony=tony or []))
    return cz


def prost_x(x0, x1, y0, y1, nx=2, ny=3):
    """Cztery brzegi prostokąta o bokach równoległych w x (a nie w s) — dla ram, belek i pasów na przodzie."""
    xs = np.linspace(x0, x1, nx)
    ys = np.linspace(y0, y1, ny)
    return ([(T.s_z_x(x, y0), y0) for x in xs], [(T.s_z_x(x, y1), y1) for x in xs],
            [(T.s_z_x(x0, y), y) for y in ys], [(T.s_z_x(x1, y), y) for y in ys])


def krazek(S, s, y, h, profil, ton, tony=None, skala=(1.0, 1.0, 1.0), segm=8, obrot=0.0, **kw):
    """Bryła obrotowa (profil (r, y), oś Y lokalnie = normalna powierzchni) położona na tułowiu w (s, y), odsunięta
    o h wzdłuż normalnej — korek, kapsel, patelnia, guzik. Przód: s = 0 środek."""
    P, N = T.punkt_i_normalna(float(s), float(y))
    c = P + N * h
    rx = math.degrees(math.atan2(math.hypot(N[0], N[2]), N[1]))
    ry = math.degrees(math.atan2(N[0], N[2]))
    cz = {"typ": "obrot", "siatka": S, "profil": [[round(a, 4), round(b, 4)] for a, b in profil],
          "srodek": [round(float(v), 4) for v in c], "skala": list(skala), "rot": [round(rx, 3), round(ry, 3),
                                                                                   round(obrot, 3)],
          "segm": segm, "ton": ton, "tony": tony or [], "kropki": [], "bez_decymacji": True}
    cz.update(kw)
    return cz


def petla(S, srodek, rx, ry, ton, r=0.022, k0=20, k1=340, ile=12, z=0.0):
    """Pętla sznurka stojąca w płaszczyźnie XY (przód): łuk elipsy od k0 do k1 stopni wokół srodek = (x, y, z)."""
    pts = [(srodek[0] + rx * math.cos(math.radians(k0 + (k1 - k0) * i / (ile - 1.0))),
            srodek[1] + ry * math.sin(math.radians(k0 + (k1 - k0) * i / (ile - 1.0))), srodek[2]) for i in range(ile)]
    return loft(S, pts, r, r, ton, segm=5, kopula=0.6, ile=ile, bez_decymacji=True)


# =========================================================================== WOJOWNIK 1 — napierśnik z tary
# Ikona (pasek las_wojownik1_ikony, pole 512–1024): drewniana rama (poprzeczka u góry wystaje, dwa słupki, dolna
# belka), w ramie blacha falista (poziome żłobienia, przetarta, rdzawe plamy), u góry w rogach pętle liny, z prawego
# dołu zwisa lina z postrzępionym końcem. Odwzorowanie: lniana koszula bez rękawów (ikona jej nie pokazuje — stara klata
# też ją miała), na niej tara; liny nie przechodzą przez głowę ani ramię: pętle u góry rogów, na plecach X ze sznurka.
W1_KOSZ = 0.045                       # grubość koszuli


def _w1_ton_koszuli(s, y, u, v, rola):
    if rola != "zew":
        return "kd"
    return "k"


def woj1_klata():
    S = "Klata"
    lw = _lw()
    g = W1_KOSZ
    cz = [spod(S, "k", "kj")]
    szyja = ((0.0, 1.74), (0.07, 1.79), (0.14, 1.825))
    cz.append(tunika_przod(S, g, _w1_ton_koszuli, szyja=szyja, nu=11, nv=6))
    cz.append(tunika_tyl(S, g, _w1_ton_koszuli, nu=11, nv=6))
    pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])          # lamówka dekoltu
    cz.append(sciezka(S, T, pts, g + 0.004, 0.02, "kd", segm=5, ile=len(pts) + 2, stala=False))
    # --- rama tary: poprzeczka (wystaje z obu stron), dwa słupki, dolna belka; światło ramy zasłania blacha
    hr, gr = g + 0.002, 0.085
    ton_b = lambda s, y, u, v, r: "bd" if r == "rant" else ("bj" if r == "zew" and (v > 0.82 or u < 0.07) else "b")
    for x0, x1, y0, y1, nx, ny in ((-0.56, 0.56, 1.68, 1.80, 5, 3), (-0.5, 0.5, 0.975, 1.08, 5, 3),
                                   (-0.5, -0.38, 1.08, 1.68, 3, 5), (0.38, 0.5, 1.08, 1.68, 3, 5)):
        d_, g_, l_, p_ = prost_x(x0, x1, y0, y1, nx, ny)
        cz.append(plat(S, T, d_, g_, l_, p_, hr, gr, ton_b, nu=nx, nv=ny, subsurf=1, brzeg=0.1))
    # --- blacha falista w ramie: spód ciemny, żebra poziome jaśniejsze na wierzchu
    d_, g_, l_, p_ = prost_x(-0.39, 0.39, 1.07, 1.69, 5, 4)
    gb = 0.06
    cz.append(plat(S, T, d_, g_, l_, p_, hr, gb, lambda s, y, u, v, r: "md", nu=6, nv=5, subsurf=0, brzeg=0.1))
    hz = hr + gb
    for k, y in enumerate(np.linspace(1.12, 1.65, 9)):
        xs = (-0.385, -0.19, 0.0, 0.19, 0.385)
        cz.append(sciezka(S, T, [(T.s_z_x(x, y), y) for x in xs], hz + 0.004, 0.027, "md", segm=5, ile=7,
                          plaska=0.7, tony=[{"ny": [0.35, 1.0], "ton": "m"}]))
    for s_, y_, rx_, ry_ in ((T.s_z_x(0.3, 1.18), 1.18, 0.09, 0.04), (T.s_z_x(0.22, 1.26), 1.26, 0.05, 0.03),
                             (T.s_z_x(-0.28, 1.58), 1.58, 0.06, 0.035)):    # rdzawe zacieki w żebrach
        cz.append(kula(S, T.p(s_, y_, hz + 0.02), 1.0, "o", skala=(rx_, ry_, 0.012), segm=8, n=4, bez_decymacji=True))
    # --- pętle liny w górnych rogach (stoją na poprzeczce, ≤ 1,85) i końcówki liny w ramie
    for zn in (1, -1):
        q = T.punkt(T.s_z_x(0.5 * zn, 1.74), 1.74, hr + gr + 0.012)
        cz.append(petla(S, (q[0], q[1] + 0.045, q[2]), 0.05, 0.06, "l", r=0.024, z=0))
        cz.append(sciezka(S, T, [(T.s_z_x(0.5 * zn, 1.78), 1.78), (T.s_z_x(0.46 * zn, 1.72), 1.72)], hr + gr + 0.02,
                          0.02, "ld", segm=5, ile=3))
    # --- lina z postrzępionym końcem w prawym dolnym rogu (krótka: pas Pawła zaczyna się niżej, y ≤ 0,875)
    q = T.p(T.s_z_x(0.505, 1.0), 1.0, hr + gr + 0.015)
    cz.append(kula(S, q, 0.052, "l", skala=(1.0, 0.8, 0.8), segm=8, n=5, tony=[{"ny": [0.4, 1.0], "ton": "y"}],
                   bez_decymacji=True))
    for dx in (-0.016, 0.0, 0.016):
        cz.append(stozek(S, (q[0] + dx * 0.5, q[1] - 0.02, q[2]), (q[0] + dx * 1.4, q[1] - 0.085, q[2] + 0.01), 0.022,
                         "ld" if dx else "l", segm=4, bez_decymacji=True))
    # --- plecy: dwa sznurki w X od barków do przeciwległych dolnych rogów, pętle u góry
    for zn in (1, -1):
        sa, sb = 1.0 - zn * 0.28, 1.0 + zn * 0.3
        cz.append(sciezka(S, T, [(sa + (sb - sa) * t_, 1.78 - 0.79 * t_) for t_ in np.linspace(0.0, 1.0, 5)],
                          g + 0.026, 0.026, "l", segm=5, ile=12, stala=False,
                          tony=[{"ny": [-1.0, -0.3], "ton": "ld"}]))
        cz.append(kula(S, T.p(sa, 1.78, g + 0.03), 0.05, "ld", skala=(1.0, 0.8, 0.8), segm=6, n=4,
                       bez_decymacji=True))
    cz.append(kula(S, T.p(1.0, 1.36, g + 0.045), 0.05, "ld", skala=(1.0, 1.0, 0.7), segm=6, n=4, bez_decymacji=True))
    prz = lw.W1.rzecz("klata", "Napierśnik z Tary", "Washboard Breastplate",
                      {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz, zakrywa=["UpperTorso"])
    return prz


KN.KLATY["las_woj1"] = woj1_klata


# =========================================================================== WOJOWNIK 2 — kolczuga z kapsli
# Ikona (pole 512–1024 paska): siatka kapsli — czerwone, niebieskie, zielone i żółte krążki z karbowanym srebrnym
# brzegiem, w szachownicę, spięte cienkimi ogniwami (drucik zygzakiem między rzędami); pod szyją wycięcie z ciemnymi
# kapslami, na barkach po kępie kapsli, dół poszarpany. Odwzorowanie: ciemna tunika (ogniwa), na niej kapsle (obrotowe
# krążki z karbowanym rantem, wklęsłym środkiem) w rzędach przesuniętych o pół kroku, zygzaki drucików między rzędami;
# środkowa trójka kapsli pod szyją ciemna. Kapsle bez pach (pachy wycięte w tunice) — rzędy kończą się przed pachą.
KAP_R = 0.108                         # promień kapsla
KAP_DS = 0.135                        # krok kapsli w s (≈ 0,33 studa)
KAP_PROFIL = [(KAP_R, -0.012), (KAP_R, 0.02), (KAP_R * 0.82, 0.036), (KAP_R * 0.72, 0.013), (0.0, 0.019)]


def _e_pachy(y):
    """Połowa szerokości płata (w s od środka przodu/pleców) na wysokości y: 0,5 pod pachą, 0,335 nad nią."""
    if y >= PACHA_Y + 0.36:
        return S_BARK
    if y <= PACHA_Y:
        return 0.5
    dy = (y - (PACHA_Y + 0.18)) / 0.18
    return 0.5 - 0.165 * math.sqrt(max(0.0, 1.0 - dy * dy))


def rzedy_kapsli(ys, tyl=False, ds=KAP_DS, zapas=0.075):
    """Środki kapsli (s, y, nr rzędu, nr w rzędzie): rzędy `ys` od góry, co drugi przesunięty o pół kroku; kapsle tylko
    na płacie (poza pachą). Przód: s od −0,5 do 0,5; tył: s od 0,5 do 1,5 (środek 1,0)."""
    wynik, rzedy = [], []
    for j, y in enumerate(ys):
        e = _e_pachy(y) - zapas
        k0 = 0.0 if j % 2 == 0 else 0.5
        kk = [k for k in np.arange(-8, 8.5, 1.0) + k0 if abs(k * ds) <= e]
        rzedy.append([((1.0 if tyl else 0.0) + k * ds, y, j, i) for i, k in enumerate(kk)])
        wynik += rzedy[-1]
    return wynik, rzedy


def kapsel(S, s, y, h, tonik, ciemny=False, kat=0.0):
    """Jeden kapsel na powierzchni tułowia: karbowany brzeg (7 ścianek), płaski rant, wklęsły środek w kolorze."""
    return krazek(S, s, y, h, KAP_PROFIL, "ad", segm=7, obrot=kat,
                  tony=[{"t": [1, 1], "ton": "aj"}, {"t": [2, 2], "ton": "ad"}, {"t": [3, 3], "ton": tonik}])


def woj2_klata():
    S = "Klata"
    lw = _lw()
    g = 0.04
    ton_t = lambda s, y, u, v, r: "td" if r != "zew" else "t"
    cz = [spod(S, "td", "t")]
    cz.append(tunika_przod(S, g, ton_t, szyja=((0.0, 1.74), (0.06, 1.785), (0.125, 1.825)), nu=11, nv=6))
    cz.append(tunika_tyl(S, g, ton_t, nu=11, nv=6))
    kol = ("r", "n", "g", "y")
    for tyl, ys in ((False, (1.73, 1.57, 1.41, 1.25, 1.09)), (True, (1.65, 1.49, 1.33, 1.17, 1.01))):
        kap, rzedy = rzedy_kapsli(ys, tyl)
        for s, y, j, i in kap:
            ciemny = (not tyl) and j == 0 and abs(s) < 0.15
            ton = "t" if ciemny else kol[(i + 2 * j + j // 2 + (2 if tyl else 0)) % 4]
            cz.append(kapsel(S, s, y, g - 0.002, ton, ciemny, kat=(37 * (i + 3 * j)) % 51))
        for r0, r1 in zip(rzedy[:-1], rzedy[1:]):                      # druciki: zygzak między sąsiednimi rzędami
            pts = sorted([(s, y) for s, y, _j, _i in r0 + r1])
            if len(pts) > 2:
                cz.append(sciezka(S, T, pts, g - 0.004, 0.011, "ad", segm=4, ile=len(pts) + 2))
    prz = lw.W2.rzecz("klata", "Kolczuga z Kapsli", "Bottle Cap Mail", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    return prz


KN.KLATY["las_woj2"] = woj2_klata


# =========================================================================== WOJOWNIK 3 — napierśnik z patelni
# Ikona (pole 1024–1536): dwie żeliwne patelnie obrócone wnętrzem do przodu, dociśnięte do siebie (spatynowane,
# brązowo-szare wnętrza z rdzawymi plamami, gruby rant), przewiązane w poprzek sznurem (3 zwoje) — rączki biegną w górę
# i na boki jak szelki. Odwzorowanie: zgrzebna koszula, dwie patelnie na piersi (obrotowe misy, rant wyżej niż dno,
# plamy rdzy), rączki sterczą skosem w górę pod głowę (≤ 1,84), trzy zwoje liny dookoła tułowia nad patelniami i nad
# trzecią patelnią na plecach (stara klata też ją miała), węzeł na środku przodu.
PAN_PROFIL = [(0.0, -0.05), (0.26, -0.05), (0.325, -0.012), (0.34, 0.045), (0.322, 0.064), (0.298, 0.046),
              (0.27, 0.004), (0.0, 0.0)]
PAN_TONY = [{"t": [0, 0], "ton": "pd"}, {"t": [1, 2], "ton": "p"}, {"t": [3, 4], "ton": "pj"},
            {"t": [5, 5], "ton": "pfd"}, {"t": [6, 6], "ton": "pf"}]
PF3 = {"pf": "2E2A28", "pfd": "201D1C"}                 # żeliwne wnętrze patelni: ciemne, odcina się od koszuli
# (8.12 przegląd: przy 5A524A wnętrze zlewało się z koszulą 8E7A5A i z przodu widać było same obręcze — „okulary”)


def patelnia(S, s, y, g, skala=1.0, tony=None):
    """Patelnia (misa): spód 0,05 nad koszulą, wnętrze do przodu. Zwraca (część, wysokość rantu nad powierzchnią)."""
    prof = [(r * skala, yy * (1.0 if yy < 0 else 1.0)) for r, yy in PAN_PROFIL]
    h0 = g + 0.054
    return krazek(S, s, y, h0, prof, "p", tony=tony or PAN_TONY, segm=14), h0 + 0.064


def zwoj_liny(S, y0, nach, h_przod, h_bok, h_tyl, g, r=0.026, ton="l", n=28):
    """Zwój liny dookoła tułowia (s od 0 przez bok, plecy i drugi bok do 2): przód i plecy wyżej (nad patelniami),
    boki tuż nad koszulą; wysokość w pionie faluje o ±nach (skośne zwoje)."""
    def gl(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3 - 2 * x)
    pts = []
    for k in range(n + 1):
        s = 2.0 * k / n
        a = abs(((s + 1.0) % 2.0) - 1.0)                      # odległość od środka przodu (0…1)
        w = gl((a - 0.30) / 0.12) * (1.0 - gl((a - 0.70) / 0.12))     # 1 na bokach, 0 z przodu i z tyłu
        h = (h_przod if a < 0.5 else h_tyl) * (1.0 - w) + h_bok * w
        pts.append(T.p(s % 2.0, y0 + nach * math.sin(math.pi * s), h))
    return loft(S, pts, r, r, ton, segm=4, kopula=0.5, ile=len(pts), bez_decymacji=True,
                tony=[{"ny": [-1.0, -0.3], "ton": "ld"}])


def woj3_klata():
    S = "Klata"
    lw = _lw()
    g = 0.04
    ton_t = lambda s, y, u, v, r: "td" if r != "zew" else "t"
    szyja = ((0.0, 1.76), (0.07, 1.8), (0.14, 1.825))
    cz = [spod(S, "td", "t")]
    cz.append(tunika_przod(S, g, ton_t, szyja=szyja, nu=11, nv=6))
    cz.append(tunika_tyl(S, g, ton_t, nu=11, nv=6))
    pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])
    cz.append(sciezka(S, T, pts, g + 0.004, 0.02, "tj", segm=5, ile=len(pts) + 2, stala=False))
    # --- dwie patelnie z przodu (środki x ±0,355, y 1,37), rączki w górę-na zewnątrz pod głowę, rdzawe plamy w dnie
    rzm = []
    for zn in (1, -1):
        s_c = T.s_z_x(0.355 * zn, 1.37)
        pan, h_rant = patelnia(S, s_c, 1.37, g)
        cz.append(pan)
        rzm.append(h_rant)
        for dx, y_, r_ in ((0.09, 1.45, 0.06), (-0.07, 1.27, 0.045), (0.03, 1.36, 0.035)):
            sp = T.s_z_x(zn * (0.355 + dx), y_)
            cz.append(krazek(S, sp, y_, g + 0.062, [(0.0, 0.0), (r_, 0.0), (r_, 0.01), (0.0, 0.01)], "r", segm=8))
        hr_ = g + 0.054 + 0.05
        pts = [T.p(T.s_z_x(0.49 * zn, 1.63), 1.63, hr_), T.p(T.s_z_x(0.545 * zn, 1.735), 1.735, hr_),
               T.p(T.s_z_x(0.59 * zn, 1.83), 1.83, hr_)]
        cz.append(loft(S, pts, [0.058, 0.046, 0.034], [0.02, 0.02, 0.02], "pd", segm=6, kopula=0.6, ile=7,
                       bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": "p"}]))
        cz.append(kula(S, pts[-1], 0.036, "pd", skala=(1.0, 1.0, 0.7), segm=6, n=4, bez_decymacji=True))
    # --- patelnia na plecach: większa, rączka krótka w górę
    pan, h_rant_t = patelnia(S, 1.0, 1.37, g, skala=1.2)
    cz.append(pan)
    for dx, y_, r_ in ((0.12, 1.5, 0.07), (-0.1, 1.25, 0.05)):
        cz.append(krazek(S, 1.0 + dx * 0.4, y_, g + 0.062, [(0.0, 0.0), (r_, 0.0), (r_, 0.01), (0.0, 0.01)], "r", segm=8))
    # --- trzy zwoje liny skośnie nad patelniami i węzły na środku przodu
    hp = max(rzm) - 0.012
    for y0, nach in ((1.26, 0.05), (1.36, -0.04), (1.46, 0.045)):
        cz.append(zwoj_liny(S, y0, nach, hp, g + 0.03, h_rant_t - 0.012, g))
        cz.append(kula(S, T.p(0.0, y0, hp + 0.012), 0.04, "ld", skala=(1.0, 0.9, 0.8), segm=6, n=4,
                       bez_decymacji=True))
    prz = lw.W3.rzecz("klata", "Napierśnik z Patelni", "Frying Pan Breastplate",
                      {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz, zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF3)
    return prz


KN.KLATY["las_woj3"] = woj3_klata


# =========================================================================== WOJOWNIK 4 — przeszywanica babci
# Ikona (pole 1536–2048 paska): pikowana kamizelka z łatek (kwiatki, kratka, pastele), poduszkowate kwadraty
# rozdzielone szwami, na środku listwa z czterema dużymi guzikami (czerwony, krzyżykowy, uśmiechnięty, niebieski),
# brązowy szalowy kołnierz i brązowa podszewka w pachach i przy dole. Odwzorowanie: dwie połowy przodu (po 4 × 4
# poduchy) i plecy (8 × 4), każda poducha własnej łatki (jednolita, kratka z bielą albo kwiatek z kropką), grubość
# poduchy większa pośrodku; rant płata i lamówki w brązie (kołnierz, pachy, listwa), cztery guziki na listwie.
PF4 = {"qw": "F7F2EA"}


def plat_k(*a, **kw):
    """`plat` z równomierną siatką (u, v) bez zagęszczenia przy brzegach — granice poduszek leżą na krawędziach
    oczek, więc ton i grubość poduszki zgadzają się z geometrią."""
    stare = KN.gesto_brzeg
    KN.gesto_brzeg = lambda n, brzeg=0.06: np.linspace(0.0, 1.0, n)
    try:
        return KN.plat(*a, **kw)
    finally:
        KN.gesto_brzeg = stare


def pik_grub(kol, rzedy, baza=0.045, wys=0.07):
    """Grubość pikowania: baza przy szwach, + wys na środku poduchy (kol × rzedy poduszek na płacie), cieniej pod pachą."""
    def f(s, y, u, v):
        fu = (np.asarray(u) * kol) % 1.0
        fv = (np.asarray(v) * rzedy) % 1.0
        pod = np.sqrt(np.sin(np.pi * fu) * np.sin(np.pi * fv))
        a = np.abs(np.abs(((np.asarray(s) + 1.0) % 2.0) - 1.0) - 0.5)
        bok = np.clip((a - 0.06) / 0.12, 0.0, 1.0)
        return (baza + wys * pod) * (0.6 + 0.4 * bok)
    return f


def pik_ton(kol, rzedy, q, kol0=0, tyl=False, rant="b", wew="bd"):
    """Ton oczka pikowania: łatka (i, j) z tablicy — jednolita, kratka (co drugie podoczko biel) albo kwiatek z kropką."""
    pas = ("q1", "q2", "q3", "q4", "q5", "q6")

    def f(s, y, u, v, rola):
        if rola == "rant":
            return rant
        if rola == "wew":
            return wew
        i, j = min(int(u * kol), kol - 1), min(int(v * rzedy), rzedy - 1)
        gi = i + kol0
        rodzaj = (gi * 2 + j * 3 + (gi * j) % 3 + (4 if tyl else 0)) % 6
        baza = pas[(gi + 2 * j + (3 if tyl else 0)) % 6]
        qi = min(int((u * kol - i) * q), q - 1)
        qj = min(int((v * rzedy - j) * q), q - 1)
        if rodzaj in (2, 5):                                  # kratka
            return "qw" if (qi + qj) % 2 else baza
        if rodzaj in (0, 3) and q == 3:                       # kwiatek: środek i cztery płatki (krzyż)
            if qi == 1 and qj == 1:
                return "r" if rodzaj == 3 else "q2"
            if qi == 1 or qj == 1:
                return "qw"
        return baza
    return f


def polowa_pik(zn, ton, yg=1.825, nu=13, nv=13):
    """Połowa przodu kamizelki pikowanej od listwy (s = ±0,012) do szwu pod pachą; dekolt V."""
    s0, sV, sR = 0.012, 0.115, S_BARK
    dol = [(s0, 0.935), (0.2, 0.94), (0.36, 0.94), (0.5, 0.965)]
    wew = [(s0, 0.935), (s0, 1.5), (0.05, 1.66), (sV, yg)]
    gora = [(sV, yg), (0.2, yg - 0.005), (0.28, yg - 0.035), (sR, yg - 0.085)]
    pacha = bok_pachy(1, 0.965, yg - 0.085)
    if zn > 0:
        return plat_k("Klata", T, dol, gora, wew, pacha, 0.0, pik_grub(4, 4), ton, nu=nu, nv=nv, subsurf=0)
    neg = lambda L: [(-s, y) for s, y in L]
    return plat_k("Klata", T, neg(dol)[::-1], neg(gora)[::-1], neg(pacha), neg(wew), 0.0, pik_grub(4, 4), ton,
                  nu=nu, nv=nv, subsurf=0)


def woj4_klata():
    S = "Klata"
    lw = _lw()
    cz = [spod(S, "bd", "b")]
    cz.append(polowa_pik(1, pik_ton(4, 4, 3, kol0=4)))
    cz.append(polowa_pik(-1, pik_ton(4, 4, 3, kol0=0)))
    yg = 1.8
    d = [(0.5, 0.965), (0.7, 0.94), (1.0, 0.93), (1.3, 0.94), (1.5, 0.965)]
    gtyl = [(S_PLECY, yg), (0.85, yg - 0.035), (1.0, yg - 0.05), (1.15, yg - 0.035), (2 - S_PLECY, yg)]
    cz.append(plat_k(S, T, d, gtyl, bok_pachy(1, 0.965, yg, tyl=True), bok_pachy(-1, 0.965, yg, tyl=True), 0.0,
                     pik_grub(8, 4), pik_ton(8, 4, 2, tyl=True), nu=17, nv=9, subsurf=0))
    # --- listwa guzikowa (jasnobrązowa) i guziki: czerwony, niebieski, zielony, niebieski (z dwoma dziurkami)
    d_, g_, l_, p_ = prostokat(-0.026, 0.026, 0.94, 1.74, 2)
    cz.append(plat(S, T, d_, g_, l_, p_, 0.05, 0.05, lambda s, y, u, v, r: "bd" if r == "rant" else "bj", nu=3, nv=8,
                   subsurf=1, brzeg=0.1))
    prof_g = [(0.0, -0.012), (0.074, -0.012), (0.078, 0.008), (0.078, 0.03), (0.062, 0.044), (0.0, 0.046)]
    for y, ton in ((1.64, "r"), (1.46, "n"), (1.28, "g"), (1.10, "n")):
        cz.append(krazek(S, 0.0, y, 0.108, prof_g, ton, tony=[{"t": [0, 0], "ton": "bd"}], segm=10))
        for dx in (-0.026, 0.026):                                            # dziurki guzika
            cz.append(krazek(S, T.s_z_x(dx, y + 0.012), y + 0.012, 0.108 + 0.043,
                             [(0.0, 0.0), (0.015, 0.0), (0.015, 0.006), (0.0, 0.006)], "bd", segm=5))
    # --- brązowy szalowy kołnierz: wałek wzdłuż dekoltu V (przód) i górnej krawędzi pleców, lamówki pach
    wal = [(0.016, 1.52), (0.04, 1.62), (0.075, 1.705), (0.115, 1.77), (0.17, 1.805), (0.23, 1.8), (0.285, 1.775)]
    w1 = sciezka(S, T, wal, 0.06, 0.066, "b", segm=8, ile=14, stala=False,
                 tony=[{"ny": [0.35, 1.0], "ton": "bj"}, {"ny": [-1.0, -0.4], "ton": "bd"}])
    cz += [w1, lustro(w1)]
    cz.append(sciezka(S, T, [(0.71, 1.765), (0.82, 1.735), (1.0, 1.72), (1.18, 1.735), (1.29, 1.765)], 0.06, 0.06, "b",
                      segm=8, ile=12, stala=False, tony=[{"ny": [0.35, 1.0], "ton": "bj"}, {"ny": [-1.0, -0.4], "ton": "bd"}]))
    cz += lamowka_pach(S, 0.05, "b", 0.03, yg=1.825, tony=[{"ny": [0.4, 1.0], "ton": "bj"}])
    prz = lw.W4.rzecz("klata", "Przeszywanica Babci", "Grandma's Gambeson", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF4)
    return prz


KN.KLATY["las_woj4"] = woj4_klata


# =========================================================================== WOJOWNIK 5 — kirys giermka
# Ikona (pole 2048–2560): szary stalowy kirys z wypukłą piersią i połyskiem, okrągłe wycięcie szyi (ciemne wnętrze),
# brązowe skórzane szelki ze złotymi nitami przez barki, dwa brązowe paski ze złotymi sprzączkami po bokach łączące
# przód z tyłem, brązowa lamówka dołu i wycięć pachowych; pod kirysem niebieska tunika z plisowanymi krótkimi rękawami
# (brązowe mankiety) i plisowaną spódnicą pod blachą. Odwzorowanie: niebieska tunika bez rękawów na tułowiu (plisy),
# płyta przednia i tylna (płat z grubością, grzbiet, jaśniejszy połysk), szelki i paski; krótki rękaw jako plisowany
# niebieski naramiennik na ramieniu (długi rękaw na kości ramienia wchodził w rękawicę w ataku do 0,24 — odpadł).

def _w5_ton_tuniki(s, y, u, v, rola):
    if rola == "wew":
        return "nd"
    if rola == "rant":
        return "b" if y < 1.0 else "nd"                       # brązowa lamówka dołu spódnicy
    i = int(u * 14)
    return "nd" if i % 3 == 0 else ("nj" if i % 3 == 1 and v < 0.3 else "n")        # plisy


def _w5_plyta_ton(s, y, u, v, rola):
    if rola == "rant":
        return "ad"
    if rola == "wew":
        return "ad"
    if v < 0.1:
        return "ad"                                           # ciemny pas u dołu (przetarcie)
    if 0.16 < u < 0.4 and 0.4 < v < 0.9:
        return "aj"                                           # połysk na wypukłej piersi
    return "a"


def _w5_plyta_grub(s, y, u, v):
    s = np.asarray(s, float)
    a = np.abs(((s + 1.0) % 2.0) - 1.0)
    a = np.minimum(a, 1.0 - a)                                # odległość od środka przodu albo pleców
    return 0.045 + 0.03 * np.exp(-(a / 0.17) ** 2) * (0.6 + 0.4 * np.sin(np.pi * np.clip(v, 0, 1)))


def woj5_klata():
    S = "Klata"
    lw = _lw()
    g = 0.04
    cz = [spod(S, "n", "c")]
    szyja = ((0.0, 1.76), (0.07, 1.8), (0.14, 1.825))
    cz.append(tunika_przod(S, g, _w5_ton_tuniki, szyja=szyja, nu=9, nv=4))
    cz.append(tunika_tyl(S, g, _w5_ton_tuniki, nu=9, nv=4))
    pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])            # kołnierzyk
    cz.append(sciezka(S, T, pts, g + 0.004, 0.026, "nd", segm=5, ile=len(pts) + 2, stala=False))
    # --- płyta przednia: wypukła pierś, okrągłe wycięcie szyi, boki zwężone ku pachom, dół lekko łukiem
    h0 = g + 0.004
    d = [(-0.4, 1.15), (-0.2, 1.12), (0.0, 1.105), (0.2, 1.12), (0.4, 1.15)]
    gp = [(-0.3, 1.7), (-0.21, 1.77), (-0.135, 1.805), (-0.065, 1.78), (0.0, 1.772), (0.065, 1.78), (0.135, 1.805),
          (0.21, 1.77), (0.3, 1.7)]
    lw_ = [(-0.4, 1.15), (-0.385, 1.3), (-0.345, 1.45), (-0.315, 1.58), (-0.3, 1.7)]
    pw_ = [(0.4, 1.15), (0.385, 1.3), (0.345, 1.45), (0.315, 1.58), (0.3, 1.7)]
    cz.append(plat(S, T, d, gp, lw_, pw_, h0, _w5_plyta_grub, _w5_plyta_ton, nu=9, nv=6, subsurf=1, brzeg=0.06))
    # --- płyta tylna (środek pleców s = 1)
    sh = lambda L: [(1.0 + s, y) for s, y in L]
    dt = [(-0.4, 1.17), (-0.2, 1.14), (0.0, 1.13), (0.2, 1.14), (0.4, 1.17)]
    gt = [(-0.3, 1.66), (-0.21, 1.735), (-0.135, 1.765), (-0.065, 1.75), (0.0, 1.745), (0.065, 1.75), (0.135, 1.765),
          (0.21, 1.735), (0.3, 1.66)]
    lt = [(-0.4, 1.17), (-0.385, 1.3), (-0.345, 1.45), (-0.315, 1.56), (-0.3, 1.66)]
    pt = [(0.4, 1.17), (0.385, 1.3), (0.345, 1.45), (0.315, 1.56), (0.3, 1.66)]
    cz.append(plat(S, T, sh(dt), sh(gt), sh(lt), sh(pt), h0, _w5_plyta_grub, _w5_plyta_ton, nu=9, nv=6, subsurf=1,
                   brzeg=0.06))
    hp = h0 + 0.075                                           # wysokość wierzchu płyty ≈ (wypukła pierś)
    # --- brązowa lamówka dołu i boków płyt
    cz.append(sciezka(S, T, d, h0 + 0.02, 0.03, "b", segm=5, ile=10, stala=False))
    cz.append(sciezka(S, T, sh(dt), h0 + 0.02, 0.03, "b", segm=5, ile=10, stala=False))
    for L in (lw_, pw_):
        cz.append(sciezka(S, T, L, h0 + 0.022, 0.026, "b", segm=5, ile=8, stala=False))
    for L in (lt, pt):
        cz.append(sciezka(S, T, sh(L), h0 + 0.022, 0.026, "b", segm=5, ile=8, stala=False))
    # --- szelki: z płyty przez bark (urywają się pod głową ≤ 1,84), złote nity
    for zn in (1, -1):
        d_, g_, l_, p_ = prostokat(zn * 0.17, zn * 0.25, 1.6, 1.835, 3)
        cz.append(plat(S, T, d_, g_, l_, p_, hp - 0.015, 0.03, lambda s, y, u, v, r: "bd" if r == "rant" else "b",
                       nu=3, nv=5, subsurf=1, brzeg=0.1))
        cz.append(kula(S, T.p(zn * 0.21, 1.72, hp + 0.04), 0.036, "z", skala=(1.0, 1.0, 0.55), segm=6, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "zj"}], bez_decymacji=True))
        d_, g_, l_, p_ = prostokat(1.0 + zn * 0.17, 1.0 + zn * 0.25, 1.56, 1.8, 3)
        cz.append(plat(S, T, d_, g_, l_, p_, hp - 0.015, 0.03, lambda s, y, u, v, r: "bd" if r == "rant" else "b",
                       nu=3, nv=5, subsurf=1, brzeg=0.1))
        cz.append(kula(S, T.p(1.0 + zn * 0.21, 1.68, hp + 0.04), 0.036, "z", skala=(1.0, 1.0, 0.55), segm=6, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "zj"}], bez_decymacji=True))
    # --- dwa paski boczne ze złotymi sprzączkami (po obu bokach, między płytami, pod pachą)
    for zn in (1, -1):
        for y in (1.3, 1.17):
            d_, g_, l_, p_ = prostokat(0.33 if zn > 0 else 1.34, 0.67 if zn > 0 else 1.66, y - 0.035, y + 0.035, 5)
            cz.append(plat(S, T, d_, g_, l_, p_, g, 0.034, lambda s, yy, u, v, r: "bd" if r == "rant" else "b",
                           nu=5, nv=3, subsurf=1, brzeg=0.1))
            cz += ramka_klamry(S, T, 0.5 if zn > 0 else 1.5, y, g + 0.04, 0.1, 0.12, 0.017, "z", "zj")
    # --- krótki plisowany rękaw jako naramiennik na kości ramienia (para „y180”, ten sam kształt co u Pawła, który
    #     w ruchu nie nachodzi na rękawice — długi rękaw na ramieniu wchodził w rękawicę w ataku do 0,24): niebieski,
    #     ciemne plisy wzdłuż osi, brązowy brzeg
    SN = "Naramiennik"
    pts = [(0.84, 1.70, 0), (0.98, 1.755, 0), (1.12, 1.77, 0), (1.28, 1.73, 0), (1.44, 1.66, 0)]
    nar = [loft(SN, pts, [0.26, 0.38, 0.40, 0.36, 0.2], [0.15, 0.19, 0.2, 0.18, 0.11], "n", n=2.6, segm=20,
                szer=(0, 0, 1), kopula=0.6, ile=9,
                tony=[{"ny": [0.5, 1.0], "ton": "nj"}, {"ny": [-0.8, -0.12], "ton": "b"}, {"ny": [-1.0, -0.8], "ton": "c"}]
                + [{"kat": [k, k + 19], "ton": "nd"} for k in range(0, 360, 40)])]
    cz += nar
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4400}, SN: {"kosc": "LeftUpperArm", "budzet": 650, "para": "y180"}}
    prz = lw.W5.rzecz("klata", "Kirys Giermka", "Squire Cuirass", siatki, cz, zakrywa=["UpperTorso"],
                      okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)
    return prz


KN.KLATY["las_woj5"] = woj5_klata
