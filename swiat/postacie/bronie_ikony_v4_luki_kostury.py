# -*- coding: utf-8 -*-
"""BRONIE V4: ŁUKI I KOSTURY — trzymanie łuku i próbny kostur Maga (D-342, D-345, Paweł 24.12.2026: „dawaj A zwric
ywage na trzymanie luku”). Status: propozycja, nic w grze. Metoda, części siatki i GLB: bronie_ikony_v4.py.

    python -B swiat/postacie/bronie_ikony_v4_luki_kostury.py buduj             # GLB do wynik/bronie_v4/
    python -B swiat/postacie/bronie_ikony_v4_luki_kostury.py chwyt             # kąty łuku w klipach, siedem łuków, bez Blendera
    python -B swiat/postacie/bronie_ikony_v4_luki_kostury.py regula [a,b,c]    # wejścia siedmiu łuków w ciało dla kątów reguły
    python -B swiat/postacie/bronie_ikony_v4_luki_kostury.py pomiar [luk kostur siedem]   # piksele z kamery walki, bramki → pomiar_luki.json
    python -B swiat/postacie/bronie_ikony_v4_luki_kostury.py plansza luk|kostur|siedem
Ten sam plik jest skryptem Blendera (kot z łukiem, cięciwa z dwóch odcinków, strzała, prawdziwa kamera walki).

TRZYMANIE ŁUKU — REGUŁA CHWYTU (jedna dla wszystkich siedmiu łuków, układ biblioteki, pole „kot” katalogu): CHWYT_LUKU.
Pozy klipów prowadzą dłoń, nie łuk, więc obrót łuku w łapie musi być wspólny; własne obroty wokół osi łuku (Łuk
Półksiężyca 50°, Łuk Lawiny 27°) odwracały łuk od celu.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
try:
    import bpy
except ImportError:
    bpy = None

LUKI = ("unique_kosmokot", "unique_ninja", "las_legenda_jelen", "legenda_lowca_ognikow", "legenda_jaguar", "pustynia_legenda_sfinks",
        "gory_legenda_yeti")
# reguła: dzisiejszy obrót rodzaju (90, 90, 0) · Rx(−20) · Rz(10) · Ry(10) w osiach łuku; pos = środek majdanu w środku pięści
REGULA = (20.0, 10.0, 10.0)
CHWYT_LUKU = {"zaczep": "LeftGripAttachment", "pos": [0.0, 0.0, 0.08], "rot": [66.22, 115.09, 33.35]}     # = rot_reguly(*REGULA)
KOSTUR = "kostur_spiralny"
# PROPOZYCJA zmiany pozy (kot_zwiadowca.LUK_SPOCZYNEK; nic nie zapisane w klipach): z chwytem z reguły łuk stoi przy boku 16° od
# pionu (górą na zewnątrz, od hełmu), lico na zewnątrz, cięciwa od strony kota, nadgarstek zgięty o 36° (w naciągu już dziś ok. 75°)
SPOCZYNEK_PROPOZYCJA = dict(chwyt=(1.173, 1.403, 0.529), os=(0.538, 0.839, -0.077), przod=(0.833, -0.544, -0.102), biegun=(1.35, -1, -1))
KLATKI_KOSTURA = (("spoczynek", "idle", 0, None), ("zamach", "atak", 9, (-7.44, 5.08, -8.19)), ("atak", "atak", 13, (-8.01, 4.83, -6.8)),
                  ("uderzenie", "atak", 17, (-8.94, 4.42, -4.53)), ("powrót", "atak", 21, (-10.0, 3.95, -1.94)))
# klatki planszy: nazwa, klip, klatka, kamera walki (układ kota: +Z przód, −X prawy bok), kierunek zbliżenia na łapę.
# Kamera: OdtwarzaczWalki2 (kod z dysku przez testy/walka_bez_studia.py, wojownik/zwiadowca przeciw wilkowi, ujęcie „pocisk”
# w ataku i po strzale, „ogolny” w chodzie); kadr przycięty do kota, położenie kamery bez zmian.
KLATKI = (("spoczynek", "idle_luk", 0, (-9.91, 3.42, -1.66), (0.75, 0.25, 1.0)),
          ("chód", "chod_luk", 5, (-16.8, 3.94, -0.8), (0.75, 0.25, 1.0)),
          ("sięga", "atak_luk", 8, (-11.82, 3.03, 0.09), (-1.0, 0.22, 0.45)),
          ("pełny naciąg", "atak_luk", 17, (-9.54, 3.60, -3.59), (-1.0, 0.22, 0.45)),
          ("puszczenie", "atak_luk", 19, (-9.25, 3.75, -3.90), (-1.0, 0.22, 0.45)))

if bpy is None:
    import numpy as np
    from swiat.postacie import bronie_ikony_v4 as J
    from swiat.postacie.bronie_ikony_v4 import Model, bron, loft, obrot, petla, rura, soczewka, lisc, ustaw, _norm
    np.set_printoptions(precision=2, suppress=True)
    POMIAR = os.path.join(J.WYNIK, "pomiar_luki.json")
    J.WPISY[KOSTUR] = {"id": KOSTUR, "nazwa": "Kostur spiralny", "klasa": "mag", "rodzaj": "kostur", "slot": "Weapon",
                       "ikona": "assets/processed/WeaponStaff.png",
                       "kot": {"zaczep": "KosturAttachment", "pos": [-0.08, 0, 0], "rot": [-90, 0, 0]}}


# =========================================================================== wpisy, dzisiejsze modele, cięciwa
def rot_reguly(a, b=0.0, c=0.0):
    """Kąty chwytu (pole „rot”) dla cofnięcia góry łuku o a, przechyłu b i skrętu c względem chwytu rodzaju (90, 90, 0)."""
    from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu
    M = np.array(macierz_obrotu(90, 90, 0), float)
    for q in ((-a, 0, 0), (0, 0, b), (0, c, 0)):
        M = M @ np.array(macierz_obrotu(*q), float)
    return [round(float(x), 2) for x in katy_z_macierzy(M.tolist())]


def dzis_glb(id_):
    """Jak bronie_ikony_v4.dzis_glb, także dla startowego kostura (wersja kocia: grubość × 1,1, długość × 0,62)."""
    if id_ != KOSTUR:
        return J.dzis_glb(id_)
    from swiat.postacie import bronie_startowe as BS, bronie_v3 as V3
    p = os.path.join(J.TMP, "dzis", id_ + ".glb")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    g, dane = V3.czytaj_glb(os.path.join(TU, "wynik", "bronie_startowe", "przedmioty", id_ + ".glb"))
    s = np.array([BS.KOT_GRUBOSC, BS.KOT_DLUGOSC, BS.KOT_GRUBOSC], "f4")
    for m in g["meshes"]:
        for q in m["primitives"]:
            V, N = V3._tablica(g, dane, q["attributes"]["POSITION"], 3), V3._tablica(g, dane, q["attributes"]["NORMAL"], 3)
            V *= s
            N /= s
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            a = g["accessors"][q["attributes"]["POSITION"]]
            a["min"], a["max"] = V.min(0).tolist(), V.max(0).tolist()
    V3.zapisz_glb(p, g, dane)
    return p


def wpis(id_, nowy=False):
    """Wpis katalogu; nowy=True: łuk w chwycie z reguły."""
    w = dict(J.wpis(id_))
    if nowy and id_ in LUKI:
        w["kot"] = dict(CHWYT_LUKU)
    return w


def cieciwa(id_, nowa=False):
    """{gora, dol, srodek, promien, kolor, swieci} z pliku _efekty.json (dziś albo nowy model)."""
    p = os.path.join(J.WYNIK if nowa else J.GLADKIE, id_ + "_efekty.json")
    with open(p, encoding="utf-8") as f:
        c = json.load(f)["cieciwa"]
    q = c.get("punkty") or {"Cieciwa_Gora": c["gora"], "Cieciwa_Dol": c["dol"], "Cieciwa_Srodek": c["srodek"]}
    return {"gora": q["Cieciwa_Gora"], "dol": q["Cieciwa_Dol"], "srodek": q["Cieciwa_Srodek"], "promien": c["promien"],
            "kolor": c.get("kolor", "E8E0CC"), "swieci": bool(c.get("swieci"))}


# =========================================================================== łuk w klatce klipu
class Kot:
    """Kot rasy z klipami Zwiadowcy: ramka łuku, cięciwa i strzała w klatce (te same liczby co CieciwaLuku.luau)."""
    _pam = {}

    def __init__(self, rasa="czlowiek", klipy=None):
        import copy
        from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, przymiarka_v3 as P, bronie_gladkie as BG
        R.zaladuj(rasa)
        P.gra()
        self.S, p, self.bryly, self.W0 = B.stary(rasa)
        self.p = copy.copy(p)
        self.p.klipy = list(klipy or BG.aktor("kot_zwiadowca").klipy)
        self.kl = {k.nazwa: k for k in self.p.klipy}
        self.W0 = {k: (np.array(v[0], float), np.array(v[1], float)) for k, v in self.W0.items()}

    @classmethod
    def dla(cls, rasa, propozycja=False):
        if (rasa, propozycja) not in cls._pam:
            cls._pam[rasa, propozycja] = cls(rasa, klipy_propozycji() if propozycja else None)
        return cls._pam[rasa, propozycja]

    def poza(self, klip, f):
        KM = self.S.KM
        return {k: (np.array(v[0], float), np.array(v[1], float)) for k, v in KM._fk(self.p, KM._poza_klatki(self.p, self.kl[klip], f)).items()}

    def chwyt(self, kot):
        """(kość, R, t) broni w układzie modelu w spoczynku szkieletu."""
        from swiat.postacie.biblioteka.postac import macierz_obrotu
        kosc, Rk, t = self.p._ramka_zaczepu(kot["zaczep"])
        Rk = np.array(Rk, float)
        return kosc, Rk @ np.array(macierz_obrotu(*kot["rot"]), float), Rk @ np.array(kot["pos"], float) + np.array(t, float)

    def rama(self, kot, W):
        kosc, Rb, tb = self.chwyt(kot)
        (R0, t0), (R1, t1) = self.W0[kosc], W[kosc]
        M = R1 @ R0.T
        return M @ Rb, M @ (tb - t0) + t1

    def pociskluk(self, W):
        """Punkt PociskLuk w świecie: stały zaczep łapy liczony z chwytu RODZAJU (nie zmienia się z regułą)."""
        from swiat.postacie import chwyty as CH
        zaczep, pos, ob = CH.KOREKTY_KOTA["luk"]
        R, t = self.rama({"zaczep": zaczep, "pos": pos, "rot": ob}, W)
        return t + R[:, 2] * 0.5

    def stan(self, kot, cc, klip, f, srodek=(0, 0, 0)):
        """Cięciwa w klatce: końce, punkt naciągu, skala siatki, strzała (punkt, kierunek) albo None."""
        from swiat.test_walki2 import cieciwa as C
        W = self.poza(klip, f)
        R, t = self.rama(kot, W)
        sr, c = np.array(cc["srodek"], float), np.array(srodek, float)
        w, tp = C.waga_naciagu(klip, f)
        lapa = lambda X: C.punkty_lapy(self.p, X)                                                                  # noqa: E731
        nac = sr
        if w > 0:
            nac = sr + (R.T @ (lapa(W) - t) - sr) * w
        elif tp is not None:                                    # po puszczeniu: przesunięcie z ostatniej klatki naciągu
            W1 = self.poza(klip, C.KLATKI[klip]["puszcza"] - 1)
            Ra, ta = self.rama(kot, W1)
            d = (Ra.T @ (lapa(W1) - ta) - sr) * C.drganie(tp)
            n = np.linalg.norm(d)
            nac = sr + (d * (C.PRZESKOK_MAX / n) if C.drganie(tp) < 0 and n > C.PRZESKOK_MAX else d)
        sk = np.array(C.skala_ugiecia(w), float)
        M = lambda v: R @ np.asarray(v, float) + t                                                                 # noqa: E731
        wyn = {"R": R, "t": t, "W": W, "skala": sk, "waga": w, "gora": M(c + (np.array(cc["gora"]) - c) * sk), "dol": M(c + (np.array(cc["dol"]) - c) * sk),
               "naciag": M(nac), "strzala": None}
        poc = self.pociskluk(W)
        if w >= 1:
            wyn["strzala"] = (wyn["naciag"], _norm(poc - wyn["naciag"]))
        elif tp is not None and tp < 0.12:                      # w locie: start w PociskLuk (środek drzewca), 22 studa/s
            wyn["strzala"] = (poc + np.array([0, 0, 22.0 * tp - 0.8]), np.array([0, 0, 1.0]))
        return wyn


def klipy_propozycji():
    """Klipy Zwiadowcy policzone w pamięci z SPOCZYNEK_PROPOZYCJA (plik kot_zwiadowca.py bez zmian)."""
    from swiat.postacie import kot_zwiadowca as KZ
    st, odn = KZ.LUK_SPOCZYNEK, list(KZ._ODN)
    try:
        KZ.LUK_SPOCZYNEK = dict(SPOCZYNEK_PROPOZYCJA)
        KZ._ODN.clear()
        return list(KZ.odniesienie().klipy)
    finally:
        KZ.LUK_SPOCZYNEK = st
        KZ._ODN[:] = odn


def _kat(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(_norm(a) @ _norm(b))))))


def miary(id_, kot, cc, K=None):
    """Czytelność trzymania w klatkach planszy: pochylenie osi od pionu (razem, w przód, na bok), lico od celu, środek
    majdanu od środka pięści, wysokość łapy na cięciwie względem majdanu (układ łuku)."""
    K = K or Kot.dla("czlowiek")
    wyn = {}
    for nz, klip, f, *_ in KLATKI:
        st = K.stan(kot, cc, klip, f)
        R, t = st["R"], st["t"]
        Rd, td = st["W"]["LeftHand"]
        piesc = Rd @ np.array([0.0, -0.19, -0.01]) + td          # środek siatki łapki nowych kotów w układzie kości
        os_ = R[:, 1]
        wyn[nz] = {"pion": round(_kat(os_, (0, 1.0, 0)), 1), "w_przod": round(math.degrees(math.atan2(os_[2], os_[1])), 1),
                   "na_bok": round(math.degrees(math.atan2(os_[0], os_[1])), 1), "lico_od_celu": round(_kat(R[:, 2], (0, 0, 1.0)), 1),
                   "od_piesci": round(float(np.linalg.norm(t - piesc)), 3), "naciag_y": round(float((R.T @ (st["naciag"] - t))[1]), 2)}
    return wyn


def chwyt_tabela():
    for i in LUKI:
        for nz, kot in (("dziś", J.wpis(i)["kot"]), ("reguła", CHWYT_LUKU)):
            m = miary(i, kot, cieciwa(i))
            print("%-24s %-7s %s" % (i, nz, " | ".join("%s pion %.0f° (przód %+.0f, bok %+.0f) lico %.0f° pięść %.2f nac.y %+.2f" % (
                n[:6], q["pion"], q["w_przod"], q["na_bok"], q["lico_od_celu"], q["od_piesci"], q["naciag_y"]) for n, q in m.items() if n in ("spoczynek", "chód", "pełny naciąg"))))


# =========================================================================== wejścia łuku i cięciwy w ciało (reguła dla siedmiu łuków)
def _wejscia(arg):
    """Najgłębsze wejście (studa) siatki łuku z ugięciem i cięciwy z naciągiem w głowę, tułów, nogi z ogonem i zbroję we
    wszystkich klipach walki z łukiem; najniższy punkt nad ziemią. Bez łapy i ramienia, które trzymają (i łapy na cięciwie)."""
    rasa, id_, glb, kot, cc, zbroja, ile, *prop = arg
    from swiat.postacie import koty_ras_v3 as B, zbroje_gladkie as Z, bronie_v3_kontrola as KO, bron_w_zbroi as BZ
    K = Kot.dla(rasa, bool(prop and prop[0]))
    S, W0 = K.S, K.W0
    P = KO._punkty(glb, ile)
    P = P[~((np.abs(P[:, 0]) < 0.05) & (np.abs(P[:, 2] - cc["srodek"][2]) < 0.05) & (np.abs(P[:, 1]) < 0.93 * abs(cc["gora"][1])))]     # bez cięciwy z GLB
    c = (P.min(0) + P.max(0)) / 2
    trzyma = ("LeftHand", "LeftLowerArm")
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}
    glowa = [(s["kosc"], Z.Powloka("x", s["kosc"], s["V"] - sr.get(s["kosc"], sr["Head"]), s["F"]), s["V"].min(0) - 0.02, s["V"].max(0) + 0.02)
             for s in B.siatki(rasa).values() if s["nazwa"].startswith(("Glowa", "Ucho L", "Ucho P", "Kok", "Grzywka", "Pasmo", "Kucyk"))]
    gr = {"tulow": [b for b in K.bryly if b["kosc"] in KO.GRUPY_CIALA["tulow"]],
          "nogi_ogon": [b for b in K.bryly if b["kosc"] not in trzyma + ("LeftUpperArm",) + KO.GRUPY_CIALA["tulow"] + KO.GRUPY_CIALA["glowa"]]}
    pancerz = [O for q in Z.opis_zestawu(zbroja)["przedmioty"] if q["rzecz"] != "rekawice" for O in Z.powloki(Z._uzupelnij(q)) if O.kosc not in trzyma]
    for O in pancerz:
        O.lo, O.hi = np.min([b[3] for b in O.bryly], axis=0), np.max([b[4] for b in O.bryly], axis=0)
    wyn = {(w, g): (0.0, "") for w in ("luk", "cieciwa") for g in ("glowa", "tulow", "nogi_ogon", "zbroja")}
    ziemia = (9.0, "")

    def wez(kl, g, gdzie):
        if len(g) and float(g.max()) > wyn[kl][0]:
            wyn[kl] = (round(float(g.max()), 3), gdzie)
    u = np.linspace(0, 1, 26)[:, None]
    for klip in BZ.klipy_walki("zwiadowca", "luk"):
        if klip not in K.kl:
            continue
        for f in range(0, K.kl[klip].dlugosc + 1, 3 if klip not in ("atak_luk", "strzal_luk") else 2):
            st = K.stan(kot, cc, klip, f, c)
            W, gdzie = st["W"], "%s:%d" % (klip, f)
            X = {"luk": ((P - c) * st["skala"] + c) @ st["R"].T + st["t"],
                 "cieciwa": np.concatenate([st["gora"] + (st["naciag"] - st["gora"]) * u, st["naciag"] + (st["dol"] - st["naciag"]) * u])}
            if st["strzala"] is not None and st["waga"] >= 1:
                X["cieciwa"] = np.concatenate([X["cieciwa"], st["strzala"][0] + st["strzala"][1] * np.linspace(0.05, 1.8, 20)[:, None]])
            if X["luk"][:, 1].min() < ziemia[0]:
                ziemia = (round(float(X["luk"][:, 1].min()), 3), gdzie)
            for co, Q in X.items():
                if co == "cieciwa" and st["waga"] > 0:          # przy łapie, która ją trzyma, styk jest z założenia
                    Q = Q[np.linalg.norm(Q - st["naciag"], axis=1) > 0.3]
                for g, lista in gr.items():
                    for b in lista:
                        (Ra, ta), (Rc, tc) = W0[b["kosc"]], W[b["kosc"]]
                        wez((co, g), S._glebokosc(b, S._lokalnie(W0, b["kosc"], (Q - tc) @ Rc @ Ra.T + ta)), gdzie + " " + b["n"])
                for k, O, lo, hi in glowa:
                    (Ra, ta), (Rc, tc) = W0[k], W[k]
                    Y = (Q - tc) @ Rc @ Ra.T + ta
                    m = np.all((Y >= lo) & (Y <= hi), axis=1)
                    if m.any():
                        wez((co, "glowa"), O.glebokosc(Y[m] - sr.get(k, sr["Head"])), gdzie)
                for O in pancerz:
                    Rc, tc = W[O.kosc]
                    Y = (Q - tc) @ Rc - (sr[O.kosc] - W0[O.kosc][1])
                    m = np.all((Y >= O.lo) & (Y <= O.hi), axis=1)
                    if m.any():
                        wez((co, "zbroja"), O.glebokosc(Y[m], potwierdz=True), gdzie + " " + O.nazwa)
    return dict({"%s/%s" % k: v for k, v in wyn.items()}, ziemia=ziemia)


def regula(katy, ex, luki=LUKI, rasy=J.RASY if bpy is None else (), ile=2500, nowe=(), propozycja=False):
    """Wejścia dla dzisiejszego chwytu i reguły przy podanych kątach (najgorsza z ras); nowe = łuki w nowym modelu."""
    from swiat.postacie import bronie_v3_kontrola as KO, bronie_ikony_v4_luki_kostury as Ja
    zad, opis = [], []
    for i in luki:
        for nz, kot, pr in [("dziś", J.wpis(i)["kot"], False)] + [("reguła" if tuple(k) == REGULA else "%g/%g/%g" % tuple(k), dict(CHWYT_LUKU, rot=rot_reguly(*k)), False) for k in katy] \
                + ([("klip", dict(CHWYT_LUKU), True)] if propozycja else []):
            opis.append((i, nz))
            n = i in nowe and nz != "dziś"
            zad += [(r, i, J.nowa_glb(i) if n else J.dzis_glb(i), kot, cieciwa(i, n), KO.ZBROJA, ile, pr) for r in rasy]
    it, wyn = iter(list(ex.map(Ja._wejscia, zad))), {}
    for i, nz in opis:
        r = [next(it) for _ in rasy]
        w = {k: (min if k == "ziemia" else max)((q[k] for q in r), key=lambda x: x[0]) for k in r[0]}
        wyn[i, nz] = w
        print("%-24s %-6s łuk: głowa %.3f tułów %.3f nogi/ogon %.3f zbroja %.3f ziemia %+.2f | cięciwa: głowa %.3f tułów %.3f nogi/ogon %.3f zbroja %.3f" % (
            i, nz, *(w["luk/" + g][0] for g in ("glowa", "tulow", "nogi_ogon", "zbroja")), w["ziemia"][0], *(w["cieciwa/" + g][0] for g in ("glowa", "tulow", "nogi_ogon", "zbroja"))),
            {k: v[1] for k, v in w.items() if k != "ziemia" and v[0] > 0.03}, flush=True)
    return wyn


# =========================================================================== render: kot z łukiem z prawdziwej kamery walki
def _bryly_cieciwy(st, cc, bez_strzaly=False):
    from swiat.test_walki2 import cieciwa as C
    from swiat.test_walki2.testy import plansza_cieciwy as PC
    r = max(cc["promien"], C.SZEROKOSC_MIN / 2)
    wyn = [PC.odcinek(st["gora"], st["naciag"], r, cc["kolor"], cc["swieci"]), PC.odcinek(st["naciag"], st["dol"], r, cc["kolor"], cc["swieci"])]
    if st["strzala"] is not None and not bez_strzaly:
        n, k = st["strzala"]
        wyn += PC.strzala(n + k * 0.8, k)
    return wyn


def renderuj(rasa, grupy, rozmiar=480, probki=16):
    """grupy: [{klucz, id, glb, kot, cc | None, ujecia: [(nazwa, klip, klatka, kamera)], maska}], kamera = (położenie, cel, kąt°)
    → {(klucz, nazwa): png}. Klipy: Zwiadowca (łuk) albo klasa z pola „klasa”."""
    import copy
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, przymiarka_v3 as P, bronie_gladkie as BG
    from swiat.postacie.bronie_klas_roblox import glb_ciezkosc
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    R.zaladuj(rasa)
    P.gra()
    os.makedirs(B.CACHE, exist_ok=True)
    kat = os.path.join(J.TMP, "render")
    os.makedirs(kat, exist_ok=True)
    tmp, png, cialo = B._dane_ciala(rasa)
    p, _ = B._pakiet(rasa, tmp, nowy=True)
    p.klipy = []
    for kl in sorted({g.get("klasa", "zwiadowca") for g in grupy}):
        for k in BG.aktor("kot_" + kl).klipy:
            k = copy.deepcopy(k)
            k.nazwa = kl + ":" + k.nazwa
            p.klipy.append(k)
    for g in grupy:
        for k in g.get("klipy", ()):                           # własne wersje klipów (propozycja zmiany pozy)
            p.klipy.append(k)
    pak = os.path.join(kat, "pakiet_luki_%s.json" % rasa)
    zapisz_json(pakiet([p]), pak)
    lista, wyn = [], {}
    for g in grupy:
        K = g.get("K") or Kot.dla(rasa)
        kosc, Rb, tb = K.chwyt(g["kot"])
        mn, mx, _sr = glb_ciezkosc(g["glb"])
        c = [(mn[i] + mx[i]) / 2 for i in range(3)]
        uj = []
        for nz, klip, f, kam in g["ujecia"]:
            st = K.stan(g["kot"], g["cc"], klip, f, c) if g.get("cc") else {"skala": [1, 1, 1]}
            if callable(kam):
                kam = kam(st, K.poza(klip, f))
            wyj = os.path.join(kat, "luk_%s_%s_%s.png" % (rasa, g["klucz"], nz.replace(" ", "_")))
            uj.append({"klip": g.get("przedrostek", g.get("klasa", "zwiadowca") + ":") + klip, "klatka": f, "skala": list(map(float, st["skala"])),
                       "dodatki": _bryly_cieciwy(st, g["cc"], g.get("maska")) if g.get("cc") else [], "wyj": wyj,
                       "kamera": [list(map(float, kam[0])), list(map(float, kam[1])), float(kam[2])]})
            wyn[g["klucz"], nz] = wyj
        lista.append({"nowy": True, "tmp": tmp, "plik_pakietu": pak, "id_modelu": p.id, "zbroje": [], "glb": g["glb"], "kosc": kosc, "t0": tb.tolist(), "R0": Rb.tolist(),
                      "srodek": c, "maska": bool(g.get("maska")), "bez_cieciwy": bool(g.get("cc")), "ujecia": uj, "rozmiar": g.get("rozmiar", rozmiar), "probki": probki})
    stary, BG.SKRYPT_BLENDERA = BG.SKRYPT_BLENDERA, os.path.abspath(__file__)
    try:
        BG.blender({"cialo": cialo, "tekstura": png, "grupy": lista}, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary
    return wyn


def kamera_walki(poz, wys=5.0, cel=(0.0, 1.95, 0.15)):
    """Położenie kamery z gry, kadr przycięty do kota (wys = ile studów w pionie)."""
    cel = np.array(cel)
    return lambda _st, _W: (poz, cel, 2 * math.degrees(math.atan(wys / 2 / np.linalg.norm(np.array(poz) - cel))))


def kamera_lapy(kier, wys=1.9, kosc="LeftHand"):
    def kam(_st, W):
        R, t = W[kosc]
        s = R @ np.array([0.0, -0.19, 0.0]) + t
        return s + _norm(kier) * 9.0, s, 2 * math.degrees(math.atan(wys / 2 / 9.0))
    return kam


# =========================================================================== ŁUK PÓŁKSIĘŻYCA (Unique Zwiadowcy)
if bpy is None:
    @bron("unique_kosmokot")
    def luk_polksiezyca():
        """Ikona: smukły łuk-półksiężyc: majdan z miętową owijką między koralowymi pierścieniami, ramiona najpierw do
        przodu, potem łukiem do tyłu, miętowy brzeg od lica, granat od cięciwy, gwiazda na każdym ramieniu. Między
        ramieniem a cięciwą zostaje duży prześwit, dlatego czyta się jako łuk, nie sierp."""
        m = Model("unique_kosmokot")
        m.neon.update({"Swiec_Gwiazdy": "8CFFD2", "Swiec_Blask": "E9FFF7"})
        MI, MJ, MC, GR, GJ, GC = "7FE3B6", "BFF5DB", "4FA98E", "3B3F86", "6E7ECB", "2A2C60"
        # brzeg od lica i brzeg od cięciwy (y, z) z ikony, ramię poszerzone o ok. 1/3; t = połowa grubości
        ST = [((0.250, 0.125), (0.250, -0.095), 0.100), ((0.360, 0.200), (0.340, -0.085), 0.130), ((0.500, 0.215), (0.470, -0.090), 0.140), ((0.660, 0.175), (0.590, -0.125), 0.140),
              ((0.820, 0.080), (0.700, -0.185), 0.130), ((0.950, -0.050), (0.795, -0.265), 0.112), ((1.035, -0.185), (0.870, -0.335), 0.090), ((1.080, -0.300), (0.945, -0.400), 0.064),
              ((1.095, -0.400), (1.025, -0.450), 0.036), ((1.090, -0.485), (1.078, -0.490), 0.012)]

        def przekroj(a, b, t):
            a, b = np.array(a), np.array(b)
            P = [(0.0, 0.55 * t), (0.10, 0.95 * t), (0.34, t), (0.42, 0.80 * t), (0.90, 0.55 * t), (1.0, 0.20 * t)]
            pk = [(g, *(a + (b - a) * u)) for u, g in P]
            return pk + [(-q[0], q[1], q[2]) for q in pk[::-1]]

        def ton(i, j):
            if i < 0:
                return MC
            if j == 11:
                return MJ
            if j == 5:
                return GJ
            return (MJ, MI, MC, GR, GJ)[j if j < 5 else 10 - j]
        for zn in (1, -1):
            L = np.diag([1.0, zn, 1.0])
            m.dodaj(loft([przekroj(*q) for q in ST], ton), kat=32, M=L)
            for bok in (1, -1):
                def na_licu(n, u, nad=0.004):                   # punkt na boku ramienia: stacja n (ułamkowa), u od lica
                    i = min(int(n), len(ST) - 2)
                    q = [np.array(ST[i][k]) * (1 - n + i) + np.array(ST[i + 1][k]) * (n - i) for k in range(3)]
                    y, z = q[0] + (q[1] - q[0]) * u
                    return (bok * (float(q[2]) * float(np.interp(u, [0.0, 0.10, 0.34, 0.42, 0.90, 1.0], [0.55, 0.95, 1.0, 0.80, 0.55, 0.20])) + nad), y, z)     # noqa: B023
                m.dodaj(rura([na_licu(n, 0.17) for n in (3.2, 3.8, 4.5, 5.1)], (0.008, 0.026, 0.024, 0.007), "E9FFF7", boki=4, os=(0, 0, 1), plaska=0.5), "Swiec_Blask", kat=30, M=L)
                r1, r2 = 0.120, 0.055
                gw = [((r1 if k % 2 == 0 else r2) * np.cos(0.35 + np.pi * k / 5), (r1 if k % 2 == 0 else r2) * np.sin(0.35 + np.pi * k / 5)) for k in range(10)]
                sx, sy, sz = na_licu(1.9, 0.56, 0.0)
                m.dodaj(soczewka([(sz + a, sy + b_) for a, b_ in gw], 0.055, "8CFFD2", h2=0.05), "Swiec_Gwiazdy", kat=8,
                        M=L @ np.array([[0, 0, 1.0], [0, 1.0, 0], [1.0, 0, 0]]), t=(sx, 0, 0))
            m.dodaj(obrot([(0.07, 0.205), (0.150, 0.210), (0.190, 0.245), (0.190, 0.285), (0.150, 0.325), (0.07, 0.330)],
                          lambda i, j: "FFB6A0" if i in (2, 3) and j in (6, 7, 8) else "D95F58" if i in (0, 4) else "FF8571", segm=12), kat=40, M=L, t=(0, 0, 0.015))
        m.dodaj(obrot([(0.098 if n % 2 else 0.110, y_) for n, y_ in enumerate(np.linspace(-0.23, 0.23, 9))], lambda i, j: (MI, MJ)[(i // 2) % 2] if i >= 0 else MI, segm=10), kat=30)
        # planety: środek i promień orbity bez zmian (_efekty.json: promień 0,21, kąty 35° i 215°)
        kula = lambda r, segm: [(r * np.sin(a), -r * np.cos(a)) for a in np.linspace(0.12, np.pi - 0.12, segm)]         # noqa: E731
        p1, p2 = (0.172, -0.1205, 0.31), (-0.172, 0.1205, 0.31)
        m.dodaj(obrot(kula(0.058, 7), lambda i, j: ("BC4C54", "FF8571", "FF8571", "FFB6A0")[min(3, max(0, i) // 2)], segm=10), "Orbita_1", kat=60, t=p1)
        k = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        m.dodaj(petla([(0.09 * np.cos(q), 0.03 * np.cos(q), 0.09 * np.sin(q)) for q in k], 0.016, ("FFF0D2",), 4), "Orbita_1", kat=50, t=p1)
        m.dodaj(obrot(kula(0.042, 6), MI, segm=8), "Orbita_2", kat=60, t=p2)
        z = CIECIWA["z"]
        g, d = (0.0, CIECIWA["y"], z), (0.0, -CIECIWA["y"], z)
        m.dodaj(rura([d, (0, 0, z), g], CIECIWA["promien"], CIECIWA["kolor"], boki=6), "Cieciwa", kat=60)
        m.puste = {"Cieciwa_Dol": d, "Cieciwa_Gora": g, "Cieciwa_Srodek": (0.0, 0.0, z)}
        return m


CIECIWA = {"y": 0.965, "z": -0.405, "promien": 0.028, "kolor": "F2FFFA"}


# =========================================================================== KOSTUR SPIRALNY (startowa broń Maga)
if bpy is None:
    @bron(KOSTUR)
    def kostur_spiralny():
        """Ikona: gruby sękaty kij, u góry skręca na zewnątrz i zwija się w dużą, prawie kwadratową spiralę z kulką w
        środku; pod spiralą gałązka z jednym zielonym listkiem."""
        m = Model(KOSTUR)
        D, DJ, DC, CIECIE, RYSA = "8F5730", "B57B45", "6A3E22", "D9A768", "4E2C18"
        n = 10
        drewno = lambda i, j: CIECIE if i == -1 else (DJ if j in (6, 7, 8) else DC if j in (1, 2, 3) else D)          # noqa: E731
        P, r = (np.array(q, float) for q in KIJ)
        os_ = np.array([0.0, 0.0, 1.0])
        m.dodaj(rura(P, r, drewno, boki=n, os=os_, faza=0.12), kat=30)
        # koniec spirali: ciosana kulka
        kula = [(np.sin(q), -np.cos(q)) for q in np.linspace(0.25, np.pi - 0.25, 6)]
        m.dodaj(obrot([(0.215 * q, 0.215 * h) for q, h in kula], lambda i, j: DJ if i >= 2 else D, segm=9), kat=25, t=P[-1] + (0.03, 0.02, 0))

        def na_korze(u, kat, nad):                              # punkt na korze: u = ułamkowy numer punktu kija, kat od +Z ku lewej stronie biegu
            i = min(int(u), len(P) - 2)
            q, t = P[i] + (P[i + 1] - P[i]) * (u - i), _norm(P[min(i + 2, len(P) - 1)] - P[max(i - 1, 0)])
            w = np.cross(t, os_)
            return q + (os_ * math.cos(kat) + _norm(w) * math.sin(kat)) * (r[i] + (r[i + 1] - r[i]) * (u - i) + nad)
        # rysy kory: ciemne, spłaszczone kreski po obu szerokich stronach, jak na ikonie
        for u0, u1, k0, k1 in RYSY:
            for strona in (1, -1):
                k = np.linspace(0, 1, 6)
                pk = [na_korze(u0 + (u1 - u0) * q, (k0 + (k1 - k0) * q) if strona > 0 else math.pi - (k0 + (k1 - k0) * q), -0.012) for q in k]
                m.dodaj(rura(pk, (0.006, 0.024, 0.030, 0.028, 0.020, 0.006), RYSA, boki=4), kat=20)
        # sęki: krótkie pniaki z jasnym ścięciem
        for u, k0, dl, gr in SEKI:
            q, z = na_korze(u, k0, -0.10), na_korze(u, k0, dl)
            m.dodaj(rura([q, q + (z - q) * 0.62, z + (0, 0.03, 0)], (gr * 1.5, gr * 1.05, gr * 0.9), lambda i, j: CIECIE if i == 2 else (DJ if j in (1, 2) else D), boki=7), kat=30)
        # gałązka z jednym listkiem
        g = np.array(GALAZKA, float)
        m.dodaj(rura(g, (0.120, 0.085, 0.062, 0.045), lambda i, j: DJ if j in (1, 2) else D, boki=6), kat=30)
        kier = _norm(g[-1] - g[-2] + (0.03, 0.12, 0.0))
        m.dodaj(lisc(0.56, 0.36, ("7AD85A", "4FB548"), 0.055), kat=20, M=ustaw(kier, LICO_LISCIA), t=g[-1] - kier * 0.03)
        m.dodaj(rura([g[-1] - kier * 0.03 + (ustaw(kier, LICO_LISCIA) @ np.array([0, y, 0.10 * 0.56 * (y / 0.56) ** 2 + h])) for y, h in ((0.02, 0.045), (0.24, 0.062), (0.44, 0.045))],
                     (0.014, 0.018, 0.006), "2C7431", boki=4), kat=20)
        return m


# oś kija (x, y, z) i promienie; −X = na zewnątrz, od głowy kota; pięść w (0, 0, 0)
KIJ = ([(0.08, -1.22, 0), (0.05, -1.05, 0), (-0.05, -0.78, 0.02), (0.05, -0.50, 0), (0.0, -0.22, 0), (0.0, 0.05, 0), (0.0, 0.28, 0), (0.03, 0.52, 0.01), (-0.08, 0.80, -0.01),
        (-0.08, 1.05, 0), (-0.18, 1.29, 0), (-0.38, 1.43, 0), (-0.68, 1.46, 0), (-0.98, 1.50, 0), (-1.21, 1.63, 0), (-1.32, 1.89, 0), (-1.31, 2.18, 0), (-1.22, 2.46, 0),
        (-1.02, 2.64, 0), (-0.74, 2.70, 0), (-0.50, 2.61, 0), (-0.38, 2.40, 0), (-0.38, 2.15, 0), (-0.49, 1.98, 0), (-0.68, 1.94, 0), (-0.83, 2.05, 0), (-0.83, 2.21, 0)],
       [0.130, 0.170, 0.195, 0.205, 0.180, 0.172, 0.178, 0.225, 0.220, 0.240, 0.250, 0.250, 0.240, 0.250, 0.262, 0.255, 0.245, 0.255, 0.255, 0.245, 0.235, 0.222, 0.208, 0.195, 0.182, 0.175, 0.170])
RYSY = ((1.2, 3.4, 0.5, -0.3), (2.2, 4.0, -0.7, -0.5), (6.6, 9.2, 0.2, 0.6), (7.4, 9.8, -0.6, -0.2), (10.4, 13.2, 0.3, 0.1), (11.2, 14.4, -0.6, -0.5), (15.2, 17.6, 0.1, 0.5),
        (18.2, 20.8, -0.2, 0.3), (17.4, 19.4, 0.7, 0.6), (21.4, 23.8, 0.2, -0.2))
SEKI = ((8.3, 1.2, 0.09, 0.075), (2.6, -1.3, 0.07, 0.06), (15.6, -1.5, 0.07, 0.085))
GALAZKA = ((-0.16, 1.36, 0.0), (-0.10, 1.60, 0.02), (-0.06, 1.74, 0.01), (-0.05, 1.84, -0.02))
LICO_LISCIA = (-0.75, 0.0, 0.66)


def buduj(ids):
    J.buduj([i for i in ids if i in J.BRONIE])
    for i in ids:
        p = os.path.join(J.WYNIK, i + "_efekty.json")
        if i in LUKI and os.path.isfile(p):                    # cięciwa nowego łuku: końce, środek, grubość, kolor
            with open(p, encoding="utf-8") as f:
                e = json.load(f)
            y, z = CIECIWA["y"], CIECIWA["z"]
            q = {"Cieciwa_Gora": [0.0, y, z], "Cieciwa_Dol": [0.0, -y, z], "Cieciwa_Srodek": [0.0, 0.0, z]}
            e["cieciwa"].update(punkty=q, promien=CIECIWA["promien"], kolor=CIECIWA["kolor"])
            for n, v in q.items():
                e["zaczepy"][n]["pos"] = v
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                json.dump(e, f, ensure_ascii=False, indent=1)


# =========================================================================== pomiar
def _ujecia_kostura():
    """Kadr szerszy niż dla łuku i przesunięty ku broni: kostur ma ok. 4 studa, spirala wystaje w prawo od kota."""
    k = _norm((-0.5, 0.2, 1.0)) * 12 + np.array([-0.55, 1.95, 0.15])
    return [(nz, kl, f, kamera_walki(kam, 6.6, (-0.55, 2.05, 0.75)) if kam else kamera_walki(tuple(k), 5.8, (-0.55, 1.95, 0.15))) for nz, kl, f, kam in KLATKI_KOSTURA]


def _kamera_przodu(bok):
    """Kot od przodu, trochę z boku łapy z bronią (bok = +1 lewa, −1 prawa): jak kadr spoczynku na planszy pilota."""
    k = _norm((bok * 0.5, 0.2, 1.0)) * 12
    return kamera_walki(tuple(k + np.array([0.0, 1.95, 0.15])))


def _maski(i):
    return {w: J.maska_glb(g, os.path.join(J.TMP, "maski", w, i + ".glb")) for w, g in (("dzis", dzis_glb(i)), ("nowa", J.nowa_glb(i)))}


def _zapis(klucz, co):
    p = json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}
    p[klucz] = co
    with open(POMIAR, "w", encoding="utf-8", newline="\n") as f:
        json.dump(p, f, ensure_ascii=False, indent=1)
    return p


def _bramki(i, ex):
    """bronie_v3_kontrola: dziś (dzisiejszy chwyt) i nowa (chwyt z reguły) → (dziś, nowa, niezdane)."""
    from swiat.postacie import bronie_v3_kontrola as K
    d, q = K.mierz([(wpis(i), dzis_glb(i)), (wpis(i, True), J.nowa_glb(i))], ex)
    zle = []
    for r in J.RASY:
        a, b = d["rasy"][r], q["rasy"][r]
        zle += ["%s/%s %.3f→%.3f" % (p, r, a[p], b[p]) for p in ("glowa", "tulow", "zbroja") if b[p] > a[p] + 0.03 + 1e-9]
        if b["ziemia"] < min(0.0, a["ziemia"]) - 0.03:
            zle.append("ziemia/%s %.3f→%.3f" % (r, a["ziemia"], b["ziemia"]))
        if b["luz"] > max(K.LUZ_ZERO, a["luz"]):
            zle.append("luz/%s %.3f" % (r, b["luz"]))
    if not 1500 <= q["trojkaty"] <= 4000:
        zle.append("trójkąty %d" % q["trojkaty"])
    if q["otwarte"]:
        zle.append("otwarte krawędzie %d" % q["otwarte"])
    bez = lambda x: {k: v for k, v in x.items() if k != "rasy"}                                                    # noqa: E731
    print(i, "dziś", bez(d), "\n", " " * len(i), "nowa", bez(q), "|", "; ".join(zle) or "OK", flush=True)
    return bez(d), bez(q), zle


def pomiar_luku(ex, i="unique_kosmokot"):
    d, q, zle = _bramki(i, ex)
    m = _maski(i)
    twarz = [x[0][4] for x in ex.map(J._szybkie, [("czlowiek", wpis(i), [m["dzis"]]), ("czlowiek", wpis(i, True), [m["nowa"]])])]
    w = regula([REGULA], ex, luki=(i,), nowe=(i,), propozycja=True)
    for g in ("glowa", "tulow", "nogi_ogon", "zbroja"):
        for co in ("luk", "cieciwa"):
            a, b = w[i, "dziś"][co + "/" + g], w[i, "reguła"][co + "/" + g]
            if b[0] > a[0] + 0.03 + 1e-9:
                zle.append("%s/%s %.3f→%.3f (%s)" % (co, g, a[0], b[0], b[1]))
    uj = [(nz, kl, f, kamera_walki(kam)) for nz, kl, f, kam, _k in KLATKI] + [("przód", "idle_luk", 0, _kamera_przodu(1))]
    px = {}
    for r in J.RASY:
        gr = [dict(klucz="m" + n, id=i, glb=m[n], kot=wpis(i, n == "nowa")["kot"], cc=cieciwa(i, n == "nowa"), ujecia=uj, maska=True) for n in m]
        pl = renderuj(r, gr, 420, 8)
        px[r] = {n: {u[0]: J._magenta(pl["m" + n, u[0]]) for u in uj} for n in m}
    sr = {n: {u[0]: round(float(np.mean([px[r][n][u[0]] for r in J.RASY]))) for u in uj} for n in m}
    at = {n: round(float(np.mean([sr[n][k] for k in ("sięga", "pełny naciąg", "puszczenie")]))) for n in m}
    for r in J.RASY:
        a, b = (np.mean([px[r][n][k] for k in ("sięga", "pełny naciąg", "puszczenie")]) for n in ("dzis", "nowa"))
        if b < 1.35 * a:
            zle.append("atak/%s %+.0f%%" % (r, 100 * (b / a - 1)))
    ce = {n: cieciwa(i, n == "nowa") for n in ("dzis", "nowa")}
    out = {"piksele": sr, "atak": [at["dzis"], at["nowa"]], "piksele_rasy": px, "twarz_zaslonieta_proc": twarz, "kontrola": {"dzis": d, "nowa": q},
           "wejscia": {n: {k: list(v) for k, v in w[i, n].items()} for n in ("dziś", "reguła", "klip")}, "trzymanie": {"dziś": miary(i, wpis(i)["kot"], ce["dzis"]),
           "reguła": miary(i, CHWYT_LUKU, ce["nowa"]), "klip": miary(i, CHWYT_LUKU, ce["nowa"], Kot.dla("czlowiek", True))}, "cieciwa": ce, "chwyt": CHWYT_LUKU, "niezdane": zle}
    _zapis(i, out)
    print("piksele", sr, "atak %d→%d (%+.0f%%)" % (*out["atak"], 100 * (at["nowa"] / at["dzis"] - 1)), "twarz", twarz, "|", "; ".join(zle) or "WARUNEK SPEŁNIONY", flush=True)


def reguly_siedmiu(ex):
    """Reguła na dzisiejszych modelach siedmiu łuków (i nowym Półksiężycu): wejścia, kąty → pomiar_luki.json."""
    w = regula([REGULA], ex, propozycja=True)
    out = {}
    for i in LUKI:
        out[i] = {n: {"wejscia": {k: list(v) for k, v in w[i, n].items()}, "trzymanie": miary(i, k, cieciwa(i), Kot.dla("czlowiek", pr))}
                  for n, k, pr in (("dziś", J.wpis(i)["kot"], False), ("reguła", CHWYT_LUKU, False), ("klip", CHWYT_LUKU, True))}
        gorzej = ["%s %.3f→%.3f" % (k, w[i, "dziś"][k][0], v[0]) for k, v in w[i, "reguła"].items() if k != "ziemia" and v[0] > w[i, "dziś"][k][0] + 0.03]
        out[i]["gorzej_niz_dzis"] = gorzej
        print(i, "gorzej niż dziś o ponad 0,03:", gorzej or "nic", flush=True)
    _zapis("regula", out)


def pomiar_kostura(ex):
    i = KOSTUR
    d, q, zle = _bramki(i, ex)
    m = _maski(i)
    twarz = [x[4] for x in list(ex.map(J._szybkie, [("czlowiek", wpis(i), [m["dzis"], m["nowa"]])]))[0]]
    uj = _ujecia_kostura()
    px, stara = {}, {}
    for r in J.RASY:
        pl = renderuj(r, [dict(klucz="m" + n, id=i, glb=m[n], kot=wpis(i)["kot"], klasa="mag", ujecia=uj, maska=True) for n in m], 420, 8)
        px[r] = {n: [J._magenta(pl["m" + n, u[0]]) for u in uj] for n in m}
        pl = J.renderuj(r, [("mk_%s_%d" % (n, k), i, m[n], *f) for n in m for k, f in enumerate(J.FAZY)])
        stara[r] = {n: [J._magenta(pl["mk_%s_%d" % (n, k)]) for k in range(4)] for n in m}
        a, b = np.mean(px[r]["dzis"][1:]), np.mean(px[r]["nowa"][1:])
        if b < 1.35 * a:
            zle.append("atak/%s %+.0f%%" % (r, 100 * (b / a - 1)))
        if px[r]["nowa"][0] < px[r]["dzis"][0]:
            zle.append("spoczynek/%s %d→%d" % (r, px[r]["dzis"][0], px[r]["nowa"][0]))
    sr = lambda T, n, od, do: round(float(np.mean([T[r][n][od:do] for r in J.RASY])))                               # noqa: E731
    out = {"piksele_rasy": px, "spoczynek": [sr(px, n, 0, 1) for n in m], "atak": [sr(px, n, 1, 5) for n in m], "kadry_pilota": {"spoczynek": [sr(stara, n, 0, 1) for n in m],
           "atak": [sr(stara, n, 1, 4) for n in m]}, "twarz_zaslonieta_proc": twarz, "kontrola": {"dzis": d, "nowa": q}, "niezdane": zle}
    _zapis(i, out)
    print({k: out[k] for k in ("spoczynek", "atak", "kadry_pilota", "twarz_zaslonieta_proc")}, "|", "; ".join(zle) or "WARUNEK SPEŁNIONY", flush=True)


# =========================================================================== plansze
def _podpis(d, xy, t, r=17, kolor=(60, 30, 100)):
    from swiat.postacie import bronie_v3_plansza as PL
    d.text(xy, t, font=PL.czcionka(r), fill=kolor)


def plansza_luku(i="unique_kosmokot", rasa="czlowiek", S=400, probki=32):
    """Wiersze: spoczynek, chód, sięga, pełny naciąg, puszczenie; kolumny: dziś i NOWY z kamery walki, dziś i NOWY zbliżenie
    na łapę. Pod spodem spoczynek od przodu: dziś, nowy chwyt, nowy chwyt z propozycją klipu, chód z propozycją."""
    from PIL import Image, ImageDraw
    uj = [x for nz, kl, f, kam, kier in KLATKI for x in ((nz + " w", kl, f, kamera_walki(kam)), (nz + " z", kl, f, kamera_lapy(kier)))]
    przod = ("przód", "idle_luk", 0, _kamera_przodu(1))
    gr = [dict(klucz="p" + n, id=i, glb=g, kot=wpis(i, n == "n")["kot"], cc=cieciwa(i, n == "n"), ujecia=uj + [przod]) for n, g in (("d", dzis_glb(i)), ("n", J.nowa_glb(i)))]
    import copy
    K = Kot.dla(rasa, True)
    kl = []
    for k in K.p.klipy:
        if k.nazwa in ("idle_luk", "chod_luk"):
            k = copy.deepcopy(k)
            k.nazwa = "prop:" + k.nazwa
            kl.append(k)
    gr.append(dict(klucz="pk", id=i, glb=J.nowa_glb(i), kot=CHWYT_LUKU, cc=cieciwa(i, True), K=K, klipy=kl, przedrostek="prop:",
                   ujecia=[przod, ("przód chód", "chod_luk", 5, _kamera_przodu(1))]))
    r = renderuj(rasa, gr, 640, probki)
    m = (json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}).get(i)
    im = Image.new("RGB", (4 * S, 66 + 6 * (S + 28) + 26), "white")
    d = ImageDraw.Draw(im)
    op = "%s: trzymanie łuku" % wpis(i)["nazwa"]
    if m:
        op += "   piksele w ataku %d → %d (%+.0f%%)" % (*m["atak"], 100 * (m["atak"][1] / m["atak"][0] - 1))
    _podpis(d, (8, 6), op, 21, (40, 20, 90))
    for x, n in enumerate(("dziś: kamera walki", "NOWY: kamera walki", "dziś: łapa z bliska", "NOWY: łapa z bliska")):
        _podpis(d, (x * S + 8, 36), n, 21, (40, 20, 90))
    y = 66
    for nz, *_ in KLATKI:
        op = nz
        if m:
            a, b = m["trzymanie"]["dziś"][nz], m["trzymanie"]["reguła"][nz]
            op += "   odchylenie łuku od pionu %.0f° → %.0f°, lico od celu %.0f° → %.0f°, piksele %d → %d" % (a["pion"], b["pion"], a["lico_od_celu"], b["lico_od_celu"], m["piksele"]["dzis"][nz], m["piksele"]["nowa"][nz])
        _podpis(d, (8, y + 3), op)
        for x, k in enumerate((("pd", nz + " w"), ("pn", nz + " w"), ("pd", nz + " z"), ("pn", nz + " z"))):
            im.paste(Image.open(r[k]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), (x * S, y + 26))
        y += S + 28
    _podpis(d, (8, y + 3), "dodatkowo: spoczynek od przodu, na końcu PROPOZYCJA zmiany pozy w klipie (wymaga zgody, nic nie zmienione)")
    for x, (k, n) in enumerate(((("pd", "przód"), "dziś"), (("pn", "przód"), "nowy chwyt i model"), (("pk", "przód"), "propozycja klipu: spoczynek"), (("pk", "przód chód"), "propozycja klipu: chód"))):
        im.paste(Image.open(r[k]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), (x * S, y + 26))
        _podpis(d, (x * S + 8, y + S + 26), n)
    im.save(os.path.join(J.WYNIK, "luk_trzymanie.jpg"), quality=90)
    print(os.path.join(J.WYNIK, "luk_trzymanie.jpg"), flush=True)


def plansza_siedmiu(rasa="czlowiek", S=300, probki=16):
    """Reguła na DZISIEJSZYCH modelach siedmiu łuków: pełny naciąg atak_luk i strzal_luk z kamery walki, dziś i z regułą."""
    from PIL import Image, ImageDraw
    kam = kamera_walki(KLATKI[3][3])
    uj = [("atak", "atak_luk", 17, kam), ("strzal", "strzal_luk", 22, kam)]
    r = renderuj(rasa, [dict(klucz="s%s_%s" % (n, i), id=i, glb=dzis_glb(i), kot=wpis(i, n == "n")["kot"], cc=cieciwa(i), ujecia=uj) for i in LUKI for n in "dn"], 420, probki)
    c = (json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}).get("regula", {})
    im = Image.new("RGB", (len(LUKI) * S, 58 + 4 * (S + 24)), "white")
    d = ImageDraw.Draw(im)
    _podpis(d, (8, 4), "Jedna reguła chwytu na dzisiejszych modelach siedmiu łuków, kamera walki, pełny naciąg", 21, (40, 20, 90))
    for x, i in enumerate(LUKI):
        t = c.get(i)
        _podpis(d, (x * S + 6, 32), i + ("  pion %.0f° → %.0f°" % tuple(t[n]["trzymanie"]["pełny naciąg"]["pion"] for n in ("dziś", "reguła")) if t else ""), 15)
        for y, (n, k, op) in enumerate((("d", "atak", "dziś, atak_luk"), ("n", "atak", "reguła, atak_luk"), ("d", "strzal", "dziś, strzal_luk"), ("n", "strzal", "reguła, strzal_luk"))):
            _podpis(d, (x * S + 6, 56 + y * (S + 24)), op, 15)
            im.paste(Image.open(r["s%s_%s" % (n, i), k]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), (x * S, 58 + 20 + y * (S + 24)))
    im.save(os.path.join(J.WYNIK, "luk_regula_siedem.jpg"), quality=88)
    print(os.path.join(J.WYNIK, "luk_regula_siedem.jpg"), flush=True)


def plansza_kostura(rasa="czlowiek", S=380, probki=32):
    """Układ pilot.jpg: ikona | dziś spoczynek | NOWA spoczynek | dziś atak | NOWA atak | telefon dziś i NOWA. Atak z kamery walki."""
    from PIL import Image, ImageDraw
    i = KOSTUR
    uj = _ujecia_kostura()
    r = renderuj(rasa, [dict(klucz="k" + n, id=i, glb=g, kot=wpis(i)["kot"], klasa="mag", ujecia=uj) for n, g in (("d", dzis_glb(i)), ("n", J.nowa_glb(i)))], 760, probki)
    m = (json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}).get(i)
    TEL = {"spoczynek": 135, "uderzenie": 163, "zamach": 163}
    im = Image.new("RGB", (5 * S + 2 * 175, 34 + 2 * (S + 30)), "white")
    d = ImageDraw.Draw(im)
    for x, n in enumerate(("ikona", "dziś: spoczynek", "NOWA: spoczynek", "dziś: atak, kamera walki", "NOWA: atak, kamera walki")):
        _podpis(d, (x * S + 8, 4), n, 21, (40, 20, 90))
    for x, n in enumerate(("telefon: dziś", "telefon: NOWA")):
        _podpis(d, (5 * S + 6 + 175 * x, 4), n, 21, (40, 20, 90))
    op = "%s (%s)" % (wpis(i)["nazwa"], i)
    if m:
        op += "   piksele: spoczynek %d → %d, atak %d → %d (%+.0f%%)   %s" % (*m["spoczynek"], *m["atak"], 100 * (m["atak"][1] / m["atak"][0] - 1),
                                                                            "warunek spełniony" if not m["niezdane"] else "NIE: " + "; ".join(m["niezdane"])[:120])
    _podpis(d, (6, 34), op)
    o = Image.open(os.path.join(REPO, wpis(i)["ikona"])).convert("RGBA")
    o.thumbnail((S - 16, S - 16), Image.LANCZOS)
    im.paste(o, ((S - o.width) // 2, 62 + (S - o.height) // 2), o)
    for x, k in enumerate((("kd", "spoczynek"), ("kn", "spoczynek"), ("kd", "uderzenie"), ("kn", "uderzenie"))):
        im.paste(Image.open(r[k]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), ((x + 1) * S, 62))
    g = 34 + S + 30
    _podpis(d, (S + 6, g), "zamach i powrót z kamery walki")
    for x, k in enumerate((("kd", "zamach"), ("kn", "zamach"), ("kd", "powrót"), ("kn", "powrót"))):
        im.paste(Image.open(r[k]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), ((x + 1) * S, g + 28))
    for x, w in enumerate("dn"):
        yy = 68
        for q in ("spoczynek", "uderzenie", "zamach"):
            im.paste(Image.open(r["k" + w, q]).convert("RGB").resize((TEL[q], TEL[q]), Image.LANCZOS), (5 * S + 6 + 175 * x, yy))
            yy += TEL[q] + 8
    im.save(os.path.join(J.WYNIK, "kostur_proba.jpg"), quality=90)
    print(os.path.join(J.WYNIK, "kostur_proba.jpg"), flush=True)


# =========================================================================== Blender
def _blender_main():
    sys.path.insert(0, TU)
    sys.path.insert(0, os.path.join(TU, "biblioteka"))
    from mathutils import Matrix, Vector
    import koty_ras_v3_blender as KB
    BP, G, C3 = KB.BP, KB.G, KB.BP.C3
    with open(sys.argv[sys.argv.index("--opis") + 1], encoding="utf-8") as f:
        opis = json.load(f)
    with open(opis["cialo"], encoding="utf-8") as f:
        dane = json.load(f)
    BP.nowa_scena(30)
    KB.cien(dane)

    def mat(kolor, swieci, maska):
        if maska:
            kolor, swieci = "FF00FF", True
        n = "Dod_%s_%d" % (kolor, swieci)
        if n in bpy.data.materials:
            return bpy.data.materials[n]
        m = BP.material_prosty(n, kolor, 0.6)
        m.name = n
        if swieci:
            b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Color"].default_value = (*BP.lin(kolor), 1.0)
            b.inputs["Emission Strength"].default_value = 1.0 if maska else 0.55
        return m

    def bryla(d, maska):
        t = d["typ"]
        if t == "blok":
            bpy.ops.mesh.primitive_cube_add(size=1.0)
        elif t == "walec":
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.5, depth=1.0)
        else:
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.5, radius2=0.0, depth=1.0)
        ob = bpy.context.view_layer.objects.active
        X, Y, Z = (Vector(v) for v in d["osie"])
        sx, sy, sz = d["s"]
        R = Matrix((X * sx, Y * sy, Z * sz) if t == "blok" else (X * sx, Z * sz, Y * sy)).transposed()
        ob.matrix_world = Matrix.Translation(C3 @ Vector(d["c"])) @ (C3 @ R).to_4x4()
        ob.data.materials.append(mat(d["kolor"], bool(d.get("swieci")), maska))
        return ob
    for k in opis["grupy"]:
        m, _z = G._zloz_kota(k)
        for o in list(m["render"]):
            bpy.data.objects.remove(o)
        m["render"] = KB.nowe_cialo(m, k, dane, opis["tekstura"])
        przed = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=k["glb"])
        bpy.context.view_layer.update()
        siatki = []
        for o in [o for o in bpy.data.objects if o not in przed]:
            if o.type == "MESH" and not (k["bez_cieciwy"] and o.name.split(".")[0] == "Cieciwa"):
                siatki.append((o, o.matrix_world.copy()))
        for o, _mw in siatki:
            o.parent = None
        for o in [o for o in bpy.data.objects if o not in przed and all(o is not s[0] for s in siatki)]:
            bpy.data.objects.remove(o)
        M = Matrix.Translation(C3 @ Vector(k["t0"])) @ (C3 @ Matrix(k["R0"]) @ C3.transposed()).to_4x4()
        for o, mw in siatki:
            if k["maska"]:
                o.data.materials.clear()
                o.data.materials.append(mat("FF00FF", True, True))
                for q in o.data.polygons:
                    q.material_index = 0
            o.matrix_world = M @ mw
            bpy.context.view_layer.update()
            BP.przypnij(o, m["arm"], k["kosc"])
            o.matrix_parent_inverse = Matrix.Identity(4)
        sc = bpy.context.scene
        BP.przygotuj_render(sc, int(k["probki"]))
        sc.view_settings.exposure = 0.0
        BP.dodaj_obrys(m["render"], 0.026)
        for mt in bpy.data.materials:
            if mt.name.startswith("_Obrys"):
                mt.use_backface_culling_shadow = True
        for ob in m["render"]:
            for mod in ob.modifiers:
                if mod.type == "SOLIDIFY":
                    mod.use_even_offset = False
                    if "obrys" in ob.vertex_groups:
                        mod.vertex_group, mod.thickness_vertex_group = "obrys", 0.0
        BP.podloze(24)
        c, dodane = C3 @ Vector(k["srodek"]), []
        cam = bpy.data.objects.new("_Kamera", bpy.data.cameras.new("_Kamera"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        for u in k["ujecia"]:
            for o in dodane:
                bpy.data.objects.remove(o)
            BP.ustaw_akcje(m["arm"], m["akcje"][u["klip"]])
            sc.frame_set(int(u["klatka"]))
            S = (C3 @ Matrix.Diagonal(Vector(u["skala"])) @ C3.transposed()).to_4x4()
            for o, mw in siatki:                                # w grze ugina się tylko siatka uchwytu (MeshPart Handle)
                glowna = not o.name.startswith(("Swiec_", "Orbita_"))
                o.matrix_basis = M @ (Matrix.Translation(c) @ S @ Matrix.Translation(-c) if glowna else Matrix.Identity(4)) @ mw
            dodane = [bryla(b, k["maska"]) for b in u["dodatki"]]
            poz, cel, fov = u["kamera"]
            poz, cel = C3 @ Vector(poz), C3 @ Vector(cel)
            cam.location, cam.rotation_euler = poz, (cel - poz).to_track_quat("-Z", "Y").to_euler()
            cam.data.sensor_fit, cam.data.angle = "HORIZONTAL", math.radians(fov)
            cam.data.clip_start, cam.data.clip_end = 0.05, 400.0
            bpy.context.view_layer.update()
            BP.renderuj(sc, u["wyj"], k["rozmiar"], fmt="PNG")
            KB.log("KOT", os.path.basename(u["wyj"]))


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    co = argv[0] if argv else "buduj"
    os.makedirs(J.TMP, exist_ok=True)
    if co == "buduj":
        buduj([a for a in argv[1:]] or ["unique_kosmokot", KOSTUR])
    elif co == "chwyt":
        chwyt_tabela()
    elif co == "regula":
        with R.Kolejka(), R._Pula() as ex:
            regula([[float(x) for x in a.split(",")] for a in argv[1:]] or [REGULA], ex)
    elif co == "pomiar":
        with R.Kolejka(), R._Pula() as ex:
            for a in argv[1:] or ["luk", "kostur", "siedem"]:
                {"luk": pomiar_luku, "kostur": pomiar_kostura, "siedem": reguly_siedmiu}[a](ex)
    elif co == "plansza":
        with R.Kolejka():
            for a in argv[1:] or ["luk", "kostur"]:
                {"luk": plansza_luku, "kostur": plansza_kostura, "siedem": plansza_siedmiu}[a]()


if __name__ == "__main__":
    if bpy is not None:
        _blender_main()
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.exit(main(sys.argv[1:]))
