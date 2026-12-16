# -*- coding: utf-8 -*-
"""PETY PUSTYNI W STYLU CANDY SKY — projekt (Paweł, 16.12.2026: „zdesignuj mi według opisu z innej sesji pety dla jaja
pustyni”). Bryły i kości pięciu petów Desert Egg z opisu w B&C/Gra/Pustynia — plan krainy (propozycja).md, §5:
Cactuskin (Common), Fennec Pup (Uncommon), Camel Calf (Rare), Sun Scarab (Epic), Little Sphinx (Legendary).
Metoda, układ (przód = +Z, lewa = +X, ziemia y = 0) i pomocnicze funkcje: pety_lasu_candy.py. Status: propozycja —
same modele do oceny, bez klipów; do gry (pety_proba) wejdą dopiero po akceptacji wyglądu i dopisaniu klipów.

    python -B swiat/postacie/pety_pustyni_candy.py --sprawdz     # liczby części i kości, bez zapisu
"""
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.pety_lasu_candy import BIEL, MRUG, STRONY, TUSZ, Bryly  # noqa: E402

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


# ==================================================================== 5. LITTLE SPHINX — sfinksik w nemesie (Legendary)
def sfinksik():
    b = Bryly()
    SA, SA_C, KREM, NIE, ZL, TUR = "F2C46B", "D9A24A", "FFF0CF", "2F5FD0", "FFD23D", "2FE0CE"
    el_t, el_g = ((0, 2.45, -1.15), (3.1, 2.8, 4.6)), ((0, 5.35, 0.8), (5.1, 4.2, 4.3))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], SA)
    b.n("Tulow", "Piers", el_t, 0, 2.35, (2.0, 2.0, 0.8), KREM, wysun=-0.1)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], SA)
    b.n("Glowa", "Maska", el_g, 0, 4.4, (2.7, 1.5, 1.0), KREM, wysun=-0.32)
    # oczy jak u reszty petów Candy Sky (tusz + turkusowy księżyc + błyski), bliżej środka twarzy
    b.oczy("Glowa", el_g, 1.12, 5.25, 1.2, 1.42, "33D0E6", SA)
    for zn, s in STRONY:
        b.k("Ucho" + s, "Ucho", (1.55, 1.95, 0.8), (zn * 1.75, 8.5, 0.3), SA, (0, 0, zn * -16))
        b.k("Ucho" + s, "Ucho srodek", (0.95, 1.3, 0.6), (zn * 1.72, 8.4, 0.55), ROZ, (0, 0, zn * -16))
        # boczne pasy nemesu
        b.k("Nemes", "Nemes bok", (1.3, 3.4, 1.15), (zn * 2.45, 4.35, 0.3), NIE, (0, 0, zn * 6))
        for yy in (3.5, 4.4, 5.3):
            b.k("Nemes", "Nemes pasek", (1.36, 0.36, 1.2), (zn * 2.45, yy, 0.3), ZL, (0, 0, zn * 6))
        b.k("Nemes", "Nemes koniec", (1.4, 0.55, 1.25), (zn * 2.42, 2.75, 0.3), ZL, m="polysk")
        for para, z in (("Przod", 0.5), ("Tyl", -2.75)):
            g = "Lapa" + para + s
            b.k(g, "Noga", (1.15, 2.1, 1.25), (zn * 0.95, 1.2, z), SA)
            b.k(g, "Lapa", (1.25, 0.78, 1.55), (zn * 0.98, 0.4, z + 0.2), KREM)
            b.walec(g, "Bransoleta", (1.32, 0.38, 1.42), (zn * 0.95, 1.35, z), ZL, m="polysk")
        # skrzydełka z piór (kość Skrzydla — trzepoczą w popisie)
        b.k("Skrzydla", "Skrzydlo nasada", (1.15, 1.15, 1.25), (zn * 1.4, 3.85, -1.35), ZL, m="polysk")
        bx, by, bz = zn * 1.55, 3.95, -1.5
        for i, (kol, dl, kat) in enumerate(((ZL, 4.0, 68), (ZL, 3.6, 50), (TUR, 3.1, 33), (TUR, 2.6, 17), (NIE, 2.1, 3))):
            a = math.radians(kat)
            dx, dy, dz = zn * math.sin(a), math.cos(a), -0.32
            b.k("Skrzydla", "Pioro", (0.95, dl, 0.32), (bx + dx * dl / 2, by + dy * dl / 2, bz + dz * dl / 2 - 0.12 * i), kol,
                (-12, zn * 14, zn * -kat), m="polysk" if kol == ZL else "zwykly")
            if i < 3:   # świecące końcówki najdłuższych piór
                b.k("Skrzydla", "Pioro koniec", (0.62, 0.62, 0.36), (bx + dx * dl * 0.93, by + dy * dl * 0.93, bz + dz * dl * 0.93 - 0.12 * i),
                    "7FF3FF", (-12, zn * 14, zn * -kat), m="swiecacy")
        # świecące kropki-hieroglify na bokach (do popisu „Riddle of the Sands”)
        for az, w, d in ((zn * 72, 12, 0.42), (zn * 98, 22, 0.32), (zn * 98, -4, 0.36), (zn * 124, 10, 0.3)):
            b.kier("Tulow", "Hieroglif", el_t, az, w, (d, d, 0.2), TUR, wysun=0.05, m="swiecacy")
    b.k("Glowa", "Nosek", (0.72, 0.48, 0.4), (0, 4.62, 3.15), "E26A86")
    b.buzia("Glowa", ((0, 4.15, 2.55), (2.6, 1.5, 1.5)), 4.05, 0.78, "6B3A2A", grub=0.15)
    b.rumience("Glowa", el_g, 1.95, 4.35, (0.7, 0.42, 0.2))
    # nemes: niebieski czepek w złote pasy, na czole klejnot
    el_n = ((0, 6.95, 0.5), (5.5, 2.7, 4.7))
    b.k("Nemes", "Nemes", el_n[1], el_n[0], NIE)
    for az in (-80, -52, -24, 24, 52, 80, 180, 140, -140):
        b.kier("Nemes", "Nemes pas", el_n, az, 32, (0.5, 1.8, 0.22), ZL)
    b.n("Nemes", "Opaska", el_n, 0, 6.2, (3.9, 0.5, 0.4), ZL, wysun=0.02)
    b.k("Nemes", "Klejnot oprawa", (1.05, 1.05, 0.4), (0, 6.75, 2.9), ZL, m="polysk")
    b.blok("Nemes", "Klejnot", (0.7, 0.7, 0.42), (0, 6.75, 3.03), TUR, (0, 0, 45), m="swiecacy")
    # złoty pierścień słońca za głową (kość Nemes) z promieniami — znak legendy; pusty w środku, żeby od tyłu widać było peta
    R, CY, CZ = 3.25, 6.55, -2.0
    for i in range(16):
        a = i * 22.5
        r = math.radians(a)
        b.k("Nemes", "Aureola", (0.55, 1.5, 0.45), (math.sin(r) * R, CY + math.cos(r) * R, CZ), "FFD84A", (0, 0, -(a + 90)), m="swiecacy")
    for i in range(12):
        a = i * 30 + 15
        r, dl = math.radians(a), (1.05 if i % 2 else 0.7)
        b.blok("Nemes", "Promien", (0.36, dl, 0.2), (math.sin(r) * (R + 0.4 + dl / 2), CY + math.cos(r) * (R + 0.4 + dl / 2), CZ), "FFC83D",
               (0, 0, -a), m="swiecacy")
    for zn, s in STRONY:   # złote kolczyki z turkusem na końcach pasów nemesu
        b.k("Nemes", "Kolczyk", (0.5, 0.5, 0.5), (zn * 2.45, 2.2, 0.55), TUR, m="swiecacy")
    # szeroki egipski kołnierz (trzy pierścienie) i świecące krople na przodzie
    for kol, sz, y in ((NIE, 3.9, 3.2), (ZL, 3.35, 3.34), (TUR, 2.75, 3.46)):
        b.walec("Tulow", "Kolnierz", (sz, 0.3, sz * 0.9), (0, y, -0.05), kol, (-16, 0, 0), m="polysk" if kol == ZL else "zwykly")
    for a in (-56, -28, 0, 28, 56):
        r = math.radians(a)
        b.blok("Tulow", "Kropla", (0.46, 0.46, 0.3), (math.sin(r) * 1.85, 2.72 + 0.25 * (1 - math.cos(r)), -0.05 + math.cos(r) * 1.72),
               TUR, (16, a, 45), m="swiecacy")
    # gładki ogon wygięty w górę, złoty pierścień i ciemniejszy pędzelek
    b.k("Ogon", "Ogon", (0.72, 0.72, 1.9), (0.15, 2.75, -3.85), SA, (-32, 0, 0))
    b.k("OgonKoniec", "Ogon gora", (0.66, 1.9, 0.66), (0.5, 4.0, -4.5), SA, (0, 0, -12))
    b.walec("OgonKoniec", "Ogon pierscien", (0.8, 0.3, 0.8), (0.55, 4.45, -4.5), ZL, (0, 0, -12), m="polysk")
    b.k("OgonKoniec", "Ogon czubek", (1.0, 1.15, 1.0), (0.72, 5.15, -4.5), SA_C)
    return b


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
    "sfinksik": {"nazwa": "Little Sphinx", "rzadkosc": "legendarny", "buduj": sfinksik, "wysokosc": 3.2, "glowa": "Nemes", "kosci": [
        ("Tulow", "Root", (0, 1.95, -1.15)), ("Glowa", "Tulow", (0, 3.7, 0.25)), ("Powieki", "Glowa", (0, 5.35, 0.8)),
        ("Nemes", "Glowa", (0, 6.9, 0.5)), ("UchoL", "Glowa", (1.6, 7.6, 0.3)), ("UchoP", "Glowa", (-1.6, 7.6, 0.3)),
        ("LapaPrzodL", "Tulow", (0.95, 2.05, 0.5)), ("LapaTylL", "Tulow", (0.95, 2.05, -2.75)),
        ("LapaPrzodP", "Tulow", (-0.95, 2.05, 0.5)), ("LapaTylP", "Tulow", (-0.95, 2.05, -2.75)),
        ("Ogon", "Tulow", (0, 2.55, -3.25)), ("OgonKoniec", "Ogon", (0.4, 3.2, -4.45)),
        ("Skrzydla", "Tulow", (0, 3.75, -1.3))]},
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
