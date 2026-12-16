# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — legendy PUSTYNI (zlecenie Pawła 16.12.2026: assets/refs/przedmioty_pustynia/ZLECENIE.md; zgoda
Karola 16.12 ok. 23:35: „zaprojektować … i od razu modelować w 3D”). Status: propozycja (nazwy, poziomy i liczby
z notatki „Pustynia — sety, biżuteria i nowe Unique (propozycja)”; poziomy przedmiotów — pytanie 238).
Pilot: Strażnik Klepsydry (Wojownik); potem Spojrzenie Sfinksa (Zwiadowca) i Kot Faraon (Mag).

Ikony: assets/refs/przedmioty_pustynia/pustynia_legendy.jpg (Higgsfield Nano Banana 2.1, seed 4405, Paweł 16.12;
CZYTAJ.md obok). Rząd 1: Strażnik Klepsydry. Ścieżka arkusza względna wobec PACZKA (bez ścieżek z nazwą konta).
Wzór i szablony: zbroje_gladkie_las_legendy.py, zbroje_gladkie_szablony.py. Zasady kota (swiat/postacie/EKWIPUNEK.md):
twarz odsłonięta (hełm z ikony ma nosal — tu BEZ nosala, CZYTAJ.md), uszy w osłonach, rękawice na dłoń, buty do kolana.
Świeci (osobna siatka Swiec_Piasek) złoty piasek FFC94A jak w klepsydrze młota (bronie_gladkie_pustynia.py).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko pustynia_legenda_klepsydra   (Strażnik Klepsydry)
        python -B swiat/postacie/zbroje_gladkie.py wszystko pustynia_legenda_sfinks       (Spojrzenie Sfinksa)
        python -B swiat/postacie/zbroje_gladkie.py wszystko pustynia_legenda_faraon       (Insygnia Kociego Faraona)
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, Zestaw, _pierscien, _s

loft, stozek, kula, klejnot, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie
RX, BX = SZ.RX, SZ.BX
ARKUSZ = "../przedmioty_pustynia/pustynia_legendy.jpg"

# =========================================================================== STRAŻNIK KLEPSYDRY (Wojownik, Pustynia)
# Rząd 1 arkusza: złoto-piaskowy hełm z kocimi uszami, koroną słonecznych promieni i złotym grzebieniem; kirys
# z kolorowych otoczaków (piaskowe, pomarańczowe, łososiowe, fioletowe) z turkusowym kołnierzem i klepsydrą na piersi;
# rękawice z okrągłych kamieni ze złotą opaską; miedziany pas ze złotą klamrą-zegarem słonecznym; buty jak żłobione
# kolumny. Broń: Młot Klepsydry, tarcza: Tarcza Zegara Słonecznego (bronie_gladkie_pustynia.py).
PK = {"a": "E2A436", "aj": "F5C65A", "ad": "AE7620", "c": "4A2E1E",                # złoto hełmu (runda 2: mocniej)
      "g": "F0AE1A", "gj": "FFD95C", "gd": "BC780C",                               # złoto
      "s": "D8A562", "sj": "EBC488", "sd": "B07F45",                               # piaskowiec
      "o": "E89850", "oj": "F4B878", "r": "DC7A5A", "rj": "EE9C7C",                # otoczaki: pomarańcz, łosoś
      "f": "A98BC4", "fj": "C8B0DE", "y": "E9BC52", "yj": "F6D686",                # fiolet, żółty
      "t": "45C2B4", "tj": "8CE8D8", "td": "2A8C84",                               # turkus
      "m": "C2683C", "mj": "DD8C5C", "md": "8E4628",                               # miedź pasa
      "w": "E6F2EC", "u": "F0A6B4", "n": "FFC94A"}
SK_ = Zestaw("pustynia_legenda_klepsydra", "Strażnik Klepsydry", "wojownik", ARKUSZ, PK, "FFC94A", "FFF1B8", uszy="a")
SE = "Swiec_Piasek"
SZCZYT = 3.72                    # kopuła jak domyślna: hełm z ikony jest okrągły, uszy wystają


def _kp(kat, t, wys_n=0.0):
    return SZ.kopula_pkt(kat, t, wys_n, wys=SZCZYT)


def _cp(x, y, wys=0.0):
    return SZ.czolo_pkt(x, y, wys, szczyt=SZCZYT)


def _grzebien(S, ton, jasny):
    """Złoty grzebień przez środek kopuły: od czoła przez wierzch do karku."""
    r = min(1.17 * 0.65, 1.05 * 0.65) * 0.45
    przod = [_kp(270, t, -0.015) for t in (0.3, 0.55, 0.8, 1.0)]
    wierzch = []
    for k in (1, 2, 3):
        f = k / 4.0 * math.pi / 2
        wierzch.append((0.0, SZCZYT + r * 0.86 * math.sin(f), -0.02 + 1.05 * 0.65 * 0.93 * math.cos(f)))
    gora = (0.0, SZCZYT + r * 0.86, -0.02)
    tyl = [(x, y, -0.04 - (z + 0.02)) for x, y, z in wierzch[::-1]] + [_kp(90, t, -0.015) for t in (1.0, 0.8, 0.55, 0.3)]
    pts = przod + wierzch + [gora] + tyl
    return loft(S, pts, 0.1, 0.07, ton, n=2.4, segm=8, szer=(1, 0, 0), kopula=0.5, ile=17, bez_decymacji=True,
                tony=[{"ny": [0.35, 1.0], "ton": jasny}])


def _klepsydra(S, SN, srodek, h=0.21, r=0.13, rama="t", rama_j="tj", szklo="w", bez_tylu=False):
    """Pionowa klepsydra: dwie płytki (rama), słupki z przodu i z boków, szklane bańki (blade, cofnięte w głąb)
    i złoty piasek (siatka świecąca SN, wysunięty do przodu, żeby był widoczny przez „szkło”)."""
    x, y, z = srodek
    cz = []
    for yy in (y + h, y - h):                                                   # płytki ramy
        cz.append(loft(S, [(x, yy - 0.025, z), (x, yy + 0.025, z)], r, r * 0.8, rama, n=2.4, segm=16,
                       konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.4, 1.0], "ton": rama_j}]))
    katy = (60, 120, 0, 180) if not bez_tylu else (55, 125)
    for k in katy:                                                              # słupki (kąt: 90 = przód)
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        px, pz = x + c * r * 0.82, z + s_ * r * 0.66
        cz.append(loft(S, [(px, y - h, pz), (px, y + h, pz)], 0.021, 0.021, rama, segm=6, konce=("plaski", "plaski"),
                       bez_decymacji=True, tony=[{"ny": [0.4, 1.0], "ton": rama_j}]))
    for zn in (1, -1):                                                          # szkło: dwie bańki
        cz.append(kula(S, (x, y + zn * h * 0.48, z - 0.02), r * 0.72, szklo, skala=(1.0, 1.05, 0.62), segm=12, n=6))
    cz.append(kula(SN, (x, y - h * 0.62, z + 0.012), r * 0.6, "n", skala=(1.0, 0.62, 0.62), segm=12, n=6))   # dół
    cz.append(kula(SN, (x, y + h * 0.36, z + 0.008), r * 0.42, "n", skala=(1.0, 0.5, 0.6), segm=10, n=5))    # góra
    cz.append(loft(SN, [(x, y + h * 0.3, z + 0.02), (x, y - h * 0.45, z + 0.02)], 0.014, 0.014, "n", segm=6,
                   bez_decymacji=True))                                         # strużka
    return cz


def klepsydra_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "ad", rant="g", policzki="g", plyty=0)
    cz.append(SZ.opaska(S, "g", y=3.12, pol=0.09, wys=0.04, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz += SZ.sklepienie(S, "a", "aj", rant="g", wys=SZCZYT,
                        tony=[{"ny": [0.5, 1.0], "ton": "aj"}])
    cz.append(_grzebien(S, "g", "gj"))
    # korona słonecznych promieni: aureola złotych kolców za uszami (płaszczyzna twarzy, z −0,45)
    for kat, dl in ((90, 0.92), (64, 0.8), (40, 0.7), (16, 0.6), (-8, 0.46)):      # runda 2: dłuższe, grubsze
        for zn in ((1,) if kat == 90 else (1, -1)):
            c, s_ = math.cos(math.radians(kat)) * zn, math.sin(math.radians(kat))
            p0 = (0.98 * c, 3.12 + 0.5 * s_, -0.42)
            p1 = (p0[0] + c * dl, p0[1] + s_ * dl, -0.46)
            cz.append(stozek(S, p0, p1, 0.2 if kat == 90 else 0.17, "g", r1=0.016,
                             tony=[{"t": [0.0, 0.3], "ton": "gd"}, {"t": [0.55, 1.0], "ton": "gj"}]))
    # złoty klin na czole (z grzebienia w dół do brwi — bez nosala) i bursztynowy piasek w nim
    cz.append(loft(S, [_cp(0.0, 3.6, 0.01), _cp(0.0, 3.36, 0.01), _cp(0.0, 3.13, 0.01)], [0.2, 0.15, 0.03], 0.055,
                   "g", n=2.4, segm=8, szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5,
                   tony=[{"ny": [0.5, 1.0], "ton": "gj"}]))
    cz.append(klejnot(SE, _cp(0.0, 3.42, 0.06), 0.075, 0.11, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    zf = _cp(0.0, 3.42, 0.0)[2]
    return SK_.rzecz("helm", "Hełm z Koroną Promieni", "Hourglass Warden Helm", (40, 50, 445, 460),
                     {S: _s("Head", 6000), SE: _s("Head", 60, "FFC94A")}, cz,
                     {"Efekt_Iskry": (0.0, 3.42, zf + 0.15)}, {SE: {"neon": "FFC94A", "puls": 0.8}}, "puls,aura",
                     uszy=SK_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


# kolory otoczaków po kolei (fioletu mniej, jak na ikonie)
OTOCZAKI = ["o", "s", "r", "y", "s", "f", "o", "s", "r", "y", "o", "s", "f", "r", "s", "y"]


def _otoczak(i):
    t = OTOCZAKI[i % len(OTOCZAKI)]
    return t, t + "j"


def klepsydra_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "s", "sj", rabek="sd", kolnierz="t", n=3.6)
    cz = [K.bryla()]
    # otoczaki z przodu (z miejscem na klepsydrę i dekolt), z tyłu i po bokach
    i = 0
    for rz, y in enumerate((1.07, 1.29, 1.51, 1.72)):
        a, _b = K.przekroj(y)
        xm = a - 0.17
        for tyl in (False, True):
            x = -xm + (0.165 if rz % 2 else 0.0)
            while x <= xm + 1e-6:
                wolne = not (abs(x) < 0.3 and 1.1 < y < 1.72) or tyl
                if abs(x) < 0.36 and y > 1.66:
                    wolne = False
                if wolne:
                    t, tj = _otoczak(i)
                    r = 0.17 + 0.025 * ((i * 7) % 3) / 2.0
                    cz.append(K.guz(S, x, y, r, t, tyl=tyl, plaski=0.5, skala=(1.08, 0.9), segm=9, n=5,
                                    tony=[{"ny": [0.45, 1.0], "ton": tj}]))
                    i += 1
                x += 0.33
        if rz < 4:
            for zn in (1, -1):                                                  # boki
                t, tj = _otoczak(i)
                cz.append(kula(S, (zn * (a - 0.02), y + 0.08, 0.0), 0.17, t, skala=(0.55, 0.92, 1.1), segm=8, n=4,
                               tony=[{"ny": [0.45, 1.0], "ton": tj}]))
                i += 1
    # turkusowy dekolt w szpic i pasek do klepsydry
    for zn in (1, -1):
        cz.append(K.zyla(S, [(zn * 0.5, 1.83), (zn * 0.3, 1.74), (zn * 0.1, 1.66), (0.0, 1.62)], "t", s0=0.04,
                         grub=0.032, wys=0.03))
    cz.append(K.zyla(S, [(0.0, 1.64), (0.0, 1.6)], "t", s0=0.04, grub=0.032, wys=0.03))
    # klepsydra na piersi
    q = K.punkt(0.0, 1.4, 0.0)
    cz += _klepsydra(S, SE, (0.0, 1.4, q[2] + 0.1), h=0.26, r=0.17)
    # naramiennik z piaskowca z kupką otoczaków
    cz += SZ.naramiennik(SN, "s", "sj", rant="sd", spod="c", skala=1.04)
    for k, (p, r) in enumerate((((0.86, 2.02, 0.12), 0.15), ((0.86, 2.01, -0.16), 0.14), ((1.08, 2.07, 0.0), 0.17),
                                ((1.1, 2.0, 0.23), 0.13), ((1.1, 2.0, -0.25), 0.13), ((1.3, 1.94, 0.06), 0.15),
                                ((1.44, 1.74, -0.04), 0.13))):
        t = ("f", "o", "r", "f", "y", "o", "f")[k]
        cz.append(kula(SN, p, r, t, skala=(1.05, 0.8, 1.0), segm=8, n=4, tony=[{"ny": [0.45, 1.0], "ton": t + "j"}]))
    return SK_.rzecz("klata", "Kirys z Głazów-Makaroników", "Hourglass Warden Plate", (480, 105, 890, 470),
                     {S: _s("UpperTorso", 4800), SE: _s("UpperTorso", 200, "FFC94A"),
                      SN: _s("LeftUpperArm", 1500, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.38, q[2] + 0.2)}, {SE: {"neon": "FFC94A", "puls": 0.6}}, "puls,aura",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def klepsydra_rekawice():
    """Rękawica z okrągłych kamieni: gruba łapa z czterema kamiennymi kłykciami, gładka kamienna płyta na grzbiecie,
    złota opaska na nadgarstku z bursztynem, mankiet z dwóch pierścieni okrągłych kamieni."""
    S = "Rekawica"
    cz = SZ.rekawica(S, "s", "sj", "sd", mankiet=None, rozchyl=0.36)
    cz.append(loft(S, [(RX, 0.97, 0.0), (RX, 1.06, 0.0), (RX, 1.16, 0.0), (RX, 1.21, 0.0)], [0.34, 0.37, 0.38, 0.36],
                   [0.34, 0.37, 0.38, 0.36], "s", n=2.6, segm=22, konce=("plaski", "kopula"), kopula=0.3, ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "sj"}]))
    for j, k in enumerate(range(0, 360, 60)):                                  # okrągłe kamienie mankietu
        c, s_ = math.cos(math.radians(k + 15)), math.sin(math.radians(k + 15))
        cz.append(kula(S, (RX + c * 0.33, 1.1, s_ * 0.33), 0.13, "s", skala=(1.0, 0.85, 1.0), segm=8, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.5], "ton": "sd"}]))
    for dx in (-0.2, -0.067, 0.067, 0.2):                                     # kamienne kłykcie
        cz.append(kula(S, (RX + dx, 0.72, 0.25), 0.095, "s", skala=(0.95, 1.05, 0.9), segm=8, n=5,
                       tony=[{"ny": [0.4, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.5], "ton": "sd"}]))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.04, -0.03), 0.24, "s", skala=(1.15, 1.0, 0.42), segm=10, n=5,
                   tony=[{"ny": [0.5, 1.0], "ton": "sj"}]))                    # płyta na grzbiecie
    cz.append(_pierscien(S, (RX, 0.955, 0.0), 0.335, 0.045, "g", przechyl=0.02,
                         tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))              # złota opaska
    cz.append(klejnot(SE, (RX, 0.955, 0.38), 0.055, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    return SK_.rzecz("rekawice", "Kamienne Rękawice-Kule", "Hourglass Warden Gauntlets", (905, 150, 1305, 470),
                     {S: _s("LeftHand", 2000, para="x"), SE: _s("LeftHand", 40, "FFC94A", "x")}, cz,
                     {"Efekt_Iskry": (RX, 0.86, 0.45)}, {SE: {"neon": "FFC94A", "puls": 0.7}}, "puls",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def _okrag_z(S, srodek, r, grub, ton, ile=25, **kw):
    """Pierścień w płaszczyźnie XY (wokół osi Z) — obwódka tarczy zegara."""
    x, y, z = srodek
    pts = [(x + math.cos(2 * math.pi * i / (ile - 1.0)) * r, y + math.sin(2 * math.pi * i / (ile - 1.0)) * r, z)
           for i in range(ile)]
    return loft(S, pts, grub, grub, ton, segm=6, szer=(0, 0, 1), kopula=0.5, bez_decymacji=True, **kw)


def klepsydra_pas():
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="g")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    q = P.przod(0.0)
    zf = q[2]
    y = P.ys
    R = 0.17
    # złota klamra-zegar słoneczny: tarcza, obwódka, kreski godzin, wskazówka, bursztynowy środek
    cz.append(loft(S, [(0.0, y, zf - 0.03), (0.0, y, zf + 0.07)], R, R, "g", n=2.0, segm=24, szer=(1, 0, 0),
                   konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz.append(_okrag_z(S, (0.0, y, zf + 0.075), R - 0.02, 0.022, "gd"))
    for h in range(12):
        k = math.radians(90 - 30 * h)
        c, s_ = math.cos(k), math.sin(k)
        dl = 0.035 if h % 3 else 0.05
        cz.append(loft(S, [(c * (R - 0.04), y + s_ * (R - 0.04), zf + 0.075),
                           (c * (R - 0.04 - dl), y + s_ * (R - 0.04 - dl), zf + 0.075)], 0.009, 0.01, "gd", segm=4,
                       bez_decymacji=True))
    k = math.radians(125)
    cz.append(loft(S, [(0.0, y, zf + 0.085), (math.cos(k) * 0.12, y + math.sin(k) * 0.12, zf + 0.085)], [0.022, 0.004],
                   0.012, "c", n=2.0, segm=4, szer=(0, 0, 1), konce=("plaski", "szpic"), bez_decymacji=True))
    cz.append(kula(SE, (0.0, y, zf + 0.09), 0.028, "n", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    for zn in (1, -1):                                                         # złote skrzydełka klamry
        for dy, rr in ((0.0, 0.075), (0.07, 0.05), (-0.07, 0.05)):
            cz.append(kula(S, (zn * (R + 0.03), y + dy, zf + 0.0), rr, "g", skala=(1.1, 0.9, 0.5), segm=8, n=4,
                           tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    return SK_.rzecz("pas", "Pas z Klamrą-Zegarem Słonecznym", "Hourglass Warden Belt", (1330, 195, 1685, 405),
                     {S: _s("LowerTorso", 2300), SE: _s("LowerTorso", 40, "FFC94A")}, cz,
                     {"Efekt_Iskry": (0.0, y, zf + 0.2)}, {SE: {"neon": "FFC94A", "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def klepsydra_buty():
    """Buty jak żłobione kolumny: cholewa z piaskowca z pionowymi żebrami, głowica kolumny (gruby wałek) u góry,
    wałek nad kostką, gładka stopa z ciemniejszą podeszwą."""
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "s", "sj", "sd", mankiet=None, szer=0.3)
    cz[0]["tony"][0:0] = [{"y": [0.2, 0.47], "kat": [k, k + 12], "ton": "sd"} for k in range(16, 360, 45)]
    for i in range(8):                                                         # żebra kolumny
        k = math.radians(44.5 + 45 * i)
        c, s = math.cos(k), math.sin(k)
        x = 0.306 * math.copysign(abs(c) ** (2.0 / 3.4), c)
        zz = 0.298 * math.copysign(abs(s) ** (2.0 / 3.4), s)
        cz.append(loft(SG, [(BX + x, 0.22, zz), (BX + x * 1.01, 0.345, zz * 1.01), (BX + x, 0.47, zz)], 0.024, 0.018,
                       "sj", szer=(-s, 0, c), segm=6, kopula=0.6, ile=4, bez_decymacji=True))
    cz.append(_pierscien(SG, (BX, 0.515, 0.0), 0.33, 0.05, "sj", przechyl=0.0, tony=[{"ny": [-1.0, -0.3], "ton": "s"}]))
    cz.append(_pierscien(SG, (BX, 0.47, 0.0), 0.315, 0.025, "sd", przechyl=0.0))
    cz.append(_pierscien(SG, (BX, 0.2, 0.0), 0.315, 0.035, "sj", przechyl=0.0, tony=[{"ny": [-1.0, -0.3], "ton": "s"}]))
    cz += SZ.stopa(SS, "sd", "s", "c", rodzaj="but", nosek="s", podeszwa="c")         # runda 2: ciemniejsza stopa
    return SK_.rzecz("buty", "Buty-Kolumny", "Hourglass Warden Boots", (1700, 160, 2045, 445),
                     {SG: _s("LeftLowerLeg", 2100, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def straznik_klepsydry():
    return SK_.zestaw("Wojownik, Pustynia", [klepsydra_helm(), klepsydra_klata(), klepsydra_rekawice(),
                                             klepsydra_pas(), klepsydra_buty()])


# =========================================================================== SPOJRZENIE SFINKSA (Zwiadowca, Pustynia)
# Rząd 2 arkusza: kaptur z piaskowca w kształcie głowy sfinksa (turkusowe świecące oczy, różowy nos, kły, na czubku
# figurka siedzącego kota z turkusem, klejnot na czole, boczne poły w złote i turkusowe pasy); płaszcz z piaskowca
# z turkusowymi pęknięciami, złotą lamówką, ciemnym wnętrzem z przodu, zwiniętym kapturem i turkusową broszą w złotej
# ramce; rękawice z piaskowca ze złotą tabliczką hieroglifów i złotym mankietem; pas z piaskowca z turkusowym okiem
# w złotej soczewce i złotymi szewronami; wysokie buty z wywiniętą cholewą, złotą opaską i lwimi łapami ze złotymi
# pazurami. Broń: Łuk Spojrzenia Sfinksa (bronie_gladkie_pustynia.py). Świeci (Swiec_Turkus) turkus 5CF2E6.
PS = {"a": "D9A964", "aj": "EDCB8C", "ad": "B0844A", "c": "4A2E1E",                # piaskowiec
      "b": "6E4426", "bj": "8A5A36",                                               # ciemne wnętrze płaszcza
      "g": "F0AE1A", "gj": "FFD95C", "gd": "BC780C",                               # złoto
      "t": "3FC9BC", "tj": "8CEFE2", "td": "238F86",                               # turkus (nie świeci)
      "k": "E39A8A", "w": "FFF6E6", "u": "F0A6B4", "n": "5CF2E6"}
SF_ = Zestaw("pustynia_legenda_sfinks", "Spojrzenie Sfinksa", "zwiadowca", ARKUSZ, PS, "5CF2E6", "D8FFFA", uszy="a")
ST = "Swiec_Turkus"
SE_F = ST                        # Faraon: ten sam turkus
WYS_K = 3.66                     # wierzch kaptura (SZ.kaptur, wys domyślna)


def _cps(x, y, wys=0.0):
    return SZ.czolo_pkt(x, y, wys, szczyt=WYS_K)


def sfinks_helm():
    """Kaptur-głowa sfinksa: twarz sfinksa na czole kaptura (nad twarzą kota, która zostaje odsłonięta), figurka kota
    na czubku, boczne poły w pasy."""
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="g", szpic=0, kolnierz=False)
    # boczne poły (nemes): złote z turkusowymi pasami, od skroni w dół do ramion — okrywają boki kaptura
    pasy = [{"y": [y0, y0 + 0.13], "ton": "t"} for y0 in (2.08, 2.36, 2.64, 2.92)]
    cz += obie(loft(S, [(0.99, 2.0, 0.44), (1.02, 2.5, 0.48), (1.02, 3.05, 0.58)], [0.125, 0.135, 0.135],
                    [0.25, 0.26, 0.31], "g", n=2.4, segm=12, kopula=0.4, ile=8,
                    tony=[{"ny": [0.5, 1.0], "ton": "gj"}] + pasy))
    # twarz sfinksa na czole: pysk, oczy (świecą), nos, kły
    cz.append(kula(S, _cps(0.0, 3.27, -0.01), 0.2, "aj", skala=(1.45, 0.72, 0.55), segm=12, n=6,
                   tony=[{"ny": [-1.0, -0.4], "ton": "a"}]))                      # pysk (runda 1: wyraźniejszy)
    for zn in (1, -1):
        cz.append(kula(S, _cps(0.25 * zn, 3.43, 0.0), 0.1, "c", skala=(1.6, 0.8, 0.4), rot=(0, 0, -12 * zn), segm=12,
                       n=5))                                                     # obwódka oka
        cz.append(kula(ST, _cps(0.25 * zn, 3.43, 0.022), 0.083, "n", skala=(1.6, 0.72, 0.42), rot=(0, 0, -12 * zn),
                       segm=12, n=5))                                            # oko (świeci)
        cz.append(stozek(S, _cps(0.075 * zn, 3.19, 0.05), _cps(0.075 * zn, 3.04, 0.07), 0.03, "w", r1=0.006))  # kieł
        cz.append(kula(S, _cps(0.24 * zn, 3.56, 0.0), 0.06, "ad", skala=(2.2, 0.5, 0.4), rot=(0, 0, -10 * zn),
                       segm=8, n=4))                                             # brew
    cz.append(kula(S, _cps(0.0, 3.3, 0.1), 0.075, "k", skala=(1.35, 0.8, 0.7), segm=10, n=5))     # nos
    # klejnot na czole w złotej ramce
    cz.append(klejnot(S, _cps(0.0, 3.6, 0.0), 0.085, 0.115, "g", segm=4, skala=(1.0, 1.0, 0.45)))
    cz.append(klejnot(ST, _cps(0.0, 3.6, 0.04), 0.055, 0.08, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    # figurka siedzącego kota na czubku (runda 1: ok. 1,7 raza większa — z kamery gry była guziczkiem)
    yb = WYS_K - 0.02
    cz.append(kula(S, (0.0, yb + 0.22, -0.18), 0.32, "a", skala=(0.95, 1.05, 1.05), segm=14, n=7,
                   tony=[{"ny": [0.4, 1.0], "ton": "aj"}]))                       # tułów
    for zn in (1, -1):
        cz.append(loft(S, [(0.12 * zn, yb + 0.32, 0.06), (0.12 * zn, yb + 0.03, 0.14)], 0.07, 0.07, "a", segm=8,
                       kopula=0.6, bez_decymacji=True, tony=[{"ny": [0.4, 1.0], "ton": "aj"}]))  # przednie łapki
        cz.append(stozek(S, (0.14 * zn, yb + 0.74, -0.04), (0.2 * zn, yb + 0.96, -0.06), 0.08, "a", r1=0.012,
                         tony=[{"t": [0.5, 1.0], "ton": "aj"}]))                 # uszy figurki
        cz.append(kula(S, (0.075 * zn, yb + 0.66, 0.19), 0.03, "c", skala=(1.5, 0.7, 0.5), segm=8, n=4))  # oczy
    cz.append(kula(S, (0.0, yb + 0.64, 0.0), 0.23, "a", skala=(1.1, 0.95, 1.0), segm=14, n=7,
                   tony=[{"ny": [0.4, 1.0], "ton": "aj"}]))                       # głowa figurki
    cz.append(kula(S, (0.0, yb + 0.58, 0.21), 0.05, "k", skala=(1.2, 0.8, 0.6), segm=8, n=4))        # nosek figurki
    cz.append(klejnot(ST, (0.0, yb + 0.76, 0.2), 0.055, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.5)))  # turkus
    zf = _cps(0.0, 3.6, 0.0)[2]
    return SF_.rzecz("helm", "Kaptur z Kamienną Głową Sfinksa", "Sphinx Gaze Hood", (75, 565, 445, 950),
                     {S: _s("Head", 5600), ST: _s("Head", 160, "5CF2E6")}, cz,
                     {"Efekt_Iskry": (0.0, 3.43, zf + 0.15)}, {ST: {"neon": "5CF2E6", "puls": 0.8}}, "puls,aura",
                     uszy=SF_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def sfinks_klata():
    """Płaszcz sfinksa: tunika z piaskowca z ciemnym wnętrzem rozchylonych pół i złotą lamówką, turkusowe pęknięcia
    na połach (świecą), turkusowa brosza w złotej ramce, zwinięty kaptur na karku, peleryna ze złotym brzegiem,
    naramienniki z piaskowca."""
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="g", kolnierz="aj", n=3.4)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.8), (0.0, 1.55), (0.0, 1.3), (0.0, 1.03)], "b", s0=0.1, s1=0.2, grub=0.012,
                     wys=0.006))                                                 # ciemne wnętrze między połami
    for zn in (1, -1):                                                            # złote lamówki pół
        cz.append(K.zyla(S, [(0.12 * zn, 1.8), (0.15 * zn, 1.55), (0.185 * zn, 1.3), (0.225 * zn, 1.03)], "g",
                         s0=0.032, grub=0.022, wys=0.012))
    peki = [[(0.36, 1.74), (0.43, 1.6), (0.35, 1.47), (0.47, 1.31), (0.41, 1.12)],
            [(0.43, 1.6), (0.58, 1.53), (0.64, 1.38)],
            [(0.47, 1.31), (0.62, 1.22), (0.67, 1.07)],
            [(0.35, 1.47), (0.27, 1.36)]]
    for zn in (1, -1):                                                            # turkusowe pęknięcia (świecą)
        for pk in peki:
            cz.append(K.zyla(ST, [(x * zn, y) for x, y in pk], "n", s0=0.017, grub=0.013, wys=0.012))
    for pk in ([(0.3, 1.6), (0.15, 1.45), (0.22, 1.25)], [(-0.25, 1.7), (-0.4, 1.5), (-0.3, 1.32)]):
        cz.append(K.zyla(ST, pk, "n", s0=0.017, grub=0.013, wys=0.012, tyl=True))  # pęknięcia na plecach
    # brosza: złoty romb, w nim turkus
    cz.append(klejnot(S, K.punkt(0.0, 1.76, 0.03), 0.1, 0.13, "g", segm=4, skala=(1.0, 1.0, 0.45)))
    cz.append(klejnot(ST, K.punkt(0.0, 1.76, 0.075), 0.062, 0.088, "n", segm=4, skala=(1.0, 1.0, 0.55)))
    cz.append(SZ.zwoj_kaptura(S, "a", "aj"))                                    # zwinięty kaptur na karku
    P = SZ.Plaszcz(ton="a", jasny="aj", rant="g", naprzemian=("a", "ad", "a", "aj", "a", "ad", "a"))
    cz += P.czesci()
    cz += SZ.naramiennik(SN, "a", "aj", rant="g", spod="c", skala=0.88)
    return SF_.rzecz("klata", "Płaszcz z Piaskowca ze Świecącymi Pęknięciami", "Sphinx Gaze Mantle", (495, 580, 920, 965),
                     {S: _s("UpperTorso", 3800), ST: _s("UpperTorso", 420, "5CF2E6"), **P.siatki(),
                      SN: _s("LeftUpperArm", 1300, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.76, 0.9)}, {ST: {"neon": "5CF2E6", "puls": 0.7}}, "puls,aura",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def sfinks_rekawice():
    """Rękawica z piaskowca: złoty mankiet, na grzbiecie złota tabliczka z hieroglifami (wyryte kreski), turkus
    na mankiecie."""
    S = "Rekawica"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="g", mankiet_cien="gd", rozchyl=0.36)
    cz.append(loft(S, [SZ.na_dloni(0.0, -0.17, 0.0), SZ.na_dloni(0.0, -0.02, 0.012), SZ.na_dloni(0.0, 0.13, 0.0)],
                   0.09, 0.03, "g", n=4.0, segm=10, szer=(1, 0, 0), konce=("kopula", "kopula"), kopula=0.3,
                   tony=[{"ny": [0.5, 1.0], "ton": "gj"}]))                      # złota tabliczka
    for dy, szer in ((-0.12, 0.05), (-0.065, 0.03), (0.0, 0.055), (0.06, 0.035)):  # hieroglify
        cz.append(loft(S, [SZ.na_dloni(-szer, dy, 0.04), SZ.na_dloni(szer, dy, 0.04)], 0.01, 0.01, "gd", segm=4,
                       bez_decymacji=True))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.1, 0.04), 0.022, "gd", skala=(1.0, 1.0, 0.5), segm=8, n=4))
    cz.append(klejnot(ST, (RX, 0.97, 0.37), 0.05, 0.07, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    return SF_.rzecz("rekawice", "Karwasze z Hieroglifami", "Sphinx Gaze Gloves", (975, 660, 1370, 935),
                     {S: _s("LeftHand", 1600, para="x"), ST: _s("LeftHand", 40, "5CF2E6", "x")}, cz,
                     {"Efekt_Iskry": (RX, 0.86, 0.42)}, {ST: {"neon": "5CF2E6", "puls": 0.7}}, "puls",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def sfinks_pas():
    """Pas z piaskowca: z przodu turkusowe kocie oko (świeci) w złotej soczewce ze źrenicą, po bokach złote szewrony,
    na bokach turkusowe pęknięcia."""
    S = "Pas"
    P = SZ.Pas(S, "a", brzeg="ad")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "aj"}])]
    zf, y = P.przod(0.0)[2], P.ys
    cz.append(kula(S, (0.0, y, zf + 0.005), 0.15, "g", skala=(1.6, 0.95, 0.32), segm=16, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))                      # złota soczewka
    cz.append(kula(ST, (0.0, y, zf + 0.035), 0.105, "n", skala=(1.5, 0.82, 0.3), segm=14, n=6))   # oko
    cz.append(kula(S, (0.0, y, zf + 0.06), 0.075, "c", skala=(0.26, 1.0, 0.22), segm=10, n=5))     # źrenica
    for zn in (1, -1):                                                            # złote szewrony ku oku
        for dx in (0.3, 0.42):
            pts = [P.punkt(zn * (dx + 0.06), wys=0.014, y=y + 0.075), P.punkt(zn * dx, wys=0.018, y=y),
                   P.punkt(zn * (dx + 0.06), wys=0.014, y=y - 0.075)]
            cz.append(loft(S, pts, 0.03, 0.02, "g", n=2.4, segm=6, szer=(1, 0, 0), kopula=0.5, ile=5,
                           bez_decymacji=True, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
        pts = [P.punkt(zn * 0.62, wys=0.008, y=y + 0.08), P.punkt(zn * 0.67, wys=0.008, y=y + 0.01),
               P.punkt(zn * 0.62, wys=0.008, y=y - 0.04), P.punkt(zn * 0.66, wys=0.008, y=y - 0.08)]
        cz.append(loft(ST, pts, 0.014, 0.01, "n", segm=4, ile=6, bez_decymacji=True))   # pęknięcie (świeci)
    return SF_.rzecz("pas", "Pas z Kryształowym Okiem", "Sphinx Gaze Belt", (1430, 710, 1785, 860),
                     {S: _s("LowerTorso", 2000), ST: _s("LowerTorso", 160, "5CF2E6")}, cz,
                     {"Efekt_Iskry": (0.0, y, zf + 0.2)}, {ST: {"neon": "5CF2E6", "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def sfinks_buty():
    """Wysokie buty z piaskowca: wywinięta cholewa, złota opaska nad kostką, stopa jak lwia łapa ze złotymi pazurami."""
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "ad", mankiet="aj")
    cz.append(_pierscien(SG, (BX, 0.2, 0.0), 0.315, 0.042, "g", przechyl=0.0, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="lapa", podeszwa="ad")
    cz += SZ.pazury_stopy(SS, "g", "gj")
    return SF_.rzecz("buty", "Buty z Łapami Sfinksa", "Sphinx Gaze Boots", (1825, 640, 2230, 965),
                     {SG: _s("LeftLowerLeg", 1400, para="x"), SS: _s("LeftFoot", 1100, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def spojrzenie_sfinksa():
    return SF_.zestaw("Zwiadowca, Pustynia", [sfinks_helm(), sfinks_klata(), sfinks_rekawice(), sfinks_pas(),
                                               sfinks_buty()])


# =========================================================================== INSYGNIA KOCIEGO FARAONA (Mag, Pustynia)
# Rząd 3 arkusza: nakrycie faraona (nemes) w złote i turkusowe pasy ze złotym kotem na czole i bocznymi połami;
# biała lniana szata ze złotym kołnierzem usekh z turkusami i złotymi lamówkami; płowe rękawice ze złotymi
# bransoletami ze skarabeuszem; miedziany pas ze złotą tarczą-klamrą i fartuszkiem w pasy; turkusowo-złote buty
# z turkusami i płowymi łapami. Broń: Berło Kociego Faraona (bronie_gladkie_pustynia.py). Świeci (Swiec_Turkus)
# turkus 5CF2E6 jak oczy i klejnoty całej Pustyni.
PF = {"g": "F0AE1A", "gj": "FFD95C", "gd": "BC780C",                               # złoto
      "t": "2FB8B0", "tj": "6FE0D6", "td": "1E8A84",                               # turkus pasów
      "w": "F4EEE2", "wj": "FFFFFA", "wd": "D2C8B4",                               # len
      "a": "D2A26A", "aj": "E6BE8A", "ad": "A87A48",                               # płowe (rękawice, łapy)
      "m": "C77B44", "mj": "DD9A62", "md": "8E5230",                               # miedź pasa
      "c": "4A2E1E", "k": "E39A8A", "u": "F0A6B4", "n": "5CF2E6"}
FK_ = Zestaw("pustynia_legenda_faraon", "Insygnia Kociego Faraona", "mag", ARKUSZ, PF, "5CF2E6", "FFE27A", uszy="g")


def faraon_helm():
    """Nemes: złota skorupa i sklepienie w poziome turkusowe pasy, złoty rant wokół twarzy, boczne poły w pasy
    do ramion, na czole złota kocia głowa (zamiast węża) z turkusowymi oczami."""
    S = "Helm"
    cz = SZ.skorupa(S, "g", "gj", "gd", rant="g", policzki=None, plyty=0)
    cz[0]["tony"] = list(cz[0].get("tony") or []) + [{"y": [y0, y0 + 0.13], "ton": "t"} for y0 in (2.2, 2.5, 2.8)]
    skl = SZ.sklepienie(S, "g", "gj", rant="g", wys=SZCZYT, tony=[{"ny": [0.5, 1.0], "ton": "gj"}])
    skl[0]["tony"] = list(skl[0].get("tony") or []) + [{"y": [y0, y0 + 0.12], "ton": "t"} for y0 in (3.17, 3.43)]
    cz += skl
    pasy = [{"y": [y0, y0 + 0.12], "ton": "t"} for y0 in (1.98, 2.24, 2.5, 2.76, 3.02)]
    cz += obie(loft(S, [(0.99, 1.92, 0.42), (1.03, 2.45, 0.47), (1.04, 3.05, 0.56)], [0.13, 0.14, 0.14],
                    [0.29, 0.3, 0.34], "g", n=2.4, segm=12, kopula=0.4, ile=8,
                    tony=[{"ny": [0.5, 1.0], "ton": "gj"}] + pasy))                # boczne poły nemes
    # złota kocia głowa na czole
    cz.append(kula(S, _cp(0.0, 3.42, 0.04), 0.21, "g", skala=(1.1, 0.95, 0.55), segm=14, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))                      # (runda 1: większa)
    for zn in (1, -1):
        cz.append(stozek(S, _cp(0.12 * zn, 3.55, 0.04), _cp(0.18 * zn, 3.76, 0.03), 0.07, "g", r1=0.012,
                         tony=[{"t": [0.5, 1.0], "ton": "gj"}]))                  # uszy
        cz.append(klejnot(SE_F, _cp(0.085 * zn, 3.45, 0.15), 0.03, 0.042, "n", segm=4, skala=(1.4, 0.8, 0.5)))  # oczy
    cz.append(kula(S, _cp(0.0, 3.37, 0.16), 0.03, "gd", skala=(1.3, 0.8, 0.6), segm=8, n=4))     # nosek
    zf = _cp(0.0, 3.44, 0.0)[2]
    return FK_.rzecz("helm", "Nakrycie Faraona w Pasy", "Pharaoh Striped Headdress", (42, 1070, 456, 1493),
                     {S: _s("Head", 5600), SE_F: _s("Head", 60, "5CF2E6")}, cz,
                     {"Efekt_Iskry": (0.0, 3.44, zf + 0.2)}, {SE_F: {"neon": "5CF2E6", "puls": 0.8}}, "puls,aura",
                     uszy=FK_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def faraon_klata():
    """Biała lniana szata: złoty kołnierz usekh na piersi i ramionach (turkusowy pas, turkusy — świecą), złote
    lamówki pół z przodu, złoty rąbek, biała peleryna ze złotym brzegiem, białe naramienniki ze złotym rantem."""
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "w", "wj", rabek="g", kolnierz="g", n=3.4)
    cz = [K.bryla()]
    cz.append(loft(S, [(0, 1.5, 0.0), (0, 1.62, 0.0), (0, 1.75, 0.0), (0, 1.87, 0.0)], [0.91, 0.905, 0.88, 0.77],
                   [0.78, 0.77, 0.75, 0.66], "g", n=3.4, segm=32, konce=("plaski", "kopula"), kopula=0.3, ile=8,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}, {"y": [1.6, 1.68], "ton": "t"},
                         {"y": [1.49, 1.53], "ton": "gd"}, {"y": [1.72, 1.74], "ton": "gd"}]))  # usekh (runda 1: szerszy)
    for x in (-0.62, -0.36, 0.36, 0.62):
        cz.append(klejnot(SE_F, K.punkt(x, 1.64, 0.085), 0.055, 0.075, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    cz.append(klejnot(S, K.punkt(0.0, 1.62, 0.07), 0.13, 0.17, "g", segm=6, skala=(1.0, 1.0, 0.45)))
    cz.append(klejnot(SE_F, K.punkt(0.0, 1.62, 0.115), 0.085, 0.115, "n", segm=6, skala=(1.0, 1.0, 0.55)))
    for zn in (1, -1):                                                             # złote lamówki pół
        cz.append(K.zyla(S, [(0.15 * zn, 1.48), (0.17 * zn, 1.3), (0.21 * zn, 1.03)], "g", s0=0.035, grub=0.02,
                         wys=0.01))
    P = SZ.Plaszcz(ton="w", jasny="wj", rant="g", naprzemian=("w", "wd", "w", "wj", "w", "wd", "w"))
    cz += P.czesci()
    cz += SZ.naramiennik(SN, "w", "wj", rant="g", spod="wd", skala=0.9)
    return FK_.rzecz("klata", "Szata ze Złotym Kołnierzem", "Robe with Golden Collar", (481, 1086, 947, 1491),
                     {S: _s("UpperTorso", 4200), SE_F: _s("UpperTorso", 200, "5CF2E6"), **P.siatki(),
                      SN: _s("LeftUpperArm", 1300, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.62, 0.95)}, {SE_F: {"neon": "5CF2E6", "puls": 0.7}}, "puls,aura",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def faraon_rekawice():
    """Płowa rękawica, szeroka złota bransoleta na nadgarstku z turkusami (świecą), na niej złoty skarabeusz,
    nad nim złoty wachlarz-lotos na grzbiecie dłoni."""
    S = "Rekawica"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet=None, rozchyl=0.36)
    cz.append(_pierscien(S, (RX, 0.95, 0.0), 0.345, 0.065, "g", przechyl=0.02,
                         tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))               # bransoleta
    for k in (35, 145):                                                          # turkusy po bokach bransolety
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        cz.append(klejnot(SE_F, (RX + c * 0.39, 0.95, s_ * 0.39), 0.035, 0.05, "n", segm=4,
                          skala=(1.0, 1.0, 0.5), rot=(0, 90 - k, 0)))
    cz.append(kula(S, (RX, 0.95, 0.4), 0.085, "g", skala=(0.95, 1.2, 0.55), segm=12, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))                      # skarabeusz: pancerz
    cz.append(kula(S, (RX, 0.86, 0.39), 0.04, "gd", skala=(1.2, 0.9, 0.6), segm=8, n=4))        # głowa
    cz.append(loft(S, [(RX, 1.04, 0.425), (RX, 0.88, 0.44)], 0.006, 0.008, "gd", segm=4, bez_decymacji=True))
    for dx in (-0.1, 0.0, 0.1):                                                  # wachlarz-lotos nad skarabeuszem
        cz.append(kula(S, SZ.na_dloni(dx, -0.1 + abs(dx) * 0.4, 0.015), 0.055, "g", skala=(0.8, 1.15, 0.4),
                       segm=8, n=4, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    return FK_.rzecz("rekawice", "Rękawice z Bransoletami Skarabeuszy", "Scarab Bracelet Gloves",
                     (979, 1120, 1377, 1468),
                     {S: _s("LeftHand", 1800, para="x"), SE_F: _s("LeftHand", 40, "5CF2E6", "x")}, cz,
                     {"Efekt_Iskry": (RX, 0.95, 0.5)}, {SE_F: {"neon": "5CF2E6", "puls": 0.7}}, "puls",
                     zakrywa=SZ.DLONIE_ZAKRYWA)


def faraon_pas():
    """Miedziany pas ze złotymi brzegami, złota tarcza-klamra z turkusem (świeci), z przodu krótki fartuszek
    w turkusowo-złote pasy."""
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="g")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    zf, y = P.przod(0.0)[2], P.ys
    cz.append(loft(S, [(0.0, y, zf - 0.03), (0.0, y, zf + 0.06)], 0.15, 0.15, "g", n=2.0, segm=24, szer=(1, 0, 0),
                   konce=("plaski", "kopula"), kopula=0.35, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))                       # tarcza-klamra
    cz.append(_okrag_z(S, (0.0, y, zf + 0.07), 0.12, 0.016, "gd"))
    cz.append(klejnot(SE_F, (0.0, y, zf + 0.085), 0.045, 0.06, "n", segm=6, skala=(1.0, 1.0, 0.5)))
    pasy = [{"y": [y0, y0 + 0.05], "ton": "t"} for y0 in (0.6, 0.5, 0.4)]
    cz.append(loft(S, [(0.0, y - 0.12, zf + 0.01), (0.0, 0.5, zf + 0.04), (0.0, 0.36, zf + 0.06)], [0.12, 0.13, 0.14],
                   0.025, "g", n=4.0, segm=10, szer=(1, 0, 0), konce=("plaski", "plaski"), ile=6,
                   tony=[{"ny": [0.5, 1.0], "ton": "gj"}] + pasy))                # fartuszek w pasy
    return FK_.rzecz("pas", "Pas ze Złotą Klamrą", "Golden Buckle Belt", (1418, 1122, 1796, 1465),
                     {S: _s("LowerTorso", 2200), SE_F: _s("LowerTorso", 60, "5CF2E6")}, cz,
                     {"Efekt_Iskry": (0.0, y, zf + 0.2)}, {SE_F: {"neon": "5CF2E6", "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def faraon_buty():
    """Turkusowe buty: złoty wywinięty brzeg, złote pionowe listwy i opaski, turkus u góry z przodu (świeci),
    płowe łapy."""
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "t", "tj", "td", mankiet="g")
    for k in (90, 30, 150):                                                       # złote listwy (przód i boki)
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        x = 0.3 * math.copysign(abs(c) ** (2.0 / 3.4), c)
        zz = 0.295 * math.copysign(abs(s_) ** (2.0 / 3.4), s_)
        cz.append(loft(SG, [(BX + x, 0.2, zz), (BX + x * 1.01, 0.33, zz * 1.01), (BX + x, 0.46, zz)], 0.03, 0.02,
                       "g", szer=(-s_, 0, c), segm=6, kopula=0.6, ile=4, bez_decymacji=True,
                       tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz.append(_pierscien(SG, (BX, 0.2, 0.0), 0.315, 0.035, "g", przechyl=0.0, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz.append(klejnot(SE_F, (BX, 0.4, 0.335), 0.045, 0.065, "n", segm=4, skala=(1.0, 1.0, 0.5)))
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="lapa", podeszwa="ad")
    return FK_.rzecz("buty", "Sandały Faraona", "Pharaoh Sandals", (1806, 1123, 2273, 1474),
                     {SG: _s("LeftLowerLeg", 1600, para="x"), SS: _s("LeftFoot", 1000, para="x"),
                      SE_F: _s("LeftLowerLeg", 40, "5CF2E6", "x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)},
                     {SE_F: {"neon": "5CF2E6", "puls": 0.6}}, "pyl,puls", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def insygnia_kociego_faraona():
    return FK_.zestaw("Mag, Pustynia", [faraon_helm(), faraon_klata(), faraon_rekawice(), faraon_pas(),
                                         faraon_buty()])


LEGENDY = {"pustynia_legenda_klepsydra": straznik_klepsydry,
           "pustynia_legenda_sfinks": spojrzenie_sfinksa,
           "pustynia_legenda_faraon": insygnia_kociego_faraona}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LEGENDY.items():
        zg.ZESTAWY[id_] = fn
