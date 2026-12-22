# -*- coding: utf-8 -*-
"""Sceny krain przy otwieraniu jajka bez Studia: prawdziwy src/client/WyklucieSceny.luau liczony klatka po klatce.

Mały świat pochodzi ze swiat/lodowiec_potwory/swiat_luau.py (prawdziwe Vector3 i CFrame). Przebieg czasu, ruch jajka
i kamera są przepisane z WyklucieCandy.luau (graj, krokJaja, ujecie), więc po zmianie tam trzeba zmienić i tutaj.
Nie liczy: cząsteczek motywu, promieni, błysku i napisów.
"""
import math
import os
import random
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.lodowiec_potwory import swiat_luau as sl  # noqa: E402
from test_efektow import bez_rzutowan, czytaj  # noqa: E402  (ścieżkę dodaje swiat_luau)

PLIK = os.path.join(REPO, "src", "client", "WyklucieSceny.luau")
SRODEK = {"las": 1.47, "bagno": 1.51, "dzungla": 1.67, "pustynia": 1.67, "gory": 1.61, "lodowiec": 1.61}      # środek jaja nad gniazdem [m]
KOLOR = ("9FB4C4", "6BD66B", "4FB3FF", "C27BFF", "FFC23D")            # rzadkość od Common do Legendary
TEMPO, LAD = (0.6, 0.65, 0.8, 0.92, 1.0), (0.35, 0.4, 0.65, 0.95, 1.35)
S = 1.5                                                               # skala jajek w grze
KLIKI = (0.6, 1.4, 2.2, 3.0, 3.8)
KRAINY = tuple(SRODEK)


class CF(sl.CF):
    __slots__ = ()

    def __mul__(self, o):
        w = sl.CF.__mul__(self, o)
        return CF(w.p, w.m)

    def pole(self, k):
        if k == "Rotation":
            return CF(None, self.m)
        if k == "VectorToWorldSpace":
            return lambda s, v: s.obroc(v)
        return sl.CF.pole(self, k)


def os_kat(o, a):
    x, y, z = o.jedn().t()
    c, s = math.cos(a), math.sin(a)
    t = 1 - c
    return CF(None, ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x), (t * x * z - s * y, t * y * z + s * x, t * z * z + c)))


def naCF(w):
    return CF(w.p, w.m)


class Scena(sl.Swiat):
    """Jedna scenka: krain, ranga 0–4, wiele = układ ×3."""

    def __init__(self, kraina, ranga, wiele=False, ziarno=5):
        super().__init__()
        rng = random.Random(ziarno)
        g = self.I.globalne.z
        g["CFrame"] = sl.tab(new=lambda *a: naCF(sl.CF(a[0] if a and isinstance(a[0], sl.V3) else sl.V3(*a))), Angles=lambda x, y, z: naCF(sl.katy(x, y, z)),
                             lookAt=lambda p, c, *_: naCF(sl.patrz(p, c)), identity=CF(), fromAxisAngle=os_kat)
        g["ColorSequence"] = sl.tab(new=lambda *a: a[0])
        m = g["math"]
        m.set("random", lambda *_a: rng.random())
        m.set("atan2", math.atan2)
        m.set("sign", lambda x: float((x > 0) - (x < 0)))
        self.I.laduj("WyklucieSceny", bez_rzutowan(czytaj(PLIK)))
        self.W = self.I.wymagaj("WyklucieSceny")
        self.inst.clear()
        self.kraina, self.ranga, self.wiele = kraina, ranga, wiele
        self.kol = g["Color3"].get("fromHex")(KOLOR[ranga])
        self.j = sl.tab(korzen=sl.tab(CFrame=CF()), skala=S, srodekY=SRODEK[kraina] * S, roz=0.0, bok=1.0, pion=1.0)
        self.S = self.wo("nowa", self.j, sl.tab(), sl.tab(kraina=kraina, ranga=float(ranga), kol=self.kol, wiele=wiele))
        self.t, self.dno = 0.0, SRODEK[kraina] - 1.35
        self.amp, self.czest, self.klik, self.nr, self.przysiad, self.rozw = 0.6, 7.0, -10.0, 0, 0.0, 0.0
        T = TEMPO[ranga] * (0.85 if wiele else 1)
        self.lad0 = KLIKI[-1] + 0.26
        self.cisza = self.lad0 + LAD[ranga]
        self.boom = self.cisza + 0.15
        self.odslona = self.boom + 1.25 * T
        self.opada = self.odslona + (0.3 + 1.55 + 0.44) * T
        self.siedzi = self.opada + 0.6
        self.odlot = self.siedzi + 3.0
        self.koniec = self.odlot + 0.6
        self.zrobione = set()
        self.maks = 0

    def wo(self, nazwa, *a):
        w = self.I.wywolaj(self.W.get(nazwa), list(a))
        return w[0] if w else None

    def raz(self, klucz, chwila):
        if self.t >= chwila and klucz not in self.zrobione:
            self.zrobione.add(klucz)
            return True
        return False

    def klatka(self, dt=1 / 30.0):
        self.t += dt
        t = self.t
        for i, k in enumerate(KLIKI):
            if self.raz(("k", i), k):
                self.klik, self.nr = t, i + 1
                et = 4 if i == 4 else max(1, min(4, math.ceil((i + 2) / 6 * 5) - 1))
                self.amp, self.czest = ((1.3, 20), (3.2, 34), (5.5, 42), (7.5, 48))[et - 1]
                self.rozw = {3: 0.02, 4: 0.045}.get(et, 0.0)
                self.wo("klik", self.S, (i + 1) / 5.0, t)
                self.wo("etap", self.S, float(et))
        if self.lad0 < t < self.cisza:
            u = (t - self.lad0) / (self.cisza - self.lad0)
            self.amp, self.rozw = 7.5 + 4 * u, 0.045 + 0.105 * u
            self.wo("laduj", self.S, u, t)
        elif self.cisza <= t < self.boom:
            self.amp, self.przysiad = 1.0, 1.0
        if self.raz("boom", self.boom):
            self.wo("boom", self.S, t)
        if self.raz("odslona", self.odslona):
            self.wo("odslona", self.S, t)
        if self.raz("siada", self.opada):
            self.wo("siada", self.S, t)
        if self.raz("zjazd", self.odlot + 0.1):
            self.wo("zjazd", self.S, t)
        self.cialo()
        self.wo("krok", self.S, t, dt)
        self.maks = max(self.maks, sum(1 for p in self.czesci() if (p.get("Transparency") or 0) < 0.985))

    def cialo(self):
        """krokJaja: kołysanie, zgniecenie i podskok po kliknięciu."""
        t, k = self.t, self.t - self.klik
        rx = math.radians(self.amp) * math.sin(t * self.czest)
        rz = math.radians(self.amp) * 0.8 * math.sin(t * self.czest * 1.23 + 1)
        pion = 1 - 0.1 * (math.sin(math.pi * k / 0.33) if k < 0.33 else 0)
        hop = 0.0
        if 0.12 < k < 0.42:
            h = math.sin(math.pi * (k - 0.12) / 0.3)
            hop, pion = (0.1 + 0.055 * self.nr) * h * S, pion + 0.07 * h
        pion -= 0.17 * self.przysiad
        bok = 1 + (1 - pion) * 0.6
        cf = CF(sl.V3(0, self.dno * S + hop, 0)) * naCF(sl.katy(rx, 0, rz))
        for a, v in (("cialo", cf), ("bok", bok), ("pion", pion), ("roz", self.rozw)):
            self.j.set(a, v)
        self.poza = [cf.lista(), bok, pion, self.rozw, 0 if t < self.boom else 1 if t < self.opada else 2, t - self.boom]

    def czesci(self):
        return [p for p in self.inst if p.get("ClassName") in ("Part", "WedgePart")]

    def bryly(self):
        """Widoczne bryły jak w lodowcowym podglądzie: [kształt, rozmiar, barwa, przezroczystość, neon, CFrame]."""
        siatki = {id(p.get("Parent")) for p in self.inst if p.get("ClassName") == "SpecialMesh"}
        w = []
        for b in self.inst:                                           # wstęga zorzy: kilka pasków o przezroczystości jak w kodzie
            if b.get("ClassName") == "Beam" and b.get("Enabled"):
                p, q = b.get("Attachment0").get("WorldPosition"), b.get("Attachment1").get("WorldPosition")
                for i, prz in enumerate((0.75, 0.5, 0.55, 0.6, 0.66, 0.73, 0.8, 0.86, 0.92, 0.97)):
                    u = (i + 0.5) / 10
                    szer = b.get("Width0") + (b.get("Width1") - b.get("Width0")) * u
                    w.append(["Block", [round(szer, 3), round((q.y - p.y) / 10, 3), 0.02], b.get("Color").hex(), prz, 1,
                              CF(sl.V3(p.x + (q.x - p.x) * u, p.y + (q.y - p.y) * u, p.z)).lista()])
        for t in self.inst:
            kl, cz = t.get("ClassName"), t
            if kl == "Decal":                                         # pierścień na płytce → torus
                if t.get("Transparency") > 0.98 or getattr(t.get("Face"), "n", "") != "Top":
                    continue
                cz, ks, prz, kol = t.get("Parent"), "Krag", t.get("Transparency"), t.get("Color3")
            elif kl in ("Part", "WedgePart"):
                prz, kol = t.get("Transparency") or 0.0, t.get("Color")
                ks = "Wedge" if kl == "WedgePart" else "Ball" if id(t) in siatki else {"Ball": "Ball", "Cylinder": "Cylinder"}.get(getattr(t.get("Shape"), "n", ""), "Block")
            else:
                continue
            cf = cz.get("CFrame")
            if cf is None or prz >= 0.985:
                continue
            s = cz.get("Size").t()
            if not all(math.isfinite(v) and abs(v) < 1e4 for v in s + tuple(cf.lista())):
                raise AssertionError("bryła z NaN w krainie " + self.kraina)
            w.append([ks, [round(v, 3) for v in s], kol.hex(), round(prz, 3), int(getattr(t.get("Material"), "n", "") == "Neon"), cf.lista()])
        return w

    def pet(self):
        """Środek peta [m], skala i obrót — jak krokPeta."""
        t = self.t
        if t < self.boom + 0.12:
            return None
        if t < self.odslona:
            return [0, self.dno + 2.0, 0, 0.85, 0, 1]
        if t < self.opada:
            u = t - self.odslona
            w = 1 - (1 - min(1, u / 0.5)) ** 3
            return [0, self.dno + 2.05 + w, 0, 0.85 + 0.15 * w, 2 * math.pi * (1 - (1 - min(1, u / 0.8)) ** 3), 0]
        w = min(1, (t - self.opada) / 0.6)
        w = w * w * (3 - 2 * w)
        return [0, (self.dno + 3.05) * (1 - w) + 0.12 * w, -3.25 * w, 1, 0, 0]

    def kamera(self, szer, wys, fov=70.0):
        """Miejsce kamery i punkt, na który patrzy [m] — ujecie, kadrSkoku, kadrPetow z WyklucieCandy."""
        pol = math.tan(math.radians(fov / 2))
        t = self.t

        def z(odl, a):
            return (0, a + 0.13 * odl, -odl), (0, a, 0)
        if t < self.odslona:
            b = 1.02 - 0.03 * self.nr
            if self.lad0 < t < self.cisza:
                b = 0.87 - 0.01 * (t - self.lad0)
            elif t >= self.boom:
                b = 1.0
            return z((max(2.5 / pol, 2.2 / (pol * szer / wys)) + 1.2) * b, 2.15)
        if t < self.opada:
            return z(10, 2.5)
        return z(6 + 3.25, -0.7 + 0.84 * 6 * pol - 0.13 * 6)
