# -*- coding: utf-8 -*-
"""KLATY NOWE — LEGENDY Bagna i Dżungli (5 sztuk): klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 13.12.2026).
Status: propozycja — seria po pilocie przyjętym przez Karola („Jest super, kontynuuj”, 7.12); szósta legenda
(Szata Kapłana Zaćmienia) jest pilotem w klaty_nowe.py.

Zestawy (stare klaty: zbroje_gladkie_legendy.py — plik Pawła, tylko czytany; ikony: bagno_4_legendy.jpg
i dzungla_4_legendy.jpg, pola ikon z zestawów Pawła). Legendy są bogatsze od zwykłych: więcej warstw, detal z ikony,
części świecące `Swiec_*` (Neon, puls) i zaczep `Efekt_Iskry` jak u Pawła — interfejs efektów bez zmian
(swiat/efekty_broni/README.md):
  legenda_krol_topieli   Kirys Króla Topieli (Wojownik)        — brązowy napierśnik: dwie płyty piersi w brązowej
                         ramie z nitami, wielka perła na środku, turkusowe świecące znaki na płytach, brzuch z łusek
                         ryby w rzędach, pas z wcięciem u dołu; naramienniki z płyt i muszli-przegrzebka z perłą
  legenda_lowca_ognikow  Strój Łowcy Błędnych Ogników (Zwiadowca) — czarna kopertowa tunika (poły na zakładkę,
                         szara lamówka), szarfa z węzłem i ognikiem, fartuch i poły ze srebrnymi zawijasami,
                         peleryna z fałdami spod kaptura (kaptur i kołnierz na barkach — hełm Pawła)
  legenda_arcydruid      Szata Arcydruida (Mag)                — szata z mchu (kudłaty kołnierz i rąbek), złote pasy
                         z runami wzdłuż rozcięcia (runy świecą), złota zapinka-romb, rękawy ¾ ze złotym mankietem
  legenda_pancernik      Kirys Pancernika Ruin (Wojownik)      — kamienne bloki (płyty z fazą) w rzędach jak pancerz
                         pancernika, świecące runy w blokach, naramienniki z płyt
  legenda_jaguar         Peleryna Jaguara Cienia (Zwiadowca)   — czarna peleryna w złote cętki-rozety, naramienniki
                         ze złotą lamówką i cętkami, złoty łańcuszek z dwiema zapinkami na piersi

Wspólne: tułów jak w pilocie (KN.T_FL — kamizelka, KN.T_KA — szata), pas Pawła y 0,665–0,875, dół klaty z przodu
≥ 0,935, głowa kota zasłania wszystko nad y 1,85 (nic nad barkami), ramię od x ≈ 0,56. Odwzorowanie ikony:
y ≈ 1,90 − 1,0·v (v 0 = góra rysunku), strona +X kota (s > 0) to PRAWA strona rysunku.

Pułapki z tej serii (13.12): hełmy Pawła ze skorupą (Król, Pancernik, Jaguar) zaczynają się na y 2,0 do x ±1,19 —
kopuła SZ.naramiennik sięga y 2,08 i siedziała w hełmie 0,12–0,19, więc tu `naramiennik_niski` (szczyt ≤ 1,95, węższy
koniec przy szyi; płaty na nim przez `tors_naramiennika(niski=…)`); kołnierz kaptura Pawła (SZ.kaptur, Łowca) to
kopuła schodząca na barki do y ≈ 1,63 i na plecach do ≈ 1,6 — narzutka na ramieniu i góra peleryny siedziały w niej,
więc Łowca nie ma narzutki, a Plaszcz zaczyna się na y 1,6; dolne fałdy szablonu Plaszcz wchodzą w narożniki pasa
Pawła (0,13 — jak w Pelerynie Nocnego Łowcy i Las Mag 2, zostaje). Małe części (< 120 trójkątów) nie idą do Decimate:
kępy, nity, runy liczą się w budżet w całości — runy jako wałki o 4 ścianach z płaskimi końcami.

    python -B swiat/postacie/klaty_nowe.py buduj legenda_krol_topieli    # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_legendy.py zbiorcza               # plansza zbiorcza pięciu legend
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
from swiat.postacie import klaty_nowe_bagno as KB  # noqa: E402  (pomocniki serii; pliki tylko czytane)
from swiat.postacie import klaty_nowe_dzungla as KD  # noqa: E402
from swiat.postacie import klaty_nowe_dzungla_mag as KM  # noqa: E402
from swiat.postacie import klaty_nowe_las as KL  # noqa: E402
from swiat.postacie import klaty_nowe_las_wojownik as LW  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

Tors, plat, lustro_siatki, prostokat, elipsa_sy = KN.Tors, KN.plat, KN.lustro_siatki, KN.prostokat, KN.elipsa_sy
walec_obly, sciezka, rama = KN.walec_obly, KN.sciezka, KN.rama
loft, kula, stozek, lustro, klejnot = KN.loft, KN.kula, KN.stozek, KN.lustro, KN.klejnot
_uklad, K_S = KN._uklad, KN.K_S
T = KN.T_FL
kat_s = KB.kat_s
plat_uv = KM.plat_uv


def _lg():
    """Zestawy legend Pawła (leniwie, jak w pilocie)."""
    return __import__("swiat.postacie.zbroje_gladkie_legendy", fromlist=["KT"])


# =========================================================================== wspólne pomocniki
def nit(S, TT, s, y, h, r, ton, plask=0.55, segm=6, n=3):
    """Mały nit / koralik leżący na powierzchni TT w (s, y) na odsunięciu h (spłaszczona kula wzdłuż normalnej)."""
    P, N = TT.punkt_i_normalna(float(s), float(y))
    c = P + N * (h + r * plask * 0.5)
    return kula(S, tuple(np.round(c, 4)), r, ton, skala=(1.0, plask, 1.0), rot=KM._rot_normalna(N), segm=segm, n=n,
                bez_decymacji=True)


def perla(S, TT, s, y, h, r, ton="p", jasny="pj", ciemny="pd", segm=12, n=6):
    """Perła (kula z połyskiem u góry i cieniem u dołu) wsparta na powierzchni TT."""
    P, N = TT.punkt_i_normalna(float(s), float(y))
    c = P + N * (h + r * 0.7)
    return kula(S, tuple(np.round(c, 4)), r, ton, segm=segm, n=n, bez_decymacji=True,
                tony=[{"ny": [0.45, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": ciemny}])


def tors_naramiennika(skala=1.0, niski=None):
    """Powierzchnia naramiennika jako Tors w układzie ramienia: oś „y” Torsu = x świata (od szyi na zewnątrz), s = 0
    wierzch, ±0,5 przód/tył (z świata). Do płatów leżących na naramienniku (muszla, płyty, lamówki). niski=None —
    kształt SZ.naramiennik (ta sama skala); niski=obniżenie — kształt `naramiennik_niski`."""
    if niski is None:
        pts = [(0.58, 1.72), (0.84, 1.80), (1.08, 1.815), (1.30, 1.76), (1.44, 1.68)]
        a = [0.36, 0.47, 0.47, 0.40, 0.22]
        b = [0.21, 0.25, 0.265, 0.22, 0.13]
        if skala != 1.0:
            pts = [(0.58 + (x - 0.58) * skala, 1.72 + (y - 1.72) * skala) for x, y in pts]
            a = [0.36] + [v * skala for v in a[1:]]
            b = [0.21] + [v * skala for v in b[1:]]
    else:
        pts, a, b = _nar_niski(niski)
    return Tors(ys=[p[0] for p in pts], A=a, B=b, n=2.6, zc=[p[1] for p in pts],
                uklad=((0.0, 0.0, 0.0), [[0, 1, 0], [0, 0, 1], [1, 0, 0]]))


def _nar_niski(obniz=0.0):
    """Przekroje naramiennika niższego niż SZ.naramiennik: hełmy Pawła (skorupa) zaczynają się na y 2,0 do x ±1,19,
    a kopuła Pawła sięgała y 2,08 (siedziała w hełmie 0,12–0,19); węższy wewnętrzny koniec (siedział w klacie 0,1)."""
    pts = [(0.63, 1.7), (0.84, 1.735 - obniz), (1.08, 1.745 - obniz), (1.3, 1.715 - obniz * 0.5), (1.44, 1.65)]
    a = [0.3, 0.45, 0.47, 0.4, 0.22]
    b = [0.12, 0.19, 0.2, 0.195, 0.13]
    return pts, a, b


def naramiennik_niski(SN, ton="a", jasny="aj", rant="z", spod="c", obniz=0.0, plyty=False):
    """Naramiennik na lewym ramieniu (prawy: para „y180”) — jak SZ.naramiennik, ale niżej i węziej przy szyi."""
    pts, a, b = _nar_niski(obniz)
    tt = [{"ny": [0.5, 1.0], "ton": jasny}]
    if rant:
        tt.append({"ny": [-0.8, -0.12], "ton": rant})
    tt.append({"ny": [-1.0, -0.8], "ton": spod})
    if plyty:
        tt += [{"t": [0.36, 0.42], "ton": jasny}, {"t": [0.66, 0.72], "ton": jasny}]
    return [loft(SN, [(x, y, 0) for x, y in pts], a, b, ton, n=2.6, segm=20, szer=(0, 0, 1), kopula=0.6, ile=9,
                 tony=tt)]


def muszla(S, TN, y0, y1, sd, sg, h, nrib=7, ton="t", jasny="tj", ciemny="td", g0=0.026, g1=0.03, fala=0.025):
    """Muszla-przegrzebek leżąca na powierzchni TN: zawias przy y0 (wąsko, s od sd[0] do sd[1]), wachlarz do y1
    (s od sg[0] do sg[1]) z falistym brzegiem; `nrib` żeber w bryle (grubość g0 + g1 na grzbiecie żebra), grzbiety
    jasne, bruzdy w tonie, rant ciemny. Komórki płata równe (plat_uv), cztery kolumny na żebro — żebra nie strzępią
    się (bez Decimate)."""
    nu = 4 * nrib + 1
    dol = [(sd[0] + (sd[1] - sd[0]) * k / (nu - 1.0), y0) for k in range(nu)]
    gora = []
    for k in range(nu):
        t = k / (nu - 1.0)
        fz = 0.5 + 0.5 * math.cos(2.0 * math.pi * (t * nrib))         # grzbiet żebra = brzeg wysunięty
        gora.append((sg[0] + (sg[1] - sg[0]) * t, y1 - fala * (1.0 - fz)))
    lewa = [dol[0], gora[0]]
    prawa = [dol[-1], gora[-1]]

    def grzbiet(U):
        return 0.5 + 0.5 * np.cos(2.0 * np.pi * (np.asarray(U, float) * nrib))

    def grub(S_, Y_, U_, V_):
        return g0 + g1 * grzbiet(U_) * (0.45 + 0.55 * np.asarray(V_, float))

    def tn(s, y, u, v, r):
        if r == "wew":
            return ciemny
        if r == "rant":
            return ciemny if v > 0.05 else ton
        return jasny if float(grzbiet(u)) > 0.55 else ton
    return plat_uv(S, TN, dol, gora, lewa, prawa, h, grub, tn, nu, 6, subsurf=0, bez_decymacji=True)


# =========================================================================== KRÓL TOPIELI — Kirys Króla Topieli (Wojownik)
# Ikona (bagno_4_legendy.jpg, pole 268,40–505,275): brązowy napierśnik; wysoki kołnierz (w środku turkus); szeroki brązowy
# karczek w serek od barków do wielkiej perły na mostku, na karczku rząd srebrnych nitów, perły na złączu z naramiennikami;
# dwie brązowe płyty piersi oddzielone pionowym paskiem, na każdej turkusowy świecący znak (fala); poniżej łuk ramy
# i brzuch z turkusowych łusek ryby (ciemny obrys, jaśniejszy środek) w czterech rzędach w cegiełkę; brązowy pas u dołu
# z wcięciem na środku. Naramienniki: brązowe płyty warstwami, na wierzchu jasnoturkusowa muszla-przegrzebek z żebrami.
# Odwzorowanie: płyty jako płaty z poduszką na tunice (szczeliny w tonie ciemnego turkusu pod łuskami), łuski jako
# osobne dachówki (luska z serii Dżungli), karczek i rama jako płaty/wałki, nity i perły w bryle, znaki — Swiec_Woda;
# plecy: dwie płyty łopatek ze znakami, rzędy łusek, pas. Kołnierz stojący tylko jako wałek przy szyi (hełm Pawła
# zasłania kark od y 2,0).
PF_KT = {"pj": "FFFFFF", "pd": "B4C2C8", "ab": "8E5E3C"}
KT_G = 0.05


def _kt_ton_tuniki(s, y, u, v, r):
    if r == "wew":
        return "c"
    if r == "rant":
        return "ad"
    return "td" if y < 1.43 else "a"


def _kt_plyta(S, dol, gora, lewa, prawa, h, nu=9, nv=7):
    """Płyta piersi / łopatki: brąz z poduszką (najgrubsza w środku), jaśniejsza góra, ciemny rant."""
    def grub(S_, Y_, U_, V_):
        return 0.03 + 0.03 * np.sin(np.pi * np.clip(U_, 0, 1)) ** 0.7 * np.sin(np.pi * np.clip(V_, 0, 1)) ** 0.7

    def tn(s, y, u, v, r):
        if r != "zew":
            return "ad"
        return "aj" if v > 0.62 and 0.12 < u < 0.88 else "a"
    return plat(S, T, dol, gora, lewa, prawa, h, grub, tn, nu=nu, nv=nv, subsurf=1, brzeg=0.08)


def _kt_lusek(S, srodek, rzedy, W=0.23, HG=0.14, g=KT_G, boki=True):
    """Rzędy łusek ryby wokół s = srodek (0 przód, 1 plecy); wyższe rzędy na niższych (jak dachówki)."""
    cz = []
    ws = W / K_S
    kw = dict(ton="t", jasny="tj", ciemny="td", rant="td", spod="td", obwodka="td", n_luk=5)
    for j, yt in enumerate(sorted(rzedy)):
        k0 = 0.5 if (len(rzedy) - 1 - j) % 2 else 0.0
        h0 = g - 0.01 + 0.005 * j
        for k in np.arange(-5, 5.5, 1.0) + k0:
            sc = srodek + k * ws
            if KD._miesci(sc, yt, HG, ws / 2.0):
                cz.append(KD.luska(S, sc, yt, W, HG, h0, 0.035, 0.016, 0.05, **kw))
        if boki and srodek == 0.0 and yt < 1.36:                 # boki pod pachą: płaskie łuski (ramię wisi blisko)
            for sc in (0.5, -0.5):
                cz.append(KD.luska(S, sc, yt + 0.015, 0.2, HG, g - 0.012, 0.01, 0.012, 0.026, **kw))
    return cz


def krol_klata():
    LG = _lg()
    S, SO, SN = "Klata", "Swiec_Woda", "Naramiennik"
    g = KT_G
    szyja = ((0.0, 1.62), (0.07, 1.69), (0.13, 1.765), (0.18, 1.825))
    cz = [KB.spod_nizki(S, "c", "c")]
    cz.append(LW.tunika_przod(S, g, _kt_ton_tuniki, szyja=szyja, nu=8, nv=6))
    cz.append(LW.tunika_tyl(S, g, _kt_ton_tuniki, nu=9, nv=6))
    cz += LW.lamowka_pach(S, g, "ad", 0.024, yg=1.825)
    # 1) płyty piersi: od pionowego paska (s 0,035) do pachy, od łuku ramy (y ≈ 1,37) do karczka
    yb = lambda s_: 1.37 + 0.06 * (s_ / 0.38) ** 2                    # łuk dołu płyty (ku pasze wyżej)
    sd = [0.035, 0.13, 0.24, 0.33]
    dol = [(s_, yb(s_)) for s_ in sd]
    gora = [(0.035, 1.585), (0.16, 1.665), (0.285, 1.745)]
    lewa = [(0.035, yb(0.035)), (0.035, 1.585)]
    ys_p = list(np.linspace(yb(0.33), 1.745, 5))
    prawa = [(min(0.33, LW._e_pachy(y) - 0.035), y) for y in ys_p]
    prawa[-1] = gora[-1]
    pp = _kt_plyta(S, dol, gora, lewa, prawa, g - 0.004)
    cz += [pp, lustro_siatki(pp)]
    # rama: łuk pod płytami i pionowy pasek mostka (wałki z jasnym wierzchem)
    tt_a = [{"ny": [0.35, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.4], "ton": "ad"}]
    rama_l = sciezka(S, T, [(0.0, yb(0.0) - 0.008)] + [(s_, yb(s_) - 0.008) for s_ in sd[1:]] +
                     [(LW._e_pachy(1.43) - 0.03, 1.43)], g + 0.022, 0.03, "a", segm=6, ile=10, stala=False, tony=tt_a)
    cz += [rama_l, lustro(rama_l)]
    cz.append(sciezka(S, T, [(0.0, 1.37), (0.0, 1.47), (0.0, 1.57)], g + 0.024, 0.034, "a", segm=6, ile=6,
                      stala=False, tony=tt_a))
    # 2) karczek w serek: szeroki pas od barku do mostka (na górnych brzegach płyt), nity w rzędzie
    def tk(s, y, u, v, r):
        if r != "zew":
            return "ad"
        return "aj" if v > 0.6 else "a"
    kd = [(0.0, 1.575), (0.15, 1.66), (0.29, 1.745)]
    kg = [(0.0, 1.665), (0.12, 1.74), (0.255, 1.82)]
    ka = plat(S, T, kd, kg, [kd[0], kg[0]], [kd[-1], kg[-1]], g + 0.022, 0.04, tk, nu=6, nv=3, subsurf=1, brzeg=0.12)
    cz += [ka, lustro_siatki(ka)]
    for t in (0.22, 0.44, 0.66, 0.88):
        s_ = 0.0 + 0.275 * t
        y_ = 1.62 + 0.162 * t
        for zn in (1, -1):
            cz.append(nit(S, T, zn * s_, y_, g + 0.062, 0.026, "m"))
    # wałek przy szyi (stojący kołnierz w skrócie: brąz, w środku turkus) — przód i kark
    tt_k = [{"ny": [0.4, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.2], "ton": "td"}]
    wk = sciezka(S, T, [(0.0, 1.675), (0.06, 1.715), (0.12, 1.77), (0.17, 1.815), (0.24, 1.83), (0.3, 1.815)],
                 g + 0.05, 0.045, "a", segm=8, ile=12, stala=False, tony=tt_k)
    cz += [wk, lustro(wk)]
    cz.append(sciezka(S, T, [(0.68, 1.8), (0.85, 1.77), (1.0, 1.76), (1.15, 1.77), (1.32, 1.8)], g + 0.01, 0.05, "a",
                      segm=8, ile=10, stala=False, tony=tt_k))
    # 3) wielka perła na mostku (złącze karczka)
    cz.append(perla(S, T, 0.0, 1.585, g + 0.05, 0.075))
    # 4) łuski brzucha (przód) i pleców
    cz += _kt_lusek(S, 0.0, [1.395, 1.31, 1.225, 1.14])
    cz += _kt_lusek(S, 1.0, [1.41, 1.325, 1.24, 1.155])
    # 5) pas u dołu z wcięciem na środku (przód) i z tyłu
    def tp(s, y, u, v, r):
        if r != "zew":
            return "ad"
        return "aj" if v > 0.78 else ("ad" if v < 0.16 else "a")
    hp = g + 0.012
    d_p = [(-0.5, 0.965), (-0.3, 0.945), (-0.09, 0.935), (-0.035, 0.935), (0.0, 0.975), (0.035, 0.935),
           (0.09, 0.935), (0.3, 0.945), (0.5, 0.965)]
    cz.append(plat(S, T, d_p, [(-0.5, 1.06), (0.0, 1.06), (0.5, 1.06)], [(-0.5, 0.965), (-0.5, 1.06)],
                   [(0.5, 0.965), (0.5, 1.06)], hp, 0.045, tp, nu=17, nv=4, subsurf=1, brzeg=0.1))
    cz.append(plat(S, T, [(0.5, 0.965), (0.7, 0.945), (1.0, 0.935), (1.3, 0.945), (1.5, 0.965)],
                   [(0.5, 1.07), (1.0, 1.07), (1.5, 1.07)], [(0.5, 0.965), (0.5, 1.07)], [(1.5, 0.965), (1.5, 1.07)],
                   hp, 0.045, tp, nu=14, nv=4, subsurf=1, brzeg=0.1))
    for x in (-0.42, -0.22, 0.22, 0.42):
        y_ = 1.005
        cz.append(nit(S, T, T.s_z_x(x, y_), y_, hp + 0.045, 0.024, "m"))
    # 6) plecy: płyty łopatek z ramą, karczek pleców z nitami
    ybt = lambda d: 1.43 + 0.05 * (d / 0.36) ** 2
    dd = [0.035, 0.14, 0.25, 0.33]
    dol = [(1.0 - d, ybt(d)) for d in dd][::-1]
    ys_t = list(np.linspace(ybt(0.33), 1.7, 5))
    lewa = [(1.0 - min(0.33, LW._e_pachy(y) - 0.035), y) for y in ys_t]
    gora = [(lewa[-1][0], 1.7), (0.86, 1.705), (1.0 - 0.035, 1.705)]
    prawa = [(1.0 - 0.035, ybt(0.035)), (1.0 - 0.035, 1.705)]
    dol[0] = lewa[0]
    pt = _kt_plyta(S, dol, gora, lewa, prawa, g - 0.004)
    cz += [pt, lustro_siatki(pt)]
    rama_t = sciezka(S, T, [(1.0, ybt(0.0) - 0.008)] + [(1.0 - d, ybt(d) - 0.008) for d in dd[1:]] +
                     [(1.0 - LW._e_pachy(1.48) + 0.03, 1.48)], g + 0.022, 0.03, "a", segm=6, ile=10, stala=False,
                     tony=tt_a)
    cz += [rama_t, lustro(rama_t)]
    cz.append(sciezka(S, T, [(1.0, 1.43), (1.0, 1.57), (1.0, 1.72)], g + 0.024, 0.034, "a", segm=6, ile=6,
                      stala=False, tony=tt_a))
    cz.append(sciezka(S, T, [(0.69, 1.735), (0.85, 1.715), (1.0, 1.71), (1.15, 1.715), (1.31, 1.735)], g + 0.028,
                      0.03, "a", segm=6, ile=10, stala=False, tony=tt_a))
    for s_ in (0.78, 0.9, 1.1, 1.22):
        cz.append(nit(S, T, s_, 1.716, g + 0.05, 0.024, "m"))
    # 7) świecące znaki na płytach piersi i łopatek — Swiec_Woda: sierp wzdłuż dołu płyty i w górę przy pasze
    #    (ikona: turkusowa poświata przy dolnym i zewnętrznym brzegu płyty)
    hs = g + 0.05
    for zn in (1, -1):
        cz.append(sciezka(SO, T, [(zn * 0.06, 1.46), (zn * 0.12, 1.43), (zn * 0.2, 1.435), (zn * 0.255, 1.47),
                                  (zn * 0.28, 1.53), (zn * 0.272, 1.6)], hs, 0.02, "n", segm=4, ile=6, plaska=0.7,
                          stala=False))
        cz.append(sciezka(SO, T, [(1.0 - zn * 0.07, 1.525), (1.0 - zn * 0.14, 1.49), (1.0 - zn * 0.21, 1.5),
                                  (1.0 - zn * 0.265, 1.545), (1.0 - zn * 0.275, 1.62)], hs, 0.02, "n", segm=4, ile=5,
                          plaska=0.7, stala=False))
    # 8) naramiennik: płyty Pawła (warstwy), na wierzchu muszla-przegrzebek z żebrami, perła na złączu z karczkiem
    TN = tors_naramiennika(niski=0.03)
    cz += naramiennik_niski(SN, "a", "aj", rant="ad", spod="c", obniz=0.03, plyty=True)
    cz.append(muszla(SN, TN, 0.97, 1.4, (0.12, 0.26), (-0.04, 0.5), 0.004, nrib=7, g0=0.028, g1=0.034))
    cz.append(perla(SN, TN, 0.44, 0.95, 0.0, 0.07))
    p_isk = T.p(0.0, 1.45, g + 0.08)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4800}, SO: {"kosc": "UpperTorso", "budzet": 380, "neon": "7AD2F2"},
              SN: {"kosc": "LeftUpperArm", "budzet": 1300, "para": "y180"}}
    prz = LG.KT.rzecz("klata", "Kirys Króla Topieli", "Drowned King Cuirass", (268, 40, 505, 275), siatki, cz,
                      {"Efekt_Iskry": (0.0, 1.45, round(float(p_isk[2]), 3))}, {SO: {"neon": "7AD2F2", "puls": 0.6}},
                      "puls,aura", zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA,
                      przechodzi=SZ.RAMIE_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PF_KT, m="C9D2D6")
    return prz


KN.KLATY["legenda_krol_topieli"] = krol_klata


# =========================================================================== wspólne: zawijasy (haft)
spirala = __import__("swiat.postacie.klaty_nowe_bagno_mag", fromlist=["spirala"]).spirala


def spirala_3d(S, c, X, Y, r, ton, zwoje=1.3, start=0.0, kier=1, ile=10, grub=0.016, plask=0.6):
    """Spirala (zawijas haftu) w płaszczyźnie (X, Y) o środku c — na fałdzie peleryny albo na boku bryły."""
    pts = []
    for k in range(ile + 1):
        t = k / float(ile)
        a = math.radians(start) + kier * 2.0 * math.pi * zwoje * t
        rho = r * (0.18 + 0.82 * t)
        pts.append(tuple(np.round(np.asarray(c, float) + X * rho * math.cos(a) + Y * rho * math.sin(a), 4)))
    return loft(S, pts, grub, grub * plask, ton, segm=4, kopula=0.6, ile=ile + 2)


def zawijas_peleryny(P, i, t, r, ton, kier=1, start=0.0, wys=0.004):
    """Zawijas na grzbiecie fałdy `i` peleryny Plaszcz w `t` (w siatce członu, rusza się z nim)."""
    k = P._kat(i)
    c = np.array(P.punkt(i, t, wys))
    X = np.array([math.cos(k), 0.0, math.sin(k)])
    return spirala_3d(P.siatka(t), c, X, np.array([0.0, 1.0, 0.0]), r, ton, kier=kier, start=start)


# =========================================================================== ŁOWCA BŁĘDNYCH OGNIKÓW — Strój Łowcy (Zwiadowca)
# Ikona (bagno_4_legendy.jpg, pole 268,340–500,605): ciemnozielona peleryna z kapturem opada z barków po bokach i z tyłu
# (u dołu, w rogach, srebrne zawijasy); pod nią czarna kopertowa tunika: szare klapy w serek, prawa poła zachodzi
# skośnie na lewą; szeroka szara szarfa w pasie; pod szarfą fartuch z przodu i poły po bokach, rozcięte, ze srebrnymi
# zawijasami nad jaśniejszym rąbkiem. Odwzorowanie: kaptur i kołnierz na barkach daje hełm Pawła (SZ.kaptur), klata —
# tunika (szata z połami, T_KA/T_SD), zakładka skośną klapą, szarfa płatem dookoła z węzłem (Swiec_Ognik — błędny
# ognik w zapince, interfejs Pawła), fartuch i poły z rozcięciami (latarnia z pasa Pawła wisi w rozcięciu), peleryna
# z fałdami na plecach (szablon Plaszcz, spod kołnierza kaptura) z zawijasami w dolnych rogach.
PF_LO = {"mj": "C4CCD0"}


def lowca_klata():
    LG = _lg()
    S, SD, SO = "Szata", "Szata_Dol", "Swiec_Ognik"
    TT, TS, G = KN.T_KA, KN.T_SD, 0.055
    lewa = [(0.012, 0.955), (0.012, 1.42), (0.06, 1.62), (0.13, 1.83)]
    dol_p = [(0.012, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    ton_t = lambda s, y, u, v, r: "kd" if r != "zew" else ("kd" if 0.43 < kat_s(s) < 0.57 else "k")

    def ton_p(s, y, u, v, r):                                  # poły: jaśniejszy rąbek u dołu
        if r != "zew":
            return "kd"
        return "kj" if v < 0.2 else "k"
    sb = lambda y: TS.s_z_x(0.62, y)                             # brzeg poły bocznej (rozcięcie z latarnią)
    sf = lambda y: TS.s_z_x(0.4, y)                              # brzeg fartucha
    cz = [KL.podszewka(S, TT, "kd", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += KL.poly_szaty(S, SD, TT, TS, G, ton_t, ton_p, lewa, dol_p, dol_t, ygor=1.83, sV=0.13, sa=sb, gs=0.045,
                        nu=7, nv=8, nut=10, nvt=6, nus=18, nvs=6)
    # 1) zakładka: prawa poła (strona +X) zachodzi skośnie przez mostek na lewą — od szyi (+X) do szarfy (−X)
    lap = lambda y: -0.2 + 0.33 * (y - 1.09) / (1.83 - 1.09)      # brzeg zakładki (s) na wysokości y
    ys_l = list(np.linspace(1.09, 1.83, 6))
    zak = plat(S, TT, [(lap(1.09), 1.09), (0.2, 1.09), (0.5, 1.09)], [(lap(1.83), 1.83), (0.2, 1.825), (0.28, 1.795), (0.335, 1.745)],
               [(lap(y), y) for y in ys_l], KL.pacha(0.5, 1.09, 1.745, 0.335), G - 0.004, 0.032,
               lambda s, y, u, v, r: "kd" if r != "zew" else ("kd" if 0.43 < kat_s(s) < 0.57 else "k"), nu=8, nv=7,
               subsurf=1, brzeg=0.06)
    cz.append(zak)
    # klapy (szare pasy): wierzchnia wzdłuż brzegu zakładki, spodnia wzdłuż dekoltu po stronie −X (widać ją nad zakładką)
    tk = lambda s, y, u, v, r: "md" if r != "zew" else ("mj" if u < 0.35 else "m")
    w = 0.052
    cz.append(plat(S, TT, [(lap(1.09), 1.09), (lap(1.09) + w, 1.09)], [(lap(1.83), 1.83), (lap(1.83) + w, 1.83)],
                   [(lap(y), y) for y in ys_l], [(lap(y) + w, y) for y in ys_l], G + 0.024, 0.024, tk, nu=3, nv=7,
                   subsurf=1, brzeg=0.15))
    ys_u = list(np.linspace(1.42, 1.83, 5))
    su = lambda y: float(np.interp(y, [1.42, 1.62, 1.83], [0.012, 0.06, 0.13]))
    cz.append(plat(S, TT, [(-su(1.42) - w, 1.42), (-su(1.42), 1.42)], [(-su(1.83) - w, 1.83), (-su(1.83), 1.83)],
                   [(-su(y) - w, y) for y in ys_u], [(-su(y), y) for y in ys_u], G - 0.002, 0.024,
                   lambda s, y, u, v, r: "md" if r != "zew" else "m", nu=3, nv=5, subsurf=1, brzeg=0.15))
    # 2) szarfa dookoła (przód i plecy), jaśniejszy wierzch, ciemne brzegi; węzeł z ognikiem w zapince
    ts = lambda s, y, u, v, r: "kd" if r != "zew" else ("kd" if v < 0.1 else ("md" if 0.45 < v < 0.58 else "kj"))
    hz = G + 0.026
    cz.append(plat(S, TT, *prostokat(-0.5, 0.5, 0.955, 1.115, 16), hz, 0.042, ts, nu=16, nv=5, subsurf=1, brzeg=0.1))
    cz.append(plat(S, TT, *prostokat(0.5, 1.5, 0.95, 1.11, 16), hz, 0.042, ts, nu=16, nv=5, subsurf=1, brzeg=0.1))
    sk = TT.s_z_x(-0.16, 1.04)
    P, N = TT.punkt_i_normalna(sk, 1.035)
    cw = P + N * (hz + 0.07)
    cz.append(kula(S, tuple(np.round(cw, 4)), 0.1, "kj", skala=(1.1, 0.5, 0.85), rot=KM._rot_normalna(N), segm=10,
                   n=6, tony=[{"ny": [0.4, 1.0], "ton": "md"}, {"ny": [-1.0, -0.45], "ton": "kd"}]))
    for zn in (1, -1):                                          # końce węzła: dwa płaskie pasma w dół
        p0 = TT.p(sk + zn * 0.035, 1.0, hz + 0.05)
        p1 = TT.p(sk + zn * 0.06, 0.965, hz + 0.06)
        cz.append(loft(S, [p0, p1], [0.05, 0.04], [0.016, 0.014], "kj", segm=6, szer=(1, 0, 0), kopula=0.5,
                       bez_decymacji=True, tony=[{"ny": [-1.0, -0.4], "ton": "kd"}]))
    pg = cw + N * 0.06
    cz.append(SZ.lisc(S, tuple(np.round(cw + N * 0.03 - np.array([0, 0.045, 0]), 4)),
                      tuple(np.round(cw + N * 0.03 + np.array([0, 0.06, 0]), 4)), 0.045, "m", szer=(1, 0, 0),
                      grub=0.012))
    cz.append(klejnot(SO, tuple(np.round(pg, 4)), 0.045, 0.062, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    # 3) fartuch z przodu (między rozcięciami) i ciemny spód w rozcięciach; srebrne zawijasy nad rąbkiem
    yd = 0.42
    ys_f = list(np.linspace(yd, 0.99, 6))
    cz.append(plat(SD, TS, [(-sf(yd), yd), (0.0, yd), (sf(yd), yd)], [(-sf(0.99), 0.99), (0.0, 0.99), (sf(0.99), 0.99)],
                   [(-sf(y), y) for y in ys_f], [(sf(y), y) for y in ys_f], 0.0, 0.045, ton_p, nu=7, nv=6, subsurf=0,
                   brzeg=0.05))
    hzw = 0.045 + 0.004
    for zn in (1, -1):
        cz.append(spirala(SD, TS, zn * 0.075, 0.5, 0.055, "m", hzw, zwoje=1.25, start=90 + zn * 90, kier=-zn,
                          ile=10, grub=0.013))
        s_b = TS.s_z_x(0.74, 0.5)
        cz.append(spirala(SD, TS, zn * s_b, 0.5, 0.055, "m", hzw, zwoje=1.25, start=90 - zn * 90, kier=zn, ile=10,
                          grub=0.013))
    # 4) bez narzutki na ramieniu: kołnierz kaptura Pawła (SZ.kaptur) sam okrywa barki aż do y ≈ 1,63 nad ramieniem —
    #    narzutka i stara kopuła naramiennika siedziały w nim (jak w Pierzastej Pelerynie, 0,36)
    # 5) peleryna z fałdami na plecach (kołysze się), zawijasy w dolnych rogach
    # peleryna zaczyna się pod kołnierzem kaptura (jego kopuła schodzi na plecach do y ≈ 1,6) — wyżej siedziała w nim
    Pl = SZ.Plaszcz(ton="ad", jasny="a", rant=None, ile=7, fala=0.08, y0=1.6)
    cz += Pl.czesci()
    for i, kier in ((0, 1), (1, 1), (5, -1), (6, -1)):
        cz.append(zawijas_peleryny(Pl, i, 0.86 if i in (0, 6) else 0.8, 0.07, "m", kier=kier,
                                   start=90 if kier > 0 else 90))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3000}, SO: {"kosc": "UpperTorso", "budzet": 60, "neon": "6DF3D8"},
              SD: {"kosc": "LowerTorso", "budzet": 1250}, **Pl.siatki(budzet=(950, 1050))}
    prz = LG.LO.rzecz("klata", "Strój Łowcy Błędnych Ogników", "Wisp Hunter Garb", (268, 340, 500, 605), siatki, cz,
                      {"Efekt_Iskry": tuple(round(float(v), 3) for v in pg + N * 0.08)},
                      {SO: {"neon": "6DF3D8", "puls": 0.7}}, "puls", zakrywa=["UpperTorso"],
                      przechodzi=LG.SZATA_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PF_LO)
    return prz


KN.KLATY["legenda_lowca_ognikow"] = lowca_klata


# =========================================================================== wspólne: runy i mech
kepa = __import__("swiat.postacie.klaty_nowe_bagno_mag", fromlist=["kepa"]).kepa


def runa_na(S, TT, sc, yc, znak, rozm, h, ton="n", r=0.014):
    """Runa (kreski z SZ.RUNY) leżąca na powierzchni TT, środek (sc, yc), wysokość 2·rozm studa: wałki o 4 ścianach
    z płaskimi końcami, pierścień tylko w każdym punkcie kreski (runy świecą, siatka Swiec_* nie ma Decimate)."""
    cz = []
    for kreska in SZ.RUNY[znak]:
        pts = [TT.p(sc + px * rozm * 0.6 / K_S, yc + py * rozm, h) for px, py in kreska]
        cz.append(loft(S, pts, r, r * 0.7, ton, segm=4, konce=("plaski", "plaski"), bez_decymacji=True))
    return cz


def runa_walec(S, X0, R, kat_c, yc, znak, rozm, ton="n", r=0.011, wys=0.006):
    """Runa na walcu (mankiet rękawa o osi x = X0, promień R): kąt kat_c (stopnie, 0 = przód +Z)."""
    cz = []
    for kreska in SZ.RUNY[znak]:
        pts = []
        for px, py in kreska:
            a = math.radians(kat_c) + px * rozm * 0.6 / R
            pts.append((round(X0 + (R + wys) * math.sin(a), 4), round(yc + py * rozm, 4),
                        round((R + wys) * math.cos(a), 4)))
        cz.append(loft(S, pts, r, r * 0.7, ton, segm=4, konce=("plaski", "plaski"), szer=(0, 1, 0),
                       bez_decymacji=True))
    return cz


def mech(s, y, faza=0.0):
    """Wzór mchu 0…1 (kępki): do grubości płata (wypukłości) i tonów (jaśniejsze czubki, ciemne dołki)."""
    s = np.asarray(s, float)
    y = np.asarray(y, float)
    return 0.5 + 0.5 * np.sin(17.0 * s + 2.3 * np.sin(9.0 * y + faza)) * np.cos(13.0 * y + 1.9 * np.sin(11.0 * s))


def ton_mchu(wew="c", rant="ad", ton="a", jasny="ak", pas=None):
    """Ton płata mchu: jednolity z delikatnie jaśniejszymi kępkami (wzór `mech`; mocny kontrast dawał „moro”)."""
    def f(s, y, u, v, r):
        if r == "wew":
            return wew
        if r == "rant":
            return rant
        if pas:
            k = pas(s, y, u, v)
            if k:
                return k
        return jasny if float(mech(s, y)) > 0.78 else ton
    return f


def grub_mchu(g, cienko=0.04, wzgl=0.4):
    """Grubość płata mchu: pełna z przodu i z tyłu, cieńsza pod pachą, z kępkami (± wzgl)."""
    def f(s, y, u, v):
        return (cienko + (g - cienko) * KL._bok(s)) * (1.0 - wzgl * 0.5 + wzgl * mech(s, y))
    return f


# =========================================================================== ARCYDRUID PRADAWNEJ ROPUCHY — Szata Arcydruida (Mag)
# Ikona (bagno_4_legendy.jpg, pole 262,650–500,910): szata z jasnozielonego, kudłatego mchu do kolan; wysoki mszysty
# kołnierz-kaptur za głową z listkami na rogach; z przodu rozcięcie z ciemnym wnętrzem, wzdłuż obu brzegów szerokie
# złote pasy z runami (od złotej zapinki-rombu pod szyją do dołu); rękawy do łokci rozszerzone, złoty mankiet z runami,
# ciemne wnętrze; dół poszarpany kępami mchu. Odwzorowanie: płaty szaty z kępkami w bryle i w tonach (wzór `mech` —
# po uwadze o gładkim mchu Szaty z Mchu), kołnierz stojący za głową (T_KO) z kępami i listkami, wałek kęp wzdłuż
# dekoltu, złote pasy płatami, runy świecące (Swiec_Runy, Swiec_RunyRekawa — interfejs Pawła: neon E8FF7E, puls),
# romb zapinki w bryle, poły z poszarpanym dołem i kępami.
PF_AD = {"ak": "5E8A3A", "zk": "8A6A1E"}


def arcydruid_klata():
    LG = _lg()
    S, SD, SR, SRG, SO, SOR = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora", "Swiec_Runy", "Swiec_RunyRekawa"
    TT, TS, TK, G = KN.T_KA, KN.T_SD, KN.T_KO, 0.065
    se = lambda y: float(np.interp(y, [0.955, 1.3, 1.6, 1.7], [0.05, 0.036, 0.016, 0.006]))     # brzeg rozcięcia
    bw = 0.07                                                                                # szerokość złotego pasa
    sa = lambda y: 0.05 + 0.035 * float(np.clip((0.99 - y) / 0.57, 0.0, 1.0))               # rozcięcie pół
    lewa = [(se(0.955), 0.955), (se(1.3), 1.3), (se(1.6), 1.6), (0.035, 1.72), (0.13, 1.83)]
    dol_p = [(se(0.955), 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    tm = ton_mchu()
    cz = [KL.podszewka(S, TT, "c", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += KL.kamizelka(S, TT, (tm, tm), (grub_mchu(G), grub_mchu(G)), lewa, dol_p, dol_t, ygor=1.83, sV=0.13,
                       nu=12, nv=12, nut=18, nvt=10, subsurf=1)
    # 1) złote pasy wzdłuż rozcięcia (od zapinki do pasa), runy świecące
    def pas_zloty(siatka, TP, ys, sfun, h, n_v):
        tz = lambda s, y, u, v, r: "zd" if r != "zew" else ("zj" if u < 0.16 else ("zd" if u > 0.86 else "z"))
        return plat(siatka, TP, [(sfun(ys[0]) - 0.004, ys[0]), (sfun(ys[0]) + bw, ys[0])],
                    [(sfun(ys[-1]) - 0.004, ys[-1]), (sfun(ys[-1]) + bw, ys[-1])],
                    [(sfun(y) - 0.004, y) for y in ys], [(sfun(y) + bw, y) for y in ys], h, 0.03, tz, nu=4, nv=n_v,
                    subsurf=1, brzeg=0.14)
    pg = pas_zloty(S, TT, list(np.linspace(0.955, 1.7, 7)), se, G - 0.006, 8)
    cz += [pg, lustro_siatki(pg)]
    hr = G - 0.006 + 0.03
    for zn, znaki in ((1, ("R", "F", "K")), (-1, ("Z", "S", "X"))):
        for y, zk in zip((1.54, 1.34, 1.14), znaki):
            cz += runa_na(SO, TT, zn * (se(y) + bw * 0.5), y, zk, 0.052, hr, r=0.013)
    # 2) zapinka-romb pod szyją (złoto, ciemny środek)
    Pz, Nz = TT.punkt_i_normalna(0.0, 1.715)
    cz.append(klejnot(S, tuple(np.round(Pz + Nz * (G + 0.03), 4)), 0.085, 0.12, "z", segm=4,
                      skala=(1.0, 1.0, 0.42), tony=[]))
    cz.append(klejnot(S, tuple(np.round(Pz + Nz * (G + 0.058), 4)), 0.042, 0.06, "zk", segm=4, skala=(1.0, 1.0, 0.5)))
    # 3) wałek kęp mchu wzdłuż dekoltu (przód) i po karku — pod kołnierzem
    rng = np.random.default_rng(7)
    for zn in (1, -1):
        for k, (s_, y_) in enumerate(((0.05, 1.75), (0.105, 1.805), (0.17, 1.83), (0.235, 1.825), (0.3, 1.79))):
            r_ = 0.09 + 0.025 * rng.random()
            cz.append(kepa(S, TT, zn * s_, y_ - 0.02, G - 0.015, r_, "a" if k % 2 else "ak", plask=0.62, segm=6, n=3,
                           jasny="aj"))
    # 4) kołnierz stojący za głową: mszysty (kępki), zielony środek, kępy na brzegu, listki na rogach
    ko = [(0.6, 2.12), (0.78, 2.26), (1.0, 2.3), (1.22, 2.26), (1.4, 2.12)]
    kd = [(0.61, 1.95), (0.8, 1.8), (1.0, 1.74), (1.2, 1.8), (1.39, 1.95)]
    tk = ton_mchu(wew="ad", rant="a")
    cz.append(plat(S, TK, kd, ko, [(0.61, 1.95), (0.6, 2.12)], [(1.39, 1.95), (1.4, 2.12)], 0.0,
                   lambda S_, Y_, U_, V_: 0.05 * (0.75 + 0.5 * mech(S_, Y_)), tk, nu=14, nv=6, subsurf=1))
    for k, s_ in enumerate(np.linspace(0.62, 1.38, 9)):
        y_ = float(np.interp(s_, [p[0] for p in ko], [p[1] for p in ko])) - 0.03
        cz.append(kepa(S, TK, s_, y_, 0.02, 0.095 + 0.025 * ((k * 5) % 3) / 2.0, "a" if k % 2 else "ak", plask=0.7,
                       segm=6, n=3, jasny="aj"))
    for zn in (1, -1):
        s_ = 1.0 - zn * 0.39
        p0 = np.array(TK.p(s_, 2.08, 0.06))
        cz.append(SZ.lisc(S, tuple(np.round(p0, 4)), tuple(np.round(p0 + np.array([-zn * 0.12, 0.2, 0.05]), 4)), 0.075,
                          "l", szer=(0.0, 0.0, 1.0), grub=0.016, tony=[{"t": [0.0, 0.5], "ton": "aj"}]))
        cz.append(SZ.lisc(S, tuple(np.round(p0, 4)), tuple(np.round(p0 + np.array([-zn * 0.2, 0.08, 0.12]), 4)), 0.06,
                          "aj", szer=(0.0, 1.0, 0.0), grub=0.014))
    # 5) poły pod pasem: mech z kępkami, poszarpany dół, złote pasy przy rozcięciu z runami
    yd = 0.42
    hem = []
    s_l, s_r = sa(yd), 2.0 - sa(yd)
    n_h = 26
    for k in range(n_h + 1):
        s_ = s_l + (s_r - s_l) * k / n_h
        hem.append((s_, yd + (0.0 if k % 2 == 0 else 0.05 + 0.02 * ((k * 7) % 3) / 2.0)))
    ys_s = list(np.linspace(yd, 0.99, 6))
    tmp = ton_mchu(wew="ad")
    cz.append(plat(SD, TS, hem, [(sa(0.99), 0.99), (1.0, 0.99), (2.0 - sa(0.99), 0.99)], [(sa(y), y) for y in ys_s],
                   [(2.0 - sa(y), y) for y in ys_s], 0.0, lambda S_, Y_, U_, V_: 0.05 * (0.75 + 0.5 * mech(S_, Y_, 1.0)),
                   tmp, nu=n_h + 1, nv=6, subsurf=1, brzeg=0.04))
    cz.append(plat(SD, TS, *prostokat(-0.13, 0.13, 0.45, 0.92, 4), -0.02, 0.03, lambda s, y, u, v, r: "c", nu=4,
                   nv=4, subsurf=0))
    pd_ = pas_zloty(SD, TS, list(np.linspace(0.445, 0.99, 6)), sa, 0.046, 6)
    cz += [pd_, lustro_siatki(pd_)]
    for zn, znaki in ((1, ("T", "I")), (-1, ("V", "L"))):
        for y, zk in zip((0.6, 0.5), znaki):
            cz += runa_na(SO, TS, zn * (sa(y) + bw * 0.5), y, zk, 0.045, 0.046 + 0.03, r=0.013)
    # kępy mchu wzdłuż dołu (co druga szpica)
    for k in range(1, n_h, 4):
        s_, y_ = hem[k]
        if abs(((s_ + 1.0) % 2.0) - 1.0) < 0.17:
            continue
        cz.append(kepa(SD, TS, s_, y_ + 0.04, 0.025, 0.075, "ak" if k % 2 else "a", plask=0.65, segm=6, n=3,
                       jasny="aj"))
    # 6) rękawy: górny mszysty, dolny dzwon do łokcia, szeroki złoty mankiet z runami (Swiec_RunyRekawa), ciemne wnętrze
    cz += SZ.rekaw_gora(SRG, "a", "aj", "ad")
    X0 = 0.875
    cz.append(loft(SR, [(X0, 1.47, 0), (X0, 1.36, 0), (X0, 1.24, 0), (X0, 1.16, 0)], [0.3, 0.32, 0.37, 0.41],
                   [0.3, 0.32, 0.37, 0.41], "a", n=2.4, segm=18, konce=("kopula", "plaski"), kopula=0.25, ile=8,
                   tony=[{"ny": [0.6, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.6], "ton": "ad"}]))
    cz.append(loft(SR, [(X0, 1.18, 0), (X0, 1.11, 0), (X0, 1.03, 0)], [0.43, 0.445, 0.45], [0.43, 0.445, 0.45], "z",
                   n=2.4, segm=20, konce=("plaski", "plaski"), ile=0, bez_decymacji=True,
                   tony=[{"y": [1.155, 1.2], "ton": "zj"}, {"y": [1.0, 1.05], "ton": "zd"},
                         {"koniec": True, "ny": [-1.0, -0.3], "ton": "c"}, {"koniec": True, "ny": [0.3, 1.0], "ton": "zj"}]))
    cz += runa_walec(SOR, X0, 0.447, 0.0, 1.105, "F", 0.036, r=0.012)
    p_isk = TT.p(0.0, 1.45, G + 0.15)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 2900}, SO: {"kosc": "UpperTorso", "budzet": 700, "neon": "E8FF7E"},
              SD: {"kosc": "LowerTorso", "budzet": 1200}, SR: {"kosc": "LeftLowerArm", "budzet": 620, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 350, "para": "x"},
              SOR: {"kosc": "LeftLowerArm", "budzet": 150, "neon": "E8FF7E", "para": "x"}}
    prz = LG.AD.rzecz("klata", "Szata Arcydruida Pradawnej Ropuchy", "Ancient Toad Archdruid Robe",
                      (262, 650, 500, 910), siatki, cz, {"Efekt_Iskry": tuple(round(float(v), 3) for v in p_isk)},
                      {SO: {"neon": "E8FF7E", "puls": 0.8}, SOR: {"neon": "E8FF7E", "puls": 0.8}}, "puls,aura",
                      zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=LG.SZATA_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PF_AD)
    return prz


KN.KLATY["legenda_arcydruid"] = arcydruid_klata


# =========================================================================== JAGUAR CIENIA — Peleryna Jaguara Cienia (Zwiadowca)
# Ikona (dzungla_4_legendy.jpg, pole 300,285–570,580): czarna peleryna w złote cętki-rozety (otwarte pierścienie
# i kropki), fioletowa podszewka; na barkach czarne naramienniki ze złotą lamówką i złotymi kropkami; pod szyją złoty
# łańcuszek z dwiema okrągłymi zapinkami; fioletowy dym to efekt (aura). Odwzorowanie: ciemnofioletowa tunika (wnętrze
# peleryny) z przodu, przednie poły peleryny płatami na piersi po bokach (fioletowy spód i rant), cętki świecące na
# połach (Swiec_Cetki — interfejs Pawła), łańcuszek z ogniwami i dwie zapinki, naramienniki Pawła ze złotą lamówką
# wzdłuż brzegu i kropkami, peleryna z fałdami z tyłu (fioletowe wnętrze, złote cętki w siatce fałd).
PF_JA = {"fd": "3A2660", "fc": "2A1C44"}


def rozeta(S, TT, s, y, h, r, ton, obrot=0.0, grub=0.02, szer=0.035):
    """Cętka-rozeta: otwarty pierścień (łuk ok. 280°) leżący na powierzchni TT."""
    P, X, Y, N = _uklad(TT, s, y)
    a = math.radians(obrot)
    X2, Y2 = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
    pts, aa = [], []
    for i in range(7):
        u = i / 6.0
        k = math.radians(30.0 + 280.0 * u)
        pts.append(tuple(np.round(P + N * h + X2 * r * math.cos(k) + Y2 * r * math.sin(k), 4)))
        aa.append(szer * (0.5 + 0.5 * math.sin(math.pi * u)))
    return loft(S, pts, aa, grub, ton, segm=4, szer=tuple(np.round(N, 4)), konce=("plaski", "plaski"),
                bez_decymacji=True)


def jaguar_klata():
    LG = _lg()
    S, SO, SN = "Klata", "Swiec_Cetki", "Naramiennik"
    g = 0.045
    szyja = ((0.0, 1.66), (0.07, 1.72), (0.13, 1.785), (0.18, 1.825))
    ton_t = lambda s, y, u, v, r: "fc" if r != "zew" else ("fd" if 0.44 < kat_s(s) < 0.56 else "fc")
    cz = [KB.spod_nizki(S, "fc", "fc")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=7, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=7, nv=4))
    # 1) przednie poły peleryny: od barku po bokach piersi w dół, brzeg wewnętrzny skośnie (rozchylone ku dołowi);
    #    czarny wierzch z połyskiem, fioletowy spód i rant
    hp = g - 0.004
    sw = lambda y: float(np.interp(y, [0.955, 1.3, 1.6, 1.83], [0.22, 0.19, 0.155, 0.135]))    # wewnętrzny brzeg poły

    def tpo(s, y, u, v, r):
        if r != "zew":
            return "f"
        return "aj" if v > 0.82 else "a"
    ys_ = list(np.linspace(0.955, 1.83, 7))
    po = plat(S, T, [(sw(0.955), 0.955), (0.4, 0.95), (0.5, 0.965)], [(sw(1.83), 1.83), (0.26, 1.81), (0.335, 1.74)],
              [(sw(y), y) for y in ys_], KL.pacha(0.5, 0.965, 1.74, 0.335), hp, 0.05, tpo, nu=7, nv=9, subsurf=1,
              brzeg=0.07)
    cz += [po, lustro_siatki(po)]
    # plecy: karczek peleryny (pod fałdami) — czarny z fioletowym rantem
    cz.append(plat(S, T, [(0.665, 1.5), (1.0, 1.48), (1.335, 1.5)], [(0.665, 1.8), (1.0, 1.75), (1.335, 1.8)],
                   [(0.665, 1.5), (0.665, 1.8)], [(1.335, 1.5), (1.335, 1.8)], hp, 0.05, tpo, nu=9, nv=4, subsurf=1))
    # 2) świecące cętki na połach (Swiec_Cetki) i złote kropki
    hc = hp + 0.05
    for x, y, r, ob in ((0.46, 1.6, 0.06, 20), (0.56, 1.36, 0.065, 140), (0.45, 1.14, 0.06, 250),
                        (0.64, 1.1, 0.05, 80)):
        for zn in (1, -1):
            cz.append(rozeta(SO, T, zn * T.s_z_x(x, y), y, hc, r, "n", obrot=ob * zn))
    for x, y in ((0.5, 1.48), (0.36, 1.05), (0.6, 1.25), (0.42, 1.72)):
        for zn in (1, -1):
            cz.append(nit(S, T, zn * T.s_z_x(x, y), y, hc - 0.004, 0.026, "z", plask=0.45))
    # 3) łańcuszek z ogniwami między dwiema złotymi zapinkami (pod szyją)
    yz = 1.68
    for zn in (1, -1):
        s_ = zn * (sw(yz) + 0.03)
        P, N = T.punkt_i_normalna(s_, yz)
        c = P + N * (hc + 0.012)
        cz.append(walec_obly(S, tuple(np.round(c, 4)), 0.06, 0.035, "z", jasny="zj", ciemny="zd", segm=12,
                             rot=KM._rot_normalna(N), skos=0.35))
        cz.append(kula(S, tuple(np.round(c + N * 0.025, 4)), 0.026, "zj", segm=8, n=4, bez_decymacji=True))
    s0 = sw(yz) + 0.03
    for k in range(9):
        u = k / 8.0
        s_ = -s0 + 2 * s0 * u
        y_ = yz - 0.075 * math.sin(math.pi * u)
        P, N = T.punkt_i_normalna(s_, y_)
        c = P + N * (g + 0.022)
        cz.append(kula(S, tuple(np.round(c, 4)), 0.024, "zj" if k % 2 else "z",
                       skala=(1.0, 0.6, 0.6) if k % 2 == 0 else (0.6, 1.0, 0.6), segm=6, n=3, bez_decymacji=True))
    # 4) naramienniki: czarna kopuła Pawła, złota lamówka wzdłuż brzegu i na końcu, złote kropki
    TN = tors_naramiennika(niski=0.02)
    cz += naramiennik_niski(SN, "a", "aj", rant="ad", spod="c", obniz=0.02)
    lam = [(0.47, 0.8), (0.47, 1.0), (0.46, 1.2), (0.42, 1.36), (0.24, 1.43), (0.0, 1.45), (-0.24, 1.43), (-0.42, 1.36),
           (-0.46, 1.2), (-0.47, 1.0), (-0.47, 0.8)]
    cz.append(loft(SN, [TN.p(s_, y_, 0.0) for s_, y_ in lam], 0.04, 0.03, "z", segm=6, kopula=0.6, ile=24,
                   tony=[{"ny": [0.45, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.4], "ton": "zd"}]))
    for s_, y_ in ((0.12, 1.0), (-0.1, 1.12), (0.18, 1.24), (-0.05, 1.3), (0.3, 1.12), (-0.28, 1.0)):
        cz.append(nit(SN, TN, s_, y_, 0.0, 0.034, "z", plask=0.5))
    # 5) peleryna z fałdami z tyłu: czarna z połyskiem, fioletowe wnętrze, złote cętki w siatce fałd
    # (kąt 90° przekroju fałdy patrzy na ciało, 270° — na zewnątrz: wnętrze fioletowe, grzbiet z połyskiem)
    Pl = SZ.Plaszcz(ton="ad", jasny=None, rant=None, ile=7, fala=0.09,
                    tony=[{"kat": [35, 145], "ton": "f"}, {"kat": [248, 292], "ton": "a"}])
    cz += Pl.czesci()
    for i, t_, ob in ((1, 0.3, 0), (2, 0.16, 90), (3, 0.36, 200), (4, 0.2, 300), (5, 0.34, 40), (2, 0.62, 150),
                      (3, 0.8, 260), (4, 0.64, 20), (1, 0.74, 110), (5, 0.76, 230), (0, 0.55, 300), (6, 0.5, 60),
                      (3, 0.58, 330)):
        k = Pl._kat(i)
        c = np.array(Pl.punkt(i, t_, 0.004))
        X = np.array([math.cos(k), 0.0, math.sin(k)])
        Y = np.array([0.0, 1.0, 0.0])
        N = np.array([math.sin(k), 0.0, -math.cos(k)])
        a = math.radians(ob)
        X2, Y2 = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
        pts, aa = [], []
        for j in range(7):
            u = j / 6.0
            kk = math.radians(30.0 + 280.0 * u)
            pts.append(tuple(np.round(c + X2 * 0.065 * math.cos(kk) + Y2 * 0.065 * math.sin(kk), 4)))
            aa.append(0.04 * (0.5 + 0.5 * math.sin(math.pi * u)))
        cz.append(loft(Pl.siatka(t_), pts, aa, 0.02, "z", segm=4, szer=tuple(np.round(N, 4)),
                       konce=("plaski", "plaski"), bez_decymacji=True))
    p_isk = T.p(0.0, 1.45, g + 0.12)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 2600}, SO: {"kosc": "UpperTorso", "budzet": 500, "neon": "FFC83D"},
              SN: {"kosc": "LeftUpperArm", "budzet": 1000, "para": "y180"}, **Pl.siatki(budzet=(1050, 1250))}
    prz = LG.JA.rzecz("klata", "Peleryna Jaguara Cienia", "Shadow Jaguar Cape", (300, 285, 570, 580), siatki, cz,
                      {"Efekt_Iskry": tuple(round(float(v), 3) for v in p_isk)}, {SO: {"neon": "FFC83D", "puls": 0.6}},
                      "puls,aura", zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA,
                      przechodzi=SZ.RAMIE_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PF_JA)
    return prz


KN.KLATY["legenda_jaguar"] = jaguar_klata


# =========================================================================== PANCERNIK RUIN — Kirys Pancernika Ruin (Wojownik)
# Ikona (dzungla_4_legendy.jpg, pole 290,40–560,265): kirys z szarych kamiennych bloków (zaokrąglone sześciokąty z fazą,
# ciemne fugi, rysy), w kilku blokach świecące turkusowe runy; dół z dwóch pasów płyt jak pancerz pancernika; na barkach
# naramienniki z trzech nachodzących płyt z runą; w dekolcie ciemne wnętrze. Odwzorowanie: ciemna tunika (fugi) pod
# blokami-płatami z fazą (jasna górna faza, ciemna dolna) w rzędach w cegiełkę, rysy wałkami, runy świecące
# (Swiec_Runy, Swiec_RunyNaramiennika — interfejs Pawła: neon 3DF0E4, puls), pasy pancernika z dzielonych płyt,
# naramiennik: kopuła Pawła i trzy kamienne płyty na niej (Tors naramiennika).
RUNY_PR = dict(SZ.RUNY, U=[[(-0.5, -1), (-0.5, 0.45), (0.0, 1.0), (0.5, 0.45), (0.5, -1)]],
               Q=[[(-0.5, 0.55), (0.0, 1.0), (0.5, 0.55), (0.0, 0.0), (0.0, -0.45)], [(0.0, -0.8), (0.0, -1.0)]])


def poduszka(U, V):
    """0 na brzegu płata, 1 w środku — zaokrąglona faza kamienia."""
    return (np.sin(np.pi * np.clip(U, 0, 1)) * np.sin(np.pi * np.clip(V, 0, 1))) ** 0.45


def blok(S, TT, s0, s1, y0, y1, h, gr=0.085, faza=(0.05, 0.05), nu=5, nv=5, ton="a", jasny="aj", ciemny="ad",
         rant="ad", spod="c"):
    """Kamienny blok na powierzchni TT: sześciokąt (prostokąt s0..s1 × y0..y1 ze ściętymi narożnikami góra/dół
    o `faza`), płaski wierzch z fazą na brzegach (grubość gr w środku, połowa na brzegu), jasna górna faza, ciemna
    dolna — jak kamień z ikony."""
    sm = 0.5 * (s0 + s1)
    dol = [(s0, y0 + faza[0]), (sm, y0), (s1, y0 + faza[0])]
    gora = [(s0, y1 - faza[1]), (sm, y1), (s1, y1 - faza[1])]

    def grub(S_, Y_, U_, V_):
        return gr * (0.4 + 0.6 * poduszka(U_, V_))

    def tn(s, y, u, v, r):
        if r == "wew":
            return spod
        if r == "rant":
            return rant
        return jasny if v > 0.74 else (ciemny if v < 0.24 else ton)
    return plat(S, TT, dol, gora, [dol[0], gora[0]], [dol[-1], gora[-1]], h, grub, tn, nu=nu, nv=nv, subsurf=1,
                brzeg=0.1)


def runa_pr(S, TT, sc, yc, znak, rozm, h, ton="n", r=0.024):
    cz = []
    for kreska in RUNY_PR[znak]:
        pts = [TT.p(sc + px * rozm * 0.6 / K_S, yc + py * rozm, h) for px, py in kreska]
        cz.append(loft(S, pts, r, r * 0.7, ton, segm=4, konce=("plaski", "plaski"), bez_decymacji=True))
    return cz


def pancernik_klata():
    LG = _lg()
    S, SO, SN, SON = "Klata", "Swiec_Runy", "Naramiennik", "Swiec_RunyNaramiennika"
    g = 0.04
    szyja = ((0.0, 1.66), (0.07, 1.71), (0.13, 1.77), (0.18, 1.825))
    ton_t = lambda s, y, u, v, r: "c"
    cz = [KB.spod_nizki(S, "c", "c")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=szyja, nu=7, nv=5))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=7, nv=4))
    hb = g - 0.006
    GR = 0.09
    hr = hb + GR + 0.004                                       # wierzch bloku (runy)
    runy = []                                                   # (s, y, znak, rozm)

    # przód: A — dwa bloki piersi przy szyi, B — trzy, C — cztery (cegiełka), D — dwa pasy pancernika
    for zn in (1, -1):
        sl = lambda a: a if zn > 0 else -a
        d_ = [(sl(0.035), 1.585), (sl(0.17), 1.57), (sl(0.3), 1.6)]
        g_ = [(sl(0.035), 1.69), (sl(0.15), 1.77), (sl(0.27), 1.78)]
        l_, p_ = [d_[0], g_[0]], [d_[-1], g_[-1]]
        if zn < 0:
            d_, g_, l_, p_ = d_[::-1], g_[::-1], p_, l_

        def tn_a(s, y, u, v, r):
            if r == "wew":
                return "c"
            if r == "rant":
                return "ad"
            return "aj" if v > 0.78 else ("ad" if v < 0.2 else "a")

        def gr_a(S_, Y_, U_, V_):
            return GR * (0.4 + 0.6 * poduszka(U_, V_))
        cz.append(plat(S, T, d_, g_, l_, p_, hb, gr_a, tn_a, nu=5, nv=5, subsurf=1, brzeg=0.1))
    runy += [(0.165, 1.69, "R", 0.085), (-0.165, 1.69, "U", 0.085)]
    cz.append(blok(S, T, -0.13, 0.13, 1.3, 1.555, hb, gr=GR, faza=(0.06, 0.05)))

    def gr_b(S_, Y_, U_, V_):
        return GR * (0.4 + 0.6 * poduszka(U_, V_))
    tn_b = lambda s, y, u, v, r: "c" if r == "wew" else ("ad" if r == "rant" else (
        "aj" if v > 0.74 else ("ad" if v < 0.24 else "a")))
    bb = plat(S, T, [(0.15, 1.33), (0.28, 1.295), (0.42, 1.33)], [(0.15, 1.535), (0.23, 1.56), (0.305, 1.535)],
              [(0.15, 1.33), (0.15, 1.535)], [(0.42, 1.33), (0.37, 1.44), (0.305, 1.535)], hb, gr_b, tn_b, nu=5,
              nv=5, subsurf=1, brzeg=0.1)
    cz += [bb, lustro_siatki(bb)]
    runy += [(0.0, 1.43, "Z", 0.09), (0.26, 1.425, "Q", 0.085), (-0.26, 1.425, "V", 0.08)]
    for a, b in ((0.012, 0.225), (0.245, 0.47)):
        for zn in (1, -1):
            s0, s1 = sorted((zn * a, zn * b))
            cz.append(blok(S, T, s0, s1, 1.075, 1.28, hb, gr=GR, faza=(0.045, 0.045)))
    runy += [(-0.118, 1.178, "S", 0.08), (0.36, 1.178, "I", 0.07)]
    for y0, y1 in ((0.94, 1.058),):
        for a, b in ((-0.5, -0.17), (-0.15, 0.15), (0.17, 0.5)):
            cz.append(blok(S, T, a, b, y0, y1, hb, gr=0.07, faza=(0.015, 0.015), nu=6, nv=4))
        for a, b in ((0.5, 0.83), (0.85, 1.15), (1.17, 1.5)):
            cz.append(blok(S, T, a, b, y0 - 0.005, y1 - 0.005, hb, gr=0.07, faza=(0.015, 0.015), nu=6, nv=4))
    # plecy: A — dwa bloki łopatek, B — trzy, C — cztery
    for zn in (1, -1):
        s0, s1 = sorted((1.0 + zn * 0.035, 1.0 + zn * 0.3))
        cz.append(blok(S, T, s0, s1, 1.565, 1.73, hb, gr=GR))
    cz.append(blok(S, T, 0.87, 1.13, 1.3, 1.54, hb, gr=GR, faza=(0.06, 0.05)))
    for zn in (1, -1):
        s0, s1 = sorted((1.0 + zn * 0.15, 1.0 + zn * 0.4))
        cz.append(blok(S, T, s0, s1, 1.3, 1.53, hb, gr=GR))
    for a, b in ((0.012, 0.225), (0.245, 0.46)):
        for zn in (1, -1):
            s0, s1 = sorted((1.0 + zn * a, 1.0 + zn * b))
            cz.append(blok(S, T, s0, s1, 1.075, 1.275, hb, gr=GR, faza=(0.045, 0.045)))
    runy += [(1.0, 1.42, "X", 0.09), (1.18, 1.66, "T", 0.075), (0.82, 1.66, "F", 0.075), (0.885, 1.175, "U", 0.075)]
    # boki pod pachą: płaskie bloki (ramię wisi blisko)
    for sc in (0.5, -0.5):
        cz.append(blok(S, T, sc - 0.05, sc + 0.05, 1.075, 1.33, hb, gr=0.035, faza=(0.02, 0.02), nu=4, nv=4))
    # rysy w kilku blokach
    for pts in ([(0.06, 1.53), (0.08, 1.49), (0.07, 1.45)], [(-0.3, 1.25), (-0.28, 1.2), (-0.3, 1.14)],
                [(0.3, 1.73), (0.27, 1.68)], [(1.25, 1.25), (1.22, 1.19), (1.24, 1.13)]):
        cz.append(sciezka(S, T, pts, hr - 0.006, 0.009, "c", segm=4, ile=len(pts) + 1))
    for sc, yc, zk, rz in runy:
        cz += runa_pr(SO, T, sc, yc, zk, rz, hr)
    # naramiennik: kopuła Pawła (ciemniejsza, fugi) i trzy kamienne płyty na niej, runa na środkowej
    TN = tors_naramiennika(niski=0.03)
    cz += naramiennik_niski(SN, "ad", "a", rant="c", spod="c", obniz=0.03)
    for k, (y0, y1, h) in enumerate(((0.86, 1.08, 0.022), (1.04, 1.28, 0.011), (1.24, 1.45, 0.0))):
        cz.append(blok(SN, TN, -0.47, 0.47, y0, y1, h + 0.004, gr=0.045, faza=(0.0, 0.0), nu=7, nv=4))
    for kreska in RUNY_PR["U"]:
        pts = [TN.p(0.3 - py * 0.075 / 1.25, 1.16 + px * 0.075 * 0.6, 0.015 + 0.045) for px, py in kreska]
        cz.append(loft(SON, pts, 0.02, 0.014, "n", segm=4, konce=("plaski", "plaski"), bez_decymacji=True))
    p_isk = T.p(0.0, 1.45, hr + 0.05)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3900}, SO: {"kosc": "UpperTorso", "budzet": 700, "neon": "3DF0E4"},
              SN: {"kosc": "LeftUpperArm", "budzet": 1100, "para": "y180"},
              SON: {"kosc": "LeftUpperArm", "budzet": 80, "neon": "3DF0E4", "para": "y180"}}
    prz = LG.PR.rzecz("klata", "Kirys Pancernika Ruin", "Ruin Armadillo Cuirass", (290, 40, 560, 265), siatki, cz,
                      {"Efekt_Iskry": tuple(round(float(v), 3) for v in p_isk)},
                      {SO: {"neon": "3DF0E4", "puls": 0.9}, SON: {"neon": "3DF0E4", "puls": 0.9}}, "puls,aura",
                      zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)
    return prz


KN.KLATY["legenda_pancernik"] = pancernik_klata


# =========================================================================== plansza zbiorcza
ZESTAWY_LEGENDY = ("legenda_krol_topieli", "legenda_lowca_ognikow", "legenda_arcydruid", "legenda_pancernik",
                   "legenda_jaguar")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zbiorcza":
        with KN._Przelacz():
            KN.zbiorcza([a for a in sys.argv[2:] if not a.startswith("--")]
                        or [z for z in ZESTAWY_LEGENDY if z in KN.KLATY], "_zbiorcza_legendy")
