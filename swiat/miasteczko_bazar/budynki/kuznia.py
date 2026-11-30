# -*- coding: utf-8 -*-
"""Kuźnia — własny budynek kowala w ciągu sklep–mag–kowal (sesja główna Karola i Pawła 30.11.2026: kowal stał za blisko
bramy; „ciąg sklep–mag–kowal”). Rząd południowy, naprzeciw sklepu maga, w miejscu dawnego straganu „klocki” (stragan
przeniesiony na plac handlarza), między Bramą Twierdzy a Wrotami lochów.

Mała otwarta kuźnia w stylu miasteczka: kamienna podłoga, kamienne ściany boczne i tył z murem pruskim nad cokołem,
otwarty front pod ciemną belką, dwuspadowy dach szczytem do uliczki. W środku: kamienny komin z żarzącym się paleniskiem
(części „Żar”), miech, kowadło na pniu z rozżarzoną sztabą („Sztaba”), beczka z wodą, stojak z bronią, stos drewna
i węgla; na zewnątrz szyld z młotem (deska „Szyld” — napis „BLACKSMITH” dokłada pakiet kowala — i wielki młot na
szczycie). Obrys 11 × 16 st: szerzej się nie da (między rusztowaniem Bramy Twierdzy x 16,5 — żerdzie do 13 st
wysokości — a cokołem Wrót lochów x 28,7 jest 12,2 st, a okap dachu wystaje 1,2 st za ściany), więc kuźnia jest
głębsza zamiast szersza (176 st² zamiast zamówionych ok. 16 × 14).

Kowal (model, klip „kucie” i punkt E stawia pakiet swiat/kowal_proba, kontener KowalProba) stoi za kowadłem, przodem do
uliczki: KOWAL i KOWADLO mają ten sam układ co dawna kuźnia pakietu kowala (kowadło 2,5 st przed kowalem, 0,25 w lewo),
więc młot z klipu trafia w blat (pilnuje tego test 4b w swiat/kowal_proba/testy/test_kowala.py). Ustawienia pakietu
kowala (ustawienia.json → kuznia: srodek_bazar, ry, kowal, punkt_e) liczą się z tych samych liczb: środek układu kowala
= KOWAL − (0,3; −1,05) w układzie tego modułu.
"""
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.miasteczko_bazar import styl, wspolne  # noqa: E402

NAZWA = "Kuznia"
OBRYS = (11.0, 16.0)
WYSOKOSC = 19
BUDZET = 300
KOD = "dach_stajnia"
PODLOGA = 0.35            # wierzch kamiennej podłogi nad brukiem (jak w kuźni pakietu kowala — kowal stoi na niej)
T = 1.0                   # grubość ścian
H_SCIAN = 11.4            # wierzch ścian i belki frontu (otwór frontu ok. 9,4 × 10,3 st)
DACH_H = 4.6
# układ modułu: front (otwarty, ku uliczce) = +z, x w prawo patrząc z wnętrza na uliczkę
KOWAL = (0.6, -0.4)                              # stopy kowala (stoi przodem do +z, za kowadłem)
KOWADLO = (KOWAL[0] - 0.25, KOWAL[1] + 2.5)      # środek kowadła (jak w swiat/kowal_proba/kuznia.py)
PUNKT_E = (2.2, 4.4)                             # zaczep E kowala (pakiet kowala, ustawienia: punkt_e względem środka)
STOISKO = (2.0, 6.4)                             # gdzie staje gracz przy E (czas biegu, wolne miejsce)
PALENISKO = (-2.4, -5.7)
MIECH = (-3.9, -3.1)
CEGLA, CEGLA_C = "A04E2C", "7C3A21"
WEGIEL, ZAR_ZOLTY = "2B2522", "FFC34A"
STAL, STAL_C = "AEB8C6", "566070"
KAMIEN, KAMIEN_C = styl.KAMIEN, styl.KAMIEN_C


def _sciany(s):
    """Tył i boki: kamienny cokół 3 st, wyżej tynk z murem pruskim; front otwarty pod belką na dwóch słupach."""
    W, D = OBRYS
    xs = W / 2.0 - T / 2.0
    zt = -D / 2.0 + T / 2.0
    hc = 3.0
    # tył
    s.blok("Kamień muru", (0, hc / 2.0, zt), (W, hc, T), "D8CFC4")
    s.blok("Ściana tynk", (0, hc + (H_SCIAN - hc) / 2.0, zt), (W, H_SCIAN - hc, T), "tynk_krem")
    # boki (od tyłu do frontu)
    for sx in (-1, 1):
        s.blok("Kamień muru", (sx * xs, hc / 2.0, 0), (T, hc, D), "D8CFC4")
        s.blok("Ściana tynk", (sx * xs, hc + (H_SCIAN - hc) / 2.0, 0), (T, H_SCIAN - hc, D), "tynk_krem")
    with s.cechy(kolizja=False):
        # mur pruski: pionowe słupki i rygle na licach boków (od zewnątrz i od środka) i z tyłu od środka
        for sx in (-1, 1):
            for strona in (-1, 1):
                xx = sx * xs + strona * (T / 2.0 + 0.06)
                for z in (-D / 2.0 + 0.6, -2.6, 2.6, D / 2.0 - 1.4):
                    s.blok("Szachulec słup", (xx, hc + (H_SCIAN - hc) / 2.0, z), (0.2, H_SCIAN - hc - 0.3, 0.6),
                           styl.DREWNO_CIEMNE)
                for y in (hc + 0.4, 7.2, H_SCIAN - 0.6):
                    s.blok("Szachulec rygiel", (xx + strona * 0.04, y, -0.4), (0.2, 0.5, D - 1.6), styl.DREWNO_CIEMNE)
        for y in (hc + 0.4, 7.2, H_SCIAN - 0.6):
            s.blok("Szachulec rygiel", (0, y, zt + T / 2.0 + 0.08), (W - 2 * T - 0.2, 0.5, 0.2), styl.DREWNO_CIEMNE)
        for sx in (-1, 1):
            s.blok("Cokół kamienny", (sx * (xs + 0.15), 0.6, 0), (T + 0.5, 1.2, D + 0.3), KAMIEN_C)
    # front: dwa słupy i belka (otwór ≥ 8 × 10 — sprawdz.py)
    zf = D / 2.0 - 0.5
    for sx in (-1, 1):
        s.blok("Szachulec słup", (sx * (W / 2.0 - 0.5), (H_SCIAN - 0.8) / 2.0, zf), (1.12, H_SCIAN - 0.8, 1.12),
               styl.DREWNO_CIEMNE)
    with s.cechy(kolizja=False):
        s.blok("Belka frontu", (0, H_SCIAN - 0.3, zf), (W + 0.4, 0.9, 1.2), styl.DREWNO_CIEMNE)
        for sx in (-1, 1):
            s.blok("Zastrzał", (sx * (W / 2.0 - 1.4), H_SCIAN - 1.3, zf), (0.35, 2.2, 0.35), styl.DREWNO_CIEMNE,
                   rot=(0, 0, sx * 40))


def _podloga(s):
    W, D = OBRYS
    s.blok("Podłoga kuźni", (0, PODLOGA / 2.0, 0), (W - 0.2, PODLOGA, D - 0.2), "8C7B6B", "Slate")
    with s.cechy(cien=False, kolizja=False):
        for i, (x, z, kol) in enumerate(((-2.6, -1.6, "A69584"), (2.4, -3.4, KAMIEN_C), (-1.0, 3.9, "A69584"),
                                         (3.0, 1.2, "A69584"), (-3.2, 5.6, KAMIEN_C))):
            s.blok("Płyta", (x, PODLOGA + 0.03, z), (2.2, 0.06, 1.8), kol, "Slate", rot=(0, (i * 13) % 20 - 10, 0))
        s.blok("Próg", (0, 0.2, D / 2.0 - 0.1), (W - 2.0, 0.4, 0.3), KAMIEN_C, "Slate")


def _palenisko_i_komin(s):
    """Kamienny komin z paleniskiem przy tylnej ścianie: ceglana palenisko-skrzynia z żarem (Neon) i okapem, nad nim
    kamienny komin przez dach (czapa ok. 19 st nad brukiem) z dymem."""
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
        # komin: od okapu przez dach (bez kolizji powyżej ścian — gracz tam nie sięga)
        s.blok("Komin", (hx, P + 7.6, hz - 0.6), (2.4, 4.6, 2.0), KAMIEN, "Cobblestone")
        with s.cechy(kolizja=False):
            s.blok("Komin", (hx, P + 13.6, hz - 0.6), (2.2, 7.4, 1.9), KAMIEN, "Cobblestone")
            s.blok("Komin pas", (hx, P + 10.0, hz - 0.6), (2.6, 0.4, 2.2), KAMIEN_C, "Slate")
            s.blok("Komin czapa", (hx, P + 17.45, hz - 0.6), (2.9, 0.45, 2.5), styl.TUSZ)
            with s.cechy(cien=False):
                zestaw.dym(s, (hx + 0.3, P + 18.6, hz - 0.4), 3, 0.8, kolor="biel")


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
                s.blok("Złom", (ax + dx, P + 0.15 + 0.08 * i, az + dz + 0.6), (0.7, 0.18, 0.35), kol,
                       rot=(0, r, 8 * (i % 2)))


def _wyposazenie(s):
    """Beczka z wodą, stojak z bronią na prawej ścianie, stos drewna i węgla, wiadro, lampa."""
    W, D = OBRYS
    P = PODLOGA
    zestaw.beczka(s, (-3.1, P, 4.9), "woda", r=1.3, h=3.0, przechyl=(0, 4))
    with s.cechy(kolizja=False):
        s.blok("Szczypce", (-2.2, P + 1.4, 4.4), (0.1, 1.8, 0.1), "metal_ciemny", rot=(0, 0, 18))
    # stojak z bronią przy prawej ścianie (od środka), przodem do wnętrza
    xr = W / 2.0 - T - 0.25
    with s.grupa("Kuznia/Stojak"):
        for z in (-3.6, -0.4):
            s.blok("Stojak słup", (xr, P + 2.1, z), (0.3, 4.2, 0.3), styl.DREWNO_CIEMNE, "Wood")
        with s.cechy(kolizja=False):
            for y in (1.2, 3.6):
                s.blok("Stojak belka", (xr, P + y, -2.0), (0.35, 0.25, 3.4), styl.DREWNO, "Wood")
            for i, z in enumerate((-3.0, -2.0, -1.0)):
                with s.uklad(pos=(xr - 0.25, P + 0.6, z), obrot=(0, 90, 6 * (i - 1))):
                    if i != 1:
                        s.blok("Miecz ostrze", (0, 1.8, 0), (0.32, 2.8, 0.1), STAL)
                        s.blok("Miecz jelec", (0, 0.3, 0.02), (0.9, 0.18, 0.2), "zloto")
                        s.blok("Miecz rękojeść", (0, -0.05, 0.02), (0.18, 0.6, 0.18), styl.DREWNO, "Wood")
                    else:
                        s.blok("Topór trzonek", (0, 1.4, 0), (0.18, 2.8, 0.18), styl.DREWNO, "Wood")
                        s.blok("Topór ostrze", (0, 2.6, 0.35), (0.12, 0.8, 0.7), STAL)
            s.walec("Tarcza", (xr - 0.12, P + 5.4, -2.0), 0.95, 0.2, "dach_zbrojownia", os="x")
            s.walec("Tarcza rant", (xr - 0.08, P + 5.4, -2.0), 1.02, 0.12, "zloto", os="x")
    # stos drewna i węgla w prawym tylnym kącie
    with s.grupa("Kuznia/Opal"):
        for i in range(3):
            for j in range(3 - i):
                s.walec("Polano", (2.6 + j * 0.85 + i * 0.42, P + 0.4 + i * 0.72, -5.8), 0.4, 2.2, "8A5A36", "Wood", os="z")
        with s.cechy(kolizja=False):
            s.blok("Węgiel kupka", (3.2, P + 0.25, -4.4), (1.8, 0.5, 1.2), WEGIEL, rot=(0, 15, 0))
            s.walec("Wiadro", (1.4, P + 0.5, -6.0), 0.5, 1.0, "metal_ciemny", os="y")
    wspolne.lampa(s, (0.6, H_SCIAN - 0.6, 1.6), lancuch=1.6)


def _szyld(s):
    """Szyld z młotem: deska „Szyld” na wysięgniku przy prawym słupie frontu (napis dokłada pakiet kowala w Studio)
    i wielki młot nad belką frontu, na szczycie dachu."""
    W, D = OBRYS
    zf = D / 2.0 - 0.5
    with s.grupa("Kuznia/Szyld"), s.cechy(kolizja=False):
        s.blok("Wysięgnik szyldu", (W / 2.0 - 1.2, 8.9, zf + 1.3), (0.3, 0.3, 2.6), styl.DREWNO_CIEMNE)
        for dz in (0.5, 2.1):
            s.blok("Łańcuszek", (W / 2.0 - 1.2, 8.35, zf + dz), (0.08, 1.1, 0.08), "metal_ciemny")
        with s.uklad(pos=(W / 2.0 - 1.2, 7.1, zf + 1.3), obrot=(0, 90, 0)):
            s.blok("Szyld rama", (0, 0, -0.06), (3.8, 1.35, 0.06), styl.DREWNO_CIEMNE, "Wood")
            s.blok("Szyld", (0, 0, 0), (3.6, 1.15, 0.16), "drewno_jasne", "Wood")
        # młot na szczycie: romb w kolorze dachu na licu szczytu, na nim trzonek ukosem i stalowy obuch (pod okapem
        # dachu, widoczny z uliczki)
        yc, zc = H_SCIAN + 1.7, D / 2.0 + 0.25
        s.blok("Szyld młot tło", (0, yc, zc), (2.6, 2.6, 0.2), "dach_stajnia", rot=(0, 0, 45))
        s.blok("Szyld młot rama", (0, yc, zc - 0.05), (2.9, 2.9, 0.15), styl.DREWNO_CIEMNE, rot=(0, 0, 45))
        with s.uklad(pos=(0, yc, zc + 0.2), obrot=(0, 0, -35)):
            s.blok("Szyld młot trzonek", (0, -0.2, 0), (0.35, 2.6, 0.2), styl.DREWNO, "Wood")
            s.blok("Szyld młot obuch", (0, 1.0, 0.02), (1.6, 0.75, 0.3), STAL_C)
            s.blok("Szyld młot obuch", (0, 1.0, 0.1), (1.3, 0.5, 0.3), STAL)


def buduj(s, rnd):
    W, D = OBRYS
    _podloga(s)
    _sciany(s)
    # dach dwuspadowy szczytem do uliczki (kalenica wzdłuż z): styl.dach obrócony o 90° (kalenica wzdłuż jego X)
    with s.uklad(pos=(0, H_SCIAN, 0), obrot=(0, 90, 0)):
        styl.dach(s, D, W, DACH_H, KOD, okap=0.4, okap_bok=0.9, grub=0.9, k=7)   # okap 0,4: rusztowanie bramy obok
    _palenisko_i_komin(s)
    _miech(s)
    _kowadlo(s)
    _wyposazenie(s)
    _szyld(s)
    # wejście (otwarty front) — dla ścieżek-kodów i kontroli przejść (sprawdz.py: ≥ 8 × 10)
    wspolne.znacznik(s, "wejscie", "wejscie_" + NAZWA, (0.0, 0.0, D / 2.0), kier=(0, 0, 1), szer=round(W - 2.0 - 0.2, 2),
                     wys=round(H_SCIAN - 0.7 - PODLOGA, 2), budynek=NAZWA, opis="otwarty front kuźni (30.11.2026)")
    # miejsce kowala i E — E stawia pakiet kowala (KowalProba/Kuznia/E); tu tylko znacznik do czasu biegu i dla pakietu
    wspolne.znacznik(s, "kuznia", "kuznia", (STOISKO[0], 0.0, STOISKO[1]), stoisko=(STOISKO[0], 0.0, STOISKO[1]),
                     podpowiedz=(PUNKT_E[0], 1.5, PUNKT_E[1]), punkt=(KOWAL[0], PODLOGA, KOWAL[1]),
                     kowadlo=wspolne.swiat(s, (KOWADLO[0], PODLOGA, KOWADLO[1])), kier=(0, 0, 1), budynek=NAZWA,
                     nazwa="Kuźnia — kowal (E i model stawia swiat/kowal_proba)",
                     opis="stoisko = gdzie staje gracz przy E kowala; podpowiedz = zaczep E; punkt = stopy kowala "
                          "(przodem do kier, za kowadłem)")
