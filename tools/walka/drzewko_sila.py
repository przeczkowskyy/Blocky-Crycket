# -*- coding: utf-8 -*-
"""Drzewko w walce (D-320): kontrola danych src/shared/SkillTreeData.luau i sila drzewka w symulatorze walki.

    python -B tools/walka/drzewko_sila.py --sprawdz        # szybkie: opisy, liczby i granice silnika (bez symulacji)
    python -B tools/walka/drzewko_sila.py [ziaren]         # ile punktow procentowych wygranych daje cale drzewko i kazdy
                                                           # heks 5/5, klasa x kraina (domyslnie 120 ziaren, ok. 2-4 min)

Dane czyta PRAWDZIWY modul Luau (interpreter luau_mini), wiec liczby w tabeli sa zawsze te same co w grze: te same
funkcje sums() i fightMods() liczy serwer drzewka (src/server/SkillTree.server.luau). Bohater = postac wzorcowa klasy
(wzorcowe.postac) na poziomie z tabeli krainy; sloty jak w grze: 1 w Lesie i Bagnie, 2 od Dzungli (SKILL SLOT II po
Strazniku Bagna), 3 od poziomu 60. Tylko galaz walki (Stats) z warunkami poziomu; umiejetnosci licza sie osobno.
"""
import importlib.util
import os
import re
import sys
from multiprocessing import Pool

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
STAN = os.path.join(REPO, "swiat", "stan_gracza")
for s in (STAN, TU):
    if s not in sys.path:
        sys.path.insert(0, s)
import luau_mini as LM  # noqa: E402
import silnik  # noqa: E402
import wzorcowe  # noqa: E402

KLASY = {"wojownik": "Warrior", "zwiadowca": "Scout", "mag": "Mage"}
ATR = {"Strength": "sila", "Constitution": "kondycja", "Intelligence": "inteligencja", "Dexterity": "zrecznosc",
       "Luck": "szczescie", "Armor": "pancerz"}


def modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


class Drzewko:
    """SkillTreeData.luau uruchomiony w luau_mini."""

    def __init__(self):
        self.it = LM.Interpreter()
        with open(os.path.join(REPO, "src", "shared", "SkillTreeData.luau"), encoding="utf-8-sig") as f:
            tekst = f.read().replace("\r\n", "\n")
        # luau_mini nie zna deklaracji typow — wycinamy je (jedno- i wielowierszowe)
        tekst = re.sub(r"(?m)^(?:export )?type \w+ = \{(?:[^{}]|\{[^{}]*\})*\}", "", tekst)
        tekst = re.sub(r"(?m) :: \{[^\n]*?\}(?=$| --)| :: \w+\b", "", tekst)  # rzutowania typow
        g = self.it.globalne.z
        for nazwa, f in (("ipairs", lambda t: t), ("pairs", lambda t: t), ("assert", self._assert)):
            g.setdefault(nazwa, f)
        klon = g["table"].get("clone")
        if klon is None:
            g["table"].set("clone", self._klon)
        g["string"].get("upper") or g["string"].set("upper", lambda t: t.upper())
        self.D = self.it.wykonaj(tekst, "SkillTreeData.luau")[0]

    @staticmethod
    def _assert(w, tekst="assertion failed!"):
        if w is None or w is False:
            raise LM.BladLuau(tekst)
        return w

    @staticmethod
    def _klon(t):
        n = LM.Tabela()
        n.d = dict(t.d)
        return n

    def wolaj(self, nazwa, *argi):
        w = self.it.wywolaj(self.D.get(nazwa), [LM.do_luau(a) if not isinstance(a, LM.Tabela) else a for a in argi])
        return [LM.z_luau(x) if not isinstance(x, LM.Tabela) or nazwa != "forPlayer" else x for x in w]

    def wezly(self):
        return self.D.get("Nodes")

    def widok(self, wid, klasa):
        return self.it.wywolaj(self.D.get("forPlayer"), [self.wezly().get(wid), klasa])[0]

    def walka(self):
        """id wezlow galezi Stats zakladki Player (bez ukrytych)."""
        n = LM.z_luau(self.wezly())
        return [k for k, v in n.items() if v.get("tab") == "Player" and v.get("branch") == "Stats"]

    def poziom_od(self, wid):
        r = self.wolaj("requirement", self.wezly().get(wid))
        r = r[0] if r else None
        return int(r["min"]) if r and r.get("min") else 0


def sprawdz():
    """Zwraca liste bledow; drukuje karte kazdego heksa walki dla kazdej klasy."""
    T, bledy = Drzewko(), []
    gran = {m["id"]: (m["min"], m["max"]) for m in silnik.MODYFIKATORY}
    for kl in KLASY.values():
        print("== %s" % kl)
        staty = []
        for wid in T.walka():
            w = T.widok(wid, kl)
            mx = int(w.get("max"))
            staty.append(w.get("stat"))
            opis = [T.wolaj("describe", w, l)[0] for l in (0, 1, mx)]
            nn = [T.wolaj("nowNext", w, l) for l in (0, 1, mx)]
            print("  %-13s %-13s %s | 1: %s | %d: %s" % (wid, w.get("name"), opis[0], nn[1], mx, nn[2]))
            if nn[0][0] is not None or nn[0][1] is None or None in nn[1] or nn[2][0] is None or (
                    len(nn[2]) > 1 and nn[2][1] is not None):
                bledy.append("%s %s: zle NOW/NEXT %s" % (kl, wid, nn))
        if len(set(staty)) != len(staty):
            bledy.append("%s: dwa heksy walki daja to samo: %s" % (kl, staty))
        pelne = {wid: int(T.widok(wid, kl).get("max")) for wid in T.walka()}
        mody = T.wolaj("fightMods", T.wolaj("sums", pelne, kl)[0])[0]
        for k, v in mody.items():
            if k not in gran or not gran[k][0] <= v <= gran[k][1]:
                bledy.append("%s: modyfikator %s = %s poza granicami silnika" % (kl, k, v))
        print("  cale drzewko -> silnik: %s" % {k: round(v, 3) for k, v in mody.items()})
    return bledy


# ------------------------------------------------------------------------------------------------ symulacja
T = LS = DS = None
PARY = {}


def start():
    global T, LS, DS
    if T is not None:
        return
    T = Drzewko()
    dane = modul("dane_stanu_sym", os.path.join(STAN, "dane.py"))
    LS = modul("logika_stanu_sym", os.path.join(STAN, "logika_stanu.py"))
    DS = dane.dane_z_przypadkami()[1]
    PARY["las"] = {"lesny_slime": [(1, 1), (3, 3)], "muchomornik": [(3, 3), (5, 5)], "cierniowy_wilk": [(6, 6), (8, 8)],
                   "lesny_troll": [(8, 8), (8, 9)], "straznik_lasu": [(10, 10), (10, 11)]}
    for kraina in ("bagno", "dzungla", "pustynia"):
        m = modul("przeciwnicy_" + kraina, os.path.join(REPO, "swiat", kraina + "_pas_gra", "przeciwnicy.py"))
        m.zaladuj_do_silnika(silnik)
        PARY[kraina] = {k: v for k, v in m.POZIOMY_TABELI.items() if k not in PARY["las"]}


def slotow(kraina, L):
    return 3 if L >= 60 else 2 if kraina in ("dzungla", "pustynia") else 1


def licz(zad):
    start()
    kl, kraina, gat, Lp, Lg, ktore, ziaren = zad
    poziomy = {}
    for wid in T.walka():
        if ktore in ("cale", wid) and Lg >= T.poziom_od(wid):
            poziomy[wid] = int(T.widok(wid, KLASY[kl]).get("max"))
    sumy = T.wolaj("sums", poziomy, KLASY[kl])[0] if poziomy else {}
    premie = (T.wolaj("fightMods", sumy)[0] if sumy else None) or None
    dod = {}
    p = (sumy or {}).get("AllStats", 0) / 100.0
    if p > 0:
        baza = LS.rozdziel(DS, DS["rozklady"][kl], LS.pula_sama(DS, Lg))
        rangi = sum(n for w, n in poziomy.items() if w.endswith("_All"))
        for s in ATR.values():
            dod[s] = max(rangi * silnik.SKALA, int(baza[s] * p + 0.5))
    g = wzorcowe.postac(kl, Lg, dodatkowe=dod, ile_slotow=slotow(kraina, Lg), premie=premie)
    wygrane = sum(silnik.symuluj(g, {"potwor": gat, "poziom": Lp}, z)["wynik"] == "wygrana"
                  for z in range(1, ziaren + 1))
    return zad, 100.0 * wygrane / ziaren


def tabela(ziaren):
    start()
    wezly = T.walka()
    zad = [(kl, kr, g, Lp, Lg, n, ziaren) for kr, p in PARY.items() for g, l in p.items() for Lp, Lg in l
           for kl in KLASY for n in ["-", "cale"] + wezly]
    with Pool(3) as p:
        wyn = p.map(licz, zad, chunksize=20)
    S = {}
    for (kl, kr, _g, _p, _l, n, _z), w in wyn:
        S.setdefault((kl, kr, n), []).append(w)
    S = {k: sum(v) / len(v) for k, v in S.items()}
    KR = list(PARY)
    for kl in KLASY:
        print("\n%-28s" % kl, *["%-9s" % k for k in KR], "srednio")
        for n in ["-", "cale"] + wezly:
            v = [S[(kl, k, n)] - (0 if n == "-" else S[(kl, k, "-")]) for k in KR]
            nazwa = {"-": "bez drzewka (% wygranych)", "cale": "CALE DRZEWKO (+pp)"}.get(n)
            print("%-28s" % (nazwa or T.widok(n, KLASY[kl]).get("name")), *["%-9.1f" % x for x in v],
                  "%.1f" % (sum(v) / len(v)))


if __name__ == "__main__":
    if "--sprawdz" in sys.argv:
        b = sprawdz()
        print("\n".join(["BLEDY:"] + b) if b else "OK")
        sys.exit(1 if b else 0)
    tabela(int(sys.argv[1]) if len(sys.argv) > 1 else 120)
