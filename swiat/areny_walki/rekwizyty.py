# -*- coding: utf-8 -*-
"""Rodziny rekwizytów aren walki z klocków (układ SCENY walki, pos = podstawa na ziemi, ry = obrót wokół pionu).

Bierzemy bez zmian rodziny z map biomów (tylko import): drzewa, grzyby, krzaki i skały lasu (swiat/biom_las/rosliny.py,
skaly.py, detale.py), rośliny Bagna (swiat/bagno_pas/rosliny.py), rekwizyty miasteczka (swiat/krzywe_miasteczko/zestaw.py).
Własne są rzeczy, których mapy nie mają: olbrzymie pnie polany, korony nad polaną, smugi światła, pomost-plac Bagna,
chatki na palach i wieża w wersji tła, manekiny, tarcze, stojaki, bele, trybuna, namiot, domki i mury miasteczka w
wersji tła oraz dalekie sylwety (wzgórza, korony, dachy, zamek) w kolorach jaśniejących ku mgle.

Każda rodzina zwraca (wysokość, promień na ziemi) — generator liczy z nich pierwsze miejsce poza wolną przestrzenią
kamer, a ostatnie słowo ma kontrola na punktach części (generuj.Budowa.postaw).
Kolizji arena nie potrzebuje (nikt po niej nie chodzi — aktorzy to lokalne klony): generator wyłącza ją wszystkim
częściom na końcu, więc cechy kolizji z rodzin map nie mają tu znaczenia.
"""
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biom_las import detale as det_lasu  # noqa: E402
from swiat.biom_las import rosliny as ros_lasu  # noqa: E402
from swiat.biom_las import skaly  # noqa: E402
from swiat.biom_las.paleta import PALETA as PALETA_LASU  # noqa: E402
from swiat.bagno_pas import rosliny as ros_bagna  # noqa: E402
from swiat.bagno_pas.kontekst import KOLORY_BAGNA  # noqa: E402
from swiat.bagno_pas.miejsca import palma, roslina_dzungli  # noqa: E402,F401
from swiat.dzungla_pas import rosliny as ros_dzungli  # noqa: E402  (rośliny mapy Dżungli — tylko import)
from swiat.dzungla_pas.kontekst import KOLORY_DZUNGLI  # noqa: E402
from swiat.krzywe_miasteczko import zestaw  # noqa: E402
from swiat.krzywe_miasteczko.paleta import cien  # noqa: E402
from swiat.pustynia_pas import miejsca as mie_pustyni  # noqa: E402  (obelisk, posąg kota, kolumna, dzban, namiot — tylko import)
from swiat.pustynia_pas import rosliny as ros_pustyni  # noqa: E402  (palmy, kaktusy, wydmy-bezy, mesy-torty — tylko import)
from swiat.pustynia_pas import struktury as str_pustyni  # noqa: E402  (piramida Candy, mesy A–E — tylko import)
from swiat.pustynia_pas.kontekst import KOLORY_PUSTYNI  # noqa: E402
from swiat.krzywe_miasteczko.zestaw import lamana  # noqa: E402
from swiat.gory_pas import bryly as bry_gor  # noqa: E402  (głazy, turnie, świerki, szałas, dzwony mapy Gór — tylko import)
from swiat.gory_pas.kontekst import FLAGI as FLAGI_GOR, PALETA as PALETA_GOR  # noqa: E402

# paleta aren: paleta lasu (z miasteczkiem) + Bagno + kilka kolorów aren (tylko nowe klucze)
KOLORY_AREN = {
    "arena_ziemia": "BE9363",       # ubita, nasłoneczniona ziemia polany (plac lasu; Studio 17.11: było A9805A — szaro)
    "arena_ziemia_jasna": "D9B27E",
    "arena_slonce": "8FC04A",       # nasłoneczniona trawa wokół placu
    "arena_promien": "FFF1B8",      # smuga światła (Neon, półprzezroczysta)
    "arena_piasek": "E6C489",       # piasek placu ćwiczeń
    "arena_piasek_ciemny": "C9A56E",
    "arena_kreda": "FFF8EC",        # kredowe linie placu ćwiczeń
    "arena_sloma": "E8C35A",        # słoma manekinów i bel
    "arena_sloma_ciemna": "C49A3A",
    "arena_worek": "D9C29A",        # worek manekina
    "arena_mgla_las": "C9DDC4",     # daleka sylweta lasu w mgle (najjaśniejsza)
    "arena_mgla_bagno": "AEB9A6",
    "arena_mgla_miasto": "E7D9C2",
    "arena_wzgorze_las": "7FA77F",
    "arena_wzgorze_bagno": "6F7D66",
    "arena_wzgorze_miasto": "9DBB7A",
    "arena_dach_daleki": "C98A6E",
    # Dżungla (paleta z PLAN_BIOMOW i makiety krain: grunt 2FA34A, podłoże 5C3A22, droga B07A44, woda 2EC4B6)
    "dzungla_kamien": "8E9A82",     # omszały kamień świątyni (stonowany — tło za walczącymi spokojniejsze od zieleni)
    "dzungla_kamien_ciemny": "667260",
    "dzungla_kamien_jasny": "B5BDA3",
    "dzungla_mech": "5DAA45",
    "dzungla_liana": "3E7D2E",
    "dzungla_woda": "2EC4B6",
    "dzungla_woda_jasna": "8FE3EC",
    "dzungla_piana": "EFFCF8",
    "dzungla_kwiat_neon": "FF5FA2",   # świecące kwiaty (Neon)
    "dzungla_kwiat_zolty": "FFD84A",
    "dzungla_zloto": "C9A44A",
    "dzungla_grunt": "2E7D3A",
    "dzungla_grunt_jasny": "3F9A45",
    "dzungla_ziemia": "B07A44",
    "dzungla_sylweta_1": "2F6B3A",
    "dzungla_sylweta_2": "568E5E",
    "dzungla_sylweta_3": "8DB894",
    "arena_mgla_dzungla": "A8D3A4",
    "arena_wzgorze_dzungla": "4F8F5A",
    # Pustynia (17.12.2026): kolory areny między paletą mapy (pu_*) a ciepłą mgłą nieba Pustyni (F7E2B8) — dalekie sylwety
    # jaśnieją ku mgle; lila w cieniu (C9B3E6) i jej przygaszone tony za walczącymi (brązowe potwory nie giną na piaskowcu)
    "pustynia_sylweta_1": "E2B9A6",   # bliższy rząd mes w mgle (koral w mgle)
    "pustynia_sylweta_2": "E6CBC6",   # dalszy rząd (lila-koral w mgle)
    "pustynia_sylweta_3": "F0D9C2",   # najdalsze wydmy
    "pustynia_lila_cien": "B7A3D6",   # lila w głębokim cieniu (ściana za walczącymi)
    "arena_mgla_pustynia": "F4DDBA",
    "arena_wzgorze_pustynia": "EBC496",
    "gory_sylweta_1": "B9BCE2",       # bliższe turnie w mgle (liliowa skała)
    "gory_sylweta_2": "C9CFEC",       # dalsze turnie
    "gory_sylweta_3": "D7DEF3",       # najdalsze
    "gory_sylweta_snieg": "EEF3FC",   # czapy śniegu w mgle
    "arena_mgla_gory": "DDE6F7",
    "arena_wzgorze_gory": "A9D49A",
}
# arena Bagna w Candy Sky (24.12.2026): drzewa, kwiaty i Chata-Latarnia
KOLORY_BAGNA_CANDY = {
    "korona_c1": "4CC79C", "korona_c2": "63D3AB", "korona_c3": "86DDBE",
    "kwiat_platek": "F79AC8", "kwiat_platek_jasny": "FFC4DD", "kwiat_srodek": "FFD84A",
    "chata_krem": "FFF0CF", "chata_dach": "F0699E", "chata_dach_ciemny": "D9528A", "chata_lukier": "FFF8E8",
}

PALETA = dict(PALETA_LASU)
# + paleta mapy Dżungli (klucze dz_, swiat/dzungla_pas/kontekst.py) — rośliny areny Dżungli to rośliny mapy
# + paleta Candy Sky mapy Pustyni (klucze pu_, swiat/pustynia_pas/kontekst.py) — arena Pustyni to kawałek tej samej krainy
for _k, _v in (list(KOLORY_BAGNA.items()) + list(KOLORY_AREN.items()) + list(KOLORY_DZUNGLI.items())
               + list(KOLORY_PUSTYNI.items()) + list(PALETA_GOR.items()) + list(KOLORY_BAGNA_CANDY.items())):
    assert _k not in PALETA, "klucz zderza się z istniejącym kluczem palety: " + _k
    PALETA[_k] = _v


def _kontra(rnd, a, b):
    return rnd.choice((-1, 1)) * rnd.uniform(a, b)


def mieszaj(s, a, b, t):
    """Kolor a → b w proporcji t (0…1), oba jako klucze palety albo RRGGBB."""
    ha, hb = s.paleta.get(a, a), s.paleta.get(b, b)
    return "%02X%02X%02X" % tuple(int(round(int(ha[i:i + 2], 16) * (1 - t) + int(hb[i:i + 2], 16) * t)) for i in (0, 2, 4))


# =========================================================================== LAS — polana pod koronami
def olbrzym(s, rnd, pos, k=1.0, ry=0.0, korona_ku=None):
    """Olbrzymi stary pień (znak polany): walec Ø 7·k do 30·k, stopa z czterech korzeni-klinów, dwa pasy kory, pęknięcie
    z mchem, dwa konary i dwie wielkie czapy korony WYSOKO (od 30·k) — korona wychodzi ku `korona_ku` (kąt w stopniach
    układu, None = losowo), żeby nad polaną została dziura nieba. Wys. ok. 46·k. 15 części."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    d = 7.0 * k
    h = 31.0 * k
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        with s.uklad(obrot=(rnd.uniform(-2, 2), 0, zn * rnd.uniform(1.5, 3.5))):
            s.walec("Olbrzym pień", (0, h / 2.0 - 0.6, 0), d / 2.0, h + 1.2, "drewno", "Wood", os="y")
            s.walec("Olbrzym kora", (0, 5.0 * k, 0), d / 2.0 + 0.35, 1.6 * k, "drewno_ciemne", "Wood", os="y")
            s.walec("Olbrzym kora", (0, 17.0 * k, 0), d / 2.0 + 0.3, 1.2 * k, "drewno_ciemne", "Wood", os="y")
            with s.cechy(cien=False):
                s.blok("Olbrzym pęknięcie", (0, 10.0 * k, d / 2.0 - 0.1), (1.0 * k, 7.0 * k, 0.6), "tusz", rot=(0, 0, zn * 4))
                s.blok("Olbrzym mech", (0, 8.0 * k, d / 2.0 + 0.05), (2.6 * k, 3.2 * k, 0.5), "mech", rot=(0, 0, -zn * 8))
            for i in range(4):                                   # stopa: cztery korzenie-kliny rozchodzące się od pnia
                a = 90.0 * i + rnd.uniform(-20, 20)
                with s.uklad(obrot=(0, a, 0)):
                    s.klin("Olbrzym korzeń", (0, 1.6 * k, d / 2.0 + 1.6 * k), (2.2 * k, 3.6 * k, 3.6 * k), "drewno", "Wood",
                           rot=(0, 180, 0))
            kier = math.radians(korona_ku if korona_ku is not None else rnd.uniform(0, 360)) - math.radians(ry)
            ux, uz = math.cos(kier), math.sin(kier)
            for i, (t, dl, dy) in enumerate(((0.62, 9.0, 5.0), (0.82, 7.0, 6.5))):
                s.belka("Olbrzym konar", (0, h * t, 0), (ux * dl * k * (1 + 0.4 * i), h * t + dy * k, uz * dl * k * (1 + 0.4 * i)),
                        1.6 * k, "drewno", "Wood")
            with s.uklad(pos=(ux * 5.0 * k, h, uz * 5.0 * k), obrot=(rnd.uniform(-3, 3), rnd.uniform(0, 90), _kontra(rnd, 2, 5))):
                s.blok("Olbrzym korona spód", (0, 1.6 * k, 0), (26.0 * k, 4.4 * k, 22.0 * k), "lisc_ciemny")
                s.blok("Olbrzym korona", (zn * 1.5 * k, 5.4 * k, 0.8 * k), (20.0 * k, 4.2 * k, 18.0 * k), "lisc", rot=(0, 22, 0))
                s.blok("Olbrzym korona wierzch", (-zn * 1.0 * k, 8.8 * k, -0.6 * k), (12.0 * k, 3.4 * k, 11.0 * k), "lisc_jasny",
                       rot=(0, 48, 0))
                s.blok("Olbrzym korona boczna", (ux * 10.0 * k, 3.6 * k, uz * 10.0 * k), (12.0 * k, 4.0 * k, 11.0 * k), "lisc",
                       rot=(0, rnd.uniform(0, 90), 0))
    return 46.0 * k, d / 2.0 + 3.4 * k


def korona_nad(s, rnd, pos, dl, szer, grub=4.0, ry=0.0, kolory=("lisc_ciemny", "lisc")):
    """Płat korony nad polaną (wysoko, poza wolną przestrzenią kamer): ciemny spód i jaśniejszy wierzch. 2 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(rnd.uniform(-4, 4), ry, rnd.uniform(-4, 4))), s.cechy(cien=False):
        s.blok("Korona nad polaną", (0, 0, 0), (dl, grub, szer), kolory[0])
        s.blok("Korona nad polaną wierzch", (rnd.uniform(-2, 2), grub * 0.75, rnd.uniform(-2, 2)), (dl * 0.7, grub * 0.8, szer * 0.72),
               kolory[1], rot=(0, rnd.uniform(-25, 25), 0))
    return y + grub, max(dl, szer) / 2.0


def promien_swiatla(s, rnd, pos, h=30.0, szer=4.0, ry=0.0, pochyl=18.0):
    """Smuga światła z prześwitu w koronach: wysoki, cienki, półprzezroczysty klocek Neon pochylony od słońca. 1 część."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, pochyl)), s.cechy(cien=False):
        s.blok("Smuga światła", (0, h / 2.0, 0), (szer, h, szer * 0.5), "arena_promien", "Neon", alfa=0.8)
    return h, szer


def kepa_grzybow(s, rnd, pos, k=1.0, ry=0.0):
    """Kępa grzybów przy placu: jeden średni muchomor (k 0,45–0,6 grzyba-olbrzyma) i grzybki wokół. ok. 12 części."""
    x, y, z = pos
    ros_lasu.grzyb(s, rnd, (x, y, z), 0.42 * k, ry, kapelusz="czerwien", kropki=True, trzon="biel")
    for i in range(2):
        a = rnd.uniform(0, 2 * math.pi)
        det_lasu.grzybki(s, rnd, (x + 2.4 * k * math.cos(a), y, z + 2.4 * k * math.sin(a)), ("czerwien", "biel"))
    return 4.4 * k, 2.6 * k


def wysepka_lasu(s, rnd, pos, k=1.0, ry=0.0):
    """Wysepka przy polanie (zamiast rozsypanych drobiazgów): pniak albo kłoda, dwie paprocie, grzybki, kwiaty i łata
    mchu w jednej kępie — niska (≤ ok. 2,6). ok. 12–16 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        mech_plat(s, rnd, (0, 0, 0), 3.4 * k)
        if rnd.random() < 0.5:
            ros_lasu.pniak(s, rnd, (0.4, 0, -0.6), 0.9 * k, rnd.uniform(0, 360))
        else:
            det_lasu.kloda(s, rnd, (0, 0, -0.8), 0.75 * k, mech=True)
        ros_lasu.paproc(s, rnd, (-2.2 * k, 0, 0.8), 1.1 * k)
        ros_lasu.paproc(s, rnd, (2.0 * k, 0, 1.2), 0.95 * k)
        det_lasu.grzybki(s, rnd, (1.2 * k, 0, 2.0 * k), ("czerwien", "biel"))
        ros_lasu.kwiaty(s, rnd, (-1.0 * k, 0, 2.4 * k), rnd.choice((("zloto", "biel"), ("biel", "dach_sklep"))))
    return 2.6 * k, 4.0 * k


def kepa_z_trzcina(s, rnd, pos, k=1.0, ry=0.0, y_wody=-1.8):
    """Kępa na wodzie z trzciną i liśćmi grzybieni (zamiast pojedynczych trzcin w otwartej wodzie). ok. 9–11 części."""
    x, _, z = pos
    kepa(s, rnd, (x, 0, z), 2.6 * k, rnd.uniform(0.8, 1.2), y_wody)
    top = y_wody + 0.9
    trzcina_zdzbla(s, rnd, (x + rnd.uniform(-0.8, 0.8), top, z + rnd.uniform(-0.8, 0.8)), rnd.uniform(2.6, 3.4), 2.8, False)
    for _ in range(2):
        a = rnd.uniform(0, 2 * math.pi)
        ros_bagna.grzybien(s, rnd, (x + 3.6 * k * math.cos(a), y_wody, z + 3.6 * k * math.sin(a)), rnd.uniform(0.8, 1.2),
                           kwiat=rnd.choice((None, "bagno_kwiat", "biel")))
    return top + 3.4, 3.0 * k


def brama_miejska(s, rnd, pos, ry=0.0, wys=10.0):
    """Brama w murze (front +Z ku placowi): dwie kwadratowe baszty z dachami, łuk z belką, wrota, tarcza herbowa. ok. 14 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        for zn in (-1, 1):
            s.blok("Brama baszta", (zn * 6.0, (wys + 6.0) / 2.0, 0), (5.0, wys + 6.0, 5.0), "kamien_cieply", "Cobblestone",
                   rot=(0, 0, zn * 1.5))
            s.ostroslup("Brama dach", (zn * 6.0, wys + 6.0, 0), 3.2, 3.2, 5.0, "dach_twierdza")
            with s.cechy(cien=False):
                s.blok("Brama okno", (zn * 6.0, wys + 1.5, 2.55), (1.0, 1.8, 0.2), "neon_okno", "Neon")
        s.blok("Brama nadproże", (0, wys - 0.4, 0), (7.4, 3.2, 4.0), "kamien_cieply", "Cobblestone")
        s.blok("Brama belka", (0, wys - 2.2, 2.05), (7.6, 0.8, 0.3), "drewno_ciemne")
        with s.cechy(cien=False):
            s.blok("Brama wrota", (0, (wys - 2.6) / 2.0, 0.4), (6.6, wys - 2.6, 0.4), "drewno", "WoodPlanks")
            s.blok("Brama wrota okucie", (0, (wys - 2.6) * 0.3, 0.65), (6.8, 0.4, 0.15), "metal_ciemny")
            s.blok("Brama wrota okucie", (0, (wys - 2.6) * 0.7, 0.65), (6.8, 0.4, 0.15), "metal_ciemny")
            s.walec("Brama herb", (0, wys + 0.2, 2.1), 1.1, 0.25, "dach_karczma", os="z")
            s.walec("Brama herb", (0, wys + 0.2, 2.25), 0.5, 0.2, "zloto", os="z")
    return wys + 11.0, 9.0


def wal_horyzontu(s, rnd, r, wys, kolor, n=24, y0=-1.0):
    """Ciągły niski wał na skraju świata (r, wysokość `wys`): n długich klinów grzbietem ku środkowi, zachodzących na
    siebie — gwarantuje, że nisko nad krawędzią gruntu nigdy nie widać pustki. n części."""
    for i in range(n):
        kat = 360.0 * i / n
        a = math.radians(kat)
        dl = 2 * math.pi * r / n * 1.18
        with s.uklad(pos=(r * math.cos(a), y0, r * math.sin(a)), obrot=(0, 90.0 - kat, 0)), s.cechy(cien=False):
            # klin: pionowa ściana na +Z lokalnym = na zewnątrz, skos opada ku środkowi areny (jak zbocze)
            s.klin("Wał horyzontu", (0, wys / 2.0, 0), (dl, wys, wys * 1.6), cien(s, kolor, rnd.uniform(0.94, 1.0)))
    return wys, r


def kamien_obreczy(s, rnd, pos, k=1.0, ry=0.0, kolor="kamien_cieply"):
    """Niski płaski kamień obręczy placu (≤ 1 wys.): przechylony blok i klin. 2 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(rnd.uniform(-5, 5), ry, rnd.uniform(-6, 6))), s.cechy(cien=False):
        s.blok("Kamień obręczy", (0, 0.32 * k, 0), (2.6 * k, 0.9 * k, 1.8 * k), cien(s, kolor, 0.86), "Slate")
        s.klin("Kamień obręczy", (1.2 * k, 0.3 * k, 0.4 * k), (1.2 * k, 0.75 * k, 1.4 * k), kolor, "Slate", rot=(0, rnd.uniform(0, 360), 0))
    return 0.8 * k, 1.6 * k


def mech_plat(s, rnd, pos, r=2.0):
    """Płaska łata mchu / kwiatów na ziemi. 1 część."""
    x, y, z = pos
    with s.cechy(cien=False):
        s.walec("Łata mchu", (x, y + 0.04, z), r, 0.08, rnd.choice(("mech", "lisc_jasny", "arena_slonce")), os="y")
    return 0.1, r


def wzgorze(s, rnd, pos, szer, wys, kolor, ry=0.0, gl=None):
    """Daleka sylweta wzgórza: dwa kliny grzbietem do siebie (dach-grzbiet) i kopuła z kuli spłaszczonej blokiem. 3 części."""
    x, y, z = pos
    g = gl or szer * 0.6
    with s.uklad(pos=(x, y, z), obrot=(0, ry, rnd.uniform(-2, 2))), s.cechy(cien=False):
        s.klin("Wzgórze", (0, wys / 2.0, -g / 4.0), (szer, wys, g / 2.0), kolor)
        s.klin("Wzgórze", (0, wys / 2.0, g / 4.0), (szer, wys, g / 2.0), cien(s, kolor, 0.93), rot=(0, 180, 0))
        s.kula("Wzgórze kopuła", (szer * rnd.uniform(-0.2, 0.2), wys * 0.55, 0), min(szer * 0.7, wys * 1.4), kolor)
    return wys + 0.2 * wys, szer / 2.0


def korona_daleka(s, rnd, pos, k, kolor, pien=None):
    """Daleka sylweta drzewa: pień i czapa (bez cienia). 2 części."""
    x, y, z = pos
    h = 26.0 * k
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 90), _kontra(rnd, 2, 6))), s.cechy(cien=False):
        s.blok("Sylweta pień", (0, h * 0.25, 0), (2.4 * k, h * 0.5, 2.4 * k), pien or cien(s, kolor, 0.7))
        s.blok("Sylweta korona", (0, h * 0.66, 0), (13.0 * k, h * 0.62, 12.0 * k), kolor, rot=(0, 45, _kontra(rnd, 3, 6)))
    return h, 6.5 * k


def drzewo_lasu(s, rnd, rodzina, pos, k, ry, f=1.0):
    """Drzewo ściany lasu z rodzin starego lasu (barwy koron z podbiomu „kapeluszowo”); f < 1 = ciemniejsze wnętrze
    lasu za polaną (polana jaśniejsza od ściany — postacie czytają się na ciemniejszym tle)."""
    kor = tuple(ros_lasu.odcien(s, c, f) for c in ros_lasu.KORONY["kapeluszowo"])
    if rodzina == "dab":
        return ros_lasu.dab(s, rnd, pos, k, ry, kor)
    if rodzina == "okraglak":
        return ros_lasu.okraglak(s, rnd, pos, k, ry, kor)
    if rodzina == "sosna":
        return ros_lasu.sosna(s, rnd, pos, k, ry, ciemna=True, f=f * rnd.uniform(0.94, 1.04))
    if rodzina == "smukly":
        return ros_lasu.smukly(s, rnd, pos, k, ry, kor)
    if rodzina == "swierk":
        return ros_lasu.swierk(s, rnd, pos, k, ry, f=f * rnd.uniform(0.94, 1.04))
    if rodzina == "jarzebina":
        return ros_lasu.jarzebina(s, rnd, pos, k, ry, kolory=kor[:2])
    if rodzina == "brzozka":
        return ros_lasu.brzozka(s, rnd, pos, k, ry)
    if rodzina == "grzyb":
        kap = rnd.choice(("czerwien", "czerwien", "czerwien", "dach_karczma"))
        return ros_lasu.grzyb(s, rnd, pos, k, ry, kapelusz=kap, kropki=True, trzon="biel")
    raise ValueError(rodzina)


# =========================================================================== BAGNO — pomost nad wodą
def pal(s, rnd, pos, h=2.6, r=0.42, kolor="bagno_kora", y0=-2.2):
    """Pal wbity w dno, wystaje do `h` nad pomostem (y0 = dno pod wodą). 1–2 części."""
    x, y, z = pos
    s.walec("Pal", (x, (y0 + y + h) / 2.0, z), r, (y + h) - y0, kolor, "Wood", os="y",
            rot=(rnd.uniform(-4, 4), 0, rnd.uniform(-4, 4)))
    with s.cechy(cien=False):
        s.walec("Pal czapa", (x, y + h + 0.05, z), r * 0.85, 0.12, "drewno_jasne", os="y")
    return h, r


def kepa(s, rnd, pos, r=3.0, wys=1.2, y_wody=-1.8):
    """Kępa trawy na wodzie: spłaszczony walec i jaśniejszy wierzch. 2 części."""
    x, y, z = pos
    with s.cechy(cien=False):
        s.walec("Kępa", (x, y_wody + wys / 2.0 - 0.3, z), r, wys + 0.6, "bagno_trawa", os="y")
        s.walec("Kępa wierzch", (x + rnd.uniform(-0.4, 0.4), y_wody + wys + 0.02, z + rnd.uniform(-0.4, 0.4)), r * 0.72, 0.16,
                "bagno_trawa_jasna", os="y")
    return y_wody + wys, r


def trzcina_zdzbla(s, rnd, pos, wys=5.0, szer=3.0, pelna=True):
    """Kępa trzciny z wąskich źdźbeł (poprawka po zrzutach ze Studio 17.11: płaskie snopy z map Bagna czytały się z kamer
    walki jak deski): 5 albo 3 źdźbła 0,32 × wys różnie pochylone, w trzech odcieniach, i 2 albo 1 pałka. 7 / 4 części."""
    x, y, z = pos
    n = 5 if pelna else 3
    kolory = ("bagno_trzcina", "trzcina", cien(s, "bagno_trzcina", 0.8), "trzcina", "bagno_trzcina")
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 180), 0)), s.cechy(cien=False):
        for i in range(n):
            a = 2 * math.pi * i / n + rnd.uniform(-0.4, 0.4)
            r = szer * rnd.uniform(0.12, 0.4)
            h = wys * rnd.uniform(0.7, 1.0)
            px, pz = r * math.cos(a), r * math.sin(a)
            with s.uklad(pos=(px, 0, pz), obrot=(rnd.uniform(-12, 12), rnd.uniform(0, 90), rnd.uniform(-12, 12))):
                s.blok("Trzcina źdźbło", (0, h / 2.0, 0), (0.34, h, 0.24), kolory[i])
                if i < (2 if pelna else 1):
                    s.blok("Pałka", (0, h + 0.5, 0), (0.6, 1.4, 0.6), "bagno_palka")
    return wys + 1.2, szer / 2.0


def chata_na_palach(s, rnd, pos, k=1.0, ry=0.0, h0=5.0, y_wody=-1.8, swiatlo=True):
    """Krzywa chatka na palach (front +Z ku placowi): sześć pali, pomost, przechylona ściana z desek, drzwi, świecące okno,
    strzecha z dwóch płyt, krzywy komin i drabina do wody. Wys. ok. (h0 + 11)·k. ok. 20 części."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    with s.uklad(pos=(x, y_wody, z), obrot=(0, ry, 0)):
        with s.uklad(skala=k):
            for px in (-3.6, 0.0, 3.6):
                for pz in (-3.0, 3.0):
                    s.walec("Chata pal", (px, h0 / 2.0 - 0.3, pz), 0.45, h0 + 0.6, "bagno_kora", "Wood", os="y",
                            rot=(rnd.uniform(-5, 5), 0, rnd.uniform(-5, 5)))
            s.blok("Chata pomost", (0, h0 + 0.2, 0.6), (9.6, 0.4, 8.4), "bagno_deska")
            with s.uklad(pos=(0, h0 + 0.4, -0.4), obrot=(0, rnd.uniform(-4, 4), zn * rnd.uniform(3, 6))):
                s.blok("Chata ściana", (0, 2.6, 0), (7.4, 5.2, 5.6), "drewno")
                with s.cechy(cien=False):
                    for i in range(3):
                        s.blok("Chata deska", (0, 0.9 + 1.7 * i, 2.82), (7.5, 0.18, 0.12), "drewno_ciemne")
                    s.blok("Chata drzwi", (-1.7, 1.75, 2.88), (1.8, 3.4, 0.2), "drewno_ciemne")
                    s.blok("Chata okno", (1.8, 3.0, 2.88), (1.5, 1.3, 0.2), "neon_okno" if swiatlo else "tusz",
                           "Neon" if swiatlo else "SmoothPlastic")
                s.dach_dwuspadowy("Chata strzecha", (0, 5.2, 0), 8.8, 3.3, 3.2, 0.6, "bagno_trzcina", okap=1.0)
                lamana(s, "Chata komin", [(2.2, 1.0, zn * 6), (1.8, 0.9, -zn * 12)], "kamien_cokol", start=(2.4, 6.2), z=-1.4)
            for i in range(5):
                s.blok("Chata drabina", (3.0, 0.9 + 1.0 * i, 4.6 + 0.12 * i), (1.8, 0.2, 0.3), "drewno_ciemne")
    return (h0 + 11.0) * k + y_wody, 6.0 * k


def wieza_obserwacyjna(s, rnd, pos, k=1.0, ry=0.0, y_wody=-1.8):
    """Krzywa wieża na palach z latarnią na szczycie (sylwetka nad mgłą). ok. 14 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y_wody, z), obrot=(0, ry, _kontra(rnd, 2, 4))), s.uklad(skala=k):
        for px, pz in ((-2.2, -2.2), (2.2, -2.2), (-2.2, 2.2), (2.2, 2.2)):
            s.belka("Wieża pal", (px * 1.3, -0.2, pz * 1.3), (px * 0.55, 24.0, pz * 0.55), 0.8, "bagno_kora", "Wood")
        for yy in (6.0, 14.0):
            s.blok("Wieża pomost", (0, yy, 0), (5.2 - 0.06 * yy, 0.4, 5.2 - 0.06 * yy), "bagno_deska_ciemna", rot=(0, 10, 0))
        s.blok("Wieża pomost", (0, 24.2, 0), (4.6, 0.5, 4.6), "bagno_deska", rot=(0, 25, 0))
        with s.cechy(cien=False):
            s.blok("Wieża latarnia", (0, 26.6, 0), (2.6, 3.8, 2.6), "neon_ognik", "Neon", rot=(0, 45, 0))
        s.ostroslup("Wieża dach", (0, 28.6, 0), 2.4, 2.4, 3.8, "bagno_deska_ciemna")
        s.blok("Wieża mech", (1.6, 20.0, -1.0), (0.8, 5.0, 1.3), "bagno_broda")
    return (32.0 * k) + y_wody, 4.0 * k


def latarnia_pal(s, rnd, pos, h=6.0, ry=0.0, y_wody=-1.8):
    """Pal z wysięgnikiem i wiszącą zieloną latarnią (Neon). 6 części."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    with s.uklad(pos=(x, y_wody, z), obrot=(0, ry, 0)):
        xe, ye, _ = lamana(s, "Latarnia słup", [(h * 0.6 - y_wody, 0.55, zn * 3), (h * 0.4, 0.45, -zn * 7)], "drewno_ciemne", "Wood",
                           start=(0.0, -0.3))
        s.belka("Latarnia ramię", (xe, ye - 0.4, 0), (xe + zn * 2.2, ye - 0.1, 0), 0.35, "drewno_ciemne", "Wood")
        s.blok("Latarnia łańcuch", (xe + zn * 2.0, ye - 1.0, 0), (0.22, 1.2, 0.22), "metal_ciemny")
        with s.cechy(cien=False):
            s.blok("Latarnia", (xe + zn * 2.0, ye - 2.3, 0), (1.2, 1.5, 1.2), "neon_ognik", "Neon", rot=(0, 45, 0))
        s.blok("Latarnia daszek", (xe + zn * 2.0, ye - 1.4, 0), (1.8, 0.4, 1.8), "bagno_deska_ciemna", rot=(0, 45, 0))
    return h, 2.6


def lodka(s, rnd, pos, ry=0.0, y_wody=-1.8):
    """Mała łódka przycumowana przy pomoście: dno, dwie burty, rufa, dziób-klin, ławka, wiosło. 7 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y_wody + 0.15, z), obrot=(rnd.uniform(-3, 3), ry, rnd.uniform(-4, 4))):
        s.blok("Łódka dno", (0, 0.1, 0), (2.6, 0.3, 7.0), "drewno_ciemne", "Wood")
        for zn in (-1, 1):
            s.blok("Łódka burta", (zn * 1.35, 0.6, 0), (0.3, 1.0, 7.2), "drewno", "Wood", rot=(0, 0, zn * 10))
        s.blok("Łódka rufa", (0, 0.6, -3.6), (2.8, 1.0, 0.3), "drewno", "Wood")
        s.klin("Łódka dziób", (0, 0.6, 4.3), (2.8, 1.1, 1.6), "drewno", "Wood", rot=(0, 180, 0))
        s.blok("Łódka ławka", (0, 0.75, 0.6), (2.6, 0.2, 0.8), "drewno_jasne")
        s.belka("Łódka wiosło", (-0.8, 0.9, -2.0), (1.6, 0.5, 3.4), 0.2, "drewno_jasne", "Wood")
    return 1.4, 3.6


def zatopiony_pien(s, rnd, pos, k=1.0, ry=0.0, y_wody=-1.8):
    """Zatopiony pień sterczący ukosem z wody, z brodą mchu. 3 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y_wody - 0.5, z), obrot=(0, ry, 0)):
        s.walec("Zatopiony pień", (0, 0, 0), 0.9 * k, 9.0 * k, "bagno_suche", "Wood", os="x", rot=(0, 0, rnd.uniform(22, 38)))
        s.blok("Zatopiony mech", (2.2 * k, 2.0 * k, 0), (0.6 * k, 2.6 * k, 1.2 * k), "bagno_broda", rot=(0, 0, 10))
        s.walec("Zatopiony słoje", (4.1 * k, 2.6 * k, 0), 0.75 * k, 0.15, "drewno_jasne", os="x", rot=(0, 0, 30))
    return 3.6 * k, 4.6 * k


def sylweta_cyprysu(s, rnd, pos, k, kolor):
    """Daleka sylweta cypryśnika w mgle: smukły pień i płaska szeroka korona. 3 części."""
    x, y, z = pos
    h = 22.0 * k
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 90), _kontra(rnd, 2, 6))), s.cechy(cien=False):
        s.blok("Sylweta pień", (0, h * 0.42, 0), (1.8 * k, h * 0.84, 1.8 * k), cien(s, kolor, 0.8))
        s.blok("Sylweta korona", (0, h * 0.86, 0), (15.0 * k, 2.4 * k, 12.0 * k), kolor, rot=(0, 30, _kontra(rnd, 2, 4)))
        s.blok("Sylweta broda", (3.0 * k, h * 0.68, 0), (0.8 * k, 4.6 * k, 1.6 * k), cien(s, kolor, 0.9))
    return h, 7.5 * k


def mgla_plat(s, rnd, pos, dl, szer, y=-1.2, alfa=0.72, kolor="bagno_mgla"):
    """Płat mgły nad wodą: dwa płaskie, półprzezroczyste krążki (bez cienia) — z kamer walki niska smuga przy wodzie. 2 części."""
    x, _, z = pos
    with s.cechy(cien=False):
        s.walec("Mgła nad wodą", (x, y, z), dl / 2.0, 0.3, kolor, os="y", alfa=alfa)
        s.walec("Mgła nad wodą", (x + rnd.uniform(-0.3, 0.3) * dl, y + 0.35, z + rnd.uniform(-0.3, 0.3) * szer), szer / 2.0, 0.3, kolor,
                os="y", alfa=min(0.9, alfa + 0.08))
    return y + 0.5, dl / 2.0


# =========================================================================== PRÓBA — plac ćwiczeń przy miasteczku
def manekin(s, rnd, pos, k=1.0, ry=0.0):
    """Manekin ćwiczebny (front +Z ku placowi): pal, poprzeczka-ramiona, worek-tułów ze słomy, głowa-garnek, pas i tarcza
    namalowana na worku. Wys. ok. 6,2·k. 9 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(rnd.uniform(-3, 3), ry, _kontra(rnd, 2, 6))), s.uklad(skala=k):
        s.blok("Manekin pal", (0, 2.2, 0), (0.6, 4.4, 0.6), "drewno_ciemne", "Wood")
        s.blok("Manekin podstawa", (0, 0.25, 0), (2.4, 0.5, 2.4), "drewno", "Wood", rot=(0, 45, 0))
        s.blok("Manekin worek", (0, 3.4, 0), (2.4, 2.8, 1.8), "arena_worek", "Fabric", rot=(0, 0, rnd.uniform(-5, 5)))
        s.blok("Manekin pas", (0, 2.6, 0), (2.5, 0.35, 1.9), "drewno_ciemne", rot=(0, 0, rnd.uniform(-6, 6)))
        s.belka("Manekin ramiona", (-2.4, 4.1, 0), (2.4, 4.4, 0), 0.45, "drewno", "Wood")
        with s.cechy(cien=False):
            s.walec("Manekin cel", (0, 3.5, 0.95), 0.6, 0.12, "czerwien", os="z")
            s.walec("Manekin cel środek", (0, 3.5, 1.02), 0.25, 0.1, "arena_kreda", os="z")
        s.walec("Manekin głowa", (0, 5.35, 0), 0.75, 1.2, "metal_ciemny", "Metal", os="y", rot=(rnd.uniform(-10, 10), 0, rnd.uniform(-12, 12)))
        s.blok("Manekin słoma", (0, 6.0, 0), (1.4, 0.3, 1.4), "arena_sloma", rot=(0, 30, 0))
    return 6.2 * k, 2.6 * k


def tarcza_lucznicza(s, rnd, pos, k=1.0, ry=0.0):
    """Tarcza łucznicza na sztaludze (front +Z): trzy nogi, słomiany krąg z pierścieniami i dwie wbite strzały. 10 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        for px, pz, rx in ((-1.4, 0.4, -8), (1.4, 0.4, -8), (0.0, -1.6, 18)):
            s.blok("Tarcza noga", (px, 2.0, pz), (0.35, 4.2, 0.35), "drewno", "Wood", rot=(rx, 0, -px * 6))
        with s.uklad(pos=(0, 3.4, 0.3), obrot=(-12, 0, 0)):
            s.walec("Tarcza", (0, 0, 0), 1.9, 0.6, "arena_sloma", os="z")
            with s.cechy(cien=False):
                for i, (r, kol) in enumerate(((1.55, "biel"), (1.15, "czerwien"), (0.75, "biel"), (0.35, "zloto"))):
                    s.walec("Tarcza pierścień", (0, 0, 0.32 + 0.02 * i), r, 0.06, kol, os="z")
            for dx, dy in ((0.4, 0.2), (-0.7, -0.5)):
                s.belka("Strzała", (dx, dy, 0.3), (dx + 0.2, dy + 0.1, 2.2), 0.12, "drewno_jasne", "Wood")
    return 5.4 * k, 2.2 * k


def stojak_broni(s, rnd, pos, k=1.0, ry=0.0):
    """Stojak z drewnianymi mieczami i tarczą (front +Z). ok. 11 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, _kontra(rnd, 1, 4))), s.uklad(skala=k):
        for px in (-2.2, 2.2):
            s.blok("Stojak noga", (px, 1.6, 0), (0.4, 3.2, 1.2), "drewno_ciemne", "Wood")
        s.blok("Stojak belka", (0, 2.9, 0), (5.0, 0.35, 0.5), "drewno", "Wood")
        s.blok("Stojak dół", (0, 0.4, 0.2), (5.0, 0.3, 1.0), "drewno", "Wood")
        for i, px in enumerate((-1.5, -0.5, 0.5)):
            with s.uklad(pos=(px, 0.5, 0.3), obrot=(rnd.uniform(-10, -4), 0, rnd.uniform(-6, 6))):
                s.blok("Miecz drewniany", (0, 1.7, 0), (0.35, 3.0, 0.15), "drewno_jasne")
                s.blok("Miecz jelec", (0, 0.5, 0), (1.0, 0.25, 0.3), "drewno_ciemne")
        with s.uklad(pos=(1.6, 1.8, 0.45), obrot=(-10, 0, 8)):
            s.walec("Tarcza ćwiczebna", (0, 0, 0), 1.0, 0.25, "dach_twierdza", os="z")
            with s.cechy(cien=False):
                s.walec("Tarcza ćwiczebna guz", (0, 0, 0.15), 0.35, 0.12, "zloto", os="z")
    return 3.6 * k, 2.8 * k


def bela_siana(s, rnd, pos, k=1.0, ry=0.0, dwie=False):
    """Bela słomy (walec leżący) z jaśniejszym czołem; opcjonalnie druga na wierzchu. 3–5 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.walec("Bela", (0, 1.1 * k, 0), 1.1 * k, 2.6 * k, "arena_sloma", "Fabric", os="x")
        with s.cechy(cien=False):
            s.walec("Bela czoło", (1.32 * k, 1.1 * k, 0), 0.9 * k, 0.06, "arena_sloma_ciemna", os="x")
            s.blok("Bela sznurek", (0, 1.1 * k, 0), (0.15, 2.25 * k, 2.25 * k), "drewno_ciemne")
        if dwie:
            s.walec("Bela", (0.3 * k, 3.1 * k, 0.2 * k), 1.0 * k, 2.4 * k, "arena_sloma", "Fabric", os="z", rot=(0, rnd.uniform(-20, 20), 0))
            with s.cechy(cien=False):
                s.walec("Bela czoło", (0.3 * k, 3.1 * k, 1.42 * k), 0.82 * k, 0.06, "arena_sloma_ciemna", os="z")
    return (4.2 if dwie else 2.2) * k, 1.6 * k


def barierka(s, rnd, p1, p2, wys=0.95):
    """Niska barierka obręczy placu: dwa słupki i żerdź (≤ 1 wys.), krzywo jak w miasteczku. 3 części."""
    with s.cechy(cien=False):
        for (x, z) in (p1, p2):
            s.blok("Barierka słupek", (x, wys / 2.0, z), (0.5, wys, 0.5), "drewno", "Wood", rot=(0, rnd.uniform(0, 90), rnd.uniform(-5, 5)))
        s.belka("Barierka żerdź", (p1[0], wys * 0.72 + rnd.uniform(-0.08, 0.08), p1[1]), (p2[0], wys * 0.72 + rnd.uniform(-0.08, 0.08), p2[1]),
                0.32, "drewno_jasne", "Wood")
    return wys, 0.5


def trybuna(s, rnd, pos, ry=0.0, dl=14.0):
    """Mała trybuna z desek (front +Z ku placowi): trzy stopnie, poręcz, daszek z płótna w pasy na słupkach. ok. 14 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, _kontra(rnd, 0.5, 2))):
        for i in range(3):
            s.blok("Trybuna stopień", (0, 0.6 + 1.2 * i, 1.6 - 1.5 * i), (dl, 1.2 + 2.4 * i, 1.6), "drewno" if i % 2 else "drewno_jasne",
                   "WoodPlanks")
        for px in (-dl / 2.0 + 0.4, dl / 2.0 - 0.4):
            s.blok("Trybuna słup", (px, 4.6, -2.0), (0.5, 9.2, 0.5), "drewno_ciemne")
            s.blok("Trybuna słup", (px, 3.4, 2.4), (0.5, 6.8, 0.5), "drewno_ciemne")
        for i in range(4):
            kol = "dach_karczma" if i % 2 == 0 else "biel"
            s.blok("Trybuna daszek", (-dl / 2.0 + dl / 8.0 + i * dl / 4.0, 8.0, 0.2), (dl / 4.0 + 0.05, 0.3, 5.6), kol, "Fabric",
                   rot=(-20, 0, 0))
        s.blok("Trybuna rant", (0, 6.9, 2.75), (dl + 0.4, 0.5, 0.3), "tusz")
    return 9.0, dl / 2.0


def namiot(s, rnd, pos, ry=0.0, kolory=("dach_karczma", "biel")):
    """Namiot w pasy: cztery kliny ostrosłupa naprzemiennie w dwóch kolorach, maszt z chorągiewką, wejście. 8 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.walec("Namiot ściana", (0, 1.6, 0), 4.4, 3.2, kolory[1], "Fabric", os="y")
        a, h = 4.8, 4.6
        yy = 3.2 + h / 2.0
        for i, (px, pz, rr) in enumerate(((-a / 2.0, a / 2.0, 0), (a / 2.0, a / 2.0, 90), (a / 2.0, -a / 2.0, 180), (-a / 2.0, -a / 2.0, 270))):
            s.naroznik("Namiot dach", (px, yy, pz), (a, h, a), kolory[i % 2], "Fabric", rot=(0, rr, 0))
        with s.cechy(cien=False):
            s.blok("Namiot wejście", (0, 1.4, 4.35), (2.2, 2.8, 0.2), "tusz")
        zestaw.choragiewka_duetu(s, (0, 3.2 + h - 0.2, 0), kto=rnd.choice(("rycerz", "kot")), ry=rnd.uniform(0, 360))
    return 3.2 + h + 4.0, 4.8


def domek_tla(s, rnd, pos, ry=0.0, szer=10.0, gl=8.0, wys=9.0, dach="dach_dom_ceglasty", sciana="tynk_krem", okna=2, komin=True):
    """Krzywy domek tła (front +Z ku placowi): cokół, ściana, narożniki tuszem, okna (jedno świecące), drzwi, dach-czapa
    w kontrze z kalenicą, komin łamany. ok. 16–20 części."""
    x, y, z = pos
    sg = rnd.choice((-1, 1))
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.blok("Dom cokół", (0, 0.5, 0), (szer + 0.6, 1.0, gl + 0.6), "kamien_cokol", "Cobblestone")
        with s.uklad(obrot=(0, 0, sg * rnd.uniform(1.5, 3.5))):
            s.blok("Dom ściana", (0, wys / 2.0, 0), (szer, wys, gl), sciana)
            with s.cechy(cien=False):
                for sx in (-1, 1):
                    s.blok("Dom narożnik", (sx * (szer / 2.0 - 0.2), wys / 2.0, gl / 2.0 - 0.2), (0.9, wys, 0.9), "tusz")
                s.blok("Dom pas cienia", (0, wys - 0.6, gl / 2.0 + 0.05), (szer - 1.2, 1.0, 0.2), cien(s, sciana))
                s.blok("Dom drzwi", (sg * szer * 0.25, 2.0, gl / 2.0 + 0.08), (2.2, 4.0, 0.2), "drewno_ciemne")
                for i in range(okna):
                    ox = -sg * szer * 0.22 + (i - (okna - 1) / 2.0) * 3.0 * (1 if okna > 1 else 0)
                    oy = wys * 0.58 + (0.8 if i % 2 else 0)
                    swieci = i == 0 and rnd.random() < 0.6
                    s.blok("Dom okno", (ox, oy, gl / 2.0 + 0.1), (1.8, 2.0, 0.2), "neon_okno" if swieci else "woda_gleboka",
                           "Neon" if swieci else "SmoothPlastic", rot=(0, 0, rnd.uniform(-6, 6)))
            with s.uklad(pos=(0, wys, 0), obrot=(0, rnd.uniform(-4, 4), -sg * rnd.uniform(3, 6))):
                zestaw.dach_czapa(s, szer, gl, wys * 0.62, dach, okap=1.4, okap_bok=1.0, szczyt=sciana)
                if komin:
                    lamana(s, "Dom komin", [(2.4, 1.4, sg * 7), (1.8, 1.2, -sg * 11)], "kamien_cokol", start=(-sg * szer * 0.28, wys * 0.3),
                           z=-gl * 0.18)
    return wys * 1.62 + (3.0 if komin else 0.0), max(szer, gl) / 2.0 + 1.5


def mur_odcinek(s, rnd, p1, p2, wys=9.0, kolor="kamien_cieply"):
    """Odcinek muru miejskiego od p1 do p2 (x, z) z blankami. 2 + n części."""
    x1, z1 = p1
    x2, z2 = p2
    dl = math.hypot(x2 - x1, z2 - z1)
    ry = math.degrees(math.atan2(x2 - x1, z2 - z1))
    with s.uklad(pos=((x1 + x2) / 2.0, 0, (z1 + z2) / 2.0), obrot=(0, ry, _kontra(rnd, 0.5, 1.5))):
        s.blok("Mur", (0, wys / 2.0, 0), (3.0, wys, dl + 0.4), kolor, "Cobblestone")
        with s.cechy(cien=False):
            s.blok("Mur rant", (0, wys + 0.15, 0), (3.4, 0.3, dl + 0.6), "tusz")
        n = max(1, int(dl / 3.2))
        for i in range(n):
            if i % 2 == 0:
                s.blok("Mur blanka", (0, wys + 1.1, -dl / 2.0 + (i + 0.5) * dl / n), (3.0, 1.8, dl / n * 0.9), cien(s, kolor, 0.9), "Cobblestone")
    return wys + 2.0, 1.7


def wieza_miejska(s, rnd, pos, ry=0.0, wys=18.0, dach="dach_twierdza", kolor="kamien_cieply"):
    """Okrągła wieża muru z dachem-stożkiem z klinów i chorągiewką. 8–10 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, _kontra(rnd, 1, 2.5))):
        s.walec("Wieża", (0, wys / 2.0, 0), 3.6, wys, kolor, "Cobblestone", os="y")
        s.walec("Wieża gzyms", (0, wys + 0.3, 0), 4.0, 0.6, cien(s, kolor, 0.85), os="y")
        with s.cechy(cien=False):
            s.blok("Wieża okno", (0, wys * 0.7, 3.55), (1.0, 1.8, 0.2), "neon_okno", "Neon")
        s.ostroslup("Wieża dach", (0, wys + 0.6, 0), 4.3, 4.3, 7.0, dach)
        zestaw.choragiewka_duetu(s, (0, wys + 7.4, 0), kto="rycerz", ry=rnd.uniform(0, 360))
    return wys + 11.0, 4.3


def zamek_daleki(s, rnd, pos, k=1.0, ry=0.0, kolor="arena_mgla_miasto", dach="arena_dach_daleki"):
    """Daleka sylweta twierdzy na wzgórzu: blok murów, trzy wieże z dachami, środkowa wyższa. ok. 12 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k), s.cechy(cien=False):
        s.blok("Zamek mur", (0, 6.0, 0), (40.0, 12.0, 10.0), kolor)
        for px, h in ((-18.0, 22.0), (0.0, 32.0), (18.0, 24.0)):
            s.blok("Zamek wieża", (px, h / 2.0, 0), (7.0, h, 7.0), cien(s, kolor, 0.94))
            s.ostroslup("Zamek dach", (px, h, 0), 4.2, 4.2, 8.0, dach)
        s.blok("Zamek brama", (6.0, 3.4, 5.1), (5.0, 6.8, 0.2), cien(s, kolor, 0.8))
    return 40.0 * k, 22.0 * k


def dach_daleki(s, rnd, pos, k=1.0, ry=0.0, kolor="arena_dach_daleki", sciana="arena_mgla_miasto"):
    """Daleki domek: blok ściany i dach z dwóch klinów (sylweta miasteczka za murem). 3 części."""
    x, y, z = pos
    w, g, h = 9.0 * k, 7.0 * k, rnd.uniform(7.0, 11.0) * k
    with s.uklad(pos=(x, y, z), obrot=(0, ry, _kontra(rnd, 1, 4))), s.cechy(cien=False):
        s.blok("Daleki dom", (0, h / 2.0, 0), (w, h, g), sciana)
        s.klin("Daleki dach", (0, h + 2.4 * k, -g / 4.0 - 0.3), (w + 1.2, 4.8 * k, g / 2.0 + 0.6), kolor)
        s.klin("Daleki dach", (0, h + 2.4 * k, g / 4.0 + 0.3), (w + 1.2, 4.8 * k, g / 2.0 + 0.6), cien(s, kolor, 0.88), rot=(0, 180, 0))
    return h + 4.8 * k, max(w, g) / 2.0


def drzewo_miasta(s, rnd, pos, k=1.0, ry=0.0):
    """Drzewo przy miasteczku (rodzina „okrąglak” starego lasu w barwach łąki). 6 części."""
    return ros_lasu.okraglak(s, rnd, pos, k, ry, ros_lasu.KORONY["laka"])


def girlanda(s, rnd, p1, p2, y1, y2, n=7, kolory=("czerwien", "zloto", "dach_twierdza", "biel")):
    """Sznur z chorągiewkami między dwoma masztami (zwis łukiem). 1 + n części."""
    x1, z1 = p1
    x2, z2 = p2
    with s.cechy(cien=False):
        s.belka("Girlanda sznur", (x1, y1, z1), ((x1 + x2) / 2.0, min(y1, y2) - 1.4, (z1 + z2) / 2.0), 0.12, "tusz", "SmoothPlastic")
        s.belka("Girlanda sznur", ((x1 + x2) / 2.0, min(y1, y2) - 1.4, (z1 + z2) / 2.0), (x2, y2, z2), 0.12, "tusz", "SmoothPlastic")
        ry = math.degrees(math.atan2(x2 - x1, z2 - z1))
        for i in range(n):
            t = (i + 1) / float(n + 1)
            px, pz = x1 + (x2 - x1) * t, z1 + (z2 - z1) * t
            py = y1 + (y2 - y1) * t - 1.4 * (1 - (2 * t - 1) ** 2) - 0.7
            s.klin("Chorągiewka", (px, py, pz), (0.15, 1.3, 1.2), kolory[i % len(kolory)], "Fabric", rot=(180, ry + 90, 0))
    return max(y1, y2), 0.5

# =========================================================================== DŻUNGLA — dziedziniec zarośniętej świątyni
def _liany(s, rnd, x0, y0, z0, h, n=2, r=1.8):
    """Liany opadające z wysokości y0 + h do y0 wokół osi (belki w kontrze) z liśćmi. 2·n części."""
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        p1 = (x0 + r * math.cos(a), y0 + h, z0 + r * math.sin(a))
        p2 = (x0 + (r + 0.4) * math.cos(a + 0.6), y0 + h * rnd.uniform(0.15, 0.35), z0 + (r + 0.4) * math.sin(a + 0.6))
        s.belka("Liana", p1, p2, 0.32, "dzungla_liana", "SmoothPlastic")
        s.blok("Liana liść", ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0), (1.2, 0.25, 0.8),
               rnd.choice(("dzungla_lisc", "dzungla_lisc_jasny")), rot=(rnd.uniform(-20, 20), rnd.uniform(0, 180), rnd.uniform(10, 30)))


def posag_dzungli(s, rnd, pos, k=1.0, ry=0.0):
    """Posąg strażnika świątyni (front +Z): cokół, krępy tułów, ręce, wielka głowa z jarzącymi się oczami i pióropuszem
    z klinów, liany i mech. Wys. ok. 10·k. ok. 18 części."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    with s.uklad(pos=(x, y, z), obrot=(0, ry, _kontra(rnd, 1, 3))), s.uklad(skala=k):
        s.blok("Posąg cokół", (0, 0.8, 0), (4.6, 1.6, 4.6), "dzungla_kamien_ciemny", "Slate")
        s.blok("Posąg cokół płyta", (0, 1.8, 0), (5.0, 0.45, 5.0), "dzungla_kamien_jasny", "Slate")
        with s.uklad(pos=(0, 2.0, 0), obrot=(0, 0, zn * rnd.uniform(2, 4))):
            s.blok("Posąg tułów", (0, 2.2, 0), (3.2, 4.4, 2.6), "dzungla_kamien", "Slate")
            for sx in (-1, 1):
                s.blok("Posąg ręka", (sx * 2.1, 2.6, 0.5), (1.1, 3.2, 1.3), cien(s, "dzungla_kamien", 0.9), "Slate", rot=(-12, 0, sx * 6))
            with s.uklad(pos=(0, 5.6, 0), obrot=(rnd.uniform(-4, 4), 0, -zn * rnd.uniform(3, 6))):
                s.blok("Posąg głowa", (0, 1.4, 0), (3.2, 2.8, 2.9), "dzungla_kamien", "Slate")
                s.blok("Posąg brwi", (0, 2.1, 1.5), (3.0, 0.5, 0.3), "dzungla_kamien_ciemny", "Slate")
                with s.cechy(cien=False):
                    for sx in (-0.75, 0.75):
                        s.blok("Posąg oko", (sx, 1.6, 1.48), (0.6, 0.45, 0.12), "dzungla_kwiat_zolty", "Neon")
                    s.blok("Posąg usta", (0, 0.7, 1.48), (1.8, 0.35, 0.12), "tusz")
                for sx in (-1, 0, 1):
                    s.naroznik("Posąg pióropusz", (sx * 0.9, 3.6, -0.3), (0.9, 1.8, 0.9), "dzungla_zloto", "Slate",
                               rot=(0, 45 + 90 * sx, 0))
                s.blok("Posąg mech", (0.4 * zn, 2.9, -0.2), (2.4, 0.35, 2.2), "dzungla_mech", rot=(0, 20, 0))
            with s.cechy(cien=False):
                _liany(s, rnd, 0, 0.2, 0, 7.6, n=2, r=1.7)
    return 10.4 * k, 3.0 * k


def swiatynia(s, rnd, pos, k=1.0, ry=0.0):
    """Schodkowa świątynia (front +Z ku placowi): cztery tarasy, schody z klina z pasami stopni, kapliczka z ciemnym
    wejściem i jarzącymi się znakami, mech i liany na tarasach. Wys. ok. 26·k. ok. 36 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        yb = 0.0
        for i, (w, d) in enumerate(((42.0, 30.0), (34.0, 24.0), (26.0, 18.0), (18.0, 12.0))):
            kol = "dzungla_kamien" if i % 2 == 0 else cien(s, "dzungla_kamien", 0.92)
            s.blok("Świątynia taras", (0, yb + 2.0, -2.0 - 1.5 * i), (w, 4.0, d), kol, "Slate")
            with s.cechy(cien=False):
                s.blok("Świątynia gzyms", (0, yb + 4.05, -2.0 - 1.5 * i + d / 2.0 - 0.3), (w + 0.4, 0.3, 0.8), "dzungla_kamien_jasny", "Slate")
                s.blok("Świątynia mech", (rnd.uniform(-w / 4, w / 4), yb + 4.15, -2.0 - 1.5 * i), (w * 0.35, 0.3, d * 0.4), "dzungla_mech",
                       rot=(0, rnd.uniform(-10, 10), 0))
            yb += 4.0
        # schody: klin od ziemi do szczytu tarasów, pasy stopni
        s.klin("Świątynia schody", (0, 8.0, 15.0), (10.0, 16.0, 6.0), "dzungla_kamien_jasny", "Slate", rot=(0, 180, 0))
        with s.cechy(cien=False):
            for i in range(7):
                t = (i + 0.5) / 7.0
                s.blok("Świątynia stopień", (0, 16.0 * (1 - t) + 0.05, 12.0 + 6.0 * t), (10.2, 0.25, 0.35), "dzungla_kamien_ciemny")
            for sx in (-1, 1):
                s.blok("Świątynia balustrada", (sx * 5.4, 8.6, 15.0), (0.8, 2.0, 6.6), "dzungla_kamien_ciemny", "Slate",
                       rot=(math.degrees(math.atan2(16.0, 6.0)) - 90, 0, 0))
        # kapliczka na szczycie
        with s.uklad(pos=(0, 16.0, -5.0)):
            s.blok("Kapliczka", (0, 3.5, 0), (13.0, 7.0, 9.0), "dzungla_kamien", "Slate")
            s.blok("Kapliczka dach", (0, 7.4, 0), (14.6, 0.9, 10.6), "dzungla_kamien_jasny", "Slate")
            s.blok("Kapliczka dach", (0, 8.4, 0), (10.0, 1.2, 7.0), "dzungla_kamien", "Slate")
            s.naroznik("Kapliczka szczyt", (0, 9.8, 0), (3.0, 2.0, 3.0), "dzungla_zloto", "Slate", rot=(0, 45, 0))
            with s.cechy(cien=False):
                s.blok("Kapliczka wejście", (0, 2.6, 4.52), (4.0, 5.2, 0.1), "tusz")
                for sx in (-4.2, 4.2):
                    s.blok("Kapliczka znak", (sx, 4.5, 4.55), (1.4, 1.4, 0.1), "dzungla_woda", "Neon", rot=(0, 0, 45))
                _liany(s, rnd, -5.6, 0, 3.6, 7.0, n=2, r=0.6)
                _liany(s, rnd, 5.6, 0, 3.6, 7.0, n=1, r=0.6)
        with s.cechy(cien=False):
            for sx in (-1, 1):
                _liany(s, rnd, sx * 14.0, 0, 10.0, 7.8, n=1, r=0.8)
    return 26.0 * k, 21.0 * k


def wodospad(s, rnd, pos, k=1.0, ry=0.0):
    """Wodospad z omszałej skały (front +Z ku placowi): trzy bloki urwiska w kontrze, mech i krzaki na krawędzi, strumień
    (jasna woda i biała smuga, lekko przezroczyste), sadzawka z pianą u stóp. Wys. ok. 34·k. ok. 16 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        for px, w, h, rr in ((-11.0, 13.0, 30.0, -4), (0.0, 12.0, 34.0, 2), (11.5, 13.0, 27.0, 5)):
            s.blok("Urwisko", (px, h / 2.0 - 1.0, -4.0), (w, h + 2.0, 12.0), "dzungla_kamien_ciemny" if px else "dzungla_kamien",
                   "Slate", rot=(0, rnd.uniform(-6, 6), rr))
            with s.cechy(cien=False):
                s.blok("Urwisko mech", (px, h + 0.4, -3.5), (w + 0.6, 1.2, 12.4), "dzungla_mech", rot=(0, 0, rr))
        with s.cechy(cien=False):
            s.blok("Wodospad", (0, 16.5, 2.3), (6.0, 34.0, 1.2), "dzungla_woda_jasna", alfa=0.12)
            s.blok("Wodospad smuga", (0.6, 16.5, 3.0), (2.2, 34.0, 0.6), "dzungla_piana", alfa=0.2)
            s.walec("Sadzawka", (0, 0.04, 8.0), 9.0, 0.12, "dzungla_woda", os="y")
            s.walec("Sadzawka piana", (0, 0.1, 4.0), 3.6, 0.2, "dzungla_piana", os="y")
            s.kula("Piana", (0, 0.9, 3.4), 3.4, "dzungla_piana", alfa=0.35)
            for sx in (-8.0, 8.5):
                roslina_dzungli(s, rnd, (sx, 0.0, 7.0), 1.1)
    return 34.0 * k, 18.0 * k


def kwiat_swiecacy(s, rnd, pos, k=1.0, ry=0.0):
    """Kępa świecących kwiatów (Neon, nisko): trzy łodygi, kielichy w dwóch kolorach, dwa liście. 8 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.uklad(skala=k), s.cechy(cien=False):
        for i in range(3):
            a = math.radians(120 * i + rnd.uniform(-25, 25))
            h = rnd.uniform(1.4, 2.4)
            px, pz = 0.7 * math.cos(a), 0.7 * math.sin(a)
            s.belka("Kwiat łodyga", (0, 0, 0), (px, h, pz), 0.18, "dzungla_liana", "SmoothPlastic")
            s.blok("Kwiat kielich", (px, h + 0.2, pz), (0.75, 0.55, 0.75), "dzungla_kwiat_neon" if i != 1 else "dzungla_kwiat_zolty",
                   "Neon", rot=(rnd.uniform(-15, 15), 45, rnd.uniform(-15, 15)))
        for sx in (-1, 1):
            s.klin("Kwiat liść", (sx * 0.8, 0.35, 0), (0.9, 0.7, 1.6), "dzungla_lisc", rot=(0, 90 * sx, 0))
    return 2.8 * k, 1.2 * k


def kepa_swiecacych(s, rnd, pos, k=1.0, ry=0.0):
    """Dwa świecące kwiaty mapy Dżungli (swiat/dzungla_pas/rosliny.swiecacy_kwiat: różowy i żółty, Neon) obok siebie.
    8 części."""
    x, y, z = pos
    a = math.radians(rnd.uniform(0, 360))
    for i, kol in enumerate(("dz_kwiat_rozowy", rnd.choice(("dz_kwiat_jarzacy", "dz_kwiat_rozowy")))):
        d = 0.7 * k * (1 if i else -1)
        ros_dzungli.swiecacy_kwiat(s, rnd, (x + d * math.cos(a), y, z + d * math.sin(a)), k * rnd.uniform(0.95, 1.2), ry, kol)
    return 2.8 * k, 1.6 * k


def drzewo_dzungli(s, rnd, pos, k=1.0, ry=0.0, f=1.0):
    """Drzewo dżungli: pień z 2 segmentów w kontrze na czterech korzeniach-skrzydłach, dwie płaskie korony-parasole
    (ciemny spód, jasny wierzch), opadająca liana. Wys. ok. 27·k. ok. 11 części."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    kor = (ros_lasu.odcien(s, "dzungla_lisc", f * 0.8), ros_lasu.odcien(s, "dzungla_lisc_jasny", f * 0.85))
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        for i in range(4):
            with s.uklad(obrot=(0, 90 * i + rnd.uniform(-15, 15), 0)):
                s.klin("Korzeń skrzydło", (0, 1.4 * k, 1.6 * k), (0.6 * k, 2.8 * k, 2.4 * k), "drewno_ciemne", "Wood", rot=(0, 180, 0))
        xe, ye, _ = lamana(s, "Pień", [(13.0 * k, 1.9 * k, zn * rnd.uniform(3, 6)), (11.0 * k, 1.5 * k, -zn * rnd.uniform(5, 9))],
                           "drewno_ciemne", "Wood", start=(0.0, -0.4))
        with s.uklad(pos=(xe, ye, 0), obrot=(rnd.uniform(-3, 3), rnd.uniform(0, 90), -zn * rnd.uniform(2, 5))):
            s.blok("Korona spód", (0, 0.4 * k, 0), (17.0 * k, 1.8 * k, 15.0 * k), kor[0])
            s.blok("Korona wierzch", (0.6 * zn * k, 2.0 * k, 0.4 * k), (11.0 * k, 1.6 * k, 10.0 * k), kor[1], rot=(0, 30, 0))
            s.blok("Korona niższa", (-zn * 6.0 * k, -4.0 * k, 2.0 * k), (8.0 * k, 1.4 * k, 7.0 * k), kor[0], rot=(0, 15, zn * 6))
        with s.cechy(cien=False):
            s.belka("Liana", (xe * 0.8 + zn * 4.0 * k, ye - 0.5, 1.0 * k), (xe * 0.5 + zn * 4.4 * k, ye * 0.35, 1.4 * k), 0.4 * k,
                    "dzungla_liana", "SmoothPlastic")
    return 27.0 * k, 8.5 * k


def kolumna_zlamana(s, rnd, pos, k=1.0, ry=0.0, stoi=False):
    """Złamana kolumna: niski trzon (albo wysoki, gdy stoi), leżące bębny, mech. 4–5 części."""
    x, y, z = pos
    h = (rnd.uniform(6.0, 9.0) if stoi else rnd.uniform(1.6, 2.6)) * k
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.walec("Kolumna trzon", (0, h / 2.0, 0), 1.3 * k, h, "dzungla_kamien", "Slate", os="y", rot=(rnd.uniform(-3, 3), 0, rnd.uniform(-4, 4)))
        with s.cechy(cien=False):
            s.walec("Kolumna mech", (0.2, h + 0.1, 0), 1.0 * k, 0.25, "dzungla_mech", os="y")
        s.walec("Kolumna bęben", (2.8 * k, 1.15 * k, 0.8 * k), 1.15 * k, 2.2 * k, "dzungla_kamien_jasny", "Slate", os="x",
                rot=(0, rnd.uniform(-40, 40), 0))
        if not stoi:
            s.walec("Kolumna bęben", (-2.4 * k, 1.1 * k, -1.2 * k), 1.1 * k, 2.0 * k, "dzungla_kamien", "Slate", os="z",
                    rot=(0, rnd.uniform(-30, 30), 0))
    return h + 0.3, 3.8 * k


def brama_ruin(s, rnd, pos, k=1.0, ry=0.0):
    """Ruina bramy dziedzińca (front +Z ku placowi): próg, dwa filary z głowicami w kontrze, pęknięte nadproże z jarzącym
    się znakiem (jak znaki świątyni) i mchem, liany z nadproża, odłamek u stóp. Wys. ok. 17·k. 15 części."""
    x, y, z = pos
    zn = rnd.choice((-1, 1))
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        s.blok("Brama próg", (0, 0.5, 0), (16.0, 1.0, 5.0), "dzungla_kamien_ciemny", "Slate")
        for sx in (-1, 1):
            with s.uklad(pos=(sx * 5.6, 1.0, 0), obrot=(rnd.uniform(-2, 2), 0, sx * zn * rnd.uniform(1, 3))):
                s.blok("Brama filar", (0, 6.5, 0), (2.6, 13.0, 2.6), "dzungla_kamien", "Slate")
                s.blok("Brama głowica", (0, 13.4, 0), (3.4, 0.8, 3.4), "dzungla_kamien_jasny", "Slate")
        with s.uklad(pos=(0, 15.6, 0), obrot=(0, rnd.uniform(-3, 3), zn * rnd.uniform(2, 4))):
            s.blok("Brama nadproże", (0, 1.2, 0), (15.0, 2.4, 3.2), "dzungla_kamien", "Slate")
            with s.cechy(cien=False):
                s.blok("Brama mech", (zn * 2.0, 2.6, 0), (8.0, 0.4, 3.4), "dzungla_mech")
                s.blok("Brama znak", (0, 1.2, 1.65), (1.6, 1.6, 0.1), "dzungla_woda", "Neon", rot=(0, 0, 45))
        with s.cechy(cien=False):
            _liany(s, rnd, -3.2, 2.0, 1.2, 13.6, n=1, r=0.6)
            _liany(s, rnd, 3.6, 2.0, 1.2, 13.6, n=2, r=0.6)
        s.blok("Brama odłamek", (zn * 8.6, 0.9, 2.4), (3.2, 1.8, 2.6), "dzungla_kamien_jasny", "Slate",
               rot=(rnd.uniform(-8, 8), rnd.uniform(10, 40), rnd.uniform(-6, 6)))
    return 17.6 * k, 9.0 * k


# =========================================================================== PUSTYNIA — dziedziniec słonecznego zegara
# Rodziny mapy Pustyni (swiat/pustynia_pas: rosliny.py, struktury.py, miejsca.py) są tylko importowane; tu są cienkie
# opakowania (pozycja, obrót, front ku placowi) i rzeczy areny: blok obręczy, Wielka Klepsydra w wersji tła i dalekie
# sylwety mes i piramid. Styl Candy Sky (swiat/pustynia_pas/STYL_CANDY.md): SmoothPlastic, pastele pu_*, Neon tylko w
# kryształach, oczach kotów i klejnotach.
PIRAMIDA_AREN = ("pustynia_lila_cien", "pu_koral", "pu_lila", "pu_sol_roz", "pu_turkus", "pu_ochra_jasna")


def piaskowiec_obreczy(s, rnd, pos, k=1.0, ry=0.0):
    """Niski blok piaskowca obręczy (≤ 0,9 wys.): blok w odcieniu herbatnika z kremową czapką, co któryś z pastelową
    pralinką obok. 2–3 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(rnd.uniform(-3, 3), ry, rnd.uniform(-3, 3))), s.cechy(cien=False):
        s.blok("Piaskowiec obręczy", (0, 0.3 * k, 0), (2.4 * k, 0.75 * k, 1.3 * k), rnd.choice(("pu_herbatnik", "pu_ochra", "pu_herbatnik")))
        s.blok("Piaskowiec czapka", (0, 0.74 * k, 0), (2.6 * k, 0.16 * k, 1.5 * k), "pu_smietana")
        if rnd.random() < 0.34:
            s.kula("Pralinka", (1.75 * k, 0.25 * k, 0.1 * k), 1.0 * k, rnd.choice(("pu_lila", "pu_turkus_jasny", "pu_koral_jasny")))
    return 0.9 * k, 1.6 * k


def piramida_areny(s, rnd, pos, k=1.0, ry=0.0):
    """Pastelowa Piramida schodkowa mapy (struktury.piramida_candy, front ze schodami +Z ku placowi) — najniższy stopień
    w lila w cieniu, żeby za walczącymi nie stał piaskowiec w tonie potworów. Wys. ok. 44,5·k. ok. 133 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        h, _, zf = str_pustyni.piramida_candy(s, rnd, kolory=PIRAMIDA_AREN)
    return h * k, 25.5 * k


def posag_sfinksa(s, rnd, pos, k=1.0, ry=0.0, kolor="pu_ochra_jasna"):
    """Posąg siedzącego kota-sfinksa mapy (miejsca.posag_kota) obrócony frontem na +Z (ku placowi): cokół z turkusowym
    pasem, jarzące się oczy; kolor = kamień posągu. Wys. ok. 12,4·k. 17 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        h = mie_pustyni.posag_kota(s, rnd, (0.0, 0.0, 0.0), k, -90.0, kolor=kolor)
    return h, 2.3 * k


def obelisk_pustyni(s, rnd, pos, k=1.0, ry=0.0, krysztal=True):
    """Obelisk z piaskowca mapy (miejsca.obelisk): cokół, trzon, turkusowy pas, złoty szczyt i jarzący się kryształ.
    Wys. ok. (10,5 + 3,4)·k. 8–9 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.uklad(skala=k):
        h = mie_pustyni.obelisk(s, rnd, (0.0, 0.0, 0.0), 10.5, 0.0, krysztal=krysztal)
    return h * k, 2.2 * k


def klepsydra_areny(s, rnd, pos, k=1.0, ry=0.0):
    """Wielka Klepsydra w wersji tła (jak miejsca.wielka_klepsydra mapy, bez lukru i pralinek): schodkowy cokół
    z krążków, złote płyty, trzy turkusowe słupy z gałkami, dwie szklane bańki ze złotym piaskiem, jarząca się strużka,
    kula i słońce z klejnotem na szczycie. Wys. ok. 36·k. 19 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.uklad(skala=k):
        y = 0.0
        for i, (r, h, kol) in enumerate(((8.6, 1.2, "pu_ochra"), (7.2, 1.2, "pu_kafel_krem"), (5.9, 1.0, "pu_turkus"))):
            s.walec("Klepsydra cokół", (0, y + h / 2.0 - (0.5 if i == 0 else 0.0), 0), r, h + (1.0 if i == 0 else 0.0), kol, os="y",
                    rot=(0, 15 + 20 * i, 0))
            y += h
        s.walec("Klepsydra płyta", (0, 4.0, 0), 5.6, 1.0, "pu_zloto", os="y", rot=(0, 25, 0))
        for i in range(3):
            a = math.radians(120 * i + 30)
            s.walec("Klepsydra słup", (5.0 * math.cos(a), 17.5, 5.0 * math.sin(a)), 0.5, 26.0, "pu_turkus", os="y")
            with s.cechy(cien=False):
                s.kula("Klepsydra gałka", (5.0 * math.cos(a), 17.5, 5.0 * math.sin(a)), 1.5, "pu_zloto")
        s.walec("Klepsydra płyta", (0, 31.0, 0), 5.6, 1.0, "pu_zloto", os="y", rot=(0, 25, 0))
        s.kula("Klepsydra szczyt", (0, 32.7, 0), 2.6, "pu_turkus_jasny")
        s.kula("Klepsydra piasek", (0, 8.6, 0), 8.0, "pu_zloto")
        s.kula("Klepsydra piasek", (0, 23.2, 0), 6.4, "pu_zloto")
        s.walec("Klepsydra szyjka", (0, 17.5, 0), 1.0, 2.6, "pu_turkus", os="y")
        with s.cechy(cien=False):
            s.walec("Klepsydra słońce", (0, 35.0, 0), 1.3, 0.4, "pu_zloto", os="z")
            s.blok("Klepsydra klejnot", (0, 35.0, 0.3), (0.7, 0.7, 0.7), "pu_rozowy", "Neon", rot=(35, 45, 0))
            s.walec("Klepsydra strużka", (0, 15.0, 0), 0.28, 9.0, "pu_zloto", "Neon", os="y")
            s.kula("Klepsydra bańka", (0, 10.5, 0), 11.4, "pu_lod", alfa=0.55)
            s.kula("Klepsydra bańka", (0, 24.5, 0), 11.4, "pu_lod", alfa=0.55)
    return 36.3 * k, 8.6 * k


def skala_pustyni(s, rnd, pos, k=1.0, ry=0.0, wariant="mesa", t=0.0, kolory=None):
    """Skały ściany areny z przepisów mapy (struktury.py A–E i rosliny.mesa_tort), front (+Z) ku placowi: mesa-tort,
    butte-schodki, grupa hoodoo, mesa rozłupana, skała z nawisem. t = perspektywa powietrzna (0 przód … 0,5 tło).
    Zwraca (wysokość, promień)."""
    kol = tuple(kolory or ("pu_koral", "pu_ochra", "pu_lila"))
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        p = (0.0, 0.0, 0.0)
        if wariant == "mesa":
            h, r = ros_pustyni.mesa_tort(s, rnd, p, 7.0 * k, 18.0 * k, kolory=kol + ("pu_koral_jasny",), f=1.0 - 0.1 * t)
            return h + 2.0 * k, 10.0 * k
        if wariant == "butte":
            str_pustyni.butte_schodki(s, rnd, p, 8.0 * k, 18.0 * k, kol, t=t)
            return 21.0 * k, 11.0 * k
        if wariant == "hoodoo":
            str_pustyni.hoodoo_grupa(s, rnd, p, 3.0 * k, 14.0 * k, kol, t=t)
            return 16.5 * k, 12.5 * k
        if wariant == "rozlupana":
            str_pustyni.mesa_rozlupana(s, rnd, p, 10.0 * k, 16.0 * k, kol, t=t)
            return 16.5 * k, 12.0 * k
        if wariant == "nawis":
            str_pustyni.skala_nawis(s, rnd, p, 12.0 * k, 14.0 * k, kol, t=t)
            return 14.6 * k, 10.5 * k
    raise ValueError(wariant)


WYS_SKAL = {"mesa": (21.2, 10.0), "butte": (21.0, 11.0), "hoodoo": (16.5, 12.5), "rozlupana": (16.5, 12.0), "nawis": (14.6, 10.5)}


def mesa_daleka(s, rnd, pos, k, kolor):
    """Daleka sylweta mesy: szeroki walec, węższy na nim i jaśniejsza polewa (bez cienia). 3 części."""
    x, y, z = pos
    r, h = 13.0 * k, 16.0 * k
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 90), 0)), s.cechy(cien=False):
        s.walec("Mesa daleka", (0, h * 0.3, 0), r, h * 0.6, kolor, os="y")
        s.walec("Mesa daleka", (r * 0.1, h * 0.75, 0), r * 0.8, h * 0.3 + 0.1, cien(s, kolor, 1.03), os="y")
        s.walec("Mesa daleka polewa", (r * 0.1, h * 0.92, 0), r * 0.84, h * 0.06, mieszaj(s, kolor, "pu_smietana", 0.55), os="y")
    return h, r


def piramida_daleka(s, rnd, pos, k, kolor, ry=0.0):
    """Daleka sylweta piramidy schodkowej: trzy malejące stopnie i ostrosłup (bez cienia). 7 części."""
    x, y, z = pos
    b, h = 30.0 * k, 7.0 * k
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)), s.cechy(cien=False):
        for i in range(3):
            w = b * (1.0 - 0.24 * i)
            s.blok("Piramida daleka", (0, h * (i + 0.5), 0), (w, h, w), cien(s, kolor, 1.0 - 0.03 * i))
        s.ostroslup("Piramida daleka szczyt", (0, 3 * h, 0), b * 0.26, b * 0.26, h * 1.3, mieszaj(s, kolor, "pu_zloto", 0.25))
    return 4.3 * h, b / 2.0


# ------------------------------------------------------------------ Góry (21.12.2026, propozycja)
# Bryły mapy Gór (swiat/gory_pas/bryly.py, język D-314: skała, nie budowla — głazy z obróconych bloków, turnie z krzywym
# czubkiem, śnieg tylko jako czapy) są tylko importowane. bryly.* biorą (x, z) w bieżącym układzie, więc każde
# opakowanie stawia je w s.uklad(pos, obrot, skala) w punkcie (0, 0). Front (+Z) ku placowi tam, gdzie ma znaczenie.

def glaz_gor(s, rnd, pos, k=1.0, ry=0.0, snieg=None):
    """Poszarpany głaz z odłamkiem, czasem z mchem albo czapą śniegu. Wys. ok. 2,4·k. 2–4 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        bry_gor.glaz(s, rnd, 0.0, 0.0, 1.4, mech=rnd.choice((None, "gr_mech_jasny")) if snieg is None else None,
                     snieg=rnd.random() < 0.4 if snieg is None else snieg)
    return 2.4 * k, 2.4 * k


def wrzos_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Kępa wrzosu, co druga z szarotką. 3–5 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k), s.cechy(cien=False):
        bry_gor.wrzos(s, rnd, 0.0, 0.0, 0.0, szarotka=rnd.random() < 0.5)
    return 0.5 * k, 1.3 * k


def kosowka_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Kosodrzewina z trzech niskich kul. 3 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        bry_gor.kosowka(s, rnd, 0.0, 0.0, 0.0, k)
    return 0.9 * k, 2.6 * k


def kopczyk_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Szlakowy kopczyk z płaskich kamieni z chorągiewką w barwie cukierka. 5–7 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        bry_gor.kopczyk(s, rnd, 0.0, 0.0, 2.6, flaga=rnd.choice(FLAGI_GOR), snieg=rnd.random() < 0.4)
    return 5.0 * k, 1.2 * k


def bela_siana_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Bela siana jak pianka (krem z różowym paskiem). 2 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        bry_gor.bela_siana(s, rnd, 0.0, 0.0, 0.0)
    return 2.5 * k, 1.6 * k


def owca_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Kamienna owca-głaz z mchem na grzbiecie (łeb na +Z). 8 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        bry_gor.owca(s, rnd, 0.0, 0.0, 0.0, k)
    return 3.4 * k, 2.2 * k


def slup_dzwonka_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Słup z dzwonkiem z brązu na czerwonej wstążce. 6 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        bry_gor.slup_dzwonka(s, rnd, 0.0, 0.0, 5.2)
    return 5.6 * k, 1.8 * k


def swierk_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Kanciasty świerk z ostrosłupów w trzech piętrach, czasem z czapą śniegu. 4–5 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        bry_gor.swierk(s, rnd, 0.0, 0.0, -0.2, 14.0 * k, pietra=3, snieg=rnd.random() < 0.5)
    return 14.0 * k, 3.6 * k


def menhir_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Menhir z granitu z czapą śniegu i świecącą runą po stronie +Z (ku placowi). Wys. ok. 7,6·k. 9–10 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        bry_gor.menhir(s, rnd, 0.0, 0.0, 7.0, 0.0, snieg=True, mech=True, runa=True)
    return 7.8 * k, 1.8 * k


def turnia_gor(s, rnd, pos, k=1.0, ry=0.0, t=0.0):
    """Turnia ściany areny: szczyt z krzywym czubkiem, nierówną czapą śniegu i głazem u stóp. Wys. ok. 24·k. 7–9 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        wys = 24.0 * k * rnd.uniform(0.85, 1.15)
        bry_gor.turnia(s, rnd, 0.0, 0.0, -0.5, 18.0 * k, 14.0 * k, wys, czubek=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.3)),
                       snieg=rnd.uniform(0.28, 0.4), ry=rnd.uniform(-20, 20))
        bry_gor.glaz(s, rnd, rnd.uniform(-5, 5) * k, 6.5 * k, 2.4 * k, snieg=False, odlamki=0)
    return 24.0 * k * 1.15, 10.0 * k


def dzwonnica_hali(s, rnd, pos, k=1.0, ry=0.0):
    """Znak tła areny: na kopcu z głazów drewniana dzwonnica z czerwonym daszkiem i wielkim dzwonem z brązu
    (dzwon Strażnika Gór — Kamienny Pasterz bije w niego przy pierwszym wejściu). Front +Z. Wys. ok. 15·k. ok. 22 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0), skala=k):
        for i, (x, z, r) in enumerate(((0, 0, 3.4), (-3.2, 1.0, 2.2), (3.0, 1.4, 2.0), (0.6, -2.6, 2.4))):
            bry_gor.glaz(s, rnd, x, z, r, wys=r * 0.9, y=-0.6, snieg=(i == 3), odlamki=0, pochyl=8.0)
        y0 = 2.0
        for zn in (-1, 1):
            s.blok("Dzwonnica słup", (zn * 2.6, y0 + 4.2, 0), (0.7, 8.4, 0.7), "go_bal", rot=(0, 0, zn * -4))
            s.blok("Dzwonnica zastrzał", (zn * 2.0, y0 + 1.6, 0), (0.4, 3.4, 0.4), "go_bal_ciemny", rot=(0, 0, zn * 32))
        s.blok("Dzwonnica belka", (0, y0 + 8.3, 0), (6.6, 0.7, 0.8), "go_bal_ciemny")
        s.dach_dwuspadowy("Dzwonnica dach", (0, y0 + 8.7, 0), 7.6, 1.6, 2.2, 0.4, "go_dach", "SmoothPlastic", okap=0.6, kalenica="go_dach_cien")
        s.blok("Dzwonnica śnieg", (0, y0 + 11.0, 0), (7.4, 0.4, 1.0), "go_snieg")
        bry_gor.dzwon(s, 0.0, y0 + 7.95, 0.0, 2.1, serce=True)
        with s.cechy(kolizja=False, cien=False):
            bry_gor.choragiewki(s, rnd, (-2.6, y0 + 7.6, 0.4), (-7.5, 1.6, 3.0), zwis=0.8, n=5)
            bry_gor.choragiewki(s, rnd, (2.6, y0 + 7.6, 0.4), (7.5, 1.6, 3.0), zwis=0.8, n=5)
    return 13.5 * k, 6.0 * k


def szalas_gor(s, rnd, pos, k=1.0, ry=0.0):
    """Szałas pasterski z czerwonym dachem (front z drzwiami +Z) i belą siana obok. ok. 12 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        bry_gor.szalas(s, rnd, 0.0, 0.0, -0.2, 0.0, k, snieg=True)
        bry_gor.bela_siana(s, rnd, 5.6 * k, 2.4 * k, 70.0)
    return 8.2 * k, 5.6 * k


def krzywy_rog(s, rnd, pos, k=1.0, ry=0.0):
    """Krzywy Róg — szczyt na osi tła (kulisa mapy Gór w wersji areny): wysoka turnia z czubkiem przegiętym w bok,
    dwie niższe turnie u ramion i czapy śniegu. Wys. ok. 52·k. ok. 25 części."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        bry_gor.turnia(s, rnd, 0.0, 0.0, -1.0, 46.0 * k, 34.0 * k, 52.0 * k, czubek=(0.62, 0.1), snieg=0.36)
        bry_gor.turnia(s, rnd, -24.0 * k, -4.0 * k, -1.0, 30.0 * k, 24.0 * k, 30.0 * k, czubek=(-0.3, 0.0), snieg=0.3, ry=12.0)
        bry_gor.turnia(s, rnd, 23.0 * k, -2.0 * k, -1.0, 28.0 * k, 22.0 * k, 26.0 * k, czubek=(0.4, 0.2), snieg=0.3, ry=-15.0)
    return 52.0 * k, 36.0 * k


def turnia_daleka(s, rnd, pos, k, kolor, ry=0.0):
    """Daleka sylweta turni w mgle: krzywy szczyt i czapa śniegu w kolorach mgły (bez cienia). 5 części."""
    with s.cechy(cien=False):
        bry_gor.turnia(s, rnd, pos[0], pos[2], pos[1] - 1.0, 40.0 * k, 32.0 * k, 38.0 * k * rnd.uniform(0.8, 1.25),
                       czubek=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.3)), kolory=(kolor, kolor, cien(s, kolor, 0.96), kolor),
                       snieg=rnd.uniform(0.25, 0.4), ry=ry, snieg_kolor="gory_sylweta_snieg")
    return 38.0 * k, 20.0 * k


# =========================================================================== BAGNO Candy Sky (24.12.2026)
def drzewo_candy(s, rnd, pos, k=1.0, ry=0.0, y_wody=-1.8):
    """Drzewo jak na mapie Bagna w Candy Sky: lekko przechylony brązowy pień, korona z trzech kul i cztery zwisy
    mchu. Wys. ok. 21·k. 10 części."""
    x, _, z = pos
    zielenie = ["korona_c1", "korona_c2", "korona_c3"]
    rnd.shuffle(zielenie)
    with s.uklad(pos=(x, y_wody, z), obrot=(0, ry, _kontra(rnd, 2, 5))), s.uklad(skala=k):
        s.walec("Pień", (0, 6.5, 0), 0.85, 13.6, "bagno_kora", os="y")
        s.walec("Korzeń", (0, 0.7, 0), 1.5, 1.8, "bagno_kora", os="y")
        s.belka("Konar", (0, 9.0, 0), (2.8, 13.2, 0.4), 0.6, "bagno_kora", "SmoothPlastic")
        s.kula("Korona", (-0.6, 15.6, 0), 9.6, zielenie[0])
        s.kula("Korona", (3.8, 14.0, 0.8), 6.8, zielenie[1])
        s.kula("Korona", (-4.2, 13.4, -0.6), 6.0, zielenie[2])
        for dx, dz, dl in ((-5.6, 1.6, 4.6), (-2.4, 3.6, 3.4), (2.6, 3.4, 4.2), (5.6, 1.2, 3.0)):
            s.blok("Mech zwis", (dx, 12.6 - dl / 2.0, dz), (0.7, dl, 0.7), "bagno_broda")
    return 21.0 * k, 8.0 * k


def sylweta_candy(s, rnd, pos, k, kolor):
    """Daleka sylweta: pień i dwie kule korony w jednym odcieniu mgły. 3 części."""
    x, y, z = pos
    with s.uklad(pos=(x, y, z), obrot=(0, rnd.uniform(0, 360), 0)), s.cechy(cien=False):
        s.blok("Sylweta pień", (0, 6.0 * k, 0), (1.6 * k, 12.0 * k, 1.6 * k), cien(s, kolor, 0.86))
        s.kula("Sylweta korona", (0, 15.0 * k, 0), 12.0 * k, kolor)
        s.kula("Sylweta korona", (rnd.choice((-1, 1)) * 5.4 * k, 12.0 * k, 0), 8.0 * k, kolor)
    return 21.0 * k, 9.0 * k


def lotos(s, rnd, pos, k=1.0, y_wody=-1.8):
    """Duży kwiat lotosu na liściu: dwa wieńce płatków i żółty środek; płasko przy wodzie (wys. ok. 2·k). 10 części."""
    x, _, z = pos
    kol = rnd.choice((("kwiat_platek", "kwiat_platek_jasny"), ("kwiat_platek_jasny", "biel")))
    with s.uklad(pos=(x, y_wody, z), obrot=(0, rnd.uniform(0, 72), 0)), s.uklad(skala=k), s.cechy(cien=False):
        s.walec("Liść lotosu", (0, 0.12, 0), 2.6, 0.16, "bagno_trawa_jasna", os="y")
        for i in range(5):
            with s.uklad(obrot=(0, 72 * i, 0)):
                s.blok("Płatek", (1.35, 0.75, 0), (1.9, 0.24, 1.0), kol[0], rot=(0, 0, 32))
        for i in range(3):
            with s.uklad(obrot=(0, 120 * i + 36, 0)):
                s.blok("Płatek", (0.62, 1.15, 0), (1.3, 0.22, 0.8), kol[1], rot=(0, 0, 58))
        s.kula("Kwiat środek", (0, 1.05, 0), 0.95, "kwiat_srodek")


def chata_latarnia(s, rnd, pos, k=1.0, ry=0.0, y_wody=-1.8):
    """Landmark areny Bagna — Chata-Latarnia (front +Z ku placowi): wielki liść grzybienia, pale i pomost, piętrowy dom
    z okrągłymi oknami pod różowym dachem z lukrem, obok wieżyczka z wielką zieloną latarnią. Wys. ok. 36·k."""
    x, _, z = pos
    with s.uklad(pos=(x, y_wody, z), obrot=(0, ry, 0)), s.uklad(skala=k):
        with s.cechy(cien=False):
            s.walec("Liść olbrzym", (0, 0.2, 0), 15.0, 0.3, "bagno_trawa", os="y")
            s.walec("Liść olbrzym środek", (0, 0.4, 0), 11.0, 0.12, "bagno_trawa_jasna", os="y")
        for px in (-8.0, -2.7, 2.7, 8.0):
            for pz in (-4.6, 4.6):
                s.walec("Chata pal", (px, 2.6, pz), 0.65, 5.6, "bagno_kora", os="y")
        s.blok("Chata pomost", (0, 5.6, 0.8), (20.0, 0.8, 13.0), "bagno_deska")
        s.blok("Chata pomost rant", (0, 5.0, 0.8), (20.6, 0.5, 13.6), "bagno_deska_ciemna")
        # parter i piętro
        s.blok("Chata ściana", (-1.6, 10.4, 0), (12.4, 8.8, 9.0), "chata_krem")
        for sx in (-7.8, 4.6):
            s.blok("Chata słup", (sx, 10.4, 4.55), (0.7, 8.8, 0.3), "bagno_deska_ciemna")
        s.blok("Chata gzyms", (-1.6, 15.0, 0), (13.6, 0.7, 10.2), "bagno_deska_ciemna")
        s.blok("Chata drzwi", (-1.6, 8.6, 4.6), (3.2, 5.2, 0.3), "bagno_deska_ciemna")
        s.walec("Chata drzwi łuk", (-1.6, 11.2, 4.6), 1.6, 0.3, "bagno_deska_ciemna", os="z")
        for wx in (-5.4, 2.2):
            s.walec("Chata rama", (wx, 11.2, 4.6), 1.45, 0.3, "bagno_deska_ciemna", os="z")
            s.walec("Chata okno", (wx, 11.2, 4.75), 1.05, 0.2, "neon_okno", "Neon", os="z")
        # różowy dach: dwa piętra ostrosłupów z kremowym lukrem na okapach
        s.blok("Dach lukier", (-1.6, 15.6, 0), (15.4, 0.7, 12.0), "chata_lukier")
        s.ostroslup("Dach", (-1.6, 15.9, 0), 7.4, 5.8, 8.2, "chata_dach")
        s.blok("Facjatka", (-1.6, 18.0, 4.0), (4.4, 3.4, 2.6), "chata_krem")
        s.walec("Chata rama", (-1.6, 18.2, 5.35), 1.15, 0.2, "bagno_deska_ciemna", os="z")
        s.walec("Chata okno", (-1.6, 18.2, 5.48), 0.8, 0.14, "neon_okno", "Neon", os="z")
        s.ostroslup("Dach", (-1.6, 19.7, 4.0), 2.8, 1.8, 2.6, "chata_dach")
        s.blok("Dach lukier", (-1.6, 23.4, 0), (4.6, 0.6, 3.8), "chata_lukier")
        s.ostroslup("Dach", (-1.6, 23.7, 0), 2.1, 1.7, 4.6, "chata_dach_ciemny")
        s.kula("Dach gałka", (-1.6, 28.6, 0), 1.5, "kwiat_srodek")
        # wieżyczka z latarnią
        s.blok("Wieżyczka", (7.8, 15.0, -0.6), (4.6, 18.0, 4.6), "chata_krem")
        for yy in (11.0, 17.0):
            s.blok("Wieżyczka pas", (7.8, yy, -0.6), (5.0, 0.6, 5.0), "bagno_deska_ciemna")
        s.blok("Wieżyczka galeria", (7.8, 24.4, -0.6), (7.0, 0.8, 7.0), "bagno_deska")
        for dx in (-2.6, 2.6):
            for dz in (-2.6, 2.6):
                s.blok("Latarnia słupek", (7.8 + dx, 27.4, -0.6 + dz), (0.6, 5.2, 0.6), "bagno_deska_ciemna")
        with s.cechy(cien=False):
            s.kula("Latarnia Topieli", (7.8, 27.4, -0.6), 4.2, "neon_ognik", "Neon")
        s.blok("Dach lukier", (7.8, 30.2, -0.6), (8.0, 0.6, 8.0), "chata_lukier")
        s.ostroslup("Dach", (7.8, 30.5, -0.6), 3.7, 3.7, 5.6, "chata_dach")
        s.kula("Dach gałka", (7.8, 36.4, -0.6), 1.2, "kwiat_srodek")
        # latarenki przy wejściu
        for lx in (-9.0, 4.0):
            s.blok("Latarenka słup", (lx, 7.6, 6.6), (0.4, 3.2, 0.4), "bagno_deska_ciemna")
            with s.cechy(cien=False):
                s.blok("Latarenka", (lx, 9.8, 6.6), (1.1, 1.3, 1.1), "neon_okno", "Neon", rot=(0, 45, 0))
    return 37.0 * k + y_wody, 13.0 * k

