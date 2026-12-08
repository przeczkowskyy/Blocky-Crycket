# -*- coding: utf-8 -*-
"""KLATY NOWE — LAS: Zwiadowca (4) i Mag (4), klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 8.12.2026).
Status: propozycja — seria po pilocie przyjętym przez Karola; do przeglądu, bez wdrożenia do gry.

Zestawy las_zwiad1…4 i las_mag1…4 (stare klaty: zbroje_gladkie_las.py, ikony: assets/processed/ZestawyIkony/
Zestaw_<Klasa><n>_Klata.png). Interfejs bez zmian: `<Zestaw>.rzecz("klata", …)`, więc wdrożenie idzie tą samą drogą
co pilot (klaty_nowe.py wdroz …). Moduł wczytuje sam `KN._dolacz_serie`.

Odwzorowanie ikony na tułów (kot ma wielką głowę, nic nad y 1,85 z przodu): y ≈ 1,90 − 1,02·v (v 0 = góra rysunku),
x ≈ (u − 0,5)/0,43 · 0,73; s dla x z `T.s_z_x`. Strona +X kota (s > 0) to PRAWA strona rysunku (kot patrzy w +Z).

    python -B swiat/postacie/klaty_nowe.py buduj las_zwiad2     # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_las.py zbiorcza         # plansza zbiorcza osmiu klat Lasu
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

from swiat.postacie import klaty_nowe as KN  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

Tors, plat, lustro_siatki, prostokat, elipsa_sy = KN.Tors, KN.plat, KN.lustro_siatki, KN.prostokat, KN.elipsa_sy
walec_obly, sciezka, rama, ramka_klamry, plaskorzezba = KN.walec_obly, KN.sciezka, KN.rama, KN.ramka_klamry, KN.plaskorzezba
loft, kula, stozek, lustro = KN.loft, KN.kula, KN.stozek, KN.lustro
_uklad = KN._uklad


# =========================================================================== wspólne pomocniki
def _bok(s):
    """0 pod pachą (|s| ≈ 0,5), 1 z przodu i z tyłu."""
    a = np.abs(np.abs(((np.asarray(s, float) + 1.0) % 2.0) - 1.0) - 0.5)
    return np.clip((a - 0.06) / 0.12, 0.0, 1.0)


def grub_kam(g, cienko=0.045, poduszka=0.1):
    """Grubość kamizelki: pełna g z przodu i z tyłu, cienka pod pachą, lekka poduszka w środku płata."""
    def f(s, y, u, v):
        p = 1.0 + poduszka * np.sin(np.pi * np.clip(u, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1))
        return (cienko + (g - cienko) * _bok(s)) * p
    return f


def idx(u, n, brzeg=0.06):
    """Numer komórki wewnętrznej (0 … n−4) w kierunku płata o n punktach — do kratki i pasów (brzegowe komórki
    dostają numer sąsiada, wzór biegnie przez brzeg)."""
    k = n - 3
    return int(min(k - 1, max(0, math.floor((u - brzeg) / (1.0 - 2.0 * brzeg) * k))))


def pacha(sx, ys, ytop, sr, dol_y=1.2, py=1.37, prawa=True):
    """Brzeg pachy przodu: od (sx, ys) w górę do dołu wycięcia, łuk do przodu pachy (sr) i prosto w górę do ytop."""
    el = elipsa_sy((sx, py + 0.18), 0.165, 0.18, 270, 180 if prawa else 360, 7)
    return [(sx, ys), (sx, dol_y)] + el + [(sr, ytop)]


def podszewka(S, T, ton, ciemny, ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.02, waga=0.5):
    """Bryła pod spodem (tułów kota schowany): widać ją w dekolcie, rozcięciu i pachach."""
    ys = list(ys)
    return loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys],
                [T.przekroj(y)[1] - 0.012 for y in ys], ton, n=3.4, segm=28, kopula=kopula, ile=8,
                tony=[{"ny": [0.6, 1.0], "ton": ciemny}], waga_budzetu=waga)


def plecy(S, T, ton, grub, dol_t, sP=0.665, yg_t=1.8, yg_s=1.75, nut=24, nvt=10, brzeg=0.06, subsurf=1):
    """Plecy płatem: od szwu pod lewą pachą (s 0,5) przez środek pleców (s 1) do prawej (s 1,5)."""
    gora_t = [(sP, yg_t), (0.85, yg_s + 0.015), (1.0, yg_s), (1.15, yg_s + 0.015), (2 - sP, yg_t)]
    lewa_t = [(0.5, dol_t[0][1]), (0.5, 1.2)] + elipsa_sy((0.5, 1.55), 0.165, 0.18, 270, 360, 7) + [(sP, yg_t)]
    prawa_t = [(1.5, dol_t[-1][1]), (1.5, 1.2)] + elipsa_sy((1.5, 1.55), 0.165, 0.18, 270, 180, 7) + [(2 - sP, yg_t)]
    return plat(S, T, dol_t, gora_t, lewa_t, prawa_t, 0.0, grub, ton, nu=nut, nv=nvt, subsurf=subsurf, brzeg=brzeg)


def kamizelka(S, T, ton, grub, lewa, dol_p, dol_t, ygor=1.825, sV=0.135, sR=0.335, sP=0.665, yg_t=1.8, yg_s=1.75,
              nu=12, nv=10, nut=24, nvt=10, brzeg=0.06, subsurf=1):
    """Dwie połówki przodu (lewa + odbicie) i plecy płatami `plat` na powierzchni T.
    lewa = brzeg rozcięcia od dołu do dekoltu; dol_p = dół przodu (s od rozcięcia do 0,5); dol_t = dół pleców."""
    tp, tt = ton if isinstance(ton, tuple) else (ton, ton)           # ton przodu i pleców (kratka ma różne nu)
    gora = [(sV, ygor), (0.2, ygor - 0.005), (0.28, ygor - 0.035), (sR, ygor - 0.085)]
    prawa = pacha(0.5, dol_p[-1][1], ygor - 0.085, sR)
    lp = plat(S, T, dol_p, gora, lewa, prawa, 0.0, grub[0], tp, nu=nu, nv=nv, subsurf=subsurf, brzeg=brzeg)
    pl = plecy(S, T, tt, grub[1], dol_t, sP=sP, yg_t=yg_t, yg_s=yg_s, nut=nut, nvt=nvt, brzeg=brzeg, subsurf=subsurf)
    return [lp, lustro_siatki(lp), pl]


def walec_na(S, T, s, y, h, r, wys, ton, rot_z=0.0, **kw):
    """Walec (guzik, nit) stojący na powierzchni T w (s, y) na odsunięciu h, osią wzdłuż normalnej."""
    P, N = T.punkt_i_normalna(float(s), float(y))
    c = P + N * (h + wys / 2.0)
    rx = math.degrees(math.atan2(math.hypot(N[0], N[2]), N[1]))
    ry = math.degrees(math.atan2(N[0], N[2]))
    return walec_obly(S, tuple(np.round(c, 4)), r, wys, ton, rot=(round(rx, 3), round(ry, 3), rot_z), **kw)


def plytka(S, c, X, Y, N, szer, wys, gl, ton, ton_rant=None):
    """Płaska płytka (łata, kieszeń, tabliczka) o środku c w płaszczyźnie (X, Y), grubość gl wzdłuż N; 8 wierzchołków,
    zamknięta bryła, wygładzona Subdivision (miękkie krawędzie)."""
    V = []
    for d in (0.0, gl):
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append(c + X * dx * szer / 2 + Y * dy * wys / 2 + N * d)
    F = [[0, 3, 2, 1], [4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)]
    tn = [ton] * 2 + [ton_rant or ton] * 4
    return {"typ": "siatka", "siatka": S, "v": np.round(np.array(V), 4).tolist(), "f": F, "t": tn, "subsurf": 1,
            "bez_decymacji": True}


def gwiazda(S, c, X, Y, N, r, gl, ton, ton_rant=None, ostrze=0.45):
    """Płaska pięcioramienna gwiazda (promień r) na powierzchni: środek c, osie X (w bok), Y (w górę), N (na zewnątrz);
    zamknięta bryła o grubości gl (5 czworokątów wierzchu, dół i boki), bez Subdivision (ostre ramiona)."""
    V = []
    for d in (0.0, gl):
        for k in range(10):
            a = math.radians(90.0 + 36.0 * k)
            rr = r if k % 2 == 0 else r * ostrze
            V.append(c + X * rr * math.cos(a) + Y * rr * math.sin(a) + N * d)
    V.append(c + N * gl)                                 # 20: środek wierzchu
    F, tn = [], []
    for m in range(5):
        F.append([20, 10 + (2 * m - 1) % 10, 10 + 2 * m, 10 + (2 * m + 1) % 10])
        tn.append(ton)
    F.append(list(range(10)))
    tn.append(ton_rant or ton)
    for k in range(10):
        F.append([k, (k + 1) % 10, 10 + (k + 1) % 10, 10 + k])
        tn.append(ton_rant or ton)
    return {"typ": "siatka", "siatka": S, "v": np.round(np.array(V), 4).tolist(), "f": F, "t": tn, "subsurf": 0,
            "bez_decymacji": True}


def gwiazda_na(S, T, s, y, h, r, gl, ton, ton_rant=None, obrot=0.0):
    """Gwiazda przyklejona do powierzchni T w (s, y) na odsunięciu h (obrot: stopnie wokół normalnej)."""
    P, X, Y, N = _uklad(T, s, y)
    a = math.radians(obrot)
    X2, Y2 = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
    return gwiazda(S, P + N * h, X2, Y2, N, r, gl, ton, ton_rant)


# =========================================================================== ZWIADOWCA 2 — Kamizelka z Kieszeniami
PF2 = {"k": "4F5232", "kd": "363822", "bj": "9A6638", "m": "8C9264", "fd": "B8B09A", "g": "6AA040"}

T_Z2 = KN.Tors(ys=[0.9, 0.96, 1.04, 1.2, 1.4, 1.6, 1.75, 1.9],
               A=[0.75, 0.745, 0.74, 0.74, 0.735, 0.735, 0.725, 0.69],
               B=[0.72, 0.69, 0.645, 0.605, 0.6, 0.6, 0.585, 0.55], n=3.4)


def _ton_z2(s, y, u, v, rola):
    if rola == "wew":
        return "k"
    if rola == "rant":
        return "ad"
    if u < 0.04 or u > 0.96 or v < 0.05 or v > 0.95:
        return "ad"                                          # lamówka brzegu
    a = abs(((s + 1.0) % 2.0) - 1.0)
    if a > 0.43 and y < 1.5:
        return "m"                                           # boczne wstawki z siatki (ikona: jaśniejsze, kropkowane)
    return "a"


def _kieszen(S, T, x0, x1, y0, y1, h, ton, rant="ad", nu=3, nv=3, gr=0.034, brzeg=0.17):
    """Kieszeń nakładana: płat na wierzchu kamizelki (x0, x1 w studach, po przodzie)."""
    s0, s1 = T.s_z_x(x0, 0.5 * (y0 + y1)), T.s_z_x(x1, 0.5 * (y0 + y1))
    d_, g_, l_, p_ = prostokat(s0, s1, y0, y1, 3)
    return plat(S, T, d_, g_, l_, p_, h, gr, lambda s, y, u, v, r: rant if r != "zew" or v > 0.85 or u < 0.15 or u > 0.85
                else ton, nu=nu, nv=nv, subsurf=1, brzeg=brzeg)


def zwiad2_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, T, G = "Klata", T_Z2, 0.085
    s0 = 0.012
    lewa = [(s0, 0.935), (s0, 1.49), (0.07, 1.66), (0.135, 1.825)]
    dol_p = [(s0, 0.935), (0.2, 0.94), (0.36, 0.945), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.94), (1.0, 0.93), (1.3, 0.94), (1.5, 0.965)]
    cz = [podszewka(S, T, "k", "kd", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78))]
    cz += kamizelka(S, T, _ton_z2, (grub_kam(G), grub_kam(G, poduszka=0.05)), lewa, dol_p, dol_t, nu=7, nv=8,
                    nut=12, nvt=7)
    # kieszenie nakładane (ikona: cztery, dwie na piersi i dwie nisko), na wierzchu kamizelki
    hk = G - 0.012
    for zn in (1, -1):
        cz.append(_kieszen(S, T, zn * 0.34, zn * 0.6, 1.5, 1.66, hk, "aj"))                  # górna
        cz.append(_kieszen(S, T, zn * 0.27, zn * 0.6, 1.07, 1.27, hk, "aj"))           # dolna
    # klapa z guzikiem na lewej górnej (ikona: lewa strona rysunku = −X)
    cz.append(_kieszen(S, T, -0.6, -0.34, 1.585, 1.665, hk + 0.03, "a", gr=0.03, nv=3))
    cz.append(walec_na(S, T, T.s_z_x(-0.47, 1.6), 1.6, hk + 0.065, 0.032, 0.03, "bj", ciemny="bd", segm=8))
    # zapięcie: trzy drewniane kołki-toggle ze sznurkowymi pętlami przez środek
    for y in (1.455, 1.27, 1.105):
        q = T.p(0.0, y, G + 0.03)
        cz.append(walec_obly(S, (-0.075, q[1], q[2]), 0.034, 0.17, "bj", jasny="s", ciemny="bd", segm=8, rot=(0, 0, 90)))
        cz.append(sciezka(S, T, [(0.03, y + 0.012), (0.012, y + 0.03), (-0.012, y + 0.03), (-0.03, y + 0.012)],
                          G + 0.022, 0.011, "sd", segm=4, ile=6))
    # zawartość kieszeni: pióro (prawa góra), muchomor (prawa dół), pióro i gałązka (lewa dół)
    q = T.p(T.s_z_x(0.46, 1.66), 1.66, hk + 0.03)
    cz.append(SZ.lisc(S, (q[0], q[1] - 0.03, q[2]), (q[0] - 0.07, q[1] + 0.17, q[2] + 0.04), 0.1, "f", grub=0.022,
                      tony=[{"ny": [-1.0, -0.3], "ton": "fd"}]))
    q = T.p(T.s_z_x(0.45, 1.27), 1.27, hk + 0.03)
    cz.append(walec_obly(S, (q[0], q[1] + 0.07, q[2]), 0.05, 0.2, "f", segm=6))
    cz.append(kula(S, (q[0], q[1] + 0.2, q[2]), 0.15, "o", skala=(1.0, 0.62, 1.0), segm=10, n=6,
                   tony=[{"ny": [0.55, 1.0], "ton": "r"}], kropki=[]))
    for dx, dz in ((-0.07, 0.09), (0.08, 0.07), (0.0, -0.02), (-0.02, 0.12)):
        cz.append(kula(S, (q[0] + dx, q[1] + 0.285 - abs(dx) * 0.4, q[2] + dz), 0.026, "w", segm=5, n=4))
    q = T.p(T.s_z_x(-0.43, 1.27), 1.27, hk + 0.03)
    cz.append(SZ.lisc(S, (q[0], q[1] - 0.02, q[2]), (q[0] + 0.05, q[1] + 0.22, q[2] + 0.03), 0.1, "o", grub=0.02))
    cz.append(SZ.lisc(S, (q[0] + 0.1, q[1] - 0.02, q[2]), (q[0] + 0.15, q[1] + 0.14, q[2] + 0.02), 0.07, "g", grub=0.018))
    # plecy: szew środkowy i karczek
    cz.append(sciezka(S, T, [(1.0, 1.74), (1.0, 1.35), (1.0, 0.95)], G * 1.04, 0.011, "ad", segm=5, ile=6))
    cz.append(sciezka(S, T, [(0.66, 1.6), (0.83, 1.575), (1.0, 1.57), (1.17, 1.575), (1.34, 1.6)], G * 1.04, 0.011,
                      "ad", segm=5, ile=7))
    prz = ZL.W2.rzecz("klata", "Kamizela z Kieszeniami", "Pocket Vest", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    prz["nazwa"] = "Kamizelka z Kieszeniami"
    prz["paleta"] = dict(prz["paleta"], **PF2)
    return prz


KN.KLATY["las_zwiad2"] = zwiad2_klata


# =========================================================================== ZWIADOWCA 3 — Kubrak Drwala
# Ikona (Zestaw_Zwiadowca3_Klata.png): bezrękawnik w czerwoną kratę (jasne, średnie i ciemne kwadraty), wysoki stojący
# kołnierz (ciemna czerwień w środku), przód zapięty drewnianym kołkiem z pętlą (v 0,43), na prawym barku (prawa
# strona rysunku = +X) skórzany karczek do pachy ze szwem, dwie skośne skórzane wypustki kieszeni nisko po bokach,
# dół z lekkim wcięciem pośrodku. Kratka: komórki płata = kwadraty (podział nu × nv), bez Subdivision — ton na komórkę,
# więc wzór nie rozjeżdża się po Decimate (płaty mieszczą się w budżecie same).
PF3 = {"rk": "4A0E0E", "cc": "8A2018"}
T_Z3 = T_Z2


def _ton_kratki(nu, nv, jasny="rj", sredni="r", ciemny="rd", wew="rk", rant="rd"):
    """Kratka: komórki płata = kwadraty; oba numery nieparzyste → ciemny, jeden → średni, żaden → jasny."""
    def f(s, y, u, v, rola):
        if rola == "wew":
            return wew
        if rola == "rant":
            return rant
        i, j = idx(u, nu), idx(v, nv)
        a, b = i % 2, j % 2
        return ciemny if (a and b) else (sredni if (a or b) else jasny)
    return f


def zwiad3_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, T, G = "Klata", T_Z3, 0.08
    s0 = 0.012
    NU, NV, NUT, NVT = 9, 10, 21, 10
    lewa = [(s0, 0.995), (s0, 1.66), (0.05, 1.75), (0.125, 1.825)]
    dol_p = [(s0, 0.995), (0.07, 0.95), (0.2, 0.94), (0.36, 0.945), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.94), (1.0, 0.93), (1.3, 0.94), (1.5, 0.965)]
    cz = [podszewka(S, T, "rk", "rk", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78))]
    cz += kamizelka(S, T, (_ton_kratki(NU, NV), _ton_kratki(NUT, NVT)),
                    (grub_kam(G, poduszka=0.0), grub_kam(G, poduszka=0.0)), lewa, dol_p, dol_t, sV=0.125, nu=NU,
                    nv=NV, nut=NUT, nvt=NVT, subsurf=0)
    # karczek ze skóry na prawym barku (+X): od kołnierza do pachy (ikona: u 0,58–0,88, v 0,15–0,4), ze szwem
    d_ = [(0.1, 1.6), (0.2, 1.5), (0.335, 1.44)]
    g_ = [(0.1, 1.822), (0.2, 1.825), (0.28, 1.81), (0.335, 1.74)]
    l_ = [(0.1, 1.6), (0.1, 1.822)]
    p_ = [(0.335, 1.44), (0.335, 1.55), (0.335, 1.74)]
    cz.append(plat(S, T, d_, g_, l_, p_, G - 0.006, 0.04,
                   lambda s, y, u, v, r: "bd" if r != "zew" or u < 0.08 or u > 0.94 or v < 0.1 or v > 0.9 else "b",
                   nu=6, nv=6, subsurf=1, brzeg=0.1))
    cz.append(sciezka(S, T, [(0.115, 1.6), (0.2, 1.52), (0.32, 1.465)], G + 0.036, 0.011, "bj", segm=4, ile=6))
    cz.append(sciezka(S, T, [(0.115, 1.6), (0.115, 1.8)], G + 0.036, 0.011, "bj", segm=4, ile=4))
    # kołnierz stojący: gruby wałek wzdłuż dekoltu, ciemny w środku (góra wałka ≤ 1,85 — spód głowy)
    wal = sciezka(S, T, [(0.012, 1.62), (0.03, 1.72), (0.07, 1.785), (0.125, 1.82), (0.2, 1.826), (0.27, 1.815),
                         (0.32, 1.78)], G + 0.012, 0.06, "r", segm=8, ile=14, stala=False,
                  tony=[{"ny": [-1.0, -0.2], "ton": "rd"}, {"ny": [0.5, 1.0], "ton": "rj"}])
    cz += [wal, lustro(wal)]
    cz.append(sciezka(S, T, [(0.8, 1.78), (0.9, 1.762), (1.0, 1.756), (1.1, 1.762), (1.2, 1.78)], G + 0.01, 0.055,
                      "r", segm=8, ile=10, stala=False, tony=[{"ny": [-1.0, -0.2], "ton": "rd"}]))
    # zapięcie: drewniany kołek z pętlą ze sznurka (v 0,43)
    y = 1.5
    q = T.p(0.0, y, G + 0.028)
    cz.append(walec_obly(S, (-0.085, q[1], q[2]), 0.045, 0.23, "bj", jasny="gj", ciemny="bd", segm=8, rot=(0, 0, 90)))
    cz.append(sciezka(S, T, [(0.035, y + 0.0), (0.02, y + 0.03), (-0.01, y + 0.03), (-0.035, y)], G + 0.02, 0.012, "a",
                      segm=4, ile=6))
    # skośne wypustki kieszeni nisko po bokach (ikona v 0,65–0,75: od zewnątrz w dół ku środkowi)
    for zn in (1, -1):
        sa, sb = T.s_z_x(zn * 0.44, 1.2), T.s_z_x(zn * 0.28, 1.08)
        w = 0.036
        cz.append(plat(S, T, [(sa, 1.2 - w), (sb, 1.08 - w)], [(sa, 1.2 + w), (sb, 1.08 + w)],
                       [(sa, 1.2 - w), (sa, 1.2 + w)], [(sb, 1.08 - w), (sb, 1.08 + w)], G - 0.01, 0.03,
                       lambda s_, y_, u, v, r: "bd" if r != "zew" or v < 0.2 or v > 0.8 else "b", nu=4, nv=4,
                       subsurf=1, brzeg=0.18))
    prz = ZL.W3.rzecz("klata", "Kubrak Drwala", "Woodcutter Jerkin", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF3, gj="B88A58")
    return prz


KN.KLATY["las_zwiad3"] = zwiad3_klata


# =========================================================================== ZWIADOWCA 1 — Kurtka z Kory
# Ikona (Zestaw_Zwiadowca1_Klata.png): kurtka z pionowych desek kory — po trzy deski na połówkę piersi (nierówne górne
# brzegi) zsznurowane na środku sznurkiem w X, szerokie deski na barkach z pętlami liny i węzłami na piersi, nad
# talią 3 zwoje grubej liny wokół tułowia, pod liną dół z pięciu nierównych desek na połówkę (poszarpany brzeg),
# w dekolcie ciemna koszulka. Z tyłu: pas desek (bez rozdziału na górę i dół — przykryty liną).
PF1 = {"bk": "2E1D0E", "bm": "7E5634"}
T_Z1 = T_Z2


def _ton_deski(k):
    """Ton deski o numerze k: trzy odcienie drewna na przemian; ścięty koniec (górny rant) jaśniejszy."""
    zew = ("b", "bm", "bj")[k % 3]

    def f(s, y, u, v, r):
        if r == "wew":
            return "bd"
        if r == "rant":
            return "sj" if v > 0.9 else "bd"
        return zew
    return f


def _deska(S, T, sa, sb, yb, ya, yc, h, gr=0.07, ton=None, nv=3):
    """Pionowa deska (płat na tułowiu): s od sa do sb, dół yb, góra ya (przy sa) … yc (przy sb), odsunięcie h."""
    return plat(S, T, [(sa, yb), (sb, yb)], [(sa, ya), (sb, yc)], [(sa, yb), (sa, ya)], [(sb, yb), (sb, yc)], h, gr,
                ton or _ton_deski(0), nu=3, nv=nv, subsurf=1, brzeg=0.16)


def zwiad1_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, T, G = "Klata", T_Z1, 0.07
    cz = [podszewka(S, T, "bd", "bk", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.8))]
    # deski przodu: górny rząd (do liny) i dolny (spódnica), trzy i pięć na połówkę, nierówne brzegi
    gora = [(0.025, 0.115, 1.34, 1.70, 1.76, 0.0), (0.12, 0.215, 1.34, 1.80, 1.78, 0.012),
            (0.22, 0.335, 1.34, 1.775, 1.735, 0.004)]
    dol = [(0.025, 0.1, 0.965, 1.4, 0.004), (0.105, 0.19, 0.935, 1.4, 0.014), (0.195, 0.285, 0.972, 1.4, 0.0),
           (0.29, 0.385, 0.94, 1.4, 0.012), (0.39, 0.5, 0.965, 1.4, 0.002)]
    for zn in (1, -1):
        for k, (sa, sb, yb, ya, yc, h) in enumerate(gora):
            d = _deska(S, T, sa, sb, yb, ya, yc, h, ton=_ton_deski(k + (1 if zn < 0 else 0)))
            cz.append(d if zn > 0 else lustro_siatki(d))
        for k, (sa, sb, yb, yt, h) in enumerate(dol):
            d = _deska(S, T, sa, sb, yb, yt, yt, h + 0.012, gr=0.075, ton=_ton_deski(k + 1 + (2 if zn < 0 else 0)))
            cz.append(d if zn > 0 else lustro_siatki(d))
    # plecy: pas desek (parzyste i nieparzyste kolumny na przemian), z lekkim stopniowaniem grubości
    NUT, NVT = 19, 7
    sP = 0.665
    dol_t = [(0.5, 0.97), (0.7, 0.95), (1.0, 0.94), (1.3, 0.95), (1.5, 0.97)]

    def ton_pl(s, y, u, v, r):
        if r == "wew":
            return "bd"
        if r == "rant":
            return "bd"
        return "b" if (idx(u, NUT) // 2) % 2 == 0 else "bm"

    def gr_pl(s, y, u, v):
        i = np.array([idx(x, NUT) for x in np.ravel(u)]).reshape(np.shape(u))
        return G * (0.86 + 0.14 * (i % 2)) * (0.6 + 0.4 * _bok(s))
    cz.append(plecy(S, T, ton_pl, gr_pl, dol_t, sP=sP, yg_t=1.79, yg_s=1.76, nut=NUT, nvt=NVT, subsurf=0))
    # deski na barkach: dwie na stronę, lekko wznoszone na zewnątrz, nad pachą (≤ 1,84 — spód głowy)
    tt = [{"ny": [0.5, 1.0], "ton": "bj"}, {"ny": [-1.0, -0.5], "ton": "bd"}]
    for zn in (1, -1):
        cz.append(loft(S, [(zn * 0.24, 1.76, 0.1), (zn * 0.5, 1.79, 0.1), (zn * 0.76, 1.815, 0.1)], 0.26, 0.068, "b",
                       n=4.0, segm=8, szer=(0, 0, 1), konce=("plaski", "plaski"), ile=5, tony=tt))
        cz.append(loft(S, [(zn * 0.26, 1.73, -0.16), (zn * 0.48, 1.755, -0.16), (zn * 0.7, 1.78, -0.16)], 0.22, 0.066,
                       "bm", n=4.0, segm=8, szer=(0, 0, 1), konce=("plaski", "plaski"), ile=5, tony=tt))
        # pętla liny: z deski na piersi do węzła, dwa końce zwisają
        cz.append(sciezka(S, T, [(zn * 0.3, 1.78), (zn * 0.285, 1.7), (zn * 0.265, 1.62)], G + 0.026, 0.02, "s", segm=5,
                          ile=6))
        q = T.p(zn * 0.262, 1.6, G + 0.03)
        cz.append(kula(S, q, 0.05, "sd", segm=8, n=5))
        for k, (ds, dy) in enumerate(((0.012, -0.12), (-0.02, -0.09))):
            cz.append(sciezka(S, T, [(zn * 0.262, 1.6), (zn * (0.262 + ds), 1.6 + dy)], G + 0.03, 0.015, "s", segm=4,
                              ile=3))
    # sznurowanie w X na środku piersi
    for (a, b) in (((-0.1, 1.64), (0.1, 1.44)), ((0.1, 1.64), (-0.1, 1.44))):
        cz.append(sciezka(S, T, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.01), b], G + 0.032, 0.021, "s", segm=5,
                          ile=7))
    # trzy zwoje liny wokół tułowia nad talią (od przodu przez plecy z powrotem)
    for k, y in enumerate((1.4, 1.335, 1.27)):
        pts = [(2.0 * i / 22.0, y + 0.012 * math.sin(2.0 * math.pi * i / 22.0 + k)) for i in range(23)]
        cz.append(sciezka(S, T, pts, G + 0.025 + 0.0 * k, 0.034, "s" if k % 2 == 0 else "sd", segm=5, ile=23,
                          stala=False, tony=[{"ny": [0.5, 1.0], "ton": "sj"}]))
    prz = ZL.W1.rzecz("klata", "Kurtka z Kory", "Bark Jacket", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF1, sj="E8D4A0")
    return prz


KN.KLATY["las_zwiad1"] = zwiad1_klata


# =========================================================================== ZWIADOWCA 4 — Płaszcz z Mchu
# Ikona (Zestaw_Zwiadowca4_Klata.png): płaszcz bez rękawów z grubego mchu — dwie połówki przodu rozchylone w odwrócone
# V (w środku ciemna zieleń), brzegi obszyte brązową skórą, od klamry z szyszką pod szyją skórzany pasek wzdłuż prawego
# brzegu z klamrą, kępy jasnego mchu na barkach i przy dole, kilka muchomorów (pomarańczowe kapelusze) przy barkach
# i na dole, łata ze ściegiem nisko po lewej, poszarpany dół. Barki zakrywa narzutka mchu na ramieniu (kość ramienia).
PF4 = {"mk": "3A5226", "bj": "8E6640", "sd": "9A7A44"}
T_Z4 = T_Z2


def _ton_mech(przod):
    def f(s, y, u, v, r):
        if r == "wew":
            return "ad"
        if r == "rant":
            return "md"
        if przod and u < 0.06:
            return "b"                                       # skórzana lamówka rozcięcia
        if v < 0.05:
            return "mk"
        return "md" if (idx(u, 9) * 3 + idx(v, 9) * 5) % 4 == 0 else "mk"
    return f


def _kepa_mchu(S, T, s, y, h, r, rng=0):
    """Kępa mchu: dwie spłaszczone grudki (jasny wierzch), leżą płasko na powierzchni."""
    cz = []
    for ds, dy, rr in ((0.0, 0.0, 1.0), (0.05, 0.035, 0.7)):
        q = T.p(s + ds, y + dy, h)
        cz.append(kula(S, q, r * rr, "mj", skala=(1.5, 1.2, 0.5), segm=6, n=4, tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    return cz


def _muchomor(S, T, s, y, h, r):
    q = np.array(T.p(s, y, h))
    return [walec_obly(S, tuple(np.round(q + np.array([0, r * 0.8, 0.0]), 4)), r * 0.28, r * 1.6, "wd", segm=5),
            kula(S, tuple(np.round(q + np.array([0, r * 1.7, 0.0]), 4)), r, "o", skala=(1.0, 0.65, 1.0), segm=7, n=4,
                 tony=[{"ny": [0.55, 1.0], "ton": "oj"}]),
            kula(S, tuple(np.round(q + np.array([r * 0.35, r * 2.0, r * 0.4]), 4)), r * 0.2, "w", segm=5, n=3),
            kula(S, tuple(np.round(q + np.array([-r * 0.4, r * 1.95, r * 0.35]), 4)), r * 0.17, "w", segm=5, n=3)]


def zwiad4_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, T, G = "Klata", T_Z4, 0.075
    cz = [podszewka(S, T, "ad", "c", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.8))]
    lewa = [(0.06, 0.955), (0.055, 1.3), (0.065, 1.6), (0.13, 1.825)]
    dol_p = [(0.06, 0.955), (0.2, 0.95), (0.36, 0.955), (0.5, 0.97)]
    dol_t = [(0.5, 0.97), (0.7, 0.95), (1.0, 0.94), (1.3, 0.95), (1.5, 0.97)]
    fl = lambda s, y, u, v: grub_kam(G)(s, y, u, v) * 1.0
    cz += kamizelka(S, T, (_ton_mech(True), _ton_mech(False)), (fl, fl), lewa, dol_p, dol_t, sV=0.13, nu=8, nv=8,
                    nut=12, nvt=8, subsurf=1)
    # kołnierz z mchu: gruby wałek wzdłuż rozcięcia ku szyi i po karku (góra ≤ 1,85)
    wal = sciezka(S, T, [(0.06, 1.42), (0.058, 1.55), (0.075, 1.67), (0.11, 1.775), (0.17, 1.82), (0.25, 1.82),
                         (0.31, 1.79)], G + 0.012, 0.06, "m", segm=8, ile=14, stala=False,
                  tony=[{"ny": [-1.0, -0.2], "ton": "md"}, {"ny": [0.5, 1.0], "ton": "mj"}])
    cz += [wal, lustro(wal)]
    cz.append(sciezka(S, T, [(0.8, 1.78), (0.9, 1.762), (1.0, 1.756), (1.1, 1.762), (1.2, 1.78)], G + 0.01, 0.06, "m",
                      segm=8, ile=10, stala=False, tony=[{"ny": [-1.0, -0.2], "ton": "md"}]))
    # skórzany pasek z klamrą wzdłuż prawego brzegu (+X): od szyszki pod szyją do klamry (ikona v 0,2–0,55)
    sa = [(0.075, 1.7), (0.083, 1.55), (0.083, 1.38), (0.083, 1.25)]
    d_, g_ = [(0.07, 1.25), (0.125, 1.25)], [(0.07, 1.72), (0.125, 1.72)]
    cz.append(plat(S, T, d_, g_, [(0.07, 1.25), (0.07, 1.72)], [(0.125, 1.25), (0.125, 1.72)], G - 0.012, 0.03,
                   lambda s, y, u, v, r: "bj" if r == "zew" and 0.15 < u < 0.85 else "b", nu=3, nv=5, subsurf=1,
                   brzeg=0.16))
    cz += ramka_klamry(S, T, 0.098, 1.33, G + 0.03, 0.1, 0.095, 0.014, "f", "fj", kolec=True)
    # szyszka na klamrze pod szyją
    q = np.array(T.p(0.0, 1.66, G + 0.03))
    cz.append(kula(S, tuple(np.round(q + np.array([0, -0.02, 0.05]), 4)), 0.075, "p", skala=(1.0, 1.4, 1.0), segm=8, n=6,
                   tony=[{"y": [q[1] + 0.075 * 1.4 * (k / 3.0 - 1.0) - 0.04, q[1] + 0.075 * 1.4 * (k / 3.0 - 1.0) - 0.01],
                          "ton": "pj"} for k in range(6)]))
    # kępy mchu (barki, dół), muchomory, łata ze ściegiem
    for sx, y, r in ((0.2, 1.76, 0.1), (0.3, 1.52, 0.085), (-0.23, 1.72, 0.09), (-0.3, 1.45, 0.08), (0.38, 1.1, 0.095),
                     (-0.17, 1.03, 0.08)):
        cz += _kepa_mchu(S, T, sx, y, G + 0.01, r)
    for sx, y, r in ((0.31, 1.67, 0.09), (-0.29, 1.65, 0.075), (0.45, 1.02, 0.07)):
        cz += _muchomor(S, T, sx, y, G + 0.01, r)
    cz.append(_kieszen(S, T, -0.62, -0.36, 1.0, 1.24, G - 0.012, "s", rant="sd", gr=0.03))
    for dx, dy in ((-0.11, 0.0), (0.0, 0.0), (0.11, 0.0)):
        cz.append(sciezka(S, T, [(T.s_z_x(-0.49 + dx, 1.12), 1.17 - 0.04), (T.s_z_x(-0.49 + dx, 1.12), 1.07 + 0.04)],
                          G + 0.03, 0.006, "sd", segm=4, ile=3))
    # poszarpany dół: nierówne zęby z mchu pod brzegiem (krótkie, szerokie)
    for zn in (1, -1):
        for k, s_ in enumerate((0.12, 0.2, 0.28, 0.36, 0.44)):
            p0 = T.p(zn * s_, 0.97, G * 0.55)
            cz.append(stozek(S, p0, (p0[0], p0[1] - (0.075 if k % 2 == 0 else 0.045), p0[2]), 0.05, "md", r1=0.014, segm=4))
    for k, s_ in enumerate((0.62, 0.78, 0.94, 1.1, 1.26, 1.42)):
        p0 = T.p(s_, 0.97, G * 0.55)
        cz.append(stozek(S, p0, (p0[0], p0[1] - (0.075 if k % 2 == 0 else 0.045), p0[2]), 0.05, "md", r1=0.014, segm=4))
    # tył: kępy mchu
    for s_, y, r in ((0.82, 1.55, 0.1), (1.16, 1.3, 0.09)):
        cz += _kepa_mchu(S, T, s_, y, G + 0.01, r)
    prz = ZL.W4.rzecz("klata", "Płaszcz z Mchu", "Moss Cloak", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF4, oj="F59A4A", fj="B8B8BC")
    return prz


KN.KLATY["las_zwiad4"] = zwiad4_klata


# =========================================================================== MAG — wspólne: szata z rękawami i połami
def poly_szaty(S, SD, T, TS, G, ton_p, ton_s, lewa, dol_p, dol_t, ygor=1.83, sV=0.17, nu=8, nv=9, nut=12, nvt=7,
               sa=None, yd=0.42, nus=22, nvs=8, gs=0.05, ton_pola=None, brzeg=0.06):
    """Część szaty: przód (lewa połowa + lustro) i plecy na UpperTorso oraz poły pod pasem na LowerTorso (rozcięcie
    z przodu o połowie szerokości sa(y), dół yd)."""
    cz = kamizelka(S, T, ton_p, (grub_kam(G, cienko=0.04, poduszka=0.05), grub_kam(G, cienko=0.04, poduszka=0.03)),
                   lewa, dol_p, dol_t, ygor=ygor, sV=sV, nu=nu, nv=nv, nut=nut, nvt=nvt, subsurf=1, brzeg=brzeg)
    sa = sa or (lambda y: 0.02 + 0.075 * float(np.clip((0.88 - y) / 0.48, 0.0, 1.0)))
    dol = [(sa(yd), yd), (0.5, yd), (1.0, yd), (1.5, yd), (2 - sa(yd), yd)]
    gora = [(sa(0.99), 0.99), (1.0, 0.99), (2 - sa(0.99), 0.99)]
    l_ = [(sa(y), y) for y in np.linspace(yd, 0.99, 6)]
    p_ = [(2 - sa(y), y) for y in np.linspace(yd, 0.99, 6)]
    cz.append(plat(SD, TS, dol, gora, l_, p_, 0.0, gs, ton_pola or ton_s, nu=nus, nv=nvs, subsurf=0, brzeg=0.05))
    return cz


def rekaw_dzwon(SR, X0, ton, jasny, spod, mankiet, r=(0.3, 0.315, 0.34, 0.37, 0.385), yy=(1.47, 1.36, 1.22, 1.1, 1.05),
                r_man=0.42, y_man=(1.125, 1.03)):
    """Rękaw na przedramieniu (lewym; prawy: para „x”): lekko rozszerzony ku dłoni, z grubym mankietem."""
    cz = [loft(SR, [(X0, y, 0) for y in yy], list(r), list(r), ton, n=2.4, segm=18, konce=("kopula", "plaski"),
               kopula=0.25, ile=9, tony=[{"ny": [-1.0, -0.6], "ton": spod}, {"ny": [0.6, 1.0], "ton": jasny}])]
    cz.append(loft(SR, [(X0, y_man[0], 0), (X0, y_man[1], 0)], r_man, r_man, mankiet, n=2.4, segm=18,
                   konce=("plaski", "plaski"), ile=3, tony=[{"ny": [-1.0, -0.5], "ton": spod}, {"ny": [0.5, 1.0], "ton": jasny}],
                   bez_decymacji=True))
    return cz


def gwiazda_xy(S, c, r, ton, ton_rant=None, gl=0.022, N=(0.0, 0.0, 1.0)):
    """Gwiazda przodem do +Z (rękaw, łata) o środku c."""
    return gwiazda(S, np.array(c, float), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]), np.array(N, float), r,
                   gl, ton, ton_rant)


# =========================================================================== MAG 1 — Szlafrok w Gwiazdki
# Ikona (Zestaw_Mag1_Klata.png): szary-niebieski szlafrok w złote gwiazdki — gruby zwijany kołnierz szalowy od szyi do
# pasa, w dekolcie ciemniejszy błękit, rękawy z wywiniętymi jaśniejszymi mankietami, na rękawie brązowa łata, dwie
# duże kieszenie nakładane na poły, pas z kokardą (osobny przedmiot Pas — „sznur od szlafroka”).
PF_M1 = {"nk": "3C4A70"}
T_M1 = KN.T_KA


def mag1_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    T, TS, G = T_M1, KN.T_SD, 0.062

    def ton_t(s, y, u, v, r):
        if r == "wew":
            return "nk"
        if r == "rant":
            return "nd"
        a = abs(((s + 1.0) % 2.0) - 1.0)
        return "nd" if 0.43 < a < 0.57 else "n"                  # cień pod pachą

    def ton_s(s, y, u, v, r):
        if r == "wew":
            return "nd"
        if r == "rant":
            return "nj"
        return "nj" if v < 0.09 else ("nd" if (idx(u, 22) % 7 == 6) else "n")    # jasny dolny rąbek, fałdy

    lewa = [(0.03, 0.955), (0.045, 1.25), (0.09, 1.52), (0.17, 1.83)]
    dol_p = [(0.03, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    cz = [podszewka(S, T, "nk", "nk", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += poly_szaty(S, SD, T, TS, G, ton_t, ton_s, lewa, dol_p, dol_t, ygor=1.83, sV=0.17)
    # gruby kołnierz szalowy (zwinięty): od pasa wzdłuż rozcięcia do barku i po karku
    rol = sciezka(S, T, [(0.032, 1.0), (0.04, 1.2), (0.065, 1.4), (0.105, 1.58), (0.16, 1.74), (0.2, 1.82), (0.27, 1.835),
                         (0.32, 1.805)], G + 0.02, 0.07, "nj", segm=8, ile=16, stala=False,
                  tony=[{"ny": [-1.0, -0.3], "ton": "nd"}, {"ny": [0.55, 1.0], "ton": "aj"}])
    cz += [rol, lustro(rol)]
    cz.append(sciezka(S, T, [(0.72, 1.79), (0.85, 1.765), (1.0, 1.76), (1.15, 1.765), (1.28, 1.79)], G + 0.015, 0.07,
                      "nj", segm=8, ile=10, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "nd"}]))
    # gwiazdki na szlafroku (przód, plecy, poły)
    for x, y, r in ((0.5, 1.62, 0.085), (0.36, 1.28, 0.08), (0.6, 1.12, 0.085), (-0.52, 1.55, 0.085), (-0.38, 1.24, 0.08),
                    (-0.58, 1.05, 0.08), (0.28, 1.76, 0.07), (-0.27, 1.72, 0.07)):
        cz.append(gwiazda_na(S, T, T.s_z_x(x, y), y, G - 0.002, r, 0.02, "y", "yd", obrot=x * 40))
    for s_, y, r in ((0.8, 1.62, 0.09), (1.2, 1.45, 0.085), (0.95, 1.15, 0.085), (1.35, 1.7, 0.07)):
        cz.append(gwiazda_na(S, T, s_, y, G - 0.002, r, 0.02, "y", "yd", obrot=s_ * 60))
    for x, y, r in ((0.45, 0.85, 0.08), (-0.2, 0.55, 0.08), (-0.55, 0.78, 0.085), (0.25, 0.5, 0.075)):
        cz.append(gwiazda_na(SD, TS, TS.s_z_x(x, y), y, 0.048, r, 0.02, "y", "yd", obrot=x * 50))
    # kieszenie nakładane na połach (ikona: dwie duże, nisko)
    for zn in (1, -1):
        cz.append(_kieszen(SD, TS, zn * 0.2, zn * 0.55, 0.52, 0.84, 0.042, "nj", rant="nd", gr=0.03))
    # rękawy: góra (z łatą i gwiazdkami), dół z wywiniętym mankietem
    cz += SZ.rekaw_gora(SRG, "n", "nj", "nd")
    cz.append(plytka(SRG, np.array([0.86, 1.6, 0.352]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]),
                     0.2, 0.2, 0.03, "p", "pd"))
    cz.append(gwiazda_xy(SRG, (0.86, 1.78, 0.34), 0.07, "y", "yd"))
    cz += rekaw_dzwon(SR, 0.875, "n", "nj", "nd", "nj")
    for y, r in ((1.35, 0.075), (1.18, 0.07)):
        cz.append(gwiazda_xy(SR, (0.875, y, 0.335 + (1.47 - y) * 0.1), r, "y", "yd"))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4400}, SD: {"kosc": "LowerTorso", "budzet": 900},
              SR: {"kosc": "LeftLowerArm", "budzet": 500, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 450, "para": "x"}}
    prz = ZL.M1.rzecz("klata", "Szlafrok w Gwiazdki", "Starry Bathrobe", siatki, cz, **ZL.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_M1, pd="5A4630")
    return prz


KN.KLATY["las_mag1"] = mag1_klata


# =========================================================================== MAG — pomocnicze: pętle liny, woreczki
def petla(S, c, X, Y, N, rx, ry, rot, ton, r=0.02, ile=12, kat0=0.0, kat1=360.0):
    """Pętla (oczko liny, kokardy, pierścień) w płaszczyźnie (X, Y) o środku c, półosie rx, ry, obrót rot (stopnie)."""
    pts = []
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(ile + 1):
        a = math.radians(kat0 + (kat1 - kat0) * i / ile)
        px, py = rx * math.cos(a), ry * math.sin(a)
        qx, qy = px * cr - py * sr, px * sr + py * cr
        pts.append(tuple(np.round(c + X * qx + Y * qy, 4)))
    return loft(S, pts, r, r, ton, segm=5, kopula=0.6, ile=len(pts), bez_decymacji=True)


def woreczek(S, T, s, y, h, szer, wys, gl, ton, ton_rant=None):
    """Mała płytka (kieszonka, pętla na fiolkę, łata) na powierzchni T w (s, y)."""
    P, X, Y, N = _uklad(T, s, y)
    return plytka(S, P + N * h, X, Y, N, szer, wys, gl, ton, ton_rant)


# =========================================================================== MAG 2 — Peleryna z Obrusa
# Ikona (Zestaw_Mag2_Klata.png): peleryna w niebiesko-białą kratę (obrus), pod szyją złota kokarda ze sznura z dwoma
# końcami, rozchylona z przodu (w środku ta sama krata, ciemniejsza), rozszerza się ku dołowi i kończy frędzlami;
# na ramionach opada na ramiona. Z tyłu zostaje szablon Plaszcz (fałdy kołyszące się w ruchu).
PF_M2 = {"cn": "20386E", "gd": "A87A1E"}
T_M2 = KN.T_KA


def mag2_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, SRG = "Klata", "Rekaw_Gora"
    T, G = T_M2, 0.058
    NU, NV, NUT, NVT = 11, 11, 15, 9
    lewa = [(0.07, 0.955), (0.065, 1.3), (0.08, 1.6), (0.16, 1.83)]
    dol_p = [(0.07, 0.955), (0.2, 0.95), (0.36, 0.955), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.95), (1.0, 0.945), (1.3, 0.95), (1.5, 0.965)]
    tk = lambda nu, nv: _ton_kratki(nu, nv, "aj", "nj", "n", "nd", "nj")
    cz = [podszewka(S, T, "nd", "cn", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += kamizelka(S, T, (tk(NU, NV), tk(NUT, NVT)), (grub_kam(G, cienko=0.04, poduszka=0.0),) * 2, lewa, dol_p, dol_t,
                    ygor=1.83, sV=0.16, nu=NU, nv=NV, nut=NUT, nvt=NVT, subsurf=0)
    # frędzle na dole połówek przodu (przeplatane białe i jasnoniebieskie)
    for zn in (1, -1):
        for k, s_ in enumerate((0.09, 0.15, 0.21, 0.27, 0.33, 0.39, 0.45)):
            p0 = T.p(zn * s_, 0.965, G * 0.5)
            dl = 0.12 if k % 2 == 0 else 0.085
            cz.append(stozek(S, p0, (p0[0], p0[1] - dl, p0[2]), 0.032, "aj" if k % 2 == 0 else "nj", r1=0.01, segm=4))
    # kokarda ze sznura pod szyją: węzeł, dwie pętle, dwa końce ze chwostami
    P, X, Y, N = _uklad(T, 0.0, 1.73)
    c = P + N * (G + 0.02)
    cz.append(kula(S, tuple(np.round(c, 4)), 0.052, "g", segm=8, n=5))
    for zn in (1, -1):
        cz.append(petla(S, c + X * zn * 0.11 + Y * 0.012, X, Y, N, 0.11, 0.062, zn * 18, "g", r=0.026))
    for zn, dx, dl in ((-1, -0.04, 0.22), (1, 0.045, 0.27)):
        q0 = c - Y * 0.02
        q1 = c + X * dx + Y * (-dl)
        cz.append(loft(S, [tuple(np.round(q0, 4)), tuple(np.round(q1, 4))], 0.021, 0.021, "g", segm=5, kopula=0.6,
                       ile=5, bez_decymacji=True))
        cz.append(stozek(S, tuple(np.round(q1 + Y * 0.0, 4)), tuple(np.round(q1 - Y * 0.1, 4)), 0.04, "gd", r1=0.012, segm=5))
    cz.append(SZ.zwoj_kaptura(S, "aj", "nj"))
    # narzutka na ramieniu (kość ramienia): rozszerzony ku dołowi walec w kratę, frędzle na brzegu
    kratka = []
    segm, ile, y0, y1 = 18, 9, 1.9, 1.4
    kol = 360.0 / segm
    for k in range(segm):
        if k % 2:
            kratka.append({"kat": [k * kol, (k + 1) * kol], "ton": "nj"})
    for r_ in range(5):
        ya, yb = y1 + 0.1 * r_, y1 + 0.1 * (r_ + 1)
        if r_ % 2:
            kratka.append({"y": [ya, yb], "ton": "nj"})
    for k in range(1, segm, 2):
        for r_ in range(1, 5, 2):
            kratka.append({"kat": [k * kol, (k + 1) * kol], "y": [y1 + 0.1 * r_, y1 + 0.1 * (r_ + 1)], "ton": "n"})
    X0 = 0.86
    cz.append(loft(SRG, [(X0, 1.9, 0), (X0, 1.8, 0), (X0, 1.6, 0), (X0, 1.4, 0)], [0.3, 0.34, 0.35, 0.37],
                   [0.3, 0.34, 0.35, 0.37], "aj", n=2.8, segm=segm, kopula=0.45, ile=ile,
                   tony=[{"ny": [-1.0, -0.5], "ton": "nd"}] + kratka))
    for k in range(10):
        a = math.radians(36.0 * k)
        cz.append(stozek(SRG, (X0 + 0.35 * math.cos(a), 1.41, 0.34 * math.sin(a)),
                         (X0 + 0.36 * math.cos(a), 1.41 - (0.1 if k % 2 == 0 else 0.07), 0.35 * math.sin(a)), 0.03,
                         "aj" if k % 2 == 0 else "nj", r1=0.01, segm=4))
    # tył: fałdy peleryny (szablon Plaszcz), kratka obrusa (pasy poziome + naprzemienne fałdy)
    Pl = SZ.Plaszcz(ton="aj", jasny=None, rant=None, naprzemian=("aj", "nj"), fala=0.06,
                    tony=[{"y": [y, y + 0.13], "ton": "n"} for y in (0.5, 0.78, 1.06, 1.34, 1.62)])
    cz += Pl.czesci()
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3600}, SRG: {"kosc": "LeftUpperArm", "budzet": 650, "para": "x"},
              **Pl.siatki(budzet=(1000, 1100))}
    prz = ZL.M2.rzecz("klata", "Peleryna z Obrusa", "Tablecloth Cape", siatki, cz, **ZL.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_M2, gj="F0C858")
    return prz


KN.KLATY["las_mag2"] = mag2_klata


# =========================================================================== MAG 3 — Szata z Zasłony
# Ikona (Zestaw_Mag3_Klata.png): fioletowa szata z zasłony — gruby zwinięty kaptur-kołnierz wokół szyi (w środku
# ciemny), złoty sznur z dwoma kółkami na piersi i dwoma chwostami, rękawy ¾ rozszerzone ze złotymi mankietami, dół
# w fałdy (plisy) ze złotym rąbkiem. Pas szaty to osobny przedmiot Pas (fiolki).
PF_M3 = {"cc": "321A44"}
T_M3 = KN.T_KA


def mag3_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    T, TS, G = T_M3, KN.T_SD, 0.062

    def ton_t(s, y, u, v, r):
        if r == "wew":
            return "cc"
        if r == "rant":
            return "ad"
        a = abs(((s + 1.0) % 2.0) - 1.0)
        return "ad" if 0.43 < a < 0.57 else ("aj" if u > 0.9 and v > 0.5 else "a")

    def ton_s(s, y, u, v, r):
        if r == "wew":
            return "ad"
        if r == "rant":
            return "g" if v < 0.1 or u < 0.07 or u > 0.93 else "ad"
        if v < 0.09:
            return "g"                                          # złoty rąbek
        return "aj" if (idx(u, 22) % 3 == 0) else ("ad" if idx(u, 22) % 3 == 2 else "a")        # plisy

    plisy = lambda s, y, u, v: 0.05 + 0.03 * (0.5 + 0.5 * np.cos(2 * np.pi * np.asarray(u) * 7.0))
    lewa = [(0.028, 0.955), (0.032, 1.3), (0.06, 1.55), (0.14, 1.83)]
    dol_p = [(0.028, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    cz = [podszewka(S, T, "cc", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += poly_szaty(S, SD, T, TS, G, ton_t, ton_s, lewa, dol_p, dol_t, ygor=1.83, sV=0.14, gs=plisy,
                     sa=lambda y: 0.018 + 0.045 * float(np.clip((0.88 - y) / 0.48, 0.0, 1.0)))
    # kaptur-kołnierz: gruby zwój wzdłuż dekoltu (w środku ciemny) + opadający fałd na plecach
    rol = sciezka(S, T, [(0.03, 1.5), (0.045, 1.6), (0.08, 1.7), (0.13, 1.78), (0.19, 1.83), (0.27, 1.84), (0.32, 1.81)],
                  G + 0.025, 0.085, "aj", segm=8, ile=14, stala=False,
                  tony=[{"ny": [-1.0, -0.3], "ton": "ad"}, {"ny": [0.55, 1.0], "ton": "aj"}])
    cz += [rol, lustro(rol)]
    cz.append(sciezka(S, T, [(0.72, 1.8), (0.85, 1.775), (1.0, 1.77), (1.15, 1.775), (1.28, 1.8)], G + 0.02, 0.085,
                      "aj", segm=8, ile=10, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "ad"}]))
    d_, g_ = [(0.72, 1.46), (1.28, 1.46)], [(0.7, 1.78), (1.3, 1.78)]
    cz.append(plat(S, T, [(0.72, 1.46), (0.86, 1.43), (1.0, 1.42), (1.14, 1.43), (1.28, 1.46)],
                   [(0.7, 1.78), (0.85, 1.76), (1.0, 1.755), (1.15, 1.76), (1.3, 1.78)], [(0.72, 1.46), (0.7, 1.78)],
                   [(1.28, 1.46), (1.3, 1.78)], G + 0.005, 0.06,
                   lambda s, y, u, v, r: "ad" if r != "zew" else ("aj" if v > 0.6 else "a"), nu=9, nv=5, subsurf=1,
                   brzeg=0.1))
    # złoty sznur: dwa kółka na piersi, sznur między nimi z zwisem, dwa chwosty
    h = G + 0.03
    for zn in (1, -1):
        P, X, Y, N = _uklad(T, zn * 0.14, 1.52)
        cz.append(petla(S, P + N * h, X, Y, N, 0.065, 0.065, 0, "g", r=0.024, ile=12))
        for pt in ZL.chwost(S, T.p(zn * 0.14, 1.46, h), 0.15, "g", "gd"):
            cz.append(pt)
    cz.append(sciezka(S, T, [(-0.135, 1.5), (-0.08, 1.43), (0.0, 1.405), (0.08, 1.43), (0.135, 1.5)], h, 0.019, "g",
                      segm=5, ile=8))
    cz.append(sciezka(S, T, [(-0.14, 1.58), (-0.1, 1.68), (-0.04, 1.74), (0.0, 1.75)], h, 0.019, "g", segm=5, ile=5))
    cz.append(sciezka(S, T, [(0.14, 1.58), (0.1, 1.68), (0.04, 1.74), (0.0, 1.75)], h, 0.019, "g", segm=5, ile=5))
    # rękawy ¾ rozszerzone, złote mankiety
    cz += SZ.rekaw_gora(SRG, "a", "aj", "ad")
    cz += rekaw_dzwon(SR, 0.875, "a", "aj", "ad", "g", r=(0.3, 0.315, 0.35, 0.405, 0.42), r_man=0.445,
                      y_man=(1.105, 1.04))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4400}, SD: {"kosc": "LowerTorso", "budzet": 1000},
              SR: {"kosc": "LeftLowerArm", "budzet": 450, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 350, "para": "x"}}
    prz = ZL.M3.rzecz("klata", "Szata z Zasłony", "Curtain Robe", siatki, cz, **ZL.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_M3)
    return prz


KN.KLATY["las_mag3"] = mag3_klata


# =========================================================================== MAG 4 — Kamizelka Alchemika
# Ikona (Zestaw_Mag4_Klata.png): brązowa skórzana kamizelka z głębokim dekoltem V (w środku ciemna koszula), trzy
# złote guziki w pionie przy brzegu zapięcia, dwie przypalone plamy (pomarańczowy żar), kieszonka na piersi z dwoma
# narzędziami, na dole dwa rzędy skórzanych pętelek z fiolkami (po lewej trzy, po prawej cztery, korki i kolory).
PF_M4 = {"gr": "5AB04A", "ck": "3A2414", "jj": "FFB04A"}
T_M4 = T_Z2


def mag4_klata():
    from swiat.postacie import zbroje_gladkie_las as ZL
    S, T, G = "Klata", T_M4, 0.082
    s0 = 0.012

    def ton(s, y, u, v, r):
        if r == "wew":
            return "ck"
        if r == "rant":
            return "bd"
        if u < 0.04 or u > 0.96 or v < 0.05 or v > 0.95:
            return "bd"
        a = abs(((s + 1.0) % 2.0) - 1.0)
        return "bj" if (a < 0.2 and y > 1.5 and s > 0) else "b"

    lewa = [(s0, 0.945), (s0, 1.36), (0.07, 1.6), (0.14, 1.825)]
    dol_p = [(s0, 0.945), (0.2, 0.94), (0.36, 0.945), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.94), (1.0, 0.93), (1.3, 0.94), (1.5, 0.965)]
    cz = [podszewka(S, T, "ck", "c", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78))]
    cz += kamizelka(S, T, ton, (grub_kam(G), grub_kam(G, poduszka=0.05)), lewa, dol_p, dol_t, sV=0.14, nu=6, nv=7,
                    nut=10, nvt=6)
    # trzy złote guziki przy brzegu zapięcia (cat −X = lewa strona rysunku)
    for y in (1.5, 1.3, 1.14):
        cz.append(walec_na(S, T, -0.06, y, G - 0.004, 0.036, 0.03, "g", jasny="g", segm=8))
    # przypalenia: ciemna plama z pomarańczowym żarem w środku (romb)
    for x, y, r in ((-0.37, 1.48, 0.1), (-0.58, 1.74, 0.055)):
        P, X, Y, N = _uklad(T, T.s_z_x(x, y), y)
        cz.append(plytka(S, P + N * (G - 0.006), (X + Y) * 0.7071, (Y - X) * 0.7071, N, r * 1.9, r * 2.3, 0.02, "c"))
        cz.append(plytka(S, P + N * (G + 0.004), (X + Y) * 0.7071, (Y - X) * 0.7071, N, r * 1.3, r * 1.7, 0.018, "jj", "od"))
    # kieszonka na piersi z dwoma narzędziami
    cz.append(_kieszen(S, T, 0.28, 0.5, 1.5, 1.66, G - 0.01, "bj", rant="bd", gr=0.034))
    q = T.p(T.s_z_x(0.39, 1.66), 1.66, G + 0.02)
    for dx, dy, ton_ in ((-0.04, 0.08, "f"), (0.03, 0.1, "fj")):
        cz.append(loft(S, [(q[0] + dx, q[1] - 0.05, q[2]), (q[0] + dx * 1.2, q[1] + dy, q[2] + 0.01)], 0.017, 0.017,
                       ton_, segm=5, kopula=0.6, bez_decymacji=True))
    # fiolki w skórzanych pętelkach: po stronie rysunku lewej (−X) trzy, po prawej (+X) cztery
    kol = ("p", "n", "r", "gr")
    zl = ZL.fiolka
    for x, y, k in ((-0.62, 1.1, 0), (-0.47, 1.07, 1), (-0.32, 1.1, 2), (0.2, 1.1, 3), (0.34, 1.07, 0), (0.48, 1.1, 1),
                    (0.62, 1.07, 2)):
        s_ = T.s_z_x(x, y)
        cz.append(woreczek(S, T, s_, y - 0.04, G - 0.006, 0.18, 0.2, 0.05, "ck", "c"))
        pt = T.p(s_, y + 0.025, G + 0.085)
        cz += zl(S, pt, kol[k % 4], {"p": "pj", "n": "n", "r": "r", "gr": "gr"}[kol[k % 4]], "bj", r=0.075)
    prz = ZL.M4.rzecz("klata", "Kamizelka Alchemika", "Alchemist Vest", {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz,
                      zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF_M4)
    return prz


KN.KLATY["las_mag4"] = mag4_klata


# =========================================================================== plansza zbiorcza osmiu klat
ZESTAWY_LAS = ("las_zwiad1", "las_zwiad2", "las_zwiad3", "las_zwiad4", "las_mag1", "las_mag2", "las_mag3", "las_mag4")


def zbiorcza_las(zestawy=None, nazwa="_zbiorcza_las", K=300):
    """Plansza zbiorcza: w wierszu ikona | stary kot | nowy kot przód | nowy kot w ataku | nowa klata 3/4
    (jak KN.zbiorcza, z własnym tytułem, mniejszym kafelkiem i nazwą wyniku)."""
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    zestawy = list(zestawy or ZESTAWY_LAS)
    f_tyt, f_op, f_mal = BG._czcionki()
    W = 20 + 5 * (K + 10) + 10
    H = 80 + len(zestawy) * (K + 44) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), "Klaty zbroi Lasu od nowa (D-251): ikona | stary | nowy kot przód | nowy kot w ataku | nowa klata",
           font=f_tyt, fill=(30, 30, 40))
    for r, zid in enumerate(zestawy):
        z = KN.ZG.opis_zestawu(zid)
        klata = next(p for p in z["przedmioty"] if p["rzecz"] == "klata")
        arkusz = Image.open(os.path.join(KN.ZG.PACZKA, z["arkusz"])).convert("RGB")
        _st, stary_kot = KN._stary_model(zid)
        obrazy = [(arkusz.crop(klata["ikona"]), (255, 255, 255)), (stary_kot, None)]
        for rasa, klip, kadr in (KN.UJECIA_KOTA[0], KN.UJECIA_KOTA[2]):
            sc = os.path.join(KN.CACHE, "%s_kot_%s_%s_%s.jpg" % (zid, rasa, klip, kadr))
            obrazy.append((Image.open(sc) if os.path.isfile(sc) else None, None))
        sc = os.path.join(KN.CACHE, "%s_34.png" % klata["id"])
        obrazy.append((Image.open(sc) if os.path.isfile(sc) else None, (214, 222, 236)))
        y = 80 + r * (K + 44)
        for i, (ob, tlo) in enumerate(obrazy):
            if ob is not None:
                BG._wklej(im, ob, 20 + i * (K + 10), y, K, K, **({"tlo": tlo} if tlo else {}))
        d.text((24, y + K + 6), klata["nazwa"], font=f_op, fill=(40, 40, 50))
    wyj = os.path.join(KN.WYNIK, nazwa + ".jpg")
    im.save(wyj, quality=88)
    print("plansza zbiorcza:", wyj)
    return wyj


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zbiorcza":
        with KN._Przelacz():
            zbiorcza_las([a for a in sys.argv[2:] if not a.startswith("--")] or None)
