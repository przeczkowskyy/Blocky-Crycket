# -*- coding: utf-8 -*-
"""PETY V3, kraina Gór: tylko wygląd. Kości, klipy i skala: pety_gor_candy.py (przez pety_v3_wspolne).

Liczby to jednostki robocze z pety_gor_candy.py (te same miejsca kości), wzór wyglądu: ikony PetyIkony2D.
Pomocnicze funkcje na dole pierwszej części (futro, rozety, ogon po krzywej) używa też pety_v3_lodowiec.py.
Status: propozycja.
"""
import math

import numpy as np

from swiat.postacie.pety_v3_dzungla import _lancuch, _rumience
from swiat.postacie.pety_v3_pustynia import _elip, _polysk
from swiat.postacie.pety_v3_wspolne import B, BIEL, Cz, ROZ, TUSZ, barwa, malowane


# ==================================================================== pomocnicze
def _tri(a):
    """Fala trójkątna −1…1 o okresie 1."""
    return 4 * np.abs((a % 1.0) - 0.5) - 1


def _futro(m, baza, kolor, rzedy, n=11, amp=0.16, szer=0.34, moc=0.75, os_=(0.0, 0.0), gdzie=None):
    """Rzędy ząbkowanych kosmyków malowane naokoło osi pionowej (x, z) = os_: ciemniej tuż pod krawędzią rzędu."""
    def f(P, N):
        K = baza(P, N)
        x, y, z = (P / m.sk).T
        a = np.arctan2(x - os_[0], z - os_[1]) / (2 * np.pi) * n
        g = np.zeros(len(P))
        for i, y0 in enumerate(rzedy):
            d = y - (y0 + amp * _tri(a + 0.5 * (i % 2) + 0.16 * np.sin(a * 1.9 + i * 2.1)) * (1 + 0.35 * np.sin(a * 2.7 + i)))
            g = np.maximum(g, (d < 0) * B.gl(-szer, 0.0, d))
        if gdzie is not None:
            g = g * gdzie(x, y, z)
        return B.mies(K, B.hexc(kolor), moc * g)
    return f


def _rozety(m, baza, lista, kolor, srodek):
    """Cętki malowane kulami w przestrzeni: (punkt, promień, czy rozeta z jaśniejszym środkiem)."""
    def f(P, N):
        K = baza(P, N)
        Q = P / m.sk
        for p, r, rozeta in lista:
            d = np.linalg.norm(Q - p, axis=1) / r
            K = B.mies(K, B.hexc(kolor), B.gl(1.08, 0.94, d))
            if rozeta:
                K = B.mies(K, B.hexc(srodek), B.gl(0.56, 0.44, d))
        return K
    return f


def _krzywa(m, pkt, r, ile=9, k=0.1):
    """Ogon albo trąba po gładkiej krzywej przez punkty (łańcuch kapsuł)."""
    C, R = B.catmull(pkt, ile), B.catmull(r, ile)[:, 0]
    return _lancuch(m, [tuple(c) for c in C], [max(float(x), 0.03) for x in R], k=k)


def _wzdluz(m, pkt, ile=60):
    """P → długość łuku (jednostki robocze) najbliższego punktu krzywej: wspólna miara pasków dla kilku kości ogona."""
    C = B.catmull(pkt, ile)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])

    def f(P):
        Q = P / m.sk
        naj, wyn = np.full(len(Q), 1e9), np.zeros(len(Q))
        for i in range(len(C) - 1):
            d = C[i + 1] - C[i]
            t = np.clip((Q - C[i]) @ d / (d @ d), 0, 1)
            e = ((Q - C[i] - t[:, None] * d) ** 2).sum(1)
            w = e < naj
            naj[w], wyn[w] = e[w], L[i] + t[w] * (L[i + 1] - L[i])
        return wyn
    return f, float(L[-1])


def _kreski(m, f, lista, grub, kolor, kier=(0, 0, -1), moc=1.0):
    """Krótkie kreski (kępki futra) na dowolnej stronie bryły: lista = [[(x, y, z), …], …], promień w stronę kier."""
    return [B.kreska([B.na_powierzchni(f, m.v(p), kier)[0] for p in pkt], grub * m.sk, kolor, moc) for pkt in lista]


def _ptaszki(m, f, miejsca, r, grub, kolor, kier=(0, 0, -1), moc=0.9):
    """Kępki futra „v” w miejscach (x, y, z)."""
    return _kreski(m, f, [[(x - r, y + r * 0.5, z), (x, y - r * 0.5, z), (x + r, y + r * 0.5, z)] for x, y, z in miejsca], grub, kolor, kier, moc)


def _romb(m, c, s, rot, jasny, sredni, ciemny):
    """Kryształ-romb z malowanymi fasetami (przód w stronę lokalnego Z)."""
    R = B.obr(*rot) @ B.obr(0, 0, 45)
    pole = B.blok(m.v(c), m.v(s), min(s) * 0.16 * m.sk, R)

    def f(P, N):
        q = (P / m.sk - np.array(c, float)) @ B.obr(*rot)
        a, b = q[:, 0], q[:, 1]
        K = np.where((b > 0)[:, None], np.where((a < 0)[:, None], B.hexc(jasny), B.hexc(sredni)),
                     np.where((a < 0)[:, None], B.hexc(sredni), B.hexc(ciemny)))
        h = s[0] * 0.707
        K = B.mies(K, B.hexc(jasny), B.gl(0.5, 0.44, (np.abs(a) + np.abs(b)) / h) * 0.8)
        return B.mies(K, np.ones(3), B.gl(1.0, 0.7, np.hypot((a + h * 0.2) / (h * 0.14), (b - h * 0.25) / (h * 0.14))))
    return pole, f


def _lapa(m, zn, x, z, ry, rl, kol_n, kol_l, tri=180, palec=None, cien="3A2430", gora=2.1, prog=0.9, wys=0.72, szer=1.18, dl=1.45, dekor=None):
    """Noga czworonoga z łapą: jedna bryła (kapsuła + zaokrąglony klocek), łapa w innym kolorze, dwie kreski palców."""
    s = m.sk
    noga = m.kapsula((zn * x, gora, z), (zn * x, 0.7, z + 0.06), ry, rl)
    lapa = m.kostka((zn * x, wys / 2, z + 0.2), (szer, wys, dl), wys * 0.46)

    def skora(P, N):
        K = np.tile(B.hexc(kol_n), (len(P), 1))
        return B.mies(K, B.hexc(kol_l), B.gl(prog, prog - 0.14, P[:, 1] / s))
    if dekor:
        skora = dekor(skora)
    palce = [m.kreska(lapa, [(zn * x + d, 0.14), (zn * x + d, wys * 0.6)], 0.05, palec, z=z) for d in (-0.2, 0.2)] if palec else []
    return B.suma(noga, lapa, k=0.2 * s), malowane(skora, *palce)


# ==================================================================== 1. WHISTLE PUP
def swistaczek(m):
    s = m.sk
    FU, FU_C, JAS, LAP, CH, CH_C, CIEN = "A56C3C", "85522C", "E3B77E", "74482A", "E0303A", "A81C2C", "4E2A22"
    tl = B.suma(m.kula((0, 2.85, -0.2), (4.0, 4.4, 3.7)), m.kula((0, 1.85, -0.1), (4.6, 2.9, 3.95)), k=0.4 * s)

    def cialo(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(FU), (len(P), 1))
        K = B.mies(K, B.hexc(FU_C), B.gl(-0.35, -1.2, z) * B.gl(1.75, 1.1, np.abs(x)))                  # ciemniejszy płaszcz na plecach
        return B.mies(K, B.hexc(JAS), B.gl(1.06, 0.94, np.hypot(x / 1.42, (y - 2.0) / 1.7)) * (z > 0.3))
    kepki = _ptaszki(m, tl, [(0, 3.5, 0), (-0.75, 3.05, 0), (0.75, 3.05, 0), (0, 2.55, 0), (-0.95, 2.1, 0), (0.95, 2.1, 0)], 0.2, 0.055, "5E3820")
    m.b("Tulow", "Tulow", [(tl, malowane(cialo, *kepki))], tri=520, cien=CIEN, moc=0.35)

    obroza = m.obrocony(m.plyta((0, 4.3, 0.12), (3.55, 0.75, 3.35), n=2.2, faza=0.34), (0, 4.3, 0.12), (-8, 0, 0))
    rog = m.obrocony(m.kostka((0, 3.98, 1.52), (1.75, 1.75, 0.42), 0.16), (0, 3.98, 1.52), (-17, 0, 45))
    ogonki = []
    for dy, dz in ((0.55, -0.1), (-0.5, 0.05)):
        ws = m.wstega([(-1.72, 4.3, 0.85), (-2.25, 4.3 + dy * 0.75, 0.85 + dz), (-2.95, 4.3 + dy * 1.1, 0.8 + dz)], (0.16, 0.42, 0.1), (0.16, 0.17, 0.07), n=(0.35, 0, 1))
        ogonki.append(Cz(ws, CH, 0.02))
    m.b("Chusta", "Tulow", [(obroza, barwa(CH)), Cz(rog, _polysk(m, barwa(CH), (-0.35, 3.75, 1.95), 0.12, 0.3, "FF7A76", 0.55), 0.08)] + ogonki
        + [Cz(m.kula((-1.75, 4.3, 0.88), (0.68, 0.66, 0.66)), CH_C, 0.02)], tri=560, h=0.022, cien="5A0C1C", moc=0.35)

    gl = m.kostka((0, 5.85, 0.35), (4.15, 3.55, 3.5), 1.45)
    pysk = m.kula((0, 5.0, 1.75), (2.5, 1.6, 1.75))
    glp = B.suma(gl, pysk, k=0.2 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(FU), (len(P), 1))
        K = B.mies(K, B.hexc(FU_C), B.gl(0.0, -0.9, z) * B.gl(1.5, 0.9, np.abs(x)))
        return B.mies(K, B.hexc(JAS), B.gl(1.06, 0.94, np.hypot(x / 1.28, (y - 4.92) / 0.82)) * (z > 1.0))
    uszy = []
    for zn in (1, -1):
        ucho = m.kula((zn * 1.5, 7.35, 0.1), (1.35, 1.35, 0.85), (0, 0, zn * -18))
        uszy.append(Cz(ucho, malowane(barwa(FU), m.plama(ucho, zn * 1.52, 7.36, 0.38, 0.38, "FF93A6", z=0.1)), 0.06))
    kepki = _ptaszki(m, gl, [(0, 6.6, 0), (-0.6, 6.05, 0), (0.6, 6.05, 0), (0, 5.4, 0)], 0.2, 0.055, "5E3820")
    m.b("Glowa", "Glowa", [(glp, malowane(mordka, *_rumience(m, glp, 1.62, 5.35, 0.36, 0.24), *kepki, *m.usmiech(glp, 4.98, 0.78, 0.085, "4A2618")))] + uszy,
        tri=1180, h=0.028, uv=1.45, cien=CIEN, moc=0.35)
    m.b("Nos", "Glowa", [(m.kula((0, 5.55, 2.52), (0.88, 0.58, 0.5)), _polysk(m, barwa("4A2A1C"), (-0.16, 5.68, 2.74), 0.15, 0.08, "C49A80"))],
        tri=80, h=0.013, cien="1A0A04", polysk=0.3)
    m.oczy(gl, 0.98, 6.2, 0.57, 0.7, "8A5A34", FU)

    # biały gwizdek w pyszczku: okrągła komora bokiem do widza i ustnik w kąciku ust
    c = np.array((0.84, 4.44, 2.64))
    M_ = B.obr(0, 20, 0)
    komora = m.obrocony(m.walec(c, 0.9, 0.52, (90, 0, 0), faza=0.12), c, (0, 20, 0))
    ustnik = m.obrocony(m.kostka(c + (-0.42, 0.3, 0), (1.1, 0.38, 0.5), 0.1), c, (0, 20, 0))

    def gwizdek(P, N):
        q = (P / s - c) @ M_
        K = np.tile(B.hexc("F8FAFF"), (len(P), 1))
        K = B.mies(K, B.hexc("AEB8D4"), 0.9 * B.gl(-0.1, -0.42, q[:, 1]))
        przod = q[:, 2] > 0.1
        K = B.mies(K, B.hexc("AEB8D4"), B.gl(0.05, 0.02, np.abs(np.hypot(q[:, 0], q[:, 1]) - 0.33)) * przod)
        otwor = B.gl(0.24, 0.2, np.abs(q[:, 0] + 0.16)) * B.gl(0.09, 0.06, np.abs(q[:, 1] - 0.33))
        return B.mies(K, B.hexc("2A2638"), np.maximum(otwor * przod, B.gl(0.2, 0.16, np.abs(q[:, 0] + 0.1)) * (q[:, 1] > 0.42)))
    m.b("Gwizdek", "Glowa", [(B.suma(komora, ustnik, k=0.03 * s), gwizdek)], tri=210, h=0.013, uv=1.8, cien="6A7090", moc=0.35, polysk=0.35)

    for zn, st in ((1, "L"), (-1, "P")):
        reka = m.kapsula((zn * 1.72, 3.8, 0.75), (zn * 1.25, 3.0, 1.62), 0.55, 0.42)
        dlon = m.kostka((zn * 1.08, 2.82, 1.78), (0.86, 0.76, 0.84), 0.33)
        palce = [m.kreska(dlon, [(zn * 1.08 + d, 2.55), (zn * 1.08 + d, 2.82)], 0.045, "3E2214", z=1.7) for d in (-0.15, 0.15)]
        m.b("Reka" + st, "Reka" + st, [(reka, FU), Cz(dlon, malowane(barwa(LAP), *palce), 0.05)], tri=230, h=0.02, cien=CIEN)
        udo = m.kula((zn * 1.45, 1.02, 0.35), (1.85, 1.65, 2.1))
        stopa = m.kostka((zn * 1.32, 0.35, 1.28), (1.3, 0.68, 1.62), 0.33)
        palce = [m.kreska(stopa, [(zn * 1.32 + d, 0.14), (zn * 1.32 + d, 0.46)], 0.05, "3E2214", z=1.35) for d in (-0.22, 0.22)]
        m.b("Noga" + st, "Noga" + st, [(udo, FU), Cz(stopa, malowane(barwa(LAP), *palce), 0.06)], tri=250, h=0.024, cien=CIEN)

    def kitka(P, N):
        z = P[:, 2] / s
        return B.mies(np.tile(B.hexc(FU_C), (len(P), 1)), B.hexc("4A2C1C"), B.gl(-2.75, -2.95, z + 0.08 * _tri(P[:, 0] / s * 2.2)))
    m.b("Ogon", "Ogon", [(_krzywa(m, [(0, 0.95, -1.75), (0, 0.95, -2.5), (0, 1.22, -3.1), (0, 1.5, -3.5)], (0.42, 0.56, 0.52, 0.3), 7), kitka)],
        tri=190, h=0.024, cien=CIEN)


# ==================================================================== 2. CLOUD LAMB
def owieczka_chmurka(m):
    s = m.sk
    TW, TW_J, NOGI, KOP, BI, CIEN = "6E5C96", "8472AC", "5E4E86", "362A54", "FBFCFF", "2A1E48"
    WELNA = "8C94D8"
    brz = m.kula((0, 2.85, -0.6), (3.3, 2.4, 4.1))
    obroza = m.walec((0, 3.5, 1.45), 2.45, 0.5, (-38, 0, 0), faza=0.2)
    m.b("Tulow", "Tulow", [(brz, barwa("D9DEF8")), Cz(obroza, "8A44C8", 0.01)], tri=300, cien=WELNA)
    ZL, ZL_C = "FFC22E", "B87410"
    dz = B.suma(m.kula((0, 2.78, 2.42), (0.95, 0.95, 0.95)), m.walec((0, 2.42, 2.42), 1.14, 0.3, faza=0.12), k=0.12 * s)

    def dzwonek(P, N):
        y = P[:, 1] / s
        K = np.tile(B.hexc(ZL), (len(P), 1))
        K = B.mies(K, B.hexc(ZL_C), B.gl(0.05, 0.025, np.abs(y - 2.6)))
        return B.mies(K, B.hexc("FFF0B8"), B.gl(1.0, 0.7, np.linalg.norm(P / s - (-0.24, 2.92, 2.8), axis=1) / 0.16))
    m.b("Dzwonek", "Tulow", [(dz, dzwonek), Cz(m.kula((0, 2.2, 2.44), (0.34, 0.34, 0.34)), "7A4A1E"), Cz(m.torus((0, 3.26, 2.4), 0.13, 0.07, (0, 0, 90)), ZL_C)],
        tri=240, h=0.014, uv=1.4, cien="7A4A08", moc=0.35, polysk=0.3)

    # wełna: jedna gładka chmura z dużych kłębków
    C, S = (0, 3.3, -0.65), (3.9, 3.1, 4.7)
    klebki = [m.kula(C, S)]
    for w, azy, r in ((-14, (52, 92, 132, 180, -132, -92, -52), 1.95), (26, (0, 42, 84, 126, 180, -126, -84, -42), 2.0), (62, (30, 100, 180, -100, -30), 1.85)):
        for i, az in enumerate(azy):
            q = 1.0 if i % 2 else 0.92
            klebki.append(m.kula(_elip(C, (S[0] * 0.8, S[1] * 0.8, S[2] * 0.84), az, w), (r * q, r * q * 0.95, r * q)))
    chm = B.suma(*klebki, k=0.09 * s)
    luki = []
    for az, w in ((78, 4), (108, 30), (140, 2), (-78, 4), (-108, 30), (-140, 2), (180, 16), (160, 44), (-160, 44), (90, 56), (-90, 56)):
        k = (math.sin(math.radians(az)) * math.cos(math.radians(w)), math.sin(math.radians(w)), math.cos(math.radians(az)) * math.cos(math.radians(w)))
        bok = (math.cos(math.radians(az)), 0.0, -math.sin(math.radians(az)))
        pk = []
        for t in np.linspace(-1, 1, 5):
            p = (np.array(C) + np.array(bok) * t * 0.5 + np.array((0, 0.26 * t * t - 0.13, 0)))
            pk.append(B.na_powierzchni(chm, m.v(p), k)[0])
        luki.append(B.kreska(pk, 0.07 * s, "A9B4EE", 0.9))
    m.b("Welna", "Welna", [(chm, malowane(B.cien_dolu(barwa(BI), "C3CAF6", 0.8), *luki))], tri=1500, h=0.03, uv=1.2, cien=WELNA, moc=0.6)

    gl = m.kostka((0, 4.72, 2.35), (3.0, 2.95, 2.75), 1.2)
    pysk = m.kula((0, 3.95, 3.2), (2.1, 1.5, 1.6))
    glp = B.suma(gl, pysk, k=0.35 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(TW), (len(P), 1))
        return B.mies(K, B.hexc(TW_J), 0.8 * B.gl(1.15, 0.75, np.hypot(x / 0.95, (y - 3.95) / 0.62)) * (z > 2.6))
    CZ = "241636"
    nos = [m.kreska(glp, [(zn * 0.3, 4.42), (zn * 0.12, 4.28), (0, 4.2)], 0.085, CZ, z=2.6) for zn in (1, -1)]
    nos += [m.kreska(glp, [(0, 4.22), (0, 4.08), (0, 3.94)], 0.075, CZ, z=2.6, zwez=False)]
    cz = [(glp, malowane(mordka, *_rumience(m, glp, 1.12, 4.3, 0.3, 0.2, z=2.35), *nos, *m.usmiech(glp, 3.86, 0.72, 0.075, CZ, z=2.6)))]
    for zn in (1, -1):
        ucho = m.kula((zn * 1.85, 4.98, 2.0), (1.75, 0.8, 1.05), (0, 0, zn * -28))
        cz.append(Cz(ucho, malowane(barwa(TW), m.plama(ucho, zn * 1.95, 4.92, 0.55, 0.2, "FF93A8", z=2.0, obrot=zn * -28)), 0.05))
    m.b("Glowa", "Glowa", cz, tri=850, h=0.026, uv=1.5, cien=CIEN, moc=0.35)
    m.oczy(gl, 0.75, 4.98, 0.44, 0.55, "B57CFF", TW, z=2.35)
    grz = B.suma(*[m.kula(p, (r, r * 0.9, r)) for p, r in (((0, 6.35, 2.3), 1.45), ((0.78, 6.08, 2.35), 1.2), ((-0.78, 6.08, 2.35), 1.2), ((0.42, 6.0, 3.0), 0.95),
                                                           ((-0.42, 6.0, 3.0), 0.95), ((0.62, 5.95, 1.55), 1.2), ((-0.62, 5.95, 1.55), 1.2))], k=0.07 * s)
    m.b("Grzywka", "Glowa", [(grz, B.cien_dolu(barwa(BI), "C3CAF6", 0.8))], tri=480, h=0.024, cien=WELNA, moc=0.6)

    for zn, st in ((1, "L"), (-1, "P")):
        for para, z in (("Przod", 0.85), ("Tyl", -2.05)):
            noga = m.kapsula((zn * 1.05, 2.0, z), (zn * 1.05, 0.62, z), 0.43, 0.43)
            kop = m.kostka((zn * 1.05, 0.29, z + 0.1), (1.0, 0.58, 1.12), 0.26)
            rac = m.kreska(kop, [(zn * 1.05, 0.08), (zn * 1.05, 0.46)], 0.05, "1A1030", z=z, zwez=False)
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(noga, NOGI), Cz(kop, malowane(barwa(KOP), rac), 0.02)], tri=170, h=0.02, cien=CIEN)
    og = B.suma(m.kula((0, 3.5, -3.15), (1.1, 1.05, 1.05)), m.kula((0.28, 3.72, -3.42), (0.8, 0.8, 0.8)), m.kula((-0.26, 3.62, -3.45), (0.8, 0.8, 0.8)), k=0.06 * s)
    m.b("Ogon", "Ogon", [(og, B.cien_dolu(barwa(BI), "C3CAF6", 0.8))], tri=160, h=0.022, cien=WELNA, moc=0.55)


# ==================================================================== 3. SCARF PANDA
def pandka(m):
    s = m.sk
    RD, RD_J, RD_C, BI, CI, CI_J, CIEN = "DB5A22", "F0823C", "AE3E14", "FFF6EA", "4E241C", "7A3A2A", "5A1E18"
    NI, NI_J, NI_C = "2F86DE", "62B4F6", "1C5AA8"
    tl = m.kula((0, 2.65, -1.0), (3.4, 2.8, 4.8))

    def cialo(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(RD), (len(P), 1))
        K = B.mies(K, B.hexc(RD_C), B.gl(0.8, 0.35, np.abs(x)) * B.gl(3.0, 3.5, y) * 0.8)                # ciemniejsza pręga grzbietu
        return B.mies(K, B.hexc(CI), B.gl(2.05, 1.75, y + 0.1 * _tri(np.arctan2(x, z + 1.0) * 3.2)))
    kepki = _ptaszki(m, tl, [(0.55, 2.9, 0), (-0.55, 2.9, 0), (1.0, 2.5, 0), (-1.0, 2.5, 0)], 0.2, 0.055, "8E3010")
    m.b("Tulow", "Tulow", [(tl, malowane(cialo, *kepki))], tri=480, cien=CIEN, moc=0.35)

    gl = m.kostka((0, 5.03, 1.25), (4.7, 3.6, 3.65), 1.68)
    pysk = m.kula((0, 4.12, 2.65), (2.1, 1.4, 1.6))
    glp = B.suma(gl, pysk, k=0.2 * s)

    def mordka(P, N):
        x, y, z = (P / s).T
        ax = np.abs(x)
        K = np.tile(B.hexc(RD), (len(P), 1))
        K = B.mies(K, B.hexc(RD_C), B.gl(0.75, 0.3, ax) * B.gl(1.0, 0.2, z) * 0.7)
        b = np.sqrt(((ax - 2.05) / 0.85) ** 2 + ((y - 4.25) / 0.72) ** 2 + ((z - 1.85) / 0.85) ** 2) + 0.1 * _tri(np.arctan2(z - 1.85, y - 4.25) * 1.3)
        K = B.mies(K, B.hexc(BI), B.gl(1.06, 0.94, b))                                                   # biały policzek z ząbkami
        u, v = (ax - 1.42) * 0.96 + (y - 4.35) * 0.28, -(ax - 1.42) * 0.28 + (y - 4.35) * 0.96
        K = B.mies(K, B.hexc(CI_J), B.gl(1.05, 0.94, np.hypot(u / 0.42, v / 1.05)) * (z > 1.2))          # ciemna łza od oka do szczęki
        K = B.mies(K, B.hexc(BI), B.gl(1.05, 0.94, np.hypot(x / 1.12, (y - 4.02) / 0.8)) * (z > 1.6))
        return B.mies(K, B.hexc(BI), B.gl(1.06, 0.92, np.hypot((ax - 0.98) / 0.42, (y - 6.12) / 0.24)) * (z > 1.0))
    uszy = []
    for zn in (1, -1):
        ws = m.wstega([(zn * 1.35, 6.0, 0.85), (zn * 1.82, 6.75, 0.85), (zn * 2.2, 7.5, 0.8)], (0.95, 0.82, 0.06), (0.42, 0.36, 0.08), n=(0, 0, 1))

        def ucho(P, N, ws=ws):
            t, u, _v = ws.param(P)
            K = np.tile(B.hexc(BI), (len(P), 1))
            K = B.mies(K, B.hexc(RD_J), B.gl(0.62, 0.45, np.abs(u)) * B.gl(0.8, 0.66, t) * (N[:, 2] < -0.2))
            return B.mies(K, B.hexc(CI_J), B.gl(0.64, 0.54, np.abs(u)) * B.gl(0.82, 0.74, t) * (N[:, 2] > 0.25))
        uszy.append(Cz(ws, ucho, 0.05))
    kepki = _ptaszki(m, gl, [(0.7, 5.5, 0), (-0.7, 5.5, 0), (0, 5.0, 0), (1.2, 4.7, 0), (-1.2, 4.7, 0)], 0.22, 0.055, "8E3010")
    m.b("Glowa", "Glowa", [(glp, malowane(mordka, *kepki, *m.usmiech(glp, 3.95, 0.72, 0.085, "3A1A14", z=1.6)))] + uszy, tri=1200, h=0.028, uv=1.5,
        cien=CIEN, moc=0.35)
    m.b("Nos", "Glowa", [(m.kula((0, 4.5, 3.36), (0.8, 0.54, 0.46)), _polysk(m, barwa("3A1A1A"), (-0.15, 4.62, 3.56), 0.14, 0.08, "B07A70"))],
        tri=80, h=0.013, cien="1A0A08", polysk=0.3)
    m.oczy(gl, 1.02, 5.2, 0.58, 0.72, "8A4A22", RD, z=1.25)

    petla = m.obrocony(m.plyta((0, 3.85, 0.55), (3.55, 1.0, 3.35), n=2.2, faza=0.46), (0, 3.85, 0.55), (-22, 0, 0))

    def zwoje(P, N):
        x, y, z = (P / s).T
        h = (y - 3.85) * 0.93 + (z - 0.55) * 0.37
        a = np.arctan2(x, z - 0.55)
        return B.mies(np.tile(B.hexc(NI), (len(P), 1)), B.hexc(NI_C), 0.9 * B.gl(0.075, 0.035, np.abs(h - 0.14 * np.sin(a * 3 + 0.8))))
    cz = [(petla, zwoje)]
    for c, rot, dl in (((1.05, 2.78, 1.72), (-10, 0, 8), 2.15), ((-0.75, 3.55, -1.0), (62, 0, -14), 1.95)):
        R = B.obr(*rot)
        c = np.array(c)

        def koniec(P, N, c=c, R=R, dl=dl):
            q = (P / s - c) @ R
            K = np.tile(B.hexc(NI), (len(P), 1))
            for y0 in (-0.62, -0.28):
                K = B.mies(K, B.hexc(NI_J), B.gl(0.12, 0.08, np.abs(q[:, 1] - y0)))
            return B.mies(K, B.hexc(NI_C), 0.8 * B.gl(0.05, 0.02, np.abs(q[:, 0] - 0.12)) * B.gl(0.0, 0.4, q[:, 1]))
        cz.append(Cz(m.kostka(c, (0.92, dl, 0.36), 0.14, rot), koniec, 0.03))
        for dx in (-0.31, 0.0, 0.31):
            cz.append(Cz(m.kapsula(c + R @ np.array((dx, -dl / 2 + 0.05, 0)), c + R @ np.array((dx, -dl / 2 - 0.26, 0)), 0.12, 0.09), NI_J, 0.02))
    m.b("Szalik", "Szalik", cz, tri=620, h=0.022, uv=1.2, cien="0E2E6A", moc=0.35)

    for zn, st in ((1, "L"), (-1, "P")):
        for para, z in (("Przod", 0.45), ("Tyl", -2.45)):
            pole, kol = _lapa(m, zn, 0.95, z, 0.52, 0.48, CI, "5E2C22", palec="260E0A", gora=1.95, wys=0.64, szer=1.12, dl=1.38)
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(pole, kol)], tri=175, h=0.022, cien="1E0A0C", moc=0.3)

    droga = [(0, 2.55, -3.05), (0, 2.85, -3.75), (0, 3.3, -4.4), (0, 4.0, -4.85), (0, 4.8, -4.95), (0, 5.65, -4.75)]
    mi, _L = _wzdluz(m, droga)

    def pregi(P, N):
        x, y, z = (P / s).T
        l = mi(P) + 0.05 * _tri(np.arctan2(x, y - 3.0 + z * 0.3) * 1.9)
        K = np.tile(B.hexc(RD_J), (len(P), 1))
        f = ((l - 0.75) / 0.86) % 1.0
        K = B.mies(K, B.hexc("9A3616"), B.gl(0.26, 0.2, np.abs(f - 0.5)) * (l > 0.75))
        return B.mies(K, B.hexc(CI), B.gl(3.45, 3.6, l))
    m.b("Ogon", "Ogon", [(_krzywa(m, droga[:4], (0.62, 0.95, 0.98, 0.93), 8), pregi)], tri=300, h=0.028, cien=CIEN, moc=0.3)
    m.b("OgonKoniec", "OgonKoniec", [(_krzywa(m, [(0, 3.75, -4.72)] + droga[3:], (0.9, 0.93, 0.88, 0.5), 8), pregi)], tri=280, h=0.028, cien=CIEN, moc=0.3)


# ==================================================================== 4. FROSTPAW LEOPARD
def irbis(m):
    s = m.sk
    FU, FU_J, CET, CET_S, BI, LAP, CIEN = "CBD3E6", "E4E9F6", "565C80", "9AA4C4", "FFFFFF", "DDF5FF", "4A5080"
    LOD, LOD_J, LOD_C = "6CCBF6", "D6F6FF", "2F96DC"
    C, S = (0, 2.55, -0.9), (3.2, 2.7, 4.8)
    tl = m.kula(C, S)
    lista = [(_elip(C, S, zn * az, w), r, r >= 0.3) for zn in (1, -1) for az, w, r in
             ((62, 34, 0.32), (92, 8, 0.36), (98, 44, 0.34), (124, 22, 0.38), (150, 44, 0.33), (152, 4, 0.31), (70, 4, 0.22), (112, -14, 0.24), (140, -16, 0.2),
              (78, 24, 0.16), (108, 28, 0.15))] + [(_elip(C, S, 180, w), r, r >= 0.3) for w, r in ((66, 0.34), (24, 0.34))] + [((0, 3.9, -0.2), 0.3, True)]

    def cialo(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(FU), (len(P), 1))
        K = B.mies(K, B.hexc(BI), B.gl(1.75, 1.35, y))
        return B.mies(K, B.hexc(BI), B.gl(1.05, 0.9, np.hypot(x / 1.0, (y - 2.0) / 1.15)) * (z > 0.2))
    m.b("Tulow", "Tulow", [(tl, _rozety(m, cialo, lista, CET, CET_S))], tri=520, h=0.026, uv=1.2, cien=CIEN, moc=0.35)

    gl = m.kostka((0, 4.92, 1.35), (4.75, 3.85, 3.85), 1.55)
    pysk = B.suma(m.kula((0.5, 4.0, 2.75), (1.5, 1.2, 1.35)), m.kula((-0.5, 4.0, 2.75), (1.5, 1.2, 1.35)), k=0.15 * s)
    glp = B.suma(gl, pysk, k=0.15 * s)
    cg = [((x * zn, y, z), r, r >= 0.28) for zn in (1, -1) for x, y, z, r in
          ((0.75, 6.45, 2.85, 0.19), (1.55, 6.35, 2.55, 0.17), (2.05, 5.95, 2.35, 0.15), (2.38, 5.35, 1.9, 0.22), (2.36, 4.75, 1.5, 0.18),
           (2.42, 5.5, 0.9, 0.28), (2.3, 4.4, 0.6, 0.24), (2.0, 6.55, 0.2, 0.28), (0.75, 6.85, 1.2, 0.24), (1.9, 5.4, -0.35, 0.32),
           (1.0, 6.05, -0.5, 0.3), (1.0, 4.6, -0.55, 0.31))]
    cg += [((0, 5.35, -0.58), 0.33, True), ((0, 6.85, 0.5), 0.28, True), ((0, 6.8, 1.9), 0.18, False)]

    def mordka(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(FU), (len(P), 1))
        r = np.minimum(np.hypot((np.abs(x) - 0.6) / 1.05, (y - 3.98) / 0.78), np.hypot(x / 1.4, (y - 3.3) / 0.6))
        return B.mies(K, B.hexc(BI), B.gl(1.08, 0.92, r) * (z > 1.4))
    wasy = [m.kreska(glp, [(zn * 1.3, y0), (zn * 1.72, y1), (zn * 2.05, y2)], 0.045, "8C96B4", z=1.4) for zn in (1, -1) for y0, y1, y2 in
            ((4.16, 4.24, 4.24), (3.86, 3.8, 3.7))]
    romb, faset = _romb(m, (0, 6.12, 3.08), (0.86, 0.86, 0.5), (-14, 0, 0), LOD_J, LOD, LOD_C)
    m.b("Glowa", "Glowa", [(glp, malowane(_rozety(m, mordka, cg, CET, CET_S), *_rumience(m, glp, 1.85, 4.35, 0.36, 0.24, z=1.35), *wasy,
                                          *m.usmiech(glp, 3.88, 0.82, 0.085, "2A2440", z=1.4)))], tri=950, h=0.028, uv=1.5, cien=CIEN, moc=0.35)
    m.b("Krysztal czola", "Glowa", [(romb, faset)], tri=90, h=0.014, uv=1.8, cien="1E5A9A", moc=0.25, polysk=0.3)
    m.b("Nos", "Glowa", [(m.kula((0, 4.4, 3.34), (0.74, 0.5, 0.44)), _polysk(m, barwa("F07E98"), (-0.14, 4.5, 3.54), 0.13, 0.07))], tri=70, h=0.013, cien="8A2A48")
    m.oczy(gl, 1.12, 5.2, 0.64, 0.78, "2FA8F0", FU, z=1.35)

    for zn, st in ((1, "L"), (-1, "P")):
        ucho = m.kula((zn * 1.62, 6.55, 0.9), (1.6, 1.65, 0.95), (0, 0, zn * -22))

        def ucho_kol(P, N):
            K = np.tile(B.hexc(FU), (len(P), 1))
            return B.mies(K, B.hexc(CET), B.gl(0.0, -0.3, N[:, 2]))
        m.b("Ucho" + st, "Ucho" + st, [(ucho, malowane(ucho_kol, m.plama(ucho, zn * 1.6, 6.5, 0.46, 0.48, "FF93A8", z=0.9)))], tri=170, h=0.022, cien=CIEN, moc=0.3)
        for para, z in (("Przod", 0.5), ("Tyl", -2.35)):
            plam = [((zn * 1.42, 1.62, z), 0.2, False), ((zn * 1.38, 1.18, z - 0.3), 0.17, False), ((zn * 0.9, 1.5, z + 0.52), 0.16, False),
                    ((zn * 1.15, 1.5, z - 0.5), 0.17, False)]
            pole, kol = _lapa(m, zn, 0.9, z, 0.53, 0.48, FU, LAP, palec="6FA6CC", wys=0.74, szer=1.14, dl=1.32, dekor=lambda f, plam=plam: _rozety(m, f, plam, CET, CET_S))
            m.b("Lapa%s %s" % (para, st), "Lapa%s%s" % (para, st), [(pole, kol)], tri=185, h=0.022, cien=CIEN, moc=0.3)

    droga = [(0, 2.55, -2.9), (0, 2.55, -4.0), (0, 2.88, -5.05), (0, 3.7, -5.88), (0, 4.65, -6.08), (0, 5.6, -5.65), (0, 6.35, -4.8)]
    mi, _L = _wzdluz(m, droga)
    pas = []
    for x, y, z, r in ((0.55, 2.75, -3.5, 0.24), (-0.55, 2.7, -3.9, 0.26), (0.62, 2.75, -4.55, 0.3), (-0.62, 3.0, -4.9, 0.3), (0.0, 3.4, -4.4, 0.24),
                       (0.66, 3.25, -5.45, 0.32), (-0.68, 3.7, -5.75, 0.32), (0.7, 4.1, -5.95, 0.34), (-0.74, 4.65, -6.05, 0.34), (0.0, 3.2, -6.0, 0.28),
                       (0.0, 4.3, -6.85, 0.34), (0.76, 5.0, -5.95, 0.34), (0.0, 4.6, -5.3, 0.26), (-0.76, 5.4, -5.75, 0.3), (0.0, 2.45, -5.4, 0.26)):
        pas.append(((x, y, z), r, r >= 0.28))
    ogon = _rozety(m, barwa(FU), pas, CET, CET_S)

    def ogon_kol(P, N):
        l = mi(P) + 0.12 * _tri(np.arctan2(P[:, 0], P[:, 1] - 5.4 * s) * 1.6)
        return B.mies(ogon(P, N), B.hexc(CET), B.gl(5.05, 5.2, l))
    m.b("Ogon", "Ogon", [(_krzywa(m, droga[:3], (0.5, 0.62, 0.68), 7), ogon_kol)], tri=230, h=0.024, uv=1.15, cien=CIEN, moc=0.3)
    m.b("Ogon2", "Ogon2", [(_krzywa(m, droga[2:5], (0.68, 0.73, 0.77), 7), ogon_kol)], tri=230, h=0.024, uv=1.15, cien=CIEN, moc=0.3)
    m.b("OgonKoniec", "OgonKoniec", [(_krzywa(m, droga[4:], (0.77, 0.82, 0.6), 7), ogon_kol)], tri=250, h=0.024, uv=1.15, cien=CIEN, moc=0.3)


# ==================================================================== 5. LITTLE YETI
def _sniezynka(m, c, r, kolor, rot):
    """Płatek śniegu z sześciu ramion z gałązkami — jedna gładka bryła."""
    R = B.obr(*rot)
    c = np.array(c, float)
    cz = []
    for a in range(0, 360, 60):
        d = np.array((math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0))
        cz.append(Cz(m.kapsula(c, c + R @ (d * r), 0.17 * r, 0.15 * r), kolor, 0.03))
        for b in (-1, 1):
            e = np.array((math.sin(math.radians(a + b * 52)), math.cos(math.radians(a + b * 52)), 0.0))
            cz.append(Cz(m.kapsula(c + R @ (d * r * 0.52), c + R @ (d * r * 0.52 + e * r * 0.38), 0.135 * r, 0.12 * r), kolor, 0.02))
    return cz


def yeti_maluch(m):
    s = m.sk
    SN, SN_C, GR, GR_J, GR_C, CIEN = "F4F8FF", "B9CCF2", "56628E", "6E7CAA", "38406A", "6A7CC0"
    LOD, LOD_J, LOD_C = "7FDCFF", "E0FAFF", "3AA0E8"

    def kosmyki(lista, r=0.3, k=0.1):
        """Sterczące kępki futra: (nasada, koniec)."""
        return [Cz(m.kapsula(a, b, r, 0.05), SN, k) for a, b in lista]

    C, S = (0, 3.4, -0.25), (5.0, 4.6, 4.2)
    tl = m.kula(C, S)
    fut = _futro(m, B.cien_dolu(barwa(SN), "BCCBF6", 0.7), SN_C, (1.9, 2.75, 3.6, 4.4, 5.1), n=12, amp=0.2, szer=0.42, moc=0.8, os_=(0, -0.25),
                 gdzie=lambda x, y, z: B.gl(1.5, 0.6, z) + 0.0 * x)
    kep = []
    for az in (60, 95, 130, 165, -60, -95, -130, -165):                                                # postrzępiony dół i ramiona
        a = _elip(C, (4.5, 4.1, 3.7), az, -24)
        b = _elip(C, (5.35, 4.9, 4.55), az, -38)
        kep.append((a, b))
    for az in (150, 180, -150):
        kep.append((_elip(C, (4.4, 4.0, 3.6), az, 18), _elip(C, (5.5, 4.9, 4.7), az, 6)))
    m.b("Tulow", "Tulow", [(tl, fut)] + kosmyki(kep), tri=880, h=0.032, uv=1.15, cien=CIEN, moc=0.5)

    # wisior: sznurek i turkusowy kryształ
    zc = float(m.punkt(tl, 0, 2.75)[0][2] / s)
    cz = []
    for zn in (1, -1):
        pk = [m.punkt(tl, x * zn, y)[0] / s + (0, 0, 0.03) for x, y in ((1.75, 4.3), (1.3, 3.85), (0.75, 3.45), (0.26, 3.2))]
        cz += [Cz(_lancuch(m, [tuple(p) for p in pk], [0.1] * 4), GR_C, 0.0), Cz(m.kula(pk[-1], (0.34, 0.34, 0.34)), GR, 0.01)]
    romb, faset = _romb(m, (0, 2.68, zc + 0.1), (1.0, 1.0, 0.52), (4, 0, 0), "B8FFF2", "2FE3D0", "12A8AC")
    m.b("Krysztal", "Tulow", [Cz(romb, faset)] + cz, tri=330, h=0.016, uv=1.6, cien="0E4A5A", moc=0.3, polysk=0.3)

    gl = m.kostka((0, 5.47, 1.15), (3.95, 3.55, 3.4), 1.68)
    buz = m.kula((0, 5.1, 2.0), (3.3, 2.75, 2.0))
    glp = B.suma(gl, buz, k=0.06 * s)
    futg = _futro(m, B.cien_dolu(barwa(SN), "BCCBF6", 0.6), SN_C, (4.6, 5.4, 6.2), n=11, amp=0.19, szer=0.4, moc=0.75, os_=(0, 1.15),
                  gdzie=lambda x, y, z: B.gl(1.6, 0.9, z))

    def twarz(P, N):
        x, y, z = (P / s).T
        a = np.arctan2(x, y - 5.08) / (2 * np.pi)
        r = np.hypot(x / 1.52, (y - 5.1) / 1.28) + 0.055 * _tri(a * 11 + 0.12 * np.sin(a * 19))
        K = B.mies(futg(P, N), B.hexc(GR), B.gl(1.03, 0.97, r) * (z > 1.7))
        return B.mies(K, B.hexc(GR_J), 0.7 * B.gl(1.0, 0.4, np.hypot(x / 0.85, (y - 4.75) / 0.5)) * (z > 1.7))
    grz = [((0, 6.9, 1.3), (0.0, 7.65, 1.75)), ((0.5, 6.85, 1.1), (0.75, 7.55, 1.4)), ((-0.5, 6.85, 1.1), (-0.8, 7.5, 1.5)), ((0.1, 6.9, 0.7), (0.3, 7.6, 0.6)),
           ((1.75, 4.7, 1.3), (2.18, 4.36, 1.75)), ((-1.75, 4.7, 1.3), (-2.18, 4.36, 1.75)), ((1.8, 5.4, 1.0), (2.28, 5.05, 1.3)), ((-1.8, 5.4, 1.0), (-2.28, 5.05, 1.3)),
           ((0.0, 5.0, -0.3), (0.0, 4.35, -0.85)), ((0.9, 5.1, -0.2), (1.15, 4.4, -0.7)), ((-0.9, 5.1, -0.2), (-1.15, 4.4, -0.7))]
    m.b("Glowa", "Glowa", [(glp, malowane(twarz, m.luk(glp, 4.56, 0.66, 0.17, 0.09, "1E2244", z=1.7)))] + kosmyki(grz, 0.36, 0.12), tri=1050, h=0.03, uv=1.5,
        cien=CIEN, moc=0.45)
    m.oczy(glp, 0.74, 5.34, 0.5, 0.62, "3FD0E8", GR, z=1.15)

    def lod(P, N):
        t = B.gl(-0.7, 0.8, N[:, 0] * 0.5 + N[:, 1] * 0.5 + N[:, 2] * 0.45)
        return B.paleta([B.hexc(LOD_C), B.hexc(LOD), B.hexc(LOD_J)], t)
    rogi = []
    for zn in (1, -1):
        rogi += [Cz(m.krysztal((zn * 1.3, 6.55, 0.9), (zn * 2.05, 8.3, 0.85), 0.42, 5, 3.0), lod), Cz(m.krysztal((zn * 1.35, 6.6, 1.35), (zn * 1.98, 7.45, 1.75), 0.27, 5, 2.4), lod)]
    m.b("Rogi", "Glowa", rogi, tri=260, h=0.018, uv=1.4, cien="1E5AA0", moc=0.3, polysk=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        ramie = m.kapsula((zn * 2.3, 4.2, 0.3), (zn * 2.75, 3.0, 0.6), 0.82, 0.78)
        futr = _futro(m, B.cien_dolu(barwa(SN), "BCCBF6", 0.7), SN_C, (3.35, 4.1), n=7, amp=0.16, szer=0.36, moc=0.75, os_=(zn * 2.6, 0.45))
        man = []
        for i in range(7):
            a = 2 * math.pi * i / 7
            man.append(((zn * 2.78 + math.sin(a) * 0.5, 2.85, 0.62 + math.cos(a) * 0.5), (zn * 2.86 + math.sin(a) * 0.86, 2.22, 0.72 + math.cos(a) * 0.86)))
        przed = m.kapsula((zn * 2.82, 2.7, 0.7), (zn * 2.92, 2.1, 0.85), 0.55, 0.6)
        piesc = m.kostka((zn * 2.95, 1.75, 0.95), (1.45, 1.25, 1.4), 0.5)
        palce = [m.kreska(piesc, [(zn * 2.95 + d, 1.4), (zn * 2.95 + d, 1.8)], 0.055, "222848", z=0.95) for d in (-0.32, 0.0, 0.32)]
        m.b("Reka" + st, "Reka" + st, [(ramie, futr)] + kosmyki(man, 0.27, 0.08) + [Cz(przed, GR, 0.02), Cz(piesc, malowane(barwa(GR), *palce), 0.08)],
            tri=430, h=0.026, cien=CIEN, moc=0.4)
        noga = m.kula((zn * 1.25, 1.15, -0.1), (1.75, 1.6, 1.75))
        man = []
        for i in range(7):
            a = 2 * math.pi * i / 7
            man.append(((zn * 1.25 + math.sin(a) * 0.55, 1.05, -0.05 + math.cos(a) * 0.55), (zn * 1.26 + math.sin(a) * 0.95, 0.6, -0.02 + math.cos(a) * 0.95)))
        stopa = m.kostka((zn * 1.3, 0.37, 0.4), (1.6, 0.74, 2.0), 0.33)
        plc = [Cz(m.kula((zn * 1.3 + dx, 0.36, 1.35), (0.56, 0.5, 0.56)), GR_J, 0.03) for dx in (-0.48, 0.0, 0.48)]
        m.b("Noga" + st, "Noga" + st, [(noga, B.cien_dolu(barwa(SN), "BCCBF6", 0.7))] + kosmyki(man, 0.24, 0.08) + [Cz(stopa, GR, 0.02)] + plc, tri=330, h=0.024,
            cien=CIEN, moc=0.4)

    lx, lz = 3.0, 1.95
    CZ = "2C3152"

    def szybka(P, N):
        x, y, z = (P / s).T
        a = (np.degrees(np.arctan2(x - lx, z - lz)) % 90) - 45
        K = B.paleta([B.hexc("FFB63A"), B.hexc("FFE9A8"), B.hexc("FFFBEA")], B.gl(0.42, 0.0, np.abs(y - 0.66)))
        return B.mies(K, B.hexc(CZ), B.gl(15, 11, np.abs(a)))
    lat = [(m.walec((lx, 0.67, lz), 0.74, 0.72, faza=0.04), szybka), Cz(m.walec((lx, 1.08, lz), 0.98, 0.2, faza=0.07), CZ), Cz(m.walec((lx, 1.22, lz), 0.56, 0.22, faza=0.08), CZ),
           Cz(m.walec((lx, 0.3, lz), 0.92, 0.2, faza=0.07), CZ), Cz(m.torus((lx, 1.55, lz - 0.06), 0.24, 0.075, (90, 0, 0)), "8A5A3A")]
    m.b("Latarenka", "Latarenka", lat, tri=330, h=0.014, uv=1.6, cien="14182E", moc=0.3, polysk=0.4)

    m.b("Sniezynka1", "Sniezynka1", _sniezynka(m, (2.45, 7.4, -0.4), 0.62, "BDEFFF", (0, 20, 0)), tri=250, h=0.009, bez_cienia=True, polysk=0.35)
    m.b("Sniezynka2", "Sniezynka2", _sniezynka(m, (-2.85, 6.65, 0.3), 0.5, "BDEFFF", (0, -25, 0)), tri=250, h=0.009, bez_cienia=True, polysk=0.35)


PETY = {"swistaczek": swistaczek, "owieczka_chmurka": owieczka_chmurka, "pandka": pandka, "irbis": irbis, "yeti_maluch": yeti_maluch}
PLANSZA = "gory_makieta.jpg"
NAZWY = {"swistaczek": "Whistle Pup", "owieczka_chmurka": "Cloud Lamb", "pandka": "Scarf Panda", "irbis": "Frostpaw Leopard", "yeti_maluch": "Little Yeti"}
KLATKI = {"swistaczek": ("psota", 56), "owieczka_chmurka": ("psota", 53), "pandka": ("psota", 30), "irbis": ("popis", 48), "yeti_maluch": ("popis", 64)}
ODL = {"swistaczek": 5.8, "owieczka_chmurka": 6.4, "pandka": 6.4, "irbis": 7.4, "yeti_maluch": 6.6}
ODL_GORA = {"owieczka_chmurka": 0.3, "pandka": 0.3, "irbis": 0.6, "yeti_maluch": 0.2}
