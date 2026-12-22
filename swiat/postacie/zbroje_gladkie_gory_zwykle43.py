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

Nowe bryły (do użycia dalej): oslona (pierścienie na podanych wysokościach), rondo (wygięty arkusz ronda z lamówką), piorko
(ponacinane pióro), runo / pierscien_runa (falista lamówka z runa), muszelka, klamra, glowka (główka kapelusza z zagięciem),
gwiazda, zygzak, prazki (haft i ściągacz dzianiny), pierscien_skory, krazek, chmurka, slonko, kropla (naszywki na
powierzchni), na_scianie (miejsce naszywki na wygiętym lofcie), kogut (mały kogut z wiatrowskazu).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_zwykly_baca (tak samo _jodlujacy i _pogodynka)
"""
import math
import random

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_gory_epickie import SZP, _pas_po, _uklad, po_lamanej
from swiat.postacie.zbroje_gladkie_gory_legendy import (Obwod, Oslona, OslonaX, _arkusz, _dod, _il, _jedn, _na, _pole, _przod, _rozn,
                                                        dzwonek, klebek, kosmyk, plyta, splot_jodelka, sznur, uszko)
from swiat.postacie.zbroje_gladkie_gory_rzadkie import (KLATA_KW, Skos, _kolnierz, _na_przod, _pas_skorzany, _petla, _zagesc, blask, kwiatek, oczko,
                                                        pasek, platek, ramka, szarotka)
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

GLOWKA_J = dict(Y=[3.02, 3.05, 3.14, 3.24, 3.36, 3.56, 3.80, 4.02, 4.20, 4.33, 4.41, 4.435], A=[0.95, 1.06, 1.04, 0.970, 0.885, 0.810, 0.740, 0.675, 0.605, 0.510, 0.345, 0.110],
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
    for x, zn in ((-0.330, 1), (0.085, 1), (-0.800, -1), (0.930, 1)):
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
            cz.append(platek(S, ob.punkt(s, 0.094, y), _dod(tuple(v * zn for v in t), (0, 1, 0), 0.45 * k), nrm(s), 0.066, 0.017, 0.012, ("lj", "lj", "l"), segm=3))
    # kółko i dzwonek
    p = ob.punkt(s, 0.120, Y0 - 0.070)
    cz.append(uszko(S, (p[0], p[1] + 0.022, p[2] - 0.030), 0.050, 0.017, "y", os_="z", ile=10, segm=5))
    cz.append(uszko(SD, (p[0], p[1] - 0.026, p[2]), 0.038, 0.016, "y", os_="x", ile=9, segm=5, spl=1.2))
    cz += dzwonek(SD, (p[0], p[1] - 0.052, p[2]), 0.262, 0.138, "y", "yj", "yd", "yc", segm=11)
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


# =========================================================================== bryły Pogodynki (wspólne)
def krazek(S, p, nrm, a, b, ton, bok=None, gr=0.040, segm=8, obrot=0.0, wierzch=0.80, spod=0.030, plaski=False):
    """Pulchny owal naszywki na powierzchni: `bok` = ton dolnej krawędzi, `plaski` = tańszy, bez fazy."""
    N, A, B = _uklad(nrm)
    k = math.radians(obrot)
    A = _dod(tuple(v * math.cos(k) for v in A), B, math.sin(k))
    h, r = ([-spod, gr], [1.0, 0.90]) if plaski else ([-spod, gr * 0.55, gr], [0.96, 1.0, wierzch])
    return loft(S, [_dod(p, N, v) for v in h], [a * v for v in r], [b * v for v in r], ton, n=2.0, segm=segm, szer=A, konce=SZP, bez_decymacji=True,
                tony=[{"ny": [-1.01, -0.45], "ton": bok}] if bok else [])


CHMURA = ((0.02, -0.26, 0.84, 0.27), (-0.62, -0.08, 0.36, 0.33), (0.40, 0.00, 0.44, 0.38), (-0.12, 0.18, 0.46, 0.45))
SZWY_CHMURY = ((-0.98, -0.06, 176), (-0.52, 0.42, 122), (0.02, 0.63, 84), (0.72, 0.34, 40), (0.50, -0.50, -80), (-0.46, -0.50, -100))


def chmurka(S, na, w, gr=0.040, tony=("w", "wd"), szwy=None, segm=9, plaski=False):
    """Naszyta biała chmurka z pulchnych krążków: na(u, v) → (punkt, normalna) na powierzchni (u w prawo, v w górę, w studach
    od środka), w = pół szerokości, `szwy` = ton krótkich ściegów dookoła brzegu."""
    cz = []
    for i, (u, v, a, b) in enumerate(CHMURA):
        p, n = na(u * w, v * w)
        cz.append(krazek(S, p, n, a * w, b * w, tony[0] if i else tony[1], tony[1], gr=gr * (1.0 + 0.16 * i), segm=segm, plaski=plaski and not i, wierzch=0.66))
    if szwy:
        for u, v, k in SZWY_CHMURY:
            c, s = math.cos(math.radians(k)), math.sin(math.radians(k))
            pts = []
            for d, h in ((-0.06, gr * 0.9), (0.15, 0.004)):
                p, n = na((u + c * d) * w, (v + s * d) * w)
                pts.append(_dod(p, n, h))
            cz.append(loft(S, pts, 0.011, 0.011, szwy, n=2.0, segm=4, konce=SZP, bez_decymacji=True))
    return cz


def na_scianie(P, aa, bb, nn, segm):
    """Miejsca na przedniej ścianie wygiętego lofta (kapelusz z opadającym czubkiem): na_w(x0, y0) → na(u, v) → (punkt,
    normalna). Pierścienie stoją prostopadle do osi jak w `loft`, więc naszywka leży na bryle także tam, gdzie oś się kładzie."""
    G, A = [], (1.0, 0.0, 0.0)
    for i, c in enumerate(P):
        T = _jedn(_rozn(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)]))
        A = _jedn(_dod(A, T, -sum(A[q] * T[q] for q in range(3))))        # transport równoległy jak w `loft`
        B = _il(T, A)
        B = B if B[2] > 0 else tuple(-v for v in B)
        G.append([])
        for j in range(segm // 2 + 1):
            k = 2 * math.pi * j / segm
            co, si = (math.copysign(abs(v) ** (2.0 / nn[i]), v) for v in (math.cos(k), max(0.0, math.sin(k))))
            G[-1].append(_dod(_dod(c, A, aa[i] * co), B, bb[i] * si))
    TR = [t for i in range(len(G) - 1) for j in range(segm // 2) for t in ((G[i][j], G[i][j + 1], G[i + 1][j]), (G[i + 1][j], G[i][j + 1], G[i + 1][j + 1]))]

    def z_na(x, y):
        naj = None
        for a, b, c in TR:
            m = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(m) < 1e-9:
                continue
            u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / m
            v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / m
            if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
                naj = z if naj is None else max(naj, z)
        assert naj is not None, (x, y)
        return x, y, naj

    def na_w(x0, y0):
        def na(u, v, e=0.05):
            x, y = x0 + u, y0 + v
            return z_na(x, y), _jedn(_il(_rozn(z_na(x + e, y), z_na(x - e, y)), _rozn(z_na(x, y + e), z_na(x, y - e))))
        return na
    return na_w


def slonko(S, na, r, tony, gr=0.034, ile=8, obrot=0.0, segm=12):
    """Naszyte słońce: okrągła tarcza i trójkątne promienie; tony = (tarcza, blik, promień, cień promienia)."""
    ton, blik, pr, prd = tony
    cz = []
    for i in range(ile):
        k = math.radians(obrot + 360.0 * i / ile)
        (p, n), (q, m) = na(r * 0.58 * math.cos(k), r * 0.58 * math.sin(k)), na(r * math.cos(k), r * math.sin(k))
        cz.append(loft(S, [_dod(p, n, 0.002), _dod(q, m, 0.002)], [r * 0.27, r * 0.03], [gr * 0.85, gr * 0.5], pr, n=2.0, segm=4, szer=_il(n, _rozn(q, p)), konce=SZP, bez_decymacji=True,
                       tony=[{"ny": [-1.01, -0.5], "ton": prd}]))
    p, n = na(0.0, 0.0)
    cz.append(krazek(S, p, n, r * 0.66, r * 0.66, ton, pr, gr=gr * 1.35, segm=segm))
    p, n = na(-r * 0.20, r * 0.24)
    cz.append(blask(S, _dod(p, n, gr * 1.35), n, r * 0.20, r * 0.10, blik, obrot=28, gr=0.006, segm=6, wpust=0.02))
    return cz


def kropla(S, p, nrm, dl, ton, w=0.30, gr=0.014, segm=5):
    """Kropla deszczu: okrągły dół i szpic u góry, płasko na powierzchni."""
    N, _A, B = _uklad(nrm)
    return loft(S, [_dod(p, B, dl * u) for u in (-0.46, -0.30, 0.02, 0.54)], [w * dl * v for v in (0.45, 1.0, 0.80, 0.06)], [gr * v for v in (0.7, 1.0, 1.0, 0.6)], ton, n=2.0, segm=segm, szer=_il(B, N),
                konce=SZP, bez_decymacji=True)


def kogut(S, p, K, tony, ciemny):
    """Mały złoty kogut bokiem do kamery (dziób w +X), p = miejsce nogi, K = wysokość: tułów, szyja z głową, trzy sierpy ogona,
    grzebień, korale, dziób, skrzydła i oczy z obu stron."""
    t, j, d = tony
    q = lambda x, y, z=0.0: (p[0] + x * K, p[1] + y * K, p[2] + z * K)                                # noqa: E731
    TT = [{"ny": [0.45, 1.01], "ton": j}, {"ny": [-1.01, -0.45], "ton": d}]
    cz = [loft(S, [q(0, -0.02), q(0, 0.14)], 0.055 * K, 0.055 * K, d, n=2.0, segm=6, konce=SZP, bez_decymacji=True),
          loft(S, [q(-0.30, 0.42), q(-0.22, 0.36), q(0.0, 0.29), q(0.18, 0.33), q(0.27, 0.42)], [0.06 * K, 0.135 * K, 0.200 * K, 0.170 * K, 0.07 * K], [0.05 * K, 0.115 * K, 0.165 * K, 0.140 * K, 0.06 * K], t,
               n=2.0, segm=10, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=TT),
          loft(S, [q(0.13, 0.36), q(0.20, 0.52), q(0.245, 0.68), q(0.255, 0.80), q(0.25, 0.87)], [0.185 * K, 0.145 * K, 0.112 * K, 0.105 * K, 0.05 * K], [0.150 * K, 0.120 * K, 0.095 * K, 0.090 * K, 0.04 * K], t,
               n=2.0, segm=9, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"n": [-0.8, 0.3, 0.5, 0.75], "ton": j}, {"ny": [-1.01, -0.5], "ton": d}]),
          loft(S, [q(0.32, 0.775), q(0.49, 0.735)], [0.060 * K, 0.010 * K], [0.050 * K, 0.010 * K], d, n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True),
          loft(S, [q(0.345, 0.72), q(0.355, 0.62), q(0.345, 0.55)], [0.035 * K, 0.052 * K, 0.02 * K], 0.035 * K, d, n=2.0, segm=5, szer=(1, 0, 0), konce=SZP, bez_decymacji=True)]
    for pts, w in ((((-0.18, 0.40), (-0.30, 0.66), (-0.45, 0.84), (-0.62, 0.80), (-0.70, 0.62)), 0.105), (((-0.22, 0.38), (-0.38, 0.55), (-0.52, 0.60), (-0.63, 0.50), (-0.66, 0.38)), 0.098),
                   (((-0.24, 0.32), (-0.38, 0.38), (-0.50, 0.36), (-0.56, 0.24)), 0.082)):
        m = len(pts)
        cz.append(loft(S, [q(x, y) for x, y in pts], [w * K * v for v in ([0.85, 1.0, 1.05, 0.9, 0.12] if m == 5 else [0.9, 1.0, 0.95, 0.12])], [0.085 * K] * (m - 1) + [0.02 * K], t, n=2.0, segm=7,
                       szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=TT))
    for x, y, r in ((0.175, 0.905, 0.055), (0.255, 0.945, 0.066), (0.335, 0.900, 0.052)):
        cz.append(klebek(S, q(x, y), r * K, (j, t, t, d), (0.85, 1.25, 0.72), segm=6, n=4))
    for zn in (1, -1):
        cz.append(loft(S, [q(0.13, 0.36, 0.165 * zn), q(-0.02, 0.33, 0.190 * zn), q(-0.20, 0.36, 0.150 * zn)], [0.05 * K, 0.105 * K, 0.02 * K], [0.02 * K, 0.040 * K, 0.02 * K], j, n=2.0, segm=6, szer=(0, 1, 0),
                       konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.3], "ton": d}]))
        cz.append(kula(S, q(0.285, 0.775, 0.080 * zn), 0.024 * K, ciemny, segm=5, n=3, bez_decymacji=True))
    return cz


# =========================================================================== POGODYNKA (Mag, Góry, zwykły Lv 43)
# Błękitny kapelusz czarodzieja z opadającym czubkiem, na którym siedzi złoty kogut na strzałce (obraca się); żółta lamówka
# i spód ronda, naszyta chmurka i słońce; żółty płaszcz przeciwdeszczowy z błękitnym kołnierzem, złotymi guzikami i łatami;
# błękitne rękawice w krople; granatowy pas z barometrem i parasolką; żółte kalosze na błękitnej podeszwie z chmurką.
# Broń: Kostur-Wiatrowskaz.
PP = {"a": "58ADE3", "aj": "8CCBF2", "ad": "3F86C0", "ac": "2F6699", "as": "D8F0FC",                   # błękit
      "z": "FFBE34", "zj": "FFDC74", "zd": "E8932A", "zc": "B9622A",                                  # żółty płaszcz (cieplejszy niż na ikonie)
      "y": "E9A23C", "yj": "FFD98C", "yd": "B56C2C", "yc": "6E3A2C", "v": "F9B53E", "vj": "FFE49C", "vd": "C87B30",        # złoto, jaśniejsze na koguta
      "o": "FF8A35", "oj": "FFC27A", "od": "E2582C", "q": "FFC83A", "qj": "FFF0B0", "qd": "F28A2E",     # słońca
      "w": "FFFFFF", "wd": "CFDCEC", "c": "3A4468",                                                  # chmurki i ściegi
      "n": "454C86", "nj": "646DAE", "nd": "343A6A", "nc": "292C52",                                  # granat pasa
      "k": "FFF4D0", "kd": "E4B270", "r": "D9403A", "s": "7C8798", "u": "F0AFA6"}                                    # tarcza, wskazówka, okucie
P_ = ZestawZwykly("gory_zwykly_pogodynka", "Pogodynka", "mag", _arkusz("gory_zwykly_pogodynka"), PP, "FFFFFF", "FFFFFF", uszy="a")


def pogodynka_helm():
    """Kapelusz: szeroki stożek przegięty w lewo kota, na końcu czubka maszt z wiatrowskazem; faliste rondo z żółtym spodem
    i grubą żółtą lamówką; na przodzie naszyta chmurka i słońce."""
    S, SW = "Helm", "Wiatrowskaz"
    kr = po_lamanej([(0.0, 3.06, 0.0), (0.0, 3.25, 0.0), (0.0, 3.60, -0.02), (0.02, 3.95, -0.06), (0.07, 4.26, -0.09), (0.22, 4.47, -0.08), (0.45, 4.48, -0.04), (0.66, 4.33, 0.0),
                     (0.86, 4.27, 0.03), (1.02, 4.36, 0.04), (1.08, 4.52, 0.04)])
    us = (0.0, 0.055, 0.12, 0.23, 0.34, 0.45, 0.545, 0.62, 0.69, 0.77, 0.85, 0.93, 1.0)
    aa = (1.05, 1.045, 0.985, 0.840, 0.700, 0.575, 0.470, 0.385, 0.315, 0.255, 0.205, 0.160, 0.095)
    bb = (0.97, 0.965, 0.905, 0.780, 0.660, 0.550, 0.455, 0.375, 0.310, 0.255, 0.205, 0.160, 0.095)
    nn = (4.0, 4.0, 3.6, 2.9, 2.5, 2.3, 2.2, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0)
    P, aa, bb, nn = _zagesc([kr(u) for u in us], (aa, bb, nn), 2, od=2)
    cz = [loft(S, P, aa, bb, "a", n=nn, segm=22, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
               tony=[{"ny": [-1.01, -0.10], "ton": "ad"}, {"y": [3.0, 3.085], "ton": "zd"}])]

    na_w = na_scianie(P, aa, bb, nn, 22)
    # rondo: żółty spód, gruba lamówka, przód uniesiony, prawa strona węższa (głowica kostura)
    MR = 32
    mid, polw, brzeg = [], [], []
    for i in range(MR + 1):
        k = 2 * math.pi * i / MR
        co, si = math.cos(k), math.sin(k)
        rx, rz = (1.58 if co > 0 else 1.24), (1.36 if si > 0 else 1.46)
        y = 3.170 + 0.062 * si - 0.055 * math.cos(2 * k) - 0.030 * co + 0.040 * math.sin(3 * k - 0.6)
        ro, ri = (rx * co, rz * si), (0.90 * co, 0.82 * si)
        mid.append(((ro[0] + ri[0]) / 2, y, (ro[1] + ri[1]) / 2))
        polw.append(math.hypot(ro[0] - ri[0], ro[1] - ri[1]) / 2)
        brzeg.append((ro[0], y - 0.045 * math.hypot(ro[0] - ri[0], ro[1] - ri[1]), ro[1]))
    cz.append(loft(S, mid, polw, 0.048, "a", n=2.6, segm=8, szer=(1, -0.09, 0), konce=SZP, bez_decymacji=True, tony=[{"kat": [180, 360], "ton": "zd"}]))
    cz.append(loft(S, brzeg, 0.066, 0.064, "z", n=2.2, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.35, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.5], "ton": "zd"}]))
    # chmurka, słońce, połysk
    cz += chmurka(S, na_w(-0.20, 3.660), 0.320, gr=0.050, szwy="c", segm=9)
    cz += slonko(S, na_w(0.300, 3.950), 0.225, ("q", "qj", "qd", "od"), gr=0.038, obrot=10)
    for x, y, a, b, o in ((-0.330, 4.060, 0.040, 0.135, -20), (-0.235, 4.285, 0.030, 0.044, -24)):
        p, n = na_w(x, y)(0, 0)
        cz.append(blask(S, p, n, a, b, "as", obrot=o, gr=0.012))
    # maszt i wiatrowskaz: strzała z lotkami, na niej kogut
    M = kr(1.0)
    cz.append(kula(S, _dod(M, (0, 0.050, 0)), 0.088, "y", skala=(1.0, 0.75, 1.0), segm=9, n=5, bez_decymacji=True, tony=[{"ny": [0.35, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.3], "ton": "yd"}]))
    YA = M[1] + 0.235
    TT = [{"ny": [0.4, 1.01], "ton": "vj"}, {"ny": [-1.01, -0.4], "ton": "vd"}]
    w = lambda x, y=0.0, z=0.0: (M[0] + x, YA + y, M[2] + z)                                          # noqa: E731
    cz.append(loft(SW, [w(0, -0.170), w(0, 0.050)], 0.030, 0.030, "v", n=2.0, segm=6, konce=SZP, bez_decymacji=True, tony=[{"n": [-0.6, 0, 0.8, 0.6], "ton": "vj"}]))
    cz.append(loft(SW, [w(-0.36), w(0.33)], 0.029, 0.029, "v", n=2.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=TT))
    cz.append(loft(SW, [w(0.27), w(0.30), w(0.46)], [0.070, 0.100, 0.008], [0.030, 0.038, 0.012], "v", n=2.0, segm=4, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=TT))
    for zn in (1, -1):
        for x in (-0.36, -0.285, -0.210):
            cz.append(loft(SW, [w(x, 0.018 * zn), w(x - 0.065, 0.100 * zn)], [0.030, 0.030], 0.018, "v" if zn > 0 else "vd", n=3.0, segm=4, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                           tony=[{"ny": [0.4, 1.01], "ton": "vj"}]))
    cz += kogut(SW, w(0.0, 0.020), 0.620, tr("v"), "yc")
    siatki = {S: _s("Head", 5000), SW: dict(_s("Head", 1000), ruch=ZG.ruch(w(0.0), (0, 1, 0), kat=32.0, okres=4.6, bieg_kat=52.0, bieg_okres=1.5))}
    return P_.rzecz("helm", "Kapelusz z Wiatrowskazem", "Weather Wizard Weathervane Hat", _pole(0), siatki, cz, {}, {}, None, glowna=S, uszy=P_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def pogodynka_klata():
    """Żółty płaszcz przeciwdeszczowy: wielki błękitny kołnierz z patką na złoty guzik, rozcięcie z pomarańczowym wnętrzem, złote
    guziki i dziurki, naszyte chmurki i słońce, przeszycie nad rąbkiem; na rękawach po chmurce."""
    S, SD, SG, SR = "Klata", "Plaszcz_Dol", "Rekaw_Gora", "Rekaw"
    O = oslona([0.860, 0.875, 1.05, 1.25, 1.48, 1.70, 1.87], [0.828, 0.842, 0.842, 0.838, 0.832, 0.810, 0.700], [0.710, 0.724, 0.724, 0.722, 0.715, 0.680, 0.575], [6.0, 6.0, 5.4, 4.8, 4.0, 3.6, 3.2], C=0.012)
    D = oslona([0.455, 0.474, 0.582, 0.640, 0.690, 0.780, 0.880], [0.915, 0.932, 0.886, 0.840, 0.800, 0.790, 0.760], [0.865, 0.880, 0.836, 0.785, 0.705, 0.690, 0.650], [4.2, 4.2, 4.7, 5.2, 6.0, 6.0, 6.0],
               C=-0.012)
    JC = [{"ny": [0.45, 1.01], "ton": "zj"}, {"kat": [314, 345], "ton": "zd"}, {"ny": [-1.01, -0.5], "ton": "zd"}]
    cz = [O.bryla(S, "z", JC, segm=26, konce=SZP), D.bryla(SD, "z", JC + [{"ny": [-1.01, -0.6], "ton": "zc"}], segm=26, konce=SZP)]

    def brzeg(y):
        return 0.014 + 0.175 * (max(0.0, 1.42 - y) / 0.96) ** 1.15
    for siatka, Q, ys in ((S, O, (1.46, 1.28, 1.05, 0.87)), (SD, D, (0.70, 0.62, 0.55, 0.462))):
        cz.append(loft(siatka, [_przod(Q, 0.0, y, 0.004) for y in ys], [brzeg(y) for y in ys], 0.016, "zc", n=4.0, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
        for zn in (1, -1):                                           # brzegi pół płaszcza
            cz.append(loft(siatka, [_przod(Q, (brzeg(y) + 0.022) * zn, y, 0.012) for y in ys], 0.030, 0.028, "z", n=3.0, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                           tony=[{"kat": [0, 60] if zn > 0 else [120, 180], "ton": "zd"}, {"kat": [60, 180] if zn > 0 else [0, 120], "ton": "zj"}]))
    # guziki po lewej, dziurki po prawej
    na = _na_przod(O)
    for y in (1.330, 1.165, 1.000):
        p, n = na(brzeg(y) + 0.135, y)
        cz.append(krazek(S, p, n, 0.088, 0.088, "zd", gr=0.012, segm=10, plaski=True))
        cz.append(krazek(S, p, n, 0.072, 0.072, "y", "yd", gr=0.050, segm=10, wierzch=0.72))
        cz.append(blask(S, _dod(p, n, 0.050), _jedn(_dod(n, (-0.2, 0.3, 0))), 0.026, 0.020, "yj", gr=0.008, segm=6, wpust=0.02))
        cz.append(loft(S, [_przod(O, -brzeg(y) - x, y, 0.004) for x in (0.085, 0.175)], 0.013, 0.012, "zc", n=2.4, segm=4, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    p, n = _na_przod(D)(0.300, 0.590)
    cz.append(krazek(SD, p, n, 0.088, 0.088, "zd", gr=0.012, segm=10, plaski=True))
    cz.append(krazek(SD, p, n, 0.072, 0.072, "y", "yd", gr=0.050, segm=10, wierzch=0.72))
    # łaty: chmurka i słońce z przodu, chmurka na plecach
    od = lambda f, x0, y0, zn=1: (lambda u, v: f(x0 + u * zn, y0 + v))                               # noqa: E731
    cz += chmurka(S, od(na, -0.500, 1.120), 0.235, gr=0.036, szwy="c")
    cz += slonko(S, od(na, 0.560, 1.190), 0.185, ("o", "oj", "od", "od"), gr=0.032, obrot=12, segm=10)
    cz += chmurka(S, od(_na_przod(O, True), 0.10, 1.250, -1), 0.300, gr=0.036, szwy="c")
    # przeszycie nad rąbkiem i fałdy dołu
    ob = Obwod(D, 0.545)
    cz.append(loft(SD, [ob.punkt(ob.L * (0.545 + 0.910 * i / 24.0), 0.002, 0.545) for i in range(25)], 0.011, 0.012, "zd", n=2.0, segm=4, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    for kat, t in ((318, "zd"), (222, "zj"), (62, "zd"), (118, "zj")):
        cz.append(loft(SD, [_na(D, kat, y, w)[0] for y, w in ((0.700, 0.0), (0.640, 0.012), (0.572, 0.016))], [0.020, 0.040, 0.054], [0.010, 0.020, 0.024], t, n=2.0, segm=6, szer=(1, 0, 0), konce=SZP,
                       bez_decymacji=True))
    # wykładany kołnierz: szeroki pas materiału dookoła barków, z przodu dwa kanciaste rogi
    kr = po_lamanej([(0.150, 1.560, 0.885), (0.36, 1.605, 0.905), (0.66, 1.692, 0.822), (0.925, 1.765, 0.515), (1.020, 1.788, 0.08), (0.965, 1.792, -0.415), (0.735, 1.792, -0.752), (0.38, 1.792, -0.875),
                     (0.0, 1.792, -0.890)])
    PT = [i / 13.0 for i in range(14)]
    hh = [0.200 - 0.060 * min(1.0, u / 0.28) for u in PT]
    for zn in (1, -1):
        L = [(p[0] * zn, p[1], p[2]) for p in (kr(u) for u in PT)]
        cz.append(loft(S, L, hh, 0.056, "a", n=3.4, segm=8, szer=(0, 0.90, -0.42), konce=SZP, bez_decymacji=True,
                       tony=[{"kat": [0.1, 44.9], "ton": "aj"}, {"kat": [315.1, 359.9], "ton": "aj"}, {"kat": [135.1, 224.9], "ton": "ad"}]))
    ks = po_lamanej([(0.070, 1.655, 0.815), (0.30, 1.712, 0.850), (0.62, 1.785, 0.800), (0.87, 1.845, 0.52), (0.95, 1.872, 0.08), (0.90, 1.882, -0.38), (0.68, 1.882, -0.69), (0.36, 1.882, -0.80),
                     (0.0, 1.882, -0.815)])
    for zn in (1, -1):                                               # stójka: miękki wałek nad wyłogiem
        L = [(p[0] * zn, p[1], p[2]) for p in (ks(i / 11.0) for i in range(12))]
        cz.append(loft(S, L, [0.075 + 0.065 * min(1.0, i / 4.0) for i in range(12)], [0.045] + [0.070] * 11, "a", n=2.4, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                       tony=[{"kat": [0.1, 44.9], "ton": "aj"}, {"kat": [315.1, 359.9], "ton": "aj"}, {"kat": [135.1, 224.9], "ton": "ad"}]))
    # patka z guzikiem
    cz.append(pasek(S, [(-0.235, 1.585, 0.900), (-0.10, 1.572, 0.935), (0.06, 1.568, 0.942), (0.205, 1.578, 0.930)], (0, 1, 0), [0.058, 0.060, 0.062, 0.050], 0.040, ("a", "aj", "ad"), segm=8))
    K = (0.085, 1.570, 0.975)
    cz.append(krazek(S, K, (0, 0.05, 1), 0.060, 0.060, "y", "yd", gr=0.046, segm=10, wierzch=0.72))
    cz.append(blask(S, _dod(K, (-0.010, 0.012, 0.046)), (-0.2, 0.3, 1), 0.022, 0.017, "yj", gr=0.008, segm=6, wpust=0.02))
    # rękawy
    G = oslona([1.38, 1.40, 1.62, 1.80, 1.90], [0.340, 0.365, 0.360, 0.335, 0.24], [0.340, 0.365, 0.360, 0.335, 0.24], 2.6, X=0.86)
    cz.append(G.bryla(SG, "z", [{"ny": [0.45, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.5], "ton": "zd"}], segm=18, konce=SZP))
    R = oslona([1.095, 1.118, 1.242, 1.330, 1.480, 1.500], [0.382, 0.412, 0.390, 0.368, 0.345, 0.28], [0.382, 0.412, 0.390, 0.368, 0.345, 0.28], 2.6, X=0.86)
    cz.append(R.bryla(SR, "z", [{"kat": [195, 228], "ton": "zj"}, {"kat": [20, 60], "ton": "zd"}, {"ny": [-1.01, -0.8], "ton": "zc"}], segm=18, konce=SZP))
    cz.append(_pas_po(SR, R, 1.175, 19, 0.012, 0.012, 0.002, "zd", [], n=2.0, segm=4))
    cz += chmurka(SR, lambda u, v: _na(R, 292 + math.degrees(u / 0.375), 1.325 + v), 0.165, gr=0.032, szwy=None, plaski=True)
    return P_.rzecz("klata", "Peleryna w Słońca i Chmurki", "Weather Wizard Sun and Cloud Raincoat", _pole(1),
                    {S: _s("UpperTorso", 5000), SD: _s("LowerTorso", 1400), SG: _s("LeftUpperArm", 400, para="x"), SR: _s("LeftLowerArm", 700, para="x")}, cz, {}, {}, None, **KLATA_KW)


def pogodynka_rekawice():
    """Błękitne rękawice w krople deszczu: trzy pękate palce, kciuki po obu stronach i gładki żółty mankiet."""
    S = "Rekawica"
    O = oslona([0.585, 0.660, 0.800, 0.900, 0.965, 1.010], [0.23, 0.316, 0.346, 0.330, 0.306, 0.29], [0.22, 0.300, 0.330, 0.318, 0.298, 0.28], 2.6, X=RX, C=0.010)
    cz = [O.bryla(S, "a", [{"kat": [195, 225], "ton": "aj"}, {"kat": [315, 345], "ton": "ad"}], segm=18, konce=SZP)]
    for dx, r, y, z in ((-0.205, 0.142, 0.690, 0.190), (0.0, 0.156, 0.665, 0.225), (0.205, 0.142, 0.690, 0.190)):
        c = (RX + dx, y, z)
        cz.append(klebek(S, c, r, ("aj", "a", "a", "ad"), (0.98, 1.30, 1.05), segm=12, n=7))
        cz.append(blask(S, _dod(c, (-r * 0.36, r * 0.62, r * 0.80)), (-0.40, 0.52, 0.9), 0.022, 0.042, "as", obrot=-14, gr=0.008, segm=6))
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.330 * zn, 0.800, 0.075), 0.130, ("aj", "a", "a", "ad"), (0.84, 1.26, 1.0), segm=10, n=7))
    for kat, y in ((258, 0.915), (284, 0.880), (238, 0.850), (268, 0.815), (305, 0.915), (62, 0.900), (90, 0.850), (118, 0.900), (74, 0.760), (106, 0.755)):
        p, n = _na(O, kat, y, 0.003)
        cz.append(kropla(S, p, n, 0.092, "as"))
    M = oslona([0.990, 1.005, 1.030, 1.135, 1.160, 1.175], [0.29, 0.325, 0.336, 0.344, 0.330, 0.26], [0.29, 0.325, 0.336, 0.344, 0.330, 0.26], 2.6, X=RX)
    cz.append(M.bryla(S, "z", [{"kat": [195, 228], "ton": "zj"}, {"kat": [312, 345], "ton": "zd"}, {"ny": [0.5, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.4], "ton": "zd"}], segm=18, konce=SZP))
    return P_.rzecz("rekawice", "Rękawice w Krople", "Weather Wizard Raindrop Gloves", _pole(2), {S: _s("LeftHand", 2200, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def pogodynka_pas():
    """Granatowy pas: pośrodku okrągły barometr w złotej oprawie (kremowa tarcza z kreskami, czerwona wskazówka, słońce i kropla),
    z lewej na rączce wisi złożona żółta parasolka z błękitną opaską."""
    S = "Pas"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    b, ob = _pas_skorzany(S, tr("n"), "nc", Y0=Y0, Y1=Y1, rant=0.010, A=0.898)
    cz, s0 = [b], ob.L / 2.0
    # barometr
    c = ob.punkt(s0, 0.0, YS)
    N, R = (0, 0, 1), 0.198
    q = lambda x, y, z=0.0: (c[0] + x, c[1] + y, c[2] + z)                                            # noqa: E731
    for zn in (1, -1):                                               # ucha oprawy
        for y in (0.062, -0.062):
            cz.append(pasek(S, [ob.punkt(s0 + x * zn, 0.012, YS + y) for x in (0.130, 0.200, 0.262)], (0, 1, 0), [0.030, 0.026, 0.020], 0.030, ZLOTO, segm=6, n=3.0))
    cz.append(krazek(S, q(0, 0, 0.015), N, R, R, "y", "yd", gr=0.045, segm=18))
    cz.append(loft(S, [q(math.sin(k) * (R - 0.028), math.cos(k) * (R - 0.028), 0.062) for k in [2 * math.pi * i / 20.0 for i in range(21)]], 0.032, 0.032, "y", n=2.2, segm=6, szer=(0, 0, 1), konce=SZP,
                   bez_decymacji=True, tony=[{"n": [-0.45, 0.65, 0.62, 0.55], "ton": "yj"}, {"ny": [-1.01, -0.45], "ton": "yd"}]))
    cz.append(krazek(S, q(0, 0, 0.055), N, R - 0.045, R - 0.045, "k", gr=0.014, segm=18, plaski=True))
    F = 0.070
    for k in range(-105, 106, 35):                                   # kreski podziałki
        x, y = math.sin(math.radians(k)), math.cos(math.radians(k))
        cz.append(loft(S, [q(x * r, y * r, F) for r in (0.108, 0.140)], 0.0085, 0.008, "c", n=2.0, segm=4, konce=SZP, bez_decymacji=True))
    d = _jedn((0.62, 0.78, 0))
    cz.append(loft(S, [q(d[0] * r, d[1] * r, F + 0.012) for r in (-0.045, -0.02, 0.030, 0.118)], [0.012, 0.018, 0.022, 0.004], 0.010, "r", n=2.0, segm=4, szer=(0.78, -0.62, 0), konce=SZP, bez_decymacji=True))
    cz.append(krazek(S, q(0, 0, F), N, 0.024, 0.024, "y", gr=0.030, segm=8, plaski=True))
    cz.append(krazek(S, q(-0.082, -0.070, F - 0.004), N, 0.028, 0.028, "o", gr=0.012, segm=8, plaski=True))
    cz.append(kropla(S, q(0.082, -0.072, F - 0.002), N, 0.070, "ad", w=0.32, gr=0.013))
    # parasolka: rączka przełożona przez pas, złożona czasza, okucie
    s = s0 + 0.530
    t = ob.styczna(s)
    u = lambda x, y, w=0.066: _dod(ob.punkt(s, w, y), t, x)                                          # noqa: E731
    cz.append(loft(S, [u(-0.130, Y1 - 0.060), u(-0.130, Y1 + 0.010), u(-0.105, Y1 + 0.066), u(-0.062, Y1 + 0.090), u(-0.020, Y1 + 0.066), u(0.0, Y1 + 0.005), u(0.0, Y1 - 0.09), u(0.0, Y0 + 0.035)], 0.029, 0.029,
                   "y", n=2.0, segm=6, szer=(0, 0, 1), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "yj"}, {"n": [-0.5, 0, 0.8, 0.6], "ton": "yj"}, {"n": [0.8, -0.2, -0.2, 0.5], "ton": "yd"}]))
    cz.append(loft(S, [u(0, Y0 + 0.050), u(0, Y0 - 0.040)], 0.019, 0.019, "s", n=2.0, segm=6, konce=SZP, bez_decymacji=True))
    ys = [Y0 + v for v in (-0.018, -0.022, -0.070, -0.118, -0.170, -0.255, -0.335, -0.400)]
    rr = [0.050, 0.108, 0.074, 0.058, 0.084, 0.102, 0.072, 0.024]
    fa = [{"kat": [45 * k + 0.1, 45 * k + 44.9], "ton": "zd"} for k in (1, 3, 5, 7)] + [{"kat": [45 * k + 0.1, 45 * k + 44.9], "ton": "zj"} for k in (4, 0)]
    cz.append(loft(S, [u(0, y) for y in ys], rr, rr, "z", n=2.0, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=fa + [{"ny": [0.7, 1.01], "ton": "zc"}]))
    for k in range(6):                                               # rozchylone rogi czaszy nad opaską
        a = math.radians(60 * k + 30)
        p = u(0, ys[1])
        cz.append(loft(S, [_dod(p, (0.050 * math.cos(a), -0.030, 0.050 * math.sin(a))), _dod(p, (0.136 * math.cos(a), 0.032, 0.136 * math.sin(a)))], [0.036, 0.006], [0.020, 0.006], "zj" if k % 2 else "z", n=2.0, segm=4,
                       szer=(-math.sin(a), 0, math.cos(a)), konce=SZP, bez_decymacji=True))
    cz.append(loft(S, [u(0, Y0 + v) for v in (-0.092, -0.098, -0.136, -0.142)], [0.058, 0.076, 0.076, 0.058], [0.058, 0.076, 0.076, 0.058], "a", n=2.0, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "aj"}, {"ny": [-1.01, -0.4], "ton": "ad"}]))
    cz.append(loft(S, [u(0, Y0 - 0.385), u(0, Y0 - 0.455)], [0.024, 0.014], [0.024, 0.014], "s", n=2.0, segm=6, konce=SZP, bez_decymacji=True))
    return P_.rzecz("pas", "Pas z Barometrem", "Weather Wizard Barometer Belt", _pole(3), {S: _s("LowerTorso", 2500)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def pogodynka_buty():
    """Żółte kalosze: prosta cholewa z grubym rantem, pękaty lśniący nosek z białą chmurką, przeszycie noska i gruba błękitna
    podeszwa z obcasem."""
    SG, SS = "But_Golen", "But_Stopa"
    G = oslona([0.15, 0.24, 0.36, 0.480], [0.290, 0.282, 0.286, 0.292], [0.290, 0.282, 0.286, 0.292], 2.8, X=BX)
    cz = [G.bryla(SG, "z", [{"kat": [195, 225], "ton": "zj"}, {"kat": [312, 345], "ton": "zd"}, {"ny": [0.5, 1.01], "ton": "zc"}], segm=18, konce=SZP)]
    cz.append(_pas_po(SG, G, 0.448, 19, 0.050, 0.044, 0.010, "z", [{"ny": [0.35, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.4], "ton": "zd"}], n=3.0))
    cz.append(loft(SS, [(BX, 0.195, -0.29), (BX, 0.205, -0.22), (BX, 0.222, 0.02), (BX, 0.222, 0.24), (BX, 0.210, 0.44), (BX, 0.200, 0.55)], [0.18, 0.268, 0.286, 0.294, 0.288, 0.22],
                   [0.070, 0.112, 0.135, 0.140, 0.130, 0.09], "z", n=2.7, segm=14, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.72, 1.01], "ton": "zj"}, {"ny": [-1.01, -0.05], "ton": "zd"}]))
    CN, SK = (BX, 0.190, 0.500), (0.316, 0.205, 0.350)
    cz.append(kula(SS, CN, 1.0, "z", skala=SK, segm=16, n=9, bez_decymacji=True, tony=[{"ny": [0.86, 1.01], "ton": "zj"}, {"ny": [-1.01, 0.0], "ton": "zd"}]))

    def nosek(kx, ky, w=0.0):
        """Punkt i normalna na nosku: kx = w lewo kota, ky = wysokość (°)."""
        a, e = math.radians(kx), math.radians(ky)
        d = (math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
        n = _jedn(tuple(d[i] / SK[i] for i in range(3)))
        return _dod(tuple(CN[i] + SK[i] * d[i] for i in range(3)), n, w), n
    cz += chmurka(SS, lambda u, v: nosek(math.degrees(u / 0.300), 45 + math.degrees(v / 0.265)), 0.170, gr=0.026, segm=10, plaski=False)
    cz.append(loft(SS, [(BX + x, 0.372 - 0.110 * (abs(x) / 0.29) ** 2.4, z) for x, z in ((0.285, 0.10), (0.240, 0.215), (0.130, 0.290), (0.0, 0.315), (-0.130, 0.290), (-0.240, 0.215), (-0.285, 0.10))],
                   0.018, 0.014, "zd", n=2.2, segm=5, szer=(0, 0, 1), konce=SZP, ile=13, bez_decymacji=True))
    p, n = nosek(-52, 40)
    cz.append(blask(SS, p, n, 0.022, 0.050, "k", obrot=-20, gr=0.009))
    # błękitna podeszwa z obcasem
    ZS, WS = (-0.345, -0.30, -0.05, 0.20, 0.40, 0.56, 0.68, 0.77, 0.835, 0.870), (0.20, 0.285, 0.302, 0.316, 0.326, 0.322, 0.296, 0.244, 0.170, 0.080)
    cz.append(loft(SS, [(BX, 0.098, z) for z in ZS], WS, [0.030] + [0.038] * 8 + [0.030], "a", n=3.0, segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.70, 1.01], "ton": "aj"}]))
    cz.append(loft(SS, [(BX, 0.032, z) for z in ZS[3:]], [0.27] + [v - 0.012 for v in WS[4:]], 0.032, "ad", n=4.0, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.6], "ton": "ac"}]))
    cz.append(loft(SS, [(BX, 0.032, z) for z in (-0.340, -0.30, -0.08, -0.05)], [0.19, 0.275, 0.290, 0.26], 0.032, "ad", n=4.0, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.6], "ton": "ac"}]))
    return P_.rzecz("buty", "Kalosze", "Weather Wizard Rain Boots", _pole(4), {SG: _s("LeftLowerLeg", 900, para="x"), SS: _s("LeftFoot", 2100, para="x")}, cz, {}, {}, None, zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def pogodynka():
    return P_.zestaw("Mag, Góry", [pogodynka_helm(), pogodynka_klata(), pogodynka_rekawice(), pogodynka_pas(), pogodynka_buty()])


ZWYKLE43 = {"gory_zwykly_baca": baca, "gory_zwykly_jodlujacy": jodlujacy, "gory_zwykly_pogodynka": pogodynka}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in ZWYKLE43.items():
        zg.ZESTAWY[id_] = fn
