# -*- coding: utf-8 -*-
"""DRILLHORN NARWHAL (Narwal Wiertłoróg) — rzadki. SZKIC.

PŁYWA W LODZIE: kadłub wieloryba bez nóg, wynurzony z przerębla, z tyłu przez lód wystaje płetwa ogonowa. Róg to zgubione
wiertło wyprawy. Z daleka widać tylko płetwę tnącą lód. Kra wokół przerębla należy do modelu, więc potwór działa na każdej arenie.
"""
import math

from swiat.lodowiec_potwory.lod import LOD, bryla, kra, znacznik, zorza
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA = "narwal_wiertlorog", "Drillhorn Narwhal"


def przerebel(p, x, z, R, ile, ziarno, wys=0.9):
    for i in range(ile):
        a = 2 * math.pi * (i + 0.3) / ile
        bryla(p, "Kra", (x + R * math.sin(a), 0, z + R * math.cos(a)), (R * 0.85, wys * (0.7 + 0.5 * ((i * 7) % 5) / 4.0), R * 0.7),
              ("lod", "lod_ciemny", "lod_jasny")[i % 3], ziarno + i, 5, rot=(0, 0, 0), czapa="szron")


def zbuduj():
    p = Stwor(ID, NAZWA, dict(LOD))
    p.kosc("Kra", "Root", (0, 0.2, 0), dl=0.5)
    p.kosc("Cialo", "Root", (0, 0.4, -0.6), dl=1.0)
    p.kosc("Glowa", "Cialo", (0, 4.4, 0.0), dl=1.0)
    p.kosc("Rog", "Glowa", (0, 5.8, 2.4), dl=1.0)
    p.kosc("Ogon", "Root", (0, 0.2, -6.6), dl=1.0)
    for s, zn in STRONY:
        p.kosc("Pletwa" + s, "Cialo", lu((1.7, 2.6, 0.3), zn), dl=0.6)
    with p.model("Kra"):
        przerebel(p, 0, -0.3, 2.9, 9, 40)
        kra(p, "Woda", (0, 0.06, -0.3), (5.0, 0.1, 5.0), "glebia", 3, 9)
    with p.model("Cialo"):
        p.rura("Kadlub", [(0, 0.1, -1.1), (0, 1.6, -1.35), (0, 3.2, -1.05), (0, 4.6, -0.1), (0, 5.2, 1.0)], [1.75, 1.95, 1.95, 1.75, 1.45],
               "skora", "zwykly", segm=12, gest=3)
        p.rura("Brzuch", [(0, 0.1, -0.35), (0, 1.6, -0.55), (0, 3.0, -0.2), (0, 4.0, 0.75)], [1.45, 1.62, 1.6, 1.3], "brzuch", "zwykly", segm=12, gest=3)
        for x, y, z, d in ((1.35, 3.3, -2.0, 0.6), (0.8, 4.4, -1.6, 0.5), (1.75, 2.4, -1.7, 0.5), (-1.2, 3.7, -1.9, 0.65), (-1.75, 2.6, -1.7, 0.45), (-0.4, 5.3, -1.1, 0.5),
                           (1.6, 1.5, -2.1, 0.55), (-1.5, 1.4, -2.3, 0.6)):
            p.kula("Plama", (x, y, z), (d, d, d), "skora_ciemna", "matowy", segm=8)
        for i, (y, z, w) in enumerate(((2.3, -3.1, 1.2), (3.7, -2.75, 1.5), (4.95, -1.75, 1.1))):   # grzebień z ciętego lodu
            bryla(p, "Grzebien", (0, y, z), (0.9, w * 1.15, 1.0), ("lod", "lod_jasny", "lod")[i], 60 + i, 5, rot=(-62 + 20 * i, 0, 0), czapa="szron")
    with p.model("Glowa"):
        p.kula("Leb", (0, 5.35, 1.35), (3.0, 2.6, 3.2), "skora", "zwykly", segm=14, dokladnie=True)
        p.kula("Szczeka", (0, 4.6, 1.75), (2.35, 1.35, 2.5), "brzuch", "zwykly", segm=12, dokladnie=True)
        p.rura("Pysk", [(1.18, 4.98, 1.75), (0.75, 4.85, 2.7), (0, 4.9, 3.02), (-0.75, 4.85, 2.7), (-1.18, 4.98, 1.75)], 0.08, "mrok", "matowy", segm=5, gest=2)
        for zn in (1, -1):
            zorza(p, (zn * 1.08, 5.6, 2.25), 0.33, (-6, zn * 42, 0), powieka="skora_ciemna", zn=zn, kat=20)
        for i in range(5):
            p.stozek("Zab", (-0.5 + 0.25 * i, 4.72, 2.93 - 0.1 * abs(i - 2)), (0.17, 0.34, 0.17), "szron", "matowy", rot=(180, 0, 0), segm=5, faza=0.0)
    with p.model("Rog"):
        with p.uklad(pos=(0, 5.95, 2.35), obrot=(62, 0, 0)):                # oś Y = kierunek rogu
            p.toczony("Oprawa", (0, -0.1, 0), [(0, 0), (0.72, 0), (0.72, 0.5), (0.5, 0.75), (0, 0.75)], "pom", "zwykly", segm=10)
            p.stozek("Wiertlo", (0, 2.9, 0), (0.62, 4.8, 0.62), "stal_jasna", "zwykly", segm=8, faza=0.0)
            p.spirala("Zwoj wiertla", (0, 0, 0), 0.6, 4.8, 0.36, 0.08, 0.2, 0.08, 5.5, "stal", "zwykly", segm=5, na_obrot=9)
            p.kula("Czubek", (0, 5.3, 0), (0.2, 0.34, 0.2), "mieta", "swiecacy", segm=6)
            znacznik(p, (0, 0.2, 0.74), (0, 0, 0), 0.8)
    for s, zn in STRONY:
        with p.model("Pletwa" + s):
            p.kula("Pletwa", lu((2.3, 2.0, 0.55), zn), (0.5, 2.5, 1.3), "skora_ciemna", "zwykly", rot=(-24, 0, zn * 42), segm=10, dokladnie=True)
    with p.model("Ogon"):
        przerebel(p, 0, -6.6, 1.5, 6, 70, 0.7)
        p.rura("Trzon", [(0, -0.2, -6.3), (0, 1.5, -6.6), (0, 2.7, -7.0)], [0.85, 0.55, 0.4], "skora", "zwykly", segm=10, gest=2)
        for zn in (1, -1):
            p.rura("Pletwa ogonowa", [(0, 2.6, -7.0), (zn * 1.1, 3.25, -7.1), (zn * 2.0, 3.0, -7.3)], [0.42, 0.5, 0.12], "skora_ciemna", "zwykly", segm=8, gest=3)
    p.zaczep_w("RootAttachment", "Kra", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 5.4, 3.0))
    p.zaczep_w("PiersAttachment", "Cialo", (0, 3.2, 1.2))
    p.zaczep_w("PociskAttachment", "Glowa", (0, 4.95, 3.2))
    p.zaczep_w("RogAttachment", "Rog", (0, 8.45, 7.0))
    from swiat.lodowiec_potwory.klipy import narwal_wiertlorog as kl
    kl.dodaj(p)
    return p
