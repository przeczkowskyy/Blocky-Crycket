# -*- coding: utf-8 -*-
"""AUROSCOPE (Zorzoskop) — Mag. SZKIC.

TRÓJNÓG: zgubiony przyrząd pomiarowy wyprawy. Trzy długie nogi, na nich skrzynka z jednym wielkim obiektywem, z tyłu
wstęga zorzy jak film z kasety. Chodzi jak cyrkiel: obraca się na jednej nodze. Pierwszy potwór z trzema nogami i jednym okiem.
"""
import math

from swiat.lodowiec_potwory.lod import LOD, bryla, sopel, znacznik, zorza
from swiat.pustynia_potwory.ksztalty import Stwor

ID, NAZWA = "zorzoskop", "Auroscope"


def zbuduj():
    p = Stwor(ID, NAZWA, dict(LOD))
    p.kosc("Cialo", "Root", (0, 4.4, 0), dl=0.8)
    p.kosc("Glowa", "Cialo", (0, 4.5, 0), dl=1.0)
    p.kosc("Obiektyw", "Glowa", (0, 5.65, 0.9), dl=0.6)
    p.kosc("Film", "Glowa", (0, 5.6, -1.2), dl=0.8)
    for i, az in enumerate((28, 152, 270)):
        a = math.radians(az)
        s, c = math.sin(a), math.cos(a)
        k = "Noga%d" % (i + 1)
        p.kosc(k, "Cialo", (0.45 * s, 4.3, 0.45 * c), dl=1.0)
        with p.model(k):
            kol = (1.75 * s, 2.5, 1.75 * c)
            st = (2.75 * s, 0.35, 2.75 * c)
            p.rura("Udo", [(0.5 * s, 4.35, 0.5 * c), kol], [0.24, 0.3], "pom", "zwykly", segm=6, gest=1)
            p.rura("Golen", [kol, st], [0.17, 0.12], "stal", "zwykly", segm=6, gest=1)
            p.kula("Kolano", kol, (0.78, 0.78, 0.78), "stal_jasna", "zwykly", segm=8)
            bryla(p, "Lod kolana", (kol[0] * 1.06, kol[1] - 0.1, kol[2] * 1.06), (0.8, 0.85, 0.8), "lod", 5 + i, 5)
            bryla(p, "Stopa", (st[0], 0, st[2]), (1.05, 0.6, 1.05), "lod_ciemny", 8 + i, 5, czapa="lod_jasny")
    with p.model("Glowa"):
        p.toczony("Glowica", (0, 4.05, 0), [(0, 0), (0.75, 0), (0.95, 0.3), (0.7, 0.62), (0, 0.62)], "stal", "zwykly", segm=10)
        with p.uklad(pos=(0, 5.65, 0), obrot=(-4, 0, 0)):
            p.blok("Skrzynka", (0, 0, -0.1), (2.5, 2.0, 2.2), "pom", "zwykly", faza=0.22)
            for x in (-1.0, 1.0):
                p.blok("Okucie", (x, 0, -0.1), (0.3, 2.12, 2.32), "stal", "zwykly", faza=0.08)
            p.toczony("Oprawa obiektywu", (0, 0, 0.7), [(0, 0), (1.12, 0), (1.12, 0.45), (0, 0.45)], "stal", "zwykly", rot=(90, 0, 0), segm=16)
            # lód zarósł jeden bok i wierzch
            bryla(p, "Lod", (0.75, 0.75, -0.35), (1.7, 1.5, 1.6), "lod", 21, 5, rot=(0, 0, -14))
            bryla(p, "Lod", (-0.25, 0.85, -0.75), (1.0, 0.85, 1.0), "lod_ciemny", 22, 5, rot=(-8, 0, 10))
            bryla(p, "Lod", (1.35, -0.7, -0.4), (0.8, 1.4, 1.2), "lod_ciemny", 23, 5, rot=(0, 0, -10))
            for x, dl in ((-0.85, 0.8), (-0.35, 0.5), (0.3, 0.95), (0.8, 0.6)):
                sopel(p, "Sopel", (x, -0.95, 0.75), 0.24, dl)
            p.rura("Antena", [(-0.95, 0.9, -0.6), (-1.1, 2.2, -0.75)], [0.07, 0.05], "stal_jasna", "zwykly", segm=5, gest=1)
            p.kula("Antena kulka", (-1.1, 2.3, -0.75), (0.34, 0.34, 0.34), "zorza", "swiecacy", segm=8)
            znacznik(p, (-1.3, -0.2, -0.1), (0, -90, 0), 1.3)
    with p.model("Obiektyw"), p.uklad(pos=(0, 5.65, 0), obrot=(-4, 0, 0)):   # wysuwany obiektyw ma własną kość (zoom, odrzut)
        p.toczony("Obiektyw", (0, 0, 0.9), [(0, 0), (1.02, 0), (1.02, 0.7), (1.24, 0.8), (1.24, 1.12), (0.98, 1.12), (0.9, 0.8), (0, 0.8)],
                  "stal", "zwykly", rot=(90, 0, 0), segm=16)
        zorza(p, (0, 0, 1.78), 0.62, powieka=None, pierscien="mieta")
        p.blok("Daszek", (0, 1.02, 1.62), (2.3, 0.18, 1.3), "stal", "zwykly", rot=(14, 0, 0), faza=0.05)
    with p.model("Film"):                                                 # wstęgi zorzy
        for j, (kol, dx, dy) in enumerate((("mieta", -0.35, 0.0), ("zorza", 0.35, 0.35))):
            pier = []
            for i in range(13):
                t = i / 12.0
                x, y, z = dx + 1.1 * math.sin(4.2 * t + j) * t, 5.5 + dy + 1.5 * t + 0.35 * math.sin(6 * t), -1.1 - 3.6 * t
                h = 0.62 * (1 - 0.65 * t)
                pier.append([(x - 0.05, y - h, z), (x + 0.05, y - h, z), (x + 0.05, y + h, z), (x - 0.05, y + h, z)])
            p.loft("Wstega zorzy", pier, kol, "swiecacy")
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 5.7, 1.9))
    p.zaczep_w("PiersAttachment", "Glowa", (0, 5.2, 1.3))
    p.zaczep_w("PociskAttachment", "Obiektyw", (0, 5.55, 2.4))
    p.zaczep_w("NogaAttachment", "Noga1", (1.2, 0.5, 2.4))
    from swiat.lodowiec_potwory.klipy import zorzoskop as kl
    kl.dodaj(p)
    return p
