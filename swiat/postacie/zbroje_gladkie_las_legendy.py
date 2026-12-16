# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — legendy LASU (D-285, Karol 16.12.2026: „w lesie też jest jeden set legendarny, epicki itd.”).
Status: propozycja. Pilot: Pancerz Strażnika Gaju (Wojownik); po akceptacji pilota („tak lec”, Karol 16.12.2026)
Strój Świetlistego Jelenia (Zwiadowca) i Insygnia Złotego Żołędzia (Mag).

Ikony: assets/refs/przedmioty_las/las_legendy_a.jpg, rząd 1 (Strażnik) i 2 (Jeleń), las_legendy_b.jpg, rząd 3
(Żołądź) (Higgsfield Nano Banana 2.1, 16.12.2026; opis w
assets/refs/przedmioty_las/CZYTAJ.md). Ścieżka arkusza względna wobec PACZKA (bez ścieżek z nazwą konta w danych).
Wzór i szablony: zbroje_gladkie_legendy.py (Zestaw), zbroje_gladkie_szablony.py. Zasady kota
(swiat/postacie/EKWIPUNEK.md): twarz odsłonięta, uszy w osłonach, rękawice na dłoń, buty do kolana.
Świeci (osobna siatka Swiec_Szmaragd) zieleń 5CFFA8 jak szmaragdy Ostrza Serca Gaju (bronie_gladkie_las_legendy.py).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko las_legenda_straznik|las_legenda_jelen|las_legenda_zoladz
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, SZATA_PRZECHODZI, Zestaw, _pierscien, _pioro, _s

loft, stozek, kula, klejnot, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie
RX, BX = SZ.RX, SZ.BX
ARKUSZ_A = "../przedmioty_las/las_legendy_a.jpg"
ARKUSZ_B = "../przedmioty_las/las_legendy_b.jpg"

# =========================================================================== STRAŻNIK GAJU (Wojownik, Las)
# Wersja 2 (16.12.2026, uwagi do pilota): hełm ze ZŁOTEGO METALU jak na ikonie (nie drewno), wyższa kopuła
# z grzebieniem, kark z zachodzących płyt, opaska z nitami, szmaragd z runą, poroże z liśćmi, duże liście na skroniach;
# kirys z kory z wypukłymi bruzdami i omszałym dołem; rękawice z kory z mankietem z mchu; pas z plecionych korzeni
# z dużym żołędziem; buty z kory z wywiniętym liściastym mankietem. Broń: Ostrze Serca Gaju (5CFFA8).
PG = {"a": "B4843C", "aj": "E0B055", "ad": "84542C", "c": "3A2618",                # złote drewno (oprawy)
      "g": "C48A2C", "gj": "E2AE45", "gd": "86531A",                               # złoty metal hełmu
      "b": "7A5A3E", "bj": "9C7454", "bd": "553C2C",                               # kora
      "m": "6E8E3A", "mj": "94BC52", "md": "4E6A2A",                               # mech
      "l": "7CC04A", "lj": "A6DC68", "ld": "4E8A30",                               # liście
      "e": "2E8A5A", "u": "F0A6B4", "n": "5CFFA8"}
SG_ = Zestaw("las_legenda_straznik", "Strażnik Gaju", "wojownik", ARKUSZ_A, PG, "5CFFA8", "C8FFE0", uszy="g")
SE = "Swiec_Szmaragd"
SZCZYT = 3.92                    # wyższa kopuła niż domyślne 3,72 — hełm rycerski z ikony, nie czapka


def _lisc(S, p0, p1, w, szer, grub=0.026):
    return SZ.lisc(S, p0, p1, w, "l", szer=szer, grub=grub, tony=[{"t": [0.45, 1.0], "ton": "lj"}])


def _kp(kat, t, wys_n=0.0):
    return SZ.kopula_pkt(kat, t, wys_n, wys=SZCZYT)


def _cp(x, y, wys=0.0):
    return SZ.czolo_pkt(x, y, wys, szczyt=SZCZYT)


def _grzebien(S, ton, jasny):
    """Grzebień przez środek kopuły: od czoła przez wierzch (kopuła końca loftu) do karku."""
    r = min(1.17 * 0.65, 1.05 * 0.65) * 0.45                    # wysokość zaokrąglenia końca sklepienia
    przod = [_kp(270, t, -0.015) for t in (0.3, 0.55, 0.8, 1.0)]
    wierzch = []
    for k in (1, 2, 3):
        f = k / 4.0 * math.pi / 2
        wierzch.append((0.0, SZCZYT + r * 0.86 * math.sin(f), -0.02 + 1.05 * 0.65 * 0.93 * math.cos(f)))
    gora = (0.0, SZCZYT + r * 0.86, -0.02)   # środek grzebienia lekko w kopule: bez szpary
    tyl = [(x, y, -0.04 - (z + 0.02)) for x, y, z in wierzch[::-1]] + [_kp(90, t, -0.015) for t in (1.0, 0.8, 0.55, 0.3)]
    pts = przod + wierzch + [gora] + tyl
    return loft(S, pts, 0.085, 0.075, ton, n=2.4, segm=8, szer=(1, 0, 0), kopula=0.5, ile=17, bez_decymacji=True,
                tony=[{"ny": [0.35, 1.0], "ton": jasny}])


def straznik_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "g", "gj", "gd", rant="gd", policzki="gj", plyty=3)              # kark z płyt jak w legendach
    szwy = [{"kat": [k - 2.5, k + 2.5], "ton": "gd"} for k in (225, 315, 45, 135)]       # szwy płyt kopuły
    cz += SZ.sklepienie(S, "g", "gj", rant="gd", wys=SZCZYT, tony=szwy)
    cz.append(_grzebien(S, "gd", "g"))
    cz.append(SZ.opaska(S, "gd", y=3.17, pol=0.09, tony=[{"ny": [0.4, 1.0], "ton": "g"}]))
    for x in (-0.78, -0.5, 0.5, 0.78):                                                  # nity na opasce
        cz.append(kula(S, SZ.czolo_pkt(x, 3.17, 0.06), 0.042, "gj", segm=8, n=4))
    # szmaragd z runą na czole w złotej oprawie
    cz.append(kula(S, _cp(0.0, 3.47, -0.01), 0.225, "gd", skala=(0.78, 1.0, 0.26), segm=12, n=6))
    cz.append(kula(SE, _cp(0.0, 3.47, 0.0), 0.175, "n", skala=(0.74, 1.0, 0.34), segm=12, n=6))
    cz += SZ.runa(S, lambda x, y: _cp(x, y, 0.06), "R", 0.0, 3.47, 0.09, "e", szer=0.022, grub=0.012)
    # poroże z gałęzi z boków kopuły: pień, dwie odnogi, liście na końcach
    pien = [(0.58, 3.74, -0.42), (0.82, 4.1, -0.52), (1.0, 4.46, -0.6), (1.08, 4.84, -0.64)]
    kora = [{"t": [0.0, 0.18], "ton": "bd"}, {"ny": [0.4, 1.0], "ton": "bj"}]
    cz += obie(loft(S, pien, [0.11, 0.09, 0.07, 0.04], [0.11, 0.09, 0.07, 0.04], "b", segm=10,
                    konce=("kopula", "kopula"), kopula=0.5, ile=10, tony=kora, bez_decymacji=True))
    cz += obie(stozek(S, (0.86, 4.14, -0.54), (1.26, 4.32, -0.46), 0.06, "b", r1=0.028,
                      srodek=(1.06, 4.28, -0.5), tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    cz += obie(stozek(S, (1.0, 4.5, -0.6), (0.86, 4.84, -0.54), 0.05, "b", r1=0.026,
                      tony=[{"t": [0.6, 1.0], "ton": "bj"}]))
    cz += obie(_lisc(S, (1.24, 4.32, -0.46), (1.56, 4.48, -0.38), 0.17, (0, 1, 0)))
    cz += obie(_lisc(S, (1.04, 4.26, -0.5), (1.14, 4.0, -0.3), 0.13, (1, 0, 0)))
    cz += obie(_lisc(S, (1.07, 4.82, -0.64), (1.22, 5.2, -0.6), 0.16, (1, 0, 0)))
    cz += obie(_lisc(S, (0.86, 4.82, -0.54), (0.68, 5.14, -0.46), 0.15, (1, 0, 0)))
    # duże liście na skroniach (jak na ikonie): para po każdej stronie, wychylona do tyłu i w górę
    cz += obie(_lisc(S, (1.12, 2.98, 0.1), (1.62, 3.3, 0.02), 0.26, (0, 1, 0), grub=0.032))
    cz += obie(_lisc(S, (1.12, 2.76, -0.12), (1.58, 2.86, -0.42), 0.2, (0, 1, 0), grub=0.03))
    zf = _cp(0.0, 3.47, 0.0)[2]
    return SG_.rzecz("helm", "Hełm Strażnika Gaju", "Grove Guardian Helm", (34, 51, 466, 505),
                     {S: _s("Head", 6200), SE: _s("Head", 150, "5CFFA8")}, cz,
                     {"Efekt_Iskry": (0.0, 3.47, zf + 0.15)}, {SE: {"neon": "5CFFA8", "puls": 0.8}}, "puls,aura",
                     uszy=SG_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def _plaster(SN, srodek, os_, r):
    """Plaster pnia (słoje): krótkie walce o malejącym promieniu, każdy trochę bardziej wysunięty."""
    cz = []
    for k, (rr, ton, wys) in enumerate(((r, "bd", 0.07), (r * 0.86, "aj", 0.082), (r * 0.6, "ad", 0.088),
                                       (r * 0.54, "aj", 0.094), (r * 0.26, "ad", 0.1))):
        p0 = tuple(srodek[i] - os_[i] * 0.03 for i in range(3))
        p1 = tuple(srodek[i] + os_[i] * wys for i in range(3))
        cz.append(loft(SN, [p0, p1], rr, rr, ton, n=2.0, segm=18, szer=(0, 0, 1), konce=("plaski", "plaski"),
                       bez_decymacji=True))
    return cz


def straznik_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "b", "bj", rabek="m", kolnierz="m", n=3.6,
                 tony=[{"y": [0.98, 1.06], "ton": "md"}, {"y": [1.12, 1.17], "ton": "m"}])
    cz = [K.bryla()]
    # wypukłe bruzdy kory z przodu (omijają serce) i z tyłu
    for x, dx in ((-0.7, 0.02), (-0.46, -0.02), (0.46, 0.02), (0.7, -0.02)):
        cz.append(K.zyla(S, [(x, 1.08), (x + dx, 1.32), (x - dx, 1.56), (x, 1.76)], "bd", s0=0.03, s1=0.022,
                         grub=0.024))
    for x in (-0.55, -0.2, 0.2, 0.55):
        cz.append(K.zyla(S, [(x, 1.08), (x + 0.02, 1.4), (x, 1.76)], "bd", s0=0.03, s1=0.022, grub=0.024,
                         tyl=True))
    # omszały dół: lamówka i kępki mchu
    cz.append(K.zyla(S, [(-0.8, 1.04), (-0.4, 1.03), (0.0, 1.025), (0.4, 1.03), (0.8, 1.04)], "md", s0=0.035,
                     grub=0.026))
    for x in (-0.62, -0.3, 0.05, 0.36, 0.66):
        cz.append(K.guz(S, x, 1.0, 0.095, "mj", plaski=0.55, skala=(1.3, 0.7), segm=8, n=4,
                        tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    # serce ze szmaragdu w złotej oprawie, na nim runa
    for zn in (1, -1):
        cz.append(K.guz(S, 0.13 * zn, 1.57, 0.21, "a", plaski=0.3, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
        cz.append(K.guz(SE, 0.12 * zn, 1.57, 0.15, "n", plaski=0.42, wys=0.014))
    cz.append(loft(S, [K.punkt(0.0, 1.5, 0.01), K.punkt(0.0, 1.25, 0.01)], [0.29, 0.035], 0.045, "a", n=2.4, segm=8,
                   szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
    cz.append(loft(SE, [K.punkt(0.0, 1.52, 0.035), K.punkt(0.0, 1.32, 0.035)], [0.215, 0.025], 0.04, "n", n=2.4,
                   segm=8, szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5))
    cz += SZ.runa(S, lambda x, y: K.punkt(x, y, 0.085), "K", 0.0, 1.5, 0.09, "e", szer=0.024, grub=0.012)
    # kępki mchu przy kołnierzu
    for x, y in ((-0.5, 1.8), (-0.2, 1.84), (0.32, 1.82), (0.6, 1.76)):
        cz.append(K.guz(S, x, y, 0.11, "mj", plaski=0.55, skala=(1.2, 0.8), segm=8, n=4,
                        tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    # naramiennik z kory z plastrem pnia na wierzchu, mchem i liśćmi na boku
    nar = SZ.naramiennik(SN, "b", "bj", rant="m", spod="c", skala=1.08)
    nar[0]["tony"][1:1] = [{"kat": [k, k + 7], "ton": "bd"} for k in range(5, 360, 36)]   # bruzdy kory
    cz += nar
    d = (0.7, 0.714, 0.0)
    cz += _plaster(SN, (1.24, 1.97, 0.0), d, 0.24)
    for z in (0.3, -0.3):
        cz.append(kula(SN, (0.96, 2.02, z), 0.09, "mj", skala=(1.2, 0.6, 1.0), segm=8, n=4,
                       tony=[{"ny": [-1.0, -0.2], "ton": "m"}]))
    cz.append(_lisc(SN, (1.42, 1.86, 0.12), (1.66, 1.96, 0.3), 0.11, (0, 1, 0), grub=0.022))
    cz.append(_lisc(SN, (1.42, 1.86, -0.12), (1.66, 1.94, -0.3), 0.1, (0, 1, 0), grub=0.022))
    return SG_.rzecz("klata", "Pancerz Strażnika Gaju", "Grove Guardian Plate", (488, 91, 917, 510),
                     {S: _s("UpperTorso", 3600), SE: _s("UpperTorso", 300, "5CFFA8"),
                      SN: _s("LeftUpperArm", 1500, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.5, 0.82)}, {SE: {"neon": "5CFFA8", "puls": 0.6}}, "puls,aura",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def straznik_rekawice():
    """Wersja 3 (16.12, „dopracuj rękawice bliżej ikony”): gruba drewniana rękawica z kory — szersza łapa, kłykcie
    z płytek kory, rozszerzony mankiet z kory z bruzdami nad nadgarstkiem, gruby pas mchu, szmaragdy na kłykciach
    i na mankiecie, duży szmaragd w złotej oprawie na grzbiecie dłoni, liść przy mankiecie."""
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet=None, rozchyl=0.37)
    cz[0]["tony"] += [{"kat": [k, k + 7], "ton": "bd"} for k in range(12, 360, 45)]         # słoje kory
    # mankiet z kory: rozszerza się nad nadgarstkiem jak u rękawicy z ikony
    cz.append(loft(S, [(RX, 0.95, 0.0), (RX, 1.04, 0.0), (RX, 1.14, 0.0), (RX, 1.2, 0.0)], [0.34, 0.37, 0.405, 0.4],
                   [0.34, 0.37, 0.405, 0.4], "b", n=3.0, segm=22, konce=("plaski", "plaski"), ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "bj"}, {"y": [1.17, 1.25], "ton": "bj"}]
                   + [{"kat": [k, k + 8], "ton": "bd"} for k in range(20, 360, 40)]))
    for k in range(0, 360, 40):                                                             # bruzdy mankietu
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        cz.append(loft(S, [(RX + c * 0.35, 0.98, s_ * 0.35), (RX + c * 0.41, 1.17, s_ * 0.41)], 0.022, 0.018, "bd",
                       szer=(-s_, 0, c), kopula=0.6, bez_decymacji=True))
    for dx in (-0.2, 0.2):                                                                # wypukłe bruzdy na grzbiecie
        cz.append(loft(S, [SZ.na_dloni(dx, 0.1, 0.01), SZ.na_dloni(dx * 0.9, -0.13, 0.01)], 0.026, 0.022, "bd",
                       szer=(1, 0, 0), kopula=0.6, bez_decymacji=True))
    for dx in (-0.17, 0.0, 0.17):                                                         # kłykcie z płytek kory
        cz.append(kula(S, (RX + dx, 0.78, 0.29), 0.1, "bj", skala=(0.95, 0.8, 0.62), segm=10, n=5,
                       tony=[{"ny": [-1.0, -0.2], "ton": "b"}]))
    cz.append(_pierscien(S, (RX, 0.955, 0.0), 0.345, 0.05, "mj", przechyl=0.04))            # gruby pas mchu
    for k in range(0, 360, 45):
        c, s_ = math.cos(math.radians(k + 20)), math.sin(math.radians(k + 20))
        cz.append(kula(S, (RX + c * 0.36, 0.95, s_ * 0.36), 0.07, "m", skala=(1.2, 0.8, 1.2), segm=8, n=4,
                       tony=[{"ny": [0.2, 1.0], "ton": "mj"}]))
    for dx in (-0.17, 0.0, 0.17):                                                          # szmaragdy na kłykciach
        cz.append(klejnot(SE, (RX + dx, 0.785, 0.355), 0.075, 0.09, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    for dx, y in ((-0.18, 1.1), (0.16, 1.16)):                                             # szmaragdy na mankiecie
        cz.append(klejnot(SE, (RX + dx, y, 0.4), 0.06, 0.08, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.07, -0.01), 0.14, "a", skala=(1.0, 1.25, 0.3), segm=10, n=4,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))                                 # złota oprawa
    cz.append(klejnot(SE, SZ.na_dloni(0.0, 0.07, 0.025), 0.1, 0.13, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    cz.append(_lisc(S, (RX + 0.33, 1.14, 0.05), (RX + 0.55, 1.3, 0.12), 0.1, (0, 0, 1), grub=0.02))
    return SG_.rzecz("rekawice", "Rękawice Strażnika Gaju", "Grove Guardian Gauntlets", (955, 119, 1269, 486),
                     {S: _s("LeftHand", 1900, para="x"), SE: _s("LeftHand", 220, "5CFFA8", "x")}, cz,
                     {"Efekt_Iskry": (RX, 0.86, 0.45)}, {SE: {"neon": "5CFFA8", "puls": 0.7}}, "puls",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def _warkocz(S, P, ton, faza, amp=0.052, ile=56, odsun=0.03, r=0.044):
    """Pasmo plecionego korzenia dookoła pasa: fala w górę i w dół po obwodzie superelipsy pasa."""
    pts = []
    for i in range(ile + 1):
        th = 2.0 * math.pi * i / ile
        c, s = math.cos(th), math.sin(th)
        x = (P.A + odsun) * math.copysign(abs(c) ** (2.0 / P.N), c)
        z = P.CZ + (P.B + odsun) * math.copysign(abs(s) ** (2.0 / P.N), s)
        pts.append((x, P.ys + amp * math.sin(7.0 * th + faza), z))
    return loft(S, pts, r, r, ton, segm=6, konce=("kopula", "kopula"), kopula=0.5, bez_decymacji=True,
                tony=[{"ny": [0.5, 1.0], "ton": "bj"}])


def straznik_pas():
    S = "Pas"
    P = SZ.Pas(S, "bd", brzeg="c")
    cz = [P.bryla()]
    cz.append(_warkocz(S, P, "b", 0.0))                                   # dwa pasma korzenia na przemian
    cz.append(_warkocz(S, P, "ad", math.pi))
    q = P.przod(0.04)
    z = q[2] + 0.1
    # duży złoty żołądź: kapelusz z łuską, szmaragdowy owoc, ogonek; po bokach liście
    cz.append(kula(S, (0, 0.84, z), 0.21, "a", skala=(1.08, 0.55, 1.0), segm=14, n=6,
                   tony=[{"ny": [0.3, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.4], "ton": "ad"}],
                   kropki=None))
    cz.append(stozek(S, (0, 0.9, z), (0.05, 1.0, z + 0.02), 0.035, "ad"))
    cz.append(kula(SE, (0, 0.69, z), 0.17, "n", skala=(0.9, 1.08, 0.85), segm=12, n=6))
    cz.append(stozek(SE, (0, 0.58, z), (0, 0.51, z), 0.04, "n"))
    for zn in (1, -1):
        cz.append(_lisc(S, (0.16 * zn, 0.8, z - 0.04), (0.44 * zn, 0.9, z - 0.06), 0.12, (0, 1, 0), grub=0.022))
    return SG_.rzecz("pas", "Pas Strażnika Gaju", "Grove Guardian Belt", (1322, 189, 1688, 402),
                     {S: _s("LowerTorso", 2400), SE: _s("LowerTorso", 150, "5CFFA8")}, cz,
                     {"Efekt_Iskry": (0.0, 0.72, z + 0.2)}, {SE: {"neon": "5CFFA8", "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def straznik_buty():
    """Wersja 3 (16.12, „dopracuj buty bliżej ikony”): wysokie buty z kory — gruba cholewa z żebrami kory, wywinięty
    wałek kory u góry, z którego zwisa wieniec dużych liści, gruby pas mchu nad kostką, ciemna podeszwa."""
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet=None, szer=0.3)
    cz[0]["tony"][0:0] = [{"y": [0.17, 0.48], "kat": [k, k + 7], "ton": "bd"} for k in range(10, 360, 36)]
    for i in range(8):                                                                     # wypukłe żebra kory
        k = math.radians(22.5 + 45 * i)
        c, s = math.cos(k), math.sin(k)
        x = 0.308 * math.copysign(abs(c) ** (2.0 / 3.4), c)
        zz = 0.3 * math.copysign(abs(s) ** (2.0 / 3.4), s)
        cz.append(loft(SG, [(BX + x, 0.24, zz), (BX + x * 1.01, 0.36, zz * 1.01), (BX + x, 0.47, zz)], 0.026, 0.02,
                       "bd", szer=(-s, 0, c), kopula=0.6, ile=6, bez_decymacji=True))
    cz.append(_pierscien(SG, (BX, 0.515, 0.0), 0.315, 0.04, "bj", przechyl=0.015))          # wałek kory u góry
    cz.append(_pierscien(SG, (BX, 0.255, 0.0), 0.32, 0.045, "mj", przechyl=0.03))           # gruby pas mchu
    for k in range(0, 360, 40):
        c, s = math.cos(math.radians(k + 15)), math.sin(math.radians(k + 15))
        cz.append(kula(SG, (BX + c * 0.33, 0.255, s * 0.33), 0.065, "m", skala=(1.2, 0.8, 1.2), segm=8, n=4,
                       tony=[{"ny": [0.2, 1.0], "ton": "mj"}]))
    for i in range(12):                                                                    # wieniec liści z wałka
        k = math.radians(8 + 30.0 * i)
        c, s = math.cos(k), math.sin(k)
        dl = 0.2 if i % 2 else 0.24
        cz.append(SZ.lisc(SG, (BX + c * 0.3, 0.545, s * 0.29), (BX + c * 0.4, 0.545 - dl, s * 0.39), 0.105,
                          "l" if i % 2 else "ld", szer=(-s, 0, c), grub=0.022,
                          tony=[{"t": [0.45, 1.0], "ton": "lj" if i % 2 else "l"}]))
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", nosek="bd", podeszwa="c")
    return SG_.rzecz("buty", "Buty Strażnika Gaju", "Grove Guardian Boots", (1714, 121, 2080, 509),
                     {SG: _s("LeftLowerLeg", 2100, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def straznik_gaju():
    return SG_.zestaw("Wojownik, Las", [straznik_helm(), straznik_klata(), straznik_rekawice(), straznik_pas(),
                                        straznik_buty()])


# =========================================================================== ŚWIETLISTY JELEŃ (Zwiadowca, Las)
# Arkusz A, rząd 2: kremowy kaptur z uszami i złotym porożem, kremowa sznurowana tunika z płaszczem z miętowych liści
# i złotą zapinką-liściem, miętowe poły płaszcza z postrzępionym dołem, kremowe rękawice ze złotym liściem, skórzany pas
# ze srebrną klamrą, dzwoneczkiem i białym piórem, jasnobrązowe buty ze złotym mankietem. Broń: Łuk Świetlistego
# Jelenia (mięta 8CFFD9). Świeci (Swiec_Duch) mięta jak listki ducha łuku.
PJ = {"a": "EFE4C8", "aj": "FFF6E2", "ad": "C9B994", "c": "6A5A44",               # kremowe sukno
      "g": "E2B040", "gj": "F6D36A", "gd": "A87A22",                               # złoto
      "m": "9CE0C0", "mj": "C8F4E0", "md": "5FAE92",                               # miętowe liście
      "b": "7A5034", "bj": "9A6A48", "bd": "4E321E",                               # skóra
      "s": "C3CAD0", "sd": "858D96",                                               # srebro
      "t": "B08860", "tj": "CDA67C", "td": "7E5E3C",                               # jasna skóra butów
      "w": "F6F8F4", "wd": "B8C0C4", "u": "F0A6B4", "n": "8CFFD9"}
SJ = Zestaw("las_legenda_jelen", "Świetlisty Jeleń", "zwiadowca", ARKUSZ_A, PJ, "8CFFD9", "F0FFF8", uszy="a")
SD_ = "Swiec_Duch"


def _rog(S, pien, odnogi, ton="g", jasny="gj"):
    """Złote poroże: pień (punkty, malejąca grubość) i odnogi (nasada, szpic, promień) — obie strony."""
    k = len(pien)
    rr = [0.075 * (1.0 - 0.55 * i / (k - 1.0)) for i in range(k)]
    cz = obie(loft(S, pien, rr, rr, ton, segm=10, konce=("kopula", "kopula"), kopula=0.5, ile=10,
                   tony=[{"ny": [0.4, 1.0], "ton": jasny}], bez_decymacji=True))
    for p0, p1, r in odnogi:
        cz += obie(stozek(S, p0, p1, r, ton, r1=0.02, tony=[{"t": [0.55, 1.0], "ton": jasny}]))
    return cz


def jelen_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.5)
    cz += _rog(S, [(0.52, 3.6, -0.42), (0.72, 3.98, -0.52), (0.88, 4.36, -0.58), (0.96, 4.74, -0.6)],
               [((0.76, 4.06, -0.53), (1.12, 4.26, -0.34), 0.05), ((0.9, 4.42, -0.58), (1.2, 4.66, -0.5), 0.045),
                ((0.93, 4.6, -0.6), (0.74, 4.94, -0.5), 0.04)])
    cz.append(kula(S, (0.0, 1.95, 0.9), 0.1, "g", skala=(1.25, 1.0, 0.4), segm=10, n=4,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))                                  # zapinka kaptura
    cz.append(klejnot(SD_, (0.0, 1.95, 0.95), 0.06, 0.085, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    return SJ.rzecz("helm", "Kaptur Świetlistego Jelenia", "Spirit Stag Hood", (77, 549, 430, 1044),
                    {S: _s("Head", 4600), SD_: _s("Head", 60, "8CFFD9")}, cz,
                    {"Efekt_Iskry": (0.0, 4.3, -0.5)}, {SD_: {"neon": "8CFFD9", "puls": 0.8}}, "puls,aura",
                    uszy=SJ.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def _lisc_m(S, p0, p1, w, jasny=False, szer=(1, 0, 0)):
    return SZ.lisc(S, p0, p1, w, "mj" if jasny else "m", szer=szer, grub=0.022,
                   tony=[{"t": [0.0, 0.12], "ton": "md"}, {"t": [0.5, 1.0], "ton": "mj" if not jasny else "aj"}])


def jelen_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="aj", n=3.4,
                 tony=[{"y": [1.03, 1.14], "ton": "b"}, {"y": [1.14, 1.16], "ton": "bd"}])
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.8), (0.0, 1.5), (0.0, 1.16)], "ad", s0=0.018, grub=0.014))     # rozcięcie tuniki
    for zn in (1, -1):                                                                    # sznurowanie
        cz.append(K.zyla(S, [(-0.1 * zn, 1.62), (0.1 * zn, 1.52), (-0.1 * zn, 1.42), (0.1 * zn, 1.32),
                             (-0.1 * zn, 1.22)], "b", s0=0.02, grub=0.02, wys=0.01))
    cz.append(K.guz(S, 0.0, 1.085, 0.085, "s", plaski=0.3, skala=(1.35, 1.0), n=4,
                    tony=[{"ny": [-1.0, -0.3], "ton": "sd"}]))                                  # klamra paska tuniki
    cz.append(K.guz(S, 0.0, 1.085, 0.045, "bd", plaski=0.3, skala=(1.2, 0.9), n=4, wys=0.012))
    # płaszcz z liści na ramionach i piersi: dwie warstwy, przód i plecy
    for tyl in (False, True):                                  # (v2: liście większe — płaszcz czytelny z kamery gry)
        for x in (-0.62, -0.31, 0.0, 0.31, 0.62):
            p0, p1 = K.punkt(x * 0.8, 1.86, 0.05, tyl), K.punkt(x * 1.15, 1.36, 0.07, tyl)
            cz.append(_lisc_m(S, p0, p1, 0.32, jasny=abs(x) == 0.31))
        for x in (-0.46, -0.15, 0.15, 0.46):
            p0, p1 = K.punkt(x * 0.85, 1.74, 0.095, tyl), K.punkt(x * 1.18, 1.22, 0.11, tyl)
            cz.append(_lisc_m(S, p0, p1, 0.28, jasny=abs(x) == 0.46))
    # złota zapinka-liść pod szyją, w niej miętowy klejnot
    for zn in (1, -1):
        cz.append(SZ.lisc(S, K.punkt(0.0, 1.8, 0.1), K.punkt(0.17 * zn, 1.92, 0.12), 0.11, "g", szer=(0, 1, 0),
                          grub=0.022, tony=[{"t": [0.4, 1.0], "ton": "gj"}]))
    cz.append(SZ.lisc(S, K.punkt(0.0, 1.8, 0.1), K.punkt(0.0, 1.6, 0.12), 0.12, "g", grub=0.022,
                      tony=[{"t": [0.4, 1.0], "ton": "gj"}]))
    cz.append(klejnot(SD_, K.punkt(0.0, 1.79, 0.13), 0.055, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    cz.append(SZ.zwoj_kaptura(S, "a", "aj"))                                            # opuszczony kaptur na karku
    P = SZ.Plaszcz(ton="m", jasny="mj", rant="md", szpic=True, naprzemian=("m", "md", "m", "mj", "m", "md", "m"))
    cz += P.czesci()                                                                     # poły z liści, postrzępiony dół
    # naramienniki z liści (kremowa podstawa, liście w dół i na zewnątrz)
    cz += SZ.naramiennik(SN, "a", "aj", rant=None, spod="c", skala=0.9)
    for dz, dl in ((-0.24, 0.0), (0.0, 0.06), (0.24, 0.0)):
        cz.append(_lisc_m(SN, (0.86, 1.9, dz), (1.46, 1.5 - dl, dz * 1.3), 0.26, jasny=dz == 0.0, szer=(0, 0, 1)))
    cz.append(_lisc_m(SN, (0.8, 1.88, 0.12), (1.24, 1.66, 0.44), 0.22, szer=(0, 1, 0)))
    cz.append(_lisc_m(SN, (0.8, 1.88, -0.12), (1.24, 1.66, -0.44), 0.22, szer=(0, 1, 0)))
    return SJ.rzecz("klata", "Strój Świetlistego Jelenia", "Spirit Stag Garb", (491, 601, 909, 1107),
                    {S: _s("UpperTorso", 3600), SD_: _s("UpperTorso", 60, "8CFFD9"), **P.siatki(),
                     SN: _s("LeftUpperArm", 1300, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.79, 0.9)}, {SD_: {"neon": "8CFFD9", "puls": 0.7}}, "puls,aura",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def jelen_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "a", "aj", "b", mankiet=None, rozchyl=0.36)
    # wysoki skórzany mankiet rozszerzony ku łokciowi (v2: nie „czapeczka”)
    cz.append(loft(S, [(RX, 0.93, 0.0), (RX, 1.02, 0.0), (RX, 1.12, 0.0), (RX, 1.19, 0.0)], [0.33, 0.35, 0.385, 0.385],
                   [0.33, 0.35, 0.385, 0.385], "b", n=3.0, segm=22, konce=("plaski", "plaski"), ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "bj"}, {"y": [0.92, 0.96], "ton": "bd"}, {"y": [1.16, 1.25], "ton": "bd"}]))
    for dx in (-0.16, 0.0, 0.16):                                                         # skórzane opuszki
        cz.append(kula(S, (RX + dx, 0.7, 0.24), 0.07, "b", skala=(1.0, 0.8, 0.7), segm=8, n=4))
    cz.append(SZ.lisc(S, SZ.na_dloni(0.0, -0.14, 0.02), SZ.na_dloni(0.0, 0.16, 0.03), 0.27, "g", grub=0.026,
                      tony=[{"t": [0.45, 1.0], "ton": "gj"}]))                               # złoty liść na grzbiecie
    for zn in (1, -1):
        cz.append(SZ.lisc(S, SZ.na_dloni(0.0, -0.02, 0.03), SZ.na_dloni(0.19 * zn, 0.1, 0.03), 0.16, "g", grub=0.022,
                          tony=[{"t": [0.45, 1.0], "ton": "gj"}]))
    cz.append(klejnot(SD_, SZ.na_dloni(0.0, -0.02, 0.065), 0.06, 0.08, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    cz.append(SZ.lisc(S, (RX + 0.06, 1.0, 0.37), (RX - 0.14, 1.24, 0.41), 0.17, "g", szer=(1, 0, 0), grub=0.022,
                      tony=[{"t": [0.45, 1.0], "ton": "gj"}]))                               # liść na mankiecie
    return SJ.rzecz("rekawice", "Rękawice Świetlistego Jelenia", "Spirit Stag Gloves", (975, 668, 1267, 1025),
                    {S: _s("LeftHand", 1300, para="x"), SD_: _s("LeftHand", 60, "8CFFD9", "x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.42)}, {SD_: {"neon": "8CFFD9", "puls": 0.7}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def jelen_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    q = P.przod(0.0)
    cz.append(kula(S, (0.0, P.ys, q[2] + 0.02), 0.13, "s", skala=(1.25, 1.0, 0.3), segm=12, n=5,
                   tony=[{"ny": [-1.0, -0.3], "ton": "sd"}]))                               # srebrna klamra
    cz.append(kula(S, (0.0, P.ys, q[2] + 0.04), 0.075, "bd", skala=(1.2, 0.9, 0.3), segm=10, n=4))
    cz.append(klejnot(SD_, (0.0, P.ys, q[2] + 0.06), 0.045, 0.06, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    # dzwoneczek na lewym boku (przed udem)
    p = P.punkt(0.5, wys=0.0)
    X, Z = p[0], p[2] + 0.1
    cz.append(loft(S, [(X, 0.7, Z - 0.06), (X, 0.62, Z)], 0.022, 0.022, "b", segm=5, kopula=0.5, bez_decymacji=True))
    cz.append(loft(S, [(X, 0.63, Z), (X, 0.55, Z), (X, 0.47, Z), (X, 0.43, Z)], [0.05, 0.095, 0.125, 0.13],
                   [0.05, 0.095, 0.125, 0.13], "s", segm=14, konce=("kopula", "plaski"), kopula=0.6, ile=6,
                   tony=[{"ny": [0.3, 1.0], "ton": "w"}, {"y": [0.42, 0.455], "ton": "sd"}]))
    cz.append(kula(S, (X, 0.415, Z), 0.05, "sd", segm=8, n=4))
    # białe pióro po prawej, przed udem
    p = P.punkt(-0.42, wys=0.0)
    X2, Z2 = p[0], p[2] + 0.1
    cz.append(loft(S, [(X2, 0.7, Z2 - 0.06), (X2, 0.6, Z2)], 0.018, 0.018, "b", segm=5, kopula=0.5, bez_decymacji=True))
    cz.append(_pioro(S, (X2, 0.6, Z2), (X2 - 0.07, 0.24, Z2 + 0.04), "w", "wd", szer=0.19, grub=0.03))
    return SJ.rzecz("pas", "Pas Świetlistego Jelenia", "Spirit Stag Belt", (1339, 692, 1671, 1018),
                    {S: _s("LowerTorso", 1800), SD_: _s("LowerTorso", 60, "8CFFD9")}, cz,
                    {"Efekt_Iskry": (0.0, P.ys, q[2] + 0.2)}, {SD_: {"neon": "8CFFD9", "puls": 0.7}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def jelen_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "t", "tj", "c", mankiet="g")
    cz[0]["tony"] += [{"ny": [0.5, 1.0], "y": [0.17, 0.41], "ton": "tj"}]
    for i in range(10):                                                                    # złote płatki mankietu
        k = math.radians(18 + 36.0 * i)
        c, s = math.cos(k), math.sin(k)
        cz.append(SZ.lisc(SG, (BX + c * 0.3, 0.5, s * 0.29), (BX + c * 0.33, 0.36, s * 0.32), 0.1,
                          "g", szer=(-s, 0, c), grub=0.02, tony=[{"t": [0.0, 0.5], "ton": "gj"}]))
    cz.append(_pierscien(SG, (BX, 0.515, 0.0), 0.3, 0.03, "gj", przechyl=0.01))
    for zn in (1, -1):                                                                     # złote zawijasy z przodu
        cz.append(SZ.luk_plaski(SG, (BX + 0.09 * zn, 0.37, 0.33), 0.06, 90 - 90 * zn, 90 - 90 * zn + 300 * zn,
                                0.024, "g", grub=0.018))
    cz += SZ.stopa(SS, "t", "tj", "c", rodzaj="but", nosek="td", podeszwa="bd")
    return SJ.rzecz("buty", "Buty Świetlistego Jelenia", "Spirit Stag Boots", (1709, 666, 2065, 1049),
                    {SG: _s("LeftLowerLeg", 1400, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def swietlisty_jelen():
    return SJ.zestaw("Zwiadowca, Las", [jelen_helm(), jelen_klata(), jelen_rekawice(), jelen_pas(), jelen_buty()])


# =========================================================================== ZŁOTY ŻOŁĄDŹ (Mag, Las)
# Arkusz B, rząd 3: złoty hełm-żołądź z szerokim rondem, wieńcem liści dębu i ogonkiem, pod nim zielony kaptur ze złotym
# rantem (twarz odsłonięta); zielona szata ze złotymi liśćmi dębu, złotym rantem i zapinką-żołędziem, szerokie rękawy;
# brązowe rękawice z zielono-złotym mankietem i złotymi pierścieniami; zielony pas ze złotą szarfą i wiszącym
# żołędziem; zielone buty z zawiniętym czubkiem, złotym ząbkowanym mankietem i żołędziami. Broń: Berło Złotego
# Żołędzia (złoto FFC63A). Świeci (Swiec_Zoladz) złoto jak żołądź berła.
PZ = {"a": "3E7A3A", "aj": "5E9A4E", "ad": "2A5428", "c": "1A2E18",               # zielone sukno
      "g": "D9A93A", "gj": "F2CF6A", "gd": "A37A22",                               # złoto
      "z": "C8962E", "zj": "E8BE52", "zd": "8C6418",                               # złoty hełm-żołądź
      "b": "6E5238", "bj": "8E6E4E", "bd": "4A3424",                               # skórzane rękawice
      "s": "C9A866", "sd": "9A7C44",                                               # szarfa
      "l": "6E8E2E", "lj": "9AB848", "ld": "4A6A22",                               # liście dębu
      "u": "F0A6B4", "n": "FFC63A"}
ZZ = Zestaw("las_legenda_zoladz", "Złoty Żołądź", "mag", ARKUSZ_B, PZ, "FFC63A", "FFF2B8", uszy="a")
SZL = "Swiec_Zoladz"


def _dab(S, p0, p1, w, ton="l", jasny="lj", szer=(1, 0, 0), grub=0.02):
    """Liść dębu: klapowany (szerokość faluje wzdłuż liścia) od nasady p0 do szczytu p1."""
    pts = [tuple(p0[i] + (p1[i] - p0[i]) * j / 8.0 for i in range(3)) for j in range(9)]
    aa = [w * v for v in (0.18, 0.42, 0.3, 0.55, 0.38, 0.6, 0.36, 0.42, 0.06)]
    return loft(S, pts, aa, grub, ton, n=2.0, segm=8, szer=szer, konce=("kopula", "szpic"), kopula=0.5,
                tony=[{"t": [0.5, 1.0], "ton": jasny}], bez_decymacji=True)


def _zoladz(S, SW, p, r, ton="z", jasny="zj", cien="zd"):
    """Żołądź: świecący owoc (SW) pod złotą czapeczką z ogonkiem."""
    x, y, z = p
    return [kula(SW, (x, y, z), r, "n", skala=(0.9, 1.15, 0.9), segm=10, n=6),
            kula(S, (x, y + r * 0.72, z), r * 1.05, ton, skala=(1.0, 0.6, 1.0), segm=10, n=6,
                 tony=[{"ny": [0.4, 1.0], "ton": jasny}, {"ny": [-1.0, -0.3], "ton": cien}]),
            stozek(S, (x, y + r * 1.25, z), (x + r * 0.25, y + r * 1.7, z), r * 0.22, cien)]


def zoladz_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="g", policzki=None, plyty=0)                 # zielony kaptur pod hełmem
    cz += obie(loft(S, [(0.95, 2.02, 0.46), (0.97, 2.5, 0.49), (0.97, 3.1, 0.6)], [0.1, 0.11, 0.12],
                    [0.2, 0.21, 0.27], "a", n=2.4, segm=12, kopula=0.4, ile=7, tony=[{"kat": [248, 292], "ton": "g"}]))
    cz.append(loft(S, [(0, 1.86, -0.06), (0, 1.92, -0.06), (0, 1.99, -0.08)], [1.18, 1.22, 1.1], [0.93, 0.96, 0.86],
                   "a", n=2.6, segm=28, kopula=0.35, ile=6,
                   tony=[{"ny": [0.45, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.5], "ton": "c"}, {"y": [1.84, 1.885], "ton": "g"}]))
    czubek = ((0.0, 3.2, -0.02, 1.0), (0.0, 3.55, -0.02, 1.03), (0.0, 3.92, -0.03, 0.92), (0.0, 4.2, -0.03, 0.66),
              (0.0, 4.38, -0.03, 0.3), (0.0, 4.43, -0.03, 0.04))
    cz += SZ.kapelusz(S, "z", "zj", "zd", wstega=None, rondo=1.45, czubek=czubek, przechyl=2.0)
    # dolny pierścień czapki żołędzia: okrywa narożniki klocka głowy nad rondem (kopuła jest okrągła)
    cz.append(loft(S, [(0, 3.2, -0.02), (0, 3.44, -0.02)], [1.05, 1.03], [0.96, 0.95], "zd", n=4.0, segm=28,
                   konce=("plaski", "plaski"), tony=[{"ny": [0.4, 1.0], "ton": "z"}]))
    cz.append(stozek(S, (0.0, 4.36, -0.03), (0.14, 4.66, 0.0), 0.075, "zd", r1=0.04, srodek=(0.02, 4.56, -0.03)))
    for i in range(10):                                  # wieniec liści dębu: stoją jak korona, odchylone od kopuły
        k = math.radians(90 + 36.0 * i)
        c, s = math.cos(k), math.sin(k)
        cz.append(_dab(S, (c * 1.09, 3.3, -0.02 + s * 1.0), (c * 1.06, 3.9, -0.02 + s * 0.98), 0.46,
                       "l" if i % 2 else "ld", "lj" if i % 2 else "l", szer=(-s, 0, c), grub=0.026))
    zp = (0.0, 3.4, 1.03)                                                                  # żołądź na przodzie wieńca
    cz += _zoladz(S, SZL, zp, 0.09)
    return ZZ.rzecz("helm", "Hełm Złotego Żołędzia", "Golden Acorn Helm", (18, 1129, 472, 1614),
                    {S: _s("Head", 6000), SZL: _s("Head", 100, "FFC63A")}, cz,
                    {"Efekt_Iskry": (0.0, 3.4, 1.15)}, {SZL: {"neon": "FFC63A", "puls": 0.8}}, "puls,aura",
                    uszy=ZZ.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def zoladz_klata():
    S, SD, SR, SRG, SN = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="g", kolnierz="g", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                                    # złoty rant poł szaty
        cz.append(K.zyla(S, [(0.07 * zn, 1.84), (0.07 * zn, 1.5), (0.07 * zn, 1.0)], "g", s0=0.028, grub=0.022))
        # złote liście dębu wzdłuż poł (haft): pnącze i liście na zmianę w lewo i w prawo
        cz.append(K.zyla(S, [(0.36 * zn, 1.7), (0.3 * zn, 1.5), (0.36 * zn, 1.3), (0.3 * zn, 1.1)], "g", s0=0.016,
                         grub=0.014))
        for j, y in enumerate((1.66, 1.48, 1.3, 1.12)):
            x0 = (0.34 if j % 2 else 0.31) * zn
            x1 = x0 + (0.14 if j % 2 else -0.12) * zn
            cz.append(_dab(S, K.punkt(x0, y, 0.02), K.punkt(x1, y + 0.1, 0.03), 0.16, "g", "gj", grub=0.012))
    cz += _zoladz(S, SZL, K.punkt(0.0, 1.72, 0.1), 0.085)                                     # zapinka-żołądź
    cz += SZ.dol_szaty(SD, "a", "aj", rant="g", spod="c", pas_przod="g")
    cz += SZ.rekaw(SR, "a", "aj", rant="g", spod="c")
    cz += SZ.rekaw_gora(SRG, "a", "aj", "c")
    # pelerynka na ramionach (krótka, złoty rant) — naramiennik szaty
    cz += SZ.naramiennik(SN, "a", "aj", rant="g", spod="c", skala=1.0)
    cz.append(_dab(SN, (1.0, 1.86, 0.0), (1.34, 1.74, 0.0), 0.2, "g", "gj", szer=(0, 0, 1), grub=0.014))
    return ZZ.rzecz("klata", "Szata Złotego Żołędzia", "Golden Acorn Robe", (491, 1186, 885, 1639),
                    {S: _s("UpperTorso", 3400), SZL: _s("UpperTorso", 100, "FFC63A"), SD: _s("LowerTorso", 900),
                     SR: _s("LeftLowerArm", 700, para="x"), SRG: _s("LeftUpperArm", 600, para="x"),
                     SN: _s("LeftUpperArm", 900, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.72, 0.85)}, {SZL: {"neon": "FFC63A", "puls": 0.8}}, "puls,aura",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def zoladz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet=None, rozchyl=0.36)
    # wysoki zielony mankiet rozszerzony ku łokciowi, złote obręcze (v2: nie „czapeczka”)
    cz.append(loft(S, [(RX, 0.93, 0.0), (RX, 1.02, 0.0), (RX, 1.12, 0.0), (RX, 1.19, 0.0)], [0.33, 0.35, 0.385, 0.385],
                   [0.33, 0.35, 0.385, 0.385], "a", n=3.0, segm=22, konce=("plaski", "plaski"), ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
    cz.append(_pierscien(S, (RX, 0.94, 0.0), 0.335, 0.03, "g", przechyl=0.02))
    cz.append(_pierscien(S, (RX, 1.18, 0.0), 0.39, 0.03, "g", przechyl=0.02))
    for dx in (-0.17, 0.0, 0.17):                                                         # złote pierścienie z oczkiem
        cz.append(kula(S, (RX + dx, 0.735, 0.285), 0.055, "g", skala=(1.2, 0.7, 0.8), segm=8, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz += _zoladz(S, SZL, (RX, 1.06, 0.41), 0.075)                                        # żołądź na mankiecie
    return ZZ.rzecz("rekawice", "Rękawice Złotego Żołędzia", "Golden Acorn Gloves", (937, 1226, 1293, 1587),
                    {S: _s("LeftHand", 1300, para="x"), SZL: _s("LeftHand", 60, "FFC63A", "x")}, cz,
                    {"Efekt_Iskry": (RX, 1.02, 0.42)}, {SZL: {"neon": "FFC63A", "puls": 0.7}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def zoladz_pas():
    S = "Pas"
    P = SZ.Pas(S, "a", brzeg="g")
    cz = [P.bryla()]
    # szarfa: grubszy pas zawiązany z przodu po prawej, dwa końce zwisają
    cz.append(loft(S, [(0, P.ys - 0.05, P.CZ), (0, P.ys + 0.005, P.CZ)], P.A + 0.025, P.B + 0.025, "s", n=P.N,
                   segm=32, konce=("plaski", "plaski"), kopula=0.05, bez_decymacji=True,
                   tony=[{"kat": [k, k + 10], "ton": "sd"} for k in range(0, 360, 24)]))
    q = P.punkt(-0.3, wys=0.04)
    cz.append(kula(S, (q[0], P.ys, q[2] + 0.04), 0.12, "s", skala=(1.25, 1.0, 0.7), segm=10, n=5,
                   tony=[{"ny": [-1.0, -0.3], "ton": "sd"}]))                               # węzeł
    for dx, dl in ((0.08, 0.36), (-0.1, 0.3)):
        cz.append(loft(S, [(q[0] + dx, P.ys - 0.05, q[2] + 0.06), (q[0] + dx * 1.6, P.ys - dl * 0.5, q[2] + 0.1),
                           (q[0] + dx * 2.2, P.ys - dl, q[2] + 0.1)], [0.07, 0.095, 0.11], 0.022, "s", n=2.0, segm=8,
                       szer=(1, 0, 0), konce=("kopula", "plaski"), kopula=0.5, ile=5,
                       tony=[{"t": [0.85, 1.0], "ton": "sd"}]))
    # wiszący żołądź po lewej stronie przodu
    p = P.punkt(0.32, wys=0.0)
    X, Z = p[0], p[2] + 0.08
    cz.append(loft(S, [(X, P.y0, Z - 0.04), (X, 0.56, Z)], 0.016, 0.016, "g", segm=5, kopula=0.5, bez_decymacji=True))
    cz += _zoladz(S, SZL, (X, 0.45, Z), 0.1)
    return ZZ.rzecz("pas", "Pas Złotego Żołędzia", "Golden Acorn Belt", (1338, 1314, 1682, 1598),
                    {S: _s("LowerTorso", 1900), SZL: _s("LowerTorso", 80, "FFC63A")}, cz,
                    {"Efekt_Iskry": (X, 0.47, Z + 0.1)}, {SZL: {"neon": "FFC63A", "puls": 0.8}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zoladz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="a")
    for i in range(10):                                                                    # złoty ząbkowany mankiet
        k = math.radians(18 + 36.0 * i)
        c, s = math.cos(k), math.sin(k)
        cz.append(stozek(SG, (BX + c * 0.3, 0.46, s * 0.29), (BX + c * 0.315, 0.37, s * 0.305), 0.06, "g", r1=0.012,
                         tony=[{"t": [0.0, 0.4], "ton": "gj"}]))
    cz.append(_pierscien(SG, (BX, 0.47, 0.0), 0.3, 0.03, "g", przechyl=0.01))
    cz.append(_pierscien(SG, (BX, 0.19, 0.0), 0.295, 0.022, "g", przechyl=0.0))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="szpic", nosek="aj", podeszwa="ad")
    cz += _zoladz(SS, SZL, (BX, 0.36, 0.9), 0.06)                                          # żołądź na czubku
    return ZZ.rzecz("buty", "Buty Złotego Żołędzia", "Golden Acorn Boots", (1731, 1234, 2110, 1617),
                    {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 1100, para="x"),
                     SZL: _s("LeftFoot", 60, "FFC63A", "x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {SZL: {"neon": "FFC63A", "puls": 0.6}},
                    "pyl,puls", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zloty_zoladz():
    return ZZ.zestaw("Mag, Las", [zoladz_helm(), zoladz_klata(), zoladz_rekawice(), zoladz_pas(), zoladz_buty()])


LEGENDY = {"las_legenda_straznik": straznik_gaju, "las_legenda_jelen": swietlisty_jelen,
           "las_legenda_zoladz": zloty_zoladz}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LEGENDY.items():
        zg.ZESTAWY[id_] = fn
