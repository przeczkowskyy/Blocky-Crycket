# -*- coding: utf-8 -*-
"""HOURGLASS GUARDIAN (Strażnik Klepsydry) — strażnik krainy Pustynia, Hourglass Ring 65. SZKIC, wersja 2 (groźna).

Sylwetka: zgarbiony kolos z ciosanych bloków piaskowca, szeroki u góry i wcięty w pasie (sam ma kształt klepsydry).
Barki to schodkowe piramidy (na lewej ułamany obelisk, prawa pęknięta, sypie się z niej piasek), przedramiona jak
pylony rozszerzone ku pięściom, mała wysunięta głowa z ciężkim łukiem brwiowym i wąskimi świecącymi oczami, za nią
wachlarz połamanych obelisków. W otwartej piersi, za kamiennymi żebrami, klepsydra ze świecącym piaskiem.

Kości (jak w wersji 1): Root > Cialo > {Piers > {Klepsydra, Glowa > Korona, RamieL > PrzedramieL > DlonL, (P)},
NogaL > StopaL, (P)}. Klepsydra obraca się wokół własnego środka (zmiana fazy walki).
"""
import math

from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "straznik_klepsydry", "Hourglass Guardian", "Realm guardian · plays with time"
PALETA = {"skala": "A8602F", "skala_jasna": "D68F4A", "skala_ciemna": "5A3230", "bazalt": "3B2630", "nalot": "F6CE86", "szczelina": "1E1218",
          "zar": "FF7A0A", "zar_jasny": "FFD75A", "zloto": "E8A820", "turkus": "149C92", "szklo": "7CCBC0"}
KL = (0.0, 7.45, 1.15)


def blok(p, nazwa, pos, size, kolor, rot=(0, 0, 0), f=0.13, mat="matowy"):
    p.blok(nazwa, pos, size, kolor, mat, rot=rot, faza=f)


def pylon(p, nazwa, pos, size, gora, kolor, rot=(0, 0, 0), przes=(0, 0), f=0.13, mat="matowy"):
    """Blok ścięty: size = podstawa X × wysokość × podstawa Z, gora = (X, Z) u góry."""
    p.ostroslup(nazwa, pos, size, kolor, mat, rot=rot, gora=gora, przes_gory=przes, faza=f)


def rysa(p, pkt, kolor="szczelina", gr=0.09, mat="matowy"):
    p.rura("Rysa", pkt, [gr * 0.45] + [gr] * (len(pkt) - 2) + [gr * 0.45], kolor, mat, segm=4, gest=1)


def obelisk(p, pos, rot, sz, dl, kolor, ulamany=None):
    """Kamienny promień rosnący w +Y: cały ma złoty szpic, ułamany skośny, ciemny przełom."""
    with p.uklad(pos=pos, obrot=rot), p.uklad(obrot=(0, 45, 0)):
        g = sz * 0.62
        if ulamany is None:
            pylon(p, "Obelisk", (0, dl * 0.4, 0), (sz, dl * 0.8, sz), (g, g), kolor, f=0.05)
            pylon(p, "Obelisk szpic", (0, dl * 0.9, 0), (g * 1.06, dl * 0.2, g * 1.06), (0, 0), "zloto", f=0.0, mat="zwykly")
        else:
            pylon(p, "Obelisk", (0, dl / 2, 0), (sz, dl, sz), (g, g), kolor, f=0.05)
            pylon(p, "Obelisk przelom", (ulamany * g * 0.1, dl + 0.1, 0), (g * 0.96, 0.42, g * 0.96), (g * 0.2, g * 0.5), "skala_ciemna", przes=(ulamany * g * 0.36, 0), f=0.0)


def struga(p, pasma, kolor, mat="matowy"):
    """Sypiący się piasek: cienkie pasma różnej długości, pod każdym kilka spadających ziaren. pasma: ((punkty, promień), …)."""
    for i, (pk, r) in enumerate(pasma):
        p.rura("Piasek struga", pk, [r * 0.8] + [r] * (len(pk) - 2) + [r * 0.35], kolor, mat, segm=5, gest=1)
        x, y, z = pk[-1]
        for j, (dx, dy) in enumerate(((0.07, -0.28), (-0.06, -0.58))):
            blok(p, "Piasek ziarno", (x + dx, y + dy, z), (0.16 - 0.04 * j,) * 3, kolor, rot=(20, 35 + 40 * i, 45), f=0.0, mat=mat)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 4.2, 0), dl=1.0)
    p.kosc("Piers", "Cialo", (0, 5.1, 0), dl=1.2)
    p.kosc("Klepsydra", "Piers", KL, dl=0.8)
    p.kosc("Glowa", "Piers", (0, 9.7, 0.9), dl=0.8)
    p.kosc("Korona", "Glowa", (0, 10.9, 0.7), dl=0.8)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Piers", lu((3.2, 9.0, 0), zn), dl=0.8)
        p.kosc("Przedramie" + s, "Ramie" + s, lu((4.55, 6.75, 0.1), zn), dl=0.8)
        p.kosc("Dlon" + s, "Przedramie" + s, lu((4.75, 3.95, 0.45), zn), dl=0.6)
        p.kosc("Noga" + s, "Cialo", lu((1.35, 3.9, 0), zn), dl=0.8)
        p.kosc("Stopa" + s, "Noga" + s, lu((1.75, 1.2, 0.1), zn), dl=0.6)
    _nogi(p)
    _piers(p)
    _klepsydra(p)
    _glowa(p)
    _korona(p)
    _rece(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Piers", (0, 7.4, 2.4))
    p.zaczep_w("KoronaAttachment", "Korona", (0, 12.4, 0.4))
    return p


def _nogi(p):
    with p.model("Cialo"):
        pylon(p, "Biodra", (0, 4.35, 0), (4.1, 1.35, 2.9), (2.9, 2.3), "skala")
        # fartuch jak brama świątyni: dwa stopnie, złota listwa i turkusowe oko
        pylon(p, "Fartuch", (0, 3.35, 1.42), (1.75, 2.5, 0.5), (1.35, 0.42), "skala_jasna", rot=(-4, 0, 0), f=0.1)
        blok(p, "Fartuch listwa", (0, 4.5, 1.5), (1.95, 0.34, 0.62), "zloto", f=0.08, mat="zwykly")
        blok(p, "Fartuch znak", (0, 3.3, 1.72), (0.5, 0.5, 0.14), "turkus", rot=(-4, 0, 45), f=0.05, mat="polysk")
        for s, zn in STRONY:
            pylon(p, "Plyta biodra", lu((2.0, 3.85, 0.0), zn), (0.55, 1.7, 2.3), (0.5, 1.8), "skala_ciemna", rot=(0, 0, zn * 9))
    for s, zn in STRONY:
        with p.model("Noga" + s):
            pylon(p, "Udo", lu((1.42, 3.2, 0), zn), (1.95, 1.8, 2.15), (1.7, 1.9), "skala_ciemna", rot=(0, 0, zn * 6))
            pylon(p, "Golen", lu((1.72, 1.75, 0.05), zn), (2.3, 1.7, 2.4), (1.75, 1.85), "skala")
            blok(p, "Kolano", lu((1.6, 2.62, 1.0), zn), (1.35, 0.85, 0.6), "skala_jasna", rot=(-10, 0, zn * 4))
            x = 1.72
            rysa(p, [lu(v, zn) for v in ((x + 0.35, 2.1, 1.08), (x + 0.6, 1.75, 1.13), (x + 0.3, 1.45, 1.17), (x + 0.5, 1.1, 1.22))])
        with p.model("Stopa" + s):
            pylon(p, "Stopa", lu((1.85, 0.5, 0.3), zn), (2.75, 1.0, 3.3), (2.35, 2.7), "skala_ciemna", przes=(0, -0.15))
            for i, dx in enumerate((-0.86, 0.0, 0.86)):
                pylon(p, "Palec stopy", lu((1.85 + dx, 0.36, 1.95 - 0.14 * abs(i - 1)), zn), (0.78, 0.72, 0.9), (0.62, 0.55), "skala_jasna", przes=(0, -0.12), f=0.09)


def _piers(p):
    with p.model("Piers"):
        blok(p, "Pas", (0, 5.25, 0), (2.7, 0.9, 2.0), "bazalt")
        pylon(p, "Plecy", (0, 7.7, -1.0), (3.2, 4.2, 1.5), (6.0, 2.0), "skala_ciemna", f=0.2)
        blok(p, "Wneka", (0, 7.45, -0.12), (3.1, 3.7, 0.4), "szczelina", f=0.0)
        pylon(p, "Prog", (0, 5.85, 0.45), (2.6, 0.75, 2.5), (3.2, 2.9), "skala")
        for s, zn in STRONY:
            # bok tułowia: wąski w pasie, szeroki pod barkiem, z dwóch przesuniętych bloków
            pylon(p, "Bok dol", lu((1.78, 6.7, 0.1), zn), (0.75, 1.75, 2.5), (1.25, 2.9), "skala", przes=(zn * 0.28, 0))
            pylon(p, "Bok gora", lu((2.2, 8.2, 0.15), zn), (1.35, 1.6, 3.0), (2.2, 3.3), "skala", przes=(zn * 0.42, 0.05), rot=(0, 0, zn * -2))
            # płyta piersiowa i żebra zamykające klepsydrę jak klatka
            pylon(p, "Plyta piersi", lu((1.62, 9.0, 1.75), zn), (2.1, 1.15, 0.7), (2.75, 0.8), "skala_jasna", rot=(8, zn * 12, zn * 9), przes=(zn * 0.15, 0))
            for y, r, dl in ((8.2, -6, 0.72), (7.4, -2, 0.86), (6.6, 5, 0.72)):
                blok(p, "Zebro", lu((1.78, y, 1.72), zn), (0.75, 0.42, 0.8), "skala_jasna", rot=(0, zn * 30, zn * r), f=0.09)
                pylon(p, "Zebro kolec", lu((1.32, y - 0.04, 2.24), zn), (0.4, dl, 0.46), (0.14, 0.2), "skala_jasna", rot=(0, zn * 14, zn * (90 + r)), f=0.06)
            rysa(p, [lu(v, zn) for v in ((2.65, 8.8, 1.83), (3.0, 8.35, 1.78), (2.6, 8.0, 1.75), (2.85, 7.55, 1.66))], "zar" if zn > 0 else "szczelina", 0.1, "swiecacy" if zn > 0 else "matowy")
            rysa(p, [(zn * 0.9, 9.3, -2.02), (zn * 1.5, 8.5, -2.0), (zn * 0.8, 7.8, -1.95), (zn * 1.3, 7.0, -1.86)])
        blok(p, "Belka barkow", (0, 9.65, -0.25), (5.4, 0.95, 2.9), "skala", f=0.18)
        blok(p, "Kolnierz", (0, 9.75, 1.15), (2.6, 0.7, 0.7), "bazalt", rot=(12, 0, 0))
        p.miekki("Nalot kark", (0, 10.08, -0.85), (3.6, 0.5, 1.5), "nalot", kw=0.3, segm=2)
        # piasek ucieka z progu po fartuchu
        struga(p, (([(-0.45, 6.15, 1.7), (-0.47, 5.8, 1.95), (-0.47, 5.2, 1.98)], 0.1), ([(0.05, 6.15, 1.72), (0.05, 5.75, 1.98), (0.05, 4.95, 2.0)], 0.15),
                   ([(0.5, 6.15, 1.7), (0.52, 5.8, 1.95), (0.52, 5.4, 1.98)], 0.11)), "zar", "swiecacy")
        p.miekki("Piasek prog", (0.1, 6.22, 1.25), (2.0, 0.42, 1.1), "zar", "swiecacy", kw=0.2, segm=2)


def _klepsydra(p):
    c = KL
    with p.model("Klepsydra"):
        H = 1.36                                                # połowa wysokości szkła
        for zn in (1, -1):
            blok(p, "Oprawa", (c[0], c[1] + zn * (H + 0.17), c[2]), (2.35, 0.34, 1.8), "bazalt", f=0.09)
            p.toczony("Oprawa zloto", (c[0], c[1] + zn * (H - 0.02), c[2]), [(0.7, -0.1), (1.04, -0.1), (1.04, 0.1), (0.7, 0.1)], "zloto", "zwykly", segm=12)
        p.toczony("Szklo gora", c, [(0.7, 0.55), (0.92, 0.92), (0.86, 1.3), (0, 1.32)], "szklo", "polysk", segm=12)
        p.toczony("Piasek gora", c, [(0.15, 0.0), (0.3, 0.2), (0.7, 0.55), (0, 0.7)], "zar", "swiecacy", segm=12)
        p.toczony("Szklo dol", c, [(0.94, -0.78), (0.7, -0.48), (0.32, -0.2), (0.15, 0.0)], "szklo", "polysk", segm=12)
        p.toczony("Piasek dol", c, [(0, -1.32), (0.87, -1.3), (0.96, -0.96), (0.94, -0.76), (0, -0.58)], "zar", "swiecacy", segm=12)
        p.toczony("Pierscien", c, [(0.14, -0.12), (0.34, -0.09), (0.34, 0.09), (0.14, 0.12)], "zloto", "zwykly", segm=10)
        p.kula("Blysk", (c[0] - 0.36, c[1] + 0.96, c[2] + 0.8), (0.16, 0.34, 0.1), "FFFFFF", "swiecacy", rot=(0, -24, 0), segm=6)


def _glowa(p):
    with p.model("Glowa"):
        pylon(p, "Czaszka", (0, 10.75, 1.45), (1.95, 1.35, 1.8), (1.65, 1.45), "skala", przes=(0, -0.08), f=0.16)
        blok(p, "Oczodol", (0, 10.7, 2.3), (1.7, 0.6, 0.26), "szczelina", f=0.0)
        pylon(p, "Nos", (0, 10.4, 2.5), (0.5, 0.85, 0.46), (0.3, 0.26), "skala_jasna", przes=(0, -0.06), f=0.07)
        pylon(p, "Szczeka", (0, 9.85, 1.75), (1.35, 0.85, 1.5), (1.85, 1.75), "skala_ciemna", f=0.13)
        blok(p, "Usta", (0, 10.12, 2.56), (1.3, 0.14, 0.16), "szczelina", f=0.0)
        for x in (-0.46, -0.15, 0.17, 0.47):
            pylon(p, "Zab", (x, 10.17, 2.66), (0.25, 0.26 if abs(x) < 0.3 else 0.36, 0.16), (0.14, 0.1), "nalot", f=0.0)
        pylon(p, "Broda faraona", (0, 9.25, 2.35), (0.36, 0.95, 0.4), (0.56, 0.5), "bazalt", rot=(-10, 0, 0), f=0.07)
        blok(p, "Broda obrecz", (0, 9.5, 2.42), (0.6, 0.16, 0.56), "zloto", rot=(-10, 0, 0), f=0.04, mat="zwykly")
        for s, zn in STRONY:
            # wąskie świecące oczy opadające do środka i ciężka brew nad nimi
            pylon(p, "Oko " + s, lu((0.47, 10.72, 2.45), zn), (0.76, 0.34, 0.14), (0.56, 0.12), "zar", rot=(0, zn * 8, zn * 15), przes=(zn * 0.06, 0), f=0.0, mat="swiecacy")
            blok(p, "Oko srodek " + s, lu((0.45, 10.7, 2.5), zn), (0.3, 0.12, 0.1), "FFF3B8", rot=(0, zn * 8, zn * 15), f=0.0, mat="swiecacy")
            pylon(p, "Brew", lu((0.56, 11.12, 2.34), zn), (1.4, 0.5, 0.95), (1.25, 0.6), "skala_jasna", rot=(4, zn * 10, zn * 17), przes=(0, -0.1), f=0.1)
            blok(p, "Policzek", lu((0.82, 10.32, 2.2), zn), (0.5, 0.5, 0.5), "skala_jasna", rot=(0, zn * 20, zn * 12), f=0.09)
            # kamienna chusta po bokach głowy
            pylon(p, "Chusta", lu((1.28, 10.45, 1.1), zn), (0.62, 2.1, 1.5), (0.4, 1.1), "skala_ciemna", rot=(0, zn * -6, zn * 12), f=0.1)
            for y in (9.85, 10.45):
                blok(p, "Chusta pas", lu((1.36 - (y - 10.45) * 0.2, y, 1.16), zn), (0.64, 0.2, 1.52 - (y - 9.85) * 0.2), "turkus", rot=(0, zn * -6, zn * 12), f=0.05, mat="zwykly")
        blok(p, "Czolo", (0, 11.42, 1.75), (1.9, 0.34, 1.35), "zloto", f=0.08, mat="zwykly")
        blok(p, "Czolo znak", (0, 11.42, 2.45), (0.42, 0.42, 0.2), "turkus", rot=(0, 0, 45), f=0.05, mat="polysk")


def _korona(p):
    with p.model("Korona"):
        pylon(p, "Trzon korony", (0, 11.05, 0.35), (2.5, 1.1, 0.75), (1.7, 0.6), "bazalt")
        for a, sz, dl, ul in ((-70, 0.62, 2.0, None), (-36, 0.7, 1.45, 1), (0, 0.84, 1.4, -1), (36, 0.7, 2.05, None), (70, 0.62, 1.3, 1)):
            b = math.radians(a)
            obelisk(p, (-0.75 * math.sin(b), 10.95 + 0.4 * math.cos(b), 0.35), (-6, 0, a), sz, dl, "skala_jasna", ul)


def _rece(p):
    for s, zn in STRONY:
        lewa = zn > 0
        with p.model("Ramie" + s):
            # bark = schodkowa piramida przechylona na zewnątrz
            with p.uklad(pos=lu((4.15, 9.1, 0.0), zn), obrot=(0, 0, -zn * 9)):
                pylon(p, "Bark", (0, 0, 0), (3.3, 1.6, 3.5), (2.9, 3.1), "skala", f=0.18)
                blok(p, "Bark listwa", (0, -0.72, 0), (3.5, 0.34, 3.7), "skala_jasna", f=0.1)
                pylon(p, "Bark stopien", (0, 1.1, 0), (2.35, 0.7, 2.5), (2.1, 2.25), "skala_jasna", f=0.12)
                if lewa:
                    pylon(p, "Bark stopien", (0, 1.7, 0), (1.5, 0.6, 1.6), (1.3, 1.4), "skala", f=0.1)
                    obelisk(p, (0, 1.9, 0), (0, 0, -4), 0.9, 1.15, "skala_jasna", 1)
                else:
                    # pęknięty szczyt: odłamane bloki i piasek wysypujący się z wnętrza
                    pylon(p, "Bark odlamek", (0.45, 1.6, -0.35), (0.95, 0.6, 1.1), (0.5, 0.8), "skala", rot=(6, 24, 12), f=0.09)
                    blok(p, "Bark odlamek", (-0.7, 1.55, 0.5), (0.55, 0.45, 0.6), "skala_ciemna", rot=(14, 32, -18), f=0.08)
                    p.miekki("Bark piasek", (-0.3, 1.42, 0.45), (1.8, 0.6, 1.7), "nalot", kw=0.2, segm=3)
                    p.miekki("Bark osyp", (-0.4, 0.75, 1.62), (1.5, 1.5, 0.5), "nalot", rot=(-10, 0, 6), kw=0.1, segm=3)
                    struga(p, (([(-0.8, 0.6, 1.8), (-0.82, 0.0, 1.95), (-0.82, -0.7, 1.96)], 0.07), ([(-0.42, 0.3, 1.82), (-0.42, -0.4, 1.96), (-0.42, -1.4, 1.97)], 0.11),
                               ([(0.02, 0.6, 1.8), (0.02, 0.0, 1.94), (0.02, -0.5, 1.95)], 0.07)), "nalot")
                p.miekki("Nalot bark", (zn * -0.95, 0.82, 0.6), (1.0, 0.32, 1.7), "nalot", kw=0.3, segm=2)
                rysa(p, [(zn * 0.5, 0.55, 1.62), (zn * 0.15, 0.2, 1.72), (zn * 0.6, -0.15, 1.74), (zn * 0.3, -0.5, 1.78)])
            pylon(p, "Ramie", lu((4.4, 7.45, 0.05), zn), (1.5, 1.9, 1.6), (1.7, 1.8), "bazalt", rot=(0, 0, zn * 5))
        with p.model("Przedramie" + s):
            # pylon rozszerzony ku pięści
            blok(p, "Lokiec", lu((4.6, 6.75, 0.0), zn), (1.85, 0.8, 1.95), "skala_ciemna", rot=(0, 0, zn * 4))
            pylon(p, "Przedramie", lu((4.72, 5.35, 0.3), zn), (2.75, 2.5, 2.85), (1.9, 2.0), "skala", rot=(-6, 0, zn * 3), f=0.18)
            blok(p, "Przedramie listwa", lu((4.75, 4.3, 0.42), zn), (2.95, 0.36, 3.05), "zloto" if lewa else "skala_jasna", rot=(-6, 0, zn * 3), f=0.09, mat="zwykly")
            pylon(p, "Przedramie plyta", lu((4.72, 5.5, 1.55), zn), (1.5, 1.6, 0.4), (1.05, 0.36), "skala_jasna", rot=(-16, 0, zn * 3), f=0.1)
            rysa(p, [lu(v, zn) for v in ((4.6, 6.1, 1.62), (4.95, 5.7, 1.73), (4.5, 5.35, 1.83), (4.8, 4.9, 1.95))], "zar", 0.1, "swiecacy")
        with p.model("Dlon" + s):
            pylon(p, "Piesc", lu((4.78, 2.95, 0.6), zn), (2.35, 2.0, 2.4), (2.6, 2.6), "skala_ciemna", rot=(-4, 0, zn * 3), f=0.2)
            for i, dx in enumerate((-0.87, -0.29, 0.29, 0.87)):
                pylon(p, "Knykiec", lu((4.8 + dx, 3.05 - 0.05 * abs(i - 1.5), 1.9), zn), (0.54, 1.15, 0.62), (0.52, 0.5), "skala_jasna", rot=(-6, 0, zn * 3), f=0.08)
                blok(p, "Palec", lu((4.78 + dx, 2.18, 1.55), zn), (0.52, 0.6, 1.0), "skala", rot=(6, 0, zn * 3), f=0.08)
            blok(p, "Kciuk", lu((3.5, 2.9, 1.2), zn), (0.6, 1.15, 0.85), "skala_jasna", rot=(-12, 0, zn * -10), f=0.1)
