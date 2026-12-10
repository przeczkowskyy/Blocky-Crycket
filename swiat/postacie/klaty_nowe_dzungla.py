# -*- coding: utf-8 -*-
"""KLATY NOWE — DŻUNGLA: Wojownik (3) i Zwiadowca (3), klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 10.12.2026).
Status: propozycja — seria po pilocie przyjętym przez Karola; do przeglądu, bez wdrożenia do gry.

Zestawy (stare klaty: zbroje_gladkie_dzungla.py, interfejs `Zestaw.rzecz("klata", …)` bez zmian; ikony: arkusze
dzungla_1_wojownik.jpg i dzungla_2_zwiadowca.jpg, pola ikon z zestawów Pawła):
  dzungla_ananas      Zbroja z Łusek Ananasa          — złote łuski-dachówki w rzędach z „oczkiem”, kępy łusek na barkach
  dzungla_pirat       Kamizelka w Pióra               — brązowa kamizelka, złota lamówka, tęczowe pióra rzędami na połach
  dzungla_turysta     Koszula w Ananasy pod Kamizelką — turkusowa koszula w ananasy (kołnierz, guziki, krótki rękaw)
                                                        pod khaki kamizelką z czterema kieszeniami z klapką
  dzungla_banan       Kurtka z Liści Bananowca        — liście zielone i suche, stojący kołnierz, sznurek na krzyż,
                                                        liście sterczące z barków, poszarpany dół z liści
  dzungla_papuga      Pierzasta Peleryna              — czerwony kołnierz, rzędy tęczowych piór na piersi i ramionach,
                                                        rozcięcie z przodu, z tyłu peleryna (szablon Plaszcz) w pióra
  dzungla_poszukiwacz Kamizelka z Kieszeniami na Mapy — khaki kamizelka, listwa z dwiema klamrami, kółko D, kieszeń
                                                        z mapami, pas z sakwami i zwojami map

Wspólne: tułów jak w pilocie (KN.T_FL), pas Pawła y 0,665–0,875, dół klaty z przodu ≥ 0,935, głowa kota zasłania
wszystko nad y 1,85 (nic nad barkami), ramię wychodzi z barku na x ≈ 0,56–0,86. Odwzorowanie ikony jak w Lesie:
y ≈ 1,90 − 1,0·v (v 0 = góra rysunku), strona +X kota (s > 0) to PRAWA strona rysunku.

    python -B swiat/postacie/klaty_nowe.py buduj dzungla_ananas     # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_dzungla.py zbiorcza          # plansza zbiorcza sześciu klat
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
from swiat.postacie import klaty_nowe_bagno as KB  # noqa: E402  (pomocniki serii Bagna; plik tylko czytany)
from swiat.postacie import klaty_nowe_las as LS  # noqa: E402
from swiat.postacie import klaty_nowe_las_wojownik as LW  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

plat, lustro_siatki, prostokat, elipsa_sy = KN.plat, KN.lustro_siatki, KN.prostokat, KN.elipsa_sy
walec_obly, sciezka, rama = KN.walec_obly, KN.sciezka, KN.rama
loft, kula, stozek, lustro = KN.loft, KN.kula, KN.stozek, KN.lustro
T = KN.T_FL
K_S = KN.K_S
kat_s = KB.kat_s


def _zb():
    """Zestawy Pawła z Dżungli (leniwie, jak w pilocie)."""
    return __import__("swiat.postacie.zbroje_gladkie_dzungla", fromlist=["AN"])


# =========================================================================== wspólne pomocniki
def _szyja_pts(szyja):
    return [(-s, y) for s, y in reversed(szyja[1:])] + [szyja[0]] + list(szyja[1:])


def luska(S, sc, yt, w, hg, h0, lift, gr_e, gr_c, ton, jasny, ciemny, rant, spod=None, n_luk=6, szpic=0.0,
          srodek=0.55, obwodka=None, TT=None, pierscien=0.7):
    """Łuska-dachówka na tułowiu (zamknięta bryła, ok. 52 trójkąty): górny brzeg prosty na wysokości yt wokół s = sc,
    boki w dół, dół półokrągły (szpic > 0 — zaostrzony jak pióro), szerokość w i wysokość hg w studach. Górny brzeg
    leży h0 nad powierzchnią, dolny jest uniesiony o lift (rzędy zachodzą na siebie jak dachówki), grubość gr_e na
    brzegu i gr_c w środku (wypukłe „oczko”). Wierzch: pierścień-obwódka (ton `obwodka`, jak ciemny kontur z ikony)
    i wachlarz do środka, którego ściany ku górze mają ton `jasny`, ku dołowi `ciemny`. TT — powierzchnia (domyślnie T)."""
    TT = TT or T
    pts = [(-w / 2.0, 0.0)]
    for k in range(n_luk + 1):
        th = math.pi * (1.0 + k / float(n_luk))
        b = -0.42 * hg + 0.58 * hg * math.sin(th)
        if szpic and 0 < k < n_luk:
            b -= szpic * hg * math.sin(math.pi * k / n_luk) ** 4
        pts.append((w / 2.0 * math.cos(th), b))
    pts.append((w / 2.0, 0.0))
    ab = np.array(pts, float)
    hb = float(-ab[:, 1].min())
    cab = np.array([0.0, -srodek * hb])
    abm = cab + (ab - cab) * pierscien                     # pierścień środkowy (koniec obwódki)
    m = len(pts)

    def na_pow(q, h):
        P, N = TT.punkt_i_normalna(sc + q[:, 0] / K_S, yt + q[:, 1])
        return P + N * h[:, None]
    hh = h0 + lift * (-ab[:, 1] / hb)
    hm = h0 + lift * (-abm[:, 1] / hb)
    zew = na_pow(ab, hh + gr_e)
    wew = na_pow(ab, hh)
    mid = na_pow(abm, hm + gr_e + (gr_c - gr_e) * 0.62)
    c = na_pow(cab[None, :], np.array([h0 + lift * srodek + gr_c]))
    V = np.concatenate([zew, wew, mid, c])
    iM, iC = 2 * m, 3 * m
    F, Tn = [], []
    for k in range(m):
        k2 = (k + 1) % m
        gorny = k == m - 1                                  # odcinek górnego brzegu (TR → TL)
        F.append([k, k2, iM + k2, iM + k])
        Tn.append(ton if gorny else (obwodka or ciemny))
        nrm = np.cross(V[iM + k] - V[iC], V[iM + k2] - V[iC])
        nrm /= np.linalg.norm(nrm) + 1e-12
        F.append([iC, iM + k, iM + k2])
        Tn.append(jasny if nrm[1] > 0.3 else (ciemny if nrm[1] < -0.45 else ton))
        F.append([k, m + k, m + k2, k2])
        Tn.append(rant)
    F.append([m + k for k in range(m - 1, -1, -1)])
    Tn.append(spod or rant)
    return {"typ": "siatka", "siatka": S, "v": np.round(V, 4).tolist(), "f": F, "t": Tn, "subsurf": 0,
            "bez_decymacji": True}


def _miesci(sc, yt, hb, ws, margines=0.0, bok=0.42):
    """Czy łuska o środku sc (przód: s wokół 0, plecy: wokół 1) i połowie szerokości ws (w s) mieści się na płacie:
    poza pachą (LW._e_pachy) i z dala od boku (|s| ≤ bok — tam wisi ramię)."""
    d = abs(((sc + 1.0) % 2.0) - 1.0)
    d = min(d, 1.0 - d) if d > 0.5 else d
    for y in (yt, yt - 0.42 * hb, yt - 0.7 * hb):
        if d + ws * (1.0 if y > yt - 0.5 * hb else 0.8) > min(LW._e_pachy(y), bok) + margines:
            return False
    return True


# =========================================================================== ANANASOWY RYCERZ — Zbroja z Łusek Ananasa (Wojownik)
# Ikona (dzungla_1_wojownik.jpg, pole 355,292–544,480): złota zbroja bez rękawów z łusek ananasa — zaokrąglone łuski
# w rzędach w cegiełkę (każda z jaśniejszym „oczkiem” w środku i ciemnym obrysem), niższy rząd pod wyższym jak dachówki,
# dół zakończony falą łusek; szeroki dekolt i pachy z ciemnobrązowym wnętrzem; na barkach przy szyi kępy większych,
# wypukłych łusek (po kilka na bark). Odwzorowanie: ciemnozłota tunika pod spodem (cień między łuskami), łuski jako
# osobne dachówki (górny brzeg przy tunice, dolny uniesiony, wypukły środek), kępy łusek na pasku barku i na
# naramienniku (płyta z pierścieniami jak rzędy łusek + trzy wypukłe łuski).
def ananas_klata():
    zb = _zb()
    S, SN = "Klata", "Naramiennik"
    g = 0.045
    szyja = ((0.0, 1.69), (0.08, 1.725), (0.14, 1.78), (0.18, 1.825))
    ton_t = lambda s, y, u, v, r: "c" if r == "wew" else "ad"
    cz = [KB.spod_nizki(S, "c", "c")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=7, nv=4))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=7, nv=4))
    cz.append(sciezka(S, T, _szyja_pts(szyja), g + 0.004, 0.024, "ad", segm=5, ile=len(szyja) * 2 + 2, stala=False))
    cz += LW.lamowka_pach(S, g, "ad", 0.022, yg=1.825)
    # łuski: rzędy od dołu (niższe pod spodem), co drugi przesunięty o pół łuski
    W, HG = 0.36, 0.2
    ws = W / K_S
    rzedy = [1.15, 1.262, 1.374, 1.486, 1.598, 1.71]
    kw = dict(ton="a", jasny="aj", ciemny="ad", rant="ad", spod="c", obwodka="ad")
    for j, yt in enumerate(rzedy):
        k0 = 0.5 if (len(rzedy) - 1 - j) % 2 else 0.0
        h0 = g - 0.008 + 0.004 * j
        for srodek_s in (0.0, 1.0):                         # przód, plecy
            for k in np.arange(-4, 4.5, 1.0) + k0:
                sc = srodek_s + k * ws
                if _miesci(sc, yt, HG, ws / 2.0):
                    cz.append(luska(S, sc, yt, W, HG, h0, 0.045, 0.02, 0.065, **kw))
        # boki pod pachą: płaskie łuski (ramię wisi blisko)
        if yt < 1.37:
            for sc in (0.5, -0.5):
                cz.append(luska(S, sc, yt + 0.02, 0.3, HG, g - 0.008, 0.012, 0.012, 0.028, **kw))
    # kępy wypukłych łusek na pasku barku (przód i plecy), tuż przy szyi
    for zn in (1, -1):
        cz.append(luska(S, zn * 0.255, 1.822, 0.3, 0.2, g - 0.004, 0.03, 0.03, 0.1, **kw))
        cz.append(luska(S, 1.0 + zn * 0.24, 1.79, 0.3, 0.2, g - 0.004, 0.03, 0.03, 0.1, **kw))
    # naramiennik: płyta z pierścieniami jak rzędy łusek + kępa pięciu wypukłych łusek na wierzchu (ikona: barki
    # z guzłowatych łusek przy szyi)
    pts = [(0.58, 1.76), (0.84, 1.80), (1.08, 1.80), (1.3, 1.73), (1.46, 1.63)]   # (po podniesieniu 1. punktu)
    # wewnętrzny koniec płyty wysoki jak w Bagnie (niższy zostawiał róg klocka ramienia 0,014 na wierzchu),
    # drugi punkt niższy (szeroki hełm-ananas dotykał płyty w spoczynku)
    aa, bb = [0.34, 0.5, 0.52, 0.44, 0.24], [0.15, 0.165, 0.2, 0.18, 0.1]
    cz.append(KB.naram_plyta(SN, "a", "aj", "ad", "c", slojow=(0.3, 0.52, 0.74), b=[0.17] + bb[1:]))

    def wierzch(x, z):
        xs = [p[0] for p in pts]
        yc, a_, b_ = np.interp(x, xs, [p[1] for p in pts]), np.interp(x, xs, aa), np.interp(x, xs, bb)
        return float(yc + b_ * max(0.0, 1.0 - abs(z / a_) ** 2.6) ** (1 / 2.6))
    # (kępa odsunięta od głowy: guzy przy x 0,84 wchodziły w hełm i w łatę głowy goblina)
    for x, z, r in ((1.04, 0.2, 0.12), (1.04, -0.2, 0.12), (1.2, 0.0, 0.13), (1.2, 0.32, 0.1), (1.2, -0.32, 0.1),
                    (1.36, 0.15, 0.11), (1.36, -0.15, 0.11)):
        cz.append(kula(SN, (x, wierzch(x, z) - 0.03, z), r, "a", skala=(1.0, 0.62, 0.9), segm=10, n=6,
                       tony=[{"ny": [0.5, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.25], "ton": "ad"}], bez_decymacji=True))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4700}, SN: {"kosc": "LeftUpperArm", "budzet": 1150, "para": "y180"}}
    return zb.AN.rzecz("klata", "Zbroja z Łusek Ananasa", "Pineapple Scale Armor", (355, 292, 544, 480), siatki, cz,
                       zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


KN.KLATY["dzungla_ananas"] = ananas_klata


# =========================================================================== wspólne: pióra i liście jako płaskie płaty
TECZA = ("r", "o", "y", "g", "n", "f")
PF_TECZA = {"rj": "F0705E", "oj": "F8B060", "yj": "FBE38A", "gj": "8ED87A", "nj": "7CC6F0", "fj": "AE8AE6"}


def pioro(S, s0, y0, s1, y1, w, h0, lift, kolor, spod, gr=(0.012, 0.016), nu=3, nl=6, bok=0.0, jasny=False, nasada=1.6):
    """Płaskie pióro (albo liść) na tułowiu od nasady (s0, y0) do szpica (s1, y1), połowa szerokości w (studa),
    nasada h0 nad powierzchnią, szpic uniesiony o lift (rzędy zachodzą jak dachówki). Grubość gr[0] na brzegu
    i gr[0] + gr[1] na osi — grzbiet stosiny łamie światło na dwie połowy; jasny=True — ton koloru + „j”."""
    k = kolor + "j" if jasny else kolor

    def ton(s, y, u, v, r):
        return spod if r == "wew" else k

    def grub(S_, Y_, U_, V_):
        return gr[0] + gr[1] * (1.0 - np.abs(2.0 * np.asarray(U_, float) - 1.0))
    return KB.listek(S, (s0, y0), (s1, y1), w, lambda S_, Y_, U_, V_: h0 + lift * np.asarray(V_, float), grub, ton,
                     bok=bok, nu=nu, nl=nl, nasada=nasada)


def _kolor_teczy(t):
    return TECZA[int(min(5, max(0, math.floor(t * 6.0))))]


# =========================================================================== PAPUZI PIRAT — Kamizelka w Pióra (Wojownik)
# Ikona (dzungla_1_wojownik.jpg, pole 350,535–560,737): ciemnobrązowa kamizelka bez rękawów, rozchylona z przodu
# (w środku ciemny brąz, u dołu kropkowany), złota lamówka wokół dekoltu i w dół po brzegach poł; obie poły od barku
# do dołu pokryte rzędami płaskich tęczowych piór (szpicami w dół, z jaśniejszą stosiną): przy szyi czerwone
# i pomarańczowe, dalej żółte, zielone, niebieskie, na dole i na zewnątrz fioletowe; dół kamizelki postrzępiony
# szpicami piór. Odwzorowanie: brązowa tunika, złota lamówka, pióra jako płaskie płaty-soczewki w rzędach (wyższe
# leżą na niższych, szpic uniesiony), kolor po przekątnej od szyi w dół i na zewnątrz; z tyłu ten sam układ na
# połowach pleców (środek pleców brązowy, ze szwem).
PI_SZYJA = ((0.0, 1.6), (0.05, 1.69), (0.11, 1.77), (0.17, 1.825))


def _pirat_piora(S, srodek, g, d_kol=(0.1, 0.175, 0.25, 0.325, 0.4), rzedy=(1.80, 1.66, 1.52, 1.38, 1.245), L=0.3,
                 w=0.1, bok_d=0.5, szyja=True, nu=3, nl=6):
    """Pióra na obu połach (przód: srodek 0, plecy: srodek 1): rzędy od dołu, kolumny d od środka (co drugi rząd
    przesunięty o pół kolumny); przy boku (d = bok_d, pod pachą) płaskie pióra — ramię wisi blisko."""
    cz = []
    wS = w / K_S
    sy = [p[0] for p in PI_SZYJA], [p[1] for p in PI_SZYJA]
    for j, yt in reversed(list(enumerate(rzedy))):               # dolne rzędy najpierw (pod spodem)
        off = (d_kol[1] - d_kol[0]) / 2.0 if j % 2 else 0.0
        kolumny = [d + off for d in d_kol] + ([bok_d] if yt < 1.4 else [])
        for i, d in enumerate(kolumny):
            y1 = max(yt - L, 0.945)
            bok = d >= bok_d
            if not bok and not all(d + wS * 0.75 <= min(LW._e_pachy(yy), 0.47) for yy in (yt, (yt + y1) / 2, y1)):
                continue
            if szyja and yt > float(np.interp(d - wS * 0.8, *sy)) - 0.012:
                continue                                         # w dekolcie
            t = 0.6 * (1.8 - yt) / 0.555 + 0.4 * (d - 0.1) / 0.34
            kolor = _kolor_teczy(t)
            for zn in (1, -1):
                s0 = srodek + zn * d
                s1 = srodek + zn * (d + (0.0 if bok else 0.025))
                h0 = g - 0.006 + 0.006 * (len(rzedy) - 1 - j) + 0.002 * i
                cz.append(pioro(S, s0, yt, s1, y1, w * (0.85 if bok else 1.0), h0 - (0.012 if bok else 0.0),
                                0.016 if bok else 0.04, kolor, "kd", jasny=(i + j) % 3 == 1, nu=nu, nl=nl))
    return cz


def pirat_klata():
    zb = _zb()
    S = "Klata"
    g = 0.045
    szyja = PI_SZYJA
    ton_t = lambda s, y, u, v, r: "kd" if r == "wew" else ("kd" if (kat_s(s) < 0.06 and y < 1.3) else "k")
    cz = [KB.spod_nizki(S, "kd", "kd")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=7, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=7, nv=4))
    cz += LW.lamowka_pach(S, g, "kd", 0.02, yg=1.825)
    # złota lamówka: dekolt i w dół po brzegach poł (s ±0,06), wokół karku
    for zn in (1, -1):
        pts = [(zn * 0.062, 0.965), (zn * 0.062, 1.3), (zn * 0.06, 1.55)]
        cz.append(sciezka(S, T, pts + [(zn * s, y) for s, y in szyja[1:]], g + 0.004, 0.026, "z", segm=5, ile=14,
                          stala=False, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(sciezka(S, T, [(0.665, 1.8), (0.85, 1.765), (1.0, 1.75), (1.15, 1.765), (1.335, 1.8)], g + 0.004, 0.026,
                      "z", segm=5, ile=10, stala=False, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(sciezka(S, T, [(1.0, 1.72), (1.0, 1.3), (1.0, 0.96)], g + 0.004, 0.012, "kd", segm=4, ile=5))  # szew pleców
    # pióra: przód i plecy
    cz += _pirat_piora(S, 0.0, g)
    cz += _pirat_piora(S, 1.0, g, d_kol=(0.09, 0.2, 0.31, 0.42), rzedy=(1.75, 1.58, 1.41, 1.25), L=0.32, w=0.13,
                       szyja=False, nu=2, nl=5)
    prz = zb.PI.rzecz("klata", "Kamizelka w Pióra", "Feathered Vest", (350, 535, 560, 737),
                      {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz, zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF_TECZA)
    return prz


KN.KLATY["dzungla_pirat"] = pirat_klata


# =========================================================================== wspólne: kieszeń z klapką (tony do wyboru)
def kieszen(S, x0, x1, y0, y1, h, ton="k", rant="kd", klapa="kj", guzik="kd", gr=0.034, poz=0.5, nu=None,
            tyl=False, brzeg=0.17):
    """Kieszeń nakładana z klapką i guzikiem (jak w Bagnie, ale z tonami zestawu): x0, x1 w studach po przodzie
    (tyl=True — po plecach), y0–y1 wysokość, klapka na górnych 38%."""
    yc = 0.5 * (y0 + y1)
    s0, s1 = T.s_z_x(x0, yc, tyl=tyl), T.s_z_x(x1, yc, tyl=tyl)
    s0, s1 = min(s0, s1), max(s0, s1)
    nu = nu or (3 if max(abs(x0), abs(x1)) > 0.5 else 2)
    ton_k = lambda s, y, u, v, r: rant if r != "zew" else ton
    cz = [plat(S, T, *prostokat(s0, s1, y0, y1, 3), h, gr, ton_k, nu=nu, nv=2, subsurf=1, brzeg=brzeg)]
    yk = y0 + (y1 - y0) * 0.62
    ton_kl = lambda s, y, u, v, r: rant if r != "zew" else klapa
    cz.append(plat(S, T, *prostokat(s0 + 0.004, s1 - 0.004, yk, y1 + 0.012, 3), h + gr - 0.006, 0.028, ton_kl, nu=nu,
                   nv=2, subsurf=1, brzeg=0.2))
    if guzik:
        sm = s0 + poz * (s1 - s0)
        cz.append(LS.walec_na(S, T, sm, yk, h + gr + 0.012, 0.027, 0.03, guzik, jasny=guzik, segm=8))
    return cz


# =========================================================================== TURYSTA Z MACZETĄ — Koszula w Ananasy pod Kamizelką (Wojownik)
# Ikona (dzungla_1_wojownik.jpg, pole 330,40–570,255): turkusowa koszula hawajska w żółte ananasy z zielonymi
# czubkami — wykładany kołnierz, krótkie rękawy, listwa z białymi guzikami na środku, dół koszuli wystaje spod
# kamizelki; na niej rozpięta khaki kamizelka (brzegi rozchodzą się ku barkom), cztery kieszenie z klapką i guzikiem
# (dwie małe na piersi, dwie większe nisko), lamówki i przeszycia. Odwzorowanie: koszula jako tunika (tony
# turkusowe), ananasy w niskim reliefie (płaski owoc + dwa listki czubka) w pasie między połami kamizelki i na
# kołnierzu, na rękawach ananasy tonami; kamizelka płatami nad koszulą, kieszenie i klapki płatami z guzikami.
PF_TU = {"pd": "C8902A"}            # ciemniejszy ananas (łuska)


def owal(S, s, y, rx, ry, h, grub, ton, nu=4, nv=4):
    """Owalny płat (elipsa rx × ry w studach) na tułowiu w (s, y): cztery ćwiartki łuku jako brzegi płata."""
    def luk(k0, k1, n=4):
        return [(s + rx * math.cos(math.radians(k0 + (k1 - k0) * i / (n - 1.0))) / K_S,
                 y + ry * math.sin(math.radians(k0 + (k1 - k0) * i / (n - 1.0)))) for i in range(n)]
    return plat(S, T, luk(225, 315), luk(135, 45), luk(225, 135), luk(315, 405), h, grub, ton, nu=nu, nv=nv,
                subsurf=0, brzeg=0.2, bez_decymacji=True)


def ananasek(S, s, y, h, r=0.06, obrot=0.0):
    """Mały ananas w niskim reliefie: owalny żółty owoc w kratkę (tony komórek) i trzy listki czubka."""
    ton = lambda s_, y_, u, v, rr: "pd" if rr != "zew" else ("pd" if (LS.idx(u, 4, 0.2) + LS.idx(v, 4, 0.2)) % 2 else "p")
    cz = [owal(S, s, y, r * 1.05, r * 1.35, h, 0.016, ton)]
    for zn in (1, -1):
        cz.append(KB.trojkat(S, [(s - zn * 0.01, y + r * 1.1), (s + zn * 0.016, y + r * 1.1),
                                 (s + zn * (0.03 + obrot), y + r * 2.3)], h + 0.004, 0.012, "g", "g"))
    cz.append(KB.trojkat(S, [(s - 0.012, y + r * 1.1), (s + 0.012, y + r * 1.1), (s, y + r * 2.7)], h + 0.006, 0.012,
                         "g", "g"))
    return cz


def turysta_klata():
    zb = _zb()
    S, SRG = "Szata", "Rekaw_Gora"      # tułów nazwany Szata: szew rękawa z tułowiem to para zamierzona kontroli
    gk, gv = 0.04, 0.05                 # koszula, kamizelka
    szyja = ((0.0, 1.66), (0.06, 1.72), (0.12, 1.785), (0.17, 1.825))
    ton_k = lambda s, y, u, v, r: "td" if r != "zew" else "t"
    cz = [KB.spod_nizki(S, "td", "td")]
    cz.append(LW.tunika_przod(S, gk, ton_k, szyja=szyja, nu=7, nv=5))      # (plecy koszuli chowa kamizelka)
    # listwa koszuli z guzikami i ananasy w pasie między połami kamizelki
    cz.append(sciezka(S, T, [(0.0, 0.96), (0.0, 1.3), (0.0, 1.64)], gk + 0.002, 0.018, "tj", segm=4, ile=6))
    for y in (1.56, 1.36, 1.16):
        cz.append(LS.walec_na(S, T, 0.0, y, gk + 0.006, 0.03, 0.028, "w", jasny="w", ciemny="wd", segm=8))
    for s, y, ob in ((0.072, 1.46, 0.0), (-0.072, 1.25, 0.01), (0.074, 1.05, -0.01), (-0.07, 1.6, 0.0)):
        cz += ananasek(S, s, y, gk + 0.002, obrot=ob)
    # dół koszuli spod kamizelki: lamówka rąbka
    cz.append(sciezka(S, T, [(-0.5, 0.97), (-0.36, 0.948), (-0.2, 0.942), (0.0, 0.94), (0.2, 0.942), (0.36, 0.948),
                             (0.5, 0.97)], gk + 0.002, 0.014, "tj", segm=4, ile=10, stala=False))
    # kamizelka: dwie poły (brzegi rozchodzą się ku barkom) i plecy; lamówka brzegu ciemniejsza
    hv = gk - 0.004

    def ton_v(s, y, u, v, r):
        if r != "zew":
            return "kd"
        return "kd" if (u < 0.05 or u > 0.95 or v < 0.06 or v > 0.94) else "k"
    sV, sR, yg = 0.255, 0.335, 1.825
    lewa = [(0.125, 1.02), (0.125, 1.45), (0.15, 1.62), (0.2, 1.74), (sV, yg)]
    dol = [(0.125, 1.02), (0.25, 1.015), (0.38, 1.01), (0.5, 1.015)]
    gora = [(sV, yg), (0.3, yg - 0.03), (sR, yg - 0.085)]
    prawa = LS.pacha(0.5, 1.015, yg - 0.085, sR)
    pv = plat(S, T, dol, gora, lewa, prawa, hv, LS.grub_kam(gv, cienko=0.035, poduszka=0.05), ton_v, nu=7, nv=6,
              subsurf=1, brzeg=0.06)
    cz += [pv, lustro_siatki(pv)]
    dol_t = [(0.5, 1.015), (0.7, 1.005), (1.0, 1.0), (1.3, 1.005), (1.5, 1.015)]
    # (płat `plecy` leży od h = 0, więc grubość obejmuje koszulę)
    cz.append(LS.plecy(S, T, ton_v, LS.grub_kam(gk + gv, cienko=gk + 0.022, poduszka=0.03), dol_t, nut=9, nvt=6))
    for zn in (1, -1):                                                    # przeszycie wzdłuż brzegu poły
        cz.append(sciezka(S, T, [(zn * (s + 0.025), y) for s, y in lewa[:-1]], hv + gv + 0.002, 0.009, "kd",
                          segm=4, ile=8))
    # cztery kieszenie z klapką i guzikiem
    hk = hv + gv - 0.012
    for zn in (1, -1):
        for x0, x1, y0, y1 in ((0.34, 0.6, 1.42, 1.6), (0.33, 0.64, 1.07, 1.3)):
            xa, xb = sorted((zn * x0, zn * x1))
            cz += kieszen(S, xa, xb, y0, y1, hk, ton="k", rant="kd", klapa="kj", guzik="kd")
    # wykładany kołnierz koszuli: dwa płaskie trójkątne płaty na barkach kamizelki (szpic w dół) + kołnierz na karku
    hc = hv + gv - 0.006
    for zn in (1, -1):
        d_ = [(zn * 0.05, 1.69), (zn * 0.2, 1.6)]
        g_ = [(zn * 0.17, 1.825), (zn * 0.3, 1.79)]
        d_, g_ = (d_, g_) if zn > 0 else ([p for p in reversed(d_)], [p for p in reversed(g_)])
        kol = plat(S, T, d_, g_, [d_[0], g_[0]], [d_[-1], g_[-1]], hc, 0.03,
                   lambda s, y, u, v, r: "td" if r != "zew" else ("tj" if v > 0.6 else "t"), nu=3, nv=3, subsurf=1,
                   brzeg=0.15)
        cz.append(kol)
        cz += ananasek(S, zn * 0.2, 1.7, hc + 0.03, r=0.045)
    cz.append(sciezka(S, T, [(0.68, 1.79), (0.84, 1.765), (1.0, 1.755), (1.16, 1.765), (1.32, 1.79)], hv + gv, 0.045,
                      "t", segm=6, ile=10, stala=False, tony=[{"ny": [0.5, 1.0], "ton": "tj"}]))
    # krótki rękaw koszuli (kość ramienia, para „x”): turkus, ananasy tonami, wywinięty rąbek
    X0 = 0.86
    plamy = []
    for k, (kat, y) in enumerate(((20, 1.78), (95, 1.7), (170, 1.79), (250, 1.68), (320, 1.76), (60, 1.62),
                                  (210, 1.62))):
        plamy += [{"kat": [kat, kat + 24], "y": [y - 0.05, y + 0.02], "ton": "p"},
                  {"kat": [kat + 6, kat + 18], "y": [y + 0.02, y + 0.06], "ton": "g"}]
    # (wierzch rękawa niżej: kopuła z 1,9 dotykała hełmu w spoczynku na 0,07)
    cz.append(loft(SRG, [(X0, 1.86, 0), (X0, 1.78, 0), (X0, 1.68, 0), (X0, 1.58, 0)], [0.3, 0.345, 0.355, 0.365],
                   [0.3, 0.345, 0.355, 0.365], "t", n=2.8, segm=18, konce=("kopula", "plaski"), kopula=0.38, ile=9,
                   tony=[{"ny": [-1.0, -0.55], "ton": "td"}] + plamy))
    cz.append(loft(SRG, [(X0, 1.62, 0), (X0, 1.55, 0)], 0.385, 0.385, "tj", n=2.6, segm=18, konce=("plaski", "plaski"),
                   ile=3, tony=[{"ny": [-1.0, -0.4], "ton": "td"}], bez_decymacji=True))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4400}, SRG: {"kosc": "LeftUpperArm", "budzet": 700, "para": "x"}}
    prz = zb.TU.rzecz("klata", "Koszula w Ananasy pod Kamizelką", "Pineapple Shirt and Vest", (330, 40, 570, 255),
                      siatki, cz, **zb.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_TU)
    return prz


KN.KLATY["dzungla_turysta"] = turysta_klata


# =========================================================================== wspólne: liść na kości ramienia
def lisc_luk(S, pts, w, ton, jasny, grub=0.026, szer=(0.0, 0.0, 1.0), segm=8):
    """Płaski liść wzdłuż łamanej 3D (nasada → szpic), najszerszy w 40% długości, połowa grubości `grub`; jasny wierzch
    (ny > 0,45). Na barku: liść leży na naramienniku i odstaje na zewnątrz (szer = kierunek szerokości)."""
    n = len(pts)
    aa = [w * (0.45 if i == 0 else (0.08 if i == n - 1 else 1.0 - 0.35 * abs(i / (n - 1.0) - 0.4) / 0.6))
          for i in range(n)]
    bb = [grub * (0.3 if i == n - 1 else 1.0) for i in range(n)]
    return loft(S, [tuple(round(float(v), 4) for v in p) for p in pts], aa, bb, ton, n=2.0, segm=segm, szer=szer,
                konce=("kopula", "szpic"), kopula=0.5, ile=max(7, n + 2),
                tony=[{"ny": [0.45, 1.0], "ton": jasny}], bez_decymacji=True)


# =========================================================================== BANANOWY ŁUCZNIK — Kurtka z Liści Bananowca (Zwiadowca)
# Ikona (dzungla_2_zwiadowca.jpg, pole 325,320–630,590): zielona kurtka bez rękawów, rozpięta (w środku ciemna
# zieleń), wysoki zwinięty kołnierz; poły z wielkich liści bananowca zielonych i suchych (płowych), każdy z żyłką
# środkową i jaśniejszą połową, dół poszarpany szpicami liści; z barków sterczą na boki liście (zielony i płowy);
# brązowy sznurek przewiązany na krzyż przez pierś (od barków do przeciwnych bioder) z zielonymi supełkami na
# brzegach poł, na lewym boku sznurek w talii. Odwzorowanie: ciemnozielona kurtka płatami, liście jako płaskie płaty
# z grzbietem żyłki (dwa tony), szpice liści u dołu, sznurek lamówką, liście na naramienniku (kość ramienia).
def _ba_lisc(S, p0, p1, w, h, kolor, bok=0.0, nl=7, lift=0.03):
    jas = {"l": "lj", "t": "t", "lj": "l"}[kolor]
    ciem = {"l": "ld", "t": "td", "lj": "ld"}[kolor]

    def ton(s, y, u, v, r):
        if r == "wew":
            return ciem
        if r == "rant":
            return ciem
        return jas if u > 0.5 else (kolor if kolor != "t" else "td" if v > 0.92 else "t")

    def grub(S_, Y_, U_, V_):
        return 0.014 + 0.016 * (1.0 - np.abs(2.0 * np.asarray(U_, float) - 1.0))
    return KB.listek(S, p0, p1, w, lambda S_, Y_, U_, V_: h + lift * np.asarray(V_, float), grub, ton, bok=bok, nu=3,
                     nl=nl, nasada=0.75)


def banan_klata():
    zb = _zb()
    S, SN = "Klata", "Naramiennik"
    g = 0.05
    s0 = 0.07
    lewa = [(s0, 0.995), (s0, 1.5), (0.1, 1.68), (0.15, 1.825)]
    dol_p = [(s0, 0.995), (0.2, 0.99), (0.36, 0.995), (0.5, 1.0)]
    dol_t = [(0.5, 1.0), (0.7, 0.99), (1.0, 0.985), (1.3, 0.99), (1.5, 1.0)]
    ton_k = lambda s, y, u, v, r: "c" if r == "wew" else ("c" if r == "rant" else "ld")
    cz = [KB.spod_nizki(S, "c", "c")]
    cz += LS.kamizelka(S, T, ton_k, (LS.grub_kam(g, poduszka=0.0), LS.grub_kam(g, poduszka=0.0)), lewa, dol_p, dol_t,
                       sV=0.15, nu=6, nv=6, nut=9, nvt=5)
    h = g + 0.002
    # liście poł (od dołu i od środka — niższe pod spodem): (nasada, szpic, połowa szerokości, kolor)
    przod = [((0.13, 1.4), (0.15, 0.95), 0.2, "l"), ((0.36, 1.33), (0.43, 0.95), 0.18, "l"),
             ((0.27, 1.5), (0.33, 1.0), 0.2, "t"), ((0.2, 1.8), (0.13, 1.22), 0.22, "l")]
    for zn in (1, -1):
        for k, (p0, p1, w, kol) in enumerate(przod):
            if zn < 0 and kol == "l" and k in (1, 3):
                kol = "t" if k == 1 else "lj"                   # lewa strona rysunku: więcej suchych liści
            cz.append(_ba_lisc(S, (zn * p0[0], p0[1]), (zn * p1[0], p1[1]), w, h + 0.008 * k, kol,
                               bok=zn * 0.02 * (1 if k % 2 else -1)))
    # plecy: cztery wielkie liście pionowe (zielone i płowe)
    for k, (sa, sb, kol) in enumerate(((0.74, 0.7, "l"), (0.92, 0.9, "t"), (1.08, 1.1, "l"), (1.26, 1.3, "t"))):
        cz.append(_ba_lisc(S, (sa, 1.76 - 0.03 * (k % 2)), (sb, 1.02), 0.19, h + 0.008 * (k % 2), kol,
                           bok=0.02 * (1 if k % 2 else -1)))
    # poszarpany dół: szpice liści (przód i plecy), zielone i płowe na zmianę
    for k in range(8):
        sa = -0.43 + 0.123 * k
        if abs(sa) < 0.06:
            continue
        dl = 0.125 if k % 2 == 0 else 0.1
        cz.append(_ba_lisc(S, (sa, 1.065), (sa + 0.01 * (k - 3.5) / 3.5, 1.065 - dl), 0.1, g - 0.004,
                           "t" if k % 2 else "l", nl=5, lift=0.02))
    for k in range(9):
        sa = 0.58 + 0.105 * k
        dl = 0.14 if k % 2 == 0 else 0.11
        cz.append(_ba_lisc(S, (sa, 1.07), (sa + 0.01 * (k - 4) / 4.0, 1.07 - dl), 0.1, g - 0.004,
                           "t" if k % 2 else "l", nl=5, lift=0.02))
    # zwinięty kołnierz (przód i kark), na wierzchu kurtki
    tt = [{"ny": [0.5, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.3], "ton": "ld"}]
    wal = sciezka(S, T, [(0.075, 1.56), (0.085, 1.66), (0.11, 1.74), (0.16, 1.8), (0.23, 1.815), (0.29, 1.795),
                         (0.325, 1.765)], g + 0.012, 0.06, "l", segm=8, ile=12, stala=False, tony=tt)
    cz += [wal, lustro(wal)]
    cz.append(sciezka(S, T, [(0.68, 1.79), (0.84, 1.765), (1.0, 1.755), (1.16, 1.765), (1.32, 1.79)], g + 0.012, 0.065,
                      "l", segm=8, ile=10, stala=False, tony=tt))
    # sznurek na krzyż (przód: od barku do przeciwnego biodra; plecy: X), supełki na brzegach poł, sznurek w talii
    hs = h + 0.07
    tt_s = [{"ny": [-1.0, -0.3], "ton": "sd"}, {"ny": [0.5, 1.0], "ton": "sj"}]
    for zn in (1, -1):
        cz.append(sciezka(S, T, [(zn * -0.27, 1.79), (zn * -0.1, 1.6), (zn * 0.1, 1.36), (zn * 0.3, 1.16),
                                 (zn * 0.43, 1.07)], hs, 0.024, "s", segm=5, ile=12, stala=False, tony=tt_s))
        cz.append(sciezka(S, T, [(1.0 + zn * 0.3, 1.77), (1.0 + zn * 0.1, 1.5), (1.0 - zn * 0.12, 1.26),
                                 (1.0 - zn * 0.32, 1.08)], h + 0.06, 0.024, "s", segm=5, ile=12, stala=False, tony=tt_s))
        q = T.p(zn * 0.085, 1.565 if zn > 0 else 1.38, hs + 0.02)
        cz.append(kula(S, q, 0.042, "v", skala=(1.0, 0.85, 0.7), segm=8, n=5, bez_decymacji=True,
                       tony=[{"ny": [0.4, 1.0], "ton": "lj"}]))
    cz.append(sciezka(S, T, [(-0.5, 1.12), (-0.36, 1.125), (-0.2, 1.13)], hs - 0.01, 0.022, "s", segm=5, ile=6,
                      stala=False, tony=tt_s))
    # liście z barków (kość ramienia, para „y180”): płaska płyta pod spodem i dwa liście odstające na zewnątrz
    # płyta wymiarów jak w Bagnie: niższa i węższa zostawiała róg klocka ramienia 0,032 na wierzchu
    cz.append(KB.naram_plyta(SN, "ld", "l", "ld", "c", b=[0.17, 0.21, 0.215, 0.18, 0.1], k=1.0))
    for z, ton, jas, dl in ((0.14, "l", "lj", 0.0), (-0.16, "t", "t", -0.06)):
        pts = [(0.8, 1.975, z * 0.6), (1.04, 2.01, z), (1.32, 1.95, z * 1.15), (1.6 + dl, 1.78, z * 1.3),
               (1.76 + dl, 1.64, z * 1.35)]
        cz.append(lisc_luk(SN, pts, 0.17, ton, jas, grub=0.024))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4500}, SN: {"kosc": "LeftUpperArm", "budzet": 700, "para": "y180"}}
    return zb.BA.rzecz("klata", "Kurtka z Liści Bananowca", "Banana Leaf Jacket", (325, 320, 630, 590), siatki, cz,
                       zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


KN.KLATY["dzungla_banan"] = banan_klata


# =========================================================================== TĘCZOWA PAPUGA — Pierzasta Peleryna (Zwiadowca)
# Ikona (dzungla_2_zwiadowca.jpg, pole 335,615–630,870): szeroka pelerynka z piór okrywająca barki, pierś i ramiona do
# łokci; czerwony stojący kołnierz z ciemnym wnętrzem; pióra rzędami (płaskie, szpicem w dół, z jaśniejszym środkiem):
# przy kołnierzu czerwone i pomarańczowe, niżej żółte, zielone, niebieskie, na dole niebieskie z czerwonymi szpicami;
# z przodu na dole rozcięcie w odwrócone V. Odwzorowanie: niebieska tunika pod spodem, pióra jako płaskie płaty
# w rzędach w cegiełkę (kolor rzędu wg wysokości), rozcięcie bez piór; na ramionach narzutka z trzema rzędami piór
# (kość ramienia — pelerynka unosi się z ręką); z tyłu peleryna z fałdami (szablon Plaszcz, kołysze się w ruchu)
# w pasach tych samych kolorów i ze szpicami piór na dole; zwój kołnierza na karku.
PF_PA = dict(PF_TECZA, nd="2A72A8")
PA_RZEDY = ((1.8, "r", "o"), (1.69, "o", "r"), (1.58, "o", "y"), (1.47, "y", "o"), (1.36, "y", "g"), (1.25, "g", "y"),
            (1.14, "n", "g"), (1.03, "n", "f"))


def papuga_klata():
    zb = _zb()
    S, SRG = "Szata", "Rekaw_Gora"
    g = 0.045
    szyja = ((0.0, 1.7), (0.07, 1.74), (0.13, 1.79), (0.18, 1.825))
    ton_t = lambda s, y, u, v, r: "f" if r != "zew" else "nd"
    cz = [KB.spod_nizki(S, "rd", "rd")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=7, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=7, nv=4))
    # pióra na piersi: rzędy od dołu (niższe pod spodem), co drugi przesunięty o pół kroku; rozcięcie u dołu
    L, w, ds = 0.25, 0.1, 0.078
    wS = w / K_S
    for j, (yt, kol, kol2) in reversed(list(enumerate(PA_RZEDY))):
        off = ds / 2.0 if j % 2 else 0.0
        rozc = 0.0 if yt > 1.2 else 0.02 + 0.05 * (1.2 - yt) / 0.17           # wąskie rozcięcie w dwóch dolnych rzędach
        for i, k in enumerate(np.arange(-7, 7.5, 1.0) + (0.5 if off else 0.0)):
            d = k * ds
            if rozc > 0.0 and abs(d) - wS * 0.6 < rozc:
                continue
            # przy dekolcie pióro schodzi pod kołnierz zamiast znikać (bez gołej tuniki pod szyją)
            ye = min(yt, float(np.interp(abs(d) - wS * 0.8, [p[0] for p in szyja], [p[1] for p in szyja])) - 0.014)
            if yt - ye > 0.09:
                continue
            y1 = max(ye - L, 0.945)
            if not all(abs(d) + wS * 0.75 <= min(LW._e_pachy(yy), 0.47) for yy in (ye, (ye + y1) / 2, y1)):
                continue
            kolor = kol2 if (i + 2 * j) % 3 == 0 else kol
            zn = 1 if d >= 0 else -1
            cz.append(pioro(S, d, ye, d + zn * 0.012, y1, w, g - 0.006 + 0.006 * (len(PA_RZEDY) - 1 - j), 0.035,
                            kolor, "f", nu=2, nl=5, jasny=(i + j) % 4 == 1))
    # czerwony stojący kołnierz: wałek wzdłuż dekoltu i po karku, zwój na karku nad peleryną
    tt = [{"ny": [0.5, 1.0], "ton": "r"}, {"ny": [-1.0, -0.2], "ton": "rd"}]
    wal = sciezka(S, T, [(0.0, 1.69), (0.07, 1.725), (0.13, 1.775), (0.19, 1.815), (0.26, 1.81), (0.32, 1.775)],
                  g + 0.03, 0.065, "r", segm=8, ile=12, stala=False, tony=tt)
    cz += [wal, lustro(wal)]
    # (bez zwoju na karku: kaptur-hełm papugi schodzi na kark i barki, zwój siedział cały w nim)
    # narzutka z piór na ramieniu (kość ramienia, para „x”): kopułka i trzy rzędy piór wokół (bez strony przy tułowiu)
    X0 = 0.86
    # (dół narzutki na 1,6, nie 1,5: rękawica w ataku wchodziła w nią na 0,26)
    cz.append(loft(SRG, [(X0, 1.92, 0), (X0, 1.82, 0), (X0, 1.71, 0), (X0, 1.6, 0)], [0.3, 0.35, 0.37, 0.37],
                   [0.3, 0.35, 0.37, 0.37], "o", n=2.8, segm=16, konce=("kopula", "plaski"), kopula=0.45, ile=7,
                   tony=[{"y": [1.6, 1.71], "ton": "y"}, {"ny": [0.6, 1.0], "ton": "r"}]))
    for j, (yt, r_, kol, kol2, n_) in enumerate(((1.66, 0.39, "g", "n", 6), (1.82, 0.37, "o", "y", 5))):
        for i in range(n_):
            a = math.radians(-100.0 + 200.0 * i / (n_ - 1) + (16.0 if j % 2 else 0.0))   # od przodu przez bok do tyłu
            c_, s_ = math.cos(a), math.sin(a)
            p0 = (X0 + r_ * c_, yt, r_ * s_)
            p1 = (X0 + (r_ + 0.045) * c_, yt - 0.23, (r_ + 0.045) * s_)     # krótsze: rękawica w ataku
            kolor = kol2 if i % 3 == 1 else kol
            cz.append(SZ.lisc(SRG, p0, p1, 0.11, kolor, szer=(-s_, 0.0, c_), grub=0.016, segm=6,
                              tony=[{"t": [0.0, 0.5], "ton": kolor + "j"}] if i % 2 else None))
    # peleryna z tyłu: fałdy w pasach kolorów piór, szpice na dole (co druga fałda dłuższa)
    P = SZ.Plaszcz(ton="r", jasny=None, rant=None, ile=9, szpic=True, fala=0.12, dol=0.56, gora=(0.72, 0.66),
                   tony=[{"y": [1.58, 1.7], "ton": "o"}, {"y": [1.36, 1.58], "ton": "y"}, {"y": [1.14, 1.36], "ton": "g"},
                         {"y": [0.86, 1.14], "ton": "n"}, {"y": [0.0, 0.86], "ton": "nd"},
                         {"y": [0.0, 0.7], "kat": [40, 140], "ton": "r"}])
    cz += P.czesci()
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3700}, SRG: {"kosc": "LeftUpperArm", "budzet": 800, "para": "x"}}
    siatki.update(P.siatki(budzet=(850, 950)))
    prz = zb.PA.rzecz("klata", "Pierzasta Peleryna", "Feathered Cape", (335, 615, 630, 870), siatki, cz, **zb.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_PA)
    return prz


KN.KLATY["dzungla_papuga"] = papuga_klata


# =========================================================================== POSZUKIWACZ SKARBÓW — Kamizelka z Kieszeniami na Mapy (Zwiadowca)
# Ikona (dzungla_2_zwiadowca.jpg, pole 340,35–620,300): khaki kamizelka zapinana na zamek, głęboki dekolt w serek
# z brązowym wnętrzem, szerokie wyściełane szelki; z lewej strony rysunku (−X) kółko D pod szelką i kieszeń z klapką,
# z prawej (+X) kieszeń bez klapki z dwiema zwiniętymi mapami; przez pierś brązowy pasek z metalową klamrą, nisko
# skórzany pas z klamrą i czterema brązowymi ładownicami z klapką i nitem; dwie mapy wystają zza bocznych ładownic.
# Odwzorowanie: kamizelka płatami (zamek, lamówki tonami), kieszenie i ładownice płatami z klapką, klamry jako ramy,
# mapy jako zwoje (papier, ciemniejszy koniec, sznurek), z tyłu karczek i dwie ładownice.
def poszukiwacz_klata():
    zb = _zb()
    S = "Klata"
    g = 0.05
    s0 = 0.012
    lewa = [(s0, 0.995), (s0, 1.44), (0.05, 1.56), (0.1, 1.7), (0.17, 1.825)]
    dol_p = [(s0, 0.995), (0.2, 0.99), (0.36, 0.995), (0.5, 1.0)]
    dol_t = [(0.5, 1.0), (0.7, 0.99), (1.0, 0.985), (1.3, 0.99), (1.5, 1.0)]

    def ton_k(s, y, u, v, r):
        if r != "zew":
            return "bd"
        if u < 0.05 or u > 0.95 or v < 0.05:
            return "ad"
        return "aj" if y > 1.66 else "a"
    cz = [KB.spod_nizki(S, "b", "b")]
    cz += LS.kamizelka(S, T, ton_k, (LS.grub_kam(g, poduszka=0.06), LS.grub_kam(g, poduszka=0.0)), lewa, dol_p, dol_t,
                       sV=0.17, nu=6, nv=7, nut=9, nvt=5)
    # zamek na środku i lamówka dekoltu
    cz.append(sciezka(S, T, [(0.0, 0.995), (0.0, 1.2), (0.0, 1.44)], g + 0.002, 0.016, "ad", segm=4, ile=6))
    cz.append(LS.walec_na(S, T, 0.0, 1.43, g + 0.01, 0.022, 0.02, "m", jasny="m", segm=6))
    for zn in (1, -1):
        cz.append(sciezka(S, T, [(zn * (s + 0.012), y) for s, y in lewa[1:-1]] + [(zn * 0.142, 1.78)], g + 0.002,
                          0.018, "ad", segm=4, ile=8, stala=False))
    # pasek przez pierś z klamrą (wchodzi pod kieszenie)
    sb = T.s_z_x(0.24, 1.43)
    ton_s = lambda s, y, u, v, r: "sd" if r != "zew" or v < 0.12 or v > 0.88 else "s"
    cz.append(plat(S, T, *prostokat(-sb, sb, 1.395, 1.462, 4), g + 0.002, 0.02, ton_s, nu=4, nv=2, subsurf=1,
                   brzeg=0.15))
    P, X, Y, N = KN._uklad(T, 0.0, 1.428)
    cz.append(rama(S, P + N * (g + 0.022), X, Y, N, 0.2, 0.13, 0.036, 0.028, "m", "md", subsurf=0))
    # pas nisko z klamrą
    cz += KB.pas_wokol(S, 1.075, 1.16, g + 0.002, 0.026, ton_s, nu_p=12, nu_t=10, sp=0.47)
    P, X, Y, N = KN._uklad(T, 0.0, 1.118)
    cz.append(rama(S, P + N * (g + 0.026), X, Y, N, 0.2, 0.14, 0.036, 0.028, "m", "md", subsurf=0))
    # kieszeń z klapką i kółko D pod szelką (−X)
    cz += kieszen(S, -0.52, -0.2, 1.24, 1.52, g, ton="a", rant="ad", klapa="aj", guzik="m", gr=0.04)
    ss = T.s_z_x(-0.3, 1.64)                                               # (ujemne: strona −X)
    cz.append(plat(S, T, *prostokat(ss - 0.016, ss + 0.016, 1.585, 1.69, 2), g + 0.002, 0.018, ton_s, nu=2, nv=2,
                   subsurf=1, brzeg=0.2))
    kolo = [(ss + 0.045 / K_S * math.sin(math.radians(a)), 1.545 + 0.042 * math.cos(math.radians(a)))
            for a in range(0, 361, 40)]
    cz.append(sciezka(S, T, kolo, g + 0.022, 0.012, "m", segm=5, ile=len(kolo), stala=False,
                      tony=[{"ny": [-1.0, -0.2], "ton": "md"}]))
    # kieszeń na mapy (+X): bez klapki, lamówka u góry, dwie zwinięte mapy
    sk0, sk1 = T.s_z_x(0.2, 1.36), T.s_z_x(0.52, 1.36)
    cz.append(plat(S, T, *prostokat(sk0, sk1, 1.2, 1.53, 3), g, 0.044, lambda s, y, u, v, r: "ad" if r != "zew" else "a",
                   nu=3, nv=2, subsurf=1, brzeg=0.1))

    def mapa(x0, y0, x1, y1, h0, h1, r=0.052):
        p0 = T.p(T.s_z_x(x0, y0), y0, h0)
        p1 = T.p(T.s_z_x(x1, y1), y1, h1)
        return loft(S, [p0, p1], r, r, "w", segm=9, konce=("plaski", "plaski"), ile=6, bez_decymacji=True,
                    tony=[{"t": [0.86, 1.0], "ton": "wd"}, {"t": [0.5, 0.58], "ton": "s"}])
    cz.append(mapa(0.3, 1.3, 0.33, 1.76, g + 0.022, g + 0.07))
    cz.append(mapa(0.42, 1.28, 0.53, 1.68, g + 0.022, g + 0.06, r=0.048))
    # ładownice na pasie: dwie przy środku, dwie z boku (+ mapy zza bocznych)
    hp = g + 0.024
    for zn in (1, -1):
        cz.append(mapa(zn * 0.52, 1.08, zn * 0.66, 1.52, g + 0.02, g + 0.035, r=0.05))
        for x0, x1 in ((0.08, 0.34), (0.38, 0.64)):
            xa, xb = sorted((zn * x0, zn * x1))
            cz += kieszen(S, xa, xb, 0.982, 1.27, hp, ton="s", rant="sd", klapa="sj", guzik="m", gr=0.055,
                          brzeg=0.08)
    # plecy: karczek (szew) i dwie ładownice na pasie
    cz.append(sciezka(S, T, [(0.6, 1.6), (0.8, 1.62), (1.0, 1.625), (1.2, 1.62), (1.4, 1.6)], g + 0.002, 0.012, "ad",
                      segm=4, ile=8, stala=False))
    for x0, x1 in ((0.12, 0.4), (-0.4, -0.12)):
        cz += kieszen(S, x0, x1, 0.99, 1.25, hp, ton="s", rant="sd", klapa="sj", guzik="m", gr=0.05, tyl=True,
                      brzeg=0.08)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 5000}}
    return zb.PO.rzecz("klata", "Kamizelka z Kieszeniami na Mapy", "Map Pocket Vest", (340, 35, 620, 300), siatki, cz,
                       zakrywa=["UpperTorso"])


KN.KLATY["dzungla_poszukiwacz"] = poszukiwacz_klata


# =========================================================================== plansza zbiorcza
ZESTAWY_DZUNGLA = ("dzungla_ananas", "dzungla_pirat", "dzungla_turysta", "dzungla_banan", "dzungla_papuga",
                   "dzungla_poszukiwacz")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zbiorcza":
        with KN._Przelacz():
            KN.zbiorcza([a for a in sys.argv[2:] if not a.startswith("--")] or list(ZESTAWY_DZUNGLA),
                        "_zbiorcza_dzungla_wojownik_zwiadowca")
