# -*- coding: utf-8 -*-
"""Kulisy Gór-pasa — NIESYMETRYCZNE (plan krainy §2): lewa strona rośnie trzema tarasami coraz wyżej aż do Krzywego
Rogu, prawa to urwisko z barierką, morzem chmur i szczytami w chmurach; tylko na Wietrznej Przełęczy ściana stoi też
po prawej. Do tego wodospad, kolejka linowa, okruszki Szlaku (kopczyki, słupy z dzwonkami, chorągiewki), drobiazgi
stref i niewidzialne ściany."""
import math
import random

from swiat.gory_pas import bryly
from swiat.gory_pas.kontekst import CHMURY_Y, FLAGI, POLE, POTOK, SCIANA_V, SZCZELINA, TARASY, U, U0

WODOSPAD = (531.0, 549.0)
JASKINIA = (749.0, 771.0)
ROG = (906.0, 958.0)            # pod Krzywym Rogiem trzeci taras nie dostaje własnych turni
WIERZCH = {   # kolor wierzchu tarasów 1–3 w strefie
    "oboz": ("go_laka_cien", "go_laka", "go_laka_jasna"), "hala": ("go_laka_cien", "go_laka", "go_laka_jasna"),
    "nory": ("go_murawa_cien", "go_murawa", "go_piarg_jasny"), "przelecz": ("go_murawa", "go_piarg_jasny", "go_snieg_cien"),
    "polka": ("go_snieg", "go_snieg", "go_snieg"), "krag": ("go_snieg_cien", "go_snieg", "go_snieg"),
    "brama": ("go_snieg", "go_snieg", "go_snieg")}
TURNIE = {"oboz": (1.0, 13, 22, 0.2), "hala": (1.0, 14, 26, 0.22), "nory": (1.0, 15, 28, 0.3), "przelecz": (1.0, 17, 31, 0.42),
          "polka": (1.0, 17, 31, 0.55), "krag": (1.0, 15, 27, 0.55), "brama": (1.0, 13, 23, 0.6)}   # (szansa, wys od, do, śnieg)


def _los_porostow(K):
    """Osobne losowanie dla porostów i mchu — zmiana ich liczby nie przestawia reszty mapy."""
    if not hasattr(K, "rnd_porosty"):
        K.rnd_porosty = random.Random(4721)
    return K.rnd_porosty


def _czlony(a=6.0, b=968.0, rnd=None, wymuszone=()):
    """Podział u na człony 17–27 st; odcinki `wymuszone` (o_od, o_do, znak) wypadają dokładnie na granicach."""
    o, out = a, []
    wym = sorted(wymuszone)
    while o < b - 0.5:
        zn = None
        o2 = min(b, o + rnd.uniform(17, 27))
        for w0, w1, z in wym:
            if abs(o - w0) < 0.01:
                o2, zn = w1, z
                break
            if o < w0 < o2 + 6:
                o2 = w0
                break
        if b - o2 < 9:
            o2 = b
        out.append((o, o2, zn))
        o = o2
    return out


def lewa_sciana(s, K):
    """Lewa ściana: trzy tarasy (czoła na v ok. −38, −52, −68), każdy człon skręcony i innej wysokości; na wierzchach
    świerki, szałasy, kosodrzewina, kopczyki; na trzecim tarasie turnie. Zwraca statystykę."""
    rnd = K.rnd
    st = {"czlony": 0, "turnie": 0, "swierki": 0, "szalasy": 0}
    ostatni_szalas = -99.0
    K.h3_czlony = []
    for o, o2, znak in _czlony(rnd=rnd, wymuszone=((WODOSPAD[0], WODOSPAD[1], "wodospad"), (JASKINIA[0], JASKINIA[1], "jaskinia"))):
        um = U((o + o2) / 2.0)
        sid = K.strefa(um)
        h1, h2, h3 = (h * rnd.uniform(0.88, 1.13) for h in K.tarasy(um))
        prosto = znak is not None
        if prosto:
            h1, h2, h3 = K.tarasy(um)
        f1 = -38.6 if prosto else -38.4 - rnd.uniform(0, 2.2)
        f2 = -52.0 if prosto else -51.0 - rnd.uniform(0, 2.6)
        f3 = -68.0 if prosto else -66.5 - rnd.uniform(0, 2.6)
        w1, w2, w3 = WIERZCH[sid]
        K.h3_czlony.append((o - 1.4, o2 + 1.4, h3))
        with s.grupa("Kulisy/Lewa/O_%02d" % int(o // 64)):
            sk = 0.0 if prosto else None
            k1 = rnd.choice(("go_skala_przel", "go_skala_przel_cien") if sid == "przelecz" else ("go_skala", "go_skala_cien"))
            cu1, cv1, ry1 = bryly.lawa_skalna(s, rnd, U(o) - 1.0, U(o2) + 1.0, f1, -54.0, h1, k1, wierzch=w1,
                                              warstwy=2 if h1 > 10 else 1, skret=sk, nazwa="Taras 1")
            if sid == "przelecz" and znak != "wodospad":                   # porosty na czole: nieliczne kępki (ochra, rdza, szarozielony)
                with s.cechy(kolizja=False, cien=False), s.uklad(pos=(cu1, 0.0, cv1), obrot=(0, ry1, 0)):
                    for _ in range(rnd.choice((2, 3, 3, 4))):              # losowania jak w szkicu 2 — reszta mapy zostaje bez zmian
                        _ = (rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.choice((0, 1, 2, 3)), rnd.uniform(0, 1))
                    rp = _los_porostow(K)
                    for _ in range(rp.choice((0, 1, 1, 2))):
                        bryly.porost(s, rp, rp.uniform(-0.4, 0.4) * (o2 - o), rp.uniform(2.0, min(9.0, max(3.0, h1 - 2.0))), abs(-54.0 - f1) / 2.0, 1.0,
                                     rp.choice(("go_porost_ochra", "go_porost_rdza", "go_porost_zielony", "go_porost_zielony")))
            with s.cechy(kolizja=False):
                bryly.lawa_skalna(s, rnd, U(o) - 1.2, U(o2) + 1.2, f2, -70.0, h2, rnd.choice(("go_skala", "go_skala_jasna")), wierzch=w2,
                                  warstwy=1, skret=sk, nazwa="Taras 2", y_spod=-0.9)
                with s.cechy(cien=False):
                    bryly.lawa_skalna(s, rnd, U(o) - 1.4, U(o2) + 1.4, f3, -88.0, h3, rnd.choice(("go_skala_jasna", "go_skala_dal")), wierzch=w3,
                                      warstwy=1, skret=0.0 if prosto else rnd.uniform(-3.5, 3.5), nazwa="Taras 3", y_spod=-0.8)
            st["czlony"] += 1
            if not prosto:                                              # przypora łamie długą płaszczyznę czoła
                hh = h1 * rnd.uniform(0.45, 0.85)
                s.blok("Taras 1 przypora", (um + rnd.uniform(-0.35, 0.35) * (o2 - o), hh / 2.0 - 0.5, f1 + 0.4), (rnd.uniform(3.0, 4.5), hh + 1.0, 2.8),
                       rnd.choice(("go_skala_jasna", "gr_granit_jasny", "go_skala")), rot=(rnd.uniform(-4, 4), rnd.uniform(-8, 8), rnd.uniform(-5, 5)))
                with s.cechy(kolizja=False):
                    if rnd.random() < 0.45:                                 # mniejsza turnia na tyle drugiego tarasu
                        w2t = rnd.uniform(8, 13)
                        st["turnie"] += 1
                        bryly.turnia(s, rnd, um + rnd.uniform(-0.3, 0.3) * (o2 - o), -63.5, h2 - 1.0, w2t * 1.1, 9.0, w2t,
                                     czubek=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.2, 0.2)), snieg=None if sid in ("oboz", "hala", "nory") else 0.4,
                                     ry=rnd.uniform(-10, 10), kolory=("go_skala_jasna", "go_skala", "go_skala_cien", "go_skala"))
            if znak == "wodospad":
                _wodospad(s, K, um, h1, h2, h3)
                continue
            if znak == "jaskinia":
                continue
            dl = o2 - o
            with s.cechy(kolizja=False):
                # turnia na trzecim tarasie
                if rnd.random() < 0.35:                                     # szczyty trzeciego tarasu stawia gran()
                    bryly.glaz(s, rnd, um + rnd.uniform(-5, 5), -76.0, rnd.uniform(3.0, 4.6), y=h3, kolor="go_skala_dal",
                               snieg=sid in ("przelecz", "polka", "krag", "brama"), odlamki=1)
                # wierzch tarasu 1 i 2: zależnie od strefy
                if sid in ("oboz", "hala"):
                    if sid == "hala" and o - ostatni_szalas > 55 and dl > 19 and rnd.random() < 0.8:
                        bryly.szalas(s, rnd, um + rnd.uniform(-2, 2), -45.5, h1 + 0.4, rnd.uniform(-12, 12), sk=1.15)
                        ostatni_szalas = o
                        st["szalasy"] += 1
                        bryly.swierk(s, rnd, um + dl * 0.38, -47.0, h1 + 0.4, rnd.uniform(7, 9.5), pietra=2)
                        st["swierki"] += 1
                    else:
                        for _ in range(rnd.choice((1, 2, 2, 3))):
                            bryly.swierk(s, rnd, um + rnd.uniform(-0.42, 0.42) * dl, rnd.uniform(-49.5, -42.5), h1 + 0.4, rnd.uniform(6.5, 10.5), pietra=2)
                            st["swierki"] += 1
                    for _ in range(rnd.choice((1, 2, 2))):
                        bryly.swierk(s, rnd, um + rnd.uniform(-0.45, 0.45) * dl, rnd.uniform(-65, -56), h2 + 0.4, rnd.uniform(7, 11), pietra=1)
                        st["swierki"] += 1
                    if rnd.random() < 0.5:
                        s.blok("Wrzos na tarasie", (um + rnd.uniform(-0.3, 0.3) * dl, h1 + 0.62, -41.5), (rnd.uniform(3, 6), 0.3, 2.4), "go_wrzos",
                               rot=(0, rnd.uniform(-20, 20), 0))
                elif sid == "nory":
                    bryly.kosowka(s, rnd, um + rnd.uniform(-0.35, 0.35) * dl, rnd.uniform(-47, -42), h1 + 0.3, sk=rnd.uniform(1.1, 1.5))
                    bryly.kosowka(s, rnd, um + rnd.uniform(-0.35, 0.35) * dl, rnd.uniform(-63, -57), h2 + 0.3, sk=rnd.uniform(1.3, 1.8))
                    s.klin("Piarg", (um + rnd.uniform(-0.2, 0.2) * dl, h1 + 2.2, -49.6), (dl * rnd.uniform(0.4, 0.7), 4.6, 5.0), "go_piarg", rot=(0, 180, 0))
                    if rnd.random() < 0.45:
                        bryly.swierk(s, rnd, um + rnd.uniform(-0.4, 0.4) * dl, -45.0, h1 + 0.4, rnd.uniform(6, 8.5), pietra=2)
                        st["swierki"] += 1
                    if rnd.random() < 0.6:
                        bryly.glaz(s, rnd, um + rnd.uniform(-0.4, 0.4) * dl, -43.5, rnd.uniform(1.6, 2.6), y=h1 + 0.3, mech="gr_mech_jasny")
                elif sid == "przelecz":
                    # zaspa nawiana pod ścianę: biała linia oddziela łupek gruntu od łupka ściany
                    niska = K.od_wezla(um, f1 + 2.0) < 13.0 + dl * 0.45          # przy zagrodzie zaspa niższa niż 1,6
                    s.klin("Zaspa u stóp ściany", (um + rnd.uniform(-0.1, 0.1) * dl, 0.6 if niska else 1.0, f1 + 1.7),
                           (dl * rnd.uniform(0.6, 0.85), 1.4 if niska else 2.2, 3.8), "go_snieg", rot=(0, 180, 0))
                    if rnd.random() < 0.5 and not niska:
                        bryly.kosowka(s, rnd, um + rnd.uniform(-0.4, 0.4) * dl, f1 + 2.6, 0.0, sk=rnd.uniform(0.9, 1.2))
                    if rnd.random() < 0.55:
                        bryly.kopczyk(s, rnd, um + rnd.uniform(-0.3, 0.3) * dl, -42.0, rnd.uniform(2.4, 3.6), y=h1 + 0.5, flaga=rnd.choice(FLAGI), snieg=True)
                    s.blok("Płat śniegu", (um + rnd.uniform(-0.2, 0.2) * dl, h1 + 0.72, -44.5), (dl * 0.5, 0.4, 6.0), "go_snieg", rot=(0, rnd.uniform(-15, 15), 0))
                    s.klin("Zaspa pod ścianą", (um + rnd.uniform(-0.2, 0.2) * dl, h1 + 1.8, -50.2), (dl * 0.55, 3.6, 4.2), "go_snieg", rot=(0, 180, 0))
                else:                                                      # polka, krag, brama: śnieg
                    if rnd.random() < 0.7:
                        bryly.swierk(s, rnd, um + rnd.uniform(-0.4, 0.4) * dl, rnd.uniform(-48, -43), h1 + 0.4, rnd.uniform(6, 9), pietra=2, snieg=True)
                        st["swierki"] += 1
                    s.klin("Zaspa pod ścianą", (um + rnd.uniform(-0.2, 0.2) * dl, h1 + 2.0, -50.0), (dl * 0.6, 4.2, 4.6), "go_snieg_cien", rot=(0, 180, 0))
                    if sid == "polka" and rnd.random() < 0.6:
                        with s.cechy(cien=False):
                            for k in range(3):
                                s.kula("Nawis kłąb", (um + (k - 1) * 4.2 + rnd.uniform(-1, 1), h1 + 0.5, -37.6), rnd.uniform(2.6, 3.4), "go_snieg")
    return st


def _wodospad(s, K, um, h1, h2, h3):
    """Wodospad Welon: trzy kaskady po czołach tarasów (od trzeciego tarasu do stawu przy skraju pola)."""
    rnd = K.rnd
    with s.grupa("Punkty/Wodospad"), s.cechy(kolizja=False, cien=False):
        for y0, y1, v, szer in ((0.0, h1 + 0.6, -38.1, 7.5), (h1, h2 + 0.6, -51.5, 6.2), (h2, h3 + 0.6, -67.5, 5.0)):
            s.blok("Wodospad", (um, (y0 + y1) / 2.0, v), (szer, y1 - y0, 0.9), "go_woda_jasna")
            s.blok("Wodospad smuga", (um - szer * 0.22, (y0 + y1) / 2.0, v + 0.5), (szer * 0.16, y1 - y0, 0.2), "go_chmura")
            s.blok("Wodospad smuga", (um + szer * 0.26, (y0 + y1) / 2.0, v + 0.5), (szer * 0.1, (y1 - y0) * 0.8, 0.2), "go_woda")
            for dx in (-szer * 0.4, 0.0, szer * 0.4):
                s.kula("Wodospad piana", (um + dx, y0 + 0.6, v + 1.3), rnd.uniform(2.2, 3.2), "go_chmura")
        s.blok("Wodospad nurt", (um, h1 + 0.78, -45.0), (6.0, 0.3, 13.6), "go_woda")
        s.blok("Wodospad nurt", (um, h2 + 0.78, -59.6), (4.8, 0.3, 16.6), "go_woda")
        s.blok("Wodospad nurt", (um, h3 + 0.78, -72.0), (4.2, 0.3, 9.0), "go_woda")
        s.blok("Staw wodospadu", (um, 0.06, -35.6), (15.0, 0.2, 5.6), "go_woda", rot=(0, 3, 0))
        s.blok("Staw wodospadu", (um + 0.5, 0.08, -34.8), (10.0, 0.2, 4.6), "go_woda_jasna", rot=(0, -8, 0))
    with s.grupa("Punkty/Wodospad"):
        for dx in (-8.6, -6.2, 6.4, 8.8):
            bryly.glaz(s, rnd, um + dx, -34.2 - abs(dx) * 0.12, rnd.uniform(1.1, 1.7), mech="gr_mech_jasny", odlamki=0)
        for zn in (-1, 1):                                                 # żebra skalne — rama wodospadu
            s.blok("Wodospad żebro", (um + zn * 6.2, h1 * 0.55, -37.6), (3.4, h1 * 1.2, 2.6), "gr_granit_jasny", rot=(0, zn * 10, zn * 5))
            s.blok("Wodospad żebro", (um + zn * 5.0, h1 + (h2 - h1) * 0.5, -51.2), (2.8, (h2 - h1) * 1.1, 2.2), "go_skala_cien", rot=(0, zn * 8, zn * 4))
    with s.grupa("Punkty/Wodospad"), s.cechy(kolizja=False, cien=False):   # mech przy wodzie: jedyna zieleń przełęczy
        for dx, dv, a, b, kol in ((-11.5, -33.0, 7.0, 4.6, "go_murawa"), (11.0, -33.4, 8.0, 4.2, "go_murawa_cien"), (-5.0, -30.0, 6.0, 3.0, "gr_mech_jasny"),
                                  (6.5, -29.6, 5.0, 2.6, "go_murawa"), (0.5, -28.6, 4.0, 2.2, "go_murawa_cien")):
            s.blok("Mech przy wodzie", (um + dx, 0.18, dv), (a, 0.2, b), kol, rot=(0, rnd.uniform(-25, 25), 0))
        for dx, y in ((-8.9, 2.4), (-8.7, 5.0), (8.8, 3.2), (8.6, 6.4), (-7.6, h1 + 3.0), (7.7, h1 + 4.5)):   # mech na licu przy wodzie: kępki
            bryly.porost(s, _los_porostow(K), um + dx, y, -38.6 if y < h1 else -52.0, 1.0, ("gr_mech_jasny", "go_porost_zielony")[int(abs(dx) * 10) % 2],
                         rozrzut=(0.6, 1.2), nazwa="Mech przy wodzie")
        for dx in (-9.5, 9.0):
            bryly.kosowka(s, rnd, um + dx, -35.0, 0.0, sk=1.1)
    K.zajmij(um, -35, 9.0)


# o najwyższego szczytu strefy (poza landmarkami); w Kręgu dominuje Krzywy Róg
DOMINANTY = {"hala": 200.0, "nory": 412.0, "przelecz": 618.0, "polka": 728.0}


def _h3(o):
    """Nominalna wysokość trzeciego tarasu w o (bez losowej różnicy członu)."""
    P = TARASY
    for (a, _, _, ha), (b, _, _, hb) in zip(P, P[1:]):
        if a <= o <= b:
            return ha + (hb - ha) * (o - a) / float(b - a)
    return P[-1][3]


def gran(s, K):
    """Grań nad trzecim tarasem (szkic 2): grupy po 2–4 szczyty rozdzielone przełączkami, wyraźne różnice wysokości,
    jeden szczyt dominujący na strefę i drugi, bledszy plan w głębi (widać go w przełączkach i nad niższymi szczytami)."""
    rnd = K.rnd
    st = {"grupy": 0, "szczyty": 0, "dominanty": 0, "drugi_plan": 0, "przelaczki": 0}
    kol1 = ("go_skala_jasna", "go_skala", "go_skala_cien", "go_skala")
    kol1b = ("go_skala", "go_skala_cien", "go_skala_jasna", "go_skala_cien")
    kol2 = ("go_skala_dal", "go_skala_dal", "go_skala_dal_cien", "go_skala_dal")

    def baza(o, szer):
        hs = [h for a, b, h in getattr(K, "h3_czlony", []) if a < o + szer / 2.0 and b > o - szer / 2.0]
        return (min(hs) if hs else _h3(o) * 0.86) - 1.0

    def szczyt(o, szer, wys, gl=17.0, v=-76.0, kol=kol1, snieg=0.3, plan2=False, skret=3.0):
        if ROG[0] - szer / 2.0 < o < ROG[1] + szer / 2.0 or o - szer / 2.0 < 4.0 or o + szer / 2.0 > 970.0:
            return False
        bryly.turnia(s, rnd, U(o), v, baza(o, szer), szer, gl, wys, czubek=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.2, 0.2)),
                     snieg=snieg, ry=0.0 if plan2 else rnd.uniform(-skret, skret), kolory=kol, nazwa="Grań plan 2" if plan2 else "Grań")
        st["drugi_plan" if plan2 else "szczyty"] += 1
        return True

    with s.grupa("Kulisy/Lewa/Gran"), s.cechy(kolizja=False, cien=False):
        for sid, dom in sorted(DOMINANTY.items(), key=lambda kv: kv[1]):   # najpierw szczyty dominujące stref
            sn = TURNIE[sid][3]
            wys = rnd.uniform(46, 52)
            szczyt(dom, 40.0, wys, gl=20.0, v=-75.5, snieg=min(0.7, sn + 0.15), skret=2.0)
            szczyt(dom + rnd.choice((-1, 1)) * 15.0, 20.0, wys * 0.55, gl=15.0, v=-73.5, kol=kol1b, snieg=sn)   # bark
            s.blok("Grań łupek", (U(dom) + 1.0, baza(dom, 40.0) + wys * 0.2, -73.0), (22.0, 1.0, 9.0), "go_lupek_warstwa", rot=(0, 5, 3))
            st["dominanty"] += 1
        o = 9.0
        while o < 962.0:
            sid = K.strefa(U(o))
            sn = TURNIE[sid][3]
            skala = {"oboz": 0.8, "hala": 0.9, "nory": 1.0, "przelecz": 1.12, "polka": 1.1, "krag": 0.8, "brama": 0.7}[sid]
            ile = rnd.choice((2, 3, 3, 4))
            glowny = rnd.randrange(ile)
            x = o
            for i in range(ile):
                if i == glowny:
                    szer, wys = rnd.uniform(26, 33), rnd.uniform(25, 33) * skala
                else:
                    szer, wys = rnd.uniform(14, 21), rnd.uniform(10, 18) * skala
                c = x + szer / 2.0
                if not any(abs(c - d) < 26.0 + szer / 2.0 for d in DOMINANTY.values()):   # dominant ma wolne boki
                    szczyt(c, szer, wys, v=-76.0 + rnd.uniform(-0.5, 1.5), kol=kol1 if i % 2 else kol1b, snieg=sn if wys > 15 else None)
                x += szer * rnd.uniform(0.62, 0.8)                         # podstawy w grupie zachodzą na siebie
            st["grupy"] += 1
            przerwa = rnd.uniform(13, 24)                                  # przełączka
            srodek = x + przerwa / 2.0 + 4.0
            st["przelaczki"] += 1
            if 12 < srodek < 960:
                # drugi plan: wysoki, blady szczyt w głębi za przełączką
                szczyt(srodek + rnd.uniform(-5, 5), rnd.uniform(30, 42), rnd.uniform(30, 44) * skala, gl=9.5, v=-83.5, kol=kol2,
                       snieg=min(0.75, sn + 0.2), plan2=True)
                if not (ROG[0] < srodek < ROG[1]):
                    bryly.glaz(s, rnd, U(srodek), -75.0, rnd.uniform(2.6, 4.0), y=baza(srodek, 6.0) + 1.0, kolor="go_skala_dal",
                               snieg=sid in ("przelecz", "polka", "krag", "brama"), odlamki=1)
            o = x + przerwa + 8.0
    return st


def prawa_strona(s, K):
    """Prawa strona: barierka nad urwiskiem, szczyty wystające z morza chmur; na Wietrznej Przełęczy ściana turni
    z oknami na chmury."""
    rnd = K.rnd
    st = {"barierka": 0, "szczyty": 0, "sciana_przeleczy": 0}
    okna = ((562.0, 586.0), (628.0, 650.0))
    sciana = (506.0, 690.0)
    # ściana przełęczy
    with s.grupa("Kulisy/Prawa/Przelecz"):
        for o, o2, _ in _czlony(sciana[0], sciana[1], rnd, wymuszone=tuple((a, b, "okno") for a, b in okna)):
            if any(abs(o - a) < 0.01 for a, _ in okna):
                continue
            um, dl = U((o + o2) / 2.0), o2 - o
            h = rnd.uniform(9.0, 15.5)
            fp = 38.5 + rnd.uniform(0, 1.6)
            cu1, cv1, ry1 = bryly.lawa_skalna(s, rnd, U(o) - 0.8, U(o2) + 0.8, fp, 49.0, h, rnd.choice(("go_skala_przel", "go_skala_przel_cien")),
                                              wierzch="go_snieg_cien", warstwy=1, nazwa="Ściana przełęczy")
            with s.cechy(kolizja=False, cien=False), s.uklad(pos=(cu1, 0.0, cv1), obrot=(0, ry1, 0)):
                for _ in range(rnd.choice((2, 3))):                        # losowania jak w szkicu 2 — reszta mapy zostaje bez zmian
                    _ = (rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.choice((0, 1, 2)), rnd.uniform(0, 1))
                rp = _los_porostow(K)
                for _ in range(rp.choice((0, 1, 1))):
                    bryly.porost(s, rp, rp.uniform(-0.4, 0.4) * dl, rp.uniform(1.8, min(8.0, max(2.5, h - 2.0))), -(49.0 - fp) / 2.0, -1.0,
                                 rp.choice(("go_porost_ochra", "go_porost_rdza", "go_porost_zielony")))
            with s.cechy(kolizja=False):
                if rnd.random() < 0.7:
                    wys = rnd.uniform(9, 17)
                    bryly.turnia(s, rnd, um + rnd.uniform(-3, 3), 45.0, h - 1.0, min(dl, wys * 1.1), 9.0, wys, czubek=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.1)),
                                 snieg=0.4, ry=rnd.uniform(-15, 15))
                else:
                    bryly.kopczyk(s, rnd, um, 42.5, rnd.uniform(2.6, 3.8), y=h + 0.5, flaga=rnd.choice(FLAGI), snieg=True)
            st["sciana_przeleczy"] += 1
    # barierka tam, gdzie nie ma ściany
    with s.grupa("Kulisy/Prawa/Barierka"), s.cechy(kolizja=False, cien=False):
        odc = [(5.0, POTOK[0] - 1.5), (POTOK[1] + 1.5, sciana[0] - 2.0), (okna[0][0] + 1.0, okna[0][1] - 1.0), (okna[1][0] + 1.0, okna[1][1] - 1.0),
               (sciana[1] + 2.0, SZCZELINA[0] - 2.5), (SZCZELINA[1] + 2.5, 936.0)]
        for a, b in odc:
            n = max(1, int(round((b - a) / 8.5)))
            pts = [(U(a + (b - a) * i / n), 37.2 + (0.25 if i % 2 else -0.15)) for i in range(n + 1)]
            bryly.plotek(s, pts, wys=2.4)
            st["barierka"] += n + 1
    # szczyty w chmurach
    with s.grupa("Kulisy/Prawa/SzczytyWChmurach"), s.cechy(kolizja=False, cien=False):
        for o, v, wys, szer in ((40, 70, 30, 20), (118, 64, 22, 15), (196, 74, 40, 24), (300, 66, 26, 17), (372, 75, 36, 22), (462, 68, 28, 18),
                                (575, 72, 42, 24), (640, 66, 30, 18), (742, 73, 38, 22), (812, 65, 24, 15), (868, 74, 44, 24), (925, 67, 28, 16)):
            gl = min(szer * 0.8, 2 * (89.0 - v))
            bryly.turnia(s, rnd, U(o) + rnd.uniform(-6, 6), v, CHMURY_Y - 3.0, szer, gl, wys, czubek=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.3, 0.3)),
                         snieg=rnd.uniform(0.36, 0.5), ry=rnd.uniform(-10, 10), kolory=("go_skala_dal", "go_skala_jasna", "go_skala_dal_cien", "go_skala_dal"),
                         nazwa="Szczyt w chmurach")
            st["szczyty"] += 1
    return st


def krzywy_rog(s, K):
    """Krzywy Róg (The Crooked Horn): przechylony szczyt ze śnieżną czapą nad Kręgiem Pasterza — główny landmark krainy."""
    rnd = K.rnd
    L = next(z for z in K.P["punkty_orientacyjne"] if z["id"] == "krzywy_rog")
    x = L["u"]
    h3 = K.tarasy(x)[2]
    kol = ("go_skala_jasna", "go_skala", "go_skala_cien", "go_skala")
    with s.grupa("Punkty/KrzywyRog"), s.cechy(kolizja=False, cien=False):
        bryly.turnia(s, rnd, x, -62.0, h3 - 4.0, 50.0, 36.0, 42.0, czubek=(0.12, 0.5), snieg=0.22, ry=0.0, kolory=kol, nazwa="Krzywy Róg")
        # róg zawija się ku polu gry (obrót wokół osi pasa rośnie z każdym członem): 14° → 32° → 55°
        bryly.turnia(s, rnd, x + 3.0, -60.5, h3 + 16.0, 21.0, 16.0, 36.0, czubek=(0.2, 0.0), snieg=0.35, ry=4.0, pochyl=(14.0, 3.0),
                     kolory=kol, nazwa="Krzywy Róg")
        bryly.turnia(s, rnd, x + 2.0, -53.6, h3 + 41.0, 11.5, 9.5, 22.0, czubek=(0.1, 0.0), snieg=0.7, ry=4.0, pochyl=(32.0, 6.0),
                     kolory=kol, nazwa="Krzywy Róg")
        bryly.turnia(s, rnd, x + 0.8, -45.6, h3 + 54.0, 6.5, 5.5, 13.0, czubek=(0.0, 0.0), snieg=0.95, ry=4.0, pochyl=(55.0, 9.0),
                     kolory=("go_snieg", "go_snieg", "go_snieg_cien", "go_snieg"), nazwa="Krzywy Róg czubek")
        s.blok("Krzywy Róg łupek", (x + 2.6, h3 + 36.0, -56.0), (13.5, 0.9, 11.0), "go_lupek_warstwa", rot=(14, 4, 3))
        s.blok("Krzywy Róg łupek", (x + 1.6, h3 + 50.0, -49.2), (8.0, 0.8, 7.0), "go_lupek_warstwa", rot=(32, 4, 6))
        bryly.turnia(s, rnd, x - 25.0, -74.0, h3 - 2.0, 22.0, 20.0, 24.0, czubek=(-0.3, 0.2), snieg=0.4, ry=-8.0, kolory=kol, nazwa="Krzywy Róg bark")
        bryly.turnia(s, rnd, x + 27.0, -76.0, h3 - 2.0, 20.0, 18.0, 19.0, czubek=(0.3, 0.1), snieg=0.45, ry=12.0, kolory=kol, nazwa="Krzywy Róg bark")
        s.blok("Krzywy Róg łupek", (x - 2.0, h3 + 9.0, -57.0), (30.0, 1.2, 12.0), "go_lupek_warstwa", rot=(0, 4, 0))
        s.blok("Krzywy Róg łupek", (x + 2.0, h3 + 19.0, -59.0), (19.0, 1.0, 9.0), "go_lupek_warstwa", rot=(0, -5, 0))


def kolejka(s, K):
    """Kolejka linowa: lina od stacji w Obozie ukosem nad pasem na lewe tarasy (trzy słupy), wagonik na pierwszym
    przęśle. W grze wagonik rusza się po stronie klienta — tu stoi."""
    rnd = K.rnd
    start = (U(44.0), 8.8, 24.8)
    slupy = []
    for o, v, rank, wys in ((108, -45.0, 0, 14.5), (184, -60.0, 1, 11.0), (252, -76.0, 2, 10.0)):
        h = K.tarasy(U(o))[rank]
        slupy.append((U(o), h + wys, v, h))
    with s.grupa("Punkty/Kolejka/Lina"), s.cechy(kolizja=False, cien=False):
        for (x, yt, v, h) in slupy:
            s.belka("Kolejka słup", (x - 1.3, h, v), (x, yt, v), 0.6, "go_bal", "SmoothPlastic")
            s.belka("Kolejka słup", (x + 1.3, h, v), (x, yt, v), 0.6, "go_bal", "SmoothPlastic")
            s.blok("Kolejka słup poprzeczka", (x, yt - 0.2, v), (0.7, 0.6, 3.4), "go_bal_ciemny")
            s.walec("Kolejka krążek", (x, yt - 0.9, v), 0.7, 0.4, "go_wagonik", os="z")
        pts = [start] + [(x, yt - 0.9, v) for x, yt, v, _ in slupy]
        for a, b in zip(pts, pts[1:]):
            s.belka("Kolejka lina", a, b, 0.16, "gr_bazalt", "SmoothPlastic")
        a, b = pts[0], pts[1]
        t = 0.56
        gx, gy, gz = (a[i] + (b[i] - a[i]) * t for i in range(3))
        ry = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
        with s.uklad(pos=(gx, gy, gz), obrot=(0, ry, 0)):
            s.blok("Wagonik wieszak", (0, -0.9, 0), (0.2, 1.8, 0.2), "gr_bazalt")
            s.blok("Wagonik dach", (0, -1.75, 0), (2.7, 0.35, 3.5), "go_krem")
            s.blok("Wagonik", (0, -3.0, 0), (2.4, 2.3, 3.2), "go_wagonik")
            s.blok("Wagonik okno", (0, -2.7, 0), (2.46, 0.9, 2.5), "go_woda_jasna")
            s.blok("Wagonik pas", (0, -3.75, 0), (2.48, 0.35, 3.26), "go_krem")
    return len(slupy)


def niewidzialne(s, K):
    """Niewidzialne ściany: |v| = 38 wzdłuż pasa, koniec zapowiedzi Lodowca, brzegi szczeliny i boki mostu linowego."""
    with s.grupa("Kulisy/Niewidzialne"), s.cechy(cien=False):
        for zn in (-1, 1):
            s.blok("Niewidzialna ściana", (U(487.5), 40.0, zn * SCIANA_V), (968.0, 80.0, 2.0), "go_chmura", alfa=1.0)
        s.blok("Niewidzialna ściana", (U(971.0), 40.0, 0), (2.0, 80.0, 78.0), "go_chmura", alfa=1.0)
        for ub in (U(SZCZELINA[0]) + 0.2, U(SZCZELINA[1]) - 0.2):
            for zn in (-1, 1):
                s.blok("Niewidzialna ściana szczeliny", (ub, 9.0, zn * 21.5), (0.6, 22.0, 32.6), "go_chmura", alfa=1.0)
        for zn in (-1, 1):
            s.blok("Niewidzialna ściana mostu", (U(702.0), 6.0, zn * 5.35), (11.0, 12.0, 0.5), "go_chmura", alfa=1.0)


def okruszki(s, K):
    """Szlak Dzwonków (szkic 2): słup z dzwonkiem co 32 st — z każdego miejsca Szlaku widać następny. Słup stoi 6,4–9,6 st
    od osi, po tej stronie i z ramieniem w tę stronę, gdzie do węzłów pętli potworów jest ponad 13 st (koło walki 12);
    gdy takiego miejsca nie ma — niski kopczyk (≤ 1,6). Nad Szlakiem nic nie wisi."""
    rnd = K.rnd
    n = {"slupy": 0, "niskie": 0}
    with s.grupa("Szlak/Okruszki"):
        def w_przerwie(oo):
            return (POTOK[0] - 8 < oo < POTOK[1] + 8 or SZCZELINA[0] - 8 < oo < SZCZELINA[1] + 8 or 484 < oo < 504 or 808 < oo < 828
                    or 852 < oo < 920)

        def zaslania(uu, zn):
            """Słup po stronie niskiego landmarku (skała, jaskinia) na podejściu do niego zasłaniałby go z kamery gracza."""
            return any((1 if L["v"] > 0 else -1) == zn and 20.0 < abs(L["v"]) < 44.0 and L["wys"] <= 15.5 and -24.0 < uu - L["u"] < 8.0
                       for L in K.P["punkty_orientacyjne"])

        for i, o in enumerate(range(86, 930, 32)):
            if w_przerwie(o):
                continue
            zn0 = 1 if i % 2 else -1
            miejsce = None
            for do in (0, -4, 4, -8, 8):                                   # słup wolno przesunąć wzdłuż Szlaku o kilka studów
                u = U(o + do)
                if w_przerwie(o + do):
                    continue
                for odl in (6.4, 8.0, 9.6):
                    for zn in (zn0, -zn0):
                        if zaslania(u, zn):
                            continue
                        v = K.os(u) + zn * odl
                        for kier in (0, 180):
                            du = 1.6 if kier == 0 else -1.6
                            if K.od_wezla(u, v) >= 13.1 and K.od_wezla(u + du, v) >= 13.3 and K.wolne(u, v, 1.0, wys=1.0, od_szlaku=5.0):
                                miejsce = (u, v, kier)
                                break
                        if miejsce:
                            break
                    if miejsce:
                        break
                if miejsce:
                    break
            u = U(o)
            sid = K.strefa(u)
            if not miejsce:
                bryly.kopczyk(s, rnd, u, K.os(u) + zn0 * 6.4, 1.35, snieg=sid in ("polka", "krag"))
                n["niskie"] += 1
                continue
            u, v, kier = miejsce
            bryly.slup_dzwonka(s, rnd, u, v, wys=6.4, ry=kier, dzwonek=0.85)
            with s.cechy(kolizja=False, cien=False):                       # chorągiewka na czubku i kamienie u stóp
                s.klin("Słup dzwonka chorągiewka", (u, 6.6, v + 0.6), (0.1, 0.9, 1.2), FLAGI[i % len(FLAGI)], rot=(180, 0, 0))
            s.blok("Słup dzwonka kamień", (u + 0.2, 0.35, v - 0.3), (1.7, 0.8, 1.4), "go_skala_jasna", rot=(0, rnd.uniform(0, 90), 0))
            if sid in ("przelecz", "polka", "krag"):
                s.blok("Słup dzwonka śnieg", (u + 0.2, 0.8, v - 0.3), (1.3, 0.25, 1.1), "go_snieg", rot=(0, rnd.uniform(0, 90), 0))
            K.zajmij(u, v, 1.8)
            n["slupy"] += 1
    return n


DROBNE = {   # co stoi w polu gry poza zagrodami: (rodzaj, ile na 100 st pasa)
    "hala": (("swierk", 3.0), ("bela", 2.2), ("wrzos", 7.0), ("glaz", 1.6), ("plotek", 1.2)),
    "nory": (("glaz_duzy", 3.2), ("kosowka", 5.0), ("glaz", 4.5), ("kopczyk", 1.6), ("swierk", 1.0), ("wrzos", 2.0)),
    "przelecz": (("maszt", 1.9), ("glaz_snieg", 3.0), ("kopczyk", 2.0), ("swierk_wiatr", 1.2), ("zaspa", 4.0)),
    "polka": (("zaspa", 7.0), ("glaz_snieg", 3.0), ("swierk_snieg", 3.0)),
    "krag": (("glaz_snieg", 4.0), ("zaspa", 5.0), ("swierk_snieg", 2.5)),
}


def drobiazgi(s, K):
    """Rzeczy w polu gry między zagrodami a kulisami — skupione po stronie przeciwnej do zagród i przy ścianach."""
    rnd = K.rnd
    n = {}
    zakres = {"hala": (84, 272), "nory": (296, 484), "przelecz": (504, 692), "polka": (712, 808), "krag": (828, 856)}
    for sid, (a, b) in zakres.items():
        with s.grupa("Ozdoby/" + sid):
            for rodzaj, na100 in DROBNE[sid]:
                ile, proby = int(round((b - a) * na100 / 100.0)), 0
                while ile > 0 and proby < 400:
                    proby += 1
                    u, v = U(rnd.uniform(a, b)), rnd.uniform(-POLE + 2.0, POLE - 2.0)
                    if rnd.random() < 0.6:                                 # ciąży ku skrajom pola
                        v = math.copysign(rnd.uniform(22.0, POLE - 2.0), v)
                    wys, r = {"swierk": (9, 3.6), "swierk_snieg": (9, 3.6), "swierk_wiatr": (7, 3.6), "bela": (2.5, 1.8), "wrzos": (1.0, 1.2),
                              "glaz": (2.0, 1.2), "glaz_duzy": (4.0, 3.2), "glaz_snieg": (2.6, 2.0), "kosowka": (2.0, 2.0), "kopczyk": (2.6, 1.4),
                              "maszt": (9, 1.0), "zaspa": (1.2, 2.2), "plotek": (2.2, 4.5)}[rodzaj]
                    if not K.wolne(u, v, r, wys=wys):
                        continue
                    if rodzaj == "swierk":
                        bryly.swierk(s, rnd, u, v, 0.0, rnd.uniform(7.5, 11.0), pietra=rnd.choice((2, 2, 3)))
                    elif rodzaj == "swierk_snieg":
                        bryly.swierk(s, rnd, u, v, 0.0, rnd.uniform(7.0, 10.0), pietra=2, snieg=True)
                    elif rodzaj == "swierk_wiatr":                         # świerk pochylony przez wiatr
                        with s.uklad(pos=(u, 0, v), obrot=(rnd.uniform(6, 12), 90, 0)):
                            bryly.swierk(s, rnd, 0, 0, 0.0, rnd.uniform(6.0, 8.0), pietra=2, snieg=True)
                    elif rodzaj == "bela":
                        bryly.bela_siana(s, rnd, u, v)
                        if rnd.random() < 0.5 and K.wolne(u + 2.9, v, r + 1.0, wys=wys):
                            bryly.bela_siana(s, rnd, u + 2.9, v + rnd.uniform(-1, 1))
                    elif rodzaj == "wrzos":
                        bryly.wrzos(s, rnd, u, v, szarotka=rnd.random() < 0.4)
                    elif rodzaj == "glaz":
                        bryly.glaz(s, rnd, u, v, rnd.uniform(0.8, 1.3), wys=rnd.uniform(1.0, 1.5), odlamki=rnd.choice((0, 1)),
                                   mech="gr_mech_jasny" if rnd.random() < 0.4 else None)
                    elif rodzaj == "glaz_duzy":
                        bryly.glaz(s, rnd, u, v, rnd.uniform(2.2, 3.2), odlamki=2, mech="gr_mech_jasny" if rnd.random() < 0.6 else None)
                    elif rodzaj == "glaz_snieg":
                        bryly.glaz(s, rnd, u, v, rnd.uniform(1.4, 2.1), snieg=True, odlamki=1)
                    elif rodzaj == "kosowka":
                        bryly.kosowka(s, rnd, u, v, sk=rnd.uniform(0.75, 0.9))
                    elif rodzaj == "kopczyk":
                        bryly.kopczyk(s, rnd, u, v, rnd.uniform(1.8, 2.8), snieg=sid != "nory")
                    elif rodzaj == "maszt":                                # maszt z chorągiewkami wzdłuż pasa (nie nad Szlakiem)
                        u2 = u + rnd.choice((-1, 1)) * rnd.uniform(11, 15)
                        if not K.wolne(u2, v, 1.0, wys=9):
                            continue
                        for uu in (u, u2):
                            s.walec("Maszt chorągiewek", (uu, 4.0, v), 0.26, 8.6, "go_bal")
                            K.zajmij(uu, v, 1.6)
                        bryly.choragiewki(s, rnd, (u, 8.1, v), (u2, 8.1, v), zwis=1.3, n=8)
                    elif rodzaj == "zaspa":
                        with s.cechy(kolizja=False, cien=False):
                            s.kula("Zaspa", (u, -1.2, v), rnd.uniform(3.6, 4.6), "go_snieg")
                            s.kula("Zaspa", (u + 1.8, -0.9, v + 0.8), rnd.uniform(2.4, 3.0), "go_snieg_cien")
                    elif rodzaj == "plotek":
                        ry = rnd.uniform(0, math.pi)
                        pts = [(u + math.cos(ry) * d, v + math.sin(ry) * d) for d in (-4.2, 0.0, 4.2)]
                        if all(abs(p[1]) < POLE - 1 for p in pts):
                            with s.cechy(kolizja=True):
                                bryly.plotek(s, pts, wys=2.0, nazwa="Płotek")
                    K.zajmij(u, v, r + 0.6)
                    n[rodzaj] = n.get(rodzaj, 0) + 1
                    ile -= 1
    return n
