# -*- coding: utf-8 -*-
"""LEŚNY TROLL w stylu Candy Sky — model POGLĄDOWY tylko dla Pawła (11.12.2026), nie do gry.

    python -B swiat/postacie/biblioteka/podglad_postaci.py --modul swiat/troll_candy_podglad/troll_candy.py --wyj <folder>

Paweł 11.12: „spróbuj mi pod ten nasz styl, nie używając […] referencji, tylko znając styl oraz ogólny zarys trolla,
stworzyć model trolla pod ten styl”. Model Karola (`swiat/postacie/lesny_troll.py`) zostaje bez zmian — stąd biorę
tylko szkielet (te same kości i stawy) i klipy, a wszystkie bryły są nowe:
- zaokrąglone kształty (kule i walce zamiast pudełek), grube, „zabawkowe” proporcje, większa głowa;
- duże błyszczące oczy z odblaskiem, różowe policzki, dwa kły — groźny, ale sympatyczny (jak koty i pety Candy Sky);
- soczysta, nasycona paleta odcinająca się od jasnozielonego lasu: skóra morski turkus, mech limonkowy,
  grzyby cukierkowo-różowe w białe kropki, maczuga karmelowa.
Status: propozycja (nie kanon).
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from swiat.postacie import lesny_troll as T  # noqa: E402
from swiat.postacie.biblioteka.postac import Postac, razy_wektor, macierz_obrotu  # noqa: E402

ID = "troll_candy"

PALETA = {
    "skora": "35B5A9", "skora_ciemna": "1F7D7E", "skora_jasna": "A6EED8",
    "mech": "A5E85A", "mech_ciemny": "5CC94A",
    "drewno": "E0943F", "drewno_ciemne": "9C5420", "przelom": "FFE0A8",
    "kosc": "FFF6E2", "bialko": "FFFFFF", "policzek": "FF8FB1",
    "grzyb": "FF4D7A", "grzyb_kropka": "FFFFFF", "brew": "174F5C",
}

S = 20  # segmenty kul i walców (gładko w kadrze)


def zbuduj():
    p = Postac(ID, "Leśny Troll (Candy Sky)", typ="stwor", skala=1.0, faza=0.07, paleta=PALETA)
    # szkielet identyczny jak u trolla Karola (te same klipy pasują 1:1)
    p.kosc("Biodra", "Root", staw=(0, T.Y_BIODRO, 0), czesc=(3.7, 1.4, 2.5), srodek=(0, 0.4, -0.1))
    p.kosc("Tulow", "Biodra", staw=T.TULOW_STAW, czesc=(4.3, 4.6, 3.0), srodek=(0, 2.2, 0.6), dl=1.2)
    p.kosc("Glowa", "Tulow", staw=T.SZYJA, czesc=T.GLOWA, srodek=T.GLOWA_SR)
    szczeka = (0.0, T.SZYJA[1] + T.GLOWA_SR[1] - 0.45, T.SZYJA[2] + T.GLOWA_SR[2] - 0.35)
    p.kosc("Szczeka", "Glowa", staw=szczeka, czesc=(2.0, 0.75, 1.9), srodek=(0, -0.55, 0.65), dl=0.4)
    for s, zn in (("L", 1.0), ("P", -1.0)):
        bark = (zn * T.X_BARK, T.BARK_L[1], T.BARK_L[2])
        p.kosc("Ramie" + s, "Tulow", staw=bark, czesc=T.RAMIE, srodek=(0, -0.95, 0))
        p.kosc("Przedramie" + s, "Ramie" + s, staw=(bark[0], T.Y_LOKIEC, bark[2]), czesc=T.PRZEDRAMIE,
               srodek=(0, -1.0, 0))
        p.kosc("Dlon" + s, "Przedramie" + s, staw=(bark[0], T.Y_NADGARSTEK, bark[2]), czesc=T.DLON,
               srodek=(0, -0.57, 0))
        p.kosc("Udo" + s, "Biodra", staw=(zn * T.X_NOGI, T.Y_BIODRO, 0), czesc=(1.75, 1.55, 1.75),
               srodek=(0, -0.7, 0))
        p.kosc("Golen" + s, "Udo" + s, staw=(zn * T.X_NOGI, T.Y_KOLANO, 0), czesc=(1.5, 1.35, 1.5),
               srodek=(0, -0.6, 0))
        p.kosc("Stopa" + s, "Golen" + s, staw=(zn * T.X_NOGI, T.Y_KOSTKA, 0), czesc=(1.6, 0.75, 2.1),
               srodek=(0, -0.375, 0.35))
    p.kosc("Maczuga", "DlonP", staw=T.CHWYT, dl=0.6)

    _nogi(p)
    _biodra(p)
    _tulow(p)
    _glowa(p)
    _rece(p)
    _maczuga(p)

    p.zaczep("RootAttachment", "Biodra", (0, -T.Y_BIODRO, 0))
    p.zaczep("GlowaAttachment", "Tulow", (0, 6.2, -0.6))
    p.zaczep("PyskAttachment", "Glowa", (0, T.GLOWA_SR[1] - 0.5, T.GLOWA_SR[2] + 1.0))
    p.zaczep("MaczugaAttachment", "Maczuga", razy_wektor(macierz_obrotu(*T.MACZUGA_OBROT), (0, T.MACZUGA_DL, 0)))

    T._klipy(p)
    p.ustaw_poze_renderu("idle", 0)
    return p


SLABOSCI = ["Model poglądowy: szkielet i klipy trolla Karola, bryły nowe; kolizje w klipach nie sprawdzane."]


# ---------------------------------------------------------------------------------------------------- pomocnicze
def _grzyb(p, nazwa, pos, h, r, rot=(0, 0, 0)):
    """Cukierkowy grzybek: biała nóżka, okrągły różowy kapelusz z białymi kropkami."""
    with p.uklad(pos=pos, obrot=rot):
        p.walec(nazwa + " nozka", (0, h / 2, 0), (r * 0.7, h, r * 0.7), "kosc", segm=12, faza=0.03)
        p.kula(nazwa + " kapelusz", (0, h + 0.1 * r, 0), (r * 2.2, r * 1.3, r * 2.2), "grzyb", "polysk", segm=S)
        for i, (x, y, z) in enumerate(((0.0, 0.62, 0.0), (0.62, 0.38, 0.25), (-0.5, 0.4, 0.45), (-0.2, 0.36, -0.68),
                                       (0.45, 0.33, -0.55))):
            p.kula(nazwa + " kropka %d" % i, (x * r, h + 0.1 * r + y * r, z * r), (r * 0.38, r * 0.2, r * 0.38),
                   "grzyb_kropka", "polysk", segm=10)


def _mech(p, nazwa, pos, size, rot=(0, 0, 0)):
    """Poducha mchu: miękka spłaszczona kula i kilka jaśniejszych kuleczek na wierzchu."""
    w, h, d = size
    with p.uklad(pos=pos, obrot=rot):
        p.kula(nazwa, (0, 0, 0), size, "mech_ciemny", segm=S)
        for i, (x, z, k) in enumerate(((-0.25, 0.15, 0.42), (0.22, -0.18, 0.36), (0.05, 0.25, 0.3),
                                       (0.3, 0.2, 0.26), (-0.3, -0.22, 0.28))):
            p.kula(nazwa + " kepa %d" % i, (x * w, h * 0.32, z * d), (w * k, h * 0.7, d * k * 0.9), "mech", segm=12)


# ---------------------------------------------------------------------------------------------------- bryły
def _nogi(p):
    for s, zn in (("L", 1.0), ("P", -1.0)):
        with p.na("Udo" + s, od="srodek"):
            p.kula("Udo", (0, 0.1, 0), (2.0, 2.0, 2.0), "skora", segm=S)
        with p.na("Golen" + s, od="srodek"):
            p.kula("Golen", (0, 0.05, 0), (1.9, 1.9, 1.9), "skora", segm=S)
            p.kula("Kolano", (0, 0.45, 0.72), (1.1, 0.7, 0.5), "skora_jasna", segm=14)
        with p.na("Stopa" + s, od="srodek", obrot=(0, zn * 14, 0)):
            p.kula("Stopa", (0, 0.05, 0.1), (1.9, 0.95, 2.4), "skora_ciemna", segm=S)
            for i, dx in enumerate((-0.55, 0.0, 0.55)):
                p.kula("Palec %d" % i, (dx, -0.08, 1.15), (0.55, 0.55, 0.5), "skora_ciemna", segm=12)
                p.kula("Pazur %d" % i, (dx, -0.08, 1.42), (0.3, 0.26, 0.2), "kosc", "polysk", segm=10)


def _biodra(p):
    with p.na("Biodra", od="srodek"):
        w, h, d = 3.7, 1.4, 2.5
        p.kula("Biodra", (0, 0.2, 0.1), (w + 0.2, h + 0.9, d + 0.6), "skora", segm=S)
        # pas z mchu i spódniczka z liści — liście zaokrąglone (spłaszczone kule), nie szpice
        p.walec("Pas", (0, 0.45, 0), (w + 0.5, 0.45, d + 0.6), "mech_ciemny", segm=S, faza=0.12)
        for zk, s in ((1, ""), (-1, " tyl")):
            for i, (x, dl, k) in enumerate(((-1.05, 1.0, "mech"), (-0.35, 1.35, "mech_ciemny"),
                                            (0.35, 1.2, "mech"), (1.05, 0.95, "mech_ciemny"))):
                p.kula("Lisc%s %d" % (s, i), (x, 0.3 - dl * 0.45, zk * (d / 2 + 0.25)), (0.8, dl, 0.3), k, segm=14,
                       rot=(-zk * 8, 0, x * 8))
        for xk, s in ((1, " L"), (-1, " P")):
            for i, z in enumerate((-0.55, 0.45)):
                p.kula("Lisc bok%s %d" % (s, i), (xk * (w / 2 + 0.3), -0.1, z), (0.3, 1.0, 0.75),
                       "mech" if i else "mech_ciemny", segm=14, rot=(0, 0, xk * 8))


def _tulow(p):
    with p.na("Tulow", obrot=(T.LEAN, 0, 0)):
        # okrągły brzuszek, szeroka pierś i garb — trzy kule zamiast pudełek
        p.kula("Brzuch", (0, 1.3, 0.2), (4.5, 3.9, 3.8), "skora", segm=S)
        p.kula("Brzuch jasny", (0, 1.2, 1.3), (3.2, 2.9, 1.9), "skora_jasna", segm=S)
        p.kula("Klatka", (0, 2.9, -0.05), (5.2, 3.6, 3.7), "skora", segm=S)
        p.kula("Garb", (0, 3.75, -0.55), (4.6, 2.8, 3.3), "skora", segm=S)
        p.kula("Pepek", (0.05, 0.85, 2.03), (0.25, 0.22, 0.1), "skora_ciemna", segm=10)
        # mech: wielka poducha na garbie, mniejsze na plecach i karku
        _mech(p, "Mech garb", (0, 4.85, -0.7), (3.6, 1.0, 2.5))
        _mech(p, "Mech plecy", (0.7, 3.3, -1.95), (1.9, 1.2, 0.6), rot=(-70, 0, 8))
        _mech(p, "Mech plecy 2", (-0.7, 2.4, -1.75), (1.4, 1.0, 0.5), rot=(-75, 0, -12))
        _mech(p, "Mech kark", (0, 4.25, 0.85), (2.6, 0.6, 1.0))
        # grzybki na garbie (akcent koloru, widać je z każdej strony)
        _grzyb(p, "Grzyb 1", (-1.0, 5.2, -0.7), 0.45, 0.55, rot=(0, 0, 12))
        _grzyb(p, "Grzyb 2", (-0.15, 5.25, -1.15), 0.32, 0.4, rot=(-14, 0, 0))
        _grzyb(p, "Grzyb 3", (1.0, 5.2, -0.35), 0.42, 0.48, rot=(0, 0, -14))
        _grzyb(p, "Grzyb 4", (1.45, 5.0, -1.25), 0.3, 0.34, rot=(-10, 0, -22))
        _grzyb(p, "Grzyb 5", (0.9, 3.4, -2.25), 0.28, 0.36, rot=(-80, 0, 0))


def _glowa(p):
    with p.na("Glowa", od="srodek"):
        z = 0.95  # przód twarzy
        # głowa większa niż u trolla Karola (zabawkowe proporcje), okrągła
        p.kula("Glowa", (0, 0.2, 0.15), (2.4, 2.1, 2.0), "skora", segm=S)
        for zn, s in ((1, "L"), (-1, "P")):
            # duże błyszczące oczy z odblaskiem
            p.kula("Bialko " + s, (zn * 0.5, 0.35, z + 0.12), (0.78, 0.86, 0.36), "bialko", "polysk", segm=S)
            p.kula("Zrenica " + s, (zn * 0.44, 0.3, z + 0.27), (0.44, 0.54, 0.16), "tusz", "polysk", segm=S)
            p.kula("Blysk " + s, (zn * 0.44 + 0.1, 0.44, z + 0.35), (0.16, 0.16, 0.06), "bialy", "polysk", segm=10)
            # gruba brew pochylona do środka — mina zadziorna, nie straszna
            p.kula("Brew " + s, (zn * 0.5, 0.86, z + 0.05), (0.85, 0.28, 0.4), "brew", segm=14,
                   rot=(0, 0, zn * 18))
            # różowy policzek
            p.kula("Policzek " + s, (zn * 0.92, -0.12, z - 0.12), (0.5, 0.3, 0.12), "policzek", segm=12,
                   rot=(0, zn * 35, 0))
            # szpiczaste uszy w bok
            with p.uklad(pos=(zn * 1.15, 0.35, -0.05), obrot=(0, 0, -zn * 72)):
                p.stozek("Ucho " + s, (0, 0.3, 0), (0.6, 0.75, 0.42), "skora", gora=0.0, segm=12)
                p.stozek("Ucho srodek " + s, (0, 0.25, 0.08), (0.32, 0.5, 0.2), "policzek", gora=0.0, segm=10)
        # duży okrągły nos
        p.kula("Nos", (0, -0.05, z + 0.42), (0.7, 0.6, 0.6), "skora_jasna", segm=S)
        # czubek głowy: kępka mchu i grzybek
        _mech(p, "Mech glowa", (0.1, 1.25, -0.05), (1.4, 0.45, 1.2))
        _grzyb(p, "Grzyb glowa", (-0.35, 1.38, -0.2), 0.22, 0.28, rot=(0, 0, 12))

    # żuchwa: szeroka i okrągła, dwa duże kły w górę i małe zęby
    with p.na("Szczeka", od="srodek"):
        jw, jh, jd = 2.0, 0.75, 1.9
        p.kula("Zuchwa", (0, 0.0, 0.05), (2.3, 1.0, 2.05), "skora", segm=S)
        p.kula("Usta", (0, jh / 2 - 0.05, jd / 2 - 0.15), (1.5, 0.12, 0.45), "skora_ciemna", segm=14)
        for i, x in enumerate((-0.28, 0.28)):
            p.kula("Zab %d" % i, (x, jh / 2 + 0.06, jd / 2 - 0.05), (0.2, 0.22, 0.14), "kosc", "polysk", segm=10)
        for zn in (1, -1):
            p.stozek("Kiel", (zn * 0.68, jh / 2 + 0.22, jd / 2 - 0.2), (0.36, 0.62, 0.34), "kosc", "polysk",
                     gora=0.0, segm=12)


def _rece(p):
    for s, zn in (("L", 1.0), ("P", -1.0)):
        with p.na("Ramie" + s, od="srodek"):
            p.kula("Ramie", (0, 0.2, 0), (1.9, 3.0, 1.9), "skora", segm=S)
            _mech(p, "Mech bark", (zn * 0.12, 1.35, 0.0), (2.0, 0.9, 2.0))
        with p.na("Przedramie" + s, od="srodek"):
            w, h, d = T.PRZEDRAMIE
            p.kula("Przedramie", (0, 0.0, 0), (w + 0.35, h + 0.4, d + 0.35), "skora", segm=S)
            p.walec("Mankiet mchu", (0, -0.85, 0), (w + 0.25, 0.4, d + 0.25), "mech_ciemny", segm=S, faza=0.12)
        with p.na("Dlon" + s, od="srodek"):
            p.kula("Piesc", (0, -0.05, 0), (2.0, 1.45, 1.9), "skora_ciemna", segm=S)
            for i, x in enumerate((-0.54, -0.18, 0.18, 0.54)):
                p.kula("Kostka %d" % i, (x, -0.2, T.DLON[2] / 2 + 0.12), (0.4, 0.46, 0.32), "skora_ciemna", segm=12)
            p.kula("Kciuk", (-zn * 0.95, 0.05, 0.3), (0.45, 0.7, 0.55), "skora_ciemna", segm=12)


def _maczuga(p):
    """Karmelowy pień z okrągłą bryłą korzeni i grzybkiem — ten sam chwyt i długość co u Karola."""
    with p.na("Maczuga", obrot=T.MACZUGA_OBROT):
        p.walec("Trzon", (0, -0.2, 0), (0.7, 1.6, 0.7), "drewno", segm=S, faza=0.06)
        p.walec("Przelom", (0, -1.02, 0), (0.74, 0.08, 0.74), "przelom", segm=S, faza=0.0)
        p.stozek("Pien", (0, 1.9, 0), (1.45, 3.0, 1.45), "drewno", rot=(180, 0, 0), gora=0.5, segm=S)
        # paski jak na lizaku-cukierku
        for i, y in enumerate((0.9, 1.7, 2.5)):
            r = 0.85 + 0.2 * i
            p.walec("Pasek %d" % i, (0, y, 0), (r, 0.22, r), "drewno_ciemne", segm=S, faza=0.04)
        p.kula("Bryla korzeni", (0, T.MACZUGA_DL, 0), (2.2, 1.8, 2.2), "drewno_ciemne", segm=S)
        for i, (th, fi, l1, zg, l2) in enumerate(T.KORZENIE):
            import math
            c, s = math.cos(math.radians(fi)), math.sin(math.radians(fi))
            with p.uklad(pos=(0, T.MACZUGA_DL + 0.2, 0), obrot=(th * c, 0, th * s)):
                p.kula("Korzen %d" % i, (0, 0.45 + (l1 + l2) / 2, 0), (0.48, l1 + l2 + 0.2, 0.48), "drewno_ciemne",
                       segm=12)
        _grzyb(p, "Grzyb maczuga", (0.55, 2.2, 0.0), 0.25, 0.3, rot=(0, 0, -80))
