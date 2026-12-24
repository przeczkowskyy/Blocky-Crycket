# -*- coding: utf-8 -*-
"""PETY V3, kraina Lodowca: tylko wygląd. Kości, klipy i skala: pety_lodowca_candy.py (przez pety_v3_wspolne).

Liczby to jednostki robocze z pety_lodowca_candy.py (te same miejsca kości), wzór wyglądu: ikony PetyIkony2D.
Status: propozycja.
"""
import math

import numpy as np

from swiat.postacie.pety_v3_dzungla import _kwiat, _lancuch, _rumience
from swiat.postacie.pety_v3_gory import _futro, _krzywa, _ptaszki, _tri, _wzdluz
from swiat.postacie.pety_v3_pustynia import _elip, _kropki, _polysk
from swiat.postacie.pety_v3_wspolne import B, BIEL, Cz, ROZ, TUSZ, barwa, malowane

POM, POM_J, POM_C, KREM = "F5801E", "FFA64A", "C2560E", "FFF1D8"            # zguba z wyprawy: jeden akcent na każdym pecie


def _na_przodzie(m, f, x, y, z=0.0):
    """Punkt na przodzie bryły (jednostki robocze) i macierz, której oś Y patrzy na zewnątrz (dla walców i krążków)."""
    c, n = m.punkt(f, x, y, z)
    return c / m.sk, n, B.uklad(n) @ B.obr(90, 0, 0)


# ==================================================================== 1. MOSS MOUSE
def mszysta_myszka(m):
    s = m.sk
    M, M_J, M_C, MASKA, SK, SK_C, CIEN = "5C962E", "86BE46", "3C7024", "F7F0C8", "F29AA0", "C8646E", "1E3E18"
    C, S = (0, 2.95, 0), (4.9, 4.9, 4.7)
    kula = m.kula(C, S)
    twarz = m.kula((0, 3.25, 1.27), (4.15, 3.4, 2.46))
    baza = B.suma(kula, twarz, k=0.15 * s)
    kepy = []
    for j, (w, krok, rozm) in enumerate(((-44, 60, 1.54), (-10, 45, 1.66), (26, 45, 1.66), (58, 72, 1.6))):
        for az in range(30 if j % 2 else 0, 360, krok):
            if abs(((az + 180) % 360) - 180) < 58 and -30 < w < 45:
                continue                                          # miejsce na pyszczek
            q = _elip(C, (S[0] - 0.95, S[1] - 0.95, S[2] - 0.95), az, w)
            kepy.append(m.kula(q, (rozm, rozm, rozm)))
    kepy.append(m.kula((0.05, 4.8, 1.5), (1.75, 1.0, 1.05)))         # kępka nad czołem
    mech = B.suma(kula, *kepy, k=0.1 * s)
    plamy = [(_elip(C, (S[0] + 0.4, S[1] + 0.4, S[2] + 0.4), az, w), r) for az, w, r in
             ((85, 24, 0.5), (130, 50, 0.45), (175, 18, 0.55), (-85, 24, 0.5), (-130, 50, 0.45), (140, -12, 0.4), (-145, -10, 0.45), (0, 62, 0.42))]

    def zielen(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(M), (len(P), 1))
        for p, r in plamy:
            d = np.linalg.norm(P / s - p, axis=1) / r
            K = B.mies(K, B.hexc(M_J), 0.85 * B.gl(1.15, 0.6, d))
        return B.mies(K, B.hexc(M_C), 0.8 * B.gl(-0.1, -0.85, N[:, 1]))

    def buzia(P, N):
        x, y, z = (P / s).T
        return B.mies(np.tile(B.hexc(MASKA), (len(P), 1)), B.hexc("DCD29A"), 0.7 * B.gl(2.4, 1.8, y))
    malunek = malowane(buzia, *_rumience(m, baza, 1.45, 2.92, 0.33, 0.22), *m.usmiech(baza, 2.6, 0.8, 0.09, "3A2A1E"))
    nosek = m.plama(baza, 0, 3.08, 0.25, 0.18, "F0708A")
    ptaszki = _ptaszki(m, mech, [(0, 4.1, 0), (-0.9, 3.6, 0), (0.9, 3.6, 0), (0, 2.9, 0), (-1.0, 2.3, 0), (1.0, 2.3, 0)], 0.2, 0.055, "2C5A1C")
    # kwiatek z tyłu: na czubku kępki, osobna bryła (w siatce mchu ginął przy upraszczaniu), płatki pochylone za kępką
    c, n = B.na_powierzchni(mech, m.v(_elip(C, (3.4, 3.4, 3.2), -150, 24)), _elip((0, 0, 0), (2, 2, 2), -150, 24))
    M_, r = B.uklad(n), 0.86
    kw = [Cz(m.kula(c / s + n * 0.12, (r * 0.4, r * 0.4, r * 0.3), (0, 0, 0)), "FFD257")]
    for i in range(5):
        R = M_ @ B.obr(0, 0, 72 * i) @ B.obr(14, 0, 0)
        kw.append(Cz(B.elipsoida(c + n * m.sk * 0.06 + R @ m.v(0, r * 0.36, 0), m.v(r * 0.23, r * 0.3, r * 0.1), R), "FFFFFF", 0.004))
    m.b("Kwiatek", "Tulow", kw, tri=260, h=0.011, uv=1.4, cien="8A9AC0", moc=0.3)
    m.b("Tulow", "Tulow", [(mech, malowane(zielen, *ptaszki)), Cz(twarz, malowane(malunek, nosek), 0.0)], tri=1900, h=0.028, uv=1.3, cien=CIEN, moc=0.5)
    m.oczy(baza, 0.92, 3.68, 0.53, 0.66, "8CC63E", MASKA, kosc="Tulow")

    for zn, st in ((1, "L"), (-1, "P")):
        ucho = m.kula((zn * 1.92, 5.75, 0.1), (2.4, 2.45, 0.95), (0, 0, zn * -24))

        def ucho_kol(P, N):
            K = np.tile(B.hexc(M), (len(P), 1))
            return B.mies(K, B.hexc(M_C), 0.85 * B.gl(0.1, -0.5, N[:, 2]))
        cz = [(ucho, malowane(ucho_kol, m.plama(ucho, zn * 1.9, 5.72, 0.8, 0.82, "FF93A2", z=0.1, miekko=0.08))),
              Cz(m.kula((zn * 1.52, 4.95, 0.3), (1.05, 0.8, 0.95)), M, 0.08)]
        if st == "L":                                              # pomarańczowa metka na sznurku
            c = (2.82, 4.72, 0.72)
            met = m.kostka(c, (1.05, 0.72, 0.2), 0.09, (0, 0, -14))
            R = B.obr(0, 0, -14)

            def metka(P, N):
                q = (P / s - c) @ R
                K = np.tile(B.hexc(POM), (len(P), 1))
                return B.mies(K, B.hexc("FFF8EA"), B.gl(1.0, 0.8, np.hypot(np.maximum(np.abs(q[:, 0] - 0.1) - 0.14, 0) / 0.12, q[:, 1] / 0.12)))
            cz += [Cz(met, metka), Cz(m.kapsula((2.5, 5.2, 0.5), (2.5, 4.82, 0.74), 0.09, 0.09), "E8B4C0", 0.02)]
        m.b("Ucho" + st, "Ucho" + st, cz, tri=460 if st == "L" else 280, h=0.022, cien=CIEN, moc=0.35)
        lapka = m.kostka((zn * 0.98, 1.58, 2.12), (0.74, 0.66, 0.74), 0.29)
        palce = [m.kreska(lapka, [(zn * 0.98 + d, 1.36), (zn * 0.98 + d, 1.6)], 0.045, "A84A58", z=2.0) for d in (-0.12, 0.12)]
        m.b("Reka" + st, "Reka" + st, [(lapka, malowane(barwa(SK), *palce))], tri=110, h=0.016, cien=SK_C)
        stopa = m.kostka((zn * 1.05, 0.33, 0.93), (1.14, 0.64, 1.5), 0.31)
        palce = [m.kreska(stopa, [(zn * 1.05 + d, 0.12), (zn * 1.05 + d, 0.42)], 0.045, "A84A58", z=0.95) for d in (-0.18, 0.18)]
        m.b("Noga" + st, "Noga" + st, [(stopa, malowane(barwa(SK), *palce))], tri=130, h=0.02, cien=SK_C)

    og = _krzywa(m, [(0, 1.75, -2.15), (0, 1.7, -3.0), (0, 2.0, -3.65), (0, 2.55, -4.0), (0, 3.1, -4.05)], (0.27, 0.25, 0.23, 0.21, 0.19), 8, k=0.05)
    lis = m.wstega([(0, 3.0, -4.05), (0, 3.65, -3.88), (0, 4.4, -3.62)], (0.12, 0.46, 0.05), (0.12, 0.13, 0.05), n=(0, -0.3, 1))

    def listek(P, N):
        t, u, _v = lis.param(P)
        return B.mies(np.tile(B.hexc(M_J), (len(P), 1)), B.hexc(M_C), B.gl(0.16, 0.06, np.abs(u)) * (t < 0.85))
    m.b("Ogon", "Ogon", [(og, SK), Cz(lis, listek, 0.02)], tri=300, h=0.018, cien=SK_C, moc=0.3)


# ==================================================================== 2. SLIP PENGUIN
def pingwin_slizgacz(m):
    s = m.sk
    GR, GR_J, GR_C, BI, DZ, DZ_C, CIEN = "34437E", "4C5FA6", "253060", "FBFCFF", "FF9E22", "D26C0C", "10163A"
    tl = B.suma(m.kula((0, 3.0, 0), (4.3, 5.4, 3.85)), m.kula((0, 2.55, 0.26), (3.7, 4.2, 3.85)), k=0.3 * s)      # brzuch jak dziś dotyka lodu w ślizgu

    def brzuch(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(GR), (len(P), 1))
        r = np.minimum(np.hypot(x / 1.6, (y - 2.45) / 2.0), np.hypot(x / 1.3, (y - 4.2) / 1.0))
        K = B.mies(K, B.hexc(BI), B.gl(1.05, 0.96, r) * (z > 0.2))
        return B.mies(K, B.hexc("C9CEF2"), 0.8 * B.gl(1.7, 0.7, y) * B.gl(1.04, 0.95, r) * (z > 0.2))
    piora = _ptaszki(m, tl, [(x, y, 0) for y, xs in ((3.9, (-0.55, 0.55)), (3.35, (-1.05, 0, 1.05)), (2.8, (-0.55, 0.55)), (2.25, (-1.05, 0, 1.05)), (1.7, (-0.5, 0.5)))
                                  for x in xs], 0.24, 0.06, GR_J)
    m.b("Tulow", "Tulow", [(tl, malowane(brzuch, *piora))], tri=620, h=0.028, uv=1.15, cien=CIEN, moc=0.3)

    gl = m.kostka((0, 5.45, 0.28), (4.25, 3.7, 3.75), 1.55)

    def maska(P, N):
        x, y, z = (P / s).T
        ax = np.abs(x)
        K = np.tile(B.hexc(GR), (len(P), 1))
        r = np.minimum(np.hypot((ax - 0.82) / 1.02, (y - 5.18) / 1.02), np.hypot(x / 1.45, (y - 4.4) / 0.95))
        return B.mies(K, B.hexc(BI), B.gl(1.05, 0.96, r) * (z > 0.6))
    piora = _ptaszki(m, gl, [(-0.6, 5.2, 0), (0.6, 5.2, 0), (0, 4.75, 0)], 0.24, 0.06, GR_J)
    m.b("Glowa", "Glowa", [(gl, malowane(maska, _polysk_plama(m, gl), *piora))], tri=780, h=0.028, uv=1.45, cien=CIEN, moc=0.3)
    m.oczy(gl, 0.92, 5.2, 0.52, 0.65, "4C86E8", BI, z=0.28)

    gora = m.kula((0, 4.86, 2.3), (1.2, 0.62, 1.25), (6, 0, 0))
    dol = m.kula((0, 4.6, 2.2), (0.86, 0.42, 0.95), (4, 0, 0))
    m.b("Dziob", "Glowa", [(gora, _polysk(m, barwa(DZ), (-0.22, 5.08, 2.62), 0.16, 0.09, "FFE0A0")), Cz(dol, DZ_C)], tri=230, h=0.015, uv=1.4, cien="8A3A08", moc=0.35)

    # gogle z wyprawy na czole
    c0 = (0, 6.42, 0.2)
    tasma = B.czesc_wspolna(B.grubiej(gl, 0.15 * s), m.obrocony(m.kostka(c0, (7, 0.56, 7), 0.12), c0, (-10, 0, 0)), 0.04)

    def pasek(P, N):
        y = (P[:, 1] / s - 6.42) * 0.985 - (P[:, 2] / s - 0.2) * 0.174
        return B.mies(np.tile(B.hexc(POM), (len(P), 1)), B.hexc(POM_C), 0.8 * B.gl(0.05, 0.025, np.abs(np.abs(y) - 0.18)))
    cz = [(tasma, pasek)]
    for zn in (1, -1):
        c, n, R = _na_przodzie(m, gl, zn * 0.76, 6.72, 0.28)
        M_ = B.uklad(n)
        ramka = B.walec(m.v(c + n * 0.16), 0.66 * s, 0.54 * s, 0.12 * s, R)
        szklo = B.elipsoida(m.v(c + n * 0.4), m.v(0.49, 0.49, 0.18), M_)

        def szyba(P, N, c=c, M_=M_):
            q = (P / s - c) @ M_
            K = B.mies(np.tile(B.hexc("58C2F4"), (len(P), 1)), B.hexc("A6E6FF"), B.gl(-0.4, 0.45, q[:, 1]))
            d = q[:, 0] * 0.75 + q[:, 1] * 0.66
            return B.mies(K, np.ones(3), 0.9 * np.maximum(B.gl(0.11, 0.07, np.abs(d - 0.12)), B.gl(0.05, 0.03, np.abs(d + 0.14))))
        cz += [Cz(ramka, _brzeg(m, c, M_, 0.53, POM, POM_C), 0.02), Cz(szklo, szyba)]
    c, n, R = _na_przodzie(m, gl, 0, 6.72, 0.28)
    cz.append(Cz(m.kapsula(c + n * 0.18 + (-0.25, 0, 0), c + n * 0.18 + (0.25, 0, 0), 0.14), POM_C, 0.02))
    m.b("Gogle", "Gogle", cz, tri=880, h=0.019, uv=1.35, cien="5A2208", moc=0.35, polysk=0.4)

    for zn, st in ((1, "L"), (-1, "P")):
        skrz = m.wstega([(zn * 1.78, 4.45, 0.0), (zn * 2.14, 3.6, 0.02), (zn * 2.42, 2.5, 0.02), (zn * 2.56, 1.62, 0.0)], (0.5, 0.86, 0.74, 0.22), (0.36, 0.38, 0.32, 0.16), n=(zn, 0.25, 0))

        def skrzydlo(P, N, zn=zn, ws=skrz):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(GR), (len(P), 1))
            K = B.mies(K, B.hexc(GR_J), 0.85 * B.gl(0.12, 0.05, np.abs(u - 0.35)) * (t > 0.3) * (t < 0.8) * (N[:, 0] * zn > 0))
            return B.mies(K, B.hexc(GR_J), B.gl(0.0, 0.4, -N[:, 0] * zn))
        m.b("Reka" + st, "Reka" + st, [(skrz, skrzydlo)], tri=250, h=0.024, cien=CIEN, moc=0.3)
        noga = m.kapsula((zn * 0.95, 0.75, 0.35), (zn * 1.0, 0.36, 0.55), 0.42, 0.35)
        cz = [(noga, DZ), Cz(m.kostka((zn * 1.0, 0.25, 0.75), (1.35, 0.5, 1.5), 0.23), DZ, 0.1)]
        cz += [Cz(m.kapsula((zn * 1.0 + dx * 0.75, 0.25, 1.1), (zn * 1.0 + dx, 0.24, 1.68), 0.26, 0.23), DZ, 0.04) for dx in (-0.45, 0, 0.45)]
        m.b("Noga" + st, "Noga" + st, cz, tri=250, h=0.02, cien="8A3A08", moc=0.45)
    og = m.wstega([(0, 1.35, -1.5), (0, 0.95, -2.2), (0, 0.62, -2.85)], (0.75, 0.72, 0.2), (0.4, 0.28, 0.12), n=(0, 1, -0.6))
    m.b("Ogon", "Ogon", [(og, GR_C)], tri=130, h=0.024, cien=CIEN)


def _polysk_plama(m, gl):
    """Jasny błysk na granatowym boku głowy, jak na ikonie."""
    return m.plama(gl, -1.75, 5.0, 0.12, 0.42, "6E82C8", z=0.0, kier=(-0.75, 0, 0.6), moc=0.7)


def _brzeg(m, c, M_, r, kolor, ciemny):
    """Oprawa: ciemniejszy pierścień przy szkle."""
    def f(P, N):
        q = (P / m.sk - c) @ M_
        return B.mies(np.tile(B.hexc(kolor), (len(P), 1)), B.hexc(ciemny), B.gl(r + 0.03, r - 0.03, np.hypot(q[:, 0], q[:, 1])))
    return f


# ==================================================================== 3. WALRUS PUP
def maly_mors(m):
    s = m.sk
    SK, SK_C, SK_J, PY, PY_C, KL, CIEN = "94607A", "744458", "B07E92", "D6A9A2", "8A5A60", "FFF8E8", "4A2440"
    C, S = (0, 2.5, -0.95), (4.7, 4.3, 6.2)
    tl = B.suma(m.kula(C, S), m.kula((0, 1.6, -3.2), (3.3, 2.6, 3.0)), k=0.35 * s)
    plam = [(_elip(C, S, az, w), r) for az, w, r in ((125, 42, 0.42), (150, 20, 0.34), (-130, 46, 0.36), (-150, 16, 0.4), (180, 56, 0.4), (105, 16, 0.3), (-108, 14, 0.3))]
    plam += [((0.55, 2.6, -4.35), 0.3), ((-0.5, 2.15, -4.6), 0.26)]

    def skora(P, N):
        y = P[:, 1] / s
        K = np.tile(B.hexc(SK), (len(P), 1))
        return B.mies(K, B.hexc(SK_J), 0.8 * B.gl(1.7, 1.0, y))
    m.b("Tulow", "Tulow", [(tl, _kropki(skora, m, plam, SK_C))], tri=620, h=0.03, uv=1.1, cien=CIEN, moc=0.35)

    gl = m.kostka((0, 4.95, 1.4), (4.6, 4.15, 3.95), 1.93)
    pol = [m.kula((zn * 0.82, 4.02, 2.85), (2.0, 1.65, 1.7)) for zn in (1, -1)]
    glp = B.suma(gl, B.suma(*pol, k=0.05 * s), k=0.1 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        d = np.minimum(pol[0](P), pol[1](P)) / s
        K = np.tile(B.hexc(SK), (len(P), 1))
        K = B.mies(K, B.hexc(SK_J), 0.5 * B.gl(1.2, 0.3, np.hypot(x / 1.6, (y - 6.6) / 0.8)) * (z > 0.5))
        K = B.mies(K, B.hexc(PY), B.gl(0.1, 0.02, d) * (z > 2.0))
        K = B.mies(K, B.hexc(PY_C), B.gl(0.075, 0.035, np.abs(x)) * B.gl(4.5, 4.3, y) * (z > 3.0))        # rowek między policzkami
        return B.mies(K, B.hexc(KREM), B.gl(1.06, 0.92, np.hypot((np.abs(x) - 1.0) / 0.42, (y - 6.28 + 0.12 * (np.abs(x) - 1.0)) / 0.23)) * (z > 1.0))
    kropki = [m.plama(glp, zn * (0.95 + dx), 4.0 + dy, 0.09, 0.09, PY_C, z=2.0) for zn in (1, -1) for dx, dy in ((-0.22, 0.16), (0.24, 0.12), (0.02, -0.2))]
    m.b("Glowa", "Glowa", [(glp, malowane(_kropki(mordka, m, [((0.85, 5.9, -0.2), 0.32), ((-0.6, 5.35, -0.55), 0.36), ((0.5, 4.75, -0.57), 0.26), ((-1.5, 6.1, 0.1), 0.24)], SK_C), *_rumience(m, glp, 1.82, 4.72, 0.36, 0.24, z=1.4), *kropki))], tri=1000, h=0.03, uv=1.45, cien=CIEN, moc=0.35)
    m.b("Nos", "Glowa", [(m.kula((0, 4.82, 3.45), (1.12, 0.78, 0.66)), _polysk(m, barwa("44283E"), (-0.22, 5.0, 3.72), 0.2, 0.11, "B08CA8"))], tri=90, h=0.015,
        cien="140814", polysk=0.3)
    m.oczy(gl, 1.05, 5.45, 0.52, 0.65, "58A8F0", SK, z=1.4)
    kly = [Cz(m.kapsula((zn * 0.66, 3.5, 3.12), (zn * 0.72, 2.0, 3.36), 0.29, 0.09), B.przejscie(["DCEFFF", KL, KL], (0, 1, 0), 2.0 * s, 3.0 * s)) for zn in (1, -1)]
    m.b("Kly", "Glowa", kly, tri=160, h=0.016, cien="8A7A70", moc=0.3, polysk=0.35)

    # koło ratunkowe (ta sama oś i pochylenie co dziś)
    c = np.array((0, 3.05, 0.75))
    R = B.obr(31.5, 0, 0)

    def kolo(P, N):
        q = (P / s - c) @ R
        a = np.degrees(np.arctan2(q[:, 0], q[:, 2])) + 22.0
        d = np.abs((a + 45) % 90 - 45)
        K = np.tile(B.hexc(POM), (len(P), 1))
        K = B.mies(K, B.hexc(KREM), B.gl(18.6, 17.4, d))
        bl = np.hypot(q[:, 0], q[:, 2]) - 2.3
        return B.mies(K, np.ones(3), 0.55 * B.gl(0.1, 0.04, np.abs(bl - 0.12)) * (q[:, 1] > 0.3) * B.gl(10, 6, np.abs((a % 90) - 58)))
    m.b("Kolo", "Kolo", [(m.torus(c, 2.3, 0.57, (31.5, 0, 0)), kolo)], tri=780, h=0.028, uv=1.2, cien="8A4A30", moc=0.4, polysk=0.4)

    for zn, st in ((1, "L"), (-1, "P")):
        ramie = m.kapsula((zn * 1.75, 1.45, 0.75), (zn * 2.3, 0.85, 1.0), 0.7, 0.52)
        pl = m.wstega([(zn * 1.95, 0.75, 0.9), (zn * 2.7, 0.52, 1.2), (zn * 3.3, 0.41, 1.48), (zn * 3.72, 0.38, 1.68)], (0.6, 0.84, 0.78, 0.4), (0.42, 0.33, 0.26, 0.18), n=(0, 1, 0))

        def pletwa(P, N, ws=pl):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(SK), (len(P), 1))
            K = B.mies(K, B.hexc(SK_C), 0.9 * B.gl(0.45, 0.85, t))
            return B.mies(K, B.hexc("4A2A3C"), B.gl(0.1, 0.05, np.abs(np.abs(u) - 0.33)) * (t > 0.78) * (N[:, 1] > 0))
        m.b("Reka" + st, "Reka" + st, [(ramie, SK), Cz(pl, pletwa, 0.1)], tri=330, h=0.026, cien=CIEN)
    cz = [(m.kula((0, 0.86, -4.25), (1.9, 1.12, 1.7)), SK)]
    for zn in (1, -1):
        w = m.wstega([(zn * 0.35, 0.62, -4.5), (zn * 0.85, 0.46, -5.2), (zn * 1.4, 0.38, -6.0)], (0.5, 0.68, 0.45), (0.32, 0.26, 0.19), n=(0, 1, 0))
        cz.append(Cz(w, SK_C, 0.08))
    m.b("Ogon", "Ogon", cz, tri=360, h=0.026, cien=CIEN)


# ==================================================================== 4. NARWHAL CALF
def maly_narwal(m):
    s = m.sk
    GR, GR_J, GR_C, BR, CE, CIEN = "5078D2", "7C9FEC", "3557A8", "F0F5FF", "34529E", "1E2E70"
    CYJ = "6FE4F4"

    def dwa_kolory(kropki=()):
        """Granatowy grzbiet i jasny brzuch; ta sama granica na tułowiu, głowie i ogonie."""
        def f(P, N):
            x, y, z = (P / s).T
            K = np.tile(B.hexc(GR), (len(P), 1))
            K = B.mies(K, B.hexc(GR_C), 0.6 * B.gl(5.1, 5.8, y))
            for p, r in kropki:
                K = B.mies(K, B.hexc(CE), B.gl(1.08, 0.92, np.linalg.norm(P / s - p, axis=1) / r))
            g = np.interp(z, (-5.0, -2.5, 0.0, 2.0, 3.3), (4.0, 3.25, 3.0, 3.35, 3.72))
            return B.mies(K, B.hexc(BR), B.gl(0.05, -0.05, y - g))
        return f
    C, S = (0, 3.9, -0.4), (4.3, 3.8, 5.6)
    cetki = [(_elip(C, S, az, w), r) for az, w, r in ((118, 48, 0.3), (150, 28, 0.32), (100, 22, 0.26), (-112, 40, 0.3), (-145, 52, 0.26), (-128, 16, 0.3), (180, 38, 0.3),
                                                      (165, 60, 0.22), (-95, 26, 0.2), (135, 10, 0.2))]
    m.b("Tulow", "Tulow", [(B.suma(m.kula(C, S), m.kula((0, 3.15, -0.15), (3.6, 2.7, 4.9)), k=0.3 * s), dwa_kolory(cetki))], tri=640, h=0.03, uv=1.15, cien=CIEN, moc=0.3)

    gl = m.kostka((0, 4.1, 1.35), (4.35, 3.75, 4.0), 1.8)
    grzbiet = m.kula((0, 5.88, 0.0), (0.7, 0.55, 1.9))
    cg = [((1.3, 5.55, 0.3), 0.24), ((-1.45, 5.4, 0.1), 0.26), ((0.75, 5.85, 1.2), 0.16), ((-0.6, 5.9, 0.9), 0.18)]
    m.b("Glowa", "Glowa", [(gl, malowane(dwa_kolory(cg), *_rumience(m, gl, 1.72, 3.72, 0.38, 0.25, z=1.35), m.luk(gl, 3.32, 1.1, 0.3, 0.12, "26305E", z=1.35),
                                         m.plama(gl, -1.2, 5.75, 0.4, 0.13, "A8C4FF", z=1.6, kier=(-0.2, 0.7, 0.7), moc=0.85))), Cz(grzbiet, GR_C, 0.1)],
        tri=1000, h=0.03, uv=1.5, cien=CIEN, moc=0.3,
        odejmij=[(m.kula((zn * 2.35, 3.05, 0.2), (2.0, 1.6, 1.8)), 0.12 * s) for zn in (1, -1)])          # wybranie pod płetwy: pod spodem ten sam kolor tułowia
    m.oczy(gl, 1.22, 4.5, 0.6, 0.74, "B878FF", GR, z=1.35)

    kat = math.radians(48.0)
    os_ = np.array((0, math.sin(kat), math.cos(kat)))
    p0 = np.array((0, 5.35, 2.75))
    a, b = p0 - os_ * 0.35, p0 + os_ * 3.42
    M_ = B.uklad(os_)
    PAL = [B.hexc(h) for h in ("C9A6FF", "9CC8FF", "FFD69A", "FFB0D8", "A6F0C0")]

    def spirala(P, N):
        q = (P / s - p0) @ M_
        t = q[:, 2] / 0.52 + np.arctan2(q[:, 0], q[:, 1]) / (2 * np.pi)
        i = np.floor(t).astype(int) % len(PAL)
        f = t - np.floor(t)
        K = np.array(PAL)[i]
        K = B.mies(K, np.ones(3), 0.45 * B.gl(0.3, 0.6, f) * B.gl(1.0, 0.7, f))
        return B.mies(K, B.hexc("7A62B8"), 0.75 * B.gl(0.12, 0.04, np.minimum(f, 1 - f)))
    rog = m.kapsula(a, b, 0.56, 0.1)
    zwoje = [m.torus(p0 + os_ * t, 0.0001 + (0.55 - 0.13 * t), 0.07, (90 - 48.0, 0, 0)) for t in (0.65, 1.15, 1.65, 2.12, 2.55)]
    obr_ = m.torus(p0 + os_ * 0.12, 0.6, 0.2, (90 - 48.0, 0, 0))
    m.b("Rog", "Rog", [(B.suma(rog, *zwoje, k=0.06 * s), spirala), Cz(obr_, _polysk(m, barwa(POM), tuple(p0 + os_ * 0.12 + (-0.42, 0.34, 0.28)), 0.15, 0.13, "FFD9A0"))],
        tri=460, h=0.016, uv=1.5, cien="5A3A8A", moc=0.35, polysk=0.35)

    for zn, st in ((1, "L"), (-1, "P")):
        pl = m.wstega([(zn * 1.8, 3.18, 0.15), (zn * 2.4, 3.0, 0.15), (zn * 3.15, 2.74, 0.02), (zn * 3.72, 2.5, -0.26)], (0.36, 0.66, 0.55, 0.08), (0.18, 0.22, 0.18, 0.07), n=(zn * 0.35, 1, 0))

        def pletwa(P, N, ws=pl):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(GR), (len(P), 1))
            K = B.mies(K, B.hexc(CYJ), B.gl(0.0, -0.35, N[:, 1]) * B.gl(0.12, 0.25, t))
            return B.mies(K, B.hexc(GR_C), 0.8 * B.gl(0.55, 0.95, t) * (N[:, 1] > 0))
        m.b("Reka" + st, "Reka" + st, [(pl, pletwa)], tri=220, h=0.022, cien=CIEN, moc=0.3)

    og = _krzywa(m, [(0, 3.85, -1.95), (0, 3.92, -2.9), (0, 4.08, -3.8), (0, 4.35, -4.75)], (1.5, 1.22, 0.86, 0.5), 7, k=0.2)
    m.b("Ogon", "Ogon", [(og, dwa_kolory([((0.5, 5.1, -2.7), 0.24), ((-0.45, 4.95, -3.3), 0.2)]))], tri=300, h=0.028, cien=CIEN, moc=0.3)
    cz = [(m.kapsula((0, 4.33, -4.6), (0, 4.42, -5.3), 0.52, 0.44), GR)]
    for zn in (1, -1):
        w = m.wstega([(zn * 0.1, 4.42, -5.2), (zn * 0.85, 4.55, -5.55), (zn * 1.6, 4.72, -5.95), (zn * 2.2, 4.86, -6.42)], (0.42, 0.62, 0.52, 0.08), (0.3, 0.24, 0.19, 0.07), n=(0, 1, 0.15))

        def ogonowa(P, N, ws=w):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(GR), (len(P), 1))
            K = B.mies(K, B.hexc(CYJ), B.gl(0.0, -0.35, N[:, 1]) * B.gl(0.1, 0.25, t))
            return B.mies(K, B.hexc(GR_C), 0.8 * B.gl(0.5, 0.95, t) * (N[:, 1] > 0))
        cz.append(Cz(w, ogonowa, 0.08))
    m.b("Ogon2", "Ogon2", cz, tri=360, h=0.022, cien=CIEN, moc=0.3)

    for kosc, p, r in (("Banka1", (2.75, 5.7, -0.4), 0.41), ("Banka2", (-2.75, 5.0, -1.3), 0.31)):
        def banka(P, N, p=np.array(p), r=r):
            q = (P / s - p) / r
            K = B.paleta([B.hexc("6CC8FF"), B.hexc("A6E8FF"), B.hexc("E4FBFF")], B.gl(-0.9, 0.9, q[:, 1]))
            K = B.mies(K, B.hexc("D8B8FF"), 0.6 * B.gl(-0.3, -0.9, q[:, 1]))
            for zn in (1, -1):
                K = B.mies(K, np.ones(3), B.gl(1.0, 0.75, np.linalg.norm(q - np.array((-0.38, 0.45, 0.8 * zn)), axis=1) / 0.32))
            return K
        m.b(kosc, kosc, [(m.kula(p, (2 * r,) * 3), banka)], tri=170, h=0.014, uv=1.4, bez_cienia=True, polysk=0.2)


# ==================================================================== 5. LITTLE MAMMOTH
def mamucik(m):
    s = m.sk
    FU, FU_C, FU_J, WL, WL_C, PAZ, CIEN = "8E4E30", "6A3622", "B06C42", "70391F", "542814", "FFE9C4", "3A1A18"
    ZORZA = ("FFE9B8", "FF7CC4", "C77CFF", "6FA8FF", "5CF0BE")
    tl = B.suma(m.kula((0, 3.2, -1.1), (4.7, 4.1, 5.0)), m.kula((0, 4.9, -0.4), (2.7, 1.9, 2.4)), k=0.35 * s)
    fut = _futro(m, barwa(FU), FU_C, (1.95, 2.75, 3.6), n=13, amp=0.17, szer=0.36, moc=0.65, os_=(0, -1.1), gdzie=lambda x, y, z: B.gl(0.9, 0.1, z))
    kepki = _ptaszki(m, tl, [(0, 4.3, 0), (-0.7, 3.9, 0), (0.7, 3.9, 0)], 0.24, 0.06, WL_C)
    m.b("Tulow", "Tulow", [(tl, malowane(fut, *kepki))], tri=460, h=0.03, uv=1.1, cien=CIEN, moc=0.35)

    gl = m.kostka((0, 5.02, 1.2), (4.7, 4.15, 3.95), 1.95)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(FU), (len(P), 1))
        K = B.mies(K, B.hexc(FU_J), 0.55 * B.gl(1.1, 0.4, np.hypot(x / 1.2, (y - 4.2) / 0.9)) * (z > 1.5))
        return B.mies(K, B.hexc(WL), B.gl(1.06, 0.92, np.hypot((np.abs(x) - 1.1) / 0.36, (y - 6.42) / 0.13)) * (z > 1.5))
    kepki = _ptaszki(m, gl, [(0, 5.6, 0), (-0.8, 5.2, 0), (0.8, 5.2, 0), (0, 4.6, 0)], 0.24, 0.06, WL_C)
    kosm = []                                                      # grzywka z ikony: miękkie, zaokrąglone kosmyki leżące na głowie
    for x0, y0, z0, x1, y1, z1, r0, r1 in (
            (-0.25, 7.1, 1.4, -0.42, 6.86, 2.5, 0.54, 0.42), (0.35, 7.1, 1.4, 0.4, 6.98, 2.52, 0.46, 0.33), (0.8, 7.1, 1.3, 1.08, 7.0, 2.28, 0.44, 0.31),      # nad czołem
            (-0.8, 7.1, 1.3, -1.18, 6.97, 2.25, 0.46, 0.35), (1.0, 7.0, 1.2, 1.62, 6.92, 1.8, 0.44, 0.31), (-1.0, 7.0, 1.2, -1.7, 6.76, 1.72, 0.48, 0.4),
            (1.0, 7.0, 0.9, 1.88, 6.64, 1.05, 0.5, 0.4), (-1.0, 7.0, 0.9, -1.86, 6.84, 0.98, 0.44, 0.31), (0.9, 7.0, 0.7, 1.68, 6.88, 0.35, 0.44, 0.31),       # boki
            (-0.9, 7.0, 0.7, -1.66, 6.62, 0.26, 0.5, 0.41), (0.6, 7.0, 0.5, 0.95, 6.66, -0.24, 0.5, 0.41), (0.2, 7.0, 0.5, 0.22, 6.84, -0.5, 0.46, 0.33),       # tył
            (-0.3, 7.0, 0.5, -0.55, 6.6, -0.42, 0.5, 0.42), (-0.7, 7.0, 0.5, -1.18, 6.86, -0.08, 0.46, 0.32),
            (0.45, 7.35, 0.9, -0.72, 7.9, 1.3, 0.62, 0.42), (0.45, 7.35, 1.0, 1.18, 7.7, 1.2, 0.52, 0.34), (-0.4, 7.35, 0.8, -1.28, 7.5, 0.72, 0.5, 0.34),       # czubek
            (0.15, 7.4, 1.1, 0.3, 7.68, 1.75, 0.5, 0.33), (0.1, 7.35, 0.7, 0.4, 7.74, 0.05, 0.52, 0.34)):
        kosm.append(m.kapsula((x0, y0, z0), (x1, y1, z1), r0, r1))

    def wlosy(P, N):
        x, y, z = (P / s).T
        D = np.sort(np.stack([k(P) for k in kosm], 1), 1) / s
        K = B.mies(np.tile(B.hexc(WL), (len(P), 1)), B.hexc(FU), 0.75 * B.gl(0.35, 0.95, N[:, 1]) * B.gl(6.85, 7.4, y))
        return B.mies(K, B.hexc(WL_C), 0.85 * B.gl(0.075, 0.02, D[:, 1] - D[:, 0]))              # ciemna linia między kosmykami
    m.b("Czupryna", "Glowa", [(B.suma(m.kula((0, 6.85, 1.05), (3.0, 1.6, 2.75)), *kosm, k=0.05 * s), wlosy)], tri=680, h=0.024, uv=1.35, cien=CIEN, moc=0.4)
    m.b("Glowa", "Glowa", [(gl, malowane(mordka, *_rumience(m, gl, 1.88, 4.72, 0.38, 0.25, z=1.2), *kepki))], tri=560, h=0.03, uv=1.35,
        cien=CIEN, moc=0.4)
    m.oczy(gl, 1.2, 5.55, 0.56, 0.7, "3FD8D0", FU, z=1.2)

    for zn, st in ((1, "L"), (-1, "P")):
        R = (0, zn * -20, zn * 14)
        c = (zn * 2.6, 5.0, 0.7)
        ucho = m.kula(c, (0.85, 2.35, 2.05), R)
        n = B.obr(*R)[:, 0] * zn

        def ucho_kol(P, N, c=np.array(c), M_=B.obr(*R), zn=zn):
            q = (P / s - c) @ M_
            K = np.tile(B.hexc(FU_C), (len(P), 1))
            return B.mies(K, B.hexc("F28A92"), B.gl(1.0, 0.88, np.hypot((q[:, 1] + 0.02) / 0.84, (q[:, 2] - 0.06) / 0.72)) * (q[:, 0] * zn > 0))
        m.b("Ucho" + st, "Ucho" + st, [(ucho, ucho_kol)], tri=200, h=0.022, uv=1.15, cien=CIEN, moc=0.3)

    droga = [np.array(p) for p in ((0.95, 3.95, 2.5), (1.25, 3.3, 3.3), (1.5, 3.05, 4.1), (1.42, 3.4, 4.95), (1.1, 4.0, 5.35))]
    cz = []
    for zn in (1, -1):
        pk = [tuple(p * (zn, 1, 1)) for p in droga]
        mi, L = _wzdluz(m, pk, 24)

        def zorza(P, N, mi=mi, L=L):
            t = mi(P) / L
            K = B.paleta([B.hexc(h) for h in ("FFF0D8", "FF9ADA", "F56CD8", "B07CFF", "48DCEC", "5CF4D8")], t)
            return B.mies(K, np.ones(3), 0.5 * B.gl(0.75, 1.0, N[:, 1]))
        cz.append(Cz(_krzywa(m, pk, (0.44, 0.43, 0.38, 0.29, 0.14), 11, k=0.05), zorza))
    m.b("Kly", "Kly", cz, tri=440, h=0.02, uv=1.35, cien="7A3A9A", moc=0.25, polysk=0.3)

    pt = [(0, 4.65, 2.85), (0, 3.95, 3.38), (0, 3.35, 3.65), (0, 2.75, 3.8), (0, 2.2, 4.0), (0, 1.8, 4.42), (0, 1.76, 5.0)]
    mi, L = _wzdluz(m, pt, 40)

    def traba(P, N):
        x, y, z = (P / s).T
        l = mi(P)
        K = np.tile(B.hexc(FU), (len(P), 1))
        f = np.abs((l / 0.42) % 1.0 - 0.5)
        K = B.mies(K, B.hexc(FU_C), 0.75 * B.gl(0.13, 0.05, f) * (l > 0.7) * (l < L - 0.25) * (N[:, 2] + N[:, 1] * 0.6 > -0.1))
        K = B.mies(K, B.hexc("F28A92"), B.gl(5.12, 5.2, z))
        return B.mies(K, B.hexc("8A3A44"), B.gl(1.0, 0.75, np.hypot((np.abs(x) - 0.16) / 0.075, (y - 1.8) / 0.12)) * (z > 5.2))
    m.b("Traba", "Traba", [(_krzywa(m, pt[:3] + [(0, 3.05, 3.73)], (0.72, 0.63, 0.57, 0.53), 6), traba)], tri=200, h=0.024, uv=1.15, cien=CIEN)
    m.b("Traba2", "Traba2", [(_krzywa(m, [(0, 3.1, 3.72)] + pt[3:], (0.52, 0.5, 0.46, 0.43, 0.44), 9), traba)], tri=260, h=0.022, uv=1.2, cien=CIEN)

    # derka: siodło ze złotym obszyciem i chwostami
    ZL, ZL_J = "FFC234", "FFE07A"
    zc = -1.55
    der = B.czesc_wspolna(B.grubiej(tl, 0.16 * s), m.kostka((0, 5.0, zc), (7, 5.0, 2.7), 0.22), 0.06)

    def derka(P, N):
        x, y, z = (P / s).T
        d = np.minimum(1.35 - np.abs(z - zc), y - 2.5)
        K = np.tile(B.hexc(POM), (len(P), 1))
        K = B.mies(K, B.hexc(ZL), B.gl(0.36, 0.32, d))
        K = B.mies(K, B.hexc(POM_C), B.gl(0.05, 0.03, np.abs(d - 0.5)))
        r = np.abs(x) + np.abs(z - zc)
        K = B.mies(K, B.hexc(ZL_J), B.gl(0.46, 0.42, r) * (y > 4))
        r = np.abs(y - 3.75) + np.abs(z - zc)
        return B.mies(K, B.hexc(ZL_J), np.maximum(B.gl(0.42, 0.38, r) * B.gl(0.2, 0.24, r), B.gl(0.1, 0.06, r)) * (np.abs(x) > 1.2))
    cz = [(der, derka)]
    for zn in (1, -1):
        for dz in (-0.95, 0.0, 0.95):
            p = B.na_powierzchni(tl, m.v(0, 2.5, zc + dz), (zn, 0, 0))[0] / s + (zn * 0.16, 0, 0)
            p = p + (zn * 0.06, -0.06, 0)
            cz += [Cz(m.kula(p, (0.4, 0.4, 0.4)), ZL_J), Cz(m.kapsula(p - (0, 0.24, 0), p - (zn * 0.05, 0.66, 0), 0.1, 0.24), ZL)]
    m.b("Derka", "Derka", cz, tri=640, h=0.026, uv=1.2, cien="8A3A08", moc=0.35)

    for zn, st in ((1, "L"), (-1, "P")):
        for para, z in (("Przod", 0.45), ("Tyl", -2.55)):
            noga = B.suma(m.kapsula((zn * 1.25, 2.0, z), (zn * 1.25, 0.85, z), 0.82, 0.84), m.walec((zn * 1.25, 0.43, z), 1.66, 0.84, faza=0.34), k=0.12 * s)

            def skora(P, N, z=z):
                y = P[:, 1] / s
                K = np.tile(B.hexc(FU), (len(P), 1))
                K = B.mies(K, B.hexc(FU_C), 0.85 * B.gl(1.5, 0.7, y))
                return B.mies(K, B.hexc(WL_C), 0.7 * B.gl(0.05, 0.025, np.abs(y - 1.15)) * (P[:, 2] / s > z + 0.3))
            paz = [Cz(m.kula((zn * 1.25 + dx, 0.27, z + 0.79 - abs(dx) * 0.28), (0.44, 0.46, 0.32), (0, dx * 60, 0)), PAZ, 0.01) for dx in (-0.45, 0, 0.45)]
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(noga, skora)] + paz, tri=205, h=0.026, cien=CIEN, moc=0.3)
    m.b("Ogon", "Ogon", [(_krzywa(m, [(0, 3.7, -3.4), (0, 3.05, -3.8), (0, 2.5, -4.02)], (0.27, 0.23, 0.2), 5), FU),
                         Cz(m.kula((0, 2.25, -4.1), (0.72, 0.8, 0.72)), WL, 0.04), Cz(m.kapsula((0, 2.15, -4.12), (0, 1.6, -4.22), 0.3, 0.05), WL, 0.06)], tri=150, h=0.022, cien=CIEN)

    # strzępy zorzy: falujące wstęgi po łuku wokół osi swojej kości (krążą nad głową, więc leżą wyżej niż grzywka)
    for kosc, r, y0, zn in (("Zorza1", 2.85, 7.8, 1), ("Zorza2", 3.2, 7.3, -1)):
        pk = []
        for u in np.linspace(-1, 1, 11):
            a = math.radians(90 + 52 * u)
            pk.append((zn * r * math.sin(a), y0 + 0.27 * math.sin(u * 5.6), -0.6 + r * math.cos(a)))
        ws = m.wstega(pk, (0.14,) + (0.34,) * 9 + (0.14,), (0.06,) + (0.1,) * 9 + (0.06,), n=(1, 0, 0), ile=40)

        def wstazka(P, N, ws=ws, zn=zn):
            t, u, _v = ws.param(P)
            K = B.paleta([B.hexc(h) for h in ZORZA[1:]], t if zn > 0 else 1 - t)
            return B.mies(K, np.ones(3), 0.55 * B.gl(0.24, 0.0, np.abs(u + 0.3)))
        m.b(kosc, kosc, [(ws, wstazka)], tri=200, h=0.014, uv=1.3, bez_cienia=True, polysk=0.35)


PETY = {"mszysta_myszka": mszysta_myszka, "pingwin_slizgacz": pingwin_slizgacz, "maly_mors": maly_mors, "maly_narwal": maly_narwal, "mamucik": mamucik}
PLANSZA = "lodowiec_makieta.jpg"
NAZWY = {"mszysta_myszka": "Moss Mouse", "pingwin_slizgacz": "Slip Penguin", "maly_mors": "Walrus Pup", "maly_narwal": "Narwhal Calf", "mamucik": "Little Mammoth"}
KLATKI = {"mszysta_myszka": ("psota", 74), "pingwin_slizgacz": ("psota", 40), "maly_mors": ("psota", 41), "maly_narwal": ("popis", 66), "mamucik": ("popis", 66)}
ODL = {"mszysta_myszka": 6.0, "pingwin_slizgacz": 6.4, "maly_mors": 6.0, "maly_narwal": 7.0, "mamucik": 6.8}
ODL_GORA = {"maly_mors": 0.2, "maly_narwal": 0.9, "mamucik": 0.4}
