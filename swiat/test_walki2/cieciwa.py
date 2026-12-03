# -*- coding: utf-8 -*-
"""CIĘCIWA ŁUKU W WALCE — wspólne liczby gry (zrodla/CieciwaLuku.luau) i planszy (testy/plansza_cieciwy.py).
Status: propozycja (3.12.2026, po uwadze Karola do filmu postawy łucznika: „broń nie ma fizyki… cięciwa się nie
napręża… kot trzyma łuk w jednej ręce, a nie w dwóch”).

Łuk nie ma cięciwy w siatce. Uchwyt łuku (Handle w ReplicatedStorage/BronieKlas) niesie zaczepy `Cieciwa_Gora`,
`Cieciwa_Dol` (końce łęczyska), `Cieciwa_Srodek` (punkt naciągu w spoczynku: cięciwa na wysokości chwytu) i ruchomy
`Cieciwa_Naciag` oraz dwa Beam: `Cieciwa_Gorna` (Gora → Naciag) i `Cieciwa_Dolna` (Naciag → Dol). W spoczynku Naciag
leży w Srodku — cięciwa jest prosta wszędzie, gdzie trafia klon uchwytu (przymierzalnia, świat, walka), bez kodu.
W walce moduł CieciwaLuku co klatkę obrazu przesuwa Naciag według klipu łuku:
  • od RAMPA klatek przed sięgnięciem do sięgnięcia cięciwa przychodzi do łapy (gładko),
  • od sięgnięcia do puszczenia Naciag jest w punkcie chwytu prawej łapy (zaczep RightGripAttachment) — V-ka,
    na cięciwie założona strzała (od łapy przez łuk),
  • po puszczeniu wraca do środka z drgnięciem: przesunięcie · e^(−TLUMIENIE·t) · cos(OMEGA·t) — przeskok na drugą
    stronę po ok. 2 klatkach, wygaszenie w ok. 8 klatkach.
Ramiona łuku przy pełnym naciągu uginają się: siatka łuku ściska się wzdłuż ramion o SCISK i pogłębia ku cięciwie
o GLEBIA (skala wokół środka siatki), zaczepy cięciwy skalują się z nią.

    python -B swiat/test_walki2/cieciwa.py            # klatki klipów, stan cięciwy co klatkę, cięciwy łuków gry
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

FPS = 30
# klatki klipów łuku Kota-Zwiadowcy (swiat/postacie/kot_zwiadowca.py, strzal_luk: czasy[2], czasy[3], czasy[5]) —
# TE SAME liczby są w zrodla/CieciwaLuku.luau (test_aktorow pilnuje zgodności)
KLATKI = {"atak_luk": {"siega": 8, "naciag": 12, "puszcza": 18},
          "strzal_luk": {"siega": 11, "naciag": 17, "puszcza": 27},
          # proca (kot_zwiadowca.strzal, prawa łapa trzyma procę, LEWA naciąga): celuje, naciąga, puszcza
          "atak_proca": {"siega": 7, "naciag": 11, "puszcza": 16},
          "strzal": {"siega": 10, "naciag": 16, "puszcza": 27}}
# łapa, która naciąga (zaczep chwytu kota): łuk w lewej → prawa naciąga; proca w prawej → lewa naciąga
LAPA = {"luk": "RightGripAttachment", "proca": "LeftGripAttachment"}
RAMPA = 3                 # klatek: cięciwa przychodzi do łapy przed sięgnięciem
TLUMIENIE = 25.0          # 1/s — drgnięcie po puszczeniu (przeskok ok. −19% po 2 klatkach)
OMEGA = 47.0              # rad/s — półokres ok. 2 klatki
SCISK = 0.05              # ugięcie przy pełnym naciągu: ułamek wysokości łuku (końce bliżej siebie)
GLEBIA = 0.15             # … i ułamek głębokości (końce ku cięciwie)
SZEROKOSC_MIN = 0.035     # studa — najcieńsza cięciwa (Beam), żeby nie migotała z daleka


def gladko(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def waga_naciagu(klip, f):
    """0 = cięciwa w spoczynku, 1 = w łapie; (waga, t po puszczeniu w s albo None)."""
    k = KLATKI.get(klip)
    if not k:
        return 0.0, None
    s, p = k["siega"], k["puszcza"]
    if f >= p:
        return 0.0, (f - p) / float(FPS)
    if f >= s:
        return 1.0, None
    return gladko((f - (s - RAMPA)) / float(RAMPA)), None


PRZESKOK = 0.4             # przeskok cięciwy przed spoczynek (ku majdanowi) słabszy — nie wchodzi w pięść na łuku


def drganie(t):
    """Mnożnik przesunięcia naciągu po puszczeniu (1 w chwili puszczenia; przeskok na drugą stronę × PRZESKOK)."""
    v = math.exp(-TLUMIENIE * t) * math.cos(OMEGA * t)
    return v * PRZESKOK if v < 0 else v


def skala_ugiecia(w):
    """Skala siatki łuku (x, y, z w układzie broni: ramiona +Y, głębokość Z) przy wadze naciągu w."""
    s = gladko(w)
    return (1.0, 1.0 - SCISK * s, 1.0 + GLEBIA * s)


# =========================================================================== cięciwy łuków gry
def cieciwa_broni(id_):
    """Cięciwa łuku gry w układzie broni ({gora, dol, srodek, promien, kolor, swieci}) albo None: łuk puli Lv 1–10
    (bronie_klas.CIECIWY), łuk gładki (wynik/bronie_gladkie/<id>_cieciwa.json z bronie_gladkie.cieciwa_osobno; gdy
    łuku jeszcze nie przebudowano — z opisu szablonu)."""
    from swiat.postacie import bronie_klas as BK
    if id_ in BK.BUDOWNICZE:
        c = BK.cieciwa(id_)
        return dict(c) if c else None
    from swiat.postacie import bronie_gladkie as BG
    c = BG.cieciwa(id_)
    if c is None and id_ in BG.BRONIE and BG.AKTORZY.get(id_, {}).get("chwyt") == "luk":
        c = BG.cieciwa_z_opisu(BG.BRONIE[id_]())
    return c


# chwyt broni w walce według rodzaju (= zbuduj.CHWYT_WALKI: proca od kowala trzymana jak proca startowa — tak liczone
# są klipy procy); inne rodzaje — chwyt z bronie_gladkie.korekta (rodzajowy albo własne pochylenie)
CHWYT_WALKI = {"proca": ("KosturAttachment", (-0.12, 0.03, 0.0), (-90.0, 0.0, 0.0))}


def korekta_walki(id_):
    """(zaczep kota, pos, rot) broni w walce."""
    from swiat.postacie import bronie_gladkie as BG
    ch = BG.AKTORZY[id_]["chwyt"]
    return CHWYT_WALKI[ch] if ch in CHWYT_WALKI else BG.korekta(id_)


# =========================================================================== geometria klatki (plansza, kontrola)
def _n(v):
    import numpy as np
    v = np.asarray(v, float)
    return v / max(1e-9, float(np.linalg.norm(v)))


def KW_fk(p, kl, f):
    """Ramki kości w klatce f klipu kl: {kość: (R, t)} (numpy)."""
    import numpy as np
    from swiat.postacie import kot_walka as KW
    return {k: (np.asarray(v[0]), np.asarray(v[1])) for k, v in KW.KM._fk(p, KW.KM._poza_klatki(p, kl, f)).items()}


def punkty_lapy(p, W, zaczep="RightGripAttachment"):
    """Punkt chwytu łapy (zaczep chwytu kota) w układzie modelu."""
    import numpy as np
    z = p.zaczepy[zaczep]
    R, t = W[z["kosc"]]
    return np.asarray(R) @ np.asarray(z["p"], float) + np.asarray(t)


def stan(p, rama_luku, cc, klip, f, pamiec=None, srodek_siatki=(0.0, 0.0, 0.0), rodzaj="luk"):
    """Cięciwa w klatce f klipu (jak CieciwaLuku.luau): {gora, dol, naciag, chwyt, przod, waga, strzala (środek, kier)
    albo None} w układzie modelu. rama_luku(W) → (R, t) łuku w modelu; cc = cieciwa_broni(id). pamiec — słownik:
    ostatnie przesunięcie naciągu (układ łuku) przed puszczeniem. srodek_siatki = środek skrzynki siatki łuku (układ
    broni): wokół niego skaluje się ugięcie (jak MeshPart.Size w grze)."""
    import numpy as np
    from swiat.postacie import kot_walka as KW
    KM = KW.KM
    kl = {k.nazwa: k for k in p.klipy}[klip]
    W = {k: (np.asarray(v[0]), np.asarray(v[1])) for k, v in KM._fk(p, KM._poza_klatki(p, kl, f)).items()}
    R, t = rama_luku(W)
    w, tp = waga_naciagu(klip, f)
    if pamiec is not None and w <= 0 and tp is None:
        pamiec.pop("d0", None)
    sr = np.asarray(cc["srodek"], float)
    lapa_l = R.T @ (punkty_lapy(p, W, LAPA[rodzaj]) - t)      # łapa w układzie broni
    if w > 0:
        nac_l = sr + (lapa_l - sr) * w
        if pamiec is not None and w >= 1:
            pamiec["d0"] = lapa_l - sr
    elif tp is not None and pamiec is not None and "d0" in pamiec:
        nac_l = sr + pamiec["d0"] * drganie(tp)
    else:
        nac_l = sr
    sk = np.asarray(skala_ugiecia(w) if rodzaj == "luk" else (1.0, 1.0, 1.0))
    c = np.asarray(srodek_siatki, float)
    g_l = c + (np.asarray(cc["gora"], float) - c) * sk
    d_l = c + (np.asarray(cc["dol"], float) - c) * sk
    M = lambda v: R @ v + t  # noqa: E731
    wyn = {"gora": M(g_l), "dol": M(d_l), "naciag": M(nac_l), "chwyt": M(np.zeros(3)), "przod": R @ np.array([0, 0, 1.0]),
           "waga": w, "strzala": None, "skala": [float(v) for v in sk], "kamyk": tp is None,
           "widly": (M(g_l) + M(d_l)) / 2}
    if w >= 1 and rodzaj == "luk":
        pocisk = M(np.array([0.0, 0.0, 0.5]))                  # aktorzy.punkt_luku: 0,5 studa przed chwytem
        wyn["strzala"] = (wyn["naciag"], _n(pocisk - wyn["naciag"]))
    return wyn


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for klip, k in KLATKI.items():
        n = k["puszcza"] + 10
        print(klip, k, " ".join("%d:%s" % (f, ("%.2f" % waga_naciagu(klip, f)[0]) if waga_naciagu(klip, f)[1] is None
                                            else "d%+.2f" % drganie(waga_naciagu(klip, f)[1])) for f in range(n)))
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import bronie_klas as BK
    luki = [i for i in BG.AKTORZY if BG.AKTORZY[i]["chwyt"] == "luk"] + [b[0] for b in BK.BRONIE if b[3] == "luk"]
    for i in luki:
        print(i, json.dumps(cieciwa_broni(i), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
