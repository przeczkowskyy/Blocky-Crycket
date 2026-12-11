# -*- coding: utf-8 -*-
"""Kuźnia kowala w miejscu dawnej zbrojowni (rozmowa Karola i Pawła z przewodnikiem 2.12.2026: „kuźnia ma stanąć
dokładnie tam, gdzie był sklep z bronią (sklepu już nie ma)” — sklep z bronią zastąpiła kuźnia, D-214).

Rząd północny, między sklepem maga a Bramą Leśną, w obrysie i bryle dawnej zbrojowni (20 × 20 st, ta sama skorupa:
kamienny parter z otworem 13 × 12,6 st, dwa piętra z muru pruskiego, ciemny dach z ceglanym kominem), więc rząd
i uliczka się nie zmieniają. Zbrojmistrz, lada i jego punkt E zniknęły. W środku kuźnia: kamienna podłoga, a na niej
od 11.12.2026 rekwizyty ze scenki kuźni Pawła w stylu Candy Sky (wnetrza_candy.py, swiat/kucie_candy): piec z łukiem,
ogniem (części „Żar”) i kominem do stropu z tyłu po prawej, warsztat z deską narzędzi z tyłu po lewej, miecze pod
tylną ścianą, wiadro z węglem, beczka z wodą, skrzynia z rudą; na środku kowadło Pawła na pniu z rozżarzoną sztabą
(„Sztaba”) — za nim stoi kowal przodem do wejścia; manekin w napierśniku (kuźnia wykuwa też zbroje). Na zewnątrz:
szyld z młotem na wysięgniku przy lewym filarze (deska „Szyld” — napis „BLACKSMITH” dokłada pakiet kowala), wielki młot
wbity w połać dachu i romb z młotem na piętrze.

Kowal (model, klip „kucie” i punkt E stawia pakiet swiat/kowal_proba, kontener KowalProba) stoi za kowadłem:
KOWAL i KOWADLO mają ten sam układ co kuźnia z 30.11 (kowadło 2,5 st przed kowalem, 0,25 w lewo, blat 2,6 st nad
podłogą — kowadło Pawła ma u niego blat 2,5, tu podniesiony do 2,6), więc młot z klipu trafia w blat (test 4b w swiat/kowal_proba/testy/test_kowala.py). Ustawienia pakietu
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
from swiat.miasteczko_bazar import styl, wnetrza_candy, wspolne  # noqa: E402
from swiat.miasteczko_bazar.wspolne import Y_PODLOGI  # noqa: E402

NAZWA = "Kuznia"
OBRYS = (20, 20)
WYSOKOSC = 36
BUDZET = 600                  # 11.12.2026: rekwizyty scenki kuźni Pawła (wnetrza_candy) — ok. 580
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
STAL, STAL_C = "AEB8C6", "566070"
KAMIEN_C = styl.KAMIEN_C


def buduj(s, rnd):
    wspolne.skorupa(s, rnd, OBRYS[0], OBRYS[1], SCIANA, DACH, H0=14.0, otwor=13.0, otwor_x=0.5, H_otw=12.6, hp=6.0,
                    posadzka=("A69584", "Slate"), nawis=(2.0, 0.5, 0.8, 1.2), rz_p=-5.0, ry_p=5.0, dach_h=8.5,
                    rz_d=9.0, okap=2.8, podzial=0.58, markiza=(DACH, "biel"), okna_pietra=("okragle",), komin=-1,
                    duet="rycerz", na_pietrze=_romb_z_mlotem, na_dachu=_mlot_i_dym)
    _podloga(s)
    # 11.12.2026: rekwizyty ze scenki kuźni Pawła (swiat/kucie_candy) — piec, kowadło, warsztat, narzędzia, miecze,
    # wiadro, beczka, skrzynia z rudą (Paweł: „wystrój ze scenek […] wstaw do budynków […] żeby przetrwało przebudowy”)
    wnetrza_candy.kuznia(s, PODLOGA, KOWADLO)
    _sztaba(s)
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


def _sztaba(s):
    """Rozżarzona sztaba na blacie kowadła (kowadło stawia wnetrza_candy) — zaczep iskier pakietu kowala i ScenkaKowala
    (MiasteczkoBazar/Kuznia/Kowadlo/Sztaba); wierzch 2,81 nad podłogą = trafienie młota z klipu „kucie”."""
    ax, az = KOWADLO
    with s.grupa("Kuznia/Kowadlo"), s.cechy(kolizja=False, cien=False):
        s.blok("Sztaba", (ax - 0.05, PODLOGA + 2.72, az - 0.05), (2.0, 0.18, 0.3), "neon_ogien", "Neon", rot=(0, 4, 0))


def _wyposazenie(s):
    """Manekin w napierśniku przy lewej ścianie (kuźnia wykuwa też zbroje; ScenkaKowala chowa go na czas scenki)
    i lampa pod stropem."""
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

