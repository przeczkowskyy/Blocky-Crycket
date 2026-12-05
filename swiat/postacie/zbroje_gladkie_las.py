#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zestawy LASU Maga i Zwiadowcy (pula Lv 1–10: mag1–mag4, zwiad1–zwiad4) na szablonach części.
Status: propozycja (Paweł 5.12.2026: „5. dawaj gładkie modele robimy”).

Inaczej niż w Bagnie i Dżungli przedmioty już są w grze (zestawy_sklep.json, modele z klocków w Shared.StrojeKota):
gładki model dostaje TO SAMO id przedmiotu (np. mag_szpiczasty_lejek), więc w grze zastępuje klocki
(src/shared/StrojeKotaSiatki ma pierwszeństwo przed StrojeKota w KotRasySwiatClient), a katalogi, ceny, kuźnia i premie
setów zostają bez zmian. Id zestawów zaczynają się od „las_”, więc zbroje_gladkie_sklep.py / zbroje_gladkie_ikony.py
(serie „bagno_”, „dzungla_”) nie dopisują ich jako nowych przedmiotów.

Ikony: osobne pliki assets/processed/ZestawyIkony/Zestaw_<Klasa><n>_<Część>.png (UI gry) — moduł skleja je w jeden pasek
na zestaw (wynik/zbroje_gladkie/las_<zestaw>_ikony.png), który plansze traktują jak arkusz.
Język części i szablony jak w zbroje_gladkie_bagno.py / _dzungla.py.

    python -B swiat/postacie/zbroje_gladkie.py wszystko las_mag1
"""
import math
import os
import sys

sys.dont_write_bytecode = True
from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import zbroje_gladkie_bagno as B

loft, stozek, kula, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.obie
_s, fredzle, walec = B._s, B.fredzle, B.walec
HAT_KW, HELM_KW, STOPY_ZAKRYWA, SZATA_KW = B.HAT_KW, B.HELM_KW, B.STOPY_ZAKRYWA, B.SZATA_KW
szata_dodatki, szata_siatki, na_kapeluszu, kapelusz_plaski = B.szata_dodatki, B.szata_siatki, B.na_kapeluszu, B.kapelusz_plaski
RX, BX = SZ.RX, SZ.BX
REPO = ZG.REPO
IKONY = os.path.join(REPO, "assets", "processed", "ZestawyIkony")
RZECZ_PLIK = {"helm": "Helm", "klata": "Klata", "rekawice": "Rekawice", "pas": "Pas", "buty": "Buty"}
B.NAZWY_EN.update({"las_mag1": "Kitchen Wizard", "las_mag2": "Picnic Pilgrim", "las_mag3": "Curtain Sage",
                   "las_mag4": "Forest Alchemist", "las_zwiad1": "Potato Sack Scout", "las_zwiad2": "Mushroom Picker",
                   "las_zwiad3": "Woodcutter Archer", "las_zwiad4": "Moss Poacher"})


def pasek_ikon(plik_klasy, nr):
    """Pasek 5 ikon zestawu (helm, klata, rekawice, pas, buty — po 512 px) jako „arkusz” dla plansz."""
    from PIL import Image
    cel = os.path.join(ZG.WYNIK, "las_%s%d_ikony.png" % (plik_klasy.lower(), nr))
    if not os.path.isfile(cel):
        os.makedirs(ZG.WYNIK, exist_ok=True)
        im = Image.new("RGB", (5 * 512, 512), "white")
        for i, r in enumerate(SZ_RZECZY):
            ik = Image.open(os.path.join(IKONY, "Zestaw_%s%d_%s.png" % (plik_klasy, nr, RZECZ_PLIK[r]))).convert("RGBA")
            im.paste(ik, (i * 512, 0), ik)
        im.save(cel)
    return cel


SZ_RZECZY = ("helm", "klata", "rekawice", "pas", "buty")


class ZestawLas(B.Zestaw):
    """Zestaw Lasu: przedmioty o id z katalogu gry, ikony z paska `pasek_ikon`."""

    def __init__(self, id_, nazwa, klasa, plik_klasy, nr, paleta, ids, uszy="a"):
        super().__init__(id_, nazwa, klasa, pasek_ikon(plik_klasy, nr), paleta, uszy=uszy)
        self.ids = ids

    def rzecz(self, rzecz, nazwa, nazwa_en, siatki, czesci, **kw):
        i = SZ_RZECZY.index(rzecz)
        return SZ.przedmiot(self.ids[i], rzecz, nazwa, nazwa_en, self.paleta, SZ.ikona(self.arkusz, (i * 512, 0, i * 512 + 512, 512)),
                            siatki, czesci, ujecia=[{"nazwa": "czesc", "kamera": B.KAMERA[rzecz]}], **kw)


def opaska_dookola(S, ton, y=3.18, a=1.04, b=0.95, cz=-0.02, r=0.06, tony=None):
    """Opaska wokół głowy (zamknięty pierścień na wysokości y)."""
    pts = [(a * math.cos(2 * math.pi * i / 24), y, cz + b * math.sin(2 * math.pi * i / 24)) for i in range(25)]
    return loft(S, pts, r, r * 0.8, ton, segm=6, szer=(0, 1, 0), konce=("otwarty", "otwarty"), tony=tony or [],
                bez_decymacji=True)


def fredzle_dol(S, xs, y, z, ton, dl=0.12, r=0.03):
    return [stozek(S, (x, y, z), (x, y - dl, z + 0.01), r, ton, segm=4) for x in xs]


def chwost(S, p, dl, ton, ciemny):
    """Sznurek z chwostem zwisający z punktu p."""
    q = (p[0], p[1] - dl, p[2])
    return [loft(S, [p, q], 0.022, 0.022, ton, segm=5, kopula=0.5, bez_decymacji=True),
            stozek(S, (q[0], q[1] - 0.13, q[2]), q, 0.07, ciemny, segm=6),
            kula(S, q, 0.04, ton, segm=6, n=4)]


def fiolka(S, p, ton, jasny, korek, r=0.085):
    """Okrągła fiolka z szyjką i korkiem; p = środek bańki."""
    return [kula(S, p, r, ton, segm=10, n=6, tony=[{"ny": [0.3, 1.0], "ton": jasny}]),
            walec(S, (p[0], p[1] + r * 0.8, p[2]), r * 0.38, 0.07, "w"),
            walec(S, (p[0], p[1] + r * 0.8 + 0.07, p[2]), r * 0.42, 0.04, korek)]


def szyszka(S, p, ton, jasny, r=0.07, dl=1.5):
    return kula(S, p, r, ton, skala=(1.0, dl, 1.0), segm=8, n=6,
                tony=[{"y": [p[1] + r * dl * (k / 3.0 - 1.0), p[1] + r * dl * (k / 3.0 - 1.0) + 0.02], "ton": jasny}
                      for k in range(6)])


# =========================================================================== MAG 1 — Kuchenny Czarodziej
# Lejek zamiast kapelusza, szlafrok w gwiazdki, żółte rękawice do zmywania, sznur od szlafroka z chwostami, kapcie
# z pomponem.
P1 = {"a": "A9B1BA", "ad": "7C858F", "aj": "D2D8DE", "c": "2A2E34",                    # blacha lejka
      "n": "7E94B8", "nd": "5A6E92", "nj": "A4B6D4", "y": "F2C640", "yd": "C89A20", "yj": "FFE07A",
      "w": "F4F1E8", "k": "E8DCC0", "p": "8A6A4A", "u": "F0A6B4"}
M1 = ZestawLas("las_mag1", "Kuchenny Czarodziej", "mag", "Mag", 1, P1,
               ["mag_szpiczasty_lejek", "mag_szlafrok_w_gwiazdki", "mag_rekawice_do_zmywania", "mag_sznur_od_szlafroka",
                "mag_kapcie_z_pomponem"])


def mag1_helm():
    S = "Helm"
    czub = ((0.0, 3.2, 0.0, 0.95), (0.0, 3.6, -0.02, 0.62), (0.0, 4.05, -0.04, 0.3), (0.0, 4.4, -0.05, 0.12))
    cz = SZ.kapelusz(S, "a", "aj", "c", wstega=None, rondo=1.3, czubek=czub, przechyl=3.0)
    cz.append(walec(S, (0.0, 4.36, -0.05), 0.075, 0.2, "ad"))                                  # rurka lejka
    cz.append(loft(S, [(-0.62, 3.75, 0.0), (-0.92, 3.72, 0.0), (-1.02, 3.52, 0.0), (-0.86, 3.32, 0.0), (-0.72, 3.3, 0.0)],
                   0.045, 0.03, "ad", segm=6, szer=(0, 0, 1), kopula=0.5, ile=9, bez_decymacji=True))     # ucho lejka
    p = na_kapeluszu(czub, 3.62, 300, 0.01)
    cz.append(kula(S, p, 0.12, "y", skala=(1.0, 1.0, 0.3), rot=(0, -30, 0), segm=5, n=4))       # gwiazdka
    return M1.rzecz("helm", "Szpiczasty Lejek", "Pointy Funnel", {S: _s("Head", 3400)}, cz, uszy=M1.uszy, **HAT_KW)


def mag1_klata():
    S = "Szata"
    K = SZ.Kirys(S, "n", "nj", rabek="nd", kolnierz="nj", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # klapy szlafroka
        cz.append(K.zyla(S, [(0.42 * zn, 1.84), (0.22 * zn, 1.55), (0.05 * zn, 1.25)], "nj", s0=0.07, s1=0.03, grub=0.02))
    for tyl in (False, True):                                                 # pasek szlafroka
        cz.append(K.zyla(S, [(-0.8, 1.12), (-0.3, 1.12), (0.3, 1.12), (0.8, 1.12)], "nd", s0=0.05, grub=0.025, tyl=tyl))
        for x, y in ((-0.5, 1.6), (0.46, 1.42), (-0.3, 1.3), (0.55, 1.68), (0.2, 1.0), (-0.6, 1.02)):     # gwiazdki
            cz.append(K.guz(S, x, y, 0.1, "y", tyl=tyl, plaski=0.3, segm=5, n=4))
    cz.append(K.guz(S, 0.62, 1.25, 0.1, "p", plaski=0.25, segm=6, n=6))     # łata
    cz += szata_dodatki("n", "nj", rant="nd", spod="c", pas_przod="nj")
    return M1.rzecz("klata", "Szlafrok w Gwiazdki", "Starry Bathrobe", szata_siatki(), cz, **SZATA_KW)


def mag1_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "y", "yj", "yd", mankiet="y", mankiet_cien="yd", pasy=False)
    for i in range(8):                                                        # falbanka przy mankiecie
        k = math.radians(i * 45)
        cz.append(kula(S, (RX + 0.3 * math.cos(k), 0.55, 0.3 * math.sin(k)), 0.06, "w", skala=(1.0, 0.5, 1.0), segm=6, n=4))
    return M1.rzecz("rekawice", "Rękawice do Zmywania", "Dishwashing Gloves", {S: _s("LeftHand", 1200, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def mag1_pas():
    S = "Pas"
    P = SZ.Pas(S, "n", brzeg=None)
    cz = [P.bryla(tony=[{"kat": [k, k + 10], "ton": "k"} for k in range(0, 360, 20)])]              # skręt sznura
    q = P.punkt(0.3, wys=0.04)
    cz.append(kula(S, q, 0.09, "n", skala=(1.3, 1.0, 0.8), segm=8, n=6, tony=[{"ny": [0.4, 1.0], "ton": "k"}]))   # supeł
    cz += chwost(S, (q[0] - 0.08, q[1] - 0.05, q[2] + 0.03), 0.2, "n", "nd")
    cz += chwost(S, (q[0] + 0.1, q[1] - 0.05, q[2] + 0.03), 0.14, "k", "p")
    return M1.rzecz("pas", "Sznur od Szlafroka", "Bathrobe Cord", {S: _s("LowerTorso", 1500)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def mag1_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "n", "nj", "c", rodzaj="but", podeszwa="k")
    cz.append(kula(SS, (BX, 0.36, 0.42), 0.13, "y", segm=10, n=6, tony=[{"ny": [-1.0, -0.2], "ton": "yd"},
                                                                       {"ny": [0.6, 1.0], "ton": "yj"}]))   # pompon
    return M1.rzecz("buty", "Kapcie z Pomponem", "Pompom Slippers", {SS: _s("LeftFoot", 1100, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def mag1():
    return M1.zestaw("Mag, Las", [mag1_helm(), mag1_klata(), mag1_rekawice(), mag1_pas(), mag1_buty()])


# =========================================================================== MAG 2 — Piknikowy Pielgrzym
# Kapelusz z gazety z niebieskim sznurkiem, peleryna z obrusa w kratkę ze złotą wiązką i frędzlami, kremowe mitenki
# w gwiazdki, szarfa w gwiazdki z frędzlami, sandały z niebieskimi rzemykami.
P2 = {"a": "DCDCD6", "ad": "7E8084", "aj": "FFFFFF", "c": "2A2C30", "n": "3E6EC0", "nd": "2A4E90", "nj": "8AAEE6",
      "w": "F2ECDA", "wd": "CFC6AE", "g": "D9A93A", "s": "C9985A", "sd": "9A7038", "sj": "E2B878", "u": "F0A6B4"}
M2 = ZestawLas("las_mag2", "Piknikowy Pielgrzym", "mag", "Mag", 2, P2,
               ["mag_kapelusz_z_gazety", "mag_peleryna_z_obrusa", "mag_mitenki_w_gwiazdki", "mag_szarfa_w_gwiazdki",
                "mag_sandaly_pielgrzyma"])


def mag2_helm():
    S = "Helm"
    druk = [{"y": [y, y + 0.04], "ton": "ad"} for y in (3.45, 3.6, 3.75, 3.9)]
    cz = [loft(S, [(-1.22, 3.22, -0.02), (0.0, 3.22, -0.02), (1.22, 3.22, -0.02)], [0.14, 0.15, 0.14], [0.78, 0.8, 0.78],
               "a", n=4.0, segm=16, szer=(0, 1, 0), kopula=0.3, tony=[{"ny": [-1.0, -0.5], "ton": "ad"}] + druk[:1]),
          loft(S, [(-1.02, 3.42, -0.02), (0.0, 3.6, -0.02), (1.02, 3.42, -0.02)], [0.16, 0.66, 0.16], [0.42, 0.55, 0.42],
               "a", n=1.15, segm=12, szer=(0, 1, 0), kopula=0.2, ile=9, tony=druk + [{"ny": [0.6, 1.0], "ton": "aj"}]),
          loft(S, [(0, 3.06, -0.02), (0, 3.25, -0.02)], [1.04, 1.04], [0.94, 0.94], "a", n=4.5, segm=24,
               konce=("plaski", "plaski"), tony=[{"ny": [-1.0, -0.5], "ton": "ad"}])]
    pts = [(1.06 * math.cos(2 * math.pi * i / 24), 3.33, -0.02 + 0.84 * math.sin(2 * math.pi * i / 24)) for i in range(25)]
    cz.append(loft(S, pts, 0.03, 0.03, "n", segm=5, szer=(0, 1, 0), konce=("otwarty", "otwarty"), bez_decymacji=True))
    return M2.rzecz("helm", "Kapelusz z Gazety", "Newspaper Hat", {S: _s("Head", 3000)}, cz, uszy=M2.uszy, **HAT_KW)


def mag2_klata():
    S, SRG = "Klata", "Rekaw_Gora"
    krata = ([{"kat": [k, k + 11], "ton": "n"} for k in range(0, 360, 30)] +
             [{"y": [y, y + 0.08], "ton": "n"} for y in (1.0, 1.24, 1.48, 1.72)])
    K = SZ.Kirys(S, "w", "aj", rabek=None, kolnierz="n", n=3.0, tony=krata)
    cz = [K.bryla()]
    cz += fredzle(S, K, 0.94, "w", dl=0.14, r=0.05)
    cz.append(K.guz(S, 0.0, 1.8, 0.09, "g", plaski=0.6, segm=8, n=5))                       # złota wiązka
    cz += [K.zyla(S, [(0.0, 1.8), (0.12 * zn, 1.62), (0.2 * zn, 1.45)], "g", s0=0.025, grub=0.02) for zn in (1, -1)]
    cz += SZ.rekaw_gora(SRG, "w", "aj", "wd")
    # peleryna na plecach (5.12, „ulepsz modele peleryn”): fałdy w kratkę obrusa, kołyszą się w ruchu
    P = SZ.Plaszcz(ton="w", jasny=None, rant=None, naprzemian=("w", "nj"), fala=0.06,
                   tony=[{"y": [y, y + 0.13], "ton": "n"} for y in (0.5, 0.78, 1.06, 1.34, 1.62)])
    cz += P.czesci()
    cz.append(SZ.zwoj_kaptura(S, "w", "aj"))
    return M2.rzecz("klata", "Peleryna z Obrusa", "Tablecloth Cape",
                    {S: _s("UpperTorso", 3300), SRG: _s("LeftUpperArm", 600, para="x"), **P.siatki()}, cz, **SZATA_KW)


def mag2_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "aj", "wd", mankiet="wd", mankiet_cien="wd", pasy=False)
    cz[0].setdefault("tony", [])
    for dx, dy in ((-0.12, 0.06), (0.1, -0.06), (0.0, 0.14)):                # gwiazdki
        cz.append(kula(S, SZ.na_dloni(dx, dy, 0.0), 0.055, "n", skala=(1.0, 1.0, 0.35), segm=5, n=4))
    return M2.rzecz("rekawice", "Mitenki w Gwiazdki", "Starry Mittens", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def mag2_pas():
    S = "Pas"
    P = SZ.Pas(S, "w", brzeg="wd")
    cz = [P.bryla()]
    for x in (-0.55, -0.2, 0.15, 0.5):
        cz.append(kula(S, P.punkt(x, wys=0.01), 0.05, "n", skala=(1.0, 1.0, 0.35), segm=5, n=4))
    q = P.punkt(0.42, wys=0.05)                                               # zwisające końce szarfy z frędzlami
    for k, dx in enumerate((-0.07, 0.09)):
        dl = 0.3 - 0.08 * k
        cz.append(loft(S, [(q[0] + dx, q[1], q[2]), (q[0] + dx * 1.3, q[1] - dl, q[2] + 0.03)], 0.07, 0.025, "w", segm=6,
                       szer=(1, 0, 0), n=4.0, kopula=0.3, bez_decymacji=True))
        cz += fredzle_dol(S, [q[0] + dx * 1.3 - 0.04, q[0] + dx * 1.3 + 0.04], q[1] - dl - 0.02, q[2] + 0.03, "wd", dl=0.08, r=0.022)
    return M2.rzecz("pas", "Szarfa w Gwiazdki", "Starry Sash", {S: _s("LowerTorso", 1600)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def mag2_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "s", "sj", "c", rodzaj="but", podeszwa="sd")
    for z in (0.18, 0.42):                                                    # rzemyki
        cz.append(loft(SS, [(BX - 0.25, 0.2, z), (BX, 0.32, z + 0.02), (BX + 0.25, 0.2, z)], 0.03, 0.05, "n", segm=5,
                       szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    return M2.rzecz("buty", "Sandały Pielgrzyma", "Pilgrim Sandals", {SS: _s("LeftFoot", 1100, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def mag2():
    return M2.zestaw("Mag, Las", [mag2_helm(), mag2_klata(), mag2_rekawice(), mag2_pas(), mag2_buty()])


# =========================================================================== MAG 3 — Mędrzec z Zasłony
# Fioletowa szlafmyca w księżyce z pomponem, szata z zasłony ze złotą lamówką i chwostami, rękawiczki kuglarza
# w romby z dzwoneczkami, pas z fiolkami, pantofle z zawijasem.
P3 = {"a": "6A3A9A", "ad": "4A2470", "aj": "8E5CC0", "c": "24142E", "l": "C8B4E8", "lj": "E4D8F6",
      "g": "D9A93A", "gd": "A87A1E", "w": "F2ECDA", "m": "B8BEC6", "b": "7A4A28", "bd": "54301A",
      "p": "B04ADC", "pj": "D88AF4", "k": "B08A58", "u": "F0A6B4"}
M3 = ZestawLas("las_mag3", "Mędrzec z Zasłony", "mag", "Mag", 3, P3,
               ["mag_szlafmyca_medrca", "mag_szata_z_zaslony", "mag_rekawiczki_kuglarza", "mag_pas_z_fiolkami",
                "mag_pantofle_z_zawijasem"])
CZUB3 = ((0.0, 3.2, 0.0, 0.98), (0.0, 3.68, -0.1, 0.76), (0.18, 4.05, -0.36, 0.48), (0.55, 4.15, -0.72, 0.26),
         (0.9, 3.9, -0.95, 0.1))


def mag3_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "a", "aj", "c", wstega=None, rondo=1.1, czubek=CZUB3, przechyl=2.0)
    cz[0]["ton"] = "l"
    cz[0]["tony"] = [{"ny": [-1.0, -0.2], "ton": "c"}, {"ny": [0.5, 1.0], "ton": "lj"}]
    cz.append(kula(S, (0.95, 3.84, -0.98), 0.15, "l", segm=10, n=6, tony=[{"ny": [0.4, 1.0], "ton": "lj"}]))   # pompon
    for y, kat in ((3.5, 250), (3.8, 320), (3.6, 20), (3.4, 150), (3.9, 200)):                      # księżyce
        cz.append(kula(S, na_kapeluszu(CZUB3, y, kat, 0.0), 0.07, "lj", skala=(1.0, 1.4, 0.4), segm=6, n=4))
    return M3.rzecz("helm", "Szlafmyca Mędrca", "Sage Nightcap", {S: _s("Head", 3400)}, cz, uszy=M3.uszy, **HAT_KW)


def mag3_klata():
    S = "Szata"
    K = SZ.Kirys(S, "a", "aj", rabek="g", kolnierz="ad", n=3.2)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.4), (0.0, 1.0)], "g", s0=0.035, grub=0.018))
    cz.append(K.zyla(S, [(-0.3, 1.74), (0.0, 1.66), (0.3, 1.74)], "g", s0=0.03, grub=0.025))         # sznur wiązania
    for zn in (1, -1):
        p = K.punkt(0.18 * zn, 1.66, 0.05)
        cz += chwost(S, p, 0.16, "g", "gd")
    cz += szata_dodatki("a", "aj", rant="g", spod="c", pas_przod="g")
    return M3.rzecz("klata", "Szata z Zasłony", "Curtain Robe", szata_siatki(), cz, **SZATA_KW)


def mag3_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "lj", "l", mankiet="a", mankiet_cien="ad", pasy=False)
    cz[0].setdefault("tony", []).extend({"kat": [k, k + 22], "ton": "a"} for k in range(0, 360, 45))   # romby
    for k in range(4):                                                        # dzwoneczki
        a = math.radians(200 + k * 45)
        cz.append(kula(S, (RX + 0.33 * math.cos(a), 0.5, 0.33 * math.sin(a)), 0.05, "m", segm=6, n=4))
    return M3.rzecz("rekawice", "Rękawiczki Kuglarza", "Juggler Gloves", {S: _s("LeftHand", 1200, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def mag3_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    for x in (-0.5, -0.17, 0.17, 0.5):
        q = P.punkt(x, wys=0.1, y=0.56)
        cz += fiolka(S, q, "p", "pj", "k")
    return M3.rzecz("pas", "Pas z Fiolkami", "Potion Belt", {S: _s("LowerTorso", 1800)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def mag3_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "a", "aj", "c", rodzaj="szpic", podeszwa="ad")
    cz.append(kula(SS, (BX, 0.3, 0.12), 0.05, "g", segm=6, n=4))
    return M3.rzecz("buty", "Pantofle z Zawijasem", "Curly Slippers", {SS: _s("LeftFoot", 1200, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def mag3():
    return M3.zestaw("Mag, Las", [mag3_helm(), mag3_klata(), mag3_rekawice(), mag3_pas(), mag3_buty()])


# =========================================================================== MAG 4 — Leśny Alchemik
# Turban z ręcznika w pasy z bursztynem, skórzana kamizelka z fiolkami i nadpaleniami, rękawice z nitami, czarny pas
# z kolbą i świeczką, filcowe buty z wywinięciem i klamrą.
P4 = {"o": "E8964A", "od": "B86A28", "oj": "F6BE80", "w": "F2E6D0", "wd": "D0C0A0",
      "j": "E07A1A", "g": "D9A93A", "gd": "A87A1E", "b": "7A4A28", "bd": "54301A", "bj": "9A6638", "c": "24160C",
      "k": "2A2A2E", "kj": "4A4A50", "p": "9A4AD0", "pj": "C88AF0", "f": "C8C2B4", "fd": "9A9488", "fj": "E2DDD0",
      "r": "D84A3A", "n": "4A9AD8", "u": "F0A6B4"}
M4 = ZestawLas("las_mag4", "Leśny Alchemik", "mag", "Mag", 4, P4,
               ["mag_turban_z_recznika", "mag_kamizelka_alchemika", "mag_rekawice_alchemika", "mag_pas_alchemika",
                "mag_filcowe_buty"], uszy="o")


def mag4_helm():
    S = "Helm"
    cz = SZ.sklepienie(S, "w", "o", rant="o", a=1.24, b=1.12, wys=3.95)
    cz[0].setdefault("tony", []).extend({"kat": [k, k + 22], "ton": "o"} for k in range(0, 360, 45))
    cz.append(opaska_dookola(S, "o", y=3.14, a=1.2, b=1.08, r=0.09, tony=[{"ny": [0.4, 1.0], "ton": "oj"}]))
    p = SZ.czolo_pkt(0.0, 3.38, 0.06, okap=3.06, szczyt=3.95, a=1.24, b=1.12)
    cz.append(kula(S, p, 0.13, "g", skala=(1.0, 1.2, 0.45), segm=10, n=5))
    cz.append(kula(S, (p[0], p[1], p[2] + 0.04), 0.09, "j", skala=(1.0, 1.2, 0.5), segm=10, n=5))
    return M4.rzecz("helm", "Turban z Ręcznika", "Towel Turban", {S: _s("Head", 3400)}, cz, uszy=M4.uszy, **HAT_KW)


def mag4_klata():
    S = "Klata"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="bd", n=3.4)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.4), (0.0, 1.0)], "c", s0=0.03, grub=0.012))
    for y in (1.6, 1.4, 1.2):
        cz.append(K.guz(S, 0.1, y, 0.03, "g", segm=6, n=4))
    for x in (-0.42, 0.42):                                                   # kieszenie z fiolkami
        cz.append(K.guz(S, x, 1.12, 0.17, "bd", plaski=0.2, skala=(1.0, 0.7), segm=8, n=9))
        for dx, ton in ((-0.09, "p"), (0.0, "n"), (0.09, "r")):
            q = K.punkt(x + dx, 1.2, 0.05)
            cz.append(walec(S, q, 0.03, 0.1, ton))
    for x, y in ((-0.3, 1.58), (0.48, 1.62)):                                 # nadpalenia
        cz.append(K.guz(S, x, y, 0.08, "c", plaski=0.2, segm=6, n=5, tony=[{"ny": [0.7, 1.0], "ton": "od"}]))
    return M4.rzecz("klata", "Kamizelka Alchemika", "Alchemist Vest", {S: _s("UpperTorso", 3300)}, cz,
                    zakrywa=["UpperTorso"])


def mag4_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bd", mankiet_cien="c", pasy=False)
    for k in range(5):
        a = math.radians(-60 + k * 30)
        cz.append(kula(S, (RX + 0.33 * math.sin(a), 0.66, 0.33 * math.cos(a)), 0.03, "g", segm=6, n=4))
    cz.append(kula(S, SZ.na_dloni(0.0, -0.05, 0.0), 0.08, "c", skala=(1.0, 1.0, 0.3), segm=6, n=5))
    return M4.rzecz("rekawice", "Rękawice Alchemika", "Alchemist Gloves", {S: _s("LeftHand", 1200, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def mag4_pas():
    S = "Pas"
    P = SZ.Pas(S, "k", brzeg="kj")
    cz = [P.bryla()]
    p = P.przod(0.02)                                                         # złota klamra
    cz.append(loft(S, [(p[0], P.y0 + 0.01, p[2]), (p[0], P.y1 - 0.01, p[2])], 0.13, 0.03, "g", n=4.0, segm=10, kopula=0.2,
                   tony=[{"ny": [-1.0, -0.3], "ton": "gd"}]))
    q = P.punkt(-0.45, wys=0.09, y=0.55)
    cz += fiolka(S, q, "p", "pj", "b", r=0.1)
    q = P.punkt(0.45, wys=0.08, y=0.62)                                       # świeczka w oprawce
    cz.append(walec(S, (q[0], q[1] - 0.1, q[2]), 0.07, 0.03, "g"))
    cz.append(walec(S, (q[0], q[1] - 0.07, q[2]), 0.045, 0.15, "w"))
    cz.append(kula(S, (q[0], q[1] + 0.13, q[2]), 0.035, "o", skala=(1.0, 1.6, 1.0), segm=6, n=4))
    return M4.rzecz("pas", "Pas Alchemika", "Alchemist Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def mag4_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "f", "fj", "c", mankiet="b")
    cz.append(loft(SG, [(BX - 0.3, 0.3, 0.0), (BX, 0.3, 0.3), (BX + 0.3, 0.3, 0.0)], 0.035, 0.02, "b", segm=5,
                   szer=(0, 1, 0), kopula=0.5, ile=7, bez_decymacji=True))
    cz.append(kula(SG, (BX, 0.3, 0.31), 0.05, "g", skala=(1.2, 1.0, 0.4), segm=6, n=4))
    cz += SZ.stopa(SS, "f", "fj", "c", rodzaj="but", podeszwa="bd")
    return M4.rzecz("buty", "Filcowe Buty", "Felt Boots",
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def mag4():
    return M4.zestaw("Mag, Las", [mag4_helm(), mag4_klata(), mag4_rekawice(), mag4_pas(), mag4_buty()])


# =========================================================================== ZWIADOWCA 1 — Zwiadowca z Worka
# Kaptur z worka po ziemniakach ze sznurkiem, kurtka z kory przewiązana liną, rękawiczki bez palców, pasek z pnącza
# z listkiem, trampki wiewiórki z czerwonymi sznurówkami.
Z1 = {"a": "C8A26A", "ad": "9A7A44", "aj": "E2C690", "c": "2A1E12", "b": "6E4A2C", "bd": "4A301A", "bj": "8E6640",
      "s": "D2B27A", "sd": "9A7A44", "z": "5E9A3C", "zd": "3F6E28", "zj": "86BE58", "r": "D83A2E", "w": "EDE6D6",
      "u": "F0A6B4"}
W1 = ZestawLas("las_zwiad1", "Zwiadowca z Worka", "zwiadowca", "Zwiadowca", 1, Z1,
               ["zwiad_kaptur_z_worka", "zwiad_kurtka_z_kory", "zwiad_rekawiczki_bez_palcow", "zwiad_pasek_z_pnacza",
                "zwiad_trampki_wiewiorki"])


def zwiad1_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.3)
    cz[0]["tony"][0:0] = [{"kat": [k, k + 3], "ton": "ad"} for k in range(10, 175, 12)]             # splot worka
    for x, y in ((-0.7, 3.3), (0.6, 2.6)):                                    # łaty
        cz.append(kula(S, SZ.czolo_pkt(x, y, 0.0), 0.14, "ad", skala=(1.0, 1.0, 0.3), segm=6, n=5))
    for zn in (1, -1):                                                        # sznurek ściągacza
        cz.append(stozek(S, (0.28 * zn, 1.98, 0.86), (0.32 * zn, 1.66, 0.9), 0.025, "s", segm=4))
    return W1.rzecz("helm", "Kaptur z Worka po Ziemniakach", "Potato Sack Hood", {S: _s("Head", 4000)}, cz,
                    uszy=W1.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def zwiad1_klata():
    S = "Klata"
    K = SZ.Kirys(S, "b", "bj", rabek="bd", kolnierz="bd", n=3.6,
                 tony=[{"kat": [k, k + 5], "ton": "bd"} for k in range(0, 360, 22)])
    cz = [K.bryla()]
    for tyl in (False, True):                                                 # liny
        for y in (1.18, 1.5):
            cz.append(K.zyla(S, [(-0.86, y), (-0.3, y + 0.03), (0.3, y - 0.02), (0.86, y)], "s", s0=0.035, grub=0.03,
                             tyl=tyl))
    cz.append(K.zyla(S, [(-0.1, 1.6), (0.1, 1.42)], "s", s0=0.03, grub=0.025))
    cz.append(K.zyla(S, [(0.1, 1.6), (-0.1, 1.42)], "s", s0=0.03, grub=0.025))
    for zn in (1, -1):                                                        # deski na barkach
        cz.append(loft(S, [(0.45 * zn, 1.92, 0.3), (0.62 * zn, 1.92, 0.0), (0.45 * zn, 1.92, -0.3)], 0.13, 0.06, "bj",
                       segm=6, szer=(1, 0, 0), n=4.0, kopula=0.4, ile=5, tony=[{"ny": [-1.0, 0.0], "ton": "bd"}]))
    cz += fredzle(S, K, 0.98, "bd", dl=0.12)
    return W1.rzecz("klata", "Kurtka z Kory", "Bark Jacket", {S: _s("UpperTorso", 3400)}, cz, zakrywa=["UpperTorso"])


def zwiad1_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bd", mankiet_cien="c", pasy=False)
    cz.append(loft(S, [SZ.na_dloni(-0.18, -0.24, 0.01), SZ.na_dloni(0.0, -0.26, 0.015), SZ.na_dloni(0.18, -0.24, 0.01)],
                   0.012, 0.012, "r", segm=4, kopula=0.5, bez_decymacji=True))
    return W1.rzecz("rekawice", "Rękawiczki bez Palców", "Fingerless Gloves", {S: _s("LeftHand", 1000, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def zwiad1_pas():
    S = "Pas"
    P = SZ.Pas(S, "z", brzeg=None)
    cz = [P.bryla(tony=[{"kat": [k, k + 9], "ton": "zd"} for k in range(0, 360, 18)] +
                       [{"kat": [k + 9, k + 13], "ton": "zj"} for k in range(0, 360, 36)])]
    q = P.punkt(0.25, wys=0.05)
    cz.append(kula(S, (q[0], q[1] - 0.12, q[2] + 0.02), 0.1, "z", skala=(0.7, 1.4, 0.25), rot=(0, 0, 25), segm=8, n=5,
                   tony=[{"ny": [0.5, 1.0], "ton": "zj"}]))
    return W1.rzecz("pas", "Pasek z Pnącza", "Vine Belt", {S: _s("LowerTorso", 1500)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zwiad1_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "b", "bj", "c", rodzaj="but", podeszwa="w", nosek="w")
    for z in (0.16, 0.3, 0.44):                                               # sznurówki
        cz.append(loft(SS, [(BX - 0.14, 0.31, z), (BX, 0.34, z + 0.04), (BX + 0.14, 0.31, z)], 0.02, 0.02, "r", segm=4,
                       szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    cz.append(kula(SS, (BX + 0.26, 0.2, 0.2), 0.06, "z", skala=(0.4, 1.0, 1.0), segm=6, n=4))       # łata
    return W1.rzecz("buty", "Trampki Wiewiórki", "Squirrel Sneakers", {SS: _s("LeftFoot", 1200, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def zwiad1():
    return W1.zestaw("Zwiadowca, Las", [zwiad1_helm(), zwiad1_klata(), zwiad1_rekawice(), zwiad1_pas(), zwiad1_buty()])


# =========================================================================== ZWIADOWCA 2 — Grzybiarz
# Oliwkowy kapelusz z przypinką-muchomorem, kamizelka z kieszeniami (grzyby, pióro), rękawice z plamami po jagodach,
# pas z woreczkami, łapcie z łyka.
Z2 = {"a": "7A8048", "ad": "565C30", "aj": "9AA066", "c": "24261A", "r": "D83A2E", "w": "F4EFE2",
      "s": "D2A86A", "sd": "A87E44", "sj": "E8C890", "p": "7A2E7A", "b": "7A4A28", "bd": "54301A",
      "j": "C8AA78", "jd": "9A7E52", "n": "3A4AA0", "o": "E07A2A", "f": "E8E0D0", "l": "D8C58E", "ld": "A8945E",
      "u": "F0A6B4"}
W2 = ZestawLas("las_zwiad2", "Grzybiarz", "zwiadowca", "Zwiadowca", 2, Z2,
               ["zwiad_czapka_grzybiarza", "zwiad_kamizelka_z_kieszeniami", "zwiad_rekawice_zbieracza_jagod",
                "zwiad_pas_zbieracza", "zwiad_lapcie_z_lyka"])


def zwiad2_helm():
    S = "Helm"
    cz = kapelusz_plaski(S, "a", "aj", "ad", wstega="ad", rondo=1.45, a=0.98, wys=3.72)
    p = (0.72, 3.42, 0.55)                                                    # przypinka-muchomor
    cz.append(walec(S, (p[0], p[1] - 0.06, p[2]), 0.035, 0.08, "w"))
    cz.append(kula(S, (p[0], p[1] + 0.04, p[2]), 0.09, "r", skala=(1.0, 0.6, 1.0), segm=8, n=5))
    for kat in (30, 150, 270):
        k = math.radians(kat)
        cz.append(kula(S, (p[0] + 0.06 * math.cos(k), p[1] + 0.08, p[2] + 0.06 * math.sin(k)), 0.018, "w", segm=5, n=3))
    return W2.rzecz("helm", "Czapka Grzybiarza", "Mushroom Picker Hat", {S: _s("Head", 3400)}, cz, uszy=W2.uszy, **HAT_KW)


def zwiad2_klata():
    S = "Klata"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="ad", n=3.6)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.4), (0.0, 1.0)], "ad", s0=0.03, grub=0.014))
    for x, y in ((-0.42, 1.58), (0.42, 1.58), (-0.42, 1.18), (0.42, 1.18)):  # kieszenie z guzikami
        cz.append(K.guz(S, x, y, 0.17, "aj", plaski=0.18, skala=(1.0, 0.8), segm=8, n=9))
        cz.append(K.guz(S, x, y + 0.1, 0.03, "b", wys=0.03, segm=6, n=4))
    q = K.punkt(0.42, 1.25, 0.06)                                             # grzybki w kieszeni
    cz.append(walec(S, q, 0.03, 0.1, "f"))
    cz.append(kula(S, (q[0], q[1] + 0.11, q[2]), 0.07, "o", skala=(1.0, 0.6, 1.0), segm=8, n=5))
    q = K.punkt(-0.38, 1.62, 0.06)                                            # pióro
    cz.append(SZ.lisc(S, q, (q[0] - 0.08, q[1] + 0.32, q[2] + 0.02), 0.09, "f", grub=0.02))
    return W2.rzecz("klata", "Kamizelka z Kieszeniami", "Pocket Vest", {S: _s("UpperTorso", 3300)}, cz,
                    zakrywa=["UpperTorso"])


def zwiad2_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "s", "sj", "sd", mankiet="sd", mankiet_cien="c", pasy=False)
    for dx, dy, r in ((-0.12, 0.0, 0.05), (0.08, -0.1, 0.04), (0.14, 0.1, 0.035)):            # plamy po jagodach
        cz.append(kula(S, SZ.na_dloni(dx, dy, 0.0), r, "p", skala=(1.0, 1.0, 0.3), segm=6, n=4))
    return W2.rzecz("rekawice", "Rękawice Zbieracza Jagód", "Berry Picker Gloves", {S: _s("LeftHand", 1100, para="x")},
                    cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def zwiad2_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    for x, jag in ((-0.55, False), (0.0, True), (0.55, False)):              # woreczki
        q = P.punkt(x, wys=0.1, y=0.58)
        cz.append(kula(S, q, 0.15, "j", skala=(1.0, 1.0, 0.75), segm=10, n=6, tony=[{"ny": [-1.0, -0.3], "ton": "jd"}]))
        cz.append(walec(S, (q[0], q[1] + 0.1, q[2]), 0.06, 0.05, "jd"))
        if jag:
            for dx, dz in ((-0.04, 0.0), (0.04, 0.02), (0.0, -0.03)):
                cz.append(kula(S, (q[0] + dx, q[1] + 0.17, q[2] + dz), 0.035, "n", segm=6, n=4))
    return W2.rzecz("pas", "Pas Zbieracza z Woreczkami", "Forager Pouch Belt", {S: _s("LowerTorso", 1800)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zwiad2_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "l", "l", "c", rodzaj="but", podeszwa="ld")
    cz[0].setdefault("tony", [])[0:0] = [{"kat": [k, k + 10], "ton": "ld"} for k in range(0, 360, 30)]   # splot łyka
    cz.append(loft(SS, [(BX - 0.27, 0.24, 0.05), (BX, 0.3, 0.12), (BX + 0.27, 0.24, 0.05)], 0.03, 0.04, "ld", segm=5,
                   szer=(0, 0, 1), kopula=0.5, bez_decymacji=True))
    return W2.rzecz("buty", "Łapcie z Łyka", "Bast Shoes", {SS: _s("LeftFoot", 1100, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def zwiad2():
    return W2.zestaw("Zwiadowca, Las", [zwiad2_helm(), zwiad2_klata(), zwiad2_rekawice(), zwiad2_pas(), zwiad2_buty()])


# =========================================================================== ZWIADOWCA 3 — Łucznik Drwal
# Opaska ze sznurka z liśćmi łopianu i rzepem, kubrak drwala w czerwoną kratę ze skórzanym naramiennikiem, skórzane
# opaski łucznika ze sznurowaniem i listkiem, pas z szyszkami, mokasyny z liści.
Z3 = {"a": "B89A62", "ad": "8A7040", "c": "24140E", "z": "4E8A34", "zd": "335E22", "zj": "78B252",
      "r": "C8322A", "rd": "7A1A16", "rj": "E0584A", "b": "7A4A28", "bd": "54301A", "bj": "9A6638",
      "g": "D9A93A", "gd": "A87A1E", "p": "7A5230", "pj": "A07448", "o": "E07A2A", "oj": "F0A050", "u": "F0A6B4"}
W3 = ZestawLas("las_zwiad3", "Łucznik Drwal", "zwiadowca", "Zwiadowca", 3, Z3,
               ["zwiad_opaska_z_lopianu", "zwiad_kubrak_drwala", "zwiad_opaski_lucznika", "zwiad_pas_z_szyszkami",
                "zwiad_mokasyny_z_lisci"])


def zwiad3_helm():
    S = "Helm"
    cz = [opaska_dookola(S, "a", y=3.08, a=1.0, b=0.92, r=0.05, tony=[{"ny": [0.5, 1.0], "ton": "ad"}])]
    for zn in (1, -1):                                                        # liście łopianu nad uszami
        for k, (dy, dz, rot) in enumerate(((0.32, 0.22, 25), (0.42, -0.22, -25))):
            cz.append(kula(S, (1.2 * zn, 3.1 + dy, dz), 0.4 - 0.05 * k, "z", skala=(0.16, 1.0, 0.62), rot=(rot, 0, 0),
                           segm=8, n=5, tony=[{"ny": [0.5, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.5], "ton": "zd"}]))
    q = (1.02, 3.0, 0.45)                                                     # rzep
    cz.append(kula(S, q, 0.1, "z", segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "zj"}]))
    for k in range(6):
        a = math.radians(k * 60)
        cz.append(stozek(S, q, (q[0] + 0.15 * math.cos(a) * 0.5, q[1] + 0.15 * math.sin(a), q[2] + 0.12 * math.cos(a)),
                         0.025, "zd", segm=4))
    return W3.rzecz("helm", "Opaska z Łopianu", "Burdock Headband", {S: _s("Head", 2600)}, cz, **HELM_KW)


def zwiad3_klata():
    S, SRG = "Klata", "Rekaw_Gora"
    krata = ([{"kat": [k, k + 9], "ton": "rd"} for k in range(0, 360, 26)] +
             [{"y": [y, y + 0.06], "ton": "rd"} for y in (1.06, 1.3, 1.54, 1.78)])
    K = SZ.Kirys(S, "r", "rj", rabek="rd", kolnierz="rd", n=3.6, tony=krata)
    cz = [K.bryla()]
    cz.append(K.zyla(S, [(0.0, 1.84), (0.0, 1.4), (0.0, 1.0)], "c", s0=0.025, grub=0.012))
    for y in (1.62, 1.36):                                                    # kołki zapięcia
        cz.append(loft(S, [K.punkt(-0.1, y, 0.03), K.punkt(0.1, y, 0.03)], 0.03, 0.03, "b", segm=5, kopula=0.6,
                       bez_decymacji=True))
    cz.append(loft(S, [(0.3, 1.95, 0.32), (0.68, 1.88, 0.0), (0.3, 1.95, -0.32)], 0.2, 0.06, "b", segm=6, szer=(1, 0, 0),
                   n=3.0, kopula=0.4, ile=5, tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))                 # skórzany naramiennik
    cz += SZ.rekaw_gora(SRG, "r", "rj", "rd")
    return W3.rzecz("klata", "Kubrak Drwala", "Woodcutter Jerkin",
                    {S: _s("UpperTorso", 3300), SRG: _s("LeftUpperArm", 600, para="x")}, cz, **SZATA_KW)


def zwiad3_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="b", mankiet_cien="bd", pasy=False)
    for k, dy in enumerate((-0.02, 0.1, 0.22)):                               # sznurowanie
        for zn in (1, -1):
            cz.append(loft(S, [SZ.na_dloni(-0.12 * zn, dy - 0.3, 0.02), SZ.na_dloni(0.12 * zn, dy - 0.22, 0.02)], 0.012, 0.012,
                           "a", segm=4, kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, SZ.na_dloni(0.0, 0.05, 0.01), 0.07, "z", skala=(0.7, 1.2, 0.3), segm=6, n=4))
    return W3.rzecz("rekawice", "Opaski Łucznika", "Archer Bracers", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def zwiad3_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()] + P.klamra("g", "gd")
    for x, dl in ((-0.5, 0.12), (-0.2, 0.2), (0.5, 0.15)):                   # szyszki na sznurkach
        q = P.punkt(x, wys=0.05, y=0.66)
        cz.append(loft(S, [q, (q[0], q[1] - dl, q[2])], 0.015, 0.015, "a", segm=4, kopula=0.5, bez_decymacji=True))
        cz.append(szyszka(S, (q[0], q[1] - dl - 0.09, q[2]), "p", "pj"))
    return W3.rzecz("pas", "Pas z Szyszkami", "Pinecone Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zwiad3_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "z", "zj", "c", rodzaj="but", podeszwa="zd")
    for dx, z, ton in ((-0.08, 0.38, "o"), (0.1, 0.18, "oj"), (0.0, 0.52, "o")):           # jesienne liście
        cz.append(kula(SS, (BX + dx, 0.32, z), 0.11, ton, skala=(0.8, 0.25, 1.3), segm=6, n=4))
    return W3.rzecz("buty", "Mokasyny z Liści", "Leaf Moccasins", {SS: _s("LeftFoot", 1100, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def zwiad3():
    return W3.zestaw("Zwiadowca, Las", [zwiad3_helm(), zwiad3_klata(), zwiad3_rekawice(), zwiad3_pas(), zwiad3_buty()])


# =========================================================================== ZWIADOWCA 4 — Mszysty Kłusownik
# Ciemnozielony kaptur z brązowym obszyciem, piórem i szyszką, płaszcz z mchu z grzybkami, rękawice z pajęczyny
# z pająkiem, czarny pas z szyszką, zwojem liny i sakiewką, wysokie sznurowane buty z mchem.
Z4 = {"a": "2E5A34", "ad": "1E3E24", "aj": "467A4A", "c": "141A12", "b": "6E4A2C", "bd": "4A301A", "bj": "8E6640",
      "m": "6A8A3A", "md": "4A6626", "mj": "8EAE56", "o": "E07A2A", "w": "E8ECF0", "wd": "B8C0C8", "wj": "FFFFFF",
      "k": "2A2A2E", "kj": "4A4A50", "p": "8A5A30", "pj": "B07A48", "s": "C8A46A", "f": "9A9A9E", "u": "F0A6B4"}
W4 = ZestawLas("las_zwiad4", "Mszysty Kłusownik", "zwiadowca", "Zwiadowca", 4, Z4,
               ["zwiad_kaptur_klusownika", "zwiad_plaszcz_z_mchu", "zwiad_rekawice_z_pajeczyny", "zwiad_pas_klusownika",
                "zwiad_buty_klusownika"])


def zwiad4_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="b", szpic=0.7)
    q = (0.95, 3.3, -0.35)                                                    # pióro
    cz.append(loft(S, [q, (1.08, 3.65, -0.5), (1.12, 3.98, -0.8)], [0.05, 0.14, 0.02], [0.03, 0.035, 0.012], "f", segm=8,
                   szer=(0, 0, 1), konce=("kopula", "szpic"), kopula=0.5, ile=7))                     # płaskie pióro
    cz.append(szyszka(S, (0.0, 1.95, 0.88), "p", "pj", r=0.075, dl=1.3))
    return W4.rzecz("helm", "Kaptur Kłusownika", "Poacher Hood", {S: _s("Head", 4000)}, cz, uszy=W4.uszy,
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def zwiad4_klata():
    S = "Szata"
    K = SZ.Kirys(S, "m", "mj", rabek="md", kolnierz="md", n=3.2,
                 tony=[{"kat": [k, k + 14], "ton": "md"} for k in range(5, 360, 40)])
    cz = [K.bryla()]
    for tyl in (False, True):                                                 # kępki mchu
        for x, y in ((-0.5, 1.5), (0.45, 1.25), (-0.2, 1.1), (0.3, 1.7)):
            cz.append(K.guz(S, x, y, 0.12, "mj", tyl=tyl, plaski=0.4, segm=6, n=5))
    for x, y in ((0.55, 1.05), (-0.58, 1.3)):                                 # grzybki
        q = K.punkt(x, y, 0.03)
        cz.append(kula(S, (q[0], q[1] + 0.05, q[2] + 0.03), 0.06, "o", skala=(1.0, 0.6, 1.0), segm=6, n=4))
    cz.append(szyszka(S, K.punkt(0.0, 1.76, 0.06), "p", "pj"))
    cz += szata_dodatki("m", "mj", rant="md", spod="c", pas_przod="md")
    return W4.rzecz("klata", "Płaszcz z Mchu", "Moss Cloak", szata_siatki(), cz, **SZATA_KW)


def zwiad4_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "wj", "wd", mankiet="wd", mankiet_cien="f", pasy=False)
    for k in range(5):                                                        # nici pajęczyny
        a = math.radians(-70 + k * 35)
        cz.append(loft(S, [SZ.na_dloni(0.0, -0.06, 0.012), SZ.na_dloni(0.2 * math.sin(a), -0.06 + 0.2 * math.cos(a), 0.012)],
                       0.008, 0.008, "f", segm=4, kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, (RX + 0.25, 0.6, 0.22), 0.04, "k", segm=6, n=4))       # pajączek
    return W4.rzecz("rekawice", "Rękawice z Pajęczyny", "Spiderweb Gloves", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def zwiad4_pas():
    S = "Pas"
    P = SZ.Pas(S, "k", brzeg="kj")
    cz = [P.bryla()]
    cz.append(szyszka(S, P.przod(0.05), "p", "pj", r=0.075, dl=1.2))
    q = P.punkt(-0.55, wys=0.08, y=0.56)                                      # zwój liny
    pts = [(q[0] + 0.14 * math.sin(2 * math.pi * i / 16), q[1] + 0.14 * math.cos(2 * math.pi * i / 16), q[2]) for i in range(17)]
    cz.append(loft(S, pts, 0.035, 0.035, "s", segm=5, szer=(0, 0, 1), konce=("otwarty", "otwarty"), bez_decymacji=True))
    q = P.punkt(0.55, wys=0.08, y=0.6)                                        # sakiewka
    cz.append(kula(S, q, 0.12, "b", skala=(1.0, 1.0, 0.7), segm=8, n=6, tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    return W4.rzecz("pas", "Pas Kłusownika", "Poacher Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zwiad4_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="bd")
    for k, y in enumerate((0.12, 0.24, 0.36)):                                # sznurowanie z przodu
        for zn in (1, -1):
            cz.append(loft(SG, [(BX - 0.1 * zn, y - 0.04, 0.3), (BX + 0.1 * zn, y + 0.04, 0.3)], 0.014, 0.014, "s", segm=4,
                           kopula=0.5, bez_decymacji=True))
    cz.append(kula(SG, (BX + 0.2, 0.46, 0.18), 0.08, "m", skala=(1.0, 0.6, 1.0), segm=6, n=4))      # mech
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", podeszwa="bd")
    cz.append(kula(SS, (BX - 0.2, 0.12, 0.45), 0.07, "m", skala=(1.0, 0.6, 1.0), segm=6, n=4))
    return W4.rzecz("buty", "Buty Kłusownika", "Poacher Boots",
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zwiad4():
    return W4.zestaw("Zwiadowca, Las", [zwiad4_helm(), zwiad4_klata(), zwiad4_rekawice(), zwiad4_pas(), zwiad4_buty()])


# --- koniec zestawów ---
LAS = {"las_mag1": mag1, "las_mag2": mag2, "las_mag3": mag3, "las_mag4": mag4,
       "las_zwiad1": zwiad1, "las_zwiad2": zwiad2, "las_zwiad3": zwiad3, "las_zwiad4": zwiad4}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LAS.items():
        zg.ZESTAWY[id_] = fn
