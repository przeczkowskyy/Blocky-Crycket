# -*- coding: utf-8 -*-
"""Napisy, licznik poziomu i plansza końcowa reklamy z gry. Czas t w sekundach reklamy; m = moduł montaz_gra."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

_p = {}


def wsk(t, od, czas=0.22):
    """Wejście sprężyste: 0 → 1 z przeskokiem."""
    u = (t - od) / czas
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1 - math.exp(-6 * u) * math.cos(9 * u)


def wyj(t, do, czas=0.12):
    return min(1.0, max(0.0, (do - t) / czas))


def slowa(m, k, t, linie, od, do, cx=540, cy=1330, px=96):
    """Napis z kilku wierszy; wiersz = [(tekst, kolor, chwila)…]; każde słowo wskakuje w swojej chwili."""
    if not od <= t < do:
        return
    a = wyj(t, do)
    for i, w in enumerate(linie):
        f = m.czc(px)
        odst = f.getlength(" ")
        szer = [f.getlength(x[0].upper()) for x in w]
        x = cx - (sum(szer) + odst * (len(w) - 1)) / 2
        y = cy + (i - (len(linie) - 1) / 2) * px * 1.12
        for (txt, kol, od_s), s in zip(w, szer):
            q = wsk(t, od_s)
            if q > 0:
                m.wklej(k, m.napis(txt, kol, px), x + s / 2, y, 0.55 + 0.45 * q, a)
            x += s + odst


def poziom(m, k, t, tekst, od, do, cy=430, px=150, kol=None):
    """Duży licznik poziomu: podskok przy zmianie."""
    if not od <= t < do:
        return
    q = wsk(t, od, 0.26)
    s = 1 + 0.35 * math.exp(-(t - od) * 9)
    m.wklej(k, m.napis(tekst, kol or m.ZOLTY, px, 0.10, gradient=(255, 160, 40) if kol is None else None), 540, cy, (0.4 + 0.6 * q) * s, wyj(t, do))


def logo(m, szer):
    if ("logo", szer) not in _p:
        im = Image.open(m.LOGO).convert("RGBA")
        im = im.crop(im.getbbox())
        im = im.resize((szer, int(im.size[1] * szer / im.size[0])), Image.LANCZOS)
        c = Image.new("RGBA", (im.size[0] + 160, im.size[1] + 160), (0, 0, 0, 0))
        cien = Image.new("L", c.size, 0)
        cien.paste(im.getchannel("A"), (80, 92))
        cien = cien.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.6))
        c.paste(Image.new("RGBA", c.size, (10, 10, 30, 255)), (0, 0), cien)
        c.alpha_composite(im, (80, 80))
        _p[("logo", szer)] = c
    return _p[("logo", szer)]


def pigulka(m, tekst, ile, szer=760, wys=126):
    """Pole wyszukiwania z lupą i wpisywaną nazwą."""
    kl = ("pig", tekst, ile)
    if kl not in _p:
        w2, h2 = szer * 2, wys * 2
        c = Image.new("RGBA", (w2 + 80, h2 + 100), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle((40, 54, 40 + w2, 54 + h2), h2 // 2, fill=(10, 10, 30, 120))
        c = c.filter(ImageFilter.GaussianBlur(12))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle((40, 40, 40 + w2, 40 + h2), h2 // 2, fill=(255, 255, 255, 255), outline=(28, 26, 60, 255), width=10)
        r = 38
        x, y = 40 + 110, 40 + h2 // 2 - 8
        d.ellipse((x - r, y - r, x + r, y + r), outline=(28, 26, 60, 255), width=15)
        d.line((x + r * .72, y + r * .72, x + r * 1.75, y + r * 1.75), fill=(28, 26, 60, 255), width=19)
        f = m.czc(116)
        d.text((40 + 220, 40 + h2 / 2 + 10), tekst[:ile], font=f, fill=(28, 26, 60, 255), anchor="lm")
        if ile < len(tekst):
            x = 40 + 226 + f.getlength(tekst[:ile])
            d.rectangle((x, 40 + 62, x + 9, 40 + h2 - 62), fill=(255, 120, 60, 255))
        _p[kl] = c.resize((c.size[0] // 2, c.size[1] // 2), Image.LANCZOS)
    return _p[kl]


def przyciemnij(k, sila):
    a = np.asarray(k).astype(np.float32)
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    g = 1 - sila * (0.45 + 0.55 * np.clip(np.abs(yy - 0.42) / 0.45, 0, 1))
    a[..., :3] *= g
    k.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))


def koniec(m, k, t, od, t_out, t_free, t_szukaj, do):
    """Plansza: logo, OUT NOW, PLAY FREE ON ROBLOX, wyszukiwarka."""
    if t < od:
        return
    przyciemnij(k, 0.38 * min(1, (t - od) / 0.25))
    q = wsk(t, od, 0.3)
    m.wklej(k, logo(m, 900), 540, 520 + 6 * math.sin((t - od) * 2.2), max(0.02, q) * (1 + 0.012 * math.sin((t - od) * 3)), min(1, (t - od) / 0.08))
    if t >= t_out:
        s = 1 + 0.10 * math.exp(-(t - t_out) * 8) + 0.02 * math.sin((t - t_out) * math.pi * 2)
        m.wklej(k, m.napis("OUT NOW!", m.ZOLTY, 192, 0.10, gradient=(255, 150, 30)), 540, 960, (0.4 + 0.6 * wsk(t, t_out)) * s)
    if t >= t_free:
        m.wklej(k, m.napis("PLAY FREE ON ROBLOX", m.BIALY, 84), 540, 1130, 0.4 + 0.6 * wsk(t, t_free))
    if t >= t_szukaj:
        ile = min(10, int((t - t_szukaj) / 0.055) + 1)
        m.wklej(k, pigulka(m, "CatCraftia", ile), 540, 1285, 0.5 + 0.5 * wsk(t, t_szukaj))


def koniec2(m, k, t, od, t_out, t_free, t_szukaj, t_sklad, do):
    """Plansza końcowa, która po chwili podjeżdża do góry i odsłania obraz pod spodem (na puentę)."""
    if t < od:
        return
    u = min(1.0, max(0.0, (t - t_sklad) / 0.38))
    u = u * u * (3 - 2 * u)

    def mie(a, b):
        return a + (b - a) * u
    if u < 1:
        przyciemnij(k, 0.38 * min(1, (t - od) / 0.25) * (1 - 0.65 * u))
    else:
        przyciemnij(k, 0.133)
    q = wsk(t, od, 0.3)
    m.wklej(k, logo(m, 900), 540, mie(500, 292) + 6 * math.sin((t - od) * 2.2), max(0.02, q) * (1 + 0.012 * math.sin((t - od) * 3)) * mie(1, 0.62), min(1, (t - od) / 0.08))
    if t >= t_out:
        s = 1 + 0.10 * math.exp(-(t - t_out) * 8) + 0.02 * math.sin((t - t_out) * math.pi * 2)
        m.wklej(k, m.napis("OUT NOW!", m.ZOLTY, 192, 0.10, gradient=(255, 150, 30)), 540, mie(950, 524), (0.4 + 0.6 * wsk(t, t_out)) * s * mie(1, 0.66))
    if t >= t_free:
        m.wklej(k, m.napis("PLAY FREE ON ROBLOX", m.BIALY, 84), 540, mie(1125, 638), (0.4 + 0.6 * wsk(t, t_free)) * mie(1, 0.74))
    if t >= t_szukaj:
        ile = min(10, int((t - t_szukaj) / 0.055) + 1)
        m.wklej(k, pigulka(m, "CatCraftia", ile), 540, mie(1285, 742), (0.5 + 0.5 * wsk(t, t_szukaj)) * mie(1, 0.74))


def gora(k, sila):
    """Łagodne przyciemnienie samej góry kadru pod napisy; dół zostaje jasny (tam gra postać)."""
    a = np.asarray(k).astype(np.float32)
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    u = np.clip((0.56 - yy) / 0.40, 0, 1)
    a[..., :3] *= 1 - sila * u * u * (3 - 2 * u)
    k.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))


def koniec3(m, k, t, od, t_out, t_free, t_szukaj, ta=0.5):
    """Plansza końcowa na stałe w górnej połowie; na dole postać tańczy i zaprasza. `ta` = co ile sekund napis „OUT NOW!” podskakuje (rytm)."""
    if t < od:
        return
    gora(k, 0.34 * min(1, (t - od) / 0.25))
    q = wsk(t, od, 0.3)
    m.wklej(k, logo(m, 900), 540, 262 + 5 * math.sin((t - od) * 2.2), max(0.02, q) * (1 + 0.010 * math.sin((t - od) * 3)) * 0.70, min(1, (t - od) / 0.08))
    if t >= t_out:
        bit = math.exp(-((t - t_out) % ta) * 9)
        m.wklej(k, m.napis("OUT NOW!", m.ZOLTY, 192, 0.10, gradient=(255, 150, 30)), 540, 528, (0.4 + 0.6 * wsk(t, t_out)) * (0.86 + 0.045 * bit + 0.10 * math.exp(-(t - t_out) * 8)))
    if t >= t_free:
        m.wklej(k, m.napis("PLAY FREE ON ROBLOX", m.BIALY, 84), 540, 668, (0.4 + 0.6 * wsk(t, t_free)) * 0.86)
    if t >= t_szukaj:
        ile = min(10, int((t - t_szukaj) / 0.055) + 1)
        m.wklej(k, pigulka(m, "CatCraftia", ile), 540, 786, (0.5 + 0.5 * wsk(t, t_szukaj)) * 0.80)


def dymek(m, k, t, slowa_, od, do, cx, cy, szer, wys, ogon, px=74):
    """Dymek komiksowy z ogonem; slowa_ = [[(tekst, kolor, chwila)…] wiersze], ogon = (x, y) czubka w kadrze."""
    if not od <= t < do:
        return
    ile = sum(1 for w in slowa_ for x in w if t >= x[2])
    kl = ("dym", tuple(tuple(w) for w in slowa_), ile, szer, wys, ogon, cx, cy)
    if kl not in _p:
        s = 2
        x0, y0 = min(cx - szer / 2, ogon[0]) - 40, min(cy - wys / 2, ogon[1]) - 40
        x1, y1 = max(cx + szer / 2, ogon[0]) + 40, max(cy + wys / 2, ogon[1]) + 40
        im = Image.new("RGBA", (int((x1 - x0) * s), int((y1 - y0) * s)), (0, 0, 0, 0))
        c = lambda x, y: ((x - x0) * s, (y - y0) * s)
        # ogon wychodzi z dolnej krawędzi w stronę czubka
        bx = min(max(ogon[0] - 40, cx - szer / 2 + 90), cx + szer / 2 - 120)
        kont, biel = (28, 26, 60, 255), (255, 255, 255, 255)

        def ksztalt(d, dr, kol):
            a, b = c(cx - szer / 2 - dr, cy - wys / 2 - dr), c(cx + szer / 2 + dr, cy + wys / 2 + dr)
            d.rounded_rectangle(a + b, (62 + dr) * s, fill=kol)
            g = 1.0 + dr / 46.0
            d.polygon([c(bx - 34 * g, cy + wys / 2 - 26), c(bx + 40 * g, cy + wys / 2 - 26), c(ogon[0] + dr * 0.9, ogon[1] + dr * 1.5)], fill=kol)
        cien = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ksztalt(ImageDraw.Draw(cien), 9, (10, 10, 30, 120))
        im.alpha_composite(cien.filter(ImageFilter.GaussianBlur(14)), (0, 14))
        d = ImageDraw.Draw(im)
        ksztalt(d, 9, kont)
        ksztalt(d, 0, biel)
        f = m.czc(px * s)
        nr = 0
        for i, w in enumerate(slowa_):
            sz = [f.getlength(x[0].upper()) for x in w]
            od_x = (cx - x0) * s - (sum(sz) + f.getlength(" ") * (len(w) - 1)) / 2
            y = (cy - y0 + (i - (len(slowa_) - 1) / 2) * px * 1.08 + px * 0.06) * s
            for (tx, kol, _), q in zip(w, sz):
                nr += 1
                if nr <= ile:
                    d.text((od_x, y), tx.upper(), font=f, fill=kol + (255,), anchor="lm")
                od_x += q + f.getlength(" ")
        im = im.resize((im.size[0] // s, im.size[1] // s), Image.LANCZOS)
        _p[kl] = (im, x0, y0)
    im, x0, y0 = _p[kl]
    q = 0.3 + 0.7 * wsk(t, od, 0.24)
    # rośnie z czubka ogona
    ox, oy = ogon[0] - x0, ogon[1] - y0
    m.wklej(k, im, ogon[0] + (im.size[0] / 2 - ox) * q, ogon[1] + (im.size[1] / 2 - oy) * q, q, wyj(t, do))
