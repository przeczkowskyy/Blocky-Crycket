# -*- coding: utf-8 -*-
"""Mały świat dla efektów petów: prawdziwy EfektyPetow.luau (z motywami Lodowca) liczony klatka po klatce bez Studia.

Korzysta ze swiat/lodowiec_potwory/swiat_luau.py. Naklejki na ziemi (łuna, fale) oddaje jako krążki, a cząsteczki tylko liczy.
"""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.lodowiec_potwory import swiat_luau as sl  # noqa: E402
from swiat.lodowiec_potwory.szkielet import Szkielet  # noqa: E402
from swiat.lodowiec_pety import zloz  # noqa: E402
from test_efektow import bez_rzutowan  # noqa: E402  (swiat/test_walki2/testy, ścieżkę dodaje swiat_luau)

LM = sl.LM
WYSOKOSC = {"maly_narwal": 2.8, "mamucik": 3.1}
KON = {}


def model(pid):
    if pid not in KON:
        import importlib
        KON[pid] = importlib.import_module("swiat.postacie." + pid).zbuduj().json()
    return KON[pid]


def stala(cf):
    """CFrame.Rotation, którego mały świat walki nie zna."""
    return sl.CF(None, cf.m)


class SwiatPeta(sl.Swiat):
    def __init__(self, pid):
        self.czastki, self.emitery = 0, []
        super().__init__()
        self.I.globalne.z["Vector3"].set("zero", sl.V3())
        self.I.globalne.z["math"].set("random", lambda *_a: 0.3)
        self.I.globalne.z["ColorSequenceKeypoint"] = sl.tab(new=lambda *_a: sl.Wyliczenie("x"))
        self.I.laduj("EfektyPetow", bez_rzutowan(zloz.efekty()))
        self.P = self.I.wymagaj("EfektyPetow")
        self.pid, self.d = pid, model(pid)
        self.sz, self.klip, self.f = Szkielet(self.d), "spoczynek", 0.0
        self.ob = sl.CF(None, ((-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, -1.0)))   # pet z danych patrzy w +Z, a przód CFrame w grze to −Z
        self.u = sl.tab(model=sl.tab(FindFirstChild=lambda _s, n: self.kosc(n)))
        self.wpis = zloz.wpis()["efekty"][pid]
        self.inst.clear()
        self.e = self.I.wywolaj(self.P.get("nowy"), [self.wpis["motyw"], self.u, WYSOKOSC[pid]])[0]
        self.czesci = len([t for t in self.inst if t.get("ClassName") == "Part"])

    def indeksuj(self, obj, k):
        if isinstance(obj, sl.CF) and k == "Rotation":
            return stala(obj)
        return super().indeksuj(obj, k)

    def nowa(self, klasa):
        t = super().nowa(klasa)
        if klasa == "ParticleEmitter":
            t.set("Emit", self.pusc)
            self.emitery.append(t)
        return t

    def pusc(self, _t, n):
        self.czastki += int(n)

    def kosc(self, n):
        if n not in self.sz.k:
            return None
        return sl.tab(IsA=lambda _s, _k: True, Position=sl.V3(*self.sz.kosc(self.klip, self.f, n)[1]))

    def klatka(self, teraz, klip, f, uderzenie=None, chod=False):
        """Jedna klatka gry: klip `klip` w klatce f; uderzenie = klatka szczytu popisu."""
        self.klip, self.f = klip, f
        od = (f - uderzenie) / 30.0 if uderzenie is not None and f >= uderzenie else float("inf")
        przed = (uderzenie - f) / 30.0 if uderzenie is not None and f < uderzenie else None
        s = sl.tab(teraz=float(teraz), ziemia=self.ob, od=od, przed=przed, chod=chod)
        self.I.wywolaj(self.P.get("krok"), [self.e, s])

    def bryly(self):
        """Widoczne bryły motywu; kula z siatki → elipsoida, naklejka → krążek."""
        siatki, naklejki = set(), []
        for t in self.inst:
            r = t.get("Parent")
            if t.get("ClassName") == "SpecialMesh":
                siatki.add(id(r))
            elif t.get("ClassName") == "Decal" and t.get("Transparency") < 0.98:
                naklejki.append((r, t))
        w = []
        for t in self.inst:
            cf = t.get("CFrame")
            if t.get("ClassName") != "Part" or cf is None or cf.p.y < -1000 or (t.get("Transparency") or 0) >= 0.985:
                continue
            ks = "Ball" if id(t) in siatki else {"Ball": "Ball", "Cylinder": "Cylinder"}.get(getattr(t.get("Shape"), "n", ""), "Block")
            w.append([ks, [round(v, 3) for v in t.get("Size").t()], t.get("Color").hex(), round(t.get("Transparency") or 0, 3),
                      int(getattr(t.get("Material"), "n", "") == "Neon"), cf.lista()])
        ile = len(w)
        for r, t in naklejki:
            cf, s = r.get("CFrame"), r.get("Size")
            w.append(["Cylinder", [0.02, s.x, s.z], t.get("Color3").hex(), round(0.45 + 0.55 * t.get("Transparency"), 3), 0, (cf * sl.katy(0, 0, 1.5707963)).lista()])
        assert all(abs(v) < 1e5 for b in w for v in b[1] + b[5]), "bryła z NaN"
        return w, ile
