# -*- coding: utf-8 -*-
"""SET KITSUNE — Łuk Lisiego Ognia (model gładki z ikony). Status: propozycja. Rejestruje się w katalogu
bronie_gladkie_legendy (L) w pamięci procesu (set_kitsune.py); wspólnych plików nie zmienia.

Układ broni: majdan w zerze, ramiona wzdłuż Y, strzała leci w +Z, cięciwa po stronie −Z.

TRZYMANIE (D-345, Paweł 24.12.2026): chwyt wpisany na stałe w CHWYT_LUKU niżej — nasz set nie czyta cudzych plików."""
import math
import os

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import bronie_gladkie as BG
from swiat.postacie import bronie_gladkie_legendy as L
from swiat.postacie import set_kitsune_wspolne as KW

loft, stozek, kula = ZG.loft, ZG.stozek, ZG.kula
BRON = "kitsune_bron"
ARKUSZ_PX = 512
tasma = KW.tasma
ZL = [{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.35], "ton": "zd"}]

# łęczysko w płaszczyźnie (y, z): brzusiec do przodu (+Z), końce cofnięte ku cięciwie
RAMIE = ((0.0, 0.0), (0.20, 0.035), (0.38, 0.065), (0.53, 0.020), (0.66, -0.12), (0.775, -0.33))
CIECIWA_Y, CIECIWA_Z = 0.775, -0.345

# Chwyt łuku w lewej łapie. Wartość przepisana 24.12.2026 ze stałej CHWYT_LUKU w bronie_ikony_v4_luki_kostury.py (wspólna
# reguła chwytu dla łuków z D-342/D-345, praca Pawła w toku). Gdy tamta reguła się zmieni, tę linię trzeba poprawić ręcznie.
CHWYT_LUKU = {"zaczep": "LeftGripAttachment", "pos": (0.0, 0.0, 0.08), "rot": (66.22, 115.09, 33.35)}


def chwyt(stary=False):
    """(zaczep, pos, rot) łuku na kocie: reguła D-345 albo (stary=True) dzisiejszy chwyt rodzaju z chwyty.py."""
    if not stary:
        return CHWYT_LUKU["zaczep"], tuple(CHWYT_LUKU["pos"]), tuple(CHWYT_LUKU["rot"])
    from swiat.postacie import chwyty as CH
    zaczep, pos, rot = CH.KOREKTY_KOTA["luk"]
    return zaczep, tuple(pos), tuple(rot)


def _ramie(znak):
    """Punkty środka ramienia (znak = +1 górne, −1 dolne)."""
    return [(0.0, znak * y, z) for y, z in RAMIE]


def _na_ramieniu(znak, y):
    ys = [q[0] for q in RAMIE]
    i = max(0, min(len(ys) - 2, sum(1 for v in ys if v <= y) - 1))
    u = (y - ys[i]) / (ys[i + 1] - ys[i])
    return (0.0, znak * y, RAMIE[i][1] + (RAMIE[i + 1][1] - RAMIE[i][1]) * u)


def _owijka(S, znak, y0, y1, a, b):
    """Czerwony rękaw na łęczysku ze złotymi obrączkami i ciemnym oplotem."""
    pts = [_na_ramieniu(znak, y0 + (y1 - y0) * i / 4.0) for i in range(5)]
    cz = [loft(S, pts, a, b, "k", segm=10, konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"kat": [20, 120], "ton": "kj"}])]
    for y in (y0, y1):
        p, q = _na_ramieniu(znak, y - 0.018), _na_ramieniu(znak, y + 0.018)
        cz.append(loft(S, [p, q], a * 1.18, b * 1.18, "z", segm=10, kopula=0.4, bez_decymacji=True, tony=ZL))
    for i in (1, 2, 3):
        p = _na_ramieniu(znak, y0 + (y1 - y0) * (i / 4.0 - 0.03))
        q = _na_ramieniu(znak, y0 + (y1 - y0) * (i / 4.0 + 0.03))
        cz.append(loft(S, [p, q], a * 1.06, b * 1.06, "kd", segm=10, konce=("plaski", "plaski"), bez_decymacji=True))
    return cz


def _kita(S, znak, pts, gr):
    """Puszysta lisia kita na końcu ramienia: biała, turkusowa końcówka z zębatą granicą z języków ognia."""
    n = len(pts)
    a = [0.052, 0.120, 0.158, 0.128, 0.078, 0.008][:n]
    a = [v * gr for v in a]
    cz = [loft(S, pts, a, a, "w", segm=10, konce=("kopula", "szpic"), kopula=0.5, ile=13, bez_decymacji=True,
               tony=[{"t": [0.64, 1.0], "ton": "n"}, {"kat": [40, 130], "ton": "wj"}])]
    # języki turkusu schodzące na biel i kępki białego futra u nasady
    cx, cy, cz_ = pts[3]
    bx, by, bz = pts[1]
    for sx, sy in ((1, 0.0), (-1, 0.0), (0, 1.0), (0, -1.0)):
        o = (sx * a[3] * 0.80, 0.0, sy * a[3] * 0.80)
        p0 = (cx + o[0], cy + o[1], cz_ + o[2])
        cel = pts[2]
        p1 = (cel[0] + o[0] * 1.18, cel[1] + (by - cel[1]) * 0.10, cel[2] + o[2] * 1.18)
        cz.append(loft(S, [p0, p1], [a[3] * 0.50, 0.006], [a[3] * 0.30, 0.006], "n", segm=8, konce=("kopula", "szpic"),
                       ile=5, bez_decymacji=True, tony=[{"ny": [0.2, 1.0], "ton": "nj"}]))
    for sx in (-1, 1):
        cz.append(loft(S, [(sx * 0.05, by, bz + 0.02), (sx * 0.105, by - znak * 0.09, bz + 0.05)], [0.060, 0.006], [0.05, 0.006], "w",
                       segm=8, konce=("kopula", "szpic"), ile=5, bez_decymacji=True))
    return cz


def luk():
    S = BRON
    cz = []
    for znak in (1, -1):
        cz.append(loft(S, _ramie(znak), [0.066, 0.062, 0.056, 0.052, 0.046, 0.042], [0.082, 0.078, 0.068, 0.062, 0.054, 0.048],
                       "t", n=2.4, segm=10, konce=("plaski", "kopula"), ile=12, bez_decymacji=True,
                       tony=[{"kat": [30, 110], "ton": "tj"}, {"kat": [210, 330], "ton": "tc"}]))
        cz += _owijka(S, znak, 0.595 if znak > 0 else 0.56, 0.735, 0.064, 0.074)
    # majdan: czerwona owijka na krzyż, złote pierścienie (pięść kota obejmuje ten odcinek)
    cz.append(loft(S, [(0, -0.22, 0.038), (0, -0.11, 0.010), (0, 0.0, 0.0), (0, 0.11, 0.012)], 0.078, 0.092, "k", segm=12,
                   konce=("plaski", "plaski"), ile=9, bez_decymacji=True, tony=[{"kat": [30, 110], "ton": "kj"}]))
    for zn in (1, -1):
        pts = []
        for i in range(25):
            u = i / 24.0
            y = -0.20 + 0.29 * u
            k = zn * 2 * math.pi * 1.6 * u
            z = 0.038 * max(0.0, -y / 0.22)
            pts.append((0.081 * math.cos(k), y, z + 0.095 * math.sin(k)))
        cz.append(loft(S, pts, 0.014, 0.014, "kd", segm=4, kopula=0.5, bez_decymacji=True))
    for y, z, r in ((-0.235, 0.040, 1.0), (0.12, 0.014, 1.0)):
        cz.append(loft(S, [(0, y - 0.028, z), (0, y + 0.028, z)], 0.092 * r, 0.107 * r, "z", segm=12, kopula=0.4,
                       bez_decymacji=True, tony=ZL))
    # ZŁOTA GŁOWA LISA nad majdanem, pyskiem w stronę strzału
    h = (0.0, 0.405, 0.095)                          # powyżej pięści: większa łapa zasłaniała głowę lisa

    def p(u, v, w):
        return (h[0] + u, h[1] + v, h[2] + w)
    cz.append(kula(S, p(0, 0, 0), 0.128, "z", skala=(1.05, 1.0, 1.0), segm=12, n=9, tony=ZL, bez_decymacji=True))
    cz.append(loft(S, [p(0, -0.015, 0.06), p(0, -0.035, 0.17), p(0, -0.055, 0.27)], [0.085, 0.052, 0.020], [0.068, 0.043, 0.018],
                   "z", segm=10, kopula=0.6, ile=7, bez_decymacji=True, tony=ZL))
    cz.append(kula(S, p(0, -0.048, 0.285), 0.026, "tc", segm=8, n=5, bez_decymacji=True))
    for sx in (-1, 1):
        cz.append(loft(S, [p(sx * 0.072, 0.075, -0.005), p(sx * 0.100, 0.165, -0.025), p(sx * 0.125, 0.265, -0.065)],
                       [0.058, 0.040, 0.004], [0.040, 0.028, 0.004], "z", segm=8, konce=("kopula", "szpic"), ile=6,
                       bez_decymacji=True, tony=ZL))
        cz.append(loft(S, [p(sx * 0.076, 0.10, 0.028), p(sx * 0.100, 0.17, 0.004), p(sx * 0.118, 0.232, -0.040)],
                       [0.028, 0.020, 0.003], 0.012, "o", segm=6, konce=("kopula", "szpic"), ile=5, bez_decymacji=True))
        cz.append(loft(S, [p(sx * 0.085, -0.040, 0.075), p(sx * 0.150, -0.075, 0.010), p(sx * 0.185, -0.060, -0.055)],
                       [0.050, 0.040, 0.004], [0.040, 0.030, 0.004], "zj", segm=8, konce=("kopula", "szpic"), ile=6,
                       bez_decymacji=True))                                                  # kępka policzka
        cz.append(loft(S, [p(sx * 0.052, 0.020, 0.122), p(sx * 0.094, 0.030, 0.102), p(sx * 0.128, 0.058, 0.055)],
                       [0.012, 0.027, 0.004], 0.014, "nj", segm=8, szer=(0, 1, 0), konce=("szpic", "szpic"), ile=6,
                       bez_decymacji=True, siatka_="oko"))                                    # turkusowe ślepie
    for c in cz:
        if c.pop("siatka_", None):
            c["siatka"] = "Swiec_Ogien"
    # lisie kity na końcach: górna zawija się do przodu (przecinek z ikony), dolna w dół i do przodu. Grzbiet kit bliżej
    # łęczyska niż w pierwszej rundzie: tyłem zahaczały o kaptur i połę kimona
    cz += _kita(S, 1, [(0, 0.765, -0.320), (0, 0.878, -0.295), (0, 0.990, -0.205), (0, 1.055, -0.070), (0, 1.030, 0.050),
                       (0, 0.935, 0.080)], 0.92)
    cz += _kita(S, -1, [(0, -0.765, -0.325), (0, -0.862, -0.325), (0, -0.965, -0.250), (0, -1.020, -0.125),
                        (0, -1.025, 0.000), (0, -0.960, 0.095)], 0.90)
    s = loft(S, [(0, CIECIWA_Y, CIECIWA_Z), (0, 0.0, CIECIWA_Z), (0, -CIECIWA_Y, CIECIWA_Z)], 0.013, 0.013, "nj", segm=6,
             konce=("plaski", "plaski"), bez_decymacji=True)
    s["nazwa"] = "cieciwa"
    cz.append(s)
    for i, c in enumerate(cz):
        c.setdefault("nazwa", "c%d" % i)
    zacz = {"Efekt_Orbita": L.zaczep((0, 0.0, 0), opis="majdan"), "Efekt_Iskry": L.zaczep((0, 0.3, 0.1), opis="lisi ognik"),
            "Efekt_Smuga0": L.zaczep((0, 0, -0.05), opis="początek smugi"),
            "Efekt_Smuga1": L.zaczep((0, 0, 0.5), opis="koniec smugi (kierunek strzału +Z)")}
    ef = L.efekty_wzor(BRON, "Łuk Lisiego Ognia", "Kitsune", "zwiadowca", "24C8BC", "F46228", "smuga,iskry", zacz,
                       {"Swiec_Ogien": {"neon": KW.P["nj"], "puls": 0.7}}, 0.6)
    opis = {"id": BRON, "klucz": BRON, "paleta": KW.P, "budzet": 6000, "czesci": cz, "efekty": ef,
            "zaczep": "LeftGripAttachment", "skala_px": 1.0,
            "siatki": {BRON: {"budzet": 6000}, "Swiec_Ogien": {"budzet": 200, "neon": KW.P["nj"]}},
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (1.0, 0.05, 0.06)},
                       {"nazwa": "trzy_czwarte", "obrot": (0, 0, 0), "kamera": (-0.75, 0.2, 0.7)},
                       {"nazwa": "bok", "obrot": (0, 0, 0), "kamera": (0.15, 0.1, 1.0)}]}
    for c in opis["czesci"]:
        c.setdefault("siatka", BRON)
    return L.cieciwa_osobno(opis, BRON)


def _ikona_biala(wyj):
    from PIL import Image
    os.makedirs(wyj, exist_ok=True)
    cel = os.path.join(wyj, "KitsuneWeapon_biale.png")
    if not os.path.isfile(cel):
        im = Image.open(os.path.join(ZG.REPO, "assets", "processed", "SklepPremium", "KitsuneWeapon.png")).convert("RGBA")
        t = Image.new("RGBA", im.size, (255, 255, 255, 255))
        t.alpha_composite(im)
        t.convert("RGB").save(cel)
    return cel


def zarejestruj(robocze):
    L.IKONY[BRON] = (_ikona_biala(robocze), (0, 0, ARKUSZ_PX, ARKUSZ_PX), 1.0)
    L.BRONIE[BRON] = luk
    L.NAZWY[BRON] = "Łuk Lisiego Ognia / Foxfire Bow (Kitsune, legenda, Zwiadowca)"
    L.KLASY[BRON] = "zwiadowca"
    L.AKTORZY[BRON] = dict(L._AK["zwiadowca"], chwyt="luk")
    L.RODZAJE_BRONI[BRON] = "luk"
    L.zarejestruj()
    if not getattr(BG.korekta, "_kitsune", False):                   # tylko w tym procesie: chwyt z reguły D-345
        stara = BG.korekta

        def korekta(id_):
            return chwyt() if id_ == BRON else stara(id_)
        korekta._kitsune = True
        BG.korekta = korekta


def buduj():
    L.main(["wszystko", "--tylko", BRON])


def scena(stary=False):
    """Scena bron_w_zbroi z łukiem w PRAWDZIWYM chwycie. Scena.punkty() dla broni liczy obrót z pochylenia rodzaju
    (chwyty.obrot_korekty) i pomija obrót podany przez korektę, więc dla chwytu D-345 mierzyła inne ustawienie."""
    import numpy as np
    from swiat.postacie import bron_w_zbroi as BZ
    zaczep, pos, rot = chwyt(stary)
    poprzednia = BG.korekta
    BG.korekta = lambda i, p=poprzednia: (zaczep, pos, rot) if i == BRON else p(i)
    try:
        s = BZ.Scena(BRON, "bron")
    finally:
        BG.korekta = poprzednia

    def punkty(u=None):
        R, t = s.PW._rama_korekty(s.p, zaczep, pos, rot)
        return s.P @ np.asarray(R).T + np.asarray(t)
    s.punkty = punkty
    return s


def kontrola(rasy=None):
    """Łuk względem zbroi Kitsune i ciała w klipach Zwiadowcy (kot człowiek): chwyt D-345 i dzisiejszy."""
    from swiat.postacie import bron_w_zbroi as BZ
    for nazwa, stary in (("chwyt D-345", False), ("chwyt dzisiejszy", True)):
        print("#####", nazwa, chwyt(stary))
        BZ.wypisz(*(lambda s: (s, s.obecne(), 10))(scena(stary)))
