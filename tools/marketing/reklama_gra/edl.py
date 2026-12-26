# -*- coding: utf-8 -*-
"""Lista cięć reklamy „One Hit” z nagrań gry, wersja 2 (szerokie walki, kot w całości, czysty obraz bez pasków, Crycket zaprasza na końcu).

Czas źródła liczymy od zdarzeń z dziennika ujęcia (cios, wynik kuźni, start tańca), więc nowe nagranie trafia w siatkę bez poprawiania liczb.
"""
import os

import montaz_gra as mg
import nakladki as n
from czasyt2 import CZAS, T  # noqa: F401

SCIEZKA = os.path.join(mg.M, "muzyka", "t2", "sciezka.wav")
# które nagranie idzie do filmu
Z = dict(ko="r2_ko_3", porazka="r2_ko_6", praca="r2_praca_4", a8="r2_awans8_3", kuznia="r2_kuznia_6", jajko="r2_jajko_3", a12="r2_awans12_2", lv12="r2_lv12_1", a61="r2_awans61_1", lv61="r2_lv61_5",
         a88="r2_awans88_2", lv88="r2_lv88_3", a999="r2_awans999_10", powrot="r2_powrot_12", brama="r2_brama_bagno_1", dzungla="r2_przelot_dzungla_1", pustynia="r2_przelot_pustynia_1",
         koniec="r2_koniec_5")
TEMPO_TANCA = 0.45                              # tak wolno gra taniec w Studio (więcej klatek na sekundę reklamy)


def start(plik):
    """Zegar gry w chwili pierwszego zdarzenia dziennika (albo pierwszej klatki, gdy dziennik pusty)."""
    d = mg.dziennik(plik)
    return d[0][0] if d else int(mg.info(plik)[3][0])


def uj(od, do, plik, klucze, **k):
    """Ujęcie: klucze = [(sekunda reklamy, ms zegara gry)…]."""
    return dict(od=od, do=do, plik=plik, klucze=klucze, **k)


def cios(od, do, plik, sek, kto="gracz", nr=-1, sila=1.0, zoom=1.03, k=(.5, .5), rozbieg=None, **w):
    """Walka: cios z dziennika wypada w sekundzie `sek`; rozbieg = ile ms gry mieści się przed nim (gdy inaczej niż 1:1)."""
    c = mg.ev(plik, "cios", nr, kto=kto)
    return uj(od, do, plik, [(od, c - (rozbieg or (sek - od) * 1000)), (sek, c), (do, c + (do - sek) * 1000)],
              kadr=[(od,) + k + (1.0,), (do,) + k + (zoom,)], ciosy=[(sek, sila)], **w)


def awans(od, do, plik, po=480, **w):
    """Awans: kot spada, wokół „LEVEL UP!” z gry; cały kot w kadrze."""
    p = mg.ev(plik, "poziom") + po
    d = dict(kadr=[(od, .5, .5, 1.0), (do, .5, .5, 1.025)], maks_ruch=11, gora=.30)
    d.update(w)
    return uj(od, do, plik, [(od, p), (do, p + (do - od) * 1000)], **d)


def kuznia():
    p, m = Z["kuznia"], [mg.ev(Z["kuznia"], "mlot", i) for i in range(1, 5)]        # uderzenia kowala nr 2–5
    w = mg.ev(p, "kuznia_wynik")
    return [
        uj(5.5, 6.5, p, [(5.5, m[0]), (6.0, m[1]), (6.25, m[2]), (6.5, m[3])], kolor=CIEPLO, kadr=[(5.5, .5, .5, 1.0), (6.5, .5, .5, 1.05)], ciosy=[(5.5, .5), (6.0, .5), (6.25, .5)]),
        uj(6.5, 7.0, p, [(6.5, w - 500), (7.0, w)], kolor=CIEPLO, kadr=[(6.5, .5, .58, 1.18), (7.0, .5, .60, 1.30)], ciosy=[(6.5, .6)]),
        uj(7.0, 8.5, p, [(7.0, w), (8.5, w + 1500)], kolor=CIEPLO, kadr=[(7.0, .5, .5, 1.0), (8.5, .5, .48, 1.06)], ciosy=[(7.0, 1.2)]),
    ]


def jajko():
    p = Z["jajko"]
    b = mg.ev(p, "pekniecie")
    return [
        uj(8.5, 10.0, p, [(8.5, b - 1500), (10.0, b)], kadr=[(8.5, .5, .5, 1.0), (9.95, .5, .52, 1.08), (10.0, .5, .52, 1.08)], ciosy=[(8.5, .25), (9.0, .35), (9.5, .5)]),
        # główka w skorupce i wyskok; pomijamy drugi biały błysk gry (ok. +713 ms), bo dwa błyski pod rząd wyglądają jak usterka
        uj(10.0, 11.0, p, [(10.0, b + 313), (10.36, b + 679), (10.361, b + 746), (11.0, b + 1385)], kadr=[(10.0, .5, .5, 1.12), (11.0, .5, .47, 1.04)], ciosy=[(10.0, 1.0)]),
        uj(11.0, 12.0, p, [(11.0, b + 2250), (12.0, b + 3250)], kadr=[(11.0, .5, .60, 1.22), (12.0, .5, .60, 1.15)], ciosy=[(11.0, .4)]),
    ]


def powrot():
    p = Z["powrot"]
    d = mg.dziennik(p)
    uj_ = [t for t, naz, _ in d if naz == "ujecie"]
    b, c = mg.ev(p, "cios", 0, kto="wrog"), mg.ev(p, "cios", 0, kto="gracz")
    db = [t for t, naz, _ in d if naz == "dobicie"]
    return [
        uj(20.0, 21.0, p, [(20.0, uj_[1] + 250), (21.0, uj_[1] + 1250)], kadr=[(20.0, .5, .5, 1.0), (21.0, .5, .5, 1.02)], ciosy=[(20.0, .8)]),
        uj(21.0, 22.5, p, [(21.0, uj_[0] + 1450), (22.5, uj_[0] + 2950)], kadr=[(21.0, .5, .5, 1.0), (22.5, .5, .48, 1.03)]),
        # cios Strażnika robi kotu „-209” i zaraz potem jeden cios kota kończy walkę: gra idzie prawie 1:1 (próba, w której odstęp ciosów to ok. 1,3 s)
        uj(22.5, 25.0, p, [(22.5, b - 500), (23.0, b), (24.5, c), (25.0, c + 500)], kadr=[(22.5, .5, .5, 1.0), (25.0, .5, .5, 1.03)], ciosy=[(23.0, .5), (24.5, 1.4)]),
        uj(25.0, 26.5, p, [(25.0, db[0] + 416), (25.78, db[0] + 1521), (25.92, db[0] + 1724), (26.10, db[0] + 1816), (26.5, db[0] + 2056)], kadr=[(25.0, .5, .5, 1.0), (26.5, .5, .5, 1.03)], ciosy=[(25.8, 1.8)]),
        # bryły Strażnika lądują +2110 ms po dobiciu i to musi wypaść razem z hukiem (27,42 s); od +3128 gra pokazuje wstęgę VICTORY!, więc kończymy wcześniej
        uj(26.5, 28.0, p, [(26.5, db[1] + 1190), (27.42, db[1] + 2110), (28.0, db[1] + 2835)], kadr=[(26.5, .5, .5, 1.0), (28.0, .5, .5, 1.03)], ciosy=[(27.42, .9)]),
    ]


def koniec():
    p = Z["koniec"]
    s = mg.ev(p, "taniec")
    return uj(31.0, CZAS, p, [(31.0, s), (CZAS, s + (CZAS - 31.0) * 1000 / TEMPO_TANCA)], kadr=[(31.0, .5, .5, 1.0), (CZAS, .5, .5, 1.0)], ciosy=[(31.0, .8)])


CIEPLO = dict(eks=0.93, gam=1.16, nas=1.12)      # kuźnia jest już bardzo jasna


def lista():
    br, dz, pu = Z["brama"], Z["dzungla"], Z["pustynia"]
    sb, sd, sp = start(br), start(dz), start(pu)
    k_ko = mg.ev(Z["porazka"], "cios", -1, kto="wrog")                  # to samo miejsce i strój, inna próba: czysty wynik bez ikon nad Strażnikiem
    return [
        # 1. przegrana na LV 7
        cios(0.0, 2.0, Z["ko"], 1.5, kto="wrog", sila=1.5, rozbieg=1383),
        uj(2.0, 3.0, Z["porazka"], [(2.0, k_ko + 2990), (3.0, k_ko + 3990)], kadr=[(2.0, .5, .5, 1.0), (3.0, .5, .52, 1.05)]),
        # 2. pierwszy potwór, pierwszy awans
        cios(3.0, 4.0, Z["praca"], 3.5),
        awans(4.0, 5.5, Z["a8"]),
        # 3. kuźnia, 4. jajko
        *kuznia(), *jajko(),
        # 5–7. trening
        awans(12.0, 13.0, Z["a12"]), cios(13.0, 14.0, Z["lv12"], 13.5, sila=.9),
        awans(14.0, 15.0, Z["a61"]), cios(15.0, 16.0, Z["lv61"], 15.5, rozbieg=400),
        awans(16.0, 17.0, Z["a88"]), cios(17.0, 18.0, Z["lv88"], 17.5, sila=1.3),
        # 8. LV 999
        awans(18.0, 20.0, Z["a999"], ciosy=[(18.95, .8)], kadr=[(18.0, .5, .5, 1.0), (20.0, .5, .5, 1.04)]),
        # 9–13. powrót, „Remember me?”, blok, jeden cios, rozpad
        *powrot(),
        # 14. brama i następni strażnicy
        uj(28.0, 29.5, br, [(28.0, sb + 10430), (29.5, sb + 11930)], kadr=[(28.0, .5, .42, 1.22), (29.5, .5, .40, 1.48)]),
        uj(29.5, 30.0, br, [(29.5, sb + 20100), (30.0, sb + 20600)], kadr=[(29.5, .5, .48, 1.30), (30.0, .5, .47, 1.40)], ciosy=[(29.5, .8)]),
        uj(30.0, 30.5, dz, [(30.0, sd + 7700), (30.5, sd + 8200)], kadr=[(30.0, .5, .44, 1.45), (30.5, .5, .43, 1.56)], ciosy=[(30.0, .8)]),
        uj(30.5, 31.0, pu, [(30.5, sp + 7450), (31.0, sp + 7950)], kadr=[(30.5, .5, .5, 1.10), (31.0, .5, .5, 1.18)], ciosy=[(30.5, 1.0)]),
        # 15. plansza końcowa: Crycket tańczy i zaprasza, pokonany Strażnik ma swoje zdanie
        koniec(),
    ]


UJECIA = lista()
BLYSKI = [(0.0, .0, .1), (1.5, .75, .12), (3.0, .35, .10), (4.0, .45, .12), (7.0, .9, .22), (10.0, .6, .14), (12.0, .7, .16), (14.0, .55, .14), (16.0, .55, .14), (18.0, .8, .2),
          (24.5, .55, .10), (28.0, .3, .12), (29.5, .35, .1), (30.0, .35, .1), (30.5, .35, .1), (31.0, .9, .25)]
FIOLET, ROZ = (255, 150, 250), (170, 90, 255)


def nakladki(m, k, t, u):
    B, ZO, C, CN = m.BIALY, m.ZOLTY, m.CZERW, (28, 26, 60)
    # poziom nad całym ujęciem: przy awansie i w walce, która po nim następuje ; znika tuż przed ciosem, bo tam wyskakują liczby i „CRITICAL!”
    for tekst, od, do in (("LV 7", 0.0, 1.98), ("LV 8", 4.0, 5.5), ("LV 12", 12.0, 13.46), ("LV 61", 14.0, 15.46), ("LV 88", 16.0, 17.46)):
        n.poziom(m, k, t, tekst, od, do, cy=190, px=140)
    a, b = T["licznik"]
    if 18.0 <= t < 20.0:
        if t < b:
            n.poziom(m, k, t, "LV %d" % int(88 + (999 - 88) * max(0.0, (t - a) / (b - a)) ** 1.6), 18.0, 20.0, cy=215, px=146)
        else:
            n.poziom(m, k, t, "LV 999", b, 20.0, cy=215, px=190)
    # kuźnia i jajko: jeden duży napis zamiast okienek gry
    if 7.10 <= t < 8.5:
        m.wklej(k, m.napis("UNIQUE!", FIOLET, 190, 0.10, gradient=ROZ), 540, 330, (0.4 + 0.6 * n.wsk(t, 7.10, 0.26)) * (1 + 0.012 * n.math.sin((t - 7.1) * 7)), n.wyj(t, 8.5))
    if T["legendarny"] <= t < 12.0:
        m.wklej(k, m.napis("LEGENDARY\nPET!", ZO, 150, 0.10, gradient=(255, 150, 30)), 540, 330, (0.4 + 0.6 * n.wsk(t, T["legendarny"], 0.26)) * (1 + 0.012 * n.math.sin((t - 10.75) * 7)), n.wyj(t, 12.0))
    # lektor
    y = 1475
    n.slowa(m, k, t, [[("I was…", B, 0.0), ("a NOOB.", C, 0.95)]], 0.0, 1.95, cy=y, px=112)
    n.slowa(m, k, t, [[("So I got to", B, 4.02), ("WORK.", ZO, 4.84)]], 4.0, 5.5, cy=y + 30, px=92)
    n.slowa(m, k, t, [[("Just one", B, 12.17), ("MORE", ZO, 12.6), ("level!", ZO, 12.85)]], 12.1, 13.42, cy=y + (30 if t < 13 else 0), px=92)
    n.slowa(m, k, t, [[("One", B, 14.2), ("MORE!", ZO, 14.42)]], 14.15, 15.42, cy=y + (30 if t < 15 else 0), px=104)
    n.slowa(m, k, t, [[("Okay…", B, 16.1), ("LAST", ZO, 17.1), ("one.", ZO, 17.36)]], 16.05, 17.5, cy=y + (30 if t < 17 else 0), px=104)
    n.slowa(m, k, t, [[("Remember", B, 21.2), ("me?", ZO, 21.55)]], 21.15, 22.45, cy=y, px=124)
    n.slowa(m, k, t, [[("And that was only", B, 28.14)], [("the", B, 28.85), ("FIRST", ZO, 29.02), ("gate.", B, 29.58)]], 28.1, 30.0, cy=300, px=98)
    n.koniec3(m, k, t, 31.0, T["out"], T["free"], T["szukaj"])
    if t < 34.95:
        n.dymek(m, k, t, [[("That…", CN, 33.9)]], 33.9, 36.4, 760, 972, 410, 186, (812, 1118), px=84)
    else:
        n.dymek(m, k, t, [[("That…", CN, 33.9), ("was", CN, 34.98)], [("NOT", (226, 40, 40), 35.22), ("gentle.", CN, 35.62)]], 33.9, 36.4, 760, 972, 410, 186, (812, 1118), px=62)
    n.dymek(m, k, t, [[("Your", CN, 36.5), ("turn!", (226, 40, 40), 36.72)]], 36.5, 39, 748, 965, 424, 140, (500, 1112), px=70)
