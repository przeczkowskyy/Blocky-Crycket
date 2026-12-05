# -*- coding: utf-8 -*-
"""Wóz handlarza na placu bazaru — wejście do sklepu za Robuxy (D-202, Paweł 5.12.2026: „zbudujmy go na placu
w wolnym miejscu wedle tego, co kiedyś ustalaliśmy”).

Ustalenia (D-202, [[Okno sklepu Robux (propozycja)]]): drewniany wózek z wyłożonymi towarami, oparte o niego miecze
i tarcze, lada; w ciemnym okienku mrugające ślepia sprzedawcy (widać tylko oczy); przy podejściu komiksowe „Pssst”,
E otwiera okno sklepu. Miejsce: `plac_handlarza` w swiat/miasteczko_bazar/znaczniki.json (agent Karola 30.11:
wolne 14 × 10 st, środek 958,5; 0,3; −672,5, front ku uliczce −Z).

Styl miasteczka (swiat/miasteczko_bazar/styl.py, D-168): proste bryły, czyste kolory, kontur z ciemnych listew
(bez Highlight — limit silnika). Ślepia i źrenice animuje klient src/client/WozHandlarzaClient.client.luau
(nazwy części „Oko L/P”, „Źrenica L/P”, „Lada wozu” są jego stykiem — nie zmieniać bez niego).

    python swiat/woz_handlarza/generuj.py              # zapisuje swiat/woz_handlarza/czesci.json
    python tools/studio_buduj.py swiat/woz_handlarza/czesci.json   # buduje Workspace/WozHandlarza w Studio

Układ lokalny: front (okienko) = +Z, y w górę, środek na ziemi; na placu obrót 180°, więc front patrzy na −Z świata.
"""
import math
import os
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biblioteka.scena import Scena  # noqa: E402

TUTAJ = os.path.dirname(os.path.abspath(__file__))
MIEJSCE = (958.5, 0.36, -672.3)   # wolne_srodek placu handlarza; y = bruk placu
OBROT = (0, 180, 0)

PALETA = {
    "tusz": "2E2022",            # listwy-kontur (jak TUSZ w styl.py)
    "drewno_ciemne": "3E2A22",
    "drewno": "6B4630",
    "drewno_jasne": "A8744A",
    "sliwka": "7A3B6E",          # malowane ściany wozu
    "sliwka_jasna": "9C5590",
    "turkus": "3FA0A0",
    "turkus_ciemny": "2C7C80",
    "zloto": "F2B030",
    "czerwien": "D8452E",
    "krem": "FFF6E0",
    "mrok": "120A18",            # wnętrze okienka
    "slepia": "FFE14A",
    "metal": "C9D3E0",
    "neon_ostrze": "7FE6FF",
    "neon_lampa": "FFB030",
    "neon_gem": "2FF0E0",
    "neon_magia": "B85CFF",
    "blekit": "2659B3",
}


def kolo(s, x, z, strona):
    """Koło wozu (oś wzdłuż Z): ciemna obręcz, jasne drewno, szprychy, złota piasta."""
    r = 1.35
    with s.uklad(pos=(x, r, z)):
        s.walec("Koło obręcz", (0, 0, 0), r + 0.08, 0.42, "tusz", os="z")
        s.walec("Koło", (0, 0, strona * 0.03), r - 0.12, 0.44, "drewno_jasne", os="z")
        s.walec("Koło środek", (0, 0, strona * 0.05), r - 0.45, 0.44, "drewno", os="z")
        for k in (0, 45, 90, 135):
            s.blok("Koło szprycha", (0, 0, strona * 0.25), (2 * r - 0.3, 0.2, 0.1), "drewno_ciemne", rot=(0, 0, k))
        s.walec("Koło piasta", (0, 0, strona * 0.3), 0.32, 0.3, "zloto", os="z")


def miecz(s, nazwa, wys=2.4):
    """Miecz ostrzem w dół, od y = 0 (czubek) w górę; świecąca krawędź jak u przedmiotów Epic."""
    s.blok(nazwa + " ostrze", (0, wys / 2, 0), (0.34, wys, 0.1), "metal", "Metal")
    s.blok(nazwa + " ostrze krawędź", (0, wys / 2, 0.02), (0.1, wys - 0.2, 0.1), "neon_ostrze", "Neon")
    s.klin(nazwa + " ostrze czubek", (0, -0.12, 0), (0.34, 0.25, 0.1), "metal", "Metal", rot=(90, 0, 0))
    s.blok(nazwa + " jelec", (0, wys + 0.09, 0), (1.0, 0.18, 0.2), "zloto", "Metal")
    s.blok(nazwa + " rękojeść", (0, wys + 0.48, 0), (0.16, 0.6, 0.16), "drewno_ciemne")
    s.kula(nazwa + " głowica", (0, wys + 0.86, 0), 0.26, "zloto", "Metal")


def tarcza_okragla(s, nazwa, kolor):
    s.walec(nazwa + " obrys", (0, 0, -0.05), 0.95, 0.16, "tusz", os="z")
    s.walec(nazwa, (0, 0, 0), 0.86, 0.2, kolor, os="z")
    s.blok(nazwa + " pas", (0, 0, 0.1), (1.6, 0.2, 0.06), "zloto", "Metal")
    s.blok(nazwa + " pas", (0, 0, 0.1), (0.2, 1.6, 0.06), "zloto", "Metal")
    s.kula(nazwa + " guz", (0, 0, 0.14), 0.38, "zloto", "Metal")


def buduj(s):
    # --- podwozie i koła
    with s.grupa("Woz"):
        for x in (-3.2, 3.2):
            s.blok("Oś", (x, 1.35, 0), (0.3, 0.3, 5.7), "tusz")
            kolo(s, x, 2.55, 1)
            kolo(s, x, -2.55, -1)
        s.blok("Podwozie", (0, 2.15, 0), (9.4, 0.5, 4.4), "drewno_ciemne")
        # nadwozie: malowana skrzynia ze śliwkowymi ścianami i ciemnymi listwami-konturem
        s.blok("Ściana wozu", (0, 4.3, 0), (8.8, 3.8, 4.2), "sliwka")
        for sx in (-1, 1):
            for sz in (-1, 1):
                s.blok("Listwa narożna", (sx * 4.42, 4.3, sz * 2.12), (0.36, 3.9, 0.36), "tusz")
        s.blok("Listwa dolna", (0, 2.5, 0), (9.0, 0.3, 4.44), "tusz")
        s.blok("Listwa górna", (0, 6.2, 0), (9.0, 0.3, 4.44), "tusz")
        # złote romby po bokach okienka
        for x in (-3.75, 3.75):
            s.blok("Romb", (x, 4.4, 2.13), (0.5, 0.5, 0.08), "zloto", "Metal", rot=(0, 0, 45))
            s.blok("Romb obrys", (x, 4.4, 2.11), (0.66, 0.66, 0.06), "tusz", rot=(0, 0, 45))
        # tył i boki: malowane pasy
        s.blok("Pas boczny", (0, 3.1, -2.13), (8.4, 0.25, 0.06), "zloto", "Metal")
        for x in (-4.42, 4.42):
            s.blok("Pas boczny", (x + (0.03 if x > 0 else -0.03), 3.1, 0), (0.06, 0.25, 3.8), "zloto", "Metal")

        # --- okienko z mrokiem i ślepiami
        s.blok("Okno mrok", (0, 4.45, 2.14), (3.2, 2.1, 0.1), "mrok")
        s.ramka("Okno rama", (0, 4.45, 2.2), 3.2, 2.1, "drewno_ciemne", grub=0.3, gleb=0.35)
        s.blok("Okno parapet", (0, 3.27, 2.3), (3.9, 0.18, 0.5), "tusz")
        with s.cechy(kolizja=False):
            for nazwa, x in (("L", -0.55), ("P", 0.55)):
                s.blok("Oko " + nazwa, (x, 4.6, 2.2), (0.5, 0.28, 0.05), "slepia", "Neon",
                       rot=(0, 0, 10 if nazwa == "L" else -10))
                s.blok("Źrenica " + nazwa, (x, 4.6, 2.24), (0.13, 0.17, 0.04), "mrok")
        # okiennice otwarte na boki
        for zn in (-1, 1):
            with s.uklad(pos=(zn * 1.95, 4.45, 2.25), obrot=(0, zn * 35, 0)):
                s.blok("Okiennica", (zn * 0.8, 0, 0.2), (1.5, 2.2, 0.14), "turkus")
                s.blok("Okiennica listwa", (zn * 0.8, 0, 0.29), (1.2, 0.16, 0.05), "turkus_ciemny")
                s.blok("Okiennica listwa", (zn * 0.8, 0.6, 0.29), (1.2, 0.16, 0.05), "turkus_ciemny")
                s.blok("Okiennica listwa", (zn * 0.8, -0.6, 0.29), (1.2, 0.16, 0.05), "turkus_ciemny")

        # --- lada pod okienkiem (styk klienta: „Lada wozu”) z towarami
        s.blok("Lada wozu", (0, 3.2, 2.72), (4.3, 0.26, 1.1), "drewno_jasne", "Wood")
        s.blok("Lada kant", (0, 3.2, 3.29), (4.4, 0.3, 0.1), "tusz")
        for x in (-1.8, 1.8):
            s.klin("Lada wspornik", (x, 2.75, 2.55), (0.25, 0.65, 0.7), "drewno_ciemne", rot=(180, 0, 0))
        with s.cechy(kolizja=False):
            y = 3.33
            for x, kol in ((-1.5, "czerwien"), (-1.05, "blekit")):
                s.walec("Mikstura", (x, y + 0.25, 2.75), 0.21, 0.5, kol, "Glass")
                s.walec("Mikstura szyjka", (x, y + 0.6, 2.75), 0.08, 0.22, "krem")
                s.walec("Mikstura korek", (x, y + 0.76, 2.75), 0.1, 0.1, "drewno")
            s.blok("Szkatułka", (0.05, y + 0.22, 2.75), (0.75, 0.44, 0.5), "drewno", "Wood")
            s.blok("Szkatułka okucie", (0.05, y + 0.46, 2.75), (0.8, 0.1, 0.55), "zloto", "Metal")
            s.kula("Kryształ", (0.85, y + 0.2, 2.8), 0.4, "neon_gem", "Neon")
            s.kula("Kryształ", (1.18, y + 0.15, 2.65), 0.3, "neon_magia", "Neon")
            for i in range(4):
                s.walec("Moneta", (1.65, y + 0.05 + i * 0.09, 2.8), 0.24, 0.08, "zloto", "Metal")
            s.walec("Moneta", (1.4, y + 0.05, 2.98), 0.24, 0.08, "zloto", "Metal", rot=(70, 0, 0))

        # --- markiza w pasy nad okienkiem
        with s.cechy(kolizja=False):
            with s.uklad(pos=(0, 6.0, 2.9), obrot=(22, 0, 0)):
                for i in range(6):
                    x = -2.25 + i * 0.9
                    s.blok("markiza pas", (x, 0, 0), (0.9, 0.12, 1.7), "czerwien" if i % 2 == 0 else "krem", "Fabric")
                s.blok("markiza obrys", (0, -0.1, 0), (5.5, 0.08, 1.8), "tusz")
                for i in range(6):
                    x = -2.25 + i * 0.9
                    s.klin("markiza ząbek", (x, -0.18, 0.95), (0.9, 0.36, 0.2), "czerwien" if i % 2 == 0 else "krem",
                           "Fabric", rot=(0, 180, 0))

        # --- dach beczkowy z desek (turkus) i półkoliste szczyty
        R, Y0 = 2.4, 6.15
        kroki = 9
        for i in range(kroki):
            a = -80 + i * 160 / (kroki - 1)
            ar = math.radians(a)
            pos = (0, Y0 + R * math.cos(ar), R * math.sin(ar))
            s.blok("Dach deska", pos, (9.7, 0.32, 1.0), "turkus" if i % 2 == 0 else "turkus_ciemny", "Wood", rot=(a, 0, 0))
        s.blok("Dach kalenica", (0, Y0 + R + 0.22, 0), (9.9, 0.2, 0.5), "zloto", "Metal")
        # półkoliste szczyty: dolna połowa koła chowa się w ścianie wozu (ten sam kolor)
        for x in (-4.45, 4.45):
            s.walec("Szczyt", (x, Y0, 0), 2.12, 0.16, "sliwka", os="x")
            s.kula("Szczyt gwiazda", (x + (0.12 if x > 0 else -0.12), Y0 + 1.1, 0), 0.45, "zloto", "Metal")
        s.walec("Komin", (2.8, 8.7, -0.7), 0.2, 1.2, "tusz")
        s.walec("Komin daszek", (2.8, 9.35, -0.7), 0.32, 0.12, "tusz")

        # --- latarnia na rogu
        with s.cechy(kolizja=False):
            s.belka("Latarnia ramię", (4.45, 6.0, 2.2), (5.2, 6.0, 2.7), 0.14, "tusz")
            s.blok("Latarnia uchwyt", (5.2, 5.75, 2.7), (0.08, 0.5, 0.08), "tusz")
            s.blok("Lampa daszek", (5.2, 5.45, 2.7), (0.5, 0.1, 0.5), "tusz")
            s.kula("Lampa", (5.2, 5.15, 2.7), 0.45, "neon_lampa", "Neon")

        # --- dyszel (wóz bez konia: dyszel opuszczony na ziemię)
        for z in (-0.7, 0.7):
            s.belka("Dyszel", (4.7, 2.0, z), (6.6, 0.3, z * 0.5), 0.24, "drewno_ciemne")
        s.blok("Dyszel poprzeczka", (6.4, 0.42, 0), (0.24, 0.2, 1.1), "drewno_ciemne")

    # --- beczka z mieczami (przód, lewo) i tarcze o skrzynię (przód, prawo)
    with s.grupa("Towary"):
        with s.uklad(pos=(-5.55, 0, 2.3)):
            s.walec("Beczka", (0, 0.6, 0), 0.62, 1.2, "drewno", "Wood")
            for y in (0.2, 1.0):
                s.walec("Beczka obręcz", (0, y, 0), 0.65, 0.12, "tusz")
            for i, (dx, dz, rz, rx) in enumerate(((-0.2, 0.1, 8, -6), (0.15, -0.15, -10, 5), (0.25, 0.25, 4, 12))):
                with s.uklad(pos=(dx, 0.35, dz), obrot=(rx, 0, rz)):
                    miecz(s, "Miecz", 1.7 + 0.15 * i)
        with s.uklad(pos=(5.4, 0, 2.6), obrot=(0, -20, 0)):
            s.blok("Skrzynia", (0, 0.5, 0), (1.3, 1.0, 1.0), "drewno_jasne", "Wood")
            s.blok("Skrzynia listwa", (0, 0.5, 0.51), (1.3, 0.16, 0.04), "tusz")
            s.blok("Skrzynia listwa", (-0.6, 0.5, 0.51), (0.12, 1.0, 0.04), "tusz")
            s.blok("Skrzynia listwa", (0.6, 0.5, 0.51), (0.12, 1.0, 0.04), "tusz")
            with s.uklad(pos=(-0.15, 0.95, 0.75), obrot=(-18, 0, 6)):
                tarcza_okragla(s, "Tarcza", "czerwien")
            with s.uklad(pos=(0.95, 0.95, 0.35), obrot=(-14, -35, -8)):
                s.blok("Tarcza latawiec obrys", (0, 0, -0.05), (1.25, 1.7, 0.14), "tusz")
                s.blok("Tarcza latawiec", (0, 0.05, 0), (1.05, 1.5, 0.2), "blekit")
                s.blok("Tarcza latawiec pas", (0, 0.05, 0.11), (0.22, 1.5, 0.05), "zloto", "Metal")
                s.klin("Tarcza latawiec spód", (0, -0.95, 0), (1.05, 0.5, 0.2), "blekit", rot=(0, 0, 180))
        # miecz oparty o koło
        with s.uklad(pos=(-2.25, 0, 3.05), obrot=(-10, 0, -16)):
            miecz(s, "Miecz", 2.0)


def main():
    s = Scena("Workspace/WozHandlarza", paleta=PALETA)
    with s.uklad(pos=MIEJSCE, obrot=OBROT):
        buduj(s)
    sciezka = os.path.join(TUTAJ, "czesci.json")
    s.zapisz(sciezka)
    print("zapisano", sciezka, "części:", len(s.czesci))


if __name__ == "__main__":
    main()
