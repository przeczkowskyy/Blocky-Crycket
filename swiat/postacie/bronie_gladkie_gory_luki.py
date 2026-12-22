# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — łuki Zwiadowcy, kraina GÓRY (Karol 21.12.2026: „Akcpetuje i wgrywamy. Robimy modele 3D i budujemy”;
opis zlecenia: ZLECENIE_GORY.md). Status: propozycja, przed wdrożeniem. Pięć łuków wiernych ikonom.

Bryły (Siatka, tuba, powloka, metal, owijka…) i skrypt Blendera z bronie_gladkie_gory_wojownik.py (GW) — wspólne pliki bez
zmian; wpisy do katalogów bronie_gladkie_legendy (L) dopisuje zarejestruj() w pamięci procesu.

    python -B swiat/postacie/bronie_gladkie_gory_luki.py wszystko --tylko <id setu>     # GLB, kontrola w klipach, plansza
    python -B swiat/postacie/bronie_gladkie_gory_luki.py pochylenie --tylko <id>        # drobne pochylenia w łapie
    python -B swiat/postacie/bronie_gladkie_gory_luki.py zestaw <id setu>               # plansza setu: ikony i modele

UKŁAD: kształt jest liczony w układzie ikony (s, y, v) w studach — s = od cięciwy ku licu, y = wzdłuż cięciwy w górę,
v = ku patrzącemu na ikonę; chwyt (0, 0, 0) w pięści. na_luk() zamienia to na układ broni: (X, Y, Z) = (−v, y, s), czyli
cięciwa po −Z, strzał ku +Z (jak BB.luk). LukPx zamienia piksele pola broni na (s, y).
CIĘCIWA: część „cieciwa” (prosta rurka) → L.cieciwa_osobno: osobna siatka `Cieciwa` i zaczepy Cieciwa_Gora / _Dol /
_Srodek (środek na wysokości chwytu); w grze zastępują ją dwa odcinki. Kolor i świecenie: efekty["cieciwa"].
"""
import itertools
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
from swiat.postacie import bronie_gladkie_gory_wojownik as GW  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402
from swiat.postacie import bronie_gladkie_unique as U  # noqa: E402

_r = L._r
Siatka, norm, powloka, tuba = GW.Siatka, GW.norm, GW.powloka, GW.tuba
KLIPY = ("idle_luk", "chod_luk", "atak_luk", "strzal_luk", "wiwat_luk", "unik_luk", "trafienie_luk")
KAMERA_STRZALU = (-0.95, 0.18, 0.45)

SETY = {
    "gory_legenda_yeti": {"zestaw": "Skóra Yeti", "zestaw_en": "Yeti Hide", "rzadkosc": "legenda", "poziom": 50,
                          "bron": "Łuk Lawiny", "bron_en": "Avalanche Bow", "pochylenie": (-91.0, 97.0, -90.0, 202.0)},
    "gory_epik_skalnik": {"zestaw": "Skalnik", "zestaw_en": "Rockhopper", "rzadkosc": "epicki", "poziom": 48,
                          "bron": "Gwiżdżący Łuk", "bron_en": "Whistle Bow", "pochylenie": (-90.0, 97.0, -90.0, 200.0)},
    "gory_rzadki_wspinacz": {"zestaw": "Wspinacz", "zestaw_en": "Climber", "rzadkosc": "rzadki", "poziom": 45,
                             "bron": "Łuk z Karabinków", "bron_en": "Carabiner Bow", "pochylenie": (-90.0, 97.0, -90.0, 200.0)},
    "gory_zwykly_jodlujacy": {"zestaw": "Jodłujący", "zestaw_en": "Yodeler", "rzadkosc": "zwykly", "poziom": 43,
                              "bron": "Łuk z Rogu Alpejskiego", "bron_en": "Alphorn Bow", "pochylenie": (-90.0, 102.0, -90.0, 208.0)},
    "gory_zwykly_deskarz": {"zestaw": "Deskarz", "zestaw_en": "Snowboarder", "rzadkosc": "zwykly", "poziom": 41,
                            "bron": "Łuk z Deski", "bron_en": "Board Bow", "pochylenie": (-90.0, 97.0, -90.0, 200.0)},
}
BRONIE = {}


def bron(id_):
    def d(f):
        BRONIE[id_] = f
        return f
    return d


# =========================================================================== układ ikony i bryły łuków
class LukPx:
    """Piksele pola broni (900 × 900) → (s, y) w studach: oś y przez końce cięciwy dol → gora, s w prawo od niej (ku licu),
    zero w pikselu `chwyt`. K = stud na piksel; ks = spłaszczenie głębokości łuku; wyd = o ile studów ramiona są odsunięte
    od środka majdanu (dłuższy majdan, żeby pięść go objęła), majdan na ikonie sięga `maj` pikseli od chwytu."""

    def __init__(self, dol, gora, chwyt, K, ks=1.0, wyd=0.0, maj=50.0):
        self.c, self.K, self.ks, self.wyd, self.maj = np.array(chwyt, float), K, ks, wyd, maj
        self.d = norm([gora[0] - dol[0], dol[1] - gora[1]])
        self.p = np.array([self.d[1], -self.d[0]])

    def __call__(self, x, y):
        v = np.array([x - self.c[0], self.c[1] - y])
        s, w = float(v @ self.p), float(v @ self.d)
        return s * self.K * self.ks, w * self.K + self.wyd * min(1.0, max(-1.0, w / self.maj))

    def lista(self, P):
        return np.array([self(*q) for q in P])


def na_luk(m):
    """Układ ikony (s, y, v ku patrzącemu) → układ broni (−v, y, s)."""
    for q in m.V:
        q[0], q[1], q[2] = -q[2], q[1], q[0]
    return m


def czysc(m, eps=2e-5):
    """Skleja pokrywające się wierzchołki i usuwa ściany bez pola (np. rowek pęknięcia o zerowej szerokości)."""
    mapa, V, nr = {}, [], []
    for p in m.V:
        k = tuple(int(round(v / eps / 5)) for v in p)
        if k not in mapa:
            mapa[k] = len(V)
            V.append(p)
        nr.append(mapa[k])
    F, T = [], []
    for f, t in zip(m.F, m.T):
        g = []
        for i in f:
            if nr[i] not in g:
                g.append(nr[i])
        if len(g) < 3:
            continue
        Q = [np.asarray(V[i]) for i in g]
        n = sum(np.cross(Q[k] - Q[0], Q[k + 1] - Q[0]) for k in range(1, len(Q) - 1))
        if float(np.linalg.norm(n)) < 1e-7:
            continue
        F.append(g)
        T.append(t)
    m.V, m.F, m.T = V, F, T
    return m


def krzywa(P, gest=2, ostre=()):
    """Gładka krzywa przez punkty kontrolne (Catmull–Rom, dowolny wymiar) → (punkty, numer kontrolny u każdego punktu).
    gest = odcinków na przedział (liczba albo lista na przedział); ostre = numery punktów, w których krzywa się łamie."""
    P = np.asarray(P, float)
    n = len(P)
    ile = [gest] * (n - 1) if isinstance(gest, int) else list(gest)
    gran = [0] + sorted(i for i in ostre if 0 < i < n - 1) + [n - 1]
    wyn, u = [], []
    for a, b in zip(gran[:-1], gran[1:]):
        Q = P[a:b + 1]
        for i in range(len(Q) - 1):
            p1, p2 = Q[i], Q[i + 1]
            p0 = Q[i - 1] if i else 2 * p1 - p2
            p3 = Q[i + 2] if i + 2 < len(Q) else 2 * p2 - p1
            for k in range(ile[a + i]):
                t = k / float(ile[a + i])
                wyn.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                                  + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
                u.append(a + i + t)
    wyn.append(P[-1])
    u.append(n - 1.0)
    return np.array(wyn), np.array(u)


def petla_sznura(c, os_s, a, b, r, ton, kosy=0.0, n=3.0, ile=14, K=6, faza=0.0, fala=0.0):
    """Zwój sznura wokół ramienia: pierścień (superelipsa n) o półosiach a (w płaszczyźnie łuku, kierunek os_s) i b (wzdłuż
    v), pochylony o kosy studów na boku; r = promień sznura. c = środek (s, y)."""
    E = np.array([os_s[0], os_s[1], 0.0]) / max(1e-9, math.hypot(*os_s))
    N, V = np.array([-E[1], E[0], 0.0]), np.array([0.0, 0.0, 1.0])
    C = np.array([c[0], c[1], 0.0])

    def pkt(t):
        co, si = math.cos(t), math.sin(t)
        x, z = [math.copysign(abs(w) ** (2.0 / n), w) for w in (co, si)]
        return C + E * a * x + V * b * z + N * (kosy * x + fala * math.sin(2 * t))
    pier = []
    for i in range(ile):
        t = 2 * math.pi * i / ile + faza
        p, st = pkt(t), norm(pkt(t + 0.02) - pkt(t - 0.02))
        e = norm(p - C - N * float((p - C) @ N))
        e = norm(e - st * float(e @ st))
        w = np.cross(st, e)
        pier.append([p + (e * math.cos(2 * math.pi * k / K) + w * math.sin(2 * math.pi * k / K)) * r for k in range(K)])
    return powloka(pier, ton, petla=True)


def dolacz(m, x, p):
    """Dokłada do Siatki m bryłę x zbudowaną wokół zera, przesuniętą o p (znak objętości w powloka() liczy się od podstawy)."""
    k = len(m.V)
    for v in x.V:
        m.w((v[0] + p[0], v[1] + p[1], v[2] + p[2]))
    m.F += [[i + k for i in f] for f in x.F]
    m.T += x.T
    return m


def kosmyk(m, baza, kier, bok, dl, szer, grub, wyg, tony, wys=0.0):
    """Kosmyk futra: spiczasty, pulchny listek od `baza` w kierunku `kier`, szeroki wzdłuż `bok`, odgięty o wyg·długość na
    zewnątrz. tony = (grzbiet jasny, boki, spód)."""
    kier, bok = norm(kier), norm(bok)
    nz = norm(np.cross(bok, kier))
    pier = []
    for t, w, g in ((0.0, 0.62, 0.9), (0.30, 1.0, 1.0), (0.64, 0.74, 0.72)):
        c = kier * dl * t + nz * dl * wyg * t * t
        pier.append([c + bok * szer * w * x + nz * grub * g * z for x, z in ((1.0, 0.0), (0.42, 0.95), (-0.42, 0.95), (-1.0, 0.0), (0.0, -0.75))])
    czub = kier * dl + nz * dl * (wyg + wys)
    return dolacz(m, powloka(pier, lambda i, j: (tony[1], tony[0], tony[1] if i == 0 else tony[0], tony[2], tony[2])[j], konce=(False, True),
                             czubki=(None, czub)), baza)


def sopel(m, baza, czub, r, tony, r2=None, K=6, skret=0.0):
    """Sopel: graniasty stożek od `baza` do `czub` (przekrój r × r2), lekko wypukły, z krawędziami — tony na kolumnę."""
    b, c = np.asarray(baza, float), np.asarray(czub, float)
    c = c - b
    d = norm(c)
    e = norm(np.cross(d, (0.0, 0.0, 1.0)))
    f = np.cross(e, d)
    r2 = r2 or r
    pier = []
    for t, w in ((0.0, 1.0), (0.32, 0.86), (0.70, 0.50)):
        pier.append([c * t + (e * r * math.cos(a) + f * r2 * math.sin(a)) * w
                     for a in [2 * math.pi * k / K + skret for k in range(K)]])
    return dolacz(m, powloka(pier, lambda i, j: tony[j % len(tony)], konce=(False, True), czubki=(None, c)), b)


def plyta(kontur, h, faza, ton_kraw, ton_lica, srodek=None, wyp=0.006, v0=0.0):
    """Płyta w płaszczyźnie łuku o grubości 2h (kamień, klamra): obrys [(s, y), …], skos szeroki na `faza`, lico lekko
    wypukłe (wachlarz ze środka — obrys gwiaździsty względem `srodek`). ton_kraw(j, rodzaj „skos” | „bok”) i ton_lica(j)."""
    O = np.asarray(kontur, float)
    if GW._pole2(O) < 0:
        O = O[::-1]
    W = GW.odsun(O, faza)
    sr = np.asarray(srodek if srodek is not None else O.mean(0), float)
    n = len(O)
    pier = [[(p[0], p[1], v0 + v) for p in Q] for Q, v in ((W, -h), (O, -h + faza * 0.8), (O, h - faza * 0.8), (W, h))]
    m = powloka(pier, lambda i, j: ton_kraw(j, "bok" if i == 1 else "skos"), konce=(False, False))
    for zn in (-1, 1):
        c = m.w((sr[0], sr[1], v0 + zn * (h + wyp)))
        w = [m.w((p[0], p[1], v0 + zn * h)) for p in W]
        for j in range(n):
            m.s((w[j], w[(j + 1) % n], c), ton_lica(j), (0, 0, zn))
    return m


def kier_krawedzi(kontur):
    """Normalne krawędzi obrysu (na zewnątrz, przeciwnie do zegara) → tablica (n, 2) w kolejności używanej przez plyta()."""
    O = np.asarray(kontur, float)
    if GW._pole2(O) < 0:
        O = O[::-1]
    e = np.roll(O, -1, 0) - O
    return np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(e, axis=1))[:, None]


def krysztal(m, baza, czub, r, tony, r2=None, K=6, skret=0.3, ramiona=(0.42, 0.74), przes=(0.0, 0.0)):
    """Kryształ lodu: graniasty słupek zwężony do ostrego czubka, przesuniętego o `przes` promieni — tony na kolumnę."""
    c = np.asarray(czub, float) - np.asarray(baza, float)
    d = norm(c)
    e = norm(np.cross(d, (0.0, 0.0, 1.0)))
    f = np.cross(e, d)
    r2 = r2 or r
    pier = []
    for t, w in ((0.0, 0.86), (ramiona[0], 1.0), (ramiona[1], 0.66)):
        q = e * r * przes[0] * t + f * r2 * przes[1] * t
        pier.append([c * t + q + (e * r * math.cos(a) + f * r2 * math.sin(a)) * w for a in [2 * math.pi * k / K + skret for k in range(K)]])
    return dolacz(m, powloka(pier, lambda i, j: tony[(j + (1 if i == 2 else 0)) % len(tony)], konce=(False, True), czubki=(None, c)), baza)


def zwoje(r, gr, tony, x_y=None, kol=12, rowek=0.007, pulch=0.010):
    """Pulchne zwoje owijki majdanu: gr = [(y, skos), …] granic zwojów (o jeden więcej niż zwojów), skos = o ile granica
    wznosi się na boku; między zwojami ciemny rowek. tony = (jasny, baza, cień, rowek); x_y(y) = oś majdanu."""
    x_y = x_y or (lambda y: 0.0)
    rz = [(gr[0][0], 0.0, r * 0.88)]
    for (a, sa), (b, sb) in zip(gr[:-1], gr[1:]):
        rz += [(a + rowek, sa, r), ((a + b) / 2, (sa + sb) / 2, r + pulch), (b - rowek, sb, r), (b, sb, r * 0.90)]
    kt = [2 * math.pi * (j + 0.5) / kol for j in range(kol)]
    pier = [[(x_y(y) + rr * math.cos(t), y + sk * math.cos(t), rr * math.sin(t)) for t in kt] for y, sk, rr in rz]

    def ton(i, j):
        if i % 4 in (0, 3):
            return tony[3]
        k = 360.0 * (j + 1.0) / kol % 360                         # 0° = lico, 90° = przód ikony, 180° = ku cięciwie
        if 60 < k < 125 or 235 < k < 300:
            return tony[0] if i % 4 == 1 else tony[1]
        return tony[2] if k < 30 or k > 330 else tony[1]
    return powloka(pier, ton)


def zwezenie(Q):
    """Droga wzdłuż łamanej 0…1."""
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(np.asarray(Q), axis=0), axis=1))]
    return d / d[-1]


def cieciwa(g, d, r=0.013):
    """Prosta cięciwa: g i d = (s, y) zaczepów; środek na wysokości chwytu (y = 0)."""
    s0 = g[0] + (d[0] - g[0]) * g[1] / (g[1] - d[1])
    return BB.rurka("cieciwa", [[0.0, _r(g[1]), _r(g[0])], [0.0, 0.0, _r(s0)], [0.0, _r(d[1]), _r(d[0])]], r, "cieciwa", konce=("plaski", "plaski"), segm=6)


def ujecia(kat=40.0):
    """przod = jak na ikonie (cięciwa z lewej; kat = przechył łuku na ikonie), bok = druga strona, trzy_czwarte = od lica (grubość łuku)."""
    return [{"nazwa": "przod", "obrot": BB.widok((0, 90, 0), (0, 0, -kat)), "kamera": (0.0, 0.05, 1.0)},
            {"nazwa": "bok", "obrot": BB.widok((0, -90, 0), (0, 0, kat)), "kamera": (0.0, 0.05, 1.0)},
            {"nazwa": "trzy_czwarte", "obrot": BB.widok((0, 35, 0), (0, 0, -0.75 * kat)), "kamera": (0.0, 0.05, 1.0)}]


def opis_luku(id_, paleta, czesci, g, d, kolor_c, budzet=4300, siatki=None, ef=None, swieci=False, r_c=0.013, kat=40.0):
    s = SETY[id_]
    paleta = dict(paleta, cieciwa=kolor_c)
    o = {"id": id_, "klucz": id_, "paleta": paleta, "budzet": budzet, "czesci": czesci + [cieciwa(g, d, r_c)],
         "zaczep": "LeftGripAttachment", "skala_px": 1.0, "ujecia": ujecia(kat), "siatki": dict({id_: {"budzet": budzet}}, **(siatki or {}))}
    ef = ef or L.efekty_wzor(id_, s["bron"], s["zestaw"], "zwiadowca", "FFFFFF", "FFFFFF", "", {}, {}, 0.5)
    ef["rzadkosc"] = GW.RZADKOSCI[s["rzadkosc"]][0]
    o["efekty"] = ef
    o = L.cieciwa_osobno(o, id_)
    o["efekty"]["cieciwa"].update({"kolor": kolor_c, "swieci": bool(swieci)})
    return o


def smuga_strzalu(s_c):
    return {"Efekt_Smuga0": L.zaczep((0.0, 0.0, s_c + 0.03), (0, 0, 0), "początek smugi strzału: cięciwa w majdanie"),
            "Efekt_Smuga1": L.zaczep((0.0, 0.0, 0.5), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")}


# =========================================================================== SKÓRA YETI (legenda): Łuk Lawiny
CYJAN, CYJAN2 = "5CF5F0", "E2FFFE"


@bron("gory_legenda_yeti")
def luk_lawiny():
    """Łuk Lawiny: ramiona z ciemnego łupka oblane od lica grubą bryłą lodu (osobny stopień i jasne krawędzie, ostry
    narożnik przy majdanie), rysy w łupku jako rowki, pod lodem sześć sopli, na górnym ramieniu śnieg. Majdan w czerwonej
    skórze między dwoma kołnierzami futra. Świecą zwoje sznura na końcach (Swiec_Zwoje) i cięciwa."""
    ik = LukPx((208, 700), (643, 180), (563, 548), 0.0024, ks=0.92, wyd=0.035)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(na_luk(czysc(m)).czesc(nazwa, **kw))

    # --- ramiona: stacje (A = krawędź łupka od cięciwy, B = granica łupek/lód, C = krawędź lodu), od końca do majdanu
    gora = [((735, 62), (750, 72), (758, 80)), ((710, 70), (727, 85), (744, 98)), ((686, 78), (702, 99), (733, 112)),
            ((669, 102), (694, 119), (723, 128)), ((653, 135), (687, 139), (712, 148)), ((641, 165), (679, 168), (707, 171)),
            ((638, 192), (677, 197), (708, 194)), ((647, 226), (687, 233), (717, 222)), ((659, 258), (701, 262), (731, 254)),
            ((670, 290), (711, 303), (745, 303)), ((674, 320), (711, 330), (752, 340)), ((670, 350), (710, 355), (756, 377)),
            ((659, 377), (707, 388), (759, 415)), ((636, 403), (703, 413), (759, 461)), ((613, 428), (686, 431), (728, 482)),
            ((595, 452), (655, 452), (697, 490)), ((580, 480), (630, 480), (655, 508)), ((576, 497), (606, 506), (622, 526))]
    dol = [((131, 816), (140, 827), (148, 834)), ((131, 788), (150, 800), (163, 819)), ((139, 750), (163, 770), (176, 804)),
           ((154, 731), (176, 761), (186, 795)), ((179, 718), (190, 754), (203, 782)), ((206, 705), (213, 746), (224, 770)),
           ((250, 693), (245, 736), (251, 769)), ((280, 699), (273, 735), (283, 773)), ((305, 706), (307, 742), (318, 778)),
           ((333, 709), (340, 752), (350, 788)), ((366, 704), (367, 756), (385, 797)), ((388, 696), (390, 752), (414, 788)),
           ((411, 669), (420, 735), (450, 776)), ((434, 640), (453, 723), (488, 757)), ((448, 626), (480, 708), (523, 742)),
           ((459, 612), (490, 673), (529, 707)), ((480, 597), (505, 640), (535, 665)), ((502, 580), (522, 604), (550, 622))]
    # rowki rys: stacja → (ułamek drogi A–B, półszerokość w pikselach)
    rysy = {"gora": {8.7: (0.18, 0.0), 9.3: (0.30, 3.6), 10: (0.42, 4.4), 11: (0.52, 4.6), 12: (0.55, 4.6), 12.6: (0.42, 4.6), 13: (0.36, 4.2),
                     13.6: (0.42, 3.4), 14.2: (0.5, 0.0)},
            "dol": {9.6: (0.80, 0.0), 10.4: (0.72, 4.0), 11: (0.62, 4.6), 11.6: (0.52, 4.6), 12.2: (0.36, 4.6), 12.8: (0.24, 4.0), 13.4: (0.12, 0.0)}}
    H_CTRL = [15, 22, 29, 34, 37, 38, 39, 40, 41, 42, 43, 44, 46, 46, 44, 40, 33, 26]             # półgrubość łupka (v), piksele
    NAROZNIK = {"gora": 13, "dol": 14}

    def ramie(nazwa, st):
        na = NAROZNIK[nazwa]
        W = np.array([np.r_[ik(*a), ik(*b), ik(*c), h * K] for (a, b, c), h in zip(st, H_CTRL)])
        gest = [2 if i in (3, 5, 6, 8, 10, 11, 12) else 1 for i in range(len(st) - 1)]
        P, u = krzywa(W, gest, ostre=(2, na) + ((10,) if nazwa == "dol" else ()))
        kl = sorted(rysy[nazwa])
        pier = []
        for q, t in zip(P, u):
            A, B, C, h = q[:2], q[2:4], q[4:6], q[6]
            hl = h * float(np.interp(t, [0, 3, na, 17], [1.02, 1.10, 1.17, 1.0]))
            fr = float(np.interp(t, kl, [rysy[nazwa][k][0] for k in kl]))
            wr = float(np.interp(t, kl, [rysy[nazwa][k][1] for k in kl])) * K if kl[0] < t < kl[-1] else 0.0
            dl = max(1e-6, float(np.linalg.norm(B - A)))
            f0, f1 = max(0.27, fr - wr / dl), max(0.27, fr + wr / dl)
            fc = (f0 + f1) / 2
            bok = [(A, 0.48 * h), (A + (B - A) * 0.26, h), (A + (B - A) * f0, h), (A + (B - A) * fc, h - 1.7 * wr), (A + (B - A) * f1, h),
                   (B, 0.97 * h), (B, hl), (B + (C - B) * 0.20, 1.04 * hl), (B + (C - B) * 0.68, 0.99 * hl), (C, 0.44 * hl)]
            pier.append([(p[0], p[1], v) for p, v in bok] + [(p[0], p[1], -v) for p, v in bok[::-1]])
        n = len(pier[0])
        # tony lodu wzdłuż ramienia: (krawędź przy łupku, płyta, skos lica, lico)
        def lod(t):
            if nazwa == "gora":
                if t < 8.6:
                    return "lod_cc", "lod_c", "lod_jj", "lod_j"
                return ("lod_jj", "lod_j", "lod_jj", "lod_j") if t < na else ("lod", "lod_c", "lod_c", "lod")
            if t < 3:
                return "lod_cc", "lod_c", "lod_j", "lod_j"
            return ("lod", "lod_c", "lod_j", "lod_j") if t < na else ("lod_jj", "lod", "lod_jj", "lod_j")

        def ton(i, j):
            t = (u[i] + u[i + 1]) / 2.0
            j = min(j, n - 2 - j) if j < n - 1 else 99
            if j == 99:
                return "lupek_j"
            kr, pl, sk, li = lod(t)
            if j == 7:                                                        # płyta lodu: ukośne przejście w jaśniejszy błysk
                if nazwa == "gora" and 8.6 < t < 9.6:
                    return ("/", "lod", "lod_j")
                if nazwa == "dol" and na - 1.0 < t < na:
                    return ("/", "lod_c", "lod")
            return ("lupek_j", "lupek", "rysa", "rysa", "lupek", "lod_cc", kr, pl, sk, li)[j]
        dod(powloka(pier, ton), "ramie " + nazwa, ostre=32)
    ramie("gora", gora)
    ramie("dol", dol)

    # --- sople (kierunek z ikony: w dół ekranu), na przemian lekko przed i za płaszczyzną łuku
    m = Siatka()
    ts = ("lod_j", "lod_jj", "lod_j", "lod", "lod_c", "lod")
    for (x0, y0), (x1, y1), r, v in (((268, 756), (268, 846), 20, 14), ((307, 760), (308, 818), 16, -18), ((427, 770), (428, 818), 17, -16),
                                     ((477, 746), (474, 848), 21, 12), ((702, 470), (703, 534), 15, -20), ((735, 462), (735, 566), 20, 12)):
        b, c = ik(x0, y0), ik(x1, y1)
        sopel(m, (b[0], b[1], v * K), (c[0], c[1], v * K * 0.8), r * K, ts, r2=r * K * 1.25)
    dod(m, "sople", ostre=30)

    # --- śnieg na górnym ramieniu: gruby wałek przewieszony przez krawędź lodu, z jęzorami po obu bokach
    sn = [(709, 216, 5, 30), (715, 228, 13, 45), (720, 248, 18, 54), (727, 268, 22, 57), (731, 288, 23, 60), (739, 306, 21, 57), (746, 322, 19, 60),
          (753, 340, 17, 63), (757, 356, 14, 58), (759, 370, 5, 38)]
    Q, _u = krzywa([np.r_[ik(x + 5, y), a * 1.28 * K, b * 1.05 * K] for x, y, a, b in sn], [1, 1, 2, 2, 2, 2, 2, 1, 1])
    kt = [360.0 * j / 14 for j in range(14)]                      # 0° = ku łupkowi, 90° = ku patrzącemu, 180° = lico

    def ton_sn(i, j):
        k = 360.0 * (j + 0.5) / 14
        k = min(k, 360 - k)
        return "snieg_cc" if k < 30 else ("snieg_c" if k < 80 else ("snieg_b" if k < 105 else "snieg"))
    dod(tuba(Q[:, :2], Q[:, 2], Q[:, 3], kt, ton_sn, n=2.5), "snieg")
    for x0, y0, x1, y1, r, zn in ((712, 262, 700, 292, 11, 1), (727, 318, 722, 352, 10, 1), (708, 250, 697, 276, 10, -1), (735, 330, 731, 362, 11, -1)):
        a, b = np.array(ik(x0, y0)), np.array(ik(x1, y1))
        P = [np.r_[a + (b - a) * t, w * r * K] for t, w in ((-0.35, 0.75), (0.2, 1.0), (0.62, 0.95), (0.92, 0.6), (1.04, 0.1))]
        dod(tuba([p[:2] for p in P], [p[2] for p in P], [p[2] * 0.72 for p in P], [60.0 * j for j in range(6)],
                 lambda i, j: "snieg_c" if i > 2 or j in (0, 5) else "snieg_b", z=zn * 51 * K), "jezor sniegu")

    # --- futro: dwa kołnierze, każdy z zewnętrznego i wewnętrznego wieńca kosmyków, odchylone od majdanu
    for zn, (sx, sy) in ((1, (598, 503)), (-1, (530, 594))):
        c = ik(sx, sy)
        m = Siatka()
        for ile, kat, dl, sz, r0, faza, tn, odsu in ((7, 27, 84, 27, 20, 25.7, ("futro", "futro_c", "futro_cc"), 0),
                                                    (10, 60, 70, 24, 19, 0.0, ("futro", "futro_b", "futro_cc"), -10)):
            for k in range(ile):
                fi = math.radians(360.0 * k / ile + faza)
                e = np.array([math.cos(fi), 0.0, math.sin(fi)])
                a = np.array([0.0, float(zn), 0.0])
                ka = math.radians(kat + 5 * math.sin(3 * fi + 1))
                dlk = dl * K * (0.94 + 0.13 * math.sin(3 * fi + zn) + 0.07 * (-1) ** k)
                kosmyk(m, np.array([c[0], c[1] + zn * odsu * K, 0.0]) + e * r0 * K, a * math.cos(ka) + e * math.sin(ka),
                       np.cross(a, e) + (0.22 * (-1) ** k) * a, dlk, sz * K, 13 * K, 0.10 + 0.09 * (k % 3), tn)
        # podstawa kołnierza: niski stożek pod kosmykami, żeby między nimi nie było prześwitu
        dod(m, "futro %+d" % zn)

    # --- majdan: czerwona skóra z ciemnymi, krzyżującymi się rowkami
    y1, y0 = ik(598, 503)[1], ik(530, 594)[1]
    dod(GW.owijka(0.084, y0 - 0.012, y1 + 0.012, 5, ("skora_j", "skora", "skora_c", "skora_cc"), nachyl=0.024, naprzem=True, kol=10,
                  rowek=0.008), "majdan")

    # --- świecące zwoje sznura na końcach cięciwy
    zw = []
    for st, u0 in ((gora, 4.35), (dol, 4.45)):
        for k, (du, kosy) in enumerate(((-0.28, 0.016), (0.34, -0.016))):
            t = u0 + du
            i = int(t)
            A, B, C = [np.array(ik(*st[i][q])) * (1 - t + i) + np.array(ik(*st[i + 1][q])) * (t - i) for q in range(3)]
            h = float(np.interp(t, range(18), H_CTRL)) * 1.12 * K
            zw.append(na_luk(petla_sznura((A + C) / 2, C - A, float(np.linalg.norm(C - A)) / 2 + 0.010, h + 0.010, 0.0155,
                                          lambda i, j: "neon", kosy=kosy * (1 if st is gora else -1), n=3.4, ile=14, K=5)).czesc("zwoj"))
    cz += L.swiec(zw, "Swiec_Zwoje")

    paleta = dict(GW.SNIEG)
    paleta.update({"lupek": "566179", "lupek_j": "8B95AE", "rysa": "262C42", "lod": "5CB8EA", "lod_j": "84DDF9", "lod_jj": "DDF9FF",
                   "lod_c": "3E8CD2", "lod_cc": "245C93", "futro": "FBF9FF", "futro_b": "EAE4F8", "futro_c": "D8CFEE", "futro_cc": "AFA3D8",
                   "skora": "D9453F", "skora_j": "F2705A", "skora_c": "9E2742", "skora_cc": "4A1428", "neon": CYJAN})
    g, d = ik(643, 180), ik(208, 700)
    nar = ik(745, 440)
    zac = {"Efekt_Orbita": L.zaczep((0.0, 0.0, 0.05), (0, 0, 0), "majdan; rozbłysk śniegu przy strzale (krytyk)"),
           "Efekt_Iskry": L.zaczep((0.0, nar[1], nar[0]), (0, 0, 0), "narożnik lodu górnego ramienia: płatki śniegu i mroźna para (aura)")}
    zac.update(smuga_strzalu(g[0]))
    ef = L.efekty_wzor("gory_legenda_yeti", "Łuk Lawiny", SETY["gory_legenda_yeti"]["zestaw"], "zwiadowca", CYJAN, CYJAN2,
                       "aura,puls,smuga,krytyk", zac, {"Swiec_Zwoje": {"neon": CYJAN, "puls": 0.6}}, 0.55)
    return opis_luku("gory_legenda_yeti", paleta, cz, g, d, CYJAN, 4300, {"Swiec_Zwoje": {"budzet": 900, "neon": CYJAN}}, ef,
                     swieci=True, r_c=0.015)


# =========================================================================== SKALNIK (epicki): Gwiżdżący Łuk
LOD_K = {"kr": "9FE3F3", "kr_j": "D6FBFD", "kr_jj": "F6FFFF", "kr_c": "74BEDF", "kr_cc": "4E93C0"}


@bron("gory_epik_skalnik")
def gwizdzacy_luk():
    """Gwiżdżący Łuk: drewniane łęczysko ze słojami, od lica po trzy zachodzące na siebie płyty łupka na ramię (nacięcia
    pęknięć w obrysie, jasne krawędzie od lica, ciemne od cięciwy), na końcach po dwa kryształy lodu, czerwone sznury
    i pulchna owijka majdanu. Złoty gwizdek z wycięciem wisi na podwójnym sznurku po stronie cięciwy, nad pięścią
    (na ikonie — na wysokości majdanu, czyli w środku łapy)."""
    ik = LukPx((305, 727), (435, 163), (527, 470), 0.0027, ks=0.88, wyd=0.03, maj=66)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(na_luk(czysc(m)).czesc(nazwa, **kw))

    # --- łęczysko: środek (x, y), półszerokość w płaszczyźnie i półgrubość (v) w pikselach
    gora = [(443, 138, 17, 18), (452, 152, 20, 21), (472, 176, 21, 22), (498, 198, 22, 23), (523, 222, 22, 24), (541, 250, 22, 25),
            (551, 285, 22, 26), (554, 320, 23, 27), (552, 350, 24, 28), (547, 378, 26, 29), (541, 405, 28, 30), (537, 425, 26, 28)]
    dol = [(305, 748, 17, 18), (316, 737, 20, 21), (352, 719, 22, 22), (392, 703, 22, 23), (430, 684, 23, 24), (460, 658, 24, 25),
           (480, 628, 25, 26), (494, 598, 27, 28), (506, 570, 30, 30), (511, 545, 30, 30), (516, 522, 26, 28)]
    kt = [0, 34, 60, 69, 96, 104, 140, 200, 256, 264, 291, 300, 326]
    slo = {2: "dr_cc", 4: "dr_cc", 8: "dr_cc", 10: "dr_cc"}           # wąskie kolumny = rysy słojów
    for nazwa, st, zakr in (("gora", gora, {2: (2, 15), 4: (8, 19), 8: (4, 17), 10: (1, 10)}),
                            ("dol", dol, {2: (5, 18), 4: (1, 11), 8: (2, 13), 10: (7, 17)})):
        P, _u = krzywa([np.r_[ik(x, y), a * K, b * K] for x, y, a, b in st], 2)

        def ton(i, j, zakr=zakr):
            if j in slo:
                a, b = zakr[j]
                baza = "dr_j" if j in (4, 10) else "dr"
                return ("/", baza, slo[j]) if i == a else (("\\", slo[j], baza) if i == b else (slo[j] if a < i < b else baza))
            return ("dr_c", "dr_j", None, "dr_j", None, "dr", "dr_c", "dr", None, "dr_j", None, "dr_j", "dr_c")[j]
        dod(tuba(P[:, :2], P[:, 2], P[:, 3], kt, ton, n=2.3), "leczysko " + nazwa)

    # --- płyty łupka (od końca do majdanu coraz grubsze, każda następna zachodzi na poprzednią)
    PL = [([(499, 152), (553, 195), (566, 222), (561, 252), (541, 241), (501, 206), (495, 178)], 34),
          ([(560, 190), (587, 227), (604, 261), (612, 290), (592, 320), (562, 308), (541, 241), (546, 212)], 40),
          ([(608, 259), (621, 288), (626, 322), (626, 336), (609, 330), (625, 347), (621, 380), (611, 415), (590, 396), (559, 366),
            (560, 344), (576, 337), (560, 330), (561, 312), (582, 287)], 46),
          ([(379, 706), (440, 683), (458, 700), (446, 734), (407, 747), (402, 728), (396, 750), (364, 758)], 34),
          ([(441, 673), (485, 631), (510, 645), (506, 685), (472, 717), (436, 743), (436, 706)], 40),
          ([(507, 585), (543, 573), (533, 603), (553, 569), (575, 565), (561, 625), (538, 667), (503, 699), (494, 665), (487, 632)], 46)]
    for nr, (kon, h) in enumerate(PL):
        O = ik.lista(kon)
        N = kier_krawedzi(O)
        n = len(O)
        O2 = O if GW._pole2(O) > 0 else O[::-1]
        e = np.roll(O2, -1, 0) - O2
        obr = [float(e[j - 1][0] * e[j][1] - e[j - 1][1] * e[j][0]) < 0 for j in range(n)]                # wklęsły wierzchołek = dno nacięcia

        def kr(j, rodz, N=N, obr=obr, n=n):
            if obr[j] or obr[(j + 1) % n]:
                return "lup_cc"
            k = N[j][0]                                                              # jasno od lica, ciemno od cięciwy i końca
            if rodz == "bok":
                return "lup_j" if k > 0.6 else ("lup_c" if k < 0.3 else "lup")
            return "lup_jj" if k > 0.6 else ("lup_c" if k < 0.45 else "lup_j")
        dod(plyta(O, h * K, 8.5 * K, kr, lambda j: "lup", wyp=0.0), "plyta %d" % nr, ostre=20)

    # --- kryształy lodu na końcach
    m = Siatka()
    ton_k = ("kr_j", "kr", "kr_c", "kr", "kr_jj", "kr_cc")
    for (x0, y0), (x1, y1), r, v, sk in (((445, 146), (475, 54), 23, 0, 0.25), ((478, 160), (488, 102), 16, 5, 0.7),
                                         ((303, 744), (297, 846), 23, 0, 0.25), ((338, 738), (336, 810), 17, -5, 0.7)):
        b, c = ik(x0, y0), ik(x1, y1)
        krysztal(m, (b[0], b[1], v * K), (c[0], c[1], v * K), r * K, ton_k, r2=r * K * 1.05, skret=sk)
    dod(m, "krysztaly", ostre=20)

    # --- czerwone sznury: przy kryształach i przy dużych płytach
    m = Siatka()
    for (x, y), (nx, ny), a, b, r in (((448, 147), (1.0, 0.62), 22, 23, 6.5), ((453, 157), (1.0, 0.70), 22, 24, 6.5),
                                      ((309, 743), (0.55, 1.0), 22, 23, 6.5), ((321, 737), (0.50, 1.0), 23, 24, 6.5),
                                      ((551, 345), (1.0, -0.06), 27, 31, 7.5), ((549, 361), (1.0, -0.04), 28, 32, 7.5),
                                      ((484, 618), (1.0, 0.55), 28, 31, 7.5), ((491, 603), (1.0, 0.52), 29, 32, 7.5)):
        o = np.array(ik(x + nx, y + ny)) - np.array(ik(x, y))
        q = petla_sznura(ik(x, y), o, a * K, b * K, r * K, lambda i, j: ("cz", "cz_j", "cz", "cz_c", "cz_c")[j], n=2.4, ile=12, K=5)
        dolacz(m, q, (0, 0, 0))
    dod(m, "sznury")

    # --- majdan: pulchna owijka z czerwonej skóry
    ya, yb = ik(513, 538)[1], ik(541, 408)[1]
    x0, x1 = ik(513, 538)[0], ik(541, 408)[0]
    gr = [(ya + (yb - ya) * t, sk) for t, sk in ((0, 0), (0.13, 0.004), (0.30, 0.022), (0.46, -0.020), (0.62, 0.016), (0.80, -0.006), (1.0, -0.004))]
    dod(zwoje(0.084, gr, ("cz_j", "cz", "cz_c", "cz_cc"), x_y=lambda y: x0 + (x1 - x0) * (y - ya) / (yb - ya)), "majdan")

    # --- gwizdek na podwójnym sznurku (strona cięciwy, nad pięścią)
    wz = np.array(ik(541, 268))                                      # węzeł na łęczysku
    q = petla_sznura(wz, np.array(ik(551, 264)) - wz, 26 * K, 29 * K, 5.0 * K, lambda i, j: ("cz", "cz_j", "cz", "cz_c", "cz_c")[j], n=2.4, ile=12, K=5)
    dod(q, "sznurek gwizdka 0")
    lewo = wz + np.array([-0.055, -0.002])
    gz = np.array([lewo[0] - 0.075, lewo[1] - 0.17])                    # środek bębenka gwizdka
    G = 0.0032
    ucho = gz + np.array([0.004, 25 * G])
    for k, zn in enumerate((1, -1)):
        pk, _u = krzywa([lewo + (0.02, 0.0), lewo + (-0.026, 0.004 + 0.010 * zn), lewo + (-0.062, -0.028 + 0.008 * zn), ucho + (0.0, 0.006)], 2)
        dod(tuba(pk, 4.6 * K, 4.6 * K, [72.0 * j for j in range(5)], lambda i, j: ("cz", "cz_j", "cz", "cz_c", "cz_c")[j], z=zn * 5.5 * K), "sznurek gwizdka %d" % (k + 1))
    kolo = [(23 * math.cos(math.radians(a)), 23 * math.sin(math.radians(a))) for a in range(-75, 181, 32)]
    obrys = [(-3, -24)] + kolo[1:] + [(-23.5, -7), (-12, -13), (-12, -20), (-24.5, -25), (-27, -56), (-9, -58)]
    ob = np.array([[gz[0] + x * G, gz[1] + y * G] for x, y in obrys])
    O2 = ob if GW._pole2(ob) > 0 else ob[::-1]
    ciemne = {len(kolo), len(kolo) + 1, len(kolo) + 2}                # ściany wycięcia (kolejność z obrysu, przeciwnie do zegara)
    Ng = kier_krawedzi(ob)

    def kg(j, rodz):
        if j in ciemne:
            return "gw_cc"
        k = Ng[j] @ np.array([-0.75, 0.66])
        return ("gw_jj" if rodz == "skos" else "gw_j") if k > 0.4 else ("gw_c" if k < -0.2 else "gw_j" if rodz == "skos" else "gw")
    dod(plyta(ob, 17 * G, 3.6 * G, kg, lambda j: "gw", srodek=gz + np.array([-7, -14]) * G, wyp=0.004), "gwizdek", ostre=35)
    m = Siatka()                                                    # denko bębenka: wypukły krążek po obu stronach
    for zn in (1, -1):
        n = 10
        pi = [[(gz[0] + r_ * G * math.cos(2 * math.pi * j / n), gz[1] + r_ * G * math.sin(2 * math.pi * j / n), zn * v * G) for j in range(n)]
              for r_, v in ((17, 15.0), (15, 20.5))]
        powloka(pi, lambda i, j: "gw_j" if i == 0 and 2 <= j <= 6 else "gw_c" if i == 0 else "gw_j", konce=(True, True), ton_konca="gw_j2", m=m)
    dod(m, "denko gwizdka", ostre=35)
    pier_u = petla_sznura(ucho, (1.0, 0.0), 7 * G, 7 * G, 2.6 * G, lambda i, j: "gw_j" if j < 2 else "gw_c", n=2.0, ile=8, K=4)
    dod(pier_u, "uszko")

    paleta = dict(LOD_K)
    paleta.update({"dr": "9A624B", "dr_j": "BD8460", "dr_c": "744438", "dr_cc": "4A2828", "lup": "676D8B", "lup_j": "8C95B4", 
                   "lup_jj": "B7C1DA", "lup_c": "4E4A69", "lup_cc": "2E2A44", "cz": "CB4744", "cz_j": "EF7462", "cz_c": "93303F",
                   "cz_cc": "4A1627", "gw": "DDA25C", "gw_j": "F0C583", "gw_j2": "D69A58", "gw_jj": "FFE9BE", "gw_c": "AC733F", "gw_cc": "3A2430"})
    g, d = ik(435, 163), ik(305, 727)
    kr1 = ik(470, 80)
    zac = {"Efekt_Orbita": L.zaczep((0.0, 0.0, 0.05), (0, 0, 0), "majdan; rozbłysk przy strzale"),
           "Efekt_Iskry": L.zaczep((0.0, kr1[1], kr1[0]), (0, 0, 0), "górny kryształ lodu: pojedyncze błyski")}
    zac.update(smuga_strzalu(g[0]))
    ef = L.efekty_wzor("gory_epik_skalnik", "Gwiżdżący Łuk", SETY["gory_epik_skalnik"]["zestaw"], "zwiadowca", "9FE3F3", "F6FFFF", "smuga",
                       zac, {}, 0.5)
    return opis_luku("gory_epik_skalnik", paleta, cz, g, d, "332B3B", 4400, None, ef, kat=13.0)


# =========================================================================== WSPINACZ (rzadki): Łuk z Karabinków
def nit(c, h, r, tony, K=12, wys=0.012):
    """Nit po obu stronach płyty (półgrubość h): ciemny pierścień i wypukły łebek; tony = (ciemny, łebek, błysk)."""
    m = Siatka()
    for zn in (1, -1):
        pier = [[(c[0] + q * math.cos(2 * math.pi * j / K), c[1] + q * math.sin(2 * math.pi * j / K), zn * (h + v)) for j in range(K)]
                for q, v in ((r * 1.5, -0.004), (r * 1.35, wys * 0.5), (r * 1.0, wys * 0.5), (r * 0.72, wys))]
        powloka(pier, lambda i, j: tony[0] if i < 2 else (tony[2] if 2 <= j <= 5 else tony[1]), konce=(False, True), ton_konca=tony[1], m=m)
    return m


@bron("gory_rzadki_wspinacz")
def luk_z_karabinkow():
    """Łuk z Karabinków: stalowe ramiona (jasny bok z dwoma ukośnymi błyskami, ciemniejszy skos od lica), pomarańczowe
    okucia z nitami i nasadki ze stalowymi hakami na końcach. W środku pomarańczowy karabinek: pięść trzyma jego tylny
    bok, przedni bok osłania łapę. Fioletowa lina w żółte cętki: po trzy zwoje wokół okucia i po trzy wokół karabinka."""
    ik = LukPx((190, 748), (664, 134), (510, 545), 0.0021, wyd=0.05, maj=60)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(na_luk(czysc(m)).czesc(nazwa, **kw))

    # --- stalowe ramiona: A = krawędź od cięciwy, B = podział bok / skos, C = krawędź od lica
    gora = [((682, 170), (706, 155), (728, 150)), ((688, 184), (711, 170), (734, 167)), ((706, 227), (736, 219), (759, 219)), ((717, 273), (755, 265), (774, 265)),
            ((722, 315), (763, 315), (782, 323)), ((717, 357), (760, 365), (782, 373)), ((704, 398), (750, 407), (773, 419)),
            ((689, 425), (743, 432), (762, 459)), ((676, 442), (728, 456), (742, 480))]
    dol = [((196, 755), (194, 780), (196, 800)), ((214, 758), (211, 785), (212, 806)), ((254, 768), (254, 797), (254, 817)), ((300, 776), (300, 808), (300, 828)),
           ((350, 774), (350, 814), (350, 833)), ((396, 762), (400, 806), (404, 826)), ((429, 746), (439, 790), (457, 807)),
           ((452, 725), (470, 776), (500, 788)), ((470, 708), (490, 760), (515, 768))]
    HS = [20, 22, 25, 27, 28, 28, 27, 26, 24]

    def ramie(nazwa, st):
        W = np.array([np.r_[ik(*a), ik(*b), ik(*c), h * K] for (a, b, c), h in zip(st, HS)])
        P, u = krzywa(W, [1, 2, 2, 3, 3, 2, 1, 1])
        pier = []
        for q in P:
            A, B, C, h = q[:2], q[2:4], q[4:6], q[6]
            bok = [(A, 0.42 * h), (A + (B - A) * 0.24, h), (B, 1.03 * h), (B + (C - B) * 0.10, 0.90 * h), (C, 0.40 * h)]
            pier.append([(p[0], p[1], v) for p, v in bok] + [(p[0], p[1], -v) for p, v in bok[::-1]])
        n = len(pier[0])
        i1 = int(np.argmin(np.abs(u - 3.9)))                          # dwa ukośne błyski na boku

        def ton(i, j):
            j = min(j, n - 2 - j) if j < n - 1 else 9
            if j == 1:
                return {i1 - 1: ("/", "st_jj", "st"), i1: ("/", "st", "st_jj"), i1 + 1: ("/", "st_jj", "st"),
                        i1 + 2: ("/", "st", "st_jj"), i1 + 3: ("/", "st_jj", "st")}.get(i, "st")
            return {0: "st_j", 2: "st_cc", 3: "st_c", 4: "st_t", 9: "st_j"}[j]
        dod(powloka(pier, ton), "ramie " + nazwa, ostre=28)
    ramie("gora", gora)
    ramie("dol", dol)

    # --- pomarańczowe okucia z nitami
    for nazwa, kon, sr, (nx, ny) in (
            ("gora", [(604, 462), (628, 435), (650, 426), (740, 432), (758, 471), (728, 512), (690, 494), (664, 496), (642, 516)], (688, 466), (712, 464)),
            ("dol", [(468, 656), (449, 675), (445, 690), (472, 773), (510, 784), (546, 746), (538, 729), (517, 711), (516, 688)], (495, 728), (494, 742))):
        O = ik.lista(kon)
        N = kier_krawedzi(O)

        def kr(j, rodz, N=N):
            k = N[j] @ np.array([-0.55, 0.83])
            return ("pom_j" if rodz == "skos" else "pom") if k > 0.25 else ("pom_c" if k < -0.35 or rodz == "bok" else "pom_s")
        h = 34 * K
        dod(plyta(O, h, 7 * K, kr, lambda j: "pom", srodek=ik(*sr), wyp=0.0), "okucie " + nazwa, ostre=25)
        dod(nit(ik(nx, ny), h, 9.5 * K, ("pom_cc", "st", "st_jj")), "nit " + nazwa, ostre=40)

    # --- nasadki i haki na końcach (środek x, y, półszerokość, półgrubość v)
    kt = [360.0 * j / 12 for j in range(12)]
    nasG = [(709, 184, 22, 25), (705, 171, 28, 31), (702, 158, 29, 32), (697, 141, 29, 32), (693, 122, 31, 32), (695, 106, 27, 28)]
    nasD = [(220, 781, 22, 25), (207, 777, 28, 31), (194, 777, 29, 32), (177, 779, 29, 32), (159, 784, 31, 32), (146, 791, 27, 28)]
    hakG = [(693, 114, 25, 26), (700, 98, 22, 22), (713, 85, 17, 17), (729, 76, 12, 12), (744, 70, 7, 7)]
    hakD = [(153, 786, 25, 26), (139, 794, 22, 22), (130, 807, 17, 17), (126, 822, 12, 12), (127, 835, 7, 7)]
    for nazwa, na, ha, cz_, zn in (("gora", nasG, hakG, (757, 67), 1), ("dol", nasD, hakD, (131, 846), -1)):
        Q = np.array([np.r_[ik(x, y), a * K, b * K] for x, y, a, b in na])

        def ton_n(i, j, zn=zn):
            k = 30.0 * (j + 0.5)
            wew = (k > 125 and k < 235) if zn > 0 else (k < 55 or k > 305)        # strona cięciwy: jasna
            zew = (k < 40 or k > 320) if zn > 0 else (140 < k < 220)
            return "pom_c" if i in (0, 4) else ("pom_c" if zew else ("pom_j" if wew else "pom"))
        dod(tuba(Q[:, :2], Q[:, 2], Q[:, 3], kt, ton_n, n=2.6), "nasadka " + nazwa, ostre=40)
        R, _u = krzywa([np.r_[ik(x, y), a * K, b * K] for x, y, a, b in ha], [1, 2, 2, 1])

        def ton_h(i, j, zn=zn):
            k = 36.0 * (j + 0.5)
            wew = (k > 105 and k < 255) if zn > 0 else (k < 75 or k > 285)
            return "st_jj" if wew and i < 4 else ("st_j" if wew else "st_c")
        c = ik(*cz_)
        dod(tuba(R[:, :2], R[:, 2], R[:, 3], [36.0 * j for j in range(10)], ton_h, n=2.2, czubki=(None, (c[0], c[1], 0.0))), "hak " + nazwa)

    # --- karabinek: zaokrąglona ramka z grubego pręta (tylny bok w pięści)
    sz, dl, rn = 116 * K, 0.185, 0.085                               # rozstaw boków, połowa długości, promień narożnika
    pk = []
    for (cx, cy), a0 in (((sz - rn, dl - rn), 0), ((rn, dl - rn), 90), ((rn, -dl + rn), 180), ((sz - rn, -dl + rn), 270)):
        pk += [(cx + rn * math.cos(math.radians(a0 + w)), cy + rn * math.sin(math.radians(a0 + w))) for w in (0, 30, 60, 90)]
        x0, y0 = pk[-1]
        if a0 in (90, 270):                                           # długi bok: dwa punkty pośrednie
            pk += [(x0, y0 * t) for t in (0.4, -0.4)]
    n = len(pk)

    def ton_k(i, j):
        k = 45.0 * (j + 0.5)                                       # 0° = na zewnątrz ramki
        if (i, j) in ((10, 1), (0, 1)):                               # podłużny ukośny błysk na dwóch narożnikach
            return ("/", "pom_jj", "pom")
        if (i, j) in ((11, 1), (1, 1)):
            return ("/", "pom", "pom_jj")
        return "pom_j" if k < 45 or k > 315 else ("pom_c" if 135 < k < 225 else "pom")
    dod(tuba(pk, 18 * K, 18 * K, [45.0 * j for j in range(8)], ton_k, petla=True), "karabinek")

    # --- lina: trzy zwoje wokół okucia i trzy wokół krótkiego boku karabinka (z każdej strony)
    def ton_l(i, j, f=0):
        if (i + f) % 3 == 1 and j == (0, 4)[((i + f) // 3) % 2]:
            return "zol"
        return ("fi_j", "fi_j", "fi", "fi_c", "fi")[j]
    m = Siatka()
    s0 = 62 * K
    for zn in (1, -1):
        for k in range(3):
            y = zn * (dl + 0.052 + 0.045 * k)
            q = petla_sznura((s0 + 0.004 * k, y), (1.0, 0.0), 37 * K, 38 * K, 12.5 * K, lambda i, j, k=k: ton_l(i, j, k), kosy=0.010, n=2.5, ile=12, K=5, faza=0.13)
            dolacz(m, q, (0, 0, 0))
        for k in range(3):
            q = petla_sznura((s0 + (k - 1) * 0.044, zn * (dl - 0.004)), (0.0, 1.0), 25 * K, 27 * K, 11 * K, lambda i, j, k=k: ton_l(i, j, k + 1), kosy=0.010 * zn,
                             n=2.2, ile=10, K=5, faza=0.2)
            dolacz(m, q, (0, 0, 0))
    dod(m, "lina")

    paleta = {"st": "AFC1CC", "st_j": "DCE8EE", "st_jj": "F6FCFF", "st_c": "8689AA", "st_cc": "4C4C68", "st_t": "70718F",
              "pom": "F98F22", "pom_j": "FFB952", "pom_jj": "FFEBBE", "pom_s": "EE7F24", "pom_c": "D65A2C", "pom_cc": "7E3320",
              "fi": "A358CC", "fi_j": "BC74E2", "fi_c": "7C3FA2", "zol": "FFCB4A"}
    g, d = ik(664, 134), ik(190, 748)
    return opis_luku("gory_rzadki_wspinacz", paleta, cz, g, d, "332B3B", 4400, kat=37.7)


# =========================================================================== JODŁUJĄCY (zwykły): Łuk z Rogu Alpejskiego
def rura(srodki, osie, r, K, ton, faza=0.0, **kw):
    """Okrągły przekrój wzdłuż krzywej w przestrzeni (s, y, v): 0° = w płaszczyźnie łuku na prawo od kierunku, 90° = ku
    patrzącemu; osie = kierunek każdego przekroju; K ścian."""
    pier = []
    for c, o, q in zip(srodki, osie, r):
        o = norm(o)
        a = norm(np.cross(o, (0.0, 0.0, 1.0)))
        b = np.cross(a, o)
        pier.append([np.asarray(c, float) + (a * math.cos(w) + b * math.sin(w)) * q
                     for w in (math.radians(faza + 360.0 * j / K) for j in range(K))])
    return powloka(pier, ton, **kw)


def smuga(m, P, r, t):
    """Wąska, wypukła smuga (słój, połysk) wzdłuż punktów 3D leżących na powierzchni: zwężona na końcach, w połowie zatopiona."""
    P = np.asarray(P, float)
    T = np.vstack([P[1] - P[0], P[2:] - P[:-2], P[-1] - P[-2]])
    n = len(P)
    rr = [r * (0.12 + 0.88 * math.sin(math.pi * i / (n - 1.0)) ** 0.8) for i in range(n)]
    dolacz(m, rura(P - P[0], T, rr, 6, lambda i, j: t), P[0])


@bron("gory_zwykly_jodlujacy")
def luk_z_rogu():
    """Łuk z Rogu Alpejskiego: cały łuk to drewniany róg — u góry ustnik i trzy zwoje sznura, dalej rura, która grubieje
    ku dołowi (jasna smuga od cięciwy, cień od lica, słoje), dwie wypukłe obejmy i szeroka czara z grubą wargą, zwrócona
    ku patrzącemu; wnętrze ciemne i naprawdę wydrążone. Pięść trzyma rurę między obejmami."""
    ik = LukPx((348, 680), (582, 180), (614, 552), 0.0023, ks=0.82, wyd=0.055, maj=60)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(na_luk(czysc(m)).czesc(nazwa, **kw))
    KOL = 16

    def tor(P, gest):
        """Punkty (x, y, promień px[, v px]) → środki 3D, osie, promienie, numery."""
        W = np.array([[*ik(q[0], q[1]), (q[3] if len(q) > 3 else 0.0) * K, q[2] * K] for q in P])
        Q, u = krzywa(W, gest)
        C = Q[:, :3]
        T = np.vstack([C[1] - C[0], C[2:] - C[:-2], C[-1] - C[-2]])
        return C, T, Q[:, 3], u

    def pas(j):
        """Numer paska wzdłuż rury: 0 = od strony cięciwy, 7 = od lica (obie strony łuku tak samo)."""
        return j if j < 8 else 15 - j
    PASY = ("dr", "dr_jj", "dr_j", "dr", "dr", "dr_c", "dr_cc", "dr_c")

    # --- ustnik i rura do czary
    C, T, R, _u = tor([(612, 70, 11), (605, 90, 17), (600, 118, 19), (601, 148, 20), (609, 175, 20), (621, 212, 21), (634, 256, 24), (645, 305, 26),
                       (653, 355, 28), (656, 405, 29), (653, 455, 30), (644, 500, 31), (629, 547, 32), (608, 597, 34), (579, 645, 37), (541, 688, 42),
                       (498, 722, 47), (452, 748, 54), (405, 761, 61), (366, 763, 66, 8), (334, 757, 72, 22)],
                      [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 1, 1])
    n0 = len(C)
    # --- czara: oś odchylona ku patrzącemu; warga i wydrążenie w jednej bryle z rurą
    o = np.array([*(np.array(ik(262, 757)) - np.array(ik(334, 742))), 0.0])
    o = norm(norm(o) * math.cos(math.radians(38)) + np.array([0.0, 0.0, math.sin(math.radians(38))]))
    c0 = np.array([*ik(298, 748), 36 * K])
    prof = [(-12, 84), (-4, 98), (8, 104), (20, 101), (26, 92), (23, 82), (14, 77), (-12, 66), (-42, 50), (-62, 30)]   # (wzdłuż osi, promień)
    CC = np.vstack([C, [c0 + o * a * K for a, _q in prof]])
    TT = np.vstack([T, [o] * len(prof)])
    TT[n0 - 1] = norm(norm(T[-1]) + 0.6 * o)
    RR = np.r_[R, [q * K for _a, q in prof]]

    def ton_czary(i, j):
        k = i - (n0 - 1)
        jj = pas(j)
        if k < 0:
            return PASY[jj]
        if k == 0:
            return "dr_c" if jj < 5 else "dr_cc"                     # rowek pod wargą
        if k <= 2:
            return ("dr", "dr_j", "dr_j", "dr", "dr", "dr_c", "dr_c", "dr_c")[jj]
        if k <= 5:
            return "dr_jj" if j in (0, 1, 2, 3, 4, 14, 15) else ("dr_j" if j in (5, 6, 12, 13) else "dr")
        return {6: "wn_j" if 5 <= j <= 10 else "wn", 7: "wn_j" if 5 <= j <= 10 else "wn", 8: "wn"}.get(k, "wn_c")
    dod(rura(CC, TT, RR, KOL, ton_czary, konce=(True, True), czubki=((*ik(614, 61), 0.0), None)), "rog", ostre=50)

    # --- słoje: ciemne wypukłe kreski wzdłuż rury po obu stronach łuku (odcinek i0–i1 numerów punktów, kąt od cięciwy)
    m = Siatka()
    for i0, i1, k0, k1, gr in ((5.4, 8.6, 118, 100, 3.4), (13.3, 15.0, 62, 74, 3.6), (13.9, 15.3, 100, 104, 3.2), (17.0, 19.2, 48, 58, 3.8), (17.3, 18.9, 84, 80, 3.4)):
        for zn in (1, -1):
            pk = []
            for t in np.linspace(0, 1, 7):
                w = i0 + (i1 - i0) * t
                c, o_, q = [np.array([np.interp(w, _u, np.asarray(X)[:, k]) for k in range(np.asarray(X).shape[1])]) for X in (C, T, R[:, None])]
                a = norm(np.cross(norm(o_), (0.0, 0.0, 1.0)))
                b = np.cross(a, norm(o_))
                k = math.radians(k0 + (k1 - k0) * t)
                pk.append(c + (a * math.cos(k) + b * math.sin(k) * zn) * float(q[0]) * 0.985)
            smuga(m, pk, gr * K, "dr_cc")
    dod(m, "sloje", ostre=180)

    # --- obejmy: wypukłe pierścienie z ciemnym rowkiem przy rurze
    def obejma(nazwa, x, y, dx, dy, r1, r2, sz):
        c = np.array([*ik(x, y), 0.0])
        w = norm(np.array([*(np.array(ik(x + dx, y + dy)) - np.array(ik(x, y))), 0.0]))
        pr = [(-1.25, -5), (-0.95, 5), (-0.55, 9), (0.35, 10), (0.85, 6), (1.2, -5)]
        rs = [((r1 + (r2 - r1) * (a + 1) / 2) + h) * K for a, h in pr]

        def ton(i, j):
            jj = pas(j)
            if i in (0, 4):
                return "dr_cc"
            if i == 2 and jj in (1, 2):
                return "dr_jj"
            return ("ob", "ob_j", "ob_j", "ob", "ob", "dr", "dr_c", "dr_c")[jj] if i < 3 else ("ob", "ob", "ob", "ob", "dr", "dr_c", "dr_c", "dr_cc")[jj]
        dod(rura([c + w * a * sz * K for a, _h in pr], [w] * len(pr), rs, KOL, ton), "obejma " + nazwa, ostre=60)
    obejma("gora", 646, 492, -14, 46, 34, 36, 19)
    obejma("dol", 508, 716, -42, 30, 48, 53, 25)

    # --- trzy zwoje sznura pod ustnikiem
    m = Siatka()
    for k, (x, y, q) in enumerate(((598, 138, 21), (601, 155, 22), (605, 172, 23))):
        q = petla_sznura(ik(x, y), (1.0, 0.0), q * K, (q + 1) * K, 10 * K, lambda i, j: ("zw_j", "zw_j", "zw_c", "zw_c", "zw")[j], kosy=0.006, n=2.0, ile=12, K=5, faza=0.13)
        dolacz(m, q, (0, 0, 0))
    dod(m, "zwoje")

    paleta = {"dr": "DDA45C", "dr_j": "ECBB74", "dr_jj": "FBD999", "dr_c": "B4763F", "dr_cc": "82523A", "ob": "E3AC63", "ob_j": "F3C883",
              "wn": "6B4329", "wn_j": "8E5C3A", "wn_c": "3E2716", "zw": "B08A3E", "zw_j": "DDB961", "zw_c": "5C431C"}
    g, d = ik(590, 172), ik(350, 688)
    return opis_luku("gory_zwykly_jodlujacy", paleta, cz, g, d, "2A2230", 4400, kat=25.1)


# =========================================================================== DESKARZ (zwykły): Łuk z Deski
@bron("gory_zwykly_deskarz")
def luk_z_deski():
    """Łuk z Deski: deska snowboardowa wygięta jak łęczysko — zaokrąglone noski zagięte ku cięciwie, lico i spód w ukośne
    tęczowe pasy (granice pasów to przekroje bryły), jasna krawędź i tęczowy bok. Deska jest skręcona wokół swojej osi,
    więc z boku widać i lico, i bok od strony strzału. Osiem śrub i dwa strzemiona wiązań od lica łuku."""
    ik = LukPx((212, 718), (574, 130), (505, 487), 0.0023, wyd=0.055, maj=70)
    K = ik.K
    cz = []

    def dod(m, nazwa, **kw):
        cz.append(na_luk(czysc(m)).czesc(nazwa, **kw))
    # przekroje: krawędź od cięciwy, krawędź od lica (piksele ikony), kolor pasa do następnego przekroju
    ST = [((611, 71), (645, 69), "nb"), ((591, 82), (673, 80), "nb"), ((578, 99), (694, 98), "nb"), ((571, 126), (709, 128), "nb"), ((570, 152), (716, 168), "nb"),
          ((571, 170), (715, 208), "blysk"), ((572, 180), (706, 252), "tu"), ((573, 192), (664, 322), "ro"), ((566, 224), (643, 354), "ro"), ((555, 257), (622, 387), "po"),
          ((544, 285), (603, 420), "po"), ((531, 314), (584, 454), "zo"), ((515, 347), (558, 489), "zo"), ((497, 382), (533, 525), "zi"), ((476, 417), (504, 573), "zi"),
          ((455, 452), (475, 620), "bl"), ((432, 488), (443, 679), "bl"), ((408, 522), (410, 737), "fi"), ((385, 557), (377, 773), "fi"), ((362, 590), (337, 801), "ro"),
          ((336, 624), (302, 815), "ro"), ((308, 652), (264, 818), "po"), ((268, 683), (228, 807), "po"), ((224, 706), (203, 791), "po"), ((197, 722), (188, 776), "po"),
          ((181, 742), (179, 761), "po")]
    BOK = ["bf"] * 7 + ["bf", "br", "br", "bc", "bc", "bo", "bo", "bz", "bz", "bt", "bn", "bn", "bn", "bf", "bf", "bf", "bf", "bf", "bf"]
    W, _u = krzywa([[*ik(*a), *ik(*b)] for a, b, _k in ST], 2)
    ST = [ST[min(int(q + 1e-6), len(ST) - 2)] for q in _u]
    BOK = [BOK[min(int(q + 1e-6), len(BOK) - 1)] for q in _u]
    A, B = W[:, :2], W[:, 2:]
    S = (A + B) / 2
    TT = np.vstack([S[1] - S[0], S[2:] - S[:-2], S[-1] - S[-2]])
    TT /= np.linalg.norm(TT, axis=1)[:, None]
    PP = np.stack([-TT[:, 1], TT[:, 0]], 1)                          # w płaszczyźnie łuku, od cięciwy ku licu (kierunek z góry na dół)
    TH, GR = math.radians(24), 0.046                                 # skręt deski, półgrubość

    def os_w(c):
        """Numer przekroju najbliższego punktowi c (s, y)."""
        return int(np.argmin(np.linalg.norm(S - c, axis=1)))

    szer = np.abs(np.einsum("ij,ij->i", B - A, PP))
    t_ = np.clip((np.abs(S[:, 1]) - 0.35) / 0.55, 0, 1)
    PRZ = 0.5 * szer.clip(0.12) * (t_ * t_ * (3 - 2 * t_))           # na końcach krawędź od cięciwy wraca na v = 0

    def na_v(p, i):
        return (float((np.asarray(p) - S[i]) @ PP[i]) + PRZ[i]) * math.tan(TH)
    prof = [(0.0, 0.35), (0.075, 1.0), (0.36, 1.0), (0.66, 1.0), (0.925, 1.0), (1.0, 0.35),
            (1.0, -0.35), (0.925, -1.0), (0.66, -1.0), (0.36, -1.0), (0.075, -1.0), (0.0, -0.35)]
    pier = []
    for i in range(len(ST)):
        nn = np.array([*(-PP[i] * math.sin(TH)), math.cos(TH)])
        g = GR * (0.70 if i in (0, len(ST) - 1) else (0.9 if i in (1, len(ST) - 2) else 1.0))
        r = []
        for t, h in prof:
            p = A[i] + (B[i] - A[i]) * t
            r.append(np.array([p[0], p[1], na_v(p, i)]) + nn * g * h)
        pier.append(r)

    def ton(i, j):
        k = ST[i][2]
        if j in (0, 10):
            return ("nb" if k == "blysk" else k) + "_j"
        if j in (4, 6):
            return ("tu" if k == "blysk" else k) + "_j"
        if j == 5:
            return BOK[i]
        if j == 11:
            return ("nb" if k == "blysk" else k) + "_c"
        return k
    dod(powloka(pier, ton), "deska", ostre=32)

    def na_licu(x, y, zn=1):
        """Piksel ikony → punkt 3D na licu (zn = 1) albo na spodzie deski (zn = −1)."""
        p = np.array(ik(x, y))
        for i in range(len(pier) - 1):
            for j in ((1, 2, 3) if zn > 0 else (7, 8, 9)):
                a, b, c, d_ = pier[i][j], pier[i][j + 1], pier[i + 1][j + 1], pier[i + 1][j]
                for q in ((a, b, c), (a, c, d_)):
                    M = np.array([[q[0][0], q[1][0], q[2][0]], [q[0][1], q[1][1], q[2][1]], [1.0, 1.0, 1.0]])
                    if abs(np.linalg.det(M)) < 1e-12:
                        continue
                    w = np.linalg.solve(M, [p[0], p[1], 1.0])
                    if w.min() > -1e-6:
                        return q[0] * w[0] + q[1] * w[1] + q[2] * w[2]
        raise ValueError((x, y))

    # --- jasny połysk na ogonie: wypukła smuga w poprzek pasów (jak na ikonie), po obu stronach
    m = Siatka()
    for zn in (1, -1):
        nn = np.array([*(-PP[os_w(np.array(ik(356, 708)))] * math.sin(TH)), math.cos(TH)]) * zn
        smuga(m, [na_licu(x, y, zn) - nn * 0.016 for x, y in ((311, 690), (328, 699), (345, 706), (362, 711), (379, 714), (396, 717))], 13 * K, "pol")
    dod(m, "polysk", ostre=180)

    # --- śruby: niski, zaokrąglony łebek po obu stronach deski
    m = Siatka()
    for x, y in ((559, 336), (597, 353), (535, 378), (572, 395), (412, 580), (447, 600), (386, 620), (421, 638)):
        c = np.array(ik(x, y))
        i = os_w(c)
        e1, nn = np.array([*TT[i], 0.0]), np.array([*(-PP[i] * math.sin(TH)), math.cos(TH)])
        e2 = np.cross(nn, e1)
        for zn in (1, -1):
            q0 = na_licu(x, y, zn) + nn * zn * (-0.014)               # podstawa zatopiona w desce, bryła budowana od zera w górę
            pr = [[(e1 * math.cos(w) + e2 * math.sin(w)) * r * K + nn * zn * h for w in (2 * math.pi * q / 8 for q in range(8))]
                  for r, h in ((9.5, 0.0), (9.5, 0.021), (6.0, 0.030))]
            dolacz(m, powloka(pr, lambda i_, j_: "sr" if i_ == 0 else ("sr_j" if j_ in (1, 2, 3) else "sr"), konce=(False, True), ton_konca="sr"), q0)
    dod(m, "sruby", ostre=40)

    # --- strzemiona wiązań: gruby pasek w łuk i mniejszy, jaśniejszy w środku
    for nazwa, P, W in (("gora", [(614, 371), (652, 378), (672, 402), (673, 434), (655, 460), (622, 470), (568, 452)], [(622, 402), (641, 412), (643, 430), (625, 442), (596, 440)]),
                        ("dol", [(464, 612), (504, 621), (524, 645), (525, 676), (508, 702), (476, 712), (418, 698)], [(475, 645), (494, 655), (496, 672), (479, 684), (450, 683)])):
        v0 = na_v(ik(*((590, 445) if nazwa == "gora" else (445, 690))), os_w(np.array(ik(*((590, 430) if nazwa == "gora" else (440, 675))))))
        Q, _u = krzywa([ik(*p) for p in P], 2)
        k = np.minimum(np.arange(len(Q)), np.arange(len(Q))[::-1])
        dod(tuba(Q, 13 * K, np.interp(k, [0, 1, 2], [0.034, 0.048, 0.075]), [22.5 + 45 * q for q in range(8)], lambda i, j: ("wi_c", "wi", "wi", "wi_j", "wi_j", "wi_j", "wi", "wi")[(j + 4) % 8], z=v0 - np.interp(k, [0, 1, 2], [0.036, 0.018, 0.0]), n=4.5),
            "strzemie " + nazwa, ostre=40)
        Q, _u = krzywa([ik(*p) for p in W], 2)
        dod(tuba(Q, 9 * K, 0.050, [30 + 60 * q for q in range(6)], lambda i, j: "wn", z=v0, n=3.0), "wklad " + nazwa, ostre=40)

    # --- pętle cięciwy na noskach (jak czarny koniec sznura na licu ikony)
    m = Siatka()
    for (x1, y1), (x2, y2), i in (((566, 142), (600, 86), 6), ((222, 702), (203, 735), 46)):
        a, b = np.array(ik(x1, y1)), np.array(ik(x2, y2))
        nn = np.array([*(-PP[i] * math.sin(TH)), math.cos(TH)])
        for zn in (1, -1):
            T3 = [np.array([*(a + (b - a) * t), na_v(a + (b - a) * t, i)]) + nn * zn * h for t, h in ((0.0, 0.2 * GR), (0.18, GR + 0.004), (0.6, GR + 0.006), (1.0, GR + 0.004))]
            os3 = [T3[1] - T3[0], T3[2] - T3[0], T3[3] - T3[1], T3[3] - T3[2]]
            dolacz(m, rura([q - T3[0] for q in T3], os3, [0.013, 0.014, 0.014, 0.016], 6, lambda i_, j_: "sr"), T3[0])
    dod(m, "petle", ostre=60)

    paleta = {"nb": "689FC8", "nb_j": "A6DDF0", "nb_c": "4F7FAE", "blysk": "B4F6FB", "tu": "74D8EE", "tu_j": "C6F6FC", "tu_c": "4FB4D2",
              "ro": "FE5ABB", "ro_j": "FFB4E2", "ro_c": "CE3C97", "po": "FE8F71", "po_j": "FFC9A8", "po_c": "D86A52", "zo": "FFCB5C", "zo_j": "FFF0A6", "zo_c": "DDA23C",
              "zi": "77EF9A", "zi_j": "C6FCCB", "zi_c": "4CC476", "bl": "6CD1E8", "bl_j": "C2F5F8", "bl_c": "47A7C6", "fi": "A575E1", "fi_j": "DDB2F4", "fi_c": "7C50B8",
              "bf": "7B5BA6", "br": "C23F86", "bc": "C9555F", "bo": "9A8B52", "bz": "56A06C", "bt": "419A93", "bn": "4C74B4",
              "sr": "2C2A38", "sr_j": "6A6880", "wi": "876BAB", "wi_j": "B08CD2", "wi_c": "5E4684", "wn": "A9789F", "pol": "FBC2F0"}
    g, d = ik(582, 117), ik(207, 726)
    return opis_luku("gory_zwykly_deskarz", paleta, cz, g, d, "2A2230", 4400, kat=31.6)


# =========================================================================== rejestracja, plansza setu, main
def zarejestruj():
    GW._punkty_kontroli_bez_orbity()
    stara = U.punkty_kontroli
    if not getattr(stara, "luki", False):
        def nowa(id_, punkty, katy=24):                            # łuk bez efektów: wszystkie punkty stałe
            if id_ in SETY and SETY[id_]["rzadkosc"] in ("zwykly", "rzadki"):
                return [p for Q in punkty.values() for p in Q], []
            return stara(id_, punkty, katy)
        nowa.gory = nowa.luki = True
        U.punkty_kontroli = nowa
    L.SKRYPT = GW.SKRYPT
    for id_, s in SETY.items():
        if id_ not in BRONIE:
            continue
        L.IKONY[id_] = (os.path.join(GW.ARKUSZE, id_ + ".jpg"), GW.POLE_BRONI, 1.0)
        L.BRONIE[id_] = BRONIE[id_]
        L.NAZWY[id_] = "%s / %s (%s, %s Gór, Lv %d)" % (s["bron"], s["bron_en"], s["zestaw"], GW.RZADKOSCI[s["rzadkosc"]][2], s["poziom"])
        L.KLASY[id_] = "zwiadowca"
        L.AKTORZY[id_] = dict(L._AK["zwiadowca"], klipy=KLIPY, atak=s.get("strzal", ("atak_luk", 16)))
        L.RODZAJE_BRONI[id_] = "luk"
        if s.get("pochylenie"):
            L.POCHYLENIE[id_] = s["pochylenie"]


def plansza_setu(id_):
    """Ikony setu z arkusza i pod nimi modele: łuk z trzech stron, kot z łukiem w spoczynku i w strzale, zbroja (rendery
    ostatnich budów) — układ jak GW.plansza_setu bez pól tarczy. Wynik: wynik/bronie_gladkie/_zestaw_<id>.jpg."""
    import tempfile
    from PIL import Image, ImageDraw
    s = SETY[id_]
    fn, fb, _fs = BG._czcionki()
    W, K = 2200, 420
    ark = Image.open(os.path.join(GW.ARKUSZE_ABS, id_ + ".jpg")).convert("RGB")
    ark.thumbnail((W, 420), Image.LANCZOS)
    rz = os.path.join(tempfile.gettempdir(), "zbroje_gladkie_rendery")
    r1 = [(os.path.join(L.CACHE, "%s_%s.png" % (id_, u)), "broń: " + o) for u, o in
          (("przod", "jak na ikonie"), ("trzy_czwarte", "od lica, 3/4"), ("bok", "druga strona"))]
    r1 += [(os.path.join(L.CACHE, "%s_kot_%s.jpg" % (id_, u)), "broń: " + o) for u, o in (("spoczynek", "spoczynek"), ("atak", "strzał"))]
    r3 = [(os.path.join(rz, "%s_kot_czlowiek_%s.jpg" % (id_, u)), "zbroja: " + o) for u, o in
          (("idle_przod", "przód"), ("idle_tyl", "tył"), ("atak_bohater", "cios"))]
    rzedy = [r for r in ([x for x in rr if os.path.isfile(x[0])] for rr in (r1, r3)) if r]
    im = Image.new("RGB", (W, 80 + ark.height + 20 + len(rzedy) * (K + 46) + 10), "#1d1729")
    d = ImageDraw.Draw(im)
    d.text((20, 18), "%s / %s — %s, Lv %d, Góry (Zwiadowca): ikony i modele 3D" % (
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


def strzal_z_boku(ids):
    """Kot w chwili strzału widziany od strony piersi (łuk z profilu, cięciwa i lico) — zastępuje render ataku z L.buduj."""
    import shutil
    import tempfile
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    with tempfile.TemporaryDirectory(prefix="gladkie_luki_") as tmp:
        koty = []
        for i in ids:
            w = L.AKTORZY[i]
            p, kosc, R0, t0, _k = BG.kot_z_bronia(i, klipy=w["klipy"])
            pak = os.path.join(tmp, "kot_%s.json" % i)
            zapisz_json(pakiet([p]), pak)
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": os.path.join(L.WYNIK, i + ".glb"),
                         "kosc": kosc, "R0": R0, "t0": t0, "klip": w["atak"][0], "klatka": w["atak"][1], "kierunek": KAMERA_STRZALU,
                         "tmp": tmp, "wyj": os.path.join(tmp, i + "_kot_atak.jpg"), "rozmiar": 760})
        L.blender({"wyj": L.WYNIK, "tmp": tmp, "koty": koty}, tmp)
        for i in ids:
            shutil.copyfile(os.path.join(tmp, i + "_kot_atak.jpg"), os.path.join(L.CACHE, i + "_kot_atak.jpg"))
            L.plansza(i, L._wczytaj("legendy_kontrola.json")[i], L._wczytaj("legendy_trojkaty.json")[i])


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
    if argv[0] == "pochylenie" and "--siatka" not in argv:            # drobne odchyłki od chwytu łuku (−90, 90, −90, 180)
        argv = argv + ["--siatka", "-100,-95,-90,-85,-80;85,90,95;-100,-90,-80;170,180,190"]
    rc = L.main(argv)
    if argv[0] == "wszystko":
        _popraw_rzadkosc()
        ids = argv[argv.index("--tylko") + 1].split(",")
        strzal_z_boku(ids)
        for i in ids:
            print("zestaw:", os.path.relpath(plansza_setu(i), REPO))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
