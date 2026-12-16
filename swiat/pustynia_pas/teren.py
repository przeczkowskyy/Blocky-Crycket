# -*- coding: utf-8 -*-
"""Grunt Pustyni: płyta z kolizją (wierzch 0), plamy gruntu (piasek brzoskwiniowy, różowa niecka solna, koralowy wąwóz,
piaskowiec ruin, liliowy piasek Kręgu, śnieg zapowiedzi Gór), tafle przejść bez kolizji (turkusowy Kanał Oazy, różowa
solanka Solnego Brodu — brodzi się), okrągłe polanki pod kojcami, posadzka ruin z mozaiką słońca, Karawanowy Trakt
(jasnokremowy, z ciemniejszym obrzeżem i koleinami wozów), mostki, wydeptane pętle potworów i zmarszczki piasku.

Poziomy wierzchów co 0,05 (Paweł 16.12.2026: „tekstury gliczują” — przy 0,01–0,03 płaszczyzny migotały): plama gruntu
0,05; brzegi polanki 0,10 / 0,15; polanka / posadzka 0,20; zmarszczka i pętla 0,25; obrzeże Traktu 0,30; Trakt 0,35
(z kolizją); koleiny 0,40. Resztę nakładek (rzeczy losowe, sklejenia krótkiej mapy) rozsuwa swiat/biomy/rozwarstwienie.py,
a pilnuje swiat/biomy/migotanie.py. WODA leży w prawdziwym korycie: płyta ma tam przerwę, dno −0,85, tafla −0,30 (z kolizją
dna — brodzi się), a nad nią garbaty mostek z desek z poręczami (wierzch do 2,3; wzór: mostek Lasu).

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

Y_PLAMA, Y_BRZEG, Y_POLANKA, Y_ZMARSZCZKA, Y_TROP, Y_OBRZEZE, Y_TRAKT = 0.05, 0.15, 0.20, 0.25, 0.25, 0.30, 0.35
Y_WODA, Y_DNO, Y_MOST = -0.30, -0.85, 2.1      # tafla, dno koryta, szczyt mostka
NAJAZDY = (4.0, 5.5)                           # najazd mostka za brzegiem (Kanał Oazy krócej: plac walki sr1 zaczyna się na u 2898)
POLE_V = 37.5
WODA_NAZWY = ("Woda", "Toń", "Kanał", "Solanka", "Staw", "Piana")
# koryta w poprzek pasa (ROWY): (nazwa tafli, kolor, kolor pasa przy brzegu, kolor dna) — oba niebieskie, żeby woda była wodą
WODY = [("Kanał", "pu_turkus", "pu_turkus_jasny", "pu_turkus_gleboki"), ("Kanał", "pu_turkus", "pu_turkus_jasny", "pu_turkus_gleboki")]
V_WODY = 64.0
# grunt (plamy na płycie): (u od, u do, nazwa, kolor pola gry, kolor pod kulisami)
PLAMY = [
    (936.5 + D, 1006.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),         # Oaza Przybycia (od bramy Dżungli)
    (1014.0 + D, 1211.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),        # Rolling Dunes
    (1225.0 + D, 1420.0 + D, "Plama soli", "pu_rozowy_piasek", "pu_rozowy_piasek"),     # Whirl Flats — różowy piasek pod kryształami
    (1420.0 + D, 1436.0 + D, "Plama piasku", "pu_koral_jasny", "pu_koral"),         # Skalny Łuk
    (1436.0 + D, 1628.0 + D, "Plama piasku", "pu_piasek", "pu_koral_jasny"),        # Cactus Canyon
    (1628.0 + D, 1756.0 + D, "Plama piaskowca", "pu_ochra_jasna", "pu_ochra"),      # Schody, Sphinx Ruins, Brama Kotów
    (1756.0 + D, 1850.0 + D, "Plama piasku", "pu_lila_jasna", "pu_lila"),           # Hourglass Ring — liliowy piasek
    (1850.0 + D, 1880.0 + D, "Plama piasku", "pu_piasek", "pu_piasek_cien"),        # przedbramie
    (1880.0 + D, 1906.0 + D, "Plama śniegu", "pu_snieg", "pu_lod"),                 # zapowiedź Gór
]
# zagrody: (ziemia — o ton ciemniejsza od gruntu strefy, ΔL* ≥ 5; brzeg; zewnętrzny stopień brzegu — najciemniejszy)
POLANKI = {"kulnica": ("pu_piasek_cien", "pu_piasek_ciemny", "pu_piasek_brzeg"), "wirowisko": ("pu_piasek", "pu_sol_roz_ciemny", "pu_sol_brzeg"),
           "wawoz": ("pu_koral_jasny", "pu_koral", "pu_koral_brzeg")}
TROPY = {"kulnica": "pu_piasek_ciemny", "wirowisko": "pu_piasek_cien", "wawoz": "pu_koral", "ruiny": "pu_ochra_ciemna"}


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
    """Płyta z kolizją (od bramy Dżungli; pod łąką Dżungli do u 2846 leżą dwie płyty — to bez znaczenia) z przerwami na
    koryta wody i plamy gruntu pola gry; pod kulisami ton ciemniejszy."""
    u0, u1 = U_PLYTY
    brzegi = [u0] + [x for r in ROWY for x in r] + [u1]
    with s.grupa("Teren/Grunt"), s.cechy(cien=False):
        for a, b in zip(brzegi[::2], brzegi[1::2]):
            s.blok("Płyta", ((a + b) / 2.0, -1.0, 0.0), (b - a, 2.0, 2 * V_MAX), "pu_piasek_cien")
        for a, b in ROWY:                                      # za kulisami koryto się kończy
            for zn in (-1, 1):
                s.blok("Płyta", ((a + b) / 2.0, -1.0, zn * (V_WODY + V_MAX) / 2.0), (b - a, 2.0, V_MAX - V_WODY), "pu_piasek_cien")
    with s.grupa("Teren/Plamy"), s.cechy(kolizja=False, cien=False):
        for a, b, nazwa, kol, kol_k in PLAMY:
            s.blok(nazwa, ((a + b) / 2.0, Y_PLAMA - 0.1, 0.0), (b - a, 0.2, 2 * POLE_V), kol)
            for zn in (-1, 1):
                s.blok(nazwa, ((a + b) / 2.0, Y_PLAMA - 0.1, zn * 62.5), (b - a, 0.2, 50.0), kol_k)


def wody(s, K):
    """Dwa koryta w poprzek pasa (|v| ≤ 64): dno z kolizją 0,85 pod piaskiem, turkusowa tafla 0,30 pod piaskiem, jaśniejszy
    pas płycizny przy brzegach i kilka białych pierścieni piany. Kanał Oazy ma brzegi z kafli, bród — z okrągłych kamieni."""
    rnd = K.rnd_woda
    for nr, ((a, b), (nazwa, kol, kol_b, kol_d)) in enumerate(zip(ROWY, WODY)):
        uc = (a + b) / 2.0
        with s.grupa("Teren/Woda"), s.cechy(cien=False):
            s.blok("Dno koryta", (uc, Y_DNO - 0.5, 0.0), (b - a, 1.0, 2 * V_WODY), kol_d)
            with s.cechy(kolizja=False):
                s.blok(nazwa, (uc, Y_WODA - 0.1, 0.0), (b - a, 0.2, 2 * V_WODY), kol)
                for uu in (a + 0.7, b - 0.7):
                    s.blok(nazwa, (uu, Y_WODA - 0.02, 0.0), (1.4, 0.14, 2 * V_WODY), kol_b)
                for i in range(9):
                    v = -56.0 + 14.0 * i + rnd.uniform(-4.0, 4.0)
                    if abs(v) < 8.5:
                        continue
                    uu, r = uc + rnd.uniform(-1.0, 1.0) * (b - a - 5.5) / 2.0, rnd.uniform(0.7, 1.1)
                    krazek(s, "Piana", uu, Y_WODA + 0.05, v, r, 0.06, "pu_biel", ry=rnd.uniform(5, 85))
                    krazek(s, "Piana", uu, Y_WODA + 0.10, v, r * 0.66, 0.06, kol, ry=rnd.uniform(5, 85))
        with s.grupa("Przejscia/Brzegi"), s.cechy(kolizja=False, cien=False):
            for uu in (a, b):
                v, k = -62.0, 0
                while v < 62.0:
                    if nr == 0:
                        if abs(v + 1.9) > 7.6:                 # pod mostkiem kafli nie ma
                            s.blok("Kafel brzegu", (uu, 0.0, v + 1.9), (1.7, 0.6, 3.7), "pu_kafel_krem" if k % 2 else "pu_turkus_jasny")
                        v += 3.8
                    else:
                        r = rnd.uniform(0.75, 1.35)
                        if abs(v + r) > 7.8:
                            s.walec("Kamień brzegu", (uu + rnd.uniform(-0.25, 0.25), 0.0, v + r), r, rnd.uniform(0.6, 1.1),
                                    ("pu_piasek_jasny", "pu_sol_roz", "pu_piasek_cien")[k % 3], os="y", rot=(0, rnd.uniform(5, 85), 0))
                        v += 2 * r + rnd.uniform(0.0, 0.5)
                    k += 1


def most_garbaty(s, K, a, b, najazd, deski, porecz, galka, n=9):
    """Garbaty mostek nad korytem a…b (Paweł 16.12: „mostki nad wodą na podwyższeniach”, wzór: mostek nad Strumykiem w
    Lesie): n desek na przemian w dwóch kolorach po łuku sinusa (od Traktu 0,34 do Y_MOST), gruby bok pod deskami,
    krawężniki, słupki z gałkami i poręcz, kamienne przyczółki. Szer. 12, kolizja w deskach i krawężnikach."""
    u0, u1 = a - najazd, b + najazd

    def y(t):
        return 0.36 + (Y_MOST - 0.36) * math.sin(math.pi * t) ** 1.15
    pkt = [(u0 + (u1 - u0) * i / n, y(i / n)) for i in range(n + 1)]
    with s.grupa("Przejscia/Mostki"):
        for i, ((ua, ya), (ub, yb)) in enumerate(zip(pkt, pkt[1:])):
            wstega(s, "Most deska", (ua, ya, 0.0), (ub, yb, 0.0), 12.0, 0.42, deski[i % 2])
            for zn in (-1, 1):
                wstega(s, "Most bok", (ua, ya + 0.34, zn * 6.15), (ub, yb + 0.34, zn * 6.15), 0.62, 1.05, porecz[0])
        for zn in (-1, 1):
            szczyty = []
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                uu, yy = u0 + (u1 - u0) * t + (0.35 if t == 0 else -0.35 if t == 1 else 0.0), y(t)
                h = 1.5
                s.walec("Most słupek", (uu, yy + h / 2.0 - 0.2, zn * 6.15), 0.42, h + 0.4, porecz[1], os="y")
                with s.cechy(kolizja=False):
                    s.walec("Most słupek pas", (uu, yy + 0.95, zn * 6.15), 0.5, 0.35, porecz[0], os="y")
                    s.kula("Most gałka", (uu, yy + h + 0.35, zn * 6.15), 1.15, galka)
                szczyty.append((uu, yy + 1.25, zn * 6.15))
            with s.cechy(kolizja=False):
                for p, q in zip(szczyty, szczyty[1:]):
                    s.belka("Most poręcz", p, q, 0.3, porecz[1], "SmoothPlastic")
        with s.cechy(kolizja=False, cien=False):
            for uu in (a - 0.6, b + 0.6):                      # przyczółki pod pomostem
                s.blok("Most przyczółek", (uu, 0.1, 0.0), (1.9, 1.9, 12.9), "pu_ochra")
    K.zajmij((a + b) / 2.0, 0.0, 8.0)


def polanki(s, K):
    """Zagrody pod kojcami (przepis „zagroda / plac walki” ze skilla budowanie-map). Obrys to „koniczyna”: po jednym
    krążku na każdy węzeł pętli (r ≥ 12,7 — cały plac walki r 12 leży NA ziemi zagrody, a brzeg tuż za nim) i krążek
    środka; dwa płaty na skosach są większe (r 14–15), w każdej zagrodzie inne — obrys nierówny, nie koło. Każdy płat
    to trzy krążki schodkowo (r + 1,6 / + 0,8 / r, wierzchy 0,10 / 0,15 / 0,20) w kolorach coraz ciemniejszych ku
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
            for dr, y, kol in ((1.6, 0.10, k_z), (0.8, Y_BRZEG, k_b), (0.0, Y_POLANKA, k_w)):
                for u, v, r in (platy if not dr else platy[1:]):
                    krazek(s, "Polanka brzeg" if dr else "Polanka", u, y, v, r + dr, y + 0.1, kol, ry=rnd.uniform(8, 80))
            for u, v, r in platy:
                _zapisz_krazek(K, u, v, r, Y_POLANKA)
    with s.grupa("Teren/Polanki/wejscie"), s.cechy(kolizja=False, cien=False):
        # trawa oazy: zielone krążki wokół stawu, karawany, namiotu i stanowiska jajka (wszystko w u 2814–2866 — dalej
        # krótka mapa ma cięcie)
        for u, v, r in ((977.0, -25.0, 11.0), (964.0, -30.5, 6.5), (952.0, 28.0, 8.5), (963.0, 31.5, 5.5), (973.0, 23.0, 11.0), (945.0, -31.0, 6.0)):
            v = max(-37.0 + r, min(37.0 - r, v))
            krazek(s, "Trawa oazy brzeg", u + D, 0.10, v, r + 0.9, 0.2, "pu_palma_ciemna", ry=rnd.uniform(8, 80))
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
                s.blok("Posadzka", (u, Y_POLANKA - 0.06, v), (krok * 0.74, 0.12, krok * 0.74), kol, rot=(0, rnd.uniform(-3, 3), 0))   # 0,74: krótka mapa ściska odstępy do 0,815
                n += 1
        krazek(s, "Mozaika słońca", cu, Y_POLANKA, cv, 8.6, 0.12, "pu_kafel_krem", ry=11.0)
        krazek(s, "Mozaika słońca", cu, Y_POLANKA + 0.05, cv, 6.4, 0.1, "pu_turkus_jasny", ry=37.0)
        krazek(s, "Mozaika słońca", cu, Y_POLANKA + 0.10, cv, 2.6, 0.1, "pu_zloto", ry=53.0)
        for i in range(12):
            a = 30.0 * i
            with s.uklad(pos=(cu, 0.0, cv), obrot=(0, a, 0)):
                s.blok("Mozaika promień", (4.4, Y_POLANKA + 0.07, 0.0), (2.6, 0.1, 0.7 if i % 2 else 1.1), "pu_zloto" if i % 2 == 0 else "pu_koral")
    return n


def trakt(s, K, Z):
    """Karawanowy Trakt: jasnokremowa ubita ścieżka po osi (v_sciezki) odcinkami ok. 7,5–9 st, wierzch 0,35,
    z kolizją (nad korytami przerwa — tam są mostki); pod nią szersze, ciemniejsze obrzeże (rysuje brzeg — jasny Trakt na jasnym piasku
    musi mieć kontur); dwie koleiny wozów; od Schodów Świątyni płyty piaskowca z turkusowymi wstawkami. Nad taflami
    garbate mostki (most_garbaty): kremowo-turkusowy nad Kanałem Oazy, z desek z cukierkowymi słupkami nad brodem.
    Zwraca liczbę odcinków."""
    rnd = K.rnd_sciezka
    n = 0
    u_plyty = 1628.0 + D
    with s.grupa("Sciezka"):
        kawalki = []
        for a, b in ODCINKI_SCIEZKI:
            for (ra, rb), naj in zip(ROWY, NAJAZDY):
                if a < ra < b:
                    kawalki.append((a, ra - naj - 0.2))
                    a = rb + naj + 0.2
            kawalki.append((a, b))
        for a, b in kawalki:
            pts = [a]
            u = a
            while u < b - 1e-6:
                u = min(b, u + rnd.uniform(7.5, 9.0))
                if b - u < 4.0:
                    u = b
                pts.append(u)
            for u0, u1 in zip(pts, pts[1:]):
                y = Y_TRAKT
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
                                s.blok("Płyta Traktu", (x + dl / 2.0, y + 0.05, vv), (dl * 0.8 - 0.2, 0.1, 3.7),
                                       rnd.choice(("pu_ochra_jasna", "pu_herbatnik_jasny", "pu_ochra_jasna", "pu_turkus_jasny")),
                                       rot=(0, rnd.uniform(-2, 2), 0))
                            x += dl
                    else:
                        for dv in (-1.9, 1.9):
                            wstega(s, "Koleina", (pa[0] + 0.4, y + 0.05, pa[2] + dv), (pb[0] - 0.4, y + 0.05, pb[2] + dv), 0.5, 0.1,
                                   "pu_trakt_cien")
                n += 1
    most_garbaty(s, K, *ROWY[0], NAJAZDY[0], deski=("pu_kafel_krem", "pu_turkus_jasny"), porecz=("pu_turkus", "pu_kafel_krem"), galka="pu_zloto")
    most_garbaty(s, K, *ROWY[1], NAJAZDY[1], deski=("pu_karmel_jasny", "pu_karmel"), porecz=("pu_czerwien", "pu_biel"), galka="pu_czerwien", n=11)
    return n


def tropy(s, K):
    """Wydeptana pętla 2,4 st po węzłach każdej strefy (widać, gdzie chodzą potwory), w węzłach krążki."""
    for st in K.strefy:
        kol = TROPY[st["podbiom"]]
        with s.grupa("Teren/Tropy/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
            pts = st["trasa"] + [st["trasa"][0]]
            for a, b in zip(pts, pts[1:]):
                wstega(s, "Bruzda", (a[0], Y_TROP, a[1]), (b[0], Y_TROP, b[1]), 2.4, 0.1, kol)
            for a in st["trasa"]:
                krazek(s, "Bruzda", a[0], Y_TROP, a[1], 1.2, 0.1, kol, ry=0.0)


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
