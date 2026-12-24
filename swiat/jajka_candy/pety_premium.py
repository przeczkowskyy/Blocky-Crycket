# -*- coding: utf-8 -*-
"""PETY PREMIUM Starcandy Egg — PROPOZYCJA (Paweł 24.12.2026: arkusz 48i_arkusz_jajko_premium.jpg). Bryły, kości i opis
sześciu petów; klipy: pety_premium_klipy.py; gładkie bryły i tekstura: bryly_premium.py; Blender: pety_premium_blender.py.

Układ jak u petów krain: przód +Z, lewa strona peta +X, y = 0 na ziemi, 1 jednostka = 1 stud w grze przed mnożnikiem 1,3.
Kość z L ma odbicie z P (Bryla(para=True)). Nazwy kości wspólne z petami krain (Tulow, Glowa, Powieki, UchoL, Ogon, …),
bo szukają ich efekty i scenka jajka.

    python -B swiat/jajka_candy/plansza_premium.py model prism_pegasus      # siatki → tekstura → podgląd
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import numpy as np  # noqa: E402

import bryly_premium as B  # noqa: E402
from bryly_premium import (Bryla, Cz, Wstega, barwa, blok, roznica, elipsoida, gwiazda, kapsula, kula, malowane, obr, plama, przejscie,  # noqa: E402
                           suma, uklad, walec)

TUSZ = "1A1022"
RUM = "FF8FA6"
ZLOTO, ZLOTO_J, ZLOTO_C = "FFC23A", "FFE27A", "E8921E"
TECZA = ("A855CF", "4F86E0", "45C8E4", "6FD062", "FFE063", "FFA452", "F2566E")       # od twarzy na zewnątrz


# =========================================================================== wspólne: oczy, rumieńce, uśmiech
def oko(f, p, k, w, h, kosc="Glowa", teczowka="5A2E78", strona="L", blask=1.0, gl=0.07, wysun=0.012, dol=True, tri=170, zrenica=0.0):
    """Duże błyszczące oko: soczewka na powierzchni bryły f, trafiona z punktu p w kierunku k. Malowane w teksturze:
    tusz, kolorowy księżyc u dołu, duży i mały błysk (oba oczy mają błysk po tej samej stronie, jak na arkuszu)."""
    c, n = B.na_powierzchni(f, p, k)
    M = uklad(n)
    sr = c + n * (wysun - gl * 0.35)

    def kol(P, N):
        q = (P - sr) @ M
        u, v = q[:, 0] / w, q[:, 1] / h
        K = np.tile(B.hexc(TUSZ), (len(P), 1))
        if dol:
            r = np.hypot(u / 0.72, (v + 0.12) / 0.78)
            K = B.mies(K, B.hexc(teczowka), 0.95 * B.gl(1.0, 0.82, r) * B.gl(-0.12, -0.5, v))
        if zrenica:                                         # cała tęczówka widoczna, źrenica w środku (kameleon)
            r = np.hypot(u, v + 0.04)
            K = B.mies(np.tile(B.hexc(TUSZ), (len(P), 1)), B.mies(B.hexc(teczowka) * 0.75, B.hexc(teczowka) * 1.25, B.gl(0.3, -0.7, v)), B.gl(0.9, 0.82, r) * B.gl(zrenica - 0.06, zrenica + 0.04, r))
        K = B.mies(K, np.ones(3), B.gl(1.0, 0.86, np.hypot((u + 0.27) / (0.36 * blask), (v - 0.36) / (0.33 * blask))))
        return B.mies(K, np.ones(3), B.gl(1.0, 0.82, np.hypot((u - 0.33) / 0.17, (v + 0.3) / 0.15)))
    return Bryla("Oko " + strona, kosc, [Cz(elipsoida(sr, (w, h, gl), M), kol)], tri=tri, h=min(w, h) / 7, uv=2.6, bez_cienia=True), (c, n, M)


def powieka(f, p, k, w, h, kolor, cofnij, strona="L", kreska=TUSZ, tri=110):
    """Zamknięta powieka stojąca w spoczynku w głębi głowy (przesunięta o −cofnij); mrugnięcie wysuwa kość Powieki."""
    c, n = B.na_powierzchni(f, p, k)
    M = uklad(n)
    sr = c + n * 0.012 - np.asarray(cofnij, float)
    kk, kt = B.hexc(kolor), B.hexc(kreska)

    def kol(P, N):
        q = (P - sr) @ M
        u, v = q[:, 0] / w, q[:, 1] / h
        luk = np.abs(v + 0.28 - 0.26 * u * u) * h
        return B.mies(np.tile(kk, (len(P), 1)), kt, B.gl(0.03, 0.02, luk) * (np.abs(u) < 0.92))
    return Bryla("Powieka " + strona, "Powieki", [Cz(elipsoida(sr, (w * 1.12, h * 1.1, 0.085), M), kol)], tri=tri, h=min(w, h) / 6, uv=1.6,
                 bez_cienia=True)


def rumieniec(f, p, k, rx, ry, moc=0.85, kolor=RUM):
    c, n = B.na_powierzchni(f, p, k)
    return plama(c, n, rx, ry, kolor, moc, 0.35)


def po_powierzchni(f, p, kier):
    return [B.na_powierzchni(f, p, k)[0] for k in kier]


def usmiech(f, p, kier, grub=0.016, kolor=TUSZ):
    return B.kreska(po_powierzchni(f, p, kier), grub, kolor)


def pasy(w, kolory, os_="u", blask=0.16, rowek=0.16, lustro=False):
    """Kolorowe pasma wzdłuż wstęgi w: równe pasy w poprzek (u), ciemniejszy rowek między nimi, połysk na grzbiecie."""
    K = np.array([B.hexc(c) for c in kolory])
    n = len(K)

    def f(P, N):
        t, u, _v = w.param(P)
        x = np.clip(np.abs(u) if lustro else (u + 1) / 2, 0, 0.9999) * n
        i = x.astype(int)
        r = x - i
        C = K[i]
        C = C * (1 - rowek * B.gl(0.16, 0.0, np.minimum(r, 1 - r)))[:, None]
        return B.mies(C, np.ones(3), blask * B.gl(0.28, 0.0, np.abs(r - 0.42)) * (0.55 + 0.45 * np.sin(t * 19 + i * 1.7)))
    return f


# =========================================================================== 1. PRISM PEGASUS (Unique)
def prism_pegasus():
    BIEL, KREM, LILA = "FFFDFA", "FFF4EA", "E2D0F4"
    br = []
    # ---- tułów z szyją
    tl = [elipsoida((0, 1.09, -0.2), (0.43, 0.42, 0.68)), kula((0, 1.14, 0.3), 0.42), elipsoida((0, 1.13, -0.62), (0.45, 0.45, 0.41)),
          kapsula((0, 1.3, 0.36), (0, 1.95, 0.58), 0.35, 0.29)]
    ft = suma(*tl, k=0.24)
    siersc = B.cien_dolu(przejscie(("FFF4F4", "FFF7EE", BIEL), od=0.6, do=1.5), LILA, 0.6, (0.0, -0.9))
    ch, nch = B.na_powierzchni(ft, (0, 1.2, 0), (0, -0.06, 1))
    lat = B.na_powierzchni(ft, (0, 1.36, -0.62), (1, 0.12, -0.12))
    zad = malowane(siersc, plama((0.3, 1.25, -0.9), (0.6, 0.35, -0.7), 0.42, 0.34, "FFE3E6", 0.4, 0.9),
                   plama((-0.3, 1.25, -0.9), (-0.6, 0.35, -0.7), 0.42, 0.34, "FFE3E6", 0.4, 0.9),
                   *[B.gwiazdka_malowana(lat[0] * (z, 1, 1), lat[1] * (z, 1, 1), 0.105, "FFD15C", 12 * z) for z in (1, -1)])
    br.append(Bryla("Tulow", "Tulow", [Cz(ft, zad)], tri=1500, h=0.045, cien="A98AD0", moc_cienia=0.34))
    # ---- złota gwiazda na piersi: wypukła, z jasnym i ciemnym bokiem ramion jak na arkuszu
    Rg = uklad(nch)

    def zloto(P, N):
        q = (P - ch) @ Rg
        kat = (np.degrees(np.arctan2(q[:, 0], q[:, 1])) + 360) % 72
        K = np.where((kat < 36)[:, None], B.hexc("FFD65A"), B.hexc("FFB52E"))
        return B.mies(K, B.hexc("FFF3B8"), 0.75 * B.gl(0.075, 0.0, np.hypot(q[:, 0] + 0.03, q[:, 1] - 0.05)))
    br.append(Bryla("Gwiazda", "Tulow", [Cz(gwiazda(ch + nch * 0.012, 0.235, 0.085, Rg), zloto)], tri=420, h=0.018, uv=1.6, bez_cienia=True))
    # ---- głowa
    gl = [elipsoida((0, 2.2, 0.7), (0.53, 0.5, 0.54)), elipsoida((0, 1.97, 1.2), (0.325, 0.265, 0.34))]
    fg = suma(*gl, k=0.34)
    sr_o, k_o = (0.08, 2.2, 0.74), (0.47, 0.0, 0.83)
    kons = (0, 1.98, 1.1)
    noz = B.na_powierzchni(fg, kons, (0.3, 0.12, 1.0))
    twarz = malowane(siersc_glowy(BIEL, KREM, LILA), plama((0, 1.9, 1.5), (0, -0.1, 1), 0.34, 0.24, "FFD0DA", 0.8, 0.85),
                     *[plama(noz[0] * (z, 1, 1), noz[1] * (z, 1, 1), 0.03, 0.042, "7A3B52", 1, 0.2, obrot=-18 * z) for z in (1, -1)],
                     usmiech(fg, kons, [(x, -0.42 + 0.85 * abs(x) ** 1.8, 1.0) for x in np.linspace(-0.44, 0.44, 9)], 0.017, "4A2038"),
                     *[rumieniec(fg, kons, (0.95 * z, 0.0, -0.12), 0.12, 0.085, 0.95) for z in (1, -1)])
    br.append(Bryla("Glowa", "Glowa", [Cz(fg, twarz)], tri=1300, h=0.04, uv=1.5, cien="A98AD0", moc_cienia=0.3))
    for z, s in ((1, "L"), (-1, "P")):
        o, (c, n, M) = oko(fg, (sr_o[0] * z, sr_o[1], sr_o[2]), (k_o[0] * z, k_o[1], k_o[2]), 0.15, 0.188, teczowka="5E2F86", strona=s)
        br.append(o)
        br.append(powieka(fg, (sr_o[0] * z, sr_o[1], sr_o[2]), (k_o[0] * z, k_o[1], k_o[2]), 0.155, 0.2, "FFF3EE", (0, 0, 0.34), s))
        # rzęsy: trzy krótkie, zagięte w górę przy zewnętrznym rogu
        rz = []
        for u, v, du, dv, g in ((0.115, 0.13, 0.075, 0.055, 0.017), (0.142, 0.075, 0.09, 0.025, 0.016), (0.075, 0.17, 0.05, 0.075, 0.015)):
            a = c + M @ (np.array([u * z, v, 0.02]))
            b = c + M @ (np.array([(u + du) * z, v + dv, 0.028]))
            rz.append(Cz(kapsula(a, b, g, 0.004), TUSZ))
        br.append(Bryla("Rzesy " + s, "Glowa", rz, tri=66, h=0.011, uv=0.6, bez_cienia=True))
    # ---- uszy
    uch = Wstega([(0.27, 2.5, 0.5), (0.34, 2.72, 0.5), (0.39, 2.9, 0.48), (0.41, 3.03, 0.45)], (0.11, 0.15, 0.115, 0.02), (0.08, 0.07, 0.05, 0.015),
                 n=(0.32, 0, 1))

    def kol_ucha(P, N):
        t, u, v = uch.param(P)
        K = np.tile(B.hexc(BIEL), (len(P), 1))
        return B.mies(K, B.hexc("FF8FA8"), B.gl(1.0, 0.78, np.hypot(u / 0.6, (t - 0.45) / 0.38)) * (v > 0.05))
    br.append(Bryla("Ucho", "UchoL", rury=[(uch, kol_ucha, 8, 6)], para=True, cien="8A63B8", moc_cienia=0.3))
    # ---- kryształowy róg: sześcian skręconych, płaskich ścianek w pastelach
    br.append(rog((0, 2.52, 1.06), (0, 0.86, 0.5), 0.15, 0.86))
    # ---- grzywa: czapa na głowie, grzywka z loczkiem, fioletowy kosmyk, tył, dwa długie loki
    czapa = Wstega([(0, 2.68, 0.98), (0, 2.77, 0.82), (0, 2.8, 0.55), (0, 2.66, 0.24), (0, 2.38, 0.1)], (0.12, 0.25, 0.33, 0.4, 0.38), (0.07, 0.1, 0.12, 0.13, 0.1),
                   n=[(0, 0.6, 0.8), (0, 0.95, 0.3), (0, 1, 0), (0, 0.6, -0.8), (0, 0.1, -1)], rowki=14, gl_r=0.2)
    grzywka = Wstega([(0.06, 2.76, 0.72), (0.2, 2.75, 0.98), (0.38, 2.6, 1.14), (0.56, 2.44, 1.12), (0.71, 2.46, 1.0), (0.75, 2.6, 0.95)],
                     (0.08, 0.17, 0.18, 0.14, 0.075, 0.015), (0.05, 0.08, 0.085, 0.07, 0.045, 0.012),
                     n=[(0, 0.8, 0.6), (0.1, 0.7, 0.8), (0.4, 0.5, 0.8), (0.6, 0.3, 0.7), (0.7, 0.1, 0.5), (0.7, 0, 0.6)], rowki=7, gl_r=0.22)
    kosmyk = Wstega([(-0.06, 2.75, 0.78), (-0.2, 2.71, 1.0), (-0.37, 2.56, 1.06), (-0.49, 2.37, 0.95)], (0.07, 0.14, 0.11, 0.012), (0.05, 0.07, 0.06, 0.012),
                    n=[(0, 0.7, 0.8), (-0.3, 0.6, 0.8), (-0.6, 0.4, 0.7), (-0.8, 0.2, 0.6)], rowki=3, gl_r=0.18)
    br.append(Bryla("Grzywa", "Glowa", rury=[(czapa, pasy(czapa, TECZA[::-1], lustro=True), 11, 28, 4), (grzywka, pasy(grzywka, TECZA[::-1][1:] + TECZA[:1]), 11, 14, 6),
                                             (kosmyk, pasy(kosmyk, ("8A3FB8", "B062DA", "8A3FB8")), 8, 6, 4)], uv=1.15, cien="7A3F8E", moc_cienia=0.45))
    lok = Wstega([(0.36, 2.62, 0.34), (0.53, 2.38, 0.27), (0.58, 2.02, 0.27), (0.53, 1.68, 0.38), (0.6, 1.36, 0.52), (0.76, 1.15, 0.55), (0.9, 1.2, 0.5), (0.9, 1.32, 0.47)],
                 (0.13, 0.22, 0.26, 0.25, 0.22, 0.14, 0.06, 0.012), (0.06, 0.09, 0.1, 0.1, 0.095, 0.075, 0.045, 0.012),
                 n=[(0.8, 0.6, -0.1), (0.95, 0.3, 0.25), (0.9, 0, 0.45), (0.8, 0, 0.6), (0.65, 0.3, 0.7), (0.3, 0.5, 0.8), (0, 0.3, 1), (0, 0, 1)], ile=36, rowki=7, gl_r=0.22)
    br.append(Bryla("Lok", "GrzywaL", rury=[(lok, pasy(lok, TECZA), 15, 14, 7)], uv=1.15, para=True, cien="7A3F8E", moc_cienia=0.4))
    tyl = Wstega([(0, 2.5, 0.12), (0, 2.12, 0.0), (0, 1.75, -0.02), (0.02, 1.48, -0.16), (0.03, 1.34, -0.34)], (0.3, 0.33, 0.27, 0.18, 0.03), (0.1, 0.12, 0.11, 0.08, 0.02),
                 n=[(0, 0.2, -1), (0, 0.1, -1), (0, 0.3, -1), (0, 0.7, -0.8), (0, 0.9, -0.5)], rowki=14, gl_r=0.2)
    br.append(Bryla("Grzywa tyl", "GrzywaTyl", rury=[(tyl, pasy(tyl, TECZA[::-1], lustro=True), 9, 28, 4)], cien="7A3F8E", moc_cienia=0.4))
    # ---- ogon: jedna wstęga na dwóch kościach, S-kształt z loczkiem, skręcona tak, by pasy było widać z boku i od tyłu
    ogon = Wstega([(0, 1.3, -0.9), (0.02, 1.52, -1.16), (0.03, 1.48, -1.48), (0.0, 1.16, -1.68), (-0.05, 0.78, -1.68), (-0.04, 0.48, -1.78), (0.02, 0.38, -2.06),
                   (0.06, 0.5, -2.28), (0.07, 0.68, -2.26)],
                  (0.09, 0.17, 0.24, 0.27, 0.27, 0.24, 0.17, 0.08, 0.012), (0.08, 0.12, 0.15, 0.17, 0.17, 0.15, 0.11, 0.06, 0.012),
                  n=[(0.9, 0, 0.4), (0.9, 0.3, 0), (0.85, 0.4, -0.3), (0.75, 0.3, -0.6), (0.7, 0.1, -0.7), (0.75, 0.3, -0.5), (0.9, 0.3, 0), (1, 0, 0.2), (1, 0, 0.2)],
                  ile=46, rowki=7, gl_r=0.2)
    for nazwa, kosc, t0, t1, nt in (("Ogon", "Ogon", 0.0, 0.5, 10), ("Ogon koniec", "Ogon2", 0.44, 1.0, 13)):
        w = ogon.odcinek(t0, t1)
        br.append(Bryla(nazwa, kosc, rury=[(w, pasy(w, TECZA), nt, 14, 14)], uv=1.1, cien="7A3F8E", moc_cienia=0.35))
    # ---- skrzydła: białe ramię z dwoma rzędami piór i sześć długich lotek w tęczy
    br += skrzydlo()
    # ---- nogi ze złotymi kopytkami
    noga = B.cien_dolu(przejscie(("FBEAF2", "FFF7EE", BIEL), od=0.15, do=1.0), LILA, 0.5)

    def kopyto(x, z0, r=0.165):
        k = suma(walec((x, 0.125, z0), r, 0.25, 0.045), elipsoida((x, 0.09, z0 + 0.03), (r + 0.02, 0.09, r + 0.03)), k=0.05)
        return Cz(k, B.cien_dolu(przejscie(("F29A22", "FFC23A", "FFDC74"), od=0.02, do=0.25), "E08A1A", 0.4))
    br.append(Bryla("Noga przednia", "NogaPrzodL", [Cz(kapsula((0.23, 0.93, 0.34), (0.245, 0.48, 0.36), 0.2, 0.145), noga)], tri=230, h=0.035, para=True,
                    cien="8A63B8", moc_cienia=0.25))
    br.append(Bryla("Kopytko przednie", "KolanoL", [Cz(kapsula((0.245, 0.48, 0.36), (0.25, 0.2, 0.37), 0.147, 0.138), noga), kopyto(0.25, 0.38)], tri=330, h=0.028,
                    para=True, cien="8A63B8", moc_cienia=0.12))
    br.append(Bryla("Noga tylna", "NogaTylL", [Cz(suma(elipsoida((0.25, 0.92, -0.62), (0.21, 0.31, 0.27)), kapsula((0.25, 0.62, -0.7), (0.25, 0.2, -0.66), 0.145, 0.138), k=0.14),
                                                  noga), kopyto(0.25, -0.65)], tri=470, h=0.03, para=True, cien="8A63B8", moc_cienia=0.35))
    return br


def siersc_glowy(BIEL, KREM, LILA):
    return B.cien_dolu(przejscie((KREM, BIEL, BIEL), od=1.7, do=2.3), LILA, 0.6, (-0.1, -0.9))


def rog(p, os_, r, dl, kosc="Rog"):
    """Róg z sześciu skręconych, płaskich ścianek w czterech piętrach; kolory pastelowe z zygzakiem, jasne krawędzie."""
    ax = B.jedn(np.asarray(os_, float))
    M = np.stack([np.array([1.0, 0, 0]), ax, np.cross([1.0, 0, 0], ax)], 1)
    p = np.asarray(p, float)
    pietra, bok = 4, 6
    V, F = [], []
    for j in range(pietra + 1):
        t = j / pietra
        for i in range(bok):
            a = 2 * math.pi * (i / bok + 0.11 * j)
            rr = r * (1 - t) ** 0.92 + 0.006
            V.append(p + M @ np.array([rr * math.sin(a), t * dl, rr * math.cos(a)]))
    V.append(p + ax * (dl + 0.03))
    V.append(p)
    for j in range(pietra):
        for i in range(bok):
            a, b, c, d = j * bok + i, j * bok + (i + 1) % bok, (j + 1) * bok + (i + 1) % bok, (j + 1) * bok + i
            F += [(a, b, c), (a, c, d)]
    g = len(V) - 2
    for i in range(bok):
        F += [(pietra * bok + i, pietra * bok + (i + 1) % bok, g), ((i + 1) % bok, i, g + 1)]
    V, F = np.array(V), np.array(F)
    vol = np.einsum("ij,ij->i", V[F[:, 0]] - p, np.cross(V[F[:, 1]] - p, V[F[:, 2]] - p)).sum()
    if vol < 0:
        F = F[:, ::-1]
    K = np.array([B.hexc(c) for c in ("FF7DBB", "FFE98A", "62DDF0", "B47CFF")])

    def kol(P, N):
        q = (P - p) @ M
        t = np.clip(q[:, 1] / dl, 0, 0.999)
        n = N @ M
        s = np.floor((np.arctan2(n[:, 0], n[:, 2]) / (2 * math.pi) - 0.11 * t * pietra) * bok + 0.5).astype(int)
        kat = np.arctan2(q[:, 0], q[:, 2]) / (2 * math.pi) - 0.11 * t * pietra
        fr = np.abs(((kat * bok) % 1.0) - 0.0)
        kr = np.minimum(fr, 1 - fr)
        x = t * pietra + 0.35 * np.abs((kat * bok) % 1.0 - 0.5)
        i = np.floor(x).astype(int)
        s = np.floor(kat * bok + 1e-6).astype(int) % bok
        C = K[(i + s + (s >= 4)) % 4]
        C = B.mies(C, np.ones(3), 0.55 * B.gl(0.05, 0.015, kr) + 0.45 * B.gl(0.05, 0.015, np.minimum(x - i, 1 - (x - i))))
        return np.clip(C, 0, 1)
    return Bryla("Rog", kosc, V=V, F=F, kol=kol, tri=len(F), uv=1.8, bez_cienia=True)


def skrzydlo():
    """Lewe skrzydło (prawe = odbicie): kość SkrzydloL (ramię i białe pióra), kość LotkaL (sześć tęczowych lotek)."""
    n = (0.45, -0.1, 1.0)
    LOTKI = [((0.74, 2.02, -0.24), (1.18, 2.86, -0.5), (1.4, 3.3, -0.68), ("FFB262", "FF8F74", "FF7FB4", "C08CF0", "8FB4FF")),
             ((0.76, 1.94, -0.25), (1.42, 2.6, -0.56), (1.78, 2.92, -0.78), ("FFE27A", "FFC466", "FF9C7A", "FF92BE", "D6A2F2")),
             ((0.76, 1.84, -0.25), (1.5, 2.26, -0.6), (1.9, 2.46, -0.82), ("FFF0A0", "D6F08A", "8FE583", "6FDC9A")),
             ((0.74, 1.74, -0.24), (1.42, 1.94, -0.57), (1.8, 2.02, -0.8), ("C8F2A0", "86E6C0", "62D4EE", "6FBEF8")),
             ((0.7, 1.64, -0.22), (1.26, 1.67, -0.5), (1.56, 1.66, -0.68), ("A8EEF0", "7FC8F6", "8FA6F6", "A898F2")),
             ((0.64, 1.55, -0.18), (1.06, 1.46, -0.4), (1.28, 1.4, -0.53), ("BCD2FA", "B09CF2", "B584E6"))]
    l = []
    for i, (a, s, b, K) in enumerate(LOTKI):
        a, s, b = (np.array(x) for x in (a, s, b))
        d = np.array(n) * 0.012 * (i % 2)                    # co druga lotka odrobinę z tyłu: czytelne krawędzie
        w = Wstega([a - d, (a + s) / 2 + (0, 0.03, 0) - d, s - d, b - d], (0.07, 0.135, 0.15, 0.02), (0.035, 0.042, 0.036, 0.012), n=n, ile=16)
        KK = np.array([B.hexc(c) for c in K])

        def kol(P, N, w=w, KK=KK):
            t, u, _v = w.param(P)
            C = B.paleta(KK, B.gl(0.1, 1.0, t))
            C = C * (1 - 0.16 * B.gl(0.62, 1.0, np.abs(u)))[:, None]
            return B.mies(C, np.ones(3), 0.5 * B.gl(0.12, 0.03, np.abs(u - 0.25)) * B.gl(0.3, 0.05, np.abs(t - 0.62)))
        l.append((w, kol, 8, 5, 4))
    b1 = Bryla("Lotki", "LotkaL", rury=l, uv=1.1, para=True, cien="8A5CB8", moc_cienia=0.3)
    ram = Wstega([(0.33, 1.38, 0.0), (0.52, 1.58, -0.04), (0.66, 1.9, -0.14), (0.8, 2.22, -0.24), (0.94, 2.44, -0.34)], (0.13, 0.13, 0.115, 0.09, 0.03),
                 (0.1, 0.1, 0.09, 0.07, 0.025), n=n, ile=20)
    pp = [(ram, przejscie(("F0DDF6", "FFFFFF", "FFFFFF"), od=1.3, do=2.0), 9, 6, 5)]
    PIORA = [((0.8, 2.16, -0.2), (1.12, 2.46, -0.37)), ((0.77, 2.03, -0.19), (1.2, 2.24, -0.39)), ((0.73, 1.9, -0.17), (1.2, 2.02, -0.38)), ((0.68, 1.77, -0.14), (1.12, 1.81, -0.34)),
             ((0.6, 1.64, -0.1), (1.0, 1.62, -0.28)), ((0.52, 1.52, -0.07), (0.86, 1.45, -0.21))]
    MALE = [((0.74, 2.06, -0.13), (0.98, 2.2, -0.23)), ((0.69, 1.92, -0.11), (0.98, 1.99, -0.22)), ((0.63, 1.78, -0.08), (0.92, 1.79, -0.18)), ((0.55, 1.64, -0.05), (0.82, 1.61, -0.13)),
            ((0.46, 1.52, -0.02), (0.7, 1.46, -0.09))]
    for lista, sz, gr, wys in ((PIORA, 0.105, 0.036, 0.0), (MALE, 0.09, 0.034, 0.035)):
        for a, b in lista:
            a, b = np.array(a) + np.array(n) * wys, np.array(b) + np.array(n) * wys
            w = Wstega([a, a * 0.55 + b * 0.45 + (0, 0.015, 0), a * 0.15 + b * 0.85, b], (0.06, sz, sz * 0.92, 0.02), (gr, gr, gr * 0.9, 0.012), n=n, ile=12)

            def kol(P, N, w=w):
                t, u, _v = w.param(P)
                C = B.paleta([B.hexc("FFFFFF"), B.hexc("FFFAFF"), B.hexc("E3CDF6")], t)
                return C * (1 - 0.13 * B.gl(0.7, 1.0, np.abs(u)))[:, None]
            pp.append((w, kol, 6, 4, 3))
    b2 = Bryla("Skrzydlo", "SkrzydloL", rury=pp, uv=1.0, para=True, cien="8A5CB8", moc_cienia=0.35)
    return [b2, b1]


# =========================================================================== opis petów
PETY = {
    "prism_pegasus": {"nazwa": "Prism Pegasus", "pl": "Pryzmatyczny Pegaz", "rzadkosc": "unique", "buduj": prism_pegasus, "glowa": "Glowa",
                      "obraz": "PetPrismPegasus", "az_obrazu": -38, "kosci": [
                          ("Tulow", "Root", (0, 0.95, -0.6)), ("Glowa", "Tulow", (0, 1.88, 0.56)), ("Powieki", "Glowa", (0, 2.2, 0.9)),
                          ("UchoL", "Glowa", (0.28, 2.54, 0.5)), ("UchoP", "Glowa", (-0.28, 2.54, 0.5)), ("Rog", "Glowa", (0, 2.62, 1.0)),
                          ("GrzywaL", "Glowa", (0.4, 2.5, 0.3)), ("GrzywaP", "Glowa", (-0.4, 2.5, 0.3)), ("GrzywaTyl", "Glowa", (0, 2.4, 0.1)),
                          ("SkrzydloL", "Tulow", (0.34, 1.4, 0.0)), ("LotkaL", "SkrzydloL", (0.72, 1.85, -0.2)),
                          ("SkrzydloP", "Tulow", (-0.34, 1.4, 0.0)), ("LotkaP", "SkrzydloP", (-0.72, 1.85, -0.2)),
                          ("NogaPrzodL", "Tulow", (0.23, 0.93, 0.34)), ("KolanoL", "NogaPrzodL", (0.245, 0.48, 0.36)), ("NogaTylL", "Tulow", (0.25, 0.95, -0.62)),
                          ("NogaPrzodP", "Tulow", (-0.23, 0.93, 0.34)), ("KolanoP", "NogaPrzodP", (-0.245, 0.48, 0.36)), ("NogaTylP", "Tulow", (-0.25, 0.95, -0.62)),
                          ("Ogon", "Tulow", (0, 1.34, -0.95)), ("Ogon2", "Ogon", (-0.02, 0.98, -1.68))]},
}


# =========================================================================== wspólne dla reszty
def drobinki(P, oczko, gest, r, ziarno=0.0):
    """0…1: losowe kropki w kratce (cukier, gwiezdny pył); gest = ułamek zajętych oczek (liczba albo tablica)."""
    c = np.floor(P / oczko)

    def los(a, b, d):
        x = np.sin(c[:, 0] * a + c[:, 1] * b + c[:, 2] * d + ziarno) * 43758.5453
        return x - np.floor(x)
    j = np.stack([los(127.1, 311.7, 74.7), los(269.5, 183.3, 246.1), los(113.5, 271.9, 124.6)], 1)
    d = np.linalg.norm(P - (c + 0.25 + 0.5 * j) * oczko, axis=1)
    return B.gl(r, r * 0.45, d) * (los(419.2, 371.9, 53.7) < gest)


def blik(f, p, k, rx, ry, obrot=0.0, moc=0.85, kolor="FFFFFF"):
    c, n = B.na_powierzchni(f, p, k)
    return plama(c, n, rx, ry, kolor, moc, 0.25, obrot=obrot)


def iskra(f, p, k, r, obrot=0.0, kolor="FFFFFF"):
    c, n = B.na_powierzchni(f, p, k)
    return B.gwiazdka_malowana(c, n, r, kolor, obrot, 4, 0.2)


def rurka(a, b, r, kolor, nt=4, nk=3):
    """Pałeczka posypki jako równa siatka (48 trójkątów)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    n = np.cross(d, (0.3, 0.9, 0.2))
    r_, e = (0.78 * r, r, r, 0.78 * r), B.jedn(d) * r * 0.55              # tępe, zaokrąglone końce jak na arkuszu
    k = B.hexc(kolor)
    w = Wstega([a, a + e, b - e, b], r_, r_, n=n, ile=4)
    w.koniec = 0.4

    def kol(P, N):
        return B.mies(B.mies(np.tile(k, (len(P), 1)), k * 0.72, B.gl(0.1, -0.8, N[:, 1])), np.ones(3), 0.4 * B.gl(0.6, 0.95, N @ B.jedn((0.3, 0.8, 0.5))))
    return (w, kol, nt, nk, nk)


# =========================================================================== 2. GUMMY CUB (Rare)
def gummy_cub():
    br, C_ = [], "A81E3A"

    def zelka(P, N):
        C = np.tile(B.hexc("EA3F4C"), (len(P), 1))
        C = B.mies(C, B.hexc("C9263E"), 0.8 * B.gl(0.2, -0.5, N[:, 1]))
        C = B.mies(C, B.hexc("FF7F82"), 0.55 * B.gl(0.35, 0.95, N[:, 1]))
        C = B.mies(C, B.hexc("FF94B4"), 0.55 * B.gl(-0.72, -0.98, N[:, 1]))          # różowe światło od spodu, jak na arkuszu
        return B.mies(C, B.hexc("FFC4C4"), 0.5 * drobinki(P, 0.13, 0.16, 0.02, 3.0))  # bąbelki w żelce
    ft = suma(elipsoida((0, 0.47, -0.06), (0.67, 0.47, 0.57)), elipsoida((0, 0.88, -0.02), (0.52, 0.5, 0.455)), k=0.24)
    br.append(Bryla("Tulow", "Tulow", [Cz(ft, malowane(zelka, plama(*B.na_powierzchni(ft, (0, 0.66, 0), (0, 0, 1)), 0.33, 0.43, "FFA46E", 0.85, 0.9),
                                                       blik(ft, (0, 0.8, 0), (-0.16, 0.05, 1), 0.03, 0.1), blik(ft, (0, 0.62, 0), (-0.17, 0.0, 1), 0.026, 0.026)))],
                    tri=1300, h=0.045, uv=0.9, cien=C_, moc_cienia=0.5))
    gl = [elipsoida((0, 1.75, 0.04), (0.65, 0.56, 0.55)), elipsoida((0, 1.6, 0.05), (0.7, 0.44, 0.535))]          # policzki szersze od czoła
    pysk = elipsoida((0, 1.55, 0.5), (0.27, 0.215, 0.16))
    fg = suma(*gl, pysk, k=0.1)
    o_ = (0, 1.56, 0.3)
    twarz = malowane(zelka, plama(*B.na_powierzchni(fg, o_, (0, -0.02, 1)), 0.27, 0.215, "FFB9A8", 0.9, 0.3),
                     usmiech(fg, o_, [(-0.27, -0.14, 1), (-0.2, -0.25, 1), (-0.09, -0.24, 1), (0, -0.13, 1)], 0.017, "4A1220"),
                     usmiech(fg, o_, [(0.27, -0.14, 1), (0.2, -0.25, 1), (0.09, -0.24, 1), (0, -0.13, 1)], 0.017, "4A1220"),
                     usmiech(fg, o_, [(0, 0.12, 1), (0, 0.0, 1), (0, -0.14, 1)], 0.014, "4A1220"),
                     *[rumieniec(fg, (0, 1.6, 0.05), (0.62 * z, -0.05, 0.72), 0.12, 0.075, 0.95, "FFA0AE") for z in (1, -1)],
                     blik(fg, (0, 1.7, 0), (-0.42, 0.72, 0.72), 0.045, 0.13, 55), blik(fg, (0, 1.7, 0), (-0.58, 0.5, 0.75), 0.035, 0.035),
                     blik(fg, (0, 1.7, 0), (-0.1, 0.62, 0.8), 0.028, 0.04, 0, 0.5), blik(fg, (0, 1.7, 0), (0.45, 0.85, 0.4), 0.03, 0.06, -50, 0.5),
                     blik(fg, (0, 1.7, 0), (0.4, 0.6, -0.8), 0.045, 0.12, -40, 0.6))
    br.append(Bryla("Glowa", "Glowa", [Cz(fg, twarz)], tri=1800, h=0.042, uv=1.25, cien=C_, moc_cienia=0.4))
    n, nn = B.na_powierzchni(fg, o_, (0, 0.13, 1))
    br.append(Bryla("Nos", "Glowa", [Cz(suma(elipsoida(n + (0, 0.012, 0), (0.085, 0.05, 0.05)), elipsoida(n - (0, 0.025, 0.0), (0.045, 0.045, 0.045)), k=0.05),
                                        malowane(barwa("5E1E2C"), plama(n + (-0.02, 0.03, 0.05), (0, 0.5, 1), 0.03, 0.014, "FFC9C9", 0.9)))], tri=120, h=0.016, uv=1.2, bez_cienia=True))
    for z, s in ((1, "L"), (-1, "P")):
        a = (fg, (0.05 * z, 1.7, 0.05), (0.52 * z, 0.0, 0.85), 0.112, 0.122)
        br.append(oko(*a, teczowka="7A2038", strona=s, blask=0.95)[0])
        br.append(powieka(*a, "F0606A", (0, 0, 0.32), s, "4A1220"))
    # uszy oprószone cukrem: im dalej od głowy, tym gęściej
    cu = np.array((0.52, 2.2, 0.0))
    M = uklad((0.12, 0.08, 1))

    def ucho(P, N):
        q = (P - cu) @ M
        r = np.hypot(q[:, 0], q[:, 1])
        C = B.mies(zelka(P, N), B.hexc("B9253E"), 0.8 * B.gl(0.165, 0.145, r) * (q[:, 2] > 0.02))
        C = B.mies(C, B.hexc("FF969E"), 0.9 * B.gl(0.142, 0.118, r) * (q[:, 2] > 0.02))
        zew = B.gl(0.05, 0.3, (q[:, 0] * 0.6 + q[:, 1] * 0.8))
        C = B.mies(C, B.hexc("FFD3DA"), 0.85 * zew)
        return B.mies(C, np.ones(3), np.maximum(drobinki(P, 0.03, 0.18 + 0.8 * zew, 0.0125), drobinki(P, 0.045, 0.06 + 0.7 * zew, 0.02, 9.0)))
    br.append(Bryla("Ucho", "UchoL", [Cz(roznica(elipsoida(cu, (0.245, 0.25, 0.135), M), elipsoida(cu + M @ (-0.01, -0.02, 0.15), (0.13, 0.14, 0.075), M), 0.03), ucho)], tri=560, h=0.03,
                    uv=1.35, para=True, cien=C_, moc_cienia=0.3))
    # łapy i nogi: krótkie, pełne; podeszwy z ciemniejszą poduszką
    fr = suma(kapsula((0.5, 0.97, 0.12), (0.45, 0.74, 0.47), 0.175, 0.2), k=0)
    br.append(Bryla("Reka", "RekaL", [Cz(fr, malowane(zelka, blik(fr, (0.43, 0.76, 0.42), (-0.1, 0.75, 0.7), 0.03, 0.045), blik(fr, (0.43, 0.76, 0.42), (0.25, 0.75, 0.7), 0.02, 0.02)))],
                    tri=460, h=0.034, para=True, cien=C_, moc_cienia=0.45))
    fn = suma(kapsula((0.34, 0.27, 0.05), (0.5, 0.27, 0.56), 0.24, 0.235), elipsoida((0.52, 0.3, 0.66), (0.245, 0.27, 0.17)), k=0.08)
    st, ns = B.na_powierzchni(fn, (0.5, 0.29, 0.55), (0.12, 0.0, 1))
    br.append(Bryla("Noga", "NogaL", [Cz(fn, malowane(zelka, plama(st, ns, 0.145, 0.165, "BC2A40", 0.75, 0.25), blik(fn, (0.5, 0.29, 0.55), (-0.18, 0.72, 0.8), 0.028, 0.035),
                                                       blik(fn, (0.5, 0.29, 0.55), (0.02, 0.8, 0.8), 0.022, 0.026), blik(fn, (0.5, 0.29, 0.55), (0.2, 0.78, 0.8), 0.022, 0.026)))],
                    tri=760, h=0.036, para=True, cien=C_, moc_cienia=0.45))
    br.append(Bryla("Ogon", "Ogon", [Cz(kula((0, 0.36, -0.66), 0.18), zelka)], tri=340, h=0.03, cien=C_, moc_cienia=0.4))
    # muszka: opaska dopasowana do szyi, dwa skrzydełka, węzeł
    yb = 1.2

    def opaska(P):
        ro = (np.hypot(P[:, 0] / 0.42, (P[:, 2] - 0.0) / 0.385) - 1) * 0.4
        return (np.hypot(ro / 0.06, (P[:, 1] - yb) / 0.085) - 1) * 0.06
    ziel = B.cien_dolu(przejscie(("6DB52E", "92D648", "B4EA6A"), od=yb - 0.15, do=yb + 0.16), "5E9A34", 0.5, (0.1, -0.7))
    zf = 0.49
    skrz = suma(kapsula((0.05, yb, zf), (0.2, yb + 0.01, zf - 0.01), 0.045, 0.115), blok((0.255, yb + 0.012, zf - 0.02), (0.15, 0.29, 0.13), 0.055, obr(0, 8, -4)), k=0.06)
    fald = [plama((x, yb, zf + 0.1), (0, 0, 1), 0.055, 0.022, "4C8A22", 0.75, 0.6, obrot=o) for x, o in ((0.115, 16), (-0.115, -16), (0.115, -16), (-0.115, 16))]
    br.append(Bryla("Muszka", "Muszka", [Cz(Pole_(opaska, (-0.5, yb - 0.1, -0.47), (0.5, yb + 0.1, 0.47)), ziel), Cz(suma(skrz, skrz.lustro()), malowane(ziel, *fald), 0.03),
                                         Cz(elipsoida((0, yb, zf + 0.03), (0.068, 0.085, 0.075)), malowane(ziel, plama((-0.015, yb + 0.03, zf + 0.1), (0, 0.3, 1), 0.02, 0.03, "E6FFC0", 0.9)), 0.012)],
                    tri=900, h=0.026, uv=1.0, cien="3E6B1E", moc_cienia=0.4))
    return br


Pole_ = B.Pole


# =========================================================================== 3. SPRINKLE HEDGEHOG (Rare)
def sprinkle_hedgehog():
    br, C_ = [], "B07A6A"
    KREM = B.cien_dolu(przejscie(("F2C6AA", "F8DDBA", "FCEACB"), od=0.35, do=1.25), "EBB79C", 0.6, (0.0, -0.8))
    ft = suma(elipsoida((0, 0.72, -0.12), (0.5, 0.4, 0.7)), elipsoida((0, 0.74, 0.3), (0.44, 0.38, 0.4)), k=0.15)
    br.append(Bryla("Tulow", "Tulow", [Cz(ft, KREM)], tri=620, h=0.045, uv=0.8, cien=C_, moc_cienia=0.45))
    fg = suma(elipsoida((0, 0.92, 0.66), (0.46, 0.42, 0.42)), kapsula((0, 0.85, 0.95), (0, 0.87, 1.24), 0.25, 0.1), k=0.26)
    o_ = (0, 0.86, 0.92)
    twarz = malowane(KREM, plama(*B.na_powierzchni(fg, o_, (0, 0.3, 1)), 0.16, 0.13, "F6C6A8", 0.7, 0.9),
                     *[usmiech(fg, o_, [(z * x, y, k) for x, y, k in ((0.02, -0.36, 1), (0.2, -0.46, 0.85), (0.42, -0.42, 0.6), (0.6, -0.22, 0.42))], 0.017, "4A2630") for z in (1, -1)],
                     *[rumieniec(fg, (0, 0.88, 0.7), (0.9 * z, -0.28, 0.42), 0.105, 0.07, 0.95) for z in (1, -1)])
    br.append(Bryla("Glowa", "Glowa", [Cz(fg, twarz)], tri=1000, h=0.038, uv=1.5, cien=C_, moc_cienia=0.35))
    br.append(Bryla("Nos", "Glowa", [Cz(elipsoida((0, 0.905, 1.33), (0.105, 0.088, 0.085)), malowane(barwa("4E2834"), plama((-0.03, 0.965, 1.39), (-0.2, 0.7, 0.7), 0.038, 0.022, "FFE6E6", 0.95)))],
                    tri=130, h=0.022, uv=1.3, bez_cienia=True))
    for z, s in ((1, "L"), (-1, "P")):
        a = (fg, (0.04 * z, 0.96, 0.72), (0.68 * z, 0.06, 0.73), 0.1, 0.115)
        br.append(oko(*a, teczowka="6A3A44", strona=s)[0])
        br.append(powieka(*a, "FBE4CC", (0, 0, 0.3), s))
    cu, M = np.array((0.36, 1.26, 0.6)), uklad((0.35, 0.1, 1))

    def ucho(P, N, cu=cu, M=M):
        q = (P - cu) @ M
        return B.mies(np.tile(B.hexc("FCE4CC"), (len(P), 1)), B.hexc("F79FA6"), B.gl(0.122, 0.096, np.hypot(q[:, 0], q[:, 1])) * (q[:, 2] > 0))
    br.append(Bryla("Ucho", "UchoL", [Cz(roznica(elipsoida(cu, (0.172, 0.178, 0.085), M), elipsoida(cu + M @ (0, 0, 0.095), (0.108, 0.114, 0.05), M), 0.02), ucho)], tri=230, h=0.022, uv=1.2,
                    para=True, cien=C_, moc_cienia=0.25))
    for nazwa, kosc, z0 in (("Noga przednia", "NogaPrzodL", 0.4), ("Noga tylna", "NogaTylL", -0.46)):
        fn = suma(kapsula((0.27, 0.6, z0), (0.29, 0.17, z0 + 0.03), 0.165, 0.12), elipsoida((0.29, 0.095, z0 + 0.075), (0.135, 0.095, 0.165)), k=0.08)
        pal = [B.kreska([B.na_powierzchni(fn, (0.29 + x, 0.09, z0 + 0.1), (0, y, 1))[0] for y in (-0.5, 0.0, 0.45)], 0.012, "A8685E") for x in (-0.045, 0.045)]
        br.append(Bryla(nazwa, kosc, [Cz(fn, malowane(przejscie(("F2B49E", "F8D0B8", "FCE6CC"), od=0.02, do=0.55), *pal))], tri=300, h=0.03, uv=1.0, para=True, cien=C_, moc_cienia=0.35))
    br.append(Bryla("Ogon", "Ogon", [Cz(elipsoida((0, 0.66, -0.84), (0.1, 0.1, 0.12)), "F8D0B8")], tri=80, h=0.03, cien=C_, moc_cienia=0.3))
    # ---- pączek na grzbiecie: oś w poprzek (dziurę widać z boków), lekko pochylony na prawo
    Cp, Rp, R0, r0, sk = np.array((0, 1.42, -0.32)), obr(0, 0, -80), 0.635, 0.39, 1.12

    def wsp(P):
        q = (P - Cp) @ Rp
        fi = np.arctan2(q[:, 2], -q[:, 0])                     # 0 = góra pączka
        a, b = np.hypot(q[:, 0], q[:, 2]) - R0, q[:, 1] / sk
        return fi, np.arctan2(b, a), np.hypot(a, b) - r0, a, b

    def brzeg(P):
        fi, psi, _d, _a, _b = wsp(P)
        wn = (np.abs(psi) - 2.2 - 0.13 * np.sin(6 * fi + 0.8 * np.sign(psi))) * r0
        dol = 0.93 + 0.075 * np.sin(8.5 * P[:, 2] + 2.0 * np.sign(P[:, 0])) + 0.03 * np.sin(4 * P[:, 2] + 1) - P[:, 1]
        return B.smax(wn, dol, 0.12)
    lo, hi = Cp - (0.62, 1.08, 1.08), Cp + (0.62, 1.08, 1.08)
    ciasto = Pole_(lambda P: wsp(P)[2] * 0.95, lo, hi)
    lukier = Pole_(lambda P: B.smax(B.smax(wsp(P)[2] - 0.05, brzeg(P), 0.075), -(wsp(P)[2] + 0.02), 0.01) * 0.95, lo, hi)

    def kol_ciasta(P, N):
        return B.mies(B.paleta([B.hexc("C9803C"), B.hexc("E3A258"), B.hexc("F0BC74")], B.gl(0.5, 1.7, P[:, 1])), B.hexc("B26A30"), 0.5 * B.gl(-1.0, 0.2, -np.abs(wsp(P)[1]) + 1.9) * 0)
    pol = [blik(lukier, Cp + Rp @ np.array(p), Rp @ np.array(k), rx, ry, o, 0.8) for p, k, rx, ry, o in (
        ((0.1, 0, 0.62), (0.25, 0.9, 0.35), 0.05, 0.15, 20), ((-0.45, 0, -0.45), (-0.3, 0.9, -0.3), 0.045, 0.13, 45), ((0.1, 0, 0.62), (0.25, -0.9, 0.35), 0.05, 0.15, -20),
        ((-0.45, 0, -0.45), (-0.3, -0.9, -0.3), 0.045, 0.13, -45))]
    kl = malowane(B.cien_dolu(przejscie(("EC5FA4", "F97FBA", "FF9CCB"), od=0.8, do=2.4), "D94F98", 0.5, (0.1, -0.8)), *pol)
    br.append(Bryla("Paczek", "Paczek", [Cz(ciasto, kol_ciasta)], tri=1200, h=0.045, uv=0.7, cien="8A4A2A", moc_cienia=0.5))
    br.append(Bryla("Lukier", "Paczek", [Cz(lukier, kl)], tri=2300, h=0.036, uv=0.9, cien="A02E78", moc_cienia=0.4))
    # ---- posypka: leżąca i sterczące „kolce”
    KP = ("3FB4F2", "6BCF55", "FFC73A", "F0527E", "38C4B0")
    los = np.random.RandomState(7)
    pkt = []
    for _ in range(6000):
        fi, psi = los.uniform(-math.pi, math.pi), los.uniform(-2.0, 2.0)
        d = r0 * np.array([math.cos(psi), math.sin(psi) * sk])
        q = np.array([-(R0 + d[0]) * math.cos(fi), d[1], (R0 + d[0]) * math.sin(fi)])
        P = Cp + Rp @ q
        if brzeg(P[None])[0] > -0.09 or fg(P[None])[0] < 0.12:
            continue
        if all(np.linalg.norm(P - x[0]) > 0.25 for x in pkt):
            pkt.append((P, B.jedn(B.grad(ciasto, P[None], 0.02))[0], psi))
    rury = []
    for i, (P, n, psi) in enumerate(pkt):
        k = KP[(i * 7 + i // 5) % 5]
        M = uklad(n) @ obr(0, 0, los.uniform(0, 180))
        c = B.na_powierzchni(lukier, P - n * 0.1, n)[0]
        if abs(psi) < 1.15 and P[1] > 1.25 and i % 5 < 3:
            os_ = B.jedn(n + 0.18 * M[:, 0])
            rury.append(rurka(c - os_ * 0.03, c + os_ * 0.25, 0.037, k))
        else:
            rury.append(rurka(c - M[:, 1] * 0.065, c + M[:, 1] * 0.065, 0.031, k))
    print("  posypka: %d" % len(rury))
    br.append(Bryla("Posypka", "Paczek", rury=rury, uv=0.4, bez_cienia=True))
    return br


# =========================================================================== 4. LOLLI CHAMELEON (Epic)
POWIEKA_OKA = 0.25                                  # o tyle powieka kameleona jest cofnięta w głąb wieżyczki


def lolli_chameleon():
    br, C_ = [], "2F7F6A"
    M1, M2, M3, POM, BRZ = "6FD3A4", "86E0B4", "A6EEC9", "DE9440", "F8CD9C"

    def skora(P, N):
        C = B.mies(np.tile(B.hexc(M2), (len(P), 1)), B.hexc(M1), 0.8 * B.gl(0.2, -0.6, N[:, 1]))
        return B.mies(C, B.hexc(M3), 0.7 * B.gl(0.4, 0.95, N[:, 1]))
    ft = suma(elipsoida((0, 0.9, -0.25), (0.48, 0.48, 0.7)), elipsoida((0, 1.02, 0.3), (0.42, 0.42, 0.4)), k=0.2)

    def cialo(P, N):
        C = B.mies(skora(P, N), B.hexc(BRZ), B.gl(-0.45, -0.7, N[:, 1] + 0.12 * np.sin(P[:, 2] * 9)))
        for z0 in (0.16, -0.1, -0.36, -0.62):
            sz = 0.075 * B.gl(0.72, 1.12, P[:, 1]) + 0.005
            C = B.mies(C, B.hexc(POM), B.gl(1.0, 0.8, np.abs(P[:, 2] - z0 - 0.12 * (P[:, 1] - 1.0)) / sz) * (P[:, 1] > 0.76))
        return C
    br.append(Bryla("Tulow", "Tulow", [Cz(ft, cialo)], tri=1000, h=0.042, uv=1.0, cien=C_, moc_cienia=0.45))
    grzeb = []
    for i, t in enumerate(np.linspace(0, 1, 8)):
        p, n = B.na_powierzchni(ft, (0, 1.0, 0.26 - 1.06 * t), (0, 1, 0))
        grzeb.append(Cz(kapsula(p - n * 0.03, p + n * (0.11 - 0.035 * t) + (0, 0, -0.035), 0.062, 0.012), "58BE8E"))
    br.append(Bryla("Grzebien", "Tulow", grzeb, tri=420, h=0.02, uv=0.7, bez_cienia=True))
    # ---- głowa z hełmem i długim uśmiechem
    fg = suma(elipsoida((0, 1.4, 0.82), (0.5, 0.41, 0.48)), elipsoida((0, 1.26, 1.17), (0.38, 0.26, 0.25)), kapsula((0, 1.55, 0.7), (0, 2.02, 0.33), 0.33, 0.13), k=0.24)
    o_ = (0, 1.3, 0.92)

    def helm(P, N, C):
        x = np.abs(P[:, 0] + 0.03 * np.sin(P[:, 1] * 6))
        return B.mies(C, B.hexc(POM), B.gl(1.0, 0.82, x / (0.02 + 0.1 * B.gl(1.5, 1.95, P[:, 1]))) * B.gl(1.53, 1.6, P[:, 1]) * (N[:, 2] > -0.05))
    uszy = [(z * x, y, k) for z in (1,) for x, y, k in ((-0.98, 0.1, 0.2), (-0.86, -0.12, 0.5), (-0.5, -0.27, 0.9), (0, -0.27, 1), (0.5, -0.27, 0.9), (0.86, -0.12, 0.5), (0.98, 0.1, 0.2))]
    twarz = malowane(lambda P, N: B.mies(skora(P, N), B.hexc(BRZ), 0.8 * B.gl(-0.55, -0.85, N[:, 1])), helm, usmiech(fg, o_, uszy, 0.019, "1F4A40"),
                     *[plama(*B.na_powierzchni(fg, o_, (0.24 * z, 0.16, 1)), 0.016, 0.024, "2F6A58", 1, 0.3) for z in (1, -1)],
                     *[rumieniec(fg, o_, (0.95 * z, -0.16, 0.12), 0.09, 0.065, 0.95, "FF93A4") for z in (1, -1)],
                     *[blik(fg, (0, 1.7, 0.6), (0.6 * z, 0.35, -0.3), 0.03, 0.1, 25 * z, 0.45) for z in (1, -1)])
    br.append(Bryla("Glowa", "Glowa", [Cz(fg, twarz)], tri=1200, h=0.04, uv=1.35, cien=C_, moc_cienia=0.4))
    # ---- wieżyczki oczu: osobne kości, każda patrzy w swoją stronę
    ce, ke = np.array((0.43, 1.5, 0.94)), np.array((0.74, 0.12, 0.66))
    for z, s in ((1, "L"), (-1, "P")):
        c, k = ce * (z, 1, 1), B.jedn(ke * (z, 1, 1))
        fw = suma(kula(c, 0.255), elipsoida(c + k * 0.135, (0.2, 0.2, 0.135), uklad(k)), k=0.08)

        def wieza(P, N, c=c, k=k):
            x = B.jedn(P - c) @ k
            C = B.mies(np.tile(B.hexc("93E6BE"), (len(P), 1)), B.hexc("B9F5D6"), 0.8 * B.gl(-0.1, 0.8, N[:, 1]))
            C = B.mies(C, B.hexc("3E9A7C"), 0.75 * B.gl(0.05, 0.02, np.abs(x - 0.42)))
            return B.mies(C, B.hexc("5FC79C"), 0.7 * B.gl(0.72, 0.8, x))
        br.append(Bryla("Wieza " + s, "Oko" + s, [Cz(fw, wieza)], tri=440, h=0.03, uv=1.1, cien=C_, moc_cienia=0.3))
        br.append(oko(fw, c, k, 0.142, 0.148, kosc="Oko" + s, teczowka="A8642A", strona=s, zrenica=0.52, tri=210)[0])
        pw = powieka(fw, c, k, 0.142, 0.148, "A6EEC9", k * POWIEKA_OKA, s, "1F4A40")      # schowana w środku wieżyczki, wysuwa się wzdłuż jej osi
        pw.kosc = "Powieka" + s
        br.append(pw)
    # ---- nogi z dwupalczastymi stopami
    for nazwa, kosc, seg, st in (("Noga przednia", "NogaPrzodL", [((0.27, 0.9, 0.27), (0.55, 0.53, 0.36), 0.18, 0.13), ((0.55, 0.53, 0.36), (0.5, 0.13, 0.5), 0.128, 0.095)], (0.5, 0.5)),
                                 ("Noga tylna", "NogaTylL", [((0.28, 0.8, -0.54), (0.57, 0.58, -0.3), 0.23, 0.165), ((0.57, 0.58, -0.3), (0.54, 0.13, -0.46), 0.15, 0.1)], (0.54, -0.44))):
        x, z0 = st
        pp = [kapsula(*q) for q in seg] + [kapsula((x, 0.09, z0), (x + dx, 0.058, z0 + dz), 0.085, 0.056) for dx, dz in ((-0.11, 0.2), (0.12, 0.19), (0.05, -0.12))]
        br.append(Bryla(nazwa, kosc, [Cz(suma(*pp, k=0.07), skora)], tri=800, h=0.024, uv=0.8, para=True, cien=C_, moc_cienia=0.4))
    # ---- ogon: gruby łuk w górę, koniec obejmuje brzeg lizaka
    prm = (0.27, 0.3, 0.24, 0.19, 0.155, 0.125, 0.09, 0.04)
    ogon = Wstega([(0, 0.95, -0.66), (0, 0.76, -1.1), (0, 0.7, -1.55), (0.0, 1.0, -1.92), (0.05, 1.44, -2.12), (0.17, 1.88, -2.1), (0.28, 2.24, -1.92), (0.23, 2.42, -1.64)], prm, prm, n=(1, 0, 0), ile=44)

    def kol_og(P, N):
        t, _u, _v = ogon.param(P)
        C = B.mies(skora(P, N), B.hexc(BRZ), 0.8 * B.gl(-0.5, -0.8, N[:, 1]) * B.gl(0.35, 0.1, t))
        x = t * 8.5 + 0.35
        return B.mies(C, B.hexc(POM), B.gl(0.24, 0.19, np.abs(x - np.floor(x) - 0.5)) * (t > 0.08) * (t < 0.93))
    for nazwa, kosc, t0, t1, nt in (("Ogon", "Ogon", 0.0, 0.47, 14), ("Ogon koniec", "Ogon2", 0.43, 1.0, 18)):
        br.append(Bryla(nazwa, kosc, rury=[(ogon.odcinek(t0, t1), kol_og, nt, 8, 8)], uv=1.0, cien=C_, moc_cienia=0.35))
    # ---- lizak: zwinięta linka w różowo-kremowe pasy; tarcza skręcona, żeby widać ją było z boku i zza peta
    cl, Ml = np.array((0, 2.13, -1.14)), uklad((1, 0.1, 0.42))
    R, ZW = 0.67, 2.4

    def spir(P):
        q = (P - cl) @ Ml
        r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 1], q[:, 0]) * np.where(q[:, 2] > 0, 1, -1)
        return r, a, r / R * ZW - a / (2 * math.pi), q[:, 2]

    def tarcza(P):
        r, _a, s, z = spir(P)
        gr = 0.115 + 0.022 * np.cos(2 * math.pi * (s - 0.5)) * B.gl(0.02, 0.12, r)
        d = np.stack([r - R + 0.09, np.abs(z) - gr + 0.09], 1)
        return (np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - 0.09) * 0.9

    def kol_l(P, N):
        r, a, s, _z = spir(P)
        k = s - np.floor(s)
        pas_ = np.sin(7 * a + 2 * math.pi * s)                 # pasy ciągłe przez zwoje: bez ząbków na brzegu
        C = B.mies(np.tile(B.hexc("FFF4C8"), (len(P), 1)), B.hexc("F0629E"), B.gl(-0.12, 0.12, pas_))
        C = B.mies(C, B.hexc("8E2A5E"), 0.85 * B.gl(0.075, 0.04, np.minimum(k, 1 - k)) * B.gl(R * 0.97, R * 0.9, r))
        q = (P - cl) @ Ml
        return B.mies(C, np.ones(3), 0.8 * B.gl(1.0, 0.7, np.hypot((q[:, 0] * np.sign(q[:, 2]) + 0.3) / 0.045, (q[:, 1] - 0.36) / 0.1)))
    br.append(Bryla("Lizak", "Lizak", [Cz(Pole_(tarcza, cl - 0.74, cl + 0.74), kol_l)], tri=1500, h=0.034, uv=1.45, cien="A04A7A", moc_cienia=0.2))
    return br


# =========================================================================== 5. CUPCAKE CRAB (Epic)
def cupcake_crab():
    br, C_ = [], "14706E"

    def morski(P, N):
        C = B.mies(np.tile(B.hexc("3ACDB6"), (len(P), 1)), B.hexc("22A596"), 0.85 * B.gl(0.15, -0.6, N[:, 1]))
        return B.mies(C, B.hexc("7EE8D4"), 0.65 * B.gl(0.45, 0.98, N[:, 1]))
    fb = elipsoida((0, 0.52, -0.12), (0.62, 0.3, 0.52))
    br.append(Bryla("Tulow", "Tulow", [Cz(fb, morski)], tri=320, h=0.05, uv=0.6, cien=C_, moc_cienia=0.5))
    fg = elipsoida((0, 0.74, 0.44), (0.66, 0.41, 0.42))
    c, n = B.na_powierzchni(fg, (0, 0.72, 0.4), (0, 0.04, 1))
    Mu = uklad(n)

    def buzia(P, N, C):
        q = (P - c) @ Mu
        u, v = q[:, 0] / 0.185, (q[:, 1] - 0.045) / 0.215
        gora = 0.03 + 0.06 * u * u
        d = np.maximum(np.hypot(u, v), 1.0 - (gora - v) * 6 / 1.0)
        w = B.gl(1.02, 0.94, d) * (q[:, 2] > -0.3) * (N @ Mu[:, 2] > 0.2)
        J = B.mies(np.tile(B.hexc("4A1428"), (len(P), 1)), B.hexc("FF7F92"), B.gl(1.0, 0.86, np.hypot(u / 0.62, (v + 0.78) / 0.42)))
        return B.mies(C, J, w)
    twarz = malowane(morski, buzia, *[rumieniec(fg, (0, 0.76, 0.4), (0.62 * z, 0.06, 0.78), 0.115, 0.07, 0.95, "FF8F98") for z in (1, -1)],
                     blik(fg, (0, 0.8, 0.4), (-0.5, 0.75, 0.55), 0.03, 0.1, 60, 0.6), blik(fg, (0, 0.8, 0.4), (0.5, 0.75, 0.55), 0.03, 0.08, -60, 0.5))
    br.append(Bryla("Glowa", "Glowa", [Cz(fg, twarz)], tri=950, h=0.038, uv=1.4, cien=C_, moc_cienia=0.4))
    for z, s in ((1, "L"), (-1, "P")):
        ce = np.array((0.27 * z, 1.36, 0.79))
        fe = kula(ce, 0.185)
        br.append(Bryla("Szypulka " + s, "Oko" + s, [Cz(kapsula((0.24 * z, 0.94, 0.62), (0.265 * z, 1.24, 0.77), 0.06, 0.055), morski)], tri=90, h=0.024, uv=0.8, bez_cienia=True))

        def galka(P, N, ce=ce):
            q = (P - ce) / 0.185
            C = B.mies(np.tile(B.hexc(TUSZ), (len(P), 1)), B.hexc("4A3A78"), 0.8 * B.gl(-0.45, -0.75, q[:, 1]) * (q[:, 2] > 0))
            for x, y, r in ((-0.3, 0.38, 0.36), (0.36, -0.3, 0.17)):
                k = B.jedn((x, y, math.sqrt(1 - x * x - y * y)))
                C = B.mies(C, np.ones(3), B.gl(r, r * 0.84, np.linalg.norm(B.jedn(q) - k, axis=1)))
            return C
        br.append(Bryla("Oko " + s, "Oko" + s, [Cz(fe, galka)], tri=300, h=0.03, uv=1.5, bez_cienia=True))
    # ---- szczypce: ramię z wielką łapą i osobnym palcem
    lapa = suma(kapsula((0.52, 0.62, 0.46), (0.86, 0.66, 0.72), 0.13, 0.15), k=0)
    r_s = (0.2, 0.275, 0.24, 0.155, 0.075, 0.016)                       # jeden gładki łuk zwężony do szpica (bez garbów między odcinkami)
    dlon = suma(elipsoida((0.94, 0.55, 0.97), (0.3, 0.36, 0.28), obr(0, 0, 10)),
                Wstega([(0.92, 0.68, 0.92), (1.0, 0.52, 0.98), (1.03, 0.36, 1.03), (0.99, 0.21, 1.08), (0.89, 0.1, 1.11), (0.77, 0.045, 1.13)], r_s, r_s, ile=36), k=0.12)
    br.append(Bryla("Szczypce", "SzczypceL", [Cz(lapa, morski), Cz(dlon, malowane(morski, blik(dlon, (0.93, 0.53, 0.98), (0.08, 0.62, 0.8), 0.05, 0.065, 0, 0.75),
                                                                                                        blik(dlon, (0.93, 0.53, 0.98), (-0.2, 0.55, 0.8), 0.027, 0.03, 0, 0.7)), 0.05)],
                    tri=1250, h=0.017, uv=0.95, para=True, cien=C_, moc_cienia=0.4))
    r_p = (0.15, 0.158, 0.125, 0.08, 0.042, 0.012)
    palec = Wstega([(0.72, 0.64, 0.99), (0.6, 0.52, 1.05), (0.515, 0.37, 1.1), (0.51, 0.24, 1.13), (0.555, 0.14, 1.15), (0.625, 0.07, 1.16)], r_p, r_p, ile=32)
    br.append(Bryla("Palec", "PalecL", [Cz(palec, morski)], tri=340, h=0.017, uv=0.9, para=True, cien=C_, moc_cienia=0.3))
    for i, (z0, x1, z1, x2, z2) in enumerate(((0.12, 0.92, 0.2, 1.08, 0.3), (-0.14, 0.98, -0.16, 1.18, -0.18), (-0.38, 0.9, -0.5, 1.06, -0.66))):
        nga = suma(kapsula((0.46, 0.5, z0), (x1, 0.56, z1), 0.1, 0.09), kapsula((x1, 0.56, z1), ((x1 + x2) / 2 + 0.05, 0.27, (z1 + z2) / 2), 0.088, 0.078), k=0.025)
        st = kapsula(((x1 + x2) / 2 + 0.05, 0.27, (z1 + z2) / 2), (x2, 0.03, z2), 0.074, 0.02)
        br.append(Bryla("Noga %d" % (i + 1), "Noga%dL" % (i + 1), [Cz(nga, morski), Cz(st, morski, 0.012)], tri=270, h=0.019, uv=0.7, para=True, cien=C_, moc_cienia=0.3))
    # ---- babeczka: plisowany papierek (równa siatka), ciasto, kręcony krem
    os_, n_ = np.array((0, 0, -0.24)), 22
    V, F = [], []
    PIETRA = ((0.5, 0.54), (1.0, 0.7), (1.47, 0.84))
    for strona in (0, 1):
        for y, r in PIETRA:
            for i in range(2 * n_):
                a, g = math.pi * i / n_, (0.03 if i % 2 == 0 else -0.03)
                rr = r + g - 0.014 * strona
                V.append(os_ + (rr * math.sin(a), y + (0.045 if i % 2 == 0 else -0.045) * (y > 1.2), rr * math.cos(a)))
    m = 2 * n_
    for strona in (0, 1):
        for j in range(2):
            for i in range(m):
                a, b = strona * 3 * m + j * m + i, strona * 3 * m + j * m + (i + 1) % m
                q = [(a, b, b + m), (a, b + m, a + m)]
                F += [x[::-1] for x in q] if strona else q
    for i in range(m):                                         # górna krawędź papierka
        a, b = 2 * m + i, 2 * m + (i + 1) % m
        F += [(a, b, b + 3 * m), (a, b + 3 * m, a + 3 * m)]

    def papier(P, N):
        q = P - os_
        a = (np.arctan2(q[:, 0], q[:, 2]) / math.pi * n_) % (2 * n_)
        jasna = np.floor(a).astype(int) % 2 == 0
        C = np.where(jasna[:, None], B.hexc("C39AF0"), B.hexc("9566D2"))
        C = B.mies(C, B.hexc("6E42AE"), 0.5 * B.gl(0.95, 0.5, P[:, 1]))
        kr = a - np.round(a)
        C = B.mies(C, B.hexc("E2C8FF"), 0.7 * B.gl(0.12, 0.03, np.abs(kr)) * (np.round(a).astype(int) % 2 == 0))
        return B.mies(C, B.hexc("DDBEFF"), 0.6 * B.gl(1.4, 1.45, P[:, 1]))
    br.append(Bryla("Papierek", "Babeczka", V=np.array(V), F=np.array(F), kol=papier, uv=0.9, bez_cienia=True))

    def ciasto(P, N):
        C = B.paleta([B.hexc("C27A3A"), B.hexc("E09C52"), B.hexc("F0B76E")], B.gl(1.35, 1.72, P[:, 1]))
        return B.mies(C, B.hexc("A8622C"), 0.5 * drobinki(P, 0.09, 0.3, 0.018, 4.0))
    br.append(Bryla("Ciasto", "Babeczka", [Cz(elipsoida(os_ + (0, 1.46, 0), (0.83, 0.27, 0.83)), ciasto)], tri=380, h=0.045, uv=0.8, cien="7A4420", moc_cienia=0.4))
    ZW = 2.95

    def krem(P):
        q = P - os_
        ro, a = np.hypot(q[:, 0], q[:, 2]), (np.arctan2(q[:, 0], q[:, 2]) / (2 * math.pi) + 0.35) % 1.0
        d = ro - 0.55 * (1 - (q[:, 1] - 1.5) / 1.2)
        d = np.maximum(np.maximum(d * 0.85, 1.5 - q[:, 1]), q[:, 1] - 2.5)
        for k in range(-1, 4):
            s = np.clip(k + a, 0, ZW)
            x = np.hypot(ro - 0.5 * (1 - s / 3.15), (q[:, 1] - 1.74 - 0.285 * s) * 1.12) - (0.3 - 0.052 * s)
            d = smin_(d, x, 0.035)
        return d * 0.85
    czub = suma(kapsula(os_ + (0, 2.48, 0), os_ + (0.03, 2.72, 0.03), 0.17, 0.085), kapsula(os_ + (0.03, 2.72, 0.03), os_ + (0.13, 2.88, 0.08), 0.085, 0.012), k=0.05)
    fk = Pole_(lambda P: smin_(krem(P), czub(P), 0.07), os_ + (-0.86, 1.38, -0.86), os_ + (0.86, 2.95, 0.86))
    kk = malowane(B.cien_dolu(przejscie(("FFEEDC", "FFF6E8", "FFFAF0"), od=1.5, do=2.7), "D3B4E4", 0.9, (0.18, -0.7)),
                  *[blik(fk, os_ + (0, y, 0), (-0.55, 0.32, 0.8), 0.04, 0.12, 70, 0.9) for y in (1.72, 2.04, 2.36)])
    br.append(Bryla("Krem", "Krem", [Cz(fk, kk)], tri=2300, h=0.038, uv=1.0, cien="A07CC0", moc_cienia=0.85))
    for i, (kat, y, kol, r) in enumerate(((-28, 1.76, "FF9DBB", 0.115), (24, 2.33, "FFB45E", 0.115), (75, 1.8, "FFD95C", 0.105), (165, 1.86, "FF9DBB", 0.11), (215, 2.16, "FFB45E", 0.1), (-85, 2.08, "8FD8F0", 0.1))):
        a = math.radians(kat)
        p, n = B.na_powierzchni(fk, os_ + (0, y, 0), (math.sin(a), 0.12, math.cos(a)))
        br.append(Bryla("Gwiazdka %d" % i, "Krem", [Cz(gwiazda(p + n * 0.012, r, 0.045, uklad(n) @ obr(0, 0, 15 * i)), kol)], tri=110, h=0.014, uv=0.8, bez_cienia=True))
    rury = []
    for i, (kat, y) in enumerate(((-8, 1.98, ), (12, 2.08), (6, 1.68), (38, 1.66), (55, 2.1), (-55, 1.7), (-50, 2.06), (100, 1.98), (130, 1.72), (190, 1.7), (245, 1.78), (180, 2.3), (-110, 1.7), (285, 2.32))):
        a = math.radians(kat)
        p, n = B.na_powierzchni(fk, os_ + (0, y, 0), (math.sin(a), 0.1, math.cos(a)))
        M = uklad(n) @ obr(0, 0, 60 + 47 * i)
        rury.append(rurka(p - M[:, 1] * 0.05, p + M[:, 1] * 0.05, 0.027, ("B79AE8", "8FC8E8", "F59AC0", "9ADCB0")[i % 4]))
    br.append(Bryla("Posypka", "Krem", rury=rury, uv=0.5, bez_cienia=True))
    return br


smin_ = B.smin


# =========================================================================== 6. COSMIC AXOLOTL (Legendary)
def cosmic_axolotl():
    br, C_ = [], "6A3FA8"
    LIL, LIL_J, LIL_C = "D4A6F4", "EACBFF", "AE78E2"

    def kosmos(sila=1.0, prog=(0.35, -0.55)):
        """Liliowa skóra, na bokach i plecach przechodzi w fioletową mgławicę z gwiezdnym pyłem."""
        def f(P, N):
            C = B.mies(np.tile(B.hexc(LIL), (len(P), 1)), B.hexc(LIL_J), 0.7 * B.gl(0.35, 0.95, N[:, 1]))
            C = B.mies(C, B.hexc(LIL_C), 0.6 * B.gl(0.0, -0.8, N[:, 1]))
            fala = 0.25 * np.sin(P[:, 1] * 4.1 + P[:, 0] * 3.3) + 0.18 * np.sin(P[:, 2] * 5.7 - P[:, 1] * 2.9 + 1)
            m = sila * B.gl(prog[0], prog[1], N[:, 2] + fala)
            C = B.mies(C, B.hexc("8E57D4"), 0.85 * m)
            C = B.mies(C, B.hexc("5FA8EE"), 0.35 * m * B.gl(0.1, 0.4, fala))
            pyl = np.maximum(drobinki(P, 0.085, 0.3, 0.014, 2.0), 0.8 * drobinki(P, 0.12, 0.25, 0.021, 5.0))
            return B.mies(C, np.ones(3), pyl * np.clip(m * 1.3 + 0.12, 0, 1))
        return f
    P_ = np.array([(0.06, 0.98, -0.12), (0.2, 0.55, -0.2), (0.06, 0.41, -0.04), (-0.32, 0.41, 0.16), (-0.72, 0.47, 0.28), (-1.0, 0.68, 0.3), (-1.06, 1.0, 0.26), (-0.94, 1.22, 0.24)])
    rr = (0.24, 0.36, 0.29, 0.232, 0.187, 0.14, 0.09, 0.03)
    og = Wstega(P_, rr, rr, n=(0.2, 0.2, 1), ile=48)
    ft = suma(suma(elipsoida((0, 1.62, 0.0), (0.37, 0.42, 0.33)), elipsoida((0, 1.05, -0.04), (0.45, 0.5, 0.41)), k=0.25), og.odcinek(0.0, 0.36), k=0.3)
    isk = [iskra(ft, (0, y, 0), k, r) for y, k, r in ((1.5, (0.9, 0.1, 0.2), 0.075), (1.1, (0.95, 0.0, -0.1), 0.06), (1.3, (0.6, 0, -0.9), 0.08), (1.0, (-0.4, 0, -1), 0.09), (1.55, (-0.3, 0.1, -1), 0.06),
                                                      (1.5, (-0.9, 0, 0.1), 0.07), (1.05, (-0.95, 0, -0.2), 0.06), (0.8, (0.3, -0.1, -1), 0.06))]
    br.append(Bryla("Tulow", "Tulow", [Cz(ft, malowane(kosmos(), plama(*B.na_powierzchni(ft, (0, 1.2, 0), (0, -0.1, 1)), 0.3, 0.55, "EBD8FF", 0.6, 0.9), *isk))], tri=1150, h=0.044, uv=0.95, cien=C_, moc_cienia=0.42))
    # ---- głowa
    fg = suma(elipsoida((0, 2.42, 0.12), (0.69, 0.5, 0.5)), elipsoida((0, 2.27, 0.28), (0.5, 0.33, 0.4)), k=0.15)
    o_ = (0, 2.3, 0.2)
    ust = [(x, -0.1 + 0.05 * math.cos(x * 15) - 0.1 * x * x, 1) for x in np.linspace(-0.42, 0.42, 13)]
    twarz = malowane(kosmos(1.0, (0.2, -0.6)), plama(*B.na_powierzchni(fg, (0, 2.42, 0.1), (0.5, 0.8, 0.45)), 0.3, 0.2, "A97BEA", 0.55, 0.95),
                     iskra(fg, (0, 2.42, 0.1), (0.25, 0.75, 0.75), 0.075), iskra(fg, (0, 2.42, 0.1), (0.55, 0.75, 0.3), 0.05), iskra(fg, (0, 2.42, 0.1), (-0.2, 0.55, -0.9), 0.09),
                     iskra(fg, (0, 2.42, 0.1), (0.4, 0.2, -0.9), 0.07), iskra(fg, (0, 2.42, 0.1), (-0.15, 0.95, -0.1), 0.055),
                     blik(fg, (0, 2.42, 0.1), (-0.42, 0.72, 0.62), 0.04, 0.11, 58), blik(fg, (0, 2.42, 0.1), (-0.62, 0.52, 0.62), 0.025, 0.03),
                     usmiech(fg, o_, ust, 0.018, "3A1E5E"),
                     *[rumieniec(fg, (0, 2.34, 0.1), (0.78 * z, -0.12, 0.62), 0.11, 0.075, 0.95, "FF92B0") for z in (1, -1)])
    br.append(Bryla("Glowa", "Glowa", [Cz(fg, twarz)], tri=1200, h=0.042, uv=1.35, cien=C_, moc_cienia=0.35))
    for z, s in ((1, "L"), (-1, "P")):
        a = (fg, (0.1 * z, 2.38, 0.12), (0.56 * z, 0.0, 0.83), 0.122, 0.142)
        br.append(oko(*a, teczowka="7A4CC8", strona=s)[0])
        br.append(powieka(*a, "D8B8FA", (0, 0, 0.32), s, "3A1E5E"))
    # ---- skrzela: łodyga, ciemne piórka z falistym brzegiem, złota gwiazdka na końcu
    for nazwa, a, b, wyg in (("SkrzelaGL", (0.46, 2.66, 0.0), (1.02, 3.12, -0.04), 0.05), ("SkrzelaSL", (0.6, 2.42, -0.02), (1.32, 2.56, -0.06), 0.07), ("SkrzelaDL", (0.52, 2.18, 0.0), (1.14, 1.96, -0.04), 0.06)):
        a, b = np.array(a), np.array(b)
        sr = (a + b) / 2 - (0, wyg, 0)
        lod = Wstega([a, sr, b], (0.115, 0.082, 0.05), (0.1, 0.075, 0.045), n=(0, 0, 1), ile=16)
        t = np.linspace(0, 1, 25)
        sz = (0.12 + 0.105 * np.abs(np.sin(np.pi * 5 * t)) ** 0.7) * (1 - 0.35 * t) * B.gl(-0.1, 0.18, t)
        pk = B.catmull([a, sr, b], 25) - (0, 0, 0.03)
        pio = Wstega(pk[1:24], sz[1:24], 0.028, n=(0, 0, 1), ile=45)

        def kol_p(P, N, w=pio):
            _t, u, _v = w.param(P)
            return B.mies(np.tile(B.hexc("8A55CC"), (len(P), 1)), B.hexc("5A2E9C"), B.gl(0.3, 0.95, np.abs(u)))
        br.append(Bryla("Skrzela " + nazwa[-2], nazwa, rury=[(lod, kosmos(0.0), 6, 4, 4), (pio, kol_p, 23, 3, 2)], uv=0.8, para=True, cien=C_, moc_cienia=0.2))
        Mg = uklad((0.12, 0.05, 1)) @ obr(0, 0, -12)
        g = b + B.jedn(b - a) * 0.08
        br.append(Bryla("Gwiazdka " + nazwa[-2], nazwa, [Cz(gwiazda(g, 0.165, 0.062, Mg, 0.55), zlota(g, Mg))], tri=130, h=0.018, uv=0.9, para=True, bez_cienia=True))
    # ---- przytulana gwiazda z uśmiechniętą buzią
    cg, Mg = np.array((-0.05, 1.26, 0.6)), uklad((0, 0.1, 1)) @ obr(0, 0, 9)
    fgw = gwiazda(cg, 0.58, 0.16, Mg, 0.6, 0.1, 0.8)

    def buzka(P, N):
        q = (P - cg) @ Mg
        u, v = q[:, 0], q[:, 1] - 0.02
        C = B.mies(np.tile(B.hexc("FFD43E"), (len(P), 1)), B.hexc("FFE985"), B.gl(-0.1, 0.45, v - 0.5 * u))
        C = B.mies(C, B.hexc("F5A623"), 0.8 * B.gl(0.55, 0.1, np.abs(N @ Mg[:, 2])))
        przod = q[:, 2] > 0
        for z in (1, -1):
            r = np.hypot(u - 0.135 * z, (v - 0.045))
            C = B.mies(C, B.hexc("4A2418"), B.gl(0.017, 0.01, np.abs(r - 0.052)) * (v > 0.045) * przod)
            C = B.mies(C, B.hexc("FF8E7A"), 0.9 * B.gl(1.0, 0.7, np.hypot((u - 0.23 * z) / 0.062, (v + 0.035) / 0.042)) * przod)
        C = B.mies(C, B.hexc("4A2418"), B.gl(0.016, 0.009, np.abs(np.hypot(u, v - 0.01) - 0.062)) * (v < -0.02) * przod)
        return B.mies(C, np.ones(3), 0.85 * B.gl(1.0, 0.7, np.hypot((u + 0.09) / 0.025, (v - 0.33) / 0.07)) * przod)
    br.append(Bryla("Gwiazda", "Gwiazda", [Cz(fgw, buzka)], tri=620, h=0.03, uv=1.3, cien="B0701A", moc_cienia=0.2))
    # ---- łapki na gwieździe i stopy
    skora = kosmos(0.35)
    fr = suma(kapsula((0.31, 1.66, 0.1), (0.56, 1.42, 0.36), 0.14, 0.115), kapsula((0.56, 1.42, 0.36), (0.45, 1.24, 0.72), 0.112, 0.095),
              *[kapsula((0.45, 1.24, 0.73), (0.45 + dx, 1.24 + dy, 0.79), 0.07, 0.045) for dx, dy in ((-0.17, 0.05), (-0.17, -0.05), (-0.1, -0.13))], k=0.07)
    br.append(Bryla("Reka", "RekaL", [Cz(fr, skora)], tri=560, h=0.028, uv=0.85, para=True, cien=C_, moc_cienia=0.35))
    fn = suma(elipsoida((0.34, 0.86, 0.12), (0.2, 0.24, 0.24)), kapsula((0.42, 0.74, 0.2), (0.56, 0.62, 0.46), 0.14, 0.1),
              *[kapsula((0.56, 0.61, 0.46), (0.56 + dx, 0.58 + dy, 0.62), 0.075, 0.045) for dx, dy in ((-0.1, 0.02), (0.02, 0.0), (0.13, 0.03))], k=0.08)
    br.append(Bryla("Noga", "NogaL", [Cz(fn, skora)], tri=620, h=0.03, uv=0.85, para=True, cien=C_, moc_cienia=0.35))
    # ---- ogon podwinięty na bok, z ciemną, falistą płetwą po zewnętrznej stronie
    S, T = og.C, og.T
    na_zewn = B.jedn(np.cross(T, B.jedn(np.array((0.25, 0.15, 1.0)))))            # w płaszczyźnie łuku, na zewnątrz (dół / lewo)
    if na_zewn[24] @ (0, -1, 0) < 0:
        na_zewn = -na_zewn
    ii = np.arange(9, 48, 1)
    s_ = np.linspace(0, 1, len(ii))
    ws = 0.012 + 0.112 * np.sin(np.pi * np.clip(s_ * 0.985, 0, 1)) ** 0.75 * (1 + 0.24 * np.sin(s_ * 30 + 1.0))
    srod = S[ii] + na_zewn[ii] * (og.w[ii] * 0.86 + ws * 0.72)[:, None]
    srod[-1] += T[-1] * 0.04
    plet = Wstega(srod, ws, 0.034, n=np.tile(np.array((0.25, 0.15, 1.0)), (len(ii), 1)), ile=len(ii))

    def kol_pl(P, N):
        _t, u, _v = plet.param(P)
        C = B.mies(np.tile(B.hexc("6A3DB4"), (len(P), 1)), B.hexc("8E5CD8"), 0.5 + 0.5 * np.sin(P[:, 0] * 5 + P[:, 1] * 3))
        return B.mies(C, np.ones(3), np.maximum(drobinki(P, 0.07, 0.35, 0.014, 7.0), drobinki(P, 0.13, 0.2, 0.022, 8.0)))
    igw = [iskra(og, og.C[i], B.jedn(np.array(k)), r) for i, k, r in ((20, (0, 0.3, 1), 0.075), (27, (0, 0.5, 1), 0.085), (34, (0, 0.2, 1), 0.065), (24, (0, 0.3, -1), 0.08), (32, (0, 0.4, -1), 0.07), (14, (0.3, 0, -1), 0.08))]
    ko = malowane(kosmos(), *igw)
    for nazwa, kosc, t0, t1, nt in (("Ogon", "Ogon", 0.27, 0.6, 8), ("Ogon koniec", "Ogon2", 0.56, 1.0, 10)):
        i0, i1 = t0 * 47, t1 * 47
        a, b = np.clip((i0 - 9) / 38, 0, 1), np.clip((i1 - 9) / 38, 0, 1)
        r_ = [(og.odcinek(t0, t1), ko, nt, 7, 7), (plet.odcinek(a, b), kol_pl, int(round((b - a) * 38)) + 1, 2, 2)]
        br.append(Bryla(nazwa, kosc, rury=r_, uv=0.95, cien=C_, moc_cienia=0.3))
    return br


def zlota(c, M):
    def f(P, N):
        q = (P - c) @ M
        kat = (np.degrees(np.arctan2(q[:, 0], q[:, 1])) + 360) % 72
        K = np.where((kat < 36)[:, None], B.hexc("FFDC68"), B.hexc("FFBB38"))
        return B.mies(K, B.hexc("FFF6C8"), 0.7 * B.gl(0.06, 0.0, np.hypot(q[:, 0] + 0.025, q[:, 1] - 0.035)))
    return f


def _pary(*k):
    """Kości z L + ich odbicia z P."""
    wy = []
    for n, r, s in k:
        wy.append((n, r, s))
        if n.endswith("L"):
            wy.append((n[:-1] + "P", r[:-1] + "P" if r.endswith("L") else r, (-s[0], s[1], s[2])))
    return wy


PETY.update({
    "gummy_cub": {"nazwa": "Gummy Cub", "pl": "Żelkowy Miś", "rzadkosc": "rare", "buduj": gummy_cub, "glowa": "Glowa", "obraz": "PetGummyCub", "az_obrazu": 16, "kosci": _pary(
        ("Tulow", "Root", (0, 0.12, -0.05)), ("Glowa", "Tulow", (0, 1.22, 0.0)), ("Powieki", "Glowa", (0, 1.74, 0.4)), ("UchoL", "Glowa", (0.44, 2.06, 0.0)),
        ("Muszka", "Tulow", (0, 1.215, 0.1)), ("RekaL", "Tulow", (0.45, 1.0, 0.1)), ("NogaL", "Tulow", (0.34, 0.27, 0.05)), ("Ogon", "Tulow", (0, 0.36, -0.52)))},
    "sprinkle_hedgehog": {"nazwa": "Sprinkle Hedgehog", "pl": "Jeżyk z Posypką", "rzadkosc": "rare", "buduj": sprinkle_hedgehog, "glowa": "Paczek", "obraz": "PetSprinkleHedgehog",
                          "az_obrazu": 42, "kosci": _pary(
        ("Tulow", "Root", (0, 0.6, -0.1)), ("Paczek", "Tulow", (0, 1.42, -0.32)), ("Glowa", "Tulow", (0, 0.86, 0.42)), ("Powieki", "Glowa", (0, 0.96, 0.8)), ("UchoL", "Glowa", (0.33, 1.15, 0.6)),
        ("NogaPrzodL", "Tulow", (0.27, 0.56, 0.4)), ("NogaTylL", "Tulow", (0.27, 0.56, -0.46)), ("Ogon", "Tulow", (0, 0.66, -0.76)))},
    "lolli_chameleon": {"nazwa": "Lolli Chameleon", "pl": "Lizakowy Kameleon", "rzadkosc": "epic", "buduj": lolli_chameleon, "glowa": "Glowa", "obraz": "PetLolliChameleon", "az_obrazu": 48, "kosci": _pary(
        ("Tulow", "Root", (0, 0.85, -0.2)), ("Glowa", "Tulow", (0, 1.25, 0.5)), ("OkoL", "Glowa", (0.43, 1.5, 0.94)),
        ("NogaPrzodL", "Tulow", (0.29, 0.9, 0.27)), ("NogaTylL", "Tulow", (0.3, 0.82, -0.5)), ("Ogon", "Tulow", (0, 0.95, -0.8)), ("Ogon2", "Ogon", (0, 1.0, -1.92)), ("PowiekaL", "OkoL", (0.43, 1.5, 0.94)), ("Lizak", "Ogon2", (0, 2.13, -1.14)))},
    "cupcake_crab": {"nazwa": "Cupcake Crab", "pl": "Babeczkowy Krab", "rzadkosc": "epic", "buduj": cupcake_crab, "glowa": "Krem", "obraz": "PetCupcakeCrab", "az_obrazu": 14, "kosci": _pary(
        ("Tulow", "Root", (0, 0.45, -0.1)), ("Glowa", "Tulow", (0, 0.66, 0.2)), ("OkoL", "Glowa", (0.24, 0.98, 0.6)), ("SzczypceL", "Tulow", (0.52, 0.62, 0.46)), ("PalecL", "SzczypceL", (0.66, 0.6, 1.02)),
        ("Noga1L", "Tulow", (0.5, 0.5, 0.12)), ("Noga2L", "Tulow", (0.5, 0.5, -0.14)), ("Noga3L", "Tulow", (0.48, 0.5, -0.38)), ("Babeczka", "Tulow", (0, 0.55, -0.24)), ("Krem", "Babeczka", (0, 1.55, -0.24)))},
    "cosmic_axolotl": {"nazwa": "Cosmic Axolotl", "pl": "Kosmiczny Aksolotl", "rzadkosc": "legendary", "buduj": cosmic_axolotl, "glowa": "Glowa", "obraz": "PetCosmicAxolotl", "az_obrazu": -6, "kosci": _pary(
        ("Tulow", "Root", (0, 0.75, -0.05)), ("Glowa", "Tulow", (0, 1.95, 0.02)), ("Powieki", "Glowa", (0, 2.42, 0.4)), ("SkrzelaGL", "Glowa", (0.46, 2.66, 0.0)), ("SkrzelaSL", "Glowa", (0.6, 2.42, 0.0)),
        ("SkrzelaDL", "Glowa", (0.52, 2.18, 0.0)), ("RekaL", "Tulow", (0.31, 1.66, 0.1)), ("NogaL", "Tulow", (0.32, 0.86, 0.1)), ("Gwiazda", "Tulow", (-0.05, 1.2, 0.4)), ("Ogon", "Tulow", (-0.02, 0.4, 0.0)),
        ("Ogon2", "Ogon", (-0.7, 0.42, 0.28)))},
})
