# -*- coding: utf-8 -*-
"""SANDWHIRL — klipy ruchu i walki (30 kl./s). Narzędzia (Poza, klip, kr, drg): klipy/skarabeusz_kulacz.py.

Wir, pierścień ruin i odłamki obracają się w każdej klatce każdego klipu (pełne obroty, zawsze w tę samą stronę, nigdy
szybciej niż ok. 50° na klatkę). Stopa leja trzyma się ziemi, gdy tułów się pochyla. Maska i dłonie unoszą się osobno.
"""
from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, razy_wektor
from swiat.postacie.gebokwiat import _T, _obrot_miedzy
from swiat.pustynia_potwory.klipy.skarabeusz_kulacz import ZERO, dod, drg, fala, klip, kr, mix, roz

CHWILE = {"atak": 11, "umiejetnosc": 30, "bariera": 18, "trafienie": 4, "unik": 11}
KROK_STUDY = 7.0                                                   # sunie bez nóg, więc liczba umowna (studów na cykl „ruch”)
DLON = {"L": (2.75, 2.75, 1.05), "P": (-2.8, 3.75, 1.0)}
MASKA, ODLAM = (0.0, 4.8, 1.2), (0.9, 6.5, 0.8)


def _obroty(f, dl, ile, tempo=None):
    """Kąt (stopnie) po `ile` pełnych obrotach na klip; tempo(f) = względna prędkość (domyślnie stała)."""
    if tempo is None:
        return 360.0 * ile * f / dl
    v = [tempo(i + 0.5) for i in range(dl)]
    return 360.0 * ile * (sum(v[:f])) / sum(v)


def _wir(P, katy, rot=ZERO, przes=ZERO, baza=ZERO, pierscien=0.0, zakop=False):
    """Tułów (rdzeń) pochylony o rot, górny lej z nim, dolny lej stoi stopą w punkcie `baza` i pochyla się tylko trochę."""
    P.u("Cialo", rot, przes)
    P.u("WirGora", macierz_obrotu(0, katy[1], 0))
    P.u("Krysztaly", macierz_obrotu(0, katy[2], 0), (0, pierscien, 0))
    R = mnoz(macierz_obrotu(rot[0] * 0.35, rot[1], rot[2] * 0.35), macierz_obrotu(0, katy[0], 0))
    P.w("WirDol", R, ZERO, baza)
    if not zakop:
        d = P.dol(("WirDol",)) + 0.09
        if d < 0:
            P.w("WirDol", R, ZERO, (baza[0], baza[1] - d, baza[2]))


def _dlon(P, s, przes=ZERO, rot=ZERO, swiat=None, ziemia=False):
    """Dłoń: przes = odsunięcie od spoczynku (x dodatnie = na zewnątrz), rot = dodatkowy obrót (ry, rz w lustrze);
    swiat = położenie w świecie zamiast przy ciele. Okruchy ramienia rozkładają się między barkiem a dłonią."""
    zn = 1 if s == "L" else -1
    q, st = DLON[s], P.p.kosci["Ramie" + s]["staw"]
    Rc, _ = P.sw("Cialo")
    R = mnoz(Rc, macierz_obrotu(rot[0], zn * rot[1], zn * rot[2]))
    cel = swiat or P.pkt("Cialo", dod(q, (zn * przes[0], przes[1], przes[2])))

    def ustaw(c):
        bark = P.pkt("Cialo", st)
        d, v = razy_wektor(_T(Rc), roz(c, bark)), roz(q, st)
        Rr = _obrot_miedzy(v, d)
        P.u("Ramie" + s, Rr, tuple(0.5 * a for a in roz(d, razy_wektor(Rr, v))))
        P.w("Dlon" + s, R, q, c)
    ustaw(cel)
    if ziemia:
        dno = P.dol(("Dlon" + s,)) + 0.04
        if dno < 0:
            ustaw((cel[0], cel[1] - dno, cel[2]))


def _maska(P, rot=ZERO, przes=ZERO, odlam=ZERO, odl_rot=ZERO):
    P.u("Glowa", rot, przes)
    P.u("Czubek", odl_rot, odlam)


def dodaj(p):
    p.zaczep_w("SzponyAttachment", "DlonL", (3.1, 3.95, 1.95))     # czubki szponów lewej dłoni = punkt ciosu
    p.zaczep_w("PiersAttachment", "Cialo", (0, 2.6, 0.7))

    def idle(P, f):
        """Wisi i obserwuje: maska powoli przechyla się na boki, dłonie falują każda po swojemu."""
        t = f / 60.0
        o = 0.5 - 0.5 * fala(t, 1, 0.25)
        _wir(P, [_obroty(f, 60, n) for n in (3, 2, 1)], (2 * fala(t), 0, 2.4 * fala(t)), (0, 0.16 * o, 0), pierscien=0.14 * fala(t))
        _maska(P, (3.5 * fala(t), 5 * fala(t), -5 * fala(t)), (0, 0.14 * o, 0), (0.03 * fala(t), 0.16 * fala(t), 0), (0, 14 * fala(t), 6 * fala(t)))
        _dlon(P, "L", (0.1 * fala(t), 0.2 * fala(t), 0.12 * o), (9 * fala(t), 0, 5 * fala(t, 2)))
        _dlon(P, "P", (0.08 * fala(t), -0.2 * fala(t), 0.1 * o), (4 * fala(t), 6 * fala(t), -4 * fala(t)))
    klip(p, "idle", 60, idle, True)

    def ruch(P, f):
        """Sunie falami: rzuca się maską naprzód, lej zostaje z tyłu i dogania, szpony prowadzą."""
        t = f / 30.0
        o, o2 = 0.5 - 0.5 * fala(t, 1, 0.25), 0.5 - 0.5 * fala(t - 0.1, 1, 0.25) - 0.0955
        _wir(P, [_obroty(f, 30, n) for n in (2, 1, 1)], (15 * o, 0, 3 * fala(t)), (0, 0.12 * o, 0.3 * o), (0, 0, -0.4 * o))
        _maska(P, (-9 * o2, 0, -3 * fala(t)), (0, 0.05 * fala(t), 0.15 * o2), (0, 0.1 * fala(t), -0.25 * o2), (-12 * o2, 0, 0))
        _dlon(P, "L", (0.1 * o, 0.35 * o2, 0.75 * o2), (34 * o2, -8 * o, 0))
        _dlon(P, "P", (0.1 * o, -0.45 * o, -0.55 * o2), (12 * o2, 0, 0))
    klip(p, "ruch", 30, ruch, True)

    def atak(P, f):
        """Oderwana lewa dłoń bierze zamach zza ucha i tnie szponami w poprzek przed siebie (kl. 11)."""
        tempo = (lambda i: kr(i, (0, 1.0), (7, 1.0), (11, 2.2), (20, 1.0), (27, 1.0)))
        tw = kr(f, (0, 0.0), (7, 22.0, "wy"), (11, -26.0, "we"), (15, -30.0, "wy"), (27, 0.0))
        rx = kr(f, (0, 0.0), (7, -8.0), (11, 11.0, "we"), (16, 8.0), (27, 0.0))
        _wir(P, [_obroty(f, 27, n, tempo) for n in (2, 1, 1)], (rx, tw, 0), (0, kr(f, (0, 0.0), (7, 0.2), (12, -0.1, "we"), (27, 0.0)), 0.35 * max(0, rx) / 11), (0, 0, 0))
        _maska(P, (kr(f, (0, 0.0), (7, -8.0), (12, 10.0, "we"), (27, 0.0)), -0.7 * tw, kr(f, (0, 0.0), (7, 8.0), (12, -8.0, "we"), (27, 0.0))), ZERO,
               (0, drg(f, 11, 0.3, 9, 6), kr(f, (6, 0.0), (11, -0.25), (20, 0.0))), (drg(f, 11, 20, 9, 6), 0, 0))
        _dlon(P, "L", kr(f, (0, ZERO), (7, (0.8, 2.0, -1.2), "wy"), (9, (0.55, 1.6, 1.3), "we"), (11, (-1.0, 0.75, 3.1), "l"), (14, (-2.4, -0.6, 2.7), "wy"), (27, ZERO)),
              kr(f, (0, ZERO), (7, (-42.0, 20.0, -22.0), "wy"), (11, (68.0, -14.0, 24.0), "we"), (14, (88.0, -30.0, 42.0), "wy"), (27, ZERO)))
        _dlon(P, "P", kr(f, (0, ZERO), (7, (0.1, 0.1, 0.5)), (12, (0.5, 0.3, -0.7), "we"), (27, ZERO)), kr(f, (0, ZERO), (12, (-14.0, 0.0, -10.0)), (27, ZERO)))
    klip(p, "atak", 27, atak)

    def umiejetnosc(P, f):
        """Kula ognia: wir się rozpędza, obie dłonie ściskają rozgrzane szkło nad maską, chwila drżenia i rzut (kl. 30)."""
        tempo = (lambda i: kr(i, (0, 1.0), (20, 2.6), (26, 2.6), (32, 1.4), (48, 1.0)))
        drz = kr(f, (14, 0.0), (21, 1.0), (25, 1.0), (27, 0.0))
        a, b = drz * fala(f / 5.0), drz * fala(f / 3.0)
        rx = kr(f, (0, 0.0), (18, -11.0), (25, -15.0), (30, 17.0, "we"), (36, 12.0), (48, 0.0))
        _wir(P, [_obroty(f, 48, n, tempo) for n in (4, 3, 2)], (rx, kr(f, (0, 0.0), (25, -14.0), (30, 16.0, "we"), (48, 0.0)), 0.8 * a),
             (0, kr(f, (0, 0.0), (24, 0.35), (30, -0.1, "we"), (48, 0.0)), kr(f, (0, 0.0), (25, -0.25), (30, 0.45, "we"), (36, 0.35), (48, 0.0))), pierscien=kr(f, (0, 0.0), (24, 0.8), (31, 0.1, "we"), (48, 0.0)))
        _maska(P, (kr(f, (0, 0.0), (18, 9.0), (25, 12.0), (30, -4.0, "we"), (48, 0.0)) + b, kr(f, (0, 0.0), (25, 12.0), (30, -12.0, "we"), (48, 0.0)), 0.8 * a),
               (0, kr(f, (0, 0.0), (22, -0.12), (30, 0.1, "we"), (48, 0.0)), 0), (0, kr(f, (0, 0.0), (24, -0.15), (30, 0.4, "we"), (48, 0.0)), 0), (0, 4 * b, 0))
        _dlon(P, "P", dod(kr(f, (0, ZERO), (10, (0.3, 1.4, -0.5)), (18, (-0.9, 3.3, -0.5)), (25, (-0.9, 3.4, -0.8)), (28, (-1.0, 2.9, 1.8), "we"), (30, (-1.9, 0.9, 3.3), "l"), (34, (-2.1, 0.1, 3.0), "wy"), (48, ZERO)),
                          (0.04 * a, 0.04 * b, 0)), kr(f, (0, ZERO), (18, (4.0, 0.0, 0.0)), (25, (-14.0, 0.0, 0.0)), (30, (70.0, 0.0, 0.0), "we"), (35, (82.0, 0.0, 0.0)), (48, ZERO)))
        _dlon(P, "L", dod(kr(f, (0, ZERO), (9, (0.6, 2.4, 0.2)), (18, (-1.7, 5.6, -0.3)), (25, (-1.95, 5.5, -0.5)), (30, (0.6, 1.2, -0.9), "we"), (36, (0.5, 0.2, -0.6)), (48, ZERO)),
                          (0.05 * b, 0.04 * a, 0)), kr(f, (0, ZERO), (9, (-10.0, 0.0, 10.0)), (18, (0.0, 0.0, 92.0)), (25, (0.0, 0.0, 96.0)), (30, (-25.0, 0.0, -20.0), "we"), (48, ZERO)))
    klip(p, "umiejetnosc", 48, umiejetnosc)

    def bariera(P, f):
        """Dłonie zgarniają piasek przy ziemi i wyrywają go w górę jak ścianę (kl. 18); pierścień ruin wirujący na piersi osłania rdzeń."""
        tempo = (lambda i: kr(i, (0, 1.0), (18, 2.5), (28, 2.5), (40, 1.0)))
        g = kr(f, (9, 0.0), (18, 1.0, "we"), (29, 1.0), (40, 0.0))
        dr = g * 1.2 * fala(f / 4.0)
        _wir(P, [_obroty(f, 40, n, tempo) for n in (4, 2, 2)], (kr(f, (0, 0.0), (9, 13.0), (18, -9.0, "we"), (29, -6.0), (40, 0.0)), 0, 0),
             (0, kr(f, (0, 0.0), (9, -0.25), (18, 0.3, "we"), (29, 0.2), (40, 0.0)), 0), pierscien=1.25 * g + kr(f, (0, 0.0), (8, 0.3), (18, 0.0)))
        _maska(P, (kr(f, (0, 0.0), (9, 10.0), (18, 2.0, "we"), (40, 0.0)) + dr, 0, 0), (0, -0.1 * g, -0.1 * g), (0, 0.3 * g, 0), (0, 25 * g, 0))
        _dlon(P, "L", dod(kr(f, (0, ZERO), (9, (-1.5, -1.15, 1.7)), (12, (-1.3, -1.1, 2.0)), (18, (0.1, 2.3, 1.7), "we"), (21, (0.15, 2.0, 1.6)), (29, (0.15, 2.0, 1.6)), (40, ZERO)), (0, 0.05 * dr, 0)),
              kr(f, (0, ZERO), (9, (55.0, 0.0, 25.0)), (18, (-16.0, 0.0, 10.0), "we"), (29, (-12.0, 0.0, 10.0)), (40, ZERO)))
        _dlon(P, "P", dod(kr(f, (0, ZERO), (9, (-1.5, -2.1, 1.7)), (12, (-1.3, -2.0, 2.0)), (18, (0.1, 1.3, 1.7), "we"), (21, (0.15, 1.0, 1.6)), (29, (0.15, 1.0, 1.6)), (40, ZERO)), (0, -0.05 * dr, 0)),
              kr(f, (0, ZERO), (9, (30.0, 0.0, 0.0)), (18, (14.0, 0.0, 0.0), "we"), (29, (12.0, 0.0, 0.0)), (40, ZERO)))
    klip(p, "bariera", 40, bariera)

    def trafienie(P, f):
        """Cios wygina lej w tył, maska odskakuje od wiru, dłonie rozrzuca na boki; wszystko wraca po kolei."""
        u, m = kr(f, (0, 0.0), (4, 1.0, "wy3"), (18, 0.0)), kr(f, (0, 0.0), (5, 1.0, "wy3"), (18, 0.0))
        _wir(P, [_obroty(f, 18, n) for n in (1, 1, 1)], (-17 * u + drg(f, 6, 6, 9, 4), 9 * u, 6 * u), (0, 0, -0.45 * u), pierscien=-0.3 * u)
        _maska(P, (-12 * m + drg(f, 6, 9, 8, 4), -12 * m, 10 * m), (0.12 * m, 0.28 * m, -0.2 * m), (0.25 * m, 0.7 * m, -0.2 * m), (-30 * m, 20 * m, 0))
        _dlon(P, "L", (0.8 * m, 0.7 * m, -0.3 * m), (-25 * m, 0, -24 * m))
        _dlon(P, "P", (0.6 * m, 0.3 * m, -0.3 * m), (-18 * m, 0, -14 * m))
    klip(p, "trafienie", 18, trafienie)

    def unik(P, f):
        """Kładzie się na bok i przelatuje 1,5 studa w lewo (kl. 11), maska i dłonie ciągną się za wirem; wraca szerokim łukiem."""
        x, xb = kr(f, (0, 0.0), (2, -0.1), (10, 1.5, "wy"), (13, 1.5), (24, 0.0)), kr(f, (1, 0.0), (11, 1.5), (14, 1.5), (24, 0.0))
        xm, xd = kr(f, (2, 0.0), (12, 1.5), (14, 1.5), (24, 0.0)), kr(f, (3, 0.0), (13, 1.5), (15, 1.5), (24, 0.0))
        tempo = (lambda i: kr(i, (0, 1.0), (6, 2.2), (14, 1.2), (24, 1.0)))
        _wir(P, [_obroty(f, 24, n, tempo) for n in (2, 1, 1)], (0, 0, kr(f, (0, 0.0), (2, 4.0), (6, -24.0), (12, 8.0), (18, 9.0), (24, 0.0))),
             (x, -0.35 * kr(f, (0, 0.0), (6, 1.0), (13, 0.0)), 0.5 * fala(kr(f, (13, 0.0), (24, 0.5)))), (xb, 0, 0), pierscien=kr(f, (0, 0.0), (6, 0.6), (13, 0.0)))
        _maska(P, (0, 0, kr(f, (0, 0.0), (6, 16.0), (12, -10.0), (24, 0.0))), ((xm - x) * 0.6, 0, 0), ((xd - x) * 0.6, 0.1, 0) if 0 < f < 24 else ZERO, (0, 0, 20 * (x - xm)))
        _dlon(P, "L", ((xd - x) * 0.9, 0.5 * (x - xd), -0.2 * abs(x - xd)), (0, 0, 22 * (x - xd)))
        _dlon(P, "P", ((x - xd) * 0.9, 0.4 * (x - xd), -0.3 * abs(x - xd)), (0, 0, -16 * (x - xd)))
    klip(p, "unik", 24, unik)

    def upadek(P, f):
        """Wir gubi rytm, zatacza się i zapada w ziemię; pierścień tonie w piasku, dłonie spadają, na końcu na kopiec pada maska."""
        kat = [360.0 * n * kr(f, (0, 0.0), (42, 1.0, "wy")) for n in (3, 2, 1)]
        g = kr(f, (4, 0.0), (18, 1.0), (24, 1.0), (36, 0.0))
        za = kr(f, (18, 0.0), (36, 1.0, "we"))
        rx, rz = 12 * g * fala(f / 16.0, 1, 0.25), 13 * g * fala(f / 16.0)
        rx += kr(f, (0, 0.0), (4, -13.0, "wy"), (12, 0.0))
        _wir(P, kat, (rx, 0, rz), (0, -2.0 * za, -0.25 * kr(f, (0, 0.0), (4, 1.0), (12, 0.0))), (0, -1.55 * za, 0), pierscien=-0.7 * za, zakop=True)
        # maska: najpierw przy ciele, potem spada osobno przed kopiec i kładzie się licem do góry
        sp = kr(f, (20, 0.0), (36, 1.0, "we"))
        odb_ = 0.45 * max(0.0, fala(kr(f, (36, 0.0), (43, 0.5, "l")))) + 0.12 * max(0.0, fala(kr(f, (43, 0.0), (47, 0.5, "l"))))
        gr = (kr(f, (0, 0.0), (4, -12.0, "wy"), (12, 5.0), (20, 0.0)), 0, -0.8 * rz)
        P.u("Glowa", gr)
        R0, c0 = P.sw("Glowa")[0], P.pkt("Glowa", MASKA)
        obr = kr(f, (20, ZERO), (36, (-56.0, 10.0, 14.0)), (41, (-48.0, 10.0, 10.0)), (46, (-53.0, 10.0, 12.0)))
        P.w("Glowa", mnoz(macierz_obrotu(*obr), R0), MASKA, dod(mix(c0, (0.35, 1.0, 2.5), sp), (0, odb_, 0)))
        co = P.pkt("Glowa", ODLAM)
        so = kr(f, (14, 0.0), (33, 1.0, "we"))
        Ro = macierz_obrotu(*kr(f, (14, ZERO), (33, (-75.0, 40.0, 30.0)), (38, (-84.0, 46.0, 24.0))))
        cel = mix(co, (2.1, 0.45, 2.2), so)
        P.w("Czubek", Ro, ODLAM, cel)
        dno = P.dol(("Czubek",)) + 0.1
        if dno < 0:
            P.w("Czubek", Ro, ODLAM, (cel[0], cel[1] - dno, cel[2]))
        for s, f0, kon, r in (("L", 29, (3.1, 0.3, 1.5), (82.0, -18.0, 0.0)), ("P", 33, (-2.9, 0.4, 1.3), (64.0, -24.0, 20.0))):
            q = dod(P.pkt("Cialo", DLON[s]), (0, 2.0 * za, 0))
            u = kr(f, (f0 - 13, 0.0), (f0, 1.0, "we"))
            hop = 0.3 * max(0.0, fala(kr(f, (f0, 0.0), (f0 + 6, 0.5, "l"))))
            _dlon(P, s, rot=kr(f, (0, ZERO), (4, (-20.0, 0.0, -18.0), "wy"), (f0 - 12, (-6.0, 0.0, 0.0)), (f0, r, "we")),
                  swiat=dod(mix(q, kon, u), (0, hop, 0)), ziemia=True)
    klip(p, "upadek", 60, upadek)

    def wiwat(P, f):
        """Triumf: burza rośnie, dłonie w niebo, maska ryczy i drży; potem pochyla się nisko i grozi szponami."""
        t = f / 60.0
        g = kr(f, (0, 0.0), (4, -0.12), (12, 1.06), (16, 1.0), (30, 1.0), (39, 0.0))
        n = kr(f, (31, 0.0), (40, 1.0), (49, 1.0), (60, 0.0))
        d = 1.7 * fala(f / 4.0) * max(kr(f, (9, 0.0), (13, 1.0), (28, 1.0), (32, 0.0)), 0.5 * kr(f, (39, 0.0), (42, 1.0), (47, 1.0), (50, 0.0)))
        _wir(P, [_obroty(f, 60, k) for k in (5, 4, 3)], (-9 * g + 15 * n, 5 * fala(t, 2) * g, 0.4 * d), (0, 0.4 * g - 0.15 * n, 0.3 * n), pierscien=1.0 * g + 0.35 * n)
        _maska(P, (-15 * g + 4 * n + d, -7 * n * fala((f - 39) / 11.0), 0.8 * d), (0, 0.3 * g, 0.1 * n), (0, 0.45 * g, 0), (0, 40 * g, 0))
        _dlon(P, "L", (0.6 * g - 0.5 * n, 3.4 * g + 0.9 * n, 0.1 * g + 1.9 * n), (-14 * g + 38 * n + 2 * d, 0, -16 * g + 8 * n))
        _dlon(P, "P", (0.6 * g + 0.2 * n, 2.5 * g - 0.4 * n, 0.1 * g - 0.5 * n), (-8 * g, 0, -12 * g + d))
    klip(p, "wiwat", 60, wiwat, True)
