# -*- coding: utf-8 -*-
"""Kontekst generatora Gór-pasa: paleta, układ, oś Szlaku, wysokości tarasów, pilnowanie wolnych miejsc.

Układ jak wszystkie pasy: u wzdłuż, v w poprzek (v > 0 po prawej ręce idącego do bramy), świat = (1100 + u; y; −700 + v).
Moduły budują w `s.uklad(pos=(X0, 0, Z0))`, więc w kodzie x = u, z = v. `o` = u − U0 (odległość od bramy do Gór).

JĘZYK GÓR (D-314, D-315; opis: swiat/gory_potwory/README.md): skała, nie budowla — poszarpane głazy z obróconych
bloków, turnie z krzywym czubkiem (kliny narożne), warstwy łupka, mech, śnieg tylko jako czapy i w ostatnich strefach.
Nic stąd nie korzysta z brył ani układów Pustyni (walców-tortów, mes, zagród-koniczyn, lukru, pralinek).
"""
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.gory_pas import plan as plan_gor  # noqa: E402

U0, X0, Z0, KONTENER = plan_gor.U0, plan_gor.X0, plan_gor.Z0, plan_gor.KONTENER
U_MIN, U_MAX = U0 + 2.0, U0 + 972.0
Y_MIN = -30.0         # kłęby morza chmur sięgają głębiej niż ściana urwiska
POLE = 36.0            # połowa pola gry
SCIANA_V = 38.0        # niewidzialna ściana
KRAWEDZ = 40.0         # prawa krawędź płyty (urwisko)
CHMURY_Y = -7.0        # wierzch płyty morza chmur
URWISKO_Y = -14.0      # dokąd schodzi ściana urwiska
PLAC_R, PLAC_WYS = 12.0, 1.6
SZLAK_SZER = 7.5

try:                                                     # paleta potworów Gór — jedno źródło barw granitu, mchu i brązu
    from swiat.gory_potwory.granit import GRANIT
except Exception:                                        # plik bywa w trakcie edycji przez inną sesję — kopia z 20.12.2026
    GRANIT = {"granit": "77738F", "granit_jasny": "A19DBE", "granit_ciemny": "4F4B66", "bazalt": "33303F",
              "snieg": "F4F8FF", "snieg_cien": "C9DDF2", "mech": "4C7745", "mech_jasny": "7CAA5E", "mech_ciemny": "355539",
              "braz": "D0902C", "braz_ciemny": "8C5B1F", "drewno": "6E4C36", "drewno_jasne": "93694A",
              "lod": "6CCBFF", "lod_jasny": "E2F7FF", "sznur": "D8452E"}

PALETA = {("gr_" + k): v for k, v in GRANIT.items()}
PALETA.update({
    # grunt stref (każda strefa własny kolor). To są kolory PROJEKTU; generuj.py na końcu dosyca je pod światło gry (swiatlo.py)
    "go_laka": "8ED16E", "go_laka_cien": "74BC5E", "go_laka_jasna": "A8DE80", "go_ubita": "D8C08F", "go_ubita_cien": "C2A776",
    "go_murawa": "A2D398", "go_murawa_cien": "87C287", "go_murawa_krag": "93C9A6", "go_murawa_krag_cien": "7DB894",
    "go_piarg": "B3ADD0", "go_piarg_cien": "9B95C0", "go_piarg_jasny": "C9C4E2",
    "go_lupek": "ADBDE8", "go_lupek_cien": "93A5DA", "go_lupek_jasny": "C6D2F0", "go_snieg_grunt": "CFE3F8", "go_snieg": "F4F8FF", "go_snieg_cien": "C9DDF2",
    "go_plyta": "8B86B5", "go_plyta_jasna": "A9A4CF", "go_lod_grunt": "A9DBF7",
    # podłogi zagród i areny — mają kontrastować z potworem, który na nich stoi (szkic 2)
    "go_wybieg": "E0C592", "go_wybieg_cien": "C9A973", "go_darn": "6CC06A", "go_darn_cien": "58AB5E", "go_ziemia": "D9B184",
    "go_ziemia_cien": "B98F62", "go_firn": "EEF4FC", "go_firn_cien": "D3E1F6", "go_lod_ciemny_grunt": "8AA2DC",
    "go_lod_ciemny_grunt_cien": "6F88CB", "go_arena": "E6DFF4", "go_arena_cien": "CDC3E9",
    # Wietrzna Przełęcz: ciemniejsza ściana i plamy koloru
    "go_skala_przel": "9690C2", "go_skala_przel_cien": "827CAE", "go_porost_ochra": "C2A56C", "go_porost_rdza": "B3856C",
    "go_porost_zielony": "9AAB8C",   # stonowane: po dosyceniu ochra, rdza i szarozielony, nie neon
    # Szlak Dzwonków
    "go_szlak": "F3E9D2", "go_szlak_plyta": "FFF7E6", "go_szlak_obrzeze": "C9B88F", "go_szlak_obrzeze_ciemne": "77738F",
    # skała kulis: jaśniejsza od potworów (granit 77738F), żeby potwór odcinał się od ściany
    "go_skala": "ABA5CF", "go_skala_cien": "8E88B8", "go_skala_jasna": "C4BFE2", "go_lupek_warstwa": "6F6A96",
    "go_skala_dal": "C9C6E6", "go_skala_dal_cien": "B4B0DA",
    # rośliny
    "go_igly": "3F8F5A", "go_igly_jasne": "57A96A", "go_igly_ciemne": "2F7350", "go_kosowka": "3E7F4C", "go_kosowka_jasna": "5C9C58",
    "go_wrzos": "B88BE0", "go_wrzos_jasny": "D2B0F0", "go_szarotka": "FFFDF2", "go_zolty": "FFD34D",
    # obóz, szałasy, drewno
    "go_dach": "E5584B", "go_dach_cien": "C2423A", "go_bal": "9A6C48", "go_bal_jasny": "BD8E62", "go_bal_ciemny": "6E4C36",
    "go_siano": "F6E9C8", "go_siano_pas": "F3B6C8", "go_ogien": "FFB347", "go_wagonik": "E5584B", "go_krem": "FFF3DC",
    # woda, lód, chmury
    "go_woda": "7FD0F2", "go_woda_jasna": "C8EEFF", "go_dno": "6FA6C8", "go_lod": "8FD8FF", "go_lod_ciemny": "5FB4EC",
    "go_chmura": "FFFFFF", "go_chmura_cien": "E3EEFB", "go_jama": "5A3F38", "go_jaskinia": "3E4A7A", "go_jaskinia_glab": "2C3560",
    # chorągiewki jak cukierki
    "go_f1": "FF8FC0", "go_f2": "FFD34D", "go_f3": "B48CFF", "go_f4": "FFFFFF", "go_f5": "FF7A5C", "go_f6": "7FD3FF",
})
FLAGI = ["go_f1", "go_f2", "go_f3", "go_f4", "go_f5", "go_f6"]
SKALY = ["go_skala", "go_skala", "go_skala_cien", "go_skala_jasna"]

# wysokości trzech tarasów lewej ściany w środku każdej strefy: (o, taras 1, taras 2, taras 3)
TARASY = [(0, 7, 17, 29), (36, 7, 17, 29), (178, 8, 20, 33), (390, 10, 23, 37), (500, 17, 28, 40), (598, 19, 31, 44),
          (700, 16, 31, 46), (760, 15, 32, 48), (830, 10, 26, 46), (900, 10, 26, 48), (940, 12, 25, 44), (972, 12, 25, 44)]
GRUNT = {"oboz": "go_laka", "hala": "go_laka", "nory": "go_murawa", "przelecz": "go_lupek", "polka": "go_snieg_grunt",
         "krag": "go_murawa_krag", "brama": "go_lod_grunt"}
# granice płyt gruntu (o): strefy stykają się w przejściach; potok i szczelina to przerwy w płycie
PLYTY = [("oboz", 3, 76), ("hala", 76, 278), ("nory", 290, 494), ("przelecz", 494, 697), ("polka", 707, 818),
         ("krag", 818, 926), ("brama", 926, 972)]
POTOK = (278.0, 290.0)
SZCZELINA = (697.0, 707.0)


def U(o):
    return U0 + o


def lerp(a, b, t):
    return a + (b - a) * t


class Gory:
    def __init__(self, ziarno, P):
        self.P = P
        self.rnd = random.Random(ziarno)
        self.X0, self.Z0 = X0, Z0
        self.wezly = [tuple(w) for st in P["strefy"] for w in st["trasa"]]
        st = P["straznik"]
        self.wezly.append(tuple(st["miejsce"]))
        self.wezly.append(tuple(st["arena"]["srodek"]))
        self.zajete = []                                   # (u, v, r) — duże rzeczy już postawione

    def os(self, u):
        return plan_gor.os_szlaku(u)

    def strefa(self, u):
        o = u - U0
        for sid, a, b in PLYTY:
            if a <= o < b:
                return sid
        if POTOK[0] <= o < POTOK[1]:
            return "hala"
        if SZCZELINA[0] <= o < SZCZELINA[1]:
            return "przelecz"
        return "oboz" if o < 2 else "brama"

    def tarasy(self, u):
        """Wysokości wierzchów trzech tarasów lewej ściany dla danego u (gładko między strefami)."""
        o = min(max(u - U0, 0.0), 972.0)
        for a, b in zip(TARASY, TARASY[1:]):
            if a[0] <= o <= b[0]:
                t = (o - a[0]) / float(b[0] - a[0])
                t = (1 - math.cos(math.pi * t)) / 2.0
                return tuple(lerp(a[i], b[i], t) for i in (1, 2, 3))
        return TARASY[-1][1:]

    def od_wezla(self, u, v):
        return min(math.hypot(u - a, v - b) for a, b in self.wezly)

    def wolne(self, u, v, r=0.0, wys=3.0, od_szlaku=5.2, pole=True):
        """Czy w (u, v) może stanąć rzecz o promieniu r i wysokości wys: poza Szlakiem, placami walki (r 12 od węzłów,
        gdy wyższa niż 1,6), korytem potoku, szczeliną, zajętymi miejscami i — gdy pole=True — w polu gry."""
        o = u - U0
        if pole and abs(v) > POLE - r - 0.3:
            return False
        if abs(v - self.os(u)) < od_szlaku + r:
            return False
        if wys > PLAC_WYS and self.od_wezla(u, v) < PLAC_R + r + 0.4:
            return False
        if POTOK[0] - 2 - r < o < POTOK[1] + 2 + r or SZCZELINA[0] - 3.5 - r < o < SZCZELINA[1] + 3.5 + r:
            return False
        for a, b, c in self.zajete:
            if math.hypot(u - a, v - b) < c + r:
                return False
        return True

    def zajmij(self, u, v, r):
        self.zajete.append((u, v, r))
