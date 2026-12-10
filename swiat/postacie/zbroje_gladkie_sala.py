#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — stroje POKAZOWE sali wyboru klas (Wojownik, Zwiadowca, Mag). Status: propozycja.

Paweł 10.12.2026: „zaprojektujmy dla nich te sety pokazowe na to kółko specjalnie […] żeby pasowały pod wystrój sali
[…] nie dawaj do gry, bo one mają tylko […] dla tego wyboru klas”; arkusz zaakceptowany („tak akceptuje zrób na ich
podstawie modele”). Wzór: assets/refs/stroje_pokazowe_sali_v1.jpg (Higgsfield, 3 rzędy × 6 kolumn — kolumny 0–4 to
hełm, klata, rękawice, pas, buty; kolumna 5 to warianty zapasowe). Mundury cechu w barwach sali: niebieska stal,
miodowa skóra, krem, złoto, złota łapka jako wspólny znak.

Przedmioty NIE są w grze: id „sala_…” nie trafiają do katalogów sklepu, kuźni ani Index (zbroje_gladkie_sklep.py /
zbroje_gladkie_ikony.py biorą tylko serie krain). Wzory leżą w ReplicatedStorage.ZbrojeKota jak pozostałe, a zakłada
je wyłącznie src/client/ClassSelectClient.client.luau (STROJ_POKAZU) na figurach sali.

    python -B swiat/postacie/zbroje_gladkie.py wszystko sala_wojownik
"""
import math
import os
import sys

sys.dont_write_bytecode = True
from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import zbroje_gladkie_bagno as B

loft, stozek, kula, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.obie
_s = B._s
HAT_KW, HELM_KW, STOPY_ZAKRYWA, SZATA_KW = B.HAT_KW, B.HELM_KW, B.STOPY_ZAKRYWA, B.SZATA_KW
szata_dodatki, szata_siatki, na_kapeluszu = B.szata_dodatki, B.szata_siatki, B.na_kapeluszu
RX, BX = SZ.RX, SZ.BX
ARKUSZ = os.path.join(ZG.REPO, "assets", "refs", "stroje_pokazowe_sali_v1.jpg")
KOL_W, WIERSZ_H = 2752 / 6.0, 512
B.NAZWY_EN.update({"sala_wojownik": "Guild Hall Knight", "sala_zwiadowca": "Guild Hall Ranger",
                   "sala_mag": "Guild Hall Magus"})
RZECZY = ("helm", "klata", "rekawice", "pas", "buty")


class ZestawSali(B.Zestaw):
    """Zestaw pokazowy: rząd `wiersz` arkusza, pola ikon z kolumn 0–4."""

    def __init__(self, id_, nazwa, klasa, wiersz, paleta, uszy="a"):
        super().__init__(id_, nazwa, klasa, ARKUSZ, paleta, uszy=uszy)
        self.wiersz = wiersz

    def rzecz(self, rzecz, nazwa, nazwa_en, siatki, czesci, **kw):
        k = RZECZY.index(rzecz)
        pole = (int(k * KOL_W), self.wiersz * WIERSZ_H, int((k + 1) * KOL_W), (self.wiersz + 1) * WIERSZ_H)
        return super().rzecz(rzecz, nazwa, nazwa_en, pole, siatki, czesci, **kw)

    def zestaw(self, opis, przedmioty):
        z = super().zestaw(opis, przedmioty)
        z["nazwa"] = "%s — strój pokazowy sali wyboru klas (%s)" % (self.nazwa, opis)
        return z


# =========================================================================== łapka cechu (wspólny znak)
def lapka(S, p, s, ton, cien=None):
    """Złota łapka na płaszczyźnie zwróconej do przodu (+Z): poduszka i cztery palce; p = środek poduszki."""
    x, y, z = p
    cz = [kula(S, (x, y, z), 0.1 * s, ton, skala=(1.15, 0.92, 0.38), segm=10, n=5,
               tony=[{"ny": [-1.0, -0.4], "ton": cien}] if cien else [])]
    for dx, dy in ((-0.115, 0.1), (-0.042, 0.155), (0.042, 0.155), (0.115, 0.1)):
        cz.append(kula(S, (x + dx * s, y + dy * s, z - 0.005 * s), 0.045 * s, ton, skala=(1.0, 1.15, 0.45), segm=8, n=4))
    return cz


def lapka_k(S, K, x, y, s, ton, wys=0.02, cien=None):
    """Łapka na kirysie (przód) — punkt powierzchni z K.punkt."""
    return lapka(S, K.punkt(x, y, wys), s, ton, cien)


def medal(S, p, r, ton, jasny, cien, lap, s=None):
    """Okrągła złota klamra / zapinka z wytłoczoną łapką."""
    cz = [kula(S, p, r, ton, skala=(1.0, 1.0, 0.32), segm=14, n=6,
               tony=[{"ny": [-1.0, -0.3], "ton": cien}, {"ny": [0.5, 1.0], "ton": jasny}])]
    cz += lapka(S, (p[0], p[1] - r * 0.18, p[2] + r * 0.3), s or r * 4.2, lap)
    return cz


# =========================================================================== WOJOWNIK — Rycerz Cechu
# Niebieski stalowy hełm ze złotym okuciem, uszami i czerwonym pióropuszem, złota łapka na czole; kirys z niebieskiej
# stali na czerwonej tunice ze złotą łapką; stalowe rękawice ze złotymi mankietami; brązowy pas z okrągłą złotą
# klamrą; niebieskie stalowe buty do kolan ze złotymi noskami.
PW = {"a": "7EA6CC", "ad": "56789E", "aj": "B6D4EE", "c": "22303E",
      "z": "E8B830", "zd": "B08218", "zj": "FFE07A",
      "r": "D8402E", "rd": "A02A1E", "rj": "F07058",
      "b": "8A5630", "bd": "5E3A1F", "bj": "AC7444", "u": "F0A6B4"}
WJ = ZestawSali("sala_wojownik", "Rycerz Cechu", "wojownik", 0, PW)


def woj_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="z", policzki="z", plyty=0)
    cz += SZ.sklepienie(S, "a", "aj", rant="z")
    grz = [SZ.kopula_pkt(270, t, 0.012) for t in (0.3, 0.6, 0.85, 1.0)] + \
          [SZ.kopula_pkt(90, t, 0.012) for t in (0.85, 0.6, 0.3)]
    cz.append(loft(S, grz, 0.06, 0.02, "z", n=3.0, segm=6, kopula=0.4, ile=15, bez_decymacji=True))      # złota grań
    cz += lapka(S, SZ.czolo_pkt(0.0, 3.3, 0.03), 1.25, "z", "zd")                                       # łapka na czole
    q = (0.0, 3.74, -0.1)                                                     # czerwony pióropusz
    cz.append(kula(S, q, 0.08, "z", segm=8, n=5))
    for k, dx in enumerate((-0.07, 0.0, 0.07)):
        cz.append(loft(S, [(q[0] + dx, q[1], q[2]), (q[0] + dx * 1.6, 4.12, -0.32 - 0.04 * k),
                           (q[0] + dx * 2.2, 4.3, -0.68 - 0.05 * k), (q[0] + dx * 2.4, 4.18, -1.02 - 0.06 * k)],
                       [0.07, 0.17, 0.15, 0.03], [0.05, 0.07, 0.06, 0.02], "r", segm=8, konce=("kopula", "szpic"),
                       kopula=0.5, ile=9, tony=[{"kat": [60, 120], "ton": "rj"}, {"kat": [240, 300], "ton": "rd"}]))
    return WJ.rzecz("helm", "Hełm Rycerza Cechu", "Guild Knight Helm", {S: _s("Head", 5200)}, cz, uszy=WJ.uszy,
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def woj_klata():
    S, SN = "Klata", "Naramiennik"
    tuniKa = [{"kat": [242, 298], "y": [0.78, 1.62], "ton": "r"},
              {"kat": [236, 242], "y": [0.78, 1.62], "ton": "z"}, {"kat": [298, 304], "y": [0.78, 1.62], "ton": "z"}]
    K = SZ.Kirys(S, "a", "aj", rabek="r", kolnierz="z", n=3.6, tony=tuniKa)
    cz = [K.bryla()]
    for tyl in (False, True):
        cz.append(K.zyla(S, [(-0.8, 1.66), (-0.4, 1.66), (0.0, 1.66), (0.4, 1.66), (0.8, 1.66)], "z", s0=0.03, grub=0.02,
                         tyl=tyl, wys=0.008))                                 # złoty brzeg blachy
    cz += lapka_k(S, K, 0.0, 1.22, 1.7, "z", cien="zd")                       # łapka na tunice
    for zn in (1, -1):
        cz.append(K.guz(S, 0.55 * zn, 1.74, 0.045, "z", plaski=0.5, segm=6, n=4))                       # nity
    cz += SZ.naramiennik(SN, "a", "aj", rant="z", spod="c", skala=0.95)
    return WJ.rzecz("klata", "Kirys Rycerza Cechu", "Guild Knight Cuirass",
                    {S: _s("UpperTorso", 3600), SN: _s("LeftUpperArm", 800, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def woj_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="z", mankiet_cien="zd", pasy=True)
    for dx in (-0.12, 0.0, 0.12):                                             # nity na grzbiecie
        cz.append(kula(S, SZ.na_dloni(dx, 0.05, 0.03), 0.028, "z", segm=5, n=3))
    return WJ.rzecz("rekawice", "Rękawice Rycerza Cechu", "Guild Knight Gauntlets", {S: _s("LeftHand", 1200, para="x")},
                    cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def woj_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    cz += medal(S, P.przod(0.04), 0.17, "z", "zj", "zd", "zd")
    for x in (-0.6, -0.4, 0.4, 0.6):                                          # nity
        cz.append(kula(S, P.punkt(x, wys=0.0), 0.026, "z", segm=5, n=3))
    return WJ.rzecz("pas", "Pas Rycerza Cechu", "Guild Knight Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def woj_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="z", plyty=1)
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", nosek="z", podeszwa="bd")
    return WJ.rzecz("buty", "Buty Rycerza Cechu", "Guild Knight Boots",
                    {SG: _s("LeftLowerLeg", 1100, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def wojownik():
    return WJ.zestaw("Wojownik", [woj_helm(), woj_klata(), woj_rekawice(), woj_pas(), woj_buty()])


# =========================================================================== ZWIADOWCA — Tropiciel Cechu
# Kaptur z miodowej skóry z uszami i niebieską podszewką przy twarzy, złota zapinka z łapką pod brodą; miodowa
# kamizelka z niebieską peleryną i złotą broszą; miodowe rękawice; brązowy pas z sakiewkami i złotą klamrą;
# miodowe buty do kolan z niebieskimi wywinięciami.
PZ = {"a": "C08A3E", "ad": "8E5E24", "aj": "E2AE5E", "c": "2A1E12",
      "n": "5A9AD6", "nd": "3A6EA8", "nj": "8EC0EC",
      "z": "E8B830", "zd": "B08218", "zj": "FFE07A",
      "b": "7A4A26", "bd": "54301A", "bj": "9A6438", "u": "F0A6B4"}
ZW = ZestawSali("sala_zwiadowca", "Tropiciel Cechu", "zwiadowca", 1, PZ)


def zwiad_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="n", szpic=0.35)
    cz += medal(S, (0.0, 1.97, 0.9), 0.1, "z", "zj", "zd", "zd")              # zapinka pod brodą
    return ZW.rzecz("helm", "Kaptur Tropiciela Cechu", "Guild Ranger Hood", {S: _s("Head", 4200)}, cz, uszy=ZW.uszy,
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def zwiad_klata():
    S = "Klata"
    K = SZ.Kirys(S, "a", "aj", rabek="ad", kolnierz="n", n=3.2)
    cz = [K.bryla()]
    for y in (1.5, 1.3, 1.1):                                                 # guziki kamizelki
        cz.append(K.guz(S, 0.0, y, 0.045, "bd", plaski=0.5, segm=6, n=4))
    for zn in (1, -1):
        cz.append(K.zyla(S, [(0.3 * zn, 1.82), (0.12 * zn, 1.6), (0.04 * zn, 1.0)], "ad", s0=0.03, grub=0.02))
    cz += medal(S, K.punkt(0.0, 1.76, 0.06), 0.12, "z", "zj", "zd", "zd")    # brosza peleryny
    P = SZ.Plaszcz(ton="n", jasny="nj", rant="nd")
    cz += P.czesci()
    cz.append(SZ.zwoj_kaptura(S, "n", "nj"))
    return ZW.rzecz("klata", "Peleryna Tropiciela Cechu", "Guild Ranger Cloak", {S: _s("UpperTorso", 3300), **P.siatki()},
                    cz, zakrywa=["UpperTorso"])


def zwiad_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "a", "aj", "ad", mankiet="ad", mankiet_cien="b", pasy=False)
    cz.append(loft(S, [SZ.na_dloni(-0.16, 0.08, 0.02), SZ.na_dloni(0.16, 0.08, 0.02)], 0.022, 0.016, "b", segm=5,
                   szer=(0, 1, 0), kopula=0.5, bez_decymacji=True))         # rzemyk
    return ZW.rzecz("rekawice", "Rękawice Tropiciela Cechu", "Guild Ranger Gloves", {S: _s("LeftHand", 1100, para="x")},
                    cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def zwiad_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    cz += medal(S, P.przod(0.04), 0.14, "z", "zj", "zd", "zd")
    for x in (-0.55, 0.55):                                                   # sakiewki z klapką
        q = P.punkt(x, wys=0.08, y=0.6)
        cz.append(kula(S, q, 0.13, "a", skala=(1.0, 1.0, 0.72), segm=10, n=6, tony=[{"ny": [0.4, 1.0], "ton": "aj"}]))
        cz.append(kula(S, (q[0], q[1] + 0.07, q[2] + 0.02), 0.12, "ad", skala=(1.05, 0.5, 0.8), segm=8, n=5))
        cz.append(kula(S, (q[0], q[1] + 0.03, q[2] + 0.1), 0.025, "z", segm=5, n=3))
    return ZW.rzecz("pas", "Pas Tropiciela Cechu", "Guild Ranger Belt", {S: _s("LowerTorso", 1800)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def zwiad_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "a", "aj", "c", mankiet="n")
    cz += SZ.stopa(SS, "a", "aj", "c", rodzaj="but", podeszwa="bd")
    return ZW.rzecz("buty", "Buty Tropiciela Cechu", "Guild Ranger Boots",
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1000, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zwiadowca():
    return ZW.zestaw("Zwiadowca", [zwiad_helm(), zwiad_klata(), zwiad_rekawice(), zwiad_pas(), zwiad_buty()])


# =========================================================================== MAG — Magister Cechu
# Wysoki kremowy kapelusz z niebieską wstęgą, złotymi gwiazdkami i złotą łapką; kremowa szata z niebieskim płaszczem
# na ramionach, niebieskim pasem z przodu, gwiazdkami i złotą zapinką z łapką; niebieskie rękawice ze złotymi
# mankietami; złoty sznur z chwostami; niebieskie pantofle z zawiniętym czubkiem i złotą gwiazdką.
PM = {"w": "F4EBD2", "wd": "D6C8A4", "wj": "FFFBEE", "c": "2A2A3A",
      "n": "5A9AD6", "nd": "3A6EA8", "nj": "8EC0EC",
      "z": "E8B830", "zd": "B08218", "zj": "FFE07A", "u": "F0A6B4"}
MG = ZestawSali("sala_mag", "Magister Cechu", "mag", 2, PM, uszy="w")
CZUB = ((0.0, 3.2, 0.0, 0.95), (0.0, 3.8, -0.06, 0.66), (0.06, 4.32, -0.22, 0.4), (0.24, 4.74, -0.5, 0.2),
        (0.5, 4.92, -0.84, 0.03))


def gwiazdka(S, p, r, ton, obrot=0.0):
    """Płaska pięcioramienna gwiazdka zwrócona do przodu."""
    x, y, z = p
    cz = [kula(S, p, r * 0.45, ton, skala=(1.0, 1.0, 0.45), segm=6, n=4)]
    for i in range(5):
        a = math.radians(90 + obrot + i * 72)
        cz.append(stozek(S, (x + r * math.cos(a), y + r * math.sin(a), z), (x, y, z), r * 0.32, ton, segm=4))
    return cz


def mag_helm():
    S = "Helm"
    cz = SZ.kapelusz(S, "w", "wj", "c", wstega="n", rondo=1.42, czubek=CZUB, przechyl=3.0)
    for y, kat in ((3.72, 300), (4.05, 245), (4.35, 285), (3.85, 215)):         # złote gwiazdki
        cz += gwiazdka(S, na_kapeluszu(CZUB, y, kat, 0.01), 0.08, "z")
    cz += lapka(S, na_kapeluszu(CZUB, 3.34, 270, 0.03), 1.0, "z", "zd")        # łapka na wstędze
    return MG.rzecz("helm", "Kapelusz Magistra Cechu", "Guild Magus Hat", {S: _s("Head", 4200)}, cz, uszy=MG.uszy,
                    **HAT_KW)


def mag_klata():
    S = "Szata"
    K = SZ.Kirys(S, "w", "wj", rabek="z", kolnierz="n", n=3.2, kolnierz_y=1.6,
                 tony=[{"kat": [256, 284], "y": [0.78, 1.6], "ton": "n"}])
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # złote obszycie przodu
        cz.append(K.zyla(S, [(0.15 * zn, 1.58), (0.15 * zn, 1.25), (0.15 * zn, 0.95)], "z", s0=0.022, grub=0.016))
    for tyl in (False, True):
        for x, y in ((-0.5, 1.4), (0.5, 1.15), (-0.45, 1.0), (0.48, 1.45)):
            cz += gwiazdka(S, K.punkt(x, y, 0.02, tyl=tyl), 0.07, "z")
    cz += medal(S, K.punkt(0.0, 1.66, 0.07), 0.12, "z", "zj", "zd", "zd")    # zapinka płaszcza
    cz += szata_dodatki("w", "wj", rant="n", spod="c", pas_przod="n")
    return MG.rzecz("klata", "Szata Magistra Cechu", "Guild Magus Robe", szata_siatki(), cz, **SZATA_KW)


def mag_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "n", "nj", "nd", mankiet="z", mankiet_cien="zd", pasy=False)
    return MG.rzecz("rekawice", "Rękawice Magistra Cechu", "Guild Magus Gloves", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def chwost(S, p, dl, ton, ciemny):
    q = (p[0], p[1] - dl, p[2])
    return [loft(S, [p, q], 0.022, 0.022, ton, segm=5, kopula=0.5, bez_decymacji=True),
            stozek(S, (q[0], q[1] - 0.13, q[2]), q, 0.07, ciemny, segm=6),
            kula(S, q, 0.04, ton, segm=6, n=4)]


def mag_pas():
    S = "Pas"
    P = SZ.Pas(S, "z", brzeg=None)
    cz = [P.bryla(tony=[{"kat": [k, k + 10], "ton": "zd"} for k in range(0, 360, 20)])]                  # skręt sznura
    q = P.punkt(0.3, wys=0.04)
    cz.append(kula(S, q, 0.09, "z", skala=(1.3, 1.0, 0.8), segm=8, n=6, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))  # supeł
    cz += chwost(S, (q[0] - 0.08, q[1] - 0.05, q[2] + 0.03), 0.22, "z", "zd")
    cz += chwost(S, (q[0] + 0.1, q[1] - 0.05, q[2] + 0.03), 0.16, "z", "zd")
    return MG.rzecz("pas", "Sznur Magistra Cechu", "Guild Magus Sash", {S: _s("LowerTorso", 1600)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def mag_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "n", "nj", "c", rodzaj="szpic", podeszwa="nd")
    cz += gwiazdka(SS, (BX, 0.3, 0.3), 0.07, "z")
    return MG.rzecz("buty", "Pantofle Magistra Cechu", "Guild Magus Slippers", {SS: _s("LeftFoot", 1200, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def mag():
    return MG.zestaw("Mag", [mag_helm(), mag_klata(), mag_rekawice(), mag_pas(), mag_buty()])


SALA = {"sala_wojownik": wojownik, "sala_zwiadowca": zwiadowca, "sala_mag": mag}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in SALA.items():
        zg.ZESTAWY[id_] = fn
