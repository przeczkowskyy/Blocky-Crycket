# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — szablony części (4.12.2026, po pilocie Smoczego Rycerza Burzy). Status: propozycja.

Wspólne bryły, z których moduły serii (zbroje_gladkie_unique.py, zbroje_gladkie_legendy.py) składają zbroje: skorupa
i sklepienie hełmu, kaptur, kapelusz, kirys / szata z rękawami i dołem, peleryna, naramiennik, rękawica, pas, but.
Każda funkcja zwraca listę części w języku zbroje_gladkie.py (świat kota w spoczynku: +X lewa strona kota, +Y góra,
+Z przód; studa). Tony to klucze palety zestawu — domyślnie: a / aj / ad / c (baza, połysk, cień, spód), z / zj / zd
(obszycie), n (świecenie).

Obwiednia ciała 7 ras (pula_wojownika_stroje.pudla): głowa — klocek x ±0,825, y 1,85–3,15, z ±0,70, z detalami
(pyszczek, futro) x ±0,87, z ±0,77, oczy do y 2,94; tułów górny x ±0,77, y 0,94–1,90, z ±0,60; pas bioder
y 0,67–0,88 (x ±0,75, z −0,67…+0,62); ramię x 0,55–1,17, y 1,41–1,87; przedramię x 0,63–1,12, y 1,05–1,45;
dłoń x 0,63–1,09, y 0,69–1,07; udo x −0,01–0,61, y 0,42–0,78, z ±0,32; goleń y 0,15–0,49; stopa z −0,21…+0,69.
"""
import math

from swiat.postacie import zbroje_gladkie as ZG

loft, stozek, kula, klejnot, obie, lustro = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie, ZG.lustro
superelipsa_z = ZG.superelipsa_z


# =========================================================================== ikony z arkusza i efekty
def ikona(arkusz, pole, zapas=6):
    """Pole ikony na arkuszu dociągnięte do rysunku (bez białego marginesu)."""
    import os
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(os.path.join(ZG.PACZKA, arkusz)).convert("L").crop(pole))
    m = im < 236
    ys, xs = np.where(m)
    if len(xs) == 0:
        return tuple(pole)
    return (max(pole[0], pole[0] + int(xs.min()) - zapas), max(pole[1], pole[1] + int(ys.min()) - zapas),
            min(pole[2], pole[0] + int(xs.max()) + zapas), min(pole[3], pole[1] + int(ys.max()) + zapas))


def efekty(id_, nazwa, zestaw, klasa, rzadkosc, kolor, kolor2, zaczepy, czesci, slowa):
    """Opis efektów przedmiotu (format swiat/efekty_broni/README.md; gra je klient efektów broni)."""
    return {"id": id_, "nazwa": nazwa, "set": zestaw, "klasa": klasa, "rzadkosc": rzadkosc, "kolor_efektu": kolor,
            "kolor_efektu2": kolor2, "efekty": slowa,
            "zaczepy": {n: {"pos": list(p)} for n, p in (zaczepy or {}).items()}, "czesci": czesci or {}}


# =========================================================================== hełm
GLOWA_OKRYWA = [("Head", (-0.87, 0.63, -0.77), (0.87, 0.87, 0.77)),              # wierzch głowy
                ("Head", (-0.87, -0.35, -0.77), (0.87, 0.87, 0.15))]             # tył i boki
GLOWA_WIERZCH = [("Head", (-0.87, 0.63, -0.77), (0.87, 0.66, 0.77))]              # kapelusz: sam wierzch klocka
TWARZ_PRZECHODZI = ["^Brew", "^Powieka", "^Blizna"]


def skorupa(S, ton="a", jasny="aj", spod="c", rant="z", policzki="z", n=2.8, a=1.16, b=0.855, cz=-0.135,
            y0=2.00, y1=3.22, plyty=3, segm=32):
    """Tył i boki głowy: bryła, której przód chowa się w głowie (twarz zostaje odsłonięta). `plyty` > 0 — kark
    z zachodzących płyt (każda rozchylona u dołu, jasny rant); 0 — gładka (kaptur, czepiec)."""
    ring, tony = [(y0, a + 0.015, b + 0.01), (y0 + 0.03, a + 0.03, b + 0.02)], []
    if plyty:
        ring.append((y0 + 0.10, a + 0.025, b + 0.017))
        dy = (3.0 - (y0 + 0.10)) / float(plyty)
        for i in range(plyty):
            y = y0 + 0.10 + dy * (i + 1)
            ring += [(y - 0.04, a, b), (y - 0.035, a + 0.03, b + 0.02), (y + 0.02, a + 0.025, b + 0.017)]
            tony.append({"y": [y - 0.035, y + 0.02], "ton": jasny})
        ring.append((y1, a + 0.005, b + 0.005))
        cz_ = loft(S, [(0, y, cz) for y, _a, _b in ring], [q[1] for q in ring], [q[2] for q in ring], ton, n=n,
                   segm=segm, kopula=0.06, bez_decymacji=True)
    else:
        ring += [(y0 + 0.12, a + 0.012, b + 0.008), (2.6, a + 0.015, b + 0.01), (y1, a + 0.005, b + 0.005)]
        cz_ = loft(S, [(0, y, cz) for y, _a, _b in ring], [q[1] for q in ring], [q[2] for q in ring], ton, n=n,
                   segm=segm, kopula=0.06, ile=12, bez_decymacji=True)
    tony.append({"ny": [-1.0, -0.5], "ton": spod})
    if rant:
        tony.append({"y": [y0 - 0.1, y0 + 0.1], "ton": rant})
    if policzki:
        tony += [{"kat": [198, 219], "ton": policzki}, {"kat": [321, 342], "ton": policzki}]
    cz_["tony"] = tony
    return [cz_]


def sklepienie(S, ton="a", jasny="aj", rant="z", n=2.8, okap=3.06, wys=3.72, a=1.17, b=1.05, cz=-0.02, segm=32,
               tony=None):
    """Wierzch głowy z okapem nad oczami kota (oczy do y 2,94) i łagodną kopułą."""
    f = [0.983, 1.004, 1.0, 0.932, 0.82, 0.65]
    t = [0.0, 0.21, 0.47, 0.70, 0.88, 1.0]
    tt = [{"ny": [0.55, 1.0], "ton": jasny}]
    if rant:
        tt.append({"y": [okap - 0.16, okap + 0.055], "kat": [205, 335], "ton": rant})
    return [loft(S, [(0, okap + (wys - okap) * x, cz) for x in t], [a * x for x in f], [b * x for x in f], ton, n=n,
                 segm=segm, konce=("plaski", "kopula"), kopula=0.45, ile=12, bez_decymacji=True,
                 tony=tt + (tony or []))]


def czolo(x, y_okap=3.06, a=1.17, b=1.05, cz=-0.02, n=2.8, wys=0.0):
    """Punkt na przedniej ścianie sklepienia (do ozdób na czole): (x, z, nx, nz)."""
    z, nx, nz = superelipsa_z(x, a, b, n)
    return x + nx * wys, cz + z + nz * wys


def kopula_pkt(kat, t, wys_n=0.0, a=1.17, b=1.05, cz=-0.02, okap=3.06, wys=3.72, n=2.8):
    """Punkt na sklepieniu: `kat` jak w lofcie (0° = +X, 90° = tył, 270° = przód), `t` 0–1 = wysokość od okapu
    do czubka; `wys_n` = odsunięcie na zewnątrz."""
    f = [0.983, 1.004, 1.0, 0.932, 0.82, 0.65]
    tt = [0.0, 0.21, 0.47, 0.70, 0.88, 1.0]
    t = min(1.0, max(0.0, t))
    i = max(j for j in range(len(tt)) if tt[j] <= t)
    if i >= len(tt) - 1:
        ff = f[-1]
    else:
        ff = f[i] + (f[i + 1] - f[i]) * (t - tt[i]) / (tt[i + 1] - tt[i])
    k = math.radians(kat)
    c, s_ = math.cos(k), -math.sin(k)
    x = (a * ff + wys_n) * math.copysign(abs(c) ** (2.0 / n), c)
    z = cz + (b * ff + wys_n) * math.copysign(abs(s_) ** (2.0 / n), s_)
    return (x, okap + (wys - okap) * t, z)


def czolo_pkt(x, y, wys=0.0, okap=3.06, szczyt=3.72, a=1.17, b=1.05, cz=-0.02, n=2.8):
    """Punkt (x, y, z) na przedniej ścianie sklepienia na wysokości y (runy, oczy maski, klejnoty na czole)."""
    f = [0.983, 1.004, 1.0, 0.932, 0.82, 0.65]
    tt = [0.0, 0.21, 0.47, 0.70, 0.88, 1.0]
    t = min(1.0, max(0.0, (y - okap) / (szczyt - okap)))
    i = max(j for j in range(len(tt)) if tt[j] <= t)
    ff = f[-1] if i >= len(tt) - 1 else f[i] + (f[i + 1] - f[i]) * (t - tt[i]) / (tt[i + 1] - tt[i])
    px, pz = czolo(x, a=a * ff, b=b * ff, cz=cz, n=n, wys=wys)
    return (px, y, pz)


def opaska(S, ton, y=3.2, x0=-0.92, x1=0.92, grub=0.03, pol=0.075, wys=0.035, tony=None):
    """Opaska / rant na czole: pas po przedniej ścianie sklepienia."""
    pts = []
    for i in range(9):
        x = x0 + (x1 - x0) * i / 8.0
        pts.append(czolo_pkt(x, y, wys))
    return loft(S, pts, grub, pol, ton, segm=6, szer=(0, 0, 1), kopula=0.5, ile=17, tony=tony or [])


def kaptur(S, ton="a", jasny="aj", spod="c", rant=None, szpic=0.6, kolnierz=True, wys=3.66):
    """Kaptur: gładka skorupa i sklepienie, boki kaptura przy policzkach (twarz w zagłębieniu), szpic opadający na
    kark, kołnierz na ramionach. Uszy kota wychodzą w osłonach (pole „uszy” przedmiotu)."""
    r = skorupa(S, ton, jasny, spod, rant=None, policzki=None, plyty=0)
    r += sklepienie(S, ton, jasny, rant=rant, wys=wys)
    r += obie(loft(S, [(0.95, 2.02, 0.46), (0.97, 2.5, 0.49), (0.97, 3.1, 0.6)], [0.1, 0.11, 0.12],
                   [0.2, 0.21, 0.27], ton, n=2.4, segm=12, kopula=0.4, ile=7,
                   tony=[{"kat": [248, 292], "ton": rant or jasny}]))
    if szpic:
        r.append(loft(S, [(0, 3.38, -0.55), (0, 3.42, -0.95), (0, 3.3, -1.25), (0, 3.3 - 0.33 * szpic, -1.42)],
                      [0.6, 0.42, 0.22, 0.04], [0.3, 0.26, 0.16, 0.04], ton, n=2.2, segm=16, szer=(1, 0, 0),
                      konce=("kopula", "szpic"), kopula=0.5, ile=9, tony=[{"ny": [0.5, 1.0], "ton": jasny}]))
    if kolnierz:
        r.append(loft(S, [(0, 1.86, -0.06), (0, 1.92, -0.06), (0, 1.99, -0.08)], [1.18, 1.22, 1.1],
                      [0.93, 0.96, 0.86], ton, n=2.6, segm=28, kopula=0.35, ile=6,
                      tony=[{"ny": [0.45, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": spod}]))
    return r


def kapelusz(S, ton="a", jasny="aj", spod="c", wstega="z", rondo=1.58, czubek=((0.0, 3.2, 0.0, 0.93),
             (0.0, 3.75, -0.08, 0.66), (0.08, 4.22, -0.26, 0.4), (0.26, 4.58, -0.56, 0.2), (0.5, 4.74, -0.9, 0.03)),
             przechyl=4.0):
    """Kapelusz czarodzieja: rondo dociśnięte do wierzchu głowy (spód nad oczami), stożek z załamanym czubkiem,
    wstęga u nasady. `czubek` = punkty (x, y, z, promień)."""
    r = [kula(S, (0, 3.20, -0.04), 1.0, ton, skala=(rondo, 0.115, rondo * 0.94), rot=(przechyl, 0, 0), segm=28, n=8,
              tony=[{"ny": [-1.0, -0.2], "ton": spod}, {"ny": [0.75, 1.0], "ton": jasny}])]
    r.append(loft(S, [(q[0], q[1], q[2]) for q in czubek], [q[3] for q in czubek], [q[3] * 0.94 for q in czubek],
                  ton, n=2.2, segm=22, konce=("plaski", "szpic"), ile=14,
                  tony=[{"kat": [300, 360], "ton": jasny}] + ([{"y": [3.2, 3.47], "ton": wstega}] if wstega else [])))
    # czepiec pod kapeluszem: okrywa wierzch głowy (klocek do y 3,15)
    r.append(loft(S, [(0, 3.07, -0.02), (0, 3.27, -0.02)], [1.04, 1.04], [0.94, 0.94], ton, n=4.5, segm=24,
                  konce=("plaski", "plaski"), tony=[{"ny": [-1.0, -0.5], "ton": spod}]))
    return r


# =========================================================================== tułów
class Kirys:
    """Bryła tułowia (kirys albo góra szaty) z punktami na powierzchni do ozdób."""
    Y = [0.90, 0.99, 1.20, 1.45, 1.70, 1.86]
    A = [0.88, 0.82, 0.84, 0.87, 0.86, 0.72]
    B = [0.75, 0.68, 0.70, 0.73, 0.71, 0.60]

    def __init__(self, S, ton="a", jasny="aj", rabek="z", kolnierz="z", n=3.6, tony=None, rabek_y=0.995,
                 kolnierz_y=1.835):
        self.S, self.n = S, n
        self.ton, self.jasny, self.rabek, self.kolnierz = ton, jasny, rabek, kolnierz
        self.tony, self.rabek_y, self.kolnierz_y = tony or [], rabek_y, kolnierz_y

    def przekroj(self, y):
        import numpy as np
        from scipy.interpolate import PchipInterpolator
        f = PchipInterpolator(self.Y, np.column_stack([self.A, self.B]))(y)
        return float(f[0]), float(f[1])

    def bryla(self):
        tt = [{"ny": [0.5, 1.0], "ton": self.jasny}] + list(self.tony)
        if self.rabek:
            tt.append({"y": [0.78, self.rabek_y], "ton": self.rabek})
        if self.kolnierz:
            tt.append({"y": [self.kolnierz_y, 2.1], "ton": self.kolnierz})
        return loft(self.S, [(0, y, 0) for y in self.Y], self.A, self.B, self.ton, n=self.n, segm=32, kopula=0.12,
                    ile=16, tony=tt)

    def punkt(self, x, y, wys=0.0, tyl=False):
        a, b = self.przekroj(y)
        z, nx, nz = superelipsa_z(x, a, b, self.n)
        zn = -1.0 if tyl else 1.0
        return (x + nx * wys, y, zn * (z + nz * wys))

    def zyla(self, siatka, sciezka, ton, s0=0.03, s1=None, tyl=False, grub=0.02, wys=0.004):
        """Wypukła linia po powierzchni (pęknięcie, runa, lamówka): ścieżka punktów (x, y)."""
        s1 = s0 if s1 is None else s1
        pts = [self.punkt(x, y, wys, tyl) for x, y in sciezka]
        n = len(pts)
        dx = abs(sciezka[-1][0] - sciezka[0][0])
        dy = abs(sciezka[-1][1] - sciezka[0][1])
        a = [s0 + (s1 - s0) * i / (n - 1.0) for i in range(n)]
        return loft(siatka, pts, a, grub, ton, segm=5, szer=(1, 0, 0) if dy >= dx else (0, 1, 0), kopula=0.6,
                    ile=max(5, n * 2), bez_decymacji=True)

    def guz(self, siatka, x, y, r, ton, tyl=False, plaski=0.45, skala=(1.0, 1.0), segm=10, n=5, wys=0.0, **kw):
        """Guz, nit, kamień albo tarczka na powierzchni (spłaszczona kula)."""
        p = self.punkt(x, y, wys, tyl)
        return kula(siatka, p, r, ton, skala=(skala[0], skala[1], plaski), segm=segm, n=n, **kw)


def naramiennik(SN, ton="a", jasny="aj", rant="z", spod="c", skala=1.0, plyty=False):
    """Zaokrąglony naramiennik na lewym ramieniu (prawy = ta sama siatka, para „y180”)."""
    pts = [(0.58, 1.72, 0), (0.84, 1.80, 0), (1.08, 1.815, 0), (1.30, 1.76, 0), (1.44, 1.68, 0)]
    a = [0.36, 0.47, 0.47, 0.40, 0.22]
    b = [0.21, 0.25, 0.265, 0.22, 0.13]
    if skala != 1.0:
        pts = [(0.58 + (x - 0.58) * skala, 1.72 + (y - 1.72) * skala, z) for x, y, z in pts]
        a = [0.36] + [v * skala for v in a[1:]]
        b = [0.21] + [v * skala for v in b[1:]]
    tt = [{"ny": [0.5, 1.0], "ton": jasny}]
    if rant:
        tt.append({"ny": [-0.8, -0.12], "ton": rant})
    tt.append({"ny": [-1.0, -0.8], "ton": spod})
    if plyty:
        tt += [{"t": [0.36, 0.42], "ton": jasny}, {"t": [0.66, 0.72], "ton": jasny}]
    return [loft(SN, pts, a, b, ton, n=2.6, segm=20, szer=(0, 0, 1), kopula=0.6, ile=9, tony=tt)]


NARAMIENNIK_OKRYWA = [("LeftUpperArm", (-0.31, 0.12, -0.31), (0.31, 0.24, 0.31))]
RAMIE_PRZECHODZI = ["^Futro ramie", "^Rekaw"]


def rekaw(SR, ton="a", jasny="aj", rant="z", spod="c", dol=0.42):
    """Szeroki rękaw szaty na lewym przedramieniu (prawy: para „x”): dzwon rozszerzony ku dłoni."""
    X = 0.875
    return [loft(SR, [(X, 1.47, 0), (X, 1.36, 0), (X, 1.2, 0), (X, 1.07, 0), (X, 1.02, 0)],
                 [0.3, 0.315, 0.36, dol, dol - 0.03], [0.3, 0.315, 0.36, dol, dol - 0.03], ton, n=2.4, segm=20,
                 kopula=0.25, ile=9,
                 tony=[{"ny": [0.5, 1.0], "ton": jasny}, {"ny": [-1.0, -0.4], "ton": spod}]
                 + ([{"y": [0.95, 1.105], "ton": rant}] if rant else []))]


def rekaw_gora(SR, ton="a", jasny="aj", spod="c"):
    """Górny rękaw szaty na lewym ramieniu (prawy: para „x”); ramię rasy chowa pole „zakrywa” przedmiotu."""
    X = 0.86
    return [loft(SR, [(X, 1.9, 0), (X, 1.8, 0), (X, 1.6, 0), (X, 1.4, 0)], [0.3, 0.345, 0.35, 0.335],
                 [0.3, 0.345, 0.35, 0.335], ton, n=2.8, segm=18, kopula=0.45, ile=8,
                 tony=[{"ny": [0.5, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": spod}])]


RAMIONA_ZAKRYWA = ["LeftUpperArm", "RightUpperArm"]


def dol_szaty(SD, ton="a", jasny="aj", rant="z", spod="c", dol=0.40, rozchyl=0.10, pas_przod=None):
    """Dół szaty na biodrach (tułów dolny): pod pasem, rozszerza się ku dołowi i kończy nad kolanami.
    `pas_przod` = ton pionowego pasa z przodu (lamówka)."""
    CZ = -0.028
    ys = [0.90, 0.80, 0.665, 0.56, dol + 0.03, dol]
    aa = [0.835, 0.835, 0.835, 0.835 + rozchyl * 0.55, 0.835 + rozchyl, 0.835 + rozchyl * 0.96]
    bb = [0.725, 0.725, 0.725, 0.725 + rozchyl * 0.55, 0.725 + rozchyl, 0.725 + rozchyl * 0.96]
    tt = [{"ny": [-1.0, -0.4], "ton": spod}]
    if pas_przod:
        tt.append({"kat": [259, 281], "ton": pas_przod})
    if rant:
        tt.append({"y": [dol - 0.1, dol + 0.07], "ton": rant})
    return [loft(SD, [(0, y, CZ) for y in ys], aa, bb, ton, n=6.0, segm=32, kopula=0.08, bez_decymacji=True,
                 tony=tt)]


def peleryna(SP, ton="a", jasny="aj", rant="z", dol=0.52, szer=(0.80, 0.9, 1.0), grub=0.07, tony=None):
    """Peleryna na plecach (tułów górny): płat od karku do bioder, odsunięty od ciała i rozszerzony u dołu."""
    ys = [1.84, 1.60, 1.2, 0.8, dol]
    zs = [-0.64, -0.71, -0.78, -0.86, -0.92]
    aa = [szer[0], (szer[0] + szer[1]) / 2, szer[1], (szer[1] + szer[2]) / 2, szer[2]]
    tt = [{"kat": [20, 160], "ton": jasny}] + (tony or [])
    if rant:
        tt.append({"y": [dol - 0.1, dol + 0.075], "ton": rant})
    return [loft(SP, [(0, y, z) for y, z in zip(ys, zs)], aa, grub, ton, n=2.6, segm=24, kopula=0.5, ile=12,
                 tony=tt)]


# =========================================================================== rękawica
RX = 0.86


def rekawica(S, ton="a", jasny="aj", cien="ad", mankiet="z", mankiet_cien="zd", rozchyl=0.345, pasy=True):
    """Rękawica na lewą dłoń (prawa: para „x”): łapka z mankietem."""
    tt = []
    if pasy:
        tt += [{"y": [0.60, 0.72], "ton": cien}, {"y": [0.79, 0.825], "ton": cien}]
    if mankiet:
        tt += [{"y": [0.95, 0.985], "ton": mankiet_cien}, {"y": [0.985, 1.3], "ton": mankiet}]
    return [loft(S, [(RX, 1.09, 0), (RX, 0.98, 0), (RX, 0.86, 0), (RX, 0.74, 0), (RX, 0.67, 0)],
                 [rozchyl, 0.29, 0.295, 0.29, 0.245], [rozchyl, 0.29, 0.305, 0.30, 0.245], ton, n=3.0, segm=20,
                 kopula=0.3, ile=11, tony=tt)]


def pazury(S, ton, jasny, ile=3, dl=1.0, klykcie=None):
    """Pazury (i kłykcie) na przedzie rękawicy."""
    r = []
    dxs = (-0.17, 0.0, 0.17) if ile == 3 else (-0.18, -0.06, 0.06, 0.18)
    for dx in dxs:
        if klykcie:
            r.append(kula(S, (RX + dx, 0.775, 0.275), 0.082 if ile == 3 else 0.066, klykcie,
                          skala=(1.0, 1.15, 0.8), segm=8, n=5))
        r.append(stozek(S, (RX + dx, 0.70, 0.21), (RX + dx, 0.70 - 0.17 * dl, 0.21 + 0.19 * dl),
                        0.068 if ile == 3 else 0.055, ton, srodek=(RX + dx, 0.70 - 0.07 * dl, 0.21 + 0.12 * dl),
                        tony=[{"t": [0.6, 1.0], "ton": jasny}]))
    return r


def na_dloni(dx, dy, wys=0.0):
    """Punkt na grzbiecie dłoni (przód rękawicy, z ≈ +0,3)."""
    return (RX + dx, 0.86 + dy, 0.305 + wys)


# =========================================================================== pas
class Pas:
    CZ, A, B, N = -0.028, 0.845, 0.735, 6.0

    def __init__(self, S, ton="a", brzeg="ad", y0=0.665, y1=0.875):
        self.S, self.ton, self.brzeg, self.y0, self.y1 = S, ton, brzeg, y0, y1
        self.ys = (y0 + y1) / 2.0

    def bryla(self, tony=None):
        tt = [{"y": [self.y0 - 0.06, self.y0 + 0.04], "ton": self.brzeg},
              {"y": [self.y1 - 0.04, self.y1 + 0.08], "ton": self.brzeg}] if self.brzeg else []
        return loft(self.S, [(0, self.y0, self.CZ), (0, self.ys, self.CZ), (0, self.y1, self.CZ)],
                    [self.A - 0.01, self.A, self.A - 0.01], [self.B - 0.01, self.B, self.B - 0.01], self.ton,
                    n=self.N, segm=32, kopula=0.05, ile=6, tony=tt + (tony or []))

    def punkt(self, x, tyl=False, wys=0.0, y=None):
        z, nx, nz = superelipsa_z(x, self.A, self.B, self.N)
        zn = -1.0 if tyl else 1.0
        return (x + nx * wys, self.ys if y is None else y, self.CZ + zn * (z + nz * wys))

    def przod(self, wys=0.0, y=None):
        return (0.0, self.ys if y is None else y, self.CZ + self.B + wys)

    def klamra(self, ton, cien, szer=0.07, x=0.34):
        r = []
        for xx in (x, -x):
            p = self.punkt(xx, wys=0.012)
            r.append(loft(self.S, [(p[0], self.y0 + 0.02, p[2]), (p[0], self.y1 - 0.02, p[2])], szer, 0.045, ton,
                          n=4.0, segm=8, kopula=0.3, tony=[{"ny": [-1.0, -0.3], "ton": cien}]))
        return r


PAS_OKRYWA = [("LowerTorso", (-0.75, -0.18, -0.67), (0.75, -0.03, 0.62))]
PAS_PRZECHODZI = ["^Ogon u nasady"]


# =========================================================================== buty
BX = 0.3


def cholewa(SG, ton="a", jasny="aj", spod="c", mankiet=None, plyty=0, szer=0.288, gora=0.505):
    """Cholewa buta na lewej goleni (prawa: para „x”). `plyty` > 0 — zachodzące płyty; `mankiet` = ton wywinięcia."""
    if plyty:
        gy, ga, tt = [gora, gora - 0.035, gora - 0.065], [szer - 0.005, szer - 0.007, szer], []
        dy = (gora - 0.065 - 0.175) / float(plyty)
        for i in range(plyty):
            y = gora - 0.065 - dy * i
            gy += [y - 0.025, y - 0.03, y - dy + 0.005]
            ga += [szer + 0.008, szer - 0.014, szer]
            tt.append({"y": [y - 0.028, y], "ton": jasny})
        gy[-1], ga[-1] = 0.175, szer + 0.002
        cz = loft(SG, [(BX, y, 0) for y in gy], ga, [v - 0.008 for v in ga], ton, n=3.4, segm=24, kopula=0.06,
                  bez_decymacji=True)
    else:
        gy = [gora, gora - 0.04, 0.38, 0.27, 0.175]
        ga = [szer + 0.004, szer, szer - 0.006, szer - 0.004, szer + 0.002]
        tt = []
        cz = loft(SG, [(BX, y, 0) for y in gy], ga, [v - 0.008 for v in ga], ton, n=3.4, segm=24, kopula=0.06,
                  ile=9, bez_decymacji=True)
    tt.append({"ny": [-1.0, -0.5], "ton": spod})
    if mankiet:
        tt.append({"y": [gora - 0.085, gora + 0.1], "ton": mankiet})
    cz["tony"] = tt
    return [cz]


def stopa(SS, ton="a", jasny="aj", spod="c", rodzaj="but", nosek=None, podeszwa=None):
    """Stopa buta na lewej stopie (prawa: para „x”): „but” — zaokrąglony nosek, „lapa” — trzy palce (pazury
    dodaje `pazury_stopy`), „szpic” — zawinięty czubek."""
    tt = [{"ny": [0.55, 1.0], "ton": jasny}, {"ny": [-1.0, -0.6], "ton": podeszwa or spod}]
    if rodzaj == "szpic":
        pts = [(BX, 0.10, -0.25), (BX, 0.112, -0.05), (BX, 0.105, 0.25), (BX, 0.095, 0.52), (BX, 0.11, 0.76),
               (BX, 0.20, 0.92), (BX, 0.31, 0.90)]
        a = [0.21, 0.285, 0.30, 0.285, 0.2, 0.11, 0.035]
        b = [0.10, 0.128, 0.128, 0.115, 0.09, 0.07, 0.03]
        r = [loft(SS, pts, a, b, ton, n=2.6, segm=20, konce=("kopula", "szpic"), kopula=0.5, ile=13,
                  tony=tt + ([{"t": [0.74, 1.0], "ton": nosek}] if nosek else []))]
    elif rodzaj == "lapa":
        r = [loft(SS, [(BX, 0.10, -0.25), (BX, 0.112, -0.05), (BX, 0.105, 0.25), (BX, 0.09, 0.50),
                       (BX, 0.075, 0.66)], [0.21, 0.285, 0.30, 0.30, 0.26], [0.10, 0.128, 0.128, 0.112, 0.09], ton,
                  n=2.8, segm=20, kopula=0.5, ile=9, tony=tt)]
        for dx in (-0.19, 0.0, 0.19):
            r.append(kula(SS, (BX + dx, 0.08, 0.70), 0.105, ton, skala=(1.0, 0.82, 1.15), segm=10, n=6,
                          tony=[{"ny": [0.4, 1.0], "ton": jasny}]))
    else:
        r = [loft(SS, [(BX, 0.10, -0.25), (BX, 0.115, -0.05), (BX, 0.115, 0.25), (BX, 0.12, 0.52),
                       (BX, 0.105, 0.72)], [0.21, 0.285, 0.30, 0.30, 0.25], [0.10, 0.13, 0.135, 0.145, 0.12], ton,
                  n=2.8, segm=20, kopula=0.7, ile=10,
                  tony=tt + ([{"t": [0.72, 1.0], "ton": nosek}] if nosek else []))]
    return r


def pazury_stopy(SS, ton, jasny):
    r = []
    for dx in (-0.19, 0.0, 0.19):
        r.append(stozek(SS, (BX + dx, 0.09, 0.76), (BX + dx, 0.012, 1.0), 0.064, ton, srodek=(BX + dx, 0.075, 0.91),
                        tony=[{"t": [0.6, 1.0], "ton": jasny}]))
    return r


BUTY_ZAKRYWA = ["LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot"]
DLONIE_ZAKRYWA = ["LeftHand", "RightHand"]


# =========================================================================== płaskie znaki (runy, sierpy, plamy)
def luk_plaski(siatka, srodek, r, kat0, kat1, szer, ton, grub=0.022, os="z", ostre=True, ile=11):
    """Łuk w płaszczyźnie prostopadłej do osi `os` („z” — na przodzie, „x” — na boku): od kąta kat0 do kat1 (stopnie,
    0° = w prawo / do przodu, 90° = w górę). `ostre` — końce zwężone (sierp księżyca)."""
    pts, a = [], []
    for i in range(ile):
        u = i / (ile - 1.0)
        k = math.radians(kat0 + (kat1 - kat0) * u)
        c, s = math.cos(k) * r, math.sin(k) * r
        pts.append((srodek[0] + c, srodek[1] + s, srodek[2]) if os == "z" else
                   (srodek[0], srodek[1] + s, srodek[2] + c))
        a.append(szer * (0.25 + 0.75 * math.sin(math.pi * u)) if ostre else szer)
    return loft(siatka, pts, [grub] * ile, a, ton, segm=6, szer=(0, 0, 1) if os == "z" else (1, 0, 0), kopula=0.6,
                bez_decymacji=True)


def kreski(siatka, punkt, sciezki, ton, szer=0.026, grub=0.02):
    """Znak z kresek (runa): `punkt(x, y)` → punkt powierzchni, `sciezki` = listy punktów (x, y)."""
    r = []
    for sc in sciezki:
        pts = [punkt(x, y) for x, y in sc]
        dx, dy = abs(sc[-1][0] - sc[0][0]), abs(sc[-1][1] - sc[0][1])
        r.append(loft(siatka, pts, szer, grub, ton, segm=5, szer=(1, 0, 0) if dy >= dx else (0, 1, 0), kopula=0.6,
                      ile=max(4, len(pts) * 2), bez_decymacji=True))
    return r


RUNY = {  # kreski w kwadracie ±1 (x, y)
    "R": [[(-0.5, -1), (-0.5, 1)], [(-0.5, 1), (0.5, 0.5), (-0.5, 0.0)], [(-0.5, 0.0), (0.5, -1)]],
    "F": [[(-0.4, -1), (-0.4, 1)], [(-0.4, 0.9), (0.6, 1.0)], [(-0.4, 0.2), (0.4, 0.3)]],
    "Z": [[(-0.6, 0.9), (0.6, 0.9), (-0.6, -0.9), (0.6, -0.9)]],
    "S": [[(0.5, 0.9), (-0.5, 0.3), (0.5, -0.3), (-0.5, -0.9)]],
    "T": [[(0, -1), (0, 1)], [(-0.6, 0.4), (0, 1), (0.6, 0.4)]],
    "V": [[(-0.6, 0.9), (0, -0.9), (0.6, 0.9)]],
    "X": [[(-0.6, -0.9), (0.6, 0.9)], [(-0.6, 0.9), (0.6, -0.9)]],
    "I": [[(0, -1), (0, 1)]],
    "K": [[(-0.4, -1), (-0.4, 1)], [(0.5, 0.9), (-0.4, 0.0), (0.5, -0.9)]],
    "L": [[(-0.4, 1), (-0.4, -0.9), (0.5, -0.9)]],
}


def runa(siatka, punkt, znak, x, y, s, ton, szer=0.026, grub=0.02):
    return kreski(siatka, punkt, [[(x + px * s * 0.6, y + py * s) for px, py in sc] for sc in RUNY[znak]], ton,
                  szer=szer, grub=grub)


def przedmiot(id_, rzecz, nazwa, nazwa_en, paleta, pole_ikony, siatki, czesci, **kw):
    d = {"id": id_, "rzecz": rzecz, "nazwa": nazwa, "nazwa_en": nazwa_en, "paleta": paleta, "ikona": pole_ikony,
         "siatki": siatki, "czesci": czesci}
    d.update(kw)
    return d


# =========================================================================== liść / pióro, obręcz, płaszcz (5.12.2026)
def lisc(S, p0, p1, w, ton, szer=(1, 0, 0), grub=0.028, tony=None, segm=8, nasada=0.45):
    """Płaski liść albo pióro od nasady p0 do szpica p1: najszerszy (połowa szerokości `w`) w 40% długości,
    `szer` = kierunek szerokości (płaszczyzna liścia), `grub` = połowa grubości. Zamiast stożka — nie wygląda
    jak kolec (uwaga do Dżungli, 5.12)."""
    m = tuple(p0[i] + (p1[i] - p0[i]) * 0.4 for i in range(3))
    return loft(S, [p0, m, p1], [w * nasada, w, w * 0.08], [grub * 0.8, grub, grub * 0.3], ton, n=2.0, segm=segm,
                szer=szer, konce=("kopula", "szpic"), kopula=0.5, ile=5, tony=tony or [])


def obrecz(S, ton, y0=3.0, y1=3.26, jasny=None, a=1.19, b=1.07, cz=-0.02, n=2.8, tony=None, segm=32):
    """Opaska dookoła głowy (pasek gogli, wieniec, korona bez dna): pierścień od y0 do y1, wierzch głowy odkryty."""
    tt = ([{"ny": [0.55, 1.0], "ton": jasny}] if jasny else []) + (tony or [])
    return loft(S, [(0, y0, cz), (0, (y0 + y1) / 2, cz), (0, y1, cz)], [a, a * 1.006, a], [b, b * 1.006, b], ton, n=n,
                segm=segm, konce=("plaski", "plaski"), ile=4, bez_decymacji=True, tony=tt)


class Plaszcz:
    """Peleryna z fałdami (Paweł 5.12: „ulepsz modele peleryn”). Zamiast jednego płata — `ile` pionowych fałd
    ułożonych łukiem wokół pleców, rozszerzonych ku dołowi, z falistym brzegiem (co druga fałda dłuższa o `fala`).
    Dwa człony: górny (siatka SP) i dolny (SD) — w grze kołyszą się osobno (dolny mocniej), w biegu odchylają się
    do tyłu. Wymiary pilnują ciała kota: boczne fałdy mijają ramiona (x do ok. 0,68) i pionową część ogona
    (x 0,70–0,96, z −0,83…−1,09), dół kończy się nad poziomą częścią ogona (y 0,11–0,37)."""

    def __init__(self, SP="Peleryna", SD="Peleryna_Dol", ton="a", jasny="aj", rant="z", dol=0.46, ile=7, kat=44.0,
                 gora=(0.74, 0.665), spod=(0.82, 0.94), y0=1.84, fala=0.07, zlam=0.5, szpic=False, tony=None,
                 naprzemian=None, grub=(0.06, 0.115)):
        self.SP, self.SD, self.ton, self.jasny, self.rant = SP, SD, ton, jasny, rant
        self.dol, self.ile, self.kat, self.gora, self.spod, self.y0 = dol, ile, kat, gora, spod, y0
        self.fala, self.zlam, self.szpic, self.tony, self.naprzemian, self.grub = fala, zlam, szpic, tony, naprzemian, grub

    def _kat(self, i):
        return math.radians(-self.kat + 2.0 * self.kat * i / (self.ile - 1))

    def _dol(self, i):
        return self.dol + (self.fala if i % 2 else 0.0)

    def _b(self, t):
        return self.grub[0] + (self.grub[1] - self.grub[0]) * t

    def _a(self, t):
        krok = 2.0 * math.radians(self.kat) / (self.ile - 1)
        u = t ** 1.4
        r = ((self.gora[0] + self.gora[1]) / 2) * (1 - u) + ((self.spod[0] + self.spod[1]) / 2) * u
        return 0.6 * krok * r

    def os(self, i, t):
        """Punkt osi fałdy `i` (0 = prawa strona kota … ile-1 = lewa) w `t` (0 = kark, 1 = dół)."""
        k = self._kat(i)
        u = t ** 1.4
        rx = self.gora[0] + (self.spod[0] - self.gora[0]) * u
        rz = self.gora[1] + (self.spod[1] - self.gora[1]) * u
        return (rx * math.sin(k), self.y0 + (self._dol(i) - self.y0) * t, -rz * math.cos(k))

    def punkt(self, i, t, wys=0.0):
        """Punkt na grzbiecie fałdy (do gwiazdek, cętek, znaków na plecach)."""
        k = self._kat(i)
        p = self.os(i, t)
        d = self._b(t) + wys
        return (p[0] + math.sin(k) * d, p[1], p[2] - math.cos(k) * d)

    def siatka(self, t):
        """Siatka członu, do którego należy punkt `t` (ozdoba ma się ruszać razem z nim)."""
        return self.SP if t < self.zlam else self.SD

    def zawias(self, dolny=False):
        if dolny:
            return (0.0, self.y0 + (self.dol - self.y0) * self.zlam, -(self.gora[1] + (self.spod[1] - self.gora[1]) * self.zlam ** 1.4))
        return (0.0, self.y0, -self.gora[1])

    def czesci(self):
        cz = []
        for i in range(self.ile):
            k = self._kat(i)
            szer = (math.cos(k), 0.0, math.sin(k))
            ton = self.ton if not self.naprzemian else self.naprzemian[i % len(self.naprzemian)]
            tt = [{"kat": [55, 125], "ton": self.jasny}] if self.jasny else []
            tt += list(self.tony or [])
            if self.rant:
                tt.append({"y": [self.dol - 0.2, self.dol + self.fala + 0.075], "ton": self.rant})
            for siatka, t0, t1, konce in ((self.SP, 0.0, self.zlam + 0.07, ("kopula", "kopula")),
                                          (self.SD, self.zlam, 1.0, ("kopula", "szpic" if self.szpic else "kopula"))):
                ts = [t0 + (t1 - t0) * j / 3.0 for j in range(4)]
                aa = [self._a(t) for t in ts]
                bb = [self._b(t) for t in ts]
                if konce[1] == "szpic":
                    aa[-1], bb[-1] = aa[-1] * 0.12, bb[-1] * 0.3
                cz.append(loft(siatka, [self.os(i, t) for t in ts], aa, bb, ton, n=2.0, segm=10, szer=szer, konce=konce,
                               kopula=0.5, ile=7, tony=tt))
        return cz

    def siatki(self, budzet=(1100, 1300), kosc="UpperTorso", stoi=(1.2, 2.0), bieg=(3.0, 5.0), odchyl=(6.0, 9.0),
               okres=3.4, bieg_okres=0.6):
        """Opis dwóch siatek z ruchem: kołysanie w spoczynku ±stoi°, w biegu ±bieg° i stałe odchylenie do tyłu."""
        return {self.SP: {"kosc": kosc, "budzet": budzet[0],
                          "ruch": ZG.ruch(self.zawias(), (1, 0, 0), kat=stoi[0], okres=okres, bieg_kat=bieg[0],
                                          bieg_okres=bieg_okres, odchyl=odchyl[0])},
                self.SD: {"kosc": kosc, "budzet": budzet[1],
                          "ruch": ZG.ruch(self.zawias(True), (1, 0, 0), kat=stoi[1], okres=okres, faza=-0.15,
                                          rodzic=self.SP, bieg_kat=bieg[1], bieg_okres=bieg_okres, odchyl=odchyl[1])}}


def zwoj_kaptura(S, ton, jasny=None, y=1.75, z=-0.72, pol=0.54, r=(0.15, 0.13)):
    """Zwój opuszczonego kaptura / kołnierz peleryny na karku, tuż pod głową (przykrywa nasadę fałd)."""
    tt = [{"ny": [0.45, 1.0], "ton": jasny}] if jasny else []
    return loft(S, [(-pol, y - 0.03, z + 0.07), (-pol * 0.5, y, z), (0, y + 0.01, z - 0.03), (pol * 0.5, y, z),
                    (pol, y - 0.03, z + 0.07)], [r[0] * 0.8, r[0], r[0], r[0], r[0] * 0.8],
                [r[1] * 0.8, r[1], r[1], r[1], r[1] * 0.8], ton, n=2.2, segm=10, szer=(0, 0, 1), kopula=0.6, ile=9, tony=tt)
