# -*- coding: utf-8 -*-
"""RIMEBEARD YETI (Yeti Szronobrody) — rzadki, Wojownik/Mag, Avalanche Ledge 84. SZKIC.

Zbudowany od zera z brył Gór (`granit.py`), bez układów z Pustyni i inaczej niż Pasterz. Sylwetka: ZASPA NA PIĘŚCIACH.
Grzbiet to wielka kopuła śniegu pokryta płatami ubitego śniegu jak gontem (z tej kopuły yeti wstaje i w nią pada).
Stoi jak goryl: długie ręce do ziemi, przedramiona i pięści z granitu, krótkie nogi z tyłu. Łeb nisko między barkami:
ciemny głaz, dwa świecące półksiężyce, granitowe rogi z oszronionymi czubkami, krótka szeroka broda z sopli.
Na piersi świeci spirala. Bez żywego akcentu: sama biel, granit i lodowy błękit.

Kości: Root > Cialo > {Piers > {Glowa > Broda, RamieL > PrzedramieL > DlonL, RamieP > PrzedramieP > DlonP}, NogaL, NogaP}.
"""
from swiat.gory_potwory.granit import GRANIT, LEZACY, czapa, dachowka, glaz, lupek, runa, slepia, sopel, turnia
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "yeti_szronobrody", "Rimebeard Yeti", "Rare · freezes, then crushes"
PALETA = dict(GRANIT)
KOPULA = ((0.0, 4.3, -0.8), (7.8, 5.6, 6.4))
# lewa ręka wysunięta dalej niż prawa (asymetria): (bark, łokieć, pięść)
REKA = {"L": ((3.6, 4.3, 1.3), (4.0, 2.2, 3.0), (4.0, 0.72, 3.9)), "P": ((-3.6, 4.3, 1.1), (-4.1, 2.2, 2.2), (-4.15, 0.72, 2.9))}


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 2.0, -0.6), dl=1.2)
    p.kosc("Piers", "Cialo", (0, 3.2, 0.2), dl=1.2)
    p.kosc("Glowa", "Piers", (0, 4.2, 2.3), dl=0.9)
    p.kosc("Broda", "Glowa", (0, 3.3, 3.8), dl=0.5)
    for s, zn in STRONY:
        b, l, d = REKA[s]
        p.kosc("Ramie" + s, "Piers", (b[0], b[1] + 0.6, b[2]), dl=0.8)
        p.kosc("Przedramie" + s, "Ramie" + s, (l[0], l[1] + 1.2, l[2] - 0.8), dl=0.8)
        p.kosc("Dlon" + s, "Przedramie" + s, (d[0], d[1] + 0.6, d[2] - 0.4), dl=0.5)
        p.kosc("Noga" + s, "Cialo", lu((2.0, 2.4, -1.3), zn), dl=0.8)
    _grzbiet(p)
    _leb(p)
    _rece(p)
    _nogi(p)
    from swiat.gory_potwory.klipy import yeti_szronobrody as klipy
    klipy.dodaj(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 4.4, 4.1))
    p.zaczep_w("PiersAttachment", "Piers", (0, 1.3, 3.3))
    p.zaczep_w("PiescAttachment", "DlonP", (-4.15, 0.6, 3.3))       # pięść, którą bije
    p.zaczep_w("PaszczaAttachment", "Glowa", (0, 3.6, 4.5))         # stąd idzie mroźny oddech
    return p


def _grzbiet(p):
    with p.model("Piers"):
        p.miekki("Kopula", KOPULA[0], KOPULA[1], "snieg_cien", kw=0.22, segm=4)
        i = 0
        for wzn, azy in ((72, (40, 160, 280)), (42, (-27, 27, 72, 118, 160, 200, 242, 288)), (8, (78, 118, 158, 202, 242, 282)), (-24, (130, 180, 230))):
            for az in azy:
                dachowka(p, "Plat sniegu", KOPULA, az, wzn, (3.0, 0.6, 2.7), "snieg" if i % 3 else "snieg_cien", 40 + i, 14, wysun=0.05, boki=7)
                i += 1
        glaz(p, "Piers", (0, 2.0, 2.0), (3.8, 2.8, 2.5), "granit_ciemny", 5, 7)
        runa(p, (0.0, 1.35, 3.18), (6, 0, 0), 0.5, gr=0.08)
        for x, dl in ((-2.6, 0.9), (-1.9, 1.2), (2.1, 1.0), (2.8, 0.8)):                       # sople pod nawisem z tyłu
            sopel(p, "Sopel nawisu", (x, 2.5, -3.5), 0.4, dl, "snieg_cien", "matowy")


def _leb(p):
    with p.model("Glowa"):
        glaz(p, "Leb", (0, 4.2, 3.0), (2.8, 2.5, 2.1), "bazalt", 11, 6, ostrosc=0.07)
        lupek(p, "Nawis nad twarza", (0, 5.35, 3.35), (3.3, 0.6, 2.3), "snieg", 12, 7, rot=(20, 0, 0))
        slepia(p, 0.62, 4.45, 4.0, 0.42, powieka="bazalt", pow_szer=2.15, pow_gl=0.2)
        # rogi z granitu: na boki i do przodu, czubki w szronie
        turnia(p, "Rog", (1.5, 4.8, 2.7), 1.35, 1.35, 3.4, 13, czubek=(0.3, 0.95), kolor="granit_ciemny", snieg=0.66, rot=(0, 0, -30))
        turnia(p, "Rog", (-1.5, 4.8, 2.7), 1.35, 1.35, 3.0, 14, czubek=(-0.25, 1.05), kolor="granit_ciemny", snieg=0.7, rot=(0, 0, 34))
    with p.model("Broda"):
        for x, dl, gr in ((-1.8, 0.6, 0.6), (-1.2, 0.95, 0.72), (-0.6, 1.25, 0.8), (0.0, 1.5, 0.88), (0.6, 1.2, 0.8), (1.2, 1.0, 0.72), (1.8, 0.6, 0.6)):
            sopel(p, "Broda sopel", (x, 3.3, 3.85 - 0.12 * abs(x)), gr, dl)
        for s, zn in STRONY:
            sopel(p, "Bokobrod", lu((1.35, 3.85, 3.55), zn), 0.75, 2.1, rot=(0, 0, zn * 42))
            sopel(p, "Bokobrod", lu((1.5, 4.45, 3.3), zn), 0.6, 1.6, rot=(0, 0, zn * 68))


def _rece(p):
    for s, zn in STRONY:
        b, l, d = REKA[s]
        ziarno = 20 if zn > 0 else 30
        with p.model("Ramie" + s):
            p.miekki("Ramie", (b[0] + zn * 0.15, b[1] - 0.2, b[2] + 0.2), (2.7, 3.3, 2.9), "snieg_cien", kw=0.3, segm=3)
        with p.model("Przedramie" + s):
            glaz(p, "Przedramie", l, (2.6, 3.1, 2.9), "granit", ziarno, 6, rot=(22, 0, 0))
            czapa(p, "Snieg przedramienia", (l[0], l[1] + 1.45, l[2] - 0.45), (1.9, 0.6, 1.9), 0.3)
        with p.model("Dlon" + s):
            glaz(p, "Piesc", d, (2.8, 1.44, 2.7), "granit_ciemny", ziarno + 1, 6, profil=LEZACY)
            glaz(p, "Kciuk", (d[0] - zn * 1.25, d[1] - 0.15, d[2] + 0.5), (1.0, 0.9, 1.3), "granit_jasny", ziarno + 2, 5, profil=LEZACY)


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            p.miekki("Udo", lu((2.0, 1.55, -1.5), zn), (2.6, 2.7, 2.9), "snieg_cien", kw=0.3, segm=3)
            glaz(p, "Stopa", lu((2.15, 0.46, -0.7), zn), (2.4, 0.92, 3.1), "granit_ciemny", 51 if zn > 0 else 54, 6, profil=LEZACY)
