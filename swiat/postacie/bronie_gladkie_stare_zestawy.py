# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — STARE ZESTAWY (pilot 3 sztuk, Karol 18.12.2026: „wymodeluj też i zrób UI pozostałych broni”, wariant
„20 starych broni zestawów”). Status: propozycja — pilot do oceny Karola przed serią 20 sztuk.

Stare bronie zestawów (miecz Rycerza, łuk Zwiadowcy, kostur Kota-Maga…) miały kanciaste modele z klocków; nowe ikony są
w assets/processed/BronieStareZestawy/<id>.png (arkusz assets/raw/BronieStareZestawy/v1.png). Modele gładkie z ikon pod
TYMI SAMYMI id przedmiotów:
  rycerz_las_miecz     — Leafy Grove Sword: krótki szeroki stalowy miecz, jelec z dwóch zawiniętych dębowych gałązek
                         z listkami, zielone pnącze na klindze (obie strony), owijka skórzana ze szwem, głowica-żołądź
  zwiadowca_las_luk    — Grove Bow with Quiver: łuk z gałęzi (sęki z zielonym cięciem, listki na końcach, skórzana
                         owijka majdanu na krzyż, wiązania przy cięciwie) w LEWEJ łapie + KOŁCZAN na plecach: osobny GLB
                         zwiadowca_las_luk_kolczan.glb (inna kość niż łuk — UpperTorso, zaczep BodyBackAttachment, położenie
                         w zwiadowca_las_luk_kolczan.json), zielona tuba, skórzane opaski, obręcz, pas, strzały z lotkami
  kot_mag_las_kostur   — Root Staff: skręcony kostur z korzenia — linia środkowa i grubość z ikony (szkielet maski),
                         hak u góry, sęk, dwa korzonki owinięte spiralą, listek; kryształ osobną siatką Swiec_krysztal
                         (Neon, bladożółty; <id>_efekty.json jak w swiat/efekty_broni/README.md)
Cięciwa łuku poza siatką (wynik/bronie_gladkie/<id>_cieciwa.json, punkty Cieciwa_Gora / _Dol / _Srodek — jak inne łuki).
Ciało kota jest po stronie +X broni: szerokie części (hak kostura) po −X.

    python -B swiat/postacie/bronie_gladkie_stare_zestawy.py wszystko [--tylko id1,id2] [--tmp <folder renderów>]
    python -B swiat/postacie/bronie_gladkie_stare_zestawy.py plansze --tmp <folder>    # same plansze z gotowych renderów

Ten sam plik działa też jako skrypt Blendera (gdy jest `bpy`): wiele siatek w jednym GLB (bronie_gladkie_unique_blender)
i kot z KILKOMA GLB na różnych kościach (łuk w lewej łapie + kołczan na plecach).
Wyniki: wynik/bronie_gladkie/<id>.glb, <id>_plansza.jpg, <id>_kontrola.json; zbiorcza wynik/_pilot_stare_bronie/plansza.jpg.
"""
import json
import math
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

try:                                     # w Blenderze ten plik jest skryptem budowy (dół pliku)
    import bpy  # noqa: F401
    W_BLENDERZE = True
except ImportError:
    W_BLENDERZE = False

WYNIK = os.path.join(TU, "wynik", "bronie_gladkie")
PILOT = os.path.join(TU, "wynik", "_pilot_stare_bronie")
FOLDER_IKON = os.path.join(REPO, "assets", "processed", "BronieStareZestawy")
ZAPAS = 0.05                             # wymagany odstęp od ciała (studa)


def _ik(id_):
    return os.path.join(FOLDER_IKON, id_).replace("\\", "/")


def _r(v, n=4):
    return round(float(v), n)


def _bg():
    from swiat.postacie import bronie_gladkie as bg
    return bg


def _bb():
    from swiat.postacie import bronie_gladkie_bagno as bb
    return bb


# =========================================================================== klocki wspólne (format bronie_gladkie_blender)
def _norm(v):
    d = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / d for c in v]


def _krzyz(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _gladka(punkty, gladz=4):
    """Krzywa Catmull-Rom przez punkty (3D) — gładkie gałązki i łęczysko."""
    P = [tuple(p) if len(p) == 3 else (p[0], p[1], 0.0) for p in punkty]
    g = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(gladz):
            t = k / float(gladz)
            g.append([0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                             + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in range(3)])
    g.append(list(P[-1]))
    return g


def _interp(lst, n):
    """Lista wartości rozciągnięta liniowo do n punktów."""
    if n == 1:
        return [lst[0]]
    out = []
    for i in range(n):
        u = i * (len(lst) - 1) / float(n - 1)
        k = min(int(u), len(lst) - 2)
        f = u - k
        out.append(lst[k] * (1 - f) + lst[k + 1] * f)
    return out


def _rura(nazwa, punkty, r, ton, tony=None, konce=("kopula", "kopula"), segm=10, szer=(0, 0, 1), b=None, n=2.0,
          bez=False, **kw):
    """Loft o przekroju elipsy wzdłuż łamanej; r (i b) liczba albo lista (jak punkty)."""
    rr = r if isinstance(r, list) else [r] * len(punkty)
    bb = (b if isinstance(b, list) else [b] * len(punkty)) if b is not None else rr
    c = {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p] for p in punkty], "a": [_r(v) for v in rr],
         "b": [_r(v) for v in bb], "n": n, "segm": segm, "szer": list(szer), "konce": list(konce), "ton": ton,
         "tony": list(tony or [])}
    if bez:
        c["bez_decymacji"] = True
    c.update(kw)
    return c


def _obrot(nazwa, profil, ton, srodek=(0, 0, 0), skala=(1, 1, 1), rot=(0, 0, 0), segm=20, tony=None, kropki=None,
           bez=False, **kw):
    c = {"typ": "obrot", "nazwa": nazwa, "profil": [[_r(a), _r(b)] for a, b in profil],
         "srodek": [_r(v) for v in srodek], "skala": list(skala), "rot": list(rot), "segm": segm, "ton": ton,
         "tony": list(tony or [])}
    if kropki:
        c["kropki"] = kropki
    if bez:
        c["bez_decymacji"] = True
    c.update(kw)
    return c


def _kula(nazwa, c, r, ton, skala=(1, 1, 1), tony=None, kropki=None, segm=16, **kw):
    prof = [[_r(math.sin(math.pi * i / 10.0)), _r(-math.cos(math.pi * i / 10.0))] for i in range(11)]
    prof[0][0], prof[-1][0] = 0.0, 0.0
    return _obrot(nazwa, prof, ton, srodek=c, skala=(r * skala[0], r * skala[1], r * skala[2]), segm=segm, tony=tony,
                  kropki=kropki, **kw)


def _lisc(nazwa, baza, kier, dl, szer, normalna, ton, ton_jasny, zgiecie=0.02, ogonek=0.035, **kw):
    """Płaski listek (loft o przekroju cienkiej elipsy): od nasady `baza` w kierunku `kier`, płaszczyzna liścia
    prostopadła do `normalna`; jaśniejsza strona +normalna, krótki ogonek wstecz, lekkie wygięcie (zgiecie)."""
    k = _norm(kier)
    nn = _norm(normalna)
    w = _norm(_krzyz(nn, k))
    prof = [0.18, 0.62, 0.92, 1.0, 0.9, 0.62, 0.22]
    pts, aa = [], []
    for i, f in enumerate(prof):
        t = i / float(len(prof) - 1)
        zg = zgiecie * math.sin(math.pi * t)
        pts.append([baza[j] + k[j] * dl * t + nn[j] * zg for j in range(3)])
        aa.append(max(0.006, f * szer / 2.0))
    cz = [_rura(nazwa, pts, aa, ton, tony=[{"ton": ton_jasny, "kat": [0, 180]}], konce=("kopula", "szpic"), segm=6,
                szer=w, b=[0.013] * len(pts), bez=True, **kw)]
    if ogonek:
        cz.append(_rura(nazwa + " ogonek", [[baza[j] - k[j] * ogonek for j in range(3)],
                                             [baza[j] - k[j] * ogonek * 0.5 for j in range(3)], list(baza)],
                        0.012, ton, konce=("kopula", "plaski"), segm=6, bez=True, **kw))
    return cz


def _ramka_osi(P):
    """Ramki (T, N, B) wzdłuż łamanej P (transport równoległy) — do spiral wokół krzywej osi."""
    T = []
    for i in range(len(P)):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]
        T.append(_norm([b[j] - a[j] for j in range(3)]))
    N = []
    n = [0.0, 0.0, 1.0]
    for t in T:
        d = sum(n[j] * t[j] for j in range(3))
        n = _norm([n[j] - d * t[j] for j in range(3)])
        N.append(n)
    B = [_norm(_krzyz(T[i], N[i])) for i in range(len(P))]
    return T, N, B


def _spirala(nazwa, os_pkt, promien, zwoje, faza, r_rurki, ton, tony=None, gestosc=10, wsun=True, **kw):
    """Rurka nawinięta spiralą na krzywą `os_pkt` (promień liczba albo lista); końce wsunięte w oś (wsun)."""
    P = _gladka(os_pkt, 3)
    R = promien if isinstance(promien, list) else [promien] * len(os_pkt)
    R = _interp(R, len(P))
    T, N, B = _ramka_osi(P)
    m = max(8, int(gestosc * abs(zwoje) * 2))
    pts = []
    for i in range(m + 1):
        u = i / float(m)
        j = min(int(u * (len(P) - 1)), len(P) - 2)
        f = u * (len(P) - 1) - j
        c = [P[j][q] * (1 - f) + P[j + 1][q] * f for q in range(3)]
        n = _norm([N[j][q] * (1 - f) + N[j + 1][q] * f for q in range(3)])
        b = _norm([B[j][q] * (1 - f) + B[j + 1][q] * f for q in range(3)])
        rr = R[j] * (1 - f) + R[j + 1] * f
        if wsun:
            rr *= min(1.0, 0.55 + 0.45 * min(u, 1 - u) / 0.06)
        a = 2 * math.pi * zwoje * u + faza
        pts.append([c[q] + rr * (math.cos(a) * n[q] + math.sin(a) * b[q]) for q in range(3)])
    return _rura(nazwa, pts, r_rurki, ton, tony=tony, konce=("kopula", "kopula"), segm=6, bez=True, **kw)


def _pasy(ton, ile, od=0.0, do=1.0, szer=0.32):
    krok = (do - od) / float(ile)
    return [{"ton": ton, "t": [_r(od + (k + 0.5 - szer / 2) * krok), _r(od + (k + 0.5 + szer / 2) * krok)]}
            for k in range(ile)]


def _skaluj(czesci, k):
    """Części opisu przeskalowane jednolicie o k (względem (0, 0, 0))."""
    for cz in czesci:
        if cz["typ"] == "loft":
            cz["punkty"] = [[_r(v * k) for v in p] for p in cz["punkty"]]
            for q in ("a", "b"):
                cz[q] = [_r(v * k) for v in cz[q]] if isinstance(cz[q], list) else _r(cz[q] * k)
        elif cz["typ"] == "obrot":
            cz["srodek"] = [_r(v * k) for v in cz.get("srodek", (0, 0, 0))]
            cz["skala"] = [_r(v * k, 5) for v in cz.get("skala", (1, 1, 1))]
        elif cz["typ"] == "kule":
            cz["kule"] = [[_r(v * k) for v in q] for q in cz["kule"]]
            cz["rozdz"] = _r(cz.get("rozdz", 0.03) * k)
            for kr in cz.get("kropki", []):
                if "p" in kr:
                    kr["p"] = [_r(v * k) for v in kr["p"]]
                    kr["r"] = _r(kr["r"] * k)
        for t in cz.get("tony", []):                     # zakresy współrzędnych w regułach tonów też w skali
            for q in ("x", "y"):
                if q in t:
                    t[q] = [_r(v * k) for v in t[q]]
    return czesci


def _sek(nazwa, p0, kier, dl, r, ton, ton_ciecia, ton_ciemny=None):
    """Krótki ścięty sęk z kija w punkcie p0 w kierunku kier; cięcie w kolorze ton_ciecia."""
    k = _norm(kier)
    pts = [list(p0), [p0[i] + k[i] * dl * 0.55 for i in range(3)], [p0[i] + k[i] * dl for i in range(3)]]
    tony = ([{"ton": ton_ciemny, "kat": [300, 60]}] if ton_ciemny else []) + [{"ton": ton_ciecia, "koniec": True,
                                                                              "t": [0.6, 1.0]}]
    return _rura(nazwa, pts, [r * 1.2, r, r * 0.92], ton, tony=tony, konce=("kopula", "plaski"), segm=10,
                 szer=(0, 0, 1) if abs(k[2]) < 0.9 else (1, 0, 0))


# =========================================================================== 1. Leafy Grove Sword (Wojownik)
# Jelec ikony (ramiona 0,9) wchodzi w głowę kota przy każdym pochyleniu: szukano siatką na przybliżonej chmurze
# (pochylenie × kształt jelca, 18.12.2026). Wybrane: lekko węższy jelec, niższe ślimaki, żołądź 0,9 — spoczynek,
# chód i atak ≥ +0,07; cięcie i blok (umiejętności) zostają ok. −0,04 przy głowie (inne miecze klasy: 0…+0,04).
JELEC = {-1.0: 0.85, 1.0: 0.75}          # szerokość ramion jelca (−X / +X) względem ikony; +X = strona głowy kota
ZAWIJAS = 0.85                           # wysokość ślimaków jelca nad nasadą klingi
LISC_GORA = (0.55, 1.0)                  # kierunek górnych liści jelca (na zewnątrz, w górę)
LISC_SKALA = 0.9
SZER_KLINGI = 1.0                        # szerokość klingi względem ikony (0,47 studa)
ZOLADZ = 0.9                             # skala głowicy-żołędzia (kapelusik dosunięty do rękojeści)
def miecz_gaju():
    """Krótki szeroki miecz: klinga ze stali (kontur z ikony: szerokość ~0,47 studa, ścięty sztych liniowo jak na ikonie,
    jaśniejsza lewa połowa i fazy krawędzi), pnącze z trzema listkami na obu licach, jelec z gałęzi dębu: gruby
    „wąs” obejmujący nasadę klingi i dwa ramiona zawinięte w górę w ślimak, pod spodem dwie gałązki, cztery liście;
    rękojeść ze skóry ze spiralnym szwem, głowica-żołądź (kapelusik w łuskach, orzech z połyskiem). Chwyt w połowie
    rękojeści. Proporcje z ikony (klinga 414 px → 1,53 studa); rękojeść wydłużona do pięści kota (0,64)."""
    cz = []
    # ---- klinga (oś +Y od 0,40 do sztychu 1,93)
    ys = [0.40, 0.55, 0.80, 1.05, 1.30, 1.50, 1.60, 1.70, 1.80, 1.88, 1.93]
    aa = [v * SZER_KLINGI for v in (0.212, 0.216, 0.224, 0.231, 0.236, 0.236, 0.181, 0.126, 0.071, 0.028, 0.006)]
    bb = [0.062, 0.060, 0.057, 0.054, 0.051, 0.048, 0.042, 0.034, 0.024, 0.012, 0.004]
    cz.append({"typ": "loft", "nazwa": "klinga", "punkty": [[0.0, y, 0.0] for y in ys], "a": aa, "b": bb,
               "n": [2.3] * 6 + [2.2] * 5, "segm": 22, "szer": (1, 0, 0), "konce": ["plaski", "szpic"], "ton": "stal",
               "tony": [{"ton": "stal_jasna", "kat": [90, 270]}, {"ton": "stal_kraw", "kat": [348, 12]},
                        {"ton": "stal_kraw", "kat": [168, 192]}], "bez_decymacji": True})

    def b_kl(y):
        return float(_interp_y(ys, bb, y))

    # ---- pnącze na obu licach klingi: wije się od jelca do ~3/4 klingi, trzy listki
    for strona, sz in ((1.0, "p"), (-1.0, "t")):
        pts, rr = [], []
        for i in range(15):
            y = 0.44 + 1.18 * i / 14.0
            x = 0.035 * math.sin(2 * math.pi * (y - 0.44) / 0.95) + 0.004
            pts.append([x, y, strona * (b_kl(y) + 0.004)])
            rr.append(0.019 - 0.009 * i / 14.0)
        cz.append(_rura("pnacze " + sz, pts, rr, "pnacze", tony=[{"ton": "pnacze_jasne", "kat": [150, 210]}],
                        konce=("plaski", "kopula"), segm=6, szer=(1, 0, 0), b=[v * 0.75 for v in rr], bez=True))
        for k, (y, dx, kier) in enumerate(((0.78, -0.01, (-0.75, 1.0, 0.0)), (1.06, 0.04, (0.8, 1.0, 0.0)),
                                          (1.34, -0.02, (-0.7, 1.0, 0.0)))):
            x0 = 0.035 * math.sin(2 * math.pi * (y - 0.44) / 0.95) + dx
            cz += _lisc("listek pnacza %d%s" % (k, sz), [x0, y, strona * (b_kl(y) + 0.008)], kier, 0.12, 0.068,
                        (0, 0, strona), "lisc", "lisc_jasny", zgiecie=0.006 * strona, ogonek=0.0)
    # ---- jelec: „wąs” z gałęzi (gruby w środku), ramiona zawinięte w górę, gałązki w dół
    wpts, wa, wb = [], [], []
    JL, JP = JELEC[-1.0], JELEC[1.0]
    for i in range(13):
        u = i / 12.0
        x = -0.34 * JL + 0.34 * (JL + JP) * u
        wpts.append([x, 0.44 + 0.022 * math.sin(u * math.pi * 3.0) - 0.02 * (1 - math.sin(math.pi * u)), 0.0])
        g = math.sin(math.pi * u)
        wa.append(0.066 + 0.03 * g)
        wb.append(0.075 + 0.03 * g)
    cz.append(_rura("jelec", wpts, wa, "galaz", b=wb, szer=(0, 1, 0), segm=14, konce=("kopula", "kopula"),
                    tony=[{"ton": "galaz_jasna", "ny": [0.55, 1.0]}, {"ton": "galaz_ciemna", "ny": [-1.0, -0.6]}]))
    for strona in (-1.0, 1.0):
        s = strona * JELEC[strona]

        def zy(y):
            return 0.455 + (y - 0.455) * ZAWIJAS
        ram = [(0.30 * s, zy(0.455)), (0.40 * s, zy(0.475)), (0.465 * s, zy(0.53)), (0.485 * s, zy(0.605)),
               (0.455 * s, zy(0.665)), (0.395 * s, zy(0.675)), (0.36 * s, zy(0.625)), (0.385 * s, zy(0.588))]
        g = _gladka(ram, 3)
        rr = _interp([0.07, 0.062, 0.055, 0.05, 0.045, 0.04, 0.035, 0.03], len(g))
        cz.append(_rura("ramie jelca %+d" % strona, g, rr, "galaz", segm=12, konce=("kopula", "kopula"),
                        tony=[{"ton": "galaz_jasna", "kat": [60, 120]}, {"ton": "galaz_ciemna", "kat": [240, 300]}]))
        tw = _gladka([(0.24 * s, 0.43), (0.31 * s, 0.375), (0.37 * s, 0.345), (0.40 * s, 0.355)], 3)
        cz.append(_rura("galazka %+d" % strona, tw, _interp([0.05, 0.04, 0.032, 0.026], len(tw)), "galaz", segm=10,
                        tony=[{"ton": "galaz_ciemna", "kat": [240, 300]}]))
        cz += _lisc("lisc gora %+d" % strona, [0.47 * s, zy(0.665), 0.01], (LISC_GORA[0] * strona, LISC_GORA[1], 0.1),
                    0.17 * LISC_SKALA, 0.105 * LISC_SKALA, (0.05 * strona, 0, 1), "lisc", "lisc_jasny", zgiecie=0.02)
        cz += _lisc("lisc dol %+d" % strona, [0.395 * s, 0.35, 0.0], (0.55 * strona, -0.75, 0.15), 0.15 * LISC_SKALA,
                    0.095 * LISC_SKALA, (0, 0.1, 1), "lisc", "lisc_jasny", zgiecie=0.02)
    # ---- rękojeść: skóra ze spiralnym szwem
    cz.append(_rura("rekojesc", [[0.0, -0.31, 0.0], [0.0, 0.0, 0.0], [0.0, 0.40, 0.0]], 0.088, "skora",
                    tony=[{"ton": "skora_jasna", "kat": [150, 210]}], konce=("plaski", "plaski"), segm=16,
                    szer=(1, 0, 0), bez=True))
    cz.append(_spirala("szew owijki", [[0.0, -0.29, 0.0], [0.0, 0.05, 0.0], [0.0, 0.37, 0.0]], 0.088, 4.5, 0.4,
                       0.011, "skora_ciemna", wsun=False, gestosc=7))
    # ---- żołądź: kapelusik w łuskach (kropki) i orzech z połyskiem
    kropki = []
    for rz, (el, przes) in enumerate(((-6.0, 0.0), (14.0, 15.0), (34.0, 0.0), (52.0, 15.0))):
        for k in range(12):
            az = math.radians(30.0 * k + przes)
            e = math.radians(el)
            kropki.append({"kier": [_r(math.cos(e) * math.cos(az)), _r(math.sin(e)), _r(math.cos(e) * math.sin(az))],
                           "r": 7.5, "ton": "kap_ciemny"})
    zs = ZOLADZ
    cz.append(_obrot("kapelusik", [(r * zs, y * zs) for r, y in ((0, -0.052), (0.12, -0.056), (0.172, -0.046),
                                   (0.184, -0.018), (0.18, 0.018), (0.16, 0.052), (0.125, 0.08), (0.092, 0.098),
                                   (0, 0.104))], "kap",
                     srodek=(0.0, -0.31 - 0.09 * zs, 0.0), segm=18, tony=[{"ton": "kap_jasny", "ny": [0.55, 1.0]}],
                     kropki=kropki, bez=True))
    cz.append(_obrot("zoladz", [(r * zs, y * zs) for r, y in ((0, -0.152), (0.022, -0.138), (0.07, -0.118),
                                (0.118, -0.08), (0.146, -0.03), (0.154, 0.02), (0.146, 0.065), (0.12, 0.1), (0, 0.11))],
                     "zoladz", srodek=(0.0, -0.31 - 0.245 * zs, 0.0), segm=22, tony=[{"ton": "zoladz_ciemny", "ny": [-1.0, -0.55]}],
                     kropki=[{"kier": [-0.45, 0.35, 0.82], "r": 24, "ton": "zoladz_jasny"},
                             {"kier": [0.45, 0.35, -0.82], "r": 18, "ton": "zoladz_jasny"}]))
    paleta = {"stal": "97A6B0", "stal_jasna": "BAC7CF", "stal_kraw": "DDE6EC",
              "pnacze": "5A8C38", "pnacze_jasne": "8DC05A", "lisc": "6CA844", "lisc_jasny": "A2D36A",
              "galaz": "A26C42", "galaz_jasna": "C68E5A", "galaz_ciemna": "6E4428",
              "skora": "B37749", "skora_jasna": "D0955F", "skora_ciemna": "5C3820",
              "kap": "86603E", "kap_ciemny": "573A24", "kap_jasny": "A57B50",
              "zoladz": "CC8746", "zoladz_jasny": "F2BC66", "zoladz_ciemny": "985A2A"}
    return {"id": "rycerz_las_miecz", "klucz": _ik("rycerz_las_miecz"), "paleta": paleta, "budzet": 4000, "czesci": cz,
            "siatki": {"rycerz_las_miecz": {"budzet": 4000}}, "zaczep": "RightGripAttachment", "skala_px": 0.0037,
            "ujecia": [dict(u) for u in _bb().UJECIA_MIECZA]}


def _interp_y(xs, vs, x):
    if x <= xs[0]:
        return vs[0]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            f = (x - xs[i]) / (xs[i + 1] - xs[i])
            return vs[i] * (1 - f) + vs[i + 1] * f
    return vs[-1]


# =========================================================================== 2. Grove Bow + kołczan (Zwiadowca)
SKALA_LUKU = 1.0
# kołczan na plecach: zaczep BodyBackAttachment (UpperTorso, osie modelu: +X lewa strona kota, +Y góra, +Z przód),
# pos / rot (stopnie, kolejność Roblox). Przeszukanie położeń na klipach Zwiadowcy (18.12): głowa kota sięga 0,5 studa
# za plecy, a zawijas ogona podchodzi pod lewą łopatkę — kołczan leży nisko i ukośnie (65°), wylotem nad PRAWYM
# barkiem, odchylony do tyłu (−40°), w skali 0,7 (pełny ~1 stud wchodzi w głowę albo ogon)
# Poprawka 19.12.2026 (Karol: „wyżej i ukośnie, lotki nad barkiem”): przeszukanie dokładne (bryły ciała, golas + 6 ras
# w 9 klipach łuku walki i 7 ras w klipach świata) — kołczan stoi bardziej pionowo (50° zamiast 65°), wylot o ~0,2 studa
# wyżej, odchylony do tyłu 25°; odstęp od ciała ≥ +0,02 na wszystkich ciałach (było +0,006, pas orka). Lotek nad barkiem
# nie da się dać: głowa kota w obrocie do strzału i przy trafieniu sięga ~1 stud za prawy bark (−0,17…−0,28 studa
# w głowę przy wylocie nad barkiem), a zawijas ogona w radości i uniku zajmuje miejsce pod lewą łopatką
# Wariant B pytania 254 (D-308, Karol 19.12.2026: „lec z B”): lotki ~0,16 studa nad szczytem prawego barku, kołczan
# o 0,25 studa bardziej w prawo, 35° od pionu, bez odchylenia do tyłu (przerwa od pleców 0,13 jak dotąd). Dopuszczone
# płytkie wejście lotek w tył głowy w ataku i strzale z łuku (24/31 i 36/43 klatek, do −0,10 golas, −0,14 rasy) i przy
# trafieniu (do −0,05); reszta ciała ≥ +0,068 (7 ras, walka i świat), w biegu świata lotki muskają głowę (−0,01).
# Wyżej (0,22 nad barkiem) lotki dotykają głowy także w skoku i spadaniu w świecie — odrzucone
KOLCZAN_ZACZEP = "BodyBackAttachment"
KOLCZAN_POS = (-0.7, 0.16, -0.44)
KOLCZAN_ROT = (0.0, 0.0, 35.0)
# 24.12.2026: uchwyty dłuższe o 0,18 (0,13 studa), bo plecy gładkich kotów v3 są cieńsze i kołczan wisiał 0,19 studa
# za nimi. Miejsce z D-308 bez zmian: dosunięcie kołczana wpychało lotki głębiej we włosy elfki (0,32 zamiast 0,19)
KOLCZAN_UCHWYT = (0.24, 0.44)            # długość skórzanych uchwytów (górny, dolny) od tuby ku plecom (przed skalą)
KOLCZAN_SKALA = 0.7                      # kołczan ~1 stud dłuższy od tułowia kota (0,85) wchodzi w głowę i ogon
GLEBIA_LUKU = (0.75, 1.15)                # mnożnik wygięcia łęczyska (z) górą / dołem — głębsze C zbliża górny koniec
                                         # do wąsów kota (spoczynek), dolny do biodra (atak)
DOL_LUKU = 0.92                          # długość dolnego ramienia (y < 0) względem górnego
# poprawka pilota (Karol 18.12.2026 po planszy pilota: „łęczysko grubsze i ciemniejsze — bliżej ikony”): promień
# łęczyska × 1,25 (majdan 0,074 → 0,093, końce 0,046 → 0,058) i drewno o ton ciemniejsze (ikona: gruby ciemnobrązowy łuk)
GRUBOSC_LUKU = 1.25


def luk_gaju():
    """Łuk z gałęzi w płaszczyźnie YZ (cięciwa po −Z, chwyt (0, 0, 0) na majdanie): łęczysko wygięte w C jak na ikonie,
    z lekkim falowaniem naturalnej gałęzi, końce za cięciwą odgięte do przodu z guzami; ciemna skórzana owijka
    majdanu z krzyżującymi się rzemieniami i obwódkami, wiązania z jasnego sznurka przy cięciwie, dwa sęki z zielonym
    cięciem, listki na obu końcach. Cięciwa jako część „cieciwa” (wynoszona poza siatkę — dwa Beamy w grze)."""
    k = SKALA_LUKU
    gora = [(0.0, 0.0), (0.26, -0.03), (0.50, -0.115), (0.69, -0.245), (0.84, -0.385), (0.93, -0.42), (1.00, -0.40),
            (1.05, -0.35)]
    dol = [(-0.25, -0.035), (-0.48, -0.12), (-0.66, -0.25), (-0.80, -0.375), (-0.89, -0.415), (-0.955, -0.395),
           (-0.995, -0.345)]
    yz = dol[::-1] + gora
    P = _gladka([(0.0, y * k * (1.0 if y > 0 else DOL_LUKU), z * k * GLEBIA_LUKU[0 if y > 0 else 1]) for y, z in yz], 4)
    for i, p in enumerate(P):
        p[0] = 0.011 * math.sin(i * 0.55) * (1.0 - 0.7 * math.exp(-(p[1] / 0.25) ** 2))
    # promień: majdan gruby, ramiona cieńsze, guzy na końcach
    rr = []
    for p in P:
        u = min(1.0, abs(p[1]) / (0.86 * k))
        r = 0.074 - 0.03 * u ** 1.3
        if abs(p[1]) > 0.86 * k:
            r = 0.046 + 0.022 * min(1.0, (abs(p[1]) - 0.86 * k) / (0.16 * k))
        rr.append(r * k * GRUBOSC_LUKU)
    cz = [_rura("leczysko", P, [v * 0.86 for v in rr], "drewno", b=rr, szer=(1, 0, 0), segm=10,
                tony=[{"ton": "drewno_jasne", "kat": [150, 210]}, {"ton": "drewno_ciemne", "kat": [330, 30]}],
                bez=True)]

    def na_luku(y):
        j = min(range(len(P)), key=lambda i: abs(P[i][1] - y))
        return j, P[j], rr[j]

    def odcinek(y0, y1):
        return [p for p in P if y0 <= p[1] <= y1]

    # owijka majdanu + obwódki + rzemienie na krzyż
    ow = odcinek(-0.19 * k, 0.21 * k)
    ro = [na_luku(p[1])[2] + 0.02 for p in ow]
    cz.append(_rura("owijka", ow, [v * 0.9 for v in ro], "skora", b=ro, szer=(1, 0, 0), segm=14, konce=("plaski", "plaski"),
                    tony=[{"ton": "skora_jasna", "kat": [150, 200]}] + _pasy("skora_ciemna", 6, szer=0.18), bez=True))
    for y in (-0.19 * k, 0.21 * k):
        o = odcinek(y - 0.022 * k, y + 0.022 * k)
        if len(o) < 2:
            j, p, r = na_luku(y)
            o = [P[max(j - 1, 0)], P[min(j + 1, len(P) - 1)]]
        r = na_luku(y)[2] + 0.032
        cz.append(_rura("obwodka", o, r * 0.9, "skora_ciemna", b=r, szer=(1, 0, 0), segm=14, konce=("plaski", "plaski"),
                        bez=True))
    for faza, zw in ((0.0, 2.0), (math.pi, -2.0)):
        cz.append(_spirala("rzemien", ow, [na_luku(p[1])[2] + 0.02 for p in ow], zw, faza, 0.0095, "skora_ciemna",
                           wsun=False))
    # wiązania przy cięciwie (3 zwoje sznurka)
    y_g, y_d = 0.84 * k, -0.80 * k * DOL_LUKU
    for y in (y_g, y_d):
        o = odcinek(y - 0.05 * k, y + 0.05 * k)
        r = [na_luku(p[1])[2] + 0.011 for p in o]
        cz.append(_rura("wiazanie", o, r, "wiaz", szer=(1, 0, 0), segm=12, konce=("plaski", "plaski"),
                        tony=_pasy("wiaz_ciemny", 3, szer=0.3), bez=True))
    # sęki z zielonym cięciem (po stronie +Z, od łucznika — jak na ikonie)
    for nazwa, y, kier in (("sek gorny", 0.47 * k, (0.0, 0.55, 1.0)), ("sek dolny", -0.52 * k * DOL_LUKU, (0.15, -0.5, 1.0))):
        j, p, r = na_luku(y)
        cz.append(_sek(nazwa, [p[0], p[1], p[2] + r * 0.5], kier, 0.12 * k, 0.042 * k, "drewno", "ciecie", "drewno_ciemne"))
    # guzy na końcach i listki
    for nazwa, p, kier in (("guz gorny", P[-1], (0.0, 0.55, -0.85)), ("guz dolny", P[0], (0.0, -0.45, 0.9))):
        cz.append(_kula(nazwa, p, 0.062 * k, "drewno", skala=(0.9, 1.0, 1.0),
                        tony=[{"ton": "drewno_jasne", "ny": [0.5, 1.0]}]))
        cz += _lisc("lisc " + nazwa, [p[0], p[1], p[2]], kier, 0.18 * k, 0.105 * k, (1, 0, 0), "lisc", "lisc_jasny",
                    zgiecie=0.02)
    # cięciwa między wiązaniami (część „cieciwa” — poza siatką)
    _jg, pg, _r1 = na_luku(y_g)
    _jd, pd, _r2 = na_luku(y_d)
    cz.append(_rura("cieciwa", [[0.0, pg[1], pg[2]], [0.0, (pg[1] + pd[1]) / 2, (pg[2] + pd[2]) / 2], [0.0, pd[1], pd[2]]],
                    0.014, "cieciwa", szer=(1, 0, 0)))
    paleta = {"drewno": "6A4128", "drewno_jasne": "875634", "drewno_ciemne": "432819", "ciecie": "93B551",
              "skora": "4E3A33", "skora_ciemna": "2B201E", "skora_jasna": "6E544A",
              "wiaz": "A07A56", "wiaz_ciemny": "654832", "lisc": "6CA844", "lisc_jasny": "A2D36A", "cieciwa": "D8C8A8"}
    return {"id": "zwiadowca_las_luk", "klucz": _ik("zwiadowca_las_luk"), "paleta": paleta, "budzet": 3800, "czesci": cz,
            "siatki": {"zwiadowca_las_luk": {"budzet": 3800}}, "zaczep": "LeftGripAttachment", "skala_px": 1.0,
            "ujecia": _bb().ujecia_luku()}


def kolczan_gaju():
    """Kołczan (osobny GLB, kość UpperTorso): zielona tuba z obręczą u wylotu i dnem z ciemnej skóry, dwie skórzane
    opaski, pas wzdłuż tuby od strony pleców, pięć strzał z zielonymi lotkami (po trzy pióra). Układ: oś tuby +Y,
    środek tuby w (0, 0, 0), +Z ku plecom kota (pas)."""
    cz = []
    R = 0.158
    cz.append(_obrot("tuba", [(0, -0.43), (R - 0.01, -0.432), (R + 0.002, -0.40), (R + 0.006, -0.1), (R + 0.004, 0.2),
                              (R, 0.40), (R - 0.012, 0.41), (0, 0.41)], "kolczan", segm=22,
                     tony=[{"ton": "kolczan_ciemny", "ny": [-1.0, -0.3]}, {"ton": "wnetrze", "seg": [6, 7]}],
                     kropki=[{"kier": [-0.55, 0.15, -0.82], "r": 22, "ton": "kolczan_jasny"}]))
    cz.append(_obrot("obrecz", [(R - 0.03, 0.385), (R + 0.022, 0.382), (R + 0.034, 0.42), (R + 0.022, 0.458),
                                (R - 0.03, 0.455), (R - 0.036, 0.42), (R - 0.03, 0.385)], "obrecz", segm=22,
                     tony=[{"ton": "obrecz_jasna", "ny": [0.5, 1.0]}], bez=True))
    cz.append(_obrot("dno", [(0, -0.50), (0.11, -0.502), (R + 0.012, -0.48), (R + 0.022, -0.44), (R + 0.014, -0.40),
                             (0, -0.40)], "obrecz", segm=22, tony=[{"ton": "pas_ciemny", "ny": [-1.0, -0.5]}]))
    for i, yb in enumerate((0.19, -0.19)):
        cz.append(_obrot("opaska %d" % i, [(0, -0.042), (R + 0.012, -0.042), (R + 0.02, -0.025), (R + 0.02, 0.025),
                                           (R + 0.012, 0.042), (0, 0.042)], "pas", srodek=(0, yb, 0), segm=22,
                         tony=[{"ton": "pas_ciemny", "seg": [0, 1]}, {"ton": "pas_ciemny", "seg": [4, 5]}], bez=True))
    cz.append(_rura("pas", [[0.0, -0.36, R + 0.028], [0.0, 0.0, R + 0.03], [0.0, 0.40, R + 0.028]], 0.05, "tasma",
                    b=0.013, n=4.0, szer=(1, 0, 0), konce=("plaski", "plaski"), segm=10,
                    tony=[{"ton": "tasma_jasna", "kat": [80, 100]}], bez=True))
    for i, yb in enumerate((0.19, -0.19)):          # uchwyty: od opasek ku plecom (kołczan nie wisi w powietrzu)
        u = KOLCZAN_UCHWYT[i]
        cz.append(_rura("uchwyt %d" % i, [[0.0, yb, R], [0.0, yb, R + u * 0.5], [0.0, yb, R + u]],
                        0.062, "pas_ciemny", b=0.034, n=4.0, szer=(1, 0, 0), konce=("plaski", "kopula"), segm=10,
                        tony=[{"ton": "pas", "kat": [60, 120]}], bez=True))
    # strzały: wachlarz z wylotu, lotki (3 pióra po 120°) przy końcu
    strzaly = ((0.0, 0.0, 0.86, 0.0), (0.065, 0.03, 0.80, 0.08), (-0.06, 0.035, 0.82, -0.07), (0.03, -0.06, 0.78, 0.03),
               (-0.035, -0.055, 0.84, -0.04))
    for i, (x0, z0, y_top, wach) in enumerate(strzaly):
        dol = [x0, 0.25, z0]
        gor = [x0 + wach + x0 * 0.6, y_top, z0 * 1.4]
        d = _norm([gor[j] - dol[j] for j in range(3)])
        cz.append(_rura("strzala %d" % i, [dol, [(dol[j] + gor[j]) / 2 for j in range(3)], gor], 0.017, "drzewce",
                        konce=("plaski", "kopula"), segm=6, szer=(1, 0, 0), bez=True))
        cz.append(_kula("nasada %d" % i, [gor[j] + d[j] * 0.01 for j in range(3)], 0.024, "nasada", segm=8, bez=True))
        n0 = _norm(_krzyz(d, [0.0, 0.0, 1.0]))
        n1 = _krzyz(d, n0)
        for k in range(3):
            a = 2 * math.pi * k / 3.0 + i * 0.7
            rad = [math.cos(a) * n0[j] + math.sin(a) * n1[j] for j in range(3)]
            p0 = [gor[j] - d[j] * 0.215 + rad[j] * 0.035 for j in range(3)]
            p1 = [gor[j] - d[j] * 0.04 + rad[j] * 0.035 for j in range(3)]
            pm = [(p0[j] + p1[j]) / 2 + rad[j] * 0.006 for j in range(3)]
            cz.append(_rura("lotka %d.%d" % (i, k), [p0, pm, p1], [0.012, 0.034, 0.022], "lotka_jasna" if k == 0 else "lotka",
                            b=0.006, n=2.0, szer=rad, konce=("szpic", "plaski"), segm=6, bez=True))
    paleta = {"kolczan": "3F6B35", "kolczan_ciemny": "2C4C2A", "kolczan_jasny": "5F8E4A", "wnetrze": "1C2618",
              "pas": "6E4C34", "pas_ciemny": "4A3224", "obrecz": "5A3F2C", "obrecz_jasna": "7A5A40",
              "tasma": "4E3628", "tasma_jasna": "6A4C3A", "drzewce": "C9A06A", "nasada": "5A3F2C",
              "lotka": "6EA846", "lotka_jasna": "A6D86C"}
    return {"id": "zwiadowca_las_luk_kolczan", "klucz": _ik("zwiadowca_las_luk"), "paleta": paleta, "budzet": 3200,
            "czesci": _skaluj(cz, KOLCZAN_SKALA), "siatki": {"zwiadowca_las_luk_kolczan": {"budzet": 3200}}, "zaczep": KOLCZAN_ZACZEP,
            "skala_px": 1.0, "ujecia": [{"nazwa": "trzy_czwarte", "obrot": (-15, 35, -30), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== 3. Root Staff (Kot-Mag)
DL_KOSTURA = 2.62
CHWYT_KOSTURA = 0.40


def _kostur_z_ikony():
    """Linia środkowa i promień drzewca z ikony (szkielet sylwetki bez kryształu z poświatą i liścia), od dołu do końca
    haka: (P_px [(x, y)], R_px, ikona, skala, y_top, y_dol)."""
    import cv2
    import numpy as np
    bg, B = _bg(), _bb()
    im = B.ikona_cala(_ik("kot_mag_las_kostur"))
    _H, S, V = bg.hsv(im)
    a = (im[..., 3] > 128).astype(np.uint8)
    lisc = bg.maska(im, h=(70, 140), s=(0.35, 1.0), v=(0.3, 1.0)).astype(np.uint8)
    jas = (bg.maska(im, h=(40, 80), s=(0.15, 1.0), v=(0.62, 1.0)) | ((V > 0.8) & (S < 0.5)))
    kr = bg.najwieksza(jas)

    def dil(m, r):
        return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    w = a & (1 - dil(lisc, 3)) & (1 - dil(kr, 14))
    w = cv2.erode(w, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    w = bg.najwieksza(w.astype(bool))
    P, R = B.grzbiet(w)
    if P[0][1] < P[-1][1]:
        P, R = P[::-1], R[::-1]
    ys = np.nonzero(a.any(1))[0]
    return np.array(P, float), np.array(R, float), im, kr, int(ys.min()), int(ys.max())


def kostur_korzenia():
    """Kostur z korzenia: linia środkowa i grubość z ikony (szkielet), sękate falowanie promienia, hak zawinięty
    w lewo (−X, z dala od kota), sęk po prawej, dwa korzonki owinięte spiralą na środku drzewca, listek na końcu haka,
    kryształ w haku jako osobna siatka Swiec_krysztal (Neon). Chwyt w 40% długości od dołu (dół przy stopie)."""
    import numpy as np
    bg = _bg()
    P, R, _im, kr, y_top, y_dol = _kostur_z_ikony()
    L = float(y_dol - y_top)
    s = DL_KOSTURA / L
    y_g = y_dol - CHWYT_KOSTURA * L
    # wygładzenie linii (Chaikin), próbkowanie co ~12 px, promień wzdłuż długości łuku
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    Pg = bg.przepr(bg.chaikin(bg.przepr(P, 6.0), 2), 12.0)
    dg = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Pg, axis=0), axis=1))]
    Rg = np.interp(dg / dg[-1], d / d[-1], bg.wygladz(R, 15))
    i_g = int(np.argmax(Pg[:, 1] <= y_g))                   # pierwszy punkt drzewca nad chwytem
    gx = float(np.interp(y_g, [Pg[i_g, 1], Pg[max(i_g - 1, 0), 1]], [Pg[i_g, 0], Pg[max(i_g - 1, 0), 0]]))
    Sk = bg.Skala(s, gx, y_g)
    pkt, rr = [], []
    n = len(Pg)
    for i in range(n):
        u = dg[i] / dg[-1]
        r = Sk.d(Rg[i]) * 0.92
        r *= 1.0 + 0.07 * math.sin(dg[i] * 0.16) * (1.0 if 0.05 < u < 0.7 else 0.3)   # sękate guzy
        if u > 0.9:
            r *= 1.0 - 0.35 * (u - 0.9) / 0.1                     # koniec haka zwęża się
        pkt.append(Sk.p(Pg[i, 0], Pg[i, 1]))
        rr.append(_r(max(0.05, r)))
    cz = [_rura("drzewce", pkt, rr, "drewno", b=[v * 0.94 for v in rr], szer=(1, 0, 0), segm=14,
                konce=("kopula", "kopula"), waga_budzetu=1.0,
                tony=[{"ton": "drewno_jasne", "kat": [150, 210]}, {"ton": "drewno_ciemne", "kat": [320, 40]}])]
    # korzonki owinięte spiralą (wiersze ikony 330…490)
    idx = [i for i in range(n) if 325 <= Pg[i, 1] <= 495]
    osp = [pkt[i] for i in idx][::-1]
    osr = [rr[i] + 0.012 for i in idx][::-1]
    for k, (faza, zw) in enumerate(((0.0, 2.3), (math.pi * 0.9, 2.0))):
        cz.append(_spirala("korzonek %d" % k, osp, osr, zw, faza, 0.024, "korzen",
                           tony=[{"ton": "korzen_jasny", "kat": [150, 210]}]))
    # pierścień korzonka pod spiralą (jak na ikonie, w. ~470)
    j = min(range(n), key=lambda i: abs(Pg[i, 1] - 492))
    cz.append(_spirala("opaska korzonka", [pkt[max(j - 1, 0)], pkt[j], pkt[min(j + 1, n - 1)]], rr[j] + 0.008, 1.6, 0.0,
                       0.022, "korzen", wsun=True))
    # sęk po prawej (ikona: od (418, 300) ku (466, 266))
    p0 = Sk.p(416, 302)
    p1 = Sk.p(466, 266)
    kier = [p1[0] - p0[0], p1[1] - p0[1], 0.0]
    cz.append(_sek("sek", p0, kier, math.hypot(kier[0], kier[1]), 0.052, "drewno", "ciecie", "drewno_ciemne"))
    # listek na lewym boku haka (ikona: nasada (306, 222) → czubek (282, 270))
    b0, b1 = Sk.p(306, 222), Sk.p(282, 270)
    cz += _lisc("lisc", b0, [b1[0] - b0[0], b1[1] - b0[1], 0.02], math.hypot(b1[0] - b0[0], b1[1] - b0[1]), Sk.d(27),
                (0.0, 0.0, 1.0), "lisc", "lisc_jasny", zgiecie=0.025)
    # kryształ (Swiec_krysztal): wydłużony ośmiościan w haku, pozycja i wielkość z plamy ikony
    _cx, _cy, _pole, (x0, y0, w, h) = bg.plamy(kr, 30)[0]
    c = Sk.p(x0 + w / 2.0, y0 + h / 2.0)
    hh, ww = Sk.d(h / 2.0) * 1.0, Sk.d(w / 2.0) * 0.95
    cz.append(_obrot("krysztal", [(0, -hh), (ww, -0.22 * hh), (ww, 0.28 * hh), (0, hh)], "krysztal", srodek=c,
                     skala=(1, 1, 0.8), rot=(0, 0, -10), segm=6, siatka="Swiec_krysztal", bez=True))
    paleta = {"drewno": "6F5B45", "drewno_jasne": "9A8360", "drewno_ciemne": "4B3C33", "korzen": "54402F",
              "korzen_jasny": "7A6046", "ciecie": "B39A70", "lisc": "6CA844", "lisc_jasny": "A2D36A",
              "krysztal": "F2EFA0"}
    return {"id": "kot_mag_las_kostur", "klucz": _ik("kot_mag_las_kostur"), "paleta": paleta, "budzet": 3800,
            "czesci": cz, "siatki": {"kot_mag_las_kostur": {"budzet": 3800},
                                     "Swiec_krysztal": {"budzet": 200, "neon": NEON_KRYSZTALU}},
            "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": [dict(u) for u in _bb().UJECIA_KOSTURA],
            "krysztal": c}


NEON_KRYSZTALU = "F4F0A6"


def efekty_kostura(opis):
    """<id>_efekty.json według swiat/efekty_broni/README.md: sama część świecąca (Swiec_*, Neon, puls), bez cząsteczek.
    Opis kostura serii niesie "efekt" (siatka, neon, srodek, nazwa, set, opis); pilot — sam "krysztal"."""
    e = opis.get("efekt") or {"siatka": "Swiec_krysztal", "neon": NEON_KRYSZTALU, "srodek": opis["krysztal"],
                              "nazwa": "Root Staff", "set": "kot_mag_las", "opis": "środek kryształu w haku"}
    z = {"pos": [_r(v) for v in e["srodek"]], "rot": [0.0, 0.0, 0.0], "opis": e["opis"]}
    return {"id": opis["id"], "nazwa": e["nazwa"], "set": e["set"], "klasa": "mag", "rzadkosc": "zestaw",
            "kolor_efektu": e["neon"], "kolor_efektu2": "FFFFFF", "efekty": "puls",
            "zaczepy": {"Efekt_Orbita": dict(z), "Efekt_Iskry": dict(z)},
            "czesci": {e["siatka"]: {"neon": e["neon"], "puls": 0.5}},
            "orbita": {"predkosc": 0, "os": "Efekt_Orbita"}, "promien_efektu": 0.25,
            "budzet_czasteczek": {"wlasna_spoczynek": 0, "wlasna_ruch_max": 0, "inni": "bez cząsteczek",
                                  "niska_jakosc": "same Swiec_"}}


# =========================================================================== SERIA (17 sztuk, Karol 18.12.2026 „Tak” na pilota)
# Części wpisane ręcznie z ikon (wzór bronie_gladkie_las_mag.py): ikony wyprostowane wzdłuż osi (PCA maski,
# bronie_gladkie_bagno.ikona_cala) z siatką w studach (długość broni / długość sylwetki ikony), z której odczytane są
# kontury klingi (szerokość wiersz po wierszu), położenia jelców, owijek, kolców i klejnotów. Układ broni: Y wzdłuż
# klingi, (0, 0, 0) = środek pięści, ciało kota po stronie +X (szerokie części po −X), lico klingi ±Z.
ZLOTO = {"zloto": "E0AE3A", "zloto_jasne": "F8D874", "zloto_ciemne": "A47420"}
KOSC = {"kosc": "EDE4C8", "kosc_jasna": "FBF6E6", "kosc_ciemna": "C2B48E"}
TEAL = {"teal": "2C6A64", "teal_jasny": "4E968A", "teal_ciemny": "1C4844"}
def _jasna(ton):
    return [{"ton": ton, "kat": [90, 270]}]


def _walec(nazwa, y0, y1, r, ton, tony=None, x=0.0, z=0.0, segm=14, konce=("plaski", "plaski"), n=2.0, kroki=3, b=None):
    pts = [[x, y0 + (y1 - y0) * k / float(kroki), z] for k in range(kroki + 1)]
    return _rura(nazwa, pts, r, ton, tony=tony, konce=konce, segm=segm, szer=(1, 0, 0), n=n, b=b, bez=True)


def _stozek(nazwa, p0, kier, dl, r0, ton, tony=None, zgiecie=(0.0, 0.0, 0.0), splaszcz=1.0, szer=(0, 0, 1), segm=8):
    """Kolec / ząb / promień słońca: od podstawy p0 w kierunku kier, długość dl, promień podstawy r0 → szpic; zgiecie =
    przesunięcie czubka (zakrzywienie), splaszcz = grubość wzdłuż `szer` względem szerokości."""
    k = _norm(kier)
    p1 = [p0[i] + k[i] * dl * 0.5 + zgiecie[i] * 0.3 for i in range(3)]
    p2 = [p0[i] + k[i] * dl + zgiecie[i] for i in range(3)]
    rr = [r0, r0 * 0.6, 0.004]
    return _rura(nazwa, [list(p0), p1, p2], [v * splaszcz for v in rr], ton, tony=tony, konce=("kopula", "szpic"),
                 segm=segm, szer=szer, b=rr, bez=True)


def _klejnot(nazwa, c, r, h, ton, ton_jasny, tyl=False, segm=4, skala=(1, 1, 1), **kw):
    """Szlifowany kamień na licu (oś +Z albo −Z gdy tyl): segm=4 — romb (wierzchołki góra/dół/boki), 6/8 — wielokąt."""
    prof = [(0.0, 0.0), (r, 0.0), (r, h * 0.3), (r * 0.55, h), (0.0, h * 1.02)]
    return _obrot(nazwa, prof, ton, srodek=c, skala=skala, rot=(-90, 0, 0) if tyl else (90, 0, 0), segm=segm,
                  tony=[{"ton": ton_jasny, "seg": [2, 3]}], bez=True, **kw)


def _pierscien(nazwa, y, r, h, ton, tony=None, segm=16, x=0.0):
    prof = [(0.0, y - h / 2), (r - 0.012, y - h / 2), (r, y - h / 4), (r, y + h / 4), (r - 0.012, y + h / 2), (0.0, y + h / 2)]
    return _obrot(nazwa, prof, ton, srodek=(x, 0, 0), segm=segm, tony=tony, bez=True)


def _klinga(nazwa, ys, lewa, prawa, grub, ton, tony, n=1.9, segm=18, konce=("plaski", "szpic"), z=0.0):
    """Klinga z konturu ikony: krawędzie lewa(y) / prawa(y) i półgrubość wiersz po wierszu (listy jak ys)."""
    pts = [[(lewa[i] + prawa[i]) / 2.0, ys[i], z] for i in range(len(ys))]
    aa = [max(0.004, (prawa[i] - lewa[i]) / 2.0) for i in range(len(ys))]
    return _rura(nazwa, pts, aa, ton, tony=tony, konce=konce, segm=segm, szer=(1, 0, 0), b=list(grub), n=n, bez=True)


def _spirala_owijki(y0, y1, r, ton, zwoje=4.5, faza=0.4, gr=0.012, x=0.0):
    return _spirala("owijka %s" % ton, [[x, y0, 0.0], [x, (y0 + y1) / 2, 0.0], [x, y1, 0.0]], r, zwoje, faza, gr, ton,
                    wsun=False, gestosc=7)


def _opis(id_, paleta, czesci, budzet, zaczep="RightGripAttachment", ujecia=None, siatki=None, **kw):
    d = {"id": id_, "klucz": _ik(id_), "paleta": paleta, "budzet": budzet, "czesci": czesci, "zaczep": zaczep,
         "skala_px": 1.0, "ujecia": ujecia or [dict(u) for u in _bb().UJECIA_MIECZA],
         "siatki": siatki or {id_: {"budzet": budzet}}}
    d.update(kw)
    return d


# --------------------------------------------------------------------------- WOJOWNIK: miecze
def miecz_rycerza():
    """Knight's Greatsword: szeroka stalowa klinga z ciemnym zbroczem (ikona: jasna lewa połowa, ciemna prawa, ścięty
    sztych), złoty jelec z trzech brył (środkowy blok i dwa walce-szpule na końcach ramion) z niebieskimi rombami,
    skórzana rękojeść z ciemnym rzemieniem na spiralę, złota głowica z niebieskim kryształem. Jelec węższy od ikony
    (±0,5 → −0,45 / +0,40 — strona głowy kota węższa, jak w przyjętym pilocie)."""
    cz = []
    ys = [0.55, 0.80, 1.20, 1.60, 1.80, 1.95, 2.08, 2.17]
    aa = [0.235, 0.235, 0.235, 0.235, 0.228, 0.145, 0.056, 0.006]       # 1. poprawka: klinga szersza jak na ikonie
    bb = [0.060, 0.058, 0.055, 0.052, 0.050, 0.036, 0.016, 0.004]
    cz.append(_klinga("klinga", ys, [-v for v in aa], aa, bb, "stal",
                      [{"ton": "stal_jasna", "kat": [90, 270]}, {"ton": "stal_ciemna", "x": [-0.032, 0.032], "y": [0.56, 1.86]},
                       {"ton": "stal_kraw", "kat": [350, 10]}, {"ton": "stal_kraw", "kat": [170, 190]}], n=1.8))
    # jelec: blok środkowy, ramię, szpule na końcach (oś X)
    cz.append(_rura("jelec blok", [[0, 0.30, 0], [0, 0.43, 0], [0, 0.56, 0]], 0.14, "zloto", b=0.10, n=4.0,
                    konce=("plaski", "plaski"), szer=(1, 0, 0), segm=16, bez=True,
                    tony=[{"ton": "zloto_jasne", "ny": [0.5, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}]))
    cz.append(_rura("jelec ramie", [[-0.38, 0.43, 0], [0, 0.43, 0], [0.32, 0.43, 0]], 0.075, "zloto", b=0.085, n=3.0,
                    konce=("plaski", "plaski"), szer=(0, 1, 0), segm=14, bez=True,
                    tony=[{"ton": "zloto_jasne", "ny": [0.5, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}]))
    for xs, nz in ((-0.40, "l"), (0.33, "p")):
        cz.append(_obrot("szpula " + nz, [(0, -0.075), (0.13, -0.075), (0.155, -0.05), (0.16, 0.0), (0.155, 0.05),
                                          (0.13, 0.075), (0, 0.075)], "zloto", srodek=(xs, 0.43, 0.0), rot=(0, 0, 90),
                         segm=18, tony=[{"ton": "zloto_jasne", "ny": [0.45, 1.0]}, {"ton": "zloto_ciemne", "seg": [0, 0]},
                                        {"ton": "zloto_ciemne", "seg": [5, 5]}], bez=True))
    for tyl in (False, True):
        s = -1.0 if tyl else 1.0
        cz.append(_klejnot("romb srodek" + ("t" if tyl else ""), (0, 0.43, s * 0.098), 0.075, 0.04, "krysztal",
                           "krysztal_jasny", tyl=tyl))
        for x in (-0.22, 0.20):
            cz.append(_klejnot("romb %+.2f%s" % (x, "t" if tyl else ""), (x, 0.43, s * 0.083), 0.042, 0.03, "krysztal",
                               "krysztal_jasny", tyl=tyl))
    # rękojeść i głowica z kryształem
    cz.append(_walec("rekojesc", -0.33, 0.31, 0.09, "skora", tony=_jasna("skora_jasna"), kroki=4))
    cz.append(_spirala_owijki(-0.31, 0.29, 0.09, "skora_ciemna", zwoje=4.0))
    cz.append(_obrot("glowica", [(0, -0.47), (0.12, -0.47), (0.165, -0.44), (0.17, -0.39), (0.14, -0.345), (0.10, -0.32),
                                 (0, -0.31)], "zloto", segm=18, tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]},
                                                                       {"ton": "zloto_ciemne", "ny": [-1.0, -0.4]}], bez=True))
    cz.append(_obrot("krysztal glowicy", [(0, -0.62), (0.065, -0.59), (0.125, -0.515), (0.128, -0.47), (0, -0.465)],
                     "krysztal", segm=8, tony=[{"ton": "krysztal_jasny", "seg": [1, 1]}, {"ton": "krysztal_ciemny", "seg": [0, 0]}],
                     bez=True))
    paleta = dict(ZLOTO, stal="7E92AC", stal_jasna="AFC4D8", stal_kraw="D8E4EF", stal_ciemna="55657E",
                  skora="8A5232", skora_jasna="A8683E", skora_ciemna="4E2C18",
                  krysztal="3FA8E8", krysztal_jasny="9EE2FF", krysztal_ciemny="1E6EB0")
    return _opis("rycerz_miecz", paleta, cz, 3800)


def tasak_kosciany():
    """Bone Cleaver: szeroka prostokątna klinga z ciemnego morskiego żelaza (grzbiet gruby po +X, ostrze z jaśniejszą
    fazą po −X, żeby kły szły od kota), skośny sztych, cztery kościane kły wyrastające z ostrza ku górze, złoto-morski
    krążek jelca, rękojeść z kości owinięta morskimi pasami ze złotym pierścieniem, dwuguzowa nasada kości na końcu.
    Poprawka 19.12.2026 (kontrola klatek 18.12: „odbity lustrzanie względem ikony”): bryła jest płaska i symetryczna
    względem lica (±Z), więc lustro ikony to ta sama bryła oglądana z drugiej strony (obrót o 180° wokół osi
    rękojeści) — model w grze bez zmian (kły po −X, od kota), a ujęcia planszy (UJECIA_TASAKA) patrzą od strony −Z,
    jak ikona: rękojeść w dole po lewej, kły na dolnej krawędzi."""
    cz = []
    xs = [0.22, 0.19, 0.12, 0.02, -0.08, -0.17, -0.23, -0.28]
    gb = [0.064, 0.064, 0.060, 0.052, 0.043, 0.032, 0.020, 0.010]
    pts, aa = [], []
    for x in xs:
        top = 2.03 + (x - 0.22) / (-0.28 - 0.22) * (1.87 - 2.03)
        pts.append([x, (top + 0.47) / 2.0, 0.0])
        aa.append((top - 0.47) / 2.0)
    cz.append(_rura("klinga", pts, aa, "teal", b=gb, n=6.0, szer=(0, 1, 0), konce=("plaski", "plaski"), segm=18, bez=True,
                    tony=[{"ton": "teal_jasny", "ny": [0.6, 1.0]}, {"ton": "teal_ciemny", "ny": [-1.0, -0.6]}]))
    # jasna faza ostrza wzdłuż krawędzi z kłami (1. poprawka: zamiast schodkowych tonów po x)
    cz.append(_rura("faza", [[-0.255, 0.50, 0.0], [-0.258, 1.10, 0.0], [-0.262, 1.70, 0.0], [-0.27, 1.86, 0.0]], 0.028,
                    "teal_jasny", b=0.024, n=2.2, szer=(1, 0, 0), konce=("plaski", "plaski"), segm=8, bez=True))
    for k, y in enumerate((0.66, 0.96, 1.26, 1.56)):
        cz.append(_stozek("kiel %d" % k, [-0.24, y, 0.0], (-0.88, -0.36, 0.0), 0.22, 0.082, "kosc",
                          tony=[{"ton": "kosc_ciemna", "kat": [200, 340]}], zgiecie=(0.0, -0.06, 0.0), splaszcz=0.8))
    cz.append(_obrot("jelec", [(0, 0.37), (0.24, 0.37), (0.27, 0.39), (0.27, 0.44), (0.24, 0.47), (0, 0.47)], "zloto",
                     segm=22, tony=[{"ton": "teal", "ny": [0.6, 1.0]}, {"ton": "zloto_jasne", "seg": [2, 2]}], bez=True))
    cz.append(_walec("rekojesc", -0.47, 0.38, 0.082, "kosc", tony=_jasna("kosc_jasna"), kroki=4))
    for k, (y0, y1) in enumerate(((-0.42, -0.31), (-0.17, -0.10), (-0.03, 0.04), (0.11, 0.18), (0.25, 0.37))):
        cz.append(_walec("owijka %d" % k, y0, y1, 0.094, "teal", tony=_jasna("teal_jasny"), kroki=1, n=2.2))
    cz.append(_pierscien("pierscien", -0.285, 0.098, 0.04, "zloto", tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}]))
    for x, y, r in ((-0.05, -0.53, 0.085), (0.055, -0.52, 0.078)):
        cz.append(_kula("nasada %+.2f" % x, (x, y, 0.0), r, "kosc", tony=[{"ton": "kosc_ciemna", "ny": [-1.0, -0.5]}]))
    paleta = dict(ZLOTO, **KOSC)
    paleta.update(teal="2E6A63", teal_jasny="4F9488", teal_ciemny="1C4743")
    return _opis("rycerz_bagno_miecz", paleta, cz, 3600, ujecia=[dict(u) for u in UJECIA_TASAKA])


# ujęcia planszy tasaka od strony −Z (ikona pokazuje tę stronę płaskiej klingi): UJECIA_MIECZA · obrót 180° wokół osi
# rękojeści (kolejność obrot_dane: Ry·Rx·Rz) — przód (0, 0, −45) → (0, 180, 45), bok (0, 75, −45) → (0, 255, 45),
# 3/4 (−35, −35, −40) → (35, 145, 40)
UJECIA_TASAKA = [{"nazwa": "przod", "obrot": (0, 180, 45), "kamera": (0.0, 0.3, 1.0)},
                 {"nazwa": "bok", "obrot": (0, 255, 45), "kamera": (0.0, 0.3, 1.0)},
                 {"nazwa": "trzy_czwarte", "obrot": (35, 145, 40), "kamera": (0.0, 0.1, 1.0)}]


def miecz_slonca_zebaty():
    """Toothed Sun Sword: złota klinga (jaśniejsza lewa połowa) z sześcioma zielonymi cierniami na każdej krawędzi,
    jadeitowa „strzałka” u nasady na obu licach, złoty jelec-belka z trójkątnym umbo i ciemnym kamieniem, pęki
    pomarańczowo-czerwonych piór zwisających spod jelca, morska rękojeść z ciemnym rzemieniem, złota głowica z rubinem."""
    cz = []
    ys = [0.45, 0.70, 1.00, 1.30, 1.60, 1.85, 1.98, 2.08, 2.14]
    aa = [0.215, 0.225, 0.235, 0.235, 0.225, 0.205, 0.14, 0.058, 0.005]      # 1. poprawka: szersza (ikona)
    bb = [0.055, 0.054, 0.052, 0.050, 0.046, 0.040, 0.028, 0.012, 0.004]
    cz.append(_klinga("klinga", ys, [-v for v in aa], aa, bb, "zloto",
                      [{"ton": "zloto_jasne", "kat": [90, 270]}, {"ton": "zloto_ciemne", "kat": [345, 15]}], n=1.85, segm=16))

    def szer(y):
        return float(_interp_y(ys, aa, y))
    for k, y in enumerate((0.62, 0.86, 1.10, 1.34, 1.58, 1.82)):
        for s in (-1.0, 1.0):
            cz.append(_stozek("cierń %d%+d" % (k, s), [s * (szer(y) - 0.035), y, 0.0], (s * 0.75, 0.66, 0.0), 0.15, 0.066,
                              "kolec", tony=[{"ton": "kolec_jasny", "kat": [60, 150]}], splaszcz=0.7,
                              zgiecie=(0.0, 0.045, 0.0), segm=6))
    for s in (1.0, -1.0):
        cz.append(_rura("strzalka" + ("p" if s > 0 else "t"), [[0, 0.47, s * 0.05], [0, 0.62, s * 0.05], [0, 0.80, s * 0.046]],
                        [0.075, 0.06, 0.006], "jadeit", b=0.012, szer=(1, 0, 0), n=2.0, konce=("plaski", "szpic"), segm=8,
                        bez=True, tony=_jasna("jadeit_jasny")))
    cz.append(_rura("jelec", [[-0.40, 0.37, 0], [-0.2, 0.355, 0], [0, 0.35, 0], [0.2, 0.355, 0], [0.34, 0.37, 0]],
                    [0.035, 0.055, 0.065, 0.055, 0.035], "zloto", b=[0.045, 0.065, 0.075, 0.065, 0.045], n=2.6,
                    szer=(0, 1, 0), konce=("kopula", "kopula"), segm=14, bez=True,
                    tony=[{"ton": "zloto_jasne", "ny": [0.5, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}]))
    cz.append(_rura("umbo", [[0, 0.33, 0], [0, 0.42, 0], [0, 0.52, 0]], [0.12, 0.08, 0.012], "zloto", b=0.08, n=2.2,
                    szer=(1, 0, 0), konce=("plaski", "szpic"), segm=12, bez=True, tony=_jasna("zloto_jasne")))
    for tyl in (False, True):
        cz.append(_kula("kamien umba" + ("t" if tyl else ""), (0, 0.405, (-1 if tyl else 1) * 0.07), 0.045, "kamien",
                        skala=(1.0, 1.0, 0.55), tony=[{"ton": "kamien_jasny", "ny": [0.3, 1.0]}]))
    for s in (-1.0, 1.0):
        for k, (dx, kat, dl, ton) in enumerate(((0.12, -1.25, 0.27, "pioro"), (0.20, -0.95, 0.30, "pioro_czerwone"),
                                                 (0.28, -0.65, 0.25, "pioro"))):
            kier = (s * (0.35 + 0.25 * k), -1.0, 0.04 * k)
            cz += _lisc("pioro %d%+d" % (k, s), [s * dx, 0.33, 0.0], kier, dl, 0.085, (0, 0, 1), ton,
                        ton + "_jasne", zgiecie=0.015, ogonek=0.0)
    cz.append(_walec("rekojesc", -0.30, 0.31, 0.074, "teal", tony=_jasna("teal_jasny"), kroki=4))
    cz.append(_spirala_owijki(-0.28, 0.29, 0.074, "teal_ciemny", zwoje=4.5, gr=0.011))
    cz.append(_pierscien("pierscien", -0.33, 0.092, 0.06, "zloto", tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}]))
    cz.append(_obrot("glowica", [(0, -0.57), (0.06, -0.56), (0.12, -0.50), (0.125, -0.43), (0.09, -0.37), (0, -0.36)],
                     "zloto", segm=16, tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]}], bez=True))
    for tyl in (False, True):
        cz.append(_klejnot("rubin" + ("t" if tyl else ""), (0, -0.465, (-1 if tyl else 1) * 0.112), 0.068, 0.036, "rubin",
                           "rubin_jasny", tyl=tyl))
    paleta = dict(ZLOTO, kolec="2E9A5A", kolec_jasny="74D48E", jadeit="2F9E6A", jadeit_jasny="74D9A0",
                  kamien="40584C", kamien_jasny="6E8A78", pioro="EC6A22", pioro_czerwone="CF3A26", pioro_jasne="F79A44",
                  pioro_czerwone_jasne="E8644A",
                  teal="2A8A80", teal_jasny="4CB2A6", teal_ciemny="185A54", rubin="D8283A", rubin_jasny="FF7A86")
    return _opis("rycerz_dzungla_miecz", paleta, cz, 4000)


# --------------------------------------------------------------------------- ZWIADOWCA: sztylety (prawa łapa)
K_SZTYLETU = 1.15            # sztylety z ikony (długość 1,55 studa) powiększone do skali innych sztyletów Zwiadowcy (~1,8)


def sztylet_zwiadowcy():
    """Scout's Dagger: krótka szeroka stalowa klinga ze zbroczem i trójkątnym sztychem, stalowy jelec-belka z podniesionymi
    końcami, skórzana rękojeść z ciemnym rzemieniem, miedziana kula głowicy z pomarańczowym kamieniem od spodu."""
    cz = []
    ys = [0.40, 0.55, 0.70, 0.76, 0.86, 0.96, 1.05, 1.10]
    aa = [0.155, 0.158, 0.16, 0.158, 0.12, 0.075, 0.028, 0.004]
    bb = [0.045, 0.044, 0.043, 0.042, 0.034, 0.024, 0.012, 0.004]
    cz.append(_klinga("klinga", ys, [-v for v in aa], aa, bb, "stal",
                      [{"ton": "stal_jasna", "kat": [90, 270]}, {"ton": "stal_ciemna", "x": [-0.045, 0.045], "y": [0.41, 0.86]},
                       {"ton": "stal_kraw", "kat": [350, 10]}], n=1.8, segm=16))
    cz.append(_rura("jelec", [[-0.29, 0.31, 0], [0, 0.31, 0], [0.27, 0.31, 0]], 0.06, "stal", b=0.07, n=4.0, szer=(0, 1, 0),
                    konce=("plaski", "plaski"), segm=14, bez=True,
                    tony=[{"ton": "stal_jasna", "ny": [0.5, 1.0]}, {"ton": "stal_ciemna", "ny": [-1.0, -0.5]}]))
    for x in (-0.255, 0.235):
        cz.append(_rura("koniec jelca %+.2f" % x, [[x, 0.27, 0], [x, 0.36, 0], [x, 0.43, 0]], 0.042, "stal", b=0.07, n=4.0,
                        szer=(1, 0, 0), konce=("plaski", "plaski"), segm=12, bez=True, tony=[{"ton": "stal_jasna", "ny": [0.5, 1.0]}]))
    cz.append(_walec("rekojesc", -0.24, 0.26, 0.092, "skora", tony=_jasna("skora_jasna"), kroki=3))
    cz.append(_spirala_owijki(-0.22, 0.24, 0.092, "skora_ciemna", zwoje=3.5, gr=0.012))
    cz.append(_pierscien("szyjka", -0.255, 0.075, 0.05, "stal_ciemna"))
    cz.append(_obrot("glowica", [(0, -0.27), (0.085, -0.27), (0.118, -0.30), (0.128, -0.35), (0.122, -0.39),
                                 (0.10, -0.405), (0, -0.405)], "stal", segm=16,
                     tony=[{"ton": "stal_jasna", "ny": [0.35, 1.0]}, {"ton": "stal_ciemna", "ny": [-1.0, -0.5]}], bez=True))
    cz.append(_kula("bursztyn", (0, -0.41, 0), 0.098, "bursztyn", skala=(1.0, 0.85, 1.0), segm=12,
                    tony=[{"ton": "bursztyn_jasny", "ny": [-0.2, 0.6]}, {"ton": "bursztyn_ciemny", "ny": [-1.0, -0.7]}]))
    paleta = {"stal": "8E9AAA", "stal_jasna": "C2CCD8", "stal_ciemna": "5E6878", "stal_kraw": "DCE4EC",
              "skora": "8A5A34", "skora_jasna": "A8743E", "skora_ciemna": "4E3018",
              "bursztyn": "F07A1A", "bursztyn_jasny": "FFB43C", "bursztyn_ciemny": "B8480E"}
    return _opis("zwiadowca_sztylet", paleta, _skaluj(cz, K_SZTYLETU), 3000)


def noz_mysliwski():
    """Hunting Knife: klinga myśliwska (kontur z ikony: prosty brzusiec po +X, grzbiet po −X z czterema ząbkami piły,
    ścięcie grzbietu ku sztychowi u góry z prawej), jasna faza ostrza, kościany kołnierz nad rękojeścią, ciemnobrązowa
    skórzana owijka na krzyż, dwuguzowa nasada kości."""
    cz = []
    ys = [0.36, 0.50, 0.66, 0.82, 0.94, 1.01, 1.07, 1.12, 1.16]
    le = [-0.19, -0.19, -0.19, -0.19, -0.185, -0.12, -0.03, 0.05, 0.10]
    pr = [0.15, 0.158, 0.172, 0.188, 0.195, 0.19, 0.172, 0.14, 0.105]
    bb = [0.044, 0.044, 0.043, 0.042, 0.038, 0.030, 0.020, 0.010, 0.004]
    cz.append(_klinga("klinga", ys, le, pr, bb, "stal",
                      [{"ton": "stal_ciemna", "x": [-0.25, -0.12]}, {"ton": "stal_kraw", "x": [0.11, 0.25]},
                       {"ton": "stal_jasna", "kat": [90, 270]}], n=2.4, segm=16, konce=("plaski", "szpic")))
    for k, y in enumerate((0.56, 0.68, 0.80)):
        cz.append(_stozek("zabek %d" % k, [-0.175, y, 0.0], (-0.55, 0.83, 0.0), 0.095, 0.05, "stal",
                          tony=[{"ton": "stal_ciemna", "kat": [180, 360]}], splaszcz=0.75))
    cz.append(_obrot("kolnierz", [(0, 0.17), (0.12, 0.18), (0.165, 0.23), (0.17, 0.28), (0.15, 0.33), (0.12, 0.37),
                                  (0, 0.37)], "kosc", skala=(1.1, 1.0, 0.95), segm=14,
                     tony=[{"ton": "kosc_jasna", "ny": [0.3, 1.0]}, {"ton": "kosc_ciemna", "ny": [-1.0, -0.6]}], bez=True))
    cz.append(_walec("rekojesc", -0.21, 0.19, 0.098, "skora", tony=_jasna("skora_jasna"), kroki=3))
    for faza, zw in ((0.0, 2.5), (math.pi, -2.5)):
        cz.append(_spirala("rzemien", [[0, -0.19, 0], [0, 0.0, 0], [0, 0.17, 0]], 0.098, zw, faza, 0.012, "skora_ciemna",
                           wsun=False, gestosc=7))
    for x, y, r in ((-0.06, -0.30, 0.105), (0.06, -0.285, 0.095), (0.0, -0.23, 0.09)):
        cz.append(_kula("nasada %+.2f" % x, (x, y, 0.0), r, "kosc", tony=[{"ton": "kosc_ciemna", "ny": [-1.0, -0.5]},
                                                                         {"ton": "kosc_jasna", "ny": [0.6, 1.0]}]))
    paleta = dict(KOSC, stal="8C96A6", stal_jasna="BCC6D2", stal_ciemna="66707E", stal_kraw="E0E8EF",
                  skora="5A3A26", skora_jasna="72503A", skora_ciemna="301E12")
    return _opis("zwiadowca_las_sztylet", paleta, _skaluj(cz, K_SZTYLETU), 3000)


def kiel_topielca():
    """Drowned Fang: zakrzywiony kieł z kości słoniowej (przekrój eliptyczny, czubek wygięty po −X — od kota), złoty krążek
    jelca, morska rękojeść z ciemnym rzemieniem, dwuguzowa nasada kości."""
    cz = []
    os_ = [(0.02, 0.28), (0.015, 0.45), (0.0, 0.62), (-0.04, 0.80), (-0.10, 0.96), (-0.16, 1.07), (-0.205, 1.15)]
    P = _gladka([(x, y, 0.0) for x, y in os_], 3)
    aa = _interp([0.142, 0.135, 0.12, 0.10, 0.07, 0.04, 0.006], len(P))
    cz.append(_rura("kiel", P, aa, "kosc", b=[v * 0.72 for v in aa], szer=(1, 0, 0), konce=("plaski", "szpic"), segm=14,
                    bez=True, tony=[{"ton": "kosc_jasna", "kat": [100, 220]}, {"ton": "kosc_ciemna", "kat": [280, 350]}]))
    cz.append(_obrot("jelec", [(0, 0.19), (0.21, 0.19), (0.245, 0.215), (0.245, 0.26), (0.21, 0.29), (0, 0.29)], "zloto",
                     segm=22, tony=[{"ton": "zloto_jasne", "ny": [0.5, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}],
                     bez=True))
    cz.append(_walec("rekojesc", -0.23, 0.20, 0.088, "teal", tony=_jasna("teal_jasny"), kroki=3))
    cz.append(_spirala_owijki(-0.21, 0.18, 0.088, "teal_ciemny", zwoje=3.5, gr=0.012))
    for x, y, r in ((-0.055, -0.31, 0.098), (0.055, -0.30, 0.09), (0.0, -0.245, 0.085)):
        cz.append(_kula("nasada %+.2f" % x, (x, y, 0.0), r, "kosc", tony=[{"ton": "kosc_ciemna", "ny": [-1.0, -0.5]},
                                                                         {"ton": "kosc_jasna", "ny": [0.6, 1.0]}]))
    paleta = dict(ZLOTO, **TEAL)
    paleta.update(kosc="EEE6CE", kosc_jasna="FFFBEE", kosc_ciemna="BFB290")
    return _opis("zwiadowca_bagno_sztylet", paleta, _skaluj(cz, K_SZTYLETU), 3000)


def sierp_jadeitowy():
    """Jade Sickle: jadeitowa klinga-liść (kontur z ikony: wąska szyjka nad jelcem, brzuch szeroki u dołu, czubek wygięty
    w lewo jak sierp), grzbiet środkowy (przekrój rombowy), złoty jelec-półksiężyc z rogami w górę i guzem, czerwona
    rękojeść z ciemnym rzemieniem, złota głowica z rubinem."""
    cz = []
    ys = [0.21, 0.30, 0.40, 0.50, 0.61, 0.72, 0.82, 0.92, 1.01, 1.07, 1.11]
    le = [-0.08, -0.12, -0.18, -0.20, -0.19, -0.17, -0.155, -0.135, -0.11, -0.09, -0.07]
    pr = [0.08, 0.115, 0.165, 0.18, 0.175, 0.155, 0.125, 0.08, 0.025, -0.03, -0.065]
    bb = [0.04, 0.044, 0.046, 0.045, 0.043, 0.040, 0.035, 0.028, 0.018, 0.009, 0.004]
    cz.append(_klinga("klinga", ys, le, pr, bb, "jadeit",
                      [{"ton": "jadeit_jasny", "kat": [90, 270]}, {"ton": "jadeit_ciemny", "kat": [340, 20]}], n=1.7, segm=16,
                      konce=("plaski", "szpic")))
    cz.append(_rura("jelec", [[-0.27, 0.36, 0], [-0.17, 0.24, 0], [0, 0.20, 0], [0.16, 0.24, 0], [0.24, 0.34, 0]],
                    0.06, "zloto", b=[0.03, 0.05, 0.06, 0.05, 0.03], szer=(0, 0, 1), n=2.4, konce=("kopula", "kopula"),
                    segm=12, bez=True, tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.4]}]))
    for tyl in (False, True):
        cz.append(_kula("guz jelca" + ("t" if tyl else ""), (0, 0.235, (-1 if tyl else 1) * 0.052), 0.04, "zloto_jasne",
                        skala=(1.0, 1.0, 0.6)))
    cz.append(_walec("rekojesc", -0.18, 0.20, 0.08, "czerwien", tony=_jasna("czerwien_jasna"), kroki=3))
    cz.append(_spirala_owijki(-0.16, 0.18, 0.08, "czerwien_ciemna", zwoje=3.5, gr=0.011))
    cz.append(_pierscien("pierscien", -0.20, 0.09, 0.05, "zloto", tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}]))
    cz.append(_obrot("glowica", [(0, -0.45), (0.06, -0.44), (0.11, -0.37), (0.10, -0.29), (0.07, -0.23), (0, -0.225)],
                     "zloto", segm=16, tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]}], bez=True))
    for tyl in (False, True):
        cz.append(_klejnot("rubin" + ("t" if tyl else ""), (0, -0.345, (-1 if tyl else 1) * 0.10), 0.062, 0.034, "rubin",
                           "rubin_jasny", tyl=tyl))
    paleta = dict(ZLOTO, jadeit="35A866", jadeit_jasny="7FE0A2", jadeit_ciemny="1D7446", czerwien="C8323A",
                  czerwien_jasna="E05A5E", czerwien_ciemna="7E1C24", rubin="D8283A", rubin_jasny="FF7A86")
    return _opis("zwiadowca_dzungla_sztylet", paleta, _skaluj(cz, K_SZTYLETU), 3000)


# --------------------------------------------------------------------------- ZWIADOWCA: łuki z kołczanem (lewa łapa)
GORA_C = [(0.0, 0.0), (0.26, -0.03), (0.50, -0.115), (0.69, -0.245), (0.84, -0.385), (0.93, -0.42), (1.00, -0.40),
          (1.05, -0.35)]
DOL_C = [(-0.25, -0.035), (-0.48, -0.12), (-0.66, -0.25), (-0.80, -0.375), (-0.89, -0.415), (-0.955, -0.395),
         (-0.995, -0.345)]


def _leczysko_c(r_maj, r_kon, wys=0.95, glebia=(0.8, 1.0), dol=0.92, fala=0.0, gora=None, dol_pkt=None):
    """Łęczysko w C (kształt pilota — ikony wszystkich łuków serii mają to samo wygięcie): punkty P (płaszczyzna YZ,
    cięciwa po −Z), promienie rr (majdan r_maj → końce r_kon)."""
    yz = (dol_pkt or DOL_C)[::-1] + (gora or GORA_C)
    P = _gladka([(0.0, y * wys * (1.0 if y > 0 else dol), z * wys * glebia[0 if y > 0 else 1]) for y, z in yz], 4)
    for i, p in enumerate(P):
        p[0] = fala * math.sin(i * 0.55) * (1.0 - 0.7 * math.exp(-(p[1] / 0.25) ** 2))
    ym = max(abs(p[1]) for p in P)
    rr = [r_maj - (r_maj - r_kon) * min(1.0, abs(p[1]) / (0.86 * ym)) ** 1.3 for p in P]
    return P, rr


def _na(P, rr, y):
    j = min(range(len(P)), key=lambda i: abs(P[i][1] - y))
    return j, P[j], rr[j]


def _odc(P, y0, y1):
    o = [p for p in P if y0 <= p[1] <= y1]
    if len(o) < 2:
        j = min(range(len(P)), key=lambda i: abs(P[i][1] - (y0 + y1) / 2))
        o = [P[max(j - 1, 0)], P[min(j + 1, len(P) - 1)]]
    return o


def _owijka(nazwa, P, rr, y0, y1, ton, dr=0.016, tony=None, konce=("plaski", "plaski")):
    o = _odc(P, y0, y1)
    r = [_na(P, rr, p[1])[2] + dr for p in o]
    return _rura(nazwa, o, [v * 0.9 for v in r], ton, b=r, szer=(1, 0, 0), segm=14, konce=konce, tony=tony, bez=True)


def _cieciwa_luku(P, y_g, y_d):
    _j, pg, _r1 = _na(P, [0] * len(P), y_g)
    _j, pd, _r2 = _na(P, [0] * len(P), y_d)
    return _rura("cieciwa", [[0.0, pg[1], pg[2]], [0.0, (pg[1] + pd[1]) / 2, (pg[2] + pd[2]) / 2], [0.0, pd[1], pd[2]]],
                 0.014, "cieciwa", szer=(1, 0, 0))


def luk_zwiadowcy():
    """Bow with Quiver (łuk): gruby, gładki łuk z ciemnobrązowego drewna w C (jak ikona), ciemna skórzana owijka majdanu
    z dwiema obwódkami, ciemne wiązania cięciwy z małymi guzami na końcach."""
    P, rr = _leczysko_c(0.088, 0.05, wys=0.96)
    cz = [_rura("leczysko", P, [v * 0.86 for v in rr], "drewno", b=rr, szer=(1, 0, 0), segm=12, bez=True,
                tony=[{"ton": "drewno_jasne", "kat": [150, 210]}, {"ton": "drewno_ciemne", "kat": [330, 30]}])]
    cz.append(_owijka("owijka", P, rr, -0.19, 0.21, "skora", tony=[{"ton": "skora_jasna", "kat": [150, 200]}]))
    for y in (-0.19, 0.21):
        cz.append(_owijka("obwodka", P, rr, y - 0.03, y + 0.03, "pas", dr=0.03))
    y_g, y_d = 0.83, -0.78
    for y in (y_g, y_d):
        cz.append(_owijka("wiazanie", P, rr, y - 0.06, y + 0.06, "pas", dr=0.012, tony=_pasy("pas_ciemny", 3, szer=0.3)))
    for p, kier in ((P[-1], (0.0, 0.5, 0.86)), (P[0], (0.0, -0.5, 0.86))):
        cz.append(_kula("guz", p, 0.058, "pas", skala=(0.9, 1.0, 1.0), tony=[{"ton": "pas_jasny", "ny": [0.5, 1.0]}]))
    cz.append(_cieciwa_luku(P, y_g, y_d))
    paleta = {"drewno": "7A4626", "drewno_jasne": "985C34", "drewno_ciemne": "4E2C16", "skora": "3A3634",
              "skora_jasna": "57514C", "pas": "2E2420", "pas_jasny": "4A3C34", "pas_ciemny": "1C1614", "cieciwa": "D8C8A8"}
    return _opis("zwiadowca_luk", paleta, cz, 3400, zaczep="LeftGripAttachment", ujecia=_bb().ujecia_luku())


def luk_kosciany():
    """Bone Bow with Quiver (łuk): łęczysko z czterech kości (trzon cieńszy w środku, grube nasady), guzowate stawy przy
    ±0,45, wielkie guzy kości na końcach, morskie owijki przy stawach i na majdanie, dwie morskie wstążki zwisające
    z dolnego stawu (od strony lica, z dala od cięciwy)."""
    P, rr0 = _leczysko_c(0.064, 0.056, wys=0.96)
    stawy = (-0.45, 0.0, 0.45)
    ym = max(abs(p[1]) for p in P)
    rr = []
    for p in P:
        d = min([abs(p[1] - s) for s in stawy] + [ym - abs(p[1])])
        rr.append(0.054 + 0.024 * math.exp(-(d / 0.07) ** 2))
    cz = [_rura("leczysko", P, [v * 0.9 for v in rr], "kosc", b=rr, szer=(1, 0, 0), segm=12, bez=True,
                tony=[{"ton": "kosc_jasna", "kat": [150, 210]}, {"ton": "kosc_ciemna", "kat": [330, 30]}])]
    for s in (-0.45, 0.45):
        j, p, r = _na(P, rr, s)
        t = _norm([P[min(j + 1, len(P) - 1)][q] - P[max(j - 1, 0)][q] for q in range(3)])
        for k, (dx, dt) in enumerate(((0.035, 0.03), (-0.035, -0.03))):
            cz.append(_kula("staw %+.2f %d" % (s, k), [p[0] + dx, p[1] + t[1] * dt, p[2] + t[2] * dt], 0.07, "kosc",
                            tony=[{"ton": "kosc_ciemna", "ny": [-1.0, -0.5]}, {"ton": "kosc_jasna", "ny": [0.6, 1.0]}]))
    for p, s in ((P[-1], 1.0), (P[0], -1.0)):
        for k, dx in enumerate((0.04, -0.04)):
            cz.append(_kula("guz %+d %d" % (int(s), k), [p[0] + dx, p[1] + s * 0.02, p[2]], 0.072, "kosc",
                            tony=[{"ton": "kosc_ciemna", "ny": [-1.0, -0.5]}, {"ton": "kosc_jasna", "ny": [0.6, 1.0]}]))
    for nz, (y0, y1) in (("majdan", (-0.16, 0.18)), ("gorna", (0.26, 0.36)), ("dolna", (-0.36, -0.26)),
                         ("gorny koniec", (0.70, 0.80)), ("dolny koniec", (-0.76, -0.66))):
        cz.append(_owijka("owijka " + nz, P, rr, y0, y1, "teal", dr=0.014,
                          tony=[{"ton": "teal_jasny", "kat": [150, 200]}] + _pasy("teal_ciemny", 3, szer=0.15)))
    j, p, r = _na(P, rr, -0.31)
    for k, (dz, dl) in enumerate(((0.02, 0.36), (0.075, 0.28))):
        pts = [[p[0] - 0.02, p[1], p[2] + r + dz], [p[0] - 0.03, p[1] - dl * 0.5, p[2] + r + dz + 0.05],
               [p[0] - 0.02, p[1] - dl, p[2] + r + dz + 0.03]]
        cz.append(_rura("wstazka %d" % k, pts, 0.008, "teal", b=0.038, szer=(1, 0, 0), n=2.0, konce=("plaski", "plaski"),
                        segm=6, bez=True, tony=[{"ton": "teal_jasny", "kat": [0, 180]}]))
    y_g, y_d = 0.80, -0.76
    cz.append(_cieciwa_luku(P, y_g, y_d))
    paleta = dict(KOSC, **TEAL)
    paleta.update(cieciwa="D8CFB8")
    return _opis("zwiadowca_bagno_luk", paleta, cz, 3800, zaczep="LeftGripAttachment", ujecia=_bb().ujecia_luku())


def _zawijas_yz(P, r0, r1, kat=300.0, n=14):
    """Zawijas na końcu łęczyska (płaszczyzna YZ) skręcony na zewnątrz łuku (ku +Z, od cięciwy): punkty łuku spirali."""
    (y0, z0), (y1, z1) = (P[-2][1], P[-2][2]), (P[-1][1], P[-1][2])
    t = _norm([y1 - y0, z1 - z0, 0.0])[:2]
    nrm = (-t[1], t[0])
    if nrm[1] < 0:
        nrm = (-nrm[0], -nrm[1])
    c = (y1 + nrm[0] * r0, z1 + nrm[1] * r0)
    v0 = (-nrm[0], -nrm[1])
    s = 1.0 if (-v0[1] * t[0] + v0[0] * t[1]) > 0 else -1.0
    wyn = []
    for i in range(1, n + 1):
        u = i / float(n)
        a = s * math.radians(kat) * u
        r = r0 + (r1 - r0) * u
        vy = v0[0] * math.cos(a) - v0[1] * math.sin(a)
        vz = v0[0] * math.sin(a) + v0[1] * math.cos(a)
        wyn.append([0.0, c[0] + r * vy, c[1] + r * vz])
    return wyn


def luk_sloneczny():
    """Sun Bow with Quiver (łuk): złoty refleksyjny łuk, końce zawinięte w ślimaki na zewnątrz (od cięciwy), morska owijka
    majdanu ze złotymi obwódkami, po dwie morskie owijki na każdym ramieniu ze złotymi pierścieniami."""
    P, rr = _leczysko_c(0.074, 0.044, wys=0.92, glebia=(0.85, 0.95))
    gora = _zawijas_yz(P, 0.085, 0.04)
    dol = _zawijas_yz(P[::-1], 0.085, 0.04)
    pelna = dol[::-1] + P + gora
    zw = [rr[-1] + (0.03 - rr[-1]) * (k + 1) / float(len(gora)) for k in range(len(gora))]
    rp = zw[::-1] + rr + zw
    cz = [_rura("leczysko", pelna, [v * 0.88 for v in rp], "zloto", b=rp, szer=(1, 0, 0), segm=12, bez=True,
                tony=[{"ton": "zloto_jasne", "kat": [150, 210]}, {"ton": "zloto_ciemne", "kat": [330, 30]}])]
    for p in (pelna[0], pelna[-1]):
        cz.append(_kula("guz", p, 0.045, "zloto", tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]}]))
    cz.append(_owijka("owijka", P, rr, -0.18, 0.20, "teal", tony=[{"ton": "teal_jasny", "kat": [150, 200]}]))
    for y in (-0.18, 0.20):
        cz.append(_owijka("obwodka", P, rr, y - 0.025, y + 0.025, "zloto", dr=0.03, tony=[{"ton": "zloto_jasne", "kat": [150, 210]}]))
    for y0, y1 in ((0.62, 0.74), (-0.70, -0.58)):          # 1. poprawka: tylko owijki przy końcach, jak na ikonie
        cz.append(_owijka("owijka ramienia", P, rr, y0, y1, "teal", dr=0.012,
                          tony=[{"ton": "teal_jasny", "kat": [150, 200]}] + _pasy("teal_ciemny", 2, szer=0.18)))
    y_g, y_d = 0.80, -0.75
    cz.append(_cieciwa_luku(P, y_g, y_d))
    paleta = dict(ZLOTO, teal="2AA096", teal_jasny="5ACABE", teal_ciemny="1A6C64", cieciwa="E8DCBC")
    paleta.update(zloto="E2B03A", zloto_jasne="F8D776", zloto_ciemne="A6761E")
    return _opis("zwiadowca_dzungla_luk", paleta, cz, 3600, zaczep="LeftGripAttachment", ujecia=_bb().ujecia_luku())


def _strzaly(cz, lotki, ton_lotki_2=None, drzewce="drzewce", nasada="nasada"):
    """Pięć strzał w wachlarzu z wylotu kołczana (jak pilot), po trzy lotki."""
    strzaly = ((0.0, 0.0, 0.86, 0.0), (0.065, 0.03, 0.80, 0.08), (-0.06, 0.035, 0.82, -0.07), (0.03, -0.06, 0.78, 0.03),
               (-0.035, -0.055, 0.84, -0.04))
    for i, (x0, z0, y_top, wach) in enumerate(strzaly):
        dol = [x0, 0.25, z0]
        gor = [x0 + wach + x0 * 0.6, y_top, z0 * 1.4]
        d = _norm([gor[j] - dol[j] for j in range(3)])
        cz.append(_rura("strzala %d" % i, [dol, [(dol[j] + gor[j]) / 2 for j in range(3)], gor], 0.017, drzewce,
                        konce=("plaski", "kopula"), segm=6, szer=(1, 0, 0), bez=True))
        cz.append(_kula("nasada %d" % i, [gor[j] + d[j] * 0.01 for j in range(3)], 0.024, nasada, segm=8, bez=True))
        n0 = _norm(_krzyz(d, [0.0, 0.0, 1.0]))
        n1 = _krzyz(d, n0)
        ton = lotki if (ton_lotki_2 is None or i % 2 == 0) else ton_lotki_2
        for k in range(3):
            a = 2 * math.pi * k / 3.0 + i * 0.7
            rad = [math.cos(a) * n0[j] + math.sin(a) * n1[j] for j in range(3)]
            p0 = [gor[j] - d[j] * 0.215 + rad[j] * 0.035 for j in range(3)]
            p1 = [gor[j] - d[j] * 0.04 + rad[j] * 0.035 for j in range(3)]
            pm = [(p0[j] + p1[j]) / 2 + rad[j] * 0.006 for j in range(3)]
            cz.append(_rura("lotka %d.%d" % (i, k), [p0, pm, p1], [0.012, 0.034, 0.022], ton + ("_jasna" if k == 0 else ""),
                            b=0.006, n=2.0, szer=rad, konce=("szpic", "plaski"), segm=6, bez=True))


def _tuba_kolczana(cz, R, ton, ton_c, ton_j, wylot, dno):
    cz.append(_obrot("tuba", [(0, -0.43), (R - 0.01, -0.432), (R + 0.002, -0.40), (R + 0.006, -0.1), (R + 0.004, 0.2),
                              (R, 0.40), (R - 0.012, 0.41), (0, 0.41)], ton, segm=22,
                     tony=[{"ton": ton_c, "ny": [-1.0, -0.3]}, {"ton": "wnetrze", "seg": [6, 7]}],
                     kropki=[{"kier": [-0.55, 0.15, -0.82], "r": 22, "ton": ton_j}]))
    cz.append(_obrot("obrecz", [(R - 0.03, 0.385), (R + 0.022, 0.382), (R + 0.034, 0.42), (R + 0.022, 0.458),
                                (R - 0.03, 0.455), (R - 0.036, 0.42), (R - 0.03, 0.385)], wylot, segm=22, bez=True))
    cz.append(_obrot("dno", [(0, -0.50), (0.11, -0.502), (R + 0.012, -0.48), (R + 0.022, -0.44), (R + 0.014, -0.40),
                             (0, -0.40)], dno, segm=22))


def _pasy_kolczana(cz, R, pas, pas_c, tasma, uchwyt):
    for i, yb in enumerate((0.19, -0.19)):
        cz.append(_obrot("opaska %d" % i, [(0, -0.042), (R + 0.012, -0.042), (R + 0.02, -0.025), (R + 0.02, 0.025),
                                           (R + 0.012, 0.042), (0, 0.042)], pas, srodek=(0, yb, 0), segm=22,
                         tony=[{"ton": pas_c, "seg": [0, 1]}, {"ton": pas_c, "seg": [4, 5]}], bez=True))
    cz.append(_rura("pas", [[0.0, -0.36, R + 0.028], [0.0, 0.0, R + 0.03], [0.0, 0.40, R + 0.028]], 0.05, tasma,
                    b=0.013, n=4.0, szer=(1, 0, 0), konce=("plaski", "plaski"), segm=10, bez=True))
    for i, yb in enumerate((0.19, -0.19)):
        u = KOLCZAN_UCHWYT[i]
        cz.append(_rura("uchwyt %d" % i, [[0.0, yb, R], [0.0, yb, R + u * 0.5], [0.0, yb, R + u]],
                        0.062, uchwyt, b=0.034, n=4.0, szer=(1, 0, 0), konce=("plaski", "kopula"), segm=10, bez=True))


def _opis_kolczana(id_luku, paleta, cz, budzet=3200):
    i = id_luku + "_kolczan"
    return {"id": i, "klucz": _ik(id_luku), "paleta": paleta, "budzet": budzet, "czesci": _skaluj(cz, KOLCZAN_SKALA),
            "siatki": {i: {"budzet": budzet}}, "zaczep": KOLCZAN_ZACZEP, "skala_px": 1.0,
            "ujecia": [{"nazwa": "trzy_czwarte", "obrot": (-15, 35, -30), "kamera": (0.0, 0.1, 1.0)}]}


def kolczan_zwiadowcy():
    """Kołczan łuku Zwiadowcy: brązowa skórzana tuba, ciemne opaski i pas, jaśniejsza obręcz wylotu, pięć strzał
    z pomarańczowymi lotkami (jak ikona)."""
    cz = []
    R = 0.158
    _tuba_kolczana(cz, R, "kolczan", "kolczan_ciemny", "kolczan_jasny", "obrecz", "pas_ciemny")
    _pasy_kolczana(cz, R, "pas", "pas_ciemny", "pas_ciemny", "pas_ciemny")
    _strzaly(cz, "lotka")
    paleta = {"kolczan": "8E4E26", "kolczan_ciemny": "653418", "kolczan_jasny": "B4683A", "wnetrze": "2A1A10",
              "pas": "6A3A1C", "pas_ciemny": "4A2810", "obrecz": "A65C2E", "drzewce": "C9A06A", "nasada": "5A3F2C",
              "lotka": "F07C22", "lotka_jasna": "FFB040"}
    return _opis_kolczana("zwiadowca_luk", paleta, cz)


def kolczan_kosciany():
    """Kołczan łuku z kości: morska skórzana sakwa (szersza u dołu, zaokrąglone dno), ciemniejsze szwy-opaski, kościany
    guzik-kołek z przodu, pięć strzał z kremowymi lotkami."""
    cz = []
    R = 0.15
    cz.append(_obrot("sakwa", [(0, -0.49), (0.10, -0.495), (0.17, -0.46), (0.2, -0.36), (0.2, -0.18), (0.18, 0.02),
                               (0.158, 0.2), (0.146, 0.36), (0.142, 0.40), (0.13, 0.41), (0, 0.41)], "teal", segm=22,
                     skala=(1.12, 1.0, 0.82),
                     tony=[{"ton": "teal_ciemny", "ny": [-1.0, -0.3]}, {"ton": "wnetrze", "seg": [7, 8]}],
                     kropki=[{"kier": [-0.55, 0.15, -0.82], "r": 22, "ton": "teal_jasny"}]))
    cz.append(_obrot("obrecz", [(R - 0.03, 0.385), (R + 0.018, 0.382), (R + 0.03, 0.42), (R + 0.018, 0.455),
                                (R - 0.03, 0.452), (R - 0.036, 0.42), (R - 0.03, 0.385)], "teal_ciemny", segm=22, bez=True))
    cz.append(_rura("pas", [[0.0, -0.36, R + 0.04], [0.0, 0.0, R + 0.034], [0.0, 0.40, R + 0.016]], 0.05, "pas",
                    b=0.013, n=4.0, szer=(1, 0, 0), konce=("plaski", "plaski"), segm=10, bez=True))
    for i, yb in enumerate((0.19, -0.19)):
        u = KOLCZAN_UCHWYT[i]
        cz.append(_rura("uchwyt %d" % i, [[0.0, yb, R], [0.0, yb, R + u * 0.5], [0.0, yb, R + u]],
                        0.062, "pas", b=0.034, n=4.0, szer=(1, 0, 0), konce=("plaski", "kopula"), segm=10, bez=True))
    # klapa sakwy: zaokrąglony płat zachodzący na przód szyjki
    cz.append(_rura("klapa", [[0.0, 0.43, -0.06], [0.0, 0.36, -R - 0.012], [0.0, 0.22, -R - 0.016]], [0.12, 0.13, 0.10],
                    "teal_ciemny", b=0.014, n=2.6, szer=(1, 0, 0), konce=("plaski", "kopula"), segm=10, bez=True))
    cz.append(_rura("kolek", [[-0.07, 0.05, -R - 0.035], [0.0, 0.06, -R - 0.045], [0.07, 0.05, -R - 0.035]], 0.024, "kosc",
                    konce=("kopula", "kopula"), segm=8, szer=(0, 0, 1), bez=True))
    for x in (-0.075, 0.075):
        cz.append(_kula("guz kolka", [x, 0.05, -R - 0.035], 0.032, "kosc"))
    _strzaly(cz, "lotka")
    paleta = dict(KOSC, **TEAL)
    paleta.update(wnetrze="10201E", pas="173A36", drzewce="CDB48A", nasada="3E3A30", lotka="EFE6CC", lotka_jasna="FFFFFF")
    return _opis_kolczana("zwiadowca_bagno_luk", paleta, cz, budzet=4000)      # sakwa bez kanciastego decymowania


def kolczan_sloneczny():
    """Kołczan Słonecznego Łuku: złota tuba, u wylotu morski pas z zygzakiem (trójkąty skierowane w dół), morski pas
    na plecy, strzały z czerwonymi i morskimi lotkami."""
    cz = []
    R = 0.158
    _tuba_kolczana(cz, R, "zloto", "zloto_ciemne", "zloto_jasne", "zloto_ciemne", "zloto_ciemne")
    cz.append(_obrot("pas zygzak", [(0, 0.17), (R + 0.012, 0.17), (R + 0.016, 0.19), (R + 0.016, 0.36), (R + 0.012, 0.375),
                                    (0, 0.375)], "teal", segm=24, bez=True))
    for k in range(10):                                     # zęby zygzaka (trójkąty w dół) na pasie
        a = 2 * math.pi * k / 10.0
        c, s = math.cos(a), math.sin(a)
        p0 = [c * (R + 0.012), 0.18, s * (R + 0.012)]
        cz.append(_rura("zab %d" % k, [p0, [c * (R + 0.01), 0.12, s * (R + 0.01)], [c * (R + 0.008), 0.07, s * (R + 0.008)]],
                        [0.012, 0.008, 0.003], "teal", b=[0.058, 0.034, 0.004], szer=[c, 0.0, s], n=2.0,
                        konce=("plaski", "szpic"), segm=4, bez=True))
    _pasy_kolczana(cz, R, "zloto_ciemne", "zloto_ciemne", "teal", "teal_ciemny")
    _strzaly(cz, "lotka", "lotka_m")
    paleta = dict(ZLOTO, teal="2AA096", teal_jasny="5ACABE", teal_ciemny="1A6C64", wnetrze="2A1E08", drzewce="C9A06A",
                  nasada="5A3F2C", lotka="D83A30", lotka_jasna="FF7A5A", lotka_m="2AA096", lotka_m_jasna="6ED6C8")
    return _opis_kolczana("zwiadowca_dzungla_luk", paleta, cz)


# --------------------------------------------------------------------------- MAG: kostury (chwyt drzewce, 40% od dołu)
def _y_ik(y):
    """Wysokość z ikony kostura (studa od dołu przy długości DL_KOSTURA) → układ broni (chwyt w 40%)."""
    return y - CHWYT_KOSTURA * DL_KOSTURA


def kostur_kota_maga():
    """Cat Mage Staff: drzewce z brązowego drewna, złote okucie u dołu, fioletowy rękaw owijki i trzy kanciaste fioletowe
    opaski skośnie, u góry złota łapa-oprawa z czterema pazurami obejmującymi fioletowy kryształ (Swiec_krysztal,
    Neon). Iskierki z ikony to efekt."""
    Y = _y_ik
    cz = []
    pts = [[0.012 * math.sin(k * 1.3), Y(0.06 + 1.80 * k / 8.0), 0.0] for k in range(9)]
    cz.append(_rura("drzewce", pts, 0.08, "drewno", segm=14, szer=(1, 0, 0), konce=("plaski", "plaski"), bez=True,
                    tony=[{"ton": "drewno_jasne", "kat": [150, 210]}, {"ton": "drewno_ciemne", "kat": [320, 40]}]))
    cz.append(_obrot("okucie", [(0, Y(0.0)), (0.07, Y(0.005)), (0.095, Y(0.03)), (0.098, Y(0.12)), (0.082, Y(0.14)),
                                (0, Y(0.14))], "zloto", segm=16, tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}], bez=True))
    cz.append(_walec("rekaw", Y(0.42), Y(0.85), 0.102, "fiolet", tony=_jasna("fiolet_jasny") + _pasy("fiolet_ciemny", 3, szer=0.12),
                     kroki=3))
    for k, (y, t) in enumerate(((1.00, 0.28), (1.22, -0.25), (1.48, 0.3))):
        d = (math.sin(t) * 0.05, math.cos(t) * 0.05)
        cz.append(_rura("opaska %d" % k, [[-d[0], Y(y) - d[1], 0.0], [0.0, Y(y), 0.0], [d[0], Y(y) + d[1], 0.0]], 0.112,
                        "fiolet", n=3.2, segm=12, szer=(1, 0, 0), konce=("plaski", "plaski"), bez=True,
                        tony=[{"ton": "fiolet_jasny", "kat": [120, 220]}, {"ton": "fiolet_ciemny", "koniec": True}]))
    cz.append(_obrot("oprawa", [(0, Y(1.76)), (0.085, Y(1.77)), (0.125, Y(1.83)), (0.15, Y(1.91)), (0.12, Y(1.93)), (0, Y(1.93))],
                     "zloto", segm=16, tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}], bez=True))
    for k, fi in enumerate((25, 155, 205, 335)):
        f = math.radians(fi)
        c, s = math.cos(f), math.sin(f)
        pts = [[0.13 * c, Y(1.90), 0.13 * s], [0.20 * c, Y(2.00), 0.2 * s], [0.18 * c, Y(2.12), 0.18 * s], [0.12 * c, Y(2.18), 0.12 * s]]
        cz.append(_rura("pazur %d" % k, pts, [0.05, 0.045, 0.035, 0.01], "zloto", segm=8, szer=(0, 0, 1),
                        konce=("kopula", "szpic"), bez=True, tony=[{"ton": "zloto_jasne", "kat": [0, 180]}]))
    c = [0.0, Y(2.24), 0.0]
    cz.append(_obrot("krysztal", [(0, Y(1.92) - c[1]), (0.155, Y(2.08) - c[1]), (0.17, Y(2.28) - c[1]), (0, Y(2.56) - c[1])],
                     "krysztal", srodek=c, segm=6, siatka="Swiec_krysztal", bez=True))
    paleta = dict(ZLOTO, drewno="7A4A2C", drewno_jasne="9A6640", drewno_ciemne="52301A", fiolet="7B3FB0",
                  fiolet_jasny="A26AD6", fiolet_ciemny="552A80", krysztal="A64CF0")
    return _opis("kot_mag_kostur", paleta, cz, 3600, ujecia=[dict(u) for u in _bb().UJECIA_KOSTURA],
                 siatki={"kot_mag_kostur": {"budzet": 3600}, "Swiec_krysztal": {"budzet": 200, "neon": "A64CF0"}},
                 efekt={"siatka": "Swiec_krysztal", "neon": "A64CF0", "srodek": c, "nazwa": "Cat Mage Staff",
                        "set": "kot_mag", "opis": "środek kryształu w złotej łapie"})


def kostur_czaszki():
    """Skull Staff: drzewce z długiej kości (dwuguzowa nasada u dołu), dwie morskie owijki ze zwisającymi wstążkami
    (wstążki po −X — od kota), na szczycie czaszka zwierzęcia (bryły: sklepienie, policzki, pysk z nozdrzami i zębami, oczodoły)
    z dwoma rogami zawiniętymi w górę; świecące oczy jako Swiec_oczy (Neon, żółte)."""
    Y = _y_ik
    cz = []
    pts = [[0.0, Y(0.22 + 1.55 * k / 6.0), 0.0] for k in range(7)]
    rr = [0.07, 0.064, 0.06, 0.058, 0.06, 0.064, 0.07]
    cz.append(_rura("kosc", pts, rr, "kosc", segm=14, szer=(1, 0, 0), konce=("plaski", "plaski"), bez=True,
                    tony=[{"ton": "kosc_jasna", "kat": [150, 210]}, {"ton": "kosc_ciemna", "kat": [320, 40]}]))
    for x, y, r in ((-0.07, 0.12, 0.10), (0.05, 0.10, 0.09), (-0.01, 0.20, 0.085)):
        cz.append(_kula("nasada %+.2f" % x, (x, Y(y), 0.0), r, "kosc", tony=[{"ton": "kosc_ciemna", "ny": [-1.0, -0.5]},
                                                                            {"ton": "kosc_jasna", "ny": [0.6, 1.0]}]))
    for nz, (y0, y1), (y_w, dl) in (("dolna", (0.62, 0.95), (0.80, 0.42)), ("gorna", (1.38, 1.68), (1.55, 0.48))):
        cz.append(_walec("owijka " + nz, Y(y0), Y(y1), 0.094, "teal", tony=_jasna("teal_jasny") + _pasy("teal_ciemny", 3, szer=0.14),
                         kroki=3))
        p0 = [-0.08, Y(y_w), 0.03]
        pw = [p0, [-0.16, Y(y_w) - dl * 0.45, 0.05], [-0.20, Y(y_w) - dl * 0.8, 0.04], [-0.17, Y(y_w) - dl, 0.03]]
        cz.append(_rura("wstazka " + nz, _gladka(pw, 3), 0.009, "teal", b=0.045, szer=(0, 0, 1), n=2.0,
                        konce=("plaski", "plaski"), segm=6, bez=True, tony=[{"ton": "teal_ciemny", "kat": [180, 360]}]))
    yc = Y(2.0)
    # czaszka z brył (1. poprawka: metaballe dawały za małą czaszkę i za duże rogi): sklepienie, kości policzkowe, pysk
    # w dół i ku przodowi, ciemne oczodoły ze świecącymi oczami, nozdrza, cztery zęby, dwa krótkie rogi w górę
    kt = [{"ton": "kosc_jasna", "ny": [0.55, 1.0]}, {"ton": "kosc_ciemna", "ny": [-1.0, -0.6]}]
    cz.append(_kula("sklepienie", (0.0, yc + 0.07, 0.0), 0.215, "kosc", skala=(1.0, 0.92, 0.88), segm=18, tony=kt))
    cz.append(_kula("policzki", (0.0, yc - 0.06, 0.04), 0.17, "kosc", skala=(1.08, 0.8, 0.85), segm=16, tony=kt))
    cz.append(_rura("pysk", [[0.0, yc - 0.10, 0.07], [0.0, yc - 0.22, 0.09], [0.0, yc - 0.33, 0.10]], [0.115, 0.095, 0.07],
                    "kosc", b=[0.10, 0.085, 0.065], szer=(1, 0, 0), n=2.4, konce=("plaski", "kopula"), segm=14, tony=kt,
                    bez=True))
    for s in (-1.0, 1.0):
        cz.append(_kula("oczodol %+d" % int(s), (s * 0.092, yc + 0.01, 0.15), 0.068, "oczodol", skala=(1.0, 0.95, 0.5),
                        segm=12))
        cz.append(_kula("nozdrze %+d" % int(s), (s * 0.034, yc - 0.30, 0.165), 0.024, "oczodol", skala=(1.0, 1.2, 0.6),
                        segm=8))
    for k, x in enumerate((-0.06, -0.02, 0.02, 0.06)):
        cz.append(_stozek("zab %d" % k, [x, yc - 0.34, 0.14], (0.0, -1.0, 0.1), 0.07, 0.02, "kosc_jasna", segm=6))
    for s in (-1.0, 1.0):
        h = [[s * 0.16, yc + 0.17, -0.03], [s * 0.25, yc + 0.22, -0.04], [s * 0.29, yc + 0.32, -0.04],
             [s * 0.26, yc + 0.42, -0.03]]
        cz.append(_rura("rog %+d" % int(s), _gladka(h, 3), _interp([0.062, 0.05, 0.034, 0.006], 13), "rog", segm=10,
                        szer=(0, 0, 1), konce=("kopula", "szpic"), bez=True,
                        tony=[{"ton": "rog_ciemny", "t": [0.72, 1.0]}, {"ton": "rog_jasny", "kat": [0, 120]}]))
    for s in (-1.0, 1.0):
        cz.append(_kula("oko %+d" % int(s), (s * 0.092, yc + 0.01, 0.168), 0.042, "oczy", skala=(1.0, 1.0, 0.6),
                        siatka="Swiec_oczy", segm=10))
    paleta = dict(KOSC, **TEAL)
    paleta.update(oczodol="3A3428", rog="C8B48A", rog_jasny="E2D2AA", rog_ciemny="7E6E50", oczy="FFE45A")
    c = [0.0, yc + 0.01, 0.17]
    return _opis("kot_mag_bagno_kostur", paleta, cz, 3800, ujecia=[dict(u) for u in _bb().UJECIA_KOSTURA],
                 siatki={"kot_mag_bagno_kostur": {"budzet": 3800}, "Swiec_oczy": {"budzet": 240, "neon": "FFE45A"}},
                 efekt={"siatka": "Swiec_oczy", "neon": "FFE45A", "srodek": c, "nazwa": "Skull Staff",
                        "set": "kot_mag_bagno", "opis": "między oczodołami czaszki"})


def berlo_slonca():
    """Sun Scepter: drzewce w pasach (brąz, złote pierścienie, morski odcinek chwytu, morski koralik), złoty kołnierz,
    głowa — złota kula słońca z dwunastoma płaskimi promieniami w płaszczyźnie lica, z przodu złota romboidalna oprawa
    i szmaragd (Swiec_klejnot, Neon), pęki pomarańczowo-czerwonych piór spod kołnierza."""
    Y = _y_ik
    cz = []
    cz.append(_obrot("stopka", [(0, Y(0.0)), (0.05, Y(0.005)), (0.075, Y(0.04)), (0.075, Y(0.11)), (0, Y(0.11))], "drewno",
                     segm=14, bez=True))
    for nz, y0, y1, r, ton in (("brąz dół", 0.24, 0.74, 0.074, "drewno"), ("morski", 0.78, 1.27, 0.068, "teal"),
                               ("brąz góra", 1.30, 1.62, 0.074, "drewno")):
        cz.append(_walec("drzewce " + nz, Y(y0), Y(y1), r, ton, tony=_jasna(ton + "_jasne"), kroki=3))
    for y, r, h in ((0.17, 0.098, 0.15), (0.76, 0.09, 0.07), (1.285, 0.09, 0.06)):
        cz.append(_pierscien("pierscien %.2f" % y, Y(y), r, h, "zloto", tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}]))
    cz.append(_pierscien("koralik", Y(1.635), 0.088, 0.06, "teal", tony=[{"ton": "teal_jasne", "ny": [0.3, 1.0]}]))
    cz.append(_obrot("kolnierz", [(0, Y(1.66)), (0.085, Y(1.66)), (0.12, Y(1.70)), (0.13, Y(1.76)), (0.10, Y(1.80)), (0, Y(1.80))],
                     "zloto", segm=16, tony=[{"ton": "zloto_jasne", "ny": [0.3, 1.0]}], bez=True))
    yc = Y(2.06)
    cz.append(_kula("slonce", (0.0, yc, 0.0), 0.30, "zloto", segm=24,
                    tony=[{"ton": "zloto_ciemne", "ny": [-1.0, -0.55]}],
                    kropki=[{"kier": [-0.45, 0.5, 0.74], "r": 20, "ton": "zloto_jasne"}]))
    dl = {90: 0.17, 0: 0.15, 180: 0.15, 30: 0.10, 150: 0.10, 60: 0.12, 120: 0.12, 210: 0.10, 330: 0.10, 240: 0.08, 300: 0.08}
    for kat, d in dl.items():                              # 1. poprawka: szerokie, krótkie, płaskie (ikona)
        a = math.radians(kat)
        k = (math.cos(a), math.sin(a), 0.0)
        cz.append(_stozek("promien %d" % kat, [0.26 * k[0], yc + 0.26 * k[1], 0.0], k, 0.05 + d, 0.10, "zloto",
                          tony=[{"ton": "zloto_ciemne", "kat": [180, 360]}], splaszcz=0.42, szer=(0, 0, 1)))
    cz.append(_rura("oprawa", [[0, yc + 0.16, 0.255], [0.16, yc, 0.255], [0, yc - 0.16, 0.255], [-0.16, yc, 0.255],
                               [0, yc + 0.16, 0.255]], 0.03, "zloto_ciemne", b=0.032, szer=(0, 0, 1), n=2.4,
                    konce=("kopula", "kopula"), segm=8, bez=True))
    cz.append(_klejnot("szmaragd", (0.0, yc, 0.235), 0.12, 0.08, "klejnot", "klejnot", siatka="Swiec_klejnot"))
    for s in (-1.0, 1.0):
        for k, (dx, kx, dlp, ton) in enumerate(((0.08, 0.45, 0.26, "pioro"), (0.12, 0.75, 0.28, "pioro_czerwone"),
                                                 (0.14, 1.05, 0.22, "pioro"))):
            cz += _lisc("pioro %d%+d" % (k, int(s)), [s * dx, Y(1.74), 0.02 * k], (s * kx, -1.0, 0.05), dlp, 0.085, (0, 0, 1),
                        ton, ton + "_jasne", zgiecie=0.015, ogonek=0.0)
    paleta = dict(ZLOTO, drewno="7A4A2C", drewno_jasne="9A6640", teal="2A9A8E", teal_jasne="56C2B4",
                  pioro="EC6A22", pioro_czerwone="CF3A26", pioro_jasne="F79A44", pioro_czerwone_jasne="E8644A",
                  klejnot="3FE08A")
    c = [0.0, yc, 0.27]
    return _opis("kot_mag_dzungla_kostur", paleta, cz, 3800, ujecia=[dict(u) for u in _bb().UJECIA_KOSTURA],
                 siatki={"kot_mag_dzungla_kostur": {"budzet": 3800}, "Swiec_klejnot": {"budzet": 120, "neon": "3FE08A"}},
                 efekt={"siatka": "Swiec_klejnot", "neon": "3FE08A", "srodek": c, "nazwa": "Sun Scepter",
                        "set": "kot_mag_dzungla", "opis": "szmaragd na licu słońca"})


# --------------------------------------------------------------------------- WOJOWNIK: tarcze (OffHand, lewa łapa)
def _TT():
    from swiat.postacie import bronie_gladkie_tarcze as TT
    return TT


UJECIA_TARCZY = [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.06, 1.0)},
                 {"nazwa": "bok", "obrot": (-10, 75, 0), "kamera": (0.0, 0.06, 1.0)},
                 {"nazwa": "trzy_czwarte", "obrot": (-16, 40, 0), "kamera": (0.0, 0.06, 1.0)}]
PAS_TARCZY = {"pas": "5A3F28", "pas_ciemny": "3E2A1A"}


def _opis_tarczy(id_, paleta, cz, budzet):
    return _opis(id_, dict(paleta, **PAS_TARCZY), cz, budzet, zaczep="LeftGripAttachment", ujecia=UJECIA_TARCZY)


def tarcza_rycerza():
    """Knight's Shield: tarcza „heater” (płaska góra, boki w dół, ostro zakończony spód) lekko wypukła, niebieskie pole,
    gruby złoty brzeg, złoty romb-godło w środku (niebieskie wnętrze), trzy złote nity. Kontur z ikony (szer. 0,9,
    wys. 1,1 studa)."""
    TT = _TT()
    P = TT.P
    W, Yt, Ys, Yb = 0.45, 0.50, 0.02, -0.60

    def dol(x):
        return Yb + (Ys - Yb) * (abs(x) / W) ** 1.6

    Z0, BZ = 0.06, 0.06                     # płaszczyzna środka pola i półgrubość (lico wypukłe, brzegi cienkie)

    def szer(y):
        if y >= Ys:
            return W
        return W * max(0.0, (y - Yb) / (Ys - Yb)) ** (1.0 / 1.6)
    ys = [Yb + 0.012] + [Yb + (Ys - Yb) * (k / 8.0) ** 1.25 for k in range(1, 9)] + [0.18, 0.34, Yt]
    cz = [_rura("pole", [P(0.0, y, Z0) for y in ys], [max(0.01, szer(y)) for y in ys], "niebieski", b=BZ, n=2.8,
                szer=(1, 0, 0), konce=("szpic", "plaski"), segm=20, bez=True,
                tony=[{"ton": "tyl", "n": [0, 0, -1, 0.5]}, {"ton": "niebieski_jasny", "x": [-0.5, -0.05], "n": [0, 0, 1, 0.5]}])]
    obw = [(0.0, Yt), (W * 0.5, Yt), (W, Yt), (W, (Yt + Ys) / 2), (W, Ys)]
    obw += [(W * (1 - k / 6.0), dol(W * (1 - k / 6.0))) for k in range(1, 7)]
    obw += [(-W * k / 6.0, dol(-W * k / 6.0)) for k in range(1, 7)]
    obw += [(-W, (Yt + Ys) / 2), (-W, Yt), (-W * 0.5, Yt), (0.0, Yt)]
    brzeg = TT.rura("brzeg", [(x, y, Z0) for x, y in obw], 1.0, "zloto",
                    [{"ton": "zloto_jasne", "n": [0, 0, 1, 0.5]}, {"ton": "zloto_ciemne", "n": [0, 0, -1, 0.3]}],
                    konce=("otwarty", "otwarty"), segm=10, wygladz=1)
    brzeg.update({"a": 0.068, "b": 0.064, "n": 2.6})
    cz.append(brzeg)
    zf = Z0 + BZ + 0.012
    rogi = [(0, 0.23), (0.16, -0.01), (0, -0.25), (-0.16, -0.01)]
    romb = []
    for k in range(4):                          # romb z lekko ściętymi rogami (gęste punkty przy rogach, bez Chaikina)
        a, b = rogi[k], rogi[(k + 1) % 4]
        for t in (0.08, 0.5, 0.92):
            romb.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, zf))
    romb.append(romb[0])
    godlo = TT.rura("godlo", romb, 1.0, "zloto", [{"ton": "zloto_jasne", "kat": [0, 90]}], konce=("otwarty", "otwarty"),
                    segm=8)
    godlo.update({"a": 0.036, "b": 0.04, "n": 2.6})
    cz.append(godlo)
    for x, y in ((-0.31, 0.37), (0.31, 0.37), (0.0, -0.43)):
        cz.append(TT.kula_t("nit %+.2f" % x, (x, y, Z0 + BZ * 0.82), 0.04, "zloto", skala=(1.0, 0.6, 1.0),
                            tony=[{"ton": "zloto_jasne", "ny": [0.2, 1.0]}]))
    cz += TT.mocowanie()
    paleta = dict(ZLOTO, niebieski="2F5FC8", niebieski_jasny="4A7CE0", tyl="243E7A")
    return _opis_tarczy("rycerz_tarcza", paleta, cz, 3400)


def tarcza_debowa():
    """Oak Shield: okrągła tarcza z pięciu pionowych desek (szczeliny między nimi, kontur deski przycięty do koła wiersz
    po wierszu), ciemne podłoże, gruby ciemny brzeg, w środku szary kamień-umbo (fasetowany) z zielonym rombem."""
    TT = _TT()
    P = TT.P
    R, gap, nd = 0.47, 0.016, 5
    w = 2 * R / nd
    cz = [TT.obrot_t("podloze", [(0.0, 0.0), (R, 0.0), (R, 0.03), (0.0, 0.03)], "szczelina", segm=32)]
    for k in range(nd):
        x0, x1 = -R + k * w + gap / 2, -R + (k + 1) * w - gap / 2
        ys = [R * math.cos(math.pi * (1 - j / 16.0)) for j in range(17)]
        pts, aa = [], []
        for y in ys:
            h = math.sqrt(max(0.0, R * R - y * y))
            le, pr = max(x0, -h), min(x1, h)
            if pr - le < 0.01:
                continue
            pts.append(P((le + pr) / 2, y, 0.065))
            aa.append((pr - le) / 2)
        ton = "drewno" if k % 2 == 0 else "drewno_jasne"
        cz.append(_rura("deska %d" % k, pts, aa, ton, b=0.036, n=4.0, szer=(1, 0, 0), konce=("plaski", "plaski"), segm=12,
                        bez=True, tony=[{"ton": "drewno_ciemne", "x": [x1 - 0.03, x1 + 0.01]}]))
    cz.append(TT.torus("brzeg", (0, 0), R + 0.01, 0.075, 0.055, "brzeg", [{"ton": "brzeg_jasny", "n": [0, 0, 1, 0.6]}],
                       n=48, segm=10, wykl=2.4))
    cz.append(TT.obrot_t("kamien", [(0.0, 0.08), (0.17, 0.085), (0.195, 0.12), (0.17, 0.18), (0.10, 0.215), (0.0, 0.22)],
                         "kamien", segm=9, tony=[{"ton": "kamien_jasny", "seg": [3, 4]}, {"ton": "kamien_ciemny", "seg": [1, 1]}]))
    cz.append(_klejnot("klejnot", TT.P(0.0, 0.0, 0.205), 0.075, 0.05, "zielen", "zielen_jasna"))
    cz += TT.mocowanie()
    paleta = {"drewno": "A0683A", "drewno_jasne": "B47A48", "drewno_ciemne": "6E4424", "szczelina": "3A2414",
              "brzeg": "4E4232", "brzeg_jasny": "6A5A44", "kamien": "8C8C88", "kamien_jasny": "A8A8A2",
              "kamien_ciemny": "5E5E5A", "zielen": "3CC04A", "zielen_jasna": "9EF27E"}
    return _opis_tarczy("rycerz_las_tarcza", paleta, cz, 3600)


def tarcza_skorupy():
    """Shell Shield: owalna skorupa żółwia (kopuła obrotowa rozciągnięta w pionie), ciemne szwy tarczek sześciokątnych
    leżące na kopule, jaśniejsze i oliwkowe plamy kamuflażu, złoty owalny brzeg, cztery kościane kolce na brzegu."""
    TT = _TT()
    from swiat.postacie import bronie_gladkie_tarcze_las as TL
    SY = 1.3
    prof = [(0.0, 0.0), (0.39, 0.0), (0.395, 0.045), (0.36, 0.14), (0.27, 0.225), (0.14, 0.275), (0.0, 0.29)]
    cz = [TT.obrot_t("kopula", prof, "skorupa", segm=28, skala=(1.0, 1.0, SY),
                     tony=[{"ton": "tyl", "seg": [0, 0]}],
                     kropki=[{"kier": [-0.4, 0.5, -0.75], "r": 26, "ton": "skorupa_jasna"}])]   # kier przed obrotem lica
    h, dh = TT.wys_profilu(prof, 1)

    def na_kopule(x, y):
        rho = math.sqrt(x * x + (y / SY) ** 2)
        return h(rho), rho
    # szwy tarczek: sześciokąty (wierzchołek u góry) — rzędy z przesunięciem, rysowane jako rurki na kopule
    r6 = 0.15
    srodki = [(0.0, 0.0), (-0.26, 0.0), (0.26, 0.0), (-0.13, 0.225), (0.13, 0.225), (-0.13, -0.225), (0.13, -0.225),
              (0.0, 0.45), (0.0, -0.45)]
    for k, (cx, cy) in enumerate(srodki):
        pts = []
        for j in range(7):
            a = math.radians(90 + 60 * j)
            x, y = cx + r6 * math.cos(a), cy + r6 * math.sin(a) * 1.0
            z, rho = na_kopule(x, y)
            if rho > 0.37:
                if len(pts) >= 2:
                    cz.append(TT.rura("szew %d.%d" % (k, j), pts, 0.013, "skorupa_ciemna", konce=("kopula", "kopula"), segm=6))
                pts = []
                continue
            pts.append((x, y, z + 0.004))
        if len(pts) >= 2:
            cz.append(TT.rura("szew %d" % k, pts, 0.013, "skorupa_ciemna", konce=("kopula", "kopula"), segm=6))
    for k, (x, y, r, ton) in enumerate(((-0.12, 0.32, 0.06, "oliwka"), (0.16, 0.12, 0.07, "oliwka"), (-0.20, -0.12, 0.065, "oliwka"),
                                        (0.05, -0.33, 0.055, "skorupa_jasna"), (-0.05, 0.08, 0.05, "skorupa_jasna"),
                                        (0.22, -0.28, 0.05, "oliwka"), (0.07, 0.42, 0.045, "skorupa_jasna"))):
        z, rho = na_kopule(x, y)
        d = dh(rho)
        n = (-d * x / max(rho, 1e-3), -d * (y / SY) / max(rho, 1e-3) / SY, 1.0)
        cz.append(TL.plama("plama %d" % k, x, y, z - 0.002, r, ton, wydl=1.3, n=n, wys=0.01))
    cz.append(TL.obrecz("brzeg", 0.405, 0.405 * SY, 0.05, 0.045, "zloto", [{"ton": "zloto_jasne", "n": [0, 0, 1, 0.5]}]))
    for k, kat in enumerate((88, 178, 338, 268)):
        a = math.radians(kat)
        p = (0.43 * math.cos(a), 0.43 * SY * math.sin(a), 0.05)
        kier = _norm([math.cos(a), math.sin(a) * SY, 0.25])
        cz.append(_stozek("kolec %d" % k, TT.P(*p), kier, 0.13, 0.072, "kosc", tony=[{"ton": "kosc_ciemna", "kat": [180, 360]}],
                          splaszcz=0.8))
    cz += TT.mocowanie()
    paleta = dict(ZLOTO, **KOSC)
    paleta.update(skorupa="2F6A5C", skorupa_jasna="4C8A70", skorupa_ciemna="173A32", oliwka="7A9A44", tyl="2E3A2A")
    return _opis_tarczy("rycerz_bagno_tarcza", paleta, cz, 3800)


def tarcza_slonca():
    """Sun Shield: złota kopuła z dwunastoma promieniami-kolcami na obwodzie, uniesiony brzeg i wewnętrzny pierścień,
    ośmiokątne umbo z ośmiokątnym szmaragdem, za brzegiem dwa pęki piór (morskie, czerwone, pomarańczowe) — u góry z prawej
    i u dołu z lewej, jak na ikonie."""
    TT = _TT()
    P = TT.P
    cz = [TT.obrot_t("kopula", [(0.0, 0.0), (0.40, 0.0), (0.41, 0.04), (0.38, 0.10), (0.29, 0.155), (0.15, 0.19),
                                (0.0, 0.20)], "zloto", segm=32, tony=[{"ton": "zloto_ciemne", "seg": [0, 1]}],
                     kropki=[{"kier": [-0.45, 0.55, -0.7], "r": 24, "ton": "zloto_jasne"}])]   # kier przed obrotem lica
    cz.append(TT.torus("brzeg", (0, 0), 0.40, 0.05, 0.035, "zloto_ciemne", [{"ton": "zloto", "n": [0, 0, 1, 0.6]}],
                       n=44, segm=8))
    cz.append(TT.torus("pierscien", (0, 0), 0.235, 0.012, 0.022, "zloto_ciemne", n=32, segm=6, z=0.165))
    cz.append(TT.obrot_t("umbo", [(0.0, 0.12), (0.175, 0.12), (0.18, 0.17), (0.145, 0.215), (0.0, 0.22)], "zloto", segm=8,
                         tony=[{"ton": "zloto_jasne", "seg": [2, 2]}]))
    cz.append(TT.obrot_t("szmaragd", [(0.0, 0.205), (0.125, 0.205), (0.125, 0.235), (0.075, 0.275), (0.0, 0.28)], "zielen",
                         segm=8, tony=[{"ton": "zielen_jasna", "seg": [2, 2]}, {"ton": "zielen_ciemna", "seg": [1, 1]}]))
    for k in range(12):
        a = math.radians(15 + 30 * k)
        kier = (math.cos(a), math.sin(a), 0.0)
        cz.append(_stozek("promien %d" % k, P(0.37 * kier[0], 0.37 * kier[1], 0.04), kier, 0.20, 0.072, "zloto",
                          tony=[{"ton": "zloto_ciemne", "kat": [180, 360]}], splaszcz=0.45, szer=(0, 0, 1), segm=6))
    for grupa, (kat0, kroki) in enumerate(((52, (0, 14, 28)), (215, (0, 14, 28)))):
        for k, dk in enumerate(kroki):
            a = math.radians(kat0 + dk)
            kier = (math.cos(a), math.sin(a), -0.05)
            ton = ("pioro_m", "pioro_czerwone", "pioro")[k]
            cz += _lisc("pioro %d.%d" % (grupa, k), P(0.32 * kier[0], 0.32 * kier[1], 0.015 - 0.006 * k), kier, 0.40, 0.11,
                        (0, 0, 1), ton, ton + "_jasne", zgiecie=0.012, ogonek=0.0)
    cz += TT.mocowanie()
    paleta = dict(ZLOTO, zielen="1E7A44", zielen_jasna="4CC27A", zielen_ciemna="12502C", pioro="EC6A22",
                  pioro_czerwone="CF3A26", pioro_jasne="F79A44", pioro_czerwone_jasne="E8644A", pioro_m="23948A",
                  pioro_m_jasne="4FC2B4")
    return _opis_tarczy("rycerz_dzungla_tarcza", paleta, cz, 3800)


# =========================================================================== katalog
BRONIE = {"rycerz_las_miecz": miecz_gaju, "zwiadowca_las_luk": luk_gaju, "kot_mag_las_kostur": kostur_korzenia,
          "rycerz_miecz": miecz_rycerza, "rycerz_bagno_miecz": tasak_kosciany, "rycerz_dzungla_miecz": miecz_slonca_zebaty,
          "rycerz_tarcza": tarcza_rycerza, "rycerz_las_tarcza": tarcza_debowa, "rycerz_bagno_tarcza": tarcza_skorupy,
          "rycerz_dzungla_tarcza": tarcza_slonca,
          "zwiadowca_sztylet": sztylet_zwiadowcy, "zwiadowca_las_sztylet": noz_mysliwski,
          "zwiadowca_bagno_sztylet": kiel_topielca, "zwiadowca_dzungla_sztylet": sierp_jadeitowy,
          "zwiadowca_luk": luk_zwiadowcy, "zwiadowca_bagno_luk": luk_kosciany, "zwiadowca_dzungla_luk": luk_sloneczny,
          "kot_mag_kostur": kostur_kota_maga, "kot_mag_bagno_kostur": kostur_czaszki, "kot_mag_dzungla_kostur": berlo_slonca}
BRONIE_PILOTA = {"rycerz_las_miecz": miecz_gaju, "zwiadowca_las_luk": luk_gaju, "kot_mag_las_kostur": kostur_korzenia}
NAZWY = {"rycerz_las_miecz": "Leafy Grove Sword", "zwiadowca_las_luk": "Grove Bow with Quiver",
         "kot_mag_las_kostur": "Root Staff",
         "rycerz_miecz": "Knight's Greatsword", "rycerz_bagno_miecz": "Bone Cleaver", "rycerz_dzungla_miecz": "Toothed Sun Sword",
         "rycerz_tarcza": "Knight's Shield", "rycerz_las_tarcza": "Oak Shield", "rycerz_bagno_tarcza": "Shell Shield",
         "rycerz_dzungla_tarcza": "Sun Shield",
         "zwiadowca_sztylet": "Scout's Dagger", "zwiadowca_las_sztylet": "Hunting Knife",
         "zwiadowca_bagno_sztylet": "Drowned Fang", "zwiadowca_dzungla_sztylet": "Jade Sickle",
         "zwiadowca_luk": "Bow with Quiver", "zwiadowca_bagno_luk": "Bone Bow with Quiver",
         "zwiadowca_dzungla_luk": "Sun Bow with Quiver",
         "kot_mag_kostur": "Cat Mage Staff", "kot_mag_bagno_kostur": "Skull Staff", "kot_mag_dzungla_kostur": "Sun Scepter"}
KLUCZE = {i: _ik(i) for i in BRONIE}
KLASY = {i: ("wojownik" if i.startswith("rycerz") else "zwiadowca" if i.startswith("zwiadowca") else "mag") for i in BRONIE}
# tarcza → miecz zestawu (prawa łapa Kota-Wojownika: kontrola odstępu tarczy od miecza i plansza)
TARCZE = {"rycerz_tarcza": "rycerz_miecz", "rycerz_las_tarcza": "rycerz_las_miecz",
          "rycerz_bagno_tarcza": "rycerz_bagno_miecz", "rycerz_dzungla_tarcza": "rycerz_dzungla_miecz"}
# łuk → kołczan (osobny GLB <id>_kolczan.glb na BodyBackAttachment, to samo położenie co u pilota)
KOLCZANY = {"zwiadowca_las_luk": kolczan_gaju, "zwiadowca_luk": kolczan_zwiadowcy, "zwiadowca_bagno_luk": kolczan_kosciany,
            "zwiadowca_dzungla_luk": kolczan_sloneczny}
KOSTURY = ("kot_mag_las_kostur", "kot_mag_kostur", "kot_mag_bagno_kostur", "kot_mag_dzungla_kostur")
# rodzaj broni w grze (kot_bronie: ruch ataku) — tasak rąbie jak topór (kot_bronie.zgadnij: „cleaver”), berło jak kostur
RODZAJE = {i: ("tarcza" if i in TARCZE else "luk" if i in KOLCZANY else "sztylet" if "sztylet" in i else
               "kostur" if i in KOSTURY else "miecz") for i in BRONIE}
RODZAJE.update({"rycerz_bagno_miecz": "topor", "kot_mag_dzungla_kostur": "berlo"})

_KLIPY_W = ("idle_miecz", "chod", "atak", "ciecie", "blok", "trafienie")
_W = {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": _KLIPY_W, "atak": ("atak", 10), "spoczynek": ("idle_miecz", 0),
      "kamera": (-0.85, 0.24, 0.62)}
_L = {"aktor": "kot_zwiadowca", "chwyt": "luk", "klipy": ("idle_luk", "chod_luk", "atak_luk", "strzal_luk", "wiwat_luk",
                                                         "unik_luk", "trafienie_luk"),
      "atak": ("atak_luk", 18), "spoczynek": ("idle_luk", 0), "kamera": (0.8, 0.22, 0.75)}
_S = {"aktor": "kot_zwiadowca", "chwyt": "miecz", "klipy": ("idle", "chod", "atak", "atak_ciecie", "wiwat", "unik", "trafienie"),
      "atak": ("atak", 8), "spoczynek": ("idle", 0), "kamera": (-0.8, 0.22, 0.75)}
_M = {"aktor": "kot_mag", "chwyt": "drzewce", "klipy": ("idle", "chod", "atak", "kula_ognia", "lodowy_pocisk", "bariera"),
      "atak": ("atak", 9), "spoczynek": ("idle", 0), "kamera": (-0.7, 0.2, 0.85)}
_T = {"aktor": "kot_wojownik", "chwyt": "tarcza", "klipy": ("idle_miecz", "chod", "atak"), "atak": ("atak", 10),
      "spoczynek": ("idle_miecz", 0), "kamera": (0.85, 0.22, 0.7)}
AKTORZY = {}
for _i in BRONIE:
    AKTORZY[_i] = dict(_T if _i in TARCZE else _L if _i in KOLCZANY else _M if _i in KOSTURY else
                       _S if _i.startswith("zwiadowca") else _W)
AKTORZY["rycerz_bagno_miecz"].update(klipy=_KLIPY_W + ("atak_topor",), atak=("atak_topor", 15))
CHOD = {i: ("chod_luk", 6) if i in KOLCZANY else ("chod", 6) for i in BRONIE}
# pochylenie w łapie (do przodu, na zewnątrz, skręt, własny): miecz pilota z przeszukania; tarcze — baza tarcz Wojownika
# (lico na zewnątrz, bronie_gladkie_tarcze.POCHYLENIE_DOM), w grze z przesunięciem i pochyleniem w łapie z tarcze_gra
# (PRZESUNIECIE, POCHYLENIE_W_LAPIE — tarcze_gra.kot_tarczy)
POCHYLENIE = {"rycerz_las_miecz": (5.0, 5.0, 0.0, -15.0)}
POCHYLENIE.update({i: (20.0, 0.0, 155.0, 0.0) for i in TARCZE})
# z przeszukania siatki pochyleń (szukaj_pochylenia_broni, 18.12.2026): odstęp ≥ 0,05 w spoczynku, chodzie i ataku
POCHYLENIE.update({
    "zwiadowca_sztylet": (20.0, 0.0, 0.0, -45.0), "zwiadowca_las_sztylet": (5.0, 0.0, 0.0, -45.0),
    "zwiadowca_bagno_sztylet": (0.0, 0.0, 0.0, -30.0), "zwiadowca_dzungla_sztylet": (20.0, 0.0, 0.0, -60.0),
    "zwiadowca_las_luk": (-100.0, 100.0, -90.0, 180.0), "zwiadowca_luk": (-100.0, 100.0, -90.0, 180.0),
    "zwiadowca_bagno_luk": (-100.0, 100.0, -90.0, 195.0), "zwiadowca_dzungla_luk": (-100.0, 100.0, -80.0, 180.0),
    "rycerz_miecz": (0.0, 0.0, 0.0, 0.0), "rycerz_bagno_miecz": (0.0, 10.0, -15.0, -30.0),
    "rycerz_dzungla_miecz": (5.0, 5.0, 0.0, -15.0),
})


def wymagane(i):
    """Klipy, w których odstęp musi mieć zapas ≥ ZAPAS: spoczynek, chód, atak (reszta klipów — informacyjnie)."""
    w = AKTORZY[i]
    return (w["spoczynek"][0], CHOD[i][0], w["atak"][0])


def zarejestruj(bg):
    bg.BRONIE.update(BRONIE)
    bg.AKTORZY.update(AKTORZY)
    bg.NAZWY.update(NAZWY)
    bg.POCHYLENIE.update(POCHYLENIE)
    if hasattr(bg, "KLUCZE"):
        bg.KLUCZE.update(KLUCZE)


# =========================================================================== Blender (wywołanie)
def _czekaj_na_studio():
    """BC_CZEKAJ_NA=<folder blokady> — Blender rusza dopiero, gdy blokady nie ma (próba Play w Studio, mało pamięci)."""
    blok = os.environ.get("BC_CZEKAJ_NA")
    t0 = time.time()
    while blok and os.path.exists(blok):
        if time.time() - t0 > 40 * 60:
            raise SystemExit("Blokada %s trwa ponad 40 min — Blender nie ruszył." % blok)
        print("czekam na koniec próby Play (blokada %s)…" % os.path.basename(blok), flush=True)
        time.sleep(60)


def _blender(opis, tmp):
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    import subprocess
    _czekaj_na_studio()
    sciezka = os.path.join(tmp, "opis_stare.json")
    with open(sciezka, "w", encoding="utf-8") as f:
        json.dump(opis, f, ensure_ascii=False)
    blok = zajmij_blender()
    try:
        t0 = time.time()
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                            os.path.abspath(__file__), "--", "--opis", sciezka], capture_output=True, timeout=40 * 60,
                           creationflags=0x08000000 if os.name == "nt" else 0)
    finally:
        zwolnij_blender(blok)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for linia in out.splitlines():
        if linia.startswith("GLADKIE |") and "| KOT" not in linia:
            print(linia)
    if r.returncode != 0:
        print("\n".join(out.splitlines()[-40:]))
        raise SystemExit("Blender: błąd (kod %d)" % r.returncode)
    print("Blender: %.0f s" % (time.time() - t0), flush=True)


def _ramka_kolczana(p):
    """(kość, R0, t0) kołczana w układzie modelu kota w spoczynku (jak kot_z_bronia dla broni)."""
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, razy_wektor
    kosc, R, t = p._ramka_zaczepu(KOLCZAN_ZACZEP)
    R0 = mnoz(R, macierz_obrotu(*KOLCZAN_ROT))
    t0 = [t[i] + razy_wektor(R, KOLCZAN_POS)[i] for i in range(3)]
    return kosc, [list(r) for r in R0], t0


def _przesuniecie_tarczy(i):
    from swiat.postacie import tarcze_gra as TG
    return tuple(TG.PRZESUNIECIE.get(i, TG.PRZESUNIECIE_DOM))


def _tarcza_jak_w_grze(i, R0, t0):
    """Rama tarczy `i` jak w grze: R0·K, t0 + R0·d (tarcze_gra: pochylenie w łapie K i przesunięcie d)."""
    from swiat.postacie import tarcze_gra as TG
    K, d = TG._macierz_pochylenia(i), _przesuniecie_tarczy(i)
    t = [t0[q] + sum(R0[q][j] * d[j] for j in range(3)) for q in range(3)]
    return [[sum(R0[q][k] * K[k][j] for k in range(3)) for j in range(3)] for q in range(3)], t


def _klipy_kota(i):
    k = tuple(AKTORZY[i]["klipy"])
    if i in TARCZE:
        k = tuple(dict.fromkeys(k + tuple(AKTORZY[TARCZE[i]]["klipy"])))
    return k


def buduj(ids, tmp):
    """Opisy → Blender (GLB + ujęcia), potem koty z bronią (łuk z kołczanem, tarcza z mieczem zestawu) w spoczynku, chodzie,
    ataku i z tyłu. Wynik scalany z poprzednimi partiami w tmp/wynik_stare.json."""
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    bg = _bg()
    zarejestruj(bg)
    os.makedirs(WYNIK, exist_ok=True)
    opisy = []
    for i in ids:
        d = BRONIE[i]()
        if i in KOLCZANY:
            bg.cieciwa_osobno(d, WYNIK)                     # cięciwa poza siatką → <id>_cieciwa.json
            opisy += [d, KOLCZANY[i]()]
        else:
            opisy.append(d)
        if i in KOSTURY:
            with open(os.path.join(WYNIK, i + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(efekty_kostura(d), f, ensure_ascii=False, indent=1)
    for d in opisy:
        d.pop("krysztal", None)
        d.pop("efekt", None)
    _blender({"wyj": WYNIK, "tmp": tmp, "bronie": opisy}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for i in ids:
        w = AKTORZY[i]
        p, kosc, R0, t0, _kor = bg.kot_z_bronia(i, klipy=_klipy_kota(i))
        if i in TARCZE:                                    # tarcza jak w grze (tarcze_gra: przesunięcie i pochylenie)
            R0, t0 = _tarcza_jak_w_grze(i, R0, t0)
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        glby = [{"glb": wynik[i]["glb"], "kosc": kosc, "R0": R0, "t0": t0}]
        if i in KOLCZANY:
            kk, Rk, tk = _ramka_kolczana(p)
            glby.append({"glb": wynik[i + "_kolczan"]["glb"], "kosc": kk, "R0": Rk, "t0": tk})
        if i in TARCZE:
            _pm, km, R0m, t0m, _k = bg.kot_z_bronia(TARCZE[i], klipy=_klipy_kota(i))
            glby.append({"glb": os.path.join(WYNIK, TARCZE[i] + ".glb"), "kosc": km, "R0": R0m, "t0": t0m})
        tyl = (-0.6, 0.3, -0.8) if w["chwyt"] == "miecz" and KLASY[i] == "wojownik" else (0.55, 0.3, -0.85)
        for poza, (klip, klatka), kier in (("spoczynek", w["spoczynek"], w["kamera"]), ("chod", CHOD[i], w["kamera"]),
                                           ("atak", w["atak"], w["kamera"]), ("tyl", w["spoczynek"], tyl)):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glby": glby,
                         "klip": klip, "klatka": klatka, "kierunek": kier, "tmp": tmp,
                         "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 700})
    _blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    stary = {}
    sc = os.path.join(tmp, "wynik_stare.json")
    if os.path.isfile(sc):
        with open(sc, encoding="utf-8") as f:
            stary = json.load(f)
    stary.update(wynik)
    with open(sc, "w", encoding="utf-8") as f:
        json.dump(stary, f)
    return stary


# =========================================================================== kontrola odstępu
def kontrola_kolczana(i, punkty_k, punkty_luku=None):
    """Kołczan z siatki na plecach Kota-Zwiadowcy (zaczep BodyBackAttachment, KOLCZAN_POS / ROT): najmniejszy odstęp
    od ciała (głowa, uszy, tułów, łapy, nogi, ogon) w każdej klatce klipów łuku, oraz od łuku w lewej łapie."""
    import numpy as np
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    bg = _bg()
    w = AKTORZY[i]
    p, kosc_l, _R0, _t0, (zaczep, pos, ob) = bg.kot_z_bronia(i, klipy=w["klipy"])
    kosc_k = p.zaczepy[KOLCZAN_ZACZEP]["kosc"]
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo"]
    Rk, tk = PW._rama_korekty(p, KOLCZAN_ZACZEP, KOLCZAN_POS, KOLCZAN_ROT)
    Q = np.asarray(punkty_k, float)
    if len(Q) > 2500:
        Q = Q[np.linspace(0, len(Q) - 1, 2500).astype(int)]
    Q = Q @ Rk.T + tk
    if punkty_luku is not None:
        Rl, tl = PW._rama_korekty(p, zaczep, pos, ob)
        L = np.asarray(punkty_luku, float)
        L = L[np.linspace(0, len(L) - 1, min(len(L), 700)).astype(int)] @ Rl.T + tl
    wynik = {}
    for kl in p.klipy:
        naj, luk = (9.0, "", -1), (9.0, -1)
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            Rw, tw = W[kosc_k]
            S = Q @ np.asarray(Rw).T + np.asarray(tw)
            for b in br:
                Rb, tb = W[b["kosc"]]
                od = float(PW._odleglosc(b, (S - np.asarray(tb)) @ np.asarray(Rb)).min())
                if od < naj[0]:
                    naj = (od, "%s (%s)" % (b["n"], b["kosc"]), f)
            if punkty_luku is not None:
                Rl2, tl2 = W[kosc_l]
                SL = L @ np.asarray(Rl2).T + np.asarray(tl2)
                sub = S[::3]
                dd = np.sqrt(((sub[:, None, :] - SL[None, :, :]) ** 2).sum(-1)).min()
                if dd < luk[0]:
                    luk = (float(dd), f)
        wynik[kl.nazwa] = {"odstep": round(naj[0], 3), "bryla": naj[1], "klatka": naj[2],
                           "od_luku": round(luk[0], 3), "klatka_luku": luk[1], "czysto": naj[0] >= ZAPAS}
    return wynik


def kontrola_tarczy(i, punkty_t, punkty_m=None, n_max=3000, pochylenie=None):
    """Tarcza w lewej łapie Kota-Wojownika (punkty powierzchni GLB) ułożona jak w grze (tarcze_gra.punkty_w_grze;
    pasy na przedramieniu pominięte jak w tarcze_chwyt.py) względem ciała (z prawą łapą), miecza zestawu w prawej łapie
    i ziemi — każda klatka klipów obowiązkowych, klipów miecza i wspólnych klipów walki (bronie_gladkie_tarcze)."""
    import numpy as np
    from scipy.spatial import cKDTree
    from swiat.postacie import pula_wojownika as PW
    TT = _TT()
    KM = PW.KM
    bg = _bg()
    klipy = tuple(dict.fromkeys(_klipy_kota(i) + tuple(TT.KLIPY_DODATKOWE)))
    p, kosc, _R0, _t0, (zaczep, pos, ob) = bg.kot_z_bronia(i, klipy=klipy)
    if pochylenie is not None:
        from swiat.postacie import chwyty as CH
        ob = CH.obrot_korekty(*pochylenie, lapa=CH.RODZAJE["tarcza"]["lapa"])
    druga = ("RightUpperArm", "RightLowerArm", "RightHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in tuple(bg.CIALO_KONTROLI) + druga]
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
    from swiat.postacie import tarcze_gra as TG
    P0 = np.asarray(punkty_t, float)
    P0 = TG.punkty_w_grze(P0[P0[:, 2] >= TT.ZB - TT.Z_MOCOWANIA], i)
    if len(P0) > n_max:
        P0 = P0[np.linspace(0, len(P0) - 1, n_max).astype(int)]
    Pt = P0 @ Rs.T + ts
    Pm = kosc_m = None
    if punkty_m is not None:
        pm, kosc_m, _a, _b, (zm, posm, obm) = bg.kot_z_bronia(TARCZE[i], klipy=klipy)
        Rm, tm = PW._rama_korekty(pm, zm, posm, obm)
        Pm = np.asarray(punkty_m, float)
        if len(Pm) > n_max:
            Pm = Pm[np.linspace(0, len(Pm) - 1, n_max).astype(int)]
        Pm = Pm @ Rm.T + tm
    wynik = {}
    for kl in p.klipy:
        naj, ziemia, miecz = (9.0, "", -1), (9.0, -1), (9.0, -1)
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            Rw, tw = W[kosc]
            S = Pt @ np.asarray(Rw).T + np.asarray(tw)
            if S[:, 1].min() < ziemia[0]:
                ziemia = (float(S[:, 1].min()), f)
            for b in br:
                Rk, tk = W[b["kosc"]]
                od = float(PW._odleglosc(b, (S - np.asarray(tk)) @ np.asarray(Rk)).min())
                if od < naj[0]:
                    naj = (od, "%s (%s)" % (b["n"], b["kosc"]), f)
            if Pm is not None:
                Rq, tq = W[kosc_m]
                d = float(cKDTree(Pm @ np.asarray(Rq).T + np.asarray(tq)).query(S)[0].min())
                if d < miecz[0]:
                    miecz = (d, f)
        wynik[kl.nazwa] = {"odstep": round(naj[0], 3), "bryla": naj[1], "klatka": naj[2],
                           "miecz": round(miecz[0], 3) if Pm is not None else None, "miecz_klatka": miecz[1],
                           "ziemia": round(ziemia[0], 3), "klatka_ziemi": ziemia[1],
                           "czysto": naj[0] >= ZAPAS and ziemia[0] >= 0.0 and (Pm is None or miecz[0] >= ZAPAS)}
    return wynik


def szukaj_pochylenia_broni(i, punkty, n_pkt=600, siatka=None, pokaz=6, wszystkie=False):
    """Siatka pochyleń broni w łapie (do_przodu, na_zewnatrz, skret, wlasny — chwyty.obrot_korekty) z punktami siatki:
    ocena = najmniejszy odstęp od ciała (z drugą łapą) w klipach wymaganych (spoczynek, chód, atak) przy ziemi ≥ 0,
    remis (zapas ≥ 0,12) rozstrzyga odstęp w pozostałych klipach, potem bliskość pochylenia domyślnego (chwyty.py)."""
    import itertools
    import numpy as np
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    bg = _bg()
    zarejestruj(bg)
    w = AKTORZY[i]
    P = np.asarray(punkty, float)
    if len(P) > n_pkt:
        P = P[np.linspace(0, len(P) - 1, n_pkt).astype(int)]
    p, kosc, _R0, _t0, (zaczep, pos, _ob) = bg.kot_z_bronia(i, klipy=w["klipy"])
    lewa = zaczep == "LeftGripAttachment"
    druga = ("RightUpperArm", "RightLowerArm", "RightHand") if lewa else ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in tuple(bg.CIALO_KONTROLI) + druga]
    wym = wymagane(i)
    klatki = []
    for kl in p.klipy:
        if kl.nazwa not in wym and not wszystkie:
            continue
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 30 else 1):
            klatki.append((kl.nazwa, KM._fk(p, KM._poza_klatki(p, kl, f))))
    baza = tuple(CH.POCHYLENIE_KOTA[w["chwyt"]][2]) + (0.0,)
    lapa = CH.RODZAJE[w["chwyt"]]["lapa"]
    if siatka is None and w["chwyt"] == "luk":            # łuk: drobne odchyłki od bazy chwytu łuku
        siatka = tuple((v - 10, v, v + 10) for v in baza[:3]) + ((baza[3] - 15, baza[3], baza[3] + 15),)
    siatka = siatka or ((0, 5, 10, 20, 30), (0, 5, 10, 20), (-30, -15, 0, 15), (-60, -45, -30, -15, 0))
    wyniki = []
    for poch in itertools.product(*siatka):
        ob = CH.obrot_korekty(*poch, lapa=lapa)
        Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
        Q = P @ Rs.T + ts
        naj, ziemia = {}, 9.0
        for nazwa, W in klatki:
            Rw, tw = W[kosc]
            S = Q @ np.asarray(Rw).T + np.asarray(tw)
            if nazwa in wym:
                ziemia = min(ziemia, float(S[:, 1].min()))
            m = naj.get(nazwa, 9.0)
            for b in br:
                Rk, tk = W[b["kosc"]]
                m = min(m, float(PW._odleglosc(b, (S - np.asarray(tk)) @ np.asarray(Rk)).min()))
            naj[nazwa] = m
        mn = min(v for n, v in naj.items() if n in wym) if ziemia >= 0.0 else -9.0
        inne = min([v for n, v in naj.items() if n not in wym] or [9.0])
        odch = sum(abs(a - b) for a, b in zip(poch, baza))
        wyniki.append((round(mn, 3), round(inne, 3), odch, tuple(poch), round(ziemia, 3)))
    wyniki.sort(key=lambda t: (-min(t[0], 0.12), -min(t[1], 0.05), t[2]))
    for wy in wyniki[:pokaz]:
        print("  ", wy, flush=True)
    return wyniki


def _punkty_tarczy(i):
    TT = _TT()
    pt = TT.powierzchnia_glb(os.path.join(WYNIK, i + ".glb"))
    mg = os.path.join(WYNIK, TARCZE[i] + ".glb")
    return pt, (TT.powierzchnia_glb(mg, 0.06, 3000) if os.path.isfile(mg) else None)


def kontrole(ids, wynik):
    bg = _bg()
    zarejestruj(bg)
    out = {}
    for i in ids:
        if i in TARCZE:
            pt, pm = _punkty_tarczy(i)
            k = {"tarcza": kontrola_tarczy(i, pt, pm), "miecz_zestawu": TARCZE[i],
                 "przesuniecie": list(_przesuniecie_tarczy(i))}
        else:
            pk = []
            for v in wynik[i]["punkty"].values():
                pk += v
            k = bg.kontrola(i, pk)
            for v in k.values():
                v["czysto"] = v["odstep"] >= ZAPAS and v["ziemia"] >= 0.0
            if i in KOLCZANY:
                ik = i + "_kolczan"
                pq = []
                for v in wynik[ik]["punkty"].values():
                    pq += v
                kk = kontrola_kolczana(i, pq, pk)
                k = {"luk": k, "kolczan": kk, "kolczan_zaczep": {"zaczep": KOLCZAN_ZACZEP, "pos": KOLCZAN_POS,
                                                                    "rot": KOLCZAN_ROT}}
                with open(os.path.join(WYNIK, ik + ".json"), "w", encoding="utf-8", newline="\n") as f:
                    json.dump({"id": ik, "przedmiot": i, "glb": "swiat/postacie/wynik/bronie_gladkie/%s.glb" % ik,
                               "kosc": "UpperTorso", "zaczep": KOLCZAN_ZACZEP, "pos": list(KOLCZAN_POS),
                               "rot": list(KOLCZAN_ROT), "skala_modelu": KOLCZAN_SKALA,
                               "uwaga": "kołczan rusza się z tułowiem; łuk osobno w LeftGripAttachment (chwyt rodzaju luk)"},
                              f, ensure_ascii=False, indent=1)
        with open(os.path.join(WYNIK, i + "_kontrola.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(k, f, ensure_ascii=False, indent=1)
        out[i] = k
        s = podsumowanie(i, k)
        print("kontrola %s: min %+.3f, ziemia %+.3f, inne %s" % (i, s["min"], s["ziemia"], s["inne"]), flush=True)
    return out


def podsumowanie(i, k):
    """{min: najmniejszy odstęp w klipach wymaganych (ciało, miecz zestawu, kołczan), ziemia, inne: (klip, odstęp)
    najgorszego z pozostałych klipów, od_luku: kołczan–łuk}."""
    wym = wymagane(i)
    if "tarcza" in k:
        kl = k["tarcza"]

        def od(v):
            return min(v["odstep"], v["miecz"] if v["miecz"] is not None else 9.0)
    else:
        kl = k["luk"] if "luk" in k else k

        def od(v):
            return v["odstep"]
    w = [od(v) for n, v in kl.items() if n in wym]
    if "kolczan" in k:
        w += [v["odstep"] for n, v in k["kolczan"].items() if n in wym]
    inne = [(n, od(v)) for n, v in kl.items() if n not in wym]
    if "kolczan" in k:
        inne += [(n + " (kołczan)", v["odstep"]) for n, v in k["kolczan"].items() if n not in wym]
    return {"min": round(min(w), 3) if w else None, "ziemia": round(min(v["ziemia"] for n, v in kl.items() if n in wym), 3),
            "inne": min(inne, key=lambda t: t[1]) if inne else None,
            "od_luku": round(min(v["od_luku"] for v in k["kolczan"].values()), 3) if "kolczan" in k else None}


# =========================================================================== plansze
def _opis_kontroli(i, k):
    wym = wymagane(i)
    s = podsumowanie(i, k)
    if "tarcza" in k:
        kl = k["tarcza"]
        a = ", ".join("%s %+.2f / miecz %+.2f" % (n, v["odstep"], v["miecz"] if v["miecz"] is not None else 9)
                      for n, v in kl.items() if n in wym)
        linie = ["tarcza od ciała / od miecza zestawu (%s): %s; ziemia ≥ %.2f; przesunięcie jak w grze %s" % (
            TARCZE[i], a, s["ziemia"], tuple(k["przesuniecie"]))]
    elif "luk" in k:
        a = ", ".join("%s %+.2f" % (n, v["odstep"]) for n, v in k["luk"].items() if n in wym)
        b = ", ".join("%s %+.2f" % (n, v["odstep"]) for n, v in k["kolczan"].items() if n in wym)
        linie = ["łuk od ciała: %s; ziemia ≥ %.2f" % (a, s["ziemia"]),
                 "kołczan od ciała: %s; od łuku ≥ %.2f studa" % (b, s["od_luku"])]
    else:
        a = ", ".join("%s %+.2f" % (n, v["odstep"]) for n, v in k.items() if n in wym)
        linie = ["odstęp od ciała: %s studa; ziemia ≥ %.2f" % (a, s["ziemia"])]
    if s["inne"]:
        linie.append("pozostałe klipy (informacyjnie): najgorszy %s %+.2f" % s["inne"])
    return linie


def plansza(i, tmp, kontr, troj):
    from PIL import Image, ImageDraw
    bg = _bg()
    fn, fb, fs = bg._czcionki()
    K, KH = 440, 450
    pan = [("Ikona z UI", _ik(i) + ".png"), ("Model — przód", "%s_przod.png" % i), ("Model — bok", "%s_bok.png" % i),
           ("Model — 3/4", "%s_trzy_czwarte.png" % i)]
    if i in KOLCZANY:
        pan[2] = ("Kołczan — 3/4", "%s_kolczan_trzy_czwarte.png" % i)
    z = " + " + NAZWY[TARCZE[i]] if i in TARCZE else ""
    pan += [("Kot — spoczynek (%s)%s" % (AKTORZY[i]["spoczynek"][0], z), "%s_kot_spoczynek.jpg" % i),
            ("Kot — chód (%s)" % CHOD[i][0], "%s_kot_chod.jpg" % i),
            ("Kot — atak (%s, kl. %d)" % AKTORZY[i]["atak"], "%s_kot_atak.jpg" % i),
            ("Kot — z tyłu" + (" (kołczan)" if i in KOLCZANY else ""), "%s_kot_tyl.jpg" % i)]
    W, H = 4 * K, 70 + 2 * (KH + 40) + 120
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((18, 14), "%s (%s) — model gładki z nowej ikony, stare bronie zestawów" % (NAZWY[i], i), font=fb,
            fill="#ffffff")
    for n, (podpis, plik) in enumerate(pan):
        x0, y0 = (n % 4) * K, 70 + (n // 4) * (KH + 40)
        dr.rounded_rectangle((x0 + 8, y0, x0 + K - 8, y0 + KH + 30), radius=12, fill="#2c2540")
        dr.text((x0 + 20, y0 + 6), podpis[:44], font=fs, fill="#ffffff")
        sc = plik if os.path.isabs(plik) else os.path.join(tmp, plik)
        if os.path.isfile(sc):
            bg._wklej(im, Image.open(sc).convert("RGBA"), x0 + 16, y0 + 38, K - 32, KH - 14)
    linie = ["%s trójkątów (%s)" % (sum(troj.values()), ", ".join("%s %d" % (k, v) for k, v in troj.items()))]
    linie += _opis_kontroli(i, kontr)
    for n, l in enumerate(linie[:4]):
        dr.text((18, H - 114 + 26 * n), l[:210], font=fn, fill="#cfc6e6")
    cel = os.path.join(WYNIK, i + "_plansza.jpg")
    im.save(cel, quality=90)
    return cel


def zbiorcza_serii(wd):
    """Plansza zbiorcza 20 sztuk: z plansz sztuk wycięte ikona | 3/4 | kot w spoczynku | kot w ataku, dwie kolumny
    sztuk, podpis z trójkątami i najmniejszym odstępem."""
    from PIL import Image, ImageDraw
    bg = _bg()
    fn, fb, fs = bg._czcionki()
    K, KH, PL_K, PL_KH = 236, 246, 440, 450
    ids = [i for i in BRONIE if os.path.isfile(os.path.join(WYNIK, i + "_plansza.jpg"))]
    W1 = 4 * K + 20
    rz = (len(ids) + 1) // 2
    H = 64 + rz * (KH + 40)
    im = Image.new("RGB", (2 * W1, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 12), "Stare bronie zestawów — %d modeli gładkich z nowych ikon (ikona | 3/4 | kot w spoczynku | w ataku)"
            % len(ids), font=fb, fill="#ffffff")
    for n, i in enumerate(ids):
        pl = Image.open(os.path.join(WYNIK, i + "_plansza.jpg")).convert("RGB")
        x0, y0 = (n // rz) * W1, 56 + (n % rz) * (KH + 40)
        e = wd.get(i, {})
        m = e.get("margines_min")
        t = e.get("trojkaty", {}).get("razem", "?")
        dr.text((x0 + 10, y0), ("%s · %s tr. · min. odstęp %+.2f" % (NAZWY[i], t, m) if m is not None
                                else "%s · %s tr." % (NAZWY[i], t))[:80], font=fs, fill="#ffffff")
        for c, pn in enumerate((0, 3, 4, 6)):
            px, py = (pn % 4) * PL_K + 16, 70 + (pn // 4) * (PL_KH + 40) + 38
            ob = pl.crop((px, py, px + PL_K - 32, py + PL_KH - 14))
            ob.thumbnail((K - 6, KH - 6))
            im.paste(ob, (x0 + 8 + c * K + (K - 6 - ob.width) // 2, y0 + 32))
    os.makedirs(PILOT, exist_ok=True)
    cel = os.path.join(PILOT, "plansza_seria.jpg")
    im.save(cel, quality=86)
    return cel


# =========================================================================== dane wdrożenia
def _trojkaty_siatek(glb):
    import struct
    with open(glb, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    return {m["name"]: sum(j["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"]) for m in j["meshes"]}


def _rel(p):
    return os.path.relpath(p, REPO).replace(os.sep, "/")


def _wczytaj(p):
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return None


def wdrozenie():
    """stare_zestawy_wdrozenie.json (format jak legendy_wdrozenie.json / tarcze_wdrozenie.json): dla każdej z 20 sztuk
    GLB, siatki i trójkąty, chwyt kota (rodzaj, zaczep, pos, obrót, pochylenie), rodzaj ruchu, slot, efekty kosturów,
    cięciwa i kołczan łuków, przesunięcie tarcz z danych gry, kontrola odstępu i plansza."""
    bg = _bg()
    zarejestruj(bg)
    wd = {}
    for i in BRONIE:
        glb = os.path.join(WYNIK, i + ".glb")
        if not os.path.isfile(glb):
            continue
        tr = _trojkaty_siatek(glb)
        k = _wczytaj(os.path.join(WYNIK, i + "_kontrola.json")) or {}
        zaczep, pos, rot = bg.korekta(i)
        sw = sum(v for n, v in tr.items() if n.startswith("Swiec_"))
        kraina = next((kr for kr in ("las", "bagno", "dzungla") if "_%s_" % kr in i), None)
        e = {"id": i, "nazwa": NAZWY[i], "klasa": KLASY[i], "zestaw": i[:i.rfind("_")], "kraina": kraina,
             "rzadkosc": "zestaw", "slot": "OffHand" if i in TARCZE else "Weapon", "rodzaj": RODZAJE[i],
             "glb": _rel(glb), "ikona": "assets/processed/BronieStareZestawy/%s.png" % i,
             "plansza": _rel(os.path.join(WYNIK, i + "_plansza.jpg")),
             "efekty_json": _rel(os.path.join(WYNIK, i + "_efekty.json")) if i in KOSTURY else None,
             "siatki": tr, "trojkaty": {"czesc_stala": sum(tr.values()) - sw, "swiecace": sw, "razem": sum(tr.values())}}
        c = {"rodzaj": AKTORZY[i]["chwyt"], "aktor": AKTORZY[i]["aktor"], "zaczep": zaczep,
             "lapa": "lewa" if zaczep == "LeftGripAttachment" else "prawa", "pos": [_r(v) for v in pos],
             "obrot": [_r(v, 2) for v in rot], "pochylenie": list(POCHYLENIE[i]) if i in POCHYLENIE else None}
        if i in TARCZE:
            from swiat.postacie import tarcze_gra as TG
            d = _przesuniecie_tarczy(i)
            c["rot"] = c["obrot"]
            c["uwaga"] = ("GLB: lico +Z, (0, 0, 0) = środek łapy na przedramieniu, przedramię wzdłuż +Y; w grze pos i rot "
                          "z przesunięciem i pochyleniem w łapie z tarcze_gra (kot_tarczy; pole kot)")
            e["przesuniecie"] = list(d)
            e["pochylenie_w_lapie"] = list(TG.POCHYLENIE_W_LAPIE.get(i, TG.POCHYLENIE_W_LAPIE_DOM))
            e["miecz_zestawu"] = TARCZE[i]
            kpos, krot = TG.kot_tarczy(pos, rot, i)
            e["kot"] = {"zaczep": zaczep, "pos": kpos, "rot": krot}
        else:
            e["kot"] = {"zaczep": zaczep, "pos": c["pos"], "rot": c["obrot"]}
        e["chwyt"] = c
        if i in KOLCZANY:
            cc = _wczytaj(os.path.join(WYNIK, i + "_cieciwa.json"))
            if cc:
                cc = dict(cc, plik=_rel(os.path.join(WYNIK, i + "_cieciwa.json")),
                          punkty={"Cieciwa_Gora": cc["gora"], "Cieciwa_Dol": cc["dol"], "Cieciwa_Srodek": cc["srodek"]})
            e["cieciwa"] = cc
            kj = _wczytaj(os.path.join(WYNIK, i + "_kolczan.json")) or {}
            kg = os.path.join(WYNIK, i + "_kolczan.glb")
            e["kolczan"] = dict(kj, plik=_rel(os.path.join(WYNIK, i + "_kolczan.json")),
                                trojkaty=sum(_trojkaty_siatek(kg).values()) if os.path.isfile(kg) else None)
        if i in KOSTURY:
            ef = _wczytaj(os.path.join(WYNIK, i + "_efekty.json")) or {}
            e["efekty"] = ef.get("efekty")
            e["kolor_efektu"] = ef.get("kolor_efektu")
        if k:
            s = podsumowanie(i, k)
            kl = k.get("tarcza") or k.get("luk") or k
            e["kontrola"] = {n: {kk: v[kk] for kk in ("odstep", "bryla", "klatka", "ziemia", "miecz", "czysto") if kk in v}
                             for n, v in kl.items()}
            if "kolczan" in k:
                e["kontrola_kolczana"] = {n: {kk: v[kk] for kk in ("odstep", "bryla", "od_luku", "czysto")}
                                          for n, v in k["kolczan"].items()}
            e["klipy_wymagane"] = list(wymagane(i))
            e["margines_min"] = s["min"]
            e["ziemia_min"] = s["ziemia"]
            e["inne_klipy_najgorszy"] = list(s["inne"]) if s["inne"] else None
            e["czysto"] = s["min"] is not None and s["min"] >= ZAPAS and s["ziemia"] >= 0.0
        wd[i] = e
    with open(os.path.join(WYNIK, "stare_zestawy_wdrozenie.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(wd, f, ensure_ascii=False, indent=1)
    return wd


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import tempfile
    co = argv[0] if argv else "wszystko"
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    tmp = argv[argv.index("--tmp") + 1] if "--tmp" in argv else tempfile.mkdtemp(prefix="stare_bronie_")
    os.makedirs(tmp, exist_ok=True)
    print("renders:", tmp)
    if co == "opisy":                                        # bez Blendera: tylko czy opisy się budują
        for i in ids:
            d = BRONIE[i]()
            print(i, len(d["czesci"]), "części", "| kołczan %d części" % len(KOLCZANY[i]()["czesci"]) if i in KOLCZANY else "")
        return 0
    if co == "pochylenie":                                   # tarcze: przeszukanie pochyleń (przesunięcie jak w grze)
        siatka = ((10, 20, 30), (0, 10, 20), (140, 155, 170), (0,))
        import itertools
        for i in ids:
            if i not in TARCZE:                              # broń w łapie: punkty siatki z wyniku Blendera (tmp)
                with open(os.path.join(tmp, "wynik_stare.json"), encoding="utf-8") as f:
                    wy = json.load(f)
                pk = []
                for v in wy[i]["punkty"].values():
                    pk += v
                print(i, flush=True)
                szukaj_pochylenia_broni(i, pk)
                continue
            pt, pm = _punkty_tarczy(i)
            wyn = []
            for poch in itertools.product(*siatka):
                k = kontrola_tarczy(i, pt, pm, n_max=900, pochylenie=poch)
                s = podsumowanie(i, {"tarcza": k})
                wyn.append((s["min"], s["inne"][1] if s["inne"] else 9.0, poch))
            wyn.sort(key=lambda t: (-min(t[0], 0.12), -t[1]))
            print(i, wyn[:6], flush=True)
        return 0
    if co in ("wdrozenie", "seria"):
        wd = wdrozenie()
        print("wdrożenie:", len(wd), "sztuk")
        print("seria:", zbiorcza_serii(wd))
        return 0
    if co in ("wszystko", "buduj"):
        wynik = buduj(ids, tmp)
    else:
        with open(os.path.join(tmp, "wynik_stare.json"), encoding="utf-8") as f:
            wynik = json.load(f)
    kontr = kontrole(ids, wynik)
    for i in ids:
        t = dict(wynik[i]["trojkaty"])
        if i in KOLCZANY:
            t.update(wynik[i + "_kolczan"]["trojkaty"])
        print(i, t, "|", plansza(i, tmp, kontr[i], t))
        for l in _opis_kontroli(i, kontr[i]):
            print("   ", l)
    return 0


# =========================================================================== część Blendera (ten plik jako skrypt)
def _blender_main():
    import argparse
    sys.path.insert(0, TU)
    sys.path.insert(0, os.path.join(TU, "biblioteka"))
    from mathutils import Matrix, Vector
    import blender_postac as BP
    import bronie_gladkie_unique_blender as UB
    C3 = BP.C3

    def kot(k):
        with open(k["plik_pakietu"], encoding="utf-8") as f:
            pak = json.load(f)
        d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
        BP.nowa_scena(30)
        m = BP.zbuduj_postac(d, k["tmp"])
        for o in list(m["akc"]):
            if o.name.startswith(k["akcesorium"]):
                m["render"].remove(o)
                bpy.data.objects.remove(o)
        wszystkie = []
        for g in k["glby"]:
            przed = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=g["glb"])
            nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
            for o in bpy.data.objects:
                if o not in przed and o not in nowe:
                    bpy.data.objects.remove(o)
            bpy.context.view_layer.update()
            M = (C3 @ Matrix(g["R0"]) @ BP.C3T).to_4x4()
            for w in nowe:
                mw = w.matrix_world.copy()
                w.parent = None
                w.matrix_world = Matrix.Translation(C3 @ Vector(g["t0"])) @ M @ mw
                BP.przypnij(w, m["arm"], g["kosc"])
                w.matrix_parent_inverse = Matrix.Identity(4)
            wszystkie += nowe
        sc = bpy.context.scene
        BP.przygotuj_render(sc, 32)
        BP.ustaw_akcje(m["arm"], m["akcje"][k["klip"]])
        f = float(k["klatka"])
        sc.frame_set(int(f), subframe=f - int(f))
        bpy.context.view_layer.update()
        model = m["render"] + wszystkie
        roz = max(BP.wymiary(BP.skrzynka(model)))
        BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))
        BP.podloze(max(8.0, roz * 3))
        BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.1, ogniskowa=BP.OGNISKOWA)
        BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
        UB.log("KOT", k["wyj"])

    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(argv)
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    wyj = opis["wyj"]
    os.makedirs(wyj, exist_ok=True)
    wynik = {}
    for d in opis.get("bronie", []):
        BP.nowa_scena(30)
        obs = UB.bron(d, wyj)
        glb = os.path.join(wyj, d["id"] + ".glb")
        UB.eksport(list(obs.values()), glb)
        wynik[d["id"]] = {"glb": glb, "trojkaty": {n: UB.B.trojkaty(o) for n, o in obs.items()},
                          "punkty": {n: UB.punkty_danych(o) for n, o in obs.items()},
                          "ujecia": UB.ujecia(d, list(obs.values()), opis.get("tmp", wyj))}
        UB.log("GLB", glb)
    if opis.get("bronie"):
        with open(os.path.join(opis.get("tmp", wyj), "bronie_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        kot(k)


if __name__ == "__main__":
    if W_BLENDERZE:
        _blender_main()
    else:
        sys.exit(main(sys.argv[1:]))
