# -*- coding: utf-8 -*-
"""Lista cięć reklamy „One Hit” z nagrań gry (czas źródła = ms zegara gry liczone od pierwszego zdarzenia w dzienniku ujęcia)."""
import os

import montaz_gra as mg
import nakladki as n
from czasyt2 import CZAS, T  # noqa: F401

SCIEZKA = os.path.join(mg.M, "muzyka", "t2", "sciezka.wav")
_t0 = {}


def r(plik, ms):
    """ms od pierwszego zdarzenia dziennika -> ms zegara gry."""
    if plik not in _t0:
        d = mg.dziennik(plik)
        _t0[plik] = d[0][0] if d else int(mg.info(plik)[3][0])
    return _t0[plik] + ms


def uj(od, do, plik, klucze, **k):
    """Ujęcie: klucze = [(sekunda reklamy, ms od pierwszego zdarzenia)…]."""
    return dict(od=od, do=do, plik=plik, klucze=[(t, r(plik, ms)) for t, ms in klucze], **k)


def awans(od, do, plik, dlug, **k):
    """Awans: kot spada, wokół „LEVEL UP!”; kadr przesunięty tak, żeby napis gry był cały, a pyszczek nad naszym napisem."""
    d = dict(kadr=[(od, .555, .60, 1.20), (do, .555, .60, 1.235)], maks_ruch=11)
    d.update(k)
    return uj(od, do, plik, [(od, 480), (do, 480 + dlug)], **d)


CIEPLO = dict(eks=0.93, gam=1.16, nas=1.12)      # kuźnia jest już bardzo jasna
# ujęcia „…c” to kopie bez dużych płatków śniegu przy kamerze (odsniez.py)
UJECIA = [
    # 1. przegrana na LV 7
    uj(0.0, 2.0, "ko_4", [(0.0, 2668), (1.5, 4051), (2.0, 4560)], kadr=[(0, .5, .5, 1.0), (1.45, .5, .47, 1.04), (1.5, .5, .5, 1.0), (2.0, .5, .5, 1.03)], ciosy=[(1.5, 1.5)]),
    uj(2.0, 3.0, "ko_4", [(2.0, 7150), (3.0, 8150)], kadr=[(2.0, .5, .5, 1.0), (3.0, .5, .5, 1.03)]),
    # 2. pierwszy potwór, pierwszy awans
    uj(3.0, 4.0, "praca_1", [(3.0, 4167), (4.0, 5167)], kadr=[(3.0, .5, .47, 1.0), (4.0, .5, .47, 1.04)], ciosy=[(3.5, 1.0)]),
    awans(4.0, 5.5, "awans_1c", 1500),
    # 3. kuźnia: bęben staje na UNIQUE, promień, miecz
    uj(5.5, 9.0, "kuznia_unique_smok_2c", [(5.5, 1605), (6.0, 2005), (6.5, 2535), (6.77, 2768), (8.0, 4090), (9.0, 5150)], kolor=CIEPLO,
       kadr=[(5.5, .5, .52, 1.0), (7.95, .48, .58, 1.12), (8.0, .5, .45, 1.0), (9.0, .5, .43, 1.12)], ciosy=[(5.5, .5), (6.0, .5), (6.5, .6), (6.77, .4), (8.0, 1.2)]),
    # 4. jajko: ryk, a w środku słodki pet
    uj(9.0, 11.0, "jajko_1", [(9.0, 5230), (10.0, 6210), (10.75, 7085), (11.0, 7360)], kadr=[(9.0, .5, .5, 1.0), (9.95, .5, .52, 1.10), (10.0, .5, .5, 1.0), (11.0, .5, .46, 1.06)], ciosy=[(9.0, .3), (9.5, .4), (10.0, 1.0), (10.75, .6)]),
    uj(11.0, 12.0, "jajko_1", [(11.0, 9330), (11.5, 9790), (12.0, 10125)], kadr=[(11.0, .5, .56, 1.12), (11.6, .5, .5, 1.0), (12.0, .5, .5, 1.0)]),
    # 5-7. trening
    awans(12.0, 13.0, "awans_2c", 1080),
    uj(13.0, 14.0, "lv12_1", [(13.0, 2868), (14.0, 3868)], kadr=[(13.0, .5, .47, 1.0), (14.0, .5, .47, 1.04)], ciosy=[(13.5, .9)]),
    awans(14.0, 15.0, "awans_8", 1080),
    # kadr przesunięty w prawo: przy lewej krawędzi latają krople z efektu krwawienia
    uj(15.0, 16.0, "lv61_3", [(15.0, 2382), (16.0, 3382)], kadr=[(15.0, 1.0, .0, 1.165), (16.0, 1.0, .0, 1.20)], ciosy=[(15.5, 1.0)]),
    awans(16.0, 17.0, "awans_5", 1080),
    uj(17.0, 18.0, "lv88_2", [(17.0, -500), (18.0, 500)], kadr=[(17.0, .5, .5, 1.0), (18.0, .5, .5, 1.04)], ciosy=[(17.5, 1.3)]),
    # 8. LV 999
    uj(18.0, 20.0, "awans_7", [(18.0, 480), (19.0, 1480), (20.0, 2480)], kadr=[(18.0, .52, .56, 1.12), (20.0, .54, .555, 1.24)], ciosy=[(18.95, .8)], maks_ruch=11),
    # 9-10. powrót: cisza, „Remember me?”
    uj(20.0, 21.0, "wielki_1", [(20.0, 3600), (21.0, 4600)], kadr=[(20.0, .5, .5, 1.0), (21.0, .5, .48, 1.03)], ciosy=[(20.0, .8)]),
    uj(21.0, 22.5, "wielki_1", [(21.0, 1450), (22.5, 2950)], kadr=[(21.0, .5, .5, 1.0), (22.5, .5, .48, 1.03)]),
    # 11-12. BLOCK −50, jeden cios
    uj(22.5, 25.0, "wielki_1", [(22.5, 5386), (23.0, 5886), (23.6, 6452), (24.5, 7221), (25.0, 7730)], kadr=[(22.5, .5, .5, 1.0), (24.4, .5, .48, 1.03), (24.5, .5, .5, 1.0), (25.0, .5, .5, 1.03)], ciosy=[(23.0, .5), (24.5, 1.4)]),
    uj(25.0, 26.5, "wielki_1", [(25.0, 7900), (25.78, 9005), (25.92, 9208), (26.10, 9300), (26.5, 9540)], kadr=[(25.0, .5, .5, 1.0), (26.5, .5, .48, 1.03)], ciosy=[(25.8, 1.8)]),
    # 13. Strażnik rozsypuje się
    uj(26.5, 28.0, "wielki_1", [(26.5, 10620), (28.0, 12120)], kadr=[(26.5, .5, .5, 1.0), (28.0, .5, .5, 1.03)], ciosy=[(27.42, .9)]),
    # 14. brama i następni strażnicy
    uj(28.0, 29.5, "brama_bagno_1", [(28.0, 10010), (29.5, 11510)], kadr=[(28.0, .5, .42, 1.22), (29.5, .5, .40, 1.48)]),
    uj(29.5, 30.0, "brama_bagno_1", [(29.5, 20100), (30.0, 20600)], kadr=[(29.5, .5, .48, 1.30), (30.0, .5, .47, 1.40)], ciosy=[(29.5, .8)]),
    uj(30.0, 30.5, "przelot_dzungla_1", [(30.0, 7700), (30.5, 8200)], kadr=[(30.0, .5, .44, 1.45), (30.5, .5, .43, 1.56)], ciosy=[(30.0, .8)]),
    uj(30.5, 31.0, "przelot_pustynia_1", [(30.5, 7450), (31.0, 7950)], kadr=[(30.5, .5, .5, 1.10), (31.0, .5, .5, 1.18)], ciosy=[(30.5, 1.0)]),
    # 15. plansza nad kolejnymi krainami, na końcu kupka gruzu i zwycięski kot
    uj(31.0, 32.5, "brama_bagno_1", [(31.0, 14500), (32.5, 16000)], kadr=[(31.0, .5, .5, 1.0), (32.5, .5, .5, 1.05)]),
    uj(32.5, 33.5, "przelot_gory_1", [(32.5, 2050), (33.5, 3050)], kadr=[(32.5, .5, .5, 1.0), (33.5, .5, .5, 1.05)]),
    uj(33.5, CZAS, "gruz_2", [(33.5, 60), (CZAS, 3560)], kadr=[(33.5, .5, .5, 1.0), (CZAS, .47, .56, 1.07)]),
]
BLYSKI = [(0.0, .0, .1), (1.5, .75, .12), (3.0, .35, .10), (4.0, .45, .12), (8.0, .9, .22), (10.0, .5, .1), (12.0, .7, .16), (14.0, .55, .14), (16.0, .55, .14), (18.0, .8, .2),
          (24.5, .55, .10), (28.0, .3, .12), (29.5, .35, .1), (30.0, .35, .1), (30.5, .35, .1), (31.0, .9, .25)]


def nakladki(m, k, t, u):
    B, Z, C, CN = m.BIALY, m.ZOLTY, m.CZERW, (28, 26, 60)
    # poziomy (tylko przy awansach; w walce poziom widać na pasku)
    n.poziom(m, k, t, "LV 7", 0.0, 1.98, cy=400, px=132)
    for tekst, od, do in (("LV 8", 4.0, 5.5), ("LV 12", 12.0, 13.0), ("LV 61", 14.0, 15.0), ("LV 88", 16.0, 17.0)):
        n.poziom(m, k, t, tekst, od, do, cy=218, px=146)
    a, b = T["licznik"]
    if 18.0 <= t < 20.0:
        if t < b:
            n.poziom(m, k, t, "LV %d" % int(88 + (999 - 88) * max(0.0, (t - a) / (b - a)) ** 1.6), 18.0, 20.0, cy=272, px=164)
        else:
            n.poziom(m, k, t, "LV 999", b, 20.0, cy=262, px=214)
    # lektor
    y, ya = 1475, 1512                 # ya: przy awansach niżej, żeby nie zasłaniać pyszczka
    n.slowa(m, k, t, [[("I was…", B, 0.0), ("a NOOB.", C, 0.95)]], 0.0, 1.95, cy=y, px=112)
    n.slowa(m, k, t, [[("So I got to", B, 4.02), ("WORK.", Z, 4.84)]], 4.0, 5.5, cy=ya, px=92)
    n.slowa(m, k, t, [[("Just one", B, 12.17), ("MORE", Z, 12.6), ("level!", Z, 12.85)]], 12.1, 13.42, cy=ya if t < 13 else y, px=92)
    n.slowa(m, k, t, [[("One", B, 14.2), ("MORE!", Z, 14.42)]], 14.15, 15.42, cy=ya if t < 15 else y, px=104)
    n.slowa(m, k, t, [[("Okay…", B, 16.1), ("LAST", Z, 17.1), ("one.", Z, 17.36)]], 16.05, 17.5, cy=ya if t < 17 else y, px=104)
    n.slowa(m, k, t, [[("Remember", B, 21.2), ("me?", Z, 21.55)]], 21.15, 22.45, cy=y, px=124)
    n.slowa(m, k, t, [[("And that was only", B, 28.14)], [("the", B, 28.85), ("FIRST", Z, 29.02), ("gate.", B, 29.58)]], 28.1, 30.0, cy=300, px=98)
    n.koniec2(m, k, t, 31.0, T["out"], T["free"], T["szukaj"], T["sklad"], CZAS)
    if t < 34.66:
        n.dymek(m, k, t, [[("That…", CN, 33.6)]], 33.80, 40, 672, 968, 540, 214, (902, 1262), px=104)
    else:
        n.dymek(m, k, t, [[("That…", CN, 33.6), ("was", CN, 34.7)], [("NOT", (226, 40, 40), 34.95), ("gentle.", CN, 35.35)]], 33.80, 40, 672, 968, 540, 214, (902, 1262))
