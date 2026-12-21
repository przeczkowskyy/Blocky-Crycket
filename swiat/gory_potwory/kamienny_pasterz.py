# -*- coding: utf-8 -*-
"""STONE SHEPHERD (Kamienny Pasterz) — strażnik krainy Góry, Shepherd's Ring 85. SZKIC, wersja 3 (własny styl).

Paweł 20.12.2026: wygląd i atrybuty w porządku, ale ma mieć swój styl, a nie być przerysowanym Strażnikiem Pustyni.
Wersje 1 i 2 składały się z cegiełek Pustyni (równe płyty z fazą, zygzakowate rysy, brew i oczy maski, pięści z palcami).
Wersja 3 ma własne bryły (`granit.py`) i nową sylwetkę.

Sylwetka: ZGARBIONY STARZEC, KTÓRY NIESIE GÓRĘ NA PLECACH. Krótkie nogi z głazów, brzuch z warstw łupka, ciężka pierś
pochylona do przodu. Głowa nisko i z przodu, pod kapturem z płyt łupka: w czarnej wnęce tylko dwa świecące półksiężyce,
pod nimi broda z sopli. Barki i plecy okrywa gunia z mchu, a z niej wyrasta grań: główny szczyt z czapą śniegu, dwa
mniejsze i kilka świerków (dają skalę — to jest góra, nie kamień). Długie ręce z ciężkimi przedramionami: prawa
trzyma krzywy kostur z dzwonem, lewa niesie nisko latarnię z błękitnym płomieniem.

Kości: Root > Cialo > {Piers > {Glowa > Broda, RamieL > PrzedramieL > DlonL > Latarnia,
RamieP > PrzedramieP > DlonP > Kostur > Dzwon}, NogaL > StopaL, NogaP > StopaP}.
"""
from swiat.gory_potwory.granit import GRANIT, LEZACY, czapa, dzwon, glaz, lupek, runa, slepia, sopel, turnia
from swiat.pustynia_potwory.ksztalty import STRONY, Stwor, lu

ID, NAZWA, ROLA = "kamienny_pasterz", "Stone Shepherd", "Realm guardian · tolls the bell"
PALETA = dict(GRANIT)
KX, KZ = -5.7, 4.5                                           # oś kostura (prawa ręka)
KY = 6.7                                                     # wysokość chwytu
HAK = (KX - 2.3, 13.3, KZ)                                   # koniec haka: tu wisi dzwon
LX, LY, LZ = 5.5, 4.4, 4.3                                   # lewa dłoń z latarnią


def zbuduj():
    p = Stwor(ID, NAZWA, PALETA)
    p.kosc("Cialo", "Root", (0, 3.4, 0), dl=1.5)
    p.kosc("Piers", "Cialo", (0, 5.9, 0.3), dl=1.5)
    p.kosc("Glowa", "Piers", (0, 8.6, 2.6), dl=1.0)
    p.kosc("Broda", "Glowa", (0, 7.5, 4.9), dl=0.8)
    for s, zn in STRONY:
        p.kosc("Noga" + s, "Cialo", lu((2.3, 3.3, 0.2), zn), dl=0.8)
        p.kosc("Stopa" + s, "Noga" + s, lu((2.4, 1.3, 0.5), zn), dl=0.6)
        p.kosc("Ramie" + s, "Piers", lu((4.5, 8.4, 0.9), zn), dl=0.8)
    p.kosc("PrzedramieL", "RamieL", (5.7, 6.3, 1.7), dl=0.8)
    p.kosc("DlonL", "PrzedramieL", (LX, LY + 0.4, LZ - 0.6), dl=0.5)
    p.kosc("Latarnia", "DlonL", (LX, LY - 1.0, LZ + 0.2), dl=0.6)
    p.kosc("PrzedramieP", "RamieP", (-6.0, 6.5, 1.6), dl=0.8)
    p.kosc("DlonP", "PrzedramieP", (KX, KY, KZ - 0.7), dl=0.5)
    p.kosc("Kostur", "DlonP", (KX, KY, KZ), dl=1.0)
    p.kosc("Dzwon", "Kostur", HAK, dl=0.6)
    _nogi(p)
    _tulow(p)
    _grzbiet(p)
    _glowa(p)
    _rece(p)
    _kostur(p)
    _latarnia(p)
    p.zaczep_w("RootAttachment", "Cialo", (0, 0, 0))
    p.zaczep_w("GlowaAttachment", "Glowa", (0, 8.5, 5.4))
    p.zaczep_w("DzwonAttachment", "Dzwon", (HAK[0], HAK[1] - 2.0, HAK[2]))
    p.zaczep_w("LatarniaAttachment", "Latarnia", (LX, LY - 2.3, LZ + 0.2))
    p.zaczep_w("KosturAttachment", "Kostur", (KX, 0.6, KZ))           # koniec kostura, którym pcha
    from swiat.gory_potwory.klipy import kamienny_pasterz as klipy
    klipy.dodaj(p)
    return p


def _nogi(p):
    for s, zn in STRONY:
        with p.model("Noga" + s):
            glaz(p, "Udo", lu((2.3, 2.6, 0.2), zn), (2.9, 2.6, 3.0), "granit_ciemny", 11 if zn > 0 else 14)
        with p.model("Stopa" + s):
            glaz(p, "Stopa", lu((2.5, 0.8, 0.9), zn), (3.3, 1.6, 4.2), "granit", 21 if zn > 0 else 27, profil=LEZACY)
            czapa(p, "Snieg stopy", lu((2.6, 1.5, 2.1), zn), (1.9, 0.5, 1.5), 0.3)


def _tulow(p):
    with p.model("Cialo"):
        # brzuch: trzy warstwy łupka, każda trochę przesunięta i obrócona
        lupek(p, "Warstwa 1", (0.1, 3.7, 0.1), (6.6, 1.15, 5.3), "granit_ciemny", 41, 7, rot=(0, 12, 0))
        lupek(p, "Warstwa 2", (-0.2, 4.7, 0.25), (7.4, 1.1, 5.9), "granit", 42, 7, rot=(0, -9, 2))
        lupek(p, "Warstwa 3", (0.15, 5.7, 0.4), (7.0, 1.1, 5.6), "granit_ciemny", 43, 7, rot=(3, 20, -2))
        p.miekki("Mech w szczelinie", (-2.9, 4.2, 1.9), (1.7, 0.5, 1.4), "mech_jasny", kw=0.35, segm=2)
        p.miekki("Mech w szczelinie", (3.0, 5.2, 1.7), (1.5, 0.5, 1.3), "mech", kw=0.35, segm=2)
        # czerwony sznur z trzema dzwonkami pod brodą
        p.rura("Sznur", [(-3.3, 5.3, 2.6), (-1.6, 4.9, 3.15), (0, 4.75, 3.3), (1.6, 4.9, 3.15), (3.3, 5.3, 2.6)], 0.17, "sznur", "matowy", segm=5, gest=2)
        for x, y in ((-1.9, 4.95), (2.0, 4.95), (0.0, 4.7)):
            p.rura("Sznurek", [(x, y, 3.2), (x, y - 0.5, 3.3)], [0.06, 0.06], "sznur", "matowy", segm=4, gest=1)
            dzwon(p, "Dzwonek pasa", (x, y - 0.86, 3.32), 0.34)
    with p.model("Piers"):
        glaz(p, "Piers", (0, 7.5, 0.9), (8.6, 3.9, 6.2), "granit", 5, 7, rot=(14, 0, 0))
        glaz(p, "Lopatka", (2.6, 7.9, 2.5), (3.2, 2.4, 2.2), "granit_jasny", 6, 5, rot=(10, 20, 8))
        glaz(p, "Lopatka", (-2.6, 7.8, 2.5), (3.0, 2.3, 2.2), "granit_jasny", 7, 5, rot=(12, -24, -6))


def _swierk(p, pos, wys):
    x, y, z = pos
    p.stozek("Swierk", (x, y + wys * 0.32, z), (wys * 0.62, wys * 0.64, wys * 0.62), "mech_ciemny", "matowy", segm=6, faza=0.0)
    p.stozek("Swierk", (x, y + wys * 0.68, z), (wys * 0.44, wys * 0.64, wys * 0.44), "mech", "matowy", segm=6, faza=0.0)


def _grzbiet(p):
    """Gunia z mchu na barkach i plecach, na niej grań: trzy szczyty, kopczyk i świerki."""
    with p.model("Piers"):
        p.miekki("Gunia", (0, 9.0, -0.9), (9.4, 2.6, 6.2), "mech", kw=0.3, segm=3)
        p.miekki("Gunia plecy", (0, 6.7, -2.9), (7.4, 4.0, 2.4), "mech_ciemny", kw=0.35, segm=3)
        # brzeg guni: kępy jak runo
        for x, y, z, w in ((-4.3, 8.0, 1.7, 1.9), (-3.1, 8.5, 2.5, 1.5), (4.3, 8.0, 1.7, 1.9), (3.1, 8.5, 2.5, 1.5), (-4.6, 7.6, -0.6, 2.0), (4.6, 7.6, -0.6, 2.0),
                           (-3.2, 4.9, -3.3, 1.9), (-1.1, 4.6, -3.6, 2.0), (1.2, 4.7, -3.6, 1.9), (3.2, 5.0, -3.3, 1.8)):
            p.miekki("Runo", (x, y, z), (w, w * 0.8, w), "mech_jasny" if (x * 7 + z * 3) % 2 < 1 else "mech", kw=0.25, segm=2)
        turnia(p, "Szczyt", (0.4, 9.7, -1.5), 6.6, 5.4, 6.2, 3, czubek=(1.2, -0.4), kolor="granit_jasny", snieg=0.5)
        turnia(p, "Szczyt maly", (-2.9, 9.7, -0.5), 2.9, 2.6, 2.7, 8, czubek=(-0.35, 0.1), kolor="granit", snieg=0.5)
        turnia(p, "Szczyt tylny", (3.1, 9.5, -2.3), 2.5, 2.3, 2.1, 9, czubek=(0.3, -0.2), kolor="granit_ciemny", snieg=0.56)
        # plecy guni: rzędy kęp jak owcze runo
        for x, y, w in ((-2.5, 7.7, 2.4), (0.0, 7.9, 2.5), (2.5, 7.7, 2.4), (-3.3, 6.3, 2.1), (-1.15, 6.2, 2.2), (1.1, 6.2, 2.2), (3.3, 6.3, 2.1)):
            p.miekki("Runo plecow", (x, y, -3.9), (w, w * 0.8, 1.2), "mech" if y > 7 else "mech_jasny", kw=0.25, segm=2)
        for i, (w, h, r) in enumerate(((1.5, 0.5, 8), (1.15, 0.42, 30), (0.8, 0.38, -14))):   # kopczyk szlakowy
            glaz(p, "Kopczyk", (-3.7 + 0.1 * (i % 2), 10.05 + 0.44 * i, -2.6), (w, h, w * 0.95), "granit_jasny" if i != 1 else "granit_ciemny", 50 + i, 5, rot=(0, r, 0), profil=LEZACY)
        for pos, wys in (((3.7, 9.9, 0.4), 1.5), ((2.8, 9.9, 1.2), 1.05), ((-3.9, 9.8, 0.9), 1.2), ((4.1, 9.6, -0.9), 1.2)):
            _swierk(p, pos, wys)


def _glowa(p):
    with p.model("Glowa"):
        glaz(p, "Mrok", (0, 8.35, 3.8), (4.0, 3.4, 3.3), "szczelina", 61, 6, ostrosc=0.05)
        # kaptur: dwie płyty łupka jak dach, dwie stojące po bokach
        lupek(p, "Kaptur dach", (0, 10.05, 3.7), (5.4, 0.7, 4.9), "granit", 31, 6, rot=(17, 4, 0))
        lupek(p, "Kaptur dach 2", (0.25, 10.55, 2.7), (4.2, 0.6, 3.8), "granit_jasny", 32, 6, rot=(10, -14, 3))
        for s, zn in STRONY:
            lupek(p, "Kaptur bok", lu((2.2, 8.5, 3.7), zn), (3.7, 0.65, 3.6), "granit_ciemny", 33 if zn > 0 else 36, 6, rot=(0, 0, zn * 101))
        czapa(p, "Snieg kaptura", (0.2, 10.95, 2.6), (3.2, 0.55, 2.8))
        for x, dl in ((-1.9, 0.7), (-1.2, 1.0), (1.3, 0.85), (2.0, 0.6)):
            sopel(p, "Sopel kaptura", (x, 9.45, 5.75), 0.3, dl)
        slepia(p, 0.86, 8.75, 5.42, 0.62)
    with p.model("Broda"):
        # broda z sopli: długi klin pośrodku, krótsze po bokach; wąsy na boki
        for x, dl, gr in ((-1.5, 1.7, 0.74), (-1.0, 2.6, 0.84), (-0.5, 3.3, 0.92), (0.0, 3.9, 1.0), (0.5, 3.2, 0.92), (1.0, 2.5, 0.84), (1.5, 1.6, 0.74)):
            sopel(p, "Broda sopel", (x, 7.75, 5.2 - 0.14 * abs(x)), gr, dl)
        for x, dl in ((-0.75, 2.0), (0.0, 2.7), (0.75, 2.1)):
            sopel(p, "Broda tyl", (x, 7.7, 4.7), 0.95, dl, "snieg_cien")
        for s, zn in STRONY:
            sopel(p, "Was", lu((0.5, 7.95, 5.35), zn), 0.62, 2.1, rot=(0, 0, zn * 52))


def _rece(p):
    # lewa: zwisa nisko, niesie latarnię
    with p.model("RamieL"):
        glaz(p, "Bark", (4.7, 8.2, 0.9), (2.8, 2.5, 3.0), "granit_ciemny", 71, 6)
        glaz(p, "Ramie", (5.4, 7.1, 1.3), (1.8, 2.6, 1.9), "granit", 72, 5, rot=(-12, 0, -10))
    with p.model("PrzedramieL"):
        glaz(p, "Przedramie", (5.6, 5.4, 3.0), (2.9, 2.8, 4.0), "granit_jasny", 73, 6, rot=(32, 0, 0))
        runa(p, (7.0, 5.4, 3.0), (32, 90, 0), 0.62, gr=0.09)
    with p.model("DlonL"):
        glaz(p, "Dlon", (LX, LY, LZ), (2.3, 2.0, 2.3), "granit_ciemny", 74, 6)
        glaz(p, "Kciuk", (LX - 1.05, LY + 0.1, LZ + 0.5), (0.95, 1.1, 1.2), "granit_jasny", 75, 5)
    # prawa: wysunięta do przodu, trzyma kostur
    with p.model("RamieP"):
        glaz(p, "Bark", (-4.7, 8.2, 0.9), (2.8, 2.5, 3.0), "granit_ciemny", 81, 6)
        glaz(p, "Ramie", (-5.6, 7.2, 1.2), (1.8, 2.4, 1.9), "granit", 82, 5, rot=(-10, 0, 12))
    with p.model("PrzedramieP"):
        glaz(p, "Przedramie", (-5.85, 6.6, 3.0), (2.8, 2.7, 3.9), "granit_jasny", 83, 6, rot=(4, 0, 0))
        runa(p, (-7.2, 6.6, 3.0), (4, -90, 0), 0.62, gr=0.09)
    with p.model("DlonP"):
        glaz(p, "Dlon", (KX, KY, KZ), (2.4, 2.1, 2.3), "granit_ciemny", 84, 6)
        glaz(p, "Kciuk", (KX + 1.05, KY + 0.35, KZ + 0.4), (0.95, 1.1, 1.2), "granit_jasny", 85, 5)


def _kostur(p):
    with p.model("Kostur"):
        pkt = [(KX + 0.15, 0.5, KZ + 0.1), (KX - 0.1, 3.0, KZ), (KX + 0.12, 5.2, KZ - 0.05), (KX, KY, KZ), (KX - 0.12, 9.4, KZ + 0.05), (KX + 0.08, 11.8, KZ),
               (KX - 0.15, 13.6, KZ), (KX - 0.8, 14.75, KZ), (KX - 1.55, 14.9, KZ), (HAK[0] - 0.05, 14.3, KZ), HAK]
        p.rura("Kostur", pkt, [0.52, 0.49, 0.46, 0.44, 0.42, 0.4, 0.37, 0.33, 0.3, 0.26, 0.2], "drewno", "matowy", segm=7, gest=2)
        for y, a in ((3.6, 30), (9.9, -40), (12.4, 55)):                            # sęki
            p.miekki("Sek", (KX + 0.38, y, KZ + 0.2), (0.5, 0.42, 0.5), "drewno_jasne", rot=(0, a, 20), kw=0.5, segm=2)
        glaz(p, "Korzen", (KX + 0.5, 0.3, KZ + 0.35), (0.95, 0.6, 0.7), "drewno_jasne", 91, 5, rot=(0, 30, 14))
        glaz(p, "Korzen", (KX - 0.45, 0.28, KZ - 0.2), (0.85, 0.5, 0.65), "drewno_jasne", 92, 5, rot=(0, -40, -12))
        # czerwony sznur owinięty pod hakiem, dwa luźne końce
        p.toczony("Sznur kostura", (KX - 0.05, 12.9, KZ), [(0.3, -0.3), (0.5, -0.3), (0.5, 0.3), (0.3, 0.3)], "sznur", "matowy", segm=8)
        p.rura("Sznur koniec", [(KX + 0.4, 12.7, KZ + 0.2), (KX + 0.6, 12.0, KZ + 0.3), (KX + 0.45, 11.3, KZ + 0.35)], [0.1, 0.09, 0.05], "sznur", "matowy", segm=4, gest=2)
        p.rura("Sznur koniec", [(KX + 0.3, 12.7, KZ + 0.35), (KX + 0.2, 12.1, KZ + 0.55), (KX + 0.3, 11.6, KZ + 0.6)], [0.1, 0.09, 0.05], "sznur", "matowy", segm=4, gest=2)
        czapa(p, "Snieg hak", (KX - 1.2, 15.2, KZ), (1.7, 0.36, 0.7), 0.3)
    with p.model("Dzwon"):
        p.rura("Dzwon sznur", [HAK, (HAK[0], HAK[1] - 0.5, HAK[2])], [0.12, 0.12], "sznur", "matowy", segm=5, gest=1)
        s = (HAK[0], HAK[1] - 1.95, HAK[2])
        dzwon(p, "Dzwon", s, 1.25)
        p.toczony("Dzwon ucho", (HAK[0], HAK[1] - 0.6, HAK[2]), [(0.0, -0.17), (0.26, -0.17), (0.26, 0.17), (0.0, 0.17)], "braz_ciemny", "zwykly", segm=8)
        # pęknięcie świeci lodowym błękitem (sygnał przed ogłuszeniem): jedna łagodna szczelina od rantu w górę
        p.rura("Dzwon pekniecie", [(s[0] + 0.3, s[1] + 0.75, s[2] + 1.02), (s[0] + 0.42, s[1] + 0.1, s[2] + 1.16), (s[0] + 0.3, s[1] - 0.5, s[2] + 1.42), (s[0] + 0.4, s[1] - 1.15, s[2] + 1.68)],
               [0.07, 0.13, 0.16, 0.2], "lod", "swiecacy", segm=4, gest=2)


def _latarnia(p):
    """Latarnia pasterska na łańcuchu: sześciokątna, z brązu, w środku błękitny płomień."""
    with p.model("Latarnia"):
        x, y, z = LX, LY - 1.75, LZ + 0.2
        p.rura("Latarnia lancuch", [(x, LY - 0.9, z), (x, y + 0.45, z)], [0.1, 0.1], "braz_ciemny", "zwykly", segm=5, gest=1)
        p.stozek("Latarnia dach", (x, y, z), (1.8, 0.8, 1.8), "braz", "zwykly", gora=0.16, segm=6, faza=0.0)
        p.walec("Latarnia okap", (x, y - 0.42, z), (1.95, 0.16, 1.95), "braz_ciemny", "zwykly", segm=6, faza=0.0)
        p.walec("Latarnia plomien", (x, y - 1.35, z), (1.3, 1.75, 1.3), "lod", "swiecacy", segm=6, faza=0.0)
        p.stozek("Latarnia rdzen", (x, y - 1.4, z), (0.62, 1.3, 0.62), "lod_jasny", "swiecacy", segm=6, faza=0.0)
        import math
        for i in range(6):
            a = math.radians(60 * i)
            p.walec("Latarnia slupek", (x + 0.7 * math.sin(a), y - 1.35, z + 0.7 * math.cos(a)), (0.16, 1.8, 0.16), "braz_ciemny", "zwykly", segm=4, faza=0.0)
        p.walec("Latarnia dno", (x, y - 2.3, z), (1.8, 0.24, 1.8), "braz_ciemny", "zwykly", segm=6, faza=0.0)
