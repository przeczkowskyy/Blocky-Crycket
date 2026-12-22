# -*- coding: utf-8 -*-
"""FROSTTUSK MAMMOTH (Mamut Mrozokieł) — Strażnik. SZKIC 2 (Paweł 22.12.2026: cały mamut, nie w połowie w skale lodowej).

CAŁY MAMUT: wysoki garb i głowa, grzbiet opada do tyłu, cztery nogi-słupy, futro do kolan. Trąba i wielkie kły pracują jak ręce.
Lód leży na nim tylko jako pancerz: grzebień z ciętych bloków wzdłuż grzbietu, który w walce pęka i odpada.
Pierwszy Strażnik na czterech nogach, bez rąk i pięści.
"""
from swiat.lodowiec_potwory.lod import LOD, bryla, sopel, znacznik, zorza
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu, na_el

ID, NAZWA = "mamut_mrozokiel", "Frosttusk Mammoth"
MRUG = 1.5                                                    # droga powieki (kość Powieki, oś Z)
PRZOD = ((0, 7.9, 0.4), (7.4, 8.4, 6.8))                      # łopatki
ZAD = ((0, 6.7, -5.0), (6.6, 6.8, 7.0))                       # zad, niżej niż łopatki


def fredzle(p, el, wzn, azy, wys, szer, i0=0):
    """Długie futro: rząd zwisających kosmyków na elipsoidzie."""
    for i, az in enumerate(azy):
        k = i + i0
        pt, rot = na_el(el, az, wzn, 0.05)
        with p.uklad(pos=pt, obrot=(0, rot[1], 0)):
            p.stozek("Kosmyk", (0, -0.5 * wys + 0.9, 0.05), (szer, wys * (0.92 + 0.1 * (k % 3)), 0.8), ("futro", "futro_jasne", "futro_ciemne")[k % 3],
                     "matowy", rot=(180, 0, (k % 3 - 1) * 4), gora=0.35, segm=6, faza=0.0)


def noga(p, x, z, gora, r, zn):
    p.rura("Noga", [(zn * x, gora, z), (zn * (x + 0.1), 3.0, z + 0.2), (zn * (x + 0.1), 0.65 + r * 0.97, z + 0.3)], [r * 1.25, r, r * 0.97], "futro_ciemne", "matowy", segm=10, gest=2)
    p.toczony("Stopa", (zn * (x + 0.1), 0, z + 0.35), [(0, 0), (r * 1.17, 0), (r * 1.17, 0.5), (r, 0.95), (0, 0.95)], "kamien_ciemny", "matowy", segm=12)
    for k in range(3):
        p.kula("Paznokiec", (zn * (x + 0.1) + 0.8 * (k - 1), 0.4, z + 0.35 + r * 1.08 - 0.2 * abs(k - 1)), (0.7, 0.7, 0.4), "kiel_ciemny", "matowy", segm=8)


def zbuduj():
    p = Stwor(ID, NAZWA, dict(LOD))
    p.kosc("Cialo", "Root", (0, 6.0, -1.0), dl=1.5)
    p.kosc("Zad", "Cialo", (0, 6.5, -4.0), dl=1.5)
    p.kosc("Grzebien1", "Cialo", (0, 11.5, -0.6), dl=1.0)
    p.kosc("Grzebien2", "Zad", (0, 9.6, -4.6), dl=1.0)
    p.kosc("Ogon", "Zad", (0, 7.6, -8.2), dl=1.0)
    p.kosc("Glowa", "Cialo", (0, 9.4, 2.8), dl=1.2)
    p.kosc("Traba1", "Glowa", (0, 8.4, 5.6), dl=1.0)
    p.kosc("Traba2", "Traba1", (0, 4.6, 6.6), dl=1.0)
    p.kosc("Powieki", "Glowa", (0, 10.15, 5.0), dl=0.5)
    for s, zn in STRONY:
        p.kosc("NogaP" + s, "Cialo", lu((2.4, 5.4, 1.5), zn), dl=1.5)
        p.kosc("NogaT" + s, "Zad", lu((2.2, 5.0, -6.0), zn), dl=1.5)
        p.kosc("Kiel" + s, "Glowa", lu((1.5, 7.8, 5.0), zn), dl=1.0)
        p.kosc("Ucho" + s, "Glowa", lu((2.6, 10.2, 3.0), zn), dl=0.8)
    with p.model("Cialo"):
        p.kula("Lopatki", PRZOD[0], PRZOD[1], "futro", "matowy", segm=16, dokladnie=True)
        p.kula("Garb", (0, 11.1, -0.3), (5.2, 3.8, 5.4), "futro_ciemne", "matowy", segm=14, dokladnie=True)
        SRO = ((0, 7.3, -2.4), (6.9, 7.2, 7.0))                              # środek łączy łopatki z zadem
        p.kula("Srodek", SRO[0], SRO[1], "futro", "matowy", segm=14, dokladnie=True)
        fredzle(p, SRO, 4, (-108, -90, -72, 72, 90, 108), 3.4, 2.2, 2)
        fredzle(p, SRO, -26, (-110, -86, -62, 62, 86, 110), 3.4, 2.2)
        fredzle(p, PRZOD, 6, (-125, -100, -76, -52, 52, 76, 100, 125), 3.6, 2.3)
        fredzle(p, PRZOD, -24, (-118, -94, -70, -46, -22, 0, 22, 46, 70, 94, 118), 3.5, 2.1, 1)
    with p.model("Zad"):
        p.kula("Zad", ZAD[0], ZAD[1], "futro", "matowy", segm=16, dokladnie=True)
        p.kula("Grzbiet", (0, 8.7, -3.6), (4.8, 3.6, 6.0), "futro_ciemne", "matowy", segm=14, dokladnie=True)
        fredzle(p, ZAD, 6, (62, 88, 114, 140, 166, 192, 218, 244, 270, 296), 3.2, 2.1)
        fredzle(p, ZAD, -26, (66, 92, 118, 144, 180, 216, 242, 268, 294), 3.2, 2.1, 1)
    with p.model("Ogon"):
        p.rura("Ogon", [(0, 7.7, -8.1), (0, 6.6, -9.1), (0.2, 5.0, -9.3)], [0.42, 0.32, 0.22], "futro_ciemne", "matowy", segm=8, gest=2)
        p.stozek("Kitka", (0.2, 4.3, -9.3), (0.95, 1.8, 0.95), "futro_jasne", "matowy", rot=(180, 0, 0), gora=0.2, segm=6, faza=0.0)
    # ------------------------------------------------ pancerz z lodu: bloki wzdłuż grzbietu, największe na garbie
    with p.model("Grzebien1"):
        for i, (x, y, z, w, h, kol, r) in enumerate(((0.0, 12.0, 0.7, 2.7, 3.0, "lod", (-8, 0, 3)), (0.1, 11.8, -1.5, 3.0, 3.7, "lod_ciemny", (-20, 0, -4)),
                                                     (1.9, 11.0, -0.4, 1.9, 2.3, "lod_jasny", (-10, 0, -34)), (-1.9, 11.0, -0.6, 1.9, 2.5, "lod", (-10, 0, 34)))):
            bryla(p, "Pancerz lodu", (x, y, z), (w, h, w * 0.85), kol, 90 + i, 5, rot=r, czapa="szron")
    with p.model("Grzebien2"):
        for i, (x, y, z, w, h, kol, r) in enumerate(((0.0, 10.1, -3.4, 2.6, 2.8, "lod", (-24, 0, 3)), (-0.1, 9.4, -5.4, 2.4, 2.3, "lod_ciemny", (-32, 0, -4)),
                                                     (0.1, 8.7, -7.1, 1.9, 1.7, "lod", (-44, 0, 4)), (1.8, 9.2, -4.4, 1.6, 1.7, "lod_ciemny", (-24, 0, -36)),
                                                     (-1.8, 9.2, -4.7, 1.6, 1.8, "lod_jasny", (-24, 0, 36)))):
            bryla(p, "Pancerz lodu", (x, y, z), (w, h, w * 0.85), kol, 100 + i, 5, rot=r, czapa="szron")
    for s, zn in STRONY:
        with p.model("NogaP" + s):
            noga(p, 2.45, 1.5, 5.8, 1.42, zn)
        with p.model("NogaT" + s):
            noga(p, 2.2, -6.2, 5.2, 1.32, zn)
        with p.model("Ucho" + s):
            p.kula("Ucho", lu((3.15, 9.7, 2.7), zn), (0.7, 2.8, 2.0), "futro_ciemne", "matowy", rot=(0, zn * -28, zn * 18), segm=10, dokladnie=True)
        with p.model("Kiel" + s):                                           # wielkie łuki z lodowymi grotami
            pk = [(1.4, 7.7, 5.0), (2.4, 5.7, 6.3), (3.3, 4.2, 8.1), (3.4, 4.0, 10.1), (2.7, 5.0, 11.7), (1.8, 6.6, 12.2)]
            p.rura("Kiel", [lu(q, zn) for q in pk[:5]], [0.66, 0.63, 0.57, 0.48, 0.36], "kiel", "zwykly", segm=9, gest=3)
            p.rura("Grot lodu", [lu(q, zn) for q in ((2.95, 4.65, 11.35), pk[4], pk[5])], [0.5, 0.46, 0.06], "lod_jasny", "polysk", segm=6, gest=2)
            p.rura("Oprawa kla", [lu((1.35, 7.8, 4.9), zn), lu((1.8, 6.9, 5.5), zn)], [0.9, 0.78], "futro_ciemne", "matowy", segm=9, gest=1)
            if zn > 0:                                                      # lina i plakietka wyprawy
                for q0, q1 in (((2.5, 5.52, 6.5), (2.66, 5.26, 6.82)), ((2.82, 4.98, 7.15), (2.96, 4.76, 7.45))):
                    p.rura("Lina", [q0, q1], 0.75, "pom", "matowy", segm=8, gest=1)
                znacznik(p, (2.8, 4.0, 7.4), (0, 25, 0), 1.9)
    with p.model("Glowa"):
        p.kula("Leb", (0, 10.1, 3.7), (5.7, 5.7, 4.9), "futro", "matowy", segm=16, dokladnie=True)
        p.kula("Czub", (0, 12.7, 3.1), (3.7, 2.7, 3.3), "futro_ciemne", "matowy", segm=12, dokladnie=True)
        for i, (x, rz, dl) in enumerate(((-1.35, 16, 1.7), (-0.5, 6, 2.2), (0.5, -6, 2.1), (1.35, -16, 1.7))):     # grzywka
            with p.uklad(pos=(x, 13.0, 4.55), obrot=(-20, 0, rz)):
                p.stozek("Grzywka", (0, -dl / 2.0, 0), (1.15, dl, 0.7), ("futro_jasne", "futro")[i % 2], "matowy", rot=(180, 0, 0), gora=0.25, segm=6, faza=0.0)
        for zn in (1, -1):
            zorza(p, (zn * 1.6, 10.15, 5.72), 0.62, (-4, zn * 28, 0), powieka="futro_ciemne", zn=zn, kat=22)
            p.kula("Policzek", (zn * 1.55, 8.4, 4.9), (2.0, 2.1, 1.8), "futro", "matowy", segm=10)
            for k in range(2):
                sopel(p, "Sopel", (zn * (2.0 + 0.5 * k), 7.7 + 0.35 * k, 4.6 - 0.5 * k), 0.4, 1.3 - 0.35 * k)
    with p.model("Powieki"):                                              # schowane w głowie, klip wysuwa je o MRUG w przód
        for zn in (1, -1):
            p.kula("Powieka", (zn * 1.72, 10.12, 5.98 - MRUG), (1.75, 1.7, 0.7), "futro_ciemne", "matowy", rot=(-4, zn * 28, 0), segm=12, dokladnie=True)
    with p.model("Traba1"):
        p.rura("Traba", [(0, 9.5, 5.4), (0, 7.5, 6.5), (0, 5.4, 6.8), (0, 3.6, 6.7)], [1.2, 1.0, 0.84, 0.7], "futro_jasne", "matowy", segm=10, gest=3)
        for y, z, r in ((8.3, 6.15, 1.12), (7.2, 6.6, 1.0), (6.1, 6.8, 0.92), (5.0, 6.8, 0.84)):
            p.kula("Zmarszczka", (0, y, z), (2 * r, 0.3, 2 * r), "futro", "matowy", segm=10)
    with p.model("Traba2"):
        p.rura("Traba koniec", [(0, 3.8, 6.7), (0, 2.3, 6.9), (0, 1.5, 7.8), (0, 1.9, 8.8)], [0.7, 0.6, 0.52, 0.5], "futro_jasne", "matowy", segm=10, gest=3)
        p.kula("Nozdrza", (0, 2.02, 9.18), (0.8, 0.75, 0.3), "mrok", "matowy", rot=(-20, 0, 0), segm=8)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 10.2, 6.2))
    p.zaczep_w("PiersAttachment", "Cialo", (0, 7.0, 3.6))
    p.zaczep_w("KielAttachment", "KielP", (-1.8, 6.4, 12.1))
    p.zaczep_w("TrabaAttachment", "Traba2", (0, 2.05, 9.3))           # stąd idzie zamieć; tu na końcu wisi klucz
    p.zaczep_w("GrzbietAttachment", "Grzebien1", (0, 13.5, 0))
    from swiat.lodowiec_potwory.klipy import mamut_mrozokiel as kl
    kl.dodaj(p)
    return p
