# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — LEGENDY Bagna i Dżungli z efektami (wzór: Kostur Czarnej Dziury, bronie_gladkie_unique.py).
Status: propozycja. Same modele i dane efektów — bez wdrażania do gry, bez Roblox i Studio.

Karol 3.12.2026: „te wszystkie modele są fantastyczne, good enough, możemy lecieć dalej tym stylem”. Zmiana
koordynatora tego samego dnia: dwa Unique (Smoczy Rycerz Burzy, Ninja Księżycowego Cienia) robi inny agent; tu tylko
sześć legend (ostatnia kolumna arkuszy bagno_4_legendy.jpg i dzungla_4_legendy.jpg w
assets/refs/paczka_karol_sety_2026-12-02/):

  legenda_krol_topieli        Król Topieli (Wojownik, Bagno)      — szabla z brązu z falą wody; Swiec_Perly, Swiec_Woda
  legenda_lowca_ognikow       Łowca Błędnych Ogników (Zwiadowca)  — czarny łuk; trzy ogniki na orbicie (Orbita_1–3)
  legenda_arcydruid           Arcydruid Pradawnej Ropuchy (Mag)   — kostur ze złotą ropuchą; Swiec_Kula, świetliki
  legenda_pancernik           Pancernik Ruin (Wojownik, Dżungla)  — kamienny młot-topór; Swiec_Runy (cyjan)
  legenda_jaguar              Pióra Jaguara Cienia (Zwiadowca)    — łuk z cętkami; Swiec_Cetki (złoto), fioletowa smuga
  legenda_kaplan_zacmienia    Insygnia Kapłana Zaćmienia (Mag)    — berło z czarną tarczą; Swiec_Korona (korona światła)

Metoda i format efektów jak w bronie_gladkie_unique.py i swiat/efekty_broni/README.md (siatki Swiec_*, Orbita_*, zaczepy
Efekt_*, <id>_efekty.json). Szablony rodzin (miecz / luk / kostur) z bronie_gladkie_bagno.py wołane przez import; ikony
leżą w arkuszach, więc `ikona_cala` jest tu podmieniona (w pamięci procesu, tylko dla kluczy tego modułu) na wersję
czytającą wycinki z cache (RGBA, tło i efekty arkusza wycięte z maski).

    python -B swiat/postacie/bronie_gladkie_legendy.py ikony [--tylko id]       # wycinki ikon (tło usunięte) + podgląd
    python -B swiat/postacie/bronie_gladkie_legendy.py wszystko [--tylko id]    # Blender: GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_legendy.py zbiorcza                 # legendy_plansza.jpg + wdrożenie

Wyniki (wynik/bronie_gladkie/): <id>.glb, <id>_ikona.png, <id>_efekty.json, <id>_plansza.jpg, legendy_plansza.jpg,
legendy_wdrozenie.json (+ legendy_kontrola.json, legendy_trojkaty.json).
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_unique as U  # noqa: E402

WYNIK = BG.WYNIK
PACZKA = U.PACZKA
SKRYPT = os.path.join(TU, "bronie_gladkie_legendy_blender.py")   # jak bronie_gladkie_unique_blender.py + puste punkty (empty)
ROBOCZE = os.path.join(tempfile.gettempdir(), "gladkie_legendy_robocze")     # ikony robocze (RGBA) szablonów
CACHE = os.path.join(tempfile.gettempdir(), "gladkie_legendy_rendery")
_r = BG._r
OBRYS = BG.OBRYS_PX

# id → (arkusz, okno wycinka (x0, y0, x1, y1) w px arkusza, skala powiększenia wycinka)
IKONY = {
    "legenda_krol_topieli": ("bagno_4_legendy.jpg", (1150, 10, 1400, 285), 3.0),
    "legenda_lowca_ognikow": ("bagno_4_legendy.jpg", (1160, 270, 1400, 630), 3.0),
    "legenda_arcydruid": ("bagno_4_legendy.jpg", (1170, 645, 1400, 939), 3.0),
    "legenda_pancernik": ("dzungla_4_legendy.jpg", (1320, 10, 1600, 295), 3.0),
    "legenda_jaguar": ("dzungla_4_legendy.jpg", (1310, 280, 1600, 600), 3.0),
    "legenda_kaplan_zacmienia": ("dzungla_4_legendy.jpg", (1330, 585, 1600, 893), 3.0),
}


# =========================================================================== ikony: wycinek, sylwetka, robocza
def _rgb_wycinka(id_):
    import cv2
    import numpy as np
    from PIL import Image
    arkusz, okno, k = IKONY[id_]
    rgb = np.array(Image.open(os.path.join(PACZKA, arkusz)).convert("RGB").crop(okno))
    return cv2.resize(rgb, (int(rgb.shape[1] * k), int(rgb.shape[0] * k)), interpolation=cv2.INTER_LANCZOS4)


def _vs(rgb):
    import cv2
    import numpy as np
    h = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    return h[..., 0] * 360.0 / 256.0, h[..., 1] / 255.0, h[..., 2] / 255.0


def _najw(m):
    return BG.najwieksza(m)


def sylwetka_konturu(rgb, vmax=0.30, zamkn=3):
    """Sylwetka przedmiotu = obszar zamknięty czarnym obrysem ikony (V < vmax, domknięty o `zamkn` px, dziury
    wypełnione, największa składowa). Poświaty, błyskawice i płomienie bez obrysu zostają poza."""
    import cv2
    import numpy as np
    _H, _S, V = _vs(rgb)
    d = (V < vmax).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * zamkn + 1, 2 * zamkn + 1))
    d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, k)
    ff = (1 - d).astype(np.uint8)
    h, w = ff.shape
    maska = np.zeros((h + 2, w + 2), np.uint8)
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if ff[y, x] == 1:
            cv2.floodFill(ff, maska, (x, y), 2)
    return _najw(ff != 2)


def alfa_ikony(id_, rgb):
    """Sylwetka broni bez efektów (fala wody, płomienie ogników, błysk). Per broń."""
    import cv2
    import numpy as np
    H, S, V = _vs(rgb)
    if id_ == "legenda_krol_topieli":
        m = sylwetka_konturu(rgb, 0.30, 3)
        woda = ((H > 170) & (H < 235) & (S > 0.16) & (V > 0.55)).astype(np.uint8)
        woda = cv2.dilate(woda, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        return _najw(m & ~woda.astype(bool))
    if id_ == "legenda_lowca_ognikow":
        niebg = ~((V > 0.85) & (S < 0.22))
        plomien = ((H > 140) & (H < 200) & (S > 0.28) & (V > 0.5))
        m = (niebg & ~cv2.dilate(plomien.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        return _najw(m.astype(bool))
    if id_ == "legenda_kaplan_zacmienia":
        # drzewce z kołyską (zamknięte obrysem) + czarna tarcza zaćmienia (osobna ciemna plama nad kołyską; płomienie poza)
        m = sylwetka_konturu(rgb, 0.30, 3)
        tarcza = ((V < 0.26)).astype(np.uint8)
        tarcza[330:] = 0
        tarcza = cv2.morphologyEx(tarcza, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
        return m | _najw(tarcza.astype(bool))
    return sylwetka_konturu(rgb, 0.30, 3)


def wytnij(id_):
    """Ikona broni z arkusza: <id>_ikona.png (tło usunięte, jak przy Arcykocie) + ikona robocza w cache (RGBA: RGB
    wycinka, alfa = sylwetka broni bez efektów)."""
    import numpy as np
    from PIL import Image
    rgb = _rgb_wycinka(id_)
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(ROBOCZE, exist_ok=True)
    Image.fromarray(U._usun_tlo(rgb)).save(os.path.join(WYNIK, id_ + "_ikona.png"))
    a = alfa_ikony(id_, rgb)
    rob = np.dstack([rgb, (a * 255).astype(np.uint8)])
    Image.fromarray(rob).save(os.path.join(ROBOCZE, id_ + ".png"))
    return rob


def _ikona_robocza_z_cache(id_):
    import numpy as np
    from PIL import Image
    p = os.path.join(ROBOCZE, id_ + ".png")
    if not os.path.isfile(p):
        wytnij(id_)
    return np.array(Image.open(p).convert("RGBA"))


_ORYG_IKONA_CALA = BB.ikona_cala
DLUGOSC_PX = 700.0


OS_MASKI = {}          # id → funkcja(im RGBA wycinka) → maska pikseli wyznaczająca oś prostowania (np. samo drzewce)


def ikona_cala_robocza(klucz, czubek=(1.0, -1.0), kat=0.0, os_maski=None):
    """Jak bronie_gladkie_bagno.ikona_cala, ale dla ikon tego modułu: wycinek z cache (bez ściskania do 512 px),
    sylwetka prostowana (oś główna pionowo, czubek w górę) i przeskalowana tak, by długość całej broni wzdłuż osi
    = 700 px. Oś z maski `os_maski` (domyślnie OS_MASKI[klucz], inaczej cała sylwetka)."""
    if klucz not in IKONY:
        return _ORYG_IKONA_CALA(klucz, czubek, kat, os_maski)
    import cv2
    import numpy as np
    im = _ikona_robocza_z_cache(klucz)
    wszystko = im[..., 3] > 128
    os_maski = os_maski or OS_MASKI.get(klucz)
    kat = kat or KATY.get(klucz, 0.0)
    m = os_maski(im) if os_maski else wszystko
    ys, xs = np.nonzero(m)
    P = np.stack([xs, ys], 1).astype(float)
    c = P.mean(0)
    _w, v = np.linalg.eigh(np.cov((P - c).T))
    ax = v[:, 1]
    if np.dot(ax, czubek) < 0:
        ax = -ax
    ya, xa = np.nonzero(wszystko)
    t = (np.stack([xa, ya], 1) - c) @ ax
    skala = DLUGOSC_PX / float(t.max() - t.min())
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])),
                                float(np.degrees(np.arctan2(ax[1], ax[0])) + 90 - kat), skala)
    W = 1400
    M[0, 2] += W / 2 - c[0]
    M[1, 2] += W / 2 - c[1]
    duzy = cv2.warpAffine(im, M, (W, W), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    ys, xs = np.nonzero(duzy[..., 3] > 128)
    cx, cy = (xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2
    N = BB.N
    return np.ascontiguousarray(duzy[cy - N // 2:cy + N // 2, cx - N // 2:cx + N // 2])


KATY = {"legenda_pancernik": 7.1}          # dodatkowy obrót (°, + = zgodnie z zegarem): rękojeść młota pionowo


BB.ikona_cala = ikona_cala_robocza


def podglad_siatki(id_, cel=None, krok=50):
    """Wyprostowana ikona robocza z siatką współrzędnych (do odczytu punktów) — plik w CACHE."""
    import cv2
    import numpy as np
    from PIL import Image
    im = ikona_cala_robocza(id_)
    rgb = im[..., :3].copy()
    a = im[..., 3:4] / 255.0
    pod = (rgb * (0.35 + 0.65 * a) + np.array([60, 0, 60]) * 0.15 * (1 - a)).astype(np.uint8)
    for x in range(0, pod.shape[1], krok):
        cv2.line(pod, (x, 0), (x, pod.shape[0]), (255, 255, 0) if x % 100 == 0 else (120, 120, 0), 1)
        if x % 100 == 0:
            cv2.putText(pod, str(x), (x + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    for y in range(0, pod.shape[0], krok):
        cv2.line(pod, (0, y), (pod.shape[1], y), (0, 255, 255) if y % 100 == 0 else (0, 120, 120), 1)
        if y % 100 == 0:
            cv2.putText(pod, str(y), (2, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    os.makedirs(CACHE, exist_ok=True)
    cel = cel or os.path.join(CACHE, id_ + "_siatka.png")
    Image.fromarray(pod).save(cel)
    return cel


# =========================================================================== wspólne: efekty, siatki
def efekty_wzor(id_, nazwa, zestaw, klasa, kolor, kolor2, slowa, zaczepy, czesci, promien=0.6, orbita=None, zasieg=None):
    """Słownik <id>_efekty.json według wzoru swiat/efekty_broni/README.md (jak arcykot() w bronie_gladkie_unique)."""
    return {"id": id_, "nazwa": nazwa, "set": zestaw, "klasa": klasa, "rzadkosc": "legendary", "kolor_efektu": kolor,
            "kolor_efektu2": kolor2, "efekty": slowa, "zaczepy": zaczepy, "czesci": czesci,
            "orbita": orbita or {"predkosc": 0, "os": "Efekt_Orbita"}, "promien_efektu": promien,
            "budzet_czasteczek": {"wlasna_spoczynek": zasieg or 20, "wlasna_ruch_max": 36,
                                  "inni": "połowa, bez PointLight",
                                  "niska_jakosc": "same Swiec_ (bez cząsteczek, smugi, światła, ruchu ogników)"}}


def zaczep(pos, rot=(0, 0, 0), opis=""):
    return {"pos": [_r(v) for v in pos], "rot": [_r(v, 2) for v in rot], "opis": opis}


def swiec(czesci, siatka):
    """Przypisuje listę części (opisów lofts/obrot/kule) do siatki `siatka` GLB."""
    for c in czesci:
        c["siatka"] = siatka
    return czesci


def kula_prof(r, n=9):
    return U._kula(r, n)


# =========================================================================== WOJOWNIK (Bagno): Król Topieli
def krol_topieli():
    """Szabla Króla Topieli: szeroka klinga z brązu (kontur z ikony: prosta krawędź grzbietu, sztych ścięty w prawo, ostrze
    prawe lekko wypukłe), jasny skos ostrza i ciemny żłobek w osi, jelec-pałąk z gałkami na końcach, owijana rękojeść,
    głowica-pierścień z perłą. Świecą (osobne siatki): Swiec_Perly (turkus: perła głowicy i dwie perły na gałkach jelca),
    Swiec_Woda (jasnoniebieska fala wody zakręcona nad grzbietem klingi z czterema kroplami). Chwyt w połowie rękojeści."""
    import cv2
    import numpy as np
    S_ = {}

    def punkty(im, alfa):
        m = np.zeros(alfa.shape, np.uint8)
        poly = [(372, 35), (410, 62), (440, 102), (462, 152), (471, 205), (473, 300), (471, 400), (467, 500),
                (463, 540), (352, 540), (354, 500), (362, 300), (368, 120)]
        cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
        return {"y_top": 35, "y_dol": 735, "y_k1": 536, "y_h0": 582, "y_h1": 664, "m_klinga": m.astype(bool),
                "obrys_k": 0.0, "obrys_r": 6.0, "y_g": 623.0, "otwarcie": 0}

    def tony_rek(c):
        return BB.pasy(0.06, 0.94, 6, "owijka_ciemna", 0.32) + [{"ton": "rekojesc_jasna", "kat": [150, 210]}]

    def ozdoby(c):
        S = c["S"]
        wyn = []
        # jelec: pałąk z lekko podniesionymi końcami, gałki (perły) na końcach
        pj = [S.p(312, 520), S.p(340, 548), S.p(400, 562), S.p(462, 548), S.p(492, 520)]
        wyn.append({"typ": "loft", "nazwa": "jelec", "punkty": pj, "a": [0.06, 0.07, 0.075, 0.07, 0.06],
                    "b": [0.07, 0.085, 0.09, 0.085, 0.07], "n": 2.4, "segm": 18, "szer": (0, 1, 0),
                    "konce": ["kopula", "kopula"], "kopula": 0.9, "ton": "jelec",
                    "tony": [{"ton": "jelec_jasny", "ny": [0.55, 1.0]}, {"ton": "jelec_ciemny", "ny": [-1.0, -0.55]}]})
        for k, (x, y) in enumerate(((312, 516), (492, 516))):
            wyn.append({"typ": "obrot", "nazwa": "perla jelca %d" % k, "siatka": "Swiec_Perly", "profil": kula_prof(0.062, 9),
                        "srodek": S.p(x, y), "segm": 12, "ton": "neon_perly", "bez_decymacji": True})
        # głowica: pierścień w płaszczyźnie klingi z perłą w środku
        cc = S.p(400, 696)
        wyn.append(BB.rurka("glowica", BB.pierscien(cc, (1, 0, 0), (0, 1, 0), 0.115, 24), 0.036, "glowica",
                            [{"ton": "glowica_jasna", "ny": [0.5, 1.0]}], konce=("otwarty", "otwarty"), segm=8,
                            szer=(0, 0, 1), bez_decymacji=True))
        wyn.append({"typ": "obrot", "nazwa": "perla glowicy", "siatka": "Swiec_Perly", "profil": kula_prof(0.082, 11),
                    "srodek": cc, "segm": 14, "ton": "neon_perly", "bez_decymacji": True})
        # żłobek w osi klingi: cienki ciemny pas na obu licach (kolorowa wstawka, nie rzeźba)
        # fala wody (Swiec_Woda): wstęga wzdłuż grzbietu, u góry zawijająca się nad klingę, plus krople
        bale = [(350, 520, 13), (341, 472, 20), (333, 418, 26), (327, 362, 30), (323, 306, 32), (325, 256, 33),
                (335, 212, 33), (353, 178, 31), (377, 162, 29), (400, 170, 25), (411, 197, 21), (404, 226, 16),
                (392, 250, 9)]
        kl = [[_r(S.x(x)), _r(S.y(y)), _r(0.012 * math.sin(n * 0.8)), _r(S.d(r_) * 1.55), _r(S.d(r_) * 1.7),
               _r(max(0.07, S.d(r_) * 0.8))] for n, (x, y, r_) in enumerate(bale)]
        wyn.append({"typ": "kule", "nazwa": "fala", "siatka": "Swiec_Woda", "kule": kl, "rozdz": 0.04, "prog": 0.55,
                    "ton": "neon_woda", "bez_decymacji": True})
        for k, (x, y, r_) in enumerate(((300, 186, 9), (298, 238, 8), (318, 330, 7), (332, 376, 6), (372, 130, 7))):
            wyn.append({"typ": "obrot", "nazwa": "kropla %d" % k, "siatka": "Swiec_Woda", "profil": kula_prof(S.d(r_), 7),
                        "srodek": S.p(x, y, 0.01), "segm": 8, "skala": (0.8, 1.15, 0.8), "ton": "neon_woda",
                        "bez_decymacji": True})
        S_["S"] = S
        return wyn
    paleta = {"klinga": "C08F66", "klinga_jasna": "E3BE92", "klinga_ciemna": "8E5F43", "zlobek": "7A4D36",
              "rekojesc": "6E4D3A", "rekojesc_jasna": "8A664E", "owijka_ciemna": "46302A",
              "jelec": "A8764E", "jelec_jasny": "CE9E70", "jelec_ciemny": "754E36",
              "glowica": "8A6246", "glowica_jasna": "B58A64",
              "neon_perly": "86F5E4", "neon_woda": "7AD2F2"}
    opis = BB.miecz("legenda_krol_topieli", "legenda_krol_topieli", 2.6, punkty, ozdoby, paleta, budzet=3400,
                    klinga={"grubosc": (0.06, 0.03), "n": 2.5, "segm": 22, "ton": "klinga",
                            "tony": [{"ton": "klinga_jasna", "kat": [330, 30]}, {"ton": "klinga_ciemna", "kat": [150, 210]},
                                     {"ton": "zlobek", "kat": [87, 93]}, {"ton": "zlobek", "kat": [267, 273]}]},
                    rekojesc={"ton": "rekojesc", "tony": tony_rek})
    S = S_["S"]
    siatki = {"legenda_krol_topieli": {"budzet": 3400}, "Swiec_Perly": {"budzet": 500, "neon": "86F5E4"},
              "Swiec_Woda": {"budzet": 1100, "neon": "7AD2F2"}}
    ef = efekty_wzor(
        "legenda_krol_topieli", "Szabla Króla Topieli", "Król Topieli", "wojownik", "7AD2F2", "86F5E4",
        "aura,puls,smuga,krytyk",
        {"Efekt_Orbita": zaczep(S.p(400, 330), (0, 0, 0), "środek klingi; początek wybuchu krytyka (fontanna wody)"),
         "Efekt_Iskry": zaczep(S.p(335, 300), (0, 0, 0), "krople wody spadające z fali (aura)"),
         "Efekt_Smuga0": zaczep(S.p(400, 536), (0, 0, 0), "dół smugi: nad jelcem"),
         "Efekt_Smuga1": zaczep(S.p(372, 38), (0, 0, 0), "góra smugi: sztych")},
        {"Swiec_Perly": {"neon": "86F5E4", "puls": 0.7}, "Swiec_Woda": {"neon": "7AD2F2", "puls": 0.2}}, 0.55)
    opis.update({"siatki": siatki, "efekty": ef})
    return opis


# =========================================================================== ZWIADOWCA (Bagno): Łowca Błędnych Ogników
def lowca_ognikow():
    """Czarny łuk Łowcy: łęczysko wygięte w S/C z ikony (środek maski wiersz po wierszu, szablon luk()), srebrne okucia
    końcówek (rogi), dwa srebrne skrzydła przy majdanie, zielona owijka, czarna cięciwa. Płomienie na końcach i poświata
    z ikony to efekty. Świecące i krążące: trzy ogniki (Orbita_1–3, neon turkus) krążą wokół górnego końca łęczyska
    (oś pionowa, promień 0,22 studa, środek 0,12 nad końcem) — z dala od ciała kota; Efekt_Iskry na obu końcach daje płomyki. Chwyt na majdanie."""
    import cv2
    import numpy as np
    Z = {}

    def maska(im):
        a = (im[..., 3] > 128).astype(np.uint8)
        return cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(bool)

    def cieciwa(im, m):
        a = im[..., 3] > 128
        nit = a & ~m
        nit[:, 345:] = False
        nit[:60] = False
        nit[670:] = False
        ys, xs = np.nonzero(nit)
        x_c = float(np.median(xs))
        w = np.abs(xs - x_c) < 7
        return x_c, float(ys[w].min()), float(ys[w].max())

    def tony(c):
        t0, t1 = c["t_y"](c["y0"]), c["t_y"](c["y1"])
        return [{"ton": "srebro", "t": [0.0, _r(t0 + 0.012)]}, {"ton": "srebro", "t": [_r(t1 - 0.012), 1.0]},
                {"ton": "srebro_cien", "t": [_r(t0 + 0.012), _r(t0 + 0.03)]},
                {"ton": "srebro_cien", "t": [_r(t1 - 0.03), _r(t1 - 0.012)]},
                {"ton": "lesk", "kat": [60, 100], "t": [_r(t0 + 0.05), _r(t1 - 0.05)]}]

    def ozdoby(c):
        S, wyn = c["S"], []
        # skrzydła: trójkątne srebrne płytki w płaszczyźnie łuku (cienkie w X), podstawa przy kołnierzu majdanu,
        # wierzchołek w górę (górne) i w dół (dolne), rozchylone ku +Z jak na ikonie
        for n, (yb, ya) in enumerate(((302, 232), (428, 502))):
            ys_w = [yb + (ya - yb) * u for u in (0.0, 0.25, 0.5, 0.75, 1.0)]
            pk = [[0.0, _r(S.y(y)), _r(S.x(438 + 6 * (n * 2 - 1) * 0 + 4 * u))] for y, u in zip(ys_w, (0, .25, .5, .75, 1))]
            wyn.append({"typ": "loft", "nazwa": "skrzydlo %d" % n, "punkty": pk,
                        "a": [0.026, 0.024, 0.02, 0.016, 0.01],
                        "b": [_r(S.d(40)), _r(S.d(38)), _r(S.d(31)), _r(S.d(20)), 0.012], "n": 2.2, "segm": 10,
                        "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 0.9, "ton": "srebro",
                        "tony": [{"ton": "srebro_cien", "kat": [240, 300]}], "bez_decymacji": True})
        for n, y in enumerate((302, 430)):
            wyn.append(BB.wiazanie("kolnierz %d" % n, c, y, "srebro", "srebro_cien", dl=0.034, grubosc=0.018))
        # ogniki (Orbita_1–3): krople światła krążące wokół górnego końca łęczyska, oś pionowa
        zt, yt = S.x(c["x_c"] + 8), S.y(c["y0"] - 30) + 0.12
        Z["srodek"] = (0.0, _r(yt), _r(zt))
        for nr, (th, h) in enumerate(((20.0, 0.05), (140.0, -0.04), (260.0, 0.09)), start=1):
            rho = 0.22
            P = [0.0 + rho * math.sin(math.radians(th)), yt + h, zt + rho * math.cos(math.radians(th))]
            prof = [[0.0, -0.06], [0.04, -0.03], [0.055, 0.0], [0.038, 0.05], [0.015, 0.1], [0.0, 0.13]]
            wyn.append({"typ": "obrot", "nazwa": "ognik %d" % nr, "siatka": "Orbita_%d" % nr, "profil": prof,
                        "srodek": [_r(v) for v in P], "segm": 10, "ton": "neon_ognik", "bez_decymacji": True})
            Z.setdefault("ogniki", []).append({"nazwa": "Orbita_%d" % nr, "promien": rho, "kat": th})
        return wyn
    paleta = {"leczysko": "383C44", "lesk": "5B6068", "srebro": "BAC1CF", "srebro_cien": "8087A0",
              "owijka": "3F5A48", "owijka_ciemna": "27382D", "cieciwa": "17181C", "neon_ognik": "6DF3D8"}
    opis = BB.luk("legenda_lowca_ognikow", "legenda_lowca_ognikow", 2.0, maska, cieciwa, y_chwytu=360.0,
                  konce=("ikona", "ikona"), pomin=[(215, 320), (405, 510)], ozdoby=ozdoby, paleta=paleta, budzet=3300,
                  grubosc=1.0, rmin=0.05, tony=tony, owijka={"od": 322, "do": 404, "ton": "owijka",
                                                               "pas": "owijka_ciemna", "n": 7, "grubosc": 0.012},
                  cieciwa_r=0.012)
    S_ = opis["skala_px"]
    ogn = Z["ogniki"]
    opis["siatki"] = {"legenda_lowca_ognikow": {"budzet": 3300},
                      "Orbita_1": {"budzet": 320, "neon": "6DF3D8"}, "Orbita_2": {"budzet": 320, "neon": "6DF3D8"},
                      "Orbita_3": {"budzet": 320, "neon": "6DF3D8"}}
    cz_ef = {o["nazwa"]: {"neon": "6DF3D8", "orbita": 1.0, "promien": o["promien"], "kat": o["kat"], "puls": 0.5}
             for o in ogn}
    c0 = Z["srodek"]
    opis["efekty"] = efekty_wzor(
        "legenda_lowca_ognikow", "Łuk Łowcy Błędnych Ogników", "Łowca Błędnych Ogników", "zwiadowca", "6DF3D8", "B8FFF0",
        "orbita,smuga,aura",
        {"Efekt_Orbita": zaczep(c0, (0, 0, 0), "górny koniec łęczyska; oś Y = oś orbity trzech ogników (promień 0,22)"),
         "Efekt_Iskry": zaczep(c0, (0, 0, 0), "płomyki ogników na górnym końcu (aura); drugi koniec łęczyska: Efekt_Smuga0 − 1,9 Y"),
         "Efekt_Smuga0": zaczep((0.0, 0.0, -0.05), (0, 0, 0), "początek smugi strzału: cięciwa w majdanie"),
         "Efekt_Smuga1": zaczep((0.0, 0.0, 0.45), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")},
        cz_ef, 0.5, orbita={"predkosc": 70, "os": "Efekt_Orbita", "kepler": False})
    return cieciwa_osobno(opis, "legenda_lowca_ognikow")


# =========================================================================== MAG (Bagno): Arcydruid Pradawnej Ropuchy
def arcydruid():
    """Sękaty, kręty kostur z konara (linia środkowa i grubość z ikony, szablon kostur()), u góry drewno rozwidla się
    w „dłoń” trzymającą zieloną kulę (dwa palce po bokach), na niej siedzi złota ropucha (metaballe: korpus, głowa z
    przymkniętymi oczami, łapa przytulająca kulę, uda; jaśniejszy brzuch). Świecą: Swiec_Kula (zielona szklana kula,
    pulsuje); krążą trzy świetliki (Orbita_1–3, neon żółtozielony) wokół kuli w płaszczyźnie poziomej. Lustro X:
    głowica na zewnątrz prawej łapy, z dala od głowy kota. Chwyt w 42% długości od dołu."""
    import numpy as np
    bg = BG
    Z = {}

    def maska(im):
        return im[..., 3] > 128                      # poniżej y = 300 sylwetka to samo drzewce (z obrysem)

    def y_drz(im, alfa):
        ys = np.nonzero(alfa.any(1))[0]
        return 300, int(ys.max()) - 6

    def tony(c):
        return [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [320, 40]},
                {"ton": "ciecie", "koniec": True, "t": [0.0, 0.1]}]

    def ozdoby(c):
        S = c["S"]
        wyn = []
        ke = lambda x, y, z=0.0: [_r(S.x(x)), _r(S.y(y)), _r(z)]                    # noqa: E731
        # rozwidlenie: „dłoń” z konara — pień rozszerza się ku kuli, dwa palce obejmują ją po bokach
        xs0, ys0 = float(c["xs"][0]), float(c["ys"][0])
        dlon = [ke(xs0, ys0 + 6), ke(xs0 + 12, ys0 - 28), ke(xs0 + 30, ys0 - 52)]
        wyn.append({"typ": "loft", "nazwa": "dlon", "punkty": dlon, "a": [_r(c["rr"][-1] * 1.05), 0.115, 0.12],
                    "b": [_r(c["rr"][-1]), 0.1, 0.1], "n": 2.0, "segm": 12, "szer": (1, 0, 0),
                    "konce": ["plaski", "kopula"], "ton": "drewno",
                    "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [320, 40]}]})
        palce = (((xs0 + 20, ys0 - 42), (458, 262), (472, 220), (470, 168)),        # prawy: pod kulą i wzdłuż jej prawej strony
                 ((xs0 + 14, ys0 - 44), (352, 245), (338, 215), (342, 188)))        # lewy: pod ropuchą
        for n, pp in enumerate(palce):
            pk = [ke(x, y, 0.01 * n) for x, y in pp]
            wyn.append({"typ": "loft", "nazwa": "palec %d" % n, "punkty": pk, "a": [0.085, 0.07, 0.055, 0.04],
                        "b": [0.08, 0.065, 0.05, 0.036], "n": 2.0, "segm": 10, "szer": (1, 0, 0),
                        "konce": ["plaski", "kopula"], "ton": "drewno",
                        "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}]})
        # kula: szkło-neon (Swiec_Kula)
        kc, rk = ke(408, 190, 0.02), 0.205
        wyn.append({"typ": "obrot", "nazwa": "kula", "siatka": "Swiec_Kula", "profil": kula_prof(rk, 12), "srodek": kc,
                    "segm": 20, "ton": "neon_kula", "bez_decymacji": True})
        Z["kula"] = kc
        # ropucha: metaballe w układzie ikony (px → studa), głowa w prawo, siedzi na kuli z lewej-góry
        def kk(x, y, z, rx, ry, rz):                  # metaballe są ciaśniejsze niż podany rozmiar: ×1,45
            return [_r(S.x(x)), _r(S.y(y)), _r(z), _r(S.d(rx) * 1.45), _r(S.d(ry) * 1.45), _r(S.d(rz) * 1.45)]
        zaba = [kk(326, 150, 0.0, 50, 58, 42), kk(312, 120, 0.0, 34, 38, 34),            # korpus (pionowy) i grzbiet
                kk(384, 96, 0.03, 50, 38, 40), kk(430, 100, 0.03, 26, 17, 24),           # głowa i pysk
                kk(372, 126, 0.03, 28, 22, 30),                                          # szyja / gardło
                kk(302, 206, 0.13, 34, 30, 18), kk(310, 206, -0.13, 34, 30, 18),         # uda
                kk(340, 238, 0.12, 30, 12, 13), kk(340, 238, -0.12, 30, 12, 13),         # stopy
                kk(372, 160, 0.18, 17, 24, 12), kk(388, 180, 0.2, 18, 12, 12)]           # łapa na kuli
        wyn.append({"typ": "kule", "nazwa": "ropucha", "kule": zaba, "rozdz": 0.02, "prog": 0.6,
                    "ton": "zaba", "tony": [{"ton": "zaba_jasna", "ny": [0.55, 1.0]},
                                           {"ton": "zaba_brzuch", "ny": [-1.0, -0.55]}],
                    "kropki": [{"p": ke(446, 100, 0.1), "r": 0.022, "ton": "zaba_ciemna"},
                               {"p": ke(446, 100, -0.1), "r": 0.022, "ton": "zaba_ciemna"}],
                    "waga_budzetu": 1.0})
        for zn in (1, -1):                                                # oczy: wypukłe, powieka przymknięta
            wyn.append({"typ": "obrot", "nazwa": "oko", "profil": kula_prof(0.065, 8), "srodek": ke(378, 60, zn * 0.13),
                        "segm": 10, "ton": "zaba_oko", "skala": (1.0, 0.9, 1.0),
                        "kropki": [{"kier": [0.6, 0.15, zn * 0.8], "r": 38, "ton": "zaba_ciemna"}],
                        "bez_decymacji": True})
        # świetliki: trzy małe neony na orbicie wokół kuli (oś Y, promień 0,42)
        for nr, (th, h) in enumerate(((10.0, 0.12), (130.0, -0.06), (250.0, 0.2)), start=1):
            rho = 0.42
            P = [kc[0] + rho * math.sin(math.radians(th)), kc[1] + h, 0.0 + rho * math.cos(math.radians(th))]
            wyn.append({"typ": "obrot", "nazwa": "swietlik %d" % nr, "siatka": "Orbita_%d" % nr, "profil": kula_prof(0.04, 7),
                        "srodek": [_r(v) for v in P], "segm": 8, "skala": (1.0, 1.25, 1.0), "ton": "neon_swietlik",
                        "bez_decymacji": True})
            Z.setdefault("swietliki", []).append({"nazwa": "Orbita_%d" % nr, "promien": rho, "kat": th})
        return wyn
    paleta = {"drewno": "7E5A3A", "drewno_jasne": "A57C52", "drewno_ciemne": "4F3625", "ciecie": "C9A27A",
              "zaba": "E3A23A", "zaba_jasna": "F3C45C", "zaba_brzuch": "F7DC8E", "zaba_ciemna": "5A3A18",
              "zaba_oko": "F2E6C2", "neon_kula": "5DE08B", "neon_swietlik": "E8FF7E"}
    opis = BB.kostur("legenda_arcydruid", "legenda_arcydruid", 2.5, maska, y_drz, chwyt=0.42, lustro_x=True, ozdoby=ozdoby,
                     paleta=paleta, budzet=3600, tony=tony, rmin=0.04, grubosc=1.0, wygl=15)
    mx = lambda p: [-p[0], p[1], p[2]]                       # noqa: E731  — lustro X (głowica na zewnątrz prawej łapy)
    kc = mx(Z["kula"])
    opis["siatki"] = {"legenda_arcydruid": {"budzet": 3600}, "Swiec_Kula": {"budzet": 500, "neon": "5DE08B"},
                      "Orbita_1": {"budzet": 150, "neon": "E8FF7E"}, "Orbita_2": {"budzet": 150, "neon": "E8FF7E"},
                      "Orbita_3": {"budzet": 150, "neon": "E8FF7E"}}
    cz_ef = {"Swiec_Kula": {"neon": "5DE08B", "puls": 0.8}}
    for o in Z["swietliki"]:
        cz_ef[o["nazwa"]] = {"neon": "E8FF7E", "orbita": 1.0, "promien": o["promien"], "kat": o["kat"], "puls": 0.6,
                             "migotanie": True}
    S = BG  # noqa: F841
    opis["efekty"] = efekty_wzor(
        "legenda_arcydruid", "Kostur Pradawnej Ropuchy", "Arcydruid Pradawnej Ropuchy", "mag", "5DE08B", "E8FF7E",
        "orbita,puls,aura",
        {"Efekt_Orbita": zaczep(kc, (0, 0, 0), "środek zielonej kuli; oś Y = oś orbity trzech świetlików (promień 0,42)"),
         "Efekt_Iskry": zaczep(kc, (0, 0, 0), "zarodniki światła wokół kuli i kapelusza ropuchy (aura)"),
         "Efekt_Smuga0": zaczep([kc[0], kc[1] - 0.5, 0.0], (0, 0, 0), "dół smugi: drzewce pod kulą (zapas, bez słowa smuga)"),
         "Efekt_Smuga1": zaczep([kc[0], kc[1] + 0.3, 0.0], (0, 0, 0), "góra smugi: nad ropuchą (zapas)")},
        cz_ef, 0.6, orbita={"predkosc": 50, "os": "Efekt_Orbita", "kepler": False})
    return opis


# =========================================================================== WOJOWNIK (Dżungla): Pancernik Ruin
GLIFY = {"a": [[(-0.5, 0.7), (0.0, -0.8), (0.5, 0.7)], [(0.0, -0.8), (0.0, 0.1)]],
         "b": [[(-0.6, -0.35), (0.0, 0.5), (0.6, -0.35)]],
         "c": [[(0.0, -0.9), (0.0, 0.9)], [(-0.5, 0.5), (0.0, -0.05), (0.5, 0.5)]],
         "d": [[(-0.3, -0.9), (-0.3, 0.9)], [(-0.3, 0.6), (0.5, 0.2), (-0.3, -0.2)]],
         "e": [[(-0.55, 0.0), (0.55, 0.0)], [(0.0, -0.7), (0.0, 0.7)], [(-0.4, 0.55), (0.0, 0.7), (0.4, 0.55)]]}


def kamienny_mlot():
    """Kamienny młot-topór: drewniana rękojeść (kamienne głowice na obu końcach), kamienny kołnierz, kamienny trzon
    głowicy z rzemieniami na krzyż, po lewej bryła młota, po prawej duża płyta topora, nad trzonem kamienna nasadka.
    Kontur i proporcje z ikony (wyprostowanej; rękojeść pionowo). Runy (Swiec_Runy, cyjan) to cienkie ścieżki na
    kamieniu — na płycie topora, trzonie i kołnierzu, po obu stronach. Chwyt „miecz” w połowie rękojeści."""
    K = 0.88                                      # głowica 1,3 studa szerokości wchodziła w głowę kota: broń 1,76 studa
    S = BG.Skala(K * 2.0 / 700.0, 339.0, 560.0)

    def kk(lst):
        return [_r(v * K) for v in lst]

    def p(x, y, z=0.0):
        return S.p(x, y, z)
    wyn = []
    # rękojeść
    wyn.append({"typ": "loft", "nazwa": "rekojesc", "punkty": [p(339, 468), p(339, 560), p(340, 652)],
                "a": kk([0.088, 0.092, 0.1]), "b": kk([0.084, 0.088, 0.096]), "n": 2.2, "segm": 14, "szer": (1, 0, 0),
                "konce": ["plaski", "plaski"], "ton": "drewno",
                "tony": [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [330, 30]},
                         {"ton": "drewno_jasne", "kat": [88, 92]}], "bez_decymacji": True})

    def walec(nazwa, cx, cy, r_px, h_px, ton, jasny, ciemny, tilt=0.0):
        r, h = S.d(r_px), S.d(h_px)
        prof = [[0.0, -h], [r * 0.82, -h], [r, -h * 0.78], [r, h * 0.7], [r * 0.9, h], [0.0, h]]
        return {"typ": "obrot", "nazwa": nazwa, "profil": [[_r(a), _r(b)] for a, b in prof], "srodek": p(cx, cy),
                "rot": (0, 0, tilt), "segm": 18, "ton": ton, "bez_decymacji": True,
                "tony": [{"ton": ciemny, "seg": [0, 1.5]}, {"ton": jasny, "seg": [4, 5.5]}]}
    wyn.append(walec("glowica dolna", 328, 692, 62, 38, "kamien", "kamien_jasny", "kamien_ciemny"))
    wyn.append(walec("kolnierz", 338, 410, 48, 62, "kamien_jasny", "kamien_jasny", "kamien_ciemny"))
    wyn.append(walec("nasadka", 348, 68, 66, 32, "kamien", "kamien_jasny", "kamien_ciemny"))
    # trzon głowicy: kamienny blok o ściętych krawędziach
    wyn.append({"typ": "loft", "nazwa": "trzon", "punkty": [p(337, 352), p(337, 225), p(337, 100)],
                "a": kk([0.205, 0.21, 0.205]), "b": kk([0.15, 0.155, 0.15]), "n": 3.0, "segm": 16, "szer": (1, 0, 0),
                "konce": ["plaski", "plaski"], "ton": "kamien",
                "tony": [{"ton": "kamien_jasny", "kat": [60, 120]}, {"ton": "kamien_ciemny", "kat": [240, 300]}],
                "bez_decymacji": True})
    # młot (po lewej): bryła o ściętych narożach, szersza przy trzonie
    wyn.append({"typ": "loft", "nazwa": "mlot", "punkty": [p(160, 214), p(215, 214), p(295, 214)],
                "a": kk([0.2, 0.236, 0.25]), "b": kk([0.15, 0.17, 0.17]), "n": 2.8, "segm": 16, "szer": (0, 1, 0),
                "konce": ["kopula", "plaski"], "kopula": 0.7, "ton": "kamien",
                "tony": [{"ton": "kamien_jasny", "ny": [0.55, 1.0]}, {"ton": "kamien_ciemny", "ny": [-1.0, -0.5]}],
                "bez_decymacji": True})
    # topór (po prawej): płyta od trzonu ku ostrzu, cienka ku krawędzi
    xo = [408, 440, 490, 540, 580, 603]
    yc = [245, 258, 270, 265, 252, 255]
    ah = [105, 150, 172, 164, 128, 52]
    bt = [0.095, 0.075, 0.058, 0.043, 0.03, 0.016]
    wyn.append({"typ": "loft", "nazwa": "topor", "punkty": [p(x, y) for x, y in zip(xo, yc)],
                "a": [_r(S.d(v)) for v in ah], "b": kk(bt), "n": 2.3, "segm": 22, "szer": (0, 1, 0),
                "konce": ["plaski", "kopula"], "kopula": 0.8, "ton": "kamien",
                "tony": [{"ton": "kamien_jasny", "t": [0.55, 1.0]}, {"ton": "kamien_ciemny", "ny": [-1.0, -0.8]}],
                "bez_decymacji": True})
    # rzemienie na krzyż przez trzon (przód i tył)
    for zn in (1, -1):
        for k, (a, b) in enumerate((((268, 140), (402, 330)), ((268, 332), (405, 140)))):
            pk = [p(a[0], a[1], zn * 0.168 * K), p((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, zn * 0.172 * K), p(b[0], b[1], zn * 0.168 * K)]
            wyn.append(BB.rurka("rzemien %d%s" % (k, "+" if zn > 0 else "-"), pk, 0.027 * K, "rzemien",
                                [{"ton": "rzemien_jasny", "ny": [0.5, 1.0]}], konce=("kopula", "kopula"), segm=8))
    # runy: Swiec_Runy
    runy = []
    gl = (("a", 322, 155, 20, 0.158), ("c", 332, 316, 22, 0.158), ("e", 475, 198, 34, 0.066), ("b", 472, 252, 30, 0.066),
          ("d", 478, 304, 32, 0.066), ("a", 312, 403, 14, 0.14), ("c", 340, 405, 14, 0.14), ("e", 367, 402, 13, 0.14))
    for n, (g, cx, cy, sz, z) in enumerate(gl):
        for zn in ((1, -1) if n < 5 else (1,)):
            for j, linia in enumerate(GLIFY[g]):
                pts = [p(cx + sz * u, cy - sz * v, zn * z * K) for u, v in linia]
                runy.append(BB.rurka("runa %d.%d%s" % (n, j, "+" if zn > 0 else "-"), pts, 0.011, "neon_runy",
                                     konce=("kopula", "kopula"), segm=4, bez_decymacji=True))
    wyn += swiec(runy, "Swiec_Runy")
    paleta = {"drewno": "7B5E43", "drewno_jasne": "A3825A", "drewno_ciemne": "533E2C", "kamien": "8A9692",
              "kamien_jasny": "B1BDB9", "kamien_ciemny": "5D6865", "rzemien": "8A6847", "rzemien_jasny": "AD8A62",
              "neon_runy": "3DF0E4"}
    opis = {"id": "legenda_pancernik", "klucz": "legenda_pancernik", "paleta": paleta, "budzet": 3800, "czesci": wyn,
            "zaczep": "RightGripAttachment", "skala_px": S.s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -40), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 75, -40), "kamera": (0.0, 0.2, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-30, -35, -35), "kamera": (0.0, 0.1, 1.0)}]}
    opis["siatki"] = {"legenda_pancernik": {"budzet": 3800}, "Swiec_Runy": {"budzet": 1500, "neon": "3DF0E4"}}
    opis["efekty"] = efekty_wzor(
        "legenda_pancernik", "Kamienny Młot Pancernika Ruin", "Pancernik Ruin", "wojownik", "3DF0E4", "B8FFF8",
        "puls,krytyk",
        {"Efekt_Orbita": zaczep(p(505, 270), (0, 0, 0), "środek płyty topora; początek wybuchu krytyka (kamienne okruchy i cyjan)"),
         "Efekt_Iskry": zaczep(p(480, 250), (0, 0, 0), "iskry z run na płycie topora"),
         "Efekt_Smuga0": zaczep(p(598, 150), (0, 0, 0), "góra krawędzi ostrza"),
         "Efekt_Smuga1": zaczep(p(540, 420), (0, 0, 0), "dół krawędzi ostrza")},
        {"Swiec_Runy": {"neon": "3DF0E4", "puls": 0.9}}, 0.55)
    return opis


# =========================================================================== ZWIADOWCA (Dżungla): Pióra Jaguara Cienia
def luk_jaguara():
    """Czarny łuk z fioletem: łęczysko z ikony (szablon luk(): środek ciemnej maski wiersz po wierszu, w rzędach
    rękawów rozszerza się jak rogi), końce zagięte w haki na zewnątrz, zielono-fioletowa owijka majdanu, fioletowa
    cięciwa, pięć piór (fioletowe i jedno złote) przy rękawach. Złote cętki z ikony (pierścienie i kropki, położenie
    z maski koloru) to Swiec_Cetki (Neon złoto) — osobna siatka nałożona na łęczysko po obu stronach. Smuga fioletowa
    (Efekt_Smuga0/1 przy cięciwie i przed łukiem). Chwyt na majdanie."""
    import cv2
    import numpy as np
    bg = BG
    Z = {}
    oryg_lok = BB._lok

    def maska(im):
        H, S_, V = bg.hsv(im)
        a = im[..., 3] > 128
        ciemne = (V < 0.34) & (S_ < 0.6) & a
        zlote = (H > 30) & (H < 62) & (S_ > 0.5) & (V > 0.55) & a
        m = (ciemne | zlote).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        Z["m_ciemna"] = m.astype(bool)
        Z["zlote"] = zlote
        return m.astype(bool)

    def cieciwa(im, m):
        H, S_, V = bg.hsv(im)
        nit = (H > 255) & (H < 295) & (S_ > 0.25) & (V > 0.4) & (im[..., 3] > 128) | ((H > 255) & (H < 295) & (S_ > 0.25)
                                                                                        & (V > 0.4))
        nit[:, 330:] = False
        nit[:90] = False
        nit[665:] = False
        ys, xs = np.nonzero(nit)
        x_c = float(np.median(xs))
        w = np.abs(xs - x_c) < 8
        return x_c, float(ys[w].min()), float(ys[w].max())

    def tony(c):
        t0, t1 = c["t_y"](c["y0"]), c["t_y"](c["y1"])
        return [{"ton": "lesk", "kat": [60, 120]}]

    def ozdoby(c):
        S, wyn = c["S"], []
        lin, pr = c["sciezka"], c["promien"]
        zs = np.array([q[0] for q in lin])
        ysl = np.array([q[1] for q in lin])
        o = np.argsort(ysl)
        zc = lambda y: float(np.interp(y, ysl[o], zs[o]))                    # noqa: E731
        rc = lambda y: float(np.interp(y, ysl[o], np.array(pr)[o]))          # noqa: E731
        # cętki: plamy złota z ikony na łęczysku (po obu stronach, X = ±grubość)
        zl = Z["zlote"].copy()
        blisko = cv2.dilate(Z["m_ciemna"].astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
        zl &= blisko
        zl[:, :330] = zl[:, :330]
        zl[:60] = False
        pl = BG.plamy(cv2.morphologyEx(zl.astype(np.uint8), cv2.MORPH_CLOSE,
                                       cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(bool), 40)
        cetki = []
        for (cx, cy, pole, (bx, by, bw, bh)) in pl:
            y = S.y(cy)
            if y > c["S"].y(c["y0"] - 5) or y < c["S"].y(c["y1"] + 5):
                if not (S.y(c["y1"]) <= y <= S.y(c["y0"])):
                    continue
            if cx < c["x_c"] + 25:
                continue
            r_px = math.sqrt(pole / math.pi)
            dz = S.x(cx) - zc(y)
            rb = max(0.05, rc(y))
            if abs(dz) > 0.95 * rb:
                dz = math.copysign(0.95 * rb, dz)
            xf = 0.92 * rb * math.sqrt(max(0.0, 1.0 - (dz / rb) ** 2))
            cetki.append((y, zc(y) + dz, xf, S.d(r_px), bw > 26 and bh > 26))
        for n, (y, z, xf, r, pierscien) in enumerate(cetki):
            for zn in (1, -1):
                if pierscien:
                    R, t = max(0.03, r * 0.82), max(0.008, r * 0.22)
                    prof = [[_r(R - t), 0.0], [_r(R), _r(-t)], [_r(R + t), 0.0], [_r(R), _r(t)], [_r(R - t), 0.0]]
                else:
                    rr = max(0.014, r * 0.9)
                    prof = [[0.0, -0.004], [_r(rr), -0.004], [_r(rr), 0.01], [_r(rr * 0.8), 0.014], [0.0, 0.014]]
                wyn.append({"typ": "obrot", "nazwa": "cetka %d%s" % (n, "+" if zn > 0 else "-"), "siatka": "Swiec_Cetki",
                            "profil": prof, "srodek": [_r(zn * xf), _r(y), _r(z)], "rot": (0, 0, -zn * 90),
                            "segm": 8, "ton": "neon_cetki", "bez_decymacji": True})
        # pióra: płaskie liście w płaszczyźnie łuku przy rękawach
        def pioro(nazwa, baza, czub, szer, ton, ton2, zn=0.0):
            (bx, by), (tx, ty) = baza, czub
            pk, a_, b_ = [], [], []
            for u in (0.0, 0.2, 0.45, 0.7, 0.9, 1.0):
                x = bx + (tx - bx) * u + 6 * math.sin(u * math.pi) * (1 if tx > bx else -1)
                y = by + (ty - by) * u
                pk.append([_r(zn * 0.0 + 0.0), _r(S.y(y)), _r(S.x(x))])
                a_.append(0.012)
                b_.append(_r(S.d(szer) * (0.35, 0.8, 1.0, 0.85, 0.4, 0.05)[(0.0, 0.2, 0.45, 0.7, 0.9, 1.0).index(u)]))
            return {"typ": "loft", "nazwa": nazwa, "punkty": pk, "a": a_, "b": b_, "n": 2.2, "segm": 10,
                    "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 0.9, "ton": ton,
                    "tony": [{"ton": ton2, "kat": [75, 105]}, {"ton": ton2, "kat": [255, 285]}], "bez_decymacji": True}
        wyn.append(pioro("pioro 0", (434, 300), (452, 176), 24, "pioro", "pioro_jasne"))
        wyn.append(pioro("pioro 1", (440, 304), (496, 232), 24, "pioro", "pioro_jasne"))
        wyn.append(pioro("pioro 2", (416, 506), (402, 602), 24, "pioro", "pioro_jasne"))
        wyn.append(pioro("pioro 3", (434, 510), (468, 590), 22, "pioro_zlote", "pioro_zlote_jasne"))
        wyn.append(pioro("pioro 4", (428, 506), (436, 612), 22, "pioro", "pioro_jasne"))
        wyn.append(BB.wiazanie("wiazanie gorne", c, c["y0"] + 34, "wiazanie", "wiazanie_ciemne", dl=0.03, grubosc=0.01))
        wyn.append(BB.wiazanie("wiazanie dolne", c, c["y1"] - 34, "wiazanie", "wiazanie_ciemne", dl=0.03, grubosc=0.01))
        Z["cetki"] = len(cetki)
        # haki na końcach łęczyska (zagięcie na zewnątrz, 210°): spirala jak w szablonie luk(), ale łagodniejsza
        for nazwa, pp, r_k in (("hak gorny", [lin[1], lin[0]], pr[0]), ("hak dolny", [lin[-2], lin[-1]], pr[-1])):
            najlepszy = None
            for znak in (1, -1):
                g = oryg_lok(pp, 210, 0.09, 0.055, znak)
                if najlepszy is None or g[len(g) // 2][0] > najlepszy[len(g) // 2][0]:
                    najlepszy = g
            pk = [[0.0, _r(pp[1][1]), _r(pp[1][0])]] + [[0.0, _r(y), _r(z)] for z, y in najlepszy]
            rr_ = [_r(r_k * (1.0 - 0.4 * i / len(pk))) for i in range(len(pk))]
            wyn.append({"typ": "loft", "nazwa": nazwa, "punkty": pk, "a": [_r(r * 0.92) for r in rr_], "b": rr_, "n": 2.0,
                        "segm": 10, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "ton": "leczysko",
                        "bez_decymacji": True})
        return wyn
    paleta = {"leczysko": "2D2A38", "lesk": "4A4560", "owijka": "6A4A9A", "owijka_ciemna": "3E2A66",
              "cieciwa": "9B6FD0", "wiazanie": "7C55B8", "wiazanie_ciemne": "463068",
              "pioro": "7B4FB8", "pioro_jasne": "B089E8", "pioro_zlote": "DDA73F", "pioro_zlote_jasne": "F5CF77",
              "neon_cetki": "FFC83D"}
    if True:
        opis = BB.luk("legenda_jaguar", "legenda_jaguar", 2.1, maska, cieciwa, y_chwytu=380.0,
                      konce=("zawijas", "zawijas"), ozdoby=ozdoby, paleta=paleta, budzet=3300, grubosc=1.0, rmin=0.05,
                      tony=tony, owijka={"od": 338, "do": 424, "ton": "owijka", "pas": "owijka_ciemna", "n": 6,
                                          "grubosc": 0.014}, cieciwa_r=0.012)
    opis["siatki"] = {"legenda_jaguar": {"budzet": 3300}, "Swiec_Cetki": {"budzet": 900, "neon": "FFC83D"}}
    opis["efekty"] = efekty_wzor(
        "legenda_jaguar", "Łuk Jaguara Cienia", "Pióra Jaguara Cienia", "zwiadowca", "FFC83D", "9A5CF0",
        "puls,smuga,krytyk",
        {"Efekt_Orbita": zaczep((0.0, 0.0, 0.0), (0, 0, 0), "majdan; początek rozbłysku cętek przy krytyku"),
         "Efekt_Iskry": zaczep((0.0, 0.0, 0.1), (0, 0, 0), "złote iskry z cętek (krytyk)"),
         "Efekt_Smuga0": zaczep((0.0, 0.0, -0.05), (0, 0, 0), "początek fioletowej smugi strzału: cięciwa w majdanie"),
         "Efekt_Smuga1": zaczep((0.0, 0.0, 0.5), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")},
        {"Swiec_Cetki": {"neon": "FFC83D", "puls": 0.5}}, 0.5)
    opis["efekty"]["kolor_smugi"] = "9A5CF0"
    return cieciwa_osobno(opis, "legenda_jaguar")


# =========================================================================== MAG (Dżungla): Kapłan Zaćmienia
def berlo_zacmienia():
    """Berło Zaćmienia: fioletowe drzewce w złotych oprawach (kontur z ikony, szablon kostur()), u dołu złoty grot,
    u góry złota kołyska-półksiężyc z listkiem i czarna kula zaćmienia (spłaszczona). Korona światła (Swiec_Korona,
    Neon złoto) to jasny pierścień wokół tarczy i dwanaście płaskich języków-promieni o różnej długości — płomienie
    z ikony jako osobna część, której klient może zmieniać jasność (puls, migotanie). Lustro X: głowica na zewnątrz
    prawej łapy, z dala od głowy kota. Chwyt w 42% długości od dołu."""
    import numpy as np
    Z = {}

    def maska(im):
        return im[..., 3] > 128

    def y_drz(im, alfa):
        return 296, 640

    def tony(c):
        t = c["t"]
        wyn = [{"ton": "zloto", "t": [0.0, _r(t(598))]}, {"ton": "zloto", "t": [_r(t(346)), 1.0]},
               {"ton": "zloto_jasne", "t": [_r(t(612)), _r(t(626))]}, {"ton": "zloto_jasne", "kat": [150, 215], "t": [_r(t(346)), 1.0]},
               {"ton": "drzewce_jasne", "kat": [150, 215], "t": [_r(t(598)), _r(t(346))]},
               {"ton": "drzewce", "kat": [320, 40], "t": [_r(t(598)), _r(t(346))]},
               {"ton": "drzewce_ciemne", "kat": [330, 30], "t": [_r(t(598)), _r(t(346))]}]
        return [r for r in wyn if r.get("t") is None or r["t"][0] < r["t"][1]]

    def ozdoby(c):
        S = c["S"]
        wyn = []
        xc = float(np.interp(450.0, c["ys"], c["xs"]))

        def p(x, y, z=0.0):
            return S.p(x, y, z)
        # grot u dołu
        cb = p(xc, 640)
        wyn.append({"typ": "obrot", "nazwa": "grot", "profil": [[0.0, 0.0], [_r(S.d(30)), 0.0], [_r(S.d(21)), _r(-S.d(40))],
                                                                  [_r(S.d(9)), _r(-S.d(75))], [0.0, _r(-S.d(86))]],
                    "srodek": cb, "segm": 14, "ton": "zloto", "tony": [{"ton": "zloto_jasne", "seg": [0, 0.5]}],
                    "bez_decymacji": True})
        # opaski: pierścienie na drzewcu
        for n, (y, rk) in enumerate(((346, 38), (600, 36), (650, 40))):
            r_ = S.d(rk)
            wyn.append(BB.rurka("opaska %d" % n, BB.pierscien(p(xc, y), (1, 0, 0), (0, 0, 1), r_, 18), 0.024, "zloto_jasne",
                                konce=("otwarty", "otwarty"), segm=6, szer=(0, 1, 0), bez_decymacji=True))
        # kołyska: półksiężyc pod tarczą (rogi w górę) i listek pośrodku
        pk = [p(*q) for q in ((312, 204), (322, 238), (348, 262), (380, 270), (412, 262), (438, 238), (448, 204))]
        wyn.append({"typ": "loft", "nazwa": "kolyska", "punkty": pk, "a": [0.03, 0.06, 0.07, 0.072, 0.07, 0.06, 0.03],
                    "b": [0.03, 0.055, 0.065, 0.068, 0.065, 0.055, 0.03], "n": 2.0, "segm": 12, "szer": (0, 0, 1),
                    "konce": ["kopula", "kopula"], "ton": "zloto",
                    "tony": [{"ton": "zloto_jasne", "ny": [0.5, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.6]}],
                    "bez_decymacji": True})
        wyn.append({"typ": "obrot", "nazwa": "listek", "profil": [[0.0, 0.0], [_r(S.d(20)), 0.0], [_r(S.d(10)), _r(S.d(26))],
                                                                    [0.0, _r(S.d(44))]],
                    "srodek": p(380, 252, 0.05), "skala": (1.0, 1.0, 0.45), "segm": 10, "ton": "zloto_jasne",
                    "bez_decymacji": True})
        # tarcza zaćmienia
        cd = p(365, 108, 0.0)
        r_d = S.d(78)
        wyn.append({"typ": "obrot", "nazwa": "tarcza", "profil": U._kula(r_d, 14), "srodek": cd, "skala": (1.0, 1.0, 0.78),
                    "segm": 28, "ton": "tarcza", "bez_decymacji": True,
                    "kropki": [{"kier": [-0.4, 0.55, 0.7], "r": 14, "ton": "tarcza_blik"}]})
        Z["tarcza"] = cd
        # korona: pierścień + języki (Swiec_Korona)
        R0 = S.d(94)
        kor = [BB.rurka("pierscien korony", BB.pierscien(cd, (1, 0, 0), (0, 1, 0), R0, 40), 0.034, "neon_korona",
                        konce=("otwarty", "otwarty"), segm=8, szer=(0, 0, 1), bez_decymacji=True)]
        dl = (72, 42, 78, 48, 70, 40, 76, 50, 66, 44, 74, 46)
        for k, L_px in enumerate(dl):
            ph = 2 * math.pi * k / len(dl) + 0.18
            L_ = S.d(L_px)
            rb = S.d(20 if k % 2 == 0 else 15)
            baza = [cd[0] + (R0 - 0.01) * math.cos(ph), cd[1] + (R0 - 0.01) * math.sin(ph), 0.0]
            kor.append({"typ": "obrot", "nazwa": "jezyk %d" % k,
                        "profil": [[0.0, 0.0], [_r(rb), 0.0], [_r(rb * 0.62), _r(L_ * 0.45)], [_r(rb * 0.22), _r(L_ * 0.85)],
                                   [0.0, _r(L_)]],
                        "srodek": [_r(v) for v in baza], "rot": (0, 0, _r(math.degrees(ph) - 90.0 + 9.0 * math.sin(k * 1.7), 2)),
                        "skala": (1.0, 1.0, 0.38), "segm": 8, "ton": "neon_korona", "bez_decymacji": True})
        wyn += swiec(kor, "Swiec_Korona")
        return wyn
    paleta = {"drzewce": "5E4D92", "drzewce_jasne": "8573C0", "drzewce_ciemne": "3A2F63", "zloto": "DDA23B",
              "zloto_jasne": "F5D17A", "zloto_ciemne": "A06E1E", "tarcza": "0B0710", "tarcza_blik": "2A2133",
              "neon_korona": "FFC23A"}
    opis = BB.kostur("legenda_kaplan_zacmienia", "legenda_kaplan_zacmienia", 2.5, maska, y_drz, chwyt=0.42, lustro_x=True,
                     ozdoby=ozdoby, paleta=paleta, budzet=3000, tony=tony, rmin=0.04, grubosc=0.85, wygl=11, ton="drzewce")
    mx = lambda q: [-q[0], q[1], q[2]]                       # noqa: E731
    cd = mx(Z["tarcza"])
    opis["siatki"] = {"legenda_kaplan_zacmienia": {"budzet": 3000}, "Swiec_Korona": {"budzet": 1500, "neon": "FFC23A"}}
    opis["efekty"] = efekty_wzor(
        "legenda_kaplan_zacmienia", "Berło Zaćmienia", "Kapłan Zaćmienia", "mag", "FFC23A", "FF8A1E",
        "aura,puls,krytyk",
        {"Efekt_Orbita": zaczep(cd, (0, 0, 0), "środek tarczy zaćmienia; początek złotych promieni (Kula ognia, krytyk)"),
         "Efekt_Iskry": zaczep(cd, (0, 0, 0), "iskry i żar z korony (aura)"),
         "Efekt_Smuga0": zaczep([cd[0], cd[1] - 0.45, 0.0], (0, 0, 0), "dół smugi: kołyska (zapas, bez słowa smuga)"),
         "Efekt_Smuga1": zaczep([cd[0], cd[1] + 0.35, 0.0], (0, 0, 0), "góra smugi: nad koroną (zapas)")},
        {"Swiec_Korona": {"neon": "FFC23A", "puls": 0.7, "migotanie": True}}, 0.6)
    return opis


# =========================================================================== katalog, chwyty, nazwy
BRONIE = {"legenda_krol_topieli": krol_topieli, "legenda_lowca_ognikow": lowca_ognikow,
          "legenda_arcydruid": arcydruid, "legenda_pancernik": kamienny_mlot,
          "legenda_jaguar": luk_jaguara, "legenda_kaplan_zacmienia": berlo_zacmienia}
NAZWY = {"legenda_krol_topieli": "Szabla Króla Topieli (Król Topieli, legenda Bagna)",
         "legenda_lowca_ognikow": "Łuk Łowcy Błędnych Ogników (legenda Bagna)",
         "legenda_arcydruid": "Kostur Pradawnej Ropuchy (Arcydruid, legenda Bagna)",
         "legenda_pancernik": "Kamienny Młot Pancernika Ruin (legenda Dżungli)",
         "legenda_jaguar": "Łuk Jaguara Cienia (legenda Dżungli)",
         "legenda_kaplan_zacmienia": "Berło Zaćmienia (Kapłan Zaćmienia, legenda Dżungli)"}
KLASY = {"legenda_krol_topieli": "wojownik", "legenda_lowca_ognikow": "zwiadowca", "legenda_arcydruid": "mag",
         "legenda_pancernik": "wojownik", "legenda_jaguar": "zwiadowca", "legenda_kaplan_zacmienia": "mag"}
_AK = {"wojownik": BB._W, "zwiadowca": BB._L, "mag": BB._M}
AKTORZY = {i: dict(_AK[k]) for i, k in KLASY.items()}
# własne pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny) — dobierane kontrolą (`pochylenie`)
# Łowca Ogników (łuk) miał własne (50°, 45°, −55°, 0°) do dawnego chwytu łuku obok łapy; od 3.12.2026 (pięść na majdanie,
# postawa łucznika v2) wszystkie łuki mają chwyt rodzajowy chwyty.py „luk”
POCHYLENIE = {"legenda_pancernik": (0.0, 20.0, 0.0, 0.0),                # idle +0,08, chód +0,21, atak +0,13 (rodzajowy: −0,23)
              "legenda_kaplan_zacmienia": (-10.0, 15.0, 0.0, 0.0),        # idle +0,17, chód +0,16, atak +0,14 (rodzajowy: −0,03)
              "legenda_krol_topieli": (0.0, 10.0, 0.0, -15.0)}   # chód +0,22, spoczynek +0,19, atak +0,12 (rodzajowy: atak −0,05)


def zarejestruj(bg=None):
    """Wpisy do katalogów bronie_gladkie (BRONIE, AKTORZY, NAZWY, POCHYLENIE) — w pamięci procesu; unique też."""
    bg = bg or BG
    U.zarejestruj(bg)
    for i, f in BRONIE.items():
        bg.BRONIE[i] = f
    for i in IKONY:
        bg.AKTORZY[i] = AKTORZY[i]
        bg.NAZWY[i] = NAZWY[i]
        if i in POCHYLENIE:
            bg.POCHYLENIE[i] = POCHYLENIE[i]
    return bg


# =========================================================================== łuki: cięciwa jako osobny obiekt
def cieciwa_osobno(opis, nazwa_luku):
    """Cięciwa łuku (zasada Karola 3.12): prosty, osobny obiekt `Cieciwa` w spoczynku (siatka GLB) i trzy puste punkty
    `Cieciwa_Gora`, `Cieciwa_Dol` (zaczepienie cięciwy na końcach łęczyska) oraz `Cieciwa_Srodek` (środek cięciwy):
    węzły empty w GLB, a ich położenia także w <id>_efekty.json (zaczepy + blok „cieciwa”). W grze cięciwę zastąpią dwa
    cienkie odcinki Gora–Srodek i Srodek–Dol, których środek łapa odciąga przy naciągu."""
    cz = next(c for c in opis["czesci"] if c["nazwa"] == "cieciwa")
    cz["siatka"] = "Cieciwa"
    g, sr, d = cz["punkty"]
    opis["siatki"]["Cieciwa"] = {"budzet": 200}
    opis["empties"] = {"Cieciwa_Gora": [_r(v) for v in g], "Cieciwa_Dol": [_r(v) for v in d],
                       "Cieciwa_Srodek": [_r(v) for v in sr]}
    opisy = {"Cieciwa_Gora": "górne zaczepienie cięciwy na końcu łęczyska (cięciwa w spoczynku)",
             "Cieciwa_Dol": "dolne zaczepienie cięciwy na końcu łęczyska (cięciwa w spoczynku)",
             "Cieciwa_Srodek": "środek cięciwy w spoczynku; przy naciągu odciąga go łapa"}
    for n, pos in opis["empties"].items():
        opis["efekty"]["zaczepy"][n] = zaczep(pos, (0, 0, 0), opisy[n])
    opis["efekty"]["cieciwa"] = {"siatka": "Cieciwa", "stan": "spoczynek: prosta", "promien": cz["a"] if not isinstance(cz["a"], list)
                                 else cz["a"][0],
                                 "punkty": {n: list(pos) for n, pos in opis["empties"].items()},
                                 "uwaga": "w grze cięciwę zastępują dwa cienkie odcinki Gora–Srodek i Srodek–Dol"}
    return opis


# =========================================================================== budowa, kontrola
def _zapisz(nazwa, dane):
    with open(os.path.join(WYNIK, nazwa), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)


def _wczytaj(nazwa):
    p = os.path.join(WYNIK, nazwa)
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def blender(opis, tmp):
    stary = BG.SKRYPT_BLENDERA
    BG.SKRYPT_BLENDERA = SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


def buduj(ids, tmp):
    """GLB (wiele siatek), <id>_efekty.json, ujęcia modelu i kot z bronią w spoczynku i w ataku (rendery do CACHE)."""
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    zarejestruj()
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    for i in ids:
        wytnij(i)
    opisy = [BRONIE[i]() for i in ids]
    blender({"wyj": WYNIK, "tmp": tmp, "bronie": [{k: v for k, v in d.items() if k != "efekty"} for d in opisy]}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for d in opisy:
        i = d["id"]
        _zapisz(i + "_efekty.json", d["efekty"])
        w = AKTORZY[i]
        p, kosc, R0, t0, _kor = BG.kot_z_bronia(i, klipy=w["klipy"])
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": wynik[i]["glb"],
                         "kosc": kosc, "R0": R0, "t0": t0, "klip": klip, "klatka": klatka, "kierunek": w["kamera"],
                         "tmp": tmp, "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760})
    blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    for i in ids:
        with open(os.path.join(CACHE, i + "_punkty.json"), "w", encoding="utf-8") as f:
            json.dump(wynik[i]["punkty"], f)
        for nz in ("przod.png", "bok.png", "trzy_czwarte.png", "kot_spoczynek.jpg", "kot_atak.jpg"):
            shutil.copyfile(os.path.join(tmp, "%s_%s" % (i, nz)), os.path.join(CACHE, "%s_%s" % (i, nz)))
    return wynik


def kontrola(id_, punkty):
    """Chwyt na kocie jego klasy (klatka po klatce spoczynku, chodu i ataku) z częściami krążącymi i wirem w całym
    obiegu — jak bronie_gladkie_unique.kontrola."""
    zarejestruj()
    stale, ruch = U.punkty_kontroli(id_, punkty)
    k1 = BG.kontrola(id_, stale)
    k2 = BG.kontrola(id_, ruch) if len(ruch) else None
    wynik = {}
    for kl, a in k1.items():
        b = k2[kl] if k2 else a                                  # broń bez części krążących: obieg = część stała
        wynik[kl] = dict(a, orbita_odstep=b["odstep"], orbita_bryla=b["bryla"], orbita_klatka=b["klatka"],
                         czysto=a["czysto"] and b["czysto"])
    return wynik


def szukaj_pochylenia(id_, n_pkt=900, pokaz=6, siatka=None):
    """Siatka pochyleń w łapie (do_przodu, na_zewnatrz, skret, wlasny) z punktami broni i obiegu ogników —
    wzór bronie_gladkie_unique.szukaj_pochylenia, ale AKTORZY i punkty tego modułu."""
    import itertools
    import numpy as np
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    zarejestruj()
    with open(os.path.join(CACHE, id_ + "_punkty.json"), encoding="utf-8") as f:
        punkty = json.load(f)
    stale, ruch = U.punkty_kontroli(id_, punkty, katy=12)
    P = np.asarray(stale + ruch, float)
    if len(P) > n_pkt:
        P = P[np.linspace(0, len(P) - 1, n_pkt).astype(int)]
    w = AKTORZY[id_]
    p, kosc, _R0, _t0, (zaczep_, pos, _ob) = BG.kot_z_bronia(id_, klipy=w["klipy"])
    lewa = zaczep_ == "LeftGripAttachment"
    druga = ("RightUpperArm", "RightLowerArm", "RightHand") if lewa else ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in BG.CIALO_KONTROLI + druga]
    klatki = []
    for kl in p.klipy:
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            klatki.append((kl.nazwa, KM._fk(p, KM._poza_klatki(p, kl, f))))
    baza = CH.POCHYLENIE_KOTA[w["chwyt"]][2] or (0.0, 0.0, 0.0)
    lapa = CH.RODZAJE[w["chwyt"]]["lapa"]
    siatka = siatka or ((0, 10, 20, 30, 40), (0, 10, 20, 30), (-30, -15, 0, 15), (-45, -15, 0, 15, 45))
    wyniki = []
    for poch in itertools.product(*siatka):
        ob = CH.obrot_korekty(*poch, lapa=lapa)
        Rs, ts = PW._rama_korekty(p, zaczep_, pos, ob)
        Q = P @ Rs.T + ts
        naj, ziemia = {}, 9.0
        for nazwa, W in klatki:
            Rw, tw = W[kosc]
            Sx = Q @ np.asarray(Rw).T + np.asarray(tw)
            ziemia = min(ziemia, float(Sx[:, 1].min()))
            m = naj.get(nazwa, 9.0)
            for b in br:
                Rk, tk = W[b["kosc"]]
                m = min(m, float(PW._odleglosc(b, (Sx - np.asarray(tk)) @ np.asarray(Rk)).min()))
            naj[nazwa] = m
        odch = sum(abs(a - b) for a, b in zip(poch, tuple(baza) + (0.0,) * (4 - len(baza))))
        mn = min(naj.values()) if ziemia >= 0.0 else -9.0
        wyniki.append((round(mn, 3), odch, tuple(poch), {k: round(v, 3) for k, v in naj.items()}, round(ziemia, 3)))
    wyniki.sort(key=lambda t: (-min(t[0], 0.12), t[1]))
    for wy in wyniki[:pokaz]:
        print(wy)
    return wyniki


# =========================================================================== plansza
def plansza(id_, kontr, tr):
    """<id>_plansza.jpg: ikona | model przód | model 3/4 | kot w spoczynku | kot w ataku; pod spodem trójkąty,
    kontrola chwytu i wzór efektów (jak plansza Arcykota)."""
    from PIL import Image, ImageDraw
    fn, fb, fs = BG._czcionki()
    ef = _wczytaj(id_ + "_efekty.json")
    K, KH, NAG = 440, 440, 44
    W, H = 5 * K, 70 + NAG + KH + 40 + 6 * 30 + 20
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    kl = KLASY[id_]
    dr.text((18, 16), "%s — broń gładka z ikony + wzór efektów (propozycja)" % NAZWY[id_], font=fb, fill="#ffffff")
    akt = "Kot-" + kl.capitalize()
    kom = [("ikona z arkusza (%s)" % IKONY[id_][0], os.path.join(WYNIK, id_ + "_ikona.png")),
           ("model — przód", os.path.join(CACHE, id_ + "_przod.png")),
           ("model — 3/4", os.path.join(CACHE, id_ + "_trzy_czwarte.png")),
           ("%s — spoczynek" % akt, os.path.join(CACHE, id_ + "_kot_spoczynek.jpg")),
           ("%s — atak (klatka %d)" % (akt, AKTORZY[id_]["atak"][1]), os.path.join(CACHE, id_ + "_kot_atak.jpg"))]
    y0 = 70
    for c, (podpis, sc) in enumerate(kom):
        x0 = c * K
        dr.rounded_rectangle((x0 + 6, y0 - 8, x0 + K - 6, y0 + NAG + KH + 20), radius=10, fill="#2c2540")
        dr.text((x0 + 16, y0 - 4), podpis, font=fn, fill="#cfc6e6")
        ob = Image.open(sc)
        BG._wklej(im, ob.convert("RGBA") if ob.mode in ("RGBA", "P", "LA") else ob.convert("RGB"),
                  x0 + 12, y0 + NAG - 14, K - 24, KH + 20)
    stale = sum(v for k, v in tr.items() if not k.startswith("Orbita_"))
    orb = sum(v for k, v in tr.items() if k.startswith("Orbita_"))
    zaczep_, pos, rot = BG.korekta(id_)
    swiec_ = ", ".join("%s #%s" % (k, v["neon"]) for k, v in ef["czesci"].items() if "neon" in v)
    kraz = [k for k in ef["czesci"] if k.startswith("Orbita_")]
    linie = [
        "trójkąty: część stała %d (bryła %d + świecące %d)%s — %s" % (
            stale, tr[id_], stale - tr[id_], (", krążące %d" % orb) if orb else "",
            ", ".join("%s %d" % (k, v) for k, v in tr.items())),
        "odstęp od ciała %s (studa, ujemny = wchodzi): " % akt + ", ".join(
            "%s %+.2f (obieg %+.2f)" % (k, v["odstep"], v["orbita_odstep"]) for k, v in kontr.items())
        + ", ziemia ≥ %+.2f" % min(v["ziemia"] for v in kontr.values()),
        "chwyt: %s, obrót %s%s" % (zaczep_, tuple(round(v, 1) for v in rot),
                                  " (własne pochylenie)" if id_ in POCHYLENIE else " (rodzajowy)"),
        "świecące (Neon): " + swiec_ + ((" · krążące: " + ", ".join(kraz)) if kraz else ""),
        "zaczepy: " + ", ".join(ef["zaczepy"]) + " · atrybuty: Rzadkosc=%s, KolorEfektu=#%s, KolorEfektu2=#%s" % (
            ef.get("rzadkosc", "legendary"), ef["kolor_efektu"], ef["kolor_efektu2"]),
        "efekty: %s · budżet: własna broń w spoczynku %d cz./s, w ruchu do %d; u innych połowa, bez PointLight; niska "
        "jakość — same Swiec_" % (ef["efekty"], ef["budzet_czasteczek"]["wlasna_spoczynek"],
                                   ef["budzet_czasteczek"]["wlasna_ruch_max"]),
    ]
    for j, t in enumerate(linie):
        dr.text((18, y0 + NAG + KH + 36 + j * 30), t, font=fn, fill="#cfc6e6")
    cel = os.path.join(WYNIK, id_ + "_plansza.jpg")
    im.save(cel, quality=90)
    return cel


def zbiorcza(ids=None):
    """legendy_plansza.jpg: wszystkie legendy w jednej planszy (ikona | model przód | model 3/4 | kot spoczynek | kot atak
    z podpisem i skrótem kontroli) — porównanie naraz zamiast osobnych odczytów."""
    from PIL import Image, ImageDraw
    ids = [i for i in (ids or list(IKONY)) if os.path.isfile(os.path.join(WYNIK, i + "_plansza.jpg"))]
    fn, fb, fs = BG._czcionki()
    K = 300
    W = 5 * K + 16
    kontr, tr = _wczytaj("legendy_kontrola.json"), _wczytaj("legendy_trojkaty.json")
    im = Image.new("RGB", (W, 60 + len(ids) * (K + 70)), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 12), "Legendy Bagna i Dżungli — modele z efektami: ikona | przód | 3/4 | kot w spoczynku | kot w ataku",
            font=fb, fill="#ffffff")
    for n, i in enumerate(ids):
        pl = Image.open(os.path.join(WYNIK, i + "_plansza.jpg")).convert("RGB")
        y0 = 60 + n * (K + 70)
        k = pl.width // 5
        t = tr.get(i, {})
        ko = kontr.get(i, {})
        mn = min([v["odstep"] for v in ko.values()] + [v["orbita_odstep"] for v in ko.values()]) if ko else 0
        dr.text((12, y0), "%s — %d trójkątów, najmniejszy odstęp od kota %+.2f studa" % (
            NAZWY[i], sum(t.values()), mn), font=fs, fill="#ffffff")
        for c in range(5):
            ob = pl.crop((c * k + 12, 70 + 30, c * k + k - 12, 70 + 30 + 470))
            ob.thumbnail((K - 8, K - 8))
            im.paste(ob, (8 + c * K + (K - 8 - ob.width) // 2, y0 + 34))
    cel = os.path.join(WYNIK, "legendy_plansza.jpg")
    im.save(cel, quality=88)
    return cel


def wdrozenie(ids):
    """legendy_wdrozenie.json: GLB, siatki, chwyt, rodzaj broni, trójkąty, kontrola — dane dla kroku wdrożenia."""
    zarejestruj()
    kontr, tr = _wczytaj("legendy_kontrola.json"), _wczytaj("legendy_trojkaty.json")
    stare = _wczytaj("legendy_wdrozenie.json")
    for i in ids:
        zaczep_, pos, rot = BG.korekta(i)
        ef = _wczytaj(i + "_efekty.json")
        rodz = {"wojownik": "miecz", "zwiadowca": "luk", "mag": "kostur"}[KLASY[i]]
        stare[i] = {
            "nazwa": NAZWY[i], "klasa": KLASY[i], "rzadkosc": "legendary", "rodzaj": rodz_broni(i) or rodz,
            "glb": "swiat/postacie/wynik/bronie_gladkie/%s.glb" % i,
            "efekty_json": "swiat/postacie/wynik/bronie_gladkie/%s_efekty.json" % i,
            "siatki": {k: v for k, v in tr.get(i, {}).items()},
            "trojkaty": {"czesc_stala": sum(v for k, v in tr.get(i, {}).items() if not k.startswith("Orbita_")),
                         "krazace": sum(v for k, v in tr.get(i, {}).items() if k.startswith("Orbita_")),
                         "razem": sum(tr.get(i, {}).values())},
            "chwyt": {"rodzaj": AKTORZY[i]["chwyt"], "aktor": AKTORZY[i]["aktor"], "zaczep": zaczep_,
                      "pos": [_r(v) for v in pos], "obrot": [_r(v, 2) for v in rot],
                      "pochylenie": list(POCHYLENIE.get(i, ())) or None},
            "cieciwa": ef.get("cieciwa"),
            "kontrola": kontr.get(i, {}), "efekty": ef.get("efekty"), "kolor_efektu": ef.get("kolor_efektu"),
            "plansza": "swiat/postacie/wynik/bronie_gladkie/%s_plansza.jpg" % i}
    _zapisz("legendy_wdrozenie.json", stare)
    return stare


RODZAJE_BRONI = {"legenda_krol_topieli": "szabla", "legenda_lowca_ognikow": "luk", "legenda_arcydruid": "kostur",
                 "legenda_pancernik": "mlot", "legenda_jaguar": "luk", "legenda_kaplan_zacmienia": "berlo"}


def rodz_broni(i):
    return RODZAJE_BRONI.get(i)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "wszystko"
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    t0 = time.time()
    if co == "ikony":
        for i in (ids if "--tylko" in argv else list(IKONY)):
            wytnij(i)
            print(i, podglad_siatki(i))
        return 0
    if co == "pochylenie":
        siatka = None
        if "--siatka" in argv:
            siatka = [tuple(float(v) for v in g.split(",")) for g in argv[argv.index("--siatka") + 1].split(";")]
        for i in ids:
            print(i)
            szukaj_pochylenia(i, siatka=siatka)
        return 0
    if co == "zbiorcza":
        print(os.path.relpath(zbiorcza(), REPO))
        return 0
    with tempfile.TemporaryDirectory(prefix="gladkie_legendy_") as tmp:
        wynik = buduj(ids, tmp)
        kontr, tr = _wczytaj("legendy_kontrola.json"), _wczytaj("legendy_trojkaty.json")
        for i in ids:
            kontr[i] = kontrola(i, wynik[i]["punkty"])
            tr[i] = wynik[i]["trojkaty"]
            print(i, tr[i], "razem", sum(tr[i].values()))
            for k, v in kontr[i].items():
                print("  %-6s odstęp %+.3f (%s, kl. %d), obieg %+.3f (%s), ziemia %+.3f%s" % (
                    k, v["odstep"], v["bryla"], v["klatka"], v["orbita_odstep"], v["orbita_bryla"], v["ziemia"],
                    "" if v["czysto"] else "  UWAGA"))
        _zapisz("legendy_kontrola.json", kontr)
        _zapisz("legendy_trojkaty.json", tr)
        for i in ids:
            print("plansza:", os.path.relpath(plansza(i, kontr[i], tr[i]), REPO))
        wdrozenie(ids)
    print("%.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
