# -*- coding: utf-8 -*-
"""Mały świat Roblox w Pythonie: PRAWDZIWA matematyka Vector3, CFrame i Color3 na interpreterze tools/walka/luau_mini.py.

Uruchamia prawdziwy kod efektów (do_gry/EfektyLodowca.luau) na prawdziwym silniku efektów walki
(swiat/test_walki2/zrodla/Efekty3D.luau, tylko do odczytu) i oddaje listę brył klatka po klatce. Dzięki temu efekty widać
w Blenderze, a test liczy koszt i sprzątanie bez Studia. Nie sprawdza: cząsteczek, Trail, świateł, materiałów Roblox.
"""
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, os.path.join(REPO, "tools", "walka"), os.path.join(REPO, "swiat", "test_walki2", "testy")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import luau_mini as LM  # noqa: E402
from test_efektow import bez_rzutowan, czytaj  # noqa: E402

SILNIK = os.path.join(REPO, "swiat", "test_walki2", "zrodla", "Efekty3D.luau")
EFEKTY = os.path.join(TU, "do_gry", "EfektyLodowca.luau")


class V3:
    __slots__ = ("x", "y", "z")

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = float(x), float(y), float(z)

    def t(self):
        return (self.x, self.y, self.z)

    def dl(self):
        return math.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def razy(self, k):
        return V3(self.x * k, self.y * k, self.z * k)

    def jedn(self):
        d = self.dl()
        if d < 1e-9:
            raise LM.BladLuau("Unit wektora zerowego (w Roblox daje NaN)")
        return self.razy(1 / d)

    def krzyz(self, o):
        return V3(self.y * o.z - self.z * o.y, self.z * o.x - self.x * o.z, self.x * o.y - self.y * o.x)

    def pole(self, k):
        if k in ("X", "Y", "Z"):
            return getattr(self, k.lower())
        if k == "Magnitude":
            return self.dl()
        if k == "Unit":
            return self.jedn()
        return {"Cross": lambda s, o: s.krzyz(o), "Dot": lambda s, o: s.x * o.x + s.y * o.y + s.z * o.z,
                "Lerp": lambda s, o, u: V3(*(a + (b - a) * u for a, b in zip(s.t(), o.t())))}[k]


class Kolor:
    __slots__ = ("r", "g", "b")

    def __init__(self, r, g, b):
        self.r, self.g, self.b = r, g, b

    def hex(self):
        return "".join("%02X" % max(0, min(255, round(v * 255))) for v in (self.r, self.g, self.b))

    def pole(self, k):
        return {"Lerp": lambda s, o, u: Kolor(s.r + (o.r - s.r) * u, s.g + (o.g - s.g) * u, s.b + (o.b - s.b) * u)}[k]


class CF:
    __slots__ = ("p", "m")

    def __init__(self, p=None, m=None):
        self.p, self.m = p or V3(), m or ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

    def obroc(self, v):
        return V3(*(sum(w * c for w, c in zip(wiersz, v.t())) for wiersz in self.m))

    def __mul__(self, o):
        q, k = self.obroc(o.p), list(zip(*o.m))
        return CF(V3(q.x + self.p.x, q.y + self.p.y, q.z + self.p.z), tuple(tuple(sum(a * b for a, b in zip(w, kol)) for kol in k) for w in self.m))

    def pole(self, k):
        if k == "Position":
            return self.p
        if k == "LookVector":
            return V3(*(-w[2] for w in self.m))
        raise LM.BladLuau("CFrame.%s nie ma w małym świecie" % k)

    def lista(self):
        return [round(v, 4) for v in self.p.t()] + [round(v, 4) for w in self.m for v in w]


def katy(x, y, z):
    """CFrame.Angles: X, potem Y, potem Z (R = Rx·Ry·Rz)."""
    def ob(o, a):
        c, s = math.cos(a), math.sin(a)
        return CF(None, {"x": ((1, 0, 0), (0, c, -s), (0, s, c)), "y": ((c, 0, s), (0, 1, 0), (-s, 0, c)), "z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[o])
    return ob("x", x) * ob("y", y) * ob("z", z)


def patrz(p, cel):
    f = V3(cel.x - p.x, cel.y - p.y, cel.z - p.z).jedn()
    r = f.krzyz(V3(0, 1, 0))
    r = r.jedn() if r.dl() > 1e-6 else V3(1, 0, 0)
    u = r.krzyz(f)
    return CF(p, tuple((a, b, -c) for a, b, c in zip(r.t(), u.t(), f.t())))


def tab(**pola):
    t = LM.Tabela()
    for k, v in pola.items():
        t.set(k, v)
    return t


class Swiat:
    def __init__(self, kamera=(20.0, 9.0, 6.0), ziarno=7):
        self.inst, self.ostrzezenia, self.meta = [], [], {}
        self._stare = LM._arytm, LM._indeksuj
        LM._arytm, LM._indeksuj = self.arytm, self.indeksuj
        I = self.I = LM.Interpreter()
        g = I.globalne.z
        rng = random.Random(ziarno)
        gra = tab(GetService=lambda _s, _n: tab(IsStudio=lambda _s2: True))
        g["game"] = gra
        g["Vector3"] = tab(new=lambda x=0.0, y=0.0, z=0.0: V3(x, y, z), one=V3(1, 1, 1), zero=V3(), xAxis=V3(1, 0, 0), yAxis=V3(0, 1, 0), zAxis=V3(0, 0, 1))
        g["Vector2"] = tab(new=lambda x=0.0, y=0.0: V3(x, y, 0))
        g["CFrame"] = tab(new=lambda *a: CF(a[0] if a and isinstance(a[0], V3) else V3(*a)), Angles=katy, lookAt=lambda p, c, *_: patrz(p, c), identity=CF())
        kolor = lambda h: Kolor(*(int(h.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)))
        g["Color3"] = tab(fromHex=kolor, new=lambda r=0.0, gg=0.0, b=0.0: Kolor(r, gg, b), fromRGB=lambda r, gg, b: Kolor(r / 255, gg / 255, b / 255))
        g["Enum"] = Wyliczenie("Enum")
        for n in ("ColorSequence", "NumberSequence", "NumberSequenceKeypoint", "NumberRange"):
            g[n] = tab(new=lambda *a: Wyliczenie("x"))
        self.kam = V3(*kamera)
        g["workspace"] = tab(CurrentCamera=tab(CFrame=CF(self.kam)))
        g["Instance"] = tab(new=self.nowa)
        los = tab(NextNumber=lambda _s, a=0.0, b=1.0: rng.uniform(a, b), NextInteger=lambda _s, a, b: float(rng.randint(int(a), int(b))))
        g["Random"] = tab(new=lambda *a: los)
        g["task"] = tab(spawn=lambda f, *a: I.wywolaj(f, list(a)) and None)
        g["warn"] = lambda *a: self.ostrzezenia.append(" ".join(str(x) for x in a))
        g["setmetatable"] = self.ustaw_meta
        g["type"] = lambda x=None: "function" if callable(x) or isinstance(x, LM.Funkcja) else "table" if isinstance(x, LM.Tabela) else "userdata"
        m = g["math"]
        for n, f in (("clamp", lambda x, a, b: min(max(x, a), b)), ("sin", math.sin), ("cos", math.cos), ("exp", math.exp), ("rad", math.radians), ("pi", math.pi)):
            m.set(n, f)
        t = g["table"]
        t.set("remove", self.usun)
        t.set("clear", lambda x: x.d.clear())
        for n, pl in (("Efekty3D", SILNIK), ("EfektyLodowca", EFEKTY)):
            I.laduj(n, bez_rzutowan(czytaj(pl)))
        self.E, self.M = I.wymagaj("Efekty3D"), I.wymagaj("EfektyLodowca")
        self.scenki = tab(SCENKI=LM.Tabela())
        I.wywolaj(self.M.get("zarejestruj"), [self.E, self.scenki])
        self.folder = self.nowa("Folder")
        self.fx = I.wywolaj(self.E.get("nowe"), [self.folder, LM.Tabela()])[0]

    def zamknij(self):
        LM._arytm, LM._indeksuj = self._stare

    def arytm(self, op, a, b):
        if isinstance(a, float) and isinstance(b, float):
            return self._stare[0](op, a, b)
        if isinstance(a, V3) and isinstance(b, V3):
            f = {"+": lambda x, y: x + y, "-": lambda x, y: x - y, "*": lambda x, y: x * y, "/": lambda x, y: x / y}[op]
            return V3(*(f(x, y) for x, y in zip(a.t(), b.t())))
        if isinstance(a, V3) and isinstance(b, float) and op in "*/":
            return a.razy(b if op == "*" else 1 / b)
        if isinstance(a, float) and isinstance(b, V3) and op == "*":
            return b.razy(a)
        if isinstance(a, CF):
            if op == "*" and isinstance(b, CF):
                return a * b
            if op == "*" and isinstance(b, V3):
                q = a.obroc(b)
                return V3(q.x + a.p.x, q.y + a.p.y, q.z + a.p.z)
            if op in "+-" and isinstance(b, V3):
                k = 1 if op == "+" else -1
                return CF(V3(a.p.x + k * b.x, a.p.y + k * b.y, a.p.z + k * b.z), a.m)
        return self._stare[0](op, a, b)

    def indeksuj(self, obj, k):
        if isinstance(obj, (V3, CF, Kolor, Wyliczenie)):
            try:
                return obj.pole(k)
            except KeyError:
                raise LM.BladLuau("brak pola %s w %s" % (k, type(obj).__name__))
        if isinstance(obj, LM.Tabela):
            v = obj.get(k)
            if v is None and id(obj) in self.meta:
                idx = self.meta[id(obj)][1].get("__index")
                if idx is not None:
                    return self.indeksuj(idx, k)
            return v
        return self._stare[1](obj, k)

    def ustaw_meta(self, t, mt):
        self.meta[id(t)] = (t, mt)
        return t

    @staticmethod
    def usun(t, poz=None):
        n = int(t.dlugosc())
        if n == 0:
            return None
        i = n if poz is None else int(poz)
        v = t.d.get(float(i))
        for j in range(i, n):
            t.d[float(j)] = t.d[float(j + 1)]
        del t.d[float(n)]
        return v

    def nowa(self, klasa):
        t = tab(ClassName=klasa, Destroy=self.zniszcz, GetChildren=lambda s: LM.Tabela(), Transparency=0.0,
                IsA=lambda s, k: s.get("ClassName") == k, FindFirstChild=lambda *_a: None)
        self.inst.append(t)
        return t

    @staticmethod
    def zniszcz(t):
        t.set("Zniszczona", True)

    # ---------------------------------------------------------------- użycie
    def aktor(self, cf, wys, szer, gl, punkty):
        """punkty(nazwa) → V3 w świecie (albo None)."""
        return tab(wpis=tab(wysokosc=wys, szerokosc=szer, glebokosc=gl), cfZiemi=lambda _s: cf, punkt=lambda _s, n: (lambda v: CF(v) if v else None)(punkty(n)))

    def scenka(self, nazwa, faza, k):
        sc = self.M.get("SCENKI").get(nazwa)
        f = sc and sc.get(faza)
        if f:
            self.I.wywolaj(f, [self.fx, k])
        return bool(f)

    def wolaj(self, nazwa, *a):
        return self.I.wywolaj(self.indeksuj(self.fx, nazwa), [self.fx] + list(a))

    def krok(self, d):
        self.wolaj("krok", d)
        if self.ostrzezenia:
            raise AssertionError(self.ostrzezenia[0])

    def zywe(self):
        return [t for t in self.inst if t is not self.folder and not t.get("Zniszczona")]

    def widoczne(self):
        w = []
        for t in self.zywe():
            prz = t.get("Transparency") or 0.0
            cf = t.get("CFrame")
            if prz >= 0.985 or cf is None:
                continue
            s = t.get("Size").t()
            if not all(math.isfinite(v) for v in s + cf.p.t()):
                raise AssertionError("bryła z NaN: " + str(t.get("Name")))
            ks = "Wedge" if t.get("ClassName") == "WedgePart" else {"Ball": "Ball", "Cylinder": "Cylinder"}.get(getattr(t.get("Shape"), "n", ""), "Block")
            w.append([ks, [round(v, 3) for v in s], t.get("Color").hex(), round(prz, 3), int(getattr(t.get("Material"), "n", "") == "Neon"), cf.lista()])
        return w

    def aktywne(self):
        return int(self.indeksuj(self.fx, "aktywne").dlugosc())


class Wyliczenie:
    def __init__(self, n):
        self.n = n

    def pole(self, k):
        return Wyliczenie(k)
