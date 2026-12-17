# -*- coding: utf-8 -*-
"""PETY PUSTYNI W STYLU CANDY SKY — projekt (Paweł, 16.12.2026: „zdesignuj mi według opisu z innej sesji pety dla jaja
pustyni”). Bryły i kości pięciu petów Desert Egg z opisu w B&C/Gra/Pustynia — plan krainy (propozycja).md, §5:
Cactuskin (Common), Fennec Pup (Uncommon), Camel Calf (Rare), Sun Scarab (Epic), Little Sphinx (Legendary).
Metoda, układ (przód = +Z, lewa = +X, ziemia y = 0) i pomocnicze funkcje: pety_lasu_candy.py. Status: propozycja —
modele do oceny; klipy ma na razie sfinksik (wariant C wybrany przez Pawła 16.12: leży, do chodu wstaje). Do gry
(pety_proba) wejdą po akceptacji wyglądu (pytanie 242) i dopisaniu klipów pozostałych czterech.

    python -B swiat/postacie/pety_pustyni_candy.py               # liczby części i kości, bez zapisu
    python -B swiat/postacie/pety_pustyni_candy.py --zapisz      # dane przebudowy petów z gotowymi klipami (przebudowa_dane/)
"""
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.pety_bagna_candy import _glowa_skoku  # noqa: E402
from swiat.postacie.pety_lasu_candy import (BIEL, MRUG, STRONY, STRONY_, TUSZ, Bryly, _klucze, _mrugniecia,  # noqa: E402
                                            _skok, zapisz)

ROZ = "FF9DB0"                 # róż wnętrza uszu


# ==================================================================== 1. CACTUSKIN — kaktusik w doniczce (Common)
def kaktusik():
    b = Bryly()
    ZI, ZI_J, TER, TER_J = "45B347", "7AD86A", "E2743C", "F59A5E"
    # doniczka z rantem, wzorkiem i ziemią
    b.walec("Tulow", "Doniczka", (3.5, 2.3, 3.5), (0, 1.35, 0), TER)
    b.walec("Tulow", "Doniczka rant", (4.1, 0.75, 4.1), (0, 2.65, 0), TER_J)
    b.walec("Tulow", "Ziemia", (3.7, 0.3, 3.7), (0, 2.95, 0), "6B4226")
    el_d = ((0, 1.35, 0), (3.55, 2.3, 3.55))
    for az in range(-150, 181, 30):
        b.kier("Tulow", "Wzorek", el_d, az, 0, (0.42, 0.42, 0.22), "FFE3C2" if az % 60 else "FFF7E6", obrot=45, ksztalt="blok")
    # kaktus z twarzą
    el_k = ((0, 4.75, 0.05), (4.1, 4.4, 3.8))
    b.k("Glowa", "Kaktus", el_k[1], el_k[0], ZI)
    for az in (68, 112, 156, -156, -112, -68):
        b.kier("Glowa", "Zeberko", el_k, az, 2, (0.55, 3.1, 0.75), ZI_J, wysun=-0.3)
    for az, w in ((62, 34), (100, -18), (128, 40), (152, 6), (-62, 34), (-100, -18), (-128, 40), (-152, 6), (180, 30), (0, 62),
                  (40, 58), (-40, 58), (90, 20), (-90, 20)):
        b.kier("Glowa", "Kolec", el_k, az, w, (0.2, 0.2, 0.55), "FFF4D6", wysun=0.12)
    b.oczy("Glowa", el_k, 0.95, 4.95, 1.05, 1.3, "2E8C3A", ZI)
    b.buzia("Glowa", el_k, 4.0, 0.8, "1E4A22")
    b.rumience("Glowa", el_k, 1.5, 4.15)
    # różowy kwiat na czubku
    b.kwiat("Kwiat", "Kwiat", (0.25, 6.95, 0.35), -62, 8, 1.05, "FF5C9E", "FFD23D", ile=6)
    b.k("Kwiat", "Paczek", (0.55, 0.7, 0.55), (-0.9, 6.75, -0.4), "FF8CC4")
    # rączki-ramiona kaktusa
    for zn, s in STRONY:
        b.k("Reka" + s, "Ramie", (1.4, 0.95, 0.95), (zn * 2.25, 4.1, 0.25), ZI)
        b.k("Reka" + s, "Ramie gora", (0.95, 1.65, 0.95), (zn * 2.75, 4.75, 0.25), ZI)
        b.k("Reka" + s, "Kolec", (0.18, 0.18, 0.45), (zn * 3.2, 4.9, 0.3), "FFF4D6", (0, zn * 90, 0))
        b.k("Noga" + s, "Stopka", (1.3, 0.75, 1.75), (zn * 0.95, 0.34, 0.35), "B8552A")
    return b


# ==================================================================== 2. FENNEC PUP — fenek z uszami-radarami (Uncommon)
def fenek():
    b = Bryly()
    SA, SA_C, KREM, CIEM, TUR = "F5C27A", "E2A25A", "FFF1D8", "6B4430", "21B9C9"
    el_t, el_g = ((0, 2.35, -1.0), (3.0, 2.7, 4.2)), ((0, 5.0, 0.85), (4.7, 3.9, 4.0))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], SA)
    b.n("Tulow", "Piers", el_t, 0, 2.2, (1.9, 1.9, 0.8), KREM, wysun=-0.12)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], SA)
    b.n("Glowa", "Maska", el_g, 0, 4.25, (2.9, 1.75, 1.0), KREM, wysun=-0.3)
    b.oczy("Glowa", el_g, 1.05, 5.15, 1.08, 1.32, "8A5A34", SA)
    b.k("Glowa", "Pyszczek", (1.9, 1.25, 1.6), (0, 4.45, 2.55), KREM)
    b.k("Glowa", "Nosek", (0.7, 0.48, 0.45), (0, 4.78, 3.3), "3A2418")
    b.buzia("Glowa", ((0, 4.45, 2.55), (1.9, 1.25, 1.6)), 4.12, 0.62, "5A3020", grub=0.14)
    b.rumience("Glowa", el_g, 1.75, 4.45, (0.65, 0.4, 0.2))
    for zn, s in STRONY:
        # ogromne uszy (kość Ucho — kręcą się jak radary)
        b.k("Ucho" + s, "Ucho", (2.9, 3.7, 0.8), (zn * 2.45, 7.55, 0.45), SA, (0, 0, zn * -36))
        b.k("Ucho" + s, "Ucho srodek", (2.0, 2.8, 0.6), (zn * 2.45, 7.5, 0.78), ROZ, (0, 0, zn * -36))
        b.k("Ucho" + s, "Ucho kepka", (1.2, 1.1, 0.5), (zn * 1.9, 6.55, 0.98), KREM, (0, 0, zn * -36))
        for para, z in (("Przod", 0.45), ("Tyl", -2.4)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (1.0, 2.0, 1.1), (zn * 0.85, 1.1, z), SA)
            b.k(g, "Lapa", (1.12, 0.72, 1.45), (zn * 0.88, 0.36, z + 0.2), KREM)
    # chusta z dzwoneczkiem
    b.k("Tulow", "Chusta", (2.7, 0.9, 2.5), (0, 3.35, 0.35), TUR)
    b.k("Tulow", "Chusta rog", (1.2, 1.0, 0.6), (0, 2.85, 1.55), TUR, (0, 0, 45))
    b.k("Tulow", "Dzwonek", (0.62, 0.62, 0.62), (0, 2.35, 1.75), "FFD23D", m="polysk")
    # puszysty ogon z ciemnym końcem
    b.k("Ogon", "Ogon", (1.5, 1.6, 2.7), (0, 2.95, -3.65), SA, (-38, 0, 0))
    b.k("Ogon", "Ogon koniec", (1.25, 1.3, 1.3), (0, 3.85, -4.6), CIEM)
    return b


# ==================================================================== 3. CAMEL CALF — wielbłądek z garbem-lodem (Rare)
def wielbladek():
    b = Bryly()
    KA, KA_C, KREM, KOP = "E7A463", "CC8644", "FFE9C8", "8A5A3A"
    LOD, LOD_C = "FFB0CB", "FF86AB"
    el_t, el_g = ((0, 3.0, -0.9), (3.2, 2.9, 5.0)), ((0, 6.65, 1.75), (3.6, 3.1, 3.3))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], KA)
    b.n("Tulow", "Brzuch", el_t, 0, 2.2, (2.0, 1.6, 1.4), KREM, wysun=-0.3, z=1.0)
    # garb = gałka lodów truskawkowych z polewą, posypką i wisienką (kość Garb)
    b.k("Garb", "Wafelek", (3.0, 0.8, 3.0), (0, 4.2, -1.2), "F2C277")
    el_l = ((0, 4.95, -1.2), (2.8, 2.3, 2.8))
    b.k("Garb", "Lod", el_l[1], el_l[0], LOD)
    for az in (0, 60, 120, 180, 240, 300):
        b.kier("Garb", "Lod falbanka", el_l, az, -30, (1.1, 0.7, 0.8), LOD_C)
    for i, (az, w) in enumerate(((20, 40), (75, 30), (130, 45), (185, 35), (240, 42), (300, 32), (340, 55), (100, 62), (210, 64))):
        b.kier("Garb", "Posypka", el_l, az, w, (0.5, 0.17, 0.17), ("FFE15A", "6FD3FF", "8CEB6B", "FFFFFF", "C78CFF")[i % 5],
               obrot=37 * i, wysun=0.04, ksztalt="blok")
    b.k("Garb", "Wisienka", (0.72, 0.72, 0.72), (0, 6.35, -1.1), "E8233F", m="polysk")
    b.walec("Garb", "Ogonek wisienki", (0.12, 0.6, 0.12), (0.12, 6.9, -1.15), "3E8C2A", (0, 0, -18))
    # szyja i głowa
    b.k("Szyja", "Szyja", (1.45, 2.8, 1.45), (0, 4.65, 1.15), KA, (18, 0, 0))
    b.k("Glowa", "Glowa", el_g[1], el_g[0], KA)
    b.k("Glowa", "Pyszczek", (2.5, 1.7, 2.0), (0, 5.95, 3.05), KREM)
    for zn, s in STRONY:
        b.k("Glowa", "Chrapka", (0.3, 0.2, 0.2), (zn * 0.45, 6.35, 4.02), KOP)
        b.k("Glowa", "Uszko", (0.95, 0.55, 0.65), (zn * 1.7, 7.6, 1.45), KA, (0, 0, zn * -30))
        b.n("Glowa", "Rzesa", el_g, zn * 1.55, 7.45, (0.6, 0.18, 0.2), TUSZ, obrot=zn * 30, wysun=0.04)
    b.oczy("Glowa", el_g, 0.88, 7.0, 0.92, 1.12, "8A5A34", KA)
    b.k("Glowa", "Usmiech", (1.05, 0.18, 0.2), (0, 5.45, 3.92), "6B3A2A")
    for x, y, z in ((0, 8.25, 1.7), (0.45, 8.1, 1.95), (-0.45, 8.1, 1.95)):
        b.k("Glowa", "Czupryna", (0.75, 0.75, 0.75), (x, y, z), "F7D8A0")
    b.rumience("Glowa", el_g, 1.3, 6.35, (0.6, 0.38, 0.2))
    # kwiatek w pyszczku (kość Kwiatek — pluje nim w psocie)
    b.walec("Kwiatek", "Lodyzka", (0.14, 1.2, 0.14), (0.6, 5.6, 4.0), "3E9C34", (0, 0, 70))
    b.kwiat("Kwiatek", "Kwiatek", (1.2, 5.75, 4.15), -10, 30, 0.62, "FFE04A", "FF7A3A")
    # nogi z kopytkami i ogonek
    for zn, s in STRONY:
        for para, z in (("Przod", 0.75), ("Tyl", -2.55)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (0.95, 2.7, 1.0), (zn * 0.95, 1.45, z), KA)
            b.k(g, "Kolano", (1.0, 0.75, 1.05), (zn * 0.95, 1.55, z + 0.05), KA_C)
            b.k(g, "Kopytko", (1.08, 0.55, 1.25), (zn * 0.95, 0.28, z + 0.1), KOP)
    b.k("Ogon", "Ogonek", (0.5, 1.5, 0.5), (0, 2.85, -3.55), KA, (-28, 0, 0))
    b.k("Ogon", "Ogonek kitka", (0.75, 0.8, 0.75), (0, 2.15, -3.9), KOP)
    return b


# ==================================================================== 4. SUN SCARAB — skarabeusz ze słońcem (Epic)
def skarabeusz():
    b = Bryly()
    NIE, NIE_J, ZL, GRA, GLO = "2A9FE0", "6FD2FF", "FFC23D", "2C2A5A", "4B4BB0"
    # tułów: złoty spód (widać go jako obwódkę) i dwie błyszczące pokrywy skrzydeł (kości PokrywaL/P — rozchylają się)
    b.k("Tulow", "Spod", (4.6, 2.6, 5.0), (0, 2.75, -0.75), ZL, m="polysk")
    for zn, s in STRONY:
        el_p = ((zn * 1.1, 3.35, -0.8), (2.4, 3.1, 4.9))
        b.k("Pokrywa" + s, "Pokrywa", el_p[1], el_p[0], NIE, m="polysk")
        b.kier("Pokrywa" + s, "Pokrywa blysk", el_p, zn * 40, 48, (0.9, 1.6, 0.2), NIE_J, obrot=zn * 30)
        for az, w in ((zn * 60, 20), (zn * 100, 32), (zn * 140, 14)):
            b.kier("Pokrywa" + s, "Kropka", el_p, az, w, (0.55, 0.55, 0.2), ZL)
    b.k("Tulow", "Szew", (0.3, 0.6, 4.4), (0, 4.75, -0.85), ZL, (-10, 0, 0))
    # głowa z twarzą
    el_g = ((0, 3.15, 1.85), (3.5, 2.9, 2.6))
    b.k("Glowa", "Glowa", el_g[1], el_g[0], GLO)
    b.oczy("Glowa", el_g, 0.82, 3.25, 0.92, 1.1, ZL, GLO)
    b.buzia("Glowa", el_g, 2.45, 0.6, "FFE6A0", grub=0.16)
    b.rumience("Glowa", el_g, 1.3, 2.55, (0.55, 0.34, 0.18))
    b.k("Glowa", "Rozek", (0.55, 1.2, 0.55), (0, 4.45, 2.35), ZL, (32, 0, 0), m="polysk")
    b.blok("Glowa", "Klejnot", (0.62, 0.62, 0.32), (0, 4.0, 2.95), "36E6FF", (0, 0, 45), m="swiecacy")
    for zn, s in STRONY:
        b.walec("Czulki", "Czulek", (0.16, 1.5, 0.16), (zn * 0.75, 5.0, 1.9), GRA, (-18, 0, zn * -24))
        b.k("Czulki", "Czulek kulka", (0.48, 0.48, 0.48), (zn * 1.1, 5.7, 2.15), ZL, m="swiecacy")
        # trzy nóżki na stronę (kość Nogi*)
        for i, z in enumerate((1.1, -0.6, -2.2)):
            b.walec("Nogi" + s, "Nozka", (0.5, 1.35, 0.5), (zn * 1.9, 1.0, z), GRA, (0, 0, zn * 22))
            b.k("Nogi" + s, "Stopka", (0.72, 0.42, 0.85), (zn * 2.3, 0.24, z + 0.12), GRA)
    # małe słońce toczone przed sobą (kość Slonce) — z buzią
    el_s = ((0, 1.25, 4.6), (2.4, 2.4, 2.4))
    b.k("Slonce", "Slonce", el_s[1], el_s[0], "FFB21E", m="swiecacy")
    b.n("Slonce", "Slonce srodek", el_s, 0, 1.4, (1.6, 1.5, 0.6), "FFE36A", wysun=-0.05, m="swiecacy")
    for zn, s in STRONY:
        b.n("Slonce", "Slonce oko", el_s, zn * 0.38, 1.45, (0.22, 0.32, 0.2), "8A3A10", wysun=0.12)
    b.n("Slonce", "Slonce usmiech", el_s, 0, 1.0, (0.55, 0.14, 0.18), "8A3A10", wysun=0.12)
    for i in range(10):
        a = math.radians(i * 36)
        b.k("Slonce", "Promyk", (0.5, 0.5, 0.5), (math.sin(a) * 1.55, 1.25 + math.cos(a) * 1.55, 4.6), "FFD23D", m="swiecacy")
    return b


# ==================================================================== 5. LITTLE SPHINX — sfinksik (Legendary), wariant C „Classic”
SF = {"SA": "F2C46B", "SA_C": "D9A24A", "KREM": "FFF0CF", "NIE": "2F5FD0", "ZL": "FFD23D", "TUR": "2FE0CE"}


def _sf_glowa(b, hy, hz):
    """Głowa kotka z buzią, nemes jako egipska chusta (kaptur nad czołem + opadające pasy po bokach), uszy, klejnot."""
    SA, KREM, NIE, ZL, TUR = SF["SA"], SF["KREM"], SF["NIE"], SF["ZL"], SF["TUR"]
    el_g = ((0, hy, hz), (5.1, 4.2, 4.3))
    b.k("Glowa", "Glowa", el_g[1], el_g[0], SA)
    b.n("Glowa", "Maska", el_g, 0, hy - 0.95, (2.7, 1.5, 1.0), KREM, wysun=-0.32)
    b.oczy("Glowa", el_g, 1.12, hy - 0.1, 1.2, 1.42, "33D0E6", SA)
    b.k("Glowa", "Nosek", (0.72, 0.48, 0.4), (0, hy - 0.73, hz + 2.35), "E26A86")
    b.buzia("Glowa", ((0, hy - 1.2, hz + 1.75), (2.6, 1.5, 1.5)), hy - 1.3, 0.78, "6B3A2A", grub=0.15)
    b.rumience("Glowa", el_g, 1.95, hy - 1.0, (0.7, 0.42, 0.2))
    # kaptur nemesu: kopia głowy podniesiona — przecina czoło ponad oczami
    el_n = ((0, hy + 1.45, hz - 0.2), (5.45, 3.5, 4.5))
    b.k("Nemes", "Nemes", el_n[1], el_n[0], NIE)
    for az in (-118, -86, -54, -22, 22, 54, 86, 118, 150, -150, 180):
        b.kier("Nemes", "Nemes pas", el_n, az, 18, (0.48, 2.1, 0.22), ZL)
    b.n("Nemes", "Opaska", el_n, 0, hy + 0.62, (4.4, 0.62, 0.45), ZL, wysun=0.04, m="polysk")
    b.n("Nemes", "Klejnot oprawa", el_n, 0, hy + 0.85, (1.15, 1.15, 0.45), ZL, wysun=0.2, m="polysk")
    b.n("Nemes", "Klejnot", el_n, 0, hy + 0.85, (0.72, 0.72, 0.42), TUR, wysun=0.42, m="swiecacy", ksztalt="blok", obrot=45)
    for zn, s in STRONY:
        # opadające pasy chusty — rozszerzają się w dół (trapez nemesu)
        b.k("Nemes", "Nemes bok", (1.2, 4.0, 1.75), (zn * 2.6, hy - 1.15, hz - 0.35), NIE, (0, 0, zn * 9))
        for dy in (-0.15, -1.05, -1.95):
            b.k("Nemes", "Nemes pasek", (1.26, 0.38, 1.8), (zn * (2.6 - dy * 0.15), hy - 1.15 + dy + 0.6, hz - 0.35), ZL, (0, 0, zn * 9))
        b.k("Nemes", "Nemes koniec", (1.45, 0.55, 1.85), (zn * 2.92, hy - 3.15, hz - 0.35), ZL, m="polysk")
        b.k("Nemes", "Kolczyk", (0.5, 0.5, 0.5), (zn * 2.95, hy - 3.6, hz - 0.1), TUR, m="swiecacy")
        b.k("Nemes", "Ucho", (1.75, 2.3, 0.85), (zn * 2.0, hy + 2.75, hz - 0.2), SA, (0, 0, zn * -20))
        b.k("Nemes", "Ucho srodek", (1.05, 1.55, 0.6), (zn * 1.97, hy + 2.65, hz + 0.08), ROZ, (0, 0, zn * -20))
    return el_g


def _sf_aureola(b, cy, cz, R=3.4):
    for i in range(16):
        a = i * 22.5
        r = math.radians(a)
        b.k("Nemes", "Aureola", (0.55, 1.55, 0.45), (math.sin(r) * R, cy + math.cos(r) * R, cz), "FFD84A", (0, 0, -(a + 90)), m="swiecacy")
    for i in range(12):
        a = i * 30 + 15
        r, dl = math.radians(a), (1.05 if i % 2 else 0.7)
        b.blok("Nemes", "Promien", (0.36, dl, 0.2), (math.sin(r) * (R + 0.4 + dl / 2), cy + math.cos(r) * (R + 0.4 + dl / 2), cz), "FFC83D",
               (0, 0, -a), m="swiecacy")


def _sf_skrzydla(b, by, bz, x0=1.55, wstecz=0.32, pochyl=-12):
    ZL, TUR, NIE = SF["ZL"], SF["TUR"], SF["NIE"]
    for zn, s in STRONY:
        bx = zn * x0
        b.k("Skrzydla", "Skrzydlo nasada", (1.15, 1.15, 1.25), (bx - zn * 0.15, by - 0.1, bz + 0.15), ZL, m="polysk")
        for i, (kol, dl, kat) in enumerate(((ZL, 4.0, 68), (ZL, 3.6, 50), (TUR, 3.1, 33), (TUR, 2.6, 17), (NIE, 2.1, 3))):
            a = math.radians(kat)
            dx, dy, dz = zn * math.sin(a), math.cos(a), -wstecz
            b.k("Skrzydla", "Pioro", (0.95, dl, 0.32), (bx + dx * dl / 2, by + dy * dl / 2, bz + dz * dl / 2 - 0.12 * i), kol,
                (pochyl, zn * 14, zn * -kat), m="polysk" if kol == ZL else "zwykly")
            if i < 3:
                b.k("Skrzydla", "Pioro koniec", (0.62, 0.62, 0.36), (bx + dx * dl * 0.93, by + dy * dl * 0.93, bz + dz * dl * 0.93 - 0.12 * i),
                    "7FF3FF", (pochyl, zn * 14, zn * -kat), m="swiecacy")


def _sf_kolnierz(b, y, z, nachyl=-16, sz=3.9):
    NIE, ZL, TUR = SF["NIE"], SF["ZL"], SF["TUR"]
    for kol, k, dy in ((NIE, 1.0, 0.0), (ZL, 0.86, 0.14), (TUR, 0.7, 0.27)):
        b.walec("Tulow", "Kolnierz", (sz * k, 0.3, sz * k * 0.9), (0, y + dy, z), kol, (nachyl, 0, 0), m="polysk" if kol == ZL else "zwykly")
    for a in (-56, -28, 0, 28, 56):
        r = math.radians(a)
        b.blok("Tulow", "Kropla", (0.46, 0.46, 0.3), (math.sin(r) * sz * 0.47, y - 0.48 + 0.25 * (1 - math.cos(r)), z + math.cos(r) * sz * 0.44),
               TUR, (-nachyl, a, 45), m="swiecacy")


def _sf_hieroglify(b, el):
    for zn, s in STRONY:
        for az, w, d in ((zn * 72, 12, 0.42), (zn * 98, 22, 0.32), (zn * 98, -4, 0.36), (zn * 124, 10, 0.3)):
            b.kier("Tulow", "Hieroglif", el, az, w, (d, d, 0.2), SF["TUR"], wysun=0.05, m="swiecacy")


def sfinksik():
    """Wariant C „Classic” (Paweł 16.12: „C, tylko żeby miał animację chodu, a nie siedział cały czas”): w spoczynku leży
    jak Wielki Sfinks — przednie łapy wyciągnięte, pierś i głowa wysoko. Do chodu wstaje: przednie łapy obracają się
    w barku o 90° w dół, podudzia tylnych łap (kości StopaTyl) prostują się pod udami, tułów idzie w górę o WSTAN."""
    b = Bryly()
    SA, KREM, ZL = SF["SA"], SF["KREM"], SF["ZL"]
    el_t = ((0, 1.75, -1.7), (3.3, 2.6, 5.6))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], SA)
    b.k("Tulow", "Piers", (2.7, 3.1, 2.3), (0, 2.75, 0.45), KREM, (-15, 0, 0))
    for zn, s in STRONY:
        # przednia łapa leży wzdłuż ziemi od barku (0.95, 0.75, 0.3) do przodu
        b.k("LapaPrzod" + s, "Noga", (1.3, 1.2, 2.45), (zn * 0.95, 0.62, 1.5), SA)
        b.k("LapaPrzod" + s, "Lapa", (1.42, 1.0, 1.3), (zn * 0.95, 0.5, 2.85), KREM)
        b.walec("LapaPrzod" + s, "Bransoleta", (1.45, 0.4, 1.4), (zn * 0.95, 0.65, 1.95), ZL, (90, 0, 0), m="polysk")
        # tylna: udo przy tułowiu, podudzie z łapką podwinięte do przodu wzdłuż ziemi (staw skokowy z tyłu)
        b.k("LapaTyl" + s, "Udo", (1.75, 1.75, 2.7), (zn * 1.3, 1.05, -2.75), SA)
        b.k("StopaTyl" + s, "Golen", (1.0, 0.9, 2.2), (zn * 1.5, 0.45, -2.6), SA)
        b.k("StopaTyl" + s, "Lapa tyl", (1.25, 0.85, 1.3), (zn * 1.55, 0.43, -1.45), KREM)
    _sf_hieroglify(b, el_t)
    _sf_kolnierz(b, 4.2, 0.85, -30, 3.6)
    _sf_glowa(b, 6.35, 1.3)
    _sf_aureola(b, 7.4, -1.35)
    _sf_skrzydla(b, 3.1, -1.6, x0=1.35, wstecz=0.75, pochyl=-30)
    b.k("Ogon", "Ogon", (0.72, 0.7, 2.0), (0.55, 0.5, -4.75), SA, (0, 30, 0))
    b.k("OgonKoniec", "Ogon", (0.72, 0.7, 2.0), (1.55, 0.5, -5.55), SA, (0, 60, 0))
    b.walec("OgonKoniec", "Ogon pierscien", (0.82, 0.3, 0.82), (2.05, 0.5, -5.8), ZL, (90, 60, 0), m="polysk")
    b.k("OgonKoniec", "Ogon czubek", (1.0, 0.95, 1.05), (2.55, 0.55, -5.95), KREM)
    return b


WSTAN = 2.45      # o ile tułów idzie w górę, gdy sfinksik wstaje do chodu (jednostki robocze; łapy po obrocie o 90° sięgają ziemi)


def klipy_sfinksik(p, sk):
    H = WSTAN * sk
    # spoczynek: leży jak posąg — oddech, powolne rozglądanie, drgający czubek ogona, mrugnięcia, łapka przebiera
    k = p.klip("spoczynek", 96, petla=True)
    k.cykl("Tulow", "przes", (0, 0.025, 0), czestosc=3)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (16, (0, 0, 0)), (26, (-4, 22, 4)), (44, (-4, 22, 4)), (54, (-2, -18, -3)), (72, (-2, -18, -3)),
                                  (82, (0, 0, 0)), (96, (0, 0, 0))])
    k.cykl("Skrzydla", "obrot", (3, 0, 0), czestosc=3, faza=-0.1)
    k.cykl("Ogon", "obrot", (0, 8, 0), czestosc=2)
    _klucze(k, "OgonKoniec", "obrot", [(0, (0, 0, 0)), (30, (0, 0, 0)), (34, (0, 0, 28)), (38, (0, 0, -10)), (42, (0, 0, 18)), (48, (0, 0, 0)), (96, (0, 0, 0))])
    _klucze(k, "LapaPrzodL", "obrot", [(0, (0, 0, 0)), (60, (0, 0, 0)), (64, (-16, 0, 0)), (68, (0, 0, 0)), (72, (-12, 0, 0)), (76, (0, 0, 0)), (96, (0, 0, 0))])
    _mrugniecia(k, (12, 50, 88), sk)

    # chód: stoi na czterech łapach (przednie w barku, tylne w stawie skokowym o 90°), krok naprzemienny po przekątnej
    k = p.klip("chod", 24, petla=True)
    k.cykl("Tulow", "przes", (0, 0.06, 0), czestosc=2, srodek=(0, H + 0.02, 0), faza=0.1)
    k.cykl("Tulow", "obrot", (0, 0, 3), czestosc=1)
    for s, zn in STRONY_:
        f = 0.0 if s == "L" else 0.5
        k.cykl("LapaPrzod" + s, "obrot", (28, 0, 0), czestosc=1, faza=f, srodek=(90, 0, 0))
        k.cykl("LapaPrzod" + s, "przes", (0, 0.05, 0), czestosc=1, faza=f + 0.25)
        k.cykl("StopaTyl" + s, "obrot", (26, 0, 0), czestosc=1, faza=f + 0.5, srodek=(90, 0, 0))
        k.cykl("LapaTyl" + s, "obrot", (10, 0, 0), czestosc=1, faza=f + 0.5, srodek=(-6, 0, 0))
    k.cykl("Glowa", "przes", (0, 0.03, 0), czestosc=2, srodek=(0, -0.95 * sk, 0.45 * sk), faza=-0.1)
    k.cykl("Glowa", "obrot", (3, 4, 0), czestosc=1, faza=0.2, srodek=(6, 0, 0))
    k.cykl("Skrzydla", "obrot", (7, 0, 0), czestosc=2, faza=0.2, srodek=(-8, 0, 0))
    k.cykl("Ogon", "obrot", (6, 12, 0), czestosc=1, faza=-0.2, srodek=(42, -10, 0))
    k.cykl("OgonKoniec", "obrot", (0, 0, 16), czestosc=1, faza=-0.4, srodek=(18, 0, 0))

    def dod(k, f):
        # w locie wstaje i macha skrzydłami; ląduje na leżąco
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.25), (40, 0, 0)), (f(0.45), (70, 0, zn * -10)), (f(0.6), (20, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "StopaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.25), (50, 0, 0)), (f(0.45), (80, 0, 0)), (f(0.6), (20, 0, 0)), (f(0.7), (0, 0, 0))])
        _klucze(k, "Skrzydla", "obrot", [(0, (0, 0, 0)), (f(0.3), (-24, 0, 0)), (f(0.4), (16, 0, 0)), (f(0.5), (-24, 0, 0)), (f(0.6), (10, 0, 0)), (f(0.75), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.3), (40, 0, 0)), (f(0.62), (30, 20, 0)), (f(0.8), (0, -10, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (f(0.2), (10, 0, 0)), (f(0.45), (-12, 0, 0)), (f(0.7), (6, 0, 0)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 36, "Tulow", 1.0, 0.1, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.1, dod, glebokosc=1.05)

    # popis „Riddle of the Sands”: nieruchomieje jak posąg, unosi głowę i skrzydła (tu wirują kropki-hieroglify i
    # rozbłyskują oczy — efekt), zagadka… i „mew”: przechyla głowę, podskakuje przednimi łapkami, macha ogonem
    k = p.klip("popis", 100, petla=False)
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (8, (0, -0.06, 0)), (14, (0, 0.02, 0)), (20, (0, 0, 0)), (44, (0, 0, 0)), (52, (0, 0.18, 0)), (66, (0, 0.2, 0)),
                                  (72, (0, 0, 0)), (78, (0, 0.12, 0)), (84, (0, 0, 0)), (100, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (10, (6, 0, 0)), (20, (0, 0, 0)), (44, (0, 0, 0)), (54, (-18, 0, 0)), (66, (-20, 0, 0)), (72, (4, 0, 16)),
                                  (78, (4, 0, 16)), (84, (0, 0, -8)), (92, (0, 0, 0)), (100, (0, 0, 0))])
    _klucze(k, "Skrzydla", "obrot", [(0, (0, 0, 0)), (20, (6, 0, 0)), (44, (6, 0, 0)), (54, (-34, 0, 0)), (58, (-28, 0, 0)), (62, (-36, 0, 0)), (66, (-30, 0, 0)),
                                     (74, (0, 0, 0)), (100, (0, 0, 0))])
    _klucze(k, "Skrzydla", "przes", [(0, (0, 0, 0)), (44, (0, 0, 0)), (54, (0, 0.12, 0)), (66, (0, 0.12, 0)), (74, (0, 0, 0)), (100, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (72, (0, 0, 0)), (75, (-34 if s == "L" else -14, 0, 0)), (78, (0, 0, 0)), (81, (-30 if s == "P" else -12, 0, 0)),
                                              (84, (0, 0, 0)), (100, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (44, (0, 0, 0)), (56, (30, 0, 0)), (66, (34, 0, 0)), (72, (16, 24, 0)), (78, (16, -24, 0)), (84, (8, 18, 0)), (92, (0, 0, 0)),
                                 (100, (0, 0, 0))])
    _klucze(k, "OgonKoniec", "obrot", [(0, (0, 0, 0)), (72, (0, 0, 0)), (75, (0, 0, 30)), (78, (0, 0, -30)), (81, (0, 0, 24)), (86, (0, 0, 0)), (100, (0, 0, 0))])
    _mrugniecia(k, (30, 90), sk)


def klipy_kaktusik(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # kaktus na słońcu: kołysze się, kwiat doganiając, ramiona luźno
    k.cykl("Tulow", "obrot", (0, 0, 3), czestosc=3)
    k.cykl("Tulow", "przes", (0, 0.025, 0), czestosc=6, srodek=(0, 0.025, 0))
    k.cykl("Glowa", "obrot", (2, 0, 4), czestosc=3, faza=-0.1)
    k.cykl("Kwiat", "obrot", (4, 0, 9), czestosc=3, faza=-0.2)
    k.cykl("RekaL", "obrot", (0, 0, 6), czestosc=3, faza=-0.1)
    k.cykl("RekaP", "obrot", (0, 0, -6), czestosc=3, faza=-0.1)
    _mrugniecia(k, (26, 66), sk)

    k = p.klip("chod", 20, petla=True)                                  # drobne kroczki doniczką, ramiona i kwiat bujają się
    k.cykl("NogaL", "obrot", (34, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (34, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (24, 0, 6), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (24, 0, -6), czestosc=1)
    k.cykl("Tulow", "obrot", (0, 4, 8), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.08, 0), czestosc=2, srodek=(0, 0.07, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (3, 0, 5), czestosc=1, faza=-0.15)
    k.cykl("Kwiat", "obrot", (6, 0, 12), czestosc=1, faza=-0.3, srodek=(-4, 0, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (10, 0, 0)), (f(0.42), (-60, 0, zn * 38)), (f(0.62), (-40, 0, zn * 24)), (f(0.76), (4, 0, 0)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (zn * 18, 0, zn * 12)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Kwiat", "obrot", [(0, (0, 0, 0)), (f(0.2), (12, 0, 0)), (f(0.42), (-16, 0, 0)), (f(0.6), (14, 0, 8)), (f(0.76), (-8, 0, -6)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.12)
    _skok(p, "radosc", 36, "Tulow", 0.8, 0.07, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.05, 0.07, dod, glebokosc=0.95)

    # psota: powąchał własny kwiatek — „apsik!”: głowa w tył, kichnięcie, kwiat podskakuje, ramiona w bok
    k = p.klip("psota", 72, petla=False)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (10, (10, 0, 0)), (24, (-16, 0, 0)), (30, (-20, 0, 0)), (34, (18, 0, 0)), (40, (14, 0, 0)), (52, (0, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (24, (-6, 0, 0)), (30, (-8, 0, 0)), (34, (8, 0, 0)), (44, (3, 0, 0)), (56, (0, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Kwiat", "przes", [(0, (0, 0, 0)), (30, (0, 0, 0)), (34, (0, 0.34, 0.1)), (38, (0, 0.04, 0)), (42, (0, 0.14, 0)), (48, (0, 0, 0)), (72, (0, 0, 0))])
    _klucze(k, "Kwiat", "obrot", [(0, (0, 0, 0)), (10, (-8, 0, 0)), (30, (-14, 0, 0)), (34, (24, 0, 10)), (40, (-10, 0, -8)), (48, (4, 0, 0)), (72, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (10, (-40, 0, zn * 10)), (24, (-40, 0, zn * 10)), (34, (10, 0, zn * 44)), (44, (6, 0, zn * 30)), (56, (0, 0, 0)), (72, (0, 0, 0))])
    _mrugniecia(k, (36,), sk)


def klipy_fenek(p, sk):
    k = p.klip("spoczynek", 96, petla=True)                             # nasłuchuje: uszy-radary kręcą się niezależnie, głowa się rozgląda
    k.cykl("Tulow", "przes", (0, 0.016, 0), czestosc=3)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (0, 0, 0)), (24, (-3, 20, 6)), (44, (-3, 20, 6)), (54, (2, -16, -5)), (74, (2, -16, -5)), (84, (0, 0, 0)), (96, (0, 0, 0))])
    for s, zn in STRONY_:
        a = 20 if s == "L" else 56
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (a - 4, (0, 0, 0)), (a, (10, 0, zn * 18)), (a + 4, (-6, 0, zn * -10)), (a + 9, (8, 0, zn * 12)), (a + 15, (0, 0, 0)), (96, (0, 0, 0))])
    k.cykl("Ogon", "obrot", (4, 14, 4), czestosc=2)
    _mrugniecia(k, (36, 78), sk)

    k = p.klip("chod", 20, petla=True)                                  # lekki truchtek: uszy podskakują, ogon wymachuje
    for s, _zn in STRONY_:
        for para, faza in (("Przod", 0.0), ("Tyl", 0.5)):
            k.cykl("Lapa%s%s" % (para, s), "obrot", (36, 0, 0), czestosc=1, faza=faza + (0.0 if s == "L" else 0.5))
        k.cykl("Ucho" + s, "obrot", (12, 0, 0), czestosc=2, faza=-0.3, srodek=(-8, 0, 0))
    k.cykl("Tulow", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.06, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (2, 3, 3), czestosc=1)
    k.cykl("Glowa", "obrot", (-3, -3, -3), czestosc=1, faza=-0.05, srodek=(2, 0, 0))
    k.cykl("Ogon", "obrot", (6, 20, 0), czestosc=1, faza=-0.25, srodek=(-8, 0, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (8, 0, 0)), (f(0.42), (-62, 0, zn * 8)), (f(0.6), (-12, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-8, 0, 0)), (f(0.42), (48, 0, zn * 8)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-16, 0, 0)), (f(0.42), (-26, 0, zn * 10)), (f(0.62), (22, 0, 0)), (f(0.78), (-12, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.42), (26, 0, 0)), (f(0.62), (-18, 0, 0)), (f(0.82), (8, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.14)
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.06, dod, glebokosc=1.1)

    # psota: kopie dołek w piasku — zad w górze, łapy na przemian, piach leci, wynurza się z dumną miną
    k = p.klip("psota", 84, petla=False)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (10, (16, 0, 0)), (60, (16, 0, 0)), (68, (-6, 0, 0)), (76, (2, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (10, (0, -0.1, 0.06)), (60, (0, -0.1, 0.06)), (68, (0, 0.05, 0)), (76, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (10, (14, 0, 0)), (60, (14, 0, 0)), (68, (-14, 0, 0)), (76, (-6, 10, 4)), (84, (0, 0, 0))])
    for s, zn in STRONY_:
        faza = 0 if s == "L" else 3
        pk = [(0, (0, 0, 0)), (10, (0, 0, 0))]
        for i in range(8):
            pk += [(14 + faza + i * 6, (-70, 0, 0)), (17 + faza + i * 6, (-10, 0, 0))]
        pk += [(64, (0, 0, 0)), (84, (0, 0, 0))]
        _klucze(k, "LapaPrzod" + s, "obrot", pk, "liniowo")
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (10, (-26, 0, zn * -16)), (60, (-26, 0, zn * -16)), (70, (14, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (10, (24, 0, 0)), (22, (24, 18, 0)), (28, (24, -18, 0)), (34, (24, 18, 0)), (40, (24, -18, 0)), (46, (24, 18, 0)), (52, (24, -18, 0)), (60, (24, 0, 0)), (70, (-8, 0, 0)), (84, (0, 0, 0))])
    _mrugniecia(k, (72,), sk)


def klipy_wielbladek(p, sk):
    k = p.klip("spoczynek", 96, petla=True)                             # przeżuwa: szyja i głowa kołyszą się, lody na garbie drżą, kwiatek w pyszczku
    k.cykl("Tulow", "przes", (0, 0.02, 0), czestosc=3)
    k.cykl("Szyja", "obrot", (3, 0, 0), czestosc=3, faza=-0.1)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (12, (0, 0, 0)), (24, (-5, 18, 5)), (46, (-5, 18, 5)), (58, (0, -14, -4)), (76, (0, -14, -4)), (88, (0, 0, 0)), (96, (0, 0, 0))])
    k.cykl("Garb", "obrot", (2, 0, 3), czestosc=3, faza=-0.2)
    k.cykl("Kwiatek", "obrot", (4, 0, 8), czestosc=6, faza=-0.1)
    k.cykl("Ogon", "obrot", (0, 0, 10), czestosc=3, faza=-0.1)
    _mrugniecia(k, (20, 62), sk)

    k = p.klip("chod", 26, petla=True)                                  # dostojny, kołyszący krok: szyja jak wahadło, garb na falach
    for s, _zn in STRONY_:
        for para, faza in (("Przod", 0.0), ("Tyl", 0.5)):
            k.cykl("Lapa%s%s" % (para, s), "obrot", (28, 0, 0), czestosc=1, faza=faza + (0.0 if s == "L" else 0.5))
    k.cykl("Tulow", "przes", (0, 0.06, 0), czestosc=2, srodek=(0, 0.05, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (0, 2, 5), czestosc=1)
    k.cykl("Szyja", "obrot", (6, 0, 0), czestosc=2, faza=-0.3, srodek=(0, 0, 0))
    k.cykl("Glowa", "obrot", (-5, 0, 0), czestosc=2, faza=-0.45)
    k.cykl("Garb", "obrot", (5, 0, 6), czestosc=1, faza=-0.3)
    k.cykl("Kwiatek", "obrot", (6, 0, 10), czestosc=2, faza=-0.5)
    k.cykl("Ogon", "obrot", (0, 0, 16), czestosc=2, faza=-0.2)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (8, 0, 0)), (f(0.42), (-58, 0, zn * 6)), (f(0.6), (-10, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-8, 0, 0)), (f(0.42), (44, 0, zn * 6)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
        _klucze(k, "Szyja", "obrot", [(0, (0, 0, 0)), (f(0.2), (14, 0, 0)), (f(0.42), (-22, 0, 0)), (f(0.62), (10, 0, 0)), (f(0.78), (-6, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Garb", "obrot", [(0, (0, 0, 0)), (f(0.2), (-6, 0, 0)), (f(0.42), (14, 0, 6)), (f(0.62), (-10, 0, -6)), (f(0.8), (4, 0, 2)), (f(1), (0, 0, 0))])
        _klucze(k, "Kwiatek", "obrot", [(0, (0, 0, 0)), (f(0.42), (-30, 0, 0)), (f(0.62), (20, 0, 10)), (f(0.82), (-8, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.42), (-30, 0, 0)), (f(0.62), (18, 0, 12)), (f(0.82), (-6, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.14)
    _skok(p, "radosc", 38, "Tulow", 0.85, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.06, dod, glebokosc=1.1)

    # psota: pluje kwiatkiem — szyja w tył (nabiera), wystrzał w przód, lody na garbie chlupią, dumne parsknięcie
    k = p.klip("psota", 80, petla=False)
    _klucze(k, "Szyja", "obrot", [(0, (0, 0, 0)), (14, (-18, 0, 0)), (30, (-24, 0, 0)), (36, (16, 0, 0)), (42, (12, 0, 0)), (54, (-4, 0, 0)), (66, (0, 0, 0)), (80, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (-14, 0, 0)), (30, (-18, 0, 0)), (36, (12, 0, 0)), (44, (6, 0, 0)), (56, (-6, 14, 0)), (70, (0, 0, 0)), (80, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (30, (-5, 0, 0)), (36, (4, 0, 0)), (48, (0, 0, 0)), (80, (0, 0, 0))])
    _klucze(k, "Garb", "obrot", [(0, (0, 0, 0)), (30, (-8, 0, 0)), (36, (14, 0, 6)), (42, (-10, 0, -6)), (48, (8, 0, 4)), (56, (-4, 0, -2)), (64, (0, 0, 0)), (80, (0, 0, 0))])
    _klucze(k, "Kwiatek", "przes", [(0, (0, 0, 0)), (30, (0, 0.02, -0.06)), (34, (0, 0.14, 0.5)), (40, (0, 0.5, 1.4)), (46, (0, 0.2, 2.0)), (47, (0, 0, 0), "liniowo"), (80, (0, 0, 0))])
    _klucze(k, "Kwiatek", "obrot", [(0, (0, 0, 0)), (34, (0, 0, 0)), (46, (0, 0, 540)), (47, (0, 0, 0), "liniowo"), (80, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (36, (0, 0, 0)), (42, (-34, 0, 14)), (52, (14, 0, -14)), (62, (-8, 0, 6)), (72, (0, 0, 0)), (80, (0, 0, 0))])
    _mrugniecia(k, (50, 64), sk)


def klipy_skarabeusz(p, sk):
    k = p.klip("spoczynek", 90, petla=True)                             # trzyma swoje słońce: kręci je powoli, czułki strzygą, pokrywy drgają
    k.cykl("Tulow", "przes", (0, 0.016, 0), czestosc=3)
    k.cykl("Glowa", "obrot", (3, 8, 0), czestosc=1, faza=0.2)
    _klucze(k, "Slonce", "obrot", [(0, (0, 0, 0)), (90, (360, 0, 0))], "liniowo")
    k.cykl("Slonce", "przes", (0, 0.03, 0), czestosc=3, faza=-0.1)
    k.cykl("Czulki", "obrot", (6, 0, 8), czestosc=3, faza=-0.15)
    for s, zn in STRONY_:
        k.cykl("Pokrywa" + s, "obrot", (0, 0, zn * 3), czestosc=3, faza=-0.1)
    _mrugniecia(k, (28, 70), sk)

    k = p.klip("chod", 22, petla=True)                                  # pcha słońce przed sobą: słońce się toczy (pełny obrót), nóżki drepczą
    _klucze(k, "Slonce", "obrot", [(0, (0, 0, 0)), (22, (360, 0, 0))], "liniowo")
    k.cykl("NogiL", "obrot", (30, 0, 0), czestosc=2)
    k.cykl("NogiP", "obrot", (30, 0, 0), czestosc=2, faza=0.5)
    k.cykl("Tulow", "przes", (0, 0.05, 0), czestosc=2, srodek=(0, 0.04, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (4, 0, 4), czestosc=1, srodek=(6, 0, 0))
    k.cykl("Glowa", "obrot", (-4, 0, 0), czestosc=2, faza=-0.2, srodek=(4, 0, 0))
    k.cykl("Czulki", "obrot", (8, 0, 6), czestosc=2, faza=-0.3)
    for s, zn in STRONY_:
        k.cykl("Pokrywa" + s, "obrot", (0, 0, zn * 4), czestosc=2, faza=-0.35)

    def dod(k, f):
        # w locie rozchyla pokrywy i wypuszcza słońce w górę; łapie je przy lądowaniu
        for s, zn in STRONY_:
            _klucze(k, "Pokrywa" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (0, 0, zn * 4)), (f(0.42), (-10, 0, zn * 38)), (f(0.6), (-4, 0, zn * 30)), (f(0.76), (0, 0, zn * -4)), (f(1), (0, 0, 0))])
            _klucze(k, "Nogi" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (-30, 0, zn * 20)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Slonce", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.02, 0)), (f(0.42), (0, 0.26, 0.1)), (f(0.55), (0, 0.4, 0.1)), (f(0.66), (0, 0, 0), "liniowo"), (f(0.74), (0, -0.04, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Czulki", "obrot", [(0, (0, 0, 0)), (f(0.2), (14, 0, 0)), (f(0.42), (-24, 0, 10)), (f(0.62), (14, 0, -8)), (f(0.8), (-4, 0, 0)), (f(1), (0, 0, 0))])
        _glowa_skoku(k, f, "Glowa", 0.1)
    _skok(p, "radosc", 36, "Tulow", 0.8, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.05, 0.06, dod, glebokosc=0.95)

    # POPIS epicki „Sun Roll” (84 kl.): przypada i zbiera siłę (0–30, słońce drży) → rozchyla pokrywy i wyrzuca słońce nad głowę
    # (kl. 42 = uderzenie 0.5, zawis do 54, słońce wiruje) → łapie je, pokrywy się zamykają, czułki kręcą się z dumy
    k = p.klip("popis", 84, petla=False)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (14, (10, 0, 0)), (30, (12, 0, 0), "liniowo"), (38, (-22, 0, 0)), (46, (-24, 0, 0)), (56, (-18, 0, 0)), (64, (6, 0, 0)), (70, (-2, 0, 0)), (78, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (14, (0, -0.05, 0)), (30, (0, -0.07, 0), "liniowo"), (38, (0, 0.1, -0.06)), (50, (0, 0.1, -0.06)), (62, (0, -0.04, 0)), (70, (0, 0.02, 0)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (12, 0, 0)), (30, (14, 0, 0), "liniowo"), (38, (-24, 0, 0)), (54, (-26, 0, 0)), (64, (-6, 0, 0)), (72, (4, 10, 0)), (78, (0, -8, 0)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (14, (0, -0.06, 0)), (30, (0, -0.08, 0), "liniowo"), (38, (0, 0.06, 0.06)), (60, (0, 0.04, 0.04)), (68, (0, -0.06, 0)), (76, (0, 0.02, 0)), (84, (0, 0, 0))])
    _klucze(k, "Czulki", "obrot", [(0, (0, 0, 0)), (14, (24, 0, 0)), (30, (26, 0, 0), "liniowo"), (38, (-30, 0, 12)), (50, (-26, 0, -12)), (60, (-10, 0, 8)), (70, (10, 0, 0)), (74, (-8, 0, 14)), (78, (6, 0, -14)), (84, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Pokrywa" + s, "obrot", [(0, (0, 0, 0)), (14, (0, 0, zn * 2)), (22, (0, 0, zn * 6)), (26, (0, 0, zn * 2)), (30, (0, 0, zn * 6)), (36, (-6, 0, zn * 4)), (40, (-14, 0, zn * 52)),
                                            (54, (-12, 0, zn * 48)), (64, (0, 0, zn * 10)), (70, (0, 0, zn * -4)), (76, (0, 0, 0)), (84, (0, 0, 0))])
        _klucze(k, "Nogi" + s, "obrot", [(0, (0, 0, 0)), (14, (-12, 0, 0)), (30, (-14, 0, 0), "liniowo"), (38, (26, 0, zn * 10)), (54, (22, 0, zn * 8)), (64, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Slonce", "przes", [(0, (0, 0, 0)), (14, (0, -0.02, 0.03)), (18, (0.03, -0.02, 0.03)), (22, (-0.03, -0.02, 0.03)), (26, (0.03, -0.02, 0.03)), (30, (0, -0.02, 0.03), "liniowo"),
                                   (36, (0, 0.2, 0.05)), (42, (0, 0.78, -0.1)), (52, (0, 0.84, -0.1)), (60, (0, 0.34, 0.0)), (64, (0, 0, 0), "liniowo"), (68, (0, -0.05, 0)), (72, (0, 0.02, 0)), (76, (0, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Slonce", "obrot", [(0, (0, 0, 0)), (30, (0, 0, 0), "liniowo"), (42, (0, 180, 0)), (64, (0, 720, 0), "liniowo"), (84, (0, 720, 0))])
    _mrugniecia(k, (8, 74), sk)


KLIPY = {"kaktusik": klipy_kaktusik, "fenek": klipy_fenek, "wielbladek": klipy_wielbladek, "skarabeusz": klipy_skarabeusz,
         "sfinksik": klipy_sfinksik}


# ==================================================================== kości (nazwa, rodzic, staw w jednostkach roboczych)
PETY = {
    "kaktusik": {"nazwa": "Cactuskin", "rzadkosc": "pospolity", "buduj": kaktusik, "wysokosc": 2.4, "glowa": "Kwiat", "kosci": [
        ("Tulow", "Root", (0, 0.8, 0)), ("Glowa", "Tulow", (0, 2.9, 0)), ("Powieki", "Glowa", (0, 4.95, 0.05)),
        ("Kwiat", "Glowa", (0, 6.75, 0.2)),
        ("RekaL", "Glowa", (1.85, 4.1, 0.25)), ("NogaL", "Tulow", (0.95, 0.75, 0.2)),
        ("RekaP", "Glowa", (-1.85, 4.1, 0.25)), ("NogaP", "Tulow", (-0.95, 0.75, 0.2))]},
    "fenek": {"nazwa": "Fennec Pup", "rzadkosc": "zwykly", "buduj": fenek, "wysokosc": 2.5, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.9, -1.0)), ("Glowa", "Tulow", (0, 3.5, 0.4)), ("Powieki", "Glowa", (0, 5.15, 0.85)),
        ("UchoL", "Glowa", (1.7, 6.2, 0.6)), ("UchoP", "Glowa", (-1.7, 6.2, 0.6)),
        ("LapaPrzodL", "Tulow", (0.85, 2.0, 0.45)), ("LapaTylL", "Tulow", (0.85, 2.0, -2.4)),
        ("LapaPrzodP", "Tulow", (-0.85, 2.0, 0.45)), ("LapaTylP", "Tulow", (-0.85, 2.0, -2.4)),
        ("Ogon", "Tulow", (0, 2.6, -3.0))]},
    "wielbladek": {"nazwa": "Camel Calf", "rzadkosc": "rzadki", "buduj": wielbladek, "wysokosc": 2.65, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 2.4, -0.9)), ("Szyja", "Tulow", (0, 3.8, 0.8)), ("Glowa", "Szyja", (0, 5.6, 1.7)),
        ("Powieki", "Glowa", (0, 7.0, 1.75)), ("Kwiatek", "Glowa", (0.4, 5.7, 3.7)), ("Garb", "Tulow", (0, 4.1, -1.2)),
        ("LapaPrzodL", "Tulow", (0.95, 2.6, 0.75)), ("LapaTylL", "Tulow", (0.95, 2.6, -2.55)),
        ("LapaPrzodP", "Tulow", (-0.95, 2.6, 0.75)), ("LapaTylP", "Tulow", (-0.95, 2.6, -2.55)),
        ("Ogon", "Tulow", (0, 3.3, -3.3))]},
    "skarabeusz": {"nazwa": "Sun Scarab", "rzadkosc": "epicki", "buduj": skarabeusz, "wysokosc": 2.3, "glowa": "Czulki", "kosci": [
        ("Tulow", "Root", (0, 1.6, -0.6)), ("Glowa", "Tulow", (0, 2.8, 1.4)), ("Powieki", "Glowa", (0, 3.25, 1.85)),
        ("Czulki", "Glowa", (0, 4.3, 2.0)), ("PokrywaL", "Tulow", (0.5, 4.6, 1.0)), ("PokrywaP", "Tulow", (-0.5, 4.6, 1.0)),
        ("NogiL", "Tulow", (1.7, 1.6, -0.5)), ("NogiP", "Tulow", (-1.7, 1.6, -0.5)), ("Slonce", "Tulow", (0, 1.25, 4.6))]},
    "sfinksik": {"nazwa": "Little Sphinx", "rzadkosc": "legendarny", "buduj": sfinksik, "wysokosc": 3.0, "glowa": "Nemes", "kosci": [
        ("Tulow", "Root", (0, 1.6, -1.2)), ("Glowa", "Tulow", (0, 4.6, 1.2)), ("Powieki", "Glowa", (0, 6.25, 1.3)),
        ("Nemes", "Glowa", (0, 7.8, 1.1)), ("Skrzydla", "Tulow", (0, 3.1, -1.5)),
        ("LapaPrzodL", "Tulow", (0.95, 0.75, 0.3)), ("LapaTylL", "Tulow", (1.3, 1.5, -2.6)), ("StopaTylL", "LapaTylL", (1.5, 0.45, -3.7)),
        ("LapaPrzodP", "Tulow", (-0.95, 0.75, 0.3)), ("LapaTylP", "Tulow", (-1.3, 1.5, -2.6)), ("StopaTylP", "LapaTylP", (-1.5, 0.45, -3.7)),
        ("Ogon", "Tulow", (0.2, 0.55, -4.0)), ("OgonKoniec", "Ogon", (1.1, 0.5, -5.2))]},
}


def sprawdz():
    for pid, o in PETY.items():
        b = o["buduj"]()
        obce = {c["kosc"] for c in b.czesci} - {k[0] for k in o["kosci"]}
        swieci = sum(1 for c in b.czesci if c["m"] == "swiecacy")
        print("%-11s %-14s %3d części, %2d kości, świecących %d%s" % (pid, o["nazwa"], len(b.czesci), len(o["kosci"]), swieci,
                                                                   (" — NIEZNANE KOŚCI %s" % sorted(obce)) if obce else ""))


if __name__ == "__main__":
    sprawdz()
    if "--zapisz" in sys.argv:
        zapisz(PETY, "swiat/postacie/pety_pustyni_candy.py")
