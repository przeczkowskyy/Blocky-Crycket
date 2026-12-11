# -*- coding: utf-8 -*-
"""Wnętrza kuźni i sklepu maga w stylu Candy Sky ze scenek Pawła (11.12.2026).

Paweł (wiadomość z 11.12, Karol: „Dostosuj się do wiadomości od Pawła”): „wystrój ze scenek swiat/enchant_candy/generuj.py
i swiat/kucie_candy/generuj.py […] wstaw do budynków SklepMagiczny i Kuznia w MiasteczkoBazar, w Twoim generatorze
miasteczka, żeby przetrwało przebudowy. Tylko rekwizyty: piec, kowadło, półki, mikstury, księgi, beczki. Nie przesuwaj
ścian scenki — scena kuźni jest szersza niż budynek”; „mają działać: NPC, punkty E, kamery scenek, niewidzialne ściany”.

Jak: rekwizyty budują funkcje Pawła (bez zmian w jego plikach) w osobnej scenie z jego paletą; potem całe grupy
przenoszę do budynku — każda grupa ma swoje miejsce (przesunięcie, w kuźni piec ×0,8, bo budynek ma 17,6 st wnętrza,
a scena 32 st). Kształty, kolory, kontur tuszem i kreski zostają jak w scenkach. Grupy w mapie: <Budynek>/Candy/…
(styl jasny miasteczka ich nie przekolorowuje i nie dokłada konturu: „Candy” w bez_zmian w styl_jasny.json
i w POMIN_GRUPY w kontur_jasny.py).

Kuźnia: piec z łukiem, ogniem i kominem do stropu z tyłu po prawej, warsztat i deska z narzędziami z tyłu po lewej,
miecze pod tylną ścianą za kowalem, wiadro z węglem, beczka z wodą, skrzynia z rudą z przodu po prawej; kowadło Pawła
w miejscu dawnego (KOWADLO budynku) z blatem 2,6 st nad podłogą (test 4b kowala: młot z klipu trafia w blat), części
nazwane jak dotąd tam, gdzie czyta je pakiet kowala („Kowadło”, „Kowadło blat”, „Palenisko”, „Żar”, „Komin”, „Beczka”;
„Sztaba” stawia kuznia.py). Sklep maga: przy tylnej ścianie trzy rzędy półek Pawła (lewe z miksturami, prawe z księgami,
zwojami i miksturami; przerwa nad magiem), świecznik na lewym końcu lady (środek lady wolny na krąg run scenki), dzban
ze zwojami, beczka z jabłkami i skrzynia przy ścianach — poza drogą od wejścia do lady.
"""
import math
import os
import random
import sys

_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biblioteka.scena import Scena  # noqa: E402
from swiat.enchant_candy import generuj as GE  # noqa: E402  (pliki Pawła — tylko wywołania, bez zmian)
from swiat.kucie_candy import generuj as GK  # noqa: E402

SUFIT = 13.5                    # spód stropu parteru skorupy (kuznia.py: komin do stropu)
BLAT_KOWADLA = 2.6              # wierzch blatu nad podłogą warsztatu (test 4b; u Pawła 2,5)

# grupa sceny kuźni Pawła → (skala, punkt w scenie, punkt w budynku (x, z)); y = podłoga warsztatu
KUZNIA = {
    "Piec": (0.8, (8.6, -5.0), (5.2, -7.2)),
    "Plomienie": (0.8, (8.6, -5.0), (5.2, -7.2)),
    "Warsztat": (1.0, (-8.6, -4.6), (-5.0, -7.5)),
    "Narzedzia": (1.0, (-8.4, -6.6), (-4.8, -8.4)),
    "Beczki": (1.0, (-7.6, 0.4), (-6.8, -3.4)),
    "Beczka": (1.0, (-7.6, 0.4), (-6.8, -3.4)),
    "Wiadro": (1.0, (4.6, -2.2), (3.2, -4.4)),
    "Miecze": (1.0, (13.7, -6.3), (0.3, -8.1)),
    "Skrzynie": (1.0, (10.6, 3.4), (6.4, 1.0)),
    "Inne": (1.0, (10.6, 3.4), (6.4, 1.0)),                # ruda w skrzyni (bez grupy w scenie)
}
NAZWY_KOWADLA = {"Blat lico": "Kowadło blat", "Blat kowadła": "Kowadło"}


def _przenies(s, t, wybierz, nazwy=None, kolizja=None):
    """Części sceny t → scena s (w bieżącym układzie s). wybierz(grupa, wiersz) → (grupa w s, pos, size) albo None
    (pomiń). nazwy: zmiana nazw części. kolizja(grupa) → True wymusza kolizję (półki nad głową: kamera gracza
    zatrzymuje się tylko na częściach z kolizją). Zwraca liczbę przeniesionych części."""
    n = 0
    for c in t.czesci:
        g = t.grupy[c[1]][len(t.korzen) + 1:]
        w = wybierz(g, c)
        if w is None:
            continue
        gc, pos, size = w
        size = tuple(max(0.05, v) for v in size)              # sprawdz.py: część < 0,05 to błąd (piec ×0,8)
        cechy = c[15] if len(c) > 15 else 0
        koliz = not cechy & 1 or bool(kolizja and kolizja(g))
        with s.grupa(gc), s.cechy(kolizja=koliz, cien=not cechy & 2):
            s.dodaj(c[0], (nazwy or {}).get(c[14], c[14]), pos, size, c[11], t.materialy[c[12]],
                    rot=tuple(math.degrees(v) for v in c[5:8]), alfa=c[13])
        n += 1
    return n


def _przesun(k, z_, na, y0):
    """Punkt sceny z_ (x, z) → punkt budynku na (x, z), skala k wokół z_, podłoga sceny (y = 0) → y0."""
    def f(c):
        p = ((c[2] - z_[0]) * k + na[0], c[3] * k + y0, (c[4] - z_[1]) * k + na[1])
        return p, (c[8] * k, c[9] * k, c[10] * k)
    return f


def kuznia(s, podloga, kowadlo, budynek="Kuznia"):
    """Rekwizyty kuźni Pawła w budynku kuźni bazaru. podloga = wierzch podłogi warsztatu (y), kowadlo = (x, z) środka
    kowadła w układzie budynku. Zwraca liczbę części."""
    t = Scena("Workspace/Tmp", paleta=GK.PALETA)
    rnd = random.Random(11)
    stary = GK.BLAT_KOWADLA
    GK.BLAT_KOWADLA = BLAT_KOWADLA                       # kowadlo() czyta wysokość blatu z modułu
    try:
        GK.stojak_narzedzi(t)
        GK.piec(t, rnd)
        GK.kowadlo(t)
        GK.rekwizyty(t, rnd)
    finally:
        GK.BLAT_KOWADLA = stary
    f_kow = _przesun(1.0, GK.KOWADLO, kowadlo, podloga)

    def wybierz(g, c):
        if g == "Kowadlo":                                  # obok „Sztaby” (ScenkaKowala: Kuznia/Kowadlo/Sztaba)
            return (budynek + "/Kowadlo/Candy",) + f_kow(c)
        if g not in KUZNIA:
            return None
        k, z_, na = KUZNIA[g]
        pos, size = _przesun(k, z_, na, podloga)(c)
        if g == "Piec" and c[14] == "Komin":                # komin pieca do stropu (piec ×0,8 kończy się niżej)
            dol = pos[1] - size[1] / 2.0
            pos, size = (pos[0], (dol + SUFIT) / 2.0, pos[2]), (size[0], SUFIT - dol, size[2])
        return budynek + "/Candy/" + g, pos, size
    return _przenies(s, t, wybierz, NAZWY_KOWADLA)


def sklep_maga(s, y, lada, zb, x_sciany, budynek="SklepMagiczny"):
    """Rekwizyty sceny enchantu Pawła w sklepie maga. y = posadzka, lada = (x, z, wierzch blatu) środka lady,
    zb = lico tylnej ściany (z), x_sciany = |x| lica ścian bocznych. Zwraca liczbę części."""
    bx, bz, yb = lada
    n = 0
    # półki: trzy rzędy jak w scence (5,2 / 7,8 / 10,4 nad podłogą), lewe z miksturami, prawe mieszane, nad magiem przerwa
    t = Scena("Workspace/Tmp", paleta=GE.PALETA)
    rnd = random.Random(9)
    x0 = -(x_sciany - 0.4)
    x1 = bx + (bx - x0)                                  # symetrycznie względem maga
    for h in (5.2, 7.8, 10.4):
        GE.polka(t, rnd, x0, bx - 1.8, y + h, zb, "eliksiry")
        GE.polka(t, rnd, bx + 1.8, x1, y + h, zb, "mieszane")
    n += _przenies(s, t, lambda g, c: (budynek + "/Candy/" + g, (c[2], c[3], c[4]), (c[8], c[9], c[10])),
                   kolizja=lambda g: g in ("Eliksiry", "Ksiegi", "Zwoje"))
    # świecznik, dzban ze zwojami, beczka z jabłkami i skrzynia — ze sceny Pawła (ten sam los co w podglądzie)
    t = Scena("Workspace/Tmp", paleta=GE.PALETA)
    GE.scena(t)
    yb_p = 3.84                                          # wierzch lady w scenie Pawła
    na_ladzie = _przesun(1.0, (-7.5, 0.15), (bx - 3.1, bz + 0.05), yb - yb_p)
    dzban = _przesun(1.0, (-8.6, 4.2), (-(x_sciany - 1.9), bz + 3.2), y)
    beczka = _przesun(1.0, (11.6, 3.2), (x_sciany - 1.9, bz + 5.4), y)
    skrzynia = _przesun(1.0, (-12.0, 1.0), (-(x_sciany - 1.6), bz + 7.2), y)

    def wybierz(g, c):
        if g == "NaLadzie" and c[14] in ("Świeca", "Płomień", "Świecznik"):
            return (budynek + "/Candy/Lada",) + na_ladzie(c)
        if g == "Dzban" or (g == "Zwoje" and math.hypot(c[2] + 8.6, c[4] - 4.2) < 2.6 and c[3] > 2.0):
            return (budynek + "/Candy/Dzban",) + dzban(c)
        if g == "Beczki":
            return (budynek + "/Candy/Beczki",) + beczka(c)
        if g == "Skrzynie":
            return (budynek + "/Candy/Skrzynie",) + skrzynia(c)
        return None
    n += _przenies(s, t, wybierz)
    return n
