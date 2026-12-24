# -*- coding: utf-8 -*-
"""PETY V3, kraina Pustyni: tylko wygląd. Kości, klipy i skala: pety_pustyni_candy.py (przez pety_v3_wspolne).

Liczby to jednostki robocze z pety_pustyni_candy.py (te same miejsca kości), wzór wyglądu: ikony PetyIkony2D.
Status: propozycja.
"""
import math

import numpy as np

from swiat.postacie.pety_v3_dzungla import _kwiat, _lancuch, _rumience
from swiat.postacie.pety_v3_wspolne import B, BIEL, Cz, ROZ, TUSZ, barwa, malowane


def _elip(c, s, az, w):
    """Punkt na elipsoidzie (środek c, pełne wymiary s): azymut od przodu, wysokość w stopniach."""
    a, w = math.radians(az), math.radians(w)
    return (c[0] + s[0] / 2 * math.cos(w) * math.sin(a), c[1] + s[1] / 2 * math.sin(w), c[2] + s[2] / 2 * math.cos(w) * math.cos(a))


def _kropki(baza, m, lista, kolor, brzeg=None):
    """Kulki malowane w przestrzeni: (punkt, promień)."""
    def f(P, N):
        K = baza(P, N)
        Q = P / m.sk
        for p, r in lista:
            d = np.linalg.norm(Q - p, axis=1) / r
            if brzeg:
                K = B.mies(K, B.hexc(brzeg), B.gl(1.38, 1.22, d))
            K = B.mies(K, B.hexc(kolor), B.gl(1.08, 0.92, d))
        return K
    return f


def _polysk(m, baza, c, rx, ry, kolor="FFFFFF", moc=0.8):
    """Jedna jasna plamka (z przodu i z boku), jak błysk na ikonie."""
    def f(P, N):
        K = baza(P, N)
        d = P / m.sk - c
        return B.mies(K, B.hexc(kolor), moc * B.gl(1.1, 0.8, np.sqrt((d[:, 0] / rx) ** 2 + (d[:, 1] / ry) ** 2 + (d[:, 2] / (rx * 2)) ** 2)))
    return f


# ==================================================================== 1. CACTUSKIN
def kaktusik(m):
    s = m.sk
    ZI, ZI_J, ZI_C, TER, TER_J, TER_C, KOL = "45B347", "7AD86A", "2C8436", "E2743C", "F59A5E", "A4461E", "FFF4D6"
    CIEN = "17401E"
    pot = m.walec((0, 1.38, 0), 3.55, 2.5, faza=0.28)

    def wzor(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(TER), (len(P), 1))
        a = (np.degrees(np.arctan2(x, z)) / 36.0) % 1.0 - 0.5
        d = np.abs(a) / 0.34 + np.abs(y - 1.35) / 0.72
        K = B.mies(K, B.hexc(TER_C), B.gl(1.3, 1.18, d))
        return B.mies(K, B.hexc("FFE9C8"), B.gl(1.06, 0.94, d))
    rant = m.walec((0, 2.68, 0), 4.15, 0.8, faza=0.3)
    ziemia = m.walec((0, 3.0, 0), 3.5, 0.3, faza=0.12)
    m.b("Doniczka", "Tulow", [(pot, wzor), Cz(rant, barwa(TER_J), 0.02), Cz(ziemia, "6B4226", 0.02)], tri=700, h=0.028, cien="6A2A12", moc=0.4)

    C, S = (0, 4.75, 0.05), (4.1, 4.4, 3.8)
    gl = m.kula(C, S)

    def skora(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(ZI), (len(P), 1))
        az = np.degrees(np.arctan2(x, z - 0.05))
        for a0 in (-152, -112, -70, 70, 112, 152):                                   # ciemne bruzdy jak na ikonie
            d = np.abs((az - a0 + 180) % 360 - 180)
            K = B.mies(K, B.hexc(ZI_C), B.gl(4.5, 2.0, d) * (y > 2.9) * (y < 6.5))
        return K
    kolce = []
    for az, w in ((62, 34), (100, -12), (128, 40), (152, 6), (-62, 34), (-100, -12), (-128, 40), (-152, 6), (180, 30), (0, 62),
                  (42, 58), (-42, 58), (90, 20), (-90, 20)):
        a, b = _elip(C, (S[0] - 0.3, S[1] - 0.3, S[2] - 0.3), az, w), _elip(C, (S[0] + 0.75, S[1] + 0.75, S[2] + 0.75), az, w)
        kolce.append(Cz(m.kapsula(a, b, 0.17, 0.04), KOL))
    maluj = malowane(_polysk(m, skora, (-1.2, 5.9, 1.3), 0.32, 0.55, "B8F59A"), *_rumience(m, gl, 1.5, 4.15, 0.42, 0.26),
                     m.luk(gl, 4.12, 0.9, 0.3, 0.13, "123016"))
    m.b("Glowa", "Glowa", [(gl, maluj)] + kolce, tri=1500, h=0.028, uv=1.45, cien=CIEN, moc=0.35)
    m.oczy(gl, 0.95, 5.0, 0.56, 0.7, "2E8C3A", ZI)

    kwiat = _kwiat(m, (0.25, 6.95, 0.35), -62, 8, 1.05, "FF5C9E", "FFD23D")
    kwiat += [Cz(m.kula((-0.9, 6.75, -0.4), (0.6, 0.72, 0.6)), "FF8CC4"),
              Cz(m.kapsula((0.16, 6.42, 0.22), (0.05, 5.6, 0.1), 0.42), ZI_C, 0.03)]      # szypułka w głowie: kwiat nie odkleja się
    m.b("Kwiat", "Kwiat", kwiat, tri=520, h=0.022, cien="8A1E52", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        ramie = B.suma(m.kapsula((zn * 1.8, 4.1, 0.25), (zn * 2.75, 4.12, 0.25), 0.47),
                       m.kapsula((zn * 2.75, 4.12, 0.25), (zn * 2.75, 5.2, 0.25), 0.47, 0.5), k=0.2 * s)
        m.b("Reka" + st, "Reka" + st, [(ramie, barwa(ZI)), Cz(m.kapsula((zn * 3.05, 4.9, 0.3), (zn * 3.48, 5.02, 0.32), 0.15, 0.04), KOL)],
            tri=260, h=0.022, cien=CIEN, moc=0.35)
        m.b("Noga" + st, "Noga" + st, [(m.kostka((zn * 0.95, 0.37, 0.35), (1.3, 0.74, 1.75), 0.34), "B8552A")], tri=110, cien="5A2008")


# ==================================================================== 2. FENNEC PUP
def fenek(m):
    s = m.sk
    SA, SA_C, KREM, CIEM, TUR, TUR_C, ZL, CIEN = "F5C27A", "E2A25A", "FFF1D8", "6B4430", "21B9C9", "0F7F92", "FFD23D", "8A4A2A"
    tl = m.kula((0, 2.35, -1.0), (3.0, 2.7, 4.2))

    def piers(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(SA), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(1.05, 0.95, np.hypot(x / 1.05, (y - 2.15) / 1.05)) * (z > -0.2))
    chusta = m.plyta((0, 3.38, 0.35), (2.8, 0.75, 2.65), n=2.2, faza=0.34)
    rog = m.obrocony(m.kostka((0, 2.95, 1.55), (1.0, 1.0, 0.45), 0.18), (0, 2.95, 1.55), (-12, 0, 45))
    m.b("Tulow", "Tulow", [(tl, piers)], tri=480, cien=CIEN, moc=0.35)
    m.b("Chusta", "Tulow", [(chusta, barwa(TUR)), Cz(rog, TUR_C, 0.03)], tri=300, h=0.022, cien="0A4A58", moc=0.3)

    def dzwonek(P, N):
        x, y = P[:, 0] / s, P[:, 1] / s - 2.35
        K = np.tile(B.hexc(ZL), (len(P), 1))
        K = B.mies(K, B.hexc("9A6410"), B.gl(0.08, 0.04, np.abs(y + 0.12)))
        return B.mies(K, np.ones(3), B.gl(1.0, 0.7, np.hypot((x + 0.13) / 0.1, (y - 0.12) / 0.09)))
    m.b("Dzwonek", "Tulow", [(m.kula((0, 2.35, 1.82), (0.68, 0.68, 0.68)), dzwonek)], tri=90, h=0.012, cien="7A4A08", moc=0.3, polysk=0.3)

    gl = m.kostka((0, 5.0, 0.85), (4.65, 3.85, 3.9), 1.65)
    pysk = m.kula((0, 4.45, 2.6), (2.0, 1.3, 1.6))
    glp = B.suma(gl, pysk, k=0.2 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(SA), (len(P), 1))
        r = np.minimum(np.hypot((np.abs(x) - 0.55) / 1.0, (y - 4.3) / 0.85), np.hypot(x / 1.0, (y - 3.75) / 0.7))
        return B.mies(K, B.hexc(KREM), B.gl(1.08, 0.92, r) * (z > 1.6))
    m.b("Glowa", "Glowa", [(glp, malowane(mordka, *_rumience(m, glp, 1.75, 4.45, 0.4, 0.26), *m.usmiech(glp, 4.16, 0.66, 0.08, "5A3020")))],
        tri=950, h=0.028, uv=1.45, cien=CIEN, moc=0.35)
    m.b("Nos", "Glowa", [(m.kula((0, 4.76, 3.34), (0.72, 0.5, 0.45)), _polysk(m, barwa("3A2418"), (-0.14, 4.88, 3.54), 0.13, 0.08, "C09080"))],
        tri=80, h=0.012, cien="1A0A04", polysk=0.3)
    m.oczy(gl, 1.07, 5.2, 0.57, 0.7, "8A5A34", SA)

    for zn, st in ((1, "L"), (-1, "P")):
        ws = m.wstega([(zn * 1.5, 6.3, 0.55), (zn * 2.4, 7.55, 0.5), (zn * 3.05, 8.5, 0.45), (zn * 3.55, 9.35, 0.4)],
                      (0.75, 1.3, 0.95, 0.05), (0.36, 0.3, 0.22, 0.05), n=(0, 0, 1))

        def ucho(P, N, ws=ws):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(SA), (len(P), 1))
            K = B.mies(K, B.hexc(SA_C), B.gl(0.72, 0.84, np.abs(u)))
            return B.mies(K, B.hexc("FF9DB0"), B.gl(0.72, 0.6, np.abs(u)) * B.gl(0.06, 0.14, t) * (t < 0.9) * (N[:, 2] > 0.25))
        kepka = m.kula((zn * 1.85, 6.6, 0.82), (0.7, 0.75, 0.36), (0, 0, zn * -36))
        m.b("Ucho" + st, "Ucho" + st, [(ws, ucho), Cz(kepka, KREM, 0.04)], tri=380, h=0.024, cien=CIEN, moc=0.3)
        for para, z in (("Przod", 0.45), ("Tyl", -2.4)):
            noga = m.kapsula((zn * 0.86, 2.0, z), (zn * 0.87, 0.7, z + 0.08), 0.52, 0.48)
            lapa = m.kostka((zn * 0.88, 0.38, z + 0.2), (1.12, 0.76, 1.45), 0.36)

            def skora(P, N):
                K = np.tile(B.hexc(SA), (len(P), 1))
                return B.mies(K, B.hexc(KREM), B.gl(0.95, 0.82, P[:, 1] / s))
            palce = [m.kreska(lapa, [(zn * 0.88 + d, 0.14), (zn * 0.88 + d, 0.44)], 0.045, "8A4A2A", z=z) for d in (-0.18, 0.18)]
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(B.suma(noga, lapa, k=0.2 * s), malowane(skora, *palce))],
                tri=170, h=0.022, cien=CIEN)

    def kita(P, N):
        Q = P / s
        K = np.tile(B.hexc(SA), (len(P), 1))
        g = (Q[:, 1] - 3.45) * 0.7 - (Q[:, 2] + 4.15) * 0.7 + 0.07 * np.sin(np.arctan2(Q[:, 0], Q[:, 1] - 3.4) * 7)
        return B.mies(K, B.hexc(CIEM), B.gl(-0.06, 0.06, g))
    ogon = _lancuch(m, [(0, 2.55, -2.85), (0, 2.9, -3.55), (0, 3.45, -4.2), (0, 4.15, -4.75)], [0.4, 0.82, 0.74, 0.15], k=0.2)
    m.b("Ogon", "Ogon", [(ogon, kita)], tri=300, h=0.026, cien=CIEN, moc=0.3)


# ==================================================================== 3. CAMEL CALF
def wielbladek(m):
    s = m.sk
    KA, KA_C, KREM, KOP, CIEN = "D99150", "B87434", "FFE9C8", "7A4A2E", "6A2E20"
    LOD, LOD_C, LOD_J = "FFA6C4", "FF7FA8", "FFD0E0"
    tl = m.kula((0, 3.0, -0.9), (3.2, 2.9, 5.0))

    def brzuch(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(KA), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(1.05, 0.9, np.hypot(x / 1.2, (y - 1.9) / 1.0)) * (z > -0.9))
    m.b("Tulow", "Tulow", [(tl, brzuch)], tri=460, cien=CIEN, moc=0.35)

    C, S = (0, 4.95, -1.2), (2.8, 2.3, 2.8)
    galka = m.kula(C, S)
    for az in range(0, 360, 60):
        galka = B.suma(galka, m.kula(_elip(C, (2.55, 2.1, 2.55), az, -30), (1.05, 0.9, 1.05)), k=0.15 * s)
    posypka = []
    for i, (az, w) in enumerate(((20, 36), (75, 24), (130, 45), (185, 28), (240, 40), (300, 22), (340, 52), (100, 58), (262, 62), (48, 8),
                                 (315, 4))):
        p = np.array(_elip(C, (2.86, 2.36, 2.86), az, w))
        d = np.array((math.cos(i * 2.2), math.sin(i * 2.2) * 0.8, -math.sin(i * 1.4) * 0.6)) * 0.2
        posypka.append(Cz(m.kapsula(p - d, p + d, 0.085), ("FFE15A", "3FB8FF", "6FD85A", "FFFFFF", "B45CFF")[i % 5]))
    wafel = m.walec((0, 4.22, -1.2), 2.9, 0.75, faza=0.25)

    def kratka(P, N):
        x, y, z = (P / s).T
        a = np.degrees(np.arctan2(x, z + 1.2)) / 22.5
        d = np.minimum(np.abs(((a + y * 1.6) % 1.0) - 0.5), np.abs(((a - y * 1.6) % 1.0) - 0.5))
        return B.mies(np.tile(B.hexc("F2C277"), (len(P), 1)), B.hexc("C8893E"), B.gl(0.1, 0.05, d))
    wisnia = [Cz(m.kula((0, 6.35, -1.1), (0.78, 0.78, 0.78)), _polysk(m, barwa("E8233F"), (-0.18, 6.52, -0.78), 0.14, 0.11)),
              Cz(_lancuch(m, [(0.02, 6.65, -1.1), (0.1, 7.0, -1.12), (0.34, 7.22, -1.15)], [0.08, 0.075, 0.07]), "3E8C2A")]
    m.b("Garb", "Garb", [(wafel, kratka), Cz(galka, _polysk(m, barwa(LOD), (-0.75, 5.6, -0.2), 0.32, 0.22, LOD_J), 0.03)] + posypka + wisnia,
        tri=1100, h=0.026, uv=1.35, cien="8A2A50", moc=0.35)

    szyja = m.kapsula((0, 3.8, 0.8), (0, 5.8, 1.6), 0.76, 0.7)
    m.b("Szyja", "Szyja", [(szyja, barwa(KA))], tri=200, cien=CIEN)

    gl = m.kostka((0, 6.65, 1.75), (3.55, 3.05, 3.2), 1.35)
    pysk = m.kula((0, 5.98, 3.05), (2.5, 1.75, 2.05))
    glp = B.suma(gl, pysk, k=0.12 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(KA), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(1.08, 0.94, np.hypot(x / 1.22, (y - 5.85) / 0.82)) * (z > 2.4))
    nos = [m.plama(glp, zn * 0.45, 6.36, 0.15, 0.1, "5A2E1C", z=2.6) for zn in (1, -1)]
    czupryna = [Cz(m.kula((x, y, z), (r, r, r)), "8A5230", 0.04) for x, y, z, r in
                ((0, 8.28, 1.65, 0.85), (0.52, 8.12, 1.9, 0.72), (-0.52, 8.12, 1.9, 0.72), (0.2, 8.12, 2.35, 0.62), (-0.22, 8.2, 1.15, 0.65))]
    uszy = []
    for zn in (1, -1):
        ucho = m.kula((zn * 1.78, 7.62, 1.45), (1.05, 0.6, 0.6), (0, 0, zn * 30))
        uszy.append(Cz(ucho, malowane(barwa(KA), m.plama(ucho, zn * 1.85, 7.64, 0.3, 0.16, ROZ, z=1.45)), 0.05))
    m.b("Glowa", "Glowa", [(glp, malowane(mordka, *_rumience(m, glp, 1.32, 6.35, 0.34, 0.23, z=1.75), *nos,
                                          *m.usmiech(glp, 5.62, 0.62, 0.075, "5A2E1C", z=2.6)))] + uszy + czupryna,
        tri=1100, h=0.026, uv=1.45, cien=CIEN, moc=0.35)
    m.oczy(gl, 0.86, 7.0, 0.5, 0.6, "8A5A34", KA, z=1.75)

    kw = [Cz(m.kapsula((0.1, 5.42, 3.8), (1.15, 5.74, 4.08), 0.09), "3E9C34")]
    kw += _kwiat(m, (1.22, 5.76, 4.15), -10, 30, 0.66, "FFE04A", "FF7A3A")
    m.b("Kwiatek", "Kwiatek", kw, tri=300, h=0.018, cien="8A5A08", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        for para, z in (("Przod", 0.75), ("Tyl", -2.55)):
            noga = B.suma(m.kapsula((zn * 0.95, 2.6, z), (zn * 0.95, 0.6, z + 0.04), 0.48, 0.44), m.kula((zn * 0.95, 1.55, z + 0.05), (1.04, 0.8, 1.08)),
                          k=0.15 * s)
            kopyto = m.kostka((zn * 0.95, 0.3, z + 0.12), (1.08, 0.6, 1.25), 0.27)

            def noga_kol(P, N):
                return B.mies(np.tile(B.hexc(KA), (len(P), 1)), B.hexc(KA_C), B.gl(0.45, 0.25, np.abs(P[:, 1] / s - 1.5)))
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(noga, noga_kol), Cz(kopyto, KOP, 0.03)], tri=160, h=0.022, cien=CIEN)
    ogon = [(m.kapsula((0, 3.3, -3.25), (0, 2.3, -3.82), 0.26, 0.2), KA), Cz(m.kula((0, 2.12, -3.92), (0.75, 0.85, 0.75)), KOP, 0.05)]
    m.b("Ogon", "Ogon", ogon, tri=130, cien=CIEN)


# ==================================================================== 4. SUN SCARAB
def skarabeusz(m):
    s = m.sk
    NIE, NIE_J, ZL, ZL_C, GRA, GLO, CIEN = "2A9FE0", "8FE0FF", "FFC23D", "D8901A", "34306E", "4A429E", "141A50"
    spod = m.kula((0, 2.75, -0.75), (4.6, 2.6, 5.0))
    szew = _lancuch(m, [(0, 3.9, -3.0), (0, 4.55, -2.0), (0, 4.72, -0.8), (0, 4.5, 0.6)], [0.22, 0.27, 0.27, 0.22])
    m.b("Tulow", "Tulow", [(spod, _polysk(m, barwa(ZL), (-1.7, 2.5, 1.0), 0.4, 0.3, "FFF0B0")), Cz(szew, ZL, 0.04)]
        + [Cz(m.kapsula((zn * 1.3, 2.2, z), (zn * 1.72, 1.55, z), 0.32, 0.3), GRA, 0.04) for zn in (1, -1) for z in (1.1, -0.6, -2.2)],     # biodra: nóżki nie wiszą w powietrzu
        tri=800, h=0.028, cien="8A4A08", moc=0.4, polysk=0.4)

    for zn, st in ((1, "L"), (-1, "P")):
        C, S = (zn * 1.1, 3.35, -0.8), (2.4, 3.1, 4.9)
        pok = B.czesc_wspolna(m.kula(C, S), m.polplaszczyzna((zn * 0.1, 0, 0), (zn, 0, 0)), 0.02)
        kropki = [(_elip(C, S, zn * az, w), r) for az, w, r in ((55, 14, 0.34), (104, 34, 0.34), (142, 10, 0.3))]
        baza = _kropki(barwa(NIE), m, kropki, ZL)

        def kol(P, N, baza=baza, zn=zn, C=C):
            K = baza(P, N)
            x, y, z = (P / s).T
            K = B.mies(K, B.hexc("1C74C0"), B.gl(3.4, 2.4, y))
            u = (x - zn * 1.45) * 0.9 - (z - 0.1) * 0.44 * zn
            v = (x - zn * 1.45) * 0.44 * zn + (z - 0.1) * 0.9
            return B.mies(K, B.hexc(NIE_J), B.gl(1.1, 0.85, np.hypot(u / 0.3, v / 0.95)) * (y > 4.2))
        m.b("Pokrywa" + st, "Pokrywa" + st, [(pok, kol)], tri=420, h=0.028, uv=1.3, cien=CIEN, moc=0.35, polysk=0.35)

    gl = m.kostka((0, 3.15, 1.85), (3.5, 2.9, 2.55), 1.2)
    rozek = _lancuch(m, [(0, 4.2, 2.3), (0, 4.6, 2.55), (0, 5.0, 2.82)], [0.36, 0.3, 0.14])
    twarz = malowane(barwa(GLO), *_rumience(m, gl, 1.3, 2.55, 0.34, 0.22, z=1.85), m.luk(gl, 2.5, 0.72, 0.24, 0.12, "FFE6A0", z=1.85))

    def klejnot(P, N):
        x, y = P[:, 0] / s, P[:, 1] / s - 3.98
        K = np.tile(B.hexc("36E6FF"), (len(P), 1))
        return B.mies(K, B.hexc("D0FFFF"), B.gl(1.0, 0.7, np.hypot((x + 0.1) / 0.1, (y - 0.1) / 0.1)))
    gem = m.obrocony(m.kostka((0, 3.98, 3.02), (0.55, 0.55, 0.34), 0.08), (0, 3.98, 3.02), (0, 0, 45))
    m.b("Glowa", "Glowa", [(gl, twarz), Cz(rozek, ZL, 0.06), Cz(gem, klejnot)], tri=800, h=0.026, uv=1.45, cien=CIEN, moc=0.35)
    m.oczy(gl, 0.84, 3.3, 0.5, 0.61, "E0A020", GLO, z=1.85)

    cz = []
    for zn in (1, -1):
        cz += [(m.kapsula((zn * 0.55, 3.95, 1.9), (zn * 1.1, 5.65, 2.15), 0.13), GRA),
               Cz(m.kula((zn * 1.12, 5.72, 2.16), (0.6, 0.6, 0.6)), _polysk(m, barwa(ZL), (zn * 1.12 - 0.12, 5.85, 2.42), 0.11, 0.09))]
    m.b("Czulki", "Czulki", cz, tri=260, h=0.016, cien="1A143A", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        cz = []
        for z in (1.1, -0.6, -2.2):
            cz += [(m.kapsula((zn * 1.72, 1.5, z), (zn * 2.22, 0.4, z + 0.08), 0.24, 0.24), GRA),
                   Cz(m.kostka((zn * 2.3, 0.26, z + 0.14), (0.74, 0.5, 0.86), 0.23), GRA, 0.04)]
        m.b("Nogi" + st, "Nogi" + st, cz, tri=300, h=0.022, cien="14102E", moc=0.3)

    sl = m.kula((0, 1.25, 4.6), (2.4, 2.4, 2.4))
    platki = [Cz(m.kula((math.sin(a) * 1.3, 1.25 + math.cos(a) * 1.3, 4.6), (0.6, 0.6, 0.55)), "FFB21E", 0.05)
              for a in (math.radians(i * 36) for i in range(10))]

    def buzka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc("FFD838"), (len(P), 1))
        return B.mies(K, B.hexc("FFEE8A"), B.gl(1.1, 0.3, np.hypot(x / 0.95, (y - 1.35) / 0.95)) * (z > 4.9))
    miny = [m.kreska(sl, [(zn * 0.62, 1.38), (zn * 0.42, 1.55), (zn * 0.22, 1.38)], 0.09, "7A3008", z=4.6, zwez=False) for zn in (1, -1)]
    m.b("Slonce", "Slonce", [(sl, malowane(buzka, *miny, m.luk(sl, 1.02, 0.55, 0.2, 0.09, "7A3008", z=4.6),
                                           *_rumience(m, sl, 0.66, 1.08, 0.2, 0.13, z=4.6)))] + platki,
        tri=560, h=0.024, uv=1.4, cien="B05A08", moc=0.35, polysk=0.4)


# ==================================================================== 5. LITTLE SPHINX
def sfinksik(m):
    s = m.sk
    SA, SA_C, KREM, NIE, NIE_C, ZL, ZL_J, TUR, TUR_J, CIEN = ("F2C46B", "D9A24A", "FFF0CF", "2F5FD0", "1E3E96", "FFC52E", "FFE98A",
                                                               "22D3C2", "A8FFF4", "7A3A2A")
    tl = m.kula((0, 1.75, -1.7), (3.3, 2.6, 5.6))
    piers = m.obrocony(m.kula((0, 2.8, 0.4), (2.7, 3.2, 2.35)), (0, 2.8, 0.4), (-15, 0, 0))
    C, S = (0, 1.75, -1.7), (3.3, 2.6, 5.6)
    hier = [(_elip(C, S, zn * az, w), r) for zn in (1, -1) for az, w, r in ((72, 12, 0.24), (98, 24, 0.19), (98, -6, 0.2), (124, 10, 0.18))]
    m.b("Tulow", "Tulow", [(tl, _kropki(barwa(SA), m, hier, TUR, SA_C)), Cz(piers, KREM, 0.25)], tri=460, h=0.028, cien=CIEN, moc=0.35)

    kol = None
    for i, (k, c, dy) in enumerate(((1.0, NIE, 0.0), (0.86, ZL, 0.14), (0.68, TUR, 0.27))):
        d = m.walec((0, 4.0 + dy, 0.85 + dy * 0.3), 3.7 * k, 0.32, (-30, 0, 0), faza=0.14)
        kol = [(d, barwa(c))] if kol is None else kol + [Cz(d, c, 0.01)]
    for a in (-56, -28, 0, 28, 56):
        r = math.radians(a)
        p = (math.sin(r) * 1.72, 3.05 + 0.28 * (1 - math.cos(r)), 0.62 + math.cos(r) * 1.55)
        kol.append(Cz(m.obrocony(m.kostka(p, (0.44, 0.44, 0.3), 0.1), p, (20, a, 45)), ZL if a % 56 else TUR, 0.01))
    m.b("Kolnierz", "Tulow", kol, tri=380, h=0.018, cien="3A2A10", moc=0.3, polysk=0.4)

    gl = m.kostka((0, 6.35, 1.3), (5.0, 4.15, 4.2), 1.75)
    pysk = m.kula((0, 5.2, 3.05), (2.6, 1.55, 1.55))
    glp = B.suma(gl, pysk, k=0.18 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(SA), (len(P), 1))
        r = np.hypot(x / 1.42, (y - 5.1) / 0.85)
        return B.mies(K, B.hexc(KREM), B.gl(1.08, 0.92, r) * (z > 2.4))
    rzesy = [m.kreska(glp, [(zn * 1.55, 6.82), (zn * 1.92, 6.9), (zn * 2.15, 7.1)], 0.13, "2A1408") for zn in (1, -1)]
    m.b("Glowa", "Glowa", [(glp, malowane(mordka, *_rumience(m, glp, 1.92, 5.35, 0.42, 0.27), *rzesy, *m.usmiech(glp, 5.12, 0.72, 0.085, "6B3A2A")))],
        tri=800, h=0.028, uv=1.45, cien=CIEN, moc=0.35)
    m.b("Nos", "Glowa", [(m.kula((0, 5.6, 3.72), (0.7, 0.46, 0.4)), _polysk(m, barwa("E26A86"), (-0.14, 5.7, 3.9), 0.12, 0.08))],
        tri=70, h=0.012, cien="7A2038")
    m.oczy(gl, 1.13, 6.22, 0.62, 0.74, "1FB8D4", SA, z=1.3)

    # nemes: kaptur, opaska z klejnotem, opadające pasy, uszy, kolczyki i aureola — jedna kość
    kaptur = m.kula((0, 7.78, 1.1), (5.5, 3.55, 4.55))
    kaptur = B.czesc_wspolna(kaptur, B.suma(m.polplaszczyzna((0, 7.12, 0), (0, 1, 0)), m.polplaszczyzna((0, 0, 2.0), (0, 0, -1))), 0.05)
    # tył chusty: skorupa wokół głowy do karku, żeby z tyłu nie było gołej sierści
    tyl = B.czesc_wspolna(B.grubiej(gl, 0.2 * s), m.polplaszczyzna((0, 0, 1.0), (0, 0, -1)), 0.05)
    tyl = B.czesc_wspolna(tyl, m.polplaszczyzna((0, 4.62, 0), (0, 1, 0)), 0.08)

    def pasy(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(NIE), (len(P), 1))
        a = (np.degrees(np.arctan2(x, np.maximum(y - 6.0, 1.2))) / 22.0) % 1.0 - 0.5        # wachlarz na czubku, niżej (z tyłu) proste zakładki
        K = B.mies(K, B.hexc(ZL), B.gl(0.17, 0.11, np.abs(a)) * (np.abs(x) > 0.3))
        K = B.mies(K, B.hexc(ZL), B.gl(4.98, 4.88, y))
        return B.mies(K, B.hexc(ZL), B.gl(7.55, 7.45, y) * (z > 2.0))
    nem = [(kaptur, pasy), Cz(tyl, pasy, 0.12)]
    for zn in (1, -1):
        pas = m.wstega([(zn * 2.35, 7.75, 1.0), (zn * 2.72, 6.1, 1.0), (zn * 2.92, 4.7, 1.0), (zn * 3.02, 3.35, 1.05)],
                       (0.45, 0.72, 0.8, 0.82), (0.55, 0.75, 0.66, 0.5), n=(0, 0, 1))

        def paski(P, N):
            y = P[:, 1] / s
            K = np.tile(B.hexc(NIE), (len(P), 1))
            a = ((y - 3.35) / 0.86) % 1.0 - 0.5
            K = B.mies(K, B.hexc(ZL), B.gl(0.23, 0.17, np.abs(a)) * (y < 6.9))
            return B.mies(K, B.hexc(ZL), B.gl(3.75, 3.6, y))
        ucho = m.wstega([(zn * 1.62, 8.55, 1.05), (zn * 2.02, 9.35, 1.05), (zn * 2.42, 10.15, 1.0)], (0.85, 0.66, 0.05), (0.42, 0.34, 0.06), n=(0, 0, 1))

        def ucho_kol(P, N, ws=ucho):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(SA), (len(P), 1))
            return B.mies(K, B.hexc("FF9DB0"), B.gl(0.66, 0.52, np.abs(u)) * (t < 0.82) * (N[:, 2] > 0.25))
        nem += [Cz(pas, paski, 0.02), Cz(ucho, ucho_kol, 0.04),
                Cz(m.kula((zn * 3.02, 2.82, 1.15), (0.58, 0.62, 0.58)), _polysk(m, barwa(TUR), (zn * 3.02 - 0.12, 2.95, 1.42), 0.11, 0.09))]

    def klej(P, N):
        x, y = P[:, 0] / s, P[:, 1] / s - 7.4
        K = np.tile(B.hexc(TUR), (len(P), 1))
        K = B.mies(K, B.hexc(ZL), B.gl(0.34, 0.4, np.abs(x) + np.abs(y)))
        return B.mies(K, B.hexc(TUR_J), B.gl(1.0, 0.7, np.hypot((x + 0.1) / 0.1, (y - 0.12) / 0.1)))
    nem.append(Cz(m.obrocony(m.kostka((0, 7.4, 3.3), (0.82, 0.82, 0.42), 0.12), (0, 7.4, 3.3), (0, 0, 45)), klej, 0.01))
    nem.append(Cz(m.torus((0, 7.55, -1.35), 3.4, 0.27, (90, 0, 0)), "FFD84A", 0.02))
    for i in range(12):
        a = math.radians(i * 30 + 15)
        dl = 1.0 if i % 2 else 0.65
        p0 = (math.sin(a) * 3.5, 7.55 + math.cos(a) * 3.5, -1.35)
        p1 = (math.sin(a) * (3.75 + dl), 7.55 + math.cos(a) * (3.75 + dl), -1.35)
        nem.append(Cz(m.kapsula(p0, p1, 0.2, 0.09), "FFC83D", 0.02))
    m.b("Nemes", "Nemes", nem, tri=1300, h=0.03, uv=1.45, cien="1A2460", moc=0.35)

    cz = []
    for zn in (1, -1):
        bx, by, bz = zn * 1.35, 3.1, -1.6
        cz.append(Cz(m.kula((bx - zn * 0.15, by - 0.1, bz + 0.1), (1.2, 1.2, 1.25)), ZL))
        for i, (c, dl, kat) in enumerate(((ZL, 4.0, 68), (ZL, 3.6, 50), (TUR, 3.1, 33), (TUR, 2.6, 17), (NIE, 2.1, 3))):
            a = math.radians(kat)
            d = np.array((zn * math.sin(a), math.cos(a), -0.75))
            p = np.array((bx, by, bz - 0.12 * i))
            ws = m.wstega([p, p + d * dl * 0.55, p + d * dl], (0.3, 0.52, 0.16), (0.18, 0.17, 0.09), n=(0, 0, 1))

            def pioro(P, N, ws=ws, c=c, jasne=i < 3):
                t, u, _v = ws.param(P)
                K = np.tile(B.hexc(c), (len(P), 1))
                K = B.mies(K, B.hexc(ZL_J if c == ZL else TUR_J), B.gl(0.2, 0.08, np.abs(u)) * (t < 0.8))
                return B.mies(K, B.hexc("8FF6FF"), B.gl(0.78, 0.86, t)) if jasne else K
            cz.append(Cz(ws, pioro))
    m.b("Skrzydla", "Skrzydla", cz, tri=700, h=0.024, uv=1.2, cien="6A4A10", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        noga = m.kapsula((zn * 0.95, 0.68, 0.55), (zn * 0.95, 0.58, 2.55), 0.62, 0.55)
        lapa = m.kostka((zn * 0.95, 0.52, 2.85), (1.42, 1.02, 1.3), 0.48)

        def przednia(P, N):
            x, y, z = (P / s).T
            K = np.tile(B.hexc(SA), (len(P), 1))
            K = B.mies(K, B.hexc(KREM), B.gl(2.4, 2.55, z))
            return B.mies(K, B.hexc(ZL), B.gl(0.27, 0.2, np.abs(z - 1.95)))
        palce = [m.kreska(lapa, [(zn * 0.95 + d, 0.2), (zn * 0.95 + d, 0.58)], 0.05, "9A5A30", z=2.85) for d in (-0.22, 0.22)]
        m.b("LapaPrzod" + st, "LapaPrzod" + st, [(B.suma(noga, lapa, k=0.15 * s), malowane(przednia, *palce))], tri=200, h=0.024, cien=CIEN)
        udo = m.kula((zn * 1.3, 1.05, -2.75), (1.75, 1.75, 2.7))
        m.b("LapaTyl" + st, "LapaTyl" + st, [(udo, barwa(SA))], tri=150, cien=CIEN)
        golen = m.kapsula((zn * 1.5, 0.48, -3.35), (zn * 1.53, 0.46, -1.75), 0.45)
        stopa = m.kostka((zn * 1.55, 0.43, -1.45), (1.25, 0.86, 1.3), 0.4)

        def tylna(P, N):
            z = P[:, 2] / s
            return B.mies(np.tile(B.hexc(SA), (len(P), 1)), B.hexc(KREM), B.gl(-1.95, -1.8, z))
        m.b("StopaTyl" + st, "StopaTyl" + st, [(B.suma(golen, stopa, k=0.15 * s), tylna)], tri=150, h=0.024, cien=CIEN)

    m.b("Ogon", "Ogon", [(m.kapsula((0.2, 0.55, -3.95), (1.1, 0.5, -5.2), 0.37, 0.35), SA)], tri=110, h=0.024, cien=CIEN)

    def koniec(P, N):
        Q = P / s
        K = np.tile(B.hexc(SA), (len(P), 1))
        return B.mies(K, B.hexc(ZL), B.gl(0.25, 0.18, np.abs((Q - (2.0, 0.5, -5.72)) @ np.array((0.87, 0.0, -0.49)))))
    m.b("OgonKoniec", "OgonKoniec", [(_lancuch(m, [(1.1, 0.5, -5.2), (2.2, 0.52, -5.82)], [0.35, 0.35]), koniec),
                                     Cz(m.kula((2.58, 0.56, -5.98), (1.05, 1.0, 1.05)), KREM, 0.05)], tri=170, h=0.024, cien=CIEN)


PETY = {"kaktusik": kaktusik, "fenek": fenek, "wielbladek": wielbladek, "skarabeusz": skarabeusz, "sfinksik": sfinksik}
PLANSZA = "pustynia_makieta.jpg"
NAZWY = {"kaktusik": "Cactuskin", "fenek": "Fennec Pup", "wielbladek": "Camel Calf", "skarabeusz": "Sun Scarab", "sfinksik": "Little Sphinx"}
KLATKI = {"kaktusik": ("psota", 34), "fenek": ("psota", 30), "wielbladek": ("psota", 36), "skarabeusz": ("popis", 42), "sfinksik": ("popis", 56)}
ODL = {"fenek": 6.0, "wielbladek": 6.4, "skarabeusz": 6.4, "sfinksik": 7.0}
ODL_GORA = {"sfinksik": 0.3}
