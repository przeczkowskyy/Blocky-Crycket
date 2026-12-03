# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE DŻUNGLI — 12 broni setów Dżungli metodą „bronie gładkie z ikon UI” (swiat/postacie/bronie_gladkie.py,
Karol 3.12.2026: „kierunek jest właściwy”). Status: propozycja. Wspólne funkcje metody są w bronie_gladkie.py (bez
zmian); tu są tylko wpisy Dżungli, pomocniki części i własna nakładka Blendera (bronie_gladkie_dzungla_blender.py:
część „klin” — głownia jednosieczna, tony „u” i „spirala”).

    python -B swiat/postacie/bronie_gladkie_dzungla.py wszystko --tylko dzungla_maczeta_turysty   # GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_dzungla.py wszystko --klasa wojownik                  # + plansza klasy
    python -B swiat/postacie/bronie_gladkie_dzungla.py plansza_klasy --klasa wojownik
    python -B swiat/postacie/bronie_gladkie_dzungla.py wdrozenie      # wynik/bronie_gladkie/dzungla_wdrozenie.json

Wyniki: swiat/postacie/wynik/bronie_gladkie/dzungla_<…>.glb (+ _plansza.jpg, _zblizenie.jpg, _kontrola.json,
_tekstury), dzungla_trojkaty.json, dzungla_<klasa>_plansza.jpg, dzungla_wdrozenie.json (GLB, chwyt: zaczep, pos, rot,
rodzaj chwytu i rodzaj broni).

Wdrożenie (robi agent wdrażający): bronie_setow.gladkie() i ekwipunek_json() czytają BG.BRONIE / BG.AKTORZY /
BG.korekta — wpisy Dżungli dokłada `zarejestruj()` (np. dwie linie na końcu bronie_gladkie.py:
`from swiat.postacie.bronie_gladkie_dzungla import zarejestruj` i `zarejestruj()`), potem kroki 4. z „JAK DODAĆ NOWĄ
BROŃ” w bronie_gladkie.py dla krainy dzungla (bronie_dzungli.py --ekwipunek …).
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402

WYNIK = BG.WYNIK
SKRYPT = os.path.join(TU, "bronie_gladkie_dzungla_blender.py")
OBRYS = BG.OBRYS_PX
_r = BG._r


# =========================================================================== pomocniki części
def rzedy(alfa, y0, y1, okno_x=None, obrys=OBRYS):
    """Krawędzie przedmiotu wiersz po wierszu z sylwetki (alfa): (ys, L, R), krawędź = środek czarnego konturu
    (sylwetka zwężona o połowę grubości konturu); w oknie x — najdłuższy ciągły odcinek."""
    import numpy as np
    ys, L, R = [], [], []
    for y in range(int(y0), int(y1) + 1):
        xs = np.nonzero(alfa[y])[0]
        if okno_x is not None:
            xs = xs[(xs >= okno_x[0]) & (xs <= okno_x[1])]
        if len(xs) < 3:
            continue
        odc = max(np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1), key=len)
        ys.append(y)
        L.append(float(odc.min()) + obrys)
        R.append(float(odc.max()) - obrys)
    return np.array(ys, float), np.array(L), np.array(R)


def torus(nazwa, srodek, R, r, ton, rot=(0, 0, 0), segm=14, segm_p=8, **kw):
    """Pierścień (oś obrotu = Y części przed obrotem `rot`)."""
    prof = [[_r(R + r * math.cos(2 * math.pi * k / segm_p - math.pi / 2)),
             _r(r * math.sin(2 * math.pi * k / segm_p - math.pi / 2))] for k in range(segm_p + 1)]
    d = {"typ": "obrot", "nazwa": nazwa, "profil": prof, "srodek": [_r(v) for v in srodek], "rot": tuple(rot),
         "segm": segm, "ton": ton}
    d.update(kw)
    return d


def kula(nazwa, srodek, r, ton, rot=(0, 0, 0), segm=12, n_prof=7, **kw):
    """Elipsoida (r = promień albo (rx, ry, rz)) jako bryła obrotowa."""
    rx, ry, rz = (r, r, r) if isinstance(r, (int, float)) else r
    prof = [[_r(math.sin(math.pi * k / (n_prof - 1))), _r(-math.cos(math.pi * k / (n_prof - 1)))]
            for k in range(n_prof)]
    d = {"typ": "obrot", "nazwa": nazwa, "profil": prof, "srodek": [_r(v) for v in srodek], "rot": tuple(rot),
         "skala": (rx, ry, rz), "segm": segm, "ton": ton}
    d.update(kw)
    return d


def pret(nazwa, punkty, r, ton, segm=8, konce=("kopula", "kopula"), **kw):
    """Cienki pręt (sznurek, cięciwa, drut) wzdłuż łamanej."""
    d = {"typ": "loft", "nazwa": nazwa, "punkty": [[_r(v) for v in p] for p in punkty], "a": r, "b": r, "n": 2.0,
         "segm": segm, "szer": (0, 0, 1), "konce": list(konce), "ton": ton}
    d.update(kw)
    return d


def os_maski(m):
    """PCA plamy maski: (środek (x, y), oś główna (jednostkowa), oś poprzeczna)."""
    import numpy as np
    ys, xs = np.nonzero(m)
    P = np.stack([xs, ys], 1).astype(float)
    c = P.mean(0)
    _w, v = np.linalg.eigh(np.cov((P - c).T))
    return c, v[:, 1], v[:, 0]


def plyta_z_maski(m, S, nazwa, ton, grubosc, krok=8.0, poszerz=OBRYS - 1, z=0.0, n=3.0, konce=("kopula", "kopula"),
                  os_=None, wygl=3, min_pol=2.0, **kw):
    """Płaska część (metka, mapa, pióro, liść) z plamy maski: oś główna z PCA (albo `os_` = (c, u, v)), w przekrojach
    co `krok` px szerokość i środek plamy, grubość `grubosc` (studa, połowa). Płyta leży w płaszczyźnie ikony (XY),
    grubość w Z. Zwraca część loft."""
    import numpy as np
    c, u, v = os_ if os_ is not None else os_maski(m)
    ys, xs = np.nonzero(m)
    P = np.stack([xs, ys], 1).astype(float) - c
    tu, tv = P @ u, P @ v
    t0, t1 = tu.min(), tu.max()
    nb = max(3, int((t1 - t0) / krok) + 1)
    pkt, pol = [], []
    for i in range(nb + 1):
        tc = t0 + (t1 - t0) * i / nb
        sel = np.abs(tu - tc) <= krok * 0.6
        if sel.sum() < 2:
            continue
        lo, hi = tv[sel].min() - poszerz, tv[sel].max() + poszerz
        pkt.append(c + u * tc + v * (lo + hi) / 2.0)
        pol.append(max(min_pol, (hi - lo) / 2.0))
    pol = BG.wygladz(pol, wygl)
    punkty = [[_r(S.x(p[0])), _r(S.y(p[1])), _r(z)] for p in pkt]
    d = {"typ": "loft", "nazwa": nazwa, "punkty": punkty, "a": grubosc, "b": [_r(S.d(w)) for w in pol], "n": n,
         "segm": 12, "szer": (0, 0, 1), "konce": list(konce), "kopula": 0.9, "ton": ton}
    d.update(kw)
    return d


def lisc_z_maski(m, S, nazwa, ton, grubosc, poszerz=OBRYS - 1, z=(0.0, 0.0), krok=7.0, obrot_y=None,
                 min_pol=1.5, nasada=None, **kw):
    """Liść / pióro / pasek z plamy maski: oś główna z PCA plamy (otwory po żyłkach wypełnione), w przekrojach co
    `krok` px środek i szerokość plamy (+ poszerz — kontur), od nasady (koniec bliżej `nasada` px; domyślnie dolny)
    do ostrego czubka. Leży w XY, z = (z u nasady, z u czubka) — wywinięcie z płaszczyzny ikony; obrot_y = (kąt °,
    x osi w px) — obrót wokół pionowej osi przez x (liście korony dookoła)."""
    import cv2
    import numpy as np
    m = m.astype(np.uint8)
    kont, _h = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros_like(m)
    cv2.drawContours(m, kont, -1, 1, thickness=-1)
    m = m.astype(bool)
    c, u, v = os_maski(m)
    ys, xs = np.nonzero(m)
    P = np.stack([xs, ys], 1).astype(float) - c
    tu, tv = P @ u, P @ v
    t0, t1 = float(tu.min()), float(tu.max())
    kon0, kon1 = c + u * t0, c + u * t1
    ref = np.asarray(nasada, float) if nasada is not None else np.array([c[0], c[1] + 1e4])
    if np.linalg.norm(kon1 - ref) < np.linalg.norm(kon0 - ref):
        u, tu, t0, t1 = -u, -tu, -t1, -t0
    nb = max(4, int((t1 - t0) / krok) + 1)
    pkt, pol = [], []
    for i in range(nb + 1):
        tc = t0 + (t1 - t0) * i / nb
        sel = np.abs(tu - tc) <= max(2.0, krok * 0.55)
        if sel.sum() < 2:
            continue
        lo, hi = tv[sel].min() - poszerz, tv[sel].max() + poszerz
        pkt.append(c + u * tc + v * (lo + hi) / 2.0)
        pol.append(max(min_pol, (hi - lo) / 2.0))
    pol = list(BG.wygladz(pol, 3))
    pol[-1] = min_pol
    pkt[-1] = c + u * (t1 + poszerz * 0.8) + v * float(np.dot(pkt[-1] - c, v))
    n = len(pkt)
    wyn = []
    for i, p in enumerate(pkt):
        f = i / (n - 1.0)
        x, y, zz = S.x(p[0]), S.y(p[1]), z[0] + (z[1] - z[0]) * f
        if obrot_y is not None:
            k, x0 = math.radians(obrot_y[0]), S.x(obrot_y[1])
            dx = x - x0
            x, zz = x0 + dx * math.cos(k) + zz * math.sin(k), -dx * math.sin(k) + zz * math.cos(k)
        wyn.append([_r(x), _r(y), _r(zz)])
    szer = (0, 0, 1)
    if obrot_y is not None:
        k = math.radians(obrot_y[0])
        szer = (_r(math.sin(k)), 0.0, _r(math.cos(k)))
    dd = {"typ": "loft", "nazwa": nazwa, "punkty": wyn, "a": grubosc, "b": [_r(S.d(w)) for w in pol],
          "n": 2.0, "segm": 10, "szer": szer, "konce": ["kopula", "kopula"], "kopula": 0.8, "ton": ton}
    dd.update(kw)
    return dd


def profil_obrotowy(m, cx, y0, y1, S, krok=6, poszerz=OBRYS - 1, wygl=5):
    """Profil bryły obrotowej z plamy maski (r, y) od dołu (oś) do góry (oś), r = max odległość od osi cx w wierszu."""
    import numpy as np
    ys, rs = [], []
    for y in range(int(y1), int(y0) - 1, -1):
        xs = np.nonzero(m[y])[0]
        if len(xs) < 2:
            continue
        ys.append(y)
        rs.append(max(cx - xs.min(), xs.max() - cx) + poszerz)
    rs = BG.wygladz(np.array(rs, float), wygl)
    prof = [[0.0, _r(S.y(ys[0] + 2))]]
    for i in list(range(0, len(ys), krok)) + [len(ys) - 1]:
        prof.append([_r(S.d(rs[i])), _r(S.y(ys[i]))])
    prof.append([0.0, _r(S.y(ys[-1] - 2))])
    return prof


def kolory(im, m, q=(20, 50, 85)):
    """Tony z fragmentu ikony: mediana koloru pikseli o jasności z percentyli q (ciemny, średni, jasny)."""
    import numpy as np
    _H, _S, V = BG.hsv(im)
    px, v = im[m][:, :3], V[m]
    wyn = []
    for k in q:
        sel = px[np.abs(v - np.percentile(v, k)) < 0.03]
        wyn.append("%02X%02X%02X" % tuple(int(x) for x in np.median(sel if len(sel) else px, 0)))
    return wyn


def klinga(S, ys, L, R, nazwa, ton, b, klin=(1.0, 1.0), krok=6, n=2.4, tony=None, y_dol=None, konce=("plaski", "kopula"),
           segm=24, **kw):
    """Głownia z krawędzi wiersz po wierszu (ys rosnące od czubka): loft „klin” od dołu (y_dol) do czubka, połowa
    grubości b (liczba albo funkcja t: 0 przy jelcu → 1 przy czubku)."""
    idx = list(range(len(ys) - 1, -1, -krok))
    if idx[-1] != 0:
        idx.append(0)
    pkt, a, bb = [], [], []
    if y_dol is not None:
        pkt.append(S.p((L[-1] + R[-1]) / 2.0, y_dol))
        a.append(_r(S.d((R[-1] - L[-1]) / 2.0)))
        bb.append(_r(b(0.0) if callable(b) else b))
    dl = float(ys[-1] - ys[0]) or 1.0
    for i in idx:
        t = (ys[-1] - ys[i]) / dl
        pkt.append(S.p((L[i] + R[i]) / 2.0, ys[i]))
        a.append(_r(max(0.01, S.d((R[i] - L[i]) / 2.0))))
        bb.append(_r(b(t) if callable(b) else b))
    d = {"typ": "klin", "nazwa": nazwa, "punkty": pkt, "a": a, "b": bb, "n": n, "segm": segm, "szer": (1, 0, 0),
         "klin": list(klin), "konce": list(konce), "kopula": 0.8, "ton": ton, "tony": tony or []}
    d.update(kw)
    return d


def kat_ikony(klucz, czubek=(1.0, -1.0)):
    """Kąt (stopnie), o który ikona() obraca ikonę z UI przy prostowaniu — ujęcie „przód” obraca model o −kąt, więc
    stoi dokładnie jak na ikonie."""
    import numpy as np
    from PIL import Image
    im = np.array(Image.open(os.path.join(BG.FOLDER_IKON, klucz + ".png")).convert("RGBA"))
    ys, xs = np.nonzero(im[..., 3] > 128)
    P = np.stack([xs, ys], 1).astype(float)
    _w, v = np.linalg.eigh(np.cov((P - P.mean(0)).T))
    ax = v[:, 1]
    if np.dot(ax, czubek) < 0:
        ax = -ax
    return float(np.degrees(np.arctan2(ax[1], ax[0])) + 90)


def ujecia_miecza(klucz):
    k = kat_ikony(klucz)
    return [{"nazwa": "przod", "obrot": (0, 0, -k), "kamera": (0.0, 0.3, 1.0)},
            {"nazwa": "bok", "obrot": (0, 75, -k), "kamera": (0.0, 0.3, 1.0)},
            {"nazwa": "trzy_czwarte", "obrot": (-35, -35, -k + 5), "kamera": (0.0, 0.1, 1.0)}]


# =========================================================================== WOJOWNIK 1: Maczeta Turysty
def maczeta_turysty():
    """Szeroka jednosieczna maczeta: grzbiet prosty z lewej (gruby), ostrze z prawej (cienkie, jasny pas szlifu,
    nacięcia z ikony), czubek zaokrąglony w górę-lewo. Rękojeść z owijką sznurka, kołnierz z węzłem, zakrzywiona
    głowica z kółkiem na klucze; łańcuszek z kwiatkiem (5 płatków tęczy), papierowa metka na sznurku z lewej."""
    import numpy as np
    im = BG.ikona("Bron_Dzungla1_Wojownik")
    alfa = im[..., 3] > 128
    y_cz = int(np.nonzero(alfa[:, 335:].any(1))[0].min())
    y_gl, y_ost = 462, 600                                         # rękojeść (część prosta) i jej dół
    s = 0.64 / float(y_ost - y_gl)
    yg = (y_gl + y_ost) / 2.0
    ys_h, L_h, R_h = rzedy(alfa, y_gl + 40, y_ost - 40, okno_x=(340, 412))
    S = BG.Skala(s, float(np.median((L_h + R_h) / 2.0)), yg)
    # ---------------- głownia: krawędzie z sylwetki (bez metki z lewej), lekkie wygładzenie — nacięcia zostają
    ys, L, R = rzedy(alfa, y_cz + 2, y_gl + 4, okno_x=(335, 470))
    L, R = BG.wygladz(L, 5), BG.wygladz(R, 3)
    czesci = [klinga(S, ys, L, R, "glownia", "stal", b=lambda t: 0.05 - 0.012 * t, klin=(1.0, 0.2), krok=5, n=2.6,
                     y_dol=y_gl + 14, tony=[{"ton": "stal_jasna", "u": [0.5, 1.01]},
                                            {"ton": "stal_cien", "u": [-1.01, -0.86]}], waga_budzetu=1.2)]
    # ---------------- kołnierz (węzeł owijki u góry rękojeści) i rękojeść z owijką
    xk = (351 + 419) / 2.0
    czesci.append({"typ": "loft", "nazwa": "kolnierz", "punkty": [S.p(xk - 2, y_gl - 2), S.p(xk, y_gl + 16),
                                                                    S.p(xk - 3, y_gl + 34)],
                   "a": [_r(S.d(28)), _r(S.d(32)), _r(S.d(27))], "b": [_r(S.d(25)), _r(S.d(27)), _r(S.d(24))],
                   "n": 2.0, "segm": 18, "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "kopula": 0.5,
                   "ton": "skora_jasna", "tony": [{"ton": "sznurek", "t": [0.42, 0.62]}]})
    yh, Lh, Rh = rzedy(alfa, y_gl + 30, 604, okno_x=(340, 408))
    Lh, Rh = BG.wygladz(Lh, 9), BG.wygladz(Rh, 9)
    pr, ar = [], []
    for i in range(0, len(yh), 10):
        pr.append(S.p((Lh[i] + Rh[i]) / 2.0, yh[i]))
        ar.append(_r(S.d((Rh[i] - Lh[i]) / 2.0)))
    # głowica: zakręt w prawo (jak na ikonie)
    pr += [S.p(386, 604), S.p(396, 613), S.p(406, 617)]
    ar += [_r(S.d(25)), _r(S.d(23)), _r(S.d(19))]
    czesci.append({"typ": "klin", "nazwa": "rekojesc", "punkty": pr, "a": ar, "b": [_r(v * 0.86) for v in ar],
                   "n": 2.0, "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 0.7,
                   "ton": "skora", "tony": [{"ton": "skora_ciemna", "spirala": [0.0, 0.82, 3.2, 0.16]},
                                            {"ton": "skora_ciemna", "t": [0.86, 1.0]}]})
    # ---------------- kółko na klucze przez głowicę, łańcuszek, kwiatek
    czesci.append(torus("kolko", S.p(396, 616, 0.0), S.d(17), S.d(4.2), "metal", rot=(90, 0, 20), segm=16))
    for k, (x, y) in enumerate(((417, 626), (430, 619), (441, 608), (449, 594), (454, 579))):
        czesci.append(torus("ogniwo %d" % k, S.p(x, y), S.d(8.5), S.d(2.8), "metal",
                            rot=(90, 0, 25 - 22 * k) if k % 2 == 0 else (0, 0, 115 - 22 * k), segm=10, segm_p=6))
    kw = S.p(462, 552, 0.0)
    for k, (kat, ton, dl) in enumerate(((95, "platek_z", 30), (25, "platek_zi", 32), (-25, "platek_n", 32),
                                         (-85, "platek_f", 28), (165, "platek_o", 18))):
        rk = math.radians(kat)
        c = [kw[0] + S.d(dl * 0.55) * math.cos(rk), kw[1] + S.d(dl * 0.55) * math.sin(rk), kw[2] + 0.01]
        czesci.append(kula("platek %d" % k, c, (S.d(dl * 0.55), S.d(dl * 0.3), S.d(5)), ton, rot=(0, 0, kat),
                           segm=10, n_prof=6, bez_decymacji=True))
    czesci.append(kula("srodek kwiatka", [kw[0] - S.d(6), kw[1] - S.d(4), kw[2] + 0.025], S.d(9), "platek_o",
                       segm=10, n_prof=6, bez_decymacji=True))
    # ---------------- metka: płyta z maski (beż), oczko, sznurek do kołnierza
    metka = BG.najwieksza(BG.maska(im, h=(18, 50), s=(0.08, 0.5), v=(0.78, 1.0), okno=(195, 395, 345, 515), domknij=3))
    czesci.append(plyta_z_maski(metka, S, "metka", "papier", 0.012, krok=10, poszerz=OBRYS, n=4.0,
                                konce=("plaski", "plaski"), tony=[{"ton": "papier_cien", "fala": [0.15, 9, -2.0],
                                                                  "ny": [-1.0, -0.4]}]))
    czesci.append(torus("oczko", S.p(300, 470, 0.0), S.d(7), S.d(2.6), "papier_cien", rot=(90, 0, 0), segm=10,
                        segm_p=6))
    czesci.append(pret("sznurek metki", [S.p(306, 468, 0.01), S.p(330, 470, 0.02), S.p(352, 474, 0.03)], 0.007,
                       "sznurek_ciemny"))
    czesci.append(pret("sznurek metki 2", [S.p(306, 473, 0.01), S.p(330, 488, 0.02), S.p(353, 496, 0.03)], 0.007,
                       "sznurek_ciemny"))
    paleta = {"stal": "A9B2C4", "stal_jasna": "DCE3EE", "stal_cien": "7E879A",
              "skora": "9A6A3E", "skora_ciemna": "5E3B22", "skora_jasna": "B98856", "sznurek": "E4C9C4",
              "metal": "C9CFD8", "papier": "F7DDB4", "papier_cien": "D9B98C", "sznurek_ciemny": "4A3A30",
              "platek_z": "F5D13A", "platek_zi": "2FB067", "platek_n": "3D78E0", "platek_f": "B23BD0",
              "platek_o": "F08A2E"}
    return {"id": "dzungla_maczeta_turysty", "klucz": "Bron_Dzungla1_Wojownik", "paleta": paleta, "budzet": 3500,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s,
            "ujecia": ujecia_miecza("Bron_Dzungla1_Wojownik")}


# =========================================================================== WOJOWNIK 2: Ananasowy Miecz
def ananasowy_miecz():
    """Prosta obosieczna głownia z grzbietem pośrodku (przekrój romb: lewa połowa jasna, prawa ciemniejsza jak na
    ikonie, nacięcia przy nasadzie), korona liści ananasa jako jelec (liście z plam ikony + dwa w przód i w tył,
    żeby korona była pełna z boku), owoc ananasa jako rękojeść-głowica (profil obrotowy z ikony, skośna kratka),
    małe liście u dołu. Chwyt: pięść w środku owocu."""
    import numpy as np
    im = BG.ikona("Bron_Dzungla2_Wojownik")
    alfa = im[..., 3] > 128
    y_cz = int(np.nonzero(alfa.any(1))[0].min())
    owoc = BG.najwieksza(BG.maska(im, h=(15, 60), s=(0.35, 1.0), v=(0.15, 1.0), okno=(295, 470, 465, 625), domknij=4))
    ys_o, xs_o = np.nonzero(owoc)
    cx, yo0, yo1 = (xs_o.min() + xs_o.max()) / 2.0, ys_o.min(), ys_o.max()
    s = 0.44 / float(xs_o.max() - xs_o.min() + 2 * OBRYS)
    yg = (yo0 + yo1) / 2.0 + 6
    S = BG.Skala(s, cx, yg)
    # ---------------- głownia: krawędzie z sylwetki nad liśćmi, niżej prosto aż do owocu
    ys, L, R = rzedy(alfa, y_cz + 2, 378, okno_x=(315, 445))
    L, R = BG.wygladz(L, 3), BG.wygladz(R, 3)
    czesci = [klinga(S, ys, L, R, "glownia", "stal", b=lambda t: 0.055 - 0.02 * t, klin=(1.0, 1.0), krok=6, n=1.45,
                     y_dol=yo0 + 20, konce=("plaski", "szpic"),
                     tony=[{"ton": "stal_jasna", "u": [-1.01, -0.02]}, {"ton": "stal_cien", "u": [0.02, 1.01]},
                           {"ton": "stal", "u": [0.86, 1.01]}], waga_budzetu=0.8)]
    # ---------------- liście korony (plamy zielone nad owocem) i u dołu
    ziel = BG.maska(im, h=(70, 160), s=(0.3, 1.0), v=(0.2, 1.0))
    lz = kolory(im, ziel)
    korona = [b for b in BG.plamy(ziel, 150) if b[1] < yo0 + 15]
    dol = [b for b in BG.plamy(ziel, 150) if b[1] > yo1 - 20]
    import cv2
    n, lab = cv2.connectedComponents(ziel.astype(np.uint8), connectivity=8)
    def maska_plamy(b):
        x0, y0, w, h = b[3]
        sub = lab[y0:y0 + h, x0:x0 + w]
        vals, cnt = np.unique(sub[sub > 0], return_counts=True)
        k = vals[np.argmax(cnt)]
        return lab == k
    nasada_k = np.array([cx, yo0 + 12.0])
    for j, b in enumerate(sorted(korona, key=lambda t: t[0])):
        bok = (b[0] - cx) / 80.0                                 # −1 lewy … +1 prawy
        zz = (0.03 * (-1) ** j, 0.03 * (-1) ** j + 0.06 * abs(bok))
        d = lisc_z_maski(maska_plamy(b), S, "lisc %d" % j, "lisc", 0.016, z=zz, nasada=nasada_k,
                         tony=[{"ton": "lisc_ciemny", "kat": [180, 360]}, {"ton": "lisc_jasny", "kat": [60, 120]}])
        if d:
            czesci.append(d)
        if 1 <= abs(bok) * 2 <= 2 and b[2] > 900:                # duże liście boczne: kopia w przód / w tył
            d2 = lisc_z_maski(maska_plamy(b), S, "lisc %d przod" % j, "lisc", 0.016, z=zz, nasada=nasada_k,
                              obrot_y=(90 if bok < 0 else -90, cx),
                              tony=[{"ton": "lisc_ciemny", "kat": [180, 360]}])
            if d2:
                czesci.append(d2)
    nasada_d = np.array([cx, yo1 - 10.0])
    for j, b in enumerate(dol):
        d = lisc_z_maski(maska_plamy(b), S, "listek %d" % j, "lisc", 0.013, z=(0.0, 0.04 * (-1) ** j),
                         nasada=nasada_d, tony=[{"ton": "lisc_ciemny", "kat": [180, 360]}])
        if d:
            czesci.append(d)
    # ---------------- owoc: profil obrotowy z plamy, skośna kratka łusek
    prof = profil_obrotowy(owoc, cx, yo0 - 2, yo1 + 2, S, krok=4)
    an = kolory(im, BG.maska(im, h=(20, 55), s=(0.5, 1), v=(0.5, 1), okno=(300, 470, 450, 620)))
    czesci.append({"typ": "ananas", "nazwa": "owoc", "profil": prof, "srodek": [0.0, 0.0, 0.0], "n": 9, "m": 3,
                   "pas": 0.09, "skala": (1.0, 1.0, 0.95), "ton": "ananas", "ton_kratki": "kratka",
                   "bez_decymacji": True, "tony": [{"ton": "ananas_ciemny", "ny": [-1.0, -0.45]},
                                                   {"ton": "ananas_jasny", "n": [-0.5, 0.55, 0.65, 0.55]}]})
    # stal przyciemniona względem ikony (render rozjaśnia gładki metal)
    paleta = {"stal": "868BA6", "stal_jasna": "D9DDEA", "stal_cien": "62677F", "lisc": lz[1], "lisc_ciemny": lz[0],
              "lisc_jasny": lz[2], "ananas": an[1], "ananas_ciemny": an[0], "ananas_jasny": an[2], "kratka": "6A3410"}
    return {"id": "dzungla_ananasowy_miecz", "klucz": "Bron_Dzungla2_Wojownik", "paleta": paleta, "budzet": 4000,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s,
            "ujecia": ujecia_miecza("Bron_Dzungla2_Wojownik")}


# =========================================================================== RODZINA: miecz, szabla, maczeta
class SkalaRek(BG.Skala):
    """Skala z rękojeścią wydłużoną k razy (wiersze yr0…yr1 ikony), gdy na ikonie jest krótsza niż pięść kota;
    reszta broni przesunięta. Szerokości (d) bez zmian. Chwyt (0, 0, 0) w połowie rękojeści."""

    def __init__(self, s, gx, yr0, yr1, k=1.0):
        self.yr0, self.yr1, self.k = float(yr0), float(yr1), float(k)
        super().__init__(s, gx, (yr0 + yr1) / 2.0)

    def _f(self, y):
        y = float(y)
        if y <= self.yr0:
            return y
        if y <= self.yr1:
            return self.yr0 + (y - self.yr0) * self.k
        return self.yr0 + (self.yr1 - self.yr0) * self.k + (y - self.yr1)

    def y(self, y):
        return (self._f(self.gy) - self._f(y)) * self.s


def miecz_rodzina(klucz, rek, glownia, dl_rek=0.6, k_rek=1.0):
    """Wspólna baza miecza / szabli / maczety z ikony: wyprostowana ikona, skala z rękojeści (widoczna rękojeść =
    dl_rek studa po wydłużeniu k_rek), głownia „klin” z krawędzi sylwetki, rękojeść z owijką skośną.
    rek: {y: (od, do) wiersze rękojeści, okno: (x0, x1), y_loft: (od, do) — zasięg bryły, tony, ton, spl: 0.9}
    glownia: {y: (od, do), okno, b, klin, n, tony, ton, y_dol, wygl: (L, R), krok, konce}
    Zwraca (im, alfa, S, części) — ozdoby z ikony dokłada funkcja broni."""
    import numpy as np
    im = BG.ikona(klucz)
    alfa = im[..., 3] > 128
    y0, y1 = rek["y"]
    yh, Lh, Rh = rzedy(alfa, y0, y1, okno_x=rek["okno"])
    Lh, Rh = BG.wygladz(Lh, 9), BG.wygladz(Rh, 9)
    s = dl_rek / (float(y1 - y0) * k_rek)
    S = SkalaRek(s, float(np.median((Lh + Rh) / 2.0)), y0, y1, k_rek)
    g = glownia
    ys, L, R = rzedy(alfa, g["y"][0], g["y"][1], okno_x=g["okno"])
    wl, wr = g.get("wygl", (5, 3))
    L, R = BG.wygladz(L, wl), BG.wygladz(R, wr)
    czesci = [klinga(S, ys, L, R, "glownia", g.get("ton", "stal"), b=g["b"], klin=g.get("klin", (1.0, 1.0)),
                     krok=g.get("krok", 6), n=g.get("n", 2.4), y_dol=g.get("y_dol"), tony=g.get("tony"),
                     konce=g.get("konce", ("plaski", "kopula")), waga_budzetu=g.get("waga", 1.0))]
    ya, yb = rek.get("y_loft", (y0, y1))
    pr, ar = [S.p(float(np.interp(ya, yh, (Lh + Rh) / 2.0)), ya)], [_r(S.d(float(np.interp(ya, yh, (Rh - Lh) / 2.0))))]
    for i in range(0, len(yh), 8):
        pr.append(S.p((Lh[i] + Rh[i]) / 2.0, yh[i]))
        ar.append(_r(S.d((Rh[i] - Lh[i]) / 2.0)))
    pr.append(S.p(float(np.interp(yb, yh, (Lh + Rh) / 2.0)), yb))
    ar.append(_r(S.d(float(np.interp(yb, yh, (Rh - Lh) / 2.0)))))
    czesci.append({"typ": "klin", "nazwa": "rekojesc", "punkty": pr, "a": ar, "b": [_r(v * rek.get("spl", 0.88)) for v in ar],
                   "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": rek.get("ton", "skora"),
                   "tony": rek.get("tony", [{"ton": "skora_ciemna", "spirala": [0.0, 1.0, 3.0, 0.18]}])})
    return im, alfa, S, czesci


def promien(nazwa, baza, czubek, S, szer_px, grub, ton, z=0.0, **kw):
    """Kolec / promień słońca: od nasady (px) do ostrego czubka (px), przekrój spłaszczony."""
    pk = [S.p(baza[0], baza[1], z), S.p(baza[0] * 0.55 + czubek[0] * 0.45, baza[1] * 0.55 + czubek[1] * 0.45, z),
          S.p(czubek[0], czubek[1], z)]
    d = {"typ": "loft", "nazwa": nazwa, "punkty": pk, "a": [_r(S.d(szer_px)), _r(S.d(szer_px * 0.55)), 0.008],
         "b": [grub, grub * 0.7, 0.006], "n": 2.0, "segm": 10, "szer": None, "konce": ["plaski", "kopula"],
         "kopula": 0.5, "ton": ton}
    dx, dy = czubek[0] - baza[0], czubek[1] - baza[1]
    d["szer"] = (_r(dy), _r(dx), 0.0)                        # w płaszczyźnie ikony, w poprzek promienia
    d.update(kw)
    return d


# =========================================================================== WOJOWNIK 3: Pierzasta Szabla
def pierzasta_szabla():
    """Zakrzywiona jednosieczna szabla (grzbiet z lewej z fałszywym ostrzem, ostrze z prawej z jasnym szlifem),
    chwyt z owijką, złoty kabłąk „D” od zawijasa nad nasadą do dołu rękojeści, niebieski sznurek z pętlą od głowicy
    do złotego koralika i trzy tęczowe pióra (czerwień → pomarańcz → żółć → zieleń → błękit)."""
    im, alfa, S, czesci = miecz_rodzina(
        "Bron_Dzungla3_Wojownik", dl_rek=0.56,
        rek={"y": (448, 538), "okno": (285, 345), "y_loft": (418, 560)},
        glownia={"y": (58, 404), "okno": (300, 440), "b": lambda t: 0.045 - 0.012 * t, "klin": (1.0, 0.22),
                 "n": 2.6, "y_dol": 428, "wygl": (5, 3), "krok": 5, "waga": 1.2,
                 "tony": [{"ton": "stal_jasna", "u": [0.5, 1.01]}, {"ton": "stal_cien", "u": [-1.01, -0.86]}]})
    # kabłąk „D”: rurka po linii z ikony (zawijas u góry z lewej → nad nasadą → prawy łuk → dół rękojeści → zawijas)
    luk = [(292, 398), (284, 410), (292, 420), (312, 420), (338, 426), (362, 440), (380, 462), (389, 490), (385, 518),
           (370, 540), (345, 552), (318, 555), (300, 556), (290, 566), (294, 580), (306, 582), (310, 572)]
    pk = BG.chaikin([S.p(x, y, 0.0) for x, y in luk], 2)
    czesci.append({"typ": "loft", "nazwa": "kablak", "punkty": [[_r(v) for v in p] for p in pk],
                   "a": [_r(S.d(9) * (0.75 if i < 6 or i > len(pk) - 8 else 1.0)) for i in range(len(pk))],
                   "b": _r(S.d(8)), "n": 2.0, "segm": 12, "szer": (0, 0, 1), "konce": ["kopula", "kopula"],
                   "ton": "zloto", "tony": [{"ton": "zloto_jasne", "kat": [70, 130]}, {"ton": "zloto_ciemne", "ny": [-1, -0.6]}]})
    # sznurek od głowicy do koralika i chwost trzech tęczowych piór. Na ikonie pióra sterczą w bok-w górę na 1,2 studa
    # od rękojeści (kompozycja ikony) — przy trzymaniu wchodziły w głowę kota; tu wiszą krócej, w dół-w prawo od głowicy
    sz = BG.chaikin([S.p(x, y, z) for x, y, z in ((304, 586, 0.0), (314, 602, 0.01), (336, 610, 0.02), (356, 606, 0.02))], 2)
    czesci.append(pret("sznurek", sz, 0.014, "sznur", segm=8))
    bx, by = 362, 604
    czesci.append(kula("koralik", S.p(bx, by, 0.02), S.d(9), "zloto_jasne", segm=12, n_prof=7))
    tecza = [{"ton": "pioro_r", "t": [0.0, 0.28]}, {"ton": "pioro_o", "t": [0.28, 0.45]},
             {"ton": "pioro_z", "t": [0.45, 0.6]}, {"ton": "pioro_zi", "t": [0.6, 0.8]}, {"ton": "pioro_n", "t": [0.8, 1.0]},
             {"ton": "stosina", "kat": [85, 95]}, {"ton": "stosina", "kat": [265, 275]}]
    for k, (tip, szer, zz) in enumerate((((448, 650), 15, 0.03), ((430, 672), 14, -0.02), ((404, 682), 13, 0.05))):
        n = 7
        pk, b = [], []
        for i in range(n):
            f = i / (n - 1.0)
            x = bx + (tip[0] - bx) * f
            y = by + (tip[1] - by) * f
            ug = math.sin(math.pi * f) * 6
            dx, dy = tip[0] - bx, tip[1] - by
            dl = math.hypot(dx, dy)
            x, y = x - dy / dl * ug, y + dx / dl * ug
            pk.append(S.p(x, y, 0.02 + zz * f))
            b.append(_r(S.d(max(1.5, szer * (0.35 + 0.65 * math.sin(math.pi * min(1.0, f * 1.15))) if f < 0.97 else 1.5))))
        czesci.append({"typ": "loft", "nazwa": "pioro %d" % k, "punkty": pk, "a": 0.011, "b": b, "n": 2.0, "segm": 10,
                       "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "kopula": 0.8, "ton": "pioro_r", "tony": tecza})
    paleta = {"stal": "9CA2B8", "stal_jasna": "D3D8E6", "stal_cien": "707690", "skora": "8A5A36", "skora_ciemna": "4E3020",
              "zloto": "D79A45", "zloto_jasne": "F2C77A", "zloto_ciemne": "A26A2A", "sznur": "2E7FA8",
              "pioro_r": "E2403A", "pioro_o": "F08A2C", "pioro_z": "F4D03A", "pioro_zi": "6BBE45", "pioro_n": "3F7FE0",
              "stosina": "5A3A2A"}
    return {"id": "dzungla_pierzasta_szabla", "klucz": "Bron_Dzungla3_Wojownik", "paleta": paleta, "budzet": 3500,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": S.s,
            "ujecia": ujecia_miecza("Bron_Dzungla3_Wojownik")}


# =========================================================================== WOJOWNIK 4: Ostrze Słonecznego Kamienia
def ostrze_slonca():
    """Epicki złoty miecz: prosta obosieczna głownia z grzbietem (lewa połowa jasna, prawa ciemniejsza), szmaragdowy
    romb wprawiony u nasady, jelec-słońce (półtarcza z promieniami, wielki okrągły szmaragd w złotej oprawie),
    rękojeść z ciemną owijką, głowica-moneta ze szmaragdem. Poświata z ikony to efekt, nie geometria. Rękojeść na
    ikonie jest krótsza niż pięść kota — wydłużona 1,4 raza (reszta jak na ikonie)."""
    import numpy as np
    im, alfa, S, czesci = miecz_rodzina(
        "Bron_Dzungla4_Wojownik", dl_rek=0.46, k_rek=1.4,
        rek={"y": (530, 598), "okno": (345, 415), "y_loft": (512, 606),
             "tony": [{"ton": "skora_ciemna", "spirala": [0.0, 1.0, 2.5, 0.2]}]},
        glownia={"y": (108, 432), "okno": (320, 445), "b": lambda t: 0.06 - 0.022 * t, "n": 1.5, "y_dol": 470,
                 "wygl": (3, 3), "krok": 7, "ton": "zloto", "konce": ("plaski", "szpic"), "waga": 0.8,
                 "tony": [{"ton": "zloto_jasne", "u": [-1.01, -0.02]}, {"ton": "zloto_ciemne", "u": [0.02, 1.01]}]})
    # poprawka 3.12.2026 (Karol: „na ikonie to kryształ z fasetami”): głownia jak oszlifowany kryształ — przekrój
    # romb (n = 1, 8 ścian: grań środkowa i płaskie szlify), grubość łamana co ok. 40 px (załamania światła między
    # fasetami) i cztery pasy tonów w poprzek (jasna lewa krawędź, najjaśniejszy szlif przy grani, złoty, ciemny prawy)
    # z ukośnymi błyskami faset (jodełka ku czubkowi), bez decymacji, żeby szlify zostały ostre
    gl = czesci[0]
    gl.update({"n": 1.0, "segm": 8, "bez_decymacji": True})
    gl["b"] = [_r(v * (1.0 + 0.13 * (1.0 - abs(((i / 4.0) % 2.0) - 1.0) * 2.0))) for i, v in enumerate(gl["b"])]
    tony = [{"ton": "zloto_jasne", "u": [-1.01, -0.5]}, {"ton": "krysztal", "u": [-0.5, 0.0]},
            {"ton": "zloto", "u": [0.0, 0.5]}, {"ton": "zloto_ciemne", "u": [0.5, 1.01]}]
    for k in range(3):                                       # ukośne błyski faset: pas przesunięty w każdej kolumnie
        t0 = 0.1 + 0.3 * k
        for u0, u1, dt, ton in ((-1.01, -0.5, 0.0, "krysztal"), (-0.5, 0.0, 0.035, "blysk_zlota"),
                                (0.0, 0.5, 0.035, "zloto_jasne"), (0.5, 1.01, 0.0, "zloto")):
            tony.append({"ton": ton, "u": [u0, u1], "t": [t0 + dt * 1.6, t0 + dt * 1.6 + 0.06]})
    gl["tony"] = tony
    ziel = BG.maska(im, h=(90, 170), s=(0.3, 1.0), v=(0.25, 1.0))
    pl_z = BG.plamy(ziel, 300)
    romb = next(b for b in pl_z if b[1] < 440)
    oko = next(b for b in pl_z if 440 <= b[1] < 520)
    glow = next(b for b in pl_z if b[1] >= 580)
    # szmaragdowy romb u nasady głowni: przekroje wiersz po wierszu z plamy (+ złota oprawa)
    rm = BG.maska(im, h=(90, 170), s=(0.3, 1.0), v=(0.25, 1.0), okno=tuple(np.r_[romb[3][:2], np.add(romb[3][:2], romb[3][2:])]))
    yr, Lr, Rr = rzedy(rm, romb[3][1], romb[3][1] + romb[3][3] - 1, obrys=-3)
    pk = [S.p((Lr[i] + Rr[i]) / 2.0, yr[i]) for i in range(0, len(yr), 4)]
    a = [_r(max(0.006, S.d((Rr[i] - Lr[i]) / 2.0))) for i in range(0, len(yr), 4)]
    czesci.append({"typ": "loft", "nazwa": "romb", "punkty": pk[::-1], "a": a[::-1], "b": 0.088, "n": 1.3, "segm": 12,
                   "szer": (1, 0, 0), "konce": ["szpic", "szpic"], "ton": "szmaragd",
                   "tony": [{"ton": "szmaragd_jasny", "kat": [90, 180]}, {"ton": "szmaragd_jasny", "kat": [270, 360]}],
                   "bez_decymacji": True})
    czesci.append({"typ": "loft", "nazwa": "oprawa rombu", "punkty": pk[::-1], "a": [_r(v + S.d(7)) for v in a[::-1]],
                   "b": 0.078, "n": 1.3, "segm": 12, "szer": (1, 0, 0), "konce": ["szpic", "szpic"], "ton": "zloto_jasne"})
    # jelec-słońce: półtarcza z maski złota w wierszach jelca (przekroje wzdłuż X), promienie, szmaragd w oprawie
    # półkole (środek i promień z maski złota nad belką) na płaskiej belce
    tar = BG.najwieksza(BG.maska(im, h=(25, 60), s=(0.4, 1.0), v=(0.5, 1.0), okno=(312, 436, 452, 522), domknij=3))
    ys_t, xs_t = np.nonzero(tar)
    xb0, xb1, yb1 = float(xs_t.min()), float(xs_t.max()), float(ys_t.max())
    yb0 = yb1 - 20
    R_t = (xb1 - xb0) / 2.0 * 0.86
    xc_t = (xb0 + xb1) / 2.0
    pk, bb = [], []
    for i in range(13):
        x = xc_t - R_t + 2 * R_t * i / 12.0
        top = yb0 - math.sqrt(max(0.0, R_t ** 2 - (x - xc_t) ** 2)) * 0.95
        pk.append(S.p(x, (top + yb0) / 2.0))
        bb.append(_r(max(S.d(4), S.d((yb0 - top) / 2.0 + 2))))
    czesci.append({"typ": "loft", "nazwa": "polkole slonca", "punkty": pk, "a": bb, "b": 0.07, "n": 2.2, "segm": 14,
                   "szer": (0, 1, 0), "konce": ["kopula", "kopula"], "kopula": 0.6, "ton": "zloto",
                   "tony": [{"ton": "zloto_jasne", "kat": [60, 120]}]})
    czesci.append({"typ": "loft", "nazwa": "belka jelca", "punkty": [S.p(xb0 + 6, yb0 + 10), S.p(xc_t, yb0 + 10),
                                                                       S.p(xb1 - 6, yb0 + 10)],
                   "a": _r(S.d(11)), "b": 0.08, "n": 2.6, "segm": 14, "szer": (0, 1, 0), "konce": ["kopula", "kopula"],
                   "kopula": 0.8, "ton": "zloto", "tony": [{"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}]})
    for k, (baza, czub, sz) in enumerate((((338, 490), (283, 489), 19), ((428, 490), (486, 488), 19),
                                         ((348, 462), (301, 428), 16), ((418, 462), (459, 429), 16),
                                         ((362, 450), (346, 416), 11), ((404, 450), (421, 417), 11))):
        czesci.append(promien("promien %d" % k, baza, czub, S, sz, 0.05, "zloto",
                              tony=[{"ton": "zloto_jasne", "kat": [0, 180]}]))
    ox, oy = oko[0], oko[1]
    r_oko = (oko[3][2] / 2.0 + 4) * 1.4                       # poprawka 3.12: szmaragd jak na ikonie (był za mały)
    czesci.append(torus("oprawa oka", S.p(ox, oy, 0.0), S.d(r_oko + 3), S.d(5.5), "zloto_jasne", rot=(90, 0, 0), segm=22))
    czesci.append(kula("oko slonca", S.p(ox, oy, 0.0), (S.d(r_oko), S.d(r_oko), 0.12), "szmaragd", segm=20, n_prof=9,
                       rot=(90, 0, 0), bez_decymacji=True,
                       tony=[{"ton": "szmaragd_ciemny", "ny": [-1.0, -0.3]}],
                       kropki=[{"kier": [-0.45, 0.6, 0.0], "r": 16, "ton": "blysk"}]))
    # głowica-moneta ze szmaragdem
    gx, gy = glow[0], glow[1]
    r_g = glow[3][2] / 2.0
    czesci.append(torus("glowica", S.p(gx, gy, 0.0), S.d(r_g + 11), S.d(10), "zloto", rot=(90, 0, 0), segm=20,
                        tony=[{"ton": "zloto_jasne", "ny": [0.4, 1.0]}, {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}]))
    czesci.append(kula("kamien glowicy", S.p(gx, gy, 0.0), (S.d(r_g + 3), S.d(r_g + 3), 0.07), "szmaragd", segm=14,
                       n_prof=7, rot=(90, 0, 0), bez_decymacji=True,
                       kropki=[{"kier": [-0.45, 0.6, 0.0], "r": 18, "ton": "blysk"}]))
    paleta = {"zloto": "E8A535", "zloto_jasne": "FFE27A", "zloto_ciemne": "C47E1E", "skora": "7A4A34",
              "skora_ciemna": "4A2C20", "szmaragd": "2FA55A", "szmaragd_jasny": "7FDB98", "szmaragd_ciemny": "1A6E3A",
              "blysk": "E8FFF0", "krysztal": "FFF1A8", "blysk_zlota": "FFFBE2"}
    return {"id": "dzungla_ostrze_slonca", "klucz": "Bron_Dzungla4_Wojownik", "paleta": paleta, "budzet": 3800,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": S.s,
            "ujecia": ujecia_miecza("Bron_Dzungla4_Wojownik")}


# =========================================================================== RODZINA: łuk
def do_luku(cz, xo=0.0):
    """Część loft zbudowana w układzie ikony (X = x ikony, płasko w XY) → układ łuku (Z = x ikony, płaszczyzna YZ),
    przesunięta o xo w X (+X — strona zewnętrzna, za łęczyskiem patrząc jak na ikonę)."""
    cz = dict(cz)
    cz["punkty"] = [[_r(p[2] + xo), p[1], p[0]] for p in cz["punkty"]]
    sx, sy, sz = cz.get("szer", (1, 0, 0))
    cz["szer"] = (sz, sy, sx)
    return cz


def luk_rodzina(klucz, maski, wys=1.9, r_min=0.036, grub=1.0, pomin=(), poszerz=OBRYS - 1, wygl=15, krok=12,
                tony=None, ton="drewno", cieciwa=("cieciwa", 0.013), r_mnoz=1.0, kropki=None, przerwa=2, segm=14,
                wygl_w=9, bez_decymacji=False):
    """Wspólna baza łuku z ikony: wyprostowana ikona (cięciwa pionowo z lewej), łęczysko = środek i szerokość plamy
    koloru (`maski`: [(h, s, v)]) wiersz po wierszu na prawo od cięciwy — bez dopasowania wielomianu, więc wygięcie
    jest takie jak na ikonie; wiersze zasłonięte ozdobami (`pomin`) z interpolacji. Płaszczyzna łuku YZ (Z = x ikony,
    cięciwa po −Z — ku łucznikowi), chwyt (0, 0, 0) na łęczysku w połowie wysokości. Cięciwa zaczepiona o końce
    łęczyska. Zwraca dict: im, alfa, S, B (px → punkt łuku), czesci, linia (ys, xs, ws px), xc, t_y, r_y."""
    import cv2
    import numpy as np
    im = BG.ikona(klucz)
    alfa = im[..., 3] > 128
    m = np.zeros(alfa.shape, bool)
    for h, s_, v in maski:
        m |= BG.maska(im, h=h, s=s_, v=v)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    ys_a = np.nonzero(alfa.any(1))[0]
    y0, y1 = int(ys_a.min()), int(ys_a.max())
    xc_l = []
    for y in range(int(y0 + (y1 - y0) * 0.3), int(y0 + (y1 - y0) * 0.7)):
        xs_ = np.nonzero(alfa[y])[0]
        odc = np.split(xs_, np.nonzero(np.diff(xs_) > 1)[0] + 1)[0]
        if len(odc) < 30:
            xc_l.append((odc.min() + odc.max()) / 2.0)
    xc = float(np.median(xc_l))
    ys, xs, ws = [], [], []
    for y in range(y0, y1 + 1):
        if any(a <= y <= b for a, b in pomin):
            continue
        kol = np.nonzero(m[y, int(xc) + 9:])[0] + int(xc) + 9
        if len(kol) < 4:
            continue
        odc = max(np.split(kol, np.nonzero(np.diff(kol) > przerwa)[0] + 1), key=lambda o: o.max() - o.min())
        ys.append(y)
        xs.append((odc.min() + odc.max()) / 2.0)
        ws.append(float(odc.max() - odc.min() + 1))
    pelne = np.arange(ys[0], ys[-1] + 1, dtype=float)
    xs = BG.wygladz(np.interp(pelne, ys, xs), wygl)
    ws = BG.wygladz(np.interp(pelne, ys, ws), wygl_w)
    ys = pelne
    y_mid = (ys[0] + ys[-1]) / 2.0
    s = wys / float(y1 - y0)
    S = BG.Skala(s, float(np.interp(y_mid, ys, xs)), y_mid)

    def B(x, y, xo=0.0):
        return [_r(xo), _r(S.y(y)), _r(S.x(x))]
    idx = list(range(0, len(ys), krok))
    if idx[-1] != len(ys) - 1:
        idx.append(len(ys) - 1)
    rr = [max(r_min, S.d(ws[i] / 2.0 + poszerz)) * r_mnoz for i in idx]
    dl = np.r_[0.0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]

    def t_y(y):
        return float(np.interp(y, ys, dl) / dl[-1])

    def r_y(y):
        return float(np.interp(y, [ys[i] for i in idx], rr))
    czesci = [{"typ": "klin", "nazwa": "leczysko", "punkty": [B(xs[i], ys[i]) for i in idx],
               "a": [_r(r * grub) for r in rr], "b": [_r(r) for r in rr], "n": 2.0, "segm": segm, "szer": (1, 0, 0),
               "konce": ["kopula", "kopula"], "ton": ton, "tony": tony or [], "kropki": kropki or [],
               "waga_budzetu": 1.0, "bez_decymacji": bez_decymacji}]
    ct, cr = cieciwa
    zc = S.x(xc)
    g, d = 6, len(ys) - 7
    czesci.append(pret("cieciwa", [B(xs[g], ys[g]), [0.0, _r(S.y(ys[0] + 16)), _r(zc)], [0.0, 0.0, _r(zc)],
                                   [0.0, _r(S.y(ys[-1] - 16)), _r(zc)], B(xs[d], ys[d])], cr, ct, segm=8))
    return {"im": im, "alfa": alfa, "S": S, "B": B, "czesci": czesci, "linia": (ys, xs, ws), "xc": xc, "t_y": t_y,
            "r_y": r_y, "maska": m}


def pierscien(L, y, ton, grubosc=0.25, powieksz=1.08, **kw):
    """Pierścień (węzeł bambusa, wiązanie, obrączka) wokół łęczyska w wierszu y ikony."""
    import numpy as np
    ys, xs, _ws = L["linia"]
    i = int(np.clip(np.searchsorted(ys, y), 2, len(ys) - 3))
    dz, dy = L["S"].x(xs[i + 2]) - L["S"].x(xs[i - 2]), L["S"].y(ys[i + 2]) - L["S"].y(ys[i - 2])
    kat = math.degrees(math.atan2(dz, dy))
    r = L["r_y"](y)
    return torus("pierscien %d" % int(y), L["B"](xs[i], ys[i]), r * powieksz, r * grubosc, ton, rot=(_r(kat, 2), 0, 0),
                 segm=12, segm_p=6, **kw)


def pasy_z_maski(L, m, prog=0.45, min_dl=4):
    """Odcinki łęczyska (y od, y do) w px, w których plama koloru `m` zajmuje ≥ prog szerokości łęczyska."""
    ys, xs, ws = L["linia"]
    flaga = []
    for y, x, w in zip(ys, xs, ws):
        x0, x1 = int(x - w / 2), int(x + w / 2) + 1
        flaga.append(m[int(y), x0:x1].mean() >= prog if x1 > x0 else False)
    wyn, start = [], None
    for y, f in zip(ys, flaga):
        if f and start is None:
            start = y
        if not f and start is not None:
            if y - start >= min_dl:
                wyn.append((start, y))
            start = None
    if start is not None:
        wyn.append((start, ys[-1]))
    return wyn


def ujecia_luku(klucz):
    k = kat_ikony(klucz)
    return [{"nazwa": "przod", "obrot": (_r(k, 1), 90, 0), "kamera": (0.0, 0.12, 1.0)},
            {"nazwa": "bok", "obrot": (0, 0, 0), "kamera": (0.0, 0.12, 1.0)},
            {"nazwa": "trzy_czwarte", "obrot": (_r(k * 0.6, 1), 50, 0), "kamera": (0.0, 0.1, 1.0)}]


# =========================================================================== ZWIADOWCA 1: Łuk z Mapą Skarbów
def luk_z_mapa():
    """Łęczysko z bambusa (linia i grubość z ikony, kolanka co kilka cm, wiązania sznurkiem na końcach), cięciwa,
    mapa skarbów (pergamin z plamy ikony, z brązowymi plamami lądu i czerwonym znakiem skarbu) przywiązana za
    łęczyskiem na majdanie owijką."""
    import numpy as np
    L = luk_rodzina("Bron_Dzungla1_Zwiadowca", [((40, 80), (0.2, 0.75), (0.45, 1.0))], pomin=[(282, 428)],
                    r_min=0.034, ton="bambus")
    S, B, im = L["S"], L["B"], L["im"]
    t_y = L["t_y"]
    ys = L["linia"][0]
    lecz = L["czesci"][0]
    lecz["tony"] = [{"ton": "bambus_jasny", "kat": [240, 300]}, {"ton": "bambus_ciemny", "kat": [60, 120]},
                    {"ton": "sznurek", "t": [0.0, 0.05]}, {"ton": "sznurek", "t": [0.95, 1.0]},
                    {"ton": "owijka", "t": [t_y(286), t_y(424)]},
                    {"ton": "sznurek_ciemny", "spirala": [t_y(286), t_y(424), 5.0, 0.18]}]
    czesci = L["czesci"]
    for y in np.linspace(ys[0], ys[-1], 9)[1:-1]:            # kolanka bambusa (poza owijką)
        if 270 <= y <= 440:
            continue
        czesci.append(pierscien(L, y, "bambus_ciemny", grubosc=0.3, powieksz=1.0))
    for y in (ys[0] + 14, ys[0] + 22, ys[-1] - 22, ys[-1] - 14, 286, 424):
        czesci.append(pierscien(L, y, "sznurek", grubosc=0.32, powieksz=1.12))
    # mapa (poprawka 3.12.2026, Karol: „płaskie kartony z kółkami” → zwinięta, pofalowana mapa z wyspą i czerwonym X):
    # jeden arkusz pergaminu z plamy ikony (obie części po bokach łęczyska), po zewnętrznej stronie łęczyska (−X: po
    # stronie +X mapa wchodziła w głowę i tułów kota w chodzie i strzale), pofalowany w głąb
    # (fala wzdłuż szerokości mapy), prawy brzeg zwinięty w rulon; wyspa (plama lądu z ikony) i czerwony krzyżyk to
    # cienkie płytki na tej samej fali, grubsze od arkusza — widać je z obu stron
    import cv2
    mapa_m = BG.maska(im, h=(5, 50), s=(0.06, 0.55), v=(0.6, 1.0), okno=(240, 260, 560, 520), domknij=4)
    n_l, lab = cv2.connectedComponents(mapa_m.astype(np.uint8), connectivity=8)
    arkusz = np.zeros(mapa_m.shape, bool)
    for b in BG.plamy(mapa_m, 1500)[:2]:
        x0, y0, w, h = b[3]
        sub = lab[y0:y0 + h, x0:x0 + w]
        vals, cnt = np.unique(sub[sub > 0], return_counts=True)
        arkusz |= lab == vals[np.argmax(cnt)]
    ys_l, xs_l, _ws_l = L["linia"]
    x_st = float(np.interp(390, ys_l, xs_l))                 # łęczysko na wysokości mapy
    XO, A_F, P_F, G_A = -0.085, 0.018, 118.0, 0.009           # odsunięcie, amplituda i okres fali (px), pół grubości

    def fala(x):
        return XO + A_F * math.sin(2 * math.pi * (x - x_st) / P_F)

    def kolumny(m, krok, poszerz):
        """Przekroje plamy co `krok` px wzdłuż x ikony: (x, środek y, pół wysokości px)."""
        yy, xx = np.nonzero(m)
        wyn = []
        for x in np.arange(xx.min(), xx.max() + 1, krok):
            sel = np.abs(xx - x) <= krok * 0.6
            if sel.sum() < 2:
                continue
            lo, hi = yy[sel].min() - poszerz, yy[sel].max() + poszerz
            wyn.append((float(x), (lo + hi) / 2.0, (hi - lo) / 2.0))
        return wyn

    def plat(nazwa, m, krok, poszerz, gr, ton, **kw):
        kol = kolumny(m, krok, poszerz)
        pol = BG.wygladz([k[2] for k in kol], 3)
        # środek przekroju wygładzony mocno: przy skoku środka (postrzępiony brzeg, przerwa za łęczyskiem) ramka loftu
        # obracała się i wysokość płata szła w głąb (X)
        cy = BG.wygladz([k[1] for k in kol], 9)
        d = {"typ": "loft", "nazwa": nazwa, "punkty": [B(k[0], y, fala(k[0])) for k, y in zip(kol, cy)],
             "a": [_r(S.d(max(2.0, h))) for h in pol], "b": gr, "n": 4.0, "segm": 12, "szer": (0, 1, 0),
             "konce": ["plaski", "plaski"], "ton": ton}
        d.update(kw)
        return d
    czesci.append(plat("mapa", arkusz, 7, OBRYS, G_A, "papier",
                       tony=[{"ton": "papier_cien", "n": [0, 0, 1, 0.12]}, {"ton": "papier_brzeg", "koniec": True}]))
    # rulon na prawym brzegu (zwinięta część mapy): walec wzdłuż brzegu, wypchnięty na zewnątrz fali
    kol = kolumny(arkusz, 7, OBRYS)
    xr, yr, hr = kol[-1]
    r_rul = 0.036
    czesci.append(pret("rulon", [B(xr - 2, yr - hr * 0.92, fala(xr) - r_rul * 0.6), B(xr - 2, yr, fala(xr) - r_rul * 0.7),
                                 B(xr - 2, yr + hr * 0.92, fala(xr) - r_rul * 0.6)], r_rul, "papier", segm=14,
                       konce=("plaski", "plaski"),
                       tony=[{"ton": "papier_cien", "kat": [200, 340]}, {"ton": "papier_brzeg", "koniec": True}]))
    czesci.append(pret("rulon srodek", [B(xr - 2, yr - hr * 0.94, fala(xr) - r_rul * 0.6),
                                        B(xr - 2, yr + hr * 0.94, fala(xr) - r_rul * 0.6)], r_rul * 0.45, "lad",
                       segm=8, konce=("plaski", "plaski")))
    # wyspa: płytka z plamy lądu (kształt z ikony) na fali arkusza
    lad = BG.maska(im, h=(10, 40), s=(0.35, 0.8), v=(0.35, 0.75), okno=(240, 260, 460, 520), domknij=2)
    pl = BG.plamy(lad, 60)
    if pl:
        x0, y0, w, h = pl[0][3]
        wysp = np.zeros(lad.shape, bool)
        wysp[y0:y0 + h, x0:x0 + w] = lad[y0:y0 + h, x0:x0 + w]
        wysp = cv2.dilate(wysp.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)   # wyraźniejsza
        czesci.append(plat("wyspa", wysp, 4, 1.0, G_A + 0.006, "lad", segm=10, bez_decymacji=True,
                           tony=[{"ton": "lad_jasny", "kat": [60, 120]}]))
    # czerwony X w miejscu czerwonej plamy z ikony (dwie skośne belki na fali)
    skarb = BG.maska(im, h=(345, 20), s=(0.5, 1.0), v=(0.4, 1.0), okno=(240, 260, 460, 520))
    ps = BG.plamy(skarb, 60)
    if ps:
        cx, cy, pole = ps[0][0], ps[0][1], ps[0][2]
        hx = max(20.0, math.sqrt(pole) * 0.9)
        for k, sg in enumerate((1.0, -1.0)):
            pk = [B(cx + hx * f, cy + sg * hx * f, fala(cx + hx * f)) for f in (-1.0, -0.5, 0.0, 0.5, 1.0)]
            czesci.append({"typ": "loft", "nazwa": "krzyzyk %d" % k, "punkty": pk, "a": _r(G_A + 0.007),
                           "b": _r(S.d(7.5)), "n": 3.0, "segm": 10, "szer": (1, 0, 0), "konce": ["kopula", "kopula"],
                           "kopula": 0.9, "ton": "skarb", "bez_decymacji": True})
    paleta = {"bambus": "C2BE68", "bambus_jasny": "DCD98E", "bambus_ciemny": "8E8A3C", "sznurek": "C9A46A",
              "sznurek_ciemny": "7A5A30", "owijka": "B48A58", "cieciwa": "8A6A40", "papier": "E4C690",
              "papier_cien": "C9A66C", "papier_brzeg": "A9834E", "lad": "86582E", "lad_jasny": "A07040",
              "skarb": "D0402C"}
    return {"id": "dzungla_luk_z_mapa", "klucz": "Bron_Dzungla1_Zwiadowca", "paleta": paleta, "budzet": 3400,
            "czesci": czesci, "zaczep": "LeftGripAttachment", "skala_px": S.s, "ujecia": ujecia_luku("Bron_Dzungla1_Zwiadowca")}


# =========================================================================== ZWIADOWCA 2: Bananowy Łuk
def bananowy_luk():
    """Łęczysko = banan: gruby półksiężyc (linia środkowa i grubość z ikony, przekrój spłaszczony), jaśniejszy pas po
    wewnętrznej stronie, ciemniejszy brzeg zewnętrzny, brązowe końce z ogonkiem, zielone wiązania i zielona cięciwa,
    kilka brązowych plamek."""
    import numpy as np
    L = luk_rodzina("Bron_Dzungla2_Zwiadowca", [((35, 65), (0.4, 1.0), (0.5, 1.0)), ((22, 45), (0.45, 1.0), (0.45, 0.95))],
                    r_min=0.03, grub=0.58, ton="banan", cieciwa=("cieciwa", 0.013), wygl=9, krok=9, segm=18,
                    wygl_w=21, bez_decymacji=True)
    S, B = L["S"], L["B"]
    ys, xs, ws = L["linia"]
    rng = np.random.default_rng(5)
    kropki = []
    for k in range(9):
        y = float(rng.uniform(ys[0] + 60, ys[-1] - 60))
        i = int(np.searchsorted(ys, y))
        r = L["r_y"](y)
        kat = rng.uniform(-1.2, 1.2)
        kropki.append({"p": [_r(-r * 0.62 * math.cos(kat) * (1 if k % 2 else -1)), _r(S.y(y)),
                             _r(S.x(xs[i]) + r * math.sin(kat))], "r": _r(r * 0.2), "ton": "plamka"})
    lecz = L["czesci"][0]
    lecz["tony"] = [{"ton": "banan_jasny", "kat": [235, 305]}, {"ton": "banan_cien", "kat": [55, 125]},
                    {"ton": "zielona", "t": [0.035, 0.075]}, {"ton": "zielona", "t": [0.93, 0.965]},
                    {"ton": "ogonek", "t": [0.0, 0.035]}, {"ton": "ogonek", "t": [0.965, 1.0]}]
    lecz["kropki"] = kropki
    czesci = L["czesci"]
    czesci.append(pierscien(L, ys[0] + 20, "zielona", grubosc=0.3, powieksz=0.95))
    czesci.append(pierscien(L, ys[-1] - 20, "zielona", grubosc=0.3, powieksz=0.95))
    # ogonek na górze (brązowy, ścięty)
    t0 = B(xs[0], ys[0])
    czesci.append(pret("ogonek", [t0, [t0[0], _r(t0[1] + 0.05), _r(t0[2] - 0.015)], [t0[0], _r(t0[1] + 0.09),
                                                                                       _r(t0[2] - 0.02)]],
                       0.03, "ogonek", konce=("kopula", "plaski")))
    paleta = {"banan": "F2CF2E", "banan_jasny": "FFE873", "banan_cien": "D9A21E", "zielona": "4E9A3A",
              "ogonek": "6A4A22", "plamka": "8A5A22", "cieciwa": "3F8A35"}
    return {"id": "dzungla_bananowy_luk", "klucz": "Bron_Dzungla2_Zwiadowca", "paleta": paleta, "budzet": 3200,
            "czesci": czesci, "zaczep": "LeftGripAttachment", "skala_px": S.s, "ujecia": ujecia_luku("Bron_Dzungla2_Zwiadowca")}


# =========================================================================== ZWIADOWCA 3: Tęczowy Łuk
def teczowy_luk():
    """Łęczysko z ciemnego drewna (wygięcie z ikony, zawinięte końce), niebieska owijka na majdanie z wiązaniami,
    dwa pęki tęczowych piór (z plam ikony: niebieskie, czerwone, żółto-pomarańczowe) nad i pod owijką."""
    import numpy as np
    L = luk_rodzina("Bron_Dzungla3_Zwiadowca", [((5, 35), (0.3, 0.85), (0.2, 0.75))], pomin=[(300, 430)],
                    r_min=0.034, ton="drewno")
    S, im = L["S"], L["im"]
    ys, xs, ws = L["linia"]
    t_y = L["t_y"]
    yw0, yw1 = 304, 426
    lecz = L["czesci"][0]
    lecz["tony"] = [{"ton": "drewno_jasne", "kat": [240, 300]}, {"ton": "drewno_ciemne", "kat": [60, 120]},
                    {"ton": "owijka", "t": [t_y(yw0), t_y(yw1)]},
                    {"ton": "owijka_jasna", "spirala": [t_y(yw0), t_y(yw1), 6.0, 0.22]},
                    {"ton": "sznurek", "t": [0.02, 0.07]}, {"ton": "sznurek", "t": [0.93, 0.98]}]
    czesci = L["czesci"]
    for y in (yw0, yw0 + 8, yw1 - 8, yw1, ys[0] + 18, ys[-1] - 18):
        czesci.append(pierscien(L, y, "sznurek", grubosc=0.3, powieksz=1.18))
    # pióra: plamy kolorów na prawo od łęczyska, każda plama = pióro od nasady przy owijce
    xg = float(np.interp(365, ys, xs))
    plamy_pior = []
    for ton, (h, s_, v) in (("pioro_n", ((195, 250), (0.35, 1.0), (0.3, 1.0))),
                            ("pioro_r", ((340, 15), (0.45, 1.0), (0.4, 1.0))),
                            ("pioro_z", ((22, 60), (0.45, 1.0), (0.55, 1.0)))):
        mk = BG.maska(im, h=h, s=s_, v=v, okno=(int(xg) + 2, 120, 520, 600), domknij=1)
        for b in BG.plamy(mk, 250):
            if yw0 - 6 <= b[1] <= yw1 + 6 and b[0] < xg + 30:
                continue                                    # owijka, nie pióro
            plamy_pior.append((ton, b, mk))
    import cv2
    for j, (ton, b, mk) in enumerate(plamy_pior[:8]):
        n, lab = cv2.connectedComponents(mk.astype(np.uint8), connectivity=8)
        x0, y0, w, h = b[3]
        sub = lab[y0:y0 + h, x0:x0 + w]
        vals, cnt = np.unique(sub[sub > 0], return_counts=True)
        m1 = lab == vals[np.argmax(cnt)]
        gora = b[1] < 365
        nas = np.array([xg + 10.0, yw0 + 10.0 if gora else yw1 - 10.0])
        d = lisc_z_maski(m1, S, "pioro %d" % j, ton, 0.012, z=(0.0, 0.0), nasada=nas, krok=8,
                         tony=[{"ton": ton + "_ciemne", "kat": [180, 360]}, {"ton": "stosina", "kat": [85, 95]}])
        if d:
            czesci.append(do_luku(d, xo=0.02 + 0.015 * (j % 3)))
    paleta = {"drewno": "7A4A2C", "drewno_jasne": "9C6A44", "drewno_ciemne": "553220", "owijka": "2F5FBF",
              "owijka_jasna": "5A8BE8", "sznurek": "D2B07A", "cieciwa": "6A4A30",
              "pioro_n": "3E78E0", "pioro_n_ciemne": "2A55B0", "pioro_r": "E2403A", "pioro_r_ciemne": "B02A28",
              "pioro_z": "F4B83A", "pioro_z_ciemne": "E07A22", "stosina": "4A3020"}
    return {"id": "dzungla_teczowy_luk", "klucz": "Bron_Dzungla3_Zwiadowca", "paleta": paleta, "budzet": 3600,
            "czesci": czesci, "zaczep": "LeftGripAttachment", "skala_px": S.s, "ujecia": ujecia_luku("Bron_Dzungla3_Zwiadowca")}


# =========================================================================== ZWIADOWCA 4: Łuk Jaguara
def luk_jaguara():
    """Epicki łuk: grube łęczysko w futrze jaguara (żółto-pomarańczowe z czarnymi cętkami z ikony — po obu stronach),
    jadeitowe obrączki i zaokrąglone jadeitowe końce (pasy z maski zieleni), majdan owinięty brązową skórą
    z przeplotem, złota cięciwa."""
    import numpy as np
    mz = ((115, 175), (0.25, 1.0), (0.3, 1.0))
    L = luk_rodzina("Bron_Dzungla4_Zwiadowca", [((25, 50), (0.4, 1.0), (0.55, 1.0)), mz, ((8, 35), (0.3, 0.85), (0.25, 0.7))],
                    r_min=0.04, ton="jaguar", cieciwa=("cieciwa", 0.014), wygl=15, przerwa=24, segm=18, krok=10,
                    wygl_w=45, bez_decymacji=True)
    S, B, im = L["S"], L["B"], L["im"]
    ys, xs, ws = L["linia"]
    t_y, r_y = L["t_y"], L["r_y"]
    ziel = BG.maska(im, h=mz[0], s=mz[1], v=mz[2])
    tony = [{"ton": "jaguar_jasny", "kat": [240, 300]}]
    pasy_j = pasy_z_maski(L, ziel, prog=0.4, min_dl=5)
    y_mid = (ys[0] + ys[-1]) / 2.0
    a_w = max(b for a, b in pasy_j if b < y_mid)                 # owijka majdanu: między obrączkami nad i pod chwytem
    b_w = min(a for a, b in pasy_j if a > y_mid)
    tony += [{"ton": "skora", "t": [t_y(a_w), t_y(b_w)]},
             {"ton": "skora_ciemna", "spirala": [t_y(a_w), t_y(b_w), 5.0, 0.13]},
             {"ton": "skora_ciemna", "spirala": [t_y(a_w), t_y(b_w), -5.0, 0.13]}]
    for a, b in pasy_j:
        tony.append({"ton": "jadeit", "t": [t_y(a), t_y(b)]})
        tony.append({"ton": "jadeit_jasny", "t": [t_y(a), t_y(b)], "kat": [230, 310]})
    lecz = L["czesci"][0]
    lecz["tony"] = tony
    # cętki: plamy czerni na łęczysku (z ikony) — na przodzie i z tyłu łęczyska
    cz_m = BG.maska(im, h=(0, 60), s=(0.0, 1.0), v=(0.0, 0.3))
    kr = []
    for b in BG.plamy(cz_m & L["maska"], 15):
        x, y = b[0], b[1]
        i = int(np.clip(np.searchsorted(ys, y), 0, len(ys) - 1))
        if abs(x - xs[i]) > ws[i] / 2.0 - 4 or b[2] > 600:
            continue                                         # kontur łęczyska, nie cętka
        r = r_y(y)
        rk = max(0.026, S.d(math.sqrt(b[2] / math.pi)) * 1.6)
        for strona in (-1, 1):
            kr.append({"p": [_r(strona * r * 0.95), _r(S.y(y)), _r(S.x(x))], "r": _r(rk), "ton": "cetka"})
    lecz["kropki"] = kr
    czesci = L["czesci"]
    for a, b in pasy_j:
        if t_y(a) > 0.08 and t_y(b) < 0.92:                   # obrączki (końce są jadeitowe w całości)
            czesci.append(pierscien(L, (a + b) / 2.0, "jadeit", grubosc=0.28, powieksz=1.1))
    # jadeitowe gałki na końcach (wielkość z plam zieleni przy końcach)
    for b in BG.plamy(ziel, 300):
        if not (b[1] < ys[0] + 60 or b[1] > ys[-1] - 60):
            continue
        x0, y0, w, h = b[3]
        czesci.append(kula("galka", B(b[0], b[1]), (S.d(w / 2.0 + 2) * 0.85, S.d(h / 2.0 + 2), S.d(w / 2.0 + 2)),
                           "jadeit", segm=14, n_prof=8, tony=[{"ton": "jadeit_jasny", "ny": [0.3, 1.0]}]))
    paleta = {"jaguar": "EEA83A", "jaguar_jasny": "F8CC6A", "cetka": "2E1C10", "jadeit": "3DAA6A",
              "jadeit_jasny": "86DCA6", "skora": "7A4A2E", "skora_ciemna": "4A2A18", "cieciwa": "E8B840"}
    return {"id": "dzungla_luk_jaguara", "klucz": "Bron_Dzungla4_Zwiadowca", "paleta": paleta, "budzet": 3800,
            "czesci": czesci, "zaczep": "LeftGripAttachment", "skala_px": S.s, "ujecia": ujecia_luku("Bron_Dzungla4_Zwiadowca")}


# =========================================================================== katalog Dżungli
BRONIE = {"dzungla_maczeta_turysty": maczeta_turysty, "dzungla_ananasowy_miecz": ananasowy_miecz,
          "dzungla_pierzasta_szabla": pierzasta_szabla, "dzungla_ostrze_slonca": ostrze_slonca,
          "dzungla_luk_z_mapa": luk_z_mapa, "dzungla_bananowy_luk": bananowy_luk, "dzungla_teczowy_luk": teczowy_luk,
          "dzungla_luk_jaguara": luk_jaguara}
# id → (klucz ikony, klasa, rodzaj chwytu, rodzaj broni) — jak bronie_dzungli.BRONIE; Wojownik i Zwiadowca (bronie
# Maga Dżungli robi osobny moduł: bronie_gladkie_dzungla_mag.py)
OPIS = {
    "dzungla_maczeta_turysty": ("Bron_Dzungla1_Wojownik", "wojownik", "miecz", "maczeta"),
    "dzungla_ananasowy_miecz": ("Bron_Dzungla2_Wojownik", "wojownik", "miecz", "miecz"),
    "dzungla_pierzasta_szabla": ("Bron_Dzungla3_Wojownik", "wojownik", "miecz", "szabla"),
    "dzungla_ostrze_slonca": ("Bron_Dzungla4_Wojownik", "wojownik", "miecz", "miecz"),
    "dzungla_luk_z_mapa": ("Bron_Dzungla1_Zwiadowca", "zwiadowca", "luk", "luk"),
    "dzungla_bananowy_luk": ("Bron_Dzungla2_Zwiadowca", "zwiadowca", "luk", "luk"),
    "dzungla_teczowy_luk": ("Bron_Dzungla3_Zwiadowca", "zwiadowca", "luk", "luk"),
    "dzungla_luk_jaguara": ("Bron_Dzungla4_Zwiadowca", "zwiadowca", "luk", "luk"),
}
NAZWY = {"dzungla_maczeta_turysty": "Maczeta Turysty", "dzungla_ananasowy_miecz": "Ananasowy Miecz",
         "dzungla_pierzasta_szabla": "Pierzasta Szabla", "dzungla_ostrze_slonca": "Ostrze Słonecznego Kamienia",
         "dzungla_luk_z_mapa": "Łuk z Mapą Skarbów", "dzungla_bananowy_luk": "Bananowy Łuk",
         "dzungla_teczowy_luk": "Tęczowy Łuk", "dzungla_luk_jaguara": "Łuk Jaguara"}
_AKT = {"wojownik": {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": ("idle_miecz", "chod", "atak"),
                     "atak": ("atak", 10), "spoczynek": ("idle_miecz", 0), "kamera": (-0.85, 0.24, 0.62)},
        "zwiadowca": {"aktor": "kot_zwiadowca", "chwyt": "luk", "klipy": ("idle_luk", "chod_luk", "atak_luk"),
                      "atak": ("atak_luk", 18), "spoczynek": ("idle_luk", 0), "kamera": (0.8, 0.22, 0.75)}}
AKTORZY = {i: dict(_AKT[o[1]]) for i, o in OPIS.items()}
# własne pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny), gdy rodzajowe wchodzi w ciało — jak
# bronie_gladkie.POCHYLENIE (dobierane kontrolą)
POCHYLENIE = {
    # Maczeta Turysty: rodzajowe (20°, 10°, 0, −45°) — metka i głowica dotykały kępki na głowie w ataku (−0,05),
    # wąsów w chodzie (−0,02); siatka 375 pochyleń: (5°, 5°, 20°, −45°) — chód +0,08, spoczynek +0,07, atak +0,09
    "dzungla_maczeta_turysty": (5.0, 5.0, 20.0, -45.0),
    # Ananasowy Miecz: rodzajowe — liście i owoc w biodrze w spoczynku (−0,04), w kępce na głowie w ataku (−0,07);
    # (5°, 5°, −20°, −45°) — chód +0,14, spoczynek +0,07, atak +0,005
    "dzungla_ananasowy_miecz": (5.0, 5.0, -20.0, -45.0),
    # Pierzasta Szabla: rodzajowe — kabłąk i chwost w głowie (−0,07…); (5°, 5°, 20°, 60°) — chód +0,18, spoczynek
    # +0,05, atak +0,04 (obrót własny 60°: kabłąk na zewnątrz pięści)
    "dzungla_pierzasta_szabla": (5.0, 5.0, 20.0, 60.0),
    # Ostrze Słońca: rodzajowe — promienie jelca w kępce na głowie w ataku (−0,05); (5°, 5°, 0°, 0°) — chód +0,16,
    # spoczynek +0,19, atak +0,10, ziemia +0,52
    "dzungla_ostrze_slonca": (5.0, 5.0, 0.0, 0.0),
    # Bananowy Łuk miał własne (40°, 40°, −55°, −20°) do dawnego chwytu łuku obok łapy; od 3.12.2026 (pięść na
    # majdanie, nowa postawa łucznika) wszystkie łuki mają chwyt rodzajowy
}
KLASY = {"wojownik": [i for i, o in OPIS.items() if o[1] == "wojownik"],
         "zwiadowca": [i for i, o in OPIS.items() if o[1] == "zwiadowca"]}


def zarejestruj(bg=None):
    """Wpisy Dżungli do katalogów bronie_gladkie (BRONIE, AKTORZY, NAZWY, POCHYLENIE) — w pamięci procesu."""
    bg = bg or BG
    for i, f in BRONIE.items():
        bg.BRONIE[i] = f
        bg.AKTORZY[i] = AKTORZY[i]
        bg.NAZWY[i] = NAZWY[i]
        if i in POCHYLENIE:
            bg.POCHYLENIE[i] = POCHYLENIE[i]
    return bg


# =========================================================================== budowa (własna: trojkaty Dżungli osobno)
def blender(opis, tmp):
    stary = BG.SKRYPT_BLENDERA
    BG.SKRYPT_BLENDERA = SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


def _trojkaty_zapisz(nowe):
    p = os.path.join(WYNIK, "dzungla_trojkaty.json")
    d = {}
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
    d.update(nowe)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def buduj(ids, tmp, koty=True):
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    zarejestruj()
    os.makedirs(WYNIK, exist_ok=True)
    opisy = [BRONIE[i]() for i in ids]
    blender({"wyj": WYNIK, "tmp": tmp, "bronie": opisy}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    if koty:
        lista = []
        for i in ids:
            w = AKTORZY[i]
            p, kosc, R0, t0, _kor = BG.kot_z_bronia(i, klipy=w["klipy"])
            pak = os.path.join(tmp, "kot_%s.json" % i)
            zapisz_json(pakiet([p]), pak)
            for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
                lista.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa",
                              "glb": wynik[i]["glb"], "kosc": kosc, "R0": R0, "t0": t0, "klip": klip,
                              "klatka": klatka, "kierunek": w["kamera"], "tmp": tmp,
                              "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760})
        blender({"wyj": WYNIK, "tmp": tmp, "koty": lista}, tmp)
    _trojkaty_zapisz({i: wynik[i]["trojkaty"] for i in ids})
    for i in ids:                                         # punkty siatki do przeszukania pochyleń bez Blendera
        with open(os.path.join(_rendery(), i + "_punkty.json"), "w", encoding="utf-8") as f:
            json.dump(wynik[i]["punkty"], f)
    return wynik


# =========================================================================== plansze
def _rano(id_):
    """(model z rana: ujęcie z planszy bronie_dzungli_ujecia.jpg, kot z rana: kadr z planszy na_kocie)."""
    from PIL import Image
    from swiat.postacie import bronie_dzungli as BD
    folder = os.path.join(TU, "wynik", "bronie_dzungli")
    ids = [b[0] for b in BD.BRONIE]
    model = kot = None
    p = os.path.join(folder, "bronie_dzungli_ujecia.jpg")
    if id_ in ids and os.path.isfile(p):
        n = ids.index(id_)
        bok, W, H = 300, 4 * 300 + 20, 300 + 44
        x0, y0 = (n % 2) * W, (n // 2) * H + 48
        model = Image.open(p).convert("RGB").crop((x0 + 10 + bok, y0 + 34, x0 + 10 + 4 * bok, y0 + 34 + bok - 10))
    p = os.path.join(folder, "na_kocie_%s_plansza.jpg" % id_)
    if os.path.isfile(p):
        ob = Image.open(p).convert("RGB")
        kot = ob.crop((0, 0, ob.width // 2, ob.height // 2))
    return model, kot


def korekta(id_):
    zarejestruj()
    return BG.korekta(id_)


def plansza(id_, tmp, kontr=None, trojkaty=None):
    """Plansza do oceny jak w próbie: ikona | przód | bok | 3/4 ; kot spoczynek | kot atak | rano model | rano kot."""
    from PIL import Image, ImageDraw
    fn, fb, fs = BG._czcionki()
    K, KH = 460, 470
    W, H = 4 * K, 74 + 2 * (KH + 40) + 64
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    w = AKTORZY[id_]
    dr.text((18, 14), "%s — model gładki z ikony UI (propozycja)" % NAZWY[id_], font=fb, fill="#ffffff")
    klucz = OPIS[id_][0]
    rano_model, rano_kot = _rano(id_)
    rzad1 = [("Ikona z UI", Image.open(os.path.join(BG.FOLDER_IKON, klucz + ".png")).convert("RGBA")),
             ("Nowy model — przód", Image.open(os.path.join(tmp, id_ + "_przod.png")).convert("RGBA")),
             ("Nowy model — bok", Image.open(os.path.join(tmp, id_ + "_bok.png")).convert("RGBA")),
             ("Nowy model — 3/4", Image.open(os.path.join(tmp, id_ + "_trzy_czwarte.png")).convert("RGBA"))]
    rzad2 = [("Kot-%s — spoczynek (%s)" % (w["aktor"].split("_")[1].capitalize(), w["spoczynek"][0]),
              Image.open(os.path.join(tmp, id_ + "_kot_spoczynek.jpg"))),
             ("Kot — atak (%s, klatka %d)" % w["atak"], Image.open(os.path.join(tmp, id_ + "_kot_atak.jpg"))),
             ("Rano — model (do porównania)", rano_model), ("Rano — na kocie (do porównania)", rano_kot)]
    for r, rzad in enumerate((rzad1, rzad2)):
        y0 = 74 + r * (KH + 40)
        for c, (podpis, ob) in enumerate(rzad):
            x0 = c * K
            rano = r == 1 and c >= 2
            dr.rounded_rectangle((x0 + 8, y0, x0 + K - 8, y0 + KH + 30), radius=12, fill="#3a2a2a" if rano else "#2c2540")
            dr.text((x0 + 20, y0 + 6), podpis, font=fs, fill="#d8c0c0" if rano else "#ffffff")
            if ob is not None:
                BG._wklej(im, ob, x0 + 16, y0 + 38, K - 32, KH - 14)
    stopka = []
    if trojkaty:
        stopka.append("%d trójkątów (jedna siatka, jeden materiał)" % trojkaty)
    if kontr:
        stopka.append("odstęp broni od ciała: " + ", ".join("%s %+.2f" % (k, v["odstep"]) for k, v in kontr.items())
                      + " studa (ujemny = wchodzi), ziemia ≥ %.2f" % min(v["ziemia"] for v in kontr.values()))
    zaczep, pos, ob = korekta(id_)
    stopka.append("chwyt: %s, %s, obrót w łapie %s%s" % (
        {"miecz": "środek pięści w połowie rękojeści", "luk": "majdan w lewej łapie",
         "drzewce": "drzewce w ok. 42% wysokości od dołu"}[w["chwyt"]], zaczep, tuple(round(v, 1) for v in ob),
        " (własny dla tej broni)" if id_ in POCHYLENIE else ""))
    dr.text((18, H - 58), "  ·  ".join(stopka[:2]), font=fn, fill="#cfc6e6")
    dr.text((18, H - 32), stopka[-1], font=fn, fill="#cfc6e6")
    cel = os.path.join(WYNIK, id_ + "_plansza.jpg")
    im.save(cel, quality=90)
    # rendery do planszy klasy: kopia w stałym folderze roboczym (tmp znika po przebiegu)
    import shutil
    stale = _rendery()
    for n in ("przod.png", "bok.png", "trzy_czwarte.png", "kot_spoczynek.jpg", "kot_atak.jpg"):
        src = os.path.join(tmp, "%s_%s" % (id_, n))
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(stale, "%s_%s" % (id_, n)))
    return cel


def _rendery():
    import tempfile
    p = os.path.join(tempfile.gettempdir(), "gladkie_dzungla_rendery")
    os.makedirs(p, exist_ok=True)
    return p


def zblizenie(id_, tmp):
    from PIL import Image, ImageDraw
    _fn, _fb, fs = BG._czcionki()
    W, H = 1800, 960
    im = Image.new("RGB", (W, H), "#2c2540")
    dr = ImageDraw.Draw(im)
    dr.text((18, 12), "%s — zbliżenie modelu (przód | 3/4), cieniowanie gładkie, bez obrysu" % NAZWY[id_],
            font=fs, fill="#ffffff")
    for i, n in enumerate(("przod", "trzy_czwarte")):
        BG._wklej(im, Image.open(os.path.join(tmp, "%s_%s.png" % (id_, n))).convert("RGBA"), i * 900 + 10, 50, 880, 900)
    cel = os.path.join(WYNIK, id_ + "_zblizenie.jpg")
    im.save(cel, quality=92)
    return cel


def plansza_klasy(klasa):
    """Zbiorcza plansza klasy: wiersz na broń — ikona | przód | 3/4 | kot spoczynek | kot atak, stopka z liczbą
    trójkątów i odstępem od ciała. Zapis: wynik/bronie_gladkie/dzungla_<klasa>_plansza.jpg."""
    from PIL import Image, ImageDraw
    fn, fb, fs = BG._czcionki()
    ids = [i for i in KLASY[klasa] if os.path.isfile(os.path.join(WYNIK, i + ".glb"))]
    stale = _rendery()
    tr = {}
    p = os.path.join(WYNIK, "dzungla_trojkaty.json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            tr = json.load(f)
    K, KH, NAG = 360, 360, 40
    W = 5 * K
    H = 70 + len(ids) * (KH + NAG + 30) + 10
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((18, 16), "Dżungla — %s: bronie gładkie z ikon UI (propozycja)" % klasa.capitalize(), font=fb,
            fill="#ffffff")
    for r, i in enumerate(ids):
        y0 = 70 + r * (KH + NAG + 30)
        kontr = {}
        pk = os.path.join(WYNIK, i + "_kontrola.json")
        if os.path.isfile(pk):
            with open(pk, encoding="utf-8") as f:
                kontr = json.load(f)
        opis = "%s — %s trójkątów" % (NAZWY[i], tr.get(i, "?"))
        if kontr:
            opis += " · odstęp od ciała: " + ", ".join("%s %+.2f" % (k, v["odstep"]) for k, v in kontr.items())
            opis += " · ziemia ≥ %.2f" % min(v["ziemia"] for v in kontr.values())
        dr.text((18, y0), opis, font=fs, fill="#ffffff")
        kom = [("ikona z UI", os.path.join(BG.FOLDER_IKON, OPIS[i][0] + ".png")),
               ("przód", os.path.join(stale, i + "_przod.png")),
               ("3/4", os.path.join(stale, i + "_trzy_czwarte.png")),
               ("kot — spoczynek", os.path.join(stale, i + "_kot_spoczynek.jpg")),
               ("kot — atak", os.path.join(stale, i + "_kot_atak.jpg"))]
        for c, (podpis, sc) in enumerate(kom):
            x0 = c * K
            dr.rounded_rectangle((x0 + 6, y0 + NAG - 8, x0 + K - 6, y0 + NAG + KH + 20), radius=10, fill="#2c2540")
            dr.text((x0 + 16, y0 + NAG - 4), podpis, font=fn, fill="#cfc6e6")
            if os.path.isfile(sc):
                ob = Image.open(sc)
                BG._wklej(im, ob.convert("RGBA") if ob.mode in ("RGBA", "P", "LA") else ob.convert("RGB"),
                          x0 + 12, y0 + NAG + 22, K - 24, KH - 6)
    cel = os.path.join(WYNIK, "dzungla_%s_plansza.jpg" % klasa)
    im.save(cel, quality=90)
    return cel


# =========================================================================== kontrola, dane wdrożenia
def kontrola(id_, punkty):
    zarejestruj()
    return BG.kontrola(id_, punkty)


def szukaj_pochylenia(id_, punkty=None, kandydaci=None, n_pkt=700, pokaz=12):
    """Przeszukanie siatki pochyleń broni w łapie (do_przodu, na_zewnatrz, skret, wlasny) — jak dla Miecza z Huby:
    najmniejszy odstęp od ciała w każdej klatce spoczynku, chodu i ataku aktora klasy (kinematyka liczona raz),
    ziemia ≥ 0. Zwraca listę (min odstęp, odchylenie od rodzajowego, pochylenie, {klip: odstęp}) od najlepszej."""
    import itertools
    import numpy as np
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    zarejestruj()
    if punkty is None:
        with open(os.path.join(_rendery(), id_ + "_punkty.json"), encoding="utf-8") as f:
            punkty = json.load(f)
    w = AKTORZY[id_]
    p, kosc, _R0, _t0, (zaczep, pos, _ob) = BG.kot_z_bronia(id_, klipy=w["klipy"])
    lewa = zaczep == "LeftGripAttachment"
    druga = ("RightUpperArm", "RightLowerArm", "RightHand") if lewa else ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in BG.CIALO_KONTROLI + druga]
    P = np.asarray(punkty, float)
    if len(P) > n_pkt:
        P = P[np.linspace(0, len(P) - 1, n_pkt).astype(int)]
    klatki = []
    for kl in p.klipy:
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            klatki.append((kl.nazwa, W))
    baza = CH.POCHYLENIE_KOTA[w["chwyt"]][2]
    if kandydaci is None:
        kandydaci = list(itertools.product((5, 10, 15, 20, 25, 30), (5, 10, 15, 20, 25, 30), (-30, -15, 0, 15, 30),
                                           (-90, -45, -20, 0, 30, 60, 90)))
    lapa = CH.RODZAJE[w["chwyt"]]["lapa"]
    wyniki = []
    for poch in kandydaci:
        ob = CH.obrot_korekty(*poch, lapa=lapa)
        Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
        Q = P @ Rs.T + ts
        naj, ziemia = {}, 9.0
        for nazwa, W in klatki:
            Rw, tw = W[kosc]
            S = Q @ np.asarray(Rw).T + np.asarray(tw)
            ziemia = min(ziemia, float(S[:, 1].min()))
            m = naj.get(nazwa, 9.0)
            for b in br:
                Rk, tk = W[b["kosc"]]
                od = float(PW._odleglosc(b, (S - np.asarray(tk)) @ np.asarray(Rk)).min())
                if od < m:
                    m = od
            naj[nazwa] = m
        odch = sum(abs(a - b) for a, b in zip(poch, tuple(baza) + (0.0,) * (4 - len(baza))))
        mn = min(naj.values()) if ziemia >= 0.0 else -9.0
        wyniki.append((round(mn, 3), odch, tuple(poch), {k: round(v, 3) for k, v in naj.items()}, round(ziemia, 3)))
    wyniki.sort(key=lambda t: (-min(t[0], 0.12), t[1]))
    for wy in wyniki[:pokaz]:
        print(wy)
    return wyniki


def wdrozenie():
    """wynik/bronie_gladkie/dzungla_wdrozenie.json: dla każdej zbudowanej broni GLB, chwyt (zaczep, pos, rot), rodzaj
    chwytu, rodzaj broni, trójkąty i wynik kontroli — wszystko, czego potrzeba do wdrożenia."""
    zarejestruj()
    tr = {}
    p = os.path.join(WYNIK, "dzungla_trojkaty.json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            tr = json.load(f)
    bronie = {}
    for i in OPIS:
        glb = os.path.join(WYNIK, i + ".glb")
        if i not in BRONIE or not os.path.isfile(glb):
            continue
        zaczep, pos, rot = BG.korekta(i)
        kontr = None
        pk = os.path.join(WYNIK, i + "_kontrola.json")
        if os.path.isfile(pk):
            with open(pk, encoding="utf-8") as f:
                kontr = json.load(f)
        klucz, klasa, chwyt, rodzaj = OPIS[i]
        bronie[i] = {"nazwa": NAZWY[i], "klasa": klasa, "ikona_ui": "assets/processed/ZestawyIkony/%s.png" % klucz,
                     "glb": os.path.relpath(glb, REPO).replace("\\", "/"),
                     "zastepuje": "swiat/postacie/wynik/bronie_dzungli/przedmioty/%s.glb" % i,
                     "chwyt": chwyt, "rodzaj": rodzaj,
                     "kot": {"zaczep": zaczep, "pos": [round(v, 4) for v in pos], "rot": [round(v, 3) for v in rot],
                             "pochylenie_wlasne": list(POCHYLENIE[i]) if i in POCHYLENIE else None},
                     "trojkaty": tr.get(i), "kontrola": kontr,
                     "punkt_chwytu": "(0, 0, 0) siatki = środek pięści; oś broni +Y, lico +Z (konwencja chwyty.py)"}
    d = {"status": "propozycja", "metoda": "swiat/postacie/bronie_gladkie.py (+ bronie_gladkie_dzungla.py)",
         "kraina": "dzungla", "modul_krainy": "swiat/postacie/bronie_dzungli.py",
         "rejestracja": "from swiat.postacie.bronie_gladkie_dzungla import zarejestruj; zarejestruj()  "
                        "(BG.BRONIE/AKTORZY/NAZWY/POCHYLENIE — bronie_setow.gladkie() i ekwipunek_json())",
         "bronie": bronie}
    cel = os.path.join(WYNIK, "dzungla_wdrozenie.json")
    with open(cel, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    return cel


def wszystko(ids, tmp):
    wynik = buduj(ids, tmp)
    pliki = {}
    for i in ids:
        k = kontrola(i, wynik[i]["punkty"])
        with open(os.path.join(WYNIK, i + "_kontrola.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(k, f, ensure_ascii=False, indent=1)
        pliki[i] = {"plansza": plansza(i, tmp, k, wynik[i]["trojkaty"]), "zblizenie": zblizenie(i, tmp),
                    "kontrola": k, "trojkaty": wynik[i]["trojkaty"]}
    wdrozenie()
    return pliki


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import tempfile
    co = argv[0] if argv else "wszystko"
    klasa = argv[argv.index("--klasa") + 1] if "--klasa" in argv else None
    if "--tylko" in argv:
        ids = argv[argv.index("--tylko") + 1].split(",")
    elif klasa:
        ids = [i for i in KLASY[klasa] if i in BRONIE]
    else:
        ids = list(BRONIE)
    if co == "plansza_klasy":
        print(plansza_klasy(klasa))
        return 0
    if co == "wdrozenie":
        print(wdrozenie())
        return 0
    if co == "pochylenie":
        import time
        t0 = time.time()
        for i in ids:
            print(i)
            szukaj_pochylenia(i)
        print("%.0f s" % (time.time() - t0))
        return 0
    with tempfile.TemporaryDirectory(prefix="gladkie_dz_") as tmp:
        if co == "buduj":
            w = buduj(ids, tmp, koty="--bez-kotow" not in argv)
            print({i: w[i]["trojkaty"] for i in ids})
            if "--rendery" in argv:                        # ujęcia broni do podglądu (bez kotów)
                import shutil
                for i in ids:
                    for n in ("przod", "bok", "trzy_czwarte"):
                        shutil.copyfile(os.path.join(tmp, "%s_%s.png" % (i, n)), os.path.join(_rendery(),
                                                                                         "%s_%s.png" % (i, n)))
                print("rendery:", _rendery())
        else:
            for i, p in wszystko(ids, tmp).items():
                print(i, p["trojkaty"], "trójkątów")
                print("  plansza:  ", os.path.relpath(p["plansza"], REPO))
                for k, v in p["kontrola"].items():
                    print("  %-10s odstęp %+.3f (%s, kl. %d), ziemia %+.3f%s" % (
                        k, v["odstep"], v["bryla"], v["klatka"], v["ziemia"], "" if v["czysto"] else "  UWAGA"))
            if klasa:
                print("plansza klasy:", os.path.relpath(plansza_klasy(klasa), REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
