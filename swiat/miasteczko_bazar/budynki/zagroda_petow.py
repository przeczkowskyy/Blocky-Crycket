# -*- coding: utf-8 -*-
"""Zagroda petów — miejsce, gdzie gracz odstawia pety, które zwykle chodzą za bohaterem (D-085). Sama zagroda: otwarty
wybieg za płotkiem z przejściem na uliczkę, pięć miejsc na odstawione pety (znaczniki `zagroda_miejsce_1…5`, w kształcie
litery U wokół przejścia: po dwa przy bocznych płotach, jedno przy tylnym; do 2.12.2026 osiem — tu pety pojawiają się w zagrodzie i stąd
liczony jest wybieg, po którym chodzą luzem), miski, koryto i siano. Opiekunka Jagoda stoi PRZED zagrodą, obok
przejścia od strony uliczki (E → okno zagrody, okno w HUD robi Paweł), więc nie zasłania petów. Jajek tu nie ma: jajka
są w inkubatorach biomów (D-060). Bez szyldu, bez bramki, bez budy i budki opiekunki (ustalenia z 25–26.11.2026).

Zmiana 30.11.2026 (sesja główna Karola i Pawła: trening wypada z gry, „w to miejsce większą zagrodę petów”): zagroda
przeniesiona z rzędu południowego na miejsce Training Center (rząd północny, zachód — frontem na południe, ku uliczce
i placykowi studni) i powiększona: wybieg 44 × 28 st (było ok. 35 × 21, +66% powierzchni). Język wizualny z 29.11.2026
bez zmian: zielona łąka z jednej płyty, płot z ciemnych słupków z białymi i kolorowymi czapkami i dwóch żerdzi, wyższe
słupki z kulami przy przejściu, latarenki, ścieżka od przejścia przez krąg do koryta, ścieżka z kamieni-łapek, plac
zabaw petów (staw z liliami, kamieniami i kładką, kłoda-tunel, piłki, drzewo z jabłkami, rabaty kwiatów). Osiem miejsc
petów rozstawionych proporcjonalnie do nowego wybiegu (te same identyfikatory), punkt E opiekunki w tym samym układzie
względem przejścia. Przy przejściu, od strony uliczki, drewniana tablica `TablicaLimitu` (5 × 3 st, przodem do uliczki)
— na razie pusta deska; licznik petów podepnie osobna praca (znacznik `zagroda_tablica_limitu`). Ozdoby wybiegu są bez
kolizji (pety chodzą luzem), poza pniem drzewa i korytem.
"""
import math
import os
import random
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.miasteczko_bazar import postacie, styl, wspolne  # noqa: E402

NAZWA = "ZagrodaPetow"
OBRYS = (44, 28)
WYSOKOSC = 17
BUDZET = 560
KOD = "dach_wylegarnia"
Y_WYBIEGU = 0.2
# opiekunka przed zagrodą: na bruku uliczki (y 0 = wierzch bruku), obok prawego słupka przejścia, twarzą do uliczki
OPIEKUNKA = (7.6, OBRYS[1] / 2.0 + 1.8)
# pięć miejsc na odstawione pety (układ modułu: +z = przejście i uliczka): 1–2 przy przejściu, 3–4 w tylnych narożnikach
# wybiegu, 5 przy tylnym płocie na środku — równo co ok. 14 st wzdłuż litery U, ten sam obrys co dawniej (prostokąt
# wybiegu liczony z miejsc się nie zmienia). 3.12.2026 (rozmowa z przewodnikiem 2.12: „zagroda: najwyżej 5 petów”):
# było osiem miejsc (2 → 4 → 6 → 8); 30.11.2026: rozstaw z 29.11 (wybieg 26 × 20) przeskalowany do 44 × 28
MIEJSCA = ((-13.5, 6.4), (13.5, 6.4), (-13.5, -8.1), (13.5, -8.1), (0.0, -8.1))

ZIELEN_LAKI = "6DB33F"
ZIEMIA_SCIEZKI = "B98A5A"
PLOT_SLUPEK = "6A3F24"
PLOT_ZERDZ = "A8703E"
PLOT_CZAPKA = "F6F0EC"
PRZEJSCIE = 5.0                      # pół szerokości przerwy w płocie (przejście 10 st na środku frontu)
CZAPKI = (PLOT_CZAPKA, "EC5460", PLOT_CZAPKA, "FAC846", PLOT_CZAPKA, "5FA8E8")
# tablica limitu petów przy przejściu (od strony uliczki, po lewej patrząc z uliczki na zagrodę — opiekunka po prawej)
TABLICA = (-10.8, OBRYS[1] / 2.0 + 0.7)
TABLICA_WYM = (5.0, 3.0)
TABLICA_DOL = 1.7                    # spód deski nad brukiem
# plac zabaw petów (prawa połowa wybiegu, między miejscami petów)
STAW = (8.2, -1.6)
KLODA = (18.0, 2.8)
DRZEWO = (17.8, -9.6)


def _lapka(s, x, z, ry):
    """Kamień-łapka na ścieżce: poduszka i cztery palce (płaskie, bez kolizji)."""
    with s.uklad(pos=(x, Y_WYBIEGU + 0.04, z), obrot=(0, ry, 0)), s.cechy(kolizja=False, cien=False):
        s.walec("Kamień łapki", (0, 0, 0.2), 0.75, 0.08, "D8D0C4", os="y")
        for px, pz in ((-0.75, -0.6), (-0.25, -0.95), (0.25, -0.95), (0.75, -0.6)):
            s.walec("Kamień łapki", (px, 0, pz), 0.3, 0.08, "D8D0C4", os="y")


def _plac_zabaw(s, W, D):
    """Plac zabaw petów: staw z liliami i kamieniami, kładka nad stawem, kłoda-tunel, piłki, drzewo z jabłkami, rabaty
    kwiatów przy przednim płocie. Bez kolizji (pety chodzą luzem), poza pniem drzewa."""
    cx, cz = STAW
    with s.cechy(kolizja=False):
        with s.cechy(cien=False):
            s.walec("Staw brzeg", (cx, Y_WYBIEGU + 0.02, cz), 4.4, 0.08, "8E889C", os="y")
            s.walec("Woda stawu", (cx, Y_WYBIEGU + 0.05, cz), 3.9, 0.1, "4FA8E0", os="y", alfa=0.15)
            for i, (x, z) in enumerate(((cx - 1.6, cz - 1.8), (cx + 1.2, cz - 0.2), (cx - 0.4, cz + 2.0))):
                s.walec("Lilia liść", (x, Y_WYBIEGU + 0.12, z), 0.7, 0.05, "3F8F35", os="y")
                s.kula("Lilia kwiat", (x + 0.2, Y_WYBIEGU + 0.3, z), 0.45, ("F6A0C8", "F6F0EC", "FAC846")[i])
        for k in range(9):
            a = math.radians(k * 40 + 10)
            s.blok("Kamień", (cx + 4.4 * math.cos(a), Y_WYBIEGU + 0.3, cz + 4.4 * math.sin(a)),
                   (0.9 + 0.3 * (k % 3), 0.6, 0.8), ("B4AEBE", "9E97AE", "CFC8D6")[k % 3], rot=(0, k * 37, 0))
        # kładka nad stawem wzdłuż z (od kręgu ścieżki ku tylnemu płotowi)
        with s.uklad(pos=(cx, Y_WYBIEGU, cz), obrot=(0, 90, 0)):
            for zz in (-0.9, 0.9):
                s.blok("Belka kładki", (0, 0.45, zz), (9.4, 0.4, 0.4), "6B4630")
            for i in range(9):
                s.blok("Deski kładki", (-4.0 + i, 0.75, 0), (0.8, 0.2, 2.4), "C29256" if i % 2 else "A8744A", "WoodPlanks")
        # kłoda-tunel (otwory ku środkowi wybiegu i ku płotowi)
        with s.uklad(pos=(KLODA[0], Y_WYBIEGU, KLODA[1])):
            for zn in (-1, 1):
                s.blok("Kłoda", (0, 1.1, zn * 0.95), (4.6, 2.2, 0.35), "8A5A36")
            s.blok("Kłoda", (0, 2.15, 0), (4.6, 0.35, 2.3), "8A5A36")
            s.walec("Kłoda słoje", (2.32, 1.1, 0), 1.1, 0.05, "D9B07A", os="x")
            s.walec("Kłoda słoje", (-2.32, 1.1, 0), 1.1, 0.05, "D9B07A", os="x")
            s.blok("Mech", (0.6, 2.38, 0.2), (1.6, 0.15, 1.2), "6DB33F")
        for (x, z), kol in (((5.8, 8.4), "EC5460"), ((17.0, 9.2), "5FA8E8"), ((-6.8, -3.6), "FAC846"),
                            ((-18.0, 2.6), "D66EC8")):
            s.kula("Piłka", (x, Y_WYBIEGU + 0.55, z), 1.1, kol)
            s.blok("Piłka pas", (x, Y_WYBIEGU + 0.55, z), (1.15, 0.2, 1.15), "F6F0EC", rot=(0, 0, 30))
        # rabaty: krzaki z kwiatami wzdłuż przedniego płotu po obu stronach przejścia
        kw = ("EC5460", "FAC846", "D66EC8", "F6F0EC")
        for zn in (-1, 1):
            for i, x in enumerate((8.6, 12.2, 15.8)):
                s.kula("Krzak", (zn * x, Y_WYBIEGU + 0.55, D / 2.0 - 1.9), 1.4, "lisc_ciemny" if i % 2 else "lisc")
                s.kula("Kwiat", (zn * x + 0.3, Y_WYBIEGU + 1.3, D / 2.0 - 1.6), 0.5, kw[(i + (zn > 0)) % 4])
    styl.drzewo(s, (DRZEWO[0], Y_WYBIEGU, DRZEWO[1]), random.Random(31), skala=0.8, owoce=True)
    # latarenki przy przejściu (na zewnątrz płotu)
    for zn in (-1, 1):
        with s.uklad(pos=(zn * (PRZEJSCIE + 1.6), 0, D / 2.0 + 0.2)), s.cechy(kolizja=False):
            s.blok("Słupek latarenki", (0, 1.4, 0), (0.35, 2.8, 0.35), PLOT_SLUPEK)
            with s.cechy(cien=False):
                s.blok("Latarenka", (0, 3.1, 0), (0.8, 0.9, 0.8), "neon_okno", "Neon")
            s.ostroslup("Latarenka daszek", (0, 3.55, 0), 0.6, 0.6, 0.6, PLOT_SLUPEK)


def plot_zagrody(s, a, b, kraniec_a=True, kraniec_b=True, wys=3.4):
    """Płot zagrody od a do b (x, z): słupki co ok. 3,2 st z białą albo kolorową czapką (kolizja), dwie żerdzie na całej
    długości (kolizja — przejść się nie da, przeskoczyć tak). kraniec_* = czy postawić słupek na końcu (narożniki dzieli
    bok z sąsiednim odcinkiem, więc stawia go tylko jeden z nich). Części: 2 na słupek + 2."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    n = max(1, int(round(L / 3.2)))
    kier = math.degrees(math.atan2(dx, dz))
    for i in range(n + 1):
        if (i == 0 and not kraniec_a) or (i == n and not kraniec_b):
            continue
        t = i / float(n)
        with s.uklad(pos=(a[0] + dx * t, 0, a[1] + dz * t), obrot=(0, kier, 0)):
            s.blok("Płot słupek", (0, wys / 2.0, 0), (0.7, wys, 0.7), PLOT_SLUPEK)
            with s.cechy(kolizja=False):
                s.blok("Czapka słupka", (0, wys + 0.15, 0), (0.95, 0.3, 0.95),
                       CZAPKI[(i + int(abs(a[0]) + abs(a[1]))) % len(CZAPKI)])
    with s.uklad(pos=((a[0] + b[0]) / 2.0, 0, (a[1] + b[1]) / 2.0), obrot=(0, kier, 0)):
        for y in (1.3, 2.6):
            s.blok("Płot żerdź", (0, y, 0), (0.3, 0.5, L), PLOT_ZERDZ)


def tablica_limitu(s, D):
    """Drewniana tablica przy przejściu, przodem do uliczki (+z): pusta deska `TablicaLimitu` 5 × 3 st na dwóch słupkach
    z daszkiem — miejsce na licznik petów (osobna praca). Znacznik `zagroda_tablica_limitu`: środek deski, normalna
    frontu, wymiary."""
    tx, tz = TABLICA
    w, h = TABLICA_WYM
    yc = TABLICA_DOL + h / 2.0
    for zn in (-1, 1):
        s.blok("Słupek tablicy", (tx + zn * (w / 2.0 + 0.25), (yc + h / 2.0 + 0.6) / 2.0, tz - 0.1),
               (0.5, yc + h / 2.0 + 0.6, 0.5), PLOT_SLUPEK)
    s.blok("TablicaLimitu", (tx, yc, tz), (w, h, 0.3), "A8744A", "WoodPlanks")
    with s.cechy(kolizja=False):
        s.blok("Tablica rama", (tx, yc, tz - 0.08), (w + 0.4, h + 0.4, 0.2), "6B4630")
        s.blok("Tablica daszek", (tx, yc + h / 2.0 + 0.75, tz - 0.1), (w + 1.4, 0.3, 1.3), PLOT_SLUPEK, rot=(-12, 0, 0))
        s.blok("Czapka słupka", (tx, yc + h / 2.0 + 0.95, tz - 0.25), (w + 1.5, 0.18, 0.4), PLOT_CZAPKA, rot=(-12, 0, 0))
    wspolne.znacznik(s, "tablica_limitu", "zagroda_tablica_limitu", (tx, yc, tz + 0.15), normalna=(0, 0, 1),
                     szer=w, wys=h, czesc="TablicaLimitu", grupa=s.korzen + "/" + NAZWA,
                     opis="pusta deska przy przejściu zagrody, przodem do uliczki — miejsce na licznik petów "
                          "(30.11.2026; podpięcie w osobnej pracy)")


def buduj(s, rnd):
    W, D = OBRYS
    # łąka: jedna płyta (mapa trawy bez szwów) — wierzch na wysokości dawnego piasku (pety chodzą po niej)
    s.blok("Wybieg łąka", (0, (Y_WYBIEGU - 0.15) / 2.0, 0), (W - 0.4, Y_WYBIEGU + 0.15, D - 0.4), ZIELEN_LAKI)
    with s.cechy(kolizja=False, cien=False):
        # udeptana ścieżka od przejścia w płocie przez krąg do koryta
        s.blok("Wybieg ścieżka", (0, Y_WYBIEGU + 0.03, 8.8), (4.4, 0.06, 9.0), ZIEMIA_SCIEZKI)
        s.walec("Wybieg ścieżka krąg", (0, Y_WYBIEGU + 0.03, 0.6), 3.6, 0.06, ZIEMIA_SCIEZKI, os="y")
        s.blok("Wybieg ścieżka", (0, Y_WYBIEGU + 0.03, -6.9), (3.0, 0.06, 8.6), ZIEMIA_SCIEZKI)
    # ścieżka z kamieni-łapek od kręgu ku kłodzie-tunelowi (obok stawu)
    for i, (x, z) in enumerate(((4.6, 2.0), (6.8, 3.4), (9.0, 3.9), (11.2, 3.3), (13.4, 3.8), (15.4, 3.0))):
        _lapka(s, x, z, 90 + (12 if i % 2 else -12))
    # płot: front z przejściem 10 st, boki, tył; narożniki stawia front (boki zaczynają się od drugiego słupka)
    x0, x1, zf, zt = -W / 2.0 + 0.5, W / 2.0 - 0.5, D / 2.0 - 0.6, -D / 2.0 + 0.5
    plot_zagrody(s, (x0, zf), (-PRZEJSCIE, zf), kraniec_b=False)
    plot_zagrody(s, (PRZEJSCIE, zf), (x1, zf), kraniec_a=False)
    plot_zagrody(s, (x0, zf), (x0, zt), kraniec_a=False)
    plot_zagrody(s, (x1, zf), (x1, zt), kraniec_a=False)
    plot_zagrody(s, (x0, zt), (x1, zt), kraniec_a=False, kraniec_b=False)
    _plac_zabaw(s, W, D)
    # wyższe słupki przy przejściu (bez wiaty i szyldu — „czysta zagroda”, Karol 26.11) z kulą na czubku
    for zn in (-1, 1):
        s.blok("Płot słupek bramki", (zn * PRZEJSCIE, 2.2, zf), (1.0, 4.4, 1.0), PLOT_SLUPEK)
        with s.cechy(kolizja=False):
            s.blok("Czapka słupka", (zn * PRZEJSCIE, 4.55, zf), (1.25, 0.3, 1.25), PLOT_CZAPKA)
            s.kula("Kula słupka", (zn * PRZEJSCIE, 5.15, zf), 0.9, "zloto")
    # krzaki w przednich narożnikach (bez kolizji — pety mogą przez nie przejść)
    with s.cechy(kolizja=False):
        for zn in (-1, 1):
            s.kula("Krzak", (zn * 19.6, Y_WYBIEGU + 0.9, D / 2.0 - 2.6), 2.6, "lisc")
            s.kula("Krzak", (zn * 18.1, Y_WYBIEGU + 0.6, D / 2.0 - 1.9), 1.8, "lisc_ciemny")
            for k, kol in enumerate(("EC5460", "FAC846", "F6F0EC")):
                s.kula("Kwiat", (zn * (18.9 + 0.6 * k), Y_WYBIEGU + 1.9 + 0.15 * (k % 2), D / 2.0 - 3.0 + 0.5 * k), 0.45, kol)
    # opiekunka PRZED zagrodą, przy przejściu (na bruku), lekko zwrócona ku przejściu
    ox, oz = OPIEKUNKA
    postacie.postac(s, "opiekunka", NAZWA + "/Opiekunka", (ox, 0.0, oz), ry=-14)
    wspolne.punkt_e(s, NAZWA, "zagroda_petow", (ox - 0.8, 0.0, oz + 4.6), (ox - 0.2, 4.6, oz + 0.6), typ="zagroda",
                    sklep="zagroda_petow", nazwa="Zagroda petów (opiekunka)", okno="Okno zagrody petów (Paweł)",
                    postac="opiekunka", model=NAZWA + "/Opiekunka", kier=(0, 0, 1))
    tablica_limitu(s, D)
    with s.cechy(kolizja=False):
        # miski z kością przy przejściu
        for (x, z), kol in (((-3.6, D / 2.0 - 3.0), "D9402E"), ((3.8, D / 2.0 - 2.8), "3C7DD9")):
            s.walec("Miska", (x, Y_WYBIEGU + 0.35, z), 0.9, 0.7, kol, os="y")
            s.blok("Kość", (x + 0.1, Y_WYBIEGU + 0.8, z), (1.3, 0.3, 0.3), "biel", rot=(0, 35, 0))
    # koryto z wodą przy tylnym płocie; siano w tylnym lewym narożniku (prawy zajmuje drzewo)
    s.blok("Koryto", (0, 1.0, zt + 1.6), (3.0, 1.6, 1.6), "drewno", "WoodPlanks")
    with s.cechy(kolizja=False):
        s.blok("Koryto woda", (0, 1.75, zt + 1.6), (2.4, 0.15, 1.1), "woda")
    for x, z, k in ((-18.4, zt + 1.7, 8), (-15.2, zt + 1.4, -6)):
        s.blok("Siano", (x, Y_WYBIEGU + 1.0, z), (2.4, 2.0, 1.8), "dach_stajnia", rot=(0, k, 0))
    for i, (x, z) in enumerate(MIEJSCA):
        wspolne.znacznik(s, "miejsce_peta", "zagroda_miejsce_%d" % (i + 1), (x, Y_WYBIEGU, z),
                         opis="miejsce na odstawionego peta (Zagroda petów)")
    zestaw.wypadniety_klocek(s, (-W / 2.0 + 2.5, 1.6, D / 2.0 - 0.3), (-W / 2.0 + 3.0, 0, D / 2.0 + 0.9), "biel")
