# -*- coding: utf-8 -*-
"""SET PRISM ARCHMAGE — zbroja (kapelusz, szata, rękawiczki, pas, buty) Maga za Robuxy (D-333). Status: propozycja, nic w grze.
Wierne ikonom assets/processed/SklepPremium/Prism*.png i KotPrism.png. Klata metodą D-251 (płaty klaty_nowe), kapelusz, płaszcz
i poły z własnych tkanin (set_prism_wspolne). Budowa i kontrole: set_prism.py."""
import math
import random

import numpy as np

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie import klaty_nowe as KN
from swiat.postacie import set_lionheart_ksztalty as KS
from swiat.postacie import set_prism_wspolne as W

loft, kula = ZG.loft, ZG.kula
RX, BX = SZ.RX, SZ.BX
PAL = W.P
tasma, lustro, krysztal = W.tasma, W.lustro, W.krysztal
ZESTAW_ID = "set_prism"

SR = [{"ny": [0.35, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.35], "ton": "sd"}]
FI = [{"ny": [0.45, 1.0], "ton": "fj"}, {"ny": [-1.0, -0.5], "ton": "fd"}]
SEDNO = "Swiec_Blysk"                                              # gwiazdki błysku na kryształach (neon, puls)


def _s(kosc, budzet, neon=None, para=None, ruch=None):
    d = {"kosc": kosc, "budzet": budzet}
    for k, v in (("neon", neon), ("para", para), ("ruch", ruch)):
        if v:
            d[k] = v
    return d


def _rzecz(id_, rzecz, nazwa, nazwa_en, siatki, czesci, **kw):
    return SZ.przedmiot(id_, rzecz, nazwa, nazwa_en, PAL, (0, 0, 1, 1), siatki, czesci,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.55, 0.28, 1.0)},
                                {"nazwa": "tyl", "kamera": (-0.6, 0.3, -1.0)}], **kw)


def _ef(id_, nazwa, zaczepy):
    return SZ.efekty(id_, nazwa, "Prism Archmage", "mag", "legendary", "5CEFF6", "F765EC", zaczepy,
                     {SEDNO: {"neon": PAL["bl"], "puls": 0.7}}, "aura,puls")


def _se(q, n):
    c, s = math.cos(q), math.sin(q)
    return math.copysign(abs(c) ** (2.0 / n), c), math.copysign(abs(s) ** (2.0 / n), s)


# =========================================================================== KAPELUSZ Z KORONĄ PRYZMATU
# oś czuba (x, y, z, promień): stożek mieści się w aureoli półboga (promień 0,62, y 4,12–4,62), nad nią załamuje się na prawą
# stronę kota i kończy kryształem; u dołu wąski, więc uszy ras i rogi demona wychodzą obok niego przez rondo
CZUB = ((0.0, 3.36, -0.03, 0.86), (0.0, 3.46, -0.03, 0.735), (0.0, 3.62, -0.04, 0.655), (0.02, 3.90, -0.05, 0.545), (0.05, 4.18, -0.07, 0.455),
        (0.06, 4.46, -0.09, 0.375), (0.01, 4.70, -0.12, 0.320), (-0.17, 4.86, -0.15, 0.275), (-0.40, 4.85, -0.18, 0.238),
        (-0.61, 4.74, -0.20, 0.208), (-0.80, 4.69, -0.22, 0.190), (-0.93, 4.73, -0.23, 0.186))
KONIEC_KIER = (-0.82, 0.57, -0.07)


def _rondo(S):
    """Rondo z wypukłym środkiem (wierzch głowy v3 sięga y 3,35), pogrubionym brzegiem i łagodną falą; jedna zamknięta bryła."""
    #        promień, y, wykładnik, ton pasa za punktem
    prof = [(0.50, 3.45, 2.2, "f"), (0.80, 3.435, 2.7, "f"), (1.02, 3.40, 3.1, "f"), (1.16, 3.335, 2.9, "f"), (1.31, 3.275, 2.5, "fj"),
            (1.45, 3.255, 2.25, "fjj"), (1.505, 3.215, 2.2, "fd"), (1.505, 3.16, 2.2, "fd"), (1.455, 3.125, 2.25, "fc"),
            (1.28, 3.110, 2.5, "fd"), (1.05, 3.065, 3.1, "fc"), (0.60, 3.050, 2.6, "fc")]
    n = 44
    B = W.Bryla(S)
    rz, jas = [], []
    for r, y, wyk, _t in prof:
        w = []
        jas.append([])
        for j in range(n):
            q = 2 * math.pi * j / n
            cx, sz = _se(q, wyk)
            u = max(0.0, (r - 0.95) / 0.55) ** 1.5
            fala = u * (0.055 * math.sin(q) - 0.045 * math.cos(2 * q) + 0.022 * math.sin(3 * q + 0.7))
            w.append(B.w((r * cx, y + fala, -0.03 + 0.95 * r * sz)))
            jas[-1].append(0.60 + 0.12 * math.cos(q - 0.9) - 0.34 * max(0.0, 1.0 - max(0.0, r - 0.72) / 0.42) + 0.26 * max(0.0, (r - 1.2) / 0.3))
        rz.append(w)
    for i in range(len(prof) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            jj = jas[i][j], jas[i][j2], jas[i + 1][j2], jas[i + 1][j]
            B.f([rz[i][j], rz[i][j2], rz[i + 1][j2], rz[i + 1][j]], ("Rf", jj) if i < 6 else prof[i][3])
    for r_, y, t in ((rz[0], 3.45, "f"), (rz[-1], 3.05, "fc")):
        s = B.w((0.0, y, -0.03))
        for j in range(n):
            B.f([r_[j], r_[(j + 1) % n], s], t)
    return B.czesc()


def _czub(S):
    """Zagięty czub z zagnieceniami przy załamaniu i na karku oraz postrzępionym kołnierzem trzymającym kryształ."""
    pts, r = [q[:3] for q in CZUB], [q[3] for q in CZUB]
    P_, A_, _b = ZG.gesto(pts, r, r, 34)
    #          s, głębokość, kąt środka (0 = +X, 90 = tył −Z? — liczony niżej z punktu), półszerokość kąta
    zagn = ((0.235, 0.085, 300.0, 80.0), (0.345, 0.105, 120.0, 85.0), (0.470, 0.115, 180.0, 95.0), (0.580, 0.115, 185.0, 90.0), (0.70, 0.10, 20.0, 95.0), (0.80, 0.10, 170.0, 90.0))
    n, B = 28, W.Bryla(S)
    Q = np.array(P_, float)
    L = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    L /= L[-1]
    A = np.array([1.0, 0.0, 0.0])
    rz, ram, jas = [], [], []
    for i in range(len(Q)):
        T = W._n(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)])
        A = W._n(A - T * np.dot(A, T))
        C = np.cross(T, A)
        ram.append((Q[i], T, A.copy(), C))
        w, js = [], []
        for j in range(n):
            k = 360.0 * j / n
            f, cien = 1.0, 0.0
            for s0, gl, k0, sz in zagn:
                dk = abs((k - k0 + 180.0) % 360.0 - 180.0)
                if dk < sz:
                    m = math.cos(math.pi / 2 * dk / sz)
                    f -= gl * m * math.exp(-((L[i] - s0) / 0.026) ** 2)
                    f += gl * 0.60 * m * math.exp(-((abs(L[i] - s0) - 0.055) / 0.028) ** 2)
                    cien += 2.6 * gl * m * math.exp(-((L[i] - s0) / 0.022) ** 2) - 0.9 * gl * m * math.exp(-((L[i] - s0 - 0.055) / 0.03) ** 2)
            q = math.radians(k)
            d = A * math.cos(q) + C * math.sin(q)
            w.append(B.w(Q[i] + d * A_[i] * f))
            polysk = math.exp(-(((k - 292.0 + 180.0) % 360.0 - 180.0) / 13.0) ** 2) + 0.8 * math.exp(-(((k - 70.0 + 180.0) % 360.0 - 180.0) / 13.0) ** 2)
            js.append(0.50 + 0.22 * d[1] + 0.13 * d[0] + 0.05 * abs(d[2]) - cien + 0.17 * polysk * (0.62 > L[i] > 0.12)
                      - 0.30 * max(0.0, 1.0 - L[i] / 0.10))
        rz.append((w, f))
        jas.append(js)

    for i in range(len(Q) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            B.f([rz[i][0][j], rz[i][0][j2], rz[i + 1][0][j2], rz[i + 1][0][j]], ("Rf", [jas[i][j], jas[i][j2], jas[i + 1][j2], jas[i + 1][j]]))
    # postrzępiony kołnierz: siedem zębów rozchylonych wokół kryształu, wnętrze ciemne
    c, _T, A, C = ram[-1]
    D = W._n(KONIEC_KIER)
    A = W._n(A - D * np.dot(A, D))
    C = np.cross(D, A)
    r0 = A_[-1]
    zew, wew = [], []
    for j in range(n):
        q = 2 * math.pi * j / n
        h = (0.0, 0.5, 1.0, 0.5)[j % 4] * (0.22 if (j // 4) % 2 else 0.16)
        e = A * math.cos(q) + C * math.sin(q)
        zew.append(B.w(c + D * (0.045 + h) + e * r0 * (1.09 + h * 0.55)))
        wew.append(B.w(c + D * (0.030 + h * 0.88) + e * r0 * (0.93 + h * 0.55)))
    dno = [B.w(c + D * 0.0 + (A * math.cos(2 * math.pi * j / n) + C * math.sin(2 * math.pi * j / n)) * r0 * 0.72) for j in range(n)]
    s = B.w(c)
    p = B.w((0.0, 3.26, -0.03))                                    # spód schowany w rondzie, z zaokrągloną krawędzią
    sp = [B.w((B.V[k][0] * 0.72, 3.29, -0.03 + (B.V[k][2] + 0.03) * 0.72)) for k in rz[0][0]]
    B.O += [(q[j], q[(j + 1) % n]) for q in (rz[-1][0], zew, wew) for j in range(n)] + [(zew[j], wew[j]) for j in range(n)] + list(zip(wew, dno))
    for j in range(n):
        j2 = (j + 1) % n
        B.f([rz[-1][0][j], rz[-1][0][j2], zew[j2], zew[j]], "fd")
        B.f([zew[j], zew[j2], wew[j2], wew[j]], "fj")
        B.f([wew[j], wew[j2], dno[j2], dno[j]], "fc")
        B.f([dno[j], dno[j2], s], "fc")
        B.f([rz[0][0][j2], rz[0][0][j], sp[j], sp[j2]], "fd")
        B.f([sp[j2], sp[j], p], "fd")
    return B.czesc(), np.array(c), D


def helm():
    S = "Helm"
    cz = [_rondo(S)]
    czub, c, D = _czub(S)
    cz.append(czub)
    cz.append(krysztal(S, c - D * 0.06, c + D * 0.80, 0.245, segm=6, faza=0.0, bok=(0.0, 0.0, 1.0), ram=0.016, zmiana=1))
    # KORONA: trzy duże kryształy z przodu (ikona), mniejsze dookoła — także z tyłu
    cz.append(krysztal(S, (0.0, 3.33, 0.78), (0.0, 4.24, 0.80), 0.200, faza=0.0, bok=(1.0, 0.0, 0.0), ram=0.016, zmiana=0))
    cz.append(krysztal(S, (0.35, 3.33, 0.71), (0.50, 3.95, 0.76), 0.135, faza=0.3, bok=(1.0, 0.0, 0.0), ram=0.014, zmiana=2))
    cz.append(krysztal(S, (-0.35, 3.33, 0.71), (-0.50, 3.95, 0.76), 0.135, faza=-0.3, bok=(1.0, 0.0, 0.0), ram=0.014, zmiana=4))
    for x0, z0, x1, z1, y1, r, zm in ((0.09, -0.80, 0.11, -0.86, 4.04, 0.160, 1), (-0.26, -0.76, -0.38, -0.84, 3.76, 0.112, 3),
                                      (0.42, -0.70, 0.56, -0.79, 3.72, 0.106, 5), (-0.54, -0.60, -0.70, -0.68, 3.58, 0.078, 0)):
        cz.append(krysztal(S, (x0, 3.34, z0), (x1, y1, z1), r, faza=0.2 * zm, bok=(1.0, 0.0, 0.0), ram=0.012, zmiana=zm))
    cz.append(W.gwiazdka(SEDNO, (-0.080, 4.00, 0.965), 0.135, przod=(-0.1, 0.0, 1.0)))
    g = c + D * 0.44
    cz.append(W.gwiazdka(SEDNO, tuple(g + np.array([-0.06, 0.05, 0.235])), 0.115, przod=(0.0, 0.1, 1.0)))
    cz.append(W.gwiazdka(SEDNO, tuple(g + np.array([-0.06, 0.05, -0.235])), 0.105, przod=(0.0, 0.1, -1.0)))
    return _rzecz("prism_helm", "helm", "Kapelusz z Koroną Pryzmatu", "Prism Crown Hat",
                  {S: _s("Head", 9000), SEDNO: _s("Head", 200, neon=PAL["bl"])}, cz,
                  uszy={"kolor": PAL["f"], "srodek": PAL["u"]}, okrywa=SZ.GLOWA_WIERZCH,
                  ukrywa=ZG.WLOSY_HELMU + ("^Warkocz", "^Rog"), przechodzi=SZ.TWARZ_PRZECHODZI,      # rogi demona mieszczą się w czubie (jak w Kitsune)
                  efekty=_ef("prism_helm", "Kapelusz z Koroną Pryzmatu", {"Efekt_Iskry": (0.0, 3.9, 0.3)}))


# =========================================================================== SZATA Z PRYZMATYCZNEJ PRZĘDZY
PL = dict(gora=(0.82, 0.69), spod=(1.14, 0.96), y0=1.84, dol=0.47, kat=50.0, zlam=0.52)      # wymiary płaszcza Lionheart (mija ogon i ramiona)


PAS_A, PAS_B, PAS_N, PAS_CZ = 0.875, 0.765, 4.6, -0.028                # obwód srebrnego pasa (SZ.Pas + 0,03)
# poły wychodzą spod pasa (y 0,65) i rozchylają się nad futerkiem butów
DOL_T = KN.Tors(ys=[0.38, 0.50, 0.60, 0.665, 0.78], A=[0.975, 0.930, 0.875, 0.815, 0.795], B=[0.870, 0.825, 0.765, 0.705, 0.685],
                n=[3.5, 3.8, 4.2, 4.6, 4.6], zc=PAS_CZ)


def _obrys(k, y):
    """Odległość od osi kota do obrysu pasa i pół w kierunku pleców pod kątem k (płaszcz ma leżeć na zewnątrz)."""
    lista = []
    if y < 0.70:
        lista.append(DOL_T.przekroj(max(0.38, y)))
    if 0.60 < y < 0.96:
        lista.append((PAS_A + 0.012, PAS_B + 0.012, PAS_N, PAS_CZ))
    naj = 0.0
    for a, b, n, zc in lista:
        r0, r1 = 0.0, 2.0
        for _ in range(30):
            r = (r0 + r1) / 2
            if abs(r * math.sin(k) / a) ** n + abs((-r * math.cos(k) - zc) / b) ** n < 1.0:
                r0 = r
            else:
                r1 = r
        naj = max(naj, r0)
    return naj


def _plaszcz_pkt(u, t, h=0.0, kat=None):
    """Punkt płaszcza na plecach: u 0–1 (prawa → lewa strona kota), t 0–1 (kark → dół), h = odsunięcie na zewnątrz."""
    k = math.radians((kat or PL["kat"]) * (2.0 * u - 1.0))
    e = t ** 1.4
    rx = PL["gora"][0] + (PL["spod"][0] - PL["gora"][0]) * e
    rz = PL["gora"][1] + (PL["spod"][1] - PL["gora"][1]) * e
    y = PL["y0"] + (PL["dol"] + 0.045 * math.cos(2 * math.pi * 3.5 * u) - PL["y0"]) * t
    fala = (0.012 + 0.040 * t) * math.cos(2 * math.pi * 3.5 * u) + 0.05 + h
    p = np.array([(rx + fala) * math.sin(k), y, -(rz + fala) * math.cos(k)])
    r = float(np.hypot(p[0], p[2]))
    w = _obrys(k, y) + 0.082 + h + 0.35 * (fala - h - 0.012)
    return p * np.array([max(1.0, w / r), 1.0, max(1.0, w / r)])


def _plaszcz(SP, SD):
    """Płaszcz w dwóch ruchomych członach: fiolet → róż → koral, srebrny łuk lamówki, pod nim tęczowo-złoty pas i srebrny rąbek."""
    boki = [0.0, 0.034, 0.036] + [0.036 + 0.928 * i / 13.0 for i in range(1, 13)] + [0.964, 0.966, 1.0]
    nu = len(boki)

    def luk(u):                                                    # lamówka opada ku środkowi pleców (szpic z ikony)
        return 0.60 + 0.115 * math.cos(math.pi * (u - 0.5)) ** 2
    czesci = []
    for S, gorny in ((SP, True), (SD, False)):
        Z, tv, G = [], [], []
        for i, u in enumerate(boki):
            b = luk(u)
            if gorny:
                w = [(q, 0.0) for q in (0.0, 0.14, 0.28, 0.42, PL["zlam"] + 0.045)]
            else:
                w = [(PL["zlam"] - 0.03, -0.022), (PL["zlam"] + 0.04, -0.012), (b - 0.004, 0.0), (b, 0.022), (b + 0.058, 0.022), (b + 0.062, 0.0),
                     ((b + 0.062 + 0.915) / 2, 0.0), (0.915, 0.0), (0.919, 0.022), (1.0, 0.022)]
            brzeg = i in (0, 1, nu - 2, nu - 1)
            Z.append([_plaszcz_pkt(u, t, max(h, 0.022) if brzeg and h >= 0 else h) for t, h in w])
            G.append([_plaszcz_pkt(u, t, min(h, 0.0)) for t, h in w])
            tv.append([t for t, _h in w])
        Z = np.array(Z)

        def ton(i, j, rola, gorny=gorny, tv=tv):
            if rola == "wew":
                return "fd"
            if i in (0, nu - 2) or (not gorny and j in (3, 8)):
                return "sd" if rola == "rant" else "s"
            if not gorny and j in (2, 4, 7):
                return "sd"
            if rola == "rant":
                return "sd" if not gorny else "fd"
            t = [tv[i][j], tv[i][j + 1], tv[i + 1][j + 1], tv[i + 1][j]]
            if gorny or j < 3:
                return ("Rs", [0.04 + 0.92 * max(0.0, q - 0.08) for q in t])
            return ("Rs", [0.50 + 1.75 * (q - 0.70) for q in t])
        czesci.append(W.tkanina(S, Z, ton, grub=0.045, baza=G))
    return czesci


def _karczek(S):
    """Karczek na plecach: ciemnofioletowy trójkąt ze srebrną lamówką nad płaszczem (tył szaty czyta się warstwami)."""
    us = [0.0, 0.10, 0.22, 0.36, 0.48, 0.52, 0.64, 0.78, 0.90, 1.0]
    Z = []
    for u in us:
        dol = 0.17 + 0.24 * (1.0 - abs(2 * u - 1.0)) ** 1.1
        rz = [(0.02, 0.075), (dol * 0.5, 0.090), (dol - 0.045, 0.092), (dol - 0.042, 0.118), (dol, 0.118)]
        Z.append([_plaszcz_pkt(u, t, h - 0.012 * math.cos(2 * math.pi * 3.5 * u), kat=54.0) for t, h in rz])

    def ton(i, j, rola):
        if rola == "wew":
            return "fc"
        if j == 3:
            return "s" if rola == "zew" else "sd"
        return "sd" if j == 2 else ("f" if rola == "zew" else "fd")
    return W.tkanina(S, Z, ton, grub=0.045)


def _kolnierz(S):
    """Wysoki, rozchylony kołnierz za głową ze srebrnym brzegiem (z przodu przechodzi w klapy)."""
    Z = []
    for i in range(13):
        q = -52.0 + 104.0 * i / 12.0
        k = math.radians(q)
        op = (abs(q) / 52.0) ** 2
        w = []
        for t, h in ((0.0, 0.0), (0.45, 0.0), (0.80, 0.0), (0.82, 0.020), (1.0, 0.024)):
            rx, rz = 0.60 + 0.36 * t, 0.66 + 0.33 * t
            w.append(((rx + h) * math.sin(k), 1.72 + (0.40 - 0.13 * op) * t, -(rz + h) * math.cos(k)))
        Z.append(w)

    def ton(i, j, rola):
        if j >= 2 and rola != "wew":
            return "s" if j == 3 else "sd"
        if rola == "wew":
            return "s" if j == 3 or i in (0, 11) else "fc"
        return "s" if i in (0, 11) or rola == "rant" else "f"
    return W.tkanina(S, Z, ton, grub=0.055)


def _poly(SD):
    """Poły na biodrach: otwarte z przodu odwróconym V, dwie warstwy jak na ikonie (fiolet → róż, srebrny łuk, tęczowy brzeg), a w
    środku tęczowa podszewka."""
    TS = DOL_T
    y0, y1 = 0.76, 0.395

    def otw(v):
        return 0.050 + 0.100 * v ** 1.3
    kol = [0.0, 0.021, 0.0225] + [0.0225 + 0.955 * i / 17.0 for i in range(1, 17)] + [0.9775, 0.979, 1.0]
    nu = len(kol)
    Z, vv, G = [], [], []
    for i, u in enumerate(kol):
        a = min(u, 1.0 - u)
        b = 0.60 - 0.22 * math.exp(-(a / 0.11) ** 2)
        rz = [(0.0, 0.0), (0.27, 0.0), (b - 0.006, 0.0), (b, 0.024), (b + 0.105, 0.024), (b + 0.111, 0.0), (0.872, 0.0), (0.878, 0.024), (1.0, 0.024)]
        w, g = [], []
        for v, h in rz:
            so = otw(v)
            s = so + (2.0 - 2.0 * so) * u
            przod = min(1.0, max(0.0, (0.72 - abs(((s + 1) % 2) - 1)) / 0.12))      # pod płaszczem gładko
            fala = 0.034 * min(1.0, max(0.0, (v - 0.26) / 0.4)) * (1 + math.cos(2 * math.pi * 6 * u)) * min(1.0, a / 0.08)
            w.append(TS.p(((s + 1) % 2) - 1, y0 + (y1 - y0) * v, 0.018 + przod * (fala + (max(h, 0.024) if i in (0, 1, nu - 2, nu - 1) else h))))
            g.append(TS.p(((s + 1) % 2) - 1, y0 + (y1 - y0) * v, 0.018 + przod * fala))
        Z.append(w)
        G.append(g)
        vv.append([v for v, _h in rz])

    def ton(i, j, rola):
        if rola == "wew":
            return "fd"
        if i in (0, nu - 2) or j in (3, 7):
            return "sd" if rola == "rant" else "s"
        if j in (2, 4, 6) or rola == "rant" or i in (1, nu - 3):
            return "sd"
        t = [vv[i][j], vv[i][j + 1], vv[i + 1][j + 1], vv[i + 1][j]]
        if j < 3:
            return ("Rs", [0.02 + 0.92 * q for q in t])
        return ("Rs", [0.56 + 1.10 * (q - 0.50) for q in t])
    cz = [W.tkanina(SD, Z, ton, grub=0.045, baza=G)]
    # tęczowa podszewka z przodu: promienie od brosz (góra błękit i fiolet, dół złoto pośrodku i róż po bokach)
    P_, tt = [], []
    for i in range(12):
        x = -1.0 + 2.0 * i / 11.0
        w, t = [], []
        for j in range(6):
            v = j / 5.0
            s = x * (0.09 + 0.12 * v)
            w.append(TS.p(s, 0.76 - 0.375 * v, -0.012 + 0.016 * math.cos(math.pi * 3.0 * x) * v))
            t.append(0.88 - (0.46 + 0.34 * abs(x) ** 1.4) * v)
        P_.append(w)
        tt.append(t)

    def ton2(i, j, rola):
        if rola != "zew":
            return "fd"
        return ("Rt", [tt[i][j], tt[i][j + 1], tt[i + 1][j + 1], tt[i + 1][j]])
    cz.append(W.tkanina(SD, P_, ton2, grub=0.035))
    return cz


def klata():
    S, SN, SR_, SB, SP, SDP, SD = "Klata", "Naramiennik", "Rekaw", "Mankiet", "Plaszcz", "Plaszcz_Dol", "Dol"
    T = KN.T_FL
    cz = []
    ys = [0.90, 1.1, 1.5, 1.78]
    cz.append(loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys], [T.przekroj(y)[1] - 0.012 for y in ys], "fd",
                   n=3.4, segm=20, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.6, 1.0], "ton": "fc"}]))
    yp = KN.FL_PACHA_Y
    # tęczowa szata spodnia widoczna między połami (przechodzi w podszewkę pod pasem)
    sp = KN.plat(S, T, [(-0.19, 0.905), (0.0, 0.905), (0.19, 0.905)], [(-0.12, 1.62), (0.0, 1.60), (0.12, 1.62)], [(-0.19, 0.905), (-0.12, 1.62)],
                 [(0.19, 0.905), (0.12, 1.62)], 0.0, 0.045, lambda s, y, u, v, r: "Rt0" if r == "zew" else "fd", nu=7, nv=6, subsurf=0, bez_decymacji=True)
    cz.append(W.rampuj(sp, ("Rt0",), "Rt", lambda p: 0.99 - 0.16 * (1.6 - p[1]) - 0.05 * abs(p[0])))

    def ton(s, y, u, v, rola):
        if rola == "wew":
            return "fc"
        return "Rs0" if rola == "zew" else "fd"

    def przejscie(p):
        return 0.05 + 0.20 * (1.75 - p[1]) / 0.8 + 0.06 * abs(p[0])
    # przód płaszcza: dwie połówki rozchylone od brosz ku dołowi
    dol = [(0.155, 0.915), (0.27, 0.910), (0.38, 0.910), (0.5, 0.925)]
    lewa = [(0.155, 0.915), (0.105, 1.2), (0.045, 1.50), (0.07, 1.70), (0.13, 1.825)]
    gora = [(0.13, 1.825), (0.2, 1.82), (0.28, 1.79), (0.335, 1.74)]
    prawa = [(0.5, 0.925), (0.5, 1.2)] + KN.elipsa_sy((0.5, yp + 0.18), 0.165, 0.18, 270, 180, 7) + [(0.335, 1.74)]
    lp = KN.plat(S, T, dol, gora, lewa, prawa, 0.0, lambda s, y, u, v: 0.080 - 0.022 * np.clip((np.abs(s) - 0.3) / 0.2, 0.0, 1.0), ton, nu=9, nv=9,
                 subsurf=0, bez_decymacji=True)
    W.rampuj(lp, ("Rs0",), "Rs", przejscie)
    cz += [lp, lustro(lp)]
    sP = 0.665
    pl = KN.plat(S, T, [(0.5, 0.925), (0.7, 0.910), (1.0, 0.905), (1.3, 0.910), (1.5, 0.925)], [(sP, 1.8), (0.85, 1.765), (1.0, 1.75), (1.15, 1.765), (2 - sP, 1.8)],
                 [(0.5, 0.925), (0.5, 1.2)] + KN.elipsa_sy((0.5, yp + 0.18), 0.165, 0.18, 270, 360, 7) + [(sP, 1.8)],
                 [(1.5, 0.925), (1.5, 1.2)] + KN.elipsa_sy((1.5, yp + 0.18), 0.165, 0.18, 270, 180, 7) + [(2 - sP, 1.8)], 0.0, 0.06, ton, nu=11, nv=6,
                 subsurf=0, bez_decymacji=True)
    cz.append(W.rampuj(pl, ("Rs0",), "Rs", przejscie))
    # klapy kaftana: druga, krótsza warstwa z ostrym rogiem i srebrną lamówką (ikona)
    kl = KN.plat(S, T, [(0.115, 1.055), (0.24, 1.185), (0.40, 1.34)], [(0.050, 1.60), (0.18, 1.70), (0.31, 1.74)], [(0.115, 1.055), (0.050, 1.60)],
                 [(0.40, 1.34), (0.345, 1.50), (0.31, 1.74)], 0.070, 0.045, lambda s, y, u, v, r: "fd" if r != "zew" else ("fj" if v > 0.75 else "f"),
                 nu=5, nv=6, subsurf=0, bez_decymacji=True)
    cz += [kl, lustro(kl)]
    for pts, h, r in (([(0.160, 0.925), (0.112, 1.18), (0.062, 1.44)], 0.082, 0.036), ([(0.052, 1.58), (0.080, 1.33), (0.115, 1.045)], 0.122, 0.040),
                      ([(0.112, 1.045), (0.24, 1.180), (0.405, 1.345)], 0.115, 0.040)):
        l_ = KN.sciezka(S, T, pts, h, r, "s", segm=6, ile=8, konce=("szpic", "szpic"), tony=SR)
        cz += [l_, lustro(l_)]
    # wałek kołnierza schodzący do broszy i jego srebrny brzeg
    wal = KN.sciezka(S, T, [(0.30, 1.765), (0.20, 1.765), (0.105, 1.69), (0.025, 1.585)], 0.115, 0.078, "f", segm=8, ile=8, konce=("kopula", "szpic"), tony=FI)
    brz = KN.sciezka(S, T, [(0.335, 1.700), (0.235, 1.690), (0.140, 1.620), (0.040, 1.520)], 0.128, 0.034, "s", segm=6, ile=8, konce=("szpic", "szpic"), tony=SR)
    cz += [wal, lustro(wal), brz, lustro(brz)]
    # BROSZA: trójkątny pryzmat w srebrnej ramie
    zb = float(T.punkt(0.0, 1.50, 0.155)[2])
    cz.append(W.ramka_fasetowa(S, (0.0, 1.495, zb), W.wielokat(3, 0.265), 0.066, 0.055, tony=("s", "sd", "sj"), spod=0.09))
    cz.append(W.klejnot_plaski(S, (0.0, 1.495, zb), W.wielokat(3, 0.168), 0.115, spod=0.05, ram=0.010,
                               barwy=(("Rk", 0.02, 0.10), ("Rt", 0.02, 0.30), ("Rt", 0.62, 0.74))))
    cz.append(W.gwiazdka(SEDNO, (-0.030, 1.540, zb + 0.132), 0.075, przod=(-0.1, 0.1, 1.0)))
    cz += [_kolnierz(S), _karczek(S)]
    # NARAMIENNIKI: miękka fioletowa czapka barku ze srebrnym rąbkiem i gronem kryształów (prawy = obrót 180°)
    cz.append(loft(SN, [(0.60, 1.775, 0), (0.70, 1.790, 0), (0.84, 1.800, 0), (1.02, 1.805, 0), (1.19, 1.755, 0), (1.29, 1.690, 0)],
                   [0.24, 0.36, 0.42, 0.43, 0.37, 0.24], [0.12, 0.185, 0.225, 0.235, 0.195, 0.11], "f", n=2.5, segm=16, szer=(0, 0, 1),
                   konce=("kopula", "kopula"), kopula=0.6, ile=9,
                   bez_decymacji=True, tony=FI[:1]))
    ob = [(0.950 + 0.382 * _se(2 * math.pi * i / 18, 2.4)[0], 1.606 - 0.02 * math.cos(2 * math.pi * i / 18), 0.425 * _se(2 * math.pi * i / 18, 2.4)[1]) for i in range(18)]
    cz.append(W.obwod(SN, ob, 0.044, 0.058))
    for p0, d, dl, r, zm in (((1.10, 1.93, 0.00), (0.52, 0.85, 0.02), 0.66, 0.140, 0), ((1.03, 1.95, 0.17), (0.22, 0.95, 0.22), 0.42, 0.095, 2),
                             ((1.03, 1.95, -0.17), (0.26, 0.93, -0.24), 0.38, 0.090, 4), ((1.24, 1.85, 0.15), (0.84, 0.50, 0.24), 0.34, 0.075, 1),
                             ((1.21, 1.86, -0.15), (0.66, 0.70, -0.26), 0.23, 0.064, 3)):
        a = np.array(p0) - W._n(d) * 0.05
        cz.append(krysztal(SN, a, a + W._n(d) * (dl + 0.05), r, faza=0.3 * zm, bok=(0.0, 0.0, 1.0), ram=0.014 if r > 0.1 else 0.010, zmiana=zm))
    # RĘKAWY: wąskie, kończą się nad mankietem rękawiczki — trzonek kostura w łapie zostaje odsłonięty
    rk = W.rura(SR_, [(0.60, 1.79, 0), (0.74, 1.76, 0), (0.85, 1.61, 0), (0.87, 1.37, 0)], [0.24, 0.31, 0.335, 0.340], [0.27, 0.32, 0.335, 0.340], n=3.2, segm=16,
                ile=6, ton=lambda i, k, p, ny: "Rs0" if ny > -0.7 else "fc")
    cz.append(W.rampuj(rk, ("Rs0",), "Rs", lambda p: 0.06 + 0.22 * (1.8 - p[1]) / 0.45))
    mk = W.rura(SB, [(0.86, 1.47, 0), (0.86, 1.36, 0), (0.86, 1.265, 0), (0.86, 1.262, 0), (0.86, 1.185, 0), (0.86, 1.182, 0)],
                [0.272, 0.300, 0.332, 0.352, 0.358, 0.30], [0.272, 0.300, 0.332, 0.352, 0.358, 0.30], n=3.2, segm=18, konce=(0.10, 0.0),
                ton=lambda i, k, p, ny: ("fc" if i >= 5 else ("s" if p[1] < 1.262 else ("sd" if p[1] < 1.265 else "Rs0"))))
    cz.append(W.rampuj(mk, ("Rs0",), "Rs", lambda p: 0.28 + 0.36 * (1.47 - p[1]) / 0.21))
    # PŁASZCZ i POŁY
    cz += _plaszcz(SP, SDP) + _poly(SD)
    wz = SZ.Plaszcz(SP, SDP, dol=PL["dol"], kat=PL["kat"], gora=PL["gora"], spod=PL["spod"], y0=PL["y0"], zlam=PL["zlam"])
    siatki = {S: _s("UpperTorso", 9000), SEDNO: _s("UpperTorso", 100, neon=PAL["bl"]), SN: _s("LeftUpperArm", 2000, para="y180"),
              SR_: _s("LeftUpperArm", 900, para="y180"), SB: _s("LeftLowerArm", 900, para="x"), SD: _s("LowerTorso", 2400)}
    siatki.update(wz.siatki(budzet=(900, 1200), bieg=(2.5, 4.0), odchyl=(6.0, 8.0)))
    return _rzecz("prism_zbroja", "klata", "Szata z Pryzmatycznej Przędzy", "Prismweave Robe", siatki, cz,
                  zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA + ["LeftLowerArm", "RightLowerArm"], okrywa=[],
                  przechodzi=list(SZ.RAMIE_PRZECHODZI) + ["^Ogon"],
                  efekty=_ef("prism_zbroja", "Szata z Pryzmatycznej Przędzy", {"Efekt_Iskry": (0.0, 1.2, 1.0)}))


# =========================================================================== RĘKAWICZKI Z ODŁAMKÓW ŚWIATŁA
def rekawice():
    """Pulchna fioletowa łapa z paluszkami z przodu i z tyłu, błękitny odłamek na wierzchu i miękkie futerko na nadgarstku."""
    S = "Rekawica"
    X = RX
    cz = [loft(S, [(X, 1.12, 0), (X, 1.00, 0), (X, 0.86, 0.01), (X, 0.73, 0.01), (X, 0.62, 0.0)], [0.255, 0.285, 0.325, 0.33, 0.27],
               [0.255, 0.28, 0.315, 0.315, 0.25], "f", n=2.7, segm=20, konce=("szpic", "kopula"), kopula=0.45, ile=8, bez_decymacji=True, tony=FI)]
    for dx, y, z, r, sy in ((-0.112, 0.665, 0.180, 0.142, 1.42), (0.112, 0.665, 0.180, 0.142, 1.42), (-0.262, 0.725, 0.095, 0.128, 1.45),
                            (0.262, 0.725, 0.095, 0.128, 1.45), (-0.140, 0.675, -0.180, 0.145, 1.35), (0.140, 0.675, -0.180, 0.145, 1.35)):
        cz.append(kula(S, (X + dx, y, z), r, "f", skala=(0.98, sy, 1.05), segm=10, n=7, bez_decymacji=True, tony=FI))
        kr = 1.0 if z > 0 else -1.0
        cz.append(kula(S, (X + dx * 1.04, y + r * 0.72, z + kr * r * 0.72), r * 0.30, "fjj", skala=(0.8, 1.25, 0.6), segm=6, n=4, bez_decymacji=True))   # błysk
    for pts in ([(0.0, 0.79, 0.322), (0.0, 0.70, 0.318), (0.0, 0.60, 0.292), (0.0, 0.52, 0.20)],
                [(0.216, 0.86, 0.280), (0.220, 0.75, 0.268), (0.220, 0.65, 0.232), (0.216, 0.57, 0.15)],
                [(-0.216, 0.86, 0.280), (-0.220, 0.75, 0.268), (-0.220, 0.65, 0.232), (-0.216, 0.57, 0.15)],
                [(0.0, 0.80, -0.312), (0.0, 0.70, -0.312), (0.0, 0.60, -0.285), (0.0, 0.52, -0.19)]):                                                     # bruzdy
        cz.append(loft(S, [(X + a, b, c) for a, b, c in pts], [0.012, 0.023, 0.023, 0.016], [0.014, 0.026, 0.026, 0.016], "fc", segm=5,
                       konce=("szpic", "szpic"), ile=6, bez_decymacji=True))
    for kr in (1.0, -1.0):                                           # odłamek z przodu; z tyłu mniejszy, na zapięciu
        sk = 1.0 if kr > 0 else 0.62
        obr = [(0.0, 0.178 * sk), (-0.114 * sk, 0.028 * sk), (0.0, -0.170 * sk), (0.114 * sk, 0.028 * sk)]
        cz.append(W.klejnot_plaski(S, (X, 0.905 if kr > 0 else 0.93, 0.322 * kr), obr, 0.080 * sk, przod=(0.0, 0.04, kr), spod=0.06, ram=0.011 * sk,
                                   barwy=(("Rk", 0.18, 0.04), ("Rk", 0.42, 0.30), ("Rk", 0.52, 0.34), ("Rk", 0.30, 0.18))))
    cz.append(W.gwiazdka(SEDNO, (X - 0.035, 0.945, 0.400), 0.070, przod=(-0.2, 0.2, 1.0)))
    cz.append(W.futerko(S, (X, 1.140, 0.0), 0.255, 0.255, 0.106, random.Random(3), ile=12, segm=36, prz=9, opad=0.03, lob=0.85))
    return _rzecz("prism_rekawice", "rekawice", "Rękawiczki z Odłamków Światła", "Shardlight Gloves",
                  {S: _s("LeftHand", 5000, para="x"), SEDNO: _s("LeftHand", 60, para="x", neon=PAL["bl"])}, cz, zakrywa=SZ.DLONIE_ZAKRYWA,
                  efekty=_ef("prism_rekawice", "Rękawiczki z Odłamków Światła", {}))


# =========================================================================== PAS Z TĘCZOWYM RDZENIEM
def pas():
    S = "Pas"
    P_ = SZ.Pas(S, "s", "sd")
    A, B, N, CZ, y0, y1 = P_.A + 0.030, P_.B + 0.030, 4.6, P_.CZ, 0.648, 0.905
    cz = [KS.obrecz_pasa(S, A, B, CZ, N, [(0.18, y0 + 0.035, "sc"), (0.10, y0 + 0.035, "sc"), (0.075, y0, "sd"), (0.010, y0 + 0.004, "sd"),
                                          (-0.012, y0 + 0.045, "sc"), (0.010, y0 + 0.056, "s"), (0.004, (y0 + y1) / 2, "sj"), (0.012, y1 - 0.066, "sc"),
                                          (-0.010, y1 - 0.056, "sj"), (-0.014, y1 - 0.024, "sj"), (0.014, y1, "s"), (0.085, y1, "sc"),
                                          (0.115, y1 - 0.055, "sc"), (0.30, y1 - 0.060, "sc")], segm=36)]
    for i, (f, t) in enumerate(zip(cz[0]["f"], cz[0]["t"])):
        if t == "sj":
            p = np.mean([cz[0]["v"][q] for q in f], axis=0)
            k = math.degrees(math.atan2(p[0], p[2] - CZ)) % 90.0
            cz[0]["t"][i] = "sj" if 30.0 < k < 44.0 or 50.0 < k < 58.0 or p[1] > y1 - 0.05 else "s"
    zf, ym = CZ + B, 0.768
    # KLAMRA: srebrny sześciokąt z fasetami, w nim oszlifowany tęczowy rdzeń z kolorowymi pasami
    hx = W.wielokat(6, 0.270)
    c = (0.0, ym, zf + 0.045)
    cz.append(W.ramka_fasetowa(S, c, hx, 0.070, 0.055, tony=("s", "sj", "s", "sd", "sc", "sd"), spod=0.08))
    cz.append(W.klejnot_plaski(S, c, W.wielokat(6, 0.200), 0.062, stol=0.66, spod=0.05, ram=0.009,
                               barwy=(("Rk", 0.02, 0.12), ("Rt", 0.12, 0.06), ("Rt", 0.95, 0.80), ("Rt", 0.72, 0.86), ("Rt", 0.60, 0.70), ("Rt", 0.0, 0.05))))
    R = 0.200 * 0.66
    cz += W.pasy(S, c, W.wielokat(6, R), (0.36, -0.93), [-R, -0.080, -0.032, 0.012, 0.056, R], ("t1", "t2", "t3", "t4", "t5"), 0.030, 0.076)
    cz.append(W.gwiazdka(SEDNO, (-0.072, ym + 0.085, c[2] + 0.086), 0.080))
    # z tyłu i po bokach: małe srebrne romby z kryształem (pas nie jest gładki dookoła)
    for x, tyl in ((0.0, True), (0.44, True), (-0.44, True)):
        z, nx, nz = ZG.superelipsa_z(x, A, B, N)
        p = (x + nx * 0.004, ym, CZ - (z + nz * 0.004))
        cz.append(W.klejnot_plaski(S, p, [(0.0, 0.095), (-0.075, 0.0), (0.0, -0.095), (0.075, 0.0)], 0.050, przod=(nx, 0.0, -nz), spod=0.03, ram=0.010,
                                   zmiana=1))
    for zn in (1.0, -1.0):
        cz.append(W.klejnot_plaski(S, (zn * (A + 0.002), ym, CZ), [(0.0, 0.095), (-0.075, 0.0), (0.0, -0.095), (0.075, 0.0)], 0.050, przod=(zn, 0.0, 0.0),
                                   spod=0.03, ram=0.010, zmiana=2))
    # WISIORKI: wrzosowa pętla przez pas, węzeł i długi kryształ
    for zn in (1, -1):
        x = zn * 0.520
        z = CZ + ZG.superelipsa_z(x, A, B, N)[0] + 0.014
        cz.append(loft(S, [(x, 0.925, z - 0.05), (x, 0.905, z + 0.035), (x, 0.78, z + 0.050), (x, 0.645, z + 0.066)], 0.046, 0.040, "l", segm=8,
                       konce=("szpic", "szpic"), ile=6, bez_decymacji=True, tony=[{"kat": [20, 160], "ton": "lj"}, {"kat": [200, 340], "ton": "ld"}]))
        cz.append(kula(S, (x, 0.612, z + 0.074), 0.072, "l", skala=(1.0, 0.68, 1.0), segm=10, n=6, bez_decymacji=True, tony=[{"ny": [0.2, 1.0], "ton": "lj"}]))
        cz.append(krysztal(S, (x, 0.215, z + 0.215), (x, 0.605, z + 0.075), 0.084, rodzaj="diament", faza=0.0, bok=(1.0, 0.0, 0.0), ram=0.011, zmiana=0 if zn > 0 else 2))
    return _rzecz("prism_pas", "pas", "Pas z Tęczowym Rdzeniem", "Rainbow Core Belt",
                  {S: _s("LowerTorso", 5000), SEDNO: _s("LowerTorso", 60, neon=PAL["bl"])}, cz,
                  okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI,
                  efekty=_ef("prism_pas", "Pas z Tęczowym Rdzeniem", {"Efekt_Iskry": (0.0, 0.78, 1.0)}))


# =========================================================================== KRYSZTAŁOWE BUTY
def buty():
    SG, SS = "But_Golen", "But_Stopa"
    ch = W.rura(SG, [(BX, 0.170, 0), (BX, 0.235, 0), (BX, 0.300, 0), (BX, 0.380, 0), (BX, 0.455, 0)], [0.290, 0.283, 0.279, 0.282, 0.288],
                [0.282, 0.275, 0.271, 0.274, 0.280], n=3.2, segm=22, ile=9, konce=(0.08, 0.06),
                falda=lambda s, k: 1.0 - 0.055 * math.exp(-((s - 0.34) / 0.055) ** 2) * max(0.0, math.cos(math.radians(k + 60.0)))
                - 0.050 * math.exp(-((s - 0.56) / 0.055) ** 2) * max(0.0, math.cos(math.radians(k - 120.0))),
                ton=lambda i, k, p, ny: "fc" if abs(ny) > 0.8 else "f")
    cz = [ch]
    cz.append(W.futerko(SG, (BX, 0.418, 0.0), 0.272, 0.266, 0.092, random.Random(4), ile=12, segm=36, prz=9, opad=0.040, lob=0.85))
    for z0, dl in ((-0.285, -1.0),):                                 # szew i pętelka z tyłu cholewy
        cz.append(tasma(SG, [(BX, 0.345, z0 + 0.006), (BX, 0.26, z0 + 0.002), (BX, 0.17, z0 - 0.004)], 0.030, "fd", segm=6, plaska=0.6))
        cz.append(W.klejnot_plaski(SG, (BX, 0.240, z0 - 0.010), [(0.0, 0.078), (-0.056, 0.012), (0.0, -0.078), (0.056, 0.012)], 0.045, przod=(0.0, 0.0, dl),
                                   spod=0.03, ram=0.009, zmiana=1))
    # stopa: pulchny but z osobną podeszwą, obcasem, szwem noska i zawiniętym kryształowym czubkiem
    cz.append(loft(SS, [(BX, 0.115, -0.245), (BX, 0.130, -0.05), (BX, 0.135, 0.22), (BX, 0.135, 0.48), (BX, 0.130, 0.70)], [0.215, 0.285, 0.300, 0.300, 0.215],
                   [0.095, 0.120, 0.130, 0.142, 0.110], "f", n=2.7, segm=18, kopula=0.6, ile=9, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.0], "ton": "fj"}, {"ny": [-1.0, -0.5], "ton": "fd"}]))
    cz.append(tasma(SS, [(BX - 0.306, 0.090, 0.36), (BX - 0.262, 0.212, 0.385), (BX - 0.13, 0.270, 0.398), (BX, 0.283, 0.40), (BX + 0.13, 0.270, 0.398), (BX + 0.262, 0.212, 0.385), (BX + 0.306, 0.090, 0.36)],
                    0.020, "fc", segm=5, ile=11))
    cz.append(loft(SS, [(BX, 0.040, -0.225), (BX, 0.040, 0.05), (BX, 0.040, 0.45), (BX, 0.055, 0.72)], [0.225, 0.292, 0.308, 0.215], 0.046, "l", n=3.0,
                   segm=16, kopula=0.8, ile=8, bez_decymacji=True, tony=[{"ny": [-1.0, -0.4], "ton": "ld"}, {"ny": [0.2, 1.0], "ton": "lj"}]))
    cz.append(loft(SS, [(BX, 0.018, -0.245), (BX, 0.018, -0.02)], [0.225, 0.245], 0.060, "ld", n=4.0, segm=12, kopula=0.4, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.0], "ton": "l"}]))
    cz.append(W.szpon(SS, [(BX, 0.125, 0.640), (BX, 0.128, 0.780), (BX, 0.180, 0.905), (BX, 0.285, 0.970), (BX, 0.395, 0.940), (BX, 0.450, 0.855)],
                      [0.168, 0.150, 0.118, 0.084, 0.046], zmiana=1, ram=0.010, ile=9))
    cz.append(W.gwiazdka(SEDNO, (BX + 0.015, 0.275, 1.092), 0.062, przod=(0.35, 0.2, 1.0)))
    return _rzecz("prism_buty", "buty", "Kryształowe Buty", "Crystal Boots",
                  {SG: _s("LeftLowerLeg", 1900, para="x"), SS: _s("LeftFoot", 1700, para="x"), SEDNO: _s("LeftFoot", 60, para="x", neon=PAL["bl"])}, cz,
                  zakrywa=SZ.BUTY_ZAKRYWA, efekty=_ef("prism_buty", "Kryształowe Buty", {}))


def zestaw():
    return {"id": ZESTAW_ID, "nazwa": "Prism Archmage — legenda Maga za Robuxy", "klasa": "mag", "rzadkosc": "legendary", "bron": "prism_bron",
            "arkusz": None, "przedmioty": [helm(), klata(), rekawice(), pas(), buty()]}
