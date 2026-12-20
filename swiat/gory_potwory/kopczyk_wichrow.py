# -*- coding: utf-8 -*-
"""WINDCAIRN (Kopczyk Wichrów) — Mag, Windy Pass 77–83. SZKIC.

Zbudowany od zera z brył Gór (`granit.py`), bez układów z Pustyni. Sylwetka: WRZECIONO Z PRZERWAMI. Pięć płaskich
kamieni wisi jeden nad drugim, żaden się nie dotyka: mały szpic przy ziemi, coraz większe do środka, największy to
„głowa” z czarną szczeliną i oczami, wyżej dwa mniejsze, na czubku śnieg. Stos jest krzywy (każdy kamień przesunięty
i przechylony inaczej). W przerwach krążą cienkie łuki śniegu, na dwóch kamieniach świecą spirale, a między głową
i czwartym kamieniem uwiązł sznur z trzema chorągiewkami.

Kości: Root > {Cialo > {Kamien1 … Kamien5, Flaga}, Zaspa}. Każdy kamień ma własną kość (rozsypanie, karuzela, rzut dyskiem).
"""
from swiat.gory_potwory.granit import GRANIT, czapa, glaz, podmuch, runa, slepia
from swiat.pustynia_potwory.ksztalty import Stwor

ID, NAZWA, ROLA = "kopczyk_wichrow", "Windcairn", "Mage · chills and pins down"
PALETA = dict(GRANIT)
SZPIC = ((-0.5, 0.18), (-0.05, 1.0), (0.5, 0.72))               # kamień ze szpicem w dół
PLASKI = ((-0.5, 0.7), (-0.1, 1.0), (0.5, 0.78))
# środek, rozmiar, kolor, ziarno, obrót, profil
KAMIENIE = (((0.15, 0.95, 0.05), (1.5, 0.9, 1.4), "granit_ciemny", 3, (4, 10, -8), SZPIC),
            ((-0.2, 1.95, -0.05), (2.5, 0.8, 2.3), "granit", 5, (-3, 40, 6), PLASKI),
            ((0.0, 3.2, 0.0), (3.7, 1.5, 3.3), "granit_jasny", 7, (0, 0, -3), PLASKI),
            ((0.25, 4.5, -0.1), (2.7, 0.75, 2.5), "granit_ciemny", 9, (5, 70, 9), PLASKI),
            ((-0.1, 5.3, 0.1), (1.7, 0.6, 1.6), "granit", 11, (-6, 20, -10), PLASKI))


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 3.2, 0), dl=1.0)
    for i, k in enumerate(KAMIENIE):
        p.kosc("Kamien%d" % (i + 1), "Cialo", k[0], dl=0.5)
    p.kosc("Flaga", "Kamien3", (1.2, 4.0, 0.3), dl=0.6)
    p.kosc("Zaspa", "Root", (0, 0.15, 0), dl=0.3)
    for i, (pos, size, kolor, ziarno, rot, profil) in enumerate(KAMIENIE):
        with p.model("Kamien%d" % (i + 1)):
            glaz(p, "Kamien", pos, size, kolor, ziarno, 7, rot=rot, profil=profil, ostrosc=0.1)
    with p.model("Kamien3"):                                     # głowa: czarna szczelina i oczy
        glaz(p, "Szczelina", (0, 3.24, 1.3), (2.9, 0.95, 0.8), "szczelina", 21, 6, ostrosc=0.05)
        slepia(p, 0.56, 3.24, 1.72, 0.34, pow_szer=2.15, pow_gl=0.2)
    with p.model("Kamien2"):
        runa(p, (-0.25, 1.97, 1.1), (0, 0, 0), 0.25, gr=0.05, ile=16)
    with p.model("Kamien4"):
        runa(p, (0.45, 4.5, 1.12), (0, 8, 0), 0.25, gr=0.05, ile=16)
    with p.model("Kamien5"):
        czapa(p, "Snieg czubka", (-0.1, 5.62, 0.1), (1.2, 0.4, 1.1), 0.3)
    with p.model("Cialo"):
        # wiatr: cienkie łuki śniegu w przerwach między kamieniami i kilka płatków
        for y, R, a0, wzn in ((1.45, 1.5, 20, 0.2), (1.45, 1.45, 200, 0.15), (2.5, 2.1, 110, 0.25), (2.5, 2.05, 290, 0.2),
                              (4.05, 2.0, 60, 0.2), (4.05, 1.95, 240, 0.25), (4.95, 1.45, 150, 0.15), (0.45, 1.0, 300, 0.25)):
            podmuch(p, "Podmuch", (0, y, 0), R, a0, a0 + 115, wzn)
        for x, y, z, d in ((1.9, 1.3, 0.9, 0.24), (-2.3, 2.7, 0.6, 0.2), (2.4, 3.9, -0.8, 0.22), (-1.7, 4.7, 1.0, 0.18), (0.9, 0.5, 1.2, 0.2), (-1.3, 1.0, -1.1, 0.2)):
            p.kula("Platek", (x, y, z), (d, d, d), "snieg", "matowy", segm=6)
    with p.model("Zaspa"):                                        # zaspa pod kopczykiem (stąd bierze śnieg)
        czapa(p, "Zaspa", (0.1, 0.14, 0.0), (1.9, 0.3, 1.7), 0.3, "snieg_cien")
    with p.model("Flaga"):
        pk = [(0.9, 4.0, 0.9), (1.7, 4.02, 0.7), (2.5, 4.14, 0.35), (3.2, 4.34, -0.1)]
        p.rura("Sznur flag", pk, [0.05] * 4, "drewno", "matowy", segm=4, gest=2)
        for (x, y, z), kolor, r in ((pk[1], "sznur", -16), ((2.1, 4.07, 0.53), "snieg_cien", -22), (pk[2], "sznur", -28), ((2.86, 4.23, 0.13), "braz", -34)):
            p.ostroslup("Choragiewka", (x, y - 0.33, z), (0.5, 0.62, 0.07), kolor, "matowy", rot=(180, r, 0), gora=(0.0, 0.05), faza=0.0)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Kamien3", (0, 3.25, 1.8))
    return p
