# -*- coding: utf-8 -*-
"""Miniatury krain na makiecie Teleportu w stylu „kreskówka low poly” (D-171, Karol podpisał 28.11.2026).

Las, Bagno, Dżungla, Pustynia (od 18.12.2026) i Góry (od 23.12.2026): proste bryły (ostrosłupy ze świerków z czterech CornerWedgePart jak w podglądzie Pawła
tools/studio/las_lowpoly_podglad.luau), czyste kolory, nasze tekstury Lp (las, miasto) i LpB (bagno, dżungla) półprzezroczyste na
kolorze części oraz ciemny kontur z geometrii — nie Highlight (silnik rysuje naraz najwyżej 31, a gra ma już ponad 30).

Kontur („odwrócona bryła”): za każdą ważną bryłą stoi jej ciemna kopia (tusz 2E2022) powiększona o t i przesunięta o ok.
2,4 t od kamery makiety. Ściany zwrócone do kamery chowają się za kolorową bryłą, a na krawędziach sylwetki zostaje ciemny
pasek o grubości ok. t. Płaskie plamy (stawy, polana) dostają zamiast tego ciemny krążek tuż pod spodem.

Układ każdej funkcji jak w makieta.py: lokalny układ płytki (x wzdłuż pasa, y w górę, z ku kamerze), płytka 30 × 24,
droga to pas |z| < 2 przez całą płytkę. Kłódka zamkniętych krain wisi nad środkiem przodu płytki (x ≈ 0, z ≈ 6, y ≈ 9).
Tekstury: „tex” w części = lista (kod, ściana, studów na kafelek, przezroczystość); kod to początek nazwy w rejestrze
assets/processed/LowPolyTextures/obrazy.json (zbuduj.py zamienia go na numer obrazu i sprawdza, że jest wgrany).
Na walcu (oś x części) płaska podstawa to ściana „Right”. W tex „Front” = ściana zwrócona do kamery (w Roblox „Back”).
"""
import math
import random

from geom import Rama, JEDN, orient

INK = "2E2022"
GR_KONTUR = 0.10       # 1.12.2026 (D-206, Paweł 30.11: „ok. 0,10 — widać, że ciemna, ale bardzo cieniutka”; było 0,16)
MIN_KONTUR = 0.45      # części cieńsze niż to (liście, źdźbła) nie dostają konturu — mają własny w teksturze


class Pedzel:
    """Dodaje części do zbioru z automatycznym konturem."""

    def __init__(self, z, g, b, nach, jasnosc=1.0):
        self.z, self.g, self.b = z, g, b
        self.jas = jasnosc       # mnożnik jasności kolorów (zamknięte krainy są potem ściemniane do 0,48 — rozjaśniamy z góry)
        a = math.radians(nach)
        self.v = (0.0, math.sin(a), math.cos(a))      # kierunek ku kamerze makiety

    # ---------------------------------------------------------------- kontur
    def _kontur(self, cz, infl=(2.0, 2.0, 2.0), shift=2.4, dy=0.0, t=GR_KONTUR):
        cf = list(cz["cf"])
        for i in range(3):
            cf[i] = round(cf[i] - shift * t * self.v[i], 4)
        cf[1] = round(cf[1] + dy, 4)
        h = dict(cz)
        h.pop("tex", None)
        h.update({"n": cz["n"] + " — kontur", "r": [round(cz["r"][i] + infl[i] * t, 3) for i in range(3)], "cf": cf,
                  "c": INK, "m": "SmoothPlastic", "t": 0.0, "rola": "tusz", "cien": False})
        self.z.czesci.append(h)
        return h

    def _wyk(self, cz, kontur, tex, **kk):
        if tex:
            # w tym pliku „Front” to ściana zwrócona do kamery makiety (+z lokalnego), czyli w Roblox „Back”
            zam = {"Front": "Back", "Back": "Front"}
            cz["tex"] = [[x[0], zam.get(x[1], x[1])] + list(x[2:]) for x in tex]
        if kontur and (min(cz["r"]) >= MIN_KONTUR or kk):
            self._kontur(cz, **kk)
        return cz

    def _k(self, c):
        if self.jas == 1.0 or not isinstance(c, str):
            return c
        return "%02X%02X%02X" % tuple(min(255, int(int(c[k:k + 2], 16) * self.jas)) for k in (0, 2, 4))

    # ---------------------------------------------------------------- bryły
    def blok(self, n, r, poz, c, obr=(0, 0, 0), baza=None, kontur=True, tex=None, cien=True, **kw):
        cz = self.z.blok(n, r, poz, self._k(c), self.g, obr, baza=baza or self.b, cien=cien, **kw)
        return self._wyk(cz, kontur, tex)

    def klin(self, n, r, poz, c, obr=(0, 0, 0), baza=None, kontur=True, tex=None, cien=True, **kw):
        cz = self.z.blok(n, r, poz, self._k(c), self.g, obr, baza=baza or self.b, cien=cien, k="WedgePart", **kw)
        return self._wyk(cz, kontur, tex)

    def walec(self, n, wys, sred, poz, c, obr=(0, 0, 0), baza=None, kontur=True, tex=None, cien=True, **kw):
        """Walec pionowy (po obrocie `obr` także leżący)."""
        cz = self.z.walec(n, wys, sred, poz, self._k(c), self.g, obr, baza=baza or self.b, cien=cien, **kw)
        return self._wyk(cz, kontur, tex)

    def plaski(self, n, sred, grub, poz, c, baza=None, tex=None, **kw):
        """Płaski krążek na gruncie (staw, polana) z ciemnym krążkiem tuż pod spodem."""
        cz = self.z.walec(n, grub, sred, poz, self._k(c), self.g, baza=baza or self.b, cien=False, **kw)
        return self._wyk(cz, True, tex, infl=(0.0, 2.0, 2.0), shift=0.0, dy=-0.07)

    def plaska_plama(self, n, r, poz, c, obr=(0, 0, 0), baza=None, tex=None, **kw):
        cz = self.z.blok(n, r, poz, self._k(c), self.g, obr, baza=baza or self.b, cien=False, **kw)
        return self._wyk(cz, True, tex, infl=(2.0, 0.0, 2.0), shift=0.0, dy=-0.07)

    def kula(self, n, d, poz, c, baza=None, kontur=True, **kw):
        cz = self.z.kula(n, d, poz, self._k(c), self.g, baza=baza or self.b, **kw)
        return self._wyk(cz, kontur, None)

    def piramida(self, n, bok, wys, poz, c, ry=0.0, baza=None, kontur=True, tex=None):
        """Ostrosłup z czterech CornerWedgePart (jak ostroslup() w podglądzie lasu Pawła); podstawa na poz."""
        baza = baza or self.b
        for i in range(4):
            podst = baza.razy(poz, orient(0, ry + 90 * i, 0))
            rama = podst.razy((-bok / 4, wys / 2, bok / 4), JEDN)
            cz = self.z.dodaj(n, (bok / 2, wys, bok / 2), rama, self._k(c), self.g, k="CornerWedgePart")
            self._wyk(cz, kontur, tex)

    def dach(self, n, szer, gl, y_okapu, kat, c, poz=(0, 0, 0), ry=0.0, baza=None, tex=None, kontur=True):
        """Dach dwuspadowy z dwóch płyt, kalenica wzdłuż x lokalnego; gl = głębokość budynku z okapem."""
        baza = (baza or self.b).razy(poz, orient(0, ry, 0))
        a = math.radians(kat)
        pol = gl / 2
        dl = pol / math.cos(a)
        wys = pol * math.tan(a)
        for zn in (1, -1):
            self.blok(n, (szer, 0.5, dl), (0, y_okapu + wys / 2, zn * pol / 2), c, (zn * kat, 0, 0), baza=baza,
                      tex=tex, kontur=kontur, m="Concrete")
        return wys


def _ramka(b, x, zz, ry=0.0, y=0.0):
    return b.razy((x, y, zz), orient(0, ry, 0))


def _tx(kod, ofiary=("Front", "Back", "Left", "Right"), studs=4.0, przezr=0.35):
    return [(kod, s, studs, przezr) for s in ofiary]


# ---------------------------------------------------------------------------------------------------- las
def _swierk(p, x, zz, sk=1.0, ry=0.0, odc=0):
    c1, c2 = (("2D8A5E", "3FA56F"), ("267D55", "37996A"))[odc % 2]
    p.blok("Pień", (0.9 * sk, 2.0 * sk, 0.9 * sk), (x, 1.0 * sk, zz), "7A4E34", kontur=False,
           tex=_tx("Lp09", ("Front", "Right"), 3))
    p.piramida("Igliwie", 5.4 * sk, 4.4 * sk, (x, 1.5 * sk, zz), c1, ry)
    p.piramida("Igliwie", 3.7 * sk, 4.0 * sk, (x, 4.0 * sk, zz), c2, ry + 45)


def _klocowe_drzewo(p, x, zz, sk=1.0, ry=0.0, ton=("A6D24E", "8FBD40", "BADB5E")):
    p.blok("Pień", (1.1 * sk, 3.2 * sk, 1.1 * sk), (x, 1.6 * sk, zz), "8B5A3C", kontur=False,
           tex=_tx("Lp09", ("Front", "Right"), 3))
    for i, (w, h, y, r) in enumerate(((4.4, 2.2, 3.0, 0), (3.5, 2.0, 5.0, 28), (2.3, 1.8, 6.8, 55))):
        p.blok("Korona", (w * sk, h * sk, w * sk), (x, y * sk + h * sk / 2 - 0.3, zz), ton[i % 3],
               (0, ry + r, 0), tex=[("Lp10", "Top", 4.5 * sk, 0.55)])


def _brama_lesna(p, x, zz=0.0):
    """Brama Leśna: kamienne filary z lampami, drewniana belka i zielony daszek, skrzydła otwarte ku lasowi."""
    kam, kam2 = "A79FB8", "8E889C"
    for s in (-1, 1):
        p.blok("Filar bramy", (2.4, 9.0, 2.4), (x, 4.5, zz + s * 3.7), kam, tex=_tx("Lp14", ("Front", "Left", "Right"), 4, 0.4))
        p.blok("Głowica filaru", (3.0, 0.7, 3.0), (x, 9.35, zz + s * 3.7), kam2)
        p.walec("Lampa bramy", 0.9, 1.3, (x, 10.15, zz + s * 3.7), "FFD068", m="Neon", rola="neon", kontur=False)
    p.blok("Belka bramy", (2.6, 1.0, 9.8), (x, 6.9, zz), "6B4630", tex=[("Lp02", "Top", 3, 0.4)])
    p.blok("Daszek bramy", (3.8, 0.6, 11.4), (x, 8.2, zz), "4F8F4A", tex=[("Lp04", "Top", 4, 0.3)], m="Concrete")
    for s in (-1, 1):
        p.blok("Skrzydło bramy", (2.6, 5.4, 0.45), (x + 1.5, 2.9, zz + s * 2.4), "D08A3A", (0, -s * 24, 0),
               tex=[("Lp02", "Front", 3, 0.3), ("Lp02", "Back", 3, 0.3)])


def _chata(p, x, zz, ry):
    f = _ramka(p.b, x, zz, ry)
    p.blok("Cokół chaty", (5.6, 0.8, 4.6), (0, 0.4, 0), "8E889C", baza=f, tex=[("Lp06", "Top", 3, 0.5)])
    p.blok("Ściana chaty", (5.0, 3.2, 4.0), (0, 2.4, 0), "F1DFB4", baza=f, tex=_tx("Lp15", studs=4, przezr=0.45))
    p.blok("Drzwi chaty", (1.2, 2.2, 0.2), (-0.8, 1.9, 2.05), "8B5A2E", baza=f, tex=[("Lp02", "Front", 2, 0.4)])
    p.blok("Okno chaty", (1.1, 1.1, 0.2), (1.4, 2.7, 2.05), "FFD068", baza=f, m="Neon", rola="neon", kontur=False)
    wys = p.dach("Dach chaty", 6.0, 5.2, 4.0, 40, "C8503A", baza=f, tex=[("Lp01", "Top", 4, 0.3)])
    p.blok("Komin chaty", (0.9, 2.2, 0.9), (1.6, 5.0 + wys * 0.4, -0.9), "BE6852", baza=f)


def akcent_las(z, g, b, nach):
    p = Pedzel(z, g, b, nach)
    _brama_lesna(p, -12.4)
    _chata(p, -7.2, -6.6, 6)
    # polana z ogniskiem i kłodami
    p.plaski("Polana", 8.0, 0.3, (4.2, 0.15, -6.4), "A4D860")
    p.plaski("Krąg ogniska", 3.2, 0.4, (4.2, 0.2, -6.4), "A79FB8")
    p.blok("Ognisko", (1.2, 1.5, 1.2), (4.2, 1.0, -6.4), "FF6A1A", (0, 45, 0), m="Neon", rola="neon", kontur=False)
    p.blok("Ognisko — żar", (0.8, 1.1, 0.8), (4.2, 1.5, -6.4), "FFD068", (0, 20, 0), m="Neon", rola="neon", kontur=False)
    for dx, dz, ry in ((-2.9, 0.2, 90), (2.4, -1.8, 35), (2.0, 2.2, -40)):
        p.walec("Kłoda", 2.8, 0.9, (4.2 + dx, 0.5, -6.4 + dz), "C58A52", (0, ry, 90))
    # świerki: tylny rząd i narożniki
    for i, (x, zz, sk) in enumerate(((-11.8, -8.8, 0.85), (-3.6, -8.8, 1.0), (0.6, -9.2, 1.0), (8.2, -8.9, 1.0),
                                     (11.8, -8.4, 0.85), (-12.2, 9.2, 0.55), (12.4, 9.4, 0.5))):
        _swierk(p, x, zz, sk, ry=17 * i, odc=i)
    _klocowe_drzewo(p, -12.6, -3.6, 0.75, 10)
    _klocowe_drzewo(p, 12.6, -4.8, 0.8, 30)
    _klocowe_drzewo(p, -3.2, 8.8, 0.7, 50)
    # staw z mostkiem
    p.plaski("Brzeg stawu", 9.2, 0.3, (8.4, 0.15, 6.4), "F0DFA8")
    p.plaski("Staw", 7.2, 0.34, (8.4, 0.17, 6.4), "4FB6E8")
    p.plaski("Staw — blask", 4.2, 0.36, (8.0, 0.18, 6.7), "7ED3F5")
    p.blok("Mostek", (5.8, 0.35, 1.9), (8.4, 0.75, 6.4), "A8744A", tex=[("Lp02", "Top", 2.5, 0.3)])
    for sx in (-2.7, 2.7):
        for sz in (-0.75, 0.75):
            p.blok("Pal mostka", (0.4, 1.3, 0.4), (8.4 + sx, 0.5, 6.4 + sz), "5C3A22", kontur=False)
    for dx, dz, d in ((-1.6, -1.5, 1.4), (1.8, 1.7, 1.2), (-2.2, 1.5, 1.0)):
        p.walec("Liść lilii", 0.12, d, (8.4 + dx, 0.38, 6.4 + dz), "5FA83E", kontur=False)
    p.kula("Kwiat lilii", 0.6, (6.3, 0.6, 7.9), "F08ABC", kontur=False)
    for x, zz in ((12.4, 2.9), (5.0, 3.0), (11.6, 10.6)):
        p.blok("Trzcina", (0.3, 3.2, 0.3), (x, 1.6, zz), "9AB04A", kontur=False)
        p.blok("Pałka", (0.5, 0.9, 0.5), (x, 3.3, zz), "6B4630", kontur=False)
    # muchomory
    for x, zz, d in ((-6.4, 7.0, 2.8), (-4.6, 8.3, 2.0)):
        p.walec("Trzon muchomora", 1.5, 0.9, (x, 0.75, zz), "FFF6E0", kontur=False)
        p.walec("Kapelusz muchomora", 0.9, d, (x, 1.9, zz), "E5392B")
        for dx, dz in ((-0.5, 0.3), (0.5, -0.2), (0.1, 0.6)):
            p.blok("Kropka", (0.4 * d / 2.8, 0.2, 0.4 * d / 2.8), (x + dx * d / 2.8, 2.38, zz + dz * d / 2.8),
                   "FFF6E0", kontur=False, cien=False)
    # głazy (prawy był na drodze, w miejscu figurki Strażnika — 1.12.2026 przesunięty za drogę, pod koronę drzewa)
    for x, zz, r, ry in ((-9.0, 4.4, (3.0, 2.4, 2.6), 20), (1.8, 9.4, (2.2, 1.6, 2.0), -15), (13.4, -3.0, (2.0, 1.8, 2.2), 35)):
        p.blok("Głaz", r, (x, r[1] / 2 - 0.2, zz), "A79FB8", (0, ry, 0),
               tex=[("Lp14", "Top", 3.5, 0.35), ("Lp14", "Front", 3.5, 0.35)])
    # lampy i kwiatki
    for x, zz in ((-5.2, -2.7), (6.2, 2.9)):
        p.blok("Słup lampy", (0.35, 3.4, 0.35), (x, 1.7, zz), "3E2A22", kontur=False)
        p.blok("Lampa", (1.0, 1.0, 1.0), (x, 3.7, zz), "FFD068", m="Neon", rola="neon", kontur=False)
    for x, zz, c in ((-0.8, 10.0, "F08ABC"), (1.6, 10.8, "FAC846"), (-9.0, 9.4, "D66EC8"), (5.0, -2.9, "F6F0EC"),
                     (-2.0, -3.4, "FAC846")):
        p.blok("Kwiatek", (0.55, 0.55, 0.55), (x, 0.3, zz), c, (0, 30, 0), kontur=False, cien=False)


# ---------------------------------------------------------------------------------------------------- bagno
def _kepa(p, x, zz, sk=1.0, ry=0.0):
    f = _ramka(p.b, x, zz, ry)
    p.blok("Kępa", (2.8 * sk, 1.0 * sk, 2.5 * sk), (0, 0.5 * sk, 0), "6E9440", baza=f,
           tex=[("LpB07", "Top", 3, 0.6), ("Lp04", "Front", 3, 0.4)])
    p.blok("Kępa — czub", (2.0 * sk, 0.8 * sk, 1.8 * sk), (0.1, 1.3 * sk, 0.1), "8FB84E", (0, 30, 0), baza=f,
           tex=[("Lp04", "Top", 2.5, 0.35)])
    for dx, dz, h, rz in ((-0.7, 0.3, 1.5, -12), (0.4, -0.5, 1.9, 10), (0.9, 0.5, 1.3, 18)):
        p.blok("Źdźbło", (0.28, h * sk, 0.28), (dx * sk, 1.7 * sk + h * sk / 2 - 0.2, dz * sk), "B8CC6A", (0, 0, rz),
               baza=f, kontur=False, cien=False)


def _martwe_drzewo(p, x, zz, wys=8.0, ry=0.0, rz=-6):
    f = _ramka(p.b, x, zz, ry)
    p.blok("Martwy pień", (1.5, wys, 1.5), (0, wys / 2, 0), "9A8666", (0, 0, rz), baza=f,
           tex=_tx("LpB08", studs=4.5, przezr=0.3))
    s = math.sin(math.radians(rz)) * wys
    for dx, dy, l, a in ((1.4, 0.74, 3.6, -58), (-1.2, 0.86, 3.0, 48)):
        p.blok("Konar", (0.55, l, 0.55), (dx - s * (1 - dy) * 0.9, wys * dy + l * 0.35, 0.2), "8A7658", (0, 0, a), baza=f)
    p.blok("Mech zwisający", (0.4, 2.4, 0.9), (-0.9 + s * 0.3, wys * 0.68, 0.7), "7FA044", baza=f, kontur=False, cien=False)


def _staw_bagienny(p, x, zz, d, dx2=0.0, dz2=0.0, d2=0.0):
    p.plaski("Brzeg bajora", d + 1.5, 0.3, (x, 0.15, zz), "7A6644")
    p.plaski("Bajoro", d, 0.34, (x, 0.17, zz), "4FB09C", tex=[("LpB02", "Right", 4.5, 0.2)])
    if d2:
        p.plaski("Bajoro — zatoczka", d2, 0.34, (x + dx2, 0.17, zz + dz2), "4FB09C", tex=[("LpB02", "Right", 4.5, 0.2)])
    for k, (a, r) in enumerate(((0.9, 0.3), (-1.4, 0.35), (2.1, 0.28))):
        px, pz = x + math.cos(a * 2) * d * 0.26, zz + math.sin(a * 2.6) * d * 0.26
        p.walec("Liść grzybienia", 0.12, 1.3 + 0.3 * k, (px, 0.38, pz), "6FBE48", kontur=False)
        if k == 0:
            p.kula("Kwiat grzybienia", 0.55, (px, 0.65, pz), "F08ABC", kontur=False)


def _chata_na_palach(p, x, zz, ry=0.0):
    f = _ramka(p.b, x, zz, ry)
    for sx in (-1.8, 1.8):
        for sz in (-1.4, 1.4):
            p.blok("Pal chaty", (0.5, 2.8, 0.5), (sx, 1.2, sz), "6B5A3E", baza=f, kontur=False)
    p.blok("Podłoga chaty", (4.6, 0.4, 3.8), (0, 2.7, 0), "A8965E", baza=f, tex=[("LpB03", "Top", 3.5, 0.2)])
    p.blok("Ściana chaty", (4.0, 2.4, 3.2), (0, 4.1, 0), "B8A66C", baza=f, tex=_tx("LpB03", studs=3.5, przezr=0.25))
    p.blok("Drzwi chaty", (1.0, 1.7, 0.2), (-0.9, 3.65, 1.65), "4E3A28", baza=f, kontur=False)
    p.blok("Okno chaty", (0.9, 0.9, 0.2), (1.1, 4.4, 1.65), "FFD068", baza=f, m="Neon", rola="neon", kontur=False)
    p.dach("Dach chaty", 5.2, 4.4, 5.2, 42, "D2A850", baza=f, tex=[("Lp11", "Top", 3.5, 0.1)])


def akcent_bagno(z, g, b, nach):
    p = Pedzel(z, g, b, nach, jasnosc=1.3)
    # pomost główny nad drogą i odnoga do chaty; 1.12.2026: dłuższy (28 st), żeby Start i figurka Strażnika (x ±12,3) też
    # stały na deskach — figurki stawia klient na gruncie liczonym przez zbuduj.py (wierzch pomostu 0,75)
    p.blok("Pomost", (28.0, 0.4, 3.6), (0, 0.55, 0), "A8965E", tex=[("LpB03", "Top", 3.5, 0.1)])
    for x in (-13.4, -10.0, -3.4, 3.4, 10.0, 13.4):
        for s in (-1, 1):
            p.blok("Pal pomostu", (0.45, 1.2, 0.45), (x, 0.4, s * 1.85), "6B5A3E", kontur=False)
    p.blok("Odnoga pomostu", (2.4, 0.4, 5.0), (-9.8, 0.55, 4.8), "A8965E", tex=[("LpB03", "Top", 3.5, 0.1)])
    _chata_na_palach(p, -10.2, 7.6, 5)
    # bajora
    _staw_bagienny(p, -8.2, -6.6, 8.0, 3.4, 1.4, 4.6)
    _staw_bagienny(p, 9.4, 6.6, 7.0, -2.4, -1.4, 4.0)
    _staw_bagienny(p, 3.8, -8.2, 5.0)
    # kępy (dwie skrajne stały na drodze przy Starcie i figurce Strażnika — 1.12.2026 zsunięte z drogi)
    for x, zz, sk, ry in ((-2.6, -5.2, 1.0, 20), (3.4, 4.6, 0.9, -10), (-3.8, 6.8, 1.0, 40), (12.4, -4.0, 1.1, 15),
                          (-13.4, -3.6, 0.8, 0), (13.4, 4.4, 0.8, 30), (8.4, -4.6, 0.9, -25)):
        _kepa(p, x, zz, sk, ry)
    # martwe drzewa
    _martwe_drzewo(p, -12.8, -9.2, 8.5, 0, -7)
    _martwe_drzewo(p, 12.2, -9.2, 7.0, 40, 6)
    _martwe_drzewo(p, 11.6, 8.2, 6.0, -30, -5)
    # trzciny
    for x, zz in ((-4.8, -9.8), (0.4, -10.4), (5.6, 9.6), (-12.9, 3.0), (13.4, -6.5)):
        for dx, dz, h in ((0, 0, 3.8), (0.7, 0.4, 3.2), (-0.6, 0.5, 3.5)):
            p.blok("Trzcina", (0.3, h, 0.3), (x + dx, h / 2, zz + dz), "B8CC6A", kontur=False)
            p.blok("Pałka", (0.5, 0.95, 0.5), (x + dx, h + 0.2, zz + dz), "8B5A2E", kontur=False)
    # świecące grzyby i kłoda
    for x, zz, d in ((0.4, 9.6, 1.6), (-4.4, 3.4, 1.2), (6.2, -6.0, 1.4)):
        p.walec("Trzon grzyba", 1.1, 0.6, (x, 0.55, zz), "D8F4FF", kontur=False)
        p.walec("Kapelusz grzyba", 0.6, d * 1.8, (x, 1.3, zz), "2FF0E0", m="Neon", rola="neon", kontur=False)
    p.walec("Pływająca kłoda", 4.4, 1.0, (-12.0, 0.45, 3.4), "8A7658", (0, 20, 90), tex=[("LpB08", "Front", 3, 0.4)])


# ---------------------------------------------------------------------------------------------------- dżungla
def _monstera(p, x, zz, ry=0.0, sk=1.0):
    """Monstera: trzy wielkie liście z teksturą LpB09 rozchodzą się wachlarzem z jednej łodygi."""
    f = _ramka(p.b, x, zz, ry)
    p.blok("Łodyga", (0.4, 2.2 * sk, 0.4), (0, 1.1 * sk, 0), "4FA040", baza=f, kontur=False)
    for i, (c, kat) in enumerate((("3FB052", 0), ("2FA044", 120), ("46BC5A", 240))):
        pod = f.razy((0, 2.2 * sk, 0), orient(0, kat, 0))
        p.blok("Liść monstery", (4.6 * sk, 0.24, 3.8 * sk), (2.2 * sk, 0.15 * i, 0), c, (0, 0, 12), baza=pod,
               tex=[("LpB09", "Top", 4.6 * sk, 0.0)], m="Concrete")


def _palma(p, x, zz, kier=1, sk=1.0):
    f = _ramka(p.b, x, zz)
    y = 0.0
    przes = 0.0
    for i in range(3):
        pochyl = kier * (5 + 6 * i)
        p.blok("Pień palmy", (1.2 * sk, 3.4 * sk, 1.2 * sk), (przes, y + 1.7 * sk, 0), "9B7A4A", (0, 0, -pochyl), baza=f,
               tex=_tx("LpB15", ("Front", "Back"), 4, 0.25))
        przes += math.sin(math.radians(pochyl)) * 3.2 * sk
        y += 3.2 * sk
    sz = f.razy((przes, y + 0.2, 0))
    for j in range(6):
        p.blok("Liść palmy", (6.2 * sk, 0.32, 1.9 * sk), (2.8 * sk, -0.6, 0), "3FC060" if j % 2 else "2EA848",
               (0, 0, 0), baza=sz.razy((0, 0, 0), orient(0, j * 60 + 18, -34)), tex=[("Lp10", "Top", 3.2, 0.08)])
    p.kula("Kokos", 0.9, (przes, y - 0.3, 0.5), "8B5A3C", baza=f, kontur=False)


def _krzew(p, x, zz, sk=1.0, ry=0.0):
    p.blok("Krzew", (3.4 * sk, 1.8 * sk, 3.0 * sk), (x, 0.8 * sk, zz), "27A048", (0, ry, 0), tex=[("Lp10", "Top", 3.4, 0.45)])
    p.blok("Krzew — czub", (2.2 * sk, 1.4 * sk, 2.0 * sk), (x + 0.2, 2.0 * sk, zz), "3BBE5A", (0, ry + 35, 0),
           tex=[("Lp10", "Top", 3, 0.45)])


def _swiatynia(p, x, zz):
    f = _ramka(p.b, x, zz, 0)
    kam = "C4BA94"
    for i, (sx, sy, szz, y) in enumerate(((10.4, 1.6, 7.8, 0.8), (8.0, 1.6, 6.0, 2.4), (5.8, 1.6, 4.4, 4.0), (3.8, 1.5, 3.2, 5.55))):
        p.blok("Stopień świątyni", (sx, sy, szz), (0, y, 0), kam, baza=f,
               tex=[("LpB11", s, 4.5, 0.1) for s in ("Front", "Left", "Right")] + [("Lp04", "Top", 4, 0.3)])
    p.blok("Sanktuarium", (2.6, 2.3, 2.4), (0, 7.45, 0), "B4AA88", baza=f, tex=[("LpB11", s, 2.6, 0.1) for s in ("Front", "Left", "Right")])
    p.blok("Wejście do sanktuarium", (1.0, 1.5, 0.2), (0, 7.1, 1.25), "2E2022", baza=f, kontur=False)
    p.blok("Dach sanktuarium", (3.4, 0.6, 3.2), (0, 8.9, 0), "6FA85A", baza=f, tex=[("Lp04", "Top", 3.4, 0.2)])
    # 1.12.2026: kolumny i przewrócona kolumna stały na drodze (x 1,1 i 13,1), w miejscu figurek Coconut Brute i Vine
    # Serpent — teraz kolumny po bokach świątyni, za drogą, a przewrócona kolumna przed drogą
    for dx, dz, h in ((-6.6, -1.4, 5.0), (6.4, 0.4, 3.2)):
        p.walec("Kolumna", h, 1.5, (x + dx, h / 2, zz + dz), "C4BA94", tex=None)
    p.walec("Przewrócona kolumna", 3.4, 1.4, (x - 2.0, 0.7, zz + 12.6), "C4BA94", (0, 25, 90))


def akcent_dzungla(z, g, b, nach):
    p = Pedzel(z, g, b, nach, jasnosc=1.25)
    _swiatynia(p, 7.0, -7.6)
    # totem z twarzą i połamany mur
    p.blok("Totem", (1.9, 3.6, 1.3), (-3.2, 1.8, -6.0), "C4BA94", (0, 12, 0), tex=[("LpB11", "Front", 1.9, 0.0)])
    p.blok("Mur", (4.0, 1.8, 0.9), (-5.6, 0.8, -3.6), "C4BA94", (0, -8, 0), tex=_tx("LpB11", ("Front", "Back"), 4.0, 0.1))
    # wielkie drzewo z lianami
    f = _ramka(b, -11.4, -7.2)
    p.blok("Pień drzewa", (2.0, 8.5, 2.0), (0, 4.25, 0), "9B7A4A", baza=f, tex=_tx("LpB15", studs=5, przezr=0.1))
    for i, (w, h, y) in enumerate(((6.0, 2.0, 8.4), (4.6, 1.8, 10.1), (3.2, 1.6, 11.6))):
        p.blok("Korona", (w, h, w), (0, y, 0), ("2FA34A", "3DB85A", "58C86A")[i], (0, 28 * i, 0), baza=f,
               tex=[("LpB09", "Top", 5, 0.15)])
    for dx, dz, w in ((-1.6, 3.4, 2.4), (1.8, 3.5, 2.2)):
        p.blok("Zasłona lian", (w, 4.2, 0.15), (dx, 6.4, dz), "6FC060", baza=f, kontur=False,
               tex=_tx("LpB12", ("Front", "Back"), 2.6, 0.0))
    # monstery
    # 1.12: pierwsza monstera odsunięta od punktu z1 (Curltail) — liść wchodził w figurkę (próba F03)
    for x, zz, ry, sk in ((-11.8, 6.0, 70, 0.9), (-4.4, 7.8, 0, 0.9), (3.8, 7.8, 25, 0.9), (10.4, 4.8, 140, 0.9),
                          (-0.5, -4.8, 10, 0.8)):
        _monstera(p, x, zz, ry, sk)
    _palma(p, -9.0, 8.0, 1, 0.8)
    _palma(p, 9.0, 9.2, -1, 0.85)
    # bambusy
    for dx, dz, h in ((0, 0, 8.4), (1.0, 0.5, 7.2), (-0.9, 0.6, 7.8), (0.4, -0.9, 6.6), (1.6, -0.4, 8.0)):
        p.walec("Bambus", h, 0.65, (-6.2 + dx, h / 2, -10.2 + dz), "9FD860")
    # krzewy, głazy, kwiaty
    for x, zz, sk, ry in ((-5.4, 4.0, 0.95, 10), (11.0, 7.0, 0.8, 40), (13.0, -10.2, 0.8, 30)):
        _krzew(p, x, zz, sk, ry)
    for x, zz, r, ry in ((0.4, 10.2, (2.2, 1.6, 2.0), 25), (13.5, 3.6, (1.8, 1.4, 1.8), -20)):   # drugi zsunięty z drogi 1.12
        p.blok("Omszały głaz", r, (x, r[1] / 2 - 0.15, zz), "A8B8A0", (0, ry, 0),
               tex=[("LpB16", "Top", 2.5, 0.3), ("LpB16", "Front", 2.5, 0.3)])
    for x, zz, c in ((-3.4, 2.9, "E5392B"), (1.4, -3.0, "F08A24"), (7.4, 3.0, "D93A8C"), (-9.4, 2.8, "FAC846"), (6.0, 10.0, "E5392B")):
        p.blok("Kwiat", (0.8, 0.5, 0.8), (x, 0.4, zz), c, (0, 25, 0), kontur=False, cien=False)
        p.blok("Środek kwiatu", (0.35, 0.35, 0.35), (x, 0.75, zz), "FAC846", kontur=False, cien=False)


# ---------------------------------------------------------------------------------------------------- pustynia
# Karol 18.12.2026 (zadanie: braki Pustyni, D-302): miniatura Pustyni w tym samym stylu co Las, Bagno i Dżungla — bez tekstur
# (paczka LowPolyTextures nie ma tekstur pustyni), kolory i ciemny kontur z geometrii. Wszystko poza drogą (|z| ≥ 4), żeby nie
# wchodzić w figurki punktów krainy (sr1, sw1, ts1, t1, strażnik) — kontrola w zbuduj.py --sucho.
def _kaktus(p, x, zz, wys, sk=1.0, ry=0.0):
    f = _ramka(p.b, x, zz, ry)
    zielen = "3E9A4A"
    p.walec("Kaktus", wys, 1.5 * sk, (0, wys / 2, 0), zielen, baza=f)
    p.kula("Kaktus — czub", 1.5 * sk, (0, wys, 0), zielen, baza=f)
    for sgn, yy in ((1, 0.45), (-1, 0.62)):
        y0 = wys * yy
        p.blok("Ramię kaktusa", (1.5 * sk, 0.8 * sk, 0.8 * sk), (sgn * 1.1 * sk, y0, 0), zielen, baza=f)
        p.blok("Ramię kaktusa — pion", (0.8 * sk, 1.9 * sk, 0.8 * sk), (sgn * 1.75 * sk, y0 + 1.0 * sk, 0), zielen, baza=f)
    p.kula("Kwiat kaktusa", 0.6, (0.3, wys + 0.55, 0), "F08ABC", baza=f, kontur=False)


def _palma_pustynna(p, x, zz, kier=1, sk=1.0):
    f = _ramka(p.b, x, zz)
    y, przes = 0.0, 0.0
    for i in range(3):
        pochyl = kier * (4 + 5 * i)
        p.blok("Pień palmy", (1.0 * sk, 3.2 * sk, 1.0 * sk), (przes, y + 1.6 * sk, 0), "B98A55", (0, 0, -pochyl), baza=f)
        przes += math.sin(math.radians(pochyl)) * 3.0 * sk
        y += 3.0 * sk
    sz = f.razy((przes, y + 0.2, 0))
    for j in range(6):
        p.blok("Liść palmy", (5.4 * sk, 0.3, 1.7 * sk), (2.4 * sk, -0.5, 0), "3FC060" if j % 2 else "2EA848", (0, 0, 0),
               baza=sz.razy((0, 0, 0), orient(0, j * 60 + 18, -34)))
    p.kula("Daktyle", 0.8, (przes, y - 0.2, 0.5), "8B5A3C", baza=f, kontur=False)


def _sfinks(p, x, zz):
    f = _ramka(p.b, x, zz, 0)
    kam = "E0A848"
    p.blok("Sfinks — korpus", (3.0, 2.0, 5.0), (0, 1.0, 0), kam, baza=f)
    for sx in (-0.95, 0.95):
        p.blok("Sfinks — łapa", (0.95, 0.8, 2.4), (sx, 0.4, 3.4), kam, baza=f)
    p.blok("Sfinks — głowa", (2.0, 2.1, 2.0), (0, 3.0, 1.6), kam, baza=f)
    p.blok("Sfinks — nemes", (3.0, 2.5, 0.9), (0, 2.9, 0.7), "4FB6E8", baza=f)
    p.blok("Sfinks — pasek", (2.1, 0.35, 0.2), (0, 3.9, 2.62), "F2C14E", baza=f, kontur=False)
    for sx in (-0.45, 0.45):
        p.blok("Sfinks — oko", (0.32, 0.32, 0.12), (sx, 3.3, 2.64), "2E2022", baza=f, kontur=False, cien=False)


def _klepsydra(p, x, zz):
    f = _ramka(p.b, x, zz, 0)
    zl = "F2C14E"
    p.blok("Klepsydra — podstawa", (4.0, 0.6, 4.0), (0, 0.3, 0), "C98B3C", baza=f)
    p.blok("Klepsydra — wieko", (4.0, 0.6, 4.0), (0, 8.3, 0), "C98B3C", baza=f)
    for sx in (-1.6, 1.6):
        for sz in (-1.6, 1.6):
            p.walec("Klepsydra — słupek", 7.7, 0.45, (sx, 4.45, sz), zl, baza=f, kontur=False)
    p.piramida("Klepsydra — piasek", 3.4, 3.4, (x, 0.6, zz), "E8B860")
    p.piramida("Klepsydra — szkło", 3.4, 3.4, (0, 0, 0), "FFF0C8", baza=p.b.razy((x, 8.0, zz), orient(180, 0, 0)))
    p.kula("Klepsydra — strumyk", 0.6, (0, 4.1, 0), "E8B860", baza=f, kontur=False)


def akcent_pustynia(z, g, b, nach):
    p = Pedzel(z, g, b, nach)
    # piramida na cokole (ostrosłup z czterech CornerWedgePart) ze złotą czapą
    p.blok("Cokół piramidy", (9.8, 0.8, 9.8), (-6.2, 0.4, -7.8), "C98B3C", (0, 10, 0))
    p.piramida("Piramida", 9.0, 8.4, (-6.2, 0.8, -7.8), "E9B95A", ry=10)
    p.piramida("Piramida — złota czapa", 2.0, 1.9, (-6.2, 0.8 + 8.4 - 1.9, -7.8), "F2C14E", ry=10)
    p.blok("Piramida — wejście", (1.3, 1.7, 0.3), (-6.2 + 0.9, 1.65, -7.8 + 4.55), "2E2022", (0, 10, 0), kontur=False)
    _sfinks(p, 4.2, -8.0)
    _klepsydra(p, 11.8, -8.0)
    # kaktusy
    for x, zz, wys, sk, ry in ((8.0, -5.4, 5.2, 1.0, 20), (12.4, 6.6, 4.6, 0.95, -15), (-12.2, 6.2, 4.2, 0.9, 35),
                               (-12.6, -2.9, 3.0, 0.75, 10)):
        _kaktus(p, x, zz, wys, sk, ry)
    # oaza: staw w pierścieniu trawy, dwie palmy i trzcina
    p.plaski("Brzeg oazy", 9.2, 0.3, (-4.4, 0.15, 7.2), "9ED05A")
    p.plaski("Oaza", 7.2, 0.34, (-4.4, 0.17, 7.2), "4FB6E8")
    p.plaski("Oaza — blask", 4.2, 0.36, (-4.9, 0.18, 7.5), "7ED3F5")
    _palma_pustynna(p, -8.4, 6.0, 1, 1.0)
    _palma_pustynna(p, -0.6, 5.6, -1, 0.7)
    for x, zz in ((-7.6, 9.6), (-1.4, 9.0), (-2.2, 4.6)):
        p.blok("Trzcina", (0.3, 2.6, 0.3), (x, 1.3, zz), "9AB04A", kontur=False)
        p.blok("Pałka", (0.5, 0.8, 0.5), (x, 2.7, zz), "6B4630", kontur=False)
    # wydmy (spłaszczone kule), głazy piaskowca, kolumny ruin, skarabeusz z kulą
    for x, zz, d in ((5.2, 7.6, 8.0), (13.2, -11.6, 5.6), (-12.0, 9.0, 5.0)):
        p.kula("Wydma", d, (x, -d * 0.28, zz), "F7D98A")
    for x, zz, r, ry in ((0.4, -5.4, (2.0, 1.4, 1.8), 25), (13.2, 3.9, (1.8, 1.3, 1.8), -20), (-10.4, -4.6, (2.2, 1.6, 2.0), 40)):
        p.blok("Głaz piaskowca", r, (x, r[1] / 2 - 0.15, zz), "D9A64E", (0, ry, 0))
    p.walec("Kolumna ruin", 3.4, 1.3, (-1.8, 1.7, -5.0), "EAD3A0")
    p.blok("Kolumna ruin — głowica", (1.9, 0.5, 1.9), (-1.8, 3.65, -5.0), "EAD3A0", (0, 20, 0))
    p.walec("Przewrócona kolumna", 2.8, 1.2, (1.5, 0.6, -4.3), "EAD3A0", (0, 25, 90))
    p.kula("Kula skarabeusza", 1.5, (9.8, 0.75, 4.9), "7A4B2A")
    p.blok("Skarabeusz", (1.1, 0.55, 0.8), (8.7, 0.35, 4.9), "2E4A7A", (0, 15, 0))
    p.blok("Kość", (3.0, 0.5, 0.5), (3.6, 0.3, 4.6), "FFF6E0", (0, 30, 0), kontur=False)
    p.kula("Kość — główka", 0.9, (4.9, 0.4, 3.95), "FFF6E0", kontur=False)
    p.kula("Kość — główka", 0.9, (2.3, 0.4, 5.25), "FFF6E0", kontur=False)


# ---------------------------------------------------------------------------------------------------- gory
# 23.12.2026 (Góry w grze): miniatura w tym samym stylu co Pustynia — bez tekstur, kolory z mapy Whipcream Peaks (fioletowy
# granit, bita śmietana na szczytach, zielona hala, lodowy błękit). Wszystko poza drogą (|z| ≥ 4), z dala od figurek.
def _szczyt_gor(p, x, zz, szer, wys, ry=0, smiet=0.42):
    p.piramida("Szczyt", szer, wys, (x, 0, zz), "7468C8", ry=ry)
    w = szer * smiet
    y = wys * (1 - smiet) + 0.35
    p.piramida("Szczyt — śmietana", w * 1.12, wys * smiet + 0.2, (x, y, zz), "F7F9FF", ry=ry)


def _swierk_gor(p, x, zz, sk=1.0):
    p.walec("Pień świerka", 1.2 * sk, 0.7 * sk, (x, 0.6 * sk, zz), "8A5A3C", kontur=False)
    for i, (w, h, y) in enumerate(((3.2, 2.4, 0.9), (2.5, 2.1, 2.3), (1.7, 1.9, 3.6))):
        p.piramida("Świerk", w * sk, h * sk, (x, y * sk, zz), "2F9E6B" if i % 2 else "38B27A", ry=20 * i)
    p.piramida("Świerk — śnieg", 0.9 * sk, 0.9 * sk, (x, 4.75 * sk, zz), "F7F9FF", ry=10)


def _dzwonnica(p, x, zz):
    f = _ramka(p.b, x, zz, 0)
    for sx in (-2.0, 2.0):
        p.blok("Dzwonnica — słup", (0.8, 6.4, 0.8), (sx, 3.2, 0), "8A5A3C", baza=f)
    p.blok("Dzwonnica — belka", (5.6, 0.8, 1.0), (0, 6.6, 0), "8A5A3C", baza=f)
    p.blok("Dzwonnica — śnieg", (5.8, 0.4, 1.3), (0, 7.2, 0), "F7F9FF", baza=f, kontur=False)
    p.walec("Dzwon", 1.6, 2.2, (0, 4.7, 0), "E9B44C", baza=f)
    p.kula("Dzwon — czub", 2.0, (0, 5.4, 0), "E9B44C", baza=f)
    p.walec("Dzwon — obrzeże", 0.5, 2.8, (0, 3.9, 0), "C98B3C", baza=f)
    p.kula("Dzwon — serce", 0.8, (0, 3.5, 0), "7A4B2A", baza=f, kontur=False)


def akcent_gory(z, g, b, nach):
    p = Pedzel(z, g, b, nach)
    _szczyt_gor(p, -6.6, -8.0, 9.6, 10.6, 10)
    _szczyt_gor(p, -12.4, -9.6, 5.0, 6.2, -14)
    _szczyt_gor(p, 2.6, -9.2, 7.0, 7.4, 28)
    _dzwonnica(p, 11.0, -7.4)
    for x, zz, sk in ((-12.2, 6.4, 1.0), (-9.6, 9.4, 0.8), (12.6, 7.6, 1.0), (9.8, 9.8, 0.75), (6.8, -5.6, 0.7), (-1.6, -5.6, 0.6)):
        _swierk_gor(p, x, zz, sk)
    # zamarznięty stawek z mostkiem kry, zaspy i granitowe głazy ze śniegiem
    p.plaski("Brzeg stawku", 8.4, 0.3, (-3.0, 0.15, 7.6), "F7F9FF")
    p.plaski("Lodowy stawek", 6.6, 0.34, (-3.0, 0.17, 7.6), "8FD8FF")
    p.plaski("Lodowy stawek — blask", 3.4, 0.36, (-3.6, 0.18, 7.9), "C9EEFF")
    for x, zz, d in ((3.6, 8.6, 5.6), (13.0, 11.0, 4.4), (-13.0, 11.0, 4.4)):
        p.kula("Zaspa", d, (x, -d * 0.24, zz), "F1F5FF")
    for x, zz, r, ry in ((4.0, 5.2, (2.0, 1.5, 1.8), 25), (-6.8, 5.4, (1.6, 1.2, 1.5), -20), (13.0, 4.4, (1.8, 1.3, 1.6), 35)):
        p.blok("Głaz granitu", r, (x, r[1] / 2 - 0.1, zz), "8B86B5", (0, ry, 0))
        p.blok("Głaz granitu — śnieg", (r[0] * 0.8, 0.35, r[2] * 0.8), (x, r[1] + 0.02, zz), "F7F9FF", (0, ry, 0), kontur=False)
    for x, zz, c in ((-9.0, 5.0, "F2C46B"), (8.4, 5.0, "F08ABC"), (0.8, 5.0, "7EC8FF"), (6.4, 11.0, "F2C46B")):
        p.kula("Dzwonek górski", 0.8, (x, 0.45, zz), c, kontur=False)


NAKLADKI = {"las": akcent_las, "bagno": akcent_bagno, "dzungla": akcent_dzungla, "pustynia": akcent_pustynia, "gory": akcent_gory}

# tekstury płytek (grunt, droga, boki podłoża): kod, ściana, studów, przezroczystość
TEKSTURY_PLYTEK = {
    "las": {"wierzch": [("Lp08", "Top", 10, 0.45)], "droga": [("Lp07", "Top", 6, 0.35)],
            "podloze": [("Lp07", s, 8, 0.3) for s in ("Front", "Back", "Left", "Right")]},
    "bagno": {"wierzch": [("LpB01", "Top", 10, 0.55)], "droga": [("LpB03", "Top", 4, 0.1)],
              "podloze": [("LpB07", s, 8, 0.3) for s in ("Front", "Back", "Left", "Right")]},
    "dzungla": {"wierzch": [("Lp04", "Top", 8, 0.45)], "droga": [("LpB13", "Top", 6, 0.25)],
                "podloze": [("LpB13", s, 8, 0.3) for s in ("Front", "Back", "Left", "Right")]},
}


def tekstury_plytki(kraina, wierzch, droga, podloze):
    t = TEKSTURY_PLYTEK.get(kraina)
    if not t:
        return
    wierzch["tex"] = [list(x) for x in t["wierzch"]]
    droga["tex"] = [list(x) for x in t["droga"]]
    podloze["tex"] = [list(x) for x in t["podloze"]]
