# -*- coding: utf-8 -*-
"""PETY BAGNA W STYLU CANDY SKY (Paweł, 15.12.2026: „przerób też resztę petów zgodnie z tymi kryteriami co pety lasu”)
— bryły, kości i klipy pięciu petów jajka Bagna. Metoda, układ i pomocnicze funkcje: pety_lasu_candy.py; zasady ruchu
i efektów: skill .claude/skills/animacje-i-efekty/SKILL.md. Wzór wyglądu: assets/processed/PetyIkony2D/<id>.png.

    python -B swiat/postacie/pety_bagna_candy.py         # zapis przebudowa_dane/<id>.json (pięć petów)
    python -B swiat/pety_proba/dane_petow.py             # rigi i dane petów

Wysokość w grze zostaje taka jak przed zmianą (`wysokosc`). Cofnięcie: cały commit (inne kości niż stare dane).
"""
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.pety_lasu_candy import (BIEL, MRUG, STRONY, STRONY_, TUSZ, Bryly, _klucze, _mrugniecia,  # noqa: E402
                                            _skok, zapisz)


# ==================================================================== 1. CATTAIL — nieśmiała pałka wodna
def palkus():
    b = Bryly()
    BR, BR_C, BR_J = "8A4B22", "6A3616", "A8642F"
    ZI, ZI_C, LIM = "5BB032", "3F8A22", "A6E86B"
    el_k = ((0, 5.9, 0), (3.6, 13.0, 3.6))                             # twarz leży na prawie pionowej ścianie kolby
    b.walec("Tulow", "Lodyga", (0.95, 2.4, 0.95), (0, 2.15, 0), ZI)
    b.walec("Tulow", "Lodyga pasek", (0.3, 2.3, 0.3), (0.2, 2.15, 0.4), LIM)
    b.k("Tulow", "Lodyga wezel", (1.25, 0.7, 1.25), (0, 1.2, 0), ZI_C)
    for zn, s in STRONY:                                               # liście od podstawy, jak na ikonie
        b.lisc("Tulow", "Lisc dolny", (zn * 0.2, 1.1, -0.35), (-6, 0, zn * -36), 3.5 if s == "P" else 3.0, 0.85, ZI_C, LIM, 0.3)
        b.k("Noga" + s, "Nozka", (0.66, 1.5, 0.66), (zn * 0.5, 0.85, 0.05), ZI, (0, 0, zn * 14))
        b.k("Noga" + s, "Stopka", (0.95, 0.5, 1.4), (zn * 0.66, 0.26, 0.3), ZI_C)
        # ręka: liść w górę i opadająca końcówka
        b.lisc("Reka" + s, "Reka lisc", (zn * 0.4, 2.7, 0.1), (0, 0, zn * -52), 2.1, 0.78, ZI, LIM, 0.32)
        b.lisc("Reka" + s, "Reka koniec", (zn * 1.92, 3.85, 0.1), (0, 0, zn * -128), 1.7, 0.7, ZI, LIM, 0.3)
    # kolba: walec z półkulami
    b.walec("Kolba", "Kolba", (3.5, 2.7, 3.5), (0, 5.9, 0), BR)
    b.k("Kolba", "Kolba gora", (3.5, 3.5, 3.5), (0, 7.25, 0), BR)
    b.k("Kolba", "Kolba dol", (3.5, 3.3, 3.5), (0, 4.6, 0), BR)
    b.k("Kolba", "Kolba cien", (2.5, 1.3, 2.5), (0, 3.42, 0), BR_C)
    b.n("Kolba", "Polysk", el_k, -1.1, 7.1, (0.42, 1.5, 0.24), BR_J, obrot=-4, wysun=0.0)
    b.n("Kolba", "Polysk maly", el_k, -1.16, 6.0, (0.34, 0.4, 0.24), BR_J, wysun=0.0)
    for az, y in ((70, 4.9), (110, 6.6), (150, 5.3), (185, 7.0), (205, 4.8), (240, 6.2), (285, 5.2), (160, 6.3)):
        a = math.radians(az)
        b._dodaj("Kolba", "Meszek", "kula", (0.5, 0.62, 0.2), (math.sin(a) * 1.74, y, math.cos(a) * 1.74), BR_C, (0, az, 0), "zwykly")
    b.oczy("Kolba", el_k, 0.86, 5.75, 1.0, 1.25, "8A5A34", BR)
    for zn, _s in STRONY:
        b.n("Kolba", "Brew", el_k, zn * 0.92, 6.72, (0.75, 0.2, 0.2), "3A1C0C", obrot=zn * -20, wysun=0.05)
    b.buzia("Kolba", el_k, 4.75, 0.72, "3A1C0C", grub=0.16)
    b.rumience("Kolba", el_k, 1.22, 4.95, (0.66, 0.42, 0.2))
    b.walec("Szpic", "Szpic", (0.5, 1.3, 0.5), (0, 9.35, 0), ZI, (0, 0, -4))
    b.k("Szpic", "Szpic czubek", (0.5, 0.9, 0.5), (0.05, 10.0, 0), LIM, (0, 0, -4))
    b.k("Szpic", "Szpic nasada", (1.1, 0.5, 1.1), (0, 8.9, 0), ZI_C)
    # niebieski kwiatek „za uchem”
    b.kwiat("Kwiatek", "Platek", (1.35, 7.75, 1.25), -22, 40, 1.05, "4F9DF2", "FFD23D")
    return b


# ==================================================================== 2. LILY TURTLE — żółw w kapeluszu z liścia lilii
def nenufarek():
    b = Bryly()
    MO, MO_C, KREM = "2C9A6C", "1C7350", "F2D59A"
    SK, SK_J, SK_R = "2C7A3C", "4A9E4E", "86CC3C"
    el_g, el_s = ((0, 3.75, 2.45), (4.3, 3.8, 3.8)), ((0, 2.9, -1.25), (5.0, 4.4, 5.6))
    b.k("Tulow", "Tulow", (3.9, 2.3, 5.4), (0, 1.95, -0.7), MO)
    b.k("Tulow", "Brzuch", (3.5, 1.5, 5.0), (0, 1.6, -0.55), KREM)
    b.k("Tulow", "Skorupa", el_s[1], el_s[0], SK)
    b.k("Tulow", "Skorupa rant", (5.5, 0.95, 6.1), (0, 2.35, -1.25), SK_R)
    for az, w, d in ((180, 62, 1.5), (90, 50, 1.4), (-90, 50, 1.4), (180, 26, 1.6), (125, 24, 1.45), (-125, 24, 1.45),
                     (72, 20, 1.35), (-72, 20, 1.35)):
        b.kier("Tulow", "Plytka skorupy", el_s, az, w, (d, d, 0.42), SK_J, wysun=-0.06)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], MO)
    b.k("Tulow", "Szyja", (2.6, 2.3, 2.4), (0, 2.6, 1.2), MO_C)
    b.oczy("Glowa", el_g, 1.22, 3.95, 1.2, 1.5, "2F9B7E", MO)
    b.buzia("Glowa", el_g, 2.85, 1.15, "14463A", grub=0.17)
    b.n("Glowa", "Zabek", el_g, 0.3, 2.72, (0.36, 0.38, 0.2), BIEL, wysun=0.1, ksztalt="blok")
    for zn, s in STRONY:
        b.n("Glowa", "Nozdrze", el_g, zn * 0.24, 3.5, (0.17, 0.22, 0.16), "14463A", wysun=0.02)
        for x, y, d in ((1.75, 4.75, 0.42), (1.95, 3.2, 0.32)):
            b.n("Glowa", "Plamka", el_g, zn * x, y, (d, d, 0.16), MO_C, wysun=0.0)
        for para, z in (("Przod", 0.95), ("Tyl", -2.75)):
            g = "Noga" + para + s
            b.k(g, "Noga", (1.55, 2.1, 1.65), (zn * 1.75, 1.08, z), MO, (0, 0, zn * 8))
            b.k(g, "Lapa", (1.6, 0.8, 1.9), (zn * 1.85, 0.42, z + 0.15), MO)
            b.k(g, "Noga plamka", (0.24, 0.46, 0.46), (zn * 2.5, 1.35, z), MO_C)
            for i in (-1, 0, 1):
                b.k(g, "Pazur", (0.34, 0.36, 0.42), (zn * 1.85 + i * 0.44, 0.26, z + 1.02 - abs(i) * 0.12), "FFF1CE")
    b.rumience("Glowa", el_g, 1.72, 3.0)
    # gałązka w pyszczku (po stronie patrzącego z lewej, jak na ikonie)
    b.walec("Glowa", "Galazka", (0.3, 2.9, 0.3), (-2.2, 2.75, 3.55), "7A4A26", (0, 24, 84))
    b.walec("Glowa", "Galazka odnoga", (0.24, 1.0, 0.24), (-2.95, 3.2, 3.2), "7A4A26", (0, 24, 34))
    b.walec("Glowa", "Galazka odnoga", (0.22, 0.8, 0.22), (-2.75, 2.4, 3.3), "7A4A26", (0, 24, 130))
    b.k("Ogonek", "Ogonek", (1.0, 0.85, 2.0), (0, 1.7, -4.3), MO, (-16, 0, 0))
    # kapelusz: liść lilii z wcięciem i żyłkami (kość Kapelusz — podskakuje), na nim różowy lotos (kość Kwiat)
    SR = (0.0, 5.75, 1.15)
    b.k("Kapelusz", "Lisc spod", (7.2, 0.62, 6.9), (SR[0], SR[1] - 0.14, SR[2]), "3E8E25", (-5, 0, -3))
    b.k("Kapelusz", "Lisc", (6.9, 0.7, 6.6), SR, "5CBB35", (-5, 0, -3))
    for i in range(9):
        az = 6 + i * 36
        a = math.radians(az)
        b.k("Kapelusz", "Zylka", (0.22, 0.16, 2.0), (SR[0] + math.sin(a) * 1.75, SR[1] + 0.25 + math.sin(a) * -0.09 + math.cos(a) * 0.15, SR[2] + math.cos(a) * 1.7), "9EE05E",
            (8 - 5 * math.cos(a), az, 0))
    a = math.radians(-30)
    b.k("Kapelusz", "Wciecie", (1.2, 0.66, 2.4), (SR[0] + math.sin(a) * 2.5, SR[1] + 0.22, SR[2] + math.cos(a) * 2.5), "24601A", (2, -30, 0))
    pk = (0.2, 6.0, 0.95)
    for i in range(8):
        b.platek("Kwiat", "Lotos", pk, i * 45, 62, 2.0, 0.95, 0.42, "F263A8")
    for i in range(6):
        b.platek("Kwiat", "Lotos", (pk[0], pk[1] + 0.1, pk[2]), i * 60 + 22, 34, 2.15, 0.95, 0.42, "FF8CC4")
    for i in range(4):
        b.platek("Kwiat", "Lotos", (pk[0], pk[1] + 0.15, pk[2]), i * 90, 12, 2.1, 0.85, 0.4, "FFB9DC")
    b.k("Kwiat", "Lotos srodek", (0.8, 0.8, 0.8), (pk[0], pk[1] + 0.95, pk[2]), "FFD23D")
    return b


# ==================================================================== 3. DRAGONFLY — ważka-pilotka
OGON_WAZKI = ((0.0, 2.75, 1.5), (0.35, 2.0, 1.36), (0.85, 1.35, 1.24), (1.5, 0.86, 1.14), (2.25, 0.62, 1.04), (3.0, 0.66, 0.96),
              (3.65, 1.04, 0.88), (4.02, 1.66, 0.8), (3.98, 2.34, 0.72), (3.55, 2.8, 0.66), (3.0, 2.78, 0.6), (2.7, 2.4, 0.54))


def wazeczka():
    b = Bryly()
    TU_, TU_C, TU_J = "2FA87C", "1B7A5A", "8FE8C2"
    el_g, el_t = ((0, 6.5, 0.2), (4.5, 4.1, 4.0)), ((0, 4.0, 0), (2.4, 2.9, 2.2))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], TU_)
    b.n("Tulow", "Brzuszek", el_t, 0, 3.6, (1.4, 1.6, 0.5), TU_J, wysun=-0.12)
    for zn, _s in STRONY:
        for x, y, z in ((0.95, 3.5, 0.75), (1.1, 3.1, 0.2), (0.5, 2.85, 0.85)):
            b.k("Tulow", "Nozka", (0.42, 1.15, 0.42), (zn * x, y, z), TU_C, (0, 0, zn * 16))
        b.k("Tulow", "Mucha skrzydelko", (1.15, 0.95, 0.5), (zn * 0.62, 4.75, 1.35), "2F6FE0", (0, 0, zn * 14))
        b.k("Tulow", "Mucha cien", (0.7, 0.3, 0.52), (zn * 0.6, 4.72, 1.38), "1E4DB0", (0, 0, zn * 14))
    b.k("Tulow", "Mucha wezel", (0.5, 0.55, 0.5), (0, 4.74, 1.5), "5A97FF")
    b.k("Glowa", "Glowa", el_g[1], el_g[0], TU_)
    b.oczy("Glowa", el_g, 1.15, 6.35, 1.4, 1.65, "2FA98A", TU_)
    b.buzia("Glowa", el_g, 5.22, 0.85, "0F4436", grub=0.17)
    b.rumience("Glowa", el_g, 1.62, 5.35)
    # pasek i gogle na czole
    b.k("Glowa", "Pasek gogli", (4.62, 0.72, 4.15), (0, 7.45, 0.12), "6B3E1C", (-12, 0, 0))
    for zn, s in STRONY:
        b.walec("Glowa", "Gogle ramka", (1.75, 0.62, 1.75), (zn * 0.96, 7.95, 1.5), "7A4A22", (56, zn * 10, 0))
        b.walec("Glowa", "Gogle szklo", (1.3, 0.7, 1.3), (zn * 0.97, 7.97, 1.53), "7FD8FF", (56, zn * 10, 0), m="polysk")
        b.k("Glowa", "Gogle blysk", (0.5, 0.2, 0.26), (zn * 0.97 - 0.2, 8.26, 1.72), BIEL, (-34, 0, 24))
        # dwie pary jasnych skrzydeł z żyłkami: liść wzdłuż +Y obrotu
        b.lisc("SkrzydloPrzod" + s, "Skrzydlo", (zn * 0.55, 5.0, -1.0), (-10, 0, zn * -58), 5.4, 1.8, "D3F5EC", "8CCFC0", 0.2)
        b.lisc("SkrzydloTyl" + s, "Skrzydlo", (zn * 0.55, 4.3, -1.0), (-10, 0, zn * -96), 4.5, 1.4, "BFEBE2", "8CCFC0", 0.2)
        for t, kat in ((2.0, 24), (3.2, 24), (2.0, -24), (3.2, -24)):
            a = math.radians(58)
            b.k("SkrzydloPrzod" + s, "Zylka boczna", (0.12, 1.0, 0.24),
                (zn * (0.55 + math.sin(a) * t + (0.2 if kat > 0 else -0.16)), 5.0 + math.cos(a) * t + (-0.3 if kat > 0 else 0.3), -1.0 - t * 0.09),
                "8CCFC0", (-10, 0, zn * (-58 - kat * 1.4)))
    # ogon: segmenty zwijające się w ślimacznicę (w bok i lekko do tyłu)
    for i, (u, y, d) in enumerate(OGON_WAZKI):
        kosc = "Odwlok" if i < 5 else "Ogon"
        x, z = u * 0.86, -0.25 - u * 0.42
        b.k(kosc, "Ogon segment", (d, d, d), (x, y, z), TU_ if i % 2 == 0 else TU_C)
        if i % 2 == 0 and i < 10:
            b.k(kosc, "Ogon jasny", (d * 0.5, d * 0.4, d * 0.3), (x, y + d * 0.18, z + d * 0.4), TU_J)
    return b


# ==================================================================== 4. WISP — błędny ognik w latarni (epicki)
def ognik():
    b = Bryly()
    DR, DR_C, DR_J = "8A4A20", "5E3012", "A9622E"
    OG, OG_C, OG_J, ISK = "2BD672", "17A956", "9BF7B4", "7DFF9E"
    # latarnia: podstawa, cztery smukłe słupki (przód otwarty — widać buzię), dach z pierścieniem
    b.blok("Tulow", "Podstawa", (5.0, 0.55, 5.0), (0, 3.2, 0), DR)
    b.blok("Tulow", "Podstawa spod", (4.2, 0.4, 4.2), (0, 2.8, 0), DR_C)
    b.blok("Tulow", "Podstawa listwa", (4.5, 0.24, 4.5), (0, 3.55, 0), DR_J)
    for x in (1, -1):
        for z in (1, -1):
            b.blok("Tulow", "Slupek", (0.4, 4.3, 0.4), (x * 2.12, 5.65, z * 2.12), DR)
            b.k("Tulow", "Slupek stopa", (0.75, 0.5, 0.75), (x * 2.12, 3.75, z * 2.12), "E0A63A")
    b.blok("Dach", "Dach plyta", (5.1, 0.5, 5.1), (0, 7.95, 0), DR)
    b.blok("Dach", "Dach listwa", (4.5, 0.26, 4.5), (0, 7.62, 0), DR_C)
    b.k("Dach", "Dach kopula", (4.5, 2.7, 4.5), (0, 8.15, 0), DR_J)
    for i in range(4):                                                 # żebra kopuły
        a = math.radians(45 + i * 90)
        b.k("Dach", "Dach zebro", (0.45, 2.8, 2.4), (math.sin(a) * 1.12, 8.17, math.cos(a) * 1.12), DR, (0, 45 + i * 90, 0))
    b.walec("Dach", "Dach guzik", (1.1, 0.45, 1.1), (0, 9.55, 0), DR_C)
    for i in range(10):
        a = math.radians(i * 36)
        b.k("Kolko", "Kolko", (0.34, 0.46, 0.34), (math.sin(a) * 0.56, 10.28 + math.cos(a) * 0.56, 0), "E0A63A", (0, 0, 90 - i * 36))
    # płomyk z twarzą: duży, prawie wypełnia latarnię
    el_f = ((0, 5.15, 0.25), (3.9, 3.3, 3.9))
    b.k("Plomien", "Plomien", el_f[1], el_f[0], OG)
    b.n("Plomien", "Plomien jasny", el_f, 0, 4.3, (2.8, 1.5, 0.6), OG_J, wysun=-0.18)
    for zn, s in STRONY:
        b.k("Plomien", "Jezyk boczny", (1.1, 1.9, 1.1), (zn * 1.3, 6.1, 0.1), OG, (0, 0, zn * -18))
    b.k("Plomyk", "Plomyk", (2.4, 1.9, 2.3), (0, 6.35, 0.1), OG)
    b.k("Plomyk", "Plomyk", (1.3, 1.4, 1.3), (0.12, 6.85, 0.1), OG_J, (0, 0, -12))
    for zn, s in STRONY:                                               # ciemne oczy ze złotym rombem z ikony
        b.n("Plomien", "Oko " + s, el_f, zn * 0.9, 5.15, (1.15, 1.45, 0.5), TUSZ, wysun=0.0)
        b.n("Plomien", "Oko romb " + s, el_f, zn * 0.9, 5.12, (0.58, 0.58, 0.3), "FFE04A", obrot=45, wysun=0.24, m="swiecacy", ksztalt="blok")
        b.n("Plomien", "Oko blysk " + s, el_f, zn * 0.9 - 0.26, 5.6, (0.32, 0.32, 0.2), BIEL, wysun=0.28)
        b.n("Powieki", "Powieka " + s, el_f, zn * 0.9, 5.15, (1.32, 1.6, 0.62), OG, wysun=0.2)
        b.n("Powieki", "Powieka kreska " + s, el_f, zn * 0.9, 4.95, (0.9, 0.18, 0.2), TUSZ, wysun=0.5)
        for c in b.czesci[-2:]:
            c["p"][2] = round(c["p"][2] - MRUG, 3)
    b.buzia("Plomien", el_f, 4.25, 0.8, "0B5A38", grub=0.16)
    b.rumience("Plomien", el_f, 1.42, 4.4, (0.6, 0.38, 0.2))
    # ogon płomienia pod latarnią
    for kosc, x, y, d, kol in (("Smuga", 0.0, 2.3, 2.5, OG), ("Smuga", 0.45, 1.75, 2.0, OG), ("Smuga", 0.55, 1.25, 1.6, OG_C),
                               ("Smuga2", 0.15, 0.75, 1.3, OG_C), ("Smuga2", -0.55, 0.55, 1.05, OG_C), ("Smuga2", -1.2, 0.62, 0.8, OG),
                               ("Smuga2", -1.65, 0.95, 0.55, OG_J)):
        b.k(kosc, "Smuga", (d, d, d), (x, y, 0), kol)
    for i, (x, y, z) in enumerate(((3.9, 5.3, 0.0), (-3.9, 6.3, 0.0))):
        b.k("Iskra%d" % (i + 1), "Iskra", (0.55, 0.8, 0.55), (x, y, z), ISK, m="swiecacy")
    return b


# ==================================================================== 5. PEARL OTTER — wydra z wielką perłą (legendarna)
def perlowa_wydra():
    b = Bryly()
    BR, BR_C, KREM, ZL = "80492A", "5C3018", "F2D3A2", "FFB81F"
    NI, NI_C, NI_J = "2F76C4", "1E5596", "62A8EC"
    el_t, el_g = ((0, 2.75, 0), (3.9, 4.3, 3.4)), ((0, 6.05, 0.15), (4.9, 3.8, 4.2))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], BR)
    b.n("Tulow", "Brzuch", el_t, 0, 2.5, (2.7, 3.2, 0.9), KREM, wysun=-0.2)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], BR)
    for zn, s in STRONY:
        b.k("Glowa", "Policzek", (2.3, 1.7, 1.8), (zn * 0.95, 5.2, 1.4), KREM)
        b.k("Glowa", "Ucho", (1.15, 1.15, 0.75), (zn * 2.05, 7.35, 0.0), BR_C)
        b.k("Glowa", "Ucho srodek", (0.7, 0.7, 0.5), (zn * 2.08, 7.35, 0.22), "F0A08A")
        for y, kat in ((5.35, 8), (5.0, -10)):
            b.blok("Glowa", "Was", (1.7, 0.09, 0.09), (zn * 2.65, y, 1.75), TUSZ, (0, zn * 16, zn * kat))
        b.k("Noga" + s, "Udo", (1.75, 2.1, 2.0), (zn * 1.3, 1.3, 0.15), BR)
        b.k("Noga" + s, "Stopa", (1.45, 0.75, 2.1), (zn * 1.25, 0.38, 0.8), BR_C)
        for i in (-1, 0, 1):
            b.k("Noga" + s, "Palec", (0.5, 0.5, 0.6), (zn * 1.25 + i * 0.42, 0.28, 1.72 - abs(i) * 0.1), BR_C)
        # łapki obejmują perłę
        b.k("Lapa" + s, "Ramie", (1.2, 2.7, 1.2), (zn * 1.85, 3.45, 1.15), BR, (-62, zn * 10, 0))
        b.k("Lapa" + s, "Dlon", (1.05, 1.15, 1.2), (zn * 1.42, 2.95, 2.45), BR_C, (0, zn * -20, 0))
        b.n("Tulow", "Szelka", el_t, zn * 1.28, 3.55, (0.55, 2.5, 0.34), NI, obrot=zn * 6, wysun=0.06)
    b.oczy("Glowa", el_g, 1.3, 6.4, 1.15, 1.4, "8A5A34", BR)
    b.k("Glowa", "Nosek", (1.15, 0.72, 0.62), (0, 5.88, 2.2), "3A1E12")
    b.k("Glowa", "Nosek blysk", (0.36, 0.2, 0.2), (-0.18, 6.1, 2.44), "B9826A")
    b.buzia("Glowa", ((0, 5.3, 1.45), (3.6, 1.9, 1.95)), 5.08, 1.0, "3A1E12", grub=0.16)
    b.rumience("Glowa", el_g, 1.98, 5.6, (0.65, 0.42, 0.2))
    # perła: kremowa kula, liliowy cień u dołu, różowy odblask i świecące błyski
    el_p = ((0, 2.95, 2.65), (3.0, 3.0, 3.0))
    b.k("Perla", "Perla", el_p[1], el_p[0], "EFE3FB", m="polysk")
    b.n("Perla", "Perla cien", el_p, 0.25, 2.15, (2.0, 1.0, 0.4), "CDB2F0", wysun=-0.12)
    b.n("Perla", "Perla roz", el_p, 0.75, 3.0, (0.9, 1.4, 0.36), "FFCBE2", obrot=-14, wysun=-0.1)
    b.n("Perla", "Perla blask", el_p, -0.55, 3.75, (0.95, 0.6, 0.3), BIEL, obrot=28, wysun=-0.02, m="swiecacy")
    b.n("Perla", "Perla blask maly", el_p, -0.98, 3.1, (0.32, 0.42, 0.24), BIEL, wysun=-0.02, m="swiecacy")
    # plecak
    b.k("Plecak", "Plecak", (3.0, 3.1, 1.9), (0, 3.2, -2.05), NI)
    b.k("Plecak", "Plecak klapa", (3.15, 1.5, 2.05), (0, 4.15, -2.1), NI_C)
    b.k("Plecak", "Plecak kieszen", (2.0, 1.3, 0.8), (0, 2.5, -2.85), NI_J)
    b.k("Plecak", "Plecak klamra", (0.5, 0.6, 0.4), (0, 3.45, -3.05), ZL)
    b.walec("Plecak", "Plecak rulon", (0.95, 2.9, 0.95), (0, 4.95, -1.95), "F0B45C", (0, 0, 90))
    # korona
    b.walec("Korona", "Korona", (2.3, 0.75, 2.3), (0, 7.95, 0.2), ZL, (3, 0, 0))
    for i in range(5):
        a = math.radians(i * 72)
        b.blok("Korona", "Zab korony", (0.66, 0.66, 0.34), (math.sin(a) * 0.94, 8.42, 0.2 + math.cos(a) * 0.94), ZL, (0, i * 72, 45))
        b.k("Korona", "Kulka korony", (0.34, 0.34, 0.34), (math.sin(a) * 0.94, 8.95, 0.2 + math.cos(a) * 0.94), "FFE58A")
    b.k("Korona", "Klejnot korony", (0.66, 0.8, 0.36), (0, 8.05, 1.36), "2FD6C8", m="swiecacy")
    b.k("Ogon", "Ogon", (1.8, 1.4, 2.7), (0.75, 0.95, -1.9), BR, (4, -32, 0))
    b.k("Ogon2", "Ogon koniec", (1.3, 1.0, 2.4), (1.9, 0.85, -3.5), BR_C, (-6, -38, 0))
    return b


# ==================================================================== kości (nazwa, rodzic, staw w jednostkach roboczych)
PETY = {
    "palkus": {"nazwa": "Cattail", "buduj": palkus, "wysokosc": 2.7, "glowa": "Szpic", "kosci": [
        ("Tulow", "Root", (0, 1.0, 0)), ("Kolba", "Tulow", (0, 3.1, 0)), ("Szpic", "Kolba", (0, 8.8, 0)),
        ("Powieki", "Kolba", (0, 5.75, 0)), ("Kwiatek", "Kolba", (1.2, 7.65, 1.05)),
        ("RekaL", "Tulow", (0.4, 2.7, 0.1)), ("NogaL", "Tulow", (0.4, 1.4, 0)),
        ("RekaP", "Tulow", (-0.4, 2.7, 0.1)), ("NogaP", "Tulow", (-0.4, 1.4, 0))]},
    "nenufarek": {"nazwa": "Lily Turtle", "buduj": nenufarek, "wysokosc": 2.2, "glowa": "Kwiat", "kosci": [
        ("Tulow", "Root", (0, 1.0, -0.9)), ("Glowa", "Tulow", (0, 2.6, 1.0)), ("Powieki", "Glowa", (0, 3.95, 2.45)),
        ("Kapelusz", "Glowa", (0, 5.4, 1.6)), ("Kwiat", "Kapelusz", (0.2, 6.0, 0.95)), ("Ogonek", "Tulow", (0, 1.8, -3.5)),
        ("NogaPrzodL", "Tulow", (1.7, 1.8, 0.9)), ("NogaTylL", "Tulow", (1.7, 1.8, -2.75)),
        ("NogaPrzodP", "Tulow", (-1.7, 1.8, 0.9)), ("NogaTylP", "Tulow", (-1.7, 1.8, -2.75))]},
    "wazeczka": {"nazwa": "Dragonfly", "buduj": wazeczka, "wysokosc": 2.5, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 4.2, 0)), ("Glowa", "Tulow", (0, 5.1, 0)), ("Powieki", "Glowa", (0, 6.35, 0.2)),
        ("Odwlok", "Tulow", (0, 3.0, -0.2)), ("Ogon", "Odwlok", (2.25, 0.65, -1.35)),
        ("SkrzydloPrzodL", "Tulow", (0.55, 5.0, -1.0)), ("SkrzydloPrzodP", "Tulow", (-0.55, 5.0, -1.0)),
        ("SkrzydloTylL", "Tulow", (0.55, 4.3, -1.0)), ("SkrzydloTylP", "Tulow", (-0.55, 4.3, -1.0))]},
    "ognik": {"nazwa": "Wisp", "buduj": ognik, "wysokosc": 2.7, "glowa": "Kolko", "kosci": [
        ("Tulow", "Root", (0, 5.2, 0)), ("Dach", "Tulow", (0, 7.4, 0)), ("Kolko", "Dach", (0, 9.8, 0)),
        ("Plomien", "Tulow", (0, 3.7, 0)), ("Powieki", "Plomien", (0, 5.25, 0.1)), ("Plomyk", "Plomien", (0, 6.0, 0)),
        ("Smuga", "Tulow", (0, 2.6, 0)), ("Smuga2", "Smuga", (0.35, 1.0, 0)),
        ("Iskra1", "Tulow", (0, 5.3, 0)), ("Iskra2", "Tulow", (0, 6.3, 0))]},
    "perlowa_wydra": {"nazwa": "Pearl Otter", "buduj": perlowa_wydra, "wysokosc": 2.65, "glowa": "Korona", "kosci": [
        ("Tulow", "Root", (0, 1.0, 0)), ("Glowa", "Tulow", (0, 4.5, 0.1)), ("Powieki", "Glowa", (0, 6.4, 0.15)),
        ("Korona", "Glowa", (0, 7.7, 0.2)),
        ("LapaL", "Tulow", (1.8, 4.1, 0.3)), ("NogaL", "Tulow", (1.2, 1.6, 0.1)),
        ("LapaP", "Tulow", (-1.8, 4.1, 0.3)), ("NogaP", "Tulow", (-1.2, 1.6, 0.1)),
        ("Ogon", "Tulow", (0.3, 1.0, -1.1)), ("Ogon2", "Ogon", (1.35, 0.9, -2.75)),
        ("Perla", "Tulow", (0, 2.95, 2.65)), ("Plecak", "Tulow", (0, 4.4, -1.4))]},
}


# ==================================================================== klipy (zasady i kierunki: pety_lasu_candy.py)
def _glowa_skoku(k, f, kosc="Glowa", ile=0.14):
    """Głowa wjeżdża w tułów przy zamachu i lądowaniu — nasze „zgniecenie” bez skali."""
    _klucze(k, kosc, "przes", [(0, (0, 0, 0)), (f(0.2), (0, -ile * 0.7, 0)), (f(0.36), (0, ile * 0.5, 0)), (f(0.62), (0, 0, 0)),
                               (f(0.7), (0, -ile, 0)), (f(0.82), (0, ile * 0.35, 0)), (f(1), (0, 0, 0))])


def _orbity(k, dl, obroty, kosci):
    for i, kosc in enumerate(kosci):
        kier = 1 if i % 2 == 0 else -1
        _klucze(k, kosc, "obrot", [(0, (0, 0, 0)), (dl / 2.0, (0, 180 * kier * obroty, 0)), (dl, (0, 360 * kier * obroty, 0))], "liniowo")
        k.cykl(kosc, "przes", (0, 0.14, 0), czestosc=3 if dl > 60 else 2, faza=i * 0.4)


def klipy_palkus(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # trzcina na wietrze: łodyga, kolba, czubek po kolei
    k.cykl("Tulow", "obrot", (0, 0, 2.5), czestosc=1)
    k.cykl("Kolba", "obrot", (1.5, 0, 5), czestosc=1, faza=-0.1)
    k.cykl("Kolba", "przes", (0, 0.025, 0), czestosc=3)
    k.cykl("Szpic", "obrot", (0, 0, 11), czestosc=2, faza=-0.2)
    k.cykl("Kwiatek", "obrot", (0, 0, 7), czestosc=3, faza=-0.25)
    k.cykl("RekaL", "obrot", (0, 0, 8), czestosc=3, faza=-0.1)
    k.cykl("RekaP", "obrot", (0, 0, -8), czestosc=3, faza=-0.1)
    _mrugniecia(k, (26, 34, 70), sk)

    k = p.klip("chod", 18, petla=True)                                  # drobne, szybkie kroczki i bujająca się kolba
    k.cykl("Tulow", "obrot", (0, 5, 5), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.1, 0), czestosc=2, srodek=(0, 0.09, 0), faza=-0.25)
    k.cykl("Kolba", "obrot", (0, 0, -11), czestosc=1, faza=-0.12)
    k.cykl("Kolba", "obrot", (4, 0, 0), czestosc=2, faza=-0.2, srodek=(5, 0, 0))
    k.cykl("Szpic", "obrot", (9, 0, 12), czestosc=2, faza=-0.3, srodek=(-14, 0, 0))
    k.cykl("Kwiatek", "obrot", (8, 0, 8), czestosc=2, faza=-0.3)
    k.cykl("NogaL", "obrot", (46, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (46, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (22, 0, 10), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (22, 0, -10), czestosc=1)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (0, 0, zn * -26)), (f(0.42), (0, 0, zn * 52)), (f(0.56), (0, 0, zn * 28)),
                                             (f(0.66), (0, 0, zn * 50)), (f(0.8), (0, 0, zn * -12)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (zn * 26, 0, zn * 16)), (f(0.62), (0, 0, 0))])
        _glowa_skoku(k, f, "Kolba", 0.18)
        _klucze(k, "Szpic", "obrot", [(0, (0, 0, 0)), (f(0.2), (20, 0, 0)), (f(0.42), (-30, 0, 0)), (f(0.6), (26, 0, 0)), (f(0.72), (-18, 0, 10)), (f(0.86), (9, 0, -6)), (f(1), (0, 0, 0))])
        _klucze(k, "Kwiatek", "obrot", [(0, (0, 0, 0)), (f(0.48), (0, 0, 90)), (f(0.75), (0, 0, 190)), (f(1), (0, 0, 216))])
    _skok(p, "radosc", 36, "Tulow", 0.85, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.06, dod, glebokosc=1.0)

    k = p.klip("psota", 72, petla=False)                                # nieśmiałość: odwraca się, zerka zza ramienia, podskok z ulgą
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (6, (0, -12, 0)), (16, (0, 150, 0)), (40, (0, 150, 0)), (46, (0, 162, 0)), (56, (0, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Kolba", "obrot", [(0, (0, 0, 0)), (6, (6, 0, 0)), (18, (14, 0, -6)), (26, (10, 0, -6)), (31, (-2, -62, 8)), (39, (-2, -62, 8)), (44, (14, 0, -6)), (56, (-8, 0, 0)),
                                  (63, (5, 0, 6)), (72, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (46, (0, 0, 0)), (52, (0, 0.3, 0)), (57, (0, 0, 0)), (60, (0, -0.05, 0)), (65, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (16, (-30, 0, zn * 40)), (40, (-30, 0, zn * 40)), (46, (0, 0, zn * -20)), (54, (0, 0, zn * 50)), (64, (0, 0, zn * -8)), (72, (0, 0, 0))])
    _klucze(k, "Szpic", "obrot", [(0, (0, 0, 0)), (16, (0, 0, 22)), (24, (12, 0, 0)), (34, (0, 0, -14)), (54, (-20, 0, 0)), (60, (18, 0, 0)), (72, (0, 0, 0))])
    _mrugniecia(k, (10, 34, 60), sk)


def klipy_nenufarek(p, sk):
    k = p.klip("spoczynek", 90, petla=True)
    k.cykl("Tulow", "przes", (0, 0.012, 0), czestosc=2)
    k.cykl("Glowa", "obrot", (3, 6, 0), czestosc=1)
    k.cykl("Glowa", "przes", (0, 0.025, 0), czestosc=2, faza=-0.1)
    k.cykl("Kapelusz", "obrot", (2, 0, 3), czestosc=2, faza=-0.2)
    k.cykl("Kwiat", "obrot", (3, 0, 5), czestosc=2, faza=-0.3)
    k.cykl("Ogonek", "obrot", (0, 18, 0), czestosc=3)
    _mrugniecia(k, (28, 66, 74), sk)

    k = p.klip("chod", 28, petla=True)                                  # żółwi krok po przekątnej, kapelusz buja się jak liść na wodzie
    for s, _zn in STRONY_:
        for para, faza in (("Przod", 0.0), ("Tyl", 0.5)):
            k.cykl("Noga%s%s" % (para, s), "obrot", (30, 0, 0), czestosc=1, faza=faza + (0.0 if s == "L" else 0.5))
    k.cykl("Tulow", "przes", (0, 0.045, 0), czestosc=2, srodek=(0, 0.04, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (0, 4, 4), czestosc=1)
    k.cykl("Glowa", "obrot", (4, -4, -4), czestosc=1, faza=-0.1, srodek=(-2, 0, 0))
    k.cykl("Glowa", "przes", (0, 0, 0.07), czestosc=2, faza=-0.1)
    k.cykl("Kapelusz", "obrot", (5, 0, 5), czestosc=2, faza=-0.28, srodek=(-5, 0, 0))
    k.cykl("Kwiat", "obrot", (8, 0, 8), czestosc=2, faza=-0.4, srodek=(-5, 0, 0))
    k.cykl("Ogonek", "obrot", (0, 26, 0), czestosc=2)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "NogaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (-50, 0, zn * 24)), (f(0.6), (-8, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "NogaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (44, 0, zn * 24)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.1)
        _klucze(k, "Kapelusz", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.02, 0)), (f(0.57), (0, 0.5, 0)), (f(0.7), (0, 0.12, 0)), (f(0.76), (0, -0.05, 0)), (f(0.86), (0, 0.05, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Kapelusz", "obrot", [(0, (0, 0, 0)), (f(0.42), (0, 40, 0)), (f(0.76), (0, 360, 0)), (f(1), (0, 360, 0))])
        _klucze(k, "Kwiat", "obrot", [(0, (0, 0, 0)), (f(0.3), (14, 0, 0)), (f(0.55), (-18, 0, 0)), (f(0.76), (16, 0, 0)), (f(0.88), (-6, 0, 0)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 38, "Tulow", 0.7, 0.04, dod)
    _skok(p, "wyklucie", 30, "Tulow", 0.95, 0.04, dod, glebokosc=1.0)

    # psota: chowa się do skorupy (głowa i nogi w środku, zostaje kapelusz), zerka, wyskakuje z powrotem
    k = p.klip("psota", 78, petla=False)
    D = 0.2
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (6, (0, 0.04, 0)), (12, (0, -D, 0)), (15, (0, -D + 0.04, 0)), (18, (0, -D, 0)), (50, (0, -D, 0), "liniowo"), (56, (0, 0.28, 0)), (61, (0, 0, 0)), (64, (0, -0.03, 0)), (68, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (6, (0, 0.04, 0.06)), (12, (0, -0.1, -0.62)), (28, (0, -0.1, -0.62)), (33, (0, -0.06, -0.3)), (42, (0, -0.06, -0.3)), (45, (0, -0.1, -0.62)),
                                  (50, (0, -0.1, -0.62), "liniowo"), (56, (0, 0.06, 0.1)), (62, (0, -0.06, 0)), (68, (0, 0.02, 0)), (78, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (33, (0, 0, 0)), (36, (0, 16, 0)), (39, (0, -16, 0)), (42, (0, 0, 0)), (56, (-12, 0, 0)), (63, (6, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Kapelusz", "przes", [(0, (0, 0, 0)), (12, (0, 0.12, 0)), (17, (0, -0.02, 0)), (50, (0, 0, 0)), (59, (0, 0.5, 0)), (66, (0, 0.04, 0)), (69, (0, -0.04, 0)), (74, (0, 0, 0))])
    _klucze(k, "Kwiat", "obrot", [(0, (0, 0, 0)), (14, (-12, 0, 0)), (20, (8, 0, 0)), (26, (0, 0, 0)), (50, (0, 0, 0)), (58, (-20, 0, 0)), (66, (16, 0, 0)), (78, (0, 0, 0))])
    for s, zn in STRONY_:
        for para in ("Przod", "Tyl"):
            z = -0.3 if para == "Przod" else 0.25
            _klucze(k, "Noga%s%s" % (para, s), "przes", [(0, (0, 0, 0)), (6, (0, -0.04, 0)), (12, (zn * -0.2, D, z)), (50, (zn * -0.2, D, z), "liniowo"), (56, (0, 0, 0)), (78, (0, 0, 0))])
            _klucze(k, "Noga%s%s" % (para, s), "obrot", [(0, (0, 0, 0)), (50, (0, 0, 0)), (56, (0, 0, zn * 26)), (62, (0, 0, 0))])
    _klucze(k, "Ogonek", "przes", [(0, (0, 0, 0)), (12, (0, 0, 0.3)), (50, (0, 0, 0.3)), (56, (0, 0, 0))])
    _mrugniecia(k, (8, 36, 64), sk)


SKRZYDLA = ("SkrzydloPrzod", "SkrzydloTyl")


def _trzepot(k, cykli, amp, srodek=0.0):
    for i, sk_ in enumerate(SKRZYDLA):
        for s, zn in STRONY_:
            k.cykl(sk_ + s, "obrot", (0, zn * amp * 0.5, zn * amp), czestosc=cykli, srodek=(0, 0, zn * srodek), faza=0.5 * i + 0.1)


def klipy_wazeczka(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # zawis: trzepot, kołysanie, ogon faluje z opóźnieniem
    k.cykl("Tulow", "przes", (0, 0.09, 0), czestosc=2, srodek=(0, 0.1, 0))
    k.cykl("Tulow", "obrot", (3, 0, 4), czestosc=1)
    k.cykl("Glowa", "obrot", (0, 10, -4), czestosc=1, faza=-0.1)
    k.cykl("Odwlok", "obrot", (6, 6, 5), czestosc=2, faza=-0.15)
    k.cykl("Ogon", "obrot", (0, 10, 10), czestosc=2, faza=-0.32)
    _trzepot(k, 15, 17)
    _mrugniecia(k, (24, 58, 66), sk)

    k = p.klip("chod", 24, petla=True)                                  # lot: nos w dół, ogon z tyłu
    k.cykl("Tulow", "przes", (0, 0.1, 0), czestosc=2, srodek=(0, 0.35, 0))
    k.cykl("Tulow", "obrot", (3, 0, 6), czestosc=1, srodek=(20, 0, 0))
    k.cykl("Glowa", "obrot", (3, 0, -4), czestosc=1, srodek=(-16, 0, 0), faza=-0.1)
    k.cykl("Odwlok", "obrot", (8, 6, 0), czestosc=2, srodek=(34, 0, 0), faza=-0.2)
    k.cykl("Ogon", "obrot", (10, 8, 8), czestosc=2, faza=-0.4)
    _trzepot(k, 4, 26)

    def dod(k, f):
        for i, sk_ in enumerate(SKRZYDLA):
            for s, zn in STRONY_:
                _klucze(k, sk_ + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (0, zn * 40, zn * -26)), (f(0.3), (0, 0, zn * 42)), (f(0.38), (0, 0, zn * -18)), (f(0.46), (0, 0, zn * 40)),
                                              (f(0.54), (0, 0, zn * -16)), (f(0.62), (0, 0, zn * 34)), (f(0.72), (0, 0, zn * -10)), (f(0.84), (0, 0, zn * 14)), (f(1), (0, 0, 0))])
        _klucze(k, "Odwlok", "obrot", [(0, (0, 0, 0)), (f(0.2), (-16, 0, 0)), (f(0.42), (30, 0, 0)), (f(0.6), (-22, 0, 0)), (f(0.76), (14, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.48), (0, 0, -34)), (f(0.66), (0, 0, 26)), (f(0.82), (0, 0, -10)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.12)
    _skok(p, "radosc", 36, "Tulow", 1.0, 0.1, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.2, 0.1, dod, glebokosc=0.95)

    # psota: pętla akrobacyjna pilotki — rozpęd w tył, pełna pętla, wyhamowanie i salut głową
    k = p.klip("psota", 66, petla=False)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (10, (16, 0, 0)), (14, (20, 0, 0)), (20, (-30, 0, 0)), (30, (-180, 0, 0)), (40, (-330, 0, 0)), (46, (-372, 0, 0)), (52, (-356, 0, 0)), (58, (-360, 0, 0)), (66, (-360, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0.1, 0)), (10, (0, 0.02, -0.3)), (14, (0, 0.05, -0.36)), (20, (0, 0.3, 0.35)), (25, (0, 0.95, 0.5)), (30, (0, 1.45, 0.0)), (35, (0, 0.95, -0.45)), (40, (0, 0.3, -0.25)),
                                  (46, (0, 0.08, 0.12)), (54, (0, 0.14, 0)), (66, (0, 0.1, 0))])
    _klucze(k, "Odwlok", "obrot", [(0, (0, 0, 0)), (14, (-18, 0, 0)), (22, (34, 0, 0)), (40, (30, 0, 0)), (47, (-24, 0, 0)), (54, (12, 0, 0)), (66, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (24, (18, 0, 0)), (42, (18, 0, 0)), (50, (-20, 0, 10)), (58, (8, 0, -6)), (66, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (-12, 0, 0)), (46, (0, 0, 0)), (52, (16, 0, 0)), (58, (-8, 0, 8)), (66, (0, 0, 0))])
    _trzepot(k, 11, 22)
    _mrugniecia(k, (50, 57), sk)


def klipy_ognik(p, sk):
    ISKRY = ("Iskra1", "Iskra2")
    k = p.klip("spoczynek", 90, petla=True)                             # latarnia kołysze się jak na haku, płomyk migocze w środku
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.08, 0))
    k.cykl("Tulow", "obrot", (2, 0, 4), czestosc=1)
    k.cykl("Kolko", "obrot", (0, 0, 12), czestosc=1, faza=-0.2)
    k.cykl("Plomien", "przes", (0, 0.03, 0), czestosc=3)
    k.cykl("Plomien", "obrot", (0, 10, -5), czestosc=1, faza=-0.1)
    k.cykl("Plomyk", "obrot", (6, 0, 11), czestosc=5, faza=-0.2)
    k.cykl("Smuga", "obrot", (5, 0, 12), czestosc=2, faza=-0.1)
    k.cykl("Smuga2", "obrot", (8, 0, 20), czestosc=2, faza=-0.28)
    _orbity(k, 90, 1, ISKRY)
    _mrugniecia(k, (22, 54, 62), sk)

    k = p.klip("chod", 24, petla=True)                                  # sunie w powietrzu, latarnia odchyla się, ogon ciągnie z tyłu
    k.cykl("Tulow", "przes", (0, 0.08, 0), czestosc=2, srodek=(0, 0.28, 0))
    k.cykl("Tulow", "obrot", (4, 0, 5), czestosc=1, srodek=(12, 0, 0))
    k.cykl("Kolko", "obrot", (10, 0, 8), czestosc=2, faza=-0.3, srodek=(-18, 0, 0))
    k.cykl("Plomien", "obrot", (4, 0, 0), czestosc=2, srodek=(-8, 0, 0))
    k.cykl("Plomyk", "obrot", (8, 0, 8), czestosc=3, srodek=(-16, 0, 0), faza=-0.2)
    k.cykl("Smuga", "obrot", (10, 0, 8), czestosc=2, srodek=(40, 0, 0), faza=-0.2)
    k.cykl("Smuga2", "obrot", (16, 0, 14), czestosc=2, srodek=(16, 0, 0), faza=-0.4)
    _orbity(k, 24, 1, ISKRY)

    def dod(k, f):
        _klucze(k, "Dach", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.02, 0)), (f(0.57), (0, 0.42, 0)), (f(0.7), (0, 0.08, 0)), (f(0.75), (0, -0.03, 0)), (f(0.85), (0, 0.05, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Plomien", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.08, 0)), (f(0.5), (0, 0.16, 0)), (f(0.7), (0, -0.08, 0)), (f(0.84), (0, 0.05, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Plomyk", "obrot", [(0, (0, 0, 0)), (f(0.3), (18, 0, 0)), (f(0.56), (-20, 0, 14)), (f(0.74), (16, 0, -12)), (f(1), (0, 0, 0))])
        _klucze(k, "Smuga", "obrot", [(0, (0, 0, 0)), (f(0.4), (26, 0, 0)), (f(0.62), (-24, 0, 14)), (f(0.8), (12, 0, -10)), (f(1), (0, 0, 0))])
        _klucze(k, "Smuga2", "obrot", [(0, (0, 0, 0)), (f(0.48), (34, 0, 20)), (f(0.7), (-30, 0, -20)), (f(0.86), (12, 0, 10)), (f(1), (0, 0, 0))])
        _klucze(k, "Kolko", "obrot", [(0, (0, 0, 0)), (f(0.4), (30, 0, 0)), (f(0.62), (-44, 0, 0)), (f(0.76), (26, 0, 0)), (f(0.88), (-10, 0, 0)), (f(1), (0, 0, 0))])
        _orbity(k, k.dlugosc, 2, ISKRY)
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.06, dod, glebokosc=1.0)

    # POPIS epicki „Will-o'-Wisp” (72 kl.): płomyk kurczy się na dnie, latarnia dygocze (0–26) → WYSKAKUJE z latarni, dach
    # z pierścieniem leci w górę (kl. 30 = uderzenie 0.42) → zawis nad latarnią, rozgląda się → wpada z powrotem, dach „klap”
    k = p.klip("popis", 72, petla=False)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (8, (0, 0, 2)), (12, (0, 0, -3)), (15, (0, 0, 4)), (18, (0, 0, -5)), (21, (0, 0, 5)), (24, (0, 0, -4)), (27, (0, 0, 0), "liniowo"), (32, (-6, 0, 0)), (46, (4, 0, 0)), (60, (5, 0, 0)), (68, (0, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0.08, 0)), (20, (0, 0.02, 0)), (27, (0, 0.0, 0), "liniowo"), (31, (0, 0.2, 0)), (46, (0, 0.14, 0)), (58, (0, 0.1, 0)), (61, (0, 0.0, 0)), (66, (0, 0.12, 0)), (72, (0, 0.08, 0))])
    _klucze(k, "Plomien", "przes", [(0, (0, 0, 0)), (18, (0, -0.12, 0)), (27, (0, -0.16, 0), "liniowo"), (31, (0, 1.05, 0)), (37, (0, 1.22, 0)), (48, (0, 1.12, 0)), (57, (0, 0.0, 0), "liniowo"), (60, (0, -0.1, 0)), (66, (0, 0.04, 0)), (72, (0, 0, 0))])
    _klucze(k, "Plomien", "obrot", [(0, (0, 0, 0)), (27, (0, 0, 0)), (32, (-8, 0, 6)), (37, (0, 0, -8)), (40, (0, -20, 0)), (50, (0, 360, 0)), (72, (0, 360, 0))])
    _klucze(k, "Plomyk", "przes", [(0, (0, 0, 0)), (27, (0, -0.1, 0), "liniowo"), (32, (0, 0.18, 0)), (40, (0, 0.06, 0)), (50, (0, 0.1, 0)), (60, (0, -0.08, 0)), (72, (0, 0, 0))])
    k.cykl("Plomyk", "obrot", (8, 0, 14), czestosc=6)
    _klucze(k, "Dach", "przes", [(0, (0, 0, 0)), (27, (0, -0.02, 0), "liniowo"), (31, (0, 1.2, 0)), (38, (0, 1.56, 0)), (48, (0, 1.44, 0)), (58, (0, 0.1, 0), "liniowo"), (60, (0, -0.05, 0)), (64, (0, 0.07, 0)), (68, (0, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Dach", "obrot", [(0, (0, 0, 0)), (27, (0, 0, 0)), (40, (0, 210, 10)), (58, (0, 360, 0)), (72, (0, 360, 0))])
    _klucze(k, "Kolko", "obrot", [(0, (0, 0, 0)), (18, (0, 0, 16)), (24, (0, 0, -16)), (34, (50, 0, 0)), (46, (-30, 0, 0)), (60, (40, 0, 0)), (67, (-14, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Smuga", "obrot", [(0, (0, 0, 0)), (27, (0, 0, -20)), (36, (0, 0, 34)), (48, (0, 0, -24)), (60, (0, 0, 16)), (72, (0, 0, 0))])
    _klucze(k, "Smuga2", "obrot", [(0, (0, 0, 0)), (27, (0, 0, -30)), (40, (0, 0, 44)), (52, (0, 0, -30)), (63, (0, 0, 18)), (72, (0, 0, 0))])
    _orbity(k, 72, 3, ISKRY)
    _mrugniecia(k, (12, 18, 23, 63), sk)


def klipy_perlowa_wydra(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # tuli perłę, przechyla głowę, ogon faluje dwoma członami
    k.cykl("Tulow", "przes", (0, 0.018, 0), czestosc=3)
    k.cykl("Perla", "przes", (0, 0.03, 0), czestosc=3, faza=-0.08)
    k.cykl("Perla", "obrot", (0, 0, 10), czestosc=1)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (16, (0, 0, 0)), (24, (14, 0, 7)), (44, (14, 0, 7)), (54, (-5, -20, -5)), (74, (-5, -20, -5)), (84, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("LapaL", "obrot", (4, 0, 0), czestosc=3, faza=-0.05)
    k.cykl("LapaP", "obrot", (4, 0, 0), czestosc=3, faza=-0.05)
    k.cykl("Korona", "przes", (0, 0.012, 0), czestosc=3, faza=-0.2)
    k.cykl("Plecak", "obrot", (3, 0, 0), czestosc=3, faza=-0.15)
    k.cykl("Ogon", "obrot", (0, 14, 0), czestosc=2)
    k.cykl("Ogon2", "obrot", (4, 20, 0), czestosc=2, faza=-0.2)
    _mrugniecia(k, (30, 38, 64), sk)

    k = p.klip("chod", 20, petla=True)                                  # kaczkowaty truchcik z perłą w objęciach
    k.cykl("Tulow", "obrot", (0, 7, 8), czestosc=1, srodek=(5, 0, 0))
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.07, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (0, -5, -8), czestosc=1, faza=-0.06, srodek=(-5, 0, 0))
    k.cykl("NogaL", "obrot", (36, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (36, 0, 0), czestosc=1, faza=0.5)
    k.cykl("Perla", "przes", (0, 0.05, 0), czestosc=2, faza=-0.4, srodek=(0, 0.03, 0))
    k.cykl("LapaL", "obrot", (7, 0, 0), czestosc=2, faza=0.1)
    k.cykl("LapaP", "obrot", (7, 0, 0), czestosc=2, faza=0.1)
    k.cykl("Korona", "przes", (0, 0.045, 0), czestosc=2, srodek=(0, 0.035, 0), faza=-0.45)
    k.cykl("Plecak", "obrot", (9, 0, 4), czestosc=2, faza=-0.3, srodek=(6, 0, 0))
    k.cykl("Ogon", "obrot", (6, 20, 0), czestosc=1, faza=-0.2)
    k.cykl("Ogon2", "obrot", (8, 26, 0), czestosc=1, faza=-0.38)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (zn * 22, 0, zn * 12)), (f(0.62), (0, 0, 0))])
            _klucze(k, "Lapa" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (14, 0, 0)), (f(0.42), (-60, 0, zn * 12)), (f(0.6), (-50, 0, zn * 12)), (f(0.74), (8, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Perla", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.05, 0)), (f(0.54), (0, 0.62, 0.05)), (f(0.72), (0, -0.04, 0)), (f(0.84), (0, 0.03, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Korona", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.02, 0)), (f(0.57), (0, 0.4, 0)), (f(0.72), (0, 0.08, 0)), (f(0.77), (0, -0.04, 0)), (f(0.87), (0, 0.04, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.42), (34, 0, 0)), (f(0.62), (-14, 0, 0)), (f(0.8), (8, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon2", "obrot", [(0, (0, 0, 0)), (f(0.48), (40, 0, 0)), (f(0.68), (-20, 0, 0)), (f(0.86), (10, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.14)
    _skok(p, "radosc", 36, "Tulow", 0.85, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.06, dod, glebokosc=1.1)

    # POPIS legendarny „Pearl Tide” (84 kl.): kuca i tuli perłę (0–20) → PODRZUCA ją nad głowę (kl. 26) → perła zawisa
    # i rozbłyska jak księżyc, wydra wyskakuje z łapkami w górze (kl. 44 = uderzenie 0.524) → perła opada w objęcia
    k = p.klip("popis", 84, petla=False)
    _klucze(k, "Perla", "przes", [(0, (0, 0, 0)), (18, (0, -0.12, 0)), (22, (0, -0.14, 0), "liniowo"), (27, (0, 0.5, 0.12)), (36, (0, 1.95, -0.3)), (44, (0, 2.2, -0.45)), (56, (0, 2.12, -0.4)), (63, (0, 0.6, 0.12)),
                                  (66, (0, -0.1, 0)), (71, (0, 0.04, 0)), (76, (0, 0, 0))])
    _klucze(k, "Perla", "obrot", [(0, (0, 0, 0)), (22, (0, 0, 0)), (44, (0, 360, 0)), (66, (0, 720, 0)), (84, (0, 720, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (18, (0, -0.05, 0)), (22, (0, -0.06, 0), "liniowo"), (27, (0, 0.06, 0)), (33, (0, 0, 0)), (39, (0, -0.06, 0), "liniowo"), (44, (0, 0.3, 0)), (48, (0, 0.34, 0)), (55, (0, 0, 0), "liniowo"),
                                  (58, (0, -0.05, 0)), (63, (0, 0, 0)), (67, (0, -0.05, 0)), (74, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (18, (9, 0, 0)), (22, (10, 0, 0), "liniowo"), (28, (-8, 0, 0)), (39, (3, 0, 0)), (45, (-9, 0, 0)), (54, (-4, 0, 0)), (66, (7, 0, 0)), (74, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (18, (18, 0, 0)), (22, (18, 0, 0), "liniowo"), (30, (-26, 0, 0)), (44, (-30, 0, 0)), (54, (-26, 0, 0)), (64, (10, 0, 0)), (70, (6, 0, 12)), (78, (4, 0, 10)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (20, (0, -0.16, 0)), (27, (0, 0.05, 0)), (39, (0, -0.1, 0)), (45, (0, 0.06, 0)), (58, (0, -0.1, 0)), (63, (0, 0, 0)), (67, (0, -0.12, 0)), (76, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Lapa" + s, "obrot", [(0, (0, 0, 0)), (18, (16, 0, 0)), (22, (18, 0, 0), "liniowo"), (27, (-92, 0, zn * 44)), (39, (-84, 0, zn * 48)), (44, (-132, 0, zn * 54)), (54, (-124, 0, zn * 50)), (63, (-50, 0, zn * 16)),
                                         (67, (6, 0, 0)), (74, (0, 0, 0))])
        _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (39, (0, 0, 0)), (46, (zn * 20, 0, zn * 12)), (55, (0, 0, 0))])
    _klucze(k, "Korona", "przes", [(0, (0, 0, 0)), (42, (0, 0.02, 0)), (51, (0, 0.34, 0)), (58, (0, 0.05, 0)), (61, (0, -0.04, 0)), (66, (0, 0.03, 0)), (72, (0, 0, 0))])
    _klucze(k, "Plecak", "obrot", [(0, (0, 0, 0)), (22, (-6, 0, 0)), (30, (16, 0, 0)), (40, (-4, 0, 0)), (49, (22, 0, 0)), (58, (-8, 0, 0)), (68, (8, 0, 0)), (78, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (20, (10, 0, 0)), (30, (0, 24, 0)), (40, (0, -24, 0)), (48, (30, 0, 0)), (58, (-8, 0, 0)), (68, (0, 18, 0)), (76, (0, -12, 0)), (84, (0, 0, 0))])
    _klucze(k, "Ogon2", "obrot", [(0, (0, 0, 0)), (24, (12, 0, 0)), (34, (0, 30, 0)), (44, (0, -28, 0)), (52, (36, 0, 0)), (62, (-10, 0, 0)), (72, (0, 22, 0)), (79, (0, -12, 0)), (84, (0, 0, 0))])
    _mrugniecia(k, (12, 16, 68, 76), sk)


KLIPY = {"palkus": klipy_palkus, "nenufarek": klipy_nenufarek, "wazeczka": klipy_wazeczka, "ognik": klipy_ognik,
         "perlowa_wydra": klipy_perlowa_wydra}


if __name__ == "__main__":
    zapisz(PETY, "swiat/postacie/pety_bagna_candy.py")
