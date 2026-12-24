# -*- coding: utf-8 -*-
"""Kiedy co gra w każdym strzale. Czasy pochodzą z kodu animacji (`swiat/atak_*/zrodla/Atak/init.luau` i `Kot.luau`):
U1 kopnięcie, U2 gol, a kroki i skoki kotka są przeliczone z jego własnego czasu przez tabelę MAPA.

Wpis: (chwila w s, dźwięk, głośność w dB, opcje obróbki). Chwila to moment ataku dźwięku, a przy `koniec=True` jego koniec.
"""
import numpy as np

WZMOCNIENIE_DB = 3.0  # całość przed ogranicznikiem
CISZEJ = 0.18  # tyle zostaje z trwających dźwięków, gdy przychodzi wielkie uderzenie


POD_GLOSEM = 0.42  # tyle zostaje z reszty, gdy kotek wykrzykuje nazwę strzału


def w(t, nazwa, db=0.0, **opcje):
    return (t, nazwa, db, opcje)


def tablica(t0, cisza=0.0):
    """Ścięty ekran z oczami kotka i nazwą strzału; rozsypuje się w t0 + 2,25."""
    znaki = [w(t0 + 0.86 + 0.11 * i, "wstawka_znak", -5 + i + cisza, cieplo=0.9, gora=0.8, tempo=0.96 + 0.07 * i, pan=-0.35 + 0.23 * i)
             for i in range(4)]
    return [w(t0 + 0.04, "wstawka_wjazd", -5 + cisza, cieplo=0.7, gora=0.6),
            w(t0 + 0.66, "wstawka_oczy", -9 + cisza, od=0.17)] + znaki + [
            w(t0 + 1.47, "wstawka_nazwa", -8 + cisza),
            w(t0 + 2.25, "wstawka_kurtyna", -10 + cisza, wspak=True, koniec=True, wyjscie=0.01),
            w(t0 + 2.25, "wstawka_szklo", -7 + cisza)]


def kopniecie(t, db=0.0):
    return [w(t, "kopniecie", db, od=0.115, cieplo=1.0, gora=1.0, wejscie=0.004)]


def kroki(czasy, db=-13):
    return [w(t, "krok", db + (i % 2), tempo=0.95 + 0.1 * (i % 2), pan=-0.35) for i, t in enumerate(czasy)]


def odbicia(gol, opad, wys, db=-12):
    """Dwa niskie odbicia piłki po golu, z tych samych wzorów co animacja (g = 17, odbicie 0,42)."""
    t, v, out = gol + opad, 0.0, []
    y = wys - 0.90
    for i in range(3):
        lot = (v + np.sqrt(v * v + 2 * 17 * y)) / 17
        t += lot
        v, y = (17 * lot - v) * 0.42, 0.0
        out.append(w(t, "odbicie", db - 5 * i, tempo=1 + 0.06 * i, pan=0.35, cieplo=0.4))
    return out


def miau(t, db=-7):
    return w(t, "miau_b", db, od=0.55, do=1.62, dol=350, wejscie=0.01, wyjscie=0.15, pan=-0.2)


def mruczy(t, db=-7):
    return w(t, "mruk_b", db, od=1.56, do=2.85, dol=80, gora=1.0, wejscie=0.12, wyjscie=0.6, pan=-0.2)


def nazwa(t, od, do, zwarcie=1.0, db=3, plik="glos_strzelca_jp4", pan=0.0, wyjscie=0.08, **opcje):
    """Kotek wykrzykuje nazwę strzału, gdy stoi ekran z napisami; kończy przed kopnięciem."""
    return w(t, plik, db, od=od, do=do, zwarcie=zwarcie, sala=0.16, glos=True, dol=110, gora=0.35, wejscie=0.01, wyjscie=wyjscie, pan=pan, **opcje)


def mapa(pary):
    """czas kotka → czas strzału"""
    a = np.array(pary, float)
    return lambda *t: [float(np.interp(x, a[:, 1], a[:, 0])) for x in t]


# ------------------------------------------------------------------ Sonic Fracture
U1, U2 = 3.0, 4.15
SONIC = [nazwa(1.42, 0.08, 1.43)] + tablica(0.75) + kopniecie(U1) + odbicia(U2, 0.22, 4.2) + kroki([2.42, 2.74, 3.60, 3.74, 5.02, 5.66, 7.48, 7.88]) + [
    w(1.45, "sonic_ladowanie", -10, od=0.35, cieplo=0.8, wejscie=0.3),
    w(U1, "sonic_ladowanie_b", -5, slizg=(0.55, 1.75), koniec=True, wejscie=0.25, wyjscie=0.012, bez_ciszy=True),
    w(U1, "sonic_pekniecie", 1, cieplo=0.7, gora=0.5),
    w(U1 + 0.12, "sonic_przelot", -4, cieplo=0.5, pan=0.15),
    w(U1 + 0.40, "sonic_odlamki", -13, pan=-0.3),
    w(U2, "siatka", -4, od=0.30, pan=0.35),
    w(U2, "sonic_kopula", 1, cieplo=1.0, gora=0.6, pan=0.15),
    w(U2 + 0.02, "sonic_pekniecie", -7, tempo=0.8, cieplo=0.8, pan=0.2),
    w(U2 + 0.45, "sonic_odlamki", -14, tempo=0.88, pan=0.3),
    w(U2 + 0.85, "sonic_wyciszenie", -9, wejscie=0.05, wyjscie=0.6),
    miau(5.20),
    w(7.52, "pop", -7, pan=-0.3)]

# ------------------------------------------------------------------ Nine Lives
U1, LP, U2 = 3.6, 4.40, 5.1
kot = mapa([(0, 0), (2.0, 1.5), (2.7, 2.1), (3.6, 3.0), (4.05, 3.45), (5.1, 4.2), (5.9, 5.0), (8.2, 6.95), (9.6, 8.2), (9.8, 8.4)])
NINE = [nazwa(2.28, 3.68, 4.87)] + tablica(1.35) + kopniecie(U1) + odbicia(U2, 0.24, 3.9) + kroki(kot(2.42, 2.74, 3.60, 3.74, 5.02, 5.66, 7.48, 7.88)) + [
    w(0.30, "lapa_ogniki", -13, gora=2.0, cieplo=0.4, dol=70, wejscie=0.5, wyjscie=0.8),
    w(7.60, "lapa_ogniki", -14, gora=2.0, cieplo=0.4, dol=70, wejscie=0.7, wyjscie=1.2),
    w(U1, "lapa_wybuch", -1, cieplo=0.9, gora=1.2),
    w(U1 + 0.12, "lapa_kometa", -7, cieplo=0.5, pan=0.15),
    w(LP, "lapa_ryk_c", 2, od=0.42, do=1.55, wejscie=0.03, wyjscie=0.35, pan=0.2),
    w(U2, "lapa_uderzenie", 2, od=0.09, cieplo=1.0, gora=1.0, pan=0.25),
    w(U2, "siatka", -6, od=0.30, pan=0.35),
    w(U2 + 0.06, "lapa_wybuch", -5, tempo=0.8, cieplo=0.9, gora=1.2, pan=0.25),
    w(U2 + 0.45, "lapa_odcisk", -10, wejscie=0.1, wyjscie=0.4, pan=0.2),
    miau(kot(5.20)[0]),
    w(8.25, "lapa_powrot", -13, od=1.5, pan=-0.2),
    w(8.68, "pop", -7, pan=-0.3)]
# dziewięć żyć wpada w piłkę, każde trochę wyżej i głośniej; potem trzema grupami wracają do kotka
NINE += [w(1.72 + 0.075 * i + 0.86, "lapa_wpada", -14 + 0.8 * i, tempo=0.85 + 0.075 * i, gora=1.2, cieplo=0.5, pan=0.3 * (-1) ** i) for i in range(1, 10)]
NINE += [w(U2 + 2.05 + 0.075 * i, "lapa_wpada", -17, tempo=1.1 + 0.05 * i, gora=1.2, pan=0.3 - 0.07 * i) for i in (1, 4, 7)]

# ------------------------------------------------------------------ Inkborn Dragon
U1, U2, PIEC, STRZ, ZNIKA = 3.7, 5.7, 6.75, 7.44, 8.75
kot = mapa([(0, 0), (2.0, 1.4), (2.8, 2.1), (3.7, 3.0), (4.15, 3.45), (5.2, 4.2), (7.8, 6.8), (10.4, 9.4)])
TUSZ = [nazwa(2.00, 6.33, 7.68)] + tablica(1.45) + kopniecie(U1, -3) + odbicia(U2, 0.26, 3.9, -14) + kroki(kot(2.42, 2.74, 3.60, 3.74, 5.62, 8.58)) + [
    w(1.00, "tusz_kropla", -4, wyjscie=0.3),
    w(1.10, "tusz_papier", -14, dol=250, wejscie=0.3, wyjscie=0.5),
    w(2.35, "tusz_wstegi", -8, od=0.35, cieplo=0.3, wejscie=0.2, wyjscie=0.3),
    w(U1, "tusz_pedzel", 0, do=0.45, gora=0.4),
    w(U1 + 0.06, "tusz_lot", -8, tempo=1.25, cieplo=0.4, pan=0.1),
    w(U1 + 0.60, "tusz_ryk_c", -2, od=0.28, do=1.75, cieplo=0.2, wejscie=0.03, wyjscie=0.45, pan=0.15),
    w(U1 + 1.05, "tusz_lot", -7, cieplo=0.5, pan=0.2),
    w(U2, "tusz_chlust", 0, cieplo=0.3, gora=0.3, dol=60, pan=0.25),
    w(U2, "siatka", -7, od=0.30, pan=0.35),
    w(U2 + 0.02, "tusz_ryk", -16, tempo=0.85, dol=70, cieplo=0.8, pan=0.25),
    w(6.05, "tusz_kolory", -13, wejscie=0.15, wyjscie=0.6),
    w(PIEC, "tusz_pieczec", 0, cieplo=0.8, gora=0.4, pan=0.2),
    w(STRZ, "tusz_strzepniecie", -8, pan=-0.2),
    mruczy(STRZ + 0.40),
    w(ZNIKA, "tusz_wysycha", -17, dol=500, wejscie=0.1, wyjscie=0.4, pan=0.2),
    w(9.42, "tusz_kropla", -12, tempo=1.35, pan=-0.3),
    w(9.50, "pop", -8, pan=-0.3)]

# ------------------------------------------------------------------ Zero Hour
KLIK, U1, U15, U2, U3, KLIK2 = 1.30, 3.7, 4.12, 5.17, 5.27, 6.92
kot = mapa([(0, 0), (2.0, 1.4), (2.8, 2.1), (3.7, 3.0), (4.06, 3.03), (4.24, 3.20), (4.54, 3.50), (5.3, 4.2), (11.0, 9.9)])
CZAS = [nazwa(2.15, 8.78, 9.80, wyjscie=0.2)] + tablica(1.45) + kopniecie(U15) + odbicia(U2, 0.26, 3.9) + kroki(kot(2.42, 2.74, 3.60, 3.74, 7.86)) + [
    w(0.36, "czas_wieczko", -9, od=0.36, pan=-0.3),
    w(KLIK, "czas_stop", 0, cieplo=1.0, gora=0.6),
    w(3.40, "czas_zlanie", -8, pan=-0.2),
    w(U1, "kopniecie", -7, od=0.115, do=0.45, cieplo=0.8, tempo=0.9),
    w(U15, "czas_napiecie", -6, do=0.33, koniec=True, wyjscie=0.01),
    w(U15, "czas_dzwon", 1, cieplo=0.3, wyjscie=0.4),
    w(U15 + 0.02, "czas_pierscienie", -7, pan=0.15),
    w(U2, "siatka", -5, od=0.30, pan=0.35),
    w(U3, "czas_rozbicie", 2, cieplo=0.8, gora=0.5, pan=0.2),
    w(KLIK2, "czas_klik2", -4),
    # cofanie: to samo rozbicie tarczy puszczone wspak kończy się, gdy zegar jest z powrotem cały
    w(8.45, "czas_rozbicie", -4, wspak=True, od=0.0, do=1.5, koniec=True, wejscie=0.1, wyjscie=0.012, cieplo=0.6, pan=0.2),
    w(9.28, "czas_pierscienie", -11, wspak=True, od=0.0, koniec=True, wejscie=0.1, wyjscie=0.02, pan=-0.1),
    w(8.45, "czas_zlozenie", -5, do=0.40, pan=0.2),
    w(9.30, "krok", -9, pan=-0.3),
    w(9.85, "czas_zatrzask", -8, od=0.27, pan=-0.3),
    mruczy(10.15)]
# tyknięcia z kopnięciami złotych ech: każde trochę wyżej
CZAS += [w(t, "czas_tik", -5 + i, tempo=1.0 + 0.06 * i, pan=-0.15) for i, t in enumerate((1.95, 2.35, 2.75, 3.15))]
CZAS += [w(t, "czas_echo_b", -7 + i, tempo=0.92 + 0.08 * i, pan=-0.45 + 0.3 * i) for i, t in enumerate((1.95, 2.35, 2.75, 3.15))]
# zegar biegnie wstecz: tykanie przyspiesza i zwalnia
_t, _i = 7.35, 0
while _t < 9.2:
    CZAS.append(w(_t, "czas_tik", -15 + 3 * np.sin(np.pi * (_t - 7.35) / 1.85), tempo=1.5 + 0.25 * (_i % 2), pan=0.3 * (-1) ** _i))
    _t += 0.17 - 0.09 * np.sin(np.pi * (_t - 7.35) / 1.85)
    _i += 1

# strzał: (długość pętli, zdarzenia, wielkie uderzenia)
STRZALY = {"sonic": (8.4, SONIC, (3.0, 4.15)), "nine": (9.8, NINE, (3.6, 5.1)),
           "tusz": (10.4, TUSZ, (3.7, 5.7)), "czas": (11.0, CZAS, (4.12, 5.27))}
