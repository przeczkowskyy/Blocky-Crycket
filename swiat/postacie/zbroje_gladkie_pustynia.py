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
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, KAMERA, SZATA_PRZECHODZI, Zestaw, _pierscien, _s
from swiat.postacie.zbroje_gladkie_las_epickie import NEON as NEON_E, NEON2 as NEON2_E, SE as SE_E  # noqa: E402
from swiat.postacie.zbroje_gladkie_las_epickie import ZestawEpik, _ametyst, _sznurek  # noqa: E402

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
    for id_, fn in {**LEGENDY, **EPIKI, **globals().get("RZADKIE", {}), **globals().get("ZWYKLE", {})}.items():  # Karol 18.12 (zadanie: zwykłe Pustyni)
        zg.ZESTAWY[id_] = fn


# =========================================================================== SETY EPICKIE PUSTYNI (Lv 38, D-299)
# Arkusz assets/refs/przedmioty_pustynia/pustynia_epickie.jpg (seed 4404): rząd 1 Pancerz Skarabeusza (Wojownik, z tarczą),
# rząd 2 Strój Cierniogona (Zwiadowca), rząd 3 Szaty Piaskowira (Mag). Efekt epicki jak w Lesie: tylko mały fioletowy
# ametyst (Swiec_Ametyst, sam puls). Poprawki z ZLECENIE.md: twarz odsłonięta, kaptur Cierniogona pusty w środku,
# rękawice Piaskowira jako wir pyłu.
ARKUSZ_E = "../przedmioty_pustynia/pustynia_epickie.jpg"
SA = SE_E
SZCZYT_E = 3.72                      # domyślna kopuła (jak legenda Klepsydry): można użyć _kp/_cp/_grzebien


def _cpe(x, y, wys=0.0):
    return SZ.czolo_pkt(x, y, wys, szczyt=SZCZYT_E)


# ---------------------------------------------------------------------------- PANCERZ SKARABEUSZA (Wojownik)
# Rząd 1: miedziano-brązowy hełm z kocimi uszami i dwiema czułkami z kulkami, fioletowy romb na czole; kirys z miedzi
# z turkusowym brzuchem w pasach i fioletowym rombem; rękawice-łapy ze stalowymi pazurami i fioletowym mankietem;
# skórzany pas z fioletowym rombem i piaskową kulą; wysokie skórzane buty z fioletowymi paskami, miedzianym rogiem
# i kolcami. Broń: Piaskowy Korbacz (kula na łańcuchu), tarcza: Zwinięty Skarabeusz (bronie_gladkie_pustynia.py).
PE = {"a": "C47A32", "aj": "E5A456", "ad": "8E5220",                              # miedź
      "t": "6FD0BF", "tj": "A9F0E0", "td": "3E9C8E",                              # turkusowa patyna
      "p": "8A4CC8", "pj": "B07CEB", "pd": "5E2E96",                              # fiolet
      "b": "AE7632", "bj": "CF9A52", "bd": "7C4E24",                              # skóra rękawic i butów
      "m": "7A4A2A", "mj": "9A6438", "md": "553320",                              # pas
      "s": "9AA2AC", "sj": "D0D6DE", "sd": "6A727C",                              # stal
      "d": "D8B878", "dj": "EBD39C", "dd": "A88A52",                              # piasek
      "c": "3A2414", "u": "F0A6B4", "n": NEON_E}
SC_ = ZestawEpik("pustynia_epik_skarabeusz", "Pancerz Skarabeusza", "wojownik", ARKUSZ_E, PE, NEON_E, NEON2_E, uszy="a")


# Karol 21.12 (zadanie: kaptury Pustyni v3) — dawny SZ.skorupa + SZ.sklepienie (walec z wieczkiem, z tyłu „wiaderko”)
# zastąpiony kroplą v3. Ikona pokazuje metalowy hełm, nie tkaninę: ta sama bryła co kaptur v3 (KP.KAPTUR, z boku łuk do
# karku), ale bez fałd i bez zwoju pod brodą — gładka miedź, gruby rant otworu na twarz (policzki jak na ikonie),
# metalowy rąbek u dołu, wypukłe żebro elytr w tonie miedzi (bez ciemnego rowka — pionowy pas czytał się jak ściana).
def skarabeusz_helm():
    """Hełm Skarabeusza (v3): miedziana kropla z rantem wokół twarzy, żebro elytr od czoła przez czubek do potylicy,
    dwie czułki z kulkami, fioletowy romb w miedzianej oprawie nad czołem (świeci: Swiec_Ametyst)."""
    from swiat.postacie import zbroje_gladkie_kaptury as KP
    S = "Helm"
    # okrąglejsza niż kaptur (wykładnik n mniejszy — metal bez fałd z n kaptura czytał się z tyłu jak skrzynka, runda 1);
    # dół zostaje prawie prostokątny (obejmuje dolne rogi klocka głowy), na y 3,02–3,42 n jak w kapturze (przednie górne
    # rogi klocka głowy pod rantem — zapas pokrycia ≥ 0,05)
    # N na y 3,30–3,42 = 4,6 / 4,4 (pełniejsze przednie rogi: zapas nad rogiem głowy ≥ 0,05; było 4,3 / 4,1 → 0,0496)
    O = KP.Oslona(**dict(KP.KAPTUR, N=[5.5, 5.0, 3.8, 3.1, 3.0, 3.5, 3.8, 4.6, 4.4, 3.3, 3.0, 2.7, 2.5, 2.35, 2.25, 2.15,
                                        2.1]))
    cz, O = KP.kaptur_miekki(S, "a", "aj", "ad", wnetrze="c", oslona=O, brzeg=KP.BRZEG_V3, faldy=False, zwoj=False,
                             ile_brzegu=21, brzeg_staly=True, segm=32, kopula=0.3, swiatlo=0.86,
                             tony=[{"ny": [-1.0, -0.6], "ton": "ad"}])
    cz += KP.rabek_i_faldy(S, O, "a", "aj", "ad", y_rabka=1.87, faldy=(), boki=False, r_rabka=0.055, ile_rabka=1.0,
                           segm=8)                                                   # rąbek z tyłu i po bokach
    # pokrywy skrzydeł (elytra) na tyle hełmu: dwie wypukłe płyty od czubka do karku, zbiegające się ku dołowi;
    # między nimi żebro — sylwetka skarabeusza zamiast płaskiej ściany
    for zn in (1, -1):
        cz.append(O.grzbiet(S, 90 - 26 * zn, 90 - 13 * zn, 3.74, 2.2, [0.2, 0.4, 0.2], [0.025, 0.05, 0.025], "a",
                            zanurz=0.02, segm=10, ile_loftu=11, tony=[{"ny": [0.35, 1.0], "ton": "aj"},
                                                                      {"ny": [-1.0, -0.55], "ton": "ad"}]))
    # żebro elytr: od czoła przez czubek do karku — wypukłe, w tonie miedzi z jasnym grzbietem
    zebro = [O.punkt(270, y, 0.0) for y in (3.58, 3.70, 3.80)] + [(0.0, 3.905, -0.13)] + \
        [O.punkt(90, y, 0.03) for y in (3.80, 3.62, 3.3, 2.9, 2.4)]
    cz.append(loft(S, zebro, 0.045, 0.04, "a", n=2.4, segm=8, szer=(1, 0, 0), kopula=0.5, ile=19, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.0], "ton": "aj"}, {"n": [0, 0, -1, 0.75], "ton": "aj"}]))
    # czułki: cienkie pręty z czoła w górę i na zewnątrz, kulki na końcach (przed uszami — uszy z ≤ 0,18)
    for zn in (1, -1):
        p0 = O.punkt(270 + 13 * zn, 3.62, -0.01)
        pts = [p0, (p0[0] + 0.1 * zn, p0[1] + 0.45, p0[2] + 0.06), (p0[0] + 0.24 * zn, p0[1] + 0.88, p0[2] + 0.09),
               (p0[0] + 0.28 * zn, p0[1] + 1.16, p0[2] + 0.07)]
        cz.append(loft(S, pts, [0.05, 0.04, 0.035, 0.03], [0.05, 0.04, 0.035, 0.03], "ad", segm=8,
                       konce=("kopula", "kopula"), ile=9, bez_decymacji=True,
                       tony=[{"t": [0.0, 0.2], "ton": "a"}]))
        cz.append(kula(S, pts[-1], 0.1, "a", segm=10, n=6, tony=[{"ny": [0.3, 1.0], "ton": "aj"}]))
    # fioletowy romb w miedzianej oprawie na środku rantu nad czołem (jak na ikonie: nad otworem na twarz)
    pg = (0.0, 3.25, 0.975)
    cz.append(kula(S, pg, 0.21, "ad", skala=(0.78, 1.0, 0.3), rot=(-12, 0, 0), segm=12, n=6,
                   tony=[{"ny": [0.6, 1.0], "ton": "a"}]))
    gem = (0.0, 3.255, 1.025)
    cz.append(_ametyst(gem, 0.12, 0.17, rot=(-12, 0, 0)))
    return SC_.rzecz("helm", "Hełm Skarabeusza", "Scarab Helm", (40, 30, 480, 510),
                     {S: _s("Head", 5500), SA: _s("Head", 100, NEON_E)}, cz,
                     {"Efekt_Iskry": (0.0, gem[1], gem[2] + 0.12)}, {SA: {"neon": NEON_E, "puls": 0.6}}, "puls",
                     uszy=SC_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def skarabeusz_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="ad", n=3.6,
                 tony=[{"y": [1.0, 1.5], "kat": [215, 325], "ton": "t"}])            # turkusowy brzuch z przodu
    cz = [K.bryla()]
    # pasy brzucha (miedziane żebra między turkusowymi płatami) i rozcięcie środkiem
    for y in (1.12, 1.27, 1.42):
        cz.append(K.zyla(S, [(-0.62, y), (-0.3, y - 0.02), (0.0, y - 0.03), (0.3, y - 0.02), (0.62, y)], "ad", s0=0.03,
                         grub=0.022, wys=0.012))
    cz.append(K.zyla(S, [(0.0, 1.5), (0.0, 1.35), (0.0, 1.2), (0.0, 1.02)], "ad", s0=0.035, grub=0.025, wys=0.012))
    # miedziane żebra piersi (V od obojczyków do mostka), jasna lamówka
    for zn in (1, -1):
        cz.append(K.zyla(S, [(zn * 0.62, 1.78), (zn * 0.42, 1.68), (zn * 0.2, 1.58), (0.0, 1.5)], "aj", s0=0.04,
                         grub=0.03, wys=0.02))
        cz.append(K.guz(S, zn * 0.36, 1.62, 0.2, "aj", plaski=0.3, skala=(1.3, 0.8), segm=10, n=5, wys=0.012,
                        tony=[{"ny": [0.45, 1.0], "ton": "aj"}]))
    # fioletowy romb w miedzianej oprawie na mostku
    cz.append(K.guz(S, 0.0, 1.56, 0.17, "ad", plaski=0.45, skala=(0.9, 1.2), wys=0.03,
                    tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))
    cz.append(_ametyst(K.punkt(0.0, 1.56, 0.1), 0.095, 0.145))
    # grzbiet: rowek elytr i dwa płaty turkusu na plecach
    cz.append(K.zyla(S, [(0.0, 1.8), (0.0, 1.5), (0.0, 1.2), (0.0, 1.0)], "ad", s0=0.04, grub=0.026, tyl=True, wys=0.012))
    for zn in (1, -1):
        cz.append(K.guz(S, zn * 0.34, 1.3, 0.3, "t", tyl=True, plaski=0.2, skala=(1.0, 1.35), segm=12, n=4,
                        wys=0.01, tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))
    # naramienniki: miedziane, z dwoma żebrami i turkusowym oczkiem
    cz += SZ.naramiennik(SN, "a", "aj", rant="ad", spod="c", skala=1.08, plyty=True)
    cz.append(kula(SN, (1.1, 2.09, 0.0), 0.11, "t", skala=(1.2, 0.5, 1.0), segm=8, n=4,
                   tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))
    return SC_.rzecz("klata", "Pancerz Skarabeusza", "Scarab Plate", (490, 30, 900, 510),
                     {S: _s("UpperTorso", 4200), SA: _s("UpperTorso", 100, NEON_E),
                      SN: _s("LeftUpperArm", 1300, para="y180")}, cz,
                     {"Efekt_Iskry": (0.0, 1.56, 0.95)}, {SA: {"neon": NEON_E, "puls": 0.5}}, "puls",
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def skarabeusz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="p", mankiet_cien="pd")
    cz.append(_pierscien(S, (RX, 0.955, 0.0), 0.31, 0.03, "pd", przechyl=0.0))            # granica mankietu
    cz += SZ.pazury(S, "s", "sj", ile=4, dl=1.0, klykcie="bj")
    cz.append(kula(S, SZ.na_dloni(0.0, 0.0, -0.02), 0.21, "a", skala=(1.2, 0.9, 0.35), segm=10, n=5,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))                               # miedziana płytka na grzbiecie
    return SC_.rzecz("rekawice", "Rękawice Skarabeusza", "Scarab Gauntlets", (905, 30, 1290, 510),
                     {S: _s("LeftHand", 1800, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def skarabeusz_pas():
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="md")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    cz += P.klamra("s", "sd", szer=0.05, x=0.28)
    q = P.przod(0.0)
    zf = q[2]
    cz.append(klejnot(S, (0.0, P.ys, zf + 0.04), 0.2, 0.22, "s", segm=4, skala=(1.0, 1.0, 0.35),
                      tony=[{"ny": [0.3, 1.0], "ton": "sj"}]))                             # stalowa oprawa
    cz.append(_ametyst((0.0, P.ys, zf + 0.09), 0.11, 0.15))
    # piaskowa kula na paseczku z boku
    p = P.punkt(0.5, wys=0.03)
    cz.append(loft(S, [(p[0], P.y0 + 0.02, p[2]), (p[0] + 0.02, P.y0 - 0.12, p[2] + 0.04)], 0.025, 0.02, "md",
                   segm=6, bez_decymacji=True))
    cz.append(kula(S, (p[0] + 0.02, P.y0 - 0.25, p[2] + 0.06), 0.13, "d", skala=(1.0, 1.05, 1.0), segm=10, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "dj"}, {"ny": [-1.0, -0.4], "ton": "dd"}]))
    return SC_.rzecz("pas", "Pas Skarabeusza", "Scarab Belt", (1290, 150, 1680, 345),
                     {S: _s("LowerTorso", 2400), SA: _s("LowerTorso", 80, NEON_E)}, cz,
                     {"Efekt_Iskry": (0.0, P.ys, zf + 0.2)}, {SA: {"neon": NEON_E, "puls": 0.6}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def skarabeusz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "bd", mankiet=None)
    cz.append(_pierscien(SG, (BX, 0.50, 0.0), 0.296, 0.032, "p", przechyl=0.0, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    cz.append(_pierscien(SG, (BX, 0.30, 0.0), 0.298, 0.03, "p", przechyl=0.0, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    cz.append(_pierscien(SG, (BX, 0.40, 0.0), 0.298, 0.03, "p", przechyl=0.0, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    cz.append(stozek(SG, (BX, 0.44, 0.27), (BX, 0.66, 0.5), 0.1, "a", tony=[{"t": [0.5, 1.0], "ton": "aj"}]))  # róg
    for y in (0.22, 0.32, 0.42):                                                         # stalowe kolce na zewnątrz
        cz.append(stozek(SG, (BX + 0.28, y, 0.0), (BX + 0.46, y + 0.04, 0.0), 0.045, "s",
                         tony=[{"t": [0.5, 1.0], "ton": "sj"}]))
    cz += SZ.stopa(SS, "b", "bj", "bd", rodzaj="but", nosek="a", podeszwa="c")
    return SC_.rzecz("buty", "Buty Skarabeusza", "Scarab Boots", (1668, 60, 2010, 510),
                     {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def pancerz_skarabeusza():
    return SC_.zestaw("Wojownik, Pustynia", [skarabeusz_helm(), skarabeusz_klata(), skarabeusz_rekawice(),
                                             skarabeusz_pas(), skarabeusz_buty()])


# ---------------------------------------------------------------------------- STRÓJ CIERNIOGONA (Zwiadowca)
# Rząd 2: ciemnozielony kaptur z kocimi uszami (w środku PUSTY — twarz kota zostaje odsłonięta, bez narysowanej twarzy),
# wokół niego łuk z kaktusowych kulek jak ogon skorpiona, na końcu różowo-fioletowy kwiat z fioletowym piórem;
# miętowa kamizelka z różowymi szwami i fioletowymi naramiennikami; miętowe rękawice-łapy z fioletowym mankietem;
# skórzany pas z fioletowym kwiatem i kaktusikiem; miętowe buty z fioletowym mankietem i kolcami. Broń: Łuk z Kaktusowych Kulek.
PC = {"g": "35503F", "gj": "52735C", "gd": "22362A",                              # kaptur
      "t": "86D2BC", "tj": "B5F0DE", "td": "4E9C88",                              # mięta (kamizelka, rękawice, buty)
      "r": "F08CB4", "rj": "FFB8D4", "rd": "C25A82",                              # róż (szwy)
      "p": "8A4CC8", "pj": "B07CEB", "pd": "5E2E96",                              # fiolet
      "k": "8ED8B8", "kj": "C4F7E0", "kd": "4FA088",                              # kulki kaktusa
      "m": "7A4A2A", "mj": "9A6438", "md": "553320",                              # pas
      "s": "E8E2D0", "sd": "B8B2A0",                                              # kolce
      "f": "F25BA0", "fj": "FF9CC8", "v": "9A5CE0", "vj": "C29CF2",              # kwiat
      "c": "1E2A22", "u": "F0A6B4", "n": NEON_E}
CG_ = ZestawEpik("pustynia_epik_cierniogon", "Strój Cierniogona", "zwiadowca", ARKUSZ_E, PC, NEON_E, NEON2_E, uszy="g")


def _kwiat_plaski(S, srodek, r, ile=8, ton_a="f", ton_aj="fj", ton_b="v", ton_bj="vj", faza=12.0, szer=(0, 0, 1)):
    """Płaski kwiat o płatkach w płaszczyźnie XY (grubość wzdłuż Z): na przemian dwa tony, dłuższe i krótsze płatki."""
    cz = []
    for i in range(ile):
        a = math.radians(360.0 * i / ile + faza)
        dx, dy = math.cos(a), math.sin(a)
        dl = r if i % 2 == 0 else r * 0.84
        ton, tj = (ton_a, ton_aj) if i % 2 == 0 else (ton_b, ton_bj)
        z0 = 0.0 if i % 2 == 0 else -0.012
        p0 = (srodek[0] + dx * r * 0.18, srodek[1] + dy * r * 0.18, srodek[2] + z0)
        p1 = (srodek[0] + dx * dl, srodek[1] + dy * dl, srodek[2] + z0)
        cz.append(SZ.lisc(S, p0, p1, r * 0.3, ton, szer=(-dy, dx, 0.0), grub=0.03, tony=[{"t": [0.5, 1.0], "ton": tj}]))
    return cz


# Karol 21.12 (zadanie: kaptury Pustyni v3) — w grze od wdrożenia; dawny SZ.kaptur (walec, „wiaderko”) usunięty
def cierniogon_helm():
    """Miękki kaptur z fałdami (zbroje_gladkie_kaptury.kaptur_miekki, v3 przyjęte przez Karola 21.12): sylwetka
    kropli (KP.KAPTUR) — z tyłu i z boku zwęża się do karku, fałdy wachlarzem zbiegają się do karku (KP.FALDY_V3), brzeg
    KP.BRZEG_V3 przykrywa pas czoła; łuk z kaktusowych kulek na większym promieniu niż przy starym walcu."""
    from swiat.postacie import zbroje_gladkie_kaptury as KP
    S = "Helm"
    cz, _O = KP.kaptur_miekki(S, "g", "gj", "gd", wnetrze="c", brzeg=KP.BRZEG_V3, faldy_kw=KP.FALDY_V3, bruzdy=(),
                              ile_brzegu=21, ile_zwoju=9, brzeg_staly=True, segm=32, kopula=0.3, swiatlo=0.86)
    R0, CY, CZ_ = 1.46, 3.0, -0.56                    # łuk szerszy niż przy starym walcu: kulki nie toną w tkaninie
    pts, rr, k = [], [], math.radians(-34.0)
    r_a, r_b = 0.2, 0.095
    while k < math.radians(128.0):
        t = (k - math.radians(-34.0)) / math.radians(162.0)
        pts.append((R0 * math.cos(k), CY + R0 * math.sin(k), CZ_))
        rr.append(r_a + (r_b - r_a) * t)
        k += 1.45 * (rr[-1] + (r_a + (r_b - r_a) * min(1.0, t + 0.06))) / 2.0 / R0
    for (px, py, pz), r in zip(pts, rr):
        cz.append(kula(S, (px, py, pz), r, "k", segm=9, n=5,
                       tony=[{"ny": [0.45, 1.0], "ton": "kj"}, {"ny": [-1.0, -0.6], "ton": "kd"}]))
    ke = pts[-1]
    cz += _kwiat_plaski(S, (ke[0] - 0.12, ke[1] + 0.12, ke[2] + 0.1), 0.26)
    cz.append(kula(S, (ke[0] - 0.12, ke[1] + 0.12, ke[2] + 0.14), 0.07, "kj", segm=8, n=4))
    cz.append(SZ.lisc(S, (ke[0] - 0.2, ke[1] + 0.2, ke[2] + 0.02), (ke[0] - 0.62, ke[1] + 0.52, ke[2] - 0.02), 0.17, "pd",
                      szer=(0.7, 0.7, 0.0), grub=0.03, tony=[{"t": [0.45, 1.0], "ton": "pj"}]))
    sw = [kula(SA, (ke[0] - 0.12, ke[1] + 0.12, ke[2] + 0.19), 0.045, "n", skala=(1.0, 1.0, 0.7), segm=8, n=4)]
    return CG_.rzecz("helm", "Kaptur Cierniogona", "Thorntail Hood", (40, 500, 520, 1010),
                     {S: _s("Head", 5500), SA: _s("Head", 60, NEON_E)}, cz + sw,
                     {"Efekt_Iskry": (ke[0] - 0.12, ke[1] + 0.12, ke[2] + 0.3)}, {SA: {"neon": NEON_E, "puls": 0.6}}, "puls",
                     uszy=CG_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def cierniogon_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "t", "tj", rabek="p", kolnierz="p", n=3.6)
    cz = [K.bryla()]
    for zn in (1, -1):                                                           # różowe szwy: panele, boki, pazucha
        cz.append(K.zyla(S, [(zn * 0.46, 1.84), (zn * 0.3, 1.64), (zn * 0.2, 1.34), (zn * 0.2, 1.02)], "r", s0=0.03,
                         grub=0.022, wys=0.012))
        cz.append(K.zyla(S, [(zn * 0.74, 1.7), (zn * 0.8, 1.4), (zn * 0.76, 1.02)], "r", s0=0.03, grub=0.022, wys=0.012))
        cz.append(K.zyla(S, [(zn * 0.46, 1.84), (zn * 0.3, 1.64), (zn * 0.2, 1.34), (zn * 0.2, 1.02)], "r", s0=0.03,
                         grub=0.022, wys=0.012, tyl=True))
    cz.append(K.zyla(S, [(0.0, 1.83), (0.0, 1.02)], "r", s0=0.03, grub=0.022, wys=0.012))
    cz.append(K.zyla(S, [(-0.78, 1.18), (-0.4, 1.17), (0.0, 1.16), (0.4, 1.17), (0.78, 1.18)], "p", s0=0.05, grub=0.03,
                     wys=0.014))                                                  # fioletowy pasek w talii
    cz.append(K.zyla(S, [(-0.78, 1.18), (-0.4, 1.17), (0.0, 1.16), (0.4, 1.17), (0.78, 1.18)], "p", s0=0.05, grub=0.03,
                     wys=0.014, tyl=True))
    for zn in (1, -1):
        cz.append(K.guz(S, zn * 0.4, 1.58, 0.2, "tj", plaski=0.3, skala=(1.25, 0.85), segm=10, n=5, wys=0.01,
                        tony=[{"ny": [0.45, 1.0], "ton": "tj"}]))
    cz.append(K.guz(S, 0.0, 1.16, 0.075, "s", plaski=0.5, segm=8, n=4, wys=0.03))   # klamra paska
    cz += SZ.naramiennik(SN, "p", "pj", rant="pd", spod="c", skala=1.04)
    for p in ((0.86, 2.0, 0.17), (0.86, 1.99, -0.17), (1.2, 1.99, 0.0)):                # nity naramiennika
        cz.append(kula(SN, p, 0.05, "s", skala=(1.0, 0.6, 1.0), segm=6, n=4))
    return CG_.rzecz("klata", "Kamizelka Cierniogona", "Thorntail Vest", (583, 560, 900, 990),
                     {S: _s("UpperTorso", 3800), SN: _s("LeftUpperArm", 1300, para="y180")}, cz, {}, {}, None,
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def cierniogon_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "t", "tj", "td", mankiet="p", mankiet_cien="pd", rozchyl=0.36, pasy=False)
    cz.append(_pierscien(S, (RX, 0.975, 0.0), 0.32, 0.03, "pd", przechyl=0.0))
    cz.append(kula(S, SZ.na_dloni(0.0, -0.06, -0.03), 0.3, "t", skala=(1.05, 0.85, 0.75), segm=12, n=6,
                   tony=[{"ny": [0.45, 1.0], "ton": "tj"}]))                         # okrągła „bokserska” piąstka
    cz.append(kula(S, (RX - 0.3, 0.86, 0.14), 0.1, "t", skala=(0.85, 1.25, 0.85), segm=8, n=5,
                   tony=[{"ny": [0.45, 1.0], "ton": "tj"}]))                         # kciuk
    return CG_.rzecz("rekawice", "Rękawice Cierniogona", "Thorntail Mitts", (947, 580, 1252, 985),
                     {S: _s("LeftHand", 1800, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def cierniogon_pas():
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="md")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    q = P.przod(0.0)
    zf = q[2]
    cz += _kwiat_plaski(S, (0.0, P.ys, zf + 0.04), 0.2, ile=8, ton_a="v", ton_aj="vj", ton_b="p", ton_bj="pj", faza=0.0)
    cz.append(kula(S, (0.0, P.ys, zf + 0.07), 0.07, "kj", segm=8, n=4))
    cz.append(kula(SA, (0.0, P.ys, zf + 0.09), 0.04, "n", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    # kaktusik na wisiorku z prawego boku i mały różowy kwiatek z lewego
    p = P.punkt(0.55, wys=0.03)
    cz.append(loft(S, [(p[0], P.y0 + 0.02, p[2]), (p[0], P.y0 - 0.1, p[2] + 0.03)], 0.02, 0.016, "md", segm=6,
                   bez_decymacji=True))
    cz.append(loft(S, [(p[0], P.y0 - 0.12, p[2] + 0.04), (p[0], P.y0 - 0.34, p[2] + 0.04)], 0.075, 0.075, "k", segm=10,
                   konce=("kopula", "kopula"), tony=[{"ny": [0.4, 1.0], "ton": "kj"}], bez_decymacji=True))
    cz.append(loft(S, [(p[0] + 0.07, P.y0 - 0.2, p[2] + 0.04), (p[0] + 0.15, P.y0 - 0.2, p[2] + 0.04),
                       (p[0] + 0.15, P.y0 - 0.12, p[2] + 0.04)], 0.045, 0.045, "k", segm=8, konce=("kopula", "kopula"),
                   ile=5, bez_decymacji=True))
    q2 = P.punkt(-0.55, wys=0.03)
    cz += _kwiat_plaski(S, (q2[0], P.ys, q2[2] + 0.02), 0.1, ile=6, ton_a="f", ton_aj="fj", ton_b="v", ton_bj="vj")
    return CG_.rzecz("pas", "Pas Cierniogona", "Thorntail Belt", (1402, 653, 1808, 910),
                     {S: _s("LowerTorso", 2400), SA: _s("LowerTorso", 40, NEON_E)}, cz,
                     {"Efekt_Iskry": (0.0, P.ys, zf + 0.2)}, {SA: {"neon": NEON_E, "puls": 0.6}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def cierniogon_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "t", "tj", "td", mankiet="p")
    for y in (0.22, 0.34):
        cz.append(_pierscien(SG, (BX, y, 0.0), 0.297, 0.028, "p", przechyl=0.0, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    for y in (0.2, 0.31, 0.42):                                                   # kolce na zewnętrznej stronie
        cz.append(stozek(SG, (BX + 0.28, y, 0.02), (BX + 0.44, y + 0.05, 0.02), 0.04, "s",
                         tony=[{"t": [0.5, 1.0], "ton": "sd"}]))
    for y in (0.27, 0.38):
        cz.append(stozek(SG, (BX - 0.28, y, 0.02), (BX - 0.4, y + 0.04, 0.02), 0.035, "s",
                         tony=[{"t": [0.5, 1.0], "ton": "sd"}]))
    cz += SZ.stopa(SS, "t", "tj", "p", rodzaj="but", nosek="tj", podeszwa="p")
    return CG_.rzecz("buty", "Buty Cierniogona", "Thorntail Boots", (1840, 610, 2226, 985),
                     {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def stroj_cierniogona():
    return CG_.zestaw("Zwiadowca, Pustynia", [cierniogon_helm(), cierniogon_klata(), cierniogon_rekawice(),
                                              cierniogon_pas(), cierniogon_buty()])


# ---------------------------------------------------------------------------- SZATY PIASKOWIRA (Mag)
# Rząd 3: kapelusz z lodowo-piaskowym zawijasem na czubku (turkusowe i różowe kryształki), piaskowa szata ze złotym
# kołnierzem i różowymi lamówkami z fioletowym kamieniem, rękawice z pyłu w kształcie wiru (poświata to efekt, nie
# geometria), pas z różowo-złotą szarfą i fiolką, buty z mankietem i smugą piaskowego tornada. Broń: Kostur z Piaskową Planetą.
PM = {"d": "D8B878", "dj": "EBD3A6", "dd": "A88A52",                             # piasek
      "y": "E0A030", "yj": "FFD870", "yd": "B07818",                              # złoto
      "p": "8A4CC8", "pj": "B07CEB", "pd": "5E2E96",                              # fiolet
      "r": "F06AA8", "rj": "FF9CC8", "rd": "B84878",                              # róż
      "q": "4CD8D8", "qj": "9AF4F0", "w": "E24CC4", "wj": "FF8EE6",               # kryształy
      "m": "7A4A2A", "mj": "9A6438", "md": "553320",                              # pas
      "z": "CFEDE6", "zj": "F2FFFB", "b": "A8763C", "bj": "C79458",               # szkło, korek
      "c": "3A2A1E", "u": "F0A6B4", "n": NEON_E}
MG_ = ZestawEpik("pustynia_epik_piaskowir", "Szaty Piaskowira", "mag", ARKUSZ_E, PM, NEON_E, NEON2_E, uszy="d")


def _krysztal(S, p, r, h, ton, tj, rot=(0, 0, 0)):
    return klejnot(S, p, r, h, ton, segm=4, rot=rot, skala=(1.0, 1.0, 0.8))


def piaskowir_helm():
    S = "Helm"
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.72, -0.05, 0.7), (0.04, 4.16, -0.06, 0.5), (0.12, 4.5, -0.04, 0.36),
              (0.34, 4.78, -0.02, 0.2), (0.62, 4.92, 0.0, 0.07))
    cz = SZ.kapelusz(S, "d", "dj", "dd", wstega="p", rondo=1.62, czubek=czubek)
    for y, x0, r in ((3.64, 0.02, 0.74), (4.06, 0.03, 0.56), (4.42, 0.09, 0.4)):          # zawijas jak z lodziarki
        cz.append(_pierscien(S, (x0, y, -0.05), r, 0.06, "dj", przechyl=0.05, tony=[{"ny": [0.5, 1.0], "ton": "dj"}]))
    for p, r, h, ton, rot in (((0.52, 3.72, 0.52), 0.07, 0.14, "q", (20, 0, -25)),
                              ((-0.6, 3.92, 0.34), 0.07, 0.15, "w", (15, 0, 25)),
                              ((0.3, 4.12, 0.42), 0.055, 0.11, "q", (25, 0, -15)),
                              ((-0.15, 4.35, 0.3), 0.05, 0.1, "w", (20, 0, 10))):
        cz.append(_krysztal(S, p, r, h, ton, ton + "j", rot))
        cz[-1]["tony"] = [{"ton": ton + "j", "ny": [0.3, 1.0]}]
    cz.append(kula(S, (0.0, 3.34, 0.83), 0.14, "y", skala=(1.0, 1.0, 0.35), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "yj"}]))
    cz.append(_ametyst((0.0, 3.34, 0.87), 0.09, 0.13, skala=(1.0, 1.15, 0.55)))
    return MG_.rzecz("helm", "Kapelusz Piaskowira", "Sandwhirl Hat", (21, 1027, 492, 1477),
                     {S: _s("Head", 5200), SA: _s("Head", 80, NEON_E)}, cz,
                     {"Efekt_Iskry": (0.0, 3.34, 1.0)}, {SA: {"neon": NEON_E, "puls": 0.6}}, "puls",
                     uszy=MG_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def piaskowir_klata():
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    K = SZ.Kirys(S, "d", "dj", rabek="r", kolnierz="y", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                                   # złote brzegi rozcięcia
        cz.append(K.zyla(S, [(0.28 * zn, 1.84), (0.2 * zn, 1.5), (0.16 * zn, 1.0)], "y", s0=0.06, grub=0.03))
    cz.append(K.zyla(S, [(0.62, 1.76), (0.34, 1.5), (0.0, 1.26), (-0.3, 1.05)], "r", s0=0.05, grub=0.03, wys=0.012))
    cz.append(K.zyla(S, [(-0.62, 1.76), (-0.34, 1.5), (-0.1, 1.3)], "rd", s0=0.04, grub=0.026, wys=0.01))
    for zn in (1, -1):                                                                   # fałdy szaty na plecach
        cz.append(K.zyla(S, [(zn * 0.2, 1.8), (zn * 0.3, 1.4), (zn * 0.28, 1.0)], "dd", s0=0.04, grub=0.03, tyl=True,
                         wys=0.01))
    cz.append(K.guz(S, 0.0, 1.72, 0.13, "y", plaski=0.4, skala=(1.0, 1.2), segm=10, n=5,
                    tony=[{"ny": [0.4, 1.0], "ton": "yj"}]))
    cz.append(_ametyst(K.punkt(0.0, 1.72, 0.06), 0.08, 0.115))
    cz.append(SZ.zwoj_kaptura(S, "d", "dj"))
    cz += SZ.dol_szaty(SD, "d", "dj", rant="r", spod="c", pas_przod="y")
    cz += SZ.rekaw(SR, "d", "dj", rant="r", spod="c", dol=0.46)
    cz += SZ.rekaw_gora(SRG, "d", "dj", "c")
    return MG_.rzecz("klata", "Szata Piaskowira", "Sandwhirl Robe", (524, 1070, 931, 1482),
                     {S: _s("UpperTorso", 3400), SA: _s("UpperTorso", 80, NEON_E), SD: _s("LowerTorso", 1000),
                      SR: _s("LeftLowerArm", 800, para="x"), SRG: _s("LeftUpperArm", 600, para="x")}, cz,
                     {"Efekt_Iskry": (0.0, 1.72, 0.8)}, {SA: {"neon": NEON_E, "puls": 0.5}}, "puls",
                     zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def piaskowir_rekawice():
    """Rękawica z pyłu: łapka z piasku i dwie wstęgi pyłu (jasna i fioletowa) skręcone wirem wokół dłoni, kilka
    ziarenek pyłu przy brzegach. Poświata z ikony to efekt w grze."""
    S = "Rekawica"
    cz = SZ.rekawica(S, "d", "dj", "dd", mankiet="p", mankiet_cien="pd", pasy=False)
    for faza, ton, tj in ((0.0, "dj", "yj"), (math.pi, "pj", "p")):
        pts = []
        for i in range(37):
            t = i / 36.0
            k = 2.0 * math.pi * 1.7 * t + faza
            rr = 0.345 - 0.03 * t
            pts.append((RX + math.cos(k) * rr, 0.7 + 0.38 * t, math.sin(k) * rr))
        cz.append(loft(S, pts, 0.04, 0.03, ton, segm=6, szer=(0, 1, 0), konce=("kopula", "kopula"), bez_decymacji=True,
                       tony=[{"ny": [0.5, 1.0], "ton": tj}]))
    for p, r in (((RX + 0.28, 0.9, 0.2), 0.04), ((RX - 0.3, 0.75, 0.15), 0.035), ((RX + 0.1, 1.15, 0.3), 0.04),
                 ((RX - 0.22, 1.1, -0.2), 0.03)):
        cz.append(kula(S, p, r, "dj", segm=6, n=4))
    return MG_.rzecz("rekawice", "Rękawice-Wiry z Pyłu", "Dust Vortex Gloves", (974, 1113, 1348, 1477),
                     {S: _s("LeftHand", 2200, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def piaskowir_pas():
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="md")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    p = P.punkt(0.48, wys=0.04)                                                   # węzeł szarfy i dwa końce
    cz.append(kula(S, (p[0], 0.77, p[2] + 0.04), 0.12, "r", skala=(1.0, 0.9, 0.75), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "rj"}]))
    for dx, dl in ((-0.06, 0.38), (0.1, 0.3)):
        cz.append(loft(S, [(p[0] + dx * 0.4, 0.72, p[2] + 0.05), (p[0] + dx, 0.6, p[2] + 0.07),
                           (p[0] + dx * 1.3, 0.77 - dl - 0.1, p[2] + 0.06)], [0.06, 0.075, 0.085], 0.02, "r",
                      n=3.0, segm=10, szer=(1, 0, 0), kopula=0.3, ile=6,
                      tony=[{"ny": [0.4, 1.0], "ton": "rj"}, {"t": [0.86, 1.0], "ton": "y"}]))
    q = P.punkt(-0.4, wys=0.04)                                                   # fiolka z różowym eliksirem
    x, zq = q[0], q[2] + 0.1
    cz.append(_sznurek(S, [(x, 0.74, q[2] + 0.02), (x, 0.66, zq)], "md", r=0.016))
    cz.append(loft(S, [(x, 0.64, zq), (x, 0.58, zq)], 0.045, 0.045, "b", segm=10, konce=("plaski", "kopula"),
                   tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    cz.append(loft(S, [(x, 0.59, zq), (x, 0.52, zq)], 0.05, 0.05, "z", segm=10, konce=("plaski", "plaski")))
    cz.append(kula(S, (x, 0.43, zq), 0.125, "z", segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(kula(SA, (x, 0.43, zq), 0.1, "n", segm=10, n=5))
    return MG_.rzecz("pas", "Szarfa Piaskowira", "Sandwhirl Sash", (1412, 1102, 1766, 1434),
                     {S: _s("LowerTorso", 2000), SA: _s("LowerTorso", 100, NEON_E)}, cz,
                     {"Efekt_Iskry": (x, 0.43, zq + 0.15)}, {SA: {"neon": NEON_E, "puls": 0.7}}, "puls",
                     okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def piaskowir_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "d", "dj", "dd", mankiet="p")
    for faza, ton, tj in ((0.0, "dj", "yj"), (math.pi, "pj", "p")):                # wir pyłu wokół kostki
        pts = []
        for i in range(31):
            t = i / 30.0
            k = 2.0 * math.pi * 1.6 * t + faza
            pts.append((BX + math.cos(k) * 0.318, 0.19 + 0.3 * t, math.sin(k) * 0.318))
        cz.append(loft(SG, pts, 0.036, 0.028, ton, segm=6, szer=(0, 1, 0), konce=("kopula", "kopula"),
                       bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": tj}]))
    cz.append(stozek(SG, (BX, 0.36, -0.28), (BX + 0.06, 0.12, -0.72), 0.12, "dj", srodek=(BX + 0.14, 0.28, -0.52),
                     tony=[{"t": [0.6, 1.0], "ton": "d"}]))                         # smuga tornada za piętą
    cz += SZ.stopa(SS, "d", "dj", "dd", rodzaj="but", nosek="dj")
    return MG_.rzecz("buty", "Buty Tornada", "Sandwhirl Boots", (1840, 1113, 2247, 1509),
                     {SG: _s("LeftLowerLeg", 1600, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                     {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def szaty_piaskowira():
    return MG_.zestaw("Mag, Pustynia", [piaskowir_helm(), piaskowir_klata(), piaskowir_rekawice(), piaskowir_pas(),
                                        piaskowir_buty()])


EPIKI = {"pustynia_epik_skarabeusz": pancerz_skarabeusza, "pustynia_epik_cierniogon": stroj_cierniogona,
         "pustynia_epik_piaskowir": szaty_piaskowira}


# =========================================================================== SETY RZADKIE PUSTYNI (Lv 35, D-299)
# Arkusze pustynia_wojownik.jpg / pustynia_zwiadowca.jpg / pustynia_mag.jpg (trzeci rząd, seed 4401-4403): Caravan Guard
# (Wojownik, z tarczą), Dune Runner (Zwiadowca), Star Astronomer (Mag). Rzadkie nie mają efektów ani świecących siatek
# (efekty zaczynają się od legend i epików); kolory z ikon, własne palety (stałe legend SE i epików SA bez zmian).
# Karol 18.12 (zadanie: rzadkie Pustyni).
ARKUSZ_RW = "../przedmioty_pustynia/pustynia_wojownik.jpg"
ARKUSZ_RZ = "../przedmioty_pustynia/pustynia_zwiadowca.jpg"
ARKUSZ_RM = "../przedmioty_pustynia/pustynia_mag.jpg"
SZCZYT_R = 3.72


class ZestawRzadki(ZestawEpik):
    """Zestaw rzadki: bez efektów i bez świecących siatek, rzadkość „rare”."""

    def rzecz(self, rzecz, nazwa, nazwa_en, pole, siatki, czesci, zaczepy, swiec, slowa, **kw):
        id_ = self.id + "_" + rzecz
        return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, self.paleta, SZ.ikona(self.arkusz, pole), siatki, czesci,
                            ujecia=[{"nazwa": "czesc", "kamera": KAMERA[rzecz]}], **kw)

    def zestaw(self, opis, przedmioty):
        d = Zestaw.zestaw(self, opis, przedmioty)
        d["nazwa"] = "%s — zbroja rzadka (%s)" % (self.nazwa, opis)
        d["rzadkosc"] = "rare"
        return d


def _cpr(x, y, wys=0.0):
    return SZ.czolo_pkt(x, y, wys, szczyt=SZCZYT_R)


def _kolnierz_tyl(S, ton, jasny, spod):
    """Kołnierz tylko na barkach i karku (przód schowany w głowie, jak w kapturze Cierniogona): twarz odsłonięta."""
    return loft(S, [(0, 1.86, -0.25), (0, 1.92, -0.25), (0, 1.99, -0.27)], [1.18, 1.22, 1.1], [0.79, 0.82, 0.72],
                ton, n=2.6, segm=28, kopula=0.35, ile=6,
                tony=[{"ny": [0.45, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": spod}])


def _ogon_szala(S, ton, jasny, x=0.55):
    """Koniec szala zwisający na plecach (płaska wstęga, nie dotyka pleców)."""
    return loft(S, [(x, 1.98, -0.8), (x + 0.12, 1.62, -0.92), (x + 0.2, 1.26, -0.9)], [0.2, 0.23, 0.18],
                [0.035, 0.035, 0.03], ton, n=2.2, segm=10, szer=(1, 0, 0), konce=("kopula", "szpic"), kopula=0.5,
                ile=7, tony=[{"ny": [0.4, 1.0], "ton": jasny}], bez_decymacji=True)


# ---------------------------------------------------------------------------- STRAŻNIK KARAWANY (Wojownik) — Caravan Guard
# Rząd 3: łososiowy turban z brązowymi uszami kota i złotą blaszką z owalnym klejnotem, łososiowy szal; beżowa
# kamizelka z czerwono-białym pasiastym kołnierzem, złotymi płytkami z nitami i dwoma chwostami; skórzane rękawice
# bez palców owinięte liną; skórzany pas z lnianą sakiewką i workiem; sandały z lnianych owijek i skórzanych rzemieni.
# Broń: szabla z turkusowym kamieniem w jelcu, tarcza: okrągła, złota, z sześciokątnym wzorem (bronie_gladkie_pustynia.py).
PRK = {"a": "EE9A80", "aj": "FBBDA3", "ad": "C26E56",                           # turban łososiowy
       "e": "8A5A3A", "u": "F0A6B4",                                            # uszy
       "g": "DFA838", "gj": "F6CE62", "gd": "A87A1E",                           # złoto
       "k": "C8A478", "kj": "E2C79B", "kd": "9C7C54",                           # kamizelka
       "r": "D8473F", "rj": "F07068", "w": "F6F0E6",                            # pasy i chwosty
       "b": "8E6038", "bj": "AE8052", "bd": "5E3E24",                           # skóra
       "l": "D6BC8E", "lj": "EAD6AE", "ld": "A98F64",                           # len i lina
       "s": "C2CCD6", "sj": "E8EEF4", "sd": "8794A0",                           # stal
       "z": "CDC2A0", "zj": "E4DBBE", "c": "3A2A1E"}
KR_ = ZestawRzadki("pustynia_rzadki_karawana", "Straż Karawany", "wojownik", ARKUSZ_RW, PRK, "FFFFFF", "FFFFFF", uszy="e")


# Karol 21.12 (zadanie: kaptury Pustyni v3) — w grze od wdrożenia; dawna kopuła na SZ.skorupa („wiaderko”) usunięta
def karawana_helm():
    """Zawój (zbroje_gladkie_kaptury.zawoj, v3 przyjęte przez Karola 21.12): chusta na tyle i bokach głowy zwężona
    do karku (KP.CHUSTA), okrągła kopuła (KP.KOPULA_ZAWOJU), cztery zwoje skośne na przemian (KP.ZWOJE_V3), fałdy
    chusty wachlarzem do karku, szal pod brodą z końcem na prawym boku; złoty medalion na styku zwojów, nad brwiami
    mała złota blaszka (bez nosala — twarz odsłonięta)."""
    from swiat.postacie import zbroje_gladkie_kaptury as KP
    S = "Helm"
    cz, K = KP.zawoj(S, "a", "aj", "ad", wnetrze="c", zwoje=KP.ZWOJE_V3, bruzdy=(),
                     faldy_kw=dict(KP.FALDY_V3, y_gora=2.98, glebia=1.1, boki=False), ile_zwoju=29, segm_zwoju=10,
                     ile_wstegi=11, segm=32, swiatlo=0.86)
    p = K.punkt(270, 3.31, 0.2)                                                 # medalion na skrzyżowaniu zwojów
    cz.append(kula(S, p, 0.2, "g", skala=(0.85, 1.2, 0.4), segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz.append(kula(S, (p[0], p[1], p[2] + 0.05), 0.115, "gj", skala=(0.85, 1.2, 0.4), segm=10, n=5))
    q = K.punkt(270, 3.07, 0.14)                                                # blaszka nad brwiami
    cz.append(kula(S, q, 0.13, "g", skala=(1.45, 0.62, 0.35), segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    # koniec szala: wychodzi spod chusty na prawym boku szyi, zwisa w tył i w dół za barkiem (wstęga płaska bokiem
    # do głowy — tak kontrola nie myli znaku głębokości przy detalach twarzy, pilot 18.12)
    cz.append(loft(S, [(-1.24, 1.98, 0.02), (-1.37, 1.86, -0.3), (-1.32, 1.6, -0.64), (-1.12, 1.28, -0.88)],
                   [0.2, 0.22, 0.24, 0.2], [0.04, 0.04, 0.036, 0.03], "a", n=2.2, segm=10, szer=(0, 0, 1),
                   konce=("kopula", "szpic"), kopula=0.5, ile=11, tony=[{"ny": [0.3, 1.0], "ton": "aj"},
                                                                       {"y": [1.2, 1.42], "ton": "ad"}]))
    return KR_.rzecz("helm", "Turban Strażnika Karawany", "Caravan Guard Turban", (80, 1040, 415, 1505),
                     {S: _s("Head", 5500)}, cz, {}, {}, None, uszy=KR_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def karawana_klata():
    S = "Klata"
    pasy = [{"y": [1.6, 1.85], "kat": [k, k + 11], "ton": "r"} for k in range(0, 360, 23)]
    K = SZ.Kirys(S, "k", "kj", rabek="g", kolnierz="w", n=3.6, tony=pasy)
    cz = [K.bryla()]
    # złote płyty: środkowa z nitami i dwie boczne
    cz.append(K.zyla(S, [(0.0, 1.76), (0.0, 1.4), (0.0, 1.02)], "g", s0=0.1, grub=0.03, wys=0.012))
    for y in (1.62, 1.46, 1.3, 1.14):
        cz.append(K.guz(S, 0.0, y, 0.04, "gj", plaski=0.6, segm=8, n=4, wys=0.03))
    for zn in (1, -1):
        cz.append(K.zyla(S, [(zn * 0.4, 1.68), (zn * 0.4, 1.3), (zn * 0.4, 1.05)], "g", s0=0.045, grub=0.025, wys=0.01))
        cz.append(K.guz(S, zn * 0.72, 1.1, 0.2, "g", plaski=0.3, skala=(0.7, 1.0), segm=10, n=5, wys=0.01,
                        tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))                        # płytki na biodrach
        cz.append(K.guz(S, zn * 0.72, 1.1, 0.045, "gj", plaski=0.6, segm=8, n=4, wys=0.05))
        # chwost: złote kółko, czerwony stożek z białą końcówką
        p0 = K.punkt(zn * 0.52, 1.62, 0.05)
        cz.append(kula(S, p0, 0.04, "g", segm=8, n=5))
        cz.append(stozek(S, (p0[0], p0[1] - 0.02, p0[2]), (p0[0], p0[1] - 0.3, p0[2] + 0.02), 0.06, "r",
                         tony=[{"t": [0.6, 1.0], "ton": "w"}]))
    # grzbiet: złota płyta między łopatkami
    cz.append(K.zyla(S, [(0.0, 1.7), (0.0, 1.4), (0.0, 1.05)], "g", s0=0.09, grub=0.026, tyl=True, wys=0.01))
    return KR_.rzecz("klata", "Kamizelka Strażnika Karawany", "Caravan Guard Vest", (500, 1060, 840, 1465),
                     {S: _s("UpperTorso", 4000)}, cz, {}, {}, None, zakrywa=["UpperTorso"])


def karawana_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="l", mankiet_cien="ld", pasy=False)
    for y, pr in ((0.72, 0.06), (0.82, -0.06), (0.92, 0.06), (1.03, -0.06)):          # owijka linowa na krzyż
        cz.append(_pierscien(S, (RX, y, 0.0), 0.31, 0.028, "l", przechyl=pr, tony=[{"ny": [0.5, 1.0], "ton": "lj"}]))
    for dx in (-0.17, 0.0, 0.17):
        cz.append(kula(S, (RX + dx, 0.775, 0.275), 0.07, "bj", skala=(1.0, 1.1, 0.8), segm=8, n=5))
    return KR_.rzecz("rekawice", "Rękawice Strażnika Karawany", "Caravan Guard Wraps", (900, 1120, 1280, 1415),
                     {S: _s("LeftHand", 1800, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def karawana_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "bj"}])]
    zf = P.przod(0.0)[2]
    cz.append(klejnot(S, (0.0, P.ys, zf + 0.04), 0.17, 0.15, "s", segm=4, skala=(1.0, 1.0, 0.32),
                      tony=[{"ny": [0.3, 1.0], "ton": "sj"}]))                          # stalowa sprzączka
    cz.append(kula(S, (0.0, P.ys, zf + 0.085), 0.045, "sd", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    p = P.punkt(-0.55, wys=0.04)                                                           # sakiewka z klapką
    cz.append(kula(S, (p[0], P.y0 - 0.1, p[2] + 0.06), 0.2, "l", skala=(1.0, 0.95, 0.62), segm=10, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "lj"}, {"y": [P.y0 - 0.05, P.y0 + 0.2], "ton": "ld"}]))
    cz.append(kula(S, (p[0], P.y0 - 0.05, p[2] + 0.18), 0.045, "g", segm=6, n=4))
    q = P.punkt(0.55, wys=0.04)                                                            # worek na sznurku
    cz.append(loft(S, [(q[0], P.y0 + 0.02, q[2]), (q[0], P.y0 - 0.1, q[2] + 0.03)], 0.025, 0.02, "bd", segm=6,
                   bez_decymacji=True))
    cz.append(kula(S, (q[0], P.y0 - 0.3, q[2] + 0.06), 0.17, "z", skala=(1.0, 1.2, 1.0), segm=10, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    return KR_.rzecz("pas", "Pas Strażnika Karawany", "Caravan Guard Belt", (1290, 1125, 1695, 1420),
                     {S: _s("LowerTorso", 2300)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def karawana_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "l", "lj", "ld", mankiet="lj")
    for y, pr in ((0.18, 0.07), (0.28, -0.07), (0.38, 0.07), (0.46, -0.07)):             # rzemienie na krzyż
        cz.append(_pierscien(SG, (BX, y, 0.0), 0.297, 0.03, "b", przechyl=pr, tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))
    cz += SZ.stopa(SS, "b", "bj", "bd", rodzaj="but", nosek="bj")
    return KR_.rzecz("buty", "Sandały Strażnika Karawany", "Caravan Guard Sandals", (1715, 1090, 2060, 1480),
                     {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def straz_karawany():
    return KR_.zestaw("Wojownik, Pustynia", [karawana_helm(), karawana_klata(), karawana_rekawice(), karawana_pas(),
                                             karawana_buty()])


# ---------------------------------------------------------------------------- BIEGACZ WYDM (Zwiadowca) — Dune Runner
# Rząd 3: kremowy kaptur z kocimi uszami i brązowymi goglami (pusty w środku — twarz kota odsłonięta), kremowy szal;
# kremowo-łososiowa kurtka z turkusowymi wstawkami i trójkątnym turkusowym kamieniem pod szyją; brązowe rękawice bez
# palców ze złotymi nitami; pas z kompasem i manierką; wysokie kremowe buty z turkusowym mankietem i łososiowymi plamami.
# Broń: brązowy łuk z turkusowymi owijkami (bronie_gladkie_pustynia.py).
PRD = {"a": "EBD2A8", "aj": "F8E6C6", "ad": "BFA074",                           # krem
       "b": "8A5A34", "bj": "A97A4C", "bd": "5E3A20",                           # skóra
       "g": "E0A72E", "gj": "F7CF5E", "gd": "A87818",                           # złoto
       "t": "3EC8BE", "tj": "86EBDD", "td": "26948C",                           # turkus
       "r": "F0907A", "rj": "FFB59F", "rd": "C06650",                           # łosoś
       "q": "C9E4E8", "qj": "F0FBFD", "o": "8E9078", "oj": "B0B296",            # szkło gogli, manierka
       "s": "C2CCD6", "sd": "8794A0", "d": "B58C52", "dj": "D1AA70",            # stal, piasek podeszwy
       "w": "F6F0E6", "c": "3A2A1E", "u": "F0A6B4"}
DR_ = ZestawRzadki("pustynia_rzadki_wydmy", "Biegacz Wydm", "zwiadowca", ARKUSZ_RZ, PRD, "FFFFFF", "FFFFFF", uszy="a")


# Karol 21.12 (zadanie: kaptury Pustyni v3) — dawny SZ.kaptur (walec z wieczkiem, „wiaderko”) zastąpiony kaptur_miekki v3
def wydmy_helm():
    """Kaptur Biegacza Wydm (v3): kremowy miękki kaptur jak Cierniogon v3 (kropla, fałdy wachlarzem do karku, brzeg
    BRZEG_V3), szal pod brodą (dwa wałki zwoju) z końcem zwisającym za prawym barkiem; gogle podsunięte na czoło:
    dwie oprawki ze szkłami na brzegu kaptura, mostek i pasek po kapturze — skośnie w dół do potylicy (nie pozioma
    obręcz, która z tyłu czytała się jak brzeg wiaderka)."""
    from swiat.postacie import zbroje_gladkie_kaptury as KP
    S = "Helm"
    cz, O = KP.kaptur_miekki(S, "a", "aj", "ad", wnetrze="c", brzeg=KP.BRZEG_V3, faldy_kw=KP.FALDY_V3, bruzdy=(),
                             ile_brzegu=21, ile_zwoju=9, brzeg_staly=True, segm=32, kopula=0.3, swiatlo=0.86)
    # paski gogli: od oprawek po skroniach kaptura do nitów przed uszami (runda 1: pasek dookoła głowy był z tyłu
    # poziomą obręczą jak brzeg wiaderka)
    for zn in (1, -1):
        pas = [O.punkt(270 + zn * k, 3.47 - 0.11 * (k - 20) / 30.0, 0.012) for k in (20, 27, 34, 42, 50)]
        cz.append(loft(S, pas, 0.06, 0.026, "b", n=2.4, segm=8, szer=(0, 1, 0), konce=("kopula", "kopula"),
                       kopula=0.5, ile=9, bez_decymacji=True, tony=[{"ny": [0.3, 1.0], "ton": "bj"}]))
        cz.append(kula(S, O.punkt(270 + zn * 50, 3.36, 0.03), 0.055, "g", skala=(1.0, 1.0, 0.6), segm=8, n=5,
                       rot=(0, -40 * zn, 0), tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    # gogle: oprawki i szkła na brzegu kaptura nad oczami (oczy kota do y 2,94 zostają odsłonięte)
    for zn in (1, -1):
        p = O.punkt(270 + 17 * zn, 3.47, 0.06)
        p = (p[0], p[1], p[2] + 0.05)
        cz.append(kula(S, p, 0.25, "b", skala=(1.0, 0.8, 0.42), rot=(-22, 0, 0), segm=14, n=6,
                       tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))
        cz.append(kula(S, (p[0], p[1] + 0.012, p[2] + 0.06), 0.175, "q", skala=(1.0, 0.8, 0.35), rot=(-22, 0, 0),
                       segm=14, n=6, tony=[{"ny": [0.4, 1.0], "ton": "qj"}]))
    m = O.punkt(270, 3.47, 0.06)
    cz.append(kula(S, (m[0], m[1], m[2] + 0.06), 0.075, "bd", skala=(1.2, 0.8, 0.5), rot=(-22, 0, 0), segm=8, n=4))
    # koniec szala: spod zwoju na prawym boku szyi, w tył i w dół za barkiem (jak w turbanie Strażnika Karawany)
    cz.append(loft(S, [(-1.2, 1.94, 0.06), (-1.34, 1.84, -0.28), (-1.3, 1.6, -0.62), (-1.1, 1.3, -0.86)],
                   [0.18, 0.2, 0.22, 0.18], [0.04, 0.04, 0.036, 0.03], "a", n=2.2, segm=10, szer=(0, 0, 1),
                   konce=("kopula", "szpic"), kopula=0.5, ile=11, tony=[{"ny": [0.3, 1.0], "ton": "aj"},
                                                                       {"y": [1.22, 1.42], "ton": "ad"}]))
    return DR_.rzecz("helm", "Kaptur Biegacza Wydm", "Dune Runner Hood", (85, 1160, 420, 1655),
                     {S: _s("Head", 5500)}, cz, {}, {}, None, uszy=DR_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def wydmy_klata():
    S, SN = "Klata", "Naramiennik"
    pasy = [{"y": [1.0, 1.84], "kat": [k, k + 11], "ton": "r"} for k in list(range(196, 345, 23)) + list(range(16, 165, 23))]
    K = SZ.Kirys(S, "a", "aj", rabek="r", kolnierz="g", n=3.6, tony=pasy + [{"y": [1.0, 1.22], "kat": [228, 312], "ton": "t"}])
    cz = [K.bryla()]
    for zn in (1, -1):                                                               # złote brzegi rozcięcia kurtki
        cz.append(K.zyla(S, [(zn * 0.2, 1.84), (zn * 0.2, 1.4), (zn * 0.2, 1.0)], "g", s0=0.035, grub=0.026, wys=0.012))
        cz.append(K.guz(S, zn * 0.52, 1.18, 0.15, "t", plaski=0.22, skala=(1.3, 0.55), segm=10, n=5, wys=0.01,
                        tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))                    # kieszenie
        cz.append(K.zyla(S, [(zn * 0.62, 1.78), (zn * 0.4, 1.7), (zn * 0.22, 1.62)], "t", s0=0.035, grub=0.026, wys=0.012))
    gem = klejnot(S, K.punkt(0.0, 1.66, 0.04), 0.13, 0.16, "t", segm=3, skala=(1.0, 1.0, 0.3), rot=(0, 0, 180))
    gem["tony"] = [{"ny": [0.4, 1.0], "ton": "tj"}]
    cz.append(gem)
    cz.append(K.zyla(S, [(0.0, 1.8), (0.0, 1.4), (0.0, 1.02)], "g", s0=0.02, grub=0.02, tyl=True, wys=0.01))
    cz += SZ.naramiennik(SN, "a", "aj", rant="g", spod="c", skala=1.04)
    cz.append(kula(SN, (1.1, 2.09, 0.0), 0.1, "t", skala=(1.2, 0.5, 1.0), segm=8, n=4,
                   tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))
    return DR_.rzecz("klata", "Kurtka Biegacza Wydm", "Dune Runner Jacket", (460, 1180, 915, 1635),
                     {S: _s("UpperTorso", 3800), SN: _s("LeftUpperArm", 1300, para="y180")}, cz, {}, {}, None,
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def wydmy_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet=None, pasy=False)
    cz.append(_pierscien(S, (RX, 1.0, 0.0), 0.305, 0.03, "bd", przechyl=0.0))
    for dx in (-0.17, 0.0, 0.17):                                                      # złote nity na kłykciach
        cz.append(kula(S, (RX + dx, 0.775, 0.28), 0.065, "g", skala=(1.0, 1.0, 0.8), segm=8, n=5,
                       tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    for dx, dy in ((-0.14, 0.12), (0.14, 0.12), (0.0, -0.08)):
        cz.append(kula(S, SZ.na_dloni(dx, dy, -0.01), 0.055, "g", skala=(1.0, 1.0, 0.6), segm=8, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    return DR_.rzecz("rekawice", "Rękawice Biegacza Wydm", "Dune Runner Gloves", (930, 1220, 1300, 1590),
                     {S: _s("LeftHand", 1800, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def wydmy_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "bj"}])]
    zf = P.przod(0.0)[2]
    cz.append(klejnot(S, (0.0, P.ys, zf + 0.04), 0.17, 0.13, "g", segm=4, skala=(1.0, 1.0, 0.3),
                      tony=[{"ny": [0.3, 1.0], "ton": "gj"}]))
    cz.append(kula(S, (0.0, P.ys, zf + 0.08), 0.05, "bd", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    p = P.punkt(-0.5, wys=0.04)                                                          # kompas na łańcuszku
    cz.append(loft(S, [(p[0], P.y0 + 0.02, p[2]), (p[0], P.y0 - 0.1, p[2] + 0.04)], 0.018, 0.015, "gd", segm=6,
                   bez_decymacji=True))
    cz.append(kula(S, (p[0], P.y0 - 0.28, p[2] + 0.06), 0.17, "g", skala=(1.0, 1.0, 0.32), segm=14, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz.append(kula(S, (p[0], P.y0 - 0.28, p[2] + 0.1), 0.125, "w", skala=(1.0, 1.0, 0.3), segm=12, n=5))
    cz.append(stozek(S, (p[0], P.y0 - 0.28, p[2] + 0.14), (p[0] + 0.06, P.y0 - 0.2, p[2] + 0.14), 0.03, "r"))
    q = P.punkt(0.5, wys=0.04)                                                           # manierka na pasku
    cz.append(loft(S, [(q[0], P.y0 + 0.02, q[2]), (q[0] + 0.02, P.y0 - 0.1, q[2] + 0.05)], 0.03, 0.02, "bd", segm=6,
                   bez_decymacji=True))
    cz.append(kula(S, (q[0] + 0.02, P.y0 - 0.3, q[2] + 0.07), 0.17, "o", skala=(0.85, 1.15, 0.85), segm=12, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "oj"}]))
    cz.append(loft(S, [(q[0] + 0.02, P.y0 - 0.46, q[2] + 0.07), (q[0] + 0.02, P.y0 - 0.54, q[2] + 0.07)], 0.05, 0.05,
                   "s", segm=8, konce=("plaski", "kopula")))
    return DR_.rzecz("pas", "Pas Biegacza Wydm", "Dune Runner Belt", (1335, 1310, 1710, 1590),
                     {S: _s("LowerTorso", 2300)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def wydmy_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "ad", mankiet="t")
    cz[0]["tony"].append({"y": [0.2, 0.34], "ton": "r"})
    cz.append(_pierscien(SG, (BX, 0.17, 0.0), 0.302, 0.035, "t", przechyl=0.0, tony=[{"ny": [0.5, 1.0], "ton": "tj"}]))
    cz.append(kula(SG, (BX, 0.17, 0.3), 0.045, "g", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    cz += SZ.stopa(SS, "a", "aj", "d", rodzaj="but", nosek="aj", podeszwa="d")
    return DR_.rzecz("buty", "Buty Biegacza Wydm", "Dune Runner Boots", (1740, 1225, 2120, 1630),
                     {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def stroj_biegacza():
    return DR_.zestaw("Zwiadowca, Pustynia", [wydmy_helm(), wydmy_klata(), wydmy_rekawice(), wydmy_pas(), wydmy_buty()])


# ---------------------------------------------------------------------------- ASTRONOM GWIAZD (Mag) — Star Astronomer
# Rząd 3: granatowo-turkusowy kapelusz z kocim uchem, złotą wstęgą i lunetą na rondzie (pusty w środku — twarz odsłonięta);
# turkusowa szata w złotych gwiazdach i konstelacjach, złote lamówki, granatowy środek; ciemne rękawice ze złotymi
# konstelacjami; pas z kompasem i gwiazdką; granatowe buty w gwiazdach ze złotym mankietem. Broń: kostur z klepsydrą.
PRA = {"n": "2F5E8C", "nj": "4A86AE", "nd": "20406A",                           # kapelusz
       "y": "E2AB3A", "yj": "F8D062", "yd": "A87A1C",                           # złoto
       "t": "3FB8A8", "tj": "7ADCC8", "td": "2A8478",                           # szata turkusowa
       "v": "2C3A78", "vj": "42549A", "vd": "1E2756",                           # granat
       "k": "3A3454", "kj": "56507A", "kd": "262238",                           # rękawice
       "m": "7A4A2A", "mj": "9A6438", "md": "553320",                           # pas
       "q": "9AD8F0", "qj": "D4F2FF", "w": "FFE680", "c": "20243A", "u": "F0A6B4", "s": "C2CCD6"}
AM_ = ZestawRzadki("pustynia_rzadki_astronom", "Astronom Gwiazd", "mag", ARKUSZ_RM, PRA, "FFFFFF", "FFFFFF", uszy="n")


def _gwiazdka(S, p, r, ton="w", rot=(0, 0, 0)):
    return klejnot(S, p, r, r * 1.25, ton, segm=4, skala=(1.0, 1.0, 0.25), rot=rot)


def astronom_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "n", "nj", "nd", rant="y", policzki=None, plyty=0)                # tył i boki: kaptur pod kapeluszem
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.76, -0.06, 0.68), (0.05, 4.24, -0.1, 0.46), (0.2, 4.62, -0.14, 0.28),
              (0.46, 4.93, -0.1, 0.13), (0.7, 5.06, -0.03, 0.03))
    kap = SZ.kapelusz(S, "n", "nj", "nd", wstega="y", rondo=1.66, czubek=czubek)
    kap[0]["tony"].append({"ny": [-0.2, 0.5], "ton": "y"})                               # złoty rant ronda
    cz += kap
    # luneta na rondzie: złota tuba, ciemniejszy pierścień, szkło na szerszym końcu
    a0, a1 = (-0.45, 3.5, 0.66), (0.78, 4.0, 0.52)
    sr = tuple((a0[i] + a1[i]) / 2.0 for i in range(3))
    cz.append(loft(S, [a0, sr, a1], [0.1, 0.13, 0.18], [0.1, 0.13, 0.18], "y", segm=12, konce=("kopula", "plaski"),
                   ile=9, bez_decymacji=True, tony=[{"t": [0.45, 0.55], "ton": "yd"}, {"ny": [0.45, 1.0], "ton": "yj"}]))
    cz.append(kula(S, (a1[0] + 0.03, a1[1] + 0.01, a1[2] - 0.01), 0.15, "q", skala=(0.5, 1.0, 1.0), rot=(0, 0, -22),
                   segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "qj"}]))
    cz.append(kula(S, (-0.05, 3.42, 0.5), 0.1, "yd", skala=(1.0, 1.0, 1.0), segm=8, n=4))   # trzymak lunety
    return AM_.rzecz("helm", "Kapelusz Astronoma Gwiazd", "Star Astronomer Hat", (10, 1150, 480, 1650),
                     {S: _s("Head", 5200)}, cz, {}, {}, None, uszy=AM_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def astronom_klata():
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    K = SZ.Kirys(S, "t", "tj", rabek="y", kolnierz="td", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                                   # złote lamówki rozcięcia
        cz.append(K.zyla(S, [(0.26 * zn, 1.84), (0.2 * zn, 1.5), (0.16 * zn, 1.0)], "y", s0=0.05, grub=0.03))
        cz.append(K.zyla(S, [(0.6 * zn, 1.76), (0.42 * zn, 1.7), (0.28 * zn, 1.66)], "y", s0=0.04, grub=0.026, wys=0.012))
    cz.append(K.zyla(S, [(0.0, 1.5), (0.0, 1.25), (0.0, 1.0)], "v", s0=0.14, grub=0.024, wys=0.006))   # granatowy środek
    cz.append(_gwiazdka(S, K.punkt(0.0, 1.72, 0.05), 0.1, "y"))
    for (x, y, r) in ((0.45, 1.5, 0.06), (-0.5, 1.25, 0.05), (0.55, 1.15, 0.045), (-0.38, 1.62, 0.05), (0.7, 1.7, 0.04)):
        cz.append(_gwiazdka(S, K.punkt(x, y, 0.02), r, "w"))
    cz.append(K.zyla(S, [(-0.5, 1.25), (-0.38, 1.4), (-0.38, 1.62)], "yj", s0=0.012, grub=0.012, wys=0.014))
    cz.append(K.zyla(S, [(0.45, 1.5), (0.55, 1.3), (0.55, 1.15)], "yj", s0=0.012, grub=0.012, wys=0.014))
    for (x, y, r) in ((-0.4, 1.5, 0.06), (0.3, 1.25, 0.05), (0.5, 1.6, 0.045)):
        cz.append(_gwiazdka(S, K.punkt(x, y, 0.02, tyl=True), r, "w"))
    cz.append(SZ.zwoj_kaptura(S, "td", "tj"))
    cz += SZ.dol_szaty(SD, "t", "tj", rant="y", spod="c", pas_przod="v")
    cz += SZ.rekaw(SR, "t", "tj", rant="y", spod="c", dol=0.46)
    cz += SZ.rekaw_gora(SRG, "t", "tj", "c")
    return AM_.rzecz("klata", "Szata Astronoma Gwiazd", "Star Astronomer Robe", (485, 1175, 895, 1645),
                     {S: _s("UpperTorso", 3400), SD: _s("LowerTorso", 1000), SR: _s("LeftLowerArm", 800, para="x"),
                      SRG: _s("LeftUpperArm", 600, para="x")}, cz, {}, {}, None,
                     zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def astronom_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet=None, pasy=False, rozchyl=0.33)
    cz.append(_pierscien(S, (RX, 0.99, 0.0), 0.305, 0.026, "y", przechyl=0.0))
    pkt = lambda x, y: SZ.na_dloni(x, y, 0.004)                                           # noqa: E731
    cz += SZ.kreski(S, pkt, [[(-0.16, -0.12), (-0.04, 0.06), (0.1, -0.02), (0.15, 0.16)], [(0.1, -0.02), (0.06, -0.15)]],
                    "y", szer=0.014, grub=0.01)
    for x, y in ((-0.16, -0.12), (-0.04, 0.06), (0.1, -0.02), (0.15, 0.16), (0.06, -0.15)):
        cz.append(kula(S, SZ.na_dloni(x, y, 0.01), 0.032, "w", skala=(1.0, 1.0, 0.7), segm=6, n=4))
    return AM_.rzecz("rekawice", "Rękawice Astronoma Gwiazd", "Star Astronomer Gloves", (930, 1220, 1300, 1585),
                     {S: _s("LeftHand", 1800, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def astronom_pas():
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="md")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    zf = P.przod(0.0)[2]
    cz.append(klejnot(S, (0.0, P.ys, zf + 0.04), 0.17, 0.13, "y", segm=4, skala=(1.0, 1.0, 0.3),
                      tony=[{"ny": [0.3, 1.0], "ton": "yj"}]))
    cz.append(kula(S, (0.0, P.ys, zf + 0.08), 0.05, "md", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    p = P.punkt(-0.5, wys=0.04)                                                          # kompas
    cz.append(loft(S, [(p[0], P.y0 + 0.02, p[2]), (p[0], P.y0 - 0.1, p[2] + 0.04)], 0.018, 0.015, "yd", segm=6,
                   bez_decymacji=True))
    cz.append(kula(S, (p[0], P.y0 - 0.28, p[2] + 0.06), 0.17, "y", skala=(1.0, 1.0, 0.32), segm=14, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "yj"}]))
    cz.append(kula(S, (p[0], P.y0 - 0.28, p[2] + 0.1), 0.125, "q", skala=(1.0, 1.0, 0.3), segm=12, n=5))
    q = P.punkt(0.5, wys=0.04)                                                           # gwiazdka na wisiorku
    cz.append(loft(S, [(q[0], P.y0 + 0.02, q[2]), (q[0], P.y0 - 0.1, q[2] + 0.04)], 0.018, 0.015, "yd", segm=6,
                   bez_decymacji=True))
    cz.append(_gwiazdka(S, (q[0], P.y0 - 0.26, q[2] + 0.06), 0.16, "y"))
    return AM_.rzecz("pas", "Pas Astronoma Gwiazd", "Star Astronomer Belt", (1330, 1305, 1690, 1625),
                     {S: _s("LowerTorso", 2200)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def astronom_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "v", "vj", "vd", mankiet="y")
    cz.append(_pierscien(SG, (BX, 0.43, 0.0), 0.305, 0.026, "yd", przechyl=0.0))
    for (y, r, dx) in ((0.34, 0.05, 0.0), (0.24, 0.035, 0.12), (0.4, 0.03, -0.14)):
        cz.append(_gwiazdka(SG, (BX + dx, y, 0.285), r, "w"))
    cz += SZ.stopa(SS, "v", "vj", "vd", rodzaj="szpic", nosek="vj", podeszwa="md")
    return AM_.rzecz("buty", "Buty Astronoma Gwiazd", "Star Astronomer Boots", (1730, 1230, 2120, 1625),
                     {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def szaty_astronoma():
    return AM_.zestaw("Mag, Pustynia", [astronom_helm(), astronom_klata(), astronom_rekawice(), astronom_pas(),
                                        astronom_buty()])


RZADKIE = {"pustynia_rzadki_karawana": straz_karawany, "pustynia_rzadki_wydmy": stroj_biegacza,
           "pustynia_rzadki_astronom": szaty_astronoma}


# =========================================================================== SETY ZWYKŁE PUSTYNI (Lv 31 i 33, D-299)
# Arkusze pustynia_wojownik.jpg / pustynia_zwiadowca.jpg / pustynia_mag.jpg, rzędy 1 i 2 (seed 4401-4403): Sandbox Knight
# i Cactus Brawler (Wojownik, z tarczami), Kite Flyer i Date Picker (Zwiadowca), Sunbather Mage i Snake Charmer (Mag).
# Zwykłe są prostsze niż rzadkie (mniej detalu, sylwetka i kolory z ikony), bez efektów i bez świecących siatek;
# własne stałe palet (legendy SE, epiki SA i rzadkie bez zmian). Karol 18.12 (zadanie: zwykłe Pustyni).
ARKUSZ_ZW = "../przedmioty_pustynia/pustynia_wojownik.jpg"
ARKUSZ_ZZ = "../przedmioty_pustynia/pustynia_zwiadowca.jpg"
ARKUSZ_ZM = "../przedmioty_pustynia/pustynia_mag.jpg"


class ZestawZwykly(ZestawRzadki):
    """Zestaw zwykły: bez efektów, rzadkość „common”."""

    def zestaw(self, opis, przedmioty):
        d = Zestaw.zestaw(self, opis, przedmioty)
        d["nazwa"] = "%s — zbroja zwykła (%s)" % (self.nazwa, opis)
        d["rzadkosc"] = "common"
        return d


def _kolec_z(S, p, d, dl=0.09, r=0.024, ton="w"):
    """Kolec kaktusa: mały stożek od p w kierunku d."""
    return stozek(S, p, (p[0] + d[0] * dl, p[1] + d[1] * dl, p[2] + d[2] * dl), r, ton, r1=0.005, segm=5,
                  bez_decymacji=True)


def _gwiazda_z(S, p, r, ton, jasny):
    """Rozgwiazda / gwiazdka z pięciu stożków (płasko na powierzchni) i środka."""
    cz = [kula(S, p, r * 0.5, jasny, skala=(1.0, 1.0, 0.45), segm=10, n=5)]
    for k in range(5):
        a = math.radians(90 + 72 * k)
        cz.append(stozek(S, p, (p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2]), r * 0.4, ton, r1=0.01, segm=6,
                         bez_decymacji=True))
    return cz


def _kwiat_z(S, p, r, ton, jasny, srodek, ile=5):
    """Kwiatek płasko na powierzchni: pierścień spłaszczonych płatków i środek."""
    cz = []
    for i in range(ile):
        a = 2.0 * math.pi * i / ile
        cz.append(kula(S, (p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2]), r * 0.62, ton,
                       skala=(1.0, 1.0, 0.5), segm=8, n=5, tony=[{"ny": [0.4, 1.0], "ton": jasny}]))
    cz.append(kula(S, (p[0], p[1], p[2] + 0.015), r * 0.5, srodek, skala=(1.0, 1.0, 0.6), segm=8, n=5))
    return cz


def _obwod_z(S, K, y, odsun, r, ton, jasny=None, faza=0.0, amp=0.0, ile=48):
    """Pas / lina dookoła tułowia (kształt superelipsy Kirysa) na wysokości y."""
    a, b = K.przekroj(y)
    pts = []
    for i in range(ile + 1):
        th = 2.0 * math.pi * i / ile
        c, s_ = math.cos(th), math.sin(th)
        x = (a + odsun) * math.copysign(abs(c) ** (2.0 / K.n), c)
        z = (b + odsun) * math.copysign(abs(s_) ** (2.0 / K.n), s_)
        pts.append((x, y + amp * math.sin(9.0 * th + faza), z))
    return loft(S, pts, r, r, ton, segm=6, konce=("kopula", "kopula"), kopula=0.5, bez_decymacji=True,
                tony=[{"ny": [0.5, 1.0], "ton": jasny}] if jasny else [])


def _rurka_z(S, pts, r, ton, jasny=None, konce=("kopula", "kopula"), segm=6):
    return loft(S, pts, r, r, ton, segm=segm, konce=konce, kopula=0.5, bez_decymacji=True,
                tony=[{"ny": [0.5, 1.0], "ton": jasny}] if jasny else [])


# ---------------------------------------------------------------------------- RYCERZ PIASKOWNICY (Wojownik, Lv 31) — Sandbox Knight
# Rząd 1 arkusza: czerwone wiaderko (łuk z przodu, kocie uszy, żółta łopatka w piasku na wierzchu, zielone ucho z tyłu);
# zielona kamizelka z brązowymi plecami, pomarańczowymi pasami i niebieskimi klamrami, z gwiazdą, muszlą i rybką z foremek;
# zielone rękawice ogrodowe; brązowy pas z grabkami i niebieską łopatką; czerwone gumiaki z piaskiem u góry.
# Broń: łopata, tarcza: sito (bronie_gladkie_pustynia.py).
PZ1 = {"a": "E24B3C", "aj": "F77C68", "ad": "A82E26", "u": "F0A6B4",                 # czerwone wiaderko
       "y": "F6C93A", "yj": "FFE27A", "yd": "C8921A",                                # żółta łopatka, grabki
       "g": "4DAE4A", "gj": "7CCB72", "gd": "2F7D34",                                # zieleń
       "b": "7A4B30", "bj": "9A6444", "bd": "553320",                                # brąz
       "o": "F0902E", "oj": "FFB45E", "od": "BF6414",                                # pomarańcz
       "q": "2F86D8", "qj": "6BB3F0", "qd": "1E5CA0",                                # błękit
       "s": "E0BC80", "sj": "F0D6A4", "sd": "B8925A",                                # piasek
       "m": "B8C0C8", "mj": "E4E9EE", "md": "7E8890", "w": "F6F0E6", "c": "3A2A1E"}
RP_ = ZestawZwykly("pustynia_zwykly_piaskownica", "Rycerz Piaskownicy", "wojownik", ARKUSZ_ZW, PZ1, "FFFFFF", "FFFFFF",
                   uszy="a")


def piaskownica_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "ad", rant="aj", policzki=None, plyty=0)
    cz += SZ.sklepienie(S, "a", "aj", rant="ad", n=4.0, wys=3.46, a=1.12, b=1.0, tony=[{"y": [3.38, 3.5], "ton": "aj"}])
    # piasek na wierzchu i żółta łopatka wbita w piasek (blaszka w piasku, drzewce w górę, rączka D)
    cz.append(kula(S, (0.0, 3.46, -0.02), 0.62, "s", skala=(1.0, 0.2, 0.85), segm=16, n=6,
                   tony=[{"ny": [0.5, 1.0], "ton": "sj"}]))
    cz.append(kula(S, (0.04, 3.84, -0.02), 0.26, "y", skala=(0.8, 1.35, 0.3), segm=14, n=7,
                   tony=[{"ny": [0.4, 1.0], "ton": "yj"}]))
    cz.append(_rurka_z(S, [(0.07, 4.1, -0.02), (0.14, 4.5, -0.02), (0.2, 4.8, -0.02)], 0.065, "y", "yj"))
    cz.append(_rurka_z(S, [(0.1, 4.9, -0.02), (0.2, 5.02, -0.02), (0.36, 5.02, -0.02), (0.46, 4.9, -0.02),
                           (0.36, 4.78, -0.02), (0.2, 4.78, -0.02), (0.1, 4.9, -0.02)], 0.05, "y", "yj"))
    # zielone ucho wiaderka z tyłu u dołu
    cz.append(_rurka_z(S, [(0.34 * math.cos(2 * math.pi * i / 16.0), 2.3 + 0.3 * math.sin(2 * math.pi * i / 16.0), -1.06)
                           for i in range(17)], 0.04, "g", "gj"))
    return RP_.rzecz("helm", "Wiaderko Rycerza Piaskownicy", "Sandbox Knight Bucket", (70, 15, 430, 470),
                     {S: _s("Head", 4600)}, cz, {}, {}, None, uszy=RP_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def piaskownica_klata():
    S = "Klata"
    K = SZ.Kirys(S, "g", "gj", rabek="b", kolnierz="b", n=3.6,
                 tony=[{"kat": [15, 165], "ton": "b"}, {"kat": [342, 360], "ton": "o"}, {"kat": [0, 18], "ton": "o"},
                       {"kat": [162, 198], "ton": "o"}])
    cz = [K.bryla()]
    for zn in (1, -1):                                          # niebieskie klamry pasów po bokach
        for yy in (1.1, 1.5):
            cz.append(K.guz(S, zn * 0.8, yy, 0.12, "q", plaski=0.35, skala=(0.7, 1.35), segm=8, n=4, wys=0.02,
                            tony=[{"ny": [0.4, 1.0], "ton": "qj"}]))
    cz += _gwiazda_z(S, K.punkt(-0.3, 1.5, 0.05), 0.2, "y", "yj")                         # gwiazda z foremki
    cz.append(K.guz(S, 0.34, 1.62, 0.2, "q", plaski=0.32, skala=(1.0, 0.9), segm=14, n=6, wys=0.03,
                    tony=[{"ny": [0.4, 1.0], "ton": "qj"}]))                              # muszla
    for dx in (-0.12, -0.04, 0.04, 0.12):
        cz.append(K.zyla(S, [(0.34 + dx * 0.4, 1.5), (0.34 + dx * 1.3, 1.74)], "qd", s0=0.012, grub=0.012, wys=0.05))
    cz.append(K.guz(S, 0.02, 1.24, 0.21, "o", plaski=0.34, skala=(1.4, 0.82), segm=14, n=6, wys=0.03,
                    tony=[{"ny": [0.4, 1.0], "ton": "oj"}]))                              # rybka
    cz.append(K.guz(S, 0.3, 1.24, 0.09, "o", plaski=0.3, skala=(0.7, 1.2), segm=8, n=4, wys=0.03))
    cz.append(K.guz(S, -0.12, 1.28, 0.026, "c", plaski=0.6, segm=6, n=4, wys=0.07))
    cz.append(K.zyla(S, [(0.1, 1.31), (0.0, 1.24), (0.1, 1.17)], "od", s0=0.01, grub=0.012, wys=0.05))
    return RP_.rzecz("klata", "Kamizelka Rycerza Piaskownicy", "Sandbox Knight Vest", (500, 95, 830, 465),
                     {S: _s("UpperTorso", 3200)}, cz, {}, {}, None, zakrywa=["UpperTorso"])


def piaskownica_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="gd", mankiet_cien="gd", pasy=False)
    cz.append(_pierscien(S, (RX, 1.0, 0.0), 0.3, 0.03, "gj", przechyl=0.0))
    for dx in (-0.17, 0.0, 0.17):
        cz.append(kula(S, (RX + dx, 0.775, 0.275), 0.075, "gj", skala=(1.0, 1.1, 0.8), segm=8, n=5))
    return RP_.rzecz("rekawice", "Rękawice Rycerza Piaskownicy", "Sandbox Knight Gloves", (915, 110, 1255, 440),
                     {S: _s("LeftHand", 1500, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def piaskownica_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "bj"}])]
    zf = P.przod(0.0)[2]
    cz.append(klejnot(S, (0.0, P.ys, zf + 0.04), 0.17, 0.13, "m", segm=4, skala=(1.0, 1.0, 0.3),
                      tony=[{"ny": [0.3, 1.0], "ton": "mj"}]))
    cz.append(kula(S, (0.0, P.ys, zf + 0.08), 0.045, "md", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    p = P.punkt(-0.52, wys=0.04)                                                     # grabki (żółte)
    cz.append(_rurka_z(S, [(p[0], P.y0 + 0.02, p[2]), (p[0], P.y0 - 0.22, p[2] + 0.02)], 0.03, "bj", konce=("plaski", "kopula")))
    cz.append(loft(S, [(p[0] - 0.14, P.y0 - 0.24, p[2] + 0.02), (p[0] + 0.14, P.y0 - 0.24, p[2] + 0.02)], 0.03, 0.03,
                   "y", segm=6, konce=("kopula", "kopula"), bez_decymacji=True))
    for dx in (-0.12, 0.0, 0.12):
        cz.append(stozek(S, (p[0] + dx, P.y0 - 0.25, p[2] + 0.02), (p[0] + dx, P.y0 - 0.43, p[2] + 0.02), 0.025, "y",
                         r1=0.012, segm=6, bez_decymacji=True))
    q = P.punkt(0.52, wys=0.04)                                                       # niebieska łopatka
    cz.append(_rurka_z(S, [(q[0], P.y0 + 0.02, q[2]), (q[0], P.y0 - 0.2, q[2] + 0.02)], 0.03, "bj", konce=("plaski", "kopula")))
    cz.append(kula(S, (q[0], P.y0 - 0.36, q[2] + 0.03), 0.15, "q", skala=(0.9, 1.25, 0.28), segm=12, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "qj"}]))
    return RP_.rzecz("pas", "Pas Rycerza Piaskownicy", "Sandbox Knight Belt", (1305, 150, 1660, 435),
                     {S: _s("LowerTorso", 1900)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def piaskownica_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "ad", mankiet="sd")
    cz.append(kula(SG, (BX, 0.5, 0.0), 0.24, "s", skala=(1.0, 0.36, 0.9), segm=14, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "sj"}]))                                # piasek u góry
    cz += SZ.stopa(SS, "a", "aj", "b", rodzaj="but", nosek=None, podeszwa="b")
    return RP_.rzecz("buty", "Gumiaki Rycerza Piaskownicy", "Sandbox Knight Boots", (1700, 100, 2055, 465),
                     {SG: _s("LeftLowerLeg", 1400, para="x"), SS: _s("LeftFoot", 800, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def rycerz_piaskownicy():
    return RP_.zestaw("Wojownik, Pustynia", [piaskownica_helm(), piaskownica_klata(), piaskownica_rekawice(),
                                             piaskownica_pas(), piaskownica_buty()])


# ---------------------------------------------------------------------------- KAKTUSOWY ZABIJAKA (Wojownik, Lv 33) — Cactus Brawler
# Rząd 2: terakotowa doniczka-hełm z kocimi uszami (OTWARTA z przodu — twarz kota odsłonięta, dziurki na oczy z ikony
# pominięte) z małym kaktusem i różowym kwiatem na wierzchu; pancerz z mięsistych miętowych liści opuncji związanych
# liną; rękawice-kule z kolcami jak bokserskie; ciemnozielona opaska z kwiatami i zwisającymi sukulentami; buty z kaktusowych kul.
# Broń: kaktusowa maczuga, tarcza: liść opuncji z różowym owocem (bronie_gladkie_pustynia.py).
PZ2 = {"p": "D9783C", "pj": "F29A5E", "pd": "A5521E", "u": "F0A6B4",                 # terakota
       "k": "7FD2B0", "kj": "A8EACE", "kd": "4FA283",                                 # miętowy kaktus
       "d": "2F6B56", "dj": "468C73", "dd": "1F4A3C",                                 # ciemna zieleń
       "c": "4D9A3E", "cj": "78C262", "cd": "326B2A",                                 # mały kaktus
       "f": "EC4FA8", "fj": "FF86C8", "y": "F2C23A", "yj": "FFE07A", "l": "C9A06A", "lj": "E3C28E", "ld": "9C7848",
       "w": "F6EFD0", "n": "E8863A", "g": "7CB852", "gj": "A8DA7C", "r": "F29BB5"}
KB_ = ZestawZwykly("pustynia_zwykly_kaktus", "Kaktusowy Zabijaka", "wojownik", ARKUSZ_ZW, PZ2, "FFFFFF", "FFFFFF",
                   uszy="p")

_KOLCE_KULI = ((0.0, 1.0, 0.1), (0.7, 0.7, 0.2), (-0.7, 0.7, 0.2), (0.0, 0.5, 0.85), (0.8, 0.0, 0.5), (-0.8, 0.0, 0.5),
               (0.4, 0.3, 0.86), (-0.4, 0.3, 0.86))


def _kolce_kuli(S, c, r, sk=(1.0, 1.0, 1.0), kier=_KOLCE_KULI, dl=0.09, ton="w"):
    cz = []
    for d in kier:
        m = math.sqrt(sum(v * v for v in d))
        n = [v / m for v in d]
        p = (c[0] + n[0] * r * sk[0] * 0.97, c[1] + n[1] * r * sk[1] * 0.97, c[2] + n[2] * r * sk[2] * 0.97)
        cz.append(_kolec_z(S, p, n, dl, 0.022, ton))
    return cz


def kaktus_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "p", "pj", "pd", rant="pj", policzki=None, plyty=0)
    cz += SZ.sklepienie(S, "p", "pj", rant="pd", n=3.2, wys=3.5)
    cz.append(SZ.opaska(S, "pj", y=3.12, pol=0.12, wys=0.05, grub=0.06, tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    cz.append(kula(S, (0.0, 3.4, -0.02), 0.34, "pd", skala=(1.0, 0.35, 0.9), segm=14, n=6))   # cień pod kaktusem
    cz.append(kula(S, (0.0, 3.85, -0.02), 0.3, "c", skala=(1.0, 1.05, 1.0), segm=14, n=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "cj"}]))
    cz += _kolce_kuli(S, (0.0, 3.85, -0.02), 0.3, (1.0, 1.05, 1.0), dl=0.07)
    for i in range(5):                                                                   # różowy kwiat na wierzchu
        a = 2.0 * math.pi * i / 5
        cz.append(kula(S, (math.cos(a) * 0.1, 4.2, -0.02 + math.sin(a) * 0.1), 0.08, "f", skala=(1.0, 0.7, 1.0),
                       segm=8, n=5, tony=[{"ny": [0.4, 1.0], "ton": "fj"}]))
    cz.append(kula(S, (0.0, 4.22, -0.02), 0.06, "y", segm=8, n=4))
    return KB_.rzecz("helm", "Doniczka Kaktusowego Zabijaki", "Cactus Brawler Pot", (95, 500, 420, 980),
                     {S: _s("Head", 4600)}, cz, {}, {}, None, uszy=KB_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def kaktus_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "d", "dj", rabek="d", kolnierz="d", n=3.6)
    cz = [K.bryla()]
    # mięsiste liście opuncji: trzy duże owale z przodu, cienkie kolce
    for (x, y, rx, ry, rot) in ((-0.36, 1.46, 0.3, 0.38, 12), (0.38, 1.5, 0.3, 0.38, -12), (0.0, 1.08, 0.28, 0.34, 0)):
        cz.append(K.guz(S, x, y, 1.0, "k", plaski=0.2, skala=(rx, ry), segm=16, n=8, wys=0.03, rot=(0, 0, rot),
                        tony=[{"ny": [0.4, 1.0], "ton": "kj"}]))
        for dx, dy in ((-0.1, 0.12), (0.1, 0.12), (0.0, 0.0), (-0.08, -0.12), (0.1, -0.12)):
            p = K.punkt(x + dx * rx / 0.3, y + dy * ry / 0.38, 0.07)
            cz.append(_kolec_z(S, p, (0.0, 0.0, 1.0), 0.07, 0.02))
    cz.append(_obwod_z(S, K, 1.2, 0.03, 0.04, "l", "lj", faza=0.0, amp=0.03))
    cz.append(_obwod_z(S, K, 1.0, 0.03, 0.04, "l", "lj", faza=2.0, amp=0.03))
    # naramienniki: płaskie liście opuncji na barkach, lina przez ramię
    pl = SZ.naramiennik(SN, "k", "kj", rant="kd", spod="kd", skala=1.04)
    cz += pl
    for dx, dz in ((1.0, 0.1), (1.12, -0.05), (1.2, 0.08)):
        cz.append(_kolec_z(SN, (dx, 1.93, dz), (0.0, 1.0, 0.1), 0.07, 0.02))
    cz.append(_rurka_z(S, [K.punkt(0.55, 1.84, 0.04), K.punkt(0.62, 1.7, 0.05), K.punkt(0.5, 1.5, 0.05)], 0.035, "l", "lj"))
    cz.append(_rurka_z(S, [K.punkt(-0.55, 1.84, 0.04), K.punkt(-0.62, 1.7, 0.05), K.punkt(-0.5, 1.5, 0.05)], 0.035, "l", "lj"))
    return KB_.rzecz("klata", "Pancerz z Opuncji", "Prickly Pear Plate", (460, 575, 885, 970),
                     {S: _s("UpperTorso", 3400), SN: _s("LeftUpperArm", 1100, para="y180")}, cz, {}, {}, None,
                     zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def kaktus_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet="kd", mankiet_cien="kd", pasy=False)
    cz.append(kula(S, (RX, 0.82, 0.07), 0.33, "k", skala=(1.0, 0.96, 1.05), segm=16, n=8,
                   tony=[{"ny": [0.4, 1.0], "ton": "kj"}]))
    cz.append(kula(S, (RX - 0.3, 0.8, 0.2), 0.14, "k", skala=(0.9, 1.0, 1.0), segm=10, n=6))     # kciuk
    cz += _kolce_kuli(S, (RX, 0.82, 0.07), 0.33, (1.0, 0.96, 1.05), kier=((0.0, 1.0, 0.2), (0.7, 0.5, 0.5), (-0.5, 0.6, 0.6),
                                                                          (0.0, 0.2, 1.0), (0.6, 0.0, 0.8), (0.3, 0.7, 0.7)), dl=0.08)
    return KB_.rzecz("rekawice", "Rękawice Kaktusowego Zabijaki", "Cactus Brawler Gloves", (910, 590, 1280, 940),
                     {S: _s("LeftHand", 1700, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def kaktus_pas():
    S = "Pas"
    P = SZ.Pas(S, "d", brzeg="dd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "dj"}])]
    zf = P.przod(0.0)[2]
    for x, r, ton, tj in ((-0.42, 0.1, "f", "fj"), (0.0, 0.13, "y", "yj"), (0.44, 0.09, "f", "fj")):
        p = P.punkt(x, wys=0.045)
        cz += _kwiat_z(S, (p[0], P.ys, p[2]), r, ton, tj, "y" if ton == "f" else "n")
    for x, dl in ((-0.3, 0.42), (0.28, 0.36), (0.62, 0.3), (-0.62, 0.3)):                 # zwisające sukulenty
        p = P.punkt(x, wys=0.04)
        cz.append(SZ.lisc(S, (p[0], P.y0 + 0.02, p[2]), (p[0] + 0.03, P.y0 - dl, p[2] + 0.04), 0.14, "g",
                          tony=[{"ny": [0.4, 1.0], "ton": "gj"}, {"t": [0.6, 1.0], "ton": "r"}]))
    return KB_.rzecz("pas", "Opaska Kaktusowego Zabijaki", "Cactus Brawler Belt", (1305, 610, 1665, 915),
                     {S: _s("LowerTorso", 2000)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def kaktus_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "k", "kj", "kd", mankiet="d")
    for y in (0.42, 0.27):                                                        # kaktusowe kule po bokach goleni
        cz.append(kula(SG, (BX, y, 0.0), 0.325, "k", skala=(1.0, 0.62, 1.0), segm=18, n=8,
                       tony=[{"ny": [0.4, 1.0], "ton": "kj"}]))
        cz += _kolce_kuli(SG, (BX, y, 0.0), 0.325, (1.0, 0.62, 1.0), kier=((1.0, 0.3, 0.0), (-1.0, 0.3, 0.0), (0.0, 0.3, 1.0)),
                          dl=0.07)
    cz += SZ.stopa(SS, "k", "kj", "kd", rodzaj="but", nosek="kj", podeszwa="dd")
    cz.append(kula(SS, (BX, 0.15, 0.6), 0.2, "k", skala=(1.25, 0.8, 1.0), segm=12, n=6, tony=[{"ny": [0.4, 1.0], "ton": "kj"}]))
    return KB_.rzecz("buty", "Buty z Kaktusowych Kul", "Cactus Brawler Boots", (1700, 580, 2060, 975),
                     {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kaktusowy_zabijaka():
    return KB_.zestaw("Wojownik, Pustynia", [kaktus_helm(), kaktus_klata(), kaktus_rekawice(), kaktus_pas(), kaktus_buty()])



# ---------------------------------------------------------------------------- PLAŻOWICZ (Mag, Lv 31) — Sunbather Mage
# Rząd 1 arkusza: brzoskwiniowy kapelusz czarodzieja z turkusową wstęgą, kocimi uszami i maleńkim parasolem; szlafrok plażowy
# w paski (koral, krem, turkus) z puchatym piaskowym kołnierzem i turkusowym pasem; łapka z białym kremem do opalania;
# pas z okularami przeciwsłonecznymi, supłem i tubką kremu; zwinięte ręczniki na goleniach i japonki. Broń: parasol.
PZ5 = {"a": "F0A687", "aj": "F8C2A8", "ad": "C77A5E", "u": "F0A6B4",
       "t": "8ED3BE", "tj": "B4EBDA", "td": "5BA38E", "r": "EE8F7A", "rj": "FFB09E", "rd": "BF5E4C",
       "w": "FBF0DC", "wd": "E0CFB0", "c": "D6B27A", "cj": "E8CD9C", "cd": "A98648",
       "o": "EAB468", "oj": "F5D08C", "od": "B88338", "g": "EDA682", "gj": "F8C4A4", "gd": "C47E5C",
       "k": "2B3A4A", "kj": "46586C", "y": "F5D9A0", "yj": "FFEFC8", "yd": "C9A560",
       "f": "E0A050", "fj": "F0BC74", "fd": "B07A30", "q": "8FD0E8", "x": "C2CCD6", "xd": "8794A0", "z": "F8D54A"}
SB_ = ZestawZwykly("pustynia_zwykly_plazowicz", "Plażowicz", "mag", ARKUSZ_ZM, PZ5, "FFFFFF", "FFFFFF", uszy="a")
_PASKI5 = ("r", "w", "t", "w")


def _paski(tony_baza, ile=16, y=None, kolory=_PASKI5):
    """Pionowe paski szlafroka: co dwa segmenty inny ton."""
    w = []
    for i in range(ile):
        d = {"kat": [i * 360.0 / ile, (i + 1) * 360.0 / ile - 1.0], "ton": kolory[i % len(kolory)]}
        if y:
            d["y"] = list(y)
        w.append(d)
    return tony_baza + w


def plazowicz_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "ad", rant="ad", policzki=None, plyty=0)
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.76, -0.06, 0.68), (0.05, 4.24, -0.1, 0.46), (0.2, 4.62, -0.14, 0.28),
              (0.46, 4.93, -0.1, 0.13), (0.7, 5.06, -0.03, 0.03))
    cz += SZ.kapelusz(S, "a", "aj", "ad", wstega="t", rondo=1.66, czubek=czubek)
    cz[-3]["tony"] = cz[-3].get("tony", []) + [{"ny": [-0.2, 0.5], "ton": "rj"}]
    # maleńki parasol plażowy wbity w rondo po lewej stronie: patyk i płytki stożek w paski
    cz.append(_rurka_z(S, [(-1.08, 3.3, 0.0), (-1.2, 3.9, 0.0)], 0.035, "cd", konce=("kopula", "kopula")))
    cz.append(stozek(S, (-1.2, 3.86, 0.0), (-1.2, 4.12, 0.0), 0.34, "r", r1=0.02, segm=12,
                     tony=[{"kat": [k, k + 30], "ton": "t"} for k in range(0, 360, 60)], bez_decymacji=True))
    return SB_.rzecz("helm", "Kapelusz Plażowicza", "Sunbather Hat", (25, 65, 480, 505),
                     {S: _s("Head", 4600)}, cz, {}, {}, None, uszy=SB_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def plazowicz_klata():
    S, SD, SR, SRG = "Szlafrok", "Szlafrok_Dol", "Rekaw", "Rekaw_Gora"
    K = SZ.Kirys(S, "r", "rj", rabek="o", kolnierz="c", n=3.2, tony=_paski([]))
    cz = [K.bryla()]
    for zn in (1, -1):                                                       # puchaty kołnierz-ręcznik
        cz.append(K.zyla(S, [(zn * 0.42, 1.84), (zn * 0.3, 1.45), (zn * 0.18, 1.04)], "c", s0=0.13, grub=0.06, wys=0.01))
        cz.append(K.zyla(S, [(zn * 0.42, 1.84), (zn * 0.3, 1.45), (zn * 0.18, 1.04)], "cj", s0=0.05, grub=0.05, wys=0.04))
    cz.append(_obwod_z(S, K, 1.07, 0.035, 0.075, "t", "tj"))                 # turkusowy pas
    cz.append(kula(S, (0.0, 1.07, K.punkt(0.0, 1.07, 0.0)[2] + 0.08), 0.12, "t", skala=(1.3, 0.8, 0.7), segm=10, n=5))
    cz += SZ.dol_szaty(SD, "r", "rj", rant="o", spod="rd", pas_przod="w")
    cz[-1]["tony"] = _paski(cz[-1].get("tony", []), y=(0.45, 0.9))
    cz += SZ.rekaw(SR, "r", "rj", rant="o", spod="rd", dol=0.4)
    cz[-1]["tony"] = _paski(cz[-1].get("tony", []), y=(1.0, 1.46))
    cz += SZ.rekaw_gora(SRG, "r", "rj", "rd")
    cz[-1]["tony"] = _paski(cz[-1].get("tony", []))
    return SB_.rzecz("klata", "Szlafrok Plażowicza", "Sunbather Robe", (492, 88, 925, 515),
                     {S: _s("UpperTorso", 3200), SD: _s("LowerTorso", 1000), SR: _s("LeftLowerArm", 800, para="x"),
                      SRG: _s("LeftUpperArm", 600, para="x")}, cz, {}, {}, None,
                     zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def plazowicz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet=None, pasy=False)
    cz += SZ.pazury(S, "w", "w", ile=3, dl=0.6)
    for (dx, dy, r) in ((0.0, 0.1, 0.12), (-0.12, -0.04, 0.07), (0.1, -0.06, 0.08)):    # krem do opalania
        cz.append(kula(S, SZ.na_dloni(dx, dy, 0.0), r, "w", skala=(1.2, 0.9, 0.5), segm=8, n=5,
                       tony=[{"ny": [0.4, 1.0], "ton": "wd"}]))
    return SB_.rzecz("rekawice", "Rękawice Plażowicza", "Sunbather Gloves", (945, 130, 1280, 480),
                     {S: _s("LeftHand", 1600, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def plazowicz_pas():
    S = "Pas"
    P = SZ.Pas(S, "r", brzeg="rd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "rj"}])]
    zf = P.przod(0.0)[2]
    cz.append(kula(S, (0.0, P.ys, zf + 0.06), 0.14, "r", skala=(1.4, 1.0, 0.7), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "rj"}]))                       # supeł
    cz.append(SZ.lisc(S, (0.08, P.ys, zf + 0.06), (0.22, P.y0 - 0.3, zf + 0.1), 0.14, "r"))
    p = P.punkt(-0.5, wys=0.05)                                                   # okulary przeciwsłoneczne
    for dx in (-0.1, 0.1):
        cz.append(kula(S, (p[0] + dx, P.y0 - 0.1, p[2] + 0.04), 0.11, "k", skala=(1.0, 0.85, 0.4), segm=10, n=5,
                       tony=[{"ny": [0.4, 1.0], "ton": "kj"}]))
    cz.append(_rurka_z(S, [(p[0] - 0.02, P.y0 - 0.1, p[2] + 0.07), (p[0] + 0.02, P.y0 - 0.1, p[2] + 0.07)], 0.02, "r"))
    cz.append(_rurka_z(S, [(p[0] - 0.1, P.y0 + 0.0, p[2] + 0.02), (p[0] - 0.1, P.y0 - 0.1, p[2] + 0.04)], 0.018, "r"))
    q = P.punkt(0.5, wys=0.05)                                                    # tubka kremu
    cz.append(loft(S, [(q[0], P.y0 - 0.02, q[2] + 0.04), (q[0], P.y0 - 0.36, q[2] + 0.05)], [0.09, 0.08], 0.05, "y",
                   segm=10, szer=(1, 0, 0), konce=("kopula", "plaski"), bez_decymacji=True,
                   tony=[{"ny": [0.5, 1.0], "ton": "yj"}]))
    cz.append(kula(S, (q[0], P.y0 - 0.2, q[2] + 0.09), 0.055, "z", skala=(1.0, 1.0, 0.4), segm=8, n=4))
    cz.append(loft(S, [(q[0], P.y0 - 0.38, q[2] + 0.05), (q[0], P.y0 - 0.44, q[2] + 0.05)], 0.07, 0.04, "t", segm=8,
                   konce=("plaski", "plaski"), bez_decymacji=True))
    return SB_.rzecz("pas", "Pas Plażowicza", "Sunbather Belt", (1315, 185, 1700, 475),
                     {S: _s("LowerTorso", 2000)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def plazowicz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "t", "tj", "td", mankiet=None)
    cz[0]["tony"] = cz[0].get("tony", []) + [{"y": [0.34, 0.4], "ton": "r"}, {"y": [0.4, 0.45], "ton": "w"},
                                             {"y": [0.22, 0.28], "ton": "w"}, {"y": [0.16, 0.22], "ton": "r"}]
    cz.append(kula(SG, (BX, 0.5, 0.0), 0.3, "tj", skala=(1.0, 0.3, 1.0), segm=16, n=6,
                   tony=[{"ny": [0.5, 1.0], "ton": "tj"}]))
    cz.append(_pierscien(SG, (BX, 0.53, 0.0), 0.17, 0.035, "td", przechyl=0.04))
    cz += SZ.stopa(SS, "f", "fj", "r", rodzaj="but", nosek=None, podeszwa="r")
    return SB_.rzecz("buty", "Ręczniki i Japonki Plażowicza", "Sunbather Flip-flops", (1705, 100, 2080, 525),
                     {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def plazowicz():
    return SB_.zestaw("Mag, Pustynia", [plazowicz_helm(), plazowicz_klata(), plazowicz_rekawice(), plazowicz_pas(),
                                        plazowicz_buty()])


# ---------------------------------------------------------------------------- ZAKLINACZ WĘŻY (Mag, Lv 33) — Snake Charmer
# Rząd 2: brzoskwiniowy turban-kaptur z kocimi uszami (pusty w środku, twarz kota odsłonięta) i wężem na głowie;
# koralowa kamizelka obszyta paciorkami (turkus, pomarańcz) z czerwoną i turkusową kulą pod szyją; ciemna rękawica ze
# złotymi bransoletami; pas-szarfa z fletem, koszykiem i turkusowym ogonem; buty z zakręconym czubkiem i falami.
# Broń: kostur z turkusową kroplą i owiniętym wężem.
PZ6 = {"a": "EDA987", "aj": "F8C4A6", "ad": "C27B60", "u": "F0A6B4",
       "s": "E5A83A", "sj": "F5CB6E", "sd": "9A5A28", "r": "F08F78", "rj": "FFB09A", "rd": "C05F4C",
       "t": "5CCFB8", "tj": "96EBD8", "td": "2F9A86", "o": "F0A24E", "oj": "FFC27A", "e": "E8604C",
       "m": "C98038", "md": "8E5520", "c": "2A2230", "k": "3E3452", "kj": "5A4C78", "kd": "2A2238",
       "y": "E8B83C", "yj": "FFD968", "yd": "A8821C", "v": "7ECFB8", "vj": "A8E8D6", "vd": "4FA38C",
       "z": "F2DC92", "zj": "FFF0B8", "zd": "C2AA62", "p": "EFA0A8", "pj": "FFC0C6",
       "h": "B8824A", "hj": "D4A468", "hd": "7E5430", "w": "F6F0E6", "f": "D2A05A", "fj": "EDC480"}
ZW_ = ZestawZwykly("pustynia_zwykly_zaklinacz", "Zaklinacz Węży", "mag", ARKUSZ_ZM, PZ6, "FFFFFF", "FFFFFF", uszy="a")


# Karol 21.12 (zadanie: kaptury Pustyni v3) — dawny SZ.kaptur z naklejonymi wstęgami („wiaderko”) zastąpiony zawojem v3
def zaklinacz_helm():
    """Turban Zaklinacza Węży (v3): zawój jak turban Strażnika Karawany v3 (chusta zwężona do karku, okrągła kopuła,
    cztery zwoje skośne na przemian, szal pod brodą), bez medalionu — styki zwojów chowa supeł tkaniny nad czołem
    (na ikonie zakładka) i wąż; luźny koniec turbanu zwisa za lewym barkiem (na ikonie po prawej stronie obrazka).
    Wąż jak na ikonie: na wierzchu z przodu po lewej stronie kota (prawa strona obrazka), łeb uniesiony w bok —
    przed uchem (uszy z ≤ 0,18), nie przez nie."""
    from swiat.postacie import zbroje_gladkie_kaptury as KP
    S = "Helm"
    cz, K = KP.zawoj(S, "a", "aj", "ad", wnetrze="c", zwoje=KP.ZWOJE_V3, bruzdy=(),
                     faldy_kw=dict(KP.FALDY_V3, y_gora=2.98, glebia=1.1, boki=False), ile_zwoju=29, segm_zwoju=10,
                     ile_wstegi=11, segm=32, swiatlo=0.86, starty=(270, 270, 270, 330))
    # supeł tkaniny na skrzyżowaniu zwojów nad czołem i mała zakładka niżej (chowają styki zwojów)
    p = K.punkt(270, 3.31, 0.17)
    cz.append(kula(S, p, 0.17, "a", skala=(1.1, 1.35, 0.55), segm=12, n=6,
                   tony=[{"ny": [0.35, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.45], "ton": "ad"}]))
    q = K.punkt(270, 3.11, 0.15)
    cz.append(kula(S, q, 0.12, "a", skala=(1.35, 0.75, 0.55), segm=10, n=5,
                   tony=[{"ny": [0.35, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.45], "ton": "ad"}]))
    # wąż: od wierzchu (z przodu, między uszami) w prawo i w dół po przodzie kopuły, na górnym zwoju, łeb uniesiony
    cialo = [K.punkt(258, 3.81, 0.06), K.punkt(276, 3.79, 0.12), K.punkt(294, 3.73, 0.17), K.punkt(308, 3.66, 0.2),
             K.punkt(320, 3.6, 0.2)]
    e = cialo[-1]
    cialo += [(e[0] + 0.07, e[1] + 0.1, e[2] + 0.04), (e[0] + 0.13, e[1] + 0.2, e[2] + 0.05)]
    rr = [0.035, 0.065, 0.08, 0.085, 0.085, 0.075, 0.065]
    cz.append(loft(S, cialo, rr, rr, "s", n=2.0, segm=10, konce=("szpic", "kopula"), kopula=0.6, ile=17,
                   bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": "sj"}] +
                   [{"t": [0.12 + 0.15 * k, 0.19 + 0.15 * k], "ton": "sd"} for k in range(5)]))
    h = cialo[-1]
    gl = (h[0] + 0.05, h[1] + 0.06, h[2] + 0.03)                        # łeb: patrzy w bok i do przodu
    cz.append(kula(S, gl, 0.1, "s", skala=(1.0, 0.8, 1.3), rot=(0, 55, 0), segm=10, n=6,
                   tony=[{"ny": [0.5, 1.0], "ton": "sj"}]))
    d, bok = (math.sin(math.radians(55)), 0.0, math.cos(math.radians(55))), (math.cos(math.radians(55)), 0.0,
                                                                            -math.sin(math.radians(55)))
    for zn in (1, -1):                                                  # oczy
        cz.append(kula(S, (gl[0] + 0.07 * d[0] + 0.045 * zn * bok[0], gl[1] + 0.055, gl[2] + 0.07 * d[2]
                           + 0.045 * zn * bok[2]), 0.022, "c", segm=6, n=4))
    # luźny koniec turbanu: spod chusty na lewym boku szyi, w tył i w dół za barkiem (lustro końca szala Karawany)
    cz.append(loft(S, [(1.24, 1.98, 0.02), (1.37, 1.86, -0.3), (1.32, 1.6, -0.64), (1.12, 1.28, -0.88)],
                   [0.2, 0.22, 0.24, 0.2], [0.04, 0.04, 0.036, 0.03], "a", n=2.2, segm=10, szer=(0, 0, 1),
                   konce=("kopula", "szpic"), kopula=0.5, ile=11, tony=[{"ny": [0.3, 1.0], "ton": "aj"},
                                                                       {"y": [1.2, 1.42], "ton": "ad"}]))
    return ZW_.rzecz("helm", "Turban Zaklinacza Węży", "Snake Charmer Turban", (70, 640, 455, 1055),
                     {S: _s("Head", 5500)}, cz, {}, {}, None, uszy=ZW_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def zaklinacz_klata():
    S = "Kamizelka"
    K = SZ.Kirys(S, "r", "rj", rabek="m", kolnierz="m", n=3.4, tony=[{"kat": [258, 282], "ton": "c"}])
    cz = [K.bryla()]
    for zn in (1, -1):                                                         # obszycie i sznury paciorków
        cz.append(K.zyla(S, [(zn * 0.12, 1.84), (zn * 0.12, 1.4), (zn * 0.12, 1.0)], "m", s0=0.03, grub=0.03, wys=0.012))
        for i, (x, y) in enumerate(((0.42, 1.8), (0.55, 1.66), (0.6, 1.5), (0.58, 1.34), (0.55, 1.18), (0.5, 1.04))):
            cz.append(K.guz(S, zn * x, y, 0.065, "t" if i % 2 == 0 else "o", plaski=0.8, segm=8, n=5, wys=0.04,
                            tony=[{"ny": [0.4, 1.0], "ton": "tj" if i % 2 == 0 else "oj"}]))
        for i, (x, y) in enumerate(((0.3, 1.84), (0.28, 1.7), (0.26, 1.55), (0.25, 1.4), (0.24, 1.26), (0.24, 1.12))):
            cz.append(K.guz(S, zn * x, y, 0.055, "o" if i % 2 == 0 else "t", plaski=0.8, segm=8, n=5, wys=0.04))
    for i, (x, y) in enumerate(((-0.2, 1.62), (-0.1, 1.56), (0.0, 1.54), (0.1, 1.56), (0.2, 1.62))):   # naszyjnik
        cz.append(K.guz(S, x, y, 0.05, "t", plaski=0.8, segm=8, n=5, wys=0.04))
    cz.append(K.guz(S, 0.0, 1.46, 0.11, "e", plaski=0.8, segm=10, n=5, wys=0.05, tony=[{"ny": [0.4, 1.0], "ton": "rj"}]))
    cz.append(K.guz(S, 0.0, 1.28, 0.1, "t", plaski=0.8, segm=10, n=5, wys=0.05, tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))
    for zn in (1, -1):                                                         # paciorki na dolnym rąbku
        for x in (0.2, 0.45, 0.7):
            cz.append(K.guz(S, zn * x, 1.02, 0.055, "o", plaski=0.8, segm=8, n=5, wys=0.04))
    return ZW_.rzecz("klata", "Kamizelka Zaklinacza Węży", "Snake Charmer Vest", (535, 645, 880, 1050),
                     {S: _s("UpperTorso", 3400)}, cz, {}, {}, None, zakrywa=["UpperTorso"])


def zaklinacz_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet=None, pasy=False)
    for y, pr in ((1.02, 0.0), (1.1, 0.03), (1.18, -0.03)):                    # złote bransolety
        cz.append(_pierscien(S, (RX, y, 0.0), 0.31, 0.035, "y", przechyl=pr, tony=[{"ny": [0.5, 1.0], "ton": "yj"}]))
    return ZW_.rzecz("rekawice", "Rękawice Zaklinacza Węży", "Snake Charmer Gloves", (965, 665, 1275, 1035),
                     {S: _s("LeftHand", 1600, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def zaklinacz_pas():
    S = "Pas"
    P = SZ.Pas(S, "r", brzeg="rd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "rj"}])]
    zf = P.przod(0.0)[2]
    cz.append(kula(S, (0.0, P.ys, zf + 0.06), 0.13, "t", skala=(1.4, 1.0, 0.7), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "tj"}]))                          # supeł szarfy
    cz.append(SZ.lisc(S, (0.1, P.ys, zf + 0.06), (0.26, P.y0 - 0.42, zf + 0.1), 0.15, "t"))
    cz.append(SZ.lisc(S, (0.0, P.ys, zf + 0.06), (0.1, P.y0 - 0.34, zf + 0.12), 0.13, "r"))
    q = P.punkt(0.6, wys=0.05)                                                        # flet
    cz.append(_rurka_z(S, [(q[0], P.y0 + 0.14, q[2] + 0.04), (q[0] + 0.02, P.y0 - 0.55, q[2] + 0.05)], 0.035, "f",
                       "fj", konce=("kopula", "kopula")))
    for k in range(3):
        cz.append(kula(S, (q[0] + 0.005, P.y0 - 0.2 - 0.1 * k, q[2] + 0.085), 0.016, "hd", segm=6, n=4))
    p = P.punkt(-0.45, wys=0.05)                                                      # koszyk
    cz.append(kula(S, (p[0], P.y0 - 0.25, p[2] + 0.1), 0.19, "h", skala=(1.0, 0.9, 0.9), segm=12, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "hj"}, {"y": [P.y0 - 0.4, P.y0 - 0.32], "ton": "hd"}]))
    cz.append(_rurka_z(S, [(p[0] - 0.17, P.y0 - 0.17, p[2] + 0.1), (p[0], P.y0 + 0.08, p[2] + 0.08),
                           (p[0] + 0.17, P.y0 - 0.17, p[2] + 0.1)], 0.025, "hd"))
    return ZW_.rzecz("pas", "Szarfa Zaklinacza Węży", "Snake Charmer Sash", (1320, 675, 1690, 1030),
                     {S: _s("LowerTorso", 2000)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zaklinacz_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "v", "vj", "vd", mankiet="z")
    cz[0]["tony"] = cz[0].get("tony", []) + [{"y": [0.28, 0.36], "ton": "p"}, {"y": [0.16, 0.22], "ton": "z"}]
    cz += SZ.stopa(SS, "v", "vj", "vd", rodzaj="szpic", nosek="p", podeszwa="hd")
    return ZW_.rzecz("buty", "Buty Zaklinacza Węży", "Snake Charmer Boots", (1695, 655, 2070, 1055),
                     {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zaklinacz_wezy():
    return ZW_.zestaw("Mag, Pustynia", [zaklinacz_helm(), zaklinacz_klata(), zaklinacz_rekawice(), zaklinacz_pas(),
                                        zaklinacz_buty()])



# ---------------------------------------------------------------------------- PUSZCZACZ LATAWCÓW (Zwiadowca, Lv 31) — Kite Flyer
# Rząd 1 arkusza: patchworkowa czapka z daszkiem, kocimi uszami i klapami na uszy (kolorowe łaty; latawiec obok to
# ozdoba ikony — pominięty); patchworkowa kurtka w romby z suwakiem; rękawica bez palców ze sznurkami; skórzany pas
# z szpulką nici; wysokie sznurowane trampki z kokardami. Broń: łuk w kolorowych owijkach z płetwami latawca.
PZ3 = {"a": "F4846A", "aj": "FFA68E", "ad": "C45A44", "u": "F0A6B4",
       "t": "6CCBB0", "tj": "9BE3CE", "td": "3F9C84", "y": "F2C455", "yj": "FFDD85", "yd": "BE912E",
       "q": "7DB4E0", "qj": "A6D2F3", "qd": "4F82B0", "b": "9A6038", "bj": "B87D52", "bd": "6A4126",
       "w": "F6F0E6", "l": "D9BE94", "s": "C2CCD6", "sj": "E8EEF4", "sd": "8794A0", "c": "3A2A1E",
       "g": "E8967C", "gj": "F4B49C", "gd": "B96A52", "n": "EBC291", "nj": "F6DDB6", "nd": "B8925F", "r": "F26B5B"}
LF_ = ZestawZwykly("pustynia_zwykly_latawiec", "Puszczacz Latawców", "zwiadowca", ARKUSZ_ZZ, PZ3, "FFFFFF", "FFFFFF",
                   uszy="a")


# Karol 21.12 (zadanie: kaptury Pustyni v3) — dawny SZ.skorupa + SZ.sklepienie (walec z wieczkiem) zastąpiony czapką v3
def latawiec_helm():
    """Czapka Puszczacza Latawców (v3): czapka z łat (KP.czapka — kropla jak kaptur v3, z boku łuk do karku, niższa
    kopuła, z tyłu kończy się na karku), sześć klinów w kolorach ikony, żółty guzik, daszek, nauszniki z dziurką
    (miętowy po lewej stronie kota, ceglasty po prawej — jak na ikonie) i sznurki zawiązane na supeł pod brodą."""
    from swiat.postacie import zbroje_gladkie_kaptury as KP
    S = "Helm"
    # osiem klinów: z przodu ceglasty, po lewej stronie kota miętowy, po prawej żółty (jak na ikonie); z tyłu trzy łaty
    # zamiast jednej płaskiej (runda 2: jednolity klin na całe plecy czytał się jak ściana)
    panele = ((270, "a"), (315, "t"), (0, "q"), (45, "y"), (90, "a"), (135, "t"), (180, "q"), (225, "y"))
    cz, O = KP.czapka(S, "a", "aj", "ad", wnetrze="c", panele=panele, brzeg_ton="b", brzeg_jasny="bj", guzik="y",
                      szwy="w")
    # daszek nad oczami (oczy kota do y 2,94): spłaszczona kula, przód lekko w dół
    cz.append(kula(S, (0.0, 3.29, 1.04), 1.0, "g", skala=(0.92, 0.065, 0.5), rot=(9, 0, 0), segm=24, n=6,
                   tony=[{"ny": [0.5, 1.0], "ton": "gj"}, {"ny": [-1.0, -0.3], "ton": "gd"}]))
    for zn in (1, -1):                                                  # nauszniki z dziurką
        t, tj = ("t", "tj") if zn > 0 else ("ad", "a")
        cz.append(loft(S, [(zn * 1.1, 2.62, 0.12), (zn * 1.12, 2.3, 0.14), (zn * 1.09, 2.02, 0.16),
                           (zn * 1.04, 1.93, 0.17)], [0.07, 0.08, 0.075, 0.06], [0.3, 0.32, 0.28, 0.18], t, n=2.6,
                       segm=12, szer=(1, 0, 0), konce=("kopula", "kopula"), kopula=0.5, ile=9, bez_decymacji=True,
                       tony=[{"n": [zn, 0, 0, 0.6], "ton": tj}, {"ny": [-1.0, -0.5], "ton": "b"}]))
        cz.append(kula(S, (zn * 1.178, 2.31, 0.14), 0.13, "w", skala=(0.3, 1.1, 0.8), segm=10, n=5))
        cz.append(kula(S, (zn * 1.19, 2.31, 0.14), 0.095, "c", skala=(0.3, 1.1, 0.8), segm=10, n=5))
        # sznurek od nausznika pod brodę
        cz.append(_rurka_z(S, [(zn * 1.03, 1.95, 0.2), (zn * 0.93, 1.83, 0.45), (zn * 0.6, 1.77, 0.72),
                               (zn * 0.14, 1.765, 0.85)], 0.022, "l"))
        cz.append(_rurka_z(S, [(zn * 0.03, 1.75, 0.87), (zn * 0.06, 1.68, 0.9), (zn * 0.08, 1.62, 0.9)], 0.02, "l"))
    cz.append(kula(S, (0.0, 1.765, 0.86), 0.055, "l", skala=(1.3, 1.0, 1.0), segm=8, n=5))     # supeł pod brodą
    return LF_.rzecz("helm", "Czapka Puszczacza Latawców", "Kite Flyer Cap", (15, 110, 378, 520),
                     {S: _s("Head", 5500)}, cz, {}, {}, None, uszy=LF_.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def latawiec_klata():
    S, SR, SRG = "Kurtka", "Rekaw", "Rekaw_Gora"
    kol = ("a", "t", "y")
    lata = []
    for i, (y0, y1) in enumerate(((1.0, 1.24), (1.24, 1.48), (1.48, 1.72), (1.72, 1.84))):
        for j in range(16):
            ton = kol[(i + j * (1 + (i % 2))) % 3] if (i + j) % 2 == 0 else kol[(i * 2 + j) % 3]
            k0 = j * 22.5 + (11.25 if i % 2 else 0.0)
            lata.append({"y": [y0, y1], "kat": [k0, k0 + 21.5], "ton": ton})
    K = SZ.Kirys(S, "a", "aj", rabek="y", kolnierz="y", n=3.6, tony=lata)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.4), (0.0, 1.0)], "sd", s0=0.025, grub=0.026, wys=0.014))     # suwak
    cz.append(K.guz(S, 0.0, 1.8, 0.05, "s", plaski=0.5, segm=8, n=4, wys=0.03))
    cz += SZ.rekaw(SR, "a", "aj", rant="y", spod="ad", dol=0.34)
    cz[-1]["tony"] = cz[-1].get("tony", []) + [{"y": [1.2, 1.36], "ton": "t"}, {"y": [1.36, 1.47], "ton": "y"}]
    cz += SZ.rekaw_gora(SRG, "t", "tj", "ad")
    cz[-1]["tony"] = cz[-1].get("tony", []) + [{"y": [1.5, 1.7], "ton": "y"}]
    return LF_.rzecz("klata", "Kurtka Puszczacza Latawców", "Kite Flyer Jacket", (478, 85, 928, 510),
                     {S: _s("UpperTorso", 3200), SR: _s("LeftLowerArm", 800, para="x"),
                      SRG: _s("LeftUpperArm", 600, para="x")}, cz, {}, {}, None,
                     zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def latawiec_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="l", mankiet_cien="l", pasy=False)
    cz += SZ.pazury(S, "w", "w", ile=3, dl=0.8)
    cz.append(_pierscien(S, (RX, 1.0, 0.0), 0.31, 0.03, "w"))
    cz.append(_rurka_z(S, [(RX + 0.3, 1.0, 0.1), (RX + 0.36, 0.82, 0.14), (RX + 0.3, 0.66, 0.2)], 0.018, "l"))
    cz.append(_rurka_z(S, [(RX + 0.3, 1.04, -0.05), (RX + 0.4, 0.9, -0.06), (RX + 0.36, 0.7, -0.04)], 0.018, "l"))
    return LF_.rzecz("rekawice", "Rękawice Puszczacza Latawców", "Kite Flyer Gloves", (950, 125, 1270, 495),
                     {S: _s("LeftHand", 1700, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def latawiec_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "bj"}])]
    zf = P.przod(0.0)[2]
    cz.append(klejnot(S, (0.0, P.ys, zf + 0.04), 0.17, 0.13, "s", segm=4, skala=(1.0, 1.0, 0.3),
                      tony=[{"ny": [0.3, 1.0], "ton": "sj"}]))
    cz.append(kula(S, (0.0, P.ys, zf + 0.08), 0.045, "sd", skala=(1.0, 1.0, 0.6), segm=8, n=4))
    q = P.punkt(0.55, wys=0.05)                                      # szpulka nici: dwa krążki i nić (oś wzdłuż X)
    yc, zc = P.y0 - 0.1, q[2] + 0.17
    cz.append(loft(S, [(q[0] - 0.17, yc, zc), (q[0] + 0.17, yc, zc)], 0.15, 0.15, "w", segm=14,
                   konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": "sj"}]))
    for dx in (-0.2, 0.2):
        cz.append(loft(S, [(q[0] + dx - 0.025, yc, zc), (q[0] + dx + 0.025, yc, zc)], 0.2, 0.2, "b", segm=14,
                       konce=("plaski", "plaski"), bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))
    cz.append(_rurka_z(S, [(q[0] - 0.1, P.y0 + 0.02, q[2]), (q[0] - 0.1, yc + 0.15, zc - 0.05)], 0.02, "l"))
    return LF_.rzecz("pas", "Pas Puszczacza Latawców", "Kite Flyer Belt", (1315, 175, 1700, 465),
                     {S: _s("LowerTorso", 1900)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def latawiec_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "n", "nj", "nd", mankiet="nj")
    for y, pr in ((0.18, 0.07), (0.28, -0.07), (0.38, 0.07), (0.46, -0.07)):                # sznurowanie na krzyż
        cz.append(_pierscien(SG, (BX, y, 0.0), 0.297, 0.03, "t", przechyl=pr, tony=[{"ny": [0.5, 1.0], "ton": "tj"}]))
    for dx in (-0.1, 0.1):                                                                    # kokarda
        cz.append(kula(SG, (BX + dx, 0.5, 0.3), 0.07, "t", skala=(1.2, 0.8, 0.7), segm=8, n=5))
    cz.append(kula(SG, (BX, 0.5, 0.31), 0.045, "td", segm=6, n=4))
    cz += SZ.stopa(SS, "n", "nj", "w", rodzaj="but", nosek="w", podeszwa="w")
    return LF_.rzecz("buty", "Trampki Puszczacza Latawców", "Kite Flyer Sneakers", (1705, 115, 2060, 525),
                     {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def puszczacz_latawcow():
    return LF_.zestaw("Zwiadowca, Pustynia", [latawiec_helm(), latawiec_klata(), latawiec_rekawice(), latawiec_pas(),
                                              latawiec_buty()])


# ---------------------------------------------------------------------------- ZBIERACZ DAKTYLI (Zwiadowca, Lv 33) — Date Picker
# Rząd 2: słomkowy kapelusz z kocimi uszami i pękami daktyli po bokach; kamizelka z liści trawy (skos jak kimono)
# przewiązana liną, z trawiastą spódniczką i kępami trawy na barkach; futrzasta rękawica jak wiązka siana; pleciony
# pas z koszyczkiem daktyli; plecione buty ze słomy. Broń: łuk z gałęzi z liśćmi.
PZ4 = {"a": "E8C27C", "aj": "F5DBA0", "ad": "B8924E", "u": "F0A6B4",
       "b": "8A6038", "bj": "A97A4C", "bd": "5E3E24", "d": "7A2E22", "dj": "A04838", "dd": "4F1C14",
       "g": "6FCFA6", "gj": "A0EDCB", "gd": "3E9A78", "l": "C9A777", "lj": "E3C99B", "ld": "9C7B4C",
       "f": "B79A6E", "fj": "D4BC92", "fd": "8C7048", "m": "C99A64", "mj": "E2B884", "md": "96703F",
       "k": "B07C44", "kj": "D09C5C", "kd": "7E5628", "w": "D5AD72", "wj": "E9C990", "wd": "A98348",
       "s": "E0C080", "sd": "B09050", "x": "C2CCD6", "xd": "8794A0", "c": "3A2A1E"}
DP_ = ZestawZwykly("pustynia_zwykly_daktyle", "Zbieracz Daktyli", "zwiadowca", ARKUSZ_ZZ, PZ4, "FFFFFF", "FFFFFF",
                   uszy="a")


def daktyle_helm():
    S = "Helm"
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.45, -0.02, 0.92), (0.0, 3.7, -0.03, 0.78), (0.0, 3.88, -0.04, 0.46),
              (0.0, 3.96, -0.04, 0.05))
    cz = SZ.skorupa(S, "a", "aj", "ad", rant="ad", policzki=None, plyty=0)
    cz += SZ.kapelusz(S, "a", "aj", "ad", wstega="b", rondo=1.72, czubek=czubek, przechyl=0.0)
    for zn in (1, -1):                                                         # pęki daktyli na sznurkach
        cz.append(_rurka_z(S, [(zn * 1.2, 3.12, 0.1), (zn * 1.2, 2.75, 0.1)], 0.022, "l"))
        for (dx, dy, dz) in ((0.0, 2.6, 0.1), (-0.1, 2.45, 0.12), (0.1, 2.45, 0.0), (0.0, 2.3, 0.14), (-0.08, 2.18, 0.04),
                             (0.1, 2.22, 0.14)):
            cz.append(kula(S, (zn * 1.2 + dx, dy, dz), 0.1, "d", skala=(0.8, 1.3, 0.8), segm=8, n=5,
                           tony=[{"ny": [0.4, 1.0], "ton": "dj"}]))
    return DP_.rzecz("helm", "Słomkowy Kapelusz Zbieracza Daktyli", "Date Picker Straw Hat", (10, 640, 480, 1050),
                     {S: _s("Head", 4400)}, cz, {}, {}, None, uszy=DP_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def _liscie_pierscien(S, y0, y1, ile, a, b, w, ton, jasny, cz_=-0.028, rozchyl=1.08):
    cz = []
    for i in range(ile):
        k = 2.0 * math.pi * i / ile
        x, z = a * math.cos(k), cz_ + b * math.sin(k)
        cz.append(SZ.lisc(S, (x, y0, z), (x * rozchyl, y1, z * rozchyl), w, ton, szer=(-math.sin(k), 0.0, math.cos(k)),
                          tony=[{"ny": [0.4, 1.0], "ton": jasny}]))
    return cz


def daktyle_klata():
    S, SD, SN = "Kamizelka", "Spodnica", "Naramiennik"
    K = SZ.Kirys(S, "g", "gj", rabek="lj", kolnierz="gd", n=3.4)
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # skośne zakładki jak w kimonie
        cz.append(K.zyla(S, [(-zn * 0.55, 1.84), (0.0, 1.45), (zn * 0.5, 1.02)], "gj", s0=0.16, grub=0.035, wys=0.012))
        cz.append(K.zyla(S, [(-zn * 0.55, 1.84), (0.0, 1.45), (zn * 0.5, 1.02)], "gd", s0=0.015, grub=0.03, wys=0.03))
    cz.append(_obwod_z(S, K, 1.08, 0.03, 0.05, "l", "lj", faza=0.0, amp=0.03))
    cz.append(_obwod_z(S, K, 0.97, 0.03, 0.05, "l", "lj", faza=2.0, amp=0.03))
    for zn in (1, -1):                                                        # kępy trawy na barkach
        for dz in (-0.3, -0.1, 0.1, 0.3):
            cz.append(SZ.lisc(S, (zn * 0.62, 1.84, dz), (zn * 1.0, 2.06, dz * 1.4), 0.14, "g",
                              szer=(0, 0, 1), tony=[{"ny": [0.4, 1.0], "ton": "gj"}]))
    cz += SZ.dol_szaty(SD, "g", "gj", rant="gd", spod="gd", dol=0.46, rozchyl=0.04)
    cz += _liscie_pierscien(SD, 0.5, 0.16, 14, 0.9, 0.8, 0.17, "g", "gj")
    cz += SZ.naramiennik(SN, "g", "gj", rant="gd", spod="gd", skala=0.9)
    return DP_.rzecz("klata", "Kamizelka Zbieracza Daktyli", "Date Picker Vest", (500, 620, 905, 1090),
                     {S: _s("UpperTorso", 3200), SD: _s("LowerTorso", 1800), SN: _s("LeftUpperArm", 900, para="y180")},
                     cz, {}, {}, None, zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA,
                     przechodzi=SZATA_PRZECHODZI)


def daktyle_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "f", "fj", "fd", mankiet="fd", mankiet_cien="fd", pasy=False)
    cz += SZ.pazury(S, "fd", "fj", ile=3, dl=0.7)
    for k in range(7):                                                        # wiązka siana przy nadgarstku
        a = 2.0 * math.pi * k / 7.0
        cz.append(SZ.lisc(S, (RX + math.cos(a) * 0.12, 1.1, math.sin(a) * 0.12),
                          (RX + math.cos(a) * 0.3, 1.5, math.sin(a) * 0.3), 0.13, "f", szer=(math.sin(a), 0, -math.cos(a)),
                          tony=[{"ny": [0.4, 1.0], "ton": "fj"}]))
    cz.append(_pierscien(S, (RX, 1.07, 0.0), 0.28, 0.035, "l", tony=[{"ny": [0.5, 1.0], "ton": "lj"}]))
    return DP_.rzecz("rekawice", "Rękawice Zbieracza Daktyli", "Date Picker Gloves", (965, 655, 1280, 1040),
                     {S: _s("LeftHand", 1800, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def daktyle_pas():
    from swiat.postacie.zbroje_gladkie_las_epickie import _lina as _lina_e
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="md")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "mj"}])]
    cz.append(_lina_e(S, P, "m", "mj", 0.0, amp=0.04, r=0.04))
    zf = P.przod(0.0)[2]
    cz.append(klejnot(S, (0.15, P.ys, zf + 0.04), 0.15, 0.12, "x", segm=4, skala=(1.0, 1.0, 0.3),
                      tony=[{"ny": [0.3, 1.0], "ton": "x"}]))
    p = P.punkt(-0.45, wys=0.04)                                              # koszyczek z daktylami
    cz.append(kula(S, (p[0], P.y0 - 0.22, p[2] + 0.1), 0.2, "k", skala=(1.0, 0.9, 0.85), segm=12, n=6,
                   tony=[{"ny": [0.4, 1.0], "ton": "kj"}, {"y": [P.y0 - 0.34, P.y0 - 0.28], "ton": "kd"}]))
    for dx, dz in ((-0.08, 0.04), (0.06, 0.08), (0.0, -0.04), (0.1, 0.0)):
        cz.append(kula(S, (p[0] + dx, P.y0 - 0.06, p[2] + 0.1 + dz), 0.06, "d", skala=(0.8, 1.2, 0.8), segm=6, n=4))
    cz.append(_rurka_z(S, [(p[0] - 0.19, P.y0 - 0.1, p[2] + 0.1), (p[0], P.y0 + 0.14, p[2] + 0.08),
                           (p[0] + 0.19, P.y0 - 0.1, p[2] + 0.1)], 0.025, "kd"))
    return DP_.rzecz("pas", "Pas Zbieracza Daktyli", "Date Picker Belt", (1325, 690, 1690, 1025),
                     {S: _s("LowerTorso", 2000)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def daktyle_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "w", "wj", "wd", mankiet="s")
    cz[0]["tony"] = cz[0].get("tony", []) + [{"y": [0.16 + 0.07 * i, 0.2 + 0.07 * i], "kat": [k, k + 22.5], "ton": "wd"}
                                             for i in range(4) for k in range(0 if i % 2 else 11, 360, 45)]
    cz.append(_pierscien(SG, (BX, 0.5, 0.0), 0.292, 0.03, "wd"))
    cz += SZ.stopa(SS, "w", "wj", "s", rodzaj="but", nosek="s", podeszwa="sd")
    return DP_.rzecz("buty", "Plecione Buty Zbieracza Daktyli", "Date Picker Boots", (1700, 655, 2075, 1060),
                     {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz, {}, {}, None,
                     zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zbieracz_daktyli():
    return DP_.zestaw("Zwiadowca, Pustynia", [daktyle_helm(), daktyle_klata(), daktyle_rekawice(), daktyle_pas(),
                                              daktyle_buty()])


ZWYKLE = {"pustynia_zwykly_piaskownica": rycerz_piaskownicy, "pustynia_zwykly_kaktus": kaktusowy_zabijaka,
          "pustynia_zwykly_latawiec": puszczacz_latawcow, "pustynia_zwykly_daktyle": zbieracz_daktyli,
          "pustynia_zwykly_plazowicz": plazowicz, "pustynia_zwykly_zaklinacz": zaklinacz_wezy}
