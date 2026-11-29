# -*- coding: utf-8 -*-
"""Plac budowy „w budowie” w stylu low poly (D-168, lista Pawła z 28.11.2026, p. 1): Brama Twierdzy, Wrota lochów
i Portal krain stoją na razie jako budowa — kamienne fundamenty i niedokończone filary, szkielet z gładkiego ciemnego
drewna, kawałek dachu w kolorze kodu miejsca, rusztowanie z pomostami, sterty desek, taśma ostrzegawcza i tabliczka
z młotkiem. Funkcja miejsca (podpowiedź E) zostaje: punkty interakcji, znaczniki i blokada lochów są te same co dotąd.
Układ: front = +Z (ku placowi), (0, 0, 0) = środek obrysu na ziemi. Kolizję mają fundamenty i filary (gracz nie wchodzi
na plac budowy); rusztowanie, taśma i tabliczka są bez kolizji.
"""
from swiat.krzywe_miasteczko import zestaw
from swiat.miasteczko_bazar import styl


def filar(s, x, z, szer, wys, schodek=True):
    """Niedokończony kamienny filar: pełna bryła do wys, na górze dwa klocki „w trakcie” (schodkowo)."""
    s.blok("Cokół kamienny filar", (x, wys / 2.0, z), (szer, wys, szer), styl.KAMIEN)
    with s.cechy(kolizja=False):
        s.blok("Gzyms cokołu", (x, 2.55, z), (szer + 0.3, 0.3, szer + 0.3), styl.KAMIEN_C)
        if schodek:
            s.blok("Cokół kamienny klocek", (x - szer * 0.22, wys + 0.7, z + szer * 0.1), (szer * 0.5, 1.4, szer * 0.7), styl.KAMIEN)
            s.blok("Cokół kamienny klocek", (x + szer * 0.25, wys + 0.45, z - szer * 0.2), (szer * 0.4, 0.9, szer * 0.5), styl.KAMIEN_C)


def plac_budowy(s, W, D, kolor, H=13.0, brama=True, wrota=False):
    """Plac budowy W × D: fundament z tyłu i po bokach (kolizja), dwa niedokończone filary przy froncie, szkielet
    z belek, fragment dachu w kolorze kodu, rusztowanie przy lewym filarze, deski, skrzynie, taśma i tabliczka.
    brama=True: drewniana rama bramy między filarami; wrota=True: wrota zabite deskami (pod blokadę lochów)."""
    zf, zb = D / 2.0, -D / 2.0
    xl, xr = -W / 2.0, W / 2.0
    # fundament (kolizja): tył i boki
    styl.cokol(s, W, (0, 0, zb + 0.75), gl=1.5, wys=2.4, kolizja=True)
    for sx in (-1, 1):
        styl.cokol(s, D - 1.5, (sx * (W / 2.0 - 0.75), 0, 0.75), gl=1.5, wys=2.4, ry=90, kolizja=True)
    # posadzka z desek (pomost budowy)
    with s.cechy(kolizja=False):
        s.blok("Posadzka", (0, 0.12, -0.5), (W - 3.2, 0.24, D - 3.0), "C8A06A", "WoodPlanks")
    # dwa filary przy froncie (różnej wysokości)
    fx = W / 2.0 - 3.0
    filar(s, -fx, zf - 3.0, 4.4, H * 0.8)
    filar(s, fx, zf - 3.0, 4.4, H * 0.55)
    # szkielet z gładkiego ciemnego drewna: słupy z tyłu, oczep, zastrzał i krokwie z kawałkiem dachu
    with s.cechy(kolizja=False):
        for x in (-fx, -fx / 3.0, fx / 3.0, fx):
            s.blok("Szachulec słup", (x, H / 2.0, zb + 1.5), (0.8, H, 0.8), styl.DREWNO_CIEMNE)
        s.blok("Szachulec oczep", (0, H + 0.4, zb + 1.5), (2 * fx + 1.2, 0.8, 0.9), styl.DREWNO_CIEMNE)
        s.belka("Szachulec zastrzał", (-fx, 2.6, zb + 1.5), (-fx / 3.0, H - 0.4, zb + 1.5), 0.6, styl.DREWNO_CIEMNE, "SmoothPlastic")
        s.belka("Szachulec zastrzał", (fx, 2.6, zb + 1.5), (fx / 3.0, H - 0.4, zb + 1.5), 0.6, styl.DREWNO_CIEMNE, "SmoothPlastic")
        s.blok("Szachulec oczep", (-fx, H * 0.8 + 0.47, (zb + 1.5 + zf - 3.0) / 2.0), (0.8, 0.8, zf - 4.5 - zb), styl.DREWNO_CIEMNE)
        # krokwie nad tyłem (dach dopiero się kładzie) i kawałek połaci z dachówką w kolorze miejsca
        for i, x in enumerate((-fx, -fx / 2.0, 0.0, fx / 2.0, fx)):
            s.belka("Szachulec krokiew", (x, H + 0.8, zb + 0.5), (x, H + 5.0, zb + 6.0), 0.5, styl.DREWNO_CIEMNE, "SmoothPlastic")
        s.belka("Szachulec kalenica", (-fx - 0.6, H + 5.0, zb + 6.0), (fx + 0.6, H + 5.0, zb + 6.0), 0.7, styl.DREWNO_CIEMNE, "SmoothPlastic")
        with s.uklad(pos=(-fx / 2.0, H + 2.9, zb + 3.25), obrot=(-37.4, 0, 0)):
            s.blok("Dach połać", (0, 0.5, 0), (fx + 1.6, 0.9, 7.2), kolor)
            s.blok("Okap", (0, 0.45, -3.4), (fx + 1.9, 1.3, 0.7), styl.ciemniej(s, kolor, 0.6))
        # brama (rama z belek) albo wrota zabite deskami między filarami
        if brama or wrota:
            gx = fx - 2.4
            for x in (-gx, gx):
                s.blok("Szachulec słup", (x, 5.5, zf - 3.2), (0.9, 11.0, 0.9), styl.DREWNO_CIEMNE)
            s.blok("Szachulec oczep", (0, 11.2, zf - 3.2), (2 * gx + 1.6, 1.0, 1.0), styl.DREWNO_CIEMNE)
        if wrota:
            for i in range(5):
                y = 1.6 + i * 2.1
                s.blok("Deski zabite", (0, y, zf - 3.9), (2 * (fx - 2.4) - 0.6, 1.4, 0.3), "C29256" if i % 2 else "A8744A",
                       "WoodPlanks", rot=(0, 0, (-3, 4, -2, 3, -4)[i]))
            s.blok("Deski zabite", (0, 5.5, zf - 3.6), (1.2, 10.4, 0.3), "8C6A44", "WoodPlanks", rot=(0, 0, 32))
    # rusztowanie przy wyższym filarze, sterty desek i skrzynie
    styl.rusztowanie(s, 6.0, H * 0.8 + 1.5, pos=(-fx, 0, zf - 0.6), poziomy=3)
    styl.sterta_desek(s, (fx - 1.0, 0, zf - 7.5), ry=12)
    zestaw.skrzynia(s, (-fx + 4.6, 0, zb + 4.5), ry=-12, dl=3.0, a=2.6, przechyl=0)
    zestaw.beczka(s, (fx - 3.6, 0, zb + 4.0), "woda", r=1.4, h=3.4, przechyl=(0, 0))
    # taśma ostrzegawcza na froncie (punkt E stoi przed nią) i tabliczka z młotkiem
    styl.tasma(s, (xl + 0.5, zf + 0.6), (-1.6, zf + 1.0), zn=0)
    styl.tasma(s, (1.6, zf + 1.0), (xr - 0.5, zf + 0.6), zn=1)
    styl.tabliczka_budowy(s, (fx - 3.0, 0, zf + 1.8), ry=-14)
