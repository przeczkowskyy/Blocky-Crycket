# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — Mag Dżungli (próba tańszego modelu, 3.12.2026). Status: propozycja.
Metoda i narzędzia z bronie_gladkie.py (ikona → kontur, profile, gładka siatka, kolor 2–3 tonów, chwyt sprawdzany na
Kocie-Magu w klipach); tu wpisy czterech broni Maga Dżungli, plansze i dane wdrożenia. Detale na kuli (pęknięcie,
włókna, cętki, oczka kokosa) to część „plama” z bronie_gladkie_dzungla_mag_blender.py (reszta jak w bronie_gladkie).
Pliki innych agentów (bronie_gladkie_dzungla.py itd.) niezmienione.

Bronie: Kij do Selfie (Bron_Dzungla1_Mag), Kokosowa Laska (…2), Papuzi Kostur (…3), Kostur Złotego Słońca (…4, epicki).

    python -B swiat/postacie/bronie_gladkie_dzungla_mag.py [wszystko] [--tylko id1,id2]

Wyniki (wynik/bronie_gladkie/): <id>.glb, dzungla_mag_<nazwa>_plansza.jpg (osobna plansza broni: ikona | przód | 3/4 |
Kot-Mag w spoczynku | Kot-Mag w ataku), dzungla_mag_plansza.jpg (zbiorcza), dzungla_mag_wdrozenie.json (GLB, chwyt,
rodzaj, trójkąty, kontrola), dzungla_mag_trojkaty.json, dzungla_mag_kontrola.json.
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402

WYNIK = BG.WYNIK
SKRYPT = os.path.join(TU, "bronie_gladkie_dzungla_mag_blender.py")
CACHE = os.path.join(tempfile.gettempdir(), "gladkie_dzmag_rendery")
_r = BG._r
OBRYS_PX = BG.OBRYS_PX


def _ujecia():
    return [{"nazwa": "przod", "obrot": (0, 0, -38), "kamera": (0.0, 0.15, 1.0)},
            {"nazwa": "bok", "obrot": (0, 80, -38), "kamera": (0.0, 0.15, 1.0)},
            {"nazwa": "trzy_czwarte", "obrot": (-30, -40, -32), "kamera": (0.0, 0.1, 1.0)}]


def _pt(S, x, y, z=0.0):
    return [_r(S.x(x)), _r(S.y(y)), _r(z)]


def _poly(S, pts):
    return [[_r(S.x(x)), _r(S.y(y))] for x, y in pts]


def _elipsa(S, cx, cy, ax, ay, n=12):
    return _poly(S, [(cx + ax * math.cos(2 * math.pi * k / n), cy + ay * math.sin(2 * math.pi * k / n))
                     for k in range(n)])


def _lens(S, linia, wmax, probki=1):
    """Wrzeciono (włókno) wokół linii (px): szerokość 0 na końcach, wmax w środku; wielokąt w studach."""
    import numpy as np
    P = BG.chaikin(np.array(linia, float), probki)
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = d / d[-1]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    w = wmax * np.sin(np.pi * t) ** 0.8
    L = P + N * w[:, None]
    Rr = P - N * w[:, None]
    pts = [tuple(p) for p in L] + [tuple(p) for p in Rr[::-1][1:-1]]
    return _poly(S, pts)


def _plama(nazwa, pts, ton, kula, wys=0.011, podz=0):
    return {"typ": "plama", "nazwa": nazwa, "punkty": pts, "kula": [_r(v) for v in kula], "ton": ton, "wys": wys,
            "glebokosc": 0.014, "podz": podz, "bez_decymacji": True}


def _oplot(S, x_px, y_gora, y_dol, rmax, ton="sznurek", ton_cien="sznurek_cien", obroty=0.85):
    """Skośny splot sznurka u nasady: ciemny rdzeń (bryła obrotowa) i dwa paski sznurka wijące się w przeciwne strony
    (na przodzie krzyżują się w „X” jak na ikonie)."""
    X0, yt, yb = S.x(x_px), S.y(y_gora), S.y(y_dol)

    def rb(u):
        return rmax * (0.74 + 0.26 * math.sin(math.pi * u) ** 0.7)
    prof = [(0.0, yb)] + [(_r(rb(u / 8.0) * 0.97), _r(yb + (yt - yb) * u / 8.0)) for u in range(9)] + [(0.0, yt)]
    czesci = [{"typ": "obrot", "nazwa": "rdzen oplotu", "profil": [[_r(r), _r(y)] for r, y in prof],
               "srodek": [_r(X0), 0.0, 0.0], "segm": 14, "ton": ton_cien, "bez_decymacji": True}]
    for k in (1, -1):
        pk, a, b = [], [], []
        N = 17
        for i in range(N):
            u = i / (N - 1.0)
            th = k * (u - 0.5) * 2 * math.pi * obroty
            rho = rb(u) + 0.01
            pk.append([_r(X0 + rho * math.sin(th)), _r(yb + (yt - yb) * u), _r(rho * math.cos(th))])
            a.append(0.036)
            b.append(0.026)
        czesci.append({"typ": "loft", "nazwa": "sznurek %+d" % k, "punkty": pk, "a": a, "b": b, "n": 2.2, "segm": 6,
                       "szer": (0, 1, 0), "konce": ["plaski", "plaski"], "ton": ton, "bez_decymacji": True})
    return czesci


def _os_prawa(alfa, y0, y1, xmax):
    """Prawa krawędź sylwetki drzewca wiersz po wierszu (mediana kroczącą odrzuca sęki), grubość z lewej krawędzi."""
    import numpy as np
    ys = np.arange(y0, y1 + 1)
    Rr = np.array([np.nonzero(alfa[y, :xmax])[0].max() for y in ys], float)
    pad = np.pad(Rr, 15, mode="edge")
    Rm = np.array([np.median(pad[i:i + 31]) for i in range(len(Rr))])
    return ys.astype(float), BG.wygladz(Rm, 9)


# =========================================================================== Kokosowa Laska
def kokosowa_laska():
    """Orzech kokosowy: ciemnobrązowa kula z jaśniejszymi włóknami i ciemnymi kreskami wzdłuż południków, cętkami
    (kropkami) po prawej, dwoma owalnymi oczkami u góry i pęknięciem w kształcie ostrej błyskawicy (kontur z maski
    rdzenia na ikonie: biały rdzeń + turkusowy obrys). Pod kulą skośny splot sznurka, kręte drzewce z sękiem
    (linia środkowa i grubość z ikony). Poświata z ikony to efekt, nie geometria. Chwyt w 41% wysokości od dołu."""
    import cv2
    import numpy as np
    im = BG.ikona("Bron_Dzungla2_Mag")
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    L_px = y_dol - y_top
    s = 2.5 / float(L_px)
    y_g = y_dol - 0.41 * L_px
    mn, mx = [], []
    for y in range(230, 340, 5):
        xs = np.nonzero(alfa[y])[0]
        mn.append(xs.min())
        mx.append(xs.max())
    x0k, x1k = float(np.percentile(mn, 10)), float(np.percentile(mx, 90))
    cxk = (x0k + x1k) / 2.0
    rk = (x1k - x0k) / 2.0 - OBRYS_PX * 0.7
    cyk = y_top + OBRYS_PX * 0.7 + rk * 1.03
    # drzewce: lewa krawędź + grubość z sylwetki (sęk po prawej pominięty), środek wiersz po wierszu
    y_w0, y_w1 = 424, y_dol - 6
    ys, L, ws = [], [], []
    for y in range(y_w0, y_w1 + 1):
        xs = np.nonzero(alfa[y, :430])[0]
        ys.append(y)
        L.append(float(xs.min()))
        ws.append(float(xs.max() - xs.min()))
    ys, L, ws = np.array(ys, float), np.array(L), np.array(ws)
    w_med = float(np.median(ws[(ys > 530) & (ys < 700)]))
    ws = np.minimum(ws, w_med)
    xs_c = BG.wygladz(L + ws / 2.0, 15)
    ws = BG.wygladz(ws, 15)
    gx = float(np.interp(y_g, ys, xs_c))
    S = BG.Skala(s, gx, y_g)
    R = rk * s
    sy = 1.03
    Xk, Yk = S.x(cxk), S.y(cyk)
    kula = (Xk, Yk, R, sy)
    pkt, rr = [], []
    for i in list(range(len(ys) - 1, 0, -14)) + [0]:
        pkt.append(S.p(xs_c[i], ys[i]))
        rr.append(_r(max(0.06, S.d(ws[i] / 2.0 - OBRYS_PX * 0.6) * 1.12)))
    pkt.append(S.p(xs_c[0] - 2, 376))
    rr.append(rr[-1])
    czesci = [{"typ": "loft", "nazwa": "drzewce", "punkty": pkt, "a": rr, "b": [_r(r * 0.94) for r in rr], "n": 2.0,
               "segm": 12, "szer": (0, 0, 1), "konce": ["plaski", "kopula"], "ton": "drewno",
               "tony": [{"ton": "drewno_jasne", "kat": [245, 285]}, {"ton": "drewno_ciemne", "kat": [60, 120]},
                        {"ton": "ciecie", "koniec": True, "t": [0.0, 0.3]}],
               "waga_budzetu": 1.0}]
    wyst = [(int(np.nonzero(alfa[y, :430])[0].max()), y) for y in range(456, 520)]
    xs_s, ys_s = max(wyst)
    czesci.append({"typ": "loft", "nazwa": "sek", "punkty": [S.p(float(np.interp(516, ys, xs_c)), 516),
                                                              S.p((float(np.interp(496, ys, xs_c)) + xs_s) / 2.0, 496),
                                                              S.p(xs_s - OBRYS_PX * 0.8, ys_s + 4)],
                   "a": [0.045, 0.036, 0.028], "b": [0.042, 0.034, 0.027], "n": 2.0, "segm": 10, "szer": (0, 0, 1),
                   "konce": ["plaski", "kopula"], "ton": "drewno", "tony": [{"ton": "drewno_jasne", "kat": [245, 285]}]})
    czesci += _oplot(S, xs_c[0], 372, 423, 0.14)
    # kula: 12 pierścieni, ciemniejszy spód (granica na równoleżniku)
    prof_k = []
    for a in np.linspace(-90.0, 90.0, 13):
        t = math.radians(a)
        prof_k.append((R * math.cos(t), R * sy * math.sin(t)))
    prof_k[0] = (0.0, prof_k[0][1])
    prof_k[-1] = (0.0, prof_k[-1][1])
    czesci.append({"typ": "obrot", "nazwa": "kokos", "profil": [[_r(r), _r(y)] for r, y in prof_k],
                   "srodek": [_r(Xk), _r(Yk), 0.0], "segm": 32, "ton": "kokos",
                   "tony": [{"ton": "kokos_ciemny", "seg": [0, 1.5]}], "bez_decymacji": True})
    # detale na kuli (płaskie wielokąty z widoku z przodu, rzutowane na kulę); współrzędne z ikony (px)
    zoom = lambda zx, zy: (270 + zx / 4.0, 180 + zy / 4.0)  # noqa: E731 — kadr powiększony 4× użyty przy odczycie
    jasne = [([(262, 196), (228, 262), (208, 330)], 11), ([(178, 332), (180, 395), (205, 460)], 10),
             ([(232, 560), (250, 625), (280, 690)], 9), ([(572, 250), (598, 325), (622, 405)], 11),
             ([(648, 300), (688, 385), (704, 470)], 10), ([(536, 420), (552, 500), (540, 590)], 9),
             ([(300, 230), (285, 300), (290, 370)], 8), ([(420, 560), (440, 620), (470, 670)], 8)]
    for n, (lin, w) in enumerate(jasne):
        czesci.append(_plama("wlokno %d" % n, _lens(S, [zoom(*p) for p in lin], w / 4.0 * 1.5), "kokos_jasny", kula))
    ciemne = [[(160, 500), (190, 560), (238, 622)], [(620, 500), (603, 580), (582, 650)],
              [(215, 230), (190, 300), (176, 360)], [(556, 255), (580, 330), (604, 410)]]
    for n, lin in enumerate(ciemne):
        czesci.append(_plama("kreska %d" % n, _lens(S, [zoom(*p) for p in lin], 2.4), "kokos_ciemny", kula))
    for n, (zx, zy) in enumerate(((690, 440), (718, 478), (676, 486), (702, 520), (730, 548), (668, 548), (694, 580),
                                  (716, 612), (676, 628))):
        px, py = zoom(zx, zy)
        czesci.append(_plama("cetka %d" % n, _elipsa(S, px, py, 4.6, 4.6, 8), "kokos_ciemny", kula))
    for n, (px, py) in enumerate(((357, 214), (397, 212))):
        czesci.append(_plama("oczko obrys %d" % n, _elipsa(S, px, py, 15, 8.4, 12), "kokos_ciemny", kula, 0.011))
        czesci.append(_plama("oczko %d" % n, _elipsa(S, px, py, 11, 5.0, 12), "kokos_oczko", kula, 0.016))
    # pęknięcie: ostra błyskawica z maski rdzenia ikony (wierzchołki z approxPolyDP), obrys turkusowy z dylatacji
    rdzen = [(375, 222), (367, 245), (365, 258), (368, 268), (367, 284), (349, 306), (356, 309), (358, 315),
             (356, 322), (384, 373), (371, 338), (366, 317), (375, 311), (392, 288), (372, 263), (373, 240)]
    m = np.zeros((alfa.shape[0], alfa.shape[1]), np.uint8)
    cv2.fillPoly(m, [np.array(rdzen, np.int32)], 1)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    c, _h = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    obrys = cv2.approxPolyDP(max(c, key=cv2.contourArea), 1.2, True)[:, 0, :]
    czesci.append(_plama("pekniecie obrys", _poly(S, [tuple(p) for p in obrys.astype(float)]), "szczelina_obwod",
                         kula, 0.013, podz=1))
    czesci.append(_plama("pekniecie", _poly(S, rdzen), "szczelina", kula, 0.026, podz=1))
    paleta = {"drewno": "8C5538", "drewno_jasne": "B27849", "drewno_ciemne": "5E3626", "ciecie": "CFA070",
              "kokos": "6E4A38", "kokos_jasny": "98694A", "kokos_ciemny": "432B29", "kokos_oczko": "7C4A3A",
              "sznurek": "C9A168", "sznurek_cien": "8E6C4E", "szczelina": "F2FFFF", "szczelina_obwod": "3FB8C0"}
    return {"id": "dzungla_kokosowa_laska", "klucz": "Bron_Dzungla2_Mag", "paleta": paleta, "budzet": 4400,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": _ujecia()}


# =========================================================================== Kij do Selfie
def kij_do_selfie():
    """Teleskopowy kij do selfie: gruba gumowa rączka z niebieskimi obręczami, dwa człony stali z ciemnymi
    kołnierzami, ciemne złącze, telefon (zaokrąglona płyta z obiektywem) w „X” klamry i niebieski kryształ
    (sześciokątny graniastosłup ze szpicem) przed nim. Poświata z ikony to efekt. Chwyt w 38% wysokości od dołu —
    ręka obejmuje górę rączki i kołnierz (kij trzyma się za rączkę)."""
    import numpy as np
    im = BG.ikona("Bron_Dzungla1_Mag")
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    L_px = y_dol - y_top
    s = 2.5 / float(L_px)
    y_g = y_dol - 0.38 * L_px
    cx = float(np.mean([(np.nonzero(alfa[y])[0].min() + np.nonzero(alfa[y])[0].max()) / 2.0 for y in range(400, 700, 20)]))
    S = BG.Skala(s, cx, y_g)
    P = lambda y, z=0.0: S.p(cx, y, z)  # noqa: E731
    czesci = [
        {"typ": "loft", "nazwa": "raczka", "punkty": [P(y) for y in (712, 700, 692, 688, 640, 580, 566, 560, 552)],
         "a": [0.09] * 9, "b": [0.09] * 9, "n": 2.0, "segm": 14, "szer": (0, 0, 1), "konce": ["kopula", "plaski"],
         "kopula": 0.9, "ton": "gumka",
         "tony": [{"ton": "gumka_jasna", "kat": [245, 285]}, {"ton": "gumka_ciemna", "kat": [60, 120]},
                  {"ton": "niebieski", "t": [0.0, 0.13]}, {"ton": "niebieski", "t": [0.9, 1.0]}]},
        {"typ": "loft", "nazwa": "czlon dolny", "punkty": [P(552), P(468)], "a": 0.058, "b": 0.058, "n": 2.0,
         "segm": 12, "szer": (0, 0, 1), "konce": ["plaski", "plaski"], "ton": "stal",
         "tony": [{"ton": "stal_jasna", "kat": [245, 285]}, {"ton": "stal_cien", "kat": [60, 120]}]},
        {"typ": "loft", "nazwa": "czlon gorny", "punkty": [P(470), P(388)], "a": 0.046, "b": 0.046, "n": 2.0,
         "segm": 12, "szer": (0, 0, 1), "konce": ["plaski", "plaski"], "ton": "stal",
         "tony": [{"ton": "stal_jasna", "kat": [245, 285]}, {"ton": "stal_cien", "kat": [60, 120]}]},
        {"typ": "loft", "nazwa": "zlacze", "punkty": [P(392), P(338)], "a": 0.11, "b": 0.085, "n": 3.0, "segm": 14,
         "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "zlacze",
         "tony": [{"ton": "zlacze_jasne", "ny": [0.55, 1.0]}]}]
    for y, r in ((546, 0.098), (466, 0.074)):                      # kołnierze
        prof = [(0.0, -0.022), (r - 0.015, -0.022), (r, -0.012), (r, 0.012), (r - 0.015, 0.022), (0.0, 0.022)]
        czesci.append({"typ": "obrot", "nazwa": "kolnierz", "profil": [[_r(a), _r(b)] for a, b in prof],
                       "srodek": [_r(S.x(cx)), _r(S.y(y)), 0.0], "segm": 16, "ton": "stal_ciemna"})
    # telefon: płyta o zaokrąglonych rogach (profil szerokości = prostokąt z promieniem narożnika). Poprawka 3.12.2026
    # (Karol: „telefonu nie widać — szare bryły”): jasna obudowa jak na ikonie, wymiary z ikony (x 300–465, y 238–335),
    # cieńsza, na licu ekran z odblaskiem; kryształ wyżej, nad telefonem, żeby nie dzielił go na dwie bryły
    xc, yc = 382.5, 286.0
    hx_px, hy_px = 81.0, 47.0
    hx, hy, rc, zb = hx_px * s, hy_px * s, 0.05, 0.034
    xs = [hx * math.cos(math.pi * i / 12.0) for i in range(13)]
    pk, a = [], []
    for x in xs:
        d = abs(x) - (hx - rc)
        h = hy if d <= 0 else (hy - rc) + math.sqrt(max(0.0, rc * rc - d * d))
        pk.append([_r(S.x(xc) + x), _r(S.y(yc)), 0.0])
        a.append(_r(max(0.02, h)))
    czesci.append({"typ": "loft", "nazwa": "telefon", "punkty": pk, "a": a, "b": zb, "n": 5.0, "segm": 32,
                   "szer": (0, 1, 0), "konce": ["kopula", "kopula"], "kopula": 0.9, "ton": "telefon_ciemny",
                   "tony": [{"ton": "telefon", "kat": [50, 130]}, {"ton": "telefon_jasny", "kat": [60, 120],
                                                                   "t": [0.55, 0.95]}], "bez_decymacji": True})
    # ekran: szyba na licu (lewa ramka szersza — kamerka jak na ikonie), u góry jaśniejsza
    sx0, sx1, hy_e = xc - hx_px + 19, xc + hx_px - 9, (hy_px - 9) * s
    czesci.append({"typ": "loft", "nazwa": "ekran", "punkty": [[_r(S.x(sx0 + (sx1 - sx0) * f)), _r(S.y(yc)), _r(zb - 0.001)]
                                                              for f in (0.0, 0.25, 0.5, 0.75, 1.0)],
                   "a": _r(hy_e), "b": 0.006, "n": 6.0, "segm": 20, "szer": (0, 1, 0), "konce": ["plaski", "plaski"],
                   "ton": "ekran", "tony": [{"ton": "ekran_jasny", "y": [_r(S.y(yc) + hy_e * 0.25), 9.0]},
                                            {"ton": "telefon_ciemny", "koniec": True}], "bez_decymacji": True})
    # odblask: dwa skośne jasne pasy na szybie (szeroki z lewej, wąski z prawej — poza klamrą i kryształem)
    for x0, x1, pol in ((319, 339, 0.02), (424, 444, 0.011)):
        pk = [[_r(S.x(x0 + (x1 - x0) * f)), _r(S.y(yc + (hy_px - 13) * (1 - 2 * f))), _r(zb + 0.0055)]
              for f in (0.0, 0.5, 1.0)]
        czesci.append({"typ": "loft", "nazwa": "odblask", "punkty": pk, "a": 0.002, "b": pol, "n": 4.0, "segm": 8,
                       "szer": (0, 0, 1), "konce": ["plaski", "plaski"], "ton": "odblask", "bez_decymacji": True})
    czesci.append({"typ": "obrot", "nazwa": "obiektyw", "srodek": [_r(S.x(xc - hx_px + 9)), _r(S.y(yc)), _r(zb - 0.002)],
                   "rot": (90, 0, 0), "segm": 10, "ton": "obiektyw",
                   "profil": [[0.0, 0.009], [0.012, 0.009], [0.017, 0.004], [0.019, -0.004]],
                   "tony": [{"ton": "szkielko", "seg": [0, 0.5]}]})
    # kryształ: sześciokątny graniastosłup ze szpicem, lekko spłaszczony w głąb
    rk = 0.1
    czesci.append({"typ": "obrot", "nazwa": "krysztal", "srodek": [_r(S.x(373)), 0.0, 0.06], "segm": 6, "skala": (1, 1, 0.72),
                   "profil": [[0.0, _r(S.y(266))], [_r(rk), _r(S.y(252))], [_r(rk), _r(S.y(200))], [0.0, _r(S.y(150))]],
                   "ton": "krysztal", "bez_decymacji": True,
                   "tony": [{"ton": "krysztal_jasny", "seg": [2, 2.5]}],
                   "kropki": [{"kier": [-0.8, 0.2, 0.6], "r": 50, "ton": "krysztal_jasny"},
                              {"kier": [0.85, 0.1, 0.35], "r": 40, "ton": "krysztal_ciemny"}]})
    # klamra „X”: dwa paski przez przód telefonu, łukiem nad krawędzią kryształu
    for (x0, x1) in ((342, 414), (414, 342)):
        pts = [(x0, 232, 0.07), (x0 + (x1 - x0) * 0.25, 260, 0.118), (378, 288, 0.142 + (0.01 if x0 > x1 else 0.0)),
               (x0 + (x1 - x0) * 0.75, 316, 0.118), (x1, 336, 0.07)]
        czesci.append({"typ": "loft", "nazwa": "klamra", "punkty": [S.p(x, y, z) for x, y, z in pts],
                       "a": 0.03, "b": 0.04, "n": 2.4, "segm": 8, "szer": (0, 0, 1), "konce": ["kopula", "kopula"],
                       "ton": "klamra", "tony": [{"ton": "klamra_jasna", "kat": [300, 360]}], "bez_decymacji": True})
    paleta = {"gumka": "4E4C56", "gumka_jasna": "6C6872", "gumka_ciemna": "38333F", "niebieski": "4A92D2",
              "stal": "A5A8B5", "stal_jasna": "D4D9E0", "stal_cien": "74708C", "stal_ciemna": "45454F",
              "zlacze": "4A4A58", "zlacze_jasne": "767C88", "telefon": "E4ECF2", "telefon_ciemny": "A3AEBE",
              "telefon_jasny": "F6FBFF", "obiektyw": "2C2E36", "szkielko": "5E7E9C", "ekran": "5AA6DC",
              "ekran_jasny": "8CCDF0", "odblask": "FAFEFF", "klamra": "585D68",
              "klamra_jasna": "86909A", "krysztal": "38B4EC", "krysztal_jasny": "A6F0F6", "krysztal_ciemny": "1C66A4"}
    return {"id": "dzungla_kij_do_selfie", "klucz": "Bron_Dzungla1_Mag", "paleta": paleta, "budzet": 4000,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": _ujecia()}


# =========================================================================== Papuzi Kostur
def _pioro(S, baza, mid, czubek, wmax, z, ton_a, ton_b, t_zm, nazwa):
    """Pióro: spłaszczone wrzeciono wzdłuż krzywej Béziera (baza → czubek), dwa tony (nasada / koniec)."""
    import numpy as np
    b0, b1, b2 = (np.array(v, float) for v in (baza, mid, czubek))
    ts = np.linspace(0.0, 1.0, 8)
    pts = [(1 - t) ** 2 * b0 + 2 * (1 - t) * t * b1 + t * t * b2 for t in ts]
    d = np.array([S.x(b2[0]) - S.x(b0[0]), S.y(b2[1]) - S.y(b0[1])])
    d /= np.linalg.norm(d)
    prof = [0.3, 0.78, 1.0, 1.0, 0.92, 0.74, 0.44, 0.14]
    return {"typ": "loft", "nazwa": nazwa, "punkty": [S.p(p[0], p[1], z) for p in pts],
            "a": [_r(wmax * s_ * S.s) for s_ in prof], "b": 0.015, "n": 2.0, "segm": 8,
            "szer": (-float(d[1]), float(d[0]), 0.0), "konce": ["plaski", "kopula"], "ton": ton_a,
            "tony": [{"ton": ton_b, "t": [t_zm, 1.0]}]}


def papuzi_kostur():
    """Drewniana obręcz (łuk z gałęzi z sękiem) ze złotym jajem w środku, skośny splot sznurka u nasady obręczy,
    pięć kolorowych piór (dwa po lewej, trzy po prawej) i kręte drzewce z sękiem (linia środkowa i grubość z ikony).
    Kremowa poświata w obręczy z ikony to efekt, nie geometria — jajo wisi w środku obręczy. Chwyt w 41% wysokości."""
    import numpy as np
    im = BG.ikona("Bron_Dzungla3_Mag")
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    L_px = y_dol - y_top
    s = 2.5 / float(L_px)
    y_g = y_dol - 0.41 * L_px
    ys, Rr = _os_prawa(alfa, 405, y_dol - 6, 400)
    w = 43.0
    xs_c = Rr - w / 2.0
    gx = float(np.interp(y_g, ys, xs_c))
    S = BG.Skala(s, gx, y_g)
    pkt, rr = [], []
    for i in list(range(len(ys) - 1, 0, -14)) + [0]:
        pkt.append(S.p(xs_c[i], ys[i]))
        rr.append(_r(max(0.06, S.d(w / 2.0 - OBRYS_PX * 0.6) * 1.1)))
    pkt.append(S.p(xs_c[0] + 4, 372))
    rr.append(rr[-1])
    czesci = [{"typ": "loft", "nazwa": "drzewce", "punkty": pkt, "a": rr, "b": [_r(r * 0.94) for r in rr], "n": 2.0,
               "segm": 12, "szer": (0, 0, 1), "konce": ["plaski", "kopula"], "ton": "drewno",
               "tony": [{"ton": "drewno_jasne", "kat": [245, 285]}, {"ton": "drewno_ciemne", "kat": [60, 120]},
                        {"ton": "ciecie", "koniec": True, "t": [0.0, 0.3]}]},
              {"typ": "loft", "nazwa": "sek", "punkty": [S.p(float(np.interp(552, ys, xs_c)) + 5, 552),
                                                          S.p(float(np.interp(538, ys, xs_c)) + 14, 536),
                                                          S.p(float(np.interp(530, ys, xs_c)) + 22, 524)],
               "a": [0.05, 0.04, 0.03], "b": [0.046, 0.038, 0.028], "n": 2.0, "segm": 10, "szer": (0, 0, 1),
               "konce": ["plaski", "kopula"], "ton": "drewno"}]
    # obręcz: łuk 320° (przerwa u dołu zakryta splotem)
    cxr, cyr, Rr_px = 377.0, 267.0, 84.0
    Rs = Rr_px * s
    pr = []
    for k in range(17):
        th = math.radians(-70 + 20 * k)
        pr.append([_r(S.x(cxr) + Rs * math.cos(th)), _r(S.y(cyr) + Rs * math.sin(th)), 0.0])
    czesci.append({"typ": "loft", "nazwa": "obrecz", "punkty": pr, "a": 0.072, "b": 0.066, "n": 2.0, "segm": 12,
                   "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "ton": "pierscien",
                   "tony": [{"ton": "pierscien_ciemny", "kat": [250, 290]}, {"ton": "pierscien_jasny", "kat": [70, 110]}]})
    # kremowa tarcza w obręczy (poprawka 3.12.2026, Karol: „brakuje kremowej tarczy, złote jajo wisi w powietrzu”):
    # płaski dysk do wewnętrznej krawędzi obręczy, jaśniejszy w środku, ciemniejszy brzeg; jajo osadzone w nim
    R_d = Rs - 0.05
    czesci.append({"typ": "obrot", "nazwa": "tarcza obreczy", "srodek": [_r(S.x(cxr)), _r(S.y(cyr)), 0.0],
                   "rot": (90, 0, 0), "segm": 28, "ton": "krem", "bez_decymacji": True,
                   "profil": [[0.0, 0.032], [_r(R_d * 0.55), 0.031], [_r(R_d * 0.9), 0.025], [_r(R_d), 0.012],
                              [_r(R_d), -0.012], [_r(R_d * 0.9), -0.025], [_r(R_d * 0.55), -0.031], [0.0, -0.032]],
                   "tony": [{"ton": "krem_ciemny", "seg": [2, 4]}],
                   "kropki": [{"kier": [0, 1, 0], "r": 78, "ton": "krem_jasny"},
                              {"kier": [0, -1, 0], "r": 78, "ton": "krem_jasny"}]})
    czesci.append({"typ": "obrot", "nazwa": "sek obreczy", "srodek": [_r(S.x(456)), _r(S.y(284)), 0.058],
                   "rot": (90, 0, 0), "segm": 12, "ton": "pierscien_ciemny",
                   "profil": [[0.0, 0.02], [0.03, 0.02], [0.05, 0.008], [0.058, -0.012]],
                   "tony": [{"ton": "sek", "seg": [0, 0.5]}]})
    # jajo: bryła obrotowa o profilu jaja (węższe u góry), blik i ciemniejszy spód
    prof = []
    for a in np.linspace(-90, 90, 13):
        t = math.radians(a)
        prof.append((0.112 * math.cos(t) * (1 - 0.1 * math.sin(t)), 0.17 * math.sin(t)))
    prof[0] = (0.0, prof[0][1])
    prof[-1] = (0.0, prof[-1][1])
    czesci.append({"typ": "obrot", "nazwa": "jajo", "profil": [[_r(r), _r(y)] for r, y in prof],
                   "srodek": [_r(S.x(376)), _r(S.y(264)), 0.0], "segm": 20, "ton": "zloto", "bez_decymacji": True,
                   "tony": [{"ton": "zloto_ciemne", "ny": [-1.0, -0.55]}],
                   "kropki": [{"kier": [-0.5, 0.5, 0.7], "r": 32, "ton": "zloto_jasne"}]})
    czesci += _oplot(S, 377, 334, 408, 0.145, ton="sznurek", ton_cien="sznurek_cien")
    for n, (b, m, c, wm, z, ta, tb, tz) in enumerate((
            ((350, 376), (306, 402), (262, 440), 20, 0.035, "pioro_pom", "pioro_zolty", 0.3),
            ((352, 388), (336, 440), (312, 497), 17, 0.02, "pioro_czerw", "pioro_czerw_jasny", 0.55),
            ((408, 372), (424, 430), (434, 498), 17, -0.012, "pioro_roz", "pioro_roz_jasny", 0.55),
            ((412, 380), (432, 445), (455, 512), 20, 0.02, "pioro_nieb", "pioro_nieb_jasny", 0.5),
            ((418, 378), (478, 418), (516, 488), 20, 0.045, "pioro_pom", "pioro_zolty", 0.3))):
        czesci.append(_pioro(S, b, m, c, wm, z, ta, tb, tz, "pioro %d" % n))
    paleta = {"drewno": "96624A", "drewno_jasne": "B8805A", "drewno_ciemne": "6A4236", "ciecie": "CFA070",
              "pierscien": "A87248", "pierscien_jasny": "C89860", "pierscien_ciemny": "6E4A36", "sek": "5A382C",
              "zloto": "EEB83E", "zloto_jasne": "FCEFA0", "zloto_ciemne": "B27425",
              "sznurek": "D0A874", "sznurek_cien": "8E6C4E",
              "pioro_zolty": "F6CD50", "pioro_pom": "E8923A", "pioro_czerw": "D64240", "pioro_czerw_jasny": "E8704E",
              "pioro_roz": "CC5272", "pioro_roz_jasny": "E88AA0", "pioro_nieb": "4570D0", "pioro_nieb_jasny": "7E9CE8",
              "krem": "FBEDC2", "krem_jasny": "FFF9E6", "krem_ciemny": "E6CF96"}
    return {"id": "dzungla_papuzi_kostur", "klucz": "Bron_Dzungla3_Mag", "paleta": paleta, "budzet": 4400,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": _ujecia()}


# =========================================================================== Kostur Złotego Słońca (epicki)
def kostur_slonca():
    """Całość ze złota: smukły trzon z gałką na końcu, pierścieniem i kołnierzem u góry, złota obręcz z zielonym
    szmaragdem (kopuła z jasnym blikiem), osiem płaskich piramid-promieni wokół obręczy jak słońce. Poświata
    z ikony to efekt. Chwyt w 41% wysokości od dołu."""
    import numpy as np
    im = BG.ikona("Bron_Dzungla4_Mag")
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    L_px = y_dol - y_top
    s = 2.5 / float(L_px)
    y_g = y_dol - 0.41 * L_px
    cx = 380.0
    S = BG.Skala(s, cx, y_g)
    bryla = [(754, .05), (748, .095), (738, .122), (726, .125), (714, .105), (708, .084), (704, .098), (694, .104),
             (689, .09), (686, .058), (472, .058), (468, .072), (462, .094), (448, .096), (424, .094), (416, .106),
             (410, .14), (402, .152), (392, .152), (386, .14), (380, .1)]
    czesci = [{"typ": "loft", "nazwa": "trzon", "punkty": [S.p(cx, y) for y, _r_ in bryla],
               "a": [r for _y, r in bryla], "b": [r for _y, r in bryla], "n": 2.0, "segm": 14, "szer": (0, 0, 1),
               "konce": ["plaski", "plaski"], "ton": "zloto",
               "tony": [{"ton": "zloto_jasne", "kat": [245, 290]}, {"ton": "zloto_ciemne", "kat": [60, 115]}]}]
    Cx, Cy = S.x(377.5), S.y(290)
    Rc = 69.0 * s
    tor = [(Rc + 0.05 * math.cos(math.radians(a)), 0.05 * math.sin(math.radians(a))) for a in range(0, 361, 45)]
    czesci.append({"typ": "obrot", "nazwa": "obrecz", "profil": [[_r(r), _r(y)] for r, y in tor],
                   "srodek": [_r(Cx), _r(Cy), 0.0], "rot": (90, 0, 0), "skala": (1.0, 1.2, 1.0), "segm": 24,
                   "ton": "zloto", "tony": [{"ton": "zloto_jasne", "ny": [0.5, 1.0]},
                                            {"ton": "zloto_ciemne", "ny": [-1.0, -0.5]}], "bez_decymacji": True})
    dome = [(0.0, 0.13), (0.09, 0.126), (0.16, 0.112), (0.215, 0.085), (0.248, 0.05), (0.262, 0.01), (0.262, -0.03),
            (0.0, -0.03)]
    czesci.append({"typ": "obrot", "nazwa": "szmaragd", "profil": [[_r(r), _r(y)] for r, y in dome],
                   "srodek": [_r(Cx), _r(Cy), 0.0], "rot": (90, 0, 0), "segm": 36, "ton": "szmaragd",
                   "tony": [{"ton": "szmaragd_ciemny", "seg": [4, 6.5]}],
                   "kropki": [{"kier": [-0.45, 0.7, -0.55], "r": 22, "ton": "szmaragd_jasny"}],
                   "bez_decymacji": True})
    for k in range(8):
        ph = 45.0 * k
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        czesci.append({"typ": "obrot", "nazwa": "promien %d" % k, "profil": [[0.115, 0.0], [0.0, 0.22]],
                       "srodek": [_r(Cx + c * 0.3), _r(Cy + sn * 0.3), 0.0], "rot": (0, 0, ph - 90), "skala": (1.0, 1.0, 0.55),
                       "segm": 4, "ton": "zloto",
                       "tony": [{"ton": "zloto_jasne", "n": [-0.6, 0.6, 0.5, 0.3]}], "bez_decymacji": True})
    paleta = {"zloto": "F2B93E", "zloto_jasne": "FBE48A", "zloto_ciemne": "C58A2E", "szmaragd": "4EAA6E",
              "szmaragd_jasny": "9ADCAC", "szmaragd_ciemny": "2F7F52"}
    return {"id": "dzungla_kostur_slonca", "klucz": "Bron_Dzungla4_Mag", "paleta": paleta, "budzet": 4000,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s, "ujecia": _ujecia()}


# =========================================================================== katalog
BRONIE = {"dzungla_kij_do_selfie": kij_do_selfie, "dzungla_kokosowa_laska": kokosowa_laska,
          "dzungla_papuzi_kostur": papuzi_kostur, "dzungla_kostur_slonca": kostur_slonca}
# id → (klucz ikony, rodzaj chwytu, rodzaj broni) — jak bronie_dzungli.BRONIE
OPIS = {
    "dzungla_kij_do_selfie": ("Bron_Dzungla1_Mag", "drzewce", "kij_do_selfie"),
    "dzungla_kokosowa_laska": ("Bron_Dzungla2_Mag", "drzewce", "kostur"),
    "dzungla_papuzi_kostur": ("Bron_Dzungla3_Mag", "drzewce", "kostur"),
    "dzungla_kostur_slonca": ("Bron_Dzungla4_Mag", "drzewce", "kostur"),
}
NAZWY = {"dzungla_kij_do_selfie": "Kij do Selfie", "dzungla_kokosowa_laska": "Kokosowa Laska",
         "dzungla_papuzi_kostur": "Papuzi Kostur", "dzungla_kostur_slonca": "Kostur Złotego Słońca"}
AKTOR = {"aktor": "kot_mag", "chwyt": "drzewce", "klipy": ("idle", "chod", "atak"), "atak": ("atak", 9),
         "spoczynek": ("idle", 0), "kamera": (-0.7, 0.2, 0.85)}
AKTORZY = {i: dict(AKTOR) for i in OPIS}
# własne pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny), gdy rodzajowe wchodzi w ciało — dobrane
# przeszukaniem `pochylenie` (siatka 300 pochyleń × wszystkie klatki spoczynku, chodu i ataku Kota-Maga). Rodzajowe
# (0°, 5°) dla Papuziego Kostura: spoczynek +0,01, atak −0,02 (obręcz w głowie); dla Kostura Słońca: ±0,00 (promienie).
POCHYLENIE = {
    "dzungla_papuzi_kostur": (10.0, 0.0, -20.0, -30.0),   # spoczynek +0,17, chód +0,19, atak +0,08, ziemia +0,05
    "dzungla_kostur_slonca": (0.0, 10.0, -20.0, 0.0),      # spoczynek +0,13, chód +0,15, atak +0,12, ziemia +0,06
}


def zarejestruj(bg=None):
    """Wpisy do katalogów bronie_gladkie (BRONIE, AKTORZY, NAZWY, POCHYLENIE) — w pamięci procesu; wywołuje je
    bronie_gladkie._dolacz_krainy() przy imporcie (3.12.2026: Dżungla w grze)."""
    bg = bg or BG
    for i, f in BRONIE.items():
        bg.BRONIE[i] = f
        bg.AKTORZY[i] = AKTORZY[i]
        bg.NAZWY[i] = NAZWY[i]
        if i in POCHYLENIE:
            bg.POCHYLENIE[i] = POCHYLENIE[i]
    return bg


def krotka(i):
    return i.replace("dzungla_", "")


# =========================================================================== budowa, kontrola, plansze
def blender(opis, tmp):
    stary = BG.SKRYPT_BLENDERA
    BG.SKRYPT_BLENDERA = SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


def buduj(ids, tmp):
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    zarejestruj()
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    blender({"wyj": WYNIK, "tmp": tmp, "bronie": [BRONIE[i]() for i in ids]}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for i in ids:
        w = AKTORZY[i]
        p, kosc, R0, t0, _kor = BG.kot_z_bronia(i, klipy=w["klipy"])
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": wynik[i]["glb"],
                         "kosc": kosc, "R0": R0, "t0": t0, "klip": klip, "klatka": klatka, "kierunek": w["kamera"],
                         "tmp": tmp, "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760})
    blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    for i in ids:
        with open(os.path.join(CACHE, i + "_punkty.json"), "w", encoding="utf-8") as f:
            json.dump(wynik[i]["punkty"], f)
        for n in ("przod.png", "bok.png", "trzy_czwarte.png", "kot_spoczynek.jpg", "kot_atak.jpg"):
            shutil.copyfile(os.path.join(tmp, "%s_%s" % (i, n)), os.path.join(CACHE, "%s_%s" % (i, n)))
    return wynik


def szukaj_pochylenia(id_, n_pkt=600, pokaz=8):
    """Przeszukanie siatki pochyleń broni w łapie (do_przodu, na_zewnatrz, skret, wlasny) jak dla Miecza z Huby:
    najmniejszy odstęp od ciała w każdej klatce spoczynku, chodu i ataku Kota-Maga, ziemia ≥ 0. Zwraca listę
    (min odstęp, odchylenie od rodzajowego, pochylenie, {klip: odstęp}, ziemia) od najlepszej."""
    import itertools
    import numpy as np
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    zarejestruj()
    with open(os.path.join(CACHE, id_ + "_punkty.json"), encoding="utf-8") as f:
        punkty = json.load(f)
    w = AKTORZY[id_]
    p, kosc, _R0, _t0, (zaczep, pos, _ob) = BG.kot_z_bronia(id_, klipy=w["klipy"])
    druga = ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in BG.CIALO_KONTROLI + druga]
    P = np.asarray(punkty, float)
    if len(P) > n_pkt:
        P = P[np.linspace(0, len(P) - 1, n_pkt).astype(int)]
    klatki = []
    for kl in p.klipy:
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            klatki.append((kl.nazwa, KM._fk(p, KM._poza_klatki(p, kl, f))))
    baza = CH.POCHYLENIE_KOTA[w["chwyt"]][2]
    lapa = CH.RODZAJE[w["chwyt"]]["lapa"]
    wyniki = []
    for poch in itertools.product((0, 10, 20, 30), (0, 5, 10, 15, 20), (-20, 0, 20), (-60, -30, 0, 30, 60)):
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
                m = min(m, float(PW._odleglosc(b, (S - np.asarray(tk)) @ np.asarray(Rk)).min()))
            naj[nazwa] = m
        odch = sum(abs(a - b) for a, b in zip(poch, tuple(baza) + (0.0,) * (4 - len(baza))))
        mn = min(naj.values()) if ziemia >= 0.0 else -9.0
        wyniki.append((round(mn, 3), odch, tuple(poch), {k: round(v, 3) for k, v in naj.items()}, round(ziemia, 3)))
    wyniki.sort(key=lambda t: (-min(t[0], 0.1), t[1]))
    for wy in wyniki[:pokaz]:
        print(wy)
    return wyniki


def _wczytaj(nazwa):
    p = os.path.join(WYNIK, nazwa)
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _zapisz(nazwa, dane):
    with open(os.path.join(WYNIK, nazwa), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)


def _wiersz(im, dr, fn, fs, i, y0, K, KH, NAG, kontr, tr):
    from PIL import Image
    k = kontr[i]
    opis = "%s — %s trójkątów · odstęp od ciała: %s · ziemia ≥ %.2f" % (
        NAZWY[i], tr[i], ", ".join("%s %+.2f" % (n, v["odstep"]) for n, v in k.items()),
        min(v["ziemia"] for v in k.values()))
    dr.text((18, y0), opis, font=fs, fill="#ffffff")
    kom = [("ikona z UI", os.path.join(BG.FOLDER_IKON, OPIS[i][0] + ".png")),
           ("model — przód", os.path.join(CACHE, i + "_przod.png")),
           ("model — 3/4", os.path.join(CACHE, i + "_trzy_czwarte.png")),
           ("Kot-Mag — spoczynek", os.path.join(CACHE, i + "_kot_spoczynek.jpg")),
           ("Kot-Mag — atak", os.path.join(CACHE, i + "_kot_atak.jpg"))]
    for c, (podpis, sc) in enumerate(kom):
        x0 = c * K
        dr.rounded_rectangle((x0 + 6, y0 + NAG - 8, x0 + K - 6, y0 + NAG + KH + 20), radius=10, fill="#2c2540")
        dr.text((x0 + 16, y0 + NAG - 4), podpis, font=fn, fill="#cfc6e6")
        ob = Image.open(sc)
        BG._wklej(im, ob.convert("RGBA") if ob.mode in ("RGBA", "P", "LA") else ob.convert("RGB"),
                  x0 + 12, y0 + NAG + 22, K - 24, KH - 6)


def plansze(ids, kontr, tr, zbiorcza=True):
    """Osobna plansza każdej broni (dzungla_mag_<nazwa>_plansza.jpg) i zbiorcza (dzungla_mag_plansza.jpg)."""
    from PIL import Image, ImageDraw
    fn, fb, fs = BG._czcionki()
    pliki = {}
    for i in ids:
        K, KH, NAG = 440, 440, 44
        im = Image.new("RGB", (5 * K, 70 + KH + NAG + 70), "#1d1729")
        dr = ImageDraw.Draw(im)
        dr.text((18, 16), "%s — bronie gładkie z ikon UI (propozycja, próba tańszego modelu)" % NAZWY[i], font=fb,
                fill="#ffffff")
        _wiersz(im, dr, fn, fs, i, 70, K, KH, NAG, kontr, tr)
        zaczep, pos, rot = BG.korekta(i)
        dr.text((18, 70 + NAG + KH + 28), "chwyt: drzewce w prawej łapie, %s, obrót w łapie %s" % (
            zaczep, tuple(round(v, 1) for v in rot)), font=fn, fill="#cfc6e6")
        cel = os.path.join(WYNIK, "dzungla_mag_%s_plansza.jpg" % krotka(i))
        im.save(cel, quality=90)
        pliki[i] = cel
    if zbiorcza:
        wszystkie = [i for i in OPIS if i in kontr and i in tr and os.path.isfile(os.path.join(CACHE, i + "_przod.png"))]
        K, KH, NAG = 380, 380, 44
        im = Image.new("RGB", (5 * K, 70 + len(wszystkie) * (KH + NAG + 36) + 10), "#1d1729")
        dr = ImageDraw.Draw(im)
        dr.text((18, 16), "Dżungla — Mag: bronie gładkie z ikon UI (propozycja, próba tańszego modelu)", font=fb,
                fill="#ffffff")
        for r, i in enumerate(wszystkie):
            _wiersz(im, dr, fn, fs, i, 70 + r * (KH + NAG + 36), K, KH, NAG, kontr, tr)
        cel = os.path.join(WYNIK, "dzungla_mag_plansza.jpg")
        im.save(cel, quality=90)
        pliki["zbiorcza"] = cel
    return pliki


def wdrozenie(kontr, tr):
    """dzungla_mag_wdrozenie.json: GLB, chwyt (zaczep, pos, rot), rodzaj chwytu i broni, trójkąty, kontrola."""
    zarejestruj()
    bronie = {}
    for i in OPIS:
        if i not in kontr or i not in tr or not os.path.isfile(os.path.join(WYNIK, i + ".glb")):
            continue
        zaczep, pos, rot = BG.korekta(i)
        klucz, chwyt, rodzaj = OPIS[i]
        bronie[i] = {"nazwa": NAZWY[i], "klasa": "mag", "ikona_ui": "assets/processed/ZestawyIkony/%s.png" % klucz,
                     "glb": "swiat/postacie/wynik/bronie_gladkie/%s.glb" % i,
                     "zastepuje": "swiat/postacie/wynik/bronie_dzungli/przedmioty/%s.glb" % i,
                     "chwyt": chwyt, "rodzaj": rodzaj,
                     "kot": {"zaczep": zaczep, "pos": [round(v, 4) for v in pos], "rot": [round(v, 3) for v in rot],
                             "pochylenie_wlasne": list(POCHYLENIE[i]) if i in POCHYLENIE else None},
                     "trojkaty": tr[i], "kontrola": kontr[i],
                     "punkt_chwytu": "(0, 0, 0) siatki = środek pięści; oś broni +Y, lico +Z (konwencja chwyty.py)"}
    d = {"status": "propozycja", "metoda": "swiat/postacie/bronie_gladkie.py (+ bronie_gladkie_dzungla_mag.py)",
         "kraina": "dzungla", "klasa": "mag", "modul_krainy": "swiat/postacie/bronie_dzungli.py",
         "rejestracja": "from swiat.postacie.bronie_gladkie_dzungla_mag import zarejestruj; zarejestruj()  "
                        "(BG.BRONIE/AKTORZY/NAZWY/POCHYLENIE)",
         "do_zrobienia": [i for i in OPIS if i not in bronie], "bronie": bronie}
    _zapisz("dzungla_mag_wdrozenie.json", d)


def wszystko(ids, tmp):
    wynik = buduj(ids, tmp)
    kontr, tr = _wczytaj("dzungla_mag_kontrola.json"), _wczytaj("dzungla_mag_trojkaty.json")
    for i in ids:
        kontr[i] = BG.kontrola(i, wynik[i]["punkty"])
        tr[i] = wynik[i]["trojkaty"]
    _zapisz("dzungla_mag_kontrola.json", kontr)
    _zapisz("dzungla_mag_trojkaty.json", tr)
    pliki = plansze(ids, kontr, tr)
    wdrozenie(kontr, tr)
    return pliki, kontr, tr


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    t0 = time.time()
    if argv and argv[0] == "pochylenie":
        for i in ids:
            print(i)
            szukaj_pochylenia(i)
        print("%.0f s" % (time.time() - t0))
        return 0
    with tempfile.TemporaryDirectory(prefix="gladkie_dzmag_") as tmp:
        pliki, kontr, tr = wszystko(ids, tmp)
        for i in ids:
            print(i, tr[i], "trójkątów")
            for k, v in kontr[i].items():
                print("  %-6s odstęp %+.3f (%s, kl. %d), ziemia %+.3f%s" % (
                    k, v["odstep"], v["bryla"], v["klatka"], v["ziemia"], "" if v["czysto"] else "  UWAGA"))
        for k, p in pliki.items():
            print("plansza:", os.path.relpath(p, REPO))
    print("%.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
