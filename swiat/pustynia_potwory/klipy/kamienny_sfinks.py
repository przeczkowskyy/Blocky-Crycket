# -*- coding: utf-8 -*-
"""Klipy Kamiennego Sfinksa: w spoczynku posąg, który siedzi (`idle`), w marszu i w walce ciężki lew na czterech łapach.

Silnik ruchu (`Ruch`) i zasady zapisu póz: klipy/straznik_klepsydry.py. Poza bazowa = STOI (stawy modelu), siad pochodzi
z tabeli `SIAD` modelu. Cele łap: (x, z, wysokość, rx, ry, rz, waga); przednie to „@DlonPL/PP”, tylne „@StopaTL/TP”.

Klipy walki zaczynają się i (poza `upadek`) kończą w klatce 0 klipu `postawa`. Między siadem a staniem: `wstaje`,
`siada` i `przebudzenie` (siad → postawa).
"""
import math

from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz, razy_wektor
from swiat.pustynia_potwory.klipy.straznik_klepsydry import I3, WYG, ZERO, Ruch, T, dod, dorzuc, faza_kroku, garb, mix_R, odj, okno

CHWILE = {"atak": 13, "umiejetnosc": 34, "skupienie": 24, "przebudzenie": 48, "trafienie": 4, "unik": 12, "wiwat": 22, "upadek": 50}
KROK_STUDY = 5.0                                                # studów na jeden cykl klipu `ruch` (1,2 s)
PX, PZ, TX, TZ = 0.75, 1.6, 1.3, -2.25                          # kostki łap, gdy stoi: przednie i tylne
KONCZYNY = [("LapaPL", None, "DlonPL"), ("LapaPP", None, "DlonPP"), ("LapaTL", "PodudzieTL", "StopaTL"), ("LapaTP", "PodudzieTP", "StopaTP")]


def przod(x=PX, z=PZ, h=0.0, rx=0, ry=0, w=1, s="LP"):
    return {"@DlonP" + q: ((x if q == "L" else -x), z, h, rx, ry if q == "L" else -ry, 0, w) for q in s}


def tyl(x=TX, z=TZ, h=0.0, rx=0, ry=0, w=1, s="LP"):
    return {"@StopaT" + q: ((x if q == "L" else -x), z, h, rx, ry if q == "L" else -ry, 0, w) for q in s}


def _z(*czesci, **kosci):
    out = {}
    for c in czesci:
        out.update(c)
    out.update(kosci)
    return out


class Kot(Ruch):
    """Ruch na czterech łapach. Różnice: obrót głowy podaje się względem ŚWIATA (trzyma poziom, gdy tułów się pochyla),
    ogon przechodzi między pozami najkrótszym obrotem, a ciosane płyty mają przy sprawdzaniu ziemi prawdziwe wierzchołki."""

    def __init__(self, p, konczyny, baza, spoznienie=None, ogon=()):
        super().__init__(p, konczyny, {}, spoznienie, ogon)
        self.rogi = {}
        for c in p.czesci:
            R, h = macierz_obrotu(*c["r"]), [v / 2.0 for v in c["s"]]
            if "pkt" in c:
                q = [tuple(v) for v in c["pkt"]]
            else:
                g, pg = c.get("gora") or (c["s"][0], c["s"][2]), (c.get("pg") or (0, 0)) if c["k"] == "ostroslup" else (0, 0)
                q = [(sx * h[0], -h[1], sz * h[2]) if sy < 0 else (sx * g[0] / 2 + pg[0], h[1], sz * g[1] / 2 + pg[1])
                     for sy in (-1, 1) for sx in (-1, 1) for sz in (-1, 1)]
            self.rogi.setdefault(c["kosc"], []).extend(dod(c["p"], razy_wektor(R, v)) for v in q)
        self.baza = self.pelna(baza)

    def swiat(self, poza):
        """Układy kości dla pozy bez celów łap, z głową liczoną jak w `rozwiaz`."""
        return self.fk({n: v for n, v in self._glowa(poza).items() if n[0] != "@"})

    def _glowa(self, poza):
        poza = dict(poza)
        W = self.fk({n: v for n, v in poza.items() if n[0] != "@"})
        poza["Glowa"] = (katy_z_macierzy(mnoz(T(W["Piers"][0]), macierz_obrotu(*poza["Glowa"][0]))), poza["Glowa"][1])
        return poza

    def rozwiaz(self, poza):
        return super().rozwiaz(self._glowa(poza))

    def sekwencja(self, k, czasy, pozy, wyg=None, dodatek=None, ziemia=False, spoz=None):
        pelne, w, sp = [self.pelna(x) for x in pozy], wyg or {}, self.spoz if spoz is None else spoz

        def z_ogonem(f, poza):
            for n in self.ogon:
                g = max(0.0, f - sp.get(n, 0.0) * min(1.0, (czasy[-1] - f) / 8.0))
                i = max(j for j in range(len(czasy) - 1) if czasy[j] <= g or j == 0)
                u = WYG[w.get(i, "s")](max(0.0, min(1.0, (g - czasy[i]) / float(czasy[i + 1] - czasy[i]))))
                poza[n] = (katy_z_macierzy(mix_R(macierz_obrotu(*pelne[i][n][0]), macierz_obrotu(*pelne[i + 1][n][0]), u)), poza[n][1])
            if dodatek:
                dodatek(f, poza)
        return super().sekwencja(k, czasy, pozy, wyg, z_ogonem, ziemia, spoz)


def z_tabeli(r, siad):
    """Poza SIADU z tabeli modelu: obroty i przesunięcia kości, które składają dawną siedzącą sylwetkę."""
    W, out = {"Root": (I3, ZERO)}, {}
    for n in r.kosci:
        _a, o, t = siad[n]
        Rp, tp = W[r.p.kosci[n]["rodzic"]]
        W[n] = (macierz_obrotu(*o), t)
        out[n] = (o if n == "Glowa" else katy_z_macierzy(mnoz(T(Rp), W[n][0])), odj(razy_wektor(T(Rp), odj(t, tp)), r.u0[n]))
    return _z(out, przod(siad["DlonPL"][2][0], siad["DlonPL"][2][2]), tyl(siad["StopaTL"][2][0], siad["StopaTL"][2][2]))


def miedzy_pozami(a, b, w, ogon=None):
    """Poza ciała w drodze od a do b (bez celów łap); ogon = osobny udział dla ogona."""
    out = {}
    for n in a:
        if n[0] != "@":
            u = w if ogon is None or not n.startswith("Ogon") else ogon
            o = katy_z_macierzy(mix_R(macierz_obrotu(*a[n][0]), macierz_obrotu(*b[n][0]), u))
            out[n] = (o, tuple(x + (y - x) * u for x, y in zip(a[n][1], b[n][1])))
    return out


def plus(poza, **kosci):
    """Poza + dodatkowe obroty (i przesunięcia) kości."""
    out = dict(poza)
    for n, v in kosci.items():
        o, p = v if isinstance(v[0], tuple) else (v, ZERO)
        a = out.get(n, ZERO)
        a, b = a if isinstance(a[0], tuple) else (a, ZERO)
        out[n] = (dod(a, o), dod(b, p))
    return out


def dodaj(p):
    r = Kot(p, KONCZYNY, _z(przod(), tyl()), {"Glowa": 1.0, "Ogon1": 1.5, "Ogon2": 3.0}, ("Ogon1", "Ogon2"))
    p.zaczep_w("CiosAttachment", "DlonPP", (-0.9, 0.3, 3.1))      # szpony prawej łapy = punkt zwykłego ciosu
    p.zaczep_w("CiosLAttachment", "DlonPL", (0.9, 0.3, 3.1))
    r.siad = r.pelna(z_tabeli(r, p.siad))
    r.stoi = r.pelna({})
    for klip in (idle, postawa, wstaje, siada, ruch, atak, umiejetnosc, skupienie, przebudzenie, trafienie, unik, upadek, wiwat):
        klip(p, r)
    return r


# ======================================================================================== spoczynek i przejścia
def idle(p, r, n=90):
    """Posąg, który żyje (3 s): prawie niewidoczny oddech, głowa powoli śledzi ofiarę, rusza się sam koniec ogona."""
    kl = []
    for f in range(n + 1):
        t = f / float(n)
        b, c, a = garb(t, 0.95), garb(t, 1.3), math.sin(2 * math.pi * t)
        pz = dict(r.siad)
        dorzuc(pz, "Piers", (-1.4 * b, 0, 0), (0, 0.03 * b, 0.05 * b))
        dorzuc(pz, "Glowa", (1.2 * b + 2.2 * c, 8 * math.sin(2 * math.pi * t - 0.5 * b), 1.2 * a), (0, 0, 0.03 * c))
        dorzuc(pz, "Szczeka", (2.0 * c, 0, 0))
        W = r.swiat(pz)                                           # koniec ogona macha po ziemi: obrót wokół pionu świata
        Q = macierz_obrotu(-5 * garb(t, 1.6), 13 * garb(t, 0.7) - 7 * garb(t, 2.2), 0)
        pz["Ogon2"] = (katy_z_macierzy(mnoz(T(W["Ogon1"][0]), mnoz(Q, W["Ogon2"][0]))), pz["Ogon2"][1])
        kl.append(pz)
    return r.zapisz(p.klip("idle", n, petla=True), kl)


def postawa(p, r, n=60):
    """Stoi na czterech łapach gotowy do walki (2 s): ciężki oddech w barkach, ogon faluje, głowa równo na cel."""
    kl = []
    for f in range(n + 1):
        t = f / float(n)
        a, b, c = 2 * math.pi * t, garb(t, 0.9), garb(t, 1.25)
        pz = dict(r.stoi)
        dorzuc(pz, "Cialo", (0.8 * b, 0, 0.7 * math.sin(a)), (0.05 * math.sin(a), -0.09 * b, 0))
        dorzuc(pz, "Piers", (-2.4 * c, 0, 0), (0, 0.07 * c, 0))
        dorzuc(pz, "Glowa", (2.5 * c, 3.5 * math.sin(a), 0), (0, -0.05 * b, 0.04 * c))
        dorzuc(pz, "Szczeka", (3.0 * b, 0, 0))
        dorzuc(pz, "Ogon1", (-3 * b, 11 * math.sin(a), 0))
        dorzuc(pz, "Ogon2", (4 * b, 0, 17 * (math.sin(a - 1.1) + math.sin(1.1))))
        kl.append(pz)
    return r.zapisz(p.klip("postawa", n, petla=True), kl)


def _wstawanie(r):
    """Pozy pośrednie siad → stanie: ciężar na przód, zad w górę, tylne łapy odchodzą krokiem do tyłu jedna po drugiej."""
    S, G = r.siad, r.stoi
    sx, sz = S["@StopaTL"][0], S["@StopaTL"][1]
    a = _z(plus(miedzy_pozami(S, G, 0.14, 0.1), Cialo=((0, 0, 0), (0, 0.0, 0.25)), Glowa=(9, 0, 0)), przod(PX, 1.2), tyl(sx, sz))
    b = _z(plus(miedzy_pozami(S, G, 0.56, 0.45), Cialo=((4, 0, -3), (-0.1, 0.1, 0.45)), Glowa=(7, 0, 0)), przod(PX, 1.2),
           tyl(1.4, -0.95, 0.4, 14, s="L"), tyl(sx, sz, s="P"))
    c = _z(plus(miedzy_pozami(S, G, 0.84, 0.8), Cialo=((4, 0, 3), (0.1, 0.05, 0.25)), Glowa=(3, 0, 0)), przod(PX, 1.4, 0.22, 10, s="L"), przod(PX, 1.2, s="P"),
           tyl(s="L"), tyl(1.4, -0.95, 0.4, 14, s="P"))
    d = _z(plus(miedzy_pozami(S, G, 1.0, 1.0), Cialo=((-2, 0, 0), (0, 0.05, 0.05)), Glowa=(-3, 0, 0)), przod(s="L"), przod(PX, 1.4, 0.22, 10, s="P"), tyl())
    return a, b, c, d


def wstaje(p, r, n=30):
    """Z siadu na cztery łapy (1 s)."""
    a, b, c, d = _wstawanie(r)
    return r.sekwencja(p.klip("wstaje", n, petla=False), (0, 6, 12, 18, 24, n), (r.siad, a, b, c, d, {}), {}, ziemia=True, spoz={"Glowa": 1.0, "Ogon1": 1.0, "Ogon2": 2.0})


def siada(p, r, n=32):
    """Ze stania do siadu (1,1 s): tylne łapy podchodzą pod brzuch, zad opada ciężko (kl. 22) i lekko się dobija."""
    _a, b, c, d = _wstawanie(r)
    os_ = plus(r.siad, Piers=(3, 0, 0), Glowa=((5, 0, 0), (0, 0, 0.06)))
    return r.sekwencja(p.klip("siada", n, petla=False), (0, 5, 11, 17, 23, 27, n), ({}, d, c, b, r.siad, os_, r.siad), {3: "u"}, ziemia=True,
                       spoz={"Ogon1": 1.0, "Ogon2": 2.0})


def przebudzenie(p, r, n=74):
    """Posąg ożywa (2,5 s): drży coraz mocniej (kl. 0–14), otrząsa głowę (kl. 14–24), wstaje na cztery łapy (kl. 24–42),
    wbija szpony szeroko i ryczy (kl. 48–60), po czym staje gotowy do walki."""
    S = r.siad
    skr = plus(S, Piers=(-3, 0, 0), Glowa=(-10, -13, 10), Szczeka=(6, 0, 0))
    skr2 = plus(S, Piers=(-1, 0, 0), Glowa=(-4, 14, -9), Szczeka=(3, 0, 0))
    a, b, c, d = _wstawanie(r)
    zb = _z(przod(0.95, 1.6), tyl(1.4), Cialo=((4, 0, 0), (0, -0.3, -0.35)), Piers=((8, 0, 0), (0, -0.15, 0)), Glowa=((14, 0, 0), (0, 0.05, 0.0)), Ogon1=(-14, 0, 0))
    ry = _z(przod(1.05, 1.6, ry=6), tyl(1.4), Cialo=((5, 0, 0), (0, -0.35, 0.25)), Piers=((-4, 0, 0), (0, 0, 0.1)), Glowa=((-21, 0, 0), (0, 0.15, 0.45)), Szczeka=(32, 0, 0), Ogon1=(22, 0, 0), Ogon2=(-14, 0, 0))
    ry2 = plus(ry, Glowa=((-5, 0, 0), (0, 0.03, 0.1)), Szczeka=(5, 0, 0))

    def drzy(f, pz):
        w = min(1.0, f / 14.0) ** 2 * okno(f, -1, 0, 14, 18)
        dorzuc(pz, "Cialo", (0, 0, 0.9 * w * math.sin(f * 2.7)), (0.05 * w * math.sin(f * 2.3), 0, 0))
        dorzuc(pz, "Glowa", (0, 2.0 * w * math.sin(f * 2.2), 1.6 * w * math.sin(f * 2.9)))
        w = okno(f, 46, 49, 59, 64)
        dorzuc(pz, "Glowa", (1.4 * w * math.sin(f * 2.3), 4 * w * math.sin(f * 0.6), 0))
        dorzuc(pz, "Szczeka", (2.5 * w * math.sin(f * 2.0), 0, 0))
    zl = _z(przod(0.9, 1.6, 0.22, 8, s="L"), przod(1.05, 1.6, ry=6, s="P"), tyl(1.4), Cialo=((1, 0, -2), (-0.1, -0.15, 0.05)), Glowa=(-7, 0, 0), Szczeka=(9, 0, 0), Ogon1=(8, 0, 0))
    zp = _z(przod(s="L"), przod(0.9, 1.6, 0.22, 8, s="P"), tyl(1.36), Cialo=((0, 0, 2), (0.08, -0.06, 0)), Glowa=(-2, 0, 0), Szczeka=(3, 0, 0))
    # zb → ry: przednie łapy rozstawiają się szerzej, gdy ciężar jest z tyłu (poza `krok` unosi je na chwilę)
    krok = _z(d, przod(0.9, 1.6, 0.18, 8))
    return r.sekwencja(p.klip("przebudzenie", n, petla=False), (0, 14, 18, 22, 27, 32, 36, 40, 44, 48, 54, 61, 65, 69, n),
                       (S, S, skr, skr2, a, b, c, krok, zb, ry, ry2, ry, zl, zp, {}),
                       {1: "u", 8: "u", 9: "wy"}, drzy, ziemia=True, spoz={"Ogon1": 1.5, "Ogon2": 3.0})


# ======================================================================================================== chód
def ruch(p, r, n=36):
    """Chód lwa (1,2 s), cztery takty: lewa tylna, lewa przednia, prawa tylna, prawa przednia. Barki i biodra pracują na
    zmianę, głowa płynie równo, ogon kołysze się za zadem. Łapa w podporze jedzie równo do tyłu (KROK_STUDY na cykl)."""
    podp, kl = 0.65, []
    for f in range(n + 1):
        t = f / float(n)
        a = 2 * math.pi * t
        pz = dict(r.stoi)
        for s, zn, qt, qp in (("L", 1, 0.0, 0.25), ("P", -1, 0.5, 0.75)):
            z, h, rx = faza_kroku(t - qt, KROK_STUDY * podp, podp, 0.55, 26)
            pz["@StopaT" + s] = (zn * 1.25, TZ - 0.05 + z, h, rx, zn * 3, 0, 1)
            z, h, rx = faza_kroku(t - qp, KROK_STUDY * podp, podp, 0.58, 27)
            pz["@DlonP" + s] = (zn * 0.74, PZ + 0.15 + z, h, rx, zn * 2, 0, 1)
        bi, bk = 3.2 * math.sin(a - 0.1), -3.6 * math.cos(a - 0.47)                # przechył bioder i barków
        dorzuc(pz, "Cialo", (1.2 * math.sin(2 * a + 0.8), -4.5 * math.cos(a), bi), (0.13 * math.sin(a - 0.2), -0.2 - 0.07 * math.cos(2 * a - 0.6), 0))
        dorzuc(pz, "Piers", (-1.4 * math.sin(2 * a + 0.8), 4.5 * math.cos(a) - 5.5 * math.sin(a), bk - bi), (0, -0.05 * math.cos(2 * a + 1.0), 0))
        dorzuc(pz, "Glowa", (3 + 1.5 * math.sin(2 * a + 0.4), -2.0 * math.sin(a), -1.2 * math.cos(a - 0.5)), (0, -0.12 - 0.05 * math.sin(2 * a), 0.1))
        dorzuc(pz, "Ogon1", (-6, 8 * math.sin(a - 0.8), 0))
        dorzuc(pz, "Ogon2", (3 * math.sin(2 * a), 0, 13 * math.sin(a - 1.8)))
        kl.append(pz)
    return r.zapisz(p.klip("ruch", n, petla=True), kl)


# ======================================================================================================= walka
def atak(p, r, n=30):
    """Cios łapą na stojąco (1 s): ciężar na tył i lewą łapę, prawa wysoko z boku (kl. 8–10), cięcie szponami w dół
    i w poprzek — trafienie w kl. 13, łapa wbija się w ziemię (kl. 15), potem wraca krokiem."""
    wz = _z(Cialo=((-13, -8, -5), (0.3, -0.05, -0.55)), Piers=(-9, -12, -3), Glowa=((-2, 8, 4), (0, -0.05, -0.1)), LapaPP=(-92, -6, -32), DlonPP=(26, 0, 0),
            Ogon1=(0, -14, 0))
    wz["@DlonPP"] = (-PX, PZ, 0, 0, 0, 0, 0)
    wz2 = plus(wz, Cialo=((-2, -2, -1), (0.03, 0, -0.08)), LapaPP=(-12, -2, -4))
    ud = _z(Cialo=((6, 8, 3), (0.1, -0.15, 0.6)), Piers=(6, 12, 3), Glowa=((-4, -9, -2), (0, 0.1, 0.1)), Szczeka=(18, 0, 0), LapaPP=(-72, 10, 0), Ogon1=(0, 16, 0))
    ud["@DlonPP"] = (-0.35, 4.3, 1.3, -28, 22, 0, 1)
    zi = plus(ud, Cialo=((3, 2, 1), (0, -0.2, 0.1)), Piers=(3, 2, 1), Glowa=((-2, 0, 0), (0, 0.1, 0)), Szczeka=(4, 0, 0))
    zi["@DlonPP"] = (-0.2, 3.7, 0, 0, 22, 0, 1)
    wr = _z(Cialo=((2, 2, 2), (0.15, -0.05, 0.15)), Piers=(1, 3, 1), Glowa=(-2, -3, 0), Szczeka=(5, 0, 0))
    wr["@DlonPP"] = (-0.5, 2.5, 0.5, 16, 8, 0, 1)
    return r.sekwencja(p.klip("atak", n, petla=False), (0, 8, 10, 13, 15, 20, 25, n), ({}, wz, wz2, ud, zi, zi, wr, {}), {0: "ss", 2: "u", 3: "l"}, ziemia=True)


def umiejetnosc(p, r, n=56):
    """Uderzenie z góry (1,9 s): przypada do ziemi jak kot przed skokiem (kl. 9–14), wybija się (kl. 18), zawisa z łapami
    nad głową (kl. 24–28) i spada obiema przednimi łapami w kl. 34. Wstrząs, powrót do postawy krokami."""
    przys = _z(Cialo=((5, 0, 0), (0, -0.85, -0.5)), Piers=((4, 0, 0), (0, -0.1, 0)), Glowa=((-2, 0, 0), (0, -0.15, 0.1)), Ogon1=(-20, 0, 0), Ogon2=(10, 0, 0))
    przys2 = plus(przys, Cialo=((1, 0, 0), (0, -0.08, -0.12)))
    odr = _z(przys2, przod(h=0.3, rx=14), Cialo=((-2, 0, 0), (0, -0.6, -0.4)))
    wyb = _z(przod(w=0), tyl(rx=22), Cialo=((-30, 0, 0), (0, 0.35, 0.35)), Piers=(-10, 0, 0), Glowa=(-12, 0, 0), LapaPL=(-58, 0, 6), LapaPP=(-58, 0, -6), DlonPL=(25, 0, 0), DlonPP=(25, 0, 0))
    lot = _z(przod(w=0), tyl(w=0), Cialo=((-30, 0, 0), (0, 2.1, 0.5)), Piers=(-8, 0, 0), Glowa=((8, 0, 0), (0, 0.1, 0.1)), Szczeka=(18, 0, 0), LapaPL=(-92, 0, 12), LapaPP=(-92, 0, -12),
             DlonPL=(34, 0, 0), DlonPP=(34, 0, 0), LapaTL=(34, 0, 5), LapaTP=(34, 0, -5), PodudzieTL=(-12, 0, 0), PodudzieTP=(-12, 0, 0), StopaTL=(30, 0, 0), StopaTP=(30, 0, 0), Ogon1=(-16, 0, 0))
    lot2 = plus(lot, Cialo=((9, 0, 0), (0, 0.1, 0.3)), Glowa=(6, 0, 0), LapaPL=(-14, 0, 2), LapaPP=(-14, 0, -2), LapaTL=(-6, 0, 0), LapaTP=(-6, 0, 0))
    ud = _z(przod(0.95, 2.5), tyl(1.35, -2.0, 0.5, 16), Cialo=((17, 0, 0), (0, -0.15, 0.6)), Piers=((4, 0, 0), (0, -0.1, 0)), Glowa=((-2, 0, 0), (0, 0.05, 0.2)), Szczeka=(26, 0, 0), Ogon1=(26, 0, 0), Ogon2=(-12, 0, 0))
    dob = _z(ud, tyl(1.35, -2.0), Cialo=((12, 0, 0), (0, -0.75, 0.55)), Piers=((5, 0, 0), (0, -0.15, 0)), Glowa=((-5, 0, 0), (0, 0.1, 0.2)), Szczeka=(20, 0, 0), Ogon1=(10, 0, 0), Ogon2=(0, 0, 0))
    k1 = _z(przod(0.85, 2.05, 0.35, 12, s="P"), przod(0.95, 2.5, s="L"), tyl(1.35, -2.0), Cialo=((6, 0, 2), (0.12, -0.3, 0.3)), Glowa=(-2, 0, 0), Szczeka=(5, 0, 0))
    k2 = _z(przod(s="P"), przod(0.85, 2.05, 0.35, 12, s="L"), tyl(1.32, -2.12, 0.2, 8, s="P"), tyl(1.35, -2.0, s="L"), Cialo=((2, 0, -2), (-0.1, -0.1, 0.1)))
    k3 = _z(przod(), tyl(1.32, -2.12, 0.2, 8, s="L"), tyl(s="P"), Cialo=((0, 0, 0), (0, -0.03, 0)))

    def drzy(f, pz):
        w = okno(f, 8, 11, 14, 16)
        dorzuc(pz, "Cialo", (0, 1.4 * w * math.sin(f * 1.6), 0.6 * w * math.sin(f * 2.4)))
        if f >= 34:
            w = math.exp(-(f - 34) / 3.0)
            dorzuc(pz, "Piers", (2.6 * w * math.sin((f - 34) * 1.9), 0, 0))
    return r.sekwencja(p.klip("umiejetnosc", n, petla=False), (0, 9, 14, 15, 18, 24, 28, 34, 37, 43, 47, 51, 54, n), ({}, przys, przys2, odr, wyb, lot, lot2, ud, dob, dob, k1, k2, k3, {}),
                       {0: "ss", 2: "l", 3: "l", 4: "wy", 6: "we", 7: "wy"}, drzy, ziemia=True, spoz={"Ogon1": 1.5, "Ogon2": 2.5})


def skupienie(p, r, n=42):
    """Skupienie (1,4 s): prostuje się i nieruchomieje (kl. 10), potem opuszcza łeb i wbija wzrok w cel (błysk oczu
    w kl. 24), cały kamień drży, na koniec rozluźnia się."""
    wyp = _z(Cialo=((-3, 0, 0), (0, 0.06, -0.12)), Piers=((-6, 0, 0), (0, 0.08, 0)), Glowa=((-11, 0, 0), (0, 0.18, 0)), Ogon1=(10, 0, 0))
    wb = _z(Cialo=((4, 0, 0), (0, -0.3, 0.1)), Piers=((5, 0, 0), (0, -0.1, 0)), Glowa=((7, 0, 0), (0, -0.15, 0.4)), Szczeka=(8, 0, 0), Ogon1=(-16, 0, 0), Ogon2=(12, 0, 0))
    wb2 = plus(wb, Piers=((1, 0, 0), (0, -0.04, 0)), Glowa=((1, 0, 0), (0, -0.05, 0.15)), Szczeka=(4, 0, 0))

    def drzy(f, pz):
        w = okno(f, 13, 24, 28, 34)
        dorzuc(pz, "Glowa", (0, 0, 1.0 * w * math.sin(f * 2.5)))
        dorzuc(pz, "Piers", (0.5 * w * math.sin(f * 2.1), 0, 0))
        dorzuc(pz, "Ogon2", (0, 0, 5 * w * math.sin(f * 1.1)))
    return r.sekwencja(p.klip("skupienie", n, petla=False), (0, 10, 14, 21, 24, 32, n), ({}, wyp, wyp, wb, wb2, wb, {}), {2: "we", 3: "wy"}, drzy, ziemia=True)


def trafienie(p, r, n=21):
    """Głowa i pierś odskakują (kl. 4), ciężar leci na zad, prawa łapa odrywa się od ziemi i ciężko wraca na miejsce."""
    sz = _z(Cialo=((-7, 5, 3), (0.05, -0.1, -0.35)), Piers=(-7, 8, 4), Glowa=((-14, 16, 9), (0, 0.05, -0.2)), Szczeka=(20, 0, 0), Ogon1=(-12, 8, 0))
    sz["@DlonPP"] = (-0.85, 1.55, 0.5, 20, 0, 0, 1)
    wr = _z(Cialo=((4, 0, 0), (0, -0.2, 0.08)), Piers=(4, -1, -1), Glowa=(3, -3, -2), Szczeka=(5, 0, 0))
    return r.sekwencja(p.klip("trafienie", n, petla=False), (0, 4, 11, n), ({}, sz, wr, {}), {0: "wy"}, ziemia=True)


def unik(p, r, n=27):
    """Ciężki odskok w bok o 1,5 studa (w lewo, najdalej kl. 12) i powrót; w locie łapy pod sobą, głowa pilnuje wroga."""
    def na(dx, h, rx=0):
        out = {}
        for d in (przod(h=h, rx=rx), tyl(h=h * 0.85, rx=rx)):
            for c, v in d.items():
                out[c] = (v[0] + dx,) + v[1:]
        return out
    nisko = _z(na(0, 0), Cialo=((2, 0, 4), (-0.15, -0.45, -0.1)), Piers=((3, 0, 1), (0, -0.05, 0)), Glowa=(1, 0, -4))
    lot = _z(na(0.8, 0.65, 14), Cialo=((-2, -5, -9), (0.8, 0.5, -0.1)), Piers=(-2, -5, -3), Glowa=(0, 4, 5), Ogon1=(-12, 14, 0))
    lad = _z(na(1.5, 0), Cialo=((3, -7, 5), (1.5, -0.45, -0.1)), Piers=((4, -6, 2), (0, -0.05, 0)), Glowa=(2, -10, -4), Szczeka=(9, 0, 0), Ogon1=(8, -10, 0))
    lot2 = _z(na(0.7, 0.5, 12), Cialo=((-2, 1, 7), (0.7, 0.35, 0)), Piers=(-2, 0, 2), Glowa=(0, 0, -5), Ogon1=(-10, -8, 0))
    zi = _z(na(0, 0), Cialo=((2, 0, -2), (0, -0.28, 0)), Piers=(2, 0, 0), Glowa=(2, 0, 1))
    return r.sekwencja(p.klip("unik", n, petla=False), (0, 3, 8, 12, 16, 20, 23, n), ({}, nisko, lot, lad, lad, lot2, zi, {}),
                       {1: "wy", 2: "we", 4: "wy", 5: "we"}, ziemia=True, spoz={"Ogon1": 1.0, "Ogon2": 2.0})


def upadek(p, r, n=84):
    """Pada jak przewrócony posąg (2,8 s): wstrząs, przednie łapy uginają się (kl. 18), próbuje wstać i chwieje się
    (kl. 28), sztywno wali się na prawy bok (kl. 50), podskakuje raz i zastyga. Ostatnia klatka = leży."""
    lek = _z(Cialo=((-9, 5, -4), (0.05, -0.05, -0.4)), Piers=(-8, 6, -3), Glowa=((-16, 10, -8), (0, 0.05, -0.2)), Szczeka=(26, 0, 0), Ogon1=(-14, 0, 0))
    ugi = _z(przod(0.95, 1.6, ry=10), Cialo=((13, -4, 4), (-0.1, -0.55, 0.15)), Piers=((8, -4, 3), (0, -0.15, 0)), Glowa=((14, 9, 8), (0, -0.1, 0)), Szczeka=(10, 0, 0), Ogon1=(-26, 0, 0))
    pod = _z(przod(0.95, 1.6, ry=10), Cialo=((2, 4, -6), (0.2, -0.2, 0)), Piers=((1, 4, -4), ZERO), Glowa=(-3, -8, -7), Szczeka=(17, 0, 0), Ogon1=(-10, 0, 0))
    lapy = _z(przod(w=0), tyl(w=0), LapaPL=(-10, 0, -12), LapaPP=(6, 0, 4), LapaTL=(-4, 0, -12), LapaTP=(8, 0, 2), PodudzieTL=(14, 0, 0), PodudzieTP=(6, 0, 0))
    lezy = _z(lapy, Cialo=((0, -7, 86), (0.9, -1.25, 0)), Piers=(4, 0, 1), Glowa=((6, -4, 78), (0.35, 0, 0)), Szczeka=(10, 0, 0), Ogon1=(-20, 34, 0), Ogon2=(0, 0, 22))
    odb = plus(lezy, Cialo=((0, 0, -7), (0, 0.3, 0)), Glowa=(0, 0, -10), LapaPL=(0, 0, 10), LapaTL=(0, 0, 8))
    kon = plus(lezy, Glowa=(5, 0, 2), Szczeka=(-5, 0, 0))
    return r.sekwencja(p.klip("upadek", n, petla=False), (0, 5, 18, 28, 50, 54, 58, 66, n), ({}, lek, ugi, pod, lezy, odb, lezy, kon, kon),
                       {0: "wy", 3: "we", 4: "wy", 5: "we"}, ziemia=True, spoz={"Ogon1": 2.0, "Ogon2": 3.0})


def wiwat(p, r, n=60):
    """Dumny triumf (pętla 2 s): zbiera się z nisko opuszczonym łbem (kl. 9), prawą łapą wbija się o krok przed siebie
    (kl. 20), wypina pierś i ryczy w niebo (kl. 22–40), potem wraca do postawy."""
    zb = _z(Cialo=((5, 0, 0), (0, -0.35, -0.3)), Piers=((5, 0, 0), (0, -0.1, 0)), Glowa=((16, 0, 0), (0, -0.2, -0.1)), Ogon1=(-14, 0, 0))
    gora = _z(Cialo=((-8, -3, -4), (0.2, 0.0, -0.1)), Piers=((-8, -4, -2), ZERO), Glowa=((-8, 0, 2), (0, 0.1, 0)), Szczeka=(8, 0, 0))
    gora["@DlonPP"] = (-0.8, 2.3, 1.2, 10, 0, 0, 1)
    ry = _z(Cialo=((-9, 2, 0), (0, 0.0, 0.25)), Piers=((-13, 2, 0), (0, 0.05, 0)), Glowa=((-38, 0, 0), (0, 0.25, 0.2)), Szczeka=(30, 0, 0), Ogon1=(20, 0, 0), Ogon2=(-16, 0, 0))
    ry["@DlonPP"] = (-0.8, 2.2, 0, 0, 4, 0, 1)
    ry2 = plus(ry, Piers=(-2, 0, 0), Glowa=((-5, 0, 0), (0, 0.05, 0.05)), Szczeka=(5, 0, 0))
    wr = _z(Cialo=((-1, 0, -1), (0.1, -0.1, 0.05)), Glowa=(-3, 0, 0), Szczeka=(5, 0, 0))
    wr["@DlonPP"] = (-0.78, 1.9, 0.35, 12, 0, 0, 1)

    def drzy(f, pz):
        w = okno(f, 21, 25, 38, 43)
        dorzuc(pz, "Glowa", (1.3 * w * math.sin(f * 2.3), 5 * w * math.sin(f * 0.5), 0))
        dorzuc(pz, "Szczeka", (2.5 * w * math.sin(f * 2.0), 0, 0))
        dorzuc(pz, "Ogon2", (0, 0, 10 * w * math.sin(f * 0.45)))
    return r.sekwencja(p.klip("wiwat", n, petla=True), (0, 9, 15, 20, 28, 41, 50, n), ({}, zb, gora, ry, ry2, ry, wr, {}), {0: "ss", 2: "u", 3: "wy"}, drzy, ziemia=True)
