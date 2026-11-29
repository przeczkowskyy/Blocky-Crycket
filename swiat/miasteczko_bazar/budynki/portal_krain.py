# -*- coding: utf-8 -*-
"""Portal do krain — po lewej ręce gracza stojącego na starcie (D-085: „portal do biomów, np. po lewej”).

29.11.2026 (sesja główna Karola i Pawła): portal „dużo większy… żeby był wyraz”, z cząsteczkami i animacją, a po E
„gracza tak wciąga, pożera”; ma nie być „under construction” (od 28.11 stał tu plac budowy z D-168). Teleport działa
jak dotąd (E → przejście przez chmury i wybór krainy, D-075).

Bryła (front +Z ku placowi, (0, 0, 0) = środek obrysu na ziemi): okrągły kamienny podest z trzema stopniami, dwa masywne
filary z kamiennych bloków ze świecącymi runami i kryształami w koronach, a między nimi WIELKI PIERŚCIEŃ z 20 kamiennych
ciosów (Ø ok. 23 st, środek 12,5 st nad podestem) z runami Neon w kolorze wiru i złotym zwornikiem. W pierścieniu wir:
świecący dysk Neon, biały pierścień, środek i oko, sześć złotych ramion spirali (klient bazaru obraca je i dokłada
cząsteczki — swiat/miasteczko_bazar_gra/zrodla/KlientBazaru.client.luau), a wokół pierścienia lewitujące odłamki skał
z kryształami. Przed portalem trzy żetony krain na słupkach (drzewko = Las, kryształ, płomień — zapowiedź dalszych
biomów z D-061). Kolizję mają podest (stopnie), filary i dolne ciosy pierścienia; wir, odłamki i runy są bez kolizji.
E przed portalem → wciągnięcie w wir (animacja klienta) → przejście przez chmury.
"""
import math
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.miasteczko_bazar import styl, wspolne  # noqa: E402

NAZWA = "PortalKrain"
OBRYS = (34, 16)
WYSOKOSC = 32
BUDZET = 260
KOD, WIR = "dach_brama", "neon_slime"
KAMIEN, KAMIEN_C, KAMIEN_J = "B4AEBE", "8E889C", "CFC8D6"
R_PIERSCIENIA = 10.6          # promień środka ciosów pierścienia
Y_WIRU = 13.0                 # środek wiru nad ziemią
Z_WIRU = -1.2                 # płaszczyzna wiru (oś Z modułu)
R_WIRU = 8.8                  # promień świecącego dysku


def _stopnie(s):
    """Okrągły podest z trzech stopni (walce z kolizją, każdy 0,35 st wyżej) i krąg run na górnym stopniu."""
    for i, (r, y) in enumerate(((12.0, 0.175), (10.5, 0.525), (9.0, 0.875))):
        s.walec("Stopień", (0, y, -1.0), r, 0.35, KAMIEN_C if i % 2 == 0 else KAMIEN, "Cobblestone", os="y")
    with s.cechy(kolizja=False, cien=False):
        s.walec("Krąg run podestu", (0, 1.08, -1.0), 7.6, 0.06, "tusz", os="y")
        s.walec("Krąg run podestu", (0, 1.1, -1.0), 7.1, 0.06, WIR, "Neon", os="y")
        s.walec("Krąg run podestu", (0, 1.12, -1.0), 6.6, 0.06, KAMIEN_C, "Cobblestone", os="y")


def _filar(s, x):
    """Masywny filar z kamiennych bloków (kolizja), z runami Neon i kryształem w koronie."""
    with s.uklad(pos=(x, 1.05, Z_WIRU)):
        for i, (w, h, y) in enumerate(((5.2, 3.0, 1.5), (4.4, 6.0, 6.0), (4.8, 1.2, 9.6), (4.0, 7.0, 13.7), (5.0, 1.4, 17.9))):
            s.blok("Filar", (0, y, 0), (w, h, w), KAMIEN if i % 2 else KAMIEN_C)
        with s.cechy(kolizja=False):
            for y in (5.0, 7.4, 12.2, 15.2):
                for zn in (1, -1):
                    with s.cechy(cien=False):
                        s.blok("Runa", (0, y, zn * 2.23), (1.0, 1.6, 0.12), WIR, "Neon", rot=(0, 0, 12 if y % 2 else -12))
            s.blok("Filar czapa", (0, 18.85, 0), (5.4, 0.5, 5.4), "tusz")
            with s.cechy(cien=False):
                s.ostroslup("Kryształ korony", (0, 19.1, 0), 1.5, 1.5, 4.2, WIR, "Neon")
                s.ostroslup("Kryształ korony", (1.2, 19.1, 0.8), 0.7, 0.7, 2.4, "neon_magia", "Neon")
                s.ostroslup("Kryształ korony", (-1.1, 19.1, -0.9), 0.6, 0.6, 2.0, "neon_magia", "Neon")


def _pierscien(s):
    """Pierścień z 20 ciosów wokół wiru (płaszczyzna XY), runy na co drugim ciosie, złoty zwornik na szczycie."""
    n = 20
    dl = 2 * (R_PIERSCIENIA + 1.6) * math.tan(math.pi / n) + 0.25
    with s.uklad(pos=(0, Y_WIRU, Z_WIRU)):
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = R_PIERSCIENIA * math.sin(a), R_PIERSCIENIA * math.cos(a)
            dolny = y < -R_PIERSCIENIA * 0.55
            with s.cechy(kolizja=dolny):
                s.blok("Cios pierścienia", (x, y, 0), (dl, 3.2, 3.0), KAMIEN if k % 2 else KAMIEN_J,
                       rot=(0, 0, -math.degrees(a)))
            with s.cechy(kolizja=False):
                s.blok("Cios rant", (x * 1.0, y * 1.0, 1.55), (dl - 0.3, 3.3, 0.2), "tusz", rot=(0, 0, -math.degrees(a)))
                if k % 2 == 0:
                    with s.cechy(cien=False):
                        s.blok("Runa", (x, y, 1.7), (0.9, 1.4, 0.12), WIR, "Neon", rot=(0, 0, -math.degrees(a) + 15))
        with s.cechy(kolizja=False):
            with s.uklad(pos=(0, R_PIERSCIENIA + 1.6, 0.4)):
                s.blok("Zwornik", (0, 0, 0), (3.6, 4.2, 3.6), "zloto", rot=(0, 0, 45))
                s.blok("Zwornik obrys", (0, 0, -0.2), (4.2, 4.8, 3.2), "tusz", rot=(0, 0, 45))
                with s.cechy(cien=False):
                    s.kula("Zwornik oko", (0, 0, 1.9), 1.8, WIR, "Neon")


def _wir(s):
    """Świecący wir: podkład tuszem, dysk Neon, biały pierścień, środek, oko i sześć złotych ramion spirali. Bez kolizji
    (klient obraca ramiona i dokłada cząsteczki; dysk lekko przezroczysty, żeby kamera i gracz widzieli głębię)."""
    with s.uklad(pos=(0, Y_WIRU, Z_WIRU)), s.cechy(kolizja=False):
        s.walec("Wir podkład", (0, 0, -0.45), R_WIRU + 0.5, 0.3, "tusz", os="z")
        with s.cechy(cien=False):
            s.walec("Wir", (0, 0, 0), R_WIRU, 0.4, WIR, "Neon", os="z")
            s.walec("Wir pierścień", (0, 0, 0.25), R_WIRU * 0.72, 0.15, "biel", os="z", alfa=0.2)
            s.walec("Wir głębia", (0, 0, 0.3), R_WIRU * 0.62, 0.15, "1C7E8A", os="z")
            s.walec("Wir środek", (0, 0, 0.35), R_WIRU * 0.42, 0.15, WIR, "Neon", os="z")
            s.walec("Wir oko", (0, 0, 0.45), R_WIRU * 0.16, 0.15, "biel", "Neon", os="z")
            for i in range(6):
                a = math.radians(20 + 60 * i)
                r = R_WIRU * 0.56
                s.blok("Wir ramię", (r * math.cos(a), r * math.sin(a), 0.42), (R_WIRU * 0.55, 0.55, 0.15), "zloto",
                       rot=(0, 0, math.degrees(a) + 62))


def _odlamki(s):
    """Lewitujące odłamki skał z kryształami wokół pierścienia (bez kolizji; klient je kołysze)."""
    for i, (a, r, w, z) in enumerate(((35, 14.6, 2.2, 0.6), (110, 15.2, 1.6, -0.4), (160, 14.0, 2.6, 0.2),
                                      (215, 14.8, 1.8, 0.8), (290, 15.0, 2.0, -0.6), (330, 14.2, 1.4, 0.4))):
        x, y = r * math.sin(math.radians(a)), r * math.cos(math.radians(a))
        if Y_WIRU + y < 4.0:
            continue
        with s.uklad(pos=(x, Y_WIRU + y, Z_WIRU + z), obrot=(i * 17, i * 41, i * 23)), s.cechy(kolizja=False):
            s.blok("Odłamek", (0, 0, 0), (w, w * 0.8, w * 0.9), KAMIEN_C)
            s.blok("Odłamek", (w * 0.25, w * 0.3, 0.1), (w * 0.7, w * 0.6, w * 0.7), KAMIEN)
            with s.cechy(cien=False):
                s.ostroslup("Kryształ odłamka", (0, w * 0.4, 0), w * 0.22, w * 0.22, w * 0.9, WIR if i % 2 else "neon_magia", "Neon")


def _zetony(s):
    """Trzy żetony krain przed portalem na kamiennych słupkach po bokach podestu (drzewko, kryształ, płomień)."""
    for x, rodzaj in ((-11.5, "las"), (11.5, "plomien")):
        with s.uklad(pos=(x, 0, 6.6)):
            s.blok("Słupek żetonu", (0, 1.6, 0), (1.6, 3.2, 1.6), KAMIEN_C)
            with s.cechy(kolizja=False):
                s.blok("Słupek czapa", (0, 3.35, 0), (2.0, 0.3, 2.0), "tusz")
                if rodzaj == "las":
                    s.blok("Żeton drzewko pień", (0, 4.0, 0), (0.5, 1.0, 0.5), "drewno")
                    s.blok("Żeton drzewko", (0, 5.0, 0), (1.8, 1.8, 1.8), "lisc", rot=(0, 30, 12))
                else:
                    with s.cechy(cien=False):
                        s.blok("Żeton płomień", (0, 4.6, 0), (1.4, 1.8, 1.4), "neon_ogien", "Neon", rot=(0, 45, 0))
    with s.uklad(pos=(0, Y_WIRU + R_PIERSCIENIA + 5.2, Z_WIRU)), s.cechy(kolizja=False, cien=False):
        s.ostroslup("Żeton kryształ", (0, 0, 0), 0.9, 0.9, 3.0, "dach_sklep", "Neon")


def buduj(s, rnd):
    _stopnie(s)
    for x in (-(R_PIERSCIENIA + 3.4), R_PIERSCIENIA + 3.4):
        _filar(s, x)
    _pierscien(s)
    _wir(s)
    _odlamki(s)
    _zetony(s)
    # latarnie przy wejściu na podest
    for x in (-8.6, 8.6):
        styl.latarnia(s, (x, 0, 10.4), ry=180 if x < 0 else 0)
    wspolne.punkt_e(s, NAZWA, "portal_krain", (0, 7.5), (0, 4.8, 2.0), typ="portal", nazwa="Portal do krain",
                    cel="wciągnięcie w wir → przejście przez chmury → wybór krainy (D-075)",
                    kier=(0, 0, 1))
    wspolne.znacznik(s, "portal_srodek", "portal_krain_wir", (0, Y_WIRU, Z_WIRU), kier=(0, 0, 1), promien=R_WIRU,
                     opis="środek wiru (płaszczyzna dysku, normalna ku placowi) — klient bazaru obraca tu ramiona, dokłada "
                          "cząsteczki i wciąga gracza po E")
