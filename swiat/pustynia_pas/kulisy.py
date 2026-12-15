# -*- coding: utf-8 -*-
"""Kulisy Pustyni: po obu stronach pola gry (|v| 36–64) wydmy-bezy, mesy-torty, kaktusy z kulek, palmy oazy, kryształy
soli, kolumny i obeliski; w Cactus Canyon ściany wąwozu z warstw jak tort; za nimi tło (|v| 66–80) z wyblakłych mes
i wydm; w głębi lewych kulis Pastelowa Piramida; mosty linowe, latawce, chmurki; niewidzialne ściany; drobiazgi przy
Trakcie i w polu gry. Rzędy jak w lesie-pasie, Bagnie i Dżungli: skraj (niski, bez kolizji), przód (kolizja pnia /
trzonu), drugi rząd i głąb (bez kolizji), tło (bez kolizji i cienia).

Kulisy Pustyni zaczynają się na u 2850: do u 2846 stoją kulisy Dżungli-pasa (jej zestaw „pustynia”: palmy i kaktusy).
Grupy: Kulisy/<Lewa|Prawa>/O_<nn> i Tlo/<Lewa|Prawa>/O_<nn> co 64 st (w Studio LevelOfDetail = StreamingMesh).

STYL (STYL_CANDY.md): duże bryły tła to walce i kule lekko obrócone wokół pionu (przycinarka przesuwa je, nie ściska);
gęstość drobiazgów jak w jasnym lesie: kępki z 3–5 źdźbeł, kwiatki, kamyki przy ścieżce, lampiony, proporczyki.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.las_pas.kontekst import SZER_SCIEZKI, WIDOCZNA_SCIANA  # noqa: E402
from swiat.las_pas.kulisy import ODCIEN, _losuj, bez_kolizji  # noqa: E402
from swiat.las_pas.zasady import postaw  # noqa: E402
from swiat.pustynia_pas import miejsca, rosliny  # noqa: E402
from swiat.pustynia_pas.kontekst import D, ODCINKI_SCIEZKI, U_MAX, U_MIN, U_SCIANY, v_sciezki  # noqa: E402
from swiat.pustynia_pas.teren import y_gruntu  # noqa: E402

U_KULIS = 970.0 + D
ODCINEK_KULIS = 64.0
PAL, KAK, OPU, BEZ, MES, SKA, KRY, KOL, OBE, SOS, GOR = ("palma", "kaktus", "opuncja", "beza", "mesa", "skala", "krysztal", "kolumna",
                                                          "obelisk", "sosna", "gora")
# zestaw na odcinek: przód (rodzina, waga, skala), krok przodu, skraj (rodzina, waga), drugi rząd i głąb (rodzina, waga),
# kolor wydm, kolory mes
ZESTAW = {
    "wejscie": {"przod": [(PAL, 5, (0.9, 1.15)), (MES, 1, (0.85, 1.0)), (KAK, 1, (1.2, 1.5)), (BEZ, 2, (0.8, 1.0))], "krok": 7.5,
                "skraj": [("kwiatki", 3), ("trawa", 3), ("krzaczek", 1), ("kulka", 1)], "drugi": [(BEZ, 3), (PAL, 3), (MES, 2)],
                "glab": [(MES, 2), (BEZ, 3)], "wydma": "pu_piasek", "mesa": rosliny.WARSTWY},
    "kulnica": {"przod": [(BEZ, 5, (0.8, 1.05)), (KAK, 2, (1.2, 1.6)), (MES, 1, (0.85, 1.0)), (PAL, 1, (0.9, 1.05))], "krok": 7.5,
                "skraj": [("krzaczek", 3), ("kulka", 2), ("kamyki", 2), ("kwiatki", 2), ("kula", 2)], "drugi": [(BEZ, 5), (MES, 2)],
                "glab": [(BEZ, 3), (MES, 2)], "wydma": "pu_piasek", "mesa": rosliny.WARSTWY},
    "wirowisko": {"przod": [(KRY, 4, (1.6, 2.6)), (BEZ, 2, (0.8, 1.0)), (MES, 1, (0.85, 1.0))], "krok": 7.5,
                  "skraj": [("krysztalek", 3), ("kamyki_soli", 2), ("krzaczek_soli", 1), ("kwiatki", 1)], "drugi": [(KRY, 2), (BEZ, 3), (MES, 1)],
                  "glab": [(MES, 2), (BEZ, 2)], "wydma": "pu_sol", "mesa": ("pu_sol_roz", "pu_lila_jasna", "pu_sol_roz_ciemny", "pu_smietana", "pu_lila")},
    "wawoz": {"przod": [(KAK, 3, (1.1, 1.5)), (OPU, 2, (1.0, 1.3)), (SKA, 2, (0.8, 1.1))], "krok": 9.0,
              "skraj": [("kulka", 3), ("kwiatki", 2), ("kamyki", 2), ("trawa_mieta", 1)], "drugi": [(MES, 5), (BEZ, 1)],
              "glab": [(MES, 4), (BEZ, 1)], "wydma": "pu_koral_jasny", "mesa": rosliny.WARSTWY},
    "ruiny": {"przod": [(KOL, 3, (1.3, 1.7)), (OBE, 1, (0.9, 1.2)), (PAL, 2, (0.9, 1.1)), (MES, 1, (0.85, 1.0)), (SKA, 1, (0.9, 1.2))], "krok": 7.5,
              "skraj": [("kwiatki", 2), ("kamyki", 2), ("trawa", 2), ("urna", 1)], "drugi": [(MES, 2), (BEZ, 2), (KOL, 1)],
              "glab": [(MES, 3), (BEZ, 1)], "wydma": "pu_ochra_jasna", "mesa": ("pu_ochra", "pu_ochra_jasna", "pu_koral_jasny", "pu_kafel_krem", "pu_herbatnik")},
    "krag": {"przod": [(OBE, 2, (0.9, 1.3)), (KOL, 1, (1.3, 1.6)), (MES, 2, (0.85, 1.0)), (BEZ, 2, (0.8, 1.0))], "krok": 7.5,
             "skraj": [("kamyki_lila", 2), ("kwiatki", 2), ("kulka", 1)], "drugi": [(MES, 3), (BEZ, 2)], "glab": [(MES, 3), (BEZ, 1)],
             "wydma": "pu_lila_jasna", "mesa": ("pu_lila", "pu_koral_jasny", "pu_lila_jasna", "pu_koral", "pu_smietana")},
    "przedbramie": {"przod": [(PAL, 1, (0.9, 1.05)), (MES, 2, (0.85, 1.0)), (SOS, 2, (1.0, 1.3)), (BEZ, 1, (0.8, 1.0))], "krok": 7.5,
                    "skraj": [("kwiatki", 2), ("kamyki", 1), ("trawa", 1)], "drugi": [(MES, 2), (BEZ, 2), (SOS, 1)], "glab": [(MES, 2), (GOR, 1)],
                    "wydma": "pu_piasek", "mesa": rosliny.WARSTWY},
    "gory": {"przod": [(SOS, 1, (1.0, 1.4))], "krok": 7.0, "skraj": [], "drugi": [(SOS, 2), (BEZ, 1)], "glab": [(GOR, 1)],
             "wydma": "pu_snieg", "mesa": ("pu_gora", "pu_gora_lila", "pu_lod")},
}
ZAMIAST = {"kanal_oazy": "wejscie", "solny_brod": "wirowisko", "skalny_luk": "wawoz", "schody_swiatyni": "ruiny", "brama_kotow": "ruiny",
           "brama_dzungli": "wejscie"}


def zestaw(K, u):
    o = K.odcinek(u)
    o = ZAMIAST.get(o, o)
    if o == "krag" and u >= 1876.0 + D:
        o = "gory"
    elif o == "krag" and u >= 1848.0 + D:
        o = "przedbramie"
    if o not in ZESTAW:
        o = "wejscie"
    return o, ZESTAW[o]


def rzecz(s, rnd, rodzina, pos, k, z, lekka=False, rzad=0):
    """Jedna duża rzecz kulis. rzad: 0 przód (mała, trzon z kolizją), 1 drugi rząd, 2 głąb (największe).
    Zwraca promień zajętego miejsca."""
    ry = 15.0 * rnd.randint(0, 23)
    f = rnd.choice(ODCIEN)
    f = min(f, 1.0)
    if rodzina == PAL:
        rosliny.palma(s, rnd, pos, k, ry, f, lekka=lekka)
        return 2.4
    if rodzina == KAK:
        rosliny.kaktus_kolumnowy(s, rnd, pos, k, ry, f, ramiona=rnd.choice((1, 2, 2, 3)), kolce=False, kwiat=not lekka or rnd.random() < 0.5)
        return 2.4 * k
    if rodzina == OPU:
        rosliny.opuncja(s, rnd, pos, k, ry)
        return 2.2 * k
    if rodzina == BEZ:
        r = (rnd.uniform(3.2, 4.2), rnd.uniform(5.0, 8.0), rnd.uniform(8.0, 12.0))[rzad] * (k if rzad == 0 else 1.0)
        rosliny.beza(s, rnd, pos, r, r * rnd.uniform(0.55, 0.85), z["wydma"], f)
        return r
    if rodzina == MES:
        r = (rnd.uniform(3.0, 3.7), rnd.uniform(4.4, 6.4), rnd.uniform(6.0, 9.0))[rzad] * (k if rzad == 0 else 1.0)
        wys = (rnd.uniform(8.0, 13.0), rnd.uniform(12.0, 20.0), rnd.uniform(18.0, 30.0))[rzad]
        rosliny.mesa_tort(s, rnd, pos, r, wys, warstwy=(3, 4, 4)[rzad] + (1 if wys > 22 else 0), kolory=z["mesa"], f=f, ozdoba=not lekka)
        return r
    if rodzina == SKA:
        rosliny.skala_tort(s, rnd, pos, k, ry)
        return 2.6 * k
    if rodzina == KRY:
        kk = k * (1.0, 1.25, 1.5)[rzad]
        rosliny.krysztal_soli(s, rnd, pos, kk, n=4, neon=(not lekka) and rnd.random() < 0.3)
        return 1.4 * kk
    if rodzina == KOL:
        miejsca.kolumna(s, rnd, pos, k, stoi=rnd.random() < 0.75)
        return 1.6 * k
    if rodzina == OBE:
        miejsca.obelisk(s, rnd, pos, rnd.uniform(8.0, 12.0) * k, ry, krysztal=(not lekka) and rnd.random() < 0.5)
        return 1.8
    if rodzina == SOS:
        rosliny.sosna_lody(s, rnd, pos, k)
        return 1.8 * k
    if rodzina == GOR:
        r = (rnd.uniform(3.4, 4.0), rnd.uniform(5.0, 6.5), rnd.uniform(6.5, 9.0))[rzad]
        miejsca.gora_lody(s, rnd, pos, r, r * rnd.uniform(2.4, 3.0))
        return r
    raise ValueError(rodzina)


def drobne(s, rnd, rodzina, pos):
    """Rzecz skraju i pola gry (niska, bez kolizji). Zwraca przybliżoną wysokość."""
    R = rosliny
    if rodzina == "kwiatki":
        return R.kwiatki(s, rnd, pos)[0]
    if rodzina == "trawa":
        return R.trawa(s, rnd, pos, rnd.uniform(0.8, 1.3))[0]
    if rodzina == "trawa_sucha":
        return R.trawa(s, rnd, pos, rnd.uniform(0.7, 1.1), kolory=R.SUCHE)[0]
    if rodzina == "trawa_mieta":
        return R.trawa(s, rnd, pos, rnd.uniform(0.7, 1.1), kolory=("pu_mieta", "pu_mieta_jasna", "pu_palma"))[0]
    if rodzina == "krzaczek":
        return R.krzaczek(s, rnd, pos, rnd.uniform(0.7, 1.05), owoce=rnd.random() < 0.3)[0]
    if rodzina == "krzaczek_soli":
        return R.krzaczek(s, rnd, pos, rnd.uniform(0.7, 1.0), ("pu_sol_roz", "pu_biel", "pu_koral_jasny"))[0]
    if rodzina == "kulka":
        return R.kaktus_kulka(s, rnd, pos, rnd.uniform(0.4, 0.6), male=rnd.choice((1, 2)))[0]
    if rodzina == "kamyki":
        return R.kamyki(s, rnd, pos, rnd.choice((2, 3)))[0]
    if rodzina == "kamyki_soli":
        return R.kamyki(s, rnd, pos, 3, 1.0, ("pu_biel", "pu_sol_roz", "pu_sol_roz_ciemny"))[0]
    if rodzina == "kamyki_lila":
        return R.kamyki(s, rnd, pos, 3, 1.0, ("pu_lila", "pu_lila_jasna", "pu_smietana"))[0]
    if rodzina == "krysztalek":
        return R.krysztal_soli(s, rnd, pos, rnd.uniform(0.28, 0.38), n=3, czubki=rnd.random() < 0.4)[0]
    if rodzina == "kula":
        return R.kula_piasku(s, rnd, pos, rnd.uniform(0.8, 1.3), kwiatki_=rnd.random() < 0.4, slad=False)[0]
    if rodzina == "urna":
        return miejsca.urna(s, rnd, pos, rnd.uniform(0.55, 0.62))
    raise ValueError(rodzina)


def _grupa(strona, u, rodzaj="Kulisy"):
    n = int((u - U_MIN) // ODCINEK_KULIS)
    return "%s/%s/O_%02d" % (rodzaj, "Prawa" if strona > 0 else "Lewa", n)


# =========================================================================== duże bryły kulis
def piramida(s, K):
    """Pastelowa Piramida schodkowa w głębi lewych kulis (plan: tlo_punkty): sześć stopni w pastelach z kremowymi
    gzymsami, złoty szczyt, pasek schodów od frontu. Obrócona o 18° wokół pionu (przycinarka jej nie ściska).
    Bez kolizji i cienia. 18 części."""
    t = K.P["tlo_punkty"][0]
    u, v, wys, bok = t["u"], t["v"], t["wys"], t["bok"]
    kol = ("pu_ochra_jasna", "pu_koral_jasny", "pu_lila_jasna", "pu_turkus_jasny", "pu_kafel_krem", "pu_rozowy")
    n = 6
    h = (wys - 4.0) / n
    with s.grupa("Tlo/Piramida"), s.uklad(pos=(u, 0.0, v), obrot=(0, 18.0, 0)), s.cechy(kolizja=False, cien=False):
        for i in range(n):
            w = bok * (1.0 - i / float(n)) if i else bok
            w = bok - (bok - 5.0) * i / (n - 1.0)
            s.blok("Piramida stopień", (0, h * (i + 0.5) - (0.4 if i == 0 else 0), 0), (w, h + (0.8 if i == 0 else 0.06), w), kol[i])
            s.blok("Piramida gzyms", (0, h * (i + 1) - 0.2, 0), (w + 0.9, 0.5, w + 0.9), "pu_smietana")
        s.ostroslup("Piramida szczyt", (0, h * n, 0), 2.0, 2.0, 4.0, "pu_zloto")
        s.blok("Piramida schody", (0, h * n / 2.0, bok * 0.29), (3.0, 0.5, math.hypot(h * n, bok / 2.0 - 2.5) + 1.0), "pu_smietana",
               rot=(math.degrees(math.atan2(h * n, bok / 2.0 - 2.5)), 0, 0))
    K.zajmij(u, v, bok * 0.72)
    for du in (-10.0, 0.0, 10.0):
        for dv in (-10.0, 0.0, 10.0):
            K.zajmij(u + du, v + dv, 9.0)


def sciany_wawozu(s, K, Z):
    """Ściany Cactus Canyon: po obu stronach pola gry (|v| 39,6–47,5) ciągłe ściany z warstw jak tort — trzy warstwy
    (koral / ochra / lila), kremowa polewa z kroplami, na wierzchu kaktusy-kulki. Bez kolizji (stoją za niewidzialną
    ścianą). Zwraca liczbę segmentów."""
    rnd = K.rnd_kulisy
    q = K.przegrody["wawoz"]
    n = 0
    for zn in (-1, 1):
        u = q["u_od"] + 5.0
        while u < q["u_do"] - 4.0:
            dl = rnd.uniform(7.6, 9.2)
            v = zn * (43.6 + rnd.uniform(-0.8, 1.2))
            if not K.wolne(u, v + zn * 1.6, 3.2):
                u += dl * 0.5
                continue
            hh = [rnd.uniform(5.5, 7.0), rnd.uniform(4.5, 6.0), rnd.uniform(3.5, 5.5)]
            if rnd.random() < 0.3:
                hh[2] += rnd.uniform(2.0, 4.0)
            i0 = rnd.randint(0, 2)
            kol = (("pu_koral", "pu_ochra", "pu_lila"), ("pu_ochra", "pu_koral_jasny", "pu_koral"), ("pu_lila", "pu_koral", "pu_ochra_jasna"))[i0]

            def bud(u=u, v=v, dl=dl, hh=hh, kol=kol, zn=zn):
                with s.grupa(_grupa(zn, u) + "/Sciana"), s.cechy(kolizja=False):
                    y = 0.0
                    for i, h in enumerate(hh):
                        s.blok("Ściana wąwozu", (u + rnd.uniform(-0.3, 0.3), y + h / 2.0 - (0.4 if i == 0 else 0), v + zn * 0.5 * i),
                               (dl + 0.5 - 0.5 * i, h + (0.8 if i == 0 else 0.08), 7.8 - 0.9 * i), kol[i], rot=(0, rnd.uniform(-4, 4), 0))
                        y += h
                    with s.cechy(cien=False):
                        s.blok("Ściana polewa", (u, y + 0.2, v + zn * 1.0), (dl - 0.4, 0.5, 6.4), "pu_smietana", rot=(0, rnd.uniform(-4, 4), 0))
                        for j in range(2):
                            s.kula("Mesa kropla", (u + rnd.uniform(-0.4, 0.4) * dl, y - 0.2, v - zn * 1.9), rnd.uniform(1.3, 2.0), "pu_smietana")
                        if rnd.random() < 0.6:
                            d = rnd.uniform(1.6, 2.6)
                            s.kula("Kaktus kula", (u + rnd.uniform(-2, 2), y + 0.4 + d * 0.36, v + zn * rnd.uniform(0.0, 2.0)), d,
                                   rnd.choice(("pu_mieta", "pu_mieta_jasna")))
                            if rnd.random() < 0.5:
                                s.kula("Kwiat kaktusa", (u, y + 0.4 + d * 0.95, v + zn * 1.0), 0.6, "pu_rozowy")
            if postaw(s, Z, bud):
                K.zajmij(u, v + zn * 1.6, 3.4)
                n += 1
            u += dl * 0.96
    return n


def mosty_linowe(s, K, Z):
    """Mosty linowe w kulisach wąwozu i Rolling Dunes (|v| 50–54): dwie mesy i między nimi pomost z trzech odcinków desek
    zwisający łukiem na wys. ok. 14, sznur proporczyków jako poręcz. Bez kolizji. Zwraca liczbę mostów."""
    rnd = K.rnd_mosty
    n = 0
    for u, zn in ((1090.0, 1), (1500.0, 1), (1590.0, -1), (1806.0, -1)):
        u += D
        v1, v2 = zn * rnd.uniform(50.0, 52.0), zn * rnd.uniform(51.0, 54.0)
        if not (K.wolne(u - 10.0, v1, 4.2) and K.wolne(u + 10.0, v2, 4.2)):
            continue
        h = rnd.uniform(13.5, 15.0)
        _, z = zestaw(K, u)

        def bud(u=u, v1=v1, v2=v2, h=h, z=z, zn=zn):
            with s.grupa(_grupa(zn, u) + "/Most"), s.cechy(kolizja=False):
                for uu, vv in ((u - 10.0, v1), (u + 10.0, v2)):
                    rosliny.mesa_tort(s, rnd, (uu, 0.0, vv), 4.0, h - 0.8, 4, z["mesa"])
                a, b = (u - 7.0, h, v1), (u + 7.0, h, v2)
                pts = []
                for i in range(4):
                    t = i / 3.0
                    pts.append((a[0] + (b[0] - a[0]) * t, h - 1.5 * math.sin(math.pi * t), a[2] + (b[2] - a[2]) * t))
                for p, q in zip(pts, pts[1:]):
                    s.belka("Most linowy deska", p, q, 0.3, "pu_karmel_jasny", "SmoothPlastic", szer=2.4)
                miejsca.proporczyki(s, rnd, (a[0], h + 1.6, a[2] + 1.2), (b[0], h + 1.6, b[2] + 1.2), 9, 1.9)
        if postaw(s, Z, bud):
            K.zajmij(u - 10.0, v1, 4.6)
            K.zajmij(u + 10.0, v2, 4.6)
            K.zajmij(u, (v1 + v2) / 2.0, 4.0)
            n += 1
    return n


def latawce_i_chmurki(s, K, Z):
    """Latawce nad kulisami (romb z ogonem z trzech kokardek na sznurku do ziemi) i chmurki z białych kul wysoko nad
    kulisami (y 40–56) — niebo Candy Sky. Bez kolizji i cienia. Zwraca (latawce, chmurki)."""
    rnd = K.rnd_mosty
    nl = nc = 0
    for u, zn in ((990.0, -1), (1070.0, 1), (1160.0, -1), (1330.0, 1), (1540.0, 1), (1690.0, -1), (1860.0, 1)):
        u += D
        v = zn * rnd.uniform(45.0, 56.0)
        y = rnd.uniform(15.0, 22.0)
        kol = rnd.sample(miejsca.FLAGI, 2)

        def bud(u=u, v=v, y=y, kol=kol, zn=zn):
            with s.grupa(_grupa(zn, u) + "/Latawiec"), s.cechy(kolizja=False, cien=False):
                s.blok("Latawiec", (u, y, v), (0.15, 2.4, 2.4), kol[0], rot=(45, 20, 0))
                s.blok("Latawiec", (u - 0.1, y, v), (0.15, 1.1, 1.1), kol[1], rot=(45, 20, 0))
                s.belka("Sznur", (u, y - 1.6, v), (u + 3.0, 0.3, v + zn * 2.0), 0.1, "pu_smietana", "SmoothPlastic")
                for i in range(3):
                    s.blok("Kokardka", (u - 0.5 - 0.7 * i, y - 2.2 - 0.9 * i, v - zn * 0.3 * i), (0.1, 0.5, 0.5), miejsca.FLAGI[(i * 2 + 1) % 6],
                           rot=(45, 20, 0))
        if postaw(s, Z, bud):
            nl += 1
    for i in range(16):
        u = rnd.uniform(960.0, 1890.0) + D
        zn = -1 if i % 2 else 1
        v = zn * rnd.uniform(48.0, 78.0)
        y = rnd.uniform(40.0, 56.0)
        k = rnd.uniform(0.8, 1.4)

        def bud(u=u, v=v, y=y, k=k, zn=zn):
            with s.grupa(_grupa(zn, u, "Tlo") + "/Chmurki"), s.cechy(kolizja=False, cien=False):
                for dx, dy, d in ((0.0, 0.0, 6.0), (-3.6, -0.6, 4.2), (3.4, -0.5, 4.6), (1.0, 1.6, 4.0)):
                    s.kula("Chmurka", (u + dx * k, y + dy * k, v + rnd.uniform(-1, 1)), d * k, "pu_biel")
        if postaw(s, Z, bud):
            nc += 1
    return nl, nc


# =========================================================================== rzędy kulis
def kulisy(s, K, Z):
    rnd = K.rnd_kulisy
    stat = {"przod": 0, "przod_odrzucone": 0, "skraj": 0, "srodek": 0, "glab": 0}
    for zn in (-1, 1):
        # --- przód: rzeczy z kolizją trzonu tuż za niewidzialną ścianą
        u = U_KULIS + rnd.uniform(0, 3)
        while u < U_MAX - 6.0:
            o, z = zestaw(K, u)
            if K.w_wodzie(u, 2.0):
                u += 4.0
                continue
            rodzina, _, (k0, k1) = _losuj(rnd, z["przod"])
            k = rnd.uniform(k0, k1)
            v = zn * (rnd.uniform(41.0, 44.5) if o != "wawoz" else rnd.uniform(38.6, 39.6))
            r0 = {BEZ: 4.2, MES: 3.8}.get(rodzina, 2.4)
            if o == "wawoz" and rodzina == SKA:
                k *= 0.6
            if K.wolne(u, v, r0 if o != "wawoz" else 1.2):
                def bud(u=u, v=v, k=k, rodzina=rodzina, z=z, zn=zn):
                    with s.grupa(_grupa(zn, u)):
                        rzecz(s, rnd, rodzina, (u, 0.0, v), k, z, rzad=0)
                if postaw(s, Z, bud):
                    K.zajmij(u, v, r0)
                    stat["przod"] += 1
                else:
                    stat["przod_odrzucone"] += 1
            else:
                stat["przod_odrzucone"] += 1
            u += z["krok"] * rnd.uniform(0.85, 1.2)
        # --- skraj: niskie drobiazgi przy samej granicy pola gry (|v| 36,4–39,6), bez kolizji
        u = U_KULIS + 1.0
        while u < U_MAX - 3.0:
            o, z = zestaw(K, u)
            if not z["skraj"] or K.w_wodzie(u, 1.0):
                u += 3.0
                continue
            rodz = _losuj(rnd, z["skraj"])[0]
            v = zn * rnd.uniform(36.4, 39.8)
            if K.wolne(u, v, 0.9) and K.otwarcie_w(u, v, 1.0) is None:
                def bud(u=u, v=v, rodz=rodz, zn=zn):
                    with s.grupa(_grupa(zn, u)), s.cechy(kolizja=False):
                        drobne(s, rnd, rodz, (u, 0.0, v))
                if postaw(s, Z, bud):
                    K.zajmij(u, v, 0.9)
                    stat["skraj"] += 1
            u += rnd.uniform(4.2, 6.8)
        # --- drugi rząd (|v| 47–55) i głąb (|v| 57–64): większe bryły bez kolizji
        for nazwa, rzad, v0, v1, krok in (("srodek", 1, 47.0, 55.0, 10.5), ("glab", 2, 57.5, 64.0, 15.0)):
            u = U_KULIS + rnd.uniform(0, 6)
            while u < U_MAX - 9.0:
                o, z = zestaw(K, u)
                rodzina = _losuj(rnd, z["drugi" if rzad == 1 else "glab"])[0]
                v = zn * rnd.uniform(v0, v1)
                rr = {BEZ: (6.5, 10.0), MES: (5.4, 7.5), GOR: (5.8, 7.8)}.get(rodzina, (2.6, 2.6))[rzad - 1]
                if (K.w_wodzie(u, rr * 0.6) and rodzina != PAL) or not K.wolne(u, v, rr * 0.8):
                    u += krok * 0.5
                    continue

                def bud(u=u, v=v, rodzina=rodzina, z=z, zn=zn, rzad=rzad):
                    n0 = len(s.czesci)
                    with s.grupa(_grupa(zn, u)):
                        rzecz(s, rnd, rodzina, (u, 0.0, v), rnd.uniform(1.0, 1.3), z, lekka=True, rzad=rzad)
                    bez_kolizji(s, n0)
                if postaw(s, Z, bud):
                    K.zajmij(u, v, rr * 0.85)
                    stat[nazwa] += 1
                u += krok * rnd.uniform(0.8, 1.25)
    return stat


def tlo(s, K, Z):
    """Sylwetki za kulisami (|v| 66–79), bez kolizji i cienia: wyblakłe mesy (same warstwy i polewa) i wielkie wydmy
    w kolorach jaśniejących ku horyzontowi — z przelotu kamery nie widać pustki za pasem. Zwraca liczbę."""
    rnd = K.rnd_tlo
    n = 0
    kolory_mes = (("pu_tlo_koral", "pu_tlo_ochra", "pu_tlo_lila"), ("pu_tlo_lila", "pu_tlo_koral", "pu_niebo_2"),
                  ("pu_tlo_ochra", "pu_niebo_1", "pu_tlo_koral"))
    for zn in (-1, 1):
        u = U_KULIS + rnd.uniform(0, 8)
        while u < U_MAX - 12.0:
            o, _ = zestaw(K, u)
            mesa = rnd.random() < (0.75 if o in ("wawoz", "ruiny", "krag") else 0.45)
            r = rnd.uniform(7.0, 10.0) if mesa else rnd.uniform(10.0, 14.0)
            v = zn * rnd.uniform(66.0, 87.0 - r - 1.5)
            if not K.wolne(u, v, r * 0.7):
                u += 8.0
                continue

            def bud(u=u, v=v, r=r, mesa=mesa, o=o, zn=zn):
                with s.grupa(_grupa(zn, u, "Tlo")), s.cechy(kolizja=False, cien=False):
                    if o == "gory":
                        miejsca.gora_lody(s, rnd, (u, 0.0, v), r, r * rnd.uniform(2.6, 3.4))
                    elif mesa:
                        rosliny.mesa_tort(s, rnd, (u, 0.0, v), r, rnd.uniform(24.0, 38.0), 4, rnd.choice(kolory_mes), tlo=True)
                    else:
                        rosliny.beza(s, rnd, (u, 0.0, v), r, r * rnd.uniform(0.6, 0.9),
                                     rnd.choice(("pu_niebo_1", "pu_tlo_ochra", "pu_niebo_2")) if o != "wirowisko" else "pu_sol", czubek=False)
            if postaw(s, Z, bud):
                K.zajmij(u, v, r * 0.8)
                n += 1
            u += rnd.uniform(15.0, 24.0)
    return n


def niewidzialne_sciany(s, K):
    """Niewidzialne ściany (przezroczystość 1, z kolizją, bez cienia) wzdłuż pasa na |v| = 38 od u 2844 (tam kończą się
    ściany Dżungli-pasa) do u 3784. Koniec zamyka ściana zapowiedzi Gór (u 3785)."""
    w = WIDOCZNA_SCIANA
    u0, u1 = 964.0 + D, U_SCIANY - 1.0
    with s.grupa("Kulisy/Niewidzialne"), s.cechy(cien=False):
        for zn in (-1, 1):
            s.blok("Niewidzialna ściana", ((u0 + u1) / 2.0, 40.0, zn * w), (u1 - u0, 80.0, 2.0), "pu_biel", alfa=1.0)


# =========================================================================== drobiazgi przy Trakcie i w polu gry
DROBNE_POLA = {
    "wejscie": [("kwiatki", 3), ("trawa", 4), ("kamyki", 1)],
    "kulnica": [("trawa_sucha", 3), ("kwiatki", 2), ("kamyki", 2), ("krzaczek", 2), ("kula", 2)],
    "wirowisko": [("krysztalek", 3), ("kamyki_soli", 3), ("krzaczek_soli", 1), ("kwiatki", 1)],
    "wawoz": [("trawa_mieta", 2), ("kwiatki", 3), ("kamyki", 2), ("kulka", 2), ("krzaczek", 1)],
    "ruiny": [("trawa", 3), ("kwiatki", 2), ("kamyki", 2), ("urna", 1)],
    "krag": [("kamyki_lila", 2), ("kwiatki", 2), ("trawa", 1)],
    "przedbramie": [("kwiatki", 2), ("trawa", 2), ("kamyki", 1)],
}


def detale_traktu(s, K, Z):
    """Obrzeże Karawanowego Traktu (|dv| 4,6–7): kamyki-kulki przy samej krawędzi, kępki, kwiatki, małe kaktusy; co ok.
    40 st para lampionów tam, gdzie pozwala plac walki. Zwraca (drobiazgi, lampiony)."""
    rnd = K.rnd_detale
    n = nl = 0
    for a, b in ODCINKI_SCIEZKI:
        u = max(a, 968.0 + D) + 2.0
        while u < b - 2.0:
            o, _ = zestaw(K, u)
            zn = rnd.choice((-1, 1))
            if rnd.random() < 0.45:                               # kamyk obrzeża tuż przy krawędzi
                v = v_sciezki(u) + zn * (SZER_SCIEZKI / 2.0 + rnd.uniform(0.75, 1.1))
                rodz = {"wirowisko": "kamyki_soli", "krag": "kamyki_lila"}.get(o, "kamyki")
            else:
                v = v_sciezki(u) + zn * (SZER_SCIEZKI / 2.0 + rnd.uniform(1.0, 3.0))
                rodz = _losuj(rnd, DROBNE_POLA.get(o, DROBNE_POLA["wejscie"]))[0]

            def bud(u=u, v=v, rodz=rodz):
                with s.grupa("Detale/Trakt"), s.cechy(kolizja=False):
                    drobne(s, rnd, rodz, (u, y_gruntu(K, u, v), v))
            if K.miejsce_ok(u, v, 0.7, 0.6, sciezka_zapas=0.35) and postaw(s, Z, bud):
                K.zajmij(u, v, 0.7)
                n += 1
            u += rnd.uniform(3.2, 5.4)
        u = max(a, 1020.0 + D)
        while u < b - 6.0:
            for uu in (u, u + 3.0, u - 3.0, u + 6.0, u - 6.0):
                ok = True
                for zn in (-1, 1):
                    v = v_sciezki(uu) + zn * 6.2
                    ok = ok and K.miejsce_ok(uu, v, 0.7, 6.0, kolizja=True, sciezka_zapas=1.2)
                if not ok:
                    continue

                def bud(uu=uu):
                    with s.grupa("Detale/Lampiony"):
                        for zn in (-1, 1):
                            miejsca.lampion(s, (uu, 0.0, v_sciezki(uu) + zn * 6.2), 4.4)
                if postaw(s, Z, bud):
                    for zn in (-1, 1):
                        K.zajmij(uu, v_sciezki(uu) + zn * 6.2, 0.8)
                    nl += 1
                    break
            u += 40.0
    return n, nl


def drobiazgi(s, K, Z, ile=185):
    """Kępki, kwiatki, kamyki i małe krzaczki w polu gry (poza Traktem i pętlami; niskie, więc mogą stać przy placach
    walki). Dobór według przegrody. Zwraca liczbę."""
    rnd = K.rnd_drobiazgi
    n = 0
    for _ in range(ile * 5):
        if n >= ile:
            break
        u = rnd.uniform(968.0 + D, 1876.0 + D)
        v = rnd.uniform(-35.0, 35.0)
        if not K.miejsce_ok(u, v, 0.9, 1.35, sciezka_zapas=0.8):
            continue
        o, _ = zestaw(K, u)
        rodz = _losuj(rnd, DROBNE_POLA.get(o, DROBNE_POLA["wejscie"]))[0]

        def bud(u=u, v=v, rodz=rodz):
            with s.grupa("Detale/Pole"), s.cechy(kolizja=False):
                drobne(s, rnd, rodz, (u, y_gruntu(K, u, v), v))
        if postaw(s, Z, bud):
            K.zajmij(u, v, 0.9)
            n += 1
    return n
