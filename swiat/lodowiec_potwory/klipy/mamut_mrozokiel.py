# -*- coding: utf-8 -*-
"""FROSTTUSK MAMMOTH — klipy ruchu i walki (30 kl./s). Charakter: niewyspany olbrzym; wszystko robi powoli, aż nagle robi to całym ciężarem.

Trąba i kły zastępują ręce. Staje dęba wokół linii tylnych stóp (`_deba`), nogi stojące zostają pionowo.
`przebudzenie` zaczyna walkę ze snu, `upadek` kończy ją snem (nie rozpada się), `oddaje_klucz` — trąba z kluczem do Wulkanu.
`pekniecie` = lód na grzbiecie pęka przy progu życia. Umiejętności grane „z miejsca” wypuszczają efekt w klatce 13.
CHWILE = klatka trafienia. KROK_STUDY = droga jednego cyklu chodu.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 14, "ogluszajace_uderzenie": 13, "lodowy_pocisk": 13, "kamienna_skora": 13, "pekniecie": 6, "trafienie": 4}
KROK_STUDY = 5.2
MRUG = 1.5
STRONY = (("L", 1), ("P", -1))
TYL = (-5.4, -5.3)                                            # linia tylnych stóp od stawu Cialo: (dy, dz)


def _deba(q, kat):
    """Staje dęba o `kat` stopni (przód w górę); tylne nogi zostają pionowo."""
    q.wokol("Cialo", -kat, TYL)
    for s, _ in STRONY:
        q.obr("NogaT" + s, rx=kat)
        a = math.radians(kat)
        q.prz("NogaT" + s, y=5.0 * (1 - math.cos(a)), z=-0.6 * math.sin(a))


def _traba(q, gora, koniec=None, bok=0.0):
    """gora > 0 unosi trąbę w przód i w górę; koniec = osobne zgięcie końcówki."""
    q.obr("Traba1", rx=-gora, ry=bok)
    q.obr("Traba2", rx=-(gora * 0.5 if koniec is None else koniec), ry=bok * 0.6)


def _oczy(q, zamk):
    q.prz("Powieki", z=MRUG * zamk)


def _mrug(f, *klatki):
    return max(kr(f, (a, 0), (a + 2, 1), (a + 4, 1), (a + 7, 0)) for a in klatki)


def _zgiecie(il, dl):
    """Kąt złożenia nogi długości `dl`, przy którym stopa zostaje na lodzie, gdy tułów opada."""
    return math.degrees(math.acos(max(-1.0, min(1.0, 1 - 3.55 * il / dl))))


def _spi(q, il):
    """Śpi (il = 0…1): brzuch na lodzie, nogi pod siebie, łeb niżej, trąba zwinięta, oczy zamknięte."""
    q.prz("Cialo", y=-3.55 * il)
    q.obr("Cialo", rx=3 * il)
    for s, zn in STRONY:
        q.obr("NogaP" + s, rx=-_zgiecie(il, 5.0), ry=zn * 10 * il)
        q.prz("NogaP" + s, y=0.9 * il + 0.6 * il * (1 - il), z=-0.4 * il, x=zn * 0.5 * il)
        q.obr("NogaT" + s, rx=-_zgiecie(il, 4.8), ry=zn * 14 * il)
        q.prz("NogaT" + s, y=0.8 * il + 2.6 * il * (1 - il), z=-1.4 * il, x=zn * 0.7 * il)
        q.obr("Ucho" + s, rz=-zn * 10 * il)
    q.prz("Glowa", y=-0.5 * il)
    q.obr("Glowa", rx=-9 * il)
    q.obr("Traba1", rx=-58 * il)
    q.obr("Traba2", rx=-52 * il, ry=34 * il)
    q.obr("Ogon", rx=-26 * il)
    _oczy(q, il)


def idle(q, f):                                              # 3,3 s: oddech, uszy, trąba buja się i węszy, mruga, macha ogonem
    t = f / 100.0
    q.prz("Cialo", y=0.08 * fala(t, 2))
    q.obr("Glowa", rx=2 * fala(t, 2, -0.1), rz=2.5 * fala(t), ry=kr(f, (0, 0), (30, 0), (42, 10), (60, 10), (72, 0), (100, 0)))
    _traba(q, 7 + 6 * fala(t, 2, 0.1) - 7 + kr(f, (34, 0), (44, 22), (58, 22), (68, 0)), kr(f, (34, 0), (44, 26), (48, 14), (52, 28), (58, 14), (68, 0)) + 6 * fala(t, 2), 7 * fala(t))
    for s, zn in STRONY:
        q.obr("Ucho" + s, ry=-zn * (4 * fala(t, 2) + 26 * sum(luk(f, a, a + 8, 1) for a in (14, 78))))
        q.prz("NogaP" + s, y=-0.08 * fala(t, 2))
        q.prz("NogaT" + s, y=-0.08 * fala(t, 2))
    q.obr("Ogon", ry=16 * fala(t, 3), rx=5 * fala(t, 2))
    _oczy(q, _mrug(f, 24, 84))


def ruch(q, f):                                              # 1,6 s: ciężki stęp, łeb kiwa się nad każdą przednią nogą
    t = f / 48.0
    q.prz("Cialo", y=0.16 * fala(t, 2, 0.1))
    q.obr("Cialo", rz=2.2 * fala(t), rx=1.2 * fala(t, 2))
    q.obr("Zad", rz=-3 * fala(t, 1, 0.1), ry=2 * fala(t))
    for s, zn in STRONY:
        for n, fz in (("NogaP" + s, 0.0 if zn > 0 else 0.5), ("NogaT" + s, 0.75 if zn > 0 else 0.25)):
            w = fala(t, 1, fz)
            q.obr(n, rx=-19 * w)
            q.prz(n, y=0.5 * max(0.0, fala(t, 1, fz + 0.25)) - 0.16 * fala(t, 2, 0.1) + 0.35 * abs(w))
        q.obr("Ucho" + s, ry=-zn * (6 + 8 * fala(t, 2, -0.15)))
    q.obr("Glowa", rx=4 * fala(t, 2, -0.1), rz=-3 * fala(t))
    _traba(q, 4 + 7 * fala(t, 2, -0.25), 6 + 9 * fala(t, 2, -0.35), 8 * fala(t, 1, -0.1))
    q.obr("Ogon", ry=18 * fala(t, 1, -0.2), rx=-6)


def przebudzenie(q, f):                                      # 3,0 s (tylko na start): śpi, otwiera oczy, wstaje przodem, potem zadem, otrząsa się i trąbi
    il = kr(f, (0, 1), (14, 1), (34, 0.42), (40, 0.45), (56, 0.0), (90, 0))
    _spi(q, il)
    otw = kr(f, (0, 0), (8, 0), (11, 0.6), (15, 0.0), (20, 1), (90, 1))
    q.prz("Powieki", z=MRUG * ((1 - otw) - il))
    q.obr("Cialo", rx=kr(f, (14, 0), (32, -11), (44, -6), (56, 0)))
    otrz = kr(f, (54, 0), (57, 1), (66, 1), (71, 0))
    s0 = math.sin(2 * math.pi * f / 5.0)
    q.obr("Cialo", rz=4 * otrz * s0)
    q.obr("Glowa", rz=-9 * otrz * s0, rx=kr(f, (20, 0), (34, -12), (56, 6), (70, 0), (76, -20, "wy"), (84, -20), (90, 0)))
    g = kr(f, (68, 0), (76, 88, "wy"), (84, 88), (90, 0))
    _traba(q, g, g * 0.55 + 4 * math.sin(f * 2.2) * kr(f, (75, 0), (77, 1), (84, 1), (86, 0)), 12 * otrz * s0)
    for s, zn in STRONY:
        q.obr("Ucho" + s, ry=-zn * (30 * otrz * abs(s0) + kr(f, (70, 0), (77, 42, "wy"), (84, 42), (90, 0))))


def atak(q, f):                                              # 1,1 s: bierze łeb w bok i zamiata kłami (klatka 14)
    q.prz("Cialo", z=kr(f, (0, 0), (9, -0.6, "wy"), (14, 1.2, "we3"), (19, 1.1), (33, 0)))
    q.obr("Cialo", ry=kr(f, (0, 0), (9, 9, "wy"), (14, -9, "we3"), (33, 0)), rz=kr(f, (0, 0), (9, -3), (14, 3), (33, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (9, 34, "wy"), (14, -30, "we3"), (17, -36), (33, 0)), rx=kr(f, (0, 0), (9, 14, "wy"), (14, -4, "we3"), (17, -12), (33, 0)),
          rz=kr(f, (0, 0), (9, 14), (14, -14, "we3"), (33, 0)))
    _traba(q, kr(f, (0, 0), (9, 16), (14, 46, "we3"), (20, 30), (33, 0)), kr(f, (0, 0), (9, 30), (14, 60, "we3"), (33, 0)), kr(f, (0, 0), (9, -20), (15, 28, "we3"), (22, -8), (33, 0)))
    for s, zn in STRONY:
        q.obr("Ucho" + s, ry=-zn * kr(f, (0, 0), (9, 20), (15, 38, "we3"), (33, 0)))
        q.obr("NogaP" + s, rx=kr(f, (0, 0), (9, 5), (14, -8 if zn < 0 else 6, "we3"), (33, 0)))
    q.obr("Ogon", ry=kr(f, (0, 0), (9, -20), (15, 26), (33, 0)))


def kly_w_lod(q, f):                                         # 1,8 s: staje dęba i wali kłami i nogami w lód (klatka 13), szarpie łbem
    _deba(q, kr(f, (0, 0), (8, 25, "wy"), (10, 26), (13, -3, "we3"), (18, 1), (54, 0)))
    q.prz("Cialo", y=drg(f, 13, -0.35, 8, 5))
    for s, zn in STRONY:
        q.obr("NogaP" + s, rx=kr(f, (0, 0), (8, 22 if zn > 0 else -6, "wy"), (13, 3, "we3"), (20, 0), (54, 0)))
        q.obr("Ucho" + s, ry=-zn * kr(f, (0, 0), (8, 46, "wy"), (13, 6, "we3"), (17, 40), (30, 10), (54, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (8, -20, "wy"), (10, -22), (13, 34, "we3"), (17, 29), (24, 32), (34, 26), (48, -4), (54, 0)),
          rz=kr(f, (17, 0), (22, 9), (28, -9), (34, 5), (42, 0)))
    _traba(q, kr(f, (0, 0), (8, 70, "wy"), (13, 50, "we3"), (34, 42), (54, 0)), kr(f, (0, 0), (8, 60), (13, 80), (34, 60), (54, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (8, 24), (13, -40, "we3"), (22, 8), (54, 0)))


def zamiec(q, f):                                            # 2,1 s: wciąga powietrze trąbą, pęcznieje, dmucha (od klatki 13), kończy kichnięciem
    drz = math.sin(2 * math.pi * f / 2.5) * kr(f, (12, 0), (15, 1), (40, 1), (45, 0))
    q.prz("Cialo", z=kr(f, (0, 0), (9, -0.8, "wy"), (13, 0.7, "we3"), (40, 0.6), (63, 0)), y=kr(f, (0, 0), (9, 0.35, "wy"), (13, -0.2, "we3"), (40, -0.15), (63, 0)))
    for s, zn in STRONY:
        y = -kr(f, (0, 0), (9, 0.35, "wy"), (13, -0.2, "we3"), (40, -0.15), (63, 0))
        q.prz("NogaP" + s, y=y)
        q.prz("NogaT" + s, y=y)
        q.obr("Ucho" + s, ry=-zn * (kr(f, (0, 0), (9, 48, "wy"), (13, -8, "we3"), (40, 0), (50, 34), (63, 0)) + 5 * drz))
    q.obr("Glowa", rx=kr(f, (0, 0), (9, -20, "wy"), (10, -21), (13, 10, "we3"), (40, 8), (47, -12), (51, 16, "we3"), (63, 0)) + 0.8 * drz,
          ry=kr(f, (13, 0), (22, 9), (32, -9), (40, 0)))
    _traba(q, kr(f, (0, 0), (9, 30, "wy"), (13, 56, "we3"), (40, 52), (47, 20), (51, 44, "we3"), (63, 0)) + 1.6 * drz,
           kr(f, (0, 0), (9, -30, "wy"), (13, 20, "we3"), (40, 18), (47, -20), (51, 30, "we3"), (63, 0)) + 3 * drz)
    _oczy(q, kr(f, (0, 0), (43, 0), (47, 1), (52, 1), (56, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (9, 20), (13, -22, "we3"), (40, -14), (63, 0)) + 4 * drz)


def zamarza(q, f):                                           # 1,9 s: kuli się, lód na grzbiecie chowa się i wystrzela większy (klatka 13), prostuje się dumnie
    sc = kr(f, (0, 0), (9, 1, "wy"), (12, 1), (18, -0.25, "wy"), (30, -0.2), (56, 0))
    q.prz("Cialo", y=-0.7 * sc)
    for s, zn in STRONY:
        q.prz("NogaP" + s, y=0.7 * sc)
        q.prz("NogaT" + s, y=0.7 * sc)
        q.obr("Ucho" + s, ry=-zn * kr(f, (0, 0), (9, -8), (16, 40, "wy"), (34, 34), (56, 0)))
    for n, a in (("Grzebien1", 0), ("Grzebien2", 3)):
        q.prz(n, y=kr(f, (0, 0), (9, -1.9, "we"), (12 + a, -1.9), (15 + a, 0.55, "wy3"), (20 + a, -0.12), (25 + a, 0), (56, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (9, 22, "wy"), (12, 22), (18, -16, "wy"), (34, -14), (56, 0)))
    _traba(q, kr(f, (0, 0), (9, -8), (18, 74, "wy"), (34, 70), (56, 0)), kr(f, (0, 0), (9, 50), (18, 30), (34, 34), (56, 0)))
    drz = math.sin(2 * math.pi * f / 2.4) * kr(f, (6, 0), (9, 1), (14, 1), (18, 0))
    q.obr("Cialo", rz=1.1 * drz)
    _oczy(q, kr(f, (0, 0), (6, 1), (12, 1), (16, 0)))


def pekniecie(q, f):                                         # 1,2 s: lód na grzbiecie pęka (klatka 6), mamut przysiada, potem gniewnie potrząsa łbem
    q.prz("Cialo", y=kr(f, (0, 0), (6, -0.9, "we3"), (14, 0.1), (20, 0), (36, 0)), z=kr(f, (0, 0), (6, -0.6), (36, 0)))
    for s, zn in STRONY:
        y = -kr(f, (0, 0), (6, -0.9, "we3"), (14, 0.1), (20, 0), (36, 0))
        q.prz("NogaP" + s, y=y)
        q.prz("NogaT" + s, y=y)
        q.obr("Ucho" + s, ry=-zn * (kr(f, (0, 0), (6, 44, "wy"), (16, 10), (36, 0)) + 14 * abs(math.sin(f / 1.8)) * kr(f, (16, 0), (19, 1), (28, 1), (32, 0))))
    for n, zn in (("Grzebien1", 1), ("Grzebien2", -1)):
        q.prz(n, y=drg(f, 5, 0.7, 6, 5))
        q.obr(n, rz=zn * drg(f, 5, 12, 7, 6), rx=drg(f, 5, 8, 5, 5))
    q.obr("Glowa", rx=kr(f, (0, 0), (6, 18, "we3"), (14, -14), (30, -6), (36, 0)), rz=13 * math.sin(2 * math.pi * f / 7.0) * kr(f, (14, 0), (18, 1), (28, 1), (33, 0)))
    _traba(q, kr(f, (0, 0), (6, 34), (14, 50), (30, 24), (36, 0)), None, 16 * math.sin(2 * math.pi * f / 7.0 - 0.9) * kr(f, (14, 0), (18, 1), (28, 1), (34, 0)))


def trafienie(q, f):                                         # 0,8 s: cofa łeb, uszy klapią, mruży oczy
    q.prz("Cialo", z=kr(f, (0, 0), (4, -0.6, "wy"), (24, 0)))
    for s, zn in STRONY:
        q.obr("NogaP" + s, rx=kr(f, (0, 0), (4, -4), (24, 0)))
        q.obr("NogaT" + s, rx=kr(f, (0, 0), (4, -4), (24, 0)))
        q.obr("Ucho" + s, ry=-zn * kr(f, (0, 0), (4, 44, "wy"), (10, -4), (15, 16), (24, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (4, -17, "wy"), (12, 7), (24, 0)), ry=kr(f, (0, 0), (4, 14), (11, -7), (24, 0)))
    _traba(q, kr(f, (0, 0), (5, 34, "wy"), (13, -8), (24, 0)), kr(f, (0, 0), (5, 44, "wy"), (14, -10), (24, 0)))
    _oczy(q, kr(f, (0, 0), (2, 1), (7, 1), (10, 0)))
    for n in ("Grzebien1", "Grzebien2"):
        q.obr(n, rz=drg(f, 2, 5, 6, 5))


def upadek(q, f):                                            # 3,3 s: ziewa, kolana miękną, siada zadem, potem przodem i zasypia
    il = kr(f, (0, 0), (30, 0.0), (48, 0.4), (54, 0.37), (76, 1.03, "we"), (80, 0.97), (84, 1.0), (100, 1.0))
    _spi(q, il)
    zi = kr(f, (4, 0), (16, 1), (24, 1), (32, 0))
    q.obr("Glowa", rx=-24 * zi + kr(f, (30, 0), (46, 7), (60, 1), (76, 2), (84, 0)), rz=kr(f, (30, 0), (44, 7), (58, -6), (74, 0)))
    _traba(q, 80 * zi, 60 * zi + 5 * math.sin(f * 1.6) * zi)
    q.prz("Powieki", z=MRUG * (max(il, 0.85 * zi, kr(f, (32, 0), (40, 0.6), (46, 0.25), (56, 0.9))) - il))
    for s, zn in STRONY:
        q.obr("Ucho" + s, ry=-zn * 34 * zi)
    q.obr("Cialo", rz=kr(f, (30, 0), (42, 2.5), (56, -2.5), (76, 0)), rx=kr(f, (30, 0), (46, -8), (60, -5), (76, 0)))


def oddaje_klucz(q, f):                                      # 3,0 s (po walce): śpi, otwiera jedno oko, podaje trąbą klucz i zasypia z powrotem
    _spi(q, 1.0)
    il = kr(f, (0, 0), (10, 0), (28, 1), (62, 1), (80, 0), (90, 0))
    q.prz("Powieki", z=-MRUG * kr(f, (0, 0), (6, 0), (12, 0.5), (66, 0.5), (76, 0), (90, 0)))
    q.obr("Traba1", rx=22 * il, ry=0)
    q.obr("Traba2", rx=(52 - 40) * il + 5 * math.sin(f / 3.0) * kr(f, (30, 0), (34, 1), (58, 1), (62, 0)), ry=-34 * il)
    q.obr("Glowa", rx=-5 * il)
    q.prz("Cialo", y=0.06 * fala(f / 90.0, 2))


def wiwat(q, f):                                             # 2,3 s: staje dęba i trąbi, uszy rozłożone, ląduje aż trzęsie się lód
    k = kr(f, (0, 0), (8, -3), (20, 27, "wy"), (42, 26), (50, -2, "we3"), (56, 0), (70, 0))
    _deba(q, k)
    q.prz("Cialo", y=drg(f, 50, -0.3, 8, 5) - kr(f, (0, 0), (8, 0.0), (20, 0)))
    for s, zn in STRONY:
        q.obr("NogaP" + s, rx=kr(f, (0, 0), (8, 0), (20, 26 if zn > 0 else -4), (42, 20 if zn > 0 else 2), (50, 0, "we3"), (70, 0)) + 7 * math.sin(f / 2.5 + zn) * kr(f, (18, 0), (22, 1), (40, 1), (44, 0)))
        q.obr("Ucho" + s, ry=-zn * (kr(f, (0, 0), (20, 50, "wy"), (44, 50), (56, 10), (70, 0)) + 6 * math.sin(f / 1.7) * kr(f, (20, 0), (24, 1), (42, 1), (46, 0))))
    q.obr("Glowa", rx=kr(f, (0, 0), (8, 8), (20, -16, "wy"), (44, -14), (51, 12, "we"), (70, 0)))
    g = kr(f, (0, 0), (8, 0), (20, 92, "wy"), (44, 90), (54, 10), (70, 0))
    _traba(q, g, 0.45 * g + 5 * math.sin(f * 2.3) * kr(f, (20, 0), (24, 1), (42, 1), (46, 0)))
    q.obr("Ogon", rx=kr(f, (0, 0), (20, 26), (44, 22), (51, -30), (60, 6), (70, 0)))


def dodaj(p):
    nagraj(p, "idle", 100, idle, True)
    nagraj(p, "ruch", 48, ruch, True)
    nagraj(p, "przebudzenie", 90, przebudzenie)
    nagraj(p, "atak", 33, atak)
    nagraj(p, "ogluszajace_uderzenie", 54, kly_w_lod)
    nagraj(p, "lodowy_pocisk", 63, zamiec)
    nagraj(p, "kamienna_skora", 56, zamarza)
    nagraj(p, "pekniecie", 36, pekniecie)
    nagraj(p, "trafienie", 24, trafienie)
    nagraj(p, "upadek", 100, upadek)
    nagraj(p, "oddaje_klucz", 90, oddaje_klucz)
    nagraj(p, "wiwat", 70, wiwat)
