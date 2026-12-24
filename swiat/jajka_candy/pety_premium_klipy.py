# -*- coding: utf-8 -*-
"""Klipy petów PREMIUM (Starcandy Egg) — PROPOZYCJA (Paweł 24.12.2026). Zasady i kierunki jak w pety_lasu_candy.py i skillu
animacje-i-efekty: obrót X + = nos w dół, Z + = góra w prawą stronę peta (−X), ręka L na zewnątrz = +Z, P = −Z;
przesunięcia w studach; 30 kl./s; zgniecenie przez nakładanie kości (bez skali). Zestaw jak u petów krain: spoczynek,
chod, radosc, wyklucie + psota (rzadkie) albo popis (epickie, legendarny, Unique; uderzenie w połowie klipu).
Klipy, które ruszają kością Powieki, kończą się z powiekami schowanymi (przesunięcie 0)."""
import math

import numpy as np

from swiat.postacie.pety_bagna_candy import _glowa_skoku
from swiat.postacie.pety_lasu_candy import MRUG, STRONY_, _klucze, _mrugniecia, _skok
from swiat.postacie.pety_lodowca_candy import _wroc

Z3 = (0, 0, 0)


def _fala(k, kosc, *lista):
    """Kilka drgań naraz: (kanał, amplituda, częstość, faza[, środek])."""
    for kan, amp, cz, fz, *sr in lista:
        k.cykl(kosc, kan, amp, czestosc=cz, faza=fz, **({"srodek": sr[0]} if sr else {}))


def _obrot_osi(os_, katy):
    """Obroty wokół dowolnej osi jako kąty (x, y, z) w kolejności silnika (Y · X · Z), bez przeskoków między klatkami."""
    os_ = np.asarray(os_, float) / np.linalg.norm(os_)
    K = np.array([[0, -os_[2], os_[1]], [os_[2], 0, -os_[0]], [-os_[1], os_[0], 0]])
    wy, pop = [], np.zeros(3)
    for a in katy:
        t = math.radians(a)
        R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
        x = math.degrees(math.asin(max(-1, min(1, -R[1, 2]))))
        y, z = math.degrees(math.atan2(R[0, 2], R[2, 2])), math.degrees(math.atan2(R[1, 0], R[1, 1]))
        kand = [np.array(v) for v in ((x, y, z), (180 - x, y + 180, z + 180))]
        kand = [pop + (v - pop + 180) % 360 - 180 for v in kand]
        pop = min(kand, key=lambda v: np.abs(v - pop).sum())
        wy.append(tuple(float(q) for q in pop))
    return wy


# =========================================================================== 1. PRISM PEGASUS (Unique)
def prism_pegasus(p):
    sk = 0.34 / MRUG

    def wlosy(k, cz, a, f=0.0, x=0.0):
        """Grzywa i ogon płyną z opóźnieniem za ciałem; x = odwianie w tył."""
        for s, zn in STRONY_:
            _fala(k, "Grzywa" + s, ("obrot", (a, 0, zn * a * 0.6), cz, f - 0.12, (x, 0, zn * x * 0.12)))
        _fala(k, "GrzywaTyl", ("obrot", (a * 0.5, 0, a * 0.5), cz, f - 0.2, (x * 0.9, 0, 0)))
        _fala(k, "Ogon", ("obrot", (a * 0.7, a * 1.4, 0), cz, f - 0.2, (x * 0.8, 0, 0)))
        _fala(k, "Ogon2", ("obrot", (a, a * 2.2, 0), cz, f - 0.36, (x * 0.5, 0, 0)))

    def skrzydla(k, cz, a, f=0.0, sr=0.0, tyl=0.0):
        for s, zn in STRONY_:
            _fala(k, "Skrzydlo" + s, ("obrot", (0, 0, zn * a), cz, f, (0, zn * tyl, zn * sr)))
            _fala(k, "Lotka" + s, ("obrot", (0, 0, zn * a * 0.6), cz, f - 0.14, (0, 0, zn * sr * 0.3)))

    k = p.klip("spoczynek", 96, petla=True)                 # dumna poza: oddech, skrzydła lekko pracują, grzywa płynie
    _fala(k, "Tulow", ("przes", (0, 0.018, 0), 2, 0.0, (0, 0.0, 0)))
    _fala(k, "Glowa", ("obrot", (2.5, 0, 0), 2, -0.1), ("obrot", (0, 9, 3), 1, 0.1))
    skrzydla(k, 2, 7, 0.0, 2)
    wlosy(k, 2, 4)
    _klucze(k, "UchoL", "obrot", [(0, Z3), (30, Z3), (33, (0, 0, -16)), (37, (0, 0, 5)), (41, Z3), (96, Z3)])
    _klucze(k, "UchoP", "obrot", [(0, Z3), (62, Z3), (65, (0, 0, 16)), (69, (0, 0, -5)), (73, Z3), (96, Z3)])
    _klucze(k, "KolanoP", "obrot", [(0, Z3), (70, Z3), (74, (34, 0, 0)), (78, (6, 0, 0)), (82, (30, 0, 0)), (87, Z3), (96, Z3)])
    _klucze(k, "NogaPrzodP", "obrot", [(0, Z3), (70, Z3), (75, (-24, 0, 0)), (82, (-22, 0, 0)), (88, Z3), (96, Z3)])
    _mrugniecia(k, (24, 60, 67), sk)

    k = p.klip("chod", 24, petla=True)                      # skrzydlaty galop: dwa takty nóg, jeden mocny ruch skrzydeł
    _fala(k, "Tulow", ("obrot", (7, 0, 0), 1, 0.0), ("przes", (0, 0.13, 0), 1, 0.2, (0, 0.17, 0)))
    for s, fz in (("L", 0.0), ("P", 0.1)):
        _fala(k, "NogaPrzod" + s, ("obrot", (34, 0, 0), 1, fz, (-12, 0, 0)))
        _fala(k, "Kolano" + s, ("obrot", (26, 0, 0), 1, fz + 0.28, (28, 0, 0)))
        _fala(k, "NogaTyl" + s, ("obrot", (28, 0, 0), 1, fz + 0.45, (9, 0, 0)))
    _fala(k, "Glowa", ("obrot", (-7, 0, 0), 1, -0.08, (4, 0, 0)))
    skrzydla(k, 1, 30, 0.1, 4, 6)
    wlosy(k, 1, 8, 0.0, 14)

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "NogaPrzod" + s, "obrot", [(0, Z3), (f(0.2), (8, 0, 0)), (f(0.42), (-52, 0, zn * 6)), (f(0.58), (-16, 0, 0)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "Kolano" + s, "obrot", [(0, Z3), (f(0.42), (62, 0, 0)), (f(0.56), (10, 0, 0)), (f(0.64), Z3), (f(1), Z3)])
            _klucze(k, "NogaTyl" + s, "obrot", [(0, Z3), (f(0.42), (34, 0, zn * 4)), (f(0.6), (4, 0, 0)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "Skrzydlo" + s, "obrot", [(0, Z3), (f(0.2), (0, 0, zn * 26)), (f(0.34), (0, 0, zn * -46)), (f(0.5), (0, 0, zn * 24)), (f(0.62), (0, 0, zn * -30)),
                                                 (f(0.8), (0, 0, zn * 14)), (f(1), Z3)])
            _klucze(k, "Lotka" + s, "obrot", [(0, Z3), (f(0.24), (0, 0, zn * -14)), (f(0.38), (0, 0, zn * 18)), (f(0.54), (0, 0, zn * -12)), (f(0.66), (0, 0, zn * 16)), (f(1), Z3)])
            _klucze(k, "Grzywa" + s, "obrot", [(0, Z3), (f(0.36), (14, 0, 0)), (f(0.62), (-6, 0, zn * 34)), (f(0.76), (4, 0, zn * -4)), (f(1), Z3)])
        _klucze(k, "Ogon", "obrot", [(0, Z3), (f(0.36), (-20, 0, 0)), (f(0.62), (34, 0, 0)), (f(0.78), (-8, 0, 0)), (f(1), Z3)])
        _klucze(k, "Ogon2", "obrot", [(0, Z3), (f(0.42), (-18, 0, 0)), (f(0.66), (30, 0, 0)), (f(0.84), (-8, 0, 0)), (f(1), Z3)])
        _klucze(k, "Glowa", "obrot", [(0, Z3), (f(0.2), (12, 0, 0)), (f(0.42), (-14, 0, 0)), (f(0.68), (10, 0, 0)), (f(1), Z3)])
        _klucze(k, "GrzywaTyl", "obrot", [(0, Z3), (f(0.2), (-4, 0, 0)), (f(0.42), (20, 0, 0)), (f(0.7), (2, 0, 0)), (f(1), Z3)])
    _skok(p, "radosc", 38, "Tulow", 1.0, 0.05, dod)
    _skok(p, "wyklucie", 32, "Tulow", 1.15, 0.05, dod, glebokosc=1.3)

    # popis „Prism Ascension”: grzebie kopytem, zwija się i osłania skrzydłami (cisza) → staje dęba, skrzydła otwierają się
    # na całą szerokość (uderzenie 0,5: tęczowa fala) → trzy machnięcia w zawisie z rogiem do nieba → miękkie lądowanie i ukłon
    D = 124
    k = p.klip("popis", D, petla=False)
    _wroc(k, "NogaPrzodL", "obrot", (6, (-30, 0, 0)), (11, (16, 0, 0)), (16, (-30, 0, 0)), (21, (16, 0, 0)), (27, Z3), (50, (6, 0, 0)), (62, (-58, 0, 6)), (76, (-42, 0, 6)), (90, (-56, 0, 6)), (102, Z3), (D - 1, Z3))
    _wroc(k, "KolanoL", "obrot", (6, (48, 0, 0)), (11, (4, 0, 0)), (16, (48, 0, 0)), (21, (4, 0, 0)), (27, Z3), (50, Z3), (62, (70, 0, 0)), (76, (44, 0, 0)), (90, (66, 0, 0)), (102, Z3), (D - 1, Z3))
    _wroc(k, "NogaPrzodP", "obrot", (27, Z3), (50, (6, 0, 0)), (62, (-40, 0, -6)), (76, (-60, 0, -6)), (90, (-42, 0, -6)), (102, Z3), (D - 1, Z3))
    _wroc(k, "KolanoP", "obrot", (50, Z3), (62, (52, 0, 0)), (76, (72, 0, 0)), (90, (52, 0, 0)), (102, Z3), (108, Z3), (D - 1, Z3))
    for s, zn in STRONY_:
        _wroc(k, "NogaTyl" + s, "obrot", (36, Z3), (50, (-4, 0, 0)), (62, (30, 0, 0)), (76, (24 + 6 * zn, 0, 0)), (90, (28 - 6 * zn, 0, 0)), (102, Z3), (D - 1, Z3))
        _wroc(k, "Skrzydlo" + s, "obrot", (14, (0, 0, zn * -6)), (28, (0, 0, zn * 4)), (50, (0, zn * -20, zn * -26)), (56, (0, zn * -20, zn * -28), "liniowo"), (62, (0, zn * 10, zn * 30)),
              (69, (0, zn * 4, zn * -26)), (76, (0, zn * 8, zn * 28)), (83, (0, zn * 4, zn * -24)), (90, (0, zn * 8, zn * 26)), (100, (0, 0, zn * -14)), (108, (0, 0, zn * 6)))
        _wroc(k, "Lotka" + s, "obrot", (50, (0, 0, zn * -16)), (57, (0, 0, zn * -18), "liniowo"), (64, (0, 0, zn * 16)), (72, (0, 0, zn * 16)), (79, (0, 0, zn * -10)), (86, (0, 0, zn * 16)),
              (93, (0, 0, zn * -10)), (103, (0, 0, zn * 10)), (112, Z3))
        _wroc(k, "Grzywa" + s, "obrot", (28, Z3), (50, (-8, 0, 0)), (64, (22, 0, zn * 22)), (78, (10, 0, zn * 10)), (90, (16, 0, zn * 16)), (103, (-6, 0, zn * 26)), (113, (6, 0, 0)))
    _wroc(k, "Tulow", "obrot", (11, (2, 0, 2)), (21, (2, 0, 2)), (28, Z3), (50, (7, 0, 0)), (56, (8, 0, 0), "liniowo"), (62, (-34, 0, 0)), (76, (-28, 0, 0)), (90, (-32, 0, 0)), (102, (4, 0, 0)), (108, Z3), (D - 1, Z3))
    _wroc(k, "Tulow", "przes", (28, Z3), (50, (0, -0.05, 0)), (56, (0, -0.05, 0), "liniowo"), (62, (0, 0.72, -0.05)), (69, (0, 0.98, 0)), (74, (0, 0.88, 0)), (83, (0, 1.06, 0)), (90, (0, 0.86, 0)), (102, Z3),
          (106, (0, -0.04, 0)), (112, Z3))
    _wroc(k, "Glowa", "obrot", (11, (10, 0, 0)), (21, (10, 0, 0)), (28, Z3), (50, (24, 0, 0)), (56, (26, 0, 0), "liniowo"), (63, (-4, 0, 0)), (76, (6, 10, 0)), (90, (2, -10, 0)), (102, (10, 0, 0)), (110, (22, 0, 0)), (117, (20, 0, 0)))
    _wroc(k, "GrzywaTyl", "obrot", (50, (4, 0, 0)), (64, (12, 0, 0)), (90, (10, 0, 0)), (104, (4, 0, 0)))
    _wroc(k, "Ogon", "obrot", (28, (0, 12, 0)), (50, (-12, 0, 0)), (64, (30, 0, 0)), (74, (14, 24, 0)), (84, (18, -24, 0)), (94, (20, 12, 0)), (104, (-10, 0, 0)))
    _wroc(k, "Ogon2", "obrot", (30, (0, 16, 0)), (52, (-14, 0, 0)), (67, (26, 0, 0)), (78, (6, 34, 0)), (88, (8, -34, 0)), (98, (14, 14, 0)), (108, (-10, 0, 0)))
    for s, zn in STRONY_:
        _wroc(k, "Ucho" + s, "obrot", (50, (24, 0, 0)), (62, (-8, 0, zn * -8)), (90, Z3), (110, (16, 0, zn * -10)))
    _mrugniecia(k, (50, 112), sk)


# =========================================================================== 2. GUMMY CUB (Rare)
def gummy_cub(p):
    sk = 0.32 / MRUG
    k = p.klip("spoczynek", 90, petla=True)                 # siedzi i drga jak galaretka: każda część trochę później
    _fala(k, "Tulow", ("obrot", (0, 0, 3), 1, 0.0))
    _fala(k, "Glowa", ("obrot", (0, 0, -6), 1, -0.08), ("przes", (0, 0.022, 0), 3, 0.0, Z3), ("obrot", (2, 0, 0), 3, -0.1))
    for s, zn in STRONY_:
        _fala(k, "Reka" + s, ("obrot", (5, 0, zn * 4), 3, -0.12))
        _fala(k, "Noga" + s, ("obrot", (0, zn * 5, 0), 3, -0.2 if zn > 0 else -0.35, (0, zn * 2, 0)))
        _fala(k, "Ucho" + s, ("obrot", (0, 0, zn * 5), 3, -0.24))
    _fala(k, "Muszka", ("obrot", (0, 0, 4), 3, -0.2))
    _fala(k, "Ogon", ("obrot", (0, 12, 0), 3, 0.0))
    _mrugniecia(k, (22, 58, 66), sk)

    k = p.klip("chod", 24, petla=True)                      # podskakuje na siedząco; stopy wahają się na zmianę
    _klucze(k, "Tulow", "przes", [(0, Z3), (3, (0, -0.0, 0)), (7, (0, 0.3, 0)), (12, Z3), (15, Z3), (19, (0, 0.3, 0)), (24, Z3)])
    _klucze(k, "Tulow", "obrot", [(0, (5, 0, 0)), (7, (-3, 0, 7)), (12, (5, 0, 0)), (19, (-3, 0, -7)), (24, (5, 0, 0))])
    _klucze(k, "Glowa", "przes", [(0, (0, -0.06, 0)), (2, (0, -0.09, 0)), (8, (0, 0.05, 0)), (12, (0, -0.06, 0)), (14, (0, -0.09, 0)), (20, (0, 0.05, 0)), (24, (0, -0.06, 0))])
    _klucze(k, "Glowa", "obrot", [(0, (4, 0, 0)), (9, (-3, 0, -8)), (12, (4, 0, 0)), (21, (-3, 0, 8)), (24, (4, 0, 0))])
    for s, zn in STRONY_:
        o = 0 if zn > 0 else 12
        _klucze(k, "Noga" + s, "obrot", sorted([(0, Z3), (24, Z3), (12, Z3), (7 + o, (-26, 0, zn * 4)), ((19 + o) % 24, (-8, 0, 0))]))
        _klucze(k, "Reka" + s, "obrot", [(0, (6, 0, 0)), (7, (-14, 0, zn * 34)), (12, (6, 0, 0)), (19, (-14, 0, zn * 34)), (24, (6, 0, 0))])
        _fala(k, "Ucho" + s, ("obrot", (8, 0, zn * 6), 2, -0.2))
    _fala(k, "Muszka", ("obrot", (8, 0, 0), 2, -0.3))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Reka" + s, "obrot", [(0, Z3), (f(0.2), (14, 0, 0)), (f(0.42), (-60, 0, zn * 85)), (f(0.6), (-40, 0, zn * 70)), (f(0.74), (6, 0, zn * 6)), (f(1), Z3)])
            _klucze(k, "Noga" + s, "obrot", [(0, Z3), (f(0.42), (28, zn * 8, 0)), (f(0.6), (6, 0, 0)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "Ucho" + s, "obrot", [(0, Z3), (f(0.24), (0, 0, zn * -14)), (f(0.44), (0, 0, zn * 16)), (f(0.7), (0, 0, zn * -18)), (f(0.84), (0, 0, zn * 8)), (f(1), Z3)])
        _klucze(k, "Muszka", "obrot", [(0, Z3), (f(0.4), (12, 0, 0)), (f(0.62), (-16, 0, 0)), (f(0.74), (12, 0, 0)), (f(1), Z3)])
        _glowa_skoku(k, f, "Glowa", 0.15)
    _skok(p, "radosc", 36, "Tulow", 0.85, 0.0, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.05, 0.0, dod, glebokosc=1.0)

    # psota „Jelly Wobble”: dotyka brzuszka, klepie go (galaretka chodzi na boki coraz słabiej), macha łapką
    D = 110
    k = p.klip("psota", D, petla=False)
    _wroc(k, "Glowa", "obrot", (12, (16, 0, 0)), (24, (16, 0, 0)), (30, (4, 0, -14)), (36, (0, 0, 13)), (42, (0, 0, -10)), (48, (0, 0, 8)), (54, (0, 0, -4)), (62, (-6, 0, 9)), (90, (-6, 0, 9)), (100, Z3))
    _wroc(k, "Glowa", "przes", (12, (0, -0.02, 0)), (25, (0, -0.02, 0)), (28, (0, -0.1, 0)), (33, (0, 0.05, 0)), (39, (0, -0.05, 0)), (45, (0, 0.02, 0)), (52, Z3))
    _wroc(k, "Tulow", "obrot", (24, Z3), (27, (0, 0, 8)), (33, (0, 0, -8)), (39, (0, 0, 6)), (45, (0, 0, -4)), (51, (0, 0, 2)), (58, Z3), (66, (-3, 0, -3)), (90, (-3, 0, -3)), (102, Z3))
    for s, zn in STRONY_:
        _wroc(k, "Reka" + s, "obrot", (10, (8, 0, zn * 26)), (17, (10, 0, zn * -8), "liniowo"), (22, (6, 0, zn * 30)), (26, (10, 0, zn * -8), "liniowo"), (36, (-6, 0, zn * 24)), (46, (0, 0, zn * 8)), (56, Z3),
              *([(64, (-70, 0, 78)), (70, (-70, 0, 104)), (76, (-70, 0, 74)), (82, (-70, 0, 104)), (88, (-70, 0, 78)), (100, Z3)] if zn > 0 else [(100, Z3)]))
        _wroc(k, "Ucho" + s, "obrot", (29, (0, 0, -14)), (35, (0, 0, 14)), (41, (0, 0, -10)), (47, (0, 0, 7)), (54, Z3))
        _wroc(k, "Noga" + s, "obrot", (26, Z3), (30, (-12, 0, 0)), (36, Z3), (64, Z3), (70, (-14 if zn < 0 else -4, 0, 0)), (76, Z3), (82, (-14 if zn < 0 else -4, 0, 0)), (88, Z3))
    _wroc(k, "Muszka", "obrot", (28, (0, 0, -16)), (34, (0, 0, 16)), (40, (0, 0, -10)), (47, (0, 0, 6)), (54, Z3))
    _wroc(k, "Ogon", "obrot", (26, Z3), (31, (0, 26, 0)), (37, (0, -26, 0)), (44, (0, 18, 0)), (52, Z3), (68, (0, 24, 0)), (76, (0, -24, 0)), (84, (0, 24, 0)), (96, Z3))
    _mrugniecia(k, (27, 60), sk)


# =========================================================================== 3. SPRINKLE HEDGEHOG (Rare)
def _na_czterech(k, cz, a, przod=0.0):
    for s, _zn in STRONY_:
        k.cykl("NogaPrzod" + s, "obrot", (a, 0, 0), czestosc=cz, faza=przod if s == "L" else przod + 0.5)
        k.cykl("NogaTyl" + s, "obrot", (a, 0, 0), czestosc=cz, faza=przod + 0.5 if s == "L" else przod)


def sprinkle_hedgehog(p):
    sk = 0.3 / MRUG
    k = p.klip("spoczynek", 90, petla=True)                 # węszy: nosek w górę i na boki, pączek oddycha
    _fala(k, "Tulow", ("przes", (0, 0.012, 0), 3, 0.0, (0, 0.012, 0)))
    _fala(k, "Paczek", ("obrot", (1.6, 0, 2), 1, -0.1), ("przes", (0, 0.02, 0), 3, -0.12, (0, 0.02, 0)))
    _klucze(k, "Glowa", "obrot", [(0, Z3), (12, (-7, 10, 0)), (16, (-4, 11, 0)), (20, (-8, 12, 0)), (24, (-4, 12, 0)), (36, (2, 0, 0)), (50, (-6, -11, 0)), (54, (-3, -12, 0)), (58, (-7, -12, 0)), (72, (3, 0, 0)), (90, Z3)])
    for s, zn in STRONY_:
        _fala(k, "Ucho" + s, ("obrot", (0, 0, zn * 6), 3, -0.2))
    _fala(k, "Ogon", ("obrot", (0, 16, 0), 6, 0.0))
    _mrugniecia(k, (30, 66, 73), sk)

    k = p.klip("chod", 24, petla=True)                      # drepcze: dwa szybkie takty nóg, pączek się buja
    _na_czterech(k, 2, 28)
    _fala(k, "Tulow", ("obrot", (0, 0, 4), 2, 0.0), ("przes", (0, 0.035, 0), 4, -0.25, (0, 0.045, 0)))
    _fala(k, "Glowa", ("obrot", (3, 0, -4), 2, -0.1, (-3, 0, 0)))
    _fala(k, "Paczek", ("obrot", (2.5, 0, 5), 2, -0.18), ("przes", (0, 0.03, 0), 4, -0.4, (0, 0.03, 0)))
    _fala(k, "Ogon", ("obrot", (0, 26, 0), 2, 0.0))
    for s, zn in STRONY_:
        _fala(k, "Ucho" + s, ("obrot", (8, 0, zn * 4), 2, -0.2))

    def dod(k, f, obrot=True):
        for s, zn in STRONY_:
            _klucze(k, "NogaPrzod" + s, "obrot", [(0, Z3), (f(0.42), (-46, 0, zn * 8)), (f(0.58), (-10, 0, 0)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "NogaTyl" + s, "obrot", [(0, Z3), (f(0.42), (44, 0, zn * 8)), (f(0.58), (8, 0, 0)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "Ucho" + s, "obrot", [(0, Z3), (f(0.24), (14, 0, 0)), (f(0.44), (-12, 0, zn * -10)), (f(0.7), (16, 0, zn * 10)), (f(1), Z3)])
        _klucze(k, "Paczek", "przes", [(0, Z3), (f(0.2), (0, -0.03, 0)), (f(0.4), (0, 0.02, 0)), (f(0.56), (0, 0.2, 0)), (f(0.68), (0, 0.0, 0)), (f(0.74), (0, -0.04, 0)), (f(0.85), (0, 0.04, 0)), (f(1), Z3)])
        _klucze(k, "Glowa", "obrot", [(0, Z3), (f(0.2), (6, 0, 0)), (f(0.42), (-12, 0, 0)), (f(0.68), (7, 0, 0)), (f(1), Z3)])
    _skok(p, "radosc", 36, "Tulow", 0.8, 0.04, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.0, 0.04, dod, glebokosc=1.1)

    # psota „Donut Spin”: otrzepuje się jak pies (posypka drży), przysiada i pączek robi pełny obrót jak koło, na koniec duma
    D = 110
    k = p.klip("psota", D, petla=False)
    _wroc(k, "Tulow", "obrot", (8, Z3), *[(11 + 3 * i, (0, 0, (9 - i) * (1 if i % 2 else -1))) for i in range(8)], (36, Z3), (48, (5, 0, 0)), (56, (-6, 0, 0)), (72, (3, 0, 0)), (80, (-5, 0, 0)), (98, (-5, 0, 0)))
    _wroc(k, "Tulow", "przes", (36, Z3), (48, (0, -0.05, 0)), (56, (0, 0.03, 0)), (72, Z3), (76, (0, -0.04, 0)), (82, Z3))
    _wroc(k, "Paczek", "przes", (36, Z3), (48, (0, -0.02, 0)), (55, (0, 0.34, 0)), (68, (0, 0.34, 0)), (74, (0, -0.03, 0)), (80, (0, 0.04, 0)), (86, Z3))
    _klucze(k, "Paczek", "obrot", [(0, Z3)] + [(12 + 3 * i, (0, 0, (8 - i) * (-1 if i % 2 else 1))) for i in range(8)] + [(38, Z3), (48, (-14, 0, 0))]
            + [(52 + 2.5 * i, (45.0 * i, 0, 0), "liniowo") for i in range(1, 9)] + [(76, (366, 0, 0)), (82, (358, 0, 0)), (88, (360, 0, 0)), (D, (360, 0, 0))])
    _wroc(k, "Glowa", "obrot", *[(12 + 3 * i, (0, (8 - i) * (-1 if i % 2 else 1), 0)) for i in range(8)], (38, Z3), (48, (10, 0, 0)), (56, (8, 0, 0)), (72, (10, 0, 0)), (82, (-9, 8, 0)), (98, (-9, 8, 0)))
    for s, zn in STRONY_:
        _wroc(k, "Ucho" + s, "obrot", (12, (0, 0, zn * 14)), (30, (0, 0, zn * -10)), (38, Z3), (48, (16, 0, 0)), (72, (12, 0, 0)), (82, (-8, 0, 0)))
        _wroc(k, "NogaPrzod" + s, "obrot", (36, Z3), (48, (-5, 0, zn * 6)), (56, (6, 0, zn * 6)), (72, (-3, 0, 0)), (82, (5, 0, 0)), (98, (5, 0, 0)))
        _wroc(k, "NogaTyl" + s, "obrot", (36, Z3), (48, (-5, 0, zn * 6)), (56, (6, 0, zn * 6)), (72, (-3, 0, 0)), (82, (5, 0, 0)), (98, (5, 0, 0)))
    _wroc(k, "Ogon", "obrot", (12, (0, 30, 0)), (20, (0, -30, 0)), (28, (0, 24, 0)), (36, Z3), (82, Z3), (86, (0, 26, 0)), (90, (0, -26, 0)), (94, (0, 26, 0)), (100, Z3))
    _mrugniecia(k, (14, 22, 50, 86), sk)


# =========================================================================== 4. LOLLI CHAMELEON (Epic)
OS_LIZAKA = (1.0, 0.1, 0.42)


def lolli_chameleon(p):
    def mrug(k, klatki):
        """Każda wieżyczka ma własną powiekę (kość Powieka L / P na kości Oko): wysuwa się wzdłuż osi oka."""
        w = np.array((0.74, 0.12, 0.66)) / np.linalg.norm((0.74, 0.12, 0.66)) * 0.25
        for s, zn in STRONY_:
            v = (float(w[0] * zn), float(w[1]), float(w[2]))
            _wroc(k, "Powieka" + s, "przes", *[x for f0 in klatki for x in ((f0 - 2, Z3), (f0, v), (f0 + 2, v), (f0 + 4, Z3))], wyg="liniowo")

    def oczy(k, lista):
        """Każde oko patrzy gdzie indziej: (klatka, L (x, y), P (x, y))."""
        for i, s in enumerate("LP"):
            _wroc(k, "Oko" + s, "obrot", *[(w[0], (w[1 + i][0], w[1 + i][1], 0)) for w in lista])
    k = p.klip("spoczynek", 100, petla=True)                # kołysze się w przód i w tył jak prawdziwy kameleon, oczy osobno
    _fala(k, "Tulow", ("przes", (0, 0, 0.045), 2, 0.0), ("obrot", (1.6, 0, 0), 2, -0.05))
    for s, _zn in STRONY_:
        _fala(k, "NogaPrzod" + s, ("obrot", (3.0, 0, 0), 2, 0.0))
        _fala(k, "NogaTyl" + s, ("obrot", (3.0, 0, 0), 2, 0.0))
    _fala(k, "Glowa", ("obrot", (-2, 0, 0), 2, -0.1), ("obrot", (0, 6, 0), 1, 0.0))
    _fala(k, "Ogon", ("obrot", (0, 4, 2), 1, -0.1))
    _fala(k, "Ogon2", ("obrot", (0, 6, 3), 1, -0.22), ("obrot", (3, 0, 0), 2, -0.2))
    k.cykl("Lizak", "obrot", _obrot_osi(OS_LIZAKA, [5])[0], czestosc=1, faza=-0.3)
    oczy(k, [(10, (-14, 16), (6, 10)), (24, (-14, 16), (10, -14)), (30, (10, -12), (10, -14)), (46, (10, -12), (-16, 14)), (56, Z3, (-16, 14)), (62, Z3, Z3), (78, (-6, 12), (-6, -12)), (90, Z3, Z3)])
    mrug(k, (66, 92))

    k = p.klip("chod", 24, petla=True)                      # kroczy ostrożnie, bujając się; lizak kołysze się jak chorągiewka
    _na_czterech(k, 1, 26)
    _fala(k, "Tulow", ("obrot", (2, 5, 4), 1, 0.0), ("przes", (0, 0.04, 0), 2, -0.25, (0, 0.06, 0)))
    _fala(k, "Glowa", ("obrot", (3, -7, -3), 1, -0.08))
    _fala(k, "Ogon", ("obrot", (0, 10, 4), 1, -0.18))
    _fala(k, "Ogon2", ("obrot", (3, 12, 6), 1, -0.32))
    k.cykl("Lizak", "obrot", _obrot_osi(OS_LIZAKA, [12])[0], czestosc=1, faza=-0.4)
    _fala(k, "OkoL", ("obrot", (8, 10, 0), 1, 0.0))
    _fala(k, "OkoP", ("obrot", (8, 10, 0), 1, 0.4))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "NogaPrzod" + s, "obrot", [(0, Z3), (f(0.42), (-40, 0, zn * 26)), (f(0.58), (-8, 0, zn * 4)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "NogaTyl" + s, "obrot", [(0, Z3), (f(0.42), (36, 0, zn * 26)), (f(0.58), (6, 0, zn * 4)), (f(0.66), Z3), (f(1), Z3)])
            _klucze(k, "Oko" + s, "obrot", [(0, Z3), (f(0.3), (-16, zn * 14, 0)), (f(0.5), (14, zn * -14, 0)), (f(0.72), (14, zn * 14, 0)), (f(1), Z3)])
        _klucze(k, "Glowa", "obrot", [(0, Z3), (f(0.2), (9, 0, 0)), (f(0.42), (-12, 0, 0)), (f(0.68), (8, 0, 0)), (f(1), Z3)])
        _klucze(k, "Ogon", "obrot", [(0, Z3), (f(0.36), (-16, 0, 0)), (f(0.6), (14, 0, 0)), (f(0.76), (-6, 0, 0)), (f(1), Z3)])
        _klucze(k, "Ogon2", "obrot", [(0, Z3), (f(0.42), (-14, 0, 0)), (f(0.66), (14, 0, 0)), (f(0.82), (-6, 0, 0)), (f(1), Z3)])
    _skok(p, "radosc", 36, "Tulow", 0.75, 0.05, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.0, 0.05, dod, glebokosc=1.2)

    # popis „Lolli Hypno”: oczy zerkają na lizak, przyczaja się (cisza) → staje na tylnych łapach, lizak wiruje jak hipnotyzer
    # (uderzenie 0,5: spirala kolorów), oczy krążą w przeciwne strony → opada, oczy jeszcze chwilę się kręcą, otrząśnięcie
    D = 120
    k = p.klip("popis", D, petla=False)
    _wroc(k, "Glowa", "obrot", (10, (-6, 26, 0)), (24, (-6, 26, 0)), (34, (4, 0, 0)), (50, (12, 0, 0)), (55, (13, 0, 0), "liniowo"), (62, (14, 0, 0)), (70, (12, 0, 9)), (78, (12, 0, -9)), (86, (12, 0, 8)), (96, (4, 0, 0)),
          (101, (0, 12, 0)), (105, (0, -12, 0)), (109, (0, 8, 0)), (113, Z3))
    _wroc(k, "Tulow", "obrot", (34, Z3), (50, (5, 0, 0)), (55, (6, 0, 0), "liniowo"), (62, (-30, 0, 0)), (86, (-27, 0, 0)), (96, (3, 0, 0)), (102, Z3))
    _wroc(k, "Tulow", "przes", (34, Z3), (50, (0, -0.07, -0.05)), (55, (0, -0.07, -0.06), "liniowo"), (62, (0, 0.36, 0.0)), (86, (0, 0.32, 0.0)), (96, (0, -0.04, 0)), (102, Z3))
    for s, zn in STRONY_:
        _wroc(k, "NogaPrzod" + s, "obrot", (34, Z3), (50, (-5, 0, zn * 6)), (55, (-6, 0, zn * 6), "liniowo"), (62, (-42, 0, zn * 34)), (70, (-34, 0, zn * 44)), (78, (-42, 0, zn * 34)), (86, (-34, 0, zn * 44)), (96, Z3), (D - 1, Z3))
        _wroc(k, "NogaTyl" + s, "obrot", (34, Z3), (50, (-4, 0, zn * 6)), (55, (-4, 0, zn * 6), "liniowo"), (62, (29, 0, 0)), (86, (26, 0, 0)), (96, Z3), (D - 1, Z3))
        _wroc(k, "Oko" + s, "obrot", (8, (-12, 18, 0)), (24, (-12, 18, 0)), (32, Z3), (56, Z3), *[(60 + 4 * i, (17 * math.sin(math.pi / 2 * i * zn), 17 * math.cos(math.pi / 2 * i), 0)) for i in range(11)], (108, Z3))
    _wroc(k, "Ogon", "obrot", (10, (0, 8, 0)), (24, (0, 8, 0)), (36, Z3), (50, (-8, 0, 0)), (55, (-9, 0, 0), "liniowo"), (62, (8, 0, 0)), (86, (8, 0, 0)), (97, (-5, 0, 0)), (106, Z3))
    _wroc(k, "Ogon2", "obrot", (36, Z3), (50, (-8, 0, 0)), (56, (-9, 0, 0), "liniowo"), (64, (9, 0, 0)), (72, (9, 8, 0)), (80, (9, -8, 0)), (88, (8, 0, 0)), (99, (-6, 0, 0)), (108, Z3))
    kl = [40, 50, 55] + list(range(57, 97))
    ka = [0, -24, -28] + [-28 + (720 + 28) * (0.5 - 0.5 * math.cos(math.pi * min(1, (i + 1) / 40.0))) for i in range(40)]
    _klucze(k, "Lizak", "obrot", [(0, Z3)] + [(a, w, "liniowo") for a, w in zip(kl, _obrot_osi(OS_LIZAKA, ka))] + [(D, _obrot_osi(OS_LIZAKA, ka)[-1])])
    mrug(k, (34, 98, 104))


# =========================================================================== 5. CUPCAKE CRAB (Epic)
def cupcake_crab(p):
    def otworz(k, lista):
        """Rozwarcie szczypiec: (klatka, kąt L, kąt P)."""
        for i, (s, zn) in enumerate(STRONY_):
            _wroc(k, "Palec" + s, "obrot", *[(w[0], (0, 0, -zn * w[1 + i])) + tuple(w[3:]) for w in lista])

    def mrug(k, klatki):
        """Krab nie ma powiek: szypułki chowają się na moment i wracają."""
        for s in "LP":
            _wroc(k, "Oko" + s, "przes", *[x for f0 in klatki for x in ((f0 - 3, Z3), (f0, (0, -0.17, -0.02)), (f0 + 2, (0, -0.17, -0.02)), (f0 + 5, Z3))])

    def nogi(k, cz, a, sr=0.0):
        for i in (1, 2, 3):
            for s, zn in STRONY_:
                k.cykl("Noga%d%s" % (i, s), "obrot", (0, 0, zn * a), czestosc=cz, faza=i / 3.0 + (0.5 if s == "P" else 0.0), srodek=(0, 0, zn * (a * 0.8 + sr)))
    k = p.klip("spoczynek", 96, petla=True)                 # przestępuje, podryguje szczypcami, krem kołysze się z opóźnieniem
    _fala(k, "Tulow", ("przes", (0, 0.022, 0), 3, 0.0, (0, 0.0, 0)), ("obrot", (0, 0, 1.6), 1, 0.0))
    _fala(k, "Glowa", ("obrot", (1.5, 5, 0), 1, 0.1))
    _fala(k, "Babeczka", ("obrot", (0.8, 0, 1.4), 1, -0.1))
    _fala(k, "Krem", ("obrot", (0, 0, 2.4), 1, -0.2), ("przes", (0, 0.015, 0), 3, -0.2, (0, 0.015, 0)))
    for s, zn in STRONY_:
        _fala(k, "Szczypce" + s, ("obrot", (3, 0, zn * 3), 3, -0.1 if zn > 0 else -0.3, (0, 0, zn * 2)))
        _fala(k, "Oko" + s, ("obrot", (2, 0, zn * 6), 2, 0.0 if zn > 0 else 0.4))
        k.cykl("Noga1" + s, "obrot", (0, 0, zn * 2), czestosc=3, faza=0.0, srodek=(0, 0, zn * 2))
    otworz(k, [(26, 0, 0), (30, 26, 0), (34, 0, 0), (38, 26, 0), (42, 0, 0), (66, 0, 0), (70, 0, 26), (74, 0, 0), (78, 0, 26), (82, 0, 0)])
    mrug(k, (18, 56))

    k = p.klip("chod", 24, petla=True)                      # drobi nóżkami i buja się na boki, babeczka chybocze
    nogi(k, 2, 13)
    _fala(k, "Tulow", ("obrot", (0, 7, 5), 1, 0.0), ("przes", (0.09, 0, 0), 1, 0.0), ("przes", (0, 0.03, 0), 4, -0.25, (0, 0.045, 0)))
    _fala(k, "Glowa", ("obrot", (0, -5, -2), 1, -0.05))
    _fala(k, "Babeczka", ("obrot", (1.5, 0, -3.5), 1, -0.12))
    _fala(k, "Krem", ("obrot", (2, 0, -5), 1, -0.24))
    for s, zn in STRONY_:
        _fala(k, "Szczypce" + s, ("obrot", (14, 0, 0), 1, 0.0 if zn > 0 else 0.5, (-14, 0, zn * 5)))
        _fala(k, "Palec" + s, ("obrot", (0, 0, -zn * 11), 2, 0.0, (0, 0, -zn * 11)))
        _fala(k, "Oko" + s, ("obrot", (9, 0, zn * 6), 2, -0.2))

    def dod(k, f):
        for s, zn in STRONY_:
            _klucze(k, "Szczypce" + s, "obrot", [(0, Z3), (f(0.2), (-4, 0, zn * -2)), (f(0.42), (-64, 0, zn * 30)), (f(0.58), (-44, 0, zn * 22)), (f(0.68), Z3), (f(0.8), (-10, 0, zn * 6)), (f(1), Z3)])
            _klucze(k, "Palec" + s, "obrot", [(0, Z3), (f(0.36), (0, 0, -zn * 30)), (f(0.46), Z3), (f(0.54), (0, 0, -zn * 30)), (f(0.64), Z3), (f(1), Z3)])
            _klucze(k, "Oko" + s, "przes", [(0, Z3), (f(0.2), (0, -0.12, 0)), (f(0.4), (0, 0.04, 0)), (f(0.62), Z3), (f(0.7), (0, -0.16, 0)), (f(0.84), (0, 0.03, 0)), (f(1), Z3)])
            for i in (1, 2, 3):
                _klucze(k, "Noga%d%s" % (i, s), "obrot", [(0, Z3), (f(0.42), (0, 0, zn * -24)), (f(0.58), (0, 0, zn * -4)), (f(0.66), Z3), (f(0.74), (0, 0, zn * 5)), (f(1), Z3)])
        _klucze(k, "Krem", "przes", [(0, Z3), (f(0.2), (0, -0.05, 0)), (f(0.42), (0, 0.02, 0)), (f(0.58), (0, 0.16, 0)), (f(0.7), (0, -0.07, 0)), (f(0.84), (0, 0.04, 0)), (f(1), Z3)])
        _klucze(k, "Babeczka", "obrot", [(0, Z3), (f(0.2), (-3, 0, 0)), (f(0.42), (4, 0, 0)), (f(0.7), (-4, 0, 0)), (f(1), Z3)])
    _skok(p, "radosc", 36, "Tulow", 0.75, 0.03, dod)
    _skok(p, "wyklucie", 30, "Tulow", 1.0, 0.03, dod, glebokosc=1.1)

    # popis „Cupcake Fiesta”: klaps lewą, klaps prawą (kastaniety), kuca z oczami schowanymi (cisza) → szczypce w górę,
    # krem robi dwa pełne obroty jak rękaw cukierniczy (uderzenie 0,5) → taniec na boki z klaskaniem → ukłon
    D = 120
    k = p.klip("popis", D, petla=False)
    for i, (s, zn) in enumerate(STRONY_):
        a = 8 if zn > 0 else 20
        _wroc(k, "Szczypce" + s, "obrot", *([(4, Z3)] if i else []), (a, (-46, 0, zn * 12)), (a + 7, (-46, 0, zn * 12)), (a + 13, Z3), (40, Z3), (52, (4, 0, zn * -3)), (56, (4, 0, zn * -3), "liniowo"), (62, (-78, zn * 32, zn * 24)),
              *[(62 + 7 * j, (-68, zn * 32, zn * 22 + (10 if j % 2 else -10))) for j in range(1, 5)], (98, (-12, 0, zn * 6)), (106, (-6, 0, zn * -4)), (113, Z3))
    otworz(k, [(6, 0, 0), (9, 34, 0), (12, 0, 0), (15, 34, 0), (18, 0, 0), (21, 0, 34), (24, 0, 0), (27, 0, 34), (30, 0, 0), (52, 0, 0), (56, 12, 12, "liniowo"), (60, 38, 38), (64, 0, 0), (69, 38, 0), (73, 0, 0), (76, 0, 38),
                (80, 0, 0), (83, 38, 0), (87, 0, 0), (90, 0, 38), (94, 0, 0)])
    _wroc(k, "Tulow", "przes", (10, (0, 0.03, 0)), (22, (0, 0.03, 0)), (36, Z3), (52, (0, -0.04, 0)), (56, (0, -0.04, 0), "liniowo"), (61, (0, 0.36, 0)), (67, Z3), (73, (0.1, 0.09, 0)), (77, (0.13, 0, 0)), (82, (-0.1, 0.09, 0)),
          (86, (-0.13, 0, 0)), (92, (0, 0.06, 0)), (97, Z3), (112, Z3))
    _wroc(k, "Tulow", "obrot", (10, (0, 0, -4)), (22, (0, 0, 4)), (36, Z3), (52, (3, 0, 0)), (56, (3, 0, 0), "liniowo"), (61, (-7, 0, 0)), (67, (2, 0, 0)), (75, (0, 0, -6)), (84, (0, 0, 6)), (94, Z3), (106, (7, 0, 0)), (112, (6, 0, 0)))
    _klucze(k, "Krem", "obrot", [(0, Z3), (12, (0, 0, 3)), (24, (0, 0, -3)), (38, Z3), (52, (0, -34, 0)), (56, (0, -36, 0), "liniowo")]
            + [(60 + 4 * i, (0, 720 * (0.5 - 0.5 * math.cos(math.pi * (i + 1) / 9.0)), 0), "liniowo") for i in range(9)] + [(104, (4, 720, 0)), (112, (3, 720, 0)), (D, (0, 720, 0))])
    _wroc(k, "Krem", "przes", (38, Z3), (52, (0, -0.07, 0)), (56, (0, -0.07, 0), "liniowo"), (63, (0, 0.2, 0)), (74, (0, 0.1, 0)), (90, (0, 0.1, 0)), (98, (0, -0.04, 0)), (104, Z3))
    _wroc(k, "Babeczka", "obrot", (12, (0, 0, 2)), (24, (0, 0, -2)), (38, Z3), (63, (3, 0, 0)), (76, (0, 0, 3)), (85, (0, 0, -3)), (95, Z3))
    _wroc(k, "Glowa", "obrot", (10, (0, 14, 0)), (17, (0, 14, 0)), (23, (0, -14, 0)), (31, (0, -14, 0)), (40, Z3), (52, (5, 0, 0)), (61, (-3, 0, 0)), (75, (-1, 0, 4)), (84, (-1, 0, -4)), (96, Z3), (107, (5, 0, 0)))
    for s, zn in STRONY_:
        _wroc(k, "Oko" + s, "przes", (40, Z3), (50, (0, -0.2, -0.02)), (56, (0, -0.2, -0.02), "liniowo"), (61, (0, 0.05, 0)), (67, Z3), (103, Z3), (106, (0, -0.17, 0)), (110, (0, -0.17, 0)), (115, Z3))
        _wroc(k, "Oko" + s, "obrot", (62, Z3), (73, (0, 0, -10)), (82, (0, 0, 10)), (92, Z3))
        for i in (1, 2, 3):
            _wroc(k, "Noga%d%s" % (i, s), "obrot", (36, Z3), (52, (0, 0, zn * 4)), (56, (0, 0, zn * 4), "liniowo"), (61, (0, 0, zn * -18)), (67, Z3), (72 + i, (0, 0, zn * 14)), (77, (0, 0, zn * 2)), (81 + i, (0, 0, zn * 14)),
                  (87, (0, 0, zn * 2)), (94, Z3))


# =========================================================================== 6. COSMIC AXOLOTL (Legendary)
def cosmic_axolotl(p):
    sk = 0.32 / MRUG

    def skrzela(k, cz, a, tyl=0.0, f=0.0):
        """Pióropusze falują od góry do dołu; tyl = odwianie do tyłu."""
        for i, w in enumerate("GSD"):
            for s, zn in STRONY_:
                k.cykl("Skrzela%s%s" % (w, s), "obrot", (0, zn * a * 0.8, zn * a), czestosc=cz, faza=f - 0.12 * i, srodek=(0, zn * tyl, 0))
    k = p.klip("spoczynek", 100, petla=True)                # kołysze przytuloną gwiazdę, skrzela falują, koniec ogona się zwija
    _fala(k, "Tulow", ("obrot", (0, 0, 2.2), 1, 0.0))
    _fala(k, "Glowa", ("obrot", (0, 0, -5), 1, -0.08), ("obrot", (2, 0, 0), 2, 0.0), ("przes", (0, 0.015, 0), 2, 0.0, Z3))
    skrzela(k, 2, 7)
    _fala(k, "Gwiazda", ("obrot", (0, 0, 4), 1, -0.12))
    for s, zn in STRONY_:
        _fala(k, "Reka" + s, ("obrot", (2, 0, 2), 1, -0.12))
        _fala(k, "Noga" + s, ("obrot", (4, 0, 0), 2, 0.0 if zn > 0 else 0.5))
    _fala(k, "Ogon", ("obrot", (0, 2, 0), 1, 0.0))
    _fala(k, "Ogon2", ("obrot", (0, 7, 0), 2, -0.2), ("obrot", (0, 0, 5), 2, -0.05, (0, 0, -5)))
    _mrugniecia(k, (20, 62, 69), sk)

    k = p.klip("chod", 24, petla=True)                      # sunie w podskokach jak w wodzie: ogon wiosłuje, skrzela za nim
    _fala(k, "Tulow", ("przes", (0, 0.1, 0), 1, -0.25, (0, 0.1, 0)), ("obrot", (3, 4, 3), 1, 0.0, (7, 0, 0)))
    _fala(k, "Glowa", ("obrot", (3, -3, -4), 1, -0.1, (-6, 0, 0)))
    skrzela(k, 1, 9, 18, -0.15)
    _fala(k, "Gwiazda", ("obrot", (0, 0, 5), 1, -0.15))
    for s, zn in STRONY_:
        _fala(k, "Noga" + s, ("obrot", (22 if zn > 0 else 12, 0, 0), 1, 0.0 if zn > 0 else 0.5, (10 if zn > 0 else -14, 0, 0)))      # prawa stopa leży na ogonie: tylko w górę
        _fala(k, "Reka" + s, ("obrot", (3, 0, 2), 1, -0.15))
    _fala(k, "Ogon", ("obrot", (0, 9, 0), 1, -0.1))
    _fala(k, "Ogon2", ("obrot", (0, 18, 0), 1, -0.28), ("obrot", (0, 0, 5), 1, 0.0, (0, 0, -5)))

    def dod(k, f):
        for s, zn in STRONY_:
            for i, w in enumerate("GSD"):
                _klucze(k, "Skrzela%s%s" % (w, s), "obrot", [(0, Z3), (f(0.2), (0, zn * 10, zn * 8)), (f(0.4), (0, zn * 20, zn * -18)), (f(0.62), (0, zn * -8, zn * 20)), (f(0.76), (0, 0, zn * -8)), (f(1), Z3)])
            _klucze(k, "Noga" + s, "obrot", [(0, Z3), (f(0.42), (34 if zn > 0 else -26, 0, zn * 6)), (f(0.62), (4 * zn, 0, 0)), (f(0.7), Z3), (f(1), Z3)])
        _klucze(k, "Ogon2", "obrot", [(0, Z3), (f(0.24), (0, 0, -8)), (f(0.42), (0, 14, -14)), (f(0.58), (0, 0, -6)), (f(0.64), Z3), (f(0.8), (0, 0, -7)), (f(1), Z3)])
        _klucze(k, "Gwiazda", "obrot", [(0, Z3), (f(0.24), (0, 0, -7)), (f(0.5), (0, 0, 8)), (f(0.72), (0, 0, -5)), (f(1), Z3)])
        _glowa_skoku(k, f, "Glowa", 0.1)
    _skok(p, "radosc", 38, "Tulow", 0.8, 0.0, dod)
    _skok(p, "wyklucie", 32, "Tulow", 1.05, 0.0, dod, glebokosc=1.3)

    # popis „Wish Upon a Star”: tuli gwiazdę coraz mocniej, przysiada (cisza) → wyrzuca ją nad głowę, gwiazda wiruje i świeci
    # (uderzenie 0,5: deszcz gwiazdek), łapki w górze, skrzela rozłożone → gwiazda wraca w objęcia, radosne zakołysanie
    D = 124
    k = p.klip("popis", D, petla=False)
    _wroc(k, "Gwiazda", "przes", (40, Z3), (50, (0, -0.06, -0.02)), (55, (0, -0.07, -0.03), "liniowo"), (58, (0.03, 0.75, 0.5), "liniowo"), (62, (0.05, 1.95, 0.55)), (68, (0.05, 2.45, 0.0)), (86, (0.05, 2.38, 0.0)), (93, (0.05, 1.45, 0.62)), (96, (0.03, 0.7, 0.5), "liniowo"), (99, Z3, "liniowo"), (102, (0, -0.06, -0.02)), (108, Z3))
    _klucze(k, "Gwiazda", "obrot", [(0, Z3), (10, (0, 0, 7)), (22, (0, 0, -7)), (34, (0, 0, 5)), (42, Z3), (55, Z3, "liniowo")]
            + [(58 + 4 * i, (0, 720 * (0.5 - 0.5 * math.cos(math.pi * (i + 1) / 9.0)), 0), "liniowo") for i in range(9)] + [(99, (0, 720, 0)), (106, (0, 720, 6)), (113, (0, 720, -4)), (D, (0, 720, 0))])
    for s, zn in STRONY_:
        _wroc(k, "Reka" + s, "obrot", (10, (0, 0, 2)), (22, (0, 0, -2)), (36, Z3), (50, (6, 0, 0)), (55, (7, 0, 0), "liniowo"), (61, (-70, zn * 38, zn * 18)), (70, (-60, zn * 46, zn * 24)), (78, (-74, zn * 40, zn * 18)), (86, (-62, zn * 46, zn * 24)),
              (94, (-44, zn * 26, zn * 12)), (100, Z3), (104, (4, 0, 0)), (110, Z3))
        for i, w in enumerate("GSD"):
            _wroc(k, "Skrzela%s%s" % (w, s), "obrot", (12, (0, zn * 5, zn * 6)), (26, (0, zn * -5, zn * -6)), (50, (0, zn * 22, zn * (-16 + 14 * i))), (55, (0, zn * 24, zn * (-18 + 14 * i)), "liniowo"), (62 + i, (0, zn * -14, zn * (20 - 12 * i + 16 * (i == 2)))),
                  (70 + i, (0, zn * -4, zn * (4 + 10 * (i == 2)))), (78 + i, (0, zn * -14, zn * (18 - 11 * i + 16 * (i == 2)))), (87 + i, (0, zn * -6, zn * (4 + 10 * (i == 2)))), (101 + i, (0, zn * 14, zn * -10)), (112, (0, 0, zn * 6)))
        _wroc(k, "Noga" + s, "obrot", (50, Z3), (62, (16 * zn, 0, 0)), (72, (-6, 0, 0)), (80, (10 * zn, 0, 0)), (90, Z3), (101, (8 * zn, 0, 0)), (110, Z3))
    _wroc(k, "Tulow", "obrot", (10, (0, 0, 4)), (22, (0, 0, -4)), (36, (0, 0, 2)), (50, (6, 0, 0)), (55, (7, 0, 0), "liniowo"), (62, (-5, 0, 0)), (74, (-4, 0, 4)), (86, (-4, 0, -4)), (99, (4, 0, 0)), (106, (0, 0, 4)), (113, (0, 0, -3)))
    _wroc(k, "Tulow", "przes", (50, Z3), (55, Z3, "liniowo"), (62, (0, 0.4, 0)), (69, Z3), (99, Z3))
    _wroc(k, "Glowa", "obrot", (10, (4, 0, 7)), (22, (4, 0, -7)), (36, (3, 0, 0)), (50, (12, 0, 0)), (55, (13, 0, 0), "liniowo"), (64, (-14, 0, 0)), (74, (-14, 0, -6)), (86, (-14, 0, 6)), (99, (8, 0, 0)), (107, (4, 0, 9)), (114, (3, 0, -5)))
    _wroc(k, "Glowa", "przes", (50, (0, -0.07, 0)), (55, (0, -0.08, 0), "liniowo"), (63, (0, 0.05, 0)), (72, Z3), (99, (0, -0.07, 0)), (106, Z3))
    _wroc(k, "Ogon2", "obrot", (12, (0, 10, -4)), (26, (0, -10, -4)), (50, (0, 0, -12)), (55, (0, 0, -13), "liniowo"), (63, (0, 0, -16)), (69, (0, 0, -4)), (78, (0, 12, -8)), (87, (0, -12, -8)), (101, (0, 0, -10)), (110, Z3))
    _mrugniecia(k, (12, 24, 52, 102), sk)


KLIPY = {f.__name__: f for f in (prism_pegasus, gummy_cub, sprinkle_hedgehog, lolli_chameleon, cupcake_crab, cosmic_axolotl)}
