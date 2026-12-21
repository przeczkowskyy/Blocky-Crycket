# -*- coding: utf-8 -*-
"""PETY GÓR W STYLU CANDY SKY — PROPOZYCJA (Paweł 21.12.2026: „zbudować jajko gór, animacje oraz pety tego jaja […]
te pety też musimy zbudować ich modele”). Bryły, kości i klipy pięciu petów Peak Egg z opisu w
B&C/Gra/Góry — plan krainy (propozycja).md, §6: Whistle Pup (Common), Cloud Lamb (Uncommon), Scarf Panda (Rare),
Frostpaw Leopard (Epic), Little Yeti (Legendary).

Metoda, układ (przód = +Z, lewa = +X, ziemia y = 0) i pomocnicze funkcje: pety_lasu_candy.py. Każdy pet ma inną
rodzinę kształtów (gryzoń na zadku, owca-chmurka, panda na czterech łapach, kocię z bardzo długim ogonem, dwunożny
yeti), żeby nie wyglądały jak przemalowane. Kolory ciemniejsze i bardziej nasycone niż paleta na papierze (światło gry
rozjaśnia). Little Yeti to mała wersja rzadkiego potwora Rimebeard Yeti (swiat/gory_potwory/yeti_szronobrody.py):
biała kopuła z płatów ubitego śniegu, granitowe pięści, rogi z oszronionymi czubkami, broda z sopli, kryształ na piersi.

    python -B swiat/postacie/pety_gor_candy.py               # liczby części i kości, bez zapisu
    python -B swiat/postacie/pety_gor_candy.py --zapisz      # dane przebudowy (przebudowa_dane/<id>.json)
"""
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.pety_bagna_candy import _glowa_skoku  # noqa: E402
from swiat.postacie.pety_lasu_candy import MRUG, STRONY, STRONY_, TUSZ, Bryly, _klucze, _mrugniecia, _skok, zapisz  # noqa: E402

ROZ = "FF9DB0"                 # róż wnętrza uszu
SNIEG, SNIEG_C = "F6F9FF", "D4E5FF"
LOD, LOD_C = "8FE8FF", "3FB0F0"


def sniezynka(b, kosc, nazwa, sr, r, kolor, m="swiecacy", obrot=(0, 0, 0)):
    """Płatek śniegu z trzech skrzyżowanych listewek i sześciu krótkich odgałęzień (płaski, w płaszczyźnie XY)."""
    rx, ry, _ = obrot
    for a in (0, 60, 120):
        b.blok(kosc, nazwa, (r * 0.2, r * 2.0, r * 0.16), sr, kolor, (rx, ry, a), m=m)
    for a in range(0, 360, 60):
        x, y = math.sin(math.radians(a)) * r * 0.62, math.cos(math.radians(a)) * r * 0.62
        p = (sr[0] - x, sr[1] + y, sr[2])
        b.blok(kosc, nazwa + " galazka", (r * 0.16, r * 0.62, r * 0.14), p, kolor, (rx, ry, a + 90), m=m)


# ==================================================================== 1. WHISTLE PUP — świstak na zadku (Common)
def swistaczek():
    b = Bryly()
    FUT, FUT_C, KREM, NOS, CH, CH_J = "A86C3A", "7E4E2A", "F2CF98", "3E2418", "E0343F", "FF7A6E"
    el_t, el_g = ((0, 2.75, -0.2), (4.0, 4.4, 3.7)), ((0, 5.8, 0.35), (4.0, 3.3, 3.4))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], FUT)
    b.k("Tulow", "Brzuszek", (4.5, 2.8, 3.9), (0, 1.8, -0.1), FUT)
    b.n("Tulow", "Brzuch", el_t, 0, 2.3, (2.7, 3.3, 0.9), KREM, wysun=-0.3)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], FUT)
    b.k("Glowa", "Pyszczek", (2.5, 1.65, 1.5), (0, 5.0, 1.75), KREM)
    b.k("Glowa", "Nosek", (0.85, 0.55, 0.5), (0, 5.5, 2.48), NOS)
    b.k("Glowa", "Usmiech", (0.95, 0.17, 0.2), (0, 4.62, 2.38), "5A3020")
    for zn, s in STRONY:
        b.blok("Glowa", "Zab", (0.46, 0.72, 0.24), (zn * 0.25, 4.3, 2.2), BIEL_ZEBA, (-10, 0, 0))
        b.k("Glowa", "Ucho", (1.15, 1.05, 0.6), (zn * 1.45, 7.15, 0.05), FUT_C, (0, 0, zn * -18))
        b.k("Glowa", "Ucho srodek", (0.7, 0.65, 0.4), (zn * 1.45, 7.12, 0.3), ROZ, (0, 0, zn * -18))
        b.k("Glowa", "Policzek", (1.4, 1.2, 1.2), (zn * 1.05, 5.05, 1.35), FUT)
    b.oczy("Glowa", el_g, 0.95, 6.1, 1.0, 1.25, "8A5A34", FUT)
    b.rumience("Glowa", el_g, 1.6, 5.35)
    # czerwona chustka z kropkami, węzeł z boku
    b.walec("Tulow", "Chusta", (3.5, 0.75, 3.25), (0, 4.4, 0.15), CH, (-8, 0, 0))
    b.blok("Tulow", "Chusta rog", (1.4, 1.4, 0.35), (0, 3.8, 1.72), CH, (-14, 0, 45))
    for x, y in ((-0.3, 3.95), (0.32, 3.75), (0.0, 3.4)):
        b.k("Tulow", "Kropka", (0.26, 0.26, 0.12), (x, y, 1.92), "FFF4E8")
    b.k("Tulow", "Wezel", (0.75, 0.7, 0.7), (-1.6, 4.35, 0.85), CH_J)
    b.k("Tulow", "Wezel koniec", (0.5, 0.9, 0.3), (-1.85, 3.85, 1.0), CH, (0, 0, -30))
    for zn, s in STRONY:
        # łapki złożone na brzuchu, stopy wystają do przodu (siedzi słupka na zadku)
        b.k("Reka" + s, "Reka", (1.0, 1.7, 1.0), (zn * 1.55, 3.45, 1.15), FUT, (28, 0, zn * -24))
        b.k("Reka" + s, "Lapka", (0.85, 0.72, 0.85), (zn * 1.05, 2.85, 1.75), FUT_C)
        b.k("Noga" + s, "Udo", (1.8, 1.6, 2.0), (zn * 1.45, 1.0, 0.35), FUT)
        b.k("Noga" + s, "Stopa", (1.2, 0.6, 1.75), (zn * 1.3, 0.3, 1.35), FUT_C)
    b.k("Ogon", "Ogon", (1.35, 0.75, 2.1), (0, 0.95, -2.55), FUT_C, (-22, 0, 0))
    b.k("Ogon", "Ogon koniec", (1.0, 0.6, 0.9), (0, 1.35, -3.4), "4A2E1E")
    return b


BIEL_ZEBA = "FFFFFF"


# ==================================================================== 2. CLOUD LAMB — owieczka-chmurka (Uncommon)
def owieczka_chmurka():
    b = Bryly()
    TW, TW_J, NOGI, KOP, DZ, WST = "8A80BA", "B4AADC", "5E5690", "3E3868", "F2B230", "E8414E"
    el_t, el_g = ((0, 3.25, -0.6), (4.0, 3.2, 4.8)), ((0, 4.65, 2.35), (2.7, 2.8, 2.6))
    b.k("Tulow", "Brzuch", (3.3, 2.4, 4.1), (0, 2.85, -0.6), SNIEG_C)
    # wełna = kłębki bitej śmietany na osobnej kości (w psocie nadyma się w kulę)
    b.k("Welna", "Welna", el_t[1], el_t[0], SNIEG)
    i = 0
    for w, krok, rozm in ((-18, 40, 1.9), (22, 40, 2.0), (58, 60, 1.8)):
        for az in range(0 if w != 22 else 20, 360, krok):
            if w < 0 and abs(((az + 180) % 360) - 180) < 30:
                continue                                            # pod szyją miejsce na dzwonek
            b.kier("Welna", "Klebek", el_t, az, w, (rozm, rozm * 0.92, rozm), SNIEG if i % 3 else "EEF4FF", wysun=-0.35)
            i += 1
    b.k("Welna", "Klebek gora", (2.0, 1.7, 2.0), (0, 5.0, -0.9), SNIEG)
    # głowa: liliowa buzia z grzywką z kłębków i oklapniętymi uszami
    b.k("Glowa", "Glowa", el_g[1], el_g[0], TW)
    b.k("Glowa", "Pyszczek", (1.95, 1.35, 1.3), (0, 3.95, 3.3), TW_J)
    for zn, s in STRONY:
        b.k("Glowa", "Chrapka", (0.28, 0.2, 0.18), (zn * 0.38, 4.25, 3.93), KOP)
        b.k("Glowa", "Ucho", (1.55, 0.62, 0.9), (zn * 1.65, 5.0, 2.05), TW, (0, 0, zn * -28))
        b.k("Glowa", "Ucho srodek", (1.1, 0.4, 0.62), (zn * 1.72, 5.0, 2.32), ROZ, (0, 0, zn * -28))
    b.oczy("Glowa", el_g, 0.72, 4.95, 0.82, 1.0, "C08CFF", TW)
    b.buzia("Glowa", ((0, 3.95, 3.3), (1.95, 1.35, 1.3)), 3.7, 0.55, TUSZ, grub=0.14)
    b.rumience("Glowa", el_g, 1.05, 4.3, (0.55, 0.34, 0.2))
    for x, y, z, r in ((-0.6, 5.95, 2.2, 1.1), (0.6, 5.95, 2.2, 1.1), (0.0, 6.2, 2.35, 1.25), (0.0, 5.85, 1.55, 1.2)):
        b.k("Glowa", "Grzywka", (r, r * 0.9, r), (x, y, z), SNIEG)
    # wstążka z dzwonkiem
    b.walec("Tulow", "Wstazka", (2.35, 0.42, 2.2), (0, 3.5, 1.45), WST, (-38, 0, 0))
    b.walec("Tulow", "Dzwonek", (0.85, 0.75, 0.85), (0, 2.8, 2.45), DZ, m="polysk")
    b.k("Tulow", "Dzwonek dol", (1.1, 0.42, 1.1), (0, 2.42, 2.45), DZ, m="polysk")
    b.k("Tulow", "Dzwonek serce", (0.32, 0.32, 0.32), (0, 2.16, 2.5), "8A5A2A")
    for zn, s in STRONY:
        for para, z in (("Przod", 0.85), ("Tyl", -2.05)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (0.82, 2.3, 0.82), (zn * 1.05, 1.25, z), NOGI)
            b.k(g, "Kopytko", (0.98, 0.55, 1.08), (zn * 1.05, 0.28, z + 0.1), KOP)
    b.k("Ogon", "Ogonek", (1.25, 1.2, 1.2), (0, 3.55, -3.25), SNIEG)
    return b


# ==================================================================== 3. SCARF PANDA — panda czerwona w szaliku (Rare)
def pandka():
    b = Bryly()
    RD, RD_J, BI, CI, NOS, PL = "CF5420", "E87A36", "FFF6EA", "3A2420", "2A1A18", "F2B27A"
    SZ1, SZ2 = "2B8FD8", "FFF1D6"
    el_t, el_g = ((0, 2.65, -1.0), (3.4, 2.8, 4.8)), ((0, 4.85, 1.3), (4.5, 3.6, 3.5))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], RD)
    b.k("Tulow", "Brzuch", (2.7, 1.4, 4.0), (0, 1.75, -1.0), CI)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], RD)
    for zn, s in STRONY:
        b.k("Glowa", "Policzek", (1.7, 1.35, 1.1), (zn * 0.95, 4.25, 2.6), BI)
        b.n("Glowa", "Brew", el_g, zn * 0.95, 5.95, (0.78, 0.46, 0.3), BI, wysun=0.02)
        b.n("Glowa", "Lza", el_g, zn * 1.55, 4.55, (0.5, 1.2, 0.25), "9A3414", obrot=zn * -12, wysun=0.0)
        b.k("Glowa", "Ucho", (1.55, 1.75, 0.6), (zn * 1.7, 6.4, 0.9), BI, (0, 0, zn * -28))
        b.k("Glowa", "Ucho srodek", (1.05, 1.25, 0.5), (zn * 1.7, 6.3, 1.08), CI, (0, 0, zn * -28))
    b.k("Glowa", "Pyszczek", (1.6, 1.1, 1.25), (0, 4.2, 2.85), BI)
    b.k("Glowa", "Nosek", (0.68, 0.46, 0.42), (0, 4.55, 3.45), NOS)
    b.oczy("Glowa", el_g, 1.0, 5.15, 1.05, 1.3, "8A4A22", RD)
    b.buzia("Glowa", ((0, 4.2, 2.85), (1.6, 1.1, 1.25)), 3.92, 0.6, TUSZ, grub=0.14)
    # pasiasty szalik (osobna kość — końce powiewają)
    b.walec("Szalik", "Szalik", (3.3, 0.95, 3.05), (0, 3.85, 0.55), SZ1, (-22, 0, 0))
    for dy in (-0.25, 0.25):
        b.walec("Szalik", "Szalik pasek", (3.38, 0.2, 3.12), (0, 3.85 + dy, 0.55 - dy * 0.4), SZ2, (-22, 0, 0))
    b.blok("Szalik", "Szalik koniec", (0.85, 2.1, 0.32), (1.05, 2.85, 1.72), SZ1, (-10, 0, 8))
    for dy in (-0.45, 0.35):
        b.blok("Szalik", "Szalik koniec pasek", (0.89, 0.26, 0.36), (1.05 - dy * 0.14, 2.85 + dy, 1.72 + dy * 0.17), SZ2, (-10, 0, 8))
    for dx in (-0.28, 0.0, 0.28):
        b.k("Szalik", "Fredzel", (0.2, 0.42, 0.2), (1.24 + dx, 1.62, 1.92), SZ2)
    b.blok("Szalik", "Szalik koniec tyl", (0.85, 1.9, 0.32), (-0.75, 3.55, -1.0), SZ1, (62, 0, -14))
    b.blok("Szalik", "Szalik tyl pasek", (0.89, 0.26, 0.36), (-0.75, 3.48, -1.25), SZ2, (62, 0, -14))
    for zn, s in STRONY:
        for para, z in (("Przod", 0.45), ("Tyl", -2.45)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (1.05, 2.0, 1.1), (zn * 0.95, 1.05, z), CI)
            b.k(g, "Lapa", (1.15, 0.62, 1.4), (zn * 0.95, 0.31, z + 0.2), CI)
    # bardzo puszysty ogon w pręgi, zawinięty w górę
    for kosc, r, p, kol in (("Ogon", 1.95, (0, 2.85, -3.75), RD), ("Ogon", 1.9, (0, 3.3, -4.45), PL),
                            ("OgonKoniec", 1.8, (0, 4.0, -4.85), RD), ("OgonKoniec", 1.62, (0, 4.8, -4.95), PL),
                            ("OgonKoniec", 1.35, (0, 5.5, -4.8), "8E3418")):
        b.k(kosc, "Ogon", (r, r, r), p, kol)
    return b


# ==================================================================== 4. FROSTPAW LEOPARD — kocię irbisa (Epic)
def irbis():
    b = Bryly()
    FU, FU_C, CET, CET_S, BI, NOS = "DCE3F2", "B9C3DC", "5E6384", "A3ACC8", "FFFFFF", "F08AA0"
    el_t, el_g = ((0, 2.55, -0.9), (3.2, 2.7, 4.8)), ((0, 4.8, 1.4), (4.3, 3.6, 3.6))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], FU)
    b.k("Tulow", "Brzuch", (2.6, 1.5, 3.8), (0, 1.75, -0.8), BI)
    for az, w in ((70, 30), (100, 8), (125, 35), (150, 10), (-70, 30), (-100, 8), (-125, 35), (-150, 10), (180, 52), (160, 64), (-160, 64)):
        b.kier("Tulow", "Cetka", el_t, az, w, (0.78, 0.72, 0.2), CET, wysun=0.02)
        b.kier("Tulow", "Cetka srodek", el_t, az, w, (0.42, 0.38, 0.22), CET_S, wysun=0.05)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], FU)
    b.k("Glowa", "Pyszczek", (2.05, 1.25, 1.3), (0, 4.05, 2.85), BI)
    b.k("Glowa", "Nosek", (0.6, 0.42, 0.38), (0, 4.42, 3.48), NOS)
    b.oczy("Glowa", el_g, 1.05, 5.1, 1.1, 1.36, "36B8FF", FU)
    b.buzia("Glowa", ((0, 4.05, 2.85), (2.05, 1.25, 1.3)), 3.78, 0.62, TUSZ, grub=0.14)
    b.rumience("Glowa", el_g, 1.75, 4.35, (0.62, 0.38, 0.2))
    for x, y in ((0, 6.55), (0.55, 6.3), (-0.55, 6.3)):
        b.n("Glowa", "Kropka", el_g, x, y, (0.3, 0.3, 0.2), CET, wysun=0.02)
    b.n("Glowa", "Szron", el_g, 0, 6.05, (0.5, 0.7, 0.3), LOD, ksztalt="blok", obrot=45, wysun=0.1, m="swiecacy")
    for zn, s in STRONY:
        b.k("Ucho" + s, "Ucho brzeg", (1.42, 1.5, 0.5), (zn * 1.5, 6.38, 0.88), CET, (0, 0, zn * -22))
        b.k("Ucho" + s, "Ucho", (1.3, 1.4, 0.6), (zn * 1.5, 6.33, 1.02), FU, (0, 0, zn * -22))
        b.k("Ucho" + s, "Ucho srodek", (0.8, 0.9, 0.42), (zn * 1.5, 6.25, 1.25), ROZ, (0, 0, zn * -22))
        b.n("Glowa", "Was", el_g, zn * 1.25, 4.3, (0.9, 0.08, 0.08), "8C96B4", obrot=zn * 8, wysun=0.25)
    # obroża z płatkiem śniegu (świeci)
    b.walec("Tulow", "Obroza", (2.5, 0.34, 2.3), (0, 3.55, 1.15), "3F8FD8", (-35, 0, 0))
    sniezynka(b, "Tulow", "Wisiorek", (0, 2.95, 1.95), 0.5, LOD, obrot=(-10, 0, 0))
    for zn, s in STRONY:
        for para, z in (("Przod", 0.5), ("Tyl", -2.35)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (1.0, 2.1, 1.05), (zn * 0.9, 1.15, z), FU)
            b.k(g, "Lapa", (1.18, 0.7, 1.42), (zn * 0.9, 0.35, z + 0.2), "CFF3FF", m="poswiata")
            b.k(g, "Szron", (0.42, 0.32, 0.3), (zn * 0.9, 0.62, z + 0.85), LOD, m="swiecacy")
    # bardzo długi, puszysty ogon w cętki: trzy kości, na końcu szronowe kryształki
    pkt = ((0, 2.55, -3.2), (0, 2.6, -4.3), (0, 3.0, -5.3), (0, 3.9, -6.0), (0, 5.0, -6.0), (0, 5.85, -5.35))
    n = 13
    for i in range(n):
        t = i / (n - 1) * (len(pkt) - 1)
        a = min(int(t), len(pkt) - 2)
        u = t - a
        p = tuple(pkt[a][j] + (pkt[a + 1][j] - pkt[a][j]) * u for j in range(3))
        r = 1.15 + 0.55 * i / (n - 1)
        kosc = "Ogon" if p[2] > -4.9 else "Ogon2" if p[1] < 4.5 else "OgonKoniec"
        b.k(kosc, "Ogon", (r, r, r), p, FU)
        if i % 2 and i < n - 1:
            b.k(kosc, "Ogon cetka", (r * 0.4, r * 0.38, 0.2), ((1 if i % 4 == 1 else -1) * r * 0.44, p[1], p[2]), CET, (0, 90, 0))
    b.k("OgonKoniec", "Ogon czubek", (1.2, 1.2, 1.2), (0, 6.35, -4.65), CET)
    for a, dl in ((-25, 0.9), (20, 0.75), (0, 1.05)):
        b.blok("OgonKoniec", "Krysztalek", (0.28, dl, 0.28), (math.sin(math.radians(a)) * 0.4, 7.0, -4.45), LOD, (30, 0, -a), m="swiecacy")
    return b


# ==================================================================== 5. LITTLE YETI — mały yeti z latarenką (Legendary)
def yeti_maluch():
    b = Bryly()
    GR, GR_C, LAT = "6C6898", "4E4A7A", "8A5A3A"
    el_t, el_g = ((0, 3.4, -0.25), (5.0, 4.6, 4.2)), ((0, 5.35, 1.3), (3.9, 3.3, 3.2))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], SNIEG)
    # płaty ubitego śniegu jak gont (tył i boki; przód zostaje gładki pod kryształ)
    i = 0
    for w, krok, rozm in ((4, 30, (1.7, 1.25, 0.55)), (34, 32, (1.6, 1.2, 0.55)), (62, 45, (1.45, 1.1, 0.5))):
        for az in range(0, 360, krok):
            if abs(((az + 180) % 360) - 180) < 50 and w < 60:
                continue
            b.kier("Tulow", "Plat", el_t, az, w, rozm, SNIEG if i % 2 else "E3EEFF", wysun=0.05)
            i += 1
    # kryształ na piersi w granitowej oprawie
    b.n("Tulow", "Oprawa", el_t, 0, 2.55, (1.35, 1.35, 0.4), GR, ksztalt="blok", obrot=45, wysun=-0.05)
    b.n("Tulow", "Krysztal", el_t, 0, 2.55, (0.85, 0.85, 0.6), LOD_C, ksztalt="blok", obrot=45, wysun=0.12, m="swiecacy")
    b.n("Tulow", "Krysztal blysk", el_t, -0.15, 2.7, (0.28, 0.28, 0.2), "E8FBFF", ksztalt="blok", obrot=45, wysun=0.42, m="swiecacy")
    # głowa: puchata, z ciemną granitową buzią, wielkimi oczami, rogami i brodą z sopli
    b.k("Glowa", "Glowa", el_g[1], el_g[0], SNIEG)
    b.n("Glowa", "Twarz", el_g, 0, 5.05, (2.9, 2.35, 0.9), GR, wysun=-0.34)
    b.oczy("Glowa", el_g, 0.72, 5.35, 0.92, 1.18, "5FD8FF", GR)
    b.buzia("Glowa", el_g, 4.45, 0.55, "E6F4FF", grub=0.14)
    b.n("Glowa", "Kiel", el_g, 0.2, 4.3, (0.18, 0.26, 0.16), "FFFFFF", wysun=0.12)
    for x, dl in ((-0.75, 0.7), (-0.38, 0.95), (0.0, 1.1), (0.38, 0.95), (0.75, 0.7)):
        b.k("Glowa", "Sopel", (0.3, dl, 0.3), (x, 3.85 - dl * 0.35, 2.4 - abs(x) * 0.35), LOD, m="poswiata")
    for x, y, z, r in ((-0.7, 6.95, 0.9, 1.15), (0.7, 6.95, 0.9, 1.15), (0, 7.1, 1.2, 1.3), (0, 6.7, 2.05, 0.95)):
        b.k("Glowa", "Czupryna", (r, r * 0.8, r), (x, y, z), SNIEG)
    for zn, s in STRONY:
        b.k("Glowa", "Rog", (0.62, 1.45, 0.62), (zn * 1.42, 6.85, 0.95), GR_C, (0, 0, zn * -32))
        b.k("Glowa", "Rog czubek", (0.44, 0.85, 0.44), (zn * 1.85, 7.65, 0.95), LOD, (0, 0, zn * -40), m="swiecacy")
        b.k("Glowa", "Policzek", (1.2, 1.0, 0.9), (zn * 1.45, 4.6, 1.9), SNIEG)
        # ręce: puchate ramię, granitowe przedramię i pięść
        b.k("Reka" + s, "Ramie", (1.6, 1.95, 1.6), (zn * 2.55, 3.75, 0.35), SNIEG)
        b.k("Reka" + s, "Przedramie", (1.3, 1.55, 1.3), (zn * 2.85, 2.6, 0.7), GR)
        b.k("Reka" + s, "Piesc", (1.5, 1.3, 1.45), (zn * 2.95, 1.75, 0.95), GR_C)
        b.k("Reka" + s, "Mankiet", (1.55, 0.7, 1.5), (zn * 2.75, 3.25, 0.5), "E3EEFF")
        # krótkie nogi z granitowymi stopami
        b.k("Noga" + s, "Noga", (1.7, 1.5, 1.7), (zn * 1.25, 1.1, -0.1), SNIEG)
        b.k("Noga" + s, "Stopa", (1.65, 0.75, 2.05), (zn * 1.3, 0.37, 0.4), GR)
        for dx in (-0.45, 0.0, 0.45):
            b.k("Noga" + s, "Palec", (0.5, 0.45, 0.5), (zn * 1.3 + dx, 0.38, 1.38), GR_C)
    # latarenka w lewej pięści (z niebieskim płomieniem)
    lx, lz = 3.0, 1.95
    b.walec("Latarenka", "Raczka", (0.14, 0.75, 0.14), (lx, 1.45, lz - 0.1), LAT, (25, 0, 0))
    b.walec("Latarenka", "Daszek", (0.95, 0.26, 0.95), (lx, 1.08, lz), GR_C)
    b.k("Latarenka", "Daszek czubek", (0.36, 0.36, 0.36), (lx, 1.27, lz), GR_C)
    b.walec("Latarenka", "Szklo", (0.66, 0.62, 0.66), (lx, 0.68, lz), "C8F6FF", m="swiecacy")
    b.k("Latarenka", "Plomyk", (0.32, 0.5, 0.32), (lx, 0.7, lz), "FFFFFF", m="swiecacy")
    for dx, dz in ((0.33, 0.33), (-0.33, 0.33), (0.33, -0.33), (-0.33, -0.33)):
        b.blok("Latarenka", "Slupek", (0.1, 0.66, 0.1), (lx + dx * 0.95, 0.68, lz + dz * 0.95), GR_C)
    b.walec("Latarenka", "Spod", (0.85, 0.2, 0.85), (lx, 0.3, lz), GR_C)
    # dwa unoszące się płatki śniegu (aura legendy)
    sniezynka(b, "Sniezynka1", "Sniezynka", (2.45, 7.4, -0.4), 0.62, "C8F6FF", obrot=(0, 20, 0))
    sniezynka(b, "Sniezynka2", "Sniezynka", (-2.6, 6.5, 0.3), 0.5, "C8F6FF", obrot=(0, -25, 0))
    return b


# ==================================================================== kości (nazwa, rodzic, staw w jednostkach roboczych)
PETY = {
    "swistaczek": {"nazwa": "Whistle Pup", "pl": "Świstaczek", "rzadkosc": "pospolity", "buduj": swistaczek, "wysokosc": 2.3,
                   "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.2, 0)), ("Glowa", "Tulow", (0, 4.55, 0.3)), ("Powieki", "Glowa", (0, 6.1, 0.35)),
        ("RekaL", "Tulow", (1.7, 3.95, 0.7)), ("NogaL", "Tulow", (1.2, 1.1, 0)),
        ("RekaP", "Tulow", (-1.7, 3.95, 0.7)), ("NogaP", "Tulow", (-1.2, 1.1, 0)), ("Ogon", "Tulow", (0, 1.0, -1.9))]},
    "owieczka_chmurka": {"nazwa": "Cloud Lamb", "pl": "Owieczka-Chmurka", "rzadkosc": "zwykly", "buduj": owieczka_chmurka,
                         "wysokosc": 2.5, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 2.4, -0.6)), ("Welna", "Tulow", (0, 3.2, -0.6)), ("Glowa", "Tulow", (0, 3.9, 1.6)),
        ("Powieki", "Glowa", (0, 4.95, 2.35)),
        ("LapaPrzodL", "Tulow", (1.05, 2.3, 0.85)), ("LapaTylL", "Tulow", (1.05, 2.3, -2.05)),
        ("LapaPrzodP", "Tulow", (-1.05, 2.3, 0.85)), ("LapaTylP", "Tulow", (-1.05, 2.3, -2.05)),
        ("Ogon", "Tulow", (0, 3.4, -2.85))]},
    "pandka": {"nazwa": "Scarf Panda", "pl": "Pandka w Szaliku", "rzadkosc": "rzadki", "buduj": pandka, "wysokosc": 2.6,
               "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 2.0, -1.0)), ("Glowa", "Tulow", (0, 3.7, 0.9)), ("Powieki", "Glowa", (0, 5.15, 1.3)),
        ("Szalik", "Tulow", (0, 3.85, 0.55)),
        ("LapaPrzodL", "Tulow", (0.95, 2.0, 0.45)), ("LapaTylL", "Tulow", (0.95, 2.0, -2.45)),
        ("LapaPrzodP", "Tulow", (-0.95, 2.0, 0.45)), ("LapaTylP", "Tulow", (-0.95, 2.0, -2.45)),
        ("Ogon", "Tulow", (0, 2.65, -3.15)), ("OgonKoniec", "Ogon", (0, 3.6, -4.7))]},
    "irbis": {"nazwa": "Frostpaw Leopard", "pl": "Irbis Szronołap", "rzadkosc": "epicki", "buduj": irbis, "wysokosc": 2.75,
              "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.95, -0.9)), ("Glowa", "Tulow", (0, 3.65, 1.0)), ("Powieki", "Glowa", (0, 5.1, 1.4)),
        ("UchoL", "Glowa", (1.35, 5.75, 0.95)), ("UchoP", "Glowa", (-1.35, 5.75, 0.95)),
        ("LapaPrzodL", "Tulow", (0.9, 2.1, 0.5)), ("LapaTylL", "Tulow", (0.9, 2.1, -2.35)),
        ("LapaPrzodP", "Tulow", (-0.9, 2.1, 0.5)), ("LapaTylP", "Tulow", (-0.9, 2.1, -2.35)),
        ("Ogon", "Tulow", (0, 2.55, -3.0)), ("Ogon2", "Ogon", (0, 2.9, -5.0)), ("OgonKoniec", "Ogon2", (0, 4.55, -6.05))]},
    "yeti_maluch": {"nazwa": "Little Yeti", "pl": "Yeti Maluch", "rzadkosc": "legendarny", "buduj": yeti_maluch, "wysokosc": 3.1,
                    "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.8, -0.2)), ("Glowa", "Tulow", (0, 4.4, 1.0)), ("Powieki", "Glowa", (0, 5.35, 1.3)),
        ("RekaL", "Tulow", (2.3, 4.35, 0.3)), ("RekaP", "Tulow", (-2.3, 4.35, 0.3)),
        ("NogaL", "Tulow", (1.2, 1.4, -0.1)), ("NogaP", "Tulow", (-1.2, 1.4, -0.1)),
        ("Latarenka", "RekaL", (3.0, 1.55, 1.75)),
        ("Sniezynka1", "Tulow", (2.45, 7.4, -0.4)), ("Sniezynka2", "Tulow", (-2.6, 6.5, 0.3))]},
}
# ==================================================================== klipy (zasady i kierunki: pety_lasu_candy.py)
# obrót X + = nos w dół, − = w tył; obrót Z + = góra w prawą stronę peta (−X); ręka L na zewnątrz = +Z, P = −Z;
# przesunięcia w studach modelu w grze (sk = study na jednostkę roboczą). 30 kl./s.
def klipy_swistaczek(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                 # siedzi słupka: oddech, rozgląda się, łapki przebierają
    k.cykl("Tulow", "przes", (0, 0.03, 0), czestosc=3)
    k.cykl("Tulow", "obrot", (0, 0, 2), czestosc=1)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (0, 0, 0)), (22, (-4, 26, 5)), (40, (-4, 26, 5)), (48, (-2, -22, -4)),
                                  (66, (-2, -22, -4)), (74, (0, 0, 0)), (90, (0, 0, 0))])
    for s, zn in STRONY_:
        a = 30 if s == "L" else 34
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (a, (0, 0, 0)), (a + 3, (-14, 0, 0)), (a + 6, (0, 0, 0)), (a + 9, (-12, 0, 0)),
                                         (a + 12, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("Ogon", "obrot", (0, 12, 0), czestosc=3)
    _mrugniecia(k, (10, 58), sk)

    k = p.klip("chod", 20, petla=True)                      # kaczkowaty chód na tylnych łapkach, brzuszek się kołysze
    k.cykl("NogaL", "obrot", (32, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (32, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (18, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (18, 0, 0), czestosc=1)
    k.cykl("Tulow", "obrot", (0, 5, 8), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.06, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (3, 0, -5), czestosc=1, faza=-0.12)
    k.cykl("Ogon", "obrot", (0, 18, 0), czestosc=1, faza=-0.3)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (10, 0, 0)), (f(0.42), (-110, 0, zn * 30)), (f(0.62), (-80, 0, zn * 20)),
                                             (f(0.76), (4, 0, 0)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (-20, 0, zn * 10)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.42), (-30, 0, 0)), (f(0.62), (10, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.12)
    _skok(p, "radosc", 36, "Tulow", 0.85, 0.07, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.05, 0.07, dod, glebokosc=0.95)

    # psota: staje słupka (wyprostowany jak strażnik), rozgląda się w dwie strony i gwiżdże — głowa w górę, drgający
    # pyszczek, ogonek sztywno; potem opada z ulgą
    k = p.klip("psota", 90, petla=False)
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (6, (0, -0.06, 0)), (14, (0, 0.26, 0)), (18, (0, 0.24, 0)), (70, (0, 0.24, 0)),
                                  (78, (0, -0.05, 0)), (84, (0, 0.02, 0)), (90, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (6, (5, 0, 0)), (14, (-6, 0, 0)), (70, (-6, 0, 0)), (78, (4, 0, 0)), (90, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (4, 0, 0)), (20, (0, 34, 0)), (28, (0, 34, 0)), (32, (0, -34, 0)), (40, (0, -34, 0)),
                                  (44, (0, 0, 0)), (48, (-22, 0, 0)), (66, (-22, 0, 0)), (74, (6, 0, 0)), (82, (0, 0, 0)), (90, (0, 0, 0))])
    for f0 in range(48, 66, 2):                              # gwizd: drobne drgania głowy
        k.klucz(f0 + 1, "Glowa", przes=(0, 0.02 if f0 % 4 else -0.01, 0))
    k.klucz(0, "Glowa", przes=(0, 0, 0))
    k.klucz(47, "Glowa", przes=(0, 0, 0))
    k.klucz(67, "Glowa", przes=(0, 0, 0))
    k.klucz(90, "Glowa", przes=(0, 0, 0))
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (14, (-34, 0, zn * -6)), (70, (-34, 0, zn * -6)), (78, (8, 0, zn * 14)),
                                         (90, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (14, (-28, 0, 0)), (48, (-28, 0, 0)), (52, (-34, 10, 0)), (56, (-34, -10, 0)),
                                 (60, (-34, 10, 0)), (66, (-28, 0, 0)), (78, (6, 0, 0)), (90, (0, 0, 0))])
    _mrugniecia(k, (44, 84), sk)


def klipy_owieczka_chmurka(p, sk):
    k = p.klip("spoczynek", 96, petla=True)                 # wełna oddycha wolniej niż ciało, przeżuwa, ogonek merda
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=3)
    k.cykl("Welna", "przes", (0, 0.035, 0), czestosc=3, faza=-0.12)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (20, (0, 0, 0)), (28, (6, 0, 6)), (34, (4, 0, 2)), (40, (6, 0, 6)), (46, (4, 0, 2)),
                                  (54, (0, 0, 0)), (66, (-4, -18, -4)), (82, (-4, -18, -4)), (90, (0, 0, 0)), (96, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (60, (0, 0, 0)), (63, (0, 24, 0)), (66, (0, -24, 0)), (69, (0, 24, 0)), (72, (0, 0, 0)),
                                 (96, (0, 0, 0))])
    _mrugniecia(k, (14, 76), sk)

    k = p.klip("chod", 20, petla=True)                      # drobny trucht, wełna podskakuje z opóźnieniem
    for s, _zn in STRONY_:
        k.cykl("LapaPrzod" + s, "obrot", (34, 0, 0), czestosc=1, faza=0.0 if s == "L" else 0.5)
        k.cykl("LapaTyl" + s, "obrot", (34, 0, 0), czestosc=1, faza=0.5 if s == "L" else 0.0)
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.06, 0), faza=-0.2)
    k.cykl("Welna", "przes", (0, 0.05, 0), czestosc=2, faza=-0.35)
    k.cykl("Tulow", "obrot", (0, 3, 3), czestosc=1)
    k.cykl("Glowa", "obrot", (4, 0, -3), czestosc=2, faza=-0.15)
    k.cykl("Ogon", "obrot", (0, 16, 0), czestosc=1, faza=-0.3)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (8, 0, 0)), (f(0.42), (-50, 0, zn * 8)), (f(0.6), (-10, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-8, 0, 0)), (f(0.42), (44, 0, zn * 8)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
        _klucze(k, "Welna", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.06, 0)), (f(0.42), (0, -0.08, 0)), (f(0.55), (0, 0.1, 0)),
                                      (f(0.7), (0, -0.06, 0)), (f(0.85), (0, 0.03, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.1)
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.06, dod, glebokosc=1.1)

    # psota: chowa nóżki i głowę w wełnę — zostaje sama puchata kula — i skacze jak piłka (trzy odbicia, przy
    # pierwszym obrót), potem wysuwa nóżki i otrząsa się
    k = p.klip("psota", 110, petla=False)
    nogi, w_dol = 1.35 * sk, 1.05 * sk
    for s, _zn in STRONY_:
        for para in ("Przod", "Tyl"):
            _klucze(k, "Lapa%s%s" % (para, s), "przes", [(0, (0, 0, 0)), (6, (0, 0, 0)), (14, (0, nogi, 0)), (86, (0, nogi, 0)), (94, (0, 0, 0)),
                                                         (110, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (6, (0, 0, 0)), (14, (0, -0.35 * sk, -0.95 * sk)), (86, (0, -0.35 * sk, -0.95 * sk)),
                                  (94, (0, 0, 0)), (110, (0, 0, 0))])
    _klucze(k, "Welna", "przes", [(0, (0, 0, 0)), (6, (0, -0.04, 0)), (14, (0, 0.1, 0)), (86, (0, 0.1, 0)), (94, (0, 0, 0)), (110, (0, 0, 0))])
    pk = [(0, (0, 0, 0)), (6, (0, 0.04, 0)), (14, (0, -w_dol, 0))]
    for f0, h in ((16, 1.1), (44, 0.65), (64, 0.35)):           # odbicia: przysiad → lot (zawis) → spadek → przysiad
        d = {16: 26, 44: 18, 64: 14}[f0]
        pk += [(f0, (0, -w_dol - 0.06, 0)), (f0 + d * 0.45, (0, -w_dol + h * 0.95, 0)), (f0 + d * 0.55, (0, -w_dol + h, 0)),
               (f0 + d, (0, -w_dol, 0), "liniowo"), (f0 + d + 2, (0, -w_dol - 0.08 * h, 0))]
    pk += [(86, (0, -w_dol, 0)), (94, (0, 0.06, 0)), (100, (0, 0, 0)), (110, (0, 0, 0))]
    _klucze(k, "Tulow", "przes", pk)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (16, (0, 0, 0)), (28, (-20, 180, 0)), (42, (0, 360, 0)), (54, (0, 360, 8)), (62, (0, 360, -6)),
                                  (78, (0, 360, 0)), (94, (0, 360, 0)), (97, (0, 360, 7)), (100, (0, 360, -7)), (103, (0, 360, 4)), (110, (0, 360, 0))])
    _mrugniecia(k, (100,), sk)


def klipy_pandka(p, sk):
    k = p.klip("spoczynek", 96, petla=True)                 # ogon jak wachlarz, szalik na wietrze, przechyla główkę
    k.cykl("Tulow", "przes", (0, 0.018, 0), czestosc=3)
    k.cykl("Ogon", "obrot", (0, 14, 0), czestosc=2)
    k.cykl("OgonKoniec", "obrot", (0, 0, 12), czestosc=2, faza=-0.15)
    k.cykl("Szalik", "obrot", (4, 0, 3), czestosc=4, faza=0.1)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (24, (0, 0, 0)), (32, (0, 8, -18)), (52, (0, 8, -18)), (60, (0, 0, 0)), (96, (0, 0, 0))])
    _mrugniecia(k, (16, 40, 80), sk)

    k = p.klip("chod", 20, petla=True)
    for s, _zn in STRONY_:
        k.cykl("LapaPrzod" + s, "obrot", (34, 0, 0), czestosc=1, faza=0.0 if s == "L" else 0.5)
        k.cykl("LapaTyl" + s, "obrot", (34, 0, 0), czestosc=1, faza=0.5 if s == "L" else 0.0)
    k.cykl("Tulow", "przes", (0, 0.06, 0), czestosc=2, srodek=(0, 0.05, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (0, 3, 3), czestosc=1)
    k.cykl("Glowa", "obrot", (-3, -3, -3), czestosc=1, faza=-0.05)
    k.cykl("Ogon", "obrot", (6, 18, 0), czestosc=1, faza=-0.25, srodek=(-6, 0, 0))
    k.cykl("OgonKoniec", "obrot", (0, 0, 14), czestosc=1, faza=-0.45)
    k.cykl("Szalik", "obrot", (10, 0, 6), czestosc=2, faza=-0.3, srodek=(-8, 0, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (8, 0, 0)), (f(0.42), (-62, 0, zn * 8)), (f(0.6), (-12, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-8, 0, 0)), (f(0.42), (48, 0, zn * 8)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.42), (30, 0, 0)), (f(0.62), (-20, 0, 0)), (f(0.82), (8, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Szalik", "obrot", [(0, (0, 0, 0)), (f(0.42), (-24, 0, 0)), (f(0.62), (18, 0, 0)), (f(0.82), (-8, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.13)
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.06, dod, glebokosc=1.1)

    # psota: staje na tylnych łapach z łapkami w górze („jestem groźna!”), chwieje się, opada i chowa nos w ogon
    k = p.klip("psota", 120, petla=False)
    wst = 0.85 * sk
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (8, (6, 0, 0)), (18, (-58, 0, 0)), (22, (-54, 0, 0)), (30, (-58, 0, 4)), (38, (-56, 0, -4)),
                                  (46, (-58, 0, 0)), (54, (4, 0, 0)), (60, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (8, (0, -0.05, 0)), (18, (0, wst, -0.55 * sk)), (46, (0, wst, -0.55 * sk)), (54, (0, -0.04, 0)),
                                  (60, (0, 0, 0)), (120, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (10, (0, 0, 0)), (18, (-120, 0, zn * 26)), (24, (-128, 0, zn * 34)), (30, (-116, 0, zn * 22)),
                                              (38, (-128, 0, zn * 34)), (46, (-118, 0, zn * 26)), (54, (10, 0, 0)), (60, (0, 0, 0)), (120, (0, 0, 0))])
        _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (10, (0, 0, 0)), (18, (56, 0, zn * 6)), (46, (56, 0, zn * 6)), (54, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (18, (44, 0, 0)), (46, (44, 0, 0)), (54, (0, 0, 0)), (62, (0, 0, 0)),
                                  (72, (18, 62, 10)), (100, (18, 62, 10)), (110, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (18, (24, 0, 0)), (46, (24, 0, 0)), (60, (0, 0, 0)), (70, (-10, 118, 0)), (100, (-10, 118, 0)),
                                 (110, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "OgonKoniec", "obrot", [(0, (0, 0, 0)), (60, (0, 0, 0)), (72, (30, 40, 0)), (100, (30, 40, 0)), (112, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Szalik", "obrot", [(0, (0, 0, 0)), (18, (-20, 0, 0)), (26, (8, 0, 0)), (34, (-12, 0, 0)), (54, (6, 0, 0)), (62, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Powieki", "przes", [(0, (0, 0, 0)), (74, (0, 0, 0)), (78, (0, 0, MRUG * sk)), (100, (0, 0, MRUG * sk)), (104, (0, 0, 0)), (120, (0, 0, 0))])


def _ogon_kota(k, dl, czest=1, amp=(8, 16, 14)):
    k.cykl("Ogon", "obrot", (0, amp[0], 0), czestosc=czest)
    k.cykl("Ogon2", "obrot", (0, amp[1], 0), czestosc=czest, faza=-0.12)
    k.cykl("OgonKoniec", "obrot", (amp[2] * 0.5, amp[2], 0), czestosc=czest, faza=-0.25)


def klipy_irbis(p, sk):
    k = p.klip("spoczynek", 96, petla=True)                 # kocię: długi ogon faluje esem, uszy strzygą, oddech
    k.cykl("Tulow", "przes", (0, 0.016, 0), czestosc=3)
    _ogon_kota(k, 96)
    for s, zn in STRONY_:
        a = 30 if s == "L" else 64
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (a, (0, 0, 0)), (a + 3, (-14, 0, zn * 12)), (a + 7, (4, 0, 0)), (a + 10, (0, 0, 0)), (96, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (40, (0, 0, 0)), (48, (0, -10, 14)), (62, (0, -10, 14)), (70, (0, 0, 0)), (96, (0, 0, 0))])
    _mrugniecia(k, (20, 84), sk)

    k = p.klip("chod", 20, petla=True)                      # miękki, koci krok; ogon wysoko z haczykiem na końcu
    for s, _zn in STRONY_:
        k.cykl("LapaPrzod" + s, "obrot", (32, 0, 0), czestosc=1, faza=0.0 if s == "L" else 0.5)
        k.cykl("LapaTyl" + s, "obrot", (32, 0, 0), czestosc=1, faza=0.5 if s == "L" else 0.0)
    k.cykl("Tulow", "przes", (0, 0.045, 0), czestosc=2, srodek=(0, 0.04, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (0, 3, 2), czestosc=1)
    k.cykl("Glowa", "obrot", (-2, -3, -2), czestosc=1, faza=-0.05)
    _ogon_kota(k, 20, 1, (6, 12, 10))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (8, 0, 0)), (f(0.42), (-64, 0, zn * 8)), (f(0.6), (-12, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-8, 0, 0)), (f(0.42), (50, 0, zn * 8)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (-20, 0, zn * 10)), (f(0.62), (14, 0, 0)), (f(1), (0, 0, 0))])
        for kosc, opoz in (("Ogon", 0.0), ("Ogon2", 0.04), ("OgonKoniec", 0.08)):
            _klucze(k, kosc, "obrot", [(0, (0, 0, 0)), (f(0.42 + opoz), (24, 0, 0)), (f(0.62 + opoz), (-18, 0, 0)), (f(0.85), (6, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.12)
    _skok(p, "radosc", 36, "Tulow", 0.95, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.06, dod, glebokosc=1.1)

    # popis „Snowflake Pounce”: przyczaja się, kręci zadkiem, ogon drga — skok wysoko w przód — lądowanie (uderzenie
    # 0,62: pod łapami rozkwita płatek śniegu, krąg szronu, fala) — dumna poza z ogonem w górze — powrót na miejsce
    k = p.klip("popis", 110, petla=False)
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (10, (0, -0.1, -0.05)), (34, (0, -0.1, -0.05)), (38, (0, -0.14, -0.08)),
                                  (46, (0, 1.15, 0.55)), (50, (0, 1.22, 0.7)), (54, (0, 1.15, 0.85)), (68, (0, 0.0, 1.1), "liniowo"),
                                  (71, (0, -0.12, 1.1)), (76, (0, 0.04, 1.1)), (80, (0, 0, 1.1)), (96, (0, 0, 1.1)), (108, (0, 0, 0)), (110, (0, 0, 0))])
    pk = [(0, (0, 0, 0)), (10, (4, 0, 0))]
    for i, f0 in enumerate(range(14, 34, 4)):                 # kręci zadkiem przed skokiem
        pk.append((f0, (4, 0, 6 if i % 2 else -6)))
    pk += [(34, (4, 0, 0)), (38, (8, 0, 0)), (46, (-24, 0, 0)), (54, (6, 0, 0)), (66, (18, 0, 0)), (71, (6, 0, 0)), (78, (-6, 0, 0)), (96, (-6, 0, 0)),
           (104, (0, 0, 0)), (110, (0, 0, 0))]
    _klucze(k, "Tulow", "obrot", pk)
    for s, zn in STRONY_:
        _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (10, (22, 0, 0)), (38, (26, 0, 0)), (46, (-78, 0, zn * 6)), (56, (-58, 0, 0)), (66, (-8, 0, 0)),
                                              (71, (10, 0, 0)), (78, (0, 0, 0)), (110, (0, 0, 0))])
        _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (10, (-14, 0, 0)), (38, (-20, 0, 0)), (46, (64, 0, zn * 6)), (56, (34, 0, 0)), (66, (-8, 0, 0)),
                                            (71, (0, 0, 0)), (110, (0, 0, 0))])
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (10, (-24, 0, zn * -14)), (38, (-24, 0, zn * -14)), (50, (20, 0, 0)), (71, (-16, 0, 0)),
                                         (80, (6, 0, 0)), (90, (0, 0, 0)), (110, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (10, (-8, 0, 0)), (38, (-8, 0, 0)), (46, (14, 0, 0)), (60, (-10, 0, 0)), (71, (10, 0, 0)), (78, (-16, 0, 6)),
                                  (96, (-16, 0, 6)), (104, (0, 0, 0)), (110, (0, 0, 0))])
    for kosc, d in (("Ogon", 0), ("Ogon2", 2), ("OgonKoniec", 4)):
        pk = [(0, (0, 0, 0)), (10, (-10, 0, 0))]
        if kosc == "OgonKoniec":
            for i, f0 in enumerate(range(14, 34, 3)):
                pk.append((f0, (-10, 0, 22 if i % 2 else -22)))
        pk += [(38 + d, (-10, 0, 0)), (48 + d, (40, 0, 0)), (66 + d, (-20, 0, 0)), (74 + d, (-34, 0, 0)), (96, (-30, 0, 0)), (106, (0, 0, 0)), (110, (0, 0, 0))]
        _klucze(k, kosc, "obrot", pk)
    _mrugniecia(k, (86,), sk)


def klipy_yeti_maluch(p, sk):
    def platki(k, dl, obroty=1):
        for i, kosc in enumerate(("Sniezynka1", "Sniezynka2")):
            kier = 1 if i == 0 else -1
            _klucze(k, kosc, "obrot", [(0, (0, 0, 0)), (dl / 2.0, (0, 180 * kier * obroty, 0)), (dl, (0, 360 * kier * obroty, 0))], "liniowo")
            k.cykl(kosc, "przes", (0.22, 0, 0), czestosc=obroty, faza=0.5 * i)
            k.cykl(kosc, "przes", (0, 0.12, 0.22), czestosc=obroty, faza=0.25 + 0.5 * i)

    k = p.klip("spoczynek", 96, petla=True)                 # ciężki oddech, pięści się kołyszą, latarenka buja, płatki krążą
    k.cykl("Tulow", "przes", (0, 0.03, 0), czestosc=2)
    k.cykl("Tulow", "obrot", (0, 0, 2), czestosc=1)
    k.cykl("RekaL", "obrot", (5, 0, 2), czestosc=2, faza=-0.1)
    k.cykl("RekaP", "obrot", (5, 0, -2), czestosc=2, faza=-0.1)
    k.cykl("Latarenka", "obrot", (9, 0, 5), czestosc=2, faza=-0.3)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (30, (0, 0, 0)), (38, (-6, 18, 0)), (52, (-6, 18, 0)), (60, (4, 0, 10)), (72, (4, 0, 10)),
                                  (80, (0, 0, 0)), (96, (0, 0, 0))])
    platki(k, 96)
    _mrugniecia(k, (14, 64), sk)

    k = p.klip("chod", 24, petla=True)                      # tupiący marsz kołyszącego się bałwanka
    k.cykl("NogaL", "obrot", (30, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (30, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (22, 0, 4), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (22, 0, -4), czestosc=1)
    k.cykl("Tulow", "obrot", (0, 5, 7), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.08, 0), czestosc=2, srodek=(0, 0.06, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (3, 0, -4), czestosc=1, faza=-0.12)
    k.cykl("Latarenka", "obrot", (16, 0, 0), czestosc=1, faza=0.2)
    platki(k, 24)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (14, 0, 0)), (f(0.42), (-130, 0, zn * 30)), (f(0.62), (-100, 0, zn * 20)),
                                             (f(0.76), (6, 0, 0)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (-18, 0, zn * 10)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Latarenka", "obrot", [(0, (0, 0, 0)), (f(0.42), (60, 0, 0)), (f(0.62), (-30, 0, 0)), (f(0.82), (14, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.15)
    for nazwa, dl, wys, gleb in (("radosc", 36, 0.95, None), ("wyklucie", 30, 1.2, 1.25)):
        kk = _skok(p, nazwa, dl, "Tulow", wys, 0.08, dod, glebokosc=gleb)
        platki(kk, dl)

    # popis „Avalanche Roar”: tupnięcie lewą, tupnięcie prawą (kule śniegu ruszają), zamach — RYK z rękami szeroko
    # (uderzenie 0,5: słup światła, kryształy z ziemi, dwie fale) — drży — potem zawstydzone „mew” z główką w ramionach
    k = p.klip("popis", 120, petla=False)
    _klucze(k, "NogaL", "obrot", [(0, (0, 0, 0)), (8, (-40, 0, 8)), (14, (-44, 0, 8)), (18, (6, 0, 0), "liniowo"), (22, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "NogaP", "obrot", [(0, (0, 0, 0)), (22, (0, 0, 0)), (28, (-40, 0, -8)), (32, (-44, 0, -8)), (36, (6, 0, 0), "liniowo"), (40, (0, 0, 0)),
                                  (120, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (8, (0, 0.06, 0)), (18, (0, -0.08, 0)), (22, (0, 0, 0)), (28, (0, 0.06, 0)), (36, (0, -0.08, 0)),
                                  (40, (0, 0, 0)), (50, (0, 0.1, -0.05)), (60, (0, -0.06, 0.12)), (82, (0, -0.06, 0.12)), (92, (0, -0.1, 0)),
                                  (108, (0, -0.1, 0)), (116, (0, 0, 0)), (120, (0, 0, 0))])
    pk = [(0, (0, 0, 0)), (8, (0, 0, -6)), (18, (4, 0, 2)), (28, (0, 0, 6)), (36, (4, 0, -2)), (40, (0, 0, 0)), (50, (-18, 0, 0)), (60, (14, 0, 0))]
    for i, f0 in enumerate(range(62, 82, 2)):                  # drży od ryku
        pk.append((f0, (14, 0, 2 if i % 2 else -2)))
    pk += [(82, (14, 0, 0)), (92, (8, 0, 0)), (108, (8, 0, 0)), (116, (0, 0, 0)), (120, (0, 0, 0))]
    _klucze(k, "Tulow", "obrot", pk)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (40, (0, 0, 0)), (50, (-26, 0, 0)), (60, (10, 0, 0)), (82, (10, 0, 0)), (90, (24, 0, 14)),
                                  (108, (24, 0, 14)), (116, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (82, (0, 0, 0)), (90, (0, -0.16, 0)), (108, (0, -0.16, 0)), (116, (0, 0, 0)), (120, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (8 if s == "L" else 28, (-20, 0, zn * 10)), (18 if s == "L" else 36, (10, 0, 0)),
                                         (40, (0, 0, 0)), (50, (-150, 0, zn * 40)), (60, (-70, 0, zn * 70)), (82, (-70, 0, zn * 70)),
                                         (90, (-40, 0, zn * -30)), (108, (-40, 0, zn * -30)), (116, (0, 0, 0)), (120, (0, 0, 0))])
    _klucze(k, "Latarenka", "obrot", [(0, (0, 0, 0)), (18, (24, 0, 0)), (24, (-14, 0, 0)), (36, (18, 0, 0)), (50, (-40, 0, 0)), (62, (30, 0, 0)),
                                      (72, (-16, 0, 0)), (82, (8, 0, 0)), (96, (0, 0, 0)), (120, (0, 0, 0))])
    platki(k, 120)
    _mrugniecia(k, (88, 100), sk, pol=0.0)
    k.klucz(84, "Powieki", przes=(0, 0, 0))


KLIPY = {"swistaczek": klipy_swistaczek, "owieczka_chmurka": klipy_owieczka_chmurka, "pandka": klipy_pandka, "irbis": klipy_irbis,
         "yeti_maluch": klipy_yeti_maluch}



def sprawdz():
    for pid, o in PETY.items():
        b = o["buduj"]()
        obce = {c["kosc"] for c in b.czesci} - {k[0] for k in o["kosci"]}
        swieci = sum(1 for c in b.czesci if c["m"] == "swiecacy")
        print("%-17s %-17s %3d części, %2d kości, świecących %d%s" % (pid, o["nazwa"], len(b.czesci), len(o["kosci"]), swieci,
                                                                   (" — NIEZNANE KOŚCI %s" % sorted(obce)) if obce else ""))


if __name__ == "__main__":
    sprawdz()
    if "--zapisz" in sys.argv:
        zapisz(PETY, "swiat/postacie/pety_gor_candy.py")
