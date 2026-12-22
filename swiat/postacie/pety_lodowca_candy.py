# -*- coding: utf-8 -*-
"""PETY LODOWCA W STYLU CANDY SKY — PROPOZYCJA (Paweł 22.12.2026: „zróbmy jajo lodowca oraz pety tego biomu, żeby
wszystko było gotowe pod przyszłą budowę w studio”). Bryły, kości i klipy pięciu petów Frozen Egg z opisu w
B&C/Gra/Lodowiec — plan krainy (propozycja).md, §6: Moss Mouse (Common), Slip Penguin (Uncommon), Walrus Pup (Rare),
Narwhal Calf (Epic), Little Mammoth (Legendary).

Metoda, układ (przód = +Z, lewa = +X, ziemia y = 0) i pomocnicze funkcje: pety_lasu_candy.py. Każdy pet ma inną
sylwetkę i INNY SPOSÓB RUCHU: kulka się toczy, pingwin jedzie na brzuchu, mors człapie na płetwach, narwal pływa
w powietrzu, mamucik tupie. Wspólny znak krainy: jeden pomarańczowy drobiazg, który ktoś zgubił na lodowcu
(metka, gogle, koło ratunkowe, obręcz, derka).

    python -B swiat/postacie/pety_lodowca_candy.py               # liczby części i kości, bez zapisu
    python -B swiat/postacie/pety_lodowca_candy.py --zapisz      # dane przebudowy (przebudowa_dane/<id>.json)
    python -B swiat/postacie/przebuduj.py mamucik --filmy popis  # model i film klipu do swiat/postacie/wynik/

Do gry pety trafią dopiero przy budowie krainy: wpis w swiat/pety_proba/ustawienia.json (dziś celowo go nie ma).
"""
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.pety_bagna_candy import _glowa_skoku  # noqa: E402
from swiat.postacie.pety_lasu_candy import MRUG, STRONY, STRONY_, TUSZ, Bryly, _klucze, _mrugniecia, _skok, zapisz  # noqa: E402

LOD, LOD_J, LOD_C = "6FD0F2", "BDEFFF", "2F8FCB"
POM, POM_C = "F07A18", "B8520E"            # zguba z wyprawy: jeden akcent na każdym pecie
ROZ = "F58AA6"
KREM = "FFF1D8"
Z3 = (0, 0, 0)


def _wroc(k, kosc, kanal, *klucze, wyg="gladko"):
    """Klucze z automatycznym początkiem i końcem w zerze (klip jednorazowy)."""
    _klucze(k, kosc, kanal, [(0, Z3)] + list(klucze) + [(k.dlugosc, Z3)], wyg)


# ==================================================================== 1. MOSS MOUSE — kulka mchu z uszami (Common)
def mszysta_myszka():
    b = Bryly()
    M, M_J, M_C, MASKA, SKORKA = "4E8A2C", "74AC3A", "356A22", "F6EFC4", "D98E86"
    el = ((0, 2.95, 0), (5.0, 5.0, 4.8))
    b.k("Tulow", "Kulka", el[1], el[0], M)
    i = 0
    for w, krok, rozm in ((-48, 60, 1.5), (-16, 40, 1.65), (18, 40, 1.65), (50, 60, 1.6)):
        for az in range(0 if i % 2 else 20, 360, krok):
            if abs(((az + 180) % 360) - 180) < 52 and -40 < w < 45:
                continue                                    # miejsce na pyszczek
            b.kier("Tulow", "Kepka", el, az, w, (rozm, rozm * 0.9, 0.95), (M, M_J, M_C)[i % 3], wysun=-0.12)
            i += 1
    b.n("Tulow", "Maska", el, 0, 3.2, (3.6, 2.8, 0.7), MASKA, wysun=-0.32)
    b.oczy("Tulow", el, 0.92, 3.6, 1.04, 1.3, "7FBF3C", MASKA)
    b.n("Tulow", "Nosek", el, 0, 2.95, (0.62, 0.46, 0.5), ROZ, wysun=0.18)
    b.buzia("Tulow", el, 2.45, 0.62, TUSZ, grub=0.14)
    b.rumience("Tulow", el, 1.5, 2.85, (0.62, 0.4, 0.2))
    for zn, s in STRONY:
        for dy, a in ((0.1, 8), (-0.22, -10)):
            b.n("Tulow", "Was", el, zn * 1.8, 2.8 + dy, (1.0, 0.08, 0.08), "F6F4DC", obrot=zn * a, wysun=0.28)
        g = "Ucho" + s
        b.k(g, "Ucho", (2.3, 2.3, 0.75), (zn * 1.85, 5.75, 0.1), M_C, (0, 0, zn * -24))
        b.k(g, "Ucho srodek", (1.55, 1.55, 0.5), (zn * 1.85, 5.72, 0.36), ROZ, (0, 0, zn * -24))
        b.k(g, "Ucho kepka", (0.9, 0.7, 0.7), (zn * 1.45, 4.95, 0.25), M_J)
        b.k("Reka" + s, "Lapka", (0.62, 0.62, 0.7), (zn * 0.95, 1.55, 2.12), SKORKA)
        b.k("Noga" + s, "Stopka", (1.15, 0.62, 1.6), (zn * 1.05, 0.31, 0.95), SKORKA)
    # metka z wyprawy na lewym uchu
    b.walec("UchoL", "Kolczyk", (0.3, 0.3, 0.3), (2.62, 5.25, 0.42), "FFD257", (90, 0, 0))
    b.blok("UchoL", "Metka", (0.85, 0.62, 0.14), (2.72, 4.78, 0.5), POM, (0, 0, -14))
    b.blok("UchoL", "Metka pasek", (0.55, 0.12, 0.18), (2.72, 4.78, 0.5), KREM, (0, 0, -14))
    # dwa kwiatki w mchu i ogonek z listkiem
    b.kwiat("Tulow", "Kwiatek", (-1.2, 5.25, 0.75), -58, -14, 0.5, "FFFFFF", "FFD257")
    b.kwiat("Tulow", "Kwiatek", (0.35, 5.42, -0.75), -84, 0, 0.4, "FFD9EC", "FFD257")
    for j, p in enumerate(((0, 1.75, -2.5), (0, 1.75, -3.1), (0, 2.0, -3.65), (0, 2.5, -4.0), (0, 3.05, -4.05))):
        b.k("Ogon", "Ogonek", (0.52 - 0.03 * j,) * 3, p, SKORKA)
    b.k("Ogon", "Listek", (0.75, 1.15, 0.28), (0, 3.7, -3.85), M_J, (18, 0, 0))
    return b


# ==================================================================== 2. SLIP PENGUIN — pingwin ślizgacz (Uncommon)
def pingwin_slizgacz():
    b = Bryly()
    GR, GR_J, BI, DZ = "2B3A78", "43559E", "F6FAFF", "FF9A1F"
    el_t, el_g = ((0, 3.0, 0), (4.2, 5.4, 3.8)), ((0, 5.35, 0.3), (3.9, 3.3, 3.5))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], GR)
    b.n("Tulow", "Brzuch", el_t, 0, 2.6, (3.1, 4.3, 1.0), BI, wysun=-0.3)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], GR)
    for zn, s in STRONY:
        b.n("Glowa", "Maska", el_g, zn * 0.72, 5.15, (1.75, 2.0, 0.7), BI, wysun=-0.2)
    b.n("Glowa", "Maska dol", el_g, 0, 4.55, (2.2, 1.2, 0.7), BI, wysun=-0.2)
    b.oczy("Glowa", el_g, 0.82, 5.3, 0.92, 1.16, "4FC3FF", BI)
    b.k("Glowa", "Dziob", (1.05, 0.5, 1.15), (0, 4.82, 2.2), DZ)
    b.k("Glowa", "Dziob dol", (0.75, 0.32, 0.8), (0, 4.55, 2.08), "D8700E")
    b.rumience("Glowa", el_g, 1.36, 4.72, (0.6, 0.38, 0.2))
    # gogle z wyprawy podniesione na czoło
    b.walec("Gogle", "Pasek", (3.72, 0.5, 3.36), (0, 6.02, 0.18), POM, (-14, 0, 0))
    for zn, s in STRONY:
        b.n("Gogle", "Oprawa", el_g, zn * 0.72, 6.4, (1.32, 1.02, 0.6), POM_C, wysun=0.14)
        b.n("Gogle", "Szkielko", el_g, zn * 0.72, 6.4, (1.0, 0.74, 0.5), LOD, wysun=0.28, m="polysk")
        b.n("Gogle", "Blysk", el_g, zn * 0.72 - 0.22, 6.52, (0.3, 0.2, 0.2), "FFFFFF", wysun=0.54)
    # czubek z trzech sopelków
    for x, h, a in ((0, 1.25, 0), (0.42, 0.95, -24), (-0.42, 0.95, 24)):
        b.k("Glowa", "Sopelek", (0.42, h, 0.42), (x, 7.05 + h * 0.18, -0.15), LOD_J, (-14, 0, a), m="poswiata")
    for zn, s in STRONY:
        b.k("Reka" + s, "Skrzydelko", (0.72, 3.0, 1.55), (zn * 2.2, 3.1, 0), GR, (0, 0, zn * 14))
        b.k("Reka" + s, "Skrzydelko spod", (0.45, 2.3, 1.1), (zn * 2.02, 3.0, 0.05), GR_J, (0, 0, zn * 14))
        b.k("Noga" + s, "Stopa", (1.45, 0.5, 1.9), (zn * 1.0, 0.25, 0.75), DZ)
        for dx in (-0.42, 0, 0.42):
            b.k("Noga" + s, "Palec", (0.46, 0.42, 0.6), (zn * 1.0 + dx, 0.23, 1.6), "D8700E")
    b.k("Ogon", "Ogonek", (1.5, 0.55, 1.5), (0, 0.95, -2.0), GR, (24, 0, 0))
    return b


# ==================================================================== 3. WALRUS PUP — mały mors z kołem ratunkowym (Rare)
def maly_mors():
    b = Bryly()
    SK, SK_C, SK_J, PY, KL = "8E5A6E", "6A3F54", "AE788A", "F0CDB4", "FFF6E2"
    el_t, el_g = ((0, 2.45, -1.0), (4.7, 4.3, 6.2)), ((0, 4.75, 1.45), (4.4, 3.8, 3.7))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], SK)
    b.k("Tulow", "Zad", (3.3, 2.6, 3.0), (0, 1.55, -3.3), SK)
    b.n("Tulow", "Brzuch", ((0, 2.45, -0.6), (4.7, 4.3, 6.2)), 0, 1.9, (3.2, 3.0, 1.0), SK_J, wysun=-0.35)
    for az, w, r in ((70, 38, 0.6), (105, 22, 0.75), (140, 45, 0.55), (-75, 30, 0.7), (-115, 44, 0.6), (-140, 18, 0.7), (180, 48, 0.6)):
        b.kier("Tulow", "Plamka", el_t, az, w, (r, r * 0.85, 0.2), SK_C, wysun=0.02)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], SK)
    b.oczy("Glowa", el_g, 1.02, 5.35, 0.95, 1.2, "6FC8FF", SK)
    for zn, s in STRONY:
        b.k("Glowa", "Policzek", (2.0, 1.65, 1.6), (zn * 0.8, 4.05, 2.85), PY)
        b.k("Glowa", "Kiel", (0.46, 1.75, 0.5), (zn * 0.62, 2.85, 3.3), KL, (-6, 0, zn * 4))
        b.k("Glowa", "Kiel czubek", (0.32, 0.6, 0.34), (zn * 0.67, 2.2, 3.36), LOD_J, (-6, 0, zn * 4), m="poswiata")
        # wąsy z sopelków: trzy na stronę, rosną w dół i na boki
        for j, (x, y, a, dl) in enumerate(((1.45, 4.25, 66, 1.15), (1.35, 3.8, 46, 1.25), (1.12, 3.42, 24, 1.05))):
            b.k("Glowa", "Sopel", (0.27, dl, 0.27), (zn * (x + 0.32), y - 0.2, 3.2), LOD_J, (-8, 0, zn * a), m="poswiata")
        b.n("Glowa", "Brew", el_g, zn * 1.02, 6.12, (0.85, 0.32, 0.36), LOD_J, obrot=zn * 12, wysun=0.12)
        for dx, dy in ((-0.2, 0.15), (0.25, 0.1), (0.05, -0.22)):
            b.k("Glowa", "Kropka", (0.17, 0.17, 0.14), (zn * 0.85 + dx, 4.05 + dy, 3.62), SK_C)
    b.k("Glowa", "Nosek", (1.0, 0.68, 0.6), (0, 4.75, 3.32), "3E2434")
    b.k("Glowa", "Czuprynka", (1.0, 0.8, 1.0), (0, 6.6, 1.2), SK_C)
    b.rumience("Glowa", el_g, 1.78, 4.75, (0.6, 0.4, 0.2))
    # koło ratunkowe na szyi (osobna kość: podskakuje)
    c, n = (0, 3.05, 0.75), 24
    for j in range(n):
        a = 2 * math.pi * j / n
        x, z = math.sin(a) * 2.35, math.cos(a) * 2.25
        b.k("Kolo", "Kolo", (1.12, 1.12, 1.12), (c[0] + x, c[1] - z * 0.52, c[2] + z * 0.85), KREM if j % 6 in (0, 1) else POM)
    for zn, s in STRONY:
        b.k("Reka" + s, "Pletwa", (2.2, 0.62, 1.7), (zn * 2.75, 0.5, 1.15), SK_C, (0, zn * -28, zn * -9))
        b.k("Reka" + s, "Ramie", (1.5, 1.4, 1.5), (zn * 1.95, 1.15, 0.8), SK)
        for dz in (-0.42, 0.05, 0.5):
            b.k("Reka" + s, "Pazurek", (0.3, 0.24, 0.3), (zn * 3.7, 0.36, 1.55 + dz), KL)
        b.k("Ogon", "Pletwa tylna", (1.5, 0.5, 2.1), (zn * 0.85, 0.42, -5.1), SK_C, (0, zn * -26, 0))
    b.k("Ogon", "Nasada", (1.8, 1.1, 1.6), (0, 0.85, -4.3), SK)
    return b


# ==================================================================== 4. NARWHAL CALF — narwal pływający w powietrzu (Epic)
def maly_narwal():
    b = Bryly()
    GR, GR_C, BR, CE = "4C6FCB", "33509F", "E8F1FF", "2C4488"
    el_t, el_g = ((0, 3.9, -0.4), (4.3, 3.8, 5.6)), ((0, 4.1, 1.35), (4.3, 3.7, 3.9))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], GR)
    b.k("Tulow", "Brzuch", (3.7, 2.6, 5.2), (0, 3.1, -0.1), BR)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], GR)
    b.k("Glowa", "Podbrodek", (3.6, 2.3, 3.5), (0, 3.35, 1.55), BR)
    b.oczy("Glowa", el_g, 1.22, 4.35, 1.02, 1.28, "B46CFF", GR)
    b.buzia("Glowa", ((0, 3.35, 1.55), (3.6, 2.3, 3.5)), 3.35, 0.8, TUSZ, grub=0.16)
    b.rumience("Glowa", el_g, 1.8, 3.62, (0.66, 0.42, 0.2))
    for az, w, r in ((62, 40, 0.5), (90, 28, 0.62), (120, 48, 0.5), (150, 30, 0.6), (-62, 34, 0.55), (-95, 44, 0.55), (-125, 26, 0.65), (-150, 50, 0.5),
                     (180, 62, 0.6), (180, 34, 0.5)):
        b.kier("Tulow", "Cetka", el_t, az, w, (r, r * 0.85, 0.2), CE, wysun=0.02)
    # róg: skręcone segmenty, świeci coraz mocniej ku końcowi; na nasadzie pomarańczowa obręcz ze zgubionej liny
    kat = 48.0
    ky, kz = math.sin(math.radians(kat)), math.cos(math.radians(kat))
    for j in range(8):
        t = 0.2 + j * 0.42
        r = 0.86 - 0.085 * j
        b.k("Rog", "Rog", (r, 0.62, r), (0, 5.35 + ky * t, 2.75 + kz * t), ("FFE3A0", "8FE8FF")[j % 2], (90 - kat, 0, 16 if j % 2 else -16),
            m="swiecacy" if j > 4 else "poswiata")
    b.walec("Rog", "Obrecz", (1.12, 0.36, 1.12), (0, 5.35 + ky * 0.12, 2.75 + kz * 0.12), POM, (90 - kat, 0, 0))
    b.k("Glowa", "Grzbiet", (0.5, 0.5, 1.4), (0, 5.85, 0.2), GR_C)
    for zn, s in STRONY:
        b.k("Reka" + s, "Pletwa", (2.3, 0.5, 1.35), (zn * 2.7, 2.95, 0.75), GR_C, (0, zn * 22, zn * -24))
        b.k("Reka" + s, "Pletwa brzeg", (1.5, 0.4, 0.5), (zn * 2.9, 2.86, 1.2), LOD, (0, zn * 22, zn * -24), m="poswiata")
    for j, (z, y, r) in enumerate(((-2.6, 3.9, 2.7), (-3.5, 4.0, 2.05), (-4.3, 4.2, 1.5))):
        b.k("Ogon", "Ogon", (r, r * 0.92, 1.9), (0, y, z), GR)
        b.k("Ogon", "Ogon spod", (r * 0.8, r * 0.5, 1.7), (0, y - r * 0.26, z), BR)
    for zn, s in STRONY:
        b.k("Ogon2", "Pletwa ogonowa", (2.3, 0.5, 1.5), (zn * 1.05, 4.5, -5.6), GR_C, (0, zn * 30, zn * 12))
        b.k("Ogon2", "Pletwa brzeg", (1.5, 0.36, 0.5), (zn * 1.2, 4.55, -6.2), LOD, (0, zn * 30, zn * 12), m="poswiata")
    b.k("Ogon2", "Nasada", (1.1, 0.9, 1.3), (0, 4.4, -5.1), GR)
    # dwie bańki krążące przy pecie
    for kosc, p, r in (("Banka1", (2.75, 5.7, -0.4), 0.82), ("Banka2", (-2.75, 5.0, -1.3), 0.62)):
        b.k(kosc, "Banka", (r, r, r), p, "A8ECFF", m="poswiata")
        b.k(kosc, "Banka blysk", (r * 0.36, r * 0.36, r * 0.24), (p[0] - r * 0.18, p[1] + r * 0.22, p[2] + r * 0.4), "FFFFFF", m="swiecacy")
    return b


# ==================================================================== 5. LITTLE MAMMOTH — mamucik z kłami z zorzy (Legendary)
def mamucik():
    b = Bryly()
    FU, FU_C, FU_J, ST, PAZ = "8A4A2E", "5E2F20", "B06A3C", "6E3A28", "F2DDBC"
    ZORZA = ("FFE9B8", "FF7CC4", "C77CFF", "6FA8FF", "5CF0BE")
    el_t, el_g = ((0, 3.2, -1.1), (4.7, 4.1, 5.0)), ((0, 5.0, 1.2), (4.6, 4.2, 3.9))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], FU)
    for j, az in enumerate(range(18, 360, 36)):                    # spódniczka z futra
        if abs(((az + 180) % 360) - 180) < 40:
            continue
        b.kier("Tulow", "Fredzel", el_t, az, -22, (1.6, 1.9, 0.9), (FU_C, FU, FU_J)[j % 3], wysun=-0.12)
    b.k("Tulow", "Kark", (2.7, 1.9, 2.4), (0, 5.0, -0.5), FU_J)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], FU)
    for x, y, z, r, kol in ((0, 7.05, 0.9, 1.9, FU_J), (0.75, 6.85, 1.1, 1.4, FU), (-0.75, 6.85, 1.1, 1.4, FU), (0, 6.75, 1.95, 1.25, FU_J),
                            (0.0, 7.6, 0.55, 1.15, FU_C)):
        b.k("Glowa", "Czupryna", (r, r * 0.85, r), (x, y, z), kol)
    b.oczy("Glowa", el_g, 1.18, 5.45, 1.05, 1.3, "FF8AD0", FU)
    b.rumience("Glowa", el_g, 1.85, 4.7, (0.66, 0.42, 0.2))
    for zn, s in STRONY:
        g = "Ucho" + s
        b.k(g, "Ucho", (0.75, 2.1, 1.7), (zn * 2.45, 5.0, 0.75), FU_C, (0, zn * -16, zn * 16))
        b.k(g, "Ucho srodek", (0.5, 1.45, 1.15), (zn * 2.62, 4.95, 0.95), "D98476", (0, zn * -16, zn * 16))
        # kły z zorzy: od kremowej nasady przez róż i fiolet do mięty
        pk = ((0.95, 3.9, 2.6), (1.25, 3.3, 3.3), (1.5, 3.05, 4.1), (1.42, 3.35, 4.95), (1.1, 3.95, 5.35))
        for j in range(11):
            t = j / 10.0 * (len(pk) - 1)
            i = min(int(t), len(pk) - 2)
            q = [pk[i][m] + (pk[i + 1][m] - pk[i][m]) * (t - i) for m in range(3)]
            r = 0.86 - 0.045 * j
            b.k("Kly", "Kiel", (r, r, r), (zn * q[0], q[1], q[2]), ZORZA[min(4, (j + 1) // 2)], m="swiecacy" if j > 1 else "zwykly")
        b.n("Glowa", "Brew", el_g, zn * 1.15, 6.3, (0.85, 0.34, 0.36), FU_C, obrot=zn * 10, wysun=0.08)
    # trąba: dwie kości
    for kosc, p, r in (("Traba", (0, 4.55, 3.0), 1.45), ("Traba", (0, 3.95, 3.4), 1.25), ("Traba", (0, 3.35, 3.65), 1.12),
                       ("Traba2", (0, 2.75, 3.8), 1.02), ("Traba2", (0, 2.2, 4.0), 0.94), ("Traba2", (0, 1.8, 4.4), 0.88), ("Traba2", (0, 1.75, 4.9), 0.86)):
        b.k(kosc, "Traba", (r, r, r), p, FU if r > 1.0 else ST)
    b.k("Traba2", "Traba koniec", (0.62, 0.62, 0.3), (0, 1.8, 5.3), "D98476")
    b.k("Glowa", "Usmiech", (1.1, 0.18, 0.2), (0.0, 3.45, 2.75), TUSZ)
    # pomarańczowa derka z wyprawy z frędzlami i metką
    b.k("Derka", "Derka", (4.95, 3.9, 2.7), (0, 3.4, -1.55), POM)
    for dz in (-0.72, 0.72):
        b.k("Derka", "Derka pasek", (5.02, 3.98, 0.42), (0, 3.42, -1.55 + dz), KREM)
    for zn, s in STRONY:
        for dz in (-0.95, -0.32, 0.32, 0.95):
            b.k("Derka", "Fredzelek", (0.3, 0.7, 0.3), (zn * 2.36, 2.3, -1.55 + dz), "FFD257")
        for para, z in (("Przod", 0.45), ("Tyl", -2.55)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (1.65, 2.4, 1.65), (zn * 1.25, 1.2, z), ST)
            b.k(g, "Stopa", (1.75, 0.75, 1.8), (zn * 1.25, 0.38, z + 0.05), FU_C)
            for dx in (-0.42, 0, 0.42):
                b.k(g, "Pazur", (0.42, 0.42, 0.34), (zn * 1.25 + dx, 0.3, z + 0.88), PAZ)
    b.k("Ogon", "Ogonek", (0.5, 1.5, 0.5), (0, 3.1, -3.75), FU, (24, 0, 0))
    b.k("Ogon", "Ogonek kitka", (0.8, 0.95, 0.8), (0, 2.3, -4.1), FU_C)
    # dwa strzępy zorzy krążące nad grzbietem (aura legendy)
    for kosc, p, zn in (("Zorza1", (2.7, 7.3, -0.6), 1), ("Zorza2", (-2.7, 6.6, -0.6), -1)):
        for j in range(5):                                         # wstążka: długie, zachodzące na siebie pasy; ku końcom cieńsza
            u = j / 4.0 - 0.5
            b.k(kosc, "Strzep", (0.2, 1.05 - 2.4 * u * u, 1.05), (p[0] - zn * 0.45 * (2 * u) ** 2, p[1] + 0.12 * math.sin(j * 1.6), p[2] + u * 2.0),
                ZORZA[1 + min(3, j)] if zn > 0 else ZORZA[4 - min(3, j)], (0, zn * 50 * u, 0), m="swiecacy")
    return b


def _cztery(prz_y, prz_z, tyl_y, tyl_z, x):
    return [("LapaPrzodL", "Tulow", (x, prz_y, prz_z)), ("LapaTylL", "Tulow", (x, tyl_y, tyl_z)),
            ("LapaPrzodP", "Tulow", (-x, prz_y, prz_z)), ("LapaTylP", "Tulow", (-x, tyl_y, tyl_z))]


# ==================================================================== kości (nazwa, rodzic, staw w jednostkach roboczych)
PETY = {
    "mszysta_myszka": {"nazwa": "Moss Mouse", "pl": "Mszysta Myszka", "rzadkosc": "pospolity", "buduj": mszysta_myszka, "wysokosc": 2.2,
                       "glowa": "UchoL", "kosci": [
        ("Tulow", "Root", (0, 2.95, 0)), ("Powieki", "Tulow", (0, 3.6, 0)),
        ("UchoL", "Tulow", (1.35, 4.8, 0.1)), ("RekaL", "Tulow", (0.95, 1.7, 1.7)), ("NogaL", "Tulow", (1.05, 0.7, 0.4)),
        ("UchoP", "Tulow", (-1.35, 4.8, 0.1)), ("RekaP", "Tulow", (-0.95, 1.7, 1.7)), ("NogaP", "Tulow", (-1.05, 0.7, 0.4)),
        ("Ogon", "Tulow", (0, 1.75, -2.2))]},
    "pingwin_slizgacz": {"nazwa": "Slip Penguin", "pl": "Pingwin Ślizgacz", "rzadkosc": "zwykly", "buduj": pingwin_slizgacz, "wysokosc": 2.45,
                         "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.0, 0)), ("Glowa", "Tulow", (0, 4.5, 0.1)), ("Powieki", "Glowa", (0, 5.3, 0.3)), ("Gogle", "Glowa", (0, 5.9, 0.2)),
        ("RekaL", "Tulow", (1.8, 4.3, 0)), ("NogaL", "Tulow", (1.0, 0.7, 0)),
        ("RekaP", "Tulow", (-1.8, 4.3, 0)), ("NogaP", "Tulow", (-1.0, 0.7, 0)), ("Ogon", "Tulow", (0, 1.1, -1.4))]},
    "maly_mors": {"nazwa": "Walrus Pup", "pl": "Mały Mors", "rzadkosc": "rzadki", "buduj": maly_mors, "wysokosc": 2.5, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 0.9, -2.6)), ("Glowa", "Tulow", (0, 3.6, 0.6)), ("Powieki", "Glowa", (0, 5.35, 1.45)), ("Kolo", "Tulow", (0, 3.05, 0.75)),
        ("RekaL", "Tulow", (1.7, 1.4, 0.7)), ("RekaP", "Tulow", (-1.7, 1.4, 0.7)), ("Ogon", "Tulow", (0, 0.9, -3.8))]},
    "maly_narwal": {"nazwa": "Narwhal Calf", "pl": "Mały Narwal", "rzadkosc": "epicki", "buduj": maly_narwal, "wysokosc": 2.8, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 3.9, 0)), ("Glowa", "Tulow", (0, 4.0, 0.4)), ("Powieki", "Glowa", (0, 4.35, 1.35)), ("Rog", "Glowa", (0, 5.35, 2.75)),
        ("RekaL", "Tulow", (1.8, 3.2, 0.7)), ("RekaP", "Tulow", (-1.8, 3.2, 0.7)),
        ("Ogon", "Tulow", (0, 3.9, -2.0)), ("Ogon2", "Ogon", (0, 4.35, -4.7)),
        ("Banka1", "Tulow", (2.75, 5.7, -0.4)), ("Banka2", "Tulow", (-2.75, 5.0, -1.3))]},
    "mamucik": {"nazwa": "Little Mammoth", "pl": "Mamucik", "rzadkosc": "legendarny", "buduj": mamucik, "wysokosc": 3.1, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 2.2, -1.1)), ("Glowa", "Tulow", (0, 4.6, 0.6)), ("Powieki", "Glowa", (0, 5.45, 1.2)), ("Kly", "Glowa", (0, 4.0, 2.4)),
        ("UchoL", "Glowa", (2.05, 5.5, 0.7)), ("UchoP", "Glowa", (-2.05, 5.5, 0.7)),
        ("Traba", "Glowa", (0, 4.6, 2.7)), ("Traba2", "Traba", (0, 3.05, 3.7)), ("Derka", "Tulow", (0, 3.4, -1.55))]
        + _cztery(2.2, 0.45, 2.2, -2.55, 1.25)
        + [("Ogon", "Tulow", (0, 3.8, -3.4)), ("Zorza1", "Tulow", (0, 7.3, -0.6)), ("Zorza2", "Tulow", (0, 6.6, -0.6))]},
}


# ==================================================================== klipy (zasady i kierunki: pety_lasu_candy.py)
# obrót X + = nos w dół, − = w tył; obrót Z + = góra w prawą stronę peta (−X); ręka L na zewnątrz = +Z, P = −Z;
# przesunięcia w studach modelu w grze (sk = study na jednostkę roboczą). 30 kl./s.
def _schowana(sk):
    """Myszka zwinięta w kulkę: przesunięcia części do środka."""
    return {"UchoL": (-0.75 * sk, -1.75 * sk, 0), "UchoP": (0.75 * sk, -1.75 * sk, 0), "NogaL": (0, 1.15 * sk, -0.5 * sk), "NogaP": (0, 1.15 * sk, -0.5 * sk),
            "RekaL": (0, 0.2 * sk, -0.6 * sk), "RekaP": (0, 0.2 * sk, -0.6 * sk), "Ogon": (0, 0.4 * sk, 2.2 * sk)}


def klipy_mszysta_myszka(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                 # oddech, uszy łowią dźwięki, węszy, ogonek się kiwa
    k.cykl("Tulow", "przes", (0, 0.022, 0), czestosc=3, srodek=(0, 0.02, 0))
    for s, zn in STRONY_:
        a = 18 if s == "L" else 50
        _klucze(k, "Ucho" + s, "obrot", [(0, Z3), (a, Z3), (a + 3, (-10, 0, zn * -16)), (a + 7, (4, 0, zn * 6)), (a + 11, Z3), (90, Z3)])
        _klucze(k, "Reka" + s, "obrot", [(0, Z3), (62, Z3), (65, (-24, 0, 0)), (68, Z3), (71, (-24, 0, 0)), (74, Z3), (90, Z3)])
    k.cykl("Tulow", "obrot", (0, 0, 2.5), czestosc=1)
    k.cykl("Ogon", "obrot", (0, 16, 0), czestosc=2)
    _mrugniecia(k, (12, 44, 82), sk)

    k = p.klip("chod", 20, petla=True)                      # toczy się: uszy i łapki schowane w mchu, pełny obrót na pętlę
    for kosc, v in _schowana(sk).items():
        _klucze(k, kosc, "przes", [(0, v), (20, v)])
    _klucze(k, "Tulow", "obrot", [(0, Z3), (10, (180, 0, 0)), (20, (360, 0, 0))], "liniowo")
    k.cykl("Tulow", "przes", (0, 0.05, 0), czestosc=2, srodek=(0, 0.02 - 0.3 * sk, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Ucho" + s, "obrot", [(0, Z3), (f(0.2), (0, 0, zn * -10)), (f(0.42), (-26, 0, zn * -14)), (f(0.62), (22, 0, 0)), (f(0.8), (-8, 0, 0)), (f(1), Z3)])
            _klucze(k, "Noga" + s, "obrot", [(0, Z3), (f(0.42), (36, 0, 0)), (f(0.62), Z3)])
            _klucze(k, "Reka" + s, "obrot", [(0, Z3), (f(0.42), (-60, 0, 0)), (f(0.7), Z3)])
        _klucze(k, "Ogon", "obrot", [(0, Z3), (f(0.42), (-34, 0, 0)), (f(0.62), (16, 0, 0)), (f(1), Z3)])
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.04, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.04, dod, glebokosc=0.95)

    # psota: chowa uszy i łapki, toczy się w przód i z powrotem, wraca z zawrotem głowy, uszy wyskakują jedno po drugim
    k = p.klip("psota", 110, petla=False)
    dol = -0.3 * sk
    for kosc, v in _schowana(sk).items():
        wyj = {"UchoL": 76, "UchoP": 86}.get(kosc, 68)
        poza = tuple(-0.18 * x for x in v)
        _wroc(k, kosc, "przes", (4, Z3), (12, v), (wyj, v), (wyj + 5, poza), (wyj + 9, Z3))
    _wroc(k, "Tulow", "przes", (6, (0, 0.05, 0)), (12, (0, dol, 0)), (16, (0, dol, -0.12)), (38, (0, dol, 1.5)), (43, (0, dol, 1.5)), (66, (0, dol, 0)),
          (72, (0, 0.05, 0)), (76, Z3))
    _wroc(k, "Tulow", "obrot", (12, Z3), (16, (-16, 0, 0)), (38, (360, 0, 0)), (43, (360, 0, 0)), (66, Z3), (74, (0, 0, 9)), (82, (0, 0, -9)), (90, (0, 0, 6)),
          (98, (0, 0, -3)))
    _mrugniecia(k, (78, 88, 100), sk)


def klipy_pingwin_slizgacz(p, sk):
    k = p.klip("spoczynek", 96, petla=True)                 # przestępuje z nogi na nogę, macha skrzydełkami, gogle podskakują
    k.cykl("Tulow", "obrot", (0, 0, 4), czestosc=2)
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=4, srodek=(0, 0.02, 0))
    k.cykl("Glowa", "obrot", (0, 0, -3), czestosc=2, faza=-0.1)
    _klucze(k, "Glowa", "przes", [(0, Z3), (34, Z3), (38, (0, 0.05, 0)), (42, Z3), (96, Z3)])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, Z3), (30, Z3), (34, (0, 0, zn * 46)), (38, (0, 0, zn * 14)), (42, (0, 0, zn * 46)), (46, (0, 0, zn * 14)), (52, Z3), (96, Z3)])
    k.cykl("Ogon", "obrot", (0, 14, 0), czestosc=4)
    _mrugniecia(k, (16, 62, 70), sk)

    k = p.klip("chod", 24, petla=True)                      # jedzie na brzuchu: głowa w górze, skrzydełka wiosłują, ogonek steruje
    k.cykl("Tulow", "przes", (0.05, 0.025, 0), czestosc=1, srodek=(0, 0.92 * sk, -1.4 * sk))
    k.cykl("Tulow", "obrot", (2, 0, 6), czestosc=1, srodek=(82, 0, 0))
    k.cykl("Glowa", "obrot", (3, 0, -5), czestosc=1, faza=-0.1, srodek=(-72, 0, 0))
    k.cykl("Gogle", "obrot", (3, 0, 0), czestosc=2)
    for s, zn in STRONY_:
        k.cykl("Reka" + s, "obrot", (30, 0, zn * 10), czestosc=1, srodek=(10, 0, zn * 34))
        k.cykl("Noga" + s, "obrot", (12, 0, 0), czestosc=2, faza=0.0 if s == "L" else 0.5, srodek=(72, 0, 0))
    k.cykl("Ogon", "obrot", (0, 18, 0), czestosc=1, faza=0.2)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, Z3), (f(0.2), (0, 0, zn * -4)), (f(0.32), (0, 0, zn * 88)), (f(0.4), (0, 0, zn * 40)), (f(0.48), (0, 0, zn * 88)),
                                             (f(0.62), (0, 0, zn * 60)), (f(0.76), (0, 0, zn * -4)), (f(1), Z3)])
            _klucze(k, "Noga" + s, "obrot", [(0, Z3), (f(0.42), (40, 0, 0)), (f(0.62), Z3)])
        _klucze(k, "Gogle", "przes", [(0, Z3), (f(0.48), (0, 0.1, 0)), (f(0.62), (0, 0.12, 0)), (f(0.7), (0, -0.03, 0)), (f(0.85), Z3)])
        _glowa_skoku(k, f, "Glowa", 0.12)
    _skok(p, "radosc", 36, "Tulow", 0.85, 0.02, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.02, dod, glebokosc=1.05)

    # psota: trzy kroczki rozbiegu, hop na brzuch, ślizg z pełnym obrotem, wstaje i poprawia gogle
    k = p.klip("psota", 116, petla=False)
    lez = 0.92 * sk
    for i, f0 in enumerate((4, 9, 14)):
        a, c = ("L", "P") if i % 2 == 0 else ("P", "L")
        k.klucz(f0, "Noga" + a, obrot=(-30, 0, 0))
        k.klucz(f0, "Noga" + c, obrot=(20, 0, 0))
    for s, zn in STRONY_:
        k.klucz(0, "Noga" + s, obrot=Z3)
        _klucze(k, "Noga" + s, "obrot", [(20, Z3), (28, (72, 0, 0)), (72, (72, 0, 0)), (84, Z3), (116, Z3)])
        _wroc(k, "Reka" + s, "obrot", (6, (0, 0, zn * 50)), (18, (0, 0, zn * 70)), (26, (-150, 0, zn * 10)), (34, (20, 0, zn * 40)), (70, (20, 0, zn * 40)),
              (78, (-60, 0, zn * 20)), (86, Z3), *([(94, (-150, 0, zn * -18)), (104, (-150, 0, zn * -18)), (110, Z3)] if s == "L" else [(110, Z3)]))
    _wroc(k, "Tulow", "obrot", (4, (4, 0, 7)), (9, (4, 0, -7)), (14, (4, 0, 7)), (18, (-10, 0, 0)), (28, (82, 0, 0)), (32, (84, 0, 0)), (50, (82, 180, 0)),
          (66, (82, 360, 0)), (72, (82, 360, 0)), (82, (-8, 360, 0)), (88, (3, 360, 0)), (92, (0, 360, 0)), (115, (0, 360, 0)))
    _wroc(k, "Tulow", "przes", (14, (0, 0, 0.25)), (18, (0, 0.0, 0.3)), (23, (0, 0.75, 0.2)), (28, (0, lez + 0.08, 0.1)), (31, (0, lez - 0.03, 0.2)), (50, (0, lez, 0.75)),
          (66, (0, lez, 0.35)), (72, (0, lez, 0.1)), (82, (0, 0.06, 0)), (88, Z3))
    _wroc(k, "Glowa", "obrot", (18, (8, 0, 0)), (28, (-72, 0, 0)), (72, (-72, 0, 0)), (82, (6, 0, 0)), (88, Z3), (96, (6, 0, -8)), (104, (6, 0, -8)), (110, Z3))
    _wroc(k, "Gogle", "przes", (24, (0, 0.08, 0)), (30, (0, -0.05, 0.05)), (92, (0, -0.05, 0.05)), (100, (0, 0.05, 0)), (106, Z3))
    _mrugniecia(k, (90, 108), sk)


def klipy_maly_mors(p, sk):
    k = p.klip("spoczynek", 100, petla=True)                # ciężki oddech brzucha, koło ratunkowe buja, płetwa klepie lód
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=2, srodek=(0, 0.02, 0))
    k.cykl("Kolo", "przes", (0, 0.035, 0), czestosc=2, faza=-0.15)
    k.cykl("Kolo", "obrot", (2, 0, 3), czestosc=2, faza=-0.2)
    _klucze(k, "Glowa", "obrot", [(0, Z3), (22, Z3), (30, (-4, 18, 6)), (46, (-4, 18, 6)), (54, (6, 0, 0)), (60, (-3, 0, 0)), (66, Z3), (100, Z3)])
    _klucze(k, "RekaP", "obrot", [(0, Z3), (66, Z3), (69, (0, 0, -24)), (72, Z3), (75, (0, 0, -24)), (78, Z3), (100, Z3)])
    k.cykl("Ogon", "obrot", (0, 10, 0), czestosc=2)
    _mrugniecia(k, (14, 56, 88), sk)

    k = p.klip("chod", 24, petla=True)                      # człapie: płetwy pchają razem, przód podskakuje, zad dogania
    _klucze(k, "Tulow", "obrot", [(0, Z3), (6, (-13, 0, 0)), (12, (-5, 0, 0)), (16, (1, 0, 0)), (24, Z3)])
    _klucze(k, "Tulow", "przes", [(0, (0, 0.01, -0.05)), (6, (0, 0.06, 0.08)), (12, (0, 0.05, 0.14)), (16, (0, 0.01, 0.06)), (24, (0, 0.01, -0.05))])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, (0, zn * 10, 0)), (6, (0, zn * -30, zn * 20)), (12, (0, zn * -26, zn * 6)), (16, (0, zn * -8, 0)), (24, (0, zn * 10, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (4, 0, 0)), (6, (10, 0, 0)), (12, (-2, 0, 0)), (17, (8, 0, 0)), (24, (4, 0, 0))])
    _klucze(k, "Kolo", "przes", [(0, Z3), (6, (0, -0.05, 0)), (12, (0, 0.09, 0)), (18, (0, -0.05, 0)), (24, Z3)])
    _klucze(k, "Ogon", "obrot", [(0, Z3), (6, (13, 0, 0)), (12, (5, 12, 0)), (18, (-2, -12, 0)), (24, Z3)])

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, Z3), (f(0.2), (0, 0, zn * -6)), (f(0.4), (0, zn * -20, zn * 60)), (f(0.62), (0, 0, zn * 30)), (f(0.72), Z3), (f(1), Z3)])
        _klucze(k, "Ogon", "obrot", [(0, Z3), (f(0.42), (28, 0, 0)), (f(0.62), (-6, 0, 0)), (f(0.8), Z3)])
        _klucze(k, "Kolo", "przes", [(0, Z3), (f(0.2), (0, 0.04, 0)), (f(0.42), (0, -0.07, 0)), (f(0.6), (0, 0.16, 0)), (f(0.72), (0, -0.06, 0)), (f(0.86), (0, 0.03, 0)), (f(1), Z3)])
        _glowa_skoku(k, f, "Glowa", 0.12)
    _skok(p, "radosc", 38, "Tulow", 0.75, 0.0, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.05, 0.0, dod, glebokosc=1.05)

    # psota: podnosi się, klaszcze płetwami cztery razy (coraz szybciej), kłania się i dumnie zadziera nos
    k = p.klip("psota", 110, petla=False)
    w = 34
    _wroc(k, "Tulow", "obrot", (6, (4, 0, 0)), (18, (-w - 4, 0, 0)), (24, (-w, 0, 0)), (62, (-w, 0, 0)), (74, (3, 0, 0)), (80, Z3), (109, Z3))
    _wroc(k, "Ogon", "obrot", (6, (-4, 0, 0)), (18, (w + 4, 0, 0)), (24, (w, 0, 0)), (62, (w, 0, 0)), (74, (-3, 0, 0)), (80, Z3), (109, Z3))
    klask = (28, 37, 45, 52)
    for s, zn in STRONY_:
        r = [(6, Z3), (20, (-40, zn * -8, zn * 40))]
        for i, f0 in enumerate(klask):
            r += [(f0, (-52, zn * -76, zn * 10), "liniowo"), (f0 + 3, (-46, zn * -24, zn * 26))]
        r += [(62, (-20, 0, zn * 20)), (74, Z3), (109, Z3)]
        _wroc(k, "Reka" + s, "obrot", *r)
    gl = [(18, (22, 0, 0))]
    for i, f0 in enumerate(klask):
        gl += [(f0, (28, 0, 7 if i % 2 else -7)), (f0 + 3, (22, 0, 0))]
    gl += [(62, (22, 0, 0)), (74, (16, 0, 0)), (84, (-20, 0, 0)), (98, (-20, 0, 0)), (106, Z3)]
    _wroc(k, "Glowa", "obrot", *gl)
    _wroc(k, "Kolo", "przes", (18, (0, -0.06, 0)), *[(f0, (0, 0.07 if i % 2 else 0.05, 0)) for i, f0 in enumerate(klask)], (60, Z3), (74, (0, 0.1, 0)), (80, (0, -0.04, 0)), (86, Z3))
    _wroc(k, "Powieki", "przes", (82, Z3), (86, (0, 0, MRUG * sk)), (98, (0, 0, MRUG * sk)), (102, Z3))


def klipy_maly_narwal(p, sk):
    def banki(k, obroty=1):
        for i, kosc in enumerate(("Banka1", "Banka2")):
            k.cykl(kosc, "przes", (0.16, 0, 0), czestosc=obroty, faza=0.5 * i)
            k.cykl(kosc, "przes", (0, 0.13, 0.2), czestosc=obroty, faza=0.25 + 0.5 * i)

    def ogon(k, czest, amp, srodek=0.0):
        k.cykl("Ogon", "obrot", (amp, 0, 0), czestosc=czest, faza=-0.15, srodek=(srodek, 0, 0))
        k.cykl("Ogon2", "obrot", (amp * 1.6, 0, 0), czestosc=czest, faza=-0.32)

    k = p.klip("spoczynek", 96, petla=True)                 # unosi się na niewidzialnej fali, ogon faluje, róg rysuje kółka
    k.cykl("Tulow", "przes", (0, 0.12, 0), czestosc=1)
    k.cykl("Tulow", "obrot", (3, 0, 2), czestosc=1, faza=0.2)
    ogon(k, 2, 9)
    for s, zn in STRONY_:
        k.cykl("Reka" + s, "obrot", (0, 0, zn * 14), czestosc=2, faza=-0.1)
    _klucze(k, "Glowa", "obrot", [(0, Z3), (36, Z3), (46, (-6, 14, 8)), (58, (-6, 14, 8)), (68, Z3), (96, Z3)])
    banki(k)
    _mrugniecia(k, (20, 28, 74), sk)

    k = p.klip("chod", 24, petla=True)                      # płynie delfinem: grzbiet w górę i w dół, ogon bije z opóźnieniem
    k.cykl("Tulow", "obrot", (9, 0, 0), czestosc=1, srodek=(4, 0, 0))
    k.cykl("Tulow", "przes", (0, 0.13, 0), czestosc=1, faza=0.25)
    k.cykl("Glowa", "obrot", (-6, 0, 0), czestosc=1, faza=-0.05)
    ogon(k, 1, 17)
    for s, zn in STRONY_:
        k.cykl("Reka" + s, "obrot", (0, zn * -8, zn * 20), czestosc=1, faza=-0.2, srodek=(0, zn * 20, 0))
    banki(k)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, Z3), (f(0.2), (0, 0, zn * -18)), (f(0.4), (0, 0, zn * 44)), (f(0.62), (0, 0, zn * -10)), (f(0.8), (0, 0, zn * 8)), (f(1), Z3)])
        for kosc, d, a in (("Ogon", 0.0, 1.0), ("Ogon2", 0.05, 1.5)):
            _klucze(k, kosc, "obrot", [(0, Z3), (f(0.2 + d), (-18 * a, 0, 0)), (f(0.4 + d), (22 * a, 0, 0)), (f(0.62 + d), (-12 * a, 0, 0)), (f(0.82), (5 * a, 0, 0)), (f(1), Z3)])
    for nazwa, dl, wys, gleb in (("radosc", 36, 0.8, None), ("wyklucie", 30, 1.0, 1.2)):
        banki(_skok(p, nazwa, dl, "Tulow", wys, 0.14, dod, glebokosc=gleb))

    # popis „Bubble Breach”: nurkuje w dół (bańka wody zbiera się wokół niego), kuli się w środku — WYSKOK łukiem
    # (uderzenie 0,48: bańka pęka) — zawis z twarzą do gracza — salto w opadaniu — otrzepuje płetwy
    k = p.klip("popis", 116, petla=False)
    _wroc(k, "Tulow", "przes", (10, (0, 0.18, -0.1)), (22, (0, -0.42, 0)), (34, (0, -0.36, 0)), (48, (0, -0.46, 0)), (52, (0, -0.5, 0)), (57, (0, 0.95, 0.15)),
          (63, (0, 1.45, 0.25)), (70, (0, 1.5, 0.28)), (86, (0, 0.1, 0.1)), (91, (0, -0.12, 0)), (99, (0, 0.06, 0)), (107, Z3))
    pk = [(10, (-10, 0, 0)), (22, (16, 0, 0)), (32, (6, 0, 0))]
    pk += [(f0, (6, 0, 4 if i % 2 else -4)) for i, f0 in enumerate(range(35, 50, 3))]      # bańka drży coraz mocniej
    pk += [(52, (14, 0, 0)), (57, (-34, 0, 0)), (63, (-20, 0, 0)), (70, (-8, 0, 0)), (86, (352, 0, 0)), (91, (366, 0, 0)), (99, (358, 0, 0)), (107, (360, 0, 0)), (115, (360, 0, 0))]
    _wroc(k, "Tulow", "obrot", *pk)
    for s, zn in STRONY_:
        _wroc(k, "Reka" + s, "obrot", (10, (0, 0, zn * 24)), (24, (0, zn * -40, zn * -36)), (52, (0, zn * -46, zn * -40)), (57, (0, 0, zn * 62)), (70, (0, 0, zn * 52)),
              (80, (0, 0, zn * -10)), (91, (0, 0, zn * 26)), (96, (0, 0, zn * -14)), (101, (0, 0, zn * 20)), (107, Z3))
    for kosc, d, a in (("Ogon", 0, 1.0), ("Ogon2", 3, 1.3)):
        _wroc(k, kosc, "obrot", (10 + d, (-14 * a, 0, 0)), (24 + d, (34 * a, 0, 0)), (50, (38 * a, 0, 0)), (54 + d, (-32 * a, 0, 0)), (64 + d, (14 * a, 0, 0)), (74 + d, (-8 * a, 0, 0)),
              (88 + d, (22 * a, 0, 0)), (97 + d, (-10 * a, 0, 0)), (108, Z3))
    _wroc(k, "Glowa", "obrot", (24, (14, 0, 0)), (52, (18, 0, 0)), (57, (-8, 0, 0)), (64, (10, 0, 8)), (70, (10, 0, 8)), (80, Z3), (95, (0, 0, 9)), (100, (0, 0, -9)), (105, Z3))
    banki(k, 2)
    _mrugniecia(k, (40, 104), sk)


def klipy_mamucik(p, sk):
    def zorze(k, dl, obroty=1):
        for i, kosc in enumerate(("Zorza1", "Zorza2")):
            kier = 1 if i == 0 else -1
            _klucze(k, kosc, "obrot", [(0, Z3), (dl / 2.0, (0, 180 * kier * obroty, 0)), (dl, (0, 360 * kier * obroty, 0))], "liniowo")
            k.cykl(kosc, "przes", (0, 0.1, 0), czestosc=2, faza=0.5 * i)

    def traba(k, dl, lista, zgiecie=1.35):
        """Trąba: dwie kości, druga spóźniona o 3 klatki i mocniejsza (zgiecie); lista = (klatka, X, Y)."""
        for kosc, d, a in (("Traba", 0, 1.0), ("Traba2", 3, zgiecie)):
            _klucze(k, kosc, "obrot", [(0, Z3)] + [(min(dl - 1, f0 + d), (x * a, y, 0)) for f0, x, y in lista] + [(dl, Z3)])

    k = p.klip("spoczynek", 100, petla=True)                # kołysze się, uszy wachlują, trąbą bada lód i sięga do derki
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=2, srodek=(0, 0.02, 0))
    k.cykl("Glowa", "obrot", (2, 0, 2), czestosc=2, faza=-0.1)
    for s, zn in STRONY_:
        k.cykl("Ucho" + s, "obrot", (0, zn * 14, 0), czestosc=3, faza=-0.1)
    traba(k, 100, [(12, 6, 0), (24, -6, 10), (36, -10, 22), (48, -10, 22), (60, 4, -8), (72, -26, 0), (82, -26, 0), (92, 4, 0)])
    k.cykl("Ogon", "obrot", (0, 0, 14), czestosc=3)
    zorze(k, 100)
    _mrugniecia(k, (18, 56, 64), sk)

    k = p.klip("chod", 24, petla=True)                      # tupie jak duży mamut: ciężko i na boki, trąba się kiwa
    for s, _zn in STRONY_:
        k.cykl("LapaPrzod" + s, "obrot", (26, 0, 0), czestosc=1, faza=0.0 if s == "L" else 0.5)
        k.cykl("LapaTyl" + s, "obrot", (26, 0, 0), czestosc=1, faza=0.5 if s == "L" else 0.0)
    k.cykl("Tulow", "obrot", (0, 3, 5), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.09, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (4, 0, -5), czestosc=1, faza=-0.12)
    k.cykl("Traba", "obrot", (6, 14, 0), czestosc=1, faza=-0.2)
    k.cykl("Traba2", "obrot", (8, 18, 0), czestosc=1, faza=-0.35)
    k.cykl("Derka", "obrot", (0, 0, 2.5), czestosc=2, faza=-0.3)
    for s, zn in STRONY_:
        k.cykl("Ucho" + s, "obrot", (0, zn * 18, 0), czestosc=2, faza=-0.3)
    k.cykl("Ogon", "obrot", (0, 0, 18), czestosc=1, faza=-0.3)
    zorze(k, 24)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, Z3), (f(0.42), (-44, 0, zn * 8)), (f(0.6), (-8, 0, 0)), (f(0.7), Z3)])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, Z3), (f(0.42), (36, 0, zn * 8)), (f(0.6), (6, 0, 0)), (f(0.7), Z3)])
            _klucze(k, "Ucho" + s, "obrot", [(0, Z3), (f(0.42), (0, zn * 10, zn * 34)), (f(0.62), (0, 0, zn * -10)), (f(0.8), (0, zn * 14, 0)), (f(1), Z3)])
        traba(k, k.dlugosc, [(f(0.2), 10, 0), (f(0.42), -70, 0), (f(0.62), -40, 0), (f(0.76), 10, 0)])
        _glowa_skoku(k, f, "Glowa", 0.12)
    for nazwa, dl, wys, gleb in (("radosc", 38, 0.8, None), ("wyklucie", 32, 1.05, 1.3)):
        zorze(_skok(p, nazwa, dl, "Tulow", wys, 0.05, dod, glebokosc=gleb), dl)

    # popis „Aurora Call”: tupie lewą, prawą (lód iskrzy), zwija trąbę i nabiera powietrza (cisza) — staje na tylnych
    # nogach i TRĄBI (uderzenie 0,5: słup zorzy) — trzyma — opada, a trąba zostaje w górze dla brawa
    k = p.klip("popis", 124, petla=False)
    _wroc(k, "LapaPrzodL", "obrot", (6, (-46, 0, 0)), (11, (-50, 0, 0)), (15, Z3, "liniowo"), (46, Z3), (54, (6, 0, 0)), (62, (-52, 0, 10)), (70, (-34, 0, 10)), (78, (-52, 0, 10)),
          (90, (-40, 0, 6)), (97, Z3), (123, Z3))
    _wroc(k, "LapaPrzodP", "obrot", (18, Z3), (24, (-46, 0, 0)), (29, (-50, 0, 0)), (33, Z3, "liniowo"), (46, Z3), (54, (6, 0, 0)), (62, (-34, 0, -10)), (70, (-52, 0, -10)),
          (78, (-34, 0, -10)), (90, (-40, 0, -6)), (97, Z3), (123, Z3))
    st = 40                                                 # kąt stania na tylnych nogach
    for s, _zn in STRONY_:
        _wroc(k, "LapaTyl" + s, "obrot", (46, Z3), (54, (-5, 0, 0)), (62, (st, 0, 0)), (90, (st - 4, 0, 0)), (97, Z3), (123, Z3))
    _wroc(k, "Tulow", "obrot", (8, (0, 0, -5)), (15, (3, 0, 2)), (26, (0, 0, 5)), (33, (3, 0, -2)), (38, Z3), (54, (5, 0, 0)), (62, (-st, 0, 0)), (66, (-st + 4, 0, 0)), (90, (-st + 4, 0, 0)),
          (97, (3, 0, 0)), (103, Z3), (123, Z3))
    _wroc(k, "Tulow", "przes", (8, (0, 0.04, 0)), (15, (0, 0, 0)), (26, (0, 0.04, 0)), (33, Z3), (54, (0, 0, -0.05)), (62, (0, 0.92 * sk, -0.2)), (90, (0, 0.86 * sk, -0.2)), (97, Z3), (123, Z3))
    _wroc(k, "Glowa", "obrot", (15, (6, 0, 0)), (22, Z3), (33, (6, 0, 0)), (40, Z3), (54, (12, 0, 0)), (62, (26, 0, 0)), (90, (26, 0, 0)), (97, (4, 0, 0)), (106, (-8, 0, 8)), (114, (-8, 0, 8)))
    traba(k, 124, [(15, 8, 0), (33, 8, 0), (44, -20, 0), (54, 34, 0), (62, -122, 0), (70, -114, 5), (78, -124, -5), (90, -116, 0), (99, -104, 0), (112, -108, 0)],
          zgiecie=0.35)                                     # trąba prosto w górę między oczami: na szczycie widać twarz
    for s, zn in STRONY_:
        _wroc(k, "Ucho" + s, "obrot", (15, (0, zn * 10, 0)), (33, (0, zn * 10, 0)), (54, (0, zn * 26, 0)), (62, (0, zn * -20, zn * 40)), (72, (0, zn * -10, zn * 32)), (82, (0, zn * -20, zn * 40)),
              (97, (0, zn * 12, 0)), (106, Z3))
    _wroc(k, "Derka", "przes", (62, (0, 0.02, 0)), (97, (0, 0.06, 0)), (102, (0, -0.02, 0)), (108, Z3))
    _wroc(k, "Ogon", "obrot", (54, (20, 0, 0)), (62, (-30, 0, 0)), (90, (-30, 0, 0)), (99, (10, 0, 0)), (106, Z3))
    zorze(k, 124, 2)
    _mrugniecia(k, (52, 108), sk)


KLIPY = {"mszysta_myszka": klipy_mszysta_myszka, "pingwin_slizgacz": klipy_pingwin_slizgacz, "maly_mors": klipy_maly_mors,
         "maly_narwal": klipy_maly_narwal, "mamucik": klipy_mamucik}


def sprawdz():
    for pid, o in PETY.items():
        b = o["buduj"]()
        obce = {c["kosc"] for c in b.czesci} - {k[0] for k in o["kosci"]}
        swieci = sum(1 for c in b.czesci if c["m"] == "swiecacy")
        print("%-17s %-15s %3d części, %2d kości, świecących %d%s" % (pid, o["nazwa"], len(b.czesci), len(o["kosci"]), swieci,
                                                                     (" — NIEZNANE KOŚCI %s" % sorted(obce)) if obce else ""))


if __name__ == "__main__":
    sprawdz()
    if "--zapisz" in sys.argv:
        zapisz(PETY, "swiat/postacie/pety_lodowca_candy.py")
