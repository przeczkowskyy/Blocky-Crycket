# -*- coding: utf-8 -*-
"""Teren Gór-pasa: płyty stref, łaty gruntu, Szlak Dzwonków, potok z kładką z bali, szczelina z mostem linowym,
prawe urwisko i morze chmur."""
import math

from swiat.gory_pas import bryly
from swiat.gory_pas.kontekst import (CHMURY_Y, GRUNT, KRAWEDZ, PLYTY, POLE, POTOK, SZCZELINA, SZLAK_SZER, U, U0, URWISKO_Y)

LEWY_BRZEG = -42.0
LATY = {   # łaty gruntu strefy: (kolor, ile na 100 st, rozmiar od–do, poziom wierzchu)
    "oboz": [("go_laka_jasna", 5, (7, 13), 0.05), ("go_laka_cien", 4, (6, 11), 0.05)],
    "hala": [("go_laka_jasna", 6, (8, 15), 0.05), ("go_laka_cien", 5, (7, 12), 0.05), ("go_wrzos", 3, (4, 7), 0.1)],
    "nory": [("go_piarg", 7, (8, 15), 0.05), ("go_piarg_jasny", 4, (6, 11), 0.1), ("go_murawa_cien", 4, (6, 11), 0.05), ("gr_mech_jasny", 2, (4, 7), 0.1)],
    "przelecz": [("go_lupek_cien", 5, (7, 13), 0.05), ("go_lupek_jasny", 5, (6, 12), 0.05)],
    "polka": [("go_snieg", 7, (8, 15), 0.05), ("go_snieg_cien", 4, (6, 11), 0.1)],
    "krag": [("go_snieg", 7, (6, 11), 0.1), ("go_murawa_krag_cien", 5, (6, 10), 0.05), ("go_piarg", 3, (6, 10), 0.05)],
    "brama": [("go_snieg", 6, (6, 11), 0.05), ("go_lod", 3, (4, 8), 0.1)],
}


def plyty(s, K):
    """Płyta każdej strefy w jej kolorze (wierzch 0); przerwy na koryto potoku i szczelinę."""
    with s.grupa("Teren/Grunt"):
        for sid, a, b in PLYTY:
            s.blok("Płyta", (U((a + b) / 2.0), -2.0, (LEWY_BRZEG + KRAWEDZ) / 2.0), (b - a, 4.0, KRAWEDZ - LEWY_BRZEG), GRUNT[sid])


def laty(s, K):
    """Płaskie łaty (dwa skręcone bloki = ośmiokąt) i miękkie przejścia między strefami. Bez kolizji i cienia."""
    rnd = K.rnd
    n = 0
    with s.grupa("Teren/Laty"), s.cechy(kolizja=False, cien=False):
        for sid, a, b in PLYTY:
            for kolor, na100, (r0, r1), yw in LATY[sid]:
                for _ in range(int(round((b - a) * na100 / 100.0))):
                    u, v = U(rnd.uniform(a + 5, b - 5)), rnd.uniform(-POLE + 3, POLE - 3)
                    r = rnd.uniform(r0, r1)
                    if abs(v - K.os(u)) < SZLAK_SZER / 2.0 + 1.0 + r * 0.45:
                        continue
                    if sid == "krag" and math.hypot(u - K.P["straznik"]["arena"]["srodek"][0], v - K.P["straznik"]["arena"]["srodek"][1]) < 33.0 + r * 0.6:
                        continue                                           # wokół posadzki Kręgu czysta murawa — obrys areny ma być widać
                    if any(((u - z["srodek"][0]) / (z["polosie"][0] + 7.0 + r * 0.6)) ** 2 + ((v - z["srodek"][1]) / (z["polosie"][1] + 7.0 + r * 0.6)) ** 2 < 1.0
                           for z in K.P["strefy"]):                        # podłoga zagrody ma własny kolor — łaty jej nie przykrywają
                        continue
                    ry = rnd.uniform(0, 90)
                    for k in (0, 45):
                        s.blok("Łata", (u, yw - 0.1, v), (r, 0.2, r * rnd.uniform(0.55, 0.8)), kolor, rot=(0, ry + k, 0))
                        n += 1
        for (s1, _, b), (s2, _, _) in zip(PLYTY, PLYTY[1:]):              # języki sąsiedniej strefy przez szew płyt
            if b in (POTOK[0], SZCZELINA[0]):
                continue
            for i in range(7):
                v = -POLE + 5 + i * 11 + rnd.uniform(-3, 3)
                if abs(v) < 8:
                    continue
                kol, zn = (GRUNT[s2], -1) if i % 2 else (GRUNT[s1], 1)
                s.blok("Łata szew", (U(b) + zn * rnd.uniform(1.5, 4.0), -0.05, v), (rnd.uniform(7, 11), 0.2, rnd.uniform(5, 9)), kol,
                       rot=(0, rnd.uniform(15, 75), 0))
                n += 1
    return n


def smugi_wiatru(s, K):
    """Wietrzna Przełęcz: smugi nawianego śniegu, wszystkie w jednym kierunku (wiatr wieje ukosem wzdłuż pasa), i zaspy
    po zawietrznej. Płaskie, bez kolizji i cienia. Zwraca liczbę smug."""
    rnd = K.rnd
    n, proby = 0, 0
    with s.grupa("Teren/SmugiWiatru"), s.cechy(kolizja=False, cien=False):
        while n < 46 and proby < 600:
            proby += 1
            u, v = U(rnd.uniform(508, 690)), rnd.uniform(-POLE + 2, POLE - 2)
            dl = rnd.uniform(7, 16)
            if abs(v - K.os(u)) < SZLAK_SZER / 2.0 + 2.6 + dl * 0.13 or not K.wolne(u, v, 2.0, wys=1.0, od_szlaku=0.0):
                continue
            if any(((u - z["srodek"][0]) / (z["polosie"][0] + 8.0 + dl * 0.5)) ** 2 + ((v - z["srodek"][1]) / (z["polosie"][1] + 8.0)) ** 2 < 1.0
                   for z in K.P["strefy"]):
                continue
            s.blok("Smuga śniegu", (u, 0.12, v), (dl, 0.2, rnd.uniform(0.8, 1.7)), "go_snieg", rot=(0, 14 + rnd.uniform(-2, 2), 0))
            if rnd.random() < 0.4:                                         # cieńsza smuga obok
                s.blok("Smuga śniegu", (u + rnd.uniform(-2, 2), 0.12, v + rnd.uniform(1.4, 2.4)), (dl * 0.6, 0.2, 0.6), "go_firn_cien",
                       rot=(0, 14 + rnd.uniform(-2, 2), 0))
            n += 1
    return n


def szlak(s, K):
    """Szlak Dzwonków: wstęga 7,5 st z ciemniejszym obrzeżem i jasnymi płytami kamienia; przerwy na kładkę, most
    i posadzkę Kręgu. Nazwy „Szlak”, „Szlak obrzeże”, „Szlak płyty” = wstęgi dla przycinarki."""
    rnd = K.rnd
    odcinki = [(4.0, POTOK[0] - 1.0), (POTOK[1] + 1.0, SZCZELINA[0] - 0.8), (SZCZELINA[1] + 0.8, 860.0), (912.0, 938.5)]
    n = 0
    with s.grupa("Teren/Szlak"), s.cechy(cien=False):
        for a, b in odcinki:
            ile = max(1, int(math.ceil((b - a) / 5.0)))
            for i in range(ile):
                o1, o2 = a + (b - a) * i / ile, a + (b - a) * (i + 1) / ile
                u1, u2 = U(o1) - 0.35, U(o2) + 0.35
                sid = K.strefa(U((o1 + o2) / 2.0))
                obrzeze = "go_szlak_obrzeze_ciemne" if sid in ("polka", "brama", "krag") else "go_szlak_obrzeze"
                s.belka("Szlak obrzeże", (u1 - 0.1, -0.05, K.os(u1 - 0.1)), (u2 + 0.1, -0.05, K.os(u2 + 0.1)), 0.3, obrzeze, "SmoothPlastic", szer=SZLAK_SZER + 1.8)
                s.belka("Szlak", (u1, 0.0, K.os(u1)), (u2, 0.0, K.os(u2)), 0.3, "go_szlak", "SmoothPlastic", szer=SZLAK_SZER)
                um = (u1 + u2) / 2.0 + rnd.uniform(-1.2, 1.2)
                s.blok("Szlak płyty", (um, 0.14, K.os(um) + rnd.uniform(-2.2, 2.2)), (rnd.uniform(2.6, 3.8), 0.14, rnd.uniform(2.0, 3.0)),
                       "go_szlak_plyta", rot=(0, rnd.uniform(-30, 30), 0))
                n += 1
    return n


def potok(s, K):
    """Potok z kładką z bali: prawdziwe koryto (dno −0,85 z kolizją, lustro −0,30 bez kolizji), wypukła kładka w osi."""
    rnd = K.rnd
    a, b = POTOK
    uc = U((a + b) / 2.0)
    with s.grupa("Przejscia/Potok"):
        s.blok("Dno potoku", (uc, -2.85, (LEWY_BRZEG + KRAWEDZ) / 2.0), (b - a + 0.6, 4.0, KRAWEDZ - LEWY_BRZEG - 0.12), "go_dno")
        with s.cechy(kolizja=False, cien=False):
            s.blok("Woda potoku", (uc, -0.5, (LEWY_BRZEG + KRAWEDZ) / 2.0 + 1.0), (b - a, 0.4, KRAWEDZ - LEWY_BRZEG + 2.0), "go_woda")
            for i in range(9):                                            # jasne smugi nurtu
                v = -34 + i * 8.5 + rnd.uniform(-2, 2)
                if abs(v) < 7:
                    continue
                s.blok("Woda potoku piana", (uc + rnd.uniform(-3, 3), -0.27, v), (rnd.uniform(1.0, 2.0), 0.08, rnd.uniform(3, 6)), "go_woda_jasna")
            # potok spada z urwiska w morze chmur
            s.blok("Wodospad potoku", (uc, (CHMURY_Y - 0.3) / 2.0, KRAWEDZ + 1.6), (b - a - 2.0, -CHMURY_Y + 1.0, 0.9), "go_woda_jasna")
            for dx in (-3.5, 0.5, 3.8):
                s.kula("Mgiełka potoku", (uc + dx, CHMURY_Y + 1.0, KRAWEDZ + 3.5), rnd.uniform(4, 6), "go_chmura")
        for zn in (-1, 1):                                                # brzegi: ciemniejszy pas i otoczaki
            ub = U(a) - 1.2 if zn < 0 else U(b) + 1.2
            with s.cechy(kolizja=False, cien=False):
                s.blok("Brzeg potoku", (ub, -0.02, (LEWY_BRZEG + KRAWEDZ) / 2.0), (2.6, 0.2, KRAWEDZ - LEWY_BRZEG), "go_piarg_cien")
            for i in range(8):
                v = -33 + i * 9.4 + rnd.uniform(-2.5, 2.5)
                if abs(v) < 9:
                    continue
                bryly.glaz(s, rnd, ub + zn * rnd.uniform(-0.3, 0.8), v, rnd.uniform(0.7, 1.3), odlamki=0, nazwa="Otoczak")
        for i in range(5):                                                # kamienie w nurcie
            v = rnd.choice((-1, 1)) * rnd.uniform(10, 33)
            bryly.glaz(s, rnd, uc + rnd.uniform(-3.5, 3.5), v, rnd.uniform(0.9, 1.6), y=-0.85, odlamki=0, nazwa="Kamień w potoku")
    with s.grupa("Przejscia/Potok/Kladka"):
        n = 11
        for zn in (-1, 1):                                                # dwa bale nośne pod spodem
            s.walec("Kładka bal nośny", (uc, -0.15, zn * 3.6), 0.45, b - a + 3.0, "go_bal_ciemny", os="x")
        for i in range(n):                                                # bale w poprzek, po łuku (wypukła)
            t = i / float(n - 1)
            u = U(a) - 1.0 + (b - a + 2.0) * t
            y = 0.02 + 0.5 * math.sin(math.pi * t)
            s.walec("Kładka bal", (u, y - 0.42, 0), 0.62, 11.0, "go_bal_jasny" if i % 2 else "go_bal", os="z")
        for zn in (-1, 1):                                                # poręcze
            pp = []
            for t in (0.0, 0.5, 1.0):
                u = U(a) - 1.0 + (b - a + 2.0) * t
                y = 0.2 + 0.5 * math.sin(math.pi * t)
                s.walec("Kładka słupek", (u, y + 1.3, zn * 5.1), 0.22, 3.0, "go_bal_ciemny")
                pp.append((u, y + 2.6, zn * 5.1))
            for p, q in zip(pp, pp[1:]):
                s.belka("Kładka poręcz", p, q, 0.22, "go_bal", "SmoothPlastic", szer=0.22)


def szczelina(s, K):
    """Szczelina w poprzek pasa (dno w chmurach) i most linowy w osi. Brzegi zamknięte głazami; niewidzialne ściany
    (kulisy.niewidzialne) pilnują, że przejście jest tylko mostem."""
    rnd = K.rnd
    a, b = SZCZELINA
    uc = U((a + b) / 2.0)
    with s.grupa("Przejscia/Szczelina"):
        for zn, ub in ((-1, U(a)), (1, U(b))):                            # ściany szczeliny pod krawędziami płyt
            s.blok("Ściana szczeliny", (ub + zn * 1.2, URWISKO_Y / 2.0 - 0.2, (LEWY_BRZEG + KRAWEDZ) / 2.0),
                   (2.6, -URWISKO_Y, KRAWEDZ - LEWY_BRZEG - 0.12), "go_skala_cien")
            s.blok("Ściana szczeliny łupek", (ub - zn * 0.1, -3.2, rnd.uniform(-15, 15)), (1.0, 0.8, 40.0), "go_lupek_warstwa")
            v = -35.0
            while v < 35.0:                                               # głazy na brzegu, przerwa na most
                if abs(v) > 7.5:
                    bryly.glaz(s, rnd, ub + zn * rnd.uniform(1.6, 2.6), v, rnd.uniform(1.5, 2.3), wys=rnd.uniform(2.6, 4.2),
                               snieg=rnd.random() < 0.5, odlamki=0, nazwa="Głaz szczeliny")
                v += rnd.uniform(4.2, 6.0)
        with s.cechy(kolizja=False, cien=False):
            s.blok("Mgła szczeliny", (uc, CHMURY_Y + 1.5, 2.0), (b - a + 1.0, 1.0, KRAWEDZ - LEWY_BRZEG + 6.0), "go_chmura_cien")
            for v in (-30, -17, -6, 8, 20, 33):
                s.kula("Mgła szczeliny", (uc + rnd.uniform(-1.5, 1.5), CHMURY_Y + 1.5, v), rnd.uniform(7.5, 9.5), "go_chmura")
    with s.grupa("Przejscia/Szczelina/Most"):
        n = 13
        for i in range(n):                                                # deski z lekkim zwisem
            t = i / float(n - 1)
            u = U(a) - 1.0 + (b - a + 2.0) * t
            s.blok("Most deska", (u, 0.03 - 0.3 * math.sin(math.pi * t), 0), (0.95, 0.3, 9.6), "go_bal_jasny" if i % 2 else "go_bal",
                   rot=(0, rnd.uniform(-2.5, 2.5), 0))
        for zn in (-1, 1):
            for t0 in (0.0, 1.0):                                         # pale na obu brzegach
                u = U(a) - 1.6 + (b - a + 3.2) * t0
                s.walec("Most pal", (u, 2.2, zn * 5.2), 0.38, 5.0, "go_bal_ciemny")
                s.kula("Most pal głowica", (u, 4.8, zn * 5.2), 0.9, "gr_braz")
            with s.cechy(kolizja=False):
                s.belka("Most lina nośna", (U(a) - 1.6, -0.2, zn * 4.6), (U(b) + 1.6, -0.2, zn * 4.6), 0.2, "gr_sznur", "SmoothPlastic")
            bryly.choragiewki(s, rnd, (U(a) - 1.6, 4.3, zn * 5.2), (U(b) + 1.6, 4.3, zn * 5.2), zwis=1.5, n=7, nazwa="Most chorągiewki", wys_flagi=0.8)
            with s.cechy(kolizja=False, cien=False):
                for t in (0.25, 0.5, 0.75):                               # wieszaki
                    u = U(a) - 1.6 + (b - a + 3.2) * t
                    yl = 4.3 - 1.5 * 4 * t * (1 - t)
                    s.walec("Most wieszak", (u, yl / 2.0, zn * 5.2), 0.07, yl, "gr_sznur")


def urwisko(s, K):
    """Prawa strona: nierówna krawędź (cyple), ściana urwiska w dół do y −18 i morze chmur (płyta + kłęby z kul)."""
    rnd = K.rnd
    n = 0
    with s.grupa("Kulisy/Prawa/Urwisko"):
        o = 5.0
        while o < 970.0:
            dl = rnd.uniform(24, 38)
            o2 = min(970.0, o + dl)
            if not (o < POTOK[1] and o2 > POTOK[0]) and not (o < SZCZELINA[1] and o2 > SZCZELINA[0]):
                sid = K.strefa(U((o + o2) / 2.0))
                s.blok("Cypel", (U((o + o2) / 2.0), -2.03, KRAWEDZ + rnd.uniform(0.5, 2.5)), (o2 - o + 1.0, 4.0, rnd.uniform(5, 9)), GRUNT[sid],
                       rot=(0, rnd.uniform(-5, 5), 0))
                n += 1
            s.blok("Ściana urwiska", (U((o + o2) / 2.0), URWISKO_Y / 2.0 - 0.4, KRAWEDZ + 2.6), (o2 - o + 2.0, -URWISKO_Y - 0.8, 6.0),
                   rnd.choice(("go_skala_cien", "go_skala")), rot=(0, rnd.uniform(-4, 4), 0))
            s.blok("Ściana urwiska łupek", (U(rnd.uniform(o + 6, o2 - 6)), rnd.uniform(-6, -2.5), KRAWEDZ + 5.4), (dl * 0.45, 0.9, 1.6), "go_lupek_warstwa",
                   rot=(0, rnd.uniform(-4, 4), 0))
            n += 2
            o = o2
    with s.grupa("Kulisy/Prawa/MorzeChmur"), s.cechy(kolizja=False, cien=False):
        s.blok("Morze chmur", (U(487.5), CHMURY_Y - 0.5, 67.0), (968.0, 1.0, 46.0), "go_chmura_cien")
        def klab(oo, y, v, d):                                             # kłąb nie wychodzi poza końce pasa
            oo = min(max(oo, 3.0 + d / 2.0), 971.0 - d / 2.0)
            s.kula("Kłąb chmur", (U(oo), y, v), d, "go_chmura")

        o = 16.0
        while o < 958.0:                                                  # kłęby: rząd przy urwisku i dwa dalsze
            klab(o + rnd.uniform(-3, 3), CHMURY_Y - rnd.uniform(0, 1.5), rnd.uniform(48, 53), rnd.uniform(10, 15))
            klab(o + rnd.uniform(4, 12), CHMURY_Y - 1.0 - rnd.uniform(0, 2), rnd.uniform(58, 68), rnd.uniform(15, 22))
            if rnd.random() < 0.75:
                klab(o + rnd.uniform(-4, 8), CHMURY_Y - 2.0 - rnd.uniform(0, 2), rnd.uniform(70, 77), rnd.uniform(18, 24))
            n += 3
            o += rnd.uniform(13, 18)
    return n
