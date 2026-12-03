# -*- coding: utf-8 -*-
"""Kuźnia kowala w miejscu dawnej zbrojowni (rozmowa Karola i Pawła z przewodnikiem 2.12.2026: „kuźnia ma stanąć
dokładnie tam, gdzie był sklep z bronią (sklepu już nie ma)” — sklep z bronią zastąpiła kuźnia, D-214).

Rząd północny, między sklepem maga a Bramą Leśną, w obrysie i bryle dawnej zbrojowni (20 × 20 st, ta sama skorupa:
kamienny parter z otworem 13 × 12,6 st, dwa piętra z muru pruskiego, ciemny dach z ceglanym kominem), więc rząd
i uliczka się nie zmieniają. Zbrojmistrz, lada i jego punkt E zniknęły. W środku kuźnia: kamienna podłoga, przy tylnej
ścianie po lewej palenisko z żarem (części „Żar”) pod okapem i kominem do stropu (nad nim komin dachu z dymem), obok
miech; na środku kowadło na pniu z rozżarzoną sztabą („Sztaba”) — za nim stoi kowal przodem do wejścia; beczka z wodą,
stojak z bronią na prawej ścianie, stos drewna i węgla, manekin w napierśniku (kuźnia wykuwa też zbroje). Na zewnątrz:
szyld z młotem na wysięgniku przy lewym filarze (deska „Szyld” — napis „BLACKSMITH” dokłada pakiet kowala), wielki młot
wbity w połać dachu i romb z młotem na piętrze.

Kowal (model, klip „kucie” i punkt E stawia pakiet swiat/kowal_proba, kontener KowalProba) stoi za kowadłem:
KOWAL i KOWADLO mają ten sam układ co kuźnia z 30.11 (kowadło 2,5 st przed kowalem, 0,25 w lewo, blat 2,6 st nad
podłogą), więc młot z klipu trafia w blat (test 4b w swiat/kowal_proba/testy/test_kowala.py). Ustawienia pakietu
kowala (ustawienia.json → kuznia: srodek_bazar, ry, kowal, punkt_e) liczą się z tych samych liczb: środek układu
kowala = KOWAL − (0,3; −1,05) w układzie tego modułu, obrócony o ry budynku.
Do 2.12.2026 kuźnia (11 × 16 st, otwarta) stała w rzędzie południowym między Bramą Twierdzy a Wrotami lochów —
tam wrócił stragan z klockami.
"""
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.krzywe_miasteczko.paleta import cien  # noqa: E402
from swiat.miasteczko_bazar import styl, wspolne  # noqa: E402
from swiat.miasteczko_bazar.wspolne import Y_PODLOGI  # noqa: E402

NAZWA = "Kuznia"
OBRYS = (20, 20)
WYSOKOSC = 36
BUDZET = 470
SCIANA, DACH = "kamien_cieply", "dach_zbrojownia"
T = 1.2                                          # grubość ścian skorupy
WN = OBRYS[0] / 2.0 - T                          # wnętrze: |x|, |z| ≤ 8,8
PODLOGA = 0.35            # wierzch kamiennej podłogi warsztatu nad brukiem (jak w kuźni pakietu kowala — kowal stoi na niej)
Z_PODLOGI = 3.1           # przód kamiennej podłogi warsztatu (dalej ku wejściu chodnik skorupy)
# układ modułu: front (otwór, ku uliczce) = +z, x w prawo patrząc z wnętrza na uliczkę
KOWAL = (0.5, -0.4)                              # stopy kowala (stoi przodem do +z, za kowadłem)
KOWADLO = (KOWAL[0] - 0.25, KOWAL[1] + 2.5)      # środek kowadła (jak w swiat/kowal_proba/kuznia.py)
PUNKT_E = (0.25, 3.3)                            # zaczep E kowala (pakiet kowala: punkt_e względem środka)
STOISKO = (1.0, 5.6)                             # gdzie staje gracz przy E (czas biegu, wolne miejsce)
PALENISKO = (-5.5, -7.3)
MIECH = (-7.0, -4.7)
CEGLA = "A04E2C"
WEGIEL, ZAR_ZOLTY = "2B2522", "FFC34A"
STAL, STAL_C = "AEB8C6", "566070"
KAMIEN, KAMIEN_C = styl.KAMIEN, styl.KAMIEN_C


def buduj(s, rnd):
    wspolne.skorupa(s, rnd, OBRYS[0], OBRYS[1], SCIANA, DACH, H0=14.0, otwor=13.0, otwor_x=0.5, H_otw=12.6, hp=6.0,
                    posadzka=("A69584", "Slate"), nawis=(2.0, 0.5, 0.8, 1.2), rz_p=-5.0, ry_p=5.0, dach_h=8.5,
                    rz_d=9.0, okap=2.8, podzial=0.58, markiza=(DACH, "biel"), okna_pietra=("okragle",), komin=-1,
                    duet="rycerz", na_pietrze=_romb_z_mlotem, na_dachu=_mlot_i_dym)
    _podloga(s)
    _palenisko_i_komin(s)
    _miech(s)
    _kowadlo(s)
    _wyposazenie(s)
    _szyld(s)
    zf = OBRYS[1] / 2.0
    zestaw.lata(s, (10.0, 4.0, -2.0), 2.6, 2.2, "pomarancz", ry=90)
    zestaw.wypadniety_klocek(s, (-8.6, 2.4, zf), (-9.2, 0, zf + 1.3), SCIANA)
    # miejsce kowala i E — E stawia pakiet kowala (KowalProba/Kuznia/E); tu tylko znacznik do czasu biegu i dla pakietu
    wspolne.znacznik(s, "kuznia", "kuznia", (STOISKO[0], 0.0, STOISKO[1]), stoisko=(STOISKO[0], 0.0, STOISKO[1]),
                     podpowiedz=(PUNKT_E[0], 1.5, PUNKT_E[1]), punkt=(KOWAL[0], PODLOGA, KOWAL[1]),
                     kowadlo=wspolne.swiat(s, (KOWADLO[0], PODLOGA, KOWADLO[1])), kier=(0, 0, 1), budynek=NAZWA,
                     nazwa="Kuźnia — kowal (E i model stawia swiat/kowal_proba)",
                     opis="stoisko = gdzie staje gracz przy E kowala; podpowiedz = zaczep E; punkt = stopy kowala "
                          "(przodem do kier, za kowadłem); 3.12.2026: w miejscu dawnej zbrojowni")


def _podloga(s):
    """Kamienna podłoga warsztatu (od tylnej ściany do kowadła) na posadzce skorupy, z jaśniejszymi płytami."""
    d = Z_PODLOGI + WN
    s.blok("Podłoga kuźni", (0, (Y_PODLOGI + PODLOGA) / 2.0, (Z_PODLOGI - WN) / 2.0), (2 * WN, PODLOGA - Y_PODLOGI, d),
           "8C7B6B", "Slate")
    with s.cechy(cien=False, kolizja=False):
        for i, (x, z, kol) in enumerate(((-2.6, -2.6, "A69584"), (3.4, -3.4, KAMIEN_C), (-1.0, 1.6, "A69584"),
                                         (4.0, 0.8, "A69584"), (-4.2, -1.0, KAMIEN_C), (6.0, -6.6, "A69584"))):
            s.blok("Płyta", (x, PODLOGA + 0.03, z), (2.2, 0.06, 1.8), kol, "Slate", rot=(0, (i * 13) % 20 - 10, 0))
        s.blok("Próg warsztatu", (0, PODLOGA - 0.05, Z_PODLOGI - 0.15), (2 * WN, 0.12, 0.3), KAMIEN_C, "Slate")


def _palenisko_i_komin(s):
    """Ceglane palenisko z żarem (Neon) przy tylnej ścianie, kamienny okap i komin do stropu (nad nim komin dachu)."""
    hx, hz = PALENISKO
    P = PODLOGA
    with s.grupa("Kuznia/Palenisko"):
        s.blok("Palenisko", (hx, P + 1.1, hz), (3.6, 2.2, 2.6), CEGLA, "Brick")
        s.blok("Palenisko wieniec", (hx, P + 2.3, hz), (3.8, 0.2, 2.8), KAMIEN_C, "Slate")
        with s.cechy(kolizja=False):
            s.blok("Wnęka", (hx, P + 0.75, hz + 1.31), (2.0, 0.9, 0.06), WEGIEL)
            with s.cechy(cien=False):
                s.blok("Wnęka żar", (hx, P + 0.6, hz + 1.36), (1.6, 0.4, 0.06), "neon_ogien", "Neon")
            for dx in (-1.55, 1.55):
                s.blok("Rant", (hx + dx, P + 2.55, hz), (0.3, 0.3, 2.6), KAMIEN_C, "Slate")
            s.blok("Rant tył", (hx, P + 2.55, hz - 1.15), (2.8, 0.3, 0.3), KAMIEN_C, "Slate")
            for i, (dx, dz) in enumerate(((-0.8, -0.4), (0.7, 0.3), (-0.1, 0.6), (0.9, -0.5))):
                s.blok("Węgiel", (hx + dx, P + 2.5, hz + dz), (0.7, 0.3, 0.6), WEGIEL, rot=(0, i * 23, 0))
            with s.cechy(cien=False):
                s.blok("Żar", (hx, P + 2.62, hz), (1.4, 0.18, 1.2), "neon_ogien", "Neon")
                s.blok("Żar jasny", (hx + 0.3, P + 2.7, hz + 0.1), (0.6, 0.12, 0.5), ZAR_ZOLTY, "Neon")
            for dx in (-1.5, 1.5):
                s.blok("Wspornik okapu", (hx + dx, P + 3.45, hz - 0.9), (0.3, 1.9, 0.3), "metal_ciemny")
            s.blok("Okap", (hx, P + 4.6, hz - 0.2), (3.8, 0.6, 2.7), KAMIEN, "Cobblestone")
            s.blok("Okap środek", (hx, P + 5.2, hz - 0.4), (2.9, 0.6, 2.1), KAMIEN_C, "Cobblestone")
        # komin od okapu do stropu (strop skorupy: spód 13,5 st)
        y0, y1 = P + 5.5, 13.5
        s.blok("Komin", (hx, (y0 + y1) / 2.0, hz - 0.6), (2.4, y1 - y0, 2.0), KAMIEN, "Cobblestone")
        with s.cechy(kolizja=False):
            s.blok("Komin pas", (hx, P + 9.0, hz - 0.6), (2.6, 0.4, 2.2), KAMIEN_C, "Slate")


def _miech(s):
    mx, mz = MIECH
    P = PODLOGA
    with s.grupa("Kuznia/Miech"):
        s.blok("Kozioł miecha", (mx, P + 0.45, mz), (1.0, 0.9, 1.6), styl.DREWNO_CIEMNE, "Wood")
        with s.cechy(kolizja=False):
            with s.uklad(pos=(mx, P + 1.25, mz), obrot=(0, -20, 6)):
                s.blok("Miech deska", (0, 0.32, 0), (1.3, 0.12, 2.0), styl.DREWNO, "Wood")
                s.blok("Miech deska", (0, -0.32, 0), (1.3, 0.12, 2.0), styl.DREWNO, "Wood")
                s.blok("Miech skóra", (0, 0, 0.1), (1.15, 0.55, 1.7), "8A5A2C", "Fabric")
                s.blok("Miech fałda", (0, 0, 0.1), (1.22, 0.12, 1.75), styl.DREWNO_CIEMNE, "Fabric")
                s.walec("Miech dysza", (0, 0, -1.25), 0.16, 0.8, "metal_ciemny", os="z")
                s.blok("Miech rączka", (0, 0.42, 1.25), (0.9, 0.14, 0.2), styl.DREWNO_CIEMNE, "Wood")
                s.blok("Miech drążek", (0, 0.9, 1.05), (0.14, 0.9, 0.14), styl.DREWNO_CIEMNE, "Wood", rot=(-20, 0, 0))


def _kowadlo(s):
    """Kowadło na pniu — ten sam kształt i wysokość co w kuźni pakietu kowala (blat 2,6 st nad podłogą)."""
    ax, az = KOWADLO
    P = PODLOGA
    with s.grupa("Kuznia/Kowadlo"):
        s.walec("Pień", (ax, P + 0.79, az), 0.8, 1.58, styl.DREWNO, "Wood", os="y")
        with s.cechy(kolizja=False):
            s.walec("Pień obręcz", (ax, P + 1.35, az), 0.83, 0.14, "metal_ciemny", os="y")
        s.blok("Kowadło stopa", (ax, P + 1.78, az), (1.6, 0.4, 1.1), "metal_ciemny")
        s.blok("Kowadło", (ax, P + 2.28, az), (3.0, 0.6, 1.3), "metal_ciemny")
        with s.cechy(kolizja=False):
            s.blok("Kowadło blat", (ax, P + 2.6, az), (3.02, 0.06, 1.32), STAL)
            s.klin("Kowadło róg", (ax + 2.05, P + 2.36, az), (1.3, 0.5, 1.1), "metal_ciemny", rot=(0, -90, 0))
            s.blok("Kowadło rant", (ax, P + 1.99, az), (3.06, 0.08, 1.36), styl.TUSZ)
            with s.cechy(cien=False):
                s.blok("Sztaba", (ax - 0.05, P + 2.72, az - 0.05), (2.0, 0.18, 0.3), "neon_ogien", "Neon", rot=(0, 4, 0))
            for i, (dx, dz, kol, r) in enumerate(((1.4, 0.6, STAL_C, 20), (1.8, 0.1, STAL, -15), (1.6, 0.9, "metal_ciemny", 70))):
                s.blok("Złom", (ax + dx, P + 0.15 + 0.08 * i, az + dz - 1.4), (0.7, 0.18, 0.35), kol,
                       rot=(0, r, 8 * (i % 2)))


def _wyposazenie(s):
    """Beczka z wodą przy kowadle, stojak z bronią na prawej ścianie, stos drewna i węgla przy tylnej ścianie,
    manekin w napierśniku przy lewej ścianie, lampa."""
    P = PODLOGA
    zestaw.beczka(s, (-3.4, P, 1.4), "woda", r=1.3, h=3.0, przechyl=(0, 4))
    with s.cechy(kolizja=False):
        s.blok("Szczypce", (-2.5, P + 1.4, 0.9), (0.1, 1.8, 0.1), "metal_ciemny", rot=(0, 0, 18))
    # stojak z bronią przy prawej ścianie (od środka, za oknem bocznym), przodem do wnętrza
    xr = WN - 0.25
    zs = -6.0
    with s.grupa("Kuznia/Stojak"):
        for z in (zs - 1.6, zs + 1.6):
            s.blok("Stojak słup", (xr, P + 2.1, z), (0.3, 4.2, 0.3), styl.DREWNO_CIEMNE, "Wood")
        with s.cechy(kolizja=False):
            for y in (1.2, 3.6):
                s.blok("Stojak belka", (xr, P + y, zs), (0.35, 0.25, 3.4), styl.DREWNO, "Wood")
            for i, z in enumerate((zs - 1.0, zs, zs + 1.0)):
                with s.uklad(pos=(xr - 0.25, P + 0.6, z), obrot=(0, 90, 6 * (i - 1))):
                    if i != 1:
                        s.blok("Miecz ostrze", (0, 1.8, 0), (0.32, 2.8, 0.1), STAL)
                        s.blok("Miecz jelec", (0, 0.3, 0.02), (0.9, 0.18, 0.2), "zloto")
                        s.blok("Miecz rękojeść", (0, -0.05, 0.02), (0.18, 0.6, 0.18), styl.DREWNO, "Wood")
                    else:
                        s.blok("Topór trzonek", (0, 1.4, 0), (0.18, 2.8, 0.18), styl.DREWNO, "Wood")
                        s.blok("Topór ostrze", (0, 2.6, 0.35), (0.12, 0.8, 0.7), STAL)
            s.walec("Tarcza", (xr - 0.12, P + 5.4, zs), 0.95, 0.2, DACH, os="x")
            s.walec("Tarcza rant", (xr - 0.08, P + 5.4, zs), 1.02, 0.12, "zloto", os="x")
    # stos drewna i węgla przy tylnej ścianie (prawa połowa)
    with s.grupa("Kuznia/Opal"):
        for i in range(3):
            for j in range(3 - i):
                s.walec("Polano", (1.6 + j * 0.85 + i * 0.42, P + 0.4 + i * 0.72, -WN + 0.9), 0.4, 2.2, "8A5A36", "Wood",
                        os="z")
        with s.cechy(kolizja=False):
            s.blok("Węgiel kupka", (3.6, P + 0.25, -6.2), (1.8, 0.5, 1.2), WEGIEL, rot=(0, 15, 0))
            s.walec("Wiadro", (0.4, P + 0.5, -7.9), 0.5, 1.0, "metal_ciemny", os="y")
    # manekin w napierśniku po lewej, przy ścianie (poza drogą do kowadła) — kuźnia wykuwa też zbroje
    with s.uklad(pos=(-6.6, Y_PODLOGI, 4.4), obrot=(0, 35, 0)):
        s.blok("Manekin podstawa", (0, 0.3, 0), (2.2, 0.6, 2.2), "drewno_ciemne", "Wood")
        with s.cechy(kolizja=False):
            s.blok("Manekin słup", (0, 2.8, 0), (0.5, 4.6, 0.5), "drewno", "Wood")
            s.blok("Napierśnik", (0, 5.6, 0), (2.8, 2.6, 1.6), "tynk_blekit")
            s.blok("Napierśnik pas", (0, 5.0, 0.0), (2.95, 0.5, 1.75), "zloto")
            s.blok("Napierśnik naramiennik", (-1.6, 6.7, 0), (1.2, 0.8, 1.7), cien(s, "tynk_blekit", 0.85), rot=(0, 0, 15))
            s.blok("Napierśnik naramiennik", (1.6, 6.7, 0), (1.2, 0.8, 1.7), cien(s, "tynk_blekit", 0.85), rot=(0, 0, -15))
            s.blok("Hełm", (0, 7.8, 0), (1.8, 1.6, 1.8), "metal_ciemny")
            s.blok("Hełm grzebień", (0, 8.8, 0), (0.4, 0.6, 1.9), "dach_karczma")
    wspolne.lampa(s, (0.5, 13.45, -2.5), lancuch=1.6)


def _mlot(s, dl=2.6, obuch=(1.6, 0.75, 0.3)):
    """Młot w układzie bieżącym: trzonek wzdłuż +y od (0, 0, 0), obuch u góry (płaski, do szyldów)."""
    s.blok("Szyld młot trzonek", (0, dl / 2.0, 0), (0.35, dl, 0.2), styl.DREWNO, "Wood")
    s.blok("Szyld młot obuch", (0, dl + 0.1, 0.02), obuch, STAL_C)
    s.blok("Szyld młot obuch", (0, dl + 0.1, 0.1), (obuch[0] - 0.3, obuch[1] - 0.25, obuch[2]), STAL)


def _szyld(s):
    """Szyld z młotem: deska „Szyld” na wysięgniku przy lewym filarze (napis dokłada pakiet kowala w Studio; lico
    z napisem = strona +Z części, tu zwrócona ku zachodowi uliczki — skąd przychodzi gracz ze startu)."""
    zf = OBRYS[1] / 2.0
    xs = -OBRYS[0] / 2.0 + 1.6
    with s.grupa("Kuznia/Szyld"), s.cechy(kolizja=False):
        s.blok("Wysięgnik szyldu", (xs, 9.7, zf + 1.4), (0.35, 0.35, 2.8), styl.DREWNO_CIEMNE)
        s.blok("Wysięgnik zastrzał", (xs, 8.9, zf + 0.7), (0.25, 0.25, 1.9), styl.DREWNO_CIEMNE, rot=(-40, 0, 0))
        for dz in (0.6, 2.4):
            s.blok("Łańcuszek", (xs, 9.15, zf + dz), (0.08, 1.1, 0.08), "metal_ciemny")
        with s.uklad(pos=(xs, 7.85, zf + 1.5), obrot=(0, -90, 0)):
            s.blok("Szyld rama", (0, 0, -0.06), (4.0, 1.45, 0.06), styl.DREWNO_CIEMNE, "Wood")
            s.blok("Szyld", (0, 0, 0), (3.8, 1.25, 0.16), "drewno_jasne", "Wood")
            # młot pod deską (widać go z obu stron uliczki)
            with s.uklad(pos=(0.9, -0.75, 0.0), obrot=(0, 0, 180 + 35)):
                _mlot(s, dl=1.4, obuch=(1.0, 0.5, 0.25))


def _romb_z_mlotem(s, p):
    """Romb w kolorze dachu z młotem na prawej części piętra (zamiast dawnej tarczy ze strzałami)."""
    with s.uklad(pos=(0.22 * p["W1"], p["hp"] * 0.5, p["D1"] / 2.0 + 0.1)), s.cechy(kolizja=False):
        s.blok("Szyld młot tło", (0, 0, 0.1), (3.4, 3.4, 0.2), DACH, rot=(0, 0, 45))
        s.blok("Szyld młot rama", (0, 0, 0.02), (3.8, 3.8, 0.15), styl.DREWNO_CIEMNE, rot=(0, 0, 45))
        with s.uklad(pos=(0.3, -1.4, 0.3), obrot=(0, 0, 35)):
            _mlot(s, dl=2.4)


def _mlot_i_dym(s, d):
    """Wielki młot wbity w połać frontową po prawej (jak dawniej miecz zbrojowni) i dym nad kominem dachu."""
    info = d["info"]
    zr, zfe = info["z_kalenicy"], d["D1"] / 2.0 + d["okap"]
    t = 0.4
    z = zr + (zfe - zr) * t
    y = d["dach_h"] * (1 - t)
    with s.uklad(pos=(0.18 * d["W1"], y - 1.2, z), obrot=(12, 15, -16)), s.cechy(kolizja=False):
        s.blok("Młot trzonek", (0, 2.6, 0), (0.7, 5.6, 0.7), styl.DREWNO, "Wood")
        s.blok("Młot obręcz", (0, 5.0, 0), (0.85, 0.35, 0.85), "metal_ciemny")
        s.blok("Młot obuch", (0, 6.0, 0), (3.6, 1.7, 1.7), STAL_C)
        s.blok("Młot obuch lico", (-1.85, 6.0, 0), (0.15, 1.5, 1.5), STAL)
        s.blok("Młot obuch lico", (1.85, 6.0, 0), (0.15, 1.5, 1.5), STAL)
        s.blok("Młot obrys", (0, 6.0, -0.1), (3.9, 2.0, 1.6), styl.TUSZ)
    # dym nad kominem dachu (styl.dach: komin = −1 → x = −0,28 W, z = −0,45 połowy głębokości, wylot ok. H + 4,2)
    H = d["dach_h"]
    if H > 0:
        kx, kz = -d["W1"] * 0.28, -(d["D1"] / 2.0) * 0.45
        with s.cechy(kolizja=False, cien=False):
            zestaw.dym(s, (kx + 0.3, H + 5.4, kz), 3, 0.8, kolor="biel")

