# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — BAGNO: dziewięć broni setów Bagna metodą „bronie gładkie z ikon UI” i poprawiony Łuk Rechotka
(swiat/postacie/bronie_gladkie.py; Karol 3.12.2026 przyjął metodę po próbie trzech: „kierunek jest właściwy”).
Status: propozycja.

Szablony rodzin (jeden builder na rodzinę, broń ustawia tylko parametry i ozdoby z ikony — prośba Karola 3.12 o koszt):
  miecz(…)   — miecz, szabla, maczeta, szpada: klinga z sylwetki ikony wiersz po wierszu (zęby i ozdoby wystające
               z krawędzi odcina otwarcie 1D profilu), rękojeść z maski, chwyt w połowie rękojeści; jelec i ozdoby
               podaje broń (deska, kosz, ogon, zęby, sznurek…)
  luk(…)     — łęczysko wygięte w C: linia środkowa z ikony (pierwszy pas na prawo od cięciwy), wielomian przez
               wiersze ikony i KOŃCE CIĘCIWY (wygięcie z ikony — łęczysko dochodzi do cięciwy, nie biegnie obok niej),
               końcówki z ikony (refleks, suchy liść) albo zawijasy, cięciwa, owijka majdanu, wiązania; ozdoby broni
  kostur(…)  — kostur i wędka: drzewce z ikony wiersz po wierszu (albo dwa skręcone pasma), chwyt w ~42% długości
               od dołu (dół przy stopie), opcjonalne lustro X (głowica na zewnątrz prawej łapy, z dala od głowy kota);
               głowicę i ozdoby podaje broń
  proca_z_drewna — jedyna proca (konar w Y z linii środkowych ikony)
Każdy szablon zwraca opis dla bronie_gladkie_blender.py (format części: loft / obrot / kule). Moduł dopisuje się do
katalogu bronie_gladkie (BRONIE, AKTORZY, NAZWY, KLUCZE) przy jego imporcie — bronie_gladkie._dolacz_krainy.

    python -B swiat/postacie/bronie_gladkie.py wszystko --tylko bagno_miecz_z_wiosla,bagno_proca_z_drewna
    python -B swiat/postacie/bronie_gladkie_bagno.py zbiorcza     # jedna plansza wszystkich broni Bagna
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

BG = None                      # moduł bronie_gladkie (ustawia zarejestruj — bez importu w kółko)
N = 760
OBRYS = 5.0


def _bg():
    global BG
    if BG is None:
        from swiat.postacie import bronie_gladkie as _m
        BG = _m
    return BG


def _r(v, n=4):
    return round(float(v), n)


# =========================================================================== ikona: prostowanie i odczyt
def ikona_cala(klucz, czubek=(1.0, -1.0), kat=0.0, os_maski=None):
    """Jak bronie_gladkie.ikona, ale sylwetka wyśrodkowana według skrzynki (długie bronie z ciężkim końcem nie
    wychodzą poza płótno) i z dodatkowym obrotem `kat` (stopnie, + = zgodnie z zegarem w obrazie); `os_maski(im)` —
    maska pikseli, z której liczy się oś (np. sama klinga), zamiast całej sylwetki."""
    import cv2
    import numpy as np
    from PIL import Image
    im = np.array(Image.open(os.path.join(_bg().FOLDER_IKON, klucz + ".png")).convert("RGBA"))
    if im.shape[0] != 512:
        im = cv2.resize(im, (512, 512), interpolation=cv2.INTER_CUBIC)
    m = os_maski(im) if os_maski else im[..., 3] > 128
    ys, xs = np.nonzero(m)
    P = np.stack([xs, ys], 1).astype(float)
    c = P.mean(0)
    _w, v = np.linalg.eigh(np.cov((P - c).T))
    ax = v[:, 1]
    if np.dot(ax, czubek) < 0:
        ax = -ax
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), float(np.degrees(np.arctan2(ax[1], ax[0])) + 90 - kat), 1.0)
    W = 1400
    M[0, 2] += W / 2 - c[0]
    M[1, 2] += W / 2 - c[1]
    duzy = cv2.warpAffine(im, M, (W, W), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    ys, xs = np.nonzero(duzy[..., 3] > 128)
    cx, cy = (xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2
    return np.ascontiguousarray(duzy[cy - N // 2:cy + N // 2, cx - N // 2:cx + N // 2])


def odcinki(wiersz):
    """Ciągłe odcinki True w wierszu maski: [(x0, x1), …]."""
    import numpy as np
    kol = np.nonzero(wiersz)[0]
    if len(kol) == 0:
        return []
    przerwy = np.nonzero(np.diff(kol) > 2)[0]
    return [(int(o.min()), int(o.max())) for o in np.split(kol, przerwy + 1)]


def srodki(m, y0, y1, wybor="najdluzszy", x_od=None, x_do=None, min_dl=3, pomin=(), od_dolu=False):
    """Środek i szerokość wybranego odcinka maski wiersz po wierszu: (ys, xs, ws). wybor: najdluzszy / lewy / prawy /
    ciagly (najbliższy środkowi z poprzedniego wiersza). pomin = [(y0, y1), …] — wiersze zasłonięte ozdobami."""
    import numpy as np
    ys, xs, ws = [], [], []
    wiersze = range(int(y0), int(y1) + 1)
    for y in (reversed(wiersze) if od_dolu else wiersze):
        if any(a <= y <= b for a, b in pomin):
            continue
        od = [o for o in odcinki(m[y]) if o[1] - o[0] + 1 >= min_dl and (x_od is None or o[0] >= x_od)
              and (x_do is None or o[1] <= x_do)]
        if not od:
            continue
        if wybor == "lewy":
            o = min(od, key=lambda o: o[0])
        elif wybor == "prawy":
            o = max(od, key=lambda o: o[1])
        elif wybor == "ciagly" and xs:
            o = min(od, key=lambda o: abs((o[0] + o[1]) / 2.0 - xs[-1]))
            if abs((o[0] + o[1]) / 2.0 - xs[-1]) > 24:                 # skok na inną plamę (bąbel, ozdoba)
                continue
        else:
            o = max(od, key=lambda o: o[1] - o[0])
        ys.append(y)
        xs.append((o[0] + o[1]) / 2.0)
        ws.append(o[1] - o[0] + 1.0)
    if od_dolu:
        ys, xs, ws = ys[::-1], xs[::-1], ws[::-1]
    return np.array(ys, float), np.array(xs, float), np.array(ws, float)


def otwarcie_1d(v, w):
    """Otwarcie morfologiczne sygnału (min, potem max w oknie w): ścina wąskie wypustki w górę (zęby, sęki)."""
    import numpy as np
    v = np.asarray(v, float)
    p = w // 2

    def rmin(a):
        q = np.pad(a, p, mode="edge")
        return np.array([q[i:i + w].min() for i in range(len(a))])

    def rmax(a):
        q = np.pad(a, p, mode="edge")
        return np.array([q[i:i + w].max() for i in range(len(a))])
    return rmax(rmin(v))


def grzbiet(m):
    """Linia środkowa wydłużonej maski: najdłuższa droga w szkielecie (średnica drzewa, dwa przebiegi BFS) —
    [(x, y), …] i promienie (px, transformata odległości). Szybkie także dla szkieletów z pętlami."""
    import cv2
    import numpy as np
    from collections import deque
    sk = _bg()._zhang_suen(m)
    dist = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    pkt = set(zip(*np.nonzero(sk)))

    def bfs(start):
        poprz = {start: None}
        q = deque([start])
        ost = start
        while q:
            p = q.popleft()
            ost = p
            y, x = p
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    n = (y + dy, x + dx)
                    if (dy or dx) and n in pkt and n not in poprz:
                        poprz[n] = p
                        q.append(n)
        return ost, poprz
    a, _ = bfs(next(iter(pkt)))
    b, poprz = bfs(a)
    droga, p = [], b
    while p is not None:
        droga.append(p)
        p = poprz[p]
    return [(float(x), float(y)) for y, x in droga], [float(dist[y, x]) for y, x in droga]


def kula(r, n=10, y0=0.0):
    """Profil kuli (r, y) od dołu do góry — do części „obrot” (środek w y0)."""
    return [[_r(r * math.sin(math.pi * i / n)), _r(y0 - r * math.cos(math.pi * i / n))] for i in range(n + 1)]


def widok(*obroty):
    """Kąty (Roblox, stopnie) obrotu złożonego z kolejnych obrotów (pierwszy działa pierwszy) — ujęcia plansz."""
    from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz
    R = macierz_obrotu(0, 0, 0)
    for o in obroty:
        R = mnoz(macierz_obrotu(*o), R)
    return tuple(round(v, 2) for v in katy_z_macierzy(R))


def pierscien(c, e1, e2, R, n=28):
    """Punkty zamkniętego okręgu (środek c, osie e1, e2, promień R) — ostatni = pierwszy."""
    return [[_r(c[k] + R * (math.cos(2 * math.pi * i / n) * e1[k] + math.sin(2 * math.pi * i / n) * e2[k]))
             for k in range(3)] for i in range(n + 1)]


def pasy(od, do, n, ton, szer=0.5):
    """Reguły tonów: n równych pasów wzdłuż ułamka długości loftu (t) od `od` do `do`."""
    krok = (do - od) / float(n)
    return [{"ton": ton, "t": [_r(od + i * krok), _r(od + (i + szer) * krok)]} for i in range(n)]


def poludniki(n, ton, szer=8.0, przes=0.0):
    """Reguły tonów: n południków (pasy kąta przekroju loftu) — linie siatki wzdłuż."""
    return [{"ton": ton, "kat": [_r((przes + 360.0 * i / n - szer / 2) % 360), _r((przes + 360.0 * i / n + szer / 2) % 360)]}
            for i in range(n)]


def probki(n, krok):
    """Indeksy co `krok` z pierwszym i ostatnim."""
    idx = list(range(0, n, max(1, int(krok))))
    if idx[-1] != n - 1:
        idx.append(n - 1)
    return idx


def poprawka_skosu(xs, ys, ws):
    """Szerokość wiersza ukośnej gałęzi → szerokość prostopadła do gałęzi (cos kąta nachylenia)."""
    import numpy as np
    dx = np.gradient(np.asarray(xs, float))
    dy = np.gradient(np.asarray(ys, float))
    return np.asarray(ws, float) * np.abs(dy) / np.hypot(dx, dy).clip(1e-6)


def dlugosci(P):
    """Ułamki długości łamanej w jej punktach (0…1)."""
    d = [0.0]
    for i in range(1, len(P)):
        d.append(d[-1] + math.dist(P[i], P[i - 1]))
    return [v / (d[-1] or 1.0) for v in d]


def kulka(nazwa, srodek, r, ton, tony=None, kropki=None, segm=12, skala=None):
    cz = {"typ": "obrot", "nazwa": nazwa, "profil": kula(r, 8), "srodek": [_r(v) for v in srodek], "segm": segm,
          "ton": ton}
    if tony:
        cz["tony"] = tony
    if kropki:
        cz["kropki"] = kropki
    if skala:
        cz["skala"] = skala
    return cz


def rurka(nazwa, punkty, r, ton, tony=None, konce=("kopula", "kopula"), segm=8, szer=(0, 0, 1), **kw):
    cz = {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p] for p in punkty], "a": r, "b": r, "n": 2.0,
          "segm": segm, "szer": szer, "konce": list(konce), "ton": ton}
    if tony:
        cz["tony"] = tony
    cz.update(kw)
    return cz


# =========================================================================== lustro X (głowica na zewnątrz łapy)
def lustro(opis):
    """Odbicie broni w płaszczyźnie YZ (X → −X) z zachowaniem tonów: lofty (punkty, szer, kąty przekroju), bryły
    obrotowe (środek, obrót Roblox, kropki), metaballe (kule, kropki), reguły x i n."""
    def kat(k):
        return [_r((360.0 - k[1]) % 360), _r((360.0 - k[0]) % 360)]

    def tony(lst):
        wyn = []
        for r in lst or []:
            r = dict(r)
            if "kat" in r:
                r["kat"] = kat(r["kat"])
            if "x" in r:
                r["x"] = [-r["x"][1], -r["x"][0]]
            if "n" in r:
                r["n"] = [-r["n"][0]] + list(r["n"][1:])
            wyn.append(r)
        return wyn
    for cz in opis["czesci"]:
        if cz["typ"] == "loft":
            cz["punkty"] = [[-p[0], p[1], p[2]] for p in cz["punkty"]]
            sz = cz.get("szer", (1.0, 0.0, 0.0))
            cz["szer"] = [-sz[0], sz[1], sz[2]]
        elif cz["typ"] == "obrot":
            c = cz.get("srodek", (0, 0, 0))
            cz["srodek"] = [-c[0], c[1], c[2]]
            rx, ry, rz = cz.get("rot", (0, 0, 0))
            cz["rot"] = [rx, -ry, -rz]
            cz["kropki"] = [dict(k, kier=[-k["kier"][0], k["kier"][1], k["kier"][2]]) for k in cz.get("kropki", [])]
        elif cz["typ"] == "kule":
            nowe = []
            for k in cz["kule"]:
                k = list(k)
                k[0] = -k[0]
                if len(k) > 6:
                    k[6] = [k[6][0], -k[6][1], -k[6][2]]
                nowe.append(k)
            cz["kule"] = nowe
            cz["kropki"] = [dict(k, p=[-k["p"][0], k["p"][1], k["p"][2]]) for k in cz.get("kropki", [])]
        cz["tony"] = tony(cz.get("tony"))
    opis["ujecia"] = [dict(u, obrot=widok((0, 180, 0), u["obrot"])) for u in opis["ujecia"]]
    opis["lustro"] = True
    return opis


UJECIA_MIECZA = [{"nazwa": "przod", "obrot": (0, 0, -45), "kamera": (0.0, 0.3, 1.0)},
                 {"nazwa": "bok", "obrot": (0, 75, -45), "kamera": (0.0, 0.3, 1.0)},
                 {"nazwa": "trzy_czwarte", "obrot": (-35, -35, -40), "kamera": (0.0, 0.1, 1.0)}]
UJECIA_KOSTURA = [{"nazwa": "przod", "obrot": (0, 0, -40), "kamera": (0.0, 0.15, 1.0)},
                  {"nazwa": "bok", "obrot": (0, 80, -40), "kamera": (0.0, 0.15, 1.0)},
                  {"nazwa": "trzy_czwarte", "obrot": (-30, -40, -34), "kamera": (0.0, 0.1, 1.0)}]


def ujecia_luku():
    """Łuk jak na ikonie: cięciwa u góry z lewej, brzusiec w dół w prawo (płaszczyzna łuku YZ → ekran)."""
    return [{"nazwa": "przod", "obrot": widok((0, 90, 0), (0, 0, -45)), "kamera": (0.0, 0.1, 1.0)},
            {"nazwa": "bok", "obrot": (0, 0, -10), "kamera": (0.0, 0.12, 1.0)},
            {"nazwa": "trzy_czwarte", "obrot": widok((0, 60, 0), (0, 0, -40), (-20, 0, 0)), "kamera": (0.0, 0.1, 1.0)}]


# =========================================================================== SZABLON: miecz / szabla / maczeta / szpada
def miecz(id_, klucz, dlugosc, punkty, ozdoby=None, paleta=None, budzet=3500, os_maski=None, klinga=None,
          rekojesc=None):
    """Broń jednoręczna z ostrzem. `punkty(im, alfa)` → słownik wierszy ikony: y_top, y_dol (całość), y_k1 (dół
    klingi — wchodzi w jelec), y_h0, y_h1 (rękojeść), opcjonalnie m_klinga (maska klingi, domyślnie sylwetka),
    obrys_k (grubość konturu odejmowana od maski klingi), m_rek, obrys_r, y_g (chwyt), otwarcie (okno px — wypustki
    krawędzi klingi do ścięcia). klinga: {grubosc: (u nasady, u czubka) półgrubości, n, amin, tony, segm, krok};
    rekojesc: {tony(t0…1) lub funkcja(ctx), n, okno_x}. ozdoby(ctx) → lista części (jelec, kosz, zęby…)."""
    import numpy as np
    bg = _bg()
    klinga, rekojesc = dict(klinga or {}), dict(rekojesc or {})
    im = ikona_cala(klucz, os_maski=os_maski)
    alfa = im[..., 3] > 128
    P = punkty(im, alfa)
    y_top, y_dol = P["y_top"], P["y_dol"]
    s = dlugosc / float(y_dol - y_top)
    # ---- rękojeść: obwiednia wewnętrzna (wiszące sznurki, sęki wystają), chwyt w połowie
    m_rek = P.get("m_rek", alfa)
    o_r = P.get("obrys_r", OBRYS)
    yh, Lh, Rh = bg.profil_szerokosci(m_rek, P["y_h0"], P["y_h1"], okno_x=rekojesc.get("okno_x"), tol=3.0,
                                      zewnatrz=True)
    Lh, Rh = bg.wygladz(Lh, 7) + o_r, bg.wygladz(Rh, 7) - o_r
    xh = float(np.median((Lh + Rh) / 2))
    yg = P.get("y_g", (P["y_h0"] + P["y_h1"]) / 2.0)
    S = bg.Skala(s, xh, yg)
    # ---- klinga: wiersz po wierszu, wypustki krawędzi (zęby, ciernie) ścięte otwarciem 1D
    m_k = P.get("m_klinga", alfa)
    o_k = P.get("obrys_k", OBRYS)
    ys, Lk, Rk = [], [], []
    xc = None
    for y in range(int(P["y_k1"]), y_top + 1, -1):                       # od jelca w górę: ciągłość odcinka
        od = odcinki(m_k[y])
        if not od:
            continue
        o = max(od, key=lambda o: o[1] - o[0]) if xc is None else min(
            od, key=lambda o: 0 if o[0] - 3 <= xc <= o[1] + 3 else abs((o[0] + o[1]) / 2.0 - xc))
        ys.append(y)
        Lk.append(float(o[0]))
        Rk.append(float(o[1]))
        xc = (o[0] + o[1]) / 2.0
    ys, Lk, Rk = np.array(ys[::-1], float), np.array(Lk[::-1]), np.array(Rk[::-1])
    w_otw = P.get("otwarcie", 0)
    if w_otw:
        Rk = otwarcie_1d(Rk, w_otw)
        Lk = -otwarcie_1d(-Lk, w_otw)
    Lk, Rk = bg.wygladz(Lk, 7) + o_k, bg.wygladz(Rk, 7) - o_k
    xs, ws = (Lk + Rk) / 2.0, np.maximum(4.0, Rk - Lk)
    b0, b1 = klinga.get("grubosc", (0.06, 0.03))
    amin = klinga.get("amin", 0.012)
    pkt, a, b, n = [], [], [], []
    for i in probki(len(ys), klinga.get("krok", 7))[::-1]:                 # od jelca do czubka
        t = (ys[-1] - ys[i]) / float(ys[-1] - ys[0])
        aa = max(amin, S.d(ws[i] / 2.0))
        pkt.append(S.p(xs[i], ys[i]))
        a.append(_r(aa))
        b.append(_r(min(aa * klinga.get("b_do_a", 0.97), b0 + (b1 - b0) * t)))
        n.append(klinga.get("n", 2.5) if aa > 0.1 else klinga.get("n_waska", 2.0))
    czesci = [{"typ": "loft", "nazwa": "klinga", "punkty": pkt, "a": a, "b": b, "n": n,
               "segm": klinga.get("segm", 26), "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 1.0,
               "ton": klinga.get("ton", "klinga"), "tony": klinga.get("tony", []), "waga_budzetu": 1.2}]
    # ---- rękojeść
    yk = float(P["y_k1"])
    pr = [S.p((Lh[0] + Rh[0]) / 2, min(yk, P["y_h0"] - 2))]
    ar = [_r(max(0.04, S.d((Rh[0] - Lh[0]) / 2)))]
    for i in probki(len(yh), 6):
        pr.append(S.p((Lh[i] + Rh[i]) / 2, yh[i]))
        ar.append(_r(max(0.04, S.d((Rh[i] - Lh[i]) / 2))))
    ctx = {"im": im, "alfa": alfa, "S": S, "s": s, "P": P, "xh": xh, "yg": yg, "ys_k": ys, "xs_k": xs, "ws_k": ws,
           "Lk": Lk, "Rk": Rk, "yh": yh, "Lh": Lh, "Rh": Rh, "y0_rek": float(pr[0][1]), "pr": pr, "ar": ar}

    Y0, Y1 = S.y(min(yk, P["y_h0"] - 2)), S.y(yh[-1])

    def t_rek(y):                                                          # ułamek długości rękojeści w wierszu y
        return _r(min(1.0, max(0.0, (Y0 - S.y(y)) / max(1e-6, Y0 - Y1))))
    ctx["t_rek"] = t_rek
    tr = rekojesc.get("tony", [])
    if callable(tr):
        tr = tr(ctx)
    czesci.append({"typ": "loft", "nazwa": "rekojesc", "punkty": pr, "a": ar,
                   "b": [_r(v * rekojesc.get("b_do_a", 0.96)) for v in ar], "n": rekojesc.get("n", 2.0),
                   "segm": rekojesc.get("segm", 16), "szer": (1, 0, 0),
                   "konce": rekojesc.get("konce", ["plaski", "kopula"]), "kopula": 0.5,
                   "ton": rekojesc.get("ton", "rekojesc"), "tony": tr, "bez_decymacji": True})
    if ozdoby:
        czesci += ozdoby(ctx)
    return {"id": id_, "klucz": klucz, "paleta": paleta, "budzet": budzet, "czesci": czesci,
            "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": [dict(u) for u in UJECIA_MIECZA]}


# ---------------------------------------------------------------- Miecz z Wiosła
def miecz_z_wiosla():
    """Pióro wiosła (kontur z ikony, płaska deska z zaokrąglonymi brzegami, ciemniejszy prawy bok, słoje), żebro
    w osi pióra przechodzące w szyjkę, prosty jelec z deski, rękojeść owinięta niebieskim sznurkiem z wiszącym
    końcem (linia z maski koloru), drewniana głowica. Chwyt w połowie owijki."""
    import numpy as np
    bg = _bg()
    nieb_m = {}

    def punkty(im, alfa):
        ys_a = np.nonzero(alfa.any(1))[0]
        y_top, y_dol = int(ys_a.min()), int(ys_a.max())
        L = y_dol - y_top
        szer = alfa.sum(1)
        a0, a1 = int(y_top + 0.5 * L), int(y_top + 0.62 * L)
        y_szyj = a0 + int(np.argmin(szer[a0:a1]))
        yj0 = next(y for y in range(y_szyj, y_dol) if szer[y] > 110)
        yj1 = next(y for y in range(yj0, y_dol) if szer[y] <= 110) - 1
        nieb = bg.maska(im, h=(195, 235), s=(0.3, 1.0), v=(0.25, 1.0), domknij=2)
        nieb_m["m"] = nieb
        xs = np.nonzero(alfa[yj1 + 6])[0]
        xh = (xs.min() + xs.max()) / 2.0
        w = [y for y in range(yj1, y_dol) if nieb[y, int(xh) - 8:int(xh) + 8].sum() > 6]
        return {"y_top": y_top, "y_dol": y_dol, "y_k1": yj0 + 8, "y_h0": yj1 + 2, "y_h1": y_dol - 2,
                "y_szyj": y_szyj, "yj0": yj0, "yj1": yj1, "y_w0": min(w), "y_w1": max(w), "y_g": (min(w) + max(w)) / 2.0}

    def tony_rek(c):
        P = c["P"]
        t0, t1 = c["t_rek"](P["y_w0"]), c["t_rek"](P["y_w1"])
        return ([{"ton": "sznur", "t": [t0, t1]}] + pasy(t0 + 0.02, t1 - 0.02, 7, "sznur_ciemny", 0.28) +
                [{"ton": "sznur_jasny", "kat": [150, 200], "t": [t0, t1]},
                 {"ton": "drewno_jasne", "kat": [150, 200], "t": [_r(t1 + 0.01), 1.0]},
                 {"ton": "ciecie", "koniec": True, "t": [0.5, 1.0]}])

    def ozdoby(c):
        S, P, alfa = c["S"], c["P"], c["alfa"]
        wyn = []
        # żebro w osi pióra: z szyjki w górę do ok. 43% wysokości pióra
        y_szyj = P["y_szyj"]
        y_sp = y_szyj - 0.43 * (y_szyj - P["y_top"])
        x_sz = float(np.interp(y_szyj, c["ys_k"], c["xs_k"]))
        a_sz = S.d(float(np.interp(y_szyj, c["ys_k"], c["ws_k"])) / 2.0)
        wyn.append({"typ": "loft", "nazwa": "zebro", "punkty": [S.p(x_sz, y_szyj + 8), S.p(x_sz + 1, (y_szyj + y_sp) / 2),
                                                               S.p(x_sz + 2, y_sp)],
                    "a": [_r(a_sz * 0.9), _r(a_sz * 0.55), 0.02], "b": [_r(a_sz * 0.9), 0.07, 0.056], "n": 2.0,
                    "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 1.0, "ton": "drewno",
                    "tony": [{"ton": "drewno_jasne", "kat": [160, 220]}, {"ton": "drewno_ciemne", "kat": [340, 20]}]})
        # jelec: deska w poprzek
        yj0, yj1 = P["yj0"], P["yj1"]
        yjc = (yj0 + yj1) / 2.0
        xs_j = np.nonzero(alfa[int(yjc)])[0]
        xj0, xj1 = xs_j.min() + OBRYS + 2, xs_j.max() - OBRYS - 2
        aj = max(0.035, S.d((yj1 - yj0) / 2.0 - OBRYS))
        wyn.append({"typ": "loft", "nazwa": "jelec", "punkty": [S.p(xj0, yjc), S.p((xj0 + xj1) / 2, yjc), S.p(xj1, yjc)],
                    "a": _r(aj), "b": 0.085, "n": 3.2, "segm": 20, "szer": (0, 1, 0), "konce": ["plaski", "plaski"],
                    "ton": "drewno", "tony": [{"ton": "drewno_jasne", "ny": [0.6, 1.0]},
                                             {"ton": "drewno_ciemne", "ny": [-1.0, -0.6]},
                                             {"ton": "ciecie", "koniec": True}]})
        # wiszący koniec sznurka: niebieskie piksele na prawo od rękojeści, środek w każdej kolumnie
        nieb = nieb_m["m"]
        yr0, y_dol = P["yj1"], P["y_dol"]
        xr = float(c["Rh"].max()) + OBRYS + 3
        kol = [(x, float(np.nonzero(nieb[yr0:y_dol, x])[0].mean()) + yr0) for x in range(int(xr), N - 2)
               if nieb[yr0:y_dol, x].sum() >= 3]
        if len(kol) > 4:
            xsn = np.array([k[0] for k in kol], float)
            ysn = bg.wygladz(np.array([k[1] for k in kol]), 5)
            ps = [S.p(c["xh"] + 10, ysn[0] - 4, 0.02)] + [S.p(xsn[i], ysn[i], 0.02 + 0.01 * i / len(xsn))
                                                         for i in probki(len(xsn), 6)]
            wyn.append(rurka("koniec sznurka", ps, 0.019, "sznur", [{"ton": "sznur_jasny", "kat": [60, 120]}],
                             konce=("plaski", "kopula")))
        return wyn
    paleta = {"klinga": "B27A4F", "drewno": "B27A4F", "drewno_jasne": "D49A62", "drewno_ciemne": "7E5348",
              "sloj": "93624A", "ciecie": "EBB176", "sznur": "547FB9", "sznur_jasny": "6FB0E6", "sznur_ciemny": "3B5688"}
    return miecz("bagno_miecz_z_wiosla", "Bron_Bagno1_Wojownik", 2.6, punkty, ozdoby, paleta, budzet=3000,
                 klinga={"grubosc": (0.062, 0.046), "n": 2.5, "segm": 26,
                         "tony": [{"ton": "drewno_ciemne", "kat": [330, 30]}, {"ton": "drewno_jasne", "kat": [165, 195]},
                                  {"ton": "sloj", "kat": [234, 241]}, {"ton": "sloj", "kat": [298, 303]},
                                  {"ton": "sloj", "kat": [62, 68]}, {"ton": "sloj", "kat": [118, 124]}]},
                 rekojesc={"ton": "drewno", "tony": tony_rek})


# ---------------------------------------------------------------- Komarza Szpada
def _maska_klingi(im):
    """Klinga szpady: największa wydłużona szara składowa (oś prostowania ikony — kosz przechyla oś sylwetki)."""
    import cv2
    import numpy as np
    _H, Sa, V = _bg().hsv(im)
    m = ((im[..., 3] > 128) & (Sa < 0.12) & (V > 0.3)).astype(np.uint8)
    n, lab, st, _c = cv2.connectedComponentsWithStats(m, 8)
    i = 1 + int(np.argmax([math.hypot(st[j, 2], st[j, 3]) for j in range(1, n)]))
    return lab == i


def komarza_szpada():
    """Cienka klinga o przekroju rombu (jasny lewy płaz), kosz z wikliny — kopuła z obwiedni ikony ze splotem
    (pierścienie i południki), jasny brzeg; kabłąk z wikliny (szkielet maski koloru) z białą siatką rozpiętą do
    rękojeści (sznurki siatki przez panel), skórzana rękojeść w pasy, kulka głowicy. Chwyt w połowie rękojeści."""
    import numpy as np
    bg = _bg()
    M = {}

    def punkty(im, alfa):
        _H, _S, V = bg.hsv(im)
        ys_a = np.nonzero(alfa.any(1))[0]
        y_top, y_dol = int(ys_a.min()), int(ys_a.max())
        wik = bg.maska(im, h=(18, 48), s=(0.28, 0.8), v=(0.45, 1.0), domknij=2)
        sw = wik.sum(1)
        y_c0 = min(y for y in range(y_top, y_dol) if sw[y] > 8)
        y_rim = max(y for y in range(y_c0, y_c0 + 140) if sw[y] > 100)
        kl = _maska_klingi(im)
        ys_k = np.nonzero(kl.any(1))[0]
        xb = float(np.median([np.nonzero(kl[y])[0].mean() for y in ys_k[len(ys_k) // 3:]]))
        skora = bg.maska(im, h=(0, 32), s=(0.3, 0.85), v=(0.15, 0.7), okno=(int(xb) - 40, y_rim, int(xb) + 18, y_dol),
                         domknij=3)
        ys_s = np.nonzero(skora.sum(1) > 4)[0]
        M.update(wik=wik, xb=xb, V=V)
        return {"y_top": y_top, "y_dol": y_dol, "y_k1": y_c0 + 14, "y_h0": int(ys_s.min()) + 2,
                "y_h1": int(ys_s.max()), "y_c0": y_c0, "y_rim": y_rim, "m_rek": skora, "obrys_r": -1.0}

    def ozdoby(c):
        S, P = c["S"], c["P"]
        wik, xh = M["wik"], c["xh"]
        wyn = []
        y_c0, y_rim = P["y_c0"], P["y_rim"]
        # kosz: kopuła z obwiedni (przekrój kołowy), splot = pierścienie i południki
        # kopuła: szerokość brzegu i wysokość z ikony, kształt superelipsy (płaska kopuła jak na ikonie)
        xr_ = np.nonzero(wik[int(y_rim) - 3])[0]
        R_rim, x_rim = (xr_.max() - xr_.min()) / 2.0 + 1, (xr_.max() + xr_.min()) / 2.0
        H_k = float(y_rim - y_c0)
        pk, rk = [], []
        for u in np.linspace(0.0, 0.96, 11):
            pk.append(S.p(x_rim + (xh - x_rim) * u, y_rim - u * H_k))
            rk.append(_r(max(0.03, S.d(R_rim * (1 - u ** 2.4) ** (1 / 2.4)))))
        wyn.append({"typ": "loft", "nazwa": "kosz", "punkty": pk, "a": rk, "b": rk, "n": 2.0, "segm": 32,
                    "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 0.9, "ton": "wiklina",
                    "tony": (pasy(0.05, 0.95, 5, "wiklina_ciemna", 0.22) + poludniki(12, "wiklina_ciemna", 9.0) +
                             [{"ton": "wiklina_jasna", "kat": [200, 250], "bez_konca": True},
                              {"ton": "wiklina_ciemna", "koniec": True, "t": [0.0, 0.1]}]),
                    "bez_decymacji": True})
        wyn.append(rurka("brzeg kosza", pierscien(pk[0], (1, 0, 0), (0, 0, 1), rk[0], 30), 0.03, "wiklina_jasna",
                         [{"ton": "wiklina", "ny": [-1.0, -0.3]}], konce=("otwarty", "otwarty"), szer=(0, 1, 0)))
        # kabłąk: linia środkowa wikliny pod brzegiem kosza
        kab = wik & (np.arange(N)[None, :] > xh - 10) & (np.arange(N)[:, None] > y_rim + 6)
        kab = bg.najwieksza(kab)
        Pk, Rr = grzbiet(kab)
        if Pk[0][1] > Pk[-1][1]:
            Pk, Rr = Pk[::-1], Rr[::-1]
        Pk2 = bg.przepr(bg.chaikin(Pk, 1), 10)
        Rr2 = np.interp(np.linspace(0, 1, len(Pk2)), np.linspace(0, 1, len(Rr)), bg.wygladz(Rr, 7))
        pkab = [S.p(Pk2[0][0], y_rim - 2)] + [S.p(x, y) for x, y in Pk2]
        rkab = [0.03] + [_r(max(0.022, S.d(r + 1.0))) for r in Rr2]
        wyn.append({"typ": "loft", "nazwa": "kablak", "punkty": pkab, "a": rkab, "b": rkab, "n": 2.0, "segm": 10,
                    "szer": (0, 0, 1), "konce": ["plaski", "kopula"], "ton": "wiklina",
                    "tony": [{"ton": "wiklina_jasna", "kat": [60, 120]}] + pasy(0.0, 1.0, 9, "wiklina_ciemna", 0.18)})
        # głowica: kulka pod rękojeścią
        yh1, y_dol = P["y_h1"], P["y_dol"]
        rg = S.d((y_dol - yh1 - 4) / 2.0 - 2)
        wyn.append(kulka("glowica", S.p(c["Lh"][-1] / 2 + c["Rh"][-1] / 2, (yh1 + 4 + y_dol) / 2.0), max(0.06, rg),
                         "glowica", [{"ton": "glowica_cien", "ny": [-1.0, -0.35]}],
                         [{"kier": [-0.5, 0.6, 0.6], "r": 25, "ton": "glowica_jasna"}]))
        # siatka: panel między rękojeścią a kabłąkiem + sznurki siatki przez panel
        xl = float(np.median(c["Rh"])) - 1
        wiersze = []
        for y in range(int(y_rim) + 4, int(yh1) + 6, 4):
            xr = [x for x in np.nonzero(kab[y])[0] if x > xl + 6]
            if xr:
                wiersze.append((y, xl, float(min(xr)) + 3))
        if len(wiersze) > 3:
            wyn.append({"typ": "loft", "nazwa": "siatka", "punkty": [S.p((l + r) / 2.0, y) for y, l, r in wiersze],
                        "a": [_r(S.d((r - l) / 2.0)) for y, l, r in wiersze], "b": 0.01, "n": 2.0, "segm": 12,
                        "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "siatka",
                        "tony": [{"ton": "siatka_cien", "kat": [30, 150]}]})
            sz = []
            for xv in np.arange(xl + 14, max(r for _y, _l, r in wiersze) - 4, 18):
                seg = [(xv, y) for y, l, r in wiersze if l < xv < r - 2]
                if len(seg) >= 2:
                    sz.append([S.p(x, y) for x, y in seg])
            for y, l, r in wiersze[2::4]:
                sz.append([S.p(l, y), S.p(r - 2, y)])
            for i, ps in enumerate(sz):
                wyn.append(rurka("sznurek siatki %d" % i, ps, 0.014, "siatka_ciemna", konce=("plaski", "plaski"),
                                 segm=5))
        return wyn
    paleta = {"stal": "C3C8D4", "stal_jasna": "F2F4F8", "stal_cien": "8B90A2",
              "wiklina": "CFA06A", "wiklina_jasna": "E9C68E", "wiklina_ciemna": "6E4E33",
              "skora": "7A5040", "skora_jasna": "9A6A52", "skora_ciemna": "4A2E24",
              "siatka": "F5F5F2", "siatka_cien": "C9CBD2", "siatka_ciemna": "3A3431",
              "glowica": "D8D8DE", "glowica_cien": "8F8E98", "glowica_jasna": "FBFBFD"}
    return miecz("bagno_komarza_szpada", "Bron_Bagno3_Wojownik", 2.7, punkty, ozdoby, paleta, budzet=3800,
                 os_maski=_maska_klingi,
                 klinga={"grubosc": (0.02, 0.006), "b_do_a": 0.42, "n": 1.5, "n_waska": 1.5, "amin": 0.014,
                         "segm": 12, "krok": 12, "ton": "stal",
                         "tony": [{"ton": "stal_jasna", "kat": [95, 265]}, {"ton": "stal_cien", "kat": [345, 15]}]},
                 rekojesc={"ton": "skora", "segm": 14, "konce": ["plaski", "plaski"],
                           "tony": pasy(0.05, 0.95, 6, "skora_ciemna", 0.3) + [{"ton": "skora_jasna", "kat": [160, 200]}]})


# ---------------------------------------------------------------- Zębata Szabla Kłodokłapa
def zebata_szabla():
    """Klinga z kłody (kontur z ikony, zęby i ciernie ścięte z krawędzi otwarciem 1D, sztych zagięty w lewo),
    kora w pasy z jasnym pasem wzdłuż prawej krawędzi; zęby z plam ikony (stożki skierowane jak na ikonie); kabłąk
    z ogona krokodyla (linia środkowa i grubość z maski koloru, łuski w pasy, jaśniejszy wierzch), złote ćwieki
    z plam ikony; rękojeść z ciemnego drewna. Chwyt w połowie widocznej rękojeści."""
    import numpy as np
    bg = _bg()
    M = {}

    def punkty(im, alfa):
        _H, Sa, V = bg.hsv(im)
        ys_a = np.nonzero(alfa.any(1))[0]
        y_top, y_dol = int(ys_a.min()), int(ys_a.max())
        ziel = bg.najwieksza(bg.maska(im, h=(55, 115), s=(0.25, 1.0), v=(0.2, 1.0), domknij=5))
        zab = bg.maska(im, h=(20, 65), s=(0.04, 0.42), v=(0.72, 1.0))
        zolty = bg.maska(im, h=(35, 65), s=(0.45, 1.0), v=(0.55, 1.0), otworz=1)
        yz = np.nonzero(ziel.any(1))[0]
        y_g0 = int(yz.min())
        # kolumna rękojeści: tuż pod jelcem, środek klingi
        xs0 = np.nonzero(alfa[y_g0 - 10] & ~ziel[y_g0 - 10])[0]
        xk = (xs0.min() + xs0.max()) / 2.0
        kol = ziel[:, int(xk) - 6:int(xk) + 6].any(1)
        pasy_z = [y for y in range(y_g0, y_dol) if kol[y]]
        y_bar1 = max(y for y in pasy_z if y < y_g0 + 0.45 * (y_dol - y_g0))
        dolne = [y for y in pasy_z if y > y_bar1 + 20]
        y_h1 = (min(dolne) - 1) if dolne else y_dol - 4
        M.update(ziel=ziel, zab=zab, zolty=zolty)
        m_rek = alfa & ~ziel & (V > 0.1) & (np.arange(N)[None, :] < xk + 32)
        return {"y_top": y_top, "y_dol": y_dol, "y_k1": y_g0 + 22, "y_h0": y_bar1 + 2, "y_h1": y_h1,
                "m_klinga": alfa & ~ziel, "otwarcie": 41, "m_rek": m_rek, "y_g0": y_g0}

    def ozdoby(c):
        S = c["S"]
        wyn = []
        ys, Rk = c["ys_k"], c["Rk"]
        # zęby: kremowe plamy na prawo od (ściętej) krawędzi klingi
        zab = M["zab"].copy()
        for i, y in enumerate(ys.astype(int)):
            zab[y, :int(Rk[i]) + 2] = False
        for n_z, (cx, cy, pole, (x0, y0, w, h)) in enumerate(bg.plamy(zab, 25)[:12]):
            pk = np.argwhere(zab[y0:y0 + h, x0:x0 + w])
            if not len(pk):
                continue
            py, px = pk[:, 0] + y0, pk[:, 1] + x0
            iz = int(np.argmax(px - 0.3 * py))                         # czubek: najdalej w prawo (i w górę)
            tip = (float(px[iz]), float(py[iz]))
            yb = float(np.clip(py.mean() + 2, ys[0], ys[-1]))
            xb = float(np.interp(yb, ys, Rk)) - 3
            d = (S.x(tip[0]) - S.x(xb), S.y(tip[1]) - S.y(yb))
            dl = math.hypot(*d)
            if dl < 0.03:
                continue
            rb = max(0.025, S.d(max(5.0, (py.max() - py.min()) / 2.0)))
            prof = [[0.0, 0.0], [_r(rb), 0.0], [_r(rb * 0.62), _r(dl * 0.5)], [_r(rb * 0.2), _r(dl * 0.9)], [0.0, _r(dl)]]
            wyn.append({"typ": "obrot", "nazwa": "zab %d" % n_z, "profil": prof,
                        "srodek": S.p(xb, yb), "rot": (0, 0, _r(math.degrees(math.atan2(-d[0], d[1])), 2)),
                        "skala": (1.0, 1.0, 0.7), "segm": 8, "ton": "zab",
                        "tony": [{"ton": "zab_cien", "seg": [0, 0.5]}]})
        # ogon krokodyla: linia środkowa maski
        Pz, Rz = grzbiet(M["ziel"])
        if Pz[0][0] > Pz[-1][0]:                                       # od zawijasu (lewa strona) do końca ogona
            Pz, Rz = Pz[::-1], Rz[::-1]
        Pz2 = bg.przepr(bg.chaikin(Pz, 1), 15)
        Rz2 = np.interp(np.linspace(0, 1, len(Pz2)), np.linspace(0, 1, len(Rz)), bg.wygladz(Rz, 15))
        po = [S.p(x, y, 0.03 * max(0.0, 1.0 - 1.6 * i / len(Pz2))) for i, (x, y) in enumerate(Pz2)]
        ro = [_r(min(0.09, max(0.04, S.d(r + 2.0), 0.085 if i < 0.55 * len(Pz2) else 0.0)))
              for i, r in enumerate(Rz2)]
        wyn.append({"typ": "loft", "nazwa": "ogon", "punkty": po, "a": ro, "b": [_r(v * 0.9) for v in ro], "n": 2.0,
                    "segm": 10, "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "ton": "zielony",
                    "tony": ([{"ton": "zielony_jasny", "kat": [45, 135]}] + pasy(0.04, 0.98, 16, "zielony_ciemny", 0.22) +
                             [{"ton": "zielony_jasny", "kat": [45, 135], "t": [0.0, 0.04]}]),
                    "bez_decymacji": True})
        # ćwieki: złote plamy, na przodzie ogona (i z tyłu)
        for n_c, (cx, cy, _p, _b) in enumerate(bg.plamy(M["zolty"], 12)[:8]):
            i = int(np.argmin([(x - cx) ** 2 + (y - cy) ** 2 for x, y in Pz2]))
            for zn in (1, -1):
                wyn.append(kulka("cwiek %d" % n_c, S.p(cx, cy, po[i][2] / S.s * 0 + zn * ro[i] * 0.9 + po[i][2]),
                                 max(0.03, S.d(8)), "cwiek",
                                 [{"ton": "cwiek_ciemny", "ny": [-1.0, -0.3]}], segm=8))
        return wyn
    paleta = {"klody": "5F3A36", "klody_ciemne": "3F2224", "klody_jasne": "A08A74", "zab": "EEE2C8", "zab_cien": "C9B99A",
              "zielony": "6C8045", "zielony_jasny": "8FA552", "zielony_ciemny": "46512E", "cwiek": "E2B84A",
              "cwiek_ciemny": "9E7A2A", "rekojesc": "4B2C2F", "rekojesc_jasna": "6F4C45", "ciecie": "8E6E5C"}
    return miecz("bagno_zebata_szabla", "Bron_BagnoEpicki_Wojownik", 2.6, punkty, ozdoby, paleta, budzet=3300,
                 klinga={"grubosc": (0.075, 0.035), "n": 2.3, "segm": 22, "ton": "klody",
                         "tony": [{"ton": "klody_ciemne", "kat": [235, 245]}, {"ton": "klody_ciemne", "kat": [290, 298]},
                                  {"ton": "klody_ciemne", "kat": [62, 70]}, {"ton": "klody_ciemne", "kat": [112, 120]},
                                  {"ton": "klody_jasne", "kat": [320, 25], "t": [0.25, 1.0]},
                                  {"ton": "klody_jasne", "kat": [300, 320], "t": [0.45, 0.95]}]},
                 rekojesc={"ton": "rekojesc", "tony": [{"ton": "rekojesc_jasna", "kat": [160, 200]},
                                                       {"ton": "ciecie", "koniec": True, "t": [0.5, 1.0]}]})


# =========================================================================== SZABLON: łuk
def _lok(punkty, kat_calk, r0, r1, znak, krok=20.0):
    """Zawijas na końcu łęczyska w płaszczyźnie (Z, Y) — jak bronie_gladkie._lok."""
    return _bg()._lok(punkty, kat_calk, r0, r1, znak, krok)


def luk(id_, klucz, wysokosc, maska_leczyska, cieciwa, y_chwytu=None, kat=0.0, konce=("ikona", "ikona"),
        maska_koncow=None, pomin=(), ozdoby=None, paleta=None, budzet=3500, grubosc=1.0, rmin=0.04, tony=None,
        owijka=None, cieciwa_r=0.014, ton="leczysko", obrys_konc=OBRYS):
    """Łuk w płaszczyźnie YZ (cięciwa po −Z, ku łucznikowi), chwyt (0, 0, 0) na środku łęczyska w majdanie.
    maska_leczyska(im) → maska koloru łęczyska; cieciwa(im, m) → (x cięciwy, wiersz górnego i dolnego końca);
    WYGIĘCIE: środek pierwszego pasa maski na prawo od cięciwy wiersz po wierszu (bez wierszy `pomin`) + oba końce
    cięciwy jako kotwice → wielomian 4. stopnia x(y) — łęczysko dochodzi do cięciwy jak na ikonie (C, nie D).
    konce: "ikona" (refleks / suchy koniec — wiersze maski_koncow za końcem cięciwy), "zawijas" (ślimak), None.
    owijka: {od, do (wiersze ikony), ton, pas, n, grubosc}. ozdoby(ctx) → części."""
    import numpy as np
    bg = _bg()
    im = ikona_cala(klucz, kat=kat)
    alfa = im[..., 3] > 128
    m = maska_leczyska(im)
    x_c, y0, y1 = cieciwa(im, m)
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    s = wysokosc / float(y_dol - y_top)
    marg = 0.06 * (y1 - y0)
    ys, xs, ws = srodki(m, y0 + marg, y1 - marg, "lewy", x_od=x_c + 5, pomin=pomin, min_dl=4)
    ws = bg.wygladz(ws, 9)
    r_g, r_d = float(np.median(ws[:12])) / 2.0, float(np.median(ws[-12:])) / 2.0
    Y = np.r_[ys, [y0] * 8, [y1] * 8]
    X = np.r_[xs, [x_c + r_g] * 8, [x_c + r_d] * 8]
    wsp = np.polyfit(Y, X, 4)
    yy = np.arange(int(y0), int(y1) + 1, dtype=float)
    xx = np.polyval(wsp, yy)
    ww = np.interp(yy, ys, ws)
    yg = float(y_chwytu if y_chwytu is not None else yy[int(np.argmax(xx))])
    S = bg.Skala(s, float(np.polyval(wsp, yg)), yg)
    idx = probki(len(yy), 12)
    linia = [(S.x(xx[i]), S.y(yy[i])) for i in idx]
    pr = [max(rmin, S.d(ww[i] / 2.0 + 1.5) * grubosc) for i in idx]

    def koniec(strona):
        rodzaj = konce[0 if strona < 0 else 1]
        if rodzaj == "zawijas":
            pp = [linia[1], linia[0]] if strona < 0 else [linia[-2], linia[-1]]
            for znak in (1, -1):
                g = _lok(pp, 330, 0.11, 0.04, znak)
                if g[3][0] > pp[1][0]:
                    return g, [pr[0 if strona < 0 else -1] * (1.0 - 0.38 * (i + 1) / len(g)) for i in range(len(g))]
            return [], []
        if rodzaj == "ikona":
            mk = maska_koncow(im) if maska_koncow else m
            if strona < 0:
                yk, xk, wk = srodki(mk, y_top + 2, y0 - 1, "ciagly", min_dl=3)
                yk, xk, wk = yk[::-1], xk[::-1], wk[::-1]
            else:
                yk, xk, wk = srodki(mk, y1 + 1, y_dol - 2, "ciagly", min_dl=3)
            if len(yk) < 4:
                return [], []
            o = obrys_konc if maska_koncow else 0.0
            j = probki(len(yk), 8)[1:]
            r_k = pr[0 if strona < 0 else -1]
            return ([(S.x(xk[i]), S.y(yk[i])) for i in j],
                    [max(rmin * 0.6, min(r_k, S.d(wk[i] / 2.0 - o + 1.0)) * (1.0 - 0.35 * (n + 1) / len(j)))
                     for n, i in enumerate(j)])
        return [], []
    g, rg = koniec(-1)
    d, rd = koniec(1)
    sciezka = g[::-1] + linia + d
    promien = rg[::-1] + pr + rd
    t = dlugosci(sciezka)
    n_g = len(g)

    def t_y(y):                                       # ułamek długości łęczyska w wierszu y ikony (część z cięciwą)
        i = int(np.argmin([abs(p[1] - S.y(y)) for p in linia]))
        return _r(t[n_g + i])
    ctx = {"im": im, "alfa": alfa, "m": m, "S": S, "s": s, "x_c": x_c, "y0": y0, "y1": y1, "yg": yg, "wsp": wsp,
           "linia": linia, "sciezka": sciezka, "promien": promien, "t": t, "t_y": t_y, "n_g": n_g}
    tl = tony(ctx) if callable(tony) else list(tony or [])
    czesci = [{"typ": "loft", "nazwa": "leczysko", "punkty": [[0.0, _r(y), _r(z)] for z, y in sciezka],
               "a": [_r(r * 0.92) for r in promien], "b": [_r(r) for r in promien], "n": 2.0, "segm": 14,
               "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "ton": ton, "tony": tl, "bez_decymacji": True}]
    # cięciwa: prosta między końcami
    zc = S.x(x_c)
    czesci.append(rurka("cieciwa", [[0, S.y(y0), zc], [0, (S.y(y0) + S.y(y1)) / 2, zc], [0, S.y(y1), zc]], cieciwa_r,
                        "cieciwa"))
    # owijka majdanu: loft po łęczysku w wierszach od…do, grubszy
    if owijka:
        Yo0, Yo1 = S.y(owijka["od"]), S.y(owijka["do"])
        po = [[0.0, _r(y), _r(z)] for z, y in sciezka if Yo1 <= y <= Yo0]
        ro = [r for (z, y), r in zip(sciezka, promien) if Yo1 <= y <= Yo0]
        if len(po) >= 2:
            zo = lambda y: float(np.interp(-y, [-p[1] for p in sciezka], [p[0] for p in sciezka]))  # noqa: E731
            po = [[0.0, _r(Yo0), _r(zo(Yo0))]] + po + [[0.0, _r(Yo1), _r(zo(Yo1))]]
            ro = [ro[0]] + ro + [ro[-1]]
            czesci.append({"typ": "loft", "nazwa": "owijka", "punkty": po,
                           "a": [_r(r * 0.92 + owijka.get("grubosc", 0.014)) for r in ro],
                           "b": [_r(r + owijka.get("grubosc", 0.014)) for r in ro], "n": 2.0, "segm": 14,
                           "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": owijka.get("ton", "owijka"),
                           "tony": pasy(0.05, 0.95, owijka.get("n", 5), owijka.get("pas", "owijka_ciemna"), 0.3),
                           "bez_decymacji": True})
    if ozdoby:
        czesci += ozdoby(ctx)
    return {"id": id_, "klucz": klucz, "paleta": paleta, "budzet": budzet, "czesci": czesci,
            "zaczep": "LeftGripAttachment", "skala_px": s, "ujecia": ujecia_luku()}


def wiazanie(nazwa, ctx, y, ton="wiazanie", ton2="wiazanie_ciemne", dl=0.05, grubosc=0.016):
    """Krótka owijka (wiązanie) na łęczysku w wierszu y ikony."""
    import numpy as np
    S, sc, pr = ctx["S"], ctx["sciezka"], ctx["promien"]
    Y = S.y(y)
    zs, Ys = [p[0] for p in sc], [p[1] for p in sc]
    o = np.argsort(Ys)
    z = lambda yy: float(np.interp(yy, np.array(Ys)[o], np.array(zs)[o]))  # noqa: E731
    r = float(np.interp(Y, np.array(Ys)[o], np.array(pr)[o])) + grubosc
    pts = [[0.0, _r(Y + dl), _r(z(Y + dl))], [0.0, _r(Y), _r(z(Y))], [0.0, _r(Y - dl), _r(z(Y - dl))]]
    return {"typ": "loft", "nazwa": nazwa, "punkty": pts, "a": _r(r), "b": _r(r), "n": 2.0, "segm": 12,
            "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": ton, "tony": pasy(0.1, 0.9, 3, ton2, 0.3),
            "bez_decymacji": True}


# ---------------------------------------------------------------- Łuk Rechotka (poprawka wygięcia, 3.12)
def luk_rechotka():
    """Łęczysko z grubej zielonej łodygi wygięte w C jak na ikonie (poprawka 3.12: wcześniej prawie proste — linia
    biegła równolegle do cięciwy, bo końce nie dochodziły do cięciwy): środek zielonego pasa wiersz po wierszu, pod
    żabą wielomian, KOŃCE ŁĘCZYSKA NA KOŃCACH CIĘCIWY, ślimaki na zewnątrz, różowy język-cięciwa z węzłami, ciemna
    owijka pod łapą, żabka z wywieszonym językiem tuż pod chwytem (na ikonie siedzi tam, gdzie łapa kota)."""
    import numpy as np
    bg = _bg()
    Z = {}

    def maska(im):
        return bg.maska(im, h=(60, 130), s=(0.3, 1.0), v=(0.25, 1.0), domknij=1)

    def cieciwa(im, m):
        roz = bg.maska(im, h=(300, 360), s=(0.25, 1.0), v=(0.4, 1.0)) | bg.maska(im, h=(0, 15), s=(0.25, 0.8),
                                                                              v=(0.5, 1.0))
        rp = bg.plamy(roz, 30)
        c = next(b for b in rp if b[3][3] > 200)
        x_c = float(np.median(np.nonzero(roz[int(c[1])])[0]))
        y0 = min(b[3][1] + b[3][3] / 2.0 for b in rp if b[0] < x_c + 30)
        y1 = float(c[3][1] + c[3][3] - 14)
        zaba = next(b for b in bg.plamy(m, 30) if b[3][2] > 90 and b[3][3] > 120)
        Z["zaba"] = zaba
        Z["pomin"] = [(zaba[3][1] - 4, zaba[3][1] + zaba[3][3] + 4)]
        return x_c, y0, y1

    def ozdoby(c):
        S, linia = c["S"], c["linia"]
        zx0, zy0, zw, zh = Z["zaba"][3]
        wyn = []
        for y in (c["y0"], c["y1"]):                                    # węzły cięciwy na końcach łęczyska
            yy = S.y(y)
            i_w = min(range(len(linia)), key=lambda i: abs(linia[i][1] - yy))
            zl, zc = linia[i_w][0], S.x(c["x_c"])
            wyn.append({"typ": "kule", "nazwa": "wezel", "kule": [[0.0, _r(yy), _r(zc + (zl - zc) * k / 3.0), 0.06, 0.055,
                                                                   0.055] for k in range(4)],
                        "rozdz": 0.016, "ton": "jezyk_ciemny"})
        uz = S.d(zh) * 0.9                                             # żabka: pod chwytem, na zewnątrz (+X)
        yc_z = -0.13 - 0.5 * uz
        zc_z = float(np.interp(-yc_z, [-y for _z, y in linia], [z for z, _y in linia]))
        przod = np.array([1.0, 0.0, 0.35])
        przod /= np.linalg.norm(przod)
        gora_f = np.array([0.0, 1.0, 0.0])
        prawo = np.cross(gora_f, przod)
        c0 = np.array([0.06, yc_z, zc_z + 0.02])

        def fp(x, y, z):
            v = c0 + prawo * (x * uz) + gora_f * (y * uz) + przod * (z * uz)
            return [_r(v[0]), _r(v[1]), _r(v[2])]
        kule_z = [fp(0, -0.05, 0) + [_r(0.4 * uz), _r(0.42 * uz), _r(0.36 * uz)],
                  fp(0, 0.3, 0.06) + [_r(0.4 * uz), _r(0.31 * uz), _r(0.36 * uz)]]
        for zn in (1, -1):
            kule_z += [fp(zn * 0.24, -0.15, 0.04) + [_r(0.19 * uz), _r(0.24 * uz), _r(0.22 * uz)],
                       fp(zn * 0.25, -0.34, 0.15) + [_r(0.17 * uz), _r(0.09 * uz), _r(0.17 * uz)],
                       fp(zn * 0.22, 0.06, 0.17) + [_r(0.11 * uz), _r(0.17 * uz), _r(0.11 * uz)],
                       fp(zn * 0.22, -0.06, 0.25) + [_r(0.12 * uz), _r(0.08 * uz), _r(0.12 * uz)]]
        plamki = [{"p": fp(zn * 0.12, 0.05 + 0.1 * k, -0.24), "r": _r(0.07 * uz), "ton": "zaba_ciemna"}
                  for zn in (1, -1) for k in range(2)]
        wyn.append({"typ": "kule", "nazwa": "zabka", "kule": kule_z, "rozdz": 0.02, "prog": 0.5, "ton": "zaba_jasna",
                    "tony": [{"ton": "brzuch", "n": [float(przod[0]) * 0.94, -0.34, float(przod[2]) * 0.94, 0.62],
                              "y": [yc_z - 0.3 * uz, yc_z + 0.16 * uz]}, {"ton": "zaba_ciemna", "ny": [-1.0, -0.6]}],
                    "kropki": plamki, "waga_budzetu": 0.9})
        for zn in (1, -1):
            wyn.append({"typ": "obrot", "nazwa": "oko", "profil": kula(0.12 * uz, 9), "srodek": fp(zn * 0.16, 0.5, 0.12),
                        "segm": 12, "ton": "oko",
                        "kropki": [{"kier": [float(przod[0] + prawo[0] * zn * 0.25), 0.1,
                                             float(przod[2] + prawo[2] * zn * 0.25)], "r": 38, "ton": "zrenica"}],
                        "bez_decymacji": True})
        jez = [fp(0.04, 0.2, 0.3), fp(0.07, 0.08, 0.38), fp(0.1, -0.08, 0.4), fp(0.12, -0.2, 0.36)]
        wyn.append({"typ": "loft", "nazwa": "jezyk zabki", "punkty": jez,
                    "a": [_r(0.06 * uz), _r(0.075 * uz), _r(0.08 * uz), _r(0.07 * uz)], "b": _r(0.025 * uz), "n": 2.2,
                    "segm": 10, "szer": [float(prawo[0]), 0.0, float(prawo[2])], "konce": ["kopula", "kopula"],
                    "ton": "jezyk", "tony": [{"ton": "jezyk_ciemny", "kat": [80, 100]}]})
        return wyn

    def tony(c):
        tg = c["t_y"](c["yg"])
        return [{"ton": "zaba_jasna", "kat": [70, 110]}, {"ton": "owijka", "t": [_r(tg - 0.05), _r(tg + 0.05)]},
                {"ton": "owijka_jasna", "t": [_r(tg - 0.022), _r(tg - 0.01)]},
                {"ton": "owijka_jasna", "t": [_r(tg + 0.01), _r(tg + 0.022)]}]
    paleta = {"leczysko": "64973C", "zaba": "64973C", "zaba_ciemna": "466F2A", "zaba_jasna": "8DBB55", "brzuch": "D3DB8E",
              "owijka": "35561F", "owijka_jasna": "7EA94A", "jezyk": "E58AA0", "jezyk_ciemny": "C2627E",
              "cieciwa": "E58AA0", "oko": "F1D33E", "zrenica": "1E1A14"}
    # pomin (żaba) znane dopiero po odczycie ikony: pierwszy przebieg tylko po plamę żaby
    im = ikona_cala("Bron_BagnoEpicki_Zwiadowca")
    cieciwa(im, maska(im))
    return luk("bagno_luk_rechotka", "Bron_BagnoEpicki_Zwiadowca", 2.0, maska, cieciwa,
               y_chwytu=None, konce=("zawijas", "zawijas"), pomin=Z["pomin"], ozdoby=ozdoby, paleta=paleta,
               budzet=4000, grubosc=1.3, rmin=0.055, tony=tony, cieciwa_r=0.028)


# ---------------------------------------------------------------- Trzcinowy Łuk
def trzcinowy_luk():
    """Łęczysko z trzciny wygięte w C (linia z ikony), dwa odcienie zieleni w pasach wzdłuż (skręcone źdźbła), suchy
    zagięty koniec u góry i rozwichrzony koniec u dołu (wiersze ikony za końcami cięciwy), wiązania ze sznurka,
    owijka majdanu, dwa długie liście z majdanu (linia i szerokość z ikony), muchomor na sznurku przy majdanie."""
    import numpy as np
    bg = _bg()

    def maska(im):
        return bg.maska(im, h=(45, 110), s=(0.22, 1.0), v=(0.22, 1.0), domknij=1)

    def cieciwa(im, m):
        tan = bg.maska(im, h=(18, 55), s=(0.15, 0.7), v=(0.4, 0.95))
        xs = [np.nonzero(tan[y, :330])[0] for y in range(220, 520)]
        x_c = float(np.median([x.mean() for x in xs if 0 < len(x) < 10]))
        return x_c, 152.0, 600.0

    def ozdoby(c):
        S, im, m = c["S"], c["im"], c["m"]
        wyn = [wiazanie("wiazanie gora", c, 152), wiazanie("wiazanie dol", c, 600)]
        for y in (345, 372, 398, 418):
            wyn.append(wiazanie("owijka %d" % y, c, y, dl=0.03, grubosc=0.02))
        # liście: najbardziej prawy pas zieleni oddzielony od łęczyska
        for nazwa, ya, yb, odwr in (("lisc gorny", 175, 335, True), ("lisc dolny", 425, 575, False)):
            ys, xs, ws = [], [], []
            for y in range(ya, yb):
                od = [o for o in odcinki(m[y]) if o[0] > c["x_c"] + 5]
                if len(od) >= 2:
                    o = max(od, key=lambda o: o[1])
                    ys.append(y)
                    xs.append((o[0] + o[1]) / 2.0)
                    ws.append(o[1] - o[0] + 1.0)
            if len(ys) < 6:
                continue
            ys, xs, ws = np.array(ys, float), bg.wygladz(np.array(xs), 7), bg.wygladz(np.array(ws), 7)
            j = probki(len(ys), 10)
            if odwr:
                j = j[::-1]                                            # od majdanu ku czubkowi liścia
            pts = [[0.03, _r(S.y(ys[i])), _r(S.x(xs[i]))] for i in j]
            yb_ = S.y(ys[j[0]]) + (-0.06 if odwr else 0.06)
            pts = [[0.02, _r(yb_), _r(float(np.interp(-yb_, [-p[1] for p in c["sciezka"]],
                                                       [p[0] for p in c["sciezka"]])))]] + pts
            aa = [0.03] + [_r(max(0.02, S.d(ws[i] / 2.0 + 1))) for i in j]
            wyn.append({"typ": "loft", "nazwa": nazwa, "punkty": pts, "a": aa, "b": 0.012, "n": 2.0, "segm": 10,
                        "szer": (0, 0, 1), "konce": ["plaski", "szpic"], "ton": "lisc",
                        "tony": [{"ton": "lisc_jasny", "kat": [150, 210]}, {"ton": "lisc_jasny", "kat": [330, 30]}]})
        # muchomor: kapelusz z czerwonej plamy, trzon z kremowej
        czer = bg.maska(im, h=(335, 15), s=(0.45, 1.0), v=(0.35, 1.0), domknij=2)
        pl = bg.plamy(czer, 60)
        if pl:
            cx, cy, _p, (x0, y0, w, h) = pl[0]
            X = 0.07
            rk = S.d(max(w, h) / 2.0)
            ck = [X, _r(S.y(cy)), _r(S.x(cx))]
            prof = [[0.0, _r(-0.25 * rk)], [_r(0.6 * rk), _r(-0.22 * rk)], [_r(0.97 * rk), _r(-0.05 * rk)],
                    [_r(rk), _r(0.1 * rk)], [_r(0.85 * rk), _r(0.45 * rk)], [_r(0.5 * rk), _r(0.72 * rk)], [0.0, _r(0.8 * rk)]]
            wyn.append({"typ": "obrot", "nazwa": "kapelusz muchomora", "profil": prof, "srodek": ck, "rot": (35, 0, 0),
                        "segm": 16, "ton": "muchomor", "tony": [{"ton": "blaszki", "seg": [0, 1.5]}],
                        "kropki": [{"kier": [math.cos(a) * 0.55, 0.85, math.sin(a) * 0.55], "r": 14, "ton": "kropka"}
                                   for a in (0.3, 1.9, 3.4, 4.8)] + [{"kier": [0, 1, 0], "r": 12, "ton": "kropka"}],
                        "bez_decymacji": True})
            trz = [[X, _r(S.y(cy) - 0.2 * rk), _r(S.x(cx))], [X, _r(S.y(cy) - 0.8 * rk), _r(S.x(cx) + 0.5 * rk)],
                   [X, _r(S.y(cy) - 1.2 * rk), _r(S.x(cx) + 1.0 * rk)]]
            wyn.append({"typ": "loft", "nazwa": "trzon muchomora", "punkty": trz,
                        "a": [_r(0.32 * rk), _r(0.3 * rk), _r(0.36 * rk)], "b": [_r(0.32 * rk), _r(0.3 * rk), _r(0.36 * rk)],
                        "n": 2.0, "segm": 10, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "ton": "trzon"})
            z_l = float(np.interp(-S.y(cy - 25), [-p[1] for p in c["sciezka"]], [p[0] for p in c["sciezka"]]))
            wyn.append(rurka("sznurek muchomora", [[0.02, _r(S.y(cy - 25)), _r(z_l)], [X, _r(S.y(cy) + 0.6 * rk),
                                                                                       _r(S.x(cx))]],
                             0.01, "wiazanie"))
        return wyn

    def tony(c):
        tg, td = c["t_y"](152), c["t_y"](600)
        return [{"ton": "trzcina_jasna", "kat": [150, 210]}, {"ton": "trzcina_jasna", "kat": [60, 80]},
                {"ton": "trzcina_ciemna", "kat": [240, 300]},
                {"ton": "suchy", "t": [0.0, _r(tg)]}, {"ton": "suchy_jasny", "t": [0.0, _r(tg)], "kat": [150, 210]},
                {"ton": "trzcina_jasna", "t": [_r(td), 1.0]}, {"ton": "suchy", "t": [_r(td + 0.06), 1.0]}]
    paleta = {"leczysko": "858D47", "trzcina_jasna": "A8AE59", "trzcina_ciemna": "616F3E", "suchy": "9D825D",
              "suchy_jasny": "BA996D", "lisc": "4F6A34", "lisc_jasny": "6E8A3E", "wiazanie": "B89468",
              "wiazanie_ciemne": "7B694C", "cieciwa": "CFBF79", "muchomor": "E04A4C", "blaszki": "EBD2A9",
              "kropka": "FAF3E6", "trzon": "EBD2A9"}
    return luk("bagno_trzcinowy_luk", "Bron_Bagno2_Zwiadowca", 1.9, maska, cieciwa, y_chwytu=382,
               konce=("ikona", "ikona"), maska_koncow=lambda im: im[..., 3] > 128, pomin=[(335, 425)],
               ozdoby=ozdoby, paleta=paleta, budzet=3500, grubosc=1.0, rmin=0.035, tony=tony, cieciwa_r=0.012)


# ---------------------------------------------------------------- Łuk Ważki
def luk_wazki():
    """Turkusowy łuk wygięty w C (linia z ikony; ikona dodatkowo prostowana po cięciwie), refleksowe końcówki
    z ikony, jasny pas wzdłuż, brązowa owijka majdanu z płowymi pierścieniami, wiązania cięciwy; ważka na majdanie:
    głowa, tułów i dwa skrzydła w płaszczyźnie łuku (obrys i żyłki z ikony)."""
    import numpy as np
    bg = _bg()

    def maska(im):
        return bg.maska(im, h=(150, 195), s=(0.4, 1.0), v=(0.25, 1.0), domknij=1)

    def cieciwa(im, m):
        ys, xs, _w = srodki(m, 180, 560, "lewy", min_dl=2)
        a, b = np.polyfit(ys, xs, 1)
        x_c = float(np.median(xs))
        dwa = [y for y in range(60, 700) if len([o for o in odcinki(m[y]) if o[1] - o[0] >= 1]) >= 2]
        return x_c, float(min(dwa)) + 4, float(max(dwa)) - 4
    # prostowanie po cięciwie
    im0 = ikona_cala("Bron_Bagno3_Zwiadowca")
    ys, xs, _w = srodki(maska(im0), 180, 560, "lewy", min_dl=2)
    kat = math.degrees(math.atan(np.polyfit(ys, xs, 1)[0]))
    im = ikona_cala("Bron_Bagno3_Zwiadowca", kat=kat)
    braz = bg.maska(im, h=(5, 45), s=(0.15, 0.7), v=(0.25, 0.85))
    yb = np.nonzero(braz[:, 250:420].sum(1) > 6)[0]
    yb = yb[(yb > 250) & (yb < 480)]
    yo0, yo1 = int(yb.min()), int(yb.max())

    def ozdoby(c):
        S, im = c["S"], c["im"]
        wyn = [wiazanie("wiazanie gora", c, c["y0"] + 6, "wiazanie", "owijka_ciemna"),
               wiazanie("wiazanie dol", c, c["y1"] - 6, "wiazanie", "owijka_ciemna"),
               wiazanie("pierscien gora", c, yo0, "wiazanie", "wiazanie", dl=0.02, grubosc=0.026),
               wiazanie("pierscien dol", c, yo1, "wiazanie", "wiazanie", dl=0.02, grubosc=0.026)]
        # ważka: skrzydła = jasne plamy na prawo od łęczyska; głowa = turkusowa plama na lewo od majdanu
        jasne = bg.maska(im, h=(140, 200), s=(0.1, 0.5), v=(0.72, 1.0), domknij=2)
        z_maj = S.x(float(np.polyval(c["wsp"], c["yg"])))
        x_maj = float(np.polyval(c["wsp"], c["yg"]))
        for n_s, (cx, cy, pole, (x0, y0, w, h)) in enumerate(bg.plamy(jasne & (np.arange(N)[None, :] > x_maj + 12),
                                                                     300)[:2]):
            pk = np.argwhere(jasne[y0:y0 + h, x0:x0 + w]) + [y0, x0]
            # oś skrzydła: od nasady (najbliżej majdanu) do najdalszego punktu
            d2 = (pk[:, 1] - x_maj) ** 2 + (pk[:, 0] - c["yg"]) ** 2
            tip = pk[int(np.argmax(d2))]
            nas = np.array([c["yg"] + (cy - c["yg"]) * 0.3, x_maj + 10])
            os_ = (tip - nas) / max(1e-6, np.linalg.norm(tip - nas))
            prost = np.array([-os_[1], os_[0]])
            dl = float(np.linalg.norm(tip - nas))
            pts, aa = [], []
            for u in np.linspace(0.0, 1.0, 9):
                p = nas + os_ * dl * u
                # szerokość skrzydła w tym miejscu: zasięg maski w poprzek osi
                rz = [k for k in range(-40, 41) if 0 <= int(p[0] + prost[0] * k) < N and 0 <= int(p[1] + prost[1] * k) < N
                      and jasne[int(p[0] + prost[0] * k), int(p[1] + prost[1] * k)]]
                half = (max(rz) - min(rz)) / 2.0 if rz else 4.0
                off = (max(rz) + min(rz)) / 2.0 if rz else 0.0
                q = p + prost * off
                pts.append([0.04, _r(S.y(q[0])), _r(S.x(q[1]))])
                aa.append(_r(max(0.015, S.d(half + 3))))
            wyn.append({"typ": "loft", "nazwa": "skrzydlo %d" % n_s, "punkty": pts, "a": aa, "b": 0.009, "n": 2.0,
                        "segm": 12, "szer": (0, 1, 0), "konce": ["kopula", "kopula"], "ton": "skrzydlo",
                        "tony": [{"ton": "zylka", "kat": [84, 96]}, {"ton": "zylka", "kat": [264, 276]},
                                 {"ton": "zylka", "kat": [355, 5]}, {"ton": "zylka", "kat": [175, 185]}] +
                                pasy(0.2, 0.9, 3, "zylka", 0.12)})
        zg = z_maj - 0.06
        wyn.append(kulka("glowa wazki", [0.04, S.y(c["yg"]) + 0.03, zg - 0.06], 0.045, "wazka",
                         kropki=[{"kier": [0.5, 0.3, -0.7], "r": 30, "ton": "oko_wazki"},
                                 {"kier": [-0.5, 0.3, -0.7], "r": 30, "ton": "oko_wazki"}]))
        wyn.append({"typ": "kule", "nazwa": "tulow wazki", "kule": [[0.04, _r(S.y(c["yg"]) + 0.03), _r(zg), 0.05, 0.045, 0.06],
                                                                     [0.04, _r(S.y(c["yg"]) + 0.03), _r(zg + 0.09), 0.04, 0.035, 0.07]],
                    "rozdz": 0.016, "ton": "wazka", "tony": [{"ton": "leczysko_jasne", "ny": [0.5, 1.0]}]})
        return wyn

    def tony(c):
        return [{"ton": "leczysko_jasne", "kat": [150, 210]}, {"ton": "leczysko_ciemne", "kat": [330, 30]}]
    paleta = {"leczysko": "4BA092", "leczysko_jasne": "71D0BE", "leczysko_ciemne": "2A6B66", "owijka": "6A574B",
              "owijka_ciemna": "4A3C34", "wiazanie": "C79C6A", "cieciwa": "36857D", "skrzydlo": "AAF0DF",
              "zylka": "2F7F76", "wazka": "36857D", "oko_wazki": "0B514E"}
    return luk("bagno_luk_wazki", "Bron_Bagno3_Zwiadowca", 1.9, maska, cieciwa, y_chwytu=(yo0 + yo1) / 2.0, kat=kat,
               konce=("ikona", "ikona"), pomin=[(yo0 - 8, yo1 + 8)], ozdoby=ozdoby, paleta=paleta, budzet=3500,
               grubosc=1.05, rmin=0.035, tony=tony, cieciwa_r=0.012,
               owijka={"od": yo0, "do": yo1, "ton": "owijka", "pas": "owijka_ciemna", "n": 4, "grubosc": 0.016})


# =========================================================================== SZABLON: kostur / wędka
def kostur(id_, klucz, dlugosc, maska_drzewca, y_drzewca, chwyt=0.42, lustro_x=False, pasma=0, skret=3.5,
           ozdoby=None, paleta=None, budzet=3500, tony=None, rmin=0.02, grubosc=1.0, wybor="ciagly", okno_x=None,
           ton="drewno", konce=("plaski", "kopula"), prosto=False, wygl=11):
    """Drzewce z ikony wiersz po wierszu (środek i szerokość maski koloru, wygładzone), chwyt (0, 0, 0) w `chwyt`
    długości całej broni od dołu (dół przy stopie kota), oś w +Y. pasma=2: dwa pasma skręcone wokół linii środkowej
    (`skret` obrotów na całej długości). lustro_x: głowica po stronie −X (na zewnątrz prawej łapy, z dala od głowy
    kota) — ujęcia plansz oglądają wtedy broń od tyłu, więc wygląda jak ikona. tony(ctx) — reguły t liczone od dołu
    (ctx['t'](y) = ułamek długości drzewca w wierszu y). ozdoby(ctx) → części głowicy."""
    import numpy as np
    bg = _bg()
    im = ikona_cala(klucz)
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    m = maska_drzewca(im)
    ya, yb = y_drzewca(im, alfa)
    x_od, x_do = okno_x or (None, None)
    ys, xs, ws = srodki(m, ya, yb, wybor, x_od=x_od, x_do=x_do, min_dl=3, od_dolu=True)
    xs, ws = bg.wygladz(xs, wygl), bg.wygladz(ws, wygl)
    if prosto:                                                        # drzewce proste na ikonie (wędzisko)
        xs = np.polyval(np.polyfit(ys, xs, 1), ys)
    L = y_dol - y_top
    s = dlugosc / float(L)
    yg = y_dol - chwyt * L
    S = bg.Skala(s, float(np.interp(yg, ys, xs)), yg)
    idx = probki(len(ys), 12)[::-1]                                   # od dołu do góry
    pkt = [S.p(xs[i], ys[i]) for i in idx]
    rr = [_r(max(rmin, S.d(ws[i] / 2.0 + 1.0) * grubosc)) for i in idx]
    Yd, Yg = S.y(ys[-1]), S.y(ys[0])

    def t(y):
        return _r(min(1.0, max(0.0, (S.y(y) - Yd) / max(1e-6, Yg - Yd))))
    ctx = {"im": im, "alfa": alfa, "m": m, "S": S, "s": s, "ys": ys, "xs": xs, "ws": ws, "t": t, "y_top": y_top,
           "y_dol": y_dol, "pkt": pkt, "rr": rr, "yg": yg}
    tl = tony(ctx) if callable(tony) else list(tony or [])
    if not pasma:
        czesci = [{"typ": "loft", "nazwa": "drzewce", "punkty": pkt, "a": rr, "b": [_r(r * 0.95) for r in rr], "n": 2.0,
                   "segm": 14, "szer": (1, 0, 0), "konce": list(konce), "ton": ton, "tony": tl, "waga_budzetu": 1.0}]
    else:
        czesci = []
        u = dlugosci(pkt)
        for k in range(pasma):
            pp, rp = [], []
            for i, (p, r) in enumerate(zip(pkt, rr)):
                f = 2 * math.pi * skret * u[i] + 2 * math.pi * k / pasma
                zw = r * (0.42 if 0.04 < u[i] < 0.96 else 0.2)
                pp.append([_r(p[0] + zw * math.cos(f)), p[1], _r(p[2] + zw * math.sin(f))])
                rp.append(_r(r * 0.62 * (0.5 if u[i] < 0.03 else 1.0)))
            pp2 = bg.chaikin(pp, 1)
            r2 = np.interp(np.linspace(0, 1, len(pp2)), np.linspace(0, 1, len(rp)), rp)
            czesci.append({"typ": "loft", "nazwa": "pasmo %d" % k, "punkty": np.round(pp2, 4).tolist(),
                           "a": [_r(v) for v in r2], "b": [_r(v * 0.95) for v in r2],
                           "n": 2.0, "segm": 10, "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "ton": ton,
                           "tony": tl, "waga_budzetu": 1.0})
    if ozdoby:
        czesci += ozdoby(ctx)
    opis = {"id": id_, "klucz": klucz, "paleta": paleta, "budzet": budzet, "czesci": czesci,
            "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": [dict(u) for u in UJECIA_KOSTURA]}
    return lustro(opis) if lustro_x else opis


# ---------------------------------------------------------------- Wędka Czarodzieja
def wedka_czarodzieja():
    """Wędzisko (linia i grubość z ikony, ciemna rękojeść z owijką, kremowy pierścień), przelotki, trzy białe żagle
    żyłki między przelotkami jak na ikonie (płaskie, obrys z maski bieli), kołowrotek z korbką, żyłka do spławika
    (jajo: kremowa góra, czerwony pas, liliowy dół, pochylenie z ikony). Lustro: spławik i żagle na zewnątrz łapy."""
    import numpy as np
    bg = _bg()
    M = {}

    def maska(im):
        return bg.maska(im, h=(0, 40), s=(0.3, 0.82), v=(0.18, 0.82))

    def y_drz(im, alfa):
        ys = np.nonzero(alfa.any(1))[0]
        M["krem"] = bg.maska(im, h=(20, 50), s=(0.1, 0.42), v=(0.85, 1.0))
        return int(ys.min()) + 3, int(ys.max()) - 2

    def tony(c):
        ys, xs = c["ys"], c["xs"]
        kol = [y for y in range(int(ys[len(ys) // 2]), int(ys[-1])) if
               M["krem"][y, int(np.interp(y, ys, xs)) - 6:int(np.interp(y, ys, xs)) + 6].sum() > 5]
        k0, k1 = (min(kol), max(kol)) if kol else (ys[-1] - 200, ys[-1] - 180)
        th = c["t"](k1)
        return ([{"ton": "drewno_jasne", "kat": [150, 210]}, {"ton": "uchwyt", "t": [0.0, th]}] +
                pasy(0.03, th - 0.02, 6, "uchwyt_ciemny", 0.25) +
                [{"ton": "krem", "t": [th, c["t"](k0)]}, {"ton": "uchwyt_ciemny", "koniec": True, "t": [0.0, 0.2]}])

    def ozdoby(c):
        S, im, alfa = c["S"], c["im"], c["alfa"]
        ys, xs, ws = c["ys"], c["xs"], c["ws"]
        _H, Sa, V = bg.hsv(im)
        wyn = []

        def xr(y):                                                    # prawa krawędź wędziska
            return float(np.interp(y, ys, xs + ws / 2.0))
        # żagle żyłki: białe plamy
        biel = (Sa < 0.08) & (V > 0.9) & alfa
        for n_z, (cx, cy, pole, (x0, y0, w, h)) in enumerate(bg.plamy(biel, 300)[:3]):
            wiersze = []
            for y in range(y0, y0 + h, 4):
                x = np.nonzero(biel[y, x0:x0 + w])[0]
                if len(x):
                    wiersze.append((y, min(xr(y) - 3, x0 + x.min()), x0 + x.max() + 2))
            if len(wiersze) < 3:
                continue
            wyn.append({"typ": "loft", "nazwa": "zagiel %d" % n_z, "punkty": [S.p((l + r) / 2, y) for y, l, r in wiersze],
                        "a": [_r(max(0.006, S.d((r - l) / 2))) for y, l, r in wiersze], "b": 0.01, "n": 2.0, "segm": 10,
                        "szer": (1, 0, 0), "konce": ["szpic", "szpic"], "ton": "zagiel",
                        "tony": [{"ton": "zagiel_cien", "kat": [30, 150]}]})
        # przelotki: szaroniebieskie plamy przy wędzisku
        szn = bg.maska(im, h=(195, 265), s=(0.05, 0.45), v=(0.3, 0.85))
        przel = [p for p in bg.plamy(szn, 20) if p[0] < float(np.interp(p[1], ys, xs)) + 40]
        przel = sorted(przel, key=lambda p: p[1])[:2]
        for n_p, (cx, cy, pole, (x0, y0, w, h)) in enumerate(przel):
            xa = float(np.interp(cy, ys, xs))
            xe = x0 + w - 2
            wyn.append(rurka("przelotka %d" % n_p, [S.p(xa, cy), S.p(xe - 4, cy)], 0.012, "metal"))
            wyn.append(rurka("oczko %d" % n_p, pierscien(S.p(xe, cy), (1, 0, 0), (0, 0, 1), 0.024, 12), 0.008, "metal",
                             konce=("otwarty", "otwarty"), segm=6, szer=(0, 1, 0)))
        # kołowrotek: kremowa tarcza na prawo od wędziska (w dolnej części)
        os_x = np.interp(np.arange(N), ys, xs)
        krem = M["krem"] & (np.arange(N)[None, :] > os_x[:, None] + 4)
        pk = [p for p in bg.plamy(krem, 150) if p[1] > ys[len(ys) // 2]]
        if pk:
            cx, cy, pole, (x0, y0, w, h) = pk[0]
            R = S.d(max(w, h) / 2.0)
            h2 = 0.035
            prof = [[0.0, -h2], [_r(R * 0.9), -h2], [_r(R), _r(-h2 * 0.5)], [_r(R), _r(h2 * 0.5)], [_r(R * 0.9), h2],
                    [_r(R * 0.35), _r(h2 * 1.1)], [0.0, _r(h2 * 1.1)]]
            ck = S.p(cx, cy, -0.04)
            wyn.append({"typ": "obrot", "nazwa": "kolowrotek", "profil": prof, "srodek": ck, "rot": (90, 0, 0),
                        "segm": 18, "ton": "krem_ciemny", "tony": [{"ton": "krem", "seg": [4, 6]}],
                        "kropki": [{"kier": [0, 0, -1], "r": 22, "ton": "uchwyt_ciemny"}]})
            ko = S.p(cx + w * 0.55, cy + h * 0.55, -0.09)
            wyn.append(rurka("korbka", [[ck[0], ck[1], ck[2] - 0.05], ko], 0.018, "metal"))
            wyn.append(kulka("galka", ko, 0.04, "galka", skala=(1.0, 0.8, 1.0)))
        # spławik: czerwony pas → środek i pochylenie; jajo wokół
        czer = bg.maska(im, h=(345, 20), s=(0.55, 1.0), v=(0.55, 1.0), domknij=1)
        pc = bg.plamy(czer, 40)
        if pc:
            cx, cy, pole, (x0, y0, w, h) = pc[0]
            pkc = np.argwhere(czer[y0:y0 + h, x0:x0 + w]).astype(float)
            _ev, evec = np.linalg.eigh(np.cov((pkc - pkc.mean(0)).T))
            pas = evec[:, 1]                                          # (dy, dx) wzdłuż pasa
            szer_p = float(np.ptp(pkc @ pas)) + 6
            # oś spławika w danych: prostopadła do pasa (pas w danych = (dx, −dy) = (pas[1], −pas[0])), w górę
            ax_ = np.array([pas[0], pas[1]])
            if ax_[1] < 0:
                ax_ = -ax_
            kat_os = math.degrees(math.atan2(-ax_[0], ax_[1]))
            Rb = S.d(szer_p / 2.0)
            Hb = Rb * 1.3
            prof = [[_r(Rb * math.sqrt(max(0.0, 1 - u * u)) * (1 + 0.1 * u)), _r(Hb * u)]
                    for u in np.linspace(-1, 1, 11)]
            cb = S.p(cx, cy)
            wyn.append({"typ": "obrot", "nazwa": "splawik", "profil": prof, "srodek": cb, "rot": (0, 0, _r(kat_os, 2)),
                        "segm": 16, "ton": "krem", "tony": [{"ton": "splawik_dol", "seg": [0, 3.5]},
                                                          {"ton": "czerwony", "seg": [4, 5.5]}],
                        "bez_decymacji": True})
            vx, vy = float(ax_[0]), float(ax_[1])
            gk = [cb[0] + vx * Hb * 1.4, cb[1] + vy * Hb * 1.4, 0.0]
            wyn.append(rurka("pret splawika", [[cb[0] + vx * Hb * 0.9, cb[1] + vy * Hb * 0.9, 0.0], gk], 0.02, "metal"))
            wyn.append(rurka("pret dolny", [[cb[0] - vx * Hb * 0.9, cb[1] - vy * Hb * 0.9, 0.0],
                                            [cb[0] - vx * Hb * 1.4, cb[1] - vy * Hb * 1.4, 0.0]], 0.018, "metal"))
            czub = S.p(xs[0], ys[0])
            sr = [max(czub[0], gk[0]) + 0.1, (czub[1] + gk[1]) / 2 + 0.15, 0.0]
            linia = [czub, [(czub[0] + sr[0]) / 2 + 0.03, czub[1] - 0.02, 0.0], sr, gk]
            wyn.append(rurka("zylka", np.round(bg.chaikin(linia, 3), 4).tolist(), 0.009, "zylka", segm=6,
                             konce=("plaski", "plaski")))
        return wyn
    paleta = {"drewno": "A77150", "drewno_jasne": "C08D66", "uchwyt": "6B4A3E", "uchwyt_ciemny": "3D2C28",
              "krem": "F7E3C4", "krem_ciemny": "E2B47E", "zagiel": "FDFDFB", "zagiel_cien": "D9DCE4",
              "metal": "8C8EA0", "galka": "9E4B35", "czerwony": "E8452C", "splawik_dol": "C4B2C0", "zylka": "3D2C28"}
    return kostur("bagno_wedka_czarodzieja", "Bron_Bagno1_Mag", 2.5, maska, y_drz, chwyt=0.42, lustro_x=True,
                  ozdoby=ozdoby, paleta=paleta, budzet=3500, tony=tony, rmin=0.016, prosto=True, wygl=21)


# ---------------------------------------------------------------- Kostur z Siatką na Świetliki
def kostur_swietlikow():
    """Proste drzewce (z ikony) z kołnierzem i jasną owijką u dołu, owalna obręcz (elipsa dopasowana do ikony:
    okrąg pochylony tak, by z przodu dawał ten sam owal), worek siatki od obręczy w prawo i w dół (kratka: pierścienie
    i południki, blask świetlika przez siatkę), świetlik w obręczy (żółty odwłok, białe skrzydełka).
    Lustro: worek na zewnątrz prawej łapy (z dala od głowy kota)."""
    import cv2
    import numpy as np
    bg = _bg()
    M = {}

    def maska(im):
        _H, _S, V = bg.hsv(im)
        m = (im[..., 3] > 128) & (V > 0.22)
        return bg.maska(im, h=(0, 360), alfa=128, domknij=0) & m

    def y_drz(im, alfa):
        ys = np.nonzero(alfa.any(1))[0]
        y_dol = int(ys.max())
        y = y_dol - 3
        while y > 0:
            od = odcinki(alfa[y])
            if len(od) != 1 or od[0][1] - od[0][0] > 50:
                break
            y -= 1
        M["y_szczyt"] = y
        M["drewno"] = bg.maska(im, h=(12, 42), s=(0.25, 0.78), v=(0.3, 0.92))
        return y + 2, y_dol - 4

    def tony(c):
        _H, Sa, V = bg.hsv(c["im"])
        ys, xs = c["ys"], c["xs"]
        jas = []
        for y in range(int(ys[len(ys) // 2]), int(ys[-1])):
            x = int(np.interp(y, ys, xs))
            if ((Sa[y, x - 5:x + 5] < 0.32) & (V[y, x - 5:x + 5] > 0.7)).sum() > 4:
                jas.append(y)
        w0, w1 = (min(jas), max(jas)) if jas else (ys[-1] - 150, ys[-1] - 20)
        tw0, tw1 = c["t"](w1), c["t"](w0)
        return ([{"ton": "drewno_jasne", "kat": [150, 210]}, {"ton": "owijka", "t": [tw0, tw1]}] +
                pasy(tw0 + 0.01, tw1 - 0.01, 7, "owijka_linia", 0.25) +
                [{"ton": "drewno_ciemne", "koniec": True, "t": [0.0, 0.2]}])

    def ozdoby(c):
        S, im, alfa = c["S"], c["im"], c["alfa"]
        wyn = []
        # obręcz: elipsa dopasowana do drewna nad drzewcem
        ob = M["drewno"].copy()
        ob[M["y_szczyt"] - 25:, :] = False
        pk = np.argwhere(ob)[:, ::-1].astype(np.float32)
        (ex, ey), (d1, d2), ang = cv2.fitEllipse(pk)
        duza, mala = max(d1, d2) / 2.0, min(d1, d2) / 2.0
        th = math.radians(ang if d2 >= d1 else ang + 90)
        e1 = np.array([math.sin(th), math.cos(th), 0.0])              # duża oś (obraz: dx = sin, dy = −cos → dane +Y)
        if e1[1] < 0:
            e1 = -e1
        v_s = np.array([e1[1], -e1[0], 0.0])
        if v_s[0] < 0:
            v_s = -v_s
        R = S.d(duza - 6)
        phi = math.acos(min(1.0, (mala - 6) / max(1.0, duza - 6)))
        e2 = v_s * math.cos(phi) + np.array([0.0, 0.0, 1.0]) * math.sin(phi)
        n = np.cross(e2, e1)
        d = -n if (-n)[0] > 0 else n
        # lustro X + ujęcie od tyłu (Ry 180) = odbicie Z widoku z przodu: obręcz i worek budowane odbite w Z, żeby
        # plansza pokazywała broń jak ikona (worek od patrzącego, świetlik w obręczy od strony patrzącego)
        fz = np.array([1.0, 1.0, -1.0])
        e2, n, d = e2 * fz, n * fz, d * fz
        cc = np.array(S.p(ex, ey))
        wyn.append(rurka("obrecz", pierscien(cc, e1, e2, R, 32), 0.042, "drewno",
                         [{"ton": "drewno_jasne", "kat": [60, 120]}], konce=("otwarty", "otwarty"), segm=8,
                         szer=[_r(v) for v in d]))
        # kołnierz: od szczytu drzewca do obręczy
        dol_ob = cc - e1 * R
        top = c["pkt"][-1]
        wyn.append(rurka("kolnierz", [top, [(top[0] + dol_ob[0]) / 2, (top[1] + dol_ob[1]) / 2, 0.0], list(dol_ob)],
                         _r(c["rr"][-1] * 1.35), "drewno", [{"ton": "drewno_jasne", "kat": [150, 210]}],
                         konce=("kopula", "kopula"), szer=(1, 0, 0)))
        # worek: od obręczy wzdłuż d, opada; czubek z ikony (najdalszy punkt siatki od obręczy)
        siat = bg.maska(im, s=(0.0, 0.2), v=(0.4, 0.95)) & alfa
        ps = np.argwhere(siat)
        dd = (ps[:, 1] - ex) * 1.0 + (ps[:, 0] - ey) * 0.35
        tip = ps[int(np.argmax(dd))]
        dx_s, sag_s = S.d(tip[1] - ex), S.d(tip[0] - ey)
        Lb = max(0.3, dx_s / max(0.3, abs(d[0])))
        pw, aw = [], []
        for u in np.linspace(0.0, 1.0, 22):
            p = cc + d * Lb * u * 0.92 + np.array([0.0, -1.0, 0.0]) * sag_s * u ** 2 * 0.85
            pw.append([_r(v) for v in p])
            aw.append(_r(max(0.03, R * max(0.14, 1 - u ** 1.6) ** 0.55)))
        # kratka: co trzeci rząd ścian i co czwarta kolumna (segm 40 → środki ścian co 9°, od 4,5°)
        tw = dlugosci(pw)
        tony_w = (poludniki(10, "siatka_linia", 10.0, przes=4.5) +
                  [{"ton": "siatka_linia", "t": [_r(tw[i] - 1e-4), _r(tw[i] + 1e-4)], "bez_konca": True}
                   for i in range(1, len(tw) - 2, 3)] +
                  [{"ton": "siatka_przod", "koniec": True, "t": [0.0, 0.05]}])
        wyn.append({"typ": "loft", "nazwa": "worek", "punkty": pw, "a": aw, "b": aw, "n": 2.0, "segm": 40,
                    "szer": [_r(v) for v in e1], "konce": ["plaski", "kopula"], "ton": "siatka", "tony": tony_w,
                    "bez_decymacji": True})
        # świetlik w obręczy (na siatce od przodu)
        nv = n if n[2] < 0 else -n
        sw = cc + nv * 0.06 + e1 * R * 0.2
        b_ = np.cross(e1, nv)

        def pp(a, b, cn=0.0):
            return [_r(x) for x in sw + e1 * a + b_ * b + nv * cn]
        wyn.append({"typ": "kule", "nazwa": "swietlik", "kule": [pp(-0.05, -0.02) + [0.055, 0.045, 0.04],
                                                                 pp(0.02, 0.0) + [0.035, 0.035, 0.035],
                                                                 pp(0.065, 0.005) + [0.028, 0.028, 0.028]],
                    "rozdz": 0.012, "ton": "swietlik", "kropki": [{"p": pp(-0.06, -0.025), "r": 0.06, "ton": "blask_zolty"}]})
        for zn in (1, -1):
            wyn.append({"typ": "kule", "nazwa": "skrzydelko", "kule": [pp(0.0, zn * 0.06, 0.02) + [0.06, 0.028, 0.012]],
                        "rozdz": 0.01, "ton": "skrzydelko"})
        return wyn
    paleta = {"drewno": "AF825D", "drewno_jasne": "CFA472", "drewno_ciemne": "875E4D", "owijka": "DACB9F",
              "owijka_linia": "5F4A3A", "siatka": "D3D6DE", "siatka_linia": "5E5966", "siatka_przod": "7E7F94",
              "blask": "F4E39C", "swietlik": "403630", "blask_zolty": "F8E16D", "skrzydelko": "F6F6F0"}
    return kostur("bagno_kostur_swietlikow", "Bron_Bagno3_Mag", 2.5, maska, y_drz, chwyt=0.42, lustro_x=True,
                  ozdoby=ozdoby, paleta=paleta, budzet=3800, tony=tony, rmin=0.035, prosto=True, wygl=15)


# ---------------------------------------------------------------- Kostur Bulgotnika
def kostur_bulgotnika():
    """Drzewce z dwóch skręconych pasm (linia i grubość z ikony), złota czasza z pazurami i kołnierzem (profil
    obrotowy z maski koloru), okrągła kolba z szyjką i rantem (profil z sylwetki ikony), zielony eliksir do poziomu
    z ikony z jaśniejszymi bąbelkami, odblask szkła, korek; brązowe bąble wokół kolby (pozycje i wielkości z ikony)."""
    import cv2
    import numpy as np
    bg = _bg()
    M = {}

    def maska(im):
        _H, _S, V = bg.hsv(im)
        m = (im[..., 3] > 128) & (V > 0.2) & ~bg.maska(im, h=(28, 55), s=(0.4, 1.0), v=(0.55, 1.0))
        return bg.maska(np.dstack([im[..., :3], (m * 255).astype(np.uint8)]), domknij=4)

    def y_drz(im, alfa):
        zl = bg.najwieksza(bg.maska(im, h=(28, 55), s=(0.4, 1.0), v=(0.55, 1.0), domknij=2))   # czasza (bez korka)
        M["zloto"] = zl
        yz = np.nonzero(zl.sum(1) > 10)[0]
        M["yz"] = (int(yz.min()), int(yz.max()))
        ys = np.nonzero(alfa.any(1))[0]
        return int(yz.max()) + 16, int(ys.max()) - 2

    def ozdoby(c):
        S, im, alfa = c["S"], c["im"], c["alfa"]
        wyn = []
        n, lab, st, cen = cv2.connectedComponentsWithStats(alfa.astype(np.uint8), 8)
        glowny = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        gl = lab == glowny
        yz0, yz1 = M["yz"]
        # oś głowicy: środek najszerszego wiersza kolby
        szer = [(o[1] - o[0], (o[0] + o[1]) / 2.0) for y in range(c["y_top"] + 40, yz0)
                for o in odcinki(gl[y])]
        xo = max(szer)[1]
        X0 = S.x(xo)
        # czasza: profil złota wiersz po wierszu (obwiednia), od kołnierza w górę do brzegu
        prof = [[0.0, _r(S.y(yz1))]]
        for y in range(yz1, yz0 - 1, -4):
            x = np.nonzero(M["zloto"][y])[0]
            if len(x) > 3:
                prof.append([_r(S.d(max(xo - x.min(), x.max() - xo) - 1)), _r(S.y(y))])
        prof.append([_r(prof[-1][0] * 0.8), _r(S.y(yz0) - 0.02)])
        prof.append([0.0, _r(S.y(yz0) - 0.04)])
        wyn.append({"typ": "obrot", "nazwa": "czasza", "profil": prof, "srodek": [_r(X0), 0.0, 0.0], "segm": 24,
                    "ton": "zloto", "tony": [{"ton": "zloto_ciemne", "ny": [-1.0, -0.4]}, {"ton": "zloto_jasne", "ny": [0.7, 1.0]}],
                    "kropki": [{"kier": [math.cos(a), 0.15, math.sin(a)], "r": 6, "ton": "zloto_ciemne"}
                               for a in np.linspace(0, 2 * math.pi, 9)[:-1]]})
        # kolba: profil sylwetki od dna czaszy w górę do szyjki
        rows = []
        for y in range(yz0 + 25, c["y_top"], -3):
            od = [o for o in odcinki(gl[y]) if o[0] - 2 <= xo <= o[1] + 2]
            if od:
                rows.append((y, max(xo - od[0][0], od[0][1] - xo) - OBRYS))
        rows = np.array(rows, float)
        r_max = rows[:, 1].max()
        y_max = rows[int(np.argmax(rows[:, 1])), 0]
        y_sz = next(y for y, r in rows if y < y_max and r < 0.42 * r_max)
        kor = bg.maska(im, h=(18, 45), s=(0.3, 0.8), v=(0.45, 0.95)) & gl
        yk = np.nonzero(kor[:int(y_sz)].sum(1) > 6)[0]
        y_k1 = int(yk.max()) if len(yk) else c["y_top"] + 30
        Rb = S.d(r_max)
        Yb = S.y(y_max)
        pf = [[0.0, _r(Yb - Rb * 0.98)]]
        for a in np.linspace(-0.92, 0.0, 6):
            pf.append([_r(Rb * math.sqrt(1 - a * a)), _r(Yb + Rb * a)])
        for y, r in rows:
            if y_sz < y < y_max:
                pf.append([_r(S.d(r)), _r(S.y(y))])
        szyja = [r for y, r in rows if y_k1 < y <= y_sz]
        r_sz = S.d(np.median(szyja)) if szyja else Rb * 0.3
        pf += [[_r(r_sz), _r(S.y(y_sz))], [_r(r_sz), _r(S.y(y_k1) - 0.035)], [_r(r_sz * 1.25), _r(S.y(y_k1) - 0.03)],
               [_r(r_sz * 1.25), _r(S.y(y_k1) + 0.005)], [0.0, _r(S.y(y_k1) + 0.005)]]
        ziel = bg.maska(im, h=(80, 160), s=(0.3, 1.0), v=(0.3, 1.0)) & gl
        yzl = np.nonzero(ziel.sum(1) > 8)[0]
        Y_liq = S.y(np.percentile(yzl, 12)) if len(yzl) else Yb
        kropki = [{"kier": [-0.55, 0.55, 0.62], "r": 13, "ton": "odblask"},
                  {"kier": [-0.35, 0.72, 0.6], "r": 6, "ton": "odblask"}]
        for a, b, r in ((0.3, -0.35, 9), (-0.35, -0.55, 7), (0.55, -0.1, 7), (0.05, -0.7, 6)):
            kropki.append({"kier": [a, b, 0.85], "r": r, "ton": "babel"})
        wyn.append({"typ": "obrot", "nazwa": "kolba", "profil": pf, "srodek": [_r(X0), 0.0, 0.0], "segm": 24,
                    "ton": "szklo",
                    "tony": [{"ton": "eliksir", "y": [-9.0, _r(Y_liq)]},
                             {"ton": "eliksir_jasny", "y": [_r(Y_liq - 0.05), _r(Y_liq)]},
                             {"ton": "eliksir_ciemny", "y": [-9.0, _r(Y_liq - 0.2)], "ny": [-1.0, -0.2]},
                             {"ton": "rant", "y": [_r(S.y(y_k1) - 0.04), 9.0]}],
                    "kropki": kropki, "bez_decymacji": True})
        gor = [r for y, r in rows if y <= y_k1]
        rk = S.d(np.median(gor)) if gor else r_sz * 1.2
        wyn.append({"typ": "obrot", "nazwa": "korek",
                    "profil": [[0.0, _r(S.y(y_k1) - 0.01)], [_r(r_sz * 0.95), _r(S.y(y_k1) - 0.01)],
                               [_r(rk), _r(S.y(c["y_top"]) - 0.02)], [_r(rk * 0.85), _r(S.y(c["y_top"]) + 0.005)],
                               [0.0, _r(S.y(c["y_top"]) + 0.01)]],
                    "srodek": [_r(X0), 0.0, 0.0], "segm": 14, "ton": "korek",
                    "tony": [{"ton": "korek_ciemny", "ny": [0.7, 1.0]}]})
        # pazury czaszy: cztery stożki wzdłuż bańki
        for k, a in enumerate((0.0, 90.0, 180.0, 270.0)):
            ar = math.radians(a + 45)
            dirv = np.array([math.cos(ar), 0.0, math.sin(ar)])
            p0 = dirv * Rb * 0.92 + np.array([X0, S.y(yz0) + 0.01, 0.0])
            p1 = dirv * Rb * 0.86 + np.array([X0, S.y(yz0) + 0.13, 0.0])
            wyn.append({"typ": "loft", "nazwa": "pazur %d" % k,
                        "punkty": [[_r(v) for v in p0], [_r(v) for v in (p0 + p1) / 2], [_r(v) for v in p1]],
                        "a": [0.035, 0.025, 0.012], "b": [0.02, 0.016, 0.01], "n": 2.0, "segm": 8,
                        "szer": [_r(-dirv[2]), 0.0, _r(dirv[0])], "konce": ["plaski", "szpic"], "ton": "zloto",
                        "tony": [{"ton": "zloto_jasne", "kat": [60, 120]}]})
        # bąble wokół kolby: pozostałe składowe sylwetki
        for k in range(1, n):
            if k == glowny or st[k, cv2.CC_STAT_AREA] < 40:
                continue
            bx, by = cen[k]
            r = math.sqrt(st[k, cv2.CC_STAT_AREA] / math.pi) - OBRYS * 0.8
            z = (0.1, -0.12, 0.06, -0.05, 0.13, -0.09)[k % 6]
            wyn.append(kulka("babel %d" % k, S.p(bx, by, z), max(0.025, S.d(r)), "bab",
                             [{"ton": "bab_ciemny", "ny": [-1.0, -0.3]}],
                             [{"kier": [-0.5, 0.6, 0.6], "r": 22, "ton": "bab_jasny"}], segm=10))
        return wyn

    def tony(c):
        return [{"ton": "drewno_jasne", "kat": [150, 200]}, {"ton": "drewno_ciemne", "kat": [330, 20]}]
    paleta = {"drewno": "765A45", "drewno_jasne": "A0826A", "drewno_ciemne": "4A3A33", "zloto": "EEB54A",
              "zloto_jasne": "F8D67E", "zloto_ciemne": "C27F25", "szklo": "B0DBBE", "rant": "8FC3CC", "odblask": "F2FBF6",
              "eliksir": "53A462", "eliksir_jasny": "84CA74", "eliksir_ciemny": "3B7B56", "babel": "A6DD8E",
              "korek": "C39A62", "korek_ciemny": "9A744A", "bab": "6F5440", "bab_ciemny": "4A382C", "bab_jasny": "A08468"}
    return kostur("bagno_kostur_bulgotnika", "Bron_BagnoEpicki_Mag", 2.5, maska, y_drz, chwyt=0.42, pasma=2, skret=3.0,
                  ozdoby=ozdoby, paleta=paleta, budzet=3800, tony=tony, rmin=0.035)


# =========================================================================== ZWIADOWCA: Proca z Wyrzuconego Drewna
def proca_z_drewna():
    """Wybielony konar w Y: trzon i dwa ramiona z linii środkowych ikony (szerokość prostopadła do gałęzi), sęk
    z prawej, ścięte końce; zielone owijki na końcach ramion (wiersze z maski koloru), dwie gumki do koszyczka
    z zielonej siatki (jajo w kratkę: białe oczka, zielone sznurki), prawa gumka za lewym ramieniem jak na ikonie.
    Chwyt w połowie trzonu, widełki w górę (rodzaj „proca”). Poprawka 3.12.2026 (Karol: „widełki cienkie, na ikonie
    to gruba biała gałąź”): ramiona 1,75 raza grubsze (z owijkami), trzon 1,3 raza — sylwetka grubego konaru z ikony.
    Gumki i koszyczek idą poza siatkę (guma_osobno), więc ich końce zostają na osi ramion."""
    import numpy as np
    K_RAM, K_TRZ = 1.75, 1.3
    bg = _bg()
    im = ikona_cala("Bron_Bagno1_Zwiadowca")
    alfa = im[..., 3] > 128
    _H, Sa, V = bg.hsv(im)
    ziel = bg.maska(im, h=(95, 170), s=(0.25, 1.0), v=(0.2, 1.0), domknij=1)
    zd = bg.maska(im, h=(95, 170), s=(0.25, 1.0), v=(0.2, 1.0), domknij=3)
    import cv2
    d0 = (alfa & (V > 0.33) & (Sa < 0.36) & ~zd).astype(np.uint8)
    n_, lab_, st_, _c = cv2.connectedComponentsWithStats(d0, 8)
    drewno = np.isin(lab_, [i for i in range(1, n_) if st_[i, cv2.CC_STAT_AREA] > 150])
    drewno = bg.maska(np.dstack([im[..., :3], (drewno * 255).astype(np.uint8)]), domknij=3)
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    yd = np.nonzero(drewno.any(1))[0]
    yw0, yw1 = int(yd.min()), int(yd.max())
    # rozwidlenie: idąc od dołu, pierwszy wiersz z dwoma pasami drewna
    def jeden(y):                                                    # jeden szeroki pas (trzon pod rozwidleniem)
        return len([o for o in odcinki(drewno[y]) if o[1] - o[0] >= 12]) == 1
    # rozwidlenie: idąc od ramion w dół, pierwszy wiersz, od którego przez 6 wierszy drewno jest jednym pasem
    y_kr = next(y for y in range(int(yw0 + 0.3 * (yw1 - yw0)), yw1) if all(jeden(y + k) for k in range(6)))
    s = 1.65 / float(y_dol - y_top)
    yh, Lh, Rh = bg.profil_szerokosci(drewno, y_kr + 2, yw1 - 2, tol=3.0, zewnatrz=True)
    x_dziel = float(np.median((Lh[:25] + Rh[:25]) / 2))              # oś trzonu przy rozwidleniu: lewe / prawe ramię
    Lh, Rh = bg.wygladz(Lh, 9), bg.wygladz(Rh, 9)
    yg = (y_kr + yw1) / 2.0
    xg = float(np.interp(yg, yh, (Lh + Rh) / 2))
    S = bg.Skala(s, xg, yg)
    czesci = []
    tony_d = [{"ton": "drewno_cien", "kat": [300, 60]}, {"ton": "drewno_jasne", "kat": [150, 210]},
              {"ton": "sloj", "kat": [112, 118]}, {"ton": "sloj", "kat": [242, 248]}]
    # trzon: od dołu do rozwidlenia
    j = probki(len(yh), 10)[::-1]
    pt = [S.p((Lh[i] + Rh[i]) / 2, yh[i]) for i in j]
    rt = [_r(S.d((Rh[i] - Lh[i]) / 2 + 1.5) * K_TRZ) for i in j]
    pt.append(S.p((Lh[0] + Rh[0]) / 2, y_kr - 22))
    rt.append(_r(rt[-1] * 1.05))
    czesci.append({"typ": "loft", "nazwa": "trzon", "punkty": pt, "a": rt, "b": [_r(r * 0.92) for r in rt], "n": 2.0,
                   "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "ton": "drewno",
                   "tony": tony_d + [{"ton": "ciecie", "koniec": True, "t": [0.0, 0.3]}], "waga_budzetu": 1.0})
    # ramiona: lewy / prawy pas nad rozwidleniem
    ramiona = {}
    for strona in ("lewy", "prawy"):
        ys, xs, ws = srodki(drewno, yw0 + 2, y_kr + 2, "najdluzszy", min_dl=6,
                            x_do=x_dziel if strona == "lewy" else None, x_od=x_dziel if strona == "prawy" else None)
        xs = bg.wygladz(xs, 9)
        ws = bg.wygladz(poprawka_skosu(xs, ys, ws), 9)
        j = probki(len(ys), 10)[::-1]                                 # od rozwidlenia w górę
        pr = [S.p((Lh[0] + Rh[0]) / 2, y_kr + 12)] + [S.p(xs[i], ys[i]) for i in j]
        rr = [_r(rt[-1] * 0.9)] + [_r(max(0.06, S.d(ws[i] / 2 + 1.5) * K_RAM)) for i in j]
        ramiona[strona] = [ys, xs, ws]
        czesci.append({"typ": "loft", "nazwa": "ramie " + strona, "punkty": pr, "a": rr, "b": [_r(r * 0.92) for r in rr],
                       "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["kopula", "plaski"], "ton": "drewno",
                       "tony": tony_d + [{"ton": "ciecie", "koniec": True, "t": [0.7, 1.0]}], "waga_budzetu": 1.0})
        # owijka: zielone wiersze przy końcu ramienia
        wz = [y for y in range(yw0, int(yw0 + 0.45 * (y_kr - yw0)))
              if ziel[y, max(0, int(np.interp(y, ys, xs)) - 30):int(np.interp(y, ys, xs)) + 30].sum() > 12]
        if wz:
            o0, o1 = min(wz), max(wz)
            yo = np.linspace(o1, o0, 5)
            po = [S.p(float(np.interp(y, ys, xs)), y) for y in yo]
            ro = [_r(max(0.06, S.d(float(np.interp(y, ys, ws)) / 2 + 1.5) * K_RAM) + 0.022) for y in yo]
            czesci.append({"typ": "loft", "nazwa": "owijka " + strona, "punkty": po, "a": ro, "b": ro, "n": 2.0,
                           "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "zielony",
                           "tony": pasy(0.05, 0.95, 4, "zielony_ciemny", 0.3) + [{"ton": "zielony_jasny", "kat": [150, 210]}],
                           "bez_decymacji": True})
            ramiona[strona].append(o1)
    # sęk: drewno na prawo od trzonu
    sek = drewno.copy()
    for i, y in enumerate(yh.astype(int)):
        sek[y, :int(Rh[i]) + 3] = False
    sek[:y_kr + 10, :] = False
    ps = bg.plamy(sek, 30)
    if ps:
        cx, cy, pole, (x0, y0, w, h) = ps[0]
        pk = np.argwhere(sek[y0:y0 + h, x0:x0 + w]) + [y0, x0]
        tip = pk[int(np.argmax(pk[:, 1] - 0.5 * pk[:, 0]))]
        xb = float(np.interp(tip[0] + 15, yh, (Lh + Rh) / 2))
        czesci.append({"typ": "loft", "nazwa": "sek", "punkty": [S.p(xb, tip[0] + 18), S.p((xb + tip[1]) / 2, tip[0] + 8),
                                                                 S.p(tip[1] - 3, tip[0] + 2)],
                       "a": [0.06, 0.05, 0.042], "b": [0.06, 0.05, 0.042], "n": 2.0, "segm": 10, "szer": (0, 0, 1),
                       "konce": ["plaski", "plaski"], "ton": "drewno", "tony": [{"ton": "ciecie", "koniec": True}]})
    # koszyczek: zielono-biała plama po lewej
    k0 = (ziel | ((Sa < 0.14) & (V > 0.85) & alfa)) & (np.arange(N)[None, :] < xg - 25) &         (np.arange(N)[:, None] > y_kr + 20)
    kosz = bg.najwieksza(bg.maska(np.dstack([im[..., :3], (k0 * 255).astype(np.uint8)]), domknij=5))
    yk_all = np.nonzero(kosz.any(1))[0]
    yk_, xk_, wk_ = srodki(kosz, int(yk_all.min()), int(yk_all.max()), "najdluzszy", min_dl=4)
    xk_, wk_ = bg.wygladz(xk_, 9), bg.wygladz(wk_, 9)
    j = probki(len(yk_), 8)
    pk_ = [S.p(xk_[i], yk_[i]) for i in j]
    rk_ = [_r(max(0.03, S.d(wk_[i] / 2))) for i in j]
    czesci.append({"typ": "loft", "nazwa": "koszyczek", "punkty": pk_, "a": rk_, "b": [_r(r * 0.85) for r in rk_],
                   "n": 2.0, "segm": 24, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "ton": "siatka",
                   "tony": (poludniki(8, "zielony", 20.0) + pasy(0.12, 0.98, 5, "zielony", 0.32) +
                            [{"ton": "zielony_ciemny", "t": [0.0, 0.08]},
                             {"ton": "zielony_ciemny", "koniec": True, "t": [0.0, 0.2]}]),
                   "bez_decymacji": True})
    gk = pk_[0]
    # gumki: z dolnego brzegu owijek do brzegu koszyczka; prawa za lewym ramieniem (z < 0)
    for strona, zz, dx in (("lewy", 0.0, -0.6), ("prawy", -0.07, 0.6)):
        r_ = ramiona[strona]
        if len(r_) < 4:
            continue
        ys, xs, ws, o1 = r_
        a0 = S.p(float(np.interp(o1, ys, xs)), o1, 0.0)
        a1 = [gk[0] + dx * rk_[0], gk[1] + 0.02, 0.0]
        mid = [(a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, zz]
        czesci.append(rurka("gumka " + strona, [a0, mid, a1], 0.02, "zielony",
                            [{"ton": "zielony_jasny", "kat": [60, 120]}], konce=("plaski", "plaski")))
    paleta = {"drewno": "E8DCC9", "drewno_jasne": "F7EFDE", "drewno_cien": "AE9CAE", "sloj": "C9BBB6", "ciecie": "FBF6EA",
              "zielony": "549A64", "zielony_jasny": "81D28E", "zielony_ciemny": "3F7750", "siatka": "FAF8F2"}
    return {"id": "bagno_proca_z_drewna", "klucz": "Bron_Bagno1_Zwiadowca", "paleta": paleta, "budzet": 3200,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -20), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 80, -20), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-25, -40, -15), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== katalog (dopisywany do bronie_gladkie)
BRONIE = {"bagno_miecz_z_wiosla": miecz_z_wiosla, "bagno_komarza_szpada": komarza_szpada,
          "bagno_zebata_szabla": zebata_szabla, "bagno_proca_z_drewna": proca_z_drewna,
          "bagno_trzcinowy_luk": trzcinowy_luk, "bagno_luk_wazki": luk_wazki, "bagno_luk_rechotka": luk_rechotka,
          "bagno_wedka_czarodzieja": wedka_czarodzieja, "bagno_kostur_swietlikow": kostur_swietlikow,
          "bagno_kostur_bulgotnika": kostur_bulgotnika}
_W = {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": ("idle_miecz", "chod", "atak"), "atak": ("atak", 10),
      "spoczynek": ("idle_miecz", 0), "kamera": (-0.85, 0.24, 0.62)}
_L = {"aktor": "kot_zwiadowca", "chwyt": "luk", "klipy": ("idle_luk", "chod_luk", "atak_luk"), "atak": ("atak_luk", 18),
      "spoczynek": ("idle_luk", 0), "kamera": (0.8, 0.22, 0.75)}
_M = {"aktor": "kot_mag", "chwyt": "drzewce", "klipy": ("idle", "chod", "atak"), "atak": ("atak", 9),
      "spoczynek": ("idle", 0), "kamera": (-0.7, 0.2, 0.85)}
AKTORZY = {
    "bagno_miecz_z_wiosla": dict(_W), "bagno_zebata_szabla": dict(_W),
    # szpada: rodzaj „dzida” — spoczynek w gardzie (idle), pchnięcie
    "bagno_komarza_szpada": dict(_W, klipy=("idle", "chod", "atak_pchniecie"), atak=("atak_pchniecie", 11),
                                 spoczynek=("idle", 0)),
    "bagno_proca_z_drewna": {"aktor": "kot_zwiadowca", "chwyt": "proca", "klipy": ("idle", "chod", "atak_proca"),
                             "atak": ("atak_proca", 16), "spoczynek": ("idle", 0), "kamera": (-0.8, 0.22, 0.75)},
    "bagno_trzcinowy_luk": dict(_L), "bagno_luk_wazki": dict(_L), "bagno_luk_rechotka": dict(_L),
    "bagno_wedka_czarodzieja": dict(_M), "bagno_kostur_swietlikow": dict(_M), "bagno_kostur_bulgotnika": dict(_M)}
NAZWY = {"bagno_miecz_z_wiosla": "Miecz z Wiosła", "bagno_komarza_szpada": "Komarza Szpada",
         "bagno_zebata_szabla": "Zębata Szabla Kłodokłapa", "bagno_proca_z_drewna": "Proca z Wyrzuconego Drewna",
         "bagno_trzcinowy_luk": "Trzcinowy Łuk", "bagno_luk_wazki": "Łuk Ważki", "bagno_luk_rechotka": "Łuk Rechotka",
         "bagno_wedka_czarodzieja": "Wędka Czarodzieja", "bagno_kostur_swietlikow": "Kostur z Siatką na Świetliki",
         "bagno_kostur_bulgotnika": "Kostur Bulgotnika"}
KLUCZE = {"bagno_miecz_z_wiosla": "Bron_Bagno1_Wojownik", "bagno_komarza_szpada": "Bron_Bagno3_Wojownik",
          "bagno_zebata_szabla": "Bron_BagnoEpicki_Wojownik", "bagno_proca_z_drewna": "Bron_Bagno1_Zwiadowca",
          "bagno_trzcinowy_luk": "Bron_Bagno2_Zwiadowca", "bagno_luk_wazki": "Bron_Bagno3_Zwiadowca",
          "bagno_luk_rechotka": "Bron_BagnoEpicki_Zwiadowca", "bagno_wedka_czarodzieja": "Bron_Bagno1_Mag",
          "bagno_kostur_swietlikow": "Bron_Bagno3_Mag", "bagno_kostur_bulgotnika": "Bron_BagnoEpicki_Mag"}
# pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny — chwyty.obrot_korekty), gdy rodzajowy chwyt wbija broń
# w ciało kota: przeszukanie siatki (szukaj_pochylenia, każda klatka spoczynku, chodu i ataku klasy) 3.12.2026.
# Rodzajowe → najgorszy odstęp: Wiosło −0,03 (pióro w głowie w ataku, w ziemi −0,04), Szabla −0,07 (głowa w chodzie
# i ataku), Proca −0,17 (widełki w głowie w atak_proca), Rechotka −0,09 (zawijas w ogonie w atak_luk po wygięciu w C).
POCHYLENIE = {"bagno_miecz_z_wiosla": (0.0, 15.0, -10.0, 0.0),        # najgorszy odstęp +0,10 (spoczynek)
              "bagno_zebata_szabla": (0.0, 15.0, -20.0, 30.0),        # +0,16
              "bagno_komarza_szpada": (0.0, 15.0, -20.0, 45.0),       # +0,06 (rodzajowy: −0,02 w chodzie)
              "bagno_proca_z_drewna": (15.0, 40.0, 15.0, 0.0)}        # −0,01 (wąs w kl. 13 atak_proca — styk)
# Łuk Rechotka miał własne (40°, 40°, −55°, −15°) do dawnego chwytu łuku obok łapy; od 3.12.2026 (pięść na majdanie,
# nowa postawa łucznika) wszystkie łuki mają chwyt rodzajowy — klipy łuku liczą łapę z ułożenia łuku


def zarejestruj(bg):
    """Wpisy Bagna w katalogu bronie_gladkie (wywołuje bronie_gladkie._dolacz_krainy przy imporcie)."""
    global BG
    BG = bg
    bg.BRONIE.update(BRONIE)
    bg.AKTORZY.update(AKTORZY)
    bg.NAZWY.update(NAZWY)
    bg.POCHYLENIE.update(POCHYLENIE)
    if hasattr(bg, "KLUCZE"):
        bg.KLUCZE.update(KLUCZE)


def zbiorcza(ids=None, cel=None, tytul="Bronie gładkie z ikon UI — Bagno (ikona | model | kot w spoczynku | kot w ataku)"):
    """Jedna plansza wielu broni (ikona | model przód | kot w spoczynku | kot w ataku) wycięta z plansz
    wynik/bronie_gladkie/<id>_plansza.jpg — porównanie naraz zamiast osobnych rund (prośba Karola o koszt, 3.12)."""
    from PIL import Image, ImageDraw
    bg = _bg()
    ids = [i for i in (ids or list(BRONIE)) if os.path.isfile(os.path.join(bg.WYNIK, i + "_plansza.jpg"))]
    fn, fb, fs = bg._czcionki()
    K = 260
    W = 4 * K + 16
    kol = 2 if len(ids) > 4 else 1
    rz = (len(ids) + kol - 1) // kol
    im = Image.new("RGB", (kol * W, rz * (K + 40) + 64), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 14), tytul, font=fb, fill="#ffffff")
    for n, i in enumerate(ids):
        pl = Image.open(os.path.join(bg.WYNIK, i + "_plansza.jpg")).convert("RGB")
        x0, y0 = (n // rz) * W, 64 + (n % rz) * (K + 40)
        dr.text((x0 + 12, y0 + 2), bg.NAZWY.get(i, i), font=fs, fill="#ffffff")
        wyc = [pl.crop((16, 112, 444, 568)), pl.crop((476, 112, 904, 568)),
               pl.crop((16, 622, 444, 1078)), pl.crop((476, 622, 904, 1078))]
        for k, ob in enumerate(wyc):
            ob.thumbnail((K - 8, K - 8))
            im.paste(ob, (x0 + 8 + k * K + (K - 8 - ob.width) // 2, y0 + 34))
    cel = cel or os.path.join(bg.WYNIK, "bronie_gladkie_bagno.jpg")
    im.save(cel, quality=88)
    return cel


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    _bg()
    if sys.argv[1:2] == ["zbiorcza"]:
        print(zbiorcza(sys.argv[2].split(",") if len(sys.argv) > 2 else None))


# =========================================================================== pochylenie w łapie (przeszukanie siatki)
def punkty_glb(id_):
    """Wierzchołki gotowego GLB (wynik/bronie_gladkie/<id>.glb) w układzie broni — glTF (+Y w górę) = układ danych."""
    import json as _j
    import struct
    import numpy as np
    with open(os.path.join(_bg().WYNIK, id_ + ".glb"), "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = _j.loads(b[20:20 + n])
    bin0 = 20 + n + 8
    wyn = []
    for m in j["meshes"]:
        for pr in m["primitives"]:
            acc = j["accessors"][pr["attributes"]["POSITION"]]
            bv = j["bufferViews"][acc["bufferView"]]
            o = bin0 + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            wyn.append(np.frombuffer(b[o:o + 12 * acc["count"]], dtype="<f4").reshape(-1, 3))
    return np.concatenate(wyn).astype(float)


def szukaj_pochylenia(id_, siatka, zapas=0.03, punkty=None):
    """Pochylenie broni w łapie (do_przodu, na_zewnatrz, skret, wlasny), przy którym kontrola (każda klatka
    spoczynku, chodu i ataku klasy) jest czysta z największym zapasem: max po siatce min(odstęp, ziemia).
    Zwraca [(wynik, pochylenie, kontrola)] od najlepszego."""
    import itertools
    bg = _bg()
    P = punkty if punkty is not None else punkty_glb(id_)
    stare = bg.POCHYLENIE.get(id_)
    wyniki = []
    try:
        for poch in itertools.product(*siatka):
            bg.POCHYLENIE[id_] = tuple(float(v) for v in poch)
            k = bg.kontrola(id_, P, zapas)
            w = min(min(v["odstep"], v["ziemia"]) for v in k.values())
            wyniki.append((round(w, 3), tuple(poch), k))
    finally:
        if stare is None:
            bg.POCHYLENIE.pop(id_, None)
        else:
            bg.POCHYLENIE[id_] = stare
    return sorted(wyniki, key=lambda t: -t[0])
