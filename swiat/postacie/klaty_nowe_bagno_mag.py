# -*- coding: utf-8 -*-
"""KLATY NOWE — BAGNO, MAG: cztery klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 10.12.2026).
Status: propozycja — do przeglądu agenta głównego, bez wdrożenia do gry.

Zestawy Maga z Bagna (stare klaty: zbroje_gladkie_bagno.py, ikony: bagno_3_mag.jpg, pola ikon z zestawów Pawła):
bagno_wedkarz (Kamizelka Wędkarska w Gwiazdki — kamizelka z kieszeniami i zamkiem), bagno_zarodnikarz (Szata z Mchu),
bagno_swietlikarz (Peleryna Nocnego Łowcy), bagno_bulgotnik (Szata w Bąble, epicka). Interfejs bez zmian:
`<Zestaw>.rzecz("klata", …)`, więc wdrożenie idzie tą samą drogą co pilot (klaty_nowe.py wdroz …). Moduł wczytuje sam
`KN._dolacz_serie`. Pomocniki (kamizelka, podszewka, poły, rękaw-dzwon, gwiazdy, kieszenie) bierzemy z klaty_nowe_las.py.

Odwzorowanie ikony na tułów jak w Lesie: y ≈ 1,90 − 1,0·v (v 0 = góra rysunku; kot ma wielką głowę, nic nad y 1,85
z przodu), x ≈ (u − 0,5)·szerokość; s dla x z `T.s_z_x`. Strona +X kota (s > 0) to PRAWA strona rysunku.

    python -B swiat/postacie/klaty_nowe.py buduj bagno_wedkarz     # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_bagno_mag.py zbiorcza      # plansza zbiorcza czterech klat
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
from swiat.postacie import klaty_nowe_las as KL  # noqa: E402  (pomocniki serii Lasu; plik tylko czytany)
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

Tors, plat, lustro_siatki, prostokat, elipsa_sy = KN.Tors, KN.plat, KN.lustro_siatki, KN.prostokat, KN.elipsa_sy
walec_obly, sciezka, rama, ramka_klamry, plaskorzezba = KN.walec_obly, KN.sciezka, KN.rama, KN.ramka_klamry, KN.plaskorzezba
loft, kula, stozek, lustro = KN.loft, KN.kula, KN.stozek, KN.lustro
_uklad = KN._uklad
grub_kam, idx, podszewka, kamizelka, plecy, poly_szaty = KL.grub_kam, KL.idx, KL.podszewka, KL.kamizelka, KL.plecy, KL.poly_szaty
rekaw_dzwon, walec_na, plytka, gwiazda_na, gwiazda_xy, petla = KL.rekaw_dzwon, KL.walec_na, KL.plytka, KL.gwiazda_na, \
    KL.gwiazda_xy, KL.petla
woreczek, _kieszen, gwiazda, _bok = KL.woreczek, KL._kieszen, KL.gwiazda, KL._bok

T_Z2 = KL.T_Z2          # kamizelka blisko ciała (jak flisak_klata)
T_KA = KN.T_KA          # szata z pelerynką / wyłogami (jak kaplan_klata)
T_SD = KN.T_SD          # poły pod pasem (LowerTorso)


def _zb():
    from swiat.postacie import zbroje_gladkie_bagno as ZB
    return ZB


# =========================================================================== CZARODZIEJ WĘDKARZ — Kamizelka Wędkarska
# Ikona (bagno_3_mag.jpg, pole 320,30–530,250): fioletowa kamizelka wędkarska bez rękawów, głęboki dekolt V (w środku
# ciemnofioletowa koszulka z szarą metką), zamek błyskawiczny na środku (duży suwak z uchwytem), na piersi dwie
# szare listewki i dwie kieszenie z klapką i guzikiem, pod nimi dwie skośne kieszenie na zamek (szare kreski z suwakami),
# niżej cztery duże kieszenie z klapkami i guzikami (po dwie na stronę), boki z perforowanej siatki (jaśniejsze, kropkowane).
# Tył (niewidoczny na ikonie): gładki, szew środkowy i karczek.
PF_WE = {"mj": "CBD2D6"}                  # jasny metal suwaka (reszta z palety zestawu)


def _ton_we(s, y, u, v, rola):
    if rola == "wew":
        return "ad"
    if rola == "rant":
        return "ad"
    if u < 0.04 or u > 0.96 or v < 0.05 or v > 0.95:
        return "ad"                                          # lamówka brzegu
    return "a"


def _kieszen_klapa(S, T, x0, x1, y0, y1, h, ton_k="aj", ton_klapy="a", guzik="m", nu=2, poz=0.5):
    """Kieszeń nakładana z klapką i guzikiem; zwraca listę części. Guzik siedzi na klapce (dół walca w klapce),
    kieszenie przy boku (|x| > 0,45) mają nu = 3, bo płaski płat o dwóch komórkach ścinałby tam zakręt tułowia
    i guzik wisiałby w powietrzu (10.12: „szary kawałek z lewej strony kamizelki”)."""
    cz = [_kieszen(S, T, x0, x1, y0, y1, h, ton_k, rant="ad", nu=nu, nv=2, gr=0.034)]
    yk = y0 + (y1 - y0) * 0.62
    cz.append(_kieszen(S, T, x0 + 0.005, x1 - 0.005, yk, y1 + 0.012, h + 0.028, ton_klapy, rant="ad", nu=nu, nv=2,
                       gr=0.03, brzeg=0.2))
    xm = x0 + poz * (x1 - x0)                # poz: 0 = lewy, 1 = prawy brzeg kieszeni (w studach x)
    if guzik:
        cz.append(walec_na(S, T, T.s_z_x(xm, yk), yk, h + 0.045, 0.027, 0.034, guzik, jasny=guzik, segm=8))
    return cz


def wedkarz_klata():
    ZB = _zb()
    S, T, G = "Klata", T_Z2, 0.085
    s0 = 0.012
    lewa = [(s0, 0.935), (s0, 1.49), (0.07, 1.66), (0.135, 1.825)]
    dol_p = [(s0, 0.935), (0.2, 0.94), (0.36, 0.945), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.94), (1.0, 0.93), (1.3, 0.94), (1.5, 0.965)]
    cz = [podszewka(S, T, "ad", "c", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78))]
    cz += kamizelka(S, T, _ton_we, (grub_kam(G), grub_kam(G, poduszka=0.05)), lewa, dol_p, dol_t, nu=6, nv=7,
                    nut=8, nvt=5)
    hk = G - 0.012
    # lamówka dekoltu V (cienki wałek wzdłuż brzegu) i metka koszulki
    for zn in (1, -1):
        wal = sciezka(S, T, [(zn * 0.02, 1.5), (zn * 0.075, 1.665), (zn * 0.14, 1.822)], G + 0.008, 0.026, "ad",
                      segm=5, ile=6, stala=False, tony=[{"ny": [0.4, 1.0], "ton": "a"}])
        cz.append(wal)
    P, X, Y, N = _uklad(T, 0.0, 1.745)
    cz.append(plytka(S, P + N * 0.002, X, Y, N, 0.1, 0.05, 0.016, "m", "md"))
    # dwie szare listewki na piersi (pod dekoltem, z boku)
    for zn in (1, -1):
        s_a, s_b = T.s_z_x(zn * 0.27, 1.72), T.s_z_x(zn * 0.5, 1.72)
        d_, g_, l_, p_ = prostokat(min(s_a, s_b), max(s_a, s_b), 1.705, 1.745, 3)
        cz.append(plat(S, T, d_, g_, l_, p_, hk, 0.028, lambda s, y, u, v, r: "md" if r != "zew" else "m", nu=2, nv=2,
                       subsurf=1, brzeg=0.2))
    # kieszenie na piersi (klapka + guzik) i cztery duże niżej
    for x0, x1, y0, y1 in ((0.14, 0.47, 1.36, 1.57), (-0.47, -0.14, 1.36, 1.57),
                           (0.12, 0.43, 1.03, 1.23), (-0.43, -0.12, 1.03, 1.23),
                           (0.46, 0.65, 1.07, 1.25), (-0.65, -0.46, 1.07, 1.25)):
        cz += _kieszen_klapa(S, T, x0, x1, y0, y1, hk, nu=3 if max(abs(x0), abs(x1)) > 0.6 else 2,
                             guzik=None if abs(x1) > 0.6 or abs(x0) > 0.6 else "m")   # zewnętrzne kieszenie bez guzika (zakręt tułowia)
    # skośne kieszenie na zamek: szara kreska na ciemnym pasku, suwak z uchwytem przy środku
    for zn in (1, -1):
        pts = []
        for x in np.linspace(0.16, 0.5, 5):
            y = 1.295 + 0.07 * (x - 0.16) / 0.34
            pts.append((T.s_z_x(zn * x, y), y))
        cz.append(sciezka(S, T, pts, G + 0.004, 0.026, "ad", segm=5, ile=6, stala=False))
        cz.append(sciezka(S, T, pts, G + 0.016, 0.012, "m", segm=4, ile=6, stala=False))
        cz.append(walec_na(S, T, pts[0][0], pts[0][1] - 0.02, G + 0.012, 0.022, 0.05, "md", segm=6))
    # zamek błyskawiczny: taśma w szczelinie, zęby po obu stronach, suwak z uchwytem
    cz.append(plat(S, T, *prostokat(-0.03, 0.03, 0.945, 1.5, 2), G - 0.03, 0.03,
                   lambda s, y, u, v, r: "c", nu=3, nv=4, subsurf=0))
    for zn in (1, -1):
        cz.append(sciezka(S, T, [(zn * 0.021, 0.95), (zn * 0.021, 1.2), (zn * 0.021, 1.49)], G + 0.006, 0.012, "m",
                          segm=4, ile=6))
    P, X, Y, N = _uklad(T, 0.0, 1.455)
    c = P + N * (G - 0.012)
    cz.append(plytka(S, c, X, Y, N, 0.1, 0.115, 0.05, "mj", "m"))
    cz.append(KN.rama(S, c - Y * 0.14 + N * 0.012, X, Y, N, 0.07, 0.17, 0.02, 0.026, "m", "md"))
    # plecy: szew środkowy i karczek
    cz.append(sciezka(S, T, [(1.0, 1.74), (1.0, 1.35), (1.0, 0.95)], G * 1.04, 0.011, "ad", segm=5, ile=6))
    cz.append(sciezka(S, T, [(0.72, 1.6), (0.86, 1.575), (1.0, 1.57), (1.14, 1.575), (1.28, 1.6)], G * 1.04, 0.011,
                      "ad", segm=5, ile=7))
    prz = ZB.WE.rzecz("klata", "Kamizelka Wędkarska w Gwiazdki", "Starry Fishing Vest", (320, 30, 530, 250),
                      {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz, zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF_WE)
    return prz


KN.KLATY["bagno_wedkarz"] = wedkarz_klata


# =========================================================================== wspólne: kępy, bąble, spirale
def _po_lamanej(pkt, krok):
    """Punkty (s, y) co `krok` studa wzdłuż łamanej (metryka s·K_S, y)."""
    P = np.array(pkt, float)
    d = np.hypot(np.diff(P[:, 0]) * KN.K_S, np.diff(P[:, 1]))
    L = np.concatenate([[0.0], np.cumsum(d)])
    n = max(2, int(round(L[-1] / krok)) + 1)
    t = np.linspace(0.0, L[-1], n)
    return [(float(np.interp(x, L, P[:, 0])), float(np.interp(x, L, P[:, 1]))) for x in t]


def _rot_normalna(N):
    return (round(math.degrees(math.atan2(math.hypot(N[0], N[2]), N[1])), 3),
            round(math.degrees(math.atan2(N[0], N[2])), 3), 0.0)


def kepa(S, T, s, y, h, r, ton, plask=0.62, segm=6, n=4, jasny=None, **kw):
    """Spłaszczona kępa (mech, bąbel) leżąca na powierzchni T w (s, y) na odsunięciu h; jasny = ton wierzchu."""
    P, N = T.punkt_i_normalna(float(s), float(y))
    c = P + N * (h + r * plask * 0.55)
    tt = [{"ny": [0.45, 1.0], "ton": jasny}] if jasny else []
    return kula(S, tuple(np.round(c, 4)), r, ton, skala=(1.0, plask, 0.85), rot=_rot_normalna(N), segm=segm, n=n,
                tony=tt, **kw)


def spirala(S, T, s0, y0, r, ton, h, zwoje=1.4, start=0.0, kier=1, ile=10, grub=0.011, rozmiar_s=None):
    """Spirala (zawijas haftu): od środka (s0, y0) na zewnątrz, promień r studa, na odsunięciu h."""
    pts = []
    for k in range(ile + 1):
        t = k / float(ile)
        a = math.radians(start) + kier * 2.0 * math.pi * zwoje * t
        rho = r * (0.18 + 0.82 * t)
        pts.append((s0 + rho * math.cos(a) / KN.K_S, y0 + rho * math.sin(a)))
    return sciezka(S, T, pts, h, grub, ton, segm=4, ile=ile + 2, stala=False)


def pierscien(S, X0, y, rr, ton, r=0.013, ile=20, z0=0.0):
    """Zamknięty pierścień (lamówka mankietu) wokół rękawa o osi x = X0."""
    pts = [(X0 + rr * math.cos(2 * math.pi * i / ile), y, z0 + rr * math.sin(2 * math.pi * i / ile))
           for i in range(ile + 1)]
    return loft(S, [tuple(np.round(p, 4)) for p in pts], r, r, ton, segm=4, kopula=0.6, ile=ile + 1,
                bez_decymacji=True)


# =========================================================================== ZARODNIKARZ — Szata z Mchu
# Ikona (bagno_3_mag.jpg, pole 305,295–550,550): jasnozielony płaszcz-szata z mchu, rękawy ¾ rozszerzone, ciemne wnętrze w
# rozcięciu przodu; gruby, kudłaty kołnierz z mchu rozlewa się po barkach i schodzi wąskim pasem mchu po obu brzegach
# rozcięcia aż do dołu; mech także na mankietach (grube kępy), dwie kępy na biodrach i poszarpany mszysty rąbek u dołu.
PF_ZA = {"m": "4C7A1F", "mj": "86B83E", "mz": "34581A"}      # mech ciemniejszy niż płaszcz (jak na ikonie)


def _ton_zar(s, y, u, v, rola):
    return "ad" if rola != "zew" or u < 0.04 or u > 0.96 or v < 0.04 else "a"


def _rurka(S, T, pkt, krok, h, r0, r1, ton="m", jasny="mj", fala=0.18, okres=2.6, segm=8, zn=1, gestosc=2.4, faza=0.0):
    """Zwinięty pas mchu (jeden gładki loft) wzdłuż łamanej (s, y) na T: promień r0 → r1 z łagodnie falistym
    zarysem (sinus o amplitudzie `fala`, `okres` punktów co `krok` studa), jasny wierzch."""
    pts = _po_lamanej(pkt, krok)
    n = len(pts)
    rr = [round((r0 + (r1 - r0) * i / max(1, n - 1)) * (1.0 + fala * math.sin(2.0 * math.pi * i / okres + faza)), 4)
          for i in range(n)]
    P3 = [T.p(zn * s_, y_, h) for s_, y_ in pts]
    return loft(S, P3, rr, rr, ton, segm=segm, kopula=0.8, ile=max(n + 2, int(n * gestosc)),
                tony=[{"ny": [0.4, 1.0], "ton": jasny}] if jasny else [])


def _pierscien_rurka(S, X0, y, rr, r0, ton="m", jasny="mj", ile=24, fala=0.18, fal=6, segm=7):
    """Zamknięty zwinięty pas (mszysty mankiet) wokół rękawa o osi x = X0, zarys falisty (`fal` fal na obwodzie)."""
    pts, rad = [], []
    for i in range(ile + 1):
        a = 2.0 * math.pi * (i % ile) / ile
        pts.append((round(X0 + rr * math.cos(a), 4), round(y, 4), round(rr * math.sin(a), 4)))
        rad.append(round(r0 * (1.0 + fala * math.sin(fal * a)), 4))
    return loft(S, pts, rad, rad, ton, segm=segm, kopula=0.8, ile=ile + 1,
                tony=[{"ny": [0.4, 1.0], "ton": jasny}] if jasny else [])


def zarodnikarz_klata():
    ZB = _zb()
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    T, TS, G = T_KA, T_SD, 0.062
    sa = lambda y: 0.045 + 0.03 * float(np.clip((0.9 - y) / 0.48, 0.0, 1.0))
    ton_s = lambda s, y, u, v, r: "ad" if r != "zew" else "a"
    lewa = [(0.045, 0.955), (0.05, 1.3), (0.08, 1.55), (0.15, 1.83)]
    dol_p = [(0.045, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    cz = [podszewka(S, T, "c", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += poly_szaty(S, SD, T, TS, G, _ton_zar, ton_s, lewa, dol_p, dol_t, ygor=1.83, sV=0.15, sa=sa, gs=0.05,
                     nu=7, nv=8, nut=10, nvt=6, nus=20, nvs=6)
    h = G + 0.002
    # mszysty kołnierz = jeden zwinięty pas (gładki profil o falistym zarysie): od brzegu rozcięcia przez dekolt na bark,
    # grubnieje ku szyi (ikona: szeroki, równy mech wzdłuż brzegów rozcięcia) + pas po karku
    for zn in (1, -1):
        cz.append(_rurka(S, T, [(0.056, 0.985), (0.058, 1.25), (0.088, 1.55), (0.15, 1.83), (0.21, 1.845),
                                (0.27, 1.845), (0.33, 1.8)], 0.17, h, 0.08, 0.125, zn=zn, faza=0.6 * zn))
    cz.append(_rurka(S, T, [(0.7, 1.8), (0.85, 1.775), (1.0, 1.77), (1.15, 1.775), (1.3, 1.8)], 0.2, h, 0.11, 0.11))
    # poły: pas mchu przy rozcięciu i zwinięty mszysty rąbek wokół dołu
    hs = 0.05 + 0.002
    for zn in (1, -1):
        cz.append(_rurka(SD, TS, [(0.075, 0.99), (0.088, 0.8), (0.1, 0.62), (0.112, 0.48)], 0.2, hs, 0.085, 0.075,
                         zn=zn, faza=0.6 * zn))
    cz.append(_rurka(SD, TS, [(0.1, 0.45), (0.5, 0.445), (1.0, 0.44), (1.5, 0.445), (1.9, 0.45)], 0.26, hs - 0.01,
                     0.09, 0.09, fala=0.2, okres=2.4, gestosc=1.7))
    # rękawy ¾: górny, dolny dzwon z mszystym mankietem (zwinięty pas wokół)
    cz += SZ.rekaw_gora(SRG, "a", "aj", "ad")
    cz += rekaw_dzwon(SR, 0.875, "a", "aj", "ad", "m", r=(0.3, 0.315, 0.35, 0.405, 0.42), r_man=0.445,
                      y_man=(1.105, 1.04))
    cz.append(_pierscien_rurka(SR, 0.875, 1.08, 0.45, 0.115))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3700}, SD: {"kosc": "LowerTorso", "budzet": 1350},
              SR: {"kosc": "LeftLowerArm", "budzet": 650, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 300, "para": "x"}}
    prz = ZB.ZA.rzecz("klata", "Szata z Mchu", "Moss Robe", (305, 295, 550, 550), siatki, cz, **ZB.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_ZA)
    return prz


KN.KLATY["bagno_zarodnikarz"] = zarodnikarz_klata


# =========================================================================== ŚWIETLIKARZ — Peleryna Nocnego Łowcy
# Ikona (bagno_3_mag.jpg, pole 310,580–550,825): granatowa peleryna w złote gwiazdki; gruby zwinięty kaptur wokół szyi
# (w środku ciemny), pod nim złota spinka — dwie gwiazdy połączone złotym łukiem; peleryna opada na ramiona (bez rękawów),
# z przodu rozchyla się w odwrócone V (w środku ciemnogranatowa podszewka) i rozszerza ku dołowi, kończąc faliście;
# gwiazdki rozsypane po całej powierzchni. Z tyłu — szablon Plaszcz (fałdy, kołysze się w ruchu).
PF_SW = {}


def _ton_sw(s, y, u, v, rola):
    if rola == "wew":
        return "ad"
    if rola == "rant":
        return "ad"
    if u < 0.04 or u > 0.96 or v < 0.04:
        return "ad"                                           # lamówka brzegu
    a = abs(((s + 1.0) % 2.0) - 1.0)
    return "aj" if (a > 0.46 and a < 0.54) else "a"


def swietlikarz_klata():
    ZB = _zb()
    S, SD, SRG = "Szata", "Szata_Dol", "Rekaw_Gora"        # „Szata”: szew z narzutką i dołem to pary zamierzone
    T, TS, G = T_KA, T_SD, 0.05
    P = SZ.Plaszcz(ton="a", jasny="aj", rant="ad", naprzemian=("a", "ad"), fala=0.07)
    lewa = [(0.14, 0.955), (0.085, 1.3), (0.035, 1.5), (0.012, 1.6), (0.012, 1.76), (0.05, 1.83)]
    dol_p = [(0.14, 0.955), (0.25, 0.955), (0.37, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    cz = [podszewka(S, T, "ad", "c", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += kamizelka(S, T, _ton_sw, (grub_kam(G, cienko=0.03, poduszka=0.0),) * 2, lewa, dol_p, dol_t, ygor=1.83,
                    sV=0.05, nu=6, nv=8, nut=8, nvt=5)
    h = G + 0.004
    # gruby zwinięty kaptur: wałek wzdłuż dekoltu i po karku (w środku ciemny), jasny wierzch
    rol = sciezka(S, T, [(0.012, 1.66), (0.03, 1.73), (0.075, 1.79), (0.14, 1.83), (0.21, 1.845), (0.28, 1.84),
                         (0.325, 1.805)], h + 0.012, 0.085, "a", segm=8, ile=14, stala=False,
                  tony=[{"ny": [-1.0, -0.3], "ton": "ad"}, {"ny": [0.55, 1.0], "ton": "aj"}])
    cz += [rol, lustro(rol)]
    cz.append(sciezka(S, T, [(0.7, 1.8), (0.85, 1.775), (1.0, 1.77), (1.15, 1.775), (1.3, 1.8)], h + 0.012, 0.1, "a",
                      segm=8, ile=10, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "ad"}, {"ny": [0.55, 1.0], "ton": "aj"}]))
    cz.append(SZ.zwoj_kaptura(S, "a", "aj", y=1.76, r=(0.19, 0.16)))
    # spinka: dwie złote gwiazdy połączone łukiem (pod kapturem, na środku piersi)
    ys_ = 1.6
    for zn in (1, -1):
        cz.append(gwiazda_na(S, T, zn * T.s_z_x(0.2, ys_), ys_, h + 0.026, 0.075, 0.026, "y", "g", obrot=zn * 8))
    P_, X_, Y_, N_ = _uklad(T, 0.0, ys_)
    cz.append(petla(S, P_ + N_ * (h + 0.04) + Y_ * 0.02, X_, Y_, N_, 0.2, 0.1, 0, "g", r=0.02, ile=12, kat0=190,
                    kat1=350))
    # gwiazdki rozsypane po przodzie i plecach
    for x, y, r in ((0.42, 1.42, 0.065), (0.55, 1.22, 0.06), (0.36, 1.08, 0.07), (0.62, 1.05, 0.05), (-0.45, 1.46, 0.06),
                    (-0.36, 1.24, 0.07), (-0.58, 1.1, 0.055), (-0.28, 1.05, 0.05), (0.3, 1.62, 0.05), (-0.3, 1.68, 0.045)):
        cz.append(gwiazda_na(S, T, T.s_z_x(x, y), y, h, r, 0.02, "y", "yj" if r > 0.06 else "g", obrot=x * 70))
    # poły pod pasem: przód, rozchylony w odwrócone V, falisty brzeg; w szczelinie ciemna podszewka
    sa = lambda y: 0.14 + 0.12 * float(np.clip((0.99 - y) / 0.56, 0.0, 1.0))
    yd = 0.43
    hem = [(sa(yd) + 0.0389 * k, yd + (0.035 if k % 2 else 0.0)) for k in range(0, 13)]
    sk = hem[-1][0]
    hem[-1] = (sk, yd)
    ysl = list(np.linspace(yd, 0.99, 6))
    pola = plat(SD, TS, hem, [(sa(0.99), 0.99), (sk, 0.99)], [(sa(y), y) for y in ysl], [(sk, y) for y in ysl], 0.0, 0.045,
                lambda s, y, u, v, r: "ad" if r != "zew" else ("aj" if v < 0.1 else "a"), nu=25, nv=5, subsurf=0,
                brzeg=0.05)
    cz += [pola, lustro_siatki(pola)]
    cz.append(plat(SD, TS, *prostokat(-0.34, 0.34, 0.45, 0.89, 3), -0.012, 0.03, lambda s, y, u, v, r: "ad", nu=4, nv=4,
                   subsurf=0))
    for x, y, r in ((0.55, 0.78, 0.065), (0.62, 0.55, 0.05), (-0.5, 0.64, 0.06), (-0.6, 0.85, 0.05)):
        cz.append(gwiazda_na(SD, TS, TS.s_z_x(x, y), y, 0.045, r, 0.02, "y", "g", obrot=x * 50))
    # narzutka na ramieniu (kość ramienia): peleryna opada na ramię; gwiazdka z przodu
    X0 = 0.86
    cz.append(loft(SRG, [(X0, 1.9, 0), (X0, 1.8, 0), (X0, 1.6, 0), (X0, 1.4, 0)], [0.3, 0.34, 0.35, 0.38],
                   [0.3, 0.34, 0.35, 0.38], "a", n=2.8, segm=18, kopula=0.45, ile=9,
                   tony=[{"ny": [-1.0, -0.5], "ton": "ad"}, {"ny": [0.5, 1.0], "ton": "aj"}]))
    cz.append(gwiazda_xy(SRG, (X0, 1.66, 0.35), 0.065, "y", "g"))
    cz.append(gwiazda_xy(SRG, (X0 + 0.2, 1.5, 0.3), 0.05, "y", "g", N=(0.6, 0.0, 0.8)))
    # tył: fałdy peleryny z gwiazdkami (szablon Plaszcz — kołysze się w ruchu)
    cz += P.czesci()
    for i, t in ((0, 0.34), (1, 0.66), (1, 0.16), (2, 0.42), (3, 0.24), (3, 0.72), (4, 0.4), (5, 0.18), (5, 0.62),
                 (6, 0.36), (2, 0.86), (4, 0.88)):
        k = P._kat(i)
        c = np.array(P.punkt(i, t, 0.0))
        cz.append(gwiazda(P.siatka(t), c, np.array([math.cos(k), 0.0, math.sin(k)]), np.array([0.0, 1.0, 0.0]),
                          np.array([math.sin(k), 0.0, -math.cos(k)]), 0.06, 0.02, "y", "g"))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3000}, SD: {"kosc": "LowerTorso", "budzet": 1100},
              SRG: {"kosc": "LeftUpperArm", "budzet": 450, "para": "x"}, **P.siatki(budzet=(900, 1000))}
    prz = ZB.SW.rzecz("klata", "Peleryna Nocnego Łowcy", "Night Hunter's Cape", (310, 580, 550, 825), siatki, cz,
                      **ZB.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_SW)
    return prz


KN.KLATY["bagno_swietlikarz"] = swietlikarz_klata


# =========================================================================== SZATY BULGOTNIKA — Szata w Bąble (epicka)
# Ikona (bagno_3_mag.jpg, pole 300,855–560,1110): turkusowa szata we wzór jaśniejszych, falistych bąbli; szeroki złoty
# kołnierz-karczek ze zdobieniami (zawijasy), schodzący od barków w głęboki dekolt V (w środku ciemny turkus); dwa złote
# pasy z haftem po obu brzegach rozcięcia aż do dołu; szerokie rękawy ¾ rozszerzone ze złotym, haftowanym mankietem;
# złoty rąbek u dołu. Epicka: dużo złotych ozdób i bąbli w 3D.
PF_BU = {}


def _ton_bu(s, y, u, v, rola):
    return "ad" if rola != "zew" or u < 0.04 or u > 0.96 or v < 0.04 else "a"


def _bab(S, T, s, y, h, r, ton="aj", jasny="gj", plask=0.5, segm=7, n=4):
    return kepa(S, T, s, y, h, r, ton, plask=plask, segm=segm, n=n, jasny=jasny)


def bulgotnik_klata():
    import random
    ZB = _zb()
    rng = random.Random(5)
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    T, TS, G = T_KA, T_SD, 0.06
    sa = lambda y: 0.035 + 0.025 * float(np.clip((0.9 - y) / 0.48, 0.0, 1.0))
    ton_s = lambda s, y, u, v, r: "ad" if r != "zew" else "a"
    lewa = [(0.035, 0.955), (0.036, 1.3), (0.055, 1.5), (0.09, 1.65), (0.13, 1.83)]
    dol_p = [(0.035, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    cz = [podszewka(S, T, "td", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += poly_szaty(S, SD, T, TS, G, _ton_bu, ton_s, lewa, dol_p, dol_t, ygor=1.83, sV=0.13, sa=sa, gs=0.05,
                     nu=6, nv=8, nut=9, nvt=6, nus=22, nvs=6)
    hz = G - 0.004
    top = hz + 0.05
    zl = lambda s, y, u, v, r: "zd" if r != "zew" else ("zj" if (u < 0.1 or u > 0.9 or v < 0.1 or v > 0.9) else "z")
    # 1) złoty kołnierz-karczek od szyi na barki, od dekoltu V po skosie ku ramieniu (lewa połowa + lustro)
    yok = plat(S, T, [(0.035, 1.4), (0.2, 1.5), (0.345, 1.62)], [(0.13, 1.83), (0.22, 1.845), (0.3, 1.83), (0.345, 1.8)],
               [(0.035, 1.4), (0.07, 1.6), (0.13, 1.83)], [(0.345, 1.62), (0.345, 1.8)], hz, 0.05, zl, nu=6, nv=5,
               subsurf=1, brzeg=0.1)
    cz += [yok, lustro_siatki(yok)]
    for zn in (1, -1):
        cz.append(spirala(S, T, zn * 0.2, 1.72, 0.1, "zd", top + 0.004, zwoje=1.5, start=20, kier=zn))
        cz.append(spirala(S, T, zn * 0.12, 1.55, 0.08, "zd", top + 0.004, zwoje=1.4, start=200, kier=-zn))
        cz.append(spirala(S, T, zn * 0.29, 1.65, 0.065, "zd", top + 0.004, zwoje=1.3, start=90, kier=zn))
        cz.append(sciezka(S, T, [(zn * 0.04, 1.41), (zn * 0.2, 1.505), (zn * 0.34, 1.625)], top + 0.004, 0.016, "zj",
                          segm=5, ile=8, stala=False))
        cz.append(sciezka(S, T, [(zn * 0.075, 1.6), (zn * 0.1, 1.72), (zn * 0.135, 1.835)], top + 0.004, 0.016, "zj",
                          segm=5, ile=6, stala=False))
    # tył: złoty karczek przez plecy
    cz.append(plat(S, T, [(0.7, 1.62), (0.85, 1.58), (1.0, 1.57), (1.15, 1.58), (1.3, 1.62)],
                   [(0.66, 1.8), (0.85, 1.775), (1.0, 1.77), (1.15, 1.775), (1.34, 1.8)], [(0.7, 1.62), (0.66, 1.8)],
                   [(1.3, 1.62), (1.34, 1.8)], hz, 0.05, zl, nu=9, nv=3, subsurf=1, brzeg=0.1))
    cz.append(spirala(S, T, 1.0, 1.69, 0.1, "zd", top + 0.004, zwoje=1.5, start=0, kier=1))
    cz.append(spirala(S, T, 0.84, 1.69, 0.07, "zd", top + 0.004, zwoje=1.3, start=180, kier=-1))
    cz.append(spirala(S, T, 1.16, 1.69, 0.07, "zd", top + 0.004, zwoje=1.3, start=0, kier=1))
    # 2) złote pasy z haftem po brzegach rozcięcia (przód szaty i poły), złoty rąbek wokół dołu
    pas = plat(S, T, [(0.035, 0.955), (0.105, 0.955)], [(0.035, 1.4), (0.105, 1.46)], [(0.035, 0.955), (0.035, 1.4)],
               [(0.105, 0.955), (0.105, 1.46)], hz, 0.04, zl, nu=2, nv=4, subsurf=1, brzeg=0.12)
    cz += [pas, lustro_siatki(pas)]
    ysl = list(np.linspace(0.42, 0.99, 7))
    pp = plat(SD, TS, [(sa(0.42), 0.42), (sa(0.42) + 0.075, 0.42)], [(sa(0.99), 0.99), (sa(0.99) + 0.075, 0.99)],
              [(sa(y), y) for y in ysl], [(sa(y) + 0.075, y) for y in ysl], 0.05 - 0.004, 0.035, zl, nu=2, nv=4, subsurf=1,
              brzeg=0.12)
    cz += [pp, lustro_siatki(pp)]
    for zn in (1, -1):
        cz.append(sciezka(S, T, [(zn * (0.07 + 0.014 * math.sin(k * 1.5)), 0.98 + 0.04 * k) for k in range(11)],
                          G + 0.04 + 0.004, 0.009, "zd", segm=4, ile=14, stala=False))
        cz.append(sciezka(SD, TS, [(zn * (sa(y) + 0.037 + 0.012 * math.sin(k * 1.5)), y)
                                   for k, y in enumerate(np.linspace(0.46, 0.98, 12))], 0.05 + 0.03, 0.009, "zd",
                          segm=4, ile=14, stala=False))
    hem = plat(SD, TS, [(sa(0.42), 0.42), (0.5, 0.42), (1.0, 0.42), (1.5, 0.42), (2 - sa(0.42), 0.42)],
               [(sa(0.42), 0.53), (0.5, 0.53), (1.0, 0.53), (1.5, 0.53), (2 - sa(0.42), 0.53)],
               [(sa(0.42), 0.42), (sa(0.42), 0.53)], [(2 - sa(0.42), 0.42), (2 - sa(0.42), 0.53)], 0.05 - 0.004, 0.04,
               zl, nu=20, nv=3, subsurf=0, brzeg=0.05)
    cz.append(hem)
    cz.append(sciezka(SD, TS, [(0.1 + 0.06 * k, 0.475 + 0.02 * math.sin(k * 1.3)) for k in range(31)], 0.05 + 0.036, 0.011,
                      "zd", segm=4, ile=34, stala=False))
    # 3) bąble: duże jaśniejsze plamy-kopuły (płaskie) z małymi bąblami na wierzchu — wzór z ikony
    hb = G + 0.002
    for s_, y_, r_ in ((0.22, 1.2, 0.15), (0.38, 1.0, 0.1), (-0.22, 1.3, 0.12), (-0.38, 1.08, 0.16), (0.85, 1.35, 0.17),
                       (1.22, 1.15, 0.15), (1.0, 1.0, 0.1), (0.7, 1.55, 0.07)):
        cz.append(_bab(S, T, s_, y_, hb, r_, plask=0.32, segm=8, jasny=None))
    for s_, y_, r_ in ((0.2, 1.22, 0.045), (0.26, 1.15, 0.03), (-0.2, 1.32, 0.04), (-0.4, 1.1, 0.05), (-0.34, 1.04, 0.03),
                       (0.88, 1.4, 0.05), (1.2, 1.17, 0.045), (0.34, 1.35, 0.04), (-0.12, 1.1, 0.03), (1.0, 1.06, 0.035)):
        cz.append(_bab(S, T, s_, y_, hb + 0.045, r_, ton="g", jasny="b", plask=0.85, segm=6, n=3))
    for s_, y_, r_ in ((0.25, 0.8, 0.16), (-0.3, 0.7, 0.14), (0.5, 0.58, 0.1), (1.05, 0.75, 0.16), (1.5, 0.65, 0.1)):
        cz.append(_bab(SD, TS, s_, y_, 0.05, r_, plask=0.32, segm=8, jasny=None))
    for s_, y_, r_ in ((0.23, 0.82, 0.05), (-0.31, 0.72, 0.04), (1.05, 0.77, 0.05), (0.52, 0.6, 0.03)):
        cz.append(_bab(SD, TS, s_, y_, 0.09, r_, ton="g", jasny="b", plask=0.85, segm=6, n=3))
    # 4) rękawy ¾: górny, dolny dzwon ze złotym mankietem, hafty na mankiecie
    cz += SZ.rekaw_gora(SRG, "a", "aj", "ad")
    cz += rekaw_dzwon(SR, 0.875, "a", "aj", "ad", "z", r=(0.3, 0.315, 0.35, 0.405, 0.42), r_man=0.445, y_man=(1.105, 1.04))
    cz.append(pierscien(SR, 0.875, 1.12, 0.449, "zj", r=0.014, ile=18))
    cz.append(pierscien(SR, 0.875, 1.05, 0.451, "zd", r=0.012, ile=18))
    for a_, y_, r_ in ((70, 1.3, 0.085), (115, 1.18, 0.06), (35, 1.2, 0.045)):
        a = math.radians(a_)
        cz.append(kula(SR, (0.875 + 0.37 * math.cos(a), y_, 0.37 * math.sin(a)), r_, "aj", skala=(1.0, 0.9, 1.0), segm=7,
                       n=4, tony=[{"ny": [0.45, 1.0], "ton": "gj"}]))
    cz.append(kula(SRG, (0.86 + 0.34 * math.cos(math.radians(75)), 1.6, 0.34 * math.sin(math.radians(75))), 0.08, "aj",
                   skala=(1.0, 0.9, 1.0), segm=7, n=4, tony=[{"ny": [0.45, 1.0], "ton": "gj"}]))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3300}, SD: {"kosc": "LowerTorso", "budzet": 1400},
              SR: {"kosc": "LeftLowerArm", "budzet": 700, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 350, "para": "x"}}
    prz = ZB.BU.rzecz("klata", "Szata w Bąble", "Bubble Robe", (300, 855, 560, 1110), siatki, cz, **ZB.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_BU)
    return prz


KN.KLATY["bagno_bulgotnik"] = bulgotnik_klata


# =========================================================================== plansza zbiorcza czterech klat
ZESTAWY_BAGNO_MAG = ("bagno_wedkarz", "bagno_zarodnikarz", "bagno_swietlikarz", "bagno_bulgotnik")


def zbiorcza_bagno_mag(zestawy=None, nazwa="_zbiorcza_bagno_mag", K=300):
    """Plansza zbiorcza: w wierszu ikona | stary kot | nowy kot przód | nowy kot w ataku | nowa klata 3/4."""
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    zestawy = list(zestawy or ZESTAWY_BAGNO_MAG)
    f_tyt, f_op, f_mal = BG._czcionki()
    W = 20 + 5 * (K + 10) + 10
    H = 80 + len(zestawy) * (K + 44) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), "Klaty zbroi Maga z Bagna od nowa (D-251): ikona | stary | nowy kot przód | nowy kot w ataku | "
                     "nowa klata", font=f_tyt, fill=(30, 30, 40))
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
            zbiorcza_bagno_mag([a for a in sys.argv[2:] if not a.startswith("--")] or None)
