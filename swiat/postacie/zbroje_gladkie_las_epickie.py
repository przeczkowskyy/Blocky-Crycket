# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — sety EPICKIE Lasu (D-285, Karol 16.12.2026: „w lesie też jest jeden set legendarny, epicki itd.”;
seria po akceptacji pilota Strażnika Gaju — „tak lec”, 16.12.2026). Status: propozycja.

Ikony: assets/refs/przedmioty_las/las_epickie.jpg (Higgsfield Nano Banana 2.1, 16.12.2026; opis w
assets/refs/przedmioty_las/CZYTAJ.md): rząd 1 Zbroja Leśnego Trolla (Wojownik), rząd 2 Strój Cierniowego Wilka
(Zwiadowca), rząd 3 Szaty Leśnego Szlamu (Mag). Wspólny akcent epików Lasu: fiolet (ametysty, owijki, lamówki).
Ścieżka arkusza względna wobec PACZKA (bez ścieżek z nazwą konta w danych).
Wzór: zbroje_gladkie_las_legendy.py (pilot) i szablony zbroje_gladkie_szablony.py. Zasady kota
(swiat/postacie/EKWIPUNEK.md): twarz odsłonięta, uszy w osłonach, rękawice na dłoń, buty do kolana.

Efekty skromniejsze niż w legendach: świeci tylko mały ametyst (osobna siatka Swiec_Ametyst, sam „puls”, bez aury)
na hełmie, kirysie i pasie; rękawice i buty bez efektów (buty: pył przy biegu jak w legendach).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko las_epik_troll   (… las_epik_wilk, las_epik_szlam)
"""
import math

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, KAMERA, SZATA_PRZECHODZI, Zestaw, _pierscien, _s

loft, stozek, kula, klejnot, obie = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.obie
RX, BX = SZ.RX, SZ.BX
ARKUSZ = "../przedmioty_las/las_epickie.jpg"
NEON, NEON2 = "C27BFF", "EBD2FF"           # ametyst epików Lasu (broń: owijki i kryształy tego samego koloru)
SE = "Swiec_Ametyst"


class ZestawEpik(Zestaw):
    """Zestaw epicki: efekty tylko tam, gdzie jest świecąca siatka (puls), rzadkość „epic”."""

    def rzecz(self, rzecz, nazwa, nazwa_en, pole, siatki, czesci, zaczepy, swiec, slowa, **kw):
        id_ = self.id + "_" + rzecz
        if slowa:
            kw["efekty"] = SZ.efekty(id_, nazwa, self.nazwa, self.klasa, "epic", self.kolor, self.kolor2, zaczepy,
                                     swiec, slowa)
        return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, self.paleta, SZ.ikona(self.arkusz, pole), siatki, czesci,
                            ujecia=[{"nazwa": "czesc", "kamera": KAMERA[rzecz]}], **kw)

    def zestaw(self, opis, przedmioty):
        d = Zestaw.zestaw(self, opis, przedmioty)
        d["nazwa"] = "%s — zbroja epicka (%s)" % (self.nazwa, opis)
        d["rzadkosc"] = "epic"
        return d


def _ametyst(p, r=0.09, h=0.13, skala=(1.0, 1.25, 0.55), **kw):
    return klejnot(SE, p, r, h, "n", segm=4, skala=skala, **kw)


def _lina(S, P, ton, jasny, faza, amp=0.05, ile=56, odsun=0.03, r=0.046):
    """Skręcona lina dookoła pasa: pasmo falujące w górę i w dół po obwodzie superelipsy pasa."""
    pts = []
    for i in range(ile + 1):
        th = 2.0 * math.pi * i / ile
        c, s = math.cos(th), math.sin(th)
        x = (P.A + odsun) * math.copysign(abs(c) ** (2.0 / P.N), c)
        z = P.CZ + (P.B + odsun) * math.copysign(abs(s) ** (2.0 / P.N), s)
        pts.append((x, P.ys + amp * math.sin(9.0 * th + faza), z))
    return loft(S, pts, r, r, ton, segm=6, konce=("kopula", "kopula"), kopula=0.5, bez_decymacji=True,
                tony=[{"ny": [0.5, 1.0], "ton": jasny}])


def _kosmyki(y0, y1, ciemny, jasny, ziarno, ile=46, kat=(0, 360)):
    """Nieregularne kosmyki futra (reguły tonów: krótkie pionowe plamy w losowych miejscach, ziarno stałe)."""
    import random
    los = random.Random(ziarno)
    w = []
    for i in range(ile):
        k = los.uniform(*kat)
        y = los.uniform(y0, y1 - 0.12)
        w.append({"kat": [k, k + los.uniform(3, 7)], "y": [y, y + los.uniform(0.12, 0.3)],
                  "ton": ciemny if i % 3 else jasny})
    return w


def _sznurek(S, pts, ton, r=0.022):
    return loft(S, pts, r, r, ton, segm=6, kopula=0.6, ile=max(4, len(pts) * 2), bez_decymacji=True)


# =========================================================================== LEŚNY TROLL (Wojownik, Las, epik)
# Czaszka trolla z rogami, mchem i ametystem na futrzanym kapturze; kamienne płyty na futrze, skrzyżowane rzemienie;
# skórzane rękawice z kamiennymi kłykciami i fioletową owijką; pas z liny z zębem i kryształem; futrzane buty
# z fioletowym sznurowaniem i kamiennymi noskami. Broń: Kamienny Tasak Trolla.
PT = {"k": "E4D9BE", "kj": "F6F0DE", "kd": "B3A384",                               # kość (czaszka, rogi, ząb)
      "f": "7A5232", "fj": "A07450", "fd": "553820",                               # futro
      "s": "8D949B", "sj": "B5BBC1", "sd": "60666D",                               # kamień
      "b": "6E4A2E", "bj": "8E6640", "bd": "4A301C",                               # skóra, rzemienie
      "r": "C29C62", "rj": "E0C083", "rd": "8E6E3A",                               # lina
      "m": "6E9A3A", "mj": "94C052", "md": "4E6E2A",                               # mech
      "p": "8A4CC8", "pj": "B07CEB", "pd": "5E2E96",                               # fiolet (owijki, sznurowanie)
      "c": "24180F", "u": "F0A6B4", "n": NEON}
TR = ZestawEpik("las_epik_troll", "Leśny Troll", "wojownik", ARKUSZ, PT, NEON, NEON2, uszy="m")
SZCZYT_T = 3.84


def troll_helm():
    S = "Helm"
    cz = SZ.skorupa(S, "f", "fj", "fd", rant="fd", policzki="fj", plyty=0)              # futrzany kaptur pod czaszką
    cz[0]["tony"][0:0] = _kosmyki(2.0, 3.2, "fd", "fj", 7)                                 # kosmyki futra
    for i in range(11):                                                                 # frędzle futra u dołu kaptura
        k = math.radians(200 + 140 * i / 10.0)
        cz.append(kula(S, (math.cos(k) * 1.15, 2.02, -0.135 - math.sin(k) * 0.85), 0.1, "fj", skala=(1.0, 1.3, 1.0),
                       segm=8, n=4, tony=[{"ny": [-1.0, -0.2], "ton": "f"}]))
    cz += SZ.sklepienie(S, "k", "kj", rant="kd", wys=SZCZYT_T)                           # czaszka trolla
    # futrzane klapy po bokach twarzy (jak boki kaptura), jaśniejszy przód
    cz += obie(loft(S, [(0.97, 1.95, 0.4), (1.0, 2.45, 0.45), (0.99, 3.05, 0.52)], [0.12, 0.135, 0.12],
                    [0.24, 0.26, 0.28], "f", n=2.4, segm=12, kopula=0.4, ile=7,
                    tony=[{"kat": [240, 300], "ton": "fj"}, {"y": [1.9, 2.02], "ton": "fd"}]))
    cp = lambda x, y, w=0.0: SZ.czolo_pkt(x, y, w, szczyt=SZCZYT_T)                     # noqa: E731
    for zn in (1, -1):                                                                  # oczodoły czaszki
        cz.append(kula(S, cp(0.43 * zn, 3.36, -0.03), 0.2, "c", skala=(1.0, 0.7, 0.26), rot=(0, 0, -14 * zn),
                       segm=12, n=6))
    cz.append(kula(S, cp(0.0, 3.16, -0.02), 0.075, "c", skala=(0.8, 1.1, 0.26), segm=8, n=5))      # otwór nosowy
    for x in (-0.46, -0.28, -0.1, 0.1, 0.28, 0.46):                                        # zęby nad oczami
        p = cp(x, 3.09, -0.01)
        cz.append(stozek(S, p, (p[0], 2.99, p[2] + 0.03), 0.045, "k", tony=[{"t": [0.5, 1.0], "ton": "kj"}]))
    # ametyst na czole w kościanej oprawie
    cz.append(kula(S, cp(0.0, 3.62, -0.01), 0.2, "kd", skala=(0.8, 1.0, 0.3), segm=12, n=6))
    cz.append(_ametyst(cp(0.0, 3.62, 0.04), 0.12, 0.17))
    for kat in (222, 318):                                                                 # fioletowe ćwieki
        cz.append(kula(S, SZ.kopula_pkt(kat, 0.32, -0.01, wys=SZCZYT_T), 0.08, "p", segm=8, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    # rogi: z boków czaszki na zewnątrz i w górę, nasada ciemniejsza
    rog = [(1.06, 3.3, -0.06), (1.36, 3.36, 0.0), (1.6, 3.55, 0.08), (1.72, 3.84, 0.14), (1.68, 4.08, 0.16)]
    cz += obie(loft(S, rog, [0.17, 0.14, 0.1, 0.06, 0.018], [0.17, 0.14, 0.1, 0.06, 0.018], "k", segm=12,
                    konce=("kopula", "szpic"), kopula=0.5, ile=12, bez_decymacji=True,
                    tony=[{"t": [0.0, 0.14], "ton": "kd"}, {"ny": [0.4, 1.0], "ton": "kj"}]))
    # kępy mchu na czaszce
    for kat, t, r in ((255, 0.95, 0.15), (230, 0.72, 0.13), (300, 0.66, 0.12), (110, 0.78, 0.15), (60, 0.58, 0.13),
                      (170, 0.42, 0.12), (10, 0.42, 0.12), (90, 0.32, 0.13), (140, 0.2, 0.11), (40, 0.2, 0.11)):
        for dk, dt, f in ((0, 0, 1.0), (14, 0.06, 0.75), (-14, -0.05, 0.7), (6, -0.1, 0.6)):   # kępa z kilku kulek
            cz.append(kula(S, SZ.kopula_pkt(kat + dk, t + dt, -0.04 * f, wys=SZCZYT_T), r * f, "m",
                           skala=(1.0, 0.8, 1.0), segm=8, n=4,
                           tony=[{"ny": [0.35, 1.0], "ton": "mj"}, {"ny": [-1.0, -0.3], "ton": "md"}]))
    for zn in (1, -1):                                                                  # mech u nasady rogów
        for dy, dz in ((0.12, 0.0), (-0.1, 0.06), (0.0, -0.16)):
            cz.append(kula(S, (1.08 * zn, 3.3 + dy, -0.06 + dz), 0.11, "m", segm=8, n=4,
                           tony=[{"ny": [0.35, 1.0], "ton": "mj"}]))
    zf = cp(0.0, 3.62)[2]
    return TR.rzecz("helm", "Czaszka Leśnego Trolla", "Forest Troll Skull", (37, 114, 450, 492),
                    {S: _s("Head", 5600), SE: _s("Head", 100, NEON)}, cz,
                    {"Efekt_Iskry": (0.0, 3.62, zf + 0.15)}, {SE: {"neon": NEON, "puls": 0.6}}, "puls",
                    uszy=TR.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def troll_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "f", "fj", rabek="fd", kolnierz="fd", n=3.6,
                 tony=[{"kat": [k, k + 5], "ton": "fd"} for k in range(8, 360, 24)])     # pasma futra
    cz = [K.bryla()]
    kam = [{"ny": [0.45, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.55], "ton": "sd"}]
    for x, y, r, sk in ((-0.34, 1.57, 0.33, (1.0, 0.8)), (0.34, 1.57, 0.33, (1.0, 0.8)),
                        (-0.31, 1.2, 0.3, (1.06, 0.74)), (0.31, 1.2, 0.3, (1.06, 0.74))):  # płyty z przodu
        cz.append(K.guz(S, x, y, r, "s", plaski=0.28, skala=sk, segm=12, n=4, tony=kam))
    for x in (-0.36, 0.36):                                                              # płyty na plecach
        cz.append(K.guz(S, x, 1.42, 0.34, "s", tyl=True, plaski=0.25, skala=(1.0, 1.15), segm=12, n=4, tony=kam))
    for sc in ([(-0.46, 1.66), (-0.36, 1.59), (-0.4, 1.5)], [(0.2, 1.25), (0.3, 1.18), (0.26, 1.1)],
               [(0.42, 1.64), (0.48, 1.56)]):                                            # pęknięcia kamienia
        cz.append(K.zyla(S, sc, "sd", s0=0.018, grub=0.014, wys=0.075))
    # skrzyżowane rzemienie i ametyst w skórzanej oprawie na skrzyżowaniu
    for zn in (1, -1):
        cz.append(K.zyla(S, [(-0.66 * zn, 1.8), (-0.33 * zn, 1.57), (0.0, 1.38), (0.33 * zn, 1.18), (0.64 * zn, 1.02)],
                         "b", s0=0.05, grub=0.03, wys=0.1))
    cz.append(K.guz(S, 0.0, 1.38, 0.15, "bd", plaski=0.45, skala=(1.0, 1.2), wys=0.1,
                    tony=[{"ny": [0.5, 1.0], "ton": "bj"}]))
    cz.append(_ametyst(K.punkt(0.0, 1.38, 0.17), 0.1, 0.15))
    for x, y in ((-0.52, 1.74), (0.47, 1.32), (-0.12, 1.06), (0.56, 1.76)):             # mech na kamieniach
        for dx, dy, f in ((0, 0, 1.0), (0.08, 0.03, 0.7), (-0.07, -0.02, 0.65)):
            cz.append(K.guz(S, x + dx, y + dy, 0.1 * f, "m", plaski=0.75, wys=0.07, segm=8, n=4,
                            tony=[{"ny": [0.3, 1.0], "ton": "mj"}]))
    for tyl in (False, True):                                                            # futrzana frędzla u dołu
        for x in (-0.7, -0.42, -0.14, 0.14, 0.42, 0.7):
            cz.append(K.guz(S, x, 0.97, 0.1, "fj", tyl=tyl, plaski=0.6, skala=(1.05, 1.35), segm=8, n=4,
                            tony=[{"ny": [-1.0, -0.2], "ton": "f"}]))
    nar = SZ.naramiennik(SN, "s", "sj", rant="sd", spod="c", skala=1.1, plyty=True)
    cz += nar
    for p, r in (((0.92, 2.06, 0.12), 0.1), ((1.18, 2.03, -0.16), 0.08)):               # mech na naramienniku
        cz.append(kula(SN, p, r, "m", skala=(1.3, 0.55, 1.1), segm=8, n=4, tony=[{"ny": [0.3, 1.0], "ton": "mj"}]))
    return TR.rzecz("klata", "Zbroja Leśnego Trolla", "Forest Troll Armor", (494, 108, 922, 533),
                    {S: _s("UpperTorso", 3400), SE: _s("UpperTorso", 100, NEON),
                     SN: _s("LeftUpperArm", 1400, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.38, 0.95)}, {SE: {"neon": NEON, "puls": 0.5}}, "puls",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def troll_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "b", "bj", "bd", mankiet="fj", mankiet_cien="fd")
    for y, prz in ((0.93, 0.05), (0.865, -0.04)):                                         # fioletowa owijka
        cz.append(_pierscien(S, (RX, y, 0.0), 0.312, 0.03, "p", przechyl=prz, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    for i in range(9):                                                                     # futrzany mankiet
        k = 2.0 * math.pi * i / 9.0
        cz.append(kula(S, (RX + math.cos(k) * 0.33, 1.1, math.sin(k) * 0.33), 0.085, "fj", skala=(1.0, 0.85, 1.0),
                       segm=8, n=4, tony=[{"ny": [-1.0, -0.2], "ton": "f"}]))
    for dx in (-0.18, -0.06, 0.06, 0.18):                                                 # kamienne kłykcie
        cz.append(kula(S, (RX + dx, 0.765, 0.285), 0.07, "s", skala=(1.0, 1.0, 0.85), segm=8, n=4,
                       tony=[{"ny": [0.4, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.4], "ton": "sd"}]))
    return TR.rzecz("rekawice", "Rękawice Leśnego Trolla", "Forest Troll Gloves", (955, 122, 1273, 496),
                    {S: _s("LeftHand", 1400, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def troll_pas():
    S = "Pas"
    P = SZ.Pas(S, "r", brzeg="rd")
    cz = [P.bryla(), _lina(S, P, "r", "rj", 0.0), _lina(S, P, "rd", "r", math.pi)]
    z = P.przod(0.0)[2]
    # węzeł z dwoma końcami liny (z prawej strony przodu)
    cz.append(kula(S, (0.2, 0.79, z + 0.07), 0.1, "r", skala=(1.25, 1.0, 0.8), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "rj"}]))
    for dx, dl in ((0.12, 0.3), (0.3, 0.24)):
        cz.append(_sznurek(S, [(0.2 + dx * 0.3, 0.74, z + 0.08), (0.18 + dx, 0.6, z + 0.1),
                               (0.2 + dx, 0.79 - dl - 0.2, z + 0.1)], "r", r=0.034))
        cz.append(kula(S, (0.2 + dx, 0.79 - dl - 0.2, z + 0.1), 0.045, "rj", segm=8, n=4))
    # kieł trolla na owiniętym sznurku
    cz.append(kula(S, (-0.06, 0.75, z + 0.08), 0.065, "rd", skala=(1.0, 1.1, 0.8), segm=8, n=4))
    cz.append(stozek(S, (-0.06, 0.72, z + 0.09), (-0.01, 0.44, z + 0.14), 0.072, "k",
                     srodek=(-0.05, 0.58, z + 0.12), tony=[{"t": [0.55, 1.0], "ton": "kj"}]))
    # ametyst wiszący na sznurku (z lewej strony przodu)
    p = P.punkt(-0.42, wys=0.03)
    cz.append(_sznurek(S, [(p[0], 0.73, p[2] + 0.03), (p[0] - 0.01, 0.62, p[2] + 0.05), (p[0], 0.56, p[2] + 0.06)],
                       "rd", r=0.018))
    cz.append(_ametyst((p[0], 0.45, p[2] + 0.07), 0.075, 0.13, skala=(1.0, 1.0, 0.7)))
    return TR.rzecz("pas", "Pas Leśnego Trolla", "Forest Troll Belt", (1326, 187, 1687, 478),
                    {S: _s("LowerTorso", 2200), SE: _s("LowerTorso", 80, NEON)}, cz,
                    {"Efekt_Iskry": (p[0], 0.45, p[2] + 0.2)}, {SE: {"neon": NEON, "puls": 0.6}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def troll_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "b", "bj", "c", mankiet="fj")
    cz.append(_pierscien(SG, (BX, 0.515, 0.0), 0.31, 0.075, "fj", przechyl=0.02,
                         tony=[{"ny": [-1.0, -0.3], "ton": "f"}]))                       # futrzany wywinięty mankiet
    for i in range(10):
        k = 2.0 * math.pi * i / 10.0
        cz.append(kula(SG, (BX + math.cos(k) * 0.33, 0.47, math.sin(k) * 0.33), 0.07, "fj", skala=(1.0, 1.2, 1.0),
                       segm=8, n=4, tony=[{"ny": [-1.0, -0.2], "ton": "f"}]))
    zf = 0.293                                                                           # przód cholewy
    for y in (0.18, 0.28, 0.38):                                                         # fioletowe sznurowanie na krzyż
        for zn in (1, -1):
            cz.append(loft(SG, [(BX - 0.14 * zn, y, zf), (BX, y + 0.045, zf + 0.016), (BX + 0.14 * zn, y + 0.09, zf)],
                           0.03, 0.018, "p", segm=5, szer=(0, 1, 0), kopula=0.6, bez_decymacji=True,
                           tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    cz += SZ.stopa(SS, "b", "bj", "c", rodzaj="but", nosek="s", podeszwa="c")
    cz.append(kula(SS, (BX, 0.15, 0.6), 0.15, "s", skala=(1.6, 0.6, 0.85), segm=10, n=4,
                   tony=[{"ny": [0.45, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.5], "ton": "sd"}]))  # kamienny nosek
    return TR.rzecz("buty", "Buty Leśnego Trolla", "Forest Troll Boots", (1720, 135, 2073, 512),
                    {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def lesny_troll():
    return TR.zestaw("Wojownik, Las", [troll_helm(), troll_klata(), troll_rekawice(), troll_pas(), troll_buty()])


# =========================================================================== CIERNIOWY WILK (Zwiadowca, Las, epik)
# Kaptur z wilczego łba (pysk na czole, kły, świecące fioletem oczy, ciernie), kamizelka z szarego futra z kolczastymi
# naramiennikami i fioletowym zygzakiem, rzemień ukośny; rękawice-łapy z pazurami i fioletową owijką; skórzany pas
# z kłem i kryształem; futrzane buty z kolcami i fioletowymi opaskami. Broń: Cierniowy Łuk.
PW = {"w": "4B4F57", "wj": "6C727C", "wd": "2F3239",                               # ciemnoszary wilk
      "g": "8E9298", "gj": "B3B7BD", "gd": "686C72",                               # jasne futro kamizelki
      "f": "7B6F62", "fj": "9C9082", "fd": "564B40",                               # futro butów
      "k": "EEE8D8", "kd": "BFB6A2",                                               # kły, pazury
      "t": "6A4A30", "tj": "8E6A46",                                               # ciernie, kolce
      "b": "7A5232", "bj": "9C7048", "bd": "553820",                               # skóra
      "m": "A1A7AF", "md": "6E747C",                                               # metal
      "p": "8A4CC8", "pj": "B07CEB", "pd": "5E2E96",
      "c": "1C1C22", "u": "F0A6B4", "n": NEON}
WI = ZestawEpik("las_epik_wilk", "Cierniowy Wilk", "zwiadowca", ARKUSZ, PW, NEON, NEON2, uszy="w")


def wilk_helm():
    S = "Helm"
    cz = SZ.kaptur(S, "w", "wj", "c", rant="wd", szpic=0.45)
    cz[0]["tony"][0:0] = _kosmyki(2.0, 3.2, "wd", "wj", 11)                                # kosmyki futra
    cz[1]["tony"][0:0] = _kosmyki(3.06, 3.66, "wd", "wj", 12, ile=30)
    cz[-1]["tony"].append({"y": [1.84, 1.95], "ton": "p"})                                 # fioletowa lamówka kołnierza
    cz.append(kula(S, (0.0, 1.93, 0.95), 0.11, "p", skala=(1.0, 1.0, 0.4), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    cz.append(_ametyst((0.0, 1.93, 1.0), 0.05, 0.075, skala=(1.0, 1.0, 0.6)))             # zapinka
    # wilczy pysk na czole: nos, kły nad oczami kota
    cz.append(loft(S, [(0, 3.32, 0.8), (0, 3.28, 1.14), (0, 3.24, 1.32)], [0.38, 0.31, 0.21], [0.2, 0.17, 0.12], "w",
                   n=2.6, segm=18, szer=(1, 0, 0), kopula=0.6, ile=7,
                   tony=[{"ny": [0.4, 1.0], "ton": "wj"}, {"ny": [-1.0, -0.45], "ton": "wd"}]))
    cz.append(kula(S, (0, 3.33, 1.36), 0.1, "c", skala=(1.3, 0.8, 0.8), segm=10, n=5))
    cz += obie(stozek(S, (0.2, 3.15, 1.16), (0.2, 2.99, 1.2), 0.05, "k", tony=[{"t": [0.5, 1.0], "ton": "kd"}]))
    cz += obie(stozek(S, (0.09, 3.14, 1.24), (0.09, 3.05, 1.27), 0.03, "k"))
    # oczy wilka: ciemna oprawa, świecące fioletem źrenice
    cz += obie(kula(S, SZ.czolo_pkt(0.5, 3.52, 0.0), 0.2, "c", skala=(1.0, 0.48, 0.2), rot=(0, 18, 16), segm=12, n=6))
    cz += obie(kula(SE, SZ.czolo_pkt(0.5, 3.52, 0.02), 0.14, "n", skala=(1.0, 0.4, 0.26), rot=(0, 18, 16), segm=12,
                    n=6))
    for x, y in ((0.36, 3.74), (0.62, 3.66)):                                              # jaśniejsze brwi futra
        cz += obie(kula(S, SZ.czolo_pkt(x, y, 0.0), 0.12, "wj", skala=(1.3, 0.5, 0.3), segm=8, n=4))
    # ciernie na wierzchu łba (jak na ikonie: krótkie, brązowe, między uszami)
    for kat, t, dl in ((250, 0.92, 0.3), (290, 0.92, 0.3), (115, 0.78, 0.24), (65, 0.78, 0.24), (90, 0.5, 0.2)):
        p = SZ.kopula_pkt(kat, t, -0.03, wys=3.66)
        k = math.radians(kat)
        q = (p[0] * 1.08 + math.cos(k) * 0.05, p[1] + dl, p[2] - math.sin(k) * 0.08)
        cz.append(stozek(S, p, q, 0.06, "t", tony=[{"t": [0.5, 1.0], "ton": "tj"}]))
    # kępki futra na bokach kaptura
    for zn in (1, -1):
        for y in (2.3, 2.7):
            cz.append(kula(S, (0.99 * zn, y, 0.6), 0.1, "wj", skala=(0.6, 1.2, 0.8), segm=8, n=4))
    return WI.rzecz("helm", "Kaptur Cierniowego Wilka", "Thorn Wolf Hood", (70, 610, 442, 1072),
                    {S: _s("Head", 5200), SE: _s("Head", 120, NEON)}, cz,
                    {"Efekt_Iskry": (0.0, 3.52, 1.05)}, {SE: {"neon": NEON, "puls": 0.7}}, "puls",
                    uszy=WI.uszy, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


def _zygzak(K, S, y0, y1, ton, ile=9, tyl=False, x0=-0.8, x1=0.8, s0=0.022, wys=0.006):
    sc = [(x0 + (x1 - x0) * i / float(ile - 1), y0 if i % 2 == 0 else y1) for i in range(ile)]
    return K.zyla(S, sc, ton, s0=s0, grub=0.014, wys=wys, tyl=tyl)


def wilk_klata():
    S, SN = "Klata", "Naramiennik"
    K = SZ.Kirys(S, "g", "gj", rabek="p", kolnierz="wd", n=3.4,
                 tony=_kosmyki(1.0, 1.85, "gd", "gj", 13, ile=60))                      # kosmyki futra
    cz = [K.bryla()]
    for tyl in (False, True):                                                            # fioletowy zygzak u dołu
        cz.append(_zygzak(K, S, 0.84, 0.94, "pd", ile=11, tyl=tyl))
    # rzemień ukośny ze sprzączką i pas poprzeczny
    cz.append(K.zyla(S, [(-0.6, 1.82), (-0.3, 1.58), (0.0, 1.36), (0.3, 1.16), (0.62, 1.04)], "b", s0=0.06,
                     grub=0.03, wys=0.01))
    cz.append(K.zyla(S, [(0.6, 1.82), (0.2, 1.52), (-0.2, 1.24), (-0.6, 1.04)], "b", s0=0.06, grub=0.03, wys=0.01,
                     tyl=True))
    cz.append(K.zyla(S, [(-0.82, 1.1), (-0.4, 1.09), (0.0, 1.09), (0.4, 1.09), (0.82, 1.1)], "bd", s0=0.05,
                     grub=0.028, wys=0.01))
    cz.append(K.guz(S, 0.26, 1.19, 0.075, "m", plaski=0.35, skala=(1.0, 1.25), wys=0.03, segm=8, n=4,
                    tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(K.guz(S, 0.0, 1.62, 0.12, "pd", plaski=0.35, wys=0.01, segm=10, n=5))
    cz.append(_ametyst(K.punkt(0.0, 1.62, 0.05), 0.07, 0.1))
    for i in range(12):                                                                  # futrzany kołnierz
        k = 2.0 * math.pi * i / 12.0
        cz.append(kula(S, (math.cos(k) * 0.7, 1.85, math.sin(k) * 0.58), 0.13, "gj", skala=(1.0, 0.8, 1.0), segm=8,
                       n=4, tony=[{"ny": [-1.0, -0.2], "ton": "g"}]))
    nar = SZ.naramiennik(SN, "w", "wj", rant="p", spod="c", skala=1.05)
    cz += nar
    for p0, p1 in (((0.84, 2.02, 0.0), (0.8, 2.34, 0.0)), ((1.12, 2.03, 0.2), (1.2, 2.3, 0.32)),
                   ((1.12, 2.03, -0.2), (1.2, 2.3, -0.32)), ((1.34, 1.94, 0.0), (1.52, 2.14, 0.0))):  # kolce
        cz.append(stozek(SN, p0, p1, 0.075, "t", tony=[{"t": [0.5, 1.0], "ton": "tj"}]))
    return WI.rzecz("klata", "Strój Cierniowego Wilka", "Thorn Wolf Garb", (502, 622, 915, 1062),
                    {S: _s("UpperTorso", 3400), SE: _s("UpperTorso", 80, NEON),
                     SN: _s("LeftUpperArm", 1300, para="y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.62, 0.85)}, {SE: {"neon": NEON, "puls": 0.5}}, "puls",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


def wilk_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "w", "wj", "wd", mankiet="p", mankiet_cien="pd", pasy=False)
    for y, prz in ((1.02, 0.06), (0.95, -0.05), (0.88, 0.05)):                             # fioletowa owijka
        cz.append(_pierscien(S, (RX, y, 0.0), 0.31, 0.028, "p", przechyl=prz, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    cz += SZ.pazury(S, "kd", "k", ile=3, dl=0.9, klykcie="wd")
    return WI.rzecz("rekawice", "Łapy Cierniowego Wilka", "Thorn Wolf Paws", (971, 668, 1269, 1036),
                    {S: _s("LeftHand", 1300, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def wilk_pas():
    S = "Pas"
    P = SZ.Pas(S, "b", brzeg="bd")
    cz = [P.bryla()]
    z = P.przod(0.0)[2]
    # sprzączka: metalowa rama, skórzany środek, kolec
    cz.append(loft(S, [(-0.12, 0.77, z + 0.03), (0.12, 0.77, z + 0.03)], 0.11, 0.035, "m", n=6.0, segm=12,
                   szer=(0, 1, 0), konce=("plaski", "plaski"), tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(loft(S, [(-0.075, 0.77, z + 0.05), (0.075, 0.77, z + 0.05)], 0.065, 0.02, "bd", n=6.0, segm=12,
                   szer=(0, 1, 0), konce=("plaski", "plaski")))
    cz.append(loft(S, [(0.0, 0.77, z + 0.07), (0.1, 0.77, z + 0.07)], 0.014, 0.014, "m", segm=6))
    # kieł w metalowej skuwce (prawa strona przodu)
    p = P.punkt(0.4, wys=0.03)
    cz.append(_sznurek(S, [(p[0], 0.72, p[2] + 0.02), (p[0], 0.64, p[2] + 0.05)], "m", r=0.02))
    cz.append(kula(S, (p[0], 0.6, p[2] + 0.06), 0.06, "m", skala=(1.0, 0.9, 1.0), segm=8, n=4,
                   tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(stozek(S, (p[0], 0.58, p[2] + 0.06), (p[0] + 0.07, 0.34, p[2] + 0.08), 0.06, "k",
                     srodek=(p[0] + 0.01, 0.46, p[2] + 0.08), tony=[{"t": [0.6, 1.0], "ton": "kd"}]))
    # ametyst na kółku (lewa strona przodu)
    q = P.punkt(-0.42, wys=0.03)
    cz.append(_pierscien(S, (q[0], 0.64, q[2] + 0.04), 0.04, 0.014, "m"))
    cz.append(_ametyst((q[0], 0.54, q[2] + 0.06), 0.07, 0.11, skala=(1.0, 1.0, 0.7)))
    return WI.rzecz("pas", "Pas Cierniowego Wilka", "Thorn Wolf Belt", (1339, 691, 1671, 1009),
                    {S: _s("LowerTorso", 2000), SE: _s("LowerTorso", 80, NEON)}, cz,
                    {"Efekt_Iskry": (q[0], 0.54, q[2] + 0.2)}, {SE: {"neon": NEON, "puls": 0.6}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def wilk_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "f", "fj", "fd", mankiet="p")
    cz[0]["tony"][0:0] = _kosmyki(0.18, 0.5, "fd", "fj", 14, ile=36)                       # kosmyki futra
    cz.append(_pierscien(SG, (BX, 0.43, 0.0), 0.3, 0.028, "pd", przechyl=0.0))
    cz.append(_pierscien(SG, (BX, 0.215, 0.0), 0.305, 0.045, "m", przechyl=0.0, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    cz.append(_pierscien(SG, (BX, 0.27, 0.0), 0.3, 0.026, "p", przechyl=0.0))
    for p0, p1 in (((BX + 0.29, 0.34, 0.06), (BX + 0.46, 0.38, 0.1)), ((BX + 0.22, 0.3, -0.2), (BX + 0.36, 0.32, -0.36)),
                   ((BX + 0.29, 0.22, -0.05), (BX + 0.44, 0.22, -0.08))):                # kolce po zewnętrznej
        cz.append(stozek(SG, p0, p1, 0.05, "kd", tony=[{"t": [0.6, 1.0], "ton": "k"}]))
    cz += SZ.stopa(SS, "f", "fj", "fd", rodzaj="but", nosek="fd")
    for dx, y, dz in ((-0.18, 0.2, 0.18), (0.18, 0.2, 0.22), (0.0, 0.22, 0.42)):            # kępki futra na stopie
        cz.append(kula(SS, (BX + dx, y, dz), 0.09, "fj", skala=(1.0, 0.6, 1.0), segm=8, n=4))
    return WI.rzecz("buty", "Buty Cierniowego Wilka", "Thorn Wolf Boots", (1704, 665, 2068, 1048),
                    {SG: _s("LeftLowerLeg", 1400, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def cierniowy_wilk():
    return WI.zestaw("Zwiadowca, Las", [wilk_helm(), wilk_klata(), wilk_rekawice(), wilk_pas(), wilk_buty()])


# =========================================================================== LEŚNY SZLAM (Mag, Las, epik)
# Kapelusz z zielonego szlamu ściekającego z ronda, fioletowa wstęga z ametystem; fioletowa szata ze złotą lamówką
# oblana szlamem; szlamowe rękawice z jednym palcem; fioletowa szarfa z węzłem i fiolką eliksiru; szlamowe buty
# z fioletowymi zawijasami. Broń: Kostur Szlamu.
PS = {"g": "7CC832", "gj": "AEE860", "gd": "4E8E1E",                               # szlam
      "p": "7A3CB0", "pj": "9E62D4", "pd": "52247C",                               # fioletowa szata
      "z": "D6A846", "zj": "F2CC6A", "zd": "9E7426",                               # złota lamówka
      "b": "8A6038", "bj": "B08250",                                               # korek
      "s": "E8E0F4", "sj": "FFFFFF",                                               # szkło
      "c": "2A1A3A", "u": "F0A6B4", "n": NEON}
SL = ZestawEpik("las_epik_szlam", "Leśny Szlam", "mag", ARKUSZ, PS, NEON, "9CFF5A", uszy="g")
SZL = [{"ny": [0.45, 1.0], "ton": "gj"}, {"ny": [-1.0, -0.5], "ton": "gd"}]


def _kropla(S, x, y, z, dl, r, ton="g"):
    """Kropla szlamu zwisająca z punktu (x, y, z): cienka szyja i kulka na końcu."""
    return [loft(S, [(x, y, z), (x, y - dl * 0.55, z), (x, y - dl, z)], [r * 0.9, r * 0.55, r * 0.7],
                 [r * 0.9, r * 0.55, r * 0.7], ton, segm=8, kopula=0.6, ile=6, tony=SZL, bez_decymacji=True),
            kula(S, (x, y - dl, z), r, ton, segm=8, n=5, tony=SZL)]


def szlam_helm():
    S = "Helm"
    czubek = ((0.0, 3.2, 0.0, 0.93), (0.0, 3.72, -0.05, 0.68), (0.1, 4.14, -0.12, 0.45), (0.36, 4.44, -0.14, 0.27),
              (0.7, 4.52, -0.1, 0.13), (0.98, 4.36, -0.04, 0.035))
    cz = SZ.kapelusz(S, "g", "gj", "gd", wstega="p", rondo=1.6, czubek=czubek)
    cz[0]["tony"] = SZL
    # krople z ronda: po bokach i z tyłu (przód odsłonięty — oczy kota)
    for kat, dl in ((32, 0.3), (58, 0.42), (90, 0.26), (122, 0.38), (148, 0.3), (200, 0.2), (340, 0.2),
                    (180, 0.34), (0, 0.34)):
        k = math.radians(kat)
        x, z = math.cos(k) * 1.5, -0.04 - math.sin(k) * 1.4
        cz += _kropla(S, x, 3.12, z, dl, 0.075)
    for p, r in (((-0.55, 3.75, 0.5), 0.08), ((0.45, 3.95, 0.35), 0.07), ((-0.15, 4.3, 0.25), 0.06),
                 ((0.62, 4.5, 0.05), 0.05), ((-1.25, 3.3, 0.4), 0.07), ((1.2, 3.3, -0.6), 0.08)):   # bąble
        cz.append(kula(S, p, r, "gj", segm=8, n=4))
    # ametyst na wstędze w złotej oprawie
    cz.append(kula(S, (0.0, 3.34, 0.83), 0.14, "z", skala=(1.0, 1.0, 0.35), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(_ametyst((0.0, 3.34, 0.87), 0.09, 0.13, skala=(1.0, 1.15, 0.55)))
    return SL.rzecz("helm", "Kapelusz Leśnego Szlamu", "Slime Sorcerer Hat", (21, 1197, 473, 1605),
                    {S: _s("Head", 5200), SE: _s("Head", 80, NEON)}, cz,
                    {"Efekt_Iskry": (0.0, 3.34, 1.0)}, {SE: {"neon": NEON, "puls": 0.6}}, "puls",
                    uszy=SL.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def szlam_klata():
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    K = SZ.Kirys(S, "p", "pj", rabek="z", kolnierz="z", n=3.2)
    cz = [K.bryla()]
    for zn in (1, -1):                                                                   # złote brzegi rozcięcia
        cz.append(K.zyla(S, [(0.2 * zn, 1.82), (0.19 * zn, 1.4), (0.18 * zn, 1.0)], "z", s0=0.06, grub=0.03))
    cz.append(K.guz(S, 0.0, 1.74, 0.12, "z", plaski=0.4, skala=(1.0, 1.2), segm=10, n=5,
                    tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    cz.append(_ametyst(K.punkt(0.0, 1.74, 0.05), 0.075, 0.11))
    # szlam oblewający ramiona i spływający po szacie (przód i plecy)
    for i in range(12):
        k = 2.0 * math.pi * i / 12.0
        cz.append(kula(S, (math.cos(k) * 0.74, 1.84, math.sin(k) * 0.6), 0.17, "g", skala=(1.0, 0.7, 1.0), segm=8,
                       n=4, tony=SZL))
    for tyl, sp in ((False, ((-0.62, 0.5), (-0.42, 0.34), (0.44, 0.42), (0.64, 0.28))),
                    (True, ((-0.55, 0.4), (-0.2, 0.55), (0.25, 0.32), (0.58, 0.48)))):
        for x, dl in sp:
            cz.append(K.zyla(S, [(x, 1.84), (x * 1.02, 1.84 - dl)], "g", s0=0.075, s1=0.05, grub=0.035, tyl=tyl))
            cz.append(K.guz(S, x * 1.02, 1.84 - dl, 0.07, "g", tyl=tyl, plaski=0.55, segm=8, n=4, tony=SZL))
    cz.append(SZ.zwoj_kaptura(S, "p", "pj"))                                              # kaptur opuszczony na plecy
    cz += SZ.dol_szaty(SD, "p", "pj", rant="z", spod="c", pas_przod="z")
    for kat in (220, 245, 300, 320, 60, 100, 140):                                       # szlam na dole szaty
        k = math.radians(kat)
        c, s = math.cos(k), -math.sin(k)
        x = 0.92 * math.copysign(abs(c) ** (1.0 / 3.0), c)
        zz = -0.028 + 0.81 * math.copysign(abs(s) ** (1.0 / 3.0), s)
        cz.append(kula(SD, (x, 0.5, zz), 0.09, "g", skala=(1.0, 1.5, 1.0), segm=8, n=4, tony=SZL))
    cz += SZ.rekaw(SR, "p", "pj", rant="z", spod="c", dol=0.46)
    cz.append(kula(SR, (0.875, 1.33, 0.3), 0.08, "g", skala=(1.0, 1.4, 0.7), segm=8, n=4, tony=SZL))
    cz += SZ.rekaw_gora(SRG, "p", "pj", "c")
    return SL.rzecz("klata", "Szaty Leśnego Szlamu", "Slime Sorcerer Robes", (492, 1186, 884, 1659),
                    {S: _s("UpperTorso", 3400), SE: _s("UpperTorso", 80, NEON), SD: _s("LowerTorso", 1000),
                     SR: _s("LeftLowerArm", 800, para="x"), SRG: _s("LeftUpperArm", 600, para="x")}, cz,
                    {"Efekt_Iskry": (0.0, 1.74, 0.8)}, {SE: {"neon": NEON, "puls": 0.5}}, "puls",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=SZATA_PRZECHODZI)


def szlam_rekawice():
    S = "Rekawica"
    cz = SZ.rekawica(S, "g", "gj", "gd", mankiet="p", mankiet_cien="pd", pasy=False)
    cz[0]["tony"] += SZL
    cz.append(_pierscien(S, (RX, 1.04, 0.0), 0.335, 0.04, "p", przechyl=0.0, tony=[{"ny": [0.5, 1.0], "ton": "pj"}]))
    cz.append(kula(S, (RX - 0.3, 0.86, 0.12), 0.1, "g", skala=(0.8, 1.3, 0.8), segm=8, n=5, tony=SZL))   # kciuk
    for p, r in (((RX + 0.15, 0.82, 0.3), 0.045), ((RX - 0.1, 0.72, 0.3), 0.035), ((RX + 0.05, 0.92, 0.31), 0.03)):
        cz.append(kula(S, p, r, "gj", segm=6, n=4))                                       # bąble
    return SL.rzecz("rekawice", "Rękawice Leśnego Szlamu", "Slime Sorcerer Mittens", (925, 1243, 1304, 1558),
                    {S: _s("LeftHand", 1200, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def szlam_pas():
    S = "Pas"
    P = SZ.Pas(S, "p", brzeg="pd")
    cz = [P.bryla(tony=[{"ny": [0.5, 1.0], "ton": "pj"}])]
    # węzeł szarfy z prawej i dwa zwisające końce
    p = P.punkt(0.48, wys=0.04)
    cz.append(kula(S, (p[0], 0.77, p[2] + 0.04), 0.12, "p", skala=(1.0, 0.9, 0.75), segm=10, n=5,
                   tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    for dx, dl in ((-0.06, 0.36), (0.1, 0.28)):
        cz.append(loft(S, [(p[0] + dx * 0.4, 0.72, p[2] + 0.05), (p[0] + dx, 0.6, p[2] + 0.07),
                           (p[0] + dx * 1.3, 0.77 - dl - 0.1, p[2] + 0.06)], [0.06, 0.075, 0.085], 0.02, "p",
                      n=3.0, segm=10, szer=(1, 0, 0), kopula=0.3, ile=6, tony=[{"ny": [0.4, 1.0], "ton": "pj"}]))
    # fiolka eliksiru (lewa strona przodu): korek, szyjka, bańka z fioletowym, świecącym eliksirem
    q = P.punkt(-0.4, wys=0.04)
    x, zq = q[0], q[2] + 0.1
    cz.append(_sznurek(S, [(x, 0.74, q[2] + 0.02), (x, 0.66, zq)], "pd", r=0.016))
    cz.append(loft(S, [(x, 0.64, zq), (x, 0.58, zq)], 0.045, 0.045, "b", segm=10, konce=("plaski", "kopula"),
                   tony=[{"ny": [0.4, 1.0], "ton": "bj"}]))
    cz.append(loft(S, [(x, 0.59, zq), (x, 0.52, zq)], 0.05, 0.05, "s", segm=10, konce=("plaski", "plaski")))
    cz.append(kula(SE, (x, 0.43, zq), 0.11, "n", segm=12, n=6))
    cz.append(kula(S, (x - 0.045, 0.47, zq + 0.075), 0.025, "sj", segm=6, n=4))           # odblask szkła
    return SL.rzecz("pas", "Szarfa Leśnego Szlamu", "Slime Sorcerer Sash", (1340, 1314, 1682, 1582),
                    {S: _s("LowerTorso", 2000), SE: _s("LowerTorso", 100, NEON)}, cz,
                    {"Efekt_Iskry": (x, 0.43, zq + 0.15)}, {SE: {"neon": NEON, "puls": 0.7}}, "puls",
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def szlam_buty():
    SG, SS = "But_Golen", "But_Stopa"
    cz = SZ.cholewa(SG, "g", "gj", "gd", mankiet="gj")
    cz[0]["tony"] += SZL
    for kat in (20, 75, 130, 200, 250, 310):                                              # krople z brzegu cholewy
        k = math.radians(kat)
        cz += _kropla(SG, BX + math.cos(k) * 0.305, 0.49, math.sin(k) * 0.3, 0.12, 0.05)
    cz.append(SZ.luk_plaski(SG, (BX + 0.298, 0.33, 0.0), 0.09, 0, 300, 0.035, "p", grub=0.02, os="x", ostre=False))
    cz.append(SZ.luk_plaski(SG, (BX, 0.3, 0.292), 0.08, 180, 480, 0.032, "p", grub=0.02, os="z", ostre=False))
    cz += SZ.stopa(SS, "g", "gj", "gd", rodzaj="but", nosek="gd")
    cz[-1]["tony"] += [{"ny": [0.45, 1.0], "ton": "gj"}]
    cz.append(SZ.luk_plaski(SS, (BX + 0.3, 0.13, 0.3), 0.06, 0, 300, 0.03, "p", grub=0.02, os="x", ostre=False))
    return SL.rzecz("buty", "Buty Leśnego Szlamu", "Slime Sorcerer Boots", (1740, 1233, 2113, 1619),
                    {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def lesny_szlam():
    return SL.zestaw("Mag, Las", [szlam_helm(), szlam_klata(), szlam_rekawice(), szlam_pas(), szlam_buty()])


EPIKI = {"las_epik_troll": lesny_troll, "las_epik_wilk": cierniowy_wilk, "las_epik_szlam": lesny_szlam}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in EPIKI.items():
        zg.ZESTAWY[id_] = fn
