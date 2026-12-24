# -*- coding: utf-8 -*-
"""STARCANDY EGG — jajko premium: bryły i jedna tekstura (numpy, bez Blendera). PROPOZYCJA (Paweł 24.12.2026, arkusz
48i_arkusz_jajko_premium.jpg i assets/processed/SklepPremium/JajkoPremium.png).

Zgodne z jajkami krain, więc scenka wyklucia (src/client/WyklucieCandy.luau) działa bez zmian w kodzie:
- kształt i linie pęknięcia z swiat/jajka_biomow/ksztalt.py (Podzial, to samo ziarno), siatki Egg, ShellBottom,
  ShellTopLeft, ShellTopRight;
- złoty pas z medalionem i dolny papierek są w siatkach Egg i ShellBottom (kiwają się z jajem i zostają na dole po
  wybuchu); polewa z posypką i górny papierek to siatka „Cap” (jak czapa śniegu Gór: jedzie z jajem, wylatuje w górę);
- jedna tekstura 1024 × 1024: górna połowa = skorupa (układ jak w innych jajkach, pionowo × 0,5), dolna = reszta;
  maska blasku ma ten sam układ (gwiazdy, iskry, linie pęknięć, brzeg skorupy).

Kontur (odwrócona powłoka) mają tylko grube bryły: skorupa, polewa, pas z medalionem — odsunięty o 0,035–0,045.
Papierki, gwiazdki i posypka są cienkie i konturu NIE mają (lekcja z liści jajka Dżungli: kontur przebijał i mrugał).

    python -B swiat/jajka_candy/plansza_premium.py jajko
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [p for p in (TU, REPO) if p not in sys.path]
import numpy as np  # noqa: E402

import bryly_premium as B  # noqa: E402
from bryly_premium import Bryla, Cz, Pole, gwiazda, kapsula, obr, smax, smin, uklad  # noqa: E402
from swiat.jajka_biomow import ksztalt as K  # noqa: E402

ZIARNO = 1512                                    # jak w scena.py i teksturach pozostałych jajek
SR = np.array([0.0, K.DOL + K.WYS / 2, 0.0])
OBRYS_JAJA, OBRYS = 0.04, 0.036
POLEWA, PAS, PAS_Y, PAS_H = 0.085, 0.07, -0.2, 0.17
MED_R = 0.42


# ------------------------------------------------------------------ jajo jako pole odległości
def _profil(n=2400):
    t = np.linspace(0, math.pi, n)
    r = K.SZER / 2 * (1 - K.ZWEZENIE * np.cos(t)) * np.sin(t)
    y = K.WYS / 2 * np.cos(t)
    m = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(y)))])
    return t, r, y, m


TT, RR, YY, MM = _profil()
_DRZEWO = None


def na_jaju(P):
    """Odległość od skorupy (ujemna w środku), θ, α i długość południka od czubka."""
    global _DRZEWO
    from scipy.spatial import cKDTree
    if _DRZEWO is None:
        _DRZEWO = cKDTree(np.stack([RR, YY], 1))
    q = P - SR
    r = np.hypot(q[:, 0], q[:, 2])
    d, i = _DRZEWO.query(np.stack([r, q[:, 1]], 1))
    c = np.clip(q[:, 1] / (K.WYS / 2), -1, 1)
    w = (r < K.SZER / 2 * (1 - K.ZWEZENIE * c) * np.sqrt(1 - c * c)) & (np.abs(q[:, 1]) < K.WYS / 2)
    a = np.arctan2(q[:, 2], q[:, 0]) + math.pi / 2            # α jak w ksztalt.punkt (0 = tył, π = przód)
    return np.where(w, -d, d), TT[i], a % (2 * math.pi), MM[i]


def poludnik(stopnie):
    return float(np.interp(math.radians(stopnie), TT, MM))


def z_obrazu(px, py):
    """Punkt arkusza JajkoPremium.png (piksele 1024) → (θ, α) na przodzie jaja."""
    x, y = (px - 518) / 318.0, (492 - py) / 318.0
    t = math.acos(max(-0.999, min(0.999, y / (K.WYS / 2))))
    r = float(np.interp(t, TT, RR))
    return t, math.acos(max(-1, min(1, x / r))) + math.pi / 2


def punkt(t, a, d=0.0):
    p = np.array(K.punkt(t, a))
    e = 1e-3
    u = np.array(K.punkt(t + e, a)) - np.array(K.punkt(t - e, a))
    v = np.array(K.punkt(t, a + e)) - np.array(K.punkt(t, a - e))
    n = B.jedn(np.cross(u, v))
    if n @ (p - SR) < 0:
        n = -n
    return p + n * d, n


JAJO = Pole(lambda P: na_jaju(P)[0], SR - (1.0, 1.35, 1.0), SR + (1.0, 1.35, 1.0))

# sople polewy: (α w stopniach, θ końca, półszerokość). Przód (α 90–270) według arkusza, tył dołożony w tym samym rytmie
SOPLE = [(z_obrazu(250, 330)[1], 75, 0.115), (z_obrazu(405, 400)[1], 85, 0.125), (z_obrazu(572, 320)[1], 69, 0.115), (z_obrazu(676, 350)[1], 76, 0.082),
         (z_obrazu(785, 350)[1], 76, 0.115)] + [(math.radians(a), t, w) for a, t, w in ((68, 70, 0.1), (38, 84, 0.12), (12, 72, 0.09), (-16, 78, 0.12), (-48, 69, 0.1), (292, 82, 0.11))]


def brzeg_polewy(t, a, m):
    """Odległość po skorupie od brzegu polewy (ujemna pod polewą)."""
    r = np.interp(t, TT, RR)
    e = m - poludnik(57)
    for al, te, w in SOPLE:
        x = ((a - al + math.pi) % (2 * math.pi) - math.pi) * r
        y0, y1 = poludnik(45), poludnik(te) - w
        y = m - np.clip(m, y0, y1)
        ww = w * (0.86 + 0.2 * B.gl(y1 - 0.25, y1, m))       # kropla na końcu sopla
        e = smin(e, np.hypot(x, y) - ww, 0.13)
    return e


def polewa(P):
    d, t, a, m = na_jaju(P)
    e = brzeg_polewy(t, a, m)
    gr = POLEWA + 0.018 * B.gl(poludnik(60), poludnik(82), m)
    return smax(smax(d - gr, e, 0.09), -(d + 0.03), 0.02)


def obwodka_polewy(P):
    """Ciemna listwa leżąca na skorupie wokół polewy: kontur z arkusza widoczny z każdej strony. Wystaje 0,03 studa
    nad skorupę i zasłania linię, w której odwrócona powłoka polewy przecina skorupę (bez niej cienka kreska mruga)."""
    d, t, a, m = na_jaju(P)
    e = brzeg_polewy(t, a, m)
    return smax(smax(d - 0.03, smax(e - 0.042, -(e + 0.05), 0.0), 0.02), -(d + 0.025), 0.005)


def obwodka_pasa(P):
    d, _t, _a, _m = na_jaju(P)
    y = np.abs(P[:, 1] - SR[1] - PAS_Y)
    return smax(smax(d - 0.03, smax(y - PAS_H - 0.042, PAS_H - 0.05 - y, 0.0), 0.02), -(d + 0.025), 0.005)


def pas(P):
    d, _t, _a, _m = na_jaju(P)
    y = np.abs(P[:, 1] - SR[1] - PAS_Y)
    rant = 0.022 * B.gl(0.105, 0.125, y)
    return smax(smax(d - PAS - rant, y - PAS_H, 0.035), -(d + 0.03), 0.01)


# ------------------------------------------------------------------ papierek cukierka: rozchylony, plisowany lejek
def papierek(p, os_, dl=0.66, kolory=("F0609F", "C92F7B", "FFC23A")):
    ax = B.jedn(np.asarray(os_, float))
    M = np.stack([np.cross(ax, [0, 0, 1.0]), ax, [0, 0, 1.0]], 1)
    M[:, 0] = B.jedn(M[:, 0])
    p = np.asarray(p, float)
    G = 0.062                                              # grubość ścianki lejka

    def lok(P):
        q = (P - p) @ M
        f = np.arctan2(q[:, 2] / 0.72, q[:, 0])
        L = dl * (1 + 0.06 * np.cos(2 * f + 0.6) + 0.045 * np.sin(3 * f + 0.4))
        s = q[:, 1] / L
        x = np.clip(s, 0, 1)
        R = (0.09 + 0.39 * x ** 0.9) * (1 + 0.13 * x ** 0.7 * np.cos(6 * f))
        return np.hypot(q[:, 0], q[:, 2] / 0.72), s, R, f, L

    def pole(P):
        r, s, R, _f, L = lok(P)
        zew = (r - R) * 0.72
        wew = np.maximum((r - R + G * 1.3) * 0.72, (0.42 - s) * L)
        d = smax(zew, (s - 1) * L, 0.045)
        d = smax(d, -wew, 0.03)
        return smax(d, (-0.28 - s) * L, 0.02)

    def kol(P, N):
        r, s, R, f, _L = lok(P)
        K_ = B.mies(np.tile(B.hexc(kolory[0]), (len(P), 1)), B.hexc("D43F88"), 0.75 * B.gl(0.1, -0.9, np.cos(6 * f)))
        K_ = B.mies(K_, B.hexc("FF9CC6"), 0.6 * B.gl(0.55, 1.0, np.cos(6 * f)) * B.gl(0.2, 0.4, s))
        K_ = B.mies(K_, B.hexc("B92A72"), B.gl(0.3, 0.0, s) * 0.55)
        zl = B.gl(0.735, 0.745, s) * B.gl(0.895, 0.885, s)
        K_ = B.mies(K_, B.hexc("B92A72"), B.gl(0.89, 0.9, s))
        K_ = B.mies(K_, B.hexc(kolory[2]), zl)
        K_ = B.mies(K_, B.hexc("FFEFA6"), zl * B.gl(0.02, 0.0, np.abs(s - 0.8)) * 0.8)
        K_ = B.mies(K_, B.hexc("B0701A"), 0.8 * (B.gl(0.012, 0.004, np.abs(s - 0.74)) + B.gl(0.012, 0.004, np.abs(s - 0.89))))
        wn = (r < R - G * 0.62) & (s > 0.38)
        return np.where(wn[:, None], B.paleta([B.hexc("7E1650"), B.hexc("B52A74")], B.gl(0.4, 1.0, s)), K_)
    z = np.array([0.62, 0.0, 0.5])
    lo, hi = p - 0.2, p + 0.2
    e = p + ax * dl * 1.15
    return Pole(pole, np.minimum(lo, e - 0.58) * 1 + 0 * z, np.maximum(hi, e + 0.58)), kol


# ------------------------------------------------------------------ bryły dodatków
GW = [((475, 118), "3FC8DA", 12), ((580, 122), "FF9D3F", -8), ((355, 212), "B271F0", 8), ((580, 236), "38D3A0", 4), ((690, 217), "FFD640", -10)]
PO = [((530, 173), "35C76A", 52), ((637, 168), "3B9BE8", -48), ((440, 208), "D8458F", -55), ((505, 240), "FFD640", 20), ((300, 285), "3FC8DA", 65), ((735, 262), "B271F0", -30)]
TYL_G = [(38, 40, "FFD640"), (32, 95, "3FC8DA"), (45, 5, "FF9D3F"), (42, 320, "38D3A0"), (30, 280, "B271F0")]
TYL_P = [(48, 70, "3B9BE8", 40), (28, 30, "35C76A", -30), (52, 335, "D8458F", 60), (36, 350, "FFD640", -50), (47, 295, "3FC8DA", 20), (22, 330, "3B9BE8", 75), (52, 25, "B271F0", -70)]


def gwiazdka_cukrowa(t, a, kolor, kat, r=0.092):
    c, n = punkt(t, a, POLEWA + 0.012)
    M = uklad(n) @ obr(0, 0, kat)
    k = B.hexc(kolor)

    def kol(P, N):
        q = (P - c) @ M
        C = B.mies(np.tile(k, (len(P), 1)), k * 0.62, B.gl(0.75, 0.05, N @ M[:, 2]))
        return B.mies(C, np.ones(3), 0.55 * B.gl(0.035, 0.012, np.hypot(q[:, 0] + 0.02, q[:, 1] - 0.025)))
    return Cz(gwiazda(c, r, 0.042, M, 0.55, r * 0.2), kol)


def posypka(t, a, kolor, kat, dl=0.058, r=0.026):
    c, n = punkt(t, a, POLEWA + 0.01)
    M = uklad(n) @ obr(0, 0, kat)
    k = B.hexc(kolor)

    def kol(P, N):
        return B.mies(np.tile(k, (len(P), 1)), np.ones(3), 0.5 * B.gl(0.9, 0.99, N @ B.jedn(M[:, 2] + 0.25 * M[:, 0])))
    return Cz(kapsula(c - M[:, 1] * dl, c + M[:, 1] * dl, r), kol)


def bryly():
    """[(grupa, Bryla, odsunięcie konturu)] — grupa „dol” idzie do Egg i ShellBottom, „gora” do Cap."""
    R, R_C = "FF64A2", "DE3A79"
    polysk = [B.plama(*punkt(*z_obrazu(px, py), POLEWA), rx, ry, "FFFFFF", moc, 0.18, obrot=o) for px, py, rx, ry, moc, o in (
        (412, 158, 0.052, 0.135, 0.95, -52), (456, 166, 0.026, 0.026, 0.9, 0), (318, 242, 0.026, 0.026, 0.85, 0), (252, 325, 0.02, 0.05, 0.9, -12), (385, 395, 0.02, 0.075, 0.85, 0),
        (572, 305, 0.05, 0.02, 0.85, 0), (676, 355, 0.02, 0.05, 0.85, 0), (780, 335, 0.018, 0.05, 0.75, 14))]
    pt, pa = z_obrazu(412, 158)
    polysk.append(B.plama(*punkt(pt, pa + math.pi, POLEWA), 0.05, 0.13, "FFFFFF", 0.9, 0.18, obrot=-40))
    baza = B.przejscie((R_C, R, "FF8FBC"), od=SR[1] + 0.1, do=SR[1] + 1.2)

    def kol_polewy(P, N):
        d, _t, _a, _m = na_jaju(P)
        C = baza(P, N)
        C = B.mies(C, B.hexc("C93272"), 0.65 * B.gl(POLEWA * 0.62, 0.012, d))                # ciemniejszy brzeg przy skorupie
        for n in polysk:
            C = n(P, N, C)
        return C
    br = [("gora", Bryla("Polewa", "x", [Cz(Pole(polewa, SR + (-1.08, -0.12, -1.08), SR + (1.08, 1.46, 1.08)), kol_polewy)], tri=2600, h=0.042, uv=1.0,
                         cien="8A1F5C", moc_cienia=0.2), OBRYS),
          ("gora", Bryla("Obwodka polewy", "x", [Cz(Pole(obwodka_polewy, SR + (-1.02, -0.2, -1.02), SR + (1.02, 1.1, 1.02)), "24102E")], tri=1300, h=0.021, uv=0.12, bez_cienia=True), 0)]
    gw = [gwiazdka_cukrowa(*z_obrazu(*p), k, o) for p, k, o in GW] + [gwiazdka_cukrowa(math.radians(t), math.radians(a), k, 9 * i) for i, (t, a, k) in enumerate(TYL_G)]
    po = [posypka(*z_obrazu(*p), k, o) for p, k, o in PO] + [posypka(math.radians(t), math.radians(a), k, o) for t, a, k, o in TYL_P]
    for i, g in enumerate(gw):
        br.append(("gora", Bryla("Gwiazdka %d" % i, "x", [g], tri=150, h=0.012, uv=1.2, bez_cienia=True), 0))
    for i, g in enumerate(po):
        br.append(("gora", Bryla("Posypka %d" % i, "x", [g], tri=64, h=0.011, uv=1.0, bez_cienia=True), 0))
    # papierki: prawy górny (z polewą), lewy dolny (ze skorupą)
    for grupa, (px, py), os_ in (("gora", (745, 268), (0.87, 0.42, 0.0)), ("dol", (292, 745), (-0.84, -0.42, 0.0))):
        t, a = z_obrazu(px, py)
        p, _n = punkt(t, a)
        p[2] = 0.0
        w = B.jedn(np.array(os_))
        e, kol = papierek(p + w * (0.13 if grupa == "gora" else 0.06), os_)
        br.append((grupa, Bryla("Papierek " + grupa, "x", [Cz(e, kol)], tri=1500, h=0.026, uv=1.0, cien="7E1650", moc_cienia=0.35), 0))
    # złoty pas z rantem, medalion i gwiazda

    def zloto(P, N):
        y = np.abs(P[:, 1] - SR[1] - PAS_Y)
        a = np.arctan2(P[:, 0], P[:, 2])
        C = B.paleta([B.hexc("F7A928"), B.hexc("FFC93F"), B.hexc("FFB930")], 0.5 + 0.5 * np.sin(3 * a + 1.2))
        C = B.mies(C, B.hexc("FFF1AE"), 0.75 * (B.gl(0.06, 0.03, np.abs(np.abs(a) - 0.95)) + B.gl(0.035, 0.015, np.abs(np.abs(a) - 0.8)) + B.gl(0.07, 0.03, np.abs(np.abs(a) - 2.4))))
        C = B.mies(C, B.hexc("C4761F"), 0.8 * B.gl(0.016, 0.006, np.abs(y - 0.104)))
        return B.mies(C, B.hexc("FFDB6E"), 0.7 * B.gl(0.118, 0.13, y))
    zp = float(np.interp(math.acos(PAS_Y / (K.WYS / 2)), TT, RR))
    cm = SR + (0, PAS_Y, zp + 0.05)
    Mm = obr(90 + 4, 0, 0)                                  # oś Y walca do przodu, lekko w dół jak skorupa w tym miejscu

    def medal(P, N):
        q = (P - cm) @ Mm
        r = np.hypot(q[:, 0], q[:, 2])
        C = np.tile(B.hexc("F2A126"), (len(P), 1))
        C = B.mies(C, B.hexc("FFCB47"), B.gl(MED_R - 0.095, MED_R - 0.085, r))
        C = B.mies(C, B.hexc("FFEB9A"), 0.8 * B.gl(MED_R - 0.05, MED_R - 0.03, r) * B.gl(MED_R + 0.02, MED_R - 0.02, r) * B.gl(-0.2, 0.7, q[:, 0] * -0.7 + (P[:, 1] - cm[1])))
        return B.mies(C, B.hexc("A9601A"), 0.9 * B.gl(0.014, 0.005, np.abs(r - MED_R + 0.09)))
    cg = cm + Mm @ np.array([0, 0.075, 0])
    Mg = uklad(Mm[:, 1])

    def gwz(P, N):
        q = (P - cg) @ Mg
        kat = (np.degrees(np.arctan2(q[:, 0], q[:, 1])) + 360) % 72
        C = np.where((kat < 36)[:, None], B.hexc("FFD95E"), B.hexc("FFB62E"))
        C = B.mies(C, B.hexc("FFF6C6"), 0.85 * B.gl(0.1, 0.0, np.hypot(q[:, 0] + 0.05, q[:, 1] - 0.07)))
        return B.mies(C, B.hexc("B5661A"), 0.75 * B.gl(0.5, 0.12, N @ Mg[:, 2]))
    br.append(("dol", Bryla("Pas", "x", [Cz(Pole(pas, SR + (-1.06, PAS_Y - 0.2, -1.06), SR + (1.06, PAS_Y + 0.2, 1.06)), zloto)], tri=1700, h=0.03, uv=1.25, bez_cienia=True), OBRYS))
    br.append(("dol", Bryla("Obwodka pasa", "x", [Cz(Pole(obwodka_pasa, SR + (-1.02, PAS_Y - 0.25, -1.02), SR + (1.02, PAS_Y + 0.25, 1.02)), "24102E")], tri=760, h=0.021, uv=0.12,
                             bez_cienia=True), 0))
    tarcza = B.suma(B.walec(cm, MED_R - 0.03, 0.12, 0.03, Mm), B.torus(cm + Mm @ np.array([0, 0.035, 0]), MED_R - 0.045, 0.052, Mm), k=0.02)
    br.append(("dol", Bryla("Medalion", "x", [Cz(tarcza, medal)], tri=900, h=0.026, uv=1.1, cien="8A4A12", moc_cienia=0.3), OBRYS))
    br.append(("dol", Bryla("Gwiazda", "x", [Cz(gwiazda(cg, 0.315, 0.085, Mg, 0.52), gwz)], tri=420, h=0.02, uv=1.3, bez_cienia=True), 0))
    return br


# ------------------------------------------------------------------ tekstura skorupy: galaktyka
def _szum(P, ziarno, skala=1.0, ile=7):
    r = np.random.RandomState(ziarno)
    s, n = np.zeros(len(P)), 0.0
    for i in range(ile):
        k = B.jedn(r.normal(size=3)) * skala * (1.0 + 0.45 * i)
        w = 0.78 ** i
        s += w * np.sin(P @ k + r.uniform(0, 6.28) + 0.9 * np.sin(P @ np.roll(k, 1) * 0.6 + r.uniform(0, 6.28)))
        n += w
    return 0.5 + 0.5 * s / n / 0.62


def skorupa(W=1024, H=512, ss=2):
    """(kolor, blask) skorupy w układzie U = α / 2π, V = θ / π · V_MAX; pod V_MAX pasy: kontur, wnętrze, krawędź."""
    from PIL import Image, ImageDraw, ImageFilter
    w, h = W * ss, H * ss
    u, v = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)
    t, a = np.clip(v / K.V_MAX, 0, 1).ravel() * math.pi, u.ravel() * 2 * math.pi
    f = K.SZER / 2 * (1 - K.ZWEZENIE * np.cos(t)) * np.sin(t)
    P = np.stack([f * np.cos(a - math.pi / 2), K.WYS / 2 * np.cos(t), f * np.sin(a - math.pi / 2)], 1)
    C = B.mies(np.tile(B.hexc("4A2BB0"), (len(P), 1)), B.hexc("6A2FC4"), B.gl(0.2, 0.8, _szum(P, 3, 2.0)))

    def oblok(x, y, z, r, kolor, moc):
        nonlocal C
        d = np.sqrt((((P - (x, y, z)) / r) ** 2).sum(1)) + 0.55 * (_szum(P, int(abs(x * 97 + y * 31) * 10) + 5, 4.0) - 0.5)
        C = B.mies(C, B.hexc(kolor), moc * B.gl(1.05, 0.12, d))
    # obłoki przodu z arkusza: różowofioletowy z lewej u góry, turkus z prawej u góry, magenta na dole; tył w tym samym rytmie
    for zn in (1, -1):
        oblok(-0.42 * zn, 0.2, 0.75 * zn, (0.56, 0.5, 0.65), "D955F2", 1.0)
        oblok(0.5 * zn, 0.36, 0.7 * zn, (0.56, 0.58, 0.62), "27D3E6", 1.0)
        oblok(0.12 * zn, 0.02, 0.9 * zn, (0.4, 0.3, 0.4), "3F8BE8", 0.7)
        oblok(-0.62 * zn, -0.5, 0.45 * zn, (0.48, 0.42, 0.65), "CF3FD2", 1.0)
        oblok(0.02 * zn, -0.62, 0.8 * zn, (0.42, 0.3, 0.5), "2F9FE4", 0.85)
        oblok(0.55 * zn, -0.72, 0.4 * zn, (0.5, 0.42, 0.65), "BE3BD8", 0.95)
        oblok(0.0, -1.2, 0.1 * zn, (0.6, 0.35, 0.6), "8B33D8", 0.7)
    C = B.mies(C, B.hexc("2B1A86"), 0.45 * B.gl(0.62, 0.95, _szum(P, 41, 3.1)))
    # jaśniejszy „rant” cukierka od spodu, jak odbicie na arkuszu
    kolor = Image.fromarray((np.clip(C, 0, 1).reshape(h, w, 3) * 255).astype(np.uint8))
    blask = Image.new("L", (w, h), 0)
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)
    r = np.random.RandomState(24)

    def miejsce(te, al):
        return (al / (2 * math.pi)) % 1.0 * w, te / math.pi * K.V_MAX * h, w / (2 * math.pi * max(0.12, float(np.interp(te, TT, RR)))), K.V_MAX * h / MM[-1]

    def kropka(te, al, g, fill=(255, 255, 255), moc=200):
        x, y, sx, sy = miejsce(te, al)
        for dx in (-w, 0, w):
            e = (x + dx - g * sx, y - g * sy, x + dx + g * sx, y + g * sy)
            dk.ellipse(e, fill=fill)
            db.ellipse(e, fill=moc)

    def iskra(te, al, g, fill=(255, 255, 255)):
        x, y, sx, sy = miejsce(te, al)
        for dx in (-w, 0, w):
            pk = []
            for i in range(8):
                q = g if i % 2 == 0 else g * 0.2
                pk.append((x + dx + q * sx * math.sin(i * math.pi / 4), y - q * sy * math.cos(i * math.pi / 4)))
            dk.polygon(pk, fill=fill)
            db.polygon(pk, fill=255)
    for _ in range(230):
        te = math.acos(r.uniform(-0.98, 0.75))
        kropka(te, r.uniform(0, 2 * math.pi), r.choice([0.007, 0.009, 0.012, 0.017]), ((255, 255, 255), (226, 236, 255), (255, 222, 252))[r.randint(3)])
    for px, py, g in ((488, 348, 0.06), (700, 432, 0.08), (750, 404, 0.055), (287, 680, 0.055), (372, 768, 0.075), (668, 750, 0.045)):
        te, al = z_obrazu(px, py)
        iskra(te, al, g, (190, 250, 255) if px == 372 else (255, 255, 255))
        iskra(te, al + math.pi, g)
    for te, al, g in ((95, 80, 0.06), (112, 290, 0.07), (75, 300, 0.06), (120, 65, 0.05), (140, 180, 0.05), (142, 20, 0.05)):
        iskra(math.radians(te), math.radians(al), g)
    # połysk cukierka: podłużny z lewej jak na arkuszu
    pol = Image.new("L", (w, h), 0)
    dp = ImageDraw.Draw(pol)
    for od in (0.0, math.pi):
        for f_ in np.linspace(0, 1, 60):
            te, al = z_obrazu(302 - 18 * f_, 360 + 72 * f_)
            g = 0.012 + 0.022 * math.sin(math.pi * f_)
            x, y, sx, sy = miejsce(te, al + od)
            dp.ellipse((x - g * sx, y - g * sy, x + g * sx, y + g * sy), fill=235)
        x, y, sx, sy = miejsce(*z_obrazu(274, 461))
        dp.ellipse((x - 0.022 * sx, y - 0.022 * sy, x + 0.022 * sx, y + 0.022 * sy), fill=235)
    kolor = Image.composite(Image.new("RGB", (w, h), (255, 255, 255)), kolor, pol.filter(ImageFilter.GaussianBlur(ss)))
    # pęknięcia tylko w masce: w spoczynku skorupa jest cała (jak na arkuszu), linie rozpalają się przy kliknięciach
    linie = Image.new("L", (w, h), 0)
    dl = ImageDraw.Draw(linie)
    for l in K.Podzial(ZIARNO).linie_uv():
        dl.line([(x * w, y * h) for x, y in l], fill=75, width=2 * ss)
    blask = Image.fromarray(np.maximum(np.asarray(blask), np.asarray(linie)))
    dk, db = ImageDraw.Draw(kolor), ImageDraw.Draw(blask)

    def pasek(z, v0, v1, fill):
        z.rectangle((0, int(v0 * h), w, int(v1 * h)), fill=fill)
    pasek(dk, K.V_MAX, 1.0, (30, 14, 48))
    pasek(db, K.V_MAX, 1.0, 0)
    pasek(dk, K.PAS_WNETRZE[0], K.PAS_WNETRZE[1], (238, 214, 255))
    pasek(dk, K.PAS_KRAWEDZ[0], K.PAS_KRAWEDZ[1], (255, 226, 250))
    pasek(db, K.PAS_KRAWEDZ[0], K.PAS_KRAWEDZ[1], 255)
    return kolor.resize((W, H), Image.LANCZOS), blask.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))


# ------------------------------------------------------------------ siatki skorupy (jak eksport.powloka, UV w górnej połowie)
V_OBRYSU = 1.0 - 957 / 1024.0


def powloka(kawalki, wewnatrz):
    """Kawałki skorupy: zewnątrz, opcjonalnie wnętrze i krawędź, na końcu kontur. Zwraca V, N, F, U."""
    V, N, F, U = [], [], [], []
    sr = SR

    def sciana(pk, nn, uu, zew):
        n = np.cross(pk[1] - pk[0], pk[2] - pk[0])
        if np.linalg.norm(n) < 1e-10:
            return
        if zew is not None and ((np.mean(pk, 0) - sr) @ n > 0) != zew:
            pk, nn, uu = pk[::-1], nn[::-1], uu[::-1]
        o = len(V)
        V.extend(pk)
        N.extend(nn)
        U.append([(x, 0.5 + 0.5 * y) for x, y in uu])
        F.append((o, o + 1, o + 2))

    def czworokat(q, nn, uu, zew):
        for i in ((0, 1, 2), (0, 2, 3)):
            sciana([q[j] for j in i], [nn[j] for j in i], [uu[j] for j in i], zew)
    for rz in kawalki:
        def pole(d, uv, zew):
            siat = [[punkt(max(t, 1e-4), a, d) for t, a, _U in r] for r in rz]
            for k in range(len(rz) - 1):
                for j in range(len(rz[k]) - 1):
                    i = ((k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j))
                    czworokat([siat[a][b][0] for a, b in i], [siat[a][b][1] * (1 if zew else -1) for a, b in i], [uv(rz[a][b][0], rz[a][b][2]) for a, b in i], zew)
        pole(0.0, lambda t, u: (u, 1.0 - t / math.pi * K.V_MAX), True)
        pole(OBRYS_JAJA, lambda t, u: (u, V_OBRYSU), False)
        if not wewnatrz:
            continue
        pw = K.PAS_WNETRZE
        pole(-K.GRUBOSC, lambda t, u: (u, 1.0 - (pw[0] + (pw[1] - pw[0]) * (0.1 + 0.8 * t / math.pi))), False)
        brzegi = [list(zip(rz[0][:-1], rz[0][1:]))]
        if rz[-1][0][0] < 1e-6:
            brzegi += [[(rz[k][0], rz[k + 1][0]) for k in range(len(rz) - 1)], [(rz[k][-1], rz[k + 1][-1]) for k in range(len(rz) - 1)]]
        v = 1.0 - (K.PAS_KRAWEDZ[0] + K.PAS_KRAWEDZ[1]) / 2
        srk = np.mean([punkt(t, a)[0] for r in rz for t, a, _u in r], 0)
        for brzeg in brzegi:
            for (t0, a0, u0), (t1, a1, u1) in brzeg:
                q = [punkt(max(t, 1e-4), a, d)[0] for t, a, d in ((t0, a0, 0), (t1, a1, 0), (t1, a1, -K.GRUBOSC), (t0, a0, -K.GRUBOSC))]
                n = B.jedn(np.cross(q[1] - q[0], q[2] - q[0]))
                if (np.mean(q, 0) - srk) @ n < 0:
                    q, n = q[::-1], -n
                czworokat(q, [n] * 4, [(u0, v), (u1, v), (u1, v - 0.004), (u0, v - 0.004)], None)
    return np.array(V), np.array(N), np.array(F), np.array(U)


def siatki_koncowe(plik_c, br):
    """Składa siatki gry: {nazwa: (V, N, F, U)} z pliku dodatków (dokoncz) i powłok skorupy."""
    d = np.load(plik_c)
    pod = K.Podzial(ZIARNO)
    dol, p, l = pod.rzedy_dol(), pod.rzedy_gora(True), pod.rzedy_gora(False)
    wy = {"Egg": [powloka([dol, p, l], False)], "ShellBottom": [powloka([dol], True)], "ShellTopRight": [powloka([p], True)],
          "ShellTopLeft": [powloka([l], True)], "Cap": []}
    ciemny = (0.5, 0.5 + 0.5 * V_OBRYSU)
    for i, (grupa, _b, kont) in enumerate(br):
        V, N, F, U = (d["%s%d" % (c, i)] for c in "VNFU")
        s = [(V, N, F, U)]
        if kont:
            s.append((V + N * kont, -N, F[:, ::-1], np.tile(ciemny, (len(F), 3, 1))))
        for g in (("Egg", "ShellBottom") if grupa == "dol" else ("Cap",)):
            wy[g] += s
    out = {}
    for g, lista in wy.items():
        od = np.cumsum([0] + [len(x[0]) for x in lista])
        out[g] = tuple(np.concatenate([x[k] + (o if k == 2 else 0) for x, o in zip(lista, od)]) for k in range(4))
    return out
