#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MAKIETA miasteczka w stylu jasnej sali wyboru klasy — podgląd, PROPOZYCJA (Paweł 8.12.2026: „makietę takiego naszego
miasteczka w tym stylu, na wzór tej sali… zrezygnować z tekstur wygenerowanych w Higgsfieldzie… równe modele, kreskami,
kolorami, konturami”).
    python -B swiat/miasteczko_jasne/generuj.py            # → czesci.json + ujecia.json
    python tools/studio_buduj.py swiat/miasteczko_jasne/czesci.json

Styl wzięty 1:1 z swiat/wybor_klasy_jasna/generuj.py (paleta, cienki brązowy kontur z podkładek, kreski detalu
w ciemniejszym odcieniu materiału, gładkie kolory bez tekstur): kremowy tynk, miodowe belki, cokoły z niebieskiego
kamienia, szary kamień bram i murów, jasne płyty bruku, kolorowe dachy, chorągwie z łapką, złote ranty.

Układ: ten sam co w grze — położenia i obroty budynków czytane (tylko do odczytu) z swiat/miasteczko_bazar/uklad.json:
środek = start gracza, północ = −Z, uliczka wzdłuż X, Brama Leśna na wschodzie. Budynki to same bryły zewnętrzne
(bez wnętrz, NPC, punktów E i niewidzialnych ścian) — makieta do oceny stylu, nie mapa do gry.

To OSOBNY kontener Workspace/MiasteczkoJasnePodglad, wysoko i daleko od map (PRZESUNIECIE). Miasteczka w grze
(Workspace/MiasteczkoBazar, generator swiat/miasteczko_bazar — pliki Karola) ten plik nie zmienia; gra makiety nie używa.
"""
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from swiat.biblioteka.scena import Scena  # noqa: E402
from swiat.wybor_klasy_jasna import generuj as sala  # noqa: E402  (paleta i rekwizyty jasnej sali — bez zmian w niej)

KONTENER = "Workspace/MiasteczkoJasnePodglad"
PRZESUNIECIE = (0.0, 400.0, 4800.0)
K = 0.18                                     # kontur: grubszy niż w sali (0,12), bo miasto ogląda się z daleka
COKOL = 2.2
SLOJE = True                                 # jaśniejsza kreska słoja na długich belkach (wyłączana dla domów tła)

with open(os.path.join(REPO, "swiat", "miasteczko_bazar", "uklad.json"), encoding="utf-8") as _f:
    U = json.load(_f)
B = {b["id"]: b for b in U["budynki"]}

PALETA = dict(sala.PALETA)
PALETA.update({
    "trawa": "8FD65C", "trawa2": "7FCB52", "trawa3": "A4E06C", "piasek": "F0D8A0", "piasek2": "E4C888",
    "lisc_j": "6FCB4E", "lisc_c": "4FB046", "lisc_s": "8ADB5A", "pien": "A8672E",
    "roz": "F27FAE", "fiolet": "8E6BD8", "blekit": "4F9BE8", "granat_dach": "5677B8", "mieta": "BFE8C8",
    "tynk_roz": "F6D2C2", "tynk_mieta": "D8ECC8", "tynk_blekit": "D2E4F2", "siano": "F2CC4A",
    "jodla": "3F9A4E", "jodla2": "56AE58", "portal": "8DE6F6", "portal2": "C8F6FF", "loch": "6A4A9A", "woda": "74C6F6",
})


def ciem(k, f=0.8):
    """Ciemniejszy odcień koloru (klucz palety albo RRGGBB) — kreska detalu „w odcieniu materiału”."""
    h = PALETA.get(k, k)
    return "%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * f) for i in (0, 2, 4))


# ------------------------------------------------------------------------------------------- elementy na licu ściany
# Układ lica: x wzdłuż ściany, y w górę, lico z = 0, +z na zewnątrz (ku patrzącemu).
def lica(szer, gl):
    return (("front", (0, 0, gl / 2.0), 0, szer), ("prawa", (szer / 2.0, 0, 0), 90, gl),
            ("tyl", (0, 0, -gl / 2.0), 180, szer), ("lewa", (-szer / 2.0, 0, 0), -90, gl))


def belka_f(s, nazwa, x, y, sx, sy, kolor="drewno", wyst=0.3):
    pos, size = (x, y, wyst / 2.0), (sx, sy, wyst)
    s.podkladka(nazwa + " kontur", pos, size, "tusz", zapas=K, cofnij=0.08)
    s.blok(nazwa, pos, size, kolor)
    if SLOJE and kolor == "drewno" and sx > 4.0 and sy >= 0.5:
        with s.cechy(kolizja=False, cien=False):
            s.blok(nazwa + " słój", (x, y + sy * 0.2, wyst + 0.01), (sx - 0.7, 0.07, 0.06), "drewno_jasne")


def ukos_f(s, nazwa, p1, p2, g=0.5, wyst=0.26, kolor="drewno"):
    z = wyst / 2.0
    s.belka(nazwa + " kontur", (p1[0], p1[1], z - 0.08), (p2[0], p2[1], z - 0.08), g + 2 * K, "tusz", "SmoothPlastic", szer=wyst)
    s.belka(nazwa, (p1[0], p1[1], z), (p2[0], p2[1], z), g, kolor, "SmoothPlastic", szer=wyst)


def szkielet(s, L, y0, h, slupy=(), zastrzaly=True):
    """Mur pruski na jednym licu: belka dolna i górna, słupy narożne i pośrednie, krótkie zastrzały pod górną belką."""
    belka_f(s, "Belka dolna", 0, y0 + 0.32, L + 0.3, 0.64)
    belka_f(s, "Belka górna", 0, y0 + h - 0.3, L + 0.3, 0.6)
    xs = [-L / 2.0 + 0.35] + list(slupy) + [L / 2.0 - 0.35]
    for x in xs:
        belka_f(s, "Słup", x, y0 + h / 2.0, 0.66, h - 1.2)
    if zastrzaly:
        for i, x in enumerate(xs):
            for d in (-1, 1):
                if (i == 0 and d < 0) or (i == len(xs) - 1 and d > 0):
                    continue
                ukos_f(s, "Zastrzał", (x + d * 0.3, y0 + h - 2.3), (x + d * 1.9, y0 + h - 0.62), 0.42)


def kamienie_f(s, rnd, L, y0, y1, kolory=("kamien", "kamien", "kamien2", "kamien3"), fuga="fuga", rzad=1.1):
    s.blok("Spoina", (0, (y0 + y1) / 2.0, 0.15), (L + 0.3, y1 - y0, 0.3), fuga)
    sala.kamienie(s, rnd, -L / 2.0, L / 2.0, y0, y1, rzad=rzad, z=0.12, kolory=kolory)


def okienko(s, x, y, w=3.0, h=3.2, okiennice=None, skrzynka=False, kwiaty=("czerwien", "zolty", "roz")):
    rama = 0.36
    with s.cechy(kolizja=False):
        pos, size = (x, y, 0.2), (w + 2 * rama, h + 2 * rama, 0.4)
        s.podkladka("Okno kontur", pos, size, "tusz", zapas=K, cofnij=0.08)
        s.blok("Okno rama", pos, size, "rama_okna")
        s.blok("Okno szyba", (x, y, 0.27), (w, h, 0.4), "niebo")
        s.blok("Okno szyba dół", (x, y - h * 0.27, 0.28), (w, h * 0.46, 0.4), "niebo2")
        s.blok("Okno szczeblina", (x, y, 0.3), (0.2, h, 0.4), "biel")
        s.blok("Okno szczeblina", (x, y + h * 0.12, 0.3), (w, 0.2, 0.4), "biel")
        yp = y - h / 2.0 - rama - 0.14
        s.podkladka("Parapet kontur", (x, yp, 0.45), (w + 2 * rama + 0.5, 0.3, 0.9), "tusz", zapas=0.1, cofnij=0.06)
        s.blok("Parapet", (x, yp, 0.45), (w + 2 * rama + 0.5, 0.3, 0.9), "rama_okna")
        if okiennice:
            ow = w * 0.42
            for d in (-1, 1):
                ox = x + d * (w / 2.0 + rama + ow / 2.0 + 0.08)
                s.podkladka("Okiennica kontur", (ox, y, 0.11), (ow, h + 0.3, 0.22), "tusz", zapas=0.12, cofnij=0.06)
                s.blok("Okiennica", (ox, y, 0.11), (ow, h + 0.3, 0.22), okiennice)
                for dy in (-0.25, 0.25):
                    s.blok("Okiennica kreska", (ox, y + dy * h, 0.23), (ow - 0.2, 0.08, 0.06), ciem(okiennice))
        if skrzynka:
            ys = yp - 0.5
            s.blok("Skrzynka", (x, ys, 0.75), (w + 0.5, 0.62, 0.8), "drewno_ciemne")
            s.blok("Skrzynka kreska", (x, ys + 0.1, 1.16), (w + 0.3, 0.07, 0.06), ciem("drewno_ciemne", 0.75))
            n = 5
            for i in range(n):
                kx = x - w / 2.0 + 0.2 + i * (w - 0.4) / (n - 1)
                s.kula("Krzak", (kx, ys + 0.5, 0.75), 0.8, "lisc_j" if i % 2 else "lisc_c")
                s.kula("Kwiat", (kx + 0.1, ys + 0.85, 0.9), 0.48, kwiaty[i % len(kwiaty)])


def drzwi(s, x, dol=0.0, pr=1.7, y_sp=4.3, gr=0.85, kolor="deski", kamien=("rama_okna", "rama_okna2"), n=7):
    """Łukowe drzwi w kamiennej oprawie: lico z = 0, próg na wysokości `dol`."""
    sala.luk_kamienny(s, "Oprawa drzwi", x, y_sp, pr, gr, 0.3, dol, n=n, kolor=kamien[0], spoina=kamien[1])
    s.blok("Drzwi", (x, (dol + y_sp) / 2.0, 0.36), (2 * pr, y_sp - dol, 0.6), kolor)
    s.walec("Drzwi łuk", (x, y_sp, 0.36), pr, 0.6, kolor, os="z")
    with s.cechy(kolizja=False, cien=False):
        for i in range(1, 4):
            dx = -pr + i * pr / 2.0
            s.blok("Drzwi deska", (x + dx, (dol + y_sp) / 2.0 + (0.25 if i == 2 else 0.0), 0.68), (0.09, y_sp - dol + (0.5 if i == 2 else 0.0), 0.06),
                   ciem(kolor, 0.78))
        for yy in (dol + 1.0, y_sp - 0.3):
            s.blok("Drzwi okucie", (x, yy, 0.69), (2 * pr - 0.2, 0.3, 0.08), "obrecz")
        s.kula("Klamka", (x + pr * 0.55, dol + (y_sp - dol) * 0.5, 0.75), 0.42, "zloto")
    s.podkladka("Próg kontur", (x, dol + 0.2, 0.9), (2 * (pr + gr) + 0.8, 0.4, 1.8), "tusz", zapas=0.1, cofnij=0.05, os="y")
    s.blok("Próg", (x, dol + 0.2, 0.9), (2 * (pr + gr) + 0.8, 0.4, 1.8), "komin3")


def szyld(s, x, y, ikona, kolor="drewno_jasne"):
    """Szyld na wysięgniku, prostopadle do ściany (widać go wzdłuż uliczki): (x, y) = mocowanie na licu."""
    with s.grupa("Szyld"), s.cechy(kolizja=False):
        s.blok("Wysięgnik", (x, y, 1.6), (0.2, 0.2, 3.2), "zelazo")
        for dz in (0.9, 2.5):
            s.blok("Łańcuch", (x, y - 0.35, dz), (0.1, 0.6, 0.1), "zelazo")
        c = (x, y - 1.95, 1.7)
        s.podkladka("Deska kontur", c, (0.3, 2.6, 3.2), "tusz", zapas=K, cofnij=0.0, os="x")
        s.blok("Deska", c, (0.36, 2.6, 3.2), kolor)
        for d in (-1, 1):
            xx = x + d * 0.2
            if ikona == "kufel":
                s.blok("Ikona", (xx, c[1] - 0.15, c[2] - 0.15), (0.1, 1.3, 1.1), "zolty")
                s.blok("Ikona", (xx, c[1] + 0.62, c[2] - 0.15), (0.12, 0.36, 1.3), "biel")
                s.blok("Ikona", (xx, c[1] - 0.15, c[2] + 0.65), (0.1, 0.7, 0.26), "zolty")
            elif ikona == "kowadlo":
                s.blok("Ikona", (xx, c[1] + 0.35, c[2]), (0.1, 0.5, 2.0), "obrecz")
                s.blok("Ikona", (xx, c[1] - 0.1, c[2]), (0.1, 0.5, 0.8), "obrecz")
                s.blok("Ikona", (xx, c[1] - 0.52, c[2]), (0.1, 0.4, 1.4), "obrecz")
            elif ikona == "eliksir":
                s.walec("Ikona", (xx, c[1] - 0.3, c[2]), 0.72, 0.1, "turkus", os="x")
                s.blok("Ikona", (xx, c[1] + 0.5, c[2]), (0.1, 0.6, 0.42), "turkus")
                s.blok("Ikona", (xx, c[1] + 0.9, c[2]), (0.12, 0.26, 0.6), "drewno_ciemne")
            else:                                                     # łapa
                s.walec("Ikona", (xx, c[1] - 0.3, c[2]), 0.6, 0.1, "zloto", os="x")
                for dy, dz in ((0.4, -0.7), (0.78, -0.25), (0.78, 0.25), (0.4, 0.7)):
                    s.walec("Ikona", (xx, c[1] + dy, c[2] + dz), 0.26, 0.1, "zloto", os="x")


def dach(s, nazwa, dl, pol, y, wznios, kolor, okap=1.6, grub=0.8, tynk="tynk", dl_scian=None, gont=False, prosty=False):
    """Dach dwuspadowy z kalenicą wzdłuż X: połacie z konturem, kreski gontu w odcieniu dachu, drewniane wiatrownice
    na szczytach, szczyty z belkami. gont = dodatkowo krótkie kreski dachówek na mijankę; prosty = wersja dla domów tła."""
    s.dach_dwuspadowy(nazwa, (0, y, 0), dl, pol, wznios, grub, kolor, "SmoothPlastic", okap=okap, kalenica=ciem(kolor, 0.86),
                      obrys="tusz")
    kat, dlug = math.degrees(math.atan2(wznios, pol)), math.hypot(pol, wznios) + okap
    n = max(2, int(dlug // (3.2 if prosty else 2.3)))
    krok = dlug / (n + 1.0)
    with s.cechy(kolizja=False, cien=False):
        for znak in (1, -1):
            with s.uklad(pos=(0, y + wznios / 2.0 + grub * 0.35, znak * (pol / 2.0 + okap * 0.32)), obrot=(znak * kat, 0, 0)):
                for i in range(1, n + 1):
                    s.blok(nazwa + " kreska", (0, grub / 2.0 + 0.02, -dlug / 2.0 + i * krok), (dl - 0.4, 0.06, 0.13), ciem(kolor, 0.8))
                if gont:
                    for j in range(n + 1):
                        x = -dl / 2.0 + 1.4 + (1.5 if j % 2 else 0.0)
                        while x < dl / 2.0 - 0.8:
                            s.blok(nazwa + " gont", (x, grub / 2.0 + 0.02, -dlug / 2.0 + (j + 0.5) * krok), (0.11, 0.06, krok - 0.13),
                                   ciem(kolor, 0.8))
                            x += 3.0
                for d in (-1, 1):
                    if not prosty:
                        s.blok(nazwa + " wiatrownica kontur", (d * (dl / 2.0 + 0.04), 0, 0), (0.24, grub + 0.3 + 2 * K, dlug + 2 * K), "tusz")
                    s.blok(nazwa + " wiatrownica", (d * (dl / 2.0 + 0.14), 0, 0), (0.3, grub + 0.3, dlug), "drewno2")
        if not prosty:
            for d in (-1, 1):
                s.kula(nazwa + " gałka", (d * (dl / 2.0 + 0.2), y + wznios + grub + 0.45, 0), 0.9, "zloto")
    ds = (dl_scian or dl - 1.4) / 2.0
    for d in (-1, 1):
        s.szczyt(nazwa + " szczyt", (d * (ds - 0.3), y, 0), pol - 0.1, wznios * (pol - 0.1) / pol, 0.6, tynk)
        with s.uklad(pos=(d * ds, y, 0), obrot=(0, d * 90, 0)), s.cechy(kolizja=False):
            if not prosty:
                belka_f(s, "Szczyt słup", 0, wznios * 0.42, 0.6, wznios * 0.84)
                belka_f(s, "Szczyt jętka", 0, wznios * 0.36, pol * 1.16, 0.5)
            belka_f(s, "Szczyt podwalina", 0, 0.28, 2 * pol - 0.2, 0.56)


def komin(s, x, z, y0, h, a=2.2):
    with s.grupa("Komin"):
        s.blok("Komin", (x, y0 + h / 2.0, z), (a, h, a), "komin")
        s.podkladka("Komin czapa kontur", (x, y0 + h + 0.2, z), (a + 0.7, 0.4, a + 0.7), "tusz", zapas=0.1, cofnij=0.08, os="y")
        s.blok("Komin czapa", (x, y0 + h + 0.2, z), (a + 0.7, 0.4, a + 0.7), "komin3")
        with s.cechy(kolizja=False, cien=False):
            for i in range(1, int(h // 1.3) + 1):
                s.blok("Komin spoina", (x, y0 + h - i * 1.3, z), (a + 0.06, 0.1, a + 0.06), "komin_kontur")


def dom(s, rnd, nazwa, szer, gl, parter=8.0, pietro=7.0, wznios=8.0, dach_k="czerwien", tynk="tynk", wykusz=0.9,
        okiennice="turkus", drzwi_x=0.0, okna_p=(), okna_g=(), slupy=(), kalenica_x=True, z_kominem=True, skrzynki=True,
        gont=False, lukarny=(), laty=()):
    """Dom z muru pruskiego: kamienny cokół, kremowy parter, wysunięte piętro, kolorowy dach. Środek obrysu (0, 0, 0),
    front +Z. okna_p / okna_g = położenia x okien na froncie parteru / piętra."""
    with s.grupa(nazwa):
        s.blok("Parter", (0, parter / 2.0, 0), (szer, parter, gl), tynk)
        for lico, pos, ry, L in lica(szer, gl):
            with s.uklad(pos=pos, obrot=(0, ry, 0)):
                if lico == "tyl":
                    s.blok("Cokół tył", (0, COKOL / 2.0, 0.15), (L + 0.3, COKOL, 0.3), "kamien2")
                else:
                    kamienie_f(s, rnd, L, 0.0, COKOL)
                belka_f(s, "Gzyms cokołu", 0, COKOL + 0.14, L + 0.7, 0.3, "kamien3", wyst=0.5)
                for d in (-1, 1):
                    belka_f(s, "Słup parteru", d * (L / 2.0 - 0.36), (COKOL + parter) / 2.0 + 0.15, 0.7, parter - COKOL - 0.3)
                if lico == "front":
                    if drzwi_x is not None:
                        drzwi(s, drzwi_x, dol=0.0, y_sp=min(4.4, parter - 3.0))
                    for x in okna_p:
                        okienko(s, x, COKOL + (parter - COKOL) * 0.52, w=3.4, h=min(3.4, parter - COKOL - 2.2), skrzynka=skrzynki)
                    laty_kamienia(s, rnd, laty)
                elif lico != "tyl":
                    okienko(s, 0, COKOL + (parter - COKOL) * 0.52, w=2.6, h=min(3.0, parter - COKOL - 2.4))
                    if L >= 11.0:
                        laty_kamienia(s, rnd, ((-L / 2.0 + 1.4, COKOL + 0.9), (L / 2.0 - 3.6, parter - 2.1)))
        if pietro > 0:
            sz2, gl2 = szer + 2 * wykusz, gl + 2 * wykusz
            s.blok("Podcień kontur", (0, parter - 0.05, 0), (sz2 + 2 * K, 0.14, gl2 + 2 * K), "tusz")
            if wykusz > 0.3:
                with s.cechy(kolizja=False):
                    npeg = max(3, int(sz2 // 2.4))
                    for i in range(npeg):
                        s.blok("Głowica belki", (-sz2 / 2.0 + 1.0 + i * (sz2 - 2.0) / (npeg - 1), parter - 0.36, gl / 2.0 + wykusz / 2.0 + 0.14),
                               (0.46, 0.46, wykusz + 0.3), "drewno_ciemne")
            s.blok("Piętro", (0, parter + pietro / 2.0, 0), (sz2, pietro, gl2), tynk)
            for lico, pos, ry, L in lica(sz2, gl2):
                with s.uklad(pos=(pos[0], parter, pos[2]), obrot=(0, ry, 0)):
                    szkielet(s, L, 0.0, pietro, slupy=slupy if lico in ("front", "tyl") else (), zastrzaly=lico != "tyl")
                    if lico == "front":
                        for x in okna_g:
                            okienko(s, x, pietro * 0.5, w=2.8, h=min(3.2, pietro - 3.0), okiennice=okiennice)
                    elif lico != "tyl":
                        okienko(s, 0, pietro * 0.5, w=2.6, h=min(3.0, pietro - 3.0), okiennice=okiennice)
        else:
            sz2, gl2 = szer, gl
        yd = parter + max(pietro, 0.0)
        if kalenica_x:
            dach(s, "Dach", sz2 + 1.6, gl2 / 2.0, yd, wznios, dach_k, tynk=tynk, dl_scian=sz2, gont=gont)
            for x in lukarny:
                lukarna(s, x, yd, gl2 / 2.0, wznios, dach_k, tynk)
        else:
            with s.uklad(obrot=(0, 90, 0)):
                dach(s, "Dach", gl2 + 1.6, sz2 / 2.0, yd, wznios, dach_k, tynk=tynk, dl_scian=gl2)
        if z_kominem:
            komin(s, szer * 0.28, -gl * 0.18, yd + wznios * 0.35, wznios * 0.65 + 2.6)
    return yd


# ------------------------------------------------------------------------------------------------------- rekwizyty
def drzewo(s, x, z, k=1.0, wariant=0):
    with s.grupa("Zielen"):
        s.walec("Pień", (x, 2.2 * k, z), 0.75 * k, 4.4 * k, "pien", os="y")
        with s.cechy(kolizja=False):
            a, b = (("lisc_j", "lisc_c"), ("lisc_c", "lisc_s"), ("lisc_s", "lisc_j"))[wariant % 3]
            s.kula("korona", (x, 7.4 * k, z), 7.0 * k, a)
            s.kula("korona", (x - 2.2 * k, 6.0 * k, z + 1.2 * k), 4.6 * k, b)
            s.kula("korona", (x + 2.3 * k, 6.4 * k, z - 0.8 * k), 4.9 * k, b)
            s.kula("korona", (x + 0.4 * k, 9.8 * k, z + 0.5 * k), 4.2 * k, a)


def krzak(s, x, z, k=1.0, kwiat=None):
    with s.grupa("Zielen"), s.cechy(kolizja=False):
        s.kula("Krzak", (x, 0.9 * k, z), 2.6 * k, "lisc_c")
        s.kula("Krzak", (x + 1.2 * k, 0.7 * k, z + 0.4 * k), 1.9 * k, "lisc_j")
        if kwiat:
            for dx, dy, dz in ((0.2, 2.0, 0.5), (-0.7, 1.6, 0.8), (1.3, 1.5, 0.9), (0.6, 1.9, -0.4)):
                s.kula("Kwiat", (x + dx * k, dy * k, z + dz * k), 0.55 * k, kwiat)


def chmura3d(s, x, y, z, k=1.0):
    with s.grupa("Chmury"), s.cechy(kolizja=False, cien=False):
        for dx, dy, dz, r in ((-6, 0, 0, 9), (0, 2.5, 1, 12), (7, 0.5, -1, 9.5), (1, -1.5, 2, 9), (13, -1, 0, 6.5), (-12, -1.2, 1, 6)):
            s.kula("Chmura", (x + dx * k, y + dy * k, z + dz * k), r * k, "chmura")


def latarnia_uliczna(s, x, z, ku_pd=True):
    with s.grupa("Latarnie"), s.uklad(pos=(x, 0, z), obrot=(0, 0 if ku_pd else 180, 0)):
        s.walec("Latarnia cokół", (0, 0.5, 0), 0.75, 1.0, "komin", os="y")
        s.walec("Latarnia cokół kreska", (0, 1.02, 0), 0.8, 0.1, "komin_kontur", os="y")
        s.walec("Latarnia słup", (0, 5.0, 0), 0.3, 8.0, "drewno_ciemne", os="y")
        s.kula("Latarnia gałka", (0, 9.2, 0), 0.8, "zloto")
        sala.latarnia(s, "Latarnia", 0, 8.4, 0.2, wysieg=1.7)
        with s.cechy(kolizja=False):
            s.blok("Latarnia ramię kosza", (0, 6.9, -0.75), (0.14, 0.14, 1.5), "zelazo")
            s.blok("Latarnia łańcuch kosza", (0, 6.55, -1.4), (0.08, 0.7, 0.08), "zelazo")
            s.walec("Kosz kwiatów", (0, 5.95, -1.4), 0.62, 0.5, "drewno_ciemne", os="y")
            s.kula("Krzak", (0, 6.4, -1.4), 1.3, "lisc_c")
            s.kula("Kwiat", (0.35, 6.9, -1.55), 0.5, "roz")
            s.kula("Kwiat", (-0.35, 6.8, -1.2), 0.5, "zolty")


def stragan(s, kolor, towar):
    """Stragan z pasiastą markizą: środek lady (0, 0, 0), front +Z."""
    s.blok("Lada", (0, 1.25, 0), (6.4, 2.5, 2.6), "lada")
    s.podkladka("Blat kontur", (0, 2.62, 0), (7.0, 0.3, 3.1), "tusz", zapas=0.1, cofnij=0.06, os="y")
    s.blok("Blat", (0, 2.62, 0), (7.0, 0.3, 3.1), "drewno2")
    with s.cechy(kolizja=False, cien=False):
        for i in range(1, 6):
            s.blok("Lada deska", (-3.2 + i * 6.4 / 6.0, 1.25, 1.31), (0.09, 2.3, 0.06), "kreska_lada")
    for dx in (-3.1, 3.1):
        for dz, h in ((-1.2, 7.6), (1.2, 6.4)):
            s.blok("Słupek", (dx, h / 2.0, dz), (0.36, h, 0.36), "drewno")
    with s.cechy(kolizja=False), s.uklad(pos=(0, 7.2, 0.3), obrot=(20, 0, 0)):
        s.blok("markiza kontur", (0, -0.12, 0), (8.2, 0.14, 4.8), "tusz")
        n = 8
        for i in range(n):
            s.blok("markiza", (-3.5 + i * 1.0, 0, 0), (1.0, 0.2, 4.5), kolor if i % 2 == 0 else "biel")
        for i in range(n):
            s.walec("markiza falbana", (-3.5 + i * 1.0, -0.1, 2.25), 0.5, 0.18, kolor if i % 2 == 0 else "biel", os="y")
    with s.cechy(kolizja=False):
        for i in range(5):
            x = -2.4 + i * 1.2
            if towar == "jablka":
                s.kula("Towar", (x, 3.15, 0.2), 0.8, "jablko" if i % 2 == 0 else "lisc_j")
            elif towar == "chleby":
                s.walec("Towar", (x, 3.05, 0.2), 0.42, 1.5, "drewno2" if i % 2 else "skrzynia", os="z")
            else:
                s.blok("Towar", (x, 3.2, 0.2), (0.85, 0.85, 0.85), ("czerwien", "zolty", "turkus", "roz", "blekit")[i], rot=(0, 20 * i, 0))


def mur(s, rnd, a, b, wys):
    """Mur z jasnego kamienia między punktami (x, z) a i b: czapa z konturem, blanki, kreski spoin."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    with s.grupa("Mury"), s.uklad(pos=((a[0] + b[0]) / 2.0, 0, (a[1] + b[1]) / 2.0), obrot=(0, math.degrees(math.atan2(-dz, dx)), 0)):
        s.blok("Mur", (0, wys / 2.0, 0), (L, wys, 2.2), "komin")
        s.blok("Mur cokół", (0, 0.62, 0), (L + 0.1, 1.2, 2.6), "komin2")
        s.blok("Mur czapa kontur", (0, wys - 0.02, 0), (L + 0.5, 0.14, 3.1), "tusz")
        s.blok("Mur czapa", (0, wys + 0.3, 0), (L + 0.3, 0.6, 2.8), "komin3")
        n = max(2, int(L // 3.2))
        for i in range(n):
            if i % 2 == 0:
                s.blok("Mur blank", (-L / 2.0 + (i + 0.5) * L / n, wys + 1.2, 0), (L / n, 1.2, 2.2), "komin2")
        with s.cechy(kolizja=False, cien=False):
            for d in (-1, 1):
                for j, yy in enumerate((wys * 0.36, wys * 0.68)):
                    s.blok("Mur spoina", (0, yy, d * 1.11), (L - 0.3, 0.1, 0.06), "komin_kontur")
                    m = max(1, int(L // 5.0))
                    for i in range(m):
                        s.blok("Mur spoina", (-L / 2.0 + (i + 0.5 + 0.25 * (1 if j else -1)) * L / m, yy + wys * 0.16, d * 1.11), (0.1, wys * 0.3, 0.06),
                               "komin_kontur")
        if L > 12.0:
            for d in (-1, 1):
                with s.uklad(pos=(d * L * 0.27, 0, d * 1.1), obrot=(0, 0 if d > 0 else 180, 0)):
                    bluszcz(s, rnd, 0, 0.6, wys * 0.85)


def girlanda(s, a, b, n=9):
    kol = ("czerwien", "zolty", "turkus", "roz", "blekit", "pomarancz")
    ry = math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0]))
    pts = []
    for i in range(n + 2):
        t = i / (n + 1.0)
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 2.2 * math.sin(math.pi * t), a[2] + (b[2] - a[2]) * t))
    with s.grupa("Girlandy"), s.cechy(kolizja=False, cien=False):
        for i in range(len(pts) - 1):
            s.belka("lina", pts[i], pts[i + 1], 0.1, "drewno_ciemne", "SmoothPlastic")
        for i in range(1, n + 1):
            with s.uklad(pos=pts[i], obrot=(0, ry, 0)):
                sala.stara.trojkat(s, "Proporczyk", (0, 0), 0.62, -1.5, 0, 0.1, kol[i % len(kol)])
                sala.stara.trojkat(s, "Proporczyk", (0, 0), -0.62, -1.5, 0, 0.1, kol[i % len(kol)])


def choragiew_na_licu(s, x, y, kolor, lamowka="zloto_lam", szer=2.6, dl=4.6):
    with s.uklad(pos=(x, y, 0.75)):
        s.blok("Chorągiew uchwyt", (0, 0, -0.4), (0.2, 0.2, 0.8), "zelazo")
        sala.choragiew(s, "Chorągiew", kolor, lamowka, szer=szer, dl=dl)


# ---------------------------------------------------------------------------------------------------- budynki główne
def karczma(s, rnd):
    y = dom(s, rnd, "Dom", 26.0, 17.0, parter=8.6, pietro=7.6, wznios=9.0, dach_k="czerwien", okna_p=(-8.2, 8.2),
            okna_g=(-8.6, 0.0, 8.6), slupy=(-4.4, 4.4), okiennice="turkus", gont=True, lukarny=(-8.6, 0.0, 8.6),
            laty=((-6.0, 2.9), (2.9, 3.0)))
    with s.uklad(pos=(0, 0, 8.5)):
        szyld(s, 5.2, 7.6, "kufel")
        with s.uklad(pos=(0, 8.6, 0.9)):
            choragiew_na_licu(s, -4.4, 6.9, "czerwien")
            choragiew_na_licu(s, 4.4, 6.9, "czerwien")
        sala.latarnia(s, "Latarnia karczmy", -3.6, 6.6, 0.3, wysieg=1.4)
    sala.beczka(s, "Beczka z jabłkami", (-11.2, 0, 11.0), r=1.6, h=3.4, jablka=True)
    sala.beczka(s, "Beczka", (-8.0, 0, 11.6), r=1.3, h=2.9)
    sala.skrzynia(s, "Skrzynia", (11.0, 0, 11.2), a=3.0, ry=12)
    sala.skrzynia(s, "Skrzynia mała", (11.2, 3.0, 11.0), a=2.2, ry=-14)
    with s.grupa("Lawka"):
        s.blok("Ławka", (5.6, 1.5, 10.6), (6.0, 0.4, 1.6), "drewno2")
        s.blok("Ławka kreska", (5.6, 1.28, 10.6), (6.06, 0.08, 1.66), "kreska_drewno")
        for dx in (-2.4, 2.4):
            s.blok("Ławka noga", (5.6 + dx, 0.65, 10.6), (0.4, 1.3, 1.3), "drewno")
    with s.grupa("Stol"):
        s.walec("Stół stopa", (5.6, 0.15, 13.0), 1.0, 0.3, "drewno", os="y")
        s.walec("Stół noga", (5.6, 1.2, 13.0), 0.36, 2.0, "drewno", os="y")
        s.walec("Stół kontur", (5.6, 2.16, 13.0), 1.6 + K, 0.1, "tusz", os="y")
        s.walec("Stół blat", (5.6, 2.36, 13.0), 1.6, 0.3, "drewno2", os="y")
        sala.kufel(s, (5.1, 2.5, 12.7), 30)
        sala.kufel(s, (6.3, 2.5, 13.3), 200)
    with s.grupa("Kolo"):
        kolo(s, -5.4, 1.6, 9.15, r=1.5, strona=1)
    with s.grupa("Dym"), s.cechy(kolizja=False, cien=False):
        for dx, dy, dz, d in ((7.3, 29.8, -3.0, 2.2), (8.1, 31.8, -2.7, 1.6), (8.7, 33.3, -2.5, 1.1)):
            s.kula("Dym", (dx, dy, dz), d, "chmura")
    donica(s, -3.7, 10.3, "czerwien")
    donica(s, 3.7, 10.3, "czerwien")
    return y


def sklep_magiczny(s, rnd):
    dom(s, rnd, "Dom", 18.0, 15.0, parter=8.0, pietro=7.0, wznios=9.5, dach_k="fiolet", okna_p=(4.6,), okna_g=(-1.0, 5.2),
        slupy=(2.2,), okiennice="roz", drzwi_x=-1.6, tynk="tynk", gont=True, lukarny=(3.4,))
    with s.grupa("Wieza"), s.uklad(pos=(-9.6, 0, 6.2)):                # okrągła wieża w narożniku
        r = 3.9
        s.walec("Wieża cokół spoina", (0, COKOL / 2.0, 0), r + 0.2, COKOL, "fuga", os="y")
        n = 9
        for rz in range(2):
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * rz) / n
                s.blok("Kamień", ((r + 0.12) * math.sin(a), 0.55 + rz * 1.1, (r + 0.12) * math.cos(a)), (2.6, 0.97, 0.5),
                       ("kamien", "kamien2", "kamien3")[(i + rz) % 3], rot=(0, math.degrees(a), 0))
        s.walec("Wieża", (0, 10.5, 0), r, 21.0 - COKOL + 2.2, "tynk", os="y")
        for yy in (COKOL + 0.2, 9.0, 15.4, 20.6):
            s.walec("Wieża pas kontur", (0, yy - 0.34, 0), r + 0.3 + K, 0.12, "tusz", os="y")
            s.walec("Wieża pas", (0, yy, 0), r + 0.3, 0.6, "drewno" if yy > 3 else "kamien3", os="y")
        for yy, w in ((12.2, 2.2), (6.0, 2.0)):                        # okna wieży: tarcze na pobocznicy
            with s.uklad(pos=(0, yy, r - 0.1)), s.cechy(kolizja=False):
                s.walec("Okno wieży kontur", (0, 0, 0.1), w / 2.0 + 0.42 + K, 0.3, "tusz", os="z")
                s.walec("Okno wieży rama", (0, 0, 0.16), w / 2.0 + 0.42, 0.3, "rama_okna", os="z")
                s.walec("Okno wieży szyba", (0, 0, 0.22), w / 2.0, 0.3, "niebo", os="z")
                s.blok("Okno wieży szczeblina", (0, 0, 0.28), (0.18, w, 0.26), "biel")
                s.blok("Okno wieży szczeblina", (0, 0, 0.28), (w, 0.18, 0.26), "biel")
        s.walec("Kapelusz kontur", (0, 20.95, 0), r + 1.5 + K, 0.14, "tusz", os="y")
        for i, (rr, hh) in enumerate(((r + 1.5, 1.4), (r + 0.5, 2.0), (r - 0.6, 2.2), (r - 1.7, 2.4), (r - 2.7, 2.6), (0.6, 2.6))):
            yy = 21.0 + sum(h for _, h in ((r + 1.5, 1.4), (r + 0.5, 2.0), (r - 0.6, 2.2), (r - 1.7, 2.4), (r - 2.7, 2.6), (0.6, 2.6))[:i]) + hh / 2.0
            s.walec("Kapelusz", (0, yy, 0), rr, hh, "turkus" if i % 2 == 0 else ciem("turkus", 0.9), os="y")
        s.kula("Gwiazda", (0, 34.6, 0), 1.5, "zloto_lam", "Neon")
    with s.uklad(pos=(0, 0, 7.5)):
        szyld(s, 7.4, 7.2, "eliksir")
        with s.grupa("Eliksiry"), s.cechy(kolizja=False):              # półeczka z eliksirami pod oknem
            s.blok("Półka", (4.6, 2.5, 1.3), (4.6, 0.26, 1.0), "drewno2")
            for i, k in enumerate(("eliksir_r", "eliksir_t", "eliksir_z", "eliksir_f")):
                s.kula("Eliksir", (3.1 + i * 1.0, 3.05, 1.3), 0.8, k)
                s.walec("Eliksir szyjka", (3.1 + i * 1.0, 3.6, 1.3), 0.16, 0.4, "biel", os="y")
        with s.uklad(pos=(0, 8.0, 0.9)):
            choragiew_na_licu(s, 5.2, 6.3, "turkus", szer=2.2, dl=3.6)
    kociol(s, 8.4, 10.4)
    with s.grupa("Ksiazki"):
        for i, (kol, ry) in enumerate((("czerwien", 8), ("turkus", -14), ("fiolet", 4), ("zolty", 20))):
            s.blok("Księga", (6.0, 0.25 + i * 0.5, 10.8), (1.7, 0.5, 1.2), kol, rot=(0, ry, 0))
            s.blok("Księga kartki", (6.0, 0.25 + i * 0.5, 10.8), (1.74, 0.3, 1.1), "biel", rot=(0, ry, 0))
    donica(s, 1.6, 9.4, "fiolet")


def kuznia(s, rnd):
    szer, gl, h = 14.0, 15.0, 11.6
    kol = ("komin", "komin", "komin2", "komin3")
    with s.grupa("Dom"):
        s.blok("Mur kuźni", (0, h / 2.0, 0), (szer, h, gl), "komin2")
        for lico, pos, ry, L in lica(szer, gl):
            if lico == "tyl":
                continue
            with s.uklad(pos=pos, obrot=(0, ry, 0)):
                if lico == "front":
                    for x0, x1 in ((-L / 2.0, -4.3), (4.3, L / 2.0)):
                        s.blok("Spoina", ((x0 + x1) / 2.0, h / 2.0, 0.15), (x1 - x0, h, 0.3), "komin_kontur")
                        sala.kamienie(s, rnd, x0, x1, 0.0, h, rzad=1.35, z=0.12, kolory=kol, szer=(1.4, 2.4))
                    s.blok("Spoina", (0, h - 1.3, 0.15), (8.6, 2.6, 0.3), "komin_kontur")
                    sala.kamienie(s, rnd, -4.3, 4.3, h - 2.6, h, rzad=1.3, z=0.12, kolory=kol)
                    sala.luk_kamienny(s, "Łuk paleniska", 0, 4.6, 3.1, 1.2, 0.3, 0.0, n=9, kolor="komin3", spoina="komin_kontur", gleb=0.8)
                    s.blok("Wnętrze", (0, 2.3, 0.5), (6.2, 4.6, 0.5), "sadza")
                    s.walec("Wnętrze łuk", (0, 4.6, 0.5), 3.1, 0.5, "sadza", os="z")
                    with s.cechy(kolizja=False, cien=False):
                        s.blok("Palenisko", (0, 1.0, 1.0), (4.2, 2.0, 1.2), "komin")
                        s.blok("Palenisko kreska", (0, 2.02, 1.02), (4.3, 0.1, 1.26), "komin_kontur")
                        s.kula("Ogień", (-0.5, 2.7, 1.1), 1.5, "ogien", "Neon")
                        s.kula("Ogień", (0.6, 2.5, 1.2), 1.1, "ogien2", "Neon")
                        s.kula("Ogień", (0.1, 3.4, 1.1), 0.8, "ogien2", "Neon")
                        s.walec("Tarcza kontur", (0, 10.25, 0.42), 1.25 + K, 0.2, "tusz", os="z")   # godło jak nad kominkiem sali
                        s.walec("Tarcza", (0, 10.25, 0.5), 1.25, 0.2, "zloto", os="z")
                        s.walec("Tarcza środek", (0, 10.25, 0.56), 0.86, 0.2, "drewno_jasne", os="z")
                        s.blok("Tarcza krzyż", (0, 10.25, 0.6), (0.24, 1.7, 0.2), "zloto")
                        s.blok("Tarcza krzyż", (0, 10.25, 0.6), (1.7, 0.24, 0.2), "zloto")
                        for a in (45, -45):                             # skrzyżowane miecze za tarczą (jak nad kominkiem sali)
                            sa, ca = math.sin(math.radians(a)), math.cos(math.radians(a))
                            for tt, size, kk in ((0.4, (0.34, 4.0, 0.12), "stal"), (-1.6, (1.1, 0.24, 0.14), "zloto"),
                                                  (-2.1, (0.26, 0.8, 0.14), "drewno_ciemne")):
                                s.blok("Miecz godła", (-tt * sa, 10.25 + tt * ca, 0.38), size, kk, rot=(0, 0, a))
                            s.kula("Miecz godła głowica", (2.6 * sa, 10.25 - 2.6 * ca, 0.38), 0.4, "zloto")
                else:
                    s.blok("Spoina", (0, h / 2.0, 0.15), (L + 0.3, h, 0.3), "komin_kontur")
                    sala.kamienie(s, rnd, -L / 2.0, L / 2.0, 0.0, h, rzad=1.35, z=0.12, kolory=kol)
                    okienko(s, 0, 5.4, w=2.6, h=2.6)
        dach(s, "Dach", szer + 2.4, gl / 2.0 + 0.4, h, 7.5, "granat_dach", tynk="komin2", dl_scian=szer, gont=True)
        komin(s, 3.8, -3.6, h + 1.0, 11.0, a=3.2)
        with s.cechy(kolizja=False, cien=False):
            s.kula("Dym", (3.8, h + 13.4, -3.6), 2.2, "chmura")
            s.kula("Dym", (4.6, h + 15.6, -3.2), 1.6, "chmura")
    with s.uklad(pos=(0, 0, gl / 2.0)):
        szyld(s, -5.6, 9.6, "kowadlo")
    with s.grupa("Kowadlo"), s.uklad(pos=(-4.6, 0, gl / 2.0 + 3.6)):
        s.walec("Pieniek", (0, 0.8, 0), 1.2, 1.6, "pien", os="y")
        s.walec("Pieniek słoje", (0, 1.62, 0), 0.8, 0.06, "drewno_jasne", os="y")
        s.blok("Kowadło", (0, 2.0, 0), (1.0, 0.8, 0.9), "obrecz")
        s.blok("Kowadło", (0, 2.6, 0), (2.6, 0.5, 1.1), "obrecz")
        s.blok("Kowadło kreska", (0, 2.34, 0), (2.66, 0.08, 1.16), "kreska_stal")
    with s.grupa("Stojak"), s.uklad(pos=(5.0, 0, gl / 2.0 + 2.2)):
        for dx in (-1.5, 1.5):
            s.blok("Stojak noga", (dx, 1.7, 0), (0.3, 3.4, 0.3), "drewno")
        s.blok("Stojak belka", (0, 3.2, 0), (3.6, 0.3, 0.3), "drewno2")
        for i, dx in enumerate((-0.9, 0.0, 0.9)):
            s.blok("Miecz", (dx, 1.9, 0.25), (0.3, 2.6, 0.1), "stal")
            s.blok("Miecz jelec", (dx, 3.0, 0.25), (0.9, 0.2, 0.14), "zloto")
            s.blok("Miecz rękojeść", (dx, 3.4, 0.25), (0.22, 0.7, 0.14), ("czerwien", "turkus", "fiolet")[i])
    sala.beczka(s, "Beczka z wodą", (5.2, 0, gl / 2.0 + 5.4), r=1.3, h=2.6)
    with s.grupa("Wegiel"), s.cechy(kolizja=False):
        for dx, dy, dz, d in ((-6.4, 0.5, 1.4, 1.3), (-5.5, 0.4, 1.9, 1.0), (-6.0, 1.2, 1.5, 0.9), (-6.9, 0.4, 2.2, 0.9), (-5.9, 0.35, 2.6, 0.8)):
            s.kula("Węgiel", (dx, dy, gl / 2.0 + dz), d, "sadza")
        s.kula("Żar", (-6.1, 1.0, gl / 2.0 + 2.0), 0.5, "ogien", "Neon")
        s.blok("Młot głowica", (-4.2, 3.1, gl / 2.0 + 3.6), (0.9, 0.5, 0.5), "stal")
        s.blok("Młot trzonek", (-5.0, 3.0, gl / 2.0 + 3.6), (1.6, 0.18, 0.18), "drewno_ciemne")


def portal(s):
    """Portal krain: okrągły podest jak w sali (szary kamień, złoty rant, jasny blat z łapą) i kamienny łuk ze światłem."""
    with s.grupa("Podest"):
        s.walec("Stopień kontur", (0, 0.36, 0), 10.6 + K, 0.08, "tusz", os="y")
        s.walec("Stopień", (0, 0.5, 0), 10.6, 0.4, "podest_cien", os="y")
        s.walec("Bęben", (0, 0.95, 0), 9.8, 0.7, "podest", os="y")
        n = 16
        with s.cechy(kolizja=False, cien=False):
            for i in range(n):
                a = 2 * math.pi * i / n
                s.blok("Spoina podestu", (9.82 * math.sin(a), 0.95, 9.82 * math.cos(a)), (0.1, 0.7, 0.1), "kreska_kamien", rot=(0, math.degrees(a), 0))
        s.walec("Rant kontur", (0, 1.3, 0), 10.0 + K, 0.08, "tusz", os="y")
        s.walec("Złota obwódka", (0, 1.42, 0), 10.0, 0.26, "zloto", os="y")
        s.walec("Blat", (0, 1.5, 0), 9.4, 0.2, "podest_gora", os="y")
        with s.cechy(kolizja=False, cien=False):
            for i in range(6):
                s.blok("Spoina blatu", (0, 1.585, 0), (18.6, 0.05, 0.1), "podest_fuga", rot=(0, i * 30, 0))
            s.walec("Pierścień złoty", (0, 1.6, 2.0), 4.0, 0.06, "zloto", os="y")
            s.walec("Środek", (0, 1.61, 2.0), 3.8, 0.06, "podest_srodek", os="y")
            s.walec("Łapa", (0, 1.625, 2.5), 1.2, 0.05, "zloto_lam", os="y")
            for dx, dz in ((-1.4, 1.15), (-0.5, 0.4), (0.5, 0.4), (1.4, 1.15)):
                s.walec("Łapa palec", (dx, 1.625, dz), 0.5, 0.05, "zloto_lam", os="y")
    with s.grupa("Luk"), s.uklad(pos=(0, 1.6, -4.0)):
        sala.luk_kamienny(s, "Łuk portalu", 0, 8.4, 4.6, 1.8, 0.0, 0.0, n=11, kolor="komin3", spoina="komin_kontur", gleb=2.2)
        s.blok("Łuk portalu plecy", (0, 4.2, -1.25), (12.8, 8.4, 0.2), "komin3")
        s.walec("Łuk portalu plecy łuk", (0, 8.4, -1.25), 6.4, 0.2, "komin3", os="z")
        with s.cechy(kolizja=False, cien=False):
            for j in range(1, 11):
                a = math.pi * j / 11.0
                s.blok("Łuk portalu plecy spoina", (5.5 * math.cos(a), 8.4 + 5.5 * math.sin(a), -1.36), (0.1, 1.68, 0.06), "komin_kontur",
                       rot=(0, 0, math.degrees(a) - 90))
            s.blok("Tafla tył", (0, 4.2, -1.36), (9.2, 8.4, 0.06), "portal", "Neon")
            s.walec("Tafla tył łuk", (0, 8.4, -1.36), 4.6, 0.06, "portal", "Neon", os="z")
        with s.cechy(kolizja=False, cien=False):
            s.blok("Tafla", (0, 4.2, 0.42), (9.2, 8.4, 1.5), "portal", "Neon")
            s.walec("Tafla łuk", (0, 8.4, 0.42), 4.6, 1.5, "portal", "Neon", os="z")
            for rr, kk in ((3.4, "portal2"), (2.3, "portal"), (1.2, "biel")):
                s.walec("Wir", (0, 6.2, 1.2 + (3.5 - rr) * 0.02), rr, 0.06, kk, "Neon", os="z")
            s.walec("Zwornik kontur", (0, 14.85, 1.16), 1.1 + K, 0.2, "tusz", os="z")
            s.walec("Zwornik", (0, 14.85, 1.24), 1.1, 0.2, "zloto", os="z")
        for d in (-1, 1):
            s.blok("Filar kontur", (d * 8.4, 2.9, -0.06), (2.4 + 2 * K, 5.8 + 2 * K, 2.2), "tusz")
            s.blok("Filar", (d * 8.4, 2.9, 0), (2.4, 5.8, 2.4), "komin")
            s.blok("Filar czapa", (d * 8.4, 6.0, 0), (3.0, 0.5, 3.0), "komin3")
            with s.cechy(kolizja=False, cien=False):
                s.blok("Filar spoina", (d * 8.4, 2.0, 0), (2.46, 0.1, 2.46), "komin_kontur")
                s.blok("Filar spoina", (d * 8.4, 4.0, 0), (2.46, 0.1, 2.46), "komin_kontur")
                s.kula("Kula portalu", (d * 8.4, 7.4, 0), 2.2, "portal", "Neon")
            with s.uklad(pos=(d * 8.4, 0, 1.2)):
                choragiew_na_licu(s, 0, 5.3, "turkus", szer=1.9, dl=3.2)


def tablica(s):
    with s.grupa("Tablica"):
        for dx in (-3.2, 3.2):
            s.blok("Tablica słup", (dx, 3.6, 0), (0.6, 7.2, 0.6), "drewno")
        s.podkladka("Tablica kontur", (0, 4.4, 0.1), (6.4, 4.4, 0.4), "tusz", zapas=K, cofnij=0.06)
        s.blok("Tablica deska", (0, 4.4, 0.1), (6.4, 4.4, 0.4), "drewno_jasne")
        with s.cechy(kolizja=False, cien=False):
            for i, (px, py, w, h, k) in enumerate(((-1.8, 5.2, 1.8, 2.2, "biel"), (0.4, 5.0, 1.6, 1.9, "tynk"), (2.1, 4.9, 1.3, 1.6, "biel"),
                                                   (-1.3, 3.2, 2.2, 1.3, "tynk"), (1.3, 3.2, 1.9, 1.3, "biel"))):
                s.blok("Kartka", (px, py, 0.34), (w, h, 0.06), k, rot=(0, 0, (-5, 4, -3, 3, -4)[i]))
                s.kula("Pinezka", (px, py + h / 2.0 - 0.2, 0.4), 0.26, ("czerwien", "turkus", "zolty", "roz", "blekit")[i])
        with s.uklad(pos=(0, 7.0, 0)):
            s.dach_dwuspadowy("Daszek", (0, 0, 0), 8.4, 1.2, 1.3, 0.3, "czerwien", "SmoothPlastic", okap=0.6, kalenica=ciem("czerwien", 0.86), obrys="tusz")


def zagroda(s, rnd):
    """Zagroda petów: wybieg 44 × 28 z płotem, bramką z łapą, budką i sianem. Środek frontu budynku z układu = (0, 0, 0)."""
    x0, x1, z0, z1 = -22.0, 22.0, -14.0, 14.0
    with s.grupa("Wybieg"), s.cechy(cien=False):
        s.blok("Wybieg trawa", (0, 0.17, 0), (x1 - x0, 0.12, z1 - z0), "trawa3")
        s.walec("Wybieg piasek", (6.0, 0.2, 2.0), 6.0, 0.12, "piasek", os="y")
        s.walec("Wybieg piasek", (-9.0, 0.2, -4.0), 4.0, 0.12, "piasek2", os="y")
    with s.grupa("Plot"):
        stoja = set()

        def przeslo(a, b, bramka=False):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(round(L / 4.4)))
            for i in range(n + 1):
                px, pz = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                if (round(px, 2), round(pz, 2)) in stoja:
                    continue
                stoja.add((round(px, 2), round(pz, 2)))
                s.blok("Płot słupek", (px, 1.73, pz), (0.6, 3.4, 0.6), "drewno")
                s.blok("Płot czapka", (px, 3.5, pz), (0.86, 0.26, 0.86), "drewno_ciemne")
            for yy in (1.2, 2.5):
                s.belka("Płot żerdź", (a[0], yy, a[1]), (b[0], yy, b[1]), 0.36, "drewno2", "SmoothPlastic", szer=0.24)
        przeslo((x0, z0), (x1, z0))
        przeslo((x0, z0), (x0, z1))
        przeslo((x1, z0), (x1, z1))
        przeslo((x0, z1), (-3.4, z1))
        przeslo((3.4, z1), (x1, z1))
    with s.grupa("Bramka"), s.uklad(pos=(0, 0, z1)):
        for d in (-1, 1):
            s.blok("Bramka słup kontur", (d * 3.4, 3.4, -0.08), (0.9 + 2 * K, 6.8 + 2 * K, 0.9), "tusz")
            s.blok("Bramka słup", (d * 3.4, 3.4, 0), (0.9, 6.8, 0.9), "drewno")
        belka_f(s, "Bramka belka", 0, 6.9, 8.6, 0.8)
        with s.cechy(kolizja=False):
            s.podkladka("Bramka tablica kontur", (0, 8.4, 0.15), (4.6, 2.2, 0.3), "tusz", zapas=K, cofnij=0.06)
            s.blok("Bramka tablica", (0, 8.4, 0.15), (4.6, 2.2, 0.3), "turkus")
            sala.lapa(s, 0, 8.3, 0.34, "zloto_lam", 0.8)
    with s.uklad(pos=(-13.0, 0, -7.0), obrot=(0, 18, 0)):
        dom(s, rnd, "Budka", 10.0, 8.0, parter=6.2, pietro=0.0, wznios=5.0, dach_k="turkus", okna_p=(3.0,), drzwi_x=-1.6,
            z_kominem=False, skrzynki=False)
    with s.grupa("Siano"):
        s.blok("Siano", (14.0, 1.1, -9.0), (4.2, 2.2, 3.0), "siano")
        s.blok("Siano", (14.6, 3.0, -9.2), (3.4, 1.6, 2.6), "siano", rot=(0, 14, 0))
        with s.cechy(kolizja=False, cien=False):
            for yy in (0.8, 1.6, 3.0):
                s.blok("Siano kreska", (14.0 if yy < 2 else 14.6, yy, -7.47 if yy < 2 else -7.85), (4.0 if yy < 2 else 3.2, 0.08, 0.06), ciem("siano", 0.82),
                       rot=(0, 0 if yy < 2 else 14, 0))
    with s.grupa("Zabawki"), s.cechy(kolizja=False):
        for (px, pz), k, r in (((4.0, 3.0), "czerwien", 1.4), ((8.4, -1.0), "blekit", 1.0), ((-6.0, 5.0), "zolty", 1.2)):
            s.kula("Piłka", (px, r / 2.0 + 0.2, pz), r, k)
        s.walec("Miska", (-2.0, 0.4, -3.0), 0.9, 0.5, "turkus", os="y")
        s.walec("Miska woda", (-2.0, 0.66, -3.0), 0.7, 0.06, "woda", os="y")
    gniazdo(s, 16.5, 6.0, "tynk", "turkus")
    gniazdo(s, 11.5, 9.0, "mieta", "roz")
    gniazdo(s, 17.0, 0.5, "tynk_roz", "fiolet")
    buda(s, -2.5, -9.5, 10, "czerwien")
    buda(s, 3.0, -10.0, -8, "blekit")
    with s.grupa("Koryto"):
        s.blok("Koryto kontur", (-15.0, 0.25, 6.0), (5.2 + 2 * K, 0.1, 1.8 + 2 * K), "tusz")
        s.blok("Koryto", (-15.0, 0.65, 6.0), (5.2, 0.9, 1.8), "drewno2")
        s.blok("Koryto woda", (-15.0, 1.12, 6.0), (4.6, 0.06, 1.2), "woda")


def brama(s, rnd, nazwa, pr=5.0, y_sp=7.0, wieze=True, dach_k="lisc_c", baner="lisc_c", wrota="otwarte", wnetrze=None):
    """Brama z szarego kamienia: łuk z wrotami, nad nim mur z blankami, po bokach wieże ze spiczastymi dachami.
    Środek progu (0, 0, 0), front +Z."""
    kol = ("komin", "komin", "komin2", "komin3")
    gr, h = 1.4, y_sp + pr + 3.4
    with s.grupa(nazwa):
        s.blok("Mur bramy", (0, h / 2.0, -1.2), (2 * (pr + gr) + 0.4, h, 3.0), "komin2")
        with s.uklad(pos=(0, 0, 0.3)):
            s.blok("Spoina", (0, (y_sp + pr + gr + h) / 2.0, 0.15), (2 * (pr + gr), h - y_sp - pr - gr, 0.3), "komin_kontur")
            sala.kamienie(s, rnd, -(pr + gr), pr + gr, y_sp + pr + gr, h, rzad=1.0, z=0.12, kolory=kol)
            sala.luk_kamienny(s, "Łuk bramy", 0, y_sp, pr, gr, 0.3, 0.0, n=11, kolor="komin3", spoina="komin_kontur", gleb=1.0)
            tlo = wnetrze or "sadza"
            with s.cechy(kolizja=False, cien=False):
                s.blok("Prześwit", (0, y_sp / 2.0, 0.6), (2 * pr, y_sp, 0.5), tlo, "Neon" if wnetrze else "SmoothPlastic")
                s.walec("Prześwit łuk", (0, y_sp, 0.6), pr, 0.5, tlo, "Neon" if wnetrze else "SmoothPlastic", os="z")
            if wrota == "krata":
                with s.cechy(kolizja=False, cien=False):
                    for i in range(-3, 4):
                        s.blok("Krata", (i * pr / 3.6, (y_sp + pr * 0.7) / 2.0, 0.98), (0.24, y_sp + pr * 0.7 - abs(i) * 0.5, 0.2), "stal")
                    for yy in (2.2, 4.6, 7.0):
                        s.blok("Krata", (0, yy, 1.0), (2 * pr - 0.2, 0.22, 0.2), "stal")
            else:
                for d in (-1, 1):
                    with s.uklad(pos=(d * pr, 0, 1.1), obrot=(0, d * (-72 if wrota == "otwarte" else 0), 0)):
                        cx = -d * pr / 2.0
                        s.blok("Wrota kontur", (cx, y_sp / 2.0 + 0.6, -0.06), (pr + 2 * K, y_sp + 1.2 + 2 * K, 0.36), "tusz")
                        s.blok("Wrota", (cx, y_sp / 2.0 + 0.6, 0), (pr, y_sp + 1.2, 0.4), "deski")
                        with s.cechy(kolizja=False, cien=False):
                            for i in range(1, 4):
                                s.blok("Wrota deska", (cx - pr / 2.0 + i * pr / 4.0, y_sp / 2.0 + 0.6, 0.22), (0.09, y_sp + 1.0, 0.06), ciem("deski", 0.78))
                            for yy in (1.6, y_sp - 0.6):
                                s.blok("Wrota okucie", (cx, yy, 0.23), (pr - 0.2, 0.36, 0.06), "obrecz")
        s.blok("Blanki kontur", (0, h - 0.02, -1.2), (2 * (pr + gr) + 0.9, 0.14, 3.5), "tusz")
        s.blok("Blanki czapa", (0, h + 0.3, -1.2), (2 * (pr + gr) + 0.7, 0.6, 3.3), "komin3")
        n = 5
        for i in range(n):
            s.blok("Blank", (-(pr + gr) + (i + 0.5) * 2 * (pr + gr) / n, h + 1.2, -1.2), (2 * (pr + gr) / n * 0.55, 1.2, 3.0), "komin2")
        with s.uklad(pos=(0, h - 2.6, 0.9)):
            choragiew_na_licu(s, 0, 0, baner, szer=2.6, dl=4.2)
        if wieze:
            for d in (-1, 1):
                with s.uklad(pos=(d * (pr + gr + 3.9), 0, -1.0)):
                    a, hw = 7.4, h + 5.0
                    s.blok("Wieża", (0, hw / 2.0, 0), (a, hw, a), "komin2")
                    for lico, pos, ry, L in lica(a, a):
                        if lico == "tyl":
                            continue
                        with s.uklad(pos=pos, obrot=(0, ry, 0)):
                            s.blok("Spoina", (0, hw / 2.0, 0.15), (L + 0.3, hw, 0.3), "komin_kontur")
                            sala.kamienie(s, rnd, -L / 2.0, L / 2.0, 0.0, hw, rzad=1.5, z=0.12, kolory=kol, szer=(2.0, 3.4))
                            if lico == "front":
                                okienko(s, 0, hw - 4.2, w=1.6, h=2.6)
                    s.blok("Wieża gzyms kontur", (0, hw - 0.02, 0), (a + 1.6 + 2 * K, 0.14, a + 1.6 + 2 * K), "tusz")
                    s.blok("Wieża gzyms", (0, hw + 0.3, 0), (a + 1.6, 0.6, a + 1.6), "komin3")
                    s.ostroslup("Wieża dach", (0, hw + 0.6, 0), (a + 1.2) / 2.0, (a + 1.2) / 2.0, 7.0, dach_k)
                    s.kula("Wieża gałka", (0, hw + 7.8, 0), 1.1, "zloto")


def studnia(s):
    with s.grupa("Studnia"):
        r = 3.4
        s.walec("Studnia kontur", (0, 0.36, 0), r + 0.5 + K, 0.08, "tusz", os="y")
        s.walec("Studnia stopień", (0, 0.5, 0), r + 0.5, 0.4, "komin2", os="y")
        s.walec("Studnia", (0, 1.9, 0), r, 2.6, "komin", os="y")
        with s.cechy(kolizja=False, cien=False):
            n = 10
            for i in range(n):
                a = 2 * math.pi * i / n
                s.blok("Studnia spoina", ((r + 0.02) * math.sin(a), 1.3 + (0.65 if i % 2 else 0.0), (r + 0.02) * math.cos(a)), (0.1, 1.3, 0.1), "komin_kontur",
                       rot=(0, math.degrees(a), 0))
            s.walec("Studnia spoina", (0, 1.95, 0), r + 0.03, 0.1, "komin_kontur", os="y")
        s.walec("Studnia rant kontur", (0, 3.14, 0), r + 0.3 + K, 0.08, "tusz", os="y")
        s.walec("Studnia rant", (0, 3.3, 0), r + 0.3, 0.4, "komin3", os="y")
        s.walec("Studnia woda", (0, 3.42, 0), r - 0.5, 0.2, "woda", os="y")
        for d in (-1, 1):
            s.blok("Studnia słup", (d * (r - 0.2), 5.6, 0), (0.6, 5.0, 0.6), "drewno")
        s.walec("Studnia wał", (0, 7.2, 0), 0.3, 2 * r, "drewno_ciemne", os="x")
        s.blok("Studnia lina", (0.6, 5.9, 0), (0.1, 2.4, 0.1), "drewno_jasne")
        s.walec("Wiadro", (0.6, 4.4, 0), 0.7, 1.1, "beczka2", os="y")
        s.walec("Wiadro obręcz", (0.6, 4.7, 0), 0.74, 0.16, "obrecz", os="y")
        with s.uklad(pos=(0, 8.0, 0)):
            s.dach_dwuspadowy("Studnia daszek", (0, 0, 0), 2 * r + 2.0, 2.4, 2.4, 0.4, "czerwien", "SmoothPlastic", okap=0.8, kalenica=ciem("czerwien", 0.86),
                              obrys="tusz")


# ----------------------------------------------------------------------------------- detale i tło (wersja 2, 9.12.2026)
def laty_kamienia(s, rnd, miejsca):
    """Odsłonięte kamienie w tynku (jak na referencji sali): miejsca = [(x, y), …] na licu ściany."""
    uklady = (((0, 0, 1.5), (1.05, 0.62, 1.2), (-0.2, 0.62, 1.1)), ((0, 0, 1.3), (1.5, 0, 1.2)),
              ((0, 0, 1.4), (0.6, 0.62, 1.3), (1.55, 0.0, 1.0)))
    with s.cechy(kolizja=False, cien=False):
        for x, y in miejsca:
            for dx, dy, w in rnd.choice(uklady):
                pos, size = (x + dx, y + dy, 0.09), (w, 0.5, 0.18)
                s.podkladka("Kamień w tynku kontur", pos, size, "fuga", zapas=0.07, cofnij=0.05)
                s.blok("Kamień w tynku", pos, size, rnd.choice(("kamien", "kamien3", "kamien2")))


def bluszcz(s, rnd, x, y0, h):
    """Pnącze na licu ściany: łańcuszek zielonych kulek od y0 w górę."""
    with s.grupa("Zielen"), s.cechy(kolizja=False, cien=False):
        y = y0
        while y < y0 + h:
            s.kula("Krzak", (x + rnd.uniform(-0.6, 0.6), y, 0.15), rnd.uniform(1.0, 1.6), rnd.choice(("lisc_c", "lisc_j", "lisc_s")))
            y += rnd.uniform(0.8, 1.2)


def lukarna(s, x, y, pol, wznios, kolor, tynk="tynk", t=0.42, w=3.0, hh=2.5):
    """Lukarna na przedniej połaci (+Z) dachu z okapem na wysokości y: skrzynka z okienkiem i własnym daszkiem."""
    yb = y + wznios * t
    zf = pol * (1.0 - t) + 0.9
    gl = 0.9 + pol * hh / wznios
    with s.grupa("Lukarna"):
        s.blok("Lukarna", (x, yb + hh / 2.0 - 0.15, zf - gl / 2.0), (w, hh + 0.3, gl), tynk)
        s.blok("Lukarna kontur", (x, yb + hh / 2.0, zf - 0.14), (w + 2 * K, hh + 2 * K, 0.2), "tusz")
        with s.uklad(pos=(x, yb, zf)):
            okienko(s, 0, hh * 0.5, w=1.5, h=1.4)
        with s.uklad(pos=(x, yb + hh, zf - gl / 2.0 + 0.3), obrot=(0, 90, 0)):
            s.dach_dwuspadowy("Lukarna dach", (0, 0, 0), gl + 0.8, w / 2.0 + 0.1, 1.5, 0.35, kolor, "SmoothPlastic", okap=0.5,
                              kalenica=ciem(kolor, 0.86), obrys="tusz")
            s.szczyt("Lukarna szczyt", (-(gl / 2.0 + 0.05), 0, 0), w / 2.0, 1.4, 0.3, tynk)


def okno_tanie(s, x, y, w=2.4, h=2.8):
    with s.cechy(kolizja=False, cien=False):
        pos, size = (x, y, 0.12), (w + 0.6, h + 0.6, 0.24)
        s.podkladka("Okno kontur", pos, size, "tusz", zapas=K, cofnij=0.06)
        s.blok("Okno rama", pos, size, "rama_okna")
        s.blok("Okno szyba", (x, y, 0.17), (w, h, 0.24), "niebo")
        s.blok("Okno szczeblina", (x, y, 0.2), (0.18, h, 0.24), "biel")
        s.blok("Okno szczeblina", (x, y + h * 0.12, 0.2), (w, 0.18, 0.24), "biel")


def drzwi_tanie(s, x, kolor="deski"):
    pos, size = (x, 2.1, 0.22), (2.4, 4.2, 0.44)
    s.podkladka("Drzwi kontur", pos, size, "tusz", zapas=K, cofnij=0.06)
    s.blok("Drzwi", pos, size, kolor)
    with s.cechy(kolizja=False, cien=False):
        s.blok("Drzwi deska", (x, 2.1, 0.46), (0.09, 4.0, 0.06), ciem(kolor, 0.78))
        s.kula("Klamka", (x + 0.7, 2.1, 0.5), 0.36, "zloto")


def dom_tla(s, rnd, szer, gl, pietra, hp, dach_k, tynk, szczytem=False):
    """Dom w zwartym rzędzie tła: pełny front (belki, drzwi, okna), z tyłu okna, boki gładkie (zasłaniają je sąsiedzi)."""
    wys = COKOL + pietra * hp
    s.blok("Dom", (0, wys / 2.0, 0), (szer, wys, gl), tynk)
    for lico, pos, ry, L in lica(szer, gl):
        with s.uklad(pos=pos, obrot=(0, ry, 0)):
            s.blok("Cokół", (0, COKOL / 2.0, 0.15), (L + 0.3, COKOL, 0.3), "kamien")
            s.blok("Cokół kreska", (0, COKOL + 0.05, 0.2), (L + 0.4, 0.12, 0.42), "fuga")
            if lico in ("prawa", "lewa"):
                continue
            belka_f(s, "Belka górna", 0, wys - 0.3, L + 0.3, 0.6)
            if lico == "front":
                for p in range(1, pietra):
                    belka_f(s, "Belka piętra", 0, COKOL + p * hp, L + 0.3, 0.5)
                for d in (-1, 1):
                    belka_f(s, "Słup", d * (L / 2.0 - 0.36), (COKOL + wys) / 2.0, 0.7, wys - COKOL - 0.6)
            xs = (-L * 0.25, L * 0.25) if lico == "front" else (0.0,)
            for p in range(pietra):
                for j, x in enumerate(xs):
                    if lico == "front" and p == 0 and j == 0:
                        drzwi_tanie(s, x, rnd.choice(("deski", "drewno_ciemne", "turkus", "czerwien")))
                    else:
                        okno_tanie(s, x, COKOL + (p + 0.55) * hp, w=2.3, h=min(2.8, hp - 2.4))
    wz = rnd.uniform(6.5, 8.5)
    if szczytem:
        with s.uklad(obrot=(0, 90, 0)):
            dach(s, "Dach", gl + 1.6, szer / 2.0, wys, wz + 1.5, dach_k, tynk=tynk, dl_scian=gl, prosty=True)
    else:
        dach(s, "Dach", szer + 1.6, gl / 2.0, wys, wz, dach_k, tynk=tynk, dl_scian=szer, prosty=True)
    komin(s, szer * 0.26, -gl * 0.15, wys + 2.0, wz * 0.6 + 2.4, a=1.9)


DACHY = ("czerwien", "turkus", "zolty", "fiolet", "pomarancz", "blekit", "roz", "granat_dach", "lisc_c")
TYNKI = ("tynk", "tynk", "tynk_mieta", "tynk_roz", "tynk_blekit")


def rzad_domow(s, rnd, os_, stala, od, do, ry, nr):
    """Zwarty rząd domów tła wzdłuż osi `os_` („x” albo „z”) na współrzędnej `stala`, od `od` do `do`."""
    t, poprz = od, None
    while t < do - 9.0:
        w = min(rnd.choice((14.0, 15.0, 17.0, 19.0)), do - t)
        gl = rnd.choice((11.0, 12.0, 13.0))
        pietra = rnd.choice((2, 2, 3))
        dk = rnd.choice([d for d in DACHY if d != poprz])
        poprz = dk
        c = t + w / 2.0
        pos = (c, 0.0, stala) if os_ == "x" else (stala, 0.0, c)
        with s.uklad(pos=pos, obrot=(0, ry, 0), grupa="Domy/Dom%02d" % nr[0]):
            dom_tla(s, rnd, w, gl, pietra, rnd.uniform(5.6, 6.6), dk, rnd.choice(TYNKI), szczytem=rnd.random() < 0.35)
        nr[0] += 1
        t += w + rnd.uniform(1.9, 3.0)


def medalion(s):
    """Okrągły medalion z łapą na środku placu (wzór z podestu sali): płaskie krążki tuż nad brukiem."""
    with s.cechy(kolizja=False, cien=False):
        for r, yy, k in ((7.4, 0.02, "tusz"), (7.2, 0.04, "zloto"), (6.7, 0.06, "tusz"), (6.55, 0.08, "podest_gora"), (3.3, 0.10, "zloto"),
                         (3.0, 0.12, "podest_srodek")):
            s.walec("Medalion", (0, yy, 0), r, 0.06, k, os="y")
        for i in range(8):
            a = math.radians(i * 45 + 22.5)
            s.blok("Medalion spoina", (4.9 * math.sin(a), 0.115, 4.9 * math.cos(a)), (0.12, 0.05, 3.0), "podest_fuga", rot=(0, i * 45 + 22.5, 0))
        s.walec("Łapa", (0, 0.16, 0.5), 1.15, 0.05, "zloto_lam", os="y")
        for dx, dz in ((-1.35, -0.7), (-0.5, -1.45), (0.5, -1.45), (1.35, -0.7)):
            s.walec("Łapa palec", (dx, 0.16, dz), 0.5, 0.05, "zloto_lam", os="y")


def lawka(s, x, z, ry=0.0, y=0.0):
    with s.grupa("Lawka"), s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.blok("Ławka kontur", (0, 1.36, 0), (5.2 + 2 * K, 0.12, 1.5 + 2 * K), "tusz")
        s.blok("Ławka", (0, 1.57, 0), (5.2, 0.34, 1.5), "drewno2")
        s.blok("Ławka oparcie kontur", (0, 2.9, -0.76), (5.2 + 2 * K, 1.0 + 2 * K, 0.2), "tusz")
        s.blok("Ławka oparcie", (0, 2.9, -0.66), (5.2, 1.0, 0.24), "drewno2")
        s.blok("Ławka oparcie kreska", (0, 2.9, -0.52), (5.0, 0.08, 0.06), "kreska_drewno")
        for dx in (-2.1, 2.1):
            s.blok("Ławka noga", (dx, 0.7, 0), (0.4, 1.4, 1.3), "drewno")
            s.blok("Ławka słupek", (dx, 2.2, -0.7), (0.36, 1.6, 0.2), "drewno")


def donica(s, x, z, kwiat="czerwien", y=0.0, k=1.0):
    with s.grupa("Donice"), s.uklad(pos=(x, y, z), skala=k):
        s.walec("Donica kontur", (0, 0.06, 0), 1.0, 0.1, "tusz", os="y")
        s.walec("Donica", (0, 0.6, 0), 0.8, 1.2, "pomarancz", os="y")
        s.walec("Donica rant", (0, 1.25, 0), 0.95, 0.3, ciem("pomarancz", 0.85), os="y")
        with s.cechy(kolizja=False):
            s.kula("Krzak", (0, 1.8, 0), 1.6, "lisc_c")
            for dx, dy, dz in ((0.4, 2.5, 0.3), (-0.5, 2.3, 0.2), (0.0, 2.6, -0.4)):
                s.kula("Kwiat", (dx, dy, dz), 0.5, kwiat)


def rabata(s, x, z, dl, ry=0.0, kwiaty=("czerwien", "zolty", "roz")):
    with s.grupa("Rabaty"), s.uklad(pos=(x, 0, z), obrot=(0, ry, 0)):
        s.blok("Rabata kontur", (0, 0.05, 0), (dl + 0.64, 0.1, 2.44), "tusz")
        s.blok("Rabata murek", (0, 0.3, 0), (dl + 0.4, 0.6, 2.2), "kamien3")
        s.blok("Rabata ziemia", (0, 0.62, 0), (dl, 0.06, 1.8), "drewno_ciemne")
        with s.cechy(kolizja=False, cien=False):
            for i in range(1, int(dl // 2.4) + 1):
                s.blok("Rabata spoina", (-dl / 2.0 + i * 2.4 - 0.2, 0.3, 0), (0.1, 0.5, 2.24), "fuga")
            m = max(3, int(dl / 1.2))
            for i in range(m):
                xx = -dl / 2.0 + 0.6 + i * (dl - 1.2) / (m - 1)
                zz = 0.25 if i % 2 else -0.25
                s.kula("Krzak", (xx, 0.95, zz), 1.0, "lisc_j" if i % 2 else "lisc_c")
                s.kula("Kwiat", (xx + 0.1, 1.5, zz + 0.1), 0.5, kwiaty[i % len(kwiaty)])


def drogowskaz(s, x, z, y=0.0):
    with s.grupa("Drogowskaz"), s.uklad(pos=(x, y, z)):
        s.walec("Drogowskaz cokół", (0, 0.4, 0), 0.8, 0.8, "komin", os="y")
        s.walec("Drogowskaz słup", (0, 4.2, 0), 0.28, 7.6, "drewno_ciemne", os="y")
        s.kula("Drogowskaz gałka", (0, 8.2, 0), 0.8, "zloto")
        with s.cechy(kolizja=False):
            for yy, ry, kol in ((7.2, 0, "lisc_c"), (6.2, -90, "czerwien"), (5.2, -40, "fiolet"), (4.2, 100, "turkus")):
                with s.uklad(pos=(0, yy, 0), obrot=(0, ry, 0)):
                    s.blok("Strzałka kontur", (1.7, 0, 0), (2.8 + 2 * K, 0.8 + 2 * K, 0.12), "tusz")
                    s.blok("Strzałka", (1.7, 0, 0), (2.8, 0.8, 0.22), kol)
                    for dy in (0.4, -0.4):
                        sala.stara.trojkat(s, "Strzałka grot", (3.1, 0), 0.8, dy, 0, 0.22, kol)
                    for d in (-1, 1):
                        s.walec("Strzałka znak", (1.2, 0, d * 0.1), 0.24, 0.08, "zloto_lam", os="z")


def kolo(s, x, y, z, r=1.5, strona=1, szprychy=(0, 45, 90, 135)):
    """Koło wozu w płaszczyźnie XY (oś wzdłuż Z); strona = +1 albo −1: po której stronie jest lico."""
    s.walec("Koło kontur", (x, y, z - strona * 0.06), r + K, 0.3, "tusz", os="z")
    s.walec("Koło", (x, y, z), r, 0.36, "drewno_ciemne", os="z")
    with s.cechy(kolizja=False, cien=False):
        s.walec("Koło środek", (x, y, z + strona * 0.03), r - 0.36, 0.36, "drewno_jasne", os="z")
        for a in szprychy:
            s.blok("Koło szprycha", (x, y, z + strona * 0.06), (2 * r - 0.5, 0.2, 0.36), "drewno", rot=(0, 0, a))
        s.walec("Koło piasta", (x, y, z + strona * 0.1), 0.36, 0.4, "obrecz", os="z")


def worek(s, x, z, k=1.0, y=0.0):
    with s.grupa("Worki"):
        s.kula("Worek", (x, y + 0.9 * k, z), 2.0 * k, "piasek2")
        s.walec("Worek sznur", (x, y + 1.72 * k, z), 0.42 * k, 0.14, "drewno_ciemne", os="y")
        s.kula("Worek czubek", (x, y + 2.0 * k, z), 0.7 * k, "piasek")


def woz_handlarza(s):
    """Wóz handlarza z pasiastą budą: środek (0, 0, 0), dłuższy bok wzdłuż X."""
    with s.grupa("Woz"):
        s.blok("Wóz kontur", (0, 1.72, 0), (7.4 + 2 * K, 0.14, 3.8 + 2 * K), "tusz")
        s.blok("Wóz skrzynia", (0, 2.5, 0), (7.4, 1.5, 3.8), "lada")
        s.blok("Wóz rant kontur", (0, 3.14, 0), (7.7 + 2 * K, 0.1, 4.1 + 2 * K), "tusz")
        s.blok("Wóz rant", (0, 3.32, 0), (7.7, 0.26, 4.1), "drewno2")
        with s.cechy(kolizja=False, cien=False):
            for d in (-1, 1):
                for i in range(1, 7):
                    s.blok("Wóz deska", (-3.7 + i * 7.4 / 7.0, 2.5, d * 1.91), (0.09, 1.3, 0.06), "kreska_lada")
        for dx in (-2.3, 2.3):
            for d in (-1, 1):
                kolo(s, dx, 1.3, d * 2.2, r=1.3, strona=d, szprychy=(0, 90))
        s.belka("Wóz dyszel", (-3.7, 2.0, 0), (-7.4, 0.8, 0), 0.3, "drewno", "SmoothPlastic")
        for dx in (-3.4, 3.4):
            for dz in (-1.7, 1.7):
                s.blok("Wóz słupek", (dx, 5.5, dz), (0.3, 4.2, 0.3), "drewno")
        with s.cechy(kolizja=False), s.uklad(pos=(0, 7.7, 0)):
            s.blok("markiza kontur", (0, -0.12, 0), (8.7, 0.14, 5.2), "tusz")
            for i in range(8):
                kol = "turkus" if i % 2 == 0 else "biel"
                s.blok("markiza", (-3.675 + i * 1.05, 0, 0), (1.05, 0.22, 4.9), kol)
                for d in (-1, 1):
                    s.walec("markiza falbana", (-3.675 + i * 1.05, -0.1, d * 2.45), 0.52, 0.18, kol, os="y")
        with s.cechy(kolizja=False):
            s.blok("Skrzynka", (-2.3, 3.85, 0), (1.9, 0.8, 1.6), "skrzynia")
            for dx, dz in ((-2.7, 0.3), (-1.9, -0.3), (-2.3, 0.4), (-2.6, -0.4)):
                s.kula("Jabłko", (dx, 4.4, dz), 0.7, "jablko")
            for i, kol in enumerate(("czerwien", "zolty", "fiolet")):
                s.walec("Bela sukna", (-0.3 + i * 0.75, 3.8 + (0.0 if i != 1 else 0.6), 0), 0.36, 2.8, kol, os="z")
            for i, kol in enumerate(("eliksir_r", "eliksir_t", "eliksir_z")):
                s.kula("Eliksir", (2.0 + i * 0.8, 3.85, 0.6), 0.7, kol)
                s.walec("Eliksir szyjka", (2.0 + i * 0.8, 4.3, 0.6), 0.14, 0.36, "biel", os="y")
        sala.latarnia(s, "Latarnia wozu", 3.4, 7.2, 1.85, wysieg=1.2)


def gniazdo(s, x, z, kolor, kropki):
    """Gniazdo z siana z dużym jajkiem w kropki (pety wykluwają się z jajek)."""
    with s.grupa("Gniazda"), s.uklad(pos=(x, 0.2, z)):
        s.walec("Gniazdo kontur", (0, 0.05, 0), 2.02, 0.1, "tusz", os="y")
        s.walec("Gniazdo", (0, 0.35, 0), 1.9, 0.7, "siano", os="y")
        s.walec("Gniazdo kreska", (0, 0.45, 0), 1.93, 0.08, ciem("siano", 0.82), os="y")
        with s.cechy(kolizja=False):
            s.kula("Jajko", (0, 1.5, 0), 2.0, kolor)
            s.kula("Jajko", (0, 2.1, 0), 1.6, kolor)
            for dx, dy, dz, r in ((0.75, 1.6, 0.55, 0.5), (-0.6, 2.2, 0.5, 0.42), (0.1, 1.1, 0.95, 0.4), (-0.85, 1.4, -0.3, 0.45)):
                s.kula("Jajko kropka", (dx, dy, dz), r, kropki)


def buda(s, x, z, ry, kolor):
    with s.grupa("Budy"), s.uklad(pos=(x, 0.2, z), obrot=(0, ry, 0)):
        s.blok("Buda kontur", (0, 0.05, 0), (3.3, 0.1, 3.5), "tusz")
        s.blok("Buda", (0, 1.1, 0), (3.0, 2.2, 3.2), "drewno_jasne")
        with s.cechy(kolizja=False, cien=False):
            s.blok("Buda wejście", (0, 0.75, 1.56), (1.4, 1.5, 0.14), "sadza")
            s.walec("Buda wejście łuk", (0, 1.5, 1.56), 0.7, 0.14, "sadza", os="z")
            for yy in (0.8, 1.6):
                for dx in (-1.1, 1.1):
                    s.blok("Buda deska", (dx, yy, 1.62), (0.7, 0.08, 0.06), "kreska_drewno")
        with s.uklad(pos=(0, 2.2, 0), obrot=(0, 90, 0)):
            s.dach_dwuspadowy("Buda dach", (0, 0, 0), 3.9, 1.5, 1.3, 0.3, kolor, "SmoothPlastic", okap=0.5, kalenica=ciem(kolor, 0.86),
                              obrys="tusz")
            for d in (-1, 1):
                s.szczyt("Buda szczyt", (d * 1.5, 0, 0), 1.5, 1.3, 0.2, "drewno_jasne")
        sala.lapa(s, 0, 2.75, 1.72, kolor, 0.35)


def kociol(s, x, z):
    with s.grupa("Kociol"), s.uklad(pos=(x, 0, z)):
        for a in (0, 120, 240):
            s.blok("Kocioł noga", (0.9 * math.sin(math.radians(a)), 0.3, 0.9 * math.cos(math.radians(a))), (0.3, 0.6, 0.3), "zelazo")
        s.kula("Kocioł", (0, 1.6, 0), 2.8, "obrecz")
        s.walec("Kocioł rant", (0, 2.6, 0), 1.25, 0.3, "stal", os="y")
        with s.cechy(kolizja=False, cien=False):
            s.walec("Kocioł wywar", (0, 2.78, 0), 1.05, 0.08, "eliksir_z", "Neon", os="y")
            for dx, dy, dz, r in ((0.3, 3.3, 0.1, 0.5), (-0.4, 3.9, -0.2, 0.36), (0.1, 4.5, 0.3, 0.26)):
                s.kula("Bąbel", (dx, dy, dz), r, "eliksir_z", "Neon")


def krysztal(s, x, z, k=1.0, kolor="portal", y=0.0):
    with s.grupa("Krysztaly"), s.cechy(kolizja=False):
        s.walec("Kryształ cokół", (x, y + 0.2, z), 0.9 * k, 0.4, "komin3", os="y")
        s.ostroslup("Kryształ", (x, y + 0.4, z), 0.55 * k, 0.55 * k, 2.8 * k, kolor, "Neon")
        s.ostroslup("Kryształ", (x + 0.6 * k, y + 0.4, z + 0.2 * k), 0.3 * k, 0.3 * k, 1.5 * k, kolor, "Neon")


def baszta(s, x, z, wys, kolor):
    """Okrągła baszta na końcu muru: kamienny walec, gzyms z konturem, spiczasty daszek ze stopni."""
    with s.grupa("Baszty"), s.uklad(pos=(x, 0, z)):
        r, top = 3.0, wys + 3.4
        s.walec("Baszta cokół", (0, 0.7, 0), r + 0.35, 1.4, "komin", os="y")
        s.walec("Baszta", (0, top / 2.0, 0), r, top, "komin2", os="y")
        with s.cechy(kolizja=False, cien=False):
            for yy in (wys * 0.42, wys * 0.78):
                s.walec("Baszta spoina", (0, yy, 0), r + 0.03, 0.1, "komin_kontur", os="y")
        s.walec("Baszta gzyms kontur", (0, top - 0.02, 0), r + 0.6 + K, 0.12, "tusz", os="y")
        s.walec("Baszta gzyms", (0, top + 0.3, 0), r + 0.6, 0.6, "komin3", os="y")
        yy = top + 0.6
        for i, (rr, hh) in enumerate(((r + 0.3, 1.5), (r - 0.6, 1.6), (r - 1.5, 1.7), (0.6, 1.8))):
            s.walec("Baszta dach", (0, yy + hh / 2.0, 0), rr, hh, kolor if i % 2 == 0 else ciem(kolor, 0.9), os="y")
            yy += hh
        s.kula("Baszta gałka", (0, yy + 0.4, 0), 0.9, "zloto")


def swierk(s, x, z, k=1.0, wariant=0):
    with s.grupa("Las"):
        s.walec("Pień", (x, 1.2 * k, z), 0.6 * k, 2.4 * k, "pien", os="y")
        with s.cechy(kolizja=False):
            kol = ("jodla", "jodla2")[wariant % 2]
            for i, (a, h, y0) in enumerate(((3.6, 5.0, 2.0), (2.8, 4.6, 5.0), (1.9, 4.2, 7.8))):
                s.ostroslup("korona", (x, y0 * k, z), a * k, a * k, h * k, kol if i != 1 else ciem(kol, 0.92))


def twierdza(s):
    """Sylwetka twierdzy w tle za Bramą Twierdzy: mur z bramą, wieże ze spiczastymi dachami, donżon. Front +Z."""
    with s.grupa("Twierdza"):
        s.blok("Twierdza mur", (0, 9.0, 0), (60.0, 18.0, 8.0), "komin2")
        with s.uklad(pos=(0, 0, 4.0)):
            with s.cechy(kolizja=False, cien=False):
                for yy in (4.5, 9.0, 13.5):
                    s.blok("Twierdza spoina", (0, yy, 0.03), (59.6, 0.14, 0.08), "komin_kontur")
                for i in range(9):
                    for j, yy in enumerate((2.25, 6.75, 11.25, 15.75)):
                        s.blok("Twierdza spoina", (-27.0 + i * 6.6 + (3.3 if j % 2 else 0.0), yy, 0.03), (0.14, 4.4, 0.08), "komin_kontur")
            sala.luk_kamienny(s, "Twierdza brama", 0, 7.0, 4.5, 1.4, 0.3, 0.0, n=9, kolor="komin3", spoina="komin_kontur", gleb=1.0)
            with s.cechy(kolizja=False, cien=False):
                s.blok("Twierdza prześwit", (0, 3.5, 0.6), (9.0, 7.0, 0.5), "sadza")
                s.walec("Twierdza prześwit łuk", (0, 7.0, 0.6), 4.5, 0.5, "sadza", os="z")
            for d in (-1, 1):
                with s.uklad(pos=(d * 13.0, 15.0, 0.3)):
                    choragiew_na_licu(s, 0, 0, "czerwien", szer=4.2, dl=8.0)
        s.blok("Twierdza blanki kontur", (0, 17.98, 0), (60.6, 0.14, 8.6), "tusz")
        s.blok("Twierdza czapa", (0, 18.3, 0), (60.4, 0.6, 8.4), "komin3")
        for i in range(12):
            if i % 2 == 0:
                s.blok("Twierdza blank", (-27.5 + i * 5.0, 19.5, 0), (5.0, 1.8, 8.0), "komin2")
        s.blok("Donżon", (0, 18.0, -16.0), (26.0, 36.0, 20.0), "komin")
        s.blok("Donżon kontur", (0, 35.98, -16.0), (27.4, 0.14, 21.4), "tusz")
        s.blok("Donżon czapa", (0, 36.3, -16.0), (27.0, 0.6, 21.0), "komin3")
        with s.uklad(pos=(0, 0, -6.0)):
            for x in (-7.0, 0.0, 7.0):
                okno_tanie(s, x, 27.0, w=2.4, h=4.4)
            with s.cechy(kolizja=False, cien=False):
                for yy in (22.0, 31.5):
                    s.blok("Donżon spoina", (0, yy, 0.03), (25.6, 0.14, 0.08), "komin_kontur")
        s.ostroslup("Donżon dach", (0, 36.6, -16.0), 14.0, 11.0, 13.0, "czerwien")
        s.kula("Donżon gałka", (0, 50.2, -16.0), 1.8, "zloto")
        for x, z, r, h in ((-30.0, 1.0, 6.5, 30.0), (30.0, 1.0, 6.5, 30.0), (-14.0, -27.0, 5.0, 46.0), (14.0, -27.0, 5.0, 46.0)):
            s.walec("Wieża twierdzy", (x, h / 2.0, z), r, h, "komin2", os="y")
            with s.cechy(kolizja=False, cien=False):
                for t in (0.3, 0.6, 0.85):
                    s.walec("Wieża spoina", (x, h * t, z), r + 0.04, 0.14, "komin_kontur", os="y")
            s.walec("Wieża gzyms kontur", (x, h - 0.02, z), r + 1.0 + K, 0.14, "tusz", os="y")
            s.walec("Wieża gzyms", (x, h + 0.4, z), r + 1.0, 0.8, "komin3", os="y")
            yy = h + 0.8
            for i, (rr, hh) in enumerate(((r + 0.6, 2.6), (r - 0.9, 2.8), (r - 2.4, 3.0), (r - 3.9, 3.2), (0.7, 3.2))):
                s.walec("Wieża dach", (x, yy + hh / 2.0, z), max(rr, 0.7), hh, "czerwien" if i % 2 == 0 else ciem("czerwien", 0.9), os="y")
                yy += hh
            s.kula("Wieża gałka", (x, yy + 0.6, z), 1.5, "zloto")


def skaly_lochow(s):
    """Skalny kopiec za Wrotami Lochów (układ bramy, front +Z) i fioletowe kryształy przy wejściu."""
    with s.grupa("Skaly"):
        for x, y, z, d, k in ((0, 3, -9, 20, "komin2"), (-8, 1, -7, 13, "komin"), (8.5, 2, -8, 15, "komin"), (-3, 10, -10, 13, "komin3"),
                              (5, 11, -11, 11, "komin2"), (0, 0, -16, 22, "komin")):
            s.kula("Skała", (x, y, z), d, k)
    for x, z, k in ((-9.2, 1.2, 1.2), (9.6, 1.6, 1.0), (-7.4, 3.0, 0.7)):
        krysztal(s, x, z, k, "fiolet")


def drobiazgi(s, rnd):
    """Kwiatki, kępki trawy i kamyki w pasach trawy przy uliczce i w zaułkach."""
    pasy = ((-68, -21, -24.4, -21.7), (21, 60, -24.4, -21.7), (-69, -55, 21.7, 24.4), (20, 60, 21.7, 24.4), (-46, 62, -50.0, -45.0),
            (-112, -16, 44.0, 50.5), (16, 36, 44.0, 50.5), (54, 62, 44.0, 50.5), (-121, -112, -44, 44), (-97, -94, -44, -29))
    with s.grupa("Drobiazgi"), s.cechy(kolizja=False, cien=False):
        for x0, x1, z0, z1 in pasy:
            for _ in range(max(3, int((x1 - x0) * (z1 - z0) / 26.0))):
                x, z, co = rnd.uniform(x0, x1), rnd.uniform(z0, z1), rnd.random()
                if co < 0.45:
                    s.kula("Krzak", (x, 0.15, z), 0.6, "lisc_c")
                    s.kula("Kwiat", (x, 0.5, z), 0.5, rnd.choice(("czerwien", "zolty", "roz", "biel", "blekit")))
                elif co < 0.8:
                    s.kula("Krzak", (x, 0.2, z), rnd.uniform(0.7, 1.1), rnd.choice(("lisc_s", "trawa3", "lisc_j")))
                else:
                    s.kula("Kamyk", (x, 0.1, z), rnd.uniform(0.6, 1.0), rnd.choice(("komin", "komin3", "kamien3")))


def otoczenie(s, rnd):
    """Wszystko poza murami: zwarte rzędy domów, las za Bramą Leśną, twierdza na południu, wzgórza na horyzoncie."""
    global SLOJE
    SLOJE = False
    nr = [1]
    rzad_domow(s, rnd, "x", -57.5, -118.0, 96.0, 0, nr)
    rzad_domow(s, rnd, "x", 58.0, -118.0, -17.0, 180, nr)
    rzad_domow(s, rnd, "x", 58.0, 17.0, 35.0, 180, nr)
    rzad_domow(s, rnd, "x", 58.0, 56.0, 96.0, 180, nr)
    rzad_domow(s, rnd, "z", -128.0, -44.0, 44.0, 90, nr)
    SLOJE = True
    with s.grupa("Teren"), s.cechy(cien=False):
        for nazwa, c, size in (("Droga do twierdzy", (0, 0.1, 66.0), (10.0, 0.12, 48.0)), ("Droga do lasu", (86.0, 0.1, 0.0), (41.0, 0.12, 9.0))):
            s.blok(nazwa + " kontur", (c[0], 0.07, c[2]), (size[0] + 0.5, 0.1, size[2] + 0.5), "tusz")
            s.blok(nazwa, c, size, "piasek")
    with s.uklad(pos=(0.0, 0.0, 112.0), obrot=(0, 180, 0)):
        twierdza(s)
    # las za Bramą Leśną: świerki i drzewa liściaste, przerwa na drogę
    stoja = []
    for _ in range(400):
        if len(stoja) >= 26:
            break
        x, z = rnd.uniform(72, 124), rnd.uniform(-52, 52)
        if abs(z) < 7.5 or any(math.hypot(x - a, z - b) < 8.0 for a, b in stoja):
            continue
        stoja.append((x, z))
        if rnd.random() < 0.65:
            swierk(s, x, z, rnd.uniform(1.0, 1.6), len(stoja))
        else:
            drzewo(s, x, z, rnd.uniform(1.0, 1.4), len(stoja))
    # drzewa za rzędami domów
    for i in range(26):
        strona = i % 3
        if strona == 0:
            x, z = rnd.uniform(-125, 100), rnd.uniform(-90, -74)
        elif strona == 1:
            x, z = rnd.uniform(-125, 100), rnd.uniform(74, 90)
            if abs(x) < 40:
                continue
        else:
            x, z = rnd.uniform(-152, -142), rnd.uniform(-70, 70)
        drzewo(s, x, z, rnd.uniform(1.1, 1.6), i)
    with s.grupa("Wzgorza"), s.cechy(kolizja=False, cien=False):
        for i, (x, z, r, h) in enumerate(((-175, -95, 75, 22), (-60, -175, 95, 26), (65, -168, 85, 22), (160, -85, 80, 24), (172, 45, 90, 26),
                                          (95, 168, 85, 20), (-75, 172, 95, 24), (-192, 60, 85, 22))):
            s.kula("Wzgórze", (x, h - r, z), 2.0 * r, ("trawa2", "lisc_j", "trawa3")[i % 3])


def detale_miasta(s, rnd):
    """Drobnostki wewnątrz murów: medalion placu, ławki, donice, rabaty, drogowskaz, wóz handlarza, worki, kryształy."""
    with s.uklad(pos=(0.0, 0.33, 4.0), grupa="Plac"):
        medalion(s)
    drogowskaz(s, -20.6, 22.9, y=0.15)
    for x, z, ry in ((-26.0, -19.4, 0), (13.5, 23.4, 180), (-88.5, 14.5, 140), (-73.0, 15.0, -140), (-80.0, -8.0, 0), (48.0, 19.4, 180)):
        lawka(s, x, z, ry, y=0.33)
    for x, z, kw in ((-90.0, 4.0, "roz"), (-76.5, -2.0, "zolty"), (-15.5, -20.6, "czerwien"), (15.5, -20.6, "czerwien"), (58.6, -5.6, "zolty"),
                     (58.6, 5.6, "zolty"), (-7.6, 23.6, "roz"), (7.6, 23.6, "roz"), (37.2, 22.0, "blekit"), (51.8, 22.0, "blekit")):
        donica(s, x, z, kw, y=0.3)
    rabata(s, 31.5, 23.2, 9.0)
    rabata(s, 56.0, 23.4, 6.0, kwiaty=("roz", "biel", "blekit"))
    rabata(s, 22.8, 39.6, 10.0, kwiaty=("zolty", "czerwien", "biel"))
    rabata(s, 62.3, 30.0, 12.0, ry=90, kwiaty=("roz", "zolty", "czerwien"))
    rabata(s, 62.3, -30.0, 12.0, ry=90)
    rabata(s, -60.0, 39.6, 14.0, kwiaty=("blekit", "biel", "roz"))
    with s.uklad(pos=(-35.5, 0.15, 27.6), obrot=(0, 184, 0), grupa="PlacHandlarza"):
        woz_handlarza(s)
    for x, z, k in ((-41.5, 30.4, 1.0), (-43.2, 28.6, 0.8), (-41.8, 28.2, 0.7), (-28.6, 31.2, 0.9)):
        worek(s, x, z, k, y=0.15)
    sala.skrzynia(s, "Skrzynia handlarza", (-29.0, 0.15, 25.2), a=2.6, ry=18)
    sala.skrzynia(s, "Skrzynia handlarza mała", (-29.2, 2.75, 25.0), a=1.9, ry=-12)
    sala.beczka(s, "Beczka handlarza", (-26.2, 0.15, 27.6), r=1.3, h=2.8, jablka=True)
    for x, z, k in ((-12.6, -24.6, 1.0), (12.6, -24.6, 1.0), (-9.0, -41.0, 0.8), (9.0, -41.0, 0.8)):
        krysztal(s, x, z, k, "portal", y=0.2)
    drobiazgi(s, rnd)


# ------------------------------------------------------------------------------------------------------------- teren
def teren(s, rnd):
    g = U["granice"]
    with s.grupa("Teren"), s.cechy(cien=False):
        s.blok("Trawa", (-15.0, -0.5, 10.0), (330.0, 1.0, 320.0), "trawa")
        with s.cechy(kolizja=False):
            for _ in range(80):
                x, z = rnd.uniform(-150, 125), rnd.uniform(-105, 105)
                s.walec("Łata trawy", (x, 0.03, z), rnd.uniform(3.0, 7.5), 0.06, rnd.choice(("trawa2", "trawa3")), os="y")
        # piasek placu handlarza
        ph = U["plac_handlarza"]
        s.blok("Plac handlarza kontur", ((ph["x"][0] + ph["x"][1]) / 2.0, 0.1, (ph["z"][0] + ph["z"][1]) / 2.0),
               (ph["x"][1] - ph["x"][0] + 0.4, 0.12, ph["z"][1] - ph["z"][0] + 0.4), "tusz")
        s.blok("Plac handlarza", ((ph["x"][0] + ph["x"][1]) / 2.0, 0.14, (ph["z"][0] + ph["z"][1]) / 2.0),
               (ph["x"][1] - ph["x"][0], 0.12, ph["z"][1] - ph["z"][0]), "piasek")
    # bruk: jasne płyty różnej wielkości z cienką spoiną (jak podłoga sali), trzy prostokąty z układu
    pola = ((U["uliczka"]["x"], U["uliczka"]["z"]), (U["plac"]["x"], U["plac"]["z"]), (U["placyk_studni"]["x"], U["placyk_studni"]["z"]),
            ((-6.5, 6.5), (25.0, 36.2)), ((38.5, 50.5), (21.0, 34.4)), ((61.0, 63.6), (-6.0, 6.0)))   # dojścia do trzech bram
    with s.grupa("Bruk"), s.cechy(cien=False):
        for (xa, xb), (za, zb) in pola:
            s.blok("Bruk kontur", ((xa + xb) / 2.0, 0.08, (za + zb) / 2.0), (xb - xa + 0.5, 0.16, zb - za + 0.5), "tusz")
            s.blok("Bruk podkład", ((xa + xb) / 2.0, 0.12, (za + zb) / 2.0), (xb - xa, 0.2, zb - za), "fuga_podlogi")
        zajete = []

        def w_polu(x, z, i):
            (xa, xb), (za, zb) = pola[i]
            return xa <= x <= xb and za <= z <= zb

        for i, ((xa, xb), (za, zb)) in enumerate(pola):
            z = za + 0.2
            while z < zb - 0.6:
                gl = min(rnd.choice((5.4, 6.2, 7.0)), zb - 0.2 - z)
                x = xa + 0.2 - rnd.uniform(0.0, 3.0)
                while x < xb - 0.3:
                    sz = rnd.uniform(5.2, 8.6)
                    a, b = max(x, xa + 0.2), min(x + sz, xb - 0.2)
                    cx, cz = (a + b) / 2.0, z + gl / 2.0
                    if b - a > 1.2 and not any(w_polu(cx, cz, j) for j in range(i)):
                        s.blok("Bruk płyta", (cx, 0.27 - 0.012 * i, cz), (b - a - 0.2, 0.12, gl - 0.2), rnd.choice(("plyta", "plyta", "plyta2", "plyta3")))
                    x += sz
                z += gl
        del zajete


def miasto(s):
    rnd = random.Random(16)
    teren(s, rnd)
    for bid, f in (("karczma", karczma), ("sklep_magiczny", sklep_magiczny), ("kuznia", kuznia)):
        b = B[bid]
        with s.uklad(pos=(b["x"], 0.2, b["z"] - 3.0), obrot=(0, b["ry"], 0), grupa={"karczma": "Karczma", "sklep_magiczny": "SklepMagiczny", "kuznia": "Kuznia"}[bid]):
            f(s, rnd)
    b = B["portal_krain"]
    with s.uklad(pos=(b["x"], 0.2, b["z"] + 6.0), grupa="PortalKrain"):
        portal(s)
    b = B["tablica"]
    with s.uklad(pos=(b["x"] - 4.0, 0.2, b["z"] + 6.5), obrot=(0, 24, 0), grupa="TablicaRankingu"):
        tablica(s)
    b = B["zagroda_petow"]
    with s.uklad(pos=(b["x"], 0.0, b["z"] - 4.5), grupa="ZagrodaPetow"):
        zagroda(s, rnd)
    b = B["brama_lesna"]
    with s.uklad(pos=(b["x"], 0.2, b["z"]), obrot=(0, b["ry"], 0), grupa="BramaLesna"):
        brama(s, rnd, "Brama", pr=5.2, y_sp=7.2, dach_k="lisc_c", baner="lisc_c", wrota="otwarte", wnetrze=None)
    b = B["brama_twierdzy"]
    with s.uklad(pos=(b["x"], 0.2, b["z"] + 3.0), obrot=(0, b["ry"], 0), grupa="BramaTwierdzy"):
        brama(s, rnd, "Brama", pr=4.6, y_sp=6.4, dach_k="czerwien", baner="czerwien", wrota="zamkniete")
    b = B["brama_lochow"]
    with s.uklad(pos=(b["x"], 0.2, b["z"] + 4.0), obrot=(0, b["ry"], 0), grupa="WrotaLochow"):
        brama(s, rnd, "Brama", pr=4.8, y_sp=6.6, wieze=False, baner="fiolet", wrota="krata", wnetrze="loch")
        for d in (-1, 1):
            with s.uklad(pos=(d * 7.6, 4.6, 0.6)):
                sala.pochodnia(s, "Pochodnia lochów", k=1.5)
    b = B["studnia_pomnik"]
    with s.uklad(pos=(b["x"], 0.3, b["z"]), grupa="Studnia"):
        studnia(s)
    # domy przy placyku: pełny detal (gracz przechodzi obok)
    bliskie = ((-81.0, 37.0, 180, "zolty", "tynk_mieta", "blekit"), (-104.0, -15.0, 90, "turkus", "tynk", "czerwien"),
               (-104.0, 15.0, 90, "pomarancz", "tynk_roz", "turkus"))
    for i, (x, z, ry, dk, tk, ok) in enumerate(bliskie):
        with s.uklad(pos=(x, 0.0, z), obrot=(0, ry, 0), grupa="Domy/Bliski%d" % (i + 1)):
            dom(s, rnd, "Dom", 15.0, 12.0, parter=7.6, pietro=6.4, wznios=7.5, dach_k=dk, tynk=tk, okna_p=(3.9,), okna_g=(-3.7, 3.7),
                slupy=(0.0,), okiennice=ok, drzwi_x=-2.9, lukarny=(0.0,) if i == 0 else (), gont=True)
    otoczenie(s, rnd)
    for m in U["mury"]:
        mur(s, rnd, m["a"], m["b"], m["wys"] - 1.0)
    for (x, z, wys), kol in zip(((-19.0, -41.6, 10.0), (19.4, -41.6, 10.0), (-69.5, 41.6, 9.0), (29.4, 41.6, 9.0), (64.5, -43.0, 11.0),
                                 (64.5, 43.0, 11.0), (-95.5, 42.0, 9.0)), ("turkus", "fiolet", "czerwien", "fiolet", "lisc_c", "lisc_c", "zolty")):
        baszta(s, x, z, wys, kol)
    with s.uklad(pos=(B["brama_lochow"]["x"], 0.2, B["brama_lochow"]["z"] + 4.0), obrot=(0, B["brama_lochow"]["ry"], 0), grupa="WrotaLochow"):
        skaly_lochow(s)
    for i, st in enumerate(U["stragany"]):
        with s.uklad(pos=(st["x"], 0.2, st["z"]), obrot=(0, st["ry"], 0), grupa="Stragany/Stragan%d" % (i + 1)):
            stragan(s, ("czerwien", "turkus", "zolty", "roz")[i % 4], {"chleby": "chleby", "jablka": "jablka"}.get(st.get("towar"), "klocki"))
    for la in U["latarnie"]:
        latarnia_uliczna(s, la["x"], la["z"], ku_pd=la["z"] < 0)
    for gi in U["girlandy"]:
        a, b2 = gi["a"], gi["b"]
        girlanda(s, (a[0], max(a[1], 9.5), a[2]), (b2[0], max(b2[1], 9.5), b2[2]))
    girlanda(s, (-46.25, 9.7, -23.4), (-52.6, 9.7, 23.2), n=15)       # w poprzek uliczki, między latarniami
    girlanda(s, (39.0, 9.7, -23.4), (61.6, 9.7, 22.6), n=15)
    detale_miasta(s, rnd)
    for i, (x, z, k) in enumerate(((-64, 34, 1.0), (-18.5, -36.0, 0.7), (18.5, -36.0, 0.7), (-10, -47.5, 0.8), (12, -47.5, 0.8),
                                   (40.5, -46.5, 0.8), (60, -47, 0.9), (-30, 47.5, 0.9), (-60, 47.5, 0.9), (22, 47.5, 0.9), (59, 47.5, 1.0),
                                   (58, 34, 0.9), (-112, 0, 0.9), (-47, -46.5, 0.8))):
        drzewo(s, x, z, k, i)
    for i, (x, z, kw) in enumerate(((-17.0, 27.0, "roz"), (17.5, 27.5, "zolty"), (-67.0, 24.0, None), (60.0, -24.0, "czerwien"), (60.0, 24.0, None),
                                   (-93.0, -24.0, "zolty"), (-93.0, 25.0, "roz"), (-46.0, -24.5, None), (13.0, -40.0, "roz"), (-13.0, -40.0, "zolty"),
                                   (-98.0, 46.0, "biel"), (34.0, 46.0, "roz"), (66.5, -47.0, None), (66.5, 47.0, "zolty"), (-114.0, -24.0, None),
                                   (-114.0, 26.0, "roz"))):
        krzak(s, x, z, 1.0 + 0.15 * (i % 3), kw)
    for x, y, z, k in ((-90, 128, -150, 1.0), (30, 138, -190, 1.3), (150, 122, -110, 0.9), (-190, 134, 20, 1.1), (110, 142, 170, 1.2),
                       (-60, 130, 190, 1.0), (200, 136, 40, 1.2), (-210, 140, -90, 1.3), (-20, 150, 240, 1.4), (150, 146, -210, 1.2)):
        chmura3d(s, x, y, z, k)


UJECIA = (("a_calosc", (96.0, 96.0, -118.0), (-18.0, 0.0, 8.0), 24),
          ("b_uliczka", (-40.0, 9.0, 6.0), (30.0, 12.0, -14.0), 22),
          ("c_plac_portal", (6.0, 12.0, 30.0), (-6.0, 12.0, -34.0), 22),
          ("d_sklep_kuznia", (22.0, 10.0, 16.0), (42.0, 15.0, -32.0), 22),
          ("e_zagroda_studnia", (-52.0, 20.0, 34.0), (-74.0, 6.0, -26.0), 22),
          ("f_brama_lesna", (26.0, 10.0, 14.0), (66.0, 10.0, 2.0), 22),
          ("g_bramy_pd", (22.0, 14.0, -12.0), (22.0, 12.0, 38.0), 22),
          ("h_karczma", (-22.0, 9.0, 8.0), (-34.0, 12.0, -34.0), 22),
          ("i_plac_handlarza", (-22.0, 11.0, 6.0), (-40.0, 5.0, 32.0), 22),
          ("j_z_poludnia", (-70.0, 110.0, 150.0), (-10.0, 0.0, 0.0), 24),
          ("k_plan", (-15.0, 330.0, 12.0), (-15.0, 0.0, 10.0), 35))


def main():
    s = Scena(KONTENER, paleta=PALETA)
    with s.uklad(pos=PRZESUNIECIE):
        miasto(s)
    s.obrysy = []                                                      # bez Highlightów (limit 31 w silniku)
    s.zapisz(os.path.join(TU, "czesci.json"))
    px, py, pz = PRZESUNIECIE
    with open(os.path.join(TU, "ujecia.json"), "w", encoding="utf-8") as f:
        json.dump([[n, [px + k[0], py + k[1], pz + k[2]], [px + c[0], py + c[1], pz + c[2]], fov, None] for n, k, c, fov in UJECIA], f)
    st = s.statystyki()
    print("ok: %d części, %d grup" % (st["czesci"], len(st["grupy"])))
    print("zakres:", st["zakres"])
    gl = {}
    for g, n in st["grupy"].items():
        k = g.split("/")[2] if g.count("/") >= 2 else g
        gl[k] = gl.get(k, 0) + n
    print("grupy:", ", ".join("%s %d" % kv for kv in sorted(gl.items(), key=lambda kv: -kv[1])))
    uw = s.sprawdz(min_y=PRZESUNIECIE[1] - 6)
    print("uwag kontroli: %d" % len(uw))
    for u in uw[:12]:
        print("  -", u)


if __name__ == "__main__":
    main()
