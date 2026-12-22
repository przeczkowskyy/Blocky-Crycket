# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zwykłe sety GÓR, Lv 43 (D-319, Karol 21.12.2026: „Robimy modele 3D i budujemy”). Opis zlecenia i
poprzeczka jakości: swiat/postacie/ZLECENIE_GORY.md; bryły z zbroje_gladkie_gory_rzadkie / _epickie / _legendy (importowane).

Ikony: assets/refs/przedmioty_gory/sety/<id>.jpg (pola 900 × 900: hełm, klata, rękawice, pas, buty, broń, tarcza).
Trzy ubrania z hal, prostsze od rzadkich (1–2 motywy na część, bez świecenia i efektów, jedna kołysząca się część):
- Baca z Hal (Wojownik): oliwkowy kapelusz z rondem podwiniętym z jednej strony, plecionką z muszelkami i wielkim piórkiem
  (kołysze się), rozpięty kożuszek bez rękawów, łapawice z owczej wełny, podwójny pas z klamrami, kierpce,
- Jodłujący (Zwiadowca): wysoki kapelusz tyrolski z szarotką, zielona kamizelka z czerwonymi szelkami, robione na drutach
  rękawiczki bez palców, haftowany pas z dzwonkiem (kołysze się), podkolanówki i trzewiki,
- Pogodynka (Mag): kapelusz z zagiętym czubkiem i wiatrowskazem (obraca się), żółta peleryna w słońca i chmurki,
  rękawice w krople, pas z barometrem i parasolką, kalosze.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_zwykly_baca (tak samo _jodlujacy i _pogodynka)
"""
import math
import random

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_gory_epickie import SZP, _pas_po, _uklad, po_lamanej
from swiat.postacie.zbroje_gladkie_gory_legendy import (Obwod, Oslona, OslonaX, _arkusz, _dod, _il, _jedn, _na, _pole, _przod, _rozn,
                                                        dzwonek, klebek, kosmyk, plyta, splot_jodelka, sznur, uszko)
from swiat.postacie.zbroje_gladkie_gory_rzadkie import (Skos, _kolnierz, _na_przod, _pas_skorzany, _petla, blask, kwiatek, oczko, pasek, platek, ramka,
                                                        szarotka)
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, _s
from swiat.postacie.zbroje_gladkie_pustynia import ZestawZwykly

loft, kula, lustro = ZG.loft, ZG.kula, ZG.lustro
RX, BX = SZ.RX, SZ.BX
KAMIZELKA_KW = dict(zakrywa=["UpperTorso"], przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# =========================================================================== nowe bryły wspólne
def tr(k):
    """Trójka tonów (baza, jasny, cień) z nazwy koloru w palecie."""
    return k, k + "j", k + "d"


def oslona(Y, A, B, N, C=0.0, X=0.0):
    """`Oslona` / `OslonaX` z pierścieniami dokładnie na podanych wysokościach."""
    kw = dict(Y=Y, A=A, B=B, C=C if isinstance(C, (list, tuple)) else [C] * len(Y), N=N if isinstance(N, (list, tuple)) else [N] * len(Y), ile=2)
    O = OslonaX(X, **kw) if X else Oslona(**kw)
    O.ys = list(Y)
    return O


def rondo(S, os_, promien, gr, tony, szer, brzeg=None, r_brzegu=0.040, ile=21, segm=10, n_obrysu=2.3, wys_brzegu=0.0):
    """Rondo filcowego kapelusza jako jeden wygięty arkusz: `os_` = punkty osi od jednego końca do drugiego (tu wywija się
    i opada), `promien` = pół szerokości w poprzek (kierunek `szer`), tony = (wierzch, brzeg, spód), `brzeg` = tony lamówki.
    Oś wzdłuż X — podwinięty bok, wzdłuż Z — podwinięty tył. Zwraca listę części."""
    ton, j, d = tony
    kr = po_lamanej(os_)
    us = [0.5 - 0.5 * math.cos(math.pi * (0.03 + 0.94 * i / (ile - 1.0))) for i in range(ile)]
    pts = [kr(u) for u in us]
    ww = [promien * max(0.0, 1.0 - abs(2.0 * u - 1.0) ** n_obrysu) ** (1.0 / n_obrysu) for u in us]
    cz = [loft(S, pts, ww, [gr * 0.7] + [gr] * (ile - 2) + [gr * 0.7], ton, n=3.0, segm=segm, szer=szer, konce=SZP, bez_decymacji=True,
               tony=[{"kat": [0, 180], "ton": d}, {"kat": [0, 180], "ny": [0.35, 1.01], "ton": ton}])]
    if brzeg:                                                        # lamówka po obrysie (dwie połówki, styk na końcach osi)
        T = [_jedn(_rozn(pts[min(i + 1, ile - 1)], pts[max(i - 1, 0)])) for i in range(ile)]
        t, tj, td = brzeg
        for zn in (1, -1):
            L = [kr(0.0)]
            for p, w, k in zip(pts, ww, T):
                a = _jedn(_dod(szer, k, -sum(szer[i] * k[i] for i in range(3))))
                L.append(_dod(p, a, w * zn))
            L.append(kr(1.0))
            cz.append(loft(S, [_dod(p, (0, wys_brzegu, 0)) for p in L], r_brzegu, r_brzegu, t, n=2.2, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                           tony=[{"ny": [0.35, 1.01], "ton": tj}, {"ny": [-1.01, -0.4], "ton": td}]))
    return cz


def piorko(S, pts, w, nrm, tony, rdzen, ile=6, gr=0.026, kat=36.0, dolem=0.16):
    """Pióro z ponacinanym brzegiem (z ikony): spodnia blaszka, chorągiewki z obu stron i jasny rdzeń. pts = oś od nasady do
    szpica, w = pół szerokości, `nrm` = kierunek, z którego widać płaszczyznę, `dolem` = goła dutka na początku (ułamek)."""
    ton, j, d = tony
    kr, N = po_lamanej(pts), _jedn(nrm)
    dl = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    obr = lambda u: math.sin(math.pi * min(1.0, 0.16 + 0.84 * u) ** 0.85) ** 0.75                     # noqa: E731 — obrys chorągiewki

    def uklad(u):
        t = _jedn(_rozn(kr(min(1.0, u + 0.02)), kr(max(0.0, u - 0.02))))
        return t, _jedn(_il(t, N))
    us = [dolem + (1.0 - dolem) * v for v in (0.02, 0.22, 0.48, 0.74, 1.0)]
    cz = [loft(S, [kr(u) for u in us], [w * v for v in (0.30, 0.72, 0.76, 0.52, 0.03)], gr * 0.7, ton, n=2.2, segm=6, szer=uklad(0.5)[1], konce=SZP, bez_decymacji=True,
               tony=[{"n": [-v for v in N] + [0.3], "ton": d}])]
    s, c = math.sin(math.radians(kat)), math.cos(math.radians(kat))
    krok = (1.0 - dolem) * 0.86 / ile
    for i in range(ile):
        for zn in (1, -1):
            v = (i + (0.32 if zn < 0 else 0.0)) / ile
            u = dolem + (1.0 - dolem) * 0.86 * v
            t, a = uklad(u)
            L = w * obr(v) / s
            k = _dod(tuple(x * c for x in t), a, s * zn)
            p = kr(u)
            q = [_dod(p, k, -0.02), _dod(p, k, L * 0.55), _dod(_dod(p, k, L), t, 0.10 * L)]
            b = krok * dl * 0.66 * s * 1.12
            cz.append(loft(S, q, [b * 0.80, b, b * 0.10], [gr * 0.9, gr, gr * 0.35], ton, n=2.0, segm=6, szer=_il(k, N), konce=SZP, bez_decymacji=True,
                           tony=[{"n": list(N) + [0.45], "ton": j if (i + (zn > 0)) % 2 else ton}, {"n": [-v_ for v_ in N] + [0.3], "ton": d if i % 2 else ton}]))
    cz.append(loft(S, [kr(u) for u in (0.0, 0.25, 0.55, 0.92)], [0.030, 0.028, 0.022, 0.006], [gr * 1.5, gr * 1.5, gr * 1.4, gr], rdzen[0], n=2.0, segm=6, szer=uklad(0.5)[1], konce=SZP,
                   bez_decymacji=True, tony=[{"n": list(N) + [0.5], "ton": rdzen[1]}]))
    return cz


def runo(S, krzywa, ile, w, gr, tony, szer, rnd, amp=0.17, konce=SZP, segm=8, odwroc=False):
    """Lamówka z owczego runa (kożuch bacy): jeden miękki, płaski wałek o falistym, postrzępionym brzegu wzdłuż `krzywa(u)`;
    `ile` = liczba fal, w / gr = pół szerokości i grubości (liczba albo funkcja u), `szer` = kierunek szerokości na początku.
    Gładsze niż `kozuch` (guzki) — tak ma ikona; tony = (połysk, baza, cień)."""
    j, ton, d = tony
    W, G = (v if callable(v) else (lambda u, v=v: v) for v in (w, gr))
    m = 3 * ile + 1
    ww, gg, pts = [], [], []
    for i in range(m):                                               # fala = wcięcie i dwa pierścienie grzbietu (obły kłaczek)
        dol = i % 3 == 0
        u = (i + (0.0 if dol else (-0.22 if i % 3 == 1 else 0.22))) / (m - 1.0)
        f = (1.0 - amp if dol else 1.0 + 0.6 * amp) + rnd.uniform(-0.05, 0.05)
        f *= 0.72 if (i in (0, m - 1) and konce == SZP) else 1.0
        pts.append(krzywa(u))
        ww.append(W(u) * f)
        gg.append(G(u) * (1.0 - 1.1 * amp if dol else 1.0 + 0.4 * amp))
    return loft(S, pts, ww, gg, ton, n=2.2, segm=segm, szer=szer, konce=konce, bez_decymacji=True,
                tony=[{"ny": [0.50, 1.01], "ton": j}, {"ny": [-1.01, -0.42], "ton": d}])


def pierscien_runa(S, X, y, R, ile, w, gr, tony, rnd, **kw):
    """Mankiet z runa dookoła ręki, dłoni albo cholewy o osi x = X (szew z tyłu)."""
    return runo(S, lambda u: (X + math.sin(2 * math.pi * u) * R, y, -math.cos(2 * math.pi * u) * R), ile, w, gr, tony, (0, 1, 0), rnd, **kw)


def muszelka(S, p, nrm, r, tony, rowek, obrot=0.0):
    """Muszelka z plecionki kapelusza: wachlarz zwężony u góry, trzy rowki; p = zawieszenie, zwisa po powierzchni."""
    N, A, B = _uklad(nrm)
    k = math.radians(obrot)
    D = _dod(tuple(-v * math.cos(k) for v in B), A, math.sin(k))
    A = _il(D, N)
    ton, j, d = tony
    cz = [loft(S, [_dod(p, D, r * u) for u in (-0.10, 0.25, 0.95, 1.55, 1.85)], [r * v for v in (0.22, 0.42, 0.88, 0.86, 0.45)], [r * v for v in (0.20, 0.34, 0.46, 0.36, 0.16)], ton, n=2.2, segm=8,
               szer=A, konce=SZP, bez_decymacji=True, tony=[{"n": [-0.3, 0.6, 0.5, 0.55], "ton": j}, {"ny": [-1.01, -0.55], "ton": d}])]
    for v in (-0.42, 0.0, 0.42):
        cz.append(loft(S, [_dod(_dod(_dod(p, D, r * u), A, v * r * u * 0.72), N, r * h) for u, h in ((0.45, 0.36), (1.0, 0.44 - 0.12 * abs(v)), (1.62, 0.31 - 0.10 * abs(v)))],
                       [0.004, 0.010, 0.006], 0.012, rowek, n=2.0, segm=4, szer=A, konce=SZP, bez_decymacji=True))
    return cz


def klamra(S, c, nrm, a, b, r, tony, bolec, gr=None):
    """Kwadratowa klamra z bolcem: c = środek, a × b = półosie ramki, bolec = dokąd sięga w bok (w półosiach a)."""
    N = _jedn(nrm)
    A = _il((0, 1, 0), N)
    cz = [ramka(S, c, N, (0, 1, 0), a, b, r, tony, gr=gr or r, ile=14, rog=0.36)]
    pts = [_dod(_dod(c, A, a * u), N, h) for u, h in ((-1.02, r * 0.55), (0.0, r * 1.05), (bolec, r * 0.85))]
    cz.append(loft(S, pts, [r * 0.80, r * 0.74, r * 0.60], [r * 0.7, r * 0.7, r * 0.5], tony[1], n=2.4, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.3], "ton": tony[2]}]))
    return cz


# =========================================================================== BACA Z HAL (Wojownik, Góry, zwykły Lv 43)
# Oliwkowy filcowy kapelusz z wgniecioną główką, rondo z lewej podwinięte, plecionka z muszelkami i pomarańczowe pióro;
# rozpięty kożuszek z beżowego zamszu z kremowym runem na kołnierzu, brzegach i pachach; łapawice z owczej wełny
# z rzemykiem; dwa skórzane pasy jeden nad drugim ze złotymi klamrami; kierpce z runem, rzemieniami i szwem na nosku.
# Broń: Ciupaga, tarcza: Krążek Sera.
PB = {"a": "78874A", "aj": "98A862", "ad": "586538", "ac": "424E2F", "as": "B4C27C",                   # oliwkowy filc
      "o": "F07A2E", "oj": "FFA552", "od": "BF4F26", "ow": "FFE0A8", "oc": "8A4326",                # pióro
      "h": "D8AE70", "hj": "FFDE9E", "hd": "9C7244",                                                # plecionka
      "m": "FFF4D0", "mj": "FFFFFF", "md": "E4B270", "mc": "BC8658",                                # muszelki
      "z": "B08C62", "zj": "CDAA7C", "zd": "8C694C", "zc": "7A5C4A",                                # zamsz
      "w": "FFD7A3", "wj": "FFF6E4", "wd": "F6C48C", "wc": "E0A56E",                                # runo (cieplejsze niż na ikonie: krem w grze szarzeje)
      "k": "8C5534", "kj": "B87A4A", "kd": "623925", "kc": "43261F",                                # skóra
      "y": "EDAE48", "yj": "FFD98C", "yd": "B87430",                                                # złote klamry
      "u": "F0AFA6", "c": "553A38", "cd": "432C2E"}
B_ = ZestawZwykly("gory_zwykly_baca", "Baca z Hal", "wojownik", _arkusz("gory_zwykly_baca"), PB, "FFFFFF", "FFFFFF", uszy="a")
RUNO, SKORA, ZLOTO, FILC = ("wj", "w", "wd"), tr("k"), tr("y"), tr("a")

GLOWKA_B = dict(Y=[3.02, 3.05, 3.14, 3.24, 3.36, 3.52, 3.70, 3.86, 3.98, 4.06, 4.095], A=[0.95, 1.06, 1.04, 0.975, 0.890, 0.820, 0.755, 0.680, 0.580, 0.455, 0.330],
                B=[0.88, 0.98, 0.965, 0.910, 0.850, 0.810, 0.785, 0.750, 0.705, 0.630, 0.530], N=[4.0, 4.0, 4.0, 3.7, 3.3, 3.0, 2.7, 2.5, 2.4, 2.3, 2.2])


def _skos_z(G, fi, P0=(0.0, 0.0, 0.0)):
    """Główka kapelusza: pierścienie `G` pochylone o kąty `fi` (° na pierścień)."""
    y0 = G["Y"][0]
    return Skos((P0[0], y0, P0[2]), [(y - y0, f, a, b, n) for y, f, a, b, n in zip(G["Y"], fi, G["A"], G["B"], G["N"])])


def baca_helm():
    """Filcowy kapelusz bacy: niska, szeroka główka z wgniecionym wierzchem, rondo z prawej opuszczone, z lewej podwinięte,
    plecionka z muszelkami i węzłem, za lewym uchem wielkie pomarańczowe pióro (kołysze się)."""
    S, SP = "Helm", "Piorko"
    O = oslona(**GLOWKA_B)
    K = _skos_z(GLOWKA_B, [0, 0, 0, 0, 0, -1, -3, -5, -7, -9, -10])
    cz = [K.bryla(S, "a", [{"t": [0.76, 1.01], "ton": "aj"}, {"koniec": True, "y": [3.40, 4.4], "ton": "a"}, {"y": [3.0, 3.22], "ton": "ad"}],
                  segm=24, konce=("szpic", "kopula"), kopula=-0.42)]
    cz += rondo(S, [(-1.58, 3.03, 0.05), (-1.25, 3.13, 0.04), (-0.60, 3.17, 0.02), (0.30, 3.17, 0.02), (0.95, 3.20, 0.02), (1.24, 3.33, 0.0), (1.38, 3.55, -0.02), (1.43, 3.76, -0.04)], 1.46,
                0.046, ("a", "aj", "ad"), (0, -0.075, 1.0), brzeg=("aj", "aj", "a"), r_brzegu=0.050)
    # plecionka i węzeł, z którego wyrasta pióro
    cz += splot_jodelka(S, O, 3.300, 0.082, 0.235, ("h", "hj", "hd"), gr=0.052, wys=0.022, segm=5)
    q, nq = _na(O, 38.0, 3.300, 0.060)
    cz.append(klebek(S, q, 0.120, ("hj", "h", "h", "hd"), (1.0, 1.05, 1.0), segm=9, n=6))
    # muszelki zwisające z plecionki
    for kat in (292, 268, 243, 212, 330, 120, 62):
        p, n = _na(O, kat, 3.235, 0.052)
        cz += muszelka(S, p, _dod(n, (0, 0.55, 0)), 0.096, tr("m"), "mc", obrot=(kat % 7) - 3)
    for x, y, a, b, o in ((-0.430, 3.660, 0.052, 0.120, -20), (-0.300, 3.810, 0.030, 0.042, -30)):      # połysk filcu
        p, n = K.przod(x, y)
        cz.append(blask(S, p, n, a, b, "as", obrot=o, gr=0.007))
    # pióro za lewym uchem
    p0 = _dod(q, nq, 0.030)
    pts = [p0, _dod(p0, (0.13, 0.42, -0.02)), _dod(p0, (0.34, 0.88, -0.05)), _dod(p0, (0.60, 1.26, -0.08)), _dod(p0, (0.86, 1.52, -0.10))]
    cz += piorko(SP, pts, 0.265, (0.10, 0.0, 1.0), tr("o"), ("ow", "ow"), ile=6)
    siatki = {S: _s("Head", 5400), SP: dict(_s("Head", 700), ruch=ZG.ruch(p0, (0.1, 0, 1), kat=3.0, okres=3.1, bieg_kat=7.0, bieg_okres=0.70))}
    return B_.rzecz("helm", "Kapelusz z Piórkiem", "Highland Herder Feather Hat", _pole(0), siatki, cz, {}, {}, None, glowna=S, uszy=B_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def baca_klata():
    """Rozpięty kożuszek bez rękawów: beżowy zamsz, szalowy kołnierz i brzegi z kremowego runa, ciemna podszewka w rozcięciu,
    dwa skórzane paseczki kieszeni, szew z dziergami na plecach; runo dookoła pach i u dołu."""
    S, SD, SG = "Klata", "Poly", "Bark"
    rnd = random.Random(43)
    O = oslona([0.860, 0.875, 1.05, 1.30, 1.55, 1.75, 1.87], [0.828, 0.848, 0.848, 0.845, 0.832, 0.795, 0.720], [0.708, 0.724, 0.720, 0.715, 0.692, 0.650, 0.572],
               [6.0, 6.0, 5.6, 5.0, 4.4, 3.8, 3.2], C=0.020)
    f = lambda x, y, w=0.0, t=False: _przod(O, x, y, w, t)                                           # noqa: E731
    cz = [O.bryla(S, "z", [{"ny": [0.4, 1.01], "ton": "zj"}, {"kat": [312, 345], "ton": "zd"}, {"kat": [195, 214], "ton": "zj"}, {"ny": [-1.01, -0.5], "ton": "zd"}, {"kat": [228, 312], "y": [1.60, 2.0], "ton": "c"}], segm=26, konce=SZP)]
    cz.append(pasek(S, [f(0, y, 0.004) for y in (0.865, 1.05, 1.30, 1.55, 1.76)], (1, 0, 0), [0.190, 0.185, 0.195, 0.255, 0.380], 0.018, ("c", "c", "c")))
    cz.append(pasek(S, [f(0, y, 0.014) for y in (0.865, 1.10, 1.40, 1.64)], (1, 0, 0), [0.010] * 4, 0.014, ("cd", "cd", "cd"), segm=6))
    # szalowy kołnierz z runa: jeden wałek od dołu rozcięcia, przez pierś i barki, do środka pleców
    kr = po_lamanej([f(0.205, 0.875, 0.030), f(0.200, 1.10, 0.034), f(0.225, 1.32, 0.040), f(0.350, 1.52, 0.052), f(0.560, 1.67, 0.070), (0.850, 1.790, 0.600), (1.010, 1.840, 0.120),
                     (0.965, 1.855, -0.390), (0.740, 1.855, -0.730), (0.380, 1.855, -0.875), (0.0, 1.855, -0.895)])
    W = lambda u: 0.082 + 0.095 * min(1.0, max(0.0, (u - 0.14) / 0.16)) - 0.035 * min(1.0, max(0.0, (u - 0.42) / 0.15))      # noqa: E731
    G = lambda u: 0.056 + 0.026 * min(1.0, max(0.0, (u - 0.14) / 0.16))                               # noqa: E731
    for zn in (1, -1):
        cz.append(runo(S, lambda u: (kr(u)[0] * zn, kr(u)[1], kr(u)[2]), 17, W, G, RUNO, (1, 0, 0), rnd))    # noqa: B023
    # kieszenie: skośne paseczki ze skóry z nitami na końcach
    for zn in (1, -1):
        cz.append(pasek(S, [f(x * zn, y, 0.022) for x, y in ((0.440, 1.225), (0.545, 1.125), (0.650, 1.020))], (0.6, 0.6 * zn, 0), 0.044, 0.026, SKORA))
        for x, y in ((0.462, 1.204), (0.628, 1.041)):
            p = f(x * zn, y, 0.044)
            cz.append(blask(S, p, _rozn(f(x * zn, y, 0.1), f(x * zn, y)), 0.016, 0.016, "zj", gr=0.010, segm=6))
    # plecy: karczek i szew z dziergami
    cz.append(loft(S, [f(0, y, 0.004, True) for y in (0.90, 1.15, 1.42)], 0.012, 0.012, "zd", n=2.0, segm=4, konce=SZP, bez_decymacji=True))
    cz.append(loft(S, [f(x, 1.440 - 0.06 * (1 - (x / 0.70) ** 2), 0.004, True) for x in (-0.72, -0.48, -0.24, 0.0, 0.24, 0.48, 0.72)], 0.014, 0.014, "zd", n=2.0, segm=4, szer=(0, 1, 0), konce=SZP,
                   bez_decymacji=True))
    for i in range(4):
        y = 0.965 + 0.105 * i
        cz.append(loft(S, [f(-0.055, y - 0.018, 0.012, True), f(0.055, y + 0.018, 0.012, True)], 0.014, 0.016, "k", n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    # dół kożuszka pod pasami: zamsz i runo z rozcięciem z przodu
    P = oslona([0.500, 0.515, 0.600, 0.670, 0.780, 0.865], [0.835, 0.862, 0.858, 0.825, 0.805, 0.80], [0.772, 0.798, 0.792, 0.735, 0.710, 0.69], 5.0, C=-0.018)
    cz.append(P.bryla(SD, "z", [{"ny": [0.5, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.9], "ton": "cd"}], segm=26, konce=SZP))
    cz.append(pasek(SD, [_przod(P, 0, y, 0.004) for y in (0.505, 0.56, 0.62)], (1, 0, 0), 0.150, 0.018, ("c", "c", "c")))
    ob = Obwod(P, 0.530)
    cz.append(runo(SD, lambda u: ob.punkt(ob.L * (0.530 + 0.940 * u), 0.022), 27, 0.088, 0.058, RUNO, (0, 1, 0), rnd))
    # bark kamizelki i runo dookoła pachy (ręce zostają gołe)
    B = oslona([1.560, 1.575, 1.680, 1.800, 1.900, 1.935], [0.335, 0.358, 0.364, 0.360, 0.310, 0.21], [0.335, 0.358, 0.364, 0.360, 0.310, 0.21], [4.2, 4.2, 4.2, 4.2, 3.6, 3.0], X=0.86)
    cz.append(B.bryla(SG, "z", [{"ny": [0.45, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.4], "ton": "cd"}], segm=18, konce=SZP))
    cz.append(pierscien_runa(SG, 0.86, 1.590, 0.392, 10, 0.098, 0.068, RUNO, rnd))
    return B_.rzecz("klata", "Kożuszek bez Rękawów", "Highland Herder Sheepskin Vest", _pole(1),
                    {S: _s("UpperTorso", 4200), SD: _s("LowerTorso", 1500), SG: _s("LeftUpperArm", 800, para="y180")}, cz, {}, {}, None, **KAMIZELKA_KW)


def baca_rekawice():
    """Łapawice z owczej wełny: jeden pękaty worek na dłoń, kciuk po obu stronach (ta sama siatka na obu łapach), rzemyk
    w nadgarstku i puszysty mankiet."""
    S = "Rekawica"
    rnd = random.Random(7)
    O = oslona([0.582, 0.600, 0.645, 0.685, 0.745, 0.790, 0.855, 0.900, 0.965, 1.030], [0.16, 0.240, 0.318, 0.324, 0.356, 0.346, 0.357, 0.336, 0.320, 0.28],
               [0.150, 0.228, 0.300, 0.306, 0.336, 0.326, 0.336, 0.318, 0.304, 0.27], 2.4, C=0.018, X=RX)
    cz = [O.bryla(S, "w", [{"kat": [195, 235], "ny": [-0.6, 1.0], "ton": "wj"}, {"kat": [310, 345], "ton": "wd"}, {"ny": [-1.01, -0.55], "ton": "wd"}], segm=18, konce=SZP)]
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.330 * zn, 0.815, 0.080), 0.134, ("wj", "w", "w", "wd"), (0.86, 1.30, 1.0), segm=12, n=7))
    # plamki światła na wełnie i krótkie, miękkie kreski kłaczków
    for kat, y, a, b, t, o in ((246, 0.900, 0.052, 0.038, "wj", 10), (262, 0.815, 0.036, 0.028, "wj", 0), (240, 0.790, 0.030, 0.024, "wj", 20), (292, 0.900, 0.040, 0.012, "wd", -14),
                               (281, 0.735, 0.046, 0.012, "wd", 8), (304, 0.800, 0.034, 0.011, "wd", -20), (76, 0.880, 0.044, 0.012, "wd", 10), (102, 0.780, 0.044, 0.012, "wd", -12)):
        p, n = _na(O, kat, y)
        cz.append(blask(S, p, n, a, b, t, obrot=o, gr=0.007))
    cz.append(_pas_po(S, O, 0.995, 19, 0.040, 0.028, 0.012, "k", [{"ny": [0.35, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.4], "ton": "kd"}], n=2.6))
    cz.append(pierscien_runa(S, RX, 1.108, 0.286, 9, 0.096, 0.070, RUNO, rnd))
    cz.append(loft(S, [(RX, 1.05, 0), (RX, 1.150, 0), (RX, 1.165, 0)], [0.27, 0.27, 0.21], [0.27, 0.27, 0.21], "wd", n=2.4, segm=14, konce=SZP, bez_decymacji=True))
    return B_.rzecz("rekawice", "Rękawice z Owczej Wełny", "Highland Herder Woolly Mittens", _pole(2), {S: _s("LeftHand", 2000, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def baca_pas():
    """Dwa skórzane pasy jeden nad drugim, każdy ze złotą kwadratową klamrą, szlufką i końcówką; z prawej spina je pionowa
    szlufka z dwoma złotymi nitami."""
    S = "Pas"
    CZ = SZ.Pas.CZ
    cz = [loft(S, [(0, y, CZ) for y in (0.610, 0.630, 0.870, 0.888)], [0.845, 0.862, 0.862, 0.845], [0.735, 0.752, 0.752, 0.735], "kc", n=6.0, segm=20, konce=SZP, bez_decymacji=True)]
    zk = CZ + 0.790 + 0.028
    for Y0, Y1 in ((0.768, 0.894), (0.588, 0.714)):
        YS = (Y0 + Y1) / 2.0
        b, ob = _pas_skorzany(S, SKORA, "kc", Y0=Y0, Y1=Y1, rant=0.012, A=0.902)
        s0 = ob.L / 2.0
        cz.append(b)
        cz.append(pasek(S, [ob.punkt(s0 + x, 0.018, YS) for x in (-0.06, 0.12, 0.30, 0.42, 0.50)], (0, 1, 0), [0.054, 0.056, 0.056, 0.050, 0.010], 0.026, SKORA))
        for x, w in ((-0.235, 0.002), (0.175, 0.044)):
            cz.append(blask(S, ob.punkt(s0 + x, w, YS), (0, 0, 1), 0.022, 0.024, "kc", gr=0.006, segm=7))
        cz.append(_petla(S, ob, s0 + 0.300, 0.042, SKORA, Y0=Y0, Y1=Y1, dol=0.010, gr=0.030))
        cz += klamra(S, (0.0, YS, zk), (0, 0, 1), 0.122, 0.060, 0.022, ZLOTO, 0.55)
    s = s0 - 0.460
    cz.append(loft(S, [ob.punkt(s, q, y) for q, y in ((0.0, 0.925), (0.045, 0.918), (0.062, 0.86), (0.062, 0.745), (0.062, 0.625), (0.050, 0.555))], [0.066, 0.070, 0.070, 0.070, 0.070, 0.058], 0.026, "k",
                   n=3.2, segm=8, szer=ob.styczna(s), konce=SZP, bez_decymacji=True, tony=[{"kat": [0, 45], "ton": "kd"}, {"kat": [135, 180], "ton": "kj"}, {"t": [0.88, 1.01], "ton": "kd"},
                                                                                         {"ny": [0.5, 1.01], "ton": "kj"}]))
    nz = _jedn(_rozn(ob.punkt(s, 0.1), ob.punkt(s, 0.0)))
    for y in (0.831, 0.651):
        cz.append(oczko(S, ob.punkt(s, 0.084, y), nz, 0.030, ("y", "yj"), gr=0.030, segm=8))
    return B_.rzecz("pas", "Podwójny Pas z Klamrami", "Highland Herder Double Buckle Belt", _pole(3), {S: _s("LowerTorso", 2400)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA,
                    przechodzi=SZ.PAS_PRZECHODZI)


def baca_buty():
    """Kierpce: brązowy skórzany nosek i boki obszyte dziergami, z wierzchu wysypuje się kremowe runo, rzemień przez podbicie
    z guzikiem; na cholewce skrzyżowane rzemienie i puszysty mankiet."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(5)
    G = oslona([0.15, 0.22, 0.34, 0.46], [0.290, 0.275, 0.272, 0.282], [0.290, 0.275, 0.272, 0.282], 2.8, X=BX)
    cz = [G.bryla(SG, "w", [{"kat": [310, 350], "ton": "wd"}, {"ny": [-1.01, -0.4], "ton": "wd"}, {"kat": [195, 222], "ton": "wj"}], segm=16, konce=SZP)]
    for zn in (1, -1):                                               # rzemienie: dwie przeciwne śruby, krzyżują się z przodu i z tyłu
        pts = [G.punkt(90 + zn * 360.0 * i / 16.0, 0.330 + 0.062 * math.cos(4 * math.pi * i / 16.0 + (0 if zn > 0 else math.pi)) * (1 if zn else 1), 0.014 + 0.008 * (zn > 0)) for i in range(17)]
        cz.append(pasek(SG, pts, (0, 1, 0), 0.026, 0.020, SKORA, segm=6, n=2.6))
    cz.append(pierscien_runa(SG, BX, 0.492, 0.288, 9, 0.092, 0.074, RUNO, rnd))
    cz.append(loft(SG, [(BX, 0.45, 0), (BX, 0.545, 0), (BX, 0.560, 0)], [0.26, 0.26, 0.20], [0.26, 0.26, 0.20], "wd", n=2.4, segm=12, konce=SZP, bez_decymacji=True))
    # stopa z runa, na niej skórzany kierpec: boki, pięta i nosek
    cz.append(loft(SS, [(BX, 0.190, -0.24), (BX, 0.205, -0.17), (BX, 0.225, 0.04), (BX, 0.222, 0.26), (BX, 0.205, 0.46), (BX, 0.190, 0.56)], [0.18, 0.250, 0.266, 0.268, 0.240, 0.16],
                   [0.060, 0.100, 0.132, 0.136, 0.120, 0.08], "w", n=2.4, segm=14, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.75, 1.01], "ton": "wj"}, {"ny": [-1.01, 0.1], "ton": "wd"}]))
    cz.append(loft(SS, [(BX, 0.118, z) for z in (-0.335, -0.290, -0.10, 0.20, 0.48, 0.64)], [0.20, 0.275, 0.292, 0.304, 0.308, 0.27], [0.070, 0.104, 0.092, 0.088, 0.100, 0.090], "k", n=3.0, segm=12,
                   szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.55, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.2], "ton": "kd"}]))
    c, R = (BX, 0.150, 0.530), (0.310, 0.190, 0.335)
    cz.append(kula(SS, c, 1.0, "k", skala=R, segm=16, n=9, bez_decymacji=True, tony=[{"ny": [0.78, 1.01], "ton": "kj"}, {"ny": [-1.01, 0.0], "ton": "kd"}]))

    def nos(x, z, w=0.0):
        """Punkt na nosku nad (x, z) i jego normalna."""
        q = max(0.02, 1.0 - (x / R[0]) ** 2 - ((z - c[2]) / R[2]) ** 2)
        p = (c[0] + x, c[1] + R[1] * math.sqrt(q), z)
        n = _jedn((x / R[0] ** 2, (p[1] - c[1]) / R[1] ** 2, (z - c[2]) / R[2] ** 2))
        return _dod(p, n, w), n
    # runo wysypujące się na nosek i dziergi dookoła niego
    for x, z, dx, dl, w in ((0.0, 0.470, 0.0, 0.200, 0.092), (0.100, 0.440, 0.22, 0.190, 0.084), (-0.100, 0.440, -0.22, 0.190, 0.084), (0.185, 0.370, 0.42, 0.170, 0.074), (-0.185, 0.370, -0.42, 0.170, 0.074)):
        p, n = nos(x, z, 0.012)
        cz.append(kosmyk(SS, p, (dx, 0.0, 1.0), n, dl, w, 0.046, ("w", "wj", "wd"), odg=0.02))
    for k in (-74, -44, -15, 15, 44, 74):
        a, b = math.sin(math.radians(k)), math.cos(math.radians(k))
        q = [nos(a * r, 0.440 + b * r * 1.02, 0.008)[0] for r in (0.205, 0.245, 0.282)]
        cz.append(loft(SS, q, [0.014, 0.018, 0.012], 0.016, "hj", n=2.0, segm=5, szer=(b, 0, -a), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, 0.1], "ton": "hd"}]))
    p, n = nos(-0.115, 0.735)
    cz.append(blask(SS, p, n, 0.050, 0.026, "hj", obrot=24, gr=0.007))
    # rzemień przez podbicie i guzik
    pts = [(BX + 0.302, 0.130, 0.10), (BX + 0.292, 0.235, 0.150), (BX + 0.175, 0.345, 0.225), (BX, 0.372, 0.255), (BX - 0.175, 0.345, 0.225), (BX - 0.292, 0.235, 0.150), (BX - 0.302, 0.130, 0.10)]
    cz.append(pasek(SS, pts, (0, 0, 1), 0.042, 0.024, SKORA, ile=13, n=2.8))
    for zn in (1, -1):
        cz.append(oczko(SS, (BX + 0.300 * zn, 0.200, 0.128), (zn, 0.25, 0), 0.040, ("y", "yj"), gr=0.026, segm=8))
    cz.append(loft(SS, [(BX, 0.034, z) for z in (-0.350, -0.305, 0.20, 0.54, 0.72, 0.82, 0.870)], [0.20, 0.278, 0.300, 0.314, 0.275, 0.200, 0.09], [0.026, 0.034, 0.034, 0.034, 0.034, 0.034, 0.026], "kd", n=3.4,
                   segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.3], "ton": "kc"}]))
    return B_.rzecz("buty", "Skórzane Kierpce", "Highland Herder Moccasins", _pole(4), {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1500, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def baca():
    return B_.zestaw("Wojownik, Góry", [baca_helm(), baca_klata(), baca_rekawice(), baca_pas(), baca_buty()])



# =========================================================================== bryły Jodłującego (wspólne)
def glowka(S, G, pochyl, ton, jasny, srodek, segm=22, kopula=-0.45, od_jasnego=0.80, dol=3.22, cien=None):
    """Główka filcowego kapelusza z wgłębieniem w wierzchu: G = dict(Y, A, B, N), `pochyl` = [(w lewo kota °, do przodu °)] na
    pierścień (wierzch nachylony w dowolną stronę); od ułamka `od_jasnego` jasny wierzch, `srodek` = ton wgłębienia."""
    P = [(0.0, G["Y"][0], 0.0)]
    for i in range(1, len(G["Y"])):
        kx, kz = (math.radians(v) for v in pochyl[i])
        P.append(_dod(P[-1], _jedn((math.sin(kx), math.cos(kx) * math.cos(kz), math.sin(kz))), G["Y"][i] - G["Y"][i - 1]))
    tt = [{"t": [od_jasnego, 1.01], "ton": jasny}, {"koniec": True, "y": [3.40, 5.5], "ton": srodek}]
    if cien:
        tt.append({"y": [2.9, dol], "ton": cien})
    return loft(S, P, G["A"], G["B"], ton, n=G["N"], segm=segm, szer=(1, 0, 0), konce=("szpic", "kopula"), kopula=kopula, bez_decymacji=True, tony=tt)

def gwiazda(S, c, nrm, r, ton, ile=8, w=0.20, gr=0.016, obrot=0.0, srodek=None, od=0.12, segm=4):
    """Gwiazda z norweskiego wzoru: `ile` rombów dookoła środka na powierzchni o normalnej nrm (haft, dzianina)."""
    N, A, B = _uklad(nrm)
    cz = []
    for i in range(ile):
        k = math.radians(obrot + 360.0 * (i + 0.5) / ile)
        d = _dod(tuple(v * math.cos(k) for v in A), B, math.sin(k))
        cz.append(loft(S, [_dod(c, d, r * u) for u in (od, 0.58, 1.0)], [w * r * v for v in (0.18, 1.0, 0.10)], [gr * v for v in (0.8, 1.0, 0.8)], ton, n=2.0, segm=segm, szer=_il(d, N),
                       konce=SZP, bez_decymacji=True))
    if srodek:
        cz.append(blask(S, c, N, r * 0.13, r * 0.13, srodek, gr=gr * 0.9, segm=6, wpust=0.03))
    return cz

def zygzak(S, pkt, r, ton, gr=None, szer=(0, 1, 0)):
    """Haftowany zygzak: cienka nitka przez podane punkty (wierzchołki)."""
    return loft(S, pkt, r, gr or r, ton, n=2.4, segm=4, szer=szer, konce=SZP, bez_decymacji=True)

def prazki(segm, co, ton, szer=1):
    """Reguły tonów ściągacza: co `co` segmentów przekroju `szer` segmentów w tonie `ton` (pionowe prążki dzianiny)."""
    k = 360.0 / segm
    return [{"kat": [k * i + 0.1, k * (i + szer) - 0.1], "ton": ton} for i in range(0, segm, co)]

def pierscien_skory(S, X, y, R, h, gr, tony, segm=8, ile=15):
    """Gładki skórzany kołnierz buta dookoła cholewy."""
    ton, j, d = tony
    return loft(S, [(X + math.sin(2 * math.pi * i / (ile - 1.0)) * R, y, -math.cos(2 * math.pi * i / (ile - 1.0)) * R) for i in range(ile)], h, gr, ton, n=2.6, segm=segm, szer=(0, 1, 0), konce=SZP,
                bez_decymacji=True, tony=[{"ny": [0.35, 1.01], "ton": j}, {"ny": [-1.01, -0.35], "ton": d}])

# =========================================================================== JODŁUJĄCY (Zwiadowca, Góry, zwykły Lv 43)
# Wysoki kapelusz tyrolski: ciemna zieleń, wąskie rondo podwinięte z tyłu, czerwony sznurek, szarotka i krótkie pióro; zielona
# kamizelka ze złotą lamówką, czerwone szelki z owalną haftowaną poprzeczką (na plecach na krzyż), skórzane spodenki;
# kremowe rękawiczki bez palców w czerwoną gwiazdę i zielony zygzak; granatowy pas haftowany w kwiaty z dzwonkiem;
# prążkowane podkolanówki i brązowe trzewiki z kokardą. Broń: Łuk z Rogu Alpejskiego.
PJ = {"a": "2F7346", "aj": "55A066", "ad": "215237", "as": "8CCB8C", "c": "18392A",                   # zieleń filcu i kamizelki
      "r": "C93A34", "rj": "EE6F5C", "rd": "94283A",                                                # czerwień sznurka i szelek
      "y": "EDAE48", "yj": "FFD98C", "yd": "B87430", "yc": "6E3A2C",                                # złoto
      "o": "F07A2E", "oj": "FFA552", "od": "BF4F26", "ow": "8A4326",                                # pióro
      "w": "FFFFFF", "wd": "D5DEE8", "q": "FFC03A", "qj": "FFE27E", "qd": "E08C2A",                 # szarotka
      "l": "3E8F4E", "lj": "8CC95C", "ld": "2A6A3C",                                                # liście i zygzak
      "n": "3B5479", "nj": "58769F", "nd": "2B3C5C", "nc": "4A3B36",                                # granat pasa
      "k": "FFD7A3", "kj": "FFF6E4", "kd": "F6C48C", "kc": "E0A56E", "kr": "EBB27A",                                                # wełna (cieplejsza: krem w grze szarzeje)
      "p": "E5A48F", "pd": "BE7C70",                                                                # opuszki
      "s": "7E5A3C", "sj": "A67E55", "sd": "5A3E30",                                                # skórzane spodenki
      "b": "94603A", "bj": "C48C58", "bd": "694028", "bc": "44291F",                                # trzewiki
      "h": "D9B27C", "hj": "FFDE9E", "u": "F0AFA6"}
J_ = ZestawZwykly("gory_zwykly_jodlujacy", "Jodłujący", "zwiadowca", _arkusz("gory_zwykly_jodlujacy"), PJ, "FFFFFF", "FFFFFF", uszy="a")
ZIELEN, CZERWIEN = tr("a"), tr("r")

GLOWKA_J = dict(Y=[3.02, 3.05, 3.14, 3.24, 3.36, 3.56, 3.80, 4.02, 4.20, 4.33, 4.41, 4.435], A=[0.95, 1.06, 1.04, 0.970, 0.885, 0.810, 0.740, 0.675, 0.605, 0.510, 0.340, 0.075],
                B=[0.88, 0.98, 0.965, 0.905, 0.848, 0.805, 0.765, 0.730, 0.690, 0.635, 0.560, 0.440], N=[4.0, 4.0, 4.0, 3.7, 3.3, 2.9, 2.6, 2.4, 2.3, 2.2, 2.1, 2.1])

def jodlujacy_helm():
    """Kapelusz tyrolski: wysoka, zwężona główka z wgłębieniem na wierzchu, wąskie rondo opuszczone z przodu i podwinięte
    z tyłu, skręcany czerwony sznurek, przy lewym uchu szarotka, a za nią krótkie pomarańczowe pióro."""
    S = "Helm"
    O = oslona(**GLOWKA_J)
    poch = [(0, 0)] * 5 + [(1, 0), (3, 1), (6, 2), (11, 4), (15, 6), (18, 8), (19, 9)]
    cz = [glowka(S, GLOWKA_J, poch, "a", "aj", "ad", cien="ad", kopula=-1.3, od_jasnego=0.90)]
    cz += rondo(S, [(0, 3.03, 1.50), (0, 3.09, 1.24), (0, 3.155, 0.65), (0, 3.18, 0.0), (0, 3.205, -0.70), (0, 3.30, -1.08), (0, 3.52, -1.27), (0, 3.78, -1.34)], 1.36, 0.046, ("a", "aj", "ad"),
                (1.0, 0, 0), brzeg=("aj", "aj", "a"), r_brzegu=0.048, n_obrysu=2.5)
    ob = Obwod(O, 3.285)
    cz.append(sznur(S, [ob.punkt(ob.L * i / 46.0, 0.028) for i in range(47)], 0.066, tony=CZERWIEN, segm=5))
    for x, y, a, b, o in ((-0.420, 3.800, 0.050, 0.150, -12), (-0.375, 4.060, 0.034, 0.050, -14)):
        p, n = _na_przod(O)(x, y)
        cz.append(blask(S, p, n, a, b, "as", obrot=o, gr=0.012))
    # szarotka i pióro
    NS = (0.62, 0.30, 1.0)
    c = _dod(_na(O, 322, 3.345, 0.085)[0], (0.02, 0, 0))
    pts = [_dod(c, (0.02, 0.02, -0.09)), _dod(c, (0.14, 0.30, -0.12)), _dod(c, (0.31, 0.62, -0.17)), _dod(c, (0.52, 0.90, -0.22)), _dod(c, (0.75, 1.09, -0.27))]
    cz += piorko(S, pts, 0.215, (0.10, 0.0, 1.0), tr("o"), ("ow", "ow"), ile=5, dolem=0.10)
    cz += szarotka(S, c, NS, 0.315, platki=7, obrot=8)
    return J_.rzecz("helm", "Kapelusz Tyrolski z Piórkiem", "Alpine Yodeler Tyrolean Hat", _pole(0), {S: _s("Head", 5600)}, cz, {}, {}, None, uszy=J_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)

def jodlujacy_klata():
    """Zielona kamizelka: wycięcie w V i stójka ze złotą lamówką, czerwony haft przy dekolcie, dwie czerwone szelki ze złotymi
    guzikami i owalna poprzeczka z białą gwiazdą, pod nią zapięcie; na plecach szelki na krzyż; niżej skórzane spodenki."""
    S, SD, SG = "Klata", "Spodenki", "Bark"
    O = oslona([0.860, 0.875, 1.05, 1.30, 1.55, 1.75, 1.87], [0.828, 0.848, 0.848, 0.845, 0.832, 0.795, 0.720], [0.708, 0.724, 0.722, 0.720, 0.698, 0.650, 0.572],
               [6.0, 6.0, 5.6, 5.0, 4.4, 3.8, 3.2], C=0.020)
    f = lambda x, y, w=0.0, t=False: _przod(O, x, y, w, t)                                           # noqa: E731
    na = _na_przod(O)
    cz = [O.bryla(S, "a", [{"ny": [0.4, 1.01], "ton": "aj"}, {"kat": [312, 345], "ton": "ad"}, {"ny": [-1.01, -0.5], "ton": "ad"}, {"kat": [242, 298], "y": [1.72, 2.0], "ton": "c"}], segm=26, konce=SZP)]
    # wycięcie w V, złota lamówka, czerwony haft
    cz.append(pasek(S, [f(0, y, 0.004) for y in (1.475, 1.60, 1.72, 1.82)], (1, 0, 0), [0.010, 0.105, 0.205, 0.290], 0.018, ("c", "c", "c"), segm=6))
    V = lambda u: (0.355 * u, 1.455 + 0.375 * u)                                                     # noqa: E731
    for zn in (1, -1):
        cz.append(pasek(S, [f(V(u)[0] * zn, V(u)[1], 0.022) for u in (-0.02, 0.33, 0.66, 1.0)], (1, -0.6 * zn, 0), 0.034, 0.030, ZLOTO, segm=6, n=2.6))
        pts = []
        for i in range(9):
            u, o = 0.10 + 0.72 * i / 8.0, 0.075 + 0.050 * (i % 2)
            x, y = V(u)
            pts.append(f((x + o * 0.73) * zn, y - o * 0.69, 0.010))
        cz.append(zygzak(S, pts, 0.013, "rj", 0.012, (0, 0, 1)))
    # szelki z przodu i na krzyż z tyłu
    for zn in (1, -1):
        cz.append(pasek(S, [f(x * zn, y, w) for x, y, w in ((0.500, 1.80, 0.018), (0.475, 1.60, 0.022), (0.455, 1.33, 0.024), (0.445, 1.08, 0.024), (0.440, 0.868, 0.018))], (1, 0, 0), 0.080, 0.028,
                        ("r", "rj", "rd") if zn < 0 else ("r", "rd", "rj")))
        cz.append(pasek(S, [f(x * zn, y, w, True) for x, y, w in ((0.500, 1.80, 0.018), (0.30, 1.59, 0.022), (0.0, 1.275, 0.024 + 0.018 * (zn > 0)), (-0.25, 1.02, 0.022), (-0.395, 0.868, 0.018))],
                        (0.75 * zn, 0.6, 0), 0.080, 0.028, CZERWIEN, ile=9))
        p, n = na(0.462 * zn, 1.335)
        cz.append(loft(S, [_dod(p, n, w) for w in (0.02, 0.070, 0.090)], [0.112, 0.112, 0.094], [0.112, 0.112, 0.094], "y", n=2.0, segm=14, szer=_uklad(n)[1], konce=SZP, bez_decymacji=True,
                       tony=[{"n": [-0.4, 0.75, 0.3, 0.30], "ton": "yj"}, {"n": [0.4, -0.8, 0.1, 0.45], "ton": "yd"}]))
        cz.append(kula(S, _dod(p, n, 0.086), 0.070, "r", skala=(1.0, 1.0, 0.62), segm=10, n=5, bez_decymacji=True, tony=[{"n": [-0.45, 0.55, 0.65, 0.80], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
    q = _dod(f(0, 1.275, 0.0, True), (0, 0, -0.050))
    cz.append(plyta(S, q, (0, 0, -1), (0, 1, 0), 0.105, 0.105, 0.040, ("y", "yj", "yd", "yd"), segm=4, n=2.0, wierzch=0.72)[0])
    # owalna poprzeczka: złoty rant, czerwone pole, gwiazda i strzałki haftu
    YP = 1.325
    A_, H_ = 0.415, 0.142
    pt = lambda x, w: _dod(f(x, YP, 0.0), (0, 0, 1), w)                                              # noqa: E731
    xs = [A_ * math.sin(math.pi / 2 * i / 5.0) for i in range(-5, 6)]
    hh = [H_ * math.sqrt(max(0.05, 1.0 - (x / A_) ** 2)) ** 0.75 for x in xs]
    cz.append(loft(S, [pt(x, 0.024) for x in xs], [h + 0.030 for h in hh], 0.030, "y", n=3.4, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.4], "ton": "yd"}]))
    cz.append(loft(S, [pt(x, 0.040) for x in xs[1:-1]], [h - 0.004 for h in hh[1:-1]], 0.030, "r", n=3.6, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.4], "ton": "rd"}]))
    cz += gwiazda(S, pt(0.0, 0.071), (0, 0, 1), 0.106, "w", w=0.21, gr=0.012)
    for zn in (1, -1):
        for x, t in ((0.165, "lj"), (0.225, "yj")):
            cz.append(zygzak(S, [pt((x + dx) * zn, 0.073) if not dy else _dod(pt((x + dx) * zn, 0.073), (0, dy, 0)) for dx, dy in ((-0.022, 0.056), (0.026, 0.0), (-0.022, -0.056))], 0.015, t, 0.012,
                             (0, 0, 1)))
        cz.append(blask(S, pt(0.292 * zn, 0.066), (0, 0, 1), 0.018, 0.018, "yj", gr=0.010, segm=6))
    # zapięcie pod poprzeczką: złota listwa i dwa guziki
    cz.append(pasek(S, [f(0, y, 0.008) for y in (1.165, 1.02, 0.868)], (1, 0, 0), 0.034, 0.018, ZLOTO, segm=6, n=3.0))
    cz.append(pasek(S, [f(0, y, 0.024) for y in (1.165, 1.02, 0.868)], (1, 0, 0), 0.009, 0.010, ("ad", "ad", "ad"), segm=4))
    for y in (1.080, 0.965):
        cz.append(kula(S, f(0.155, y, 0.010), 0.050, "y", skala=(1.0, 1.0, 0.7), segm=10, n=5, bez_decymacji=True, tony=[{"n": [-0.45, 0.60, 0.60, 0.75], "ton": "yj"}, {"ny": [-1.01, -0.45], "ton": "yd"}]))
    for x, y, a, b in ((-0.655, 1.520, 0.026, 0.085), (0.650, 1.100, 0.022, 0.060)):
        p, n = na(x, y)
        cz.append(blask(S, p, n, a, b, "aj", gr=0.008))
    cz += _kolnierz(S, [(0.340, 1.735, 0.800), (0.52, 1.785, 0.800), (0.80, 1.835, 0.560), (0.93, 1.860, 0.10), (0.895, 1.865, -0.36), (0.69, 1.865, -0.67), (0.36, 1.865, -0.80), (0.0, 1.865, -0.815)],
                    0.040, 0.080, 0.050, ("a", "aj", "ad", "y", "yj"), ile=12)
    # skórzane spodenki pod pasem: złoty rąbek i końce szelek z guzikiem
    P = oslona([0.480, 0.495, 0.560, 0.670, 0.780, 0.865], [0.835, 0.862, 0.856, 0.822, 0.805, 0.80], [0.775, 0.800, 0.792, 0.735, 0.710, 0.69], 5.0, C=-0.018)
    cz.append(P.bryla(SD, "s", [{"ny": [0.5, 1.01], "ton": "sj"}, {"kat": [312, 345], "ton": "sd"}, {"ny": [-1.01, -0.9], "ton": "c"}], segm=26, konce=SZP))
    cz.append(_pas_po(SD, P, 0.512, 31, 0.030, 0.026, 0.008, "y", [{"ny": [0.35, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.35], "ton": "yd"}], n=2.6))
    for zn in (1, -1):
        cz.append(pasek(SD, [_przod(P, 0.440 * zn, y, w) for y, w in ((0.700, 0.016), (0.620, 0.022), (0.565, 0.022))], (1, 0, 0), [0.080, 0.080, 0.062], 0.026, ("r", "rj", "rd") if zn < 0 else ("r", "rd", "rj")))
        p = _przod(P, 0.440 * zn, 0.608, 0.046)
        cz.append(oczko(SD, p, (0, 0.1, 1), 0.034, ("y", "yj"), gr=0.028, segm=8))
    # bark kamizelki ze złotą lamówką pachy
    B = oslona([1.545, 1.560, 1.680, 1.800, 1.900, 1.935], [0.335, 0.362, 0.364, 0.360, 0.310, 0.21], [0.335, 0.362, 0.364, 0.360, 0.310, 0.21], [4.2, 4.2, 4.2, 4.2, 3.6, 3.0], X=0.86)
    cz.append(B.bryla(SG, "a", [{"ny": [0.45, 1.01], "ton": "aj"}, {"ny": [-1.01, -0.4], "ton": "c"}], segm=18, konce=SZP))
    cz.append(_pas_po(SG, B, 1.580, 21, 0.042, 0.034, 0.008, "y", [{"ny": [0.35, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.35], "ton": "yd"}], n=2.4))
    return J_.rzecz("klata", "Kamizelka z Szelkami", "Alpine Yodeler Suspender Vest", _pole(1),
                    {S: _s("UpperTorso", 4600), SD: _s("LowerTorso", 1200), SG: _s("LeftUpperArm", 600, para="y180")}, cz, {}, {}, None, **KAMIZELKA_KW)

def jodlujacy_rekawice():
    """Kremowe rękawiczki z dzianiny bez palców: czerwona gwiazda na grzbiecie (z obu stron), zielone zygzaki z kropkami,
    ściągacz w prążki; z krótkich palców wystają różowe opuszki."""
    S = "Rekawica"
    O = oslona([0.600, 0.640, 0.720, 0.830, 0.930, 0.985, 1.010], [0.22, 0.310, 0.345, 0.352, 0.330, 0.300, 0.28], [0.21, 0.295, 0.330, 0.336, 0.316, 0.290, 0.27], 2.7, X=RX)
    cz = [O.bryla(S, "k", [{"kat": [195, 225], "ton": "kj"}, {"kat": [315, 345], "ton": "kd"}, {"ny": [-1.01, -0.5], "ton": "kd"}], segm=18, konce=SZP)]
    for dx, r, y, z in ((-0.205, 0.128, 0.640, 0.175), (0.0, 0.140, 0.618, 0.205), (0.205, 0.128, 0.640, 0.175)):
        x = RX + dx
        cz.append(klebek(S, (x, y - 0.030, z), r * 0.92, ("p", "p", "p", "pd"), (0.96, 1.12, 1.0), segm=12, n=6))
        cz.append(loft(S, [(x, y + v, z) for v in (0.100, 0.060, -0.030, -0.045)], [r * 0.72, r * 1.02, r * 1.10, r * 0.98], [r * 0.72, r * 1.02, r * 1.10, r * 0.98], "k", n=2.0, segm=12, szer=(1, 0, 0),
                       konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.6], "ton": "kd"}, {"n": [-0.5, 0.2, 0.8, 0.85], "ton": "kj"}]))
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.340 * zn, 0.790, 0.07), 0.118, ("kj", "k", "p", "pd"), (0.84, 1.34, 1.0), segm=10, n=8, progi=(0.62, -0.30, -0.72)))
    # wzór: gwiazda z przodu i z tyłu dłoni, zygzaki dookoła, kropki
    for tyl in (False, True):
        p, n = _na_przod(O, tyl)(RX, 0.832)
        cz += gwiazda(S, _dod(p, n, 0.004), n, 0.108, "r", w=0.23, gr=0.014, srodek="l")
    cz.append(zygzak(S, [O.punkt(90 + 360.0 * i / 24.0, 0.955 + 0.016 * (1 if i % 2 else -1), 0.004) for i in range(25)], 0.013, "l", 0.013))
    cz.append(zygzak(S, [O.punkt(-20 + 220.0 * i / 14.0, 0.722 + 0.018 * (1 if i % 2 else -1), 0.004) for i in range(15)], 0.013, "l", 0.013))   # dolny: tył i boki
    for kat in (252, 288, 236, 304):
        p, n = _na(O, kat, 0.905 if kat in (252, 288) else 0.850)
        cz.append(blask(S, p, n, 0.015, 0.015, "l" if kat in (236, 304) else "rj", gr=0.010, segm=6, wpust=0.03))
    M = oslona([0.985, 1.000, 1.070, 1.145, 1.160], [0.27, 0.314, 0.324, 0.318, 0.27], [0.27, 0.314, 0.324, 0.318, 0.27], 2.4, X=RX)
    cz.append(M.bryla(S, "k", [{"ny": [-0.35, 0.35], "ton": "k"}] + prazki(28, 4, "kr") + [{"ny": [0.35, 1.01], "ton": "kd"}, {"ny": [-1.01, -0.35], "ton": "kc"}], segm=28, konce=SZP))
    return J_.rzecz("rekawice", "Rękawiczki bez Palców", "Alpine Yodeler Fingerless Gloves", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)

def jodlujacy_pas():
    """Granatowy pas z czerwonymi brzegami, haftowany w żółte i czerwone kwiaty; przez pas przełożona szeroka haftowana
    szlufka ze złotym brzegiem, na niej na kółku złoty dzwonek (kołysze się)."""
    S, SD = "Pas", "Dzwonek"
    Y0, YS, Y1 = 0.660, 0.77, 0.880
    b, ob = _pas_skorzany(S, ("n", "r", "r"), "nc", Y0=Y0, Y1=Y1, rant=0.012, A=0.898)
    cz, s0 = [b], ob.L / 2.0
    nrm = lambda s: _jedn(_rozn(ob.punkt(s, 0.1), ob.punkt(s, 0.0)))                                 # noqa: E731
    sp = 0.360                                                       # miejsce szlufki z dzwonkiem (lewy bok kota)

    def zolty(s, r=0.062):
        n = nrm(s)
        return gwiazda(S, ob.punkt(s, 0.004), n, r, "qj", ile=6, w=0.33, gr=0.014, srodek="qd", od=0.05)

    def czerwony(s, zn, listki=True):
        """Tulipan w bok: trzy czerwone płatki, dwa zielone listki."""
        n, t = nrm(s), ob.styczna(s)
        c, w = _dod(ob.punkt(s, 0.004), t, -0.030 * zn), []
        for k, dl in ((0.0, 0.092), (0.62, 0.080), (-0.62, 0.080)):
            w.append(platek(S, c, _dod(tuple(v * zn for v in t), (0, 1, 0), k), n, dl, 0.022, 0.014, ("r", "rj", "rd"), segm=4))
        for k in (0.9, -0.9) if listki else ():
            w.append(platek(S, c, _dod(tuple(-v * zn for v in t), (0, 1, 0), k), n, 0.058, 0.016, 0.013, ("lj", "lj", "l"), segm=4))
        return w
    for x in (-0.095, -0.560, 0.700, -1.40, 1.55):
        cz += zolty(s0 + x)
    for x, zn in ((-0.330, 1), (0.085, 1), (-0.800, -1), (0.930, 1), (ob.L / 2.0 - 0.45, 1), (0.45 - ob.L / 2.0, -1)):
        cz += czerwony(s0 + x, zn, abs(x) < 0.5)
    # szlufka: haft, złote brzegi, kwiat
    s = s0 + sp
    t = ob.styczna(s)
    W = lambda x: [_dod(ob.punkt(s, q, y), t, x) for q, y in ((0.0, Y1 + 0.036), (0.046, Y1 + 0.030), (0.066, Y1 - 0.03), (0.068, YS), (0.068, Y0 + 0.02), (0.058, Y0 - 0.040))]     # noqa: E731
    cz.append(loft(S, W(0.0), 0.128, 0.026, "n", n=3.6, segm=8, szer=t, konce=SZP, bez_decymacji=True, tony=[{"ny": [0.5, 1.01], "ton": "nj"}, {"t": [0.90, 1.01], "ton": "nd"}]))
    for zn in (1, -1):
        cz.append(loft(S, W(0.122 * zn), 0.022, 0.036, "y", n=2.6, segm=6, szer=t, konce=SZP, bez_decymacji=True, tony=[{"kat": [120, 180], "ton": "yj"}, {"kat": [0, 60], "ton": "yd"}]))
    cz += kwiatek(S, ob.punkt(s, 0.092, YS), nrm(s), 0.078, ("r", "rj", "rd"), platki=6, obrot=30, srodek="q")
    for y, k in ((YS + 0.076, 1), (YS - 0.074, -1)):
        for zn in (1, -1):
            cz.append(platek(S, ob.punkt(s, 0.094, y), _dod(tuple(v * zn for v in t), (0, 1, 0), 0.45 * k), nrm(s), 0.066, 0.017, 0.012, ("lj", "lj", "l"), segm=4))
    # kółko i dzwonek
    p = ob.punkt(s, 0.120, Y0 - 0.070)
    cz.append(uszko(S, (p[0], p[1] + 0.022, p[2] - 0.030), 0.050, 0.017, "y", os_="z", ile=10, segm=5))
    cz.append(uszko(SD, (p[0], p[1] - 0.026, p[2]), 0.038, 0.016, "y", os_="x", ile=9, segm=5, spl=1.2))
    cz += dzwonek(SD, (p[0], p[1] - 0.052, p[2]), 0.262, 0.138, "y", "yj", "yd", "yc", segm=12)
    siatki = {S: _s("LowerTorso", 2300), SD: dict(_s("LowerTorso", 360), ruch=ZG.ruch((p[0], p[1] + 0.02, p[2]), (0, 0, 1), kat=5.0, okres=2.4, bieg_kat=11.0, bieg_okres=0.62))}
    return J_.rzecz("pas", "Haftowany Pas z Dzwonkiem", "Alpine Yodeler Embroidered Bell Belt", _pole(3), siatki, cz, {}, {}, None, glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)

def jodlujacy_buty():
    """Kremowe podkolanówki w prążki z wywiniętym brzegiem i brązowe trzewiki: gładki nosek z połyskiem, obłożyny z dziurkami,
    beżowe sznurówki z kokardą na podbiciu, gruba ciemna podeszwa z obcasem."""
    SG, SS = "But_Golen", "But_Stopa"
    G = oslona([0.15, 0.24, 0.36, 0.450], [0.262, 0.262, 0.268, 0.275], [0.262, 0.262, 0.268, 0.275], 2.6, X=BX)
    cz = [G.bryla(SG, "k", [{"kat": [190, 230], "ton": "kj"}] + prazki(28, 4, "kr") + [{"ny": [-1.01, -0.4], "ton": "kc"}], segm=28, konce=SZP)]
    M = oslona([0.425, 0.440, 0.505, 0.570, 0.585], [0.27, 0.315, 0.325, 0.315, 0.26], [0.27, 0.315, 0.325, 0.315, 0.26], 2.4, X=BX)
    cz.append(M.bryla(SG, "k", [{"kat": [190, 230], "ton": "kj"}] + prazki(28, 4, "kr") + [{"ny": [0.4, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.4], "ton": "kc"}, {"ny": [0.9, 1.01], "ton": "kd"}], segm=28, konce=SZP))
    cz.append(pierscien_skory(SG, BX, 0.200, 0.285, 0.056, 0.040, ("b", "bj", "bd")))
    # but: cholewka, nosek, obłożyny, sznurówki
    cz.append(loft(SS, [(BX, 0.175, -0.29), (BX, 0.195, -0.22), (BX, 0.215, 0.02), (BX, 0.212, 0.24), (BX, 0.195, 0.44), (BX, 0.180, 0.55)], [0.18, 0.262, 0.280, 0.288, 0.280, 0.22],
                   [0.070, 0.112, 0.135, 0.138, 0.122, 0.09], "b", n=2.7, segm=14, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.72, 1.01], "ton": "bj"}, {"ny": [-1.01, -0.05], "ton": "bd"}]))
    cz.append(kula(SS, (BX, 0.165, 0.520), 1.0, "b", skala=(0.308, 0.190, 0.325), segm=16, n=9, bez_decymacji=True, tony=[{"ny": [0.80, 1.01], "ton": "bj"}, {"ny": [-1.01, 0.05], "ton": "bd"}]))
    na = lambda x, z, w=0.0: (BX + x, 0.350 - 0.100 * (abs(x) / 0.28) ** 2.4 - 0.10 * max(0.0, z - 0.34) + w, z)                   # noqa: E731
    cz.append(loft(SS, [na(x, z, 0.012) for x, z in ((0.262, 0.16), (0.225, 0.30), (0.130, 0.405), (0.0, 0.440), (-0.130, 0.405), (-0.225, 0.30), (-0.262, 0.16))], 0.022, 0.016, "bd", n=2.2, segm=5,
                   szer=(0, 0, 1), konce=SZP, ile=13, bez_decymacji=True))
    for zn in (1, -1):                                               # obłożyny
        cz.append(loft(SS, [na(0.112 * zn, z, w) for z, w in ((0.08, 0.004), (0.20, 0.016), (0.32, 0.016), (0.385, 0.002))], [0.060, 0.072, 0.066, 0.036], 0.024, "b", n=2.8, segm=6, szer=(1, 0, 0),
                       konce=SZP, bez_decymacji=True, tony=[{"ny": [0.5, 1.01], "ton": "bj"}]))
    for z in (0.335, 0.265):
        for zn in (1, -1):
            cz.append(loft(SS, [na(0.098 * zn * (1 - 2 * u), z - 0.030 * (1 - 2 * u), 0.044 + 0.014 * math.sin(math.pi * u) * (1 + zn * 0.5)) for u in (0.0, 0.5, 1.0)], 0.021, 0.018, "h", n=2.0, segm=5,
                           szer=(0, 0, 1), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "hj"}]))
    # kokarda: dwie pętle, węzeł, dwa końce
    c = na(0.0, 0.215, 0.066)
    for zn in (1, -1):
        petla = [c] + [_dod(c, (zn * (0.108 + 0.088 * math.cos(k)), 0.018 + 0.012 * math.sin(k), 0.020 + 0.052 * math.sin(k))) for k in (math.pi - 0.5, math.pi / 2, 0.4, -0.4, -math.pi / 2, -math.pi + 0.5)] + [c]
        cz.append(loft(SS, petla, 0.023, 0.022, "h", n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "hj"}]))
        cz.append(loft(SS, [c, _dod(c, (0.060 * zn, 0.004, 0.090)), _dod(c, (0.120 * zn, -0.030, 0.160))], 0.022, 0.020, "h", n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                       tony=[{"ny": [0.3, 1.01], "ton": "hj"}]))
    cz.append(klebek(SS, _dod(c, (0, 0.012, 0)), 0.042, ("hj", "h", "h", "h"), (1.2, 0.9, 1.0), segm=7, n=4))
    cz.append(blask(SS, (BX - 0.130, 0.318, 0.640), (-0.38, 0.80, 0.42), 0.066, 0.032, "hj", obrot=22, gr=0.009))
    # podeszwa: jasna krawędź szycia, ciemny spód i obcas
    ob = lambda y, h, d, t, tt: loft(SS, [(BX, y, z) for z in (-0.345, -0.30, 0.20, 0.54, 0.72, 0.815, 0.865)], [v + d for v in (0.20, 0.275, 0.300, 0.314, 0.275, 0.200, 0.09)],      # noqa: E731
                                     [h * 0.8] + [h] * 5 + [h * 0.8], t, n=3.4, segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=tt)
    cz.append(ob(0.094, 0.022, 0.006, "bd", [{"ny": [0.4, 1.01], "ton": "h"}]))
    cz.append(ob(0.048, 0.038, 0.008, "bc", [{"ny": [-1.01, -0.6], "ton": "bc"}]))
    cz.append(loft(SS, [(BX, 0.026, z) for z in (-0.355, -0.31, -0.10, -0.075)], [0.21, 0.288, 0.300, 0.27], [0.026, 0.034, 0.034, 0.028], "bc", n=3.6, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
    return J_.rzecz("buty", "Podkolanówki i Trzewiki", "Alpine Yodeler Socks and Shoes", _pole(4), {SG: _s("LeftLowerLeg", 1200, para="x"), SS: _s("LeftFoot", 1800, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)

def jodlujacy():
    return J_.zestaw("Zwiadowca, Góry", [jodlujacy_helm(), jodlujacy_klata(), jodlujacy_rekawice(), jodlujacy_pas(), jodlujacy_buty()])

ZWYKLE43 = {"gory_zwykly_baca": baca, "gory_zwykly_jodlujacy": jodlujacy}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in ZWYKLE43.items():
        zg.ZESTAWY[id_] = fn
