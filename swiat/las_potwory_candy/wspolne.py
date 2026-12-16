# -*- coding: utf-8 -*-
"""Wspólne dla potworów Lasu w stylu Candy: szkielet, zaczepy i klipy z OBECNEGO modelu + kilka miękkich kształtów.

`z_oryginalu(modul, …)` buduje obecnego potwora (`swiat/postacie/<id>.py`), bierze z niego kości, zaczepy, klipy i wagi
skóry bez żadnej zmiany i oddaje pustego `Stwor`, na który moduły obok kładą nowe bryły.
"""
import math

from swiat.postacie.biblioteka.postac import macierz_obrotu, razy_wektor
from swiat.pustynia_potwory.ksztalty import BIEL, STRONY, TUSZ, Stwor, lu, na_el  # noqa: F401


def z_oryginalu(modul, nazwa, paleta):
    o = modul.zbuduj()
    p = Stwor(o.id + "_candy", nazwa, paleta, skala=o.skala)
    p.kosci, p.zaczepy, p.klipy, p.skora, p.poza_renderu = o.kosci, o.zaczepy, o.klipy, o.skora, o.poza_renderu
    return p


def w(pos, rot, v):
    """Punkt v z układu (pos, rot) w układzie nadrzędnym."""
    q = razy_wektor(macierz_obrotu(*rot), v)
    return tuple(pos[i] + q[i] for i in range(3))


def kolec(p, nazwa, pos, dl, rot, gr, kolor, mat="zwykly", segm=6, prosty=False):
    """Pulchny kolec (podstawa w pos, czubek w +Y obróconym o rot); prosty = zwykły stożek dla drobiazgów."""
    with p.uklad(pos=pos, obrot=rot):
        p._dodaj("toczony", nazwa, (0, dl / 2, 0), (gr, dl, gr), kolor, mat, (0, 0, 0), 0.0, seg=segm, pg=lambda q: [1.0, 1.0],
                 pkt=[[gr * 0.5, -dl / 2], [0.0, dl / 2]] if prosty else [[gr * 0.5, -dl / 2], [gr * 0.4, dl * 0.02], [0.0, dl / 2]])


def tarcza(p, nazwa, pos, sz, wy, gr, kolor, mat="polysk", segm=12):
    """Wypukła owalna płytka na licu (+Z): podstawa w pos, grubość gr — oczy, plamki. O połowę tańsza od kuli."""
    r = sz / 2.0
    return p._dodaj("toczony", nazwa, (pos[0], pos[1], pos[2] + gr / 2), (sz, gr, wy), kolor, mat, (90, 0, 0), 0.0, seg=segm, pg=lambda q: [1.0, wy / float(sz)],
                    pkt=[[r, -gr / 2], [r, -gr * 0.2], [r * 0.72, gr * 0.3], [0.0, gr / 2]])


def oczy(p, el, az, wzn, r, teczowka, spojrz=-0.1, segm=12):
    """Duże oczy z białkiem jak w `Stwor.oczy` (te same proporcje), złożone z tańszych tarcz."""
    for s, zn in STRONY:
        pt, rot = na_el(el, zn * az, wzn, -0.1 * r)
        x = zn * spojrz * r
        with p.uklad(pos=pt, obrot=rot):
            tarcza(p, "Oko obwodka", (0, 0, -0.35 * r), 2.32 * r, 2.62 * r, 0.6 * r, TUSZ, "matowy", segm)
            tarcza(p, "Oko bialko", (0, 0, -0.1 * r), 2.0 * r, 2.3 * r, 0.52 * r, BIEL, segm=segm)
            tarcza(p, "Oko teczowka", (x, -0.08 * r, 0.2 * r), 1.5 * r, 1.75 * r, 0.36 * r, teczowka, segm=segm)
            tarcza(p, "Oko zrenica", (x, -0.06 * r, 0.4 * r), 1.0 * r, 1.28 * r, 0.26 * r, TUSZ, segm=10)
            tarcza(p, "Oko blysk", (x - 0.26 * r, 0.36 * r, 0.56 * r), 0.5 * r, 0.56 * r, 0.18 * r, BIEL, "swiecacy", 8)
            p.kula("Oko blysk maly", (x + 0.26 * r, -0.36 * r, 0.62 * r), (0.26 * r, 0.28 * r, 0.16 * r), BIEL, "swiecacy", segm=6)


def lisc(p, nazwa, pos, dl, sz, rot, kolor, zylka=None, gr=0.24, segm=8):
    """Gruby liść zwężony na końcach: rośnie z pos w kierunku +Y obróconym o rot, płaska strona do +Z."""
    with p.uklad(pos=pos, obrot=rot):
        r = sz / 2.0
        p._dodaj("toczony", nazwa, (0, dl / 2, 0), (sz, dl, sz * gr), kolor, "matowy", (0, 0, 0), 0.0, seg=segm, pg=lambda q: [1.0, float(gr)],
                 pkt=[[0.0, -dl / 2], [r * 0.72, -dl * 0.3], [r, -dl * 0.02], [r * 0.66, dl * 0.28], [0.0, dl / 2]])
        if zylka:
            p.rura(nazwa + " zylka", [(0, dl * 0.08, r * gr * 0.5), (0, dl * 0.5, r * gr * 0.96), (0, dl * 0.82, r * gr * 0.45)], 0.035 * (1 + dl), zylka, segm=5, gest=1)


def grzyb(p, nazwa, pos, h, r, rot=(0, 0, 0), czapka="grzyb", noga="kosc", kropki=2, segm=8):
    """Grzybek: pękata nóżka, pulchny kapelusz i kropki."""
    with p.uklad(pos=pos, obrot=rot):
        p.toczony(nazwa + " nozka", (0, 0, 0), [(r * 0.42, 0), (r * 0.34, h * 1.1)], noga, segm=6)
        p._dodaj("toczony", nazwa + " kapelusz", (0, h + r * 0.4, 0), (2 * r, r, 2 * r), czapka, "zwykly", (0, 0, 0), 0.0, seg=segm, pg=lambda q: [1.0, 1.0],
                 pkt=[[r * 0.9, -r * 0.5], [r, -r * 0.25], [r * 0.7, r * 0.28], [0, r * 0.5]])
        el = ((0, h, 0), (2 * r, 1.8 * r, 2 * r))
        for i in range(kropki):
            pt, ro = (na_el(el, 0, 88, 0.0) if i == 0 else na_el(el, 20 * i, 36, 0.0))
            d = r * (0.62 if i == 0 else 0.46)
            p.kula(nazwa + " kropka", pt, (d, d, d * 0.3), noga, "matowy", rot=ro, segm=6)


def kepa_mchu(p, nazwa, pos, size, rot=(0, 0, 0), ciemny="mech_ciemny", jasny="mech", segm=2, kepy=2):
    """Poducha mchu: ciemny spód i jedna–dwie jasne kępy (duże, okrągłe bryły zamiast płyt)."""
    x, y, z = size
    with p.uklad(pos=pos, obrot=rot):
        p.miekki(nazwa, (0, 0, 0), size, ciemny, kw=0.35, segm=segm)
        p.miekki(nazwa + " kepa", (-x * 0.17, y * 0.3, z * 0.08), (x * 0.62, y * 0.78, z * 0.74), jasny, kw=0.2, segm=segm)
        if kepy > 1:
            p.miekki(nazwa + " kepa", (x * 0.25, y * 0.24, -z * 0.1), (x * 0.46, y * 0.66, z * 0.6), jasny, kw=0.2, segm=segm)


def slepia(p, pt, rot, sz, wy, zn, kolor, zrenica="0E2A14", jasny=None, obwodka=TUSZ, s="L", zr=(0.26, 0.6), obrot=0.0):
    """Świecące oko bez białka (wilk, Strażnik): ciemna obwódka, świecący kolor, pionowa źrenica, dwa błyski."""
    with p.uklad(pos=pt, obrot=rot), p.uklad(obrot=(0, 0, obrot)):
        g = min(sz, wy)
        tarcza(p, "Oko obwodka " + s, (0, 0, -0.12 * g), sz * 1.22, wy * 1.22, 0.28 * g, obwodka, "matowy", 12)
        tarcza(p, "Oko " + s, (0, 0, 0.02 * g), sz, wy, 0.26 * g, kolor, "swiecacy", 12)
        if jasny:
            tarcza(p, "Oko dol " + s, (0, -wy * 0.22, 0.16 * g), sz * 0.6, wy * 0.4, 0.11 * g, jasny, "swiecacy", 8)
        tarcza(p, "Oko zrenica " + s, (-zn * 0.06 * sz, 0, 0.18 * g), sz * zr[0], wy * zr[1], 0.14 * g, zrenica, "polysk", 8)
        p.kula("Oko blysk " + s, (-0.2 * sz, 0.22 * wy, 0.25 * g), (0.26 * g, 0.28 * g, 0.16 * g), BIEL, "swiecacy", segm=6)


def z_na_miekkim(x, y, sr, size, kw):
    """Głębokość przedniej ściany poduszki `miekki` w punkcie (x, y) — do kładzenia twarzy na płaskim licu."""
    hx, hy, hz = (v / 2.0 for v in size)
    u, v = (x - sr[0]) / hx, (y - sr[1]) / hy
    a, b = u, v
    for _ in range(40):                                        # odwrócenie p = q·kw + q/|q|·(1 − kw) dla q = (a, b, 1)
        d = math.sqrt(a * a + b * b + 1.0)
        m = kw + (1 - kw) / d
        a, b = max(-1, min(1, u / m)), max(-1, min(1, v / m))
    return sr[2] + hz * (kw + (1 - kw) / math.sqrt(a * a + b * b + 1.0))
