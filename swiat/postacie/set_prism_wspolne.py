# -*- coding: utf-8 -*-
"""SET PRISM ARCHMAGE — wspólne: paleta z ikon z trzema przejściami barw, fasetowane kryształy, tkanina z przejściem barw
i srebrną lamówką, miękkie futerko, gwiazdka błysku. Status: propozycja.

Układ danych jak w zbroje_gladkie.py: świat kota w spoczynku, studa, +X lewa strona kota, +Y góra, +Z przód. Zamknięte bryły
typu „siatka” (bez decymacji); pola "ostre" i "rampa" rozumie set_prism_blender.py."""
import math

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import set_lionheart_ksztalty as KS

loft = ZG.loft

# Rk — połysk kryształu, Rs — szata (fiolet → róż → złoto), Rt — tęcza podszewki i klejnotu, Rf — cień i światło fioletowej
# tkaniny, Rw — futerko; każdy wiersz to osiem komórek palety.
# Fiolety o ton cieplejsze niż na ikonie (ZLECENIE_GORY.md: pod światłem gry fiolet robi się niebieski).
P = {}
for _w, _barwy in (("Rk", "FFFFFF D2FBFF 5CEFF6 4CC3F6 9C92F8 C67EF8 F765EC FFC6F6"),
                   ("Rs", "6B3FA8 8150B8 A05BC4 CB69BE EA7FA8 F79B84 FCC06C FFE276"),
                   ("Rt", "FB6CC6 FF8468 FFB146 FFE45C 8DEB74 4FE2DC 62ABFF A97CFF"),
                   ("Rf", "35205E 452C78 573690 6643A4 7650B6 8963CA A07EDE BD9CF2"),
                   ("Rw", "9A8BCB B3A6DC C8BDE9 D8CFF1 E4DDF7 EEE9FB F6F3FE FFFFFF")):
    P.update({"%s%d" % (_w, _i): _b for _i, _b in enumerate(_barwy.split())})
P.update({
    "f": "7650B6", "fj": "926CD2", "fjj": "B795EC", "fd": "57368F", "fc": "3B2466",     # fiolet kapelusza, szaty, butów
    "s": "DAD1F4", "sj": "F6F2FF", "sd": "AFA1DE", "sc": "8676BC",                       # srebro z lawendą (lamówki, księżyc, pas)
    "l": "A878CC", "ld": "8658AE", "lj": "C79AE4",                                       # wrzosowa podeszwa, pętelki, obcas
    "u": "F6A08E", "kb": "F6F4FF", "kd": "3E9FC4",                                       # wnętrze ucha, krawędzie kryształu, cień
    "bl": "E8FFFF",                                                                      # błysk (neon)
    "t1": "FF74C4", "t2": "FFA052", "t3": "FFE052", "t4": "86E86C", "t5": "4FDDE6", "t6": "9A86FF",      # pasy klejnotu
})


def _n(v):
    v = np.asarray(v, float)
    d = np.linalg.norm(v)
    return v / d if d > 1e-9 else v


def _baza(os_, bok=None):
    """Dwa kierunki prostopadłe do osi; pierwszy możliwie blisko `bok`."""
    T = _n(os_)
    b = np.asarray(bok if bok is not None else ((0.0, 0.0, 1.0) if abs(T[2]) < 0.9 else (1.0, 0.0, 0.0)), float)
    A = _n(b - T * float(np.dot(b, T)))
    return T, A, np.cross(T, A)


class Bryla:
    """Zbieracz wierzchołków i ścian jednej zamkniętej bryły."""

    def __init__(self, S):
        self.S, self.V, self.F, self.T, self.R, self.O = S, [], [], [], {}, []

    def w(self, p):
        self.V.append(np.asarray(p, float))
        return len(self.V) - 1

    def f(self, idx, ton):
        """ton = klucz palety albo (wiersz rampy, [t w rogach])."""
        if isinstance(ton, tuple):
            self.R[len(self.F)] = [ton[0], [round(float(min(1.0, max(0.0, x))), 4) for x in ton[1]]]
            ton = ton[0] + "0"
        self.F.append(list(idx))
        self.T.append(ton)

    def czesc(self, **kw):
        c = KS.siatka(self.S, self.V, self.F, self.T, **kw)
        if self.R:
            c["rampa"] = {str(k): v for k, v in self.R.items()}
        if self.O:
            c["ostre"] = [list(map(int, e)) for e in self.O]
        return c


def lustro(cz):
    """Odbicie części w X (loft i obrót jak w ZG, siatka razem z rampą i ostrymi krawędziami)."""
    if cz["typ"] != "siatka":
        return ZG.lustro(cz)
    c = KS.lustro(cz)
    if cz.get("rampa"):
        c["rampa"] = {k: [r[0], r[1][::-1]] for k, r in cz["rampa"].items()}
    return c


def obie(czesci):
    return czesci + [lustro(c) for c in czesci]


# =========================================================================== KRYSZTAŁ
# przejścia barw kolejnych fasetek (t dołu, t góry na rampie „Rk”): biel, błękit, fiolet, róż — sąsiednie zawsze różne
FASETY = ((0.36, 0.16), (0.80, 0.34), (0.90, 0.56), (0.86, 0.72), (0.44, 0.24), (0.64, 0.30))
SCIECIA = ((0.17, 0.04), (0.30, 0.24), (0.86, 0.96), (0.62, 0.42), (0.30, 0.12), (0.52, 0.74))


def _faseta(B, idx, tt, ram, wiersz="Rk"):
    """Płaska faseta z cienką jasną krawędzią (jak kreski na ikonie): wielokąt wsunięty do środka i obwódka."""
    ram *= 0.6
    P_ = np.array([B.V[i] for i in idx])
    c = P_.mean(axis=0)
    k = len(idx)
    odl = min(np.linalg.norm(np.cross(P_[(i + 1) % k] - P_[i], c - P_[i])) / max(1e-9, np.linalg.norm(P_[(i + 1) % k] - P_[i]))
              for i in range(k))
    if ram <= 0 or odl < ram * 1.6:
        B.f(idx, (wiersz, tt))
        return
    s = 1.0 - ram / odl
    w = [B.w(c + (q - c) * s) for q in P_]
    B.f(w, (wiersz, tt))
    for i in range(k):
        j = (i + 1) % k
        B.f([idx[i], idx[j], w[j], w[i]], "kb")


def krysztal(S, p0, p1, r, rodzaj="kolumna", segm=6, faza=0.0, bok=None, ram=0.014, plaski=1.0, zmiana=0, czubek=(0.0, 0.0)):
    """Bryłowy kryształ z płaskimi fasetami od p0 do p1. „kolumna” — wyrasta z podłoża (dół zamknięty płasko), „diament” —
    dwa ostrza. `plaski` spłaszcza przekrój w poprzek `bok`, `czubek` przesuwa ostrze od osi (ułamek r), `zmiana` przestawia barwy."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    T, A, C = _baza(p1 - p0, bok)
    pier = [(0.0, 0.70), (0.64, 1.0)] if rodzaj == "kolumna" else [(0.30, 0.86), (0.62, 1.0)]
    B = Bryla(S)
    rz = []
    for t, f in pier:
        rz.append([B.w(p0 + T * (L * t) + A * (r * f * math.cos(a)) + C * (r * f * plaski * math.sin(a)))
                   for a in (2 * math.pi * (j + 0.5) / segm + faza for j in range(segm))])
    g = B.w(p1 + A * (czubek[0] * r) + C * (czubek[1] * r))
    for j in range(segm):
        j2 = (j + 1) % segm
        a, b = FASETY[(j + zmiana) % 6]
        _faseta(B, [rz[0][j], rz[0][j2], rz[1][j2], rz[1][j]], [a, a, b, b], ram)
        a, b = SCIECIA[(j + zmiana) % 6]
        _faseta(B, [rz[1][j], rz[1][j2], g], [a, a, b], ram)
        B.O += [(rz[0][j], rz[1][j]), (rz[0][j], rz[0][j2]), (rz[1][j], rz[1][j2]), (rz[1][j], g)]
    if rodzaj == "kolumna":
        B.f(rz[0][::-1], "sc")
    else:
        d = B.w(p0)
        for j in range(segm):
            j2 = (j + 1) % segm
            a, b = SCIECIA[(j + zmiana + 3) % 6]
            _faseta(B, [rz[0][j2], rz[0][j], d], [a, a, b], ram)
            B.O.append((rz[0][j], d))
    return B.czesc()


def grono(S, c, kier, lista, bok=(0.0, 0.0, 1.0)):
    """Grono kryształów z punktu c: lista (odchylenie w płaszczyźnie kier–bok w stopniach, przesunięcie w bok, długość, promień)."""
    T, A, C = _baza(kier, bok)
    c = np.asarray(c, float)
    cz = []
    for i, (kat, dx, dl, r) in enumerate(lista):
        k = math.radians(kat)
        d = T * math.cos(k) + A * math.sin(k)
        p0 = c + A * dx - d * 0.05
        cz.append(krysztal(S, p0, p0 + d * (dl + 0.05), r, faza=0.35 * i, bok=C, zmiana=i * 2, ram=0.012 if r > 0.075 else 0.0))
    return cz


def klejnot_plaski(S, c, obrys, gl, przod=(0.0, 0.0, 1.0), gora=(0.0, 1.0, 0.0), ram=0.010, zmiana=0, stol=0.0, spod=0.03,
                   barwy=None):
    """Oszlifowany kamień na powierzchni: `obrys` = punkty (x, y) w płaszczyźnie; `stol` > 0 — płaski wierzch tej wielkości,
    0 — ostrosłup ze szpicem na wysokości `gl`; `barwy` = [(wiersz, t brzegu, t środka), …] zamiast połysku kryształu."""
    N, Y, _ = _baza(przod, gora)
    X = np.cross(Y, N)
    c = np.asarray(c, float)
    B = Bryla(S)
    k = len(obrys)
    dol = [B.w(c + X * x + Y * y - N * spod) for x, y in obrys]
    br = [B.w(c + X * x + Y * y) for x, y in obrys]
    if stol:
        st = [B.w(c + X * x * stol + Y * y * stol + N * gl) for x, y in obrys]
    else:
        g = B.w(c + N * gl)
    for j in range(k):
        j2 = (j + 1) % k
        B.f([dol[j], dol[j2], br[j2], br[j]], "kd")
        a, b = FASETY[(j + zmiana) % 6]
        w = "Rk"
        if barwy:
            w, a, b = barwy[j % len(barwy)]
        if stol:
            _faseta(B, [br[j], br[j2], st[j2], st[j]], [a, a, b, b], ram, w)
            B.O += [(br[j], st[j]), (st[j], st[j2])]
        else:
            _faseta(B, [br[j], br[j2], g], [a, a, b], ram, w)
            B.O.append((br[j], g))
        B.O += [(br[j], br[j2]), (dol[j], br[j]), (dol[j], dol[j2])]
    B.f(dol[::-1], "kd")
    if stol:
        B.f(st, ("Rk", [0.05, 0.3, 0.5, 0.2, 0.0, 0.4][:k]))
    return B.czesc()


def ramka_fasetowa(S, c, obrys, szer, gl, przod=(0.0, 0.0, 1.0), gora=(0.0, 1.0, 0.0), tony=("sj", "s", "sd", "sc", "sd", "s"), spod=0.05):
    """Srebrna rama kamienia: `obrys` zewnętrzny (x, y), dwa skosy na bok (każdy bok w swoim tonie), środek otwarty — zamknięta bryła."""
    N, Y, _ = _baza(przod, gora)
    X = np.cross(Y, N)
    c = np.asarray(c, float)
    O = np.array(obrys, float)
    sr = O.mean(axis=0)
    prom = np.linalg.norm(O - sr, axis=1).mean()
    B = Bryla(S)
    k = len(O)
    war = []
    for f, h in ((1.0, -spod), (1.0, gl * 0.35), (1.0 - 0.45 * szer / prom, gl), (1.0 - szer / prom, gl * 0.30), (1.0 - szer / prom, -spod)):
        war.append([B.w(c + X * q[0] + Y * q[1] + N * h) for q in sr + (O - sr) * f])
    for m in range(5):
        m2 = (m + 1) % 5
        for j in range(k):
            j2 = (j + 1) % k
            t = tony[j % len(tony)] if m in (0, 1) else (tony[(j + k // 2) % len(tony)] if m == 2 else "sc")
            B.f([war[m][j], war[m][j2], war[m2][j2], war[m2][j]], t)
            B.O.append((war[m][j], war[m][j2]))
            if m < 4:
                B.O.append((war[m][j], war[m + 1][j]))
    return B.czesc()


def _przytnij(poly, n, d, wieksze):
    """Sutherland–Hodgman: część wielokąta po stronie n·p ≥ d (albo ≤)."""
    w = []
    zn = 1.0 if wieksze else -1.0
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        fa, fb = zn * (np.dot(n, a) - d), zn * (np.dot(n, b) - d)
        if fa >= 0:
            w.append(a)
        if fa * fb < 0:
            w.append(a + (b - a) * (fa / (fa - fb)))
    return w


def pasy(S, c, obrys, kier, granice, tony, h0, h1):
    """Wielokąt pocięty na kolorowe pasy (tęczowy stół klejnotu): każdy pas to osobna, zamknięta płytka (przód +Z)."""
    n = _n(np.array(kier, float))
    cz = []
    for i, t in enumerate(tony):
        q = [np.array(p, float) for p in obrys]
        q = _przytnij(q, n, granice[i], True)
        q = _przytnij(q, n, granice[i + 1], False) if q else q
        if len(q) < 3:
            continue
        B = Bryla(S)
        d = [B.w((c[0] + p[0], c[1] + p[1], c[2] + h0)) for p in q]
        g = [B.w((c[0] + p[0], c[1] + p[1], c[2] + h1)) for p in q]
        k = len(q)
        for j in range(k):
            B.f([d[j], d[(j + 1) % k], g[(j + 1) % k], g[j]], t)
            B.O += [(g[j], g[(j + 1) % k]), (d[j], g[j])]
        B.f(g, t)
        B.f(d[::-1], t)
        cz.append(B.czesc())
    return cz


def wielokat(k, r, obrot=90.0, sx=1.0):
    """k-kąt foremny (x, y) o promieniu r, pierwszy wierzchołek pod kątem `obrot`, przeciwnie do zegara patrząc z +Z."""
    return [(sx * r * math.cos(math.radians(obrot + 360.0 * i / k)), r * math.sin(math.radians(obrot + 360.0 * i / k))) for i in range(k)]


def gwiazdka(S, c, r, przod=(0.0, 0.0, 1.0), gora=(0.0, 1.0, 0.0), gl=0.22):
    """Czteroramienny błysk z ikon: płaska gwiazdka z wypukłym środkiem."""
    N, Y, _ = _baza(przod, gora)
    X = np.cross(Y, N)
    c = np.asarray(c, float)
    B = Bryla(S)
    ob = []
    for i in range(8):
        a = math.pi / 4 * i
        q = r * (1.0 if i % 4 == 2 else 0.62) if i % 2 == 0 else r * 0.17
        ob.append(B.w(c + X * (q * math.cos(a)) + Y * (q * math.sin(a))))
    g, d = B.w(c + N * r * gl), B.w(c - N * r * gl)
    for i in range(8):
        B.f([ob[i], ob[(i + 1) % 8], g], "bl")
        B.f([ob[(i + 1) % 8], ob[i], d], "bl")
    return B.czesc()


# =========================================================================== TKANINA
def tkanina(S, zew, ton, grub=0.045, zamknij=False, wew=None, baza=None):
    """Płat z grubością z siatki punktów `zew` [nu][nv][3] (u wzdłuż obwodu, v od góry do dołu). `ton(i, j, rola)` →
    klucz palety albo (wiersz, [t w rogach]) dla komórki; rola: zew / wew / rant. `zamknij` — obwód zamknięty
    (spódnica); `baza` — ta sama siatka punktów bez wypukłych lamówek, z niej powstaje gładki spód."""
    Z = np.asarray(zew, float)
    nu, nv = Z.shape[:2]
    if wew is None:
        # kierunek grubości z szerszego sąsiedztwa: próg lamówki nie może zagiąć warstwy wewnętrznej
        G = Z if baza is None else np.asarray(baza, float)
        du = np.roll(G, -2, 0) - np.roll(G, 2, 0) if zamknij else G[np.minimum(np.arange(nu) + 2, nu - 1)] - G[np.maximum(np.arange(nu) - 2, 0)]
        dv = np.broadcast_to(G[:, -1:] - G[:, :1], G.shape)
        N = np.cross(dv, du)
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        if float((N[..., 0] * Z[..., 0] + N[..., 2] * Z[..., 2]).sum()) < 0:      # „zew” to zawsze strona od osi kota
            N = -N
        for i in range(1, nu):                                      # kolumny tuż obok siebie (próg lamówki): ten sam kierunek
            if float(np.linalg.norm(G[i] - G[i - 1], axis=1).mean()) < 0.02:
                N[i] = N[i - 1]
        wew = G - N * (grub if np.isscalar(grub) else np.asarray(grub)[..., None])
    B = Bryla(S)
    a = [[B.w(Z[i, j]) for j in range(nv)] for i in range(nu)]
    b = [[B.w(wew[i, j]) for j in range(nv)] for i in range(nu)]
    ku = nu if zamknij else nu - 1
    for i in range(ku):
        i2 = (i + 1) % nu
        for j in range(nv - 1):
            B.f([a[i][j], a[i][j + 1], a[i2][j + 1], a[i2][j]], ton(i, j, "zew"))
            B.f([b[i][j], b[i2][j], b[i2][j + 1], b[i][j + 1]], ton(i, j, "wew"))
        B.f([a[i][0], a[i2][0], b[i2][0], b[i][0]], ton(i, 0, "rant"))
        B.f([a[i][-1], b[i][-1], b[i2][-1], a[i2][-1]], ton(i, nv - 2, "rant"))
    # próg wypukłej lamówki to ostra krawędź: rząd punktów, przy którym sąsiednie komórki łamią się o ponad 40 stopni
    cv, cu = np.diff(Z, axis=1), np.diff(Z, axis=0)
    for tab, wym in ((cv, 1), (cu, 0)):
        d = tab / np.maximum(np.linalg.norm(tab, axis=2, keepdims=True), 1e-9)
        zal = (d.take(range(0, d.shape[wym] - 1), wym) * d.take(range(1, d.shape[wym]), wym)).sum(axis=2).min(axis=1 - wym)
        for q in np.nonzero(zal < 0.77)[0] + 1:
            if wym == 1:
                B.O += [(a[i][q], a[(i + 1) % nu][q]) for i in range(ku)]
            else:
                B.O += [(a[q][j], a[q][j + 1]) for j in range(nv - 1)]
    if not zamknij:
        for j in range(nv - 1):
            B.f([a[0][j], b[0][j], b[0][j + 1], a[0][j + 1]], ton(0, j, "rant"))
            B.f([a[-1][j], a[-1][j + 1], b[-1][j + 1], b[-1][j]], ton(nu - 2, j, "rant"))
    return B.czesc()


def rampa_v(wiersz, tv):
    """Ton komórki tkaniny z rampy wzdłuż v: tv[j] = t w wierszu punktów j (kolejność rogów jak w `tkanina`)."""
    return lambda j: (wiersz, [tv[j], tv[j + 1], tv[j + 1], tv[j]])


def rampuj(cz, tony, wiersz, fn):
    """Ściany w podanych tonach dostają przejście barw `wiersz` z t = fn(punkt) w każdym rogu (gradient po kształcie)."""
    r = cz.setdefault("rampa", {})
    for i, (f, t) in enumerate(zip(cz["f"], cz["t"])):
        if t in tony and str(i) not in r:
            r[str(i)] = [wiersz, [round(float(min(1.0, max(0.0, fn(cz["v"][k])))), 4) for k in f]]
    return cz


def rura(S, punkty, a, b, n=2.0, segm=20, szer=(1.0, 0.0, 0.0), ile=0, ton="f", konce=(0.10, 0.10), falda=None):
    """Przekrój superelipsy (a × b) wzdłuż łamanej, z zamkniętymi, lekko zaokrąglonymi końcami. `ton` = klucz albo
    ton(i, kąt w stopniach, punkt, ny); `falda(s, kąt)` = mnożnik promienia (zagniecenia); s = ułamek długości."""
    if ile:
        punkty, a, b = ZG.gesto(punkty, a, b, ile)
    Q = np.asarray(punkty, float)
    k = len(Q)
    a = np.broadcast_to(np.asarray(a, float), (k,)) if np.ndim(a) == 0 else np.asarray(a, float)
    b = np.broadcast_to(np.asarray(b, float), (k,)) if np.ndim(b) == 0 else np.asarray(b, float)
    L = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    L /= L[-1]
    A = np.asarray(szer, float)
    pier = []
    for i in range(k):
        T = _n(Q[min(i + 1, k - 1)] - Q[max(i - 1, 0)])
        A = _n(A - T * np.dot(A, T))
        pier.append((Q[i], T, A.copy(), np.cross(T, A), a[i], b[i], L[i]))
    for kon, m in ((0, -1.0), (-1, 1.0)):                          # zaokrąglenie końca: dodatkowy, mniejszy pierścień
        c, T, A_, C_, x, y, s = pier[kon]
        d = konce[0 if kon == 0 else 1]
        if d:
            nowy = (c + T * (m * d * min(x, y)), T, A_, C_, x * (1 - d * 1.2), y * (1 - d * 1.2), s)
            pier = [nowy] + pier if kon == 0 else pier + [nowy]
    B = Bryla(S)
    e = 2.0 / n
    rz = []
    for c, T, A_, C_, x, y, s in pier:
        w = []
        for j in range(segm):
            q = 2 * math.pi * (j + 0.5) / segm
            f = falda(s, math.degrees(q)) if falda else 1.0
            u, v = math.cos(q), math.sin(q)
            w.append(B.w(c + A_ * (x * f * math.copysign(abs(u) ** e, u)) + C_ * (y * f * math.copysign(abs(v) ** e, v))))
        rz.append(w)

    def t_(i, j, idx):
        if not callable(ton):
            return ton
        p = np.mean([B.V[q] for q in idx], axis=0)
        x = np.cross(B.V[idx[2]] - B.V[idx[0]], B.V[idx[1 if len(idx) == 3 else 3]] - B.V[idx[0]])
        x = _n(x if np.dot(x, p - pier[i][0]) > 0 else -x)
        return ton(i, 360.0 * (j + 1) / segm, p, float(x[1]))
    for i in range(len(rz) - 1):
        for j in range(segm):
            j2 = (j + 1) % segm
            idx = [rz[i][j], rz[i][j2], rz[i + 1][j2], rz[i + 1][j]]
            B.f(idx, t_(i, j, idx))
    for r_, kon, i in ((rz[0], pier[0][0], 0), (rz[-1], pier[-1][0], len(rz) - 1)):
        s = B.w(kon)
        for j in range(segm):
            idx = [r_[j], r_[(j + 1) % segm], s]
            B.f(idx, ton if not callable(ton) else ton(i, 360.0 * (j + 1) / segm, np.asarray(kon), -1.0 if i == 0 else 1.0))
    return B.czesc()


def szpon(S, punkty, r, segm=6, zmiana=0, ram=0.010, wiersz="Rk", ile=0):
    """Zakrzywiony róg z kryształu (czubek buta): sześć długich faset z jasnymi krawędziami wzdłuż, barwa płynnie od różu przy
    nasadzie do bieli na ostrzu (ikona); ostatni punkt = ostrze."""
    if ile:
        punkty, r, _ = ZG.gesto(punkty, list(r) + [0.004], list(r) + [0.004], ile)
    Q = np.asarray(punkty, float)
    m = len(Q) - 1
    B = Bryla(S)
    A = np.array([1.0, 0.0, 0.0])
    zew, wew = [], []
    L = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    L /= L[-1]
    for i in range(m):
        T = _n(Q[i + 1] - Q[max(i - 1, 0)])
        A = _n(A - T * np.dot(A, T))
        C = np.cross(T, A)
        k = [Q[i] + (A * math.cos(2 * math.pi * j / segm) + C * math.sin(2 * math.pi * j / segm)) * r[i] for j in range(segm)]
        zew.append([B.w(p) for p in k])
        u = min(0.42, ram / max(1e-6, r[i]))
        wew.append([(B.w(k[j] + (k[(j + 1) % segm] - k[j]) * u), B.w(k[(j + 1) % segm] + (k[j] - k[(j + 1) % segm]) * u)) for j in range(segm)])
    g = B.w(Q[-1])
    prz = (0.07, -0.10, 0.03, -0.06, 0.10, -0.03)

    def t(i, j):
        return 0.90 - 0.74 * L[i] ** 0.8 + prz[(j + zmiana) % 6]
    for i in range(m):
        for j in range(segm):
            j2 = (j + 1) % segm
            a, b = wew[i][j]
            if i < m - 1:
                c, d = wew[i + 1][j]
                B.f([a, b, d, c], (wiersz, [t(i, j), t(i, j), t(i + 1, j), t(i + 1, j)]))
                B.f([zew[i][j], a, c, zew[i + 1][j]], "kb")
                B.f([b, zew[i][j2], zew[i + 1][j2], d], "kb")
                B.O.append((zew[i][j], zew[i + 1][j]))
            else:
                B.f([zew[i][j], a, b, zew[i][j2], g], (wiersz, [t(i, j)] * 4 + [0.06]))
                B.O.append((zew[i][j], g))
    B.f([q for j in range(segm) for q in (zew[0][j],) + wew[0][j]][::-1], "sc")
    B.O += [e for j in range(segm) for e in ((zew[0][j], wew[0][j][0]), wew[0][j], (wew[0][j][1], zew[0][(j + 1) % segm]))]
    return B.czesc()


def obwod(S, punkty, rs, rw, tony=("s", "sj", "sd"), segm=6):
    """Zamknięta lamówka wokół pętli punktów (bez powtórzonego ostatniego): przekrój rs wszerz (w bok od pętli) × rw wzdłuż Y."""
    Q = np.asarray(punkty, float)
    n = len(Q)
    B = Bryla(S)
    sr = Q.mean(axis=0)
    rz = []
    for i in range(n):
        T = _n(Q[(i + 1) % n] - Q[i - 1])
        X = _n(np.cross(T, [0.0, 1.0, 0.0]))
        X = X if np.dot(X, Q[i] - sr) > 0 else -X
        Y = np.array([0.0, 1.0, 0.0]) - T * T[1]
        rz.append([B.w(Q[i] + X * (rs * math.cos(2 * math.pi * j / segm)) + Y * (rw * math.sin(2 * math.pi * j / segm))) for j in range(segm)])
    for i in range(n):
        for j in range(segm):
            ny = math.sin(2 * math.pi * (j + 0.5) / segm)
            B.f([rz[i][j], rz[i][(j + 1) % segm], rz[(i + 1) % n][(j + 1) % segm], rz[(i + 1) % n][j]], tony[1] if ny > 0.6 else (tony[2] if ny < -0.6 else tony[0]))
    return B.czesc()


# =========================================================================== FUTERKO
def futerko(S, c, r1, r2, r, rnd, ile=15, lob=0.62, segm=36, prz=9, opad=0.0):
    """Miękki, nieregularny wałek futra wokół osi Y: duże i małe obłe kępki rozrzucone po całym wałku (nie w równym rzędzie —
    bez „korony”), dolne kępki obwisają o `opad`. Jedna zamknięta bryła."""
    c = np.asarray(c, float)
    obw = 2 * math.pi * math.sqrt((r1 * r1 + r2 * r2) / 2)
    gorki = []
    for i in range(ile):                                          # trzy przeplatane pasma: góra, środek, dół
        psi = (38.0, -10.0, -58.0)[i % 3] + rnd.uniform(-14, 14)
        th = 2 * math.pi * (i + rnd.uniform(-0.38, 0.38)) / ile * 1.0
        gorki.append((th, math.radians(psi), rnd.uniform(0.78, 1.28)))
    V, F, T, jas = [], [], [], []
    for i in range(segm):
        th = 2 * math.pi * i / segm
        E = _n([math.cos(th) * r2, 0.0, math.sin(th) * r1])
        for j in range(prz):
            psi = 2 * math.pi * j / prz
            s = 0.0
            for gt, gp, sk in gorki:
                d1 = (((th - gt + math.pi) % (2 * math.pi)) - math.pi) * obw / (2 * math.pi)
                d2 = (((psi - gp + math.pi) % (2 * math.pi)) - math.pi) * r
                ro = obw / ile * 0.98 * sk
                h = 1.0 - (d1 * d1 + d2 * d2 * 0.55) / (ro * ro)
                if h > 0:
                    s = max(s, math.sqrt(h) * (0.70 + 0.30 * sk))
            R = r * (0.62 + lob * s)
            V.append(c + np.array([r1 * math.cos(th), 0.0, r2 * math.sin(th)]) + E * (R * math.cos(psi))
                     + np.array([0.0, 1.0, 0.0]) * (R * math.sin(psi) - opad * max(0.0, -math.sin(psi)) * s))
            jas.append(min(1.0, max(0.0, 0.62 * s + 0.26 * math.sin(psi))))          # doliny między kępkami w cieniu
    for i in range(segm):
        i2 = (i + 1) % segm
        for j in range(prz):
            jj = (j + 1) % prz
            F.append([i * prz + j, i2 * prz + j, i2 * prz + jj, i * prz + jj])
            T.append("Rw0")
    cz = KS.siatka(S, V, F, T)
    cz["rampa"] = {str(n): ["Rw", [round(jas[k], 4) for k in f]] for n, f in enumerate(F)}
    return cz


def tasma(S, pts, r, ton, segm=6, ile=0, plaska=None, **kw):
    """Sznur / lamówka przez punkty (skrót nad loft)."""
    b = r if plaska is None else r * plaska
    kw.setdefault("konce", ("szpic", "szpic"))
    return loft(S, [tuple(round(float(v), 4) for v in p) for p in pts], r, b, ton, segm=segm, kopula=0.6,
                ile=ile or max(4, 2 * len(pts) - 1), bez_decymacji=True, **kw)
