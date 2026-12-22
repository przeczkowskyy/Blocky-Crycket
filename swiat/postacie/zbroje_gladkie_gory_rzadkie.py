# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — rzadkie sety GÓR, Lv 45 (D-319, Karol 21.12.2026: „Robimy modele 3D i budujemy”). Opis zlecenia i
poprzeczka jakości: swiat/postacie/ZLECENIE_GORY.md; skarbiec brył: zbroje_gladkie_gory_legendy.py i _epickie.py.

Ikony: assets/refs/przedmioty_gory/sety/<id>.jpg (pola 900 × 900: hełm, klata, rękawice, pas, buty, broń, tarcza).
To ubrania, nie potwory: Ratownik Szczytów (Wojownik: kask z czołówką, puchowa kurtka z odciskiem łapy), Wspinacz
(Zwiadowca: kask z goglami, uprząż z ekspresami, zwój liny), Zielarka Hal (Mag: kapelusz z szarotką, szata z ziołami).
Bez świecenia i efektów; najwyżej jedna kołysząca się część na set. Zero liter, cyfr i krzyża medycznego.

Nowe bryły (do użycia w następnych setach — nie zależą od konkretnej zbroi):
- `Skos(P0, pierscienie)` — skorupa kasku / czapki z pierścieni pochylonych (przód wyżej niż kark), w dowolnej superelipsie;
  `punkt(kat, u, wys)`, `przod(x, y, wys)` → (punkt, normalna) do ozdób, `opaska(...)` — pasek po obwodzie,
- `pikowana(szwy, ...)` — bryła puchowa: poziome wałki pikowania między szwami (`Oslona` z pierścieniami na szwach),
- `lapka(...)` — odcisk kociej łapy (poduszka i cztery palce) na dowolnej powierzchni,
- `karabinek(...)` — karabinek z zamkiem w drugim kolorze, `ramka(...)` — prostokątna klamra o obłych rogach,
- `pasek(...)` — taśma / rzemień po łamanej, `sznurowanie(...)` — krzyże sznurówek z oczkami.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_rzadki_ratownik (tak samo _wspinacz i _zielarka)
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_gory_epickie import SZP, _pas_po, _uklad, pierscien_z, po_lamanej, zajaczek
from swiat.postacie.zbroje_gladkie_gory_legendy import (Obwod, Oslona, OslonaX, _arkusz, _dod, _il, _jedn, _mies, _na, _pole, _przod, _rozn,
                                                        _sk, klebek, plyta, polysk, sznur)
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, _s
from swiat.postacie.zbroje_gladkie_pustynia import ZestawRzadki

loft, kula, lustro = ZG.loft, ZG.kula, ZG.lustro
RX, BX = SZ.RX, SZ.BX
KLATA_KW = dict(zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# =========================================================================== nowe bryły wspólne
class Skos:
    """Skorupa z pierścieni superelipsy pochylonych wokół osi X: pierscienie = [(s, fi, a, b, n)] od dołu, s = droga po osi,
    fi = pochylenie (° — przód wyżej niż tył). Kąty jak w `Oslona`: 0 = lewy bok kota, 90 = tył, 270 = przód."""

    def __init__(self, P0, pierscienie):
        self.s, fi, self.a, self.b, self.n = (list(v) for v in zip(*pierscienie))
        T = [(0.0, math.cos(math.radians(f)), -math.sin(math.radians(f))) for f in fi]
        P = [tuple(P0), _dod(P0, T[0], self.s[1] - self.s[0])]
        for i in range(1, len(fi) - 1):
            P.append(_dod(P[i - 1], T[i], self.s[i + 1] - self.s[i - 1]))
        self.P, m = P, len(P)
        self.T = [_jedn(_rozn(P[min(i + 1, m - 1)], P[max(i - 1, 0)])) for i in range(m)]

    def _w(self, X, u):
        i = min(len(self.P) - 2, max(0, int(u)))
        f = min(1.0, max(0.0, u - i))
        p, q = X[i], X[i + 1]
        return _mies(p, q, f) if isinstance(p, tuple) else p + (q - p) * f

    def bryla(self, S, ton, tony=None, segm=20, konce=SZP, **kw):
        return loft(S, self.P, self.a, self.b, ton, n=self.n, segm=segm, konce=konce, bez_decymacji=True, tony=tony or [], **kw)

    def _pkt(self, x, zl, u):
        """x w bok, zl w tył w płaszczyźnie pierścienia u."""
        c, T = self._w(self.P, u), _jedn(self._w(self.T, u))
        return (c[0] + x, c[1] + T[2] * zl, c[2] - T[1] * zl)

    def punkt(self, kat, u, wys=0.0):
        a, b, n = self._w(self.a, u), self._w(self.b, u), self._w(self.n, u)
        k = math.radians(kat)
        x, z = (math.copysign(abs(v) ** (2.0 / n), v) for v in (math.cos(k), math.sin(k)))
        gx, gz = math.copysign(abs(x) ** (n - 1.0), x) / a, math.copysign(abs(z) ** (n - 1.0), z) / b
        d = math.hypot(gx, gz) or 1.0
        return self._pkt(a * x + gx / d * wys, b * z + gz / d * wys, u)

    def _czolo(self, x, y, zn):
        import numpy as np
        us = np.linspace(0.0, len(self.P) - 1.0, 240)
        yy, pp = [], []
        for u in us:
            a, b, n = self._w(self.a, u), self._w(self.b, u), self._w(self.n, u)
            if abs(x) >= a * 0.999:
                continue
            p = self._pkt(x, -zn * b * (1.0 - (abs(x) / a) ** n) ** (1.0 / n), u)
            if yy and p[1] <= yy[-1]:
                continue
            yy.append(p[1])
            pp.append(p)
        return tuple(float(np.interp(y, yy, [p[i] for p in pp])) for i in range(3))

    def przod(self, x, y, wys=0.0, tyl=False):
        """(punkt, normalna) na przedniej (tylnej) połowie skorupy dla danych x i y."""
        zn = -1.0 if tyl else 1.0
        e = 0.02
        n = _jedn(_il(_rozn(self._czolo(x + e, y, zn), self._czolo(x - e, y, zn)), _rozn(self._czolo(x, y + e, zn), self._czolo(x, y - e, zn))))
        n = tuple(v * zn for v in n)
        return _dod(self._czolo(x, y, zn), n, wys), n

    def opaska(self, S, u, h, gr, wys, tony, ile=29, start=270.0, obrot=360.0, segm=8, n=3.6, fala=None):
        """Pasek po obwodzie na pierścieniu u (h / gr = pół wysokości i grubości), start na kącie `start`."""
        pts = []
        for i in range(ile):
            k = start + obrot * i / (ile - 1.0)
            pts.append(self.punkt(k, u + (fala(k) if fala else 0.0), wys))
        return pasek(S, pts, (0, 1, 0), h, gr, tony, segm=segm, n=n)


def pasek(S, pts, szer, w, gr, tony, segm=8, n=3.4, ile=0, konce=SZP, dod=()):
    """Taśma, rzemień, lamówka: w / gr = pół szerokości i grubości (liczba albo lista), tony = (baza, brzeg jasny, brzeg w cieniu)."""
    ton, j, d = tony
    kr = 360.0 / segm
    return loft(S, pts, w, gr, ton, n=n, segm=segm, szer=szer, konce=konce, ile=ile, bez_decymacji=True,
                tony=[{"kat": [0, kr], "ton": j}, {"kat": [360 - kr, 360], "ton": j}, {"kat": [180 - kr, 180 + kr], "ton": d}] + list(dod))


def pikowana(szwy, wyp, n, X=0.0, srodki=(0.0, 0.17, 0.50, 0.83), C=0.0):
    """Puchowa bryła: szwy = [(y, a, b)…] od dołu, między nimi wałki wypchnięte o `wyp` (liczba albo lista na wałek; 0 = gładko),
    n = wykładnik (liczba albo lista na szew). Zwraca `Oslona` / `OslonaX` z pierścieniami dokładnie na szwach i wałkach."""
    m = len(szwy)
    nn = n if isinstance(n, (list, tuple)) else [n] * m
    ww = wyp if isinstance(wyp, (list, tuple)) else [wyp] * (m - 1)
    R = []
    for i in range(m - 1):
        (y0, a0, b0), (y1, a1, b1) = szwy[i], szwy[i + 1]
        for u in srodki:
            f = 0.0 if u == 0.0 else (1.0 if abs(u - 0.5) < 0.2 else 0.74)
            R.append((y0 + (y1 - y0) * u, a0 + (a1 - a0) * u + ww[i] * f, b0 + (b1 - b0) * u + ww[i] * f, nn[i] + (nn[i + 1] - nn[i]) * u))
    R.append(tuple(szwy[-1]) + (nn[-1],))
    Y, A, B, N = (list(v) for v in zip(*R))
    kw = dict(Y=Y, A=A, B=B, C=[C] * len(Y), N=N, ile=2)
    O = OslonaX(X, **kw) if X else Oslona(**kw)
    O.ys = Y
    return O


def blask(S, p, nrm, a, b, ton, obrot=0.0, gr=0.010, segm=8, wpust=0.050):
    """Plamka połysku, palec odcisku, kropka: owal na powierzchni z głęboko wpuszczonym, zwężonym spodem (cienkie krążki
    `zajaczek` widziane z ukosa dają w kontroli fałszywe trafienia odległych detali twarzy)."""
    N, A, B = _uklad(nrm)
    k = math.radians(obrot)
    A = _dod(tuple(v * math.cos(k) for v in A), B, math.sin(k))
    return loft(S, [_dod(p, N, -wpust), _dod(p, N, -0.006), _dod(p, N, gr)], [a * 0.45, a, a * 0.82], [b * 0.45, b, b * 0.82], ton, n=2.0, segm=segm, szer=A,
                konce=SZP, bez_decymacji=True)


def lapka(S, na, x0, y0, r, ton="w", gr=0.012, wys=0.0):
    """Odcisk kociej łapy: na(x, y) → (punkt, normalna) na powierzchni, x0 / y0 = środek, r = promień całego odcisku.
    Przesunięcia liczone w płaszczyźnie stycznej, więc odcisk nie rozciąga się na pochyłej kopule."""
    cz = []
    pts, ww = [], []
    p0, nn = na(x0, y0)
    B0 = _jedn(_dod((0, 1, 0), nn, -nn[1]))
    A0 = _il(B0, nn)

    def na_(dx, dy):
        q = _dod(_dod(p0, A0, dx), B0, dy)
        return na(q[0], q[1])
    for v, w in ((-0.70, 0.30), (-0.54, 0.58), (-0.22, 0.60), (0.04, 0.40), (0.19, 0.14)):
        p, n = na_(0.0, v * r)
        pts.append(_dod(p, n, wys))
        ww.append(w * r)
    n0 = na_(0.0, -0.2 * r)[1]
    cz.append(loft(S, pts, ww, [gr * 0.7, gr, gr, gr, gr * 0.7], ton, n=2.2, segm=6, szer=_il((0, 1, 0), n0), konce=SZP, bez_decymacji=True))
    for dx, dy, a, b, o in ((0.26, 0.68, 0.225, 0.315, -6), (0.74, 0.27, 0.200, 0.290, -26)):
        for zn in (1, -1):
            p, n = na_(dx * r * zn, dy * r)
            cz.append(blask(S, _dod(p, n, wys), n, a * r, b * r, ton, obrot=o * zn, gr=gr, segm=8))
    return cz


KSZTALT_KARABINKA = ((0.02, 0.0), (-0.30, -0.035), (-0.44, -0.16), (-0.46, -0.40), (-0.52, -0.70), (-0.46, -0.90), (-0.22, -1.0), (0.18, -1.0),
                     (0.46, -0.92), (0.54, -0.74), (0.46, -0.45), (0.36, -0.16), (0.24, -0.035), (0.02, 0.0))


def karabinek(S, p, gora, nrm, h, w, r, tony=("s", "sj", "sd"), zamek=None, segm=6, zn=1.0):
    """Karabinek zawieszony w punkcie p (wierzch), w płaszczyźnie prostopadłej do `nrm`: h = wysokość, w = szerokość, r = grubość
    drutu; `zamek` = tony tulejki zamka po stronie zn (domyślnie jak pałąk)."""
    N = _jedn(nrm)
    B = _jedn(_dod(gora, N, -_sk(gora, N)))
    A = tuple(v * zn for v in _il(B, N))

    def q(u, v, d=0.0):
        return _dod(_dod(_dod(p, A, u * w), B, v * h), N, d)
    ton, j, d = tony
    L = _jedn(_dod(_dod(B, A, -0.4 * zn), N, 0.7))
    kreski = [{"n": list(L) + [0.62], "ton": j}, {"n": [-v for v in L] + [0.55], "ton": d}]
    cz = [loft(S, [q(u, v) for u, v in KSZTALT_KARABINKA], r, r, ton, n=2.0, segm=segm, szer=N, konce=SZP, bez_decymacji=True, tony=kreski)]
    t2 = zamek or tony
    pts = [q(0.40, -0.26), q(0.415, -0.30), q(0.475, -0.52), q(0.485, -0.56)]
    cz.append(loft(S, pts, [r * 1.1, r * 1.6, r * 1.6, r * 1.1], [r * 1.1, r * 1.6, r * 1.6, r * 1.1], t2[0], n=2.6, segm=segm, szer=N, konce=SZP, bez_decymacji=True,
                   tony=[{"n": list(L) + [0.62], "ton": t2[1]}, {"n": [-v for v in L] + [0.55], "ton": t2[2]}]))
    return cz


def ramka(S, c, nrm, gora, a, b, r, tony=("s", "sj", "sd"), gr=None, ile=16, rog=0.42, segm=6):
    """Prostokątna klamra o obłych rogach: a × b = półosie środka drutu, r = pół szerokości drutu, gr = pół grubości."""
    N = _jedn(nrm)
    B = _jedn(_dod(gora, N, -_sk(gora, N)))
    A = _il(B, N)
    pts = []
    for i in range(ile + 1):
        k = 2 * math.pi * (i + 0.5) / ile
        x, y = (math.copysign(abs(v) ** rog, v) for v in (math.cos(k), math.sin(k)))
        pts.append(_dod(_dod(c, A, x * a), B, y * b))
    ton, j, d = tony
    L = _jedn(_dod(_dod(N, B, 0.8), A, -0.3))
    return loft(S, pts, gr or r, r, ton, n=2.8, segm=segm, szer=N, konce=SZP, bez_decymacji=True,
                tony=[{"n": list(L) + [0.72], "ton": j}, {"n": [-v for v in B] + [0.60], "ton": d}])


def oczko(S, p, nrm, r, tony=("s", "sj"), srodek=None, segm=7, gr=0.022):
    """Nit albo oczko: krótki walec ze ściętym brzegiem (i ciemnym środkiem)."""
    N = _jedn(nrm)
    return loft(S, [_dod(p, N, -0.008), _dod(p, N, gr * 0.75), _dod(p, N, gr)], [r, r, r * 0.55], [r, r, r * 0.55], tony[0], n=2.0, segm=segm,
                szer=_uklad(N)[1], konce=SZP, bez_decymacji=True, tony=[{"t": [0.5, 0.97], "ton": tony[1]}, {"t": [0.98, 1.01], "ton": srodek or tony[1]}])


def sznurowanie(S, na, rzedy, dx, dy, r, tony, oczka=("s", "sj"), r_oczka=0.030, srodek=None, wys=0.022):
    """Krzyże sznurówek: na(x, y, wys) → punkt; rzedy = lista y środków krzyży, dx / dy = połowa rozstawu oczek i wysokości krzyża."""
    ton, j, d = tony
    cz = []
    for y in rzedy:
        for zn in (1, -1):
            pts = [na(dx * zn * (1 - 2 * u), y + dy * (1 - 2 * u), wys + (0.030 if zn > 0 else 0.010) * math.sin(math.pi * u)) for u in (0.0, 0.3, 0.7, 1.0)]
            cz.append(loft(S, pts, r, r * 0.8, ton, n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                           tony=[{"ny": [0.4, 1.01], "ton": j}, {"ny": [-1.01, -0.4], "ton": d}]))
            for e in (1, -1):
                q, q2 = na(dx * 1.10 * zn, y + dy * e, 0.0), na(dx * 1.10 * zn, y + dy * e, 0.05)
                cz.append(oczko(S, q, _rozn(q2, q), r_oczka, oczka, srodek))
    return cz


def _pas_skorzany(S, tony, wew, Y0=0.665, Y1=0.875, rant=0.016, A=0.862):
    """Pas ze skóry albo taśmy z dwoma rantami: tony = (baza, rant górny, rant dolny), wew = wnętrze. Zwraca (część, Obwod)."""
    CZ = SZ.Pas.CZ
    ys = (Y0, Y0 + 0.018, Y0 + 0.042, Y0 + 0.050, Y1 - 0.050, Y1 - 0.042, Y1 - 0.018, Y1)
    aa = [A - 0.030, A, A, A - rant, A - rant, A, A, A - 0.030]
    cz = loft(S, [(0, y, CZ) for y in ys], aa, [v - 0.110 for v in aa], tony[0], n=6.0, segm=28, konce=SZP, bez_decymacji=True,
              tony=[{"y": [Y1 - 0.046, Y1 - 0.012], "ton": tony[1]}, {"y": [Y0 + 0.012, Y0 + 0.046], "ton": tony[2]},
                    {"ny": [0.9, 1.01], "ton": wew}, {"ny": [-1.01, -0.3], "ton": wew}])
    return cz, Obwod(Oslona([0.6, 0.77, 0.95], [A - 0.012] * 3, [A - 0.122] * 3, [CZ] * 3, [6.0] * 3, ile=3), (Y0 + Y1) / 2.0)


def _petla(S, ob, s, w, tony, Y0=0.665, Y1=0.875, dol=0.035, gr=0.024):
    """Szlufka przełożona przez pas w miejscu s obwodu (w = pół szerokości), sięga o `dol` pod pas."""
    ton, j, d = tony
    YS = (Y0 + Y1) / 2.0
    return loft(S, [ob.punkt(s, q, y) for q, y in ((-0.01, Y1 + 0.028), (0.042, Y1 + 0.024), (0.060, Y1 - 0.025), (0.062, YS), (0.062, Y0 + 0.02), (0.056, Y0 - dol))],
                [w * 0.95, w, w, w, w * 0.97, w * 0.82], gr, ton, n=3.0, segm=8, szer=ob.styczna(s), konce=SZP, bez_decymacji=True,
                tony=[{"kat": [0, 45], "ton": d}, {"kat": [135, 180], "ton": j}, {"t": [0.86, 1.01], "ton": d}, {"ny": [0.5, 1.01], "ton": j}])


# =========================================================================== RATOWNIK SZCZYTÓW (Wojownik, Góry, rzadki Lv 45)
# Czerwony kask z daszkiem, czołówką na opasce, odciskiem łapy i paskiem pod brodą; puchowa kurtka w wałkach z niebieskimi
# barkami, kieszeniami i rąbkiem, zamkiem i łapą na piersi; rękawice z grafitowymi palcami i karabinkiem; skórzany pas ze
# zwojem liny i dwoma karabinkami; karmelowe buty z rakami. Broń: Czekan, tarcza: Łopata Lawinowa.
PR = {"r": "E0413A", "rj": "F56A58", "rd": "AE2F40", "rc": "6E2233", "rs": "FFA08C",                 # czerwień kasku i kurtki
      "b": "5585BC", "bj": "88B6E2", "bd": "405A92",                                                # niebieskie wstawki
      "g": "646777", "gj": "9096A6", "gd": "44465A", "gc": "2C2D3E",                                # grafit
      "t": "566872", "tj": "82969F", "td": "3B4854",                                                # opaska czołówki
      "s": "A9B4C2", "sj": "E2E8EE", "sd": "6F7A90",                                                # stal
      "w": "FFFFFF", "y": "FFD070", "yj": "FFF4CF", "yd": "EFA238",                                 # odcisk łapy, szkło lampy
      "k": "9A5E42", "kj": "C08860", "kd": "6A4034", "kc": "45282A",                                # skóra pasa
      "h": "C99A62", "hj": "EAC892", "hd": "93663F",                                                # lina
      "o": "BE8240", "oj": "DEA860", "od": "865434",                                                # karmelowe buty
      "u": "F3AFA0", "c": "241F2E"}
R_ = ZestawRzadki("gory_rzadki_ratownik", "Ratownik Szczytów", "wojownik", _arkusz("gory_rzadki_ratownik"), PR, "FFFFFF", "FFFFFF", uszy="r")
CZERW, STAL, GRAF = ("r", "rj", "rd"), ("s", "sj", "sd"), ("g", "gj", "gd")

KASK = [(-0.004, 16, 0.80, 0.72, 3.3), (0.0, 16, 1.05, 0.97, 3.3), (0.025, 16, 1.115, 1.035, 3.3), (0.095, 15.5, 1.115, 1.035, 3.3), (0.125, 15, 1.075, 1.00, 3.4),
        (0.30, 14, 1.10, 1.03, 3.8), (0.47, 11, 1.085, 1.01, 3.8), (0.62, 8, 1.01, 0.93, 3.4), (0.76, 5, 0.88, 0.80, 2.9),
        (0.865, 3, 0.69, 0.62, 2.6), (0.935, 1, 0.45, 0.40, 2.3), (0.97, 0, 0.18, 0.16, 2.1)]
KARK = [(-0.004, 26, 0.78, 0.70, 3.4), (0.0, 26, 1.00, 0.93, 3.4), (0.03, 26, 1.045, 0.97, 3.4), (0.10, 25, 1.045, 0.97, 3.4), (0.42, 18, 1.03, 0.78, 3.4)]


def _paski_pod_brode(S, tony, klamra, x0=0.0):
    """Paski kasku: z przodu i z tyłu skroni schodzą się przy policzku w trójkątnej klamrze, dalej jeden pasek pod brodą."""
    cz = []
    for zn in (1, -1):
        cz.append(pasek(S, [(x * zn, y, z) for x, y, z in ((1.02, 2.95, 0.50), (0.945, 2.74, 0.50), (0.925, 2.44, 0.45), (0.935, 2.14, 0.33))], (0, 0, 1),
                        0.064, 0.030, tony, n=2.6, ile=10))
        cz.append(pasek(S, [(x * zn, y, z) for x, y, z in ((1.00, 2.62, -0.34), (0.945, 2.44, -0.17), (0.925, 2.26, 0.07), (0.935, 2.14, 0.25))], (0, 0, 1),
                        0.062, 0.030, tony, n=2.6, ile=8))
        cz.append(plyta(S, (0.935 * zn, 2.115, 0.295), (zn, 0.0, 0.15), (0, 1, 0), 0.118, 0.118, 0.064, klamra, segm=6, obrot=30)[0])
        cz.append(pasek(S, [(x * zn, y, z) for x, y, z in ((0.945, 2.08, 0.31), (0.955, 1.95, 0.45), (0.895, 1.860, 0.660), (0.610, 1.812, 0.825), (0.24, 1.795, 0.880), (0.0, 1.793, 0.885))],
                        (0, 0.75, 0.65), 0.056, 0.030, tony, n=2.6, ile=14))
    return cz


def ratownik_helm():
    """Kask ratownika: gładka czerwona skorupa z daszkiem i osłoną karku, opaska z klamerką, wielka czołówka na środku czoła,
    biały odcisk łapy przy uchu, grafitowe paski z klamrami i osłoną brody."""
    S = "Helm"
    K, T = Skos((0, 2.77, 0.06), KASK), Skos((0, 2.60, -0.18), KARK)
    TT = [{"ny": [0.66, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.10], "ton": "rd"}, {"ny": [-1.01, -0.70], "ton": "c"}]
    cz = [K.bryla(S, "r", TT, segm=24), T.bryla(S, "r", TT[1:], segm=24)]
    # rant skorupy (jasna krawędź z ikony) i daszek
    cz.append(K.opaska(S, 2.5, 0.050, 0.030, 0.004, ("r", "rj", "rd"), ile=29, start=90.0, segm=6))
    cz.append(T.opaska(S, 2.5, 0.046, 0.030, 0.004, ("rd", "r", "rc"), ile=17, start=350.0, obrot=200.0, segm=6))
    pts = [_dod(K.przod(x, y)[0], (0, 0.0, 1), 0.02) for x, y in ((-0.98, 2.965), (-0.86, 3.030), (-0.55, 3.080), (0.0, 3.098), (0.55, 3.080), (0.86, 3.030), (0.98, 2.965))]
    cz.append(pasek(S, pts, (0, -0.13, 1.0), [0.03, 0.105, 0.155, 0.175, 0.155, 0.105, 0.03], [0.02, 0.040, 0.045, 0.045, 0.045, 0.040, 0.02], ("r", "rj", "rd"), segm=10,
                    n=2.6, ile=13, dod=[{"ny": [0.5, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.3], "ton": "rd"}]))
    # szwy skorupy od uszu do tyłu, plamy połysku
    for zn in (1, -1):
        cz.append(loft(S, [K.punkt(90 + 34 * zn, 5.55 + 4.0 * i / 8.0, 0.003) for i in range(9)], [0.006] + [0.017] * 7 + [0.006], 0.013, "rd", n=2.0, segm=4, konce=SZP,
                       bez_decymacji=True))
        p = K.punkt(270 + 62 * zn, 4.0)
        cz.append(oczko(S, p, _rozn(K.punkt(270 + 62 * zn, 4.0, 0.1), p), 0.042, ("g", "gj"), gr=0.030))
    for x, y, a, b, o in ((-0.40, 3.590, 0.150, 0.062, 16), (-0.155, 3.650, 0.055, 0.045, 5)):
        p, n = K.przod(x, y)
        cz.append(blask(S, p, n, a, b, "rs", obrot=o, gr=0.008))
    # opaska i czołówka
    U = 5.25
    cz.append(K.opaska(S, U, 0.088, 0.026, 0.014, ("t", "tj", "td"), ile=33, start=90.0))
    for x in (0.47, -0.47):                                            # klamerki opaski
        q = min((K.punkt(k, U) for k in range(200, 341, 2)), key=lambda p: abs(p[0] - x))
        n = K.przod(x, q[1])[1]
        cz.append(plyta(S, _dod(q, n, 0.012), n, (0, 1, 0), 0.066, 0.120, 0.052, ("s", "sj", "sd", "g"), segm=8, n=5.0, wierzch=0.84)[0])
    C = K.punkt(270, U)
    NL = _jedn((0.0, 0.10, 1.0))
    GL = _uklad(NL)[2]

    def os_(d, dy=0.0):
        return _dod(_dod(C, NL, d), GL, dy)
    cz.append(loft(S, [os_(-0.06), os_(0.075), os_(0.105)], [0.300, 0.300, 0.265], [0.205, 0.205, 0.175], "g", n=4.6, segm=16, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"n": list(GL) + [0.5], "ton": "gj"}, {"n": [-v for v in GL] + [0.4], "ton": "gd"}]))
    cz.append(loft(S, [os_(d) for d in (0.08, 0.10, 0.205, 0.220, 0.345)], [0.205, 0.215, 0.215, 0.245, 0.245], [0.205, 0.215, 0.215, 0.245, 0.245], "g", n=2.0, segm=18,
                   szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"n": [-0.35, 0.80, 0.0, 0.62], "ton": "gj"}, {"n": [0.3, -0.85, 0.0, 0.55], "ton": "gd"}, {"bez_konca": 1, "t": [2, 3], "ton": "g"}]))
    ob = [_dod(_dod(os_(0.345), (1, 0, 0), math.cos(k) * 0.238), GL, math.sin(k) * 0.238) for k in (2 * math.pi * i / 18.0 for i in range(19))]
    cz.append(loft(S, ob, 0.040, 0.040, "gj", n=2.4, segm=6, szer=NL, konce=SZP, bez_decymacji=True, tony=[{"n": [0.35, -0.75, 0.2, 0.45], "ton": "g"}]))
    for d, r, t in ((0.352, 0.206, "yd"), (0.362, 0.172, "y"), (0.371, 0.108, "yj")):    # szkło: trzy kręgi, bez świecenia
        cz.append(loft(S, [os_(d - 0.08), os_(d - 0.02), os_(d)], [r * 0.6, r, r * 0.94], [r * 0.6, r, r * 0.94], t, n=2.0, segm=18, szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
    cz.append(blask(S, _dod(os_(0.372, 0.105), (1, 0, 0), -0.100), NL, 0.040, 0.026, "w", obrot=30, segm=6))
    cz.append(kula(S, _dod(os_(0.09, 0.175), (1, 0, 0), 0.215), 0.045, "s", segm=7, n=4, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "sj"}]))
    # odcisk łapy nad opaską, po lewej stronie kota (na ikonie po prawej)
    cz += lapka(S, K.przod, 0.560, 3.530, 0.205, "w")
    # paski
    cz += _paski_pod_brode(S, ("g", "gj", "gd"), ("g", "gj", "gd", "gd"))
    cz.append(pasek(S, [(x, y, z) for x, y, z in ((-0.36, 1.800, 0.860), (-0.30, 1.798, 0.878), (0.0, 1.790, 0.895), (0.30, 1.798, 0.878), (0.36, 1.800, 0.860))], (0, 0.75, 0.65),
                    [0.055, 0.084, 0.088, 0.084, 0.055], [0.02, 0.044, 0.046, 0.044, 0.02], ("gd", "gj", "gc"), segm=8, ile=11))
    return R_.rzecz("helm", "Kask z Czołówką", "Summit Rescue Headlamp Helmet", _pole(0), {S: _s("Head", 6000)}, cz, {}, {}, None, uszy=R_.uszy,
                    okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


# --------------------------------------------------------------------------- klata
def _tony_puchu(ton="r", j="rj", d="rd"):
    return [{"ny": [0.50, 1.01], "ton": j}, {"ny": [-1.01, -0.50], "ton": d}]


def ratownik_klata():
    """Puchowa kurtka: wałki pikowania, wysoki rozchylony kołnierz z jasnym brzegiem, stalowy zamek z suwakiem, niebieskie
    barki, skośne kieszenie i rąbek, biały odcisk łapy na piersi; bufiaste rękawy z kieszonką i niebieskim mankietem."""
    S, SD, SG, SR = "Klata", "Poly", "Rekaw_Gora", "Rekaw"
    O = pikowana([(0.860, 0.835, 0.720), (1.050, 0.835, 0.720), (1.250, 0.835, 0.725), (1.870, 0.76, 0.62)], [0.052, 0.060, 0.060], [6.0, 6.0, 4.8, 3.4], srodki=(0.0, 0.14, 0.45, 0.80))
    cz = [O.bryla(S, "r", _tony_puchu(), segm=26, konce=SZP)]
    cz.append(_pas_po(S, O, 1.662, 27, 0.055, 0.024, 0.008, "b", [{"ny": [0.5, 1.01], "ton": "bj"}, {"ny": [-1.01, -0.5], "ton": "bd"}], od=0.59, do=1.41, segm=8))
    # zamek: ciemna zakładka, stalowe ząbki, suwak z języczkiem
    ZZ = _przod(O, 0.0, 1.36)[2] + 0.012

    def zam(siatka, y0, y1, z0, z1, ile):
        pts = [(0.0, y0 + (y1 - y0) * i / (ile - 1.0), z0 + (z1 - z0) * i / (ile - 1.0)) for i in range(ile)]
        cz.append(loft(siatka, [_dod(pts[0], (0, 0, 1), -0.012), _dod(pts[-1], (0, 0, 1), -0.012)], 0.092, 0.030, "rc", n=3.4, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
        cz.append(loft(siatka, pts, 0.040, 0.034, "s", n=2.6, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                       tony=[{"t": [i / (ile - 1.0) - 1e-3, i / (ile - 1.0) + 1e-3], "ton": "sd" if i % 2 else "sj"} for i in range(ile - 1)]))
    zam(S, 0.87, 1.565, ZZ, ZZ, 21)
    cz.append(loft(S, [(0, y, ZZ + z) for y, z in ((1.565, 0.012), (1.545, 0.052), (1.475, 0.056), (1.455, 0.030))], [0.050, 0.066, 0.062, 0.045], 0.026, "s", n=3.6, segm=8,
                   szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.2, 1.01], "ton": "sj"}, {"kat": [0, 45], "ton": "sd"}]))
    cz.append(ramka(S, (0, 1.420, ZZ + 0.070), (0, 0.05, 1), (0, 1, 0), 0.034, 0.055, 0.014, STAL, ile=10))
    # kieszenie: skośne niebieskie wypustki
    for zn in (1, -1):
        pts = [_przod(O, x * zn, y, 0.030) for x, y in ((0.480, 1.215), (0.535, 1.105), (0.590, 0.985))]
        cz.append(pasek(S, pts, (1, 0.45 * zn, 0), 0.044, 0.030, ("b", "bj", "bd") if zn < 0 else ("b", "bd", "bj")))
    # odcisk łapy na lewej piersi
    cz += lapka(S, lambda x, y: (_przod(O, x, y), _jedn(_rozn(_przod(O, x, y, 0.1), _przod(O, x, y)))), 0.440, 1.385, 0.185, "w", gr=0.018)
    for x, y, a, b_, o in ((-0.42, 1.440, 0.150, 0.036, 6), (-0.40, 1.190, 0.105, 0.022, 0), (0.26, 1.190, 0.075, 0.020, 0)):      # połysk
        q = _przod(O, x, y)
        cz.append(zajaczek(S, q, _rozn(_przod(O, x, y, 0.1), q), a, b_, "rs", obrot=o, gr=0.008, segm=8))
    # kołnierz: puchowy, z przodu rozchylony w V, jasna wypustka na brzegu
    kr = po_lamanej([(0.075, 1.590, 0.880), (0.28, 1.650, 0.925), (0.60, 1.725, 0.865), (0.90, 1.800, 0.560), (1.01, 1.845, 0.10), (0.965, 1.860, -0.38), (0.74, 1.860, -0.72),
                     (0.38, 1.860, -0.86), (0.0, 1.860, -0.875)])
    PT = [(i / 14.0) for i in range(15)]
    hh = lambda u: 0.085 + 0.060 * min(1.0, u / 0.32)                                                # noqa: E731
    for zn in (1, -1):
        L = [kr(u) for u in PT]
        L = [(x * zn, y, z) for x, y, z in L]
        cz.append(loft(S, L, [hh(u) for u in PT], [0.045] + [0.075] * 14, "r", n=2.6, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                       tony=[{"ny": [0.55, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.45], "ton": "rd"}]))
        cz.append(loft(S, [_dod(p, (0, 1, 0), hh(u)) for p, u in zip(L, PT)], 0.028, 0.040, "rj", n=2.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                       tony=[{"ny": [0.5, 1.01], "ton": "rs"}]))
    # --- dół kurtki pod pasem: wałek puchu i niebieski ściągacz
    P = Oslona(Y=[0.465, 0.480, 0.560, 0.572, 0.610, 0.670, 0.780, 0.865], A=[0.835, 0.868, 0.868, 0.825, 0.880, 0.820, 0.805, 0.80],
               B=[0.775, 0.810, 0.805, 0.762, 0.808, 0.728, 0.710, 0.69], C=[-0.018] * 8, N=[4.8] * 4 + [5.2] * 4, ile=2)
    P.ys = list(P.Y)
    cz.append(P.bryla(SD, "r", _tony_puchu() + [{"y": [0.46, 0.571], "ton": "b"}, {"y": [0.553, 0.585], "ton": "bd"}, {"y": [0.40, 0.482], "ton": "bd"}, {"ny": [-1.01, -0.9], "ton": "c"}], segm=26,
                      konce=SZP))
    zam(SD, 0.475, 0.66, 0.800, 0.780, 7)
    # --- rękawy: wałki, niebieski bark z jasnym szwem, kieszonka na zewnątrz (prawy = obrót o 180°), mankiet
    G = pikowana([(1.335, 0.300, 0.300), (1.500, 0.345, 0.345), (1.690, 0.345, 0.345), (1.900, 0.255, 0.255)], [0.050, 0.055, 0.045], [2.6] * 4, X=0.86)
    cz.append(G.bryla(SG, "r", _tony_puchu() + [{"y": [1.690, 2.0], "ton": "b"}, {"y": [1.690, 2.0], "ny": [0.55, 1.01], "ton": "bj"}, {"y": [1.690, 1.735], "ton": "bd"}], segm=18, konce=SZP))
    pl, _n = plyta(SG, (1.205, 1.560, 0.0), (1, 0.06, 0), (0, 1, 0), 0.128, 0.150, 0.085, ("b", "bj", "bd", "bd"), segm=8, n=5.0, wierzch=0.86)
    kl, _n = plyta(SG, (1.235, 1.650, 0.0), (1, 0.10, 0), (0, 1, 0), 0.142, 0.070, 0.085, ("bj", "bj", "bd", "bd"), segm=8, n=4.0, wierzch=0.86)
    cz += [pl, kl]
    L = pikowana([(1.150, 0.310, 0.310), (1.310, 0.335, 0.335), (1.480, 0.290, 0.290)], [0.050, 0.050], [2.6] * 3, X=0.86)
    cz.append(L.bryla(SR, "r", _tony_puchu(), segm=16, konce=SZP))
    M = OslonaX(0.86, Y=[1.060, 1.075, 1.160, 1.175], A=[0.300, 0.325, 0.325, 0.30], B=[0.300, 0.325, 0.325, 0.30], C=[0.0] * 4, N=[2.6] * 4, ile=2)
    M.ys = list(M.Y)
    cz.append(M.bryla(SR, "b", [{"ny": [0.4, 1.01], "ton": "bj"}, {"ny": [-1.01, -0.4], "ton": "bd"}, {"kat": [300, 350], "ny": [-0.4, 0.4], "ton": "bd"}], segm=16, konce=SZP))
    return R_.rzecz("klata", "Puchowa Kurtka z Odciskiem Łapy", "Summit Rescue Paw Jacket", _pole(1),
                    {S: _s("UpperTorso", 4600), SD: _s("LowerTorso", 1100), SG: _s("LeftUpperArm", 900, para="y180"), SR: _s("LeftLowerArm", 700, para="x")}, cz, {}, {}, None, **KLATA_KW)


# --------------------------------------------------------------------------- rękawice
def ratownik_rekawice():
    """Zimowe rękawice: czerwony grzbiet, grafitowe pękate palce i kciuk, miękka nakładka na kłykciach, mankiet z rzepem; przy
    prawej rękawicy wisi stalowy karabinek na czerwonej pętelce."""
    S, SK = "Rekawica", "Karabinek"
    O = OslonaX(RX, Y=[0.57, 0.66, 0.80, 0.90, 0.955, 0.985, 1.01, 1.09, 1.11, 1.14, 1.165, 1.18], A=[0.22, 0.315, 0.345, 0.325, 0.285, 0.285, 0.320, 0.322, 0.336, 0.336, 0.30, 0.20],
                B=[0.22, 0.300, 0.330, 0.315, 0.280, 0.280, 0.315, 0.317, 0.332, 0.332, 0.30, 0.20], C=[0.0] * 12, N=[2.6] * 12, ile=2)
    O.ys = list(O.Y)
    cz = [O.bryla(S, "r", [{"kat": [195, 225], "ton": "rj"}, {"kat": [315, 345], "ton": "rd"}, {"y": [0.955, 1.012], "ton": "rd"}, {"y": [0.5, 0.70], "ton": "g"},
                           {"y": [1.092, 1.3], "ton": "gd"}, {"y": [1.095, 1.12], "ton": "g"}, {"ny": [0.4, 1.01], "ton": "g"}], segm=18, konce=SZP)]
    for dx, r, y, z in ((-0.205, 0.140, 0.680, 0.195), (0.0, 0.153, 0.655, 0.230), (0.205, 0.140, 0.680, 0.195)):
        p, sk = (RX + dx, y, z), (0.98, 1.34, 1.05)
        cz.append(klebek(S, p, r, ("gj", "g", "g", "gd"), sk, segm=12, n=7))
        cz.append(zajaczek(S, _dod(p, (-r * 0.36, r * 0.30, r * 0.92)), (-0.35, 0.1, 1), 0.026, 0.050, "s", obrot=-10, segm=7))
    for zn in (1, -1):                                               # kciuk (ta sama siatka na obu łapach)
        cz.append(klebek(S, (RX + 0.325 * zn, 0.80, 0.07), 0.130, ("gj", "g", "g", "gd"), (0.82, 1.22, 1.0), segm=10, n=6))
    cz.append(plyta(S, (RX, 0.862, 0.292), (0, 0.10, 1), (0.10, 1, 0), 0.215, 0.084, 0.076, ("gd", "g", "gc", "gc"), segm=12, n=4.2, wierzch=0.86)[0])
    # rzep mankietu
    pts = [O.punkt(k, 1.050, 0.016) for k in (196, 214, 232, 250, 262)]
    cz.append(pasek(S, pts, (0, 1, 0), [0.036, 0.040, 0.040, 0.040, 0.030], 0.026, ("g", "gj", "gd"), segm=8))
    p = (-RX - 0.335, 1.030, 0.03)
    cz.append(loft(SK, [_dod(p, v) for v in ((0.03, 0.02, 0), (-0.03, 0.0, 0), (-0.045, -0.045, 0), (-0.03, -0.085, 0), (0.0, -0.09, 0))], 0.026, 0.018, "r", n=2.4, segm=6, szer=(0, 0, 1),
                   konce=SZP, bez_decymacji=True, tony=[{"ny": [0.2, 1.01], "ton": "rj"}]))
    cz += karabinek(SK, _dod(p, (-0.028, -0.055, 0)), (0, 1, 0), (-1, 0, 0), 0.340, 0.215, 0.023, STAL, ("g", "gj", "gd"))
    return R_.rzecz("rekawice", "Rękawice z Karabińczykiem", "Summit Rescue Clip Gloves", _pole(2), {S: _s("LeftHand", 2100, para="x"), SK: _s("RightHand", 280)}, cz, {}, {}, None,
                    glowna=S, zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def zwoj_liny(S, p, t, nz, pol, r, tony, obroty=2.55, segm=5, ile=52, kon=0.035):
    """Wiszący zwój liny: p = punkt zawieszenia, t = kierunek w bok, nz = na zewnątrz, pol = (a0, a1, b0, b1) półosie pętli."""
    pts = []
    for i in range(ile):
        u = i / (ile - 1.0)
        k = math.radians(90.0 + 360.0 * obroty * u)
        a, b = pol[0] + (pol[1] - pol[0]) * u, pol[2] + (pol[3] - pol[2]) * u
        pts.append(_dod(_dod(_dod(p, t, math.cos(k) * a), (0, 1, 0), -0.030 - b + math.sin(k) * b), nz, -0.020 + 0.040 * u))
    pts += [_dod(pts[-1], (0, -1, 0), kon * j) for j in (1, 2)]
    return sznur(S, pts, r, tony=tony, segm=segm, szer=nz), pts[-1]


def ratownik_pas():
    """Skórzany pas ze stalową klamrą i szlufką; na stalowym zaczepie kółko z dwoma karabinkami, po drugiej stronie zwój liny
    na pętli (kołysze się)."""
    S, SL = "Pas", "Lina"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    b, ob = _pas_skorzany(S, ("k", "kj", "kd"), "kc", A=0.900)
    cz, s0 = [b], ob.L / 2.0
    # koniec paska, dziurki, szlufka, klamra z bolcem
    cz.append(pasek(S, [ob.punkt(s0 + x, 0.020, YS) for x in (-0.10, 0.12, 0.30, 0.40, 0.46)], (0, 1, 0), [0.080, 0.080, 0.080, 0.070, 0.012], 0.028, ("k", "kj", "kd")))
    for x, w in ((-0.30, 0.0), (0.155, 0.046)):
        cz.append(zajaczek(S, ob.punkt(s0 + x, w), (0, 0, 1), 0.022, 0.024, "kc", gr=0.010, segm=7))
    cz.append(_petla(S, ob, s0 + 0.290, 0.046, ("kj", "hj", "k"), dol=0.012, gr=0.034))
    zk = CZ + 0.790 + 0.033
    cz.append(ramka(S, (0.0, YS, zk), (0, 0, 1), (0, 1, 0), 0.170, 0.142, 0.034, STAL, gr=0.030, ile=16))
    cz.append(loft(S, [(-0.165, YS, zk + 0.022), (0.0, YS, zk + 0.036), (0.085, YS, zk + 0.030)], [0.026, 0.024, 0.020], [0.022, 0.022, 0.016], "sj", n=2.4, segm=6, szer=(0, 1, 0),
                   konce=("szpic", "kopula"), kopula=0.7, bez_decymacji=True, tony=[{"ny": [-1.01, -0.3], "ton": "sd"}]))
    # stalowy zaczep, kółko i dwa karabinki (rozchylone jak na ikonie)
    s = s0 - 0.50
    cz.append(_petla(S, ob, s, 0.058, ("b", "bj", "bd"), dol=0.045))
    q = ob.punkt(s, 0.078, Y0 - 0.105)
    cz.append(pierscien_z(S, q, 0.070, 0.018, 0.018, "s", [{"n": [-0.35, 0.65, 0.60, 0.62], "ton": "sj"}, {"n": [0.35, -0.80, 0.1, 0.6], "ton": "sd"}], ile=12))
    for kx, dz, t, zn in ((-0.30, 0.020, STAL, -1.0), (0.24, 0.050, ("b", "bj", "bd"), 1.0)):
        cz += karabinek(S, _dod(q, (0.10 * kx, -0.045, dz)), (-kx, 1, 0), (0.1 * kx, 0.0, 1), 0.300, 0.165, 0.022, t, STAL if t[0] == "b" else ("g", "gj", "gd"), zn=zn)
    # zwój liny: pętla przez pas i trzy sploty niżej
    s = s0 + 0.60
    t, p = ob.styczna(s), ob.punkt(s, 0.150, Y0 - 0.050)
    nz = _jedn(_rozn(ob.punkt(s, 0.1), ob.punkt(s, 0.0)))
    pts = [ob.punkt(s, w, y) for w, y in ((0.00, Y1 + 0.040), (0.050, Y1 + 0.035), (0.080, Y1 - 0.010), (0.085, YS + 0.045), (0.085, YS), (0.085, YS - 0.045), (0.085, Y0 + 0.02),
                                          (0.095, Y0 - 0.030), (0.125, Y0 - 0.060))]
    for d in (-0.034, 0.034):
        cz.append(sznur(S, [_dod(v, t, d) for v in pts], 0.032, tony=("h", "hj", "hd"), segm=5, szer=(1, 0, 0)))
    lin, kon = zwoj_liny(SL, p, t, nz, (0.076, 0.150, 0.125, 0.205), 0.029, ("h", "hj", "hd"))
    cz.append(lin)
    cz.append(kula(SL, _dod(kon, (0, 1, 0), 0.008), 0.040, "h", skala=(1.0, 1.0, 1.0), segm=7, n=4, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "hj"}, {"ny": [-1.01, -0.3], "ton": "hd"}]))
    cz.append(loft(SL, [_dod(p, v) for v in (_dod(tuple(x * -0.085 for x in t), (0, -0.075, 0)), (0, -0.075, 0), _dod(tuple(x * 0.085 for x in t), (0, -0.075, 0)))], 0.044, 0.056, "hj",
                   n=2.6, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, 0.0], "ton": "h"}]))
    siatki = {S: _s("LowerTorso", 2000), SL: dict(_s("LowerTorso", 700), ruch=ZG.ruch((p[0], p[1] + 0.03, p[2]), (0, 0, 1), kat=3.5, okres=2.9, bieg_kat=9.0, bieg_okres=0.62))}
    return R_.rzecz("pas", "Pas ze Zwojem Liny", "Summit Rescue Rope Belt", _pole(3), siatki, cz, {}, {}, None, glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def ratownik_buty():
    """Wysokie karmelowe buty: grafitowy kołnierz i nosek, język, sznurowanie na haczykach, stalowe raki z zębami."""
    SG, SS = "But_Golen", "But_Stopa"
    G = OslonaX(BX, Y=[0.15, 0.24, 0.36, 0.50, 0.57], A=[0.285, 0.272, 0.270, 0.280, 0.27], B=[0.285, 0.272, 0.270, 0.280, 0.27], C=[0.0] * 5, N=[3.0] * 5, ile=5)
    cz = [G.bryla(SG, "o", [{"ny": [-1.01, -0.4], "ton": "od"}, {"kat": [310, 350], "ton": "od"}, {"kat": [195, 222], "ton": "oj"}, {"kat": [60, 120], "ton": "od"}, {"ny": [0.5, 1.01], "ton": "c"}], segm=18, konce=SZP)]
    cz.append(_pas_po(SG, G, 0.510, 19, 0.074, 0.036, 0.020, "g", [{"ny": [0.4, 1.01], "ton": "gj"}, {"ny": [-1.01, -0.4], "ton": "gd"}, {"t": [0.60, 0.72], "ton": "gd"}], n=3.4))
    na = lambda x, y, w: _przod(G, BX + x, y, w)                                                     # noqa: E731
    cz.append(loft(SG, [na(0, y, w) for y, w in ((0.24, 0.006), (0.36, 0.016), (0.50, 0.050), (0.595, 0.062), (0.625, 0.040))], [0.120, 0.122, 0.112, 0.105, 0.080],
                   [0.020, 0.024, 0.028, 0.030, 0.018], "oj", n=3.2, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"kat": [0, 46], "ton": "o"}, {"kat": [314, 360], "ton": "o"}]))
    cz += sznurowanie(SG, lambda x, y, w: na(x, y, w + 0.022), (0.300, 0.405), 0.150, 0.034, 0.018, GRAF, r_oczka=0.030)
    # stopa
    cz.append(loft(SS, [(BX, 0.170, -0.27), (BX, 0.185, -0.20), (BX, 0.205, 0.04), (BX, 0.212, 0.28), (BX, 0.200, 0.50)], [0.19, 0.262, 0.278, 0.285, 0.25],
                   [0.055, 0.095, 0.120, 0.122, 0.09], "o", n=2.8, segm=14, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.72, 1.01], "ton": "oj"}, {"ny": [-1.01, -0.1], "ton": "od"}]))
    cz.append(kula(SS, (BX, 0.165, 0.500), 1.0, "g", skala=(0.305, 0.195, 0.325), segm=16, n=9, bez_decymacji=True,
                   tony=[{"ny": [0.80, 1.01], "ton": "gj"}, {"ny": [-1.01, 0.05], "ton": "gd"}]))
    cz.append(zajaczek(SS, (BX - 0.105, 0.318, 0.625), (-0.30, 0.85, 0.42), 0.085, 0.038, "sj", obrot=18, segm=8))
    cz.append(kula(SS, (BX, 0.165, -0.185), 1.0, "g", skala=(0.275, 0.165, 0.165), segm=12, n=6, bez_decymacji=True, tony=[{"ny": [0.55, 1.01], "ton": "gj"}, {"ny": [-1.01, -0.1], "ton": "gd"}]))
    cz.append(loft(SS, [(BX, 0.108, z) for z in (-0.345, -0.30, 0.20, 0.60, 0.77, 0.83)], [0.21, 0.275, 0.298, 0.308, 0.265, 0.17], [0.030, 0.040, 0.040, 0.040, 0.040, 0.030], "gd", n=3.2,
                   segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "g"}, {"ny": [-1.01, -0.5], "ton": "gc"}]))
    cz += sznurowanie(SS, lambda x, y, w: (BX + x, 0.332 - 0.105 * (abs(x) / 0.28) ** 2.4 + w, 0.52 - y), (0.300, 0.405), 0.135, 0.034, 0.018, GRAF, r_oczka=0.028, wys=0.012)
    # raki: stalowa rama i zęby (dwa przednie wystają przed nosek)
    cz.append(loft(SS, [(BX, 0.062, z) for z in (-0.335, -0.29, 0.20, 0.60, 0.775, 0.835)], [0.215, 0.285, 0.310, 0.320, 0.275, 0.18], [0.016, 0.022, 0.022, 0.022, 0.022, 0.016], "s", n=3.2,
                   segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "sj"}, {"ny": [-1.01, -0.3], "ton": "sd"}]))
    for x, z, kx, kz in ((0.155, 0.80, 0.02, 0.085), (-0.155, 0.80, -0.02, 0.085), (0.300, 0.53, 0.05, 0.02), (-0.300, 0.53, -0.05, 0.02), (0.295, 0.24, 0.05, 0.0), (-0.295, 0.24, -0.05, 0.0),
                         (0.265, -0.18, 0.05, -0.02), (-0.265, -0.18, -0.05, -0.02), (0.0, 0.835, 0.0, 0.080)):
        cz.append(loft(SS, [(BX + x, 0.078, z), (BX + x + kx * 0.4, 0.050, z + kz * 0.4), (BX + x + kx, -0.005, z + kz)], [0.050, 0.044, 0.006], [0.030, 0.028, 0.006], "s", n=2.0, segm=5,
                       szer=(0, 0, 1) if abs(kx) > 0.03 else (1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"n": [0.6, -0.4, -0.6, 0.2], "ton": "sd"}, {"n": [-0.7, 0.2, 0.6, 0.75], "ton": "sj"}]))
    return R_.rzecz("buty", "Buty z Rakami", "Summit Rescue Crampon Boots", _pole(4), {SG: _s("LeftLowerLeg", 1400, para="x"), SS: _s("LeftFoot", 1700, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def ratownik():
    return R_.zestaw("Wojownik, Góry", [ratownik_helm(), ratownik_klata(), ratownik_rekawice(), ratownik_pas(), ratownik_buty()])


RZADKIE = {"gory_rzadki_ratownik": ratownik}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in RZADKIE.items():
        zg.ZESTAWY[id_] = fn
