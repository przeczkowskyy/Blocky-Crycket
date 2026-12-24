# -*- coding: utf-8 -*-
"""PETY V3, kraina Lasu (leśne jajko): tylko wygląd. Kości, klipy i skala: pety_lasu_candy.py (przez pety_v3_wspolne).

Liczby to jednostki robocze z pety_lasu_candy.py (te same miejsca kości), wzór wyglądu: ikony PetyIkony2D.
Status: propozycja.
"""
import math

import numpy as np

from swiat.postacie.pety_v3_wspolne import B, BIEL, Cz, PP, ROZ, TUSZ, barwa, malowane

ZL, ZL_C = "FFC22E", "E08E14"


def _slupek(a, b, r, scian=6):
    """Graniasty słupek z ostrym czubkiem (studa): nasada, lekkie rozszerzenie, ramię pod czubkiem, szpic. Zamknięty."""
    L = float(np.linalg.norm(b - a))
    M = B.uklad((b - a) / L)
    kat = 2 * np.pi * np.arange(scian) / scian
    pier = []
    for t, rr in ((0.0, 0.85), (L - min(2.4 * r, 0.6 * L), 1.05)):
        q = np.stack([np.cos(kat) * r * rr * 1.1, np.sin(kat) * r * rr * 1.1, np.full(scian, t)], 1)
        pier.append(q)
    V = np.concatenate(pier + [[[0, 0, 0]], [[0, 0, L]]]) @ M.T + a
    F = []
    for i in range(scian):
        j = (i + 1) % scian
        F += [(i, j, scian + j), (i, scian + j, scian + i), (2 * scian, j, i), (2 * scian + 1, scian + i, scian + j)]
    F = np.array(F)
    if np.einsum("ij,ij->", V[F[:, 0]] - a, np.cross(V[F[:, 1]] - a, V[F[:, 2]] - a)) < 0:
        F = F[:, ::-1]
    return V, F


def _przez(baza, warunek, kolor):
    """Kolor tam, gdzie warunek(P) → 0…1."""
    k = B.hexc(kolor)

    def f(P, N, K):
        return B.mies(K, k, warunek(P))
    return f


# ==================================================================== 1. ACORNY
def zoledziak(m):
    s = m.sk
    SK, SK_C, KREM, CIEN = "B9713A", "96562A", "EDBB85", "6A3A40"
    tl = m.kostka((0, 1.95, 0), (3.7, 2.9, 3.2), 1.15)
    plaster = [m.kreska(tl, [(0.5 - 0.4 * a, 1.4 - 0.4), (0.5 + 0.4 * a, 1.4 + 0.4)], 0.17, "FFE9C9", zwez=False) for a in (1, -1)]
    m.b("Tulow", "Tulow", [(tl, malowane(barwa(SK), m.plama(tl, 0, 1.45, 1.35, 1.0, KREM), *plaster))], tri=420, cien=CIEN)
    m.b("Kolnierz", "Tulow", [(m.torus((0, 2.62, 0.05), 1.62, 0.36), "55B03A"),
                              Cz(m.kula((0.48, 2.36, 1.86), (1.0, 0.6, 0.45), (0, 0, 24)), "74D045"),
                              Cz(m.kula((-0.48, 2.36, 1.86), (1.0, 0.6, 0.45), (0, 0, -24)), "74D045"),
                              Cz(m.kula((0, 2.42, 2.0), (0.55, 0.55, 0.45)), "3F8E2A")], tri=300, h=0.022, cien="2E5A2A")
    gl = m.kostka((0, 4.0, 0.1), (4.7, 3.55, 4.0), 1.15)
    pysk = m.kula((0, 3.18, 1.82), (2.1, 1.3, 0.9))
    glp = B.suma(gl, pysk, k=0.12 * s / 0.3)
    skora = B.cien_dolu(barwa(SK), "B98070", 0.45, (0.0, -0.9))
    twarz = malowane(skora, m.plama(glp, 0, 3.16, 1.12, 0.74, KREM, miekko=0.08),
                     m.plama(glp, 1.75, 3.15, 0.45, 0.3, ROZ, miekko=0.35, moc=0.9),
                     m.plama(glp, -1.75, 3.15, 0.45, 0.3, ROZ, miekko=0.35, moc=0.9),
                     *m.usmiech(glp, 3.12, 1.05, 0.07, "4A2412"))
    m.b("Glowa", "Glowa", [(glp, twarz)], tri=750, h=0.03, uv=1.35, cien=CIEN, moc=0.4)
    m.b("Nos", "Glowa", [(m.kula((0, 3.52, 2.3), (0.66, 0.44, 0.42)), malowane(barwa("4A2412"), m.plama(m.kula((0, 3.52, 2.3), (0.66, 0.44, 0.42)), -0.1, 3.62, 0.14, 0.08, "F4D0C0", z=2.0)))],
        tri=80, h=0.014, bez_cienia=True)
    m.b("Zabki", "Glowa", [(m.kostka((x, 2.82, 2.19), (0.27, 0.42, 0.22), 0.08), BIEL) for x in (-0.14, 0.14)], tri=80, h=0.009,
        bez_cienia=True)
    m.oczy(glp, 1.16, 3.92, 0.55, 0.68, "9A5A2A", SK)

    # czapka żołędzia: zaokrąglona kopuła z kratką i gruby rant
    kop = B.suma(m.kostka((0, 5.93, -0.1), (4.55, 2.05, 4.1), 1.02), m.kula((0, 5.72, -0.1), (5.25, 3.52, 4.72)), k=0.15 * s)
    kop = B.czesc_wspolna(kop, m.polplaszczyzna((0, 5.27, 0), (0, 1, 0)), 0.03)
    rant = m.plyta((0, 5.42, -0.1), (5.45, 0.76, 4.95), n=2.7, faza=0.38)

    def kratka(P, N):
        q = P / s
        a = np.arctan2(q[:, 0], q[:, 2] + 0.1) * 2.75
        y = q[:, 1] + 0.55 * np.hypot(q[:, 0], q[:, 2] + 0.1) * -0.6
        K = np.tile(B.hexc("8C5A2C"), (len(P), 1))
        u, v = (a + y * 1.25) / 1.12, (a - y * 1.25) / 1.12
        du, dv = np.abs(u - np.round(u)), np.abs(v - np.round(v))
        pole = np.minimum(du, dv)
        K = B.mies(K, B.hexc("A9763C"), B.gl(0.26, 0.5, pole))                 # jasny środek łuski
        return B.mies(K, B.hexc("4E2C12"), B.gl(0.13, 0.05, pole))              # rowki
    m.b("Czapka", "Czapka", [(kop, kratka), Cz(rant, B.cien_dolu(barwa("6B4018"), "7A5A4A", 0.6), 0.02),
                           # głęboki spód schowany w głowie: w podskoku czapka nie odsłania szpary
                           Cz(m.kostka((0, 4.68, 0.1), (3.75, 2.05, 3.15), 1.0), "5C3018")], tri=960, h=0.033,
        uv=1.2, cien="3A1E14")
    lisc = m.wstega([(0.15, 7.85, 0), (0.85, 8.3, 0), (1.75, 8.55, 0), (2.55, 8.45, 0)], (0.12, 0.72, 0.66, 0.02), (0.12, 0.17, 0.15, 0.06))

    def zylka(P, N):
        t, u, _v = lisc.param(P)
        K = np.tile(B.hexc("6CC93F"), (len(P), 1))
        K = B.mies(K, B.hexc("B5EE74"), B.gl(0.14, 0.05, np.abs(u)) * (t < 0.88))
        return B.mies(K, B.hexc("4FA834"), 0.6 * B.gl(0.7, 1.0, np.abs(u)))
    m.b("Ogonek", "Ogonek", [(m.kapsula((0, 7.15, 0), (0.12, 8.2, 0), 0.34, 0.3), "5E3816"), Cz(lisc, zylka, 0.02)],
        tri=320, h=0.02, cien="3A3A1E")

    for zn, st in ((1, "L"), (-1, "P")):
        m.b("Noga" + st, "Noga" + st, [(m.kostka((zn * 1.02, 0.6, 0.3), (1.45, 1.2, 1.8), 0.55), B.cien_dolu(barwa(SK_C), "7A5060", 0.6))],
            tri=170, cien=CIEN)
        reka = [(m.kapsula((zn * 1.75, 2.55, 0.3), (zn * 2.45, 1.72, 0.48), 0.5, 0.46), SK_C),
                Cz(m.kula((zn * 2.6, 1.55, 0.52), (1.1, 1.1, 1.1)), SK, 0.04)]
        m.b("Reka" + st, "Reka" + st, reka, tri=200, cien=CIEN)
    # drewniany miecz w lewej łapce (jak na ikonie)
    rot = (28, 0, -30)
    R = B.obr(*rot)
    dl = np.array((2.72, 1.55, 0.95))

    def mz(t):
        return tuple(dl + R[:, 1] * t)
    klinga = m.wstega([mz(0.7), mz(2.0), mz(2.7), mz(3.2)], (0.45, 0.46, 0.36, 0.02), (0.17, 0.17, 0.14, 0.05), n=tuple(R[:, 2]))

    def sloj(P, N):
        _t, u, _v = klinga.param(P)
        K = np.tile(B.hexc("E2B274"), (len(P), 1))
        return B.mies(K, B.hexc("B47C42"), B.gl(0.2, 0.08, np.abs(u)))
    m.b("Miecz", "RekaL", [(klinga, sloj), Cz(m.kostka(mz(0.65), (1.55, 0.45, 0.62), 0.18, rot), "9C6234"),
                           Cz(m.kapsula(mz(-0.4), mz(0.5), 0.22), "7A4A26"), Cz(m.kula(mz(-0.58), (0.66, 0.66, 0.66)), "8E5A2E")],
        tri=320, h=0.018, cien="4A2A1A")

    # peleryna: cienki wygięty materiał — boki zawijają się do ciała, trzy miękkie fałdy, łagodny łuk ku dołowi
    def polsz(y):
        return np.interp(y / s, (0.25, 0.9, 1.6, 2.2, 2.7), (2.45, 2.38, 2.05, 1.55, 1.1)) * s

    def material(P):
        x, y = P[:, 0], P[:, 1]
        w = polsz(y)
        u = np.clip(x / w, -1.2, 1.2)
        w_dol = np.clip((2.6 * s - y) / (2.2 * s), 0, 1)                         # 0 przy kołnierzu, 1 u dołu
        z = (-1.85 - 0.75 * w_dol ** 1.5) * s + 0.55 * s * u * u + 0.17 * s * w_dol * np.cos(u * 3 * np.pi)
        dol = (0.45 - 0.22 * np.abs(np.cos(u * 1.5 * np.pi))) * s                  # trzy łagodne zęby
        return np.maximum.reduce([np.abs(P[:, 2] - z) - 0.12 * s, np.abs(x) - w, y - 2.65 * s, dol - y])
    pel = B.Pole(material, m.v(-2.7, 0.0, -3.0), m.v(2.7, 2.9, -0.9))
    faldy = _przez(None, lambda P: 0.55 * B.gl(0.4, 1.0, -np.cos(P[:, 0] / s * 3.9)) * B.gl(2.5 * s, 1.5 * s, P[:, 1]), "3A7E28")
    m.b("Peleryna", "Peleryna", [(pel, malowane(barwa("55B03A"), faldy))], tri=380, h=0.022, cien="24502A")


# ==================================================================== 2. MOSSY SNAIL
def mchowy_slimak(m):
    s = m.sk
    ZI, LIM, CIEN = "7ECF32", "E6EC9C", "3E6A48"
    noga = B.suma(m.plyta((0, 0.72, 0.15), (3.5, 1.45, 7.2), n=2.6, faza=0.7), m.kapsula((0, 0.62, -2.9), (0, 0.45, -4.4), 0.8, 0.35),
                  m.plyta((0, 0.36, 0.15), (4.0, 0.72, 7.9), n=2.6, faza=0.34), k=0.3 * s)

    def spod(P, N):
        y = P[:, 1] / s + 0.12 * np.sin(P[:, 2] / s * 3.1) * np.sin(P[:, 0] / s * 2.2)
        K = np.tile(B.hexc(ZI), (len(P), 1))
        K = B.mies(K, B.hexc("9BE04A"), B.gl(1.0, 1.45, y))
        return B.mies(K, B.hexc(LIM), B.gl(0.66, 0.56, y))
    cetki = [m.plama(noga, zn * 0.6, y, r, r * 0.8, "5CAA24", z=z, kier=(zn, 0.15, 0)) for zn in (1, -1)
             for y, z, r in ((0.95, 1.6, 0.24), (0.8, 2.3, 0.16), (0.95, -2.6, 0.2))]
    m.b("Cialo", "Cialo", [(noga, malowane(spod, *cetki))], tri=650, h=0.032, cien=CIEN)

    gl = B.suma(m.kostka((0, 2.9, 2.5), (3.25, 3.9, 2.8), 1.15), m.kapsula((0, 1.55, 2.6), (0, 2.4, 2.6), 1.45, 1.3), k=0.3 * s)

    def piers(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(ZI), (len(P), 1))
        K = B.mies(K, B.hexc("9BE04A"), B.gl(3.0, 4.4, y))
        r = np.hypot(x / 1.25, (y - 0.9) / 1.7)
        return B.mies(K, B.hexc(LIM), B.gl(1.05, 0.95, r) * (z > 2.7))
    twarz = malowane(piers, m.plama(gl, 1.1, 2.8, 0.36, 0.24, ROZ, z=2.5, miekko=0.35), m.plama(gl, -1.1, 2.8, 0.36, 0.24, ROZ, z=2.5, miekko=0.35),
                     m.luk(gl, 3.16, 1.5, 0.34, 0.12, "2A4A14", z=2.5))
    m.b("Glowa", "Glowa", [(gl, twarz)], tri=640, h=0.03, uv=1.3, cien=CIEN, moc=0.4)
    jez = B.suma(m.kapsula((0.28, 2.82, 3.72), (0.32, 2.5, 3.9), 0.24, 0.34), m.kula((0.32, 2.44, 3.9), (0.7, 0.62, 0.4)), k=0.12 * s)
    m.b("Jezyk", "Glowa", [(jez, malowane(barwa("FF7C93"), m.kreska(jez, [(0.3, 2.75), (0.31, 2.42)], 0.045, "E05C74", z=3.6)))], tri=140,
        h=0.012, bez_cienia=True)
    # pilotka na czole i z boków, gogle
    obw = B.grubiej(gl, 0.26 * s)
    czap = B.czesc_wspolna(obw, m.polplaszczyzna((0, 3.95, 2.9), (0, 1, -0.62)), 0.03)
    klapki = [m.kostka((zn * 1.62, 3.0, 2.0), (0.55, 1.9, 1.4), 0.26, (0, 0, zn * 6)) for zn in (1, -1)]
    pas = B.czesc_wspolna(m.torus((0, 4.42, 2.45), 1.62, 0.15, (-10, 0, 0)), m.polplaszczyzna((0, 0, 3.25), (0, 0, -1)), 0.02)   # nie przez szkła
    m.b("Pilotka", "Glowa", [(czap, "96602C")] + [Cz(k, "7C4A1E", 0.04) for k in klapki] + [Cz(pas, "4E2E18")], tri=420, h=0.025,
        cien="4A2A18")
    gogle = []
    for zn in (1, -1):
        c = (zn * 0.74, 4.68, 3.72)
        szklo = m.walec((c[0], c[1] - 0.02, c[2] - 0.04), 1.08, 0.3, (58, 0, 0), faza=0.13)

        def blik(P, N, cx=c[0]):
            x, y = P[:, 0] / s - cx, P[:, 1] / s - 4.68
            K = B.mies(np.tile(B.hexc("5CC4EE"), (len(P), 1)), B.hexc("BFF0FF"), B.gl(-0.2, 0.35, y - x * 0.4))
            return B.mies(K, np.ones(3), B.gl(1.0, 0.8, np.hypot((x + 0.18) / 0.17, (y - 0.14) / 0.1)))
        gogle += [(m.torus(c, 0.6, 0.18, (58, 0, 0)), "4C5468"), Cz(szklo, blik)]
    gogle.append(Cz(m.kapsula((-0.18, 4.68, 3.72), (0.18, 4.68, 3.72), 0.09), "4C5468"))
    m.b("Gogle", "Glowa", gogle, tri=420, h=0.016, uv=1.4, cien="2A2E44", polysk=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        k = "Czulek" + st
        c = (zn * 1.22, 6.95, 2.15)
        galka = m.kostka(c, (2.0, 2.05, 1.85), 0.82)
        m.b("Czulek " + st, k, [(m.kapsula((zn * 0.85, 4.55, 2.1), (zn * 1.15, 6.2, 2.12), 0.42, 0.37), ZI),
                                Cz(galka, B.cien_dolu(barwa("8CDA3C"), "7AA070", 0.5), 0.05)], tri=260, h=0.024, cien=CIEN)
        o, _ = B_oko(m, galka, zn * 1.2, 6.97, 2.15, 0.74, 0.8, k, st)
        m.br.append(o)

    OS = (0, 3.35, -1.05)
    beczka = m.walec(OS, 4.75, 2.55, (0, 0, 90), faza=0.85)

    def slimacznica(P, N):
        x, y, z = (P / s).T
        r, a = np.hypot(y - 3.35, z + 1.05), np.arctan2(y - 3.35, z + 1.05)
        K = np.tile(B.hexc("A5662E"), (len(P), 1))
        bok = np.abs(x) > 0.75
        sp = (r / 0.62 - a / (2 * np.pi)) % 1.0
        K = B.mies(K, B.hexc("6A3A16"), B.gl(0.17, 0.08, np.abs(sp - 0.5)) * bok)
        deski = np.abs(((a * 12 / (2 * np.pi)) % 1.0) - 0.5)
        K = B.mies(K, B.hexc("7A461C"), B.gl(0.42, 0.48, deski) * ~bok)
        return B.mies(K, B.hexc("C08040"), 0.5 * B.gl(0.5, 1.0, N[:, 1]))
    mech = [m.kula((0, 5.55, -1.0), (2.7, 1.0, 2.7)), m.kula((0.6, 5.35, -2.2), (1.6, 0.9, 1.5)), m.kula((-0.85, 5.35, -0.45), (1.3, 0.8, 1.3))]
    ziel = B.przejscie(("3F8E2A", "55B03A", "7ACC48"), od=5.1 * s, do=6.0 * s)
    m.b("Muszla", "Muszla", [(beczka, slimacznica)] + [Cz(x, ziel, 0.06 if i else 0.02) for i, x in enumerate(mech)], tri=750, h=0.033,
        cien="3A2418")

    kolo = []
    for zn in (1, -1):
        x = zn * 1.52
        kolo.append((m.torus((x, 3.35, -1.05), 2.12, 0.34, (0, 0, 90)), "5C3512"))
        for i in range(4):
            a = math.radians(i * 45)
            d = np.array((0, math.cos(a), math.sin(a))) * 2.05
            kolo.append(Cz(m.kapsula(tuple(np.array((x, 3.35, -1.05)) + d), tuple(np.array((x, 3.35, -1.05)) - d), 0.2), "D2954C"))
        kolo.append(Cz(m.walec((x + zn * 0.1, 3.35, -1.05), 1.35, 0.75, (0, 0, 90), faza=0.22), "6E4018", 0.03))
        kolo.append(Cz(m.kula((x + zn * 0.48, 3.35, -1.05), (0.5, 0.75, 0.75)), ZL))
    m.b("Kolo", "Kolo", kolo, tri=1000, h=0.026, cien="3A2418", moc=0.4)

    GX, GY = -2.45, 7.45                         # grzybek wychylony w bok, flaga w drugi: widać je z przodu obok czułków
    kap = B.czesc_wspolna(m.kostka((GX, GY, -0.6), (2.3, 1.6, 2.3), 0.75), m.polplaszczyzna((GX, GY - 0.35, -0.6), (-0.22, 1, 0)), 0.04)
    kropki = [B.plama(*m.punkt(kap, GX, GY - 0.05, -0.6, kier), 0.28 * s, 0.28 * s, BIEL, 1.0, 0.15)
              for kier in ((0.15, 0.3, 1), (-1, 0.5, 0.2), (0.9, 0.7, 0.3), (-0.2, 1, -0.15), (-0.5, 0.2, -1))]
    nozka = B.suma(m.kapsula((-0.3, 5.7, -0.6), (-1.55, 6.15, -0.6), 0.45, 0.4), m.kapsula((-1.55, 6.15, -0.6), (GX + 0.1, GY - 0.3, -0.6), 0.4, 0.36),
                   k=0.2 * s)
    m.b("Grzybek", "Grzybek", [(nozka, "FFF1D6"), Cz(kap, malowane(barwa("F0433A"), *kropki))], tri=340, h=0.022, cien="7A3040")

    def szachownica(P, N):
        x, y, _z = (P / s).T
        k = (np.floor((x - 2.4) / 0.52) + np.floor((y - 7.3) / 0.52)) % 2
        return np.where(k[:, None] < 0.5, B.hexc("2A2636"), B.hexc("FFFFFF"))
    m.b("Flaga", "Flaga", [(m.kapsula((0.3, 5.6, -2.1), (2.32, 8.7, -2.4), 0.17), "5C3512"),
                           Cz(m.kula((2.42, 8.85, -2.4), (0.55, 0.55, 0.55)), ZL),
                           Cz(m.kostka((3.08, 7.85, -2.38), (2.1, 1.55, 0.24), 0.09, (0, 0, -10)), szachownica)], tri=240, h=0.018, uv=1.2,
        bez_cienia=True)


def B_oko(m, f, x, y, z, rx, ry, kosc, strona):
    """Samo oko (bez powieki) na dowolnej bryle — gałki na czułkach."""
    return PP.oko(f, m.v(x, y, z), (0, 0, 1), rx * m.sk, ry * m.sk, kosc=kosc, teczowka="4A8A22", strona=strona, tri=150)


# ==================================================================== 3. LEAF FOX
def _lisc(m, pkt, w, h, kolor, zylka, n=(0, 0, 1)):
    ws = m.wstega(pkt, w, h, n=n)

    def kol(P, N):
        t, u, _v = ws.param(P)
        K = np.tile(B.hexc(kolor), (len(P), 1))
        z = B.gl(0.13, 0.05, np.abs(u)) * (t < 0.86)
        boczne = B.gl(0.1, 0.04, np.abs(((t * 5 - np.abs(u) * 1.3) % 1.0) - 0.5)) * (np.abs(u) < 0.72) * (t < 0.82) * (t > 0.12)
        return B.mies(K, B.hexc(zylka), np.maximum(z, 0.7 * boczne))
    return ws, kol


def lisciolis(m):
    s = m.sk
    RU, RU_C, KREM, BR, CIEN = "F7741F", "DC5A10", "FFEBCF", "5A2C18", "8A3A30"
    LI, LI_C, ZYL = "66C53C", "4FA834", "B2EE74"
    tl = m.kostka((0, 1.95, -0.1), (3.0, 3.25, 2.85), 1.15)
    puch = m.wstega([(0, 2.85, 1.05), (0, 2.2, 1.45), (0, 1.55, 1.42), (0, 1.05, 1.15)], (0.55, 0.74, 0.55, 0.04), (0.35, 0.4, 0.3, 0.05))
    m.b("Tulow", "Tulow", [(tl, malowane(barwa(RU), m.plama(tl, 0, 1.9, 1.2, 1.3, KREM))), Cz(puch, KREM, 0.03)], tri=440, cien=CIEN, moc=0.3)
    kryza = []
    for i, kat in enumerate((-100, -66, -33, 0, 33, 66, 100)):
        a = math.radians(kat)
        px, pz = math.sin(a), math.cos(a)
        przod = abs(kat) < 40                                # z przodu kryza krótsza: widać jasną pierś
        pkt = [(px * 1.25, 3.3, pz * 1.2 - 0.05), (px * 1.72, 3.0 if przod else 2.75, pz * 1.65 - 0.05),
               (px * 1.75, 2.68 if przod else 2.05 + 0.25 * (i % 2 == 0), pz * 1.72 - 0.05)]
        ws, kol = _lisc(m, pkt, (0.3, 0.42 if przod else 0.55, 0.02), (0.15, 0.16, 0.05), LI if i % 2 else LI_C, ZYL, n=(px, 0.35, pz))
        kryza.append(Cz(ws, kol))
    m.b("Kryza", "Tulow", kryza, tri=420, h=0.022, cien="2E5A2A")
    m.b("Zad", "Zad", [(m.kostka((0, 1.72, -0.3), (2.65, 2.5, 2.5), 1.0), RU)], tri=250, cien=CIEN)

    gl = m.kostka((0, 4.75, 0.35), (5.0, 3.85, 3.95), 1.3)
    poliki = [m.wstega([(zn * 1.7, 4.0, 1.35), (zn * 2.55, 3.85, 1.0), (zn * 3.15, 3.95, 0.65)], (0.75, 0.45, 0.02), (0.55, 0.32, 0.04),
                       n=(zn * 0.45, 0, 1)) for zn in (1, -1)]
    nosek = m.kula((0, 3.95, 2.15), (2.0, 1.35, 1.0))
    glp = B.suma(gl, nosek, *poliki, k=0.14 * s / 0.33)

    def pysk(P, N):
        x, y, z = (P / s).T
        brzeg = 4.28 + 0.62 * np.exp(-((np.abs(x) - 2.15) / 0.95) ** 2) - 0.0 * x
        brzeg = brzeg + 0.22 * np.exp(-(x / 0.55) ** 2)
        K = np.tile(B.hexc(RU), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(brzeg + 0.05, brzeg - 0.05, y) * (z > 0.2))
    twarz = malowane(pysk, m.plama(glp, 2.0, 3.92, 0.45, 0.3, ROZ, miekko=0.35, moc=0.9), m.plama(glp, -2.0, 3.92, 0.45, 0.3, ROZ, miekko=0.35, moc=0.9),
                     m.kreska(glp, [(0.75, 5.82), (1.2, 5.98), (1.65, 5.86)], 0.13, RU_C), m.kreska(glp, [(-0.75, 5.82), (-1.2, 5.98), (-1.65, 5.86)], 0.13, RU_C),
                     *m.usmiech(glp, 3.86, 1.0, 0.07, BR))
    m.b("Glowa", "Glowa", [(glp, twarz)], tri=950, h=0.03, uv=1.35, cien=CIEN, moc=0.4)
    m.b("Nos", "Glowa", [(m.kula((0, 4.34, 2.66), (0.72, 0.48, 0.42)), TUSZ)], tri=70, h=0.014, bez_cienia=True)
    m.b("Kielek", "Glowa", [(m.kostka((0.22, 3.62, 2.6), (0.24, 0.36, 0.2), 0.08), BIEL)], tri=50, h=0.01, bez_cienia=True)
    m.oczy(glp, 1.28, 4.86, 0.56, 0.69, "3E9A34", RU)
    opaska = B.czesc_wspolna(B.grubiej(gl, 0.075 * s), B.czesc_wspolna(m.polplaszczyzna((0, 5.72, 0), (0, 1, 0.14)),
                                                                     m.polplaszczyzna((0, 6.34, 0), (0, -1, -0.14)), 0.01), 0.025)
    wezly = []
    for pkt, kol in (([(2.45, 6.0, 0.5), (3.15, 6.35, 0.4), (3.75, 6.3, 0.3)], LI), ([(2.45, 5.9, 0.4), (3.0, 5.45, 0.3), (3.45, 4.85, 0.2)], LI_C)):
        ws, k_ = _lisc(m, pkt, (0.2, 0.45, 0.02), (0.14, 0.15, 0.05), kol, ZYL)
        wezly.append(Cz(ws, k_, 0.03))
    grzywka = [Cz(m.wstega([(x0, 6.45, 0.95), (x0 + dx * 0.4, 7.0, 1.05), (x0 + dx, 7.35, 0.8)], (0.42, 0.28, 0.02), (0.3, 0.2, 0.03)), k_)
               for x0, dx, k_ in ((0.15, 0.55, "FF8A2C"), (-0.45, -0.35, RU))]
    m.b("Opaska", "Glowa", [(opaska, "48A030")] + wezly + grzywka, tri=520, h=0.023, cien="2E5A2A", moc=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        pkt = [(zn * 1.45, 5.85, 0.1), (zn * 1.95, 7.2, 0.1), (zn * 2.15, 8.65, 0.05), (zn * 2.05, 9.9, 0.0)]
        ws, kol = _lisc(m, pkt, (0.55, 1.08, 0.72, 0.02), (0.36, 0.3, 0.22, 0.05), LI, ZYL, n=(zn * 0.18, 0, 1))
        m.b("Ucho " + st, "Ucho" + st, [(ws, kol), Cz(m.kula((zn * 1.5, 6.15, 0.1), (1.3, 1.05, 1.0)), RU_C, 0.04)], tri=280, cien="2E5A2A", moc=0.3)

        x = zn * 0.7
        lx = zn * 0.82                                          # łapy odrobinę szerzej: między nimi widać jasną pierś
        lapa = B.suma(m.kapsula((x, 2.0, 1.05), (lx, 0.7, 1.36), 0.5, 0.31), m.kostka((lx, 0.34, 1.58), (1.06, 0.68, 1.34), 0.31), k=0.3 * s)

        def skarpeta(P, N):
            y = P[:, 1] / s
            return np.where((y < 0.95 + 0.07 * np.sin(P[:, 0] / s * 14))[:, None], B.hexc(BR), B.hexc(RU))
        palce = [m.kreska(lapa, [(lx + d, 0.15), (lx + d, 0.42)], 0.05, TUSZ, z=1.4) for d in (-0.2, 0.2)]
        m.b("LapaPrzod " + st, "LapaPrzod" + st, [(lapa, malowane(skarpeta, *palce))], tri=200, cien=CIEN)
        m.b("Udo " + st, "LapaTyl" + st, [(m.kostka((zn * 1.35, 1.1, -0.1), (1.5, 1.9, 1.85), 0.72), RU)], tri=160, cien=CIEN)
        stopa = m.kostka((zn * 1.52, 0.4, 0.8), (1.25, 0.78, 1.75), 0.36)
        m.b("Stopa " + st, "StopaTyl" + st, [(stopa, malowane(barwa(BR), *[m.kreska(stopa, [(zn * 1.52 + d, 0.18), (zn * 1.52 + d, 0.48)], 0.05, TUSZ, z=0.8)
                                                                        for d in (-0.22, 0.22)]))], tri=140, cien=CIEN)

    nasada = B.suma(m.kapsula((0.55, 1.15, -1.45), (1.4, 1.35, -2.15), 0.4, 0.72), m.kapsula((1.4, 1.35, -2.15), (2.25, 2.55, -2.45), 0.72, 1.2), k=0.2 * s)
    m.b("Ogon", "Ogon", [(nasada, B.przejscie((RU_C, RU, "FF8A2C"), od=1.0 * s, do=3.0 * s))], tri=330, cien=CIEN)
    koniec = m.wstega([(2.3, 2.6, -2.45), (2.75, 3.6, -2.45), (2.95, 4.5, -2.45), (2.7, 5.35, -2.45)], (1.1, 1.18, 0.82, 0.02), (1.1, 1.15, 0.78, 0.03))

    def kita(P, N):
        t, _u, _v = koniec.param(P)
        kat = np.arctan2(P[:, 0] / s - 2.75, P[:, 2] / s + 2.45)
        prog = 0.3 + 0.07 * np.abs(((kat * 5 / np.pi) % 2) - 1)
        return np.where((t > prog)[:, None], B.hexc(KREM), B.hexc(RU))
    m.b("Ogon koniec", "OgonLisc", [(koniec, kita)], tri=330, cien=CIEN, moc=0.3)


# ==================================================================== 4. GLOW OWL
def swietlikowka(m):
    s = m.sk
    P_, P_C, P_J, KREM, CIEN = "9C68E2", "7444C4", "D3B8FF", "FFE3C2", "4A2A80"
    GR, GR_C = "44459F", "2E2D74"
    tl = m.kostka((0, 2.15, 0), (4.5, 3.8, 3.8), 1.65)

    def luski(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(P_), (len(P), 1))
        r = np.hypot(x / 1.62, (y - 1.95) / 1.55)
        brzuch = B.gl(1.04, 0.96, r) * (z > 0.3)
        K = B.mies(K, B.hexc(P_J), brzuch)
        w = np.floor(y / 0.55)
        u = (x / 0.72 + 0.5 * (w % 2)) % 1.0 - 0.5
        v = y / 0.55 - w
        luk = np.abs(v - (0.22 + 1.6 * u * u))
        plecy = (z < -0.7) * B.gl(1.05, 0.9, np.hypot(x / 1.75, (y - 2.35) / 1.45))
        K = B.mies(K, B.hexc("B48CF2"), B.gl(0.34, 0.2, v - 1.6 * u * u) * plecy)
        K = B.mies(K, B.hexc("5A2EA8"), B.gl(0.22, 0.1, luk) * (np.abs(u) < 0.44) * plecy)
        return B.mies(K, B.hexc("A87CE8"), B.gl(0.2, 0.08, luk) * brzuch * (np.abs(u) < 0.42) * (r < 0.86) * (y > 1.0) * (y < 2.95))
    piora = [(m.wstega([(zn * 0.35, 1.5, -1.55), (zn * 0.85, 1.05, -2.45), (zn * 1.3, 0.75, -3.05 - 0.3 * (zn == 0))], (0.45, 0.55, 0.08),
                       (0.25, 0.2, 0.07), n=(0, 1, 0.25)), "C9A8FF" if zn == 0 else P_C) for zn in (-1, 1, 0)]
    m.b("Tulow", "Tulow", [(tl, luski)] + [Cz(w_, c_, 0.02) for w_, c_ in piora], tri=600, cien=CIEN)
    stopy = []
    for zn in (1, -1):
        for i in (-1, 0, 1):
            stopy.append((m.kapsula((zn * 0.95 + i * 0.2, 0.34, 0.95), (zn * 0.95 + i * 0.46, 0.27, 1.95), 0.27, 0.25),
                          B.cien_dolu(barwa("FF9E30"), "C06018", 0.5)))
    m.b("Stopy", "Tulow", stopy, tri=260, h=0.022, cien="6A3020")

    gl = m.kostka((0, 4.85, 0.1), (5.4, 4.15, 4.4), 1.55)

    def maska(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(P_), (len(P), 1))
        r = np.hypot((np.abs(x) - 1.14) / 1.3, (y - 4.72) / 1.4)
        K = B.mies(K, B.hexc("B68CEE"), B.gl(1.14, 1.06, r) * (z > 0.6))
        return B.mies(K, B.hexc(KREM), B.gl(1.02, 0.96, r) * (z > 0.6))
    twarz = malowane(maska, m.plama(gl, 2.12, 3.82, 0.42, 0.27, ROZ, miekko=0.35, moc=0.9), m.plama(gl, -2.12, 3.82, 0.42, 0.27, ROZ, miekko=0.35, moc=0.9))
    m.b("Glowa", "Glowa", [(gl, twarz)], tri=700, h=0.032, uv=1.35, cien=CIEN, moc=0.4)
    dziob = m.wstega([(0, 4.5, 2.2), (0, 4.15, 2.65), (0, 3.6, 2.52)], (0.45, 0.33, 0.02), (0.34, 0.27, 0.03), n=(0, 0.45, 1))
    m.b("Dziob", "Glowa", [(dziob, B.przejscie(("E97C14", "FFB02E", "FFC850"), od=3.6 * s, do=4.55 * s))], tri=130, h=0.014, bez_cienia=True)
    m.oczy(gl, 1.14, 4.82, 0.66, 0.77, "8E5BD0", KREM, strony=(1,))
    m.oczy(gl, 1.14, 4.82, 0.66, 0.77, "35D0DA", KREM, strony=(-1,))
    mon_z = m.punkt(gl, -1.14, 4.82)[0][2] / s + 0.2
    ring = [(m.torus((-1.14, 4.82, mon_z), 0.95, 0.17, (90, 0, 0)), B.przejscie((ZL_C, ZL, "FFE27A"), od=3.8 * s, do=5.9 * s))]
    ring += [Cz(m.kula((-2.1 - 0.04 * i + 0.012 * i * i, 4.25 - i * 0.34, mon_z - 0.16 * i + 0.0), (0.3, 0.3, 0.3)), ZL_C) for i in range(4)]
    m.b("Monokl", "Glowa", ring, tri=420, h=0.016, uv=1.2, bez_cienia=True, polysk=0.3)

    for zn, st in ((1, "L"), (-1, "P")):
        pior = m.wstega([(zn * 2.0, 5.3, 0.3), (zn * 2.85, 5.68, 0.3), (zn * 3.5, 5.8, 0.3)], (0.55, 0.4, 0.02), (0.34, 0.24, 0.04))
        m.b("Piorko " + st, "Piorko" + st, [(pior, B.przejscie((P_C, P_C, P_J), od=2.2 * s, do=3.5 * s, os_=(zn, 0, 0)))], tri=130,
            h=0.02, cien=CIEN)
        skrz = m.wstega([(zn * 2.0, 3.55, -0.1), (zn * 2.6, 2.75, -0.15), (zn * 2.75, 1.85, -0.2), (zn * 2.65, 1.2, -0.3)],
                        (0.75, 1.4, 1.2, 0.3), (0.45, 0.55, 0.4, 0.12), n=(zn, 0.15, 0))
        lotki = [m.wstega([(zn * 2.62, 2.2, z), (zn * 2.85, 1.3, z - 0.1), (zn * 2.85, 0.6 + d, z - 0.25)], (0.4, 0.46, 0.05),
                          (0.28, 0.24, 0.06), n=(zn, 0, 0)) for z, d in ((0.7, 0.25), (-0.15, 0.0), (-1.0, 0.25))]

        def prazki(P, N):
            y = P[:, 1] / s + 0.18 * np.cos(P[:, 2] / s * 6.5)
            K = np.tile(B.hexc(P_C), (len(P), 1))
            return B.mies(K, B.hexc("9C68E2"), B.gl(0.1, 0.04, np.abs((y / 0.62) % 1.0 - 0.5)) * (y < 3.0))
        kol = ["A8E2FF", P_J, "A8E2FF"]
        m.b("Skrzydlo " + st, "Skrzydlo" + st, [(skrz, prazki)] + [Cz(w, c, 0.02) for w, c in zip(lotki, kol)], tri=330, cien=CIEN, moc=0.35)

    rondo = m.kula((0, 6.45, 0.0), (7.0, 0.85, 6.5), (-7, 0, 3))
    stoz = [m.kapsula((0, 6.6, -0.05), (0.06, 7.9, -0.15), 2.15, 1.62), m.kapsula((0.06, 7.9, -0.15), (0.22, 9.35, -0.28), 1.62, 1.08)]
    stozek = B.suma(*stoz, k=0.3 * s)
    gorna = B.czesc_wspolna(stozek, m.polplaszczyzna((0, 6.55, 0), (0, 1, 0)), 0.02)

    def kapelusz(P, N):
        y = P[:, 1] / s - (P[:, 2] / s) * 0.105 * 1.0 - (-P[:, 0] / s) * -0.05
        K = np.tile(B.hexc(GR), (len(P), 1))
        K = B.mies(K, B.hexc("5A5CC0"), 0.6 * B.gl(0.3, 1.0, N[:, 1]))
        return B.mies(K, B.hexc(ZL), B.gl(6.55, 6.65, y) * B.gl(7.52, 7.42, y))
    gwiazdki = []
    for kier, y, r in (((-0.55, 0.2, 1), 8.1, 0.42), ((0.45, 0.3, 1), 8.75, 0.32), ((1, 0.2, -0.1), 8.0, 0.34), ((-1, 0.2, -0.5), 8.5, 0.34),
                       ((0.2, 0.2, -1), 8.1, 0.38)):
        c, n = m.punkt(stozek, 0.05, y, -0.15, kier)
        gwiazdki.append(B.gwiazdka_malowana(c, n, r * s, "FFD23A"))
    kap = malowane(kapelusz, *gwiazdki)
    m.b("Kapelusz", "Kapelusz", [(rondo, B.cien_dolu(barwa(GR), "8A88C8", 0.6)), Cz(gorna, kap, 0.04)], tri=650, h=0.033, uv=1.15, cien=GR_C)
    klamra = m.kostka((0, 7.02, 1.97), (1.25, 1.05, 0.42), 0.14, (-8, 0, 0))
    m.b("Klamra", "Kapelusz", [(klamra, malowane(barwa(ZL), m.plama(klamra, 0, 7.02, 0.34, 0.27, GR_C, z=1.9, miekko=0.04)))], tri=90, h=0.012,
        bez_cienia=True)
    czub = B.suma(m.kapsula((0.2, 9.15, -0.28), (0.55, 9.95, -0.3), 1.12, 0.82), m.kapsula((0.55, 9.95, -0.3), (1.35, 10.45, -0.28), 0.82, 0.6),
                  m.kapsula((1.35, 10.45, -0.28), (2.35, 10.32, -0.22), 0.6, 0.35), k=0.2 * s)
    m.b("Czubek", "Czubek", [(czub, barwa(GR)), Cz(m.kula((2.48, 10.25, -0.22), (0.75, 0.75, 0.75)), ZL)], tri=260, cien=GR_C)
    DR = "6E4A2A"
    lat = [(m.kapsula((2.45, 10.1, -0.2), (2.45, 9.5, -0.2), 0.11), ZL_C),
           Cz(m.kostka((2.45, 9.35, -0.2), (1.4, 0.55, 1.4), 0.22), DR),
           Cz(m.kostka((2.45, 8.72, -0.2), (1.0, 1.15, 1.0), 0.32), B.przejscie(("FFB52E", "FFE27A", "FFF6C0"), od=8.2 * s, do=9.2 * s)),
           Cz(m.kostka((2.45, 8.1, -0.2), (1.3, 0.42, 1.3), 0.18), DR)]
    lat += [Cz(m.kapsula((2.45 + a * 0.5, 8.1, -0.2 + b * 0.5), (2.45 + a * 0.5, 9.3, -0.2 + b * 0.5), 0.1), DR) for a in (1, -1) for b in (1, -1)]
    m.b("Latarenka", "Latarenka", lat, tri=380, h=0.012, uv=1.2, bez_cienia=True)
    for i, p in enumerate(((3.9, 4.4, 0.0), (-3.9, 5.2, 0.0), (0.4, 3.0, -4.3))):
        m.b("Swietlik %d" % (i + 1), "Swietlik%d" % (i + 1), [(m.kula(p, (0.95, 1.02, 0.95)), "FFE96A")], tri=120, h=0.014, bez_cienia=True)


# ==================================================================== 5. GROVE FAWN
def jelonek_gaju(m):
    s = m.sk
    BR, BR_C, KREM, PL, CIEN = "B46A34", "8A4A20", "FFE2BA", "FFF2DA", "70364A"
    KR = "55E0D4"
    tl = m.kostka((0, 3.0, -0.75), (2.9, 2.65, 4.3), 1.2)

    def brzuch(P, N):
        y = P[:, 1] / s + 0.1 * np.sin(P[:, 2] / s * 4)
        K = np.tile(B.hexc(BR), (len(P), 1))
        return B.mies(K, B.hexc(KREM), B.gl(2.45, 2.3, y))
    cetki = [m.plama(tl, 0.0, 3.0, d * 0.6, d * 0.6, PL, z=-0.75 + dz, kier=(zn, wz, 0), miekko=0.2)
             for zn in (1, -1) for dz, wz, d in ((-1.35, 0.55, 0.5), (-0.6, 0.85, 0.42), (-0.75, 0.3, 0.36), (0.2, 0.7, 0.36), (-1.65, 0.15, 0.34), (0.55, 0.2, 0.3))]
    m.b("Tulow", "Tulow", [(tl, malowane(brzuch, *cetki))], tri=420, cien=CIEN)
    for zn, st in ((1, "L"), (-1, "P")):
        for para, z in (("Przod", 0.75), ("Tyl", -2.1)):
            x = zn * 0.93
            noga = [(B.suma(m.kapsula((x, 2.5, z), (x, 1.6, z), 0.6, 0.45), m.kapsula((x, 1.6, z), (x, 0.75, z + 0.03), 0.45, 0.39), k=0.15 * s), BR),
                    Cz(m.kostka((x, 0.4, z + 0.08), (1.0, 0.8, 1.15), 0.3), B.przejscie((ZL_C, ZL, "FFE06A"), od=0.0, do=0.8 * s), 0.02)]
            m.b("Noga" + para + " " + st, "Noga" + para + st, noga, tri=180, cien=CIEN, moc=0.35)
    szyja = m.kapsula((0, 3.3, 0.45), (0, 4.75, 1.02), 1.05, 0.88)
    m.b("Szyja", "Szyja", [(szyja, malowane(barwa(BR), m.plama(szyja, 0, 4.0, 0.62, 0.95, KREM, z=0.7)))], tri=180, cien=CIEN)
    kryza = []
    for i, kat in enumerate((-105, -70, -35, 0, 35, 70, 105)):
        a = math.radians(kat)
        px, pz = math.sin(a), math.cos(a)
        pkt = [(px * 0.85, 4.35, 0.8 + pz * 0.85), (px * 1.4, 3.8, 0.8 + pz * 1.4), (px * 1.45, 3.15 + 0.2 * (i % 2 == 0), 0.8 + pz * 1.5)]
        ws, kol = _lisc(m, pkt, (0.25, 0.48, 0.02), (0.13, 0.14, 0.04), "66C53C" if i % 2 else "4FA834", "B2EE74", n=(px, 0.45, pz))
        kryza.append(Cz(ws, kol))
    m.b("Kryza", "Szyja", kryza, tri=380, h=0.018, cien="2E5A2A")
    m.b("Klejnot", "Szyja", [(m.kula((0, 3.95, 2.28), (0.62, 0.75, 0.45)), malowane(barwa(KR), m.plama(m.kula((0, 3.95, 2.28), (0.62, 0.75, 0.45)), -0.1, 4.1, 0.13, 0.13, BIEL, z=2.0)))],
        tri=70, h=0.012, bez_cienia=True)

    gl = B.suma(m.kostka((0, 5.95, 1.45), (4.55, 3.8, 3.4), 1.4), m.kula((0, 5.95, 0.8), (4.55, 3.9, 3.15)), k=0.3 * s)   # okrągły tył
    pysk = m.kostka((0, 5.12, 2.8), (2.15, 1.45, 1.5), 0.65)
    glp = B.suma(gl, pysk, k=0.25 * s)

    def maska(P, N):
        x, y, z = (P / s).T
        K = np.tile(B.hexc(BR), (len(P), 1))
        r = np.hypot((np.abs(x) - 1.02) / 0.98, (y - 5.6) / 1.05)
        K = B.mies(K, B.hexc(KREM), B.gl(1.04, 0.96, r) * (z > 1.8))
        rp = np.hypot(x / 1.2, (y - 5.05) / 0.85)
        K = B.mies(K, B.hexc(KREM), B.gl(1.04, 0.96, rp) * (z > 2.2))
        tyl = z < 0.9                                                      # tył jak grzbiet: cieniowanie i cętki
        K = B.mies(K, B.hexc("C9834A"), 0.8 * B.gl(6.3, 7.6, y) * tyl)
        K = B.mies(K, B.hexc(BR_C), 0.75 * B.gl(5.3, 4.2, y) * tyl)
        K = B.mies(K, B.hexc("95522A"), 0.55 * B.gl(0.55, 0.15, np.abs(x)) * B.gl(5.0, 5.8, y) * tyl)
        for cx, cy, r_ in ((0.85, 7.0, 0.27), (-0.95, 6.7, 0.3), (1.35, 6.1, 0.22), (-0.55, 7.4, 0.18), (-1.4, 5.7, 0.2), (0.6, 6.25, 0.19)):
            K = B.mies(K, B.hexc(PL), B.gl(1.15, 0.8, np.hypot(x - cx, y - cy) / r_) * tyl)
        return K
    rzesy = [m.kreska(glp, [(zn * (1.72), y0), (zn * 2.02, y0 + dy)], 0.085, TUSZ) for zn in (1, -1) for y0, dy in ((6.38, 0.3), (6.08, 0.1))]
    twarz = malowane(maska, m.plama(glp, 1.82, 5.12, 0.4, 0.27, ROZ, miekko=0.35, moc=0.9), m.plama(glp, -1.82, 5.12, 0.4, 0.27, ROZ, miekko=0.35, moc=0.9),
                     *[m.plama(glp, x, y, d, d * 1.1, PL) for x, y, d in ((-0.48, 7.2, 0.22), (0.44, 7.32, 0.19), (0.0, 6.92, 0.25))],
                     *rzesy, *m.usmiech(glp, 4.98, 0.9, 0.065, "7A3F1E"))
    m.b("Glowa", "Glowa", [(glp, twarz)], tri=850, h=0.03, uv=1.35, cien=CIEN, moc=0.4)
    m.b("Nos", "Glowa", [(m.kula((0, 5.55, 3.55), (0.8, 0.52, 0.4)), "4A2418")], tri=70, h=0.012, bez_cienia=True)
    m.oczy(glp, 1.18, 5.96, 0.58, 0.73, "3FB0A8", BR)
    for zn, st in ((1, "L"), (-1, "P")):
        ucho = m.wstega([(zn * 1.95, 6.15, 0.7), (zn * 2.9, 6.5, 0.72), (zn * 3.75, 6.75, 0.72), (zn * 4.3, 7.0, 0.7)],
                        (0.45, 0.75, 0.55, 0.03), (0.35, 0.28, 0.2, 0.04))

        def wn(P, N, ucho=ucho):
            t, u, v = ucho.param(P)
            K = np.tile(B.hexc(BR), (len(P), 1))
            return B.mies(K, B.hexc("FFA9AE"), B.gl(1.0, 0.86, np.hypot(u / 0.66, (t - 0.55) / 0.36)) * (P[:, 2] / s > 0.72))
        m.b("Ucho " + st, "Ucho" + st, [(ucho, wn)], tri=220, h=0.022, cien=CIEN, moc=0.3)

    # kryształowe poroże: własne siatki o płaskich ściankach (bez wygładzania), na przemian jasne i ciemniejsze dookoła
    V, F, pola, jagody = [], [], [], []
    for zn in (1, -1):
        for a_, b_, r in (((zn * 0.95, 7.3, 0.75), (zn * 2.3, 11.05, 0.55), 0.33), ((zn * 1.35, 8.35, 0.72), (zn * 3.3, 9.75, 0.7), 0.25),
                          ((zn * 1.75, 9.35, 0.66), (zn * 1.15, 10.85, 0.55), 0.22), ((zn * 1.15, 8.0, 0.72), (zn * 0.55, 9.2, 0.8), 0.2),
                          ((zn * 2.35, 9.05, 0.7), (zn * 3.05, 10.55, 0.55), 0.18)):
            r *= 1.16                                                  # czytelne na telefonie
            v, f = _slupek(m.v(a_), m.v(b_), r * s)
            F.append(f + sum(len(x) for x in V))
            V.append(v)
            pola.append(m.krysztal(a_, b_, r))
        for p, d in (((zn * 2.95, 8.95, 1.0), 0.66), ((zn * 2.4, 8.5, 1.05), 0.55), ((zn * 2.4, 10.0, 0.85), 0.5)):
            kulka = m.kula(p, (d, d, d))
            jagody.append((kulka, malowane(barwa("F0457F"), m.plama(kulka, p[0] - 0.07, p[1] + 0.1, 0.11, 0.11, "FFC4DA", z=p[2]))))

    def kolor_krysztalu(P, N):
        y = P[:, 1] / s
        K = B.mies(np.tile(B.hexc("38CFD0"), (len(P), 1)), B.hexc("6FF0E2"), B.gl(7.6, 9.2, y))
        K = B.mies(K, B.hexc("F0FFFC"), B.gl(9.3, 10.8, y))
        sciana = np.cos(np.arctan2(N[:, 0], N[:, 2]) * 3.0 + 0.6)            # ta sama gra ścianek z przodu i z tyłu
        K = B.mies(K, B.hexc("E4FFFA"), 0.6 * B.gl(0.1, 0.8, sciana))
        return B.mies(K, B.hexc("22A8C0"), 0.55 * B.gl(-0.1, -0.8, sciana) * B.gl(10.6, 9.6, y))
    m.br.append(B.Bryla("Poroze", "Poroze", [Cz(x, kolor_krysztalu) for x in pola], V=np.concatenate(V), F=np.concatenate(F),
                        kol=kolor_krysztalu, uv=1.1, bez_cienia=True, h=0.018))
    m.br[-1].szorstkosc = 0.25
    m.b("Jagody", "Poroze", jagody, tri=300, h=0.016, cien="7A2048", moc=0.25)

    kor = [(B.roznica(m.walec((0, 8.02, 1.1), 1.85, 0.58, (6, 0, 0), faza=0.08), m.walec((0, 8.3, 1.1), 1.25, 0.8, (6, 0, 0)), 0.01),
            B.przejscie((ZL_C, ZL, "FFE27A"), od=7.7 * s, do=8.9 * s))]
    for i in range(5):
        a = math.radians(i * 72)
        p0 = (math.sin(a) * 0.74, 8.2, 1.1 + math.cos(a) * 0.74)
        p1 = (math.sin(a) * 0.86, 8.85, 1.1 + math.cos(a) * 0.86)
        kor.append(Cz(m.kapsula(p0, p1, 0.25, 0.07), ZL))
        kor.append(Cz(m.kula(p1, (0.27, 0.27, 0.27)), "FFE58A"))
    kor.append(Cz(m.kula((0, 8.03, 2.02), (0.48, 0.58, 0.32)), KR))
    m.b("Korona", "Korona", kor, tri=420, h=0.015, uv=1.2, bez_cienia=True, polysk=0.32)

    m.b("Ogonek", "Ogonek", [(m.wstega([(0, 3.55, -2.6), (0, 4.3, -3.15), (0, 5.1, -3.2)], (0.45, 0.6, 0.05), (0.4, 0.45, 0.06), n=(0, 0.3, 1)),
                              B.przejscie((BR, BR, KREM), od=3.7 * s, do=4.7 * s))], tri=150, cien=CIEN)


PLANSZA = "las_makieta_3.jpg"
NAZWY = {"zoledziak": "Acorny", "mchowy_slimak": "Mossy Snail", "lisciolis": "Leaf Fox", "swietlikowka": "Glow Owl",
         "jelonek_gaju": "Grove Fawn"}
# klatka do planszy: (klip, klatka)
KLATKI = {"zoledziak": ("psota", 20), "mchowy_slimak": ("psota", 33), "lisciolis": ("chod", 4), "swietlikowka": ("popis", 35),
          "jelonek_gaju": ("popis", 40)}
# kamera kadru „w ruchu” tam, gdzie domyślna ucina rekwizyt: odległość i podniesienie celu
ODL, ODL_GORA = {"swietlikowka": 7.0}, {"swietlikowka": 0.4}
PETY = {"zoledziak": zoledziak, "mchowy_slimak": mchowy_slimak, "lisciolis": lisciolis, "swietlikowka": swietlikowka,
        "jelonek_gaju": jelonek_gaju}
