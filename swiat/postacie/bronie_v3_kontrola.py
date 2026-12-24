# -*- coding: utf-8 -*-
"""Kontrola broni v3 w klipach walki klasy: stara i nowa siatka, nowy kot rasy i jeden gruby zestaw zbroi (bez Blendera).
Głębokość wejścia (stud, 0 = nie wchodzi) w głowę, tułów, resztę ciała i zbroję; najniższy punkt nad ziemią;
luz i odkryty uchwyt w łapie (przymiarka_v3._luz).

    python -B swiat/postacie/bronie_v3_kontrola.py [--zbroja las_legenda_straznik] [rasa …]
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402

GRUPY_CIALA = {"glowa": ("Head", "LeftEar", "RightEar"), "tulow": ("UpperTorso", "LowerTorso")}


def _punkty(glb, ile):
    """Punkty CAŁEJ powierzchni, równomiernie. (Wcześniejsze „[:3500]” brało tylko początek siatki: gęstsze bronie były
    mierzone częściowo.)"""
    from swiat.postacie import bronie_gladkie_tarcze as TT
    P = TT.powierzchnia_glb(glb, maks=10 ** 7)
    return P[np.linspace(0, len(P) - 1, min(ile, len(P))).astype(int)]


def _ciezkie(arg):
    rasa, wpis, glb, zbroja = arg
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, przymiarka_v3 as P
    from swiat.postacie import bron_w_zbroi as BZ, bronie_gladkie as BG, bronie_gladkie_tarcze as TT, zbroje_gladkie as Z
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    R.zaladuj(rasa)
    P.gra()
    S, p, _bryly, W0 = B.stary(rasa)
    kot = B._chwyt(wpis)
    kl = wpis["klasa"] if wpis["klasa"] in ("mag", "zwiadowca") else "wojownik"
    rodz = wpis.get("rodzaj") or {"wojownik": "miecz", "zwiadowca": "luk", "mag": "kostur"}[kl]
    nazwy = BZ.klipy_walki(kl, rodz)
    aktor = BG.aktor("kot_" + kl)
    kosc, Rk, t = p._ramka_zaczepu(kot["zaczep"])
    Q = _punkty(glb, 7000) @ np.array(macierz_obrotu(*kot["rot"]), float).T + np.array(kot["pos"], float)
    Q = Q @ np.array(Rk, float).T + np.array(t, float)
    strona = "Left" if kosc.startswith("Left") else "Right"
    trzyma = (strona + "Hand", strona + "LowerArm", kosc)
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}
    cialo = [(s["kosc"], Z.Powloka("x", s["kosc"], s["V"] - sr.get(s["kosc"], sr["Head"]), s["F"]), s["V"].min(0) - 0.02, s["V"].max(0) + 0.02, s["nazwa"])
             for s in B.siatki(rasa).values() if s["kosc"] not in trzyma and s["nazwa"].startswith(("Glowa", "Ucho L", "Ucho P", "Kok", "Grzywka", "Pasmo", "Kucyk"))]   # włosy elfa też
    # tułów: zamknięte bryły dzisiejszego ciała (koszulka i spodenki nowego kota to otwarte łupiny, z nich głębokość kłamie)
    tulow = [b for b in _bryly if b["kosc"] in GRUPY_CIALA["tulow"]]
    reszta = [b for b in _bryly if b["kosc"] not in trzyma + GRUPY_CIALA["tulow"] + GRUPY_CIALA["glowa"] + (strona + "UpperArm",)]
    pancerz = []
    if zbroja:
        for q in Z.opis_zestawu(zbroja)["przedmioty"]:
            if q["rzecz"] != "rekawice":
                pancerz += [O for O in Z.powloki(Z._uzupelnij(q)) if O.kosc not in trzyma]
        for O in pancerz:
            O.lo, O.hi = np.min([b[3] for b in O.bryly], axis=0), np.max([b[4] for b in O.bryly], axis=0)
    gdzie, wyn = {}, {"glowa": 0.0, "tulow": 0.0, "reszta": 0.0, "zbroja": 0.0, "ziemia": 9.0}
    for k in aktor.klipy:
        if k.nazwa not in nazwy:
            continue
        for f in range(0, k.dlugosc + 1, 3):
            W = S.KM._fk(p, S.KM._poza_klatki(p, k, f))
            R0, t0, R1, t1 = (np.array(x, float) for x in (W0[kosc][0], W0[kosc][1], W[kosc][0], W[kosc][1]))
            X = (Q - t0) @ R0 @ R1.T + t1
            wyn["ziemia"] = min(wyn["ziemia"], float(X[:, 1].min()))
            for gr, lista in (("tulow", tulow), ("reszta", reszta)):
                for b in lista:
                    Rb0, tb0, Rb1, tb1 = (np.array(x, float) for x in (W0[b["kosc"]][0], W0[b["kosc"]][1], W[b["kosc"]][0], W[b["kosc"]][1]))
                    Y = (X - tb1) @ Rb1 @ Rb0.T + tb0
                    wyn[gr] = max(wyn[gr], float(S._glebokosc(b, S._lokalnie(W0, b["kosc"], Y)).max()))
            for b, O, lo, hi, nazwa in cialo:
                Rb0, tb0, Rb1, tb1 = (np.array(x, float) for x in (W0[b][0], W0[b][1], W[b][0], W[b][1]))
                Y = (X - tb1) @ Rb1 @ Rb0.T + tb0
                m = np.all((Y >= lo) & (Y <= hi), axis=1)
                if not m.any():
                    continue
                g = float(O.glebokosc(Y[m] - sr.get(b, sr["Head"])).max())
                if g > wyn["glowa"]:
                    wyn["glowa"] = g
                    gdzie["glowa"] = (nazwa, "%s:%d" % (k.nazwa, f))
            for O in pancerz:
                Rb1, tb1 = (np.array(x, float) for x in (W[O.kosc][0], W[O.kosc][1]))
                Y = (X - tb1) @ Rb1 - (sr[O.kosc] - np.asarray(W0[O.kosc][1], float))
                m = np.nonzero(np.all((Y >= O.lo) & (Y <= O.hi), axis=1))[0]
                if len(m):
                    wyn["zbroja"] = max(wyn["zbroja"], float(O.glebokosc(Y[m], potwierdz=True).max()))
    return dict({k: round(v, 3) for k, v in wyn.items()}, gdzie=gdzie)


RASY = ("czlowiek", "ork", "mroczny_elf")                 # elf: długie włosy (grzywka, pasma, kucyk liczone jak głowa)
ZBROJA = "las_legenda_straznik"
POLA = ("glowa", "tulow", "zbroja", "ziemia", "luz")
LUZ_ZERO = 0.005      # próbki łapy co 0,03 studa: odległość poniżej 0,005 to dotyk (luz 0,00)


def bronie_lasu():
    """{id: (wpis, nazwa pliku GLB bez rozszerzenia)} — bronie Lasu i startowe z gry, bez kołczanów i tarcz."""
    from swiat.postacie import przymiarka_v3 as P
    wyn = {}
    for i, w in P.katalog().items():
        if w["slot"] != "Weapon" or "kolczan" in i or not P.glb_broni(w):
            continue
        if w.get("kraina") == "las" or w.get("stopien") == "las" or i.startswith(("mag_", "zwiad_", "las_", "kot_rycerz")):
            wyn[i] = (w, os.path.splitext(os.path.basename(P.glb_broni(w)))[0])
    return wyn


def _luz(arg):
    """Jak przymiarka_v3._luz (odstęp broni od trzymającej łapy, część uchwytu odkryta), ale z całej powierzchni broni."""
    from swiat.postacie import przymiarka_v3 as P, bronie_gladkie_tarcze as TT
    pelna = TT.powierzchnia_glb

    class Cala(np.ndarray):
        def __getitem__(self, k):
            if isinstance(k, slice) and k.start is None and k.step is None:
                k = np.linspace(0, len(self) - 1, min(len(self), 3 * k.stop)).astype(int)
            return super().__getitem__(k)
    TT.powierzchnia_glb = lambda g: pelna(g, maks=10 ** 7).view(Cala)
    try:
        return P._luz(arg)
    finally:
        TT.powierzchnia_glb = pelna


def otwarte(glb):
    from swiat.postacie import bronie_gladkie_tarcze as TT
    V, F = TT.trojkaty_glb(glb)
    inv = np.unique(np.round(V, 4), axis=0, return_inverse=True)[1].ravel()
    G = inv[F]
    G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
    E = np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1)
    _, c = np.unique(E, axis=0, return_counts=True)
    return int((c == 1).sum()), len(F)


def mierz(pary, ex):
    """[(wpis, glb)] → [{pole: najgorsza wartość z ras, trojkaty, otwarte, rasy: {rasa: {...}}}]."""
    from swiat.postacie import bronie_v3_kontrola as Ja
    zad = [(r, w, g) for w, g in pary for r in RASY]
    a = ex.map(Ja._ciezkie, [z + (ZBROJA,) for z in zad])
    b = ex.map(Ja._luz, zad)
    it = iter([dict({k: v for k, v in x.items() if k != "gdzie"}, luz=y[1], odkryte=y[4]) for x, y in zip(a, b)])
    wyn = []
    for w, g in pary:
        rasy = {r: next(it) for r in RASY}
        o, t = otwarte(g)
        wyn.append(dict({p: (min if p == "ziemia" else max)(rasy[r][p] for r in RASY) for p in POLA}, trojkaty=t, otwarte=o, rasy=rasy))
    return wyn


def bramki(d, n):
    """Lista niezdanych bramek (dziś d, nowa n) — każda rasa osobno."""
    zle = []
    for r in RASY:
        a, b = d["rasy"][r], n["rasy"][r]
        if b["glowa"] > max(0.02, a["glowa"]) + 1e-9:
            zle.append("glowa/%s %.3f>%.3f" % (r, b["glowa"], max(0.02, a["glowa"])))
        if b["tulow"] > max(0.05, a["tulow"] + 0.03) + 1e-9:
            zle.append("tulow/%s %.3f>%.3f" % (r, b["tulow"], max(0.05, a["tulow"] + 0.03)))
        if b["zbroja"] > a["zbroja"] + 0.05 + 1e-9:
            zle.append("zbroja/%s %.3f>%.3f" % (r, b["zbroja"], a["zbroja"] + 0.05))
        if b["ziemia"] < min(0.0, a["ziemia"]) - 1e-9 or (a["ziemia"] >= 0 and b["ziemia"] < 0):
            zle.append("ziemia/%s %.3f" % (r, b["ziemia"]))
        if b["luz"] > max(LUZ_ZERO, a["luz"]) + 1e-9:
            zle.append("luz/%s %.3f" % (r, b["luz"]))
    if n["trojkaty"] > min(5000, d["trojkaty"] * 1.15) and n["trojkaty"] > d["trojkaty"]:
        zle.append("trojkaty %d>%d" % (n["trojkaty"], min(5000, d["trojkaty"] * 1.15)))
    if n["otwarte"] > d["otwarte"]:
        zle.append("otwarte %d>%d" % (n["otwarte"], d["otwarte"]))
    return zle


def dzis(ids, ex):
    """Pomiar dzisiejszych modeli z pamięcią w wynik/bronie_v3/dzis.json."""
    from swiat.postacie import bronie_v3 as V3
    p = os.path.join(V3.WYNIK, "dzis.json")
    c = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
    las = bronie_lasu()
    brak = [i for i in ids if i not in c]
    if brak:
        for i, w in zip(brak, mierz([(las[i][0], os.path.join(V3.ZRODLO, las[i][1] + ".glb")) for i in brak], ex)):
            c[i] = w
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(c, f, ensure_ascii=False, indent=1)
    return c


def main(argv):
    """[nr/ile] albo id…: mierzy dzisiejsze i nowe, wypisuje bramki, dopisuje do wynik/bronie_v3/kontrola.json."""
    from swiat.postacie import bronie_v3 as V3, koty_ras_v3_rasy as R
    las = bronie_lasu()
    if argv and "/" in argv[0]:
        nr, ile = (int(x) for x in argv[0].split("/"))
        ids = list(las)[nr - 1::ile]
    else:
        ids = argv or list(las)
    with R.Kolejka(), R._Pula() as ex:
        d = dzis(ids, ex)
        nowy = lambda i: os.path.join(V3.WYNIK, las[i][1] + ".glb")                # noqa: E731
        n = mierz([(las[i][0], nowy(i) if os.path.isfile(nowy(i)) else os.path.join(V3.ZRODLO, las[i][1] + ".glb")) for i in ids], ex)
    p = os.path.join(V3.WYNIK, "kontrola.json")
    c = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
    if "wyniki" in c:
        c = {}
    for i, x in zip(ids, n):
        zle = bramki(d[i], x)
        c[i] = {"dzis": {k: d[i][k] for k in POLA + ("trojkaty",)}, "nowa": {k: x[k] for k in POLA + ("trojkaty",)}, "niezdane": zle}
        print("%-28s %s%s" % (i, "  ".join("%s %.2f→%.2f" % (k, d[i][k], x[k]) for k in POLA), "   NIE: " + "; ".join(zle[:4]) if zle else ""))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
