#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BROŃ I TARCZA WZGLĘDEM ZBROI SETU — jak głęboko broń (albo tarcza) wchodzi w zbroję kota w klipach walki.
Kontrole chwytu (bronie_gladkie_*.py, tarcze_chwyt.py) mierzą tylko odstęp od GOŁEGO ciała; to narzędzie dokłada zbroję.

    python -B swiat/postacie/bron_w_zbroi.py bron   <set> [--siatka "a,b;c,d;e,f;g,h"] [--klipy k1,k2] [--ile 12] [--cialo 0.05]
    python -B swiat/postacie/bron_w_zbroi.py tarcza <set> [--siatka "t…;psi…;y…;z…"]   [--klipy …]     [--ile 12]

Bez --siatka: pomiar obecnego chwytu, po jednym wierszu na część zbroi i klip (największa głębokość, klatka, punkt broni).
Z --siatka: przeszukanie — broń: cztery kąty pochylenia (L.POCHYLENIE); tarcza: t, psi (tarcze_gra.POCHYLENIE_W_LAPIE)
oraz y, z (PRZESUNIECIE). Najpierw zbroja (najmniejsza głębokość), warunek: ciało ≥ --cialo (0,05) i ziemia ≥ 0.
Łapa i przedramię, które trzymają przedmiot, nie liczą się do głębokości (tam przedmiot ma być), a ich ramię — do odstępu od ciała. Zbroja musi być zbudowana
(wynik/zbroje_gladkie/<set>_*.glb), a broń mieć GLB; nic nie zapisuje.
"""
import importlib
import itertools
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np                                                                                                          # noqa: E402

MODULY = ("bronie_gladkie_gory_wojownik", "bronie_gladkie_gory_luki", "bronie_gladkie_gory_kostury", "bronie_gladkie_unique_gory")
KLIPY_MAGA = ("idle", "chod", "atak", "czar", "kula_ognia", "lodowy_pocisk", "bariera", "unik", "trafienie", "wiwat")
MIEKKIE = ("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo")
RAMIE = {"Left": ("LeftLowerArm", "LeftHand"), "Right": ("RightLowerArm", "RightHand")}


def klipy_walki(klasa, rodzaj):
    """Klipy, które gra naprawdę puszcza kotu tej klasy z tym rodzajem broni (tabela aktorów walki, D-222) — bez upadku.
    Uwaga: spoczynek młota i topora to „idle”, a miecza „idle_miecz”."""
    if klasa == "mag":
        return KLIPY_MAGA
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2"))
    import aktorzy
    from swiat.postacie import kot_bronie as KB
    a = aktorzy.PO_DANYCH["kot_" + klasa]
    akcje = dict(a["klipy"], **a["umiejetnosci"])
    akcje.update({k: v for k, v in a["bronie"].get(KB.ruch(rodzaj), {}).items() if isinstance(v, str)})
    return tuple(dict.fromkeys(v for k, v in akcje.items() if v and k != "upadek"))


def _wczytaj():
    from swiat.postacie import bronie_gladkie as BG, bronie_gladkie_legendy as L
    for m in MODULY:
        importlib.import_module("swiat.postacie." + m).zarejestruj()
    L.zarejestruj()
    return BG, L


class Scena:
    """Kot klasy setu w klipach, bryły ciała i powłoki zbroi — wspólne dla broni i tarczy."""

    def __init__(self, id_, co, klipy=None, gestosc=1):
        from swiat.postacie import pula_wojownika as PW, zbroje_gladkie as ZG, bronie_gladkie_tarcze as TT, chwyty as CH
        self.PW, self.KM, self.TT, self.CH, self.co, self.id = PW, PW.KM, TT, CH, co, id_
        self.BG, self.L = BG, L = _wczytaj()
        self.klasa = L.KLASY[id_]
        kl = tuple(klipy or klipy_walki(self.klasa, L.RODZAJE_BRONI.get(id_) or {"wojownik": "miecz", "zwiadowca": "luk", "mag": "kostur"}[self.klasa]))
        if co == "tarcza":
            TT.zarejestruj()
            self.klucz = next(t for t, m in TT.MIECZE.items() if m == id_)
            self.p, self.kosc, _R, _t, (self.zaczep, self.pos, self.ob) = BG.kot_z_bronia(TT.idt("kolo_ratunkowe"), klipy=kl)
            P = TT.powierzchnia_glb(os.path.join(BG.WYNIK, "tarcza_%s.glb" % self.klucz) if os.path.isfile(
                os.path.join(BG.WYNIK, "tarcza_%s.glb" % self.klucz)) else os.path.join(BG.WYNIK, self.klucz + ".glb"))
            P = P[P[:, 2] >= TT.ZB - TT.Z_MOCOWANIA]
        else:
            self.p, self.kosc, _R, _t, (self.zaczep, self.pos, self.ob) = BG.kot_z_bronia(id_, klipy=kl)
            P = TT.powierzchnia_glb(os.path.join(BG.WYNIK, id_ + ".glb"))
            if (L.RODZAJE_BRONI.get(id_) or "") == "luk" or L.KLASY[id_] == "zwiadowca":
                P = P[~((np.abs(P[:, 0]) < 0.05) & (P[:, 2] < -0.2) & (np.abs(P[:, 1]) < 0.9 * np.abs(P[:, 1]).max()))]    # cięciwa: w grze idzie za łapą
        _k, nr = np.unique(np.round(P / 0.045).astype(int), axis=0, return_index=True)          # rzadziej, z zachowaniem skrajnych
        self.P = P[np.sort(nr)][::gestosc]
        strona = "Left" if "Left" in self.zaczep else "Right"
        swoje = RAMIE[strona]
        z = ZG.opis_zestawu(id_)
        self.pw = [O for r in z["przedmioty"] if r["rzecz"] != "rekawice" for O in ZG.powloki(ZG._uzupelnij(r)) if O.kosc not in swoje]
        for O in self.pw:
            O.lo, O.hi = np.min([b[3] for b in O.bryly], axis=0), np.max([b[4] for b in O.bryly], axis=0)
        self.br = [b for b in self.KM._bryly(self.p) if b["zrodlo"] == "cialo" and b["kosc"] not in swoje + (strona + "UpperArm",) and not b["n"].startswith(MIEKKIE)]
        sr, W0 = {k: np.array(v, float) for k, v in ZG.srodki().items()}, self.KM._fk(self.p, {})
        self.przes = {k: sr[k] - np.asarray(W0[k][1], float) for k in {O.kosc for O in self.pw}}
        self.klatki = [(k.nazwa, f, self.KM._fk(self.p, self.KM._poza_klatki(self.p, k, f)))
                       for k in self.p.klipy for f in range(0, k.dlugosc + 1, 2 if k.dlugosc > 24 else 1)]

    def punkty(self, u):
        """Punkty przedmiotu w układzie kości łapy dla ustawienia u (broń: pochylenie; tarcza: t, psi, y, z)."""
        if self.co == "tarcza":
            from swiat.postacie import tarcze_gra as G
            stare = G.POCHYLENIE_W_LAPIE.get(self.klucz), G.PRZESUNIECIE.get(self.klucz)
            G.POCHYLENIE_W_LAPIE[self.klucz], G.PRZESUNIECIE[self.klucz] = (u[0], u[1]), (0.0, u[2], u[3])
            Q = G.punkty_w_grze(self.P, self.klucz)
            for t, s in ((G.POCHYLENIE_W_LAPIE, stare[0]), (G.PRZESUNIECIE, stare[1])):
                t.pop(self.klucz)
                if s is not None:
                    t[self.klucz] = s
            ob = self.ob
        else:
            Q, ob = self.P, self.CH.obrot_korekty(*u, lapa="lewa" if "Left" in self.zaczep else "prawa")
        R, t = self.PW._rama_korekty(self.p, self.zaczep, self.pos, ob)
        return Q @ np.asarray(R).T + np.asarray(t)

    def obecne(self):
        if self.co == "tarcza":
            from swiat.postacie import tarcze_gra as G
            d = G.PRZESUNIECIE.get(self.klucz, G.PRZESUNIECIE_DOM)
            return tuple(G.POCHYLENIE_W_LAPIE.get(self.klucz, G.POCHYLENIE_W_LAPIE_DOM)) + (d[1], d[2])
        return tuple(self.L.POCHYLENIE.get(self.id, (0.0, 0.0, 0.0, 0.0)))

    def pomiar(self, u, krok=1, pp=1, prog=9.0, cialo=0.05):
        """({(część zbroi, klip): (głębokość, klatka, punkt)}, {klip: (odstęp od ciała, bryła, klatka)}, ziemia); przerywa
        po przekroczeniu `prog` głębokości albo gdy ciało < `cialo` (wtedy None)."""
        Q, zb, ci, zi = self.punkty(u)[::pp], {}, {}, 9.0
        for n, f, W in self.klatki[::krok]:
            Rk, tk = [np.asarray(v, float) for v in W[self.kosc]]
            S = Q @ Rk.T + tk
            zi = min(zi, float(S[:, 1].min()))
            for b in self.br:
                R, t = [np.asarray(v, float) for v in W[b["kosc"]]]
                o = float(self.PW._odleglosc(b, (S - t) @ R).min())
                if o < ci.get(n, (9.0,))[0]:
                    ci[n] = (o, b["n"], f)
            if prog < 9 and (zi < 0 or min(v[0] for v in ci.values()) < cialo):
                return None
            for O in self.pw:
                R, t = [np.asarray(v, float) for v in W[O.kosc]]
                X = (S - t) @ R - self.przes[O.kosc]
                m = np.nonzero(np.all((X >= O.lo) & (X <= O.hi), axis=1))[0]
                if not len(m):
                    continue
                g = O.glebokosc(X[m], potwierdz=True)
                i = int(g.argmax())
                k = (O.nazwa.replace(self.id + "_", ""), n)
                if g[i] > max(0.005, zb.get(k, (0.0,))[0]):
                    zb[k] = (float(g[i]), f, np.round(self.P[::pp][m[i]], 2).tolist())
                if g[i] > prog:
                    return None
        return zb, ci, zi


def wypisz(s, u, ile=14):
    zb, ci, zi = s.pomiar(u)
    print("== %s %s, ustawienie %s: zbroja najgłębiej %.3f, ciało najbliżej %.3f, ziemia %.3f" % (
        s.id, s.co, tuple(u), max([v[0] for v in zb.values()] or [0]), min(v[0] for v in ci.values()), zi))
    for k, v in sorted(zb.items(), key=lambda x: -x[1][0])[:ile]:
        print("   %-42s %.3f  kl. %d  punkt %s" % ("%s · %s" % k, v[0], v[1], v[2]))
    print("   ciało:", {k: (round(v[0], 3), v[1], v[2]) for k, v in ci.items()})
    return zb, ci, zi


def szukaj(s, siatka, ile=12, cialo=0.05, krok=3, pp=3):
    t0, w, n, prog = time.time(), [], 0, 0.30
    for u in itertools.product(*siatka):
        n += 1
        x = s.pomiar(u, krok=krok, pp=pp, prog=prog, cialo=cialo)
        if x:
            g = max([v[0] for v in x[0].values()] or [0.0])
            w.append((g, u, min(v[0] for v in x[1].values()), x[2]))
            w.sort(key=lambda a: a[0])
            if len(w) >= ile:                                          # dalej interesują tylko lepsze od dotychczasowej dwunastki
                prog = w[ile - 1][0] + 0.005
    print("%d ustawień, %.0f s" % (n, time.time() - t0))
    for g, u, c, zi in w[:ile]:
        print("   zbroja %.3f  %s  ciało %.3f  ziemia %.3f" % (g, u, c, zi))
    return w[:ile]


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2 or argv[0] not in ("bron", "tarcza"):
        print(__doc__)
        return 2
    opcja = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d                                                   # noqa: E731
    kl = opcja("--klipy")
    s = Scena(argv[1], argv[0], klipy=kl.split(",") if kl else None)
    print("punktów %d, powłok %d, klatek %d, klipy %s" % (len(s.P), len(s.pw), len(s.klatki), [k.nazwa for k in s.p.klipy]))
    ile, g = int(opcja("--ile", "12")), opcja("--siatka")
    if g:
        w = szukaj(s, [[float(v) for v in q.split(",")] for q in g.split(";")], ile, float(opcja("--cialo", "0.05")))
        for x in w[:3]:
            wypisz(s, x[1], 5)
    else:
        wypisz(s, s.obecne(), ile)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
