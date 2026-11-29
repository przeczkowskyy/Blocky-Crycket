# -*- coding: utf-8 -*-
"""Brama Leśna w stylu low poly (D-168 / D-170, 28.11.2026) — wschodni koniec bazaru, punkt połączenia z pasem Lasu
(D-075: miasteczko jest pierwszym blokiem pasa, zaraz za nim zaczyna się Las).

Wygląd: dwa kamienne filary na cokołach (kamień z tekstury sali wyboru klasy, ciemne kanty), gruba belka-nadproże
z żołędziem, dach z dachówką z okapem i szczytami jak w domach miasteczka, latarnie, kamienny próg. Wrota to dwa
OSOBNE skrzydła — modele „WrotaLewe” i „WrotaPrawa” w grupie BramaLesna (oba z częścią „Wrota” jako głównym skrzydłem
na zawiasie przy filarze): klient (swiat/brama_klodka) obraca je u siebie przy otwarciu bramy, więc każdy gracz widzi
swój stan bramy. Za wrotami zaczyna się ścieżka z płyt bruku i krzaki (widać ją po otwarciu).

Tego, co robi E, ten moduł nie zmienia: punkt E „Brama Leśna — do Lasu” (typ „las”, teleport przez uchwyt pasa Lasu)
stoi tam, gdzie stał (przed wrotami, 4,6 st nad ziemią); zamek z kłódką i łańcuchami dokłada klient, osobno dla
każdego gracza. Przejście pieszo do Lasu (D-170, 29.11.2026): za wrotami niewidzialna ściana miasteczka ma przerwę,
a korytarz przez ścianę zamykającą Lasu prowadzi do bramy Pniaków (generuj.niewidzialne, swiat/las_pas/kulisy.py).
Gracza z zamkniętą bramą zatrzymują wrota (z kolizją); otwiera je klient tylko u tego, kto otworzył kłódkę.
"""
import math
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.miasteczko_bazar import styl, wspolne  # noqa: E402

NAZWA = "BramaLesna"
OBRYS = (26, 14)
WYSOKOSC = 22
BUDZET = 190

X_ZAWIASU = 7.5            # wnętrze filaru (połowa światła bramy)
SZER_SKRZYDLA = 7.3
WYS_SKRZYDLA = 12.4
TUSZ = styl.TUSZ


def _filar(s, sx):
    x = sx * (X_ZAWIASU + 2.1)
    with s.uklad(pos=(x, 0, 0)):
        with s.cechy(kolizja=True):
            s.blok("Cokół kamienny filar podstawa", (0, 1.3, 0), (5.4, 2.6, 5.4), styl.KAMIEN_C)
            s.blok("Cokół kamienny filar", (0, 8.7, 0), (4.2, 12.2, 4.2), styl.KAMIEN)
        with s.cechy(kolizja=False):
            s.blok("Gzyms cokołu", (0, 15.2, 0), (5.2, 0.8, 5.2), styl.KAMIEN_C)
            s.blok("Gzyms cokołu", (0, 2.75, 0), (5.7, 0.3, 5.7), styl.KAMIEN_C)
            for kx in (-1, 1):                                   # ciemne kanty frontu filaru (kontur z geometrii)
                s.blok("Kontur tusz", (kx * 2.15, 8.7, 2.15), (0.28, 12.2, 0.28), TUSZ)
            s.blok("Kontur tusz", (0, 14.85, 2.15), (4.2, 0.28, 0.28), TUSZ)


def _skrzydlo(s, sx):
    """Skrzydło wrót na zawiasie przy filarze (sx = −1 lewe, +1 prawe). Jedna część „Wrota” z kolizją + okucia."""
    nazwa = "WrotaLewe" if sx < 0 else "WrotaPrawa"
    cx = sx * (X_ZAWIASU - SZER_SKRZYDLA / 2.0)
    cy = 0.3 + WYS_SKRZYDLA / 2.0
    with s.grupa(NAZWA + "/" + nazwa):
        s.blok("Wrota", (cx, cy, 0), (SZER_SKRZYDLA, WYS_SKRZYDLA, 0.8), "drewno", "WoodPlanks")
        with s.cechy(kolizja=False):
            for y in (3.2, 9.6):
                s.blok("Wrota okucie", (cx, y, 0.55), (SZER_SKRZYDLA - 0.3, 0.7, 0.3), "metal_ciemny")
            for ex in (-1, 1):                                    # ciemne listwy na brzegach (ramka skrzydła)
                s.blok("Wrota listwa", (cx + ex * (SZER_SKRZYDLA / 2.0 - 0.3), cy, 0.5), (0.6, WYS_SKRZYDLA, 0.2), "drewno_ciemne")
            s.belka("Wrota listwa", (cx - sx * 2.9, 3.6, 0.85), (cx + sx * 2.9, 9.2, 0.85), 0.5, "drewno_ciemne", "WoodPlanks")
            s.blok("Kontur tusz", (cx, 12.6, 0.45), (SZER_SKRZYDLA, 0.28, 0.2), TUSZ)
            s.blok("Wrota okucie", (sx * (X_ZAWIASU - 0.5), 6.4, 0.6), (0.9, 1.2, 0.3), "metal_ciemny")       # zawias
            s.walec("Kołatka", (cx - sx * (SZER_SKRZYDLA / 2.0 - 1.5), 6.0, 0.75), 0.55, 0.25, "zloto", os="z")


def buduj(s, rnd):
    # --- filary i belka z dachem (pierwsze części należą do grupy BramaLesna, żeby skrzydła były jej podmodelami)
    for sx in (-1, 1):
        _filar(s, sx)
    with s.cechy(kolizja=False):
        s.blok("Cokół kamienny próg", (0, 0.15, 0), (2 * X_ZAWIASU + 0.4, 0.3, 4.2), styl.KAMIEN_C)
        s.blok("Szachulec belka", (0, 14.0, 0), (2 * X_ZAWIASU + 0.6, 2.2, 3.6), styl.DREWNO_CIEMNE)
        s.blok("Kontur tusz", (0, 12.8, 1.85), (2 * X_ZAWIASU, 0.26, 0.26), TUSZ)
        for sx in (-1, 1):
            s.belka("Szachulec zastrzał", (sx * (X_ZAWIASU - 0.2), 11.0, 1.2), (sx * (X_ZAWIASU - 3.2), 12.9, 1.2), 0.8,
                    styl.DREWNO_CIEMNE, "SmoothPlastic")
        # żołądź na belce nad wrotami (znak Lasu)
        s.blok("Kontur tusz", (0, 14.0, 1.8), (2.5, 2.6, 0.3), TUSZ)
        s.blok("Żołądź", (0, 13.6, 2.0), (1.7, 1.7, 0.4), "D9A441")
        s.blok("Żołądź czapka", (0, 14.75, 2.0), (2.1, 0.8, 0.5), "6B4630")
        s.blok("Żołądź ogonek", (0, 15.3, 2.0), (0.35, 0.5, 0.4), "6B4630")
        with s.uklad(pos=(0, 15.6, 0)):
            styl.dach(s, 2 * (X_ZAWIASU + 4.2) + 0.4, 5.6, 3.6, "C8503A", okap=1.2, okap_bok=1.0, grub=1.0)
    for sx in (-1, 1):
        styl.latarnia(s, (sx * 15.0, 0, 2.6), ry=0.0)
    # --- skrzydła wrót (osobne modele — klient obraca je na zawiasach)
    for sx in (-1, 1):
        _skrzydlo(s, sx)
    # --- ścieżka za bramą (z = −1…−7, w świecie na wschód do niewidzialnej ściany) i krzaki przy niej
    with s.cechy(kolizja=False, cien=False):
        for z, dl, x in ((-2.3, 2.7, 0.0), (-4.7, 2.6, 0.9), (-6.1, 1.7, 1.6)):
            s.blok("Bruk", (x, 0.08, z), (5.4, 0.16, dl), styl.KAMIEN_C if x else "C9A66A", rot=(0, 4 * x, 0))
    with s.cechy(kolizja=False):
        for x, z, d in ((-5.2, -4.4, 3.0), (6.0, -5.6, 2.8)):
            s.kula("Krzak", (x, d * 0.35, z), d, "lisc_ciemny")
    # --- punkt E jak dotąd (teleport do Lasu; po stronie gry: swiat/miasteczko_bazar_gra)
    wspolne.punkt_e(s, NAZWA, "brama_lesna", (0, 6.0), (0, 4.6, 1.2), typ="las", nazwa="Brama Leśna — do Lasu",
                    cel="pas Lasu: Polana Przybycia (swiat/las_pas, punkt przybycia u 14)", kier=(0, 0, 1))
