# -*- coding: utf-8 -*-
"""CRAGTOOTH MARMOT (Świstak Skalnik) — Zwiadowca, Whistle Burrows 71–77. SZKIC.

Zbudowany od zera z brył Gór (`granit.py`), bez układów z Pustyni. Sylwetka: STOI SŁUPKA. Tułów jak gruszka z jednego
głazu, jasny brzuch, a grzbiet od karku do ogona kryją dachówki z łupka (cztery rzędy na zakładkę). Ciemny łeb z jasnym
pyskiem, dwa wielkie siekacze z błękitnego kryształu, pazury jak kilofy, płaski ogon z płyty łupka, czerwona chusta
z postrzępionymi końcami.

Kości: Root > Cialo > {Glowa, RekaL, RekaP, StopaL, StopaP, Ogon}.
"""
import math

from swiat.gory_potwory.granit import GRANIT, LEZACY, dachowka, glaz, lupek, runa, slepia
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "swistak_skalnik", "Cragtooth Marmot", "Scout · whistles, then crits"
PALETA = dict(GRANIT)
EL = ((0.0, 1.35, -0.05), (2.6, 2.4, 2.4))                    # tułów (do układania dachówek)


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 0.5, 0), dl=1.0)
    p.kosc("Glowa", "Cialo", (0, 2.25, 0.15), dl=0.7)
    p.kosc("Ogon", "Cialo", (0, 0.4, -1.1), dl=0.6)
    for s, zn in STRONY:
        p.kosc("Reka" + s, "Cialo", lu((1.1, 1.95, 0.45), zn), dl=0.5)
        p.kosc("Stopa" + s, "Cialo", lu((0.75, 0.45, 0.4), zn), dl=0.5)
    _tulow(p)
    _glowa(p)
    _lapy(p)
    from swiat.gory_potwory.klipy import swistak_skalnik as klipy
    klipy.dodaj(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 2.7, 1.3))
    p.zaczep_w("ZebyAttachment", "Glowa", (0, 1.7, 1.35))
    p.zaczep_w("PazuryAttachment", "RekaP", (-1.9, 1.0, 1.5))        # pazury-kilofy prawej łapy
    return p


def _tulow(p):
    with p.model("Cialo"):
        glaz(p, "Tulow", EL[0], EL[1], "granit", 3, 7, profil=((-0.5, 0.74), (-0.2, 1.0), (0.18, 0.86), (0.5, 0.5)), ostrosc=0.08)
        glaz(p, "Brzuch", (0, 1.2, 0.72), (1.7, 1.7, 1.1), "granit_jasny", 4, 6, ostrosc=0.08)
        runa(p, (-0.22, 0.95, 1.28), (8, 0, 0), 0.26, gr=0.05, ile=16)
        i = 0
        for wzn, azy in ((50, (125, 180, 235)), (20, (100, 140, 180, 220, 260)), (-10, (120, 160, 200, 240)), (-38, (100, 140, 180, 220, 260))):
            for az in azy:
                dachowka(p, "Dachowka", EL, az, wzn, (1.0, 0.2, 0.9), ("granit_ciemny", "bazalt")[i % 2], 50 + i, 18)
                i += 1
        # czerwona chusta: tylko z przodu, końce chowają się pod dachówkami na bokach; dwa postrzępione końce z lewej strony
        p.rura("Chusta", [(1.0 * math.sin(math.radians(a)), 2.08 - 0.14 * math.cos(math.radians(a)), 0.2 + 0.95 * math.cos(math.radians(a)))
                          for a in range(-64, 65, 32)], [0.1, 0.19, 0.2, 0.19, 0.1], "sznur", "matowy", segm=5, gest=2)
        p.rura("Chusta koniec", [(0.6, 2.0, 1.05), (0.85, 1.55, 1.22), (0.78, 1.12, 1.2)], [0.17, 0.15, 0.06], "sznur", "matowy", segm=4, gest=2)
        p.rura("Chusta koniec", [(0.35, 2.0, 1.15), (0.4, 1.6, 1.32), (0.55, 1.3, 1.3)], [0.16, 0.13, 0.05], "sznur", "matowy", segm=4, gest=2)
    with p.model("Ogon"):
        lupek(p, "Ogon", (0.15, 0.26, -1.75), (1.3, 0.32, 2.0), "granit_ciemny", 71, 6, rot=(0, 14, 0))
        lupek(p, "Ogon wierzch", (0.2, 0.52, -1.6), (0.9, 0.24, 1.3), "bazalt", 72, 6, rot=(-6, 30, 0))


def _glowa(p):
    with p.model("Glowa"):
        glaz(p, "Leb", (0, 2.66, 0.3), (2.0, 1.75, 1.85), "bazalt", 11, 7, ostrosc=0.06)
        glaz(p, "Pysk", (0, 2.3, 1.02), (1.25, 0.85, 0.95), "granit_jasny", 12, 6, ostrosc=0.08)
        p.kula("Nos", (0, 2.56, 1.47), (0.34, 0.26, 0.24), "szczelina", "matowy", segm=6)
        slepia(p, 0.5, 2.9, 1.2, 0.26, powieka="bazalt", pow_szer=2.05, pow_gl=0.2)
        for zn in (1, -1):
            glaz(p, "Ucho", (zn * 0.98, 3.12, -0.1), (0.42, 0.42, 0.3), "granit", 14 if zn > 0 else 15, 5)
            glaz(p, "Policzek", (zn * 0.72, 2.2, 0.82), (0.95, 0.85, 0.85), "granit_jasny", 16 if zn > 0 else 17, 6, ostrosc=0.08)
            # siekacze: szerokie u góry, ścięte u dołu jak dłuta
            p.stozek("Siekacz", (zn * 0.2, 1.66, 1.38), (0.36, 0.8, 0.26), "lod", "polysk", rot=(180, 0, zn * 3), gora=0.6, segm=6, faza=0.0)
            p.stozek("Siekacz blysk", (zn * 0.2, 1.42, 1.44), (0.17, 0.3, 0.12), "lod_jasny", "swiecacy", rot=(180, 0, 0), gora=0.6, segm=4, faza=0.0)


def _lapy(p):
    for s, zn in STRONY:
        with p.model("Reka" + s):
            glaz(p, "Reka", lu((1.25, 1.72, 0.75), zn), (0.7, 1.1, 0.8), "granit", 21 if zn > 0 else 24, 5, rot=(-38, 0, 0))
            for i in range(3):                                       # pazury jak kilofy
                p.stozek("Pazur", lu((1.03 + 0.22 * i, 1.12, 1.4), zn), (0.22, 0.66, 0.22), "bazalt", "matowy", rot=(118, zn * (i - 1) * 12, 0), segm=5, faza=0.0)
        with p.model("Stopa" + s):
            glaz(p, "Stopa", lu((0.78, 0.27, 0.6), zn), (1.05, 0.54, 1.65), "granit_ciemny", 31 if zn > 0 else 34, 5, profil=LEZACY)
