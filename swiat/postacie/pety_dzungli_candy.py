# -*- coding: utf-8 -*-
"""PETY DŻUNGLI W STYLU CANDY SKY (Paweł, 15.12.2026: „przerób też resztę petów zgodnie z tymi kryteriami co pety
lasu”) — bryły, kości i klipy pięciu petów jajka Dżungli. Metoda, układ i pomocnicze funkcje: pety_lasu_candy.py;
zasady ruchu i efektów: skill .claude/skills/animacje-i-efekty/SKILL.md. Wzór: assets/processed/PetyIkony2D/<id>.png.

    python -B swiat/postacie/pety_dzungli_candy.py       # zapis przebudowa_dane/<id>.json (pięć petów)
    python -B swiat/pety_proba/dane_petow.py             # rigi i dane petów

Wysokość w grze zostaje taka jak przed zmianą (`wysokosc`). Cofnięcie: cały commit (inne kości niż stare dane).
"""
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.pety_bagna_candy import _glowa_skoku, _orbity  # noqa: E402
from swiat.postacie.pety_lasu_candy import (BIEL, MRUG, STRONY, STRONY_, TUSZ, Bryly, _klucze, _mrugniecia,  # noqa: E402
                                            _skok, zapisz)


# ==================================================================== 1. PINEAPPLET — ananas na wakacjach
def ananasik():
    b = Bryly()
    ZO, ZO_J, PO = "CE7A0E", "FFAE1A", "F08A1E"
    el_t = ((0, 3.7, 0), (5.1, 5.9, 4.6))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], ZO)
    # krata: jaśniejsze, zaokrąglone poletka na ciemniejszym miąższu
    for w, n, d in ((-45, 9, 0.92), (-29, 11, 1.0), (-13, 12, 1.06), (3, 12, 1.08), (19, 12, 1.04), (35, 11, 0.96), (51, 8, 0.86)):
        for i in range(n):
            az = ((i + (0.5 if w in (-29, 3, 35) else 0.0)) * 360.0 / n + 180) % 360 - 180
            if -20 < w < 20 and abs(az) < 44:                          # pod okularami i buzią gładko
                continue
            b.kier("Tulow", "Poletko", el_t, az, w, (d, d, 0.3), ZO_J, obrot=45, wysun=-0.1, ksztalt="blok")
    b.n("Tulow", "Twarz", el_t, 0, 3.6, (4.1, 2.9, 1.2), ZO_J, wysun=-0.46)
    el_o = ((0, 3.7, 0.1), (5.1, 5.9, 4.6))
    b.oczy("Tulow", el_o, 1.02, 4.25, 1.05, 1.25, "8A5A34", ZO_J)
    b.n("Tulow", "Usta", el_o, 0, 2.95, (1.0, 0.85, 0.3), "7A2A1E", wysun=0.04)
    b.n("Tulow", "Jezyk", el_o, 0, 2.78, (0.66, 0.42, 0.3), "FF7C93", wysun=0.1)
    b.rumience("Tulow", el_o, 1.6, 2.95, (0.8, 0.5, 0.24))
    # okulary (kość Okulary — w psocie zjeżdżają z oczu)
    for zn, s in STRONY:
        b.n("Okulary", "Okulary ramka", el_o, zn * 1.08, 4.25, (1.95, 1.6, 0.5), "5E3418", wysun=0.5, obrot=zn * -4)
        b.n("Okulary", "Okulary szklo", el_o, zn * 1.08, 4.22, (1.55, 1.22, 0.5), "3B2C4E", wysun=0.6, obrot=zn * -4)
        b.n("Okulary", "Okulary blysk", el_o, zn * 1.08 - 0.3, 4.5, (0.6, 0.26, 0.3), "B9A8E0", wysun=0.78, obrot=32)
        b.blok("Okulary", "Okulary zausznik", (0.24, 0.3, 2.1), (zn * 2.35, 4.45, 1.0), "5E3418", (0, zn * -18, 0))
    b.blok("Okulary", "Okulary mostek", (0.7, 0.3, 0.3), (0, 4.45, 2.75), "5E3418")
    # korona liści
    for i in range(7):
        b.platek("Korona", "Lisc", (0, 6.3, 0), i * 360 / 7, 52, 2.5, 1.15, 0.45, "3C9A2C", zylka="7CCB45")
    for i in range(5):
        b.platek("Korona", "Lisc", (0, 6.4, 0), i * 72 + 20, 28, 3.0, 1.15, 0.45, "55B836", zylka="A6E86B")
    for i in range(3):
        b.platek("Korona", "Lisc", (0, 6.5, 0), i * 120 + 50, 9, 3.3, 1.05, 0.45, "6FCB42", zylka="BDF27E")
    # parasolka z drinka
    rot = (8, 0, 34)
    b.walec("Parasolka", "Patyczek", (0.26, 3.2, 0.26), (-2.25, 6.75, 0.9), "B5763A", rot)
    b.k("Parasolka", "Parasolka", (3.3, 1.25, 3.3), (-2.85, 7.65, 1.0), "FF3D80", rot)
    for i in range(3):
        b.k("Parasolka", "Parasolka pasek", (0.42, 1.36, 3.24), (-2.85, 7.66, 1.0), "FF8CC4", (8, i * 60, 34) if i == 0 else (8, 0, 34))
    b.k("Parasolka", "Parasolka czubek", (0.42, 0.6, 0.42), (-3.25, 8.28, 1.08), "FFD23D", rot)
    for zn, s in STRONY:
        b.k("Reka" + s, "Raczka", (1.05, 1.9, 1.05), (zn * 2.7, 2.95, 0.5), PO, (0, 0, zn * 34))
        b.k("Reka" + s, "Dlon", (0.95, 0.95, 0.95), (zn * 3.2, 2.2, 0.7), PO)
        b.k("Noga" + s, "Nozka", (1.35, 1.5, 1.5), (zn * 1.05, 0.72, 0.15), PO)
        b.k("Noga" + s, "Stopka", (1.4, 0.7, 1.8), (zn * 1.08, 0.36, 0.4), "DB7412")
    # sok w łapce
    b.walec("RekaL", "Kubek", (1.35, 1.6, 1.35), (3.35, 2.75, 1.45), "FF9A2E")
    b.walec("RekaL", "Kubek rant", (1.5, 0.5, 1.5), (3.35, 3.6, 1.45), "DDF3FF")
    b.walec("RekaL", "Kubek wieczko", (1.6, 0.2, 1.6), (3.35, 3.9, 1.45), BIEL)
    for i in range(4):
        b.walec("RekaL", "Slomka", (0.26, 0.42, 0.26), (3.45 + 0.05 * i, 4.15 + 0.4 * i, 1.45), "3CB84A" if i % 2 else BIEL, (0, 0, -8))
    b.walec("RekaL", "Slomka", (0.26, 0.8, 0.26), (3.9, 5.6, 1.45), "3CB84A", (0, 0, -62))
    return b


# ==================================================================== 2. LAZY SLOTH — leniwiec z poduszką
def leniwczyk():
    b = Bryly()
    BR, BR_C, KREM, PLA = "8C5C3A", "6B4227", "F0CFA2", "5A3622"
    NI, NI_C, BLE, ZL = "2C5CCB", "20469E", "BFE4FF", "FFC83A"
    el_t, el_g = ((0, 2.4, -0.1), (4.8, 4.6, 4.2)), ((0, 5.35, 0.3), (4.9, 4.1, 4.1))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], BR)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], BR)
    b.n("Glowa", "Twarz", el_g, 0, 5.05, (3.9, 2.9, 0.9), KREM, wysun=-0.2)
    el_f = ((0, 5.35, 0.5), (4.9, 4.1, 4.1))
    for zn, s in STRONY:
        b.n("Glowa", "Plama oka " + s, el_f, zn * 1.12, 5.15, (1.65, 1.2, 0.4), PLA, obrot=zn * -18, wysun=-0.02)
        b.n("Glowa", "Oko " + s, el_f, zn * 1.05, 5.2, (0.9, 1.0, 0.5), TUSZ, wysun=0.1)
        b.n("Glowa", "Blysk " + s, el_f, zn * 1.05 - 0.16, 5.42, (0.34, 0.34, 0.24), BIEL, wysun=0.32)
        # powieki: w spoczynku ZAMKNIĘTE (śpi); klip cofa je o MRUG, gdy na chwilę otwiera oczy
        b.n("Powieki", "Powieka " + s, el_f, zn * 1.05, 5.18, (1.14, 1.16, 0.6), PLA, wysun=0.3)
        for dx, kat in ((-0.3, -28), (0.0, 0), (0.3, 28)):
            b.n("Powieki", "Powieka kreska " + s, el_f, zn * 1.05 + dx, 5.06 + abs(dx) * 0.3, (0.44, 0.17, 0.2), TUSZ, obrot=kat, wysun=0.6)
    b.k("Glowa", "Nosek", (0.95, 0.62, 0.5), (0, 4.72, 2.5), "4A2818")
    b.buzia("Glowa", el_f, 4.2, 0.95, "4A2818", grub=0.16)
    b.rumience("Glowa", el_f, 1.6, 4.3, (0.7, 0.42, 0.2))
    # szlafmyca: kopuła w romby, błękitny rant, ogon z pomponem (kość Pompon dogania ruch)
    el_c = ((0, 6.9, 0.1), (4.8, 3.6, 4.4))
    b.k("Czapka", "Czapka", el_c[1], el_c[0], NI)
    b.k("Czapka", "Czapka rant", (5.25, 1.15, 4.75), (0, 6.5, 0.15), BLE)
    for az, w in ((-38, 34), (6, 30), (52, 36), (105, 34), (160, 32), (215, 34), (265, 36), (20, 66), (200, 64)):
        b.kier("Czapka", "Romb", el_c, az, w, (0.5, 0.5, 0.24), ZL, obrot=45, wysun=-0.02, ksztalt="blok")
    for kosc, x, y, d in (("Czapka", 0.75, 8.1, 2.9), ("Czapka", 1.55, 8.35, 2.3), ("Pompon", 2.3, 8.15, 1.8), ("Pompon", 2.85, 7.6, 1.45),
                          ("Pompon", 3.15, 6.95, 1.15)):
        b.k(kosc, "Czapka ogon", (d, d, d), (x, y, -0.1), NI if kosc == "Czapka" else NI_C)
    b.k("Pompon", "Pompon", (1.4, 1.4, 1.4), (3.25, 6.1, -0.1), "EAF7FF")
    # poduszka w objęciach
    b.k("Poduszka", "Poduszka", (3.9, 3.1, 1.6), (0, 2.45, 2.35), "EEF2FF", (-6, 0, 5))
    for x, y in ((1.5, 1.15), (-1.5, 1.2), (1.45, -1.2), (-1.55, -1.1)):
        b.k("Poduszka", "Poduszka rog", (1.15, 1.0, 0.8), (x, 2.45 + y, 2.35 - y * 0.1), "DCE4FA", (0, 0, 45 if x * y > 0 else -45))
    for zn, s in STRONY:
        b.k("Reka" + s, "Ramie", (1.35, 2.9, 1.35), (zn * 2.2, 2.95, 1.1), BR, (-58, zn * 8, 0))
        b.k("Reka" + s, "Lapa", (1.2, 1.1, 1.5), (zn * 1.75, 2.35, 2.55), BR_C, (0, zn * -38, 0))
        b.k("Noga" + s, "Noga", (1.75, 1.6, 2.7), (zn * 1.45, 0.8, 1.25), BR, (0, zn * 14, 0))
        b.k("Noga" + s, "Stopa", (1.45, 1.45, 0.9), (zn * 1.7, 0.85, 2.5), BR_C, (0, zn * 14, 0))
        for i in (-1, 0, 1):
            b.k("Reka" + s, "Pazur", (0.85, 0.34, 0.36), (zn * 1.15, 2.35 + i * 0.36, 3.12), "FFF0CF", (0, zn * 12, zn * i * 8))
            b.k("Noga" + s, "Pazur", (0.34, 0.72, 0.36), (zn * 1.7 + i * 0.4, 1.15, 2.95), "FFF0CF")
    b.k("Tulow", "Ogonek", (1.0, 0.9, 0.9), (0, 0.8, -2.1), BR_C)
    return b


# ==================================================================== 3. TOUCANET — tukan-odkrywca
def tukanik():
    b = Bryly()
    GR, GR_C, LIM, KREM = "262A48", "171A32", "A9DB34", "FFEFAE"
    NB, POM, CZE = "2E74E0", "FF8A1A", "E8321F"
    KH, KH_C, OL = "CFA765", "AD8443", "6C7A2E"
    el_t, el_g = ((0, 3.05, -0.1), (4.0, 4.5, 3.7)), ((0, 6.15, 0.1), (4.2, 3.8, 3.9))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], GR)
    b.n("Tulow", "Piers", el_t, 0, 3.75, (2.7, 2.9, 0.9), KREM, wysun=-0.22)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], GR)
    b.n("Glowa", "Podgardle", el_g, 0, 5.0, (2.7, 1.7, 0.8), KREM, wysun=-0.12)
    for zn, s in STRONY:
        b.n("Glowa", "Maska", el_g, zn * 1.25, 6.2, (2.0, 2.3, 0.6), LIM, wysun=-0.1)
        b.k("Skrzydlo" + s, "Skrzydlo", (1.2, 3.3, 2.6), (zn * 2.05, 3.3, -0.2), GR_C, (0, 0, zn * 12))
        for z, dl in ((0.6, 1.2), (-0.2, 1.5), (-1.0, 1.3)):
            b.k("Skrzydlo" + s, "Lotka", (0.75, dl, 1.05), (zn * 2.45, 1.95, z), NB if z == -0.2 else "1E4FA8", (0, 0, zn * 10))
        b.walec("Noga" + s, "Noga", (0.5, 1.1, 0.5), (zn * 0.95, 0.75, 0.1), "4FA6F2")
        b.k("Noga" + s, "Stopa", (0.95, 0.5, 1.1), (zn * 0.95, 0.26, 0.35), "4FA6F2")
        for i in (-1, 0, 1):
            b.k("Noga" + s, "Palec", (0.42, 0.4, 0.95), (zn * 0.95 + i * 0.4, 0.21, 0.95), "3A8ADB", (0, i * 18, 0))
    el_o = ((0, 6.15, 0.1), (4.5, 4.1, 4.2))
    b.oczy("Glowa", el_o, 1.35, 6.35, 1.2, 1.45, "5E7A1E", LIM)
    # dziób: górna i dolna połowa osobno (kość DziobDol kłapie)
    b.k("Dziob", "Dziob nasada", (2.0, 1.95, 2.2), (0, 5.65, 2.5), POM)
    b.k("Dziob", "Dziob", (1.9, 1.85, 2.4), (0, 5.72, 3.5), POM)
    b.k("Dziob", "Dziob pas", (1.72, 1.7, 1.5), (0, 5.62, 4.45), "6CC23A", (8, 0, 0))
    b.k("Dziob", "Dziob koniec", (1.5, 1.5, 1.7), (0, 5.35, 5.05), CZE, (22, 0, 0))
    b.k("Dziob", "Dziob haczyk", (0.95, 1.1, 1.0), (0, 4.9, 5.6), CZE, (36, 0, 0))
    b.k("Dziob", "Dziob blysk", (0.4, 0.24, 1.7), (-0.42, 6.5, 3.4), "FFC27A", (2, 4, 0))
    b.k("DziobDol", "Dziob dol", (1.55, 0.85, 3.2), (0, 4.85, 3.3), "E2551A", (4, 0, 0))
    b.k("DziobDol", "Jezyk", (0.8, 0.4, 2.2), (0, 5.15, 3.4), "C22B3C", (4, 0, 0))
    # hełm odkrywcy
    b.k("Kapelusz", "Helm", (4.4, 3.0, 4.2), (0, 8.0, -0.25), KH, (-11, 0, 0))
    b.k("Kapelusz", "Helm rondo", (5.7, 0.62, 5.7), (0, 7.82, -0.2), KH, (-11, 0, 0))
    b.k("Kapelusz", "Helm rondo spod", (5.3, 0.55, 5.3), (0, 7.68, -0.2), KH_C, (-11, 0, 0))
    b.k("Kapelusz", "Helm opaska", (4.6, 0.95, 4.4), (0, 8.2, -0.25), OL, (-11, 0, 0))
    for az in (0, 90, 180, 270):
        a = math.radians(az)
        b.k("Kapelusz", "Helm szew", (0.2, 3.06, 2.1), (math.sin(a) * 1.08, 8.04, -0.25 + math.cos(a) * 1.02), KH_C, (0, az, 0))
    b.k("Kapelusz", "Helm guzik", (0.7, 0.5, 0.7), (0, 9.5, -0.45), KH_C)
    for i, az in enumerate((-22, 0, 22)):
        a = math.radians(180 + az)
        b.k("Ogon", "Ogon pioro", (0.85, 0.4, 3.4 if az == 0 else 2.9), (math.sin(a) * 2.3 * 0.9, 1.15 - 0.1 * abs(i - 1), math.cos(a) * 2.9), NB if az else "4B92F5", (-14, az, 0))
    b.k("Ogon", "Ogon nasada", (1.8, 0.9, 1.6), (0, 1.75, -1.7), GR_C, (-14, 0, 0))
    # laska (własna kość — w marszu stuka o ziemię)
    b.walec("Laska", "Laska", (0.42, 3.0, 0.42), (2.95, 1.55, 1.25), "7F4C22", (0, 0, 2))
    b.walec("Laska", "Laska", (0.46, 2.0, 0.46), (2.9, 3.9, 1.25), "8F5A2B", (0, 0, 4))
    b.k("Laska", "Laska galka", (0.9, 0.75, 0.9), (2.82, 5.0, 1.25), "A56B35")
    b.k("Laska", "Laska sek", (0.6, 0.6, 0.6), (2.98, 2.95, 1.25), "6B3E1A")
    b.k("SkrzydloL", "Skrzydlo dlon", (1.1, 1.2, 1.5), (2.65, 3.7, 0.85), GR_C)
    return b


# ==================================================================== 4. RUIN IDOL — posążek z ruin (epicki)
def posazek():
    b = Bryly()
    KA, KA_J, KA_C, CIE = "86898A", "A3A6A4", "63686B", "363B40"
    CY, MECH, MECH_C = "22D9EC", "6DB33A", "4C8E28"

    def glaz(kosc, nazwa, s, p, c, faz=0.36):
        """Kamień o ściętych krawędziach: trzy nakładające się bloki zamiast jednej ostrej kostki."""
        for i, (a, bb, cc) in enumerate(((0, 1, 1), (1, 0, 1), (1, 1, 0))):
            b.blok(kosc, nazwa, (s[0] - a * faz, s[1] - bb * faz, s[2] - cc * faz), p, c)

    glaz("Tulow", "Tulow", (3.2, 2.7, 2.3), (0, 2.55, 0), KA_C)
    b.blok("Tulow", "Szyja", (2.2, 0.8, 1.7), (0, 4.0, 0), CIE)
    b.blok("Tulow", "Pas", (3.3, 0.62, 2.42), (0, 1.7, 0), CIE)
    b.blok("Tulow", "Pas swiatlo", (3.38, 0.22, 2.5), (0, 1.7, 0), CY, m="swiecacy")
    for x, y, dl, kat in ((-0.7, 3.2, 0.9, 40), (-0.35, 2.75, 0.7, -35), (0.9, 2.6, 0.7, 60)):
        b.blok("Tulow", "Pekniecie", (dl, 0.1, 0.1), (x, y - 0.1, 1.15), CIE, (0, 0, kat))
    glaz("Glowa", "Glowa", (4.9, 3.4, 4.0), (0, 5.85, 0.05), KA, 0.44)
    glaz("Glowa", "Opaska", (5.3, 1.15, 4.4), (0, 7.35, 0.05), KA_J, 0.3)
    for x in (-1.55, 0, 1.55):                                         # świecące krzyżyki na czole
        d = 0.86 if x == 0 else 0.7
        b.blok("Glowa", "Krzyzyk", (d, 0.24, 0.14), (x, 7.38, 2.25), CY, m="swiecacy")
        b.blok("Glowa", "Krzyzyk", (0.24, d, 0.14), (x, 7.38, 2.25), CY, m="swiecacy")
    b.blok("Glowa", "Krzyzyk tyl", (0.9, 0.24, 0.14), (0, 7.38, -2.16), CY, m="swiecacy")
    b.blok("Glowa", "Krzyzyk tyl", (0.24, 0.9, 0.14), (0, 7.38, -2.16), CY, m="swiecacy")
    for zn, s in STRONY:
        b.blok("Glowa", "Brew", (1.95, 0.5, 0.5), (zn * 1.1, 6.6, 2.1), KA_J, (0, 0, zn * 9))
        b.blok("Glowa", "Oczodol", (1.55, 1.2, 0.2), (zn * 1.15, 5.85, 2.0), CIE)
        b.k("Glowa", "Oko " + s, (1.02, 1.02, 0.36), (zn * 1.15, 5.85, 2.12), CY, m="swiecacy")
        b.k("Glowa", "Oko blysk " + s, (0.36, 0.36, 0.2), (zn * 1.15 - 0.2, 6.08, 2.32), BIEL)
        b.blok("Powieki", "Powieka " + s, (1.6, 1.24, 0.3), (zn * 1.15, 5.85, 2.3 - MRUG), KA)
        b.blok("Powieki", "Powieka kreska " + s, (1.3, 0.16, 0.34), (zn * 1.15, 5.65, 2.32 - MRUG), CIE)
        glaz("Glowa", "Ucho", (0.8, 1.7, 1.5), (zn * 2.65, 5.8, 0.1), KA_C, 0.24)
        glaz("Reka" + s, "Reka", (1.25, 2.1, 1.4), (zn * 2.4, 2.8, 0.1), KA, 0.28)
        glaz("Reka" + s, "Piesc", (1.5, 1.05, 1.7), (zn * 2.5, 1.6, 0.15), KA_J, 0.28)
        b.blok("Reka" + s, "Reka znak", (0.14, 0.2, 1.0), (zn * 3.04, 3.0, 0.1), CY, m="swiecacy")
        b.blok("Reka" + s, "Reka znak", (0.14, 0.7, 0.2), (zn * 3.04, 2.7, 0.42), CY, m="swiecacy")
        b.k("Reka" + s, "Mech", (1.5, 0.66, 1.55), (zn * 2.42, 3.85, 0.05), MECH)
        b.k("Reka" + s, "Mech zwis", (0.5, 0.9, 0.6), (zn * 2.9, 3.55, 0.5), MECH_C)
        glaz("Noga" + s, "Noga", (1.5, 1.4, 1.7), (zn * 0.98, 0.72, 0.0), KA_C, 0.28)
        b.blok("Noga" + s, "Palce", (1.4, 0.55, 0.5), (zn * 0.98, 0.3, 0.95), KA_J)
    glaz("Glowa", "Nos", (0.9, 1.7, 0.8), (0, 5.55, 2.25), KA_J, 0.22)
    glaz("Glowa", "Usta", (2.1, 0.95, 0.5), (0, 4.5, 1.98), KA_J, 0.22)
    b.blok("Glowa", "Usta szpara", (1.5, 0.2, 0.2), (0, 4.46, 2.2), CIE)
    for zn, _s in STRONY:
        b.blok("Glowa", "Usta kacik", (0.2, 0.36, 0.2), (zn * 0.72, 4.36, 2.2), CIE)
    b.k("Glowa", "Lza", (0.3, 0.62, 0.22), (1.45, 5.05, 2.1), CY, m="swiecacy")
    for x, y, z, d in ((-2.2, 7.9, 1.2, 1.2), (-2.5, 7.4, 0.2, 1.0), (2.1, 7.95, -0.6, 1.3), (2.45, 7.2, 1.4, 0.9), (0.6, 7.95, -1.8, 1.2)):
        b.k("Glowa", "Mech", (d, d * 0.6, d), (x, y, z), MECH if d > 1 else MECH_C)
    # pióropusz: wachlarz piór, środkowe najwyższe
    for kat, dl, kol, zyl in ((0, 3.5, "E8392B", "FF8A5C"), (26, 3.1, "3FA832", "9BE35A"), (-26, 3.1, "3FA832", "9BE35A"), (50, 2.7, "E8392B", "FF8A5C"),
                              (-50, 2.7, "E8392B", "FF8A5C"), (72, 2.3, "F08A1E", "FFC65A"), (-72, 2.3, "F08A1E", "FFC65A")):
        x = kat / 72.0 * 1.75
        b.lisc("Pioropusz", "Pioro", (x, 7.75, -0.15 - abs(kat) * 0.004), (-4, 0, -kat * 0.85), dl, 1.15, kol, zyl, 0.42)
    # dwa kamyki z runą krążą wokół (kości Kamien1, Kamien2)
    for i, (x, y) in enumerate(((4.3, 4.4), (-4.3, 5.8))):
        glaz("Kamien%d" % (i + 1), "Kamien", (0.85, 1.0, 0.8), (x, y, 0.0), KA_J, 0.22)
        b.blok("Kamien%d" % (i + 1), "Kamien runa", (0.9, 0.2, 0.86), (x, y, 0.0), CY, m="swiecacy")
    return b


# ==================================================================== 5. JAGUAR CUB — jaguarek w wianku (legendarny)
def jaguarek():
    b = Bryly()
    PO, PO_C, KREM, CZ, TUR, TUR_J = "FF7A10", "D85F08", "FFE7C2", "241A22", "17A99A", "5FE6D4"
    el_t, el_g = ((0, 2.35, -1.2), (3.1, 2.9, 4.6)), ((0, 5.3, 0.8), (5.6, 4.4, 4.5))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], PO)
    b.n("Tulow", "Piers", el_t, 0, 2.3, (2.0, 2.0, 0.8), KREM, wysun=-0.1)
    for az, w, d in ((180, 62, 0.62), (140, 48, 0.6), (222, 46, 0.6), (100, 34, 0.66), (262, 32, 0.66), (180, 34, 0.6), (128, 16, 0.6),
                     (234, 14, 0.6), (75, 14, 0.55), (286, 12, 0.55), (155, 10, 0.5), (206, 8, 0.5)):
        b.kier("Tulow", "Cetka", el_t, az, w, (d, d * 0.9, 0.2), CZ)
        if d >= 0.6:                                                   # rozety: pomarańczowy środek cętki
            b.kier("Tulow", "Cetka srodek", el_t, az, w, (d * 0.45, d * 0.4, 0.24), PO_C, wysun=0.02)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], PO)
    for zn, s in STRONY:
        # wielkie turkusowe oczy z rzęsą
        x = zn * 1.32
        b.n("Glowa", "Oko obwodka " + s, el_g, x, 5.3, (1.68, 1.8, 0.5), CZ, wysun=0.0)
        b.n("Glowa", "Oko " + s, el_g, x, 5.26, (1.38, 1.52, 0.5), TUR, wysun=0.08)
        b.n("Glowa", "Oko jasne " + s, el_g, x, 4.86, (0.95, 0.6, 0.34), TUR_J, wysun=0.2)
        b.n("Glowa", "Zrenica " + s, el_g, x, 5.32, (0.8, 1.02, 0.4), TUSZ, wysun=0.2)
        b.n("Glowa", "Blysk " + s, el_g, x - 0.2, 5.66, (0.46, 0.48, 0.3), BIEL, wysun=0.34)
        b.n("Glowa", "Blysk maly " + s, el_g, x + 0.24, 5.0, (0.22, 0.22, 0.22), BIEL, wysun=0.36)
        b.n("Glowa", "Rzesa", el_g, zn * 2.08, 5.95, (0.75, 0.22, 0.24), CZ, obrot=zn * 34, wysun=0.06)
        b.n("Powieki", "Powieka " + s, el_g, x, 5.28, (1.8, 1.92, 0.66), PO, wysun=0.28)
        b.n("Powieki", "Powieka kreska " + s, el_g, x, 5.0, (1.3, 0.2, 0.22), CZ, wysun=0.58)
        for c in b.czesci[-2:]:
            c["p"][2] = round(c["p"][2] - MRUG, 3)
        b.k("Glowa", "Policzek", (1.6, 1.25, 1.2), (zn * 0.62, 4.08, 2.55), KREM)
        b.k("Ucho" + s, "Ucho", (1.95, 1.95, 1.0), (zn * 2.15, 7.25, 0.45), CZ, (0, 0, zn * -18))
        b.k("Ucho" + s, "Ucho srodek", (1.15, 1.15, 0.7), (zn * 2.1, 7.15, 0.75), "FF9DB0", (0, 0, zn * -18))
        for xx, yy, d in ((2.35, 4.6, 0.4), (2.5, 5.25, 0.36), (1.95, 4.0, 0.36), (0.42, 6.62, 0.36), (0.85, 6.85, 0.3)):
            b.n("Glowa", "Cetka", el_g, zn * xx, yy, (d, d * 1.15, 0.18), CZ)
        for yy, kat in ((4.2, 6), (3.9, -10)):
            b.blok("Glowa", "Was", (1.5, 0.09, 0.09), (zn * 2.0, yy, 2.5), CZ, (0, zn * 22, zn * kat))
        for az, w in ((118, 10), (140, 34), (165, 8)):
            b.kier("Glowa", "Cetka", el_g, zn * az, w, (0.55, 0.55, 0.2), CZ)
        for para, z in (("Przod", 0.45), ("Tyl", -2.7)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (1.2, 2.1, 1.3), (zn * 0.95, 1.2, z), PO)
            b.k(g, "Lapa", (1.3, 0.8, 1.6), (zn * 0.98, 0.4, z + 0.2), KREM)
            b.k(g, "Cetka", (0.2, 0.42, 0.42), (zn * 1.52, 1.45, z), CZ)
            b.k(g, "Cetka", (0.2, 0.34, 0.34), (zn * 1.5, 0.98, z - 0.3), CZ)
    b.n("Glowa", "Cetka", el_g, 0, 6.55, (0.34, 0.5, 0.18), CZ)
    b.k("Glowa", "Nosek", (0.95, 0.6, 0.5), (0, 4.55, 3.12), "6B3A2A")
    b.buzia("Glowa", ((0, 4.1, 2.5), (2.6, 1.5, 1.5)), 3.95, 0.8, "3A1E12", grub=0.15)
    b.rumience("Glowa", el_g, 1.95, 4.25, (0.7, 0.42, 0.2))
    # otwarta paszcza (kość Paszcza): schowana w głowie o MRUG, ryk wysuwa ją przed pyszczek
    z0 = 3.02 - MRUG
    b.k("Paszcza", "Paszcza", (1.35, 1.35, 0.5), (0, 3.72, z0), "6E1B2A")
    b.k("Paszcza", "Jezyk", (0.85, 0.6, 0.4), (0, 3.4, z0 + 0.14), "FF6F8C")
    for zn, _s in STRONY:
        b.k("Paszcza", "Kiel", (0.24, 0.42, 0.24), (zn * 0.38, 4.12, z0 + 0.2), BIEL)
    # wianek: liście dookoła i trzy kwiaty z przodu (kość Wianek — podskakuje)
    for az in (-100, -62, -30, 30, 62, 100, 145, 180, -145):
        a = math.radians(az)
        b.platek("Wianek", "Lisc wianka", (math.sin(a) * 1.75, 7.05, 0.75 + math.cos(a) * 1.5), az, 66, 1.5, 0.8, 0.36, "4FA834" if abs(az) % 60 else "6CC93F")
    b.kwiat("Wianek", "Kwiat wianka", (0, 7.55, 2.2), -24, 0, 1.15, "FF5C96", "FFD23D", m_srodka="swiecacy")
    for zn, _s in STRONY:
        b.kwiat("Wianek", "Kwiat boczny", (zn * 1.4, 7.4, 1.85), -24, zn * 32, 0.88, "B36AF0", "FFE27A", m_srodka="swiecacy")
    b.kwiat("Wianek", "Kwiat tyl", (0, 7.25, -0.75), -30, 180, 0.9, "FF8CC4", "FFD23D")
    # korale z klejnotem
    for i in range(9):
        a = math.radians((i - 4) * 27)
        if i != 4:
            b.k("Tulow", "Koral", (0.46, 0.46, 0.46), (math.sin(a) * 1.5, 3.15 - 0.5 * math.cos(a), -0.2 + math.cos(a) * 1.5), TUR_J if i % 2 else TUR)
    b.blok("Tulow", "Klejnot", (0.78, 0.78, 0.4), (0, 2.45, 1.55), "2FE0CE", (0, 0, 45), m="swiecacy")
    b.blok("Tulow", "Klejnot srodek", (0.4, 0.4, 0.46), (0, 2.45, 1.57), "C8FFF6", (0, 0, 45), m="swiecacy")
    # ogon: pomarańczowy z czarnymi pierścieniami i czarnym końcem
    for i, (x, y, z, d) in enumerate(((0.1, 2.5, -3.5, 1.0), (0.45, 2.45, -4.1, 0.92), (0.95, 2.75, -4.5, 0.88), (1.35, 3.35, -4.65, 0.86), (1.5, 4.05, -4.65, 0.86),
                                      (1.4, 4.7, -4.6, 0.9), (1.1, 5.25, -4.5, 0.98))):
        b.k("Ogon" if i < 4 else "OgonKoniec", "Ogon", (d, d * 1.1, d), (x, y, z), CZ if i in (2, 4, 6) else PO)
    return b


# ==================================================================== kości (nazwa, rodzic, staw w jednostkach roboczych)
PETY = {
    "ananasik": {"nazwa": "Pineapplet", "buduj": ananasik, "wysokosc": 2.55, "glowa": "Korona", "kosci": [
        ("Tulow", "Root", (0, 0.9, 0)), ("Okulary", "Tulow", (0, 4.3, 2.4)), ("Powieki", "Tulow", (0, 4.25, 0.1)),
        ("Korona", "Tulow", (0, 6.3, 0)), ("Parasolka", "Tulow", (-1.5, 5.6, 0.75)),
        ("RekaL", "Tulow", (2.3, 3.6, 0.3)), ("NogaL", "Tulow", (1.0, 1.3, 0)),
        ("RekaP", "Tulow", (-2.3, 3.6, 0.3)), ("NogaP", "Tulow", (-1.0, 1.3, 0))]},
    "leniwczyk": {"nazwa": "Lazy Sloth", "buduj": leniwczyk, "wysokosc": 2.35, "glowa": "Czapka", "kosci": [
        ("Tulow", "Root", (0, 0.6, 0)), ("Glowa", "Tulow", (0, 3.9, 0.1)), ("Powieki", "Glowa", (0, 5.2, 0.5)),
        ("Czapka", "Glowa", (0, 6.4, 0.1)), ("Pompon", "Czapka", (1.9, 8.4, -0.1)), ("Poduszka", "Tulow", (0, 2.45, 2.0)),
        ("RekaL", "Tulow", (2.1, 3.7, 0.2)), ("NogaL", "Tulow", (1.3, 0.9, 0.2)),
        ("RekaP", "Tulow", (-2.1, 3.7, 0.2)), ("NogaP", "Tulow", (-1.3, 0.9, 0.2))]},
    "tukanik": {"nazwa": "Toucanet", "buduj": tukanik, "wysokosc": 2.35, "glowa": "Kapelusz", "kosci": [
        ("Tulow", "Root", (0, 1.2, 0)), ("Glowa", "Tulow", (0, 4.6, 0)), ("Powieki", "Glowa", (0, 6.45, 0.1)),
        ("Dziob", "Glowa", (0, 5.7, 1.6)), ("DziobDol", "Glowa", (0, 5.0, 1.6)), ("Kapelusz", "Glowa", (0, 7.6, -0.2)),
        ("Ogon", "Tulow", (0, 1.8, -1.4)), ("Laska", "Tulow", (2.85, 4.4, 1.25)),
        ("SkrzydloL", "Tulow", (1.8, 4.4, -0.1)), ("NogaL", "Tulow", (0.95, 1.3, 0.1)),
        ("SkrzydloP", "Tulow", (-1.8, 4.4, -0.1)), ("NogaP", "Tulow", (-0.95, 1.3, 0.1))]},
    "posazek": {"nazwa": "Ruin Idol", "buduj": posazek, "wysokosc": 2.9, "glowa": "Pioropusz", "kosci": [
        ("Tulow", "Root", (0, 1.3, 0)), ("Glowa", "Tulow", (0, 4.2, 0)), ("Powieki", "Glowa", (0, 5.85, 1.0)),
        ("Pioropusz", "Glowa", (0, 7.8, -0.1)),
        ("RekaL", "Tulow", (2.2, 3.8, 0.1)), ("NogaL", "Tulow", (0.98, 1.3, 0)),
        ("RekaP", "Tulow", (-2.2, 3.8, 0.1)), ("NogaP", "Tulow", (-0.98, 1.3, 0)),
        ("Kamien1", "Tulow", (0, 4.4, 0)), ("Kamien2", "Tulow", (0, 5.8, 0))]},
    "jaguarek": {"nazwa": "Jaguar Cub", "buduj": jaguarek, "wysokosc": 2.25, "glowa": "Wianek", "kosci": [
        ("Tulow", "Root", (0, 1.9, -2.2)), ("Glowa", "Tulow", (0, 3.6, 0.2)), ("Powieki", "Glowa", (0, 5.3, 0.8)),
        ("Wianek", "Glowa", (0, 7.0, 0.8)), ("Paszcza", "Glowa", (0, 3.9, 2.0)), ("UchoL", "Glowa", (1.9, 6.6, 0.45)), ("UchoP", "Glowa", (-1.9, 6.6, 0.45)),
        ("LapaPrzodL", "Tulow", (0.95, 2.0, 0.45)), ("LapaTylL", "Tulow", (0.95, 2.0, -2.7)),
        ("LapaPrzodP", "Tulow", (-0.95, 2.0, 0.45)), ("LapaTylP", "Tulow", (-0.95, 2.0, -2.7)),
        ("Ogon", "Tulow", (0, 2.5, -3.2)), ("OgonKoniec", "Ogon", (1.45, 3.7, -4.65))]},
}


# ==================================================================== klipy (zasady i kierunki: pety_lasu_candy.py)
def klipy_ananasik(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # wakacyjny luz: buja się w rytm, liście i parasolka doganiają
    k.cykl("Tulow", "obrot", (0, 0, 4), czestosc=3)
    k.cykl("Tulow", "przes", (0, 0.03, 0), czestosc=6, srodek=(0, 0.03, 0))
    k.cykl("Korona", "obrot", (3, 0, 8), czestosc=3, faza=-0.12)
    k.cykl("Parasolka", "obrot", (3, 0, 6), czestosc=3, faza=-0.2)
    k.cykl("RekaL", "obrot", (5, 0, 4), czestosc=3, faza=-0.05)
    k.cykl("RekaP", "obrot", (0, 0, -14), czestosc=3, faza=-0.1, srodek=(0, 0, -10))
    k.cykl("Okulary", "przes", (0, 0.008, 0), czestosc=6, faza=-0.2)
    _mrugniecia(k, (30, 64), sk)

    k = p.klip("chod", 20, petla=True)                                  # turla się z nogi na nogę
    k.cykl("Tulow", "obrot", (0, 7, 11), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.1, 0), czestosc=2, srodek=(0, 0.1, 0), faza=-0.25)
    k.cykl("Korona", "obrot", (7, 0, 12), czestosc=1, faza=-0.15, srodek=(-8, 0, 0))
    k.cykl("Parasolka", "obrot", (8, 0, 9), czestosc=2, faza=-0.3, srodek=(-8, 0, 0))
    k.cykl("Okulary", "przes", (0, 0.025, 0), czestosc=2, faza=-0.4)
    k.cykl("NogaL", "obrot", (40, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (40, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (10, 0, 6), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (34, 0, 0), czestosc=1, srodek=(0, 0, -12))

    def dod(k, f):
        _klucze(k, "RekaP", "obrot", [(0, (0, 0, 0)), (f(0.2), (20, 0, 10)), (f(0.42), (0, 0, -130)), (f(0.62), (0, 0, -95)), (f(0.76), (0, 0, -10)), (f(1), (0, 0, 0))])
        _klucze(k, "RekaL", "obrot", [(0, (0, 0, 0)), (f(0.2), (12, 0, 0)), (f(0.42), (-30, 0, 24)), (f(0.62), (-20, 0, 16)), (f(0.76), (6, 0, 0)), (f(1), (0, 0, 0))])
        for s, zn in STRONY_:
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (zn * 24, 0, zn * 14)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Okulary", "przes", [(0, (0, 0, 0)), (f(0.42), (0, -0.03, 0)), (f(0.58), (0, 0.3, 0.05)), (f(0.72), (0, 0.06, 0)), (f(0.77), (0, -0.05, 0)), (f(0.87), (0, 0.03, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Korona", "obrot", [(0, (0, 0, 0)), (f(0.2), (10, 0, 0)), (f(0.4), (-12, 0, 0)), (f(0.6), (14, 0, 0)), (f(0.74), (-10, 0, 8)), (f(0.87), (5, 0, -4)), (f(1), (0, 0, 0))])
        _klucze(k, "Parasolka", "obrot", [(0, (0, 0, 0)), (f(0.4), (0, 0, 16)), (f(0.6), (0, 0, -18)), (f(0.76), (0, 0, 14)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 36, "Tulow", 0.85, 0.07, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.07, dod, glebokosc=1.0)

    # psota: łyk soku, okulary zjeżdżają z nosa, oczko, okulary z powrotem
    k = p.klip("psota", 78, petla=False)
    _klucze(k, "RekaL", "obrot", [(0, (0, 0, 0)), (12, (-66, 30, -10)), (26, (-66, 30, -10)), (36, (0, 0, 8)), (44, (0, 0, 0)), (78, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (12, (9, 10, 0)), (26, (9, 10, 0)), (34, (-9, 0, 0)), (44, (0, 0, 0)), (50, (7, 0, -7)), (62, (7, 0, -7)), (70, (-4, 0, 0)), (78, (0, 0, 0))])
    _klucze(k, "Okulary", "przes", [(0, (0, 0, 0)), (42, (0, 0, 0)), (50, (0, -0.31, 0.1)), (52, (0, -0.28, 0.1)), (62, (0, -0.3, 0.1)), (67, (0, 0.05, 0.02)), (71, (0, -0.01, 0)), (78, (0, 0, 0))])
    _klucze(k, "Okulary", "obrot", [(0, (0, 0, 0)), (42, (0, 0, 0)), (50, (12, 0, 0)), (62, (12, 0, 0)), (68, (-5, 0, 0)), (78, (0, 0, 0))])
    _klucze(k, "RekaP", "obrot", [(0, (0, 0, 0)), (42, (0, 0, 0)), (50, (-70, 0, -10)), (60, (-70, 0, -10)), (66, (-120, 0, -20)), (72, (-40, 0, -20)), (78, (0, 0, 0))])
    _klucze(k, "Korona", "obrot", [(0, (0, 0, 0)), (14, (10, 0, 0)), (34, (-14, 0, 0)), (42, (8, 0, 0)), (50, (0, 0, 10)), (66, (0, 0, -10)), (78, (0, 0, 0))])
    _klucze(k, "Parasolka", "obrot", [(0, (0, 0, 0)), (14, (8, 0, 0)), (35, (-12, 0, 0)), (44, (6, 0, 0)), (78, (0, 0, 0))])
    _mrugniecia(k, (53, 59), sk)


def _powieki_spiocha(k, sk, lista):
    """Leniwiec śpi: 0 = oczy zamknięte, 1 = szeroko otwarte (powieki cofnięte w głowę)."""
    for f, ile in lista:
        k.klucz(f, "Powieki", przes=(0, 0, -MRUG * sk * ile), wyg="gladko")


def klipy_leniwczyk(p, sk):
    k = p.klip("spoczynek", 120, petla=True)                            # głęboki oddech przez sen, głowa opada i wraca, raz uchyla oko
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=2)
    k.cykl("Tulow", "obrot", (2, 0, 0), czestosc=2)
    k.cykl("Poduszka", "przes", (0, 0.02, 0.035), czestosc=2, faza=-0.08)
    k.cykl("RekaL", "obrot", (3, 0, 2), czestosc=2, faza=-0.08)
    k.cykl("RekaP", "obrot", (3, 0, -2), czestosc=2, faza=-0.08)
    _klucze(k, "Glowa", "obrot", [(0, (4, 0, 5)), (30, (8, 0, 8)), (54, (15, 0, 10)), (60, (2, 0, 4)), (66, (4, 0, 4)), (90, (6, 0, -3)), (120, (4, 0, 5))])
    k.cykl("Pompon", "obrot", (0, 0, 8), czestosc=2, faza=-0.2)
    _powieki_spiocha(k, sk, [(0, 0), (58, 0), (62, 0.75), (72, 0.75), (80, 0), (120, 0)])

    k = p.klip("chod", 32, petla=True)                                  # lunatykuje: powolne szuranie z przechyłem
    k.cykl("Tulow", "obrot", (0, 8, 9), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.05, 0), czestosc=2, srodek=(0, 0.05, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (4, 0, -10), czestosc=1, faza=-0.15, srodek=(6, 0, 0))
    k.cykl("Pompon", "obrot", (14, 0, 16), czestosc=1, faza=-0.35, srodek=(-10, 0, 0))
    k.cykl("NogaL", "obrot", (20, 0, 0), czestosc=1, srodek=(-6, 0, 0))
    k.cykl("NogaP", "obrot", (20, 0, 0), czestosc=1, faza=0.5, srodek=(-6, 0, 0))
    k.cykl("Poduszka", "obrot", (0, 0, 6), czestosc=1, faza=-0.1)
    k.cykl("RekaL", "obrot", (4, 0, 0), czestosc=2)
    k.cykl("RekaP", "obrot", (4, 0, 0), czestosc=2)
    _powieki_spiocha(k, sk, [(0, 0), (32, 0)])

    def dod(k, f):
        _powieki_spiocha(k, sk, [(0, 0), (f(0.2), 0), (f(0.3), 1), (f(0.8), 1), (f(0.94), 0), (f(1), 0)])
        _klucze(k, "Poduszka", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.05, 0)), (f(0.57), (0, 0.5, 0.1)), (f(0.72), (0, -0.03, 0)), (f(1), (0, 0, 0))])
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (10, 0, 0)), (f(0.44), (-70, 0, zn * 14)), (f(0.62), (-50, 0, zn * 10)), (f(0.75), (6, 0, 0)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (24, 0, zn * 14)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Pompon", "obrot", [(0, (0, 0, 0)), (f(0.4), (0, 0, -26)), (f(0.58), (0, 0, 60)), (f(0.74), (0, 0, -26)), (f(0.87), (0, 0, 12)), (f(1), (0, 0, 0))])
        _klucze(k, "Czapka", "przes", [(0, (0, 0, 0)), (f(0.44), (0, 0, 0)), (f(0.58), (0, 0.22, 0)), (f(0.73), (0, -0.03, 0)), (f(0.85), (0, 0.03, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.14)
    _skok(p, "radosc", 40, "Tulow", 0.7, 0.04, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.0, 0.04, dod, glebokosc=1.0)

    # psota: przysypia coraz niżej, zrywa się z szeroko otwartymi oczami, rozgląda i zasypia z powrotem na poduszce
    k = p.klip("psota", 90, petla=False)
    _klucze(k, "Glowa", "obrot", [(0, (4, 0, 5)), (12, (14, 0, 8)), (15, (10, 0, 7)), (27, (24, 0, 10)), (30, (19, 0, 9)), (38, (30, 0, 10), "liniowo"), (42, (-14, 0, 0)), (47, (-8, 0, 0)), (54, (-6, 34, 0)), (62, (-6, -34, 0)),
                                  (70, (0, 0, 0)), (82, (12, 0, 7)), (90, (4, 0, 5))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (38, (0, -0.03, 0), "liniowo"), (42, (0, 0.24, 0)), (46, (0, 0, 0)), (49, (0, -0.03, 0)), (54, (0, 0, 0)), (90, (0, 0, 0))])
    _klucze(k, "Poduszka", "przes", [(0, (0, 0, 0)), (38, (0, 0, 0), "liniowo"), (43, (0, 0.2, 0.05)), (49, (0, -0.02, 0)), (70, (0, 0, 0)), (82, (0, 0.1, -0.05)), (90, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (38, (4, 0, 0), "liniowo"), (43, (-26, 0, 0)), (50, (0, 0, 0)), (82, (-9, 0, 0)), (90, (0, 0, 0))])
    _klucze(k, "Pompon", "obrot", [(0, (0, 0, 0)), (27, (14, 0, 0)), (38, (20, 0, 0)), (44, (-40, 0, 20)), (51, (26, 0, -10)), (58, (0, 0, 22)), (66, (0, 0, -20)), (76, (0, 0, 8)), (90, (0, 0, 0))])
    _powieki_spiocha(k, sk, [(0, 0), (4, 0.5), (12, 0.1), (16, 0.45), (26, 0), (39, 0), (42, 1), (64, 1), (72, 0.45), (80, 0), (90, 0)])


def klipy_tukanik(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # ptasie, szybkie spojrzenia i kłapnięcie dziobem
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=3)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (12, (0, 0, 0)), (17, (0, 30, 4)), (36, (0, 30, 4)), (41, (2, -26, -6)), (62, (2, -26, -6)), (68, (0, 0, 0)), (90, (0, 0, 0))])
    _klucze(k, "DziobDol", "obrot", [(0, (0, 0, 0)), (70, (0, 0, 0)), (73, (14, 0, 0)), (76, (0, 0, 0)), (79, (12, 0, 0)), (82, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("Ogon", "obrot", (6, 8, 0), czestosc=3, faza=-0.2)
    k.cykl("SkrzydloP", "obrot", (0, 0, -4), czestosc=3, faza=-0.1)
    k.cykl("Kapelusz", "przes", (0, 0.012, 0), czestosc=3, faza=-0.2)
    _mrugniecia(k, (15, 39, 66, 84), sk)

    k = p.klip("chod", 22, petla=True)                                  # marsz odkrywcy: laska stuka co krok, dziób kiwa jak u gołębia
    k.cykl("Tulow", "obrot", (0, 6, 7), czestosc=1, srodek=(5, 0, 0))
    k.cykl("Tulow", "przes", (0, 0.08, 0), czestosc=2, srodek=(0, 0.07, 0), faza=-0.25)
    k.cykl("Glowa", "przes", (0, 0, 0.09), czestosc=2, faza=-0.1)
    k.cykl("Glowa", "obrot", (4, -5, -6), czestosc=1, faza=-0.06, srodek=(-5, 0, 0))
    k.cykl("Kapelusz", "przes", (0, 0.035, 0), czestosc=2, srodek=(0, 0.03, 0), faza=-0.45)
    k.cykl("NogaL", "obrot", (42, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (42, 0, 0), czestosc=1, faza=0.5)
    k.cykl("Laska", "obrot", (20, 0, 0), czestosc=1, faza=0.5)
    k.cykl("Laska", "przes", (0, 0.07, 0), czestosc=1, faza=0.25, srodek=(0, 0.06, 0))
    k.cykl("SkrzydloL", "obrot", (12, 0, 0), czestosc=1, faza=0.5)
    k.cykl("SkrzydloP", "obrot", (28, 0, -6), czestosc=1, srodek=(0, 0, -8))
    k.cykl("Ogon", "obrot", (12, 10, 0), czestosc=2, faza=-0.3)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Skrzydlo" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (0, 0, zn * -4)), (f(0.3), (0, 0, zn * 118)), (f(0.38), (0, 0, zn * 44)), (f(0.46), (0, 0, zn * 120)), (f(0.54), (0, 0, zn * 50)),
                                                 (f(0.64), (0, 0, zn * 96)), (f(0.8), (0, 0, zn * 14)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (30, 0, zn * 8)), (f(0.62), (0, 0, 0))])
        _klucze(k, "DziobDol", "obrot", [(0, (0, 0, 0)), (f(0.3), (0, 0, 0)), (f(0.4), (24, 0, 0)), (f(0.6), (20, 0, 0)), (f(0.7), (0, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Kapelusz", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.03, 0)), (f(0.57), (0, 0.46, 0)), (f(0.71), (0, 0.1, 0)), (f(0.77), (0, -0.04, 0)), (f(0.87), (0, 0.04, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Laska", "obrot", [(0, (0, 0, 0)), (f(0.4), (0, 0, 30)), (f(0.56), (0, 0, 44)), (f(0.72), (0, 0, 6)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.2), (-12, 0, 0)), (f(0.42), (28, 0, 0)), (f(0.62), (-18, 0, 0)), (f(0.8), (8, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.13)
    _skok(p, "radosc", 36, "Tulow", 0.95, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.06, dod, glebokosc=1.05)

    # psota: odkrywca — skrzydło do czoła, wypatruje z lewej i prawej, „jest!”, dwa stuknięcia laską i kłapnięcia
    k = p.klip("psota", 84, petla=False)
    _klucze(k, "SkrzydloP", "obrot", [(0, (0, 0, 0)), (10, (-120, 0, -34)), (46, (-120, 0, -34)), (54, (0, 0, -70)), (62, (0, 0, -20)), (72, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (10, (8, 0, 0)), (17, (9, 26, 0)), (28, (9, 26, 0)), (35, (9, -26, 0)), (46, (9, -26, 0)), (52, (-7, 0, 0)), (60, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (10, (2, 0, 0)), (16, (0, 24, 5)), (27, (0, 24, 5)), (34, (0, -24, -5)), (45, (0, -24, -5)), (51, (-14, 0, 0)), (60, (-4, 0, 6)), (72, (-4, 0, 6)), (84, (0, 0, 0))])
    _klucze(k, "Kapelusz", "przes", [(0, (0, 0, 0)), (48, (0, 0, 0)), (54, (0, 0.3, 0)), (60, (0, 0.03, 0)), (63, (0, -0.03, 0)), (68, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Laska", "przes", [(0, (0, 0, 0)), (56, (0, 0, 0)), (60, (0, 0.22, 0)), (63, (0, 0, 0), "liniowo"), (67, (0, 0.22, 0)), (70, (0, 0, 0), "liniowo"), (84, (0, 0, 0))])
    _klucze(k, "SkrzydloL", "obrot", [(0, (0, 0, 0)), (56, (0, 0, 0)), (60, (-14, 0, 6)), (63, (0, 0, 0)), (67, (-14, 0, 6)), (70, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "DziobDol", "obrot", [(0, (0, 0, 0)), (49, (0, 0, 0)), (52, (26, 0, 0)), (57, (18, 0, 0)), (60, (0, 0, 0)), (63, (18, 0, 0)), (66, (0, 0, 0)), (70, (18, 0, 0)), (74, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (12, (12, 0, 0)), (46, (12, 0, 0)), (53, (-16, 0, 0)), (62, (10, 0, 0)), (70, (0, 0, 0)), (84, (0, 0, 0))])
    _mrugniecia(k, (14, 31, 56, 74), sk)


def klipy_posazek(p, sk):
    KAM = ("Kamien1", "Kamien2")
    k = p.klip("spoczynek", 90, petla=True)                             # ciężki oddech kamienia, głowa skrzypi skokami, kamyki krążą
    k.cykl("Tulow", "przes", (0, 0.012, 0), czestosc=2)
    k.cykl("Glowa", "przes", (0, 0.035, 0), czestosc=2, srodek=(0, 0.035, 0), faza=-0.1)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (0, 0, 0)), (18, (0, 13, 0)), (24, (0, 13, 0)), (28, (0, 26, 0)), (46, (0, 26, 0)), (52, (0, -18, 0)), (72, (0, -18, 0)), (78, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("Pioropusz", "obrot", (4, 0, 3), czestosc=2, faza=-0.2)
    k.cykl("RekaL", "obrot", (3, 0, 2), czestosc=2, faza=-0.1)
    k.cykl("RekaP", "obrot", (3, 0, -2), czestosc=2, faza=-0.1)
    _orbity(k, 90, 1, KAM)
    _mrugniecia(k, (12, 49, 80), sk)

    k = p.klip("chod", 26, petla=True)                                  # ciężkie kroki: wysoko kolano, twarde postawienie, głowa dogania
    k.cykl("Tulow", "obrot", (0, 8, 9), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.07, 0), faza=-0.25)
    k.cykl("Glowa", "przes", (0, 0.05, 0), czestosc=2, srodek=(0, 0.04, 0), faza=-0.45)
    k.cykl("Glowa", "obrot", (0, -6, -5), czestosc=1, faza=-0.1)
    k.cykl("Pioropusz", "obrot", (10, 0, 5), czestosc=2, faza=-0.35, srodek=(-10, 0, 0))
    k.cykl("NogaL", "obrot", (34, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (34, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (30, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (30, 0, 0), czestosc=1)
    _orbity(k, 26, 1, KAM)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (18, 0, 0)), (f(0.42), (0, 0, zn * 110)), (f(0.6), (0, 0, zn * 86)), (f(0.72), (0, 0, zn * 8)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (zn * 18, 0, 0)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.04, 0)), (f(0.42), (0, 0.06, 0)), (f(0.57), (0, 0.4, 0)), (f(0.71), (0, 0.05, 0)), (f(0.76), (0, -0.05, 0)), (f(0.86), (0, 0.05, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Pioropusz", "obrot", [(0, (0, 0, 0)), (f(0.2), (14, 0, 0)), (f(0.42), (-20, 0, 0)), (f(0.62), (20, 0, 0)), (f(0.78), (-12, 0, 0)), (f(1), (0, 0, 0))])
        _orbity(k, k.dlugosc, 2, KAM)
    _skok(p, "radosc", 36, "Tulow", 0.75, 0.04, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.04, dod, glebokosc=1.15)

    # POPIS epicki „Rune Awakening” (76 kl.): runy ściągają moc, posążek ROZPADA SIĘ i wisi w kawałkach — głowa wysoko,
    # pięści na boki (12–40, zawis) → wszystko naraz wali w dół i składa się (kl. 47 = uderzenie 0.62) → odbicie, otrzepanie
    k = p.klip("popis", 76, petla=False)
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (6, (0, -0.02, 0)), (20, (0, 0.34, 0)), (32, (0, 0.46, 0)), (42, (0, 0.5, 0), "liniowo"), (47, (0, 0, 0)), (50, (0, -0.03, 0)), (55, (0, 0.05, 0)), (60, (0, 0, 0)), (76, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (8, (0, 0.02, 0)), (22, (0, 0.5, 0)), (34, (0, 0.66, 0)), (42, (0, 0.72, 0), "liniowo"), (47, (0, 0.02, 0)), (50, (0, -0.07, 0)), (56, (0, 0.14, 0)), (62, (0, -0.02, 0)), (67, (0, 0, 0)), (76, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (12, (0, 0, 0)), (38, (0, 360, 0)), (47, (0, 360, 0)), (58, (0, 360, 0)), (62, (0, 370, 0)), (66, (0, 350, 0)), (70, (0, 360, 0)), (76, (0, 360, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "przes", [(0, (0, 0, 0)), (8, (0, 0, 0)), (22, (zn * 0.42, 0.12, 0)), (34, (zn * 0.52, 0.22, 0)), (42, (zn * 0.55, 0.3, 0), "liniowo"), (47, (0, 0, 0)), (52, (zn * 0.08, 0, 0)), (58, (0, 0, 0)), (76, (0, 0, 0))])
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (22, (-20, 0, zn * 30)), (34, (-30, 0, zn * 44)), (42, (-34, 0, zn * 52), "liniowo"), (47, (-12, 0, 0)), (54, (4, 0, zn * 10)), (62, (0, 0, 0)), (76, (0, 0, 0))])
        _klucze(k, "Noga" + s, "przes", [(0, (0, 0, 0)), (8, (0, 0, 0)), (24, (zn * 0.1, -0.16, 0)), (42, (zn * 0.12, -0.2, 0), "liniowo"), (47, (0, 0, 0)), (76, (0, 0, 0))])
    _klucze(k, "Pioropusz", "przes", [(0, (0, 0, 0)), (24, (0, 0.14, 0)), (42, (0, 0.24, 0), "liniowo"), (48, (0, 0, 0)), (55, (0, 0.1, 0)), (62, (0, 0, 0)), (76, (0, 0, 0))])
    _klucze(k, "Pioropusz", "obrot", [(0, (0, 0, 0)), (42, (6, 0, 0), "liniowo"), (49, (-26, 0, 0)), (56, (18, 0, 0)), (63, (-8, 0, 0)), (70, (0, 0, 0)), (76, (0, 0, 0))])
    _orbity(k, 76, 3, KAM)
    _mrugniecia(k, (10, 54, 65), sk)


def klipy_jaguarek(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # kociak: ciekawska głowa, strzygące uszy, leniwy ogon
    k.cykl("Tulow", "przes", (0, 0.014, 0), czestosc=3)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (2, 0, 0)), (22, (-4, 22, 9)), (42, (-4, 22, 9)), (52, (2, -18, -7)), (72, (2, -18, -7)), (82, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("Glowa", "przes", (0, 0.015, 0), czestosc=3, faza=-0.1)
    for s, zn in STRONY_:
        a = 28 if s == "L" else 58
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (a - 4, (0, 0, 0)), (a, (14, 0, zn * 14)), (a + 3, (-4, 0, zn * -8)), (a + 7, (10, 0, zn * 9)), (a + 13, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("Wianek", "przes", (0, 0.01, 0), czestosc=3, faza=-0.2)
    k.cykl("Ogon", "obrot", (0, 16, 8), czestosc=2)
    k.cykl("OgonKoniec", "obrot", (0, 0, 22), czestosc=2, faza=-0.22)
    _mrugniecia(k, (19, 50, 58, 84), sk)

    k = p.klip("chod", 20, petla=True)                                  # skradający się trucht: łopatki pracują, głowa równo, ogon wysoko
    for s, _zn in STRONY_:
        for para, faza in (("Przod", 0.0), ("Tyl", 0.5)):
            k.cykl("Lapa%s%s" % (para, s), "obrot", (36, 0, 0), czestosc=1, faza=faza + (0.0 if s == "L" else 0.5))
        k.cykl("Ucho" + s, "obrot", (9, 0, 0), czestosc=2, faza=-0.35, srodek=(-8, 0, 0))
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.06, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (3, 4, 4), czestosc=1)
    k.cykl("Glowa", "obrot", (-3, -4, -4), czestosc=1, faza=-0.05, srodek=(2, 0, 0))
    k.cykl("Wianek", "przes", (0, 0.04, 0), czestosc=2, srodek=(0, 0.03, 0), faza=-0.45)
    k.cykl("Ogon", "obrot", (8, 14, 6), czestosc=1, faza=-0.2)
    k.cykl("OgonKoniec", "obrot", (12, 0, 24), czestosc=1, faza=-0.4)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (8, 0, 0)), (f(0.42), (-66, 0, zn * 8)), (f(0.6), (-12, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-8, 0, 0)), (f(0.42), (50, 0, zn * 8)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-18, 0, 0)), (f(0.4), (-26, 0, 0)), (f(0.58), (20, 0, 0)), (f(0.74), (-14, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Wianek", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.02, 0)), (f(0.57), (0, 0.34, 0)), (f(0.72), (0, 0.07, 0)), (f(0.77), (0, -0.03, 0)), (f(0.87), (0, 0.03, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.42), (28, 0, 0)), (f(0.62), (-20, 0, 0)), (f(0.8), (10, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "OgonKoniec", "obrot", [(0, (0, 0, 0)), (f(0.48), (30, 0, 20)), (f(0.68), (-24, 0, -20)), (f(0.85), (10, 0, 10)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.14)
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.06, dod, glebokosc=1.1)

    # POPIS legendarny „Jungle Roar” (84 kl.): przypada do ziemi, zad w górze, ogon drży (0–32) → wybija się w przód i RYCZY
    # z uniesioną łapą (kl. 40 = uderzenie 0.476, zawis do 54) → siada, zawstydzone „mew”, otrząsa wianek
    k = p.klip("popis", 84, petla=False)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (14, (9, 0, 0)), (32, (11, 0, 0), "liniowo"), (38, (-24, 0, 0)), (46, (-27, 0, 0)), (54, (-24, 0, 0)), (60, (4, 0, 0)), (64, (-2, 0, 0)), (70, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (14, (0, -0.02, -0.1)), (32, (0, -0.03, -0.18), "liniowo"), (38, (0, 0.12, 0.14)), (46, (0, 0.1, 0.16)), (54, (0, 0.08, 0.14)), (60, (0, -0.03, 0.04)), (66, (0, 0.02, 0)), (72, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (14, 0, 0)), (32, (18, 0, 0), "liniowo"), (38, (-14, 0, 0)), (41, (-18, 0, 4)), (44, (-16, 0, -4)), (47, (-18, 0, 4)), (50, (-16, 0, -3)), (54, (-12, 0, 0)), (61, (14, 0, 0)), (67, (6, 18, 10)), (73, (6, 18, 10)),
                                  (77, (0, -14, -5)), (80, (0, 8, 3)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (14, (0, -0.1, -0.04)), (32, (0, -0.14, -0.08), "liniowo"), (38, (0, 0.07, 0.14)), (50, (0, 0.04, 0.12)), (60, (0, -0.1, 0)), (67, (0, 0.02, 0)), (84, (0, 0, 0))])
    for s, zn in STRONY_:
        wys = -74 if s == "L" else -34
        _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (14, (-14, 0, 0)), (32, (-17, 0, 0), "liniowo"), (38, (wys, 0, zn * 8)), (46, (wys * 1.1, 0, zn * 12)), (54, (wys, 0, zn * 8)), (60, (-4, 0, 0)), (66, (0, 0, 0)), (84, (0, 0, 0))])
        _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (14, (-9, 0, 0)), (20, (-9 + zn * 8, 0, 0)), (24, (-9 - zn * 8, 0, 0)), (28, (-9 + zn * 8, 0, 0)), (32, (-11, 0, 0), "liniowo"), (38, (24, 0, 0)), (54, (24, 0, 0)), (60, (-4, 0, 0)), (66, (0, 0, 0)), (84, (0, 0, 0))])
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (14, (-24, 0, zn * -16)), (32, (-28, 0, zn * -18), "liniowo"), (38, (10, 0, zn * 8)), (54, (4, 0, 0)), (62, (0, 0, zn * -26)), (74, (0, 0, zn * -20)), (80, (0, 0, zn * 8)), (84, (0, 0, 0))])
    _klucze(k, "Wianek", "przes", [(0, (0, 0, 0)), (32, (0, 0, 0), "liniowo"), (40, (0, 0.06, 0)), (47, (0, 0.26, 0)), (56, (0, 0.03, 0)), (60, (0, -0.03, 0)), (66, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (14, (-12, 0, 0)), (18, (-12, 16, 0)), (22, (-12, -16, 0)), (26, (-12, 18, 0)), (30, (-12, -18, 0)), (34, (-12, 0, 0)), (42, (26, 0, 0)), (54, (20, 0, 0)), (64, (-6, 0, 0)), (74, (0, 14, 0)), (84, (0, 0, 0))])
    _klucze(k, "OgonKoniec", "obrot", [(0, (0, 0, 0)), (18, (0, 0, 24)), (22, (0, 0, -24)), (26, (0, 0, 26)), (30, (0, 0, -26)), (36, (0, 0, 0)), (44, (-24, 0, 0)), (56, (0, 0, 20)), (68, (0, 0, -22)), (78, (0, 0, 10)), (84, (0, 0, 0))])
    _klucze(k, "Paszcza", "przes", [(0, (0, 0, 0)), (35, (0, 0, 0), "liniowo"), (38, (0, 0, MRUG * sk), "liniowo"), (42, (0, -0.02, MRUG * sk * 1.06)), (46, (0, 0, MRUG * sk)), (50, (0, -0.02, MRUG * sk * 1.06)),
                                    (54, (0, 0, MRUG * sk), "liniowo"), (57, (0, 0, 0)), (84, (0, 0, 0))])
    _mrugniecia(k, (10, 63, 71, 79), sk)


KLIPY = {"ananasik": klipy_ananasik, "leniwczyk": klipy_leniwczyk, "tukanik": klipy_tukanik, "posazek": klipy_posazek,
         "jaguarek": klipy_jaguarek}


if __name__ == "__main__":
    zapisz(PETY, "swiat/postacie/pety_dzungli_candy.py")
