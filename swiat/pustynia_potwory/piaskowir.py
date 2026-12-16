# -*- coding: utf-8 -*-
"""SANDWHIRL (Piaskowir) — zwykły potwór Pustyni, Mag, Whirl Flats 51–57. SZKIC, wersja 3 (rodzina Strażnika).

Sylwetka: lej burzy piaskowej z ostrych, płaskich wstęg; w jego rozdartym środku wisi świecący rdzeń, wokół krąży
przerwany pierścień ruin i odłamki. Nad lejem pęknięta kamienna maska z wąskimi oczami, po bokach dwie oderwane
kamienne dłonie; w prawej kula rozgrzanego szkła.

Kości (bez zmian): Root > Cialo > {WirDol, WirGora, Krysztaly, Glowa > Czubek, RamieL > DlonL, RamieP > DlonP}. Wiry
i pierścień ruin (kość Krysztaly) kręcą się wokół własnej osi Y (klip „idle” = sam obrót kości).
"""
import math

from swiat.pustynia_potwory.kamien import KAMIEN, belka, blok, brwi, pylon, romb, rysa, slepia, tafla
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "piaskowir", "Sandwhirl", "Mage · burning glass"
PALETA = dict(KAMIEN, piach="CF8A42", piach_jasny="F6CE86", piach_ciemny="7C4529", szklo="FF6A14")
O = (0, 0, 0)
REKA = {"L": ((1.75, 3.15, 0.35), (2.75, 2.75, 1.05)), "P": ((1.75, 3.2, 0.35), (2.8, 3.75, 1.0))}


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 2.2, 0), dl=0.8)
    p.kosc("WirDol", "Cialo", (0, 1.0, 0), dl=0.6)
    p.kosc("WirGora", "Cialo", (0, 2.2, 0), dl=0.6)
    p.kosc("Krysztaly", "Cialo", (0, 2.0, 0), dl=0.5)
    p.kosc("Glowa", "Cialo", (0, 3.1, 0), dl=0.8)
    p.kosc("Czubek", "Glowa", (0, 4.8, 0), dl=0.6)
    for s, zn in STRONY:
        p.kosc("Ramie" + s, "Cialo", lu(REKA[s][0], zn), dl=0.4)
        p.kosc("Dlon" + s, "Ramie" + s, lu(REKA[s][1], zn), dl=0.3)
    with p.model("Cialo"):
        p.kula("Rdzen", (0, 2.6, 0), 1.2, "zar", "swiecacy", segm=12)
        p.toczony("Rdzen zar", O, [(0, 1.5), (0.75, 1.75), (0.4, 2.1), (0, 2.5)], "zar", "swiecacy", segm=10)
        for x, y, z, d, r in ((-0.36, 2.86, 0.42, 0.34, 20), (0.42, 2.5, 0.42, 0.4, 50), (-0.2, 2.2, 0.5, 0.28, 70)):      # skorupa pękła, zostały odłamki
            blok(p, "Rdzen skorupa", (x, y, z), (d, d * 0.8, 0.2), "kamien_ciemny", rot=(-r * 0.3, x * 80, r), f=0.04)
    with p.model("WirDol"):
        p.toczony("Lej dol", O, [(1.0, 0.0), (0.5, 0.22), (0.36, 0.6), (0.6, 1.2), (1.15, 1.85), (0, 1.8)], "piach_ciemny", segm=12)
        p.wstega("Wstega", O, 0.3, 2.0, 0.46, 1.5, 1.3, 0.62, 0.34, "piach", faza=0)
        p.wstega("Wstega jasna", O, 0.3, 2.0, 0.46, 1.5, 1.3, 0.5, 0.36, "piach_jasny", faza=180)
        p.wstega("Smuga", O, 0.35, 0.75, 1.15, 1.6, 0.45, 0.3, 0.24, "piach_jasny", faza=30)
        for az, d in ((35, 0.62), (110, 0.5), (200, 0.66), (300, 0.5)):      # gruz u podstawy
            a = math.radians(az)
            blok(p, "Gruz", (1.02 * math.sin(a), d * 0.3, 1.02 * math.cos(a)), (d, d * 0.7, d * 0.85), "kamien" if d > 0.6 else "kamien_ciemny", rot=(8, az + 20, 10), f=0.08)
    with p.model("WirGora"):
        # z przodu lej jest rozdarty (widać rdzeń): pasma mijają przód nisko i wysoko, a za rdzeniem jest ciemna ściana
        p.wstega("Wstega", O, 1.65, 3.5, 1.35, 2.15, 1.33, 0.62, 0.36, "piach", faza=-60, na_obrot=16)
        p.wstega("Wstega jasna", O, 1.6, 3.8, 1.3, 2.2, 1.35, 0.5, 0.38, "piach_jasny", faza=-35, na_obrot=16)
        p.wstega("Wstega ciemna", O, 2.1, 3.2, 1.15, 1.6, 0.6, 1.1, 0.3, "piach_ciemny", faza=80, na_obrot=16)
        p.wstega("Smuga", O, 2.5, 3.1, 2.0, 2.5, 0.42, 0.26, 0.2, "piach_jasny", faza=60)
    with p.model("Krysztaly"):
        with p.uklad(pos=(0, 1.15, 0), obrot=(10, 0, 9)):        # przerwany pierścień ruin
            for i in range(9):
                if i in (1, 4, 7):
                    continue
                with p.uklad(obrot=(0, 40 * i - 12, 0)):
                    blok(p, "Pierscien ruin", (0, 0, 1.95), (0.98, 0.46, 0.42), "kamien_jasny" if i % 3 == 0 else "kamien", rot=(0, 0, (i * 5) % 9 - 4), f=0.08)
                    if i in (0, 5):
                        blok(p, "Pierscien znak", (0, 0, 2.15), (0.56, 0.17, 0.12), "turkus", f=0.03, mat="zwykly")
        for az, y, R, d in ((-60, 1.95, 2.1, 0.34), (120, 3.0, 2.4, 0.42), (235, 2.7, 2.35, 0.4)):
            a = math.radians(az)
            pylon(p, "Odlamek", (R * math.sin(a), y, R * math.cos(a)), (d, d * 1.5, d * 0.8), (d * 0.4, d * 0.3), "kamien_ciemny", rot=(20, az, 35), f=0.05)
    _maska(p)
    _dlonie(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 3.9, 1.6))
    p.zaczep_w("PociskAttachment", "DlonP", (-2.8, 4.9, 1.0))
    from swiat.pustynia_potwory.klipy import piaskowir as klipy
    klipy.dodaj(p)
    p.ustaw_poze_renderu("idle", 0)
    return p


def _maska(p):
    M = [(-0.95, 1.3), (0.28, 1.34), (0.5, 0.94), (1.02, 0.86), (1.2, 0.05), (0.82, -0.9), (0.36, -1.45), (-0.36, -1.45), (-0.82, -0.9), (-1.2, 0.05)]
    with p.model("Glowa"):
        p.miekki("Klab piasku", (0, 4.75, 0.0), (2.0, 2.1, 1.6), "piach_ciemny", kw=0.4, segm=2)
        p.wstega("Wstega kark", O, 3.55, 4.25, 1.5, 1.2, 1.2, 0.4, 0.5, "piach", faza=30, na_obrot=14)
        with p.uklad(pos=(0, 4.8, 0.72), obrot=(6, 0, -3), skala=1.22):
            tafla(p, "Maska tyl", (0, 0, -0.3), M, [(0, 0.86), (0.32, 0.9)], "kamien_ciemny")
            tafla(p, "Maska", O, M, [(0, 0.97), (0.1, 1.0), (0.42, 0.97), (0.54, 0.87)], "kamien_jasny")
            blok(p, "Oczodol", (0, 0.2, 0.52), (1.72, 0.44, 0.14), "cien", f=0.0)
            slepia(p, 0.47, 0.19, 0.62, 0.68)
            brwi(p, 0.53, 0.58, 0.56, (1.12, 0.42, 0.62), "kamien")
            pylon(p, "Nos", (0, -0.12, 0.62), (0.4, 0.8, 0.34), (0.26, 0.2), "kamien", f=0.06)
            blok(p, "Usta", (0, -0.82, 0.54), (0.82, 0.26, 0.12), "cien", f=0.0)
            for x in (-0.24, 0.0, 0.24):
                blok(p, "Usta krata", (x, -0.82, 0.58), (0.1, 0.3, 0.12), "kamien_jasny", f=0.0)
            for zn in (1, -1):
                blok(p, "Policzek znak", (zn * 0.66, -0.28, 0.53), (0.46, 0.12, 0.12), "turkus", rot=(0, 0, zn * -14), f=0.03, mat="zwykly")
                pylon(p, "Ucho maski", (zn * 1.22, 0.1, 0.12), (0.3, 1.2, 0.5), (0.42, 0.4), "kamien_ciemny", rot=(0, 0, zn * -10), f=0.06)
            romb(p, "Czolo znak", (-0.28, 1.02, 0.54), 0.26)
            rysa(p, [(0.42, 0.98, 0.5), (0.22, 0.78, 0.56), (0.3, 0.5, 0.58)], "zar", 0.06, "swiecacy")
    with p.model("Czubek"):                                      # odłamany róg maski i okruchy unoszą się nad nią
        tafla(p, "Odlam maski", (0.98, 6.28, 1.0), [(-0.36, 0.3), (0.3, 0.2), (0.38, -0.3), (-0.2, -0.26)], [(0, 0.9), (0.1, 1.0), (0.4, 1.0), (0.5, 0.8)], "kamien_jasny", rot=(0, 0, -14))
        for x, y, z, d, r in ((0.1, 6.95, 0.7, 0.36, 30), (1.6, 6.75, 0.5, 0.28, 60)):
            blok(p, "Okruch", (x, y, z), (d, d * 0.8, d), "kamien", rot=(20, r, 25), f=0.05)


def _dlonie(p):
    for s, zn in STRONY:
        a, b = REKA[s]
        with p.model("Ramie" + s):
            for t, d in ((0.3, 0.42), (0.62, 0.32)):
                c = tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
                blok(p, "Okruch ramienia", lu((c[0] + 0.12, c[1] - 0.1, c[2]), zn), (d, d * 0.8, d), "kamien_ciemny", rot=(15, 40 * t, 25), f=0.06)
        with p.model("Dlon" + s), p.uklad(pos=lu(b, zn), obrot=(12, 0, -14) if zn > 0 else (0, 0, 0)):
            if zn > 0:                                           # lewa: otwarte kamienne szpony
                blok(p, "Nadgarstek", (0, -0.6, -0.02), (0.92, 0.28, 0.72), "zloto", f=0.06, mat="zwykly")
                pylon(p, "Dlon", (0, 0, 0), (0.95, 1.0, 0.6), (1.25, 0.62), "kamien")
                for x in (-0.43, 0.0, 0.43):
                    belka(p, "Palec", (x, 0.42, 0.05), (x * 1.2, 0.95, 0.28), 0.36, 0.34, "kamien_jasny", f=0.06)
                    belka(p, "Palec szpon", (x * 1.2, 0.86, 0.24), (x * 1.25, 1.3, 0.75), 0.33, 0.1, "kamien_jasny", f=0.0)
                belka(p, "Kciuk", (-0.45, -0.15, 0.1), (-0.95, 0.35, 0.5), 0.36, 0.16, "kamien_jasny", f=0.05)
            else:                                                # prawa: dłoń do góry, w niej rozgrzane szkło
                blok(p, "Nadgarstek", (0, -0.48, 0), (0.8, 0.26, 0.8), "zloto", f=0.06, mat="zwykly")
                pylon(p, "Dlon", (0, -0.08, 0), (0.85, 0.6, 0.85), (1.25, 1.2), "kamien")
                for az in (-62, 4, 66, 180):
                    q = math.radians(az)
                    u, w = math.sin(q), math.cos(q)
                    belka(p, "Palec", (0.5 * u, 0.1, 0.5 * w), (0.92 * u, 0.55, 0.92 * w), 0.36, 0.34, "kamien_jasny", f=0.06)
                    belka(p, "Palec szpon", (0.9 * u, 0.48, 0.9 * w), (0.8 * u, 1.05, 0.8 * w), 0.32, 0.1, "kamien_jasny", f=0.0)
                p.kula("Szklo", (0, 1.12, 0), 1.3, "szklo", "poswiata", segm=12)
                p.wstega("Szklo wstega", O, 0.8, 1.5, 0.66, 0.6, 0.8, 0.2, 0.14, "zar_jasny", "swiecacy", faza=-70, na_obrot=12)
                p.kula("Szklo blysk", (0.22, 1.5, 0.46), (0.28, 0.2, 0.1), "FFFFFF", "swiecacy", rot=(-35, 20, 0), segm=6)
