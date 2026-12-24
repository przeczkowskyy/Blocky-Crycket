# -*- coding: utf-8 -*-
"""BRONIE V3 — większe, grubsze i czytelniejsze bronie na nowe gładkie koty ras (Paweł 24.12.2026). Status: propozycja.

Nie buduje broni od nowa: bierze gotowe GLB z wynik/bronie_gladkie/ (tylko czyta) i przekształca siatkę funkcją
wzdłuż osi broni — chwyt (0, 0, 0), osie, id, liczba trójkątów, nazwy siatek (Swiec_*, Guma_*) i cięciwa zostają.
  * w strefie dłoni rękojeść grubieje tylko o RECZNA (1,12) i nie zmienia długości,
  * część robocza rośnie: szerokość sx, grubość sz, długość sl (tablica przedziałów po y na broń w KONFIG),
  * krawędzie są rozjaśnione w teksturze (gradient jasności na każdy ton palety, liczony z normalnych).
    python -B swiat/postacie/bronie_v3.py [buduj] [id …] [--s 1.5] [--wyj folder]
Nowa broń: wpis w KONFIG albo profil domyślny dla rodzaju (PROFILE) — bez Blendera, ok. 1 s na sztukę.
"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
ZRODLO = os.path.join(TU, "wynik", "bronie_gladkie")
WYNIK = os.path.join(TU, "wynik", "bronie_v3")
S = 1.5                  # przyjęta skala części roboczej (próby 1,25 / 1,5 / 1,75: wynik/bronie_v3/proby_skali.jpg)
RECZNA = 1.12            # pogrubienie samej rękojeści
PRZEJSCIE = 0.14         # na tylu studach rękojeść przechodzi w część roboczą

# g: (dół, góra) strefy dłoni; rob: (szer, grub, dług) jako mnożniki skali S — współczynnik = 1 + (S − 1)·m;
# glowica: (od y, szer, grub, dług) druga strefa; dol: (szer, grub) pod dłonią; luk: łęczysko (krzywa w YZ)
KONFIG = {
    "kot_rycerz_kamien_na_kijku": {"rob": (0.5, 0.5, 0.0), "glowica": (0.85, 0.35, 0.45, 0.1), "dol": (0.4, 0.4), "kamien": True},
    "kot_rycerz_podworkowy_miecz": {"rob": (1.1, 1.2, -0.35), "dol": (0.4, 0.6), "buduj": "sztacheta"},
    "kot_rycerz_targowy_miecz": {"rob": (1.0, 2.4, 0.1), "dol": (0.0, 0.0), "buduj": "tasak"},
    "kot_rycerz_kuchenny_miecz": {"rob": (2.6, 2.6, 0.05), "dol": (0.6, 0.6), "obrot": (-10, 0, 0)},
    "zwiad_proca_z_galezi": {"rob": (0.8, 1.6, 0.5), "dol": (0.5, 0.6), "srodek": 0.3},
    "zwiad_luk_z_wieszaka": {"luk": True, "rob": (4.0, 2.8, 0.3), "srodek": 0.45, "g": (-0.2, 0.22)},
    "zwiad_noz_do_masla": {"rob": (1.4, 3.0, 0.15), "dol": (0.5, 0.7)},
    "zwiad_sztylet_z_szyszki": {"rob": (1.4, 3.0, 0.7), "dol": (0.3, 0.3)},
    "mag_rozdzka_z_patyka": {"rob": (2.4, 2.4, 0.0), "glowica": (1.05, 1.2, 1.3, 0.0), "dol": (0.6, 0.8), "srodek": 0.3,
                             "obrot": (-50, 0, 20), "dol_dl": 0.6, "galazki": True,
                             "jasne": {"FFB648": "FFC23C", "FFE066": "FFEA5C", "FFF7C8": "FFFBE0"}},
    "mag_kostur_z_miotly": {"rob": (1.2, 1.4, 0.1), "glowica": (0.75, 0.8, 1.8, 0.35), "dol": (0.9, 0.9), "srodek": 0.3},
    "mag_walek_czarodziejski": {"rob": (1.1, 1.1, -0.2), "glowica": (1.66, 1.7, 1.7, 0.8), "dol": (0.6, 0.6),
                                "jasne": {"B06AE0": "DC84FF", "E9C8FF": "FFF0FF"}},
    "mag_rozdzka_ze_swieczki": {"rob": (1.2, 1.2, 0.0), "dol": (0.5, 0.5), "obrot": (-50, 0, 20), "dol_dl": 0.6,
                                "buduj": "swieczka"},
}
PROFILE = {"miecz": {"rob": (1.2, 2.4, 0.3), "dol": (0.6, 0.8)}, "topor": {"rob": (0.9, 1.8, 0.3), "dol": (0.6, 0.6)},
           "mlot": {"rob": (0.6, 0.6, 0.2), "dol": (0.4, 0.4)}, "dzida": {"rob": (1.6, 1.6, 0.1), "dol": (0.6, 0.6)},
           "sztylet": {"rob": (1.4, 2.8, 0.6), "dol": (0.4, 0.5)}, "luk": {"luk": True, "rob": (3.0, 2.2, 0.2), "srodek": 0.45},
           "proca": {"rob": (0.8, 1.6, 0.5), "dol": (0.5, 0.6), "srodek": 0.3},
           "rozdzka": {"rob": (1.4, 1.6, 0.4), "dol": (0.6, 0.6), "srodek": 0.3},
           "kostur": {"rob": (1.1, 1.3, 0.1), "dol": (0.8, 0.8), "srodek": 0.3}}
GRUPY_ID = list(KONFIG)
DOBRANE = os.path.join(WYNIK, "dobrane.json")          # poprawki konfiguracji dobrane pod bramki (bronie_v3_dobierz.py)


def konfiguracja(id_, rodzaj=None):
    k = dict(KONFIG.get(id_) or PROFILE[rodzaj])
    if os.path.isfile(DOBRANE):
        with open(DOBRANE, encoding="utf-8") as f:
            k.update(json.load(f).get(id_, {}))
    return k


def _macierz(rx, ry, rz):
    """Obrót modelu wokół chwytu (stopnie; X, potem Y, potem Z w kolejności Roblox Rx·Ry·Rz)."""
    ax, ay, az = np.radians([rx, ry, rz])
    Rx = np.array([[1, 0, 0], [0, np.cos(ax), -np.sin(ax)], [0, np.sin(ax), np.cos(ax)]])
    Ry = np.array([[np.cos(ay), 0, np.sin(ay)], [0, 1, 0], [-np.sin(ay), 0, np.cos(ay)]])
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


def _gladko(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


class Ksztalt:
    """Odwzorowanie punktów broni (chwyt 0, oś +Y) → nowe punkty."""

    def __init__(self, k, V, s=S):
        f = lambda m: 1.0 + (s - 1.0) * m                                                              # noqa: E731
        gd, gg = k.get("g", (-0.27, 0.24))
        sx, sz, sl = (f(m) for m in k["rob"])
        dx, dz = (f(m) for m in k.get("dol", (k["rob"][0], k["rob"][1])))
        luk = k.get("luk", False)
        y = np.linspace(-3.0, 4.0, 1401)
        gora, dol = _gladko((y - gg) / PRZEJSCIE), _gladko((gd - y) / PRZEJSCIE)
        X = RECZNA + gora * (sx - RECZNA) + dol * ((sx if luk else dx) - RECZNA)
        Z = RECZNA + gora * (sz - RECZNA) + dol * ((sz if luk else dz) - RECZNA)
        L = 1.0 + gora * (sl - 1.0) + (dol * (sl - 1.0) if luk else 0.0) + dol * (k.get("dol_dl", 1.0) - 1.0)  # trzonek pod dłonią
        if "glowica" in k:
            y0, hx, hz, hl = k["glowica"]
            h = _gladko((y - y0) / 0.25)
            X, Z, L = X + h * (f(hx) - X), Z + h * (f(hz) - Z), L + h * (f(hl) - L)
        Y = np.concatenate([[0.0], np.cumsum((L[1:] + L[:-1]) / 2 * np.diff(y))])
        Y -= np.interp(0.0, y, Y)
        # „bok”: osobny mnożnik szerokości od strony ciała (+X), gdy szerokie ostrze wchodziło w głowę albo tułów
        self.Xp = X + gora * (f(k["bok"]) - sx) if "bok" in k else X
        self.y, self.Y, self.X, self.Z = y, Y, X, Z
        # linia środkowa (mediana przekroju, wygładzona): grubość rośnie wokół niej, a sama linia mniej (`srodek`)
        self.kc = 1.0 + (s - 1.0) * k["srodek"] if "srodek" in k else None
        ys = np.arange(V[:, 1].min(), V[:, 1].max() + 0.08, 0.08)
        C = []
        for v in ys:
            m = np.abs(V[:, 1] - v) < 0.1
            C.append((V[m][:, [0, 2]].min(0) + V[m][:, [0, 2]].max(0)) / 2 if m.any() else (C[-1] if C else np.zeros(2)))
        C = np.array(C)
        if luk:                                   # ozdoby przy majdanie (hak wieszaka) nie przesuwają linii łęczyska
            poza = (ys < gd - 0.05) | (ys > gg + 0.05)
            for j in (0, 1):
                C[:, j] = np.interp(ys, ys[poza], C[poza, j])
        ker = np.ones(5) / 5
        self.ys = ys
        self.C = np.stack([np.convolve(np.pad(C[:, j], 2, mode="edge"), ker, "valid") for j in (0, 1)], 1)

    def __call__(self, P):
        P = np.asarray(P, float)
        out = P.copy()
        y = P[:, 1]
        for j, os_, sk in ((0, 0, self.X), (2, 1, self.Z)):
            k = np.interp(y, self.y, sk)
            c = np.interp(y, self.ys, self.C[:, os_]) if self.kc is not None else 0.0
            kc = np.where((y > -0.3) & (y < 0.3), 1.0, self.kc) if self.kc is not None else 0.0
            if self.kc is not None:
                kc = 1.0 + (self.kc - 1.0) * _gladko((np.abs(y) - 0.2) / 0.3)
            if j == 0:
                k = np.where(P[:, 0] - c > 0, np.interp(y, self.y, self.Xp), k)
            out[:, j] = c * kc + (P[:, j] - c) * k
        out[:, 1] = np.interp(y, self.y, self.Y)
        return out

    def normalne(self, P, N, h=1e-3):
        J = np.stack([(self(P + h * np.eye(3)[i]) - self(P - h * np.eye(3)[i])) / (2 * h) for i in range(3)], 2)
        M = np.einsum("nij,ni->nj", np.linalg.inv(J), N)
        return M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)


# =========================================================================== GLB
def czytaj_glb(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def zapisz_glb(p, g, dane):
    dane += b"\0" * (-len(dane) % 4)
    g["buffers"][0]["byteLength"] = len(dane)
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(p, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(dane)) + struct.pack("<II", len(j), 0x4E4F534A) + j
                + struct.pack("<II", len(dane), 0x004E4942) + dane)


def _tablica(g, dane, nr, n):
    a = g["accessors"][nr]
    v = g["bufferViews"][a["bufferView"]]
    assert a["componentType"] == 5126 and v.get("byteStride") in (None, 4 * n)
    od = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(dane, "<f4", a["count"] * n, od).reshape(-1, n)          # widok do zapisu


def _indeksy(g, dane, nr):
    a = g["accessors"][nr]
    v = g["bufferViews"][a["bufferView"]]
    t = {5121: "<u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
    return np.frombuffer(bytes(dane), t, a["count"], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3).astype(int)


# =========================================================================== jasne krawędzie
def _jasnosc(P, N, F, y):
    """0…1 na wierzchołek: brzegi płaskich części (normalna w płaszczyźnie ostrza) i górne lewe boki brył okrągłych."""
    _u, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True)
    inv = inv.ravel()
    rodzic = np.arange(inv.max() + 1)

    def korzen(i):
        while rodzic[i] != i:
            rodzic[i] = rodzic[rodzic[i]]
            i = rodzic[i]
        return i
    for a, b, c in inv[F]:
        for q in (b, c):
            rodzic[korzen(q)] = korzen(a)
    czesc = np.array([korzen(i) for i in inv])
    L = np.zeros(len(P))
    swiatlo = np.array([-0.55, 0.65, 0.52])
    for c in np.unique(czesc):
        m = czesc == c
        w, v = np.linalg.eigh(np.cov((P[m] - P[m].mean(0)).T))
        r = np.sqrt(np.maximum(w, 1e-9))
        plaskosc = _gladko((0.55 - r[0] / r[1]) / 0.3)
        brzeg = _gladko((np.sqrt(np.clip(1 - (N[m] @ v[:, 0]) ** 2, 0, 1)) - 0.45) / 0.45)
        polysk = _gladko((N[m] @ swiatlo - 0.55) / 0.4)
        L[m] = plaskosc * brzeg + (1 - plaskosc) * 0.75 * polysk
    return L * _gladko((np.abs(y - 0.0) - 0.22) / 0.15)


def _tony(obraz, uv):
    """(kolory RRGGBB, numer koloru na wierzchołek) z palety tekstury źródłowej."""
    W, H = obraz.size
    a = np.array(obraz.convert("RGB"))
    px = a[np.clip((uv[:, 1] * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1)]
    t, nr = np.unique(px, axis=0, return_inverse=True)
    return ["%02X%02X%02X" % tuple(c) for c in t], nr.ravel()


def _atlas(kolory):
    """Atlas: wiersz = ton, kolumny = od koloru bazowego do rozjaśnionego (ciemne rozjaśniane słabiej)."""
    tony = np.array([[int(k[i:i + 2], 16) for i in (0, 2, 4)] for k in kolory], float) / 255.0
    t = np.linspace(0, 1, 32)[None, :, None]
    c = tony[:, None, :]
    szary = c.mean(2, keepdims=True)
    c = np.clip(szary + (c - szary) * 1.08, 0, 1)                              # ciut żywiej (mały kadr na telefonie)
    jasny = 1 - (1 - c) * (1 - (0.08 + 0.34 * _gladko((c.max(2, keepdims=True) - 0.3) / 0.45)))  # żelazo zostaje ciemne
    jasny = jasny * np.array([1.0, 0.99, 0.95])
    atlas = np.repeat(np.round((c * 0.94 + (jasny - c * 0.94) * t) * 255).astype(np.uint8), 4, axis=0)
    return Image.fromarray(np.repeat(atlas, 4, axis=1))


# =========================================================================== dodatki: rurki, ociosany kamień, świecące części
def _rurka(punkty, promienie, boki=5):
    """Zamknięta rurka wzdłuż łamanej (promień na punkt) → (V, N, F)."""
    P = np.asarray(punkty, float)
    V, N, F = [], [], []
    for i, q in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        u = np.cross(t, [0.3, 0.5, 0.8])
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        for j in range(boki):
            k = 2 * np.pi * j / boki
            n = u * np.cos(k) + w * np.sin(k)
            V.append(q + n * promienie[i])
            N.append(n)
    for i in range(len(P) - 1):
        for j in range(boki):
            a, b = i * boki + j, i * boki + (j + 1) % boki
            F += [[a, b, b + boki], [a, b + boki, a + boki]]
    for i, znak in ((0, -1), (len(P) - 1, 1)):                    # czubki
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) * znak
        t /= np.linalg.norm(t)
        V.append(P[i] + t * promienie[i])
        N.append(t)
        for j in range(boki):
            a, b = i * boki + j, i * boki + (j + 1) % boki
            F.append([a, b, len(V) - 1] if znak > 0 else [b, a, len(V) - 1])
    return np.array(V), np.array(N), np.array(F)


class Siatka:
    """Jedna siatka w pamięci: pozycje, normalne, numer koloru na wierzchołek, trójkąty."""

    def __init__(self, V, N, ton, F, kolory):
        self.V, self.N, self.ton, self.F, self.kolory = V, N, ton, F, list(kolory)

    def kolor(self, k):
        if k not in self.kolory:
            self.kolory.append(k)
        return self.kolory.index(k)

    def dodaj(self, V, N, F, kolor):
        self.F = np.concatenate([self.F, F + len(self.V)])
        self.V, self.N = np.concatenate([self.V, V]), np.concatenate([self.N, N])
        self.ton = np.concatenate([self.ton, np.full(len(V), self.kolor(kolor))])

    def wytnij(self, maska_scian):
        """Wyjmuje ściany z siatki i zwraca je jako osobną Siatka."""
        def czesc(F):
            uzyte, nowe = np.unique(F, return_inverse=True)
            return self.V[uzyte], self.N[uzyte], self.ton[uzyte], nowe.reshape(-1, 3)
        inna = Siatka(*czesc(self.F[maska_scian]), self.kolory)
        self.V, self.N, self.ton, self.F = czesc(self.F[~maska_scian])
        return inna

    def sciany_tonow(self, kolory):
        nr = [self.kolory.index(k) for k in kolory if k in self.kolory]
        return np.isin(self.ton[self.F], nr).all(1)


def _trafienie(sm, maska_scian, o, d):
    """Najdalsze przecięcie promienia o + t·d ze ścianami siatki (punkt, normalna) albo None."""
    A, B, C = (sm.V[sm.F[:len(maska_scian)][maska_scian][:, i]] for i in range(3))
    e1, e2 = B - A, C - A
    h = np.cross(d, e2)
    det = (e1 * h).sum(1)
    det[np.abs(det) < 1e-9] = 1e-9
    s = o - A
    u = (s * h).sum(1) / det
    q = np.cross(s, e1)
    v = (q @ d) / det
    t = (e2 * q).sum(1) / det
    ok = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1 + 2e-4) & (t > 0)
    if not ok.any():
        return None
    i = np.nonzero(ok)[0][t[ok].argmax()]
    n = np.cross(e1[i], e2[i])
    return o + d * t[i], n / np.linalg.norm(n)


KAMIEN = {"8E9BAD": "666B74", "B9C4D2": "8B9098", "62708A": "4A4F58"}          # szarości z ikony
PLASZCZYZNY = [(0.2, 0.9, 0.35), (-0.75, 0.25, 0.6), (0.7, -0.2, 0.68), (-0.1, -0.35, 0.93), (0.85, 0.45, -0.25),
               (-0.9, -0.35, -0.2), (0.15, 0.3, -0.94), (-0.45, 0.8, -0.4), (0.4, -0.9, -0.15), (0.55, 0.55, 0.63)]


def _ociosaj(sm):
    """Głowica Kamienia na Kijku: z jajka kilka miękkich płaszczyzn, szarości z ikony, pęknięcia i jasny odprysk."""
    kamien = sm.sciany_tonow(list(KAMIEN))
    iv = np.unique(sm.F[kamien])
    srodek = (sm.V[iv].min(0) + sm.V[iv].max(0)) / 2
    plaszcz = [(np.array(n) / np.linalg.norm(n), 0.80) for n in PLASZCZYZNY]
    plaszcz = [(n, u * float(((sm.V[iv] - srodek) @ n).max())) for n, u in plaszcz]
    w_glowie = np.linalg.norm((sm.V - srodek) / ((sm.V[iv].max(0) - sm.V[iv].min(0)) / 2), axis=1) < 1.45
    luz = np.where(np.isin(np.arange(len(sm.V)), iv), 0.0, 0.03)              # sznur zostaje na wierzchu

    def tnij(P, luzy):
        Q = P.copy()
        for n, d in plaszcz:
            s = (Q - srodek) @ n - d - luzy
            Q -= np.outer(np.maximum(s, 0) * 0.92, n)
        return Q
    P, l = sm.V[w_glowie], luz[w_glowie]
    h = 1e-3
    J = np.stack([(tnij(P + h * np.eye(3)[i], l) - tnij(P - h * np.eye(3)[i], l)) / (2 * h) for i in range(3)], 2)
    N = np.einsum("nij,ni->nj", np.linalg.inv(J), sm.N[w_glowie])
    sm.N[w_glowie] = N / np.linalg.norm(N, axis=1, keepdims=True)
    sm.V[w_glowie] = tnij(P, l)
    for stary, nowy in KAMIEN.items():
        if stary in sm.kolory:
            sm.kolory[sm.kolory.index(stary)] = nowy
    kamien = sm.sciany_tonow(list(KAMIEN.values()))
    pole = lambda kier: _trafienie(sm, kamien, srodek, np.array(kier, float) / np.linalg.norm(kier))           # noqa: E731
    # odpryski: jasne ściany wokół punktu na przedniej i tylnej powierzchni
    jasne = np.zeros(len(sm.F), bool)
    Fc = sm.V[sm.F].mean(1)
    for kier, r in (((-0.5, 0.45, 0.75), 0.17), ((0.55, 0.2, -0.8), 0.15), ((-0.85, 0.3, -0.2), 0.14)):
        t = pole(kier)
        if t:
            jasne |= kamien & (np.linalg.norm((Fc - t[0]) * (1.0, 1.5, 1.0), axis=1) < r)
    if jasne.any():
        odp = sm.wytnij(jasne)
        sm.dodaj(odp.V, odp.N, odp.F, "CDD0D4")
        kamien = sm.sciany_tonow(list(KAMIEN.values()))
    for linia in (((0.15, 0.95, 0.7), (0.3, 0.5, 0.95), (0.12, 0.2, 1.0), (0.35, -0.15, 0.95), (0.3, -0.55, 0.85)),
                  ((0.3, 0.5, 0.95), (0.6, 0.35, 0.75), (0.8, 0.0, 0.6)),
                  ((-0.2, 0.9, -0.7), (-0.35, 0.4, -0.95), (-0.15, 0.05, -1.0), (-0.45, -0.4, -0.85)),
                  ((-0.95, 0.55, 0.3), (-1.0, 0.1, 0.1), (-0.9, -0.3, 0.45))):
        gesto = [np.array(a_) + (np.array(b_) - np.array(a_)) * q for a_, b_ in zip(linia, linia[1:]) for q in (0, 0.5)]
        pk = [pole(k) for k in gesto + [np.array(linia[-1])]]
        pk = [t[0] + t[1] * (0.008 if t[1] @ (t[0] - srodek) > 0 else -0.008) for t in pk if t]
        if len(pk) > 2:
            r = 0.042 * np.sin(np.linspace(0.3, np.pi - 0.3, len(pk)))
            sm.dodaj(*_rurka(pk, r, 4), "202228")


# =========================================================================== części budowane od nowa wg ikony
def _skladowe(sm):
    """Numer spójnej części (po pozycjach) na trójkąt."""
    inv = np.unique(np.round(sm.V, 4), axis=0, return_inverse=True)[1].ravel()
    r = np.arange(inv.max() + 1)

    def korzen(i):
        while r[i] != i:
            r[i] = r[r[i]]
            i = r[i]
        return i
    for a, b, c in inv[sm.F]:
        for q in (b, c):
            r[korzen(q)] = korzen(a)
    return np.array([korzen(inv[f[0]]) for f in sm.F])


def _zostaw_ponizej(sm, y):
    """Usuwa całe części, których środek leży powyżej y (rękojeść zostaje zamknięta)."""
    cz = _skladowe(sm)
    zle = [c for c in np.unique(cz) if sm.V[np.unique(sm.F[cz == c]), 1].mean() > y]
    sm.wytnij(np.isin(cz, zle))


def _plaskie(sm, sciany, kolor):
    """Ściany (listy punktów, przeciwnie do zegara patrząc z zewnątrz) z płaskimi normalnymi."""
    V, N, F = [], [], []
    for pk in sciany:
        pk = np.asarray(pk, float)
        n = sum(np.cross(pk[i], pk[(i + 1) % len(pk)]) for i in range(len(pk)))
        n = n / max(np.linalg.norm(n), 1e-9)
        o = len(V)
        V += list(pk)
        N += [n] * len(pk)
        F += [[o, o + i, o + i + 1] for i in range(1, len(pk) - 1)]
    sm.dodaj(np.array(V), np.array(N), np.array(F), kolor)


def _plyta(sm, obrys, hz, faza, kolor, kolor_fazy=None, z0=0.0):
    """Wypukły wielokąt XY wyciągnięty na grubość 2·hz z fazowaną krawędzią (zamknięta bryła)."""
    P = np.asarray(obrys, float)
    if sum(P[i, 0] * P[(i + 1) % len(P), 1] - P[(i + 1) % len(P), 0] * P[i, 1] for i in range(len(P))) < 0:
        P = P[::-1]
    srodek = P.mean(0)
    Q = P - (P - srodek) / np.linalg.norm(P - srodek, axis=1)[:, None] * faza * 1.4       # wsunięty obrys lica
    przod = [[*q, z0 + hz] for q in Q]
    tyl = [[*q, z0 - hz] for q in Q]
    bp = [[*q, z0 + hz - faza] for q in P]
    bt = [[*q, z0 - hz + faza] for q in P]
    n = len(P)
    _plaskie(sm, [przod, tyl[::-1]], kolor)
    _plaskie(sm, [[bp[i], bp[(i + 1) % n], przod[(i + 1) % n], przod[i]] for i in range(n)]
             + [[tyl[i], tyl[(i + 1) % n], bt[(i + 1) % n], bt[i]] for i in range(n)], kolor_fazy or kolor)
    _plaskie(sm, [[bt[i], bt[(i + 1) % n], bp[(i + 1) % n], bp[i]] for i in range(n)], kolor_fazy or kolor)


def _obrot(sm, profil, kolor, segm=14, sx=1.0, sz=1.0, cx=0.0, cz=0.0):
    """Bryła obrotowa: profil (r, y) od osi u dołu do osi u góry."""
    k = np.linspace(0, 2 * np.pi, segm, endpoint=False)
    V, N, F = [], [], []
    for i, (r, y) in enumerate(profil):
        ra, ya = profil[max(i - 1, 0)]
        rb, yb = profil[min(i + 1, len(profil) - 1)]
        nr, ny = yb - ya, -(rb - ra)
        for q in k:
            V.append([cx + r * sx * np.cos(q), y, cz + r * sz * np.sin(q)])
            n = np.array([nr * np.cos(q) / sx, ny if r > 1e-6 else (-1.0 if i == 0 else 1.0), nr * np.sin(q) / sz])
            if r <= 1e-6:
                n = np.array([0.0, -1.0 if i == 0 else 1.0, 0.0])
            N.append(n / max(np.linalg.norm(n), 1e-9))
    for i in range(len(profil) - 1):
        for j in range(segm):
            a, b = i * segm + j, i * segm + (j + 1) % segm
            if profil[i][0] > 1e-6:
                F.append([a, a + segm, b])
            if profil[i + 1][0] > 1e-6:
                F.append([b, a + segm, b + segm])
    sm.dodaj(np.array(V), np.array(N), np.array(F), kolor)


def _przemaluj(sm, mapa):
    for stary, nowy in mapa.items():
        if stary in sm.kolory:
            sm.kolory[sm.kolory.index(stary)] = nowy


def _sztacheta(sm):
    """Miecz ze Sztachety z ikony: gruba deska ze szpicem, jelec z deski, brązowe łaty (także na kancie), gwóźdź."""
    _zostaw_ponizej(sm, 0.24)
    _przemaluj(sm, {k: "%02X%02X%02X" % tuple(int(int(k[i:i + 2], 16) * 0.66) for i in (0, 2, 4)) for k in list(sm.kolory)})
    L, P = -0.25, 0.15                                                       # węższa od strony ciała (+X)
    _plyta(sm, [(L, 0.40), (P, 0.40), (P, 1.30), (-0.05, 1.68), (L, 1.30)], 0.11, 0.045, "D9D2C4", "F4EFE3")
    _plyta(sm, [(-0.37, 0.25), (0.25, 0.25), (0.25, 0.43), (-0.37, 0.43)], 0.14, 0.04, "BBAF98", "DDD3BF")
    for x0, y0, w, h in ((L + 0.05, 0.62, 0.17, 0.13), (-0.03, 0.98, 0.15, 0.17), (L + 0.08, 1.24, 0.12, 0.09)):
        _plyta(sm, [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], 0.128, 0.012, "8A5A36")
    for x, y in ((L, 0.78), (L, 1.12), (P, 0.62), (P, 0.95)):               # łaty na kancie
        _plyta(sm, [(x - 0.022, y), (x + 0.022, y), (x + 0.022, y + 0.15), (x - 0.022, y + 0.15)], 0.085, 0.01, "8A5A36")
    k = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    _plyta(sm, [(-0.05 + 0.055 * np.cos(q), 0.84 + 0.055 * np.sin(q)) for q in k], 0.14, 0.015, "3C3F4A")


def _tasak(sm):
    """Tasak z ikony: jasne grube ostrze (widać je też z kantu), ciemny gruby grzbiet z zębami, otwór.
    Szerokość 0,7, góra 1,08, odsunięcie 0,07 i grubość 0,8 wynikają z bramek (większy wchodził w tułów i włosy elfa)."""
    _zostaw_ponizej(sm, 0.42)
    y0, y1 = 0.45, 1.08
    X = lambda x: (x - 0.05) * 0.7 - 0.07                                       # noqa: E731
    _plyta(sm, [(X(-0.55), y0), (X(0.04), y0), (X(0.04), y1), (X(-0.55), y1)], 0.068, 0.028, "8E97A8", "AEB7C6")
    _plyta(sm, [(X(-0.66), y0 + 0.02), (X(-0.52), y0 + 0.02), (X(-0.52), y1 - 0.02), (X(-0.66), y1 - 0.02)], 0.060, 0.036, "D8DEE8", "F4F7FB")
    _plyta(sm, [(X(-0.01), y0 - 0.04), (X(0.11), y0 - 0.04), (X(0.11), y1 + 0.03), (X(-0.01), y1 + 0.03)], 0.112, 0.04, "565D6E", "737B8C")
    for y in (y0 + (y1 - y0) * 0.30, y0 + (y1 - y0) * 0.66):
        _plyta(sm, [(X(0.09), y), (X(0.17), y + 0.04), (X(0.17), y + 0.12), (X(0.09), y + 0.16)], 0.060, 0.015, "565D6E", "737B8C")
    k = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for r, hz, kol in ((0.11, 0.08, "C6CDD9"), (0.072, 0.09, "2A2D36")):
        _plyta(sm, [(X(-0.36) + r * 0.7 * np.cos(q), y1 - 0.19 + r * 0.7 * np.sin(q)) for q in k], hz, 0.008, kol)


def _swieczka(sm):
    """Różdżka ze Świeczki z ikony: złoty kołnierz, smukła świeca z zaciekami, spiczasty płomień-kropla."""
    _zostaw_ponizej(sm, 0.3)
    _obrot(sm, [(0, 0.28), (0.13, 0.29), (0.22, 0.37), (0.235, 0.43), (0.2, 0.47), (0.17, 0.45), (0, 0.45)], "E2AE44")
    for q in np.linspace(0, 2 * np.pi, 8, endpoint=False):                   # ząbki kołnierza
        d = np.array([np.cos(q), 0, np.sin(q)])
        sm.dodaj(*_rurka([d * 0.2 + (0, 0.44, 0), d * 0.245 + (0, 0.52, 0)], (0.04, 0.012), 4), "F6CF66")
    _obrot(sm, [(0, 0.42), (0.14, 0.44), (0.132, 0.9), (0.13, 1.36), (0.148, 1.43), (0.115, 1.47), (0, 1.44)], "FBF1D8")
    for kat, dl in ((20, 0.50), (115, 0.26), (200, 0.62), (290, 0.34)):
        d = np.array([np.cos(np.radians(kat)), 0, np.sin(np.radians(kat))])
        pk = [d * 0.11 + (0, 1.45, 0), d * 0.147 + (0, 1.38, 0), d * 0.142 + (0, 1.45 - dl * 0.6, 0), d * 0.15 + (0, 1.45 - dl, 0)]
        sm.dodaj(*_rurka(pk, (0.035, 0.038, 0.027, 0.046), 6), "FFF9EA")
    sm.dodaj(*_rurka([(0, 1.43, 0), (0.008, 1.50, 0), (0.0, 1.55, 0)], (0.018, 0.016, 0.012), 4), "4A342A")
    _obrot(sm, [(0, 1.52), (0.066, 1.55), (0.108, 1.63), (0.092, 1.72), (0.048, 1.82), (0, 1.94)], "FF7A14", 12)
    for sx, sz in ((0.68, 1.38), (1.38, 0.68)):                             # żółty środek wystaje z czterech stron
        _obrot(sm, [(0, 1.54), (0.058, 1.57), (0.088, 1.63), (0.066, 1.71), (0, 1.82)], "FFD93A", 10, sx, sz)


BUDOWANE = {"sztacheta": _sztacheta, "tasak": _tasak, "swieczka": _swieczka}
SWIECI_WLASNE = ("FF7A14", "FFD93A")                                         # malowane jak świecące (bez Neon)


def _galazki(sm):
    """Różdżka z Patyka: dwie grubsze boczne gałązki i promienie iskry z ikony."""
    y1 = sm.V[:, 1].max()
    for y, strona, dl in ((0.46, -1, 0.30), (0.78, 1, 0.34)):
        m = np.abs(sm.V[:, 1] - y) < 0.09
        c = (sm.V[m].min(0) + sm.V[m].max(0)) / 2
        a = np.array([c[0], y, c[2]])
        pk = [a, a + [strona * dl * 0.55, dl * 0.35, 0.02], a + [strona * dl * 0.8, dl * 0.9, 0.03]]
        sm.dodaj(*_rurka(pk, (0.075, 0.058, 0.035)), "8A5434")
    m = sm.V[:, 1] > y1 - 0.12
    c = (sm.V[m].min(0) + sm.V[m].max(0)) / 2
    for kat in (-105, -52, 0, 52, 105):
        d = np.array([np.sin(np.radians(kat)), np.cos(np.radians(kat)), 0.0])
        sm.dodaj(*_rurka([c + d * 0.17, c + d * 0.25, c + d * 0.34], (0.012, 0.045, 0.008), 4), "FFE066")


def przerob(id_, s=S, wyj=WYNIK, rodzaj=None, zrodlo=ZRODLO):
    k = konfiguracja(id_, rodzaj)
    g, dane = czytaj_glb(os.path.join(zrodlo, id_ + ".glb"))
    prymy = [(nd["name"], nd, p) for nd in g["nodes"] if "mesh" in nd for p in g["meshes"][nd["mesh"]]["primitives"]]
    assert not any(set(nd) & {"translation", "rotation", "scale", "matrix"} for _n, nd, _p in prymy), "węzeł z przekształceniem"
    glowne = [p for n, _nd, p in prymy if not n.startswith(("Guma_", "Swiec_", "Orbita_", "Cieciwa"))]
    V = np.concatenate([_tablica(g, dane, p["attributes"]["POSITION"], 3) for p in glowne]).astype(float)
    ks = Ksztalt(k, V, s)
    obrot = _macierz(*k.get("obrot", (0, 0, 0)))
    gotowe, liczba = [], 0                                                  # (nazwa, prymityw, Siatka, atlas?, jasne tony)
    ef_p = os.path.join(zrodlo, id_ + "_efekty.json")
    ef = json.load(open(ef_p, encoding="utf-8")) if os.path.isfile(ef_p) else None
    orbity = {}
    for nazwa, nd, p in prymy:
        at = p["attributes"]
        P = _tablica(g, dane, at["POSITION"], 3).astype(float)
        N = _tablica(g, dane, at["NORMAL"], 3).astype(float)
        F = _indeksy(g, dane, p["indices"])
        mat = g["materials"][p["material"]] if "material" in p else {}
        tx = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        stala = tx is None or "TEXCOORD_0" not in at or nazwa.startswith(("Swiec_", "Orbita_", "Cieciwa"))   # bez zmiany palety
        if stala:
            kolory, ton = [], np.zeros(len(P), int)
        else:
            bv = g["bufferViews"][g["images"][g["textures"][tx["index"]]["source"]]["bufferView"]]
            png = bytes(dane[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
            kolory, ton = _tony(Image.open(io.BytesIO(png)), _tablica(g, dane, at["TEXCOORD_0"], 2).astype(float))
        sm = Siatka(P, N, ton, F, kolory)
        jasne = []
        if nazwa.startswith("Guma_"):                                   # kieszonka: ten sam kształt, tylko przesunięta
            c = sm.V.mean(0)
            sm.V = (sm.V - c) * 1.25 + ks(c[None])[0]
        elif nazwa.startswith("Orbita_"):                               # krążące: sztywno, lekko większe
            c = (sm.V.min(0) + sm.V.max(0)) / 2
            orbity[nazwa] = (c, ks(c[None])[0])
            sm.V = (sm.V - c) * (1 + (s - 1) * 0.3 * k.get("orb", 1.0)) + orbity[nazwa][1]
        elif nazwa.startswith("Cieciwa"):                               # prosta cięciwa idzie za swoimi końcami
            y1, y0 = sm.V[:, 1].max(), sm.V[:, 1].min()
            gora = sm.V[sm.V[:, 1] > y1 - 0.02].mean(0)
            dol = sm.V[sm.V[:, 1] < y0 + 0.02].mean(0)
            u = ((sm.V[:, 1] - y0) / (y1 - y0))[:, None]
            sm.V = sm.V + u * (ks(gora[None])[0] - gora) + (1 - u) * (ks(dol[None])[0] - dol)
        else:
            sm.V, sm.N = ks(sm.V), ks.normalne(sm.V, sm.N)
        if nazwa == id_:
            if k.get("kamien"):
                _ociosaj(sm)
            if k.get("galazki"):
                _galazki(sm)
            if k.get("buduj"):
                BUDOWANE[k["buduj"]](sm)
            if "po" in k:                                             # przesunięcie i długość części roboczej (dobór)
                dx, dl = k["po"]
                g_ = sm.V[:, 1] > 0.42
                sm.V[g_, 0] += dx
                sm.V[g_, 1] = 0.42 + (sm.V[g_, 1] - 0.42) * dl
            _przemaluj(sm, k.get("jasne", {}))
            jasne = list(k.get("jasne", {}).values()) + list(SWIECI_WLASNE)
        sm.V, sm.N = sm.V @ obrot.T, sm.N @ obrot.T
        gotowe.append((nazwa, p, sm, not stala, jasne))
    dane = bytearray(dane)

    def widok(b, cel=None):
        nonlocal dane
        dane += b"\0" * (-len(dane) % 4)
        g["bufferViews"].append(dict({"buffer": 0, "byteOffset": len(dane), "byteLength": len(b)}, **({"target": cel} if cel else {})))
        dane += b
        return len(g["bufferViews"]) - 1

    def akcesor(tab, typ, ct=5126, cel=34962):
        a = {"bufferView": widok(tab.tobytes(), cel), "componentType": ct, "count": len(tab), "type": typ}
        if typ == "VEC3":
            a["min"], a["max"] = [float(v) for v in tab.min(0)], [float(v) for v in tab.max(0)]
        g["accessors"].append(a)
        return len(g["accessors"]) - 1

    def geometria(p, sm, uv):
        at = {"POSITION": akcesor(sm.V.astype("<f4"), "VEC3"), "NORMAL": akcesor(sm.N.astype("<f4"), "VEC3")}
        if uv is not None:
            at["TEXCOORD_0"] = akcesor(uv.astype("<f4"), "VEC2")
        elif "TEXCOORD_0" in p["attributes"]:
            at["TEXCOORD_0"] = p["attributes"]["TEXCOORD_0"]
        p["attributes"] = at
        p["indices"] = akcesor(sm.F.astype("<u4").reshape(-1), "SCALAR", 5125, 34963)

    zrodlo_obrazu = lambda q: g["textures"][g["materials"][q["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]  # noqa: E731
    cudze = {zrodlo_obrazu(p) for _n, p, _sm, atlas, _j in gotowe
             if not atlas and "material" in p and "baseColorTexture" in g["materials"][p["material"]].get("pbrMetallicRoughness", {})}
    for nazwa, p, sm, z_atlasem, jasne in gotowe:
        uv = None
        if z_atlasem:
            L = _jasnosc(sm.V, sm.N, sm.F, sm.V[:, 1])
            L[np.isin(sm.ton, [sm.kolory.index(c) for c in jasne if c in sm.kolory])] = 1.0
            atlas = _atlas(sm.kolory)
            uv = np.stack([(np.round(L * 31) + 0.5) / 32, (sm.ton + 0.5) / len(sm.kolory)], 1)
            ob = zrodlo_obrazu(p)
            buf = io.BytesIO()
            atlas.save(buf, "PNG")
            nazwa_obrazu = g["images"][ob].get("name", id_ + "_kolor")
            if ob in cudze:                                             # paleta wspólna z częścią świecącą: nowa tekstura
                g["images"].append(dict(g["images"][ob], name=nazwa_obrazu + "_v3"))
                tx = g["materials"][p["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
                g["textures"].append(dict(g["textures"][tx], source=len(g["images"]) - 1))
                m = json.loads(json.dumps(g["materials"][p["material"]]))
                m["pbrMetallicRoughness"]["baseColorTexture"]["index"] = len(g["textures"]) - 1
                g["materials"].append(m)
                p["material"], ob = len(g["materials"]) - 1, len(g["images"]) - 1
            g["images"][ob]["bufferView"] = widok(buf.getvalue())
            kat = os.path.join(wyj, id_ + "_tekstury")
            os.makedirs(kat, exist_ok=True)
            atlas.save(os.path.join(kat, nazwa_obrazu + ".png"))
        geometria(p, sm, uv)
        liczba += len(sm.F)
    for sm_ in g.get("samplers", []):
        sm_["magFilter"], sm_["minFilter"] = 9729, 9729
        sm_["wrapS"], sm_["wrapT"] = 33071, 33071
    os.makedirs(wyj, exist_ok=True)
    zapisz_glb(os.path.join(wyj, id_ + ".glb"), g, dane)
    _cieciwa(id_, ks, k, s, wyj, zrodlo)
    if ef:
        _efekty(id_, ef, ks, obrot, orbity, wyj)
    return liczba


def _efekty(id_, ef, ks, obrot, orbity, wyj):
    """Zaczepy efektów, punkty cięciwy i promienie orbit przeliczone do nowego kształtu (te same nazwy)."""
    pkt = lambda q: [round(float(v), 4) for v in (ks(np.array([q], float)) @ obrot.T)[0]]                # noqa: E731
    stara_os = ef.get("zaczepy", {}).get("Efekt_Orbita", {}).get("pos", [0, 0, 0])
    for n, z in ef.get("zaczepy", {}).items():
        if n == "Efekt_Smuga1" and ef.get("klasa") == "zwiadowca":       # smuga strzału: stały kierunek przed łukiem
            continue
        if n != "Efekt_Smuga0" or ef.get("klasa") != "zwiadowca":
            z["pos"] = pkt(z["pos"])
    for n, cz in ef.get("czesci", {}).items():
        if n in orbity and "promien" in cz:
            stary, nowy = orbity[n]
            os_n = ef["zaczepy"]["Efekt_Orbita"]["pos"]
            r0 = np.hypot(stary[0] - stara_os[0], stary[2] - stara_os[2])
            r1 = np.hypot(nowy[0] - os_n[0], nowy[2] - os_n[2])
            cz["promien"] = round(float(cz["promien"] * r1 / max(r0, 1e-6)), 4)
    c = ef.get("cieciwa")
    if c:
        for n in list(c.get("punkty", {})):
            c["punkty"][n] = ef["zaczepy"][n]["pos"] if n in ef.get("zaczepy", {}) else pkt(c["punkty"][n])
    with open(os.path.join(wyj, id_ + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(ef, f, ensure_ascii=False, indent=1)


def _cieciwa(id_, ks, k, s, wyj, zrodlo):
    p = os.path.join(zrodlo, id_ + "_cieciwa.json")
    if not os.path.isfile(p):
        return
    with open(p, encoding="utf-8") as f:
        c = json.load(f)
    pkt = lambda q: [round(float(v), 4) for v in ks(np.array([q], float))[0]]                          # noqa: E731
    gora, dol, srodek = pkt(c["gora"]), pkt(c["dol"]), pkt(c["srodek"])
    if c.get("rodzaj") != "proca":                                   # napięta cięciwa zostaje prosta
        u = gora[1] / (gora[1] - dol[1])
        srodek = [round(gora[i] + (dol[i] - gora[i]) * u, 4) for i in range(3)]
    c.update(gora=gora, dol=dol, srodek=srodek, promien=round(c["promien"] * (1 + (s - 1) * 1.2), 4))
    if c.get("kieszonka"):
        c["kieszonka"]["rozmiar"] = [round(v * 1.25, 3) for v in c["kieszonka"]["rozmiar"]]
        c["kamyk"]["rozmiar"] = round(c["kamyk"]["rozmiar"] * 1.35, 3)
    c["zrodlo"] = "swiat/postacie/bronie_v3.py z " + os.path.basename(p)
    with open(os.path.join(wyj, id_ + "_cieciwa.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


def main(argv):
    opcja = lambda n, d: argv.pop(argv.index(n) + 1) if n in argv else d                               # noqa: E731
    s, wyj = float(opcja("--s", S)), opcja("--wyj", WYNIK)
    ids = [a for a in argv if not a.startswith("--") and a != "buduj"] or GRUPY_ID
    tr = {i: przerob(i, s, wyj) for i in ids}
    with open(os.path.join(wyj, "trojkaty.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(tr, f, indent=1)
    print("zapisane:", len(tr), "do", wyj, "| trójkąty:", tr)


if __name__ == "__main__":
    main(sys.argv[1:])
