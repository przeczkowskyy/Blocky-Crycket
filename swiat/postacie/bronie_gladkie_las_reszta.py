# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — LAS, ZWIADOWCA I WOJOWNIK: dziewięć broni puli Lv 1–10 przebudowanych z ikon UI metodą gładką
(D-243, Paweł 6.12.2026: „to przebuduj resztę”). Druga część serii po `bronie_gladkie_las_mag.py`.

Zastępują stare modele z klocków pod TYMI SAMYMI id (katalog, kuźnia i zapisy graczy bez zmian):
  Zwiadowca (bronie_klas.py):
    zwiad_luk_z_wieszaka       — drewniany wieszak jako łęczysko, druciany haczyk z przodu majdanu (ItemHangerBow)
    zwiad_luk_tropiciela       — gałąź opleciona zielonym pnączem, listki, niebieskie piórka u góry (ItemTrackerBow)
    zwiad_noz_do_masla         — nóż z zaokrąglonym końcem, mosiężny pierścień, rękojeść ze sznurkiem (ItemButterKnife)
    zwiad_sztylet_z_szyszki    — szyszka jako głowica, owijka z liści, kamienny jelec, krótka klinga (ItemPineconeDagger)
  Wojownik (pula_wojownika.py, ikony z arkusza Pawła Zestaw_Wojownik<N>_Bron):
    kot_rycerz_podworkowy_miecz — Miecz ze Sztachety: jasna sztacheta z łatami i gwoździem
    kot_rycerz_targowy_miecz    — Tasak Rzeźnika Bolka: prostokątna klinga z otworem, rękojeść z nitami
    kot_rycerz_kuchenny_miecz   — Pogrzebacz z Kominka: długi czarny pręt z hakiem, jelec w V
    kot_rycerz_mleczarz_miecz   — Zardzewiały Kordelas: krzywa klinga z rdzą, mosiężny kabłąk
    kot_rycerz_giermek_miecz    — Miecz Giermka: prosta klinga ze zbroczem, złoty jelec, szara głowica

Długości jak dotychczasowe modele (klipy walki bez zmian), chwyt rodzajowy bez własnego pochylenia. Łuki: płaszczyzna
YZ, cięciwa po −Z jako część „cieciwa” (bronie_gladkie wynosi ją poza siatkę do <id>_cieciwa.json — w grze dwa Beamy).

    python -B swiat/postacie/bronie_gladkie_las_reszta.py wszystko    # Blender: GLB, rendery, kontrola, plansze
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie_las_mag as LM  # noqa: E402

_r, _ik, _kij, _sek, _walec, _pasy, _obrot, _kula, _kolec = (LM._r, LM._ik, LM._kij, LM._sek, LM._walec, LM._pasy,
                                                             LM._obrot, LM._kula, LM._kolec)
UJECIA = LM.UJECIA


def _zik(nr):
    return os.path.join(REPO, "assets", "processed", "ZestawyIkony", "Zestaw_Wojownik%d_Bron" % nr).replace("\\", "/")


def _ujecia_luku():
    from swiat.postacie import bronie_gladkie_bagno as B
    return B.ujecia_luku()


def _opis(id_, klucz, paleta, czesci, budzet, luk=False):
    return {"id": id_, "klucz": klucz, "paleta": paleta, "budzet": budzet, "czesci": czesci,
            "zaczep": "LeftGripAttachment" if luk else "RightGripAttachment", "skala_px": 1.0,
            "ujecia": _ujecia_luku() if luk else UJECIA}


def _plaska(nazwa, punkty, a, b, ton, tony=None, n=3.0, konce=("plaski", "szpic"), segm=14, szer=(1, 0, 0), bez=False):
    """Płaska część (klinga, deska): loft o przekroju superelipsy, a = półszerokość wzdłuż X, b = półgrubość."""
    c = {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p] for p in punkty], "a": a, "b": b, "n": n,
         "segm": segm, "szer": szer, "konce": list(konce), "ton": ton, "tony": list(tony or [])}
    if bez:
        c["bez_decymacji"] = True
    return c


def _lata(nazwa, x, y, z, w, h, ton, gr=0.012):
    """Mała płaska łata / plama na licu (prostokąt o zaokrąglonych rogach) w punkcie (x, y) na głębokości z."""
    return {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(x), _r(y - h / 2), _r(z)], [_r(x), _r(y), _r(z)], [_r(x), _r(y + h / 2), _r(z)]],
            "a": w / 2.0, "b": gr, "n": 5.0, "segm": 8, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": ton,
            "bez_decymacji": True}


def _cieciwa(y_g, y_d, z, r=0.014):
    return {"typ": "loft", "nazwa": "cieciwa", "punkty": [[0.0, _r(y_g), _r(z)], [0.0, _r((y_g + y_d) / 2.0), _r(z)], [0.0, _r(y_d), _r(z)]],
            "a": r, "b": r, "n": 2.0, "segm": 8, "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "ton": "cieciwa"}


def _leczysko(nazwa, wys, wygiecie, r0, r1, wykl=1.5, fala=0.0, ton="leczysko", tony=None, splaszcz=1.0, n=24):
    """Łęczysko w płaszczyźnie YZ: z(y) = −wygiecie·(|y|/połowa)^wykl (końce ku łucznikowi), promień r0 w majdanie, r1
    na końcach. Zwraca (część, z końców)."""
    pol = wys / 2.0
    pkt, aa, bb = [], [], []
    for i in range(n + 1):
        y = pol - wys * i / float(n)
        u = abs(y) / pol
        z = -wygiecie * (u ** wykl) + fala * math.sin(i * 1.7) * (1.0 - 0.6 * u)
        rr = r0 + (r1 - r0) * u
        pkt.append([_r(fala * 0.6 * math.sin(i * 2.3 + 1.0)), _r(y), _r(z)])
        aa.append(_r(rr * splaszcz))
        bb.append(_r(rr))
    return ({"typ": "loft", "nazwa": nazwa, "punkty": pkt, "a": aa, "b": bb, "n": 2.0, "segm": 14, "szer": (1, 0, 0),
             "konce": ["kopula", "kopula"], "ton": ton, "tony": list(tony or []), "bez_decymacji": True}, -wygiecie)


DREWNO = LM.DREWNO
STAL = {"stal": "B9C2CE", "stal_jasna": "E6ECF2", "stal_ciemna": "7E8896"}


# =========================================================================== ZWIADOWCA 1. Łuk z Wieszaka
def luk_z_wieszaka():
    wys, wyg = 1.72, 0.30
    lecz, zk = _leczysko("leczysko", wys, wyg, 0.075, 0.05, wykl=1.2, ton="wieszak", splaszcz=0.72,
                         tony=[{"ton": "wieszak_jasny", "kat": [150, 210]}, {"ton": "wieszak_ciemny", "kat": [330, 30]}])
    cz = [lecz]
    for znak in (1.0, -1.0):                                             # zaokrąglone, lekko odgięte końce wieszaka
        cz.append(_kula("koniec %s" % ("gora" if znak > 0 else "dol"), (0.0, znak * (wys / 2.0 + 0.01), zk + 0.01), 0.062,
                        "wieszak", skala=(0.75, 1.0, 1.0)))
    # druciany haczyk z przodu majdanu: szyjka do przodu, potem pętla w górę
    hak = [[0.0, 0.0, 0.05], [0.0, 0.0, 0.22]]
    for i in range(9):
        a = math.radians(-90 + 26 * i)
        hak.append([0.0, _r(0.11 + 0.11 * math.sin(a)), _r(0.22 + 0.11 * math.cos(a))])
    cz.append({"typ": "loft", "nazwa": "haczyk", "punkty": hak, "a": 0.024, "b": 0.024, "n": 2.0, "segm": 8, "szer": (1, 0, 0),
               "konce": ["plaski", "kopula"], "ton": "drut", "tony": [{"ton": "drut_jasny", "kat": [150, 210]}],
               "bez_decymacji": True})
    cz.append(_walec("obejma", -0.03, 0.03, 0.045, "drut", segm=10, kroki=2, z=0.06))
    cz.append(_cieciwa(wys / 2.0, -wys / 2.0, zk))
    paleta = {"wieszak": "B9824E", "wieszak_jasny": "D7A66E", "wieszak_ciemny": "8A5A30", "drut": "9AA3AE", "drut_jasny": "D5DBE2",
              "cieciwa": "EFE6D2"}
    return _opis("zwiad_luk_z_wieszaka", _ik("ItemHangerBow"), paleta, cz, 2600, luk=True)


# =========================================================================== ZWIADOWCA 2. Łuk Tropiciela
def luk_tropiciela():
    wys, wyg, wykl = 1.86, 0.28, 1.6
    lecz, zk = _leczysko("leczysko", wys, wyg, 0.066, 0.04, wykl=wykl, fala=0.012, ton="galaz",
                         tony=[{"ton": "galaz_ciemna", "kat": [330, 30]}, {"ton": "galaz_jasna", "kat": [150, 210]}])
    cz = [lecz]
    pol = wys / 2.0

    def na_luku(y):
        return -wyg * (abs(y) / pol) ** wykl
    # pnącze: cienka rurka nawinięta spiralą na gałąź (7 zwojów)
    pkt, n, zwoje = [], 112, 7.0
    for i in range(n + 1):
        y = pol - 0.04 - (wys - 0.08) * i / float(n)
        u = abs(y) / pol
        R = 0.066 + (0.04 - 0.066) * u + 0.012
        f = 2.0 * math.pi * zwoje * i / float(n)
        pkt.append([_r(R * math.cos(f)), _r(y), _r(na_luku(y) + R * math.sin(f))])
    cz.append({"typ": "loft", "nazwa": "pnacze", "punkty": pkt, "a": 0.024, "b": 0.024, "n": 2.0, "segm": 6, "szer": (1, 0, 0),
               "konce": ["kopula", "kopula"], "ton": "pnacze", "tony": [{"ton": "pnacze_jasne", "kat": [150, 210]}],
               "bez_decymacji": True})
    for i, (y, strona, obr) in enumerate(((0.66, -1, 30), (0.40, -1, -20), (0.16, 1, 15), (-0.30, -1, 15), (-0.56, -1, -35),
                                          (-0.80, -1, 40))):
        z = na_luku(y)
        cz.append(_obrot("listek %d" % i, [(0, -0.11), (0.05, -0.04), (0.055, 0.02), (0.03, 0.08), (0, 0.12)], "lisc",
                         srodek=(strona * 0.085, y + 0.03, z + 0.04), skala=(1.0, 1.0, 0.3), rot=(obr, 0, strona * -55), segm=10,
                         tony=[{"ton": "lisc_jasny", "ny": [0.2, 1.0]}], bez=True))
    # piórka zwisające z górnego końca (po stronie −X i do przodu — z dala od głowy)
    zg = na_luku(pol)
    for i, (dx, dl, ton) in enumerate(((-0.07, 0.30, "pioro"), (-0.02, 0.24, "pioro_jasne"))):
        cz.append({"typ": "loft", "nazwa": "pioro %d" % i,
                   "punkty": [[_r(dx * 0.4), _r(pol - 0.06), _r(zg + 0.05)], [_r(dx), _r(pol - 0.06 - dl * 0.5), _r(zg + 0.10)],
                              [_r(dx * 1.3), _r(pol - 0.06 - dl), _r(zg + 0.11)]],
                   "a": [0.012, 0.05, 0.02], "b": [0.01, 0.014, 0.008], "n": 2.0, "segm": 8, "szer": (1, 0, 0),
                   "konce": ["kopula", "szpic"], "ton": ton, "bez_decymacji": True})
    cz.append(_cieciwa(pol - 0.03, -pol + 0.03, zk))
    paleta = {"galaz": "7A5630", "galaz_ciemna": "523820", "galaz_jasna": "96703F", "pnacze": "5E9A34", "pnacze_jasne": "8CC656",
              "lisc": "7CC244", "lisc_jasny": "A9E06A", "pioro": "4FA3E8", "pioro_jasne": "DDF0FF", "cieciwa": "EFE6D2"}
    return _opis("zwiad_luk_tropiciela", _ik("ItemTrackerBow"), paleta, cz, 3600, luk=True)


# =========================================================================== ZWIADOWCA 3. Nóż do Masła
def noz_do_masla():
    cz = []
    cz.append(_obrot("rekojesc", [(0, -0.46), (0.10, -0.45), (0.125, -0.36), (0.115, -0.10), (0.10, 0.12), (0.105, 0.26), (0, 0.27)],
                     "kora", tony=[{"ton": "kora_ciemna", "ny": [-1.0, -0.5]}]))
    for i, (y0, y1) in enumerate(((-0.30, -0.24), (-0.14, -0.08), (0.02, 0.08))):            # sznurek na krzyż
        cz.append(_walec("sznurek %d" % i, y0, y1, 0.128, "sznurek", segm=12, kroki=2, bez=True))
    cz.append(_obrot("pierscien", [(0, 0.24), (0.13, 0.245), (0.155, 0.29), (0.13, 0.335), (0, 0.34)], "mosiadz",
                     tony=[{"ton": "mosiadz_jasny", "ny": [0.3, 1.0]}], bez=True))
    # klinga: grzbiet prosty, brzusiec lekko wypukły, koniec zaokrąglony
    pkt, aa = [], []
    for i in range(17):
        t = i / 16.0
        y = 0.33 + 1.10 * t
        szer = 0.12 + 0.045 * min(t / 0.25, 1.0)                        # rozszerza się tuż nad pierścieniem
        if t > 0.80:
            szer *= math.sqrt(max(0.0, 1.0 - ((t - 0.80) / 0.20) ** 2)) * 0.8 + 0.2
        pkt.append([_r(-0.02 * math.sin(math.pi * t)), _r(y), 0.0])
        aa.append(_r(szer))
    cz.append(_plaska("klinga", pkt, aa, 0.034, "stal", n=2.6, konce=("plaski", "kopula"),
                      tony=[{"ton": "stal_jasna", "x": [-0.03, 0.06]}, {"ton": "stal_ciemna", "x": [-0.4, -0.10]}], bez=True))
    paleta = dict(DREWNO, sznurek="D9BE86", mosiadz="D0A040", mosiadz_jasny="F0CE74", **STAL)
    return _opis("zwiad_noz_do_masla", _ik("ItemButterKnife"), paleta, cz, 2400)


# =========================================================================== ZWIADOWCA 4. Sztylet z Szyszki
def sztylet_z_szyszki():
    cz = []
    # owijka z liści na rękojeści (pasy jasne i ciemne), kamienny jelec
    cz.append(_walec("owijka", -0.24, 0.22, 0.112, "lisc", tony=_pasy("lisc_ciemny", 5, 0.62) + [{"ton": "lisc_jasny", "kat": [160, 200]}],
                     segm=14, kroki=5, bez=True))
    cz.append(_obrot("jelec", [(0, 0.19), (0.17, 0.195), (0.215, 0.235), (0.17, 0.275), (0, 0.28)], "kamien",
                     tony=[{"ton": "kamien_jasny", "ny": [0.3, 1.0]}], bez=True))
    # klinga: krótka, liściasta, ze szpicem
    pkt, aa = [], []
    for i in range(11):
        t = i / 10.0
        pkt.append([0.0, _r(0.27 + 0.92 * t), 0.0])
        aa.append(_r(0.135 if t < 0.45 else 0.135 * (1.0 - ((t - 0.45) / 0.55) ** 1.25) + 0.004))
    cz.append(_plaska("klinga", pkt, aa, 0.04, "stal", n=2.2, konce=("plaski", "szpic"),
                      tony=[{"ton": "stal_jasna", "x": [-0.035, 0.035]}], bez=True))
    # szyszka (głowica pod pięścią): jajo ze schodkami łusek, rzędy na przemian jasne i ciemne
    prof = [(0, 0.0)]
    rzedy = 6
    for k in range(rzedy):
        t0, t1 = k / float(rzedy), (k + 1) / float(rzedy)
        r_g = 0.07 + 0.16 * math.sin(math.pi * (0.28 + 0.68 * t0))
        r_d = 0.07 + 0.16 * math.sin(math.pi * (0.28 + 0.68 * t1))
        prof.append((r_g + 0.035, -(0.02 + 0.60 * t0)))                # wystająca krawędź łuski
        prof.append((r_d * 0.86, -(0.02 + 0.60 * t1) + 0.012))
    prof.append((0, -0.66))
    prof = [(a, b) for a, b in reversed(prof)]                         # od osi u dołu do osi u góry
    tony = [{"ton": "szyszka_jasna", "seg": [s, s]} for s in range(1, 2 * rzedy + 1, 2)]
    cz.append(_obrot("szyszka", prof, "szyszka", srodek=(0.0, -0.22, 0.0), segm=18, tony=tony, bez=True))
    paleta = dict(STAL, lisc="5E9A38", lisc_jasny="8CC656", lisc_ciemny="3E6E24", kamien="9A9488", kamien_jasny="C2BCB0",
                  szyszka="7A4A28", szyszka_jasna="A9703E")
    return _opis("zwiad_sztylet_z_szyszki", _ik("ItemPineconeDagger"), paleta, cz, 3000)


# =========================================================================== WOJOWNIK: wspólna rękojeść
def _rekojesc(y0, y1, r, ton="rekojesc", pas="rekojesc_ciemna", zwoje=7):
    return _walec("rekojesc", y0, y1, r, ton, tony=_pasy(pas, zwoje, 0.7) + [{"ton": ton + "_jasna", "kat": [160, 200]}],
                  segm=14, kroki=6, bez=True)


# =========================================================================== WOJOWNIK 1. Miecz ze Sztachety
def miecz_ze_sztachety():
    cz = []
    cz.append(_plaska("glowica", [[0, -0.52, 0], [0, -0.45, 0], [0, -0.38, 0]], 0.13, 0.085, "deska", n=4.5, konce=("plaski", "plaski"),
                      tony=[{"ton": "deska_ciemna", "ny": [-1.0, -0.5]}], bez=True))
    cz.append(_rekojesc(-0.40, 0.26, 0.092, "sznur", "sznur_ciemny", 8))
    cz.append(_plaska("jelec", [[-0.30, 0.33, 0], [0, 0.33, 0], [0.30, 0.33, 0]], 0.07, 0.07, "deska", n=4.5, konce=("plaski", "plaski"),
                      szer=(0, 1, 0), tony=[{"ton": "deska_ciemna", "ny": [-1.0, -0.5]}, {"ton": "deska_jasna", "ny": [0.5, 1.0]}], bez=True))
    # sztacheta: prosta deska ze szpicem jak na płocie
    pkt = [[-0.02, y, 0] for y in (0.38, 0.8, 1.2, 1.56, 1.68, 1.80, 1.93)]
    aa = [0.145, 0.145, 0.145, 0.145, 0.115, 0.07, 0.015]
    cz.append(_plaska("sztacheta", pkt, aa, 0.05, "deska", n=4.5, konce=("plaski", "szpic"),
                      tony=[{"ton": "deska_jasna", "x": [-0.07, 0.0]}, {"ton": "deska_ciemna", "x": [0.08, 0.4]}], bez=True))
    for strona in (1.0, -1.0):                                           # łaty i gwóźdź po obu stronach
        z = strona * 0.054
        cz.append(_lata("lata 1%s" % ("p" if strona > 0 else "t"), -0.05 * strona - 0.02, 0.72, z, 0.14, 0.13, "lata"))
        cz.append(_lata("lata 2%s" % ("p" if strona > 0 else "t"), 0.06 * strona - 0.02, 1.12, z, 0.11, 0.11, "lata"))
        cz.append(_lata("lata 3%s" % ("p" if strona > 0 else "t"), -0.03 * strona - 0.02, 1.45, z, 0.10, 0.10, "lata_jasna"))
        cz.append(_kula("gwozdz %s" % ("p" if strona > 0 else "t"), (0.05 * strona - 0.02, 0.92, z + strona * 0.008), 0.035, "gwozdz",
                        skala=(1, 1, 0.5), segm=10))
    paleta = {"deska": "E6DCC4", "deska_jasna": "F6F0DE", "deska_ciemna": "BDAF90", "lata": "9A6A3C", "lata_jasna": "B98850",
              "gwozdz": "4A4650", "sznur": "C9A46A", "sznur_ciemny": "8E6E3E", "sznur_jasna": "E2C58F"}
    return _opis("kot_rycerz_podworkowy_miecz", _zik(1), paleta, cz, 2800)


# =========================================================================== WOJOWNIK 2. Tasak Rzeźnika Bolka
def tasak():
    cz = []
    cz.append(_obrot("rekojesc", [(0, -0.47), (0.10, -0.46), (0.12, -0.38), (0.105, -0.10), (0.10, 0.20), (0.115, 0.33), (0, 0.34)],
                     "drewno", skala=(1.0, 1.0, 0.8), tony=[{"ton": "drewno_ciemne", "ny": [-1.0, -0.5]}]))
    for strona in (1.0, -1.0):
        for i, y in enumerate((-0.22, 0.10)):
            cz.append(_kula("nit %d%s" % (i, "p" if strona > 0 else "t"), (0.0, y, strona * 0.088), 0.034, "nit", skala=(1, 1, 0.5), segm=10))
    # klinga: prostokątna płyta-klin po stronie −X (ostrze od ciała); grzbiet nad rękojeścią gruby, ostrze cienkie
    x0, x1, y0, y1 = -0.60, 0.06, 0.47, 1.25
    ys, ah = (y0 + y1) / 2.0, (y1 - y0) / 2.0
    pkt = [[x, ys, 0] for x in (x1, x1 - 0.10, -0.25, x0 + 0.10, x0)]
    cz.append({"typ": "loft", "nazwa": "klinga", "punkty": [[_r(v) for v in q] for q in pkt], "a": ah,
               "b": [0.042, 0.04, 0.032, 0.02, 0.008], "n": 7.0, "segm": 16, "szer": (0, 1, 0), "konce": ["plaski", "plaski"],
               "ton": "stal", "tony": [{"ton": "stal_jasna", "x": [x0 - 0.1, x0 + 0.13]}, {"ton": "stal_ciemna", "x": [x1 - 0.07, x1 + 0.1]}],
               "bez_decymacji": True})
    cz.append(_plaska("trzpien", [[-0.02, 0.30, 0], [-0.03, 0.37, 0], [-0.04, 0.44, 0]], 0.09, 0.04, "stal_ciemna", n=4.0,
                      konce=("plaski", "plaski"), bez=True))
    for strona in (1.0, -1.0):                                           # otwór do wieszania (ciemny krążek)
        cz.append(_kula("otwor %s" % ("p" if strona > 0 else "t"), (x0 + 0.16, y1 - 0.15, strona * 0.02), 0.058, "otwor",
                        skala=(1, 1, 0.3), segm=10))
    paleta = {"drewno": "8C5A32", "drewno_ciemne": "5E3A1E", "nit": "D8C89A", "stal": "8C97A8", "stal_jasna": "C4CCD8",
              "stal_ciemna": "5E6878", "otwor": "2E2A34"}
    return _opis("kot_rycerz_targowy_miecz", _zik(2), paleta, cz, 2400)


# =========================================================================== WOJOWNIK 3. Pogrzebacz z Kominka
def pogrzebacz():
    cz = []
    cz.append(_kula("glowica", (0.0, -0.50, 0.0), 0.10, "zelazo", skala=(1.0, 0.8, 1.0), tony=[{"ton": "zelazo_jasne", "ny": [0.4, 1.0]}],
                    segm=8))
    cz.append(_rekojesc(-0.42, 0.24, 0.085, "plotno", "plotno_ciemne", 8))
    for i, znak in enumerate((1.0, -1.0)):                               # jelec w V: dwa ramiona w dół i na boki
        cz.append({"typ": "loft", "nazwa": "jelec %d" % i, "punkty": [[0.0, 0.34, 0.0], [_r(znak * 0.16), 0.27, 0.0], [_r(znak * 0.31), 0.13, 0.0]],
                   "a": [0.055, 0.05, 0.035], "b": [0.05, 0.045, 0.03], "n": 2.6, "segm": 10, "szer": (0, 0, 1),
                   "konce": ["kopula", "kopula"], "ton": "zelazo", "tony": [{"ton": "zelazo_jasne", "ny": [0.4, 1.0]}],
                   "bez_decymacji": True})
    # pręt i hak: w górę, w bok i krótko w dół ze szpicem
    pret = [[0.0, 0.26, 0.0], [0.0, 0.9, 0.0], [0.0, 1.5, 0.0], [0.0, 1.86, 0.0], [-0.03, 2.00, 0.0], [-0.12, 2.07, 0.0], [-0.24, 2.04, 0.0],
            [-0.29, 1.93, 0.0], [-0.27, 1.80, 0.0]]
    rr = [0.058, 0.055, 0.052, 0.05, 0.05, 0.048, 0.044, 0.036, 0.012]
    cz.append({"typ": "loft", "nazwa": "pret", "punkty": pret, "a": rr, "b": rr, "n": 2.4, "segm": 10, "szer": (0, 0, 1),
               "konce": ["plaski", "szpic"], "ton": "zelazo", "tony": [{"ton": "zelazo_jasne", "kat": [60, 120]}],
               "bez_decymacji": True})
    paleta = {"zelazo": "3E3A46", "zelazo_jasne": "6A6676", "plotno": "CFC4AE", "plotno_ciemne": "8E846E", "plotno_jasna": "EAE2D0"}
    return _opis("kot_rycerz_kuchenny_miecz", _zik(3), paleta, cz, 2200)


# =========================================================================== WOJOWNIK 4. Zardzewiały Kordelas
def kordelas():
    cz = []
    cz.append(_rekojesc(-0.42, 0.26, 0.09, "skora", "skora_ciemna", 7))
    cz.append(_obrot("glowica", [(0, -0.50), (0.09, -0.49), (0.115, -0.45), (0.09, -0.41), (0, -0.40)], "mosiadz",
                     tony=[{"ton": "mosiadz_jasny", "ny": [0.3, 1.0]}], bez=True))
    cz.append(_plaska("jelec", [[-0.20, 0.31, 0], [0, 0.31, 0], [0.24, 0.31, 0]], 0.05, 0.07, "mosiadz", n=3.0, konce=("kopula", "kopula"),
                      szer=(0, 1, 0), tony=[{"ton": "mosiadz_jasny", "ny": [0.4, 1.0]}], bez=True))
    # kabłąk: mosiężny łuk od jelca do głowicy po stronie ostrza (+X)
    kab = []
    for i in range(9):
        a = math.radians(90 + 180 * i / 8.0)
        kab.append([_r(0.13 - 0.13 * math.cos(a)), _r(-0.08 + 0.37 * math.sin(a)), 0.0])
    cz.append({"typ": "loft", "nazwa": "kablak", "punkty": kab, "a": 0.03, "b": 0.045, "n": 2.6, "segm": 8, "szer": (0, 0, 1),
               "konce": ["kopula", "kopula"], "ton": "mosiadz", "tony": [{"ton": "mosiadz_jasny", "kat": [60, 120]}],
               "bez_decymacji": True})
    # krzywa klinga: wygina się ku −X (od ciała), rozszerza przed sztychem, ścięty sztych
    pkt, aa = [], []
    n = 14
    for i in range(n + 1):
        t = i / float(n)
        pkt.append([_r(-0.30 * t ** 2.0 - 0.07 * t), _r(0.34 + 1.42 * t), 0.0])
        aa.append(_r(0.10 + 0.05 * math.sin(math.pi * min(t * 0.85 + 0.1, 1.0)) - 0.15 * max(0.0, t - 0.80) / 0.20))
    cz.append(_plaska("klinga", pkt, aa, 0.036, "stal", n=2.6, konce=("plaski", "szpic"),
                      tony=[{"ton": "stal_ciemna", "kat": [150, 210]}, {"ton": "stal_jasna", "kat": [330, 30]}], bez=True))
    for strona in (1.0, -1.0):                                           # plamy rdzy na obu licach
        z = strona * 0.036
        for i, (t, dx, w, h) in enumerate(((0.22, -0.02, 0.09, 0.08), (0.45, 0.03, 0.07, 0.10), (0.63, -0.03, 0.10, 0.07), (0.80, 0.02, 0.06, 0.07))):
            cz.append(_lata("rdza %d%s" % (i, "p" if strona > 0 else "t"), -0.30 * t ** 2.0 - 0.07 * t + dx, 0.34 + 1.42 * t, z, w, h,
                            "rdza" if i % 2 == 0 else "rdza_jasna", gr=0.008))
    paleta = {"stal": "7C8698", "stal_jasna": "AEB8C8", "stal_ciemna": "566070", "rdza": "B8622C", "rdza_jasna": "D98A44",
              "mosiadz": "C89A3A", "mosiadz_jasny": "ECC868", "skora": "7A4A2C", "skora_ciemna": "52301C", "skora_jasna": "96603C"}
    return _opis("kot_rycerz_mleczarz_miecz", _zik(4), paleta, cz, 3000)


# =========================================================================== WOJOWNIK 5. Miecz Giermka
def miecz_giermka():
    cz = []
    cz.append(_kula("glowica", (0.0, -0.53, 0.0), 0.135, "glowica", skala=(1.0, 0.85, 0.7), segm=6,
                    tony=[{"ton": "glowica_jasna", "ny": [0.3, 1.0]}, {"ton": "glowica_ciemna", "ny": [-1.0, -0.4]}]))
    cz.append(_rekojesc(-0.42, 0.26, 0.088, "skora", "skora_ciemna", 7))
    cz.append(_plaska("jelec", [[-0.29, 0.32, 0], [0, 0.32, 0], [0.29, 0.32, 0]], 0.06, 0.08, "zloto", n=3.6, konce=("plaski", "plaski"),
                      szer=(0, 1, 0), tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}], bez=True))
    for znak in (1.0, -1.0):                                             # opuszczone końce jelca
        cz.append(_plaska("koniec jelca %s" % ("p" if znak > 0 else "l"), [[znak * 0.265, 0.34, 0], [znak * 0.265, 0.27, 0], [znak * 0.265, 0.20, 0]],
                          0.05, 0.075, "zloto", n=3.6, konce=("plaski", "plaski"), tony=[{"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}], bez=True))
    pkt = [[0, y, 0] for y in (0.36, 0.8, 1.2, 1.58, 1.72, 1.86, 2.00)]
    aa = [0.135, 0.13, 0.128, 0.125, 0.10, 0.06, 0.012]
    cz.append(_plaska("klinga", pkt, aa, 0.05, "stal", n=2.4, konce=("plaski", "szpic"),
                      tony=[{"ton": "stal_ciemna", "x": [-0.035, 0.035], "y": [0.36, 1.50]}, {"ton": "stal_jasna", "x": [0.09, 0.3]}], bez=True))
    paleta = {"stal": "9AA4B4", "stal_jasna": "CBD3DE", "stal_ciemna": "6C7686", "zloto": "D8A63A", "zloto_jasne": "F4CE6A",
              "zloto_ciemne": "9E7420", "skora": "7A4A2C", "skora_ciemna": "52301C", "skora_jasna": "96603C",
              "glowica": "8A93A2", "glowica_jasna": "B8C0CC", "glowica_ciemna": "5E6674"}
    return _opis("kot_rycerz_giermek_miecz", _zik(5), paleta, cz, 2600)


# =========================================================================== katalog (dopisywany do bronie_gladkie)
BRONIE = {"zwiad_luk_z_wieszaka": luk_z_wieszaka, "zwiad_luk_tropiciela": luk_tropiciela, "zwiad_noz_do_masla": noz_do_masla,
          "zwiad_sztylet_z_szyszki": sztylet_z_szyszki, "kot_rycerz_podworkowy_miecz": miecz_ze_sztachety,
          "kot_rycerz_targowy_miecz": tasak, "kot_rycerz_kuchenny_miecz": pogrzebacz, "kot_rycerz_mleczarz_miecz": kordelas,
          "kot_rycerz_giermek_miecz": miecz_giermka}
NAZWY = {"zwiad_luk_z_wieszaka": "Łuk z Wieszaka", "zwiad_luk_tropiciela": "Łuk Tropiciela", "zwiad_noz_do_masla": "Nóż do Masła",
         "zwiad_sztylet_z_szyszki": "Sztylet z Szyszki", "kot_rycerz_podworkowy_miecz": "Miecz ze Sztachety",
         "kot_rycerz_targowy_miecz": "Tasak Rzeźnika Bolka", "kot_rycerz_kuchenny_miecz": "Pogrzebacz z Kominka",
         "kot_rycerz_mleczarz_miecz": "Zardzewiały Kordelas", "kot_rycerz_giermek_miecz": "Miecz Giermka"}
KLUCZE = {"zwiad_luk_z_wieszaka": _ik("ItemHangerBow"), "zwiad_luk_tropiciela": _ik("ItemTrackerBow"),
          "zwiad_noz_do_masla": _ik("ItemButterKnife"), "zwiad_sztylet_z_szyszki": _ik("ItemPineconeDagger"),
          "kot_rycerz_podworkowy_miecz": _zik(1), "kot_rycerz_targowy_miecz": _zik(2), "kot_rycerz_kuchenny_miecz": _zik(3),
          "kot_rycerz_mleczarz_miecz": _zik(4), "kot_rycerz_giermek_miecz": _zik(5)}
_L = {"aktor": "kot_zwiadowca", "chwyt": "luk", "klipy": ("idle_luk", "chod_luk", "atak_luk"), "atak": ("atak_luk", 18),
      "spoczynek": ("idle_luk", 0), "kamera": (0.8, 0.22, 0.75)}
_N = {"aktor": "kot_zwiadowca", "chwyt": "miecz", "klipy": ("idle", "chod", "atak_ciecie"), "atak": ("atak_ciecie", 10),
      "spoczynek": ("idle", 0), "kamera": (-0.8, 0.22, 0.75)}
_W = {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": ("idle_miecz", "chod", "atak", "ciecie", "blok", "trafienie"), "atak": ("atak", 10),
      "spoczynek": ("idle_miecz", 0), "kamera": (-0.85, 0.24, 0.62)}
AKTORZY = {"zwiad_luk_z_wieszaka": dict(_L), "zwiad_luk_tropiciela": dict(_L), "zwiad_noz_do_masla": dict(_N),
           "zwiad_sztylet_z_szyszki": dict(_N, klipy=("idle", "chod", "atak"), atak=("atak", 8)),
           "kot_rycerz_podworkowy_miecz": dict(_W), "kot_rycerz_mleczarz_miecz": dict(_W), "kot_rycerz_giermek_miecz": dict(_W),
           "kot_rycerz_targowy_miecz": dict(_W, klipy=("idle_miecz", "chod", "atak_topor", "ciecie"), atak=("atak_topor", 15)),
           "kot_rycerz_kuchenny_miecz": dict(_W, klipy=("idle_miecz", "chod", "atak_pchniecie", "ciecie"), atak=("atak_pchniecie", 11))}
POCHYLENIE = {}


def zarejestruj(bg):
    """Wpis w katalogu bronie_gladkie (wywołuje bronie_gladkie._dolacz_krainy przy imporcie)."""
    bg.BRONIE.update(BRONIE)
    bg.AKTORZY.update(AKTORZY)
    bg.NAZWY.update(NAZWY)
    bg.POCHYLENIE.update(POCHYLENIE)
    if hasattr(bg, "KLUCZE"):
        bg.KLUCZE.update(KLUCZE)


if __name__ == "__main__":
    from swiat.postacie import bronie_gladkie as _bg
    zarejestruj(_bg)
    argv = sys.argv[1:] or ["wszystko"]
    if "--tylko" not in argv:
        argv += ["--tylko", ",".join(BRONIE)]
    sys.exit(_bg.main(argv))
