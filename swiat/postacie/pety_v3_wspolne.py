# -*- coding: utf-8 -*-
"""PETY V3 — gładkie pety krain w stylu kotów ras v3 (zlecenie Pawła 24.12.2026). Status: propozycja, nic w grze.

    python -B swiat/postacie/pety_v3.py [buduj] [render] [kontrola] [plansza] [--tylko lisciolis,...] [--szybko]

Model peta = lista brył (swiat/jajka_candy/bryly_premium.py, jak pety premium): jedna gładka siatka na kość i jedna
tekstura 1024 na peta. KOŚCI, KLIPY, ZACZEPY i SKALA nie są tu opisane — bierze je z dzisiejszego peta
(przebudowa_pawla.zbuduj), więc nie mogą się rozjechać z grą. Nowa kraina = nowy plik pety_v3_<kraina>.py z samym
wyglądem (słownik PETY) i dopisanie go w pety_v3.py.

Układ w opisach peta: te same jednostki robocze co w pety_<kraina>_candy.py (przód +Z, lewa peta +X, y = 0 ziemia);
Model przelicza je na studa.
"""
import json
import math
import os
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
PREMIUM = os.path.join(REPO, "swiat", "jajka_candy")
sys.dont_write_bytecode = True
for _p in (REPO, PREMIUM):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import bryly_premium as B  # noqa: E402
import pety_premium as PP  # noqa: E402
from bryly_premium import Bryla, Cz, barwa, malowane  # noqa: E402,F401

from swiat.postacie import przebudowa_pawla  # noqa: E402
from swiat.postacie.pety_lasu_candy import MRUG  # noqa: E402

CACHE = os.path.join(tempfile.gettempdir(), "pety_v3")          # siatki, tekstury robocze, GLB: poza repo
WYNIK = os.path.join(TU, "wynik", "pety_v3")
TUSZ, BIEL, ROZ = "1E1830", "FFFFFF", "FF8FA0"
MAT, POLYSK_OKA = 0.8, 0.22            # szorstkość: mat jak u gładkich kotów, lekki połysk tylko gdzie trzeba


def stary(pid, nazwa=""):
    """Dzisiejszy pet: Postac z kośćmi, klipami i zaczepami (źródło prawdy dla gry)."""
    return przebudowa_pawla.zbuduj(pid, nazwa or pid, None)


def czesci_starego(pid):
    with open(przebudowa_pawla.plik(pid), encoding="utf-8") as f:
        return json.load(f)["czesci"]


def skala(pid):
    """Studów na jednostkę roboczą — tak samo jak przebudowa_pawla.zbuduj (wysokość dzisiejszych brył)."""
    _mn, mx = przebudowa_pawla._pudelko(czesci_starego(pid))
    return przebudowa_pawla.PETY[pid]["wysokosc"] / mx[1]


# =========================================================================== bryły w jednostkach roboczych
class Model:
    def __init__(self, pid):
        self.pid, self.sk, self.br = pid, skala(pid), []

    def v(self, *c):
        return np.array(c[0] if len(c) == 1 else c, float) * self.sk

    # ---- kształty (rozmiary pełne, jak w opisach petów; obrót jak CFrame.fromOrientation)
    def kula(self, c, s, rot=(0, 0, 0)):
        return B.elipsoida(self.v(c), self.v(s) / 2, B.obr(*rot))

    def kostka(self, c, s, r, rot=(0, 0, 0)):
        """Zaokrąglony klocek — podstawowy kształt stylu (głowa to nie kula)."""
        s = self.v(s)
        return B.blok(self.v(c), s, min(r * self.sk, s.min() / 2 - 1e-3), B.obr(*rot))

    def kapsula(self, a, b, ra, rb=None):
        return B.kapsula(self.v(a), self.v(b), ra * self.sk, (ra if rb is None else rb) * self.sk)

    def walec(self, c, d, h, rot=(0, 0, 0), faza=0.12):
        return B.walec(self.v(c), d * self.sk / 2, h * self.sk, faza * self.sk, B.obr(*rot))

    def torus(self, c, R, r, rot=(0, 0, 0)):
        return B.torus(self.v(c), R * self.sk, r * self.sk, B.obr(*rot))

    def wstega(self, pkt, w, h, n=(0, 0, 1), ile=26):
        """Liść, ucho, płomień: krzywa przez punkty, półszerokości i półgrubości w punktach."""
        return B.Wstega([self.v(p) for p in pkt], np.array(w, float) * self.sk, np.array(h, float) * self.sk, n=n, ile=ile)

    def polplaszczyzna(self, punkt, ku):
        """Wszystko po stronie `ku` od punktu (do obcinania: czapki, opaski)."""
        p, k = self.v(punkt), B.jedn(ku)
        return B.Pole(lambda P: -((P - p) @ k), (-20, -20, -20), (20, 20, 20))

    def plyta(self, c, s, n=3.0, faza=0.3):
        """Płaska bryła o owalno-kwadratowym obrysie z góry (stopa ślimaka, rant czapki); n = 2 owal … 5 klocek."""
        c, s = self.v(c), self.v(s) / 2
        f_ = min(faza * self.sk, s[1] - 1e-3)

        def f(P):
            q = P - c
            u = (np.abs(q[:, 0] / s[0]) ** n + np.abs(q[:, 2] / s[2]) ** n) ** (1.0 / n)
            d = np.stack([(u - 1) * min(s[0], s[2]) + f_, np.abs(q[:, 1]) - s[1] + f_], 1)
            return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - f_
        return B.Pole(f, c - s, c + s)

    def krysztal(self, a, b, r, scian=6, szpic=2.2):
        """Graniasty słupek z ostrym czubkiem od a (nasada) do b."""
        a, b = self.v(a), self.v(b)
        r *= self.sk
        L = float(np.linalg.norm(b - a))
        M = B.uklad((b - a) / L)                         # Z = oś kryształu
        kat = 2 * np.pi * np.arange(scian) / scian
        dr = np.stack([np.cos(kat), np.sin(kat)], 1)

        def f(P):
            q = (P - a) @ M
            bok = (q[:, :2] @ dr.T).max(1)
            sz = min(szpic * r, L * 0.6)
            d = np.maximum(bok - r, -q[:, 2])
            return np.maximum(d, (bok * sz + (q[:, 2] - L + sz) * r - r * sz) / math.hypot(sz, r))
        m = r * 1.2
        return B.Pole(f, np.minimum(a, b) - m, np.maximum(a, b) + m)

    # ---- bryła = siatka na kości
    def b(self, nazwa, kosc, cz, tri=500, h=0.028, uv=1.0, cien="6E4A78", moc=0.45, polysk=None, **kw):
        cz = [c if isinstance(c, Cz) else Cz(*c) for c in cz]
        self.br.append(Bryla(nazwa, kosc, cz, tri=tri, h=h, uv=uv, cien=cien, moc_cienia=moc, **kw))
        if polysk is not None:                          # szorstkość tej bryły zamiast matu
            self.br[-1].szorstkosc = polysk

    # ---- malowanie i twarz (promień prosto w przód +Z albo w podanym kierunku)
    def punkt(self, f, x, y, z=0.0, kier=(0, 0, 1)):
        return B.na_powierzchni(f, self.v(x, y, z), kier)

    def plama(self, f, x, y, rx, ry, kolor, z=0.0, kier=(0, 0, 1), moc=1.0, miekko=0.12, obrot=0.0):
        c, n = self.punkt(f, x, y, z, kier)
        return B.plama(c, n, rx * self.sk, ry * self.sk, kolor, moc, miekko, obrot=obrot)

    def kreska(self, f, pkt, grub, kolor=TUSZ, z=0.0, zwez=True):
        return B.kreska([self.punkt(f, x, y, z)[0] for x, y in pkt], grub * self.sk, kolor, zwez=zwez)

    def usmiech(self, f, y, szer, grub=0.075, kolor=TUSZ, z=0.0, x=0.0):
        """Kocie „ω” z ikon: dwa łuki od środka."""
        return [self.kreska(f, [(x, y + szer * 0.12), (x + zn * szer * 0.16, y - szer * 0.14), (x + zn * szer * 0.4, y - szer * 0.14),
                                (x + zn * szer * 0.55, y + szer * 0.1)], grub, kolor, z, zwez=False) for zn in (1, -1)]

    def luk(self, f, y, szer, gleb, grub=0.1, kolor=TUSZ, z=0.0, x=0.0):
        """Jeden wyraźny uśmiech (łuk w kształcie U) — na małym ekranie nie czyta się jak druga para oczu."""
        t = np.linspace(-1, 1, 7)
        return self.kreska(f, [(x + a * szer / 2, y - gleb * (1 - a * a)) for a in t], grub, kolor, z, zwez=False)

    def obrocony(self, pole, c, rot):
        """Pole obrócone wokół punktu c (dla kształtów bez własnego obrotu)."""
        c, R = self.v(c), B.obr(*rot)
        r = float(max(np.linalg.norm(pole.lo - c), np.linalg.norm(pole.hi - c)))
        return B.Pole(lambda P: pole((P - c) @ R + c), c - r, c + r)

    def oczy(self, f, x, y, rx, ry, teczowka, skora, z=0.0, kosc="Glowa", powieki=True, strony=(1, -1)):
        """Oczy pety premium (tusz, kolorowy księżyc, dwa błyski) i powieki schowane o MRUG w głębi głowy."""
        for zn in strony:
            s = "L" if zn > 0 else "P"
            p = self.v(zn * x, y, z)
            o, _ = PP.oko(f, p, (0, 0, 1), rx * self.sk, ry * self.sk, kosc=kosc, teczowka=teczowka, strona=s, tri=150)
            o.szorstkosc = POLYSK_OKA
            self.br.append(o)
            if powieki:
                self.br.append(PP.powieka(f, p, (0, 0, 1), rx * self.sk * 1.04, ry * self.sk * 1.04, skora, (0, 0, MRUG * self.sk),
                                          s, TUSZ, tri=90))


# =========================================================================== droga: bryły → siatki → tekstura
def pliki(pid):
    os.makedirs(CACHE, exist_ok=True)
    return {k: os.path.join(CACHE, pid + e) for k, e in (("a", "_a.npz"), ("b", "_b.npz"), ("c", "_c.npz"), ("png", "_kolor.png"), ("mat", "_mat.png"),
                                                        ("glb", ".glb"), ("opis", "_opis.json"))}


def swiat_kosci(kosci, kl, fr):
    """Położenie kości w klatce: {kość: (obrót 3 × 3, punkt stawu)}; przesunięcie w osiach rodzica, jak w bibliotece."""
    T = {"Root": (np.eye(3), np.zeros(3))}
    st = {k: np.array(j, float) for k, _r, j in kosci}
    st["Root"] = np.zeros(3)
    for k, r, _j in kosci:
        R0, t0 = T[r]
        o = (kl.wartosc(k, "obrot", fr) if kl else None) or (0, 0, 0)
        q = (kl.wartosc(k, "przes", fr) if kl else None) or (0, 0, 0)
        T[k] = (R0 @ B.obr(*o), t0 + R0 @ (st[k] - st[r] + np.array(q)))
    return T
