# -*- coding: utf-8 -*-
"""PETY V3, kraina Bagna (jajko Bagna): tylko wygląd. Kości, klipy i skala: pety_bagna_candy.py (przez pety_v3_wspolne).

Liczby to jednostki robocze z pety_bagna_candy.py (te same miejsca kości), wzór wyglądu: ikony PetyIkony2D.
Zasada krainy: oczy i buzia duże, dodatki uproszczone (na telefonie czyta się twarz). Status: propozycja.
"""
import math

import numpy as np

from swiat.postacie.pety_bagna_candy import OGON_WAZKI
from swiat.postacie.pety_v3_wspolne import B, BIEL, Cz, ROZ, TUSZ, barwa, malowane

ZL, ZL_C, ZL_J = "FFC22E", "E08E14", "FFE58A"


def _rumience(m, f, x, y, rx=0.36, ry=0.23, z=0.0):
    return [m.plama(f, zn * x, y, rx, ry, ROZ, z=z, miekko=0.35, moc=0.95) for zn in (1, -1)]


def _platek(m, pkt, w, h, kolor, jasny, n):
    """Płatek / liść: wstęga z jaśniejszą żyłką środkiem."""
    ws = m.wstega(pkt, w, h, n=n)

    def kol(P, N):
        t, u, _v = ws.param(P)
        K = np.tile(B.hexc(kolor), (len(P), 1))
        return B.mies(K, B.hexc(jasny), B.gl(0.2, 0.06, np.abs(u)) * (t < 0.86))
    return Cz(ws, kol)


def _lancuch(m, pkt, r, k=0.1):
    return B.suma(*[m.kapsula(a, b, ra, rb) for a, b, ra, rb in zip(pkt[:-1], pkt[1:], r[:-1], r[1:])], k=k * m.sk)


# ==================================================================== 1. CATTAIL
def palkus(m):
    s = m.sk
    BR, BR_C, BR_J = "91501F", "6A3616", "C07A3A"
    ZI, ZI_C, LIM = "62BE34", "3F8A22", "B4EE72"
    kolba = m.kapsula((0, 4.87, 0), (0, 7.2, 0), 1.65)

    def skora(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(BR), (len(P), 1))
        K = B.mies(K, B.hexc(BR_C), B.gl(4.4, 3.2, y))
        K = B.mies(K, B.hexc("A35E28"), B.gl(6.6, 8.6, y))
        az = np.arctan2(x, z)
        kropki = np.sin(az * 14 + y * 3.1) * np.sin(y * 7.3 - az * 5)            # meszek: nakrapiany dół i tył
        K = B.mies(K, B.hexc(BR_C), 0.7 * B.gl(0.55, 0.85, kropki) * ((y < 4.2) | (z < -0.6)))
        r = np.hypot((az + 0.95) / 0.2, (y - 7.35) / 0.95)                         # połysk z ikony
        K = B.mies(K, B.hexc("E0A868"), B.gl(1.0, 0.7, r))
        return B.mies(K, B.hexc("E0A868"), B.gl(1.0, 0.7, np.hypot((az + 1.02) / 0.13, (y - 5.95) / 0.26)))
    brwi = [m.kreska(kolba, [(zn * 0.45, 6.92), (zn * 0.8, 6.76), (zn * 1.15, 6.55)], 0.13, "3A1C0C") for zn in (1, -1)]
    m.b("Kolba", "Kolba", [(kolba, malowane(skora, *_rumience(m, kolba, 1.3, 4.82, 0.4, 0.26), *brwi,
                                            m.luk(kolba, 4.78, 1.0, 0.32, 0.13, "33170A")))], tri=1300, h=0.026, uv=1.45, cien="4A2030", moc=0.35)
    m.oczy(kolba, 0.82, 5.72, 0.62, 0.8, "8A5A34", BR, kosc="Kolba")

    lodyga = m.kapsula((0, 1.1, 0), (0, 3.3, 0), 0.5)
    wezel = m.kula((0, 1.2, 0), (1.25, 0.75, 1.25))
    cz = [(lodyga, malowane(barwa(ZI), m.plama(lodyga, 0.12, 2.3, 0.13, 1.0, LIM, miekko=0.3))), Cz(wezel, ZI_C, 0.08)]
    for zn in (1, -1):
        L = 3.5 if zn < 0 else 3.0
        sx, sy = math.sin(math.radians(36)), math.cos(math.radians(36))
        pkt = [(zn * 0.2, 1.1, -0.35), (zn * (0.2 + sx * L * 0.55), 1.1 + sy * L * 0.55, -0.35), (zn * (0.25 + sx * L * 1.1), 0.9 + sy * L, -0.3)]
        cz.append(_platek(m, pkt, (0.24, 0.45, 0.02), (0.16, 0.14, 0.05), ZI_C, LIM, n=(0, 0, 1)))
    m.b("Lodyga", "Tulow", cz, tri=700, h=0.022, cien="2E5A2A", moc=0.35)
    for zn, st in ((1, "L"), (-1, "P")):
        noga = m.kapsula((zn * 0.34, 1.35, 0.0), (zn * 0.66, 0.35, 0.08), 0.33, 0.3)
        stopa = m.kostka((zn * 0.7, 0.27, 0.32), (0.95, 0.52, 1.35), 0.24)
        m.b("Noga" + st, "Noga" + st, [(noga, ZI), Cz(stopa, ZI_C, 0.06)], tri=220, cien="2E5A2A")
        lisc = _platek(m, [(zn * 0.4, 2.7, 0.25), (zn * 1.3, 2.78, 0.35), (zn * 2.12, 2.42, 0.35), (zn * 2.7, 1.82, 0.25), (zn * 3.02, 1.05, 0.15)],
                       (0.26, 0.55, 0.62, 0.42, 0.02), (0.2, 0.17, 0.15, 0.12, 0.05), ZI, LIM, n=(0, 0, 1))
        m.b("Reka" + st, "Reka" + st, [lisc], tri=360, h=0.022, cien="2E5A2A", moc=0.3)
    szpic = m.wstega([(0, 8.7, 0), (0, 9.5, 0), (0.14, 10.35, 0)], (0.3, 0.27, 0.02), (0.28, 0.24, 0.03))
    m.b("Szpic", "Szpic", [(szpic, B.przejscie((ZI_C, ZI, LIM), od=8.8 * s, do=10.3 * s)), Cz(m.kula((0, 8.95, 0), (1.15, 0.5, 1.15)), ZI_C, 0.05)],
        tri=240, h=0.018, cien="2E5A2A")
    # niebieski kwiatek „za uchem” — duży, to jedyny dodatek przy twarzy
    az, el = math.radians(40), math.radians(22)
    n = np.array((math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)))
    U = B.jedn(np.cross((0, 1, 0), n))
    V = np.cross(n, U)
    c = np.array((1.3, 7.75, 1.32))
    M = B.uklad(n)
    platki = []
    for i in range(5):
        a = math.radians(i * 72 + 90)
        p = c + (U * math.cos(a) + V * math.sin(a)) * 0.62
        el_ = B.elipsoida(m.v(p), m.v(0.43, 0.43, 0.19), M)
        platki.append(Cz(el_, "4F9DF2" if i else "6AB4FF", 0.02))
    platki.append(Cz(B.elipsoida(m.v(c + n * 0.17), m.v(0.3, 0.3, 0.2), M), "FFD23D"))
    m.b("Kwiatek", "Kwiatek", platki, tri=420, h=0.018, cien="2A4A88", moc=0.3)


# ==================================================================== 2. LILY TURTLE
def nenufarek(m):
    s = m.sk
    MO, MO_C, KREM, SK, SK_J, SK_R = "33A877", "1F7A57", "F4D59A", "2C7A3C", "4A9E4E", "8ED63E"
    tl = m.kostka((0, 1.95, -0.7), (3.9, 2.3, 5.4), 1.05)

    def brzuch(P, N):
        y = P[:, 1] / s
        return B.mies(np.tile(B.hexc(MO), (len(P), 1)), B.hexc(KREM), B.gl(1.72, 1.62, y))
    pancerz = B.czesc_wspolna(m.kula((0, 2.75, -1.3), (5.0, 4.6, 5.6)), m.polplaszczyzna((0, 2.35, 0), (0, 1, 0)), 0.04)
    SR = np.array((0, 2.75, -1.3))
    kierunki = [B.jedn(k) for k in ((0, 1, 0), (0, 0.75, -0.75), (0.9, 0.7, 0), (-0.9, 0.7, 0), (0.55, 0.3, -0.85), (-0.55, 0.3, -0.85),
                                    (0, 0.2, -1), (1, 0.25, -0.5), (-1, 0.25, -0.5), (0.65, 0.75, 0.55), (-0.65, 0.75, 0.55))]

    def plytki(P, N):
        d = B.jedn(P - SR * s) if False else (P - SR * s) / np.linalg.norm(P - SR * s, axis=1, keepdims=True)
        D = np.sort(np.arccos(np.clip(d @ np.array(kierunki).T, -1, 1)), 1)
        brzeg = D[:, 1] - D[:, 0]
        K = np.tile(B.hexc(SK_J), (len(P), 1))
        K = B.mies(K, B.hexc("6CC05A"), B.gl(0.28, 0.1, D[:, 0]))
        return B.mies(K, B.hexc("1C5A2C"), B.gl(0.13, 0.07, brzeg))
    rant = m.torus((0, 2.38, -1.3), 2.47, 0.33)
    ogon = m.kapsula((0, 1.75, -3.4), (0, 1.55, -5.15), 0.55, 0.1)
    m.b("Tulow", "Tulow", [(tl, brzuch), Cz(m.kapsula((0, 2.4, 0.0), (0, 2.7, 0.7), 1.1), MO_C, 0.05)], tri=380, h=0.03, cien="1E4A48")
    m.b("Skorupa", "Tulow", [(pancerz, plytki), Cz(rant, B.cien_dolu(barwa(SK_R), "3E8A2A", 0.5), 0.02)], tri=700, h=0.032, uv=1.2,
        cien="1E3A28")
    m.b("Ogonek", "Ogonek", [(ogon, MO)], tri=110, cien="1E4A48")

    gl = m.kostka((0, 3.75, 2.45), (4.35, 3.8, 3.8), 1.55)
    pysk = m.kula((0, 3.0, 3.75), (3.0, 1.8, 1.5))
    glp = B.suma(gl, pysk, k=0.3 * s)
    skora = B.cien_dolu(barwa(MO), "2A8A6A", 0.4, (0.0, -0.9))

    def twarz(P, N):
        K = skora(P, N)
        x, y, z = (P / s).T
        K = B.mies(K, B.hexc("62CC98"), B.gl(1.05, 0.92, np.hypot(x / 1.5, (y - 2.85) / 0.85)) * (z > 3.2))
        return K
    plamki = [m.plama(glp, zn * x, y, d, d, MO_C) for zn in (1, -1) for x, y, d in ((1.7, 4.95, 0.2), (1.98, 3.55, 0.13))]
    nos = [m.plama(glp, zn * 0.26, 3.5, 0.09, 0.12, "0E3A2C") for zn in (1, -1)]
    m.b("Glowa", "Glowa", [(glp, malowane(twarz, *_rumience(m, glp, 1.72, 3.05, 0.4, 0.27), *plamki, *nos,
                                          m.luk(glp, 3.05, 1.5, 0.36, 0.13, "0C3328")))], tri=850, h=0.028, uv=1.45, cien="1E4A58", moc=0.35)
    zab = m.punkt(glp, 0.26, 2.66)[0] / s
    m.b("Zabek", "Glowa", [(m.kostka((0.26, 2.52, zab[2] - 0.02), (0.44, 0.44, 0.22), 0.09), BIEL)], tri=50, h=0.01, bez_cienia=True)
    m.oczy(glp, 1.23, 4.08, 0.7, 0.86, "35B08E", MO)
    patyk = [(m.kapsula((-0.7, 2.68, 4.0), (-3.7, 2.85, 3.3), 0.17), "8A5A30"),
             Cz(m.kapsula((-2.7, 2.8, 3.52), (-3.2, 3.5, 3.4), 0.12), "8A5A30", 0.03),
             Cz(m.kapsula((-2.3, 2.77, 3.62), (-2.75, 2.2, 3.55), 0.11), "7A4A26", 0.03)]
    m.b("Galazka", "Glowa", patyk, tri=200, h=0.018, cien="4A2A1A")

    for zn, st in ((1, "L"), (-1, "P")):
        for para, z in (("Przod", 0.95), ("Tyl", -2.75)):
            x = zn * 1.82
            noga = B.suma(m.kapsula((zn * 1.62, 1.7, z), (x, 0.75, z + 0.08), 0.72, 0.68), m.kostka((x, 0.44, z + 0.22), (1.6, 0.86, 1.85), 0.38),
                          k=0.25 * s)
            cz = [(noga, malowane(barwa(MO), m.plama(noga, x, 1.3, 0.22, 0.3, MO_C, z=z, kier=(zn, 0, 0))))]
            cz += [Cz(m.kula((x + i * 0.48, 0.28, z + 1.08 - abs(i) * 0.14), (0.36, 0.38, 0.44)), "FFF1CE") for i in (-1, 0, 1)]
            m.b("Noga%s %s" % (para, st), "Noga%s%s" % (para, st), cz, tri=190, h=0.024, cien="1E4A48")

    # liść lilii z wcięciem (lekko pochylony) i różowy lotos
    K0 = (0.0, 5.75, 1.15)
    lisc = m.plyta(K0, (6.9, 0.52, 6.6), n=2.0, faza=0.24)
    a = math.radians(-30)
    ku = np.array((math.sin(a), 0, math.cos(a)))
    bok = np.array((ku[2], 0, -ku[0]))
    wciecie = B.czesc_wspolna(m.polplaszczyzna(np.array(K0) + ku * 1.2, B.jedn(ku * 0.36 + bok)),
                              m.polplaszczyzna(np.array(K0) + ku * 1.2, B.jedn(ku * 0.36 - bok)), 0.01)
    lisc = m.obrocony(B.roznica(lisc, wciecie, 0.02), K0, (-5, 0, -3))
    obr = B.obr(-5, 0, -3)

    def zylki(P, N):
        q = (P - m.v(K0)) @ obr / s
        r = np.hypot(q[:, 0] / 3.45, q[:, 2] / 3.3)
        a_ = np.arctan2(q[:, 0], q[:, 2])
        K = np.tile(B.hexc("5FC236"), (len(P), 1))
        K = B.mies(K, B.hexc("3E9426"), B.gl(0.82, 0.96, r))
        u = ((a_ / (2 * np.pi)) * 9 + 0.33) % 1.0 - 0.5
        K = B.mies(K, B.hexc("B2EE6A"), B.gl(0.12, 0.05, np.abs(u) * np.clip(r * 3.6, 0, 3.6) / 1.6) * (r < 0.86) * (r > 0.16))
        return B.mies(K, B.hexc("2F7A20"), B.gl(-0.1, -0.22, q[:, 1]))
    m.b("Kapelusz", "Kapelusz", [(lisc, zylki)], tri=620, h=0.028, uv=1.25, cien="2E5A2A", moc=0.3)
    pk = np.array((0.2, 6.0, 0.95))
    platki = []
    for ile, przes, kat, dl, szer, kol, jas in ((8, 0, 66, 2.15, 0.56, "F25A9E", "FF8CC4"), (6, 22, 38, 2.15, 0.54, "FF86C0", "FFB4DA"),
                                                (4, 45, 14, 1.95, 0.46, "FFAED8", "FFD8EC")):
        for i in range(ile):
            az, t = math.radians(i * 360 / ile + przes), math.radians(kat)
            d = np.array((math.sin(az) * math.sin(t), math.cos(t), math.cos(az) * math.sin(t)))
            gora = np.array((-math.sin(az) * math.cos(t), math.sin(t), -math.cos(az) * math.cos(t)))
            p = [pk, pk + d * dl * 0.55, pk + d * dl + gora * 0.3]
            platki.append(_platek(m, p, (0.2, szer, 0.02), (0.18, 0.15, 0.04), kol, jas, n=tuple(gora)))
    platki.append(Cz(m.kula(pk + (0, 0.95, 0), (0.95, 0.85, 0.95)), "FFD23D"))
    m.b("Kwiat", "Kwiat", platki, tri=850, h=0.022, cien="8A2458", moc=0.3)


# ==================================================================== 3. DRAGONFLY
def wazeczka(m):
    s = m.sk
    TU_, TU_C, TU_J = "34B58A", "1B7A5A", "9CF0CA"
    tl = m.kula((0, 4.0, 0), (2.4, 2.9, 2.2))
    nozki = [Cz(m.kapsula((zn * x * 0.8, y + 0.4, z), (zn * (x + 0.18), y - 0.45, z + 0.06), 0.22, 0.2), TU_C)
             for zn in (1, -1) for x, y, z in ((0.95, 3.5, 0.75), (1.1, 3.1, 0.2), (0.5, 2.85, 0.85))]
    m.b("Tulow", "Tulow", [(tl, malowane(barwa(TU_), m.plama(tl, 0, 3.55, 0.75, 0.9, TU_J)))] + nozki, tri=520, h=0.024, cien="1E4A58")
    mucha = [(m.wstega([(0, 4.76, 1.45), (zn * 0.55, 4.82, 1.5), (zn * 1.3, 4.9, 1.35)], (0.14, 0.42, 0.55), (0.2, 0.24, 0.22)), "3A7EF0")
             for zn in (1, -1)]
    m.b("Mucha", "Tulow", mucha + [Cz(m.kula((0, 4.76, 1.6), (0.6, 0.66, 0.55)), "69A8FF")], tri=280, h=0.018, cien="1E3A88", moc=0.35)

    gl = m.kostka((0, 6.5, 0.2), (4.5, 4.1, 4.0), 1.7)

    def pasek(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(TU_), (len(P), 1))
        K = B.mies(K, B.hexc("52CCA0"), B.gl(5.9, 4.8, y) * (z > 0.8))
        yp = y - 7.6 + (z - 0.2) * -0.12
        return B.mies(K, B.hexc("6B3E1C"), B.gl(0.4, 0.32, np.abs(yp)))
    m.b("Glowa", "Glowa", [(gl, malowane(pasek, *_rumience(m, gl, 1.66, 5.28, 0.42, 0.28), m.luk(gl, 5.32, 1.15, 0.34, 0.13, "0C3A2E")))],
        tri=850, h=0.028, uv=1.45, cien="1E4A58", moc=0.35)
    m.oczy(gl, 1.13, 6.22, 0.76, 0.92, "2FB090", TU_)
    gogle = []
    for zn in (1, -1):
        c = (zn * 0.96, 7.95, 1.52)
        szklo = m.walec((c[0], c[1], c[2] + 0.02), 1.35, 0.36, (56, zn * 10, 0), faza=0.16)

        def blik(P, N, cx=c[0]):
            x, y = P[:, 0] / s - cx, P[:, 1] / s - 7.95
            K = B.mies(np.tile(B.hexc("5CC4EE"), (len(P), 1)), B.hexc("C8F2FF"), B.gl(-0.25, 0.4, y - x * 0.4))
            return B.mies(K, np.ones(3), B.gl(1.0, 0.8, np.hypot((x + 0.22) / 0.2, (y - 0.18) / 0.12)))
        gogle += [(m.torus(c, 0.73, 0.22, (56, zn * 10, 0)), "8A5424"), Cz(szklo, blik)]
    gogle.append(Cz(m.kapsula((-0.28, 7.95, 1.5), (0.28, 7.95, 1.5), 0.11), "8A5424"))
    m.b("Gogle", "Glowa", gogle, tri=460, h=0.018, uv=1.3, cien="3A2418", polysk=0.3)

    # ogon: gładka, zwinięta rurka w pasy
    pkt, r = [], []
    for u, y, d in OGON_WAZKI:
        pkt.append((u * 0.86, y, -0.25 - u * 0.42))
        r.append(d / 2)
    wsz = np.array(pkt) * s
    t = np.linspace(0, len(pkt) - 1, 400)
    tor = np.stack([np.interp(t, np.arange(len(pkt)), wsz[:, i]) for i in range(3)], 1)

    def pasy(P, N):
        d = ((P[:, None, :] - tor[None]) ** 2).sum(2)
        ti = t[d.argmin(1)]
        K = np.tile(B.hexc(TU_), (len(P), 1))
        K = B.mies(K, B.hexc("52CCA0"), B.gl(0.0, 0.8, N[:, 1]))
        return B.mies(K, B.hexc(TU_C), B.gl(0.2, 0.12, np.abs((ti * 1.0) % 1.0 - 0.5)))
    m.b("Odwlok", "Odwlok", [(_lancuch(m, pkt[:6], r[:6]), pasy)], tri=420, h=0.022, uv=1.2, cien="1E4A58", moc=0.35)
    m.b("Ogon", "Ogon", [(_lancuch(m, pkt[5:], r[5:]), pasy)], tri=300, h=0.018, uv=1.2, cien="1E4A58", moc=0.35)

    for zn, st in ((1, "L"), (-1, "P")):
        for para, y0, kat, L, W in (("Przod", 5.0, 58, 5.4, 0.92), ("Tyl", 4.3, 96, 4.5, 0.74)):
            a, b = math.radians(kat), math.radians(10)
            d = np.array((zn * math.sin(a), math.cos(a) * math.cos(b), -math.cos(a) * math.sin(b)))
            p0 = np.array((zn * 0.55, y0, -1.0))
            ws = m.wstega([p0, p0 + d * L * 0.33, p0 + d * L * 0.72, p0 + d * L], (0.18, W * 0.85, W, 0.12), (0.14, 0.12, 0.11, 0.09),
                          n=(0, math.sin(b), math.cos(b)))

            def zylki(P, N, ws=ws):
                t_, u, _v = ws.param(P)
                K = np.tile(B.hexc("DCF8F0"), (len(P), 1))
                boczne = B.gl(0.07, 0.03, np.abs(((t_ * 3.4 - np.abs(u) * 0.8) % 1.0) - 0.5)) * (np.abs(u) < 0.7) * (t_ < 0.86) * (t_ > 0.14)
                zyla = B.gl(0.09, 0.04, np.abs(u)) * (t_ < 0.9)
                K = B.mies(K, B.hexc("7CC4B8"), np.maximum(zyla, 0.8 * boczne))
                return B.mies(K, B.hexc("A8E0D6"), B.gl(0.72, 0.92, np.abs(u)))
            m.b("Skrzydlo%s %s" % (para, st), "Skrzydlo%s%s" % (para, st), [(ws, zylki)], tri=230, h=0.022, uv=1.1, cien="3A6A78", moc=0.2)


# ==================================================================== 4. WISP
def ognik(m):
    s = m.sk
    DR, DR_C, DR_J = "8F4E22", "5E3012", "B06A32"
    OG, OG_C, OG_J = "34E07E", "19AE5C", "B8FBC8"
    drewno = B.cien_dolu(barwa(DR), "6A3A20", 0.5)
    pod = [(m.kostka((0, 3.2, 0), (5.0, 0.55, 5.0), 0.2), drewno), Cz(m.kostka((0, 2.82, 0), (4.2, 0.45, 4.2), 0.18), DR_C),
           Cz(m.kostka((0, 3.55, 0), (4.5, 0.26, 4.5), 0.1), DR_J)]
    slupki = [(m.kostka((x * 2.12, 5.65, z * 2.12), (0.46, 4.5, 0.46), 0.15), drewno) for x in (1, -1) for z in (1, -1)]
    slupki += [Cz(m.kula((x * 2.12, 3.78, z * 2.12), (0.82, 0.6, 0.82)), ZL) for x in (1, -1) for z in (1, -1)]
    m.b("Podstawa", "Tulow", pod, tri=300, h=0.028, cien="3A1E14")
    m.b("Slupki", "Tulow", slupki, tri=580, h=0.028, cien="3A1E14")
    kopula = B.czesc_wspolna(m.kula((0, 8.0, 0), (4.6, 2.85, 4.6)), m.polplaszczyzna((0, 7.95, 0), (0, 1, 0)), 0.03)

    def zebra(P, N):
        x, _y, z = (P / s).T
        a = (np.arctan2(x, z) / (np.pi / 2) + 0.5) % 1.0 - 0.5
        return B.mies(np.tile(B.hexc(DR_J), (len(P), 1)), B.hexc(DR_C), B.gl(0.1, 0.05, np.abs(a)))
    dach = [(m.kostka((0, 7.95, 0), (5.15, 0.52, 5.15), 0.2), drewno), Cz(m.kostka((0, 7.64, 0), (4.5, 0.28, 4.5), 0.1), DR_C),
            Cz(kopula, zebra, 0.02), Cz(m.walec((0, 9.5, 0), 1.15, 0.5, faza=0.14), DR_C)]
    m.b("Dach", "Dach", dach, tri=700, h=0.03, cien="3A1E14")
    m.b("Kolko", "Kolko", [(m.torus((0, 10.28, 0), 0.56, 0.19, (90, 0, 0)), "E8AC3C")], tri=170, h=0.018, cien="6A3A10")

    # płomyk z twarzą
    fl = B.suma(m.kula((0, 5.15, 0.25), (4.05, 3.4, 3.85)), m.kapsula((-1.0, 5.6, 0.1), (-1.55, 6.7, 0.1), 0.6, 0.1),
                m.kapsula((1.0, 5.6, 0.1), (1.55, 6.7, 0.1), 0.6, 0.1), k=0.3 * s)

    def ogien(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(OG), (len(P), 1))
        K = B.mies(K, B.hexc(OG_J), B.gl(1.15, 0.55, np.hypot(x / 1.55, (y - 4.55) / 1.25)) * (z > 0.3))
        K = B.mies(K, B.hexc("F0FFF0"), B.gl(1.15, 0.35, np.hypot(x / 1.35, (y - 4.75) / 1.25)) * (z > 0.3))
        return B.mies(K, B.hexc(OG_C), B.gl(6.0, 6.9, y))
    m.b("Plomien", "Plomien", [(fl, malowane(ogien, *_rumience(m, fl, 1.4, 4.42, 0.34, 0.22), m.luk(fl, 4.34, 0.95, 0.3, 0.13, "07452A")))],
        tri=1000, h=0.028, uv=1.45, cien="0E6A48", moc=0.3)
    ile = len(m.br)
    m.oczy(fl, 0.86, 5.22, 0.6, 0.77, "1E7A50", OG, kosc="Plomien", z=0.0)
    for br in m.br[ile:]:
        if br.kosc == "Powieki":
            continue
        zn = 1 if br.nazwa.endswith("L") else -1
        c, n = m.punkt(fl, zn * 0.86, 5.2)
        br.cz[0].kol = malowane(br.cz[0].kol, B.gwiazdka_malowana(c, n, 0.4 * s, "FFE04A", ramion=4, wciecie=0.3))
    czub = B.suma(m.kula((0, 6.35, 0.45), (2.2, 1.6, 2.1)), m.kapsula((0, 6.45, 0.7), (-0.32, 6.9, 1.15), 0.7, 0.36),
                  m.kapsula((-0.32, 6.9, 1.15), (0.3, 7.35, 1.45), 0.36, 0.08), k=0.25 * s)
    m.b("Plomyk", "Plomyk", [(czub, B.przejscie((OG, OG, OG_J), od=6.2 * s, do=7.5 * s))], tri=380, h=0.02, cien="0E6A48", moc=0.25)

    gora = _lancuch(m, [(0.0, 2.62, 0), (0.05, 2.25, 0), (0.48, 1.72, 0), (0.55, 1.2, 0)], [0.9, 1.22, 0.98, 0.72], k=0.2)
    dol = _lancuch(m, [(0.55, 1.2, 0), (0.15, 0.75, 0), (-0.6, 0.55, 0), (-1.22, 0.66, 0), (-1.72, 1.08, 0)], [0.66, 0.62, 0.5, 0.36, 0.08])
    m.b("Smuga", "Smuga", [(gora, B.przejscie((OG_C, OG, OG), od=1.0 * s, do=2.7 * s))], tri=340, cien="0E6A48", moc=0.25)
    m.b("Smuga2", "Smuga2", [(dol, B.przejscie((OG_J, OG, OG_C), os_=(1, 0, 0), od=-1.7 * s, do=0.6 * s))], tri=260, h=0.022, cien="0E6A48",
        moc=0.25)
    for i, (x, y) in enumerate(((3.9, 5.3), (-3.9, 6.3))):
        gw = B.suma(m.kapsula((x, y, 0), (x, y + 0.52, 0), 0.22, 0.04), m.kapsula((x, y, 0), (x, y - 0.52, 0), 0.22, 0.04),
                    m.kapsula((x, y, 0), (x + 0.36, y, 0), 0.2, 0.04), m.kapsula((x, y, 0), (x - 0.36, y, 0), 0.2, 0.04), k=0.08 * s)
        m.b("Iskra%d" % (i + 1), "Iskra%d" % (i + 1), [(gw, "8CFFB0")], tri=130, h=0.012, bez_cienia=True)


# ==================================================================== 5. PEARL OTTER
def perlowa_wydra(m):
    s = m.sk
    BR, BR_C, KREM = "8C5230", "5C3018", "F6DAAC"
    NI, NI_C, NI_J = "2F7ACC", "1E5596", "6AB0F0"
    tl = m.kostka((0, 2.75, 0), (3.9, 4.3, 3.4), 1.55)

    def futro(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(BR), (len(P), 1))
        K = B.mies(K, B.hexc(KREM), B.gl(1.04, 0.96, np.hypot(x / 1.35, (y - 2.45) / 1.75)) * (z > 0.6))
        return B.mies(K, B.hexc(NI), B.gl(0.3, 0.24, np.abs(np.abs(x) - 1.45)) * (y > 2.2))           # szelki plecaka
    ogon = [(m.kapsula((0.1, 1.05, -1.2), (1.05, 0.9, -2.55), 0.85, 0.66), BR)]
    m.b("Tulow", "Tulow", [(tl, futro)], tri=420, h=0.03, cien="4A2030")

    gl = m.kostka((0, 6.05, 0.15), (4.9, 3.8, 4.2), 1.72)
    pysk = B.suma(m.kula((0.72, 5.27, 1.66), (2.0, 1.5, 1.4)), m.kula((-0.72, 5.27, 1.66), (2.0, 1.5, 1.4)),
                  m.kula((0, 4.86, 1.52), (1.8, 1.1, 1.25)), k=0.2 * s)
    glp = B.suma(gl, pysk, k=0.12 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(BR), (len(P), 1))
        r = np.minimum(np.hypot((np.abs(x) - 0.78) / 1.15, (y - 5.2) / 0.82), np.hypot(x / 1.05, (y - 4.75) / 0.7))
        return B.mies(K, B.hexc(KREM), B.gl(1.05, 0.95, r) * (z > 1.2))
    wasy = [m.kreska(glp, [(zn * 1.4, y0), (zn * 1.75, y1), (zn * 2.08, y2)], 0.055, "3A1E12")
            for zn in (1, -1) for y0, y1, y2 in ((5.32, 5.46, 5.5), (5.02, 4.96, 4.84))]
    brwi = [m.kreska(glp, [(zn * 0.95, 7.42), (zn * 1.3, 7.56), (zn * 1.65, 7.46)], 0.12, BR_C) for zn in (1, -1)]
    m.b("Glowa", "Glowa", [(glp, malowane(mordka, *_rumience(m, glp, 2.02, 5.55, 0.36, 0.24), *wasy, *brwi,
                                          *m.usmiech(glp, 5.04, 1.15, 0.095, "3A1E12")))], tri=900, h=0.028, uv=1.45, cien="4A2030", moc=0.35)
    nos = m.kula((0, 5.82, 2.55), (1.05, 0.7, 0.6))
    m.b("Nos", "Glowa", [(nos, malowane(barwa("3A1E12"), m.plama(nos, -0.2, 6.0, 0.17, 0.09, "C79878", z=2.3)))], tri=90, h=0.014,
        bez_cienia=True)
    m.oczy(glp, 1.24, 6.5, 0.66, 0.8, "8A5A34", BR)
    uszy = []
    for zn in (1, -1):
        u = m.kula((zn * 2.1, 7.4, 0.0), (1.2, 1.2, 0.85))
        uszy.append((u, malowane(barwa(BR_C), m.plama(u, zn * 2.14, 7.42, 0.32, 0.32, "F4A48C", z=0.0))))
    m.b("Uszy", "Glowa", uszy, tri=200, h=0.022, cien="3A1E14")

    for zn, st in ((1, "L"), (-1, "P")):
        noga = B.suma(m.kula((zn * 1.3, 1.3, 0.15), (1.75, 2.1, 2.0)), m.kostka((zn * 1.25, 0.42, 0.85), (1.45, 0.84, 2.1), 0.38), k=0.2 * s)
        stopa = B.cien_dolu(barwa(BR_C), "4A2414", 0.4)

        def skarp(P, N, stopa=stopa):
            return B.mies(np.tile(B.hexc(BR), (len(P), 1)), stopa(P, N), B.gl(1.0, 0.85, P[:, 1] / s))
        palce = [m.kreska(noga, [(zn * 1.25 + d, 0.2), (zn * 1.25 + d, 0.55)], 0.06, "2A140A", z=0.9) for d in (-0.24, 0.24)]
        m.b("Noga" + st, "Noga" + st, [(noga, malowane(skarp, *palce))], tri=240, h=0.026, cien="3A1E14")
        reka = m.kapsula((zn * 1.89, 3.92, 0.55), (zn * 1.75, 2.98, 2.2), 0.57, 0.5)
        dlon = m.kula((zn * 1.5, 2.92, 2.55), (1.0, 1.15, 1.2))
        m.b("Lapa" + st, "Lapa" + st, [(reka, BR), Cz(dlon, BR_C, 0.1)], tri=220, h=0.026, cien="3A1E14")

    el = m.kula((0, 2.9, 2.7), (2.86, 2.86, 2.86))

    def perla(P, N):
        q = P / s - (0, 2.9, 2.7)
        x, y = q[:, 0], q[:, 1]
        K = np.tile(B.hexc("B8D8F4"), (len(P), 1))
        K = B.mies(K, B.hexc("6F9AD8"), B.gl(0.0, -1.3, y - x * 0.35))
        K = B.mies(K, B.hexc("FFC4E2"), B.gl(1.0, 0.5, np.hypot((x - 0.82) / 0.24, (y + 0.05) / 0.44)))
        K = B.mies(K, np.ones(3), B.gl(1.0, 0.78, np.hypot((x + 0.55) / 0.46, (y - 0.68) / 0.33)))
        return B.mies(K, np.ones(3), B.gl(1.0, 0.75, np.hypot((x + 0.98) / 0.16, (y - 0.12) / 0.2)))
    m.b("Perla", "Perla", [(el, perla)], tri=420, h=0.03, uv=1.3, bez_cienia=True, polysk=0.2)

    plecak = [(m.kostka((0, 3.2, -2.05), (3.0, 3.1, 1.9), 0.75), B.cien_dolu(barwa(NI), "2A4A88", 0.5)),
              Cz(m.kostka((0, 4.15, -2.1), (3.18, 1.45, 2.05), 0.6), NI_C), Cz(m.kostka((0, 2.5, -2.85), (2.05, 1.3, 0.8), 0.35), NI_J),
              Cz(m.kostka((0, 3.45, -3.08), (0.55, 0.62, 0.3), 0.1), ZL), Cz(m.walec((0, 5.0, -1.95), 0.95, 2.9, (0, 0, 90), faza=0.2), "F0B45C")]
    m.b("Plecak", "Plecak", plecak, tri=460, h=0.028, cien="1E2E5A")

    obrecz = B.roznica(m.walec((0, 8.02, 0.2), 2.3, 0.75, (3, 0, 0), faza=0.1), m.walec((0, 8.4, 0.2), 1.6, 1.0, (3, 0, 0)), 0.01)
    kor = [(obrecz, B.przejscie((ZL_C, ZL, ZL_J), od=7.6 * s, do=9.0 * s))]
    for i in range(5):
        a = math.radians(i * 72)
        p0 = (math.sin(a) * 0.94, 8.25, 0.2 + math.cos(a) * 0.94)
        p1 = (math.sin(a) * 1.08, 8.98, 0.2 + math.cos(a) * 1.08)
        kor.append(Cz(m.kapsula(p0, p1, 0.32, 0.08), ZL))
        kor.append(Cz(m.kula(p1, (0.34, 0.34, 0.34)), ZL_J))
    kor.append(Cz(m.kula((0, 8.03, 1.38), (0.66, 0.8, 0.36)), "2FD6C8"))
    m.b("Korona", "Korona", kor, tri=400, h=0.016, uv=1.2, bez_cienia=True, polysk=0.3)

    m.b("Ogon", "Ogon", ogon, tri=170, h=0.028, cien="3A1E14")
    m.b("Ogon2", "Ogon2", [(_lancuch(m, [(1.05, 0.9, -2.55), (1.9, 0.82, -3.5), (2.65, 0.95, -4.4)], [0.66, 0.5, 0.14]),
                            B.przejscie((BR, BR_C), os_=(0, 0, -1), od=2.4 * s, do=3.8 * s))], tri=200, h=0.026, cien="3A1E14")


PLANSZA = "bagno_makieta.jpg"
NAZWY = {"palkus": "Cattail", "nenufarek": "Lily Turtle", "wazeczka": "Dragonfly", "ognik": "Wisp", "perlowa_wydra": "Pearl Otter"}
KLATKI = {"palkus": ("psota", 31), "nenufarek": ("psota", 36), "wazeczka": ("psota", 20), "ognik": ("popis", 37),
          "perlowa_wydra": ("popis", 44)}
ODL = {"wazeczka": 6.4, "ognik": 7.0, "perlowa_wydra": 6.8}
ODL_GORA = {"wazeczka": 0.3, "ognik": 0.5, "perlowa_wydra": 0.6}
PETY = {"palkus": palkus, "nenufarek": nenufarek, "wazeczka": wazeczka, "ognik": ognik, "perlowa_wydra": perlowa_wydra}
