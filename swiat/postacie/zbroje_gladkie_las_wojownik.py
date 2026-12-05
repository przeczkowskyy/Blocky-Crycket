#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zestawy LASU Wojownika (pula Lv 1–10: podwórkowy, targowy, kuchenny, mleczarz, giermek).
Status: propozycja (Paweł 5.12.2026: „ogarnijmy ten set wojownika do lasu”).

Jak w zbroje_gladkie_las.py: przedmioty już są w grze (pula_wojownika_sklep.json, modele z klocków w module Karola
StrojeKotaWojownika) — gładki model dostaje TO SAMO id (np. kot_rycerz_podworkowy_helm), więc w świecie gry zastępuje
klocki (Shared.StrojeKotaSiatki ma pierwszeństwo w KotRasySwiatClient), a katalog, ceny, kuźnia i premie setów
zostają bez zmian. Modułu Karola ten plik nie dotyka.

Wzór: arkusze Pawła assets/refs/przedmioty_rycerz/zestaw_<zestaw>.jpg (miecz, hełm, klata / rękawice, buty, pas).
Ikony UI tych przedmiotów w grze to rendery modeli z klocków — plansze porównują model z arkuszem Pawła.

    python -B swiat/postacie/zbroje_gladkie.py wszystko las_woj1
"""
import math
import os
import sys

sys.dont_write_bytecode = True
from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import zbroje_gladkie_bagno as B
from swiat.postacie import zbroje_gladkie_las as L

loft, stozek, kula, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.obie
_s, walec = B._s, B.walec
HAT_KW, HELM_KW, STOPY_ZAKRYWA = B.HAT_KW, B.HELM_KW, B.STOPY_ZAKRYWA
RX, BX = SZ.RX, SZ.BX
ARKUSZE = os.path.join(ZG.REPO, "assets", "refs", "przedmioty_rycerz")
B.NAZWY_EN.update({"las_woj1": "Backyard Knight", "las_woj2": "Market Knight", "las_woj3": "Kitchen Knight",
                   "las_woj4": "Milkman", "las_woj5": "Squire"})
# komórki arkusza (kolumna, wiersz) dla: hełm, klata, rękawice, pas, buty
KOMORKI = ((1, 0), (2, 0), (0, 1), (2, 1), (1, 1))


def pasek_arkusza(zestaw, nr, wiersze=((0, 768), (768, 1536))):
    """Pasek 5 pól (hełm, klata, rękawice, pas, buty — po 512 px) wycięty z arkusza Pawła; ten sam plik, którego
    szuka zbroje_gladkie_las.pasek_ikon, więc plansze pokazują arkusz, a nie rendery klocków."""
    from PIL import Image
    cel = os.path.join(ZG.WYNIK, "las_wojownik%d_ikony.png" % nr)
    if not os.path.isfile(cel):
        os.makedirs(ZG.WYNIK, exist_ok=True)
        ark = Image.open(os.path.join(ARKUSZE, "zestaw_%s.jpg" % zestaw)).convert("RGB")
        kw = ark.width // 3
        im = Image.new("RGB", (5 * 512, 512), "white")
        for i, (k, w) in enumerate(KOMORKI):
            pole = ark.crop((k * kw, wiersze[w][0], (k + 1) * kw, wiersze[w][1]))
            s = min(512.0 / pole.width, 512.0 / pole.height)
            pole = pole.resize((int(pole.width * s), int(pole.height * s)))
            im.paste(pole, (i * 512 + (512 - pole.width) // 2, (512 - pole.height) // 2))
        im.save(cel)
    return cel


def zestaw_woj(id_, nazwa, zestaw, nr, paleta, wiersze=None):
    if wiersze:
        pasek_arkusza(zestaw, nr, wiersze)
    else:
        pasek_arkusza(zestaw, nr)
    k = "kot_rycerz_%s_" % zestaw
    return L.ZestawLas(id_, nazwa, "wojownik", "Wojownik", nr, paleta,
                       [k + "helm", k + "zbroja", k + "rekawice", k + "pas", k + "buty"])


class Naczynie:
    """Naczynie odwrócone na głowie kota (garnek, kubeł, bańka): profil (y, mnożnik promienia) od okapu w górę."""

    def __init__(self, S, prof, a=1.17, b=1.05, cz=-0.02, n=2.8):
        self.S, self.prof, self.a, self.b, self.cz, self.n = S, prof, a, b, cz, n

    def bryla(self, ton, jasny, tony=None, kopula=0.12):
        return loft(self.S, [(0, y, self.cz) for y, _f in self.prof], [self.a * f for _y, f in self.prof],
                    [self.b * f for _y, f in self.prof], ton, n=self.n, segm=32, konce=("plaski", "kopula"),
                    kopula=kopula, ile=12, bez_decymacji=True, tony=[{"ny": [0.55, 1.0], "ton": jasny}] + (tony or []))

    def f(self, y):
        p = self.prof
        if y <= p[0][0]:
            return p[0][1]
        for (y0, f0), (y1, f1) in zip(p, p[1:]):
            if y <= y1:
                return f0 + (f1 - f0) * (y - y0) / (y1 - y0)
        return p[-1][1]

    def punkt(self, kat, y, wys=0.0):
        """Punkt na ścianie: kat jak w lofcie (0° = +X, 90° = tył, 270° = przód)."""
        ff, k = self.f(y), math.radians(kat)
        c, s_ = math.cos(k), -math.sin(k)
        e = 2.0 / self.n
        return ((self.a * ff + wys) * math.copysign(abs(c) ** e, c), y,
                self.cz + (self.b * ff + wys) * math.copysign(abs(s_) ** e, s_))


def ucha(S, ton, y=3.2, x0=1.15, x1=1.42, pol=0.22, r=0.05):
    """Dwa ucha naczynia po bokach (pętle w poziomie)."""
    return obie(loft(S, [(x0, y, pol), (x1, y, pol * 0.75), (x1, y, -pol * 0.75), (x0, y, -pol)], r, r, ton, segm=6,
                     szer=(0, 1, 0), kopula=0.5, ile=9, bez_decymacji=True))


def pasek_brody(S, ton, bok=1.2, r=0.035):
    """Pasek albo pałąk pod brodą: od boków naczynia w dół, przed szyją (twarz zostaje odsłonięta)."""
    pol = [(bok, 3.02, 0.3), (bok, 2.5, 0.42), (bok - 0.2, 2.02, 0.72), (0.5, 1.8, 0.84), (0.0, 1.75, 0.87)]
    pts = pol + [(-x, y, z) for x, y, z in reversed(pol[:-1])]
    return loft(S, pts, r, r, ton, segm=6, szer=(0, 0, 1), kopula=0.5, ile=21, bez_decymacji=True)


def kropka(S, p, r, ton, segm=6, n=4):
    return kula(S, p, r, ton, segm=segm, n=n)


# =========================================================================== WOJOWNIK 1 — podwórkowy
# Czerwony emaliowany garnek w białe kropki, tara do prania na sznurkach, pasiaste skarpety na łapach, sznurek do
# snopków z kokardą i kłosami, zielone kalosze z łatą.
P1 = {"a": "C8372D", "ad": "9A2A22", "aj": "E4594A", "w": "F2EEE6", "wd": "B9B4A8", "c": "2A2E34",
      "b": "9A6A3C", "bd": "6E4A26", "bj": "BE8C56", "m": "AEB8C2", "md": "7E8892", "mj": "D2DAE2",
      "l": "D8B46A", "ld": "A88440", "y": "E8C050", "k": "EADFC4", "kd": "C2B490", "kj": "F6EEDC",
      "r": "C8473A", "rd": "9A3028", "g": "4E6B3A", "gd": "36502A", "gj": "6E8C54", "bl": "6A4A2C",
      "p": "6E9AC8", "o": "A8623A", "u": "F0A6B4"}
W1 = zestaw_woj("las_woj1", "Podwórkowy Rycerz", "podworkowy", 1, P1)


def woj1_helm():
    S = "Helm"
    N = Naczynie(S, [(3.06, 1.035), (3.11, 1.035), (3.14, 1.0), (3.45, 0.99), (3.66, 0.975), (3.72, 0.91)])
    cz = [N.bryla("a", "aj", tony=[{"y": [2.9, 3.125], "ton": "w"}])]
    for i, (kat, y) in enumerate(((270, 3.3), (240, 3.52), (300, 3.52), (215, 3.3), (325, 3.3), (180, 3.5), (0, 3.5),
                                  (150, 3.3), (30, 3.3), (90, 3.3), (120, 3.52), (60, 3.52))):
        cz.append(kropka(S, N.punkt(kat, y, -0.045), 0.1, "w", segm=8, n=5))
    for kat, y in ((255, 3.42), (20, 3.62), (165, 3.62)):                     # odpryski emalii
        cz.append(kula(S, N.punkt(kat, y, -0.03), 0.07, "wd", skala=(1.0, 0.7, 1.0), segm=6, n=4))
    cz += ucha(S, "ad", y=3.22)
    q = N.punkt(292, 3.08, 0.02)                                              # sznurek
    cz.append(loft(S, [q, (q[0] + 0.03, 2.86, q[2] + 0.03), (q[0] - 0.02, 2.66, q[2] + 0.02)], 0.018, 0.018, "l",
                   segm=5, kopula=0.5, ile=5, bez_decymacji=True))
    return W1.rzecz("helm", "Garnek po Zupie", "Soup Pot Helm", {S: _s("Head", 4200)}, cz, uszy=W1.uszy, **HAT_KW)


def woj1_klata():
    S = "Klata"
    K = SZ.Kirys(S, "k", "kj", rabek="kd", kolnierz="kd", n=3.6)             # lniana koszula pod tarą
    cz = [K.bryla()]
    W = 0.05
    cz.append(loft(S, [K.punkt(-0.4, 1.38, 0.012), K.punkt(0.0, 1.38, 0.012), K.punkt(0.4, 1.38, 0.012)], 0.3, 0.02,
                   "md", n=6.0, segm=8, szer=(0, 1, 0), kopula=0.2, ile=5))                              # blacha
    for i in range(8):                                                        # karby tary
        y = 1.14 + 0.07 * i
        cz.append(loft(S, [K.punkt(-0.38, y, 0.035), K.punkt(0.0, y, 0.035), K.punkt(0.38, y, 0.035)], 0.026, 0.028,
                       "mj" if i % 2 else "m", segm=6, szer=(0, 1, 0), kopula=0.4, ile=5, bez_decymacji=True))
    for x in (-0.44, 0.44):                                                   # rama
        cz.append(loft(S, [K.punkt(x, 1.76, W), K.punkt(x, 1.4, W), K.punkt(x, 0.98, W)], 0.05, 0.045, "b", n=4.0,
                       segm=8, kopula=0.3, ile=5, tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))
    for y in (1.7, 1.06):
        cz.append(loft(S, [K.punkt(-0.44, y, W), K.punkt(0.0, y, W), K.punkt(0.44, y, W)], 0.05, 0.045, "b", n=4.0,
                       segm=8, szer=(0, 1, 0), kopula=0.3, ile=5, tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))
    cz.append(K.guz(S, 0.2, 1.28, 0.07, "o", plaski=0.4, segm=6, n=4, wys=0.045))                       # rdza
    for zn in (1, -1):                                                        # sznurki przez ramiona, na plecach w X
        cz.append(K.zyla(S, [(0.44 * zn, 1.74), (0.5 * zn, 1.86)], "l", s0=0.03, grub=0.02, wys=0.02))
        cz.append(K.zyla(S, [(0.5 * zn, 1.86), (0.0, 1.38), (-0.5 * zn, 1.0)], "l", s0=0.03, grub=0.02, tyl=True))
        cz.append(kropka(S, K.punkt(0.44 * zn, 1.76, 0.1), 0.05, "ld"))
    return W1.rzecz("klata", "Napierśnik z Tary", "Washboard Breastplate", {S: _s("UpperTorso", 3600)}, cz,
                    zakrywa=["UpperTorso"])


def woj1_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "r", mankiet="r", mankiet_cien="rd", pasy=True)
    cz[0]["tony"].insert(0, {"y": [0.87, 0.915], "ton": "r"})
    cz.append(kula(S, SZ.na_dloni(0.05, 0.0, -0.025), 0.085, "p", skala=(1.0, 1.0, 0.4), segm=6, n=4))   # łata
    cz.append(kropka(S, SZ.na_dloni(-0.13, -0.12, -0.02), 0.035, "c"))                                   # dziura
    return W1.rzecz("rekawice", "Rękawice z Dziurawych Skarpet", "Holey Sock Gloves",
                    {S: _s("LeftHand", 1100, para="x")}, cz, zakrywa=SZ.DLONIE_ZAKRYWA)


def woj1_pas():
    S = "Pas"
    P = SZ.Pas(S, "l", brzeg="ld")
    cz = [P.bryla(tony=[{"kat": [k, k + 8], "ton": "ld"} for k in range(0, 360, 20)])]
    q = P.przod(0.03)
    for zn in (1, -1):                                                        # kokarda
        cz.append(kula(S, (q[0] + 0.17 * zn, q[1] + 0.02, q[2]), 0.13, "l", skala=(1.0, 0.6, 0.35), rot=(0, 0, 18 * zn),
                       segm=8, n=5, tony=[{"ny": [-1.0, -0.3], "ton": "ld"}]))
        cz.append(loft(S, [q, (q[0] + 0.07 * zn, q[1] - 0.16, q[2] + 0.02), (q[0] + 0.11 * zn, q[1] - 0.3, q[2] + 0.01)],
                       0.025, 0.022, "l", segm=5, kopula=0.5, ile=5, bez_decymacji=True))
    cz.append(kropka(S, (q[0], q[1], q[2] + 0.02), 0.06, "ld", segm=8, n=5))
    p = P.punkt(-0.52, wys=0.03, y=0.86)                                      # kłosy
    for k in range(3):
        cz.append(SZ.lisc(S, p, (p[0] - 0.08 + 0.08 * k, p[1] + 0.3 - 0.03 * abs(k - 1), p[2] + 0.07), 0.07, "y",
                          grub=0.03, tony=[{"t": [0.0, 0.3], "ton": "ld"}]))
    return W1.rzecz("pas", "Sznurek do Snopków", "Sheaf Twine Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def woj1_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "g", "gj", "c", mankiet="gd")
    cz.append(kula(SG, (BX + 0.03, 0.36, 0.27), 0.075, "r", skala=(1.0, 1.0, 0.35), segm=6, n=4))        # łata
    cz += SZ.stopa(SS, "g", "gj", "c", rodzaj="but", podeszwa="bl")
    for dx, z in ((0.17, 0.52), (-0.2, 0.2)):                                 # błoto
        cz.append(kula(SS, (BX + dx, 0.2, z), 0.075, "bl", skala=(1.0, 0.5, 1.1), segm=6, n=4))
    return W1.rzecz("buty", "Kalosze Dziadka", "Grandpa's Wellies",
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def woj1():
    return W1.zestaw("Wojownik, Las", [woj1_helm(), woj1_klata(), woj1_rekawice(), woj1_pas(), woj1_buty()])


# =========================================================================== WOJOWNIK 2 — targowy
# Durszlak z uszami i skórzanym paskiem pod brodą, kolczuga z kolorowych kapsli, rękawice ogrodnika z kiełkiem,
# pas z uprzęży z mosiężnymi kółkami i dzwoneczkiem, drewniane trepy z podkową.
P2 = {"a": "98A2AE", "ad": "6C7682", "aj": "C0CAD4", "c": "2A2E34", "b": "9A5E34", "bd": "6C3E20", "bj": "BC7E4C",
      "z": "D8A93A", "zd": "A87C20", "zj": "F2CF6A", "t": "3E4450", "td": "2A2E38", "tj": "565E6C",
      "r": "D8453A", "n": "3F74C8", "g": "3F9A4A", "y": "F0C23A", "k": "D9CDAE", "kd": "B0A482", "kj": "ECE3CB",
      "h": "5E8A3E", "hd": "426A2A", "hj": "7EC850", "bl": "7A5A3A", "u": "F0A6B4"}
W2 = zestaw_woj("las_woj2", "Targowy Rycerz", "targowy", 2, P2)


def woj2_helm():
    S = "Helm"
    cz = SZ.sklepienie(S, "a", "aj", rant="ad", wys=3.74)
    cz.append(kula(S, (0, 3.09, -0.02), 1.0, "a", skala=(1.3, 0.05, 1.17), segm=28, n=6,
                   tony=[{"ny": [-1.0, -0.2], "ton": "ad"}, {"ny": [0.6, 1.0], "ton": "aj"}]))          # rant durszlaka
    for t, kat0, krok in ((0.2, 0, 24), (0.42, 12, 30), (0.63, 0, 36), (0.82, 18, 60)):                 # dziurki
        for kat in range(kat0, 360, krok):
            cz.append(kropka(S, SZ.kopula_pkt(kat, t, -0.012, wys=3.74), 0.035, "c", segm=5, n=3))
    cz.append(loft(S, [(0, 3.7, -0.02), (0, 3.8, -0.02)], 0.42, 0.38, "ad", n=2.4, segm=20,
                   konce=("plaski", "plaski"), tony=[{"ny": [0.5, 1.0], "ton": "a"}]))                  # stopka na czubku
    cz += ucha(S, "ad", y=3.12, x0=1.25, x1=1.5, pol=0.2, r=0.04)
    cz.append(pasek_brody(S, "b", bok=1.19, r=0.035))
    cz.append(kula(S, (0.8, 1.9, 0.78), 0.05, "z", skala=(1.0, 1.0, 0.5), segm=6, n=4))                 # sprzączka paska
    return W2.rzecz("helm", "Durszlak Bojowy", "Battle Colander", {S: _s("Head", 4600)}, cz, uszy=W2.uszy, **HAT_KW)


def woj2_klata():
    S = "Klata"
    K = SZ.Kirys(S, "t", "tj", rabek="td", kolnierz="td", n=3.6)             # ciemne kółka kolczugi
    cz = [K.bryla()]
    kol = ("r", "n", "g", "y")
    for t_, tyl in enumerate((False, True)):
        for j, y in enumerate((1.74, 1.56, 1.38, 1.2, 1.03)):
            for i, x in enumerate((-0.58, -0.29, 0.0, 0.29, 0.58)):
                cz.append(K.guz(S, x, y, 0.088, kol[(i + 2 * j + j // 2 + t_) % 4], tyl=tyl, plaski=0.38, segm=8, n=4,
                                wys=0.005))
    return W2.rzecz("klata", "Kolczuga z Kapsli", "Bottle Cap Mail", {S: _s("UpperTorso", 5200)}, cz,
                    zakrywa=["UpperTorso"])


def woj2_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "k", "kj", "kd", mankiet="h", mankiet_cien="hd", pasy=False)
    for dx, dy, r in ((-0.1, -0.08, 0.07), (0.12, 0.02, 0.055), (0.0, -0.2, 0.05)):                     # ziemia
        cz.append(kula(S, SZ.na_dloni(dx, dy, -0.03), r, "bl", skala=(1.0, 0.8, 0.55), segm=6, n=4))
    q = (RX + 0.3, 1.07, 0.0)                                                 # kiełek zza mankietu
    cz.append(loft(S, [q, (q[0] + 0.05, 1.22, 0.0)], 0.018, 0.018, "h", segm=5, kopula=0.5, bez_decymacji=True))
    for zn in (1, -1):
        cz.append(SZ.lisc(S, (q[0] + 0.05, 1.22, 0.0), (q[0] + 0.07, 1.32, 0.1 * zn), 0.07, "hj", grub=0.02))
    return W2.rzecz("rekawice", "Rękawice Ogrodnika", "Gardener Gloves", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def woj2_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    q = P.przod(0.02)                                                         # sprzączka
    cz.append(kula(S, q, 0.125, "z", skala=(1.1, 1.0, 0.3), segm=4, n=4, rot=(0, 0, 45),
                   tony=[{"ny": [-1.0, -0.3], "ton": "zd"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.025), 0.07, "b", skala=(1.1, 1.0, 0.3), segm=4, n=4, rot=(0, 0, 45)))
    for x in (-0.52, 0.52):                                                   # mosiężne kółka
        cz.append(SZ.luk_plaski(S, P.punkt(x, wys=0.035, y=0.73), 0.08, 0, 350, 0.03, "z", grub=0.02, ostre=False))
    p = P.punkt(0.3, wys=0.05, y=0.66)                                        # dzwoneczek
    cz.append(loft(S, [p, (p[0], 0.56, p[2])], 0.014, 0.014, "zd", segm=4, kopula=0.5, bez_decymacji=True))
    cz.append(kula(S, (p[0], 0.5, p[2]), 0.07, "z", skala=(1.0, 1.1, 1.0), segm=8, n=5, tony=[{"ny": [0.3, 1.0], "ton": "zj"}]))
    cz.append(kropka(S, (p[0], 0.42, p[2]), 0.025, "zd"))
    return W2.rzecz("pas", "Pas z Uprzęży", "Harness Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def podkowa(SS, ton, r=0.14, y=0.268, z=0.47):
    pts = [(BX + r * math.cos(math.radians(k)), y - 0.035 * (1 - abs(math.sin(math.radians(k)))) ** 2,
            z + r * math.sin(math.radians(k))) for k in range(-40, 221, 26)]
    return loft(SS, pts, 0.022, 0.045, ton, n=3.0, segm=6, szer=(0, 1, 0), kopula=0.4, bez_decymacji=True)


def woj2_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "b", "bj", "c", rodzaj="but", podeszwa="bd")
    cz.append(podkowa(SS, "a"))
    for k in (0, 60, 120, 180):                                               # hufnale
        cz.append(kropka(SS, (BX + 0.14 * math.cos(math.radians(k)), 0.285, 0.47 + 0.14 * math.sin(math.radians(k))), 0.022,
                         "ad", segm=5, n=3))
    return W2.rzecz("buty", "Trepy z Podkową", "Horseshoe Clogs", {SS: _s("LeftFoot", 1200, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def woj2():
    return W2.zestaw("Wojownik, Las", [woj2_helm(), woj2_klata(), woj2_rekawice(), woj2_pas(), woj2_buty()])


# =========================================================================== WOJOWNIK 3 — kuchenny
# Blaszany kubeł z otworami i pałąkiem pod brodą, dwie patelnie związane sznurem, dziergane mitenki z łańcuchem,
# łańcuch od studni z wiaderkiem, puchate kapcie z blachą.
P3 = {"a": "8E98A4", "ad": "646E7A", "aj": "B6C0CA", "c": "2A2E34", "b": "8A5A30", "bd": "5E3A1E",
      "p": "3E3E44", "pd": "28282C", "pj": "5C5C64", "o": "E08A3A", "od": "B4641E", "oj": "F4AA5E", "r": "A8562E",
      "t": "8E7A5A", "td": "6A5A40", "tj": "A8946E", "l": "C8A46A", "ld": "9A7A44",
      "f": "E6C88C", "fd": "B89A5E", "fj": "F6E2B0", "m": "7A5E48", "md": "54402E", "u": "F0A6B4"}
W3 = zestaw_woj("las_woj3", "Kuchenny Rycerz", "kuchenny", 3, P3, wiersze=((455, 965), (965, 1475)))


def woj3_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki=None, plyty=0)
    N = Naczynie(S, [(3.06, 1.0), (3.3, 0.975), (3.6, 0.93), (3.8, 0.9), (3.86, 0.83)])
    cz.append(N.bryla("a", "aj", tony=[{"y": [3.1, 3.18], "ton": "ad"}, {"y": [3.62, 3.7], "ton": "ad"}]))
    for kat in (257.5, 282.5):                                                # otwory kubła nad oczami kota
        cz.append(kula(S, N.punkt(kat, 3.4, -0.06), 0.13, "c", segm=10, n=6))
    cz.append(kula(S, N.punkt(200, 3.5, -0.03), 0.08, "ad", skala=(1.0, 0.7, 1.0), segm=6, n=4))        # wgniecenie
    cz.append(pasek_brody(S, "ad", bok=1.22, r=0.03))
    cz.append(loft(S, [(-0.16, 1.75, 0.87), (0.16, 1.75, 0.87)], 0.05, 0.05, "b", segm=8, szer=(0, 1, 0), kopula=0.5,
                   bez_decymacji=True))                                       # drewniany uchwyt pałąka
    return W3.rzecz("helm", "Kask z Kubła", "Bucket Helm", {S: _s("Head", 4600)}, cz, uszy=W3.uszy,
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def woj3_klata():
    S = "Klata"
    K = SZ.Kirys(S, "t", "tj", rabek="td", kolnierz="td", n=3.6)             # zgrzebna koszula
    cz = [K.bryla()]
    for zn in (1, -1):                                                        # patelnie z przodu
        p = K.punkt(0.37 * zn, 1.42, 0.03)
        cz.append(kula(S, p, 0.33, "p", skala=(1.0, 1.0, 0.24), segm=14, n=6, tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
        cz.append(kula(S, (p[0], p[1], p[2] + 0.055), 0.25, "pd", skala=(1.0, 1.0, 0.12), segm=12, n=4))
        cz.append(kula(S, (p[0] + 0.08 * zn, p[1] - 0.06, p[2] + 0.075), 0.07, "r", skala=(1.0, 0.8, 0.2), segm=6, n=4))
        cz.append(loft(S, [K.punkt(0.55 * zn, 1.66, 0.05), K.punkt(0.68 * zn, 1.85, 0.05)], 0.045, 0.035, "pd", segm=6,
                       kopula=0.5, bez_decymacji=True))                       # rączka
    p = K.punkt(0.0, 1.4, 0.03, True)                                         # patelnia na plecach
    cz.append(kula(S, p, 0.44, "p", skala=(1.0, 1.0, 0.2), segm=16, n=6, tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    cz.append(kula(S, (p[0], p[1], p[2] - 0.05), 0.34, "pd", skala=(1.0, 1.0, 0.1), segm=12, n=4))
    cz.append(loft(S, [K.punkt(0.0, 1.8, 0.05, True), K.punkt(0.0, 1.9, 0.05, True)], 0.05, 0.035, "pd", segm=6,
                   kopula=0.5, bez_decymacji=True))
    for y in (1.34, 1.42):                                                    # sznur dookoła
        a, b = K.przekroj(y)
        cz.append(loft(S, [(0, y - 0.025, 0), (0, y + 0.025, 0)], a + 0.105, b + 0.105, "l", n=3.6, segm=28,
                       konce=("plaski", "plaski"), tony=[{"kat": [k, k + 7], "ton": "ld"} for k in range(0, 360, 18)]))
    cz.append(kropka(S, K.punkt(0.0, 1.38, 0.13), 0.06, "ld", segm=8, n=5))
    return W3.rzecz("klata", "Napierśnik z Patelni", "Frying Pan Breastplate", {S: _s("UpperTorso", 3800)}, cz,
                    zakrywa=["UpperTorso"])


def woj3_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "o", "oj", "od", mankiet="od", mankiet_cien="c", pasy=False)
    cz[0]["tony"] = [{"kat": [k, k + 12], "ton": "oj"} for k in range(0, 360, 36)] + cz[0]["tony"]       # ściągacz
    cz.append(loft(S, [SZ.na_dloni(-0.18, -0.04, 0.0), SZ.na_dloni(0.18, -0.04, 0.0)], 0.07, 0.03, "a", n=4.0, segm=8,
                   szer=(0, 1, 0), kopula=0.3, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))                  # blaszka
    for dx in (-0.11, 0.0, 0.11):                                             # ogniwa łańcucha
        cz.append(kula(S, SZ.na_dloni(dx, 0.11, 0.0), 0.05, "ad", skala=(1.0, 0.75, 0.5), segm=6, n=4))
    return W3.rzecz("rekawice", "Mitenki z Łańcucha", "Chain Mittens", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def woj3_pas():
    S = "Pas"
    P = SZ.Pas(S, "m", brzeg="md")
    cz = [P.bryla(tony=[{"kat": [k, k + 10], "ton": "md"} for k in range(0, 360, 20)])]
    q = P.przod(0.05)                                                         # wiaderko-kłódka
    cz.append(loft(S, [(q[0], P.y0, q[2]), (q[0], 0.58, q[2])], 0.02, 0.02, "md", segm=5, kopula=0.5, bez_decymacji=True))
    cz.append(walec(S, (q[0], 0.42, q[2]), 0.085, 0.13, "a", tony=[{"y": [0.52, 0.56], "ton": "ad"}], segm=10))
    cz.append(SZ.luk_plaski(S, (q[0], 0.55, q[2]), 0.075, 0, 180, 0.02, "ad", grub=0.014, ostre=False))
    return W3.rzecz("pas", "Pas z Łańcucha Studni", "Well Chain Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def woj3_buty():
    SS = "But_Stopa"
    cz = SZ.stopa(SS, "f", "fj", "c", rodzaj="but", podeszwa="fd")
    cz[0]["tony"] += [{"t": [0.42, 0.64], "ton": "a"}, {"t": [0.51, 0.55], "ton": "aj"}]                  # blacha
    for zn in (1, -1):                                                        # sznurek na krzyż
        cz.append(loft(SS, [(BX - 0.22 * zn, 0.21, 0.2), (BX, 0.275, 0.33), (BX + 0.22 * zn, 0.21, 0.46)], 0.015, 0.015,
                       "l", segm=4, kopula=0.5, ile=5, bez_decymacji=True))
    for dx, z in ((-0.2, 0.66), (0.0, 0.76), (0.2, 0.66), (-0.27, -0.1), (0.27, -0.1)):                  # puch
        cz.append(kula(SS, (BX + dx, 0.2, z), 0.08, "fj", skala=(1.0, 0.8, 1.0), segm=6, n=4))
    return W3.rzecz("buty", "Kapcie Pancerne", "Armored Slippers", {SS: _s("LeftFoot", 1200, para="x")}, cz,
                    zakrywa=STOPY_ZAKRYWA, glowna=SS)


def woj3():
    return W3.zestaw("Wojownik, Las", [woj3_helm(), woj3_klata(), woj3_rekawice(), woj3_pas(), woj3_buty()])


# =========================================================================== WOJOWNIK 4 — mleczarz
# Bańka na mleko z uszami i szczeliną, pikowana przeszywanica z łatek z guzikami, białe rękawice szermiercze
# z serduszkiem, pas z patelnią zamiast klamry, białe gumowce z niebieskim brzegiem.
P4 = {"a": "9CA6B2", "ad": "707A86", "aj": "C4CED8", "c": "2A2E34",
      "q1": "E8A0B0", "q2": "F0D080", "q3": "9CC8A0", "q4": "A0B8E0", "q5": "E8B890", "q6": "C8A0D8",
      "b": "8A5A30", "bd": "5E3A1E", "bj": "AC7A48", "kd": "7A6A5A", "r": "D8453A", "n": "3F74C8", "nd": "2C4E8E",
      "g": "3F9A4A", "w": "F4F4F0", "wd": "C8CCD0", "wj": "FFFFFF", "p": "3E3E44", "pd": "28282C", "pj": "5C5C64",
      "u": "F0A6B4"}
W4 = zestaw_woj("las_woj4", "Mleczarz", "mleczarz", 4, P4)


def woj4_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki=None, plyty=0)
    N = Naczynie(S, [(3.06, 1.0), (3.42, 1.0), (3.6, 0.94), (3.78, 0.68), (3.85, 0.57), (3.98, 0.57), (4.0, 0.63),
                     (4.07, 0.63)])
    cz.append(N.bryla("a", "aj", kopula=0.06,
                      tony=[{"y": [3.06, 3.12], "ton": "ad"}, {"y": [3.4, 3.45], "ton": "ad"},
                            {"y": [3.2, 3.31], "kat": [236, 304], "ton": "c"}]))                        # szczelina
    cz.append(kula(S, (0, 4.075, -0.02), 1.0, "c", skala=(0.58, 0.02, 0.52), segm=16, n=4))             # wlew
    cz += obie(loft(S, [(0.98, 3.66, 0.0), (1.3, 3.7, 0.0), (1.33, 3.5, 0.0), (1.14, 3.42, 0.0)], 0.045, 0.045, "ad",
                    segm=6, szer=(0, 0, 1), kopula=0.5, ile=9, bez_decymacji=True))                     # ucha bańki
    return W4.rzecz("helm", "Hełm z Bańki na Mleko", "Milk Can Helm", {S: _s("Head", 4800)}, cz, uszy=W4.uszy,
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def woj4_klata():
    S = "Klata"
    kol = ("q1", "q2", "q3", "q4", "q5", "q6")
    ys = (0.99, 1.2, 1.41, 1.62, 1.84)
    laty = [{"y": [ys[j], ys[j + 1]], "kat": [i * 45, i * 45 + 45], "ton": kol[(i * 5 + j * 2 + (i * j) % 3) % 6]}
            for j in range(4) for i in range(8)]
    K = SZ.Kirys(S, "q2", "q2", rabek="b", kolnierz="b", n=3.2, tony=laty)
    cz = [K.bryla()]
    for tyl in (False, True):                                                 # szwy pikowania
        for y in ys[1:4]:
            cz.append(K.zyla(S, [(-0.8, y), (-0.4, y), (0.0, y), (0.4, y), (0.8, y)], "kd", s0=0.012, grub=0.012, tyl=tyl))
        for x in (-0.42, 0.42):
            cz.append(K.zyla(S, [(x, 1.82), (x, 1.4), (x, 1.0)], "kd", s0=0.012, grub=0.012, tyl=tyl))
    cz.append(K.zyla(S, [(0.07, 1.84), (0.07, 1.4), (0.07, 0.99)], "b", s0=0.02, grub=0.014))           # zapięcie
    for y, ton in ((1.72, "r"), (1.51, "n"), (1.3, "g"), (1.09, "n")):                                  # guziki
        cz.append(K.guz(S, 0.0, y, 0.06, ton, plaski=0.45, segm=8, n=4, wys=0.012))
    return W4.rzecz("klata", "Przeszywanica Babci", "Grandma's Gambeson", {S: _s("UpperTorso", 3600)}, cz,
                    zakrywa=["UpperTorso"])


def woj4_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "wj", "wd", mankiet="w", mankiet_cien="wd", rozchyl=0.4, pasy=False)
    for zn in (1, -1):                                                        # serduszko
        cz.append(kula(S, SZ.na_dloni(0.04 * zn, 0.02, -0.012), 0.055, "r", skala=(1.0, 1.0, 0.5), segm=8, n=4))
    cz.append(stozek(S, SZ.na_dloni(0.0, 0.0, -0.005), SZ.na_dloni(0.0, -0.11, 0.0), 0.075, "r", segm=6))
    return W4.rzecz("rekawice", "Rękawice Szermiercze", "Fencing Gloves", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def woj4_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    q = P.przod(0.03)                                                         # patelnia zamiast klamry
    cz.append(kula(S, q, 0.175, "p", skala=(1.0, 1.0, 0.3), segm=14, n=6, tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    cz.append(kula(S, (q[0], q[1], q[2] + 0.035), 0.125, "pd", skala=(1.0, 1.0, 0.18), segm=12, n=4))
    e = P.punkt(0.52, wys=0.045)
    cz.append(loft(S, [(q[0] + 0.15, q[1], q[2] + 0.015), (0.36, q[1], (q[2] + e[2]) / 2 + 0.02), e], 0.04, 0.03, "pd",
                   segm=6, szer=(0, 1, 0), kopula=0.5, ile=5, bez_decymacji=True))                      # rączka
    for k in range(3):                                                        # dziurki paska
        cz.append(kropka(S, P.punkt(-0.3 - 0.13 * k, wys=0.0), 0.022, "bd", segm=5, n=3))
    return W4.rzecz("pas", "Pas z Klamrą Patelni", "Pan Buckle Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def woj4_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "w", "wj", "c", mankiet="n")
    cz += SZ.stopa(SS, "w", "wj", "c", rodzaj="but", podeszwa="n")
    cz.append(kula(SS, (BX - 0.1, 0.245, 0.5), 0.07, "wj", skala=(1.0, 0.4, 1.3), segm=6, n=4))          # kropla mleka
    return W4.rzecz("buty", "Buty Mleczarza", "Milkman Boots",
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def woj4():
    return W4.zestaw("Wojownik, Las", [woj4_helm(), woj4_klata(), woj4_rekawice(), woj4_pas(), woj4_buty()])


# =========================================================================== WOJOWNIK 5 — giermek
# Stalowy hełm z nitami, grzebieniem i niebieskim piórem, kirys na niebieskiej tunice ze skórzanymi paskami,
# skórzane rękawice z blachą, pas ze złotą klamrą i sakiewką, buty ze stalowym noskiem.
P5 = {"a": "8C96A2", "ad": "626C78", "aj": "B4BEC8", "c": "2A2E34", "n": "3F6FC0", "nd": "2C4E8E", "nj": "6A94DA",
      "b": "8A5630", "bd": "5E3A1F", "bj": "AC7444", "z": "E0B040", "zd": "A87C20", "zj": "F6D878",
      "s": "8A7A5A", "sd": "6A5C40", "sj": "A8987A", "u": "F0A6B4"}
W5 = zestaw_woj("las_woj5", "Giermek", "giermek", 5, P5)


def woj5_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "a", "aj", "c", rant="ad", policzki="ad", plyty=0)
    cz += SZ.sklepienie(S, "a", "aj", rant="ad")
    grz = [SZ.kopula_pkt(270, t, 0.012) for t in (0.04, 0.3, 0.6, 0.85, 1.0)] + \
          [SZ.kopula_pkt(90, t, 0.012) for t in (0.85, 0.6, 0.3, 0.04)]
    cz.append(loft(S, grz, 0.075, 0.022, "ad", n=3.0, segm=6, kopula=0.4, ile=17, bez_decymacji=True))   # grzebień
    for kat in (215, 235, 255, 285, 305, 325, 0, 180, 40, 140):               # nity przy okapie
        cz.append(kropka(S, SZ.kopula_pkt(kat, 0.035, 0.0), 0.04, "z", segm=6, n=4))
    for t in (0.35, 0.7):
        cz.append(kropka(S, SZ.kopula_pkt(270, t, 0.03), 0.035, "z", segm=6, n=4))
    q = (0.0, 3.7, -0.12)                                                     # pióro
    cz.append(kropka(S, q, 0.06, "z", segm=8, n=5))
    cz.append(loft(S, [q, (0.03, 4.05, -0.3), (0.08, 4.3, -0.62), (0.1, 4.32, -0.9)], [0.06, 0.2, 0.17, 0.03],
                   [0.03, 0.04, 0.035, 0.015], "n", segm=8, konce=("kopula", "szpic"), kopula=0.5, ile=9,
                   tony=[{"kat": [60, 120], "ton": "nj"}, {"kat": [240, 300], "ton": "nd"}]))
    return W5.rzecz("helm", "Hełm Giermka", "Squire Helm", {S: _s("Head", 4600)}, cz, uszy=W5.uszy,
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def woj5_klata():
    S, SN = "Klata", "Naramiennik"
    faldy = [{"y": [0.78, 1.1], "ton": "n"}] + [{"y": [0.78, 1.1], "kat": [k, k + 12], "ton": "nd"}
                                                for k in range(6, 360, 30)]
    K = SZ.Kirys(S, "a", "aj", rabek=None, kolnierz="n", n=3.6, tony=faldy)
    cz = [K.bryla()]
    for tyl in (False, True):
        cz.append(K.zyla(S, [(-0.8, 1.13), (-0.4, 1.13), (0.0, 1.13), (0.4, 1.13), (0.8, 1.13)], "ad", s0=0.025, grub=0.02,
                         tyl=tyl, wys=0.008))                                 # dolna krawędź blachy
    cz.append(K.zyla(S, [(0.0, 1.8), (0.0, 1.45), (0.0, 1.16)], "aj", s0=0.022, grub=0.02, wys=0.006))  # grań
    for zn in (1, -1):
        cz.append(K.zyla(S, [(0.5 * zn, 1.86), (0.5 * zn, 1.58)], "b", s0=0.065, grub=0.02, wys=0.01))  # paski
        cz.append(K.zyla(S, [(0.5 * zn, 1.86), (0.5 * zn, 1.58)], "b", s0=0.065, grub=0.02, wys=0.01, tyl=True))
        cz.append(K.guz(S, 0.5 * zn, 1.6, 0.055, "z", plaski=0.45, segm=4, n=4, wys=0.02))              # sprzączka
        cz.append(K.guz(S, 0.3 * zn, 1.22, 0.035, "z", plaski=0.5, segm=6, n=4))                        # nit
        for y in (1.42, 1.26):                                                # paski boczne
            cz.append(K.zyla(S, [(0.6 * zn, y), (0.8 * zn, y)], "b", s0=0.035, grub=0.018, wys=0.008))
    cz += SZ.naramiennik(SN, "n", "nj", rant="nd", spod="c", skala=0.9)
    return W5.rzecz("klata", "Kirys Giermka", "Squire Cuirass",
                    {S: _s("UpperTorso", 3400), SN: _s("LeftUpperArm", 800, para="y180")}, cz,
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def woj5_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="bj", mankiet_cien="bd", pasy=False)
    cz.append(loft(S, [SZ.na_dloni(-0.17, 0.0, 0.0), SZ.na_dloni(0.17, 0.0, 0.0)], 0.11, 0.03, "a", n=5.0, segm=8,
                   szer=(0, 1, 0), kopula=0.25, tony=[{"ny": [0.5, 1.0], "ton": "aj"}]))                 # blacha
    for dx in (-0.12, 0.12):
        for dy in (-0.07, 0.07):
            cz.append(kropka(S, SZ.na_dloni(dx, dy, 0.028), 0.025, "z", segm=5, n=3))
    return W5.rzecz("rekawice", "Rękawice Giermka", "Squire Gloves", {S: _s("LeftHand", 1100, para="x")}, cz,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def woj5_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    zf = P.przod(0.02)[2]                                                     # złota klamra
    cz.append(loft(S, [(0, P.y0 - 0.015, zf), (0, P.y1 + 0.015, zf)], 0.125, 0.03, "z", n=5.0, segm=8, kopula=0.2,
                   tony=[{"ny": [-1.0, -0.3], "ton": "zd"}, {"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(loft(S, [(0, P.y0 + 0.04, zf + 0.012), (0, P.y1 - 0.04, zf + 0.012)], 0.07, 0.03, "b", n=5.0, segm=8,
                   kopula=0.2))
    cz.append(loft(S, [(-0.02, P.ys, zf + 0.045), (0.12, P.ys, zf + 0.04)], 0.018, 0.018, "zj", segm=5, szer=(0, 1, 0),
                   kopula=0.5, bez_decymacji=True))
    for x in (-0.62, -0.42, -0.24):                                           # nity
        cz.append(kropka(S, P.punkt(x, wys=0.0), 0.024, "z", segm=5, n=3))
    q = P.punkt(0.55, wys=0.09, y=0.6)                                        # sakiewka
    cz.append(kula(S, q, 0.13, "s", skala=(1.0, 1.05, 0.75), segm=10, n=6, tony=[{"ny": [0.4, 1.0], "ton": "sj"}]))
    cz.append(kula(S, (q[0], q[1] + 0.07, q[2] + 0.02), 0.12, "sd", skala=(1.05, 0.5, 0.8), segm=8, n=5))
    cz.append(kropka(S, (q[0], q[1] + 0.03, q[2] + 0.1), 0.025, "z", segm=5, n=3))
    return W5.rzecz("pas", "Pas Giermka", "Squire Belt", {S: _s("LowerTorso", 1700)}, cz,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def woj5_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="bj")
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", nosek="a", podeszwa="c")
    cz.append(loft(SS, [(BX - 0.3, 0.19, 0.1), (BX, 0.268, 0.12), (BX + 0.3, 0.19, 0.1)], 0.05, 0.02, "bd", n=3.0,
                   segm=6, szer=(0, 0, 1), kopula=0.4, ile=5, bez_decymacji=True))                      # pasek
    cz.append(kula(SS, (BX + 0.2, 0.25, 0.11), 0.055, "z", skala=(1.0, 0.5, 1.0), segm=4, n=4, rot=(0, 45, 0)))
    return W5.rzecz("buty", "Trzewiki Giermka", "Squire Boots",
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def woj5():
    return W5.zestaw("Wojownik, Las", [woj5_helm(), woj5_klata(), woj5_rekawice(), woj5_pas(), woj5_buty()])


# --- koniec zestawów ---
LAS_WOJ = {"las_woj1": woj1, "las_woj2": woj2, "las_woj3": woj3, "las_woj4": woj4, "las_woj5": woj5}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LAS_WOJ.items():
        zg.ZESTAWY[id_] = fn
