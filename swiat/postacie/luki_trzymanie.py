# -*- coding: utf-8 -*-
"""TRZYMANIE ŁUKÓW — jedna reguła chwytu i jedna poza spoczynku dla WSZYSTKICH łuków gry (D-345, Paweł 24.12.2026).
Mierzy (bez Blendera) każdy łuk katalogów bronie_*_sklep.json i łuk Kitsune w klipach walki Zwiadowcy z łukiem, trzy rasy,
goły kot i zbroja las_legenda_straznik. Metoda klatki (ugięcie, cięciwa, strzała): bronie_ikony_v4_luki_kostury.Kot.

    python -B swiat/postacie/luki_trzymanie.py lista                       # łuki i ich dzisiejszy chwyt
    python -B swiat/postacie/luki_trzymanie.py szybko                      # bramki z siatek głębokości (sekundy)
    python -B swiat/postacie/luki_trzymanie.py szukaj [ile]                # dostrojenie pozy spoczynku
    python -B swiat/postacie/luki_trzymanie.py dokladnie                   # bramki dokładną geometrią → luki_wszystkie.json
    python -B swiat/postacie/luki_trzymanie.py plansza                     # wynik/bronie_v4/luki_wszystkie.jpg (Blender)

    python -B swiat/postacie/luki_trzymanie.py gotowosc [id …]         # widoczność łuku z kamer walki i skoki łapy: dziś i po
    python -B swiat/postacie/luki_trzymanie.py plansza_gotowosc   # wynik/bronie_v4/luk_gotowosc.jpg (Blender)

    LUKI_V4=1 python -B swiat/postacie/luki_trzymanie.py szybko        # to samo dla nowych modeli z wynik/bronie_v4

„Dziś” = chwyty (wynik/bronie_v4/luki_chwyt_dzis.json), LUK_SPOCZYNEK (DZIS_SPOCZYNEK) i upadek z łukiem sprzed zmiany, żeby
porównanie zostało powtarzalne po wdrożeniu. „Nowe” = chwyty.LUK_W_LAPIE i pozy z kot_zwiadowca.py. Klip upadek_luk mierzy tylko
„szybko” (każda klatka); „dokladnie” mierzy pozostałe dziewięć klipów. Od 25.12.2026 spoczynek i chód to poza gotowości (łuk widać z kamery walki):
w „gotowosc” i „plansza_gotowosc” „dziś” = POPRZEDNI_SPOCZYNEK (łuk z boku ciała, commit 93958e70).
"""
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402
from swiat.postacie import bronie_ikony_v4 as J, bronie_ikony_v4_luki_kostury as LK  # noqa: E402

RASY = J.RASY
ZBROJA = "las_legenda_straznik"
GRUPY = ("glowa", "tulow", "zbroja", "nogi_ogon")
PROG = 0.03                                    # bramka: nie gorzej niż dziś o więcej niż tyle studa
KAT_SPOCZYNEK, KAT_STRZAL = 18.0, 12.0          # odchylenie łuku od pionu (stopnie)
KROK = 0.03                                    # siatka głębokości (studa)
# stan sprzed zmiany (24.12.2026)
DZIS_SPOCZYNEK = dict(chwyt=(1.2, 1.42, 0.47), os=(0.32, 1, 0.1), przod=(0.25, 0, -0.18), biegun=(1.35, -1, -1))
# stan z 25.12.2026 rano (D-345, łuk z boku ciała) — przed pozą gotowości; „dziś” na planszy luk_gotowosc.jpg
POPRZEDNI_SPOCZYNEK = dict(chwyt=(1.24, 1.53, 0.5), os=(0.48, 0.84, -0.26), przod=(0.8, -0.54, -0.28), biegun=(1.2, -0.8, -1.3))
Z_BOKU = dict(LUK_GOTOWOSC=dict(biodra=0.0, tulow=0.0, pochyl=3.0), KROK_LUKU=(0.08, 6.0), KROK_TULOW=(4.0, 5.0),       # reszta liczb klipów obu tych stanów
              UPADEK_LUK=(dict(chwyt=(1.266, 0.559, 0.455), os=(0.568, 0.758, -0.322), przod=(0.701, -0.65, -0.293), biegun=(1.2, -0.8, -1.3)),
                          dict(chwyt=(0.968, 0.623, 0.618), os=(0.289, 0.802, -0.522), przod=(0.301, -0.594, -0.746), biegun=(0.0, -1.0, -0.5)),
                          dict(chwyt=(0.64, 0.69, 0.77), os=(0.14, 0.964, -0.219), przod=(0.965, -0.132, -0.226), biegun=(0.0, -1.0, -0.5))),
              LUK_V3_OBROT=dict(th=-50.0, ut=(0.0, 0.0, 0.0), glowa=(-6.0, 50.0, -8.0), prawa=(-0.5, -0.4, 0.1), mieszaj=0.0, luk_przes=(0.0, 0.0, 0.0)))
DZIS_PLIK = os.path.join(TU, "wynik", "bronie_v4", "luki_chwyt_dzis.json")
WYNIK = os.path.join(TU, "wynik", "bronie_v4", "luki_wszystkie.json")
KITSUNE = os.path.join(TU, "wynik", "set_kitsune", "modele", "kitsune_bron")


# =========================================================================== łuki, chwyty, klipy
def luki():
    """{id: {nazwa, glb, cc (cięciwa), dzis (chwyt sprzed zmiany)}} — każdy łuk gry i łuk Kitsune."""
    from swiat.postacie import przymiarka_v3 as P, chwyty as CH
    with open(DZIS_PLIK, encoding="utf-8") as f:
        dzis = json.load(f)
    zaczep, pos, rot = CH.KOREKTY_KOTA["luk"]
    rodzaj = {"zaczep": zaczep, "pos": list(pos), "rot": list(rot)}
    wyn = {}
    for i, w in P.katalog().items():
        if (w.get("rodzaj") or w.get("chwyt")) != "luk" or w.get("slot") != "Weapon" or "kolczan" in i:
            continue
        g = P.glb_broni(w)
        v4 = os.path.join(TU, "wynik", "bronie_v4", i + ".glb")
        if os.environ.get("LUKI_V4"):                         # tylko łuki od nowa według ikon (D-342), nowe modele z plików
            if not os.path.isfile(v4):
                continue
            g = v4
        wyn[i] = {"nazwa": w["nazwa"], "glb": g, "cc": _cieciwa(os.path.splitext(g)[0]), "dzis": dzis.get(i) or rodzaj}
    if os.path.isfile(KITSUNE + ".glb") and not os.environ.get("LUKI_V4"):
        wyn["kitsune_bron"] = {"nazwa": "Łuk Lisiego Ognia", "glb": KITSUNE + ".glb", "cc": _cieciwa(KITSUNE), "dzis": rodzaj}
    return wyn


def _cieciwa(rdzen):
    for p in (rdzen + "_efekty.json", rdzen + "_cieciwa.json"):
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                c = json.load(f)
            c = c.get("cieciwa", c)
            q = c.get("punkty") or {"Cieciwa_Gora": c["gora"], "Cieciwa_Dol": c["dol"], "Cieciwa_Srodek": c["srodek"]}
            return {"gora": q["Cieciwa_Gora"], "dol": q["Cieciwa_Dol"], "srodek": q["Cieciwa_Srodek"], "promien": c["promien"],
                    "kolor": c.get("kolor", "E8E0CC"), "swieci": bool(c.get("swieci"))}
    raise FileNotFoundError(rdzen)


def klipy(spoczynek=None, obrot=None):
    """Klipy Zwiadowcy policzone w pamięci dla pozy LUK_SPOCZYNEK (i ewentualnie LUK_V3_OBROT); None = jak w pliku."""
    from swiat.postacie import kot_zwiadowca as KZ
    st, so, odn, up, pi = KZ.LUK_SPOCZYNEK, KZ.LUK_V3_OBROT, list(KZ._ODN), KZ._luk_w_upadku, KZ._luk_nad_ziemia
    stale = {k: getattr(KZ, k) for k in Z_BOKU}
    try:
        if spoczynek and dict(spoczynek) == DZIS_SPOCZYNEK:
            KZ._luk_w_upadku = lambda *_a: None                  # „dziś”: upadek z łukiem sprzed 25.12.2026
        if spoczynek and dict(spoczynek) in (DZIS_SPOCZYNEK, POPRZEDNI_SPOCZYNEK):
            KZ._luk_nad_ziemia = lambda *_a: None
            for k, v in Z_BOKU.items():
                setattr(KZ, k, v)
        if spoczynek:
            KZ.LUK_SPOCZYNEK = dict(spoczynek)
        if obrot:
            KZ.LUK_V3_OBROT = dict(KZ.LUK_V3_OBROT, **obrot)
        KZ._ODN.clear()
        return list(KZ.odniesienie().klipy)
    finally:
        for k, v in stale.items():
            setattr(KZ, k, v)
        KZ.LUK_SPOCZYNEK, KZ.LUK_V3_OBROT, KZ._luk_w_upadku, KZ._luk_nad_ziemia = st, so, up, pi
        KZ._ODN[:] = odn


def kot(rasa, kl):
    return LK.Kot(rasa, kl)


# =========================================================================== siatki głębokości (układ kości)
def _siatka_pola(fn, lo, hi):
    lo, hi = np.floor(np.asarray(lo, float) / KROK - 1) * KROK, np.asarray(hi, float) + KROK
    n = np.maximum(2, np.ceil((hi - lo) / KROK).astype(int) + 1)
    os_ = [lo[k] + KROK * np.arange(n[k]) for k in range(3)]
    Q = np.stack(np.meshgrid(*os_, indexing="ij"), -1).reshape(-1, 3)
    return lo, n, np.maximum(-0.1, fn(Q)).reshape(n).astype("f4")


def _zlacz(lista):
    """Suma siatek tej samej grupy i kości (największa głębokość), wspólna siatka punktów."""
    wyn = {}
    for g, k, lo, A in lista:
        wyn.setdefault((g, k), []).append((np.round(np.asarray(lo) / KROK).astype(int), A))
    out = []
    for (g, k), el in wyn.items():
        a = np.min([q[0] for q in el], axis=0)
        b = np.max([q[0] + q[1].shape for q in el], axis=0)
        C = np.full(b - a, -0.1, "f4")
        for lo, A in el:
            s = tuple(slice(x - y, x - y + n) for x, y, n in zip(lo, a, A.shape))
            C[s] = np.maximum(C[s], A)
        out.append((g, k, a * KROK, C))
    return out


def _pola_rasy(rasa):
    """[(grupa, kość, lo, tablica)] — głębokość w głowie, tułowiu, nogach z ogonem i w zbroi, układ stawu kości."""
    import pickle
    p = os.path.join(J.TMP, "luki_pola_%s_%s.pkl" % (rasa, ZBROJA))
    if os.path.isfile(p):
        with open(p, "rb") as f:
            return pickle.load(f)
    from swiat.postacie import koty_ras_v3 as B, zbroje_gladkie as Z, bronie_v3_kontrola as KO
    K = kot(rasa, None)
    S, W0 = K.S, K.W0
    trzyma = ("LeftHand", "LeftLowerArm")
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}
    wyn = []
    for s in B.siatki(rasa).values():
        if not s["nazwa"].startswith(("Glowa", "Ucho L", "Ucho P", "Kok", "Grzywka", "Pasmo", "Kucyk")):
            continue
        k, c = s["kosc"], sr.get(s["kosc"], sr["Head"])
        O = Z.Powloka("x", k, s["V"] - c, s["F"])
        Ra, ta = W0[k]
        X = (np.asarray(s["V"], float) - ta) @ Ra
        lo, n, A = _siatka_pola(lambda Q, O=O, c=c, Ra=Ra, ta=ta: O.glebokosc(Q @ Ra.T + ta - c), X.min(0), X.max(0))
        wyn.append(("glowa", k, lo, A))
    for b in K.bryly:
        k = b["kosc"]
        g = "tulow" if k in KO.GRUPY_CIALA["tulow"] else None if k in trzyma + ("LeftUpperArm",) + KO.GRUPY_CIALA["glowa"] else "nogi_ogon"
        if g is None:
            continue
        r = np.abs(np.asarray(b["R"], float)) @ np.asarray(b["h"], float)
        lo, n, A = _siatka_pola(lambda Q, b=b: S._glebokosc(b, Q), np.asarray(b["c"]) - r, np.asarray(b["c"]) + r)
        wyn.append((g, k, lo, A))
    for q in Z.opis_zestawu(ZBROJA)["przedmioty"]:
        if q["rzecz"] == "rekawice":
            continue
        for O in Z.powloki(Z._uzupelnij(q)):
            if O.kosc in trzyma:
                continue
            c = sr[O.kosc] - W0[O.kosc][1]
            for drzewo, P, N, lo_, hi_, T in O.bryly:
                def fn(Q, drzewo=drzewo, P=P, N=N, T=T, c=c):
                    X = Q - c
                    d, i = drzewo.query(X)
                    g = -np.einsum("ij,ij->i", X - P[i], N[i])
                    x = np.where(g > 0, np.minimum(g, d), -d)
                    m = np.nonzero(x > 0.02)[0]
                    if len(m):
                        w = np.abs(Z._nawiniecia(X[m], T))
                        x[m[w < 0.5]] = -0.05
                    return x
                lo, n, A = _siatka_pola(fn, lo_ + c, hi_ + c)
                if A.max() > 0:
                    wyn.append(("zbroja", O.kosc, lo, A))
    wyn = _zlacz(wyn)
    os.makedirs(J.TMP, exist_ok=True)
    with open(p + ".tmp%d" % os.getpid(), "wb") as f:
        pickle.dump(wyn, f)
    os.replace(p + ".tmp%d" % os.getpid(), p)
    return wyn


_POLA = {}


def przygotuj(ex):
    """Siatki głębokości trzech ras, po jednym procesie na rasę (raz; potem z katalogu tymczasowego)."""
    from swiat.postacie import luki_trzymanie as Ja
    return [len(x) for x in ex.map(Ja._pola_rasy, RASY)]


def pola(rasa):
    if rasa not in _POLA:
        _POLA[rasa] = _pola_rasy(rasa)
    return _POLA[rasa]


def _z_pola(lo, A, X):
    """Głębokość punktów X (układ kości) interpolowana trójliniowo; poza siatką −0,1."""
    u = (X - lo) / KROK
    n = np.array(A.shape) - 1
    m = np.nonzero(np.all((u >= 0) & (u < n), axis=1))[0]
    if not len(m):
        return -0.1
    u = u[m]
    i = u.astype(int)
    f = u - i
    a, b, c = i.T
    x, y, z = f.T
    g = ((A[a, b, c] * (1 - x) + A[a + 1, b, c] * x) * (1 - y) + (A[a, b + 1, c] * (1 - x) + A[a + 1, b + 1, c] * x) * y) * (1 - z) \
        + ((A[a, b, c + 1] * (1 - x) + A[a + 1, b, c + 1] * x) * (1 - y) + (A[a, b + 1, c + 1] * (1 - x) + A[a + 1, b + 1, c + 1] * x) * y) * z
    return float(g.max())


# =========================================================================== szybki pomiar wszystkich łuków
_PKT = {}


def punkty(id_, dane, ile=1100):
    """(punkty siatki bez cięciwy z GLB, środek skrzynki) w układzie broni."""
    if (id_, ile) not in _PKT:
        from swiat.postacie import bronie_v3_kontrola as KO
        cc = dane["cc"]
        P = KO._punkty(dane["glb"], ile)
        P = P[~((np.abs(P[:, 0]) < 0.05) & (np.abs(P[:, 2] - cc["srodek"][2]) < 0.05) & (np.abs(P[:, 1]) < 0.93 * abs(cc["gora"][1])))]
        _PKT[id_, ile] = P, (P.min(0) + P.max(0)) / 2
    return _PKT[id_, ile]


KLIPY = ("idle_luk", "chod_luk", "atak_luk", "strzal_luk", "unik_luk", "trafienie_luk", "wiwat_luk", "uderzenie_z_gory_luk", "skupienie_luk",
         "upadek_luk")


def klatki(K, gesto=False):
    wyn = []
    for klip in KLIPY:
        n = K.kl[klip].dlugosc
        krok = 1 if gesto or klip == "upadek_luk" else 15 if klip == "idle_luk" else 2 if klip in ("atak_luk", "strzal_luk", "chod_luk") else 3
        wyn += [(klip, f) for f in range(0, n + 1, krok)]
    return wyn


def mierz_szybko(K, luk, chwyt_, rasy=RASY, kl=None, ile=1100, cieciwa=True):
    """({(rasa, co, grupa): (głębokość, „klip:klatka”)}, najniższy punkt poza upadkiem) dla jednego łuku; K = kot (szkielet i klipy wspólne dla ras)."""
    id_, dane = luk
    P, c = punkty(id_, dane, ile)
    cc = dane["cc"]
    wyn = {(r, co, g): (0.0, "") for r in rasy for co in ("luk", "cieciwa") for g in GRUPY}
    wyn["", "luk", "pod ziemią"] = (0.0, "")
    ziemia = (9.0, "")
    u = np.linspace(0, 1, 20)[:, None]
    for klip, f in kl or klatki(K):
        st = K.stan(chwyt_, cc, klip, f, c)
        W, gdzie = st["W"], "%s:%d" % (klip, f)
        X = {"luk": ((P - c) * st["skala"] + c) @ st["R"].T + st["t"]}
        dno = round(float(X["luk"][:, 1].min()), 3)
        if klip == "upadek_luk":                               # osobno: dawny upadek wbijał łuk w ziemię i zasłaniał resztę klipów
            if -dno > wyn["", "luk", "pod ziemią"][0]:
                wyn["", "luk", "pod ziemią"] = (-dno, gdzie)
        elif dno < ziemia[0]:
            ziemia = (dno, gdzie)
        if cieciwa:
            Q = np.concatenate([st["gora"] + (st["naciag"] - st["gora"]) * u, st["naciag"] + (st["dol"] - st["naciag"]) * u])
            if st["strzala"] is not None and st["waga"] >= 1:
                Q = np.concatenate([Q, st["strzala"][0] + st["strzala"][1] * np.linspace(0.05, 1.8, 16)[:, None]])
            if st["waga"] > 0:
                Q = Q[np.linalg.norm(Q - st["naciag"], axis=1) > 0.3]
            X["cieciwa"] = Q
        for co, Q in X.items():
            lok = {}
            for r in rasy:
                for g, k, lo, A in pola(r):
                    if k not in lok:
                        R, t = W[k]
                        lok[k] = (Q - t) @ R
                    d = _z_pola(lo, A, lok[k])
                    if d > wyn[r, co, g][0]:
                        wyn[r, co, g] = (round(d, 3), gdzie)
    return wyn, ziemia


def nadgarstek(K, klip="idle_luk", f=0):
    """Zgięcie nadgarstka lewej łapy (stopnie): kąt między osiami dłoni i przedramienia."""
    W = K.poza(klip, f)
    return LK._kat(W["LeftHand"][0][:, 1], W["LeftLowerArm"][0][:, 1])


def katy(K, chwyt_):
    """Największe odchylenie łuku od pionu w spoczynku, chodzie i strzale (sięga–puszczenie) oraz strona cięciwy: iloczyn
    kierunku cięciwy (−Z łuku) i kierunku od łuku do osi tułowia (w poziomie; > 0 = cięciwa od strony kota)."""
    wyn = {}
    for nz, klip, kl in (("spoczynek", "idle_luk", range(0, 61, 10)), ("chod", "chod_luk", range(0, 21)),
                         ("strzal", "atak_luk", range(8, 18)), ("strzal2", "strzal_luk", range(11, 27))):
        k, s, l, b, p = [], [], [], [], []
        for f in kl:
            W = K.poza(klip, f)
            R, t = K.rama(chwyt_, W)
            os_ = R[:, 1]
            k.append(LK._kat(os_, (0, 1.0, 0)))
            b.append(math.degrees(math.atan2(os_[0], os_[1])))
            p.append(math.degrees(math.atan2(os_[2], os_[1])))
            l.append(LK._kat(R[:, 2], (0, 0, 1.0)))
            d = W["UpperTorso"][1] - t
            s.append(float(-R[:, 2] @ LK._norm((d[0], 0, d[2]))))
        wyn[nz] = {"pion": round(max(k), 1), "pion_sr": round(float(np.mean(k)), 1), "na_bok": round(b[0], 1), "w_przod": round(p[0], 1),
                   "lico_od_celu": round(l[0], 1), "cieciwa_do_kota": round(min(s), 2)}
    return wyn


def gorsze(dz, no):
    """[(ile ponad bramkę, opis)] — grupy głowa, tułów, zbroja (łuk i cięciwa), każda rasa osobno."""
    wyn = []
    for k, (g, gdzie) in no[0].items():
        if g > dz[0][k][0] + PROG + 1e-9:
            wyn.append((round(g - dz[0][k][0] - PROG, 3), "%s/%s/%s %.3f→%.3f %s" % (k[1], k[2], k[0], dz[0][k][0], g, gdzie)))
    if no[1][0] < min(0.0, dz[1][0]):
        wyn.append((round(-no[1][0], 3), "ziemia %.3f→%.3f %s" % (dz[1][0], *no[1])))
    return sorted(wyn, reverse=True)


# ---- procesy robocze
_KOTY = {}


def _kot_dla(poza_, obrot=None):
    klucz = json.dumps([poza_, obrot], sort_keys=True)
    if klucz not in _KOTY:
        if len(_KOTY) > 3:
            _KOTY.pop(next(k for k in _KOTY if k != json.dumps([DZIS_SPOCZYNEK, None], sort_keys=True)))
        _KOTY[klucz] = kot("czlowiek", klipy(poza_, obrot))
    return _KOTY[klucz]


def _zad_szybko(arg):
    id_, chwyt_, poza_, obrot, ile, gesto = arg
    K = _kot_dla(poza_, obrot)
    return mierz_szybko(K, (id_, luki_pam()[id_]), chwyt_, ile=ile, kl=klatki(K, gesto))


_LUKI = {}


def luki_pam():
    if not _LUKI:
        _LUKI.update(luki())
    return _LUKI


def szybko(ex, warianty, ile=1100, gesto=False, wypisz=True):
    """warianty: {nazwa: (chwyt | None = dzisiejszy, poza, obrot)}; pierwszy to „dziś”. → {(id, nazwa): (wejścia, ziemia)}."""
    ids = list(luki_pam())
    zad = [(i, ch or luki_pam()[i]["dzis"], pz, ob, ile, gesto) for (ch, pz, ob) in warianty.values() for i in ids]
    from swiat.postacie import luki_trzymanie as Ja
    wyn = dict(zip([(i, n) for n in warianty for i in ids], ex.map(Ja._zad_szybko, zad, chunksize=4)))
    if wypisz:
        dz = next(iter(warianty))
        for n, (ch, pz, ob) in warianty.items():
            K = _kot_dla(pz, ob)
            print("==", n, "nadgarstek %.0f°" % nadgarstek(K), {k: v for k, v in katy(K, ch or luki_pam()["las_legenda_jelen"]["dzis"]).items()})
            if n == dz:
                continue
            for i in ids:
                z = gorsze(wyn[i, dz], wyn[i, n])
                print("  %-28s %s" % (i, "OK" if not z else " | ".join(q[1] for q in z[:5])), flush=True)
    return wyn


# =========================================================================== dostrojenie pozy spoczynku (wszystkie łuki naraz)
def poza_z_katow(chwyt_, bok, przod, lico, biegun=(1.35, -1, -1), regula=None):
    """LUK_SPOCZYNEK, przy którym łuk W CHWYCIE Z REGUŁY stoi odchylony górą o `bok` stopni na zewnątrz i `przod` do przodu,
    licem w azymucie `lico` (0 = do celu, 90 = na zewnątrz od kota). os i przod w pliku opisują łuk w chwycie RODZAJU."""
    from swiat.postacie import chwyty as CH
    from swiat.postacie.biblioteka.postac import macierz_obrotu as M
    o = LK._norm((math.tan(math.radians(bok)), 1.0, math.tan(math.radians(przod))))
    a = math.radians(lico)
    f = np.array([math.sin(a), 0.0, math.cos(a)])
    f = LK._norm(f - (f @ o) * o)
    T = np.stack([np.cross(o, f), o, f], axis=1)
    N = T @ (np.array(M(*CH.KOREKTY_KOTA["luk"][2]), float).T @ np.array(M(*(regula or LK.CHWYT_LUKU)["rot"]), float)).T
    r3 = lambda v: tuple(round(float(x), 3) for x in v)                                                              # noqa: E731
    return dict(chwyt=r3(chwyt_), os=r3(N[:, 1]), przod=r3(N[:, 2]), biegun=r3(biegun))


def _klipy_spoczynku(poza_, obrot=None):
    """Tylko klipy zależne od pozy spoczynku z łukiem."""
    return klipy(poza_, obrot)


def _chmura(ile=700):
    if "chmura" not in _PKT:
        ids = list(luki_pam())
        P, od = [], [0]
        for i in ids:
            Q = punkty(i, luki_pam()[i], ile)[0]
            cc = luki_pam()[i]["cc"]
            u = np.linspace(0, 1, 24)[:, None]
            g, d, s_ = (np.array(cc[k], float) for k in ("gora", "dol", "srodek"))
            P += [Q, g + (s_ - g) * u, s_ + (d - s_) * u]
            od += [od[-1] + len(Q), od[-1] + len(Q) + 48]
        _PKT["chmura"] = ids, np.concatenate(P), np.array(od[:-1])
    return _PKT["chmura"]


def _z_pola_pkt(lo, A, X, wyn):
    """Jak _z_pola, ale głębokość każdego punktu (najbliższy węzeł: z tablicy powiększonej o nic) → maksimum do wyn."""
    u = (X - lo) / KROK
    n = np.array(A.shape) - 1
    m = np.nonzero((u[:, 0] >= 0) & (u[:, 0] < n[0]) & (u[:, 1] >= 0) & (u[:, 1] < n[1]) & (u[:, 2] >= 0) & (u[:, 2] < n[2]))[0]
    if not len(m):
        return
    u = u[m]
    i = u.astype(int)
    x, y, z = (u - i).T
    a, b, c = i.T
    g = ((A[a, b, c] * (1 - x) + A[a + 1, b, c] * x) * (1 - y) + (A[a, b + 1, c] * (1 - x) + A[a + 1, b + 1, c] * x) * y) * (1 - z) \
        + ((A[a, b, c + 1] * (1 - x) + A[a + 1, b, c + 1] * x) * (1 - y) + (A[a, b + 1, c + 1] * (1 - x) + A[a + 1, b + 1, c + 1] * x) * y) * z
    wyn[m] = np.maximum(wyn[m], g)


def _pola_wspolne():
    """[(rasa | "", grupa, kość, lo, A)]: zbroja, tułów i nogi raz (te same u wszystkich ras), głowa na rasę."""
    wyn = [("", g, k, lo, A) for g, k, lo, A in pola(RASY[0]) if g != "glowa"]
    return wyn + [(r, g, k, lo, A) for r in RASY for g, k, lo, A in pola(r) if g == "glowa"]


def ocena_pozy(K, chwyt_, co_ile=1):
    """{(grupa, rasa): [głębokość na łuk], …} dla łuku i cięciwy we wszystkich klatkach bez naciągu; ziemia na łuk."""
    ids, P, od = _chmura()
    kl = [(k, f) for k, f in klatki(K) if not (k in ("atak_luk", "strzal_luk") and K_naciag(k, f))]
    pol = _pola_wspolne()
    klucze = sorted({(g, r) for r, g, *_ in pol})
    wyn = {q: np.full(len(P), -0.1) for q in klucze}
    ziemia = np.full(len(P), 9.0)
    for klip, f in kl[::co_ile]:
        W = K.poza(klip, f)
        R, t = K.rama(chwyt_, W)
        X = P @ R.T + t
        np.minimum(ziemia, X[:, 1], out=ziemia)
        lok = {}
        for r, g, k, lo, A in pol:
            if k not in lok:
                lok[k] = (X - W[k][1]) @ W[k][0]
            _z_pola_pkt(lo, A, lok[k], wyn[g, r])
    out = {q: np.maximum.reduceat(v, od).reshape(-1, 2) for q, v in wyn.items()}      # [łuk, (siatka, cięciwa)]
    return out, np.minimum.reduceat(ziemia, od).reshape(-1, 2).min(1)


def K_naciag(klip, f):
    from swiat.test_walki2 import cieciwa as C
    w, tp = C.waga_naciagu(klip, f)
    return w > 0 or (tp is not None and tp < 0.3)


def _zad_poza(arg):
    par, dz, regula, obrot = arg
    ch = dict(regula or LK.CHWYT_LUKU)
    x, y, z, bok, przod, lico, bx, by, bz = par
    poza_ = poza_z_katow((x, y, z), bok, przod, lico, (bx, by, bz), regula)
    K = kot("czlowiek", klipy(poza_, obrot))
    g, zi = ocena_pozy(K, ch)
    kara, naj, opis = 0.0, 0.0, []
    ids = _chmura()[0]
    for q, v in g.items():
        if q[0] == "nogi_ogon":
            prog = np.maximum(dz[q], 0.0) + 0.03
        else:
            prog = np.maximum(dz[q], 0.0) + PROG - 0.012             # zapas na gęstość próbek i siatkę głębokości
        e = np.maximum(0, v - prog)
        kara += float(e.sum())
        if e.max() > naj:
            i, j = np.unravel_index(int(e.argmax()), e.shape)
            naj = float(e.max())
            opis = [ids[i], "łuk" if j == 0 else "cięciwa", q, round(float(v[i, j]), 3), round(float(dz[q][i, j]), 3)]
    kara += float(np.maximum(0, 0.03 - zi).sum())
    k = katy(K, ch)
    na = nadgarstek(K)
    W = K.poza("idle_luk", 0)
    from swiat.postacie import kot_walka as KW
    kara_k = max(0, k["chod"]["pion"] - 17.6) * 0.02 + max(0, k["spoczynek"]["pion"] - 16.5) * 0.02 + max(0, na - 40) * 0.01 \
        + max(0, 0.6 - k["spoczynek"]["cieciwa_do_kota"]) * 0.3
    # wygląd: łapa nisko i przy boku (nie wyciągnięta w bok), nadgarstek prosty, lico na zewnątrz
    G = K.rama(ch, W)[1]
    gladko = 0.0002 * na + 0.001 * max(0, na - 25) + 0.0005 * k["spoczynek"]["pion"] + 0.0004 * max(0, k["spoczynek"]["lico_od_celu"] - 100) \
        + 0.3 * max(0, G[1] - 1.45) + 0.1 * max(0, G[0] - 1.2)
    return kara + kara_k + gladko, dict(kara=round(kara, 4), naj=round(naj, 3), opis=opis, nadgarstek=round(na), chwyt=np.round(G, 2).tolist(), katy={a: (b["pion"], b["na_bok"], b["w_przod"], b["lico_od_celu"], b["cieciwa_do_kota"])
                                        for a, b in k.items() if a in ("spoczynek", "chod")}, poza=poza_, ziemia=round(float(zi.min()), 3)), list(map(float, par))


def szukaj(ex, pokolen=20, na_raz=20, start=None, odch=None, regula=None, obrot=None, ziarno=3):
    from swiat.postacie import luki_trzymanie as Ja
    dz, _z = zbierz_dzis(ex)
    rng = np.random.default_rng(ziarno)
    sr = np.array(start or (1.19, 1.42, 0.52, 14.0, 4.0, 100.0, 1.35, -1.0, -1.0), float)
    od = np.array(odch or (0.06, 0.06, 0.06, 2.5, 3.0, 12.0, 0.3, 0.3, 0.3), float)
    naj = []
    for p in range(pokolen):
        cand = [sr] + [sr + od * rng.standard_normal(9) for _ in range(na_raz - 1)] if p == 0 else [sr + od * rng.standard_normal(9) for _ in range(na_raz)]
        w = list(ex.map(Ja._zad_poza, [(tuple(c), dz, regula, obrot) for c in cand]))
        naj = sorted(naj + w, key=lambda q: q[0])[:12]
        el = np.array([q[2] for q in naj[:6]])
        sr = el.mean(0)
        od = 0.6 * od + 0.4 * (el.std(0) * 1.3 + 0.12 * od)
        print("pokolenie %d  %.4f  %s" % (p, naj[0][0], naj[0][1]), flush=True)
    return naj


def _zad_dzis(id_):
    """Dzisiejsze głębokości jednego łuku (własny dzisiejszy chwyt, dzisiejsza poza) w klatkach bez naciągu."""
    ids = _chmura()[0]
    K = _kot_dla(DZIS_SPOCZYNEK)
    g, zi = ocena_pozy(K, luki_pam()[id_]["dzis"])
    i = ids.index(id_)
    return {q: v[i] for q, v in g.items()}, zi[i]


def zbierz_dzis(ex):
    from swiat.postacie import luki_trzymanie as Ja
    ids = list(luki_pam())
    w = list(ex.map(Ja._zad_dzis, ids))
    return {q: np.array([x[0][q] for x in w]) for q in w[0][0]}, np.array([x[1] for x in w])


# =========================================================================== pomiar dokładny (prawdziwa geometria, nie siatki)
def _zad_dokladnie(arg):
    """LK._wejscia: gęstsze punkty, prawdziwe powłoki głowy rasy i zbroi, klatki co 2–3; poza spoczynku podana wprost."""
    rasa, id_, chwyt_, poza_, ile = arg
    klucz = (rasa, json.dumps(poza_, sort_keys=True))
    if klucz not in _KOTY:
        _KOTY[klucz] = kot(rasa, klipy(poza_))
    LK.Kot._pam[rasa, False] = _KOTY[klucz]
    d = luki_pam()[id_]
    return LK._wejscia((rasa, id_, d["glb"], chwyt_, d["cc"], ZBROJA, ile))


def nowa_poza():
    from swiat.postacie import kot_zwiadowca as KZ
    return dict(KZ.LUK_SPOCZYNEK)


def warianty(poza_=None):
    """{nazwa: (chwyt | None = dzisiejszy, poza)}: dziś, sama reguła chwytu, reguła z nową pozą."""
    return {"dziś": (None, DZIS_SPOCZYNEK), "reguła": (dict(LK.CHWYT_LUKU), DZIS_SPOCZYNEK), "nowe": (dict(LK.CHWYT_LUKU), poza_ or nowa_poza())}


def dokladnie(ex, poza_=None, ile=2500):
    """Bramki wszystkich łuków → luki_wszystkie.json; zwraca listę łuków, które się nie mieszczą (wariant „nowe”)."""
    from swiat.postacie import luki_trzymanie as Ja
    war = warianty(poza_)
    ids = list(luki_pam())
    zad = [(r, i, ch or luki_pam()[i]["dzis"], pz, ile) for ch, pz in war.values() for i in ids for r in RASY]
    it = iter(list(ex.map(Ja._zad_dokladnie, zad, chunksize=3)))
    w = {(n, i, r): next(it) for n in war for i in ids for r in RASY}
    out, zle = {}, []
    koty = {n: kot("czlowiek", klipy(pz)) for n, (_c, pz) in war.items()}
    for i in ids:
        e = out[i] = {"nazwa": luki_pam()[i]["nazwa"], "chwyt_dzis": luki_pam()[i]["dzis"]}
        for n, (ch, _p) in war.items():
            e[n] = {"katy": katy(koty[n], ch or luki_pam()[i]["dzis"]), "wejscia": {r: {k: list(v) for k, v in w[n, i, r].items()} for r in RASY}}
            if n == "dziś":
                continue
            e[n]["niezdane"] = []
            for r in RASY:
                a, b = w["dziś", i, r], w[n, i, r]
                for k in b:
                    if k == "ziemia":
                        if b[k][0] < min(0.0, a[k][0]):
                            e[n]["niezdane"].append("%s/%s %.3f→%.3f (%s)" % (k, r, a[k][0], *b[k]))
                    elif not k.endswith("nogi_ogon") and b[k][0] > a[k][0] + PROG + 1e-9:
                        e[n]["niezdane"].append("%s/%s %.3f→%.3f (%s)" % (k, r, a[k][0], *b[k]))
        m = lambda n, g: max(max(w[n, i, r]["luk/" + g][0], w[n, i, r]["cieciwa/" + g][0]) for r in RASY)            # noqa: E731
        k = {n: e[n]["katy"] for n in war}
        print("%-28s pion sp %s ch %s st %s | głowa %s tułów %s zbroja %s nogi %s | %s" % (
            i, *("/".join("%.0f" % k[n][q]["pion"] for n in war) for q in ("spoczynek", "chod", "strzal")),
            *("/".join("%.3f" % m(n, g) for n in war) for g in GRUPY), "OK" if not e["nowe"]["niezdane"] else "; ".join(e["nowe"]["niezdane"])), flush=True)
        if e["nowe"]["niezdane"]:
            zle.append(i)
    with open(WYNIK, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"chwyt": LK.CHWYT_LUKU, "poza_dzis": DZIS_SPOCZYNEK, "poza_nowa": war["nowe"][1], "nadgarstek": {n: round(nadgarstek(koty[n]), 1) for n in war},
                   "zbroja": ZBROJA, "rasy": RASY, "prog": PROG, "luki": out}, f, ensure_ascii=False, indent=1)
    print("mieści się %d z %d; nadgarstek %s" % (len(ids) - len(zle), len(ids), {n: round(nadgarstek(koty[n])) for n in war}))
    return zle


# =========================================================================== plansza (Blender)
PLANSZA = ("zwiad_luk_tropiciela", "dzungla_bananowy_luk", "klasyk_zwiadowca_luk", "pustynia_epik_cierniogon", "gory_legenda_yeti",
           "legenda_jaguar", "unique_kosmokot", "kitsune_bron")


def plansza(ids=PLANSZA, rasa="czlowiek", S=250, probki=16, poza_=None, nazwa="luki_wszystkie.jpg"):
    """Wiersz = łuk; pary dziś i po zmianie: spoczynek od przodu, chód i pełny naciąg z kamery walki, pokonany kot."""
    import copy
    from PIL import Image, ImageDraw
    kam = {k[0]: k[3] for k in LK.KLATKI}
    uj = [("spoczynek od przodu", "idle_luk", 0, LK._kamera_przodu(1)), ("chód, kamera walki", "chod_luk", 5, LK.kamera_walki(kam["chód"])), ("pełny naciąg, kamera walki", "atak_luk", 17, LK.kamera_walki(kam["pełny naciąg"])),
          ("pokonany", "upadek_luk", 50, ((1.6, 3.6, 8.5), (1.25, 0.95, 0.0), 26.0))]
    war, gr, katy_ = warianty(poza_), [], {}
    for n, p in (("dziś", "dzis:"), ("nowe", "nowe:")):
        ch, pz = war[n]
        K, kl = kot(rasa, klipy(pz)), []
        for k in K.p.klipy:
            if k.nazwa in ("idle_luk", "chod_luk", "atak_luk", "upadek_luk"):
                k = copy.deepcopy(k)
                k.nazwa = p + k.nazwa
                kl.append(k)
        for j, i in enumerate(ids):
            d = luki_pam()[i]
            c = ch or d["dzis"]
            katy_[n, i] = katy(K, c)
            gr.append(dict(klucz=p[:4] + "_" + i, id=i, glb=d["glb"], kot=c, cc=d["cc"], K=K, klipy=kl if j == 0 else (), przedrostek=p, ujecia=uj))
    r = LK.renderuj(rasa, gr, 2 * S, probki)
    im = Image.new("RGB", (8 * S, 60 + len(ids) * (S + 24)), "white")
    d = ImageDraw.Draw(im)
    LK._podpis(d, (8, 4), "Jeden chwyt i jedna poza spoczynku dla wszystkich łuków (D-345): dziś i po zmianie", 21, (40, 20, 90))
    for x, u in enumerate(uj):
        for y, n in enumerate(("dziś", "PO")):
            LK._podpis(d, ((2 * x + y) * S + 6, 34), n + (": " + u[0] if y == 0 else ""), 15, (40, 20, 90))
    for w, i in enumerate(ids):
        y = 60 + w * (S + 24)
        a, b = katy_["dziś", i], katy_["nowe", i]
        LK._podpis(d, (6, y + 2), "%s   odchylenie od pionu: spoczynek %.0f° → %.0f°, chód %.0f° → %.0f°, naciąg %.0f° → %.0f°" % (
            luki_pam()[i]["nazwa"], *(q[k]["pion"] for k in ("spoczynek", "chod", "strzal") for q in (a, b))), 15)
        for x, u in enumerate(uj):
            for z, p in enumerate(("dzis", "nowe")):
                im.paste(Image.open(r[p + "_" + i, u[0]]).convert("RGB").resize((S - 3, S - 3), Image.LANCZOS), ((2 * x + z) * S, y + 22))
    cel = os.path.join(J.WYNIK, nazwa)
    im.save(cel, quality=88)
    print(cel, flush=True)


# =========================================================================== widoczność łuku z kamer walki (poza gotowości)
# kamery z OdtwarzaczWalki2.ujecieSurowe (początek ujęcia) w układzie kota-gracza (+Z do przeciwnika, −X strona kamery), walka
# z Leśnym Slime’em: wymiary z test_walki2/dane, odstęp S 9,5; kadry zgodne ze zrzutem z gry (kot 200 i 160 px w kadrze 360 px)
_HA, _WA, _HD, _S = 4.007, 2.95, 3.412, 9.5
KAMERY_WALKI = {
    "za atakującym": ((-(3.0 + 0.65 * _HA + 0.3 * _HD + 0.4 * _WA), 0.5 * _HA + 0.25 * _HD + 1.0, -(2.4 + 0.4 * _HA)), (0.0, 0.5 * _HD, _S - 0.5), 50.0),
    "pocisk": ((-(3.2 + 0.55 * _HA + 0.5 * _WA), 0.72 * _HA + 1.4, -(4.5 + 0.6 * _HA + 0.3 * _WA)), (0.0, 0.42 * _HD + 0.3, _S - 0.3), 48.0),
    "przód": ((0.0, 2.6, 14.0), (0.0, 1.95, 0.0), 24.0)}
CZTERY = ("unique_kosmokot", "las_legenda_jelen", "zwiad_luk_tropiciela", "gory_legenda_yeti")
_CIALO, _GESTE = {}, {}


def _probki(V, F, krok):
    A, B, C = (np.asarray(V, float)[np.asarray(F)[:, i]] for i in range(3))
    i = np.repeat(np.arange(len(A)), np.maximum(1, np.ceil(0.8 * np.linalg.norm(np.cross(B - A, C - A), axis=1) / krok ** 2)).astype(int))
    rng = np.random.default_rng(1)
    u, v = rng.random(len(i)), rng.random(len(i))
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    return A[i] + (B[i] - A[i]) * u[:, None] + (C[i] - A[i]) * v[:, None]


def _cialo(rasa, zbroja, krok=0.02):
    """[(kość, grupa, punkty)]: grupa „glowa” (bryła głowy), „twarz” (oczy, nos i pysk), „” (reszta); układ modelu w spoczynku."""
    if (rasa, zbroja) not in _CIALO:
        from swiat.postacie import koty_ras_v3 as B, zbroje_gladkie as Z
        w = {}
        for q in B.siatki(rasa).values():
            w.setdefault((q["kosc"], {"Glowa": "glowa", "Twarz": "twarz"}.get(q["nazwa"], "")), []).append(_probki(q["V"], q["F"], krok))
        if zbroja:
            sr = {a: np.array(v, float) for a, v in Z.srodki().items()}
            for O in (O for q in Z.opis_zestawu(ZBROJA)["przedmioty"] for O in Z.powloki(Z._uzupelnij(q))):
                for *_x, T in O.bryly:
                    T = np.asarray(T, float)
                    w.setdefault((O.kosc, ""), []).append(_probki(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), krok) + sr[O.kosc])
        _CIALO[rasa, zbroja] = [(a, g, np.concatenate(v)) for (a, g), v in w.items()]
    return _CIALO[rasa, zbroja]


def _glebia(kam, chmury, wys=720):
    """Najbliższa odległość na piksel kadru o wysokości `wys` (kropki 2×2)."""
    poz, cel, kat = np.array(kam[0]), np.array(kam[1]), kam[2]
    f = LK._norm(cel - poz)
    r = LK._norm(np.cross(f, (0, 1.0, 0)))
    g, s, n = np.cross(r, f), wys / 2 / math.tan(math.radians(kat / 2)), int(1.1 * wys)
    D = np.full((2 * n, 2 * n), 1e9)
    for X in chmury:
        d = np.asarray(X) - poz
        z = d @ f
        a, b = np.round(-(d @ g) / z * s).astype(int) + n, np.round(d @ r / z * s).astype(int) + n
        for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)):
            m = (a + i >= 0) & (a + i < 2 * n) & (b + j >= 0) & (b + j < 2 * n)
            np.minimum.at(D, (a[m] + i, b[m] + j), z[m])
    return D


def widac(K, rasa, id_, klip, f, kamera, zbroja=False, chwyt_=None):
    """Piksele łuku widoczne w kadrze 720 px; dla „przód”: (% głowy, % oczu i pyska) zasłonięte łukiem. K = kot tej rasy."""
    dane = luki_pam()[id_]
    if id_ not in _GESTE:
        from swiat.postacie import bronie_v3_kontrola as KO
        P, cc = KO._punkty(dane["glb"], 40000), dane["cc"]
        c = (P.min(0) + P.max(0)) / 2
        _GESTE[id_] = P[~((np.abs(P[:, 0]) < 0.05) & (np.abs(P[:, 2] - cc["srodek"][2]) < 0.05) & (np.abs(P[:, 1]) < 0.93 * abs(cc["gora"][1])))], c
    P, c = _GESTE[id_]
    st = K.stan(chwyt_ or LK.CHWYT_LUKU, dane["cc"], klip, f, c)
    L = _glebia(KAMERY_WALKI[kamera], [((P - c) * st["skala"] + c) @ st["R"].T + st["t"]])
    B = {"glowa": [], "twarz": [], "": []}
    for k, g, X in _cialo(rasa, zbroja):
        (R0, t0), (R1, t1) = K.W0[k], st["W"][k]
        B[g].append((X - t0) @ (R1 @ R0.T).T + t1)
    if kamera != "przód":
        return int(((L < 1e8) & (L < _glebia(KAMERY_WALKI[kamera], sum(B.values(), [])) + 0.01)).sum())
    G, T = (_glebia(KAMERY_WALKI[kamera], B[g]) for g in ("glowa", "twarz"))
    g, t = np.minimum(G, T) < 1e8, (T < 1e8) & (T < G + 0.02)
    return round(100.0 * (g & (L < np.minimum(G, T))).sum() / g.sum(), 1), round(100.0 * (t & (L < T)).sum() / t.sum(), 1)


CHOD_KLATKI = (0, 5, 10, 15)


def _zad_widac(arg):
    rasa, id_, poza_, zbroja = arg
    klucz = (rasa, json.dumps(poza_, sort_keys=True), "widac")
    if klucz not in _KOTY:
        _KOTY[klucz] = kot(rasa, klipy(poza_))
    K = _KOTY[klucz]
    w = {}
    for kam in ("za atakującym", "pocisk"):
        n = widac(K, rasa, id_, "atak_luk", 17, kam, zbroja)
        w[kam] = {"naciag": n, "spoczynek": widac(K, rasa, id_, "idle_luk", 0, kam, zbroja),
                  "chod": min(widac(K, rasa, id_, "chod_luk", f, kam, zbroja) for f in CHOD_KLATKI)}
        w[kam].update({k + "_proc": round(100.0 * w[kam][k] / n) for k in ("spoczynek", "chod")})
    w["przod"] = widac(K, rasa, id_, "idle_luk", 0, "przód", zbroja)
    return w


def skoki(K):
    """{klip: (największy ruch lewej łapy między klatkami w studach, klatka, największy obrót łuku w stopniach)}."""
    w = {}
    for n in KLIPY:
        S = [(W["LeftHand"][1], K.rama(LK.CHWYT_LUKU, W)[0]) for W in (K.poza(n, f) for f in range(K.kl[n].dlugosc + 1))]
        d = max((float(np.linalg.norm(b[0] - a[0])), f + 1) for f, (a, b) in enumerate(zip(S, S[1:])))
        o = max(math.degrees(math.acos(max(-1.0, min(1.0, (float(np.trace(a[1].T @ b[1])) - 1) / 2)))) for a, b in zip(S, S[1:]))
        w[n] = (round(d[0], 3), d[1], round(o, 1))
    return w


def gotowosc(ex, ids=None):
    """Widoczność w spoczynku i chodzie względem pełnego naciągu: stan poprzedni (łuk z boku ciała) i dzisiejsza poza."""
    from swiat.postacie import luki_trzymanie as Ja
    ids = [i for i in (ids or luki_pam()) if i in luki_pam()]
    war = {"dziś": POPRZEDNI_SPOCZYNEK, "PO": nowa_poza()}
    zad = [(r, i, pz, zb) for pz in war.values() for i in ids for r in RASY for zb in (False, True)]
    it = iter(list(ex.map(Ja._zad_widac, zad)))
    w = {(n, i, r, zb): next(it) for n in war for i in ids for r in RASY for zb in (False, True)}
    for i in ids:
        for n in war:
            e = [w[n, i, r, zb] for r in RASY for zb in (False, True)]
            c = w[n, i, "czlowiek", False]
            print("%-28s %-5s %s | najmniej z 3 ras, goły i w zbroi: %s | przód: głowa %.1f%%, oczy i pysk %.1f%%" % (
                i if n == "dziś" else "", n, "  ".join("%s sp %d (%d%%) ch %d (%d%%) nac %d" % (k, c[k]["spoczynek"], c[k]["spoczynek_proc"], c[k]["chod"], c[k]["chod_proc"], c[k]["naciag"])
                                                       for k in ("za atakującym", "pocisk")),
                "  ".join("sp %d%% ch %d%%" % (min(q[k]["spoczynek_proc"] for q in e), min(q[k]["chod_proc"] for q in e)) for k in ("za atakującym", "pocisk")),
                max(q["przod"][0] for q in e), max(q["przod"][1] for q in e)), flush=True)
    a, b = (skoki(kot("czlowiek", klipy(pz))) for pz in war.values())
    for k in KLIPY:
        print("%-22s łapa %.3f (kl. %d) → %.3f (kl. %d), obrót łuku %.1f° → %.1f°" % (k, *a[k][:2], *b[k][:2], a[k][2], b[k][2]))
    return w


def plansza_gotowosc(rasa="czlowiek", S=330, probki=16, nazwa="luk_gotowosc.jpg"):
    """Cztery łuki, dziś i PO: spoczynek „za atakującym”, „pocisk”, od przodu i chód z kamery walki (Blender)."""
    import copy
    from PIL import Image, ImageDraw
    stan, zestaw = os.environ.pop("LUKI_V4", None), luki()
    os.environ["LUKI_V4"] = "1"                               # nowe modele tam, gdzie są, reszta z gry
    zestaw.update(luki())
    os.environ.pop("LUKI_V4")
    if stan:
        os.environ["LUKI_V4"] = stan
    _LUKI.clear()
    _LUKI.update(zestaw)
    kam = {n: LK.kamera_walki(k[0], 5.4) for n, k in KAMERY_WALKI.items() if n != "przód"}
    uj = [("spoczynek, kamera „za atakującym”", "idle_luk", 0, kam["za atakującym"]), ("spoczynek, kamera „pocisk”", "idle_luk", 0, kam["pocisk"]),
          ("spoczynek od przodu", "idle_luk", 0, LK.kamera_walki((0.0, 2.6, 14.0), 5.0)), ("chód, kamera „za atakującym”", "chod_luk", 5, kam["za atakującym"])]
    war, gr, opis = (("dzis", POPRZEDNI_SPOCZYNEK), ("nowe", nowa_poza())), [], {}
    for p, pz in war:
        K, kl = kot(rasa, klipy(pz)), []
        for k in K.p.klipy:
            if k.nazwa in ("idle_luk", "chod_luk", "atak_luk"):
                k = copy.deepcopy(k)
                k.nazwa = p + ":" + k.nazwa
                kl.append(k)
        for j, i in enumerate(CZTERY):
            d = luki_pam()[i]
            opis[p, i] = _zad_widac((rasa, i, pz, False))
            gr.append(dict(klucz=p + "_" + i, id=i, glb=d["glb"], kot=dict(LK.CHWYT_LUKU), cc=d["cc"], K=K, klipy=kl if j == 0 else (), przedrostek=p + ":", ujecia=uj))
    r = LK.renderuj(rasa, gr, 2 * S, probki)
    im = Image.new("RGB", (8 * S, 64 + len(CZTERY) * (S + 26)), "white")
    d = ImageDraw.Draw(im)
    LK._podpis(d, (8, 4), "Poza gotowości z łukiem: dziś i PO (procent = widoczne piksele łuku względem pełnego naciągu)", 23, (40, 20, 90))
    for x, u in enumerate(uj):
        for y, n in enumerate(("dziś", "PO")):
            LK._podpis(d, ((2 * x + y) * S + 6, 36), n + (": " + u[0] if y == 0 else ""), 16, (40, 20, 90))
    for w, i in enumerate(CZTERY):
        y = 64 + w * (S + 26)
        a, b = opis["dzis", i], opis["nowe", i]
        LK._podpis(d, (6, y + 2), "%s   za atakującym %d%% → %d%%, pocisk %d%% → %d%%, chód %d%% → %d%%; głowa zasłonięta z przodu %.1f%%, oczy i pysk %.1f%%" % (
            luki_pam()[i]["nazwa"], a["za atakującym"]["spoczynek_proc"], b["za atakującym"]["spoczynek_proc"], a["pocisk"]["spoczynek_proc"], b["pocisk"]["spoczynek_proc"],
            a["za atakującym"]["chod_proc"], b["za atakującym"]["chod_proc"], *b["przod"]), 16)
        for x, u in enumerate(uj):
            for z, p in enumerate(("dzis", "nowe")):
                im.paste(Image.open(r[p + "_" + i, u[0]]).convert("RGB").resize((S - 3, S - 3), Image.LANCZOS), ((2 * x + z) * S, y + 24))
    cel = os.path.join(J.WYNIK, nazwa)
    im.save(cel, quality=88)
    print(cel, flush=True)


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    co = argv[0] if argv else "lista"
    if co == "lista":
        for i, d in luki().items():
            print("%-28s %-28s %s %s" % (i, d["nazwa"], d["dzis"]["pos"], d["dzis"]["rot"]))
    elif co == "szybko":
        with R._Pula() as ex:
            przygotuj(ex)
            szybko(ex, {"dziś": (None, DZIS_SPOCZYNEK, None), "reguła": (LK.CHWYT_LUKU, DZIS_SPOCZYNEK, None),
                        "nowe": (LK.CHWYT_LUKU, nowa_poza(), None)})
    elif co == "dokladnie":
        with R._Pula() as ex:
            return len(dokladnie(ex, json.loads(argv[1]) if len(argv) > 1 else None))
    elif co == "plansza":
        plansza(poza_=json.loads(argv[1]) if len(argv) > 1 else None)
    elif co == "gotowosc":
        with R._Pula() as ex:
            gotowosc(ex, argv[1:] or None)
    elif co == "plansza_gotowosc":
        plansza_gotowosc()
    elif co == "szukaj":
        with R._Pula() as ex:
            przygotuj(ex)
            for q in szukaj(ex, int(argv[1]) if len(argv) > 1 else 12, start=json.loads(argv[2]) if len(argv) > 2 else None,
                            odch=json.loads(argv[3]) if len(argv) > 3 else None)[:6]:
                print(round(q[0], 4), q[1], np.round(q[2], 3).tolist())


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t0 = time.time()
    main(sys.argv[1:])
    print("czas %.0f s" % (time.time() - t0))
