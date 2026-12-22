# -*- coding: utf-8 -*-
"""SLABHAMMER (Głazomłot) — Wojownik. SZKIC.

JEDNA NOGA I PŁYTA: żywy stół lodowcowy. Ciężki ciemny głaz leży na lodowej nodze, bez rąk. Sylwetka litery T.
Skacze na jednej nodze i kiwa się jak wańka-wstańka, a bije przewracając się całym ciałem jak młot.
"""
import math

from swiat.lodowiec_potwory.lod import LOD, bryla, kra, lina, sloje, sopel, zorza
from swiat.gory_potwory.granit import lupek
from swiat.pustynia_potwory.ksztalty import Stwor

ID, NAZWA = "glazomlot", "Slabhammer"


def zbuduj():
    p = Stwor(ID, NAZWA, dict(LOD))
    p.kosc("Noga", "Root", (0, 0.5, 0), dl=1.0)
    p.kosc("Szyja", "Noga", (0, 2.2, 0), dl=1.0)
    p.kosc("Plyta", "Szyja", (0, 4.4, 0), dl=1.0)
    p.kosc("Choragiewka", "Plyta", (1.5, 6.4, -0.4), dl=0.8)
    with p.model("Noga"):
        bryla(p, "Stopa", (0, 0, 0), (3.5, 0.95, 3.3), "lod_ciemny", 3, 7, skos=0.1, zwez=0.8)
        p.toczony("Noga", (0, 0.6, 0), [(0, 0), (1.35, 0), (0.98, 0.7), (0.8, 1.5), (0.86, 1.9), (0, 1.9)], "lod", "polysk", segm=9)
        sloje(p, (0, 0.6, 0), ((0.45, 1.12), (1.0, 0.92), (1.5, 0.82)), 0.08)
    with p.model("Szyja"):
        p.toczony("Szyja", (0, 2.3, 0), [(0, 0), (0.84, 0), (1.15, 0.7), (1.5, 1.5), (1.75, 2.2), (0, 2.2)], "lod", "polysk", segm=9)
        sloje(p, (0, 2.3, 0), ((0.25, 0.97),), 0.08)
        p.miekki("Wneka", (0, 3.75, 1.05), (2.1, 1.1, 0.9), "glebia", kw=0.5)
        for zn in (1, -1):
            zorza(p, (zn * 0.5, 3.85, 1.52), 0.3, (8, zn * 8, 0), powieka="glebia", zn=zn, kat=20)
        for i in range(5):
            sopel(p, "Zab", (-0.6 + 0.3 * i, 3.45, 1.45), 0.2, 0.42 if i % 2 else 0.6, "szron")
    with p.model("Plyta"):
        lupek(p, "Plyta", (0.1, 5.1, 0), (7.6, 1.5, 5.6), "kamien", 7, 7, rot=(0, 0, 4), skos=0.16)
        lupek(p, "Plyta spod", (-0.2, 4.45, 0.1), (5.6, 0.6, 4.2), "kamien_ciemny", 8, 7, rot=(0, 12, 3))
        lupek(p, "Plyta wierzch", (-0.5, 6.1, -0.2), (5.4, 0.85, 4.0), "kamien_jasny", 9, 6, rot=(0, 20, 5))
        kra(p, "Szron", (-0.9, 6.6, -0.3), (3.4, 0.24, 2.5), "szron", 12, 7, rot=(0, 0, 5))
        for i, (a, dl) in enumerate(((-52, 1.0), (-34, 0.6), (38, 0.75), (55, 1.2), (118, 0.8), (-125, 0.9))):
            x, z = 3.15 * math.sin(math.radians(a)), 2.35 * math.cos(math.radians(a))
            sopel(p, "Sopel", (x, 4.65 + 0.07 * x, z), 0.36, dl)
    with p.model("Choragiewka"):
        lina(p, "Tyczka", (1.5, 6.0, -0.4), (1.9, 8.6, -0.6), 0.08, "drewno")
        with p.uklad(pos=(1.88, 8.1, -0.6), obrot=(0, 25, -6)):            # chorągiewka wyprawy
            p.loft("Choragiewka", [[(0, -0.5, -0.05), (0, 0.5, -0.05), (0, 0.5, 0.05), (0, -0.5, 0.05)],
                                   [(0.8, -0.2, 0.12), (0.8, 0.42, 0.12), (0.8, 0.42, 0.22), (0.8, -0.2, 0.22)],
                                   [(1.6, 0.05, -0.05), (1.6, 0.15, -0.05), (1.6, 0.15, 0.05), (1.6, 0.05, 0.05)]], "pom")
    p.zaczep_w("RootAttachment", "Noga", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Szyja", (0, 3.9, 1.8))
    p.zaczep_w("PiersAttachment", "Szyja", (0, 3.0, 1.4))
    p.zaczep_w("PlytaAttachment", "Plyta", (0, 5.2, 2.9))
    from swiat.lodowiec_potwory.klipy import glazomlot as kl
    kl.dodaj(p)
    return p
