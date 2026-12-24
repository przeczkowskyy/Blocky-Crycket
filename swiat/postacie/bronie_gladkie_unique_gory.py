# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — trzy nowe sety Unique i tarcza (Karol 21.12.2026, zadanie: Góry — D-319; opis zlecenia: ZLECENIE_GORY.md).
Status: propozycja, przed wdrożeniem.

  unique_kapitan    Kordelas Złotej Ryby / Goldfish Cutlass (Wojownik, Kapitan Kocia Bródka / Captain Whiskerbeard)
  ster_okretu       Ster Okrętu / Ship Helm Shield (tarcza tego samego setu)
  unique_kosmokot   Łuk Półksiężyca / Crescent Bow (Zwiadowca, Kosmokot / Cosmo Ranger)
  unique_szef       Chochla Mistrza / Master Ladle (Mag, Szef Kuchni Magii / Master Chef Mage)

Bryły bierze z serii Gór (GW = wojownik, GL = łuki, GK = kostury) i ich skryptu Blendera; wpisy do katalogów broni (L) i tarcz
(TT) dopisuje zarejestruj() w pamięci procesu. Wspólne pliki bez zmian.

    python -B swiat/postacie/bronie_gladkie_unique_gory.py wszystko [--tylko <id>]       # GLB, efekty z sekcją „gra”, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_unique_gory.py szkic [--tylko <id,…>]        # same ujęcia modeli na jednej planszy (CACHE)
    python -B swiat/postacie/bronie_gladkie_unique_gory.py lapa --tylko <id> [--siatka …]  # pochylenie w łapie: ciało, ziemia, głowa z zapasem
    python -B swiat/postacie/bronie_gladkie_unique_gory.py tarcza wszystko               # tarcza (kot z kordelasem w drugiej łapie)
    python -B swiat/postacie/bronie_gladkie_unique_gory.py tarcza chwyt                  # tarcze_chwyt.py: goły kot, 7 ras, świat
    python -B swiat/postacie/bronie_gladkie_unique_gory.py zestaw <id>                   # plansza setu: ikony i modele

Wyniki jak u pozostałych Unique (wynik/bronie_gladkie/): <id>.glb, <id>_efekty.json (z sekcją „gra” — czyta ją
bronie_gladkie_unique.bronie_do_gry), unique_kontrola.json, unique_trojkaty.json, tarcze_wdrozenie.json, _zestaw_<id>.jpg.

KOLORY (22.12.2026, pomiar w Studio): złoto i żółty w grze zielenieją, więc paleta jest o ton cieplejsza niż na ikonie
(FFBA3C, cień D67C26), pomarańcz i koral bardziej czerwone; brązy, szarości, granat, turkus i mięta jak na ikonie, Neon bez korekty.
"""
import itertools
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

import numpy as np  # noqa: E402

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_gory_kostury as GK  # noqa: E402
from swiat.postacie import bronie_gladkie_gory_luki as GL  # noqa: E402
from swiat.postacie import bronie_gladkie_gory_wojownik as GW  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402
from swiat.postacie import bronie_gladkie_tarcze as TT  # noqa: E402
from swiat.postacie import bronie_gladkie_unique as U  # noqa: E402

Siatka, norm, powloka, krzywa, czysc = GW.Siatka, GW.norm, GW.powloka, GL.krzywa, GL.czysc
P = TT.P

SETY = {
    "unique_kapitan": {"zestaw": "Kapitan Kocia Bródka", "zestaw_en": "Captain Whiskerbeard", "klasa": "wojownik",
                       "bron": "Kordelas Złotej Ryby", "bron_en": "Goldfish Cutlass", "rodzaj": "miecz", "chwyt": "miecz",
                       "stat": "Strength", "baza": 8, "tarcza": "ster_okretu", "tarcza_pl": "Ster Okrętu",
                       "tarcza_en": "Ship Helm Shield", "pochylenie": (-10.0, 23.0, 0.0, -25.0)},
    "unique_kosmokot": {"zestaw": "Kosmokot", "zestaw_en": "Cosmo Ranger", "klasa": "zwiadowca", "bron": "Łuk Półksiężyca",
                        "bron_en": "Crescent Bow", "rodzaj": "luk", "chwyt": "luk", "stat": "Luck", "baza": 8},      # bez „pochylenie”: chwyt wspólny łuków
    "unique_szef": {"zestaw": "Szef Kuchni Magii", "zestaw_en": "Master Chef Mage", "klasa": "mag", "bron": "Chochla Mistrza",
                    "bron_en": "Master Ladle", "rodzaj": "kostur", "chwyt": "drzewce", "stat": "Intelligence", "baza": 10,
                    "pochylenie": (6.0, 5.0, -55.0, -45.0)},
}
KLIPY = {"wojownik": ("idle_miecz", "chod", "atak"), "zwiadowca": GL.KLIPY, "mag": GK.KLIPY}
# zapas na przyszłe nakrycie głowy (studa poza bryłą głowy): bańka Kosmokota, rondo Kapitana, czapka Szefa
ZAPAS_GLOWY = {"unique_kapitan": 0.35, "unique_kosmokot": 0.28, "unique_szef": 0.25}
BRONIE = {}


def bron(id_):
    def d(f):
        BRONIE[id_] = f
        return f
    return d


ZLOTO = {"zl": "FFBA3C", "zl_j": "FFCC62", "zl_jj": "FFF0C0", "zl_c": "E0892C", "zl_cc": "B8622A", "zl_t": "5A2C1C"}


# =========================================================================== wspólne bryły tego modułu
def lustro(m):
    """Odbicie bryły w płaszczyźnie z = 0 (druga strona broni) — nowa Siatka."""
    n = Siatka()
    n.V = [[v[0], v[1], -v[2]] for v in m.V]
    n.F, n.T = [f[::-1] for f in m.F], list(m.T)
    return n


def kreska(m, pkt, pow_, w, h, ton, dno=0.010, zwez=0.45):
    """Rysunek na wypukłej powierzchni: grzbiecik wzdłuż łamanej [(x, y), …], pow_(x, y) → wysokość lica; skośne ścianki
    schodzą pod powierzchnię (nic nie leży płasko). Końce zwężone do `zwez`."""
    Q = np.asarray(pkt, float)
    T, N = GW._normalne(Q)
    k = len(Q)
    R = []
    for i in range(k):
        t = min(i, k - 1 - i) / max(1.0, (k - 1) / 2.0)
        ww = w * (zwez + (1 - zwez) * min(1.0, 2.2 * t))
        a, b, c = Q[i] + N[i] * ww, Q[i], Q[i] - N[i] * ww
        R.append([m.w((*a, pow_(*a) - dno)), m.w((*b, pow_(*b) + h * (0.5 + 0.5 * min(1.0, 3 * t)))), m.w((*c, pow_(*c) - dno))])
    for i in range(k - 1):
        for j in (0, 1):
            m.s((R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]), ton, (0, 0, 1))
    return m


class Cialo:
    """Wysokość lica rury GW.tuba (stacje środków, półosie ra w płaszczyźnie i rb w głąb, superelipsa n) w punkcie (x, y)."""

    def __init__(self, srodki, ra, rb, n=2.0):
        self.Q, self.ra, self.rb, self.n = np.asarray(srodki, float), np.asarray(ra, float), np.asarray(rb, float), n

    def __call__(self, x, y):
        p, naj = np.array([x, y]), 0.0
        for i in range(len(self.Q) - 1):
            d = self.Q[i + 1] - self.Q[i]
            t = float(np.clip((p - self.Q[i]) @ d / max(1e-12, d @ d), 0, 1))
            u = float(np.linalg.norm(p - self.Q[i] - d * t)) / (self.ra[i] + (self.ra[i + 1] - self.ra[i]) * t)
            if u < 1.0:
                naj = max(naj, (self.rb[i] + (self.rb[i + 1] - self.rb[i]) * t) * (1 - u ** self.n) ** (1.0 / self.n))
        return naj


def pas_skosny(m, a, b, ton, tylko, gdzie=None, chwyt=0.10):
    """Skośny błysk na płaskim licu: ściany w tonach `tylko` między prostymi a = (p, q) i b = (p, q) (punkty x, y) dostają ton —
    cięte dokładnie po liniach, bez warstw. gdzie(środek ściany) → bool zawęża okolicę."""
    def lin(o):
        (x0, y0), (x1, y1) = o
        n = norm([y1 - y0, x0 - x1])
        return lambda V: (V[..., 0] - x0) * n[0] + (V[..., 1] - y0) * n[1]
    fa, fb = lin(a), lin(b)
    sb = np.sign(fa(np.mean(np.asarray(b, float), 0)))
    sa = np.sign(fb(np.mean(np.asarray(a, float), 0)))
    for f in (fa, fb):
        GK.pokoloruj(m, [(None, lambda V, N, f=f: f(V))], tylko=tylko, chwyt=chwyt, gdzie=gdzie)
    V = np.asarray(m.V, float)
    for i, (f, t) in enumerate(zip(m.F, m.T)):
        if t in tylko:
            c = V[f].mean(0)
            if fa(c) * sb > 0 and fb(c) * sa > 0 and (gdzie is None or gdzie(c)):
                m.T[i] = ton
    return m


def krag(srodek, os_, zero, kolumny, pier, ton, zamknij=(False, False)):
    """GW.walec o osi `os_` w punkcie `srodek`: pierścienie [(q, r), …]."""
    o = GW.OsObrotu(srodek, os_, zero, [(-2.0, 0.1), (2.0, 0.1)])
    kol = [360.0 * (j + 0.5) / kolumny for j in range(kolumny)]
    return GW.walec(o, kol, pier, ton, zamknij)


def katy_osi(y, z=(0.0, 0.0, 1.0)):
    """Kąty Robloxa (°) układu, którego oś Y patrzy w kierunku y, a Z możliwie w kierunku z — zaczep osi wiru."""
    from swiat.postacie.biblioteka.postac import katy_z_macierzy
    y = norm(y)
    z = norm(np.asarray(z, float) - np.dot(z, y) * y)
    return tuple(round(v, 2) for v in katy_z_macierzy(np.stack([np.cross(y, z), y, z], 1).tolist()))


def efekty(id_, kolor, kolor2, slowa, zaczepy, czesci, promien, orbita=None):
    """<id>_efekty.json jak u dotychczasowych Unique; sekcję „gra” dopisuje gra()."""
    s = SETY[id_]
    ef = L.efekty_wzor(id_, s["bron"], s["zestaw"], s["klasa"], kolor, kolor2, slowa, zaczepy, czesci, promien, orbita)
    ef["rzadkosc"] = "unique"
    ef["nazwa_en"], ef["set_en"] = s["bron_en"], s["zestaw_en"]
    ef["budzet_czasteczek"] = {"wlasna_spoczynek": 10, "wlasna_ruch_max": 26, "inni": "połowa, bez PointLight",
                               "niska_jakosc": "same Swiec_"}
    return ef


def gra(id_):
    """Sekcja „gra” — ten sam kształt i te same liczby co u obecnego Unique tej klasy (bron 12 × 5 w katalogu = 60)."""
    s = SETY[id_]
    zaczep, pos, rot = BG.korekta(id_)
    return {"w_grze": True, "klasa": s["klasa"], "chwyt": s["chwyt"], "rodzaj": s["rodzaj"], "poziom": 30, "cena": 0,
            "baza": {"bron": 12, s["stat"]: s["baza"]}, "krok": {"bron": 2, s["stat"]: 1}, "pula": U.POLA_UNIQUE, "kraina": None,
            "glowna": id_, "kot": {"zaczep": zaczep, "pos": [round(v, 4) for v in pos], "rot": [round(v, 3) for v in rot]}}


def opis(id_, paleta, czesci, budzet, siatki, ef, ujecia, zaczep="RightGripAttachment"):
    return {"id": id_, "klucz": id_, "paleta": paleta, "budzet": budzet, "czesci": czesci, "zaczep": zaczep, "skala_px": 1.0,
            "ujecia": ujecia, "siatki": dict({id_: {"budzet": budzet}}, **siatki), "efekty": ef}


# =========================================================================== KAPITAN: Kordelas Złotej Ryby
class Szabla(GW.Ikona):
    """Piksele pola broni → (s, y): garda i rękojeść (droga d < d0) większe niż klinga (skala Kg i K), a pałąk ryby odsunięty od
    osi o `luz` studów, żeby zmieściła się w nim łapa."""

    def __init__(self, dol, gora, K, Kg, y0, d0, luz):
        super().__init__(dol, gora, K, y0)
        self.Kg, self.d0, self.luz = Kg, d0, luz

    def ds(self, d, s):
        y = (min(d, self.d0) - self.y0) * self.Kg + max(0.0, d - self.d0) * self.K
        w = 1.0 - BG_smooth((d - self.d0 + 40.0) / 80.0)
        o = self.luz * BG_smooth((s - 8.0) / 40.0) * BG_smooth((d + 5.0) / 30.0) * BG_smooth((205.0 - d) / 70.0)
        return s * (self.K + (self.Kg - self.K) * w) + o, y

    def __call__(self, x, y):
        v = np.array([x - self.o[0], self.o[1] - y])
        return self.ds(float(v @ self.d), float(v @ self.p))

    def lista(self, Q):
        return np.array([self(*q) for q in Q])


def BG_smooth(t):
    return U._smooth(t)


@bron("unique_kapitan")
def kordelas():
    """Kordelas Złotej Ryby: szeroka, wygięta klinga ze ściętym sztychem (ciemne lico z ukośnymi błyskami, rowek, jasny skos ostrza
    ze szczerbą), złoty kołnierz, garda = gruba złota ryba: zawinięty wąs jelca, głowa ze skrzelem i okiem, tułów w łuskach jako
    pałąk chroniący łapę, dwie płetwy i ogon obejmujący rękojeść w skórzanej owijce; złota głowica. Świecą oczy ryby
    (Swiec_Oko) i trzy błyski na ostrzu (Swiec_Blask), jak najjaśniejsze miejsca ikony."""
    ik = Szabla((352, 800), (402, 660), 0.0031, 0.0039, 98, 255, 0.045)
    K, Kg = ik.K, ik.Kg
    cz, oko, blask = [], [], []

    def dod(m, nazwa, lista=None, **kw):
        c = GW.obroc(czysc(m)).czesc(nazwa, **kw)
        (cz if lista is None else lista).append(c)

    def y(d):
        return ik.ds(d, 0)[1]
    # --- klinga: stacje (grzbiet, rowek, ostrze) od gardy do sztychu
    ST = [((384, 632), (438, 632), (456, 632)), ((404, 575), (457, 571), (480, 572)), ((416, 540), (466, 541), (493, 538)),
          ((427, 508), (478, 508), (507, 505)), ((437, 478), (489, 474), (519, 476)), ((445, 443), (501, 441), (532, 443)),
          ((451, 410), (513, 406), (545, 405)), ((456, 375), (524, 374), (558, 375)), ((459, 340), (534, 340), (569, 342)),
          ((461, 305), (541, 306), (578, 305)), ((461, 270), (546, 273), (583, 272)), ((459.5, 248), (548, 251), (585, 250)),
          ((458, 240), (548, 243), (573, 242)), ((456, 231), (548, 234), (585, 233)), ((453, 219), (547, 212), (584, 212)),
          ((465, 203), (544, 197), (583, 190)), ((479, 183), (539, 177), (579, 165)), ((493, 159), (532, 155), (573, 140)),
          ((504, 138), (525.5, 137), (566, 118)), ((512, 121), (519, 121), (558, 98)), ((518, 98), (522, 99), (546, 79)),
          ((523, 78), (525, 78), (536, 68))]
    HN = 0.056
    pier = []
    for k, (a, b, c) in enumerate(ST):
        A, B, C = [np.array(ik(*q)) for q in (a, b, c)]
        h = HN * (1.0 if k < 15 else float(np.interp(k, [15, 19, 21], [1.0, 0.72, 0.42])))
        ab, bc = B - A, C - B
        la, lc = max(1e-6, float(np.linalg.norm(ab))), max(1e-6, float(np.linalg.norm(bc)))
        f1 = min(0.30, 8 * K / la)
        rw = min(0.16 * la, 2.8 * K)
        prz = [(A, 0.016), (A + ab * f1, 0.94 * h), (B - ab / la * rw, h), (B, h - 0.6 * rw - 0.003), (B + bc / lc * min(rw, 0.2 * lc), h * 0.98),
               (C - bc / lc * min(6 * K, 0.35 * lc), 0.020), (C, 0.008)]
        pier.append([(q[0], q[1], z) for q, z in prz] + [(q[0], q[1], -z) for q, z in prz[::-1]])
    TK = ("kl_j", "kl", "rowek", "rowek", "ost", "ost_j", "ost_j")
    n = len(pier[0])
    m = powloka(pier, lambda i, j: (TK + TK[:6][::-1] + ("kl_j",))[j], konce=(True, True), ton_konca="ost_j",
                czubki=(None, (*ik(527, 60), 0.0)))

    def linia(*q):
        return tuple(ik(*p) for p in q)
    # ciemniejszy dół lica, trzy ukośne błyski szkła
    pas_skosny(m, linia((392, 640), (470, 640)), linia((440, 432), (512, 505)), "kl_c", ("kl",))
    pas_skosny(m, linia((462, 236), (534, 372)), linia((464, 312), (522, 418)), "kl_b", ("kl", "kl_c"))
    pas_skosny(m, linia((461, 338), (516, 436)), linia((456, 372), (503, 456)), "kl_b", ("kl", "kl_c"))
    pas_skosny(m, linia((440, 476), (478, 548)), linia((434, 496), (470, 565)), "kl_b", ("kl", "kl_c"))
    # błyski na skosie ostrza: świecą
    for a, b in ((((540, 318), (572, 343)), ((531, 350), (563, 375))), (((540, 199), (588, 177)), ((542, 216), (590, 194))),
                 (((470, 512), (508, 540)), ((463, 531), (500, 559)))):
        pas_skosny(m, linia(*a), linia(*b), "neon_b", ("ost", "ost_j"))
    # skos przy sztychu jaśniejszy niż przy gardzie
    pas_skosny(m, linia((532, 216), (600, 196)), linia((520, 40), (560, 40)), "ost_j", ("ost",))
    neo = GK.wytnij_ton(m, "neon_b")
    dod(m, "klinga", ostre=26)
    dod(neo, "blask", blask, ostre=26)
    # --- kołnierz klingi: złota płytka z ostrym językiem na licu
    ob = ik.lista([(397, 580), (416, 581), (437, 575), (455, 560), (463, 582), (476, 610), (478, 640), (400, 640), (392, 604)])
    dod(GK.blacha(ob, -HN - 0.030, HN + 0.030, 0.016, "zl_c", lambda nn, bok: "zl" if nn[1] > 0.3 else ("zl_cc" if bok else "zl_c")), "kolnierz", ostre=40)
    # --- ryba: rura od zwiniętego wąsa przez głowę do ogona przy głowicy (x, y, półszerokość w pikselach)
    RYBA = [(372, 557, 8), (374, 548, 10), (365, 541, 11), (353, 545, 11), (346, 557, 11), (347, 572, 13), (354, 586, 17), (368, 601, 24), (385, 613, 29),
            (403, 624, 33), (425, 638, 38), (445, 651, 43), (462, 668, 45), (473, 690, 42), (476, 713, 39), (472, 738, 35), (461, 762, 30), (443, 781, 24),
            (420, 793, 18), (395, 798, 14), (372, 796, 12), (352, 789, 12), (338, 781, 9)]
    Q, u = krzywa([np.r_[ik(a, b), w * Kg] for a, b, w in RYBA], [1, 2, 2, 2, 2, 2, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1])
    ra = Q[:, 2]
    rb = 0.70 * ra + 0.018
    kat = [0, 26, 52, 76, 104, 128, 154, 180, 206, 232, 256, 284, 308, 334]            # 0° = strona łapy, 180° = na zewnątrz

    def ton_r(i, j):
        j = min(j, 13 - j)
        t = (u[i] + u[i + 1]) / 2.0
        if t < 7:                                                # wąs: światło z góry, spód w cieniu
            return ("zl_c", "zl_c", "zl", "zl", "zl_j", "zl_j", "zl_jj" if 2 < t < 6 else "zl_j")[j]
        if t < 15:
            return ("zl_cc", "zl_c", "zl", "zl", "zl_j" if t < 13.5 else "zl", "zl_j", "zl_jj" if 8.6 < t < 11.2 else ("zl_j" if t < 12.5 else "zl"))[j]
        return ("zl_cc", "zl_c", "zl_c" if t > 17 else "zl", "zl", "zl", "zl_c", "zl_c")[j]
    dod(GW.tuba(Q[:, :2], ra, rb, kat, ton_r, n=2.15), "ryba")
    lic = Cialo(Q[:, :2], ra, rb, 2.15)
    k0 = np.array(ik(367, 553))
    dod(GL.dolacz(Siatka(), GK.kulka(Siatka(), (0, 0, 0), 14 * Kg, ("zl_jj", "zl", "zl_c"), n=9, spl=1.15), (k0[0], k0[1], 0.0)), "galka wasa")
    # --- rysunek na rybie: skrzele, ornament jelca, łuski (z obu stron)
    RYS = [([(424, 660), (423, 640), (427, 627), (437, 618), (451, 616), (467, 623), (483, 641), (495, 664)], 0.0125, 3),
           ([(352, 574), (356, 590), (369, 607), (389, 625), (408, 641), (424, 657)], 0.0095, 2),
           ([(352, 574), (373, 597), (385, 600), (393, 610), (402, 605), (414, 609), (422, 620), (424, 636)], 0.0085, 2),
           ([(374, 598), (371, 605), (378, 611)], 0.0075, 2), ([(394, 611), (394, 618), (401, 622)], 0.0075, 2),
           ([(404, 619), (411, 623), (414, 632)], 0.0075, 2),
           ([(453, 737), (460, 719), (467, 715), (472, 725), (482, 717), (490, 706), (489, 696)], 0.0105, 1),
           ([(464, 753), (472, 741), (476, 747), (484, 738), (491, 722)], 0.0105, 1),
           ([(446, 770), (459, 756), (460, 767), (471, 766), (481, 756)], 0.0105, 1),
           ([(427, 784), (441, 787), (459, 782), (472, 771)], 0.0095, 2), ([(453, 700), (451, 715)], 0.0085, 2)]
    m = Siatka()
    for pk, w, g in RYS:
        q, _u = krzywa(ik.lista(pk), g)
        kreska(m, q, lic, w * 1.28, 0.0085, "zl_t")
    # oko: ciemna obręcz, świecąca tęczówka, źrenica
    e = np.array(ik(461, 661))
    ze = lic(*e)
    x = krag((e[0], e[1], 0.0), (0, 0, 1), (0, 1, 0), 14, [(ze - 0.030, 0.082), (ze + 0.010, 0.080), (ze + 0.022, 0.070), (ze + 0.012, 0.059)],
             lambda i, j: ("zl_t", "zl_jj" if 1 <= j <= 6 else "zl_j", "zl_t")[i])
    ob_ = Siatka()
    ob_.V, ob_.F, ob_.T = m.V + x.V, m.F + [[i + len(m.V) for i in f] for f in x.F], m.T + x.T
    zr = GL.dolacz(Siatka(), GK.kulka(Siatka(), (0, 0, 0), 0.024, ("zl_jj", "zr", "zr"), n=8, spl=0.75), (e[0] + 0.008, e[1] + 0.006, ze + 0.030))
    ob_.F += [[i + len(ob_.V) for i in f] for f in zr.F]
    ob_.V, ob_.T = ob_.V + zr.V, ob_.T + zr.T
    tecz = krag((e[0], e[1], 0.0), (0, 0, 1), (0, 1, 0), 14, [(ze + 0.010, 0.061), (ze + 0.030, 0.046), (ze + 0.038, 0.022)], lambda i, j: "neon", (False, True))
    for nr, (a, b) in enumerate(((ob_, tecz), (lustro(ob_), lustro(tecz)))):
        dod(a, "rysunek %d" % nr, ostre=60)
        dod(b, "oko %d" % nr, oko)
    # --- płetwy: grzbietowa i brzuszna przy ogonie
    def ton_p(nn, bok):
        return "zl_c" if bok else ("zl_j" if nn[0] < 0.2 else "zl_cc")
    dod(GK.blacha(ik.lista([(492, 684), (518, 696), (531, 724), (535, 760), (517, 755), (498, 766), (480, 772)]), -0.036, 0.036, 0.014, "zl", ton_p), "pletwa", ostre=35)
    dod(GK.blacha(ik.lista([(412, 796), (426, 820), (446, 845), (451, 818), (463, 794), (440, 780)]), -0.034, 0.034, 0.014, "zl_c", ton_p), "pletwa ogonowa", ostre=35)
    # --- rękojeść w skórze, pierścień z ogona i głowica
    dod(GW.owijka(0.084, y(14), y(172), 6, ("sk_j", "sk", "sk_c", "sk_cc"), nachyl=0.036, sciecie=0.008, kol=12), "rekojesc")
    me = GW.metal("zl", "zl_j", "zl_c", "zl_jj", 14, 30)
    dod(krag((0, 0, 0), (0, 1, 0), (0, 0, 1), 14, [(y(2), 0.070), (y(4), 0.100), (y(11), 0.112), (y(18), 0.102), (y(21), 0.078)],
             lambda i, j: "zl_cc" if i == 0 else ("zl_c" if i == 3 else me(j))), "pierscien")
    dod(krag((ik.ds(0, -3)[0], 0, 0), (0, 1, 0), (0, 0, 1), 14,
             [(y(-36), 0.040), (y(-31), 0.072), (y(-20), 0.094), (y(-9), 0.099), (y(0), 0.086), (y(4), 0.060)],
             lambda i, j: "zl_cc" if i == 0 else ("zl_c" if i in (1, 4) else me(j)), (True, False)), "glowica")

    cz += L.swiec(oko, "Swiec_Oko") + L.swiec(blask, "Swiec_Blask")
    paleta = dict(ZLOTO, **{"kl": "7E8A98", "kl_c": "676E7C", "kl_b": "A9BBC5", "kl_j": "BCD5E0", "ost": "B4C9D3", "ost_j": "E4F0F2", "rowek": "2C3340",
                            "neon_b": "E9FCFF", "neon": "FFE27A", "zr": "3A1A14", "sk": "6C4D45", "sk_j": "927060", "sk_c": "503835", "sk_cc": "271719"})

    def z3(q, z=0.0):                                            # punkt ikony → układ broni po obrocie o 180°
        a = ik(*q)
        return -a[0], a[1], -z
    ef = efekty("unique_kapitan", "FFC94A", "8FF0E0", "aura,puls,smuga,pyl,krytyk,pryzmat,swiatlo", {
        "Efekt_Iskry": L.zaczep(z3((515, 330)), (0, 0, 0), "środek klingi: złote iskry jak monety"),
        "Efekt_Orbita": L.zaczep(z3((461, 661)), (0, 0, 0), "oko ryby: fontanna złota przy krytyku"),
        "Efekt_Smuga0": L.zaczep(z3((440, 560)), (0, 0, 0), "dół smugi: nasada klingi"),
        "Efekt_Smuga1": L.zaczep(z3((527, 66)), (0, 0, 0), "góra smugi: sztych")},
        {"Swiec_Oko": {"neon": "FFE27A", "puls": 0.6}, "Swiec_Blask": {"neon": "E9FCFF", "puls": 0.8, "migotanie": True}}, 0.5)
    g = (0.337, 0.941, 0.0)
    uj = [{"nazwa": "przod", "obrot": GW.widok_osi(g, (0.93, -0.35, 0.10)), "kamera": (0.0, 0.0, 1.0)},
          {"nazwa": "bok", "obrot": GW.widok_osi((-0.337, 0.941, 0.0), (-0.93, -0.35, 0.10)), "kamera": (0.0, 0.0, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": GW.widok_osi((0.22, 0.94, 0.2), (0.60, -0.2, 0.77)), "kamera": (0.0, 0.0, 1.0)}]
    return opis("unique_kapitan", paleta, cz, 4300, {"Swiec_Oko": {"budzet": 300, "neon": "FFE27A"}, "Swiec_Blask": {"budzet": 300, "neon": "E9FCFF"}}, ef, uj)


# =========================================================================== KAPITAN: tarcza Ster Okrętu
KS = 0.00172                                                      # stud na piksel ikony tarczy


@TT.tarcza("ster_okretu")
def ster_okretu():
    """Ster Okrętu: gruba, zaokrąglona dębowa obręcz ze słojami i sześcioma złotymi gwoździami, na zewnątrz sześć toczonych złotych
    uchwytów z kołnierzami, w środku turkusowe pola z drewnianymi szprychami w złotych klamrach, złoty pierścień z wypukłym
    iluminatorem i grubą złotą kotwicą. Świecą odbicia w szkle iluminatora (Swiec_Szklo). Z tyłu deski i pasy."""
    cz, szklo = [], []

    def px(x, yy):
        return (x - 450) * KS, (450 - yy) * KS
    # --- obręcz: przekrój zaokrąglony, słoje jako skośne listki w barwie ściany
    R, n = 264 * KS, 48
    prz = [(-0.138, 0.0), (-0.016, 0.0), (0.0, 0.022), (0.003, 0.072), (-0.013, 0.112), (-0.042, 0.133), (-0.070, 0.138), (-0.100, 0.131), (-0.127, 0.106), (-0.140, 0.060)]
    BAZA = {0: "dr_cc", 1: "dr_cc", 2: "dr_c", 3: "dr", 4: "dr_j", 5: "dr", 6: "dr", 7: "dr_j", 8: "dr_c", 9: "dr_cc"}

    def ton_o(i, q):
        w = math.sin(2 * math.pi * (q + 0.5) / n)                # 1 = góra koła
        baza = BAZA[i]
        if i in (3, 4) and w < -0.35:
            baza = "dr" if i == 4 else "dr_c"
        return baza
    cz.append(GW.rant(R, R, prz, ton_o, n).czesc("obrecz"))
    # słoje: cienkie, zwężone grzbieciki biegnące wzdłuż obręczy, parami jak na ikonie
    ro, zo = [-q[0] for q in prz[2:]], [q[1] for q in prz[2:]]

    def z_obr(x, yy):
        r = R - math.hypot(x, yy)
        return float(np.interp(r, sorted(ro), [zo[i] for i in np.argsort(ro)]))
    m = Siatka()
    for a, b, r0, r1, w in ((74, 41, 240, 251, 2.6), (62, 47, 214, 208, 2.2), (17, -14, 247, 238, 2.6), (6, -19, 212, 221, 2.2), (-37, -66, 236, 247, 2.6), (-46, -58, 208, 211, 2.0),
                            (-103, -132, 244, 235, 2.6), (-108, -140, 217, 210, 2.2), (166, 194, 238, 249, 2.6), (170, 185, 211, 214, 2.0), (137, 106, 247, 237, 2.6), (131, 114, 214, 220, 2.2)):
        k = np.radians(np.linspace(a, b, 6))
        rr = np.linspace(r0, r1, 6) * KS
        kreska(m, np.stack([rr * np.cos(k), rr * np.sin(k)], 1), z_obr, w * KS, 0.0045, "dr_cc", dno=0.012, zwez=0.25)
    cz.append(GW.na_tarcze(m).czesc("sloje", ostre=60))
    KATY = [90 - 60 * k for k in range(6)]

    def kier(k):
        return np.array([math.cos(math.radians(k)), math.sin(math.radians(k))])
    # --- gwoździe, uchwyty (toczone wzdłuż promienia), szprychy z klamrami
    m = Siatka()
    for k in KATY:
        c = kier(k) * 229 * KS
        x = krag((0, 0, 0), (0, 0, 1), (0, 1, 0), 10, [(-0.012, 0.030), (0.012, 0.029), (0.024, 0.018)], lambda i, j: ("zl_c", "zl_jj" if j in (0, 1) else "zl", "zl_j")[min(2, i)] if i < 2 else "zl_j",
                 (False, True))
        GL.dolacz(m, x, P(c[0], c[1], 0.136))
    cz.append(m.czesc("gwozdzie"))
    U_ = [(259, 24), (263, 31), (277, 32), (283, 25), (288, 17.5), (302, 18), (322, 22), (346, 28), (366, 30), (382, 25.5), (392, 14)]
    for nr, k in enumerate(KATY):
        d = kier(k)
        zero = norm(np.array([-0.45, 0.60, 0.80]) - np.array([d[0], d[1], 0.0]) * float(np.dot([-0.45, 0.60], d)))   # kąt 0 = ku światłu

        def ton_u(i, j):
            a = (40.0 * (j + 0.5)) % 360
            a = min(a, 360 - a)
            if i in (0, 3, 4):
                return "zl_cc" if i == 4 or a > 100 else "zl_c"
            if i == 9:
                return "zl_j" if a < 60 else "zl"
            if a < 20:
                return "zl_jj" if i in (1, 6, 7) else "zl_j"
            return "zl_j" if a < 60 else ("zl" if a < 100 else "zl_c")
        cz.append(krag(P(0, 0, 0.066), (d[0], d[1], 0.0), zero, 9, [(q * KS, r * KS * 1.06) for q, r in U_], ton_u, (False, True)).czesc("uchwyt %d" % nr))
        m = Siatka()
        GW.garb(m, [d * 126 * KS, d * 190 * KS], 21 * KS, 0.040, 0.052, lambda i, j: ("dr_c", "dr", "dr_j", "dr", "dr_c")[j], K=5, n=2.8)
        GW.garb(m, [d * 164 * KS, d * 167 * KS, d * 181 * KS, d * 184 * KS], [26 * KS, 29 * KS, 29 * KS, 26 * KS], [0.050, 0.060, 0.060, 0.050], 0.050,
                lambda i, j: "zl_c" if i != 1 else ("zl_c", "zl", "zl_j", "zl_jj", "zl")[j], K=5, n=2.8)
        cz.append(m.czesc("szprycha %d" % nr, ostre=48))
    # --- turkusowe pola: ciemny brzeg pod obręczą, jaśniejszy pas, cień przy pierścieniu
    cz.append(krag(P(0, 0, 0), (0, 0, 1), (0, 1, 0), 36, [(0.030, 196 * KS), (0.046, 172 * KS), (0.056, 150 * KS), (0.052, 124 * KS)],
                   lambda i, j: ("tu_cc", "tu", "tu_c")[i]).czesc("pola"))
    cz.append(GW.deski_tylu(R - 0.02, R - 0.02).czesc("deski z tylu"))
    # --- złoty pierścień i szkło iluminatora
    Rp = 143 * KS

    def ton_pr(i, k):
        s_ = math.sin(math.radians(k + 35))
        return ("zl_c" if s_ < 0.2 else "zl", "zl_jj" if 95 < k < 150 else ("zl" if s_ < -0.2 else "zl_j"), "zl" if s_ > -0.4 else "zl_c", "zl_cc")[i]
    cz.append(GW.rant_elipsy(Rp, Rp, [(0.004, 0.045), (0.004, 0.094), (-0.017, 0.120), (-0.037, 0.114), (-0.050, 0.080)], ton_pr, 36).czesc("pierscien"))
    ZS = [(0.085, 121 * KS), (0.098, 90 * KS), (0.108, 50 * KS)]
    cz.append(krag(P(0, 0, 0), (0, 0, 1), (0, 1, 0), 30, ZS, lambda i, j: ("sz_c" if 12 <= j < 24 else "sz", "sz", "sz_j")[i], (False, True)).czesc("szklo"))

    def zs(x, yy):
        r = math.hypot(x, yy)
        return float(np.interp(r, [0.0, 50 * KS, 90 * KS, 121 * KS], [0.108, 0.108, 0.098, 0.085]))
    for a0, a1, r, hw in ((122, 176, 101, 5.5), (28, 58, 104, 5.0), (62, 70, 104, 4.5)):
        kt = np.linspace(a0, a1, 9 if a1 - a0 > 40 else (6 if a1 - a0 > 15 else 4))
        q = [kier(k) * r * KS for k in kt]
        w = [hw * KS * (0.25 + 0.75 * math.sin(math.pi * i / (len(q) - 1.0)) ** 0.6) for i in range(len(q))]
        szklo.append(GW.garb(Siatka(), q, w, 0.012, [zs(*p) - 0.003 for p in q], lambda i, j: "neon", K=3).czesc("odbicie"))
    # --- kotwica: trzon z ramionami i pazurami (jeden obrys), poprzeczka, ucho
    P_ = [(449, 566), (471, 555), (497, 538), (516, 519), (529, 500), (549, 506), (538, 443), (499, 485), (511, 491), (499, 507), (481, 519), (463, 524),
          (460, 470), (457, 386)]
    ob = [px(*q) for q in P_] + [px(898 - a, b) for a, b in P_[:0:-1]]

    def ton_k(nn, bok):
        w = float(nn @ np.array([-0.6, 0.8]))
        return "zl_c" if bok else ("zl_jj" if w > 0.55 else ("zl_j" if w > 0.0 else "zl_c"))
    m = GK.blacha(ob, 0.088, 0.166, 0.0125, "zl", ton_k, tyl=False)
    cz.append(GW.na_tarcze(m).czesc("kotwica", ostre=35))
    m = GW.garb(Siatka(), [px(395, 402), px(400, 402), px(409, 402), px(418, 402), px(480, 402), px(489, 402), px(498, 402), px(503, 402)],
                [q * KS for q in (6, 12, 13, 8.5, 8.5, 13, 12, 6)], [0.070, 0.092, 0.095, 0.083, 0.083, 0.095, 0.092, 0.070], 0.092,
                lambda i, j: ("zl_c", "zl", "zl_j", "zl_jj", "zl_j", "zl")[j], K=6, n=2.3)
    cz.append(m.czesc("poprzeczka"))
    kt = [2 * math.pi * q / 14 for q in range(14)]
    c = np.array(px(449, 352))
    x = GW.tuba([c + np.array([math.cos(a), math.sin(a)]) * 19 * KS for a in kt], 8 * KS, 0.030, [30 + 60.0 * j for j in range(6)],
                lambda i, j: ("zl_c", "zl_j", "zl_c", "zl_c", "zl_cc", "zl_c")[j] if j != 1 or not 3 <= i <= 8 else "zl_jj", z=0.135, petla=True)
    cz.append(GW.na_tarcze(x).czesc("ucho"))
    cz += L.swiec(szklo, "Swiec_Szklo")
    cz += GW.pasy_tarczy()
    paleta = dict(ZLOTO, **GW.PASY)
    paleta.update({"dr": "906946", "dr_j": "B1885A", "dr_c": "6C4835", "dr_cc": "4B302A", "tu": "3C958A", "tu_c": "26706A", "tu_cc": "1B4B4C",
                   "sz": "2F827B", "sz_j": "3A938A", "sz_c": "236862", "neon": "A6F7E6"})
    idt = TT.idt("ster_okretu")
    s = SETY["unique_kapitan"]
    ef = L.efekty_wzor(
        idt, s["tarcza_pl"], s["zestaw"], "wojownik", "FFC94A", "8FF0E0", "aura,puls,krytyk,pryzmat,swiatlo",
        {"Efekt_Orbita": L.zaczep(P(0, 0, 0.18), (90, 0, 0), "kotwica w iluminatorze; rozbłysk przy bloku"),
         "Efekt_Iskry": L.zaczep(P(0, 0, 0.18), (0, 0, 0), "złote drobinki wokół kotwicy (aura)"),
         "Efekt_Smuga0": L.zaczep(P(0, -R, 0.07), (0, 0, 0), "dół tarczy (zapas)"),
         "Efekt_Smuga1": L.zaczep(P(0, R, 0.07), (0, 0, 0), "góra tarczy (zapas)")},
        {"Swiec_Szklo": {"neon": "A6F7E6", "puls": 0.7}}, 0.6)
    ef["rzadkosc"], ef["rodzaj"] = "unique", "tarcza"
    ef["nazwa_en"], ef["set_en"] = s["tarcza_en"], s["zestaw_en"]
    ef["budzet_czasteczek"] = {"wlasna_spoczynek": 10, "wlasna_ruch_max": 20, "inni": "połowa, bez PointLight",
                               "niska_jakosc": "same Swiec_ (bez cząsteczek, światła i obwódki)"}
    return TT.opis_tarczy("ster_okretu", paleta, cz, 4500, {idt: {"budzet": 4400}, "Swiec_Szklo": {"budzet": 200, "neon": "A6F7E6"}}, efekty=ef)


# =========================================================================== KOSMOKOT: Łuk Półksiężyca
MIETA, GWIAZDY = "8CFFD2", "B9FFE6"


@bron("unique_kosmokot")
def luk_polksiezyca():
    """Łuk Półksiężyca: dwa ramiona-sierpy — granatowa płyta w środku i pulchny miętowy księżyc po stronie lica (wyższy od granatu,
    z jasnymi brzegami), na każdym ramieniu gruba gwiazdka przechodząca na wylot, majdan w miętowej owijce między dwoma
    koralowymi pierścieniami. Świecą gwiazdki (Swiec_Gwiazdy), biały błysk księżyca (Swiec_Blask) i cięciwa. Przed
    majdanem, wokół toru strzały, krążą dwie małe planety (Orbita_1 — koralowa z pierścieniem, Orbita_2 — księżyc)."""
    ik = GL.LukPx((152, 770), (703, 110), (577, 565), 0.0022, ks=0.92, wyd=0.030, maj=100.0)
    K = ik.K
    cz, gw, bl = [], [], []

    def dod(m, nazwa, lista=None, **kw):
        (cz if lista is None else lista).append(GL.na_luk(czysc(m)).czesc(nazwa, **kw))
    # --- ramię: stacje (krawędź od cięciwy, granica granat/mięta, krawędź lica) od czubka do pierścienia; dolne = odbicie
    ST = [((691, 73), (695, 66), (701, 60)), ((692, 84), (703, 78), (717, 65)), ((699, 99), (712, 97), (735, 80)),
          ((707, 118), (722, 114), (750, 96)), ((713, 137), (735, 132), (764, 116)), ((719, 165), (748, 157), (780, 146)),
          ((722, 195), (760, 187), (793, 176)), ((721.5, 232), (768, 222), (803, 215)), ((716.5, 271), (771, 262), (808, 262)),
          ((707, 309), (768, 304), (806, 305)), ((694.6, 348), (760, 345), (799, 348)), ((678, 386), (745, 386), (785, 393)),
          ((660, 418), (721, 431), (761, 440)), ((640, 446), (697, 452), (728, 477)), ((622, 466), (670, 473), (695, 499)),
          ((604, 487), (643, 497), (666, 522))]
    HP = [7, 11, 15, 18, 21, 24, 27, 29, 31, 32, 32, 31, 29, 27, 25, 23]
    W, u = krzywa([np.r_[ik(*a), ik(*b), ik(*c), h * K] for (a, b, c), h in zip(ST, HP)], [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1])
    pier = []
    for w, t in zip(W, u):
        A, B, C, h = w[:2], w[2:4], w[4:6], w[6]
        hl = h * float(np.interp(t, [0, 3, 9, 15], [1.0, 1.28, 1.34, 1.12]))
        st = float(np.interp(t, [0, 2, 4], [0.02, 0.05, 0.10]))   # skośny próg księżyca (ułamek szerokości mięty)
        prz = [(A, 0.30 * h), (A + (B - A) * 0.13, 0.86 * h), (A + (B - A) * 0.32, h), (B, h * 0.97), (B + (C - B) * st, hl * 0.86),
               (B + (C - B) * 0.30, hl), (B + (C - B) * 0.68, hl * 0.95), (B + (C - B) * 0.90, hl * 0.66), (C, 0.26 * hl)]
        pier.append([(p[0], p[1], z) for p, z in prz] + [(p[0], p[1], -z) for p, z in prz[::-1]])
    TL = ("gr_j", "gr_j", "gr", "gr_cc", "mi_jj", "mi", "mi", "mi_j")

    def ton_l(i, j):
        t = (u[i] + u[i + 1]) / 2.0
        if j == 17:
            return "gr_c"
        if j == 8:
            return "mi_c" if t > 12.6 else "mi_j"
        j = j if j < 8 else 16 - j
        if t < 2.0 and j < 4:
            return "mi_j" if j < 2 else "mi"
        if t > 12.6 and j >= 5:                                  # przy pierścieniu księżyc wchodzi w cień
            return "mi_c"
        if t > 12.6 and j < 2:
            return "gr"
        return TL[j]
    m = powloka(pier, ton_l, czubki=((*ik(697, 63), 0.0), None))

    def linia(a, b):
        return ik(*a), ik(*b)
    MIETOWE = ("mi", "mi_j", "mi_jj")
    pas_skosny(m, linia((768, 294), (812, 262)), linia((764, 336), (812, 304)), "neon", MIETOWE, gdzie=lambda c: c[1] > 0.3)
    pas_skosny(m, linia((735, 420), (775, 372)), linia((742, 432), (786, 384)), "mi_j", ("mi",), gdzie=lambda c: c[1] > 0.2)
    neo = GK.wytnij_ton(m, "neon")
    for zn, nazwa in ((1, "gorne"), (-1, "dolne")):
        for q, lista, nz in ((m, None, "ramie "), (neo, bl, "blask ")):
            x = Siatka()
            x.V = [[v[0], zn * v[1], v[2]] for v in q.V]
            x.F, x.T = [f if zn > 0 else f[::-1] for f in q.F], list(q.T)
            dod(x, nz + nazwa, lista, ostre=34)
    # --- gwiazdki na wylot: granatowy skos, lica świecą
    c = np.array(ik(716, 407))
    fi0 = math.atan2(*(np.array(ik(707, 378)) - c)[::-1])
    for zn in (1, -1):
        kon = [c * [1, zn] + (0.096 if k % 2 == 0 else 0.049) * np.array([math.cos(fi0 + math.pi * k / 5), zn * math.sin(fi0 + math.pi * k / 5)]) for k in range(10)]
        x = GK.blacha(kon, -0.117, 0.117, 0.0135, "neon", lambda nn, bok: "gr_cc")
        neo = GK.wytnij_ton(x, "neon")
        dod(x, "gwiazdka %+d" % zn, ostre=25)
        dod(neo, "lico gwiazdki %+d" % zn, gw, ostre=25)
    # --- majdan: miętowa owijka między koralowymi pierścieniami
    yr = ik(645, 487)[1]
    dod(GW.owijka(0.084, -yr + 0.01, yr - 0.01, 6, ("mi_jj", "mi", "mi_c", "gr_cc"), nachyl=0.034, naprzem=True, sciecie=0.004, kol=12, rowek=0.0085), "majdan")
    PR = [(-0.050, 0.070), (-0.047, 0.106), (-0.026, 0.134), (0.004, 0.142), (0.032, 0.130), (0.049, 0.102), (0.050, 0.070)]
    n = 18

    def ton_p(i, j):
        k = (360.0 * (j + 0.5) / n) % 360                        # 0° = ku patrzącemu na ikonę, 90° = ku licu
        k = min(k, abs(k - 180) if k <= 180 else 999, abs(k - 180))
        if i in (0, 5):
            return "ko_c"
        return "ko_jj" if i == 3 and 18 < k < 62 else ("ko_j" if i in (3, 4) else ("ko" if i == 2 else "ko_c"))
    for zn in (1, -1):
        dod(krag((0.004, zn * yr, 0.0), (0, 1, 0), (0, 0, 1), n, PR, ton_p), "pierscien %+d" % zn)
    cz += L.swiec(gw, "Swiec_Gwiazdy") + L.swiec(bl, "Swiec_Blask")
    # --- planety: krążą w płaszczyźnie prostopadłej do strzału, tuż przed majdanem
    zo, rho = 0.31, 0.21
    os_o = (90.0, 0.0, 0.0)
    Ro = U._rot(os_o)

    def planeta(kat):
        a = math.radians(kat)
        return np.array([0.0, 0.0, zo]) + Ro @ np.array([rho * math.cos(a), 0.0, rho * math.sin(a)])
    p1, p2 = planeta(35), planeta(215)
    cz += [U._sfera("planeta", p1, 0.056, "ko", segm=14, n=9, rot=(20, 0, 25), siatka="Orbita_1",
                    tony=[{"ton": "ko_jj", "seg": [5, 5.5]}, {"ton": "ko_j", "seg": [3, 3.5]}, {"ton": "ko_c", "seg": [0, 1.5]}]),
           {"typ": "obrot", "nazwa": "pierscien planety", "siatka": "Orbita_1", "profil": [[0.072, 0.0], [0.104, -0.005], [0.108, 0.002], [0.104, 0.008], [0.072, 0.007], [0.072, 0.0]],
            "srodek": [BG._r(v) for v in p1], "rot": (20, 0, 25), "segm": 20, "ton": "kremowy", "bez_decymacji": True},
           U._sfera("ksiezyc", p2, 0.040, "mi", segm=12, n=8, rot=(-10, 0, -15), siatka="Orbita_2",
                    tony=[{"ton": "mi_jj", "seg": [5, 6.5]}, {"ton": "mi_c", "seg": [0, 1.5]}], kropki=[{"kier": [0.3, 0.4, 0.85], "r": 24, "ton": "mi_c"}])]
    g = ik(702, 107)
    d = (g[0], -g[1])
    paleta = {"gr": "3A3D69", "gr_j": "5A70AE", "gr_c": "2C2E54", "gr_cc": "191B36", "mi": "8BE2B4", "mi_j": "B5F2D2", "mi_jj": "E2FCEF", "mi_c": "689F99",
              "ko": "FA7560", "ko_j": "FF9077", "ko_jj": "FFD2B8", "ko_c": "BC4C54", "kremowy": "FFF0D2", "neon": MIETA, "cieciwa": GWIAZDY}
    zac = {"Efekt_Orbita": L.zaczep((0.0, 0.0, zo), os_o, "tor strzały przed majdanem: oś orbity planet, rozbłysk pyłu gwiazd (krytyk)"),
           "Efekt_Iskry": L.zaczep((0.0, 0.0, g[0] * 0.3), (0, 0, 0), "majdan: gwiezdny pył opada (aura)")}
    zac.update(GL.smuga_strzalu(g[0]))
    ef = efekty("unique_kosmokot", MIETA, "FFB3A1", "aura,opad,orbita,puls,smuga,pyl,krytyk,pryzmat,swiatlo", zac, {
        "Swiec_Gwiazdy": {"neon": MIETA, "puls": 0.7, "migotanie": True}, "Swiec_Blask": {"neon": "E9FFF7", "puls": 0.4},
        "Orbita_1": {"orbita": 1.0, "promien": rho, "kat": 35.0}, "Orbita_2": {"orbita": 1.0, "promien": rho, "kat": 215.0}}, 0.5,
        {"predkosc": 60, "os": "Efekt_Orbita", "kepler": False})
    o = opis("unique_kosmokot", dict(paleta, neon_bl="E9FFF7"), cz + [GL.cieciwa(g, d, 0.015)], 4300,
             {"Swiec_Gwiazdy": {"budzet": 200, "neon": MIETA}, "Swiec_Blask": {"budzet": 300, "neon": "E9FFF7"}, "Orbita_1": {"budzet": 500},
              "Orbita_2": {"budzet": 300}}, ef, GL.ujecia(40.0), "LeftGripAttachment")
    for c_ in o["czesci"]:
        if c_.get("siatka") == "Swiec_Blask":
            c_["tony"] = ["neon_bl"] * len(c_["tony"])
    o = L.cieciwa_osobno(o, "unique_kosmokot")
    o["efekty"]["cieciwa"].update({"kolor": GWIAZDY, "swieci": True})
    return o


# =========================================================================== SZEF KUCHNI: Chochla Mistrza
def tasma(pkt, szer, bok, grub, zewn, wewn, ogon=0.0, wyp=0.5, poczatek=True, na=None, puch=0.0):
    """Gruba tkanina wzdłuż krzywej 3D: półszerokości szer, kierunek szerokości `bok`, półgrubość grub; strona „na zewnątrz” (normalna
    zgodna z `na` w pierwszym punkcie) ma tony zewn = (jasny brzeg, środek, cień), wewnętrzna wewn; ogon = wcięcie końca;
    puch = wybrzuszenie środka na zewnątrz (poduszka)."""
    Q = np.asarray(pkt, float)
    n = len(Q)
    B_ = np.broadcast_to(np.asarray(bok, float), (n, 3))
    szer, grub = np.broadcast_to(np.asarray(szer, float), (n,)), np.broadcast_to(np.asarray(grub, float), (n,))
    m, R, zn = Siatka(), [], 1.0
    US = (-1.0, -0.55, 0.0, 0.55, 1.0)
    for i in range(n):
        t = norm(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)])
        b = norm(B_[i] - t * float(B_[i] @ t))
        nn = np.cross(t, b)
        if i == 0 and na is not None and float(nn @ np.asarray(na, float)) < 0:
            zn = -1.0
        nn = nn * zn
        r = []
        for s in (1, -1):
            for v in US:
                g = grub[i] * (wyp + (1 - wyp) * (1 - v * v)) * s
                d = -ogon * (1 - abs(v)) if i == n - 1 else 0.0
                r.append(m.w(Q[i] + b * szer[i] * v + nn * (g + puch * (1 - v * v) * szer[i] / szer.max()) + t * d))
        R.append((r, b, nn, t))
    TZ, TW = (zewn[0], zewn[1], zewn[1], zewn[2]), (wewn[0], wewn[0], wewn[1], wewn[1])
    for (a, b0, n0, _t), (c, _b, _n, _u) in zip(R[:-1], R[1:]):
        for k in range(4):
            m.s((a[k], a[k + 1], c[k + 1], c[k]), TZ[k], n0)
            m.s((a[5 + k], a[6 + k], c[6 + k], c[5 + k]), TW[k], -n0)
        m.s((a[0], a[5], c[5], c[0]), zewn[0], -b0)
        m.s((a[4], a[9], c[9], c[4]), zewn[2], b0)
    for (r, _b, _n, t), s in (((R[0], -1.0),) if poczatek else ()) + ((R[-1], 1.0),):
        for k in range(4):
            m.s((r[k], r[k + 1], r[6 + k], r[5 + k]), zewn[2], t * s)
    return m


@bron("unique_szef")
def chochla():
    """Chochla Mistrza: gruby drewniany trzonek ze słojami, złota gałka i szyjka przechodząca w głęboką złotą czarkę o grubym,
    zaokrąglonym brzegu; w środku ciemna ściana i złota zupa z dwuramiennym wirem. Pod gałką wielka miętowa kokarda:
    węzeł, dwie puszyste pętle z ciemnym wnętrzem i dwa ogony ze skrzydełkami. Świecą zupa (Swiec_Zupa) i błyski
    na niej (Swiec_Blik); oba powoli się kręcą — magiczna zupa miesza się sama (słowo „wir”)."""
    ik = GK.Glowa((133, 822), (513, 368), 0.0031, 300)
    K = ik.K
    cz, zupa, blik = [], [], []

    def dod(m, nazwa, lista=None, **kw):
        (cz if lista is None else lista).append(czysc(m).czesc(nazwa, **kw))

    def y(d):
        return ik.ds(d, 0)[1]
    # --- trzonek ze słojami
    pas6 = GK.pasy(("dr", "dr_j", "dr_j", "dr", "dr_c", "dr_cc"))
    SL = {4: (1, 4, "dr_c"), 9: (3, 7, "dr_c"), 11: (0, 3, "dr_cc"), 6: (4, 8, "dr_cc")}

    def ton_d(i, j):
        baza = pas6(i, j)
        if j in SL and SL[j][0] <= i <= SL[j][1]:
            return GW.polysk(i, SL[j][0], SL[j][1], SL[j][2], baza)
        return baza
    dod(GK.drzewce(y(0), y(584), 0.086, ton_d, ile=9), "trzonek")
    # --- gałka
    n = 18
    PR = [(-0.078, 0.078), (-0.066, 0.112), (-0.036, 0.137), (0.0, 0.142), (0.036, 0.130), (0.064, 0.100), (0.074, 0.074)]

    def ton_g(i, j):
        k = (360.0 * (j + 0.5) / n + 180.0) % 180.0 if False else (360.0 * (j + 0.5) / n) % 360
        a = min(abs(k - 45), abs(k - 225))                       # dwa błyski: z przodu z lewej i z tyłu z prawej
        if i in (2, 3) and a < 22:
            return "zl_jj"
        return "zl_cc" if i == 0 else ("zl_c" if i == 1 else ("zl_j" if a < 60 else "zl"))
    dod(krag((0, y(592), 0), (0, 1, 0), (0, 0, 1), n, PR, ton_g), "galka")

    # --- czarka: oś otworu z ikony (elipsa brzegu), jedna bryła: ścianka, brzeg, wnętrze
    N_ = norm((-0.60, 0.22, 0.77))
    C = np.array([-0.10, y(806), 0.13])
    R, Ri = 0.42, 0.335
    ZEW = [(-0.500, 0.100), (-0.478, 0.200), (-0.420, 0.300), (-0.325, 0.376), (-0.200, 0.418), (-0.060, 0.432), (0.020, 0.430), (0.052, 0.415), (0.064, 0.386),
           (0.052, 0.354), (0.018, 0.337), (-0.10, 0.320), (-0.20, 0.268), (-0.27, 0.198)]
    n = 32
    kol = [360.0 * (j + 0.5) / n for j in range(n)]
    gora_e = np.array([-0.6436, 0.7654, 0.0])                    # góra ikony w układzie broni
    osc = GW.OsObrotu(C, N_, gora_e, [(-1.0, 0.1), (1.0, 0.1)])

    def ton_c(i, j):
        k = kol[j] + 180.0 / n                                   # 0° = góra ikony, rośnie w lewo (widok od otworu)
        if i >= 11:
            return "wn_c"
        if i == 10:
            return "wn"
        if i in (6, 7):
            if k < 78 or 288 < k < 312:
                return "zl_jj"
            return "zl_j" if k < 130 or k > 262 else "zl"
        if i in (8, 9):
            return "zl" if i == 8 else "zl_c"
        return "baza"
    m = GW.walec(osc, kol, ZEW, ton_c, (True, False))
    sw = norm(gora_e * 0.85 + np.array([-0.2, 0.0, 0.35]))
    sw2 = norm(gora_e * 0.75 + np.array([0.30, 0.0, -0.62]))     # to samo światło dla strony kota (tył czarki)

    def jas(N):
        return np.maximum(N @ sw, N @ sw2)
    GK.pokoloruj(m, [("cz_c", lambda V, N: -jas(N) - 0.02), ("cz_cc", lambda V, N: -jas(N) - 0.46), ("zl_j", lambda V, N: jas(N) - 0.80)],
                 tylko=("baza", "cz_c"), chwyt=0.12)
    dod(m, "czarka")
    # długi błysk z prawej strony ikony na ściance
    m = Siatka()
    for k0, k1, s in ((236, 288, 0.024), (222, 229, 0.017)):
        pk = []
        for k in np.linspace(k0, k1, 8 if k1 - k0 > 10 else 4):
            q, r = -0.200, 0.4185
            pk.append(osc.xyz(k, q, r + 0.001))
        GL.smuga(m, pk, s, "zl_jj")
    # i drugi na dnie czarki, w świetle od strony kamery gry (zza kota)
    k_ = max(range(0, 360, 4), key=lambda k: float((osc.xyz(k, 0.0, 1.0) - osc.xyz(k, 0.0, 0.0)) @ sw2))
    zq, zr_ = [q for q, _r in ZEW[:7]], [r for _q, r in ZEW[:7]]
    for a0, a1, q0, q1, s in ((-34, 22, -0.335, -0.315, 0.024), (33, 41, -0.305, -0.300, 0.017)):
        t_ = np.linspace(0, 1, 8 if a1 - a0 > 10 else 4)
        GL.smuga(m, [osc.xyz(k_ + a0 + (a1 - a0) * v, q0 + (q1 - q0) * v, float(np.interp(q0 + (q1 - q0) * v, zq, zr_)) + 0.001) for v in t_], s, "zl_jj")
    dod(m, "blysk scianki")
    # --- szyjka: rozszerza się i wchodzi w ściankę czarki
    d0 = np.array([0.0, -1.0, 0.0])
    t = float(C[1]) - math.sqrt(max(0.0, 0.425 ** 2 - (C[0]) ** 2 - (C[2]) ** 2))                     # wysokość ścianki nad osią trzonka
    pier = []
    for yy, a, b, z in ((y(600), 0.074, 0.074, 0.0), (t - 0.13, 0.080, 0.078, 0.0), (t - 0.07, 0.098, 0.090, 0.004), (t - 0.02, 0.135, 0.112, 0.012), (t + 0.040, 0.225, 0.165, 0.020)):
        pier.append([(a * math.cos(w), yy + 0.020 * math.cos(w) * (yy > t - 0.1), z + b * math.sin(w)) for w in (2 * math.pi * (j + 0.5) / 14 for j in range(14))])
    dod(powloka(pier, lambda i, j: ("zl_c", "zl", "zl", "zl_j", "zl_jj" if i < 3 else "zl_j", "zl_j", "zl", "zl", "zl_j", "zl_jj" if i < 3 else "zl_j", "zl_j", "zl", "zl_c", "zl_c")[j]), "szyjka")

    # --- zupa: tafla przechylona względem brzegu (poziom jak na ikonie), na niej wir i błyski
    S_ = norm(N_ + 0.42 * gora_e)
    h = 0.105
    cs = C - S_ * h
    rs = math.sqrt(0.337 ** 2 - h ** 2)
    e1 = norm(np.cross(gora_e, S_))
    e2 = np.cross(S_, e1)

    def Z3(a, b, z):
        return cs + e1 * a + e2 * b + S_ * z
    dod(krag(cs, S_, gora_e, 30, [(-0.004, rs + 0.006), (0.004, rs * 0.86), (0.008, rs * 0.5)], lambda i, j: ("zu_c", "zu", "zu_j")[i], (False, True)), "tafla zupy")
    for f0 in (0.0, 180.0):
        th = np.linspace(0, 235, 16)
        r = np.interp(th, [0, 60, 160, 235], [0.232, 0.222, 0.135, 0.035])
        hw = np.interp(th, [0, 25, 90, 170, 235], [0.012, 0.040, 0.060, 0.050, 0.024])
        q = [(a * math.cos(math.radians(f0 + 160 - b)), a * math.sin(math.radians(f0 + 160 - b))) for a, b in zip(r, th)]
        hh = np.interp(th, [0, 25, 235], [0.010, 0.024, 0.030])
        dod(GW.garb(Siatka(), q, hw, hh, 0.0, lambda i, j: "neon", K=6, P3=Z3), "wir %d" % f0, zupa)
        th = np.linspace(18, 98, 9)
        r = np.interp(th, [0, 60, 160], [0.232, 0.222, 0.135]) + 0.016
        q = [(a * math.cos(math.radians(f0 + 160 - b)), a * math.sin(math.radians(f0 + 160 - b))) for a, b in zip(r, th)]
        w = [0.0175 * (0.25 + 0.75 * math.sin(math.pi * i / 8.0) ** 0.7) for i in range(9)]
        dod(GW.garb(Siatka(), q, w, 0.022, 0.016, lambda i, j: "neon2", K=4, P3=Z3), "blik %d" % f0, blik)

    # --- kokarda: węzeł, dwie pętle, dwa ogony
    yk = y(526)
    pier = []
    for q, a, b in ((-0.092, 0.098, 0.098), (-0.074, 0.128, 0.126), (0.0, 0.140, 0.136), (0.074, 0.128, 0.126), (0.092, 0.098, 0.098)):
        pier.append([(a * math.copysign(abs(math.cos(w)) ** 0.8, math.cos(w)), yk + q, b * math.copysign(abs(math.sin(w)) ** 0.8, math.sin(w)))
                     for w in (2 * math.pi * (j + 0.5) / 14 for j in range(14))])
    dod(powloka(pier, lambda i, j: "mi_c" if i in (0, 3) else ("mi_j" if i == 2 and j in (3, 4, 10, 11) else ("mi" if i == 2 or 2 <= j <= 5 or 9 <= j <= 12 else "mi_c"))), "wezel")
    ZE, WE = ("mi_j", "mi", "mi"), ("mi_cc", "mi_c")
    for zn in (-1, 1):
        pk = [(0.07, 0.0, 0.095), (0.16, 0.050, 0.190), (0.29, 0.090, 0.235), (0.405, 0.085, 0.185), (0.450, 0.050, 0.060), (0.400, 0.010, -0.055), (0.27, -0.015, -0.095), (0.15, -0.015, -0.075), (0.06, 0.0, -0.03)]
        sz = [0.055, 0.092, 0.130, 0.148, 0.148, 0.140, 0.115, 0.082, 0.052]
        Q, _u = krzywa([(zn * a, yk + b, z, s) for (a, b, z), s in zip(pk, sz)], [1, 2, 2, 2, 2, 2, 1, 1])
        dod(tasma(Q[:, :3], Q[:, 3], (0.0, 0.62, -0.78), 0.021, ZE, WE, na=(0, 0, 1), puch=0.022), "petla %+d" % zn)
        pk = [(0.060, -0.045, 0.100, 0.048), (0.125, -0.140, 0.165, 0.068), (0.190, -0.255, 0.180, 0.084), (0.225, -0.370, 0.155, 0.092), (0.275, -0.480, 0.150, 0.098)]
        Q, _u = krzywa([(zn * a, yk + b, z, s) for a, b, z, s in pk], [2, 2, 2, 2])
        dod(tasma(Q[:, :3], Q[:, 3], (float(zn) * 0.90, 0.42, 0.0), 0.019, ("mi_j", "mi", "mi_c") if zn < 0 else ("mi_j", "mi", "mi_c"), ("mi_c", "mi_c"), ogon=0.070, na=(0, 0, 1)),
            "ogon %+d" % zn)
    cz += L.swiec(zupa, "Swiec_Zupa") + L.swiec(blik, "Swiec_Blik")
    paleta = dict(ZLOTO, **{"baza": ZLOTO["zl"], "cz_c": "EFA035", "cz_cc": "DA832F", "wn": "B0622A", "wn_c": "8E4A26", "zu": "FF9230", "zu_j": "FFA238", "zu_c": "E4641F", "neon": "FFC23C", "neon2": "FFF6CC",
                            "dr": "A8734E", "dr_j": "C6946A", "dr_c": "854E48", "dr_cc": "5C3136", "mi": "8FE3B8", "mi_j": "CBF8E0", "mi_c": "6FB09F", "mi_cc": "52807F"})
    katy = katy_osi(S_)
    ef = efekty("unique_szef", "FFC23C", "FFF1C4", "aura,wir,puls,smuga,pyl,krytyk,pryzmat,swiatlo", {
        "Efekt_Orbita": L.zaczep(cs, katy, "środek zupy; oś Y = oś mieszania (wir), rozprysk złotej zupy przy krytyku"),
        "Efekt_Iskry": L.zaczep(cs + S_ * 0.10, (0, 0, 0), "nad zupą: złote iskierki i para (aura)"),
        "Efekt_Smuga0": L.zaczep((0.0, y(600), 0.0), (0, 0, 0), "dół smugi: gałka"),
        "Efekt_Smuga1": L.zaczep((float(C[0]), float(C[1]) + 0.40, 0.05), (0, 0, 0), "góra smugi: brzeg czarki")},
        {"Swiec_Zupa": {"neon": "FFC23C", "puls": 0.35, "wir": 35}, "Swiec_Blik": {"neon": "FFF6CC", "puls": 0.6, "wir": 35}}, 0.45)
    return opis("unique_szef", paleta, cz, 4300, {"Swiec_Zupa": {"budzet": 500, "neon": "FFC23C"}, "Swiec_Blik": {"budzet": 200, "neon": "FFF6CC"}}, ef, GK.ujecia(40.0))


# =========================================================================== rejestracja, ustawienie w łapie
def zarejestruj():
    """Bronie i tarcza w katalogach L i TT (w pamięci procesu)."""
    L.SKRYPT = TT.SKRYPT = GW.SKRYPT
    for id_, s in SETY.items():
        if id_ in BRONIE:
            L.IKONY[id_] = (os.path.join(GW.ARKUSZE, id_ + ".jpg"), GW.POLE_BRONI, 1.0)
            L.BRONIE[id_] = BRONIE[id_]
            L.NAZWY[id_] = "%s / %s (%s, Unique)" % (s["bron"], s["bron_en"], s["zestaw"])
            L.KLASY[id_] = s["klasa"]
            L.AKTORZY[id_] = dict(L._AK[s["klasa"]], klipy=KLIPY[s["klasa"]])
            L.RODZAJE_BRONI[id_] = s["rodzaj"]
            if s.get("pochylenie"):
                L.POCHYLENIE[id_] = s["pochylenie"]
    L.AKTORZY["unique_kosmokot"]["atak"] = ("atak_luk", 16)
    t, s = "ster_okretu", SETY["unique_kapitan"]
    TT.IKONY[t] = (GW.POLE_TARCZY, 1.0, False, os.path.join(GW.ARKUSZE_ABS, "unique_kapitan.jpg"))
    TT.NAZWY_PL[t] = "%s (Unique, %s)" % (s["tarcza_pl"], s["zestaw"])
    TT.ZESTAWY[t] = (s["zestaw"], None, "unique")
    TT.ODCHYLKI[t] = "za kołem drewniane plecy (na ikonie też pełne), więc nie widać kota między szprychami"
    TT.MIECZE[t] = "unique_kapitan" if os.path.isfile(os.path.join(BG.WYNIK, "unique_kapitan.glb")) else None
    TT.POCHYLENIE[TT.idt(t)] = TT.POCHYLENIE_DOM
    if t not in TT.Z_EFEKTAMI:
        TT.Z_EFEKTAMI = tuple(TT.Z_EFEKTAMI) + (t,)
    if t not in TT.UNIQUE:
        TT.UNIQUE = tuple(TT.UNIQUE) + (t,)


def punkty_opisu(o, krok=0.07):
    """{siatka: punkty} z samego opisu (bez Blendera): wierzchołki i środki ścian części „siatka”, kule planet."""
    wyn = {}
    for c in o["czesci"]:
        P_ = wyn.setdefault(c.get("siatka") or o["id"], [])
        if c["typ"] == "siatka":
            V = np.asarray(c["wierzch"], float)
            P_ += V.tolist()
            for f in c["sciany"]:
                Q = V[f]
                for i in range(len(Q)):
                    if np.linalg.norm(Q[i] - Q[i - 1]) > 2 * krok:
                        P_ += [(Q[i - 1] + (Q[i] - Q[i - 1]) * t).tolist() for t in np.arange(0.2, 1.0, 0.2)]
                P_.append(Q.mean(0).tolist())
        elif c["typ"] == "obrot":
            r = max(max(a, abs(b)) for a, b in c["profil"])
            P_ += [[c["srodek"][k] + r * v[k] for k in range(3)] for v in itertools.product((-0.58, 0.58), repeat=3)]
        else:
            P_ += [list(map(float, p)) for p in c["punkty"]]
    return wyn


def lapa(id_, siatka=None, n_pkt=700, pokaz=8):
    """Przeszukanie pochyleń w łapie na punktach z opisu: (najmniejszy odstęp od ciała, ziemia, odstęp od głowy — osobno
    spoczynek i chód — z miejscem na przyszły hełm). Wygrywa odstęp ≥ 0,08, potem największy odstęp od głowy."""
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    o = BRONIE[id_]()
    with open(os.path.join(tempfile.gettempdir(), id_ + "_lapa.json"), "w", encoding="utf-8") as f:
        json.dump(o["efekty"], f, ensure_ascii=False)
    pk = punkty_opisu(o)
    L._zapisz(id_ + "_efekty.json", o["efekty"])
    stale, ruch = U.punkty_kontroli(id_, pk, katy=12)
    P0 = np.asarray(list(stale) + list(ruch), float)
    # rzadsza próbka z zachowaniem skrajnych punktów: siatka przestrzenna 0,05 studa
    _k, nr = np.unique(np.round(P0 / 0.055).astype(int), axis=0, return_index=True)
    P0 = P0[nr]
    if len(P0) > n_pkt:
        P0 = P0[np.linspace(0, len(P0) - 1, n_pkt).astype(int)]
    w = L.AKTORZY[id_]
    L.zarejestruj()
    p, kosc, _R0, _t0, (zaczep_, pos, _ob) = BG.kot_z_bronia(id_, klipy=w["klipy"])
    lewa = zaczep_ == "LeftGripAttachment"
    druga = ("RightUpperArm", "RightLowerArm", "RightHand") if lewa else ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in BG.CIALO_KONTROLI + druga]
    klatki = []
    for kl in p.klipy:
        for f in range(0, kl.dlugosc + 1, max(1, kl.dlugosc // 14)):
            klatki.append((kl.nazwa, KM._fk(p, KM._poza_klatki(p, kl, f))))
    lp = CH.RODZAJE[w["chwyt"]]["lapa"]
    wyniki = []
    for poch in itertools.product(*siatka):
        Rs, ts = PW._rama_korekty(p, zaczep_, pos, CH.obrot_korekty(*poch, lapa=lp))
        Q = P0 @ Rs.T + ts
        naj, glowa, ziemia, kto = {}, {}, 9.0, {}
        for nazwa, W in klatki:
            Rw, tw = [np.asarray(v) for v in W[kosc]]
            S = Q @ Rw.T + tw
            ziemia = min(ziemia, float(S[:, 1].min()))
            for b in br:
                Rk, tk = [np.asarray(v) for v in W[b["kosc"]]]
                m = float(PW._odleglosc(b, (S - tk) @ Rk).min())
                if m < naj.get(nazwa, 9.0):
                    naj[nazwa], kto[nazwa] = m, b["n"]
                if b["kosc"] in ("Head", "LeftEar", "RightEar"):
                    glowa[nazwa] = min(glowa.get(nazwa, 9.0), m)
        mn = min(naj.values()) if ziemia >= 0.0 else -9.0
        spok = [glowa[k] for k in glowa if k.startswith(("idle", "chod"))]
        wyniki.append((round(mn, 3), round(min(spok), 3), round(min(glowa.values()), 3), tuple(poch), round(ziemia, 3),
                       {k: (round(v, 2), kto[k], round(glowa[k], 2)) for k, v in naj.items()}))
    wyniki.sort(key=lambda t: -(min(t[0], 0.08) * 10 + min(t[1], ZAPAS_GLOWY[id_] + 0.1) * 2 + min(t[2], ZAPAS_GLOWY[id_])))
    for wy in wyniki[:pokaz]:
        print("ciało %+.3f, głowa w spoczynku i chodzie %+.3f, w całości %+.3f, %s, ziemia %+.3f %s" % wy)
    return wyniki


# =========================================================================== budowa, plansze
def szkic(ids):
    """Same ujęcia modeli (bez kota) na jednej planszy: ikona | przód | bok | 3/4 — CACHE/_unique_gory_szkic.jpg."""
    from PIL import Image
    opisy = [(BRONIE[i]() if i in BRONIE else TT.BRONIE[i]()) for i in ids]
    K = 620
    im = Image.new("RGB", (4 * K, len(ids) * K), "#1d1729")
    with tempfile.TemporaryDirectory(prefix="unique_gory_") as tmp:
        L.blender({"wyj": tmp, "tmp": tmp, "bronie": [{k: v for k, v in o.items() if k != "efekty"} for o in opisy]}, tmp)
        with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
            w = json.load(f)
        for r, (i, o) in enumerate(zip(ids, opisy)):
            print(i, w[o["id"]]["trojkaty"], "razem", sum(w[o["id"]]["trojkaty"].values()))
            ark = Image.open(os.path.join(GW.ARKUSZE_ABS, (i if i in BRONIE else "unique_kapitan") + ".jpg")).convert("RGB")
            im.paste(ark.crop(GW.POLE_BRONI if i in BRONIE else GW.POLE_TARCZY).resize((K, K), Image.LANCZOS), (0, r * K))
            for c, u in enumerate([q["nazwa"] for q in o["ujecia"]]):
                BG._wklej(im, Image.open(os.path.join(tmp, "%s_%s.png" % (o["id"], u))), (c + 1) * K, r * K, K, K)
    os.makedirs(L.CACHE, exist_ok=True)
    wyj = os.path.join(L.CACHE, "_unique_gory_szkic.jpg")
    im.save(wyj, quality=90)
    return wyj


def wszystko(ids):
    """GLB, efekty z sekcją „gra”, kontrola w klipach klasy, plansza — pliki unique_* jak w bronie_gladkie_unique.py."""
    with tempfile.TemporaryDirectory(prefix="unique_gory_") as tmp:
        wynik = L.buduj(ids, tmp)
        for i in ids:
            ef = L._wczytaj(i + "_efekty.json")
            ef["gra"] = gra(i)
            L._zapisz(i + "_efekty.json", ef)
            k = L.kontrola(i, wynik[i]["punkty"])
            tr = wynik[i]["trojkaty"]
            for nazwa, w in (("unique_kontrola.json", k), ("unique_trojkaty.json", tr)):
                d = L._wczytaj(nazwa)
                d[i] = w
                L._zapisz(nazwa, d)
            print(i, tr, "razem", sum(tr.values()))
            for kl, v in k.items():
                print("  %-13s odstęp %+.3f (%s, kl. %d), obieg %+.3f (%s), ziemia %+.3f%s" % (
                    kl, v["odstep"], v["bryla"], v["klatka"], v["orbita_odstep"], v["orbita_bryla"], v["ziemia"], "" if v["czysto"] else "  UWAGA"))
    if "unique_kosmokot" in ids:
        GL.strzal_z_boku_unique = strzal_z_boku(["unique_kosmokot"])
    for i in ids:
        print("plansza:", os.path.relpath(L.plansza(i, L._wczytaj("unique_kontrola.json")[i], L._wczytaj("unique_trojkaty.json")[i]), REPO))
        print("zestaw:", os.path.relpath(plansza_setu(i), REPO))


def strzal_z_boku(ids):
    """Kot w chwili strzału od strony piersi — zastępuje render ataku z L.buduj (jak GL.strzal_z_boku)."""
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    with tempfile.TemporaryDirectory(prefix="unique_luk_") as tmp:
        koty = []
        for i in ids:
            w = L.AKTORZY[i]
            p, kosc, R0, t0, _k = BG.kot_z_bronia(i, klipy=w["klipy"])
            pak = os.path.join(tmp, "kot_%s.json" % i)
            zapisz_json(pakiet([p]), pak)
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": os.path.join(L.WYNIK, i + ".glb"), "kosc": kosc,
                         "R0": R0, "t0": t0, "klip": w["atak"][0], "klatka": w["atak"][1], "kierunek": GL.KAMERA_STRZALU, "tmp": tmp,
                         "wyj": os.path.join(tmp, i + "_kot_atak.jpg"), "rozmiar": 760})
        L.blender({"wyj": L.WYNIK, "tmp": tmp, "koty": koty}, tmp)
        for i in ids:
            shutil.copyfile(os.path.join(tmp, i + "_kot_atak.jpg"), os.path.join(L.CACHE, i + "_kot_atak.jpg"))


def plansza_setu(id_):
    """Ikony setu z arkusza i pod nimi modele: broń z trzech stron, kot w spoczynku i w ciosie, tarcza (Kapitan), zbroja, gdy już
    jest. Wynik: wynik/bronie_gladkie/_zestaw_<id>.jpg."""
    from PIL import Image, ImageDraw
    s, t = SETY[id_], SETY[id_].get("tarcza")
    fn, fb, _fs = BG._czcionki()
    W, K = 2200, 420
    ark = Image.open(os.path.join(GW.ARKUSZE_ABS, id_ + ".jpg")).convert("RGB")
    ark.thumbnail((W, 420), Image.LANCZOS)
    rz = os.path.join(tempfile.gettempdir(), "zbroje_gladkie_rendery")
    r1 = [(os.path.join(L.CACHE, "%s_%s.png" % (id_, u)), "broń: " + o) for u, o in
          (("przod", "jak na ikonie"), ("trzy_czwarte", "3/4"), ("bok", "druga strona"))]
    r1 += [(os.path.join(L.CACHE, "%s_kot_%s.jpg" % (id_, u)), "broń: " + o) for u, o in (("spoczynek", "spoczynek"), ("atak", "cios"))]
    r2 = []
    if t:
        r2 = [(os.path.join(TT.CACHE, "tarcza_%s_%s" % (t, u)), "tarcza: " + o) for u, o in
              (("przod.png", "przód"), ("trzy_czwarte.png", "3/4"), ("tyl.png", "tył"), ("kot_spoczynek.jpg", "spoczynek"), ("kot_atak.jpg", "cios"))]
    r3 = [(os.path.join(rz, "%s_kot_czlowiek_%s.jpg" % (id_, u)), "zbroja: " + o) for u, o in
          (("idle_przod", "przód"), ("idle_tyl", "tył"), ("atak_bohater", "cios"))]
    rzedy = [r for r in ([x for x in rr if os.path.isfile(x[0])] for rr in (r1, r2, r3)) if r]
    im = Image.new("RGB", (W, 80 + ark.height + 20 + len(rzedy) * (K + 46) + 10), "#1d1729")
    d = ImageDraw.Draw(im)
    d.text((20, 18), "%s / %s — Unique, Lv 30 (%s): ikony i modele 3D" % (s["zestaw"], s["zestaw_en"], s["klasa"].capitalize()), font=fb, fill="#ffffff")
    im.paste(ark, ((W - ark.width) // 2, 80))
    y = 80 + ark.height + 20
    for r in rzedy:
        x = (W - len(r) * (K + 10)) // 2
        for sc, podpis in r:
            BG._wklej(im, Image.open(sc), x, y, K, K)
            d.text((x + 4, y + K + 6), podpis, font=fn, fill="#cfc6e6")
            x += K + 10
        y += K + 46
    wyj = os.path.join(L.WYNIK, "_zestaw_%s.jpg" % id_)
    im.save(wyj, quality=90)
    return wyj


SIATKI = {"unique_kapitan": "-10,0,10;5,15,25;-15,0,15;-40,-20,0", "unique_kosmokot": "-90;90,97,104;-90,-80;185,200,215",
          "unique_szef": "0,12,24;5,15,25;-40,-20,0,20;-30,0,30"}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    zarejestruj()
    t0 = time.time()
    co = argv[0] if argv else "wszystko"
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    if co == "zestaw":
        print(os.path.relpath(plansza_setu(argv[1]), REPO))
    elif co == "szkic":
        print(szkic(ids if "--tylko" in argv else ["unique_kapitan", "ster_okretu", "unique_kosmokot", "unique_szef"]))
    elif co == "lapa":
        for i in ids:
            g = argv[argv.index("--siatka") + 1] if "--siatka" in argv else SIATKI[i]
            print(i)
            lapa(i, [tuple(float(v) for v in q.split(",")) for q in g.split(";")])
    elif co == "tarcza":
        reszta = argv[1:] or ["wszystko"]
        if reszta[0] == "chwyt":
            from swiat.postacie import tarcze_chwyt
            tarcze_chwyt.main(["--tylko", "ster_okretu", "--rasy", "--swiat"])
        else:
            TT.main([reszta[0], "--tylko", "ster_okretu"] + reszta[1:])
            print("zestaw:", os.path.relpath(plansza_setu("unique_kapitan"), REPO))
    else:
        wszystko(ids)
    print("%.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
