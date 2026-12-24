# -*- coding: utf-8 -*-
"""PETY V3, kraina Dżungli: tylko wygląd. Kości, klipy i skala: pety_dzungli_candy.py (przez pety_v3_wspolne).

Liczby to jednostki robocze z pety_dzungli_candy.py (te same miejsca kości), wzór wyglądu: ikony PetyIkony2D.
Status: propozycja.
"""
import math

import numpy as np

from swiat.postacie.pety_v3_wspolne import B, BIEL, Cz, MRUG, POLYSK_OKA, PP, ROZ, TUSZ, barwa, malowane


def _rumience(m, f, x, y, rx=0.42, ry=0.27, z=0.0):
    return [m.plama(f, zn * x, y, rx, ry, ROZ, z=z, miekko=0.35, moc=0.95) for zn in (1, -1)]


def _lancuch(m, pkt, r, k=0.1):
    return B.suma(*[m.kapsula(a, b, ra, rb) for a, b, ra, rb in zip(pkt[:-1], pkt[1:], r[:-1], r[1:])], k=k * m.sk)


def _szybka(m, c, s, n, rot):
    """Płaska bryła o owalno-kwadratowym obrysie widzianym z przodu (szkła okularów)."""
    pl = m.plyta((0, 0, 0), (s[0], s[2], s[1]), n=n, faza=s[2] * 0.4)
    c, R = m.v(c), B.obr(*rot) @ B.obr(90, 0, 0)
    r = float(np.abs(m.v(s)).max())
    return B.Pole(lambda P: pl((P - c) @ R), c - r, c + r)


def _platek(m, pkt, w, h, kolor, jasny, n):
    ws = m.wstega(pkt, w, h, n=n)

    def kol(P, N):
        t, u, _v = ws.param(P)
        K = np.tile(B.hexc(kolor), (len(P), 1))
        return B.mies(K, B.hexc(jasny), B.gl(0.2, 0.06, np.abs(u)) * (t < 0.86))
    return Cz(ws, kol)


def _odchylony(m, p, az, t, dl, szer, grub, kolor, jasny):
    """Liść / pióro od nasady p: w górę, odchylony o t stopni w stronę azymutu az, koniec lekko opada."""
    az, t = math.radians(az), math.radians(t)
    p = np.array(p, float)
    d = np.array((math.sin(az) * math.sin(t), math.cos(t), math.cos(az) * math.sin(t)))
    g = np.array((math.sin(az) * math.cos(t), -math.sin(t), math.cos(az) * math.cos(t)))     # na zewnątrz
    pkt = [p, p + d * dl * 0.45, p + d * dl * 0.8 + g * 0.08 * dl, p + d * dl + g * 0.18 * dl]
    return _platek(m, pkt, (szer * 0.3, szer * 0.5, szer * 0.3, 0.02), (grub * 0.55, grub * 0.5, grub * 0.35, 0.04), kolor, jasny, n=tuple(g))


def _kwiat(m, c, rx, ry, r, kolor, srodek):
    """Kwiatek przodem w stronę (rx, ry): pięć płatków i środek."""
    M = B.obr(rx, ry, 0)
    c = np.array(c, float)
    cz = []
    for i in range(5):
        a = 2 * math.pi * i / 5
        p = c + M @ np.array((math.sin(a) * r * 0.54, math.cos(a) * r * 0.54, 0.0))
        cz.append(Cz(B.elipsoida(m.v(p), m.v(r * 0.42, r * 0.42, r * 0.2), M), kolor, 0.01))
    cz.append(Cz(B.elipsoida(m.v(c + M @ np.array((0, 0, r * 0.14))), m.v(r * 0.27, r * 0.27, r * 0.2), M), srodek))
    return cz


def _oko(m, f, x, y, rx, ry, teczowka, skora, kosc, strona, zrenica=0.0, powieka=True, cofnij=MRUG, z=0.0):
    p = m.v(x, y, z)
    o, _ = PP.oko(f, p, (0, 0, 1), rx * m.sk, ry * m.sk, kosc=kosc, teczowka=teczowka, strona=strona, tri=150, zrenica=zrenica)
    o.szorstkosc = POLYSK_OKA
    m.br.append(o)
    if powieka:
        m.br.append(PP.powieka(f, p, (0, 0, 1), rx * m.sk * 1.06, ry * m.sk * 1.06, skora, (0, 0, cofnij * m.sk), strona, TUSZ, tri=90))


# ==================================================================== 1. PINEAPPLET
def ananasik(m):
    s = m.sk
    ZO, ZO_J, PO, CIEN = "E8900C", "FFC01E", "F89A1E", "8A4A20"
    cialo = B.suma(m.kula((0, 3.7, 0), (5.1, 5.9, 4.6)), m.kostka((0, 3.5, 0), (4.6, 4.6, 4.0), 1.6), k=0.3 * s)

    def krata(P, N):
        x, y, z = (P / s).T
        a = np.arctan2(x, z) * 2.45
        u, v = (a + y) / 0.95, (a - y) / 0.95
        du, dv = np.abs(u - np.round(u)), np.abs(v - np.round(v))
        pole = np.minimum(du, dv)
        K = np.tile(B.hexc(ZO_J), (len(P), 1))
        K = B.mies(K, B.hexc("FFD84A"), B.gl(0.3, 0.5, pole))
        K = B.mies(K, B.hexc(ZO), B.gl(0.12, 0.05, pole))
        gladko = B.gl(1.1, 0.9, np.hypot(x / 2.0, (y - 3.3) / 1.55)) * (z > 0.8)         # pod buzią gładko
        return B.mies(K, B.hexc(ZO_J), gladko)

    def buzia(P, N, K):
        x, y, z = (P / s).T
        u, v = x / 0.62, (y - 3.18) / 0.66
        usta = B.gl(1.05, 0.95, np.hypot(u, v)) * B.gl(0.06, -0.04, v) * (z > 1.2)
        K = B.mies(K, B.hexc("6A1E18"), usta)
        jezyk = B.gl(1.05, 0.9, np.hypot(x / 0.38, (y - 2.68) / 0.24)) * (usta > 0.5)
        return B.mies(K, B.hexc("FF7C93"), jezyk)
    m.b("Tulow", "Tulow", [(cialo, malowane(krata, *_rumience(m, cialo, 1.62, 3.05, 0.46, 0.3), buzia))], tri=1250, h=0.03, uv=1.5,
        cien=CIEN, moc=0.35)
    _oko(m, cialo, 1.02, 4.25, 0.56, 0.68, "8A5A34", ZO_J, "Tulow", "L")
    _oko(m, cialo, -1.02, 4.25, 0.56, 0.68, "8A5A34", ZO_J, "Tulow", "P")

    okul = []
    for zn in (1, -1):
        c = (zn * 1.12, 4.24, 2.56)
        ramka = _szybka(m, c, (2.0, 1.66, 0.34), 2.6, (0, zn * 9, zn * -4))
        szklo = _szybka(m, (c[0], c[1] - 0.02, c[2] + 0.13), (1.64, 1.3, 0.3), 2.6, (0, zn * 9, zn * -4))

        def ciemne(P, N, cx=c[0]):
            x, y = P[:, 0] / s - cx, P[:, 1] / s - 4.24
            K = B.mies(np.tile(B.hexc("3A2A52"), (len(P), 1)), B.hexc("6A52A0"), B.gl(-0.1, -0.6, y))
            K = B.mies(K, B.hexc("D8CCFF"), B.gl(1.0, 0.75, np.hypot((x + 0.3 + (y - 0.3) * 0.5) / 0.13, (y - 0.22) / 0.34)))
            return B.mies(K, np.ones(3), B.gl(1.0, 0.75, np.hypot((x - 0.28) / 0.13, (y - 0.3) / 0.11)))
        okul += [(ramka, "5E3418"), Cz(szklo, ciemne)]
        okul.append(Cz(m.kapsula((zn * 2.0, 4.45, 2.45), (zn * 2.55, 4.45, 0.4), 0.15), "5E3418", 0.02))
    okul.append(Cz(m.kapsula((-0.25, 4.5, 2.72), (0.25, 4.5, 2.72), 0.15), "5E3418", 0.02))
    m.b("Okulary", "Okulary", okul, tri=520, h=0.018, uv=1.3, cien="2A1A20", polysk=0.22)

    liscie = []
    for ile, przes, t, dl, szer, kol, jas in ((7, 0, 54, 2.6, 1.15, "3C9A2C", "7CCB45"), (5, 20, 30, 3.0, 1.15, "55B836", "A6E86B"),
                                              (3, 50, 9, 3.4, 1.05, "6FCB42", "BDF27E")):
        liscie += [_odchylony(m, (0, 6.3, 0), i * 360 / ile + przes, t, dl, szer, 0.45, kol, jas) for i in range(ile)]
    m.b("Korona", "Korona", liscie, tri=800, h=0.025, cien="1E4A24", moc=0.35)

    R = B.obr(8, 0, 34)
    c = np.array((-2.85, 7.6, 1.0))
    os_ = R[:, 1]
    kopula = B.czesc_wspolna(B.elipsoida(m.v(c - os_ * 0.3), m.v(1.75, 1.15, 1.75), R), m.polplaszczyzna(c - os_ * 0.3, os_), 0.03)

    def paski(P, N):
        q = (P / s - c) @ R
        a = (np.arctan2(q[:, 0], q[:, 2]) / (2 * np.pi) * 8) % 2
        return np.where((a < 1)[:, None], B.hexc("FF3D80"), B.hexc("FF96C8"))
    patyk = [(m.kapsula((-1.55, 5.55, 0.78), (-3.05, 8.0, 1.05), 0.14), "B5763A"), Cz(kopula, paski),
             Cz(m.kula((-3.27, 8.33, 1.1), (0.45, 0.55, 0.45)), "FFD23D")]
    m.b("Parasolka", "Parasolka", patyk, tri=360, h=0.02, cien="6A1E40", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        reka = [(m.kapsula((zn * 2.3, 3.55, 0.35), (zn * 3.1, 2.35, 0.68), 0.52, 0.48), PO), Cz(m.kula((zn * 3.18, 2.2, 0.72), (1.02, 1.02, 1.02)), PO, 0.05)]
        if st == "L":                                              # sok w łapce
            reka += [Cz(m.walec((3.35, 2.75, 1.45), 1.4, 1.65, faza=0.15), "FF9A2E"), Cz(m.walec((3.35, 3.6, 1.45), 1.56, 0.46, faza=0.1), "DDF3FF"),
                     Cz(m.walec((3.35, 3.88, 1.45), 1.64, 0.22, faza=0.06), BIEL), Cz(m.kapsula((3.45, 3.9, 1.45), (3.72, 5.5, 1.45), 0.14), "3CB84A"),
                     Cz(m.kapsula((3.72, 5.5, 1.45), (4.3, 5.8, 1.45), 0.14), "3CB84A", 0.03)]
        m.b("Reka" + st, "Reka" + st, reka, tri=420 if st == "L" else 180, h=0.022, cien=CIEN, moc=0.35)
        noga = [(m.kostka((zn * 1.05, 0.72, 0.15), (1.35, 1.5, 1.5), 0.55), PO), Cz(m.kostka((zn * 1.07, 0.38, 0.38), (1.4, 0.7, 1.65), 0.32), "DB7412", 0.05)]
        m.b("Noga" + st, "Noga" + st, noga, tri=170, cien=CIEN)


# ==================================================================== 2. LAZY SLOTH
def leniwczyk(m):
    s = m.sk
    BR, BR_C, KREM, PLA, CIEN = "99663F", "6B4227", "F6D9AE", "5A3622", "4A2A30"
    NI, NI_C, BLE, ZL = "2F64D8", "20469E", "C6E8FF", "FFC83A"
    tl = m.kula((0, 2.4, -0.1), (4.8, 4.6, 4.2))
    ogonek = m.kula((0, 0.8, -2.1), (1.0, 0.9, 0.9))
    m.b("Tulow", "Tulow", [(tl, barwa(BR)), Cz(ogonek, BR_C, 0.05)], tri=480, cien=CIEN)

    gl = m.kostka((0, 5.35, 0.3), (4.9, 4.1, 4.1), 1.6)

    def pysk(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(BR), (len(P), 1))
        r = np.minimum(np.hypot((np.abs(x) - 0.85) / 1.25, (y - 5.2) / 1.25), np.hypot(x / 1.6, (y - 4.5) / 1.1))
        K = B.mies(K, B.hexc(KREM), B.gl(1.04, 0.96, r) * (z > 0.9))
        ax, ay = np.abs(x) - 1.15, y - 5.15
        u, v = ax * 0.95 - ay * 0.31, ax * 0.31 + ay * 0.95                                # skośne plamy oczu
        return B.mies(K, B.hexc(PLA), B.gl(1.08, 0.96, np.hypot(u / 0.95, v / 0.68)) * (z > 0.9))
    m.b("Glowa", "Glowa", [(gl, malowane(pysk, *_rumience(m, gl, 1.62, 4.22, 0.38, 0.24), m.luk(gl, 4.3, 1.05, 0.3, 0.13, "3A1E10")))],
        tri=900, h=0.028, uv=1.45, cien=CIEN, moc=0.35)
    nos = m.kula((0, 4.74, 2.36), (1.0, 0.66, 0.55))
    m.b("Nos", "Glowa", [(nos, malowane(barwa("3A2014"), m.plama(nos, -0.2, 4.9, 0.14, 0.08, "B89070", z=2.2)))], tri=90, h=0.014,
        bez_cienia=True)
    for zn, st in ((1, "L"), (-1, "P")):                            # śpi: powieki w spoczynku ZAMKNIĘTE, klip cofa je w głowę
        _oko(m, gl, zn * 1.05, 5.2, 0.5, 0.58, "8A5A34", PLA, "Glowa", st, cofnij=0.0)

    kopula = B.czesc_wspolna(m.kula((0, 6.85, 0.1), (4.85, 3.7, 4.45)), m.polplaszczyzna((0, 6.45, 0), (0, 1, 0)), 0.03)
    ogon1 = _lancuch(m, [(0.2, 7.8, -0.1), (0.95, 8.2, -0.1), (1.75, 8.42, -0.1), (2.15, 8.3, -0.1)], [1.55, 1.3, 1.05, 0.9])

    def romby(P, N):
        x, y, z = (P / s).T
        a = np.arctan2(x, z) * 2.3
        u, v = (a + y * 1.0) / 1.25, (a - y * 1.0) / 1.25
        r = np.maximum(np.abs(u - np.floor(u) - 0.5), np.abs(v - np.floor(v) - 0.5))
        K = np.tile(B.hexc(NI), (len(P), 1))
        return B.mies(K, B.hexc(ZL), B.gl(0.17, 0.12, r) * ((np.floor(u) + np.floor(v)) % 2 == 0))
    rant = m.plyta((0, 6.5, 0.15), (5.3, 1.1, 4.8), n=2.5, faza=0.52)
    m.b("Czapka", "Czapka", [(kopula, romby), Cz(rant, B.cien_dolu(barwa(BLE), "7A9AD0", 0.5), 0.01), Cz(ogon1, romby, 0.04)], tri=780,
        h=0.032, uv=1.2, cien="16307A", moc=0.4)
    ogon2 = _lancuch(m, [(2.05, 8.35, -0.1), (2.5, 8.0, -0.1), (2.95, 7.4, -0.1), (3.2, 6.7, -0.1)], [0.92, 0.78, 0.62, 0.5])
    m.b("Pompon", "Pompon", [(ogon2, NI_C), Cz(m.kula((3.25, 6.1, -0.1), (1.45, 1.45, 1.45)), "EEF9FF")], tri=280, h=0.022, cien="16307A", moc=0.35)

    pod = m.obrocony(m.kostka((0, 2.45, 2.35), (3.7, 2.9, 1.5), 0.62), (0, 2.45, 2.35), (-6, 0, 5))
    rogi = [m.obrocony(m.kapsula((a * 1.2, 2.45 + b * 0.85, 2.35), (a * 2.25, 2.45 + b * 1.7, 2.3), 0.56, 0.2), (0, 2.45, 2.35), (-6, 0, 5))
            for a in (1, -1) for b in (1, -1)]
    fald = m.plama(pod, 0.1, 2.5, 1.0, 0.1, "C4D0F0", z=2.0, obrot=12, miekko=0.6, moc=0.8)
    m.b("Poduszka", "Poduszka", [(pod, malowane(barwa("F4F6FF"), fald))] + [Cz(r, "E2E9FC", 0.12) for r in rogi], tri=520, h=0.026,
        cien="5A6AA0", moc=0.35)

    for zn, st in ((1, "L"), (-1, "P")):
        reka = m.kapsula((zn * 2.12, 3.62, 0.3), (zn * 2.0, 2.55, 2.15), 0.68, 0.62)
        lapa = m.kostka((zn * 1.78, 2.36, 2.55), (1.25, 1.15, 1.55), 0.52, (0, zn * -38, 0))
        cz = [(reka, BR), Cz(lapa, BR_C, 0.1)]
        cz += [Cz(m.kapsula((zn * 1.55, 2.35 + i * 0.36, 3.0), (zn * 0.82, 2.33 + i * 0.4, 3.18), 0.17, 0.1), "FFF0CF") for i in (-1, 0, 1)]
        m.b("Reka" + st, "Reka" + st, cz, tri=300, h=0.022, cien=CIEN)
        noga = m.kostka((zn * 1.45, 0.82, 1.25), (1.75, 1.6, 2.7), 0.7, (0, zn * 14, 0))
        stopa = m.kula((zn * 1.72, 0.85, 2.5), (1.45, 1.45, 0.95))
        cz = [(noga, BR), Cz(stopa, BR_C, 0.08)]
        cz += [Cz(m.kapsula((zn * 1.72 + i * 0.4, 1.0, 2.82), (zn * 1.72 + i * 0.42, 1.45, 2.95), 0.17, 0.1), "FFF0CF") for i in (-1, 0, 1)]
        m.b("Noga" + st, "Noga" + st, cz, tri=260, h=0.024, cien=CIEN)


# ==================================================================== 3. TOUCANET
def tukanik(m):
    s = m.sk
    GR, GR_C, LIM, KREM, CIEN = "2E3358", "1B1F3C", "B4E436", "FFEFAE", "0E1024"
    NB, POM, CZE, KH, KH_C, OL = "2E74E0", "FF8A1A", "E8321F", "D8B472", "AD8443", "74862E"
    tl = m.kula((0, 3.05, -0.1), (4.0, 4.5, 3.7))

    def piers(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(GR), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(1.04, 0.96, np.hypot(x / 1.4, (y - 3.85) / 1.55)) * (z > 0.6))
    m.b("Tulow", "Tulow", [(tl, piers)], tri=450, cien=CIEN, moc=0.35)

    gl = m.kostka((0, 6.15, 0.1), (4.3, 3.8, 3.9), 1.55)

    def maska(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(GR), (len(P), 1))
        K = B.mies(K, B.hexc(LIM), B.gl(1.05, 0.95, np.hypot((np.abs(x) - 1.3) / 1.02, (y - 6.3) / 1.18)) * (z > 0.3))
        return B.mies(K, B.hexc(KREM), B.gl(1.04, 0.96, np.hypot(x / 1.45, (y - 4.75) / 0.95)) * (z > 0.6))
    m.b("Glowa", "Glowa", [(gl, malowane(maska, *_rumience(m, gl, 1.82, 5.4, 0.28, 0.2))), Cz(m.kula((0, 7.35, -0.15), (3.0, 1.5, 2.8)), GR)], tri=750, h=0.028, uv=1.4, cien=CIEN, moc=0.35)
    m.oczy(gl, 1.34, 6.42, 0.68, 0.8, "5E7A1E", LIM)

    dziob = _lancuch(m, [(0, 5.66, 2.05), (0, 5.75, 3.35), (0, 5.66, 4.45), (0, 5.3, 5.12), (0, 4.82, 5.55)], [1.02, 0.98, 0.86, 0.68, 0.24], k=0.2)
    dziob = B.czesc_wspolna(dziob, B.suma(m.polplaszczyzna((0, 5.08, 0), (0, 1, 0)), m.polplaszczyzna((0, 0, 4.9), (0, 0, 1))), 0.03)

    def pasy(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(POM), (len(P), 1))
        K = B.mies(K, B.hexc("FFB23A"), B.gl(5.9, 6.6, y))
        g = z - (y - 5.6) * 0.3
        K = B.mies(K, B.hexc("6CC83A"), B.gl(3.85, 4.05, g))
        K = B.mies(K, B.hexc(CZE), B.gl(4.65, 4.85, g))
        K = B.mies(K, B.hexc("3A1A20"), B.gl(5.08, 4.98, y) * (z < 4.6))                     # linia paszczy
        return B.mies(K, B.hexc("FFD590"), B.gl(1.0, 0.7, np.hypot((x + 0.42) / 0.3, (z - 3.2) / 0.85)) * (y > 6.0))
    m.b("Dziob", "Dziob", [(dziob, pasy)], tri=560, h=0.028, uv=1.3, cien="7A2A10", moc=0.3)
    dol = m.kula((0, 4.66, 3.25), (1.55, 0.82, 3.2), (4, 0, 0))
    jezyk = m.kula((0, 4.93, 3.3), (0.8, 0.4, 2.2), (4, 0, 0))
    m.b("DziobDol", "DziobDol", [(dol, "E2551A"), Cz(jezyk, "C22B3C")], tri=200, h=0.02, cien="6A1E10", moc=0.3)

    PIV = (0, 7.8, -0.25)

    def ob(pole):
        return m.obrocony(pole, PIV, (-11, 0, 0))
    kopula = B.czesc_wspolna(m.kula((0, 7.9, -0.25), (4.3, 3.3, 4.15)), m.polplaszczyzna((0, 7.75, 0), (0, 1, 0)), 0.03)
    rondo = m.plyta((0, 7.76, -0.2), (5.7, 0.62, 5.7), n=2.0, faza=0.28)
    obr = B.obr(-11, 0, 0)

    def helm(P, N):
        x, y, z = ((P - m.v(PIV)) @ obr + m.v(PIV)).T / s
        K = np.tile(B.hexc(KH), (len(P), 1))
        a = (np.arctan2(x, z + 0.25) / (np.pi / 2)) % 1.0 - 0.5
        K = B.mies(K, B.hexc(KH_C), B.gl(0.05, 0.025, np.abs(a)))
        return B.mies(K, B.hexc(OL), B.gl(7.98, 8.05, y) * B.gl(8.65, 8.58, y))
    m.b("Kapelusz", "Kapelusz", [(ob(kopula), helm), Cz(ob(rondo), B.cien_dolu(barwa(KH), KH_C, 0.7), 0.01),
                                 Cz(ob(m.kula((0, 9.52, -0.3), (0.72, 0.5, 0.72))), KH_C, 0.03),
                                 Cz(ob(m.kula((0, 7.2, -0.1), (2.9, 1.9, 2.6))), GR, 0.03)],      # czuprynka w głowie: w skoku nie ma szpary
          tri=680, h=0.03, cien="6A4A20", moc=0.4)

    for zn, st in ((1, "L"), (-1, "P")):
        skrz = m.wstega([(zn * 1.86, 4.3, -0.1), (zn * 2.2, 3.6, -0.15), (zn * 2.35, 2.6, -0.25), (zn * 2.35, 1.95, -0.35)],
                        (0.55, 1.25, 1.0, 0.15), (0.34, 0.55, 0.4, 0.1), n=(zn, 0.15, 0))
        cz = [(skrz, GR_C)]
        for z, d in ((0.55, 0.25), (-0.2, -0.1), (-0.95, 0.15)):
            lot = m.wstega([(zn * 2.35, 2.75, z), (zn * 2.55, 2.0, z - 0.1), (zn * 2.55, 1.25 + d, z - 0.25)], (0.36, 0.42, 0.04),
                           (0.24, 0.2, 0.05), n=(zn, 0, 0))
            cz.append(Cz(lot, NB if z == -0.2 else "2458B8", 0.02))
        if st == "L":                                              # dłoń na lasce
            cz.append(Cz(m.kapsula((2.1, 3.9, 0.2), (2.87, 3.5, 1.23), 0.48, 0.45), GR_C, 0.1))
        m.b("Skrzydlo" + st, "Skrzydlo" + st, cz, tri=300 if st == "L" else 260, h=0.026, cien=CIEN, moc=0.3)
        noga = [(m.kapsula((zn * 0.95, 1.3, 0.1), (zn * 0.95, 0.35, 0.2), 0.27), "4FA6F2")]
        noga += [Cz(m.kapsula((zn * 0.95, 0.27, 0.3), (zn * 0.95 + i * 0.5, 0.22, 1.2), 0.25, 0.2), "4FA6F2" if not i else "3A8ADB", 0.04)
                 for i in (-1, 0, 1)]
        m.b("Noga" + st, "Noga" + st, noga, tri=190, h=0.022, cien="1E3A78", moc=0.3)

    piora = [(m.kula((0, 1.75, -1.7), (1.8, 0.95, 1.6), (-14, 0, 0)), GR_C)]
    for az, koniec in ((-22, 3.6), (0, 4.0), (22, 3.6)):
        a = math.radians(180 + az)
        w = m.wstega([(math.sin(a) * 1.3, 1.8, math.cos(a) * 1.3), (math.sin(a) * 2.6, 1.3, math.cos(a) * 2.7),
                      (math.sin(a) * koniec, 0.85, math.cos(a) * koniec)], (0.45, 0.55, 0.2), (0.2, 0.17, 0.08), n=(0, 1, -0.3))
        piora.append(Cz(w, NB if az else "4B92F5", 0.02))
    m.b("Ogon", "Ogon", piora, tri=260, h=0.022, cien=CIEN, moc=0.3)

    laska = [(m.kapsula((2.96, 0.2, 1.25), (2.9, 3.0, 1.25), 0.2, 0.23), "7F4C22"), Cz(m.kapsula((2.9, 3.0, 1.25), (2.82, 4.9, 1.25), 0.23, 0.26), "8F5A2B", 0.04),
             Cz(m.kula((2.82, 5.02, 1.25), (0.95, 0.8, 0.95)), "B07A40"), Cz(m.kula((3.02, 2.6, 1.25), (0.55, 0.55, 0.55)), "6B3E1A", 0.03)]
    m.b("Laska", "Laska", laska, tri=200, h=0.02, cien="3A2010", moc=0.3)


# ==================================================================== 4. RUIN IDOL
def posazek(m):
    s = m.sk
    KA, KA_J, KA_C, CIE, CY, MECH, MECH_C = "90959A", "AEB4B4", "686E74", "2E343C", "2FE4F8", "74BC3A", "4C8E28"

    def kamien(kol, pekniecia=()):
        def f(P, N):
            x, y, z = (P / s).T
            szum = np.sin(x * 3.1 + y * 1.7) * np.sin(y * 2.9 - z * 2.3) * np.sin(z * 3.7 + x * 1.3)
            K = np.tile(B.hexc(kol), (len(P), 1))
            K = B.mies(K, B.hexc(KA_C), 0.55 * B.gl(0.25, 0.65, szum))
            return B.mies(K, B.hexc("C4CACA"), 0.45 * B.gl(-0.35, -0.75, szum))
        return f

    def swieci(P, N, K, maska):
        K = B.mies(K, B.hexc("17707E"), np.clip(maska(0.09), 0, 1))
        return B.mies(K, B.hexc(CY), np.clip(maska(0.0), 0, 1))

    def krzyz(x, y, cx, cy, d, e):
        a, b = np.abs(x - cx), np.abs(y - cy)
        return np.maximum(B.gl(e + 0.02, -0.02 + e, np.maximum(a - d / 2, b - 0.12)), B.gl(e + 0.02, -0.02 + e, np.maximum(a - 0.12, b - d / 2)))

    # tułów z pasem
    tl = B.suma(m.kostka((0, 2.55, 0), (3.2, 2.7, 2.3), 0.5), m.kostka((0, 4.0, 0), (2.2, 0.9, 1.7), 0.25), k=0.1 * s)

    def tulow(P, N):
        K = kamien(KA_C)(P, N)
        x, y, z = (P / s).T
        K = B.mies(K, B.hexc(CIE), B.gl(0.34, 0.3, np.abs(y - 1.72)))
        K = B.mies(K, B.hexc(CY), B.gl(0.13, 0.09, np.abs(y - 1.72)))
        return K
    pek = [m.kreska(tl, pkt, 0.06, CIE, z=0.6) for pkt in (((-1.0, 3.35), (-0.55, 3.0), (-0.65, 2.65)), ((0.95, 2.95), (0.6, 2.55), (0.8, 2.3)))]
    m.b("Tulow", "Tulow", [(tl, malowane(tulow, *pek))], tri=420, h=0.028, cien=CIE, moc=0.4)

    glowa = m.kostka((0, 5.85, 0.05), (4.9, 3.4, 4.0), 0.75)
    opaska = m.kostka((0, 7.35, 0.05), (5.3, 1.15, 4.4), 0.42)
    nos = m.kostka((0, 5.45, 2.15), (0.9, 1.6, 0.85), 0.3)
    usta = m.kostka((0, 4.55, 1.9), (2.2, 0.95, 0.6), 0.28)
    brwi = [m.kostka((zn * 1.15, 6.62, 2.02), (2.0, 0.5, 0.6), 0.2, (0, 0, zn * 10)) for zn in (1, -1)]
    uszy = [m.kostka((zn * 2.62, 5.8, 0.1), (0.8, 1.75, 1.5), 0.28) for zn in (1, -1)]

    def twarz(P, N):
        x, y, z = (P / s).T
        K = kamien(KA)(P, N)
        przod = z > 1.3
        for zn in (1, -1):                                                                  # oczodoły
            K = B.mies(K, B.hexc(CIE), B.gl(1.06, 0.96, np.maximum(np.abs(x - zn * 1.15) / 0.88, np.abs(y - 5.78) / 0.68)) * przod)
        K = B.mies(K, B.hexc(CIE), B.gl(0.1, 0.07, np.abs(y - 4.5)) * B.gl(0.82, 0.76, np.abs(x)) * (z > 1.9))
        K = B.mies(K, B.hexc(CIE), B.gl(0.13, 0.09, np.abs(np.abs(x) - 0.75)) * B.gl(0.26, 0.2, np.abs(y - 4.36)) * (z > 1.9))
        return B.mies(K, B.hexc(CY), B.gl(1.05, 0.9, np.hypot((x - 1.45) / 0.14, (y - 4.95) / 0.3)) * przod)       # łza

    def czolo(P, N):
        x, y, z = (P / s).T
        K = kamien(KA_J)(P, N)
        tyl = z < -1.6
        przod = z > 1.7
        return swieci(P, N, K, lambda e: np.maximum(np.maximum(np.maximum(krzyz(x, y, -1.55, 7.36, 0.72, e), krzyz(x, y, 0, 7.36, 0.9, e)),
                                                               krzyz(x, y, 1.55, 7.36, 0.72, e)) * przod, krzyz(x, y, 0, 7.36, 0.95, e) * tyl))
    pk = [m.kreska(glowa, ((-1.9, 4.9), (-1.5, 4.6), (-1.65, 4.3)), 0.05, CIE, z=0.6)]
    cz = [(glowa, malowane(twarz, *pk)), Cz(opaska, czolo, 0.02), Cz(nos, kamien(KA_J), 0.03), Cz(usta, malowane(twarz), 0.03)]
    cz += [Cz(b_, kamien(KA_J), 0.03) for b_ in brwi] + [Cz(u, kamien(KA_C), 0.02) for u in uszy]
    cz += [Cz(m.kula((x, y, z), (d, d * 0.62, d)), MECH if d > 1 else MECH_C, 0.05)
           for x, y, z, d in ((-2.2, 7.9, 1.2, 1.3), (-2.5, 7.4, 0.2, 1.05), (2.1, 7.95, -0.6, 1.4), (2.45, 7.2, 1.4, 0.95), (0.6, 7.95, -1.8, 1.3))]
    m.b("Glowa", "Glowa", cz, tri=1350, h=0.028, uv=1.5, cien=CIE, moc=0.4)

    # świecące oczy (soczewki) i kamienne powieki na nich
    soczewki = []
    for zn in (1, -1):
        soczewka = m.kula((zn * 1.15, 5.82, 2.0), (1.14, 1.08, 0.3))

        def oko(P, N, cx=zn * 1.15):
            x, y = P[:, 0] / s - cx, P[:, 1] / s - 5.82
            r = np.hypot(x / 0.57, y / 0.54)
            K = B.mies(np.tile(B.hexc("C8FFFF"), (len(P), 1)), B.hexc(CY), B.gl(0.15, 0.7, r))
            K = B.mies(K, B.hexc("12A8C8"), B.gl(0.72, 0.98, r))
            return B.mies(K, np.ones(3), B.gl(1.0, 0.75, np.hypot((x + 0.18) / 0.14, (y - 0.2) / 0.14)))
        soczewki.append((zn, soczewka, oko))
    m.b("Oczy", "Glowa", [(sc_, ok_) for _z, sc_, ok_ in soczewki], tri=200, h=0.014, uv=2.0, bez_cienia=True, polysk=0.25)
    for zn, sc_, _ok in soczewki:
        f = B.suma(glowa, sc_)
        m.br.append(PP.powieka(f, m.v(zn * 1.15, 5.82, 0), (0, 0, 1), 0.64 * s, 0.62 * s, KA, (0, 0, MRUG * s), "L" if zn > 0 else "P", CIE, tri=90))

    piora = []
    for kat, dl, kol, zyl in ((0, 3.6, "F0402E", "FF9A6A"), (26, 3.2, "46B832", "A8EC68"), (-26, 3.2, "46B832", "A8EC68"), (50, 2.8, "F0402E", "FF9A6A"),
                              (-50, 2.8, "F0402E", "FF9A6A"), (72, 2.4, "FF961E", "FFD066"), (-72, 2.4, "FF961E", "FFD066")):
        a = math.radians(kat * 0.85)
        p = np.array((kat / 72.0 * 1.75, 7.75, -0.15 - abs(kat) * 0.004))
        d = np.array((math.sin(a), math.cos(a), -0.07))
        piora.append(_platek(m, [p, p + d * dl * 0.4, p + d * dl * 0.75, p + d * dl], (0.22, 0.6, 0.5, 0.02), (0.22, 0.2, 0.15, 0.04), kol, zyl, n=(0, 0, 1)))
    m.b("Pioropusz", "Pioropusz", piora, tri=600, h=0.022, cien="5A2A18", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        reka = m.kostka((zn * 2.4, 2.8, 0.1), (1.25, 2.1, 1.4), 0.36)
        piesc = m.kostka((zn * 2.5, 1.6, 0.15), (1.55, 1.1, 1.72), 0.34)

        def znak(P, N, zn=zn):
            x, y, z = (P / s).T
            K = kamien(KA)(P, N)
            bok = x * zn > 2.85
            return swieci(P, N, K, lambda e: np.maximum(B.gl(e + 0.02, e - 0.02, np.maximum(np.abs(y - 3.0) - 0.11, np.abs(z - 0.1) - 0.5)),
                                                        B.gl(e + 0.02, e - 0.02, np.maximum(np.abs(y - 2.7) - 0.36, np.abs(z - 0.42) - 0.1))) * bok)
        cz = [(reka, znak), Cz(piesc, kamien(KA_J), 0.02), Cz(m.kula((zn * 2.42, 3.85, 0.05), (1.55, 0.7, 1.6)), MECH, 0.05),
              Cz(m.kapsula((zn * 2.9, 3.85, 0.45), (zn * 2.98, 3.25, 0.55), 0.26, 0.14), MECH_C, 0.05)]
        m.b("Reka" + st, "Reka" + st, cz, tri=360, h=0.024, cien=CIE, moc=0.4)
        noga = [(m.kostka((zn * 0.98, 0.74, 0.0), (1.5, 1.45, 1.7), 0.36), kamien(KA_C)), Cz(m.kostka((zn * 0.98, 0.3, 0.9), (1.45, 0.58, 0.65), 0.22), kamien(KA_J), 0.02)]
        m.b("Noga" + st, "Noga" + st, noga, tri=160, cien=CIE, moc=0.4)
    for i, (x, y) in enumerate(((4.3, 4.4), (-4.3, 5.8))):
        k = m.kostka((x, y, 0.0), (0.9, 1.05, 0.85), 0.26)

        def runa(P, N, y=y):
            K = kamien(KA_J)(P, N)
            return B.mies(K, B.hexc(CY), B.gl(0.13, 0.09, np.abs(P[:, 1] / s - y)))
        m.b("Kamien%d" % (i + 1), "Kamien%d" % (i + 1), [(k, runa)], tri=110, h=0.014, cien=CIE, moc=0.3)


# ==================================================================== 5. JAGUAR CUB
def jaguarek(m):
    s = m.sk
    PO, PO_C, KREM, CZ, CIEN = "FF8414", "E46408", "FFEBCA", "2A1A22", "8A2A20"
    TUR, TUR_J = "17B0A0", "6CF0DC"

    def cetki(baza, lista):
        """Cętki i rozety malowane kulami w przestrzeni: (x, y, z, promień, rozeta)."""
        def f(P, N):
            K = baza(P, N)
            Q = P / s
            for x, y, z, r, rozeta in lista:
                d = np.linalg.norm(Q - (x, y, z), axis=1) / r
                K = B.mies(K, B.hexc(CZ), B.gl(1.08, 0.92, d))
                if rozeta:
                    K = B.mies(K, B.hexc(PO_C), B.gl(0.55, 0.42, d))
            return K
        return f

    def na_elipsoidzie(el, az, w):
        (c, sz) = el
        a, w = math.radians(az), math.radians(w)
        return (c[0] + sz[0] / 2 * math.cos(w) * math.sin(a), c[1] + sz[1] / 2 * math.sin(w), c[2] + sz[2] / 2 * math.cos(w) * math.cos(a))
    el_t = ((0, 2.35, -1.2), (3.1, 2.9, 4.6))
    lista = [na_elipsoidzie(el_t, az, w) + (r, r >= 0.33) for az, w, r in
             ((180, 62, 0.36), (140, 48, 0.34), (222, 46, 0.34), (100, 30, 0.38), (262, 28, 0.38), (180, 34, 0.33), (128, 6, 0.33), (234, 4, 0.33),
              (75, 8, 0.3), (286, 6, 0.3), (155, 10, 0.25), (206, 8, 0.25), (95, -20, 0.26), (265, -20, 0.26))]

    def piers(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(PO), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(1.05, 0.95, np.hypot(x / 1.1, (y - 1.9) / 1.15)) * (z > -0.3))
    tl = m.kula(*el_t)
    korale = []
    for i in range(9):
        a = math.radians((i - 4) * 27)
        if i != 4:
            korale.append(Cz(m.kula((math.sin(a) * 1.5, 3.12 - 0.5 * math.cos(a), -0.15 + math.cos(a) * 1.5), (0.5, 0.5, 0.5)), TUR_J if i % 2 else TUR, 0.01))
    m.b("Tulow", "Tulow", [(tl, cetki(piers, lista))], tri=500, h=0.028, cien=CIEN, moc=0.35)
    klejnot = m.obrocony(m.kostka((0, 2.42, 1.55), (0.82, 0.82, 0.4), 0.14), (0, 2.42, 1.55), (0, 0, 45))

    def kl(P, N):
        x, y = P[:, 0] / s, P[:, 1] / s - 2.42
        K = B.mies(np.tile(B.hexc("23D4C4"), (len(P), 1)), B.hexc("C8FFF6"), B.gl(0.3, 0.2, np.abs(x) + np.abs(y)))
        return B.mies(K, np.ones(3), B.gl(1.0, 0.7, np.hypot((x + 0.14) / 0.1, (y - 0.2) / 0.08)))
    m.b("Korale", "Tulow", korale + [Cz(klejnot, kl)], tri=320, h=0.016, cien="0E5A58", moc=0.3, polysk=0.3)

    gl = m.kostka((0, 5.3, 0.8), (5.6, 4.4, 4.5), 1.75)
    pysk = B.suma(m.kula((0.62, 4.08, 2.5), (1.7, 1.3, 1.25)), m.kula((-0.62, 4.08, 2.5), (1.7, 1.3, 1.25)), k=0.15 * s)
    glp = B.suma(gl, pysk, k=0.12 * s)
    cg = [(x * zn, y, z, r, False) for zn in (1, -1) for x, y, z, r in
          ((2.45, 4.6, 2.3, 0.22), (2.55, 5.3, 2.4, 0.2), (2.15, 3.85, 2.4, 0.2), (0.45, 6.75, 3.0, 0.22), (1.0, 7.0, 2.7, 0.18),
           (2.7, 6.2, 1.4, 0.3), (2.8, 5.2, 0.4, 0.34), (2.5, 6.7, 0.2, 0.28), (1.3, 7.45, -0.3, 0.32), (1.8, 5.6, -1.4, 0.34),
           (0.9, 4.3, -1.45, 0.3))]
    cg += [(0, 6.65, 3.0, 0.22, False), (0, 7.5, 0.6, 0.34, False), (0, 6.2, -1.45, 0.36, False)]

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(PO), (len(P), 1))
        r = np.minimum(np.hypot((np.abs(x) - 0.66) / 1.0, (y - 4.1) / 0.78), np.hypot(x / 0.9, (y - 3.5) / 0.55))
        K = B.mies(K, B.hexc(KREM), B.gl(1.05, 0.95, r) * (z > 2.0))
        for zn in (1, -1):                                                                  # czarne obwódki oczu z rzęsą
            K = B.mies(K, B.hexc(CZ), B.gl(1.05, 0.96, np.hypot((x - zn * 1.32) / 0.93, (y - 5.3) / 1.0)) * (z > 1.8))
        return K
    wasy = [m.kreska(glp, [(zn * 1.55, y0), (zn * 1.95, y1), (zn * 2.3, y2)], 0.05, CZ)
            for zn in (1, -1) for y0, y1, y2 in ((4.22, 4.3, 4.28), (3.88, 3.8, 3.66))]
    rzesy = [m.kreska(glp, [(zn * 2.02, 5.85), (zn * 2.28, 6.05), (zn * 2.48, 6.32)], 0.11, CZ) for zn in (1, -1)]
    m.b("Glowa", "Glowa", [(glp, malowane(cetki(mordka, cg), *_rumience(m, glp, 2.02, 4.25, 0.36, 0.24), *wasy, *rzesy,
                                          *m.usmiech(glp, 3.96, 1.0, 0.09, "3A1E12")))], tri=1000, h=0.03, uv=1.5, cien=CIEN, moc=0.35)
    nos = m.kula((0, 4.55, 3.12), (1.0, 0.64, 0.5))
    m.b("Nos", "Glowa", [(nos, malowane(barwa("6B3A2A"), m.plama(nos, -0.18, 4.7, 0.14, 0.08, "D8A890", z=2.9)))], tri=70, h=0.013,
        bez_cienia=True)
    for zn, st in ((1, "L"), (-1, "P")):
        _oko(m, glp, zn * 1.32, 5.3, 0.76, 0.84, TUR, PO, "Glowa", st, zrenica=0.56)

    z0 = 3.02 - MRUG                                                # paszcza schowana w głowie; ryk wysuwa ją przed pyszczek
    paszcza = [(m.kula((0, 3.72, z0), (1.35, 1.35, 0.5)), "6E1B2A"), Cz(m.kula((0, 3.4, z0 + 0.14), (0.85, 0.6, 0.4)), "FF6F8C")]
    paszcza += [Cz(m.kapsula((zn * 0.38, 4.2, z0 + 0.2), (zn * 0.38, 3.9, z0 + 0.24), 0.15, 0.05), BIEL) for zn in (1, -1)]
    m.b("Paszcza", "Paszcza", paszcza, tri=200, h=0.014, bez_cienia=True)

    for zn, st in ((1, "L"), (-1, "P")):
        ucho = m.kula((zn * 2.15, 7.25, 0.45), (1.95, 1.95, 1.05), (0, 0, zn * -18))
        m.b("Ucho" + st, "Ucho" + st, [(ucho, malowane(barwa(CZ), m.plama(ucho, zn * 2.1, 7.2, 0.58, 0.58, "FF9DB0", z=0.45)))], tri=190,
            h=0.024, cien="140A10", moc=0.3)
        for para, z in (("Przod", 0.45), ("Tyl", -2.7)):
            noga = m.kapsula((zn * 0.95, 2.05, z), (zn * 0.97, 0.7, z + 0.08), 0.66, 0.56)
            lapa = m.kostka((zn * 0.98, 0.42, z + 0.22), (1.32, 0.84, 1.62), 0.38)

            def skora(P, N, zn=zn, z=z):
                K = np.tile(B.hexc(PO), (len(P), 1))
                return B.mies(K, B.hexc(KREM), B.gl(0.95, 0.82, P[:, 1] / s))
            plam = [(zn * 1.56, 1.45, z, 0.24, False), (zn * 1.5, 0.98, z - 0.35, 0.2, False), (zn * 0.95, 1.6, z + 0.68, 0.18, False)]
            palce = [m.kreska(lapa, [(zn * 0.98 + d, 0.18), (zn * 0.98 + d, 0.5)], 0.05, CZ, z=z) for d in (-0.22, 0.22)]
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(B.suma(noga, lapa, k=0.2 * s), malowane(cetki(skora, plam), *palce))],
                tri=190, h=0.024, cien=CIEN)

    liscie = []
    for az in (-100, -62, -30, 30, 62, 100, 145, 180, -145):
        a = math.radians(az)
        przy_uchu = 50 < abs(az) < 120
        r, dl, szer = (1.15, 0.65, 0.55) if przy_uchu else (1.75, 1.55, 0.85)
        liscie.append(_odchylony(m, (math.sin(a) * r, 7.1, 0.75 + math.cos(a) * 1.5), az, 66, dl, szer, 0.36,
                                 "4FA834" if abs(az) % 60 else "6CC93F", "B2EE74"))
    kwiaty = _kwiat(m, (0, 7.6, 2.3), -24, 0, 1.2, "FF5C96", "FFD23D")
    for zn in (1, -1):
        kwiaty += _kwiat(m, (zn * 1.28, 7.45, 2.0), -24, zn * 30, 0.82, "B36AF0", "FFE27A")
    kwiaty += _kwiat(m, (0, 7.3, -0.8), -30, 180, 0.95, "FF8CC4", "FFD23D")
    m.b("Wianek", "Wianek", liscie + kwiaty, tri=900, h=0.022, cien="2E5A2A", moc=0.3)

    pkt = [(0.0, 2.45, -3.2), (0.1, 2.5, -3.55), (0.45, 2.45, -4.1), (0.95, 2.75, -4.5), (1.35, 3.35, -4.65)]
    pkt2 = [(1.35, 3.35, -4.65), (1.5, 4.05, -4.65), (1.4, 4.7, -4.6), (1.1, 5.25, -4.5)]

    def ogon(P, N):
        Q = P / s
        K = np.tile(B.hexc(PO), (len(P), 1))
        for c in ((0.95, 2.75, -4.5), (1.5, 4.05, -4.65)):
            K = B.mies(K, B.hexc(CZ), B.gl(0.56, 0.48, np.linalg.norm(Q - c, axis=1)))
        return B.mies(K, B.hexc(CZ), B.gl(0.85, 0.72, np.linalg.norm(Q - (1.1, 5.25, -4.5), axis=1)))
    m.b("Ogon", "Ogon", [(_lancuch(m, pkt, [0.55, 0.5, 0.46, 0.44, 0.43]), ogon)], tri=260, h=0.024, cien=CIEN, moc=0.3)
    m.b("OgonKoniec", "OgonKoniec", [(_lancuch(m, pkt2, [0.43, 0.43, 0.45, 0.52]), ogon)], tri=240, h=0.022, cien=CIEN, moc=0.3)


PLANSZA = "dzungla_makieta.jpg"
NAZWY = {"ananasik": "Pineapplet", "leniwczyk": "Lazy Sloth", "tukanik": "Toucanet", "posazek": "Ruin Idol", "jaguarek": "Jaguar Cub"}
KLATKI = {"ananasik": ("psota", 36), "leniwczyk": ("psota", 45), "tukanik": ("psota", 40), "posazek": ("popis", 40), "jaguarek": ("popis", 40)}
ODL = {"leniwczyk": 6.2, "tukanik": 6.0, "posazek": 6.8, "jaguarek": 6.4}
ODL_GORA = {"posazek": 0.4, "jaguarek": 0.3}
PETY = {"ananasik": ananasik, "leniwczyk": leniwczyk, "tukanik": tukanik, "posazek": posazek, "jaguarek": jaguarek}
