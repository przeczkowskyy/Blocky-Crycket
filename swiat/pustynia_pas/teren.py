# -*- coding: utf-8 -*-
"""Grunt Pustyni: płyta z kolizją (wierzch 0), plamy gruntu (piasek brzoskwiniowy, różowa niecka solna, koralowy wąwóz,
piaskowiec ruin, liliowy piasek Kręgu, śnieg zapowiedzi Gór), tafle przejść bez kolizji (turkusowy Kanał Oazy, różowa
solanka Solnego Brodu — brodzi się), okrągłe polanki pod kojcami, posadzka ruin z mozaiką słońca, Karawanowy Trakt
(jasnokremowy, z ciemniejszym obrzeżem i koleinami wozów), mostki, wydeptane pętle potworów i zmarszczki piasku.

Poziomy wierzchów (odstęp ≥ 0,02 między płaszczyznami różnych kolorów): plama gruntu 0,06 (piasek za bramą Dżungli
0,10 — leży na łące Dżungli 0,06); woda 0,18; brzeg polanki 0,24; polanka / posadzka 0,28; zmarszczka 0,30; pętla 0,32;
obrzeże Traktu 0,33; Trakt 0,36/0,38 na przemian (z kolizją; koleiny +0,03 ≤ 0,45 = grunt w zasadach); mostki 0,41–0,44;
posadzka Kręgu 0,30. Gracz stoi na płycie (y 0), na Trakcie albo na mostku; tafla sięga mu do kostek.

STYL (STYL_CANDY.md): plamy pod kojcami są OKRĄGŁE (walce-krążki lekko obrócone wokół pionu, żeby przycinarka ich nie
ściskała), bez faktur, same czyste kolory `pu_*`.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biom_las.teren import wstega  # noqa: E402
from swiat.las_pas.kontekst import SZER_SCIEZKI  # noqa: E402
from swiat.pustynia_pas.kontekst import D, ODCINKI_SCIEZKI, ROWY, U_PLYTY, V_MAX, ton, v_sciezki  # noqa: E402

Y_PLAMA, Y_WODA, Y_BRZEG, Y_POLANKA, Y_ZMARSZCZKA, Y_TROP, Y_OBRZEZE = 0.06, 0.18, 0.24, 0.28, 0.30, 0.32, 0.33
POLE_V = 37.5
WODA_NAZWY = ("Woda", "Toń", "Kanał", "Solanka", "Staw", "Piana")
# tafle w poprzek pasa (pole gry + kulisy do |v| 62): (u od, u do, nazwa, kolor tafli, kolor nurtu)
WODY = [
    (1004.0 + D, 1016.0 + D, "Kanał", "pu_turkus_jasny", "pu_turkus"),     # Kanał Oazy (sam nurt: ROWY[0])
    (1208.0 + D, 1228.0 + D, "Solanka", "pu_sol_roz", "pu_solanka"),       # Solny Bród (ROWY[1])
]
# grunt (plamy na płycie): (u od, u do, nazwa, kolor pola gry, kolor pod kulisami)
PLAMY = [
    (936.0 + D, 966.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),          # za bramą Dżungli (na łące Dżungli)
    (966.0 + D, 1004.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),         # Oaza Przybycia
    (1016.0 + D, 1208.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),        # Rolling Dunes
    (1228.0 + D, 1420.0 + D, "Plama soli", "pu_sol_zagroda", "pu_sol_roz"),                 # Whirl Flats — niecka solna
    (1420.0 + D, 1436.0 + D, "Plama piasku", "pu_koral_jasny", "pu_koral"),         # Skalny Łuk
    (1436.0 + D, 1628.0 + D, "Plama piasku", "pu_piasek", "pu_koral_jasny"),        # Cactus Canyon
    (1628.0 + D, 1756.0 + D, "Plama piaskowca", "pu_ochra_jasna", "pu_ochra"),      # Schody, Sphinx Ruins, Brama Kotów
    (1756.0 + D, 1850.0 + D, "Plama piasku", "pu_lila_jasna", "pu_lila"),           # Hourglass Ring — liliowy piasek
    (1850.0 + D, 1880.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),        # przedbramie
    (1880.0 + D, 1906.0 + D, "Plama śniegu", "pu_snieg", "pu_lod"),                 # zapowiedź Gór
]
# zagrody: (ziemia — o ton ciemniejsza od gruntu strefy, ΔL* ≥ 5; brzeg; zewnętrzny stopień brzegu — najciemniejszy)
POLANKI = {"kulnica": ("pu_piasek_cien", "pu_piasek_ciemny", "pu_piasek_brzeg"), "wirowisko": ("pu_sol", "pu_sol_roz_ciemny", "pu_sol_brzeg"),
           "wawoz": ("pu_koral_jasny", "pu_koral", "pu_koral_brzeg")}
TROPY = {"kulnica": "pu_piasek_ciemny", "wirowisko": "pu_sol_roz_ciemny", "wawoz": "pu_koral", "ruiny": "pu_ochra_ciemna"}


def krazek(s, nazwa, u, y_gora, v, r, grub, kolor, ry=17.0, mat="SmoothPlastic", alfa=0.0):
    """Płaski krążek (walec stojący) o wierzchu y_gora; lekko obrócony wokół pionu — nie jest „osiowy”, więc przycinarka
    (swiat/biomy/przycinarka.py) go nie ściska, tylko przesuwa."""
    s.walec(nazwa, (u, y_gora - grub / 2.0, v), r, grub, kolor, mat, os="y", rot=(0, ry, 0), alfa=alfa)


def _zapisz_krazek(K, u, v, r, y):
    if not hasattr(K, "krazki"):
        K.krazki = []
    K.krazki.append((u, v, r, y))


def y_gruntu(K, u, v):
    """Wysokość wierzchu gruntu pod punktem pola gry: polanka / trawa oazy (krążki zapisane przy budowie), posadzka
    ruin albo plama piasku. Drobiazgi stawiamy na tej wysokości — nie wiszą nad piaskiem i nie toną w polance."""
    y = Y_PLAMA
    for cu, cv, r, yk in getattr(K, "krazki", ()):
        if yk > y and math.hypot(u - cu, v - cv) < r - 0.3:
            y = yk
    for st in K.strefy:
        if st["podbiom"] == "ruiny":
            cu, cv = st["srodek"]
            if ((u - cu) / 34.0) ** 2 + ((v - cv) / 32.0) ** 2 < 1.0:
                y = max(y, 0.2)
    return y


def plyta_i_plamy(s, K):
    """Płyta z kolizją od u 2846 (Dżungla ma swoją do 2846) i plamy gruntu pola gry; pod kulisami ton ciemniejszy."""
    u0, u1 = U_PLYTY
    with s.grupa("Teren/Grunt"), s.cechy(cien=False):
        s.blok("Płyta", ((u0 + u1) / 2.0, -1.0, 0.0), (u1 - u0, 2.0, 2 * V_MAX), "pu_piasek_cien")
    with s.grupa("Teren/Plamy"), s.cechy(kolizja=False, cien=False):
        for i, (a, b, nazwa, kol, kol_k) in enumerate(PLAMY):
            y = 0.10 if i == 0 else Y_PLAMA
            s.blok(nazwa, ((a + b) / 2.0, y - 0.1, 0.0), (b - a, 0.2, 2 * POLE_V), kol)
            if i == 0:
                continue                                     # pod kulisami Dżungli zostaje jej runo
            for zn in (-1, 1):
                s.blok(nazwa, ((a + b) / 2.0, y - 0.1, zn * 62.5), (b - a, 0.2, 50.0), kol_k)


def wody(s, K):
    """Tafle bez kolizji przez pole gry i kulisy (|v| ≤ 62): turkusowy Kanał Oazy w kaflowych brzegach i różowa solanka
    Solnego Brodu z białymi krami soli; środkiem ciemniejszy nurt."""
    rnd = K.rnd_woda
    with s.grupa("Teren/Woda"), s.cechy(kolizja=False, cien=False):
        for a, b, nazwa, kol, _ in WODY:
            s.blok(nazwa, ((a + b) / 2.0, Y_WODA - 0.1, 0.0), (b - a, 0.2, 124.0), kol)
    with s.grupa("Przejscia/Tafle"), s.cechy(kolizja=False, cien=False):
        for (a, b), (_, _, nazwa, _, kol) in zip(ROWY, WODY):
            s.blok(nazwa, ((a + b) / 2.0, Y_WODA + 0.035, 0.0), (b - a, 0.2, 124.0), kol)
    # Kanał Oazy: brzegi z kafli (krem / turkus na przemian) po obu stronach nurtu, w polu gry co 4 st
    a, b = ROWY[0]
    with s.grupa("Przejscia/KanalOazy"), s.cechy(kolizja=False, cien=False):
        for uu in (a - 1.0, b + 1.0):
            k = 0
            v = -38.0
            while v < 38.0:
                if abs(v + 2.0) > 6.5:                         # pod mostkiem kafli nie widać
                    s.blok("Kafel brzegu", (uu, Y_BRZEG - 0.1, v + 2.0), (1.6, 0.2, 3.8),
                           "pu_kafel_krem" if k % 2 else "pu_turkus_jasny")
                v += 4.0
                k += 1
            for zn in (-1, 1):
                s.blok("Kafel brzegu", (uu, Y_BRZEG - 0.1, zn * 50.0), (1.6, 0.2, 24.0), "pu_kafel_krem")
    # Solny Bród: kry soli (białe krążki) na solance i przy brzegach
    a, b = ROWY[1]
    with s.grupa("Przejscia/SolnyBrod"), s.cechy(kolizja=False, cien=False):
        for i in range(22):
            v = rnd.uniform(-58.0, 58.0)
            if abs(v) < 7.5:
                continue
            krazek(s, "Kra soli", rnd.uniform(a - 1.0, b + 1.0), Y_WODA + 0.1, v, rnd.uniform(0.9, 2.2), 0.08,
                   rnd.choice(("pu_biel", "pu_sol_jasna", "pu_smietana")), ry=rnd.uniform(5, 85))


def polanki(s, K):
    """Zagrody pod kojcami (przepis „zagroda / plac walki” ze skilla budowanie-map). Obrys to „koniczyna”: po jednym
    krążku na każdy węzeł pętli (r ≥ 12,7 — cały plac walki r 12 leży NA ziemi zagrody, a brzeg tuż za nim) i krążek
    środka; dwa płaty na skosach są większe (r 14–15), w każdej zagrodzie inne — obrys nierówny, nie koło. Każdy płat
    to trzy krążki schodkowo (r + 1,6 / + 0,8 / r, wierzchy 0,12 / 0,20 / 0,28) w kolorach coraz ciemniejszych ku
    zewnątrz — widać krawędź zagrody; ziemia zagrody ciemniejsza od gruntu strefy (ΔL* ≥ 5). Pod Sfinksem posadzka
    ruin. Oaza i przedbramie mają plamę trawy / jasnego piasku. Płaty zapisane w K.zagrody[id] (pierwszy = środek) —
    pralinki, kępy, płotek i znak dokłada miejsca.zagrody."""
    rnd = K.rnd_teren
    K.zagrody = {}
    for nr, st in enumerate(K.strefy):
        cu, cv = st["srodek"]
        if st["podbiom"] == "ruiny":
            posadzka_ruin(s, K, st)
            continue
        k_w, k_b, k_z = POLANKI[st["podbiom"]]
        skosy = [i for i, (wu, wv) in enumerate(st["trasa"]) if abs(wu - cu) > 6.0 and abs(wv - cv) > 6.0]
        duze = (skosy[nr % len(skosy)], skosy[(nr + 1 + nr // 2) % len(skosy)]) if skosy else ()
        platy = [(cu, cv, 12.5)]
        for i, (wu, wv) in enumerate(st["trasa"]):
            r = rnd.uniform(14.2, 15.0) if i in duze else rnd.uniform(12.7, 13.2)
            r = min(r, 35.9 - abs(wv), 32.0 - abs(wu - cu))
            platy.append((wu, wv, r))
        K.zagrody[st["id"]] = platy
        with s.grupa("Teren/Polanki/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
            for dr, y, kol in ((1.6, 0.12, k_z), (0.8, 0.20, k_b), (0.0, Y_POLANKA, k_w)):
                for u, v, r in (platy if not dr else platy[1:]):
                    krazek(s, "Polanka brzeg" if dr else "Polanka", u, y, v, r + dr, y - 0.02, kol, ry=rnd.uniform(8, 80))
            for u, v, r in platy:
                _zapisz_krazek(K, u, v, r, Y_POLANKA)
    with s.grupa("Teren/Polanki/wejscie"), s.cechy(kolizja=False, cien=False):
        # trawa oazy: zielone krążki wokół stawu, namiotu i stanowiska jajka
        for u, v, r in ((988.0, -22.0, 13.0), (976.0, -30.0, 7.5), (998.0, -12.0, 6.5), (994.0, 25.0, 10.5), (974.0, 23.0, 11.0),
                        (984.0, 32.0, 5.0), (962.0, -27.0, 8.0)):
            v = max(-36.5 + r, min(36.5 - r, v))
            krazek(s, "Trawa oazy brzeg", u + D, Y_BRZEG - 0.06, v, r + 0.9, 0.14, "pu_palma_ciemna", ry=rnd.uniform(8, 80))
            krazek(s, "Trawa oazy", u + D, Y_BRZEG, v, r, 0.2, "pu_palma", ry=rnd.uniform(8, 80))
            _zapisz_krazek(K, u + D, v, r, Y_BRZEG)
    with s.grupa("Teren/Polanki/przedbramie"), s.cechy(kolizja=False, cien=False):
        krazek(s, "Polanka", 1864.0 + D, Y_BRZEG, 0.0, 13.0, 0.2, "pu_piasek_jasny", ry=23.0)
        _zapisz_krazek(K, 1864.0 + D, 0.0, 13.0, Y_BRZEG)


def posadzka_ruin(s, K, st):
    """Posadzka Sphinx Ruins pod pętlą Sfinksa: siatka płyt piaskowca 5,6 st w trzech odcieniach (część brakuje, część
    przekrzywiona, co któraś turkusowa), pośrodku mozaika słońca: złoty krążek i 12 promieni. Wszystko płaskie, bez
    kolizji (wierzch ≤ 0,31)."""
    rnd = K.rnd_teren
    cu, cv = st["srodek"]
    n = 0
    with s.grupa("Teren/Posadzka/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
        krok = 5.6
        for i in range(-6, 7):
            for j in range(-6, 7):
                u, v = cu + i * krok + rnd.uniform(-0.3, 0.3), cv + j * krok + rnd.uniform(-0.3, 0.3)
                if abs(v) > 34.5 or ((u - cu) / 34.0) ** 2 + ((v - cv) / 32.0) ** 2 > 1.0 or rnd.random() < 0.16:
                    continue
                if math.hypot(u - cu, v - cv) < 8.5:
                    continue                                   # miejsce na mozaikę
                kol = rnd.choice(("pu_kafel_krem", "pu_kafel_krem", "pu_ochra_jasna", "pu_herbatnik_jasny", "pu_turkus_jasny"))
                s.blok("Posadzka", (u, Y_POLANKA - 0.06, v), (krok - 0.5, 0.12, krok - 0.5), kol, rot=(0, rnd.uniform(-6, 6), 0))
                n += 1
        krazek(s, "Mozaika słońca", cu, Y_POLANKA, cv, 8.6, 0.12, "pu_kafel_krem", ry=11.0)
        krazek(s, "Mozaika słońca", cu, Y_POLANKA + 0.02, cv, 6.4, 0.06, "pu_turkus_jasny", ry=37.0)
        krazek(s, "Mozaika słońca", cu, Y_POLANKA + 0.04, cv, 2.6, 0.06, "pu_zloto", ry=53.0)
        for i in range(12):
            a = 30.0 * i
            with s.uklad(pos=(cu, 0.0, cv), obrot=(0, a, 0)):
                s.blok("Mozaika promień", (4.4, Y_POLANKA + 0.01, 0.0), (2.6, 0.06, 0.7 if i % 2 else 1.1), "pu_zloto" if i % 2 == 0 else "pu_koral")
    return n


def trakt(s, K, Z):
    """Karawanowy Trakt: jasnokremowa ubita ścieżka po osi (v_sciezki) odcinkami ok. 7,5–9 st, na przemian
    0,36 / 0,38, z kolizją; pod nią szersze, ciemniejsze obrzeże (rysuje brzeg — jasny Trakt na jasnym piasku
    musi mieć kontur); dwie koleiny wozów; od Schodów Świątyni płyty piaskowca z turkusowymi wstawkami. Nad taflami
    mostki (Przejscia/Mostki): kaflowy nad Kanałem Oazy, z desek z cukierkowymi słupkami nad solanką. Zwraca liczbę
    odcinków."""
    rnd = K.rnd_sciezka
    n = 0
    u_plyty = 1628.0 + D
    with s.grupa("Sciezka"):
        for a, b in ODCINKI_SCIEZKI:
            pts = [a]
            u = a
            while u < b - 1e-6:
                u = min(b, u + rnd.uniform(7.5, 9.0))
                if b - u < 4.0:
                    u = b
                pts.append(u)
            for u0, u1 in zip(pts, pts[1:]):
                y = 0.40 if n == 0 else (0.38 if n % 2 == 0 else 0.36)        # pierwszy odcinek leży na Dróżce Dżungli
                szer = SZER_SCIEZKI + 0.4                  # stała szerokość i styk w osi: inaczej brzeg wychodzi schodkami (Studio 16.12)
                nach = (v_sciezki(u1) - v_sciezki(u0)) / (u1 - u0)            # zakładki 0,6 przedłużają odcinek w jego kierunku
                pa, pb = (u0 - 0.6, y, v_sciezki(u0) - 0.6 * nach), (u1 + 0.6, y, v_sciezki(u1) + 0.6 * nach)
                kamien = u0 >= u_plyty
                sol = (u0 + u1) / 2.0 > 1206.0 + D and (u0 + u1) / 2.0 < 1424.0 + D     # Solny Bród i Whirl Flats: szersze obrzeże
                with s.cechy(kolizja=False, cien=False):
                    wstega(s, "Trakt obrzeże", (pa[0], Y_OBRZEZE, pa[2]), (pb[0], Y_OBRZEZE, pb[2]), szer + (2.6 if sol else 1.4), 0.3,
                           "pu_ochra_ciemna" if kamien else "pu_piasek_ciemny")
                with s.cechy(cien=False):
                    wstega(s, "Trakt płyty" if kamien else "Trakt", pa, pb, szer, 0.3,
                           "pu_kafel_krem" if kamien else "pu_trakt")
                with s.cechy(kolizja=False, cien=False):
                    if kamien:
                        x = u0 + 0.9
                        while x < u1 - 1.2:
                            dl = rnd.uniform(2.2, 3.2)
                            for dv in (-2.1, 2.1):
                                vv = v_sciezki(x + dl / 2.0) + dv + rnd.uniform(-0.25, 0.25)
                                s.blok("Płyta Traktu", (x + dl / 2.0, y + 0.03, vv), (dl - 0.3, 0.06, 3.7),
                                       rnd.choice(("pu_ochra_jasna", "pu_herbatnik_jasny", "pu_ochra_jasna", "pu_turkus_jasny")),
                                       rot=(0, rnd.uniform(-4, 4), 0))
                            x += dl
                    else:
                        for dv in (-1.9, 1.9):
                            wstega(s, "Koleina", (pa[0] + 0.4, y + 0.03, pa[2] + dv), (pb[0] - 0.4, y + 0.03, pb[2] + dv), 0.5, 0.05,
                                   "pu_trakt_cien")
                n += 1
    with s.grupa("Przejscia/Mostki"):
        for k, (a, b) in enumerate(ROWY):
            u0, u1 = a - 2.5, b + 2.5
            if k == 0:
                with s.cechy(cien=False):
                    wstega(s, "Mostek kafle", (u0, 0.42, 0.0), (u1, 0.42, 0.0), 12.0, 0.4, "pu_kafel_krem")
                with s.cechy(kolizja=False, cien=False):
                    for i, uu in enumerate((u0 + 1.6, (u0 + u1) / 2.0, u1 - 1.6)):
                        for vv in (-3.4, 0.0, 3.4):
                            s.blok("Mostek romb", (uu, 0.44, vv), (1.5, 0.05, 1.5), "pu_turkus" if (i + int(vv)) % 2 == 0 else "pu_rozowy",
                                   rot=(0, 45, 0))
                    for vv in (-5.6, 5.6):
                        wstega(s, "Mostek listwa", (u0, 0.445, vv), (u1, 0.445, vv), 0.5, 0.05, "pu_turkus")
                for uu in (u0 + 0.8, (u0 + u1) / 2.0, u1 - 0.8):
                    for vv in (-6.3, 6.3):
                        s.walec("Mostek słupek", (uu, 0.5, vv), 0.45, 1.0, "pu_ochra", os="y")
                        with s.cechy(kolizja=False, cien=False):
                            s.kula("Mostek gałka", (uu, 1.15, vv), 0.85, "pu_turkus")
            else:
                with s.cechy(cien=False):
                    wstega(s, "Mostek deski", (u0, 0.41, 0.0), (u1, 0.41, 0.0), 12.0, 0.37, "pu_karmel_jasny")
                with s.cechy(kolizja=False, cien=False):
                    for vv in (-4.2, -1.4, 1.4, 4.2):
                        wstega(s, "Mostek deski", (u0 + 0.3, 0.44, vv), (u1 - 0.3, 0.44, vv), 0.28, 0.05, "pu_karmel")
                for uu in (u0 + 0.8, u0 + (u1 - u0) / 3.0, u0 + 2 * (u1 - u0) / 3.0, u1 - 0.8):
                    for vv in (-6.3, 6.3):
                        s.walec("Mostek słupek", (uu, 0.25, vv), 0.4, 0.5, "pu_czerwien", os="y")
                        with s.cechy(kolizja=False, cien=False):
                            s.walec("Mostek słupek", (uu, 0.7, vv), 0.4, 0.4, "pu_biel", os="y")
                            s.walec("Mostek słupek", (uu, 1.05, vv), 0.4, 0.3, "pu_czerwien", os="y")
                            s.kula("Mostek gałka", (uu, 1.3, vv), 0.7, "pu_biel")
            K.zajmij((a + b) / 2.0, 0.0, 7.0)
    return n


def tropy(s, K):
    """Wydeptana pętla 2,4 st po węzłach każdej strefy (widać, gdzie chodzą potwory), w węzłach krążki."""
    for st in K.strefy:
        kol = TROPY[st["podbiom"]]
        with s.grupa("Teren/Tropy/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
            pts = st["trasa"] + [st["trasa"][0]]
            for a, b in zip(pts, pts[1:]):
                wstega(s, "Bruzda", (a[0], Y_TROP, a[1]), (b[0], Y_TROP, b[1]), 2.4, 0.06, kol)
            for a in st["trasa"]:
                krazek(s, "Bruzda", a[0], Y_TROP - 0.002, a[1], 1.2, 0.06, kol, ry=0.0)


def zmarszczki(s, K, ile=44):
    """Zmarszczki piasku: płaskie łukowate kreski z dwóch odcinków, w poprzek wiatru (wzdłuż v), na piasku pola gry —
    najwięcej w Rolling Dunes; w niecce solnej zamiast nich pęknięcia soli (jasne kreski w trzy strony). Zwraca liczbę."""
    rnd = K.rnd_teren
    wagi = {"kulnica": 3.0, "wawoz": 1.6, "wejscie": 1.2, "krag": 0.8}      # niecka solna: skorupa_soli zamiast zmarszczek
    n = 0
    with s.grupa("Teren/Zmarszczki"), s.cechy(kolizja=False, cien=False):
        for _ in range(ile * 8):
            if n >= ile:
                break
            u = rnd.uniform(944.0 + D, 1846.0 + D)
            v = rnd.uniform(-33.0, 33.0)
            o = K.odcinek(u)
            if rnd.random() * 3.0 > wagi.get(o, 0.0) or K.w_wodzie(u, 3.0) or K.min_pole("d_sciezka", u, v, 3.5) < 0.6:
                continue
            if not K.wolne(u, v, 2.5):
                continue
            if o == "wirowisko":
                for i in range(3):
                    a = math.radians(120 * i + rnd.uniform(-25, 25))
                    dl = rnd.uniform(1.6, 3.2)
                    wstega(s, "Pęknięcie soli", (u, Y_ZMARSZCZKA, v), (u + dl * math.cos(a), Y_ZMARSZCZKA, v + dl * math.sin(a)),
                           0.22, 0.26, "pu_biel")
            else:
                dl = rnd.uniform(2.4, 4.4)
                wyg = rnd.uniform(0.3, 0.7) * rnd.choice((-1, 1))
                kol = "pu_piasek_ciemny" if o != "krag" else "pu_lila"
                wstega(s, "Zmarszczka", (u, Y_ZMARSZCZKA, v - dl), (u + wyg, Y_ZMARSZCZKA, v), 0.3, 0.26, kol)
                wstega(s, "Zmarszczka", (u + wyg, Y_ZMARSZCZKA, v), (u, Y_ZMARSZCZKA, v + dl), 0.3, 0.26, kol)
            n += 1
    return n


def skorupa_soli(s, K, ile=8):
    """Sześciokątne pęknięcia skorupy solnej w Whirl Flats: `ile` łat po 3–4 sześciokąty o boku 3,4–4,6 ze wspólnymi
    krawędziami (jasne grzbiety soli na przyciemnionej niecce, ΔL* ≈ 9), płaskie (wierzch 0,30), bez kolizji i cienia;
    krawędzie na Trakcie pominięte. Łaty rozłożone równo wzdłuż przegrody (po dwie na kojec, po obu stronach Traktu).
    Zwraca liczbę krawędzi."""
    rnd = K.rnd_teren
    q = K.przegrody["wirowisko"]
    n = 0
    n_plat = 0
    s3 = math.sqrt(3.0)
    with s.grupa("Teren/SkorupaSoli"), s.cechy(kolizja=False, cien=False):
        for k in range(ile):
            a = rnd.uniform(3.4, 4.6)
            u = q["u_od"] + (q["u_do"] - q["u_od"]) * (k + 0.5) / ile + rnd.uniform(-6.0, 6.0)
            v = (1 if k % 2 else -1) * rnd.uniform(11.0, 27.0)
            obr = math.radians(rnd.uniform(0, 60))
            srodki = [(0.0, 0.0), (s3 * a * math.cos(math.radians(30)), s3 * a * math.sin(math.radians(30))),
                      (s3 * a * math.cos(math.radians(-30)), s3 * a * math.sin(math.radians(-30)))]
            if k % 3 == 0:
                srodki.append((3.0 * a, 0.0))
            # płaty różowej skorupy na błękitnej panwi: dwa pierwsze sześciokąty łaty wypełnione płaskim krążkiem
            for cx, cz in srodki[:2]:
                x = cx - 1.5 * a
                px, pz = u + x * math.cos(obr) - cz * math.sin(obr), v + x * math.sin(obr) + cz * math.cos(obr)
                if abs(pz) < 34.0 and K.min_pole("d_sciezka", px, pz, a * 0.75) > 1.2 and q["u_od"] + 3.0 < px < q["u_do"] - 3.0:
                    krazek(s, "Skorupa płat", px, 0.292, pz, a * 0.74, 0.05, "pu_sol_zagroda", ry=rnd.uniform(8, 80))
                    n_plat += 1
            kraw = {}
            for cx, cz in srodki:
                w = [(cx + a * math.cos(math.radians(60 * j)), cz + a * math.sin(math.radians(60 * j))) for j in range(6)]
                for p1, p2 in zip(w, w[1:] + w[:1]):
                    klucz = tuple(sorted(((round(p1[0], 2), round(p1[1], 2)), (round(p2[0], 2), round(p2[1], 2)))))
                    kraw[klucz] = (p1, p2)
            for p1, p2 in kraw.values():
                pp = []
                for x, z in (p1, p2):
                    x -= 1.5 * a
                    pp.append((u + x * math.cos(obr) - z * math.sin(obr), v + x * math.sin(obr) + z * math.cos(obr)))
                (x1, z1), (x2, z2) = pp
                xm, zm = (x1 + x2) / 2.0, (z1 + z2) / 2.0
                if max(abs(z1), abs(z2)) > 36.0 or K.min_pole("d_sciezka", xm, zm, a / 2.0 + 0.3) < 0.9 or K.w_wodzie(xm, 1.0) \
                        or not (q["u_od"] + 1.0 < xm < q["u_do"] - 1.0):
                    continue
                wstega(s, "Skorupa soli", (x1, Y_ZMARSZCZKA, z1), (x2, Y_ZMARSZCZKA, z2), 0.3, 0.2, "pu_sol_jasna")
                n += 1
    return n
