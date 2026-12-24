# -*- coding: utf-8 -*-
"""TARCZE V4 — sześć tarcz Wojownika od nowa według ikon (D-342, D-345), metodą pilota z bronie_ikony_v4.py.
Status: propozycja, nic w grze. Muszla Przypływu, Zwinięty Pancernik, Tarcza Zegara Słonecznego, Mur Kopczyków,
Skrzydło Smoka Burzy (Unique), Ster Okrętu (Unique).

    python -B swiat/postacie/bronie_ikony_v4_tarcze.py mapa [id …]      # wolne miejsce wokół tarczy (PNG w TMP)
    python -B swiat/postacie/bronie_ikony_v4_tarcze.py buduj [id …]     # GLB i _efekty.json do wynik/bronie_v4/
    python -B swiat/postacie/bronie_ikony_v4_tarcze.py podglad [id …]   # ikona | lico | 3/4 | tył | bok, bez Blendera
    python -B swiat/postacie/bronie_ikony_v4_tarcze.py kontrola [id …]  # bramki: ciało, zbroja, broń v4 setu, ziemia
    python -B swiat/postacie/bronie_ikony_v4_tarcze.py chwyt [id …]     # bramka gry tarcze_chwyt.kontroluj (7 ras)
    python -B swiat/postacie/bronie_ikony_v4_tarcze.py pomiar [id …]    # bramki + piksele (Blender) → pomiar_tarcze.json
    python -B swiat/postacie/bronie_ikony_v4_tarcze.py plansza [id …]   # tarcze.jpg

UKŁAD: jak tarcze w grze — lico +Z, przedramię wzdłuż +Y, tylna płaszczyzna z = ZB (0,32), środek (0, YC = 0,30).
Chwyt w grze (tarcze_gra.kot_tarczy) nie zależy od wymiarów modelu: pos i rot biorą się ze stałego chwytu
w tarcze_wdrozenie.json i tabel PRZESUNIECIE / POCHYLENIE_W_LAPIE. Nic poza pasami nie leży za płaszczyzną z = ZB.
Pasy (PASY) obejmują łapę i przedramię tam, gdzie naprawdę leżą przy dzisiejszym chwycie (spoczynek i blok).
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

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from swiat.postacie import bronie_ikony_v4 as J  # noqa: E402
from swiat.postacie.bronie_ikony_v4 import Model, _norm, bron, bryla, loft, obrot, petla, rura, soczewka, ustaw  # noqa: E402
from swiat.postacie.bronie_ikony_v4_wojownik import kula, plyta, pudlo, tony, wstega  # noqa: E402
from swiat.postacie.bronie_ikony_v4_mag import barwij, elips  # noqa: E402

# tarcza → broń v4 tego samego setu (id broni = id zbroi setu)
BRON = {"tarcza_muszla_przyplywu": "legenda_krol_topieli", "tarcza_zwiniety_pancernik": "legenda_pancernik",
        "tarcza_zegar_sloneczny": "pustynia_legenda_klepsydra", "tarcza_mur_kopczykow": "gory_legenda_pasterz",
        "tarcza_skrzydlo_smoka": "unique_smok", "tarcza_ster_okretu": "unique_kapitan"}
IDS = tuple(BRON)
YC, ZB = 0.30, 0.32
POMIAR = os.path.join(J.WYNIK, "pomiar_tarcze.json")
ZACZEPY = {}                                                             # id → {zaczep: punkt (układ tarczy)}
# pasy: (y, x środka, półszerokość wewnątrz, z najgłębiej z lewej, z prawej): przekroje łapy i przedramienia w układzie
# tarczy, a pod spodem tyle miejsca, ile w klipach zostawia zbroja (pas przy łokciu wchodził w naramiennik)
PASY = {"tarcza_muszla_przyplywu": ((0.10, 0.03, 0.225, -0.31, -0.31), (0.38, 0.09, 0.26, -0.46, -0.465)),
        "tarcza_skrzydlo_smoka": ((0.34, 0.0, 0.232, -0.205, -0.225), (0.62, 0.015, 0.235, -0.335, -0.42)),
        "tarcza_ster_okretu": ((0.48, 0.0, 0.24, -0.155, -0.155), (0.70, 0.01, 0.235, -0.215, -0.31)),
        "tarcza_mur_kopczykow": ((0.42, 0.0, 0.23, -0.20, -0.20), (0.61, 0.045, 0.24, -0.33, -0.345)),
        None: ((0.42, 0.0, 0.235, -0.185, -0.185), (0.60, 0.015, 0.23, -0.295, -0.315))}


def wpis(i):
    """Wpis tarczy z rodzajem broni setu: gra puszcza klipy według broni w prawej łapie (spoczynek młota to idle)."""
    return dict(J.wpis(i), rodzaj=J.wpis(BRON[i])["rodzaj"])


# =========================================================================== kontrola: wolne miejsce, broń setu, bramki
MAPA = (np.arange(-0.95, 0.951, 0.1), np.arange(-1.0, 1.601, 0.1), np.array([0.34, 0.46, 0.60, 0.75, 0.90]))


def mapa(ids, ex):
    """Najgorsza głębokość (3 rasy, klipy broni setu) na siatce XY dla pięciu wysokości nad tyłem tarczy → TMP/mapa_<id>.png."""
    from PIL import ImageDraw
    from swiat.postacie import bronie_v3_kontrola as K
    X, Y, Z = MAPA
    Q = np.stack(np.meshgrid(X, Y, Z, indexing="ij"), -1).reshape(-1, 3)
    zad = [(r, wpis(i), Q, K.ZBROJA) for i in ids for r in J.RASY]
    wyn = list(ex.map(J._glebokosci, zad))
    for n, i in enumerate(ids):
        pol = {g: (np.min if g == "ziemia" else np.max)([wyn[3 * n + k][g] for k in range(3)], axis=0).reshape(len(X), len(Y), len(Z)) for g in ("glowa", "tulow", "zbroja", "ziemia")}
        np.savez_compressed(os.path.join(J.TMP, "mapa_%s.npz" % i), X=X, Y=Y, Z=Z, **pol)
        kom, W = 13, len(X) * 13 + 16
        im = Image.new("RGB", (W * len(Z), len(Y) * kom + 20), "white")
        d = ImageDraw.Draw(im)
        for k, z in enumerate(Z):
            d.text((k * W + 2, 2), "%s z=%.2f" % (i[7:20], z), fill="black")
            for a in range(len(X)):
                for b in range(len(Y)):
                    g, t, q, zi = (pol[p][a, b, k] for p in ("glowa", "tulow", "zbroja", "ziemia"))
                    c = (150, 110, 60) if zi < 0 else (255, 80, 80) if g > 0.02 else (80, 80, 255) if t > 0.02 else (80, 200, 80) if q > 0.02 else (240, 240, 240)
                    y0 = 20 + (len(Y) - 1 - b) * kom
                    d.rectangle((k * W + a * kom, y0, k * W + a * kom + kom - 2, y0 + kom - 2), fill=c)
            for yy, kol in ((0.3, "black"), (0.0, "gray"), (1.0, "gray")):
                y0 = 20 + (len(Y) - 1 - (yy + 1.0) / 0.1) * kom + kom / 2
                d.line((k * W, y0, k * W + len(X) * kom, y0), fill=kol)
            d.line((k * W + len(X) * kom / 2, 20, k * W + len(X) * kom / 2, 20 + len(Y) * kom), fill="black")
        im.save(os.path.join(J.TMP, "mapa_%s.png" % i))
        print(os.path.join(J.TMP, "mapa_%s.png" % i), flush=True)


def _z_bronia(arg):
    """Tarcza i broń v4 setu w obu łapach: największe wejście jednej w drugą we wszystkich klipach; też klip i klatka."""
    rasa, i, glb, glb_broni = arg
    from swiat.postacie import bronie_v3_kontrola as K, bronie_gladkie_tarcze as TT, zbroje_gladkie as Z
    S, p, _b, W0, kt, Rt, tt, aktor, nazwy = J._scena(rasa, wpis(i))
    _S, _p, _b2, _W, kb, Rb, tb, _a, _n = J._scena(rasa, J.wpis(BRON[i]))
    pt, pb = K._punkty(glb, 5000), K._punkty(glb_broni, 5000)
    pt = pt[pt[:, 2] > ZB - 0.03]
    ot, ob = (Z.Powloka("x", "x", *TT.trojkaty_glb(g)) for g in (glb, glb_broni))
    m4 = lambda W, k: (np.array(W[k][0], float), np.array(W[k][1], float))                                        # noqa: E731
    (Rt0, tt0), (Rb0, tb0) = m4(W0, kt), m4(W0, kb)
    naj, gdzie, blisko = 0.0, "", 9.0
    for k in aktor.klipy:
        if k.nazwa not in nazwy:
            continue
        for f in range(0, k.dlugosc + 1, 2):
            W = S.KM._fk(p, S.KM._poza_klatki(p, k, f))
            (Rt1, tt1), (Rb1, tb1) = m4(W, kt), m4(W, kb)
            swiat_b = (pb @ Rb.T + tb - tb0) @ Rb0 @ Rb1.T + tb1
            swiat_t = (pt @ Rt.T + tt - tt0) @ Rt0 @ Rt1.T + tt1
            if np.any(swiat_b.min(0) > swiat_t.max(0)) or np.any(swiat_t.min(0) > swiat_b.max(0)):
                continue
            q1 = ((swiat_b - tt1) @ Rt1 @ Rt0.T + tt0 - tt) @ Rt
            q2 = ((swiat_t - tb1) @ Rb1 @ Rb0.T + tb0 - tb) @ Rb
            g = max(float(ot.glebokosc(q1[q1[:, 2] > ZB - 0.03], potwierdz=True).max(initial=0.0)), float(ob.glebokosc(q2, potwierdz=True).max()))
            if g > naj:
                naj, gdzie = g, "%s:%d" % (k.nazwa, f)
    return round(naj, 3), gdzie


# =========================================================================== kształty wspólne (układ tarczy: środek (0, 0), z = 0 to tył)
T0 = np.array([0.0, YC, ZB])
SKORA, SKORA_C = "6A4A30", "4A3222"
Z3 = np.array([0.0, 0.0, 1.0])


def krag(profil, kolor, segm=24, faza=0.0, a=0.0, b=0.0, zmien=None):
    """Bryła obrotowa wokół osi LICA: profil [(r, z)] od środka tyłu do środka lica; a, b: dodatek do promienia w x i y (owal).
    kolor(odcinek, bok, kąt środka boku w stopniach) → RRGGBB; zmien(nr, kąty, r, z) → (r, z) na wierzchołek (szczerby)."""
    k = np.asarray(segm, float) if np.ndim(segm) else faza + np.linspace(0, 360, segm, endpoint=False)          # segm: liczba boków albo lista kątów
    segm, sr = len(k), (k + np.diff(np.append(k, k[0] + 360)) / 2) % 360
    ringi = []
    for n, (r, z) in enumerate(profil):
        r_, z_ = np.full(segm, float(r)), np.full(segm, float(z))
        if zmien:
            r_, z_ = zmien(n, k, r_, z_)
        ringi.append(np.stack([(r_ + a) * np.cos(np.radians(k)), (r_ + b) * np.sin(np.radians(k)), z_], 1))
    kol = kolor if callable(kolor) else (lambda i, j, kt: kolor)
    return loft(ringi, lambda i, j: kol(i, j, sr[j]))


def jasno(kt, j, s, c):
    """Ton boku okrągłej bryły od kąta: światło z lewej góry, cień z prawej dołu (jak na ikonach)."""
    q = math.cos(math.radians(kt - 125))
    return j if q > 0.35 else s if q > -0.55 else c


def kamyk(obrys, z0, z1, faza, lico, skos, bok):
    """Ciosany kamień albo znak z obrysu (przeciwnie do zegara): podstawa w z0, lico w z1, ścięte brzegi; skos(kierunek boku)."""
    O = np.asarray(obrys, float)
    c, n = O.mean(0), len(O)
    d = O - c
    I = c + d * np.maximum(0.2, 1 - faza / np.linalg.norm(d, axis=1))[:, None]
    ring = lambda Q, z: np.column_stack([Q, np.full(n, z)])                                                            # noqa: E731

    def barwa(i, j):
        if i not in (0, 1):
            return lico
        e = O[(j + 1) % n] - O[j]
        q = _norm((e[1], -e[0])) @ _norm((-0.5, 0.85))
        f = skos if i == 1 else bok
        return f if isinstance(f, str) else f[0] if q > 0.3 else f[-1] if q < -0.3 else f[len(f) // 2]
    return loft([ring(O, z0), ring(O, z1 - faza * 0.8), ring(I, z1)], barwa)


def prostokat(kt, r, hw, hl):
    """Obrys prostokąta (półszerokość hw, półdługość hl) stojącego promieniście na okręgu r pod kątem kt."""
    a = math.radians(kt)
    e, w = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    return [e * r + e * x * hl + w * y * hw for x, y in ((-1, 1), (-1, -1), (1, -1), (1, 1))]


def wysokosc(czesci, x, y):
    """(z, normalna) najwyższej ściany części w punkcie (x, y) lica."""
    naj, nn = 0.0, Z3
    for V, F, _k in czesci:
        V, F = np.asarray(V, float), np.asarray(F, int)
        A, B_, C_ = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        pole = (B_[:, 0] - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (B_[:, 1] - A[:, 1]) * (C_[:, 0] - A[:, 0])
        ok = np.abs(pole) > 1e-9
        A, B_, C_, pole = A[ok], B_[ok], C_[ok], pole[ok]
        u = ((x - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (y - A[:, 1]) * (C_[:, 0] - A[:, 0])) / pole
        v = ((B_[:, 0] - A[:, 0]) * (y - A[:, 1]) - (B_[:, 1] - A[:, 1]) * (x - A[:, 0])) / pole
        w = (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9)
        if w.any():
            z = np.where(w, A[:, 2] + u * (B_[:, 2] - A[:, 2]) + v * (C_[:, 2] - A[:, 2]), -9)
            q = int(z.argmax())
            if z[q] > naj:
                n = _norm(np.cross(B_[q] - A[q], C_[q] - A[q]))
                naj, nn = float(z[q]), n if n[2] > 0 else -n
    return naj, nn


def znak(czesci, pkt, szer, kolor, nad=0.02, pod=0.05, krok=0.0, prosto=0.5, ostre=False):
    """Taśma (runa, pęknięcie, błyskawica) położona na licu części: pkt [(x, y)], krok > 0 zagęszcza długie odcinki."""
    P, S = [], []
    s = np.broadcast_to(np.asarray(szer, float), (len(pkt),))
    for n, q in enumerate(pkt):
        P.append(np.array(q, float))
        S.append(s[n])
        if krok and n < len(pkt) - 1:
            d = np.array(pkt[n + 1], float) - P[-1]
            ile = int(np.linalg.norm(d) / krok)
            for k in range(1, ile + 1):
                t = k / (ile + 1.0)
                P.append(np.array(q, float) + d * t)
                S.append(s[n] + (s[n + 1] - s[n]) * t)
    W = [wysokosc(czesci, *q) for q in P]
    N = [_norm(n * (1 - prosto) + Z3 * prosto) for _z, n in W]
    return wstega([(q[0], q[1], z) for q, (z, _n) in zip(P, W)], S, N, kolor, nad, pod, ostre)


def pasy(m, klamra=("E2B23C", "B5802F")):
    """Dwa skórzane pasy: na łapie i na przedramieniu, z klamrą na wierzchu ręki (widać je od tyłu)."""
    for y, xc, h, zl, zp in PASY.get(m.id, PASY[None]):
        h += 0.012
        P = [(xc - h, y, ZB + 0.035), (xc - h, y, zl + 0.09), (xc - h + 0.10, y, zl), (xc + h - 0.10, y, zp), (xc + h, y, zp + 0.09), (xc + h, y, ZB + 0.035)]
        m.dodaj(rura(P, 0.078, lambda i, j: SKORA if j in (0, 2) else SKORA_C, boki=4, plaska=0.34, os=(0, 1, 0), faza=np.pi / 4), kat=30)
        m.dodaj(kamyk([(-0.05, -0.065), (0.05, -0.065), (0.05, 0.065), (-0.05, 0.065)], 0.0, 0.045, 0.02, klamra[0], klamra[0], klamra[1]), kat=20,
                M=np.array([[0, 0, -1.0], [0, 1.0, 0], [1.0, 0, 0]]), t=(xc - h, y, (ZB + zl) / 2))


def skala(m, s, d=(0.0, 0.0, 0.0)):
    """Ostatnie dopasowanie całej tarczy do miejsca przy kocie (przed pasami); zwraca tę samą zamianę dla zaczepów."""
    f = lambda p: T0 + (np.asarray(p, float) - T0) * s + d                                                            # noqa: E731
    m.cz = {k: [(f(V), F, kol, kat) for V, F, kol, kat in c] for k, c in m.cz.items()}
    return f


# =========================================================================== TARCZA ZEGARA SŁONECZNEGO (Strażnik Klepsydry)
@bron("tarcza_zegar_sloneczny")
def zegar_sloneczny():
    """Ikona: gruby krąg z piaskowca z wyszczerbionym, wysokim rantem, zagłębiona tarcza z dwunastoma kreskami, wielki
    złoty klin wskazówki z cieniem. Kolory jak obuch Młota Strażnika Klepsydry; cztery główne kreski świecą."""
    m = Model("tarcza_zegar_sloneczny")
    m.neon["Swiec_Piasek"] = "FFC94A"
    J1, S1, C1, J2, S2, C2, BR = "F6D9A3", "E4B983", "C6925F", "E3A877", "CB8F64", "9C6249", "7A4A30"
    szczerby = {47: 0.93, 140: 0.90, 207: 0.91, 311: 0.93}              # kąt wyszczerbienia rantu → głębokość
    katy = np.sort(np.concatenate([[q for q in np.arange(5.0, 365, 10) if min(abs(q - s) for s in szczerby) > 7]] + [[s - 6, s, s + 7] for s in szczerby]))

    def zmien(n, k, r, z):
        if 2 <= n <= 4:
            for kt, w in szczerby.items():
                q = np.argmin(np.abs(k - kt))
                r[q] *= w + 0.02 * (n == 4)
                z[q] -= 0.035 * (n == 4)
        return r, z

    def kolor(i, j, kt):
        if i == -1 or i == 0:
            return C2
        if i in (1, 2):
            return jasno(kt, J2, S2, C2)
        if i == 3:
            return jasno(kt, J1, S1, J2)
        if i == 4:
            return J1 if kt < 47 or 140 < kt < 207 or kt > 311 else "EFCB92"
        return {5: BR, 6: C2, 7: S1, 8: BR}.get(i, "F0CF98")
    krazek = krag([(0.50, 0.0), (0.60, 0.012), (0.645, 0.06), (0.645, 0.15), (0.595, 0.215), (0.510, 0.215), (0.492, 0.198), (0.484, 0.160), (0.468, 0.160), (0.458, 0.115)], kolor, katy, zmien=zmien)
    m.dodaj(krazek, kat=16, t=T0)
    z = 0.115
    for q in range(12):
        kt = 30 * q
        if q % 3 == 0:
            m.dodaj(kamyk(prostokat(kt, 0.360, 0.058, 0.092), z - 0.02, z + 0.022, 0.012, BR, BR, BR), kat=20, t=T0)
            m.dodaj(kamyk(prostokat(kt, 0.360, 0.034, 0.068), z, z + 0.045, 0.014, "FFC94A", "FFC94A", "FFC94A"), "Swiec_Piasek", kat=20, t=T0)
        else:
            m.dodaj(kamyk(prostokat(kt, 0.372, 0.024, 0.052), z - 0.02, z + 0.022, 0.010, "8F5A3A", "8F5A3A", BR), kat=20, t=T0)
    # wskazówka: wysoki złoty klin, jasna ściana z lewej, ciemna z prawej, na tarczy jej cień
    m.dodaj(kamyk([(0.03, -0.15), (0.24, -0.27), (0.30, -0.16), (0.10, 0.02)], z - 0.02, z + 0.012, 0.01, "CF9C68", "CF9C68", "CF9C68"), kat=20, t=T0)
    P = [(0.27, 0.37, z - 0.01), (-0.12, 0.07, z - 0.01), (-0.01, -0.17, z - 0.01), (0.12, -0.05, z - 0.01), (-0.03, -0.07, z + 0.25), (0.02, -0.10, z + 0.25), (0.255, 0.335, z + 0.10)]

    def zloto(n):
        q = n @ _norm((-0.75, 0.62, 0.2))
        return "FFE27A" if q > 0.45 else "F0B93F" if q > -0.35 else "B87324"
    klin, _ = bryla(P, 0.022, zloto, lambda n: "FFF4BE")
    m.dodaj(klin, kat=12, t=T0)
    # pęknięcia rantu i tarczy
    for pk, s in (([(-0.40, 0.46), (-0.38, 0.385), (-0.33, 0.36)], 0.016), ([(0.43, 0.42), (0.38, 0.38), (0.385, 0.33)], 0.016), ([(-0.60, -0.12), (-0.53, -0.16), (-0.515, -0.23)], 0.016),
                  ([(0.40, -0.44), (0.36, -0.39), (0.385, -0.335)], 0.014), ([(-0.26, -0.20), (-0.17, -0.235), (-0.11, -0.19), (-0.04, -0.215)], 0.011), ([(0.21, 0.06), (0.25, 0.0), (0.22, -0.05)], 0.010)):
        m.dodaj(znak([krazek], pk, [s] + [s * 0.85] * (len(pk) - 2) + [0.003], C2, 0.008, 0.04), kat=20, t=T0)
    f = skala(m, (0.96, 0.96, 0.92))
    pasy(m, ("F0B93F", "C27F2C"))
    ZACZEPY[m.id] = {"Efekt_Orbita": T0 + (0, 0, z + 0.14), "Efekt_Iskry": T0 + (0.14, 0.20, z + 0.16), "Efekt_Smuga0": T0 + (0, -0.62, 0.11), "Efekt_Smuga1": T0 + (0, 0.62, 0.11)}
    ZACZEPY[m.id] = {k: f(v) for k, v in ZACZEPY[m.id].items()}
    return m


# =========================================================================== MUR KOPCZYKÓW (Kamienny Pasterz)
@bron("tarcza_mur_kopczykow")
def mur_kopczykow():
    """Ikona: owalna spiżowa rama, w niej suchy mur z płaskich szarych kamieni, na środku spiżowa obręcz ze świecącą
    spiralą, śniegowa czapa z falującym brzegiem na górze i mech na dole. Spiż i śnieg jak w Bijaku-Dzwonie."""
    m = Model("tarcza_mur_kopczykow")
    m.neon["Swiec_Spirala"] = "2FE3EE"
    BR, BJ, BC, BL, WN = "C88D4F", "E3B06B", "A0603F", "F7DDA0", "57302E"
    t = T0 + (0, -0.015, 0)
    A, B_ = 0.60, 0.725                                                    # półosie owalu ramy

    def rama(i, j, kt):
        if i in (-1, 0):
            return "7E4B36"
        return jasno(kt, *((BR, BR, BC), (BJ, BR, BC), (BL, BJ, BR), (BL, BJ, BJ), (BR, BC, BC), (WN, WN, WN), (WN, WN, WN))[i - 1])
    m.dodaj(krag([(-0.10, 0.0), (-0.02, 0.012), (0, 0.06), (0, 0.16), (-0.035, 0.215), (-0.085, 0.215), (-0.112, 0.175), (-0.118, 0.06)], rama, 28, 0.0, A, B_), kat=20, t=t)
    # mur: osiem rzędów kamieni, w środku miejsce na obręcz
    a, b = A - 0.10, B_ - 0.10
    rzedy = [(-0.605, -0.485, (0.02,)), (-0.485, -0.355, (-0.17, 0.13)), (-0.355, -0.225, (0.03,)), (-0.225, -0.110, (-0.19, 0.20)), (-0.110, 0.015, (-0.2, 0.2)), (0.015, 0.125, (-0.2, 0.2)),
             (0.125, 0.245, (-0.10, 0.16)), (0.245, 0.370, (0.06,)), (0.370, 0.480, (-0.13, 0.20)), (0.480, 0.60, (0.02,))]
    los = np.random.default_rng(11)
    LICA = (("A3A9BE", "C6CBDA", "6E7390"), ("8D93AB", "B4BACD", "5F6482"), ("B4B9CB", "D3D8E4", "7C819C"), ("7F859F", "A6ADC2", "565B78"))
    nr = 0
    for y0, y1, ciecia in rzedy:
        srodek = y0 < 0.12 and y1 > -0.12                                        # rzędy za obręczą: luka zamiast kamienia
        X = a * math.sqrt(max(0.05, 1 - (min(abs(y0), abs(y1)) * 0.65 + max(abs(y0), abs(y1)) * 0.35) ** 2 / b ** 2)) + 0.015
        gr = [-X] + list(ciecia) + [X]
        for n in range(len(gr) - 1):
            if srodek and n == 1:
                continue
            x0, x1, g = gr[n] + 0.006, gr[n + 1] - 0.006, 0.006
            c = los.uniform(0.022, 0.045, 6)
            O = [(x0 + c[0], y0 + g), (x1 - c[1], y0 + g + c[4] * 0.3), (x1, (y0 + y1) / 2 - c[5] * 0.5), (x1 - c[2] * 0.8, y1 - g), (x0 + c[3], y1 - g - c[0] * 0.3), (x0, (y0 + y1) / 2 + c[1] * 0.4)]
            l, j, d = LICA[nr % 4]
            m.dodaj(kamyk(O, 0.05, 0.150 + 0.045 * (nr * 7 % 5) / 4, 0.030, l, (j, l, d), (l, d, "4A4E68")), kat=16, t=t)
            nr += 1
    m.dodaj(krag([(0.19, 0.05), (0.245, 0.09), (0.255, 0.205), (0.228, 0.260), (0.172, 0.260), (0.155, 0.215)],
                 lambda i, j, kt: "17424F" if i == 5 or i == -1 else jasno(kt, *((BR, BC, BC), (BJ, BR, BC), (BL, BJ, BR), (BL, BL, BJ), (BC, "7E4B36", "7E4B36"))[i])), kat=20, t=t)
    fi = np.linspace(0.0, 2 * np.pi * 1.95, 22)
    r = np.linspace(0.018, 0.130, 22)
    m.dodaj(wstega([(q * math.cos(1.9 - f), q * math.sin(1.9 - f), 0.215) for q, f in zip(r, fi)], np.interp(np.arange(22), [0, 3, 18, 21], [0.016, 0.0205, 0.0225, 0.010]), Z3, "2FE3EE", 0.026, 0.02), "Swiec_Spirala", kat=30, t=t)
    # śniegowa czapa: gruba, z językami spływającymi na mur
    SN, SC = "F8FCFF", "B9D7E6"
    ow = lambda kt, d: ((A + d) * math.cos(math.radians(kt)), (B_ + d) * math.sin(math.radians(kt)))                   # noqa: E731
    O = [ow(k, d) for k, d in ((36, 0.035), (48, 0.055), (62, 0.045), (76, 0.065), (90, 0.06), (104, 0.065), (118, 0.045), (132, 0.055), (144, 0.035))]
    n = len(O)
    for k in np.linspace(149, 31, 21):                                    # dolny brzeg: zaokrąglone jęzory
        O.append(ow(k, -0.055 - 0.115 * min(1.0, (min(k - 31, 149 - k)) / 16) - 0.036 * math.cos(math.radians((k - 90) * 8.6 + 25))))
    m.dodaj(plyta(O, 0.145, 0.034, SN, lambda j: SN if j < n - 1 else SC, lambda j: "E9F5FB" if j < n - 1 else "A7CADD", 0.095, z0=0.148), kat=28, t=t)
    # mech
    for x, y, q, k in ((-0.35, -0.44, 0.085, 0), (-0.25, -0.53, 0.095, 1), (-0.13, -0.60, 0.075, 0), (0.36, -0.44, 0.08, 1), (0.27, -0.53, 0.085, 0)):
        m.dodaj(barwij(elips((q, q * 0.72, q * 0.8), 7, 5, "6FA23A"), (("9CCB55", "77A93E", "4E7F2E"), ("8ABB48", "659A36", "456F2A"))[k]), kat=45, t=t + (x, y, 0.185))
    f = skala(m, (0.955, 0.94, 1.0), (-0.022, 0.03, 0))
    pasy(m, (BJ, BC))
    ZACZEPY[m.id] = {"Efekt_Orbita": t + (0, 0, 0.255), "Efekt_Iskry": t + (0, 0, 0.255), "Efekt_Smuga0": t + (0, -0.71, 0.11), "Efekt_Smuga1": t + (0, 0.75, 0.14)}
    ZACZEPY[m.id] = {k: f(v) for k, v in ZACZEPY[m.id].items()}
    return m


# =========================================================================== STER OKRĘTU (Kapitan Kocia Bródka, Unique)
@bron("tarcza_ster_okretu")
def ster_okretu():
    """Ikona: drewniane koło z sześcioma toczonymi złotymi uchwytami i nitami, morskie szkło, na środku złoty iluminator
    z wielką kotwicą. Złoto jak ryba Kordelasa; połysk szkła świeci w iluminatorze i w sześciu okienkach."""
    m = Model("tarcza_ster_okretu")
    m.neon["Swiec_Szklo"] = "A6F7E6"
    Z, ZJ, ZC = "EFBC4D", "FBE08A", "B5802F"
    D, DJ, DC, DD = "93633D", "BB8454", "6E4629", "4E301D"

    def drewno(i, j, kt):
        if i in (-1, 0):
            return DD if (j // 2) % 2 else DC
        if i == 7:
            return "2B8C86"
        if i == 6:
            return DD
        kl = int(((kt + 30) % 360) // 60) % 2                               # klepki co 60°, na przemian dwa odcienie
        return jasno(kt, *((D, DC, DC), (D, D, DC), (DJ, DJ, D), ((DJ, "AC784B", D) if kl else ("A87447", "9A6A42", D)), (DC, DD, DD))[i - 1])
    m.dodaj(krag([(0.42, 0.0), (0.525, 0.012), (0.55, 0.055), (0.55, 0.155), (0.512, 0.205), (0.418, 0.205), (0.392, 0.175), (0.385, 0.075)], drewno, 24, 0.0), kat=20, t=T0)
    m.dodaj(krag([(0.24, 0.05), (0.292, 0.09), (0.297, 0.215), (0.272, 0.255), (0.240, 0.255), (0.224, 0.215), (0.222, 0.165)],
                 lambda i, j, kt: "1F6F72" if i in (-1, 6) else jasno(kt, *((Z, ZC, ZC), (ZJ, Z, ZC), (ZJ, ZJ, Z), ("FFF0B8", ZJ, Z), (Z, ZC, ZC), (ZC, ZC, ZC))[i])), kat=20, t=T0)
    prof = [(0.050, 0.515), (0.088, 0.525), (0.088, 0.572), (0.052, 0.590), (0.066, 0.640), (0.086, 0.695), (0.074, 0.738), (0.030, 0.757)]
    for q in range(6):
        kt = 90 + 60 * q
        k = (math.cos(math.radians(kt)), math.sin(math.radians(kt)), 0)
        M = ustaw(k)
        m.dodaj(obrot(prof, lambda i, j: (Z, "FFF0B8", Z, ZC, Z, ZJ, ZJ, ZJ)[i] if j in (4, 5) else (ZC, Z, ZC, ZC, ZC, ZC, Z, Z)[i] if j in (0, 1, 7) else (ZC, ZJ, ZC, ZC, Z, Z, ZJ, ZJ)[i], segm=8), kat=45, M=M, t=T0 + (0, 0, 0.108))
        s = np.array(k)
        m.dodaj(rura([s * 0.28 + Z3 * 0.12, s * 0.41 + Z3 * 0.12], 0.072, lambda i, j: DJ if j == 1 else D if j in (0, 2) else DC, boki=4, os=Z3, faza=np.pi / 4), kat=20, t=T0)
        m.dodaj(rura([s * 0.352 + Z3 * 0.12, s * 0.398 + Z3 * 0.12], 0.094, lambda i, j: ZJ if j in (1, 3) else Z, boki=4, os=Z3, faza=np.pi / 4), kat=20, t=T0)
        m.dodaj(kamyk([(s * 0.465)[:2] + 0.036 * np.array([math.cos(w), math.sin(w)]) for w in np.linspace(0, 2 * np.pi, 7)[:-1]], 0.19, 0.240, 0.016, ZJ, (ZJ, Z, ZC), Z), kat=20, t=T0)
        w = [kt + d for d in (17, 27, 37)]                                 # połysk szkła w okienku
        m.dodaj(wstega([(0.340 * math.cos(math.radians(v)), 0.340 * math.sin(math.radians(v)), 0.075) for v in w], (0.010, 0.022, 0.010), Z3, "A6F7E6", 0.016, 0.03), "Swiec_Szklo", kat=30, t=T0)
    for od, do, r, s in ((108, 168, 0.178, 0.020), (292, 325, 0.182, 0.014)):
        w = np.radians(np.linspace(od, do, 5))
        m.dodaj(wstega([(r * math.cos(v), r * math.sin(v), 0.165) for v in w], (0.006, s, s, s, 0.006), Z3, "A6F7E6", 0.014, 0.03), "Swiec_Szklo", kat=30, t=T0)
    # kotwica: jedna gruba płyta z obrysu, ucho z pierścienia
    pol = [(0.080, -0.180), (0.140, -0.122), (0.196, -0.104), (0.176, 0.022), (0.084, -0.052), (0.110, -0.078), (0.076, -0.115), (0.033, -0.132), (0.033, 0.058), (0.112, 0.050), (0.112, 0.105), (0.033, 0.105), (0.024, 0.150)]
    O = [(0.0, -0.212)] + pol + [(-x, y) for x, y in pol[::-1]]
    ob = lambda j: ZJ if (O[(j + 1) % len(O)][0] - O[j][0]) < 0.0 else Z                                              # noqa: E731
    m.dodaj(plyta(np.array(O) * 1.0 + (0, -0.008), 0.060, 0.016, "F7CE62", ob, ZC, 0.030, z0=0.205), kat=16, t=T0)
    k = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    m.dodaj(petla([(0.040 * math.cos(q), 0.166 + 0.040 * math.sin(q), 0.232) for q in k], 0.020, (ZJ, Z), 5, (0, 0.166, 0.232)), kat=50, t=T0)
    f = skala(m, (0.94, 0.94, 1.0), (0, 0.03, 0))
    pasy(m, (ZJ, ZC))
    ZACZEPY[m.id] = {"Efekt_Orbita": T0 + (0, 0, 0.27), "Efekt_Iskry": T0 + (0, 0, 0.27), "Efekt_Smuga0": T0 + (0, -0.75, 0.108), "Efekt_Smuga1": T0 + (0, 0.75, 0.108)}
    ZACZEPY[m.id] = {k: f(v) for k, v in ZACZEPY[m.id].items()}
    return m


# =========================================================================== MUSZLA PRZYPŁYWU (Król Topieli)
@bron("tarcza_muszla_przyplywu")
def muszla_przyplywu():
    """Ikona: otwarta małża: turkusowy wachlarz z falistym złotym brzegiem, dolna połowa wysunięta do przodu jak misa,
    wielka świecąca perła na zawiasie i woda przelewająca się przez brzeg, zakończona zawijasami. Woda jak w Szabli."""
    m = Model("tarcza_muszla_przyplywu")
    m.neon.update({"Swiec_Perla": "E8FFFB", "Swiec_Woda": "6FDCF0"})
    ZL, ZJ, ZC = "E2AE3E", "FFE08A", "A8742A"
    zloto = lambda i, j: ZJ if j in (0, 4) else ZC if j == 2 else ZL                                                  # noqa: E731
    H = np.array([0.0, 0.02])                                              # zawias
    # wachlarz: 7 żeber, na żebro: rowek, dwa barki, grzbiet; misa coraz wyżej ku brzegowi
    zeb, K0, K1 = 7, 172.0, 8.0
    kt = np.concatenate([[K0 + (K1 - K0) * (q + u) / zeb for u in (0.0, 0.27, 0.73)] for q in range(zeb)] + [[K1]])
    fal = np.array([0.0, 1.0, 1.0] * zeb + [0.0])
    dl = 0.640 + 0.185 * np.sin(np.radians(kt)) ** 1.3                    # wachlarz wyższy niż szerszy
    poziom = ((0.12, 0.075, 0.0), (0.45, 0.105, 0.026), (0.78, 0.165, 0.042), (0.965, 0.235, 0.046))      # (część promienia, wysokość lica, wypukłość żebra)

    def pkt(u, h, w):
        r = dl * u * (1 - 0.085 * (1 - fal) * min(1, u * 1.1))
        return np.column_stack([H[0] + r * np.cos(np.radians(kt)), H[1] + r * np.sin(np.radians(kt)), h + w * fal])
    n, ringi = len(kt), []
    for u, h, w in poziom:
        ringi.append(np.concatenate([pkt(u, h, w), pkt(u, max(0.0, h - 0.10), 0.0)[::-1]]))
    ringi.append(np.concatenate([pkt(0.985, 0.215, 0.03), pkt(0.985, 0.215, 0.03)[::-1]]))            # lico i tył schodzą się na brzegu
    WN = (("8FA8E6", "B4C3F5", "6F86CF"), ("2FBFA9", "6FEBD0", "188F88"), ("1FAE9C", "4FDCC2", "127A7B"), ("127A7B", "1FAE9C", "127A7B"))

    def kolor(i, j):
        if i == -1:
            return "8FA8E6"
        if j >= n - 1:
            return "178B87" if (j % 3) else "0F6468"
        s, j_, c_ = WN[min(i, 3)]
        return (c_, j_, s)[j % 3]
    wachlarz = loft(ringi, kolor)
    wachlarz = (wachlarz[0], wachlarz[1][:-2 * n], wachlarz[2][:-2 * n])   # ostatni pierścień ma zerową grubość: bez denka
    m.dodaj(wachlarz, kat=14, t=T0)
    # błyski żeber: jaśniejsza kreska na grzbiecie co drugiego żebra
    for z_ in (1, 2, 3, 4, 5):
        a = math.radians((kt[z_ * 3 + 1] + kt[z_ * 3 + 2]) / 2)
        L = dl[z_ * 3 + 1]
        m.dodaj(znak([wachlarz], [(H[0] + r * L * math.cos(a), H[1] + r * L * math.sin(a)) for r in (0.50, 0.68, 0.86)], (0.010, 0.026, 0.010), "C9FFF0", 0.006, 0.03), kat=20, t=T0)
    brzeg = np.concatenate([[[-0.36, H[1] + 0.02, 0.10]], pkt(0.985, 0.220, 0.045), [[0.36, H[1] + 0.02, 0.10]]])
    m.dodaj(rura(brzeg, 0.036, zloto, boki=5, os=Z3), kat=50, t=T0)
    # dolna połowa: misa wysunięta do przodu, z otworem pochylonym ku patrzącemu
    c = np.array([0.0, -0.055, 0.215])
    e, w_ = np.array([1.0, 0, 0]), _norm((0, -0.50, 0.80))
    dn = -np.cross(w_, e) if np.cross(w_, e)[1] > 0 else np.cross(w_, e)                # w głąb misy (w dół)
    k = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    fl = np.where(np.arange(20) % 2 == 0, 1.0, 0.90)
    misa = lambda rx, rz, d, f: np.array([c + e * rx * q * math.cos(a) + w_ * rz * q * math.sin(a) + dn * d for a, q in zip(k, f)])                 # noqa: E731
    R_ = [misa(0.27, 0.09, 0.300, fl ** 0.5), misa(0.51, 0.175, 0.215, fl), misa(0.64, 0.225, 0.04, fl), misa(0.655, 0.235, 0.0, fl), misa(0.585, 0.195, 0.0, fl), misa(0.545, 0.175, 0.045, fl)]
    for q in R_:
        q[:, 2] = np.maximum(q[:, 2], 0.005)
    m.dodaj(loft(R_, lambda i, j: "0F6468" if i == -1 else (("1FAE9C", "15807F"), ("35C9B0", "1A9A90"), ("63E6CB", "35C9B0"), ("1FAE9C",) * 2, ("15807F",) * 2)[i][j % 2] if i < 5 else "4B9FC4"), kat=16, t=T0)
    r2 = misa(0.645, 0.232, -0.012, fl)
    r2[:, 2] = np.maximum(r2[:, 2], 0.036)
    m.dodaj(petla(r2, 0.036, (ZL, ZJ), 5, c), kat=50, t=T0)
    # woda: lustro w misie, strumień przez przedni brzeg i zawijasy na końcu
    W, WJ, WC = "86D0E6", "CDF1FB", "5CA9CB"
    m.dodaj(loft([misa(0.50, 0.15, 0.05, np.ones(20)), misa(0.56, 0.185, 0.02, np.ones(20)), misa(0.44, 0.13, 0.0, np.ones(20))], "6FDCF0"), "Swiec_Woda", kat=30, t=T0)
    S = np.array([(0.075, -0.075, 0.30), (0.085, -0.175, 0.435), (0.095, -0.30, 0.435), (0.105, -0.45, 0.395), (0.10, -0.60, 0.350), (0.09, -0.71, 0.315)])
    sz = (0.13, 0.185, 0.165, 0.150, 0.165, 0.200)
    ring = lambda p, s, g: [(p[0] + s * x, p[1], p[2] + g * z) for x, z in ((-1, -0.6), (-0.82, 0.5), (-0.35, 0.8), (0.1, 1.0), (0.6, 0.75), (1, -0.6))]        # noqa: E731
    strum = loft([ring(p, s, 0.085) for p, s in zip(S, sz)], lambda i, j: (WJ, W, WJ, W, WC, WC)[j] if i >= 0 else W)
    m.dodaj(strum, kat=25, t=T0)
    for x0, x1, s in ((-0.075, -0.09, 0.019), (0.055, 0.06, 0.026), (0.165, 0.175, 0.016)):
        m.dodaj(wstega([(p[0] - 0.08 + x0 + (x1 - x0) * q + 0.045 * 0, p[1], p[2] + 0.085 * (0.9 if abs(x0) < 0.1 else 0.55)) for p, q in zip(S[1:], np.linspace(0, 1, 5))], (0.006, s, s, s, 0.006), (0, 0.25, 1.0), "6FDCF0", 0.018, 0.05), "Swiec_Woda", kat=30, t=T0)
    for x, y, zn, r in ((-0.125, -0.680, 1, 0.098), (0.300, -0.655, -1, 0.098), (0.085, -0.735, 1, 0.080)):          # spienione zawijasy
        fi = np.linspace(-1.0, 4.2, 8)
        P = [(x + zn * r * (1 - 0.13 * q) * math.cos(a), y + r * (1 - 0.13 * q) * math.sin(a), 0.385) for q, a in enumerate(fi)]
        m.dodaj(rura(P, np.linspace(0.060, 0.024, 8), lambda i, j: "F6FDFF" if j != 2 else WJ, boki=5, os=Z3), kat=50, t=T0)
    for x, y, q in ((-0.225, -0.50, 0.036), (0.345, -0.47, 0.030), (-0.17, -0.38, 0.024)):
        m.dodaj(kula(q, 7, 5, "6FDCF0", 1.25), "Swiec_Woda", kat=60, t=T0 + (x, y, 0.36))
    m.dodaj(kula(0.155, 13, 8, "E8FFFB"), "Swiec_Perla", kat=60, t=T0 + (0, 0.135, 0.275))
    f = skala(m, (0.95, 0.935, 0.89), (0.065, -0.086, 0))
    pasy(m, (ZJ, ZC))
    ZACZEPY[m.id] = {"Efekt_Orbita": T0 + (0, 0.135, 0.275), "Efekt_Iskry": T0 + (0.10, -0.56, 0.44), "Efekt_Smuga0": T0 + (0.09, -0.72, 0.36), "Efekt_Smuga1": T0 + (0, 0.845, 0.25)}
    ZACZEPY[m.id] = {k: f(v) for k, v in ZACZEPY[m.id].items()}
    return m


# =========================================================================== ZWINIĘTY PANCERNIK (Pancernik Ruin)
@bron("tarcza_zwiniety_pancernik")
def zwiniety_pancernik():
    """Ikona: kamienny pancernik zwinięty w kulę: wielka płyta barkowa i trzy zachodzące pasy, łeb z uszami i świecącym
    okiem w lewym dolnym rogu, łapy z pazurami, segmentowy ogon od dołu i duże runy. Kamień jak w Młocie Pancernika."""
    m = Model("tarcza_zwiniety_pancernik")
    m.neon["Swiec_Runy"] = "3DF0E4"
    K, KJ, KC, KK, RY = "82928D", "AAB7AE", "616B72", "D6E0D8", "424A50"
    KT = -20.0                                                             # oś pasów: w prawo i lekko w dół
    M = np.array([[math.cos(math.radians(KT)), -math.sin(math.radians(KT)), 0], [math.sin(math.radians(KT)), math.cos(math.radians(KT)), 0], [0, 0, 1.0]])
    c = np.array([0.075, 0.055, 0.0])
    R, h = 0.60, 0.47
    fi = np.radians(np.linspace(0, 180, 12))

    def luk(s, w):
        """Przekrój kuli w odległości s wzdłuż osi, promień razy w: łuk od tyłu przez lico; podstawa płaska w z = 0."""
        r = R * max(0.02, 1 - abs(s / R) ** 2.5) ** (1 / 2.5) * w
        return [(s, r * math.cos(a), h * (r / R) ** 0.9 * math.sin(a) ** 0.72) for a in fi]
    granice = (-0.575, -0.075, 0.180, 0.395, 0.580)
    ringi, op = [luk(granice[0], 0.70), luk(-0.53, 0.98), luk(-0.36, 1.03), luk(-0.17, 1.05), luk(-0.115, 1.055)], ["pas", "pas", "pas", "kraw"]
    for n in range(1, 4):                                                 # między pasami ciemny rowek, potem jasna krawędź i płyta
        a, b = granice[n], granice[n + 1]
        ringi += [luk(a - 0.022, 0.95), luk(a + 0.010, 0.95), luk(a + 0.020, 1.055), luk(a + 0.058, 1.060), luk(b - 0.040, 1.03 if n < 3 else 0.75)]
        op += ["row", "row", "row", "kraw", "pas"]
    op.append("row")

    def kolor(i, j):
        if i < 0 or i >= len(op):
            return KC
        if j == 11:
            return RY                                                     # tył
        if op[i] == "row":
            return RY
        q = 0 if j in (6, 7, 8, 9) else 1 if j in (3, 4, 5, 10) else 2                # góra jasna, dół ciemny (kąt 0 = góra osi)
        q = (1, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2)[j]
        return (KK, KJ, K)[q] if op[i] == "kraw" else (KJ, K, KC)[q]
    kula_ = loft(ringi, kolor)
    V = np.asarray(kula_[0]) @ M.T + c
    kula_ = (V, kula_[1], kula_[2])
    m.dodaj(kula_, kat=17, t=T0)
    # ogon: zachodzące segmenty z przodu kuli, od prawej ku dołowi
    ogon = []
    for n, a in enumerate(np.linspace(-8, -92, 7)):
        q = math.radians(a)
        r = 0.140 - 0.007 * n
        p, k = np.array([0.545 * math.cos(q) + 0.075, 0.535 * math.sin(q) + 0.035, 0.205]), np.array([math.sin(q), -math.cos(q), 0])
        ogon.append((*barwij(rura([p - k * 0.070, p - k * 0.052, p + k * 0.072], (r * 0.84, r * 1.06, r * 0.86), "S", boki=7, os=Z3), {"S": (KK, KJ, KJ) if n % 2 else (KJ, K, K)}),))
        m.dodaj(ogon[-1], kat=25, t=T0)
    # łeb: czaszka, pysk z płytami, nos
    osp = [(-0.235, 0.115, 0.330), (-0.300, 0.060, 0.390), (-0.375, -0.060, 0.400), (-0.430, -0.170, 0.365), (-0.470, -0.265, 0.325), (-0.492, -0.325, 0.300)]
    prom = (0.165, 0.215, 0.205, 0.158, 0.130, 0.088)
    leb = barwij(rura(osp, prom, "S", boki=8, os=(0.86, -0.50, 0), faza=np.pi / 8, plaska=0.92), {"S": (KJ, K, KC)}, g=0.42)
    m.dodaj(leb, kat=22, t=T0)
    for a, b, r0, r1 in ((3.05, 3.55, 0.172, 0.158), (3.95, 4.45, 0.145, 0.128)):         # zachodzące płyty pyska
        P = [np.array([np.interp(q, range(6), np.array(osp)[:, x]) for x in range(3)]) for q in (a, a + 0.06, b)]
        m.dodaj(barwij(rura(P, (r0 * 0.9, r0 * 1.08, r1 * 1.02), "S", boki=8, os=(0.86, -0.50, 0), faza=np.pi / 8, plaska=0.92), {"S": (KK, KJ, K)}, g=0.42), kat=22, t=T0)
    m.dodaj(kula(0.052, 7, 5, "33393F"), kat=40, t=T0 + (-0.500, -0.335, 0.345))
    # uszy: grube, stojące, z ciemnym środkiem
    for x, y, zz, kt, s in ((-0.475, 0.135, 0.375, 24, 1.0), (-0.180, 0.140, 0.465, -4, 1.0)):
        O = np.array([(-0.055, -0.03), (0.055, -0.03), (0.092, 0.075), (0.058, 0.185), (0.0, 0.255), (-0.058, 0.185), (-0.092, 0.075)]) * s
        q = math.radians(kt)
        O = O @ np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]])
        m.dodaj(kamyk(O, -0.045, 0.045, 0.028, KJ, (KK, KJ, K), K), kat=20, t=T0 + (x, y, zz))
        m.dodaj(kamyk(O * 0.60 + O.mean(0) * 0.36, 0.0, 0.058, 0.012, RY, RY, RY), kat=20, t=T0 + (x, y, zz))
    # łapy z pazurami
    for x, y, zz in ((-0.205, -0.375, 0.330), (0.115, -0.440, 0.305)):
        b, _ = pudlo((x - 0.115, x + 0.105), (y - 0.080, y + 0.260), (zz - 0.18, zz + 0.12), 0.038, tony(KK, KJ, K, g=0.45), lambda n: KK if n[1] > -0.2 else KJ, lambda p: p * (0.88 if p[1] > y else 1, 1, 1) + (0.12 * x if p[1] > y else 0, 0, 0))       # noqa: B023
        m.dodaj(b, kat=12, t=T0)
        for d in (-0.075, -0.005, 0.065):
            m.dodaj(rura([(x + d, y - 0.045, zz + 0.09), (x + d - 0.004, y - 0.10, zz + 0.115), (x + d - 0.008, y - 0.145, zz + 0.08)], (0.042, 0.034, 0.008), lambda i, j: "C3CDC3" if j in (0, 3) else "98A49E", boki=4, os=Z3), kat=30, t=T0)
    # runy: duże, po jednej lub dwie na pasie, romb na czole i oko
    G = {"N": [(-0.8, -1), (-0.8, 1), (0.8, -1), (0.8, 1)], "Z": [(-0.8, 0.9), (0.8, 0.9), (-0.7, -0.9), (0.8, -0.9)], "P": [(-0.5, -1.1), (-0.5, 1), (0.7, 0.45), (-0.4, -0.1)],
         "T": [(-0.7, 0.5), (0.1, 1.0), (0.1, -1.1)], "U": [(-1, 0.6), (-0.6, -0.6), (0.6, -0.6), (1, 0.6)], "M": [(-0.7, -0.9), (0.0, 0.9), (0.7, -0.9)]}
    for g, x, y, s, kt in (("N", 0.005, 0.445, 0.098, -14), ("Z", 0.255, 0.370, 0.086, -20), ("P", 0.150, 0.095, 0.092, -20), ("T", 0.455, 0.250, 0.078, -22), ("Z", 0.362, -0.005, 0.072, -20)):
        q = math.radians(kt)
        P = [(x + s * (a * math.cos(q) - b * math.sin(q)), y + s * (a * math.sin(q) + b * math.cos(q))) for a, b in G[g]]
        m.dodaj(znak([kula_], P, 0.0235, "3DF0E4", 0.022, 0.06, krok=0.13, prosto=0.75), "Swiec_Runy", kat=20, t=T0)
    for g, a, s in (("Z", -36, 0.058), ("N", -78, 0.056)):                  # runy na ogonie: w walce widać go najlepiej, bo tarcza patrzy w dół
        q, w = math.radians(a), math.radians(a + 90)
        x, y = 0.575 * math.cos(q) + 0.075, 0.565 * math.sin(q) + 0.035
        m.dodaj(znak(ogon, [(x + s * (u * math.cos(w) - v * math.sin(w)), y + s * (u * math.sin(w) + v * math.cos(w))) for u, v in G[g]], 0.018, "3DF0E4", 0.022, 0.05, prosto=0.35), "Swiec_Runy", kat=20, t=T0)
    romb = [(0.0, 0.075), (-0.052, 0.0), (0.0, -0.075), (0.052, 0.0), (0.0, 0.075)]
    m.dodaj(znak([leb], [(-0.335 + a * 0.95 + b * 0.35, 0.055 + b - a * 0.35) for a, b in romb], 0.021, "3DF0E4", 0.020, 0.06, prosto=0.7), "Swiec_Runy", kat=20, t=T0)
    for p, d in (((-0.268, -0.075), 1), ((-0.470, 0.000), -0.7)):
        oko = [(p[0] + 0.062 * a * d, p[1] + 0.062 * b) for a, b in ((-1.0, -0.55), (-0.1, 0.15), (0.85, 0.95))]
        m.dodaj(znak([leb], oko, (0.014, 0.044, 0.012), "3DF0E4", 0.034, 0.07, prosto=0.4), "Swiec_Runy", kat=20, t=T0)
    for pk in ([(0.03, 0.50), (0.0, 0.43), (0.03, 0.37), (-0.01, 0.31)], [(0.30, 0.40), (0.275, 0.34), (0.30, 0.30)], [(-0.38, 0.30), (-0.32, 0.31), (-0.28, 0.26)]):
        m.dodaj(znak([kula_], pk, [0.013] * (len(pk) - 1) + [0.003], RY, 0.007, 0.05, prosto=0.8), kat=20, t=T0)
    f = skala(m, (0.97, 0.97, 1.0))
    pasy(m, ("A7B3AB", "565C63"))
    ZACZEPY[m.id] = {"Efekt_Orbita": T0 + (0.075, 0.055, 0.50), "Efekt_Iskry": T0 + (0.12, 0.27, 0.50), "Efekt_Smuga0": T0 + (-0.48, -0.36, 0.30), "Efekt_Smuga1": T0 + (0.24, 0.62, 0.20)}
    ZACZEPY[m.id] = {k: f(v) for k, v in ZACZEPY[m.id].items()}
    return m


# =========================================================================== SKRZYDŁO SMOKA BURZY (Smoczy Rycerz Burzy, Unique)
SK_KAT, SK_X, SK_Y, SK_SR, SK_POZ = -25.0, 0.00308, 0.00278, (930, 930), (0.075, 0.133)              # ikona (px planszy ikon) → tarcza


def _skrz(px, py, z=0.0):
    """Piksel ikony skrzydła → punkt tarczy: obrót, żeby róg ominął głowę kota, potem skala."""
    a = math.radians(SK_KAT)
    x, y = px - SK_SR[0], SK_SR[1] - py
    return np.array([(x * math.cos(a) - y * math.sin(a)) * SK_X + SK_POZ[0], (x * math.sin(a) + y * math.cos(a)) * SK_Y + SK_POZ[1], z])


@bron("tarcza_skrzydlo_smoka")
def skrzydlo_smoka():
    """Ikona: skrzydło smoka: róg na nadgarstku, cztery grube kości, błona z trzech wklęsłych pól z poszarpanym dołem,
    mieniąca się od granatu po fiolet i turkus, wielka błyskawica przez całe lico. Stal, złoto i kryształ z Miecza Gromu."""
    m = Model("tarcza_skrzydlo_smoka")
    m.neon.update({"Swiec_Pekniecia": "5FD3FF", "Swiec_Krysztal": "2EC8FF"})
    ST, SJ, SC, GR = "7F93C4", "C9DDF2", "56669A", "39426F"
    ZL, ZJ, ZC = "CFA253", "F0DDA0", "8F6E42"
    kosci = [[(920, 712), (893, 765), (868, 822), (815, 878), (752, 916)],                      # od lewej: krawędź do płata, dwa palce, krawędź natarcia
             [(924, 716), (936, 800), (938, 885), (912, 990), (858, 1112)],
             [(930, 712), (985, 800), (1020, 910), (1022, 1040), (985, 1166)],
             [(940, 700), (1035, 780), (1098, 905), (1106, 1070), (1046, 1228)]]
    kosci[0][4:] = [(757, 918)]
    dol = [(762, 1000), (858, 1112), (985, 1166), (1046, 1228)]            # końce pól błony
    def na(P, t):
        P = np.array(P, float)
        s = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1)))
        return np.array([np.interp(t * s[-1], s, P[:, 0]), np.interp(t * s[-1], s, P[:, 1])])
    kon = [list(k) for k in kosci]
    kon[0] = [(920, 712), (893, 765), (868, 822), (825, 880), (762, 1000)]                     # pole pierwsze schodzi pod płat
    BL = [("3F4A80", "384274", "4C5894"), ("48528F", "3E4780", "5964A6"), ("5D58A2", "4B4A8E", "7069B8"), ("8E6CBC", "6C5AA8", "B388D0"), ("62AEC8", "4C8AB4", "8AD4DC")]   # granat → fiolet → róż i turkus
    czesci = []
    for q, wciecie in enumerate((0.26, 0.25, 0.24)):
        ringi, U = [], (0.0, 0.22, 0.5, 0.78, 1.0)
        for t in (0.05, 0.22, 0.42, 0.62, 0.81, 1.0):
            gora = []
            for u in U:
                tt = t * (1 - wciecie * (4 * u * (1 - u)) ** 0.8 * t ** 2)
                p = na(kon[q], tt) * (1 - u) + na(kosci[q + 1], tt) * u
                gora.append((*p, 0.130 - 0.075 * (4 * u * (1 - u)) ** 0.7 + 0.028 * (1 - t)))
            ringi.append([_skrz(*p) for p in gora] + [_skrz(p[0], p[1], 0.0) for p in gora[::-1]])
        blona = loft(ringi, lambda i, j, q=q: "2F375F" if j >= 4 or i < 0 or i > 4 else BL[i][(0, 1, 1, 2)[j]])
        czesci.append(blona)
        m.dodaj(blona, kat=12, t=T0)
    # kości: grube, z jasnym grzbietem, zakończone szponem
    kosc = lambda i, j: SJ if j == 1 else ST if j in (0, 2) else SC                                                   # noqa: E731
    for n, (P, r) in enumerate(zip(kosci, ((0.066, 0.058, 0.052, 0.056, 0.070), (0.056, 0.050, 0.046, 0.038, 0.012), (0.058, 0.052, 0.048, 0.040, 0.012), (0.074, 0.074, 0.070, 0.056, 0.014)))):
        P3 = [_skrz(*na(P, t), 0.125 + 0.02 * (n == 3)) for t in np.linspace(0, 1, 7)]
        k = rura(P3, np.interp(np.linspace(0, 4, 7), range(5), r), kosc, boki=6, os=(1.0, 0.3, 0), faza=0.0)
        czesci.append(k)
        m.dodaj(k, kat=25, t=T0)
    m.dodaj(kula(0.088, 7, 5, ST), kat=30, t=T0 + _skrz(757, 918, 0.115))                         # płat na końcu krawędzi
    m.dodaj(rura([_skrz(757, 922, 0.13), _skrz(738, 955, 0.16), _skrz(737, 985, 0.14)], (0.058, 0.040, 0.006), SJ, boki=5, os=Z3), kat=30, t=T0)
    # róg i złota obręcz z kryształem na nadgarstku
    rog = [_skrz(*p, z) for *p, z in ((925, 705, 0.15), (918, 684, 0.165), (904, 668, 0.17), (884, 660, 0.16), (860, 663, 0.14))]
    m.dodaj(rura(rog, (0.098, 0.084, 0.062, 0.040, 0.008), lambda i, j: "F4FCFB" if j == 1 else SJ if j in (0, 2) else "8FA9CE", boki=6, os=(1.0, 0.3, 0)), kat=25, t=T0)
    c = _skrz(934, 738)
    d = _norm(_skrz(925, 700) - _skrz(950, 790))
    m.dodaj(barwij(rura([c + Z3 * 0.156 - d * 0.05, c + Z3 * 0.156 - d * 0.035, c + Z3 * 0.156 + d * 0.045, c + Z3 * 0.156 + d * 0.06], (0.135, 0.155, 0.150, 0.125), "Z", boki=8, os=Z3, plaska=0.88), {"Z": (ZJ, ZL, ZC)}), kat=20, t=T0)
    M = ustaw(d)
    kr = [(-0.092, -0.02), (0.0, -0.17), (0.092, -0.02), (0.055, 0.085), (0.0, 0.130), (-0.055, 0.085)]
    m.dodaj(kamyk(np.array(kr) * 1.34, 0.10, 0.285, 0.022, ZC, (ZJ, ZL, ZC), ZL), kat=12, M=M, t=T0 + c)
    m.dodaj(soczewka(np.array(kr), 0.085, "2EC8FF", z0=0.270, h2=0.02), "Swiec_Krysztal", kat=10, M=M, t=T0 + c)
    # błyskawica: gruby zygzak od nadgarstka do dołu i dwie odnogi, z ciemnym konturem
    glowna = [(0.175, 0.455), (-0.045, 0.155), (0.165, 0.075), (-0.085, -0.225), (0.095, -0.295), (-0.055, -0.625)]
    odnogi = [[(-0.045, 0.155), (-0.150, 0.215), (-0.225, 0.100), (-0.345, 0.130)], [(0.165, 0.075), (0.255, 0.020), (0.225, -0.080), (0.290, -0.190)], [(-0.085, -0.225), (-0.190, -0.190), (-0.250, -0.300)]]
    glowna, *odnogi = [[(0.95 * x + 0.075, 0.93 * y + 0.016) for x, y in P] for P in [glowna] + odnogi]
    glowna[-1] = tuple(_skrz(962, 1098)[:2])                               # koniec na błonie, nie we wcięciu między płatami
    for P, s in [(o, [0.014] + [0.024] * (len(o) - 2) + [0.004]) for o in odnogi] + [(glowna, (0.012, 0.052, 0.060, 0.060, 0.050, 0.006))]:
        m.dodaj(znak(czesci, P, np.array(s) + 0.020, "2B3566", 0.012, 0.05, krok=0.10, prosto=0.85), kat=20, t=T0)
        m.dodaj(znak(czesci, P, s, "5FD3FF", 0.036, 0.03, krok=0.10, prosto=0.85), "Swiec_Pekniecia", kat=20, t=T0)
    pasy(m, (ZJ, ZC))
    wz = lambda px, py: T0 + _skrz(px, py, 0.18)                                                                      # noqa: E731
    ZACZEPY[m.id] = {"Efekt_Iskry": wz(985, 940), "Efekt_Orbita": T0 + c + (0, 0, 0.30), "Efekt_Smuga0": wz(1046, 1228), "Efekt_Smuga1": T0 + rog[-1],
                     "Efekt_Luk0": wz(868, 822), "Efekt_Luk1": wz(938, 885), "Efekt_Luk2": wz(912, 990), "Efekt_Luk3": wz(1022, 1000), "Efekt_Luk4": wz(1005, 860), "Efekt_Luk5": wz(1100, 950)}
    return m


# =========================================================================== zapis
def buduj(ids, wyj=None):
    """GLB + dzisiejszy _efekty.json z zaczepami przesuniętymi na nowy kształt (nazwy, części i reszta pól bez zmian)."""
    wyj = wyj or J.WYNIK
    os.makedirs(wyj, exist_ok=True)
    for i in ids:
        n = J.BRONIE[i]().zapisz(os.path.join(wyj, i + ".glb"))
        with open(os.path.join(J.GLADKIE, i + "_efekty.json"), encoding="utf-8") as f:
            e = json.load(f)
        if set(ZACZEPY[i]) != set(e["zaczepy"]) or {k for k in n if k.startswith("Swiec_")} != set(e["czesci"]):
            raise ValueError("%s: inne zaczepy albo części niż dziś" % i)
        for z, p in ZACZEPY[i].items():
            e["zaczepy"][z]["pos"] = [round(float(v), 4) + 0.0 for v in p]
        with open(os.path.join(wyj, i + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(e, f, ensure_ascii=False, indent=1)
        print("%-28s %d trójkątów %s" % (i, sum(n.values()), n), flush=True)


def _obraz(czesci, R, bok, sr, sk):
    """Mały rasteryzator (jak podglad pilota): części [(neon, V, N, F, kolory, nr)] → tablica RGB."""
    sw = _norm((-0.4, 0.7, 0.7))
    a, zb = np.full((bok, bok, 3), 238.0), np.full((bok, bok), -1e9)
    for neon, V, N, F, kolory, nr in czesci:
        P, M = (V - sr) @ R.T * sk + (bok / 2, bok / 2, 0), N @ R.T
        pal = np.array([[int(k[q:q + 2], 16) for q in (0, 2, 4)] for k in kolory], float)
        T = P[F]
        pole = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
        for f in np.nonzero(pole > 1e-6)[0]:
            A, B_, C_ = T[f]
            x0, x1 = int(max(0, T[f, :, 0].min())), int(min(bok - 1, T[f, :, 0].max() + 1))
            y0, y1 = int(max(0, T[f, :, 1].min())), int(min(bok - 1, T[f, :, 1].max() + 1))
            if x1 < x0 or y1 < y0:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            u = ((X - A[0]) * (C_[1] - A[1]) - (Y - A[1]) * (C_[0] - A[0])) / pole[f]
            v = ((B_[0] - A[0]) * (Y - A[1]) - (B_[1] - A[1]) * (X - A[0])) / pole[f]
            z = A[2] + u * (B_[2] - A[2]) + v * (C_[2] - A[2])
            ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > zb[y0:y1 + 1, x0:x1 + 1])
            n = M[F[f, 0]] + u[..., None] * (M[F[f, 1]] - M[F[f, 0]]) + v[..., None] * (M[F[f, 2]] - M[F[f, 0]])
            s_ = 1.0 if neon else np.clip(0.66 + 0.40 * (n @ sw), 0.5, 1.05)[..., None]
            zb[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]
            a[y0:y1 + 1, x0:x1 + 1][ok] = (np.ones(X.shape + (1,)) * s_ * pal[nr[F[f, 0]]])[ok]
    return Image.fromarray(np.clip(a[::-1], 0, 255).astype(np.uint8))


def podglad(ids, bok=430):
    """Sama tarcza bez Blendera: ikona | lico | 3/4 | bok | tył → TMP/podglad_tarcze.png."""
    im = Image.new("RGB", (bok * 5, bok * len(ids)), "white")
    ox = lambda k: np.array([[1, 0, 0], [0, math.cos(math.radians(k)), -math.sin(math.radians(k))], [0, math.sin(math.radians(k)), math.cos(math.radians(k))]])   # noqa: E731
    for w, i in enumerate(ids):
        o = Image.open(os.path.join(REPO, J.wpis(i)["ikona"])).convert("RGBA")
        o = o.crop(o.getbbox())
        o.thumbnail((bok - 10, bok - 10), Image.LANCZOS)
        im.paste(o, ((bok - o.width) // 2, w * bok + (bok - o.height) // 2), o)
        m = J.BRONIE[i]()
        cz = [(m.neon.get(n), *m.zlozone(n)) for n in sorted(m.cz)]
        V = np.concatenate([c[1] for c in cz])
        sr, sk = (V.min(0) + V.max(0)) / 2, bok * 0.94 / max(np.ptp(V[:, 1]), np.ptp(V[:, 0]), 1.3)
        for k, R in enumerate((np.eye(3), ox(14) @ J.obrot_y(38), J.obrot_y(-88), ox(10) @ J.obrot_y(160))):
            im.paste(_obraz(cz, R, bok, sr, sk), ((k + 1) * bok, w * bok))
    p = os.path.join(J.TMP, "podglad_tarcze.png")
    im.save(p)
    print(p)


# =========================================================================== bramki
def _twarz(arg):
    """% twarzy zasłonięty przez tarczę w spoczynku z trzech kierunków (przód, 3/4 z lewej, 3/4 z prawej): [dziś, nowa]."""
    rasa, i, glby = arg
    from swiat.postacie import koty_ras_v3 as B, bronie_gladkie_tarcze as TT
    S, p, _b, W0, kosc, Rb, tb, aktor, nazwy = J._scena(rasa, wpis(i))
    N, kl = 260, {k.nazwa: k for k in aktor.klipy}
    W = S.KM._fk(p, S.KM._poza_klatki(p, kl[nazwy[0]], 0))
    ruch = lambda X, b: (X - np.array(W0[b][1], float)) @ np.array(W0[b][0], float) @ np.array(W[b][0], float).T + np.array(W[b][1], float)   # noqa: E731
    s_ = list(B.siatki(rasa).values())
    cialo = np.concatenate([ruch(J._probki(s["V"], np.asarray(s["F"], int), 0.022), s["kosc"]) for s in s_])
    tw = ruch([J._probki(s["V"], np.asarray(s["F"], int), 0.022) for s in s_ if s["nazwa"] == "Twarz"][0], "Head")
    wyn = []
    for g in glby:
        X, naj = ruch(J._probki(*TT.trojkaty_glb(g), 0.018) @ Rb.T + tb, kosc), 0.0
        for kier in (B.KADRY["przod"], B.KADRY["34"], B.KADRY["34p"]):
            rzut = J._kamera(kier, 1.1, N)

            def bufor(P):
                x, y, gl = rzut(P)
                k = np.clip(y.astype(int), 0, N - 1) * N + np.clip(x.astype(int), 0, N - 1)
                z = np.full(N * N, 1e9)
                np.minimum.at(z, k, gl)
                return z
            zc, zt, zb = bufor(cialo), bufor(tw), bufor(X)
            t = (zt < 1e8) & (zt < zc + 0.01)
            naj = max(naj, 100.0 * float((t & (zb < zt)).sum()) / max(1, int(t.sum())))
        wyn.append(round(naj, 1))
    return wyn


def kontrola(ids, ex):
    """Dziś i nowa: głowa, tułów, reszta ciała, ziemia, zbroja próbna i zbroja setu, luz, broń v4 setu, twarz, siatka."""
    from swiat.postacie import bronie_v3_kontrola as K, bronie_ikony_v4_tarcze as Ja
    para = {i: (J.dzis_glb(i), J.nowa_glb(i)) for i in ids}
    klucze = [(i, n, r) for i in ids for n in (0, 1) for r in J.RASY]
    ciezkie = [ex.submit(K._ciezkie, (r, wpis(i), para[i][n], zb)) for i, n, r in klucze for zb in (K.ZBROJA, BRON[i])]
    luz = [ex.submit(K._luz, (r, wpis(i), para[i][n])) for i, n, r in klucze]
    bronie = [ex.submit(Ja._z_bronia, (r, i, para[i][n], J.nowa_glb(BRON[i]))) for i, n, r in klucze]
    twarz = {(i, r): ex.submit(Ja._twarz, (r, i, para[i])) for i in ids for r in J.RASY}
    wyn = {i: {"dzis": {}, "nowa": {}} for i in ids}
    for k, (i, n, r) in enumerate(klucze):
        a, b = ciezkie[2 * k].result(), ciezkie[2 * k + 1].result()
        d = {q: a[q] for q in ("glowa", "tulow", "reszta", "zbroja", "ziemia")}
        g, gdzie = bronie[k].result()
        wyn[i][("dzis", "nowa")[n]][r] = dict(d, zbroja_setu=b["zbroja"], luz=luz[k].result()[1], bron=g, bron_gdzie=gdzie, twarz=twarz[i, r].result()[n])
    P = ("glowa", "tulow", "zbroja", "zbroja_setu", "bron")
    for i in ids:
        d, q = wyn[i]["dzis"], wyn[i]["nowa"]
        zle = []
        for r in J.RASY:
            zle += ["%s/%s %.3f→%.3f" % (p, r, d[r][p], q[r][p]) for p in P if q[r][p] > d[r][p] + 0.03 + 1e-9]
            if q[r]["ziemia"] < min(0.0, d[r]["ziemia"]) - 1e-9:
                zle.append("ziemia/%s %.3f→%.3f" % (r, d[r]["ziemia"], q[r]["ziemia"]))
            if q[r]["luz"] > max(K.LUZ_ZERO, d[r]["luz"]):
                zle.append("luz/%s %.3f" % (r, q[r]["luz"]))
            if q[r]["twarz"] > d[r]["twarz"] + 1.0:
                zle.append("twarz/%s %.1f→%.1f%%" % (r, d[r]["twarz"], q[r]["twarz"]))
        from swiat.postacie import bronie_gladkie_tarcze as TT
        for w, g in zip(("dzis", "nowa"), para[i]):
            o, t = K.otwarte(g)
            V = TT.trojkaty_glb(g)[0]
            V = V[V[:, 2] > ZB - 0.03]
            wyn[i][w + "_siatka"] = {"trojkaty": t, "otwarte": o, "rozmiar": np.round(np.ptp(V, axis=0), 2).tolist(), "tyl": round(float(V[:, 2].min()), 3)}
        s, s0 = wyn[i]["nowa_siatka"], wyn[i]["dzis_siatka"]
        if not 1500 <= s["trojkaty"] <= 2600:
            zle.append("trójkąty %d" % s["trojkaty"])
        if s["otwarte"]:
            zle.append("otwarte krawędzie %d" % s["otwarte"])
        for n, a in enumerate("xy"):
            if s["rozmiar"][n] > 1.155 * s0["rozmiar"][n]:
                zle.append("rozmiar %s %.2f→%.2f" % (a, s0["rozmiar"][n], s["rozmiar"][n]))
        wyn[i]["niezdane"] = zle
        mx = lambda w, p: (min if p == "ziemia" else max)(wyn[i][w][r][p] for r in J.RASY)                          # noqa: E731,B023
        print("%-26s %s  trójkąty %d→%d  otwarte %d→%d  rozmiar %s→%s  broń w %s | %s" % (
            i, "  ".join("%s %.3f→%.3f" % (p, mx("dzis", p), mx("nowa", p)) for p in ("glowa", "tulow", "reszta", "zbroja", "zbroja_setu", "bron", "ziemia", "luz", "twarz")),
            s0["trojkaty"], s["trojkaty"], s0["otwarte"], s["otwarte"], s0["rozmiar"], s["rozmiar"], q[J.RASY[0]]["bron_gdzie"], "; ".join(zle) or "OK"), flush=True)
    return wyn


def gdzie(ids, ex):
    """Które punkty nowej tarczy (układ środka tarczy) i pasów wchodzą najgłębiej — do poprawiania kształtu bez zgadywania."""
    from swiat.postacie import bronie_v3_kontrola as K
    zad = [(i, z, K._punkty(J.nowa_glb(i), 9000)) for i in ids for z in (K.ZBROJA, BRON[i])]
    for (i, z, Q), r in zip(zad, ex.map(J._glebokosci, [("czlowiek", wpis(i), Q, z) for i, z, Q in zad])):
        for nz, maska in (("tarcza", Q[:, 2] >= ZB - 0.03), ("pasy", Q[:, 2] < ZB - 0.03)):
            for g, w in r.items():
                w_, q = w[maska], Q[maska] - T0
                n = np.argsort(w_ if g == "ziemia" else -w_)[:240:60]
                if (g == "ziemia" and w_[n[0]] < 0.05) or (g != "ziemia" and w_[n[0]] > 0.03):
                    print("%-20s %-24s %-6s %-6s" % (i[7:], z, nz, g), "  ".join("%.2f @ (%.2f %.2f %.2f)" % (w_[k], *q[k]) for k in n), flush=True)


def _chwyt_raz(arg):
    i, glb, rasy = arg
    from swiat.postacie import tarcze_chwyt as TC, bronie_gladkie_tarcze_las, bronie_gladkie_pustynia, bronie_gladkie_gory_wojownik, bronie_gladkie_unique_gory  # noqa: F401
    w = TC.kontroluj(i[7:], glb, TC._postacie(rasy))
    sw, _l = TC.kontroluj_swiat(glb)
    return w, min((v[0], r, k, v[1]) for r, kl in sw.items() for k, v in kl.items())


def chwyt(ids, ex):
    """Bramka gry (tarcze_chwyt.kontroluj): odstęp od gołego kota i 7 ras w każdym klipie walki, luka do łapy, świat."""
    from swiat.postacie import bronie_ikony_v4_tarcze as Ja
    c = json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}
    zad = [(i, g, True) for i in ids for g in (J.dzis_glb(i), J.nowa_glb(i))]
    for (i, g, _r), (w, sw) in zip(zad, ex.map(Ja._chwyt_raz, zad)):
        nz = "nowa" if g == J.nowa_glb(i) else "dzis"
        naj = min([("goły", w["najgorszy"]["odstep"], w["najgorszy"]["klip"], w["najgorszy"]["bryla"])] + [(r, v["odstep"], v["klip"], v["bryla"]) for r, v in w["rasy"].items()], key=lambda x: x[1])
        c.setdefault(i, {}).setdefault("chwyt", {})[nz] = {"odstep_min": naj, "ziemia_min": w["ziemia_min"], "luka": w["luka"], "swiat_min": sw, "czysto": w["czysto"]}
        print("%-26s %-5s odstęp min %+.3f (%s %s %s)  ziemia %+.3f  luka łapa %+.3f przedramię %+.3f  lewa min %+.3f  świat %+.3f %s  czysto %s" % (
            i, nz, naj[1], naj[0], naj[2], naj[3], w["ziemia_min"], w["luka"]["lapa"], w["luka"]["przedramie"], w["luka"]["lewa_min"], sw[0], sw[1:], w["czysto"]), flush=True)
    _zapisz(c)


def _zapisz(c):
    with open(POMIAR, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)


# =========================================================================== rendery: kot z tarczą i bronią v4 setu
# kierunki od kota ku kamerze (układ kota: +Z przód, −X prawy bok); kamery walki z OdtwarzaczWalki2
# (testy/walka_bez_studia.py): własny Wojownik widziany z prawej i z tyłu, przeciwnik-Wojownik z przodu od strony tarczy
UJECIA = {"spoczynek": ("sp", 0, (0.62, 0.16, 1.0), 1.1), "blok": ("blok", 9, (10.9, 2.6, 13.0), 1.12),
          "atak": ("atak", 13, (7.9, 3.0, 13.5), 1.3), "wlasny blok": ("blok", 9, (-10.9, 2.4, -4.0), 1.12), "wlasny atak": ("atak", 13, (-7.8, 2.9, -10.5), 1.3)}


def renderuj(rasa, zad, rozmiar=420, probki=8, bron_=True):
    """zad: [(klucz, id tarczy, glb, nazwa ujęcia)] → {klucz: png}; w prawej łapie broń v4 tego samego setu."""
    import copy
    from swiat.postacie import przymiarka_v3 as P, koty_ras_v3 as B, koty_ras_v3_rasy as R, bronie_gladkie as BG
    from swiat.postacie import bron_w_zbroi as BZ
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    R.zaladuj(rasa)
    P.gra()
    os.makedirs(B.CACHE, exist_ok=True)
    kat = os.path.join(J.TMP, "render_tarcze")
    os.makedirs(kat, exist_ok=True)
    tmp, png, cialo = B._dane_ciala(rasa)
    p, _ = B._pakiet(rasa, tmp, nowy=True)
    for k in BG.aktor("kot_wojownik").klipy:
        k = copy.deepcopy(k)
        k.nazwa = "w:" + k.nazwa
        p.klipy.append(k)
    pak = os.path.join(kat, "pakiet_%s.json" % rasa)
    zapisz_json(pakiet([p]), pak)

    def rzecz(w, glb):
        k = w["kot"]
        kosc, Rk, t = p._ramka_zaczepu(k["zaczep"])
        v = razy_wektor(Rk, k["pos"])
        return {"glb": glb, "kosc": kosc, "t0": [t[j] + v[j] for j in range(3)], "R0": [list(r) for r in mnoz(Rk, macierz_obrotu(*k["rot"]))]}
    koty, wyn = [], {}
    for klucz, i, glb, uj in zad:
        poza, f, kier, marg = UJECIA[uj]
        naz = BZ.klipy_walki("wojownik", wpis(i)["rodzaj"])
        klip = next(n for n in naz if n.startswith("idle" if poza == "sp" else poza))
        wyn[klucz] = os.path.join(kat, "%s_%s.png" % (rasa, klucz.replace(" ", "_")))
        prz = [rzecz(wpis(i), glb)] + ([rzecz(J.wpis(BRON[i]), J.nowa_glb(BRON[i]))] if bron_ else [])
        koty.append({"nowy": True, "tmp": tmp, "klip": "w:" + klip, "klatka": f, "kierunek": list(kier), "rozmiar": rozmiar, "probki": probki, "wyj": wyn[klucz], "blisko": False,
                     "plik_pakietu": pak, "id_modelu": p.id, "margines": marg, "przedmioty": prz, "zbroje": []})
    B._blender({"wyj": kat, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty, "glb": os.path.join(tmp, "x.glb")}, tmp)
    return wyn


def pomiar(ids, ex):
    """Bramki i piksele widocznej tarczy (Blender, człowiek, ork, elf; pięć kadrów) → pomiar_tarcze.json."""
    c = json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}
    k = kontrola(ids, ex)
    maski = {(i, w): J.maska_glb(g, os.path.join(J.TMP, "maski", w, i + ".glb")) for i in ids for w, g in (("dzis", J.dzis_glb(i)), ("nowa", J.nowa_glb(i)))}
    px = {i: {"dzis": {}, "nowa": {}} for i in ids}
    for r in J.RASY:
        pl = renderuj(r, [("m_%s_%s_%s" % (i, w, u), i, maski[i, w], u) for i, w in maski for u in UJECIA], 420, 4)
        for i, w in maski:
            px[i][w][r] = {u: J._magenta(pl["m_%s_%s_%s" % (i, w, u)]) for u in UJECIA}
    for i in ids:
        sr = {u: [round(float(np.mean([px[i][w][r][u] for r in J.RASY]))) for w in ("dzis", "nowa")] for u in UJECIA}
        c.setdefault(i, {}).update({"piksele": sr, "piksele_rasy": px[i], "kontrola": k[i], "niezdane": k[i]["niezdane"]})
        print("%-26s %s" % (i, "  ".join("%s %d→%d (%+.0f%%)" % (u, a, b, 100 * (b / max(a, 1) - 1)) for u, (a, b) in sr.items())), flush=True)
    _zapisz(c)


def plansza(ids, nazwa="tarcze.jpg", rasa="czlowiek", S=380, probki=32):
    """ikona | dziś spoczynek | NOWA spoczynek | dziś blok | NOWA blok (kamera walki) | telefon dziś / NOWA."""
    from PIL import ImageDraw
    from swiat.postacie import bronie_v3_plansza as PL
    uj = ("spoczynek", "blok", "wlasny blok")
    r = renderuj(rasa, [("%s_%s_%s" % (w, i, u), i, g, u) for i in ids for w, g in (("d", J.dzis_glb(i)), ("n", J.nowa_glb(i))) for u in uj], 760, probki)
    c = json.load(open(POMIAR, encoding="utf-8")) if os.path.isfile(POMIAR) else {}
    im = Image.new("RGB", (5 * S + 2 * 140, 34 + (S + 30) * len(ids)), "white")
    d = ImageDraw.Draw(im)
    for x, n in enumerate(("ikona", "dziś: spoczynek", "NOWA: spoczynek", "dziś: blok, kamera walki", "NOWA: blok, kamera walki")):
        d.text((x * S + 8, 4), n, font=PL.czcionka(21), fill=(40, 20, 90))
    for x, n in enumerate(("telefon: dziś", "telefon: NOWA")):
        d.text((5 * S + 6 + 140 * x, 6), n, font=PL.czcionka(18), fill=(40, 20, 90))
    for y, i in enumerate(ids):
        g, m = 34 + y * (S + 30), c.get(i, {})
        op = "%s (%s)" % (J.wpis(i)["nazwa"].split(" / ")[0], i)
        if m.get("piksele"):
            q = m["piksele"]
            op += "   piksele: spoczynek %d → %d, blok %d → %d, atak %d → %d   %s" % (*q["spoczynek"], *q["blok"], *q["atak"], "bramki zdane" if not m["niezdane"] else "NIE: " + "; ".join(m["niezdane"])[:110])
        d.text((6, g), op, font=PL.czcionka(17), fill=(60, 30, 100))
        o = Image.open(os.path.join(REPO, J.wpis(i)["ikona"])).convert("RGBA")
        o = o.crop(o.getbbox())
        o.thumbnail((S - 16, S - 16), Image.LANCZOS)
        im.paste(o, ((S - o.width) // 2, g + 28 + (S - o.height) // 2), o)
        for x, (w, u) in enumerate((("d", "spoczynek"), ("n", "spoczynek"), ("d", "blok"), ("n", "blok"))):
            im.paste(Image.open(r["%s_%s_%s" % (w, i, u)]).convert("RGB").resize((S - 4, S - 4), Image.LANCZOS), ((x + 1) * S, g + 28))
        for x, w in enumerate("dn"):
            for n, u in enumerate(uj):
                im.paste(Image.open(r["%s_%s_%s" % (w, i, u)]).convert("RGB").resize((124, 124), Image.LANCZOS), (5 * S + 6 + 140 * x, g + 28 + 127 * n))
    im.save(os.path.join(J.WYNIK if nazwa == "tarcze.jpg" else J.TMP, nazwa), quality=90)
    print(os.path.join(J.WYNIK if nazwa == "tarcze.jpg" else J.TMP, nazwa), flush=True)


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    co = argv[0] if argv else "buduj"
    ids = [a if a.startswith("tarcza_") else "tarcza_" + a for a in argv[1:] if not a.startswith("--")] or list(IDS)
    os.makedirs(J.TMP, exist_ok=True)
    if co == "buduj":
        buduj(ids)
    elif co == "podglad":
        podglad(ids)
    elif co == "plansza":
        plansza(ids, "tarcze.jpg" if "--proba" not in argv else "tarcze_proba.jpg", probki=32 if "--proba" not in argv else 10)
    else:
        from swiat.postacie import bronie_ikony_v4_tarcze as Ja
        with R.Kolejka(), R._Pula() as ex:
            {"mapa": Ja.mapa, "kontrola": Ja.kontrola, "pomiar": Ja.pomiar, "chwyt": Ja.chwyt, "gdzie": Ja.gdzie}[co](ids, ex)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
