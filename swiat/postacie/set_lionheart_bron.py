# -*- coding: utf-8 -*-
"""SET LIONHEART — Ostrze Lwiego Serca i Rycząca Tarcza (modele gładkie z ikon). Status: propozycja.
Rejestrują się w katalogach bronie_gladkie_legendy (L) i bronie_gladkie_tarcze (TT) w pamięci procesu (set_lionheart.py);
wspólnych plików nie zmieniają."""
import copy
import math
import os

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import bronie_gladkie_bagno as BB
from swiat.postacie import bronie_gladkie_legendy as L
from swiat.postacie import bronie_gladkie_tarcze as TT
from swiat.postacie import set_lionheart_wspolne as W
from swiat.postacie import set_lionheart_ksztalty as KS

loft, stozek, kula = ZG.loft, ZG.stozek, ZG.kula
BRON, TARCZA = "lionheart_bron", "lionheart_tarcza"
ARKUSZ_PX = 512
POCHYLENIE_BRONI = (0.0, 10.0, 0.0, 0.0)              # (do_przodu, na_zewnatrz, skret, wlasny) — z przeszukania (set_lionheart.py chwyt)


def _lustro_z(czesci):
    r = copy.deepcopy(czesci)
    for c in r:
        if c["typ"] == "loft":
            c["punkty"] = [[p[0], p[1], -p[2]] for p in c["punkty"]]
        else:
            c["srodek"] = [c["srodek"][0], c["srodek"][1], -c["srodek"][2]]
    return r


# =========================================================================== miecz
def miecz():
    S = BRON
    cz = []
    # klinga: szeroka, kremowa, dwa tony po przekątnej jak na ikonie, szpic lekko przesunięty
    cz.append(loft(S, [(0, 0.46, 0), (0, 1.0, 0), (0, 1.85, 0), (0, 2.16, 0), (0.07, 2.52, 0)],
                   [0.19, 0.215, 0.235, 0.205, 0.008], [0.062, 0.060, 0.052, 0.042, 0.006], "k", n=1.35, segm=16,
                   szer=(1, 0, 0), konce=("plaski", "szpic"), kopula=0.3, bez_decymacji=True,
                   tony=[{"kat": [0, 90], "ton": "kj"}, {"kat": [180, 270], "ton": "kj"}, {"kat": [315, 360], "ton": "kd"},
                         {"kat": [135, 180], "ton": "kd"}]))
    # złota grań pośrodku (wystaje po obu stronach klingi)
    cz.append(loft(S, [(0, 0.50, 0), (0, 0.95, 0), (0, 1.55, 0), (0, 1.90, 0)], [0.095, 0.080, 0.070, 0.006],
                   [0.105, 0.097, 0.088, 0.015], "z", n=1.3, segm=12, szer=(1, 0, 0), konce=("plaski", "szpic"),
                   bez_decymacji=True, tony=[{"kat": [0, 90], "ton": "zj"}, {"kat": [180, 270], "ton": "zj"},
                                             {"kat": [90, 135], "ton": "zd"}, {"kat": [270, 315], "ton": "zd"}]))
    # rękojeść: karmin ze skrzyżowaną owijką
    cz.append(loft(S, [(0, -0.30, 0), (0, 0.0, 0), (0, 0.32, 0)], [0.082, 0.090, 0.082], [0.082, 0.090, 0.082], "r",
                   n=2.2, segm=12, konce=("plaski", "plaski"), bez_decymacji=True,
                   tony=[{"kat": [30, 120], "ton": "rj"}]))
    for zn in (1, -1):
        pts = [(0.090 * math.cos(zn * 2 * math.pi * 2.0 * i / 28), -0.27 + 0.55 * i / 28,
                0.090 * math.sin(zn * 2 * math.pi * 2.0 * i / 28)) for i in range(29)]
        cz.append(loft(S, pts, 0.019, 0.019, "rc", segm=4, kopula=0.5, bez_decymacji=True))
    # głowica: obrączka, gałka, czubek
    for y, r, h, t in ((-0.31, 0.125, 0.05, "z"), (0.31, 0.12, 0.05, "zd")):
        cz.append(loft(S, [(0, y - h / 2, 0), (0, y + h / 2, 0)], r, r, t, segm=14, kopula=0.3, bez_decymacji=True,
                       tony=[{"kat": [30, 120], "ton": "zj"}]))
    cz.append(kula(S, (0, -0.445, 0), 0.128, "z", skala=(1.0, 0.95, 1.0), segm=14, n=9,
                   tony=[{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.45], "ton": "zd"}]))
    cz.append(kula(S, (0, -0.575, 0), 0.055, "zd", segm=10, n=6))
    # jelec: skrzydła z trzech piór na stronę
    for sx in (1, -1):
        for p0, p1, w, grub, t in (((0.10, 0.44), (0.60, 0.74), 0.130, 0.072, ("z", "zj", "zd")),
                                   ((0.12, 0.37), (0.56, 0.45), 0.115, 0.064, ("zj", "zj", "z")),
                                   ((0.10, 0.31), (0.43, 0.20), 0.098, 0.056, ("z", "zj", "zd"))):
            cz.append(W.plomien(S, (sx * p0[0], p0[1], 0.0), (sx * p1[0], p1[1], 0.0), w, t[0], t[1], t[2],
                                grub=grub, wyg=-0.10 * sx, segm=8))
    cz.append(kula(S, (0, 0.43, 0), 0.155, "z", skala=(1.25, 1.1, 0.72), segm=14, n=8,
                   tony=[{"ny": [0.4, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.45], "ton": "zd"}]))
    # serce w złotej ramce po obu stronach (świeci delikatnie: osobna siatka)
    ramka = W.serce(S, (0.0, 0.45, 0.095), 0.205, ton="zj", ramka=None, gl=0.42)
    sr = W.serce("Swiec_Serce", (0.0, 0.455, 0.135), 0.145, ramka=None, gl=0.5)
    cz += ramka + _lustro_z(ramka) + sr + _lustro_z(sr)
    zacz = {"Efekt_Iskry": L.zaczep((0, 1.6, 0), opis="iskry na klindze"), "Efekt_Orbita": L.zaczep((0, 1.4, 0)),
            "Efekt_Smuga0": L.zaczep((0, 0.7, 0), opis="początek smugi"),
            "Efekt_Smuga1": L.zaczep((0.05, 2.45, 0), opis="koniec smugi")}
    ef = L.efekty_wzor(BRON, "Ostrze Lwiego Serca", "Lwie Serce", "wojownik", "FFB036", "FF2E63", "smuga,iskry",
                       zacz, {"Swiec_Serce": {"neon": W.P["sr"], "puls": 0.7}}, 0.6)
    return {"id": BRON, "klucz": BRON, "paleta": W.P, "budzet": 4400, "czesci": cz, "efekty": ef,
            "zaczep": "RightGripAttachment", "skala_px": 1.0,
            "siatki": {BRON: {"budzet": 4200}, "Swiec_Serce": {"budzet": 400, "neon": W.P["sr"]}},
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.05, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (0, 0, -38), "kamera": (0.45, 0.2, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 140, -20), "kamera": (0.0, 0.15, 1.0)}]}


# =========================================================================== tarcza
def tarcza():
    S = TT.idt(TARCZA)
    P = TT.P
    cz = []
    cz.append(TT.obrot_t("plecy", [(0.0, 0.0), (0.49, 0.0), (0.54, 0.035), (0.50, 0.075), (0.30, 0.095), (0.0, 0.10)],
                         "br", segm=20, tony=[{"ton": "brd", "seg": [0, 1.5]}, {"ton": "brj", "ny": [0.55, 1.0]}]))
    cz.append(KS.pierscien(S, TT.P, 0.505, 0.085, 0.066, 0.080, "z", "zj", "zd", n=30, segm=8, nazwa="rant"))
    cz.append(KS.pierscien(S, TT.P, 0.405, 0.098, 0.030, 0.028, "zd", "zd", "zc", n=22, segm=6, nazwa="obręcz"))
    for i in range(8):
        k = math.radians(22.5 + 45 * i)
        x, y = 0.505 * math.cos(k), 0.505 * math.sin(k)
        cz.append(TT.kula_t("nit obwódka %d" % i, (x, y, 0.135), 0.042, "zc", skala=(1.0, 0.45, 1.0), segm=6, n=3))
        cz.append(TT.kula_t("nit %d" % i, (x, y, 0.148), 0.027, "zj", skala=(1.0, 0.7, 1.0), segm=6, n=3))
    # grzywa dookoła obręczy: dwie warstwy zachodzących kępek, końce opadają ku dołowi i schodzą się w szpic (ikona)
    def wieniec(ile, faza, p, r0, r1, z0, z1, w, g, tony, c0=(0.0, 0.0), **kw):
        r = []
        for i in range(ile):
            k = math.radians(90 + 360.0 * (i + faza) / ile)
            c, s_ = math.cos(k), math.sin(k)
            f = (1.05 if i % 2 else 0.96) * (1.04 if s_ < -0.9 else 1.0)
            zn = 1.0 if c > 0.03 else (-1.0 if c < -0.03 else 0.0)
            k1, km = k - zn * 0.24, k + zn * 0.05
            rm = r0 + (r1 - r0) * 0.55 + 0.10 * (r1 - r0)
            r.append(KS.kosmyk(S, p(c0[0] + r0 * c, c0[1] + r0 * s_, z0), p(c0[0] + rm * math.cos(km), c0[1] + rm * math.sin(km), (z0 + z1) / 2 + g),
                               p(c0[0] + r1 * f * math.cos(k1), c0[1] + r1 * f * math.sin(k1), z1), (0.25 * c, 0.25 * s_, 1.0), w, g,
                               tony[i % len(tony)], ile=5, **kw))
        return r
    cz += wieniec(12, 0.0, P, 0.46, 0.775, 0.020, 0.000, 0.145, 0.048, (("oc", "od", "o"), ("oc", "od", "oj")), nasada=0.1)
    cz += wieniec(12, 0.5, P, 0.47, 0.700, 0.058, 0.030, 0.130, 0.050, (("od", "o", "oj"), ("od", "o", "ojj")), nasada=0.1)

    def grzywa(p):                                               # złota grzywa lwa: wypełnia pole między twarzą a obręczą
        return (wieniec(13, 0.0, p, 0.62, 1.62, 0.04, 0.02, R * 0.36, R * 0.16, (("zc", "zd", "zo"), ("zc", "zd", "z")), drobny=True)
                + wieniec(12, 0.5, p, 0.62, 1.34, 0.16, 0.08, R * 0.33, R * 0.18, (("zd", "zo", "zj"), ("zd", "z", "zj")), drobny=True))
    R = 0.240
    cz += W.glowa_zwierza(S, tuple(P(0, 0.055, 0.085)), R, oczy="wj", ryk=True, grzywa=grzywa, plaskosc=0.95, drobny=True)
    cz += TT.mocowanie(ton="brd", ton_c="t")
    for c in cz:
        c["siatka"] = S
        c.setdefault("nazwa", "lew")
    ef = L.efekty_wzor(S, "Rycząca Tarcza", "Lwie Serce", "wojownik", "FFB036", "F8621C", "aura",
                       {"Efekt_Iskry": L.zaczep(P(0, 0, 0.35)), "Efekt_Orbita": L.zaczep(P(0, 0, 0.2))}, {}, 0.6)
    return TT.opis_tarczy(TARCZA, W.P, cz, 4600, efekty=ef)


# =========================================================================== rejestracja
def _ikona_biala(nazwa, wyj):
    """Ikona z przezroczystym tłem na białym (potoki L i TT wycinają tło z arkusza o białym tle)."""
    from PIL import Image
    os.makedirs(wyj, exist_ok=True)
    cel = os.path.join(wyj, "%s_biale.png" % nazwa)
    if not os.path.isfile(cel):
        im = Image.open(os.path.join(ZG.REPO, "assets", "processed", "SklepPremium", nazwa + ".png")).convert("RGBA")
        t = Image.new("RGBA", im.size, (255, 255, 255, 255))
        t.alpha_composite(im)
        t.convert("RGB").save(cel)
    return cel


def zarejestruj(robocze):
    """Wpisy setu w L i TT. `idt` tarcz dla naszego klucza zwraca samo id przedmiotu (lionheart_tarcza)."""
    if not getattr(TT.idt, "_lionheart", False):
        stare = TT.idt

        def idt(slug):
            return TARCZA if slug == TARCZA else stare(slug)
        idt._lionheart = True
        TT.idt = idt
    L.IKONY[BRON] = (_ikona_biala("LionheartWeapon", robocze), (0, 0, ARKUSZ_PX, ARKUSZ_PX), 1.0)
    L.BRONIE[BRON] = miecz
    L.NAZWY[BRON] = "Ostrze Lwiego Serca / Lionheart Blade (Lwie Serce, legenda, Wojownik)"
    L.KLASY[BRON] = "wojownik"
    L.AKTORZY[BRON] = dict(L._AK["wojownik"])
    L.RODZAJE_BRONI[BRON] = "miecz"
    if POCHYLENIE_BRONI:
        L.POCHYLENIE[BRON] = POCHYLENIE_BRONI
    TT.BRONIE[TARCZA] = tarcza
    TT.IKONY[TARCZA] = ((0, 0, ARKUSZ_PX, ARKUSZ_PX), 1.0, False, _ikona_biala("LionheartOffHand", robocze))
    TT.NAZWY_PL[TARCZA] = "Rycząca Tarcza / Roaring Shield (Lwie Serce, legenda)"
    TT.ZESTAWY[TARCZA] = ("Lwie Serce", "bagno", "legendarna")
    TT.ODCHYLKI[TARCZA] = "grzywa z osobnych, zachodzących na siebie kępek"
    TT.MIECZE[TARCZA] = BRON
    TT.LEGENDY = tuple(dict.fromkeys(tuple(TT.LEGENDY) + (TARCZA,)))
    TT.Z_EFEKTAMI = tuple(dict.fromkeys(tuple(TT.Z_EFEKTAMI) + (TARCZA,)))
    TT.POCHYLENIE[TARCZA] = TT.POCHYLENIE_DOM
    TT.SKRYPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "set_lionheart_blender.py")      # + części „siatka”
    L.zarejestruj()
    _ = BB
