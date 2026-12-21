# -*- coding: utf-8 -*-
"""STONE SHEPHERD (Strażnik Gór) — klipy ruchu i walki (30 kl./s). Charakter: stary, spokojny, nieustępliwy; gra dzwonem.

Kostur jest dzieckiem dłoni, a ma stać wbity w ziemię, gdy tułów oddycha, cofa się albo osuwa. Dlatego kostur, dzwon
i latarnia są ustawiane NA KOŃCU klatki z położenia łańcucha kości (rachunek w płaszczyźnie YZ, czyli tylko obroty rx
i przesunięcia y, z): `_wbity` trzyma koniec kostura w ziemi i prowadzi kij przez pięść, `_wreku` ustawia kąt kija
trzymanego w powietrzu, `_wisi` wiesza dzwon i latarnię pionowo. Tułów i prawa ręka nie dostają więc obrotów ry / rz
w klipach z wbitym kosturem (inaczej kij by pływał).

CHWILE = klatka trafienia (dla `sygnal`: klatka, w której dzwon ma zacząć świecić). `unik` to odchylenie za kostur, bez odskoku.
"""
import math

from swiat.gory_potwory.klipy.narzedzia import drg, fala, kr, luk, nagraj

CHWILE = {"atak": 15, "sygnal": 18, "ogluszajace_uderzenie": 34, "miazdzacy_cios": 36, "lodowy_pocisk": 31, "trafienie": 4, "unik": 6}
KROK_STUDY = 3.6
RECE = (("L", 1), ("P", -1))
# stawy kości w spoczynku (y, z) — z kamienny_pasterz.zbuduj
J = {"Root": (0.0, 0.0), "Cialo": (3.4, 0.0), "Piers": (5.9, 0.3), "RamieP": (8.4, 0.9), "PrzedramieP": (6.5, 1.6), "DlonP": (6.7, 3.8),
     "Kostur": (6.7, 4.5), "RamieL": (8.4, 0.9), "PrzedramieL": (6.3, 1.7), "DlonL": (4.8, 3.7), "Latarnia": (3.4, 4.5)}
LANC_P = ("Cialo", "Piers", "RamieP", "PrzedramieP", "DlonP")
LANC_L = ("Cialo", "Piers", "RamieL", "PrzedramieL", "DlonL")
KIJ = 6.7                                                    # od końca kostura do chwytu
KZ = 4.5                                                     # gdzie koniec kostura stoi w spoczynku (z)
LAT_MIN = 3.2                                                # najniższe położenie zaczepu latarni (dno ok. 0,05 nad ziemią)


def _obr(v, a):
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def _swiat(q, lanc):
    """Kąt (rad) i położenie (y, z) ostatniej kości łańcucha po obrotach rx i przesunięciach y, z z pozy q."""
    a, w, poprz = 0.0, (0.0, 0.0), "Root"
    for n in lanc:
        t = q.t.get(n, (0.0, 0.0, 0.0))
        d = _obr((J[n][0] - J[poprz][0] + t[1], J[n][1] - J[poprz][1] + t[2]), a)
        w = (w[0] + d[0], w[1] + d[1])
        a += math.radians(q.o.get(n, (0.0, 0.0, 0.0))[0])
        poprz = n
    return a, w


def _kotwica(q, kosc, lanc, poz, kat):
    """Stawia kość `kosc` (dziecko ostatniej z `lanc`) w punkcie świata poz = (y, z) pod kątem świata kat (stopnie)."""
    a, w = _swiat(q, lanc)
    d = _obr((poz[0] - w[0], poz[1] - w[1]), -a)
    q.prz(kosc, y=d[0] - (J[kosc][0] - J[lanc[-1]][0]), z=d[1] - (J[kosc][1] - J[lanc[-1]][1]))
    q.obr(kosc, rx=kat - math.degrees(a))


def _wbity(q, y=0.0, z=0.0, wolny=0.0, kat_wolny=0.0):
    """Kostur stoi końcem w punkcie (y, KZ + z) i przechodzi przez pięść. wolny = 1: pięść go puściła, stoi pod kątem kat_wolny."""
    a, w = _swiat(q, LANC_P)
    piesc = _obr((0.0, 0.7), a)
    piesc = (w[0] + piesc[0], w[1] + piesc[1])
    kat = math.atan2(piesc[1] - (KZ + z), piesc[0] - y) * (1.0 - wolny) + math.radians(kat_wolny) * wolny
    _kotwica(q, "Kostur", LANC_P, (y + KIJ * math.cos(kat), KZ + z + KIJ * math.sin(kat)), math.degrees(kat))


def _wreku(q, kat):
    """Kostur niesiony w pięści pod kątem świata kat (stopnie; > 0 = hak z dzwonem w przód, koniec w tył)."""
    q.obr("Kostur", rx=kat - math.degrees(_swiat(q, LANC_P)[0]))


def _wisi(q, dzw_rx=0.0, dzw_rz=0.0, lat_rx=0.0, lat_rz=0.0):
    """Dzwon i latarnia wiszą pionowo bez względu na kij i rękę; argumenty to kołysanie. Wołać po kosturze."""
    q.obr("Dzwon", rx=dzw_rx - math.degrees(_swiat(q, LANC_P)[0]) - q.o.get("Kostur", (0.0, 0.0, 0.0))[0], rz=dzw_rz)
    a, w = _swiat(q, LANC_L)
    q.obr("Latarnia", rx=lat_rx - math.degrees(a), rz=lat_rz)
    y = _swiat(q, LANC_L + ("Latarnia",))[1][0]               # gdy ręka schodzi nisko, latarnia staje na ziemi (łańcuch luzuje się)
    if y < LAT_MIN:
        d = _obr((LAT_MIN - y, 0.0), -a)
        q.prz("Latarnia", y=d[0], z=d[1])


def idle(q, f):                                              # 3,0 s: opiera się na kosturze, zerka na dzwon
    t = f / 90.0
    q.prz("Piers", y=0.12 * fala(t))
    q.obr("Piers", rx=1.4 * fala(t, 1, 0.08))
    q.obr("Glowa", rx=2 * fala(t, 1, -0.12), ry=kr(f, (0, 0), (36, 0), (48, -11), (62, -11), (74, 0), (90, 0)))
    q.obr("Broda", rx=3 * fala(t, 1, -0.25))
    q.obr("RamieL", rx=1.5 * fala(t, 1, 0.1))
    _wbity(q)
    _wisi(q, dzw_rz=2.5 * fala(t, 1, 0.3), lat_rx=4 * fala(t, 1, -0.2), lat_rz=3 * fala(t, 2, 0.1))


def ruch(q, f):                                              # 1,5 s: ciężki krok z podparciem; kostur idzie z lewą nogą
    t = f / 45.0
    w = fala(t)                                              # > 0: lewa noga z przodu
    q.prz("Cialo", y=0.16 * fala(t, 2, 0.1))
    q.obr("Piers", rx=2 + 1.5 * fala(t, 2))
    q.obr("Glowa", rx=2 * fala(t, 2, -0.1), rz=-2 * w)
    q.obr("Broda", rx=4 * fala(t, 2, -0.3))
    for s, zn in RECE:
        q.obr("Noga" + s, rx=-15 * w * zn)
        q.obr("Stopa" + s, rx=15 * w * zn)                   # stopa płasko
        q.prz("Noga" + s, y=0.3 * max(0.0, fala(t, 1, 0.25 if zn > 0 else 0.75)))   # unosi nogę, gdy niesie ją w przód
    u = (t - 0.25) % 1.0                                     # 0…0,55: kostur wbity, ziemia ucieka w tył; potem przenosi go w przód
    if u <= 0.55:
        kz, ky = 1.0 - 2.0 * u / 0.55, 0.0
    else:
        v = (u - 0.55) / 0.45
        kz, ky = -1.0 + 2.0 * v * v * (3 - 2 * v), 0.9 * math.sin(math.pi * v)
    q.obr("RamieP", rx=-4 * kz - 5 * ky)
    q.obr("RamieL", rx=6 * w)
    _wbity(q, y=ky, z=kz)
    _wisi(q, dzw_rx=11 * fala(t, 2, -0.15), dzw_rz=4 * w, lat_rx=7 * fala(t, 2, -0.2))


def atak(q, f):                                              # 1,1 s: pchnięcie końcem kostura (klatka 15)
    q.prz("Cialo", z=kr(f, (0, 0), (9, -0.6), (15, 1.5, "we3"), (19, 1.6), (33, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (9, -6), (15, 12, "we3"), (19, 10), (33, 0)), ry=kr(f, (0, 0), (9, -9), (15, 13, "we3"), (19, 11), (33, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (9, -6), (15, 8, "we3"), (33, 0)), ry=kr(f, (0, 0), (9, 6), (15, -9), (33, 0)))
    q.obr("Broda", rx=drg(f, 15, 12, 7, 6))
    q.obr("RamieP", rx=kr(f, (0, 0), (9, 14, "wy"), (15, -30, "we3"), (19, -26), (33, 0)))
    q.obr("PrzedramieP", rx=kr(f, (0, 0), (9, 8), (15, -18, "we3"), (19, -16), (33, 0)))
    q.prz("RamieP", y=kr(f, (0, 0), (9, 0.7), (15, 0.5), (19, 0.5), (33, 0)))
    q.obr("RamieL", rx=kr(f, (0, 0), (9, -8), (15, 14, "we3"), (33, 0)))
    q.obr("NogaL", rx=kr(f, (0, 0), (9, 4), (15, -8, "we3"), (33, 0)))
    _wreku(q, kr(f, (0, 0), (9, 16, "wy"), (11, 18), (15, -60, "we3"), (19, -56), (26, -20), (33, 0)))
    _wisi(q, dzw_rx=drg(f, 15, 26, 8, 7), lat_rx=kr(f, (0, 0), (9, -8), (15, 16, "we3"), (33, 0)) + drg(f, 15, 10, 9, 6))


def sygnal(q, f):                                            # 1,2 s: unosi kostur, dzwon ma zacząć świecić (klatka 18)
    g = kr(f, (0, 0), (6, -0.1), (18, 1, "wy"), (27, 1), (36, 0))
    drz = math.sin(2 * math.pi * f / 3.0) * kr(f, (16, 0), (19, 1), (26, 1), (29, 0))
    q.prz("Cialo", y=0.15 * g)
    q.obr("Piers", rx=-5 * g)
    q.obr("Glowa", rx=-12 * g, ry=-16 * g)
    q.obr("Broda", rx=6 * g)
    q.obr("RamieP", rx=-26 * g + 0.6 * drz)
    q.obr("PrzedramieP", rx=-30 * g)
    q.obr("RamieL", rx=6 * g)
    _wreku(q, 0.0)
    _wisi(q, dzw_rz=12 * g * math.sin(2 * math.pi * f / 12.0) + 2 * drz, lat_rx=-6 * g)


def bicie_dzwonu(q, f):                                      # 1,9 s: wznosi kostur i wbija go w ziemię, dzwon bije (klatka 34)
    q.prz("Cialo", y=kr(f, (0, 0), (8, -0.15), (24, 0.3, "wy"), (29, 0.35), (34, -0.5, "we3"), (40, -0.35), (57, 0)),
          z=kr(f, (0, 0), (24, -0.4), (34, 0.5, "we3"), (57, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (8, 3), (24, -12, "wy"), (29, -14), (34, 18, "we3"), (40, 14), (57, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (24, -14, "wy"), (29, -16), (34, 10, "we3"), (57, 0)))
    q.obr("Broda", rx=drg(f, 34, 14, 7, 6))
    q.obr("RamieP", rx=kr(f, (0, 0), (8, 4), (24, -44, "wy"), (29, -48), (34, 2, "we3"), (57, 0)))
    q.obr("PrzedramieP", rx=kr(f, (0, 0), (24, -38, "wy"), (29, -42), (34, 2, "we3"), (57, 0)))
    q.obr("RamieL", rx=kr(f, (0, 0), (24, -22, "wy"), (29, -24), (34, 12, "we3"), (57, 0)), rz=kr(f, (0, 0), (24, 14), (34, 4), (57, 0)))
    for s, zn in RECE:                                       # kolana uginają się przy uderzeniu
        ug = kr(f, (0, 0), (29, 0), (34, 1, "we3"), (40, 0.7), (57, 0))
        q.obr("Noga" + s, rx=-8 * ug)
        q.obr("Stopa" + s, rx=8 * ug)
        q.prz("Noga" + s, y=0.4 * ug)
    _wbity(q, y=kr(f, (0, 0), (8, -0.05), (24, 3.3, "wy"), (29, 3.5), (34, -0.3, "we3"), (37, -0.2), (50, -0.2), (57, 0)),
           z=kr(f, (0, 0), (24, -0.4), (34, 0.5, "we3"), (57, 0)))
    _wisi(q, dzw_rx=kr(f, (0, 0), (24, -10), (29, -12), (33, 0)) + drg(f, 34, 14, 9, 9), dzw_rz=drg(f, 34, 40, 9, 10),
          lat_rx=kr(f, (0, 0), (24, 10), (34, -12, "we3"), (57, 0)) + drg(f, 34, 10, 9, 6))


def owca(q, f):                                              # 1,9 s: zerka na owcę-głaz, wskazuje kosturem — owca toczy się na gracza (klatka 36)
    q.prz("Cialo", z=kr(f, (0, 0), (20, -0.4), (30, -0.5), (36, 0.9, "we3"), (44, 0.9), (57, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (20, -6), (30, -8), (36, 11, "we3"), (44, 10), (57, 0)))
    q.obr("Glowa", ry=kr(f, (0, 0), (12, -34, "wy"), (24, -34), (34, 0, "we"), (57, 0)), rx=kr(f, (0, 0), (12, 6), (30, -8), (36, 6, "we3"), (57, 0)))
    q.obr("Broda", rx=drg(f, 36, 12, 7, 6))
    q.obr("RamieP", rx=kr(f, (0, 0), (20, -16, "wy"), (30, -20), (36, -10, "we3"), (44, -10), (57, 0)))
    q.obr("PrzedramieP", rx=kr(f, (0, 0), (20, -22, "wy"), (30, -26), (36, 14, "we3"), (44, 12), (57, 0)))
    q.obr("RamieL", rx=kr(f, (0, 0), (30, 8), (36, -10), (57, 0)))
    _wreku(q, kr(f, (0, 0), (20, -12, "wy"), (30, -15), (36, 38, "we3"), (39, 34), (44, 36), (57, 0)))
    _wisi(q, dzw_rx=drg(f, 36, 30, 9, 8), dzw_rz=kr(f, (0, 0), (20, 6), (36, 0), (57, 0)), lat_rx=kr(f, (0, 0), (30, 8), (36, -10, "we3"), (57, 0)) + drg(f, 36, 8, 9, 6))


def wiatr_ze_szczytu(q, f):                                  # 1,7 s: unosi latarnię, płomień wydłuża się w podmuch (klatka 31)
    drz = math.sin(2 * math.pi * f / 2.5) * kr(f, (30, 0), (32, 1), (39, 1), (43, 0))
    q.prz("Cialo", z=kr(f, (0, 0), (10, 0.2), (26, -0.5, "s"), (31, 0.6, "we3"), (40, 0.6), (51, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (10, 4), (22, -8), (27, -10), (31, 6, "we3"), (40, 6), (51, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (22, -8), (31, 6, "we3"), (51, 0)), ry=kr(f, (0, 0), (20, 14, "wy"), (40, 14), (51, 0)))
    q.obr("Broda", rx=kr(f, (0, 0), (31, 0), (33, -14), (40, -10), (51, 0)) + 3 * drz)
    q.obr("RamieL", rx=kr(f, (0, 0), (10, 12), (22, -58, "wy"), (27, -62), (31, -74, "we3"), (40, -72), (51, 0)) + 0.8 * drz)
    q.obr("PrzedramieL", rx=kr(f, (0, 0), (10, 6), (22, -18), (31, -26, "we3"), (40, -24), (51, 0)))
    _wbity(q)
    _wisi(q, dzw_rz=drg(f, 31, 8, 10, 8), lat_rx=kr(f, (0, 0), (10, 10), (22, 6), (27, 10), (31, -30, "we3"), (36, -18), (40, -22), (51, 0)) + 2 * drz)


def trafienie(q, f):                                         # 0,7 s: cofa się o pół kroku, wsparty na kosturze
    cof = kr(f, (0, 0), (4, -1.0, "wy"), (12, -0.75), (21, 0))
    q.prz("Cialo", z=cof, y=kr(f, (0, 0), (4, -0.15), (21, 0)))
    q.obr("Piers", rx=kr(f, (0, 0), (4, -9, "wy"), (10, 4), (21, 0)))
    q.obr("Glowa", rx=kr(f, (0, 0), (3, -14), (8, 10, "we"), (12, 8), (21, 0)), ry=kr(f, (0, 0), (3, 12), (8, -6), (21, 0)))
    q.obr("Broda", rx=kr(f, (0, 0), (4, 14), (9, -10), (21, 0)))
    q.prz("NogaL", z=-cof)                                   # lewa stopa zostaje, prawa robi krok w tył
    q.prz("NogaP", y=luk(f, 0, 6, 0.4))
    q.obr("RamieL", rx=kr(f, (0, 0), (4, -14, "wy"), (21, 0)))
    _wbity(q)
    _wisi(q, dzw_rx=drg(f, 3, 16, 8, 7), dzw_rz=drg(f, 3, 12, 7, 7), lat_rx=drg(f, 3, 18, 9, 7))


def unik(q, f):                                              # 0,6 s: nie odskakuje — odchyla się za kostur (silnik walki wymaga klipu uniku)
    g = kr(f, (0, 0), (6, 1, "wy"), (11, 1), (18, 0))
    q.prz("Cialo", z=-0.7 * g, y=-0.1 * g)
    q.obr("Piers", rx=-9 * g)
    q.obr("Glowa", rx=8 * g, ry=-10 * g)
    q.obr("Broda", rx=drg(f, 6, 8, 7, 5))
    q.obr("RamieL", rx=-16 * g)
    q.prz("NogaL", z=0.7 * g)
    q.prz("NogaP", z=0.7 * g)
    _wbity(q)
    _wisi(q, dzw_rz=drg(f, 4, 10, 8, 7), lat_rx=drg(f, 4, 12, 9, 6))


def upadek(q, f):                                            # 3,0 s: dzwon spada z haka, Pasterz osuwa się po kosturze w stos głazów; kostur zostaje wbity
    cof = kr(f, (0, 0), (10, -0.6, "wy"), (90, -0.6))
    os_ = kr(f, (0, 0), (30, 0), (42, 0.45, "we"), (48, 0.4), (60, 1.0, "we"), (64, 0.94), (68, 1.0), (90, 1.0))   # osuwanie na kolana
    zw = kr(f, (0, 0), (54, 0), (70, 1.0, "we"), (74, 0.93), (78, 1.0), (90, 1.0))                                # zwalenie piersi w przód
    q.prz("Cialo", z=cof, y=-2.4 * os_)
    q.obr("Piers", rx=kr(f, (0, 0), (10, -8, "wy"), (30, -3), (54, 4), (90, 4)) + 28 * zw)
    q.prz("Piers", y=-0.5 * zw)
    q.obr("Glowa", rx=kr(f, (0, 0), (8, -16, "wy"), (26, -10), (40, 8), (90, 8)) + 24 * zw)
    q.prz("Glowa", z=-0.7 * zw, y=-0.3 * zw)
    q.obr("Broda", rx=kr(f, (0, 0), (10, 12), (30, 0), (90, 0)) - 20 * zw)
    for s, zn in RECE:
        q.obr("Noga" + s, rx=-34 * os_)
        q.obr("Stopa" + s, rx=34 * os_)
        q.prz("Noga" + s, y=2.0 * os_, z=-cof)
    pusc = kr(f, (0, 0), (40, 0), (52, 1, "s"), (90, 1))     # pięść puszcza kostur
    q.obr("RamieP", rx=kr(f, (0, 0), (40, 0), (56, 30, "we"), (90, 30)) - 20 * zw)
    q.obr("PrzedramieP", rx=22 * pusc)
    q.obr("RamieL", rx=kr(f, (0, 0), (10, -10), (40, 6), (90, 6)) - 22 * zw)
    _wbity(q, wolny=pusc, kat_wolny=-5.0)
    # dzwon: sznur pęka, dzwon spada, odbija się i kładzie na boku obok kostura
    q.prz("Dzwon", y=kr(f, (0, 0), (12, 0), (25, -11.85, "we"), (28, -11.2, "wy"), (31, -11.85, "we"), (90, -11.85)),
          x=kr(f, (0, 0), (12, 0), (31, -1.3), (90, -1.3)), z=kr(f, (0, 0), (12, 0), (31, 1.6), (90, 1.6)))
    _wisi(q, dzw_rx=drg(f, 2, 14, 8, 6) * (1 if f < 12 else 0), dzw_rz=kr(f, (0, 0), (12, 0), (25, 30, "we"), (31, 80), (90, 80)))
    # latarnia: staje na ziemi, zanim ręka opadnie
    stoi = kr(f, (0, 0), (30, 0), (44, 1, "we"), (90, 1))
    a, w = _swiat(q, LANC_L)
    cel = (3.2, 5.3)
    teraz = _obr((J["Latarnia"][0] - J["DlonL"][0] + q.t.get("Latarnia", (0, 0, 0))[1], J["Latarnia"][1] - J["DlonL"][1]), a)
    teraz = (w[0] + teraz[0], w[1] + teraz[1])
    q.o.pop("Latarnia", None)
    _kotwica(q, "Latarnia", LANC_L, (teraz[0] + (cel[0] - teraz[0]) * stoi, teraz[1] + (cel[1] - teraz[1]) * stoi), 0.0)


def wiwat(q, f):                                             # 2,5 s: trzy razy uderza kosturem w ziemię, dzwon bije
    bicia = (16, 36, 56)
    wzn = sum(kr(f, (a - 11, 0), (a - 3, 1.0, "wy"), (a, 0, "we3")) if a - 11 < f <= a else 0.0 for a in bicia)
    trzyma = kr(f, (0, 0), (8, 1, "wy"), (62, 1), (75, 0))
    q.prz("Cialo", y=sum(drg(f, a, -0.14, 6, 3) for a in bicia) + 0.1 * wzn)
    q.obr("Piers", rx=-4 * trzyma - 3 * wzn + sum(drg(f, a, 3, 6, 3) for a in bicia))
    q.obr("Glowa", rx=-12 * trzyma + sum(drg(f, a, 4, 6, 3) for a in bicia))
    q.obr("Broda", rx=sum(drg(f, a, 9, 7, 5) for a in bicia))
    q.obr("RamieP", rx=-14 * wzn)
    q.obr("PrzedramieP", rx=-20 * wzn)
    q.obr("RamieL", rx=-46 * trzyma + sum(drg(f, a, 4, 6, 4) for a in bicia))   # latarnia w górze
    q.obr("PrzedramieL", rx=-16 * trzyma)
    _wbity(q, y=1.5 * wzn - sum(0.15 * math.exp(-(f - a) / 3.0) for a in bicia if f >= a) * kr(f, (62, 1), (75, 0)))
    _wisi(q, dzw_rz=sum(drg(f, a, 24, 8, 7) for a in bicia), dzw_rx=sum(drg(f, a, 8, 9, 7) for a in bicia), lat_rx=6 * math.sin(2 * math.pi * f / 15.0) * trzyma)


def dodaj(p):
    nagraj(p, "idle", 90, idle, True)
    nagraj(p, "ruch", 45, ruch, True)
    nagraj(p, "atak", 33, atak)
    nagraj(p, "sygnal", 36, sygnal)
    nagraj(p, "ogluszajace_uderzenie", 57, bicie_dzwonu)
    nagraj(p, "miazdzacy_cios", 57, owca)
    nagraj(p, "lodowy_pocisk", 51, wiatr_ze_szczytu)
    nagraj(p, "trafienie", 21, trafienie)
    nagraj(p, "unik", 18, unik)
    nagraj(p, "upadek", 90, upadek)
    nagraj(p, "wiwat", 75, wiwat)
