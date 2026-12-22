# -*- coding: utf-8 -*-
"""MOSSBALL PACK (Omszała Zgraja) — Zwiadowca. SZKIC.

TRZY OSOBNE CIAŁA zamiast jednego: kłęby mchu z kamiennym rdzeniem (wzór z natury: „glacier mice”). W marszu toczą się
stadem, w walce wskakują jeden na drugiego. Bez nóg, rąk i ogona. `zbuduj("totem")` pokazuje ustawienie bojowe.
"""
import math
import random

from swiat.lodowiec_potwory.lod import LOD, kra, sopel, znacznik, zorza
from swiat.pustynia_potwory.ksztalty import Stwor, na_el

ID, NAZWA = "omszala_zgraja", "Mossball Pack"
STADO = (((-0.55, 1.75, 0.0), 3.5, (0, 10, 0)), ((2.15, 1.2, 1.0), 2.4, (0, 24, -10)), ((-2.7, 1.05, 1.5), 2.1, (0, -18, 12)))
TOTEM = (((0.0, 1.7, 0.0), 3.5, (0, 8, 0)), ((0.2, 4.3, 0.1), 2.4, (0, -14, -6)), ((-0.1, 6.35, 0.2), 2.1, (0, 16, 8)))


def klab(p, kosc, sr, d, rot, ziarno):
    r = random.Random(ziarno)
    with p.model(kosc, pos=sr, obrot=rot):
        el = ((0, 0, 0), (d, d * 0.96, d))
        p.kula("Mech", (0, 0, 0), el[1], "mech", "matowy", segm=14, dokladnie=True)
        n = 60
        for i in range(n):                                               # kępki mchu po spirali Fibonacciego
            wzn = math.degrees(math.asin(1 - 2 * (i + 0.5) / n))
            az = (i * 137.5) % 360
            if abs((az + 180) % 360 - 180) < 50 and -26 < wzn < 24:       # miejsce na twarz
                continue
            pt, ob = na_el(el, az, wzn, -0.05 * d)
            with p.uklad(pos=pt, obrot=ob):
                w = d * r.uniform(0.17, 0.25)
                p.stozek("Kepka", (0, 0, w * 0.4), (w, w * 1.05, w), r.choice(("mech", "mech_jasny", "mech_ciemny", "mech_jasny")), "matowy",
                         rot=(90 + r.uniform(-28, 28), r.uniform(-28, 28), 0), gora=0.42, segm=6, faza=0.0)
        # kamienny rdzeń widać w szczelinie: ciemna wnęka, oczy, zęby z lodu
        p.miekki("Rdzen", (0, -0.02 * d, 0.37 * d), (0.74 * d, 0.4 * d, 0.3 * d), "kamien_ciemny", kw=0.45)
        for zn in (1, -1):
            zorza(p, (zn * 0.17 * d, 0.03 * d, 0.525 * d), 0.085 * d, powieka="kamien_ciemny", zn=zn, kat=20)
        for i in range(4):
            sopel(p, "Zab", ((-0.18 + 0.12 * i) * d, -0.1 * d, 0.52 * d), 0.085 * d, 0.15 * d, "szron")
        kra(p, "Szron", (0.04 * d, 0.5 * d, -0.04 * d), (0.5 * d, 0.1 * d, 0.46 * d), "szron", ziarno)
        znacznik(p, (0.4 * d, -0.24 * d, 0.36 * d), (0, 42, 12), 0.3 * d)


def zbuduj(poza="stado"):
    p = Stwor(ID if poza == "stado" else ID + "_totem", NAZWA, dict(LOD))
    p.kosc("Cialo", "Root", (0, 0.1, 0), dl=0.6)
    for i, (sr, d, rot) in enumerate(STADO if poza == "stado" else TOTEM):
        p.kosc("Klab%d" % (i + 1), "Cialo", sr, dl=0.6)
        klab(p, "Klab%d" % (i + 1), sr, d, rot, 11 + i)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Klab1", (-0.4, 2.4, 1.7))
    p.zaczep_w("PiersAttachment", "Klab1", (-0.4, 1.6, 1.6))
    p.zaczep_w("PociskAttachment", "Klab3", (-2.7, 1.2, 2.6))
    if poza != "stado":
        return p
    from swiat.lodowiec_potwory.klipy import omszala_zgraja as kl
    kl.dodaj(p)
    return p
