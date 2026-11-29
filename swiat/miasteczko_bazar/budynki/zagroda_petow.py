# -*- coding: utf-8 -*-
"""Zagroda petów — miejsce, gdzie gracz odstawia pety, które zwykle chodzą za bohaterem (D-085). Sama zagroda: otwarty
wybieg za płotkiem z bramką na uliczkę, osiem miejsc na odstawione pety (znaczniki `zagroda_miejsce_1…8`, w kształcie
litery U wokół przejścia od bramki: po trzy przy bocznych płotach, dwa przy tylnym — tu pety pojawiają się w zagrodzie
i stąd liczony jest wybieg, po którym chodzą luzem), miski, koryto i siano. Opiekunka Jagoda stoi PRZED zagrodą, obok bramki od strony uliczki (E → okno zagrody, okno
w HUD robi Paweł), więc nie zasłania petów. Jajek tu nie ma: jajka są w inkubatorach biomów (D-060).
Bez szyldu i bez bramki (od 26.11.2026): wejście to przerwa w płotku.

Zmiana 25.11.2026 (sesja główna Karola i Pawła, „zagroda ma być tylko zagrodą”): bez ozdobnego psa, smoka, slime'a,
budki opiekunki i psiej budy; osiem miejsc zamiast sześciu; obrys zagrody bez zmian (26 × 20).

Zmiana 26.11.2026 (Paweł na Telegramie, po obejrzeniu petów chodzących luzem: „legowiska znikają, tempo okej”):
bez legowisk — pety chodzą po całym wybiegu, więc kolorowe poduchy nie są już ich miejscami. Znaczniki miejsc zostają
(niewidoczne dane): liczba miejsc i punkty startu petów. Tego samego dnia Karol, po zrzucie z gry: „Usuń też tą wiatę
furtkę. Czysta zagroda” — zniknęły słupki bramki, poprzeczka, łapa-szyld i chorągiewka; przejście w płotku zostaje.

Zmiana 29.11.2026 (sesja główna Karola i Pawła, Karol: zagroda „mała, bez wyrazu”): wybieg szerszy o 9 st (na zachód
— w miejscu drugiego straganu, który zniknął z uklad.json) i głębszy o 1,2 st (+44% powierzchni), a w nowej części
plac zabaw petów: staw z liliami i kamieniami, kładka, kłoda-tunel, piłki, drzewo z jabłkami i rabaty kwiatów;
w starej części ścieżka z kamieni w kształcie łapek, kolorowe czapki słupków płotu i latarenki przy przejściu. Bez budy,
bez budki opiekunki i bez bramki z szyldem (ustalenia z 25–26.11). Osiem miejsc petów, punkt E opiekunki i jej miejsce
bez zmian (dane pakietów aktualne). Ozdoby wybiegu są bez kolizji (pety chodzą luzem).
"""
import math
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.miasteczko_bazar import postacie, wspolne  # noqa: E402

NAZWA = "ZagrodaPetow"
OBRYS = (26, 20)
WYSOKOSC = 17
BUDZET = 470
# 29.11.2026: rozszerzenie wybiegu (układ modułu: +x modułu = zachód świata, bo zagroda stoi frontem na północ) i tył
DX_ZACHOD = 9.0
DZ_TYL = 1.2
# dobudówki obrysu dla generatora (zielsko, siatka chodzenia): pas rozszerzenia po stronie +x modułu i pas z tyłu
OBRYSY_DODATKOWE = ((OBRYS[0] / 2.0 + DX_ZACHOD / 2.0, -DZ_TYL / 2.0, DX_ZACHOD, OBRYS[1] + DZ_TYL),
                    (DX_ZACHOD / 2.0, -OBRYS[1] / 2.0 - DZ_TYL / 2.0, OBRYS[0] + DX_ZACHOD, DZ_TYL))
KOD = "dach_wylegarnia"
Y_WYBIEGU = 0.2
# opiekunka przed zagrodą: na bruku uliczki (y 0 = wierzch bruku), obok prawego słupka bramki, twarzą do uliczki
OPIEKUNKA = (7.6, 11.8)
# osiem miejsc na odstawione pety (układ modułu: +z = bramka i uliczka): 1–2 przy bramce, potem w głąb, 7–8 przy tylnym
# płocie; kolejność = kolejność odblokowania (2 → 4 → 6 → 8)
MIEJSCA = ((-8.0, 4.6), (8.0, 4.6), (-8.0, -0.6), (8.0, -0.6), (-8.0, -5.8), (8.0, -5.8), (-3.4, -5.6), (3.4, -5.6))


# 29.11.2026 (Karol po graniu: „zagroda w ogóle jest jakby niewidoczna… te tekstury trawy są tak losowo położone”):
# zielona łąka zamiast piasku z rozrzuconymi prostokątami trawy, udeptana ścieżka od przejścia w płocie do koryta,
# płot z ciemnych słupków z białymi czapkami i dwóch żerdzi (czytelny na tle trawy i bruku), wyższe słupki przy
# przejściu, krzaki w przednich narożnikach. Obrys, miejsca petów, punkt E opiekunki i wysokość wybiegu bez zmian.
ZIELEN_LAKI = "6DB33F"
ZIEMIA_SCIEZKI = "B98A5A"
PLOT_SLUPEK = "6A3F24"
PLOT_ZERDZ = "A8703E"
PLOT_CZAPKA = "F6F0EC"
PRZEJSCIE = 5.0                      # pół szerokości przerwy w płocie (bramka 10 st na środku frontu)
CZAPKI = (PLOT_CZAPKA, "EC5460", PLOT_CZAPKA, "FAC846", PLOT_CZAPKA, "5FA8E8")


def _lapka(s, x, z, ry):
    """Kamień-łapka na ścieżce: poduszka i cztery palce (płaskie, bez kolizji)."""
    with s.uklad(pos=(x, Y_WYBIEGU + 0.04, z), obrot=(0, ry, 0)), s.cechy(kolizja=False, cien=False):
        s.walec("Kamień łapki", (0, 0, 0.2), 0.75, 0.08, "D8D0C4", os="y")
        for px, pz in ((-0.75, -0.6), (-0.25, -0.95), (0.25, -0.95), (0.75, -0.6)):
            s.walec("Kamień łapki", (px, 0, pz), 0.3, 0.08, "D8D0C4", os="y")


def _plac_zabaw(s, W, D, xw, zt0):
    """Plac zabaw petów w nowej części wybiegu (29.11.2026): staw z liliami i kamieniami, kładka nad stawem, kłoda-tunel,
    piłki, drzewo z jabłkami, rabaty kwiatów, latarenki przy przejściu. Bez kolizji (pety chodzą luzem), poza pniem
    drzewa w narożniku."""
    cx = W / 2.0 + (xw - W / 2.0) / 2.0          # środek pasa rozszerzenia
    with s.cechy(kolizja=False):
        with s.cechy(cien=False):
            s.walec("Staw brzeg", (cx - 0.5, Y_WYBIEGU + 0.02, -1.2), 4.4, 0.08, "8E889C", os="y")
            s.walec("Woda stawu", (cx - 0.5, Y_WYBIEGU + 0.05, -1.2), 3.9, 0.1, "4FA8E0", os="y", alfa=0.15)
            s.walec("Woda stawu", (cx + 1.6, Y_WYBIEGU + 0.05, 1.0), 2.6, 0.1, "4FA8E0", os="y", alfa=0.15)
            for i, (x, z) in enumerate(((cx - 2.0, -2.2), (cx + 0.6, -0.4), (cx + 2.2, 1.6))):
                s.walec("Lilia liść", (x, Y_WYBIEGU + 0.12, z), 0.7, 0.05, "3F8F35", os="y")
                s.kula("Lilia kwiat", (x + 0.2, Y_WYBIEGU + 0.3, z), 0.45, ("F6A0C8", "F6F0EC", "FAC846")[i])
        for k in range(9):
            a = math.radians(k * 40 + 10)
            s.blok("Kamień", (cx - 0.5 + 4.4 * math.cos(a), Y_WYBIEGU + 0.3, -1.2 + 4.4 * math.sin(a)),
                   (0.9 + 0.3 * (k % 3), 0.6, 0.8), ("B4AEBE", "9E97AE", "CFC8D6")[k % 3], rot=(0, k * 37, 0))
        with s.uklad(pos=(cx - 0.5, Y_WYBIEGU, -1.2)):
            for zz in (-0.9, 0.9):
                s.blok("Belka kładki", (0, 0.45, zz), (9.4, 0.4, 0.4), "6B4630")
            for i in range(9):
                s.blok("Deski kładki", (-4.0 + i, 0.75, 0), (0.8, 0.2, 2.4), "C29256" if i % 2 else "A8744A", "WoodPlanks")
        with s.uklad(pos=(cx, Y_WYBIEGU, zt0 + 3.0), obrot=(0, 90, 0)):
            for zn in (-1, 1):
                s.blok("Kłoda", (0, 1.1, zn * 0.95), (4.6, 2.2, 0.35), "8A5A36")
            s.blok("Kłoda", (0, 2.15, 0), (4.6, 0.35, 2.3), "8A5A36")
            s.walec("Kłoda słoje", (2.32, 1.1, 0), 1.1, 0.05, "D9B07A", os="x")
            s.walec("Kłoda słoje", (-2.32, 1.1, 0), 1.1, 0.05, "D9B07A", os="x")
            s.blok("Mech", (0.6, 2.38, 0.2), (1.6, 0.15, 1.2), "6DB33F")
        for (x, z), kol in (((cx - 3.0, 4.2), "EC5460"), ((cx + 2.6, 5.6), "5FA8E8"), ((cx + 0.2, 7.4), "FAC846")):
            s.kula("Piłka", (x, Y_WYBIEGU + 0.55, z), 1.1, kol)
            s.blok("Piłka pas", (x, Y_WYBIEGU + 0.55, z), (1.15, 0.2, 1.15), "F6F0EC", rot=(0, 0, 30))
        for i in range(5):
            x = W / 2.0 + 1.0 + i * (xw - W / 2.0 - 2.0) / 4.0
            s.kula("Krzak", (x, Y_WYBIEGU + 0.55, D / 2.0 - 1.8), 1.4, "lisc_ciemny" if i % 2 else "lisc")
            s.kula("Kwiat", (x + 0.3, Y_WYBIEGU + 1.3, D / 2.0 - 1.5), 0.5, ("EC5460", "FAC846", "D66EC8", "F6F0EC", "EC5460")[i])
    from swiat.miasteczko_bazar import styl
    import random as _random
    styl.drzewo(s, (xw - 3.4, Y_WYBIEGU, zt0 + 3.6), _random.Random(31), skala=0.72, owoce=True)
    for zn in (-1, 1):
        with s.uklad(pos=(zn * (PRZEJSCIE + 1.6), 0, D / 2.0 + 0.2)), s.cechy(kolizja=False):
            s.blok("Słupek latarenki", (0, 1.4, 0), (0.35, 2.8, 0.35), PLOT_SLUPEK)
            with s.cechy(cien=False):
                s.blok("Latarenka", (0, 3.1, 0), (0.8, 0.9, 0.8), "neon_okno", "Neon")
            s.ostroslup("Latarenka daszek", (0, 3.55, 0), 0.6, 0.6, 0.6, PLOT_SLUPEK)


def plot_zagrody(s, a, b, kraniec_a=True, kraniec_b=True, wys=3.4):
    """Płot zagrody od a do b (x, z): słupki co ok. 3,2 st z białą czapką (kolizja), dwie żerdzie na całej długości
    (kolizja — przejść się nie da, przeskoczyć tak). kraniec_* = czy postawić słupek na końcu (narożniki dzieli bok
    z sąsiednim odcinkiem, więc stawia go tylko jeden z nich). Części: 2 na słupek + 2."""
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
                # 29.11.2026: czapki na przemian białe i kolorowe (zagroda czytelna z placu)
                s.blok("Czapka słupka", (0, wys + 0.15, 0), (0.95, 0.3, 0.95),
                       CZAPKI[(i + int(abs(a[0]) + abs(a[1]))) % len(CZAPKI)])
    with s.uklad(pos=((a[0] + b[0]) / 2.0, 0, (a[1] + b[1]) / 2.0), obrot=(0, kier, 0)):
        for y in (1.3, 2.6):
            s.blok("Płot żerdź", (0, y, 0), (0.3, 0.5, L), PLOT_ZERDZ)


def buduj(s, rnd):
    W, D = OBRYS
    xw = W / 2.0 + DX_ZACHOD                     # prawy (w świecie zachodni) brzeg wybiegu po rozszerzeniu
    zt0 = -D / 2.0 - DZ_TYL                      # tylny brzeg po pogłębieniu
    # łąka: jedna płyta (mapa trawy bez szwów) — wierzch na tej samej wysokości co dawny piasek (pety chodzą po niej)
    s.blok("Wybieg łąka", ((-W / 2.0 + xw) / 2.0, (Y_WYBIEGU - 0.15) / 2.0, (D / 2.0 + zt0) / 2.0),
           (xw + W / 2.0 - 0.4, Y_WYBIEGU + 0.15, D / 2.0 - zt0 - 0.4), ZIELEN_LAKI)
    with s.cechy(kolizja=False, cien=False):
        # udeptana ścieżka od przejścia w płocie do koryta i krąg pośrodku (tam pety najczęściej przechodzą)
        s.blok("Wybieg ścieżka", (0, Y_WYBIEGU + 0.03, 5.2), (4.4, 0.06, 8.6), ZIEMIA_SCIEZKI)
        s.walec("Wybieg ścieżka krąg", (0, Y_WYBIEGU + 0.03, -0.6), 3.6, 0.06, ZIEMIA_SCIEZKI, os="y")
        s.blok("Wybieg ścieżka", (0, Y_WYBIEGU + 0.03, -5.6), (3.0, 0.06, 4.6), ZIEMIA_SCIEZKI)
    # ścieżka z kamieni-łapek od kręgu ku placowi zabaw (29.11.2026)
    for i, (x, z) in enumerate(((4.4, -0.2), (6.6, 0.9), (8.8, -0.1), (11.0, 0.9))):
        _lapka(s, x, z, 90 + (12 if i % 2 else -12))
    # płot: front z przejściem 10 st, boki, tył; narożniki stawia front (boki zaczynają się od drugiego słupka)
    x0, x1, zf, zt = -W / 2.0 + 0.5, xw - 0.5, D / 2.0 - 0.6, zt0 + 0.5
    plot_zagrody(s, (x0, zf), (-PRZEJSCIE, zf), kraniec_b=False)
    plot_zagrody(s, (PRZEJSCIE, zf), (x1, zf), kraniec_a=False)
    plot_zagrody(s, (x0, zf), (x0, zt), kraniec_a=False)
    plot_zagrody(s, (x1, zf), (x1, zt), kraniec_a=False)
    plot_zagrody(s, (x0, zt), (x1, zt), kraniec_a=False, kraniec_b=False)
    _plac_zabaw(s, W, D, xw, zt0)
    # wyższe słupki przy przejściu (bez wiaty i szyldu — „czysta zagroda”, Karol 26.11) z kulą na czubku
    for zn in (-1, 1):
        s.blok("Płot słupek bramki", (zn * PRZEJSCIE, 2.2, zf), (1.0, 4.4, 1.0), PLOT_SLUPEK)
        with s.cechy(kolizja=False):
            s.blok("Czapka słupka", (zn * PRZEJSCIE, 4.55, zf), (1.25, 0.3, 1.25), PLOT_CZAPKA)
            s.kula("Kula słupka", (zn * PRZEJSCIE, 5.15, zf), 0.9, "zloto")
    # krzaki w przednich narożnikach (bez kolizji — pety mogą przez nie przejść)
    with s.cechy(kolizja=False):
        for zn in (-1, 1):
            s.kula("Krzak", (zn * 10.9, Y_WYBIEGU + 0.9, 7.6), 2.6, "lisc")
            s.kula("Krzak", (zn * 9.4, Y_WYBIEGU + 0.6, 8.3), 1.8, "lisc_ciemny")
            for k, kol in enumerate(("EC5460", "FAC846", "F6F0EC")):
                s.kula("Kwiat", (zn * (10.2 + 0.6 * k), Y_WYBIEGU + 1.9 + 0.15 * (k % 2), 7.2 + 0.5 * k), 0.45, kol)
    # opiekunka PRZED zagrodą, przy bramce (na bruku), lekko zwrócona ku przejściu
    ox, oz = OPIEKUNKA
    postacie.postac(s, "opiekunka", NAZWA + "/Opiekunka", (ox, 0.0, oz), ry=-14)
    wspolne.punkt_e(s, NAZWA, "zagroda_petow", (ox - 0.8, 0.0, oz + 4.6), (ox - 0.2, 4.6, oz + 0.6), typ="zagroda",
                    sklep="zagroda_petow", nazwa="Zagroda petów (opiekunka)", okno="Okno zagrody petów (Paweł)",
                    postac="opiekunka", model=NAZWA + "/Opiekunka", kier=(0, 0, 1))
    # (26.11.2026: bez legowisk — pety chodzą luzem po wybiegu)
    with s.cechy(kolizja=False):
        # miski z kością przy bramce (w przejściu)
        for (x, z), kol in (((-3.6, 7.4), "D9402E"), ((3.8, 7.6), "3C7DD9")):
            s.walec("Miska", (x, Y_WYBIEGU + 0.35, z), 0.9, 0.7, kol, os="y")
            s.blok("Kość", (x + 0.1, Y_WYBIEGU + 0.8, z), (1.3, 0.3, 0.3), "biel", rot=(0, 35, 0))
    # koryto z wodą przy tylnym płocie; siano w tylnych narożnikach
    s.blok("Koryto", (0, 1.0, -8.3), (3.0, 1.6, 1.6), "drewno", "WoodPlanks")
    with s.cechy(kolizja=False):
        s.blok("Koryto woda", (0, 1.75, -8.3), (2.4, 0.15, 1.1), "woda")
    for x, k in ((11.0, 8), (-11.0, -6)):
        s.blok("Siano", (x, Y_WYBIEGU + 1.0, -8.4), (2.4, 2.0, 1.8), "dach_stajnia", rot=(0, k, 0))
    for i, (x, z) in enumerate(MIEJSCA):
        wspolne.znacznik(s, "miejsce_peta", "zagroda_miejsce_%d" % (i + 1), (x, Y_WYBIEGU, z),
                         opis="miejsce na odstawionego peta (Zagroda petów)")
    zestaw.wypadniety_klocek(s, (-W / 2.0 + 2.5, 1.6, D / 2.0 - 0.3), (-W / 2.0 + 3.0, 0, D / 2.0 + 0.9), "biel")
