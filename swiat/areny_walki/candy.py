#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bryły i budowa aren Las i Dżungla w stylu Candy Sky (Paweł 25.12.2026, D-352): kule i walce zamiast klocków,
ozdobne posadzki, jasny horyzont. Plany: plan_candy.py. Uruchamia je generuj.py (sam wybiera klasę Candy)."""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)

import generuj as G  # noqa: E402
import plan as P  # noqa: E402
import rekwizyty as R  # noqa: E402

ARENY = ("las", "dzungla")     # Bagno ma swój styl Candy Sky w plan.py i rekwizyty.py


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
