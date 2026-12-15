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
from swiat.pustynia_pas import miejsca, rosliny, struktury  # noqa: E402
from swiat.pustynia_pas.kontekst import D, ODCINKI_SCIEZKI, U_MAX, U_MIN, U_SCIANY, v_sciezki  # noqa: E402
from swiat.pustynia_pas.teren import y_gruntu  # noqa: E402

U_KULIS = 970.0 + D
ODCINEK_KULIS = 64.0
PAL, KAK, OPU, BEZ, MES, SKA, KRY, KOL, OBE, SOS, GOR = ("palma", "kaktus", "opuncja", "beza", "mesa", "skala", "krysztal", "kolumna",
                                                          "obelisk", "sosna", "gora")
# zestaw na odcinek: przód (rodzina, waga, skala), krok przodu, skraj (rodzina, waga), drugi rząd i głąb (rodzina, waga),
# kolor wydm, kolory mes
ZESTAW = {
    "wejscie": {"przod": [(PAL, 5, (0.9, 1.15)), (MES, 2, (0.85, 1.0)), (KAK, 1, (1.2, 1.5)), (BEZ, 2, (0.8, 1.0))], "krok": 7.5,
                "skraj": [("kwiatki", 3), ("trawa", 3), ("krzaczek", 1), ("kulka", 1)], "drugi": [(BEZ, 3), (PAL, 3), (MES, 2)],
                "glab": [(MES, 2), (BEZ, 3)], "wydma": "pu_piasek", "mesa": rosliny.WARSTWY},
    "kulnica": {"przod": [(BEZ, 3, (0.8, 1.05)), (KAK, 2, (1.2, 1.6)), (MES, 3, (0.85, 1.0)), (PAL, 1, (0.9, 1.05))], "krok": 7.5,
                "skraj": [("krzaczek", 3), ("kulka", 2), ("kamyki", 2), ("kwiatki", 2), ("kula", 2), ("hoodoo", 2)], "drugi": [(BEZ, 5), (MES, 2)],
                "glab": [(BEZ, 3), (MES, 2)], "wydma": "pu_piasek", "mesa": rosliny.WARSTWY},
    "wirowisko": {"przod": [(KRY, 3, (1.6, 2.6)), (BEZ, 1, (0.8, 1.0)), (MES, 3, (0.85, 1.0))], "krok": 7.5,
                  "skraj": [("krysztalek", 3), ("kamyki_soli", 2), ("krzaczek_soli", 1), ("kwiatki", 1), ("hoodoo", 2)], "drugi": [(KRY, 2), (BEZ, 3), (MES, 1)],
                  "glab": [(MES, 2), (BEZ, 2)], "wydma": "pu_sol_jasna", "mesa": ("pu_sol_roz", "pu_lila_jasna", "pu_sol_roz_ciemny", "pu_smietana", "pu_lila")},
    "wawoz": {"przod": [(KAK, 3, (1.1, 1.5)), (OPU, 2, (1.0, 1.3)), (SKA, 2, (0.8, 1.1))], "krok": 9.0,
              "skraj": [("kulka", 3), ("kwiatki", 2), ("kamyki", 2), ("trawa_mieta", 1), ("hoodoo", 1)], "drugi": [(MES, 5), (BEZ, 1)],
              "glab": [(MES, 4), (BEZ, 1)], "wydma": "pu_koral_jasny", "mesa": rosliny.WARSTWY},
    "ruiny": {"przod": [(KOL, 3, (1.3, 1.7)), (OBE, 1, (0.9, 1.2)), (PAL, 2, (0.9, 1.1)), (MES, 1, (0.85, 1.0)), (SKA, 1, (0.9, 1.2))], "krok": 7.5,
              "skraj": [("kwiatki", 2), ("kamyki", 2), ("trawa", 2), ("urna", 1)], "drugi": [(MES, 2), (BEZ, 2), (KOL, 1)],
              "glab": [(MES, 3), (BEZ, 1)], "wydma": "pu_ochra_jasna", "mesa": ("pu_ochra", "pu_ochra_jasna", "pu_koral_jasny", "pu_kafel_krem", "pu_herbatnik")},
    "krag": {"przod": [(OBE, 2, (0.9, 1.3)), (KOL, 1, (1.3, 1.6)), (MES, 3, (0.85, 1.0)), (BEZ, 1, (0.8, 1.0))], "krok": 7.5,
             "skraj": [("kamyki_lila", 2), ("kwiatki", 2), ("kulka", 1), ("hoodoo", 2)], "drugi": [(MES, 3), (BEZ, 2)], "glab": [(MES, 3), (BEZ, 1)],
             "wydma": "pu_lila_jasna", "mesa": ("pu_lila", "pu_koral_jasny", "pu_lila_jasna", "pu_koral", "pu_smietana")},
    "przedbramie": {"przod": [(PAL, 1, (0.9, 1.05)), (MES, 2, (0.85, 1.0)), (SOS, 2, (1.0, 1.3)), (BEZ, 1, (0.8, 1.0))], "krok": 7.5,
                    "skraj": [("kwiatki", 2), ("kamyki", 1), ("trawa", 1)], "drugi": [(MES, 2), (BEZ, 2), (SOS, 1)], "glab": [(MES, 2), (GOR, 1)],
                    "wydma": "pu_piasek", "mesa": rosliny.WARSTWY},
    "gory": {"przod": [(SOS, 1, (1.0, 1.4))], "krok": 7.0, "skraj": [], "drugi": [(SOS, 2), (BEZ, 1)], "glab": [(GOR, 1)],
             "wydma": "pu_snieg", "mesa": ("pu_gora", "pu_gora_lila", "pu_lod")},
}
# dwa dominujące kolory warstw skał na strefę (para), wysokość bazowa skał kulis (hb), akcent półek, wypełniacz przerw
STREFA = {
    "wejscie": (("pu_ochra", "pu_koral_jasny"), 12.0, "pu_smietana", [(PAL, 3), (BEZ, 2)]),
    "kulnica": (("pu_ochra", "pu_koral"), 12.5, "pu_smietana", [(BEZ, 1)]),
    "wirowisko": (("pu_sol_roz_ciemny", "pu_sol_jasna"), 13.0, "pu_lila", [(KRY, 2), (BEZ, 2)]),
    "wawoz": (("pu_koral", "pu_lila"), 19.0, "pu_smietana", [(BEZ, 1)]),
    "ruiny": (("pu_herbatnik", "pu_ochra_jasna"), 14.0, "pu_turkus_jasny", [(KOL, 2), (BEZ, 1), (PAL, 1)]),
    "krag": (("pu_lila", "pu_koral_jasny"), 15.0, "pu_smietana", [(BEZ, 2), (OBE, 1)]),
    "przedbramie": (("pu_lila_jasna", "pu_ochra_jasna"), 13.0, "pu_smietana", [(SOS, 2), (BEZ, 1)]),
    "gory": (("pu_gora", "pu_gora_lila"), 14.0, "pu_snieg", [(SOS, 1)]),
}
for _o, (_para, _hb, _akc, _wyp) in STREFA.items():
    ZESTAW[_o].update(para=_para, hb=_hb, akcent=_akc, wypelniacz=_wyp, mesa=(_para[0], _para[1], _para[0], _para[1]))
# rytm drugiego rzędu i głębi: D duża (A mesa-stół / D rozłupana, głąb), S średnia (B butte / E nawis, drugi rząd),
# M mała (przed drugim rzędem), H grupa hoodoo, „-” przerwa 12–14 st (piasek, najwyżej niska wydma) — (rola, krok dalej)
RYTM = (("D", 18.0), ("S", 13.0), ("M", 9.0), ("-", 14.0), ("H", 15.0), ("S", 13.0), ("-", 12.0), ("D", 18.0), ("H", 15.0), ("M", 9.0),
        ("-", 14.0), ("S", 13.0))
PIRAMIDA_BOK, PIRAMIDA_WYS, PIRAMIDA_RY, PIRAMIDA_DV = 40.0, 31.0, -14.0, -1.5
OKNO_PIRAMIDY = 50.0          # |u − u piramidy| po lewej: nic w kulisach wyższego niż połowa piramidy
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
    if rodzina == MES:                                        # przód: mała skała z nawisem albo pojedynczy hoodoo
        ku = 1.0 if pos[2] < 0 else -1.0
        if rnd.random() < 0.34:
            wys = rnd.uniform(7.0, 10.0) * k
            struktury.skala_nawis(s, rnd, pos, wys * 0.8, wys, z["para"], ku=ku, kolizja=True, krople=not lekka)
            return wys * 0.6
        if rnd.random() < 0.5:
            wys = rnd.uniform(8.0, 12.0) * k
            struktury.hoodoo(s, rnd, pos, wys / 7.0, wys, z["para"], kolizja=True)
            return wys / 4.5
        wys = rnd.uniform(7.5, 10.5) * k
        struktury.butte_schodki(s, rnd, pos, wys * 0.33, wys, z["para"], ku=ku, akcent=z["akcent"], kolizja=True)
        return wys * 0.4
    if rodzina == SKA:                                        # mały butte-schodki zamiast starej skały-tortu
        ku = 1.0 if pos[2] < 0 else -1.0
        wys = rnd.uniform(5.5, 8.0) * k
        struktury.butte_schodki(s, rnd, pos, wys * 0.36, wys, z["para"], ku=ku, akcent=z["akcent"], kolizja=True)
        return wys * 0.42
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
    """Pastelowa Piramida w lewych kulisach (plan: tlo_punkty → u, v; odsunięta o 1,5 st w głąb, żeby róg podstawy nie
    wchodził w pole gry) według przepisu skilla budowanie-map (struktury.piramida_candy), w rundzie 2 jako wysoka
    sylwetka-landmark: bok 40, sześć stopni do 31, ze świątynką ok. 44,5 (plan krainy: „bok 32, wys. 48”). Front ze
    schodami obrócony o 14° ku wejściu do wąwozu (i przycinarka jej nie ściska). Ma „okno”: ściana wąwozu ma przed nią
    przerwę, kulisy po lewej w promieniu 50 st są niskie (kulisy._rytm, tlo), a końce przerwy zamykają dwa wysokie
    butte-schodki — rama, która kadruje piramidę z Traktu. Bez kolizji."""
    t = K.P["tlo_punkty"][0]
    u, v = t["u"], t["v"] + PIRAMIDA_DV
    rnd = K.rnd_punkty
    with s.grupa("Tlo/Piramida"), s.uklad(pos=(u, 0.0, v), obrot=(0, PIRAMIDA_RY, 0)):
        wys, _, zf = struktury.piramida_candy(s, rnd, PIRAMIDA_BOK, PIRAMIDA_WYS)
    K.piramida_wys = wys
    K.zajmij(u, v, PIRAMIDA_BOK * 0.74)
    sn, cs = math.sin(math.radians(PIRAMIDA_RY)), math.cos(math.radians(PIRAMIDA_RY))
    for d in (19.0, 23.0):
        K.zajmij(u + d * sn, v + d * cs, 7.0)
    # styk z gruntem: kępy kaktusów-kulek i kamyki przy rogach frontu
    with s.grupa("Tlo/Piramida"), s.cechy(kolizja=False):
        for q in (-1, 1):
            x, z_ = q * (PIRAMIDA_BOK / 2.0 + 1.0), PIRAMIDA_BOK / 2.0 + 1.5
            pu, pv = u + x * cs + z_ * sn, v - x * sn + z_ * cs
            if abs(pv) > 38.8:
                rosliny.kaktus_kulka(s, rnd, (pu, 0.0, pv), 0.9, male=2)
    # rama okna: dwa wysokie butte-schodki na końcach przerwy w ścianie wąwozu
    with s.grupa("Tlo/Piramida/Rama"):
        for kand, H in ((((-31.0, -46.0), (-33.0, -47.5), (-29.0, -48.5), (-35.0, -46.5)), 20.0),
                        (((30.0, -46.0), (32.0, -47.5), (28.0, -48.5), (34.0, -46.5)), 23.0)):
            for du, vv in kand:
                if K.wolne(u + du, vv, 4.0):
                    struktury.butte_schodki(s, rnd, (u + du, 0.0, vv), 4.4, H, ("pu_koral", "pu_lila"), ku=1.0, akcent="pu_smietana")
                    K.zajmij(u + du, vv, 5.2)
                    break


def sciany_wawozu(s, K, Z):
    """Ściany Cactus Canyon: po obu stronach pola gry (|v| 39,6–47,5) ciągłe ściany z warstw jak tort — trzy warstwy
    (koral / ochra / lila), kremowa polewa z kroplami, na wierzchu kaktusy-kulki. Bez kolizji (stoją za niewidzialną
    ścianą). Zwraca liczbę segmentów."""
    rnd = K.rnd_kulisy
    q = K.przegrody["wawoz"]
    pir = K.P["tlo_punkty"][0]
    n = 0
    for zn in (-1, 1):
        u = q["u_od"] + 5.0
        while u < q["u_do"] - 4.0:
            dl = rnd.uniform(7.6, 9.2)
            v = zn * (43.6 + rnd.uniform(-0.8, 1.2))
            if zn < 0 and pir["u"] - 27.0 < u < pir["u"] + 26.0:      # okno: przed piramidą ściany nie ma
                u += dl * 0.5
                continue
            if not K.wolne(u, v + zn * 1.6, 3.2):
                u += dl * 0.5
                continue
            okno = zn < 0 and abs(u - pir["u"]) < OKNO_PIRAMIDY
            hh = [rnd.uniform(5.5, 7.0), rnd.uniform(4.5, 6.0), rnd.uniform(3.5, 5.5)]
            if okno:
                hh = [h * 0.86 for h in hh]                           # rama okna niższa niż połowa piramidy
            elif rnd.random() < 0.3:
                hh[2] += rnd.uniform(2.0, 4.0)
            i0 = rnd.randint(0, 2)
            kol = (("pu_koral", "pu_lila", "pu_koral_jasny"), ("pu_lila", "pu_koral", "pu_lila_jasna"), ("pu_koral", "pu_koral_jasny", "pu_lila"))[i0]

            def bud(u=u, v=v, dl=dl, hh=hh, kol=kol, zn=zn):
                with s.grupa(_grupa(zn, u) + "/Sciana"), s.cechy(kolizja=False):
                    y = 0.0
                    for i, h in enumerate(hh):
                        s.blok("Ściana wąwozu", (u + rnd.uniform(-0.3, 0.3), y + h / 2.0 - (0.4 if i == 0 else 0), v + zn * 0.5 * i),
                               (dl + 0.5 - 0.5 * i, h + (0.8 if i == 0 else 0.08), 7.8 - 0.9 * i), kol[i], rot=(0, rnd.uniform(-4, 4), 0))
                        y += h
                    with s.cechy(cien=False):
                        s.blok("Ściana polewa", (u, y + 0.2, v + zn * 1.0), (dl - 0.4, 0.5, 6.4), "pu_smietana", rot=(0, rnd.uniform(-4, 4), 0))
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
                    struktury.butte_schodki(s, rnd, (uu, 0.0, vv), 4.6, h - 1.2, z["para"], 0.07, ku=-zn, akcent=z["akcent"], ozdoba=False)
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
                def bud(u=u, v=v, rodz=rodz, zn=zn, z=z):
                    with s.grupa(_grupa(zn, u)), s.cechy(kolizja=False):
                        if rodz == "hoodoo":                 # mały hoodoo-grzyb (2,6–3,8) — sylwetka na samym skraju
                            struktury.hoodoo(s, rnd, (u, 0.0, zn * max(abs(v), 37.9)), rnd.uniform(0.5, 0.7), rnd.uniform(2.6, 3.8),
                                             z["para"], czubek=False)
                        else:
                            drobne(s, rnd, rodz, (u, 0.0, v))
                if postaw(s, Z, bud):
                    K.zajmij(u, v, 0.9)
                    stat["skraj"] += 1
            u += rnd.uniform(5.4, 8.6)
        # --- drugi rząd i głąb: skały w pięciu wariantach sylwetki, w rytmie z przerwami
        _rytm(s, K, Z, zn, stat)
    return stat


def _rytm(s, K, Z, zn, stat):
    """Drugi rząd (|v| 46–56) i głąb (|v| 57–62) po jednej stronie: skały kulis w pięciu wariantach sylwetki
    (struktury: A mesa-stół, B butte-schodki, C grupa hoodoo, D mesa rozłupana, E skała z nawisem) ustawiane w rytmie
    RYTM — duża w głębi, średnia w drugim rzędzie, mała przed nią (trójkąt 1 : 0,6 : 0,35), grupa hoodoo, przerwa.
    Dwa takie same warianty nigdy nie stoją obok siebie; kolory = para strefy; im dalej, tym jaśniej (mgła t 0,07 /
    0,16). W oknie Pastelowej Piramidy skały są niskie. Bez kolizji."""
    rnd = K.rnd_kulisy
    pir = K.P["tlo_punkty"][0]
    ku = -float(zn)
    i = 0 if zn < 0 else 5
    u = U_KULIS + rnd.uniform(2.0, 8.0)
    ost, duza, sred, nh = None, rnd.choice("AD"), rnd.choice("BE"), 0
    inny = {"A": "D", "D": "A", "B": "E", "E": "B"}
    while u < U_MAX - 10.0:
        rola, krok = RYTM[i % len(RYTM)]
        i += 1
        o, z = zestaw(K, u)
        para, hb, akcent = z["para"], z["hb"], z["akcent"]
        okno = zn < 0 and abs(u - pir["u"]) < OKNO_PIRAMIDY
        if okno:
            hb = min(hb, 10.5)
        if o == "gory":
            rodzina = GOR if rola in "DS" else SOS
            v = zn * rnd.uniform(47.0, 62.0)
            if K.wolne(u, v, 4.5):
                def bud(u=u, v=v, rodzina=rodzina, z=z):
                    n0 = len(s.czesci)
                    with s.grupa(_grupa(zn, u)):
                        rzecz(s, rnd, rodzina, (u, 0.0, v), rnd.uniform(1.0, 1.3), z, lekka=True, rzad=1)
                    bez_kolizji(s, n0)
                if postaw(s, Z, bud):
                    K.zajmij(u, v, 4.5)
                    stat["srodek"] += 1
            u += krok * 0.7
            continue
        if rola == "-" or (rola == "M" and o == "wawoz"):
            ile = 2 if o == "kulnica" else 1                  # Rolling Dunes: wydmy są tematem strefy
            for j in range(ile):
                rodzina = _losuj(rnd, z["wypelniacz"])[0]
                rzad = 1 + j
                uu = u + rnd.uniform(-3.0, 3.0) + 7.0 * j
                v = zn * (rnd.uniform(47.5, 54.0) if rzad == 1 else rnd.uniform(57.5, 62.0))
                rr = {BEZ: (6.5, 9.5)}.get(rodzina, (2.6, 2.6))[rzad - 1]
                if (K.w_wodzie(uu, rr * 0.6) and rodzina != PAL) or not K.wolne(uu, v, rr * 0.8) or rnd.random() < 0.25:
                    continue

                def bud(uu=uu, v=v, rodzina=rodzina, z=z, rzad=rzad):
                    n0 = len(s.czesci)
                    with s.grupa(_grupa(zn, uu)):
                        rzecz(s, rnd, rodzina, (uu, 0.0, v), rnd.uniform(1.0, 1.25), z, lekka=True, rzad=rzad)
                    bez_kolizji(s, n0)
                if postaw(s, Z, bud):
                    K.zajmij(uu, v, rr * 0.85)
                    stat["wypelniacz"] = stat.get("wypelniacz", 0) + 1
            u += krok * rnd.uniform(0.9, 1.15)
            continue
        if rola == "D":
            kand = [inny[duza], duza]
        elif rola == "S":
            kand = [inny[sred], sred]
        elif rola == "M":
            kand = [inny[sred], sred]
        else:
            kand = ["C", inny[sred], sred]                    # dwie grupy hoodoo obok siebie → zamiast drugiej skała średnia
        war = next((c for c in kand if c != ost), kand[0])
        if rola == "H" and war != "C":
            rola = "S"
        if rola == "D":
            duza = war
        elif rola == "S":
            sred = war
        dalej = 4.5 if o == "wawoz" else 0.0                  # za ścianą wąwozu skały stoją głębiej
        if war == "A":
            H = hb * rnd.uniform(0.95, 1.15)
            wym = H * rnd.uniform(1.6, 1.9)
            v, rr, t = zn * rnd.uniform(56.5, 59.5), wym * 0.36, 0.16
        elif war == "D":
            H = hb * rnd.uniform(1.35, 1.6)
            wym = H * rnd.uniform(0.36, 0.42)
            v, rr, t = zn * rnd.uniform(56.5, 59.5), wym * 1.25, 0.16
        elif war == "C":
            H = hb * rnd.uniform(0.95, 1.25)
            wym = H / rnd.uniform(7.0, 9.0)
            nh += 1
            ile = 5 if nh % 3 == 0 else 3
            v, rr, t = zn * (rnd.uniform(49.5, 53.5) + dalej), wym * (4.6 if ile == 5 else 3.0), 0.07
        elif rola == "M":
            H = hb * rnd.uniform(0.42, 0.52)
            wym = H * (0.5 if war == "B" else 1.0)
            v, rr, t = zn * rnd.uniform(45.5, 48.0), max(2.4, wym * 0.9), 0.05
        elif war == "B":
            H = hb * rnd.uniform(1.0, 1.3)
            wym = H * rnd.uniform(0.36, 0.44)
            v, rr, t = zn * (rnd.uniform(48.5, 53.0) + dalej), wym * 1.15, 0.07
        else:
            H = hb * rnd.uniform(0.8, 1.0)
            wym = H * rnd.uniform(0.75, 0.9)
            v, rr, t = zn * (rnd.uniform(48.5, 53.0) + dalej), wym * 0.75, 0.07
        uu = None
        for sk in (1.0, 0.72, 0.55):                          # brak miejsca na pełną formę → ta sama sylwetka mniejsza
            for du, dv in ((0.0, 0.0), (5.0, 0.0), (0.0, 3.5), (-4.0, 2.0), (5.0, 4.5), (9.0, 1.5), (-8.0, 0.5), (12.0, 0.0), (-6.0, 5.0),
                           (12.0, 4.0), (0.0, 7.0), (-11.0, 3.0), (15.0, 2.0)):
                if abs(v + zn * dv) + rr * sk * 0.6 < 67.5 and not K.w_wodzie(u + du, rr * sk * 0.5) \
                        and K.wolne(u + du, v + zn * dv, rr * sk * 0.62):
                    uu, v = u + du, v + zn * dv
                    break
            if uu is not None:
                H, wym, rr = H * sk, wym * sk, rr * sk
                break
        if uu is None:
            stat["bez_miejsca"] = stat.get("bez_miejsca", 0) + 1
            u += krok * 0.6
            continue

        def bud(uu=uu, v=v, war=war, rola=rola, H=H, wym=wym, t=t, para=para, akcent=akcent, ile=(ile if war == "C" else 0)):
            with s.grupa(_grupa(zn, uu)):
                p = (uu, 0.0, v)
                if war == "A":
                    struktury.mesa_stol(s, rnd, p, wym, H, para, t, ku=ku, krople=False)
                elif war == "D":
                    struktury.mesa_rozlupana(s, rnd, p, wym, H, para, t, ku=ku)
                elif war == "C":
                    struktury.hoodoo_grupa(s, rnd, p, wym, H, para, t, n=ile, ku=ku)
                elif war == "B":
                    struktury.butte_schodki(s, rnd, p, wym, H, para, t, lekka=(rola == "M"), ku=ku, akcent=akcent)
                else:
                    struktury.skala_nawis(s, rnd, p, wym, H, para, t, ku=ku, krople=(rola != "M"))
        if postaw(s, Z, bud):
            K.zajmij(uu, v, rr * 0.75)
            stat["glab" if rola == "D" else "srodek"] += 1
            stat["warianty"] = stat.get("warianty", "") + war
            ost = war
        u += krok * rnd.uniform(0.9, 1.15)


def tlo(s, K, Z):
    """Sylwetki za kulisami (|v| 66–87), bez kolizji i cienia, w wersji „lekkiej” (same bryły): na przemian mesa-stół,
    wydma, butte-schodki i mesa rozłupana — nigdy dwie takie same obok siebie; kolory = para strefy zmieszana w 40 %
    z mgłą nieba (tło jaśniejsze i mniej nasycone niż kulisy). W oknie Pastelowej Piramidy same wydmy. Zwraca liczbę."""
    rnd = K.rnd_tlo
    pir = K.P["tlo_punkty"][0]
    cykl = ("A", "W", "B", "D", "W", "A", "B", "W", "D")
    n = 0
    for zn in (-1, 1):
        u = U_KULIS + rnd.uniform(0, 8)
        i = 0 if zn < 0 else 4
        while u < U_MAX - 12.0:
            o, z = zestaw(K, u)
            war = cykl[i % len(cykl)]
            i += 1
            if zn < 0 and abs(u - pir["u"]) < OKNO_PIRAMIDY - 6.0:
                war = "W"
            if war == "A":
                H = rnd.uniform(15.0, 20.0)
                wym = H * rnd.uniform(1.7, 2.0)
                r = wym * 0.36
            elif war == "B":
                H = rnd.uniform(24.0, 34.0)
                wym = r = rnd.uniform(6.5, 8.5)
            elif war == "D":
                H = rnd.uniform(22.0, 30.0)
                wym = rnd.uniform(6.5, 8.0)
                r = wym * 1.25
            else:
                H, wym = 0.0, rnd.uniform(10.0, 14.0)
                r = wym
            if o == "gory":
                r = rnd.uniform(7.0, 10.0)
            v = zn * rnd.uniform(66.0, 87.0 - r - 1.5)
            if not K.wolne(u, v, r * 0.7):
                u += 8.0
                continue

            def bud(u=u, v=v, r=r, war=war, H=H, wym=wym, o=o, z=z, zn=zn):
                with s.grupa(_grupa(zn, u, "Tlo")), s.cechy(kolizja=False, cien=False):
                    p = (u, 0.0, v)
                    if o == "gory":
                        miejsca.gora_lody(s, rnd, p, r, r * rnd.uniform(2.6, 3.4))
                    elif war == "A":
                        struktury.mesa_stol(s, rnd, p, wym, H, z["para"], 0.4, lekka=True, ku=-zn)
                    elif war == "B":
                        struktury.butte_schodki(s, rnd, p, wym, H, z["para"], 0.4, ku=-zn, akcent=z["akcent"], ozdoba=False)
                    elif war == "D":
                        struktury.mesa_rozlupana(s, rnd, p, wym, H, z["para"], 0.4, lekka=True, ku=-zn)
                    else:
                        rosliny.beza(s, rnd, p, wym, wym * rnd.uniform(0.6, 0.9),
                                     rnd.choice(("pu_niebo_1", "pu_tlo_ochra", "pu_niebo_2")) if o != "wirowisko" else "pu_sol_jasna", czubek=False)
            if postaw(s, Z, bud):
                K.zajmij(u, v, r * 0.8)
                n += 1
            u += rnd.uniform(16.0, 24.0)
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


def drobiazgi(s, K, Z, ile=120):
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
