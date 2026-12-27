# -*- coding: utf-8 -*-
"""Nakrycia Ucznia i Tropiciela jako siatki (dziś w grze: klocki z src/shared/StrojeKota.luau). Zestawy z samym
hełmem pod nazwami `klocki_uczen` / `klocki_tropiciel` — nazwy `uczen` i `tropiciel` należą do całych kompletów."""
import copy
import math

from swiat.postacie.helmy_ikony import S, SZ, ZG, kula, loft, linia, _obwod
from swiat.postacie.helmy_ikony_2 import mesh, rondo, stozkowy
from swiat.postacie.helmy_ikony_3 import czasza, pioro, wynik


def kapelusz_ucznia(o):
    pal = dict(o["paleta"], a="343F80", aj="4C5AA4", ad="222A58", g="EEF2FF", s="B8C4DA", sj="E6ECF8", c="23283A")
    cz, _na = rondo("a", "ad", r_out=(1.82, 1.66), y_in=3.3, y_out=lambda k: 3.22 + 0.07 * math.sin(math.radians(2 * k)),
                    grub=0.11, n=56, brzeg="aj", gr_brzeg=0.07)
    os_ = [(0, 3.2, -0.02), (0, 3.55, -0.04), (0, 4.0, -0.08), (0, 4.45, -0.12), (0.1, 4.85, -0.18), (0.4, 5.07, -0.2),
           (0.76, 5.0, -0.2), (1.0, 4.74, -0.18)]
    pr = [1.16, 1.02, 0.7, 0.45, 0.29, 0.19, 0.13, 0.08]
    cz.append(stozkowy(os_, pr, "a", segm=28, ile=26, tony=[{"ny": [0.7, 1.0], "ton": "aj"}]))

    def pow_(k, y, wys):
        for i in range(3):
            y0, y1 = os_[i][1], os_[i + 1][1]
            if y <= y1 or i == 2:
                t = max(0.0, min(1.0, (y - y0) / (y1 - y0)))
                r = pr[i] + (pr[i + 1] - pr[i]) * t
                z0 = os_[i][2] + (os_[i + 1][2] - os_[i][2]) * t
                x, z = _obwod(k, r + wys, r * 0.92 + wys, 2.4, z0)
                return (x, y, z), r

    for k, y, w in ((252, 3.55, 0.2), (302, 3.78, 0.15), (270, 4.1, 0.13), (215, 3.85, 0.14), (335, 3.5, 0.15),
                    (228, 3.45, 0.11), (290, 4.35, 0.09), (20, 3.8, 0.16), (160, 3.7, 0.16), (90, 4.05, 0.14),
                    (55, 3.5, 0.13), (125, 3.45, 0.12)):
        r = pow_(k, y, 0.0)[1]
        v = [pow_(k, y, 0.05)[0]]
        for i in range(10):
            a = math.radians(90 + 36 * i)
            d = w if i % 2 == 0 else w * 0.45
            v.append(pow_(k + math.degrees(d * math.cos(a) / r), y + d * math.sin(a), 0.028)[0])
        v.append(pow_(k, y, -0.03)[0])
        f = []
        for i in range(10):
            j = (i + 1) % 10
            f += [[0, 1 + i, 1 + j], [11, 1 + j, 1 + i]]
        cz.append(mesh(v, f, "g"))
    q = (1.05, 4.6, -0.17)                                                          # dzwoneczek
    cz.append(kula(S, q, 0.19, "s", segm=14, n=10, tony=[{"ny": [0.35, 1.0], "ton": "sj"}]))
    cz.append(linia([(q[0] - 0.12, q[1] - 0.09, q[2] + 0.12), (q[0], q[1] - 0.12, q[2] + 0.16),
                     (q[0] + 0.12, q[1] - 0.09, q[2] + 0.12)], 0.028, "c", segm=5))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA, nasyc=False)


def kaptur_tropiciela(o):
    pal = dict(o["paleta"], a="4C8A36", aj="70AC48", ad="2F5C26", l="6CB83E", lj="9ADA62", z="E0B040")
    K, cz = czasza("a", "ad", rant="aj", r=0.12, otw=63, T=4.2, dol=1.98, czolo=3.3, szpic=-0.0, faldy=0.02,
                   kopula=(3.05, 1.75))
    cz.append(loft(S, [(0, 3.9, -0.15), (0, 4.3, -0.28), (0.04, 4.46, -0.55), (0.08, 4.32, -0.86)],
                   [0.68, 0.36, 0.17, 0.03], [0.6, 0.34, 0.16, 0.03], "a", segm=20, konce=("kopula", "szpic"), ile=15,
                   bez_decymacji=True, tony=[{"ny": [0.7, 1.0], "ton": "aj"}]))        # miękki szpic
    cz.append(linia([K.pkt(270, 3.55, 0.02), K.pkt(264, 3.9, 0.02), (-0.06, 4.14, 0.2)], 0.035, "ad", segm=5))
    for zn in (1, -1):                                                              # brzeg schodzący w V pod brodę
        cz.append(linia([K.pkt(270 + 66 * zn, 2.35, 0.04), K.pkt(270 + 62 * zn, 2.0, 0.04), (0.56 * zn, 1.7, 0.92),
                         (0, 1.54, 0.99)], 0.16, "aj", segm=10, ile=21))
    dol = [K.pkt(270 - 62, 2.0, 0.04), (-0.56, 1.7, 0.92), (0.0, 1.54, 0.99), (0.56, 1.7, 0.92), K.pkt(270 + 62, 2.0, 0.04)]
    gora = [K.pkt(270 - 62, 2.05, -0.05), (-0.55, 1.86, 0.72), (0.0, 1.82, 0.72), (0.55, 1.86, 0.72), K.pkt(270 + 62, 2.05, -0.05)]
    v = dol + gora + [(q[0], q[1], q[2] - 0.06) for q in dol + gora]                # płótno zamknięcia pod brodą
    f = []
    for i in range(4):
        f += [[i, i + 1, i + 6, i + 5], [10 + i, 15 + i, 16 + i, 11 + i], [i, 10 + i, 11 + i, i + 1]]
    cz.append(mesh(v, f, "a"))
    cz += pioro((1.14, 2.95, 0.3), (2.0, 4.55, -0.15), 0.34, "l", "lj", "z", wygiecie=(0.16, 0.0, 0.0))
    cz.append(kula(S, (1.15, 2.98, 0.34), 0.1, "z", segm=8, n=6))
    return wynik(pal, cz, okrywa=SZ.GLOWA_OKRYWA, nasyc=False)


def _zestaw(zid, iid, nazwa, nazwa_en, klasa, uszy, paleta):
    helm = {"id": iid, "rzecz": "helm", "nazwa": nazwa, "nazwa_en": nazwa_en, "paleta": dict(paleta), "ikona": None,
            "siatki": {S: {"kosc": "Head", "budzet": 7600}}, "czesci": [], "uszy": dict(uszy),
            "ukrywa": tuple(ZG.WLOSY_HELMU) + ("^Warkocz",), "przechodzi": ["^Brew", "^Powieka", "^Blizna"],
            "okrywa": list(SZ.GLOWA_OKRYWA), "ujecia": [{"nazwa": "czesc", "kamera": (0.55, 0.3, 1.0)}]}
    z = {"id": zid, "nazwa": "%s (samo nakrycie)" % nazwa, "klasa": klasa, "rzadkosc": "zwykly", "bron": None,
         "tarcza": None, "nazwa_en": nazwa_en, "przedmioty": [helm]}
    return lambda: copy.deepcopy(z)


def _zarejestruj():
    ZG._dolacz()                       # najpierw moduły serii: _dolacz działa tylko na pustym spisie
    ZG.ZESTAWY["klocki_uczen"] = _zestaw("klocki_uczen", "uczen_kapelusz", "Kapelusz Ucznia", "Apprentice Hat", "mag",
                                         {"kolor": "2E3F86", "srodek": "1F2B5E"}, {"u": "F0A6B4"})
    ZG.ZESTAWY["klocki_tropiciel"] = _zestaw("klocki_tropiciel", "tropiciel_kaptur", "Kaptur Tropiciela", "Tracker Hood",
                                             "zwiadowca", {"kolor": "4C9A3C", "srodek": "2F6E2B"}, {"u": "F0A6B4"})


_zarejestruj()


HELMY = {
    "uczen_kapelusz": ("klocki_uczen", kapelusz_ucznia, "Kapelusz Ucznia"),
    "tropiciel_kaptur": ("klocki_tropiciel", kaptur_tropiciela, "Kaptur Tropiciela"),
}
