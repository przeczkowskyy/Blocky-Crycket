# -*- coding: utf-8 -*-
"""Prawdziwy odtwarzacz walki (zrodla/OdtwarzaczWalki2.luau) bez Studia: mały świat Roblox na interpreterze luau_mini.

Gra dziennik z silnika Pythona tym samym kodem co gra: plan ujęć, czasy, choreografie, scenki, pociski, wybuchy, ozdoby
statusów i kamera. Własne (nie z gry) są tu tylko: matematyka Vector3/CFrame, pozy kości (dane/<klucz>.json, wzory
z Klipy.zastosuj), promień po bryłach zamiast Raycast i pusty interfejs. Nie liczy: cząstek, smug, świateł i Beam.

    w = Walka("wojownik", "muchomornik", 6, ziarno=11)
    nr, zdarzenie = w.zdarzenie("chmura_zarodnikow", "wrog"); c = w.czasy(nr)
    klatki = w.zagraj(c["zdarzenie"], c["trafienie"] + 1.6, chwile=[c["trafienie"] + 0.1])     # stan sceny co klatkę
Używa go podglad_umiejetnosci.py. Potwory Pustyni i Gór dochodzą jak u klienta tych krain (do_gry/WalkaKlient).
"""
import importlib.util
import json
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (REPO, os.path.join(REPO, "tools", "walka"), os.path.join(REPO, "tools"), PAKIET, TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import luau_mini as LM  # noqa: E402
import geometria as G  # noqa: E402
from swiat.lodowiec_potwory import swiat_luau as sl  # noqa: E402
from test_efektow import bez_rzutowan, czytaj  # noqa: E402
import scenki as SC  # noqa: E402

ZRODLA = os.path.join(PAKIET, "zrodla")
V3, Kolor, tab = sl.V3, sl.Kolor, sl.tab
KRAINY_WLASNE = {"pustynia": ("pustynia_potwory", "EfektyPustyni"), "gory": ("gory_potwory", "EfektyGor")}


# ------------------------------------------------------------------------------------------------ matematyka Roblox
def _kwat(m):
    """macierz obrotu → kwaternion (w, x, y, z)"""
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return (s / 4, (m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s)
    i = max(range(3), key=lambda k: m[k][k])
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(1e-12, 1 + m[i][i] - m[j][j] - m[k][k])) * 2
    q = [0, 0, 0]
    q[i], q[j], q[k] = s / 4, (m[j][i] + m[i][j]) / s, (m[k][i] + m[i][k]) / s
    return ((m[k][j] - m[j][k]) / s, *q)


def _mac(q):
    w, x, y, z = q
    return ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)), (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
            (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))


def _slerp(a, b, u):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        q = tuple(x + (y - x) * u for x, y in zip(a, b))
    else:
        k = math.acos(d)
        p, r = math.sin((1 - u) * k) / math.sin(k), math.sin(u * k) / math.sin(k)
        q = tuple(x * p + y * r for x, y in zip(a, b))
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


class CF(sl.CF):
    __slots__ = ()

    def __mul__(self, o):
        w = sl.CF.__mul__(self, o)
        return CF(w.p, w.m)

    def kol(self, i):
        return V3(*(w[i] for w in self.m))

    def odwr(self):
        m = tuple(zip(*self.m))
        q = CF(None, m).obroc(self.p)
        return CF(V3(-q.x, -q.y, -q.z), m)

    def na(self, v):
        q = self.obroc(v)
        return V3(q.x + self.p.x, q.y + self.p.y, q.z + self.p.z)

    def pole(self, k):
        if k in ("X", "Y", "Z"):
            return getattr(self.p, k.lower())
        if k in ("RightVector", "XVector"):
            return self.kol(0)
        if k in ("UpVector", "YVector"):
            return self.kol(1)
        if k == "ZVector":
            return self.kol(2)
        if k == "Rotation":
            return CF(None, self.m)
        f = {"Inverse": lambda s: s.odwr(), "ToObjectSpace": lambda s, o: s.odwr() * o, "ToWorldSpace": lambda s, o: s * o,
             "PointToWorldSpace": lambda s, v: s.na(v), "PointToObjectSpace": lambda s, v: s.odwr().na(v),
             "VectorToWorldSpace": lambda s, v: s.obroc(v), "VectorToObjectSpace": lambda s, v: CF(None, tuple(zip(*s.m))).obroc(v),
             "GetComponents": lambda s: tuple(s.p.t()) + tuple(v for w in s.m for v in w), "Lerp": CF.lerp}.get(k)
        return f or sl.CF.pole(self, k)

    def lerp(self, o, u):
        return CF(V3(*(a + (b - a) * u for a, b in zip(self.p.t(), o.p.t()))), _mac(_slerp(_kwat(self.m), _kwat(o.m), u)))


def naCF(w):
    return CF(w.p, w.m)


def nowyCF(*a):
    if not a:
        return CF()
    if isinstance(a[0], V3):
        return naCF(sl.patrz(a[0], a[1])) if len(a) > 1 else CF(a[0])
    if len(a) == 12:
        return CF(V3(*a[:3]), (tuple(a[3:6]), tuple(a[6:9]), tuple(a[9:12])))
    if len(a) == 7:
        return CF(V3(*a[:3]), _mac((a[6], a[3], a[4], a[5])))
    return CF(V3(*a))


def zMacierzy(p, x, y, z=None):
    z = z or x.krzyz(y).jedn()
    return CF(p, tuple(zip(x.t(), y.t(), z.t())))


def wokolOsi(o, a):
    x, y, z = o.jedn().t()
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    return CF(None, ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x), (t * x * z - s * y, t * y * z + s * x, t * z * z + c)))


def patrz(p, cel, gora=None):
    f = V3(cel.x - p.x, cel.y - p.y, cel.z - p.z).jedn()
    r = f.krzyz(gora or V3(0, 1, 0))
    r = r.jedn() if r.dl() > 1e-6 else V3(0, 0, -1.0 if f.y > 0 else 1.0)     # prosto w górę albo w dół: jak CFrame.lookAt w grze
    u = r.krzyz(f)
    return CF(p, tuple((a, b, -c) for a, b, c in zip(r.t(), u.t(), f.t())))


# tablica i gradienty Perlina z Luau: math.noise daje te same liczby co w grze (sprawdzone w Studio: noise(0.3, 0.7) = -0.114156)
_GRAD = [(1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1), (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1), (1, 1, 0), (0, -1, 1), (-1, 1, 0), (0, -1, -1)]
_PERM = [int(x) for x in """151 160 137 91 90 15 131 13 201 95 96 53 194 233 7 225 140 36 103 30 69 142 8 99 37 240 21 10 23 190 6 148 247 120 234 75 0 26 197 62 94 252
219 203 117 35 11 32 57 177 33 88 237 149 56 87 174 20 125 136 171 168 68 175 74 165 71 134 139 48 27 166 77 146 158 231 83 111 229 122 60 211 133 230 220 105 92 41
55 46 245 40 244 102 143 54 65 25 63 161 1 216 80 73 209 76 132 187 208 89 18 169 200 196 135 130 116 188 159 86 164 100 109 198 173 186 3 64 52 217 226 250 124 123
5 202 38 147 118 126 255 82 85 212 207 206 59 227 47 16 58 17 182 189 28 42 223 183 170 213 119 248 152 2 44 154 163 70 221 153 101 155 167 43 172 9 129 22 39 253 19
98 108 110 79 113 224 232 178 185 112 104 218 246 97 228 251 34 242 193 238 210 144 12 191 179 162 241 81 51 145 235 249 14 239 107 49 192 214 31 181 199 106 157 184
84 204 176 115 121 50 45 127 4 150 254 138 236 205 93 222 114 67 29 24 72 243 141 128 195 78 66 215 61 156 180""".split()]


def szum(x, y=0.0, z=0.0):
    """math.noise"""
    X, Y, Z = math.floor(x), math.floor(y), math.floor(z)
    x, y, z = x - X, y - Y, z - Z
    f = [t * t * t * (t * (t * 6 - 15) + 10) for t in (x, y, z)]
    w = 0.0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                g = _GRAD[_PERM[(_PERM[(_PERM[(X + i) & 255] + Y + j) & 255] + Z + k) & 255] & 15]
                w += (g[0] * (x - i) + g[1] * (y - j) + g[2] * (z - k)) * (f[0] if i else 1 - f[0]) * (f[1] if j else 1 - f[1]) * (f[2] if k else 1 - f[2])
    return w


# ------------------------------------------------------------------------------------------------ instancje i aktorzy
BRYLY = ("Part", "WedgePart", "MeshPart", "CornerWedgePart")


class Inst(LM.Tabela):
    """Instancja Roblox: Position części to jej CFrame, zniszczony rodzic chowa dzieci."""
    __slots__ = ()

    def get(self, k):
        if k == "Position" and self.d.get("ClassName") in BRYLY:
            c = self.d.get("CFrame")
            return c.p if c else V3()
        return LM.Tabela.get(self, k)

    def set(self, k, v):
        if k == "Position" and self.d.get("ClassName") in BRYLY:
            c = self.d.get("CFrame")
            self.d["CFrame"] = CF(v, c.m if c else None)
            return
        LM.Tabela.set(self, k, v)


class AktorDane:
    """Szkielet, klipy i punkty jednej postaci (jak szablon w Studio) + jej bieżąca poza."""

    def __init__(self, klucz, d, wiersz, postac):
        self.klucz, self.d, self.wiersz, self.postac = klucz, d, wiersz, postac   # postac() → model do Blendera
        self.rig = G.Rig(d)
        self.klipy = {k["n"]: k for k in d["klipy"]}
        self.nr = {k[0]: i for i, k in enumerate(d["kosci"], start=1)}
        self.pamiec = {}
        self.pozy = self.rig.pozy()
        self.spocz = self.rig.pozy()
        self.czesci, self.punkty = {}, {p[0]: p for p in d["punkty"]}
        self.ziemia = CF()
        self.nakladka = None                                          # PivotTo efektu (cały model pada) na tę klatkę

    def probka(self, klip, f):
        """Transform kości w klatce f: {indeks: (przesunięcie, kwaternion)}; liniowo między próbkami."""
        k = (klip, f)
        if k not in self.pamiec:
            kl, w = self.klipy[klip], {}
            r = kl["klatki"][max(0, min(f, kl["dl"]))]
            for j, i in enumerate(kl["kosci"]):
                o = j * 6
                w[i] = (r[o:o + 3], _kwat(G.orientacja(*r[o + 3:o + 6])))
            self.pamiec[k] = w
        return self.pamiec[k]

    def policz(self, tory, nakladki=None):
        """Poza z torów Klipy (nazwa, czas, waga, wydluz) — ten sam przepis co Klipy.zastosuj i zastosujWydluzenia.
        nakladki = {indeks kości: CF} z Klipy.ustawNakladke (zgniecenie przy trafieniu): Transform = klip * nakładka."""
        ID = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))

        def lacz(a, b, u):
            return tuple(x + (y - x) * u for x, y in zip(a[0], b[0])), _slerp(a[1], b[1], u)
        poza, wagi = {}, {}
        for nazwa, czas, waga, petla, _wyd in tory:
            if waga <= 0:
                continue
            kl = self.klipy[nazwa]
            f = czas * kl["fps"]
            i = int(math.floor(f))
            a = self.probka(nazwa, i)
            b = self.probka(nazwa, i + 1 if i < kl["dl"] else 0 if petla else i)
            for n in range(1, len(self.rig.kosci) + 1):
                p = lacz(a[n], b[n], f - i) if n in a and i < kl["dl"] else a.get(n, ID)
                s = wagi.get(n, 0) + waga
                poza[n] = lacz(poza[n], p, waga / s) if n in poza else p
                wagi[n] = s
        T = {}
        for n, p in poza.items():
            if wagi[n] < 1:
                p = lacz(ID, p, wagi[n])
            T[n] = (_mac(p[1]), tuple(p[0]))
        for n, cf in (nakladki or {}).items():
            T[n] = G.razy(T.get(n, (G.I3, (0.0, 0.0, 0.0))), (cf.m, cf.p.t()))
        for nazwa, czas, waga, _p, wyd in tory:
            opis = wyd and waga > 0 and (self.d.get("wydluzenia") or {}).get(nazwa)
            for s in opis or ():
                f, kk = czas * self.klipy[nazwa]["fps"], s["klatki"]
                u = kk[0][1] if f <= kk[0][0] else kk[-1][1]
                for a, b in zip(kk, kk[1:]):
                    if a[0] < f <= b[0]:
                        u = a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0])
                        break
                if u:
                    v = (0.0, (s.get("luk") or 0) * 4 * u * (1 - u) * waga, -wyd * u * waga)
                    for n in s["kosci"]:
                        if n in T:
                            R = G.I3
                            r, lanc = self.rig.kosci[n - 1][1], []
                            while r:
                                lanc.append(r)
                                r = self.rig.kosci[r - 1][1]
                            for r in reversed(lanc):
                                R = G._mm(R, T.get(r, (G.I3, 0))[0])
                            q = G._mv(tuple(zip(*R)), v)
                            T[n] = (T[n][0], tuple(x + y for x, y in zip(T[n][1], q)))
        self.pozy = self.rig.pozy(T)

    def swiatCF(self, para):
        return self.ziemia * CF(V3(*para[1]), para[0])

    def odswiez(self):
        for n, c in self.czesci.items():
            c.d["CFrame"] = self.swiatCF(self.pozy[self.nr[n]] if n in self.nr else self.pozy[0])

    def punkt(self, nazwa):
        p = self.punkty.get(nazwa)
        return self.swiatCF(G.razy(self.pozy[p[1]], G.cf(p[2:5]))) if p else None

    def promien(self, a, k):
        """Najbliższe trafienie promienia a + t·k (t 0…1) w pudełka brył; None = pudło."""
        naj = None
        for c in self.d["czesci"]:
            r = self.swiatCF(self.rig.czesc_cf(c, self.pozy)).odwr()
            o, v = r.na(a).t(), r.obroc(k).t()
            t0, t1 = 0.0, 1.0
            for x, d, h in zip(o, v, (c[9] / 2, c[10] / 2, c[11] / 2)):
                if abs(d) < 1e-9:
                    if abs(x) > h:
                        t1 = -1
                    continue
                p, q = sorted(((-h - x) / d, (h - x) / d))
                t0, t1 = max(t0, p), min(t1, q)
            if t0 <= t1 and (naj is None or t0 < naj):
                naj = t0
        return None if naj is None else V3(a.x + k.x * naj, a.y + k.y * naj, a.z + k.z * naj)

    def delty(self):
        """Ruch każdej kości w świecie: { nazwa: 12 liczb CFrame } — kość modelu z Blendera ustawia się nim od pozy zerowej."""
        w = {}
        for k in self.rig.kosci:
            i = self.nr[k[0]]
            w[k[0]] = self.swiatCF(G.razy(self.pozy[i], G.odwrotnosc(self.spocz[i]))).lista()
        return w


# ------------------------------------------------------------------------------------------------ dane aktorów
def _modul(nazwa, sciezka):
    s = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def zbuduj_mod():
    if "zbuduj_tw2_podglad" not in sys.modules:
        sys.modules["zbuduj_tw2_podglad"] = _modul("zbuduj_tw2_podglad", os.path.join(PAKIET, "zbuduj.py"))
    return sys.modules["zbuduj_tw2_podglad"]


def kraina_wlasna(klucz):
    """(folder, moduł efektów, walka.py) potwora Pustyni albo Gór; None = potwór z tabeli TestWalki2."""
    for kr, (folder, efekty) in KRAINY_WLASNE.items():
        kat = os.path.join(REPO, "swiat", folder, "do_gry")
        if os.path.isfile(os.path.join(kat, "dane", klucz + ".json")):
            stare = sys.path[:]
            sys.path.insert(0, kat)
            for n in ("wdroz", "walka"):                              # obie krainy mają moduły o tych samych nazwach
                sys.modules.pop(n, None)
            m = _modul("walka_" + kr, os.path.join(kat, "walka.py"))
            sys.modules["walka"] = m
            return kr, kat, efekty, m, stare
    return None


def dane_aktora(klucz):
    """→ (AktorDane, wiersz tabeli jako tabela Luau albo None = z TabelaAktorow, kraina albo None)"""
    kr = kraina_wlasna(klucz)
    if kr:
        nazwa, kat, efekty, m, stare = kr
        wiersz = m.wpis(klucz)
        import wdroz
        p = wdroz.model(klucz)
        k = json.load(open(os.path.join(kat, "dane", klucz + ".json"), encoding="utf-8"))
        d = dict(wdroz.rig(p), klipy=k["klipy"])
        nr = {x[0]: n + 1 for n, x in enumerate(d["kosci"])}
        d["czesci"] = []
        for s in json.load(open(m.SIATKI, encoding="utf-8"))[klucz]:
            a, b = s["mn"], s["mx"]
            d["czesci"].append([nr[s["kosc"]], 0, s["n"], -(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -(a[2] + b[2]) / 2, 0, 0, 0] + [b[n] - a[n] for n in range(3)])
        zacz = {z[0]: z for z in d["zaczepy"]}
        d["punkty"] = [[n, zacz[z][1]] + list(zacz[z][2:5]) for n, z in m.POTWORY[klucz]["punkty"].items()]
        wyglad = {u: x[1] for u, x in m.POTWORY[klucz]["um"].items()}
        sys.path[:] = stare
        return AktorDane(klucz, d, wiersz, lambda: p.json()), wiersz, (nazwa, kat, efekty, wyglad)
    import aktorzy as A
    w = {a["klucz"]: a for a in A.AKTORZY_GRY}.get(klucz)
    if not w:
        raise SystemExit("nie znam aktora %s (są: %s)" % (klucz, ", ".join(a["klucz"] for a in A.AKTORZY_GRY)))
    zrodlo = os.path.join(REPO, "swiat", "postacie", w["model"] + ".py")
    plik = os.path.join(A.DANE, A.plik_danych(w) + ".json")
    if os.path.getmtime(zrodlo) > os.path.getmtime(plik) + 1:
        print("UWAGA: %s jest nowszy niż dane klipów — puść: python -B swiat/test_walki2/aktorzy.py --tylko %s" % (os.path.relpath(zrodlo, REPO), klucz))
    return AktorDane(klucz, A.wczytaj_wpis(w), None, lambda: A.postac_aktora(w).json()), None, None


# ------------------------------------------------------------------------------------------------ świat i walka
KLEJ_AKTOROW = r'''
Aktorzy.nowy = function(klucz, cfZiemi, opcje)
	local wpis = Tabela.aktorzy[klucz]
	local self = setmetatable({}, Aktor)
	self.klucz, self.wpis = klucz, wpis
	self.model = __model(klucz)
	self.hrp = self.model:FindFirstChild("HumanoidRootPart")
	self.przesuniecieKorzenia = CFrame.new(wpis.hrp[1], wpis.hrp[2], wpis.hrp[3])
	self.liczbaCzesci, self.liczbaInstancji = 1, 1
	self.rodzajBroni = __bron or (Tabela.bronStartowa and Tabela.bronStartowa[klucz]) or nil
	self.klipy = Klipy.nowy(self.model, __klipy(klucz), { reczny = true })
	self:ustaw(cfZiemi)
	return self
end
'''
KLEJ_SESJI = r'''
local function nic() end
for _, n in { "dzwiek", "dzwiekZdarzenia", "melodia", "glosPotwora", "atrybut", "schowajObcych", "ustawPominiecie", "zapytajOPominiecie", "mierzTwarz", "ustawKotwice" } do
	Sesja[n] = nic
end
Sesja.odcinekZdarzenia = function() return false end
Odtwarzacz.podglad = function(ui, scena, kamera, walka, pasywki)
	local s = setmetatable({ kontener = { Name = "TestWalki2" }, opcje = { reczny = true }, tempo = __tempo, wybor = { klasa = "", przeciwnik = "", poziom = "" },
		sprzatanie = {}, utworzono = 0, faza = "odtwarzanie", zakonczona = false, zaslona = 0, zaslonaCel = 0, tau = 0, tauWyniku = 0, licznikUjec = 0, zegar = 0,
		ui = ui, scena = scena, kamera = kamera, dzwieki = {}, pomijanie = false, umiejetnosciGracza = pasywki }, Sesja)
	s:rozpocznij(walka)
	return s
end
local kameraGry = Sesja.aktualizujKamere
Sesja.aktualizujKamere = function(self, tau, dt)
	if __licz_kamere() then
		kameraGry(self, tau, dt)
	else
		self.wstrzasKam.wiek += dt
	end
end
'''


class Swiat(sl.Swiat):
    """Interpreter z prawdziwymi modułami walki; części efektów trafiają do self.inst."""

    def __init__(self, ziarno=7):
        self.inst, self.ostrzezenia, self.meta = [], [], {}
        self._stare = LM._arytm, LM._indeksuj
        self._stare2 = LM.typ, LM.rowne
        LM._arytm, LM._indeksuj, LM.typ, LM.rowne = self.arytm, self.indeksuj, self.typ, self.rowne
        I = self.I = LM.Interpreter()
        self.g = g = I.globalne.z
        self.zegar, self.opoznione = 0.0, []
        nic = lambda *_a: None
        polaczenie = tab(Disconnect=nic)
        sygnal = tab(Connect=lambda *_a: polaczenie, Once=lambda *_a: polaczenie, Wait=nic)
        lp = tab(UserId=1.0, Name="Gracz", GetAttribute=nic, SetAttribute=nic, WaitForChild=lambda *_a: tab(), GetAttributeChangedSignal=lambda *_a: sygnal)
        uslugi = {"RunService": tab(IsStudio=lambda _s: True, IsClient=lambda _s: True, IsServer=lambda _s: False, PreSimulation=sygnal, Heartbeat=sygnal, RenderStepped=sygnal, Stepped=sygnal),
                  "Players": tab(LocalPlayer=lp, GetPlayers=lambda _s: LM.Tabela()), "GuiService": tab(ReducedMotionEnabled=False)}
        pusta = tab(FindFirstChild=nic, WaitForChild=nic, GetTagged=lambda *_a: LM.Tabela())
        g["game"] = tab(GetService=lambda _s, n: uslugi.get(n, pusta))
        g["Vector3"] = tab(new=lambda x=0.0, y=0.0, z=0.0: V3(x, y, z), one=V3(1, 1, 1), zero=V3(), xAxis=V3(1, 0, 0), yAxis=V3(0, 1, 0), zAxis=V3(0, 0, 1))
        g["Vector2"] = tab(new=lambda x=0.0, y=0.0: V3(x, y, 0), zero=V3())
        g["CFrame"] = tab(new=nowyCF, Angles=lambda x, y, z: naCF(sl.katy(x, y, z)), fromEulerAnglesXYZ=lambda x, y, z: naCF(sl.katy(x, y, z)), lookAt=patrz, identity=CF(),
                          fromAxisAngle=wokolOsi, fromMatrix=zMacierzy, fromOrientation=lambda x, y, z: CF(None, G.orientacja(x, y, z)))
        hexk = lambda h: Kolor(*(int(h.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)))
        g["Color3"] = tab(fromHex=hexk, new=lambda r=0.0, gg=0.0, b=0.0: Kolor(r, gg, b), fromRGB=lambda r, gg, b: Kolor(r / 255, gg / 255, b / 255))
        g["Enum"] = sl.Wyliczenie("Enum")
        for n in ("ColorSequence", "NumberSequence", "NumberSequenceKeypoint", "ColorSequenceKeypoint", "NumberRange", "UDim2", "UDim", "TweenInfo"):
            g[n] = tab(new=lambda *a: a[0] if a and isinstance(a[0], Kolor) else sl.Wyliczenie("x"), fromScale=lambda *_a: sl.Wyliczenie("x"))
        g["RaycastParams"] = tab(new=lambda: tab())
        self.kamera = tab(CFrame=CF(V3(0, 5, 20)), FieldOfView=70.0, ViewportSize=V3(1280, 720, 0))
        g["workspace"] = tab(CurrentCamera=self.kamera, DistributedGameTime=0.0, FindFirstChild=nic, Raycast=self.promien, GetServerTimeNow=lambda _s: self.zegar)
        g["Instance"] = tab(new=self.nowa)
        rng = random.Random(ziarno)
        self.los = tab(NextNumber=lambda _s, a=0.0, b=1.0: rng.uniform(a, b), NextInteger=lambda _s, a, b: float(rng.randint(int(a), int(b))), NextUnitVector=lambda _s: V3(*(rng.gauss(0, 1) for _ in range(3))).jedn())
        g["Random"] = tab(new=lambda *a: self.los)
        def spawn(f, *a):
            I.wywolaj(f, list(a))
        def delay(t, f, *a):
            self.opoznione.append((self.zegar + t, f, list(a)))
        g["task"] = tab(spawn=spawn, defer=spawn, delay=delay, wait=lambda *_a: None)
        g["warn"] = lambda *a: self.ostrzezenia.append(" ".join(LM.tostring(x) if not isinstance(x, (V3, CF)) else str(x.t() if isinstance(x, V3) else x.lista()) for x in a))
        g["setmetatable"] = self.ustaw_meta
        g["getmetatable"] = lambda t: self.meta.get(id(t), (None, None))[1]
        g["os"] = tab(clock=lambda: self.zegar, time=lambda *_a: 0.0)
        g["debug"] = tab(traceback=lambda w=None, *_a: w)
        g["assert"] = self.zapewnij
        g["rawget"] = lambda t, k: t.get(k)
        g["unpack"] = lambda t: tuple(t.d[float(i)] for i in range(1, int(t.dlugosc()) + 1))
        def xpcall(f, h, *a):
            """Błąd kodu gry z drogą przez funkcje: „co ← gdzie ← kto wołał” (w Studio robi to ślad stosu)."""
            try:
                return tuple([True] + I.wywolaj(f, list(a)))
            except LM.BladLuau as e:
                return False, "%s ← %s" % (e.wartosc, " ← ".join(e.slad[:6])) if isinstance(e.wartosc, str) else e.wartosc
        g["xpcall"] = xpcall
        g["pcall"] = lambda f, *a: xpcall(f, None, *a)
        def rodzaj(x=None):
            t = "function" if callable(x) or isinstance(x, LM.Funkcja) else "table" if isinstance(x, LM.Tabela) else "userdata" if isinstance(x, (V3, CF, Kolor, sl.Wyliczenie)) else LM.typ(x)
            return t
        g["type"] = rodzaj
        g["typeof"] = lambda x=None: "Vector3" if isinstance(x, V3) else "CFrame" if isinstance(x, CF) else "Color3" if isinstance(x, Kolor) else "Instance" if isinstance(x, Inst) else rodzaj(x)
        m = g["math"]
        for n, f in (("clamp", LM.zacisk), ("sin", math.sin), ("cos", math.cos), ("tan", math.tan), ("asin", math.asin), ("acos", lambda x: math.acos(max(-1.0, min(1.0, x)))),
                     ("atan", math.atan), ("atan2", math.atan2), ("exp", math.exp), ("rad", math.radians), ("deg", math.degrees), ("pi", math.pi), ("noise", szum), ("pow", math.pow),
                     ("log", lambda x, p=None: math.log(x) if p is None else math.log(x, p)), ("sign", lambda x: float((x > 0) - (x < 0))), ("random", lambda *_a: rng.random()),
                     ("round", lambda x: float(math.floor(x + 0.5))), ("fmod", math.fmod)):
            m.set(n, f)
        t = g["table"]
        for n, f in (("remove", self.usun), ("clear", lambda x: x.d.clear()), ("clone", self.klon), ("create", lambda *_a: LM.Tabela()), ("freeze", lambda x: x), ("sort", self.sortuj), ("insert", self.wstaw),
                     ("unpack", g["unpack"])):
            t.set(n, f)
        s = g["string"]
        s.set("match", self.dopasuj)
        s.set("split", lambda x, sep=",": LM.do_luau(x.split(sep)))
        s.set("upper", lambda x: x.upper())
        s.set("rep", lambda x, n: x * int(n))
        s.set("gsub", lambda x, a, b: x.replace(a, b))

    def zamknij(self):
        sl.Swiat.zamknij(self)
        LM.typ, LM.rowne = self._stare2

    def typ(self, v):
        """Typy Roblox (Vector3, CFrame, Color3, Enum…) są w Luau „userdata”; interpreter zna tylko podstawowe."""
        try:
            return self._stare2[0](v)
        except LM.BladLuau:
            return "userdata"

    def rowne(self, a, b):
        """Porównanie wartości Roblox: Enum po nazwie, Vector3, CFrame i Color3 po liczbach."""
        if type(a) is type(b):
            for klasa, f in ((sl.Wyliczenie, lambda x: x.n), (V3, lambda x: x.t()), (CF, lambda x: x.lista()), (Kolor, lambda x: x.hex())):
                if isinstance(a, klasa):
                    return f(a) == f(b)
        return self._stare2[1](a, b)

    @staticmethod
    def zapewnij(x=None, w="assertion failed!", *a):
        if x is None or x is False:
            raise LM.BladLuau(w)
        return (x, w, *a)

    @staticmethod
    def dopasuj(s, wzor, *_a):
        klasy = {"d": r"\d", "a": "[A-Za-z]", "w": "[A-Za-z0-9]", "u": "[A-Z]", "l": "[a-z]", "s": r"\s", ".": r"\.", "-": "-", "%": "%"}
        p = re.sub("%(.)", lambda m: klasy[m.group(1)], wzor.replace(".-", ".*?"))
        m = re.search(p, s)
        return None if not m else (m.groups() or (m.group(0),))

    @staticmethod
    def klon(x):
        w = LM.Tabela()
        w.d = dict(x.d)
        return w

    @staticmethod
    def wstaw(t, a, *b):
        n = int(t.dlugosc())
        if not b:
            t.set(n + 1, a)
            return
        for i in range(n, int(a) - 1, -1):
            t.d[float(i + 1)] = t.d[float(i)]
        t.set(a, b[0])

    def sortuj(self, t, f=None):
        import functools
        w = [t.d[float(i)] for i in range(1, int(t.dlugosc()) + 1)]
        mniej = (lambda a, b: self.I.wywolaj(f, [a, b])[0]) if f else (lambda a, b: a < b)
        w.sort(key=functools.cmp_to_key(lambda a, b: -1 if mniej(a, b) else 1 if mniej(b, a) else 0))
        for i, x in enumerate(w, 1):
            t.d[float(i)] = x

    def indeksuj(self, obj, k):
        if isinstance(obj, CF):
            return obj.pole(k)
        if isinstance(obj, Kolor) and k in ("R", "G", "B"):
            return getattr(obj, k.lower())
        if isinstance(obj, Inst):
            v = obj.get(k)
            return v
        return sl.Swiat.indeksuj(self, obj, k)

    def nowa(self, klasa, rodzic=None):
        t = Inst()
        dzieci = lambda s: LM.do_luau([]) if not s else self.lista([x for x in self.inst if x.get("Parent") is s and not x.get("Zniszczona")])
        def szukaj(s, n, *_a):
            return next((x for x in self.inst if x.get("Parent") is s and x.get("Name") == n and not x.get("Zniszczona")), None)
        def klonuj(s):
            n = self.nowa(s.get("ClassName"))
            n.d.update({k: v for k, v in s.d.items() if k not in ("Parent", "Zniszczona")})
            return n
        atr, tagi = {}, set()

        def przodek(s, k):
            p = s.get("Parent")
            while p is not None and p.get("ClassName") != k:
                p = p.get("Parent")
            return p

        def pivot(s):
            if s.get("ClassName") in BRYLY:
                return s.get("CFrame")
            c = next((x for x in self.inst if x.get("Parent") is s and x.get("ClassName") in BRYLY), None)
            return c.get("CFrame") if c else CF()

        def przestaw(s, cf):
            ruch = cf * pivot(s).odwr()
            for x in [s] if s.get("ClassName") in BRYLY else [x for x in self.inst if x.get("Parent") is s and x.get("ClassName") in BRYLY]:
                x.set("CFrame", ruch * x.get("CFrame"))
        for k, v in dict(HasTag=lambda _s, n: n in tagi, AddTag=lambda _s, n: tagi.add(n), RemoveTag=lambda _s, n: tagi.discard(n), FindFirstAncestorOfClass=przodek, GetPivot=pivot, PivotTo=przestaw,
                         GetPropertyChangedSignal=lambda *_a: tab(Connect=lambda *_b: tab(Disconnect=lambda *_c: None)), Play=lambda *_a: None, Stop=lambda *_a: None,
                         ClassName=klasa, Name=klasa, Transparency=0.0, Destroy=self.zniszcz, GetChildren=dzieci, GetDescendants=dzieci, FindFirstChild=szukaj, WaitForChild=szukaj,
                         IsA=lambda s, k: s.get("ClassName") == k or (k in ("BasePart", "PVInstance") and s.get("ClassName") in BRYLY), Clone=klonuj, Emit=lambda *_a: None,
                         FindFirstChildOfClass=lambda s, k: next((x for x in self.inst if x.get("Parent") is s and x.get("ClassName") == k), None), Clear=lambda *_a: None,
                         SetAttribute=lambda _s, n, v=None: atr.__setitem__(n, v), GetAttribute=lambda _s, n: atr.get(n), IsDescendantOf=lambda *_a: True).items():
            t.d[k] = v
        if klasa in BRYLY:
            t.d.update(CFrame=CF(), Size=V3(1, 1, 1), Color=Kolor(.6, .6, .6))
        if rodzic is not None:
            t.d["Parent"] = rodzic
        self.inst.append(t)
        return t

    @staticmethod
    def lista(w):
        t = LM.Tabela()
        for i, x in enumerate(w, 1):
            t.d[float(i)] = x
        return t

    def promien(self, _ws, od, kier, params=None):
        cel = params and params.get("FilterDescendantsInstances")
        for a in self.aktorzy.values():
            if cel and a.model in cel.d.values():
                p = a.promien(od, kier)
                return tab(Position=p) if p else None
        return None

    aktorzy = {}

    def model(self, a):
        """Model aktora: części kości jako instancje (CFrame odświeżany co klatkę) i punkty Punkt_*."""
        m = self.nowa("Model")
        self.inst.pop()

        def czesc(n):
            if n not in a.czesci:
                c = self.nowa("Part")
                self.inst.pop()                                       # część modelu, nie efekt
                r = a.rig.kosci[a.nr[n] - 1][8:11] if n in a.nr else (1, 1, 1)
                pudla = [x for x in a.d["czesci"] if x[0] == a.nr.get(n)]
                if pudla:
                    k = max(pudla, key=lambda x: x[9] * x[10] * x[11])
                    r = k[9:12] if max(r) <= 0.21 else r              # rig potwora ma kostkę 0,2; największa bryła mówi więcej
                c.d.update(Name=n, Size=V3(*r))
                a.czesci[n] = c
                a.odswiez()
            return a.czesci[n]

        def szukaj(_s, n, *_a):
            if n.startswith("Punkt_"):
                p = a.punkt(n[6:])
                return tab(ClassName="Attachment", WorldCFrame=p, WorldPosition=p.p, IsA=lambda _s, k: k == "Attachment") if p else None
            return czesc(n) if n in a.nr or n == "HumanoidRootPart" else None

        def ziemia():
            return naCF(czesc("HumanoidRootPart").d["CFrame"] * CF(V3(*a.d["hrp"])).odwr())
        m.d.update(Name=a.klucz, FindFirstChild=szukaj, WaitForChild=szukaj, GetChildren=lambda _s: self.lista([czesc(n) for n in a.nr]), GetDescendants=lambda _s: self.lista([czesc(n) for n in a.nr]),
                   GetPivot=lambda _s: ziemia(), PivotTo=lambda _s, cf: setattr(a, "nakladka", cf * ziemia().odwr()), GetBoundingBox=lambda _s: (a.ziemia * CF(V3(0, a.wys / 2, 0)), V3(a.szer, a.wys, a.gl)))
        a.model = m
        return m

    # ---------------------------------------------------------------- obraz
    def bryly(self):
        """Widoczne bryły efektów: [kształt, [x, y, z], "RRGGBB", przezroczystość, neon 0/1, 12 liczb CFrame]."""
        siatki = {id(p.get("Parent")): p for p in self.inst if p.get("ClassName") == "SpecialMesh" and not p.get("Zniszczona")}
        w = []
        for t in self.inst:
            if t.d.get("ClassName") not in BRYLY or t.d.get("Zniszczona") or t.d.get("Parent") is None:
                continue
            prz, cf = t.d.get("Transparency") or 0.0, t.d["CFrame"]
            if prz >= 0.985:
                continue
            s = list(t.d["Size"].t())
            if not all(math.isfinite(v) for v in s + list(cf.p.t())):
                raise AssertionError("bryła z NaN: %s" % t.get("Name"))
            if abs(cf.p.y) > 400:                                     # bryły odłożone do puli
                continue
            sm = siatki.get(id(t))
            ks = {"WedgePart": "Wedge", "CornerWedgePart": "CornerWedge"}.get(t.d["ClassName"]) or getattr(t.d.get("Shape"), "n", "Block")
            if sm is not None:
                ks = {"Sphere": "Ball", "Cylinder": "Cylinder", "Head": "Ball"}.get(getattr(sm.get("MeshType"), "n", ""), ks)
                if sm.get("Scale"):
                    s = [a * b for a, b in zip(s, sm.get("Scale").t())]
            w.append([ks, [round(v, 3) for v in s], t.d["Color"].hex(), round(prz, 3), int(getattr(t.d.get("Material"), "n", "") == "Neon"), cf.lista()])
        return w

    def blyski(self):
        """Podświetlenie całej postaci (Highlight): {strona: ["RRGGBB", przezroczystość]}."""
        w = {}
        for t in self.inst:
            if t.d.get("ClassName") == "Highlight" and not t.d.get("Zniszczona") and (t.d.get("FillTransparency") or 0.0) < 0.97:
                w.update({st: [t.d["FillColor"].hex(), round(t.d.get("FillTransparency") or 0.0, 3)] for st, a in self.aktorzy.items() if t.d.get("Parent") is a.model})
        return w

    def w_uzyciu(self):
        """Bryły efektów poza pulą (to samo liczy test_efektow przy limicie 130)."""
        pula = self.indeksuj(self.fx, "pulaBryl") if self.fx is not None else None
        n = sum(1 for t in self.inst if t.d.get("ClassName") in BRYLY and not t.d.get("Zniszczona"))
        return n - (sum(len(q.d) for q in pula.d.values()) if pula is not None else 0)
    fx = None


class Napisy(LM.Tabela):
    """Pusty interfejs: pamięta napisy nad postaciami, resztę połyka."""

    def __init__(self, swiat):
        LM.Tabela.__init__(self)
        self.d.update(wspolczynnikPasa=1.0, skalaZycia=1.0)
        self.lista, self.swiat, self.nazwa = [], swiat, None

    __slots__ = ("lista", "swiat", "nazwa")

    def get(self, k):
        if k in self.d:
            return self.d[k]
        if k == "napis":
            return lambda _s, poz, tekst, styl="", *_a: self.lista.append((self.swiat.zegar, poz.t(), tekst, styl))
        if k in ("zycie", "mana"):
            return lambda *_a: 0.0
        return lambda *_a: None


class Walka:
    def __init__(self, klasa, potwor, poziom, ziarno, walka=None, tempo=1, bron=None, pasywki=None):
        """walka = słownik z silnika (S.symuluj); bez niego liczy bohatera wzorcowego."""
        if walka is None:
            import film_umiejetnosci as F
            walka = F.S.symuluj(F.bohater([klasa, potwor, str(poziom), str(ziarno), "", "wrog"]), {"potwor": potwor, "poziom": poziom}, ziarno)
        self.walka = walka
        s = self.s = Swiat(ziarno=7)
        I, g = s.I, s.g
        g["moduly"] = None
        Z = zbuduj_mod()
        self.aktorzy = {}
        wlasne = {}
        for strona, klucz in (("gracz", klasa), ("wrog", potwor)):
            a, wiersz, kr = dane_aktora(klucz)
            self.aktorzy[strona] = a
            if kr:
                wlasne[klucz] = (wiersz, kr)
        # tabela aktorów jak w grze: tylko dwie potrzebne postacie (reszta kosztuje sekundy)
        stare = Z.A.AKTORZY_GRY
        Z.A.AKTORZY_GRY = [x for x in stare if x["klucz"] in (klasa, potwor)]
        try:
            tabela = Z.moduly_danych()[0][0][1]
        finally:
            Z.A.AKTORZY_GRY = stare
        pl = lambda n: czytaj(os.path.join(ZRODLA, n + ".luau"))
        zrodla = {"TabelaAktorow": tabela, "Dziennik": czytaj(os.path.join(REPO, "src", "shared", "Walka", "Dziennik.luau")), "Dane": czytaj(os.path.join(REPO, "src", "server", "Walka", "Dane.luau"))}
        for n in os.listdir(ZRODLA):
            if n.endswith(".luau") and "." not in n[:-5] and not SC.WZOR.match(n) and n[:-5] not in ("InterfejsWalki2", "CandyWalki", "WyborWalki2", "PamiecWalk", "Wzorcowe"):
                zrodla[n[:-5]] = pl(n[:-5])
        zrodla["Aktorzy"] = self._przed_return(zrodla["Aktorzy"], KLEJ_AKTOROW, "return Aktorzy")
        zrodla["OdtwarzaczWalki2"] = self._przed_return(zrodla["OdtwarzaczWalki2"], KLEJ_SESJI, "return Odtwarzacz")
        scenki = SC.nazwy()
        zrodla.update({n: SC.zrodlo(n) for n in scenki})              # plik z błędem (np. cudzy w pracy) odtwarzacz pomija z ostrzeżeniem
        for n, t in zrodla.items():
            I.laduj(n, bez_rzutowan(t))
        gotowe = {"InterfejsWalki2": tab(NAZWY_AKTOROW=LM.Tabela()), "CandyWalki": tab(skrot=lambda x: "%d" % x if x < 10000 else "%.2fK" % (x / 1000)), "DaneAktorow": tab()}
        for n, t in gotowe.items():
            I.moduly[n] = t

        def dziecko(_s, n, *_a):
            w = tab(Name=n)
            w.set("WaitForChild", dziecko)
            w.set("FindFirstChild", dziecko)
            return w
        rodzic = tab(Name="Moduly", WaitForChild=dziecko, FindFirstChild=dziecko, GetChildren=lambda _s: s.lista([tab(Name=n) for n in scenki]), GetAttribute=lambda *_a: None)
        rodzic.set("Parent", tab(Name="TestWalki2", FindFirstChild=lambda *_a: None, WaitForChild=dziecko))
        g["script"] = tab(Parent=rodzic)

        def wymagaj(m):
            try:
                return I.wymagaj(m.get("Name"))
            except LM.BladSkladni as e:                              # jak w Roblox: błąd składni modułu łapie pcall
                raise LM.BladLuau("błąd składni: %s" % e)
        g["require"] = wymagaj
        g["__tempo"], g["__bron"] = float(tempo), bron
        g["__model"] = lambda klucz: s.model(self._aktor(klucz))
        g["__klipy"] = lambda klucz: LM.do_luau({"klipy": {k["n"]: {"fps": k["fps"], "petla": k["petla"], "dl": k["dl"], "kosci": [], "klatki": []} for k in self._aktor(klucz).d["klipy"]}, "kosci": []})
        self.licz_kamere = True
        g["__licz_kamere"] = lambda: self.licz_kamere
        O = I.wymagaj("OdtwarzaczWalki2")
        T, Ch, Ef = I.wymagaj("TabelaAktorow"), I.wymagaj("Choreografie"), I.wymagaj("Efekty3D")
        for klucz, (wiersz, (kr, kat, efekty, wyglad)) in wlasne.items():
            I.laduj(efekty, bez_rzutowan(czytaj(os.path.join(kat, efekty + ".luau"))))
            I.wywolaj(I.wymagaj(efekty).get("zarejestruj"), [Ef])
            T.get("aktorzy").set(klucz, LM.do_luau(wiersz))
            um = LM.Tabela()
            for u, zmiany in wyglad.items():
                x = s.klon(Ch.get("UMIEJETNOSCI").get(u))
                for k, v in zmiany.items():
                    x.set(k, LM.do_luau(v))
                um.set(u, x)
            Ch.get("UMIEJETNOSCI_AKTORA").set(klucz, um)
        for a in self.aktorzy.values():
            w = T.get("aktorzy").get(a.klucz)
            a.wys, a.szer, a.gl = w.get("wysokosc"), w.get("szerokosc"), w.get("glebokosc")
        s.aktorzy = self.aktorzy
        self.ui = Napisy(s)
        scena = s.nowa("Folder")
        self.sesja = I.wywolaj(O.get("podglad"), [self.ui, scena, s.kamera, LM.do_luau(walka), LM.do_luau(pasywki or [])])[0]
        s.fx = self.sesja.get("fx")
        self._pozy()
        self.start = [sum(x) / 2 for x in zip(*(b.ziemia.p.t() for b in self.aktorzy.values()))]     # środek areny

    @staticmethod
    def _przed_return(t, klej, ret):
        i = t.rindex("\n" + ret)
        return t[:i] + "\n" + klej + t[i:]

    def _aktor(self, klucz):
        return next(a for a in self.aktorzy.values() if a.klucz == klucz)

    def _pozy(self):
        for strona, a in self.aktorzy.items():
            o = self.sesja.get("aktorzy").get(strona)
            tory = []
            t = o.get("klipy").get("tory")
            for i in range(1, int(t.dlugosc()) + 1):
                x = t.get(i)
                tory.append((x.get("nazwa"), x.get("czas"), x.get("waga"), bool(x.get("petla")), x.get("wydluz")))
            a.ziemia = naCF(a.czesci["HumanoidRootPart"].d["CFrame"] * CF(V3(*a.d["hrp"])).odwr())
            if a.nakladka:
                a.ziemia, a.nakladka = naCF(a.nakladka * a.ziemia), None
            nak = o.get("klipy").get("nakladki")
            a.policz(tory, {int(n): cf for n, cf in nak.d.items()} if nak is not None else None)
            a.tor = tory[-1][:2] if tory else ("-", 0)
            hrp = a.czesci["HumanoidRootPart"].d["CFrame"]
            a.odswiez()
            a.czesci["HumanoidRootPart"].d["CFrame"] = hrp

    def wo(self, nazwa, *a):
        w = self.s.I.wywolaj(self.s.indeksuj(self.sesja, nazwa), [self.sesja, *a])
        return w[0] if w else None

    def krok(self, dt):
        s = self.s
        s.zegar += dt
        s.g["workspace"].d["DistributedGameTime"] = s.zegar
        for q in [q for q in s.opoznione if q[0] <= s.zegar]:
            s.opoznione.remove(q)
            s.I.wywolaj(q[1], q[2])
        self.sesja.set("zegar", self.sesja.get("zegar") + dt)
        self.wo("krokSceny", dt * self.wo("tempoSceny", self.sesja.get("tau")), dt)
        self._pozy()

    def zdarzenie(self, umiejetnosc, kto):
        """Użycie umiejętności (albo zwykły cios „@cios”, „@krytyk”…) w dzienniku: (numer od 1, zdarzenie).
        Pierwsze, a „umiejętność#2” = drugie."""
        umiejetnosc, _, ktore = umiejetnosc.partition("#")
        ktore = int(ktore or 1)
        for i, z in enumerate(self.walka["dziennik"], 1):
            if z["kto"] == kto and z["typ"] != "efekt_nalozony" and (z["umiejetnosc"] == umiejetnosc or (umiejetnosc.startswith("@") and not z["umiejetnosc"] and z["typ"] == umiejetnosc[1:])):
                ktore -= 1
                if ktore == 0:
                    return i, z
        return None, None

    def zagraj(self, od, do_, fps=30, chwile=None, co_kamera=3):
        """Gra scenę od chwili `od` do `do_` (czas sceny); krok w czasie gracza, więc zwolnienia działają jak w grze.
        chwile = chwile sceny do obrazu (None = każda klatka): najbliższe klatki dostają kamerę i „wybrana”."""
        s, ses = self.s, self.sesja
        self.licz_kamere = False
        while ses.get("tau") < od - 0.35:                             # dojazd: bez kamery, większym krokiem
            self.krok(min(1 / 30, od - 0.3 - ses.get("tau") + 1e-3))
        wynik, i, czeka = [], 0, sorted(chwile or [])
        while ses.get("tau") < do_ and i < 900:
            przed = ses.get("tau")
            po = przed + self.wo("tempoSceny", przed) / fps
            wyb = przed >= od and (chwile is None or bool(czeka) and po >= czeka[0] - 0.5 / fps)
            while czeka and po >= czeka[0] - 0.5 / fps:
                czeka.pop(0)
            self.licz_kamere = przed < od or wyb or i % co_kamera == 0
            self.krok(1 / fps)
            i += 1
            if przed < od:
                continue
            k = s.kamera
            wynik.append({"tau": ses.get("tau"), "wybrana": wyb, "bryly": s.bryly(), "blyski": s.blyski(), "ile": s.w_uzyciu(), "kosci": {st: a.delty() for st, a in self.aktorzy.items()},
                          "klipy": {st: a.tor for st, a in self.aktorzy.items()}, "kamera": [k.get("CFrame").lista(), k.get("FieldOfView")], "ujecie": ses.get("kam").get("uj").get("typ"),
                          "napisy": [n[1:] for n in self.ui.lista if s.zegar - n[0] < 1.0]})
        return wynik

    def czasy(self, nr):
        """Chwile zdarzenia nr (czas sceny): początek, start klipu, wypuszczenie, trafienie, koniec."""
        ev = self.sesja.get("plan").get(nr)
        t = ev.get("t")
        w = {"zdarzenie": t, "klip": t + (ev.get("eStart") or 0), "trafienie": t + (ev.get("eHit") or 0), "koniec": ev.get("koniec")}
        if ev.get("tWypuszczenia") or (ev.get("lot") or 0) > 0 or ev.get("styl") == "na_siebie":
            w["wypuszczenie"] = t + (ev.get("tWypuszczenia") or ev.get("eRel") or 0)
        w["styl"], w["predkosc"] = ev.get("styl"), ev.get("predkosc")
        w["scenka"] = ev.get("choreo") and ev.get("choreo").get("scenka")
        w["brak_scenki"] = bool(w["scenka"]) and self.s.I.wymagaj("ScenkiWalki").get("SCENKI").get(w["scenka"]) is None
        return w

    def zamknij(self):
        self.s.zamknij()
