# -*- coding: utf-8 -*-
"""KLATY NOWE — BAGNO: Wojownik (3) i Zwiadowca (4), klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 10.12.2026).
Status: propozycja — seria po pilocie przyjętym przez Karola; do przeglądu, bez wdrożenia do gry.

Zestawy (stare klaty: zbroje_gladkie_bagno.py, interfejs `Zestaw.rzecz("klata", …)` bez zmian; ikony: arkusze
bagno_1_wojownik.jpg i bagno_2_zwiadowca.jpg):
  bagno_muchomor     Kirys z Huby                — brązowy skórzany kirys, trzy półki huby ze słojami i kremowym rantem
                                                   na piersi, duże półki-naramienniki
  bagno_komarnik     Napierśnik z Packą na Muchy — beżowa tunika, skórzane pasy na krzyż, pas z klamrą, skórzany
                                                   naramiennik z nitem, packa na plecach
  bagno_klodoklap    Zbroja z Kory i Łusek       — płyty kory na piersi, zielone płyty łusek na brzuchu, zielony kołnierz,
                                                   kora na naramiennikach z kolcami (epicki)
  bagno_szperacz     Kurtka z Worka Jutowego     — postrzępiona kurtka z juty, łaty na szwach, drewniane kołki zapięcia,
                                                   krótkie postrzępione rękawy
  bagno_trzcinowy    Kamizelka z Pałki Wodnej    — liście na krzyż, dwie kolby pałki wodnej, trzy zwoje sznura, liście na dole
  bagno_lowca_wazek  Kurtka ze Skrzydełkami      — pikowana puchowa kurtka z zamkiem, kieszeniami, rękawami, skrzydłami ważki
  bagno_rechotek     Kamizelka z Liści Grzybieni — nachodzące liście z wcięciem, kwiat grzybieni (epicki)

Wspólne: tułów jak w pilocie (KN.T_FL), pas Pawła y 0,665–0,875, dół klaty z przodu ≥ 0,935, głowa kota zasłania wszystko
nad y 1,85 (nic nad barkami), ramię wychodzi z barku na x ≈ 0,56–0,86. Zwykły rękaw (Szperacz, Łowca) idzie na kości ramienia
jak szaty magów (zakrywa ramiona).

    python -B swiat/postacie/klaty_nowe.py buduj bagno_muchomor     # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_bagno.py zbiorcza           # plansza zbiorcza siedmiu klat Bagna
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

from swiat.postacie import klaty_nowe as KN  # noqa: E402
from swiat.postacie import klaty_nowe_las as LS  # noqa: E402
from swiat.postacie import klaty_nowe_las_wojownik as LW  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

plat, lustro_siatki, prostokat, elipsa_sy = KN.plat, KN.lustro_siatki, KN.prostokat, KN.elipsa_sy
walec_obly, sciezka, rama, ramka_klamry = KN.walec_obly, KN.sciezka, KN.rama, KN.ramka_klamry
loft, kula, stozek, lustro = KN.loft, KN.kula, KN.stozek, KN.lustro
T = KN.T_FL
K_S = KN.K_S


def _zb():
    """Zestawy Pawła (leniwie, jak w pilocie)."""
    return __import__("swiat.postacie.zbroje_gladkie_bagno", fromlist=["RM"])


# =========================================================================== wspólne pomocniki
def pas_wokol(S, y0, y1, h, grub, ton, nu_p=14, nu_t=14, sp=0.46, nv=3):
    """Pas dookoła tułowia: płat z przodu (s ±sp) i z tyłu (1 ± sp); ton(s, y, u, v, rola)."""
    cz = []
    d_, g_, l_, p_ = prostokat(-sp, sp, y0, y1, nu_p)
    cz.append(plat(S, T, d_, g_, l_, p_, h, grub, ton, nu=nu_p, nv=nv, subsurf=1, brzeg=0.1))
    d_, g_, l_, p_ = prostokat(1.0 - sp, 1.0 + sp, y0 - 0.01, y1 - 0.01, nu_t)
    cz.append(plat(S, T, d_, g_, l_, p_, h, grub, ton, nu=nu_t, nv=nv, subsurf=1, brzeg=0.1))
    return cz


def pasek_skos(S, p0, p1, w, h, grub, ton, nu=3, nv=10, brzeg=0.1):
    """Pasek po skosie od p0 do p1 (punkty (s, y)), szerokość w (w studach, w metryce (s·K_S, y))."""
    m0 = np.array([p0[0] * K_S, p0[1]])
    m1 = np.array([p1[0] * K_S, p1[1]])
    d = (m1 - m0) / np.linalg.norm(m1 - m0)
    n = np.array([d[1], -d[0]]) * w / 2.0
    dol = [((m0 - n)[0] / K_S, (m0 - n)[1]), ((m0 + n)[0] / K_S, (m0 + n)[1])]
    gora = [((m1 - n)[0] / K_S, (m1 - n)[1]), ((m1 + n)[0] / K_S, (m1 + n)[1])]
    lewa = [dol[0], gora[0]]
    prawa = [dol[1], gora[1]]
    # kolejność brzegów dla plat: dol/gora od lewej do prawej, lewa/prawa od dołu do góry
    return plat(S, T, dol, gora, lewa, prawa, h, grub, ton, nu=nu, nv=nv, subsurf=1, brzeg=brzeg)


def listek(S, p0, p1, w, h, grub, ton, bok=0.0, nu=5, nl=9, subsurf=0, szpic=0.012, nasada=0.4):
    """Liść-płat na tułowiu: od nasady p0 do szpica p1 (punkty (s, y)), połowa szerokości w, wygięty bokiem o `bok`
    (strzałka w studach); kształt soczewki. grub: liczba albo funkcja (s, y, u, v); nu kolumn w poprzek, nl wierszy
    wzdłuż. Kolumny leżą symetrycznie wokół osi (u 0,5)."""
    m0 = np.array([p0[0] * K_S, p0[1]])
    m1 = np.array([p1[0] * K_S, p1[1]])
    d = (m1 - m0) / np.linalg.norm(m1 - m0)
    n0 = np.array([d[1], -d[0]])
    ts = np.linspace(0.0, 1.0, nl)
    L, R = [], []
    for t in ts:
        c = m0 + (m1 - m0) * t + n0 * bok * math.sin(math.pi * t)
        ww = szpic + (w - szpic) * (math.sin(math.pi * min(1.0, t ** nasada)) ** 0.9)
        if t == 0.0:
            ww = w * 0.12
        if t == 1.0:
            ww = szpic
        nn = n0 * ww
        L.append(((c - nn)[0] / K_S, (c - nn)[1]))
        R.append(((c + nn)[0] / K_S, (c + nn)[1]))
    return plat(S, T, [L[0], R[0]], [L[-1], R[-1]], L, R, h, grub, ton, nu=nu, nv=nl, subsurf=subsurf, brzeg=0.06,
                bez_decymacji=True)


def kat_s(s):
    """Odległość s od środka przodu/pleców (0…1)."""
    return abs(((s + 1.0) % 2.0) - 1.0)


def polka(S, x, y, z, sx, sy, sz, tilt, azym, tony, ton="h", profil=None, segm=12, kat=(0.0, 180.0)):
    """Półka huby: wycinek bryły obrotowej (półkole) o profilu ze słojami, środek (x, y, z), skala (sx, sy, sz) po
    profilu (r, y), przechył `tilt` (przód opada) i azymut `azym` (0 = przód, 180 = tył)."""
    pr = profil or PROFIL_POLKI
    return {"typ": "obrot", "siatka": S, "profil": [list(p) for p in pr], "srodek": [round(float(v), 4) for v in (x, y, z)],
            "skala": [sx, sy, sz], "rot": [tilt, azym, 0.0], "segm": segm, "ton": ton, "tony": tony, "kropki": [],
            "kat": list(kat), "ton_ciecia": "hd", "bez_decymacji": True}


# półka huby: r (0 = oś … 1 = rant), y (grubość); odcinki: 0 spód, 1–2 rant, 3 ścięcie, potem słoje (grzbiet / rowek)
PROFIL_POLKI = [(0.0, -0.03), (0.93, -0.03), (1.0, 0.0), (1.0, 0.045), (0.95, 0.08), (0.87, 0.105), (0.83, 0.075),
                (0.73, 0.125), (0.69, 0.098), (0.57, 0.155), (0.53, 0.128), (0.4, 0.185), (0.36, 0.16), (0.2, 0.215),
                (0.0, 0.235)]
TONY_POLKI = [{"t": [0, 2], "ton": "hk"}, {"t": [3, 3], "ton": "hj"}, {"t": [4, 4], "ton": "h"},
              {"t": [5, 5], "ton": "hd"}, {"t": [6, 6], "ton": "hj"}, {"t": [7, 7], "ton": "hd"},
              {"t": [8, 8], "ton": "h"}, {"t": [9, 9], "ton": "hd"}, {"t": [10, 10], "ton": "hj"},
              {"t": [11, 11], "ton": "hd"}, {"t": [12, 12], "ton": "h"}, {"t": [13, 13], "ton": "hj"}]


def naram_plyta(SN, ton, jasny, rant, spod, slojow=(), grub=0.03, k=1.0, pts=None, a=None, b=None, extra=None):
    """Naramiennik-płyta (kość LeftUpperArm, para „y180”): spłaszczona kopuła od szyi na zewnątrz i lekko w dół
    (osie a — głębokość, b — wysokość), jaśniejszy wierzch, rant i spód; opcjonalne słoje (pierścienie tonu wzdłuż osi)."""
    pts = pts or [(0.58, 1.74, 0), (0.84, 1.80, 0), (1.08, 1.80, 0), (1.3, 1.73, 0), (1.46, 1.63, 0)]
    a = a or [0.34, 0.5, 0.52, 0.44, 0.24]
    b = [v * k for v in (b or [0.15, 0.185, 0.19, 0.16, 0.09])]
    # wewnętrzny koniec płyty o 0,02 wyżej i cieńszy: cienka powłoka tuniki na barku siedziała w nim do 0,07 studa
    pts = [(pts[0][0], pts[0][1] + 0.02, pts[0][2])] + list(pts[1:])
    b[0] -= 0.02
    tt = [{"ny": [0.5, 1.0], "ton": jasny}, {"ny": [-0.8, -0.12], "ton": rant}, {"ny": [-1.0, -0.8], "ton": spod}]
    tt[1:1] = [{"t": [t, t + grub], "ton": spod} for t in slojow] + list(extra or [])
    return loft(SN, pts, a, b, ton, n=2.6, segm=20, szer=(0, 0, 1), kopula=0.6, ile=11, tony=tt)


def naram_huba(SN):
    return naram_plyta(SN, "h", "hj", "hk", "hd", slojow=(0.22, 0.36, 0.5, 0.64, 0.78), b=[0.17, 0.185, 0.19, 0.16, 0.09])


# Schowany tułów kończy się na y = 1,6 (nie 1,78 jak u Pawła): naramiennik na kości ramienia zaczyna się nad barkiem
# (x ≥ 0,48, y ≥ 1,58) i w pełnej bryle tułowia siedziałby do 0,19 studa w spoczynku. Powyżej 1,6 tułów chowa tunika
# (cienka powłoka), a nad szyją jest głowa, więc pusta góra nie jest widoczna.
YS_SPOD = (0.96, 1.1, 1.3, 1.5, 1.6)


def spod_nizki(S, ton, jasny):
    return LW.spod(S, ton, jasny, ys=YS_SPOD)


# =========================================================================== MUCHOMOR — Kirys z Huby (Wojownik)
# Ikona (bagno_1_wojownik.jpg, pole 315,305–600,552): brązowy skórzany kirys z ciemnym wnętrzem w dekolcie i pachach,
# pasy i szwy u dołu; na piersi trzy półki huby jedna pod drugą (słoje, kremowy rant od spodu, górna największa, całe
# przesunięte na prawą stronę rysunku), na barkach dwie wielkie półki-naramienniki (słoje biegną od szyi na zewnątrz).
# Odwzorowanie: skóra jako tunika (T_FL), półki jako półkola obrotowe z profilem słojów stojące na piersi i lekko
# opadające, mniejsze dwie na plecach; naramienniki Pawła (SZ.naramiennik) z pierścieniami słojów.
def muchomor_klata():
    zb = _zb()
    S, SN = "Klata", "Naramiennik"
    g = 0.05
    ton_t = lambda s, y, u, v, r: "bd" if r != "zew" else ("bj" if (v < 0.07 or v > 0.93) else "b")
    szyja = ((0.0, 1.66), (0.06, 1.70), (0.12, 1.765), (0.175, 1.825))
    cz = [spod_nizki(S, "bd", "b")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=11, nv=7))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=11, nv=7))
    pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])       # lamówka dekoltu
    cz.append(sciezka(S, T, pts, g + 0.004, 0.026, "bd", segm=5, ile=len(pts) + 2, stala=False))
    cz += LW.lamowka_pach(S, g, "bd", 0.024, yg=1.825)
    # pas ze skóry u dołu (ikona: jaśniejsze pasy z przeszyciami) i pas pod półkami
    def ton_p(s, y, u, v, r):
        return "bd" if r != "zew" or v < 0.1 or v > 0.9 else "bj"
    cz += pas_wokol(S, 0.965, 1.075, g, 0.03, ton_p, nu_p=14, nu_t=14, sp=0.47)
    # półki huby na piersi (ikona: trzy, malejące ku dołowi, przesunięte na prawo rysunku = +X)
    zc = lambda x, y: float(T.punkt(T.s_z_x(x, y), y, 0.0)[2])
    for x, y, sx, sy, sz, tilt in ((0.06, 1.675, 0.74, 0.8, 0.48, 14.0), (0.05, 1.41, 0.65, 0.75, 0.40, 13.0),
                                   (0.04, 1.16, 0.58, 0.7, 0.34, 12.0)):
        cz.append(polka(S, x, y, zc(x, y) + g - 0.035, sx, sy, sz, tilt, 0.0, TONY_POLKI))
    # plecy: dwie mniejsze półki
    for x, y, sx, sz in ((-0.2, 1.58, 0.36, 0.22), (0.2, 1.28, 0.33, 0.2)):
        s_ = T.s_z_x(x, y, tyl=True)
        q = T.p(s_, y, g - 0.035)
        cz.append(polka(S, q[0], y, q[2], sx, 0.95, sz, 11.0, 180.0, TONY_POLKI))
    # naramienniki: duże półki huby ze słojami i kremowym rantem od spodu (Paweł: SZ.naramiennik)
    cz.append(naram_huba(SN))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4300}, SN: {"kosc": "LeftUpperArm", "budzet": 1100, "para": "y180"}}
    return zb.RM.rzecz("klata", "Kirys z Huby", "Bracket Fungus Cuirass", (315, 305, 600, 552), siatki, cz,
                       zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


KN.KLATY["bagno_muchomor"] = muchomor_klata


# =========================================================================== KOMARNIK — Napierśnik z Packą na Muchy (Wojownik)
# Ikona (bagno_1_wojownik.jpg, pole 350,585–600,830): beżowa pikowana tunika (jaśniejsze i ciemniejsze plamy, kropkowany
# cień po bokach i u dołu), okrągły dekolt z ciemnym wnętrzem i małym rozcięciem ze sznurówką z przodu, na lewym barku
# rysunku skórzany naramiennik z nitem i ciemną podszewką w pasze, skórzany pas na krzyż od lewego barku do prawego biodra
# z metalową zawieszką, szeroki skórzany pas w talii z dużą srebrną klamrą po prawej, dół z rozcięciem; packa na muchy
# (zielony uchwyt, metalowy trzonek, siatkowa łopatka) przecina pierś po skosie — na kocie leży na plecach (łopatka nad
# prawym barkiem rysunku, za głową), bo na piersi wchodziłaby w głowę.
def komarnik_klata():
    zb = _zb()
    S, SN = "Klata", "Naramiennik"
    g = 0.05
    ton_t = lambda s, y, u, v, r: "bd" if r == "wew" else ("kd" if (r != "zew" or kat_s(s) > 0.43 or v < 0.06) else "k")
    szyja = ((0.0, 1.715), (0.06, 1.745), (0.12, 1.79), (0.175, 1.825))
    cz = [spod_nizki(S, "bd", "bd")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=11, nv=7))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=11, nv=7))
    pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])       # lamówka dekoltu
    cz.append(sciezka(S, T, pts, g + 0.004, 0.022, "kd", segm=5, ile=len(pts) + 2, stala=False))
    cz += LW.lamowka_pach(S, g, "kd", 0.02, yg=1.825)
    # rozcięcie z sznurówką (ikona: krzyżyk ze sznurka pod dekoltem)
    cz.append(sciezka(S, T, [(0.0, 1.705), (0.0, 1.52)], g + 0.004, 0.012, "bd", segm=4, ile=4))
    for y in (1.665, 1.595):
        for sg in (1, -1):
            cz.append(sciezka(S, T, [(-0.05 * sg, y - 0.025), (0.05 * sg, y + 0.025)], g + 0.016, 0.013, "kj", segm=4,
                              ile=4))
    # szew pod dołem: dół tuniki dwiema połami (rozcięcie na środku)
    cz.append(sciezka(S, T, [(-0.46, 1.0), (0.0, 0.995), (0.46, 1.0)], g + 0.004, 0.012, "kd", segm=4, ile=6))
    cz.append(sciezka(S, T, [(0.0, 0.94), (0.0, 1.0)], g + 0.004, 0.014, "kd", segm=4, ile=3))
    # szeroki skórzany pas w talii z klamrą po prawej (ikona: v 0,68–0,82)
    ton_p = lambda s, y, u, v, r: "bd" if (r != "zew" or v < 0.1 or v > 0.9) else "b"
    yb0, yb1 = 1.075, 1.2
    cz += pas_wokol(S, yb0, yb1, g + 0.004, 0.035, ton_p, nu_p=14, nu_t=14, sp=0.47)
    yk = (yb0 + yb1) / 2
    sk = T.s_z_x(0.27, yk)
    cz += ramka_klamry(S, T, sk, yk, g + 0.05, 0.215, 0.165, 0.026, "m", "m")
    d_, g_, l_, p_ = prostokat(sk + 0.1, sk + 0.2, yb0 + 0.015, yb1 - 0.015, 3)               # koniec pasa z dziurką
    cz.append(plat(S, T, d_, g_, l_, p_, g + 0.045, 0.026, lambda s, y, u, v, r: "bd" if r != "zew" else "bj", nu=3,
                   nv=3, subsurf=1, brzeg=0.12))
    # pas na krzyż: od lewego barku rysunku (−X) do prawego biodra (+X), z metalową zawieszką
    cz.append(pasek_skos(S, (-0.30, 1.80), (0.43, 1.2), 0.115, g + 0.012, 0.034,
                         lambda s, y, u, v, r: "bd" if (r != "zew" or u < 0.14 or u > 0.86) else "b", nu=3, nv=9))
    # plecy: drugi pas na krzyż (od prawego barku rysunku w dół w lewo)
    cz.append(pasek_skos(S, (0.72, 1.78), (1.27, 1.2), 0.115, g + 0.012, 0.034,
                         lambda s, y, u, v, r: "bd" if (r != "zew" or u < 0.14 or u > 0.86) else "b", nu=3, nv=9))
    # naramiennik skórzany z nitem (ikona: nit na wierzchu, ciemna podszewka)
    cz.append(naram_plyta(SN, "b", "bj", "bd", "bd", b=[0.17, 0.215, 0.22, 0.185, 0.1]))
    cz.append(kula(SN, (0.84, 1.99, 0.0), 0.06, "m", skala=(1.0, 0.45, 1.0), segm=8, n=5, bez_decymacji=True))
    # packa na piersi, po przekątnej na pasie (ikona: trzonek z zielonym chwytem u lewego dołu na pasie, głowa-siatka przy
    # prawym barku rysunku = +X): ramka z ciemną siatką i metalowymi oczkami tuż nad tuniką (0,07–0,12), cała poniżej
    # y = 1,85 (od y = 1,93 w górę siedzi hełm Pawła) i na x ≤ 0,5 (ramię wisi od x = 0,56 i w ataku sięga przed pierś)
    gp = g + 0.07
    bt = math.atan2(0.43, 0.5)                                                  # kąt osi packi nad poziomem (ok. 41°)
    sc, yc = T.s_z_x(0.14, 1.50), 1.50
    Pc, Xs, Ys, Nc = KN._uklad(T, sc, yc)
    Yh = Xs * math.cos(bt) + Ys * math.sin(bt)                                  # wzdłuż trzonka, ku głowie
    Xh = -Xs * math.sin(bt) + Ys * math.cos(bt)
    c0 = Pc + Nc * gp                                                           # tył ramki; grubość rośnie wzdłuż N
    hw, hl = 0.42, 0.54                                                         # szerokość i długość głowy
    cz.append(rama(S, c0, Xh, Yh, Nc, hw, hl, 0.055, 0.05, "m", "m", subsurf=1))
    cm = c0 + Nc * 0.012
    cz.append(LS.plytka(S, cm, Xh, Yh, Nc, hw - 0.09, hl - 0.09, 0.012, "nd", "nd"))
    top = cm + Nc * 0.012                                                       # oczka siatki leżą na płytce
    for dx in (-0.085, 0.0, 0.085):
        cz.append(loft(S, [tuple(np.round(top + Xh * dx - Yh * (hl / 2 - 0.06), 4)),
                           tuple(np.round(top + Xh * dx + Yh * (hl / 2 - 0.06), 4))],
                       0.012, 0.012, "m", segm=4, kopula=0.5, bez_decymacji=True))
    for dy in (-0.18, -0.09, 0.0, 0.09, 0.18):
        cz.append(loft(S, [tuple(np.round(top + Yh * dy - Xh * (hw / 2 - 0.06), 4)),
                           tuple(np.round(top + Yh * dy + Xh * (hw / 2 - 0.06), 4))],
                       0.012, 0.012, "m", segm=4, kopula=0.5, bez_decymacji=True))
    # trzonek: od dolnego brzegu ramki po osi w lewo w dół do pasa; zielony chwyt na dolnej połowie
    b0 = c0 + Nc * 0.025 - Yh * (hl / 2)
    dl = 0.34
    pr = [b0]
    for t in (0.5, 1.0):                                                        # dalsze punkty trzonka na powierzchni tuniki
        q = b0 - Yh * dl * t
        x_, y_ = float(q[0]), float(q[1])
        pr.append(np.array(T.p(T.s_z_x(x_, y_), y_, g + 0.075)))
    cz.append(loft(S, [tuple(np.round(q, 4)) for q in pr[::-1]], 0.022, 0.022, "m", segm=6, kopula=0.6, ile=6,
                   bez_decymacji=True))
    cz.append(loft(S, [tuple(np.round(q, 4)) for q in (pr[2], (pr[2] + pr[1]) / 2, pr[1])], 0.034, 0.034, "z", segm=6,
                   kopula=0.9, ile=6, bez_decymacji=True,
                   tony=[{"t": [0.0, 0.07], "ton": "zd"}, {"t": [0.93, 1.0], "ton": "zd"}]))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4300}, SN: {"kosc": "LeftUpperArm", "budzet": 800, "para": "y180"}}
    return zb.KO.rzecz("klata", "Napierśnik z Packą na Muchy", "Flyswatter Breastplate", (350, 585, 600, 830),
                       siatki, cz, zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA,
                       przechodzi=SZ.RAMIE_PRZECHODZI)


KN.KLATY["bagno_komarnik"] = komarnik_klata


# =========================================================================== KŁODOKŁAP — Zbroja z Kory i Łusek (Wojownik, epicki)
# Ikona (bagno_1_wojownik.jpg, pole 325,850–600,1105): ciemna kora na barkach i piersi — dwie wielkie płyty z pionowymi
# żłobieniami zbiegają się w V ku środkowi (apex w połowie piersi); zielony kołnierz z łuskami wokół ciemnego dekoltu;
# pod korą trzy chevronowe płyty zielonych łusek (ostatnia, środkowa, zbiega się w szpic w dół); boki w zielonych łuskach;
# u dołu ciemny pas z kory; naramienniki z kory z kolcami i zielonym wstawką-liściem. Odwzorowanie: ciemna tunika, na
# niej płyty kory (płat z żłobieniami jako grzbiety), trzy chevrony łusek (komórki tonu w cegiełkę), zwój kołnierza.
def _kl_ton_kory(nu):
    def f(s, y, u, v, r):
        if r != "zew":
            return "bd"
        if v < 0.04 or v > 0.96 or u < 0.03 or u > 0.97:
            return "bd"
        i = LS.idx(u, nu, 0.1)
        return "bj" if i % 2 == 0 else "b"
    return f


def _kl_grub_kory(nu, wys=0.035, baza=0.045):
    def f(s, y, u, v, r=None):
        u = np.asarray(u, float)
        v = np.asarray(v, float)
        fal = 0.5 + 0.5 * np.cos(np.pi * u * (nu - 3))
        return baza + wys * fal * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.5
    return f


def _kl_ton_lusek(nu, nv):
    def f(s, y, u, v, r):
        if r == "wew" or r == "rant":
            return "zd"
        i, j = LS.idx(u, nu, 0.1), LS.idx(v, nv, 0.1)
        return "zj" if (i + j) % 2 == 0 else "z"
    return f


def klodoklap_klata():
    zb = _zb()
    S, SN = "Klata", "Naramiennik"
    g = 0.05
    ton_t = lambda s, y, u, v, r: "c" if r == "wew" else ("zd" if (r == "zew" and kat_s(s) > 0.41 and y < 1.3) else "bd")
    szyja = ((0.0, 1.70), (0.07, 1.74), (0.13, 1.795), (0.18, 1.825))
    cz = [spod_nizki(S, "c", "c")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=9, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=9, nv=5))
    # kołnierz: zielony zwój z łuskami wokół dekoltu (przód) i górnej krawędzi pleców
    pts = [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])
    kol_t = [{"ny": [0.55, 1.0], "ton": "zj"}] + [{"t": [a, a + 0.045], "ton": "zd"} for a in np.arange(0.08, 0.96, 0.1)]
    cz.append(sciezka(S, T, pts, g + 0.03, 0.052, "z", segm=7, ile=len(pts) + 8, stala=False, tony=kol_t))
    cz.append(sciezka(S, T, [(0.71, 1.765), (0.82, 1.735), (1.0, 1.72), (1.18, 1.735), (1.29, 1.765)], g + 0.03, 0.052,
                      "z", segm=7, ile=12, stala=False, tony=kol_t))
    # pas z kory u dołu
    ton_p = lambda s, y, u, v, r: "c" if r != "zew" else ("bj" if 0.3 < v < 0.5 else "b")
    cz += pas_wokol(S, 0.965, 1.07, g + 0.004, 0.04, ton_p, nu_p=9, nu_t=9, sp=0.47)
    # płyty kory na piersi: prawa (+X) i lustro; zbiegają się w V ku środkowi, żłobienia pionowe
    NU = 9
    gk = _kl_grub_kory(NU)
    ap = 1.28                                                    # dół płyt przy środku
    dol = [(0.012, ap), (0.2, ap + 0.07), (0.35, 1.45)]
    gora = [(0.07, 1.765), (0.22, 1.815), (0.31, 1.78)]
    lew = [(0.012, ap), (0.012, 1.7), (0.07, 1.765)]
    pra = [(0.35, 1.45), (0.35, 1.6), (0.31, 1.78)]
    lp = plat(S, T, dol, gora, lew, pra, g - 0.005, gk, _kl_ton_kory(NU), nu=NU, nv=5, subsurf=0, brzeg=0.1, bez_decymacji=True)
    cz += [lp, lustro_siatki(lp)]
    for zn in (1, -1):                                           # pęknięcia kory
        for sa, ya, sb, yb in ((0.12, 1.62, 0.2, 1.5), (0.22, 1.44, 0.27, 1.55)):
            cz.append(sciezka(S, T, [(zn * sa, ya), (zn * (sa + sb) / 2 + zn * 0.006, (ya + yb) / 2), (zn * sb, yb)],
                              g + 0.062, 0.011, "c", segm=4, ile=4))
    # trzy chevrony zielonych łusek (łuski w cegiełkę; wyżej nachodzą na niższe)
    def chevron(y_top, y_bot, wys_boku, hh, grub, nu=13, nv=2, szer=0.47):
        gora = [(-szer, y_top + wys_boku), (-szer / 2, y_top + wys_boku * 0.45), (0.0, y_top),
                (szer / 2, y_top + wys_boku * 0.45), (szer, y_top + wys_boku)]
        dol = [(-szer, y_bot + wys_boku), (-szer / 2, y_bot + wys_boku * 0.45), (0.0, y_bot),
               (szer / 2, y_bot + wys_boku * 0.45), (szer, y_bot + wys_boku)]
        return plat(S, T, dol, gora, [dol[0], gora[0]], [dol[-1], gora[-1]], hh, grub, _kl_ton_lusek(nu, nv + 1), nu=nu,
                    nv=nv + 1, subsurf=0, brzeg=0.1, bez_decymacji=True)
    cz.append(chevron(1.27, 1.09, 0.2, g + 0.05, 0.07))
    cz.append(chevron(1.12, 0.995, 0.17, g + 0.025, 0.07))
    cz.append(chevron(1.02, 0.935, 0.15, g + 0.0, 0.07))
    # plecy: dwie płyty kory (szew w środku) nad zielonym chevronem
    dol = [(1.012, 1.26), (1.2, 1.3), (1.35, 1.36)]
    gora = [(1.07, 1.74), (1.22, 1.79), (1.31, 1.76)]
    lew = [(1.012, 1.26), (1.012, 1.68), (1.07, 1.74)]
    pra = [(1.35, 1.36), (1.35, 1.58), (1.31, 1.76)]
    lp = plat(S, T, dol, gora, lew, pra, g - 0.005, gk, _kl_ton_kory(NU), nu=NU, nv=5, subsurf=0, brzeg=0.1, bez_decymacji=True)
    cz += [lp, lustro_siatki(lp)]
    d_ = [(0.6, 1.0), (0.8, 0.975), (1.0, 0.95), (1.2, 0.975), (1.4, 1.0)]
    g_ = [(0.55, 1.27), (0.8, 1.22), (1.0, 1.2), (1.2, 1.22), (1.45, 1.27)]
    cz.append(plat(S, T, d_, g_, [d_[0], g_[0]], [d_[-1], g_[-1]], g + 0.01, 0.05, _kl_ton_lusek(13, 4), nu=13, nv=4,
                   subsurf=0, brzeg=0.1, bez_decymacji=True))
    # naramienniki z kory: płyta z żłobieniami, kolce z kory i zielony liść-wstawka
    cz.append(naram_plyta(SN, "b", "bj", "bd", "c", slojow=(0.26, 0.5, 0.74), b=[0.17, 0.215, 0.22, 0.185, 0.1],
                          pts=[(0.58, 1.74, 0), (0.84, 1.80, 0), (1.08, 1.80, 0), (1.3, 1.73, 0), (1.46, 1.63, 0)]))
    # kolce na zewnętrznej połowie naramiennika (x > 1,2): nad y = 1,93 i do x = 1,19 siedzi hełm Pawła (kolec w nim: 0,16)
    for x, y, z in ((1.25, 1.86, 0.2), (1.35, 1.80, -0.03), (1.26, 1.85, -0.26)):
        cz.append(stozek(SN, (x, y, z), (x + 0.12, y + 0.3, z), 0.09, "b", segm=6, tony=[{"t": [0.55, 1.0], "ton": "bj"}]))
    for x, z, r in ((0.98, 0.04, 0.11), (1.22, -0.02, 0.08)):
        cz.append(kula(SN, (x, 1.985 - (x - 1.0) * 0.1, z), r, "z", skala=(1.0, 0.3, 0.65), segm=8, n=5,
                       tony=[{"ny": [0.5, 1.0], "ton": "zj"}], bez_decymacji=True))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4300}, SN: {"kosc": "LeftUpperArm", "budzet": 1000, "para": "y180"}}
    return zb.KL.rzecz("klata", "Zbroja z Kory i Łusek", "Bark and Scale Armor", (325, 850, 600, 1105), siatki, cz,
                       zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


KN.KLATY["bagno_klodoklap"] = klodoklap_klata


# =========================================================================== wspólne dla Zwiadowców: trójkątne strzępy, zwoje, tabliczki
def trojkat(S, pkt_sy, h, grub, ton, ton2=None):
    """Płaski trójkątny strzęp (zamknięta bryła, 8 ścian) na powierzchni tułowia: trzy punkty (s, y), odsunięcie h,
    grubość grub (strzępy juty, spiczaste końce liści)."""
    wew = [T.punkt(float(s), float(y), h) for s, y in pkt_sy]
    zew = [T.punkt(float(s), float(y), h + grub) for s, y in pkt_sy]
    V = np.round(np.array(zew + wew), 4).tolist()
    F = [[0, 1, 2], [5, 4, 3], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]]
    Tn = [ton, ton2 or ton, ton2 or ton, ton2 or ton, ton2 or ton]
    return {"typ": "siatka", "siatka": S, "v": V, "f": F, "t": Tn, "subsurf": 0, "bez_decymacji": True}


def zwoj(S, y0, nach, h_przod, h_bok, h_tyl, r=0.03, ton="s", ciemny="sd", jasny=None, n=28):
    """Zwój sznura dookoła tułowia (jak LW.zwoj_liny, ale z własnymi tonami): przód i plecy wyżej, boki tuż nad tułowiem;
    wysokość faluje o ±nach (skośny zwój)."""
    def gl(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3 - 2 * x)
    pts = []
    for k in range(n + 1):
        s_ = 2.0 * k / n
        a = abs(((s_ + 1.0) % 2.0) - 1.0)
        w = gl((a - 0.30) / 0.12) * (1.0 - gl((a - 0.70) / 0.12))
        h = (h_przod if a < 0.5 else h_tyl) * (1.0 - w) + h_bok * w
        pts.append(T.p(s_ % 2.0, y0 + nach * math.sin(math.pi * s_), h))
    tt = [{"ny": [-1.0, -0.3], "ton": ciemny}] + ([{"ny": [0.5, 1.0], "ton": jasny}] if jasny else [])
    return loft(S, pts, r, r, ton, segm=5, kopula=0.5, ile=len(pts), bez_decymacji=True, tony=tt)


def krzyzyk(S, s, y, h, r, ton, d=0.05):
    """Dwa zeszyte kółka-ściegi na krzyż (sznurówka, ścieg łaty) w punkcie (s, y)."""
    return [sciezka(S, T, [(s - d / K_S * 1.0, y - d * 0.5), (s + d / K_S * 1.0, y + d * 0.5)], h, r, ton, segm=4, ile=3),
            sciezka(S, T, [(s - d / K_S * 1.0, y + d * 0.5), (s + d / K_S * 1.0, y - d * 0.5)], h, r, ton, segm=4, ile=3)]


def tabliczki_rekawa(SR, x0, y0, r, n, dl, ton, ton2, faza=0.0, grub=0.03, zeb=0.42):
    """Strzępy na brzegu rękawa (kość ramienia): n trójkątów wokół osi x = x0, od wysokości y0 w dół o dl (różne
    długości), na promieniu r."""
    cz = []
    for k in range(n):
        a = faza + 2 * math.pi * k / n
        da = math.pi * zeb / n * 2
        ll = dl * (0.65 + 0.35 * ((k * 7) % 5) / 4.0)
        pts = []
        for ang, yy in ((a - da, y0 + 0.01), (a + da, y0 + 0.01), (a, y0 - ll)):
            pts.append((x0 + (r) * math.cos(ang), yy, (r) * math.sin(ang)))
        pts2 = [(x0 + (r + grub) * math.cos(ang), yy, (r + grub) * math.sin(ang)) for (ang, yy) in
                ((a - da, y0 + 0.01), (a + da, y0 + 0.01), (a, y0 - ll))]
        V = np.round(np.array(pts2 + [tuple(p) for p in pts]), 4).tolist()
        F = [[0, 1, 2], [5, 4, 3], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]]
        cz.append({"typ": "siatka", "siatka": SR, "v": V, "f": F, "t": [ton, ton2, ton2, ton2, ton2], "subsurf": 0,
                   "bez_decymacji": True})
    return cz


# =========================================================================== SZPERACZ — Kurtka z Worka Jutowego (Zwiadowca)
# Ikona (bagno_2_zwiadowca.jpg, pole 310,35–580,285): kurtka z worka jutowego, postrzępiona u dołu, na mankietach i przy
# kołnierzu, głęboki dekolt V z ciemnym wnętrzem i dwoma postrzępionymi klapami, zapięta na kołki ze sznurka (krzyżyki
# pod szyją i niżej), trzy łaty z ściegami (turkusowa na rękawie i przy biodrze, zielona nisko po lewej), ciemniejszy
# cień pod pachami, krótkie postrzępione rękawy. Odwzorowanie: dwie połówki przodu z rozcięciem i plecy, strzępy jako
# trójkąty na dole, rękaw do łokcia ze strzępami, łaty jako płytki z kolcami-ściegami.
def _sz_ton(s, y, u, v, r):
    if r == "wew":
        return "c"
    if r == "rant":
        return "jd"
    if kat_s(s) > 0.43 or (y > 1.6 and u < 0.3):
        return "jd"                                              # cień pod pachą i przy kołnierzu
    return "jj" if (v > 0.45 and u > 0.7 and y > 1.2) else "j"


def szperacz_klata():
    zb = _zb()
    S, SR = "Szata", "Rekaw_Gora"      # tułów nazwany Szata: szew rękawa z tułowiem to para zamierzona kontroli warstw
    g = 0.075
    s0 = 0.02
    lewa = [(s0, 0.995), (s0, 1.5), (0.045, 1.66), (0.12, 1.825)]
    dol_p = [(s0, 0.995), (0.2, 1.0), (0.36, 1.0), (0.5, 1.0)]
    dol_t = [(0.5, 1.0), (0.7, 1.0), (1.0, 0.995), (1.3, 1.0), (1.5, 1.0)]
    cz = [spod_nizki(S, "c", "c")]
    cz += LS.kamizelka(S, T, _sz_ton, (LS.grub_kam(g, poduszka=0.05), LS.grub_kam(g, poduszka=0.03)), lewa, dol_p,
                       dol_t, sV=0.12, nu=7, nv=7, nut=11, nvt=7, subsurf=1)
    # strzępy u dołu: trójkąty zwisające z dołu kurtki do y ≥ 0,935 (przód: s 0,03–0,49; plecy; boki)
    rng = [0.1, 0.0, 0.06, 0.03, 0.09, 0.02, 0.07, 0.04]
    for zn in (1, -1):
        for k in range(6):
            sa = zn * (0.04 + 0.085 * k)
            dl = 0.06 + 0.02 * rng[k % 8] * 10 / 2.5
            cz.append(trojkat(S, [(sa - 0.04 * zn, 1.004), (sa + 0.04 * zn, 1.004), (sa + 0.005 * zn * (k % 3 - 1),
                              0.995 - dl)], g - 0.012, 0.03, "j", "jd"))
    for k in range(13):
        sa = 0.56 + 0.07 * k
        dl = 0.045 + 0.05 * rng[k % 8] * 4
        cz.append(trojkat(S, [(sa - 0.035, 1.004), (sa + 0.035, 1.004), (sa + 0.006 * (k % 3 - 1), 0.995 - dl)],
                          g - 0.012, 0.03, "j" if k % 2 else "jj", "jd"))
    # kołnierz: postrzępiony zwój wzdłuż dekoltu V (przód) i górnej krawędzi pleców
    wal = sciezka(S, T, [(0.02, 1.52), (0.04, 1.62), (0.075, 1.71), (0.12, 1.775), (0.19, 1.812), (0.26, 1.8),
                         (0.31, 1.77)], g + 0.01, 0.05, "j", segm=7, ile=14, stala=False,
                  tony=[{"ny": [0.5, 1.0], "ton": "jj"}, {"ny": [-1.0, -0.3], "ton": "jd"}])
    cz += [wal, lustro(wal)]
    cz.append(sciezka(S, T, [(0.7, 1.77), (0.84, 1.745), (1.0, 1.74), (1.16, 1.745), (1.3, 1.77)], g + 0.01, 0.05, "j",
                      segm=7, ile=10, stala=False, tony=[{"ny": [0.5, 1.0], "ton": "jj"}]))
    # kołki zapięcia ze sznurka: krzyżyk pod szyją i niżej (ikona: v 0,37; 0,58; 0,72)
    for y in (1.5, 1.27, 1.09):
        cz += krzyzyk(S, 0.0, y, g + 0.02, 0.016, "s", d=0.075)
    # łaty: turkusowa po prawej (+X) nisko, zielona po lewej nisko, turkusowa na plecach
    def lata(x0, x1, y0, y1, ton, ton2, tyl=False):
        yc = (y0 + y1) / 2
        if tyl:
            sa, sb = T.s_z_x(x0, yc, tyl=True), T.s_z_x(x1, yc, tyl=True)
        else:
            sa, sb = T.s_z_x(x0, yc), T.s_z_x(x1, yc)
        d_, g_, l_, p_ = prostokat(min(sa, sb), max(sa, sb), y0, y1, 3)
        pl = plat(S, T, d_, g_, l_, p_, g - 0.004, 0.03, lambda s, y, u, v, r: ton2 if r != "zew" else ton, nu=3, nv=3,
                  subsurf=1, brzeg=0.16)
        res = [pl]
        for yy in np.linspace(y0 + 0.04, y1 - 0.04, 3):                      # ściegi po bokach łaty
            for ss in (min(sa, sb) - 0.012, max(sa, sb) + 0.012):
                res.append(sciezka(S, T, [(ss - 0.025, yy), (ss + 0.025, yy)], g + 0.014, 0.0095, "c", segm=4, ile=3))
        for ss in np.linspace(min(sa, sb) + 0.04, max(sa, sb) - 0.04, 3):
            for yy in (y0 - 0.014, y1 + 0.014):
                res.append(sciezka(S, T, [(ss, yy - 0.026), (ss, yy + 0.026)], g + 0.014, 0.0095, "c", segm=4, ile=3))
        return res
    cz += lata(0.31, 0.62, 1.1, 1.46, "t", "td")
    cz += lata(-0.55, -0.2, 1.1, 1.42, "w", "wd")
    cz += lata(0.15, 0.55, 1.2, 1.56, "t", "td", tyl=True)
    # rękaw do łokcia ze strzępami (kość LeftUpperArm, para „x”) i turkusową łatą
    ys = [1.9, 1.78, 1.62, 1.5]
    cz.append(loft(SR, [(0.86, y, 0) for y in ys], [0.3, 0.345, 0.35, 0.355], [0.3, 0.345, 0.35, 0.355], "j", n=2.8,
                   segm=18, konce=("kopula", "plaski"), kopula=0.45, ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "jj"}, {"ny": [-1.0, -0.5], "ton": "jd"}]))
    cz += tabliczki_rekawa(SR, 0.86, 1.5, 0.352, 9, 0.12, "j", "jd")
    cz.append(LS.plytka(SR, np.array([0.86, 1.68, 0.352]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]),
                        np.array([0, 0, 1.0]), 0.2, 0.2, 0.03, "t", "td"))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4200}, SR: {"kosc": "LeftUpperArm", "budzet": 700, "para": "x"}}
    return zb.SP.rzecz("klata", "Kurtka z Worka Jutowego", "Burlap Sack Jacket", (310, 35, 580, 285), siatki, cz,
                       **zb.SZATA_KW)


KN.KLATY["bagno_szperacz"] = szperacz_klata


# =========================================================================== ŁOWCA WAŻEK — Kurtka ze Skrzydełkami (Zwiadowca)
# Ikona (bagno_2_zwiadowca.jpg, pole 310,585–580,815): oliwkowa puchowa kurtka pikowana w poziome poduchy (jasne
# połyski u góry każdej), wysoki zwinięty kołnierz z brązowym wnętrzem, zamek błyskawiczny z suwakiem na środku (srebrny
# pas z kropkami), dwie ukośne kieszenie z lamówką nisko, ściągacz u dołu, długie puchowe rękawy z poduchami i
# ściągaczami na mankietach; za plecami dwie pary przezroczystych skrzydeł ważki. Odwzorowanie: poduchy jako grubość
# płata z siatki równomiernej (cztery rzędy na poduchę: szew, połysk, środek, cień), rękawy loftem z pierścieniami szwów
# (kość ramienia i przedramienia, para „x”), skrzydła jako płaskie liście na plecach.
def _lw_ton(R):
    def f(s, y, u, v, r):
        if r == "wew":
            return "bd"
        if r == "rant":
            return "od"
        j = min(int(v * 4 * R), 4 * R - 1) % 4
        return ("o", "o", "o", "od")[j]
    return f


def _lw_grub(R, baza=0.035, wys=0.05):
    def f(s, y, u, v, r=None):
        v = np.asarray(v, float)
        a = np.abs(np.abs(((np.asarray(s, float) + 1.0) % 2.0) - 1.0) - 0.5)
        bok = np.clip((a - 0.06) / 0.12, 0.0, 1.0)
        ph = (v * R) % 1.0
        return (baza * 0.8 + (baza * 0.6 + wys * np.sin(np.pi * ph) ** 0.7) * bok) * 1.0
    return f


def lowca_wazek_klata():
    zb = _zb()
    S, SRG, SR = "Szata", "Rekaw_Gora", "Rekaw"      # (jak wyżej)
    g = 0.085
    R = 4                                           # poduchy: cztery rzędy między ściągaczem a kołnierzem
    ton = _lw_ton(R)
    s0 = 0.03
    cz = [spod_nizki(S, "bd", "bd")]
    # przód: dwie połówki z zamkiem pośrodku (płat o równomiernej siatce: komórka = ćwierć poduchy)
    nv = 4 * R
    gora = [(0.1, 1.825), (0.2, 1.82), (0.28, 1.79), (0.335, 1.74)]
    lewa = [(s0, 1.0), (s0, 1.7), (0.06, 1.78), (0.1, 1.825)]
    dol = [(s0, 1.0), (0.2, 1.0), (0.36, 1.0), (0.5, 1.0)]
    prawa = LW.bok_pachy(1, 1.0, 1.74)
    lp = LW.plat_k(S, T, dol, gora, lewa, prawa, 0.0, _lw_grub(R), ton, nu=7, nv=nv, subsurf=0)
    lp["bez_decymacji"] = True
    cz += [lp, lustro_siatki(lp)]
    dol_t = [(0.5, 1.0), (0.7, 1.0), (1.0, 1.0), (1.3, 1.0), (1.5, 1.0)]
    gora_t = [(0.665, 1.8), (0.85, 1.765), (1.0, 1.75), (1.15, 1.765), (1.335, 1.8)]
    pl = LW.plat_k(S, T, dol_t, gora_t, LW.bok_pachy(1, 1.0, 1.8, tyl=True), LW.bok_pachy(-1, 1.0, 1.8, tyl=True), 0.0,
                   _lw_grub(R), ton, nu=13, nv=nv, subsurf=0)
    pl["bez_decymacji"] = True
    cz.append(pl)
    # ściągacz u dołu: pas z prążków (przód i plecy)
    ton_r = lambda s_, y, u, v, r: "od" if (r != "zew" or LS.idx(u, 18, 0.0) % 2 == 0) else "o"
    cz += pas_wokol(S, 0.935, 1.02, g * 0.85, 0.035, ton_r, nu_p=18, nu_t=18, sp=0.47, nv=2)
    # zamek: pas z kropek (srebrny) od ściągacza do kołnierza, suwak z uchem
    d_, g_, l_, p_ = prostokat(-0.03, 0.03, 0.96, 1.79, 3)
    cz.append(plat(S, T, d_, g_, l_, p_, g + 0.02, 0.022, lambda s_, y, u, v, r: "md" if (r != "zew" or LS.idx(v, 28, 0.0) % 2) else "m",
                   nu=3, nv=28, subsurf=0, brzeg=0.0, bez_decymacji=True))
    P, X, Y, N = KN._uklad(T, 0.0, 1.66)
    cz.append(LS.plytka(S, P + N * (g + 0.05), X, Y, N, 0.09, 0.14, 0.03, "m", "md"))
    cz.append(sciezka(S, T, [(0.0, 1.6), (0.0, 1.53)], g + 0.075, 0.016, "md", segm=5, ile=3))
    # ukośne kieszenie z lamówką nisko po bokach
    for zn in (1, -1):
        cz.append(pasek_skos(S, (zn * T.s_z_x(0.3, 1.0), 1.06), (zn * T.s_z_x(0.46, 1.3), 1.3), 0.055, g + 0.03, 0.03,
                             lambda s_, y, u, v, r: "od" if r != "zew" else ("oj" if u > 0.6 else "od"), nu=3, nv=6)
                  if zn > 0 else
                  pasek_skos(S, (-T.s_z_x(0.3, 1.0), 1.06), (-T.s_z_x(0.46, 1.3), 1.3), 0.055, g + 0.03, 0.03,
                             lambda s_, y, u, v, r: "od" if r != "zew" else ("oj" if u < 0.4 else "od"), nu=3, nv=6))
    # zwinięty kołnierz (wałek tuż pod głową; wnętrze brązowe)
    wal = sciezka(S, T, [(0.03, 1.74), (0.06, 1.77), (0.12, 1.795), (0.2, 1.8), (0.28, 1.785), (0.32, 1.76)], g + 0.03,
                  0.058, "o", segm=8, ile=12, stala=False,
                  tony=[{"ny": [0.5, 1.0], "ton": "oj"}, {"ny": [-1.0, -0.3], "ton": "od"}])
    cz += [wal, lustro(wal)]
    cz.append(sciezka(S, T, [(0.7, 1.77), (0.84, 1.745), (1.0, 1.74), (1.16, 1.745), (1.3, 1.77)], g + 0.03, 0.058, "o",
                      segm=8, ile=10, stala=False, tony=[{"ny": [0.5, 1.0], "ton": "oj"}, {"ny": [-1.0, -0.3], "ton": "od"}]))
    # skrzydła ważki za plecami: dwie pary płaskich liści z żyłkami (górna dłuższa, dolna krótsza)
    def skrzydlo(zn, p0, p1, w):
        a0, a1 = np.array(p0), np.array(p1)
        d = a1 - a0
        d /= np.linalg.norm(d)
        up = np.array([0.0, 1.0, 0.0])
        sz = up - d * float(d @ up)
        sz /= np.linalg.norm(sz)
        res = [SZ.lisc(S, tuple(p0), tuple(p1), w, "w", szer=tuple(np.round(sz, 3)), grub=0.014,
                       tony=[{"ny": [-1.0, -0.7], "ton": "wj"}, {"ny": [0.7, 1.0], "ton": "wj"}], segm=10)]
        for k, off in enumerate((-0.45, 0.0, 0.45)):
            q0 = a0 + d * 0.12 + sz * w * off * 0.4
            q1 = a0 + (a1 - a0) * (0.78 - 0.1 * abs(off)) + sz * w * off * 0.75
            res.append(loft(S, [tuple(np.round(q0, 4)), tuple(np.round(q1, 4))], 0.009, 0.009, "td", segm=4, kopula=0.5,
                            bez_decymacji=True))
        return res
    for zn in (1, -1):
        cz += skrzydlo(zn, (0.3 * zn, 1.9, -0.68), (1.5 * zn, 2.3, -0.95), 0.3)
        cz += skrzydlo(zn, (0.3 * zn, 1.8, -0.68), (1.15 * zn, 1.95, -0.98), 0.2)
    # rękawy puchowe: poduchy z pierścieniami szwów; górny (ramię) i dolny (przedramię) ze ściągaczem
    ys = [1.9, 1.82, 1.74, 1.66, 1.58, 1.5, 1.42]
    ra = [0.31, 0.352, 0.34, 0.352, 0.34, 0.352, 0.335]
    seam = [{"y": [y - 0.014, y + 0.014], "ton": "od"} for y in (1.78, 1.62, 1.46)]
    cz.append(loft(SRG, [(0.86, y, 0) for y in ys], ra, ra, "o", n=2.5, segm=16, konce=("kopula", "plaski"), kopula=0.45,
                   ile=14, tony=[{"ny": [0.55, 1.0], "ton": "oj"}] + seam, bez_decymacji=False))
    yl = [1.47, 1.41, 1.33, 1.25, 1.17, 1.1]
    rl = [0.335, 0.36, 0.335, 0.36, 0.335, 0.31]
    cz.append(loft(SR, [(0.875, y, 0) for y in yl], rl, rl, "o", n=2.5, segm=16, konce=("kopula", "plaski"), kopula=0.25,
                   ile=12, tony=[{"ny": [0.55, 1.0], "ton": "oj"}] + [{"y": [y - 0.014, y + 0.014], "ton": "od"}
                                                                      for y in (1.37, 1.21)]))
    cz.append(loft(SR, [(0.875, 1.12, 0), (0.875, 1.03, 0)], 0.33, 0.33, "od", n=2.4, segm=16, konce=("plaski", "plaski"),
                   ile=3, tony=[{"ny": [0.5, 1.0], "ton": "o"}], bez_decymacji=True))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3600}, SRG: {"kosc": "LeftUpperArm", "budzet": 650, "para": "x"},
              SR: {"kosc": "LeftLowerArm", "budzet": 550, "para": "x"}}
    return zb.LW.rzecz("klata", "Kurtka ze Skrzydełkami", "Winged Jacket", (310, 585, 580, 815), siatki, cz,
                       **zb.SZATA_KW)


KN.KLATY["bagno_lowca_wazek"] = lowca_wazek_klata


# =========================================================================== TRZCINOWY WŁÓCZĘGA — Kamizelka z Pałki Wodnej (Zwiadowca)
# Ikona (bagno_2_zwiadowca.jpg, pole 345,320–545,530): kamizelka z długich liści pałki wodnej — dwa wielkie liście
# schodzą się na środku (V dekoltu), za nimi kolejne, każdy z jaśniejszą połową i żyłką; przed liśćmi dwie brązowe kolby
# pałki na łodygach (po jednej na stronę), trzy zwoje sznura w talii, a dół kończy się rzędem szpiczastych liści.
# Odwzorowanie: ciemnozielona kamizelka, liście jako płaty-soczewki z grzbietem (grubsze w osi), kolby jako lofty,
# zwoje sznura dookoła tułowia, rząd szpiców z przodu i z tyłu.
def _tw_ton(nu):
    def f(s, y, u, v, r):
        if r != "zew":
            return "zd"
        return "z" if LS.idx(u, nu, 0.06) % 2 == 0 else "zj"
    return f


def _tw_grub(a=0.028, b=0.026):
    def f(s, y, u, v, r=None):
        u = np.asarray(u, float)
        return a + b * (1.0 - np.abs(2.0 * u - 1.0))
    return f


def trzcinowy_klata():
    zb = _zb()
    S = "Klata"
    g = 0.045
    szyja = ((0.0, 1.5), (0.045, 1.6), (0.1, 1.71), (0.165, 1.81))
    ton_t = lambda s, y, u, v, r: "c" if False else "zd"
    cz = [spod_nizki(S, "zd", "zd")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=9, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=9, nv=5))
    tl = _tw_ton(5)
    gr = _tw_grub()
    # liście na piersi: dwa wielkie schodzące się w V, zewnętrzne pionowe i rząd szpiców u dołu
    for zn in (1, -1):
        cz.append(listek(S, (-zn * 0.1, 1.12), (zn * 0.3, 1.81), 0.19, g + 0.02, gr, tl, bok=zn * 0.05, nu=5, nl=9))
        cz.append(listek(S, (zn * 0.2, 1.1), (zn * 0.4, 1.7), 0.15, g + 0.005, gr, tl, bok=-zn * 0.03, nu=5, nl=7))
        cz.append(listek(S, (-zn * 0.2, 1.1), (zn * 0.1, 1.72), 0.13, g + 0.0, gr, tl, bok=zn * 0.02, nu=5, nl=7))
    tip = lambda s, y, u, v, r: "zd" if r == "wew" or r == "rant" else ("zj" if u > 0.5 else "z")
    for k in range(9):
        sa = -0.44 + 0.11 * k
        dl = 0.185 if k % 2 == 0 else 0.15
        cz.append(listek(S, (sa, 1.13), (sa + 0.012 * (k - 4) / 4.0, 1.13 - dl), 0.125, g + 0.01, 0.034, tip, nu=3, nl=5,
                         nasada=0.9))
    # plecy: cztery wielkie liście pionowe i rząd szpiców
    for k, (sa, sb, bk) in enumerate(((0.74, 0.7, 0.03), (0.92, 0.88, -0.02), (1.1, 1.14, 0.02), (1.28, 1.34, -0.03))):
        cz.append(listek(S, (sa, 1.12), (sb, 1.78 - 0.03 * (k % 2)), 0.15, g + 0.01 + 0.012 * (k % 2), gr, tl, bok=bk,
                         nu=5, nl=7))
    for k in range(10):
        sa = 0.58 + 0.093 * k
        dl = 0.185 if k % 2 == 0 else 0.15
        cz.append(listek(S, (sa, 1.13), (sa + 0.01 * (k - 4.5) / 4.5, 1.13 - dl), 0.125, g + 0.01, 0.034, tip, nu=3,
                         nl=5, nasada=0.9))
    # trzy zwoje sznura w talii (ikona: v 0,67–0,80), na wierzchu liści
    for y0 in (1.115, 1.175, 1.235):
        cz.append(zwoj(S, y0, 0.018, g + 0.095, g + 0.07, g + 0.095, r=0.029, ton="s",
                       ciemny="sd", jasny="sj", n=30))
    # kolby pałki wodnej na łodygach (po jednej na stronę), na wierzchu liści
    for zn in (1, -1):
        x0, y0, x1, y1 = 0.4 * zn, 1.48, 0.45 * zn, 1.76
        pts = [T.p(T.s_z_x(x0, y0), y0, g + 0.13), T.p(T.s_z_x((x0 + x1) / 2, (y0 + y1) / 2), (y0 + y1) / 2, g + 0.145),
               T.p(T.s_z_x(x1, y1), y1, g + 0.13)]
        cz.append(loft(S, pts, [0.075, 0.083, 0.06], [0.075, 0.083, 0.06], "p", n=2.3, segm=8, konce=("kopula", "kopula"),
                       kopula=0.9, ile=7, tony=[{"ny": [0.35, 1.0], "ton": "pj"}], bez_decymacji=True))
        top = np.array(pts[-1]) + np.array([0.012 * zn, 0.1, 0.0])
        cz.append(loft(S, [pts[-1], tuple(np.round(top, 4))], 0.014, 0.008, "sj", segm=4, kopula=0.8, ile=3,
                       bez_decymacji=True))
        st = [T.p(T.s_z_x(x0, y0), y0, g + 0.115), T.p(T.s_z_x(0.31 * zn, 1.3), 1.3, g + 0.1),
              T.p(T.s_z_x(0.2 * zn, 1.15), 1.15, g + 0.08)]
        cz.append(loft(S, st, 0.02, 0.02, "zd", segm=5, kopula=0.6, ile=6, bez_decymacji=True))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4700}}
    return zb.TW.rzecz("klata", "Kamizelka z Pałki Wodnej", "Cattail Vest", (345, 320, 545, 530), siatki, cz,
                       zakrywa=["UpperTorso"])


KN.KLATY["bagno_trzcinowy"] = trzcinowy_klata


# =========================================================================== RECHOTEK — Kamizelka z Liści Grzybieni (Zwiadowca, epicki)
# Ikona (bagno_2_zwiadowca.jpg, pole 335,860–560,1105): kamizelka z nachodzących na siebie okrągłych liści grzybieni
# z wcięciem (kształt „pac-mana”), jaśniejszy brzeg i ciemne żyłki od środka; dwa liście na barkach sterczą ku górze,
# największy na prawej piersi z białym kwiatem grzybienia (żółty środek), dolny rząd liści zakrywa dół; ciemnozielone
# wnętrze w dekolcie i pachach. Odwzorowanie: liść = bryła obrotowa o profilu miseczki z wycinkiem 36° (wcięcie),
# leżąca stycznie do piersi i lekko uniesiona brzegiem; liście nachodzą na siebie rzędami (wyższy leży wyżej); kwiat
# z ośmiu płatków i żółtego środka na największym liście.
PAD_PROFIL = [(0.0, 0.0), (0.55, -0.006), (0.93, 0.0), (1.0, 0.035), (0.96, 0.07), (0.86, 0.058), (0.5, 0.04), (0.0, 0.05)]
PAD_TONY = [{"t": [0, 2], "ton": "zd"}, {"t": [3, 4], "ton": "zj"}, {"t": [5, 6], "ton": "z"}]


def pad(S, s, y, h, R, dir_xy, vert=0.82, notch=36.0, zyl=3):
    """Liść grzybienia: miseczka obrotowa z wycinkiem (wcięcie `notch` stopni w kierunku dir_xy = (dx, dy) w płaszczyźnie
    liścia), styczna do tułowia w (s, y), promień R poziomo i vert·R pionowo, odsunięta o h wzdłuż normalnej.
    Zwraca listę części (liść + żyłki)."""
    P, N = T.punkt_i_normalna(float(s), float(y))
    c = P + N * h
    rx = math.degrees(math.atan2(math.hypot(N[0], N[2]), N[1]))
    ry = math.degrees(math.atan2(N[0], N[2]))
    Rm = np.array(KN.ZG.__dict__.get("_RM", None) or np.eye(3))
    cr, sr_ = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    cx, sx_ = math.cos(math.radians(rx)), math.sin(math.radians(rx))
    Ry = np.array([[cr, 0, sr_], [0, 1, 0], [-sr_, 0, cr]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx_], [0, sx_, cx]])
    Rr = Ry @ Rx
    # kierunek świata (styczny do powierzchni, od środka liścia do wcięcia): wektor w płaszczyźnie (osie X, Y świata
    # rzutowane na styczną) — dla przodu X = oś obwodu, Y = w górę
    e1 = np.cross(np.array([0.0, 1.0, 0.0]), N)
    e1 /= np.linalg.norm(e1) or 1.0
    e2 = np.cross(N, e1)
    d = e1 * dir_xy[0] + e2 * dir_xy[1]
    d /= np.linalg.norm(d)
    dl = Rr.T @ d
    a = math.degrees(math.atan2(dl[2], dl[0]))
    # skala lokalna: x → wzdłuż lokalnego X, z → lokalnego Z (po obrocie X = oś obwodu, Z = pionowo w dół)
    cz = [{"typ": "obrot", "siatka": S, "profil": [list(p) for p in PAD_PROFIL], "srodek": [round(float(v), 4) for v in c],
           "skala": [R, 1.0, R * vert], "rot": [round(rx, 3), round(ry, 3), 0.0], "segm": 8, "ton": "z",
           "tony": PAD_TONY, "kropki": [], "kat": [a + notch / 2, a + 360 - notch / 2], "ton_ciecia": "zd",
           "bez_decymacji": True}]
    # żyłki: trzy promienie od środka (ciemne), na wierzchu liścia
    for dk in (115, 245):
        v = Rr @ np.array([math.cos(math.radians(a + dk)), 0.0, math.sin(math.radians(a + dk))])
        top = c + N * 0.055
        q1 = top + v * R * 0.8 * (vert if abs(math.sin(math.radians(a + dk))) > 0.7 else 1.0)
        cz.append(loft(S, [tuple(np.round(top, 4)), tuple(np.round(q1, 4))], 0.009, 0.009, "zd", segm=4, kopula=0.5,
                       bez_decymacji=True))
    return cz


def kwiat(S, c, N, d_ref, r=0.2):
    """Kwiat grzybienia: osiem białych płatków w dwóch kręgach i żółty środek; c — środek, N — normalna."""
    N = np.array(N, float)
    e1 = np.cross(N, d_ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(N, e1)
    cz = []
    for ring, (n, tilt, dl, w) in enumerate(((7, 0.35, r, 0.08), (5, 0.8, r * 0.7, 0.065))):
        for k in range(n):
            ang = 2 * math.pi * (k + 0.5 * ring) / n
            dirv = (e1 * math.cos(ang) + e2 * math.sin(ang)) * math.cos(tilt) + N * math.sin(tilt)
            p0 = c + N * (0.015 + 0.02 * ring)
            p1 = p0 + dirv * dl
            szer = np.cross(N, dirv)
            szer /= np.linalg.norm(szer)
            cz.append(SZ.lisc(S, tuple(np.round(p0, 4)), tuple(np.round(p1, 4)), w, "f", szer=tuple(np.round(szer, 3)),
                              grub=0.012, tony=[{"ny": [-1.0, -0.2], "ton": "m"}], segm=6))
    cz.append(kula(S, tuple(np.round(c + N * 0.05, 4)), 0.048, "y", skala=(1.0, 0.8, 1.0), segm=8, n=5, bez_decymacji=True))
    return cz


def rechotek_klata():
    zb = _zb()
    S = "Klata"
    g = 0.04
    szyja = ((0.0, 1.7), (0.07, 1.745), (0.14, 1.8), (0.185, 1.825))
    cz = [spod_nizki(S, "c", "c")]
    ton_t = lambda s, y, u, v, r: "c" if r == "wew" else "zd"
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=9, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=9, nv=5))
    # (x, y, R, kierunek wcięcia w płaszczyźnie liścia, lift) — od najniższego (pod spodem) do najwyższego
    front = [(-0.1, 1.12, 0.25, (0.2, 1.0), 0.02), (0.33, 1.14, 0.23, (-0.5, 1.0), 0.035),
             (-0.3, 1.32, 0.33, (1.0, 0.3), 0.045), (-0.36, 1.58, 0.3, (1.0, -0.6), 0.075),
             (0.38, 1.6, 0.26, (-1.0, -0.7), 0.065), (0.27, 1.37, 0.36, (-0.7, -1.0), 0.1)]
    for x, y, R, d, lift in front:
        cz += pad(S, T.s_z_x(x, y), y, g + lift, R, d)
    back = [(-0.3, 1.1, 0.26, (0.3, 1.0), 0.02), (0.3, 1.12, 0.26, (-0.3, 1.0), 0.03), (0.0, 1.3, 0.36, (0.0, 1.0), 0.05),
            (-0.32, 1.57, 0.3, (1.0, -0.3), 0.07), (0.32, 1.57, 0.3, (-1.0, -0.3), 0.075)]
    for x, y, R, d, lift in back:
        cz += pad(S, T.s_z_x(x, y, tyl=True), y, g + lift, R, d)
    # kwiat na największym liściu (prawa pierś)
    P, N = T.punkt_i_normalna(float(T.s_z_x(0.44, 1.56)), 1.56)
    cz += kwiat(S, P + N * (g + 0.17), N, np.array([0.0, 1.0, 0.0]), r=0.19)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4400}}
    return zb.RE.rzecz("klata", "Kamizelka z Liści Grzybieni", "Lily Pad Vest", (335, 860, 560, 1105), siatki, cz,
                       zakrywa=["UpperTorso"])


KN.KLATY["bagno_rechotek"] = rechotek_klata


# =========================================================================== plansza zbiorcza siedmiu klat
ZESTAWY_BAGNO = ("bagno_muchomor", "bagno_komarnik", "bagno_klodoklap", "bagno_szperacz", "bagno_trzcinowy",
                 "bagno_lowca_wazek", "bagno_rechotek")


def zbiorcza_bagno(zestawy=None, nazwa="_zbiorcza_bagno", K=300):
    """Plansza zbiorcza: w wierszu ikona | stary kot | nowy kot przód | nowy kot w ataku | nowa klata 3/4."""
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    zestawy = list(zestawy or ZESTAWY_BAGNO)
    f_tyt, f_op, f_mal = BG._czcionki()
    W = 20 + 5 * (K + 10) + 10
    H = 80 + len(zestawy) * (K + 44) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), "Klaty zbroi Bagna od nowa (D-251): ikona | stary | nowy kot przód | nowy kot w ataku | nowa klata",
           font=f_tyt, fill=(30, 30, 40))
    for r, zid in enumerate(zestawy):
        z = KN.ZG.opis_zestawu(zid)
        klata = next(p for p in z["przedmioty"] if p["rzecz"] == "klata")
        arkusz = Image.open(os.path.join(KN.ZG.PACZKA, z["arkusz"])).convert("RGB")
        _st, stary_kot = KN._stary_model(zid)
        obrazy = [(arkusz.crop(klata["ikona"]), (255, 255, 255)), (stary_kot, None)]
        for rasa, klip, kadr in (KN.UJECIA_KOTA[0], KN.UJECIA_KOTA[2]):
            sc = os.path.join(KN.CACHE, "%s_kot_%s_%s_%s.jpg" % (zid, rasa, klip, kadr))
            obrazy.append((Image.open(sc) if os.path.isfile(sc) else None, None))
        sc = os.path.join(KN.CACHE, "%s_34.png" % klata["id"])
        obrazy.append((Image.open(sc) if os.path.isfile(sc) else None, (214, 222, 236)))
        y = 80 + r * (K + 44)
        for i, (ob, tlo) in enumerate(obrazy):
            if ob is not None:
                BG._wklej(im, ob, 20 + i * (K + 10), y, K, K, **({"tlo": tlo} if tlo else {}))
        d.text((24, y + K + 6), klata["nazwa"], font=f_op, fill=(40, 40, 50))
    wyj = os.path.join(KN.WYNIK, nazwa + ".jpg")
    im.save(wyj, quality=88)
    print("plansza zbiorcza:", wyj)
    return wyj


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zbiorcza":
        with KN._Przelacz():
            zbiorcza_bagno([a for a in sys.argv[2:] if not a.startswith("--")] or None)
