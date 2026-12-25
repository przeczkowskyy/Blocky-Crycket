# -*- coding: utf-8 -*-
"""Runda 3 (25.12.2026): ciosane bryły „groźnej” siódemki — na cegiełkach Strażnika Pustyni (ścięte bloki z fazą),
wąskie świecące ślepia w cieniu, brwi w V, zęby i kolce jako ostrosłupy, żarzące się pęknięcia."""
from swiat.pustynia_potwory.kamien import belka  # noqa: F401
from swiat.pustynia_potwory.straznik_klepsydry import blok, pylon  # noqa: F401


def zab(p, nazwa, pos, gr, dl, kolor, rot=(0, 0, 0), gl=None, przes=(0.0, 0.0), mat="matowy"):
    """Ostry ząb / kolec: podstawa w pos, czubek w +Y obróconym o rot (180 w X = w dół)."""
    with p.uklad(pos=pos, obrot=rot):
        pylon(p, nazwa, (0, dl / 2.0, 0), (gr, dl, gl or gr), (0, 0), kolor, przes=przes, f=0.0, mat=mat)


def slepia(p, x, y, z, szer, wys, kolor, rdzen, cien, kat=20, ob=10, zrenica=None):
    """Para wąskich skośnych ślepi: ciemny oczodół, świecący trapez opadający do środka, jasny rdzeń (albo pionowa źrenica)."""
    for zn in (1, -1):
        r = (0, zn * ob, zn * kat)
        with p.uklad(pos=(zn * x, y, z), obrot=r):
            blok(p, "Oczodol", (0, wys * 0.12, -0.07 * szer), (szer * 1.5, wys * 1.9, 0.12 * szer), cien, f=0.0)
            pylon(p, "Oko", (0, 0, 0), (szer * 0.8, wys, 0.12 * szer), (szer * 1.1, 0.12 * szer), kolor, f=0.0, mat="swiecacy")
            if zrenica:
                blok(p, "Oko zrenica", (-zn * szer * 0.08, 0, 0.08 * szer), (szer * 0.13, wys * 0.95, 0.05 * szer), zrenica, f=0.0)
            else:
                blok(p, "Oko rdzen", (-zn * szer * 0.1, -wys * 0.08, 0.07 * szer), (szer * 0.42, wys * 0.42, 0.06 * szer), rdzen, f=0.0, mat="swiecacy")


def brew(p, x, y, z, size, kolor, kat=22, ob=12, f=0.05, nazwa="Brew"):
    """Ciężka brew w V: dwie ścięte płyty opadające do środka, wysunięte nad oczy."""
    for zn in (1, -1):
        pylon(p, nazwa, (zn * x, y, z), size, (size[0] * 0.86, size[2] * 0.6), kolor, rot=(8, zn * ob, zn * kat), przes=(0, -size[2] * 0.12), f=f)


def zyla(p, pkt, gr, kolor, nazwa="Zyla"):
    """Żarzące się pęknięcie: łamana cienka rura."""
    p.rura(nazwa, pkt, [gr * 0.3] + [gr] * (len(pkt) - 2) + [gr * 0.3], kolor, "swiecacy", segm=4, gest=1)
