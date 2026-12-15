# -*- coding: utf-8 -*-
"""PETY LASU W STYLU CANDY SKY (Paweł, 15.12.2026: „ogarnijmy pety lasu w naszym nowym stylu candy sky, dodając
animacje / efekty”) — jedno źródło brył, kości i klipów pięciu petów leśnego jajka.

    python -B swiat/postacie/pety_lasu_candy.py          # zapis przebudowa_dane/<id>.json (pięć petów)
    python -B swiat/pety_proba/dane_petow.py             # rigi i dane petów
    python -B swiat/pety_proba/podglad_candy.py          # pokaz w Studio (Workspace/PetyLasuCandyPodglad)
    python -B swiat/pety_proba/zbuduj.py --skrypty       # do gry (Studio w trybie Edit)

Wzór wyglądu: ikony 2D petów (assets/processed/PetyIkony2D) — te same, które gracz widzi na karcie jajka, w Indexie
i w oknie petów. Punkt wyjścia: modele próbne z 14.12 (tools/studio/pety_lasu_proba.luau). Zasady stylu i ruchu:
skill .claude/skills/animacje-i-efekty/SKILL.md. Układ: przód +Z, lewa strona peta +X, y = 0 na ziemi, jednostka
robocza (model skaluje się do `wysokosc`).

Kości nowe względem starych modeli: Powieki (schowane w głowie, wysuwają się przy mrugnięciu), Glowa żołędzia,
Peleryna, Kolo i Flaga ślimaka, Kapelusz > Czubek > Latarenka sowy, Korona jelonka. Stare nazwy kości zostają
(efekty, sprężyny w RigPetow i film jajka szukają ich po nazwie). Powrót do modeli z 29.11: git checkout plików
przebudowa_dane/<id>.json sprzed tej zmiany nie wystarczy (inne kości) — cofnąć cały commit.
"""
import json
import math
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz  # noqa: E402

TU = os.path.dirname(os.path.abspath(__file__))
DANE = os.path.join(TU, "przebudowa_dane")
TUSZ = "1E1830"
BIEL = "FFFFFF"
RUMIENIEC = "FF8FA0"
STRONY = ((1, "L"), (-1, "P"))


def _xyz(rx, ry, rz):
    """Obrót jak CFrame.Angles(rx, ry, rz) = Rx · Ry · Rz → kąty (YXZ) zapisywane w danych."""
    m = mnoz(mnoz(macierz_obrotu(rx, 0, 0), macierz_obrotu(0, ry, 0)), macierz_obrotu(0, 0, rz))
    return katy_z_macierzy(m)


class Bryly:
    """Lista części peta: k(...) = bryła w podanym miejscu, n(...) = „naklejka” na elipsoidzie (oś Z wzdłuż
    normalnej), kier(...) = naklejka w kierunku (azymut 0 = przód, 90 = lewy bok; wzniesienie)."""

    def __init__(self):
        self.czesci = []

    def _dodaj(self, kosc, nazwa, ksztalt, s, p, c, r, m):
        self.czesci.append({"c": c, "k": ksztalt, "kosc": kosc, "m": m, "n": nazwa, "p": [round(v, 3) for v in p],
                            "r": [round(v, 3) for v in r], "s": [round(v, 3) for v in s]})

    def k(self, kosc, nazwa, s, p, c, rot=(0, 0, 0), m="zwykly", ksztalt="kula"):
        self._dodaj(kosc, nazwa, ksztalt, s, p, c, _xyz(*rot), m)

    def walec(self, kosc, nazwa, s, p, c, rot=(0, 0, 0), m="zwykly"):
        self._dodaj(kosc, nazwa, "walec", s, p, c, _xyz(*rot), m)

    def blok(self, kosc, nazwa, s, p, c, rot=(0, 0, 0), m="zwykly"):
        self._dodaj(kosc, nazwa, "blok", s, p, c, _xyz(*rot), m)

    @staticmethod
    def _normalna(el, pt):
        (cx, cy, cz), (sx, sy, sz) = el
        n = ((pt[0] - cx) / (sx / 2) ** 2, (pt[1] - cy) / (sy / 2) ** 2, (pt[2] - cz) / (sz / 2) ** 2)
        d = math.sqrt(sum(v * v for v in n)) or 1.0
        return tuple(v / d for v in n)

    def _na(self, kosc, nazwa, el, pt, s, c, obrot, wysun, m, ksztalt):
        n = self._normalna(el, pt)
        r = (-math.degrees(math.asin(max(-1.0, min(1.0, n[1])))), math.degrees(math.atan2(n[0], n[2])), obrot)
        self._dodaj(kosc, nazwa, ksztalt, s, tuple(pt[i] + n[i] * wysun for i in range(3)), c, r, m)

    def n(self, kosc, nazwa, el, x, y, s, c, obrot=0.0, wysun=0.0, m="zwykly", ksztalt="kula", z=1.0):
        (cx, cy, cz), (sx, sy, sz) = el
        u = ((x - cx) / (sx / 2)) ** 2 + ((y - cy) / (sy / 2)) ** 2
        pt = (x, y, cz + z * sz / 2 * math.sqrt(max(0.0, 1.0 - u)))
        self._na(kosc, nazwa, el, pt, s, c, obrot, wysun, m, ksztalt)

    def kier(self, kosc, nazwa, el, az, wzn, s, c, obrot=0.0, wysun=0.0, m="zwykly", ksztalt="kula"):
        (cx, cy, cz), (sx, sy, sz) = el
        a, w = math.radians(az), math.radians(wzn)
        pt = (cx + sx / 2 * math.cos(w) * math.sin(a), cy + sy / 2 * math.sin(w), cz + sz / 2 * math.cos(w) * math.cos(a))
        self._na(kosc, nazwa, el, pt, s, c, obrot, wysun, m, ksztalt)

    # ---------------------------------------------------------------- twarz
    def oczy(self, kosc, el, x, y, sz, wys, kolor_dolu, powieka, obwodka=None):
        """Duże, ciemne, błyszczące oczy z ikon: plama tuszu, kolorowy „księżyc” u dołu, duży i mały błysk;
        powieki (kość Powieki) leżą w spoczynku w głębi głowy — mrugnięcie wysuwa je przed oko."""
        for zn, s in STRONY:
            if obwodka:
                self.n(kosc, "Oko obwodka " + s, el, zn * x, y, (sz * 1.22, wys * 1.2, 0.5), obwodka, wysun=-0.08)
            self.n(kosc, "Oko " + s, el, zn * x, y, (sz, wys, 0.6), TUSZ, wysun=0.0)
            self.n(kosc, "Teczowka " + s, el, zn * x, y - wys * 0.24, (sz * 0.66, wys * 0.36, 0.3), kolor_dolu, wysun=0.2)
            self.n(kosc, "Blysk " + s, el, zn * x - sz * 0.16, y + wys * 0.2, (sz * 0.4, wys * 0.36, 0.3), BIEL, wysun=0.24)
            self.n(kosc, "Blysk maly " + s, el, zn * x + sz * 0.2, y - wys * 0.14, (sz * 0.17, wys * 0.15, 0.2), BIEL, wysun=0.32)
            # powieka: miejsce ZAMKNIĘTEGO oka cofnięte o MRUG prosto w tył (kość Powieki jedzie tylko wzdłuż Z)
            self.n("Powieki", "Powieka " + s, el, zn * x, y, (sz * 1.16, wys * 1.12, 0.62), powieka, wysun=0.24)
            self.n("Powieki", "Powieka kreska " + s, el, zn * x, y - wys * 0.2, (sz * 0.84, 0.17, 0.2), TUSZ, wysun=0.5)
            for c in self.czesci[-2:]:
                c["p"][2] = round(c["p"][2] - MRUG, 3)

    def buzia(self, kosc, el, y, szer, kolor=TUSZ, x=0.0, grub=0.2):
        """Uśmiech „ω” z ikon: dwa łuki (trzy kreski), bez wystającej kluchy."""
        for zn in (1, -1):
            self.n(kosc, "Buzia", el, x + zn * szer * 0.26, y, (szer * 0.5, grub, 0.16), kolor, obrot=zn * 14, wysun=0.03)
            self.n(kosc, "Buzia kacik", el, x + zn * szer * 0.55, y + szer * 0.12, (szer * 0.3, grub, 0.16), kolor,
                   obrot=zn * 48, wysun=0.03)

    def rumience(self, kosc, el, x, y, s=(0.75, 0.46, 0.2)):
        for zn, _s in STRONY:
            self.n(kosc, "Rumieniec", el, zn * x, y, s, RUMIENIEC, wysun=0.0)

    def lisc(self, kosc, nazwa, p, rot, dl, szer, kolor, zylka, grub=0.34):
        """Liść: spłaszczona elipsoida z jaśniejszą żyłką; p = NASADA liścia, liść rośnie wzdłuż +Y obrotu."""
        m = macierz_obrotu(*_xyz(*rot))
        sr = tuple(p[i] + m[i][1] * dl * 0.46 for i in range(3))
        self.k(kosc, nazwa, (szer, dl, grub), sr, kolor, rot)
        self.k(kosc, nazwa + " zylka", (szer * 0.16, dl * 0.8, grub * 1.16), sr, zylka, rot)

    def platek(self, kosc, nazwa, p, az, t, dl, szer, grub, kolor, m="zwykly", zylka=None):
        """Płatek / pióro / liść korony: p = NASADA, rośnie w górę odchylony o t stopni w stronę azymutu az (0 = przód)."""
        r = (t, az, 0)
        o = macierz_obrotu(*r)
        sr = tuple(p[i] + o[i][1] * dl * 0.46 for i in range(3))
        self._dodaj(kosc, nazwa, "kula", (szer, dl, grub), sr, kolor, r, m)
        if zylka:
            self._dodaj(kosc, nazwa + " zylka", "kula", (szer * 0.18, dl * 0.78, grub * 1.2), sr, zylka, r, m)

    def kwiat(self, kosc, nazwa, p, rx, ry, r, kolor, srodek, ile=5, m_srodka="zwykly"):
        """Kwiatek zwrócony przodem w stronę (rx, ry): płatki wokół środka, r = promień."""
        o = macierz_obrotu(rx, ry, 0)
        for i in range(ile):
            a = 2 * math.pi * i / ile
            x, y = math.sin(a) * r * 0.56, math.cos(a) * r * 0.56
            sr = tuple(p[j] + o[j][0] * x + o[j][1] * y for j in range(3))
            self._dodaj(kosc, nazwa, "kula", (r * 0.78, r * 1.0, r * 0.36), sr, kolor, (rx, ry, -math.degrees(a)), "zwykly")
        self._dodaj(kosc, nazwa + " srodek", "kula", (r * 0.62, r * 0.62, r * 0.5), tuple(p[j] + o[j][2] * r * 0.12 for j in range(3)),
                    srodek, (rx, ry, 0), m_srodka)

    def miejsce(self, el, x, y, wysun=0.0):
        """Punkt na przodzie elipsoidy i kąty (rx, ry) jej normalnej — do kwiat() i dodatków stojących na głowie."""
        (cx, cy, cz), (sx, sy, sz) = el
        u = ((x - cx) / (sx / 2)) ** 2 + ((y - cy) / (sy / 2)) ** 2
        pt = (x, y, cz + sz / 2 * math.sqrt(max(0.0, 1.0 - u)))
        n = self._normalna(el, pt)
        return (tuple(pt[i] + n[i] * wysun for i in range(3)), -math.degrees(math.asin(max(-1.0, min(1.0, n[1])))),
                math.degrees(math.atan2(n[0], n[2])))


MRUG = 1.05                    # o tyle w przód (jednostki robocze) powieka wysuwa się przy mrugnięciu; w spoczynku jest w głębi głowy


# ==================================================================== 1. ACORNY — żołądź-rycerz
def zoledziak():
    b = Bryly()
    SK, SK_C, KREM = "B26C38", "8E5026", "E8AE74"
    el_t, el_g, el_c = ((0, 1.95, 0), (3.9, 3.0, 3.4)), ((0, 4.0, 0.1), (4.9, 3.7, 4.2)), ((0, 5.6, -0.1), (6.1, 3.6, 5.5))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], SK)
    b.n("Tulow", "Brzuszek", el_t, 0, 1.45, (2.4, 1.7, 0.7), KREM, wysun=-0.18)
    for kat in (45, -45):                                              # plasterek z ikony
        b.n("Tulow", "Plaster", el_t, 0.5, 1.4, (0.85, 0.3, 0.2), "FFE9C9", obrot=kat, wysun=0.1, ksztalt="blok")
    b.k("Glowa", "Glowa", el_g[1], el_g[0], SK)
    b.n("Glowa", "Pyszczek", el_g, 0, 3.2, (1.9, 1.2, 0.8), KREM, wysun=-0.08)
    b.oczy("Glowa", el_g, 1.2, 3.85, 1.1, 1.3, "9A6238", SK)
    b.rumience("Glowa", el_g, 1.75, 3.05)
    b.n("Glowa", "Nosek", el_g, 0, 3.58, (0.62, 0.42, 0.4), "4A2412", wysun=0.34)
    b.n("Glowa", "Zabki", el_g, 0, 2.94, (0.46, 0.42, 0.2), BIEL, wysun=0.3, ksztalt="blok")
    b.buzia("Glowa", ((0, 3.95, 0.45), (4.9, 3.7, 4.2)), 3.2, 0.95, "4A2412", grub=0.17)
    # czapka: kopuła, gruby jaśniejszy rant i dwa rzędy zaokrąglonych łusek
    b.k("Czapka", "Czapka", el_c[1], el_c[0], "6B3F1D")
    b.k("Czapka", "Czapka rant", (6.35, 0.9, 5.75), (0, 5.3, -0.1), "55300F")
    for i in range(10):
        b.kier("Czapka", "Luska", el_c, i * 36, 20, (1.0, 1.0, 0.3), "845025" if i % 2 else "8E592A", obrot=45, wysun=-0.07, ksztalt="blok")
    for i in range(6):
        b.kier("Czapka", "Luska", el_c, i * 60 + 18, 50, (0.95, 0.95, 0.3), "8E592A" if i % 2 else "A06A36", obrot=45, wysun=-0.07, ksztalt="blok")
    b.walec("Ogonek", "Ogonek", (0.75, 1.2, 0.75), (0.05, 7.65, 0), "55300F", (0, 0, -8))
    b.k("Ogonek", "Ogonek czubek", (0.95, 0.5, 0.95), (0.14, 8.25, 0), "6B3F1D")
    b.lisc("Ogonek", "Listek", (0.3, 7.9, 0), (0, 0, -58), 2.4, 1.25, "6CC93F", "A6E86B")
    for zn, s in STRONY:
        b.k("Noga" + s, "Nozka", (1.4, 1.2, 1.7), (zn * 1.0, 0.6, 0.25), SK_C)
        b.k("Reka" + s, "Raczka", (1.0, 1.75, 1.0), (zn * 2.1, 2.2, 0.35), SK_C, (0, 0, zn * 32))
        b.k("Reka" + s, "Dlon", (0.95, 0.95, 0.95), (zn * 2.6, 1.55, 0.5), SK)
    # peleryna (kość Peleryna — powiewa) z węzłem pod brodą
    b.k("Peleryna", "Peleryna", (4.3, 3.3, 0.75), (0, 1.75, -1.75), "4FA834", (14, 0, 0))
    for zn, _s in STRONY:
        b.k("Peleryna", "Peleryna rog", (1.7, 2.1, 0.7), (zn * 1.75, 0.95, -1.75), "3F8E2A", (14, 0, zn * 16))
        b.k("Tulow", "Wezel", (0.95, 0.6, 0.5), (zn * 0.45, 2.4, 1.78), "6CC93F", (0, 0, zn * 22))
    b.k("Tulow", "Kolnierz", (3.8, 0.75, 3.4), (0, 2.6, 0.0), "4FA834")
    b.k("Tulow", "Wezel srodek", (0.5, 0.5, 0.5), (0, 2.4, 1.95), "3F8E2A")
    # drewniany miecz uniesiony jak na ikonie (lewa łapka, po prawej dla patrzącego)
    dl, rot = (2.72, 1.55, 0.95), (28, 0, -30)
    m = macierz_obrotu(*_xyz(*rot))

    def miecz(t):
        return tuple(dl[i] + m[i][1] * t for i in range(3))
    b.k("RekaL", "Miecz glowica", (0.6, 0.6, 0.6), miecz(-0.55), "7A4A26")
    b.walec("RekaL", "Miecz rekojesc", (0.42, 1.1, 0.42), miecz(0.0), "7A4A26", rot)
    b.blok("RekaL", "Miecz jelec", (1.5, 0.42, 0.55), miecz(0.65), "9C6234", rot)
    b.blok("RekaL", "Miecz klinga", (0.82, 1.9, 0.34), miecz(1.75), "D9A668", rot)
    b.blok("RekaL", "Miecz sloj", (0.16, 1.5, 0.4), miecz(1.7), "B98149", rot)
    b.blok("RekaL", "Miecz czubek", (0.58, 0.58, 0.34), miecz(2.7), "D9A668", (28, 0, 15))
    return b


# ==================================================================== 2. MOSSY SNAIL — ślimak-wyścigowiec
def mchowy_slimak():
    b = Bryly()
    ZI, ZI_C, LIM = "72C22E", "4F9A24", "E4E89A"
    el_g = ((0, 2.9, 2.5), (3.3, 4.1, 2.9))
    b.k("Cialo", "Noga", (3.5, 1.5, 7.4), (0, 0.72, 0.1), ZI)
    b.k("Cialo", "Spod", (3.9, 0.6, 7.8), (0, 0.3, 0.1), LIM)
    b.k("Cialo", "Ogonek", (1.7, 0.9, 2.6), (0, 0.6, -3.5), ZI)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], ZI)
    b.k("Glowa", "Piers", (2.5, 2.3, 1.9), (0, 1.2, 3.05), LIM)
    b.buzia("Glowa", el_g, 2.95, 1.25, "2A4A14", grub=0.17)
    b.n("Glowa", "Jezyk", el_g, 0.26, 2.6, (0.52, 0.66, 0.28), "FF7C93", wysun=0.08)
    b.n("Glowa", "Jezyk kreska", el_g, 0.26, 2.64, (0.1, 0.4, 0.28), "E0566F", wysun=0.14)
    b.rumience("Glowa", el_g, 1.2, 2.85, (0.6, 0.4, 0.2))
    # pilotka i gogle na CZOLE (na próbnym modelu zasłaniały buzię)
    b.k("Glowa", "Pilotka", (3.5, 2.5, 3.0), (0, 3.9, 2.2), "8A5426")
    b.k("Glowa", "Pilotka klapka", (0.7, 1.8, 1.3), (1.6, 2.95, 2.1), "73431C", (0, 0, 6))
    b.k("Glowa", "Pilotka klapka", (0.7, 1.8, 1.3), (-1.6, 2.95, 2.1), "73431C", (0, 0, -6))
    for zn, s in STRONY:
        b.walec("Glowa", "Gogle ramka", (1.5, 0.5, 1.5), (zn * 0.78, 4.0, 3.55), "4A5164", (76, zn * 8, 0))
        b.walec("Glowa", "Gogle szklo", (1.12, 0.56, 1.12), (zn * 0.79, 4.0, 3.6), "8FE3FF", (76, zn * 8, 0), m="polysk")
        b.k("Glowa", "Gogle blysk", (0.42, 0.24, 0.16), (zn * 0.79 - 0.2, 4.24, 3.92), BIEL, (0, 0, 30))
        # czułki z gałkami: zielona „powieka” z tyłu, białko, wielka źrenica z błyskami
        cz = "Czulek" + s
        b.walec(cz, "Czulek", (0.72, 2.0, 0.72), (zn * 0.98, 5.6, 2.1), ZI, (0, 0, zn * -12))
        gx, gy, gz = zn * 1.22, 6.95, 2.15
        b.k(cz, "Galka tyl", (2.05, 2.1, 1.8), (gx, gy, gz - 0.16), ZI)
        el_o = ((gx, gy, gz), (1.85, 1.95, 1.95))
        b.k(cz, "Galka", el_o[1], el_o[0], BIEL)
        b.n(cz, "Zrenica", el_o, gx - zn * 0.08, gy, (1.15, 1.3, 0.34), TUSZ, wysun=0.0)
        b.n(cz, "Blysk", el_o, gx - zn * 0.08 - 0.2, gy + 0.3, (0.44, 0.44, 0.2), BIEL, wysun=0.15)
        b.n(cz, "Blysk maly", el_o, gx - zn * 0.08 + 0.24, gy - 0.24, (0.2, 0.2, 0.14), BIEL, wysun=0.15)
    # muszla-beczka z kołem po bokach (kość Kolo kręci się przy jeździe)
    OS = (0, 3.35, -1.05)
    b.walec("Muszla", "Muszla", (4.7, 2.5, 4.7), OS, "8A5226", (0, 0, 90))
    b.walec("Muszla", "Obrecz muszli", (4.95, 0.5, 4.95), OS, "5E3614", (0, 0, 90))
    b.k("Muszla", "Mech", (2.5, 0.9, 2.6), (0, 5.65, -1.0), "5DB53A")
    b.k("Muszla", "Mech kepka", (1.5, 0.8, 1.4), (0.5, 5.3, -2.35), "4A9A2C")
    b.walec("Kolo", "Opona", (5.0, 3.2, 5.0), OS, "54300F", (0, 0, 90))
    b.walec("Kolo", "Tarcza", (4.1, 3.34, 4.1), OS, "A8692F", (0, 0, 90))
    b.walec("Kolo", "Piasta", (1.35, 3.8, 1.35), OS, "54300F", (0, 0, 90))
    b.walec("Kolo", "Piasta srodek", (0.66, 3.95, 0.66), OS, "F2C14A", (0, 0, 90))
    for i in range(4):
        b.blok("Kolo", "Szprycha", (3.56, 0.44, 4.2), OS, "6B3F1A", (i * 45, 0, 0))
    b.walec("Grzybek", "Grzybek nozka", (0.8, 1.0, 0.8), (-0.2, 6.35, -0.6), "FFF1D6")
    el_k = ((-0.2, 7.05, -0.6), (2.2, 1.35, 2.2))
    b.k("Grzybek", "Grzybek kapelusz", el_k[1], el_k[0], "F0433A")
    for az, w, d in ((0, 35, 0.55), (110, 30, 0.5), (230, 38, 0.55), (310, 62, 0.42)):
        b.kier("Grzybek", "Kropka", el_k, az, w, (d, d, 0.2), BIEL)
    b.walec("Flaga", "Maszt", (0.3, 3.0, 0.3), (0.2, 6.9, -2.2), "54300F", (-8, 0, 0))
    b.k("Flaga", "Maszt kulka", (0.5, 0.5, 0.5), (0.2, 8.45, -2.42), "F2C14A")
    for w in range(2):
        for k in range(3):
            b.blok("Flaga", "Pole flagi", (0.2, 0.62, 0.62), (0.2, 7.95 - w * 0.62, -2.75 - k * 0.62),
                   "23202E" if (w + k) % 2 == 0 else BIEL)
    return b


# ==================================================================== 3. LEAF FOX — lis z liści
def lisciolis():
    b = Bryly()
    RU, RU_C, KREM, BR = "F2691A", "D4500F", "FFE6C6", "4F2614"
    el_t, el_g = ((0, 1.95, -0.1), (3.2, 3.3, 3.0)), ((0, 4.75, 0.35), (5.3, 4.0, 4.2))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], RU)
    b.n("Tulow", "Piers", el_t, 0, 1.9, (2.0, 2.2, 0.8), KREM, wysun=-0.18)
    # zad: gdy lis siedzi, chowa się w tułowiu; w marszu wysuwa się do tyłu z tylnymi łapami i ogonem (klip „chod”)
    b.k("Zad", "Zad", (2.7, 2.6, 2.6), (0, 1.75, -0.25), RU)
    b.k("Glowa", "Glowa", el_g[1], el_g[0], RU)
    for zn, _s in STRONY:
        b.k("Glowa", "Policzek", (2.5, 1.75, 1.9), (zn * 1.3, 3.95, 1.45), KREM, (0, 0, zn * 10))
        b.k("Glowa", "Policzek kosmyk", (1.35, 0.85, 0.9), (zn * 2.6, 4.0, 0.75), KREM, (0, 0, zn * 24))
        b.n("Glowa", "Brew", el_g, zn * 1.15, 5.82, (0.8, 0.26, 0.24), RU_C, obrot=zn * 14, wysun=0.05)
        # uszy = wielkie liście (kości UchoL / UchoP)
        b.lisc("Ucho" + _s, "Ucho lisc", (zn * 1.5, 6.0, 0.1), (0, zn * 10, zn * -17), 3.9, 1.75, "62C23A", "A9EC6E", 0.5)
        b.k("Ucho" + _s, "Ucho nasada", (1.25, 1.0, 0.9), (zn * 1.5, 6.15, 0.1), RU_C)
    b.k("Glowa", "Pyszczek", (1.7, 1.15, 1.5), (0, 3.95, 2.1), KREM)
    b.oczy("Glowa", el_g, 1.28, 4.75, 1.2, 1.45, "3E9A34", RU)
    b.k("Glowa", "Nosek", (0.72, 0.5, 0.5), (0, 4.4, 2.72), TUSZ, m="polysk")
    el_p = ((0, 3.95, 2.1), (1.7, 1.15, 1.5))
    b.buzia("Glowa", el_p, 3.92, 0.8, BR, grub=0.16)
    b.n("Glowa", "Kielek", el_p, 0.2, 3.68, (0.22, 0.34, 0.2), BIEL, wysun=0.1)
    b.rumience("Glowa", el_g, 2.02, 3.95)
    b.k("Glowa", "Grzywka", (0.8, 1.3, 0.8), (0.1, 6.75, 0.75), RU, (12, 0, -14))
    b.k("Glowa", "Grzywka", (0.65, 1.05, 0.7), (-0.5, 6.6, 0.8), RU_C, (12, 0, 16))
    # opaska z węzłem z boku
    b.k("Glowa", "Opaska", (5.0, 0.72, 4.15), (0, 5.95, 0.3), "3F8E2A")
    b.lisc("Glowa", "Wezel opaski", (2.35, 5.95, 0.3), (0, 0, -70), 1.5, 0.8, "62C23A", "A9EC6E")
    b.lisc("Glowa", "Wezel opaski", (2.35, 5.85, 0.2), (0, 0, -118), 1.35, 0.7, "4FA834", "8ED855")
    # kryza z liści
    for i in range(7):
        a = math.radians((i - 3) * 34)
        b.k("Tulow", "Lisc kryzy", (1.15, 1.5, 0.45), (math.sin(a) * 1.5, 2.95, math.cos(a) * 1.4 - 0.05),
            "62C23A" if i % 2 else "4FA834", (0, math.degrees(a), 0))
    for zn, s in STRONY:
        b.k("LapaTyl" + s, "Udo", (1.6, 1.9, 2.1), (zn * 1.35, 1.05, -0.2), RU)
        b.k("StopaTyl" + s, "Lapa tylna", (1.25, 0.75, 1.7), (zn * 1.5, 0.4, 0.75), BR)
        b.k("LapaPrzod" + s, "Lapa przednia", (1.0, 1.9, 1.05), (zn * 0.68, 1.15, 1.3), RU)
        b.k("LapaPrzod" + s, "Skarpetka", (1.12, 0.95, 1.3), (zn * 0.68, 0.45, 1.42), BR)
    # puszysty ogon: nasada, kita, kremowy koniec (kość OgonLisc = drugi człon, dogania ruch)
    b.k("Ogon", "Ogon nasada", (1.5, 1.4, 2.0), (1.1, 1.25, -1.75), RU_C, (10, 28, 0))
    b.k("Ogon", "Ogon kita", (2.5, 3.2, 2.5), (2.2, 2.35, -2.45), RU, (0, 0, -18))
    b.k("OgonLisc", "Ogon koniec", (2.15, 2.4, 2.15), (2.75, 3.75, -2.45), KREM, (0, 0, -12))
    b.k("OgonLisc", "Ogon czubek", (1.1, 1.5, 1.1), (2.8, 4.95, -2.45), KREM, (0, 0, 14))
    return b


# ==================================================================== 4. GLOW OWL — sowa-czarodziej
def swietlikowka():
    b = Bryly()
    P, P_C, P_J, KREM = "9460DA", "6A3CB8", "CDB0FF", "FFE0BC"
    GR, GR_C, ZL, ZL_C = "3E3F9E", "2B2A70", "FFB61F", "D98A12"
    el_t, el_g = ((0, 2.1, 0), (4.7, 3.9, 4.0)), ((0, 4.85, 0.1), (5.5, 4.2, 4.5))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], P)
    b.n("Tulow", "Brzuch", el_t, 0, 1.9, (3.4, 3.1, 1.2), P_J, wysun=-0.3)
    for y, ile in ((2.7, 3), (2.1, 4), (1.5, 3)):
        for i in range(ile):
            b.n("Tulow", "Piorko brzucha", el_t, (i - (ile - 1) / 2) * 0.78, y, (0.66, 0.4, 0.2), "B98CF0", wysun=0.32)
    b.k("Tulow", "Ogon", (1.9, 0.8, 2.0), (0, 1.0, -1.95), P_C, (24, 0, 0))
    b.k("Glowa", "Glowa", el_g[1], el_g[0], P)
    for zn, s in STRONY:
        b.n("Glowa", "Maska", el_g, zn * 1.12, 4.7, (2.55, 2.75, 0.7), KREM, wysun=-0.06)
        b.k("Tulow", "Lapka", (1.2, 0.6, 1.4), (zn * 0.95, 0.3, 0.85), "FF9A2E")
        for i in (-1, 0, 1):
            b.k("Tulow", "Palec", (0.5, 0.48, 0.75), (zn * 0.95 + i * 0.38, 0.25, 1.5), "E97C14")
        b.k("Piorko" + s, "Piorko", (1.0, 1.7, 0.9), (zn * 2.45, 5.75, 0.3), P_C, (0, 0, zn * -58))
        b.k("Piorko" + s, "Piorko koniec", (0.62, 0.9, 0.62), (zn * 3.1, 6.1, 0.3), P_J, (0, 0, zn * -58))
        b.k("Skrzydlo" + s, "Skrzydlo", (1.3, 3.0, 2.7), (zn * 2.4, 2.35, -0.15), P_C, (0, 0, zn * 14))
        for j, (z, dl, kol) in enumerate(((0.75, 1.35, "9BD8F7"), (-0.15, 1.6, P_J), (-1.05, 1.35, "9BD8F7"))):
            b.k("Skrzydlo" + s, "Lotka", (0.8, dl, 1.15), (zn * 2.72, 1.12 + 0.08 * j, z), kol, (0, 0, zn * 12))
    b.n("Glowa", "Dziob", el_g, 0, 4.25, (0.85, 1.15, 0.9), "FFA22E", wysun=0.28)
    b.n("Glowa", "Dziob cien", el_g, 0, 3.9, (0.5, 0.55, 0.7), "E97C14", wysun=0.34)
    b.rumience("Glowa", el_g, 2.15, 3.95, (0.7, 0.44, 0.2))
    # oczy z ikony: ciemne; za monoklem większe i turkusowe
    el_g = ((0, 4.85, 0.1), (5.9, 4.6, 5.0))                           # oczy leżą na wierzchu maski
    b.oczy("Glowa", el_g, 1.14, 4.8, 1.4, 1.65, "8E5BD0", KREM)
    b.n("Glowa", "Monokl oko", el_g, -1.14, 4.8, (1.62, 1.72, 0.5), "3CC4CE", wysun=0.06)
    b.n("Glowa", "Monokl zrenica", el_g, -1.14, 4.8, (0.95, 1.1, 0.4), TUSZ, wysun=0.2)
    b.n("Glowa", "Monokl blysk", el_g, -1.36, 5.16, (0.52, 0.5, 0.3), BIEL, wysun=0.36)
    b.n("Glowa", "Monokl blysk maly", el_g, -0.9, 4.5, (0.24, 0.24, 0.2), BIEL, wysun=0.36)
    for i in range(12):                                                # obręcz monokla z kulek-ogniw (gładki pierścień)
        a = math.radians(i * 30)
        b.n("Glowa", "Monokl", el_g, -1.14 + 1.02 * math.cos(a), 4.8 + 1.08 * math.sin(a), (0.62, 0.36, 0.4), ZL,
            obrot=i * 30 + 90, wysun=0.14)
    for i in range(4):
        b.n("Glowa", "Lancuszek", el_g, -2.2 - 0.06 * i, 4.2 - i * 0.36, (0.26, 0.26, 0.26), ZL_C, wysun=0.16)
    # kapelusz: szerokie rondo, gładki stożek z nakładających się elipsoid, czubek z latarenką po stronie +X
    b.k("Kapelusz", "Rondo", (7.2, 0.75, 6.6), (0, 6.45, 0.0), GR, (-7, 0, 3))
    b.k("Kapelusz", "Rondo spod", (6.5, 0.6, 5.9), (0, 6.3, 0.0), GR_C, (-7, 0, 3))
    b.k("Kapelusz", "Wstazka", (4.35, 1.1, 4.1), (0, 6.95, -0.05), ZL, (-6, 0, 3))
    b.blok("Kapelusz", "Klamra", (1.15, 0.95, 0.3), (0, 7.0, 2.0), ZL_C, (-6, 0, 0))
    b.blok("Kapelusz", "Klamra srodek", (0.6, 0.45, 0.36), (0, 7.0, 2.02), GR_C, (-6, 0, 0))
    for (x, y, z), d, h in (((0.0, 7.55, -0.1), 4.1, 1.9), ((0.04, 8.1, -0.16), 3.6, 1.9), ((0.1, 8.65, -0.22), 3.05, 1.9),
                            ((0.2, 9.2, -0.28), 2.5, 1.8)):
        b.k("Kapelusz", "Stozek", (d, h, d * 0.96), (x, y, z), GR)
    for (x, y, z), d, h, rz in (((0.42, 9.72, -0.3), 2.0, 1.6, -18), ((0.82, 10.15, -0.3), 1.6, 1.4, -38),
                                ((1.36, 10.42, -0.28), 1.25, 1.25, -62), ((1.95, 10.45, -0.25), 0.95, 1.15, -88)):
        b.k("Czubek", "Czubek", (d, h, d), (x, y, z), GR, (0, 0, rz))
    b.k("Czubek", "Czubek koniec", (0.7, 0.7, 0.7), (2.45, 10.3, -0.22), ZL)
    el_s = ((0.02, 7.9, -0.14), (3.9, 2.6, 3.75))
    for x, y, d in ((-0.95, 8.05, 0.62), (0.75, 8.45, 0.5)):           # gwiazdki na kapeluszu: dwa romby
        for kat in (0, 45):
            b.n("Kapelusz", "Gwiazdka", el_s, x, y, (d, d, 0.26), ZL, obrot=kat + 8, wysun=0.02, ksztalt="blok")
    b.walec("Latarenka", "Latarenka uchwyt", (0.2, 0.7, 0.2), (2.45, 9.75, -0.2), ZL_C)
    b.k("Latarenka", "Latarenka daszek", (1.35, 0.6, 1.35), (2.45, 9.35, -0.2), "6B4A2B")
    b.k("Latarenka", "Latarenka swiatlo", (0.98, 1.1, 0.98), (2.45, 8.72, -0.2), "FFE07A", m="swiecacy")
    for zn in (1, -1):
        b.walec("Latarenka", "Latarenka pret", (0.16, 1.0, 0.16), (2.45 + zn * 0.5, 8.72, 0.12), "6B4A2B")
        b.walec("Latarenka", "Latarenka pret", (0.16, 1.0, 0.16), (2.45 + zn * 0.5, 8.72, -0.52), "6B4A2B")
    b.k("Latarenka", "Latarenka dno", (1.25, 0.42, 1.25), (2.45, 8.14, -0.2), "6B4A2B")
    for i, (x, y, z) in enumerate(((3.9, 4.4, 0.0), (-3.9, 5.2, 0.0), (0.4, 3.0, -3.9))):
        b.k("Swietlik%d" % (i + 1), "Swietlik", (0.5, 0.56, 0.5), (x, y, z), "F3FF9A", m="swiecacy")
    return b


# ==================================================================== 5. GROVE FAWN — jelonek z kryształowym porożem
def jelonek_gaju():
    b = Bryly()
    BR, BR_C, KREM, PL = "A65E2C", "7A411C", "FFDDB2", "FFF0D6"
    KR, KR_J, KR_S = "5FE3D6", "9DF5EA", "D6FFF8"
    el_t, el_g = ((0, 3.0, -0.75), (3.0, 2.7, 4.3)), ((0, 5.95, 1.2), (4.7, 3.9, 4.0))
    b.k("Tulow", "Tulow", el_t[1], el_t[0], BR)
    b.k("Tulow", "Brzuch", (2.3, 1.5, 3.5), (0, 2.3, -0.65), KREM)
    for az, w, d in ((150, 48, 0.5), (205, 55, 0.44), (180, 30, 0.5), (120, 40, 0.44), (240, 38, 0.5), (95, 22, 0.4),
                     (265, 18, 0.44)):
        b.kier("Tulow", "Plamka", el_t, az, w, (d, d, 0.2), PL)
    for zn, s in STRONY:
        for para, z in (("Przod", 0.75), ("Tyl", -2.1)):
            g = "Noga" + para + s
            b.k(g, "Udo", (1.15, 1.8, 1.3), (zn * 0.92, 2.05, z), BR)
            b.walec(g, "Noga", (0.72, 1.5, 0.72), (zn * 0.95, 1.05, z), BR)
            b.k(g, "Kopytko", (0.98, 0.8, 1.15), (zn * 0.95, 0.4, z + 0.06), "FFC23D", m="polysk")
    b.k("Szyja", "Szyja", (1.75, 2.5, 1.75), (0, 4.15, 0.75), BR, (18, 0, 0))
    b.k("Szyja", "Szyja przod", (1.1, 1.9, 0.9), (0, 3.95, 1.4), KREM, (18, 0, 0))
    for i in range(7):                                                  # kryza z liści
        a = math.radians((i - 3) * 38)
        b.k("Szyja", "Lisc kryzy", (1.0, 1.45, 0.42), (math.sin(a) * 1.15, 3.75, 0.8 + math.cos(a) * 1.15),
            "62C23A" if i % 2 else "4FA834", (14, math.degrees(a), 0))
    b.k("Szyja", "Klejnot", (0.62, 0.72, 0.4), (0, 3.85, 2.22), KR, m="swiecacy")
    b.k("Glowa", "Glowa", el_g[1], el_g[0], BR)
    for zn, s in STRONY:
        b.n("Glowa", "Maska", el_g, zn * 0.98, 5.35, (2.0, 1.9, 0.6), KREM, wysun=-0.1)
        b.k("Ucho" + s, "Ucho", (2.4, 1.3, 0.75), (zn * 2.95, 6.35, 0.7), BR, (0, 0, zn * 20))
        b.k("Ucho" + s, "Ucho srodek", (1.6, 0.76, 0.5), (zn * 3.0, 6.36, 0.95), "FFA9AE", (0, 0, zn * 20))
        for dx, kat in ((0.78, 34), (0.62, 12)):                        # rzęsy
            b.n("Glowa", "Rzesa", el_g, zn * (1.22 + dx), 6.2 + (kat - 12) * 0.006, (0.5, 0.17, 0.2), TUSZ,
                obrot=zn * kat, wysun=0.08)
    b.k("Glowa", "Pyszczek", (2.1, 1.5, 1.6), (0, 5.15, 2.75), KREM)
    b.k("Glowa", "Nosek", (0.78, 0.52, 0.5), (0, 5.62, 3.42), "4A2A1A", m="polysk")
    b.buzia("Glowa", ((0, 5.15, 2.75), (2.1, 1.5, 1.6)), 5.05, 0.8, "7A3F1E", grub=0.16)
    b.oczy("Glowa", el_g, 1.22, 5.95, 1.2, 1.5, "3FA7A0", BR)
    b.rumience("Glowa", el_g, 1.85, 5.1)
    for x, y, d in ((-0.45, 7.2, 0.4), (0.42, 7.3, 0.36), (0.0, 7.0, 0.46)):
        b.n("Glowa", "Plamka czola", el_g, x, y, (d, d * 1.1, 0.2), PL)
    # kryształowe poroże: graniaste bloki (obrót o 45° wokół osi = kryształ), świecące czubki, jagody
    for zn, _s in STRONY:
        def galaz(nazwa, p, rot, dl, g, kol):
            m = macierz_obrotu(*_xyz(*rot))
            sr = tuple(p[i] + m[i][1] * dl / 2 for i in range(3))
            kon = tuple(p[i] + m[i][1] * dl for i in range(3))
            r45 = katy_z_macierzy(mnoz(m, macierz_obrotu(0, 45, 0)))
            b._dodaj("Poroze", nazwa, "blok", (g, dl, g), sr, kol, r45, "zwykly")
            b._dodaj("Poroze", nazwa + " czubek", "kula", (g * 1.15, g * 2.1, g * 1.15), kon, KR_S, katy_z_macierzy(m), "swiecacy")
            return kon
        def na(p, rot, t):
            m = macierz_obrotu(*_xyz(*rot))
            return tuple(p[i] + m[i][1] * t for i in range(3))
        p0, r0 = (zn * 1.05, 7.35, 0.75), (-6, 0, zn * -24)
        galaz("Poroze pien", p0, r0, 3.3, 0.56, KR)
        galaz("Poroze galaz", na(p0, r0, 1.2), (4, 0, zn * -66), 1.6, 0.46, KR_J)
        galaz("Poroze odnoga", na(p0, r0, 2.0), (-4, 0, zn * 14), 1.4, 0.42, KR_J)
        for (x, y, z), d in (((2.75, 8.55, 1.0), 0.62), ((2.35, 8.15, 1.05), 0.52), ((2.2, 9.6, 0.95), 0.5)):
            b.k("Poroze", "Jagoda", (d, d, d), (zn * x, y, z), "F0457F", m="polysk")
    # złota korona (kość Korona — podskakuje) z turkusowym klejnotem
    b.walec("Korona", "Korona", (1.9, 0.6, 1.9), (0, 7.95, 1.05), "FFB81F", (4, 0, 0))
    for i in range(5):
        a = math.radians(i * 72)
        b.blok("Korona", "Zab korony", (0.5, 0.5, 0.3), (math.sin(a) * 0.78, 8.35, 1.05 + math.cos(a) * 0.78), "FFB81F",
               (0, math.degrees(a), 45))
        b.k("Korona", "Kulka korony", (0.26, 0.26, 0.26), (math.sin(a) * 0.78, 8.74, 1.05 + math.cos(a) * 0.78), "FFE58A")
    b.k("Korona", "Klejnot korony", (0.5, 0.6, 0.3), (0, 8.0, 2.0), KR, m="swiecacy")
    b.k("Ogonek", "Ogonek", (1.0, 1.5, 0.9), (0, 4.05, -2.75), BR, (-30, 0, 0))
    b.k("Ogonek", "Ogonek koniec", (0.75, 0.9, 0.7), (0, 4.65, -3.1), KREM, (-30, 0, 0))
    return b


# ==================================================================== kości (nazwa, rodzic, staw w jednostkach roboczych)
PETY = {
    "zoledziak": {"nazwa": "Acorny", "buduj": zoledziak, "wysokosc": 2.6, "glowa": "Czapka", "kosci": [
        ("Tulow", "Root", (0, 1.1, 0)), ("Glowa", "Tulow", (0, 2.9, 0)), ("Czapka", "Glowa", (0, 5.2, 0)),
        ("Ogonek", "Czapka", (0, 7.2, 0)), ("Powieki", "Glowa", (0, 4.0, 0.1)), ("Peleryna", "Tulow", (0, 2.95, -1.4)),
        ("RekaL", "Tulow", (1.75, 2.75, 0.2)), ("NogaL", "Tulow", (1.0, 1.2, 0)),
        ("RekaP", "Tulow", (-1.75, 2.75, 0.2)), ("NogaP", "Tulow", (-1.0, 1.2, 0))]},
    "mchowy_slimak": {"nazwa": "Mossy Snail", "buduj": mchowy_slimak, "wysokosc": 2.75, "glowa": "Flaga", "kosci": [
        ("Cialo", "Root", (0, 0.5, 0)), ("Glowa", "Cialo", (0, 1.2, 1.9)),
        ("CzulekL", "Glowa", (0.85, 4.7, 2.1)), ("CzulekP", "Glowa", (-0.85, 4.7, 2.1)),
        ("Muszla", "Cialo", (0, 1.1, -1.05)), ("Kolo", "Muszla", (0, 3.35, -1.05)),
        ("Grzybek", "Muszla", (-0.2, 5.8, -0.6)), ("Flaga", "Muszla", (0.2, 5.5, -2.0))]},
    "lisciolis": {"nazwa": "Leaf Fox", "buduj": lisciolis, "wysokosc": 2.85, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 0.9, -0.2)), ("Glowa", "Tulow", (0, 3.2, 0.2)), ("Powieki", "Glowa", (0, 4.75, 0.35)),
        ("UchoL", "Glowa", (1.5, 6.1, 0.1)), ("UchoP", "Glowa", (-1.5, 6.1, 0.1)),
        ("LapaPrzodL", "Tulow", (0.68, 1.9, 1.15)), ("LapaPrzodP", "Tulow", (-0.68, 1.9, 1.15)),
        ("Zad", "Tulow", (0, 1.75, -0.25)),
        ("LapaTylL", "Zad", (1.3, 1.5, -0.4)), ("LapaTylP", "Zad", (-1.3, 1.5, -0.4)),
        ("StopaTylL", "LapaTylL", (1.5, 0.55, 0.2)), ("StopaTylP", "LapaTylP", (-1.5, 0.55, 0.2)),
        ("Ogon", "Zad", (0.5, 1.1, -1.2)), ("OgonLisc", "Ogon", (2.45, 2.95, -2.45))]},
    "swietlikowka": {"nazwa": "Glow Owl", "buduj": swietlikowka, "wysokosc": 3.6, "glowa": "Kapelusz", "kosci": [
        ("Tulow", "Root", (0, 0.5, 0)), ("Glowa", "Tulow", (0, 3.3, 0)), ("Powieki", "Glowa", (0, 4.85, 0.1)),
        ("PiorkoL", "Glowa", (2.0, 5.5, 0.3)), ("PiorkoP", "Glowa", (-2.0, 5.5, 0.3)),
        ("Kapelusz", "Glowa", (0, 6.5, 0)), ("Czubek", "Kapelusz", (0.25, 9.3, -0.28)),
        ("Latarenka", "Czubek", (2.45, 10.15, -0.2)),
        ("SkrzydloL", "Tulow", (1.95, 3.35, -0.1)), ("SkrzydloP", "Tulow", (-1.95, 3.35, -0.1)),
        ("Swietlik1", "Tulow", (0, 4.4, 0)), ("Swietlik2", "Tulow", (0, 5.2, 0)), ("Swietlik3", "Tulow", (0, 3.0, 0))]},
    "jelonek_gaju": {"nazwa": "Grove Fawn", "buduj": jelonek_gaju, "wysokosc": 3.7, "glowa": "Poroze", "kosci": [
        ("Tulow", "Root", (0, 2.6, -1.9)), ("Szyja", "Tulow", (0, 3.4, 0.4)), ("Glowa", "Szyja", (0, 4.9, 1.0)),
        ("Powieki", "Glowa", (0, 5.95, 1.2)), ("UchoL", "Glowa", (2.0, 6.2, 0.7)), ("UchoP", "Glowa", (-2.0, 6.2, 0.7)),
        ("Poroze", "Glowa", (0, 7.5, 0.75)), ("Korona", "Glowa", (0, 7.7, 1.05)),
        ("NogaPrzodL", "Tulow", (0.92, 2.5, 0.75)), ("NogaPrzodP", "Tulow", (-0.92, 2.5, 0.75)),
        ("NogaTylL", "Tulow", (0.92, 2.5, -2.1)), ("NogaTylP", "Tulow", (-0.92, 2.5, -2.1)),
        ("Ogonek", "Tulow", (0, 3.6, -2.5))]},
}


# ==================================================================== klipy
# Liczby przesunięć w studach modelu w grze (po skali). Kierunki: obrót X + = pochylenie w przód (nos w dół), − = w tył;
# obrót Z + = góra w prawą stronę peta (−X); ręka L na zewnątrz = +Z, P = −Z. 30 klatek/s, próbki co 2. klatkę.
def _mrugniecia(k, klatki, skala, pol=0.0):
    """Mrugnięcie: 2 kl. zamyka, 2 trzyma, 2 otwiera. pol = jak bardzo powieki są przymknięte między mrugnięciami."""
    kon = k.dlugosc
    d = MRUG * skala
    k.klucz(0, "Powieki", przes=(0, 0, d * pol), wyg="liniowo")
    for f in klatki:
        k.klucz(f - 2, "Powieki", przes=(0, 0, d * pol), wyg="liniowo")
        k.klucz(f, "Powieki", przes=(0, 0, d), wyg="liniowo")
        k.klucz(f + 2, "Powieki", przes=(0, 0, d), wyg="liniowo")
        k.klucz(f + 4, "Powieki", przes=(0, 0, d * pol), wyg="liniowo")
    k.klucz(kon, "Powieki", przes=(0, 0, d * pol), wyg="liniowo")


def _klucze(k, kosc, kanal, lista, wyg="gladko"):
    for w in lista:
        k.klucz(w[0], kosc, wyg=(w[2] if len(w) > 2 else wyg), **{kanal: w[1]})


def _skok(p, nazwa, dl, kosc, wys, przysiad, dodatki, glebokosc=None, obrot=360.0):
    """Wspólny skok z zasadami animacji: zamach (przysiad 25% czasu) → wybicie (szybko) → zawis na szczycie (dwa
    klucze blisko siebie) → spadek (szybko) → wgniecenie → odbicie → spokój. glebokosc = start w jajku (wyklucie)."""
    k = p.klip(nazwa, dl, petla=False)
    f = lambda u: round(dl * u)
    y0 = -(glebokosc or 0.0)
    _klucze(k, kosc, "przes", [(0, (0, y0, 0)), (f(0.2), (0, y0 - przysiad, 0)), (f(0.4), (0, wys * 0.94, 0)),
                               (f(0.48), (0, wys, 0)), (f(0.62), (0, 0, 0), "liniowo"), (f(0.69), (0, -przysiad, 0)),
                               (f(0.8), (0, przysiad * 0.55, 0)), (f(0.9), (0, -przysiad * 0.2, 0)), (dl, (0, 0, 0))])
    _klucze(k, kosc, "obrot", [(0, (0, 0, 0)), (f(0.2), (7, 0, 0)), (f(0.34), (-9, obrot * 0.3, 0)),
                               (f(0.5), (-4, obrot * 0.72, 0)), (f(0.62), (3, obrot, 0)), (f(0.69), (6, obrot, 0)),
                               (f(0.8), (-3, obrot, 0)), (dl, (0, obrot, 0))])
    dodatki(k, f)
    return k


def klipy_zoledziak(p, sk):
    k = p.klip("spoczynek", 90, petla=True)
    k.cykl("Tulow", "przes", (0, 0.035, 0), czestosc=3)
    k.cykl("Tulow", "obrot", (0, 0, 2.5), czestosc=1)
    k.cykl("Glowa", "obrot", (2, 0, -4), czestosc=1, faza=-0.08)
    k.cykl("Glowa", "obrot", (0, 9, 0), czestosc=1, faza=0.2)
    k.cykl("Czapka", "przes", (0, 0.03, 0), czestosc=3, faza=-0.12)
    k.cykl("Ogonek", "obrot", (0, 0, 9), czestosc=3, faza=-0.2)
    k.cykl("Peleryna", "obrot", (6, 0, 2), czestosc=3, faza=-0.15, srodek=(7, 0, 0))
    k.cykl("RekaL", "obrot", (4, 0, 5), czestosc=3, faza=-0.1)
    k.cykl("RekaP", "obrot", (0, 0, -5), czestosc=3, faza=-0.1)
    _mrugniecia(k, (34, 42, 78), sk)

    k = p.klip("chod", 20, petla=True)                                  # dziarski marsz rycerza
    k.cykl("Tulow", "obrot", (0, 5, 8), czestosc=1)
    k.cykl("Tulow", "przes", (0, 0.1, 0), czestosc=2, srodek=(0, 0.08, 0), faza=-0.25)
    k.cykl("Glowa", "obrot", (0, -4, -7), czestosc=1, faza=-0.06)
    k.cykl("Czapka", "przes", (0, 0.07, 0), czestosc=2, srodek=(0, 0.04, 0), faza=-0.45)
    k.cykl("NogaL", "obrot", (42, 0, 0), czestosc=1)
    k.cykl("NogaP", "obrot", (42, 0, 0), czestosc=1, faza=0.5)
    k.cykl("RekaL", "obrot", (-16, 0, 6), czestosc=1, faza=0.5)
    k.cykl("RekaP", "obrot", (-38, 0, 0), czestosc=1)
    k.cykl("Ogonek", "obrot", (10, 0, 14), czestosc=2, faza=-0.15)
    k.cykl("Peleryna", "obrot", (9, 0, 5), czestosc=2, faza=-0.2, srodek=(30, 0, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (20, 0, zn * -12)), (f(0.44), (-20, 0, zn * 125)),
                                             (f(0.62), (-10, 0, zn * 90)), (f(0.72), (0, 0, zn * 20)), (f(1), (0, 0, 0))])
            _klucze(k, "Noga" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (zn * 24, 0, 0)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Czapka", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.05, 0)), (f(0.4), (0, 0.0, 0)), (f(0.56), (0, 0.42, 0)),
                                       (f(0.7), (0, 0.1, 0)), (f(0.76), (0, -0.06, 0)), (f(0.86), (0, 0.05, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Peleryna", "obrot", [(0, (7, 0, 0)), (f(0.4), (-4, 0, 0)), (f(0.58), (70, 0, 0)), (f(0.74), (18, 0, 0)),
                                         (f(1), (7, 0, 0))])
        _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.1, 0)), (f(0.36), (0, 0.08, 0)), (f(0.62), (0, 0, 0)),
                                      (f(0.7), (0, -0.14, 0)), (f(0.82), (0, 0.05, 0)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 36, "Tulow", 0.95, 0.16, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.15, 0.12, dod, glebokosc=1.0)

    k = p.klip("psota", 54, petla=False)                                # pojedynek z powietrzem: zamach i dumna poza
    _klucze(k, "RekaL", "obrot", [(0, (0, 0, 0)), (12, (-150, 0, 20)), (16, (-160, 0, 24), "liniowo"), (20, (-20, 0, -10)),
                                  (24, (6, 0, -14)), (34, (-60, 0, 28)), (46, (-60, 0, 26)), (54, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (12, (-9, 16, 0)), (16, (-10, 18, 0), "liniowo"), (20, (12, -22, 0)),
                                  (26, (9, -18, 0)), (34, (-5, 0, 0)), (46, (-5, 0, 0)), (54, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (12, (0, -0.06, -0.12)), (20, (0, 0.02, 0.24)), (34, (0, 0.04, 0)), (54, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (12, (-4, -10, 0)), (20, (6, 10, 0)), (34, (-8, 0, 6)), (46, (-8, 0, 6)), (54, (0, 0, 0))])
    _klucze(k, "RekaP", "obrot", [(0, (0, 0, 0)), (20, (40, 0, -30)), (34, (10, 0, -42)), (46, (10, 0, -42)), (54, (0, 0, 0))])
    _klucze(k, "Peleryna", "obrot", [(0, (7, 0, 0)), (14, (2, 0, 0)), (23, (62, 0, 0)), (34, (20, 0, 0)), (40, (30, 0, 0)), (54, (7, 0, 0))])
    _mrugniecia(k, (36, 44), sk)


def klipy_mchowy_slimak(p, sk):
    k = p.klip("spoczynek", 90, petla=True)
    k.cykl("Cialo", "przes", (0, 0.015, 0), czestosc=3)
    k.cykl("Glowa", "obrot", (3, 7, 0), czestosc=1)
    k.cykl("Glowa", "obrot", (2, 0, 0), czestosc=3, faza=-0.1)
    k.cykl("CzulekL", "obrot", (7, 0, 8), czestosc=2, faza=-0.1)
    k.cykl("CzulekP", "obrot", (7, 0, -8), czestosc=3, faza=-0.25)
    k.cykl("Muszla", "obrot", (1.5, 0, 0), czestosc=3, faza=-0.2)
    k.cykl("Grzybek", "obrot", (0, 0, 8), czestosc=3, faza=-0.3)
    k.cykl("Flaga", "obrot", (3, 16, 0), czestosc=3, faza=-0.1)

    k = p.klip("chod", 24, petla=True)                                  # wyścigówka: koło się kręci, reszta podryguje
    _klucze(k, "Kolo", "obrot", [(0, (0, 0, 0)), (12, (90, 0, 0)), (24, (180, 0, 0))], "liniowo")
    k.cykl("Cialo", "przes", (0, 0.035, 0), czestosc=2, srodek=(0, 0.03, 0))
    k.cykl("Cialo", "obrot", (3, 0, 0), czestosc=1)
    k.cykl("Glowa", "przes", (0, 0, 0.1), czestosc=1, faza=-0.1)
    k.cykl("Glowa", "obrot", (6, 0, 0), czestosc=1, faza=-0.2, srodek=(7, 0, 0))
    k.cykl("CzulekL", "obrot", (9, 0, 4), czestosc=2, faza=-0.3, srodek=(-20, 0, 0))
    k.cykl("CzulekP", "obrot", (9, 0, -4), czestosc=2, faza=-0.38, srodek=(-20, 0, 0))
    k.cykl("Grzybek", "obrot", (7, 0, 9), czestosc=2, faza=-0.3, srodek=(-8, 0, 0))
    k.cykl("Flaga", "obrot", (5, 26, 0), czestosc=2, faza=-0.2, srodek=(-12, 0, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Czulek" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (26, 0, 0)), (f(0.4), (-12, 0, zn * -8)), (f(0.54), (14, 0, zn * -38)),
                                               (f(0.7), (34, 0, zn * 14)), (f(0.82), (-14, 0, zn * -10)), (f(1), (0, 0, 0))])
        _klucze(k, "Grzybek", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0, 0)), (f(0.58), (0, 0.34, 0)), (f(0.74), (0, -0.06, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Kolo", "obrot", [(0, (0, 0, 0)), (f(0.2), (-30, 0, 0)), (f(0.75), (360, 0, 0)), (f(1), (360, 0, 0))])
        _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (f(0.2), (12, 0, 0)), (f(0.4), (-16, 0, 0)), (f(0.7), (12, 0, 0)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 36, "Cialo", 0.75, 0.05, dod)
    _skok(p, "wyklucie", 30, "Cialo", 0.95, 0.05, dod, glebokosc=1.0)

    k = p.klip("psota", 60, petla=False)                                # pali gumę: koło buksuje, skok w przód, duma
    _klucze(k, "Kolo", "obrot", [(0, (0, 0, 0)), (8, (-20, 0, 0)), (34, (720, 0, 0)), (44, (810, 0, 0)), (60, (810, 0, 0))])
    _klucze(k, "Cialo", "przes", [(0, (0, 0, 0)), (12, (0, 0, -0.22)), (16, (0.02, 0, -0.24)), (20, (-0.02, 0, -0.26)),
                                  (26, (0, 0, -0.28), "liniowo"), (32, (0, 0.12, 0.34)), (40, (0, 0, 0.1)), (60, (0, 0, 0))])
    _klucze(k, "Cialo", "obrot", [(0, (0, 0, 0)), (12, (5, 0, 0)), (26, (6, 0, 0), "liniowo"), (32, (-14, 0, 0)), (40, (4, 0, 0)), (48, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (12, (14, 0, 0)), (26, (14, 0, 0)), (34, (-14, 0, 0)), (44, (-6, 12, 8)), (60, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Czulek" + s, "obrot", [(0, (0, 0, 0)), (12, (24, 0, zn * 10)), (26, (20, 0, zn * 12)), (33, (-50, 0, 0)), (40, (20, 0, zn * -14)),
                                           (48, (-6, 0, 0)), (60, (0, 0, 0))])
    _klucze(k, "Flaga", "obrot", [(0, (0, 0, 0)), (12, (10, 20, 0)), (20, (6, -24, 0)), (28, (10, 22, 0)), (34, (-34, -14, 0)), (42, (14, 12, 0)), (60, (0, 0, 0))])


def klipy_lisciolis(p, sk):
    k = p.klip("spoczynek", 90, petla=True)
    k.cykl("Tulow", "przes", (0, 0.025, 0), czestosc=3)
    k.cykl("Glowa", "obrot", (2, 0, 5), czestosc=1, faza=0.1)
    k.cykl("Glowa", "przes", (0, 0.02, 0), czestosc=3, faza=-0.1)
    k.cykl("Ogon", "obrot", (3, 20, 0), czestosc=2)
    k.cykl("OgonLisc", "obrot", (0, 16, 10), czestosc=2, faza=-0.16)
    for s, zn in STRONY_:                                               # uszy: spokojnie, a raz na pętlę szybkie strzyżenie
        a = 24 if s == "L" else 62
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (a - 4, (2, 0, zn * -3)), (a, (14, 0, zn * 16)), (a + 4, (-4, 0, zn * -8)),
                                         (a + 8, (9, 0, zn * 10)), (a + 14, (0, 0, 0)), (90, (0, 0, 0))])
    _mrugniecia(k, (20, 56, 64), sk)

    # galop na czterech łapach (Paweł 15.12.2026: „lisek nie biega na 4 łapach, tylko na siedząco”): z pozycji siedzącej
    # tułów idzie w górę, zad wysuwa się do tyłu, tylne łapy prostują się pod zadem, głowa wychodzi do przodu
    W, TYL = 0.8 * sk, 1.85 * sk                                        # o ile tułów w górę, zad do tyłu
    k = p.klip("chod", 16, petla=True)
    k.cykl("Tulow", "przes", (0, 0.1, 0), czestosc=1, srodek=(0, W + 0.1, 0), faza=0.1)
    k.cykl("Tulow", "obrot", (8, 0, 0), czestosc=1, faza=0.35, srodek=(3, 0, 0))
    k.cykl("Zad", "przes", (0, 0.04, 0.07), czestosc=1, srodek=(0, 0.2 * sk, -TYL), faza=0.35)
    k.cykl("Zad", "obrot", (9, 0, 0), czestosc=1, faza=0.6)
    for s, zn in STRONY_:
        k.cykl("LapaPrzod" + s, "przes", (0, 0.03, 0), czestosc=1, srodek=(0, -W, 0.05), faza=0.1)
        k.cykl("LapaPrzod" + s, "obrot", (44, 0, 0), czestosc=1, faza=0.0 + 0.05 * zn)
        k.cykl("LapaTyl" + s, "przes", (0, 0.03, 0), czestosc=1, srodek=(0, -0.3 * sk, 0), faza=0.6)
        k.cykl("LapaTyl" + s, "obrot", (42, 0, 0), czestosc=1, faza=0.5 + 0.05 * zn, srodek=(14, 0, 0))
        # stopa cofa się pod udo (w siadzie leży przed nim) i w połowie wyrównuje obrót uda, żeby stawała płasko
        k.cykl("StopaTyl" + s, "przes", (0, 0, 0), czestosc=1, srodek=(0, -0.5 * sk, -0.35 * sk))
        k.cykl("StopaTyl" + s, "obrot", (-16, 0, 0), czestosc=1, faza=0.42 + 0.05 * zn, srodek=(-12, 0, 0))
        k.cykl("Ucho" + s, "obrot", (13, 0, 0), czestosc=1, faza=-0.4, srodek=(-18, 0, 0))
    k.cykl("Glowa", "przes", (0, 0.03, 0), czestosc=1, srodek=(0, -0.08, 0.95 * sk), faza=-0.1)
    k.cykl("Glowa", "obrot", (-6, 0, 0), czestosc=1, faza=0.28, srodek=(-3, 0, 0))
    k.cykl("Ogon", "obrot", (14, 7, 0), czestosc=1, faza=-0.2, srodek=(-14, 22, 0))
    k.cykl("OgonLisc", "obrot", (20, 8, 0), czestosc=1, faza=-0.38)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-22, 0, zn * -8)), (f(0.38), (-34, 0, 0)), (f(0.56), (26, 0, zn * -18)),
                                             (f(0.7), (34, 0, 0)), (f(0.82), (-14, 0, 0)), (f(1), (0, 0, 0))])
            _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (-70, 0, 0)), (f(0.6), (-12, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.42), (46, 0, 0)), (f(0.62), (0, 0, 0))])
        _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (f(0.2), (-14, 0, 0)), (f(0.42), (26, 24, 0)), (f(0.58), (-24, -24, 0)), (f(0.74), (12, 22, 0)),
                                     (f(0.86), (0, -14, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "OgonLisc", "obrot", [(0, (0, 0, 0)), (f(0.48), (32, 20, 0)), (f(0.64), (-34, -20, 0)), (f(0.8), (16, 16, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.1, 0)), (f(0.36), (0, 0.07, 0)), (f(0.62), (0, 0, 0)), (f(0.7), (0, -0.14, 0)),
                                      (f(0.82), (0, 0.05, 0)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 36, "Tulow", 0.9, 0.1, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.1, 0.1, dod, glebokosc=1.05)

    k = p.klip("psota", 66, petla=False)                                # goni własny ogon: zauważa, dwa kółka, zawrót głowy
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (8, (0, 42, 8)), (16, (0, 44, 10)), (22, (8, 30, 0)), (46, (6, 26, 0)), (52, (0, 0, 12)),
                                  (57, (0, 0, -10)), (62, (0, 0, 4)), (66, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (16, (0, -14, 0)), (18, (2, -10, 0)), (30, (0, 300, 5)), (44, (0, 690, 5)), (50, (0, 720, 0)), (66, (0, 720, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (16, (0, -0.07, 0)), (22, (0, 0.14, 0)), (28, (0, 0, 0)), (34, (0, 0.14, 0)), (40, (0, 0, 0)), (46, (0, 0.06, 0)),
                                  (50, (0, -0.06, 0)), (56, (0, 0, 0)), (66, (0, 0, 0))])
    _klucze(k, "Ogon", "obrot", [(0, (0, 0, 0)), (8, (0, -22, 0)), (12, (0, 12, 0)), (18, (0, -40, 0)), (46, (0, -46, 0)), (54, (0, 18, 0)), (66, (0, 0, 0))])
    _klucze(k, "OgonLisc", "obrot", [(0, (0, 0, 0)), (20, (0, -30, 0)), (48, (0, -34, 0)), (57, (0, 24, 0)), (66, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (8, (16, 0, 0)), (20, (-20, 0, zn * -14)), (46, (-20, 0, zn * -18)), (53, (24, 0, 0)), (60, (-6, 0, 0)), (66, (0, 0, 0))])
        _klucze(k, "LapaPrzod" + s, "obrot", [(0, (0, 0, 0)), (18, (0, 0, 0)), (22, (zn * 40, 0, 0)), (28, (zn * -40, 0, 0)), (34, (zn * 40, 0, 0)), (40, (zn * -40, 0, 0)), (48, (0, 0, 0))])
        _klucze(k, "LapaTyl" + s, "obrot", [(0, (0, 0, 0)), (18, (0, 0, 0)), (22, (zn * -34, 0, 0)), (28, (zn * 34, 0, 0)), (34, (zn * -34, 0, 0)), (40, (zn * 34, 0, 0)), (48, (0, 0, 0))])
    _mrugniecia(k, (12, 52, 59), sk)


def _swietliki(k, dl, obroty):
    for i, kier in enumerate((1, -1, 1)):
        _klucze(k, "Swietlik%d" % (i + 1), "obrot", [(0, (0, 0, 0)), (dl / 2.0, (0, 180 * kier * obroty, 0)), (dl, (0, 360 * kier * obroty, 0))], "liniowo")
        k.cykl("Swietlik%d" % (i + 1), "przes", (0, 0.16, 0), czestosc=3 if dl > 60 else 2, faza=i * 0.33)


def klipy_swietlikowka(p, sk):
    k = p.klip("spoczynek", 90, petla=True)
    k.cykl("Tulow", "przes", (0, 0.03, 0), czestosc=3)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (14, (0, 0, 0)), (20, (0, 34, 5)), (40, (0, 34, 5)), (47, (0, -30, -8)), (70, (0, -30, -8)),
                                  (78, (0, 0, 0)), (90, (0, 0, 0))])     # sowa: szybki obrót, długie spojrzenie
    k.cykl("SkrzydloL", "obrot", (0, 0, 4), czestosc=3, srodek=(0, 0, 3))
    k.cykl("SkrzydloP", "obrot", (0, 0, -4), czestosc=3, srodek=(0, 0, -3))
    k.cykl("PiorkoL", "obrot", (0, 0, 6), czestosc=3, faza=-0.1)
    k.cykl("PiorkoP", "obrot", (0, 0, -6), czestosc=3, faza=-0.1)
    k.cykl("Kapelusz", "przes", (0, 0.02, 0), czestosc=3, faza=-0.15)
    k.cykl("Czubek", "obrot", (0, 0, 5), czestosc=3, faza=-0.2)
    _klucze(k, "Latarenka", "obrot", [(0, (0, 0, 4)), (18, (0, 0, -4)), (24, (8, 0, 22)), (32, (0, 0, -16)), (40, (0, 0, 10)), (48, (-6, 0, -22)),
                                      (56, (0, 0, 16)), (64, (0, 0, -10)), (76, (4, 0, 8)), (90, (0, 0, 4))])
    _swietliki(k, 90, 1)
    _mrugniecia(k, (18, 46, 54, 80), sk)

    k = p.klip("chod", 24, petla=True)                                  # lot: dwa machnięcia, tułów goni skrzydła
    k.cykl("SkrzydloL", "obrot", (0, 14, 58), czestosc=2, srodek=(0, 0, 62))
    k.cykl("SkrzydloP", "obrot", (0, -14, -58), czestosc=2, srodek=(0, 0, -62))
    k.cykl("Tulow", "przes", (0, 0.13, 0), czestosc=2, srodek=(0, 0.35, 0), faza=0.45)
    k.cykl("Tulow", "obrot", (4, 0, 3), czestosc=1, srodek=(14, 0, 0))
    k.cykl("Glowa", "obrot", (-3, 0, 0), czestosc=2, srodek=(-12, 0, 0), faza=0.3)
    k.cykl("Kapelusz", "przes", (0, 0.05, 0), czestosc=2, srodek=(0, 0.04, 0), faza=0.2)
    k.cykl("Kapelusz", "obrot", (4, 0, 0), czestosc=2, srodek=(-5, 0, 0), faza=0.2)
    k.cykl("Czubek", "obrot", (9, 0, 5), czestosc=2, srodek=(-12, 0, 0), faza=0.05)
    k.cykl("Latarenka", "obrot", (16, 0, 14), czestosc=2, srodek=(-18, 0, 0), faza=-0.1)
    _swietliki(k, 24, 1)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Skrzydlo" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (0, 0, zn * -6)), (f(0.3), (0, 0, zn * 130)), (f(0.38), (0, 0, zn * 40)), (f(0.46), (0, 0, zn * 130)),
                                                 (f(0.54), (0, 0, zn * 50)), (f(0.64), (0, 0, zn * 105)), (f(0.8), (0, 0, zn * 20)), (f(1), (0, 0, 0))])
        _klucze(k, "Kapelusz", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.05, 0)), (f(0.42), (0, 0.05, 0)), (f(0.57), (0, 0.6, 0)), (f(0.7), (0, 0.16, 0)),
                                         (f(0.76), (0, -0.07, 0)), (f(0.86), (0, 0.05, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Kapelusz", "obrot", [(0, (0, 0, 0)), (f(0.57), (0, 0, 12)), (f(0.76), (0, 0, -4)), (f(1), (0, 0, 0))])
        _klucze(k, "Latarenka", "obrot", [(0, (0, 0, 0)), (f(0.3), (0, 0, -30)), (f(0.56), (0, 0, 70)), (f(0.74), (0, 0, -40)), (f(0.87), (0, 0, 20)), (f(1), (0, 0, 0))])
        _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (f(0.2), (0, -0.14, 0)), (f(0.36), (0, 0.08, 0)), (f(0.62), (0, 0, 0)), (f(0.7), (0, -0.18, 0)), (f(0.82), (0, 0.06, 0)), (f(1), (0, 0, 0))])
        _swietliki(k, k.dlugosc, 2)
    _skok(p, "radosc", 36, "Tulow", 1.1, 0.06, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.2, 0.06, dod, glebokosc=1.35)

    # POPIS epicki „Firefly Glow” (72 kl.): zwija się w kulkę i zbiera światło (0–26) → rozkłada skrzydła w górze, kapelusz
    # wyskakuje (kl. 30 = uderzenie 0.42) → zawis z trzepotem → miękkie lądowanie, kapelusz wraca, puszcza oko
    k = p.klip("popis", 72, petla=False)
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (20, (0, -0.03, 0)), (26, (0, -0.05, 0), "liniowo"), (31, (0, 0.8, 0)), (38, (0, 0.92, 0)), (48, (0, 0.82, 0)),
                                  (57, (0, 0, 0), "liniowo"), (60, (0, -0.05, 0)), (64, (0, 0.03, 0)), (72, (0, 0, 0))])
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (20, (4, 0, 0)), (26, (5, 0, 0), "liniowo"), (31, (-14, 0, 0)), (44, (-8, 0, 0)), (58, (5, 0, 0)), (66, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (20, (18, 0, 0)), (26, (20, 0, 0), "liniowo"), (31, (-18, 0, 0)), (46, (-10, 0, 8)), (58, (6, 0, 8)), (64, (0, 0, 12)), (72, (0, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, 0, 0)), (20, (0, -0.2, 0)), (26, (0, -0.24, 0), "liniowo"), (31, (0, 0.08, 0)), (40, (0, 0, 0)), (57, (0, 0, 0)), (60, (0, -0.16, 0)), (66, (0, 0.03, 0)), (72, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "Skrzydlo" + s, "obrot", [(0, (0, 0, 0)), (14, (0, zn * -16, zn * -10)), (26, (0, zn * -24, zn * -14), "liniowo"), (30, (0, 0, zn * 138)), (35, (0, 0, zn * 64)),
                                             (39, (0, 0, zn * 128)), (44, (0, 0, zn * 66)), (48, (0, 0, zn * 118)), (56, (0, 0, zn * 70)), (62, (0, 0, zn * 12)), (72, (0, 0, 0))])
        _klucze(k, "Piorko" + s, "obrot", [(0, (0, 0, 0)), (26, (0, 0, zn * -24)), (33, (0, 0, zn * 30)), (44, (0, 0, zn * 10)), (72, (0, 0, 0))])
    _klucze(k, "Kapelusz", "przes", [(0, (0, 0, 0)), (26, (0, -0.06, 0), "liniowo"), (32, (0, 0.2, 0)), (40, (0, 0.85, 0)), (46, (0, 0.8, 0)), (56, (0, 0.12, 0)), (60, (0, -0.08, 0)),
                                     (65, (0, 0.05, 0)), (72, (0, 0, 0))])
    _klucze(k, "Kapelusz", "obrot", [(0, (0, 0, 0)), (30, (0, 0, 0)), (44, (0, 200, 8)), (57, (0, 360, 0)), (72, (0, 360, 0))])
    _klucze(k, "Czubek", "obrot", [(0, (0, 0, 0)), (26, (0, 0, -14)), (34, (0, 0, 26)), (46, (0, 0, -8)), (60, (0, 0, 14)), (72, (0, 0, 0))])
    _klucze(k, "Latarenka", "obrot", [(0, (0, 0, 0)), (26, (0, 0, 12)), (36, (0, 0, -60)), (46, (0, 0, 46)), (56, (0, 0, -30)), (64, (0, 0, 18)), (72, (0, 0, 0))])
    _swietliki(k, 72, 3)
    _mrugniecia(k, (14, 18, 22, 64), sk)


def klipy_jelonek_gaju(p, sk):
    k = p.klip("spoczynek", 90, petla=True)
    k.cykl("Tulow", "przes", (0, 0.015, 0), czestosc=3)
    k.cykl("Szyja", "obrot", (2.5, 0, 0), czestosc=3, faza=-0.08)
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (16, (2, 0, 0)), (24, (-5, 24, 6)), (44, (-5, 24, 6)), (54, (3, -14, -5)), (74, (3, -14, -5)), (84, (0, 0, 0)), (90, (0, 0, 0))])
    for s, zn in STRONY_:
        a = 30 if s == "L" else 60
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (a - 5, (0, 0, zn * -4)), (a - 1, (0, 0, zn * 26)), (a + 3, (0, 0, zn * -10)), (a + 7, (0, 0, zn * 18)), (a + 13, (0, 0, 0)), (90, (0, 0, 0))])
    _klucze(k, "Ogonek", "obrot", [(0, (0, 0, 0)), (36, (0, 0, 0)), (39, (0, 0, 24)), (42, (0, 0, -24)), (45, (0, 0, 24)), (48, (0, 0, -20)), (52, (0, 0, 0)), (90, (0, 0, 0))])
    k.cykl("Korona", "przes", (0, 0.015, 0), czestosc=3, faza=-0.2)
    _klucze(k, "NogaPrzodL", "obrot", [(0, (0, 0, 0)), (62, (0, 0, 0)), (67, (-26, 0, 0)), (72, (4, 0, 0)), (75, (0, 0, 0)), (90, (0, 0, 0))])   # grzebnięcie kopytkiem
    _mrugniecia(k, (22, 52, 60), sk)

    k = p.klip("chod", 20, petla=True)                                  # podskakujący kłus (stotting — prawdziwy chód jelonków)
    for s, _zn in STRONY_:
        for para, faza in (("Przod", 0.0), ("Tyl", 0.5)):
            fz = faza + (0.0 if s == "L" else 0.5)
            k.cykl("Noga%s%s" % (para, s), "obrot", (38, 0, 0), czestosc=1, faza=fz)
        k.cykl("Ucho" + s, "obrot", (0, 0, 9 if s == "L" else -9), czestosc=2, faza=-0.35, srodek=(0, -14 if s == "L" else 14, 0))
    k.cykl("Tulow", "przes", (0, 0.11, 0), czestosc=2, srodek=(0, 0.1, 0), faza=-0.2)
    k.cykl("Tulow", "obrot", (3, 0, 0), czestosc=2, faza=0.1)
    k.cykl("Szyja", "obrot", (6, 0, 0), czestosc=2, faza=-0.05, srodek=(4, 0, 0))
    k.cykl("Glowa", "obrot", (-5, 0, 0), czestosc=2, faza=-0.12, srodek=(-4, 0, 0))
    k.cykl("Korona", "przes", (0, 0.05, 0), czestosc=2, srodek=(0, 0.04, 0), faza=-0.45)
    k.cykl("Ogonek", "obrot", (18, 0, 10), czestosc=2, faza=-0.3, srodek=(-10, 0, 0))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "NogaPrzod" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (10, 0, 0)), (f(0.42), (-64, 0, 0)), (f(0.6), (-12, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "NogaTyl" + s, "obrot", [(0, (0, 0, 0)), (f(0.2), (-10, 0, 0)), (f(0.42), (52, 0, 0)), (f(0.6), (6, 0, 0)), (f(0.7), (0, 0, 0))])
            _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (f(0.4), (0, 0, zn * 22)), (f(0.58), (0, 0, zn * -30)), (f(0.74), (0, 0, zn * 20)), (f(1), (0, 0, 0))])
        _klucze(k, "Szyja", "obrot", [(0, (0, 0, 0)), (f(0.2), (14, 0, 0)), (f(0.42), (-16, 0, 0)), (f(0.69), (14, 0, 0)), (f(0.82), (-5, 0, 0)), (f(1), (0, 0, 0))])
        _klucze(k, "Korona", "przes", [(0, (0, 0, 0)), (f(0.42), (0, 0.03, 0)), (f(0.57), (0, 0.45, 0)), (f(0.72), (0, 0.1, 0)), (f(0.77), (0, -0.04, 0)), (f(0.87), (0, 0.04, 0)), (f(1), (0, 0, 0))])
    _skok(p, "radosc", 36, "Tulow", 1.0, 0.07, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.2, 0.07, dod, glebokosc=1.6)

    # POPIS legendarny „Crystal Bloom” (84 kl.): opuszcza łeb i zbiera moc w porożu (0–26) → staje dęba (26–44, zawis) →
    # TUPNIĘCIE obu przednich nóg (kl. 47 = uderzenie 0.56) → wgniecenie, odbicie, dumnie uniesiona głowa i potrząśnięcie
    k = p.klip("popis", 84, petla=False)
    _klucze(k, "Tulow", "obrot", [(0, (0, 0, 0)), (18, (7, 0, 0)), (26, (8, 0, 0)), (36, (-38, 0, 0)), (43, (-42, 0, 0), "liniowo"), (47, (5, 0, 0)), (51, (7, 0, 0)), (58, (-3, 0, 0)), (66, (0, 0, 0))])
    _klucze(k, "Tulow", "przes", [(0, (0, 0, 0)), (18, (0, -0.06, 0)), (26, (0, -0.08, 0)), (36, (0, 0.12, 0)), (43, (0, 0.16, 0), "liniowo"), (47, (0, -0.04, 0)), (51, (0, -0.1, 0)), (58, (0, 0.05, 0)), (66, (0, 0, 0))])
    for s, zn in STRONY_:
        _klucze(k, "NogaPrzod" + s, "obrot", [(0, (0, 0, 0)), (18, (-7, 0, 0)), (26, (-8, 0, 0)), (34, (-44, 0, 0)), (39, (-74 if s == "L" else -50, 0, 0)), (43, (-50 if s == "L" else -72, 0, 0), "liniowo"),
                                              (47, (-5, 0, 0)), (51, (-7, 0, 0)), (58, (3, 0, 0)), (66, (0, 0, 0))])
        _klucze(k, "NogaTyl" + s, "obrot", [(0, (0, 0, 0)), (18, (-7, 0, 0)), (26, (-8, 0, 0)), (36, (36, 0, 0)), (43, (40, 0, 0), "liniowo"), (47, (-5, 0, 0)), (51, (-7, 0, 0)), (58, (3, 0, 0)), (66, (0, 0, 0))])
        _klucze(k, "Ucho" + s, "obrot", [(0, (0, 0, 0)), (22, (0, zn * -26, zn * -14)), (38, (0, 0, zn * 24)), (49, (0, 0, zn * -32)), (56, (0, 0, zn * 22)), (64, (0, 0, zn * -8)), (74, (0, 0, 0))])
    _klucze(k, "Szyja", "obrot", [(0, (0, 0, 0)), (18, (26, 0, 0)), (26, (30, 0, 0)), (36, (-10, 0, 0)), (43, (-14, 0, 0), "liniowo"), (47, (18, 0, 0)), (52, (22, 0, 0)), (62, (-12, 0, 0)), (74, (-12, 0, 0)), (84, (0, 0, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (0, 0, 0)), (18, (16, 0, 0)), (26, (18, 0, 0)), (36, (14, 0, 0)), (43, (18, 0, 0)), (50, (8, 0, 0)), (60, (-6, 0, 0)), (64, (-6, 16, 5)), (68, (-6, -16, -5)), (72, (-6, 12, 4)),
                                  (76, (-4, -5, 0)), (84, (0, 0, 0))])
    _klucze(k, "Korona", "przes", [(0, (0, 0, 0)), (43, (0, 0.02, 0)), (48, (0, 0.04, 0)), (54, (0, 0.42, 0)), (61, (0, 0.06, 0)), (64, (0, -0.04, 0)), (68, (0, 0.04, 0)), (74, (0, 0, 0))])
    _klucze(k, "Ogonek", "obrot", [(0, (0, 0, 0)), (26, (30, 0, 0)), (40, (-30, 0, 0)), (50, (30, 0, 0)), (58, (0, 0, 24)), (62, (0, 0, -24)), (66, (0, 0, 20)), (70, (0, 0, -14)), (76, (0, 0, 0))])
    _mrugniecia(k, (12, 16, 20, 62, 70), sk)


STRONY_ = (("L", 1), ("P", -1))
KLIPY = {"zoledziak": klipy_zoledziak, "mchowy_slimak": klipy_mchowy_slimak, "lisciolis": klipy_lisciolis,
         "swietlikowka": klipy_swietlikowka, "jelonek_gaju": klipy_jelonek_gaju}


def zapisz(pety=None, zrodlo="swiat/postacie/pety_lasu_candy.py"):
    for pid, o in (pety or PETY).items():
        b = o["buduj"]()
        obce = {c["kosc"] for c in b.czesci} - {k[0] for k in o["kosci"]}
        if obce:
            raise ValueError("%s: nieznane kości %s" % (pid, obce))
        with open(os.path.join(DANE, pid + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write('{"nazwa": %s, "zrodlo": "%s", "czesci": [\n' % (json.dumps(o["nazwa"]), zrodlo))
            f.write(",\n".join(" " + json.dumps(c, ensure_ascii=False, sort_keys=True) for c in b.czesci))
            f.write("\n]}\n")
        print("%-14s %3d części" % (pid, len(b.czesci)))


if __name__ == "__main__":
    zapisz()
