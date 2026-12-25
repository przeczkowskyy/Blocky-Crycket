#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Makieta aren walki Las i Dżungla w stylu Candy Sky (Paweł 25.12.2026). Status: propozycja.

Nakładka na pakiet swiat/areny_walki (tylko import — tamte pliki zostają bez zmian): ten sam model, to samo położenie,
ten sam znacznik Scena i ten sam profil kamer; inne kolory, kule zamiast klocków, ozdobne posadzki, jasny horyzont.

    python -B swiat/areny_jasne/candy.py                    # Las i Dżungla: części, znaczniki, nastrój, DaneAren.luau
    python -B swiat/areny_jasne/candy.py sprawdz [arena]    # wolna przestrzeń, horyzont, tło (kontrola z sprawdz.py)
    python -B swiat/areny_jasne/candy.py podglad [arena]    # Blender → <arena>/podglad/
    python -B swiat/areny_jasne/candy.py plansza            # podglad/porownanie_v1.jpg
"""
import copy
import json
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
WALKI = os.path.join(REPO, "swiat", "areny_walki")
for _s in (REPO, WALKI):
    if _s not in sys.path:
        sys.path.insert(0, _s)

import generuj as G  # noqa: E402
import kamery  # noqa: E402
import plan as P  # noqa: E402
import rekwizyty as R  # noqa: E402

ARENY = ("las", "dzungla")     # Bagno jest już Candy Sky (24.12) i zostaje bez zmian; plan_bagno i bagno/ to porzucona próba


# =========================================================================== rodziny Candy (kule i walce)
def drzewo_kula(s, rnd, pos, k=1.0, ry=0.0, kolory=("kor1", "kor2", "kor3"), pien="pien", owoce=None, liany=False):
    """Gruby ciepły pień, korona z czterech kul i kilka „cukierków” na niej. Wys. ok. 21·k."""
    x, y, z = pos
    kol = list(kolory)
    rnd.shuffle(kol)
    with s.uklad(pos=(x, y, z), obrot=(0, ry, rnd.choice((-1, 1)) * rnd.uniform(1, 4))), s.uklad(skala=k):
        s.walec("Pień", (0, 6.0, 0), 1.15, 12.6, pien, os="y")
        s.walec("Korzeń", (0, 0.6, 0), 1.9, 1.6, pien, os="y")
        s.kula("Korona", (0, 15.0, 0), 11.0, kol[0])
        s.kula("Korona", (4.6, 12.8, 0.8), 7.2, kol[1])
        s.kula("Korona", (-4.4, 13.2, -0.4), 7.6, kol[2 % len(kol)])
        s.kula("Korona", (0.6, 19.2, 0.6), 6.4, kol[1])
        if owoce:
            for dx, dy, dz in ((-2.6, 16.4, 4.9), (3.4, 14.6, 4.2), (1.0, 19.8, 3.4), (-6.0, 12.6, 2.8)):
                s.kula("Cukierek", (dx, dy, dz), 1.3, owoce)
        if liany:
            for dx, dz, dl in ((-5.6, 2.0, 6.0), (-2.2, 4.4, 4.2), (3.4, 4.2, 5.4), (6.2, 1.6, 3.6)):
                s.walec("Liana", (dx, 11.0 - dl / 2.0, dz), 0.22, dl, "liana", os="y")
                s.kula("Liana kwiat", (dx, 11.0 - dl, dz), 0.9, owoce or "kw_roz")
    return 23.0 * k, 8.4 * k


def krzak_kula(s, rnd, pos, k=1.0, kolory=("kor1", "kor2", "kor3"), jagody=None):
    x, y, z = pos
    kol = list(kolory)
    rnd.shuffle(kol)
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.uklad(skala=k):
        s.kula("Krzak", (0, 1.2, 0), 3.6, kol[0])
        s.kula("Krzak", (1.9, 0.7, 0.5), 2.6, kol[1])
        s.kula("Krzak", (-1.8, 0.8, -0.3), 2.8, kol[2 % len(kol)])
        if jagody:
            for dx, dy, dz in ((0.2, 2.6, 1.3), (-1.9, 1.7, 1.0), (2.2, 1.5, 1.4)):
                s.kula("Jagoda", (dx, dy, dz), 0.65, jagody)
    return 3.2 * k, 3.2 * k


def muchomor(s, rnd, pos, k=1.0, ry=0.0, kapelusz="kap_roz"):
    """Muchomor-cukierek: kremowy trzon, kopuła z czterech krążków i czubka, kremowe kropki. Wys. ok. 11·k."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(rnd.uniform(-3, 3), ry, rnd.uniform(-3, 3))), s.uklad(skala=k):
        s.walec("Trzon", (0, 3.3, 0), 1.3, 7.0, "krem", os="y")
        s.walec("Trzon stopa", (0, 0.7, 0), 1.8, 1.6, "krem", os="y")
        s.walec("Kryza", (0, 5.0, 0), 1.9, 0.45, "krem_cien", os="y")
        s.walec("Kapelusz spód", (0, 6.9, 0), 4.5, 0.5, "krem_cien", os="y")
        for r, y0, h in ((5.0, 7.15, 0.95), (4.75, 8.1, 0.65), (4.15, 8.75, 0.6), (3.3, 9.35, 0.55), (2.2, 9.9, 0.5)):
            s.walec("Kapelusz", (0, y0 + h / 2.0, 0), r, h, kapelusz, os="y")
        s.kula("Kapelusz czubek", (0, 10.6, 0), 2.2, kapelusz)
        for i in range(6):
            a = math.radians(60 * i + 15)
            r, yy = ((4.65, 8.0), (3.65, 9.1))[i % 2]
            s.kula("Kropka", (r * math.cos(a), yy, r * math.sin(a)), 1.25 if i % 2 == 0 else 0.95, "krem")
    return 11.8 * k, 5.2 * k


def kwiaty_candy(s, rnd, pos, k=1.0, kolory=("kw_roz", "kw_zolty", "kw_bialy")):
    """Trzy kwiaty-lizaki: łodyga, płaska główka i złoty środek."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.uklad(skala=k), s.cechy(cien=False):
        for i in range(3):
            a = math.radians(120 * i + rnd.uniform(-20, 20))
            h = rnd.uniform(0.9, 1.7)
            px, pz = 0.9 * math.cos(a), 0.9 * math.sin(a)
            s.walec("Łodyga", (px, h / 2.0, pz), 0.12, h, "liana", os="y")
            s.walec("Kwiat", (px, h + 0.13, pz), 0.65, 0.26, rnd.choice(kolory), os="y")
            s.kula("Kwiat środek", (px, h + 0.28, pz), 0.5, "kw_srodek")
    return 2.2 * k, 1.6 * k


def kepa_lisci(s, rnd, pos, k=1.0):
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.uklad(skala=k), s.cechy(cien=False):
        s.kula("Kępka", (0, 0.3, 0), 1.8, "kor2")
        s.kula("Kępka", (1.1, 0.1, 0.5), 1.3, "kor3")
        s.kula("Kępka", (-1.0, 0.1, 0.4), 1.4, "kor1")
    return 1.3 * k, 1.8 * k


def glaz_kula(s, rnd, pos, k=1.0):
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.uklad(skala=k):
        s.kula("Głaz", (0, 0.9, 0), 3.8, "glaz")
        s.kula("Głaz", (2.0, 0.4, 0.6), 2.4, "glaz_jasny")
        s.kula("Mech", (-0.3, 2.5, 0), 1.6, "kor3")
    return 3.4 * k, 3.4 * k


def pien_olbrzym(s, rnd, pos, k=1.0, ry=0.0, korona_ku=None):
    """Gruby pień w ciepłym brązie, korzenie-kule i wielkie kule korony wysoko nad polaną (od 30·k)."""
    x, y, z = pos
    d = 7.6 * k
    ku = math.radians(korona_ku if korona_ku is not None else rnd.uniform(0, 360))
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.walec("Olbrzym pień", (0, 16.0 * k, 0), d / 2.0, 33.0 * k, "pien", os="y")
        s.walec("Olbrzym stopa", (0, 1.0 * k, 0), d / 2.0 + 1.0, 2.4 * k, "pien_ciemny", os="y")
        s.walec("Olbrzym pas", (0, 13.0 * k, 0), d / 2.0 + 0.25, 0.9 * k, "pien_jasny", os="y")
        for i in range(3):
            a = math.radians(120 * i + rnd.uniform(-20, 20))
            s.kula("Olbrzym korzeń", (math.cos(a) * d / 2.0, 0.5, math.sin(a) * d / 2.0), 3.4 * k, "pien_ciemny")
    # korona w układzie areny (bez obrotu pnia), wychylona ku `ku`
    cx, cz = math.cos(ku), math.sin(ku)
    for odl, wys, sr, kol in ((2.0, 38.0, 18.0, "kor1"), (10.0, 35.5, 12.0, "kor2"), (-6.0, 36.0, 13.0, "kor3"),
                              (3.0, 47.0, 12.0, "kor2")):
        s.kula("Olbrzym korona", (x + cx * odl * k, y + wys * k, z + cz * odl * k), sr * k, kol)
    return 52.0 * k, 7.0 * k


def lisc_okragly(s, rnd, pos, k=1.0, ry=0.0):
    """Liść-parasol Dżungli z krążków: dwie łodygi i dwa okrągłe liście z żyłką. Wys. ok. 8·k."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        for dx, h, r, ry2, kol in ((0.0, 7.0, 3.8, 0, "kor1"), (3.4, 4.4, 2.7, 140, "kor3")):
            with s.uklad(pos=(dx, 0, 0), obrot=(0, ry2, 0)):
                s.walec("Łodyga", (0, h / 2.0, 0), 0.3, h, "liana", os="y")
                with s.uklad(pos=(0, h, 0.6), obrot=(16, 0, 0)):
                    s.walec("Liść", (0, 0, 0), r, 0.35, kol, os="y")
                    s.blok("Liść żyłka", (0, 0.23, 0), (0.28, 0.12, r * 1.75), "liana")
    return 9.0 * k, 5.6 * k


def hibiskus(s, rnd, pos, k=1.0, ry=0.0, platek="kw_roz"):
    """Wielki kwiat dżungli: łodyga, dwa liście, pięć okrągłych płatków przechylonych ku placowi. Wys. ok. 8·k."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        s.walec("Łodyga", (0, 2.6, 0), 0.4, 5.4, "liana", os="y")
        for sx in (-1, 1):
            s.walec("Liść", (sx * 1.9, 1.0 + 0.3 * sx, 0.4), 2.0, 0.3, "kor1", os="y", rot=(8, 0, sx * 18))
        with s.uklad(pos=(0, 5.6, 0.3), obrot=(55, 0, 0)):
            for i in range(5):
                a = math.radians(72 * i + 18)
                s.walec("Płatek", (2.0 * math.cos(a), 0.06 * i, 2.0 * math.sin(a)), 1.65, 0.3, platek, os="y")
            s.kula("Kwiat środek", (0, 0.6, 0), 1.8, "kw_zolty")
    return 9.0 * k, 4.0 * k


def swiatynia_candy(s, rnd, pos, k=1.0, ry=0.0):
    """Świątynia areny (R.swiatynia) w kremowym piaskowcu + turkusowe pasy tarasów, złote kule w narożnikach i złota
    kopuła na kapliczce."""
    R.swiatynia(s, rnd, pos, k, ry)
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k), s.cechy(cien=False):
        yb = 0.0
        for i, (w, d) in enumerate(((42.0, 30.0), (34.0, 24.0), (26.0, 18.0), (18.0, 12.0))):
            przod = -2.0 - 1.5 * i + d / 2.0
            pol = (w - 12.0) / 2.0
            for sx in (-1, 1):
                s.blok("Świątynia pas", (sx * (6.0 + pol / 2.0), yb + 2.6, przod + 0.1), (pol, 1.1, 0.2), "akc_turkus")
                s.kula("Świątynia gałka", (sx * (w / 2.0 - 0.9), yb + 5.0, przod - 0.9), 1.9, "dzungla_zloto")
            yb += 4.0
        s.kula("Świątynia słońce", (0, 27.4, -5.0), 3.6, "dzungla_zloto")
    return 30.0 * k, 21.0 * k


def wodospad_candy(s, rnd, pos, k=1.0, ry=0.0):
    """Wodospad z kremowej skały z okrągłą zielenią na krawędzi, turkusowa woda i sadzawka. Wys. ok. 36·k."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        for px, r, h, kol in ((-10.0, 7.0, 27.0, "dzungla_kamien_ciemny"), (0.0, 7.6, 32.0, "dzungla_kamien"),
                              (10.5, 6.6, 23.0, "dzungla_kamien_ciemny")):
            s.walec("Urwisko", (px, h / 2.0 - 0.5, -4.0), r, h + 1.0, kol, os="y")
            s.kula("Urwisko mech", (px, h - 1.6, -4.0), r * 1.9, "kor2")
        with s.cechy(cien=False):
            s.blok("Wodospad", (0, 15.6, 3.9), (9.6, 31.0, 1.0), "dzungla_woda")
            s.blok("Wodospad smuga", (2.2, 15.6, 4.5), (1.8, 31.0, 0.2), "dzungla_piana")
            s.blok("Wodospad smuga", (-2.6, 15.6, 4.5), (0.9, 31.0, 0.2), "dzungla_woda_jasna")
            s.walec("Sadzawka", (0, 0.1, 9.0), 9.5, 0.2, "dzungla_woda", os="y")
            for dx, dz, d in ((-2.6, 5.0, 3.0), (0.4, 5.6, 4.0), (3.0, 4.8, 2.8)):
                s.kula("Piana", (dx, 0.2, dz), d, "dzungla_piana")
            for dx, yy, dz, d, kol in ((-6.4, 31.6, 1.6, 6.0, "kor1"), (6.2, 31.0, 1.4, 5.4, "kor3"), (-10.5, 2.0, 6.0, 7.0, "kor1"),
                                       (10.0, 1.8, 6.4, 6.4, "kor2"), (-9.0, 18.0, 2.6, 4.0, "kor3"), (10.6, 13.0, 1.8, 3.8, "kor1")):
                s.kula("Zieleń wodospadu", (dx, yy, dz), d, kol)
            for dx, yy, dz in ((-8.2, 4.8, 8.6), (8.6, 4.2, 9.0), (-8.0, 19.6, 4.2)):
                s.kula("Kwiat wodospadu", (dx, yy, dz), 1.6, "kw_roz")
    return 37.0 * k, 18.5 * k


def _r(fn, h, p, **stale):
    def bud(b, s, r, pos, k, ry, o):
        kw = dict(stale)
        for n in ("kolory", "owoce", "liany", "kapelusz", "korona_ku", "jagody", "platek"):
            if n in o:
                kw[n] = o[n]
        return fn(s, r, pos, k, ry, **kw)
    return bud, lambda k: h * k, lambda k: p * k


G.RODZINY.update({
    "c_drzewo": _r(drzewo_kula, 23.0, 8.4),
    "c_krzak": _r(lambda s, r, p, k, ry, **kw: krzak_kula(s, r, p, k, **kw), 3.4, 3.2),
    "c_muchomor": _r(muchomor, 11.8, 5.2),
    "c_kwiaty": _r(lambda s, r, p, k, ry, **kw: kwiaty_candy(s, r, p, k, **kw), 2.2, 1.6),
    "c_kepa": _r(lambda s, r, p, k, ry: kepa_lisci(s, r, p, k), 1.3, 1.8),
    "c_glaz": _r(lambda s, r, p, k, ry: glaz_kula(s, r, p, k), 3.6, 3.4),
    "c_olbrzym": _r(pien_olbrzym, 52.0, 7.0),
    "c_lisc": _r(lisc_okragly, 9.0, 5.6),
    "c_swiatynia": _r(swiatynia_candy, 30.0, 21.0),
    "c_hibiskus": _r(hibiskus, 9.0, 4.0),
    "c_wodospad": _r(wodospad_candy, 37.0, 18.5),
})
G.TWARZA = G.TWARZA + ("c_swiatynia", "c_wodospad")


# =========================================================================== budowa: posadzki, obręcz, korony, horyzont
def _plat(s, nazwa, x, z, r, gora, kolor, obr=0.0):
    """Krążek posadzki o wierzchu na wysokości `gora`."""
    s.walec(nazwa, (x, gora - 0.02, z), r, 0.04, kolor, os="y", rot=(0, obr, 0))


class Candy(G.Budowa):
    def plac(self):
        A, s = self.A, self.s
        styl = A["plac"]["styl"]
        if not styl.startswith("candy_"):
            return super().plac()
        Rp = P.R_PLAC
        with s.grupa("Plac"), s.cechy(cien=False):
            # podstawa i brzeg (wierzch 0), potem motyw warstwami co 0,028–0,032 (najwyżej 0,118)
            s.walec("Posadzka", (0, -0.5, 0), Rp, 1.0, "p_brzeg", os="y", rot=(0, 13, 0))
            s.walec("Posadzka obrys", (0, -0.74, 0), Rp + 0.6, 0.92, "p_obrys", os="y", rot=(0, 7, 0))
            if styl == "candy_las":                    # wielki kwiat z liśćmi na piaskowym krążku
                _plat(s, "Posadzka pole", 0, 0, Rp - 1.7, 0.030, "p_pole", 13)
                for i in range(8):                     # liście: trzy krążki w kroplę + żyłka
                    with s.uklad(obrot=(0, 45 * i + 22.5, 0)):
                        for x, r in ((12.4, 2.25), (14.6, 1.75), (16.3, 1.05)):
                            _plat(s, "Liść", x, 0, r, 0.060, "p_lisc")
                        s.blok("Liść żyłka", (13.7, 0.072, 0), (6.2, 0.04, 0.3), "p_lisc_jasny")
                for i in range(8):                     # płatki
                    with s.uklad(obrot=(0, 45 * i, 0)):
                        _plat(s, "Płatek", 6.2, 0, 2.35, 0.060, "p_platek" if i % 2 else "p_platek2")
                _plat(s, "Kwiat środek obwódka", 0, 0, 5.0, 0.090, "p_biel", 29)
                _plat(s, "Kwiat środek", 0, 0, 3.9, 0.118, "p_zloto", 13)
            elif styl == "candy_dzungla":              # słońce z promieniami i liśćmi w turkusowym kręgu
                _plat(s, "Posadzka turkus", 0, 0, Rp - 1.5, 0.030, "p_turkus", 13)
                _plat(s, "Posadzka pole", 0, 0, Rp - 3.0, 0.060, "p_pole", 29)
                for i in range(8):
                    with s.uklad(obrot=(0, 45 * i + 22.5, 0)):
                        for x, r in ((13.4, 2.0), (15.3, 1.55), (16.8, 0.95)):
                            _plat(s, "Liść", x, 0, r, 0.090, "p_lisc")
                for i in range(12):                    # promienie-krople
                    with s.uklad(obrot=(0, 30 * i, 0)):
                        _plat(s, "Promień", 8.0, 0, 1.35, 0.090, "p_zloto")
                        _plat(s, "Promień", 9.7, 0, 0.85, 0.090, "p_zloto")
                _plat(s, "Słońce obwódka", 0, 0, 6.3, 0.090, "p_zloto", 13)
                _plat(s, "Słońce", 0, 0, 4.9, 0.118, "p_platek", 29)
            else:                                      # candy_bagno: deski, turkusowy krąg i grzybień
                s.walec("Pomost spód", (0, -1.45, 0), Rp - 0.4, 0.92, "p_obrys", os="y")
                for i in range(-7, 8):
                    d = i * 2.8
                    dl = 2.0 * math.sqrt(max(0.0, (Rp - 1.5) ** 2 - d * d))
                    if dl > 1.0:
                        s.blok("Pomost szczelina", (d, 0.01, 0), (0.2, 0.04, dl), "p_obrys")
                _plat(s, "Krąg", 0, 0, 12.4, 0.060, "p_turkus", 13)
                _plat(s, "Liść grzybienia", 0, 0, 11.0, 0.090, "p_lisc", 29)
                for i in range(8):
                    with s.uklad(obrot=(0, 45 * i + 22.5, 0)):
                        _plat(s, "Płatek", 5.2, 0, 2.55, 0.118, "p_platek" if i % 2 else "p_platek2")
                s.walec("Kwiat środek", (0, 0.128, 0), 3.2, 0.04, "p_zloto", os="y")

    def obrecz(self):
        o = self.A["obrecz"]
        if o["rodzina"] != "cukierki":
            return super().obrecz()
        s, rnd = self.s, self.rnd
        y = self.A["grunt"]["y"]
        for i in range(o["n"]):
            kat = 360.0 * (i + 0.5) / o["n"]
            if any(G._w_luku(kat, a, b) for a, b in o.get("przerwy", [])):
                continue
            a = math.radians(kat)
            x, z = o["r"] * math.cos(a), o["r"] * math.sin(a)
            n0 = len(s.czesci)
            with s.grupa("Obrecz"):
                kol = o["kolory"][i % len(o["kolory"])]
                s.walec("Cukierek obręczy", (x, (y + 0.45) / 2.0, z), 1.25, 0.45 - y, o["podstawa"], os="y")
                s.kula("Cukierek obręczy", (x, 0.3, z), 1.5 + 0.2 * (i % 2), kol)
            if self.narusza(n0):
                del s.czesci[n0:]

    def korony_nad(self):
        kn = self.A.get("korony_nad")
        if not kn:
            return
        s, rnd = self.s, self.rnd
        for i in range(kn["n"]):
            kat = 360.0 * (i + rnd.uniform(-0.25, 0.25)) / kn["n"]
            a = math.radians(kat)
            r = rnd.uniform(*kn["r"])
            y = rnd.uniform(*kn["y"])
            kol = rnd.sample(("kor1", "kor2", "kor3"), 3)
            n0 = len(s.czesci)
            with s.grupa("Korony"), s.cechy(cien=False):
                x, z = r * math.cos(a), r * math.sin(a)
                d = rnd.uniform(*kn["d"])
                s.kula("Korona nad polaną", (x, y, z), d, kol[0])
                for j, kk in ((-1, kol[1]), (1, kol[2])):
                    s.kula("Korona nad polaną", (x - j * d * 0.45 * math.sin(a), y - 1.2, z + j * d * 0.45 * math.cos(a)), d * 0.66, kk)
            if self.narusza(n0):
                del s.czesci[n0:]

    def sylwety(self):
        wszystkie = self.A.get("sylwety", [])
        swoje = [w for w in wszystkie if w["rodzina"] in ("pagorki", "wal_kul")]
        self.A = dict(self.A, sylwety=[w for w in wszystkie if w not in swoje])
        super().sylwety()
        s, rnd = self.s, self.rnd
        y0 = self.A["grunt"]["y"]
        with s.grupa("Dal"), s.cechy(cien=False):
            for w in swoje:
                n = w["n"]
                for i in range(n):
                    kat = 360.0 * i / n + w.get("faza", 0.0)
                    a = math.radians(kat)
                    if w["rodzina"] == "wal_kul":       # ciągły pierścień wielkich kul = zamknięty, miękki horyzont
                        s.kula("Wał horyzontu", (w["r"] * math.cos(a), y0, w["r"] * math.sin(a)), w["d"] * (1.0 + 0.1 * (i % 2)),
                               w["kolory"][i % len(w["kolory"])])
                    else:
                        r = rnd.uniform(*w["r"])
                        d = rnd.uniform(*w["d"])
                        s.kula("Pagórek", (r * math.cos(a), y0 - d * 0.22, r * math.sin(a)), d, rnd.choice(w["kolory"]))

    def buduj(self):
        super().buduj()
        # Candy Sky = gładkie tworzywo; faktury (Slate, Wood, Grass, Sand) przyciemniają i brudzą kolory
        mat = self.s.materialy
        if "SmoothPlastic" not in mat:
            mat.append("SmoothPlastic")
        gl = mat.index("SmoothPlastic")
        for c in self.s.czesci:
            if mat[c[12]] != "Neon":
                c[12] = gl
        return self


# =========================================================================== plan (nadpisania wpisów z plan.py)
def _luki(rodzina, luki, r, n, k, grupa="Bliskie", **kw):
    return dict({"grupa": grupa, "rodzina": rodzina, "luki": luki, "r": r, "n": n, "k": k}, **kw)


def _pkt(rodzina, kat, r, k=1.0, grupa="Kulisy", **kw):
    return dict({"grupa": grupa, "rodzina": rodzina, "kat": kat, "r": r, "k": k}, **kw)


def plan_las():
    A = copy.deepcopy(P.ARENY["las"])
    A["paleta"] = {
        "kor1": "6CCB55", "kor2": "8FDD5C", "kor3": "A9E86C", "pien": "BC7C3C", "pien_ciemny": "9C622E", "pien_jasny": "E0A45C",
        "krem": "FFF2D2", "krem_cien": "F2D9A8", "kap_roz": "F4628F", "kap_czerw": "F0564C", "kap_pom": "FF9D42",
        "kw_roz": "FF8FC0", "kw_zolty": "FFD94A", "kw_bialy": "FFF8EA", "kw_srodek": "FFB52E", "liana": "4FB04A",
        "glaz": "C3CFE6", "glaz_jasny": "DCE4F4",
        "p_brzeg": "E9C078", "p_obrys": "C98F4C", "p_pole": "F0CF8C", "p_lisc": "86CF5C", "p_lisc_jasny": "C4EE94",
        "p_platek": "F9A8C9", "p_platek2": "FFD3E3", "p_biel": "FFF6E4", "p_zloto": "FFC93C",
        "s_1": "7ED08A", "s_2": "A3DFA6", "s_3": "C3EBC4", "w_1": "9FDB8C", "w_2": "B9E6A2",
        "g_tlo": "8CD462", "g_srodek": "A0DF6E", "g_slonce": "BDEA83",
    }
    A["grunt"] = {"y": -0.6, "kolor": "g_tlo", "mat": "SmoothPlastic",
                  "laty": [{"r": 54.0, "kolor": "g_srodek", "mat": "SmoothPlastic"}, {"r": 34.0, "kolor": "g_slonce",
                                                                                     "mat": "SmoothPlastic"}],
                  "plamy": {"n": 12, "r": (62, 190), "rozmiar": (9, 22), "kolory": ["g_srodek", "g_slonce"]}}
    A["plac"] = {"styl": "candy_las", "kolory": ["p_pole", "p_brzeg", "p_obrys"]}
    A["obrecz"] = {"rodzina": "cukierki", "r": 23.7, "n": 26, "kolory": ["kw_roz", "kw_bialy", "kw_zolty"], "podstawa": "krem_cien",
                   "przerwy": [(262, 278)]}
    A["warstwy"] = [
        _luki("c_krzak", [(200, 250), (290, 340)], (30, 50), 7, (0.7, 1.0), min_odstep=8.0, dosun=True, jagody="kw_roz"),
        _luki("c_muchomor", [(208, 248), (292, 332)], (40, 58), 4, (0.45, 0.7), min_odstep=9.0, dosun=True, kapelusz="kap_pom"),
        _luki("c_kwiaty", [(0, 360)], (26, 64), 22, (0.9, 1.3), min_odstep=5.0),
        _luki("c_kepa", [(190, 350)], (26, 52), 10, (0.9, 1.3)),
        _luki("c_krzak", [(35, 145)], (40, 80), 5, (0.9, 1.2), min_odstep=14.0),
        _luki("c_krzak", [(0, 360)], (60, 94), 18, (1.4, 2.0), "Sciana", dosun=True),
        _luki("c_drzewo", [(0, 250), (290, 360)], (66, 98), 24, (1.0, 1.4), "Sciana", dosun=True, min_odstep=13.0),
        _luki("c_drzewo", [(250, 290)], (100, 116), 4, (1.0, 1.3), "Sciana", dosun=True, min_odstep=13.0),
        _luki("c_drzewo", [(0, 360)], (104, 126), 14, (1.3, 1.7), "Sciana", dosun=True, min_odstep=17.0),
    ]
    A["punkty"] = [
        _pkt("c_muchomor", 2, 40, 1.7, ry=200, kapelusz="kap_roz"), _pkt("c_muchomor", 351, 46, 1.15, ry=40, kapelusz="kap_pom"),
        _pkt("c_muchomor", 178, 40, 1.85, ry=20, kapelusz="kap_czerw"), _pkt("c_muchomor", 189, 46, 1.2, ry=110, kapelusz="kap_pom"),
        _pkt("c_glaz", 10, 29, 0.8), _pkt("c_glaz", 170, 30, 0.9),
        _pkt("c_krzak", 357, 26, 1.0, jagody="kw_roz"), _pkt("c_krzak", 184, 26, 1.0, jagody="kw_zolty"),
        # wielkie muchomory-cukierki na tle: znak polany, rama wokół walczących
        _pkt("c_muchomor", 255, 72, 2.0, "Muchomory", ry=20, kapelusz="kap_roz"),
        _pkt("c_muchomor", 287, 78, 2.5, "Muchomory", ry=70, kapelusz="kap_czerw"),
        _pkt("c_muchomor", 272, 98, 1.5, "Muchomory", ry=0, kapelusz="kap_pom"),
        _pkt("c_muchomor", 90, 96, 2.2, "Muchomory", ry=0, kapelusz="kap_roz"),
        _pkt("c_olbrzym", 234, 70, 1.05, "Olbrzymy", korona_ku=60), _pkt("c_olbrzym", 310, 70, 1.05, "Olbrzymy", korona_ku=120),
        _pkt("c_olbrzym", 14, 58, 1.0, "Olbrzymy", korona_ku=190), _pkt("c_olbrzym", 166, 58, 1.0, "Olbrzymy", korona_ku=350),
        _pkt("c_olbrzym", 118, 96, 1.2, "Olbrzymy", korona_ku=280),
    ]
    A["korony_nad"] = {"n": 9, "r": (66, 96), "y": (44.0, 52.0), "d": (15.0, 21.0)}
    A["sylwety"] = [
        {"rodzina": "sylweta_candy", "r": (138, 162), "krok_kata": 11.0, "k": (1.4, 1.9), "kolor": "s_1"},
        {"rodzina": "sylweta_candy", "r": (168, 196), "krok_kata": 13.0, "k": (1.8, 2.3), "kolor": "s_2"},
        {"rodzina": "pagorki", "r": (204, 222), "n": 18, "d": (70, 104), "kolory": ["w_1", "w_2"]},
        {"rodzina": "wal_kul", "r": 232.0, "n": 26, "d": 108.0, "kolory": ["s_3", "w_2"], "faza": 7.0},
    ]
    A["nastroj"] = {"Density": 0.22, "Offset": 0.2, "Haze": 1.0, "Glare": 0.1, "Color": "E4F6E8", "Decay": "BFE3D8"}
    A["detale"] = [{"typ": "liscie", "n": 12, "r": [26, 60], "y": [6, 26], "kolory": ["FF8FC0", "FFD94A", "A9E86C", "FFF8EA"]},
                   {"typ": "pylki", "punkty": "Muchomory", "kolor": "FFF2B0", "tempo": 3}]
    return A


def plan_bagno():
    A = copy.deepcopy(P.ARENY["bagno"])
    A["paleta"] = dict(A["paleta"], **{
        "bagno_woda": "6FE3E0", "bagno_ton": "4FD0DC", "bagno_rzesa": "A6E65C", "bagno_deska": "EDBB74",
        "bagno_deska_ciemna": "BC8047", "bagno_trawa": "7FD65A", "bagno_trawa_jasna": "9FE672", "bagno_kora": "B57B45",
        "bagno_broda": "A5EBD2", "korona_c1": "55D6B4", "korona_c2": "79E3C6", "korona_c3": "9EEDD6",
        "kwiat_platek": "FF8EC4", "kwiat_platek_jasny": "FFC6E0", "chata_dach": "F4699E",
        "kor1": "55D6B4", "kor2": "79E3C6", "kor3": "9EEDD6", "pien": "B57B45", "liana": "58B86A",
        "krem": "FFF2D2", "kw_roz": "FF8EC4", "kw_zolty": "FFD94A", "kw_bialy": "FFF8EA", "kw_srodek": "FFB52E",
        "p_brzeg": "EDBB74", "p_obrys": "BC8047", "p_turkus": "3CCFC4", "p_lisc": "98E06A", "p_platek": "FF8EC4",
        "p_platek2": "FFD0E5", "p_zloto": "FFD94A",
        "bagno_sylweta_1": "7FDCC4", "bagno_sylweta_2": "A6E8D8", "bagno_sylweta_3": "C6F0EA", "w_1": "A9E9C9", "w_2": "C2F0D8",
    })
    A["grunt"] = {"y": -1.8, "kolor": "bagno_ton", "mat": "SmoothPlastic", "woda": True,
                  "laty": [{"r": 46.0, "kolor": "bagno_woda", "mat": "SmoothPlastic"}],
                  "plamy": {"n": 14, "r": (50, 180), "rozmiar": (4, 12), "kolory": ["bagno_woda"]}}
    A["plac"] = {"styl": "candy_bagno", "kolory": ["p_brzeg", "p_turkus", "p_obrys"], "material": "SmoothPlastic"}
    w = [x for x in A["warstwy"] if x["rodzina"] != "kepa_trzciny" or x["grupa"] != "Sciana"]
    w += [
        _luki("kepa_trzciny", [(0, 245), (295, 360)], (60, 94), 9, (1.0, 1.0), "Sciana", dosun=True),
        _luki("lotos", [(200, 258), (282, 340)], (30, 56), 6, (0.7, 1.0), dosun=True, min_odstep=8.0),
        _luki("c_kwiaty", [(200, 250), (290, 340)], (28, 52), 6, (0.9, 1.1), min_odstep=7.0),
    ]
    A["warstwy"] = w
    A["sylwety"] = [
        {"rodzina": "sylweta_candy", "r": (138, 165), "krok_kata": 12.0, "k": (1.3, 1.8), "kolor": "bagno_sylweta_1"},
        {"rodzina": "sylweta_candy", "r": (170, 200), "krok_kata": 13.0, "k": (1.6, 2.2), "kolor": "bagno_sylweta_2"},
        {"rodzina": "pagorki", "r": (206, 222), "n": 16, "d": (66, 96), "kolory": ["w_1", "w_2"]},
        {"rodzina": "wal_kul", "r": 232.0, "n": 24, "d": 92.0, "kolory": ["bagno_sylweta_3", "w_2"], "faza": 7.0},
    ]
    A.pop("mgla_platy", None)
    A["nastroj"] = {"Density": 0.2, "Offset": 0.15, "Haze": 0.9, "Glare": 0.1, "Color": "E0F7F4", "Decay": "B4E6EC"}
    A["detale"] = [{"typ": "ogniki", "n": 9, "r": [30, 84], "y": [0.5, 6.0], "kolor": "FFE27A", "swiatla": 3},
                   {"typ": "babelki", "n": 10, "r": [25, 70], "kolor": "EFFFFB"}]
    return A


def plan_dzungla():
    A = copy.deepcopy(P.ARENY["dzungla"])
    A["paleta"] = {
        "dzungla_kamien": "F4D9A4", "dzungla_kamien_ciemny": "DFB77A", "dzungla_kamien_jasny": "FFEDC6", "dzungla_mech": "6FD058",
        "dzungla_liana": "45AE45", "dzungla_woda": "35D3CF", "dzungla_woda_jasna": "A6F0F0", "dzungla_piana": "F4FFFC",
        "dzungla_zloto": "FFC433", "dzungla_lisc": "4CC24C", "dzungla_lisc_jasny": "83DB55", "dzungla_kwiat_zolty": "FFD84A",
        "dzungla_kwiat_neon": "FF6FB0", "dz_kwiat_rozowy": "FF6FB0", "dz_kwiat_jarzacy": "FFD84A", "tusz": "8A5A30",
        "akc_turkus": "2FC9BF",
        "kor1": "4CC452", "kor2": "6FD455", "kor3": "99E25E", "pien": "B8743E", "liana": "45AE45",
        "krem": "FFF2D2", "kw_roz": "FF5FA8", "kw_zolty": "FFD23C", "kw_bialy": "FF8A3D", "kw_srodek": "FFF6D8",
        "kw_czerw": "F4524A", "glaz": "F0D7A8", "glaz_jasny": "FFEAC4",
        "p_brzeg": "E8C382", "p_obrys": "C99A5C", "p_pole": "F1D291", "p_turkus": "3ECFC2", "p_lisc": "6ED05A",
        "p_platek": "FF9F45", "p_zloto": "FFC433",
        "g_tlo": "66C850", "g_srodek": "82D65A", "g_kamien": "EBCB8E",
        "s_1": "84D3A6", "s_2": "A8E0C2", "s_3": "C8ECD8", "w_1": "97D9A2", "w_2": "B6E6BC",
    }
    # rośliny mapy (palma) biorą klucze dz_ — te same barwy co reszta areny, tylko pogodniejsze
    for kl, v in R.PALETA.items():
        if kl.startswith("dz_") and kl not in A["paleta"]:
            A["paleta"][kl] = _jasniej(v, 0.14)
    A["grunt"] = {"y": -0.6, "kolor": "g_tlo", "mat": "SmoothPlastic",
                  "laty": [{"r": 50.0, "kolor": "g_srodek", "mat": "SmoothPlastic"}, {"r": 29.0, "kolor": "g_kamien",
                                                                                     "mat": "SmoothPlastic"}],
                  "plamy": {"n": 12, "r": (58, 190), "rozmiar": (8, 20), "kolory": ["g_srodek", "kor2"]}}
    A["plac"] = {"styl": "candy_dzungla", "kolory": ["p_pole", "p_turkus", "p_obrys"]}
    A["obrecz"] = {"rodzina": "cukierki", "r": 23.7, "n": 24, "kolory": ["akc_turkus", "dzungla_zloto"], "podstawa": "dzungla_kamien_jasny",
                   "przerwy": [(262, 278)]}
    A["warstwy"] = [
        _luki("c_kwiaty", [(0, 360)], (26, 66), 11, (1.0, 1.5), min_odstep=5.0, kolory=("kw_roz", "kw_zolty", "kw_bialy", "kw_czerw")),
        _luki("c_lisc", [(200, 252), (288, 340)], (34, 54), 5, (0.55, 0.75), dosun=True, min_odstep=8.0),
        _luki("c_krzak", [(196, 250), (290, 344)], (30, 52), 6, (0.7, 1.0), min_odstep=8.0, dosun=True, jagody="kw_czerw"),
        _luki("kolumna_zlamana", [(214, 248), (292, 326)], (40, 56), 2, (0.9, 1.1), dosun=True, min_odstep=14.0),
        _luki("c_lisc", [(30, 150)], (40, 86), 4, (0.8, 1.0), min_odstep=14.0),
        _luki("c_krzak", [(40, 140)], (38, 84), 4, (0.9, 1.3), min_odstep=12.0, jagody="kw_roz"),
        _luki("c_krzak", [(0, 250), (290, 360)], (60, 92), 14, (1.4, 2.1), "Sciana", dosun=True, min_odstep=9.0),
        _luki("c_drzewo", [(286, 254)], (68, 100), 18, (1.05, 1.4), "Sciana", dosun=True, min_odstep=13.0, liany=True, owoce="kw_roz"),
        _luki("c_lisc", [(196, 252), (288, 344)], (58, 80), 6, (1.3, 1.8), "Sciana", dosun=True, min_odstep=9.0),
        _luki("palma", [(196, 254), (286, 344)], (62, 96), 8, (1.1, 1.4), "Sciana", dosun=True, min_odstep=9.0),
        _luki("c_drzewo", [(0, 360)], (104, 126), 12, (1.3, 1.6), "Sciana", dosun=True, min_odstep=17.0),
    ]
    A["punkty"] = [
        _pkt("posag_dzungli", 0, 30), _pkt("posag_dzungli", 180, 30),
        _pkt("c_lisc", 351, 38, 1.2), _pkt("c_lisc", 10, 40, 1.0), _pkt("c_lisc", 170, 39, 1.1), _pkt("c_lisc", 190, 38, 1.2),
        _pkt("c_kwiaty", 6, 26, 1.4), _pkt("c_kwiaty", 354, 27, 1.3), _pkt("c_kwiaty", 174, 26, 1.3), _pkt("c_kwiaty", 186, 27, 1.4),
        _pkt("c_swiatynia", 270, 96, 1.2, "Swiatynia"),
        _pkt("posag_dzungli", 259, 74, 0.85, "Swiatynia"), _pkt("posag_dzungli", 281, 74, 0.85, "Swiatynia"),
        _pkt("c_wodospad", 316, 92, 1.0, "Wodospad"), _pkt("c_wodospad", 224, 98, 0.75, "Wodospad"),
        _pkt("kolumna_stojaca", 246, 70, 1.1, "Swiatynia"), _pkt("kolumna_stojaca", 294, 70, 1.0, "Swiatynia"),
        _pkt("brama_ruin", 90, 102, 1.25, "Swiatynia"),
        _pkt("c_hibiskus", 253, 64, 1.1, "Kwiaty", platek="kw_roz"), _pkt("c_hibiskus", 287, 64, 1.1, "Kwiaty", platek="kw_czerw"),
        _pkt("c_hibiskus", 240, 56, 0.9, "Kwiaty", platek="kw_bialy"), _pkt("c_hibiskus", 302, 54, 0.9, "Kwiaty", platek="kw_roz"),
        _pkt("c_hibiskus", 358, 33, 0.8, "Kwiaty", platek="kw_czerw"), _pkt("c_hibiskus", 182, 33, 0.8, "Kwiaty", platek="kw_bialy"),
    ]
    A["korony_nad"] = {"n": 7, "r": (68, 98), "y": (42.0, 50.0), "d": (15.0, 21.0)}
    A["sylwety"] = [
        {"rodzina": "sylweta_candy", "r": (136, 162), "krok_kata": 11.0, "k": (1.5, 2.0), "kolor": "s_1"},
        {"rodzina": "sylweta_candy", "r": (168, 196), "krok_kata": 13.0, "k": (1.8, 2.4), "kolor": "s_2"},
        {"rodzina": "pagorki", "r": (204, 222), "n": 18, "d": (72, 108), "kolory": ["w_1", "w_2"]},
        {"rodzina": "wal_kul", "r": 232.0, "n": 26, "d": 108.0, "kolory": ["s_3", "w_2"], "faza": 7.0},
    ]
    A["nastroj"] = {"Density": 0.22, "Offset": 0.16, "Haze": 1.0, "Glare": 0.1, "Color": "E2F5E4", "Decay": "B2E0D0"}
    A["detale"] = [{"typ": "liscie", "n": 16, "r": [26, 60], "y": [6, 26], "kolory": ["FF8FB8", "FFD84A", "F4524A", "FFF6E0"]},
                   {"typ": "ogniki", "n": 8, "r": [30, 80], "y": [1.0, 7.0], "kolor": "FFE27A", "swiatla": 2},
                   {"typ": "pylki", "punkty": "Wodospad", "kolor": "F4FFFC", "tempo": 6}]
    return A


def _jasniej(hex_, k):
    return "%02X%02X%02X" % tuple(int(c + (255 - c) * k) for c in (int(hex_[i:i + 2], 16) for i in (0, 2, 4)))


PLANY = {"las": plan_las, "dzungla": plan_dzungla}
for _k in ARENY:
    P.ARENY[_k] = PLANY[_k]()

# niebo podglądów Blendera: (góra, kolor mgły przy horyzoncie, odległość mgły) — przybliża „nastroj”
NIEBO = {"las": ((0.55, 0.79, 0.99), (0.87, 0.96, 0.93), 620.0),
         "bagno": ((0.56, 0.80, 0.99), (0.87, 0.97, 0.97), 620.0),
         "dzungla": ((0.54, 0.79, 0.98), (0.88, 0.96, 0.90), 620.0)}


# =========================================================================== polecenia
def _zapisz_json(plik, d, **kw):
    with open(plik, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, **kw)
        f.write("\n")


def generuj(tylko):
    wyniki = {}
    for klucz, A in P.ARENY.items():
        if klucz not in ARENY:                      # trzy pozostałe areny: dane bez zmian (do DaneAren.luau)
            with open(os.path.join(WALKI, klucz, "znaczniki.json"), encoding="utf-8") as f:
                wyniki[klucz] = json.load(f)
            continue
        folder = os.path.join(TU, klucz)
        if tylko and klucz not in tylko:
            with open(os.path.join(folder, "znaczniki.json"), encoding="utf-8") as f:
                wyniki[klucz] = json.load(f)
            continue
        b = Candy(klucz, A, kamery.profil_areny(klucz)).buduj()
        os.makedirs(folder, exist_ok=True)
        d = G.do_swiata_json(b)
        d["generator"] = "swiat/areny_jasne/candy.py (makieta Candy Sky, propozycja)"
        _zapisz_json(os.path.join(folder, "czesci.json"), d, separators=(",", ":"))
        z = G.znaczniki(b)
        z["zakres_swiat"] = {kl: [round(f(c[2 + i] for c in d["czesci"]), 1) for i in range(3)]
                             for kl, f in (("min", min), ("max", max))}
        _zapisz_json(os.path.join(folder, "znaczniki.json"), z, indent=1)
        _zapisz_json(os.path.join(folder, "nastroj.json"), {"status": "propozycja", "arena": klucz, "Atmosphere": A["nastroj"],
                                                            "detale": A["detale"]}, indent=1)
        wyniki[klucz] = z
        print("%-8s %4d części (budżet %d) · pominięte %s" % (klucz, len(b.s.czesci), P.BUDZET, b.stat["pominiete"] or "—"))
    os.makedirs(os.path.join(TU, "zrodla"), exist_ok=True)
    with open(os.path.join(TU, "zrodla", "DaneAren.luau"), "w", encoding="utf-8", newline="\n") as f:
        f.write(G.dane_luau(wyniki))


def sprawdz(tylko):
    import sprawdz as S
    S.TU = TU
    zestawy = {}
    zle = 0
    for klucz in tylko or ARENY:
        prof = kamery.profil_areny(klucz)
        plik, przec = kamery.plik_profilu(klucz)
        if plik not in zestawy:
            zestawy[plik] = S.kamery_skrajne(kamery.aktorzy_do_profilu(przec))
        bledy, uwagi, w = S.sprawdz(klucz, prof, zestawy[plik])
        _zapisz_json(os.path.join(TU, klucz, "kontrola.json"), {"bledy": bledy, "uwagi": uwagi, "wyniki": w}, indent=1)
        print("%-8s części %d · naruszeń %d · horyzont ≥ %.1f° (%d kamer) · tło L* %s"
              % (klucz, w["czesci"], w["wolna_przestrzen"]["naruszen"], w["horyzont"]["najnizsze_domkniecie_st"],
                 w["horyzont"]["kamer"], "/".join("%.0f" % t["L_srednie"] for t in w["tlo"])))
        for x in bledy:
            print("   BŁĄD:", x)
        for x in uwagi:
            print("   UWAGA:", x)
        zle += len(bledy)
    print("WYNIK:", "OK" if not zle else "%d błędów" % zle)


def podglad(tylko, kadry):
    import podglad as V
    oryg = V.json_z_aktorami

    def z_mojego(klucz, g):
        stare, V.TU = V.TU, TU
        try:
            return oryg(klucz, g)
        finally:
            V.TU = stare

    V.json_z_aktorami = z_mojego
    V.NIEBO.update(NIEBO)
    V.NISKI_PRIORYTET = True
    for klucz in tylko or ARENY:
        wyj = os.path.join(TU, klucz, "podglad")
        os.makedirs(wyj, exist_ok=True)
        V.blender(klucz, kadry, 960, wyj, 16)


def plansza():
    from PIL import Image, ImageDraw, ImageFont
    w, h, gl, pod = 960, 540, 66, 42
    kadry = (("szeroki_przod", "plan ogólny walki"), ("pocztowka", "pocztówka"))
    nazwy = {"las": "LAS", "bagno": "BAGNO", "dzungla": "DŻUNGLA"}
    try:
        f1 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 40)
        f2 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 28)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    im = Image.new("RGB", (2 * w + 30, len(ARENY) * (gl + 2 * (h + pod)) + 10), (250, 246, 236))
    d = ImageDraw.Draw(im)
    y = 0
    for k in ARENY:
        d.text((12, y + 14), nazwy[k], fill=(60, 40, 20), font=f1)
        d.text((260, y + 24), "po lewej TERAZ, po prawej NOWA (makieta)", fill=(120, 90, 60), font=f2)
        y += gl
        for kadr, opis in kadry:
            for j, (folder, etykieta) in enumerate(((os.path.join(TU, "podglad", "teraz", k), "TERAZ"),
                                                    (os.path.join(TU, k, "podglad"), "NOWA"))):
                x = 10 + j * (w + 10)
                d.text((x, y + 6), "%s · %s" % (etykieta, opis), fill=(40, 30, 20), font=f2)
                im.paste(Image.open(os.path.join(folder, kadr + ".jpg")).convert("RGB").resize((w, h)), (x, y + pod))
            y += h + pod
    plik = os.path.join(TU, "podglad", "porownanie_v1.jpg")
    im.save(plik, quality=88)
    print(plik, im.size)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    arg = sys.argv[1:]
    polecenie = arg[0] if arg and arg[0] in ("sprawdz", "podglad", "plansza") else "generuj"
    tylko = [a for a in arg if a in ARENY]
    if polecenie == "generuj":
        generuj(tylko)
    elif polecenie == "sprawdz":
        sprawdz(tylko)
    elif polecenie == "podglad":
        podglad(tylko, ["szeroki_przod", "pocztowka"])
    else:
        plansza()


if __name__ == "__main__":
    main()
