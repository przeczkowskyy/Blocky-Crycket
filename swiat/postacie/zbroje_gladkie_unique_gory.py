# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — trzy nowe sety Unique (D-319, Karol 21.12.2026; opis zlecenia: swiat/postacie/ZLECENIE_GORY.md).

  unique_kapitan   Kapitan Kocia Bródka / Captain Whiskerbeard (Wojownik)
  unique_kosmokot  Kosmokot / Cosmo Ranger (Zwiadowca)
  unique_szef      Szef Kuchni Magii / Master Chef Mage (Mag)

Ikony: assets/refs/przedmioty_gory/sety/<id>.jpg (pola 900 × 900: hełm, klata, rękawice, pas, buty, broń, tarcza). Bronie
tych setów: bronie_gladkie_unique_gory.py. Zasady kota: swiat/postacie/EKWIPUNEK.md. Efekty: słowa klienta efektów broni
(swiat/efekty_broni/README.md); kolory efektów jak w broni setu. Barwy pod światło gry: złoto i żółty o ton cieplejsze.

Bryły pomocnicze (poza skarbcem Gór z zbroje_gladkie_gory_legendy.py):
- `Tasma(...)` — ściana, klapa albo poła: gruby płat wzdłuż krzywej w planie (rondo kapelusza, poły surduta, kołnierz);
  punkt(t, v, wys) daje miejsce na licu do ozdób, brzeg(v) krawędź do lamówki,
- `klapa(...)` — Tasma o dowolnym zarysie góry i dołu (wycięcia, rogi) liczona po linii środkowej,
- `lamowka(...)` — złota wypukła lamówka, `odb(...)` — pełne odbicie części (także kierunku i reguł tonów),
- `lata(...)` — płat na przodzie bryły z zarysu (y, x0, x1), `platek(...)` — ząb falbany z rantem, `gwiazdka(...)`,
  `klamra(...)` — prostokątna klamra z bolcem.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko unique_kapitan (tak samo unique_kosmokot, unique_szef)
"""
import json
import math
import random

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_gory_legendy as GL
from swiat.postacie import zbroje_gladkie_kaptury as KP
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import zbroje_gladkie_unique as ZU
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, KAMERA, Zestaw, _s

loft, kula, lustro = ZG.loft, ZG.kula, ZG.lustro
Oslona, OslonaX, Obwod = KP.Oslona, GL.OslonaX, GL.Obwod
_dod, _rozn, _jedn, _mies, _il, _sk, _pole = GL._dod, GL._rozn, GL._jedn, GL._mies, GL._il, GL._sk, GL._pole
_przod, _na, polysk, klebek = GL._przod, GL._na, GL.polysk, GL.klebek
RX, BX = SZ.RX, SZ.BX


class ZestawU(Zestaw):
    """Zestaw Unique: ta sama forma danych co legendy, rzadkość „unique”."""

    def rzecz(self, rzecz, nazwa, nazwa_en, pole, siatki, czesci, zaczepy, swiec, slowa, **kw):
        id_ = self.id + "_" + rzecz
        ef = SZ.efekty(id_, nazwa, self.nazwa, self.klasa, "unique", self.kolor, self.kolor2, zaczepy, swiec, slowa)
        return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, self.paleta, SZ.ikona(self.arkusz, pole), siatki, czesci,
                            efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": KAMERA[rzecz]}], **kw)

    def zestaw(self, opis, przedmioty):
        return {"id": self.id, "nazwa": "%s — zbroja Unique (%s)" % (self.nazwa, opis), "arkusz": self.arkusz,
                "podpis": "Zbroja gładka: ikony z arkusza | model | kot w całej zbroi (3 rasy + demon)",
                "klasa": self.klasa, "rzadkosc": "unique", "bron": self.id, "tarcza": None, "przedmioty": przedmioty}


# =========================================================================== wspólne bryły
def odb(cz, siatka=None):
    """Odbicie części w X razem z kierunkiem szerokości i regułami tonów (ZG.lustro odbija same punkty)."""
    c = lustro(json.loads(json.dumps(cz)))
    if siatka:
        c["siatka"] = siatka
    if "szer" in c:
        c["szer"] = [-c["szer"][0], c["szer"][1], c["szer"][2]]
    for r in c.get("tony") or []:
        if "kat" in r and c["typ"] == "loft":
            r["kat"] = [(360.0 - r["kat"][1]) % 360.0, 360.0 - r["kat"][0]]
        if "n" in r:
            r["n"] = [-r["n"][0]] + list(r["n"][1:])
        if "x" in r:
            r["x"] = [-r["x"][1], -r["x"][0]]
    return c


def para(cz):
    """Lista części i ich odbić."""
    cz = cz if isinstance(cz, list) else [cz]
    return cz + [odb(c) for c in cz]


class Tasma:
    """Gruby płat wzdłuż łamanej `pts` (środek wysokości): a = pół wysokości wzdłuż `szer`, b = pół grubości, n = wykładnik
    przekroju (6 = prostokąt o miękkich krawędziach). Ramki liczone tak samo jak w Blenderze (transport równoległy)."""

    def __init__(self, pts, a, b, szer=(0, 1, 0), n=6.0, ile=0, os_=(0.0, 0.0, 0.0)):
        import numpy as np
        if ile:
            pts, a, b = ZG.gesto(pts, a, b, ile)
        m = len(pts)
        self.P = np.array(pts, float)
        self.a = np.array(a if isinstance(a, (list, tuple)) else [a] * m, float)
        self.b = np.array(b if isinstance(b, (list, tuple)) else [b] * m, float)
        self.szer, self.n = tuple(szer), n
        T = [self.P[min(i + 1, m - 1)] - self.P[max(i - 1, 0)] for i in range(m)]
        T = [t / np.linalg.norm(t) for t in T]
        A, v = [], np.array(szer, float)
        for t in T:
            v = v - (v @ t) * t
            v = v / np.linalg.norm(v)
            A.append(v)
        self.T, self.A = np.array(T), np.array(A)
        B = np.cross(self.T, self.A)
        o = self.P - np.array(os_, float)
        o[:, 1] = 0.0
        self.zn = 1.0 if float((B * o).sum()) >= 0 else -1.0        # strona zewnętrzna przekroju: kąt 90° albo 270°
        self.B = B * self.zn
        d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))])
        self.L = float(d[-1])
        self.t = d / self.L

    def _w(self, X, t):
        import numpy as np
        X = np.asarray(X, float)
        return np.interp(t, self.t, X) if X.ndim == 1 else np.array([np.interp(t, self.t, X[:, i]) for i in range(3)])

    def punkt(self, t, v, wys=0.0):
        """Punkt na zewnętrznym licu: t = ułamek długości, v = −1 (dół) … 1 (góra)."""
        f = (1.0 - min(1.0, abs(v)) ** self.n) ** (1.0 / self.n)
        p = self._w(self.P, t) + self._w(self.A, t) * self._w(self.a, t) * v + self._w(self.B, t) * (self._w(self.b, t) * f + wys)
        return tuple(float(x) for x in p)

    def normalna(self, t):
        return _jedn(tuple(float(x) for x in self._w(self.B, t)))

    def w_gore(self, t):
        return _jedn(tuple(float(x) for x in self._w(self.A, t)))

    def t_x(self, x):
        import numpy as np
        i = np.argsort(self.P[:, 0])
        return float(np.interp(x, self.P[i, 0], self.t[i]))

    def v_y(self, t, y):
        return (y - float(self._w(self.P[:, 1], t))) / (float(self._w(self.a, t)) * float(self._w(self.A[:, 1], t)))

    def kat(self, k0, k1):
        """Zakres kąta przekroju liczony tak, że 0 = góra, 90 = lico zewnętrzne, 180 = dół, 270 = strona wewnętrzna."""
        return [k0, k1] if self.zn > 0 else [360.0 - k1, 360.0 - k0]

    def czesc(self, S, ton, tony=None, segm=12, konce=("szpic", "szpic"), **kw):
        return loft(S, [tuple(p) for p in self.P.tolist()], self.a.tolist(), self.b.tolist(), ton, n=self.n, segm=segm,
                    szer=self.szer, konce=konce, bez_decymacji=True, tony=tony or [], **kw)

    def brzeg(self, v=1.0, t0=0.0, t1=1.0, ile=0, wys=0.0):
        """Punkty krawędzi (v = 1 góra, −1 dół) w środku grubości."""
        ts = [t0 + (t1 - t0) * i / (ile - 1.0) for i in range(ile)] if ile else [t for t in self.t if t0 <= t <= t1]
        w = []
        for t in ts:
            p = self._w(self.P, t) + self._w(self.A, t) * (self._w(self.a, t) * v + math.copysign(wys, v))
            w.append(tuple(float(x) for x in p))
        return w


def klapa(plan, gora, dol, u0, u1, b, ile, szer=(0, 1, 0), n=7.0, k0=0.0):
    """Tasma o zarysie góry i dołu podanym nad krzywą w planie: `plan` = [(x, z)…] (u = długość od pierwszego punktu),
    `gora` / `dol` = [(u, y)…], stacje od u0 do u1. Loft stawia przekroje prostopadle do linii środkowej, więc
    stacje szukane są tak, żeby końce przekrojów trafiły w oba zarysy. `k0` = pochylenie pierwszego przekroju (du / dy)."""
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    Q = np.array(plan, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    fx = PchipInterpolator(s, Q)
    ug, yg = zip(*gora)
    ud, yd = zip(*dol)
    G, D = PchipInterpolator(ug, yg), PchipInterpolator(ud, yd)

    def gr(u):
        return float(G(min(ug[-1], max(ug[0], u))))

    def do(u):
        return float(D(min(ud[-1], max(ud[0], u))))
    us = np.linspace(u0, u1, ile)
    xt, xb = us.copy(), us.copy()
    for _ in range(80):
        M = np.array([[(p + q) / 2.0, (gr(p) + do(q)) / 2.0] for p, q in zip(xt, xb)])
        T = np.gradient(M, axis=0)
        k = -T[:, 1] / np.maximum(1e-6, np.abs(T[:, 0])) * np.sign(T[:, 0])       # du na dy wzdłuż przekroju
        k[0], k[-1] = k0, 0.0
        k = np.clip(k, -0.9, 0.9)
        nt = np.array([us[i] + k[i] * (gr(xt[i]) - M[i, 1]) for i in range(ile)])
        nb = np.array([us[i] + k[i] * (do(xb[i]) - M[i, 1]) for i in range(ile)])
        xt, xb = xt + 0.35 * (nt - xt), xb + 0.35 * (nb - xb)
    pts, aa = [], []
    for p, q in zip(xt, xb):
        um, ym = (p + q) / 2.0, (gr(p) + do(q)) / 2.0
        x, z = fx(um)
        pts.append((float(x), ym, float(z)))
        aa.append(math.hypot(p - q, gr(p) - do(q)) / 2.0)
    return Tasma(pts, aa, b, szer=szer, n=n)


def lamowka(S, pts, r, tony=("z", "zj", "zd"), segm=6, r2=None, szer=(0, 1, 0), konce=("szpic", "szpic"), **kw):
    """Wypukła lamówka: okrągły wałek z połyskiem u góry i cieniem u dołu."""
    ton, j, d = tony
    return loft(S, pts, r, r2 or r, ton, n=2.0, segm=segm, szer=szer, konce=konce, bez_decymacji=True,
                tony=[{"ny": [0.35, 1.01], "ton": j}, {"ny": [-1.01, -0.45], "ton": d}], **kw)


def obrecz_xz(S, c, a, b, r, tony=("z", "zj", "zd"), ile=17, segm=6, fala=None, r2=None):
    """Poziomy pierścień (mankiet, rant): c = środek, a / b = półosie, `fala(k)` = przesunięcie w górę dla kąta k (°, 90 = przód)."""
    pts = []
    for i in range(ile):
        k = 360.0 * i / (ile - 1.0) - 90.0                              # styk z tyłu
        pts.append((c[0] + math.cos(math.radians(k)) * a, c[1] + (fala(k) if fala else 0.0), c[2] + math.sin(math.radians(k)) * b))
    return lamowka(S, pts, r, tony, segm, r2)


def lata(S, O, zarys, wys, gr, tony, segm=6, n=5.0, siatka_y=None):
    """Płat na przodzie bryły O: zarys = [(y, x0, x1)…] od góry do dołu, wys = odsunięcie środka od powierzchni."""
    ton, j, d = tony
    return loft(S, [_przod(O, (x0 + x1) / 2.0, y, wys) for y, x0, x1 in zarys], [max(0.004, abs(x1 - x0) / 2.0) for y, x0, x1 in zarys],
                gr, ton, n=n, segm=segm, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                tony=[{"kat": [0, 46], "ton": d}, {"kat": [134, 180], "ton": j}, {"kat": [180, 226], "ton": j}, {"kat": [314, 360], "ton": d}])


def platek(S, p, q, szer, w, gr, tony, rant=("z", "zj", "zd"), odst=0.030, nrm=None):
    """Ząb falbany: spiczasty płatek od nasady p do czubka q, pod nim większy w kolorze rantu (złota obwódka)."""
    N = _jedn(nrm) if nrm else _jedn(_il(_rozn(q, p), szer))
    K = _jedn(_rozn(q, p))
    ton, j, d = tony
    cz = []
    for siatka_ton, dw, dl, cofn, g, tt in ((rant[0], odst, odst * 1.5, -gr * 0.9, gr, [{"n": list(N) + [0.4], "ton": rant[1]}]),
                                            (ton, 0.0, 0.0, 0.0, gr, [{"kat": [0, 90], "ton": j}])):
        a, b = _dod(p, N, cofn), _dod(_dod(q, K, dl), N, cofn)
        cz.append(loft(S, [a, _mies(a, b, 0.52), _mies(a, b, 0.80), b], [w * 0.92 + dw, w + dw, w * 0.62 + dw, 0.012 + dw * 0.4],
                       [g, g, g * 0.9, g * 0.5], siatka_ton, n=3.0, segm=6, szer=szer, konce=("szpic", "szpic"), bez_decymacji=True, tony=tt))
    return cz


def gwiazdka(S, c, nrm, gora, r, gr, ton, ton2, ile=5, wn=0.50, jasny=None):
    """Pulchna gwiazdka: ramiona z klinów schodzących się w środku; ton2 = połowa ramienia w cieniu."""
    N = _jedn(nrm)
    B = _jedn(_dod(gora, N, -_sk(gora, N)))
    A = _il(B, N)
    cz = []
    for i in range(ile):
        k = 2 * math.pi * i / ile
        d = _dod(tuple(v * math.cos(k) for v in B), A, math.sin(k))
        s = _il(d, N)
        w = r * wn * math.sin(math.pi / ile) * 1.18
        cz.append(loft(S, [_dod(c, d, -r * 0.05), _dod(c, d, r * wn * 0.82), _dod(c, d, r)], [w, w, r * 0.07], [gr * 1.05, gr, gr * 0.45], ton,
                       n=2.0, segm=6, szer=s, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 60], "ton": ton2}, {"kat": [300, 360], "ton": ton2}]))
    return cz


def klamra(S, c, nrm, gora, a, b, r, tony, bolec=True, wnetrze=None, gr=None):
    """Prostokątna klamra o zaokrąglonych rogach (a × b — półosie środka ramki), z bolcem i opcjonalnym tłem."""
    N = _jedn(nrm)
    B = _jedn(_dod(gora, N, -_sk(gora, N)))
    A = _il(B, N)
    pts = []
    for i in range(17):
        k = 2 * math.pi * i / 16.0 + math.pi / 2
        x, y = (math.copysign(abs(v) ** 0.42, v) for v in (math.cos(k), math.sin(k)))
        pts.append(_dod(_dod(c, A, x * a), B, y * b))
    ton, j, d = tony
    cz = [loft(S, pts, gr or r, r, ton, n=2.6, segm=6, szer=N, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"n": list(_jedn(_dod(_dod(N, B, 0.9), A, -0.3))) + [0.72], "ton": j}, {"n": [-v for v in B] + [0.55], "ton": d}])]
    if wnetrze:
        cz.append(loft(S, [_dod(c, N, -0.035), _dod(c, N, 0.008)], a, b, wnetrze, n=6.0, segm=8, szer=A, konce=("szpic", "szpic"), bez_decymacji=True))
    if bolec:
        cz.append(loft(S, [_dod(_dod(c, A, -a), N, 0.02), _dod(_dod(c, A, a * 0.25), N, 0.035)], r * 0.62, r * 0.55, j, n=2.4, segm=6, szer=B,
                       konce=("szpic", "kopula"), kopula=0.7, bez_decymacji=True, tony=[{"ny": [-1.01, -0.4], "ton": ton}]))
    return cz


def guzik(S, c, nrm, r, tony=("z", "zj", "zd"), plaski=0.6, segm=7):
    """Wypukły guzik na powierzchni: połysk od góry, cień od dołu (kula spłaszczona wzdłuż normalnej)."""
    N = _jedn(nrm)
    ry, rx = math.degrees(math.atan2(N[0], N[2])), -math.degrees(math.asin(max(-1.0, min(1.0, N[1]))))
    return kula(S, c, r, tony[0], skala=(1.0, 1.0, plaski), rot=(rx, ry, 0), segm=segm, n=4, bez_decymacji=True,
                tony=[{"ny": [0.35, 1.01], "ton": tony[1]}, {"ny": [-1.01, -0.5], "ton": tony[2]}])


# =========================================================================== KAPITAN KOCIA BRÓDKA (Wojownik)
# Trójgraniasty kapelusz z wycięciem jak na ikonie, rybią ością i kośćmi na bordowej chuście z końcami z tyłu; surdut z dwóch
# warstw (kamizelka, rozchylone poły ze złotą lamówką), pelerynka z zębami, wysoki kołnierz, mewa z monetą na ramieniu; mapa
# skarbu i luneta przy pasie; buty z wywijanym mankietem i klamrą. Broń: Kordelas Złotej Ryby, tarcza: Ster Okrętu.
PK = {"t": "35706F", "tj": "5BA39A", "td": "234E55", "v": "3D3353", "vd": "2A2440",                    # morska zieleń, fiolet cienia
      "r": "8A3348", "rj": "A0435A", "rd": "5E2234", "rc": "40172A",                                      # bordo
      "k": "64897F", "kj": "93B5A8", "kd": "46655F",                                                        # kamizelka
      "z": "FFB036", "zj": "FFDC88", "zd": "D67C26",                                                        # złoto
      "b": "704A42", "bj": "9A6E60", "bd": "4C2E31",                                                        # rękawice
      "s": "7F5F49", "sj": "A98461", "sd": "533B31", "sc": "35251F",                                      # skóra: pas i buty
      "e": "F5E6C4", "ed": "CDB48A",                                                                         # kość
      "p": "E6C795", "pj": "F6E0B4", "pd": "BC9360", "m": "AF6D38",                                      # mapa
      "x": "9C9AA6", "xj": "D2D2DA", "xd": "6B6876", "q": "B9642F", "qj": "DE9050", "qd": "8A4520",     # metal i miedź lunety
      "w": "FFFFFF", "wd": "D5DEEA", "g": "A9B8CA", "gd": "7C8CA2", "o": "F28A33", "od": "C65E20",      # mewa
      "u": "E79A97", "l": "B98A5E", "c": "231823", "n": "8FF0E0"}
K_ = ZestawU("unique_kapitan", "Kapitan Kocia Bródka", "wojownik", GL._arkusz("unique_kapitan"), PK, "FFC94A", "8FF0E0", uszy="l")
ZL = ("z", "zj", "zd")
MORSKI = "8FF0E0"

# rondo: rzut z góry (x, z) od środka przodu do lewego rogu i dalej do tylnego rogu; długość liczona od środka przodu
RONDO_PRZOD = [(0.0, 1.13), (0.30, 1.115), (0.62, 1.04), (0.95, 0.88), (1.24, 0.62), (1.47, 0.32), (1.62, 0.04)]
RONDO_TYL = [(1.62, 0.04), (1.50, -0.30), (1.22, -0.66), (0.82, -0.98), (0.42, -1.20), (0.14, -1.31), (0.0, -1.33)]


def kapitan_helm():
    """Trójgraniasty kapelusz: wysoka przednia klapa z wycięciem i dwoma rogami, dwie niższe klapy z tyłu, główka, uszy między
    klapami; złota lamówka dookoła, rybia ość i skrzyżowane kości, bordowa chusta z węzłem i powiewającymi końcami."""
    S, SC = "Helm", "Chusta"
    tt = lambda T: [{"kat": T.kat(180, 360), "ton": "td"}, {"kat": T.kat(120, 180), "ton": "v"}]                        # noqa: E731
    cz = []
    # chusta wokół głowy: trzy zwoje tkaniny
    B0 = Oslona(Y=[2.98, 3.02, 3.20, 3.34], A=[0.94, 0.975, 0.975, 0.95], B=[0.84, 0.875, 0.875, 0.85], C=[0.0] * 4, N=[6.0] * 4, ile=4)
    cz.append(B0.bryla(S, "rd", segm=18, konce=("szpic", "szpic")))
    for y0, wy, gl, ton, prz, ty in ((3.055, 0.070, 0.055, "r", 0.0, -0.02), (3.150, 0.070, 0.062, "rj", 0.03, 0.0), (3.245, 0.070, 0.058, "r", -0.02, 0.01)):
        cz.append(B0.zwoj(S, y0, wy, gl, ton, przechyl=prz, tyl=ty, wys=0.0, start=90.0, ile=29, segm=6, bez_decymacji=True,
                          tony=[{"ny": [-1.01, -0.35], "ton": "rd"}] + ([{"ny": [0.5, 1.01], "ton": "rj"}] if ton == "r" else [])))
    # fałda chusty zawinięta na nasadę ucha (ucho kota wystaje bokiem poza chustę)
    cz += para(loft(S, [(0.955, 3.175, 0.36), (1.010, 3.175, 0.20), (1.065, 3.172, -0.02), (1.075, 3.170, -0.28), (1.030, 3.170, -0.52), (0.945, 3.170, -0.68)],
                    [0.055, 0.120, 0.140, 0.140, 0.120, 0.055], [0.030, 0.105, 0.145, 0.145, 0.110, 0.030], "r", n=2.6, segm=10, szer=(0, 1, 0), konce=("szpic", "szpic"),
                    bez_decymacji=True, tony=[{"ny": [0.35, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
    # spód ronda i główka
    cz.append(loft(S, [(0, y, -0.03) for y in (3.29, 3.32, 3.40, 3.45)], [1.08, 1.27, 1.33, 1.18], [0.96, 1.02, 1.06, 0.95], "v", n=2.6, segm=24,
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.5], "ton": "vd"}, {"ny": [0.5, 1.01], "ton": "td"}]))
    G = Oslona(Y=[3.40, 3.62, 3.82, 3.98, 4.10, 4.17], A=[0.80, 0.80, 0.77, 0.66, 0.46, 0.20], B=[0.78, 0.78, 0.74, 0.62, 0.43, 0.19], C=[-0.04] * 6,
               N=[2.8] * 6, ile=8, gora=0.4)
    cz.append(G.bryla(S, "t", [{"ny": [0.62, 1.01], "ton": "tj"}, {"y": [3.3, 3.62], "ton": "td"}], segm=16, konce=("szpic", "szpic")))
    # przednia klapa: dwie połówki od wycięcia do rogu i niższy środek
    dol = [(0.0, 3.12), (0.30, 3.16), (0.62, 3.26), (1.05, 3.38), (1.45, 3.45), (2.08, 3.50)]
    gora = [(0.0, 4.37), (0.215, 4.38), (0.40, 4.29), (0.62, 4.10), (0.86, 3.91), (1.14, 3.76), (1.45, 3.68), (1.76, 3.67), (2.08, 3.72)]
    F = klapa(RONDO_PRZOD, gora, dol, 0.115, 2.075, 0.052, 18, szer=(0, 1, -0.10), k0=0.165)
    cz += para(F.czesc(S, "t", tt(F)))
    M = Tasma([(x, 3.532, 1.140 - 0.12 * x * x) for x in (-0.36, -0.24, -0.08, 0.08, 0.24, 0.36)], [0.36, 0.385, 0.394, 0.394, 0.385, 0.36], [0.012, 0.046, 0.056, 0.056, 0.046, 0.012],
              szer=(0, 1, -0.10), n=7.0)
    cz.append(M.czesc(S, "t", tt(M)))
    # tylna klapa: jedna wstęga od rogu do rogu przez tylny szpic
    plant = RONDO_TYL + [(-x, z) for x, z in RONDO_TYL[::-1][1:]]
    dlt = sum(math.dist(p, q) for p, q in zip(RONDO_TYL, RONDO_TYL[1:]))
    sym = lambda w: w + [(2 * dlt - u, y) for u, y in w[::-1] if u < dlt - 0.01]                                         # noqa: E731
    dolt = sym([(0.0, 3.50), (0.45, 3.39), (1.0, 3.34), (1.6, 3.34), (dlt, 3.36)])
    gort = sym([(0.0, 3.72), (0.35, 3.67), (0.80, 3.77), (1.30, 3.94), (1.75, 3.94), (dlt, 3.84)])
    R = klapa(plant, gort, dolt, 0.0, 2 * dlt, 0.052, 27, szer=(0, 1, 0))
    cz.append(R.czesc(S, "t", tt(R)))
    # złota lamówka: od rogu po rogach wycięcia i przez jego dno; z tyłu osobna; rogi ronda zamknięte złotym okuciem
    g = F.brzeg(1.0)[::-1]                                               # od rogu ronda do wycięcia
    g0 = g[-1]
    wc = [(0.190, 4.27, g0[2] + 0.012), (0.172, 4.15, g0[2] + 0.024), (0.150, 4.04, g0[2] + 0.034), (0.095, 3.965, g0[2] + 0.040)]
    lewa = g[:-1] + [(g0[0] + 0.010, g0[1] + 0.010, g0[2])] + wc
    cz.append(lamowka(S, lewa + [(0.0, 3.935, g0[2] + 0.042)] + [(-x, y, z) for x, y, z in lewa[::-1]], 0.056, ZL, r2=0.068))
    cz.append(lamowka(S, R.brzeg(1.0), 0.052, ZL, r2=0.060))
    cz += para(lamowka(S, [(1.628, 3.515, 0.035), (1.634, 3.61, 0.035), (1.634, 3.700, 0.035)], 0.058, ZL, r2=0.064, szer=(1, 0, 0), konce=("kopula", "kopula")))
    # połysk na klapie (jasna smuga jak na ikonie) i zagięcia
    for v0, t0, t1, sz in ((0.62, 0.30, 0.52, 0.026), (0.42, 0.24, 0.36, 0.018)):
        pts = [F.punkt(t0 + (t1 - t0) * i / 4.0, v0 - 0.02 * i, 0.0) for i in range(5)]
        cz.append(odb(loft(S, pts, [sz * 0.3, sz, sz, sz * 0.9, sz * 0.2], 0.012, "tj", n=2.0, segm=4, szer=(0, 1, 0), konce=("szpic", "szpic"),
                           bez_decymacji=True)))
    for x0, y0, x1, y1 in ((0.74, 3.50, 0.86, 3.64), (-0.68, 3.42, -0.72, 3.60)):
        zn = 1 if x0 > 0 else -1
        pts = [F.punkt(F.t_x(abs(x)), F.v_y(F.t_x(abs(x)), y), 0.0) for x, y in ((x0, y0), ((x0 + x1) / 2 + 0.02 * zn, (y0 + y1) / 2), (x1, y1))]
        cz.append(loft(S, [(p[0] * zn, p[1], p[2]) for p in pts], [0.004, 0.016, 0.004], 0.010, "td", n=2.0, segm=4, konce=("szpic", "szpic"), bez_decymacji=True))

    # rybia ość i skrzyżowane kości
    def cz_(x, y, w=0.0):
        z = float(1.130 - 0.12 * x * x)
        return (x, y, z - 0.10 * (y - 3.60) + 0.052 + w)
    KO = dict(n=2.4, segm=6, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.35], "ton": "ed"}])
    yr = 3.690
    cz.append(loft(S, [cz_(x, yr, 0.004) for x in (-0.37, -0.31, -0.23, -0.165)], [0.018, 0.075, 0.108, 0.080], [0.016, 0.034, 0.038, 0.026], "e",
                   szer=(0, 1, 0), **KO))
    cz.append(kula(S, cz_(-0.262, yr + 0.022, 0.036), 0.027, "c", segm=6, n=4, bez_decymacji=True))
    cz.append(loft(S, [cz_(x, yr, 0.012) for x in (-0.19, 0.0, 0.25)], 0.021, 0.021, "e", szer=(0, 1, 0), **KO))
    for x, h in ((-0.095, 0.092), (-0.015, 0.088), (0.065, 0.074), (0.140, 0.054)):
        cz.append(loft(S, [cz_(x + 0.012, yr - h, 0.008), cz_(x, yr, 0.016), cz_(x + 0.012, yr + h, 0.008)], [0.013, 0.018, 0.013], 0.018, "e", **KO))
    for zn in (1, -1):
        cz.append(loft(S, [cz_(0.215, yr, 0.010), cz_(0.300, yr + 0.055 * zn, 0.010), cz_(0.365, yr + 0.105 * zn, 0.008)], [0.020, 0.042, 0.012], 0.020, "e",
                       szer=(0, 1, 0), **KO))
    yk = 3.390
    for i, zn in enumerate((1, -1)):
        w = 0.008 + 0.022 * i
        p, q = cz_(-0.215 * zn, yk - 0.085, w), cz_(0.215 * zn, yk + 0.085, w)
        cz.append(loft(S, [p, _mies(p, q, 0.5), q], [0.030, 0.024, 0.030], 0.024, "e", szer=(0, 1, 0), **KO))
        for e, zz in ((p, -1), (q, 1)):
            for dx, dy in ((0.034 * zz * zn, -0.030), (0.004 * zz * zn, 0.036)):
                cz.append(kula(S, _dod(e, (dx, dy, 0.0)), 0.041, "e", skala=(1, 1, 0.75), segm=6, n=4, bez_decymacji=True, tony=[{"ny": [-1.01, -0.4], "ton": "ed"}]))
    # węzeł chusty z tyłu; dwa końce to część ruchoma (powiewają przy biegu)
    W = (0.0, 3.10, -0.955)
    cz.append(kula(S, W, 0.105, "r", skala=(1.15, 0.95, 0.80), segm=8, n=5, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
    for zn, dl in ((1, 1.0), (-1, 0.82)):
        pts = [_dod(W, (0.03 * zn, -0.02, -0.02)), _dod(W, (0.11 * zn, -0.17 * dl, -0.10)), _dod(W, (0.19 * zn, -0.40 * dl, -0.13)), _dod(W, (0.24 * zn, -0.62 * dl, -0.19))]
        cz.append(loft(SC, pts, [0.050, 0.095, 0.120, 0.105], [0.030, 0.030, 0.026, 0.020], "r", n=3.0, segm=8, szer=(1, 0, 0.15 * zn), ile=6, konce=("szpic", "szpic"),
                       bez_decymacji=True, tony=[{"kat": [30, 80] if zn > 0 else [100, 150], "ton": "rd"}, {"kat": [225, 280], "ton": "rj"}, {"t": [0.90, 1.01], "ton": "z"}]))
    return K_.rzecz("helm", "Trójgraniasty Kapelusz Kapitana", "Whiskerbeard's Tricorn", _pole(0),
                    {S: _s("Head", 5700), SC: dict(_s("Head", 260), ruch=ZG.ruch(W, (1, 0, 0), kat=4.0, okres=2.8, bieg_kat=9.0, bieg_okres=0.55, odchyl=16.0))}, cz,
                    {"Efekt_Iskry": (0.0, 3.75, 1.25)}, {SC: {"ruch": "końce chusty kołyszą się, w biegu powiewają"}}, "aura,pryzmat", glowna=S,
                    uszy={"kolor": PK["l"], "srodek": PK["u"]}, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


# --------------------------------------------------------------------------- klata
KAMIZELKA = dict(Y=[0.86, 0.98, 1.20, 1.45, 1.70, 1.88], A=[0.815, 0.815, 0.810, 0.815, 0.815, 0.72], B=[0.715, 0.710, 0.705, 0.715, 0.705, 0.60], C=[0.0] * 6,
                 N=[5.4, 5.4, 4.8, 4.4, 4.0, 3.6], ile=7)


def _rownia(a, b, n, cz=0.0):
    """Pionowa bryła o stałym przekroju — do obwodów i punktów na polach surduta."""
    return Oslona(Y=[0.2, 2.6], A=[a, a], B=[b, b], C=[cz, cz], N=[n, n], ile=2)


def _sciana(O, y, s0, s1, ile, a, b, tilt=0.0, fald=None, n=6.0, tyl=True):
    """Tasma po obwodzie bryły O od s0 do s1 (długość od środka pleców przez −X); tilt = rozchylenie dołu na zewnątrz (°),
    liczone od pierwszego punktu na środku pleców; fald(s) = pofalowanie na zewnątrz."""
    ob = Obwod(O, y)
    ss = [s0 + (s1 - s0) * i / (ile - 1.0) for i in range(ile)]
    pts = [ob.punkt(s, fald(s) if fald else 0.0) for s in ss]
    k = math.radians(tilt)
    return Tasma(pts, a, b, szer=(0, math.cos(k), math.sin(k) if tyl else -math.sin(k)), n=n), ob


def mewa(S, c, sk=1.0, obrot=0.0):
    """Mała mewa: c = punkt pod łapkami; patrzy do przodu, w dziobie złota moneta."""
    k = math.radians(obrot)

    def m(x, y, z):
        x, y, z = x * sk, y * sk, z * sk
        return (c[0] + x * math.cos(k) + z * math.sin(k), c[1] + y, c[2] - x * math.sin(k) + z * math.cos(k))
    TB = [{"ny": [-1.01, -0.35], "ton": "wd"}]
    R = (0, obrot, 0)
    cz = [loft(S, [m(0, 0.300, -0.34), m(0, 0.285, -0.20), m(0, 0.270, 0.0), m(0, 0.330, 0.17), m(0, 0.450, 0.235)], [v * sk for v in (0.075, 0.155, 0.205, 0.175, 0.105)],
               [v * sk for v in (0.050, 0.135, 0.185, 0.160, 0.100)], "w", n=2.0, segm=9, szer=(math.cos(k), 0, -math.sin(k)), konce=("szpic", "szpic"), ile=7,
               bez_decymacji=True, tony=TB),
          kula(S, m(0, 0.575, 0.245), 0.158 * sk, "w", skala=(1.0, 0.98, 1.05), segm=9, n=6, bez_decymacji=True, tony=TB)]
    for zn in (1, -1):
        kr = [m(0.185 * zn, 0.375, 0.10), m(0.225 * zn, 0.330, -0.06), m(0.185 * zn, 0.300, -0.28), m(0.075 * zn, 0.315, -0.50)]
        cz.append(loft(S, kr, [v * sk for v in (0.050, 0.130, 0.100, 0.022)], [v * sk for v in (0.022, 0.040, 0.034, 0.014)], "g", n=2.2, segm=6, szer=(0, 1, 0), ile=5,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.35], "ton": "gd"}, {"t": [0.76, 1.01], "ton": "c"}]))
        cz.append(kula(S, m(0.112 * zn, 0.605, 0.335), 0.036 * sk, "c", segm=6, n=4, bez_decymacji=True))
        cz.append(kula(S, m(0.120 * zn, 0.622, 0.360), 0.013 * sk, "w", segm=5, n=3, bez_decymacji=True))
        cz.append(loft(S, [m(0.075 * zn, 0.13, 0.0), m(0.075 * zn, -0.02, 0.01)], 0.022 * sk, 0.022 * sk, "o", segm=5, konce=("szpic", "szpic"), bez_decymacji=True))
        cz.append(loft(S, [m(0.075 * zn, 0.0, -0.03), m(0.080 * zn, 0.0, 0.12)], [0.030 * sk, 0.062 * sk], 0.018 * sk, "o", n=2.4, segm=6, szer=(math.cos(k), 0, -math.sin(k)),
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, 0.0], "ton": "od"}]))
    sz = (math.cos(k), 0, -math.sin(k))
    cz.append(loft(S, [m(0, 0.575, 0.37), m(0, 0.572, 0.47), m(0, 0.545, 0.555), m(0, 0.505, 0.575)], [v * sk for v in (0.060, 0.050, 0.032, 0.008)],
                   [v * sk for v in (0.052, 0.044, 0.030, 0.010)], "o", n=2.0, segm=6, szer=sz, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.3], "ton": "od"}]))
    # moneta trzymana w dziobie
    q0, q1 = m(-0.014, 0.475, 0.50), m(0.014, 0.475, 0.50)
    cz.append(loft(S, [q0, _dod(q0, _rozn(q1, q0), 0.25), _dod(q0, _rozn(q1, q0), 0.75), q1], [v * sk for v in (0.070, 0.086, 0.086, 0.070)], [v * sk for v in (0.070, 0.086, 0.086, 0.070)], "z",
                   n=2.0, segm=12, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"t": [0.2, 0.8], "ton": "zd"}, {"t": [-0.01, 0.1], "ton": "zj"}]))
    return cz, R


def kapitan_klata():
    """Surdut kapitana: kamizelka z guzikami w głębi, bordowa kurta otwarta z przodu ze złotą lamówką, morskie wyłogi i rogi
    kołnierza, stojący kołnierz, zapinki, pelerynka z zębami na barkach i plecach, rozchylone poły z fałdami i rozcięciem na
    ogon, wywijane mankiety; na lewym ramieniu mewa z monetą."""
    S, SD, SN, SG, SR, SM = "Klata", "Poly", "Naramiennik", "Rekaw_Gora", "Rekaw", "Mewa"
    O = Oslona(**KAMIZELKA)
    cz = [O.bryla(S, "k", [{"kat": [300, 360], "ton": "rd"}, {"kat": [0, 240], "ton": "rd"}, {"ny": [0.6, 1.01], "ton": "rc"}], segm=20, konce=("szpic", "szpic"))]
    # kamizelka: dekolt, brzeg zapięcia, guziki
    cz.append(loft(S, [_przod(O, 0.0, y, 0.004) for y in (1.87, 1.76, 1.62)], [0.15, 0.10, 0.006], 0.016, "c", n=3.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True))
    for zn in (1, -1):
        cz.append(loft(S, [_przod(O, x * zn, y, 0.012) for x, y in ((0.175, 1.87), (0.115, 1.74), (0.020, 1.60))], [0.040, 0.042, 0.020], 0.022, "kj", n=3.0, segm=6,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [180, 360], "ton": "kd"}]))
        cz.append(loft(S, [_przod(O, 0.190 * zn, y, -0.002) for y in (1.66, 1.30, 0.90)], [0.030, 0.045, 0.045], 0.016, "kd", n=3.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True))
    cz.append(loft(S, [_przod(O, -0.045, y, 0.0) for y in (1.60, 1.25, 0.88)], 0.012, 0.012, "kd", n=2.0, segm=4, konce=("szpic", "szpic"), bez_decymacji=True))
    for y in (1.52, 1.36, 1.20, 1.04):
        cz.append(guzik(S, _przod(O, 0.012, y, 0.012), (0, 0, 1), 0.042))
    # kurta: ściana dookoła tułowia, otwarta z przodu
    K = _rownia(0.838, 0.733, 4.6)
    obk = Obwod(K, 1.37)
    U_, _o = _sciana(K, 1.37, obk.L / 2 + 0.245, obk.L * 1.5 - 0.245, 21, 0.505, 0.042, n=7.0)
    cz.append(U_.czesc(S, "r", [{"kat": U_.kat(180, 360), "ton": "rc"}, {"kat": U_.kat(120, 180), "ton": "rd"}], segm=10))
    Z = _rownia(0.880, 0.775, 4.6)                                        # lico kurty (do ozdób)
    # stojący kołnierz: od środka pleców na boki, rozchylony; rogi kołnierza i wyłogi z przodu
    KK = _rownia(0.97, 0.88, 3.4, -0.03)
    obc = Obwod(KK, 1.98)
    C_, _o = _sciana(KK, 1.985, 0.0, obc.L * 0.335, 10, 0.185, 0.042, tilt=-20.0, n=5.0)
    kol = C_.czesc(S, "t", [{"kat": C_.kat(180, 360), "ton": "td"}, {"kat": C_.kat(60, 90), "ton": "tj"}], segm=10)
    cz += para(kol)
    g = C_.brzeg(1.0)
    k0 = g[-1]                                                              # lamówka kołnierza schodzi po końcu do przodu kurty
    dalej = [(k0[0] * 0.99, k0[1] - 0.10, k0[2] + 0.055), (k0[0] * 0.95, k0[1] - 0.24, k0[2] + 0.075)]
    cz.append(lamowka(S, ([(-x, y, z) for x, y, z in g[::-1]] + g[1:]), 0.036, ZL))
    for q in (dalej, [(-x, y, z) for x, y, z in dalej]):
        s_ = -1.0 if q[0][0] < 0 else 1.0
        p0 = k0 if q[0][0] * k0[0] > 0 else (-k0[0], k0[1], k0[2])
        cz.append(lamowka(S, [p0] + q, 0.034, ZL, szer=(s_, 0, 0)))
    for zn in (1, -1):
        w = [lata(S, Z, [(1.66, 0.255, 0.36), (1.56, 0.25, 0.47), (1.46, 0.25, 0.42), (1.33, 0.25, 0.325), (1.18, 0.25, 0.27)], 0.012, 0.026, ("t", "tj", "td")),      # wyłóg
             lata(S, Z, [(1.875, 0.27, 0.66), (1.80, 0.27, 0.70), (1.68, 0.35, 0.66), (1.56, 0.47, 0.585), (1.50, 0.52, 0.545)], 0.045, 0.030, ("t", "tj", "td"))]       # róg kołnierza
        w.append(lamowka(S, [_przod(Z, x, y, 0.030) for x, y in ((0.455, 1.60), (0.485, 1.545), (0.43, 1.45), (0.335, 1.32), (0.275, 1.17))], 0.024, ZL, segm=5, szer=(1, 0, 0)))
        w.append(lamowka(S, [_przod(Z, x, y, 0.066) for x, y in ((0.262, 1.875), (0.262, 1.80), (0.345, 1.67), (0.455, 1.56), (0.533, 1.485), (0.598, 1.56), (0.672, 1.68), (0.715, 1.80), (0.69, 1.885))],
                         0.029, ZL, szer=(1, 0, 0)))
        w.append(guzik(S, _przod(Z, 0.375, 1.555, 0.036), (0, 0, 1), 0.030, segm=6))
        # złota krawędź kurty i zapinki
        w.append(lamowka(S, [_przod(Z, 0.248, y, -0.028) for y in (1.88, 1.60, 1.30, 1.05, 0.87)], 0.034, ZL, r2=0.040, szer=(1, 0, 0)))
        for y in (1.245, 1.095, 0.945):
            w.append(loft(S, [_przod(Z, x, y, 0.008) for x in (0.27, 0.42)], 0.017, 0.017, "z", n=2.0, segm=5, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                          tony=[{"ny": [0.4, 1.01], "ton": "zj"}]))
            w.append(guzik(S, _przod(Z, 0.445, y, 0.012), (0, 0, 1), 0.040))
        cz += w if zn > 0 else [odb(c) for c in w]
    # pelerynka na plecach z falbaną zębów
    PP_ = _rownia(0.905, 0.815, 3.6, -0.01)
    H_, obp = _sciana(PP_, 1.70, 0.0, Obwod(PP_, 1.7).L * 0.30, 8, 0.170, 0.045, tilt=14.0, n=5.0)
    pel = H_.czesc(S, "r", [{"kat": H_.kat(180, 360), "ton": "rd"}, {"kat": H_.kat(30, 90), "ton": "rj"}], segm=10)
    cz += para(pel)
    for i in range(-2, 3):
        s = 0.355 * i
        p, q = obp.punkt(s, 0.035, 1.60), obp.punkt(s, 0.100, 1.335)
        n = _rozn(obp.punkt(s, 0.1), obp.punkt(s, 0.0))
        cz += platek(S, p, q, obp.styczna(s), 0.180, 0.024, ("k", "kj", "kd"), nrm=n)
    # szew i dwa guziki w talii z tyłu
    cz.append(loft(S, [_przod(Z, 0.0, y, 0.0, tyl=True) for y in (1.42, 1.15, 0.88)], 0.014, 0.012, "rd", n=2.0, segm=4, konce=("szpic", "szpic"), bez_decymacji=True))
    for zn in (1, -1):
        cz.append(guzik(S, _przod(Z, 0.20 * zn, 1.02, 0.012, tyl=True), (0, 0, -1), 0.045))
        cz.append(loft(S, [_przod(Z, x * zn, y, 0.0, tyl=True) for x, y in ((0.40, 1.36), (0.27, 1.12), (0.20, 0.90))], 0.014, 0.012, "rd", n=2.0, segm=4, konce=("szpic", "szpic"),
                       bez_decymacji=True))
    # --- naramienniki: bordowa pelerynka na barku i falbana zębów (para: obrót o 180°)
    cz.append(loft(SN, [(0.56, 1.80, 0), (0.80, 1.89, 0), (1.04, 1.890, 0), (1.22, 1.845, 0), (1.325, 1.745, 0), (1.365, 1.65, 0)], [0.40, 0.47, 0.485, 0.460, 0.39, 0.28],
                   [0.12, 0.150, 0.155, 0.145, 0.105, 0.05], "r", n=2.8, segm=14, szer=(0, 0, 1), konce=("szpic", "szpic"), ile=7, bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.2], "ton": "rd"}, {"n": [0.55, 0.80, 0.25, 0.93], "ton": "rj"}]))
    for k, w, dl in ((-90, 0.190, 0.27), (-36, 0.200, 0.29), (18, 0.200, 0.29), (72, 0.190, 0.27)):
        k += 9
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        r1, r2 = 0.86 + 0.40 * max(0.0, c), 0.86 + 0.53 * max(0.0, c)
        z1, z2 = 0.385 * s_, 0.500 * s_
        p, q = (r1, 1.735, z1), (r2, 1.735 - dl, z2)
        cz += platek(SN, p, q, _jedn((-s_ * 1.15, 0, c)), w, 0.024, ("k", "kj", "kd"), nrm=(c, 0.25, s_))
    # --- rękawy i wywijane mankiety
    XR = 0.86
    G = OslonaX(XR, Y=[1.38, 1.46, 1.64, 1.80, 1.88], A=[0.335, 0.345, 0.345, 0.32, 0.25], B=[0.335, 0.345, 0.345, 0.32, 0.25], C=[0.0] * 5, N=[2.8] * 5, ile=6)
    cz.append(G.bryla(SG, "r", [{"kat": [60, 120], "ton": "rj"}, {"ny": [-1.01, -0.5], "ton": "rc"}], segm=12, konce=("szpic", "szpic")))
    L = OslonaX(XR, Y=[1.07, 1.18, 1.32, 1.42, 1.50], A=[0.30, 0.315, 0.32, 0.325, 0.27], B=[0.30, 0.315, 0.32, 0.325, 0.27], C=[0.0] * 5, N=[3.2] * 5, ile=5)
    cz.append(L.bryla(SR, "r", [{"ny": [-1.01, -0.5], "ton": "rc"}], segm=12, konce=("szpic", "szpic")))
    cz.append(loft(SR, [(XR, y, 0) for y in (1.135, 1.150, 1.385, 1.400)], [0.335, 0.362, 0.408, 0.385], [0.335, 0.362, 0.408, 0.385], "t", n=2.6, segm=16, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [250, 290], "ton": "tj"}, {"ny": [0.6, 1.01], "ton": "td"}, {"ny": [-1.01, -0.6], "ton": "td"}, {"kat": [0, 60], "ton": "td"}]))
    cz.append(obrecz_xz(SR, (XR, 1.395, 0), 0.400, 0.400, 0.030, ZL, ile=17, segm=5, fala=lambda k: -0.11 * max(0.0, 1.0 - abs(k - 65.0) / 26.0)))
    cz.append(guzik(SR, (XR - 0.13, 1.25, 0.375), (-0.3, 0, 1), 0.036, segm=6))
    # --- poły: rozchylone, z fałdami i rozcięciem na ogon; pod nimi podszewka i rogi kamizelki
    CZ = -0.022
    cz.append(loft(SD, [(0, y, CZ) for y in (0.47, 0.70, 0.92)], [0.80, 0.80, 0.765], [0.70, 0.70, 0.665], "rc", n=5.4, segm=16, konce=("szpic", "szpic"),
                   bez_decymacji=True))
    PD = _rownia(0.858, 0.748, 4.8, CZ)
    LD = Obwod(PD, 0.6).L

    def fald(s):
        f = min(1.0, abs(s) / 0.25) * min(1.0, abs(LD / 2 - abs(s)) / 0.45)
        return 0.020 * math.cos(2 * math.pi * abs(s) / 0.36) * f
    D_, _o = _sciana(PD, 0.600, -0.075, -(LD / 2 - 0.27), 18, 0.205, 0.038, tilt=18.0, fald=fald, n=7.0)
    pola = [D_.czesc(SD, "r", [{"kat": D_.kat(180, 360), "ton": "rc"}, {"kat": D_.kat(118, 182), "ton": "z"}, {"kat": D_.kat(150, 182), "ton": "zd"}, {"kat": D_.kat(178, 242), "ton": "zd"}], segm=10)]
    pp, dd = D_.brzeg(1.0, 1.0, 1.0)[0], D_.brzeg(-1.0, 1.0, 1.0)[0]
    pola.append(lamowka(SD, [pp, _mies(pp, dd, 0.5), dd], 0.038, ZL, r2=0.050, szer=(1, 0, 0)))
    pp, dd = D_.brzeg(1.0, 0.0, 0.0)[0], D_.brzeg(-1.0, 0.0, 0.0)[0]
    pola.append(lamowka(SD, [pp, dd], 0.030, ZL, r2=0.044, szer=(1, 0, 0)))
    for v in (-0.02, -0.55):
        t1 = 1.0 - 0.055 / D_.L
        pola.append(loft(SD, [D_.punkt(t1 - x / D_.L, v, 0.008) for x in (0.0, 0.15)], 0.017, 0.017, "z", n=2.0, segm=5, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                         tony=[{"ny": [0.4, 1.01], "ton": "zj"}]))
        pola.append(guzik(SD, D_.punkt(t1 - 0.17 / D_.L, v, 0.012), D_.normalna(t1), 0.040))
    cz += para(pola)
    for zn in (1, -1):
        cz.append(loft(SD, [(0.115 * zn, y, z) for y, z in ((0.90, 0.700), (0.72, 0.708), (0.58, 0.720), (0.465, 0.730))], [0.115, 0.120, 0.095, 0.010], 0.022, "k", n=3.0, segm=6,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 90] if zn > 0 else [90, 180], "ton": "kj"}]))
    # --- mewa
    czm, _R = mewa(SM, (1.285, 1.945, -0.27), 0.92, obrot=14.0)
    cz += czm
    rm = ZG.ruch((1.285, 1.945, -0.30), (1, 0, 0.25), kat=3.5, okres=2.4, bieg_kat=7.0, bieg_okres=0.5)
    return K_.rzecz("klata", "Surdut Kapitana z Mewą", "Whiskerbeard's Captain Coat", _pole(1),
                    {S: _s("UpperTorso", 5000), SD: _s("LowerTorso", 1500), SN: _s("LeftUpperArm", 620, para="y180"), SG: _s("LeftUpperArm", 220, para="x"),
                     SR: _s("LeftLowerArm", 640, para="x"), SM: dict(_s("UpperTorso", 900), ruch=rm)}, cz,
                    {"Efekt_Iskry": (0.0, 1.35, 1.0)}, {SM: {"ruch": "mewa kiwa się na ramieniu"}}, "aura,pryzmat", zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, glowna=S,
                    przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# --------------------------------------------------------------------------- rękawice
def lapa(S, tony, polysk_ton, rnd=None, mankiet_y=1.12):
    """Gładka łapa-rękawica: korpus, trzy pękate palce i kciuk po obu stronach; tony = (baza, półcień, cień)."""
    a, m, d = tony
    cz = [loft(S, [(RX, y, 0.0) for y in (0.57, 0.66, 0.80, 0.94, 1.05, mankiet_y)], [0.22, 0.315, 0.345, 0.330, 0.290, 0.26],
               [0.22, 0.305, 0.335, 0.325, 0.290, 0.26], a, n=2.4, segm=18, ile=8, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"y": [0.5, 0.70], "ton": m}, {"ny": [-1.01, -0.6], "ton": d}, {"ny": [0.6, 1.01], "ton": d}])]
    for dx, r, y, z in ((-0.205, 0.138, 0.690, 0.200), (0.0, 0.150, 0.665, 0.235), (0.205, 0.138, 0.690, 0.200)):
        p, sk = (RX + dx, y, z), (0.98, 1.38, 1.05)
        cz.append(klebek(S, p, r, (a, a, m, d), sk, segm=12, n=7))
        cz.append(polysk(S, p, r, sk, (-0.40, -0.10, 1.0), 48, 0.020, polysk_ton, ile=4))
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.325 * zn, 0.82, 0.07), 0.125, (a, a, m, d), (0.78, 1.15, 1.0), segm=10, n=6))
    return cz


def kapitan_rekawice():
    """Brązowe łapy z połyskiem, morski mankiet rozchylony ku górze ze złotymi brzegami, klinem z przodu i z tyłu, guzik."""
    S = "Rekawica"
    cz = lapa(S, ("b", "b", "bd"), "bj")
    cz.append(loft(S, [(RX, y, 0) for y in (0.945, 0.965, 1.165, 1.185)], [0.325, 0.352, 0.432, 0.405], [0.325, 0.352, 0.432, 0.405], "t", n=2.3, segm=20, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [252, 288], "ton": "tj"}, {"kat": [0, 54], "ton": "td"}, {"ny": [0.6, 1.01], "ton": "td"}, {"ny": [-1.01, -0.7], "ton": "td"}]))

    def r(y):
        return 0.352 + (0.432 - 0.352) * (y - 0.965) / 0.20
    klin = lambda k: 0.125 * max(max(0.0, 1.0 - abs(k - 90.0) / 24.0), max(0.0, 1.0 - min(abs(k + 90.0), abs(k - 270.0)) / 24.0))     # noqa: E731
    for zn in (1, -1):                                                       # skóra łapy widoczna w klinie
        cz.append(loft(S, [(RX, y, (r(y) - 0.002) * zn) for y in (0.93, 0.98, 1.04, 1.085)], [0.150, 0.110, 0.052, 0.004], 0.014, "bd", n=3.0, segm=6, konce=("szpic", "szpic"),
                       bez_decymacji=True))
    pts = []
    for i in range(33):
        k = 360.0 * i / 32.0
        y = 0.962 + klin(k)
        pts.append((RX + math.cos(math.radians(k)) * (r(y) + 0.004), y, math.sin(math.radians(k)) * (r(y) + 0.004)))
    cz.append(lamowka(S, pts, 0.026, ZL, r2=0.026, segm=5))
    cz.append(obrecz_xz(S, (RX, 1.172, 0), 0.430, 0.430, 0.034, ZL, ile=21))
    for k in (50, 230):
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        cz.append(guzik(S, (RX + c * 0.405, 1.075, s_ * 0.405), (c, -0.2, s_), 0.050))
    return K_.rzecz("rekawice", "Rękawice Kapitana", "Whiskerbeard's Buccaneer Gloves", _pole(2), {S: _s("LeftHand", 2200, para="x")}, cz,
                    {"Efekt_Iskry": (RX, 0.88, 0.5)}, {}, "pryzmat", zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def kapitan_pas():
    """Skórzany pas z wielką złotą klamrą, dziurkami i szlufką; przy prawym boku mapa skarbu (plamy lądów, przerywany szlak,
    podarty dół), przy lewym mosiężna luneta na metalowym uchwycie ze świecącą soczewką."""
    S, SO = "Pas", "Swiec_Soczewka"
    Y0, YS, Y1 = 0.660, 0.77, 0.880
    CZ = SZ.Pas.CZ
    A, B = 0.878, 0.778
    ys = (Y0, Y0 + 0.012, Y0 + 0.034, Y0 + 0.040, Y1 - 0.040, Y1 - 0.034, Y1 - 0.012, Y1)
    da = (-0.012, 0.010, 0.010, 0.0, 0.0, 0.010, 0.010, -0.012)
    cz = [loft(S, [(0, y, CZ) for y in ys], [A + v for v in da], [B + v for v in da], "s", n=5.4, segm=30, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"y": [Y0 - 0.01, Y0 + 0.036], "ton": "sd"}, {"y": [Y1 - 0.036, Y1 - 0.011], "ton": "sj"}, {"ny": [0.8, 1.01], "ton": "sd"}])]
    P = Oslona([0.5, 1.0], [A, A], [B, B], [CZ, CZ], [5.4, 5.4], ile=2)

    def pas(x, y=YS, w=0.0):
        return _przod(P, x, y, w)
    # klamra, język paska, szlufka, dziurki
    cz += klamra(S, pas(0.0, YS, 0.040), (0, 0, 1), (0, 1, 0), 0.158, 0.130, 0.036, ZL, wnetrze="sd")
    cz.append(loft(S, [pas(x, YS, 0.014) for x in (0.10, 0.28, 0.42, 0.52)], [0.082, 0.082, 0.078, 0.008], 0.018, "s", n=4.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [0, 60], "ton": "sj"}, {"kat": [120, 180], "ton": "sd"}]))
    cz.append(loft(S, [pas(0.30, Y0 - 0.012, 0.030), pas(0.30, Y1 + 0.012, 0.030)], 0.034, 0.026, "sj", n=4.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [0, 60], "ton": "sd"}]))
    for x in (0.215, 0.395):
        cz.append(kula(S, pas(x, YS, 0.030), 0.018, "c", skala=(1, 1, 0.5), segm=6, n=3, bez_decymacji=True))
    for x in (-0.55, 0.0, 0.55):                                            # szlufki z tyłu
        p, q = _przod(P, x, Y0 - 0.012, 0.012, tyl=True), _przod(P, x, Y1 + 0.012, 0.012, tyl=True)
        cz.append(loft(S, [p, q], 0.040, 0.026, "sj", n=4.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 60], "ton": "sd"}]))
    # mapa: przewieszona przez pas, lekko pofalowana, skręcona w dół na zewnątrz
    zp = pas(-0.46)[2]
    os_ = [(-0.455, Y1 + 0.030, zp - 0.02), (-0.457, Y1 + 0.022, zp + 0.045), (-0.460, 0.78, zp + 0.060), (-0.470, 0.64, zp + 0.075), (-0.485, 0.52, zp + 0.105), (-0.505, 0.405, zp + 0.135)]
    T_ = Tasma(os_, [0.180, 0.182, 0.185, 0.196, 0.205, 0.218], [0.014, 0.016, 0.016, 0.016, 0.016, 0.014], szer=(1, 0.05, 0.10), n=8.0, ile=9, os_=(-0.46, 0, -3.0))
    cz.append(T_.czesc(S, "p", [{"t": [-0.01, 0.16], "ton": "pj"}, {"kat": T_.kat(0, 60), "ton": "pj"}, {"t": [0.86, 1.01], "ton": "pd"}, {"kat": T_.kat(180, 360), "ton": "pd"}], segm=12))

    def ma(u, v, w=0.0):                                                   # u w poprzek (−1 = na zewnątrz), v w dół 0–1
        return T_.punkt(0.18 + 0.80 * v, u, w)
    NM = _jedn(_dod(T_.normalna(0.6), (0, 0, 0)))
    for u, d in ((-0.70, 0.055), (-0.12, 0.075), (0.42, 0.045), (0.84, 0.070)):          # podarty brzeg
        q = ma(u, 0.97, -0.010)
        cz.append(loft(S, [q, _dod(q, (-0.01, -d, 0.018))], [0.050, 0.008], [0.014, 0.008], "p", n=4.0, segm=4, szer=(1, 0, 0.1), konce=("szpic", "szpic"), bez_decymacji=True))
    for u, v, r, sx, sy in ((-0.50, 0.10, 0.046, 1.0, 1.0), (-0.42, 0.20, 0.034, 1.1, 0.8), (0.50, 0.38, 0.040, 1.15, 0.9), (0.62, 0.30, 0.030, 0.9, 1.0),
                            (-0.38, 0.74, 0.052, 1.25, 0.85), (-0.16, 0.66, 0.036, 1.0, 1.0)):      # lądy
        cz.append(kula(S, ma(u, v, 0.002), r, "m", skala=(sx, sy, 0.26), segm=7, n=3, bez_decymacji=True))
    szlak = [(-0.20, 0.13), (0.10, 0.10), (0.32, 0.16), (0.36, 0.28), (0.12, 0.40), (-0.22, 0.42), (-0.50, 0.50), (-0.05, 0.86), (0.25, 0.82), (0.50, 0.70), (0.62, 0.56)]
    for i, (p, q) in enumerate(zip(szlak, szlak[1:])):
        if i == 6:
            continue
        a, b = (ma(p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e, 0.004) for e in (0.18, 0.72))
        cz.append(loft(S, [a, b], 0.009, 0.009, "sd", n=2.0, segm=4, szer=NM, konce=("szpic", "szpic"), bez_decymacji=True))
    # luneta: metalowy uchwyt na pasie i korpus skosem, soczewka w dół do przodu
    xl = 0.560
    p, q = pas(xl, Y0 - 0.020, 0.022), pas(xl, Y1 + 0.014, 0.022)
    cz.append(loft(S, [p, q], 0.040, 0.030, "x", n=4.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [120, 240], "ton": "xj"}, {"kat": [0, 60], "ton": "xd"}]))
    zl = pas(xl)[2]
    C = (0.600, 0.560, zl + 0.125)                                           # środek obejmy lunety
    D = _jedn((-0.80, -0.50, 0.34))                                         # ku soczewce
    cz.append(GL.uszko(S, (xl + 0.01, Y0 - 0.035, zl + 0.045), 0.040, 0.014, "x", os_="x", ile=9, segm=4))
    szl = _jedn(_il(D, (0, 1, 0)))
    kr = lambda e, r0: (_dod(C, D, e), r0)                                 # noqa: E731
    for (st, ton, j, d) in (([(-0.300, 0.050), (-0.292, 0.062), (-0.262, 0.062), (-0.254, 0.050)], "z", "zj", "zd"), ([(-0.262, 0.044), (-0.150, 0.046)], "q", "qj", "qd"),
                            ([(-0.168, 0.052), (-0.160, 0.066), (-0.128, 0.066), (-0.120, 0.056)], "z", "zj", "zd"), ([(-0.130, 0.060), (0.110, 0.074)], "q", "qj", "qd"),
                            ([(-0.040, 0.068), (-0.034, 0.080), (0.004, 0.082), (0.010, 0.070)], "x", "xj", "xd"),
                            ([(0.095, 0.078), (0.105, 0.094), (0.200, 0.108), (0.222, 0.108), (0.226, 0.088)], "z", "zj", "zd")):
        pp = [kr(e, r0) for e, r0 in st]
        cz.append(loft(S, [x[0] for x in pp], [x[1] for x in pp], [x[1] for x in pp], ton, n=2.0, segm=12, szer=szl, konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"ny": [0.55, 1.01], "ton": j}, {"ny": [-1.01, -0.4], "ton": d}]))
    s0 = _dod(C, D, 0.216)
    cz.append(loft(SO, [s0, _dod(s0, D, 0.016), _dod(s0, D, 0.026)], [0.084, 0.080, 0.050], [0.084, 0.080, 0.050], "n", n=2.0, segm=12, szer=szl, konce=("szpic", "szpic"), bez_decymacji=True))
    return K_.rzecz("pas", "Pas z Mapą Skarbu i Lunetą", "Whiskerbeard's Treasure Belt", _pole(3), {S: _s("LowerTorso", 2600), SO: _s("LowerTorso", 80, MORSKI)}, cz,
                    {"Efekt_Iskry": _dod(C, D, 0.30)}, {SO: {"neon": MORSKI, "puls": 0.6}}, "puls,pryzmat", okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI, glowna=S)


# --------------------------------------------------------------------------- buty
def kapitan_buty():
    """Wysokie buty: morski wywijany mankiet ze złotym brzegiem i klinem na zewnątrz, zmarszczona brązowa cholewa, morski pasek
    ze złotą klamrą na podbiciu, okrągły nosek, ciemna podeszwa z obcasem."""
    SG, SS = "But_Golen", "But_Stopa"
    G = OslonaX(BX, Y=[0.13, 0.20, 0.25, 0.30, 0.36, 0.44], A=[0.285, 0.272, 0.285, 0.270, 0.280, 0.285], B=[0.285, 0.272, 0.285, 0.270, 0.280, 0.285], C=[0.0] * 6, N=[2.8] * 6, ile=9)
    cz = [G.bryla(SG, "s", [{"y": [0.185, 0.215], "ton": "sd"}, {"y": [0.285, 0.315], "ton": "sd"}, {"kat": [215, 245], "ton": "sj"}, {"ny": [-1.01, -0.6], "ton": "sc"}], segm=16,
                  konce=("szpic", "szpic"))]
    cz.append(loft(SG, [(BX, y, 0) for y in (0.335, 0.350, 0.520, 0.560, 0.566)], [0.335, 0.366, 0.340, 0.318, 0.275], [0.335, 0.366, 0.340, 0.318, 0.275], "t", n=2.5, segm=20,
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"y": [0.52, 0.562], "ton": "tj"}, {"ny": [0.75, 1.01], "ton": "c"}, {"kat": [0, 54], "ton": "td"}, {"kat": [126, 180], "ton": "td"},
                                                                       {"kat": [234, 252], "ton": "tj"}, {"ny": [-1.01, -0.6], "ton": "td"}]))
    klin = lambda k: 0.125 * max(max(0.0, 1.0 - abs(k - 0.0) / 26.0), max(0.0, 1.0 - abs(abs(k) - 180.0) / 26.0))                              # noqa: E731
    cz.append(obrecz_xz(SG, (BX, 0.348, 0), 0.362, 0.362, 0.032, ZL, ile=29, segm=5, fala=klin))
    for zn in (1, -1):                                                       # w klinie widać cholewę
        cz.append(loft(SG, [(BX + 0.352 * zn, y, 0) for y in (0.325, 0.38, 0.45)], [0.115, 0.070, 0.006], 0.022, "sd", n=3.0, segm=6, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True))
    # stopa
    cz.append(loft(SS, [(BX, y, 0.250) for y in (0.0, 0.016, 0.066, 0.082)], [0.290, 0.312, 0.312, 0.296], [0.522, 0.544, 0.544, 0.526], "sd", n=2.7, segm=22, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "s"}, {"ny": [-1.01, -0.4], "ton": "sc"}]))
    cz.append(loft(SS, [(BX, y, -0.160) for y in (0.0, 0.012, 0.085, 0.10)], [0.245, 0.262, 0.262, 0.24], [0.125, 0.142, 0.142, 0.12], "sc", n=3.0, segm=12, konce=("szpic", "szpic"),
                   bez_decymacji=True))
    cz.append(loft(SS, [(BX, 0.14, -0.215), (BX, 0.160, -0.12), (BX, 0.175, 0.08), (BX, 0.178, 0.28), (BX, 0.160, 0.46)], [0.20, 0.272, 0.290, 0.290, 0.27], [0.06, 0.095, 0.135, 0.130, 0.110], "s",
                   n=2.6, segm=14, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.6, 1.01], "ton": "sj"}, {"ny": [-1.01, -0.5], "ton": "sd"}]))
    sr, sk = (BX, 0.160, 0.470), (1.0, 0.60, 0.98)
    cz.append(kula(SS, sr, 0.308, "s", skala=sk, segm=16, n=9, bez_decymacji=True, tony=[{"ny": [-1.01, -0.05], "ton": "sd"}]))
    cz.append(polysk(SS, sr, 0.308, sk, (0.0, 0.92, -0.40), 90, 0.012, "sd"))
    # pasek przez podbicie i klamra (przed mankietem, żeby było ją widać z przodu)
    pts = []
    for i in range(11):
        k = math.radians(-6 + 192 * i / 10.0)
        c, s_ = math.cos(k), math.sin(k)
        pts.append((BX + 0.322 * math.copysign(abs(c) ** 0.72, c), 0.120 + 0.218 * math.copysign(abs(s_) ** 0.8, s_), 0.235 + 0.315 * max(0.0, s_) ** 1.3))
    cz.append(loft(SS, pts, 0.080, 0.028, "t", n=3.2, segm=8, szer=(0, 0.35, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [0, 45], "ton": "td"}, {"kat": [135, 180], "ton": "tj"}]))
    cz += klamra(SS, (BX, 0.348, 0.565), (0, 0.86, 0.51), (0, 0.51, -0.86), 0.165, 0.112, 0.036, ZL, wnetrze="t")
    return K_.rzecz("buty", "Buty Kapitana z Klamrą", "Whiskerbeard's Buckle Boots", _pole(4), {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 1500, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl,pryzmat", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kapitan():
    return K_.zestaw("Wojownik", [kapitan_helm(), kapitan_klata(), kapitan_rekawice(), kapitan_pas(), kapitan_buty()])


# =========================================================================== KOSMOKOT (Zwiadowca)
# Bańka z otwartym przodem w koralowej ramie, granatowy pas przez wierzch, miętowe kopułki na uszy, nauszniki i dwie
# antenki ze świecącymi gwiazdkami; biały kombinezon z miętowym panelem (świeci linia ekranu) i rakietą na plecach; pas z planetą;
# granatowe buty z koralową podeszwą. Nad hełmem krążą planeta z pierścieniem i mały księżyc. Broń: Łuk Półksiężyca —
# w klipach z łukiem omija środek głowy o 1,54 studa.
PC = {"w": "E4E8F2", "wj": "FFFFFF", "wd": "B7B4D0",                                                         # biel kombinezonu
      "a": "45568C", "aj": "7487BE", "ad": "2E3862",                                                         # granat
      "m": "8FE0BE", "mj": "CDF7E6", "md": "5CAF93",                                                         # mięta
      "o": "FB7E68", "oj": "FFB7A2", "od": "C8574F",                                                         # koral
      "g": "A9B0C2", "gj": "D6DBE6", "gd": "747C95",                                                         # metal
      "c": "A6ABC0", "cd": "7E839E", "e": "26305A",                                                          # wnętrze hełmu, ekran
      "p": "9C97CC", "pj": "CBC8EC", "pd": "6E69A4", "y": "FFC95E", "u": "5CAF93", "n": "8CFFD2"}
C_K = ZestawU("unique_kosmokot", "Kosmokot", "zwiadowca", GL._arkusz("unique_kosmokot"), PC, "8CFFD2", "FFB3A1", uszy="m")
KORAL, MIETA, GRANAT, BIEL = ("o", "oj", "od"), ("m", "mj", "md"), ("a", "aj", "ad"), ("w", "wj", "wd")
MIETOWY = "8CFFD2"
YB, AB, BB_, ZB = 2.94, 1.50, 0.88, 1.18                                     # bańka: środek y i półosie x, y, z


def _kb(z):
    """Zwężenie przekroju bańki na głębokości z."""
    return (1.0 - min(0.999, abs(z) / ZB) ** 2.4) ** (1.0 / 2.4)


def _gladko(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _przekroj_banki(z):
    """(a, b, środek y, wykładnik) przekroju bańki na głębokości z. Tył i boki to wysoko osadzona kula (w skoku łapy idą tuż
    przy policzkach, na wysokości 1,9–2,5), przód jest niżej i wyższy, żeby rama objęła pyszczek i wąsy. Od z = 0,35 środek
    przekroju stoi w miejscu: przekroje są pionowe, więc przód skorupy jest równy.
    Karol 22.12 (zadanie: drobne poprawki Gór): przód jest prawie tak szeroki jak środek (+0,24) i bardziej prostokątny, bo końce
    wąsów (x do 1,17 przy y 2,12–2,48, z 0,78 — wszystkie rasy) wychodziły na zewnątrz skorupy."""
    k = _kb(z)
    return AB * k + 0.24 * _gladko((z - 0.42) / 0.36), (BB_ + 0.18 * _gladko((z - 0.45) / 0.43)) * k, YB - 0.11 * _gladko(z / 0.35), \
        2.2 + 1.7 * _gladko((z - 0.20) / 0.60)


def _banka(kat, z, wys=0.0):
    """Punkt na bańce: kat 0 = lewa strona kota, 90 = góra."""
    c, s_ = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    a, b, y, n = _przekroj_banki(z)
    return (math.copysign(abs(c) ** (2.0 / n), c) * (a + wys), y + math.copysign(abs(s_) ** (2.0 / n), s_) * (b + wys), z)


def _pierscien(S, c, os_, R, szer, gr, tony, ile=25):
    """Płaski pierścień planety: oś `os_`, promień R, półszerokość `szer` w płaszczyźnie pierścienia."""
    N = _jedn(os_)
    U = _jedn(_il(N, (0.0, 0.0, 1.0)))
    V = _il(N, U)
    pts = [_dod(_dod(c, U, R * math.cos(2 * math.pi * i / (ile - 1.0))), V, R * math.sin(2 * math.pi * i / (ile - 1.0))) for i in range(ile)]
    ton, j, d = tony
    return loft(S, pts, gr, szer, ton, n=2.6, segm=6, szer=N, konce=("szpic", "szpic"), bez_decymacji=True,
                tony=[{"n": list(N) + [0.75], "ton": j}, {"n": [-v for v in N] + [0.5], "ton": d}])


def kosmokot_helm():
    S, SG, SP, SK = "Helm", "Swiec_Gwiazdki", "Planeta", "Ksiezyc"
    JB = {"n": [-0.35, 0.80, 0.45, 0.90], "ton": "wj"}
    # jedna ciągła skorupa: zewnątrz od tyłu do przodu, przez brzeg i z powrotem w głąb do ścianki za twarzą. W drodze powrotnej
    # kierunek ścieżki się odwraca, a z nim oś grubości, stąd ujemne b.
    zz = (-1.165, -1.12, -1.00, -0.78, -0.48, -0.15, 0.10, 0.36, 0.60, 0.88)
    zw, gs = (0.80, 0.62, 0.42), 0.075
    Q, QW = [_przekroj_banki(z) for z in zz], [_przekroj_banki(z) for z in zw]
    P = [(0, q[2], z) for q, z in zip(Q, zz)]
    L1 = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
    tw = L1 / (L1 + zz[-1] - zw[-1]) - 0.004
    cz = [loft(S, P + [(0, Q[-1][2], z) for z in zw], [q[0] for q in Q] + [q[0] - gs for q in QW], [q[1] for q in Q] + [gs - q[1] for q in QW], "w",
               n=[q[3] for q in Q + QW], segm=32, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"kat": [214, 326], "bez_konca": True, "ton": "wd"}, JB, {"t": [tw, 1.01], "ton": "c"}, {"t": [tw, 1.01], "kat": [214, 326], "bez_konca": True, "ton": "wd"}])]
    zf = lambda f: 0.84 + 0.08 * abs(math.sin(math.radians(f))) ** 1.5                                                    # noqa: E731
    r = [_banka(360.0 * i / 30.0 - 90.0, zf(360.0 * i / 30.0 - 90.0), -0.040) for i in range(31)]
    cz.append(loft(S, r, 0.088, 0.100, "o", n=2.2, segm=8, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.55], "ton": "od"}]))
    for i0, i1 in ((17, 22), (9, 11)):                                       # smugi połysku na ramie (lewa góra i prawa góra, jak na ikonie)
        q = [_dod(r[i], _jedn((r[i][0] * 0.35, (r[i][1] - YB) * 0.75, 0.75)), 0.088) for i in range(i0, i1 + 1)]
        w = [0.008] + [0.024] * (len(q) - 2) + [0.008]
        cz.append(loft(S, q, w, 0.012, "oj", n=2.0, segm=5, szer=(0, 0, 1), konce=("szpic", "szpic"), ile=2 * len(q), bez_decymacji=True))
    # osłona czoła pod wierzchem bańki (wnętrze)
    cz.append(loft(S, [(0, 3.275, 0.30), (0, 3.275, 0.80)], 0.96, 0.200, "c", n=4.0, segm=14, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.5], "ton": "cd"}]))
    # granatowy pas przez wierzch
    def brzeg(zn, wys):                                                    # wierzch (1) i spód (−1) skorupy w płaszczyźnie środka, od przodu do tyłu
        o = []
        for i in range(len(P) - 1, -1, -1):
            T = _jedn(_rozn(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)]))
            o.append((0, P[i][1] + T[2] * (Q[i][1] * zn + wys * zn), P[i][2] - T[1] * (Q[i][1] * zn + wys * zn)))
        return o
    ps = brzeg(1, 0.004) + brzeg(-1, 0.004)[::-1][1:5]
    cz.append(loft(S, ps, [0.25] + [0.285] * 3 + [0.30] * (len(ps) - 7) + [0.27, 0.26, 0.24], 0.034, "a", n=5.0, segm=8, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"t": [0.62, 1.01], "ton": "ad"}]))
    g3 = brzeg(1, 0.036)
    for x0, x1, u, sz in ((-0.14, 0.10, 0.35, 0.030), (0.155, 0.195, 0.42, 0.026)):                       # połysk na pasie
        g_ = _mies(g3[1], g3[2], u)
        cz.append(loft(S, [(x, g_[1], g_[2]) for x in (x0, (x0 + x1) / 2.0, x1)], [sz * 0.5, sz, sz * 0.5], 0.010, "aj", n=2.0, segm=5,
                       szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True))
    # miętowe kopułki na uszy
    KU = [(0.800, 3.34, -0.12), (0.850, 3.62, -0.13), (0.935, 3.93, -0.15), (1.010, 4.15, -0.17), (1.045, 4.24, -0.18)]
    KA, KB_ = [0.510, 0.515, 0.360, 0.165, 0.055], [0.505, 0.505, 0.355, 0.155, 0.055]
    cz += para(loft(S, KU, KA, KB_, "m", n=2.6, segm=18, ile=9, konce=("szpic", "kopula"), kopula=0.6, bez_decymacji=True, tony=[{"kat": [20, 140], "ton": "md"}]))
    for zn in (1, -1):
        for k, t0, t1, sz in ((112, 1.0, 2.35, 0.034), (112, 0.62, 0.80, 0.028)):
            q = []
            for i in range(6):
                t = t0 + (t1 - t0) * i / 5.0
                j = min(3, int(t))
                c, aa_, bb_ = _mies(KU[j], KU[j + 1], t - j), KA[j] + (KA[j + 1] - KA[j]) * (t - j), KB_[j] + (KB_[j + 1] - KB_[j]) * (t - j)
                ck, sk_ = math.cos(math.radians(k)), math.sin(math.radians(k))
                q.append((c[0] * zn + math.copysign(abs(ck) ** (2 / 2.6), ck) * (aa_ + 0.012), c[1], c[2] + abs(sk_) ** (2 / 2.6) * (bb_ + 0.018)))
            cz.append(loft(S, q, [sz * 0.25, sz * 0.9, sz, sz, sz * 0.8, sz * 0.25], 0.014, "mj", n=2.0, segm=5, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True))

    # nauszniki: koralowy krążek i miętowa kopułka
    def obr(prof, ton, tony):
        return loft(S, [(x, 2.88, 0.0) for x, _r in prof], [q for _x, q in prof], [q for _x, q in prof], ton, n=2.0, segm=16, szer=(0, 1, 0), konce=("szpic", "szpic"),
                    bez_decymacji=True, tony=tony)
    cz += para([obr([(1.37, 0.355), (1.40, 0.395), (1.51, 0.395), (1.545, 0.350)], "o", [{"ny": [0.55, 1.01], "ton": "oj"}, {"ny": [-1.01, -0.4], "ton": "od"}]),
                obr([(1.52, 0.275), (1.585, 0.262), (1.632, 0.205), (1.658, 0.110)], "m", [{"n": [0.55, 0.62, 0.55, 0.88], "ton": "mj"}, {"ny": [-1.01, -0.45], "ton": "md"}])])
    # antenki; gwiazdki świecą
    for zn in (1, -1):
        cz.append(loft(S, [(x * zn, y, z) for x, y, z in ((0.420, 3.70, 0.16), (0.445, 3.96, 0.19), (0.535, 4.20, 0.21), (0.660, 4.38, 0.22))], [0.046, 0.034, 0.030, 0.028],
                       [0.046, 0.034, 0.030, 0.028], "gj", n=2.0, segm=6, ile=6, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"n": [0.7 * zn, -0.5, 0, 0.45], "ton": "g"}]))
        cz += gwiazdka(SG, (0.700 * zn, 4.505, 0.225), (0.10 * zn, 0.05, 1.0), (0.22 * zn, 1.0, 0.0), 0.205, 0.066, "n", "n")
    # koralowy kołnierz bańki, z tyłu wyższy
    KN = [{"ny": [0.55, 1.01], "ton": "oj"}, {"ny": [-1.01, -0.3], "ton": "od"}]
    cz.append(loft(S, [(0, y, 0) for y in (1.845, 1.865, 2.000, 2.040)], [1.050, 1.095, 1.080, 1.02], [1.02, 1.07, 1.045, 0.98], "o", n=3.8, segm=24, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=KN))
    cz.append(loft(S, [(0, y, -0.18) for y in (1.90, 2.10, 2.30, 2.46)], [0.985, 0.980, 0.975, 0.965], [0.71, 0.705, 0.70, 0.69], "o", n=6.0, segm=20, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [20, 160], "bez_konca": True, "ton": "od"}]))
    # planeta z pierścieniem i mały księżyc krążą nad hełmem w przeciwne strony
    P0, KS0 = (0.0, 5.02, -0.05), (0.0, 5.06, -0.05)
    c1, _st, _rad, os1 = ZU._okrag(P0, 9.0, 1.02, 200)
    cz.append(kula(SP, c1, 0.175, "p", segm=12, n=7, bez_decymacji=True, tony=[{"ny": [0.45, 1.01], "ton": "pj"}, {"ny": [-1.01, -0.35], "ton": "pd"}]))
    cz.append(_pierscien(SP, c1, (0.32, 1.0, 0.22), 0.285, 0.062, 0.016, KORAL))
    os2 = _jedn((-0.16, 0.98, 0.10))
    e = _jedn(_il(os2, (0.0, 0.0, 1.0)))
    c2 = _dod(KS0, e, 0.50)
    cz.append(kula(SK, c2, 0.105, "m", segm=9, n=5, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "mj"}, {"ny": [-1.01, -0.4], "ton": "md"}]))
    return C_K.rzecz("helm", "Bańka Kosmokota", "Cosmo Bubble Helmet", _pole(0),
                     {S: _s("Head", 5200), SG: _s("Head", 420, MIETOWY), SP: dict(_s("Head", 460), ruch=ZG.ruch(P0, os1, predkosc=38.0)),
                      SK: dict(_s("Head", 120), ruch=ZG.ruch(KS0, os2, predkosc=-85.0))}, cz, {"Efekt_Iskry": (0.0, 4.45, 0.2)},
                     {SG: {"neon": MIETOWY, "puls": 0.8, "migotanie": True}, SP: {"ruch": "planeta z pierścieniem krąży nad hełmem, 38°/s"},
                      SK: {"ruch": "mały księżyc krąży w przeciwną stronę, 85°/s"}}, "puls,aura,pryzmat", glowna=S, uszy={"kolor": PC["m"], "srodek": PC["u"]},
                     okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def _pasek(S, O, kk, wys, a, b, tony, segm=8, n=3.2, ile=0):
    """Pasek opleciony na bryle O: kk = [(kąt, y)…] (0 = lewy bok kota, 90 = tył, 270 = przód; kąt może przekraczać 360)."""
    ton, j, d = tony
    wys = wys if isinstance(wys, list) else [wys] * len(kk)
    return loft(S, [O.punkt(k % 360.0, y, w) for (k, y), w in zip(kk, wys)], a, b, ton, n=n, segm=segm, szer=(0, 1, 0), konce=("szpic", "szpic"), ile=ile, bez_decymacji=True,
                tony=[{"ny": [0.5, 1.01], "ton": j}, {"ny": [-1.01, -0.5], "ton": d}])


def kosmokot_klata():
    S, SD, SN, SG, SR, SE = "Klata", "Kombinezon_Dol", "Naramiennik", "Rekaw_Gora", "Rekaw", "Swiec_Ekran"
    O = Oslona(Y=[0.86, 0.94, 1.15, 1.42, 1.66, 1.80, 1.88], A=[0.815, 0.825, 0.828, 0.843, 0.835, 0.790, 0.70], B=[0.715, 0.730, 0.728, 0.738, 0.725, 0.680, 0.58], C=[0.0] * 7,
               N=[5.0, 4.8, 4.2, 4.2, 4.0, 3.6, 3.2], ile=9)
    cz = [O.bryla(S, "w", [{"y": [0.85, 1.05], "ton": "wd"}, {"n": [-0.45, 0.25, 0.86, 0.93], "ton": "wj"}, {"ny": [0.6, 1.01], "ton": "ad"}], segm=26, konce=("szpic", "szpic"))]
    # granatowy kołnierz pod bańką
    cz.append(loft(S, [(0, y, 0) for y in (1.700, 1.715, 1.810, 1.850)], [0.835, 0.875, 0.865, 0.80], [0.725, 0.765, 0.755, 0.69], "a", n=3.6, segm=24, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"n": [0, 0.75, 0.6, 0.75], "ton": "aj"}, {"ny": [-1.01, -0.4], "ton": "ad"}]))
    # podwójny granatowy pas środkiem
    for x in (-0.048, 0.048):
        for y0, y1 in ((1.71, 1.56), (1.21, 0.87)):
            cz.append(loft(S, [_przod(O, x, y0 + (y1 - y0) * i / 2.0, 0.004) for i in range(3)], 0.032, 0.020, "a", n=3.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True,
                           tony=[{"kat": [120, 180], "ton": "aj"}]))
    # szelki: od kołnierza do górnych rogów panelu i od dolnych rogów dookoła do rakiety
    for zn in (1, -1):
        kk = [(270.0 + 23.0 * zn, 1.735), (270.0 + 16.0 * zn, 1.660), (270.0 + 9.5 * zn, 1.575), (270.0 + 5.5 * zn, 1.500)]
        cz.append(loft(S, [O.punkt(k, y, 0.022) for k, y in kk], 0.066, 0.038, "a", n=3.0, segm=7, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"n": [-0.5, 0.2, 0.8, 0.86], "ton": "aj"}]))
        kk = [(270.0 + 5.5 * zn, 1.290), (270.0 + 10.0 * zn, 1.225), (270.0 + 17.0 * zn, 1.170), (270.0 + 28.0 * zn, 1.130), (270.0 + 42.0 * zn, 1.110), (270.0 + 60.0 * zn, 1.110),
              (270.0 + 90.0 * zn, 1.130), (270.0 + 120.0 * zn, 1.165), (270.0 + 142.0 * zn, 1.200), (270.0 + 160.0 * zn, 1.235), (270.0 + 175.0 * zn, 1.265)]
        cz.append(_pasek(S, O, kk, [0.024] * 5 + [0.020, 0.014] + [0.006] * 4, 0.066, [0.038] * 6 + [0.034] + [0.028] * 4, GRANAT, segm=7))
        kk = [(270.0 + 158.0 * zn, 1.76), (270.0 + 166.0 * zn, 1.62), (270.0 + 174.0 * zn, 1.42)]                                     # szelki na plecach
        cz.append(loft(S, [O.punkt(k % 360.0, y, 0.020) for k, y in kk], 0.066, 0.036, "a", n=3.0, segm=6, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True))
    # pierścienie otworów na ramiona
    for zn in (1, -1):
        pts = [((0.850 + 0.02 * math.sin(2 * math.pi * i / 18.0)) * zn, 1.590 + 0.325 * math.sin(2 * math.pi * i / 18.0), 0.325 * math.cos(2 * math.pi * i / 18.0)) for i in range(19)]
        cz.append(loft(S, pts, 0.085, 0.080, "a", n=2.2, segm=7, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"n": [0, 0.8, 0.6, 0.80], "ton": "aj"}, {"ny": [-1.01, -0.55], "ton": "ad"}]))
    # miętowy panel: skrzynka, ekran ze świecącą linią, guziki
    yp = 1.395
    cz.append(loft(S, [(0, yp, z) for z in (0.70, 0.835, 0.862, 0.872)], [0.335, 0.342, 0.330, 0.310], [0.218, 0.226, 0.214, 0.194], "m", n=7.0, segm=16, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"n": [0, 0.9, 0.2, 0.55], "ton": "mj"}, {"ny": [-1.01, -0.4], "ton": "md"}, {"n": [0, 0.1, 1, 0.97], "ton": "m"}]))
    ze = 0.872
    cz.append(loft(S, [(-0.090, yp + 0.065, ze - 0.02), (-0.090, yp + 0.065, ze + 0.012), (-0.090, yp + 0.065, ze + 0.016)], [0.178, 0.178, 0.165], [0.096, 0.096, 0.083], "e", n=6.0, segm=12,
                   szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"n": [0, 1, 0, 0.5], "ton": "ad"}]))
    linia = [(-0.232, 0.0), (-0.172, 0.0), (-0.150, 0.022), (-0.126, -0.046), (-0.096, 0.062), (-0.070, -0.028), (-0.046, 0.016), (-0.022, 0.0), (0.052, 0.0)]
    cz.append(loft(SE, [(x, yp + 0.065 + y, ze + 0.021) for x, y in linia], 0.0125, 0.009, "n", n=2.0, segm=5, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True))
    for x, y, r, t in ((0.205, 0.128, 0.042, KORAL), (0.205, 0.020, 0.042, ("y", "wj", "y")), (0.205, -0.088, 0.042, GRANAT), (-0.215, -0.115, 0.054, KORAL)):
        cz.append(guzik(S, (x, yp + y, ze + 0.006), (0, 0, 1), r, t, plaski=0.75))
    for x, t in ((-0.090, "aj"), (0.035, "o")):
        cz.append(loft(S, [(x - 0.038, yp - 0.120, ze + 0.004), (x + 0.038, yp - 0.120, ze + 0.004)], 0.024, 0.018, t, n=4.0, segm=5, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True))
    # --- rakieta na plecach: wspornik, korpus, koralowa obręcz, miętowy nos, dysza, stateczniki
    zr = -1.105
    cz.append(loft(S, [(0, 1.27, -0.66), (0, 1.27, -0.90)], 0.225, 0.270, "g", n=5.0, segm=10, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.5, 1.01], "ton": "gj"}]))

    def ob(prof, ton, tony, segm=16):
        return {"typ": "obrot", "siatka": S, "profil": prof, "srodek": [0.0, 0.0, zr], "segm": segm, "ton": ton, "tony": tony, "bez_decymacji": True}
    cz.append(ob([[0.001, 0.80], [0.215, 0.80], [0.265, 0.88], [0.305, 1.05], [0.315, 1.24], [0.300, 1.42], [0.278, 1.53]], "w",
                 [{"n": [0.75, -0.1, -0.3, 0.72], "ton": "wd"}, {"n": [-0.70, 0.1, -0.70, 0.93], "ton": "wj"}]))
    cz.append(ob([[0.275, 1.50], [0.305, 1.515], [0.300, 1.585], [0.262, 1.60]], "o", [{"ny": [0.4, 1.01], "ton": "oj"}, {"ny": [-1.01, -0.4], "ton": "od"}]))
    cz.append(ob([[0.268, 1.59], [0.248, 1.70], [0.200, 1.82], [0.128, 1.93], [0.055, 2.005], [0.001, 2.03]], "m",
                 [{"n": [0.75, 0.1, -0.3, 0.72], "ton": "md"}, {"n": [-0.60, 0.45, -0.66, 0.93], "ton": "mj"}]))
    cz.append(ob([[0.001, 0.70], [0.150, 0.66], [0.215, 0.625], [0.238, 0.640], [0.185, 0.76], [0.150, 0.815], [0.001, 0.82]], "a",
                 [{"ny": [-1.01, -0.35], "ton": "cd"}, {"n": [-0.70, 0.2, -0.70, 0.90], "ton": "aj"}]))
    for zn in (1, -1):
        d = (0.80 * zn, 0.0, -0.60)
        q = [_dod((0, y, zr), d, r) for r, y in ((0.255, 1.090), (0.385, 1.020), (0.480, 0.920), (0.520, 0.860))]
        cz.append(loft(S, q, [0.215, 0.185, 0.135, 0.085], [0.050, 0.046, 0.038, 0.028], "o", n=3.4, segm=8, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"ny": [0.45, 1.01], "ton": "oj"}, {"ny": [-1.01, -0.3], "ton": "od"}, {"t": [0.72, 1.01], "ton": "od"}]))
    # --- dół kombinezonu z granatowym rąbkiem
    CZ = -0.008
    cz.append(loft(SD, [(0, y, CZ) for y in (0.46, 0.60, 0.78, 0.92)], [0.820, 0.818, 0.808, 0.785], [0.718, 0.722, 0.712, 0.68], "w", n=5.0, segm=22, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"y": [0.45, 0.60], "ton": "wd"}]))
    cz.append(loft(SD, [(0, y, CZ) for y in (0.430, 0.445, 0.530, 0.545)], [0.815, 0.856, 0.856, 0.825], [0.712, 0.752, 0.752, 0.722], "a", n=4.6, segm=22, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"ny": [0.5, 1.01], "ton": "aj"}, {"ny": [-1.01, -0.5], "ton": "ad"}]))
    for x in (-0.048, 0.048):
        cz.append(loft(SD, [(x, 0.90, 0.700), (x, 0.70, 0.716), (x, 0.52, 0.722)], 0.032, 0.020, "a", n=3.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True))
    # --- naramiennik: pękata biała poducha z miętowym pasem
    cz.append(loft(SN, [(0.640, 1.660, 0), (0.760, 1.690, 0), (0.940, 1.700, 0), (1.130, 1.680, 0), (1.290, 1.630, 0), (1.360, 1.590, 0)], [0.30, 0.345, 0.375, 0.365, 0.275, 0.13],
                   [0.24, 0.260, 0.275, 0.265, 0.205, 0.10], "w", n=2.3, segm=16, ile=8, szer=(0, 0, 1), konce=("szpic", "kopula"), kopula=0.5, bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.25], "ton": "wd"}, {"n": [0.35, 0.88, 0.30, 0.95], "ton": "wj"}]))
    cz.append(loft(SN, [(1.055, 1.690, 0), (1.070, 1.690, 0), (1.150, 1.677, 0), (1.165, 1.674, 0)], [0.372, 0.392, 0.378, 0.350], [0.272, 0.292, 0.280, 0.255], "m", n=2.3, segm=16,
                   szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.75, 1.01], "ton": "mj"}, {"ny": [-1.01, -0.2], "ton": "md"}]))
    # --- rękawy: białe, z miękkimi fałdami i granatową opaską
    G = OslonaX(0.86, Y=[1.38, 1.44, 1.50, 1.58, 1.72, 1.84], A=[0.325, 0.345, 0.325, 0.345, 0.335, 0.26], B=[0.325, 0.345, 0.325, 0.345, 0.335, 0.26], C=[0.0] * 6, N=[2.6] * 6, ile=6)
    cz.append(G.bryla(SG, "w", [{"ny": [-1.01, -0.3], "ton": "wd"}], segm=14, konce=("szpic", "szpic")))
    L = OslonaX(0.86, Y=[1.05, 1.13, 1.20, 1.28, 1.36, 1.43, 1.50], A=[0.290, 0.335, 0.315, 0.345, 0.320, 0.335, 0.27], B=[0.290, 0.335, 0.315, 0.345, 0.320, 0.335, 0.27], C=[0.0] * 7,
                N=[2.6] * 7, ile=7)
    cz.append(L.bryla(SR, "w", [{"ny": [-1.01, -0.3], "ton": "wd"}, {"y": [1.20, 1.36], "ton": "a"}, {"y": [1.28, 1.36], "ton": "aj"}], segm=14, konce=("szpic", "szpic")))
    return C_K.rzecz("klata", "Kombinezon Kosmokota z Rakietą", "Cosmo Rocket Suit", _pole(1),
                     {S: _s("UpperTorso", 5000), SD: _s("LowerTorso", 700), SN: _s("LeftUpperArm", 480, para="y180"), SG: _s("LeftUpperArm", 220, para="x"),
                      SR: _s("LeftLowerArm", 260, para="x"), SE: _s("UpperTorso", 110, MIETOWY)}, cz, {"Efekt_Iskry": (0.0, 1.40, 1.0)},
                     {SE: {"neon": MIETOWY, "puls": 1.2}}, "puls,aura,pryzmat", zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, glowna=S,
                     przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


def kosmokot_rekawice():
    """Grube białe rękawice: miętowe czubki palców i panel na grzbiecie, miętowa obręcz, biały mankiet z miętowym brzegiem."""
    S = "Rekawica"
    cz = [loft(S, [(RX, y, 0.0) for y in (0.58, 0.67, 0.80, 0.94, 1.04, 1.10)], [0.23, 0.325, 0.355, 0.340, 0.310, 0.27], [0.23, 0.315, 0.345, 0.335, 0.310, 0.27], "w", n=2.4, segm=18,
               ile=8, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"y": [0.5, 0.68], "ton": "wd"}, {"ny": [-1.01, -0.6], "ton": "wd"}])]
    for dx, r, y, z in ((-0.205, 0.142, 0.690, 0.200), (0.0, 0.154, 0.665, 0.235), (0.205, 0.142, 0.690, 0.200)):
        p, sk = (RX + dx, y, z), (0.98, 1.36, 1.05)
        cz.append(kula(S, p, r, "w", skala=sk, segm=12, n=8, bez_decymacji=True, tony=[{"y": [0.0, y - 0.035], "ton": "m"}, {"ny": [-1.01, -0.72], "ton": "md"}]))
        cz.append(polysk(S, p, r, sk, (-0.40, -0.62, 1.0), 44, 0.018, "mj", ile=4))
    for zn in (1, -1):
        p = (RX + 0.335 * zn, 0.82, 0.07)
        cz.append(kula(S, p, 0.130, "w", skala=(0.78, 1.15, 1.0), segm=10, n=6, bez_decymacji=True, tony=[{"y": [0.0, 0.80], "ton": "m"}, {"ny": [-1.01, -0.72], "ton": "md"}]))
    for zn in (1, -1):                                                       # panel na grzbiecie (przód i tył — siatka wspólna dla obu łap)
        cz.append(loft(S, [(RX - 0.160, 0.895, 0.338 * zn), (RX + 0.160, 0.895, 0.338 * zn)], 0.074, 0.036, "m", n=5.0, segm=8, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"ny": [0.4, 1.01], "ton": "mj"}, {"ny": [-1.01, -0.4], "ton": "md"}]))
    cz.append(loft(S, [(RX, y, 0) for y in (1.02, 1.04, 1.195, 1.215)], [0.330, 0.352, 0.400, 0.380], [0.330, 0.352, 0.400, 0.380], "w", n=2.3, segm=18, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [250, 290], "ton": "wj"}, {"kat": [0, 60], "ton": "wd"}, {"ny": [0.6, 1.01], "ton": "ad"}]))
    cz.append(obrecz_xz(S, (RX, 1.010, 0), 0.352, 0.352, 0.062, MIETA, ile=19, segm=7, r2=0.054))
    cz.append(obrecz_xz(S, (RX, 1.190, 0), 0.396, 0.396, 0.042, MIETA, ile=19, segm=6))
    return C_K.rzecz("rekawice", "Rękawice Kosmokota", "Cosmo Gloves", _pole(2), {S: _s("LeftHand", 2300, para="x")}, cz, {"Efekt_Iskry": (RX, 0.88, 0.5)}, {}, "pryzmat",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def kosmokot_pas():
    """Granatowy pas z metalowymi szlufkami, klamra-planeta z koralowym pierścieniem, przy prawym boku sakiewka z gwiazdką."""
    S = "Pas"
    Y0, YS, Y1 = 0.660, 0.77, 0.880
    CZ = SZ.Pas.CZ
    A, B = 0.888, 0.788
    ys = (Y0, Y0 + 0.012, Y0 + 0.034, Y0 + 0.040, Y1 - 0.040, Y1 - 0.034, Y1 - 0.012, Y1)
    da = (-0.012, 0.010, 0.010, 0.0, 0.0, 0.010, 0.010, -0.012)
    cz = [loft(S, [(0, y, CZ) for y in ys], [A + v for v in da], [B + v for v in da], "a", n=5.2, segm=30, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"y": [Y0 - 0.01, Y0 + 0.036], "ton": "ad"}, {"y": [Y1 - 0.036, Y1 - 0.011], "ton": "aj"}, {"ny": [0.8, 1.01], "ton": "ad"}])]
    P = Oslona([0.4, 1.0], [A, A], [B, B], [CZ, CZ], [5.2, 5.2], ile=2)
    ME = [{"n": [-0.4, 0.4, 0.82, 0.90], "ton": "gj"}, {"kat": [0, 60], "ton": "gd"}]
    for x, tyl in ((-0.300, False), (0.560, False), (-0.700, False), (-0.45, True), (0.0, True), (0.45, True)):
        cz.append(loft(S, [_przod(P, x, Y0 - 0.016, 0.016, tyl), _przod(P, x, Y1 + 0.016, 0.016, tyl)], 0.046, 0.034, "g", n=4.0, segm=8, konce=("szpic", "szpic"), bez_decymacji=True, tony=ME))
    # klamra: metalowa płytka, planeta i pierścień
    c0 = _przod(P, 0.0, YS, 0.0)
    cz.append(loft(S, [_dod(c0, (0, 0, 1), v) for v in (-0.02, 0.040, 0.052)], [0.205, 0.205, 0.185], [0.150, 0.150, 0.130], "g", n=6.0, segm=12, szer=(1, 0, 0), konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "gj"}, {"ny": [-1.01, -0.4], "ton": "gd"}]))
    pl = _dod(c0, (0, 0, 1), 0.105)
    cz.append(kula(S, pl, 0.148, "p", segm=14, n=8, bez_decymacji=True, tony=[{"n": [-0.35, 0.65, 0.67, 0.86], "ton": "pj"}, {"n": [0.45, -0.75, 0.2, 0.45], "ton": "pd"}]))
    cz.append(kula(S, _dod(pl, (0.052, 0.088, 0.106)), 0.024, "wj", segm=6, n=4, bez_decymacji=True))
    cz.append(_pierscien(S, pl, (-0.34, 0.92, 0.36), 0.225, 0.040, 0.016, KORAL, ile=25))
    # sakiewka: korpus, klapka, guzik, gwiazdka
    xs = -0.500
    zs = _przod(P, xs, YS)[2]
    cz.append(loft(S, [(xs, y, zs + 0.085 + 0.02 * (0.7 - y)) for y in (0.345, 0.360, 0.45, 0.60, 0.70, 0.715)], [0.150, 0.180, 0.192, 0.180, 0.165, 0.14], [0.070, 0.098, 0.108, 0.098, 0.085, 0.06], "a",
                   n=4.2, segm=14, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"y": [0.3, 0.40], "ton": "ad"}, {"kat": [0, 50], "ton": "ad"}]))
    kl = [(xs, 0.725, zs + 0.03), (xs, 0.735, zs + 0.13), (xs, 0.690, zs + 0.195), (xs, 0.600, zs + 0.208), (xs, 0.545, zs + 0.206)]
    cz.append(loft(S, kl, [0.168, 0.180, 0.190, 0.186, 0.150], [0.018, 0.022, 0.022, 0.022, 0.016], "aj", n=4.0, segm=8, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"t": [0.30, 1.01], "ton": "a"}, {"n": [0, 0.7, 0.7, 0.88], "ton": "aj"}, {"t": [0.94, 1.01], "ton": "ad"}]))
    cz.append(guzik(S, (xs, 0.598, zs + 0.228), (0, 0, 1), 0.032, KORAL, plaski=0.8))
    cz += gwiazdka(S, (xs, 0.452, zs + 0.194), (0, 0.06, 1), (0.1, 1, 0), 0.085, 0.026, "gj", "g")
    return C_K.rzecz("pas", "Pas z Klamrą-Planetą", "Cosmo Planet Belt", _pole(3), {S: _s("LowerTorso", 2600)}, cz, {"Efekt_Iskry": _dod(pl, (0, 0, 1), 0.3)}, {}, "pryzmat",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI, glowna=S)


def kosmokot_buty():
    """Księżycowe buty: granatowa cholewa z białym mankietem i tarczką z miętową lampką, biały pasek na podbiciu, koralowy nosek
    i gruba koralowa podeszwa z bieżnikiem, miętowa łata na pięcie, małe kolorowe języczki po bokach."""
    SG, SS = "But_Golen", "But_Stopa"
    G = OslonaX(BX, Y=[0.13, 0.20, 0.32, 0.46], A=[0.290, 0.282, 0.285, 0.298], B=[0.290, 0.282, 0.285, 0.298], C=[0.0] * 4, N=[2.7] * 4, ile=5)
    cz = [G.bryla(SG, "a", [{"kat": [200, 236], "ton": "aj"}, {"kat": [20, 80], "ton": "ad"}], segm=16, konce=("szpic", "szpic"))]
    cz.append(loft(SG, [(BX, y, 0) for y in (0.445, 0.462, 0.555, 0.578, 0.582)], [0.320, 0.352, 0.352, 0.325, 0.275], [0.320, 0.352, 0.352, 0.325, 0.275], "w", n=2.5, segm=20,
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 60], "ton": "wd"}, {"ny": [-1.01, -0.4], "ton": "wd"}, {"kat": [234, 270], "ton": "wj"}, {"ny": [0.75, 1.01], "ton": "ad"}]))
    cz.append(loft(SG, [(BX, y, 0.312) for y in (0.48, 0.40, 0.33, 0.285)], [0.185, 0.175, 0.120, 0.075], 0.032, "w", n=4.0, segm=8, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [0, 60], "ton": "wd"}]))
    cz.append(loft(SG, [(BX, y, 0.340) for y in (0.455, 0.400, 0.345, 0.325)], [0.098, 0.090, 0.066, 0.050], 0.020, "m", n=4.0, segm=8, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [180, 270], "ton": "mj"}]))
    for zn in (1, -1):
        for y, t in ((0.400, KORAL), (0.330, MIETA)):
            cz.append(loft(SG, [(BX + 0.288 * zn, y, -0.06), (BX + 0.288 * zn, y, 0.06)], 0.024, 0.018, t[0], n=4.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                           tony=[{"ny": [0.4, 1.01], "ton": t[1]}]))
    # stopa: podeszwa z klockami bieżnika
    cz.append(loft(SS, [(BX, y, 0.250) for y in (0.0, 0.014, 0.070, 0.074, 0.118, 0.130)], [0.292, 0.312, 0.312, 0.330, 0.330, 0.308], [0.522, 0.542, 0.542, 0.560, 0.560, 0.538], "o", n=2.7, segm=24,
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"y": [0.0, 0.072], "ton": "od"}, {"ny": [0.5, 1.01], "ton": "oj"}]))
    for k in range(0, 360, 36):
        c, s_ = math.cos(math.radians(k + 18)), math.sin(math.radians(k + 18))
        x, z = 0.318 * math.copysign(abs(c) ** 0.76, c), 0.548 * math.copysign(abs(s_) ** 0.76, s_)
        n = _jedn((c / 0.31, 0, s_ / 0.54))
        cz.append(loft(SS, [_dod((BX + x, 0.034, 0.250 + z), (-n[2], 0, n[0]), e) for e in (-0.052, 0.052)], 0.034, 0.020, "o", n=4.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"),
                       bez_decymacji=True))
    cz.append(loft(SS, [(BX, 0.17, -0.215), (BX, 0.190, -0.12), (BX, 0.205, 0.08), (BX, 0.205, 0.28), (BX, 0.185, 0.46)], [0.20, 0.272, 0.290, 0.290, 0.27], [0.07, 0.110, 0.140, 0.135, 0.110], "a",
                   n=2.6, segm=14, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.75, 1.01], "ton": "aj"}, {"ny": [-1.01, -0.5], "ton": "ad"}]))
    sr, sk = (BX, 0.170, 0.480), (1.0, 0.60, 0.98)
    cz.append(kula(SS, sr, 0.306, "o", skala=sk, segm=18, n=10, bez_decymacji=True, tony=[{"ny": [-1.01, 0.0], "ton": "od"}]))
    cz.append(polysk(SS, sr, 0.306, sk, (-0.40, 0.72, 0.56), 74, 0.024, "oj", ile=7))
    # biały pasek z miętowym brzegiem
    for zp, a, w, t in ((0.0, 0.092, 0.0, "w"), (0.085, 0.030, 0.006, "m")):
        pts = []
        for i in range(11):
            k = math.radians(8 + 164 * i / 10.0)
            c, s_ = math.cos(k), math.sin(k)
            pts.append((BX + (0.312 + w) * math.copysign(abs(c) ** 0.72, c), 0.155 + (0.195 + w) * abs(s_) ** 0.8, 0.215 + zp + 0.085 * s_))
        cz.append(loft(SS, pts, a, 0.030, t, n=3.2, segm=8, szer=(0, 0.2, 1), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.85, 1.01], "ton": t + "j"}]))
    # miętowa łata na pięcie
    cz.append(loft(SS, [(BX, y, z) for y, z in ((0.13, -0.232), (0.20, -0.250), (0.29, -0.235), (0.335, -0.205))], [0.170, 0.165, 0.110, 0.040], 0.040, "m", n=3.0, segm=8,
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"n": [0, 0.6, -0.8, 0.90], "ton": "mj"}]))
    return C_K.rzecz("buty", "Księżycowe Buty Kosmokota", "Cosmo Moon Boots", _pole(4), {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 1700, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl,pryzmat", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kosmokot():
    return C_K.zestaw("Zwiadowca", [kosmokot_helm(), kosmokot_klata(), kosmokot_rekawice(), kosmokot_pas(), kosmokot_buty()])


# =========================================================================== SZEF KUCHNI MAGII (Mag)
# Wysoka czapka z wielkich buf nad plisowanym otokiem, kremowe uszy z różem na przodzie, czerwona opaska w żółte trójkąty,
# nad czapką świecący płomyk; kitel z żółtą listwą, guzikami i mankietami, czerwona chustka, miętowy fartuch wiązany na kokardę;
# pikowane rękawice kuchenne; pas ze słoiczkami i kołyszącą się trzepaczką; chodaki i pasiaste podkolanówki.
# Broń: Chochla Mistrza w prawej łapie — w klipach mija bok głowy, stąd wąski dół czapki (do y 3,4) i bufy dopiero od y 3,7.
# krem cieplejszy niż na ikonie: światło gry studzi go do szarości (pomiar w Studio 22.12: F9E6C6 → A3B7B5 w cieniu)
PS = {"w": "FFD7A3", "wj": "FFF6E4", "wm": "F6C48C", "wd": "E0A56E",                                        # krem czapki
      "k": "FFDE9E", "kj": "FFF4D0", "kd": "E4B270",                                                        # kitel
      "z": "FFBC45", "zj": "FFE093", "zd": "D9862F",                                                        # masło
      "r": "D9533E", "rj": "F07F61", "rd": "A2382F",                                                        # pomidor
      "m": "9FDCB0", "mj": "D4F6DB", "md": "6FAE88", "ms": "86C79B", "ml": "BCEBC8",                                      # mięta
      "u": "EFA0A2", "ud": "CE7C84",                                                                         # róż w uszach
      "q": "E4C48C", "qj": "F6E3B8", "qd": "A8905F", "qc": "6E6450",                                      # pas
      "x": "B8C3CF", "xj": "EEF3F8", "xd": "818B9D",                                                        # metal
      "g": "BFE3EE", "gj": "FFFFFF", "a": "D8402E", "ad": "A32B24", "f": "6DB53C", "fd": "47872B",      # szkło i przyprawy
      "v": "9A7CC2", "vj": "C0A8DE", "t": "58A48B", "tj": "8CCBB4", "i": "8C8D79", "ij": "B4B5A0",      # zakrętki
      "b": "B3703A", "bj": "D99A5E", "bd": "83492A",                                                        # drewno
      "e": "FFDCA2", "ej": "FFF3D2", "ed": "D6A26C", "s": "8D735B", "sj": "B2957A", "sd": "65503F",     # chodaki
      "h": "F6CBA4", "c": "4A2A2C", "n": "FFC23C", "nj": "FFF1C4"}
S_K = ZestawU("unique_szef", "Szef Kuchni Magii", "mag", GL._arkusz("unique_szef"), PS, "FFC23C", "FFF1C4", uszy="w")
POMIDOR, MASLO, KREM, KITEL, MIETA_S = ("r", "rj", "rd"), ("z", "zj", "zd"), ("w", "wj", "wd"), ("k", "kj", "kd"), ("m", "mj", "md")
PLOMYK = "FFC23C"


def blik(S, c, r, skala, kier, dl, gr, ton, wys=0.034, ile=7, segm=8, skret=0.0):
    """Gładki, wypukły odblask na dużej kuli (owal z ikony): c, r, skala jak w kuli, `kier` = środek, dl = długość (°), gr = pół
    szerokości, `skret` = obrót owalu na powierzchni (°)."""
    N = _jedn(kier)
    B = _jedn(_dod((0, 1, 0), N, -N[1]))
    A = _il(B, N)
    cs, sn = math.cos(math.radians(skret)), math.sin(math.radians(skret))
    A, B = _dod(tuple(v * cs for v in A), B, sn), _dod(tuple(v * cs for v in B), A, -sn)
    pts, w = [], []
    for i in range(ile):
        u = 2.0 * i / (ile - 1.0) - 1.0
        k = math.radians(dl / 2.0 * u)
        d = _dod(tuple(v * math.cos(k) for v in N), A, math.sin(k))
        pts.append(tuple(c[j] + d[j] * r * skala[j] for j in range(3)))
        w.append(max(0.10, math.sqrt(max(0.0, 1.0 - u * u))))
    return loft(S, pts, [gr * v for v in w], [wys * (0.45 + 0.55 * v) for v in w], ton, n=2.4, segm=segm, szer=B, konce=("szpic", "szpic"), bez_decymacji=True)


def szef_helm():
    """Wysoka czapka kucharska: czerwona opaska z żółtymi trójkątami, plisowany otok, dwa kremowe uszka z różem, siedem wielkich
    buf z połyskiem; nad czapką kołysze się płomyk."""
    S, SP = "Helm", "Swiec_Plomyk"
    # opaska: czerwona, na niej żółte trójkąty, u dołu żółty brzeg
    BO = Oslona(Y=[2.97, 3.00, 3.16, 3.33, 3.37], A=[1.05, 1.09, 1.095, 1.10, 1.06], B=[0.93, 0.97, 0.975, 0.98, 0.94], C=[0.0] * 5, N=[3.6] * 5, ile=5)
    cz = [BO.bryla(S, "r", [{"ny": [-1.01, -0.4], "ton": "zd"}, {"ny": [0.5, 1.01], "ton": "rj"}], segm=28, konce=("szpic", "szpic"))]
    ob = Obwod(BO, 3.15)
    ile = 14
    w = ob.L / ile / 2.0
    for i in range(ile):
        s = ob.L * i / ile                                                    # środek przodu wypada na trójkącie
        t = ob.styczna(s)
        cz.append(loft(S, [ob.punkt(s, 0.006, 3.035), ob.punkt(s, 0.008, 3.16), ob.punkt(s, 0.010, 3.292)], [w * 1.02, w * 0.53, 0.010], [0.038, 0.030, 0.020], "z", n=6.0, segm=6, szer=t,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"n": [0, 0.75, 0.6, 0.86], "ton": "zj"}]))
    ob2 = Obwod(BO, 3.03)
    brz = [ob2.punkt(ob2.L * i / 32.0, 0.010) for i in range(33)]
    cz.append(loft(S, brz, 0.052, 0.046, "z", n=3.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.45], "ton": "zd"}, {"ny": [0.75, 1.01], "ton": "zj"}]))
    # plisowany otok rozchylony ku górze
    K = Oslona(Y=[3.34, 3.44, 3.62, 3.80, 3.94, 4.06, 4.14], A=[1.05, 1.10, 1.165, 1.190, 1.160, 1.02, 0.78], B=[0.93, 0.965, 1.02, 1.045, 1.015, 0.88, 0.66], C=[0.0, 0.0, -0.01, -0.02, -0.02, -0.02, -0.02],
               N=[3.4, 3.3, 3.1, 3.0, 3.0, 3.0, 3.0], ile=8)
    cz.append(K.bryla(S, "wd", [{"y": [3.98, 4.2], "ton": "wm"}], segm=26, konce=("szpic", "szpic")))
    ok = Obwod(K, 3.70)
    ip = 16
    for i in range(ip):
        s = ok.L * (i + 0.5) / ip
        k = ok.kat(s)
        t = ok.styczna(s)
        cz.append(loft(S, [K.punkt(k, y, wy) for y, wy in ((3.36, -0.018), (3.50, 0.004), (3.70, 0.012), (3.88, 0.004), (4.01, -0.030))], [ok.L / ip * f for f in (0.40, 0.44, 0.465, 0.45, 0.39)],
                       [0.050, 0.060, 0.064, 0.060, 0.050], "w", n=2.2, segm=6, szer=t, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"y": [3.88, 4.2], "ton": "wm"}, {"y": [3.3, 3.44], "ton": "wm"}]))
    # uszka na przodzie otoka
    for zn in (1, -1):
        sz = _jedn((1.0, 0.0, -0.34 * zn))
        U = [(0.610, 3.340, 0.930), (0.650, 3.500, 0.965), (0.705, 3.730, 0.985), (0.755, 3.900, 0.980), (0.785, 3.985, 0.965)]
        cz.append(loft(S, [(x * zn, y, z) for x, y, z in U], [0.265, 0.250, 0.165, 0.080, 0.018], [0.080, 0.092, 0.082, 0.052, 0.018], "wj", n=2.6, segm=12, szer=sz, konce=("szpic", "szpic"),
                       bez_decymacji=True, tony=[{"kat": [0, 60] if zn > 0 else [120, 180], "ton": "w"}]))
        N = _jedn((0.34 * zn, 0.10, 1.0))
        cz.append(loft(S, [_dod((x * zn, y, z), N, 0.094) for x, y, z in ((0.622, 3.385, 0.940), (0.655, 3.510, 0.962), (0.697, 3.680, 0.972), (0.738, 3.820, 0.955))], [0.170, 0.158, 0.088, 0.012],
                       [0.024, 0.030, 0.026, 0.012], "u", n=2.4, segm=8, szer=sz, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 60] if zn > 0 else [120, 180], "ton": "ud"}]))
    # bufy
    BU = ("w", "w", "wm", "wd")
    bufy = [((0.0, 4.430, 0.330), 0.850, (1.0, 0.94, 0.98), 22, 13), ((0.985, 4.170, 0.140), 0.620, (1.0, 0.95, 1.0), 18, 11), ((-0.985, 4.170, 0.140), 0.620, (1.0, 0.95, 1.0), 18, 11),
            ((0.640, 4.200, -0.620), 0.630, (1.0, 0.95, 1.0), 15, 9), ((-0.640, 4.200, -0.620), 0.630, (1.0, 0.95, 1.0), 15, 9), ((0.0, 4.540, -0.480), 0.720, (1.0, 0.95, 1.0), 16, 10)]
    for p, r, sk, sg, n in bufy:
        cz.append(klebek(S, p, r, BU, sk, segm=sg, n=n, progi=(2.0, -0.22, -0.62)))
    for nr, kier, dl, gr, skr in ((0, (-0.42, 0.62, 0.82), 48, 0.165, 14.0), (1, (0.06, 0.66, 0.90), 44, 0.110, 8.0), (2, (-0.42, 0.66, 0.82), 44, 0.110, 14.0),
                                  (3, (0.40, 0.68, -0.82), 40, 0.100, -10.0), (4, (-0.40, 0.68, -0.82), 40, 0.100, 10.0)):
        p, r, sk = bufy[nr][:3]
        cz.append(blik(S, p, r, sk, kier, dl, gr, "wj", skret=skr))
    p, r, sk = bufy[0][:3]
    d = _jedn((0.14, 0.60, 0.80))
    cz.append(kula(S, tuple(p[j] + d[j] * r * sk[j] for j in range(3)), 0.048, "wj", segm=8, n=5, bez_decymacji=True))
    # płomyk nad czapką
    xp, zp = 0.0, 0.10
    cz.append(loft(SP, [(xp + dx, y, zp) for dx, y in ((0.0, 5.420), (0.010, 5.450), (0.020, 5.545), (0.010, 5.665), (-0.035, 5.800), (-0.055, 5.920), (-0.015, 6.040))],
                   [0.030, 0.110, 0.180, 0.172, 0.112, 0.056, 0.008], [0.030, 0.100, 0.150, 0.144, 0.094, 0.048, 0.008], "n", n=2.0, segm=10, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"y": [5.40, 5.60], "ton": "nj"}]))
    for zn, dl in ((1, 0.27), (-1, 0.21)):
        cz.append(loft(SP, [(xp + 0.100 * zn, 5.500, zp), (xp + 0.190 * zn, 5.580, zp), (xp + 0.200 * zn, 5.500 + dl * 0.72, zp), (xp + 0.160 * zn, 5.500 + dl * 1.10, zp)], [0.060, 0.075, 0.048, 0.008],
                       [0.060, 0.070, 0.044, 0.008], "n", n=2.0, segm=6, szer=(1, 0, 0.0), konce=("szpic", "szpic"), bez_decymacji=True))
    rp = ZG.ruch((xp, 5.40, zp), (0.25, 0, 1), kat=8.0, okres=1.3, unos=(0, 0.045, 0), unos_okres=1.9, bieg_kat=13.0, bieg_okres=0.55)
    return S_K.rzecz("helm", "Czapka Szefa Kuchni z Płomykiem", "Master Chef Toque", _pole(0), {S: _s("Head", 5700), SP: dict(_s("Head", 260, PLOMYK), ruch=rp)}, cz,
                     {"Efekt_Iskry": (0.0, 5.75, 0.10)}, {SP: {"neon": PLOMYK, "puls": 1.4, "migotanie": True, "ruch": "płomyk kołysze się nad czapką ±8°, w biegu ±13°"}},
                     "puls,aura,pryzmat", glowna=S, uszy={"kolor": PS["w"], "srodek": PS["wm"]}, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def szef_klata():
    """Kremowy kitel: żółta listwa z trzema guzikami, bufiaste ramiona, żółte mankiety i rąbek, czerwona chustka z węzłem i dwoma
    końcami (na plecach trójkąt), miętowy fartuch przewiązany w talii na kokardę."""
    S, SD, SN, SG, SR = "Klata", "Poly", "Naramiennik", "Rekaw_Gora", "Rekaw"
    O = Oslona(Y=[0.86, 0.94, 1.15, 1.42, 1.66, 1.80, 1.88], A=[0.805, 0.815, 0.828, 0.843, 0.835, 0.790, 0.70], B=[0.705, 0.720, 0.728, 0.738, 0.725, 0.680, 0.58], C=[0.0] * 7,
               N=[5.0, 4.8, 4.2, 4.2, 4.0, 3.6, 3.2], ile=9)
    cz = [O.bryla(S, "k", [{"ny": [0.6, 1.01], "ton": "c"}, {"y": [0.85, 0.95], "ton": "kd"}], segm=26, konce=("szpic", "szpic"))]
    # poła zapięcia: lekko wypukła, z żółtą listwą po prawej stronie kota
    cz.append(loft(S, [_przod(O, x, y, 0.004) for x, y in ((0.040, 1.74), (0.010, 1.58), (0.000, 1.30), (0.000, 1.02))], [0.240, 0.355, 0.370, 0.370], 0.022, "k", n=7.0, segm=8, konce=("szpic", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [0, 60], "ton": "kd"}]))
    cz.append(loft(S, [_przod(O, x, y, 0.022) for x, y in ((-0.200, 1.760), (-0.300, 1.665), (-0.365, 1.560), (-0.370, 1.40), (-0.370, 1.20), (-0.370, 1.02))], 0.046, 0.026, "z", n=3.6, segm=7,
                   szer=(1, 0.0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [100, 181], "ton": "zj"}, {"kat": [0, 55], "ton": "zd"}]))
    for y in (1.500, 1.330, 1.160):
        cz.append(guzik(S, _przod(O, -0.262, y, 0.034), (0, 0, 1), 0.056, segm=9))
    # wiązanie fartucha w talii: dwa zwoje materiału
    ys = (0.915, 0.930, 0.975, 0.988, 0.996, 1.009, 1.054, 1.068)
    da = (-0.012, 0.022, 0.022, 0.006, 0.006, 0.022, 0.022, -0.012)
    cz.append(loft(S, [(0, y, 0) for y in ys], [0.822 + v for v in da], [0.726 + v for v in da], "m", n=4.6, segm=26, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"y": [0.976, 1.008], "ton": "md"}, {"y": [0.91, 0.929], "ton": "md"}, {"y": [1.055, 1.07], "ton": "mj"}]))
    # kokarda: węzeł, dwie pętle, dwa końce
    xk, yk = 0.260, 0.995
    zk = _przod(O, xk, yk)[2]
    cz.append(kula(S, (xk, yk, zk + 0.070), 0.072, "m", skala=(0.95, 1.10, 0.85), segm=9, n=6, bez_decymacji=True, tony=[{"ny": [0.45, 1.01], "ton": "mj"}, {"ny": [-1.01, -0.4], "ton": "md"}]))
    for zn in (1, -1):
        pt = [(xk + 0.02 * zn, yk + 0.005, zk + 0.065), (xk + 0.110 * zn, yk + 0.060, zk + 0.095), (xk + 0.200 * zn, yk + 0.055, zk + 0.085), (xk + 0.225 * zn, yk - 0.005, zk + 0.062),
              (xk + 0.150 * zn, yk - 0.035, zk + 0.055), (xk + 0.03 * zn, yk - 0.010, zk + 0.050)]
        cz.append(loft(S, pt, [0.030, 0.052, 0.058, 0.056, 0.050, 0.028], [0.018, 0.024, 0.024, 0.024, 0.020, 0.016], "m", n=2.6, segm=6, ile=9, szer=(0.0, 0.45, 1.0), konce=("szpic", "szpic"),
                       bez_decymacji=True, tony=[{"ny": [0.35, 1.01], "ton": "mj"}, {"ny": [-1.01, -0.35], "ton": "md"}]))
    for zn, dl, x1 in ((1, 0.235, 0.105), (-1, 0.185, 0.085)):
        q = [(xk + 0.020 * zn, yk - 0.020, zk + 0.080), (xk + x1 * 0.55 * zn, yk - dl * 0.45, zk + 0.100), (xk + x1 * zn, yk - dl, zk + 0.105)]
        cz.append(loft(S, q, [0.030, 0.050, 0.062], [0.018, 0.018, 0.014], "m", n=3.0, segm=6, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"kat": [120, 240], "ton": "mj"}, {"kat": [0, 60], "ton": "md"}]))
    # chustka: dwa zwoje opadające ku przodowi, trójkąt na plecach, węzeł i dwa końce

    def zwoj(y0, spad, wys, a, b, t):
        pts, f, ob_, m = [], [], Obwod(O, 1.72), 34
        for i in range(m + 1):
            s_ = ob_.L * (0.5 + i / float(m))
            k = ob_.kat(s_)
            p = max(0.0, -math.sin(math.radians(k)))
            pts.append(O.punkt(k % 360.0, y0 - spad * p ** 1.6, wys + 0.010 * math.sin(2 * math.pi * i * 5.0 / m)))
            f.append(0.62 if i in (0, m) else 0.85 if i in (1, m - 1) else 1.0)
        return loft(S, pts, [a * v for v in f], [b * v for v in f], t[0], n=2.3, segm=8, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                    tony=[{"ny": [0.55, 1.01], "ton": t[1]}, {"ny": [-1.01, -0.35], "ton": t[2]}])
    cz.append(zwoj(1.760, 0.130, 0.030, 0.090, 0.072, POMIDOR))
    cz.append(zwoj(1.845, 0.105, 0.012, 0.075, 0.080, ("r", "rj", "rd")))
    cz.append(loft(S, [_przod(O, 0.0, y, w, tyl=True) for y, w in ((1.77, 0.040), (1.62, 0.050), (1.44, 0.044), (1.27, 0.030))], [0.560, 0.430, 0.225, 0.020], [0.030, 0.032, 0.028, 0.016], "r", n=5.0,
                   segm=10, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 30], "ton": "rd"}, {"kat": [150, 180], "ton": "rj"}]))
    zw = _przod(O, 0.0, 1.600)[2]
    cz.append(kula(S, (0.0, 1.600, zw + 0.085), 0.112, "r", skala=(1.0, 0.98, 0.85), segm=11, n=7, bez_decymacji=True, tony=[{"n": [-0.35, 0.65, 0.65, 0.80], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
    for zn, x1, dl in ((-1, 0.150, 0.340), (1, 0.185, 0.315)):
        q = [(0.030 * zn, 1.560, zw + 0.085), (0.105 * zn, 1.560 - dl * 0.38, zw + 0.110), (x1 * 0.88 * zn, 1.560 - dl * 0.72, zw + 0.092), (x1 * 1.12 * zn, 1.560 - dl, zw + 0.062)]
        cz.append(loft(S, q, [0.045, 0.100, 0.092, 0.010], [0.034, 0.044, 0.036, 0.010], "r", n=2.4, segm=8, ile=7, szer=(1, 0.35 * zn, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"kat": [180, 226], "ton": "rj"}, {"kat": [134, 180], "ton": "rj"}, {"kat": [0, 46], "ton": "rd"}]))
        cz.append(loft(S, [_dod(v, (0, 0, 1), g) for v, g in ((_mies(q[0], q[1], 0.2), 0.036), (_mies(q[0], q[1], 0.95), 0.046), (_mies(q[1], q[2], 0.65), 0.042))], [0.006, 0.020, 0.004], 0.010, "rd", n=2.0,
                       segm=4, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True))
    # --- poły kitla: rozchylone, z miękkimi fałdami i żółtym rąbkiem; fartuch
    CZ = -0.008
    D_ = Oslona(Y=[0.40, 0.50, 0.62, 0.78, 0.93], A=[0.848, 0.826, 0.784, 0.776, 0.772], B=[0.762, 0.745, 0.722, 0.712, 0.68], C=[CZ] * 5, N=[4.6] * 5, ile=5)
    cz.append(D_.bryla(SD, "k", [{"y": [0.38, 0.52], "ton": "kd"}], segm=22, konce=("szpic", "szpic")))
    for k in (12, 38, 62, 118, 142, 168, 205, 335):
        t = _jedn(_rozn(D_.punkt(k + 2.0, 0.6), D_.punkt(k - 2.0, 0.6)))
        cz.append(loft(SD, [D_.punkt(k, y, w) for y, w in ((0.88, -0.018), (0.64, 0.000), (0.47, 0.006))], [0.045, 0.070, 0.085], [0.020, 0.026, 0.030], "k", n=2.0, segm=6, szer=t, konce=("szpic", "szpic"),
                       bez_decymacji=True, tony=[{"kat": [0, 60], "ton": "kd"}]))
    cz.append(loft(SD, [(0, y, CZ) for y in (0.375, 0.390, 0.480, 0.495)], [0.845, 0.874, 0.866, 0.835], [0.757, 0.786, 0.778, 0.747], "z", n=4.6, segm=24, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.5, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.4], "ton": "zd"}]))
    fart = [(0.0, 0.955, 0.742), (0.0, 0.88, 0.738), (0.0, 0.77, 0.732), (0.0, 0.66, 0.742), (0.0, 0.56, 0.786), (0.0, 0.445, 0.812)]
    aa = [0.390, 0.405, 0.425, 0.445, 0.465, 0.480]
    cz.append(loft(SD, fart, aa, 0.020, "m", n=9.0, segm=12, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [0, 40], "ton": "md"}, {"kat": [320, 360], "ton": "md"}, {"y": [0.93, 0.96], "ton": "md"}]))
    for zn in (1, -1):                                                       # jasny szew wzdłuż brzegów
        cz.append(loft(SD, [((a - 0.055) * zn, y, z + 0.019) for a, (_x, y, z) in zip(aa[3:] + [aa[-1]], fart[3:5] + [(0, 0.495, 0.803)])], 0.011, 0.009, "mj", n=2.0, segm=4, konce=("szpic", "szpic"),
                       bez_decymacji=True))
    cz.append(loft(SD, [(x, 0.495, 0.823) for x in (-0.415, 0.0, 0.415)], 0.011, 0.009, "mj", n=2.0, segm=4, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True))
    # --- bufiaste ramiona ze zmarszczeniami i żółtą wypustką przy szwie
    cz.append(loft(SN, [(0.640, 1.655, 0), (0.740, 1.690, 0), (0.900, 1.712, 0), (1.080, 1.700, 0), (1.240, 1.650, 0), (1.330, 1.590, 0)], [0.31, 0.360, 0.400, 0.395, 0.320, 0.17],
                   [0.24, 0.262, 0.285, 0.280, 0.225, 0.12], "k", n=2.3, segm=16, ile=8, szer=(0, 0, 1), konce=("szpic", "kopula"), kopula=0.5, bez_decymacji=True,
                   tony=[{"kat": [22, 158], "ton": "kd"}]))
    pts = [(0.745, 1.690 + 0.275 * math.sin(2 * math.pi * i / 18.0), 0.372 * math.cos(2 * math.pi * i / 18.0)) for i in range(19)]
    cz.append(loft(SN, pts, 0.030, 0.030, "z", n=2.0, segm=5, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.5], "ton": "zd"}]))
    # --- rękawy i szerokie żółte mankiety
    G = OslonaX(RX, Y=[1.38, 1.44, 1.50, 1.58, 1.72, 1.84], A=[0.325, 0.345, 0.325, 0.345, 0.335, 0.26], B=[0.325, 0.345, 0.325, 0.345, 0.335, 0.26], C=[0.0] * 6, N=[2.6] * 6, ile=6)
    cz.append(G.bryla(SG, "k", [{"ny": [-1.01, -0.3], "ton": "kd"}], segm=14, konce=("szpic", "szpic")))
    L = OslonaX(RX, Y=[1.07, 1.18, 1.32, 1.42, 1.50], A=[0.30, 0.315, 0.32, 0.325, 0.27], B=[0.30, 0.315, 0.32, 0.325, 0.27], C=[0.0] * 5, N=[2.8] * 5, ile=5)
    cz.append(L.bryla(SR, "k", [{"ny": [-1.01, -0.5], "ton": "kd"}], segm=12, konce=("szpic", "szpic")))
    cz.append(loft(SR, [(RX, y, 0) for y in (1.150, 1.166, 1.322, 1.330, 1.340, 1.348, 1.392, 1.406)], [0.370, 0.396, 0.402, 0.388, 0.388, 0.404, 0.404, 0.378], [0.370, 0.396, 0.402, 0.388, 0.388, 0.404, 0.404, 0.378],
                   "z", n=2.6, segm=18, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"y": [1.348, 1.392], "ton": "zj"}, {"y": [1.322, 1.348], "ton": "zd"}, {"ny": [-1.01, -0.6], "ton": "zd"},
                                                                                       {"ny": [0.6, 1.01], "ton": "zj"}]))
    return S_K.rzecz("klata", "Kitel Szefa z Miętowym Fartuchem", "Master Chef Coat", _pole(1),
                     {S: _s("UpperTorso", 4200), SD: _s("LowerTorso", 1500), SN: _s("LeftUpperArm", 620, para="y180"), SG: _s("LeftUpperArm", 220, para="x"), SR: _s("LeftLowerArm", 560, para="x")}, cz,
                     {"Efekt_Iskry": (0.0, 1.45, 1.0)}, {}, "aura,pryzmat", zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, glowna=S, przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


def szef_rekawice():
    """Pikowane miętowe rękawice kuchenne z jednym kciukiem, czerwoną lamówką i zawieszką."""
    S = "Rekawica"
    M = OslonaX(RX, Y=[0.560, 0.588, 0.65, 0.76, 0.90, 1.02, 1.08], A=[0.145, 0.228, 0.305, 0.340, 0.336, 0.322, 0.30], B=[0.140, 0.218, 0.288, 0.316, 0.314, 0.308, 0.30], C=[0.02, 0.02, 0.02, 0.015, 0.01, 0.0, 0.0],
                N=[2.2] * 7, ile=9)
    cz = [M.bryla(S, "md", [], segm=18, konce=("szpic", "szpic"))]
    # poduszeczki pikowania: romby na przemian w rzędach
    ile = 11
    for w, y in enumerate((0.635, 0.722, 0.809, 0.896, 0.983)):
        ob = Obwod(M, y)
        for i in range(ile):
            s = ob.L * (i + 0.5 * (w % 2)) / ile
            p0 = ob.punkt(s, -0.004)
            t = ob.styczna(s)
            k = ob.kat(s)
            v = _jedn(_rozn(M.punkt(k, y + 0.03), M.punkt(k, y - 0.03)))
            nr = _jedn(_il(v, t))
            if _sk(nr, _rozn(p0, (RX, y, 0.0))) < 0:
                nr = tuple(-q for q in nr)
            a, h = ob.L / ile * 0.475, 0.080
            cz.append(loft(S, [p0, _dod(p0, nr, 0.024), _dod(p0, nr, 0.036)], [a, a * 0.80, a * 0.36], [h, h * 0.80, h * 0.36], "m", n=1.12, segm=4, szer=t, konce=("szpic", "szpic"), bez_decymacji=True,
                           tony=[{"ny": [0.36, 1.01], "ton": "ml"}, {"ny": [-1.01, -0.42], "ton": "ms"}]))
    # kciuk od strony ciała, z przodu
    q = [(RX - 0.180, 0.965, 0.190), (RX - 0.275, 0.900, 0.245), (RX - 0.320, 0.805, 0.275), (RX - 0.325, 0.725, 0.280)]
    cz.append(loft(S, q, [0.095, 0.120, 0.118, 0.085], [0.090, 0.110, 0.108, 0.080], "m", n=2.2, segm=11, ile=6, szer=(1, 0, 0), konce=("szpic", "kopula"), kopula=0.8, bez_decymacji=True,
                   tony=[{"n": [-0.35, 0.45, 0.82, 0.86], "ton": "mj"}, {"ny": [-1.01, -0.45], "ton": "md"}]))
    # czerwona lamówka i zawieszka
    cz.append(loft(S, [(RX, y, 0) for y in (1.020, 1.036, 1.122, 1.140)], [0.345, 0.385, 0.392, 0.365], [0.345, 0.380, 0.387, 0.365], "r", n=2.4, segm=20, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"y": [1.122, 1.141], "ton": "rj"}, {"ny": [0.85, 1.01], "ton": "rd"}, {"ny": [-1.01, -0.5], "ton": "rd"}]))
    pz = (RX + 0.375, 1.080, -0.04)
    q = [pz, (pz[0] + 0.075, pz[1] + 0.060, pz[2] - 0.010), (pz[0] + 0.150, pz[1] + 0.050, pz[2] - 0.020), (pz[0] + 0.160, pz[1] - 0.020, pz[2] - 0.020), (pz[0] + 0.090, pz[1] - 0.055, pz[2] - 0.010), pz]
    cz.append(loft(S, q, 0.042, 0.018, "r", n=2.6, segm=6, ile=9, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.35, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
    return S_K.rzecz("rekawice", "Rękawice Kuchenne Szefa", "Master Chef Oven Mitts", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {"Efekt_Iskry": (RX, 0.88, 0.5)}, {}, "pryzmat",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def szef_pas():
    """Beżowy pas ze srebrną klamrą i wystającym językiem, trzy słoiczki przypraw przy prawym boku, z lewej trzepaczka na kółku."""
    S, ST = "Pas", "Trzepaczka"
    Y0, YS, Y1 = 0.660, 0.77, 0.880
    CZ = -0.022
    A, B = 0.888, 0.796
    ys = (Y0, Y0 + 0.012, Y0 + 0.030, Y0 + 0.036, Y1 - 0.036, Y1 - 0.030, Y1 - 0.012, Y1)
    da = (-0.012, 0.010, 0.010, 0.0, 0.0, 0.010, 0.010, -0.012)
    cz = [loft(S, [(0, y, CZ) for y in ys], [A + v for v in da], [B + v for v in da], "q", n=5.2, segm=28, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"y": [Y0 - 0.01, Y0 + 0.033], "ton": "qd"}, {"y": [Y1 - 0.033, Y1 - 0.011], "ton": "qj"}, {"ny": [0.8, 1.01], "ton": "qd"}])]
    P = Oslona([0.4, 1.0], [A, A], [B, B], [CZ, CZ], [5.2, 5.2], ile=2)
    QT = [{"n": [-0.4, 0.4, 0.82, 0.90], "ton": "qj"}, {"kat": [0, 60], "ton": "qc"}]
    for x, tyl in ((-0.45, True), (0.0, True), (0.45, True)):
        cz.append(loft(S, [_przod(P, x, Y0 - 0.014, 0.014, tyl), _przod(P, x, Y1 + 0.014, 0.014, tyl)], 0.046, 0.030, "qd", n=4.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True))
    # język pasa, szlufka, dziurki, klamra
    cz.append(loft(S, [_przod(P, x, y, w) for x, y, w in ((0.02, YS, 0.030), (0.20, YS, 0.036), (0.36, YS, 0.036), (0.46, YS - 0.020, 0.052), (0.525, YS - 0.050, 0.075))], [0.082, 0.084, 0.084, 0.080, 0.045],
                   [0.022, 0.022, 0.022, 0.022, 0.016], "q", n=5.0, segm=8, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "qj"}, {"ny": [-1.01, -0.4], "ton": "qd"}]))
    for x in (0.215, 0.290):
        cz.append(kula(S, _przod(P, x, YS, 0.058), 0.018, "qc", skala=(1, 1, 0.5), segm=6, n=3, bez_decymacji=True))
    cz.append(loft(S, [_przod(P, 0.385, Y0 - 0.010, 0.040), _przod(P, 0.385, Y1 + 0.010, 0.040)], 0.036, 0.042, "qd", n=4.0, segm=8, konce=("szpic", "szpic"), bez_decymacji=True, tony=QT[:1]))
    kx = -0.010
    cz += klamra(S, _przod(P, kx, YS, 0.066), (0, 0, 1), (0, 1, 0), 0.150, 0.128, 0.034, ("x", "xj", "xd"), gr=0.036)
    # trzy słoiczki w opaskach
    for x, cap, tr, dy in ((-0.330, ("i", "ij"), ("a", "ad"), 0.0), (-0.520, ("t", "tj"), ("f", "fd"), 0.012), (-0.705, ("v", "vj"), ("a", "ad"), 0.030)):
        p = _przod(P, x, YS, 0.088)
        n = _jedn(_rozn(p, _przod(P, x, YS, 0.0)))
        bok = _jedn(_il((0, 1, 0), n))
        yd = 0.470 + dy

        def q(y):
            return (p[0], yd + y, p[2])
        cz.append(loft(S, [q(y) for y in (0.0, 0.012, 0.040, 0.205, 0.240, 0.262)], [0.066, 0.084, 0.088, 0.088, 0.066, 0.052], [0.066, 0.084, 0.088, 0.088, 0.066, 0.052], tr[0], n=2.3, segm=12, szer=bok,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"t": [0.80, 1.01], "ton": "g"}, {"y": [yd - 0.01, yd + 0.030], "ton": "g"}]))
        cz.append(loft(S, [q(y) for y in (0.255, 0.263, 0.318, 0.328)], [0.055, 0.066, 0.066, 0.052], [0.055, 0.066, 0.066, 0.052], cap[0], n=2.0, segm=10, szer=bok, konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"ny": [0.5, 1.01], "ton": cap[1]}]))
        cz.append(loft(S, [q(y) for y in (0.118, 0.128, 0.172, 0.182)], [0.088, 0.103, 0.103, 0.088], [0.088, 0.103, 0.103, 0.088], "qd", n=2.4, segm=12, szer=bok, konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"ny": [0.5, 1.01], "ton": "q"}, {"ny": [-1.01, -0.5], "ton": "qc"}]))
        g = _jedn(_dod(n, bok, -0.75))
        cz.append(loft(S, [_dod(q(y), g, 0.087) for y in (0.035, 0.070, 0.112)], [0.006, 0.014, 0.010], 0.008, "gj", n=2.0, segm=4, szer=_jedn(_il((0, 1, 0), g)), konce=("szpic", "szpic"), bez_decymacji=True))
        cz.append(kula(S, _dod(q(0.208), g, 0.080), 0.016, "gj", segm=5, n=3, bez_decymacji=True))
        for u, y in ((0.45, 0.060), (0.95, 0.090), (0.15, 0.100)):
            g = _jedn(_dod(n, bok, u))
            cz.append(kula(S, _dod(q(y), g, 0.084), 0.013, tr[1], segm=4, n=2, bez_decymacji=True))
    # szlufka z kółkiem i trzepaczka
    xw = 0.640
    pw = _przod(P, xw, Y0, 0.0)
    cz.append(loft(S, [_przod(P, xw, Y0 - 0.020, 0.018), _przod(P, xw, Y1 + 0.014, 0.018)], 0.044, 0.034, "qd", n=4.0, segm=8, konce=("szpic", "szpic"), bez_decymacji=True, tony=QT))
    c = (xw + 0.02, Y0 - 0.040, pw[2] + 0.075)
    cz.append(GL.uszko(S, c, 0.040, 0.013, "x", os_="x", ile=9, segm=4))
    y1 = c[1] - 0.045
    cz.append(GL.uszko(ST, (c[0], y1, c[2]), 0.030, 0.011, "x", os_="z", ile=8, segm=4))
    yh = y1 - 0.025
    cz.append(loft(ST, [(c[0], y, c[2]) for y in (yh, yh - 0.012, yh - 0.120, yh - 0.132)], [0.026, 0.036, 0.040, 0.034], [0.026, 0.036, 0.040, 0.034], "b", n=2.2, segm=8, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [225, 270], "ton": "bj"}, {"kat": [0, 45], "ton": "bd"}, {"kat": [315, 360], "ton": "bd"}]))
    yd = yh - 0.128
    for i in range(3):
        k = math.radians(60.0 * i + 15.0)
        cc, s_ = math.cos(k), math.sin(k)
        zar = [(0.012, 0.0), (0.050, -0.045), (0.084, -0.110), (0.080, -0.165), (0.040, -0.200)]
        pts = [(c[0] + r * cc, yd + y, c[2] + r * s_) for r, y in zar] + [(c[0], yd - 0.208, c[2])] + [(c[0] - r * cc, yd + y, c[2] - r * s_) for r, y in zar[::-1]]
        cz.append(loft(ST, pts, 0.0095, 0.0095, "x", n=2.0, segm=4, szer=(-s_, 0, cc), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.2, 1.01], "ton": "xj"}]))
    rt = ZG.ruch((c[0], y1 + 0.02, c[2]), (0, 0, 1), kat=5.0, okres=2.2, bieg_kat=11.0, bieg_okres=0.6)
    return S_K.rzecz("pas", "Pas Przypraw z Trzepaczką", "Master Chef Spice Belt", _pole(3), {S: _s("LowerTorso", 2150), ST: dict(_s("LowerTorso", 420), ruch=rt)}, cz, {"Efekt_Iskry": (-0.52, 0.85, 1.05)},
                     {ST: {"ruch": "trzepaczka kołysze się na kółku ±5°, w biegu ±11°"}}, "pryzmat", okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI, glowna=S)


def szef_buty():
    """Czerwono-brzoskwiniowe podkolanówki w pionowe pasy z wywiniętą górą i kremowe chodaki: dziurki, pasek z nitami, brązowa
    podeszwa z obcasem."""
    SG, SS = "But_Golen", "But_Stopa"
    PASY = [{"kat": [k, k + 30], "ton": "r"} for k in range(15, 360, 60)]
    G = OslonaX(BX, Y=[0.13, 0.22, 0.32, 0.46], A=[0.262, 0.262, 0.275, 0.288], B=[0.262, 0.262, 0.275, 0.288], C=[0.0] * 4, N=[2.4] * 4, ile=4)
    cz = [G.bryla(SG, "h", PASY, segm=24, konce=("szpic", "szpic"))]
    cz.append(loft(SG, [(BX, y, 0) for y in (0.440, 0.458, 0.510, 0.562, 0.582, 0.586)], [0.300, 0.336, 0.350, 0.336, 0.305, 0.262], [0.300, 0.336, 0.350, 0.336, 0.305, 0.262], "h", n=2.4, segm=24,
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=PASY + [{"y": [0.5825, 0.60], "ton": "c"}]))
    # podeszwa i obcas
    cz.append(loft(SS, [(BX, y, 0.265) for y in (0.012, 0.024, 0.082, 0.094)], [0.288, 0.308, 0.312, 0.296], [0.505, 0.528, 0.534, 0.516], "s", n=2.7, segm=22, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "sj"}, {"ny": [-1.01, -0.4], "ton": "sd"}, {"kat": [0, 50], "ton": "sd"}]))
    cz.append(loft(SS, [(BX, y, -0.130) for y in (0.0, 0.010, 0.090, 0.100)], [0.250, 0.266, 0.274, 0.26], [0.140, 0.156, 0.164, 0.15], "s", n=3.4, segm=12, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.4], "ton": "sd"}, {"kat": [0, 50], "ton": "sd"}]))
    # chodak: pięta z podniesionym brzegiem, śródstopie, pękaty nosek
    cz.append(loft(SS, [(BX, 0.175, -0.255), (BX, 0.185, -0.19), (BX, 0.190, -0.05), (BX, 0.185, 0.12), (BX, 0.185, 0.30), (BX, 0.175, 0.46)], [0.18, 0.258, 0.292, 0.300, 0.306, 0.29], [0.080, 0.112, 0.118, 0.115, 0.118, 0.10],
                   "e", n=2.8, segm=14, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.4], "ton": "ed"}, {"ny": [0.85, 1.01], "ton": "ej"}]))
    pts = [(BX + 0.292 * math.cos(math.radians(k)), 0.288 + 0.012 * math.sin(math.radians(-k)), -0.030 + (0.225 if k < 0 or k > 180 else 0.05) * math.sin(math.radians(k))) for k in range(-200, 21, 20)]
    cz.append(loft(SS, pts, 0.036, 0.030, "e", n=2.2, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "ej"}, {"ny": [-1.01, -0.3], "ton": "ed"}]))
    sr, r, sk = (BX, 0.175, 0.480), 0.316, (1.0, 0.66, 0.98)
    cz.append(kula(SS, sr, r, "e", skala=sk, segm=18, n=10, bez_decymacji=True, tony=[{"ny": [-1.01, -0.12], "ton": "ed"}]))
    cz.append(blik(SS, sr, r, sk, (-0.50, 0.55, 0.62), 46, 0.034, "ej", wys=0.012, skret=30.0, segm=8))
    for dx, dz in ((-0.115, 0.045), (0.0, 0.075), (0.115, 0.045), (-0.060, 0.165), (0.060, 0.165), (0.150, 0.150)):
        d = (dx / (r * sk[0]), 0.0, dz / (r * sk[2]))
        h = math.sqrt(max(0.0, 1.0 - d[0] ** 2 - d[2] ** 2))
        n = _jedn((d[0] / sk[0], h / sk[1], d[2] / sk[2]))
        cz.append(guzik(SS, (sr[0] + dx, sr[1] + h * r * sk[1] + 0.001, sr[2] + dz), n, 0.030, ("sd", "sd", "sd"), plaski=0.28, segm=8))
    # pasek przez podbicie z nitami
    pts = []
    for i in range(11):
        k = math.radians(2 + 176 * i / 10.0)
        c, s_ = math.cos(k), math.sin(k)
        pts.append((BX + 0.322 * math.copysign(abs(c) ** 0.72, c), 0.190 + 0.180 * abs(s_) ** 0.8, 0.150 + 0.120 * s_))
    cz.append(loft(SS, pts, [0.058, 0.066] + [0.080] * 7 + [0.066, 0.058], 0.034, "e", n=3.2, segm=8, szer=(0, 0.25, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.70, 1.01], "ton": "ej"}, {"kat": [150, 181], "ton": "ed"}, {"kat": [0, 30], "ton": "ed"}]))
    for zn in (1, -1):
        cz.append(guzik(SS, (BX + 0.345 * zn, 0.205, 0.150), (zn, 0.1, 0), 0.052, ("sd", "s", "sd"), plaski=0.40, segm=9))
        cz.append(guzik(SS, (BX + 0.360 * zn, 0.205, 0.150), (zn, 0.1, 0), 0.032, ("e", "ej", "ed"), plaski=0.55, segm=7))
    return S_K.rzecz("buty", "Chodaki i Podkolanówki Szefa", "Master Chef Clogs", _pole(4), {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 2000, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl,pryzmat", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def szef():
    return S_K.zestaw("Mag", [szef_helm(), szef_klata(), szef_rekawice(), szef_pas(), szef_buty()])


UNIQUE = {"unique_kapitan": kapitan, "unique_kosmokot": kosmokot, "unique_szef": szef}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in UNIQUE.items():
        zg.ZESTAWY[id_] = fn
