# -*- coding: utf-8 -*-
"""BELLHORN RAM (Baran Dzwonnik) — Wojownik, Bell Meadows 65–71. SZKIC.

Zbudowany od zera z brył Gór (`granit.py`), bez układów z Pustyni. Sylwetka: TARAN. Ciężki przód, łeb opuszczony do
ziemi, na czole jasna płyta do bicia. Tułów to dwa głazy, runo z kamiennych loków, śnieg na grzbiecie (bez zieleni — Paweł 20.12). Rogi-ślimaki są
spiralą (znak krainy) z trzema obręczami z brązu. Pod szyją pęknięty dzwon na czerwonej wstążce.

Kości: Root > Cialo > {Glowa > Dzwon, Ogon, NogaPrzodL, NogaPrzodP, NogaTylL, NogaTylP}.
"""
import math

from swiat.gory_potwory.granit import GRANIT, LEZACY, dzwon, glaz, lupek, runa, slepia
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "baran_dzwonnik", "Bellhorn Ram", "Warrior · charges and stuns"
PALETA = dict(GRANIT)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 2.6, -0.3), dl=1.2)
    p.kosc("Glowa", "Cialo", (0, 3.1, 1.7), dl=0.9)
    p.kosc("Dzwon", "Glowa", (0, 1.95, 2.45), dl=0.4)
    p.kosc("Ogon", "Cialo", (0, 3.1, -2.9), dl=0.4)
    for s, zn in STRONY:
        p.kosc("NogaPrzod" + s, "Cialo", lu((1.2, 1.9, 1.1), zn), dl=0.8)
        p.kosc("NogaTyl" + s, "Cialo", lu((1.3, 1.9, -1.9), zn), dl=0.8)
    _tulow(p)
    _leb(p)
    _nogi(p)
    from swiat.gory_potwory.klipy import baran_dzwonnik as klipy
    klipy.dodaj(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 3.3, 4.0))
    p.zaczep_w("DzwonAttachment", "Dzwon", (0, 0.7, 2.45))
    return p


def _tulow(p):
    with p.model("Cialo"):
        glaz(p, "Tulow", (0, 2.7, -0.6), (3.5, 2.6, 4.9), "granit_ciemny", 3, 7)
        glaz(p, "Kark", (0, 3.35, 0.95), (3.1, 2.4, 2.5), "granit", 4, 6, rot=(-12, 0, 0))
        # runo: kamienne loki w sześciu rzędach, wyżej na karku niż na zadzie; na szczycie grzbietu leży śnieg
        kol = ("granit_jasny", "granit", "granit_jasny", "granit_ciemny", "granit")
        i = 0
        for z, wys, katy in ((1.7, 3.5, (-75, -45, -15, 15, 45, 75)), (0.8, 3.45, (-60, -30, 0, 30, 60)), (-0.1, 3.2, (-75, -45, -15, 15, 45, 75)),
                             (-1.0, 3.05, (-60, -30, 0, 30, 60)), (-1.9, 2.95, (-75, -45, -15, 15, 45, 75)), (-2.8, 2.8, (-45, 0, 45))):
            for a in katy:
                x, y = 1.9 * math.sin(math.radians(a)), wys - 0.45 + 1.4 * math.cos(math.radians(a))
                w = 1.28 + 0.12 * ((i * 5) % 3)
                kolor = "snieg" if abs(a) <= 15 else "snieg_cien" if abs(a) == 30 and i % 2 else kol[(i * 3 + (1 if a < 0 else 0)) % 5]
                glaz(p, "Runo", (x, y, z), (w, w * 0.8, w), kolor, 60 + i, 6, rot=(0, 25 * (i % 3), a * 0.5), ostrosc=0.09)
                i += 1
        runa(p, (-1.62, 2.2, -0.75), (0, -90, 0), 0.4, gr=0.07)
    with p.model("Ogon"):
        glaz(p, "Ogon", (0, 3.1, -3.45), (0.85, 0.8, 0.8), "granit_jasny", 90, 5)


def _rog(p, zn):
    """Róg-ślimak: od czoła w tył, w dół i do przodu, coraz cieńszy i coraz dalej od łba; trzy obręcze z brązu."""
    n, pk, pr = 26, [], []
    for i in range(n + 1):
        t = i / float(n)
        a, R = math.radians(-25 + 425 * t), 1.4 - 0.85 * t
        pk.append((zn * (0.95 + 1.35 * t), 3.3 + R * math.cos(a), 2.4 - R * math.sin(a)))
        pr.append(0.58 - 0.44 * t)
    p.rura("Rog", pk, pr, "granit_jasny", "matowy", segm=6, gest=1)
    for i in (3, 9, 15):
        p.rura("Rog obrecz", [pk[i], pk[i + 1]], [pr[i] + 0.08] * 2, "braz", "zwykly", segm=6, gest=1)


def _leb(p):
    with p.model("Glowa"):
        glaz(p, "Leb", (0, 2.75, 2.8), (2.1, 2.2, 2.3), "bazalt", 21, 6, rot=(22, 0, 0), ostrosc=0.08)
        glaz(p, "Pysk", (0, 1.95, 3.7), (1.4, 1.25, 1.35), "granit_jasny", 22, 5, rot=(22, 0, 0))
        lupek(p, "Plyta czola", (0, 3.62, 3.25), (1.9, 0.5, 1.7), "granit_jasny", 23, 6, rot=(52, 0, 0))
        for zn in (1, -1):
            p.kula("Nozdrze", (zn * 0.3, 1.9, 4.32), (0.2, 0.26, 0.14), "szczelina", "matowy", segm=6)
            _rog(p, zn)
        slepia(p, 0.5, 2.78, 3.93, 0.32, powieka="bazalt", pow_szer=2.1, pow_gl=0.2)
        # czerwona wstążka na szyi, pod nią dzwon
        p.rura("Wstazka", [(1.2 * math.sin(math.radians(a)), 2.75 + 1.15 * math.cos(math.radians(a)), 1.85 + 0.25 * math.cos(math.radians(a)))
                           for a in range(0, 360, 40)], 0.14, "sznur", "matowy", segm=5, gest=2, zamk=True)
    with p.model("Dzwon"):
        p.rura("Wstazka dzwonu", [(0, 1.95, 2.3), (0, 1.75, 2.45)], [0.1, 0.1], "sznur", "matowy", segm=4, gest=1)
        p.rura("Kokarda", [(0.12, 1.8, 2.5), (0.5, 1.95, 2.55), (0.72, 1.6, 2.6)], [0.11, 0.1, 0.05], "sznur", "matowy", segm=4, gest=2)
        p.rura("Kokarda", [(-0.12, 1.8, 2.5), (-0.45, 1.9, 2.55), (-0.55, 1.45, 2.6)], [0.11, 0.1, 0.05], "sznur", "matowy", segm=4, gest=2)
        dzwon(p, "Dzwon", (0, 1.15, 2.45), 0.56)
        p.rura("Dzwon pekniecie", [(0.14, 1.45, 2.92), (0.2, 1.15, 3.0), (0.12, 0.85, 3.12), (0.18, 0.62, 3.22)], [0.03, 0.06, 0.07, 0.09], "lod", "swiecacy", segm=4, gest=1)


def _nogi(p):
    for s, zn in STRONY:
        with p.model("NogaPrzod" + s):
            glaz(p, "Noga", lu((1.2, 1.3, 1.15), zn), (1.35, 1.9, 1.5), "granit", 31 if zn > 0 else 33, 5)
            glaz(p, "Kopyto", lu((1.2, 0.32, 1.3), zn), (1.3, 0.64, 1.5), "bazalt", 32 if zn > 0 else 34, 5, profil=LEZACY)
        with p.model("NogaTyl" + s):
            glaz(p, "Udo", lu((1.3, 1.45, -1.9), zn), (1.55, 2.2, 1.9), "granit", 41 if zn > 0 else 43, 6)
            glaz(p, "Kopyto", lu((1.3, 0.32, -1.75), zn), (1.3, 0.64, 1.5), "bazalt", 42 if zn > 0 else 44, 5, profil=LEZACY)
