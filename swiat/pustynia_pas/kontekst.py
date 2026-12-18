# -*- coding: utf-8 -*-
"""Kontekst generatora Pustyni: plan (plan.py), układ pasa, maski miejsca, oś Karawanowego Traktu, paleta Candy Sky
i zasady na częściach.

Ten sam układ co las-pas, Bagno i Dżungla: u wzdłuż (Pustynia ma u 2814…3760), v w poprzek, świat Studio =
(1100 + u; y; −700 + v), bez obrotu. Moduły budują w `s.uklad(pos=(X0, 0, Z0))`, więc w kodzie x = u, z = v.
Wszystkie liczby wzdłuż pasa to liczby Bagna + 1880 (= liczby Dżungli + 940), jak w swiat/dzungla_pas/kontekst.py.

Z lasu-pasa bierzemy bez kopiowania klasę `Pas` (maski, `pole`, `zajmij`, `wolne`, `min_pole`, `otwarcie_w`) i `Zasady`
(plac walki, otwarcia przejść, pętle potworów, przelot kamery). Własne: zakres siatki i pasa (u 2816…3786), oś Traktu,
tafle przejść, zasada ścieżki/granic w `ZasadyPustyni` oraz zasada „styk z Dżunglą”: za bramą Dżungli (u 2814–2846)
stoją części Dżungli-pasa (skraj kulis, drobiazgi przy Dróżce, mur bramy) — generator nie stawia na nich niczego wyższego
niż grunt (grupa ZapowiedzPustyni Dżungli się nie liczy: ma zniknąć przed budową Pustyni).

STYL: Pustynia jest pierwszą krainą rysowaną OD RAZU w stylu Candy Sky (swiat/pustynia_pas/STYL_CANDY.md): paleta
`pu_*` to gotowe kolory, kształty są okrągłe (kule, walce), materiał gładki. Generator nie nakłada faktur starego lasu.
"""
import json
import math
import os
import random
import sys

import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biom_las import geo  # noqa: E402
from swiat.biom_las.paleta import PALETA as PALETA_LASU  # noqa: E402
from swiat.las_pas.kontekst import PLAC_R, SZER_SCIEZKI, Pas  # noqa: E402
from swiat.las_pas.zasady import GRUNT_MAX, SCIEZKA_Y, SCIEZKA_ZAPAS, V_GRANICA, Zasady, aabb, punkty  # noqa: E402
from swiat.pustynia_pas import plan as plan_pustyni  # noqa: E402

D = plan_pustyni.D                    # 1880 — przesunięcie względem Bagna (Dżungla: 940)
# Serwer Dżungli (DaneDzungli: nastepny.mapa = "PustyniaPas") na widok kontenera „PustyniaPas” (z Wygenerowane) usuwa
# ścianę i tabliczkę „wkrótce” i wpuszcza graczy. Do 18.12.2026 mapa nazywała się „PustyniaPasSzkic” (kraina zamknięta).
# Karol 18.12 (zadanie: otwarcie Pustyni, D-302): Pustynia otwarta dla graczy — nazwa docelowa.
KONTENER = "Workspace/PustyniaPas"
U_MIN, U_MAX = 936.0 + D, 1906.0 + D  # części Pustyni (Dżungla-pas kończy się na u 2846; jej ZapowiedzPustyni do usunięcia)
V_MAX = 88.0
SIATKA_U = (932.0 + D, 1910.0 + D)
SIATKA_V = 92.0
U_PLYTY = (936.5 + D, 1906.0 + D)     # płyta Pustyni od muru bramy Dżungli (u 2818)
U_SCIANY = 1905.0 + D                 # niewidzialna ściana na końcu zapowiedzi Gór
ODCINKI_SCIEZKI = ((960.0 + D, 1793.0 + D), (1847.0 + D, 1902.0 + D))   # przerwa na okrągłą posadzkę Kręgu (r 27 wokół 3700)
ROWY = ((1006.0 + D, 1014.0 + D), (1211.0 + D, 1225.0 + D))             # tafle przejść (plan: przejscia → woda)
WYGASZ = ((954.0 + D, 24.0), (1010.0 + D, 16.0), (1218.0 + D, 22.0), (1428.0 + D, 16.0), (1636.0 + D, 16.0),
          (1752.0 + D, 18.0), (1793.0 + D, 20.0), (1874.0 + D, 26.0),
          # brzegi cięć krótkiej mapy (swiat/biomy/wymiary_pasa.json → zostaw): Trakt w osi, żeby po sklejeniu nie skakał
          (2865.0, 14.0), (2878.0, 8.0), (2960.0, 18.0), (3084.0, 18.0), (3168.0, 18.0), (3300.0, 18.0), (3380.0, 18.0), (3508.0, 18.0),
          (3642.0, 14.0), (3668.0, 14.0), (3736.0, 12.0), (3742.0, 12.0))
PROSTE = ((2865.0, 2898.5), (3084.0, 3111.0))    # najazdy mostków: Trakt dokładnie w osi
CZESCI_DZUNGLI = os.path.join(REPO, "swiat", "dzungla_pas", "czesci.json")
U_STYKU = 1912.0 + 940.0              # do tego u generator i kontrola pilnują styku z częściami Dżungli-pasa

# Paleta Candy Sky Pustyni (plan krainy, rozdz. 1): gotowe kolory — jasno, miękko, nic szarego. Prefiks pu_ nie zderza
# się z paletą lasu, Bagna, Dżungli ani aren. Zasada z planu: grunt o ton ciemniejszy niż niebo, Trakt wyraźnie jaśniejszy
# od piasku (jasny piasek oślepia na telefonie).
KOLORY_PUSTYNI = {
    "pu_piasek": "FFE3B3",          # piasek brzoskwiniowy (plan)
    "pu_piasek_cien": "F7C98B",     # wydmy w cieniu, morela (plan); grunt pod kulisami
    "pu_piasek_ciemny": "EDB876",   # wydeptane pętle, zmarszczki
    "pu_piasek_jasny": "FFF1D6",    # Trakt, czubki bez (plan: droga jasnokremowa)
    "pu_trakt": "FFF1D6",
    "pu_trakt_cien": "F6DDB0",      # koleiny wozów, co trzeci odcinek Traktu
    "pu_smietana": "FFF8EA",        # „bita śmietana” na szczytach mes i bez
    "pu_koral": "F2A08F",           # warstwa skał — róż koralowy (plan)
    "pu_koral_jasny": "F8BFB0",
    "pu_ochra": "F5C26B",           # warstwa skał — ochra pastelowa (plan), piaskowiec
    "pu_ochra_jasna": "FAD58E",
    "pu_ochra_ciemna": "E3A650",    # fugi, cień piaskowca
    "pu_lila": "C9B3E6",            # warstwa skał w cieniu (plan)
    "pu_lila_jasna": "DDCDF2",
    "pu_mieta": "7FD8A6",           # kaktusy miętowe (plan)
    "pu_mieta_jasna": "A6E8C2",
    "pu_mieta_ciemna": "5FC08C",
    "pu_palma": "9BE07A",           # palmy jasnozielone (plan), trawa oazy
    "pu_palma_jasna": "BDEE96",
    "pu_palma_ciemna": "78C95E",
    "pu_pien_palmy": "E0A566",      # pnie palm — karmel
    "pu_pien_palmy_jasny": "EDBE86",
    "pu_turkus": "2EC4B6",          # oaza i kafle (plan)
    "pu_turkus_jasny": "7FE3D6",
    "pu_turkus_gleboki": "22A89C",
    "pu_kafel_krem": "FFF4DC",
    "pu_rozowy": "FF8FC0",          # kwiatki pustyni, kwiaty kaktusów
    "pu_zolty": "FFD34D",           # kwiatki żółte
    "pu_zloto": "FFD24A",           # złoto słońca (plan), piasek klepsydry
    "pu_czerwien": "F0605A",        # paski namiotów (jak cukierki)
    "pu_biel": "FFFFFF",            # paski namiotów, kolce-kropki kaktusów
    "pu_sol": "C9DCEA",             # panwie solne = ziemia zagród Whirl Flats — lodowy błękit soli (runda 2; L* 86,8): Trakt L* 95,6 → ΔL* 8,8
    "pu_sol_jasna": "FDEDE6",       # jasne kry i skorupa soli na ciemniejszej niecce
    "pu_sol_zagroda": "F2B3C6",     # różowa skorupa soli między panwiami i płaty skorupy w panwiach (L* 79,2; panew 86,8 → ΔL* 7,6, inna barwa)
    "pu_sol_brzeg": "E09BB0",       # zewnętrzny stopień brzegu zagród soli
    "pu_piasek_brzeg": "DCAB6E",    # zewnętrzny stopień brzegu zagród Rolling Dunes
    "pu_koral_brzeg": "E19585",     # zewnętrzny stopień brzegu zagród Cactus Canyon
    "pu_rozowy_piasek": "FAD3D6",   # Whirl Flats: różowy piasek między kryształami
    "pu_krysztal": "FF9CCB",        # kryształy Whirl Flats (jeden kolor przewodni strefy)
    "pu_krysztal_jasny": "FFC4E0",
    "pu_krysztal_ciemny": "EE74B2",
    "pu_sol_roz": "F9CFDA",         # kryształy soli różowe
    "pu_sol_roz_ciemny": "F2A7BE",
    "pu_solanka": "F7B9CF",         # różowa solanka Solnego Brodu
    "pu_herbatnik": "F0C078",       # cegły murków jak herbatniki
    "pu_herbatnik_jasny": "F8D79C",
    "pu_karmel": "D9924A",          # drewno wozów, skrzynek i masztów (jak drewno jasnego miasteczka DB9336, cieplej)
    "pu_karmel_jasny": "ECB26A",
    "pu_karmel_ciemny": "B9743A",
    "pu_wielblad": "F4D6A6",        # wielbłąd-rekwizyt
    "pu_jama": "B9743A",            # otwory nor — ciepły brąz zamiast tuszu
    "pu_snieg": "FFFFFF",           # zapowiedź Gór: śnieg jak lody
    "pu_lod": "BFE6F7",
    "pu_gora": "9CC3EA",            # zbocza gór — pastelowy błękit
    "pu_gora_lila": "B9B4EE",
    "pu_sosna": "6FCFA0",
    "pu_niebo_1": "F6D9B8",         # sylwety tła jaśniejące ku horyzontowi (ciepła mgła F7E2B8)
    "pu_niebo_2": "F9E4CB",
    "pu_tlo_koral": "F6C4B6",
    "pu_tlo_lila": "DCCFEF",
    "pu_tlo_ochra": "F9DCA0",
}
PALETA = dict(PALETA_LASU)
for _k, _v in KOLORY_PUSTYNI.items():
    assert _k not in PALETA, "klucz Pustyni zderza się z kluczem lasu: " + _k
    PALETA[_k] = _v
WLASNE_KOLORY = set(KOLORY_PUSTYNI.values())      # kolory, których generator NIE przemalowuje na koniec (styl Candy)


def ton(s, kolor, f):
    """Odcień koloru palety (× f, do 255) — zapisany jako „własny”, żeby końcowe przemalowanie rzeczy pożyczonych z lasu
    (generuj.wykoncz_candy) go nie ruszyło."""
    h = s.paleta.get(kolor, kolor)
    if abs(f - 1.0) < 1e-6:
        return kolor
    w = "%02X%02X%02X" % tuple(max(0, min(255, int(round(int(h[i:i + 2], 16) * f)))) for i in (0, 2, 4))
    WLASNE_KOLORY.add(w)
    return w


def v_sciezki(u):
    """Oś Karawanowego Traktu: szeroka fala ±5 (wolniejsza niż Dróżka Dżungli — karawana omija wydmy łukami), wygaszona
    przy przybyciu, mostkach, zwężeniach, wejściu na posadzkę Kręgu i przy bramie — tam Trakt trafia w środek otwarć.
    Ta sama funkcja steruje budową i kontrolą."""
    t = 3.4 * math.sin(2 * math.pi * u / 118.0 + 0.4) + 1.6 * math.sin(2 * math.pi * u / 61.0 + 2.2)
    a = 1.0
    for u0, w in WYGASZ:
        a = min(a, abs(u - u0) / w)
    for ua, ub in PROSTE:
        a = min(a, max(0.0, ua - u, u - ub) / 15.0)
    return t * a


def na_sciezce(u):
    return any(a <= u <= b for a, b in ODCINKI_SCIEZKI)


def czesci_dzungli(u_od=U_STYKU - 46.0, plik=CZESCI_DZUNGLI):
    """Skrzynki (min, max) części Dżungli-pasa za jej bramą (u ≥ u_od), wyższych niż grunt i widocznych — bez grupy
    ZapowiedzPustyni (do usunięcia przed budową Pustyni). Brak pliku Dżungli = pusta lista."""
    if not os.path.isfile(plik):
        return []
    with open(plik, encoding="utf-8") as f:
        d = json.load(f)
    X0 = 1100.0
    wyn = []
    for c in d["czesci"]:
        g = d["grupy"][c[1]]
        if "/BramaPustyni" not in g or c[13] >= 0.98:     # 16.12: za murem bramy stoi już tylko Pustynia
            continue
        mn, mx = aabb(c)
        if mx[0] - X0 < u_od or mx[1] <= GRUNT_MAX:
            continue
        wyn.append((mn, mx, c[14], g.split("/", 2)[-1]))
    return wyn


class Pustynia(Pas):
    """`Pas` lasu z planem Pustyni i własną siatką (u 2812…3790). Metody masek (pole, zajmij, wolne, min_pole,
    otwarcie_w) dziedziczone bez zmian; nadpisane tylko te, które w lesie mają wpisane liczby lasu."""
    KROK = 1.0

    def __init__(self, ziarno=15, plan=None):                    # noqa: super().__init__ celowo pominięte (stały plik lasu)
        self.P = P = plan or plan_pustyni.zbuduj()
        pas = P["pas"]
        self.pol = pas["szerokosc"] / 2.0
        self.kulisy = pas["kulisy"]
        self.u_od, self.u_do = float(pas["u_od"]), float(pas["u_do"])
        self.X0, self.Z0 = float(P["swiat"]["X0"]), float(P["swiat"]["Z0"])
        self.przegrody = {q["id"]: q for q in P["przegrody"]}
        self.przejscia = {t["id"]: t for t in P["przejscia"]}
        self.miejsca = {m["id"]: m for m in P["miejsca"]}
        self.znaki = {z["id"]: z for z in P["punkty_orientacyjne"]}
        self.strefy = P["strefy"]
        self.straznik = P["straznik"]
        r = random.Random(ziarno)
        for nazwa in ("teren", "sciezka", "woda", "punkty", "przegrody", "przejscia", "domy", "kulisy", "tlo", "detale",
                      "gory", "drobiazgi", "kojce", "mosty"):
            setattr(self, "rnd_" + nazwa, random.Random(r.randint(0, 10 ** 9)))
        self.us = np.arange(SIATKA_U[0] + 0.5, SIATKA_U[1], self.KROK)
        self.vs = np.arange(-SIATKA_V + 0.5, SIATKA_V, self.KROK)
        V, U = np.meshgrid(self.vs, self.us)
        self.U, self.V = U, V
        self.wezly = [tuple(w) for st in self.strefy for w in st["trasa"]] + [tuple(self.straznik["miejsce"])]
        d = np.full(U.shape, 1e9)
        for (wu, wv) in self.wezly:
            d = np.minimum(d, np.hypot(U - wu, V - wv))
        self.d_wezel = d
        dt = np.full(U.shape, 1e9)
        for st in self.strefy:
            dt = np.minimum(dt, geo.odl_lamana_np(U, V, st["trasa"] + [st["trasa"][0]]))
        self.d_trasa = dt
        ds = np.full(U.shape, 1e9)
        os_v = np.vectorize(v_sciezki)(self.us)
        for a, b in ODCINKI_SCIEZKI:
            m = (self.us >= a) & (self.us <= b)
            ds[m, :] = np.minimum(ds[m, :], np.abs(V[m, :] - os_v[m, None]) - SZER_SCIEZKI / 2.0)
        self.d_sciezka = ds
        self.zajete = np.zeros(U.shape, dtype=bool)
        # części Dżungli-pasa za jej bramą: zajęte (rzeczy losowe ich omijają; zasada „styk” pilnuje reszty)
        self.dzungla = czesci_dzungli()
        for mn, mx, _, _ in self.dzungla:
            u0, u1, v0, v1 = mn[0] - self.X0, mx[0] - self.X0, mn[2] - self.Z0, mx[2] - self.Z0
            if u1 < SIATKA_U[0]:
                continue
            self.zajmij((u0 + u1) / 2.0, (v0 + v1) / 2.0, max(0.6, math.hypot(u1 - u0, v1 - v0) / 2.0))

    def _ij(self, u, v):
        i = int((u - SIATKA_U[0]) / self.KROK)
        j = int((v + SIATKA_V) / self.KROK)
        return min(max(i, 0), len(self.us) - 1), min(max(j, 0), len(self.vs) - 1)

    def odcinek(self, u):
        if u < 940.0 + D:
            return "brama_dzungli"
        o = Pas.odcinek(self, u)
        return "gory" if o == "bagno" else o

    def w_wodzie(self, u, r=0.0):
        """Tafla przejścia (kanał, solanka w poprzek pasa) — rzeczy w polu gry nie stawiamy w taflach."""
        return any(a - 1.0 - r < u < b + 1.0 + r for a, b in ROWY)

    def miejsce_ok(self, u, v, r, wys, kolizja=False, sciezka_zapas=0.6, pole_gry=True, woda=False, otwarcia=True):
        """Jak `Pas.miejsce_ok` lasu, z granicami Pustyni."""
        if not (U_MIN + r <= u <= U_MAX - r) or abs(v) + r > V_MAX:
            return False
        if pole_gry and abs(v) + r > self.pol + 1.5:
            return False
        if wys > 1.4 and self.min_pole("d_wezel", u, v, r) < PLAC_R + 0.6:
            return False
        # plac walki r 12 zostaje PUSTY (skill budowanie-map: najwyżej płaskie wzory) — także niskie drobiazgi (kępki,
        # kwiatki, kamyki ≥ 0,5) stoją poza nim; płaskie łaty (kry, ślady wirów: wys < 0,5) mogą leżeć
        if wys >= 0.5 and self.min_pole("d_wezel", u, v, r) < PLAC_R + 0.3:
            return False
        if wys > 0.45 and self.min_pole("d_sciezka", u, v, r) < sciezka_zapas:
            return False
        if (kolizja or wys > 1.4) and self.min_pole("d_trasa", u, v, r) < 2.5:
            return False
        if otwarcia and wys > 0.45:
            t = self.otwarcie_w(u, v, r)
            if t is not None and wys > t["wys_w_otwarciu"]:
                return False
        if not woda and self.w_wodzie(u, r):
            return False
        return self.wolne(u, v, r)


class ZasadyPustyni(Zasady):
    """`Zasady` lasu-pasa (plac walki, otwarcia, pętle, przelot — bez zmian) + własne granice, Trakt i styk z Dżunglą."""

    def __init__(self, K):
        super().__init__(K)
        self.odcinki = [(K.X0 + a, K.X0 + b) for a, b in ODCINKI_SCIEZKI]
        self.dzungla = [(mn, mx) for mn, mx, _, _ in getattr(K, "dzungla", [])]
        self.u_styku = K.X0 + U_STYKU

    def naruszenia(self, c, grupa, tylko=None):
        chce = set(("granice", "plac", "sciezka", "otwarcie", "petla", "kamera", "dzungla") if tylko is None else tylko)
        mn, mx = aabb(c)
        if "granice" in chce:
            if mn[0] - self.X0 < U_MIN - 0.05 or mx[0] - self.X0 > U_MAX + 0.05 or abs(mn[2] - self.Z0) > V_GRANICA \
                    or abs(mx[2] - self.Z0) > V_GRANICA:
                return ["granice pasa"]
        reszta = tuple(t for t in ("plac", "otwarcie", "petla", "kamera") if t in chce)
        wyn = Zasady.naruszenia(self, c, grupa, tylko=reszta) if reszta else []
        if "dzungla" in chce and self.dzungla and mn[0] < self.u_styku and mx[1] > GRUNT_MAX + 1e-6 and c[13] < 0.98:
            for bmn, bmx in self.dzungla:
                if np.all(mn < bmx - 0.05) and np.all(bmn < mx - 0.05):
                    wyn.append("styk z Dżunglą-pasem")
                    break
        if "sciezka" not in chce or c[13] >= 0.98 or mx[1] <= GRUNT_MAX + 1e-6 or 0.0 < c[13] < 0.98:
            return wyn
        if "/BramaGor/" in grupa or c[14].startswith("Most ") or mx[1] < SCIEZKA_Y[0] or mn[1] > SCIEZKA_Y[1]:
            return wyn
        for a, b in self.odcinki:
            if mx[0] < a or mn[0] > b:
                continue
            Q = punkty(c)
            Q = Q[(Q[:, 1] >= SCIEZKA_Y[0]) & (Q[:, 1] <= SCIEZKA_Y[1]) & (Q[:, 0] >= a) & (Q[:, 0] <= b)]
            if not len(Q):
                continue
            os_ = np.array([v_sciezki(x - self.X0) for x in Q[:, 0]]) + self.Z0
            if np.any(np.abs(Q[:, 2] - os_) < SZER_SCIEZKI / 2.0 + SCIEZKA_ZAPAS):
                wyn.append("ścieżka (u ≈ %.0f)" % (float(np.median(Q[:, 0])) - self.X0))
                break
        return wyn
