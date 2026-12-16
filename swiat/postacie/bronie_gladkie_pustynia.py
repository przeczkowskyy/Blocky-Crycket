# -*- coding: utf-8 -*-
"""BRONIE I TARCZE GŁADKIE — legendy PUSTYNI (zlecenie Pawła 16.12.2026: assets/refs/przedmioty_pustynia/ZLECENIE.md;
zgoda Karola 16.12 ok. 23:35). Status: propozycja (poziomy przedmiotów — pytanie 238; wdrożenie do gry po decyzji).
Pilot: Młot Klepsydry i Tarcza Zegara Słonecznego (Strażnik Klepsydry, Wojownik).

Ten moduł nie zmienia bronie_gladkie_legendy.py ani bronie_gladkie_tarcze.py: dopisuje swoje wpisy do ich słowników
w pamięci procesu i woła ich main — ta sama metoda, wycinki, kontrola chwytu i plansze (wzór: bronie_gladkie_las_legendy.py,
bronie_gladkie_tarcze_las.py). Arkusz: assets/refs/przedmioty_pustynia/pustynia_legendy.jpg (Higgsfield Nano Banana 2.1,
seed 4405, Paweł 16.12; opis w CZYTAJ.md obok). Współrzędne części broni są w pikselach ARKUSZA (2752 × 1536).

    python -B swiat/postacie/bronie_gladkie_pustynia.py wszystko                 # młot: GLB, kontrola chwytu, plansza
    python -B swiat/postacie/bronie_gladkie_pustynia.py tarcze wszystko          # tarcza: GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_pustynia.py zestaw <id>              # plansza zbiorcza setu (po budowach)
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402
from swiat.postacie import bronie_gladkie_tarcze as TT  # noqa: E402

_r = L._r
ARKUSZ = os.path.join("..", "przedmioty_pustynia", "pustynia_legendy.jpg")          # względem PACZKA
ARKUSZ_ABS = os.path.join(REPO, "assets", "refs", "przedmioty_pustynia", "pustynia_legendy.jpg")

IKONY = {
    "pustynia_legenda_klepsydra": (ARKUSZ, (2045, 80, 2335, 485), 1.6),
    "pustynia_legenda_sfinks": (ARKUSZ, (2290, 555, 2700, 1035), 1.6),      # rząd 2: łuk z piaskowca, wąż na końcu
    "pustynia_legenda_faraon": (ARKUSZ, (2297, 1030, 2709, 1490), 1.6),     # rząd 3: złote berło z kotem w słońcu
}

PIASEK = "FFC94A"


# =========================================================================== WOJOWNIK (Pustynia): Strażnik Klepsydry
def mlot_klepsydry():
    """Młot Klepsydry: piaskowcowy obuch z dwóch obtłuczonych bloków, w środku złote okno (górna i dolna płyta, cztery
    słupki) z klepsydrą — szklane bańki i złoty piasek (Swiec_Piasek, sypie się strużką); złoty kołnierz pod obuchem
    i złota nasadka nad nim; drewniana rękojeść owinięta skórzanym rzemieniem w spiralę, złota głowica. Kontur
    i proporcje z ikony (oś rękojeści x 2190 px arkusza). Chwyt „miecz” w połowie rękojeści."""
    S = BG.Skala(0.0042, 2190.0, 368.0)
    OX = 2190.0

    def p(x, y, z=0.0):
        return S.p(x, y, z)

    def d(v):
        return _r(S.d(v))
    wyn = []
    # rękojeść i rzemień w spiralę
    wyn.append({"typ": "loft", "nazwa": "rekojesc", "punkty": [p(OX, 448), p(OX, 360), p(OX, 262)],
                "a": [d(18), d(17), d(16)], "b": [d(18), d(17), d(16)], "n": 2.0, "segm": 14, "szer": (1, 0, 0),
                "konce": ["plaski", "plaski"], "ton": "drewno",
                "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [330, 30]}],
                "bez_decymacji": True})
    pts = []
    zw, y0, y1, ile = 4.0, 432.0, 282.0, 64
    for i in range(ile + 1):
        t = i / float(ile)
        k = 2.0 * math.pi * zw * t
        pts.append(p(OX + math.cos(k) * 18.5, y0 + (y1 - y0) * t, math.sin(k) * S.d(18.5)))
    wyn.append(BB.rurka("rzemien", pts, d(5.0), "rzemien", [{"ton": "rzemien_jasny", "ny": [0.5, 1.0]}],
                        konce=("kopula", "kopula"), segm=6, bez_decymacji=True))

    def obrot(nazwa, y, prof_px, ton, tony=None, segm=18):
        return {"typ": "obrot", "nazwa": nazwa, "profil": [[d(a), d(b)] for a, b in prof_px], "srodek": p(OX, y),
                "segm": segm, "ton": ton, "tony": tony or [], "bez_decymacji": True}
    zl = [{"ton": "zloto_jasne", "seg": [3, 4.5]}, {"ton": "zloto_ciemne", "seg": [0, 1.2]}]
    wyn.append(obrot("glowica", 462, [(0, -16), (20, -15), (27, -7), (26, 5), (18, 14), (0, 16)], "zloto", zl))
    wyn.append(obrot("pierscien glowicy", 446, [(0, -5), (22, -5), (23, 0), (22, 5), (0, 5)], "zloto", zl))
    wyn.append(obrot("kolnierz", 262, [(0, -14), (22, -14), (27, -8), (27, 7), (24, 13), (0, 13)], "zloto", zl))
    wyn.append(obrot("nasadka", 90, [(0, -8), (24, -8), (22, 2), (14, 9), (0, 10)], "zloto", zl))
    # obuch: dwa obtłuczone bloki piaskowca (lewy szerszy, prawy węższy, jak na ikonie)
    kam = [{"ton": "kamien_jasny", "ny": [0.55, 1.0]}, {"ton": "kamien_ciemny", "ny": [-1.0, -0.5]}]
    for nazwa, xs, hy, hz, konce in (("blok lewy", (2150, 2104, 2060), (74, 80, 72), (60, 66, 58), ["plaski", "kopula"]),
                                    ("blok prawy", (2258, 2296, 2330), (70, 74, 66), (58, 62, 54), ["plaski", "kopula"])):
        wyn.append({"typ": "loft", "nazwa": nazwa, "punkty": [p(x, 170) for x in xs], "a": [d(v) for v in hy],
                    "b": [d(v) for v in hz], "n": 2.9, "segm": 16, "szer": (0, 1, 0), "konce": konce, "kopula": 0.45,
                    "ton": "kamien", "tony": kam, "bez_decymacji": True})
    # obtłuczenia: płytkie jasne i ciemne płaty na blokach (przód i tył)
    for k, (x, y, r, ton) in enumerate(((2090, 128, 16, "kamien_ciemny"), (2118, 214, 13, "kamien_ciemny"),
                                        (2300, 130, 12, "kamien_ciemny"), (2075, 190, 11, "kamien_jasny"))):
        for zn in (1, -1):
            wyn.append({"typ": "obrot", "nazwa": "skaza %d%s" % (k, "+" if zn > 0 else "-"),
                        "profil": L.kula_prof(d(r), 6), "srodek": p(x, y, zn * S.d(62)), "segm": 10,
                        "skala": (1.3, 1.0, 0.25), "ton": ton, "bez_decymacji": True})
    # złote okno: płyta górna i dolna, cztery słupki
    for nazwa, y in (("plyta gorna", 104), ("plyta dolna", 238)):
        wyn.append({"typ": "loft", "nazwa": nazwa, "punkty": [p(2150, y), p(2204, y), p(2258, y)],
                    "a": d(11), "b": [d(60), d(62), d(60)], "n": 3.2, "segm": 12, "szer": (0, 1, 0),
                    "konce": ["plaski", "plaski"], "ton": "zloto",
                    "tony": [{"ton": "zloto_jasne", "ny": [0.5, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}],
                    "bez_decymacji": True})
    for x in (2160, 2248):
        for zn in (1, -1):
            wyn.append(BB.rurka("slupek %d%s" % (x, "+" if zn > 0 else "-"), [p(x, 236, zn * S.d(50)), p(x, 106, zn * S.d(50))],
                                d(7), "zloto", [{"ton": "zloto_jasne", "kat": [60, 120]}], konce=("plaski", "plaski"),
                                segm=8, bez_decymacji=True))
    # klepsydra: szklane bańki, przewężenie, złoty piasek (Swiec_Piasek)
    for nazwa, y in (("banka gorna", 140), ("banka dolna", 202)):
        wyn.append({"typ": "obrot", "nazwa": nazwa, "profil": L.kula_prof(d(34), 9), "srodek": p(2204, y), "segm": 16,
                    "skala": (1.0, 0.95, 1.0), "ton": "szklo", "tony": [{"ton": "szklo_jasne", "ny": [0.3, 1.0]}],
                    "bez_decymacji": True})
    wyn.append(obrot("przewezenie", 171, [(0, -8), (10, -8), (6, 0), (10, 8), (0, 8)], "zloto", zl))
    piasek = []
    for zn in (1, -1):                                  # piasek wysunięty spod szkła z przodu i z tyłu (widoczny)
        piasek.append({"typ": "obrot", "nazwa": "piasek dol %+d" % zn, "profil": L.kula_prof(d(27), 8),
                       "srodek": p(2204, 214, zn * S.d(10)), "segm": 14, "skala": (1.0, 0.62, 1.0), "ton": "neon",
                       "bez_decymacji": True})
        piasek.append({"typ": "obrot", "nazwa": "piasek gora %+d" % zn, "profil": L.kula_prof(d(20), 7),
                       "srodek": p(2204, 150, zn * S.d(10)), "segm": 12, "skala": (1.0, 0.55, 1.0), "ton": "neon",
                       "bez_decymacji": True})
    piasek.append(BB.rurka("struzka", [p(2204, 158), p(2204, 200)], d(3.0), "neon", segm=6, bez_decymacji=True))
    wyn += L.swiec(piasek, "Swiec_Piasek")
    paleta = {"drewno": "8A5E3A", "drewno_jasne": "AE7D52", "drewno_ciemne": "5E3E24", "rzemien": "6A4026",
              "rzemien_jasny": "8E5A38", "zloto": "F0BE2E", "zloto_jasne": "FFE27A", "zloto_ciemne": "C28A18",
              "kamien": "D8A562", "kamien_jasny": "EBC488", "kamien_ciemny": "B07F45", "szklo": "CFEDE6",
              "szklo_jasne": "F2FFFB", "neon": PIASEK}
    opis = {"id": "pustynia_legenda_klepsydra", "klucz": "pustynia_legenda_klepsydra", "paleta": paleta, "budzet": 3600,
            "czesci": wyn, "zaczep": "RightGripAttachment", "skala_px": S.s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -40), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 75, -40), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-30, -35, -35), "kamera": (0.0, 0.1, 1.0)}]}
    opis["siatki"] = {"pustynia_legenda_klepsydra": {"budzet": 3600}, "Swiec_Piasek": {"budzet": 500, "neon": PIASEK}}
    opis["efekty"] = L.efekty_wzor(
        "pustynia_legenda_klepsydra", "Młot Strażnika Klepsydry", "Strażnik Klepsydry", "wojownik", PIASEK, "FFF1B8",
        "aura,puls,smuga,krytyk",
        {"Efekt_Orbita": L.zaczep(p(2204, 171), (0, 0, 0), "środek klepsydry; wybuch krytyka (piasek i złote iskry)"),
         "Efekt_Iskry": L.zaczep(p(2204, 214), (0, 0, 0), "piasek w dolnej bańce: sypiący się piasek (aura)"),
         "Efekt_Smuga0": L.zaczep(p(2062, 170), (0, 0, 0), "lewy koniec obucha"),
         "Efekt_Smuga1": L.zaczep(p(2328, 170), (0, 0, 0), "prawy koniec obucha")},
        {"Swiec_Piasek": {"neon": PIASEK, "puls": 0.7}}, 0.55)
    return opis


# =========================================================================== ZWIADOWCA (Pustynia): Spojrzenie Sfinksa
# Wiersze i kolumny w ikonie roboczej obróconej o 180° (BB.ikona_cala(..., kat=180): cięciwa pionowo po lewej,
# łęczysko po prawej — układ szablonu BB.luk).
PUNKTY_LUK = {"cieciwa_x": (280, 322), "y_chwytu": 360.0, "owijka": (312, 410), "pierscienie": (309, 413),
              "bloki": ((172, 300), (402, 545)), "oczy": ((448, 235), (448, 466)),
              "oczy_weza": ((333, 76), (338, 676))}
TURKUS = "5CF2E6"


def luk_sfinksa():
    """Łuk Spojrzenia Sfinksa: łęczysko wygięte jak na ikonie (szablon BB.luk: środek maski wiersz po wierszu),
    brązowe ramiona zakończone głowami węży, przy majdanie dwa bloki z piaskowca z turkusowymi kocimi oczami po obu
    stronach (świecą, Swiec_Turkus), turkusowa owijka majdanu, turkusowa świecąca cięciwa (osobny obiekt Cieciwa),
    turkusowe oczka węży na końcach. Chwyt na majdanie."""
    import numpy as np
    P = PUNKTY_LUK
    id_ = "pustynia_legenda_sfinks"

    def maska(im):
        return im[..., 3] > 128                       # cięciwa (turkusowa poświata bez obrysu) jest poza sylwetką

    def cieciwa(im, m):
        rgb = im[..., :3].astype(float) / 255.0
        mx, mn = rgb.max(2), rgb.min(2)
        nas = (mx - mn) / np.maximum(mx, 1e-6)
        t = (rgb[..., 2] > rgb[..., 0] + 0.08) & (rgb[..., 1] > rgb[..., 0] + 0.08) & (nas > 0.2) & (mx > 0.3) & ~m
        t[:, P["cieciwa_x"][1]:] = False
        t[:, :P["cieciwa_x"][0]] = False
        ys, xs = np.nonzero(t)
        return float(np.median(xs)), float(ys.min()), float(ys.max())

    def tony(c):
        tt = [{"ton": "cien", "kat": [240, 300]}, {"ton": "lesk", "kat": [70, 110]}]
        for y0, y1 in P["bloki"]:
            tt.append({"ton": "piaskowiec", "t": [c["t_y"](y0), c["t_y"](y1)]})
            tt.append({"ton": "piaskowiec_c", "t": [c["t_y"](y0), c["t_y"](y1)], "kat": [240, 300]})
        return tt

    def ozdoby(c):
        S, sc, pr = c["S"], c["sciezka"], c["promien"]
        Ys = np.array([q[1] for q in sc])
        o = np.argsort(Ys)
        zs, rs = np.array([q[0] for q in sc])[o], np.array(pr)[o]

        def na_boku(x, y, ulamek=0.45):
            Y = S.y(y)
            zc, r = float(np.interp(Y, Ys[o], zs)), float(np.interp(Y, Ys[o], rs))
            dz = (S.x(x) - zc) * ulamek
            X = 0.92 * r * math.sqrt(max(0.2, 1.0 - (dz / r) ** 2))
            return X, Y, zc + dz
        wyn, swiec = [], []
        for n, y in enumerate(P["pierscienie"]):
            wyn.append(BB.wiazanie("pierscien %d" % n, c, y, "cien", "owijka_ciemna", dl=0.02, grubosc=0.016))
        for n, (x, y) in enumerate(P["oczy"]):                     # kocie oczy na blokach, po obu stronach
            X, Y, Z = na_boku(x, y)
            for zn in (1, -1):
                wyn.append({"typ": "obrot", "nazwa": "oprawa oka %d%+d" % (n, zn), "profil": L.kula_prof(S.d(32), 7),
                            "srodek": [_r(zn * (X - 0.01)), _r(Y), _r(Z)], "segm": 14, "skala": (0.28, 1.25, 0.85),
                            "ton": "cien", "bez_decymacji": True})
                swiec.append({"typ": "obrot", "nazwa": "oko %d%+d" % (n, zn), "profil": L.kula_prof(S.d(25), 7),
                              "srodek": [_r(zn * (X + 0.012)), _r(Y), _r(Z)], "segm": 14, "skala": (0.3, 1.2, 0.8),
                              "ton": "neon", "bez_decymacji": True})
                wyn.append({"typ": "obrot", "nazwa": "zrenica %d%+d" % (n, zn), "profil": L.kula_prof(S.d(17), 6),
                            "srodek": [_r(zn * (X + 0.03)), _r(Y), _r(Z)], "segm": 10, "skala": (0.25, 1.0, 0.24),
                            "ton": "zrenica", "bez_decymacji": True})
        for n, (x, y) in enumerate(P["oczy_weza"]):                # oczka węży na końcach łęczyska
            X, Y, Z = na_boku(x, y, 0.2)
            for zn in (1, -1):
                swiec.append({"typ": "obrot", "nazwa": "oko weza %d%+d" % (n, zn), "profil": L.kula_prof(S.d(13), 6),
                              "srodek": [_r(zn * (X + 0.005)), _r(Y), _r(Z)], "segm": 10, "skala": (0.35, 1.3, 0.8),
                              "ton": "neon", "bez_decymacji": True})
        X, Y, Z = na_boku(*P["oczy"][0])
        c["zaczep_oka"] = (0.0, Y, Z)
        return wyn + L.swiec(swiec, "Swiec_Turkus")
    paleta = {"leczysko": "9A7058", "cien": "6A4A38", "lesk": "C29C80", "piaskowiec": "E3B57A",
              "piaskowiec_c": "B8894E", "owijka": "3FC9BC", "owijka_ciemna": "238F86", "cieciwa": TURKUS,
              "neon": TURKUS, "zrenica": "17302E"}
    ctx = {}

    def ozdoby_zap(c):
        w = ozdoby(c)
        ctx.update(c)
        return w
    opis = BB.luk(id_, id_, 2.0, maska, cieciwa, y_chwytu=P["y_chwytu"], kat=180.0, konce=("ikona", "ikona"),
                  ozdoby=ozdoby_zap, paleta=paleta, budzet=3300, grubosc=1.0, rmin=0.045, tony=tony,
                  owijka={"od": P["owijka"][0], "do": P["owijka"][1], "ton": "owijka", "pas": "owijka_ciemna", "n": 6,
                          "grubosc": 0.012}, cieciwa_r=0.012)
    opis["siatki"] = {id_: {"budzet": 3300}, "Swiec_Turkus": {"budzet": 400, "neon": TURKUS}}
    oko = ctx["zaczep_oka"]
    opis["efekty"] = L.efekty_wzor(
        id_, "Łuk Spojrzenia Sfinksa", "Spojrzenie Sfinksa", "zwiadowca", TURKUS, "D8FFFA", "puls,smuga,aura",
        {"Efekt_Orbita": L.zaczep(oko, (0, 0, 0), "górne kocie oko łęczyska (rozbłysk przy strzale)"),
         "Efekt_Iskry": L.zaczep(oko, (0, 0, 0), "turkusowe drobinki przy górnym oku (aura)"),
         "Efekt_Smuga0": L.zaczep((0.0, 0.0, -0.05), (0, 0, 0), "początek smugi strzału: cięciwa w majdanie"),
         "Efekt_Smuga1": L.zaczep((0.0, 0.0, 0.45), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")},
        {"Swiec_Turkus": {"neon": TURKUS, "puls": 0.7}}, 0.5)
    return L.cieciwa_osobno(opis, id_)


# =========================================================================== MAG (Pustynia): Insygnia Kociego Faraona
SLONCE = "FFD54A"


def berlo_faraona():
    """Berło Kociego Faraona: złota kocia głowa (uszy, zamknięte oczy, nosek, pyszczek) na złotej szyjce z pierścieniami,
    drewniane drzewce w złotych oprawach, złota kulka-grot u dołu; za głową tarcza słońca (Swiec_Slonce): świecący
    pierścień i dwanaście płaskich promieni naprzemian długich i krótkich, jak na ikonie. Współrzędne w pikselach
    ikony roboczej wyprostowanej osią (BB.ikona_cala, berło pionowo, głowa u góry; oś x 380). Chwyt w dolnej połowie
    drzewca (y 470)."""
    S = BG.Skala(0.004, 380.0, 470.0)
    OX = 380.0

    def p(x, y, z=0.0):
        return S.p(x, y, z)

    def d(v):
        return _r(S.d(v))

    def obrot(nazwa, y, prof_px, ton, tony=None, segm=18):
        return {"typ": "obrot", "nazwa": nazwa, "profil": [[d(a), d(b)] for a, b in prof_px], "srodek": p(OX, y),
                "segm": segm, "ton": ton, "tony": tony or [], "bez_decymacji": True}
    zl = [{"ton": "zloto_jasne", "seg": [3, 4.5]}, {"ton": "zloto_ciemne", "seg": [0, 1.2]}]
    wyn = [{"typ": "loft", "nazwa": "drzewce", "punkty": [p(OX, 578), p(OX, 470), p(OX, 352)],
            "a": [d(16), d(16), d(15)], "b": [d(16), d(16), d(15)], "n": 2.0, "segm": 14, "szer": (1, 0, 0),
            "konce": ["plaski", "plaski"], "ton": "drewno",
            "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [330, 30]}],
            "bez_decymacji": True}]
    wyn.append(obrot("grot", 622, [(0, -30), (14, -26), (22, -12), (20, 6), (10, 22), (0, 30)], "zloto", zl))
    wyn.append(obrot("oprawa dolna", 582, [(0, -10), (24, -10), (27, -3), (27, 4), (22, 10), (0, 10)], "zloto", zl))
    wyn.append(obrot("pierscien", 345, [(0, -8), (26, -8), (29, 0), (26, 8), (0, 8)], "zloto", zl))
    wyn.append(obrot("szyjka", 302, [(0, -36), (19, -36), (24, -24), (22, -6), (27, 8), (31, 20), (28, 32), (0, 34)],
                     "zloto", zl))
    # kocia głowa: czaszka, policzki, pyszczek, uszy, zamknięte oczy, nosek
    zg = [{"ton": "zloto_jasne", "ny": [0.45, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.55]}]
    wyn.append({"typ": "obrot", "nazwa": "glowa", "profil": L.kula_prof(d(70), 10), "srodek": p(OX, 205),
                "skala": (1.1, 0.95, 0.85), "segm": 24, "ton": "zloto", "tony": zg, "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "pyszczek", "profil": L.kula_prof(d(32), 8), "srodek": p(OX, 240, S.d(46)),
                "skala": (1.35, 0.8, 0.7), "segm": 16, "ton": "zloto", "tony": zg, "bez_decymacji": True})
    for zn in (1, -1):
        x0 = OX + zn * 40
        wyn.append({"typ": "loft", "nazwa": "ucho %+d" % zn, "punkty": [p(x0, 165), p(OX + zn * 52, 140), p(OX + zn * 62, 112)],
                    "a": [d(28), d(17), d(3)], "b": [d(13), d(9), d(2)], "n": 2.2, "segm": 10, "szer": (1, 0, 0),
                    "konce": ["kopula", "szpic"], "kopula": 0.5, "ton": "zloto", "tony": zg, "bez_decymacji": True})
        wyn.append({"typ": "loft", "nazwa": "wnetrze ucha %+d" % zn,
                    "punkty": [p(OX + zn * 42, 158, S.d(12)), p(OX + zn * 54, 132, S.d(9))],
                    "a": [d(13), d(4)], "b": d(3), "n": 2.0, "segm": 8, "szer": (1, 0, 0), "konce": ["kopula", "szpic"],
                    "kopula": 0.5, "ton": "zloto_ciemne", "bez_decymacji": True})
        wyn.append({"typ": "loft", "nazwa": "oko %+d" % zn,
                    "punkty": [p(OX + zn * 18, 196, S.d(58)), p(OX + zn * 32, 202, S.d(56)), p(OX + zn * 46, 196, S.d(52))],
                    "a": d(3.5), "b": d(3.5), "n": 2.0, "segm": 6, "szer": (0, 1, 0), "konce": ["kopula", "kopula"],
                    "ton": "zloto_ciemne", "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "nosek", "profil": L.kula_prof(d(8), 6), "srodek": p(OX, 228, S.d(68)),
                "skala": (1.3, 0.8, 0.7), "segm": 10, "ton": "zloto_ciemne", "bez_decymacji": True})
    # tarcza słońca za głową (Swiec_Slonce): pierścień i promienie w płaszczyźnie ikony
    cd = p(OX, 200, -S.d(26))
    R0 = S.d(112)
    sl = [BB.rurka("pierscien slonca", BB.pierscien(cd, (1, 0, 0), (0, 1, 0), R0, 48), d(9), "neon",
                   konce=("otwarty", "otwarty"), segm=8, szer=(0, 0, 1), bez_decymacji=True)]
    sl.append({"typ": "obrot", "nazwa": "tarcza slonca", "profil": [[0.0, -d(5)], [_r(R0), -d(5)], [_r(R0), d(5)],
                                                                    [0.0, d(5)]],
               "srodek": [cd[0], cd[1], _r(cd[2] - S.d(6))], "rot": (90, 0, 0), "segm": 36, "ton": "neon_slaby",
               "bez_decymacji": True})
    for k in range(12):
        ph = 2 * math.pi * k / 12.0 + math.pi / 12.0
        L_ = S.d(58 if k % 2 == 0 else 38)
        rb = S.d(19 if k % 2 == 0 else 14)
        baza = [cd[0] + (R0 - 0.01) * math.cos(ph), cd[1] + (R0 - 0.01) * math.sin(ph), cd[2]]
        sl.append({"typ": "obrot", "nazwa": "promien %d" % k,
                   "profil": [[0.0, 0.0], [_r(rb), 0.0], [_r(rb * 0.55), _r(L_ * 0.55)], [0.0, _r(L_)]],
                   "srodek": [_r(v) for v in baza], "rot": (0, 0, _r(math.degrees(ph) - 90.0, 2)),
                   "skala": (1.0, 1.0, 0.35), "segm": 8, "ton": "neon", "bez_decymacji": True})
    wyn += L.swiec(sl, "Swiec_Slonce")
    paleta = {"drewno": "C08454", "drewno_jasne": "DCA676", "drewno_ciemne": "8A5A34", "zloto": "F0AE1A",
              "zloto_jasne": "FFD95C", "zloto_ciemne": "B4740C", "neon": SLONCE, "neon_slaby": "FFE89A"}
    opis = {"id": "pustynia_legenda_faraon", "klucz": "pustynia_legenda_faraon", "paleta": paleta, "budzet": 3400,
            "czesci": wyn, "zaczep": "RightGripAttachment", "skala_px": S.s, "ujecia": [dict(u) for u in BB.UJECIA_KOSTURA]}
    opis["siatki"] = {"pustynia_legenda_faraon": {"budzet": 3400}, "Swiec_Slonce": {"budzet": 900, "neon": SLONCE}}
    opis["efekty"] = L.efekty_wzor(
        "pustynia_legenda_faraon", "Berło Kociego Faraona", "Insygnia Kociego Faraona", "mag", SLONCE, "5CF2E6",
        "aura,puls,krytyk",
        {"Efekt_Orbita": L.zaczep(cd, (0, 0, 0), "środek tarczy słońca za kocią głową; początek promieni czaru"),
         "Efekt_Iskry": L.zaczep(cd, (0, 0, 0), "złote drobinki wokół tarczy słońca (aura)"),
         "Efekt_Smuga0": L.zaczep(p(OX, 350), (0, 0, 0), "dół smugi: szyjka pod głową (zapas)"),
         "Efekt_Smuga1": L.zaczep(p(OX, 60), (0, 0, 0), "góra smugi: nad tarczą słońca (zapas)")},
        {"Swiec_Slonce": {"neon": SLONCE, "puls": 0.7}}, 0.6)
    return opis


BRONIE = {"pustynia_legenda_klepsydra": mlot_klepsydry, "pustynia_legenda_sfinks": luk_sfinksa,
          "pustynia_legenda_faraon": berlo_faraona}
NAZWY = {"pustynia_legenda_klepsydra": "Młot Strażnika Klepsydry (legenda Pustyni)",
         "pustynia_legenda_sfinks": "Łuk Spojrzenia Sfinksa (Spojrzenie Sfinksa, legenda Pustyni)",
         "pustynia_legenda_faraon": "Berło Kociego Faraona (Insygnia Kociego Faraona, legenda Pustyni)"}
KLASY = {"pustynia_legenda_klepsydra": "wojownik", "pustynia_legenda_sfinks": "zwiadowca",
         "pustynia_legenda_faraon": "mag"}
RODZAJE = {"pustynia_legenda_klepsydra": "mlot", "pustynia_legenda_sfinks": "luk", "pustynia_legenda_faraon": "kostur"}
# własne pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny) — siatka `pochylenie` 17.12:
POCHYLENIE = {"pustynia_legenda_klepsydra": (-10.0, 20.0, 0.0, 0.0),   # chód +0,18, spoczynek +0,06, atak +0,07 (rodzajowy: −0,31)
              "pustynia_legenda_faraon": (0.0, 20.0, 0.0, 0.0)}       # spoczynek +0,16, chód +0,18, atak +0,16 (rodzajowy: −0,05)


def zarejestruj():
    L.IKONY.update(IKONY)
    L.BRONIE.update(BRONIE)
    L.NAZWY.update(NAZWY)
    L.KLASY.update(KLASY)
    L.AKTORZY.update({i: dict(L._AK[k]) for i, k in KLASY.items()})
    L.RODZAJE_BRONI.update(RODZAJE)
    L.POCHYLENIE.update(POCHYLENIE)


# =========================================================================== TARCZE (bronie_gladkie_tarcze.py)
T_IKONY = {"zegar_sloneczny": ((2355, 110, 2715, 475), 1.6, False, ARKUSZ_ABS)}
T_NAZWY = {"zegar_sloneczny": "Tarcza Zegara Słonecznego (legenda, Strażnik Klepsydry, Pustynia)"}
T_ZESTAWY = {"zegar_sloneczny": ("Strażnik Klepsydry", "pustynia", "legendarna")}
T_ODCHYLKI = {"zegar_sloneczny": "pęknięcia piaskowca jako płaskie ciemniejsze plamy; wskazówka jako złoty klin stojący na licu"}
P, obrot_t, kula_t, rura, polar = TT.P, TT.obrot_t, TT.kula_t, TT.rura, TT.polar


@TT.tarcza("zegar_sloneczny")
def zegar_sloneczny():
    """Tarcza Zegara Słonecznego: okrągła płyta piaskowca z grubym zaokrąglonym brzegiem (profil obrotowy), na licu
    wyryty okrąg tarczy zegara i dwanaście kresek godzin (cztery główne świecą złotem — Swiec_Piasek), w środku
    bursztynowe „słońce” i złoty klin wskazówki (gnomon) skierowany w prawo do góry jak na ikonie."""
    prof = [(0.0, 0.0), (0.48, 0.0), (0.545, 0.022), (0.57, 0.075), (0.56, 0.135), (0.525, 0.158), (0.49, 0.142),
            (0.465, 0.118), (0.3, 0.112), (0.0, 0.108)]
    cz = [obrot_t("plyta", prof, "piaskowiec", segm=48,
                  tony=[{"ton": "piaskowiec_c", "seg": [0, 1.5]}, {"ton": "piaskowiec_j", "seg": [3, 5.5]},
                        {"ton": "piaskowiec", "seg": [6, 9]}])]
    cz.append(TT.torus("okrag tarczy", (0.0, 0.0), 0.42, 0.012, 0.014, "piaskowiec_c", z=0.112, n=64, segm=6))
    swiec = []
    for h in range(12):
        k = 90.0 - 30.0 * h
        glowna = h % 3 == 0
        r0, r1 = (0.29, 0.39) if glowna else (0.33, 0.39)
        kreska = rura("godzina %d" % h, [polar(k, r0, 0.112), polar(k, r1, 0.112)], 0.018 if glowna else 0.013,
                      "neon" if glowna else "piaskowiec_c", konce=("kopula", "kopula"), segm=5)
        (swiec if glowna else cz).append(kreska)
    for k, (x, y, r, w) in enumerate(((-0.34, 0.2, 0.05, 2.2), (0.2, -0.38, 0.04, 2.6), (-0.12, -0.18, 0.03, 1.8))):
        cz.append(kula_t("skaza %d" % k, (x, y, 0.106), r, "piaskowiec_c", skala=(w, 0.12, 1.0), segm=10, n=6))
    # gnomon: złoty klin od środka ku górze w prawo, wysoki przy środku
    kier = 62.0
    pk = [polar(kier + 180, 0.04, 0.13), polar(kier, 0.1, 0.13), polar(kier, 0.2, 0.125), polar(kier, 0.3, 0.118)]
    cz.append({"typ": "loft", "nazwa": "gnomon", "punkty": [P(*q) for q in pk], "a": [0.035, 0.03, 0.022, 0.012],
               "b": [0.06, 0.05, 0.03, 0.008], "n": 2.2, "segm": 8, "szer": (0, 0, 1), "konce": ["kopula", "szpic"],
               "kopula": 0.5, "ton": "zloto", "tony": [{"ton": "zloto_j", "ny": [0.3, 1.0]}, {"ton": "zloto_c", "ny": [-1.0, -0.5]}],
               "bez_decymacji": True})
    swiec.append(kula_t("slonce", (0.0, 0.0, 0.13), 0.055, "neon", skala=(1.0, 0.6, 1.0), segm=12, n=8))
    cz += L.swiec(swiec, "Swiec_Piasek")
    cz += TT.mocowanie()
    paleta = {"piaskowiec": "D8A562", "piaskowiec_j": "EBC488", "piaskowiec_c": "A97A42", "zloto": "F0BE2E",
              "zloto_j": "FFE27A", "zloto_c": "C28A18", "neon": PIASEK, "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    siatki = {TT.idt("zegar_sloneczny"): {"budzet": 3000}, "Swiec_Piasek": {"budzet": 300, "neon": PIASEK}}
    ef = L.efekty_wzor(
        TT.idt("zegar_sloneczny"), "Tarcza Zegara Słonecznego", "Strażnik Klepsydry", "wojownik", PIASEK, "FFF1B8",
        "aura,puls,krytyk",
        {"Efekt_Orbita": L.zaczep(P(0.0, 0.0, 0.13), (0, 0, 0), "środek tarczy (słońce); rozbłysk przy bloku"),
         "Efekt_Iskry": L.zaczep(P(0.12, 0.23, 0.13), (0, 0, 0), "złote drobinki przy wskazówce (aura)"),
         "Efekt_Smuga0": L.zaczep(P(0.0, -0.55, 0.1), (0, 0, 0), "dół tarczy (zapas)"),
         "Efekt_Smuga1": L.zaczep(P(0.0, 0.55, 0.1), (0, 0, 0), "góra tarczy (zapas)")},
        {"Swiec_Piasek": {"neon": PIASEK, "puls": 0.7}}, 0.6)
    ef["rodzaj"] = "tarcza"
    return TT.opis_tarczy("zegar_sloneczny", paleta, cz, 3600, siatki, efekty=ef)


def zarejestruj_tarcze():
    TT.IKONY.update(T_IKONY)
    TT.NAZWY_PL.update(T_NAZWY)
    TT.ZESTAWY.update(T_ZESTAWY)
    TT.ODCHYLKI.update(T_ODCHYLKI)
    for s in T_IKONY:
        TT.MIECZE[s] = None                  # młot to osobny moduł; kontrola tarczy liczy ciało kota i ziemię
        TT.POCHYLENIE[TT.idt(s)] = TT.POCHYLENIE_DOM
    if "zegar_sloneczny" not in TT.Z_EFEKTAMI:
        TT.Z_EFEKTAMI = tuple(TT.Z_EFEKTAMI) + ("zegar_sloneczny",)
        TT.LEGENDY = tuple(TT.LEGENDY) + ("zegar_sloneczny",)


# =========================================================================== plansza zbiorcza setu (zbroja + broń + tarcza)
SETY = {"pustynia_legenda_klepsydra": ("Strażnik Klepsydry", "Wojownik", (0, 30, 2752, 500), "zegar_sloneczny"),
        "pustynia_legenda_sfinks": ("Spojrzenie Sfinksa", "Zwiadowca", (0, 530, 2752, 1050), None),
        "pustynia_legenda_faraon": ("Insygnia Kociego Faraona", "Mag", (0, 1030, 2752, 1510), None)}


def plansza_setu(id_):
    """Plansza zbiorcza setu do raportu: rząd ikon z arkusza, kot w zbroi (przód, tył, atak, elf), broń (model, kot
    w spoczynku i w ataku) i tarcza — z renderów ostatniej budowy (zbroje_gladkie.py wszystko, ten moduł wszystko
    i tarcze wszystko). Wynik: wynik/zbroje_gladkie/_zbiorcza_<id>.jpg."""
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    nazwa, klasa, pole, tarcza = SETY[id_]
    tmp = tempfile.gettempdir()
    rz, rb, rt = (os.path.join(tmp, k) for k in ("zbroje_gladkie_rendery", "gladkie_legendy_rendery",
                                                   "gladkie_tarcze_rendery"))
    try:
        f_t = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 34)
        f_p = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 22)
    except OSError:
        f_t = f_p = ImageFont.load_default()
    W, K = 2200, 420
    ark = Image.open(ARKUSZ_ABS).convert("RGB").crop(pole)
    ark.thumbnail((W - 40, 420), Image.LANCZOS)
    H = 80 + ark.height + 20 + 2 * (K + 46) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), "%s — legenda Pustyni (%s): ikony z arkusza Pawła i modele 3D (propozycja, jeszcze nie w grze)"
           % (nazwa, klasa), font=f_t, fill=(30, 30, 40))
    im.paste(ark, ((W - ark.width) // 2, 80))
    y = 80 + ark.height + 20
    r1 = [(os.path.join(rz, "%s_kot_czlowiek_idle_przod.jpg" % id_), "zbroja: przód"),
          (os.path.join(rz, "%s_kot_czlowiek_idle_tyl.jpg" % id_), "zbroja: tył"),
          (os.path.join(rz, "%s_kot_czlowiek_atak_bohater.jpg" % id_), "zbroja: atak"),
          (os.path.join(rz, "%s_kot_elf_idle_bohater.jpg" % id_), "zbroja: elf")]
    r2 = [(os.path.join(rb, "%s_trzy_czwarte.png" % id_), "broń: model"),
          (os.path.join(rb, "%s_kot_spoczynek.jpg" % id_), "broń: spoczynek"),
          (os.path.join(rb, "%s_kot_atak.jpg" % id_), "broń: atak")]
    if tarcza:
        r2 += [(os.path.join(rt, "tarcza_%s_trzy_czwarte.png" % tarcza), "tarcza: model"),
               (os.path.join(rt, "tarcza_%s_kot_spoczynek.jpg" % tarcza), "tarcza: na kocie")]
    for rzad in (r1, r2):
        x = 20 + (W - 40 - len(rzad) * K - (len(rzad) - 1) * 10) // 2
        for sc, podpis in rzad:
            if os.path.isfile(sc):
                ob = Image.open(sc)
                if ob.mode == "RGBA":
                    pod = Image.new("RGB", (K, K), (44, 40, 66))
                    BG._wklej(pod, ob, 0, 0, K, K)
                    ob = pod
                BG._wklej(im, ob, x, y, K, K)
            d.text((x + 4, y + K + 6), podpis, font=f_p, fill=(40, 40, 50))
            x += K + 10
        y += K + 46
    wyj = os.path.join(REPO, "swiat", "postacie", "wynik", "zbroje_gladkie", "_zbiorcza_%s.jpg" % id_)
    im.save(wyj, quality=88)
    return wyj


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv and argv[0] == "zestaw":                       # zestaw <id>: plansza zbiorcza setu
        print(os.path.relpath(plansza_setu(argv[1]), REPO))
        sys.exit(0)
    if argv and argv[0] == "tarcze":
        zarejestruj_tarcze()
        argv = argv[1:]
        if "--tylko" not in argv:
            argv += ["--tylko", ",".join(T_IKONY)]
        sys.exit(TT.main(argv))
    zarejestruj()
    if "--tylko" not in argv:
        argv += ["--tylko", ",".join(BRONIE)]
    sys.exit(L.main(argv))
