# -*- coding: utf-8 -*-
"""Portal do krain — po lewej ręce gracza stojącego na starcie (D-085: „portal do biomów, np. po lewej”).

Dwa krzywe kamienne filary pochylone ku sobie, krzywe nadproże z dwuspadowym daszkiem w kolorze „brama” (paleta:
dach_brama — kod wyjścia do krain z dzisiejszej bramy miejskiej), złoty zwornik i trzy żetony krain na daszku
(drzewko = Las, kryształ, płomień — zapowiedź dalszych biomów z D-061). Między filarami wir: świecący dysk Neon
z białym pierścieniem i złotymi ramionami. Przed portalem dwa stopnie i drogowskaz z trzema strzałkami bez napisów.
E przed portalem → przejście przez chmury i wybór krainy (D-075; dziś Las — Polana Przybycia).
"""
import math
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.krzywe_miasteczko.paleta import cien  # noqa: E402
from swiat.miasteczko_bazar import budowa, styl, wspolne  # noqa: E402

NAZWA = "PortalKrain"
OBRYS = (22, 12)
WYSOKOSC = 26
BUDZET = 170
KOD, WIR = "dach_brama", "neon_slime"
KAMIEN = "kamien_cieply"


def buduj(s, rnd):
    # 28.11.2026 (D-168, lista Pawła): portal „w budowie” w stylu low poly — niedokończone kamienne filary, tymczasowe
    # nadproże z belek z daszkiem w kolorze kodu, rusztowanie, deski, taśma i tabliczka z młotkiem. Wir, punkt E
    # i znacznik środka wiru bez zmian (E → przejście przez chmury działa jak dotąd).
    s.blok("Stopień", (0, 0.25, 0.5), (20.0, 0.5, 11.0), styl.KAMIEN_C, "Cobblestone")
    s.blok("Stopień", (0, 0.75, -0.8), (16.0, 0.5, 7.6), styl.KAMIEN)
    with s.uklad(pos=(0, 1.0, 0)):
        budowa.filar(s, -7.2, -0.8, 4.4, 14.6)
        budowa.filar(s, 7.2, -0.8, 4.4, 10.0)
    with s.cechy(kolizja=False):
        s.blok("Szachulec słup", (7.6, 14.0, -0.8), (0.9, 5.4, 0.9), styl.DREWNO_CIEMNE)
        s.blok("Szachulec słup", (-7.0, 16.9, -0.8), (0.9, 0.6, 0.9), styl.DREWNO_CIEMNE)
        s.blok("Szachulec oczep", (0.2, 17.4, -0.8), (19.4, 1.2, 1.6), styl.DREWNO_CIEMNE)
        s.klin("Daszek", (0.2, 19.0, 0.4), (20.4, 2.0, 2.4), KOD, rot=(0, 180, 0))
        s.klin("Daszek", (0.2, 19.0, -2.0), (20.4, 2.0, 2.4), KOD)
        s.blok("Wiatrownica", (0.2, 20.1, -0.8), (20.8, 0.5, 0.9), styl.ciemniej(s, KOD, 0.6))
        s.blok("Żeton drzewko pień", (-6.0, 20.9, -0.8), (0.6, 1.2, 0.6), "drewno")
        s.blok("Żeton drzewko", (-6.0, 22.2, -0.8), (2.0, 2.0, 2.0), "lisc", rot=(0, 30, 12))
        s.ostroslup("Żeton kryształ", (0.0, 20.4, -0.8), 0.9, 0.9, 3.0, "dach_sklep")
        with s.cechy(cien=False):
            s.blok("Żeton płomień", (6.0, 21.3, -0.8), (1.5, 1.8, 1.5), "neon_ogien", "Neon", rot=(0, 45, 0))
    styl.rusztowanie(s, 5.0, 12.5, pos=(7.2, 1.0, 1.6), poziomy=3)
    styl.sterta_desek(s, (-8.6, 0.5, -4.6), ry=8)
    styl.tasma(s, (-10.0, 5.6), (-2.4, 6.0), zn=0)
    styl.tasma(s, (2.4, 6.0), (10.0, 5.6), zn=1)
    styl.tabliczka_budowy(s, (-9.0, 0.5, 4.2), ry=16)
    with s.uklad(pos=(0, 8.6, -0.8)), s.cechy(kolizja=False):
        s.walec("Wir podkład", (0, 0, -0.35), 6.1, 0.3, "tusz", os="z")
        with s.cechy(cien=False):
            s.walec("Wir", (0, 0, 0), 5.6, 0.4, WIR, "Neon", os="z")
            s.walec("Wir pierścień", (0, 0, 0.25), 3.9, 0.15, "biel", os="z")
            s.walec("Wir środek", (0, 0, 0.35), 2.4, 0.15, WIR, "Neon", os="z")
            s.walec("Wir oko", (0, 0, 0.45), 0.9, 0.15, "biel", os="z")
            for i in range(4):
                a = math.radians(30 + 90 * i)
                s.blok("Wir ramię", (3.2 * math.cos(a), 3.2 * math.sin(a), 0.4), (2.6, 0.5, 0.15), "zloto",
                       rot=(0, 0, math.degrees(a) + 65))
    # drogowskaz z trzema strzałkami (bez liter) po prawej przed portalem
    wspolne.punkt_e(s, NAZWA, "portal_krain", (0, 7.5), (0, 4.8, 2.0), typ="portal", nazwa="Portal do krain",
                    cel="przejście przez chmury → wybór krainy (D-075); dziś: Las — Polana Przybycia",
                    kier=(0, 0, 1))
    wspolne.znacznik(s, "portal_srodek", "portal_krain_wir", (0, 8.6, -0.8), kier=(0, 0, 1), promien=5.6,
                     opis="środek wiru (strefa wejścia, jeśli portal ma działać przez dotyk)")
