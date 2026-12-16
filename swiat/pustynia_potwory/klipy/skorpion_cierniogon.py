# -*- coding: utf-8 -*-
"""THORNTAIL SCORPION — klipy ruchu i walki (30 kl./s). Narzędzia (Poza, klip, kr, drg, krok): klipy/skarabeusz_kulacz.py.

Bieg w dwóch trójkach nóg (stopy w podporze stoją), ogon z czterech kul spóźnia się kula po kuli (bicz), kciuki kleszczy
otwierają się przed ciosem i zatrzaskują w klatce trafienia.
"""
from swiat.postacie.biblioteka.postac import macierz_obrotu, razy_wektor
from swiat.pustynia_potwory.klipy.skarabeusz_kulacz import ZERO, dod, drg, fala, klip, kr, krok, lustro, mix, os_kat

# atak ma dwa trafienia: lewy kleszcz kl. 8 (główne), prawy kl. 16
CHWILE = {"atak": 8, "atak_2": 16, "umiejetnosc": 24, "ogluszajace_uderzenie": 27, "trafienie": 4, "unik": 12}
KROK_STUDY = 4.8                                                   # studów na cykl „ruch” (dwa pełne kroki po 2,4 studa)
NOGI = {"Noga%d%s" % (i + 1, s): (zn * 2.45, 0.0, z) for i, z in enumerate((1.0, -0.35, -1.75)) for s, zn in (("L", 1), ("P", -1))}
A = ("Noga1L", "Noga2P", "Noga3L")                                 # pierwsza trójka; reszta = druga
OGON = ("Ogon1", "Ogon2", "Ogon3", "Ogon4", "Kwiat")


def _nogi(P, st=None, w=0.0):
    """st = {noga: przesunięcie stopy na ziemi albo (przesunięcie, w)}; w = 1 noga idzie za ciałem w powietrzu."""
    for n, q in NOGI.items():
        d = (st or {}).get(n, ZERO)
        d, ww = d if isinstance(d[0], tuple) else (d, w)
        P.celuj(n, q, mix(dod(q, d), P.pkt("Cialo", dod(q, d)), ww))


def _kleszcz(P, s, ramie=ZERO, dlon=ZERO, otw=0.0, wysun=ZERO):
    """Kleszcze, wartości jak dla lewej strony: ramie ry < 0 = do przodu, rz > 0 = w górę; dlon rx > 0 = opuszcza gardę;
    otw > 0 rozwiera kciuk (stopnie), < 0 zaciska."""
    zn = 1 if s == "L" else -1
    P.u("Ramie" + s, (ramie[0], zn * ramie[1], zn * ramie[2]), lustro(wysun, zn))
    P.u("Dlon" + s, (dlon[0], zn * dlon[1], zn * dlon[2]))
    P.u("Kciuk" + s, os_kat(razy_wektor(macierz_obrotu(-52, zn * 8, 0), (0, 1, 0)), -zn * otw))


def _ogon(P, rx=(0, 0, 0, 0, 0), rz=(0, 0, 0, 0, 0)):
    for n, a, b in zip(OGON, rx, rz):
        P.u(n, (a, 0, b))


def _bicz(f, opoznienie, *klucze):
    """Kąty pięciu kości ogona: te same klucze, każda następna kość spóźniona o `opoznienie` klatki."""
    return tuple(kr(f - i * opoznienie, *[(k[0], k[1][i]) + tuple(k[2:]) for k in klucze]) for i in range(5))


def _wahanie(t, amp, n=1, op=0.13):
    """Wahadło spóźniające się wzdłuż ogona, zaczyna się zerem."""
    return tuple(amp * (0.5 + 0.2 * i) * (fala(t, n, -op * i) - fala(0, n, -op * i)) for i in range(5))


def dodaj(p):
    p.zaczep_w("PiersAttachment", "Cialo", (0, 1.6, 0.9))

    def idle(P, f):
        """Przyczajony: ogon kołysze się jak wahadło, kleszcze trzaskają na zmianę, nogi przestępują."""
        t = f / 66.0
        o = 0.5 - 0.5 * fala(t, 1, 0.25)
        P.u("Cialo", (1.5 * fala(t), 2.5 * fala(t), 1.2 * fala(t)), (0, -0.12 * o, 0))
        P.u("Glowa", (3 * o, 5 * fala(t), -2 * fala(t)))
        for s, f0 in (("L", 16), ("P", 42)):
            c = kr(f, (f0 - 8, 0.0), (f0, 26.0), (f0 + 2, -5.0, "we3"), (f0 + 5, 10.0, "wy"), (f0 + 7, -3.0, "we"), (f0 + 13, 0.0))
            d = kr(f, (f0 - 8, 0.0), (f0, 1.0), (f0 + 13, 0.0))
            _kleszcz(P, s, (0, -6 * d, 4 * o + 5 * d), (-5 * o + 9 * d, 0, 0), c)
        _ogon(P, tuple(0.6 * v for v in _wahanie(t, 4, 2)), _wahanie(t, 9))
        kr1, kr2 = kr(f, (24, 0.0), (31, 1.0, "l")), kr(f, (52, 0.0), (59, 1.0, "l"))
        _nogi(P, {"Noga1L": (0, 0.22 * fala(kr1 / 2.0), 0), "Noga2P": (0, 0.18 * fala(kr2 / 2.0), 0)})
    klip(p, "idle", 66, idle, True)

    def ruch(P, f):
        """Szybki bieg: trójka za trójką, tułów nisko, kleszcze kołyszą się przeciwnie do nóg, ogon podskakuje z opóźnieniem."""
        c = f / 12.0
        st = {}
        for n in NOGI:
            dz, dy = krok(c + (0.25 if n in A else 0.75), KROK_STUDY / 8.0, 0.5)
            st[n] = (0, dy, dz)
        o = 0.5 - 0.5 * fala(c, 2, 0.25)
        P.u("Cialo", (2.5 * fala(c, 2, -0.1) + 1.5, 4 * fala(c), 2.5 * fala(c)), (0, 0.1 * o - 0.1, 0))
        P.u("Glowa", (-1.5 - 2 * fala(c, 2, -0.2), -4 * fala(c, 1, -0.05), -2 * fala(c)))
        for s, zn in (("L", 1), ("P", -1)):
            _kleszcz(P, s, (2 * fala(c, 2), zn * 8 * fala(c), 6 * o), (7 * fala(c, 2, -0.15), 0, 0), 9 + 9 * zn * fala(c, 1, -0.1))
        _ogon(P, tuple(5.5 * fala(c, 2, -0.11 * i) - 1 for i in range(5)), tuple(-(3 + i) * fala(c, 1, -0.1 * i) for i in range(5)))
        _nogi(P, st)
    klip(p, "ruch", 24, ruch, True)

    def atak(P, f):
        """Dwa szybkie chwyty: lewy kleszcz (kl. 8) i prawy (kl. 16), każdy z rozwarciem, skrętem tułowia i trzaskiem."""
        tw = kr(f, (0, 0.0), (4, 12.0, "wy"), (8, -15.0, "we"), (12, -19.0, "wy"), (16, 15.0, "we"), (19, 12.0), (24, 0.0))
        P.u("Cialo", (kr(f, (0, 0.0), (4, -4.0), (8, 4.0, "we"), (12, -2.0), (16, 5.0, "we"), (24, 0.0)), tw, -0.25 * tw),
            (0, kr(f, (0, 0.0), (4, -0.2), (8, 0.0), (12, -0.15), (16, 0.0), (24, 0.0)), kr(f, (0, 0.0), (4, -0.3), (8, 0.6, "we"), (12, 0.35), (16, 0.75, "we"), (24, 0.0))))
        P.u("Glowa", (kr(f, (0, 0.0), (8, 5.0), (12, 0.0), (16, 5.0), (24, 0.0)), -0.6 * tw, 0))
        for s, a, h in (("L", 0, 8), ("P", 6, 16)):
            k = (a, h - 3, h, h + 3, 24 if s == "P" else 18)
            _kleszcz(P, s, kr(f, (k[0], ZERO), (k[1], (-6.0, 20.0, 12.0), "wy"), (k[2], (4.0, -50.0, 2.0), "we"), (k[3], (4.0, -46.0, 0.0)), (k[4], ZERO)),
                     kr(f, (k[0], ZERO), (k[1], (-8.0, 14.0, 0.0), "wy"), (k[2], (46.0, 12.0, 0.0), "we"), (k[3], (40.0, 8.0, 0.0)), (k[4], ZERO)),
                     kr(f, (k[0], 0.0), (k[1], 36.0, "wy"), (k[2] - 1, 34.0), (k[2], -7.0, "l"), (k[3], -4.0), (k[4], 0.0)),
                     kr(f, (k[1], ZERO), (k[2], (0.0, 0.05, 0.35), "we"), (k[3], (0.0, 0.0, 0.3)), (k[4], ZERO)))
        _ogon(P, _bicz(f, 0.8, (0, (0, 0, 0, 0, 0)), (4, (-9, -6, -4, 4, 6)), (8, (9, 7, 5, 3, -4)), (12, (-5, -4, 0, 3, 4)), (16, (9, 8, 6, 4, -5)), (20, (0, 0, 0, 0, 0))),
              tuple(-0.35 * kr(f - i, (0, 0.0), (4, 12.0), (8, -15.0), (12, -19.0), (16, 15.0), (20, 0.0)) for i in range(5)))
        s1, s2 = fala(kr(f, (3, 0.0), (8, 0.5, "l"))), fala(kr(f, (11, 0.0), (16, 0.5, "l")))
        b1, b2 = kr(f, (3, 0.0), (8, 0.5), (18, 0.5), (23, 0.0)), kr(f, (11, 0.0), (16, 0.5), (19, 0.5), (24, 0.0))
        wr = 0.2 * fala(kr(f, (18, 0.0), (24, 0.5, "l")))
        _nogi(P, {"Noga1L": (0, 0.35 * s1 + wr, b1), "Noga1P": (0, 0.35 * s2 + wr, b2), "Noga2L": (0, 0.2 * s1 + wr, 0.6 * b1), "Noga2P": (0, 0.2 * s2 + wr, 0.6 * b2)})
    klip(p, "atak", 24, atak)

    def umiejetnosc(P, f):
        """Zatruta strzała: kleszcze rozkładają się jak podpory, ogon zwija się w tył, drży i strzela jak bicz nad głową (kl. 24)."""
        drz = kr(f, (12, 0.0), (17, 1.0), (20, 1.0), (22, 0.0)) * fala(f / 3.0)
        P.u("Cialo", (kr(f, (0, 0.0), (14, -8.0), (20, -10.0), (24, 11.0, "we"), (30, 7.0), (42, 0.0)) + 0.5 * drz, 0, 0.6 * drz),
            (0, kr(f, (0, 0.0), (14, -0.3), (20, -0.36), (24, 0.05, "we"), (30, 0.0), (42, 0.0)), kr(f, (0, 0.0), (18, -0.5), (21, -0.5), (24, 0.35, "we"), (31, 0.25), (42, 0.0))))
        P.u("Glowa", (kr(f, (0, 0.0), (16, 12.0), (20, 14.0), (24, -2.0, "we"), (42, 0.0)), 0, drz))
        g = kr(f, (0, 0.0), (13, 1.0), (28, 1.0), (40, 0.0))
        for s in "LP":
            _kleszcz(P, s, (0, 18 * g, 5 * g), (14 * g + drz, 10 * g, 0), kr(f, (3, 0.0), (14, 30.0), (22, 32.0), (24, -5.0, "we"), (40, 0.0)))
        _ogon(P, _bicz(f, 0.7, (0, (0, 0, 0, 0, 0)), (13, (-27, -20, -4, 22, 12)), (17.5, (-31, -24, -6, 26, 14)), (19.4, (-12, -24, -12, 22, 16), "we"),
                       (21.2, (42, 11, -12, -11, -32), "l"), (24, (47, 15, -9, -9, -34), "wy"), (28, (42, 10, -10, -8, -28)), (38, (0, 0, 0, 0, 0))),
              tuple(v * drz for v in (0.8, 1.2, 1.6, 2.0, 2.4)))
        _nogi(P, {"Noga1L": (0.15 * g, 0.2 * fala(g / 2.0), 0.25 * g), "Noga1P": (-0.15 * g, 0.2 * fala(g / 2.0), 0.25 * g)})
    klip(p, "umiejetnosc", 42, umiejetnosc)

    def ogluszajace(P, f):
        """Staje dęba, unosi oba kleszcze nad głowę i wbija je razem w ziemię przed sobą (kl. 27)."""
        rx = kr(f, (0, 0.0), (4, 4.0), (16, -27.0, "wy"), (22, -30.0), (27, 10.0, "we3"), (33, 7.0), (45, 0.0))
        P.u("Cialo", (rx, 0, drg(f, 27, 2.5, 7, 4)),
            (0, kr(f, (0, 0.0), (4, -0.2), (16, 0.5), (22, 0.6), (27, -0.02, "we3"), (33, 0.0), (45, 0.0)), kr(f, (0, 0.0), (16, -0.4), (22, -0.45), (27, 0.7, "we3"), (33, 0.6), (45, 0.0))))
        P.u("Glowa", (kr(f, (0, 0.0), (18, 12.0), (22, 10.0), (27, -4.0, "we"), (45, 0.0)), 0, 0))
        for s in "LP":
            _kleszcz(P, s, kr(f, (0, ZERO), (4, (0.0, 4.0, -4.0)), (16, (-20.0, -22.0, 34.0)), (22, (-24.0, -26.0, 38.0)), (27, (4.0, -42.0, 0.0), "we3"), (33, (4.0, -41.0, 2.0)), (45, ZERO)),
                     kr(f, (0, ZERO), (16, (-14.0, 0.0, 0.0)), (22, (-20.0, 0.0, 0.0)), (27, (45.0, 4.0, 0.0), "we3"), (33, (44.0, 4.0, 0.0)), (45, ZERO)),
                     kr(f, (4, 0.0), (16, 22.0), (21, 26.0), (25, -6.0, "we"), (40, 0.0)))
        _ogon(P, _bicz(f, 0.9, (0, (0, 0, 0, 0, 0)), (16, (14, 8, 4, 2, 0)), (22, (16, 10, 4, 2, 0)), (26, (-16, -12, -6, 2, 8), "we"), (31, (10, 10, 8, 4, -6)), (38, (0, 0, 0, 0, 0))))
        w = kr(f, (6, 0.0), (14, 1.0), (22, 1.0), (27, 0.0, "we"))
        d = kr(f, (22, 0.0), (27, 0.5, "we"), (34, 0.5), (41, 0.0))
        lu_ = 0.25 * fala(kr(f, (34, 0.0), (41, 0.5, "l")))
        _nogi(P, {n: ((0, lu_, d), w * (1.0 if n[4] == "1" else 0.55)) for n in ("Noga1L", "Noga1P", "Noga2L", "Noga2P")})
    klip(p, "ogluszajace_uderzenie", 45, ogluszajace)

    def trafienie(P, f):
        """Odrzut w tył, kleszcze zamykają się przed łbem jak tarcza, ogon biczuje w przód i wraca."""
        u = kr(f, (0, 0.0), (4, 1.0, "wy3"), (18, 0.0))
        P.u("Cialo", (-14 * u + drg(f, 5, 5, 8, 4), 8 * u, 8 * u + drg(f, 5, -4, 7, 4)), (0.1 * u, 0.1 * u, -0.8 * u))
        P.u("Glowa", (15 * u, -12 * u, 0))
        for s, z in (("L", 1.0), ("P", 0.8)):
            g = z * kr(f, (0, 0.0), (5, 1.0, "wy"), (9, 0.9), (18, 0.0))
            _kleszcz(P, s, (0, -34 * g, 10 * g), (-6 * g, -18 * g, 0), -6 * g)
        _ogon(P, tuple(kr(f - 0.8 * i, (0, 0.0), (4, v, "wy"), (9, -0.4 * v), (14, 0.0)) for i, v in enumerate((20, 16, 12, 8, -14))),
              tuple(kr(f - 0.8 * i, (0, 0.0), (4, -5.0, "wy"), (9, 4.0), (14, 0.0)) for i in range(5)))
        _nogi(P, {"Noga1L": (0, 0.25 * u, -0.5 * u), "Noga1P": (0, 0.1 * u, -0.4 * u), "Noga2L": (0, 0.15 * u, -0.3 * u)})
    klip(p, "trafienie", 18, trafienie)

    def unik(P, f):
        """Wkopuje się do połowy, ogon tnie piasek jak płetwa 1,5 studa w lewo, wyskakuje (kl. 12) i wraca biegiem."""
        x = kr(f, (0, 0.0), (3, 0.0), (11, 1.5), (14, 1.5), (24, 0.0))
        v = kr(f, (2, 0.0), (6, 1.0), (9, 1.0), (13, 0.0))
        gl = kr(f, (0, 0.0), (5, 1.0), (9, 1.0), (12, 0.0, "wy"))
        P.u("Cialo", (0, -8 * v, -10 * v + kr(f, (9, 0.0), (12, 9.0), (17, 4.0), (24, 0.0))), (x, kr(f, (0, 0.0), (2, 0.15), (5, -1.0, "we"), (9, -1.05), (12, 0.35, "wy"), (15, -0.12, "we"), (18, 0.0)), 0))
        P.u("Glowa", (-10 * gl, -10 * v, 0))
        for s in "LP":
            _kleszcz(P, s, (0, -14 * gl, 16 * gl), (-14 * gl, 0, 0), kr(f, (9, 0.0), (12, 30.0, "wy"), (14, -5.0, "we"), (20, 0.0)))
        _ogon(P, (-6 * gl, -5 * gl, 0, 4 * gl, 0), tuple(kr(f - 0.7 * i, (2, 0.0), (6, 9.0), (10, 7.0), (14, -8.0), (19, 3.0), (21, 0.0)) for i in range(5)))
        st = {}
        for n in NOGI:
            e = 0 if n in A else 3
            tam, nazad = kr(f, (3, 0.0), (11, 1.0)), kr(f, (14 + e, 0.0), (20 + e, 1.0))
            st[n] = (1.5 * (tam - nazad), -0.75 * gl + 0.45 * fala(nazad / 2.0) + 0.3 * fala(kr(f, (9, 0.0), (14, 0.5, "l"))), 0)
        _nogi(P, st)
    klip(p, "unik", 24, unik)

    def upadek(P, f):
        """Nogi rozjeżdżają się pod ciężarem pancerza, kleszcze opadają, ogon chwieje się jeszcze i na końcu wali się na bok."""
        sp = kr(f, (9, 0.0), (19, 1.0, "we"))
        P.u("Cialo", (kr(f, (0, 0.0), (4, -11.0, "wy"), (11, 4.0), (19, 1.0), (60, 1.0)), kr(f, (0, 0.0), (4, 5.0), (12, -6.0), (19, -4.0), (60, -4.0)), kr(f, (0, 0.0), (4, 5.0), (10, -7.0), (15, 5.0), (19, 2.0), (60, 2.0))),
            (0, kr(f, (0, 0.0), (4, 0.1), (9, -0.1), (19, -0.46, "we"), (23, -0.34, "wy"), (27, -0.46, "we")), kr(f, (0, 0.0), (4, -0.5, "wy"), (12, -0.2), (60, -0.2))))
        P.u("Glowa", (kr(f, (0, 0.0), (4, 12.0), (12, -8.0), (20, -3.0, "we"), (24, -8.0), (30, -4.0)), kr(f, (16, 0.0), (30, 9.0)), kr(f, (16, 0.0), (30, 5.0)))
            , (0, 0.1 * sp, 0))
        for s, o in (("L", 0), ("P", 3)):
            k = kr(f, (0, 0.0), (4, -0.4, "wy"), (9, -0.2), (20 + o, 1.0, "we"), (24 + o, 0.88, "wy"), (28 + o, 1.0, "we"))
            _kleszcz(P, s, (0, (-12 - 2 * o) * k, 2 * k), (58 * k, 0, 0), kr(f, (4, 0.0), (10, 24.0), (30, 14.0), (44, 8.0)))
        roz_ = {n: (0.42 * sp * (1 if n[-1] == "L" else -1), 0, (0.3 if n[4] == "1" else -0.25 if n[4] == "3" else 0) * sp) for n in NOGI}
        _nogi(P, roz_)
        # ogon: chwianie, potem upadek na lewy bok; kąty końcowe dobrane tak, żeby każda kula oparła się o ziemię
        pad = kr(f, (33, 0.0), (45, 1.0, "we3"), (49, 0.93, "wy"), (53, 1.0, "we"))
        if not hasattr(p, "_ogon_lezy") and f >= 33:
            rz, rx = [0.0] * 5, (-12, -6, -4, -8, -6)
            for i in range(5):
                _ogon(P, rx, tuple(rz))
                while rz[i] > -100 and (i == 4 or rz[i] > (-62, -40, -24, -20)[i]) and P.dol(OGON[i:i + 1]) > 0.05:
                    rz[i] -= 2
                    for n in OGON[i:]:
                        P.W.pop(n, None)
                    _ogon(P, rx, tuple(rz))
                    if i == 4 and rz[i] < -24:
                        break
            p._ogon_lezy = (rx, tuple(rz))
        rx1, rz1 = getattr(p, "_ogon_lezy", ((0,) * 5, (0,) * 5))
        ch = tuple(kr(f - 1.2 * i, (0, 0.0), (5, -7.0), (12, 8.0), (19, -10.0), (26, 8.0), (33, 3.0), (40, 0.0)) * (0.7 + 0.15 * i) for i in range(5))
        zg = tuple(kr(f - 1.2 * i, (0, 0.0), (5, 10.0, "wy"), (13, -6.0), (20, 9.0), (27, -3.0), (34, 0.0)) for i in range(5))
        _ogon(P, tuple(zg[i] + rx1[i] * pad for i in range(5)), tuple(ch[i] + rz1[i] * pad for i in range(5)))
    klip(p, "upadek", 60, upadek)

    def wiwat(P, f):
        """Triumf: staje wysoko, kleszcze szeroko w górze trzaskają w powietrze, ogon zatacza bicz; potem tupnięcie i groźba."""
        t = f / 60.0
        g = kr(f, (0, 0.0), (4, -0.15), (13, 1.0, "ow"), (34, 1.0), (39, 0.0, "we"))
        n = kr(f, (34, 0.0), (39, 1.0, "we"), (49, 1.0), (60, 0.0))
        drz = fala(f / 4.0) * kr(f, (11, 0.0), (15, 1.0), (30, 1.0), (34, 0.0))
        P.u("Cialo", (-17 * g + 5 * n + 0.6 * drz, 4 * fala(t, 2) * g, drg(f, 39, 2.5, 7, 4)), (0, 0.4 * g - 0.15 * n, -0.2 * g + 0.3 * n))
        P.u("Glowa", (-3 * g + 3 * n + drz, 7 * fala((f - 39) / 10.0) * n, drz))
        tr = {"L": ((14, 18), (26, 30)), "P": ((19, 23), (30, 34))}
        for s in "LP":
            c = kr(f, (4, 0.0), (12, 34.0), *[k for a, b in tr[s] for k in ((a, 34.0), (a + 2, -6.0, "we"), (b, 32.0, "wy"))] + [(39, -5.0, "we"), (46, 14.0), (49, -4.0, "we"), (60, 0.0)])
            _kleszcz(P, s, (-10 * g, 8 * g - 16 * n, 34 * g + 2 * n), (-12 * g + 12 * n + drz, 0, 0), c)
        _ogon(P, _bicz(f, 1.0, (0, (0, 0, 0, 0, 0)), (12, (-12, -10, -2, 8, 4)), (20, (6, 8, 8, 4, -6)), (28, (-12, -10, -2, 8, 4)), (39, (16, 14, 8, 2, -12), "we"), (48, (4, 2, 0, 0, 0)), (56, (0, 0, 0, 0, 0))),
              tuple(kr(f - i, (0, 0.0), (9, -9.0), (18, 11.0), (27, -11.0), (36, 4.0), (45, 0.0)) for i in range(5)))
        w = max(0.0, g)
        _nogi(P, {"Noga1L": ((0, 0.25 * drz * w, 0), w), "Noga1P": ((0, -0.25 * drz * w, 0), w)})
    klip(p, "wiwat", 60, wiwat, True)
