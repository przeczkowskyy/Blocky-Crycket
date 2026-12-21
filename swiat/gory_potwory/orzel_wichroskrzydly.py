# -*- coding: utf-8 -*-
"""GALEWING EAGLE (Orzeł Wichroskrzydły) — Mag, Windy Pass 77–83. SZKIC 1.

Zastępuje Windcairna (Paweł 21.12: lewitujący stos w wirze za bardzo przypomina Sandwhirla z Pustyni). Zbudowany od zera
z brył Gór (`granit.py`). Sylwetka: PŁASZCZ. Ptak siedzi wyprostowany, skrzydła z płyt łupka wiszą po bokach do samej
ziemi jak peleryna, lotki kończą się soplami. Łeb ze śniegu, ciemna przepaska na oczach, hakowaty dziób z brązu.
Na szyi sznur z chorągiewkami przełęczy, na brzuchu spirala krainy.

Kości: Root > Cialo > {Glowa > Czub, SkrzydloL > LotkiL, SkrzydloP > LotkiP, Ogon, NogaL, NogaP, Szal}.
"""
import math

from swiat.gory_potwory.granit import GRANIT, LEZACY, czapa, dachowka, glaz, lupek, runa, slepia, sopel
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "orzel_wichroskrzydly", "Galewing Eagle", "Mage · slows and stuns"
PALETA = dict(GRANIT, flaga_zolta="F2B92E", flaga_zielona="4FA36A")
BARK = (1.5, 4.35, -0.15)                                    # staw skrzydła (lewego)
TULOW = ((0, 2.75, -0.1), (3.0, 3.5, 2.9))


def zbuduj(klipy=True):
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 2.2, 0), dl=1.4)
    p.kosc("Glowa", "Cialo", (0, 4.3, 0.3), dl=0.9)
    p.kosc("Czub", "Glowa", (0, 5.85, -0.2), dl=0.5)
    p.kosc("Ogon", "Cialo", (0, 1.6, -1.3), dl=0.6)
    p.kosc("Szal", "Cialo", (0, 3.95, 1.25), dl=0.4)
    for s, zn in STRONY:
        p.kosc("Skrzydlo" + s, "Cialo", lu(BARK, zn), dl=1.2)
        p.kosc("Lotki" + s, "Skrzydlo" + s, lu((BARK[0] + 0.75, BARK[1] - 2.0, BARK[2] - 0.3), zn), dl=1.0)
        p.kosc("Noga" + s, "Cialo", lu((0.8, 1.35, 0.3), zn), dl=0.6)
    _tulow(p)
    _leb(p)
    for s, zn in STRONY:
        _skrzydlo(p, s, zn)
        _noga(p, s, zn)
    if klipy:
        try:
            from swiat.gory_potwory.klipy import orzel_wichroskrzydly as kl
            kl.dodaj(p)
        except ImportError:                                  # szkic bez klipów
            pass
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 5.0, 2.0))
    p.zaczep_w("PiersAttachment", "Cialo", (0, 3.2, 1.6))
    p.zaczep_w("PociskAttachment", "Cialo", (0, 3.6, 2.6))          # stąd lecą pióra-sople
    p.zaczep_w("SkrzydloAttachment", "LotkiL", (BARK[0] + 1.5, 1.0, BARK[2] - 0.4))
    return p


def _tulow(p):
    with p.model("Cialo"):
        glaz(p, "Tulow", TULOW[0], TULOW[1], "granit_ciemny", 11, 7, ostrosc=0.08)
        # pierś: trzy rzędy łupkowych piór, od śniegu pod szyją do granitu na brzuchu
        i = 0
        for wzn, katy, kolor, wys in ((34, (-30, 0, 30), "snieg", 0.95), (12, (-45, -15, 15, 45), "snieg_cien", 1.0), (-10, (-30, 0, 30), "granit_jasny", 1.0)):
            for az in katy:
                dachowka(p, "Pioro piersi", TULOW, az, wzn, (0.95, 0.16, wys), kolor, 20 + i, uniesienie=14)
                i += 1
        runa(p, (0, 1.75, 1.22), (-22, 0, 0), 0.4, gr=0.075)
        # plecy: gonty z łupka, na karku śnieg
        j = 0
        for wzn, katy, kolor in ((38, (150, 180, 210), "snieg_cien"), (14, (135, 165, 195, 225), "granit"), (-10, (150, 180, 210), "granit_jasny")):
            for az in katy:
                dachowka(p, "Pioro plecow", TULOW, az, wzn, (1.0, 0.16, 1.05), kolor, 40 + j, uniesienie=14)
                j += 1
        for zn in (1, -1):
            czapa(p, "Snieg bark", (zn * 1.5, 4.55, -0.2), (1.5, 0.5, 1.7), 0.3)
    with p.model("Ogon"):
        for x, ry, k, z in ((0, 0, "granit_ciemny", 51), (0.62, 22, "bazalt", 52), (-0.62, -22, "bazalt", 53)):
            lupek(p, "Sterowka", (x, 0.95, -1.95 + abs(x) * 0.25), (0.85, 0.15, 2.0), k, z, 6, rot=(-34, ry, 0))
    with p.model("Szal"):
        p.rura("Sznur", [(1.22 * math.sin(math.radians(a)), 4.12 + 0.12 * math.cos(math.radians(a)), 0.25 + 1.15 * math.cos(math.radians(a)))
                         for a in range(0, 360, 40)], 0.13, "sznur", "matowy", segm=5, gest=2, zamk=True)
        for x, kolor, y in ((-0.62, "flaga_zolta", 3.62), (0.0, "sznur", 3.5), (0.62, "flaga_zielona", 3.62)):
            lupek(p, "Choragiewka", (x, y, 1.5 - abs(x) * 0.22), (0.6, 0.08, 0.66), kolor, 7, 3, rot=(90, 0, 180 if x else 0), skos=0.0)


def _leb(p):
    with p.model("Glowa"):
        glaz(p, "Leb", (0, 5.0, 0.45), (2.2, 2.0, 2.25), "snieg", 31, 6, ostrosc=0.07)
        glaz(p, "Przepaska", (0, 5.12, 1.12), (2.0, 0.62, 0.95), "bazalt", 32, 6, ostrosc=0.05)
        slepia(p, 0.5, 5.12, 1.6, 0.3, powieka="bazalt", pow_szer=2.2, pow_gl=0.2, kat=24)
        p.rura("Dziob", [(0, 4.78, 1.3), (0, 4.74, 1.95), (0, 4.5, 2.32), (0, 4.12, 2.26)], [0.5, 0.42, 0.28, 0.05], "braz", "zwykly", segm=6, gest=2)
        p.kula("Dziob nasada", (0, 4.86, 1.52), (0.8, 0.36, 0.6), "braz_ciemny", "zwykly", segm=6)
    with p.model("Czub"):
        for x, ry, dl, k, z in ((0, 0, 1.7, "granit_ciemny", 41), (0.5, 20, 1.35, "granit", 42), (-0.5, -20, 1.35, "granit", 43)):
            lupek(p, "Czub", (x, 5.95 - abs(x) * 0.2, -0.55), (0.6, 0.14, dl), k, z, 6, rot=(-50, ry, 0))


def _skrzydlo(p, s, zn):
    """Skrzydło wisi od barku w dół i lekko na zewnątrz: pokrywy, lotki drugiego rzędu, a na kości Lotki długie pióra z soplami."""
    def pioro(nazwa, x, y, z, dl, szer, kolor, ziarno):
        lupek(p, nazwa, (zn * x, y, z), (dl, 0.16, szer), kolor, ziarno, 6, rot=(0, 0, 90))

    b = lu(BARK, zn)
    with p.model("Skrzydlo" + s):
        with p.uklad(pos=b, obrot=(0, -zn * 30, zn * 13)):
            glaz(p, "Bark", (zn * 0.3, -0.45, 0.05), (1.15, 1.7, 2.1), "granit_ciemny", 60 + (zn > 0), 6, ostrosc=0.08)
            for i, z in enumerate((0.6, -0.1, -0.8)):
                pioro("Pokrywa", 0.62, -1.05 - 0.08 * i, z, 1.5, 0.88, "granit" if i != 1 else "granit_jasny", 70 + i)
            for i, z in enumerate((0.72, 0.08, -0.56, -1.2)):
                pioro("Lotka", 0.8, -2.0 - 0.1 * i, z, 1.9, 0.8, "granit_ciemny" if i % 2 else "bazalt", 80 + i)
    with p.model("Lotki" + s):
        with p.uklad(pos=b, obrot=(0, -zn * 30, zn * 13)):
            for i, z in enumerate((0.42, -0.2, -0.82, -1.44)):
                y = -2.95 - 0.07 * i
                pioro("Lotka dluga", 0.98, y, z, 2.0, 0.66, "bazalt" if i % 2 else "granit_ciemny", 90 + i)
                sopel(p, "Sopel lotki", (zn * 0.98, y - 0.95, z), 0.3, 0.45)


def _noga(p, s, zn):
    with p.model("Noga" + s):
        glaz(p, "Portki", lu((0.8, 1.1, 0.3), zn), (1.25, 1.4, 1.35), "snieg_cien", 100 + (zn > 0), 5)
        glaz(p, "Stopa", lu((0.8, 0.2, 0.75), zn), (0.95, 0.4, 1.2), "braz", 102 + (zn > 0), 5, profil=LEZACY, mat="zwykly")
        for dx in (-0.32, 0, 0.32):
            p.stozek("Szpon", lu((0.8 + dx, 0.14, 1.42), zn), (0.24, 0.5, 0.24), "bazalt", "zwykly", rot=(100, 0, 0), segm=5, faza=0.0)
