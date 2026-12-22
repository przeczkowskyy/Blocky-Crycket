# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — kostury Maga, kraina GÓRY (Karol 21.12.2026: „Akcpetuje i wgrywamy. Robimy modele 3D i budujemy”;
opis zlecenia: ZLECENIE_GORY.md). Status: propozycja, przed wdrożeniem. Pięć kosturów wiernych ikonom.

Bryły (Siatka, tuba, powloka, walec, metal, smuga…) i skrypt Blendera z bronie_gladkie_gory_wojownik.py (GW)
i bronie_gladkie_gory_luki.py (GL) — wspólne pliki bez zmian; wpisy do katalogów bronie_gladkie_legendy (L) dopisuje
zarejestruj() w pamięci procesu.

    python -B swiat/postacie/bronie_gladkie_gory_kostury.py wszystko --tylko <id setu>    # GLB, kontrola w klipach, plansza
    python -B swiat/postacie/bronie_gladkie_gory_kostury.py pochylenie --tylko <id>       # pochylenia w łapie
    python -B swiat/postacie/bronie_gladkie_gory_kostury.py zestaw <id setu>              # plansza setu: ikony i modele

UKŁAD: (s, y, z) = układ ikony w studach = układ broni: s w prawo od drzewca (+X, strona tułowia kota), y wzdłuż drzewca
w górę, +Z ku patrzącemu na ikonę (przód kota); chwyt (0, 0, 0) w pięści. GW.Ikona zamienia piksele pola broni na (s, y),
Glowa — to samo z powiększoną głowicą. Kontrola liczy wszystkie klipy Maga oprócz `upadek` (broń wypada z łapy).
NOWE BRYŁY: bryla_pola (miękka bryła z pola odległości — chmura, tułów koguta; zlepione kule bez szwów), pokoloruj (tony
cięte po gładkich liniach na siatce, bez schodków i bez warstw), blacha (płyta z miękkim skosem, dowolny obrys), waz (rurka
po dowolnej krzywej), platek (pulchny płatek z rowkiem), kulka, wstazka (gruba wstążka z ogonem).
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_gory_luki as GL  # noqa: E402
from swiat.postacie import bronie_gladkie_gory_wojownik as GW  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402
from swiat.postacie import bronie_gladkie_unique as U  # noqa: E402

Siatka, norm, powloka, krzywa, czysc = GW.Siatka, GW.norm, GW.powloka, GL.krzywa, GL.czysc
KLIPY = ("idle", "chod", "atak", "czar", "wiwat", "kula_ognia", "lodowy_pocisk", "bariera", "unik", "trafienie")

SETY = {
    "gory_legenda_burza": {"zestaw": "Wyrocznia Burzy", "zestaw_en": "Stormcrown Oracle", "rzadkosc": "legenda", "poziom": 50,
                           "bron": "Berło-Piorunochron", "bron_en": "Lightning Rod", "pochylenie": (12.0, 12.0, -20.0, -30.0)},
    "gory_epik_orzel": {"zestaw": "Szaty Orła", "zestaw_en": "Galewing Robes", "rzadkosc": "epicki", "poziom": 48,
                        "bron": "Kostur Orła", "bron_en": "Galewing Staff", "pochylenie": (10.0, 12.0, 15.0, 15.0)},
    "gory_rzadki_zielarka": {"zestaw": "Zielarka Hal", "zestaw_en": "Alpine Herbalist", "rzadkosc": "rzadki", "poziom": 45,
                             "bron": "Kostur z Szarotką", "bron_en": "Edelweiss Staff", "pochylenie": (5.0, 12.0, -20.0, -10.0)},
    "gory_zwykly_pogodynka": {"zestaw": "Pogodynka", "zestaw_en": "Weather Wizard", "rzadkosc": "zwykly", "poziom": 43,
                              "bron": "Kostur-Wiatrowskaz", "bron_en": "Weathervane Staff", "pochylenie": (10.0, 11.0, 0.0, -50.0)},
    "gory_zwykly_kakao": {"zestaw": "Czarodziej Kakao", "zestaw_en": "Hot Cocoa Wizard", "rzadkosc": "zwykly", "poziom": 41,
                          "bron": "Patyk z Pianką", "bron_en": "Marshmallow Stick", "pochylenie": (10.0, 8.0, 15.0, 0.0)},
}
BRONIE = {}


def bron(id_):
    def d(f):
        BRONIE[id_] = f
        return f
    return d


# =========================================================================== układ ikony
class Glowa(GW.Ikona):
    """Ikona, w której wszystko powyżej piksela d0 (droga wzdłuż drzewca) jest powiększone g razy — głowica grubsza od drzewca."""

    def __init__(self, dol, gora, K, y0, d0=1e9, g=1.0):
        super().__init__(dol, gora, K, y0)
        self.d0, self.g = d0, g

    def ds(self, d, s):
        """(droga wzdłuż drzewca, odchyłka w prawo) w pikselach → (s, y) w studach."""
        if d > self.d0:
            return s * self.K * self.g, (self.d0 - self.y0 + (d - self.d0) * self.g) * self.K
        return s * self.K, (d - self.y0) * self.K

    def __call__(self, x, y):
        v = np.array([x - self.o[0], self.o[1] - y])
        return self.ds(float(v @ self.d), float(v @ self.p))

    def lista(self, P):
        return np.array([self(*q) for q in P])


# =========================================================================== miękka bryła z pola odległości
def laczenie(a, b, k):
    """Gładka suma dwóch pól (k = szerokość przejścia w studach)."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def pole_elipsoid(lista, k=0.05):
    """Pole sumy elipsoid [(środek, półosie), …] z miękkim przejściem k."""
    def f(P):
        w = None
        for c, r in lista:
            r = np.broadcast_to(np.asarray(r, float), (3,))
            q = (P - np.asarray(c, float)) / r
            d = np.linalg.norm(q, axis=-1)
            g = np.linalg.norm(q / r, axis=-1)
            e = np.where(g > 1e-9, d * (d - 1.0) / np.maximum(g, 1e-9), -float(r.min()))
            w = e if w is None else laczenie(w, e, k)
        return w
    return f


def _gradient(f, V, h=1e-3):
    g = np.stack([f(V + d) - f(V - d) for d in np.eye(3) * h], -1)
    return g / np.maximum(1e-9, np.linalg.norm(g, axis=-1))[:, None]


def bryla_pola(f, lo, hi, kom, wygladz=4):
    """Siatka czworokątów na powierzchni f = 0 (f < 0 w środku) w pudełku lo–hi, oczko kom: jeden wierzchołek na przeciętą
    komórkę, potem wygładzanie i dociąganie do powierzchni — równe, miękkie ściany bez szwów między kulami."""
    lo, hi = np.asarray(lo, float) - kom, np.asarray(hi, float) + kom
    n = np.ceil((hi - lo) / kom).astype(int) + 1
    os_ = [lo[i] + kom * np.arange(n[i]) for i in range(3)]
    G = f(np.stack(np.meshgrid(*os_, indexing="ij"), -1))
    w = G < 0
    nr, V = {}, []
    for i, j, k in np.argwhere(np.ones(n - 1, bool)):
        c = w[i:i + 2, j:j + 2, k:k + 2]
        if c.all() or not c.any():
            continue
        g = G[i:i + 2, j:j + 2, k:k + 2]
        pk = []
        for a in range(3):
            for u in (0, 1):
                for v in (0, 1):
                    p = [u, v]
                    p.insert(a, 0)
                    q = list(p)
                    q[a] = 1
                    g0, g1 = g[tuple(p)], g[tuple(q)]
                    if (g0 < 0) != (g1 < 0):
                        t = np.array(p, float)
                        t[a] = g0 / (g0 - g1)
                        pk.append(t)
        nr[(i, j, k)] = len(V)
        V.append(lo + kom * (np.array([i, j, k]) + np.mean(pk, 0)))
    F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        d = np.diff(w.astype(int), axis=a)
        for ijk in np.argwhere(d != 0):
            q = []
            for u, v in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                e = list(ijk)
                e[b] += u
                e[c] += v
                q.append(nr[tuple(e)])
            F.append(q if d[tuple(ijk)] > 0 else q[::-1])
    V = np.array(V)
    sas = [set() for _ in V]
    for q in F:
        for a, b in zip(q, q[1:] + q[:1]):
            sas[a].add(b)
            sas[b].add(a)
    sas = [np.array(sorted(s)) for s in sas]
    for krok in range(wygladz + 1):
        if krok:
            V = 0.4 * V + 0.6 * np.array([V[s].mean(0) for s in sas])
        for _ in range(3):
            V = V - _gradient(f, V) * f(V)[:, None]
    m = Siatka()
    m.V = V.tolist()
    V = np.asarray(m.V)
    zn = sum(float(V[q[0]] @ np.cross(V[q[k]], V[q[k + 1]])) for q in F for k in (1, 2))
    m.F = [q if zn > 0 else q[::-1] for q in F]
    m.T = ["baza"] * len(F)
    return m


def normalne(m):
    """Wygładzone normalne wierzchołków (ważone polem ścian)."""
    V = np.asarray(m.V, float)
    N = np.zeros_like(V)
    for f in m.F:
        for k in range(1, len(f) - 1):
            n = np.cross(V[f[k]] - V[f[0]], V[f[k + 1]] - V[f[0]])
            for i in (f[0], f[k], f[k + 1]):
                N[i] += n
    return N / np.maximum(1e-12, np.linalg.norm(N, axis=1))[:, None]


def pokoloruj(m, pola, tylko=None, chwyt=0.22, gdzie=None):
    """Tony na gotowej siatce po gładkich liniach: pola = [(ton, g(V, N) → wartość na wierzchołek), …]; tam, gdzie g > 0, ton
    się zmienia, a ściany przecięte linią g = 0 są dzielone (wspólne wierzchołki — cieniowanie zostaje gładkie, żadnych
    warstw). Wierzchołek bliżej linii niż `chwyt` krawędzi uchodzi za leżący na niej (bez igiełek). tylko = zbiór tonów,
    które wolno zmieniać; gdzie(środek ściany) → bool ogranicza cięcie do okolicy; ton None = samo cięcie bez zmiany koloru."""
    for ton, g in pola:
        N = normalne(m)
        W = np.asarray(g(np.asarray(m.V, float), N), float).copy()
        for f in m.F:                                            # przyciąganie wierzchołków do linii
            for a, b in zip(f, f[1:] + f[:1]):
                if W[a] * W[b] < 0:
                    t = W[a] / (W[a] - W[b])
                    if t < chwyt:
                        W[a] = 0.0
                    elif t > 1 - chwyt:
                        W[b] = 0.0
        kr = {}

        def srodek(a, b):
            k = (min(a, b), max(a, b))
            if k not in kr:
                t = W[a] / (W[a] - W[b])
                kr[k] = m.w(np.asarray(m.V[a]) + (np.asarray(m.V[b]) - np.asarray(m.V[a])) * t)
            return kr[k]
        F, T = [], []
        for f, t0 in zip(m.F, m.T):
            zn = [0 if W[i] == 0 else (1 if W[i] > 0 else -1) for i in f]
            if gdzie is not None and not gdzie(np.mean([m.V[i] for i in f], axis=0)):
                F.append(f)
                T.append(t0)
                continue
            nowy = t0 if ton is None else ton
            if (tylko and t0 not in tylko) or min(zn) >= 0 or max(zn) <= 0:
                F.append(f)
                T.append(nowy if (max(zn) > 0 and min(zn) >= 0 and not (tylko and t0 not in tylko)) else t0)
                continue
            for s in (1, -1):                                    # część po stronie s (wielokąt wypukły)
                q = []
                for k in range(len(f)):
                    a, b = f[k], f[(k + 1) % len(f)]
                    za, zb = zn[k], zn[(k + 1) % len(f)]
                    if za * s >= 0:
                        q.append(a)
                    if za * zb < 0:
                        q.append(srodek(a, b))
                if len(q) >= 3:
                    F.append(q)
                    T.append(nowy if s > 0 else t0)
        m.F, m.T = F, T
    return m


def owal(m, ton, c, strona, a, b, kat=0.0, promienie=4, zasieg=1.35):
    """Gładki owalny błysk na powierzchni bryły: środek c = (x, y), strona = +1 przód / −1 tył, półosie a, b (studa), obrót kat °.
    Ściany w okolicy (środek do `zasieg` półosi; mały owal na dużych ścianach potrzebuje więcej) są najpierw przecięte promieniami,
    więc brzeg owalu ma dość wierzchołków."""
    w = math.radians(kat)
    R = np.array([[math.cos(w), math.sin(w)], [-math.sin(w), math.cos(w)]])

    def uv(V):
        return (np.atleast_2d(V)[:, :2] - np.asarray(c)) @ R.T / np.array([a, b])

    def blisko(p):
        return p[2] * strona > 0.01 and float(np.linalg.norm(uv(p)[0])) < zasieg
    for k in range(promienie):
        f = math.pi * k / promienie
        pokoloruj(m, [(None, lambda V, N, f=f: uv(V) @ np.array([-math.sin(f), math.cos(f)]))], chwyt=0.12, gdzie=blisko)
    return pokoloruj(m, [(ton, lambda V, N: np.where(V[:, 2] * strona > 0.0, 1.0 - np.linalg.norm(uv(V), axis=1), -1.0))], chwyt=0.04, gdzie=blisko)


def pasy(t6):
    """ton(i, j) drzewca z 12 kolumn: sześć pasów od lewej krawędzi do prawej, tak samo z przodu i z tyłu."""
    return lambda i, j: t6[(j + 4) % 6]


def wytnij_ton(m, ton):
    """Wyjmuje ściany o danym tonie do osobnej Siatki (część świecąca)."""
    n = Siatka()
    n.V = [list(v) for v in m.V]
    para = list(zip(m.F, m.T))
    n.F, n.T = [f for f, t in para if t == ton], [t for _f, t in para if t == ton]
    m.F, m.T = [f for f, t in para if t != ton], [t for _f, t in para if t != ton]
    return n


# =========================================================================== płyty, rurki, listki, wstążki
def blacha(kontur, z0, z1, faza, ton_lica, ton_kraw, skos=None, przod=True, tyl=True, m=None):
    """Płyta o dowolnym obrysie [(x, y), …] od z0 do z1 z miękkim skosem przy licach. ton_kraw(n) — ton skosu i boku z normalnej
    krawędzi (nx, ny); przod/tyl = czy dać lico (False: strona zatopiona w innej bryle). Lico ma własny ton (np. świecący)."""
    O = np.asarray(kontur, float)
    if GW._pole2(O) < 0:
        O = O[::-1]
    W = GW.odsun(O, faza)
    skos = faza * 0.8 if skos is None else skos
    m = m or Siatka()
    n = len(O)
    war = [(W, z0), (O, z0 + skos)] if tyl else [(O, z0)]
    war += [(O, z1 - skos), (W, z1)] if przod else [(O, z1)]
    R = [[m.w((p[0], p[1], z)) for p in Q] for Q, z in war]
    e = np.roll(O, -1, 0) - O
    nn = np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(e, axis=1))[:, None]
    for i in range(len(R) - 1):
        bok = (i == 1) if tyl else (i == 0)
        nz = 0.0 if bok else (-1.0 if tyl and i == 0 else 1.0)
        for j in range(n):
            j2 = (j + 1) % n
            m.s((R[i][j], R[i][j2], R[i + 1][j2], R[i + 1][j]), ton_kraw(nn[j], bok), (nn[j][0], nn[j][1], nz))
    if przod:
        GW.lico(m, [[(v, tuple(p)) for v, p in zip(R[-1], W)]], ton_lica, (0, 0, 1))
    if tyl:
        GW.lico(m, [[(v, tuple(p)) for v, p in zip(R[0], W)]], ton_lica, (0, 0, -1))
    return m


def waz(C, E, r, K, ton, r2=None, **kw):
    """Rurka po dowolnej krzywej w przestrzeni: C punkty, E wektory „na zewnątrz” (kolumna 0 patrzy w tę stronę), r promienie
    (r2 = w poprzek), K ścian; ton(i odcinka, j kolumny)."""
    C, E = np.asarray(C, float), np.asarray(E, float)
    T = np.vstack([C[1] - C[0], C[2:] - C[:-2], C[-1] - C[-2]])
    r = np.broadcast_to(np.asarray(r, float), (len(C),))
    r2 = r if r2 is None else np.broadcast_to(np.asarray(r2, float), (len(C),))
    pier = []
    for c, t, e, a, b in zip(C, T, np.broadcast_to(E, C.shape), r, r2):
        t = norm(t)
        e = norm(e - t * float(e @ t))
        w = np.cross(t, e)
        pier.append([c - C[0] + e * a * math.cos(2 * math.pi * k / K) + w * b * math.sin(2 * math.pi * k / K) for k in range(K)])
    czub = kw.pop("czubki", (None, None))
    czub = tuple(None if q is None else np.asarray(q, float) - C[0] for q in czub)
    return GL.dolacz(Siatka(), powloka(pier, ton, czubki=czub, **kw), C[0])


def wstazka(P, szer, bok, grub, ton, ton_c, ton_j=None, wciecie=0.07, wyp=0.45):
    """Gruba wstążka: środki P (3D), półszerokości szer, kierunek szerokości `bok` (jeden albo na punkt), półgrubość grub; lico
    lekko wypukłe (trzy pasy: jasny brzeg, środek, cień), koniec w jaskółczy ogon."""
    Q = np.asarray(P, float)
    n = len(Q)
    B_ = np.broadcast_to(np.asarray(bok, float), (n, 3))
    szer = np.broadcast_to(np.asarray(szer, float), (n,))
    m = Siatka()
    R = []
    for i in range(n):
        t = norm(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)])
        b = norm(B_[i] - t * float(B_[i] @ t))
        nn = np.cross(t, b)
        kon = i == n - 1
        r = []
        for zn in (1, -1):
            for u in (-1.0, -0.38, 0.38, 1.0):
                g = grub * (wyp if abs(u) == 1.0 else 1.0) * zn
                d = 0.0 if not kon or abs(u) == 1.0 else -wciecie
                r.append(m.w(Q[i] + b * szer[i] * u + nn * g + t * d))
        R.append((r, b, nn, t))
    for (a, b0, n0, _t), (c, _b, _n, _u) in zip(R[:-1], R[1:]):
        for k, t in enumerate((ton_j or ton, ton, ton_c)):
            m.s((a[k], a[k + 1], c[k + 1], c[k]), t, n0)
            m.s((a[4 + k], a[5 + k], c[5 + k], c[4 + k]), t, -n0)
        m.s((a[0], a[4], c[4], c[0]), ton_j or ton, -b0)
        m.s((a[3], a[7], c[7], c[3]), ton_c, b0)
    for (r, _b, _n, t), zn in ((R[0], -1.0), (R[-1], 1.0)):
        for k in range(3):
            m.s((r[k], r[k + 1], r[5 + k], r[4 + k]), ton_c, t * zn)
    return m


def drzewce(y0, y1, r, tony, kol=12, dol=True, x_y=None, sloje=None, ile=6, r_dol=None):
    """Proste drzewce z pasami koloru na kolumnach (jak na ikonie: blask z lewej, cień z prawej), zaokrąglony dół; sloje jak
    w GW.ton_slojow. r_dol = promień na dole (domyślnie r)."""
    r_dol = r if r_dol is None else r_dol
    dr = GW.OsObrotu((0, 0, 0), (0, 1, 0), (0, 0, 1), [(-3.0, 0.1), (3.0, 0.1)])
    pr = []
    if dol:
        pr += [(y0, r_dol * 0.55), (y0 + r_dol * 0.22, r_dol * 0.88), (y0 + r_dol * 0.6, r_dol)]
        p0 = y0 + r_dol * 0.6
    else:
        p0 = y0
        pr.append((y0, r_dol))
    k0 = len(pr) - 1
    pr += [(p0 + (y1 - p0) * i / ile, r_dol + (r - r_dol) * i / ile) for i in range(1, ile + 1)]
    m = GW.walec(dr, [360.0 * (j + 0.5) / kol for j in range(kol)], pr, lambda i, j: tony(i - k0, j), (True, False))
    return m


# =========================================================================== WYROCZNIA BURZY (legenda): Berło-Piorunochron
PIORUN, PIORUN2 = "FFDC3C", "FFF6B0"
BLYSK_PX = [(611, 198), (646, 219), (606, 246), (633, 267), (549, 305), (586, 263), (559, 246)]


@bron("gory_legenda_burza")
def piorunochron():
    """Berło-Piorunochron: fioletowe drzewce opleciona złotym drutem, złota lira na pierścieniu, na niej miękka chmura burzowa
    z jednej bryły (cień od spodu i błyski jako pola cięte po powierzchni), z przodu i z tyłu gruba błyskawica, nad chmurą
    dwa ostrza-pioruny na przedłużeniu ramion liry. Świecą lica błyskawic i ostrzy (Swiec_Pioruny); złoty skos zostaje."""
    ik = Glowa((160, 822), (486, 398), 0.0034, 252, 535, 1.14)
    KG = ik.K * ik.g
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(czysc(m).czesc(nazwa, **kw))

    def y(d):
        return ik.ds(d, 0)[1]
    # --- drzewce: pasy jak na ikonie (blask z lewej, dwa odcienie, cień z prawej)
    r = 0.074
    dod(drzewce(y(0), y(528), r, pasy(("fio", "fio_j", "fio", "fio", "fio_c", "fio_cc"))), "drzewce")

    # --- drut: półtora zwoju z ikony; skrajne prawe punkty na drodze 465 i 211, koniec odstaje
    kt = [(530, 20, 0.45), (505, 32, 0.8), (465, 90, 1.0), (401, 180, 1.0), (338, 270, 1.0), (275, 360, 0.86), (211, 450, 1.0), (165, 540, 1.0),
          (120, 630, 1.0), (84, 718, 1.05), (56, 780, 1.35)]        # (droga px, kąt °: 0 = przód, 90 = prawo; ułamek promienia)
    d_, a_, u_ = [np.array(v, float) for v in zip(*kt)]
    t = np.linspace(20, 780, 40)
    dd = np.interp(t, a_, d_)
    dd = np.r_[dd[0], (dd[:-2] + 2 * dd[1:-1] + dd[2:]) / 4, dd[-1]]
    ra = 0.128 * np.interp(t, a_, u_)
    E = np.stack([np.sin(np.radians(t)), np.zeros_like(t), np.cos(np.radians(t))], 1)
    C = E * ra[:, None] + np.stack([np.zeros_like(t), [y(v) for v in dd], np.zeros_like(t)], 1)
    rr = np.full(len(t), 0.0285)
    rr[-2:] = (0.027, 0.018)
    dod(waz(C, E, rr, 6, lambda i, j: ("zl_j", "zl_jj", "zl_j", "zl_c", "zl_c", "zl")[j]), "drut")

    # --- pierścień: gruba obręcz, lekko przechylona jak na ikonie
    p0 = np.array([0.0, y(535), 0.0])
    ob = GW.OsObrotu(p0, (0.10, 1.0, 0.0), (0, 0, 1), [(-0.2, 0.1), (0.2, 0.1)])
    n = 16
    me = GW.metal("zl", "zl_j", "zl_c", "zl_jj", n, 25)
    pr = [(-0.058, 0.066), (-0.050, 0.100), (-0.022, 0.121), (0.022, 0.121), (0.050, 0.100), (0.058, 0.066)]
    dod(GW.walec(ob, [360.0 * j / n for j in range(n)], pr, lambda i, j: ("zl_cc", "zl_c", None, None, "zl_c")[i] or (me(j) if i == 2 else ("zl_j" if j % 8 < 4 else "zl"))),
        "pierscien")

    # --- lira: szyjka i ramiona (d, s, półszerokość, półgrubość z) w pikselach głowicy, od lewego końca przez dół do prawego
    TOR = [(722, -76, 13, 14), (700, -80, 15, 16), (672, -80, 17, 18), (642, -72, 18, 19), (614, -54, 19, 20), (597, -28, 20, 21), (591, 0, 21, 21),
           (597, 28, 20, 21), (614, 54, 19, 20), (642, 72, 18, 19), (672, 80, 17, 18), (700, 80, 15, 16), (722, 76, 13, 14)]
    Q, _u = krzywa([np.r_[ik.ds(d, s), a * KG, b * KG] for d, s, a, b in TOR], [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1])
    kat = [0, 30, 58, 108, 142, 180, 218, 252, 302, 330]         # 0° = na zewnątrz liry, 90° = przód
    LIRA = ("zl_c", "zl_c", "zl", "zl_jj", "zl_j", "zl_j", "zl_jj", "zl", "zl_c", "zl_c")

    def ton_l(i, j):
        k = min(i, len(Q) - 2 - i)
        if j in (3, 6):                                          # blask wzdłuż ramienia: listek ze szpicami
            w = GW.polysk(k, 2, 8, "zl_jj", "zl_j")
            return w if not isinstance(w, tuple) else ((w[0], w[2], w[1]) if i > len(Q) // 2 else w)
        return LIRA[j]
    dod(GW.tuba(Q[:, :2], Q[:, 2], Q[:, 3], kat, ton_l, n=2.3), "lira")
    pier = []
    for d, a, b in ((537, 17, 17), (548, 18, 18), (562, 21, 19), (576, 30, 20), (590, 46, 19)):
        yy = ik.ds(d, 0)[1]
        pier.append([(a * KG * math.copysign(abs(math.cos(w)) ** 0.85, math.cos(w)), yy, b * KG * math.copysign(abs(math.sin(w)) ** 0.85, math.sin(w)))
                     for w in (2 * math.pi * (j + 0.5) / 12 for j in range(12))])
    dod(powloka(pier, lambda i, j: ("zl_c", "zl", "zl", "zl", "zl_j", "zl_j", "zl_j", "zl_j", "zl", "zl", "zl", "zl_c")[j]), "szyjka")

    # --- chmura: jedna miękka bryła z kul (d, s, z, promień w pikselach głowicy)
    KULE = [(732, -128, 0, 35), (766, -72, 0, 53), (728, -66, 22, 37), (730, -62, -24, 37), (806, -2, 0, 54), (752, -4, 30, 46), (756, 2, -30, 46),
            (778, 68, 0, 43), (734, 54, 22, 37), (732, 48, -24, 38), (744, 122, 0, 31)]
    pole = pole_elipsoid([((*ik.ds(d, s), z * KG), q * KG) for d, s, z, q in KULE], 0.030)
    a, b = ik.ds(688, -165), ik.ds(862, 155)
    m = bryla_pola(pole, (a[0], a[1], -0.32), (b[0], b[1], 0.32), 0.057, wygladz=3)
    sw = norm((-0.38, 0.88, 0.0))                                # światło z góry z lewej; przód i tył tak samo

    pokoloruj(m, [("ch_c", lambda V, N: -(N @ sw) - 0.24 - 1.6 * np.maximum(0.0, V[:, 1] - y(752))), ("ch_j", lambda V, N: (N @ sw) - 0.52 + 0.25 * (V[:, 1] - y(770)))], chwyt=0.15)
    for z in (1, -1):
        for d, s_, a, b, k in ((793, -78, 19, 8.5, 22), (832, -14, 20, 8.5, 8), (795, 84, 7.5, 11, 25)):
            owal(m, "ch_jj", ik.ds(d, s_), z, a * KG, b * KG, k)
    dod(m, "chmura")

    # --- błyskawica z przodu i z tyłu (obrys z ikony), ostrza nad chmurą; lica świecą
    def ton_b(nn, bok):
        k = float(nn @ np.array([-0.55, 0.83]))
        return ("zl_b" if not bok else "zl_j") if k > 0.15 else ("zl_o" if k < -0.3 or bok else "zl")
    lica = []
    ob_b = ik.lista(BLYSK_PX)
    sr = np.array(ik(604, 246))
    ob_b = sr + (ob_b - sr) * 1.16
    for zn in (1, -1):
        lica.append((blacha(ob_b, 0.180, 0.315, 0.021, "neon", ton_b, skos=0.022), zn))
    for kon in ([(596, 146), (602, 124), (608, 135), (625, 113), (619, 98), (680, 56), (640, 122), (625, 146)],
                [(692, 226), (697, 205), (708, 190), (756, 114), (742, 194), (725, 198), (715, 226)]):
        O = ik.lista(kon)
        m = blacha(O, -0.060, 0.060, 0.0165, "neon", ton_b, skos=0.026)
        for v in m.V:                                            # ostrze cieńsze ku czubkowi
            v[2] *= float(np.interp(v[1], [y(830), y(915)], [1.0, 0.42]))
        lica.append((m, 1))
    sw_ = []
    for k, (m, zn) in enumerate(lica):
        if zn < 0:
            for v in m.V:                                        # tył: odbicie, więc tylna błyskawica chowa się za przednią
                v[2] = -v[2]
            for f in m.F:
                f.reverse()
        czysc(m)
        neo = wytnij_ton(m, "neon")
        cz.append(m.czesc("blyskawica %d" % k, ostre=25))
        sw_.append(czysc(neo).czesc("lico %d" % k, ostre=25))
    cz += L.swiec(sw_, "Swiec_Pioruny")

    paleta = {"fio": "4D3070", "fio_j": "8A63B4", "fio_c": "3A2355", "fio_cc": "2A1840", "zl": "F6B038", "zl_j": "FBC458", "zl_jj": "FFF3B4", "zl_c": "D98B45",
              "zl_cc": "8A4F2C", "zl_b": "FFF4B0", "zl_o": "E0893F", "ch": "6E5ABA", "baza": "6E5ABA", "ch_j": "8A78D0", "ch_jj": "D4CCFF", "ch_c": "4E3A90",
              "neon": PIORUN}
    c = ik.ds(765, 0)
    g1, g2 = ik(675, 62), ik(752, 121)
    ef = L.efekty_wzor(
        "gory_legenda_burza", "Berło-Piorunochron", SETY["gory_legenda_burza"]["zestaw"], "mag", PIORUN, "BFD0FF", "aura,opad,puls,luki,krytyk",
        {"Efekt_Orbita": L.zaczep((c[0], c[1], 0.0), (0, 0, 0), "środek chmury; rozbłysk pioruna przy krytyku"),
         "Efekt_Iskry": L.zaczep((0.0, y(712), 0.0), (0, 0, 0), "spód chmury: krople deszczu i złote iskry spadają do liry (aura, opad)"),
         "Efekt_Luk0": L.zaczep((g1[0], g1[1], 0.0), (0, 0, 0), "łuk 1: czubek lewego ostrza"),
         "Efekt_Luk1": L.zaczep((g2[0], g2[1], 0.0), (0, 0, 0), "łuk 1: czubek prawego ostrza"),
         "Efekt_Luk2": L.zaczep((*ik(560, 296), 0.24), (0, 0, 0), "łuk 2: czubek błyskawicy"),
         "Efekt_Luk3": L.zaczep((0.0, y(612), 0.05), (0, 0, 0), "łuk 2: dno liry"),
         "Efekt_Smuga0": L.zaczep((0.0, y(540), 0.0), (0, 0, 0), "dół smugi: pierścień (zapas)"),
         "Efekt_Smuga1": L.zaczep((0.0, y(915), 0.0), (0, 0, 0), "góra smugi: nad ostrzami (zapas)")},
        {"Swiec_Pioruny": {"neon": PIORUN, "puls": 0.6, "migotanie": 0.35}}, 0.6)
    return opis_kostura("gory_legenda_burza", paleta, cz, 4300, {"Swiec_Pioruny": {"budzet": 200, "neon": PIORUN}}, ef, kat=37.6)


# =========================================================================== SZATY ORŁA (epicki): Kostur Orła
WIR = "3FE4F7"


def drewno(t6, sloje):
    """ton(i, j) drzewca: pasy t6 (jak pasy()) i ciemne słoje {kolumna: (pierwszy, ostatni odcinek, ton)} ze szpicem na końcach."""
    def f(i, j):
        baza = t6[(j + 4) % 6]
        if j in sloje:
            a, b, ton = sloje[j]
            if i == a:
                return ("/", baza, ton)
            if i == b:
                return ("\\", ton, baza)
            if a < i < b:
                return ton
        return baza
    return f


def odbij(m):
    """Lustro w osi drzewca: (s, y, z) → (−s, y, z)."""
    for v in m.V:
        v[0] = -v[0]
    for f in m.F:
        f.reverse()
    return m


@bron("gory_epik_orzel")
def kostur_orla():
    """Kostur Orła: półksiężyc z dwóch skrzydeł (gruba kość skrzydła z turkusowym brzegiem i po pięć piór: trzy duże z lodowymi
    końcami, dwa małe), pióra zachodzą na siebie i odchylają się do tyłu. W środku unosi się dysk wiatru: ciemny krążek z wypukłą
    spiralą po obu stronach (Swiec_Wir — jedyne świecenie). Szara obejma, czerwona wstążka z dwoma ogonami, brązowe drzewce."""
    ik = Glowa((128, 817), (527, 317), 0.0037, 256, 500, 0.98)
    KG = ik.K * ik.g
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(czysc(m).czesc(nazwa, **kw))

    def y(d):
        return ik.ds(d, 0)[1]
    dod(drzewce(y(0), y(503), 0.078, drewno(("dr", "dr_j", "dr", "dr", "dr_c", "dr_c"),
                                            {11: (2, 4, "dr_cc"), 1: (4, 6, "dr_cc"), 5: (2, 4, "dr_cc"), 7: (4, 6, "dr_cc")}), ile=8), "drzewce")

    # --- skrzydło lewe (z ikony), prawe = lustro
    def wygiecie(m):                                             # końce skrzydeł odchylone do tyłu
        for v in m.V:
            v[2] -= 0.20 * max(0.0, abs(v[0]) - 0.22) ** 1.5
        return m
    PIORA = [([(448, 236, 18), (433, 187, 28), (423, 146, 32), (419, 106, 26), (423, 80, 14)], (427, 54), 0.024, (0.58, 0.12)),
             ([(442, 240, 18), (406, 216, 33), (374, 189, 34), (355, 161, 24), (350, 143, 12)], (351, 126), 0.0, (0.58, 0.12)),
             ([(428, 294, 18), (396, 280, 31), (369, 267, 30), (347, 252, 20), (337, 240, 10)], (329, 227), -0.024, (0.60, 0.13)),
             ([(426, 336, 16), (398, 331, 25), (375, 327, 19)], (352, 322), 0.010, None),
             ([(432, 384, 14), (410, 372, 19), (398, 366, 13)], (385, 360), -0.014, None)]
    kat = [0, 48, 90, 132, 180, 228, 270, 312]
    PT = ("pi_j", "pi", "pi", "pi_c", "pi_c", "pi", "pi", "pi_j")

    def pioro(st, czub, z0, konc):
        W, _u = krzywa([np.r_[ik(x, y_), w * KG] for x, y_, w in st], 2 if konc else 1)
        t = np.linspace(0, 1, len(W))
        gr = np.interp(t, [0, 0.35, 0.8, 1], [0.050, 0.052, 0.036, 0.020]) * (1.0 if konc else 0.85)
        c = np.array(ik(*czub))
        m = GW.tuba(W[:, :2], W[:, 2], gr, kat, lambda i, j: PT[j], z=z0, n=1.75, czubki=(None, (c[0], c[1], z0)))
        if konc:
            os_, dl = norm(c - W[len(W) // 2, :2]), float(np.linalg.norm(c - W[0, :2]))
            bok = np.array([-os_[1], os_[0]])
            p0 = W[0, :2] + (c - W[0, :2]) * konc[0]

            def g(V, N):
                q = V[:, :2] - p0
                return q @ os_ - konc[1] * dl * (np.abs(q @ bok) / (W[:, 2].max()) * 1.6 - 0.8)
            for a, b in (("pi_j", "ti_j"), ("pi", "ti"), ("pi_c", "ti_c")):
                pokoloruj(m, [(b, g)], tylko=(a,), chwyt=0.08)
        return wygiecie(m)
    KOSC = [(462, 414, 23), (440, 394, 22), (423, 367, 21), (413, 334, 21), (412, 300, 22), (423, 264, 24), (444, 232, 25), (460, 203, 21), (464, 178, 13)]
    W, _u = krzywa([np.r_[ik(x, y_), w * KG] for x, y_, w in KOSC], 2)
    kk = [0, 24, 58, 90, 122, 156, 180, 204, 238, 270, 302, 336]    # 0° = ku dyskowi
    KT = ("ki_t", "ki_j", "ki", "ki", "ki_c", "ki_cc")
    kosc = GW.tuba(W[:, :2], W[:, 2], np.interp(np.linspace(0, 1, len(W)), [0, 0.6, 1], [0.085, 0.080, 0.045]), kk,
                   lambda i, j: KT[j] if j < 6 else KT[11 - j], n=2.3, czubki=(None, (*ik(464, 158), 0.0)))
    bryly = [("pioro %d" % k, pioro(*q)) for k, q in enumerate(PIORA)] + [("kosc", wygiecie(kosc))]
    for nazwa, m in bryly:
        l2 = Siatka()
        l2.V, l2.F, l2.T = [list(v) for v in m.V], [list(f) for f in m.F], list(m.T)
        dod(m, nazwa + " L")
        dod(odbij(l2), nazwa + " P")

    # --- obejma na środku półksiężyca
    c0 = np.array([0.0, y(640)])
    Q = [c0 + 0.1 * 0 + np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]) * 111 * KG for a in (-23, -20, -10, 0, 10, 20, 23)]
    OT = ("ob_j", "ob_j", "ob", "ob_c", "ob_cc", "ob_cc", "ob_c", "ob", "ob_j", "ob_j")
    dod(GW.tuba(Q, np.array([24, 28, 30, 30, 30, 28, 24]) * KG, [0.090, 0.104, 0.110, 0.110, 0.110, 0.104, 0.090], [180 + 18 + 36 * j for j in range(10)],
                lambda i, j: OT[j], n=2.6), "obejma")

    # --- wstążka: pulchny węzeł z trzech zwojów i dwa ogony
    dod(GL.zwoje(0.112, [(y(452), 0.004), (y(468), 0.026), (y(487), -0.024), (y(512), 0.0)], ("cz_j", "cz", "cz_c", "cz_cc"), pulch=0.022, rowek=0.006), "wezel")
    for nazwa, P, sz, bok in (
            ("ogon 1", [(0.070, y(462), 0.060), (0.125, y(436), 0.105), (0.170, y(400), 0.125), (0.185, y(362), 0.115), (0.170, y(326), 0.115), (0.140, y(296), 0.135)],
             [0.045, 0.062, 0.072, 0.078, 0.082, 0.086], (0.86, 0.22, -0.45)),
            ("ogon 2", [(0.090, y(468), 0.000), (0.165, y(450), 0.010), (0.235, y(422), 0.030), (0.280, y(388), 0.030), (0.295, y(352), 0.050)],
             [0.045, 0.060, 0.070, 0.076, 0.080], (0.62, 0.40, -0.68))):
        dod(wstazka(P, sz, bok, 0.016, "cz", "cz_c", "cz_j", wciecie=-0.02), nazwa, ostre=60)

    # --- dysk wiatru
    os_d = GW.OsObrotu((0.0, y(640), 0.0), (0, 0, 1), (0, 1, 0), [(-0.2, 0.1), (0.2, 0.1)])
    n = 28
    zd = 0.050
    pr = [(-zd, 64 * KG), (-zd - 0.012, 69 * KG), (-0.026, 75 * KG), (0.026, 75 * KG), (zd + 0.012, 69 * KG), (zd, 64 * KG)]
    dod(GW.walec(os_d, [360.0 * j / n for j in range(n)], pr, lambda i, j: ("dy", "dy_j", "dy", "dy_j", "dy")[i], (True, True)), "dysk")
    SP = [(4, 62, 3), (30, 60, 6.5), (60, 57.5, 9.5), (90, 55, 11), (180, 52, 12), (270, 48.5, 12), (330, 45, 12), (375, 39.5, 12), (420, 30.5, 11), (450, 25, 9.6),
          (540, 19.5, 9.6), (610, 15.5, 9.8), (670, 9.5, 9.5), (720, 3.5, 8.0)]
    fi, rr, hw = [np.array(v, float) for v in zip(*SP)]
    t = np.r_[4, 16, np.arange(30, 700, 19.0), 706, 720]
    pts = []
    for f in t:
        r = float(np.interp(f, fi, rr))
        a = math.radians(-90 - f)
        pts.append(ik(527 + r * math.cos(a), 317 - r * math.sin(a)))
    hw = np.interp(t, fi, hw) * KG
    hh = np.minimum(0.034, hw * 0.9)
    sw_ = []
    for zn in (1, -1):
        m = GW.garb(Siatka(), pts, hw, hh, zd - 0.004, lambda i, j: "neon", K=4, P3=lambda a, b, z: (a, b, z), n=3.2)
        if zn < 0:
            for v in m.V:
                v[2] = -v[2]
            for f in m.F:
                f.reverse()
        sw_.append(czysc(m).czesc("wir %+d" % zn))
    cz += L.swiec(sw_, "Swiec_Wir")

    paleta = {"dr": "6E4B49", "dr_j": "A27B6C", "dr_c": "53333D", "dr_cc": "33202B", "pi": "6A5F86", "pi_j": "8E7ABA", "pi_c": "4F3D6C", "ti": "C3E6FA", "ti_j": "ECFCFF",
              "ti_c": "86ABDB", "ki": "6C6188", "ki_j": "82789C", "ki_t": "84C2D0", "ki_c": "4F3F6D", "ki_cc": "33264C", "ob": "8D797D", "ob_j": "B3A2A3", "ob_c": "6B5663",
              "ob_cc": "4C3B4B", "cz": "DC4A49", "cz_j": "F47765", "cz_c": "A42C48", "cz_cc": "611A33", "dy": "2A5A6B", "dy_j": "3F7C8C", "neon": WIR}
    c = (0.0, y(640), 0.0)
    ef = L.efekty_wzor(
        "gory_epik_orzel", "Kostur Orła", SETY["gory_epik_orzel"]["zestaw"], "mag", WIR, "DDFBFF", "puls",
        {"Efekt_Orbita": L.zaczep(c, (90, 0, 0), "środek dysku wiatru"), "Efekt_Iskry": L.zaczep(c, (0, 0, 0), "dysk wiatru (puls)"),
         "Efekt_Smuga0": L.zaczep((0.0, y(520), 0.0), (0, 0, 0), "dół smugi: obejma (zapas)"),
         "Efekt_Smuga1": L.zaczep((0.0, y(775), 0.0), (0, 0, 0), "góra smugi: czubki piór (zapas)")},
        {"Swiec_Wir": {"neon": WIR, "puls": 0.5}}, 0.5)
    return opis_kostura("gory_epik_orzel", paleta, cz, 4200, {"Swiec_Wir": {"budzet": 800, "neon": WIR}}, ef, kat=38.6)


# =========================================================================== ZIELARKA (rzadki): Kostur z Szarotką
def platek(baza, czub, hw, tony, dol, grub=0.042, wyg=(0.03, -0.05), T=((0.0, 0.42), (0.22, 0.80), (0.48, 1.0), (0.72, 0.80), (0.90, 0.40)),
           rowek=0.13, do=0.6, m=None):
    """Pulchny płatek albo liść w płaszczyźnie kwiatu: od `baza` do `czub` (3D), największa półszerokość hw; lico wypukłe
    z zagłębionym rowkiem od nasady do `do` długości, spód z grzbietem. dol = +1 / −1: po której stronie leży cień. tony =
    (jasny, baza, cień, rowek, spód, spód w cieniu). wyg = (uniesienie w połowie, przesunięcie czubka) wzdłuż +Z."""
    a, b = np.asarray(baza, float), np.asarray(czub, float)
    o = norm(b - a)
    bok = norm(np.cross((0.0, 0.0, 1.0), o))                     # w lewo od kierunku płatka
    nz = np.cross(o, bok)
    pier = []
    for t, w in T:
        c = (b - a) * t + nz * (wyg[0] * math.sin(math.pi * min(1.0, t)) + wyg[1] * t * t)
        g = max(0.0, rowek * (1.0 - t / do))
        gr = grub * (0.75 + 0.25 * w)
        pier.append([c + bok * hw * w * u + nz * gr * v for u, v in
                     ((1.0, 0.0), (0.56, 0.80), (g, 1.0), (0.0, 1.0 - 3.2 * g), (-g, 1.0), (-0.56, 0.80), (-1.0, 0.0), (0.0, -0.85))])
    j, p, c_, r, s, sc = tony
    kol = (j, p, r, r, p, c_, sc, s) if dol < 0 else (c_, p, r, r, p, j, s, sc)
    x = powloka(pier, lambda i, k: c_ if i == 0 and k in (0, 1, 4, 5) else kol[k], czubki=(None, (b - a) + nz * wyg[1]))
    return GL.dolacz(m or Siatka(), x, a)


def kulka(m, c, r, tony, sw=(-0.35, 0.85, 0.4), n=10, spl=1.0):
    """Kulka z pasami tonów w poprzek światła (jasny wierzch, baza, cień od spodu); spl = spłaszczenie wzdłuż z."""
    sw = norm(sw)
    e = norm(np.cross(sw, (0.0, 0.0, 1.0)))
    f = np.cross(sw, e)
    pier = []
    for th in (22, 52, 84, 114, 142, 163):
        a = math.radians(th)
        pier.append([(sw * math.cos(a) + (e * math.cos(w) + f * math.sin(w)) * math.sin(a)) * r * np.array([1, 1, spl])
                     for w in (2 * math.pi * k / n for k in range(n))])
    x = powloka(pier, lambda i, k: tony[0] if i == 0 else (tony[1] if i < 3 else tony[2]), czubki=(sw * r * np.array([1, 1, spl]), -sw * r * np.array([1, 1, spl])))
    return GL.dolacz(m, x, c)


@bron("gory_rzadki_zielarka")
def kostur_szarotki():
    """Kostur z Szarotką: sękate, lekko pogięte drzewce (w pięści proste), na końcu duża szarotka zwrócona do przodu — jedenaście
    pulchnych płatków w dwóch warstwach z rowkiem i liliowym cieniem, w środku siedem żółtych kulek z piegami, z tyłu zielony
    kielich, dwa liście. Niebieska wstążka: trzy zwoje i dwa ogony w jaskółkę."""
    ik = Glowa((148, 822), (560, 262), 0.0036, 240)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(czysc(m).czesc(nazwa, **kw))

    def y(d):
        return ik.ds(d, 0)[1]
    ZK = 0.105                                                   # płaszczyzna kwiatu przed drzewcem
    c0 = np.array([*ik(560, 262), ZK])
    # --- drzewce: droga, odchyłka, półszerokość w pikselach; przy chwycie wyprostowane
    TR = [(4, 0, 11), (12, 0, 18), (34, 0, 21), (87, 1, 23), (150, -3, 26), (194, -3, 28), (226, -8, 30), (259, -2, 25), (300, 14, 27), (345, 26, 30), (380, 15, 27),
          (414, 3, 25), (457, 1, 25), (503, 4, 26), (549, 6, 27), (600, 4, 25), (640, 1, 22)]
    W = []
    for d, s, w in TR:
        s *= min(1.0, (abs(d - 240) / 80.0) ** 1.5)
        W.append(np.r_[ik.ds(d, s), w * 1.02 * K, w * 1.02 * K * (0.96 if d < 540 else 0.8)])
    W, _u = krzywa(W, [1, 1, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    kt = [4, 36, 52, 62, 92, 124, 134, 160, 184, 216, 232, 242, 272, 304, 314, 340]
    WA = {2: [(1, 6), (12, 16)], 5: [(3, 9), (10, 14)], 10: [(1, 6), (9, 15)], 13: [(4, 10), (12, 17)]}          # wąskie kolumny = słoje
    DR = {0: "dr_c", 1: "dr_c", 3: "dr", 4: "dr", 6: "dr_j", 7: "dr_j", 8: "dr_c", 9: "dr_c", 11: "dr", 12: "dr", 14: "dr_j", 15: "dr_c"}

    def ton_d(i, j):
        if j not in WA:
            return DR[j]
        baza = DR[(j + 1) % 16]
        for a, b in WA[j]:
            if a <= i <= b:
                return ("/", baza, "dr_cc") if i == a else (("\\", "dr_cc", baza) if i == b else "dr_cc")
        return baza
    dod(GW.tuba(W[:, :2], W[:, 2], W[:, 3], kt, ton_d, n=2.15), "drzewce")

    # --- płatki: (nasada, czubek, półszerokość, warstwa: 1 przód, 0 tył)
    PL = [((545, 200), (498, 60), 37, 1), ((568, 200), (578, 104), 27, 0), ((600, 212), (697, 94), 43, 1), ((625, 232), (722, 194), 25, 0),
          ((628, 262), (780, 283), 40, 1), ((618, 292), (706, 342), 33, 0), ((604, 312), (694, 418), 34, 1), ((576, 324), (612, 468), 39, 0),
          ((532, 312), (454, 416), 38, 1), ((500, 268), (360, 284), 35, 0), ((516, 226), (398, 141), 39, 1)]
    m = Siatka()
    for (x0, y0), (x1, y1), w, war in PL:
        b, c = np.array([560 + (x0 - 560) * 0.6, 262 + (y0 - 262) * 0.6]), np.array([x1, y1], float)
        kier = norm([c[0] - b[0], b[1] - c[1]])
        lewo = np.array([-kier[1], kier[0]])
        dol = 1 if lewo @ np.array([0.25, -0.97]) > 0 else -1     # cień na krawędzi od dołu ikony
        z = ZK + (0.030 if war else -0.028)
        platek((*ik(*b), z), (*ik(*c), z), w * 1.12 * K, ("pl_j", "pl", "pl_c", "pl_r", "pl_t", "pl_tc"), dol, wyg=(0.055, -0.03) if war else (0.035, -0.07), m=m)
    dod(m, "platki")
    # --- środek: sześć kulek i duża na wierzchu, na każdej piegi
    KU = [((540, 219), 28), ((594, 221), 28), ((613, 265), 27), ((576, 306), 29), ((529, 298), 29), ((513, 256), 27)]
    ZO = ("zo_j", "zo", "zo_c")
    for k, ((x, y_), r) in enumerate(KU + [((560, 262), 37)]):
        m = Siatka()
        kulka(m, (0, 0, 0), r * K, ZO, n=10 if k < 6 else 12, spl=0.9)
        for f in range(3 if k < 6 else 5):
            a = math.radians((200, 285, 330, 245, 160)[f] + 23 * k)
            q = r * K * (0.44, 0.40, 0.62, 0.16, 0.60)[f]
            owal(m, "zo_p", (q * math.cos(a), q * math.sin(a)), 1, 4.2 * K, 4.2 * K, promienie=2)
        for v in m.V:
            v[0], v[1], v[2] = v[0] + ik(x, y_)[0], v[1] + ik(x, y_)[1], v[2] + ZK + (0.070 if k < 6 else 0.115)
        dod(m, "kulka %d" % k)
    # --- kielich z tyłu i dwa liście
    ki = GW.OsObrotu((c0[0], c0[1], 0.0), (0, 0, 1), (0, 1, 0), [(-0.3, 0.1), (0.3, 0.1)])
    dod(GW.walec(ki, [36.0 * j for j in range(10)], [(-0.115, 0.075), (-0.085, 0.150), (-0.02, 0.215), (0.045, 0.235), (0.075, 0.20)],
                 lambda i, j: ("li_c", "li", "li", "li_c")[i] if j % 2 else ("li", "li_j", "li_j", "li_c")[i], (True, False)), "kielich")
    m = Siatka()
    for (x0, y0), (x1, y1), w, dol in (((500, 316), (303, 364), 37, 1), ((533, 335), (545, 540), 37, -1)):
        platek((*ik(x0, y0), 0.045), (*ik(x1, y1), 0.0), w * K, ("li_j", "li_j", "li", "li_r", "li", "li_c"), dol, grub=0.038, wyg=(0.03, 0.01), rowek=0.10, do=0.85, m=m,
               T=((0.0, 0.30), (0.25, 0.72), (0.52, 1.0), (0.78, 0.70), (0.92, 0.34)))
    dod(m, "liscie")

    # --- wstążka
    dod(GL.zwoje(0.108, [(y(438), 0.004), (y(458), 0.030), (y(482), -0.020), (y(508), 0.004)], ("ni_j", "ni", "ni_c", "ni_cc"), pulch=0.020, rowek=0.006,
                 x_y=lambda q: 0.006), "wezel")
    for nazwa, P, sz, bok in (
            ("ogon L", [(-0.075, y(470), 0.050), (-0.150, y(462), 0.085), (-0.235, y(436), 0.095), (-0.300, y(398), 0.080), (-0.330, y(356), 0.070), (-0.320, y(318), 0.090)],
             [0.045, 0.062, 0.076, 0.086, 0.092, 0.098], (-0.55, -0.50, -0.55)),
            ("ogon P", [(0.075, y(452), 0.060), (0.120, y(430), 0.115), (0.175, y(396), 0.150), (0.205, y(356), 0.150), (0.195, y(318), 0.165)],
             [0.045, 0.062, 0.078, 0.088, 0.096], (0.80, 0.20, -0.52))):
        dod(wstazka(P, sz, bok, 0.016, "ni", "ni_c", "ni_j", wciecie=0.075), nazwa, ostre=60)

    paleta = {"dr": "85584E", "dr_j": "AD7C63", "dr_c": "64403F", "dr_cc": "3E2529", "pl": "F2F4E6", "pl_j": "FCFDF6", "pl_c": "C9BCC8", "pl_r": "85747F", "pl_t": "DEDCDA",
              "pl_tc": "BDB0BF", "zo": "FBD65C", "zo_j": "FFEC9C", "zo_c": "E8AE48", "zo_p": "9A6A2C", "li": "5F914D", "li_j": "8DB85A", "li_c": "456E4B", "li_r": "33553A",
              "ni": "5680C2", "ni_j": "84B0E6", "ni_c": "3E5B96", "ni_cc": "22335C"}
    return opis_kostura("gory_rzadki_zielarka", paleta, cz, 4400, kat=36.4)


# =========================================================================== POGODYNKA (zwykły): Kostur-Wiatrowskaz
@bron("gory_zwykly_pogodynka")
def kostur_wiatrowskaz():
    """Kostur-Wiatrowskaz: jasne drewno ze słojami, niebieska wstążka z dwoma ogonami w jaskółkę, złota tuleja, na niej strzała
    w poprzek drzewca (pierzaste lotki z trzech płytek, grot z grzbietem) i pulchny złoty kogut z obu stron taki sam: tułów z pola,
    kołnierz z ząbkami piór zachodzący na tułów, skrzydła, trzy sierpy ogona, grzebień, korale, dziób i oko."""
    ik = Glowa((160, 815), (505, 350), 0.0035, 262)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(czysc(m).czesc(nazwa, **kw))

    def y(d):
        return ik.ds(d, 0)[1]

    def kier(x, up):                                             # kierunek z ikony (w prawo, w górę) → układ broni
        return np.array([x * ik.p[0] + up * ik.p[1], x * ik.d[0] + up * ik.d[1]])
    dod(drzewce(y(0), y(566), 0.077, drewno(("dr", "dr_j", "dr_j", "dr", "dr_c", "dr_c"),
                                            {0: (1, 3, "dr_cc"), 2: (5, 7, "dr_cc"), 10: (4, 6, "dr_cc"), 6: (2, 4, "dr_cc"), 8: (5, 7, "dr_cc")}), ile=9), "drzewce")
    # --- wstążka: dwa pulchne zwoje, ogony na boki
    dod(GL.zwoje(0.112, [(y(490), 0.006), (y(512), 0.022), (y(537), 0.0)], ("ni_j", "ni", "ni_c", "ni_cc"), pulch=0.026, rowek=0.006), "wezel")
    for nazwa, P, sz, bok in (
            ("ogon L", [(-0.070, y(512), 0.050), (-0.165, y(505), 0.080), (-0.265, y(482), 0.085), (-0.340, y(450), 0.070), (-0.372, y(414), 0.075)],
             [0.046, 0.062, 0.080, 0.090, 0.098], (-0.62, -0.52, -0.50)),
            ("ogon P", [(0.070, y(504), 0.055), (0.150, y(490), 0.090), (0.235, y(466), 0.100), (0.300, y(434), 0.085), (0.335, y(396), 0.095)],
             [0.046, 0.062, 0.078, 0.088, 0.096], (0.66, 0.40, -0.54))):
        dod(wstazka(P, sz, bok, 0.016, "ni", "ni_c", "ni_j", wciecie=0.075), nazwa, ostre=60)

    # --- tuleja: beczułka pod strzałą
    n = 14
    os_t = GW.OsObrotu((0, 0, 0), (0, 1, 0), (0, 0, 1), [(-3.0, 0.1), (3.0, 0.1)])
    me = GW.metal("zl", "zl_j", "zl_c", "zl_b", n, 25)
    pr = [(y(550), 0.082), (y(553), 0.104), (y(566), 0.119), (y(585), 0.119), (y(598), 0.104), (y(602), 0.080)]
    dod(GW.walec(os_t, [360.0 * j / n for j in range(n)], pr, lambda i, j: ("zl_cc", "zl_c", None, "zl_j", "zl")[i] or me(j), (True, True)), "tuleja")

    # --- strzała w poprzek: drzewce, obrączka, grot, lotki
    d0 = 609
    PI = ("zl_c", "zl_c", "zl", "zl_j", "zl_j", "zl", "zl_c", "zl_c")
    dod(GW.tuba([ik.ds(d0, s) for s in (-178, -60, 60, 146)], 0.043, 0.043, [45 * j for j in range(8)], lambda i, j: PI[j]), "strzala")
    dod(GW.tuba([ik.ds(d0, s) for s in (98, 101, 109, 112)], [0.045, 0.056, 0.056, 0.045], [0.045, 0.056, 0.056, 0.045], [45 * j for j in range(8)],
                lambda i, j: "zl_cc" if i != 1 else ("zl_c", "zl_c", "zl", "zl_j", "zl_j", "zl", "zl_c", "zl_c")[j]), "obraczka")
    GR = [(216, 609), (128, 565), (143, 600), (143, 618), (128, 653)]    # przeciwnie do zegara
    dod(GL.plyta([ik.ds(d, s) for s, d in GR], 0.030, 0.014, lambda j, r: ("zl_c", "zl_cc", "zl_cc", "zl_c", "zl_j")[j] if r == "bok" else ("zl_c", "zl_c", "zl", "zl_j", "zl_b")[j],
                 lambda j: ("zl_c", "zl_c", "zl", "zl", "zl_j")[j], srodek=ik.ds(609, 152), wyp=0.034), "grot", ostre=20)
    for zn in (1, -1):
        def lot(a, b, d1=8, d2=47):                              # równoległobok lotki między odchyłkami a…b
            return [ik.ds(d0 + zn * d1, a), ik.ds(d0 + zn * d1, b), ik.ds(d0 + zn * d2, b - 27), ik.ds(d0 + zn * d2, a - 27)]
        dod(blacha(lot(-170, -100, 6, 44), -0.012, 0.012, 0.003, "zl_cc", lambda nn, bok: "zl_cc"), "lotka rdzen %+d" % zn, ostre=25)
        for k, (a, b) in enumerate(((-174, -150), (-146, -122), (-118, -95))):
            dod(blacha(lot(a, b), -0.027, 0.027, 0.010, "zl" if zn > 0 else "zl_o",
                       lambda nn, bok: ("zl_j" if nn[1] > 0.5 else ("zl_c" if nn[1] < -0.5 or nn[0] > 0 else "zl"))), "lotka %+d %d" % (zn, k), ostre=25)

    # --- kogut: noga, tułów
    pier = []
    for (x, y_), hw, hz in (((538, 325), 25, 0.060), ((545, 312), 15, 0.050), ((553, 298), 10.5, 0.042), ((562, 282), 14, 0.055), ((568, 266), 18, 0.070)):
        c, u = np.array(ik(x, y_)), kier(0.84, -0.42)
        pier.append([(*(c + u / np.linalg.norm(u) * hw * K * math.cos(a)), hz * math.sin(a)) for a in (2 * math.pi * k / 8 for k in range(8))])
    dod(powloka(pier, lambda i, j: ("zl_c", "zl_c", "zl", "zl_j", "zl_j", "zl", "zl_c", "zl_c")[j]), "noga")

    w = kier(1, 0)
    R = np.array([[w[0], w[1], 0], [kier(0, 1)[0], kier(0, 1)[1], 0], [0, 0, 1]])     # układ broni → osie ikony
    EL = [(620, 242, 80, 54, 0.185), (668, 236, 40, 50, 0.160), (556, 218, 36, 50, 0.120), (572, 176, 28, 44, 0.085)]
    pola = [pole_elipsoid([((0, 0, 0), (a * K, b * K, z))]) for _x, _y, a, b, z in EL]
    sr = [np.array([*ik(x, y_), 0.0]) for x, y_, *_r in EL]

    def pole(P):
        w = None
        for f, c in zip(pola, sr):
            v = f((P - c) @ R.T)
            w = v if w is None else laczenie(w, v, 0.055)
        return w
    rogi = np.array([ik(x, y_) for x in (505, 720) for y_ in (120, 312)])
    m = bryla_pola(pole, (*rogi.min(0), -0.21), (*rogi.max(0), 0.21), 0.062, wygladz=3)
    sw = np.array([*kier(-0.25, 0.95), 0.0])
    dol = np.array([*kier(0.12, -1.0), 0.0])
    pokoloruj(m, [("zl_c", lambda V, N: N @ dol - 0.42), ("zl_j", lambda V, N: N @ sw - 0.70)], chwyt=0.15)
    kol, k_os = np.array(ik(670, 229)), norm(kier(-0.78, -0.62))  # cień pod kołnierzem piór: na nim widać jasne ząbki
    pokoloruj(m, [("zl_c", lambda V, N: 13 * K - np.abs((V[:, :2] - kol) @ k_os - 12 * K))], chwyt=0.15)
    dod(m, "tulow")

    def zp(p):                                                   # wysokość powierzchni tułowia nad (s, y)
        a, b = 0.0, 0.4
        for _ in range(24):
            s = (a + b) / 2
            a, b = (s, b) if pole(np.array([[p[0], p[1], s]]))[0] < 0 else (a, s)
        return a
    # --- skrzydło: wypukła płyta na tułowiu z trzema czubkami piór
    SK = [(558, 196), (574, 212), (543, 210), (570, 227), (543, 236), (560, 253), (583, 264), (610, 265), (634, 252), (646, 229), (639, 209), (618, 200), (588, 197)]
    cs = np.array([606, 231], float)
    O = np.array(SK, float)
    for zn in (1, -1):
        m = Siatka()
        W = []
        for t, h in ((1.0, -0.03), (1.0, 0.020), (0.84, 0.046), (0.45, 0.062)):
            q = [ik(*(cs + (p - cs) * t)) for p in O]
            W.append([m.w((*p, zn * (zp(p) + h))) for p in q])
        q = ik(*cs)
        c = m.w((*q, zn * (zp(q) + 0.066)))
        n = len(O)
        for j in range(n):
            j2 = (j + 1) % n
            sr2 = (O[j] + O[j2]) / 2 - cs
            up = -sr2[1] / np.linalg.norm(sr2)                    # 1 = krawędź u góry ikony, −1 = u dołu
            na = np.array([*(np.array(ik(*(cs + sr2))) - np.array(q)), 0.0])
            kr = "zl_cc" if j < 5 else ("zl_c" if up < 0.1 else "zl_j")
            for a, b, t in ((W[0], W[1], kr), (W[1], W[2], "zl_b" if j in (0, 1, 2, 3) else ("zl_c" if up < -0.2 else "zl_j")),
                            (W[2], W[3], "zl_b" if j in (1, 3, 12) else ("zl_j" if up > -0.5 else "zl"))):
                m.s((a[j], a[j2], b[j2], b[j]), t, na + np.array([0, 0, zn * 0.02 if a is W[0] else zn * 0.6]))
            m.s((W[3][j], W[3][j2], c), "zl_j", (0, 0, zn))
        dod(m, "skrzydlo %+d" % zn)

    # --- ogon: trzy sierpy od czubka do tułowia
    OG = [([(486, 111, 6), (500, 98, 10), (520, 87, 14), (547, 81, 17), (573, 89, 20), (589, 110, 21), (592, 140, 19), (586, 172, 18), (580, 200, 16)], (474, 127), 0.058),
          ([(491, 148, 7), (503, 133, 12), (523, 121, 16), (545, 121, 18), (560, 137, 19), (565, 164, 18), (566, 195, 16)], (483, 167), 0.070),
          ([(507, 180, 7), (515, 170, 11), (529, 166, 14), (540, 178, 15), (546, 203, 15), (556, 228, 14)], (502, 199), 0.062)]
    kt = [0, 38, 72, 108, 146, 180, 214, 252, 288, 322]          # 0° = wewnętrzna strona sierpa
    for k, (st, czub, gr) in enumerate(OG):
        W, _u = krzywa([np.r_[ik(x, y_), w_ * K] for x, y_, w_ in st], 2 if k < 2 else [1, 2, 2, 1, 1])
        t = np.linspace(0, 1, len(W))
        bl = (5, 8) if k == 0 else ((4, 7) if k == 1 else (9, 9))

        def ton(i, j, bl=bl):
            j = j if j < 5 else 9 - j
            if j == 3 and bl[0] <= i <= bl[1]:
                return "zl_b"
            return ("zl", "zl_c", "zl", "zl_j", "zl_j")[j]
        dod(GW.tuba(W[:, :2], W[:, 2], np.interp(t, [0, 0.3, 1], [0.45, 0.9, 1.0]) * gr, kt, ton, n=2.2, czubki=((*ik(*czub), 0.0), None)), "ogon %d" % k)

    # --- głowa z kołnierzem: pierścienie (środek, kierunek w poprzek, półszerokość, półgrubość); brzeg w ząbki piór
    GL_ = [((670, 229), (0.62, -0.78), 41, 0.185), ((678, 213), (0.70, -0.71), 36, 0.166), ((691, 194), (0.78, -0.62), 31, 0.135), ((704, 177), (0.84, -0.54), 28, 0.112),
           ((714, 163), (0.86, -0.50), 25, 0.096), ((721, 152), (0.86, -0.50), 17, 0.068)]
    nk = 16
    pier = []
    for q, ((x, y_), u, hw, hz) in enumerate(GL_):
        c, u = np.array(ik(x, y_)), norm(kier(*u))
        r = []
        for j in range(nk):
            a = 2 * math.pi * j / nk
            p = np.array([*(c + u * hw * K * math.cos(a)), hz * math.sin(a)])
            if q == 0:                                           # ząbki: co drugi punkt niżej i trochę na zewnątrz
                p[:2] += k_os * K * (15 if j % 2 else -7)
            if q < 2:                                            # brzeg leży tuż nad tułowiem
                p[2] = math.copysign(max(abs(p[2]), zp(p[:2]) + (0.026 if q == 0 else 0.034)), math.sin(a)) if abs(math.sin(a)) > 0.01 else 0.0
            r.append(p)
        pier.append(r)
    c = np.mean(pier[0], 0)
    pier.insert(0, [c + (p - c) * 0.80 + np.array([*norm(kier(0.78, 0.62)) * K * 6, 0]) for p in pier[0]])
    KO = ("zl_c", "zl_c", "zl", "zl", "zl_j", "zl", "zl_b", "zl_j")     # od przodu (dziób) do grzbietu szyi

    def ton_g(i, j):
        if i == 0:
            return "zl_cc"
        j = j if j < 8 else 15 - j
        if j == 6:
            return "zl_b" if 2 <= i <= 4 else "zl_j"
        if j < 2 and i >= 4:
            return "zl"
        if i == 1:
            return ("zl", "zl", "zl_j", "zl_j", "zl_j", "zl_j", "zl_j", "zl_j")[j]
        return KO[j]
    dod(powloka(pier, ton_g, czubki=(None, (*ik(725, 146), 0.0))), "glowa")
    # --- grzebień, dziób, korale, oczy
    GB = [(696, 152), (690, 138), (688, 121), (693, 107), (701, 109), (714, 121), (720, 108), (728, 106), (736, 118), (739, 133), (748, 132), (753, 142), (750, 154), (741, 164), (722, 168)]
    dod(blacha(ik.lista(GB), -0.036, 0.036, 0.013, "zl_o", lambda nn, bok: "zl_j" if nn @ kier(-0.5, 0.85) > 0.1 else "zl_c", skos=0.014), "grzebien", ostre=30)
    m = Siatka()
    b, c = np.array([*ik(730, 176), 0.0]), np.array([*ik(754, 199), 0.0])
    o = norm(c - b)
    e = np.array([-o[1], o[0], 0.0])                             # w lewo od kierunku dzioba = wierzch
    pier = [[b + (c - b) * t + e * 13.5 * K * k * math.cos(a) + np.array([0, 0, 0.056 * k * math.sin(a)]) + e * K * wy for a in (2 * math.pi * (q + 0.5) / 8 for q in range(8))]
            for t, k, wy in ((0.0, 1.0, 0.0), (0.45, 0.74, 2.0), (0.8, 0.36, 1.0))]
    dod(powloka(pier, lambda i, j: ("zl_j", "zl_j", "zl_c", "zl_cc", "zl_cc", "zl_c", "zl_j", "zl_b")[j], czubki=(None, c)), "dziob")
    st = [(712, 193, 6), (715, 204, 9), (717, 217, 10.5), (717, 227, 8)]
    W = np.array([np.r_[ik(x, y_), w_ * K] for x, y_, w_ in st])
    dod(GW.tuba(W[:, :2], W[:, 2], [0.026, 0.036, 0.042, 0.032], [45 * j for j in range(8)], lambda i, j: ("zl_b", "zl_b", "zl_j", "zl", "zl", "zl_j", "zl_b", "zl_b")[j],
                czubki=(None, (*ik(716, 234), 0.0))), "korale")
    m = Siatka()
    for zn in (1, -1):
        kulka(m, (*ik(715, 167), zn * 0.088), 8.5 * K, ("oko", "oko", "oko"), n=8, spl=0.7)
    dod(m, "oczy")

    paleta = {"dr": "B9805C", "dr_j": "D9A873", "dr_c": "8A5548", "dr_cc": "4A2A28", "zl": "F2B544", "zl_j": "FAD45A", "zl_b": "FFF3B0", "zl_c": "C98540", "zl_cc": "7A3F25",
              "zl_o": "E09A42", "baza": "F2B544", "oko": "2A1A1C", "ni": "62B4DE", "ni_j": "A9DDF2", "ni_c": "4A88B4", "ni_cc": "2C5676"}
    return opis_kostura("gory_zwykly_pogodynka", paleta, cz, 4400, kat=36.6)


# =========================================================================== CZARODZIEJ KAKAO (zwykły): Patyk z Pianką
@bron("gory_zwykly_kakao")
def patyk_z_pianka():
    """Patyk z Pianką: gruby, sękaty patyk zwężony ku górze, z dwiema gałązkami i ściętym sękiem (sęk przesunięty pod pięść),
    na nim duża pianka — walec o wklęsłych bokach i pulchnych brzegach, opieczony u góry plamą o miękkim brzegu, od dołu chłodny
    cień; ostry koniec patyka wychodzi z wgłębienia w wierzchu."""
    ik = Glowa((192, 821), (562, 261), 0.0033, 298, 684, 1.12)
    K, KG = ik.K, ik.K * ik.g
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(czysc(m).czesc(nazwa, **kw))
    # --- patyk: (droga, odchyłka, półszerokość) w pikselach; w pięści prosty
    TR = [(6, 4, 18), (16, 4, 27), (40, 4, 32), (112, -5, 31), (180, -3, 31), (252, 0, 30), (300, 0, 29), (349, 0, 29), (420, 2, 29), (485, -10, 28), (545, -4, 22),
          (604, 6, 19), (657, 12, 18), (720, 13, 17)]
    W = [np.r_[ik.ds(d, s), w * K, w * K * 0.96] for d, s, w in TR]
    W, _u = krzywa(W, [1, 1, 2, 2, 2, 1, 1, 2, 2, 2, 2, 1, 1])
    kt = [4, 36, 52, 62, 92, 124, 134, 160, 184, 216, 232, 242, 272, 304, 314, 340]
    WA = {2: [(1, 9), (11, 18)], 5: [(3, 10), (12, 19)], 10: [(1, 8), (10, 17)], 13: [(3, 9), (11, 18)]}         # wąskie kolumny = słoje
    DR = {0: "dr_c", 1: "dr_c", 3: "dr", 4: "dr", 6: "dr_j", 7: "dr_j", 8: "dr", 9: "dr_c", 11: "dr", 12: "dr", 14: "dr_j", 15: "dr_c"}

    def ton_d(i, j):
        if j not in WA:
            return DR[j]
        baza = DR[(j + 1) % 16]
        for a, b in WA[j]:
            if a <= i <= b:
                return ("/", baza, "dr_cc") if i == a else (("\\", "dr_cc", baza) if i == b else "dr_cc")
        return baza
    dod(GW.tuba(W[:, :2], W[:, 2], W[:, 3], kt, ton_d, n=2.2), "patyk")
    # --- gałązki i ścięty sęk (dolny koniec w patyku, czoło jasne)
    GA = ("dr_c", "dr_c", "dr", "dr", "dr_j", "dr_j", "dr", "dr", "dr_c", "dr_c")
    for nazwa, st, cz_ in (
            ("galazka L", [(486, -8, 20), (510, -24, 19), (540, -42, 17), (572, -57, 14.5), (598, -69, 12)], 3),
            ("galazka P", [(382, 6, 22), (404, 26, 19), (428, 48, 16), (450, 72, 13)], 3),
            ("sek", [(118, -8, 26), (150, -26, 21), (176, -40, 18), (196, -51, 16)], 1)):
        Q, _u = krzywa([np.r_[ik.ds(d, s), w * K] for d, s, w in st], [2, 2, 1, 1][:len(st) - 1])
        t = norm(Q[-1, :2] - Q[-2, :2])
        Q = np.vstack([Q, np.r_[Q[-1, :2] + t * 0.018, Q[-1, 2] * 0.80]])            # miękki brzeg ścięcia
        n = len(Q)
        dod(GW.tuba(Q[:, :2], Q[:, 2], Q[:, 2] * 0.96, [18 + 36 * j for j in range(10)],
                    lambda i, j, n=n, a=cz_: "dr_cc" if j in (4 if a == 3 else 3,) and 1 <= i <= n - 4 else ("dr_j" if i == n - 2 else GA[j]), ton_konca=None,
                    czubki=(None, (*(Q[-1, :2] + t * 0.004), 0.0))), nazwa)
    # --- pianka
    s0 = 14 * K
    n = 28
    os_p = GW.OsObrotu((s0, 0.0, 0.0), (0, 1, 0), (0, 0, 1), [(-3.0, 0.1), (3.0, 0.1)])
    PR = [(691, 40), (686, 64), (689, 77), (700, 85), (712, 87), (725, 86.5), (740, 83), (755, 80), (770, 78.5), (785, 78.5), (800, 80), (815, 83), (829, 83), (839, 77), (845, 67), (842, 55),
          (835, 40), (833, 22)]
    pr = [(ik.ds(d, 0)[1], r * KG) for d, r in PR]
    m = GW.walec(os_p, [360.0 * (j + 0.5) / n for j in range(n)], pr, lambda i, j: "pi_j" if i >= 12 else "baza", (True, True))
    m.V = [list(map(float, v)) for v in m.V]

    def sd(V):                                                   # (odchyłka, droga) w pikselach głowicy
        return (V[:, 0] - s0) / KG, 684 + (V[:, 1] - ik.ds(684, 0)[1]) / KG

    def fala(V, f, a):                                           # miękko falujący brzeg plamy
        k = np.arctan2(V[:, 2], V[:, 0] - s0)
        return a * np.sin(3 * np.abs(k) + f) + 0.6 * a * np.sin(5 * np.abs(k) + 2 * f)

    def cien(V, N):
        s, d = sd(V)
        return 716 - d + 0.26 * s + fala(V, 0.7, 4)

    pokoloruj(m, [("pi_c", cien)], chwyt=0.15)
    # opieczenie: zlane owale (jasny brzeg, w nim ciemniejszy środek), z przodu, z tyłu i mniejsze od strony tułowia kota
    JASNE = [(-12, 812, 54, 38, 0), (-46, 786, 17, 15, 0), (-14, 773, 17, 13, 0), (22, 782, 20, 15, 0)]
    CIEMNE = [(-10, 819, 38, 24, 0), (-28, 802, 13, 10, 0), (8, 799, 15, 11, 0)]
    for z in (1, -1):
        for ton, lista in (("op_j", JASNE + [(-50, 745, 10, 9.5, 0), (8, 737, 11, 10, 0)]), ("op", CIEMNE)):
            for s, d, a, b, k in lista:
                owal(m, ton, (s0 + s * KG, ik.ds(d, 0)[1]), z, a * KG, b * KG, k, promienie=4 if a > 11 else 3, zasieg=1.35 if a > 11 else 2.4)

    def bok(sr_z, sr_d, a, b):
        def g(V, N):
            _s, d = sd(V)
            return np.where(V[:, 0] > s0, 1 - np.hypot((V[:, 2] / KG - sr_z) / a, (d - sr_d) / b), -1.0)
        return g
    pokoloruj(m, [("op_j", bok(0, 806, 36, 24)), ("op_j", bok(14, 786, 15, 13)), ("op", bok(-3, 811, 20, 12))], tylko=("baza", "op_j"), chwyt=0.12)
    for q, f in enumerate(m.F):                                  # wgłębienie w wierzchu zostaje kremowe
        c = np.mean([m.V[i] for i in f], 0)
        if c[1] > ik.ds(826, 0)[1] and math.hypot(c[0] - s0, c[2]) < 73 * KG:
            m.T[q] = "pi_j"
    dod(m, "pianka")
    # --- szpic patyka
    st = [(822, 14, 13.5), (850, 16, 13), (880, 20, 10.5), (908, 24, 7.5), (922, 26, 4.5)]
    Q = np.array([np.r_[ik.ds(d, s), w * KG] for d, s, w in st])
    dod(GW.tuba(Q[:, :2], Q[:, 2], Q[:, 2], [18 + 36 * j for j in range(10)], lambda i, j: "dr_cc" if j == 6 and i < 3 else GA[j], czubki=(None, (*ik.ds(928, 27), 0.0))), "szpic")

    paleta = {"dr": "7F5941", "dr_j": "A47E62", "dr_c": "5C3E3A", "dr_cc": "3A2426", "baza": "FAF3DC", "pi_j": "FFFBEB", "pi_c": "D6C9C6", "op_j": "EBC08F", "op": "D98F58"}
    return opis_kostura("gory_zwykly_kakao", paleta, cz, 4000, kat=33.5)


# =========================================================================== wspólne: ujęcia, opis
def ujecia(kat=38.0):
    """przod = jak na ikonie, trzy_czwarte = bok (grubość głowicy), bok = tył."""
    return [{"nazwa": "przod", "obrot": BB.widok((0, 0, 0), (0, 0, -kat)), "kamera": (0.0, 0.05, 1.0)},
            {"nazwa": "bok", "obrot": BB.widok((0, 180, 0), (0, 0, kat)), "kamera": (0.0, 0.05, 1.0)},
            {"nazwa": "trzy_czwarte", "obrot": BB.widok((0, -62, 0), (0, 0, -0.8 * kat)), "kamera": (0.0, 0.05, 1.0)}]


def opis_kostura(id_, paleta, czesci, budzet=4400, siatki=None, ef=None, kat=38.0):
    s = SETY[id_]
    o = {"id": id_, "klucz": id_, "paleta": paleta, "budzet": budzet, "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": 1.0,
         "ujecia": ujecia(kat), "siatki": dict({id_: {"budzet": budzet}}, **(siatki or {}))}
    ef = ef or L.efekty_wzor(id_, s["bron"], s["zestaw"], "mag", "FFFFFF", "FFFFFF", "", {}, {}, 0.5)
    ef["rzadkosc"] = GW.RZADKOSCI[s["rzadkosc"]][0]
    o["efekty"] = ef
    return o


# =========================================================================== rejestracja, plansza setu, main
def zarejestruj():
    stara = U.punkty_kontroli
    if not getattr(stara, "kostury", False):
        def nowa(id_, punkty, katy=24):                            # kostur bez efektów: wszystkie punkty stałe
            if id_ in SETY and SETY[id_]["rzadkosc"] in ("zwykly", "rzadki"):
                return [p for Q in punkty.values() for p in Q], []
            return stara(id_, punkty, katy)
        nowa.gory = nowa.kostury = True
        U.punkty_kontroli = nowa
    L.SKRYPT = GW.SKRYPT
    for id_, s in SETY.items():
        if id_ not in BRONIE:
            continue
        L.IKONY[id_] = (os.path.join(GW.ARKUSZE, id_ + ".jpg"), GW.POLE_BRONI, 1.0)
        L.BRONIE[id_] = BRONIE[id_]
        L.NAZWY[id_] = "%s / %s (%s, %s Gór, Lv %d)" % (s["bron"], s["bron_en"], s["zestaw"], GW.RZADKOSCI[s["rzadkosc"]][2], s["poziom"])
        L.KLASY[id_] = "mag"
        L.AKTORZY[id_] = dict(L._AK["mag"], klipy=KLIPY)
        L.RODZAJE_BRONI[id_] = "kostur"
        if s.get("pochylenie"):
            L.POCHYLENIE[id_] = s["pochylenie"]


def plansza_setu(id_):
    """Ikony setu z arkusza i pod nimi modele: kostur z przodu, z boku i z tyłu, kot z kosturem w spoczynku i w ciosie, zbroja
    (rendery ostatnich budów) — układ jak GW.plansza_setu bez pól tarczy. Wynik: wynik/bronie_gladkie/_zestaw_<id>.jpg."""
    import tempfile
    from PIL import Image, ImageDraw
    s = SETY[id_]
    fn, fb, _fs = BG._czcionki()
    W, K = 2200, 420
    ark = Image.open(os.path.join(GW.ARKUSZE_ABS, id_ + ".jpg")).convert("RGB")
    ark.thumbnail((W, 420), Image.LANCZOS)
    rz = os.path.join(tempfile.gettempdir(), "zbroje_gladkie_rendery")
    r1 = [(os.path.join(L.CACHE, "%s_%s.png" % (id_, u)), "broń: " + o) for u, o in
          (("przod", "jak na ikonie"), ("trzy_czwarte", "bok"), ("bok", "tył"))]
    r1 += [(os.path.join(L.CACHE, "%s_kot_%s.jpg" % (id_, u)), "broń: " + o) for u, o in (("spoczynek", "spoczynek"), ("atak", "cios"))]
    r3 = [(os.path.join(rz, "%s_kot_czlowiek_%s.jpg" % (id_, u)), "zbroja: " + o) for u, o in
          (("idle_przod", "przód"), ("idle_tyl", "tył"), ("atak_bohater", "cios"))]
    rzedy = [r for r in ([x for x in rr if os.path.isfile(x[0])] for rr in (r1, r3)) if r]
    im = Image.new("RGB", (W, 80 + ark.height + 20 + len(rzedy) * (K + 46) + 10), "#1d1729")
    d = ImageDraw.Draw(im)
    d.text((20, 18), "%s / %s — %s, Lv %d, Góry (Mag): ikony i modele 3D" % (
        s["zestaw"], s["zestaw_en"], GW.RZADKOSCI[s["rzadkosc"]][2], s["poziom"]), font=fb, fill="#ffffff")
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


def _popraw_rzadkosc():
    """legendy_wdrozenie.json wpisuje „legendary” każdej broni katalogu — tu wraca rzadkość z SETY."""
    sc = os.path.join(L.WYNIK, "legendy_wdrozenie.json")
    with open(sc, encoding="utf-8") as f:
        d = json.load(f)
    for i, s in SETY.items():
        if i in d:
            d[i]["rzadkosc"] = GW.RZADKOSCI[s["rzadkosc"]][0]
    with open(sc, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    zarejestruj()
    if argv and argv[0] == "zestaw":
        print(os.path.relpath(plansza_setu(argv[1]), REPO))
        return 0
    if "--tylko" not in argv:
        argv = argv + ["--tylko", ",".join(i for i in SETY if i in BRONIE)]
    if argv[0] == "pochylenie" and "--siatka" not in argv:
        argv = argv + ["--siatka", "-10,0,10;5,10,15,20;-15,0,15;0"]
    rc = L.main(argv)
    if argv[0] == "wszystko":
        _popraw_rzadkosc()
        for i in argv[argv.index("--tylko") + 1].split(","):
            print("zestaw:", os.path.relpath(plansza_setu(i), REPO))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
