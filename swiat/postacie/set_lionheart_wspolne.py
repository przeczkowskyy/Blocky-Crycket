# -*- coding: utf-8 -*-
"""SET LIONHEART — wspólne: paleta z ikon, głowa lwa (klata, pas, tarcza), serce, kępka grzywy. Status: propozycja.

Części są w języku zbroje_gladkie / bronie_gladkie (loft, obrot), więc ta sama funkcja buduje ozdobę zbroi i tarczy.
Dla setów Kitsune i Prism: `serce`, `plomien` (kosmyk), `glowa_zwierza` przyjmują tony z palety."""
import math

from swiat.postacie import zbroje_gladkie as ZG

loft, stozek, kula = ZG.loft, ZG.stozek, ZG.kula

# kolory o ton cieplejsze niż na ikonie (ZLECENIE_GORY.md: złoto w grze zielenieje, krem szarzeje)
P = {
    "z": "FFB036", "zj": "FFD96A", "zd": "D67C26", "zc": "9A4E1A",              # złoto
    "o": "F8621C", "oj": "FF9A28", "od": "D63A18", "oc": "A82412",              # grzywa
    "k": "FFD7A3", "kj": "FFF6E4", "kd": "F6C48C", "kc": "E0A56E",              # krem
    "w": "F4F0F8", "wj": "FFFFFF", "wd": "D2C6E0",                              # futro
    "r": "B8264A", "rj": "E24C6A", "rd": "85173A", "rc": "551028",              # karmin
    "br": "A8622A", "brj": "C8823A", "brd": "7A4018",                           # brąz tarczy i podszewki
    "t": "2A1210", "u": "F59A86", "sr": "FF2E63", "srj": "FF8CA8",              # tusz, róż ucha, serce
    "ojj": "FFB84A", "zo": "EE9A2E",                                            # światło grzywy, złoto grzywy lwa
    "b": "FFEBCB", "bj": "FFF9EC", "bd": "F0D2A2", "bc": "CFA878",              # kremowa biel napierśnika
}


def plomien(S, p0, p1, w, ton, jasny=None, cien=None, grub=0.075, wyg=0.0, szer=None, segm=5, czubek=0.04):
    """Kosmyk grzywy / płomień od nasady p0 do czubka p1: pulchny, ze szpicem; `wyg` = wygięcie czubka w bok
    (w płaszczyźnie XY, ułamek długości); `szer` = kierunek szerokości (domyślnie w płaszczyźnie XY)."""
    d = [p1[i] - p0[i] for i in range(3)]
    dl = math.sqrt(sum(v * v for v in d)) or 1.0
    bok = (-d[1] / dl, d[0] / dl, 0.0)
    if abs(bok[0]) + abs(bok[1]) < 0.1:
        bok = (1.0, 0.0, 0.0)
    pkt = []
    for u, k in ((0.0, 0.0), (0.4, 0.55), (0.75, 0.75), (1.0, 0.0)):
        pkt.append(tuple(p0[i] + d[i] * u + bok[i] * wyg * dl * (k if u < 1 else -0.25) for i in range(3)))
    tt = []
    if jasny:
        tt.append({"kat": [20, 100], "ton": jasny})
    if cien:
        tt.append({"kat": [190, 350], "ton": cien})
    return loft(S, pkt, [w * 0.8, w, w * 0.68, w * czubek], [grub * 0.7, grub, grub * 0.7, grub * max(0.1, czubek)], ton, n=2.0,
                segm=segm, szer=szer or bok, konce=("kopula", "szpic"), kopula=0.5, bez_decymacji=True, tony=tt)


def serce(S, c, r, ton="sr", ramka="z", ramka_jasny="zj", gl=0.5):
    """Wypukłe serce (przód +Z) na złotej podkładce; r = pół szerokości. `ramka` wystaje spod serca."""
    x, y, z = c
    czesci = []

    def bryly(rr, zz, t, tony, g):
        s = [kula(S, (x + sx * rr * 0.46, y + rr * 0.24, zz), rr * 0.58, t, skala=(1.0, 1.0, g), segm=10, n=6,
                  tony=tony) for sx in (-1, 1)]
        s.append(loft(S, [(x, y + rr * 0.22, zz), (x, y - rr * 0.34, zz), (x, y - rr * 1.02, zz)],
                      [rr * 0.99, rr * 0.66, rr * 0.05], [rr * 0.58 * g * 0.92, rr * 0.48 * g, rr * 0.04], t, n=2.0,
                      segm=10, konce=("plaski", "szpic"), bez_decymacji=True, tony=tony))
        return s
    if ramka:
        czesci += bryly(r * 1.32, z - r * 0.16, ramka, [{"ny": [0.4, 1.0], "ton": ramka_jasny}], gl * 0.7)
    czesci += bryly(r, z + r * 0.08, ton, [], gl)
    return czesci


def blysk_serca(S, c, r, ton="wj", gl=0.5):
    """Biała kropka połysku na sercu (z ikony)."""
    return [kula(S, (c[0] - r * 0.45, c[1] + r * 0.42, c[2] + r * (0.08 + 0.58 * gl)), r * 0.17, ton,
                 skala=(1.0, 1.35, 0.6), segm=6, n=4)]


def odchudz(czesci, f=0.7):
    """Mniej trójkątów w małych ozdobach: mniej ścian w przekroju i co drugi pierścień kul."""
    for c in czesci:
        if "segm" in c:
            c["segm"] = max(5, int(round(c["segm"] * f)))
        if c["typ"] == "obrot" and len(c["profil"]) > 6:
            p = c["profil"]
            c["profil"] = p[:-1:2] + [p[-1]]
    return czesci


def glowa_zwierza(S, c, r, siersc=("z", "zj", "zd"), pysk=("k", "kj"), oczy="wj", nos="brd", obrys="zc", ryk=False,
                  grzywa=None, plaskosc=1.0, kly=False, drobny=False):
    """Głowa lwa w płaskorzeźbie przodem do +Z; c = środek czoła na płaszczyźnie podłoża, r = pół szerokości twarzy.
    Proporcje z ikon: szeroka, kanciasta twarz, szeroki nos, dwie duże poduszki pyska, brwi zbiegające się nad nosem.
    `grzywa(p)` zwraca części grzywy (p = funkcja (u, v, w) -> punkt); `ryk` — otwarta paszcza (tarcza), `kly` — dwa kły."""
    x, y, z = c
    s, sj, sd = siersc
    pj, pjj = pysk
    g = plaskosc
    A, B = (8, 5) if drobny else (10, 6)
    SZ_ = ("szpic", "szpic")                                      # końce cienkich brył: płaskie denko zamiast kopuły (taniej)

    def p(u, v, w):
        return (x + u * r, y + v * r, z + w * r * g)
    cz = list(grzywa(p)) if grzywa else []
    cz.append(kula(S, p(0, 0.02, 0.16), r, s, skala=(0.98, 0.98, 0.46 * g), segm=A + 4, n=B + 2,
                   tony=[{"ny": [0.45, 1.0], "ton": sj}, {"ny": [-1.0, -0.55], "ton": sd}]))
    for sx in (-1, 1):
        cz.append(kula(S, p(sx * 0.80, 0.70, 0.26), r * 0.30, s, skala=(1.0, 1.0, 0.6), segm=A, n=B,
                       tony=[{"ny": [0.3, 1.0], "ton": sj}]))                                      # ucho
        cz.append(kula(S, p(sx * 0.80, 0.68, 0.42), r * 0.17, "u" if ryk else sd, skala=(1.0, 1.0, 0.5), segm=8, n=4))
        cz.append(kula(S, p(sx * 0.56, -0.20, 0.36), r * 0.40, s, skala=(1.0, 0.95, 0.55), segm=A, n=B))      # policzek
        if oczy:                                                 # ślepie: ciemny migdał i jasne wnętrze, zwężone ku skroni
            cz.append(loft(S, [p(sx * 0.17, 0.02, 0.62), p(sx * 0.40, 0.11, 0.60), p(sx * 0.66, 0.24, 0.48)],
                           [r * 0.09, r * 0.15, r * 0.05], r * 0.07, obrys, segm=8, szer=(0, 1, 0), konce=SZ_, bez_decymacji=True))
            cz.append(loft(S, [p(sx * 0.23, 0.04, 0.70), p(sx * 0.40, 0.11, 0.68), p(sx * 0.58, 0.20, 0.57)],
                           [r * 0.05, r * 0.092, r * 0.03], r * 0.055, oczy, segm=6, szer=(0, 1, 0), konce=SZ_, bez_decymacji=True))
        cz.append(loft(S, [p(sx * 0.08, 0.14, 0.76), p(sx * 0.36, 0.33, 0.74), p(sx * 0.72, 0.46, 0.50)],
                       [r * 0.09, r * 0.125, r * 0.05], r * 0.085, sj, segm=6, szer=(0, 1, 0), konce=SZ_, bez_decymacji=True,
                       tony=[{"ny": [-1.0, -0.2], "ton": sd}]))                                    # brew
    cz.append(loft(S, [p(0, 0.62, 0.50), p(0, 0.22, 0.66), p(0, -0.10, 0.80)], [r * 0.15, r * 0.15, r * 0.23],
                   r * 0.13, sj, segm=8, konce=SZ_, bez_decymacji=True))                          # grzbiet nosa
    cz.append(loft(S, [p(-0.21, -0.13, 0.90), p(0, -0.17, 0.98), p(0.21, -0.13, 0.90)], [r * 0.07, r * 0.13, r * 0.07], r * 0.09, nos,
                   segm=8, szer=(0, 1, 0), konce=SZ_, bez_decymacji=True))                        # nos
    for sx in (-1, 1):                                            # poduszki pyska: szerokie, sięgają policzków
        cz.append(kula(S, p(sx * 0.29, -0.43, 0.68), r * 0.37, pj, skala=(1.12, 0.80, 0.70), segm=A, n=B,
                       tony=[{"ny": [0.25, 1.0], "ton": pjj}]))
    if ryk:
        cz.append(kula(S, p(0, -0.86, 0.50), r * 0.44, "rc", skala=(1.08, 0.95, 0.55), segm=A, n=B))
        cz.append(kula(S, p(0, -0.98, 0.68), r * 0.24, "rj", skala=(1.15, 0.72, 0.5), segm=8, n=5))
        cz.append(kula(S, p(0, -1.27, 0.52), r * 0.32, pj, skala=(1.45, 0.58, 0.8), segm=A, n=B, tony=[{"ny": [0.25, 1.0], "ton": pjj}]))
        for sx in (-1, 1):
            cz.append(kula(S, p(sx * 0.46, -0.98, 0.42), r * 0.22, pj, skala=(0.8, 1.7, 0.7), segm=8, n=5))      # kącik paszczy
            cz.append(stozek(S, p(sx * 0.32, -0.62, 0.86), p(sx * 0.29, -0.90, 0.88), r * 0.115, "wj", segm=6))
            cz.append(stozek(S, p(sx * 0.29, -1.16, 0.80), p(sx * 0.27, -0.96, 0.84), r * 0.085, "wj", segm=6))
    else:
        cz.append(kula(S, p(0, -0.74, 0.52), r * 0.29, pj, skala=(1.35, 0.72, 0.66), segm=8, n=5))
        cz.append(loft(S, [p(0, -0.26, 1.00), p(0, -0.44, 0.97)], r * 0.035, r * 0.035, nos, segm=5, konce=SZ_, bez_decymacji=True))
        for sx in (-1, 1):
            if not kly:
                cz.append(loft(S, [p(sx * 0.02, -0.46, 0.97), p(sx * 0.24, -0.62, 0.95), p(sx * 0.50, -0.55, 0.86)], r * 0.035,
                               r * 0.035, nos, segm=5, konce=SZ_, bez_decymacji=True))
            else:
                cz.append(stozek(S, p(sx * 0.42, -0.60, 0.92), p(sx * 0.40, -0.92, 0.98), r * 0.10, "wj", segm=5))
    return cz


def puch(S, krzywa, ile, r, rnd, tony=("wj", "w", "wd"), skala=(1.0, 0.95, 1.0), segm=8, n=5):
    """Puchaty biały rąbek z kłębków wzdłuż zamkniętej krzywej `krzywa(u)`; `r` = promień kłębka."""
    j, b, d = tony
    cz = []
    for i in range(ile):
        f = 1.08 if i % 2 else 0.90
        cz.append(kula(S, krzywa((i + 0.5) / ile), r * f * (1.0 + rnd.uniform(-0.05, 0.05)), b, skala=skala, segm=segm,
                       n=n, bez_decymacji=True, tony=[{"ny": [0.45, 1.01], "ton": j}, {"ny": [-1.01, -0.35], "ton": d}]))
    return cz
