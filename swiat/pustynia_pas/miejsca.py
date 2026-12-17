# -*- coding: utf-8 -*-
"""Miejsca Pustyni: Oaza Przybycia (kafle przybycia, Kamień Powrotu, stanowisko jajka, staw, pasiasty namiot, karawana),
punkty orientacyjne (Balon Karawany, Iglica Soli, Kaktus-Olbrzym, Kapliczka Sfinksa, Posągi Kotów, Wielka Klepsydra),
przejścia (Skalny Łuk, Schody Świątyni, Brama Kotów, łódka na Kanale), Krąg Klepsydry (arena Strażnika), przegródki
kojców, domy potworów, rekwizyty przegród, przedbramie, Brama do Gór i zapowiedź Gór.

STYL (STYL_CANDY.md): wszystko od razu w Candy Sky — kule i walce, czyste pastele `pu_*`, paski jak cukierki, żadnych
ciemnych obwódek; jarzy się tylko to, co ma prowadzić wzrok (romby przybycia, oczy posągów, kryształy, lampiony).
Potworów nie ma w częściach — ich miejsca (węzły pętli, domy) są w znaczniki.json.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biom_las.lokacje import wspolne  # noqa: E402
from swiat.las_pas.zasady import postaw  # noqa: E402
from swiat.pustynia_pas import rosliny, struktury  # noqa: E402
from swiat.pustynia_pas.kontekst import D, ton  # noqa: E402
from swiat.pustynia_pas.teren import Y_BRZEG, Y_POLANKA, Y_WODA, krazek, y_gruntu  # noqa: E402

FLAGI = ("pu_rozowy", "pu_zolty", "pu_lila", "pu_biel", "pu_koral", "pu_turkus_jasny")
PIASKOWIEC = ("pu_ochra_jasna", "pu_kafel_krem", "pu_herbatnik_jasny")


# =========================================================================== małe budulce
def slupek_pasiasty(s, pos, wys=4.0, r=0.35, kolory=("pu_czerwien", "pu_biel"), galka="pu_zloto"):
    """Słupek w paski jak cukrowa laska: segmenty walca na przemian w dwóch kolorach i kulka na szczycie. Kolizję ma
    dolny segment. n + 1 części."""
    x, y, z = pos
    n = max(2, int(round(wys / 1.1)))
    h = wys / n
    for i in range(n):
        with s.cechy(kolizja=(i == 0)):
            s.walec("Słupek pasiasty", (x, y + h * (i + 0.5), z), r, h + 0.02, kolory[i % 2], os="y")
    with s.cechy(kolizja=False, cien=False):
        s.kula("Słupek gałka", (x, y + wys + r * 0.8, z), r * 2.6, galka)
    return wys + r * 2.1


def proporczyki(s, rnd, p1, p2, n=6, zwis=0.8):
    """Sznur proporczyków między dwoma punktami: sznur z dwóch odcinków (zwis pośrodku) i n rombów w kolorach flag
    jasnego lasu. Bez kolizji i cienia. n + 2 części."""
    mid = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0 - zwis, (p1[2] + p2[2]) / 2.0)
    ry = math.degrees(math.atan2(p2[0] - p1[0], p2[2] - p1[2]))
    i0 = rnd.randint(0, len(FLAGI) - 1)
    with s.cechy(kolizja=False, cien=False):
        s.belka("Sznur", p1, mid, 0.12, "pu_karmel", "SmoothPlastic")
        s.belka("Sznur", mid, p2, 0.12, "pu_karmel", "SmoothPlastic")
        for i in range(n):
            t = (i + 0.5) / n
            a, b, tt = (p1, mid, t * 2.0) if t < 0.5 else (mid, p2, (t - 0.5) * 2.0)
            p = [a[j] + (b[j] - a[j]) * tt for j in range(3)]
            s.blok("Proporczyk", (p[0], p[1] - 0.5, p[2]), (0.08, 0.75, 0.75), FLAGI[(i0 + i) % len(FLAGI)], rot=(45, ry, 0))


def lampion(s, pos, wys=4.5):
    """Lampion karawany: karmelowy słupek, jarząca się kula i czerwony daszek. 3 części."""
    x, y, z = pos
    with s.cechy(kolizja=True):
        s.walec("Lampion słupek", (x, y + wys / 2.0, z), 0.22, wys, "pu_karmel", os="y")
    with s.cechy(kolizja=False, cien=False):
        s.kula("Lampion", (x, y + wys + 0.45, z), 1.1, "neon_okno", "Neon")
        s.walec("Lampion daszek", (x, y + wys + 1.05, z), 0.7, 0.2, "pu_czerwien", os="y")
    return wys + 1.2


def skrzynka(s, rnd, pos, k=1.0, ry=0.0, owoce=("pu_rozowy", "pomarancz", "pu_zolty", "pu_mieta")):
    """Skrzynka z owocami: karmelowa skrzynka z listwą i trzy kule owoców. 5 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        with s.cechy(kolizja=True):
            s.blok("Skrzynka", (0, 0.6 * k, 0), (2.2 * k, 1.2 * k, 1.8 * k), "pu_karmel_jasny")
        with s.cechy(kolizja=False):
            s.blok("Skrzynka listwa", (0, 0.6 * k, 0), (2.3 * k, 0.26 * k, 1.9 * k), "pu_karmel")
            with s.cechy(cien=False):
                for i in range(3):
                    s.kula("Owoc", ((-0.6 + 0.6 * i) * k, 1.35 * k, rnd.uniform(-0.3, 0.3) * k), 0.8 * k, rnd.choice(owoce))
    return 1.8 * k


def murek(s, rnd, u, v0, v1, zn, wys=1.0, K=None):
    """Niski murek z „herbatników” wzdłuż v (od |v| = v0 do v1 po stronie zn): bloki na przemian w dwóch odcieniach,
    co drugi z kremowym lukrem. Bez kolizji (to ozdoba granicy kojca, ≤ 1,3). Zwraca liczbę bloków."""
    v, k = v0, 0
    while v < v1 - 0.8:
        dl = min(rnd.uniform(2.4, 3.2), v1 - v)
        vc = zn * (v + dl / 2.0)
        if K is None or K.wolne(u, vc, 1.2):
            with s.cechy(kolizja=False):
                s.blok("Murek", (u + rnd.uniform(-0.2, 0.2), wys / 2.0, vc), (1.3, wys, dl - 0.15),
                       "pu_herbatnik" if k % 2 else "pu_herbatnik_jasny", rot=(0, rnd.uniform(-4, 4), 0))
                if k % 2 == 0:
                    with s.cechy(cien=False):
                        s.blok("Murek lukier", (u, wys + 0.06, vc), (1.45, 0.14, dl * 0.8), "pu_smietana")
        v += dl
        k += 1
    return k


def obelisk(s, rnd, pos, h=10.0, ry=0.0, krysztal=True, kolor="pu_ochra_jasna", kolizja=True):
    """Obelisk z piaskowca: cokół, trzon z dwóch zwężających się bloków, turkusowy pas, złoty szczyt i jarzący się
    kryształ (sześcian na rogu). Wys. ok. h + 3,4. 8–9 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        with s.cechy(kolizja=kolizja):
            s.blok("Obelisk cokół", (0, 0.5, 0), (3.0, 1.0, 3.0), "pu_ochra")
            s.blok("Obelisk", (0, 1.0 + h * 0.3, 0), (2.0, h * 0.6, 2.0), kolor)
        with s.cechy(kolizja=False):
            s.blok("Obelisk", (0, 1.0 + h * 0.8, 0), (1.5, h * 0.4, 1.5), "pu_kafel_krem")
            s.blok("Obelisk pas", (0, 1.0 + h * 0.6, 0), (2.15, 0.5, 2.15), "pu_turkus")
            s.ostroslup("Obelisk szczyt", (0, 1.0 + h, 0), 0.75, 0.75, 1.4, "pu_zloto")
            if krysztal:
                with s.cechy(cien=False):
                    s.blok("Kryształ", (0, 1.0 + h + 2.3, 0), (1.0, 1.0, 1.0), "pu_turkus_jasny", "Neon", rot=(35, 45, 0))
    return h + 3.4


def kolumna(s, rnd, pos, k=1.0, stoi=True):
    """Kolumna ruin: baza, trzon z turkusowym pasem i głowica z kulą (lotos) — albo złamana, z bębnem obok.
    Kolizja w bazie i trzonie. 5 części."""
    x, y, z = pos
    h = (rnd.uniform(5.0, 7.5) if stoi else rnd.uniform(1.6, 3.0)) * k
    with s.cechy(kolizja=True):
        s.walec("Kolumna baza", (x, y + 0.4 * k, z), 1.3 * k, 0.8 * k, "pu_ochra", os="y")
        s.walec("Kolumna trzon", (x, y + 0.8 * k + h / 2.0, z), 0.9 * k, h, "pu_kafel_krem", os="y")
    with s.cechy(kolizja=False):
        s.walec("Kolumna pas", (x, y + 0.8 * k + h * 0.55, z), 0.97 * k, 0.4 * k, "pu_turkus_jasny", os="y")
        if stoi:
            s.walec("Kolumna głowica", (x, y + 0.8 * k + h + 0.3 * k, z), 1.35 * k, 0.6 * k, "pu_ochra", os="y")
            s.kula("Kolumna lotos", (x, y + 0.8 * k + h + 1.15 * k, z), 1.6 * k, "pu_koral_jasny")
            return h + 2.8 * k
        a = math.radians(rnd.uniform(0, 360))
        s.walec("Kolumna bęben", (x + 2.3 * k * math.cos(a), y + 0.85 * k, z + 2.3 * k * math.sin(a)), 0.9 * k, 2.2 * k, "pu_kafel_krem",
                os="x", rot=(0, rnd.uniform(0, 180), 0))
    return h + 0.8 * k


def urna(s, rnd, pos, k=1.0):
    """Dzban z piaskowca: brzuch (kula), szyjka i turkusowy pasek. Bez kolizji. Wys. ok. 2,2·k. 3 części."""
    x, y, z = pos
    with s.cechy(kolizja=False):
        s.kula("Dzban", (x, y + 0.85 * k, z), 1.7 * k, rnd.choice(("pu_koral", "pu_ochra", "pu_turkus_jasny")))
        s.walec("Dzban szyjka", (x, y + 1.85 * k, z), 0.45 * k, 0.7 * k, "pu_kafel_krem", os="y")
        with s.cechy(cien=False):
            s.walec("Dzban pasek", (x, y + 0.9 * k, z), 0.87 * k, 0.22 * k, "pu_smietana", os="y")
    return 2.2 * k


def posag_kota(s, rnd, pos, k=1.0, ry=0.0, kolor="pu_ochra_jasna", cokol=True, ulamany=False):
    """Posąg siedzącego kota z piaskowca (przód = +X układu): cokół z turkusowym pasem, tułów z walca i kul, głowa z
    uszami (romby), jarzące się turkusowe oczy, różowy nos, złota obroża, łapy i ogon. ulamany = bez głowy (ruiny).
    Wys. ok. 12,4·k z cokołem; rzut mieści się w ±2,05·k. Kolizja: cokół i tułów. 17 części (ułamany 9)."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        y0 = 0.0
        if cokol:
            with s.cechy(kolizja=True):
                s.blok("Posąg cokół", (0, 1.0 * k, 0), (4.0 * k, 2.0 * k, 4.0 * k), "pu_ochra")
            with s.cechy(kolizja=False, cien=False):
                s.blok("Posąg cokół pas", (0, 1.7 * k, 0), (4.1 * k, 0.4 * k, 4.1 * k), "pu_turkus")
            y0 = 2.0 * k
        with s.cechy(kolizja=True):
            s.walec("Posąg kota tułów", (0, y0 + 2.6 * k, 0), 1.6 * k, 5.2 * k, kolor, os="y")
        with s.cechy(kolizja=False):
            s.kula("Posąg kota brzuch", (0.1 * k, y0 + 1.9 * k, 0), 3.7 * k, kolor)
            s.kula("Posąg kota pierś", (0.4 * k, y0 + 4.6 * k, 0), 2.9 * k, ton(s, kolor, 1.03))
            for dz in (-1, 1):
                s.walec("Posąg kota łapa", (1.45 * k, y0 + 1.3 * k, dz * 0.8 * k), 0.5 * k, 2.6 * k, kolor, os="y")
            s.walec("Posąg kota ogon", (-0.6 * k, y0 + 0.45 * k, 1.5 * k), 0.42 * k, 2.6 * k, kolor, os="x")
            s.walec("Posąg kota obroża", (0.35 * k, y0 + 5.9 * k, 0), 1.2 * k, 0.45 * k, "pu_zloto", os="y")
            if not ulamany:
                s.kula("Posąg kota głowa", (0.4 * k, y0 + 7.4 * k, 0), 3.4 * k, kolor)
                for dz in (-1, 1):
                    s.blok("Posąg kota ucho", (0.3 * k, y0 + 9.0 * k, dz * 1.0 * k), (0.7 * k, 1.5 * k, 1.5 * k), kolor, rot=(45, 0, 0))
                    with s.cechy(cien=False):
                        s.blok("Posąg kota ucho środek", (0.68 * k, y0 + 9.0 * k, dz * 1.0 * k), (max(0.06, 0.1 * k), 0.8 * k, 0.8 * k), "pu_rozowy",
                               rot=(45, 0, 0))
                        s.kula("Posąg kota oko", (1.8 * k, y0 + 7.7 * k, dz * 0.75 * k), 0.6 * k, "pu_turkus_jasny", "Neon")
                with s.cechy(cien=False):
                    s.kula("Posąg kota nos", (2.05 * k, y0 + 7.1 * k, 0), 0.4 * k, "pu_rozowy")
    return (12.4 if cokol else 10.4) * k


def namiot(s, rnd, pos, k=1.0, ry=0.0, kolory=("pu_czerwien", "pu_biel")):
    """Okrągły namiot karawany w paski: ściana z trzech pierścieni, dach ze schodkowych krążków na przemian w dwóch
    kolorach, złota gałka z proporczykiem, ciemne wejście (przód = +Z układu). Kolizję ma ściana. Wys. ok. 9·k.
    12 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        with s.cechy(kolizja=True):
            s.walec("Namiot ściana", (0, 1.4 * k, 0), 4.0 * k, 2.8 * k, kolory[1], os="y")
        with s.cechy(kolizja=False):
            for y in (0.45, 2.35):
                s.walec("Namiot pas", (0, y * k, 0), 4.06 * k, 0.9 * k, kolory[0], os="y")
            y = 2.8
            for i, (r, h) in enumerate(((4.8, 0.9), (3.8, 1.0), (2.7, 1.0), (1.6, 1.0))):
                s.walec("Namiot dach", (0, (y + h / 2.0) * k, 0), r * k, h * k, kolory[i % 2], os="y")
                y += h
            s.kula("Namiot gałka", (0, (y + 0.4) * k, 0), 1.2 * k, "pu_zloto")
            s.blok("Namiot wejście", (0, 1.15 * k, 3.85 * k), (2.3 * k, 2.3 * k, 0.5 * k), "pu_jama")
            with s.cechy(cien=False):
                s.walec("Maszt", (0, (y + 1.6) * k, 0), 0.12 * k, 1.8 * k, "pu_karmel", os="y")
                s.blok("Proporczyk", (0.5 * k, (y + 2.1) * k, 0), (1.0 * k, 0.7 * k, 0.08 * k), "pu_rozowy")
    return (y + 2.6) * k


def wielblad(s, rnd, pos, k=1.0, ry=0.0):
    """Wielbłąd-rekwizyt karawany (stoi, nie potwór; przód = +X). Wersja 2 (Paweł 16.12: „klocki nawalone na siebie”):
    ciało z zachodzących na siebie kul (pierś, brzuch, zad), łabędzia szyja z malejących kul, nogi z kolanami i
    kopytami, pyszczek z nozdrzami, duże oczy z powiekami i błyskiem, uszka, czupryna i kępki na garbach, okrągła derka
    opasująca grzbiet z frędzlami, zrolowane dywany po bokach, czerwony kantar i ogon z pędzelkiem. Kolizję ma tułów.
    Wys. ok. 6,9·k."""
    kol, cie, jas, wl = "pu_wielblad", ton(s, "pu_wielblad", 0.93), "pu_piasek_jasny", "pu_karmel"
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        with s.cechy(kolizja=True):
            s.walec("Wielbłąd tułów", (0, 3.35, 0), 1.38, 2.6, kol, os="x")
        with s.cechy(kolizja=False):
            for x, y, d in ((-1.35, 3.35, 2.75), (0.0, 3.2, 2.95), (1.35, 3.4, 2.75)):
                s.kula("Wielbłąd ciało", (x, y, 0), d, kol)
            for x in (-1.05, 1.0):                             # garby: kula, węższy czubek, kępka sierści
                s.kula("Wielbłąd garb", (x, 4.6, 0), 1.75, kol)
                s.kula("Wielbłąd garb", (x, 5.2, 0), 1.2, kol)
                s.kula("Wielbłąd kępka", (x, 5.65, 0), 0.78, wl)
            for x, z in ((-1.55, 0.78), (-1.55, -0.78), (1.5, 0.78), (1.5, -0.78)):
                s.walec("Wielbłąd noga", (x, 2.15, z), 0.5, 1.5, cie, os="y")
                s.kula("Wielbłąd kolano", (x, 1.45, z), 0.96, kol)
                s.walec("Wielbłąd noga", (x, 0.85, z), 0.34, 1.2, cie, os="y")
                s.walec("Wielbłąd kopyto", (x + 0.06, 0.2, z), 0.52, 0.4, wl, os="y")
            for x, y, d in ((2.35, 3.55, 1.75), (2.95, 3.75, 1.5), (3.4, 4.2, 1.35), (3.6, 4.8, 1.28), (3.62, 5.4, 1.3)):
                s.kula("Wielbłąd szyja", (x, y, 0), d, kol)
            s.kula("Wielbłąd głowa", (3.85, 6.05, 0), 1.75, kol)
            s.kula("Wielbłąd pysk", (4.65, 5.75, 0), 1.3, jas)
            s.kula("Wielbłąd pysk", (4.75, 5.4, 0), 0.95, jas)
            for x, d in ((3.55, 0.85), (3.95, 0.7), (3.2, 0.7)):
                s.kula("Wielbłąd kępka", (x, 6.85 if x > 3.3 else 6.55, 0), d, wl)
            for zn in (-1, 1):
                s.kula("Wielbłąd ucho", (3.35, 6.6, zn * 0.8), 0.62, kol)
                with s.cechy(cien=False):
                    s.kula("Wielbłąd ucho", (3.5, 6.6, zn * 0.92), 0.36, "pu_rozowy")
                    s.kula("Wielbłąd oko", (4.28, 6.3, zn * 0.5), 0.62, "pu_biel")
                    s.kula("Wielbłąd źrenica", (4.46, 6.28, zn * 0.56), 0.4, "3A2A22")
                    s.kula("Wielbłąd błysk", (4.62, 6.38, zn * 0.58), 0.13, "pu_biel")
                    s.kula("Wielbłąd powieka", (4.2, 6.46, zn * 0.5), 0.64, cie)
                    s.kula("Wielbłąd nozdrze", (5.2, 5.95, zn * 0.26), 0.17, wl)
                    s.kula("Wielbłąd policzek", (4.5, 5.6, zn * 0.62), 0.42, "pu_koral_jasny")
            # kantar, uprząż i dzwonek
            s.walec("Wielbłąd kantar", (4.42, 5.75, 0), 0.69, 0.22, "pu_czerwien", os="x")
            s.walec("Wielbłąd obroża", (3.42, 4.45, 0), 0.76, 0.3, "pu_czerwien", os="y", rot=(0, 0, -18))
            s.kula("Wielbłąd dzwonek", (4.1, 4.1, 0), 0.55, "pu_zloto")
            # derka: opasuje grzbiet jak pierścień (walec wzdłuż X grubszy od ciała), dwa paski i frędzle
            s.walec("Derka", (0, 3.42, 0), 1.6, 1.25, "pu_turkus", os="x")
            for x in (-0.62, 0.62):
                s.walec("Derka pas", (x, 3.42, 0), 1.66, 0.26, "pu_rozowy", os="x")
            s.walec("Derka pas", (0, 3.42, 0), 1.65, 0.2, "pu_zloto", os="x")
            for zn in (-1, 1):
                s.walec("Dywan rolka", (0, 3.9, zn * 1.72), 0.46, 2.5, "pu_czerwien" if zn > 0 else "pu_lila", os="x")
                for x in (-1.05, 1.05):
                    s.walec("Dywan rolka pas", (x, 3.9, zn * 1.72), 0.5, 0.24, "pu_kafel_krem", os="x")
                with s.cechy(cien=False):
                    for x in (-0.42, 0.0, 0.42):
                        s.kula("Derka frędzel", (x, 2.35, zn * 1.28), 0.34, "pu_zloto")
            s.belka("Wielbłąd ogon", (-2.55, 3.7, 0), (-3.05, 2.5, 0), 0.26, kol, "SmoothPlastic")
            s.kula("Wielbłąd kępka", (-3.1, 2.3, 0), 0.6, wl)
    return 6.9 * k


def woz(s, rnd, pos, k=1.0, ry=0.0):
    """Wóz karawany (przód = +X). Wersja 2 (Paweł 16.12): dwukołowa arba z dużymi kołami na szprychach, pudło z desek w
    dwóch tonach ze słupkami i gałkami, zaokrąglona pasiasta buda z łuku siedmiu listew z falbaną, w środku owoce,
    beczka i dzban, z tyłu lampion, z przodu dwa dyszle do uprzęży wielbłąda. Kolizję ma pudło. Wys. ok. 6,3·k."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        with s.cechy(kolizja=True):
            s.blok("Wóz podłoga", (0, 1.75, 0), (5.0, 0.35, 3.1), "pu_karmel_ciemny")
        with s.cechy(kolizja=False):
            for zn in (-1, 1):                                 # burty: trzy deski, lekko rozchylone
                for i, (y, kol) in enumerate(((2.12, "pu_karmel"), (2.62, "pu_karmel_jasny"), (3.1, "pu_karmel"))):
                    s.blok("Wóz deska", (0, y, zn * (1.5 + 0.07 * i)), (5.1 + 0.1 * i, 0.46, 0.26), kol, rot=(zn * 7, 0, 0))
                for i, (y, kol) in enumerate(((2.12, "pu_karmel"), (2.62, "pu_karmel_jasny"))):
                    s.blok("Wóz deska", (zn * (2.5 + 0.03 * i), y, 0), (0.26, 0.46, 2.9), kol)
                for x in (-2.45, 2.45):
                    s.walec("Wóz słupek", (x, 2.75, zn * 1.6), 0.2, 2.1, "pu_karmel_ciemny", os="y")
                    s.kula("Wóz gałka", (x, 3.9, zn * 1.6), 0.5, "pu_zloto")
                # koło: ciemna obręcz, jasny krąg, osiem szprych (cztery belki), złota piasta
                z = zn * 1.98
                s.walec("Wóz koło", (-0.2, 1.55, z), 1.55, 0.42, "pu_karmel_ciemny", os="z")
                s.walec("Wóz koło krąg", (-0.2, 1.55, z), 1.2, 0.5, "pu_piasek_jasny", os="z")
                for i in range(4):
                    s.blok("Wóz szprycha", (-0.2, 1.55, z), (0.24, 2.45, 0.58), "pu_karmel", rot=(0, 0, 45 * i))
                s.walec("Wóz piasta", (-0.2, 1.55, z), 0.42, 0.74, "pu_zloto", os="z")
                s.belka("Wóz dyszel", (2.3, 1.85, zn * 1.15), (6.1, 3.3, zn * 1.62), 0.24, "pu_karmel_ciemny", "SmoothPlastic")
            # buda: łuk z siedmiu listew wokół osi X, na przemian czerwone i białe, na krawędziach falbana z kulek
            n, R = 7, 1.95
            for i in range(n):
                a = math.radians(180.0 * (i + 0.5) / n)
                s.blok("Wóz buda", (0, 4.05 + R * math.sin(a), R * math.cos(a)), (4.7, 0.3, 2 * R * math.tan(math.radians(90.0 / n)) + 0.06),
                       "pu_czerwien" if i % 2 == 0 else "pu_biel", rot=(90.0 - math.degrees(a), 0, 0))
            for x in (-2.4, 2.4):
                for i in range(n + 1):
                    a = math.radians(180.0 * i / n)
                    s.kula("Wóz falbana", (x, 4.02 + R * math.sin(a), R * math.cos(a)), 0.56, "pu_zloto" if i % 2 else "pu_smietana")
            for zn in (-1, 1):
                for x in (-1.9, 1.9):
                    s.walec("Wóz tyczka", (x, 3.7, zn * 1.82), 0.13, 1.1, "pu_karmel", os="y")
            # ładunek
            for x, y, z, d, kol in ((-1.5, 3.1, 0.7, 1.15, "pomarancz"), (-0.7, 3.15, -0.6, 1.2, "pu_rozowy"), (-0.5, 3.1, 0.75, 1.05, "pu_zolty"),
                                    (-1.5, 3.1, -0.65, 1.1, "pu_mieta"), (-1.05, 3.8, 0.05, 1.1, "pomarancz")):
                s.kula("Owoc", (x, y, z), d, kol)
            s.walec("Beczka", (1.3, 2.95, 0.55), 0.72, 1.8, "pu_karmel", os="y")
            for y in (2.45, 3.4):
                s.walec("Beczka obręcz", (1.3, y, 0.55), 0.77, 0.18, "pu_zloto", os="y")
            s.kula("Dzban", (1.2, 2.6, -0.75), 1.3, "pu_turkus")
            s.walec("Dzban szyjka", (1.2, 3.35, -0.75), 0.34, 0.6, "pu_kafel_krem", os="y")
            with s.cechy(cien=False):
                s.belka("Lampion hak", (-2.4, 4.6, 0), (-3.2, 4.75, 0), 0.16, "pu_karmel_ciemny", "SmoothPlastic")
                s.kula("Lampion", (-3.2, 4.1, 0), 0.85, "neon_okno", "Neon")
                s.walec("Lampion daszek", (-3.2, 4.55, 0), 0.5, 0.18, "pu_czerwien", os="y")
    return 6.3 * k


def lodka(s, rnd, pos, k=1.0, ry=0.0):
    """Łódka na kanale (w kulisach): kadłub z bloku i dwóch klinów, maszt i żagiel w dwa pasy. Bez kolizji. 6 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=False):
        s.blok("Łódka", (0, 0.5 * k, 0), (1.8 * k, 0.8 * k, 3.4 * k), "pu_karmel")
        s.klin("Łódka", (0, 0.5 * k, 2.4 * k), (1.8 * k, 0.8 * k, 1.4 * k), "pu_karmel", rot=(180, 0, 0))
        s.klin("Łódka", (0, 0.5 * k, -2.4 * k), (1.8 * k, 0.8 * k, 1.4 * k), "pu_karmel", rot=(180, 180, 0))
        s.walec("Maszt", (0, 3.0 * k, 0), 0.14 * k, 4.4 * k, "pu_karmel_jasny", os="y")
        s.blok("Żagiel", (0.1 * k, 3.9 * k, 0), (0.12 * k, 1.5 * k, 2.6 * k), "pu_biel")
        s.blok("Żagiel", (0.1 * k, 2.5 * k, 0), (0.12 * k, 1.3 * k, 2.9 * k), "pu_rozowy")
    return 5.2 * k


def gora_lody(s, rnd, pos, r=8.0, h=22.0, kolizja=False):
    """Szczyt Gór jak rożek lodów: cztery zwężające się walce w błękicie i lili, śnieżna czapa (kula) i dwie krople.
    Walce lekko obrócone wokół pionu. 7 części."""
    x, y, z = pos
    yy, rr = y, r
    hw = h * 0.8 / 4.0
    with s.cechy(kolizja=False, cien=False):
        for i in range(4):
            with s.cechy(kolizja=kolizja and i == 0):
                s.walec("Góra warstwa", (x, yy + hw / 2.0 - (0.4 if i == 0 else 0), z), rr, hw + (0.8 if i == 0 else 0.1),
                        ("pu_gora", "pu_gora_lila")[i % 2], os="y", rot=(0, rnd.uniform(8, 80), 0))
            yy += hw
            rr *= 0.74
        s.kula("Góra śnieg", (x, yy + rr * 0.35, z), rr * 2.7, "pu_snieg")
        for i in range(2):
            a = math.radians(rnd.uniform(0, 360))
            s.kula("Góra śnieg", (x + rr * 1.5 * math.cos(a), yy - hw * 0.4, z + rr * 1.5 * math.sin(a)), rr * 1.1, "pu_snieg")
    return h, r


# =========================================================================== Oaza Przybycia
def oaza_przybycia(s, K):
    """Arrival Oasis: kafle przybycia 10 × 7,6 (wierzch 0,5) w krem i turkus z jarzącym się rombem; Kamień Powrotu z
    piaskowca (punkt E); stanowisko jajka — podest 12 × 12 z kafli, puste gniazdo, punkt E (jak w lesie, Bagnie i
    Dżungli, tylko w Candy); kamienna misa stawu z palmami; pasiasty namiot; karawana (wielbłąd zaprzężony do arby, skrzynki
    owoców); lampiony i sznury proporczyków."""
    rnd = K.rnd_punkty
    m = K.miejsca["przybycie"]
    u, v = m["u"], m["v"]
    with s.grupa("Wejscie/KaflePrzybycia"):
        with s.cechy(cien=False):
            s.blok("Kafle przybycia", (u, 0.25, v), (10.0, 0.5, 7.6), "pu_kafel_krem")
        with s.cechy(kolizja=False, cien=False):
            for i in range(4):
                for j in range(3):
                    if (i + j) % 2 == 0:
                        s.blok("Kafel", (u - 3.6 + 2.4 * i, 0.52, v - 2.4 + 2.4 * j), (2.2, 0.06, 2.2), "pu_turkus_jasny")
            for a in (45, 135):
                s.blok("Blask", (u, 0.56, v), (0.35, 0.06, 4.0), "neon_portal", "Neon", rot=(0, a, 0))
        for du, dv in ((-4.55, -3.35), (4.55, -3.35), (-4.55, 3.35), (4.55, 3.35)):
            s.walec("Słupek", (u + du, 0.9, v + dv), 0.45, 1.2, "pu_ochra", os="y")
            with s.cechy(kolizja=False, cien=False):
                s.kula("Słupek gałka", (u + du, 1.75, v + dv), 0.9, "pu_turkus")
    K.zajmij(u, v, 6.5)
    # Kamień Powrotu: zaokrąglony kamień z piaskowca z turkusowym rombem światła od strony Traktu
    m = K.miejsca["kamien_powrotu"]
    u, v = m["u"], m["v"]
    zn = 1 if v < 0 else -1
    with s.grupa("Punkty/KamienPowrotu"):
        with s.cechy(cien=False, kolizja=False):
            krazek(s, "Kamień Powrotu kafle", u, 0.2, v, 4.6, 0.2, "pu_kafel_krem", ry=12.0)
        s.walec("Kamień Powrotu", (u, 2.0, v), 2.1, 4.4, "pu_ochra_jasna", os="y")
        with s.cechy(kolizja=False):
            s.kula("Kamień Powrotu", (u, 4.2, v), 4.2, "pu_ochra_jasna")
            s.walec("Kamień Powrotu pas", (u, 1.0, v), 2.2, 0.5, "pu_turkus", os="y")
            with s.cechy(cien=False):
                s.blok("Kamień Powrotu romb", (u, 3.6, v + zn * 2.05), (1.7, 1.7, 0.4), "neon_portal", "Neon", rot=(0, 0, 45))
        wspolne.punkt_e(s, "Punkty/KamienPowrotu", (u + 0.5, 0, v + zn * 5.0))
    K.zajmij(u, v, 4.8)
    # stanowisko jajka: podest 12 × 12 (wierzch 0,5) z kafli, gniazdo puste (jajko stawia gra), punkt E od strony Traktu
    j = K.miejsca["jajko"]
    u, v = j["u"], j["v"]
    zn = 1 if v < 0 else -1
    with s.grupa("Punkty/StanowiskoJajka"), s.uklad(pos=(u, 0, v), obrot=(0, 8, 0)):
        with s.cechy(cien=False):
            s.blok("Podest jajka", (0, 0.25, 0), (12.0, 0.5, 12.0), "pu_kafel_krem")
        with s.cechy(kolizja=False, cien=False):
            s.blok("Podest obwódka", (0, 0.12, 0), (13.0, 0.24, 13.0), "pu_turkus")
            for i in range(4):
                for jj in range(4):
                    if (i + jj) % 2 == 0:
                        s.blok("Kafel", (-4.2 + 2.8 * i, 0.52, -4.2 + 2.8 * jj), (2.6, 0.06, 2.6), "pu_rozowy" if (i + jj) % 4 else "pu_turkus_jasny")
        s.walec("Gniazdo", (0, 0.75, 0), 2.7, 0.5, "pu_karmel_jasny", os="y")
        with s.cechy(kolizja=False):
            for k in range(8):
                a = math.radians(45 * k)
                s.kula("Gniazdo wałek", (2.7 * math.cos(a), 1.05, 2.7 * math.sin(a)), 1.2, "pu_piasek_jasny" if k % 2 else "pu_herbatnik_jasny")
            with s.cechy(cien=False):
                s.walec("Gniazdo wyściółka", (0, 1.03, 0), 2.2, 0.1, "pu_smietana", os="y")
        for q in (-1, 1):
            slupek_pasiasty(s, (q * 5.3, 0.5, -zn * 5.3), 3.6, 0.3, ("pu_turkus", "pu_biel"))
        proporczyki(s, rnd, (-5.3, 4.2, -zn * 5.3), (5.3, 4.2, -zn * 5.3), 7, 0.9)
        with s.cechy(kolizja=False):
            lampion(s, (-5.2, 0.5, zn * 5.2), 3.8)
        wspolne.punkt_e(s, "Punkty/StanowiskoJajka", (0.0, 0.5, zn * 4.2))
    K.zajmij(u, v, 8.8)
    # staw oazy: kamienna misa (płyta ma kolizję, więc staw jest wyniesiony, nie wykopany) — w u ≤ 2865 (dalej cięcie)
    su, sv, sr = 977.5 + D, -25.0, 5.4
    with s.grupa("Wejscie/Staw"), s.cechy(kolizja=False, cien=False):
        krazek(s, "Staw", su, 0.45, sv, sr, 0.4, "pu_turkus_jasny", ry=43.0)
        krazek(s, "Toń", su + 0.4, 0.50, sv - 0.3, sr * 0.62, 0.3, "pu_turkus", ry=67.0)
        for i in range(16):
            a = math.radians(22.5 * i)
            s.blok("Staw brzeg", (su + (sr + 0.35) * math.cos(a), 0.42 + 0.03 * (i % 2), sv + (sr + 0.35) * math.sin(a)), (1.3 + 0.1 * (i % 2), 0.84 + 0.06 * (i % 2), 2.45),
                   "pu_kafel_krem" if i % 2 else "pu_turkus", rot=(0, -22.5 * i, 0))
        for i in range(4):
            a = math.radians(90 * i + rnd.uniform(-25, 25))
            rr = rnd.uniform(1.8, sr - 1.6)
            krazek(s, "Liść na wodzie", su + rr * math.cos(a), 0.56, sv + rr * math.sin(a), rnd.uniform(0.6, 0.9), 0.1, "pu_palma")
            s.kula("Kwiat na wodzie", (su + rr * math.cos(a), 0.75, sv + rr * math.sin(a)), 0.55, "pu_rozowy")
    K.zajmij(su, sv, sr + 1.2)
    with s.grupa("Wejscie/Palmy"):
        for pu, pv, k in ((971.8, -33.2, 1.0), (977.5, -34.5, 1.2), (983.6, -31.0, 0.85), (944.0, -33.0, 1.1), (945.0, 33.0, 1.1),
                          (959.6, 33.6, 1.0), (966.0, 34.6, 0.85)):
            rosliny.palma(s, rnd, (pu + D, 0.0, pv), k, rnd.uniform(0, 360))
            K.zajmij(pu + D, pv, 2.0)
        for i in range(9):
            a = math.radians(40 * i + rnd.uniform(-12, 12))
            pu, pv = su + (sr + 2.4) * math.cos(a), sv + (sr + 2.4) * math.sin(a)
            if K.wolne(pu, pv, 0.4) or i % 2:
                rosliny.trawa(s, rnd, (pu, Y_BRZEG, pv), rnd.uniform(1.1, 1.7))
    # namiot i karawana
    with s.grupa("Wejscie/Namiot"):
        namiot(s, rnd, (952.5 + D, 0.0, 26.5), 1.15, 168.0)
        K.zajmij(952.5 + D, 26.5, 6.2)
        with s.cechy(kolizja=False, cien=False):
            s.blok("Dywan", (951.3 + D, 0.22, 18.8), (3.6, 0.14, 5.4), "pu_rozowy", rot=(0, -12, 0))
            s.blok("Dywan", (951.3 + D, 0.27, 18.8), (2.2, 0.14, 4.0), "pu_turkus_jasny", rot=(0, -12, 0))
        for uu, vv, k, r_ in ((944.8, 25.0, 1.1, 20.0), (946.0, 21.6, 0.85, -15.0), (960.2, 25.6, 1.0, 35.0)):
            skrzynka(s, rnd, (uu + D, 0.0, vv), k, r_)
            K.zajmij(uu + D, vv, 1.8)
        for uu, vv, k in ((958.8, 21.8, 1.0), (961.4, 22.6, 0.75)):
            urna(s, rnd, (uu + D, 0.0, vv), k)
            K.zajmij(uu + D, vv, 1.1)
    with s.grupa("Wejscie/Karawana"):
        with s.uklad(pos=(961.4 + D, 0.0, -26.6), obrot=(0, -9, 0)):
            woz(s, rnd, (-3.6, 0.0, 0.0), 1.12)
            wielblad(s, rnd, (4.0, 0.0, 0.0), 1.15)
        for uu, vv, r in ((957.5, -27.2, 4.6), (962.0, -26.6, 3.0), (966.5, -26.0, 4.4)):
            K.zajmij(uu + D, vv, r)
        for uu, vv, k, r_ in ((953.2, -21.2, 1.0, 35.0), (955.4, -19.6, 0.8, -20.0), (956.5, -34.0, 1.1, 10.0)):
            skrzynka(s, rnd, (uu + D, 0.0, vv), k, r_)
            K.zajmij(uu + D, vv, 1.8)
    with s.grupa("Wejscie/Lampiony"):
        for uu, vv in ((963.0, 7.6), (963.0, -7.6), (980.0, 8.2), (980.0, -8.2)):
            lampion(s, (uu + D, 0.0, vv + _os(uu + D)), 4.6)
            K.zajmij(uu + D, vv + _os(uu + D), 0.8)
        for (u1, v1), (u2, v2) in (((943.0, 17.5), (962.4, 17.0)),):
            slupek_pasiasty(s, (u1 + D, 0.0, v1), 6.4)
            slupek_pasiasty(s, (u2 + D, 0.0, v2), 6.4)
            proporczyki(s, rnd, (u1 + D, 6.6, v1), (u2 + D, 6.6, v2), 10, 1.2)
            K.zajmij(u1 + D, v1, 0.8)
            K.zajmij(u2 + D, v2, 0.8)


def _os(u):
    from swiat.pustynia_pas.kontekst import v_sciezki
    return v_sciezki(u)


# =========================================================================== punkty orientacyjne
def balon_karawany(s, K):
    """Balon Karawany (u 3024, v 30): kosz ze skrzynkami na ziemi, cztery liny, czasza w pasy jak cukierek na wys. 13–25
    — widać go z wejścia."""
    z = K.znaki["balon_karawany"]
    u, v = z["u"], z["v"]
    rnd = K.rnd_punkty
    with s.grupa("Punkty/BalonKarawany"):
        s.blok("Kosz", (u, 1.2, v), (3.2, 2.4, 3.2), "pu_karmel", rot=(0, 20, 0))
        with s.cechy(kolizja=False):
            s.blok("Kosz rant", (u, 2.5, v), (3.5, 0.4, 3.5), "pu_karmel_jasny", rot=(0, 20, 0))
            for dx, dz in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
                s.belka("Lina", (u + dx, 2.6, v + dz), (u + dx * 1.9, 13.9, v + dz * 1.9), 0.14, "pu_karmel", "SmoothPlastic")
                with s.cechy(cien=False):
                    s.kula("Worek piasku", (u + dx * 1.35, 1.7, v + dz * 1.35), 0.8, "pu_piasek_cien")
            s.walec("Balon szyjka", (u, 13.4, v), 1.7, 1.4, "pu_czerwien", os="y")
            s.kula("Balon czasza", (u, 19.0, v), 11.6, "pu_rozowy")
            s.walec("Balon pas", (u, 19.0, v), 5.86, 2.0, "pu_biel", os="y")
            for dy in (-3.3, 3.3):
                s.walec("Balon pas", (u, 19.0 + dy, v), 4.98, 1.3, "pu_zolty", os="y")
            s.kula("Balon gałka", (u, 24.9, v), 1.6, "pu_zloto")
            with s.cechy(cien=False):
                # runda 2: palnik (jedyny Neon balonu) i falbana z kropli lukru pod dolnym pasem czaszy
                s.kula("Balon płomień", (u, 12.2, v), 1.3, "pu_zolty", "Neon")
                for i in range(8):
                    a = math.radians(45 * i + 22)
                    s.kula("Lukier kropla", (u + 4.3 * math.cos(a), 15.0, v + 4.3 * math.sin(a)), 1.5, "pu_smietana")
        skrzynka(s, rnd, (u - 4.0, 0.0, v + 1.6), 1.0, 30.0)
        skrzynka(s, rnd, (u + 4.2, 0.0, v - 0.6), 0.85, -25.0)
        with s.cechy(kolizja=False, cien=False):
            krazek(s, "Balon cień", u, Y_POLANKA + 0.03, v, 5.2, 0.06, "pu_piasek_ciemny", ry=13.0)
    K.zajmij(u, v, 6.6)


def iglica_soli(s, K):
    """Iglica Soli (u 3236, v 32): kępa olbrzymich różowych kryształów soli (środkowy 20) z turkusowymi jarzącymi się
    czubkami i odłamkami u stóp."""
    z = K.znaki["iglica_soli"]
    u, v = z["u"], z["v"]
    rnd = K.rnd_punkty
    with s.grupa("Punkty/IglicaSoli"), s.uklad(pos=(u, 0.0, v)):
        with s.cechy(kolizja=False, cien=False):
            s.walec("Iglica cokół", (0, 0.35, 0), 5.0, 1.1, "pu_piasek_cien", os="y", rot=(0, 23, 0))
            s.walec("Iglica cokół", (0, 1.0, 0), 3.7, 0.8, "pu_piasek_jasny", os="y", rot=(0, 51, 0))
        s.blok("Kryształ soli", (0, 9.6, 0), (2.8, 20.0, 2.8), "pu_krysztal", rot=(0, 45, 0))
        with s.cechy(kolizja=False):
            with s.cechy(cien=False):
                s.blok("Kryształ czubek", (0, 19.6, 0), (2.8, 2.8, 2.8), "pu_krysztal_jasny", rot=(35.26, 45, 45))
            for i in range(6):
                a = math.radians(60 * i + rnd.uniform(-15, 15))
                h = rnd.uniform(7.0, 14.0)
                g = rnd.uniform(1.4, 2.0)
                r0 = rnd.uniform(1.4, 2.0)
                with s.uklad(pos=(r0 * math.cos(a), 0, r0 * math.sin(a)), obrot=(0, -math.degrees(a), -rnd.uniform(6, 11))):
                    s.blok("Kryształ soli", (0, h / 2.0 - 0.2, 0), (g, h + 0.4, g), ("pu_krysztal_ciemny", "pu_krysztal_jasny", "pu_krysztal")[i % 3],
                           rot=(0, 45, 0))
                    with s.cechy(cien=False):
                        s.blok("Kryształ czubek", (0, h, 0), (g, g, g), "pu_krysztal_jasny", rot=(35.26, 45, 45))
            for i in range(5):
                a = math.radians(rnd.uniform(0, 360))
                rosliny.krysztal_soli(s, rnd, (3.9 * math.cos(a), 0, 3.9 * math.sin(a)), rnd.uniform(0.3, 0.42), n=2, neon=(i == 0))
    K.zajmij(u, v, 5.6)


def kaktus_olbrzym(s, K):
    """Kaktus-Olbrzym (u 3444, v 30): pień z miętowego walca z kulą na szczycie (21), trzy ramiona, korona różowych
    kwiatów z żółtym środkiem, białe kolce-kropki, u stóp kaktusy-kulki i kamyki."""
    z = K.znaki["kaktus_olbrzym"]
    u, v = z["u"], z["v"]
    rnd = K.rnd_punkty
    with s.grupa("Punkty/KaktusOlbrzym"), s.uklad(pos=(u, 0.0, v)):
        s.walec("Kaktus", (0, 9.3, 0), 2.3, 19.4, "pu_mieta", os="y")
        with s.cechy(kolizja=False):
            s.kula("Kaktus kula", (0, 19.0, 0), 5.2, "pu_mieta_jasna")
            for i, (a, h0, dl) in enumerate(((20, 6.0, 7.5), (150, 9.0, 6.0), (265, 4.5, 6.5))):
                c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
                s.kula("Kaktus kula", (4.2 * c, h0, 4.2 * sn), 3.0, "pu_mieta")
                s.walec("Kaktus ramię", (2.4 * c, h0, 2.4 * sn), 1.15, 3.4, "pu_mieta", os="x", rot=(0, -a, 0))
                s.walec("Kaktus ramię", (4.2 * c, h0 + dl / 2.0, 4.2 * sn), 1.25, dl, "pu_mieta", os="y")
                s.kula("Kaktus kula", (4.2 * c, h0 + dl, 4.2 * sn), 2.7, "pu_mieta_jasna")
                with s.cechy(cien=False):
                    s.kula("Kwiat kaktusa", (4.2 * c, h0 + dl + 1.5, 4.2 * sn), 1.3, "pu_rozowy")
            with s.cechy(cien=False):
                for i in range(6):
                    a = math.radians(60 * i)
                    s.kula("Kwiat kaktusa", (1.5 * math.cos(a), 21.6, 1.5 * math.sin(a)), 1.7, "pu_rozowy")
                s.kula("Kwiat środek", (0, 22.3, 0), 1.6, "pu_zolty", "Neon")       # runda 2: akcent Neon w koronie
                for yy in (6.4, 13.2):
                    s.walec("Kaktus pierścień", (0, yy, 0), 2.38, 0.55, "pu_mieta_jasna", os="y")
                s.walec("Kaktus donica rant", (0, 1.25, 0), 3.9, 0.45, "pu_smietana", os="y", rot=(0, 20, 0))
                for i in range(5):
                    a = math.radians(72 * i + 10)
                    s.kula("Lukier kropla", (3.85 * math.cos(a), 1.0, 3.85 * math.sin(a)), 1.0, "pu_smietana")
            s.walec("Kaktus donica", (0, 0.5, 0), 3.6, 1.1, "pu_koral", os="y", rot=(0, 20, 0))
            with s.cechy(cien=False):
                for i in range(10):
                    a = math.radians(36 * i + rnd.uniform(-10, 10))
                    s.kula("Kaktus kolec", (2.3 * math.cos(a), 2.0 + 1.6 * i, 2.3 * math.sin(a)), 0.5, "pu_biel")
            for i in range(4):
                a = math.radians(90 * i + rnd.uniform(-25, 25))
                rosliny.kaktus_kulka(s, rnd, (4.6 * math.cos(a), 0, 4.6 * math.sin(a)), rnd.uniform(0.45, 0.6), male=1)
            rosliny.kamyki(s, rnd, (3.0, 0, -3.2), 4, 1.0)
    K.zajmij(u, v, 6.8)


def kapliczka_sfinksa(s, K):
    """Kapliczka Sfinksa (u 3604, v −30): schodkowy cokół, komora z piaskowca z turkusowym gzymsem, schodkowy dach
    z kocimi uszami i złotym słońcem (17), ciemne wejście z jarzącym się znakiem słońca od strony pola gry, dwie kolumny."""
    z = K.znaki["kapliczka_sfinksa"]
    u, v = z["u"], z["v"]
    rnd = K.rnd_punkty
    zn = 1 if v < 0 else -1                                     # front ku środkowi pasa
    with s.grupa("Punkty/KapliczkaSfinksa"), s.uklad(pos=(u, 0.0, v)):
        s.blok("Kapliczka cokół", (0, 0.5, 0), (10.0, 1.0, 9.0), "pu_ochra")
        s.blok("Kapliczka cokół", (0, 1.5, 0), (8.6, 1.0, 7.8), "pu_ochra_jasna")
        s.blok("Kapliczka ściana", (0, 5.0, -zn * 0.4), (6.6, 6.0, 6.0), "pu_kafel_krem")
        with s.cechy(kolizja=False):
            s.blok("Kapliczka gzyms", (0, 8.25, -zn * 0.4), (7.4, 0.5, 6.8), "pu_turkus")
            s.blok("Kapliczka dach", (0, 9.1, -zn * 0.4), (5.6, 1.2, 5.2), "pu_ochra_jasna")
            s.blok("Kapliczka dach", (0, 10.3, -zn * 0.4), (4.0, 1.2, 3.8), "pu_koral_jasny")
            s.kula("Kapliczka głowa", (0, 12.6, -zn * 0.4), 4.0, "pu_ochra_jasna")
            for q in (-1, 1):
                s.blok("Kapliczka ucho", (q * 1.25, 14.5, -zn * 0.4), (1.7, 1.7, 0.8), "pu_ochra_jasna", rot=(0, 0, 45))
            with s.cechy(cien=False):
                for q in (-1, 1):
                    s.kula("Posąg kota oko", (q * 0.85, 13.0, zn * 1.45), 0.7, "pu_turkus_jasny", "Neon")
                s.kula("Posąg kota nos", (0, 12.3, zn * 1.6), 0.45, "pu_rozowy")
                for q in (-1, 1):
                    s.kula("Pralinka", (q * 3.6, 8.9, zn * 2.9), 1.1, "pu_rozowy")
                    s.kula("Lukier kropla", (q * 1.9, 7.95, zn * 3.0), 0.9, "pu_smietana")
                s.walec("Kapliczka słońce", (0, 16.2, -zn * 0.4), 0.9, 0.3, "pu_zloto", os="z")
                s.blok("Kapliczka wejście", (0, 4.2, zn * 2.5), (2.6, 4.2, 0.5), "pu_jama")
                s.blok("Znak słońca", (0, 7.2, zn * 2.65), (1.0, 1.0, 0.1), "neon_okno", "Neon", rot=(0, 0, 45))
                for i in range(3):
                    s.blok("Kapliczka stopień", (0, 0.35 + 0.5 * (2 - i) + 0.0, zn * (3.6 + 0.9 * i)), (3.4, 0.5 * (3 - i) + 0.2, 0.9),
                           "pu_kafel_krem")
        for q in (-1, 1):
            kolumna(s, rnd, (q * 4.1, 2.0, zn * 2.9), 0.62, stoi=True)
    K.zajmij(u, v, 7.2)


def wielka_klepsydra(s, K):
    """Wielka Klepsydra (u 3728, v 27; wys. 34): schodkowy cokół z krążków, dwie szklane bańki w turkusowej oprawie na
    trzech słupach, złoty piasek w obu bańkach i jarząca się strużka, złota płyta i kula na szczycie — cel widoczny
    wzdłuż całej Pustyni. Stoi z boku osi: środek areny to plac walki Strażnika."""
    z = K.znaki["wielka_klepsydra"]
    u, v = z["u"], z["v"]
    with s.grupa("Punkty/WielkaKlepsydra"), s.uklad(pos=(u, 0.0, v)):
        for i, (r, h, kol) in enumerate(((8.6, 1.2, "pu_ochra"), (7.2, 1.2, "pu_kafel_krem"), (5.9, 1.0, "pu_turkus"))):
            s.walec("Klepsydra cokół", (0, sum(x[1] for x in ((8.6, 1.2), (7.2, 1.2), (5.9, 1.0))[:i]) + h / 2.0, 0), r, h, kol,
                    os="y", rot=(0, 15 + 20 * i, 0))
        s.walec("Klepsydra płyta", (0, 4.0, 0), 5.6, 1.0, "pu_zloto", os="y", rot=(0, 25, 0))
        with s.cechy(kolizja=False):
            for i in range(3):
                a = math.radians(120 * i + 30)
                s.walec("Klepsydra słup", (5.0 * math.cos(a), 17.5, 5.0 * math.sin(a)), 0.5, 26.0, "pu_turkus", os="y")
                with s.cechy(cien=False):
                    s.kula("Klepsydra gałka", (5.0 * math.cos(a), 17.5, 5.0 * math.sin(a)), 1.5, "pu_zloto")
            s.walec("Klepsydra płyta", (0, 31.0, 0), 5.6, 1.0, "pu_zloto", os="y", rot=(0, 25, 0))
            s.kula("Klepsydra szczyt", (0, 32.7, 0), 2.6, "pu_turkus_jasny")
            with s.cechy(cien=False):
                # runda 2: zwieńczenie — złote słońce z jarzącym się klejnotem, lukier pod górną płytą, pralinki na cokole
                s.walec("Klepsydra słońce", (0, 35.0, 0), 1.3, 0.4, "pu_zloto", os="x")
                s.blok("Klepsydra klejnot", (0.3, 35.0, 0), (0.7, 0.7, 0.7), "pu_rozowy", "Neon", rot=(35, 45, 0))
                for i in range(6):
                    a = math.radians(60 * i)
                    s.kula("Lukier kropla", (5.5 * math.cos(a), 30.4, 5.5 * math.sin(a)), 1.3, "pu_smietana")
                    s.kula("Pralinka", (6.6 * math.cos(a + 0.5), 2.75, 6.6 * math.sin(a + 0.5)), 1.3, "pu_rozowy" if i % 2 else "pu_turkus_jasny")
            s.kula("Klepsydra piasek", (0, 8.6, 0), 8.0, "pu_zloto")
            s.kula("Klepsydra piasek", (0, 23.2, 0), 6.4, "pu_zloto")
            s.walec("Klepsydra szyjka", (0, 17.5, 0), 1.0, 2.6, "pu_turkus", os="y")
            with s.cechy(cien=False):
                s.walec("Klepsydra strużka", (0, 15.0, 0), 0.28, 9.0, "pu_zloto", "Neon", os="y")
                s.kula("Klepsydra bańka", (0, 10.5, 0), 11.4, "pu_lod", alfa=0.55)
                s.kula("Klepsydra bańka", (0, 24.5, 0), 11.4, "pu_lod", alfa=0.55)
    K.zajmij(u, v, 9.4)


def krag_klepsydry(s, K):
    """Hourglass Ring (arena Strażnika): okrągła posadzka r 27 (wierzch 0,3) z mozaiką tarczy zegara słonecznego
    (pierścienie liliowy / kremowy / turkusowy, złoty środek, 12 znaków godzin; krążki lekko obrócone wokół pionu, żeby
    przycinarka ich nie ściskała w elipsę), cztery obeliski z jarzącymi się
    kryształami na r 26 (po dwa z każdej strony osi), między nimi wzdłuż pasa sznury proporczyków, na obwodzie niski
    krąg z kul (przerwy na wejście i wyjście Traktu)."""
    rnd = K.rnd_punkty
    a = K.straznik["arena"]
    cu, cv = a["srodek"]
    r = a["r"]
    with s.grupa("Arena/Posadzka"):
        with s.cechy(cien=False):
            s.walec("Posadzka okrągła", (cu, 0.15, cv), r + 1.0, 0.3, "pu_kafel_krem", os="y", rot=(0, 13, 0))
        with s.cechy(kolizja=False, cien=False):
            for rr, y, kol in ((25.4, 0.32, "pu_lila"), (23.4, 0.34, "pu_kafel_krem"), (11.0, 0.36, "pu_turkus_jasny"),
                               (9.4, 0.38, "pu_kafel_krem"), (3.0, 0.40, "pu_zloto")):
                s.walec("Posadzka okrągła", (cu, y - 0.03, cv), rr, 0.06, kol, os="y", rot=(0, 13, 0))
            for k in range(12):
                with s.uklad(pos=(cu, 0.0, cv), obrot=(0, 30 * k + 15, 0)):
                    s.blok("Znak godziny", (16.4, 0.36, 0.0), (5.4, 0.06, 1.1 if k % 3 else 1.8), "pu_turkus" if k % 3 else "pu_rozowy")
            for k in range(8):
                with s.uklad(pos=(cu, 0.0, cv), obrot=(0, 45 * k, 0)):
                    s.blok("Promień słońca", (6.2, 0.40, 0.0), (5.6, 0.06, 0.6), "pu_zloto")
    with s.grupa("Arena/Krag"):
        szczyty = {}
        for kat in (45, 135, 225, 315):
            aa = math.radians(kat)
            mu, mv = cu + r * math.cos(aa), cv + r * math.sin(aa)
            h = obelisk(s, rnd, (mu, 0.3, mv), 10.5, kat)
            szczyty[kat] = (mu, 0.3 + 9.4, mv)
            K.zajmij(mu, mv, 2.6)
        for k1, k2 in ((45, 135), (225, 315)):
            proporczyki(s, rnd, szczyty[k1], szczyty[k2], 14, 1.6)
        with s.cechy(kolizja=False):
            for k in range(36):
                kat = 10.0 * k
                if min(abs(kat - 0), abs(kat - 360), abs(kat - 180)) < 19 or min(abs(kat - q) for q in (45, 135, 225, 315)) < 6:
                    continue
                aa = math.radians(kat)
                s.kula("Krąg kula", (cu + (r + 1.5) * math.cos(aa), 0.45, cv + (r + 1.5) * math.sin(aa)), 1.5,
                       ("pu_lila", "pu_koral_jasny", "pu_turkus_jasny")[k % 3])
    K.zajmij(cu, cv, r + 2.2)


# =========================================================================== przejścia
def kanal_i_brod(s, K, Z):
    """Dodatki przejść z taflą: łódki na Kanale Oazy w kulisach, tataraki i kwiaty na brzegach (≤ 1,6 w polu gry),
    kryształki soli i kamyki przy Solnym Brodzie."""
    rnd = K.rnd_przejscia
    t = K.przejscia["kanal_oazy"]
    uc = (t["u_od"] + t["u_do"]) / 2.0
    with s.grupa("Przejscia/KanalOazy"):
        lodka(s, rnd, (uc, Y_WODA - 0.25, 45.5), 1.0, 8.0)
        lodka(s, rnd, (uc, Y_WODA - 0.25, -50.0), 0.85, 170.0)
    for i in range(26):
        u = rnd.choice((t["u_od"] + 0.6, t["u_do"] - 0.6)) + rnd.uniform(-0.5, 0.5)
        v = rnd.uniform(-36.0, 36.0)
        if abs(v) < 8.0:
            continue

        def bud(u=u, v=v, i=i):
            with s.grupa("Przejscia/KanalOazy"):
                if i % 3 == 0:
                    rosliny.kwiatki(s, rnd, (u, 0.05, v), n=3, k=rnd.uniform(0.8, 1.1))
                else:
                    rosliny.trawa(s, rnd, (u, 0.05, v), rnd.uniform(0.9, 1.3))
        postaw(s, Z, bud)
    t = K.przejscia["solny_brod"]
    for i in range(30):                                        # brzeg piasku: trawa; brzeg kryształów: kryształy
        za = i % 2 == 0
        u = (t["u_do"] - 0.2 + rnd.uniform(-0.6, 1.0)) if za else (t["u_od"] - 0.2 + rnd.uniform(-0.8, 0.6))
        v = rnd.uniform(-36.0, 36.0)
        if abs(v) < 9.0:
            continue

        def bud(u=u, v=v, za=za):
            with s.grupa("Przejscia/SolnyBrod"):
                if za:
                    rosliny.krysztal_soli(s, rnd, (u, 0.0, v), rnd.uniform(0.5, 1.0), n=3)
                else:
                    rosliny.trawa(s, rnd, (u, 0.05, v), rnd.uniform(0.9, 1.4))
        postaw(s, Z, bud)


def skalny_luk(s, K, Z=None):
    """Skalny Łuk (u 3300–3316) według przepisu skilla budowanie-map: półelipsa z 9 segmentów (rozpiętość 41, wznios
    spodu ok. 13,6 → 0,33; spód nad całym otwarciem ≥ 12, zwornik ≥ 2 st pod torem kamery — wznios dobierany próbą na
    zasadach), segmenty grubsze i szersze u stóp, kremowa polewa i krople lukru od strony nadchodzącego; stopy wrastają
    w NIERÓWNE filary z przesuniętych warstw (lewy 4 warstwy, prawy 5) z nawisem i wspornikiem, u stóp rumosz; od
    filarów ku ścianom skrzydła skał — lewe niższe (nad nim widać Pastelową Piramidę), prawe rośnie schodkami."""
    t = K.przejscia["skalny_luk"]
    rnd = K.rnd_przejscia
    uc = (t["u_od"] + t["u_do"]) / 2.0
    fil = {-1: ((7.2, 3.2, "pu_koral"), (7.0, 2.6, "pu_ochra"), (6.8, 2.4, "pu_koral_jasny"), (7.6, 2.2, "pu_lila")),
           1: ((7.2, 3.0, "pu_koral"), (7.0, 2.8, "pu_lila"), (6.8, 2.4, "pu_ochra"), (7.4, 2.4, "pu_koral_jasny"), (7.8, 2.2, "pu_ochra_jasna"))}
    with s.grupa("Przejscia/SkalnyLuk"):
        for zn in (-1, 1):
            struktury.filar_luku(s, rnd, uc, zn * 22.4, zn, fil[zn])
            v = 26.6
            k = 0
            while v < 46.0:
                w = rnd.uniform(4.0, 5.4)
                if zn < 0:
                    h = rnd.uniform(5.6, 7.4) if v < 38.0 else rnd.uniform(7.0, 9.0)
                else:
                    h = min(13.0, 6.4 + 0.3 * (v - 26.0) + rnd.uniform(-0.8, 0.8))
                kol = rnd.sample(("pu_koral", "pu_ochra", "pu_lila", "pu_koral_jasny"), 2)
                vv = zn * (v + w / 2.0)
                with s.cechy(kolizja=v < 39.0):
                    s.blok("Skała warstwa", (uc + rnd.uniform(-0.6, 0.6), h * 0.3 - 0.4, vv), (rnd.uniform(8.5, 10.0), h * 0.6 + 0.8, w), kol[0],
                           rot=(0, rnd.uniform(-4, 4), 0))
                with s.cechy(kolizja=False):
                    s.blok("Skała warstwa", (uc + rnd.uniform(-0.4, 0.4), h * 0.8, vv), (rnd.uniform(7.0, 8.4), h * 0.4 + 0.06, w * 0.92), kol[1],
                           rot=(0, rnd.uniform(-6, 6), 0))
                    with s.cechy(cien=False):
                        s.blok("Skała czapa", (uc, h + 0.2, vv), (7.6, 0.5, w * 0.98), "pu_smietana", rot=(0, rnd.uniform(-6, 6), 0))
                        if k % 2 == 0:
                            s.kula("Kaktus kula", (uc + rnd.uniform(-2, 2), h + 0.9, vv), rnd.uniform(1.2, 1.8), "pu_mieta")
                v += w * 0.97
                k += 1
        a, b = 20.5, 13.6
        for b in (13.6, 13.2, 12.8, 12.4):
            n0 = len(s.czesci)
            szczyt = struktury.luk_skalny(s, rnd, uc, a=a, y_stopa=5.0, b=b)
            if Z is None or Z.ok(s, n0):
                break
            del s.czesci[n0:]
        K.luk_wznios = b
        with s.cechy(kolizja=False, cien=False):
            for vv, d in ((3.5, 1.6), (9.5, 1.1)):
                y = 5.0 + b * math.sqrt(1.0 - (vv / a) ** 2) + 2.7 + 0.7
                s.kula("Kaktus kula", (uc + rnd.uniform(-1.0, 1.0), y + d * 0.3, vv), d, "pu_mieta")
            s.kula("Kwiat kaktusa", (uc, szczyt + 1.25, 3.5), 0.6, "pu_rozowy")
    for zn in (-1, 1):
        for v in range(18, 47, 4):
            K.zajmij(uc, zn * v, 5.2)


def schody_swiatyni(s, K):
    """Schody Świątyni (u 3508–3524): mur z piaskowca 7–9 wys. od |v| 14,6 ku ścianom i w kulisy, z turkusowo-kremowym
    gzymsem i koralowym pasem kafli; w otwarciu niski próg (0,4) z rampami i rombami; przy krawędziach otwarcia po dwie
    kolumny; po froncie muru (od strony wąwozu) schodki."""
    t = K.przejscia["schody_swiatyni"]
    rnd = K.rnd_przejscia
    o2 = t["otwarcie"][1]
    uc = (t["u_od"] + t["u_do"]) / 2.0
    with s.grupa("Przejscia/SchodySwiatyni"):
        for zn in (-1, 1):
            v = o2 + 0.6
            k = 0
            while v < 46.0:
                w = rnd.uniform(4.0, 5.2)
                h = rnd.uniform(7.0, 9.0) if v < 38.0 else rnd.uniform(8.0, 11.0)
                dl = rnd.uniform(9.4, 10.8)
                vv = zn * (v + w / 2.0)
                with s.cechy(kolizja=v < 39.0):
                    s.blok("Mur świątyni", (uc + rnd.uniform(-0.3, 0.3), h / 2.0 - 0.4, vv), (dl, h + 0.8, w), rnd.choice(PIASKOWIEC),
                           rot=(0, rnd.uniform(-3, 3), 0))
                with s.cechy(kolizja=False, cien=False):
                    s.blok("Gzyms", (uc, h + 0.25, vv), (dl + 0.8, 0.5, w + 0.1), "pu_turkus" if k % 2 == 0 else "pu_smietana")
                    s.blok("Pas kafli", (uc - dl / 2.0 - 0.12, h * 0.6, vv), (0.3, 0.9, w * 0.86), "pu_koral" if k % 2 else "pu_turkus_jasny")
                v += w * 0.97
                k += 1
            with s.cechy(kolizja=False):
                for i in range(5):
                    hi = 1.1 * (i + 1)
                    s.blok("Schody stopień", (t["u_od"] - 0.9, hi / 2.0, zn * (20.0 + 1.9 * i)), (2.2, hi, 1.9),
                           "pu_kafel_krem" if i % 2 else "pu_ochra_jasna")
            for du in (-6.6, 6.6):
                kolumna(s, rnd, (uc + du, 0.0, zn * (o2 + 2.4)), 1.0, stoi=True)
        with s.cechy(cien=False):
            s.blok("Próg", (uc, 0.2, 0.0), (8.0, 0.4, 2 * o2 - 0.6), "pu_kafel_krem")
            for zn in (-1, 1):
                s.klin("Próg rampa", (uc + zn * 5.0, 0.2, 0.0), (2 * o2 - 0.6, 0.4, 2.0), "pu_ochra_jasna", rot=(0, -90 * zn, 0))
        with s.cechy(kolizja=False, cien=False):
            for vv in (-10.5, -7.0, 7.0, 10.5):
                s.blok("Kafel", (uc, 0.43, vv), (1.8, 0.05, 1.8), "pu_turkus" if abs(vv) > 8 else "pu_rozowy", rot=(0, 45, 0))
    for zn in (-1, 1):
        for v in range(16, 47, 4):
            K.zajmij(uc, zn * v, 5.6)


def brama_kotow(s, K):
    """Brama Kotów (u 3624–3640): dwa posągi siedzących kotów (ok. 12,4) przy krawędziach otwarcia, twarzą do
    nadchodzącego; od posągów ku ścianom niski murek 1,2 z lukrem, w kulisach wyższe resztki muru."""
    t = K.przejscia["brama_kotow"]
    rnd = K.rnd_przejscia
    uc = (t["u_od"] + t["u_do"]) / 2.0
    with s.grupa("Punkty/PosagiKotow"):
        for pu, pv in t["posagi"]:
            zn = 1 if pv > 0 else -1
            posag_kota(s, rnd, (pu, 0.0, pv), 1.0, 180.0)
            # cokół dwustopniowy (dolny stopień dłuższy wzdłuż pasa — w poprzek ogranicza go otwarcie przejścia) z gzymsem
            s.blok("Posąg cokół", (pu, 0.45, pv + zn * 0.1), (6.4, 0.8, 4.1), "pu_herbatnik")
            with s.cechy(kolizja=False, cien=False):
                s.blok("Posąg gzyms", (pu, 2.02, pv + zn * 0.1), (4.5, 0.3, 4.2), "pu_smietana")
                # para nie-kopia: lewy kot trzyma berło ze złotym słońcem, prawy pilnuje turkusowej kuli na postumencie
                if zn < 0:
                    s.walec("Posąg berło", (pu - 1.9, 5.4, pv + zn * 2.6), 0.22, 9.2, "pu_karmel", os="y")
                    s.walec("Posąg słońce", (pu - 1.9, 10.6, pv + zn * 2.6), 1.3, 0.35, "pu_zloto", os="x")
                    s.kula("Posąg słońce", (pu - 2.1, 10.6, pv + zn * 2.6), 1.0, "pu_zolty")
                else:
                    s.walec("Posąg postument", (pu - 2.2, 1.2, pv + zn * 2.7), 0.8, 2.4, "pu_kafel_krem", os="y")
                    s.walec("Posąg postument", (pu - 2.2, 2.5, pv + zn * 2.7), 1.0, 0.3, "pu_turkus", os="y")
                    s.kula("Posąg kula", (pu - 2.2, 3.5, pv + zn * 2.7), 1.9, "pu_turkus_jasny")
                rosliny.kwiatki(s, rnd, (pu - 3.9, 0.0, pv + zn * 1.0), "pu_rozowy")
            lampion(s, (pu - 4.2, 0.0, pv + zn * 3.4), 3.6)
            K.zajmij(pu, pv, 3.4)
            K.zajmij(pu - 3.6, pv + zn * 2.6, 2.2)
    with s.grupa("Przejscia/BramaKotow"):
        for zn in (-1, 1):
            murek(s, rnd, uc, 18.6, 38.0, zn, 1.2)
            v = 38.4
            while v < 46.0:
                w = rnd.uniform(3.4, 4.4)
                h = rnd.uniform(4.0, 7.0)
                with s.cechy(kolizja=False):
                    s.blok("Mur świątyni", (uc + rnd.uniform(-0.3, 0.3), h / 2.0 - 0.3, zn * (v + w / 2.0)), (2.6, h + 0.6, w),
                           rnd.choice(PIASKOWIEC), rot=(0, rnd.uniform(-4, 4), 0))
                    with s.cechy(cien=False):
                        s.blok("Gzyms", (uc, h + 0.2, zn * (v + w / 2.0)), (3.0, 0.4, w), "pu_turkus")
                v += w * 0.97
            for v in range(20, 46, 4):
                K.zajmij(uc, zn * v, 2.2)


# =========================================================================== przegródki kojców
def kojce(s, K, Z):
    """Granice trzech kojców w każdej przegrodzie (u = początek + 64 i + 128): niskie ozdobne przegródki od |v| 12,5 do
    35,5 (przerwa 25 na środku — Trakt i przejście) i pasiasty słupek z proporczykiem na końcu od strony Traktu.
    Rolling Dunes: murki z herbatników; Whirl Flats: rządki kryształków soli; Cactus Canyon: rządki kaktusów-kulek
    i koralowych kamieni. Wszystko ≤ 1,3 poza słupkami (stoją ≥ 14 od węzłów). Zwraca liczbę elementów."""
    rnd = K.rnd_kojce
    n = 0
    slupki = {"kulnica": ("pu_czerwien", "pu_biel"), "wirowisko": ("pu_sol_roz_ciemny", "pu_biel"), "wawoz": ("pu_mieta", "pu_biel")}
    for q in K.P["przegrody"]:
        if len(q.get("pod", [])) != 3:
            continue
        for u in (q["u_od"] + 64.0, q["u_od"] + 128.0):
            for zn in (-1, 1):
                v = 13.6
                k = 0
                while v < 35.4:
                    dl = rnd.uniform(2.3, 3.0)
                    vc = zn * (v + dl / 2.0)
                    if K.wolne(u, vc, 1.3):
                        def bud(u=u, vc=vc, dl=dl, k=k, q=q):
                            with s.grupa("Kojce/%s" % q["id"]), s.cechy(kolizja=False):
                                if q["id"] == "kulnica":
                                    s.blok("Murek", (u + rnd.uniform(-0.2, 0.2), 0.5 - 0.04 * (k % 2), vc), (1.3, 1.0 - 0.08 * (k % 2), dl - 0.15),
                                           "pu_herbatnik" if k % 2 else "pu_herbatnik_jasny", rot=(0, rnd.uniform(-4, 4), 0))
                                    if k % 2 == 0:
                                        with s.cechy(cien=False):
                                            s.blok("Murek lukier", (u, 1.06, vc), (1.45, 0.14, dl * 0.8), "pu_smietana")
                                elif q["id"] == "wirowisko":
                                    for j in (-1, 1):
                                        h = rnd.uniform(0.6, 1.2)
                                        g = rnd.uniform(0.6, 0.9)
                                        s.blok("Kryształ soli", (u + rnd.uniform(-0.3, 0.3), h / 2.0 - 0.1, vc + j * dl * 0.25), (g, h + 0.2, g),
                                               rnd.choice(("pu_krysztal", "pu_krysztal_ciemny", "pu_krysztal_jasny")),
                                               rot=(rnd.uniform(-10, 10), 45, rnd.uniform(-10, 10)))
                                else:
                                    d = rnd.uniform(1.0, 1.5)
                                    s.kula("Kaktus kula", (u + rnd.uniform(-0.2, 0.2), d * 0.36, vc - dl * 0.22), d,
                                           rnd.choice(("pu_mieta", "pu_mieta_jasna")))
                                    d2 = rnd.uniform(0.8, 1.2)
                                    s.kula("Kamyk", (u + rnd.uniform(-0.2, 0.2), d2 * 0.3, vc + dl * 0.26), d2, rnd.choice(("pu_koral", "pu_lila_jasna")))
                                    if k % 3 == 0:
                                        with s.cechy(cien=False):
                                            s.kula("Kwiat kaktusa", (u, d * 0.86, vc - dl * 0.22), 0.4, "pu_rozowy")
                        if postaw(s, Z, bud):
                            n += 1
                    v += dl
                    k += 1

                def bud_slupek(u=u, zn=zn, q=q):
                    with s.grupa("Kojce/%s" % q["id"]):
                        h = slupek_pasiasty(s, (u, 0.0, zn * 12.6), 4.4, 0.34, slupki[q["id"]])
                        with s.cechy(kolizja=False, cien=False):
                            s.blok("Proporczyk", (u + 0.6, h - 1.4, zn * 12.6), (1.1, 0.75, 0.08), rnd.choice(FLAGI))
                if postaw(s, Z, bud_slupek):
                    n += 1
                for vv in range(13, 36, 3):
                    K.zajmij(u, zn * vv, 1.6)
    return n


# =========================================================================== domy potworów
def domy(s, K, Z):
    """Dom każdej strefy w punktach z planu (pod ścianą, |v| = 34): Scarab Roller — nora w kopczyku piasku ze stosem
    kul piasku; Sandwhirl — płaski krąg wiru z kryształkami soli; Thorntail Scorpion — nora pod płaską skałą-plackiem
    z kaktusem-kulką; Sandstone Sphinx — cokół z piaskowca ze schodkiem (siada na nim jak posąg). Niskie (≤ 1,5),
    stawiane przez zasady (postaw); gdyby dom łamał zasady, zostaje sam płaski otwór."""
    rnd = K.rnd_domy
    for st in K.strefy:
        for i, (u, v) in enumerate(st["dom"]["pts"]):
            zn = 1 if v > 0 else -1

            def bud(st=st, u=u, v=v, zn=zn, i=i):
                with s.grupa("Domy/%s/%d" % (st["id"], i + 1)):
                    if st["potwor"] == "Scarab Roller":
                        with s.cechy(kolizja=False, cien=False):
                            krazek(s, "Jama otwór", u, 0.34, v - zn * 0.9, 1.3, 0.06, "pu_jama", ry=0.0)
                        with s.cechy(kolizja=False):
                            s.kula("Kopczyk", (u, -0.6, v + zn * 1.2), 4.2, "pu_piasek_cien")
                            for du, d in ((-2.6, 1.3), (-1.7, 1.0), (2.5, 1.35), (3.3, 0.9)):
                                s.kula("Kula piasku", (u + du, d * 0.46, v + zn * rnd.uniform(-0.2, 0.9)), d, rnd.choice(("pu_piasek_cien", "pu_piasek_ciemny")))
                            with s.cechy(cien=False):
                                s.kula("Kwiatek pustyni", (u + 2.5, 1.3, v + zn * 0.4), 0.34, "pu_rozowy")
                    elif st["potwor"] == "Sandwhirl":
                        with s.cechy(kolizja=False, cien=False):
                            for r, y, kol in ((3.0, 0.25, "pu_piasek_ciemny"), (2.2, 0.30, "pu_piasek_jasny"), (1.4, 0.35, "pu_piasek_ciemny"), (0.6, 0.40, "pu_piasek_jasny")):
                                krazek(s, "Krąg wiru", u, y, v, r, 0.1, kol, ry=0.0)
                        for a in (0, 75, -75):                       # kryształki od strony ściany — poza placem walki r 12
                            aa = math.radians(zn * 90 + a + rnd.uniform(-8, 8))
                            rosliny.krysztal_soli(s, rnd, (u + 3.3 * math.cos(aa), 0.0, v + 3.3 * math.sin(aa)), 0.36, n=2)
                    elif st["potwor"] == "Thorntail Scorpion":
                        with s.cechy(kolizja=False, cien=False):
                            krazek(s, "Jama otwór", u, 0.34, v - zn * 1.3, 1.3, 0.06, "pu_jama", ry=0.0)
                        with s.cechy(kolizja=False):
                            for du in (-1.6, 1.6):
                                s.kula("Kamyk", (u + du, 0.35, v + zn * 0.6), 1.1, "pu_lila_jasna")
                            s.walec("Skała placek", (u, 1.0, v + zn * 0.5), 2.6, 0.5, "pu_koral", os="y", rot=(4, 20, 0))
                            s.walec("Skała placek", (u, 1.3, v + zn * 0.6), 2.0, 0.3, "pu_smietana", os="y", rot=(4, 50, 0))
                            rosliny.kaktus_kulka(s, rnd, (u + 3.2, 0.0, v + zn * 0.8), 0.55, male=1)
                    else:
                        s.blok("Cokół Sfinksa", (u, 0.55, v), (6.0, 1.1, 4.6), "pu_ochra_jasna")
                        with s.cechy(kolizja=False, cien=False):
                            s.blok("Cokół Sfinksa", (u, 0.3, v - zn * 3.0), (4.0, 0.6, 1.6), "pu_kafel_krem")
                            s.blok("Cokół pas", (u, 1.0, v), (6.1, 0.3, 4.7), "pu_turkus")
                            for du in (-2.5, 2.5):
                                s.kula("Cokół gałka", (u + du, 1.4, v - zn * 1.8), 0.7, "pu_zloto")
            if not postaw(s, Z, bud):
                with s.grupa("Domy/%s/%d" % (st["id"], i + 1)), s.cechy(kolizja=False, cien=False):
                    krazek(s, "Jama otwór", u, 0.34, v, 1.2, 0.06, "pu_jama", ry=0.0)
            K.zajmij(u, v, 4.2)


# =========================================================================== zagrody: brzeg, kępy, płotek, znak
def zagrody(s, K, Z):
    """Wykończenie zagród walki (przepis skilla budowanie-map; krążki kładzie teren.polanki). Wszystko stoi POZA
    placami walki r 12 (plac zostaje pusty): na brzegu płatów — 13,2 od węzłów — pierścień pralinek co 7–9 st (kule
    i makaroniki na przemian, ≤ 1,2) z przerwami ok. 10 st tam, gdzie wchodzi Trakt; 4–5 kęp (≤ 1,5) w pasie 15–22 od
    węzłów albo w środku zagrody przy Trakcie; poza brzegiem, pod ścianą po stronie dalszej od Traktu, płotek z 5
    słupków-cukierków ze sznurem (wierzch 1,45) zakończony znakiem zagrody (7–9 wys., każda zagroda inny: totem /
    chorągiew / tarcza z godłem potwora). Zwraca liczby."""
    from swiat.pustynia_pas.kontekst import na_sciezce, v_sciezki
    rnd = K.rnd_kojce
    stat = {"pralinki": 0, "kepy": 0, "slupki": 0, "znaki": 0}
    kol_pr = {"kulnica": ("pu_herbatnik", "pu_smietana", "pu_koral_jasny", "pu_herbatnik_jasny"),
              "wirowisko": ("pu_krysztal", "pu_krysztal_jasny"),
              "wawoz": ("pu_lila_jasna", "pu_smietana", "pu_ochra_jasna", "pu_mieta_jasna")}
    kol_pl = {"kulnica": ("pu_czerwien", "pu_biel"), "wirowisko": ("pu_sol_roz_ciemny", "pu_biel"), "wawoz": ("pu_mieta", "pu_biel")}
    typ0 = {"kulnica": 0, "wirowisko": 1, "wawoz": 2}
    nr_w = {}
    for st in K.strefy:
        platy = getattr(K, "zagrody", {}).get(st["id"])
        if not platy:
            continue
        pb = st["podbiom"]
        cu, cv = st["srodek"]
        g = "Zagrody/%s" % st["id"]
        wezly = platy[1:]

        def poza(u, v, zapas):
            return all(math.hypot(u - qu, v - qv) >= qr + zapas for qu, qv, qr in wezly)
        # --- krawężnik: niski murek (1,0) w dwa kolory na obrysie koniczyny — krawędź zagrody widać z oczu gracza
        k_kr = {"kulnica": ("pu_piasek_brzeg", "pu_smietana"), "wirowisko": ("pu_sol_brzeg", "pu_krysztal_jasny"),
                "wawoz": ("pu_koral_brzeg", "pu_smietana")}[pb]
        kraw = []
        for pu, pv, r in wezly:
            rr = r + 1.05
            nseg = max(8, int(round(2 * math.pi * rr / 4.1)))
            da = 2 * math.pi / nseg
            for j in range(nseg):
                a = (j + 0.5) * da
                u, v = pu + rr * math.cos(a), pv + rr * math.sin(a)
                if any(math.hypot(u - qu, v - qv) < qr + 1.0 for qu, qv, qr in platy if (qu, qv) != (pu, pv)):
                    continue
                if abs(v) > 37.2 or (na_sciezce(u) and abs(v - v_sciezki(u)) < 6.4) or not K.wolne(u, v, 0.5):
                    continue

                def bud(u=u, v=v, a=a, dl=2 * rr * math.sin(da / 2.0) + 0.15, j=j):
                    with s.grupa(g + "/Krawedz"), s.cechy(kolizja=False, cien=False):
                        s.blok("Krawężnik", (u, 0.5 + 0.04 * (j % 2), v), (dl, 1.0 + 0.08 * (j % 2), 1.1 + 0.08 * (j % 2)), k_kr[j % 2], rot=(0, 90.0 - math.degrees(a), 0))
                if postaw(s, Z, bud):
                    kraw.append((u, v))
        stat["krawedz"] = stat.get("krawedz", 0) + len(kraw)
        # --- pralinki na krawężniku
        i = 0
        for pu, pv, r in wezly:
            rr = r + 1.05
            krok = rnd.uniform(6.8, 8.8) / rr
            a = rnd.uniform(0, krok)
            while a < 2 * math.pi - krok * 0.5:
                u, v = pu + rr * math.cos(a), pv + rr * math.sin(a)
                a += krok * rnd.uniform(0.9, 1.1)
                if math.hypot(u - cu, v - cv) < 13.0 or any(math.hypot(u - qu, v - qv) < qr + 0.45 for qu, qv, qr in wezly if (qu, qv) != (pu, pv)):
                    continue
                if abs(v) > 35.3 or (na_sciezce(u) and abs(v - v_sciezki(u)) < 5.2) or not K.wolne(u, v, 0.9):
                    continue

                def bud(u=u, v=v, i=i):
                    with s.grupa(g + "/Brzeg"), s.cechy(kolizja=False, cien=False):
                        if pb == "wirowisko":                  # zagroda kryształów: kryształy zamiast kolorowych kulek
                            rosliny.krysztal_soli(s, rnd, (u, 0.8, v), 0.55, n=2)
                        else:
                            struktury.pralinka(s, rnd, (u, 1.0, v), i, kol_pr[pb], k=1.35)
                if postaw(s, Z, bud):
                    K.zajmij(u, v, 0.8)
                    i += 1
        stat["pralinki"] += i
        # --- kępy: poza placami (≥ 12,6 od węzłów) i poza stopniami brzegu
        wybrane = []
        for _ in range(260):
            if len(wybrane) >= 5:
                break
            u, v = rnd.uniform(cu - 31.0, cu + 31.0), rnd.uniform(-34.8, 34.8)
            d = K.min_pole("d_wezel", u, v, 1.2)
            if not 12.6 <= d <= 22.0 or any(math.hypot(u - a_, v - b_) < 9.0 for a_, b_ in wybrane):
                continue
            if not (poza(u, v, 2.6) or math.hypot(u - cu, v - cv) < 7.5):
                continue
            if not K.miejsce_ok(u, v, 1.3, 1.35, sciezka_zapas=1.0):
                continue

            def bud(u=u, v=v):
                with s.grupa(g + "/Kepy"):
                    struktury.kepa(s, rnd, (u, y_gruntu(K, u, v), v), pb)
            if postaw(s, Z, bud):
                K.zajmij(u, v, 1.4)
                wybrane.append((u, v))
        stat["kepy"] += len(wybrane)
        # --- znak zagrody i płotek pod ścianą, poza brzegiem i placami
        nr = nr_w.get(pb, 0)
        nr_w[pb] = nr + 1
        typ = (typ0[pb] + nr) % 3
        zn0 = -1 if v_sciezki(cu) > 0 else 1
        stoi = False
        for zn in (zn0, -zn0):
            for su, odl_u, odl_v in [(q_, a_, b_) for q_ in (-zn, zn) for a_, b_ in ((27.8, 32.6), (30.2, 32.8), (25.4, 33.0), (31.6, 30.6), (22.6, 33.2), (33.0, 27.5), (19.5, 33.4))]:
                zu, zv = cu + su * odl_u, zn * odl_v
                if stoi or not poza(zu, zv, 3.7) or not K.miejsce_ok(zu, zv, 2.6, 13.0, kolizja=True):
                    continue

                def bud(zu=zu, zv=zv, zn=zn):
                    with s.grupa(g + "/Znak"), s.uklad(pos=(zu, 0.0, zv), skala=1.4):      # 1,4× — czytelny w sylwetce (10–13 wys.)
                        struktury.znak_zagrody(s, rnd, (0.0, 0.0, 0.0), typ, pb, ku=-zn)
                if not postaw(s, Z, bud):
                    continue
                stoi = True
                K.zajmij(zu, zv, 3.0)
                stat["znaki"] += 1
                slupki = []
                for j in range(5):
                    pu, pv = cu + su * (23.6 - 3.1 * j), zn * 34.8
                    if poza(pu, pv, 2.0) and K.min_pole("d_wezel", pu, pv, 0.5) >= 12.3 and K.wolne(pu, pv, 0.7):
                        slupki.append((pu, pv))
                    elif slupki:
                        break
                if len(slupki) >= 2:
                    def bud_p(slupki=slupki):
                        with s.grupa(g + "/Plotek"):
                            struktury.plotek(s, slupki, kol_pl[pb])
                    if postaw(s, Z, bud_p):
                        for pu, pv in slupki:
                            K.zajmij(pu, pv, 0.8)
                        stat["slupki"] += len(slupki)
        for u, v in kraw:
            K.zajmij(u, v, 0.8)
        # --- wysokie kępy tuż za krawężnikiem (2,8–4,6 wys.) — sylwetka zagrody z oczu gracza; poza placami walki
        wys_k = []
        for _ in range(500):
            if len(wys_k) >= 5:
                break
            pu, pv, r = wezly[rnd.randrange(len(wezly))]
            a = rnd.uniform(0, 2 * math.pi)
            d = r + rnd.uniform(2.9, 4.6)
            u, v = pu + d * math.cos(a), pv + d * math.sin(a)
            if abs(v) > 35.4 or not poza(u, v, 2.7) or math.hypot(u - cu, v - cv) < 15.5:
                continue
            if any(math.hypot(u - a_, v - b_) < 8.0 for a_, b_ in wys_k):
                continue
            if not K.miejsce_ok(u, v, 1.5, 4.8, sciezka_zapas=1.6):
                continue

            def bud(u=u, v=v):
                with s.grupa(g + "/KepyWysokie"):
                    struktury.kepa_wysoka(s, rnd, (u, y_gruntu(K, u, v), v), pb)
            if postaw(s, Z, bud):
                K.zajmij(u, v, 1.6)
                wys_k.append((u, v))
        stat["kepy_wysokie"] = stat.get("kepy_wysokie", 0) + len(wys_k)
    return stat


# =========================================================================== rekwizyty przegród
KRYSZTALY_SRODEK_V = 20.0  # Whirl Flats: bez kryształów bliżej osi (Paweł 17.12)


def _rozstaw(s, K, Z, rnd, grupa, ile, zakres_u, r, wys, bud, kolizja=False, sciany=False, zapas=0.8, proby=14):
    """Rozstaw `ile` rzeczy w polu gry przegrody: miejsce z K.miejsce_ok (plac walki, Trakt, pętle, otwarcia, tafle,
    zajęte), potem zasady na częściach (postaw). sciany=True → tylko pod ścianami (|v| 26–35). Zwraca liczbę."""
    n = 0
    for _ in range(ile * proby):
        if n >= ile:
            break
        u = rnd.uniform(zakres_u[0] + r, zakres_u[1] - r)
        v = rnd.choice((-1, 1)) * rnd.uniform(25.0, 35.2 - min(r, 3.0)) if sciany else rnd.uniform(-35.0 + min(r, 3.0), 35.0 - min(r, 3.0))
        if not K.miejsce_ok(u, v, r, wys, kolizja=kolizja, sciezka_zapas=zapas):
            continue

        def b(u=u, v=v):
            with s.grupa(grupa):
                bud((u, y_gruntu(K, u, v), v))
        if postaw(s, Z, b):
            K.zajmij(u, v, r)
            n += 1
    return n


def ozdoby(s, K, Z):
    """Rekwizyty przegród. Zwraca liczby na przegrodę."""
    rnd = K.rnd_przegrody
    stat = {}
    R = rosliny

    def q(nazwa):
        x = K.przegrody[nazwa]
        return (x["u_od"] + 1.0, x["u_do"] - 1.0)

    # --- Oaza Przybycia (od u 2846: wcześniej stoją drobiazgi Dżungli)
    zu = (941.0 + D, 1000.0 + D)
    g = "Ozdoby/wejscie"
    n = _rozstaw(s, K, Z, rnd, g, 10, zu, 0.8, 0.9, lambda p: R.kwiatki(s, rnd, p))
    n += _rozstaw(s, K, Z, rnd, g, 14, zu, 0.5, 1.2, lambda p: R.trawa(s, rnd, p, rnd.uniform(0.8, 1.3)))
    n += _rozstaw(s, K, Z, rnd, g, 4, zu, 1.2, 1.3, lambda p: R.kaktus_kulka(s, rnd, p, 0.6))
    n += _rozstaw(s, K, Z, rnd, g, 3, zu, 2.2, 14.0, lambda p: R.palma(s, rnd, p, rnd.uniform(0.8, 1.0), rnd.uniform(0, 360)),
                  kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 6, zu, 0.8, 0.5, lambda p: R.kamyki(s, rnd, p, 3))
    stat["wejscie"] = n
    # --- Rolling Dunes
    zu = q("kulnica")
    g = "Ozdoby/kulnica"
    n = _rozstaw(s, K, Z, rnd, g, 12, zu, 2.6, 3.0, lambda p: R.kula_piasku(s, rnd, p, rnd.uniform(2.1, 3.1)))
    n += _rozstaw(s, K, Z, rnd, g, 18, zu, 1.0, 1.35, lambda p: R.kula_piasku(s, rnd, p, rnd.uniform(0.8, 1.3), kwiatki_=rnd.random() < 0.4,
                                                                               slad=rnd.random() < 0.5))
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 2.2, 7.0, lambda p: R.kaktus_kolumnowy(s, rnd, p, rnd.uniform(0.8, 1.15), rnd.uniform(0, 360)),
                  kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 10, zu, 1.3, 1.35, lambda p: R.kaktus_kulka(s, rnd, p, rnd.uniform(0.45, 0.6)))
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 3.4, 2.4, lambda p: R.beza(s, rnd, p, rnd.uniform(2.6, 3.6), rnd.uniform(1.5, 2.4), "pu_piasek"),
                  sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 6, zu, 2.2, 2.6, lambda p: R.glaz_okragly(s, rnd, p, rnd.uniform(0.6, 0.95)), sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 14, zu, 1.0, 1.3, lambda p: R.krzaczek(s, rnd, p, rnd.uniform(0.7, 1.0), owoce=rnd.random() < 0.3))
    n += _rozstaw(s, K, Z, rnd, g, 14, zu, 0.8, 0.9, lambda p: R.kwiatki(s, rnd, p))
    n += _rozstaw(s, K, Z, rnd, g, 14, zu, 0.5, 1.2, lambda p: R.trawa(s, rnd, p, rnd.uniform(0.7, 1.1), kolory=R.SUCHE))
    stat["kulnica"] = n
    # --- Whirl Flats
    zu = q("wirowisko")
    g = "Ozdoby/wirowisko"
    # 16.12 (Paweł: „nie wiem, czym to jest”): jeden temat — różowy piasek i pole kryształów, od wielkich pod ścianą po
    # małe przy zagrodzie. Bez kier, kałuż, pęknięć soli, makaroników i kolorowych kulek; wiry piasku tylko cztery.
    n = _rozstaw(s, K, Z, rnd, g, 16, zu, 2.6, 8.0, lambda p: R.krysztal_soli(s, rnd, p, rnd.uniform(1.7, 2.6), n=5), sciany=True)
    przed = len(s.czesci)
    n += _rozstaw(s, K, Z, rnd, g, 16, zu, 1.6, 4.0, lambda p: R.krysztal_soli(s, rnd, p, rnd.uniform(0.9, 1.3), n=4))
    n += _rozstaw(s, K, Z, rnd, g, 14, zu, 0.9, 1.35, lambda p: R.krysztal_soli(s, rnd, p, rnd.uniform(0.34, 0.42), n=3))
    # 17.12 (Paweł: „usuń różowe kryształy ze środka jednej strefy”): kryształy na środku strefy (|v| < 20) znikają, pod
    # ścianami zostają. Usuwane po rozstawieniu, więc losowanie i zajęte miejsca reszty mapy są takie jak przedtem.
    srodek = [c for c in s.czesci[przed:] if abs(c[4] - K.Z0) < KRYSZTALY_SRODEK_V]
    s.czesci[przed:] = [c for c in s.czesci[przed:] if abs(c[4] - K.Z0) >= KRYSZTALY_SRODEK_V]
    n -= len(srodek) // 2
    n += _rozstaw(s, K, Z, rnd, g, 4, zu, 2.4, 0.46, lambda p: _wir(s, rnd, p[0], p[2]), zapas=1.2)
    stat["wirowisko"] = n
    # --- Cactus Canyon
    zu = q("wawoz")
    g = "Ozdoby/wawoz"
    n = _rozstaw(s, K, Z, rnd, g, 13, zu, 2.2, 7.0, lambda p: R.kaktus_kolumnowy(s, rnd, p, rnd.uniform(0.85, 1.25), rnd.uniform(0, 360),
                                                                                      ramiona=rnd.choice((1, 2, 2, 3))), kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 10, zu, 2.0, 4.6, lambda p: R.opuncja(s, rnd, p, rnd.uniform(0.8, 1.1), rnd.uniform(0, 360)), sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 12, zu, 1.3, 1.35, lambda p: R.kaktus_kulka(s, rnd, p, rnd.uniform(0.45, 0.6)))
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 2.8, 5.3, lambda p: R.skala_tort(s, rnd, p, rnd.uniform(0.6, 1.0)), kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 2.2, 2.6, lambda p: R.glaz_okragly(s, rnd, p, rnd.uniform(0.6, 0.95)), sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 14, zu, 0.8, 0.9, lambda p: R.kwiatki(s, rnd, p))
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 1.0, 1.3, lambda p: R.krzaczek(s, rnd, p, rnd.uniform(0.7, 1.0), owoce=rnd.random() < 0.4))
    n += _rozstaw(s, K, Z, rnd, g, 12, zu, 0.5, 1.2, lambda p: R.trawa(s, rnd, p, rnd.uniform(0.7, 1.1), kolory=("pu_mieta", "pu_mieta_jasna", "pu_palma")))
    n += _rozstaw(s, K, Z, rnd, g, 10, zu, 0.8, 0.5, lambda p: R.kamyki(s, rnd, p, 3))
    stat["wawoz"] = n
    # --- Sphinx Ruins
    zu = q("ruiny")
    g = "Ozdoby/ruiny"
    n = _rozstaw(s, K, Z, rnd, g, 6, zu, 1.6, 9.0, lambda p: kolumna(s, rnd, p, rnd.uniform(0.9, 1.2), True), kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 6, zu, 3.0, 3.8, lambda p: kolumna(s, rnd, p, rnd.uniform(0.9, 1.1), False), kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 3, zu, 1.8, 3.8, lambda p: posag_kota(s, rnd, p, 0.36, rnd.uniform(0, 360), cokol=False,
                                                                           ulamany=rnd.random() < 0.5), sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 7, zu, 1.0, 2.2, lambda p: urna(s, rnd, p, rnd.uniform(0.8, 1.1)), sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 5, zu, 0.9, 1.3, lambda p: urna(s, rnd, p, 0.58))
    n += _rozstaw(s, K, Z, rnd, g, 10, zu, 0.8, 0.9, lambda p: R.kwiatki(s, rnd, p))
    n += _rozstaw(s, K, Z, rnd, g, 12, zu, 0.5, 1.2, lambda p: R.trawa(s, rnd, p, rnd.uniform(0.7, 1.1)))
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 0.8, 0.5, lambda p: R.kamyki(s, rnd, p, 3, 1.0, ("pu_ochra_jasna", "pu_kafel_krem", "pu_koral_jasny")))
    n += _rozstaw(s, K, Z, rnd, g, 4, zu, 1.3, 1.35, lambda p: R.kaktus_kulka(s, rnd, p, 0.55))
    stat["ruiny"] = n
    # --- Hourglass Ring (rogi poza posadzką)
    x = K.przegrody["krag"]
    zu = (x["u_od"] + 1.0, 1846.0 + D)
    g = "Ozdoby/krag"
    n = _rozstaw(s, K, Z, rnd, g, 4, zu, 1.8, 9.0, lambda p: obelisk(s, rnd, p, rnd.uniform(4.5, 6.5), rnd.uniform(0, 90), krysztal=False),
                 kolizja=True, sciany=True)
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 0.8, 0.9, lambda p: R.kwiatki(s, rnd, p, rnd.choice(("pu_lila", "pu_rozowy"))))
    n += _rozstaw(s, K, Z, rnd, g, 8, zu, 0.8, 0.5, lambda p: R.kamyki(s, rnd, p, 3, 1.0, ("pu_lila", "pu_lila_jasna", "pu_smietana")))
    n += _rozstaw(s, K, Z, rnd, g, 5, zu, 1.3, 1.35, lambda p: R.kaktus_kulka(s, rnd, p, 0.58))
    n += _rozstaw(s, K, Z, rnd, g, 5, zu, 1.0, 1.3, lambda p: R.krzaczek(s, rnd, p, rnd.uniform(0.7, 1.0), ("pu_lila_jasna", "pu_koral_jasny")))
    stat["krag"] = n
    return stat


def _wir(s, rnd, u, v):
    """Ślad po Sandwhirlu: wir na piasku z czterech współśrodkowych krążków. 4 części, bez kolizji."""
    with s.cechy(kolizja=False, cien=False):
        r = rnd.uniform(1.8, 2.6)
        for f, y, kol in ((1.0, 0.25, "pu_piasek_ciemny"), (0.74, 0.30, "pu_piasek_jasny"), (0.48, 0.35, "pu_piasek_ciemny"), (0.2, 0.40, "pu_piasek_jasny")):
            krazek(s, "Krąg wiru", u, y, v, r * f, 0.1, kol, ry=0.0)


# =========================================================================== przedbramie, brama do Gór, zapowiedź Gór
def przedbramie(s, K):
    """Przedbramie (strefa spokoju za Kręgiem): ławka, lampiony, skrzynki, bałwanek i pierwsze płaty śniegu spod bramy,
    drogowskaz z płatkiem śniegu (napis wypisuje gra)."""
    rnd = K.rnd_przegrody
    with s.grupa("Przedbramie"):
        with s.cechy(kolizja=True):
            s.blok("Ławka", (1862.0 + D, 1.5, -24.0), (1.8, 0.4, 6.0), "pu_karmel_jasny")
        with s.cechy(kolizja=False):
            for dv in (-2.4, 2.4):
                s.blok("Ławka noga", (1862.0 + D, 0.65, -24.0 + dv), (1.4, 1.3, 0.5), "pu_karmel")
            s.blok("Ławka oparcie", (1862.9 + D, 2.5, -24.0), (0.35, 1.4, 6.0), "pu_turkus_jasny", rot=(0, 0, -8))
        lampion(s, (1866.0 + D, 0.0, -28.0), 4.8)
        lampion(s, (1859.0 + D, 0.0, -10.0), 4.6)
        lampion(s, (1859.0 + D, 0.0, 10.0), 4.6)
        skrzynka(s, rnd, (1866.5 + D, 0.0, 30.0), 1.0, 20.0)
        skrzynka(s, rnd, (1863.6 + D, 0.0, 33.0), 0.85, -12.0)
        with s.cechy(kolizja=False):
            for i, (y, d) in enumerate(((1.0, 2.2), (2.6, 1.6), (3.8, 1.1))):
                s.kula("Bałwanek", (1869.0 + D, y, 22.0), d, "pu_snieg")
            with s.cechy(cien=False):
                s.kula("Bałwanek nos", (1868.45 + D, 3.8, 22.0), 0.3, "pomarancz")
                s.blok("Bałwanek szalik", (1869.0 + D, 3.15, 22.0), (1.3, 0.3, 1.3), "pu_rozowy", rot=(0, 20, 0))
                for u, v, r in ((1870.0, -8.0, 2.6), (1871.5, 9.0, 3.2), (1868.0, 21.0, 2.8), (1871.0, -22.0, 3.4), (1866.0, -15.0, 1.6)):
                    krazek(s, "Płat śniegu", u + D, 0.3, v, r, 0.24, "pu_snieg", ry=rnd.uniform(5, 85))
        with s.cechy(kolizja=True):
            s.walec("Drogowskaz", (1867.0 + D, 2.2, -11.5), 0.25, 4.4, "pu_karmel", os="y")
        with s.cechy(kolizja=False):
            s.blok("Drogowskaz tablica", (1867.0 + D, 3.6, -11.5), (0.25, 1.3, 3.0), "pu_karmel_jasny", rot=(0, 0, 0))
            with s.cechy(cien=False):
                for a in (0, 60, 120):
                    s.blok("Płatek śniegu", (1866.84 + D, 3.6, -11.5), (0.08, 0.9, 0.16), "pu_snieg", rot=(a, 0, 0))
    for u, v, r in ((1862.0, -24.0, 3.2), (1866.0, -28.0, 0.9), (1859.0, -10.0, 0.9), (1859.0, 10.0, 0.9), (1866.5, 30.0, 1.8),
                    (1863.6, 33.0, 1.6), (1869.0, 22.0, 1.6), (1867.0, -11.5, 1.6)):
        K.zajmij(u + D, v, r)


def brama_gor(s, K):
    """Gate to the Peaks (u 3754): mur przez cały pas (aż w kulisy) — przy wrotach piaskowiec, dalej coraz bardziej
    błękitny kamień Gór ze śnieżnymi czapami; dwa filary 14,6 ze śnieżnymi kulami, nadproże z jarzącym się znakiem gór
    i soplami; wrota 16 szer. to OSOBNA grupa „BramaGor/Wrota” (dwa skrzydła z desek z turkusowymi okuciami, z kolizją,
    łańcuch, złota kłódka) — jak bramy poprzednich krain."""
    m = K.miejsca["brama_gor"]
    u = m["u"]
    o1, o2 = m["otwarcie"]
    pol = (o2 - o1) / 2.0
    rnd = K.rnd_punkty
    with s.grupa("BramaGor/Palisada"):
        for zn in (-1, 1):
            v = pol + 2.4
            k = 0
            while v < 45.0:
                w = rnd.uniform(3.0, 3.8)
                h = rnd.uniform(8.6, 11.0)
                t = (v - pol) / 37.0
                kol = rnd.choice(PIASKOWIEC) if rnd.random() > t * 1.5 else rnd.choice(("pu_gora", "pu_gora_lila", "pu_lod"))
                s.blok("Mur bramy", (u + rnd.uniform(-0.2, 0.2), h / 2.0 - 0.4, zn * (v + w / 2.0)), (2.2, h + 0.8, w + 0.1), kol,
                       rot=(0, rnd.uniform(-2, 2), 0))
                with s.cechy(kolizja=False, cien=False):
                    s.blok("Śnieg na murze", (u, h + 0.12, zn * (v + w / 2.0)), (2.6, 0.5, w * 0.94), "pu_snieg")
                    if k % 3 == 1:
                        s.kula("Śnieg na murze", (u - 0.5, h + 0.5, zn * (v + w / 2.0)), 1.5, "pu_snieg")
                v += w * 0.97
                k += 1
            s.blok("Filar bramy", (u, 7.3, zn * (pol + 1.2)), (3.0, 14.6, 2.4), "pu_kafel_krem")
            with s.cechy(kolizja=False):
                s.blok("Filar bramy", (u, 14.9, zn * (pol + 1.2)), (3.6, 0.8, 3.0), "pu_turkus")
                s.kula("Śnieg na murze", (u, 16.3, zn * (pol + 1.2)), 3.0, "pu_snieg")
                s.blok("Filar pas", (u, 5.0, zn * (pol + 1.2)), (3.15, 0.7, 2.55), "pu_turkus_jasny")
                s.blok("Filar cokół", (u, 1.2, zn * (pol + 1.5)), (4.0, 2.2, 2.9), "pu_ochra")
                with s.cechy(cien=False):
                    s.blok("Filar gzyms", (u, 2.5, zn * (pol + 1.6)), (4.4, 0.4, 3.1), "pu_smietana")
                    s.blok("Kryształ lodu", (u, 18.3, zn * (pol + 1.2)), (1.3, 1.3, 1.3), "pu_turkus_jasny", "Neon", rot=(35, 45, 0))
                lampion(s, (u - 2.6, 0.0, zn * (pol + 2.2)), 5.2)
        with s.cechy(kolizja=False):
            s.blok("Nadproże", (u, 13.6, 0.0), (2.6, 1.8, 2 * pol + 5.4), "pu_gora")
            with s.cechy(cien=False):
                s.blok("Śnieg na murze", (u, 14.7, 0.0), (3.3, 0.5, 2 * pol + 4.0), "pu_snieg")
                s.blok("Znak gór", (u - 1.36, 13.6, 0.0), (0.1, 1.5, 1.5), "pu_turkus_jasny", "Neon", rot=(45, 0, 0))
                for zz in (-2.4, 2.4):
                    s.blok("Znak gór", (u - 1.36, 13.3, zz), (0.1, 1.0, 1.0), "pu_snieg", rot=(45, 0, 0))
                for zz in (-5.5, -3.6, -1.2, 1.4, 3.8, 5.9):
                    h = rnd.uniform(0.8, 1.6)
                    s.blok("Sopel", (u - 0.9, 12.7 - h / 2.0, zz), (0.4, h, 0.4), "pu_lod", rot=(0, 45, 0))
    with s.grupa("BramaGor/Wrota"):
        for zn in (-1, 1):
            c = zn * (pol - 0.05) / 2.0
            s.blok("Wrota belka", (u, 4.7, c), (0.8, 9.4, pol - 0.15), "pu_karmel_jasny")
            with s.cechy(kolizja=False):
                for y in (2.2, 7.2):
                    s.blok("Wrota okucie", (u - 0.45, y, c), (0.2, 0.7, pol - 0.4), "pu_turkus")
                with s.cechy(cien=False):
                    for dz in (-2.0, 0.0, 2.0):
                        s.blok("Wrota szpara", (u - 0.42, 4.7, c + dz), (0.06, 9.0, 0.16), "pu_karmel")
        with s.cechy(kolizja=False):
            for k, vv in enumerate((-2.7, -0.9, 0.9, 2.7)):
                s.blok("Łańcuch", (u - 0.75, 5.0 - 0.35 * math.cos(vv), vv), (0.5, 0.55, 1.9), "pu_turkus_gleboki", rot=(0 if k % 2 else 90, 0, 0))
            s.blok("Kłódka", (u - 1.0, 4.0, 0.0), (0.9, 2.8, 2.6), "pu_zloto")
            s.blok("Kłódka kabłąk", (u - 1.0, 5.9, 0.0), (0.4, 1.3, 1.6), "pu_turkus_gleboki")
            with s.cechy(cien=False):
                s.blok("Kłódka dziurka", (u - 1.5, 3.7, 0.0), (0.1, 1.1, 0.55), "pu_karmel_ciemny")
    K.zajmij(u, 0, pol + 2)


def zapowiedz_gor(s, K, Z):
    """Za bramą (u 3756–3786, osobna grupa ZapowiedzGor — do usunięcia, gdy powstaną Góry): śnieg, szczyty jak rożki
    lodów, sosenki-gałki, śnieżne zaspy (bezy), lodowe kryształy; niewidzialna ściana na u 3785, żeby przez wrota nie
    było widać pustki. Tabliczkę „GÓRY — WKRÓTCE” wypisuje gra."""
    rnd = K.rnd_gory
    U_SC = 1905.0 + D
    with s.grupa("ZapowiedzGor"):
        for u, v, r, h in ((1892.0, -46.0, 7.5, 22.0), (1894.0, 50.0, 8.5, 26.0), (1886.0, 62.0, 6.5, 18.0), (1893.0, -66.0, 8.5, 28.0),
                           (1896.5, 22.0, 4.2, 11.0), (1897.0, -24.0, 4.6, 13.0)):
            def bud(u=u, v=v, r=r, h=h):
                gora_lody(s, rnd, (u + D, 0.0, v), r, h)
            postaw(s, Z, bud)
        for u, v, r in ((1884.0, 12.0, 2.6), (1888.0, -14.0, 3.2), (1899.0, 6.0, 2.4), (1885.0, -30.0, 3.4), (1887.0, 33.0, 3.0)):
            def bud(u=u, v=v, r=r):
                rosliny.beza(s, rnd, (u + D, 0.0, v), r, r * 0.55, "pu_snieg", czubek=False)
            postaw(s, Z, bud)
        for u, v, k in ((1883.0, 22.0, 1.0), (1890.0, 36.0, 1.25), (1884.0, -20.0, 0.9), (1891.0, -34.0, 1.3), (1898.0, 40.0, 1.1),
                        (1899.0, -42.0, 1.2), (1885.0, 44.0, 1.4), (1886.0, -50.0, 1.4)):
            def bud(u=u, v=v, k=k):
                rosliny.sosna_lody(s, rnd, (u + D, 0.0, v), k)
            postaw(s, Z, bud)
        for u, v in ((1889.0, 9.0), (1895.0, -10.0), (1901.0, 16.0)):
            def bud(u=u, v=v):
                rosliny.krysztal_soli(s, rnd, (u + D, 0.0, v), rnd.uniform(0.5, 0.9), n=3, kolory=("pu_lod", "pu_snieg", "pu_gora"))
            postaw(s, Z, bud)
        with s.cechy(cien=False):
            s.blok("Niewidzialna ściana", (U_SC, 40.0, 0.0), (2.0, 80.0, 120.0), "pu_biel", alfa=1.0)


def oddechy_soli(s, K, Z):
    """Trzy duże kępy kryształów Whirl Flats tuż przy Trakcie — po jednej na zagrodę, w kieszeni między placami walki
    (środek zagrody leży ≥ 18 st od węzłów pętli). Kryształy stoją ≥ 12,7 od węzłów i poza Traktem. Wołane PRZED
    miejsca.zagrody (kępy zagród je omijają). Zwraca liczbę."""
    from swiat.pustynia_pas.kontekst import v_sciezki
    rnd = K.rnd_kojce
    q = K.przegrody["wirowisko"]
    n = 0
    kand = []
    u = q["u_od"] + 3.0
    while u < q["u_do"] - 3.0:
        for zn in (1, -1):
            for odl in (7.5, 8.5, 9.5, 11.0, 13.0, 15.0, 17.0, 19.5, 22.0, 24.5, 27.0):
                kv = v_sciezki(u) + zn * odl
                if abs(kv) > 33.0 or K.min_pole("d_wezel", u, kv, 2.0) < 12.7:
                    continue
                if K.miejsce_ok(u, kv, 1.8, 6.0, sciezka_zapas=2.0):
                    kand.append((odl, u, kv, zn))
                    break
        u += 2.0
    kand.sort()
    K.oddechy_kand = len(kand)
    wybrane = []
    for odl, u, kv, zn in kand:
        if len(wybrane) < 3 and all(abs(u - w[0]) >= 40.0 for w in wybrane):
            wybrane.append((u, kv, zn))
    for u, kv, zn in wybrane:
        q_ = -1 if K.wolne(u - 3.4, kv, 1.4) else 1

        def bud(u=u, kv=kv, zn=zn, q_=q_):
            with s.grupa("Punkty/OddechSoli"):
                rosliny.krysztal_soli(s, rnd, (u, 0.0, kv), 1.6, n=5)
                rosliny.krysztal_soli(s, rnd, (u - q_ * 1.9, 0.0, kv + zn * 1.2), 0.8, n=3)
        if postaw(s, Z, bud):
            K.zajmij(u, kv, 2.4)
            K.zajmij(u + q_ * 3.6, kv, 3.0)
            n += 1
    return n
