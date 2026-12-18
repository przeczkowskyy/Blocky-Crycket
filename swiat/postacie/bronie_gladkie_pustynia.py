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

# --- epickie (Lv 38, D-299): arkusz pustynia_epickie.jpg, prawa kolumna (korbacz, łuk, kostur)
ARKUSZ_E = os.path.join("..", "przedmioty_pustynia", "pustynia_epickie.jpg")
ARKUSZ_E_ABS = os.path.join(REPO, "assets", "refs", "przedmioty_pustynia", "pustynia_epickie.jpg")
IKONY_E = {
    "pustynia_epik_skarabeusz": (ARKUSZ_E, (2020, 70, 2340, 500), 1.6),     # rząd 1: korbacz — kula z piasku na łańcuchu
    "pustynia_epik_cierniogon": (ARKUSZ_E, (2260, 500, 2700, 1040), 1.6),   # rząd 2: łuk z kaktusowych kulek
    "pustynia_epik_piaskowir": (ARKUSZ_E, (2285, 1030, 2740, 1515), 1.6),   # rząd 3: kostur z piaskową planetą
}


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
    g = globals()
    _punkty_kontroli_bez_orbity()
    bron, naz, kl, rod, poch = (dict(BRONIE), dict(NAZWY), dict(KLASY), dict(RODZAJE), dict(POCHYLENIE))
    L.IKONY.update(IKONY)
    L.IKONY.update(IKONY_E)
    L.IKONY.update(g.get("IKONY_R", {}))
    L.IKONY.update(g.get("IKONY_Z", {}))             # Karol 18.12 (zadanie: zwykłe Pustyni)
    bron.update(g.get("BRONIE_E", {}))
    bron.update(g.get("BRONIE_R", {}))
    bron.update(g.get("BRONIE_Z", {}))
    naz.update(g.get("NAZWY_E", {}))
    naz.update(g.get("NAZWY_R", {}))
    naz.update(g.get("NAZWY_Z", {}))
    kl.update(g.get("KLASY_E", {}))
    kl.update(g.get("KLASY_R", {}))
    kl.update(g.get("KLASY_Z", {}))
    rod.update(g.get("RODZAJE_E", {}))
    rod.update(g.get("RODZAJE_R", {}))
    rod.update(g.get("RODZAJE_Z", {}))
    poch.update(g.get("POCHYLENIE_E", {}))
    poch.update(g.get("POCHYLENIE_R", {}))
    poch.update(g.get("POCHYLENIE_Z", {}))
    L.BRONIE.update(bron)
    L.NAZWY.update(naz)
    L.KLASY.update(kl)
    L.AKTORZY.update({i: dict(L._AK[k]) for i, k in kl.items()})
    L.RODZAJE_BRONI.update(rod)
    L.POCHYLENIE.update(poch)
    if "alfa_ikony_e" in g:
        L.alfa_ikony = g["alfa_ikony_e"]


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
    TT.IKONY.update(globals().get("T_IKONY_E", {}))
    TT.IKONY.update(globals().get("T_IKONY_R", {}))
    TT.IKONY.update(globals().get("T_IKONY_Z", {}))             # Karol 18.12 (zadanie: zwykłe Pustyni)
    TT.NAZWY_PL.update(T_NAZWY)
    TT.NAZWY_PL.update(globals().get("T_NAZWY_E", {}))
    TT.NAZWY_PL.update(globals().get("T_NAZWY_R", {}))
    TT.NAZWY_PL.update(globals().get("T_NAZWY_Z", {}))
    TT.ZESTAWY.update(T_ZESTAWY)
    TT.ZESTAWY.update(globals().get("T_ZESTAWY_E", {}))
    TT.ZESTAWY.update(globals().get("T_ZESTAWY_R", {}))
    TT.ZESTAWY.update(globals().get("T_ZESTAWY_Z", {}))
    TT.ODCHYLKI.update(T_ODCHYLKI)
    TT.ODCHYLKI.update(globals().get("T_ODCHYLKI_E", {}))
    TT.ODCHYLKI.update(globals().get("T_ODCHYLKI_R", {}))
    TT.ODCHYLKI.update(globals().get("T_ODCHYLKI_Z", {}))
    for s in list(T_IKONY) + list(globals().get("T_IKONY_E", {})) + list(globals().get("T_IKONY_R", {})) + list(globals().get("T_IKONY_Z", {})):
        TT.MIECZE[s] = None                  # młot to osobny moduł; kontrola tarczy liczy ciało kota i ziemię
        TT.POCHYLENIE[TT.idt(s)] = TT.POCHYLENIE_DOM
    if "zegar_sloneczny" not in TT.Z_EFEKTAMI:
        TT.Z_EFEKTAMI = tuple(TT.Z_EFEKTAMI) + ("zegar_sloneczny",)
        TT.LEGENDY = tuple(TT.LEGENDY) + ("zegar_sloneczny",)
    for s in globals().get("T_IKONY_E", {}):
        if s not in TT.Z_EFEKTAMI:
            TT.Z_EFEKTAMI = tuple(TT.Z_EFEKTAMI) + (s,)


# =========================================================================== plansza zbiorcza setu (zbroja + broń + tarcza)
SETY = {"pustynia_legenda_klepsydra": ("Strażnik Klepsydry", "Wojownik", (0, 30, 2752, 500), "zegar_sloneczny"),
        "pustynia_legenda_sfinks": ("Spojrzenie Sfinksa", "Zwiadowca", (0, 530, 2752, 1034), None),
        "pustynia_legenda_faraon": ("Insygnia Kociego Faraona", "Mag", (0, 1046, 2752, 1510), None)}


SETY_E = {"pustynia_epik_skarabeusz": ("Pancerz Skarabeusza", "Wojownik", (0, 30, 2752, 500), "zwiniety_skarabeusz"),
          "pustynia_epik_cierniogon": ("Strój Cierniogona", "Zwiadowca", (0, 500, 2752, 1030), None),
          "pustynia_epik_piaskowir": ("Szaty Piaskowira", "Mag", (0, 1042, 2752, 1530), None)}


def plansza_setu(id_):
    """Plansza zbiorcza setu do raportu: rząd ikon z arkusza, kot w zbroi (przód, tył, atak, elf), broń (model, kot
    w spoczynku i w ataku) i tarcza — z renderów ostatniej budowy (zbroje_gladkie.py wszystko, ten moduł wszystko
    i tarcze wszystko). Wynik: wynik/zbroje_gladkie/_zbiorcza_<id>.jpg."""
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    epik = id_ in SETY_E
    zwykly = id_ in globals().get("SETY_Z", {})
    rzadki = id_ in globals().get("SETY_R", {})
    if zwykly:
        nazwa, klasa, pole, tarcza, ark_abs = SETY_Z[id_]
    elif rzadki:
        nazwa, klasa, pole, tarcza, ark_abs = SETY_R[id_]
    else:
        nazwa, klasa, pole, tarcza = (SETY_E if epik else SETY)[id_]
        ark_abs = ARKUSZ_E_ABS if epik else ARKUSZ_ABS
    tmp = tempfile.gettempdir()
    rz, rb, rt = (os.path.join(tmp, k) for k in ("zbroje_gladkie_rendery", "gladkie_legendy_rendery",
                                                   "gladkie_tarcze_rendery"))
    try:
        f_t = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 34)
        f_p = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 22)
    except OSError:
        f_t = f_p = ImageFont.load_default()
    W, K = 2200, 420
    ark = Image.open(ark_abs).convert("RGB").crop(pole)
    ark.thumbnail((W - 40, 420), Image.LANCZOS)
    H = 80 + ark.height + 20 + 2 * (K + 46) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), "%s — %s Pustyni (%s): ikony z arkusza Pawła i modele 3D (propozycja, jeszcze nie w grze)"
           % (nazwa, "zwykły" if zwykly else ("rzadki" if rzadki else ("epik" if epik else "legenda")), klasa), font=f_t, fill=(30, 30, 40))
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



# =========================================================================== SETY EPICKIE (Lv 38, D-299)
# Arkusz pustynia_epickie.jpg (seed 4404), prawa kolumna: Piaskowy Korbacz (Pancerz Skarabeusza), Łuk z Kaktusowych
# Kulek (Strój Cierniogona), Kostur z Piaskową Planetą (Szaty Piaskowira) i tarcza Zwinięty Skarabeusz. Efekt epicki
# jak w Lesie: tylko mały fioletowy ametyst (Swiec_Ametyst, sam puls), bez orbit.
from swiat.postacie import bronie_gladkie_las_epickie as LE  # noqa: E402

NEON_E = LE.NEON
SW_E = LE.SW
_romb = LE._romb


def _kulka(nazwa, c, r, ton, tony=None, skala=(1.0, 1.0, 1.0), segm=14, n=9, siatka=None, **kw):
    d = {"typ": "obrot", "nazwa": nazwa, "profil": L.kula_prof(_r(r), n), "srodek": [_r(v) for v in c], "segm": segm,
         "skala": tuple(skala), "ton": ton, "tony": tony or [], "bez_decymacji": True}
    if siatka:
        d["siatka"] = siatka
    d.update(kw)
    return d


def _petla(nazwa, pts, r, ton, tony=None, segm=6):
    """Zamknięta pętla (ogniwo, obręcz) z rurki o promieniu r."""
    return BB.rurka(nazwa, pts, r, ton, tony, konce=("otwarty", "otwarty"), segm=segm, bez_decymacji=True)


def _kwiat(nazwa, K, R, nrm, rozm, ton_p, ton_pj, ton_s, ile=5):
    """Kwiatek na kuli (środek K, promień R): pierścień kulek-płatków w płaszczyźnie stycznej do kierunku nrm."""
    import numpy as np
    n = np.array(nrm, float)
    n /= np.linalg.norm(n)
    u = np.cross(n, [0.0, 1.0, 0.0])
    if np.linalg.norm(u) < 1e-3:
        u = np.array([1.0, 0.0, 0.0])
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    p0 = np.array(K, float) + n * R * 0.985
    wyn = []
    for i in range(ile):
        a = 2.0 * math.pi * i / ile
        c = p0 + (math.cos(a) * u + math.sin(a) * v) * rozm
        wyn.append(_kulka("%s płatek %d" % (nazwa, i), c, rozm * 0.62, ton_p, [{"ton": ton_pj, "ny": [0.35, 1.0]}],
                          segm=7, n=4))
    wyn.append(_kulka(nazwa + " środek", p0 + n * rozm * 0.18, rozm * 0.42, ton_s, segm=7, n=4))
    return wyn


# ---------------------------------------------------------------------------- WOJOWNIK: Piaskowy Korbacz
KORBACZ_K = (-1.2, 0.42, 0.0)           # środek piaskowej kuli
KORBACZ_R = 0.44


def korbacz():
    """Piaskowy Korbacz: fioletowa rękojeść z ciemną spiralą i stalowymi nasadkami, stalowy łańcuch (osiem ogniw
    na łuku nad rękojeścią, ogniwa na przemian bokiem i przodem) i kula z piasku z kwiatkami (pomarańczowe, turkusowe;
    z obu stron) na końcu — kula na zewnątrz łapy (−X), jak na ikonie. Dwa małe ametysty w owijce rękojeści świecą
    (Swiec_Ametyst). Chwyt w połowie rękojeści."""
    import numpy as np
    wyn = []
    K, R = KORBACZ_K, KORBACZ_R
    wyn.append({"typ": "loft", "nazwa": "rekojesc", "punkty": [[0.0, -0.4, 0.0], [0.0, 0.02, 0.0], [0.0, 0.44, 0.0]],
                "a": 0.08, "b": 0.08, "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"],
                "ton": "owijka", "tony": [{"ton": "owijka_jasna", "kat": [150, 215]}], "bez_decymacji": True})
    pts = []
    ile, zw = 40, 2.6
    for i in range(ile + 1):
        t = i / float(ile)
        k = 2.0 * math.pi * zw * t
        pts.append([math.cos(k) * 0.083, -0.36 + 0.76 * t, math.sin(k) * 0.083])
    wyn.append(BB.rurka("spirala", pts, 0.012, "owijka_ciemna", konce=("kopula", "kopula"), segm=4, bez_decymacji=True))
    st = [{"ton": "stal_jasna", "seg": [2, 3.5]}, {"ton": "stal_ciemna", "seg": [0, 1.2]}]
    wyn.append({"typ": "obrot", "nazwa": "glowica", "profil": [[0.0, -0.08], [0.1, -0.07], [0.12, 0.0], [0.1, 0.07],
                                                                   [0.0, 0.08]], "srodek": [0.0, -0.44, 0.0],
                "segm": 14, "ton": "stal", "tony": st, "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "nasadka", "profil": [[0.0, -0.08], [0.115, -0.07], [0.125, 0.0],
                                                                  [0.105, 0.07], [0.0, 0.085]],
                "srodek": [0.0, 0.5, 0.0], "segm": 16, "ton": "stal", "tony": st, "bez_decymacji": True})
    wyn.append(_kulka("kolnierz", [0.0, 0.43, 0.0], 0.1, "stal", skala=(1.0, 0.32, 1.0), segm=14, n=6))
    # łańcuch: łuk Beziera od nasadki nad rękojeścią do uszka na kuli
    A, C, B = np.array([0.0, 0.62]), np.array([-0.2, 1.5]), np.array([K[0], K[1] + R + 0.05])
    nl = 9
    for i in range(nl):
        t = (i + 0.5) / nl
        pt = (1 - t) ** 2 * A + 2 * t * (1 - t) * C + t ** 2 * B
        tg = 2 * (1 - t) * (C - A) + 2 * t * (B - C)
        tg /= np.linalg.norm(tg)
        nr = np.array([-tg[1], tg[0]])
        if i % 2 == 0:
            e1, e2 = np.array([tg[0], tg[1], 0.0]), np.array([0.0, 0.0, 1.0])
        else:
            e1, e2 = np.array([tg[0], tg[1], 0.0]), np.array([nr[0], nr[1], 0.0])
        c3 = np.array([pt[0], pt[1], 0.0])
        ring = [list(c3 + e1 * 0.115 * math.cos(2 * math.pi * j / 14.0) + e2 * 0.062 * math.sin(2 * math.pi * j / 14.0))
                for j in range(15)]
        wyn.append(_petla("ogniwo %d" % i, ring, 0.026, "stal", [{"ton": "stal_jasna", "ny": [0.5, 1.0]}], segm=5))
    wyn.append(_petla("uszko", [[K[0] + 0.07 * math.cos(2 * math.pi * j / 18.0), K[1] + R + 0.02 + 0.07 * math.sin(2 * math.pi * j / 18.0), 0.0]
                                for j in range(19)], 0.03, "stal_ciemna"))
    # kula z piasku
    wyn.append({"typ": "obrot", "nazwa": "kula piasku", "profil": BB.kula(R, 12), "srodek": list(K), "segm": 20,
                "ton": "piasek", "tony": [{"ton": "piasek_j", "ny": [0.5, 1.0]}, {"ton": "piasek_c", "ny": [-1.0, -0.55]}],
                "bez_decymacji": True})
    for n_, (nrm, rz, p, pj, s_) in enumerate((((-0.3, 0.35, 0.88), 0.085, "kwiat_p", "kwiat_pj", "kwiat_s"),
                                               ((0.38, -0.38, 0.84), 0.075, "kwiat_t", "kwiat_tj", "kwiat_s"),
                                               ((0.78, 0.52, 0.35), 0.06, "kwiat_p", "kwiat_pj", "kwiat_s"),
                                               ((-0.85, -0.2, 0.45), 0.05, "kwiat_t", "kwiat_tj", "kwiat_s"),
                                               ((0.3, 0.3, -0.9), 0.085, "kwiat_p", "kwiat_pj", "kwiat_s"),
                                               ((-0.4, -0.4, -0.82), 0.075, "kwiat_t", "kwiat_tj", "kwiat_s"))):
        wyn += _kwiat("kwiat %d" % n_, K, R, nrm, rz, p, pj, s_)
    # ametysty w owijce (świecą)
    sw = [_romb("ametyst %+d" % zn, [0.0, 0.28, zn * 0.085], 0.05, 0.085, "neon", 0.55, SW_E) for zn in (1, -1)]
    wyn += sw
    paleta = {"owijka": "8A4CC8", "owijka_jasna": "B07CEB", "owijka_ciemna": "4B2A78", "stal": "9AA2AC",
              "stal_jasna": "D0D6DE", "stal_ciemna": "6A727C", "piasek": "E0B878", "piasek_j": "F2D79E",
              "piasek_c": "B48A50", "kwiat_p": "F28A2E", "kwiat_pj": "FFB45A", "kwiat_t": "3EC8C0",
              "kwiat_tj": "7EEDE4", "kwiat_s": "FFD65A", "neon": NEON_E}
    id_ = "pustynia_epik_skarabeusz"
    opis = {"id": id_, "klucz": id_, "paleta": paleta, "budzet": 3800, "czesci": wyn, "zaczep": "RightGripAttachment",
            "skala_px": 1.0,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, 20), "kamera": (-0.45, 0.2, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 75, 20), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-20, -35, 15), "kamera": (-0.3, 0.1, 1.0)}]}
    opis["siatki"] = {id_: {"budzet": 3800}, SW_E: {"budzet": 150, "neon": NEON_E}}
    opis["efekty"] = LE._ef(
        id_, "Piaskowy Korbacz", "Pancerz Skarabeusza", "wojownik", "puls,smuga",
        {"Efekt_Orbita": L.zaczep(K, (0, 0, 0), "środek piaskowej kuli"),
         "Efekt_Iskry": L.zaczep([0.0, 0.28, 0.1], (0, 0, 0), "ametyst w owijce rękojeści"),
         "Efekt_Smuga0": L.zaczep([K[0] - R, K[1], 0.0], (0, 0, 0), "zewnętrzny brzeg kuli"),
         "Efekt_Smuga1": L.zaczep([K[0] + R, K[1], 0.0], (0, 0, 0), "wewnętrzny brzeg kuli")},
        {SW_E: {"neon": NEON_E, "puls": 0.6}}, 0.55)
    return opis


# ---------------------------------------------------------------------------- ZWIADOWCA: Łuk z Kaktusowych Kulek
PUNKTY_LUK_E = {"cieciwa_x": 322, "y0": 105, "y1": 660, "y_chwytu": 380.0, "owijka": (330, 432),
                "kulki": ((145, 26), (180, 30), (232, 36), (290, 42), (465, 42), (528, 40), (585, 32), (626, 24)),
                "kwiaty": (105, 660)}


def alfa_ikony_e(id_, rgb):
    """Sylwetka bez fioletowej poświaty (cięciwa łuku, pętle wokół planety kostura); Wojownik: jak legendy."""
    if id_ not in ("pustynia_epik_cierniogon", "pustynia_epik_piaskowir"):
        return _STARA_ALFA_E(id_, rgb)
    import cv2
    import numpy as np
    H, S, V = L._vs(rgb)
    niebg = ~((V > 0.82) & (S < 0.25))
    poswiata = (H > 250) & (H < 320) & (V > 0.62) & (S < 0.55)
    m = (niebg & ~poswiata).astype(np.uint8)
    k = 5 if id_ == "pustynia_epik_cierniogon" else 9
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return L._najw(m.astype(bool))


_STARA_ALFA_E = L.alfa_ikony


def luk_cierniogona():
    """Łuk z Kaktusowych Kulek: łęczysko z ikony (środek maski wiersz po wierszu, szablon BB.luk) pod kulkami
    kaktusa (osiem zielonych kulek, jak na ikonie: najgrubsze przy majdanie), fioletowa owijka majdanu z ciemną
    spiralą, na obu końcach różowo-fioletowy kwiat (osiem płatków, w płaszczyźnie łuku) z turkusową kulką;
    środki kwiatów świecą (Swiec_Ametyst), fioletowa cięciwa jako osobny obiekt (w grze dwa odcinki).
    Chwyt na majdanie."""
    import cv2
    import numpy as np
    P = PUNKTY_LUK_E
    id_ = "pustynia_epik_cierniogon"

    def maska(im):
        a = (im[..., 3] > 128).astype(np.uint8)
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(bool)
        rgb = im[..., :3].astype(int)
        mint = (rgb[..., 1] > rgb[..., 0] + 25)
        wiersze = np.zeros(a.shape, bool)
        wiersze[168:620] = True
        return a & (wiersze | mint) & (np.arange(a.shape[1])[None, :] > P["cieciwa_x"] + 10)

    def cieciwa(im, m):
        return float(P["cieciwa_x"]), float(P["y0"]), float(P["y1"])

    ctx = {}

    def ozdoby(c):
        S, sc, pr = c["S"], c["sciezka"], c["promien"]
        Ys = np.array([q[1] for q in sc])
        zs = np.array([q[0] for q in sc])
        o = np.argsort(Ys)
        wyn = []
        for n, (y, rpx) in enumerate(P["kulki"]):
            Y = S.y(y)
            z = float(np.interp(Y, Ys[o], zs[o]))
            r = S.d(rpx) * 1.02
            wyn.append(_kulka("kulka %d" % n, [0.0, Y, z], r, "kaktus",
                              [{"ton": "kaktus_j", "ny": [0.45, 1.0]}, {"ton": "kaktus_c", "ny": [-1.0, -0.6]}],
                              segm=16, n=9))
        # kwiaty na końcach (płatki w płaszczyźnie łuku YZ, grubość wzdłuż X); środki świecą
        swiec = []
        zc = S.x(P["cieciwa_x"])
        for k, yk in enumerate(P["kwiaty"]):
            Y = S.y(yk)
            sg = 1.0 if k == 0 else -1.0
            for i in range(8):
                a = math.radians(45.0 * i + 12.0 + (0 if k == 0 else 20))
                dz, dy = math.cos(a), math.sin(a)
                dl = 0.2 if i % 2 == 0 else 0.17
                ton = "kwiat" if i % 2 == 0 else "kwiat_f"
                x0 = 0.0 if i % 2 == 0 else -0.012
                p0 = [x0, Y + dy * 0.035, zc + dz * 0.035]
                sr = [x0, Y + dy * dl * 0.55, zc + dz * dl * 0.55]
                p1 = [x0, Y + dy * dl, zc + dz * dl]
                wyn.append({"typ": "loft", "nazwa": "platek %d.%d" % (k, i),
                            "punkty": [[_r(v) for v in q] for q in (p0, sr, p1)], "a": 0.02,
                            "b": [0.03, 0.062, 0.012], "n": 2.2, "segm": 8,
                            "szer": (1, 0, 0), "konce": ["kopula", "szpic"],
                            "kopula": 0.4, "ton": ton, "tony": [{"ton": ton + "_j", "t": [0.5, 1.0]}],
                            "bez_decymacji": True})
            wyn.append(_kulka("srodek kwiatu %d" % k, [0.0, Y, zc], 0.062, "kaktus_j", segm=12, n=6))
            swiec.append(_kulka("oczko %d" % k, [0.0, Y, zc], 0.04, "neon", skala=(1.5, 1.0, 1.0), segm=10, n=6))
        ctx["gora"] = [0.0, S.y(P["kwiaty"][0]), zc]
        return wyn + L.swiec(swiec, SW_E)
    paleta = {"leczysko": "6F5A8A", "lesk": "A88AC8", "cien": "4B3A66", "kaktus": "8ED8B8", "kaktus_j": "C4F7E0",
              "kaktus_c": "4FA088", "owijka": "8A4CC8", "owijka_ciemna": "4B2A78", "kwiat": "F25BA0",
              "kwiat_j": "FF9CC8", "kwiat_f": "9A5CE0", "kwiat_f_j": "C29CF2", "cieciwa": "A25CF0", "neon": NEON_E}
    opis = BB.luk(id_, id_, 2.0, maska, cieciwa, y_chwytu=P["y_chwytu"], konce=(None, None), ozdoby=ozdoby,
                  paleta=paleta, budzet=3600, grubosc=0.55, rmin=0.04,
                  tony=lambda c: [{"ton": "lesk", "kat": [60, 100]}],
                  owijka={"od": P["owijka"][0], "do": P["owijka"][1], "ton": "owijka", "pas": "owijka_ciemna", "n": 6,
                          "grubosc": 0.014}, cieciwa_r=0.013)
    opis["siatki"] = {id_: {"budzet": 3600}, SW_E: {"budzet": 200, "neon": NEON_E}}
    opis["efekty"] = LE._ef(
        id_, "Łuk z Kaktusowych Kulek", "Strój Cierniogona", "zwiadowca", "puls,smuga",
        {"Efekt_Orbita": L.zaczep(ctx["gora"], (0, 0, 0), "kwiat na górnym końcu (świeci)"),
         "Efekt_Iskry": L.zaczep(ctx["gora"], (0, 0, 0), "oczko kwiatu"),
         "Efekt_Smuga0": L.zaczep((0.0, 0.0, -0.05), (0, 0, 0), "początek smugi strzału: cięciwa w majdanie"),
         "Efekt_Smuga1": L.zaczep((0.0, 0.0, 0.45), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")},
        {SW_E: {"neon": NEON_E, "puls": 0.6}}, 0.5)
    return L.cieciwa_osobno(opis, id_)


# ---------------------------------------------------------------------------- MAG: Kostur z Piaskową Planetą
PLANETA = (0.0, 1.42, 0.0)
PLANETA_R = 0.39


def kostur_piaskowira():
    """Kostur z Piaskową Planetą: proste drzewce z drewna z jasną wstęgą pod miseczką, na dole złota obrączka i fioletowy
    kryształ-szpic (świeci — Swiec_Ametyst), na górze miseczka z kępą różowych, turkusowych i fioletowych kryształów
    i kula z piasku z pierścieniem jak planeta (dwa kryształki na pierścieniu i na kuli). Chwyt w ok. 37% długości od
    dołu (na drzewcu przy stopie kota), oś w +Y."""
    wyn = []
    wyn.append({"typ": "loft", "nazwa": "drzewce", "punkty": [[0.0, -0.42, 0.0], [0.0, 0.2, 0.0], [0.0, 0.8, 0.0]],
                "a": [0.066, 0.07, 0.074], "b": [0.066, 0.07, 0.074], "n": 2.0, "segm": 14, "szer": (1, 0, 0),
                "konce": ["plaski", "plaski"], "ton": "drewno",
                "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [330, 30]}],
                "bez_decymacji": True})
    for k, (y, dy) in enumerate(((-0.2, 0.16), (0.1, 0.2), (0.48, 0.14))):       # żyłki drewna: ciemne zygzaki
        pts = [[0.074 * math.cos(math.radians(100 + 18 * j)), y + dy * j / 4.0, 0.074 * math.sin(math.radians(100 + 18 * j))
                + (0.0 if j % 2 == 0 else 0.0)] for j in range(5)]
        pts = [[0.072 * math.cos(math.radians(80 + (14 if j % 2 else -6))), y + dy * j / 4.0,
                0.072 * math.sin(math.radians(80 + (14 if j % 2 else -6)))] for j in range(5)]
        wyn.append(BB.rurka("zylka %d" % k, pts, 0.008, "drewno_ciemne", konce=("kopula", "kopula"), segm=4,
                            bez_decymacji=True))
    zl = [{"ton": "zloto_jasne", "seg": [2, 3.5]}, {"ton": "zloto_ciemne", "seg": [0, 1.2]}]
    wyn.append({"typ": "obrot", "nazwa": "obraczka", "profil": [[0.0, -0.06], [0.105, -0.06], [0.115, 0.0],
                                                                  [0.105, 0.06], [0.0, 0.06]], "srodek": [0.0, -0.42, 0.0],
                "segm": 16, "ton": "zloto", "tony": zl, "bez_decymacji": True})
    wyn.append(_romb("szpic", [0.0, -0.69, 0.0], 0.11, 0.27, "neon", 1.0, SW_E))
    # miseczka na szczycie (rozchylona, z jasną wstęgą) i kępa kryształów
    wyn.append({"typ": "obrot", "nazwa": "miseczka",
                "profil": [[0.0, 0.0], [0.07, 0.0], [0.085, 0.06], [0.12, 0.13], [0.2, 0.22], [0.215, 0.255],
                           [0.19, 0.265], [0.0, 0.2]], "srodek": [0.0, 0.76, 0.0], "segm": 18, "ton": "drewno_j",
                "tony": [{"ton": "drewno", "seg": [0, 2]}, {"ton": "zloto", "seg": [5, 7]}], "bez_decymacji": True})
    pts = []
    for i in range(41):
        t = i / 40.0
        k = 2.0 * math.pi * 1.3 * t
        r = 0.082 + 0.1 * t
        pts.append([math.cos(k) * r * 1.04, 0.79 + 0.14 * t, math.sin(k) * r * 1.04])
    wyn.append(BB.rurka("wstega", pts, 0.025, "wstega", konce=("kopula", "kopula"), segm=5, bez_decymacji=True))
    for n, (x, y, z, tilt, r, h, ton) in enumerate(((0.0, 1.14, 0.0, 0, 0.1, 0.36, "kr_rozowy"),
                                                    (-0.17, 1.08, 0.04, 30, 0.085, 0.3, "kr_turkus"),
                                                    (0.17, 1.08, 0.04, -30, 0.085, 0.3, "kr_fiolet"),
                                                    (0.0, 1.06, 0.17, 0, 0.075, 0.26, "kr_turkus"),
                                                    (0.06, 1.06, -0.16, 0, 0.075, 0.26, "kr_rozowy"))):
        wyn.append({"typ": "obrot", "nazwa": "krysztal %d" % n, "profil": [[0.0, -h], [r, -h * 0.3], [r, h * 0.3], [0.0, h]],
                    "srodek": [x, y, z], "rot": (0, 0, tilt), "segm": 6, "ton": ton,
                    "tony": [{"ton": ton + "_j", "ny": [0.3, 1.0]}], "bez_decymacji": True})
    # planeta z piasku z pierścieniem
    cx, cy, cz = PLANETA
    wyn.append(_kulka("planeta", PLANETA, PLANETA_R, "piasek",
                      [{"ton": "piasek_j", "ny": [0.45, 1.0]}, {"ton": "piasek_c", "ny": [-1.0, -0.5]}], segm=22, n=12))
    t_, f_ = math.radians(18.0), math.radians(24.0)
    e1 = (math.cos(t_), math.sin(t_), 0.0)
    e2 = (-math.sin(t_) * math.sin(f_), math.cos(t_) * math.sin(f_), math.cos(f_))
    Rr = 0.6
    pk = lambda a, rr=Rr: [cx + rr * (math.cos(a) * e1[0] + math.sin(a) * e2[0]),           # noqa: E731
                           cy + rr * (math.cos(a) * e1[1] + math.sin(a) * e2[1]),
                           cz + rr * (math.cos(a) * e1[2] + math.sin(a) * e2[2])]
    wyn.append(_petla("pierscien", [pk(2.0 * math.pi * j / 40.0) for j in range(41)], 0.05, "pierscien",
                      [{"ton": "pierscien_j", "ny": [0.5, 1.0]}], segm=8))
    for n, (a, ton, h) in enumerate(((0.35, "kr_turkus", 0.15), (math.pi + 0.5, "kr_rozowy", 0.15))):
        q = pk(a, Rr)
        wyn.append({"typ": "obrot", "nazwa": "krysztalek pierscienia %d" % n,
                    "profil": [[0.0, -h], [0.045, -h * 0.3], [0.045, h * 0.3], [0.0, h]], "srodek": q,
                    "rot": (0, 0, -25 if n == 0 else 25), "segm": 6, "ton": ton, "tony": [{"ton": ton + "_j", "ny": [0.3, 1.0]}],
                    "bez_decymacji": True})
    for n, (x, y, tilt, ton) in enumerate(((0.16, cy + PLANETA_R - 0.01, -22, "kr_rozowy"), (-0.14, cy + PLANETA_R - 0.03, 24, "kr_turkus"))):
        wyn.append({"typ": "obrot", "nazwa": "krysztalek planety %d" % n,
                    "profil": [[0.0, -0.13], [0.04, -0.04], [0.04, 0.04], [0.0, 0.13]], "srodek": [x, y + 0.07, 0.0],
                    "rot": (0, 0, tilt), "segm": 6, "ton": ton, "tony": [{"ton": ton + "_j", "ny": [0.3, 1.0]}],
                    "bez_decymacji": True})
    paleta = {"drewno": "8A5E3A", "drewno_jasne": "B07F52", "drewno_ciemne": "5E3E24", "drewno_j": "C9A15E",
              "wstega": "E8CF94", "zloto": "E0A030", "zloto_jasne": "FFD870", "zloto_ciemne": "B07818",
              "piasek": "E8D3A8", "piasek_j": "F7EBCC", "piasek_c": "C2A576", "pierscien": "D9B878",
              "pierscien_j": "F0D79A", "kr_rozowy": "E24CC4", "kr_rozowy_j": "FF8EE6", "kr_turkus": "4CD8D8",
              "kr_turkus_j": "9AF4F0", "kr_fiolet": "9A5CE0", "kr_fiolet_j": "C29CF2", "neon": NEON_E}
    id_ = "pustynia_epik_piaskowir"
    opis = {"id": id_, "klucz": id_, "paleta": paleta, "budzet": 3800, "czesci": wyn, "zaczep": "RightGripAttachment",
            "skala_px": 1.0,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 80, 0), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-15, -40, 0), "kamera": (0.0, 0.2, 1.0)}]}
    opis["siatki"] = {id_: {"budzet": 3800}, SW_E: {"budzet": 150, "neon": NEON_E}}
    opis["efekty"] = LE._ef(
        id_, "Kostur z Piaskową Planetą", "Szaty Piaskowira", "mag", "puls,aura",
        {"Efekt_Orbita": L.zaczep(PLANETA, (0, 0, 0), "środek piaskowej planety"),
         "Efekt_Iskry": L.zaczep(PLANETA, (0, 0, 0), "iskry wokół planety (aura)"),
         "Efekt_Smuga0": L.zaczep([0.0, 0.9, 0.0], (0, 0, 0), "dół smugi (zapas)"),
         "Efekt_Smuga1": L.zaczep([0.0, 1.9, 0.0], (0, 0, 0), "góra smugi (zapas)")},
        {SW_E: {"neon": NEON_E, "puls": 0.6}}, 0.55)
    return opis


# ---------------------------------------------------------------------------- tarcza: Zwinięty Skarabeusz
T_IKONY_E = {"zwiniety_skarabeusz": ((2385, 65, 2705, 485), 1.6, False, ARKUSZ_E_ABS)}
T_NAZWY_E = {"zwiniety_skarabeusz": "Zwinięty Skarabeusz (epik, Pancerz Skarabeusza, Pustynia)"}
T_ZESTAWY_E = {"zwiniety_skarabeusz": ("Pancerz Skarabeusza", "pustynia", "epicka")}
T_ODCHYLKI_E = {"zwiniety_skarabeusz": "kwiatu i kropek na pancerzu brak; tarcza o skali 0,8 ikony (nogi i czułki mieszczą się w obrysie)"}
FT = 0.8                          # skala tarczy względem ikony: nogi i czułki w obrysie okrągłej tarczy


@TT.tarcza("zwiniety_skarabeusz")
def zwiniety_skarabeusz():
    """Zwinięty Skarabeusz: wypukły pancerz z miedzi (elipsoida z rowkiem elytr pośrodku, przedplecze jako uniesiona
    płyta), ciemna głowa z dwiema zakrzywionymi żuwaczkami, trzy pary nóg (przednie podniesione) i fioletowy okrągły
    ametyst w miedzianej obwódce na prawej elitrze (Swiec_Ametyst — świeci). Skala 0,8 ikony: nogi mieszczą się
    w okręgu tarczy."""
    a = FT

    def zs(x, y):                                     # wysokość pancerza nad tylną płaszczyzną w punkcie (x, y)
        u = (x / (0.5 * a * 0.9)) ** 2 + ((y + 0.05 * a) / (0.5 * a * 1.12)) ** 2
        return 0.17 * a + 0.17 * a * math.sqrt(max(0.0, 1.0 - min(u, 1.0)))
    cz = [kula_t("korpus", (0.0, -0.05 * a, 0.17 * a), 0.5 * a, "miedz", skala=(0.9, 0.34, 1.12), segm=30, n=14,
                 tony=[{"ton": "miedz_j", "ny": [0.5, 1.0]}, {"ton": "miedz_c", "ny": [-1.0, -0.4]}])]
    cz.append(kula_t("przedplecze", (0.0, 0.36 * a, zs(0.0, 0.36 * a) - 0.03 * a), 0.3 * a, "miedz_j",
                     skala=(1.25, 0.3, 0.62), segm=22, n=10, tony=[{"ton": "miedz", "ny": [-1.0, 0.1]}]))
    # rowek elytr
    cz.append(rura("rowek", [(0.0, y * a, zs(0.0, y * a) + 0.004) for y in (0.2, 0.0, -0.2, -0.4, -0.52)], 0.011 * a * 1.4,
                   "miedz_c", konce=("kopula", "kopula"), segm=5))
    cz.append(rura("linia przedplecza", [(x * a, 0.22 * a, zs(x * a, 0.22 * a) + 0.004) for x in (-0.3, -0.15, 0.0, 0.15, 0.3)],
                   0.011 * a * 1.2, "miedz_c", konce=("kopula", "kopula"), segm=5))
    # głowa i żuwaczki
    cz.append(kula_t("glowa", (0.0, 0.53 * a, 0.14 * a), 0.2 * a, "glowa", skala=(1.35, 0.75, 0.85), segm=18, n=9,
                     tony=[{"ton": "glowa_j", "ny": [0.5, 1.0]}]))
    for zn in (1, -1):
        r = rura("zuwaczka %+d" % zn, [(zn * 0.1 * a, 0.62 * a, 0.2 * a), (zn * 0.2 * a, 0.7 * a, 0.19 * a),
                                       (zn * 0.15 * a, 0.77 * a, 0.17 * a)], 1.0, "glowa",
                 [{"ton": "glowa_j", "ny": [0.4, 1.0]}], konce=("kopula", "szpic"), segm=8)
        r.update({"a": [0.052 * a, 0.045 * a, 0.012 * a], "b": [0.052 * a, 0.045 * a, 0.012 * a]})
        cz.append(r)
    # nogi: przednie podniesione, środkowe i tylne
    nogi = (((0.4, 0.3, 0.14), (0.58, 0.42, 0.12), (0.7, 0.5, 0.1), (0.66, 0.62, 0.1)),
            ((0.42, 0.02, 0.12), (0.6, 0.08, 0.1), (0.7, -0.07, 0.08)),
            ((0.38, -0.34, 0.12), (0.56, -0.42, 0.1), (0.62, -0.62, 0.08), (0.52, -0.76, 0.08)))
    for k, pts in enumerate(nogi):
        for zn in (1, -1):
            r = rura("noga %d%+d" % (k, zn), [(zn * x * a, y * a, z * a) for x, y, z in pts], 1.0, "noga",
                     [{"ton": "miedz_j", "ny": [0.4, 1.0]}], konce=("kopula", "szpic"), segm=8)
            n_ = len(pts)
            rr = [0.062 * a * (1.0 - 0.55 * i / (n_ - 1.0)) for i in range(n_)]
            r.update({"a": rr, "b": rr})
            cz.append(r)
    # ametyst na prawej elitrze w miedzianej obwódce
    gx, gy = 0.17 * a, -0.1 * a
    gz = zs(gx, gy)
    cz.append(kula_t("oprawa", (gx, gy, gz - 0.005), 0.115 * a, "miedz_c", skala=(1.0, 0.42, 1.0), segm=18, n=8))
    cz.append(TT.torus("obwodka", (gx, gy), 0.11 * a, 0.014, 0.018, "miedz_j", z=gz + 0.012, n=32, segm=6))
    sw = [kula_t("ametyst", (gx, gy, gz + 0.012), 0.085 * a, "neon", skala=(1.0, 0.5, 1.0), segm=16, n=8)]
    cz += L.swiec(sw, SW_E)
    cz += TT.mocowanie()
    paleta = {"miedz": "C47A32", "miedz_j": "E5A456", "miedz_c": "8E5220", "glowa": "6B4423", "glowa_j": "8E6638",
              "noga": "A5642A", "neon": NEON_E, "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    siatki = {TT.idt("zwiniety_skarabeusz"): {"budzet": 3200}, SW_E: {"budzet": 150, "neon": NEON_E}}
    ef = L.efekty_wzor(
        TT.idt("zwiniety_skarabeusz"), "Zwinięty Skarabeusz", "Pancerz Skarabeusza", "wojownik", NEON_E, "EBD2FF", "puls",
        {"Efekt_Orbita": L.zaczep(P(gx, gy, gz + 0.05), (0, 0, 0), "ametyst na elitrze; rozbłysk przy bloku"),
         "Efekt_Iskry": L.zaczep(P(gx, gy, gz + 0.05), (0, 0, 0), "iskry z ametystu (aura)"),
         "Efekt_Smuga0": L.zaczep(P(0.0, -0.6 * a, 0.2), (0, 0, 0), "dół tarczy (zapas)"),
         "Efekt_Smuga1": L.zaczep(P(0.0, 0.6 * a, 0.2), (0, 0, 0), "góra tarczy (zapas)")},
        {SW_E: {"neon": NEON_E, "puls": 0.6}}, 0.5)
    ef["rzadkosc"] = "epic"
    ef["rodzaj"] = "tarcza"
    return TT.opis_tarczy("zwiniety_skarabeusz", paleta, cz, 3200, siatki, efekty=ef)


BRONIE_E = {"pustynia_epik_skarabeusz": korbacz, "pustynia_epik_cierniogon": luk_cierniogona,
            "pustynia_epik_piaskowir": kostur_piaskowira}
NAZWY_E = {"pustynia_epik_skarabeusz": "Piaskowy Korbacz (Pancerz Skarabeusza, epik Pustyni)",
           "pustynia_epik_cierniogon": "Łuk z Kaktusowych Kulek (Strój Cierniogona, epik Pustyni)",
           "pustynia_epik_piaskowir": "Kostur z Piaskową Planetą (Szaty Piaskowira, epik Pustyni)"}
KLASY_E = {"pustynia_epik_skarabeusz": "wojownik", "pustynia_epik_cierniogon": "zwiadowca", "pustynia_epik_piaskowir": "mag"}
RODZAJE_E = {"pustynia_epik_skarabeusz": "mlot", "pustynia_epik_cierniogon": "luk", "pustynia_epik_piaskowir": "kostur"}
# własne pochylenie w łapie (szukaj_pochylenia 17.12): korbacz chód +0,30, idle +0,14, atak +0,18, ziemia +0,26;
# łuk idle +0,125, chód +0,108, atak +0,118
POCHYLENIE_E = {"pustynia_epik_skarabeusz": (10.0, 10.0, -30.0, -45.0),
                "pustynia_epik_cierniogon": (0.0, 0.0, -30.0, 15.0)}


def _rzadkosc_epik():
    """legendy_wdrozenie.json wpisuje „legendary” każdej broni tego katalogu — dla epików poprawia na „epic”."""
    import json
    sc = os.path.join(L.WYNIK, "legendy_wdrozenie.json")
    if not os.path.isfile(sc):
        return
    with open(sc, encoding="utf-8") as f:
        d = json.load(f)
    zm = False
    for i in BRONIE_E:
        if i in d and d[i].get("rzadkosc") != "epic":
            d[i]["rzadkosc"] = "epic"
            zm = True
    if zm:
        with open(sc, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)


# =========================================================================== SETY RZADKIE (Lv 35, D-299)
# Arkusze pustynia_wojownik.jpg / pustynia_zwiadowca.jpg / pustynia_mag.jpg, trzeci rząd, prawa kolumna: Szabla Strażnika
# Karawany + tarcza (Wojownik), Łuk Biegacza Wydm (Zwiadowca), Kostur Astronoma Gwiazd (Mag). Rzadkie nie mają efektów:
# <id>_efekty.json ma puste słowa efektów (tylko zaczepy cięciwy łuku), piaskowy wir wokół łuku i poświata klepsydry z ikon
# to efekty, nie geometria. Karol 18.12 (zadanie: rzadkie Pustyni).
ARKUSZ_RW = os.path.join("..", "przedmioty_pustynia", "pustynia_wojownik.jpg")
ARKUSZ_RW_ABS = os.path.join(REPO, "assets", "refs", "przedmioty_pustynia", "pustynia_wojownik.jpg")
ARKUSZ_RZ = os.path.join("..", "przedmioty_pustynia", "pustynia_zwiadowca.jpg")
ARKUSZ_RZ_ABS = os.path.join(REPO, "assets", "refs", "przedmioty_pustynia", "pustynia_zwiadowca.jpg")
ARKUSZ_RM = os.path.join("..", "przedmioty_pustynia", "pustynia_mag.jpg")
ARKUSZ_RM_ABS = os.path.join(REPO, "assets", "refs", "przedmioty_pustynia", "pustynia_mag.jpg")
IKONY_R = {
    "pustynia_rzadki_karawana": (ARKUSZ_RW, (2075, 1020, 2345, 1480), 1.6),     # szabla z turkusowym kamieniem w jelcu
    "pustynia_rzadki_wydmy": (ARKUSZ_RZ, (2125, 1125, 2485, 1665), 1.6),        # brązowy łuk z turkusowymi owijkami
    "pustynia_rzadki_astronom": (ARKUSZ_RM, (2125, 1145, 2495, 1650), 1.6),     # kostur z klepsydrą
}


def _efekty_rzadki(id_, nazwa, zestaw, klasa, zaczepy=None):
    """Rzadkie: bez efektów (puste słowa, brak części świecących); zaczepy tylko tam, gdzie model ich wymaga."""
    ef = L.efekty_wzor(id_, nazwa, zestaw, klasa, "FFFFFF", "FFFFFF", "", zaczepy or {}, {}, 0.5)
    ef["rzadkosc"] = "rare"
    return ef


def _punkty_kontroli_bez_orbity():
    """Rzadkie nie mają efektów, więc i osi Efekt_Orbita: kontrola chwytu bierze wtedy wszystkie punkty jako stałe
    (bronie_gladkie_unique.punkty_kontroli czyta tę oś zawsze)."""
    from swiat.postacie import bronie_gladkie_unique as U
    stara = U.punkty_kontroli

    def nowa(id_, punkty, katy=24):
        if id_ in BRONIE_R or id_ in globals().get("BRONIE_Z", {}):   # Karol 18.12 (zadanie: zwykłe Pustyni)
            return [p for P in punkty.values() for p in P], []
        return stara(id_, punkty, katy)
    U.punkty_kontroli = nowa


def _opis_r(id_, paleta, wyn, budzet, zaczep, ujecia):
    return {"id": id_, "klucz": id_, "paleta": paleta, "budzet": budzet, "czesci": wyn, "zaczep": zaczep,
            "skala_px": 1.0, "ujecia": ujecia, "siatki": {id_: {"budzet": budzet}}}


# ---------------------------------------------------------------------------- WOJOWNIK: Szabla Strażnika Karawany
def szabla_karawany():
    """Szabla Strażnika Karawany: szeroka, wygięta klinga ze stali (jaśniejszy środek, ciemniejsze krawędzie), złoty
    jelec z zawijasem i turkusowym kamieniem, rękojeść z drewna owinięta spiralą, złota głowica z turkusową kulką.
    Kontur i proporcje z ikony (punkty ikony obrócone tak, by rękojeść stała pionowo, klinga wygina się na zewnątrz,
    po −X — ciało kota jest po +X). Odstępstwo: pętli kabłąka (złoty drut od jelca do głowicy) brak, bo przechodziłaby
    przez pięść. Chwyt w połowie rękojeści."""
    s = 0.0041
    cx, cy = 2125.0, 1395.0
    al = math.radians(28.7)

    def q(x, y, z=0.0):
        X, Y = x - cx, -(y - cy)
        return [_r(-(X * math.cos(al) - Y * math.sin(al)) * s), _r((X * math.sin(al) + Y * math.cos(al)) * s), _r(z)]

    wyn = []
    cl = [(2183, 1348), (2205, 1302), (2228, 1252), (2252, 1196), (2274, 1140), (2290, 1086), (2300, 1030)]
    szer = [21, 29, 36, 39, 35, 25, 3]
    grub = [0.04, 0.045, 0.045, 0.042, 0.038, 0.03, 0.012]
    wyn.append({"typ": "loft", "nazwa": "klinga", "punkty": [q(x, y) for x, y in cl], "a": [_r(v * s) for v in szer],
                "b": grub, "n": 2.6, "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "szpic"], "kopula": 0.5,
                "ton": "stal", "tony": [{"ton": "stal_jasna", "kat": [215, 325]}, {"ton": "stal_ciemna", "kat": [335, 25]},
                                        {"ton": "stal_ciemna", "kat": [155, 205]}], "bez_decymacji": True})
    yh0, yh1 = q(2097, 1447)[1], q(2162, 1336)[1]
    wyn.append({"typ": "loft", "nazwa": "rekojesc", "punkty": [[0.0, yh0, 0.0], [0.0, (yh0 + yh1) / 2, 0.0], [0.0, yh1, 0.0]],
                "a": 0.07, "b": 0.07, "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"],
                "ton": "drewno", "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}], "bez_decymacji": True})
    pts = []
    for i in range(41):
        t = i / 40.0
        k = 2.0 * math.pi * 3.0 * t
        pts.append([math.cos(k) * 0.073, yh0 + (yh1 - yh0) * t, math.sin(k) * 0.073])
    wyn.append(BB.rurka("owijka", pts, 0.012, "drewno_ciemne", konce=("kopula", "kopula"), segm=4, bez_decymacji=True))
    zl = [{"ton": "zloto_jasne", "seg": [2, 3.5]}, {"ton": "zloto_ciemne", "seg": [0, 1.2]}]
    wyn.append({"typ": "obrot", "nazwa": "glowica", "profil": [[0.0, -0.08], [0.1, -0.075], [0.12, 0.0], [0.1, 0.07],
                                                                  [0.0, 0.085]], "srodek": [0.0, yh0 - 0.03, 0.0],
                "segm": 14, "ton": "zloto", "tony": zl, "bez_decymacji": True})
    wyn.append(_kulka("kamien glowicy", [0.0, yh0 - 0.1, 0.0], 0.055, "turkus", [{"ton": "turkus_j", "ny": [0.4, 1.0]}],
                      segm=10, n=6))
    # jelec: złota poprzeczka z kulami na końcach i zawijasem po stronie ciała, kamień pośrodku
    yg = yh1 + 0.02
    wyn.append({"typ": "loft", "nazwa": "jelec", "punkty": [[-0.2, yg, 0.0], [0.0, yg, 0.0], [0.2, yg, 0.0]],
                "a": [0.045, 0.06, 0.045], "b": [0.055, 0.075, 0.055], "n": 2.2, "segm": 12, "szer": (0, 1, 0),
                "konce": ["kopula", "kopula"], "kopula": 0.6, "ton": "zloto",
                "tony": [{"ton": "zloto_jasne", "ny": [0.45, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}],
                "bez_decymacji": True})
    wyn.append(_kulka("zawijas", [0.22, yg + 0.04, 0.0], 0.075, "zloto", [{"ton": "zloto_jasne", "ny": [0.4, 1.0]}],
                      segm=12, n=6))
    wyn.append(_kulka("kamien jelca", [0.0, yg + 0.01, 0.07], 0.055, "turkus", [{"ton": "turkus_j", "ny": [0.4, 1.0]}],
                      skala=(1.0, 1.0, 0.7), segm=10, n=6))
    wyn.append({"typ": "obrot", "nazwa": "nasada klingi", "profil": [[0.0, -0.05], [0.09, -0.05], [0.1, 0.0], [0.08, 0.06],
                                                                   [0.0, 0.07]], "srodek": [0.0, yg + 0.08, 0.0],
                "segm": 12, "ton": "zloto", "skala": (1.1, 1.0, 0.45), "tony": zl, "bez_decymacji": True})
    paleta = {"stal": "BCC8D2", "stal_jasna": "E2EBF2", "stal_ciemna": "8896A4", "drewno": "8A5E3A",
              "drewno_jasne": "AE7D52", "drewno_ciemne": "5E3E24", "zloto": "DFA838", "zloto_jasne": "F6CE62",
              "zloto_ciemne": "A87A1E", "turkus": "3FC6D2", "turkus_j": "9AF0F5"}
    id_ = "pustynia_rzadki_karawana"
    return dict(_opis_r(id_, paleta, wyn, 3400, "RightGripAttachment",
                        [{"nazwa": "przod", "obrot": (0, 0, 25), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "bok", "obrot": (0, 75, 25), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "trzy_czwarte", "obrot": (-20, -35, 20), "kamera": (0.0, 0.1, 1.0)}]),
                efekty=_efekty_rzadki(id_, "Szabla Strażnika Karawany", "Straż Karawany", "wojownik"))


# ---------------------------------------------------------------------------- ZWIADOWCA: Łuk Biegacza Wydm
def luk_wydm():
    """Łuk Biegacza Wydm: brązowe łęczysko (jaśniejszy grzbiet), turkusowa owijka majdanu z ciemnymi pasami, turkusowe
    owijki przy obu końcach i dwa złote kołnierze nad i pod majdanem; cięciwa turkusowa jako osobny obiekt (w grze dwa
    odcinki). Odstępstwa: piaskowy wir i poświata cięciwy z ikony to efekty, nie geometria (brak). Wysokość 2,0 studa,
    głębokość łuku 0,34 (z ikony: 87 px na 519 px cięciwy). Chwyt na majdanie."""
    H, zc = 1.0, -0.34
    ile = 24
    ys = [-H - 0.06 + (2 * H + 0.12) * i / float(ile) for i in range(ile + 1)]

    def zl(y):
        a = abs(y / H)
        return zc * min(1.0, a) ** 2.05 + (zc * 0.0 if a <= 1.0 else 0.0)

    def prom(y):
        return 0.058 - 0.026 * min(1.0, abs(y) / H) ** 1.5
    wyn = [{"typ": "loft", "nazwa": "leczysko", "punkty": [[0.0, _r(y), _r(zl(y))] for y in ys],
            "a": [_r(prom(y) * 0.92) for y in ys], "b": [_r(prom(y)) for y in ys], "n": 2.0, "segm": 14,
            "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "ton": "drewno",
            "tony": [{"ton": "drewno_jasne", "kat": [60, 120]}], "bez_decymacji": True}]

    def pasmo(nazwa, y0, y1, ton, dod=0.014, tony=None):
        yy = [y0 + (y1 - y0) * i / 6.0 for i in range(7)]
        return {"typ": "loft", "nazwa": nazwa, "punkty": [[0.0, _r(y), _r(zl(y))] for y in yy],
                "a": [_r(prom(y) * 0.92 + dod) for y in yy], "b": [_r(prom(y) + dod) for y in yy], "n": 2.0, "segm": 14,
                "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": ton, "tony": tony or [], "bez_decymacji": True}
    wyn.append(pasmo("owijka majdanu", -0.2, 0.13, "turkus", 0.018,
                     [{"ton": "turkus_ciemny", "t": [0.2 + 0.15 * k, 0.26 + 0.15 * k]} for k in range(5)]))
    wyn.append(pasmo("kolnierz gora", 0.25, 0.32, "zloto", 0.024, [{"ton": "zloto_jasne", "kat": [150, 215]}]))
    wyn.append(pasmo("kolnierz dol", -0.34, -0.27, "zloto", 0.024, [{"ton": "zloto_jasne", "kat": [150, 215]}]))
    for zn in (1, -1):
        wyn.append(pasmo("owijka konca %+d" % zn, zn * 0.9, zn * 0.99, "turkus", 0.016,
                         [{"ton": "turkus_ciemny", "t": [0.45, 0.55]}]))
    wyn.append(BB.rurka("cieciwa", [[0, -H, zc], [0, 0, zc], [0, H, zc]], 0.013, "cieciwa"))
    paleta = {"drewno": "8A5A34", "drewno_jasne": "AE7D52", "turkus": "3EC8BE", "turkus_ciemny": "1F8A82",
              "zloto": "DFA838", "zloto_jasne": "F6CE62", "cieciwa": "2FC2B6"}
    id_ = "pustynia_rzadki_wydmy"
    opis = _opis_r(id_, paleta, wyn, 3000, "LeftGripAttachment", BB.ujecia_luku())
    opis["efekty"] = _efekty_rzadki(id_, "Łuk Biegacza Wydm", "Biegacz Wydm", "zwiadowca")
    opis = L.cieciwa_osobno(opis, id_)
    opis["efekty"]["cieciwa"]["kolor"] = "2FC2B6"
    return opis


# ---------------------------------------------------------------------------- MAG: Kostur Astronoma Gwiazd
def kostur_astronoma():
    """Kostur Astronoma Gwiazd: kręte drzewce z ciemnego drewna (sęki, lekki zakręt jak na ikonie), złota obejma, na
    szczycie klepsydra w złotej ramie (dwie płyty, cztery słupki), szkło turkusowe, piasek (złoty, wystaje ponad szkło) w dolnej i dolnej części górnej bańki
    i cieniutka struga. Poświata klepsydry z ikony to efekt, nie geometria (brak). Chwyt w ok. 33% długości od dołu."""
    wyn = []
    yb, yt = -0.8, 0.92
    ile = 20
    ys = [yb + (yt - yb) * i / float(ile) for i in range(ile + 1)]
    pts = [[_r(0.05 * math.sin(2.2 * math.pi * (y - yb) / (yt - yb))), _r(y), 0.0] for y in ys]
    rr = [_r(0.072 + 0.012 * math.sin(11.0 * (y - yb)) + 0.02 * ((y - yb) / (yt - yb)) ** 3) for y in ys]
    wyn.append({"typ": "loft", "nazwa": "drzewce", "punkty": pts, "a": rr, "b": rr, "n": 2.0, "segm": 14, "szer": (1, 0, 0),
                "konce": ["kopula", "kopula"], "ton": "drewno",
                "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [330, 30]}],
                "bez_decymacji": True})
    zl = [{"ton": "zloto_jasne", "seg": [2, 3.5]}, {"ton": "zloto_ciemne", "seg": [0, 1.2]}]
    xo = pts[-1][0]
    wyn.append({"typ": "obrot", "nazwa": "obejma", "profil": [[0.0, -0.06], [0.11, -0.06], [0.125, 0.0], [0.11, 0.06],
                                                                [0.0, 0.06]], "srodek": [xo, yt - 0.02, 0.0], "segm": 16,
                "ton": "zloto", "tony": zl, "bez_decymacji": True})
    # klepsydra: płyty, słupki, bańki, piasek (oś pionowa; środek nad obejmą)
    yc, hh, R = yt + 0.55, 0.43, 0.25
    for nazwa, y in (("plyta dolna", yc - hh), ("plyta gorna", yc + hh)):
        wyn.append({"typ": "obrot", "nazwa": nazwa, "profil": [[0.0, -0.04], [R, -0.04], [R + 0.025, 0.0], [R, 0.04],
                                                             [0.0, 0.04]], "srodek": [xo, y, 0.0], "segm": 20,
                    "ton": "zloto", "tony": zl, "bez_decymacji": True})
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        wyn.append(BB.rurka("slupek %d" % k, [[xo + math.cos(a) * (R - 0.04), yc - hh, math.sin(a) * (R - 0.04)],
                                              [xo + math.cos(a) * (R - 0.04), yc + hh, math.sin(a) * (R - 0.04)]],
                            0.026, "zloto", [{"ton": "zloto_jasne", "kat": [60, 120]}], konce=("plaski", "plaski"),
                            segm=8, bez_decymacji=True))
    szklo = [[0.0, -0.36], [0.1, -0.35], [0.165, -0.24], [0.15, -0.12], [0.07, -0.03], [0.035, 0.0], [0.07, 0.03],
             [0.15, 0.12], [0.165, 0.24], [0.1, 0.35], [0.0, 0.36]]
    wyn.append({"typ": "obrot", "nazwa": "szklo", "profil": szklo, "srodek": [xo, yc, 0.0], "segm": 18, "ton": "szklo",
                "tony": [{"ton": "szklo_jasne", "ny": [0.3, 1.0]}], "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "piasek dol", "profil": [[0.0, -0.345], [0.1, -0.34], [0.172, -0.24], [0.158, -0.15],
                                                                    [0.0, -0.1]], "srodek": [xo, yc, 0.0], "segm": 16,
                "ton": "piasek", "tony": [{"ton": "piasek_jasny", "ny": [0.4, 1.0]}], "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "piasek gora", "profil": [[0.0, 0.12], [0.1, 0.14], [0.165, 0.2], [0.172, 0.25],
                                                                     [0.0, 0.26]], "srodek": [xo, yc, 0.0], "segm": 14,
                "ton": "piasek", "bez_decymacji": True})
    wyn.append(BB.rurka("struga", [[xo, yc + 0.1, 0.0], [xo, yc - 0.12, 0.0]], 0.012, "piasek_jasny", segm=6,
                        bez_decymacji=True))
    paleta = {"drewno": "5E4030", "drewno_jasne": "7E5A42", "drewno_ciemne": "3E2A1E", "zloto": "E2AB3A",
              "zloto_jasne": "F8D062", "zloto_ciemne": "A87A1C", "szklo": "BFE8F0", "szklo_jasne": "EAFBFF",
              "piasek": "E0A558", "piasek_jasny": "F4C985"}
    id_ = "pustynia_rzadki_astronom"
    opis = _opis_r(id_, paleta, wyn, 3600, "RightGripAttachment",
                   [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.2, 1.0)},
                    {"nazwa": "bok", "obrot": (0, 80, 0), "kamera": (0.0, 0.2, 1.0)},
                    {"nazwa": "trzy_czwarte", "obrot": (-15, -40, 0), "kamera": (0.0, 0.2, 1.0)}])
    opis["efekty"] = _efekty_rzadki(id_, "Kostur Astronoma Gwiazd", "Astronom Gwiazd", "mag")
    return opis


# ---------------------------------------------------------------------------- tarcza: Tarcza Strażnika Karawany
T_IKONY_R = {"straznik_karawany": ((2370, 1070, 2700, 1475), 1.6, False, ARKUSZ_RW_ABS)}
T_NAZWY_R = {"straznik_karawany": "Tarcza Strażnika Karawany (rzadka, Straż Karawany, Pustynia)"}
T_ZESTAWY_R = {"straznik_karawany": ("Straż Karawany", "pustynia", "rzadka")}
T_ODCHYLKI_R = {"straznik_karawany": "owalny kształt ikony uproszczony do koła; wzór sześciokątów jako płaskie wąskie listwy"}


@TT.tarcza("straznik_karawany")
def tarcza_karawany():
    """Tarcza Strażnika Karawany: okrągła złota płyta z grubym brzegiem, czternaście brązowych nitów na obrzeżu, na licu
    trzy sześciokątne obwody z listew i sześć promieni, w środku sześciokątny garb z kopułką. Bez efektów (rzadka)."""
    prof = [(0.0, 0.0), (0.48, 0.0), (0.545, 0.022), (0.57, 0.075), (0.56, 0.135), (0.525, 0.158), (0.49, 0.142),
            (0.465, 0.118), (0.3, 0.112), (0.0, 0.108)]
    cz = [obrot_t("plyta", prof, "zloto", segm=48,
                  tony=[{"ton": "zloto_c", "seg": [0, 1.5]}, {"ton": "zloto_j", "seg": [3, 5.5]},
                        {"ton": "zloto", "seg": [6, 9]}])]
    cz.append(TT.torus("obwod", (0.0, 0.0), 0.455, 0.012, 0.016, "zloto_c", z=0.112, n=64, segm=6))
    for k in range(14):
        a = 360.0 * k / 14.0
        cz.append(kula_t("nit %d" % k, polar(a, 0.51, 0.158), 0.03, "nit", skala=(1.0, 0.6, 1.0), segm=8, n=5))
    for ri, r in enumerate((0.2, 0.3, 0.4)):
        pk = [polar(30.0 + 60.0 * i, r, 0.114) for i in range(7)]
        cz.append(rura("szesciokat %d" % ri, pk, 0.013, "zloto_c", konce=("kopula", "kopula"), segm=5))
    for i in range(6):
        k = 30.0 + 60.0 * i
        cz.append(rura("promien %d" % i, [polar(k, 0.2, 0.114), polar(k, 0.4, 0.114)], 0.012, "zloto_c",
                       konce=("kopula", "kopula"), segm=5))
    cz.append(obrot_t("garb", [(0.0, 0.0), (0.21, 0.0), (0.21, 0.025), (0.175, 0.06), (0.0, 0.085)], "zloto_j",
                      c=(0, 0, 0.11), segm=6))
    cz.append(kula_t("kopulka", (0.0, 0.0, 0.18), 0.1, "zloto_j", skala=(1.0, 0.75, 1.0), segm=14, n=8))
    cz += TT.mocowanie()
    paleta = {"zloto": "D9A94A", "zloto_j": "F2D07A", "zloto_c": "A87A30", "nit": "8A5E34", "pas": "5A3F28",
              "pas_ciemny": "3E2A1A"}
    return TT.opis_tarczy("straznik_karawany", paleta, cz, 3200, {TT.idt("straznik_karawany"): {"budzet": 3200}})


BRONIE_R = {"pustynia_rzadki_karawana": szabla_karawany, "pustynia_rzadki_wydmy": luk_wydm,
            "pustynia_rzadki_astronom": kostur_astronoma}
NAZWY_R = {"pustynia_rzadki_karawana": "Szabla Strażnika Karawany (Straż Karawany, rzadki Pustyni)",
           "pustynia_rzadki_wydmy": "Łuk Biegacza Wydm (Biegacz Wydm, rzadki Pustyni)",
           "pustynia_rzadki_astronom": "Kostur Astronoma Gwiazd (Astronom Gwiazd, rzadki Pustyni)"}
KLASY_R = {"pustynia_rzadki_karawana": "wojownik", "pustynia_rzadki_wydmy": "zwiadowca", "pustynia_rzadki_astronom": "mag"}
RODZAJE_R = {"pustynia_rzadki_karawana": "szabla", "pustynia_rzadki_wydmy": "luk", "pustynia_rzadki_astronom": "kostur"}
# własne pochylenie w łapie (szukaj_pochylenia 18.12): szabla chód +0,28, idle +0,15, atak +0,13, ziemia +0,79 (rodzajowy: atak +0,00)
POCHYLENIE_R = {"pustynia_rzadki_karawana": (0.0, 0.0, 0.0, -15.0)}
SETY_R = {"pustynia_rzadki_karawana": ("Straż Karawany", "Wojownik", (0, 1030, 2752, 1500), "straznik_karawany", ARKUSZ_RW_ABS),
          "pustynia_rzadki_wydmy": ("Biegacz Wydm", "Zwiadowca", (0, 1110, 2528, 1670), None, ARKUSZ_RZ_ABS),
          "pustynia_rzadki_astronom": ("Astronom Gwiazd", "Mag", (0, 1130, 2528, 1660), None, ARKUSZ_RM_ABS)}


def _rzadkosc_rzadki():
    """legendy_wdrozenie.json wpisuje „legendary” każdej broni tego katalogu — dla rzadkich poprawia na „rare”."""
    import json
    sc = os.path.join(L.WYNIK, "legendy_wdrozenie.json")
    if not os.path.isfile(sc):
        return
    with open(sc, encoding="utf-8") as f:
        d = json.load(f)
    zm = False
    for i in BRONIE_R:
        if i in d and d[i].get("rzadkosc") != "rare":
            d[i]["rzadkosc"] = "rare"
            zm = True
    if zm:
        with open(sc, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)


# =========================================================================== SETY ZWYKŁE (Lv 31 i 33, D-299)
# Arkusze pustynia_wojownik.jpg / pustynia_zwiadowca.jpg / pustynia_mag.jpg, rzędy 1 i 2, prawa kolumna: łopata i sito
# (Rycerz Piaskownicy), kaktusowa maczuga i liść opuncji (Kaktusowy Zabijaka), dwa łuki (Puszczacz Latawców, Zbieracz
# Daktyli), dwa kostury (Plażowicz, Zaklinacz Węży). Zwykłe bez efektów (jak rzadkie): <id>_efekty.json z pustymi słowami.
# Karol 18.12 (zadanie: zwykłe Pustyni).
IKONY_Z = {
    "pustynia_zwykly_piaskownica": (ARKUSZ_RW, (2065, 60, 2350, 500), 1.6),      # srebrna łopata z niebieską rączką D
    "pustynia_zwykly_kaktus": (ARKUSZ_RW, (2075, 540, 2355, 995), 1.6),          # maczuga z trzech kaktusowych kul
    "pustynia_zwykly_latawiec": (ARKUSZ_RZ, (2100, 40, 2500, 550), 1.6),         # łuk w kolorowych owijkach z płetwami
    "pustynia_zwykly_daktyle": (ARKUSZ_RZ, (2125, 565, 2500, 1122), 1.6),        # łuk z gałęzi z liśćmi
    "pustynia_zwykly_plazowicz": (ARKUSZ_RM, (2115, 75, 2500, 555), 1.6),        # zamknięty parasol ze słońcem
    "pustynia_zwykly_zaklinacz": (ARKUSZ_RM, (2130, 585, 2465, 1105), 1.6),      # kostur z kroplą i wężem
}


def _efekty_zwykly(id_, nazwa, zestaw, klasa, zaczepy=None):
    """Zwykłe: bez efektów (puste słowa, brak części świecących)."""
    ef = L.efekty_wzor(id_, nazwa, zestaw, klasa, "FFFFFF", "FFFFFF", "", zaczepy or {}, {}, 0.5)
    ef["rzadkosc"] = "common"
    return ef


def _kolec_b(nazwa, p, n, dl=0.1, r=0.026, ton="kolec"):
    """Kolec kaktusa: stożek od p w kierunku n (wektor jednostkowy)."""
    return {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(p[0]), _r(p[1]), _r(p[2])],
                                                      [_r(p[0] + n[0] * dl), _r(p[1] + n[1] * dl), _r(p[2] + n[2] * dl)]],
            "a": [r, 0.006], "b": [r, 0.006], "n": 2.0, "segm": 5, "szer": (1, 0, 0), "konce": ["kopula", "szpic"],
            "kopula": 0.5, "ton": ton, "bez_decymacji": True}


def _lisc_b(nazwa, p0, p1, w, ton, szer=(1, 0, 0), jasny=None, grub=0.026):
    m = [p0[i] + (p1[i] - p0[i]) * 0.4 for i in range(3)]
    d = {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p0], [_r(v) for v in m], [_r(v) for v in p1]],
         "a": [_r(w * 0.45), _r(w), _r(w * 0.08)], "b": [_r(grub * 0.8), grub, _r(grub * 0.3)], "n": 2.0, "segm": 8,
         "szer": szer, "konce": ["kopula", "szpic"], "kopula": 0.5, "ton": ton, "bez_decymacji": True}
    if jasny:
        d["tony"] = [{"ton": jasny, "ny": [0.4, 1.0]}]
    return d


# ---------------------------------------------------------------------------- WOJOWNIK: Łopata Rycerza Piaskownicy
def lopata_piaskownicy():
    """Łopata Rycerza Piaskownicy: srebrne ostrze w kształcie szpicu (jaśniejszy środek, ciemniejsze brzegi) na stalowej
    tulei, drewniane drzewce z owijką, niebieska rączka z pętlą u dołu (bez żółtego rzemyka z ikony). Ostrze skierowane
    w górę, lekko po −X (ciało kota po +X). Chwyt w połowie drzewca."""
    wyn = []
    wyn.append({"typ": "loft", "nazwa": "drzewce", "punkty": [[0.0, -0.5, 0.0], [0.0, -0.1, 0.0], [0.0, 0.34, 0.0]],
                "a": 0.062, "b": 0.062, "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"],
                "ton": "drewno", "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}], "bez_decymacji": True})
    pts = []
    for i in range(33):
        t = i / 32.0
        k = 2.0 * math.pi * 2.5 * t
        pts.append([math.cos(k) * 0.067, -0.28 + 0.34 * t, math.sin(k) * 0.067])
    wyn.append(BB.rurka("owijka", pts, 0.011, "owijka", konce=("kopula", "kopula"), segm=4, bez_decymacji=True))
    wyn.append({"typ": "loft", "nazwa": "raczka poprzeczka", "punkty": [[-0.2, -0.52, 0.0], [0.0, -0.52, 0.0], [0.2, -0.52, 0.0]],
                "a": [0.04, 0.05, 0.04], "b": [0.04, 0.05, 0.04], "n": 2.0, "segm": 10, "szer": (0, 1, 0),
                "konce": ["kopula", "kopula"], "kopula": 0.6, "ton": "niebieski",
                "tony": [{"ton": "niebieski_j", "ny": [0.45, 1.0]}], "bez_decymacji": True})
    wyn.append(BB.rurka("raczka petla", [[0.1 * math.cos(2 * math.pi * i / 16.0), -0.64 + 0.1 * math.sin(2 * math.pi * i / 16.0), 0.0]
                                         for i in range(17)], 0.03, "niebieski", [{"ton": "niebieski_j", "ny": [0.45, 1.0]}],
                        konce=("kopula", "kopula"), segm=6, bez_decymacji=True))
    wyn.append({"typ": "obrot", "nazwa": "tuleja", "profil": [[0.0, -0.06], [0.1, -0.05], [0.115, 0.0], [0.09, 0.07],
                                                                [0.0, 0.09]], "srodek": [0.0, 0.34, 0.0], "segm": 14,
                "ton": "stal_ciemna", "tony": [{"ton": "stal_jasna", "seg": [2, 3.5]}], "bez_decymacji": True})
    yy = [0.36, 0.5, 0.68, 0.86, 1.0, 1.12]
    wyn.append({"typ": "loft", "nazwa": "ostrze", "punkty": [[_r(-0.03 * (y - 0.36)), y, 0.0] for y in yy],
                "a": [0.1, 0.27, 0.35, 0.31, 0.17, 0.012], "b": [0.03, 0.04, 0.042, 0.036, 0.028, 0.012], "n": 2.6,
                "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "szpic"], "kopula": 0.5, "ton": "stal", "ile": 14,
                "tony": [{"ton": "stal_jasna", "kat": [215, 325]}, {"ton": "stal_ciemna", "kat": [335, 25]},
                         {"ton": "stal_ciemna", "kat": [155, 205]}], "bez_decymacji": True})
    paleta = {"stal": "B4C0CC", "stal_jasna": "E2EBF2", "stal_ciemna": "7F8E9C", "drewno": "A8774A",
              "drewno_jasne": "C9985F", "owijka": "5E3E24", "niebieski": "2F86D8", "niebieski_j": "6BB3F0"}
    id_ = "pustynia_zwykly_piaskownica"
    return dict(_opis_r(id_, paleta, wyn, 2800, "RightGripAttachment",
                        [{"nazwa": "przod", "obrot": (0, 0, 25), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "bok", "obrot": (0, 75, 25), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "trzy_czwarte", "obrot": (-20, -35, 20), "kamera": (0.0, 0.1, 1.0)}]),
                efekty=_efekty_zwykly(id_, "Łopata Rycerza Piaskownicy", "Rycerz Piaskownicy", "wojownik"))


# ---------------------------------------------------------------------------- WOJOWNIK: Kaktusowa Maczuga
def maczuga_kaktusowa():
    """Kaktusowa Maczuga: owinięty sznurem trzonek z zieloną gałką u dołu i trzy miętowe kaktusowe kule jedna nad drugą
    (od dołu coraz większe), z kolcami i ciemnymi rowkami. Chwyt w połowie trzonka."""
    wyn = []
    wyn.append({"typ": "loft", "nazwa": "trzonek", "punkty": [[0.0, -0.48, 0.0], [0.0, 0.0, 0.0], [0.0, 0.42, 0.0]],
                "a": 0.07, "b": 0.07, "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"],
                "ton": "sznur", "tony": [{"ton": "sznur_jasny", "kat": [150, 215]}], "bez_decymacji": True})
    pts = []
    for i in range(41):
        t = i / 40.0
        k = 2.0 * math.pi * 3.5 * t
        pts.append([math.cos(k) * 0.075, -0.42 + 0.8 * t, math.sin(k) * 0.075])
    wyn.append(BB.rurka("sznur", pts, 0.014, "sznur_ciemny", konce=("kopula", "kopula"), segm=4, bez_decymacji=True))
    wyn.append(_kulka("galka", [0.0, -0.52, 0.0], 0.1, "kaktus", [{"ton": "kaktus_j", "ny": [0.4, 1.0]}], segm=12, n=7))
    kule = ((0.0, 0.66, 0.0, 0.2), (0.0, 1.04, 0.0, 0.235), (0.0, 1.46, 0.0, 0.275))
    for i, (x, y, z, r) in enumerate(kule):
        wyn.append(_kulka("kula %d" % i, [x, y, z], r, "kaktus",
                          [{"ton": "kaktus_j", "ny": [0.5, 1.0]}, {"ton": "kaktus_c", "ny": [-1.0, -0.5]}], segm=20, n=10))
        wyn.append(BB.rurka("rowek %d" % i, [[0.0, y - r * 0.98, 0.0], [r * 0.7, y, r * 0.7], [0.0, y + r * 0.98, 0.0]],
                            0.012, "kaktus_c", konce=("kopula", "kopula"), segm=4, bez_decymacji=True))
        for k, (dx, dy, dz) in enumerate(((1, 0.2, 0), (-1, 0.2, 0), (0, 0.2, 1), (0, 0.2, -1), (0.7, 0.6, 0.7),
                                           (-0.7, 0.6, 0.7), (0.7, -0.5, -0.7), (-0.7, -0.5, -0.7), (0, 1, 0))):
            m = math.sqrt(dx * dx + dy * dy + dz * dz)
            n = (dx / m, dy / m, dz / m)
            wyn.append(_kolec_b("kolec %d.%d" % (i, k), (x + n[0] * r * 0.97, y + n[1] * r * 0.97, z + n[2] * r * 0.97), n,
                                0.1, 0.026))
    paleta = {"sznur": "C9A06A", "sznur_jasny": "E3C28E", "sznur_ciemny": "9C7848", "kaktus": "7FD2B0",
              "kaktus_j": "A8EACE", "kaktus_c": "4FA283", "kolec": "F4EBC8"}
    id_ = "pustynia_zwykly_kaktus"
    return dict(_opis_r(id_, paleta, wyn, 3600, "RightGripAttachment",
                        [{"nazwa": "przod", "obrot": (0, 0, 20), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "bok", "obrot": (0, 75, 20), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "trzy_czwarte", "obrot": (-20, -35, 15), "kamera": (0.0, 0.1, 1.0)}]),
                efekty=_efekty_zwykly(id_, "Kaktusowa Maczuga", "Kaktusowy Zabijaka", "wojownik"))


# ---------------------------------------------------------------------------- ZWIADOWCA: dwa łuki
def _luk_zwykly(id_, nazwa, zestaw, paleta, wraps, prom_fn, dodatki=None, H=1.0, zc=-0.34, cieciwa_kolor="FFFFFF"):
    """Łuk zwykły (jak łuk Biegacza Wydm): łęczysko wzdłuż Y, brzusiec po −Z, cięciwa jako osobna siatka; `wraps` =
    lista (y0, y1, ton) owijek, `prom_fn(y)` = promień łęczyska, `dodatki(zl)` = dodatkowe części."""
    ile = 24
    ys = [-H - 0.06 + (2 * H + 0.12) * i / float(ile) for i in range(ile + 1)]

    def zl(y):
        return zc * min(1.0, abs(y / H)) ** 2.05
    wyn = [{"typ": "loft", "nazwa": "leczysko", "punkty": [[0.0, _r(y), _r(zl(y))] for y in ys],
            "a": [_r(prom_fn(y) * 0.92) for y in ys], "b": [_r(prom_fn(y)) for y in ys], "n": 2.0, "segm": 14,
            "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "ton": "drewno",
            "tony": [{"ton": "drewno_jasne", "kat": [60, 120]}], "bez_decymacji": True}]
    for k, (y0, y1, ton) in enumerate(wraps):
        yy = [y0 + (y1 - y0) * i / 4.0 for i in range(5)]
        wyn.append({"typ": "loft", "nazwa": "owijka %d" % k, "punkty": [[0.0, _r(y), _r(zl(y))] for y in yy],
                    "a": [_r(prom_fn(y) * 0.92 + 0.016) for y in yy], "b": [_r(prom_fn(y) + 0.016) for y in yy], "n": 2.0,
                    "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": ton, "bez_decymacji": True})
    if dodatki:
        wyn += dodatki(zl)
    wyn.append(BB.rurka("cieciwa", [[0, -H, zc], [0, 0, zc], [0, H, zc]], 0.013, "cieciwa"))
    paleta = dict(paleta, cieciwa=cieciwa_kolor)
    opis = _opis_r(id_, paleta, wyn, 3000, "LeftGripAttachment", BB.ujecia_luku())
    opis["efekty"] = _efekty_zwykly(id_, nazwa, zestaw, "zwiadowca")
    opis = L.cieciwa_osobno(opis, id_)
    opis["efekty"]["cieciwa"]["kolor"] = cieciwa_kolor
    return opis


def luk_latawca():
    """Łuk Puszczacza Latawców: łęczysko w kolorowych owijkach (koral, turkus, żółć, błękit na przemian) z dwiema płetwami
    latawca na każdym końcu i skórzanym majdanem; cięciwa biała. Odstępstwo: wstążka ogona latawca z ikony brak."""
    H = 1.0
    kol = ("koral", "turkus", "zolty", "blekit")
    wraps = [(-0.98 + 0.245 * i, -0.98 + 0.245 * (i + 1) - 0.03, kol[i % 4]) for i in range(8)]
    wraps = [w for w in wraps if not (-0.2 < (w[0] + w[1]) / 2 < 0.24)]
    wraps.append((-0.18, 0.2, "skora"))

    def dod(zl):
        w = []
        for zn in (1, -1):
            y0 = zn * 0.97
            for j, (dz, ton) in enumerate(((0.0, "koral"), (-0.1, "turkus"))):
                w.append({"typ": "loft", "nazwa": "pletwa %+d.%d" % (zn, j),
                          "punkty": [[0.0, _r(y0), _r(zl(y0) + dz)], [0.0, _r(y0 + zn * 0.18), _r(zl(y0) + dz - 0.1 * (1 if j == 0 else -1))]],
                          "a": [0.012, 0.012], "b": [0.1, 0.012], "n": 2.0, "segm": 6, "szer": (1, 0, 0),
                          "konce": ["plaski", "szpic"], "ton": ton, "bez_decymacji": True})
        return w
    return _luk_zwykly("pustynia_zwykly_latawiec", "Łuk Puszczacza Latawców", "Puszczacz Latawców",
                       {"drewno": "9A6038", "drewno_jasne": "B87D52", "koral": "F4846A", "turkus": "6CCBB0",
                        "zolty": "F2C455", "blekit": "7DB4E0", "skora": "7A4B30"},
                       wraps, lambda y: 0.055 - 0.022 * min(1.0, abs(y) / H) ** 1.5, dod, cieciwa_kolor="F6F0E6")


def luk_daktyli():
    """Łuk Zbieracza Daktyli: sękate łęczysko z gałęzi (nierówna grubość, trzy sęki), owijka z zielonych liści na majdanie
    i pęk liści wystający w górę i w dół; cięciwa jasna. Chwyt na majdanie."""
    H = 1.0

    def prom(y):
        return 0.062 - 0.024 * min(1.0, abs(y) / H) ** 1.4 + 0.012 * math.sin(7.0 * y) * (0.5 + abs(y))

    def dod(zl):
        w = []
        for k, (y, dx) in enumerate(((0.55, 1), (-0.5, -1), (0.8, -1))):
            w.append({"typ": "obrot", "nazwa": "sek %d" % k, "profil": L.kula_prof(0.075, 6),
                      "srodek": [dx * 0.05, _r(y), _r(zl(y))], "segm": 8, "skala": (1.0, 0.8, 1.0), "ton": "drewno_ciemne",
                      "bez_decymacji": True})
        for k, (a, dl, ton) in enumerate(((0, 0.5, "lisc"), (40, 0.42, "lisc_j"), (-40, 0.42, "lisc_j"), (80, 0.34, "lisc"),
                                           (-80, 0.34, "lisc"))):
            ar = math.radians(a)
            w.append(_lisc_b("lisc gora %d" % k, [0.0, 0.22, zl(0.22)],
                             [math.sin(ar) * dl, 0.22 + math.cos(ar) * dl, zl(0.22) - 0.04], 0.1, ton, szer=(0, 0, 1)))
            w.append(_lisc_b("lisc dol %d" % k, [0.0, -0.2, zl(-0.2)],
                             [math.sin(ar) * dl * 0.7, -0.2 - math.cos(ar) * dl * 0.7, zl(-0.2) - 0.04], 0.09, ton,
                             szer=(0, 0, 1)))
        return w
    return _luk_zwykly("pustynia_zwykly_daktyle", "Łuk Zbieracza Daktyli", "Zbieracz Daktyli",
                       {"drewno": "7A4F32", "drewno_jasne": "9A6A44", "drewno_ciemne": "553320", "lisc": "5FBF8A",
                        "lisc_j": "8FE0AE", "owijka": "A8D87A"},
                       [(-0.2, 0.2, "owijka")], prom, dod, cieciwa_kolor="E3D3B0")


# ---------------------------------------------------------------------------- MAG: dwa kostury
def kostur_parasola():
    """Parasol Plażowicza: ciemne drzewce, zamknięty parasol w paski (koral i krem) z fałdami, na szczycie złote słońce
    z ośmioma promieniami i zawieszką-słoneczkiem. Chwyt w ok. 30% długości od dołu."""
    wyn = []
    yb, yt = -0.85, 1.05
    wyn.append({"typ": "loft", "nazwa": "drzewce", "punkty": [[0.0, yb, 0.0], [0.0, 0.1, 0.0], [0.0, yt, 0.0]],
                "a": 0.05, "b": 0.05, "n": 2.0, "segm": 12, "szer": (1, 0, 0), "konce": ["kopula", "kopula"],
                "ton": "drewno", "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}], "bez_decymacji": True})
    yy = [0.5, 0.64, 0.85, 1.08, 1.3, 1.5, 1.66]
    rr = [0.06, 0.2, 0.245, 0.235, 0.16, 0.08, 0.012]
    pas = [{"ton": "krem" if k % 2 else "koral", "kat": [k * 45.0, k * 45.0 + 44.0]} for k in range(8)]
    wyn.append({"typ": "loft", "nazwa": "parasol", "punkty": [[0.0, y, 0.0] for y in yy], "a": rr, "b": rr, "n": 2.0,
                "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "szpic"], "kopula": 0.5, "ton": "koral",
                "tony": pas, "ile": 16, "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "okucie", "profil": [[0.0, -0.05], [0.07, -0.04], [0.085, 0.0], [0.06, 0.05],
                                                               [0.0, 0.06]], "srodek": [0.0, 1.68, 0.0], "segm": 12,
                "ton": "zloto", "bez_decymacji": True})
    wyn.append(_kulka("slonce", [0.0, 1.88, 0.0], 0.15, "zloto", [{"ton": "zloto_jasne", "ny": [0.3, 1.0]}], segm=14, n=8))
    for k in range(8):
        a = math.radians(45.0 * k + 22.5)
        wyn.append({"typ": "loft", "nazwa": "promien %d" % k,
                    "punkty": [[_r(math.cos(a) * 0.15), _r(1.88 + math.sin(a) * 0.15), 0.0],
                               [_r(math.cos(a) * 0.3), _r(1.88 + math.sin(a) * 0.3), 0.0]],
                    "a": [0.055, 0.01], "b": [0.045, 0.01], "n": 2.0, "segm": 6, "szer": (0, 0, 1),
                    "konce": ["kopula", "szpic"], "kopula": 0.5, "ton": "zloto", "bez_decymacji": True})
    wyn.append(BB.rurka("lancuszek", [[0.1, 1.64, 0.0], [0.2, 1.5, 0.0]], 0.012, "zloto_ciemne", segm=4, bez_decymacji=True))
    wyn.append(_kulka("slonko", [0.2, 1.4, 0.0], 0.08, "zloto", segm=10, n=6))
    for k in range(6):
        a = math.radians(60.0 * k)
        wyn.append({"typ": "loft", "nazwa": "slonko promien %d" % k,
                    "punkty": [[_r(0.2 + math.cos(a) * 0.07), _r(1.4 + math.sin(a) * 0.07), 0.0],
                               [_r(0.2 + math.cos(a) * 0.14), _r(1.4 + math.sin(a) * 0.14), 0.0]],
                    "a": [0.03, 0.006], "b": [0.03, 0.006], "n": 2.0, "segm": 5, "szer": (0, 0, 1),
                    "konce": ["kopula", "szpic"], "kopula": 0.5, "ton": "zloto", "bez_decymacji": True})
    paleta = {"drewno": "A8774A", "drewno_jasne": "C9985F", "koral": "EE8F7A", "krem": "FBF0DC", "zloto": "F2C03A",
              "zloto_jasne": "FFE27A", "zloto_ciemne": "B88A18"}
    id_ = "pustynia_zwykly_plazowicz"
    return dict(_opis_r(id_, paleta, wyn, 3400, "RightGripAttachment",
                        [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "bok", "obrot": (0, 80, 0), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "trzy_czwarte", "obrot": (-15, -40, 0), "kamera": (0.0, 0.2, 1.0)}]),
                efekty=_efekty_zwykly(id_, "Parasol Plażowicza", "Plażowicz", "mag"))


def kostur_zaklinacza():
    """Kostur Zaklinacza Węży: ciemne drzewce z wężem owiniętym wokół (żółty w brązowe pasy, głowa odchylona od drzewca),
    złota oprawa i turkusowa kropla na szczycie, turkusowa kulka na dole. Wąż nad miejscem chwytu (chwyt ok. 30% od dołu)."""
    wyn = []
    yb, yt = -0.85, 1.05
    wyn.append({"typ": "loft", "nazwa": "drzewce", "punkty": [[0.0, yb, 0.0], [0.0, 0.1, 0.0], [0.0, yt, 0.0]],
                "a": 0.058, "b": 0.058, "n": 2.0, "segm": 12, "szer": (1, 0, 0), "konce": ["kopula", "kopula"],
                "ton": "drewno", "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}], "bez_decymacji": True})
    wyn.append(_kulka("kulka dol", [0.0, yb - 0.05, 0.0], 0.1, "turkus", [{"ton": "turkus_j", "ny": [0.4, 1.0]}], segm=12, n=7))
    pts = []
    ile = 40
    for i in range(ile + 1):
        t = i / float(ile)
        k = 2.0 * math.pi * 2.25 * t
        r = 0.125 + (0.12 * max(0.0, (t - 0.85) / 0.15))
        pts.append([_r(math.cos(k) * r), _r(0.2 + 0.66 * t), _r(math.sin(k) * r)])
    rw = [_r(0.03 + 0.03 * min(1.0, i / 12.0)) for i in range(ile + 1)]
    wyn.append({"typ": "loft", "nazwa": "waz", "punkty": pts, "a": rw, "b": rw, "n": 2.0, "segm": 10, "szer": (1, 0, 0),
                "konce": ["szpic", "kopula"], "kopula": 0.6, "ton": "waz", "ile": 44,
                "tony": [{"ton": "waz_j", "ny": [0.5, 1.0]}] + [{"ton": "waz_c", "t": [0.04 + 0.08 * k, 0.08 + 0.08 * k]} for k in range(11)],
                "bez_decymacji": True})
    gl = pts[-1]
    wyn.append(_kulka("glowa weza", [gl[0], gl[1] + 0.03, gl[2]], 0.075, "waz", [{"ton": "waz_j", "ny": [0.5, 1.0]}],
                      skala=(1.0, 0.85, 1.35), segm=10, n=6))
    for sg in (1, -1):
        wyn.append(_kulka("oko %+d" % sg, [gl[0] + sg * 0.035, gl[1] + 0.06, gl[2] + 0.08], 0.018, "oko", segm=6, n=4))
    wyn.append({"typ": "obrot", "nazwa": "oprawa", "profil": [[0.0, -0.1], [0.1, -0.09], [0.14, -0.02], [0.12, 0.06],
                                                                [0.06, 0.12], [0.0, 0.13]], "srodek": [0.0, yt, 0.0],
                "segm": 16, "ton": "zloto", "tony": [{"ton": "zloto_jasne", "seg": [2, 4]}], "bez_decymacji": True})
    wyn.append({"typ": "obrot", "nazwa": "kropla", "profil": [[0.0, -0.1], [0.09, -0.08], [0.15, 0.02], [0.17, 0.14],
                                                               [0.13, 0.28], [0.07, 0.44], [0.0, 0.58]],
                "srodek": [0.0, yt + 0.2, 0.0], "segm": 18, "ton": "turkus", "tony": [{"ton": "turkus_j", "ny": [0.3, 1.0]}],
                "bez_decymacji": True})
    paleta = {"drewno": "6B4326", "drewno_jasne": "8A5E3A", "turkus": "3DC8D6", "turkus_j": "9AF0F5", "zloto": "E2AB3A",
              "zloto_jasne": "F8D062", "waz": "E5A83A", "waz_j": "F5CB6E", "waz_c": "9A5A28", "oko": "2A2230"}
    id_ = "pustynia_zwykly_zaklinacz"
    return dict(_opis_r(id_, paleta, wyn, 3800, "RightGripAttachment",
                        [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "bok", "obrot": (0, 80, 0), "kamera": (0.0, 0.2, 1.0)},
                         {"nazwa": "trzy_czwarte", "obrot": (-15, -40, 0), "kamera": (0.0, 0.2, 1.0)}]),
                efekty=_efekty_zwykly(id_, "Kostur Zaklinacza Węży", "Zaklinacz Węży", "mag"))


# ---------------------------------------------------------------------------- tarcze: Sito i Liść Opuncji
T_IKONY_Z = {"sito": ((2355, 90, 2715, 470), 1.6, False, ARKUSZ_RW_ABS),
             "lisc_opuncji": ((2375, 575, 2715, 975), 1.6, False, ARKUSZ_RW_ABS)}
T_NAZWY_Z = {"sito": "Sito (zwykła, Rycerz Piaskownicy, Pustynia)",
             "lisc_opuncji": "Liść Opuncji (zwykła, Kaktusowy Zabijaka, Pustynia)"}
T_ZESTAWY_Z = {"sito": ("Rycerz Piaskownicy", "pustynia", "zwykła"),
               "lisc_opuncji": ("Kaktusowy Zabijaka", "pustynia", "zwykła")}
T_ODCHYLKI_Z = {"sito": "oczka siatki jako skośna kratka z cienkich prętów; pałąk z tyłu pominięty",
                "lisc_opuncji": "owal ikony bez cieniowania półtonami; kolce jako małe stożki"}


@TT.tarcza("sito")
def tarcza_sito():
    """Sito: okrągła płyta-siatka (skośna kratka z cienkich prętów) w grubej niebieskiej obręczy z żółtym paskiem."""
    rim = [(0.43, 0.0), (0.5, 0.01), (0.565, 0.055), (0.575, 0.12), (0.54, 0.165), (0.48, 0.16), (0.435, 0.12),
           (0.43, 0.04), (0.43, 0.0)]
    cz = [obrot_t("plyta", [(0.0, 0.03), (0.45, 0.03), (0.45, 0.07), (0.0, 0.07)], "siatka", segm=40)]
    cz.append(obrot_t("obrecz", rim, "niebieski", segm=48,
                      tony=[{"ton": "niebieski_j", "seg": [3, 5.5]}, {"ton": "niebieski_c", "seg": [0, 1.5]}]))
    cz.append(TT.torus("pasek", (0.0, 0.0), 0.5, 0.012, 0.014, "zolty", z=0.168, n=64, segm=6))
    R, c = 0.43, 0.7071
    for k in range(-5, 6):                       # skośna kratka: pręty pod +45° i −45°
        d = k * 0.082
        h = math.sqrt(max(0.0, R * R - d * d))
        if h < 0.06:
            continue
        cz.append(rura("pret u%d" % k, [(-d * c - h * c, d * c - h * c, 0.08), (-d * c + h * c, d * c + h * c, 0.08)],
                       0.009, "pret", konce=("kopula", "kopula"), segm=4))
        cz.append(rura("pret v%d" % k, [(d * c + h * c, d * c - h * c, 0.08), (d * c - h * c, d * c + h * c, 0.08)],
                       0.009, "pret", konce=("kopula", "kopula"), segm=4))
    cz += TT.mocowanie()
    paleta = {"siatka": "E8EEF2", "niebieski": "2F86D8", "niebieski_j": "6BB3F0", "niebieski_c": "1E5CA0",
              "zolty": "F2C24E", "pret": "5A6672", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return TT.opis_tarczy("sito", paleta, cz, 3200, {TT.idt("sito"): {"budzet": 3200}})


@TT.tarcza("lisc_opuncji")
def tarcza_opuncja():
    """Liść Opuncji: owalna, wypukła płyta z mięsistego miętowego liścia z kolcami na licu i po obrzeżu, w środku różowy
    owoc opuncji z ciemniejszą obwódką."""
    A, B, Z0, T = 0.427, 0.52, 0.15, 0.156

    def zs(x, y):
        u = (x / A) ** 2 + (y / B) ** 2
        return Z0 + T * math.sqrt(max(0.0, 1.0 - min(u, 1.0)))
    cz = [kula_t("lisc", (0.0, 0.0, Z0), 0.52, "kaktus", skala=(0.82, 0.3, 1.0), segm=36, n=14,
                 tony=[{"ton": "kaktus_j", "ny": [0.5, 1.0]}, {"ton": "kaktus_c", "ny": [-1.0, -0.4]}])]
    for i in range(16):                                      # kolce po obrzeżu
        a = 2.0 * math.pi * (i + 0.5) / 16.0
        gx, gy = math.cos(a) / A, math.sin(a) / B
        m = math.sqrt(gx * gx + gy * gy)
        nx, ny = gx / m, gy / m
        p0 = (0.97 * A * math.cos(a), 0.97 * B * math.sin(a), Z0)
        r = rura("kolec obrzeza %d" % i, [p0, (p0[0] + nx * 0.12, p0[1] + ny * 0.12, Z0)], 1.0, "kolec",
                 konce=("kopula", "szpic"), segm=5)
        r.update({"a": [0.026, 0.006], "b": [0.026, 0.006]})
        cz.append(r)
    for (x, y) in ((-0.22, 0.32), (0.22, 0.32), (0.0, 0.4), (-0.3, 0.02), (0.3, 0.02), (-0.2, -0.3), (0.2, -0.3),
                   (0.0, -0.4), (-0.32, 0.18), (0.32, -0.16)):
        z = zs(x, y)
        r = rura("kolec lica %.2f %.2f" % (x, y), [(x, y, z - 0.01), (x * 1.04, y * 1.04, z + 0.07)], 1.0, "kolec",
                 konce=("kopula", "szpic"), segm=5)
        r.update({"a": [0.022, 0.005], "b": [0.022, 0.005]})
        cz.append(r)
    cz.append(kula_t("owoc obwodka", (0.0, -0.02, zs(0.0, -0.02) - 0.005), 0.215, "owoc_c", skala=(0.78, 0.45, 1.1),
                     segm=22, n=10))
    cz.append(kula_t("owoc", (0.0, -0.02, zs(0.0, -0.02) + 0.01), 0.185, "owoc", skala=(0.74, 0.5, 1.08), segm=22, n=10,
                     tony=[{"ton": "owoc_j", "ny": [0.55, 1.0]}]))
    cz += TT.mocowanie()
    paleta = {"kaktus": "7FD2B0", "kaktus_j": "A8EACE", "kaktus_c": "4FA283", "kolec": "F4EBC8", "owoc": "E8478F",
              "owoc_j": "FF86C0", "owoc_c": "A82A66", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return TT.opis_tarczy("lisc_opuncji", paleta, cz, 3200, {TT.idt("lisc_opuncji"): {"budzet": 3200}})


BRONIE_Z = {"pustynia_zwykly_piaskownica": lopata_piaskownicy, "pustynia_zwykly_kaktus": maczuga_kaktusowa,
            "pustynia_zwykly_latawiec": luk_latawca, "pustynia_zwykly_daktyle": luk_daktyli,
            "pustynia_zwykly_plazowicz": kostur_parasola, "pustynia_zwykly_zaklinacz": kostur_zaklinacza}
NAZWY_Z = {"pustynia_zwykly_piaskownica": "Łopata Rycerza Piaskownicy (Rycerz Piaskownicy, zwykły Pustyni)",
           "pustynia_zwykly_kaktus": "Kaktusowa Maczuga (Kaktusowy Zabijaka, zwykły Pustyni)",
           "pustynia_zwykly_latawiec": "Łuk Puszczacza Latawców (Puszczacz Latawców, zwykły Pustyni)",
           "pustynia_zwykly_daktyle": "Łuk Zbieracza Daktyli (Zbieracz Daktyli, zwykły Pustyni)",
           "pustynia_zwykly_plazowicz": "Parasol Plażowicza (Plażowicz, zwykły Pustyni)",
           "pustynia_zwykly_zaklinacz": "Kostur Zaklinacza Węży (Zaklinacz Węży, zwykły Pustyni)"}
KLASY_Z = {"pustynia_zwykly_piaskownica": "wojownik", "pustynia_zwykly_kaktus": "wojownik",
           "pustynia_zwykly_latawiec": "zwiadowca", "pustynia_zwykly_daktyle": "zwiadowca",
           "pustynia_zwykly_plazowicz": "mag", "pustynia_zwykly_zaklinacz": "mag"}
RODZAJE_Z = {"pustynia_zwykly_piaskownica": "miecz", "pustynia_zwykly_kaktus": "mlot", "pustynia_zwykly_latawiec": "luk",
             "pustynia_zwykly_daktyle": "luk", "pustynia_zwykly_plazowicz": "kostur", "pustynia_zwykly_zaklinacz": "kostur"}
POCHYLENIE_Z = {"pustynia_zwykly_piaskownica": (0.0, 20.0, 0.0, -15.0),   # atak +0,16 (rodzajowy: −0,04 w Kepka mala)
                "pustynia_zwykly_kaktus": (0.0, 20.0, 0.0, -45.0)}          # atak +0,13 (rodzajowy: −0,08 w Kepka)
SETY_Z = {"pustynia_zwykly_piaskownica": ("Rycerz Piaskownicy", "Wojownik", (0, 0, 2752, 520), "sito", ARKUSZ_RW_ABS),
          "pustynia_zwykly_kaktus": ("Kaktusowy Zabijaka", "Wojownik", (0, 500, 2752, 1020), "lisc_opuncji", ARKUSZ_RW_ABS),
          "pustynia_zwykly_latawiec": ("Puszczacz Latawców", "Zwiadowca", (0, 20, 2528, 560), None, ARKUSZ_RZ_ABS),
          "pustynia_zwykly_daktyle": ("Zbieracz Daktyli", "Zwiadowca", (0, 560, 2528, 1125), None, ARKUSZ_RZ_ABS),
          "pustynia_zwykly_plazowicz": ("Plażowicz", "Mag", (0, 50, 2528, 560), None, ARKUSZ_RM_ABS),
          "pustynia_zwykly_zaklinacz": ("Zaklinacz Węży", "Mag", (0, 580, 2528, 1110), None, ARKUSZ_RM_ABS)}


def _rzadkosc_zwykly():
    """legendy_wdrozenie.json wpisuje „legendary” każdej broni tego katalogu — dla zwykłych poprawia na „common”."""
    import json
    sc = os.path.join(L.WYNIK, "legendy_wdrozenie.json")
    if not os.path.isfile(sc):
        return
    with open(sc, encoding="utf-8") as f:
        d = json.load(f)
    zm = False
    for i in BRONIE_Z:
        if i in d and d[i].get("rzadkosc") != "common":
            d[i]["rzadkosc"] = "common"
            zm = True
    if zm:
        with open(sc, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)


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
    rc = L.main(argv)
    _rzadkosc_epik()
    _rzadkosc_rzadki()
    _rzadkosc_zwykly()
    sys.exit(rc)
